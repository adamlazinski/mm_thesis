# The Zero, Measured Four Ways

---

## 1. The Question This Chapter Answers

Chapter 5 left the thesis with a specific, well-posed problem. Once the five accounting
mirages are removed, an honest quoter *loses* money at the horizons on which a maker turns
inventory — −$9.78/day at one second, −$2.87 at ten, and +$1.35 only at thirty — with a
negative markout throughout. But a perfect-foresight oracle on the same book earns $29–47/day,
so the dispersion in fill quality is real and large. The constraint is therefore informational: the maker's problem is
not that good fills do not exist, but that they cannot be identified in advance.

That framing makes the remaining question sharp. There are only so many kinds of information
a market maker could bring to bear on it, and each corresponds to a class of strategy the
literature takes seriously:

- be **faster**, and cancel before the adverse fill arrives;
- read the **state** of the market — order flow, book imbalance, volatility — and quote only
  when it is benign;
- know **who** the counterparty is, and avoid the toxic ones;
- and, tested separately in Chapter 5's terms, act on the sharpest **causal signal** available.

This chapter tests all of them, on data purpose-built for the task, and reports the same
answer four times. Section 2 first establishes that the measurements can be trusted, because
three premises of the Chapter 5 verdict had until now been inferred rather than observed.

## 2. The Premises, Measured

The queue-rent verdict rests on three empirical claims: that these are one-tick books, that
the touch is frequently abandoned rather than traded through (the queue_fraction of Chapter 3
§5), and that the tick binds the spread on a timescale shorter than a maker's reaction. The
live capture of Chapter 3 §6 measures all three directly (Contribution 58, four books,
event-level):

- **The one-tick premise is the modal state, not an approximation.** Median spread is exactly
  1.00 tick on every book measured.
- **Roughly half of all touch-level disappearances are cancellations, not trades** — a
  cancel-to-trade volume ratio of 9:1 to 20:1, with 51–60% of touch deaths cancel-driven.
  This reproduces `queue_fraction ≈ 0.5` from the *book* side, independently of the fill-side
  bracket, which is the first time the parameter has been pinned by two unrelated methods.
- **The spread repairs itself in about 100 ms** (median 97–102 ms, with 42–286 widenings per
  day). Wyart-Bouchaud enforcement is therefore *sub-latency*: the spread is restored faster
  than a retail participant can react to its widening.

Contribution 58 also corrects an earlier observation. The "hollow touch" of Contribution 21 is
not a LINK peculiarity but a **small-relative-tick effect**: BTC concentrates 89–97% of its
near depth on the single touch level, while LINK maintains a full ladder across all ten levels.

Contribution 55 validates the instruments themselves. Running the same strategy on the same
day against the reconstructed full order book and against the quote-derived proxy tracker
gives results that are **identical at the touch** and within pennies elsewhere — so the proxy
used throughout Part I was never a source of error; the tick was. The same work brackets the
effective queue_fraction at [0.07, 1.01] for LINK and [0.32, 1.02] for BTC, placing the
engine's 0.5 inside both bands, and finds that **81–91% of at-touch episodes end by repricing
rather than by the queue clearing** — the maker's order usually does not get to the front; the
price simply leaves.

Nothing in this chapter therefore depends on a modelling convenience that has not been checked
against the venue's own behaviour.

## 3. The Sharpest Signal, and Its Wall

Before testing the four classes of information, it is worth establishing the best case. The
strongest signal this thesis produced is not a forecast at all but a *realized* price move on
a leading venue.

At a 10 ms event grid on mid-changes, **the perpetual leads spot by 40–100 ms** on both pairs
(Contribution 56). Earlier work had found the two contemporaneous; that was a resolution
artefact of a 100 ms grid, and the finer measurement resolves it. Divergence episodes are
frequent — 503/day on LINK, 6,547/day on BTC — they open on a perp move 72–80% of the time,
and they close by the laggard repricing, about 80% of them within 0.1–1.2 s. The same
contribution shows that liquidity withdrawal manifests as *repricing* rather than depth
fading, with a 10–20× hazard increase within 50 ms.

This is a causal, fresh, frequently-firing signal, and Contribution 57 prices both ways of
trading it:

