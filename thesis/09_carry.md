# Carry and the Funding Basis

---

## 1. The Third Structural Position

Chapter 6 established that the competitive margin pays nothing, and Part II has since examined
two ways of leaving it. Chapter 7 traded against a venue that could not keep up. Chapter 8 was
paid to provide immediacy where nobody else would. This chapter takes the third and last: being
paid to **carry a risk** rather than to quote a price or predict one.

The distinction matters because it changes what a positive result would mean. A market maker
who earns money is, in the framing of Chapter 2, being compensated for adverse selection and
inventory risk within a competitive auction. A carry trade earns money for holding an exposure
that someone else wants to be rid of, and the compensation is a **risk premium** in the asset-pricing
sense — durable, documented, and paid precisely because it can hurt. Whether such a premium
survives this thesis's accounting is a different question from whether a quoting strategy does.

Two families are tested, chosen because both are standard answers to how market-neutral desks
earn and neither provides liquidity: statistical arbitrage between correlated assets, and carry
on the perpetual funding basis.

## 2. Intraday Cointegration Does Not Survive

Cointegration is the canonical statistical arbitrage: if two non-stationary prices admit a
stationary linear combination, the spread mean-reverts and is tradeable. Contribution 67 tests
it on the five Hyperliquid majors — Engle-Granger on log-mids (the implementation uses
`statsmodels`' `coint` and `adfuller`; Johansen was planned and not run), 2,164 aligned
sixty-second bars, Ornstein-Uhlenbeck half-lives from an AR(1) fit, and an in-sample /
out-of-sample z-score backtest carrying real per-leg costs.

The econometrics cooperate and the economics do not. **Five of ten pairs "pass" cointegration at
p < 0.05** — ETH/LINK at 0.006, LINK/HYPE at 0.004. Under ten *independent* nulls the expected
number of passes at a 5% threshold is 0.5, so five is an order of magnitude more than chance,
and these p-values are not evidence against the relationships being real. The reason to
discount them is different and has to be argued rather than asserted: the ten pairs are drawn
from five assets that share a dominant market factor, so the tests are strongly dependent
rather than independent; the sample is a short intraday window, where Engle-Granger is known to
over-reject on persistent series; and no multiplicity adjustment was applied. The honest
statement is that this design cannot distinguish genuine intraday cointegration from size
distortion under dependence — which is why §2's verdict rests on the *trading* result below
rather than on the test statistics. Half-lives run 45 to 140 minutes, so the reversion is slow
relative to the horizon on which costs accrue.

Net P&L per trade is negative essentially everywhere, at −6 to −12 bps in sample. The reversion
does not cover the roughly 8.6 bps round trip a two-legged position pays. The marginally positive
out-of-sample pairs had negative in-sample results, which is sign-flip noise on small samples
rather than an edge that generalised.

This is sound econometrics priced out by transaction costs at this frequency, and the honest
scope note is that a genuine cointegration edge would need months to years of daily data,
breadth across many pairs, and a dynamically re-estimated hedge ratio — a different thesis on
public bar data, not a microstructure result. What the experiment establishes for present
purposes is narrower and still useful: the mean reversion visible at minute scale in these
markets is real and is not worth its round trip, which is the same wall that Chapter 6 §3 found
for the perpetual lead and Chapter 7 §5 found for shallow dislocations.

## 3. The Funding Basis: What Is Actually Being Measured

A perpetual future has no expiry, so its price is tethered to spot by a periodic funding payment
from longs to shorts (or the reverse). When a venue's perpetual trades rich, its funding is
positive and shorts are paid to hold the position that pulls it back. This is not a forecast; it
is a contractual cash flow, and collecting it is the purest available form of being paid to bear
a risk.

Over the captured window Hyperliquid's funding was positive on **72 to 100%** of settlements
depending on the asset — 99.9–100% on BTC, ETH and LINK at roughly 11% annualised, but only
71.9% on SOL at 3.7% — so the "persistently rich" description fits three of the four majors
and not the fourth. Taken alone that number is not a strategy, because a short perpetual
position is directionally exposed. The delta-neutral expression is to short the high-funding venue's
perpetual and go long the low-funding venue's, leaving the price legs to cancel and the funding
differential to accrue. Against Binance the net differential is:

| coin | net funding differential, annualised |
|---|---|
| BTC | +6.4% |
| ETH | +7.8% |
| LINK | +6.8% |
| SOL | +5.4% |

Positive on all four, and — unlike anything in Part I — positive before any modelling
assumption, since funding is a settled cash flow rather than an estimated edge.

## 4. The Basis Is the Risk

The differential is what the book *collects*. It is not what the book *earns*, and the gap
between those two is the substance of this chapter.

The two price legs do not fully cancel. Their difference is the basis between the two venues,
and the basis moves. A delta-neutral funding book therefore has two P&L streams — the funding
accrued, and the continuous mark-to-market of the basis — and Contribution 67 simulates both
rather than reporting the first:

| short HL / long Binance | funding leg | basis drift | gross carry | basis vol | Sharpe |
|---|---|---|---|---|---|
| BTC, 36 h | +6.7%/yr | **+1.7%/yr** (aligned) | **+8.4%/yr** (= 3.45 bps over the window, vs a 5.6 bps round trip) | 6.6%/yr | 1.26 — see below |
| LINK, 12 h | +8.3%/yr | **−8.6%/yr** (adverse) | ~0 | 11.9%/yr | ~0 |

On BTC the basis *helped*: the short leg profited as the rich perpetual converged, partly
self-hedging the funding it was collecting, and the combination returned +8.4%/yr against 6.6%
of basis volatility. The ratio of those two is 1.26, which the simulation labels a gross
Sharpe; it is reported here only because it is what the experiment emits, and it should not be
read as one. A Sharpe estimated from thirty-six hours has on the order of one independent
observation of the quantity that actually drives it — the basis — and its sampling error
dwarfs its value. On LINK an adverse basis drift consumed the entire funding leg and the book
returned approximately zero.

**And neither window clears its own round trip.** This is the sharpest limitation of the
chapter and it is arithmetic, not interpretation. The annualised figures above are annualised
from 36 hours and 12 hours respectively. Expressed as what the book actually earned over the
window it was measured on, BTC's +8.4%/yr is **3.45 bps** of notional (the net funding
collected was 2.8 bps: 0.047% from Hyperliquid against 0.019% paid to Binance), and LINK's is
approximately zero. Against the 5.6 bps round trip required to put the two-legged position on
and take it off, **both windows are net negative**. A carry book becomes profitable only by
holding far longer than anything observed here — which is the same point the cost table makes
from the other side, and it means the figures in this section establish that the cash flow
exists and is collectible, not that a tradeable strategy has been demonstrated.

