#!/usr/bin/env python3
"""
validate_basis.py -- check the premium-difference proxy for the cross-venue basis.

The carry book's risk is the basis between the two perps. Hyperliquid's hourly
price history is retained only ~4 months, so for the cascade windows the basis
has to be reconstructed as

    basis_proxy(t) = premium_HL(t) - premium_BN(t)

Each premium is quoted against its own venue's spot index, and the two indices
differ in constituents and weights, so the proxy is an approximation. This
measures the approximation where both legs are directly observable: the recent
window in which Hyperliquid still serves 1h candles.

Usage:  python experiments/121_carry_cascade/validate_basis.py
"""
import json, math, os, subprocess, statistics as st, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
COINS = ["BTC", "ETH", "SOL", "LINK"]
HOUR = 3600_000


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


def main():
    end = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    start = end - 110 * 24 * HOUR
    out = {}
    for coin in COINS:
        d = json.load(open(os.path.join(HERE, "raw", f"{coin}.json")))
        c = hl({"type": "candleSnapshot",
                "req": {"coin": coin, "interval": "1h", "startTime": start, "endTime": end}})
        hl_px = {int(r["t"]) // HOUR: float(r["c"]) for r in c}
        bn_px = {int(r[0]) // HOUR: r[1] for r in d["bn_kline"]}
        prem_hl = {r["t"] // HOUR: r["premium"] for r in d["hl_funding"]}
        prem_bn = {int(r[0]) // HOUR: r[1] for r in d["bn_premium"]}
        hrs = sorted(set(hl_px) & set(bn_px) & set(prem_hl) & set(prem_bn))
        if len(hrs) < 200:
            out[coin] = {"n": len(hrs), "note": "insufficient overlap"}
            continue
        actual = [math.log(hl_px[h] / bn_px[h]) for h in hrs]
        proxy = [prem_hl[h] - prem_bn[h] for h in hrs]
        # the book is marked on CHANGES in the basis, so that is what must agree
        da = [actual[i] - actual[i - 1] for i in range(1, len(hrs))]
        dp = [proxy[i] - proxy[i - 1] for i in range(1, len(hrs))]
        ma, mp = st.mean(da), st.mean(dp)
        sa, sp = st.pstdev(da), st.pstdev(dp)
        cov = sum((x - ma) * (y - mp) for x, y in zip(da, dp)) / len(da)
        corr = cov / (sa * sp) if sa and sp else float("nan")
        resid = st.pstdev([x - y for x, y in zip(da, dp)])
        out[coin] = {"n_hours": len(hrs),
                     "level_mean_actual_bps": st.mean(actual) * 1e4,
                     "level_mean_proxy_bps": st.mean(proxy) * 1e4,
                     "level_corr": None,
                     "dbasis_corr": corr,
                     "dbasis_sd_actual_bps": sa * 1e4,
                     "dbasis_sd_proxy_bps": sp * 1e4,
                     "dbasis_resid_sd_bps": resid * 1e4,
                     "resid_share_of_actual": resid / sa if sa else float("nan")}
    print("Proxy = premium_HL - premium_BN, vs actual log(P_HL/P_BN). "
          "The book marks on CHANGES, so d(basis) is the quantity that must agree.\n")
    print(f"{'coin':<6}{'hours':>7}{'corr d':>9}{'sd act':>9}{'sd prx':>9}"
          f"{'resid sd':>10}{'resid/act':>11}")
    for c, r in out.items():
        if "note" in r:
            print(f"{c:<6}{r['n']:>7}  {r['note']}"); continue
        print(f"{c:<6}{r['n_hours']:>7}{r['dbasis_corr']:>9.3f}"
              f"{r['dbasis_sd_actual_bps']:>9.2f}{r['dbasis_sd_proxy_bps']:>9.2f}"
              f"{r['dbasis_resid_sd_bps']:>10.2f}{r['resid_share_of_actual']:>11.2f}")
    json.dump(out, open(os.path.join(HERE, "results", "basis_validation.json"), "w"), indent=1)
    print(f"\nwrote results/basis_validation.json")


if __name__ == "__main__":
    main()