- **As a taker**, the gross mid-to-mid edge is +1.72 bps at 100 ms rising to +2.38 bps at 5 s
  on LINK. Crossing the one-tick spread consumes about 1.3 bps, leaving roughly 1 bps against
  spot taker fees of 2–10 bps depending on tier. Negative at every tier. This re-measures
  Contribution 31's ~1 bps predictability wall with a sharper instrument: the gross roughly
  doubles and the wall still stands.
- **As a maker**, gating the side the signal marks as about to be adverse recovers a large
  share of the below-equilibrium loss on the captured day — LINK −$23.54 → −$16.95, BTC
  −$72.30 → −$19.68 — which proves the signal has causal value. But the decisive test is the
  same gate applied where the baseline already sits *at* the equilibrium (LINK April, true
  tick): **+$0.31/day, t ≈ 0.2**, statistically indistinguishable from zero, and matching an
  independent OBI-gate null of +$0.36/day.

The mechanism of that null recurs throughout this chapter and is worth naming once: **from the
equilibrium, gating is P&L-invariant.** Suppressing predicted-adverse fills removes their
losses and their spread revenue together, and breaks the round-trip pairing that monetises the
favourable leg. Avoidance is worth exactly the excess loss, and never more.

## 4. Instrument One: the Model-Free Markout

The first of the four measurements uses no engine, no strategy and no fitted parameter.

For every market trade, taken from the perspective of the resting maker it executed against,
Contribution 59 decomposes the maker's economics into

```
effective_half(t)   = D * (price - mid_t)              gross edge banked at the fill
impact_half(t,h)    = D * (mid_{t+h} - mid_t)          adverse drift over horizon h
realized_half(t,h)  = effective - impact               what the maker keeps
```

with D = +1 when a taker-buy lifted the ask (so the maker sold) and D = −1 when a taker-sell
hit the bid. This is Glosten-Milgrom arithmetic applied to the tape itself.

**On all four books the realized half-spread is negative within 100 ms.** The gross edge is
consumed almost immediately. Below 100 ms the picture splits cleanly by relative tick:

| book | effective half | realized @15 ms | realized @50 ms | adverse-selection horizon |
|---|---|---|---|---|
| LINK (0.001, ~1.25 bps/tick) | 0.87 t | **+0.69 t** | +0.30 t | **75 / 78 / 79 ms** |
| LINK perp | 0.73 t | +0.63 t | +0.37 t | **87 / 87 / 82 ms** |
| BTC (0.01, ~0.0006 bps/tick) | 0.70 t | −22 t (−0.1 bps) | −80 t | ≤ 20 / ≤ 15 / ≤ 15 ms |
| BTC perp | 0.72 t | −1.5 t | −6.2 t | ≤ 20 / ≤ 15 / ≤ 15 ms |

(three columns of horizons are three consecutive days.) These are the horizons where the
measurement is least exposed to the sample-rule question Chapter 8 §3 takes up: retention is
100% at every horizon below a second on all four books, and recomputing the whole curve with a
carry-forward quote rule reproduces every figure in this table — 75.0 / 78.5 / 78.7 ms on LINK
against 74.7 / 78.4 / 78.6 gated, and 15.0 ms on both BTC books to four decimals. The correction
that matters there does not reach here, because these books never stop quoting.

On the large-relative-tick books the
maker holds a genuine ~1 bps edge that survives about **80 ms** — stable to the millisecond
across three days, and landing squarely on the 40–100 ms perp-lead clock of §3, which is to
say the informed flow that eats the maker's edge is the same flow that moves the perpetual
first. On the small-tick books the crossing happens before the measurement grid resolves it,
and the gross half-spread is *sub-basis-point* to begin with.

This re-derives Chapter 5 §7's unification from markouts alone: a large-tick book gives the
maker a real spread to defend for a measurable window (the queue-priority regime), while a
small-tick book gives essentially no gross spread at all (the spread-equilibrium regime).

## 5. Instrument Two: Speed

If the maker's edge expires in 80 ms, the natural response is to be faster.

