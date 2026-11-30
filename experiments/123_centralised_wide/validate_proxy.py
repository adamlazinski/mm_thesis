#!/usr/bin/env python3
"""
validate_proxy.py -- exonerate or reject the trades-only quote proxy.

Runs the proxy of proxy.py on books where REAL quotes exist (the purchased
LINK and BTC April 2026 tape, which carries paired quotes and trades with
taker_side) and compares, in order of what matters:

  1. the quoted spread                   -- proxy vs real
  2. the mid                             -- error in bps, and in ticks
  3. THE MARKOUT CURVE                   -- effective and realized half-spread
                                            by horizon, computed both ways

Only (3) matters for the conclusion, because the dealer-window test reads the
horizon at which the realized half-spread crosses zero. A proxy that gets the
spread wrong by a constant but the crossing right is good enough; one that gets
the crossing wrong is not, whatever else it gets right.

Usage:  python experiments/123_centralised_wide/validate_proxy.py
"""
import glob, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from proxy import quote_proxy, markout, markout2, infer_tick   # noqa: E402

HORIZONS = [0.1, 0.5, 1.0, 5.0, 10.0, 30.0, 60.0]
DAYS = {"LINK": ["2026-04-01", "2026-04-02", "2026-04-03"],
        "BTC": ["2025-05-13", "2025-05-14", "2025-05-15"]}


def load(sym, day):
    q = pd.read_parquet(f"{ROOT}/data/real/quotes_{sym}_{day}.parquet")
    t = pd.read_parquet(f"{ROOT}/data/real/trades_{sym}_{day}.parquet")
    for d in (q, t):
        d["ts"] = pd.to_datetime(d["time_exchange"], format="mixed",
                                 utc=True).astype("int64") / 1e9
    q = q.sort_values("ts")
    t = t.sort_values("ts")
    return q, t


def main():
    out = {}
    for sym in ("LINK", "BTC"):
        rows = []
        for day in DAYS[sym]:
            if not glob.glob(f"{ROOT}/data/real/quotes_{sym}_{day}.parquet"):
                continue
            q, t = load(sym, day)
            ts = t["ts"].to_numpy()
            px = t["price"].to_numpy(dtype=float)
            tb = (t["taker_side"].astype(str).str.upper().str[0] == "B").to_numpy()

            # real quotes as-of each trade (backward)
            qi = np.searchsorted(q["ts"].to_numpy(), ts, side="right") - 1
            keep = qi >= 0
            qb = q["bid_price"].to_numpy(dtype=float)[np.clip(qi, 0, len(q) - 1)]
            qa = q["ask_price"].to_numpy(dtype=float)[np.clip(qi, 0, len(q) - 1)]
            real_mid = np.where(keep & (qa > qb), (qa + qb) / 2.0, np.nan)
            real_spread = np.where(keep & (qa > qb), qa - qb, np.nan)

            pb, pa, ok = quote_proxy(ts, px, tb)
            proxy_mid = np.where(ok, (pa + pb) / 2.0, np.nan)
            proxy_spread = np.where(ok, pa - pb, np.nan)

            tick = infer_tick(np.concatenate([qb[np.isfinite(qb)][:200000],
                                              qa[np.isfinite(qa)][:200000]]))
            both = np.isfinite(real_mid) & np.isfinite(proxy_mid)
            mid_err_bps = (proxy_mid[both] - real_mid[both]) / real_mid[both] * 1e4

            mo_real = markout(ts, px, tb, real_mid, HORIZONS)
            mo_prox = markout(ts, px, tb, proxy_mid, HORIZONS)
            mo_prox2 = markout2(ts, px, tb, proxy_mid, HORIZONS)
            rows.append({"day": day, "n_trades": len(t), "tick": tick,
                         "coverage": float(both.mean()),
                         "real_spread_bps": float(np.nanmean(real_spread / real_mid * 1e4)),
                         "proxy_spread_bps": float(np.nanmean(proxy_spread / proxy_mid * 1e4)),
                         "real_spread_ticks": float(np.nanmean(real_spread) / tick) if tick else None,
                         "mid_err_mean_bps": float(mid_err_bps.mean()),
                         "mid_err_sd_bps": float(mid_err_bps.std(ddof=0)),
                         "mid_err_sd_ticks": float(mid_err_bps.std(ddof=0) * 1e-4
                                                   * np.nanmean(real_mid) / tick) if tick else None,
                         "markout_real": mo_real, "markout_proxy": mo_prox,
                         "markout_proxy2": mo_prox2})
        out[sym] = rows

    print("Trades-only quote proxy vs real quotes, purchased LINK/BTC April 2026.\n")
    print(f"{'book':<6}{'day':<12}{'trades':>8}{'cover':>7}{'spread real':>12}"
          f"{'proxy':>9}{'mid err sd':>12}{'  (ticks)':>10}")
    for sym, rows in out.items():
        for r in rows:
            print(f"{sym:<6}{r['day']:<12}{r['n_trades']:>8}{r['coverage']:>7.2f}"
                  f"{r['real_spread_bps']:>11.3f}b{r['proxy_spread_bps']:>9.3f}"
                  f"{r['mid_err_sd_bps']:>12.3f}"
                  f"{(r['mid_err_sd_ticks'] if r['mid_err_sd_ticks'] else float('nan')):>10.2f}")

    print("\n=== THE QUANTITY THAT MATTERS: realized half-spread by horizon (bps) ===")
    for sym, rows in out.items():
        if not rows:
            continue
        print(f"\n{sym}   (effective half: real "
              f"{np.mean([r['markout_real']['effective_half_bps'] for r in rows]):+.3f}, "
              f"proxy {np.mean([r['markout_proxy']['effective_half_bps'] for r in rows]):+.3f})")
        print(f"   {'horizon':>9}{'real':>10}{'stale':>10}{'diff':>8}"
              f"{'2-sided':>10}{'diff':>8}")
        for h in HORIZONS:
            a = np.mean([r["markout_real"]["realized_half_bps"][str(h)] for r in rows])
            b = np.mean([r["markout_proxy"]["realized_half_bps"][str(h)] for r in rows])
            c = np.mean([r["markout_proxy2"]["realized_half_bps"][str(h)] for r in rows])
            print(f"   {h:>9}{a:>10.3f}{b:>10.3f}{b-a:>+8.3f}{c:>10.3f}{c-a:>+8.3f}")
        # the crossing is the test
        def crossing(key):
            prev = None
            for h in HORIZONS:
                v = np.mean([r[key]["realized_half_bps"][str(h)] for r in rows])
                if v < 0:
                    return f"<{h}s" if prev is None else f"{prev}-{h}s"
                prev = h
            return f">{HORIZONS[-1]}s"
        print(f"   zero-crossing   real {crossing('markout_real'):>8}   "
              f"stale {crossing('markout_proxy'):>8}   "
              f"2-sided {crossing('markout_proxy2'):>8}")

    json.dump(out, open(os.path.join(HERE, "results", "proxy_validation.json"), "w"), indent=1)
    print("\nwrote results/proxy_validation.json")


if __name__ == "__main__":
    main()
