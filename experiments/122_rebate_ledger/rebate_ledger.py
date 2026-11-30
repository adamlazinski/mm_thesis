#!/usr/bin/env python3
"""
rebate_ledger.py -- put the size of the maker subsidy next to the size of the
spread it subsidises.

Chapters 6 and 10 conclude that positive maker P&L on a competitive lit book
"requires an external subsidy (a top-tier maker rebate), not better
information". That is stated qualitatively everywhere it appears. This measures
both sides of it:

  (a) the GROSS half-spread a maker captures per fill, live, across the whole
      Binance USDT spot cross-section -- the revenue the spread itself offers;
  (b) the REALIZED half-spread after adverse selection, from exp 93's
      model-free markout decomposition on the captured tape (C59) -- what the
      maker keeps, which is the quantity a rebate has to cover;
  (c) the published maker rebates on the same venue, which are a matter of
      record, so (c) - (b) is the designated market maker's margin.

The headline is a ratio, not a P&L: on BTC the rebate is three orders of
magnitude larger than the entire gross spread, so BTC maker revenue is
essentially all subsidy. That is why a profitable BTC market maker is not a
counterexample to this thesis -- it is this thesis's conclusion.

Usage:
    python experiments/122_rebate_ledger/rebate_ledger.py [--snapshots N]
"""
import argparse, json, os, statistics as st, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "results", "rebate_ledger.json")

# Published Binance maker rebates, as rebate in bps (positive = paid to maker).
# Source: Binance Spot Maker Program / USDT-M Futures Liquidity Provider Program
# announcements; recorded here as of 2026-11-30.
REBATES = {
    "spot maker program (max tier)": 0.8,
    "altcoin LiquidityBoost (tier 2)": 1.0,
    "altcoin LiquidityBoost (tier 1)": 0.5,
    "USDT-M futures LP": 0.5,
    "USDT-M futures LP (promo)": 0.6,
}
# Qualification gate for the programs above, 30-day volume in BTC.
GATE_BTC = {"spot": 1000, "futures": 3000}
RETAIL_MAKER_FEE_BPS = 10.0      # Binance spot base maker fee, 0.1%
BEST_RETAIL_MAKER_BPS = 1.0      # VIP/BNB-discounted retail floor used in Ch6 §7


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
    raise RuntimeError(f"curl failed after {tries} tries: {url}")