Contribution 60 collapses the entire latency stack — order and cancel wire time, signal lag,
and the requote cadence — from 10 ms to **1 ms**, the co-located limit. This is deliberately
generous: on a frozen tape the strategy dodges fills while every competitor stays still, so a
failure here is decisive in one direction only.

It fails, and because co-location buys two things at once — a faster wire *and* a better place
in the queue — the two have to be crossed rather than swept one at a time. An earlier version of
this experiment did not cross them, and worse, had the queue direction backwards: the engine
computes depth ahead as `visible_queue × queue_fraction`, so `queue_fraction = 0` is the **front**
of the queue and `1.0` is behind the whole visible book, while the sweep's labels said the
opposite. An earlier draft of this chapter consequently reported the `queue_fraction = 1.0` arm
as "front-of-queue positioning, the actual prize of co-location" when it was the deepest position
tested, and the true front of queue had never been run at 1 ms at all.

It has now been run, as a matched 2 × 3 grid — two latency stacks against three queue positions,
on both captured days, everything else held (LINK spot, real L2, post-only, gate mode):

| mean P&L/day | front (qf = 0.0) | mid (qf = 0.5) | back (qf = 1.0) |
|---|---|---|---|
| **10 ms** | −$0.03 | −$0.06 | −$0.57 |
| **1 ms** | **+$0.38** | −$0.93 | −$1.32 |

The whole grid spans **$1.70 a day**. The best cell in it is the full co-location package — a
1 ms wire at the front of the queue, the configuration the previous draft could not speak
about — and it earns **+$0.38/day**, which is this thesis's zero arriving by yet another route.
The maker rebate that would close the gap at that cell is **0.042 bps** on the day it loses, and
none at all on the day it does not: under a twentieth of a basis point separates the fully
co-located maker from breakeven, in either direction.

Three things in the table are worth separating. First, **1 ms is not better than 10 ms**: averaged
over queue positions it is $0.40/day *worse*, because at a 1 ms requote cadence the quotes churn
and shed the queue position they just bought. Second, **queue position orders the result and
latency does not** — front −$0.03 → mid −$0.06 → back −$0.57 at 10 ms — which is Chapter 5 §2's
finding reappearing inside the speed experiment. Third, and least expected, **the ordering
reverses by day**: on 10 July the front is best and the back loses $5–6, while on 12 July the
back is best and earns $3–4. Being at the front means taking more of the marginal fill, and on
this book the marginal fill is sometimes the one you did not want. The same selection mechanism
that breaks the gates in §3 and §6 is visible here as a sign flip.

The reason speed saturates is Contribution 59. The perp leads by 40–100 ms; a 15 ms gate already
fires *inside* that window, so there is nothing left for 1 ms to catch. Speed saturated long
before the co-located limit, and the binding constraint was never latency — but neither, this
grid shows, is it queue position, because the best queue position at the best latency is still
zero.

It is worth being precise about what this does and does not contradict. Budish, Cramton and Shim
(2015) model the latency race as a rent: speed is valuable because it is *relative*, so
competitors bid up to the value of the prize and the surplus dissipates into technology rather
than accruing to anyone. That mechanism is not in question here — this grid measures the end
state it predicts, on a book where the race has already been run, and finds the marginal
millisecond worth $0.38 a day. The frozen tape makes even that an upper bound, since the
simulated maker dodges fills while every competitor stands still. Menkveld (2013) is the
reminder that a real high-frequency market maker does earn: his subject is profitable, but as a
designated provider quoting two venues under a rebate schedule arranged for the purpose, and its
gross revenue is passive-side income net of a substantial loss on the positions that income
builds — the same two terms as Chapter 4 §3 and every markout in this chapter, differing in sign
through the rebate. Baron, Brogaard, Hagströmer and Kirilenko (2019) then describe the
cross-section: high-frequency returns are concentrated in a few persistently profitable firms,
with speed the discriminating variable between them. This chapter supplies the complementary
negative — at the retail-accessible margin the discriminating variable does not discriminate —
and Chapter 8 §6 measures the concentration itself, on a venue where the participants can be
counted.

## 6. Instrument Three: Observable State

The second class of information is the market's own state at the moment of quoting.

