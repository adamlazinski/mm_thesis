#!/usr/bin/env python3
"""
fetch.py — pull the free public history needed to price the cross-venue carry
book over ~23 months, including the 2025-10-10 cascade.

Contribution 71 established that the cascade the carry book needs could not be
measured: the event is in the purchased single-venue history and the carry's
risk is the cross-venue basis, which existed only in the 2026 capture. That is
true of tick data. It is NOT true of the basis at the resolution the carry book
actually trades at -- hold-and-collect, rebalanced monthly -- because both
venues publish the two legs:

  Hyperliquid  /info fundingHistory   hourly fundingRate AND premium, from 2024
  Binance      /fapi/v1/premiumIndexKlines   hourly premium OHLC
               /fapi/v1/fundingRate          8h settled rate + markPrice
               /fapi/v1/klines               1h mark close

Both premia are quoted against each venue's own spot index, so their difference
approximates the cross-venue basis. validate.py measures that approximation
against the window where both venues' actual prices are retrievable.

Writes one JSON per coin into raw/.
"""
import json, os, subprocess, sys, time, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
COINS = ["BTC", "ETH", "SOL", "LINK"]
START = dt.datetime(2024, 1, 1, tzinfo=dt.timezone.utc)
END = dt.datetime(2026, 11, 25, tzinfo=dt.timezone.utc)
HOUR = 3600_000


def curl(url, body=None, tries=4):
    cmd = ["curl", "-sS", "-m", "60", "-H", "User-Agent: research", url]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(body)]
    for k in range(tries):
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0:
            try:
                out = json.loads(r.stdout)
            except Exception:
                out = None
            if isinstance(out, (list, dict)) and not (isinstance(out, dict) and "code" in out):
                return out
        time.sleep(2 + 3 * k)
    raise RuntimeError(f"failed: {url} {body} :: {r.stdout[:300]}")


def ms(d):
    return int(d.timestamp() * 1000)


def hl_funding(coin):
    """hourly {time, fundingRate, premium}; paginates forward on `time`."""
    out, t = [], ms(START)
    end = ms(END)
    while t < end:
        page = curl("https://api.hyperliquid.xyz/info",
                    {"type": "fundingHistory", "coin": coin, "startTime": t, "endTime": end})
        if not page:
            break
        out += page
        nt = page[-1]["time"] + HOUR
        if nt <= t:
            break
        t = nt
        if len(page) < 2:
            break
    seen, rows = set(), []
    for r in sorted(out, key=lambda r: r["time"]):
        h = r["time"] // HOUR
        if h in seen:
            continue
        seen.add(h)
        rows.append({"t": h * HOUR, "funding": float(r["fundingRate"]),
                     "premium": float(r["premium"])})
    return rows


def bn_paged(path, symbol, extra="", limit=1000):
    out, t = [], ms(START)
    end = ms(END)
    while t < end:
        u = (f"https://fapi.binance.com/fapi/v1/{path}?symbol={symbol}"
             f"&startTime={t}&endTime={end}&limit={limit}{extra}")
        page = curl(u)
        if not page:
            break
        out += page
        last = page[-1][0] if isinstance(page[-1], list) else page[-1]["fundingTime"]
        nt = last + HOUR
        if nt <= t:
            break
        t = nt
        if len(page) < limit:
            break
    return out


def main():
    os.makedirs(RAW, exist_ok=True)
    for coin in COINS:
        dst = os.path.join(RAW, f"{coin}.json")
        if os.path.exists(dst):
            print(f"{coin}: cached"); continue
        sym = coin + "USDT"
        print(f"{coin}: hyperliquid funding...", flush=True)
        hl = hl_funding(coin)
        print(f"   {len(hl)} hourly rows", flush=True)
        print(f"{coin}: binance premium index...", flush=True)
        prem = [[int(r[0]), float(r[4])] for r in bn_paged("premiumIndexKlines", sym, "&interval=1h")]
        print(f"   {len(prem)} hourly rows", flush=True)
        print(f"{coin}: binance mark klines...", flush=True)
        kl = [[int(r[0]), float(r[4]), float(r[2]), float(r[3])]
              for r in bn_paged("klines", sym, "&interval=1h")]
        print(f"   {len(kl)} hourly rows", flush=True)
        print(f"{coin}: binance funding...", flush=True)
        fr = [[int(r["fundingTime"]), float(r["fundingRate"])]
              for r in bn_paged("fundingRate", sym, "", limit=1000)]
        print(f"   {len(fr)} settlements", flush=True)
        json.dump({"coin": coin, "hl_funding": hl, "bn_premium": prem,
                   "bn_kline": kl, "bn_funding": fr},
                  open(dst, "w"))
        print(f"{coin}: wrote {dst}", flush=True)


if __name__ == "__main__":
    main()