def gross_cross_section(snapshots, pause):
    """median quoted spread per USDT book -> gross maker half-spread in bps."""
    info = curl("https://api.binance.com/api/v3/exchangeInfo")
    tick, live = {}, set()
    for s in info["symbols"]:
        if s["status"] != "TRADING" or not s["symbol"].endswith("USDT"):
            continue
        for f in s["filters"]:
            if f["filterType"] == "PRICE_FILTER":
                tick[s["symbol"]] = float(f["tickSize"]); live.add(s["symbol"])
    d24 = {r["symbol"]: r for r in curl("https://api.binance.com/api/v3/ticker/24hr")}
    acc = {}
    for i in range(snapshots):
        bt = curl("https://api.binance.com/api/v3/ticker/bookTicker")
        for r in bt:
            sym = r["symbol"]
            if sym not in live:
                continue
            b, a = float(r["bidPrice"]), float(r["askPrice"])
            if not (a > b > 0):
                continue
            mid = (a + b) / 2.0
            acc.setdefault(sym, []).append(((a - b) / mid * 1e4, (a - b) / tick[sym], mid))
        if i < snapshots - 1:
            time.sleep(pause)
    rows = []
    for sym, xs in acc.items():
        r = d24.get(sym)
        if not r or float(r["quoteVolume"]) < 2e5 or len(xs) < max(3, snapshots // 2):
            continue
        mid = st.median(x[2] for x in xs)
        rows.append({"sym": sym, "mid": mid, "tick": tick[sym],
                     "tick_bps": tick[sym] / mid * 1e4,
                     "spread_bps": st.median(x[0] for x in xs),
                     "spread_ticks": st.median(x[1] for x in xs),
                     "gross_half_bps": st.median(x[0] for x in xs) / 2.0,
                     "qv_musd": float(r["quoteVolume"]) / 1e6,
                     "n_snap": len(xs)})
    rows.sort(key=lambda r: r["gross_half_bps"])
    return rows


def realized_from_exp93():
    """C59's realized half-spread in bps, pooled over days, per book per horizon."""
    out = {}
    for f in sorted(os.listdir(os.path.join(ROOT, "experiments", "93_adverse_selection", "results"))):
        if not f.endswith(".json"):
            continue
        d = json.load(open(os.path.join(ROOT, "experiments", "93_adverse_selection", "results", f)))
        for book, r in d["results"].items():
            for h, v in r["realized_half"].items():
                out.setdefault(book, {}).setdefault(h, []).append(v["bps"])
            for h, v in r["effective_half"].items():
                out.setdefault(book, {}).setdefault("eff_" + h, []).append(v["bps"])
    return {b: {h: {"mean_bps": st.mean(xs), "n_days": len(xs)} for h, xs in hs.items()}
            for b, hs in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshots", type=int, default=12)
    ap.add_argument("--pause", type=float, default=5.0)
    a = ap.parse_args()

    cross = gross_cross_section(a.snapshots, a.pause)
    real = realized_from_exp93()

    btc = next((r for r in cross if r["sym"] == "BTCUSDT"), None)
    res = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "snapshots": a.snapshots, "rebates_bps": REBATES,
           "gate_30d_btc": GATE_BTC, "retail_maker_fee_bps": RETAIL_MAKER_FEE_BPS,
           "cross_section": cross, "realized_half_bps": real}

    print(f"\n=== GROSS maker half-spread, Binance spot, {len(cross)} USDT books, "
          f"{a.snapshots} snapshots ===")
    print(f"{'book':<12}{'mid':>12}{'tick bps':>10}{'spread bps':>12}{'spr ticks':>11}"
          f"{'gross half':>12}{'$vol M':>9}")
    show = cross[:6] + [r for r in cross if r["sym"] in ("ETHUSDT", "LINKUSDT")] + cross[-4:]
    seen = set()
    for r in show:
        if r["sym"] in seen:
            continue
        seen.add(r["sym"])
        print(f"{r['sym']:<12}{r['mid']:>12.6g}{r['tick_bps']:>10.4f}{r['spread_bps']:>12.4f}"
              f"{r['spread_ticks']:>11.1f}{r['gross_half_bps']:>12.4f}{r['qv_musd']:>9.1f}")

    if btc:
        print(f"\n=== THE RATIO THAT ANSWERS 'HOW IS A PROFITABLE BTC MAKER POSSIBLE' ===")
        print(f"  BTC gross maker half-spread, per fill : {btc['gross_half_bps']:.4f} bps")
        for k, v in sorted(REBATES.items(), key=lambda kv: -kv[1]):
            print(f"  {k:<32}: {v:+.2f} bps  = {v/btc['gross_half_bps']:>8.0f}x the gross spread")
        print(f"  retail maker FEE (base 0.1%)      : {-RETAIL_MAKER_FEE_BPS:+.2f} bps  "
              f"= {RETAIL_MAKER_FEE_BPS/btc['gross_half_bps']:>8.0f}x against")

    print(f"\n=== REALIZED half-spread after adverse selection (exp 93 / C59, captured tape) ===")
    print(f"{'book':<12}{'horizon':>9}{'eff bps':>10}{'realized':>10}   rebate to break even")
    for book in ("BTC", "BTC_PERP", "LINK", "LINK_PERP"):
        if book not in real:
            continue
        for h in ("0.1", "1.0", "10.0"):
            if h not in real[book]:
                continue
            rv = real[book][h]["mean_bps"]
            ev = real[book].get("eff_" + h, {}).get("mean_bps", float("nan"))
            need = max(0.0, -rv)
            covered = [k for k, v in REBATES.items() if v >= need]
            tag = f"{need:.3f} bps" + ("  COVERED" if covered else "  NOT covered")
            print(f"{book:<12}{h:>9}{ev:>10.3f}{rv:>10.3f}   {tag}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
