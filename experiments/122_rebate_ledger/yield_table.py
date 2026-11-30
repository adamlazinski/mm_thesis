#!/usr/bin/env python3
"""
yield_table.py -- convert C73's per-fill margin into money.

rebate_ledger.py establishes the margin per fill in bps: a published rebate
minus the realized half-spread this thesis measures. That is scale-free, so it
says nothing about whether the business is worth running. This converts it,
using the identity

    $/day  =  net_bps * 1e-4 * maker_notional_per_day

and prices it at three reference scales: the programmes' own qualification
floors, the simulated maker's notional in exp 94, and realistic shares of the
live BTC/USDT book.

The point of the table is the thinness, not the sign. A positive margin of a
third of a basis point is a real business only at a turnover that is itself the
barrier -- which is the Baron et al. (2019) concentration result arriving from
the cost side, and C72's insulated top maker arriving from the revenue side.

Usage:
    python experiments/122_rebate_ledger/yield_table.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = json.load(open(os.path.join(HERE, "results", "rebate_ledger.json")))

# Published Binance programmes, as of 2026-11-30, with their own gates.
# Sources: Spot Maker Program; Altcoin LiquidityBoost (2025-06-09);
# USDT-M Futures Liquidity Provider Program.
# Each programme is priced against the book it actually applies to: the spot
# programmes against BTC/USDT spot, the futures programme against BTC perp.
PROGRAMMES = [
    # name, rebate bps, book, gate description
    ("Spot Maker Program, top tier",   0.80, "BTC",      "30d volume > 1,000 BTC spot"),
    ("Altcoin LiquidityBoost tier 2",  1.00, "BTC",      "1% maker volume share + $20M 30d"),
    ("Altcoin LiquidityBoost tier 1",  0.50, "BTC",      "0.5% maker volume share + $20M 30d"),
    ("USDT-M Futures LP",              0.50, "BTC_PERP", "30d volume > 3,000 BTC futures"),
    ("USDT-M Futures LP (promo)",      0.60, "BTC_PERP", "as above, promotional rate"),
]
BTC_PX = next(r["mid"] for r in LEDGER["cross_section"] if r["sym"] == "BTCUSDT")
BTC_BOOK_VOL = next(r["qv_musd"] for r in LEDGER["cross_section"] if r["sym"] == "BTCUSDT") * 1e6

real = LEDGER["realized_half_bps"]


def deficit(book, h):
    return -real[book][h]["mean_bps"]


def money(net_bps, notional_per_day):
    return net_bps * 1e-4 * notional_per_day


print(f"BTC/USDT mid ${BTC_PX:,.0f}   whole-book 24h quote volume ${BTC_BOOK_VOL/1e6:,.0f}M\n")

print("=== NET MARGIN PER FILL (bps): rebate minus the deficit ON ITS OWN BOOK ===")
print(f"{'programme':<34}{'book':<10}{'rebate':>8}", end="")
for h in ("0.1", "1.0", "10.0"):
    print(f"{'@'+h+'s':>10}", end="")
print()
for name, reb, book, _ in PROGRAMMES:
    print(f"{name:<34}{book:<10}{reb:>+8.2f}", end="")
    for h in ("0.1", "1.0", "10.0"):
        print(f"{reb - deficit(book, h):>+10.3f}", end="")
    print()
for book in ("BTC", "BTC_PERP"):
    print(f"   ({book} deficit itself: " +
          ", ".join(f"{h}s {deficit(book,h):.3f}" for h in ("0.1", "1.0", "10.0")) + " bps)")

print("\n=== WHAT THAT YIELDS, per $1M of maker notional traded per day ===")
for name, reb, book, _ in (PROGRAMMES[0], PROGRAMMES[1], PROGRAMMES[3]):
    for h in ("0.1", "1.0", "10.0"):
        net = reb - deficit(book, h)
        print(f"   {name:<34}{book:<10}@{h:>4}s  net {net:+.3f} bps  ->  ${money(net, 1e6):>7.2f}/day per $1M")
    print()

print("=== AT THE QUALIFICATION FLOOR (the gate is the business) ===")
floor_btc = 1000 / 30.0 * BTC_PX        # 1,000 BTC / 30 days, spot programme
print(f"   Spot programme gate: 1,000 BTC / 30d = {1000/30:.1f} BTC/day = ${floor_btc/1e6:,.2f}M/day")
for h in ("0.1", "1.0", "10.0"):
    net = 0.80 - deficit("BTC", h)
    print(f"     @{h:>4}s  net {net:+.3f} bps  ->  ${money(net, floor_btc):>8,.0f}/day   "
          f"${money(net, floor_btc)*365:>10,.0f}/yr")

print("\n=== AT REALISTIC SHARES OF THE LIVE BTC/USDT BOOK (top-tier rebate, 1s) ===")
net = 0.80 - deficit("BTC", "1.0")
print(f"   net margin {net:+.3f} bps per fill")
for share in (0.01, 0.05, 0.10, 0.25):
    notional = BTC_BOOK_VOL * share
    print(f"     {share*100:>5.1f}% of the book = ${notional/1e6:>7,.0f}M/day  ->  "
          f"${money(net, notional):>9,.0f}/day   ${money(net, notional)*365/1e6:>6.2f}M/yr")

print("\n=== HOW MUCH TURNOVER A TARGET INCOME NEEDS (top-tier rebate, 1s) ===")
for target in (100, 1_000, 10_000):
    need = target / (net * 1e-4)
    print(f"     ${target:>7,}/day  needs  ${need/1e6:>9,.1f}M/day of maker notional"
          f"   = {100*need/BTC_BOOK_VOL:>5.1f}% of the BTC/USDT book")

print("\n=== THE SAME ARITHMETIC WITHOUT A REBATE (what this thesis measures) ===")
sim = 92569.0     # exp 94 maker notional/day, front-of-queue LINK harvest
for h in ("0.1", "1.0", "10.0"):
    print(f"     BTC @{h:>4}s  {-deficit('BTC',h):+.3f} bps  ->  "
          f"${money(-deficit('BTC',h), 1e6):>8.2f}/day per $1M   "
          f"(${money(-deficit('BTC',h), sim):>7.2f}/day at exp 94's ${sim/1e3:.0f}k notional)")

out = os.path.join(HERE, "results", "yield_table.json")
json.dump({"btc_px": BTC_PX, "btc_book_vol_usd": BTC_BOOK_VOL,
           "programmes": [{"name": n, "rebate_bps": r, "book": b, "gate": g}
                          for n, r, b, g in PROGRAMMES],
           "deficit_bps": {bk: {h: deficit(bk, h) for h in ("0.1", "1.0", "10.0")}
                           for bk in ("BTC", "BTC_PERP", "LINK", "LINK_PERP")},
           "net_bps_top_tier": {h: 0.80 - deficit("BTC", h) for h in ("0.1", "1.0", "10.0")},
           "floor_notional_per_day_usd": floor_btc},
          open(out, "w"), indent=1)
print(f"\nwrote {out}")
