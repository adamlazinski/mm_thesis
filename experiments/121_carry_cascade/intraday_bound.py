#!/usr/bin/env python3
"""
intraday_bound.py -- bound the intraday basis excursion the daily mark cannot see.

carry_cascade.py marks the book at daily closes, which is the right frequency
for a monthly-rebalanced hold-and-collect book but blind to what happens inside
a cascade day. A leveraged book can be liquidated on an intraday excursion that
leaves no trace in the close -- and the 2025-10-10 event on Hyperliquid involved
auto-deleveraging, which is exactly that failure mode.

Both venues serve daily HIGH and LOW. Taking the worst pairing gives a
conservative outer bound on the intraday basis:

    basis_max <= log(HL_high / BN_low)      basis_min >= log(HL_low / BN_high)

The bound is loose, because the extremes of the two venues need not be
simultaneous, so it overstates the true excursion. It is useful in one
direction: where the bound is small the risk is genuinely small.

Usage:  python experiments/121_carry_cascade/intraday_bound.py
"""
import json, math, os, subprocess, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
COINS = ["BTC", "ETH", "SOL", "LINK"]
DAY = 86_400_000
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


def bn_daily_hl(symbol):
    out, t = [], int(dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
    end = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    while t < end:
        u = (f"https://fapi.binance.com/fapi/v1/klines?symbol={symbol}&interval=1d"
             f"&startTime={t}&endTime={end}&limit=1000")
        page = json.loads(subprocess.run(["curl", "-sS", "-m", "60", u],
                                         capture_output=True, text=True, check=True).stdout)
        if not page:
            break
        out += page
        nt = int(page[-1][0]) + DAY
        if nt <= t:
            break
        t = nt
        if len(page) < 1000:
            break
    return {int(r[0]) // DAY: (float(r[2]), float(r[3]), float(r[4])) for r in out}


def dstr(d):
    return dt.datetime.fromtimestamp(d * DAY / 1000, dt.timezone.utc).strftime("%Y-%m-%d")


def main():
    res = {}
    start = int(dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
    end = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    for coin in COINS:
        c = hl({"type": "candleSnapshot",
                "req": {"coin": coin, "interval": "1d", "startTime": start, "endTime": end}})
        hlx = {int(r["t"]) // DAY: (float(r["h"]), float(r["l"]), float(r["c"])) for r in c}
        bnx = bn_daily_hl(coin + "USDT")
        rows = []
        for d in sorted(set(hlx) & set(bnx)):
            hh, hlw, hc = hlx[d]
            bh, blw, bc = bnx[d]
            if min(hh, hlw, bh, blw) <= 0:
                continue
            up = math.log(hh / blw) * 1e4         # widest the basis could have got
            dn = math.log(hlw / bh) * 1e4         # narrowest
            close = math.log(hc / bc) * 1e4
            rows.append({"day": d, "date": dstr(d), "basis_close_bps": close,
                         "bound_max_bps": up, "bound_min_bps": dn,
                         "bound_width_bps": up - dn})
        w = np.array([r["bound_width_bps"] for r in rows])
        res[coin] = {"n_days": len(rows),
                     "median_bound_width_bps": float(np.median(w)),
                     "p95_bound_width_bps": float(np.percentile(w, 95)),
                     "max_bound_width_bps": float(w.max()),
                     "max_on": rows[int(w.argmax())]["date"],
                     "cascades": [r for r in rows if r["date"] in CASCADES]}

    print("Outer bound on the intraday cross-venue basis excursion (loose: the two")
    print("venues' extremes need not be simultaneous, so the true range is smaller).\n")
    print(f"{'coin':<6}{'days':>6}{'median width':>14}{'p95':>9}{'max':>9}{'max on':>13}")
    for c, r in res.items():
        print(f"{c:<6}{r['n_days']:>6}{r['median_bound_width_bps']:>14.1f}"
              f"{r['p95_bound_width_bps']:>9.1f}{r['max_bound_width_bps']:>9.1f}{r['max_on']:>13}")

    print(f"\n=== on the cascade days ===")
    print(f"{'coin':<6}{'date':<13}{'basis@close':>13}{'bound min':>11}{'bound max':>11}{'width':>9}")
    for c, r in res.items():
        for row in r["cascades"]:
            print(f"{c:<6}{row['date']:<13}{row['basis_close_bps']:>13.1f}"
                  f"{row['bound_min_bps']:>11.1f}{row['bound_max_bps']:>11.1f}"
                  f"{row['bound_width_bps']:>9.1f}")

    json.dump(res, open(os.path.join(HERE, "results", "intraday_bound.json"), "w"), indent=1)
    print("\nwrote results/intraday_bound.json")


if __name__ == "__main__":
    main()
