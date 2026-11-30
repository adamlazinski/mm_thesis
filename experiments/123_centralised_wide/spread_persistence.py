#!/usr/bin/env python3
"""
spread_persistence.py -- is a candidate book persistently wide, or was the live
screen lucky?

tick_screen.py samples the book ticker over a few minutes. A first version of
that screen sampled for sixty seconds and reported eight wide candidates; the
five-minute version dropped several of them, because a short window catches wide
moments rather than the prevailing spread. So the screen's candidates need an
independent check on independent data.

Free daily aggTrades supply one. Within each 60s bucket the lowest taker-BUY
price is an upper bound on the prevailing ask and the highest taker-SELL price a
lower bound on the bid, so their difference is a trade-implied spread. It does
not need the quote proxy to be accurate in level -- validate_proxy.py shows that
proxy overstating LINK's spread by about 9% -- because the question here is only
whether the width is there every day, on a different instrument, from a
different vendor path.

LINK is included as the control: it should read exactly 1.0 ticks.

Usage:
    python experiments/123_centralised_wide/spread_persistence.py \
        --books GNOUSDT GLMRUSDT LINKUSDT
"""
import argparse, csv, glob, io, json, os, sys, zipfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from proxy import infer_tick   # noqa: E402

RAW = os.path.join(HERE, "raw")


def day_rows(path):
    z = zipfile.ZipFile(path)
    rows = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")))
    if rows and not rows[0][0].replace("-", "").isdigit():
        rows = rows[1:]
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", nargs="+", required=True)
    ap.add_argument("--bucket-s", type=float, default=60.0)
    a = ap.parse_args()

    out = {}
    print("Trade-implied spread per day. The estimator overstates by ~9% on LINK")
    print("(validate_proxy.py), so read the TICKS column and the day-to-day spread.\n")
    print(f"{'book':<11}{'day':<12}{'trades':>8}{'tick':>12}{'tick bps':>9}"
          f"{'implied bps':>13}{'ticks':>7}")
    for sym in a.books:
        rows_out = []
        for f in sorted(glob.glob(os.path.join(RAW, f"{sym}-aggTrades-*.zip"))):
            day = os.path.basename(f).split("-aggTrades-")[1][:10]
            rows = day_rows(f)
            if len(rows) < 200:
                continue
            ts = np.array([int(r[5]) / 1000.0 for r in rows])
            px = np.array([float(r[1]) for r in rows])
            taker_buy = ~np.array([r[6].strip().lower() == "true" for r in rows])
            tick = infer_tick(px[:300000])
            mid = float(np.median(px))
            b = (ts // a.bucket_s).astype(np.int64)
            spr = []
            for key in np.unique(b):
                m = b == key
                tb, tsl = px[m & taker_buy], px[m & ~taker_buy]
                if len(tb) and len(tsl):
                    s = tb.min() - tsl.max()
                    if s > 0:
                        spr.append(s)
            if not spr:
                continue
            s = float(np.median(spr))
            rows_out.append({"day": day, "n_trades": len(rows), "tick": tick,
                             "tick_bps": tick / mid * 1e4,
                             "implied_spread_bps": s / mid * 1e4,
                             "implied_spread_ticks": s / tick,
                             "n_buckets": len(spr)})
            print(f"{sym:<11}{day:<12}{len(rows):>8}{tick:>12.8g}{tick/mid*1e4:>9.3f}"
                  f"{s/mid*1e4:>13.2f}{s/tick:>7.1f}")
        if rows_out:
            tk = [r["implied_spread_ticks"] for r in rows_out]
            out[sym] = {"days": rows_out, "n_days": len(rows_out),
                        "median_ticks": float(np.median(tk)),
                        "min_ticks": float(np.min(tk)), "max_ticks": float(np.max(tk))}
            print(f"{sym:<11}{'SUMMARY':<12}{len(rows_out):>8} days"
                  f"   median {np.median(tk):.1f} ticks   range "
                  f"{np.min(tk):.1f}-{np.max(tk):.1f}\n")

    json.dump(out, open(os.path.join(HERE, "results", "spread_persistence.json"), "w"), indent=1)
    print("wrote results/spread_persistence.json")


if __name__ == "__main__":
    main()
