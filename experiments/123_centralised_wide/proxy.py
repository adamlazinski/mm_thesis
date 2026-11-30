#!/usr/bin/env python3
"""
proxy.py -- reconstruct a quote proxy from TRADES ALONE, and the markout
decomposition on top of it.

Binance publishes free daily aggTrades for every spot book but no quotes
(spot bookTicker and bookDepth both 404). That is the only obstacle to testing
Chapter 2 §8's dealer-window prediction on a centralised venue, which is the
thesis's one outstanding empirical gap. Signed trades are enough to rebuild a
usable touch, because the side of a trade says which quote it touched:

    taker BUY  lifted the ask  -> price was the ask, the maker SOLD   (D = +1)
    taker SELL hit the bid     -> price was the bid, the maker BOUGHT (D = -1)

so carrying the last price on each side gives

    ask_hat(t) = last taker-buy price  strictly before t
    bid_hat(t) = last taker-sell price strictly before t
    mid_hat(t) = (ask_hat + bid_hat) / 2

Using only trades strictly before t matters: a taker-buy that set ask_hat to its
own price would make D*(p - mid_hat) equal half the proxy spread by
construction, and the measurement would be circular.

The proxy is biased -- it recovers the quotes that were *touched*, not the
prevailing ones, so it understates the spread when one side is quiet. That is
why validate_proxy.py measures the bias against real quotes before anything is
concluded from it.
"""
import numpy as np

STALE_S = 60.0          # a side older than this is treated as unknown


def quote_proxy(ts, price, taker_buy, stale_s=STALE_S):
    """Carry-forward touch from signed trades. Returns (bid_hat, ask_hat, ok)."""
    n = len(ts)
    bid = np.full(n, np.nan)
    ask = np.full(n, np.nan)
    last_b = last_a = np.nan            # last taker-SELL / taker-BUY price
    t_b = t_a = -np.inf
    for i in range(n):
        if ts[i] - t_b <= stale_s:
            bid[i] = last_b
        if ts[i] - t_a <= stale_s:
            ask[i] = last_a
        if taker_buy[i]:
            last_a, t_a = price[i], ts[i]
        else:
            last_b, t_b = price[i], ts[i]
    ok = np.isfinite(bid) & np.isfinite(ask) & (ask > bid)
    return bid, ask, ok


def markout(ts, price, taker_buy, mid, horizons):
    """
    Effective and realized maker half-spread, in bps, per horizon.

    D = +1 when the maker sold (taker bought), -1 when the maker bought.
      effective_half = D * (price - mid_t)
      realized_half  = D * (price - mid_{t+h})
    mid_{t+h} is taken as-of forward: the last mid at or before t+h.
    """
    D = np.where(taker_buy, 1.0, -1.0)
    good = np.isfinite(mid) & (mid > 0)
    eff = np.full(len(ts), np.nan)
    eff[good] = D[good] * (price[good] - mid[good]) / mid[good] * 1e4
    out = {"effective_half_bps": float(np.nanmean(eff)), "n": int(good.sum()),
           "realized_half_bps": {}, "n_by_h": {}}
    for h in horizons:
        j = np.searchsorted(ts, ts + h, side="right") - 1
        valid = good & (j > np.arange(len(ts))) & good[np.clip(j, 0, len(ts) - 1)]
        jj = np.clip(j, 0, len(ts) - 1)
        r = np.full(len(ts), np.nan)
        r[valid] = D[valid] * (price[valid] - mid[jj][valid]) / mid[valid] * 1e4
        out["realized_half_bps"][str(h)] = float(np.nanmean(r))
        out["n_by_h"][str(h)] = int(np.isfinite(r).sum())
    return out


def infer_tick(prices):
    """GCD of observed price gaps -- the Ch8 / C54 discipline."""
    p = np.unique(np.round(np.asarray(prices, dtype=float), 12))
    if len(p) < 3:
        return float("nan")
    d = np.diff(p)
    d = d[d > 0]
    if not len(d):
        return float("nan")
    scale = 10 ** 10
    g = 0
    for x in np.round(d * scale).astype(np.int64):
        g = np.gcd(g, int(x))
        if g == 1:
            break
    return g / scale

def mid_at(ts, price, taker_buy, u, window_s=5.0):
    """
    Two-sided mid estimate at times `u`, for use as the FORWARD reference in a
    markout. A backward carry-forward mid is stale, and staleness in a drifting
    market understates the adverse drift -- i.e. it flatters the maker, which is
    the one direction a proxy must not be wrong in here. validate_proxy.py
    measures that bias at +2.4 bps on LINK at a 5s horizon.

    This instead takes the nearest taker-buy and nearest taker-sell to u on
    either side, within window_s, and averages them. Using trades after u is
    legitimate for a markout, which is a measurement of what happened and not a
    trading rule.
    """
    buy_t = ts[taker_buy]
    buy_p = price[taker_buy]
    sel_t = ts[~taker_buy]
    sel_p = price[~taker_buy]
    out = np.full(len(u), np.nan)
    if not len(buy_t) or not len(sel_t):
        return out

    def nearest(xt, xp):
        j = np.searchsorted(xt, u)
        lo = np.clip(j - 1, 0, len(xt) - 1)
        hi = np.clip(j, 0, len(xt) - 1)
        dlo = np.abs(u - xt[lo])
        dhi = np.abs(xt[hi] - u)
        pick = np.where(dlo <= dhi, lo, hi)
        dist = np.minimum(dlo, dhi)
        v = xp[pick].astype(float)
        v[dist > window_s] = np.nan
        return v

    a = nearest(buy_t, buy_p)
    b = nearest(sel_t, sel_p)
    both = np.isfinite(a) & np.isfinite(b)
    out[both] = (a[both] + b[both]) / 2.0
    one = np.isfinite(a) ^ np.isfinite(b)
    out[one] = np.where(np.isfinite(a[one]), a[one], b[one])
    return out


def markout2(ts, price, taker_buy, mid_now, horizons, window_s=5.0):
    """
    As markout(), but the forward reference at t+h is the two-sided estimate of
    mid_at() rather than a carried-forward touch.
    """
    D = np.where(taker_buy, 1.0, -1.0)
    good = np.isfinite(mid_now) & (mid_now > 0)
    eff = np.full(len(ts), np.nan)
    eff[good] = D[good] * (price[good] - mid_now[good]) / mid_now[good] * 1e4
    out = {"effective_half_bps": float(np.nanmean(eff)), "n": int(good.sum()),
           "realized_half_bps": {}, "n_by_h": {}}
    for h in horizons:
        mf = mid_at(ts, price, taker_buy, ts + h, window_s=max(window_s, h))
        ok = good & np.isfinite(mf) & (mf > 0)
        r = np.full(len(ts), np.nan)
        r[ok] = D[ok] * (price[ok] - mf[ok]) / mid_now[ok] * 1e4
        out["realized_half_bps"][str(h)] = float(np.nanmean(r))
        out["n_by_h"][str(h)] = int(np.isfinite(r).sum())
    return out
