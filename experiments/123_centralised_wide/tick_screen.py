#!/usr/bin/env python3
"""
tick_screen.py -- screen a centralised venue for the book Chapter 2 §8 predicts.

Chapter 8 found the immediacy premium in Hyperliquid's tail, and the review
close-out then found that half those "wide" books were ONE-TICK books: HMSTR's
56 bps spread is 56 bps because its tick is. Ranking on spread in bps conflates
a coarse grid with wide quoting, so the screen for a centralised counterpart has
to rank on spread in BOTH bps and ticks.

Three things are recorded per book, because each disqualifies a candidate for a
different reason:

  tick_bps      a coarse grid is C33's queue axis, not a dealer window
  spread_ticks  a one-tick book cannot be quoted inside
  permissions   Binance's tokenised equities are listed in fewer jurisdictions,
                so they fail "retail-accessible" whatever their microstructure.
                NOTE: the discriminator is the NUMBER of permission groups, not
                the presence of any one of them -- a first version of this
                screen tested for TRD_GRP_017 and BTC carries it too, which
                mislabelled seven crypto-native books as restricted.
  trades/day    decides whether the free trades-only route of proxy.py applies
                (validate_proxy.py: usable on BTC at 3.5M trades/day, broken on
                LINK at 74k)

Usage:  python experiments/123_centralised_wide/tick_screen.py [--snapshots N]
"""
import argparse, json, os, statistics as st, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_QV_USD = 2e5


def curl(url, tries=5):
    for k in range(tries):
        r = subprocess.run(["curl", "-sS", "-m", "120", "--compressed", url],
                           capture_output=True, text=True)
        if r.returncode == 0:
            try:
                return json.loads(r.stdout)
            except Exception:
                pass
        time.sleep(2 + 3 * k)
    raise RuntimeError(f"curl failed: {url}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshots", type=int, default=20)
    ap.add_argument("--pause", type=float, default=15.0)
    a = ap.parse_args()

    info = curl("https://api.binance.com/api/v3/exchangeInfo")
    meta = {}
    for s in info["symbols"]:
        if s["status"] != "TRADING" or not s["symbol"].endswith("USDT"):
            continue
        tick = None
        for f in s["filters"]:
            if f["filterType"] == "PRICE_FILTER":
                tick = float(f["tickSize"])
        if not tick:
            continue
        perms = []
        for p in (s.get("permissionSets") or s.get("permissions") or []):
            perms += p if isinstance(p, list) else [p]
        meta[s["symbol"]] = {"tick": tick, "n_perm": len(set(perms)),
                             "margin": "MARGIN" in perms}
    # Tokenised equities carry ~207 permission groups against ~223 for crypto on
    # the same venue; BTC is the reference for "listed everywhere crypto is".
    ref_perm = meta.get("BTCUSDT", {}).get("n_perm", 0)
    d24 = {r["symbol"]: r for r in curl("https://api.binance.com/api/v3/ticker/24hr")}

    acc = {}
    for i in range(a.snapshots):
        for r in curl("https://api.binance.com/api/v3/ticker/bookTicker"):
            sym = r["symbol"]
            if sym not in meta:
                continue
            b, x = float(r["bidPrice"]), float(r["askPrice"])
            if x > b > 0:
                acc.setdefault(sym, []).append(((x - b) / ((x + b) / 2) * 1e4,
                                                (x - b) / meta[sym]["tick"], (x + b) / 2))
        if i < a.snapshots - 1:
            time.sleep(a.pause)

    rows = []
    for sym, xs in acc.items():
        r24 = d24.get(sym)
        if not r24 or float(r24["quoteVolume"]) < MIN_QV_USD or len(xs) < a.snapshots // 2:
            continue
        mid = st.median(x[2] for x in xs)
        m = meta[sym]
        rows.append({"sym": sym, "mid": mid, "tick": meta[sym]["tick"],
                     "tick_bps": meta[sym]["tick"] / mid * 1e4,
                     "spread_bps": st.median(x[0] for x in xs),
                     "spread_ticks": st.median(x[1] for x in xs),
                     "min_spread_ticks": min(x[1] for x in xs),
                     "qv_musd": float(r24["quoteVolume"]) / 1e6,
                     "trades_per_day": int(r24["count"]),
                     "n_perm": m["n_perm"], "margin": m["margin"],
                     "restricted": bool(ref_perm and m["n_perm"] < ref_perm - 10),
                     "n_snap": len(xs)})

    one_tick = [r for r in rows if r["spread_ticks"] < 1.5]
    wide = [r for r in rows if r["spread_bps"] >= 8 and r["spread_ticks"] >= 6]
    cand = [r for r in wide if not r["restricted"]]
    cand.sort(key=lambda r: -r["spread_ticks"])

    print(f"=== {len(rows)} Binance USDT spot books, >${MIN_QV_USD/1e3:.0f}k 24h volume, "
          f"{a.snapshots} snapshots ===\n")
    print(f"ONE-TICK books (spread < 1.5 ticks): {len(one_tick)} of {len(rows)} = "
          f"**{100*len(one_tick)/len(rows):.0f}%**  <- Chapter 8's HMSTR trap, on a "
          f"centralised venue")
    print(f"Wide in BOTH (>=8 bps AND >=6 ticks): {len(wide)}")
    print(f"   of which restricted (tokenised equities, fewer jurisdictions): "
          f"{len(wide)-len(cand)}  -> fail retail-accessible")
    print(f"   genuine candidates: {len(cand)}\n")
    print(f"{'book':<12}{'mid':>11}{'tick bps':>10}{'spread bps':>12}{'ticks':>7}"
          f"{'min tk':>8}{'$vol M':>8}{'trades/day':>12}{'margin':>8}{'proxy?':>8}")
    for r in cand:
        ok = "yes" if r["trades_per_day"] > 500_000 else "NO"
        print(f"{r['sym']:<12}{r['mid']:>11.6g}{r['tick_bps']:>10.3f}{r['spread_bps']:>12.2f}"
              f"{r['spread_ticks']:>7.1f}{r['min_spread_ticks']:>8.1f}{r['qv_musd']:>8.2f}"
              f"{r['trades_per_day']:>12,}{str(r['margin']):>8}{ok:>8}")
    ref = [r for r in rows if r["sym"] in ("LINKUSDT", "BTCUSDT", "ETHUSDT")]
    print("\n   reference books:")
    for r in sorted(ref, key=lambda r: -r["trades_per_day"]):
        print(f"{r['sym']:<12}{r['mid']:>11.6g}{r['tick_bps']:>10.3f}{r['spread_bps']:>12.4f}"
              f"{r['spread_ticks']:>7.1f}{r['min_spread_ticks']:>8.1f}{r['qv_musd']:>8.1f}"
              f"{r['trades_per_day']:>12,}")
    print("\n   'proxy?' = can the free trades-only route of proxy.py be used. The "
          "validation\n   puts the threshold near BTC's trade density (3.5M/day works, "
          "LINK's 74k does not).")

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump({"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "snapshots": a.snapshots, "n_books": len(rows),
               "n_one_tick": len(one_tick), "n_wide_both": len(wide),
               "n_candidates": len(cand), "candidates": cand, "all": rows},
              open(os.path.join(HERE, "results", "tick_screen.json"), "w"), indent=1)
    print(f"\nwrote results/tick_screen.json")


if __name__ == "__main__":
    main()