The generalisation is the important part. Basis volatility runs 7 to 12% annualised against a
funding signal of roughly 7%, so over any short window **the realized P&L is basis-dominated,
not funding-dominated**. The funding expectation is only harvestable by holding long enough for
the mean-reverting basis to average toward zero — which means bearing that volatility throughout,
and accepting that a two-day measurement of this strategy is measuring the basis rather than the
carry. The per-coin instability is the same phenomenon Chapter 8 §5 found in the immediacy
premium, arising for the same reason: a risk premium paid per unit of risk borne is unstable per
unit and stable only in aggregate.

Costs determine whether any of it survives, and the direction is counter-intuitive. The one-time
round trip of 5.6 bps amortises to +0.68%/yr if the book is rebalanced monthly and to **20%/yr
if it is churned daily**. This is a hold-and-collect position that is destroyed by being traded,
which inverts the usual relationship between activity and edge and is worth stating plainly for
a reader whose instinct is that more rebalancing means tighter hedging.

![Figure 9](figures/f9_carry.png)

**Figure 9** separates the two components the chapter insists on separating: funding, which is contractual and positive on all four majors, and the basis, which is the actual risk and which decides the outcome.

## 5. The Tail, As the Capture Left It

One quantity is missing, and its absence is the chapter's principal limitation rather than a
detail.

Both captured windows were benign — maximum drawdown under 20 bps — so the measured 6.6 to 11.9%
basis volatility is the **calm** volatility. What actually ends carry books is the fat left tail:
a liquidation cascade in which the perpetual spikes against the short leg, the basis blows out
rather than reverting, and a position sized against calm volatility is liquidated on one leg
before the convergence it was correct about arrives. Chapter 7 §5 measured the same venue's
touch emptying during dislocations, which is the microstructural signature of exactly that event.

No such episode occurred in the capture. The honest statement is therefore that carry returned a
ratio of 1.26 on BTC *conditional on no cascade*, and that the unconditional number is unknown
and lower — on top of the window being too short for that ratio to be an estimate of anything. This is the standard shape of a negative-skew risk premium: many small
gains, and the distribution's information concentrated in the rare loss that the sample does not
contain. It is also why the funding differential being a contractual cash flow does not make the
strategy safe — the cash flow is certain and the basis is not.

