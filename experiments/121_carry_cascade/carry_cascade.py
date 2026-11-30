#!/usr/bin/env python3
"""
carry_cascade.py -- price the cross-venue funding carry over ~3 years of daily
data, and read off what it did in the two cascades.

Contribution 67 measured this book over a 36-hour BTC window and a 12-hour LINK
window inside the 2026 capture, and Contribution 71 named the cascade tail as the
principal unmeasured quantity, judging it "unmeasurable with the data in hand"
because the only cross-venue data was the capture and the only cascade was in
the purchased single-venue history.

That judgement was too strong, but not for the reason first tried. The hourly
route fails: reconstructing the basis as premium_HL - premium_BN does not track
the realised basis at all (validate_basis.py: correlation 0.08-0.29 on changes,
residual SD exceeding the signal), because the two premium indices are averaged
differently against different constituents. That proxy is rejected.

The DAILY route works, and needs no proxy, because both venues serve daily
closes from actual traded prices far enough back:

    Hyperliquid  /info candleSnapshot 1d   from 2023-01-01 (1,430 days)
    Binance      /fapi/v1/klines 1d        from well before that
    funding:     HL hourly + Binance 8h settlements, both full history

Daily resolution is the right resolution for this book. C67's own finding is
that the carry is hold-and-collect -- a 5.6 bps round trip amortises to
+0.68%/yr monthly but costs 20%/yr if churned daily -- so the quantity of
interest is the daily mark, not the tick.

Book: short the high-funding venue's perp (Hyperliquid), long Binance, equal
notional, delta-neutral, rebalanced monthly.

    basis_t  = log(P_HL,t / P_BN,t)
    dPnL_t   = funding_income_t - (basis_t - basis_{t-1})

because short HL + long BN gains exactly when the basis narrows.

Usage:  python experiments/121_carry_cascade/carry_cascade.py
"""
import json, math, os, subprocess, sys, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from hft_market_maker.inference import block_bootstrap_mean, effective_n   # noqa: E402

COINS = ["BTC", "ETH", "SOL", "LINK"]
DAY = 86_400_000
HOUR = 3_600_000
RNG = np.random.default_rng(20261130)
ROUND_TRIP_BPS = 5.6          # C67's two-leg cost
CASCADES = ["2025-10-10", "2026-02-05", "2026-02-06"]