Contribution 61 conditions the Contribution 59 markout on six variables, all computed strictly
*before* the fill and signed toward the maker's side: perpetual-basis pressure, recent signed
order flow, book imbalance, recent realized volatility, trade intensity, and spread. If
adverse selection is predictable from observable state, the benign tail of that distribution
should be profitable.

Adverse selection is indeed **rankable**: the gap in realized half-spread between the benign
and toxic quintiles is +0.5 to +1.3 bps on every day and every book, with order-flow sweeps
and trade intensity the sharpest separators. But the cleanest 20% of flow, selected purely
from pre-quote state, still keeps a **negative** realized half-spread at every bankable
horizon, net of a **zero** fee. The only positive readings are LINK at 100 ms (+0.02 to +0.12
bps) — a mark-to-mid diagnostic, inside the noise, and gone by one second — and BTC is
negative at every horizon.

Chapter 5's fifth mirage appears here in miniature. Because a fitted classifier cannot beat
the most-benign *observable* bucket, and those buckets are negative, the result is robust to
model sophistication rather than being a statement about the particular six features chosen.

This is the point of contact with the machine-learning literature on order books, and the
argument above is what lets this thesis decline to extend it. That literature is predominantly
about *predictive* performance: Kearns and Nevmyvaka (2013) survey the programme, and DeepLOB
(Zhang, Zohren and Roberts, 2019) is its strongest form, a convolutional network predicting the
direction of the next mid-price move from raw book levels with accuracy well above chance. The
quantity those models report is classification accuracy, not P&L net of the spread they must
cross or the queue they must wait in, and the two come apart precisely as measured here — flow
is rankable while every rank is unprofitable. The crypto-specific results point the same way:
Silantyev (2019) finds order-flow imbalance informative for returns on BTC, and
*Explainable patterns in cryptocurrency microstructure* (2026) finds that the same
predictability does not survive transaction costs. A better classifier moves the ranking, not the sign, so long as the most-benign
observable bucket is itself negative — which is the measurement this section contributes, and
the reason Contribution 30's reinforcement-learning null is a statement about the state space
rather than about the learner.

## 7. Instrument Four: Counterparty Identity

The strongest sorting instrument that can exist is knowing exactly who is on the other side.
On a central limit order book that information does not exist; on Hyperliquid it does, because
every trade on the public feed carries both counterparty wallet addresses.

Contribution 62 conditions the same markout on the *taker's identity*. Three findings, over
five assets and two full days:

- **Toxicity is extremely concentrated**: the worst 5% of taker wallets carry **84–91%** of all
  adverse selection.
- **It is persistent and therefore learnable**: a wallet's toxicity in the first half of the
  day predicts the second half with Spearman ρ of 0.20–0.68.
- **The identity split is causal, not survivorship**: against a wallet-label placebo — identities
  shuffled, class sizes and trade counts preserved — the real split lands at the **100th
  percentile on all five assets, on both days**.

And the benign pocket that all of this buys is **+0.15 ± 0.20 bps** across the ten asset-days —
against a cheapest available maker fee of 1.0 bps, an order of magnitude more. Perfect sorting lifts the
maker from the pooled −0.4 bps to *zero*, and no further.

That is the sharpest statement in the thesis, because the instrument is maximal. There is no
better sorting variable than the counterparty's identity, and it does not cross the line. The
pooling in Glosten-Milgrom is not an artefact of anonymity: the toxicity that is *predictable*
is already priced into who trades, when, and at what spread, so perfect sorting recovers the
maker to the equilibrium and stops there.