The same caveat has a constructive form. A carry book's sizing should be governed by the cascade
tail rather than the observed volatility, which means the quantity a practitioner most needs is
the one this capture could not supply.

**A cascade is in this project's data, and it is worth being precise about why it does not
answer this chapter's question.** Scanning all 320 committed instrument-days for daily range
locates one event of the right magnitude: **10 October 2025, when LINK traded a 67.8% range —
thirteen times the median day, and the only day above five times in 242** (Contribution 71). The
same scan establishes that every window the thesis takes a headline from really is calm, topping
out between 1.6 and 2.5 times median. Run on that day, a maker is not simply "worse": the
Avellaneda-Stoikov configuration returns **+$141, a 7.2 standard-deviation day and the best of
its month**, while GLFT returns **−$365, a 7.0 standard-deviation day and the worst of its
month**, turning a profitable month into a losing one. A cascade is a tail that dominates the
sample in whichever direction the configuration points, not a uniform worsening — which is itself
a result, and it is reported in Chapter 10 §7 as a limit on how the daily-mean-with-interval
framing of this thesis should be read.

But it is a *maker* on a *single venue*, and this chapter's exposure is a carry whose risk is the
cross-venue **basis**. Earlier drafts concluded from this that the quantity was **unmeasurable
with the data in hand**. That was too strong, and §6 replaces it with a measurement and a
narrower gap.

## 6. Three Years of It, and What the Cascades Actually Did

The constraint that produced the previous section was the capture. It is not binding, because
the two legs of this book are both published: Hyperliquid serves hourly funding and daily
closes from 2023, Binance the same, and the basis at a *daily* mark needs no capture at all.
Daily is also the right frequency — §4's own finding is that this is a hold-and-collect book
whose round trip amortises to 0.67%/yr monthly and costs 20.4%/yr churned daily — so the mark
that matters is the daily one. Contribution 74 runs the book over **1,058 days, January 2024 to
November 2026, containing both cascades**, on actual prices from both venues.

| short HL / long Binance | carry/yr | of which funding | of which basis | vol/yr | Sharpe | max DD | mean bps/day | 95% CI |
|---|---|---|---|---|---|---|---|---|
| BTC | **+6.80%** | +6.79% | +0.01% | 1.09% | 6.25 | 0.4% | +1.864 | [+1.44, +2.29] |
| ETH | +5.47% | +5.46% | +0.01% | 1.09% | 5.02 | 0.6% | +1.500 | [+1.14, +1.88] |
| SOL | +7.03% | +6.99% | +0.04% | 1.38% | 5.10 | 0.9% | +1.925 | [+1.37, +2.49] |
| LINK | **+8.57%** | +8.56% | +0.01% | 1.58% | 5.43 | 0.6% | +2.348 | [+1.76, +2.93] |

Three of §4's conclusions have to be revised, and the revisions matter more than the headline.

**The funding leg replicates almost exactly.** BTC's differential over three years is +6.79%/yr
against the capture's +6.7%. A thirty-six-hour window got the contractual cash flow right.

**The adverse basis drift was a twelve-hour artifact.** §4 reported LINK's carry as approximately
zero because an adverse basis drift of −8.6%/yr consumed the funding leg. Over 1,058 days LINK's
basis drift is **+0.01%/yr** and its carry is the *best* of the four at +8.57%. The drift was
noise in a twelve-hour sample annualised, and the sign of the error was unlucky rather than
informative.

**The basis volatility was five to six times overstated, and for a reason worth naming.** §4's
6.6–11.9%/yr came from annualising the standard deviation of *hourly* marks over a day and a
half. At the daily mark the same quantity is 1.09–1.58%/yr. Neither number is wrong; they measure
different things, and the one relevant to a monthly-rebalanced book is the daily one. This is
also why the ratios above are 5.0–6.3 rather than 1.26, and **a Sharpe of six should prompt
suspicion rather than satisfaction**: it is high because a slowly-accruing contractual cash flow
is being divided by the volatility of a mark that barely moves. It is not a risk-adjusted return
for a leveraged book, and the next paragraph says why.

**What the cascades did.** Across twelve coin-cascade-days the result is mixed in sign and modest
in size — and the loss arrives through the *funding* leg, not the basis:

| | 2025-10-10 | 2026-02-05 | 2026-02-06 |
|---|---|---|---|
| BTC | +1.6 bps (+0.3σ) | −0.3 (−0.1σ) | +7.2 (+1.3σ) |
| ETH | −3.3 (−0.6σ) | +1.0 (+0.2σ) | +10.7 (+1.9σ) |
| SOL | **−15.5 (−2.2σ)** | −0.3 (−0.0σ) | −7.2 (−1.0σ) |
| LINK | **+16.4 (+2.0σ)** | −7.8 (−0.9σ) | +11.6 (+1.4σ) |