def hl(body, tries=4):
    for k in range(tries):
        r = subprocess.run(["curl", "-sS", "-m", "60", "https://api.hyperliquid.xyz/info",
                            "-H", "Content-Type: application/json", "-d", json.dumps(body)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            try:
                return json.loads(r.stdout)
            except Exception:
                pass
    raise RuntimeError("hl failed")


def bn_daily(symbol):
    out, t = [], int(dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
    end = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    while t < end:
        u = (f"https://fapi.binance.com/fapi/v1/klines?symbol={symbol}&interval=1d"
             f"&startTime={t}&endTime={end}&limit=1000")
        r = subprocess.run(["curl", "-sS", "-m", "60", u], capture_output=True, text=True, check=True)
        page = json.loads(r.stdout)
        if not page:
            break
        out += page
        nt = int(page[-1][0]) + DAY
        if nt <= t:
            break
        t = nt
        if len(page) < 1000:
            break
    return {int(r[0]) // DAY: float(r[4]) for r in out}


def dstr(day):
    return dt.datetime.fromtimestamp(day * DAY / 1000, dt.timezone.utc).strftime("%Y-%m-%d")


def build(coin):
    raw = json.load(open(os.path.join(HERE, "raw", f"{coin}.json")))
    start = int(dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
    end = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    hlc = hl({"type": "candleSnapshot",
              "req": {"coin": coin, "interval": "1d", "startTime": start, "endTime": end}})
    hl_px = {int(r["t"]) // DAY: float(r["c"]) for r in hlc}
    bn_px = bn_daily(coin + "USDT")

    # funding per day: HL hourly (we are SHORT HL -> receive +rate each hour)
    hl_fund = {}
    for r in raw["hl_funding"]:
        hl_fund[r["t"] // DAY] = hl_fund.get(r["t"] // DAY, 0.0) + r["funding"]
    # Binance 8h settlements (we are LONG BN -> pay the rate)
    bn_fund = {}
    for t, rate in raw["bn_funding"]:
        bn_fund[int(t) // DAY] = bn_fund.get(int(t) // DAY, 0.0) + rate

    days = sorted(set(hl_px) & set(bn_px) & set(hl_fund))
    rows = []
    prev_basis = None
    for d in days:
        basis = math.log(hl_px[d] / bn_px[d])
        inc = hl_fund.get(d, 0.0) - bn_fund.get(d, 0.0)
        if prev_basis is not None:
            rows.append({"day": d, "date": dstr(d), "basis": basis,
                         "dbasis": basis - prev_basis, "funding": inc,
                         "pnl": inc - (basis - prev_basis),
                         "hl_px": hl_px[d], "bn_px": bn_px[d]})
        prev_basis = basis
    return rows


def _neff(v):
    if isinstance(v, dict):
        for k in ("n_eff", "effective_n", "neff"):
            if k in v:
                return float(v[k])
        return float(next(iter(v.values())))
    return float(v)


def stats(rows, label):
    p = np.array([r["pnl"] for r in rows])
    f = np.array([r["funding"] for r in rows])
    db = np.array([r["dbasis"] for r in rows])
    n = len(p)
    bb = block_bootstrap_mean(p, B=8000, rng=np.random.default_rng(20261130))
    lo, hi = bb["ci"]
    ann = p.mean() * 365
    vol = p.std(ddof=0) * math.sqrt(365)
    sharpe = ann / vol if vol else float("nan")
    eq = np.cumsum(p)
    dd = float((np.maximum.accumulate(eq) - eq).max())
    out = {"label": label, "n_days": n, "first": rows[0]["date"], "last": rows[-1]["date"],
           "pnl_ann_pct": ann * 100, "funding_ann_pct": f.mean() * 365 * 100,
           "basis_drift_ann_pct": -db.mean() * 365 * 100,
           "vol_ann_pct": vol * 100, "sharpe": sharpe,
           "max_dd_pct": dd * 100, "n_eff": _neff(effective_n(p)),
           "mean_bps_day": p.mean() * 1e4,
           "ci_bps_day": [lo * 1e4, hi * 1e4], "block": bb["block"],
           "basis_sd_daily_bps": db.std(ddof=0) * 1e4,
           "cost_monthly_ann_pct": ROUND_TRIP_BPS * 1e-4 * 12 * 100,
           "cost_daily_ann_pct": ROUND_TRIP_BPS * 1e-4 * 365 * 100}
    return out, p


def main():
    all_rows, summary, cascade_tbl = {}, {}, []
    for coin in COINS:
        rows = build(coin)
        all_rows[coin] = rows
        s, p = stats(rows, coin)
        summary[coin] = s
        sd = p.std(ddof=0)
        for c in CASCADES:
            hit = [r for r in rows if r["date"] == c]
            if hit:
                r = hit[0]
                cascade_tbl.append({"coin": coin, "date": c, "pnl_bps": r["pnl"] * 1e4,
                                    "funding_bps": r["funding"] * 1e4,
                                    "dbasis_bps": r["dbasis"] * 1e4,
                                    "sigma": r["pnl"] / sd if sd else float("nan"),
                                    "rank_of_n": 1 + sum(1 for q in rows if q["pnl"] < r["pnl"]),
                                    "n": len(rows)})

    print("=== CROSS-VENUE FUNDING CARRY, short Hyperliquid perp / long Binance perp ===")
    print("    daily closes, actual prices both venues, monthly rebalance assumed\n")
    print(f"{'coin':<6}{'days':>6}{'window':>24}{'carry/yr':>10}{'funding':>9}{'basis':>8}"
          f"{'vol/yr':>8}{'Sharpe':>8}{'maxDD':>8}{'n_eff':>7}")
    for c, s in summary.items():
        print(f"{c:<6}{s['n_days']:>6}{s['first']+'..'+s['last']:>24}"
              f"{s['pnl_ann_pct']:>9.2f}%{s['funding_ann_pct']:>8.2f}%{s['basis_drift_ann_pct']:>7.2f}%"
              f"{s['vol_ann_pct']:>7.2f}%{s['sharpe']:>8.2f}{s['max_dd_pct']:>7.1f}%{s['n_eff']:>7.0f}")

    print(f"\n{'coin':<6}{'mean bps/day':>14}{'95% CI (block bootstrap)':>32}"
          f"{'cost monthly':>14}{'cost daily':>12}")
    for c, s in summary.items():
        print(f"{c:<6}{s['mean_bps_day']:>14.3f}"
              f"{('[%+.3f, %+.3f]' % tuple(s['ci_bps_day'])):>32}"
              f"{s['cost_monthly_ann_pct']:>13.2f}%{s['cost_daily_ann_pct']:>11.1f}%")

    print("\n=== THE CASCADES ===")
    print(f"{'coin':<6}{'date':<13}{'P&L bps':>10}{'funding':>10}{'d basis':>10}"
          f"{'sigma':>8}{'rank':>14}")
    for r in cascade_tbl:
        print(f"{r['coin']:<6}{r['date']:<13}{r['pnl_bps']:>10.1f}{r['funding_bps']:>10.2f}"
              f"{r['dbasis_bps']:>10.1f}{r['sigma']:>+8.1f}{(str(r['rank_of_n'])+'/'+str(r['n'])):>14}")

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump({"summary": summary, "cascades": cascade_tbl,
               "round_trip_bps": ROUND_TRIP_BPS,
               "series": {c: [{k: r[k] for k in ("date", "pnl", "funding", "dbasis", "basis")}
                              for r in rows] for c, rows in all_rows.items()}},
              open(os.path.join(HERE, "results", "carry_cascade.json"), "w"), indent=1)
    print("\nwrote results/carry_cascade.json")


if __name__ == "__main__":
    main()