This is the measurement that the PIN literature has to approximate. Easley, Kiefer, O'Hara and
Paperman (1996) infer a *probability of informed trading* from the imbalance between buy and
sell counts under a model of how informed and uninformed arrivals mix, and VPIN (Easley, López
de Prado and O'Hara, 2012) does the same on a volume clock at high frequency. Both exist because
counterparty identity is unobservable on an anonymous book: toxicity has to be backed out of the
trade sequence. Hyperliquid removes the need for the inference, and Contribution 62 takes the
direct route — not the probability that a counterparty was informed, but which counterparty it
was and what the markout after its trades actually was. The structure those measures posit is
confirmed: toxicity is real, concentrated and persistent enough to be learnable. The trading
implication is nevertheless negative, and this is what an inferred measure could not have
established, because a null would always have been attributable to estimation error. Here there
is none to attribute it to. Sorting fails not because the estimate is noisy but because the
quantity it estimates is already in the price.

![Figure 4](figures/f4_four_instruments.png)

**Figure 4** is the chapter in one panel each. Four classes of information — the tape alone, speed, observable state, counterparty identity — measured independently, and all four terminating at zero rather than below it. A market that was merely hard to trade would show losses; one that is in equilibrium shows exactly this.

## 8. Four Instruments, One Number

| instrument | what it knows | result |
|---|---|---|
| model-free markout (C59) | nothing — the tape alone | half-spread eaten within 100 ms on every book |
| speed (C60) | the leader venue, 1 ms sooner | 1 ms ≈ 10 ms; nothing left to catch inside an 80 ms lead |
| observable state (C61) | flow, imbalance, volatility, intensity | toxicity rankable; cleanest 20% still negative at zero fee |
| counterparty identity (C62) | exactly who is trading | 100th-percentile placebo separation; pocket = +0.15 ± 0.20 bps, vs a 1.0 bps fee |

Four mutually independent instruments, applied to books on three venues, all terminate at the
same place. The striking feature is not that each fails but that each lands *at* zero rather
than well below it — close enough that, at the precision these samples support, none of them
is distinguishable from it. That is not a coincidence of four unlucky experiments; it is what an
enforced equilibrium looks like from the inside. A market in which liquidity provision paid a
positive risk-adjusted return would attract quoting until the spread compressed or the queue
lengthened; a market in which it paid a negative one would lose quoters until the spread
widened. The observed configuration — rankable toxicity, real signals, and a net of zero — is
the only stable one.

Two further consequences are worth recording. First, the reason the gate does not open is now
identified rather than assumed: it is not that these signals are weak, since three of the four
instruments detect genuine, placebo-validated structure. It is that the predictable component
of adverse selection is already incorporated in the price at which the maker is permitted to
trade. Second, the foresight oracle of Chapter 5 §6 is not contradicted. Perfect *ex post*
fill selection is worth $29–47/day; every *ex ante* proxy for it tested here is worth nothing.
The gap between those two numbers is the price of information, and this chapter measures it as
the whole of the available edge.

## 9. The Fourth Door: Sizing the Subsidy

The sentence this chapter has been accumulating toward — "positive maker P&L on a competitive
lit book requires an external subsidy rather than better information" — has appeared in this
project as an assertion since Contribution 30. It is testable, because the subsidy is a matter
of published record and the deficit is measured above. Contribution 73 puts the two in the same
units.

Start with what the spread itself offers. Across 355 Binance USDT spot books, the gross
half-spread a maker captures per fill spans five orders of magnitude, and **BTC is at the
bottom of it**:

| book | tick | quoted spread | in ticks | gross maker half-spread |
|---|---|---|---|---|
| **BTC/USDT** | $0.01 | **0.0017 bps** | 1.0 | **0.0008 bps** |
| ETH/USDT | $0.01 | 0.0610 bps | 1.0 | 0.0305 bps |
| LINK/USDT | $0.001 | 1.1042 bps | 1.0 | 0.5521 bps |
| SOPH/USDT | — | 122.70 bps | 1.0 | 61.35 bps |

BTC quotes one tick wide, and one tick on BTC is 0.0017 basis points. The entire gross revenue
available to a BTC spot maker, before any adverse selection, is **eight ten-thousandths of a
basis point per fill**. This is the small-tick limit of §4 stated in money rather than in ticks,
and it is the single most important number for interpreting any claim about market making BTC.

Now the published rebates on the same venue. Binance's Spot Maker Program pays a qualified
participant up to **0.8 bps**, its Altcoin LiquidityBoost tiers 0.5 and 1.0 bps, and the USDT-M
Futures Liquidity Provider programme 0.5 bps, lifted to 0.6 bps under promotion. Against BTC's
gross half-spread those rebates are:

| | bps | multiple of BTC's entire gross spread |
|---|---|---|
| Altcoin LiquidityBoost, tier 2 | +1.00 | **1,183×** |
| Spot Maker Program, top tier | +0.80 | 946× |
| USDT-M Futures LP (promo) | +0.60 | 710× |
| USDT-M Futures LP | +0.50 | 591× |
| *retail base maker fee* | *−10.00* | *11,821× against* |

**Maker revenue on BTC is not spread revenue.** It is between 591 and 1,183 times the spread,
and the spread is a rounding error inside it. A market maker on BTC is paid by the exchange to
quote, and what the quoting earns on its own terms is indistinguishable from nothing.

The last step closes the argument, because the quantity a rebate has to cover is not the gross
spread but the realized half-spread of §4 — what the maker keeps after adverse selection. Those
are negative at every bankable horizon, and the rebate needed to offset them is:

| book | realized @100 ms | @1 s | @10 s | rebate needed | covered by a published tier? |
|---|---|---|---|---|---|
| BTC | −0.250 | −0.457 | −0.698 | 0.25–0.70 bps | **yes, at every horizon** |
| BTC perp | −0.218 | −0.380 | −0.501 | 0.22–0.50 bps | **yes, at every horizon** |
| LINK perp | −0.186 | −0.614 | −0.773 | 0.19–0.77 bps | yes, at every horizon |
| LINK | −0.356 | −1.041 | −1.368 | 0.36–1.37 bps | only at 100 ms |

On BTC the top spot tier covers the one-second deficit with **+0.34 bps per fill to spare**.
That is a real, positive, and entirely unmysterious market-making business, and this thesis's
own measurements imply it. The qualification is the gate: the programmes require 30-day volume
above 1,000 BTC on spot or 3,000 BTC on futures — roughly $59M and $177M at the prices
prevailing when this was measured — which is four to five orders of magnitude beyond the order
sizes every experiment here uses.

Two refinements make the picture less comfortable for the subsidy than the table above
suggests. First, each programme applies to a different book, and netted against the right one
**only the two top tiers clear the deficit with a margin worth the name**: the altcoin
programme's tier 1 and the standard futures LP rate are breakeven-to-negative past a second,
and the futures rate of 0.5 bps against BTC perp's 10-second adverse selection of 0.501 bps
nets **−0.001 bps**. One book at one horizon is a coincidence, not a law, and is reported as
one — but the direction is Glosten-Milgrom applied to the fee schedule: an exchange that set
the inducement near the level leaving the marginal provider indifferent would produce exactly
this, and would keep the surplus.

Second, converting the margin to money shows that the subsidy buys a sign, not a cushion. At
the top spot tier's +0.343 bps per fill, the business yields **$34.28/day per $1M of maker
notional traded**. At the programme's own qualification floor — 1,000 BTC over 30 days, about
$1.97M/day — that is **$68/day, or $24,649/yr**: one salary. Reaching $10,000/day requires
$292M/day of maker notional, which is **24% of the entire BTC/USDT book**. The same arithmetic
without the rebate runs −$45.72/day per $1M. So the required turnover, not the rebate, is the
barrier — Baron et al.'s (2019) concentration result arriving from the cost side, and
Chapter 8 §6's insulated top maker arriving from the revenue side.

Three things follow, and they sharpen the chapter rather than qualify it. First, **the zero
measured four ways is a statement about the spread, not about the industry**: it says the
quoting decision earns nothing, which is exactly why the revenue has to come from somewhere
else. Second, **the direction of the deficit in horizon settles the "try a longer holding
period" objection quantitatively** — the realized half-spread is monotonically *more* negative
as the horizon lengthens on all four books, so patience makes the maker's position worse, not
better, and the 10 s column is the worst one everywhere. Third, the subsidy is the fourth door
and it is not a door retail can walk through: it is a volume threshold, not an insight, and the
rebate is paid *because* the quoting is unprofitable on its own terms. An exchange does not pay
for a service its providers would supply for free.

What remains for Part II is therefore not another attempt at the same door, and not this one
either. If the competitive zero holds and the subsidy is inaccessible, then whatever earns a
positive return must do so by leaving the competitive game — by trading against a venue that
cannot keep up, by providing immediacy where nobody else will, or by being paid to bear a risk
rather than to predict a price. Those are the three chapters that follow.