The worst reading in the table is SOL on 10 October 2025 at −15.5 bps — the tenth-worst day of
1,058, and about eight days of carry. On the same day and the same event LINK returned **+16.4
bps, among its best**. The basis at the daily close moved by −6.4 to +12.1 bps on those days,
which is unremarkable; SOL's loss is almost entirely **funding**, at −31.0 bps, because
Hyperliquid's rate went sharply negative and a short perp pays when it does. That inverts §4's
framing: *at the daily mark the risk to this book in a cascade is the funding rate flipping sign,
not the basis blowing out.*

**Two attempts that failed, recorded because they bound what is knowable.** First, the basis was
initially reconstructed hourly as `premium_HL − premium_BN`, both being published back to 2024.
Validated against realised prices on the window where both are observable, the proxy **does not
work**: correlation with the actual basis change is 0.08–0.29 and the residual standard deviation
*exceeds* the signal's, because the two premium indices are averaged differently over different
constituents. The proxy is rejected, and the daily route above replaces it. Second, the intraday
excursion was bounded from daily highs and lows as `log(HL_high/BN_low)` against
`log(HL_low/BN_high)`. That bound is **vacuous** — a median width of 625–1,164 bps against a
basis of about 5 bps — because the two venues' extremes are not simultaneous, so the bound simply
recovers the sum of their daily ranges.

**So the gap is now narrow and exactly stated.** The daily-marked carry through two cascades is
measured, and it survives them. What remains unmeasured is the **intraday liquidation tail**: a
leveraged book can be auto-deleveraged on an excursion that leaves no trace in a daily close, and
auto-deleveraging is precisely what Hyperliquid did on 10 October 2025. No daily series can see
it and no bound from daily data constrains it. That requires intraday cross-venue capture through
an event, and it is the one item on the further-work list that genuinely needs an episode to
occur. The practitioner consequence is unchanged in direction and sharper in form: size this book
against a liquidation it has never observed, not against a 1.1%/yr volatility it has.

## 7. Synthesis

**What this chapter establishes, and on how much.** The funding differential is a contractual
cash flow and is measured as such; that part is not in doubt. Everything downstream of it is
measured on **thirty-six hours for BTC and twelve for the others**, which is why no annualised
figure here should be read as an estimate of a long-run return, and why the gross-Sharpe
construction of §4 is labelled as the simulator's own output rather than adopted. Over the
window actually observed, the BTC book earns less than its round trip. The chapter is
**exploratory**: it identifies the basis as the risk that matters and sizes the cost structure,
and it does not establish a profitable carry strategy. The cascade tail of §5 is the quantity
that would decide the question and it is not in the sample.

Carry is the third survivor and the most explicit about what it is.

The negative half is clean: intraday cointegration between correlated majors is real
econometrics — half the pairs pass a significance test — and it loses 6 to 12 bps per trade
because a 45-to-140-minute reversion does not cover an 8.6 bps round trip. Another genuine
effect priced just under its access cost, which is now the fifth time this thesis has measured
that configuration.

The positive half pays, and pays for a reason that can be stated in a sentence: Hyperliquid's
perpetual runs persistently rich, shorts are contractually compensated for holding the position
that corrects it, and the compensation net of Binance's funding is 5 to 8% annualised. The book
returned +8.4%/yr annualised on BTC and approximately zero on LINK, the difference being which
way the basis happened to drift over a short window. Annualised is the operative word: over the
thirty-six hours actually observed, the BTC book earned 3.45 bps against the 5.6 bps it costs
to open and close, so what this chapter establishes is that the cash flow is real and
collectible, not that the strategy was profitable as run.

And its shape is by now familiar. It is not a signal — nothing is being predicted. It is
compensation for bearing a specific risk, the cross-venue basis; it is unstable per unit and per
window and requires holding and diversification to realise; its costs invert the usual logic, so
that trading it destroys it; and its most important parameter, the cascade tail, is precisely the
one a benign sample cannot show.

Three chapters, three structural positions — the fast side of a slow venue, the provider of
immediacy where nobody else will, and the bearer of a basis someone else wants shed — and in
every case what is paid is compensation for occupying a position rather than payment for knowing
something. Chapter 10 takes up what that implies for the thesis as a whole.
