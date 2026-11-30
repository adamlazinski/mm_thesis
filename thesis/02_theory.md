# Theoretical Background

---

## 1. The Market-Making Problem

A market maker (MM) continuously posts a bid price and an ask price around a reference
("mid") price, earning the spread when both sides are eventually filled while bearing the
risk that, between fills, the mid moves against an open inventory position. The
Avellaneda–Stoikov (2008) framework ("A-S") and its ergodic refinement by Guéant, Lehalle &
Fernández-Tapia (2013) ("GLFT") cast this as a stochastic optimal control problem: choose a
quoting policy that maximizes expected utility of terminal wealth, trading off expected
spread capture against inventory risk. Both models, and the broader literature on
order-driven markets they sit inside, supply the vocabulary and the formulas that Part I
implements, calibrates, and ultimately stress-tests against an honest fill model — and the
theory that Part II uses to locate the few places where liquidity provision does pay. This
chapter develops that vocabulary: the A-S and GLFT closed forms and their multi-asset
extension (§2–3), the fill-intensity primitive all of them share (§4), and the microstructure
theory that governs what a quote actually earns — price-time priority (§5), the fair-value
anchor the models take for granted (§6), and the zero-profit and immediacy-premium equilibria
(§7) that Part I shows are the actual determinants of the honest result and Part II shows are
the actual determinants of the exceptions. It closes (§8) by asking what kind of market the
A-S/GLFT lineage was built to describe in the first place — a dealer market, not an order
book — a distinction that turns out to organize the thesis's negative and positive results
alike.

---

## 2. The Avellaneda–Stoikov Model

**Setup.** The mid-price follows an arithmetic Brownian motion, `dS_t = σ dW_t`. The MM
chooses a bid distance `δ^b_t` and an ask distance `δ^a_t` from the mid, posting
`p^b_t = S_t − δ^b_t` and `p^a_t = S_t + δ^a_t`. Fills arrive as Poisson processes whose
intensities depend on how far the quote sits from the mid:

```
λ(δ) = A · exp(−κδ)
```

— closer-to-mid quotes fill faster, at a rate that decays exponentially in distance with
sensitivity κ and a level set by the overall order-arrival rate A (§4). Cash `X_t` and
inventory `q_t` evolve with these fills; the MM maximizes `E[−exp(−γ(X_T + q_T S_T))]`, i.e.
CARA utility of terminal wealth (cash plus inventory marked at the terminal mid), with risk
aversion γ.

**Reservation price and optimal spread.** Solving the associated Hamilton–Jacobi–Bellman
equation (Avellaneda & Stoikov, 2008; exposition in Cartea, Jaimungal & Penalva, 2015) gives
a closed-form approximation in terms of an *indifference* or *reservation* price `r(s,q,t)`
— the mid-price at which the MM is indifferent to a marginal change in inventory — and a
symmetric half-spread δ around it:

```
r(s, q, t) = s − q · γ · σ² · (T − t)

δ = γ·σ²·(T−t) / 2  +  (1/γ) · ln(1 + γ/κ)

bid = r(s,q,t) − δ          ask = r(s,q,t) + δ
```

Two terms do two different jobs. The **inventory-skew term**, `−q·γ·σ²·(T−t)` in `r`, shifts
both quotes in the direction that reduces `|q|`: a long MM (q>0) lowers both quotes,
discouraging further buying and encouraging selling. The **spread term**, `γσ²(T−t) +
(2/γ)ln(1+γ/κ)`, has an inventory-risk component (`γσ²(T−t)`, growing with remaining
variance to liquidate) and a pure market-making component (`(2/γ)ln(1+γ/κ)`, present even at
q=0 and T=t — set entirely by risk aversion and fill sensitivity).

**What the model assumes.** Three primitives carry the whole result: (i) the mid is a
driftless martingale with constant σ — no informed flow, no momentum; (ii) fills arrive with
exponential intensity `Ae^{−κδ}` — a single, time-invariant (κ,A) pair describes the entire
limit order book's responsiveness; (iii) the optimizing MM's own resting orders are filled
according to this same intensity, with no reference to queue position, competing orders, or
who else is resting at the same price. Chapter 3 tests (i) and (ii) empirically against
BTC/USDT and LINK/USDT; Chapter 5 shows (iii) is the assumption that matters most.

---

## 3. The GLFT Ergodic Refinement

The A-S spread term `γσ²(T−t)` is proportional to the variance still to be borne before
liquidation, so it *shrinks* to zero as `t→T`: an MM with a fixed terminal time becomes
progressively less concerned about inventory as the close approaches, because there is less
remaining time over which the price can move against the position. The dependence on calendar
time is the awkward part — the same inventory is quoted differently at 09:00 and at 16:00 for
reasons that have nothing to do with the market. This is the
right model for a single trading session with a hard close, but an MM that runs
indefinitely — quoting continuously, day after day — has no terminal time to liquidate
into. Guéant, Lehalle & Fernández-Tapia (2013) take the `T→∞` ("ergodic") limit of the same
control problem, yielding a *stationary* policy: the optimal quotes depend on the current
inventory `q` but not on calendar time. The closed-form asymptotic approximation, expressed
in *dollar* volatility `σ_$ = σ · mid` (so that γ has natural units of risk aversion per
dollar of inventory, not per unit of the underlying):

```
r = mid − q · γ · σ_$² / (2 · A · κ)

δ = (1/γ) · ln(1 + γ/κ)  +  (1/2) · √( σ_$²·γ/(2Aκ) · (1 + γ/κ)^(1+κ/γ) )

bid = r − δ          ask = r + δ
```

The reservation-price term has the same qualitative role as in A-S — it skews quotes against
inventory — but is now scaled by `1/(Aκ)` rather than `(T−t)`: a more liquid market (higher
A) or a more locally competitive one (higher κ) requires *less* skew to manage a given
inventory, because positions can be unwound faster. The first piece, `(1/γ)·ln(1 + γ/κ)`, is
the adverse-selection compensation: it depends only on how fast fills decay with distance (κ)
and on risk aversion (γ), and it survives at zero inventory. The second piece carries the
inventory risk, and its `(1 + γ/κ)^{(1+κ/γ)}` factor is the model's central nonlinearity —
mild when γ and κ are of comparable size, and growing rapidly when risk aversion is large
relative to fill sensitivity. Both pieces depend on A only through the `1/(2Aκ)` scaling, so a
poorly-estimated arrival rate moves the whole inventory term at once, which is the instability
Chapter 4 §3 observes on LINK's sparse flow.

> **Implementation note.** Earlier drafts of this chapter, and the GLFT strategy's own
> docstring, transcribed this closed form with γ and κ exchanged — `(1/κ)·ln(1 + κ/γ)` and a
> `(1 + κ/γ)` base in the nonlinear factor. The error was in the implementation as well as in
> the prose until it was corrected on 2026-06-16, and **every GLFT experiment in this thesis
> was run before that date**. The GLFT results of Chapter 4 are therefore results about the
> mis-transcribed policy, and are reported there with that scope stated. No other strategy is
> affected: the A-S path, including the γ ≈ 0 configuration that produces Chapter 4's headline
> and the whole of the Part I argument, does not evaluate this expression.

GLFT and A-S therefore make the *same* three assumptions listed at the end of §2 — they
differ only in how the inventory-risk horizon is parameterized (`T−t` vs. `1/(Aκ)`).
Anything that breaks one of those three assumptions breaks both models in the same way; this
is why Chapters 4–5 treat A-S and GLFT as a single object ("classical MM") rather than as
competing hypotheses.

**The multi-asset extension.** Bergault, Evangelista, Guéant & Vieira (2021) generalize the
ergodic solution to a market maker quoting `d` correlated assets simultaneously, replacing the
scalar σ² with a covariance matrix Σ and obtaining closed-form approximations in which the skew
on asset `i` responds not to `q_i` alone but to the *projection of the whole inventory vector*
through Σ. Intuitively, a long position in one asset is partly hedged by a short in a
correlated one, so the optimal quotes on each asset are shifted by the inventory of all of
them; in the limiting case of two perfectly correlated assets the policy depends only on net
inventory.

This is directly relevant here, because two of the instruments this thesis quotes — LINK spot
and the LINK perpetual — have a measured mid-return correlation of ρ = 0.76, and the naive
single-asset treatment would manage their inventories independently. The multi-asset machinery
is therefore *correct* for this setting. It is also, as implemented, empirically inert: at the
γ this thesis calibrates, the optimal policy puts weight 0.85 on net inventory (confirming the
near-perfect-correlation intuition), but the resulting cross-asset adjustment to the quoted
price is on the order of **0.04 ticks** — an order of magnitude below the exchange's minimum
price increment, so it quantizes to zero before it reaches the book. The finding is worth
recording as more than a footnote: it is the same collision that §6 and §7 formalize and that
Contribution 54 turns into the thesis's sharpest retraction. A continuous-price control model
can specify an adjustment as precisely as one likes, and a discrete price grid will round it
away. On a one-tick book, a great deal of the optimal-control apparatus is unobservable in
principle, not merely in practice.

---

## 4. The Fill-Intensity Assumption and Its Empirical Status

The exponential-intensity form `λ(δ) = A·exp(−κδ)` is not derived from first principles
within A-S or GLFT — it is imported as a stylized fact about limit order books, motivated by
empirical studies of order placement and execution in equity markets (the tradition
summarized in Cartea, Jaimungal & Penalva, 2015, ch. 10). Its appeal is mathematical: it is
the unique intensity function for which the HJB equation above admits the closed forms in
§2–3. Its empirical content is an assumption that **the probability a resting order at depth
δ is filled within a given horizon decays smoothly and monotonically with δ**, with no
structural breaks.

This assumption does two things for the models above. First, it is what makes κ a *single
number* that fully describes "how far from the mid you need to be to expect a fill" — every
other quantity in §2–3 (the spread, the inventory-skew scale) is expressed in units of κ.
Second, via the equilibrium argument in §6, it implicitly assumes κ and σ are independent —
that the market's fill-decay rate is a free parameter the MM observes, not one that the
MM's own quoting (and everyone else's) determines jointly with volatility.

Chapter 3 estimates `λ(δ)` directly from BTC and LINK trade-and-quote data using several
approaches (unconditional market-distance, execution-aware simulation, survival/hazard
analysis) and finds, in both cases, a fill curve that is not a clean exponential: BTC shows a
two-component structure (a fast-decaying "liquidity" component plus a roughly
distance-invariant "momentum" floor), and LINK's curve is closer to a step function (flat
inside the spread, flat — at a different level — outside it; Contribution 54 later traces
this shape to the exchange's price grid being ten times coarser than the measurement grid). Both findings are read in
Chapter 5 not as failures of A-S/GLFT *per se*, but as symptoms of the independence
assumption above breaking down (§6; Contribution 33).

The gap this leaves has been addressed inside the optimal-control literature itself rather than
only by critics of it. Barzykin, Bergault, Guéant and Lemmel (2025) let the maker read the price
signal that the intensity hides, and Barucci, Mathieu and Sánchez-Betancourt (2025) split the
arriving flow into informed, uninformed and trend-following components, so that `λ` becomes a
function of the counterparty's type and not of distance alone. These models restore what the
exponential-intensity form abstracts away, and in doing so they identify what a maker would need
to know to act on it: which flow is which, in advance. That is exactly the quantity Chapter 6
measures four independent ways, and the measurement is the one this thesis contributes to the
exchange — the models say what the maker should do given the decomposition; the data say what
the decomposition is worth when it is estimated rather than assumed.

---

## 5. Price-Time Priority and Queue Position

Modern electronic limit order books match orders at each price level on a first-in,
first-out basis — **price-time priority**. When a marketable order arrives and trades through
a price level, the resting orders at that level are filled in the order they were placed,
until either the marketable order or the resting queue is exhausted. An order's *queue
position* — how much resting volume sits ahead of it at its price — therefore determines
whether, and how quickly, it fills: an order at the front of a deep queue fills on
essentially any trade that reaches its price; an order at the back may need the entire queue
ahead of it consumed first, which can require many such trades or may never happen before
the order is cancelled or the price moves away.

This matters for two distinct reasons that the literature on queue-position valuation
(e.g. models in the spirit of Cont, Kukanov & Stoikov, 2014, on optimal order placement
across price levels) treats jointly. **Fill rate**: front-of-queue orders fill far more
often than back-of-queue orders at the same price, for purely mechanical reasons unrelated to
the order's own quoting decision. **Adverse selection**: the trades that *do* reach a
back-of-queue order's price level are disproportionately the ones large or persistent enough
to clear the queue ahead of it — i.e., conditional on a back-of-queue fill, the triggering
flow was more likely informed/directional than the flow that fills a front-of-queue order on
the very first trade at that price.

A backtest that determines fills by **price alone** — "this order's price was crossed by a
trade, therefore it is filled" — implicitly grants every resting order *front-of-queue*
status, regardless of when it was placed relative to the rest of the book. This is the
"price-only" fill condition documented as a deliberate simplification in this project's early
methodology (CLAUDE.md, *Key Architecture Decisions*; appropriate, as also noted there, for a
discontinuous trade series where a literal queue cannot be reconstructed without L2 depth
data). Chapter 3 describes how an L2-depth-aware queue model is constructed once that data
becomes available; Chapter 5 (Contribution 30) is the result of comparing the two.

**A formal counterpart: Guilbaud & Pham (2013).** The discussion above is qualitative;
Guilbaud & Pham give it a precise optimal-control formulation for exactly the order-driven
setting that A-S/GLFT set aside. The spread is modelled as a finite-state Markov chain on
tick multiples, `S_t ∈ {δ, 2δ, ..., mδ}`, time-changed by a Poisson "tick clock". Rather than
choosing a continuous distance `δ^b`/`δ^a` as in §2–3, the MM at each side chooses between
quoting *at* the best price or *one tick better* (price improvement), `Q ∈ {B, B+}`, with
fill intensities satisfying

```
λ(B+, s) > λ(B, s)    for every spread state s
```

— quoting one tick closer to (or inside) the touch buys queue priority and a strictly higher
fill rate. This single inequality is the formal counterpart of this section's "front-of-queue
orders fill far more often" observation, expressed as a *control variable* rather than an
empirical regularity.

**What a resting order is.** The two reasons above are the modern, queue-level form of an older
observation, and it is worth stating in its original form because the rest of this thesis is an
attempt to price it. A resting limit order is a **free option written to the market**: it grants
every other participant the right, for as long as it rests, to trade at its price, and it is
exercised precisely when doing so is profitable for the exerciser (Copeland & Galai, 1983;
Foucault, Pagano & Röell, 2013). The premium is the spread; the option's value to its
holder is the information the maker does not have. Handa and Schwartz (1996) put the resulting
trade-off empirically: limit orders earn the spread *and* bear the adverse selection, and whether
the net is positive is a question about the mix of flow rather than about the order's placement.
Price-time priority then determines who writes the option and who merely offers to: at the front
of the queue, the maker is paid by the uninformed flow that arrives first; at the back, the
option is exercised only by flow large enough to clear the queue ahead, which is the flow most
likely to be right. Chapter 5 §2 measures this as the difference between a simulated and an
earned queue position, and Chapter 6 measures what the premium nets out to once the option is
honestly written.

The resulting dynamic-programming equation is a quasi-variational inequality: a regular
Hamilton–Jacobi–Bellman term, with a supremum over the `{B,B+}` choice on each side, combined
with a free-boundary ("impulse control") condition for an additional market-order control
used to manage inventory actively. Even after applying the same kind of
dimensionality-reducing ansatz that produces the closed forms in §2–3, the problem collapses
only to a *finite system* of coupled one-dimensional integro-differential equations — one per
spread state, linked through the spread's own transition rates — which Guilbaud & Pham solve
numerically by finite differences. **Unlike §2–3, there is no closed form**: the two
features that A-S/GLFT's third assumption (§2) sets aside — discreteness of price, and an
intensity that depends on queue priority rather than distance alone — are exactly the two
features that block the closed-form reduction, even though the underlying CARA/mean-variance
objective is otherwise unchanged.

Two aspects of this model anticipate results developed later in this thesis. First, the
binary `{B, B+}` priority choice is the discrete ancestor of the continuous,
signal-conditioned price improvement studied empirically as the directional-skew mechanism
(Contributions 42, 44): the gain comes not from unconditionally claiming the
`λ(B+,s)>λ(B,s)` premium, but from claiming it *selectively*, conditional on a directional
signal. Second, Guilbaud & Pham's exponential-utility reduction retains an explicit drift
term for the underlying price process — a term that §2–3's driftless-martingale assumption
sets to zero, but which is exactly where a directional signal enters the control problem. The
empirical skew mechanism can therefore be read as a tractable, myopic approximation to this
drift term, rather than as an ad hoc addition bolted onto A-S/GLFT.

---

## 6. The Fair-Value Anchor: The Mid and the Micro-Price

Every formula in §2–3 is written as a displacement from `mid`. The models treat that reference
price as exogenous and, implicitly, as an unbiased estimate of the asset's current value: the
reservation price `r` skews *away* from it, and the half-spread δ is measured *from* it. Neither
model says where it comes from, because in the dealer market they descend from (§8) the
reference price is simply the screen price the dealer looks at.

On a discrete limit order book, the mid is a poor estimator of value, and for a reason specific
to the assets this thesis trades. When the spread is almost always one tick — as it is on LINK
and on every perpetual studied here (Contribution 58) — the mid can take only one value per
price-pair, sitting exactly half a tick above the bid. It carries no information about which
side of the book is about to give way, and it jumps discontinuously by a full tick when the
book moves. A quoter anchored to it is anchored to a quantity that is, half of the time,
demonstrably on the wrong side of the imminent price change.

**Stoikov (2018)** formalizes the alternative. The *micro-price* is defined as the expected
future mid conditional on the current state of the book, `E[m_{t+τ} | I_t, s_t]`, where `I_t`
is the queue imbalance at the touch and `s_t` the spread — the unique value that makes the
estimator a martingale with respect to that information set. The practical estimator is a
size-weighted mid,

```
micro = (bid · Q_ask + ask · Q_bid) / (Q_bid + Q_ask)
```

which leans toward the side with *less* resting size, on the reasoning that the thinner side is
the one that will be consumed. Unlike the mid, it is continuous in the book state and takes a
full range of values between the touches, which is precisely what a one-tick book otherwise
denies the model.

This matters in three places downstream, and it is worth separating them because they are
different claims.

First, **as an anchor**: if the reference price is biased, every quote inherits the bias, and
no amount of care in choosing γ or κ recovers it. Chapter 8 tests mid against micro-price
directly as the fair-value anchor for a thin-book quoter and finds the micro-price better on
four of five books — a small but consistent improvement, and the reason Part II's strategies
are anchored on it.

Second, **as a measurement instrument**: the whole of Chapters 5 and 6 quantifies adverse
selection as the price change following a fill, so the choice of reference price is not
cosmetic. The model-free markout of Contribution 59 is a statement about how fast the
post-fill reference price moves, and it would be a different statement under a different
reference.

Third — and this is the limit of the idea — **the micro-price is a better estimator, not an
edge.** What it predicts is the mid's own next value, from the book's own displayed state. That
is exactly the class of information Contribution 61 tests and finds already incorporated in the
price at which a maker is permitted to trade. Nor does it repair mark-to-mid accounting, the
third mirage of Chapter 5: a round trip is closed at an executable touch, and no improvement in
the estimate of fair value changes where a transaction can occur. The micro-price is the right
anchor for a quote and the wrong instrument for a valuation.

---

## 7. Equilibrium: Glosten–Milgrom, Wyart–Bouchaud, and the Price of Immediacy

The two results below are not about queue position directly — they are about what
*determines the spread* in a competitive market, and they supply the theoretical reason
Chapter 5's honest result is not merely "the queue model found a smaller edge" but "the
honest edge is, in expectation, zero or negative by construction."

The argument has a pre-formal statement that is worth quoting because it is the whole of Part I
in one sentence. Writing as Walter Bagehot, Treynor (1971) observed that a dealer's counterparties
divide into those who know something and those who do not, that the dealer loses to the first
group and must therefore be paid by the second, and that the dealer cannot tell them apart at the
moment of trading — so the spread is set to break even against the *mixture*. Everything below
formalises that, and Chapter 6 is an attempt to defeat it with information Bagehot's dealer did
not have: speed, book state, and ultimately the counterparty's identity.

**Glosten & Milgrom (1985).** In a market with a competitive (zero-expected-profit) dealer
and a mix of informed and uninformed order flow, the bid-ask spread is set exactly wide
enough that the dealer's expected loss to informed traders is offset by the spread captured
from uninformed traders. Writing `pi` for the probability that an arriving order is informed
and `E[|V - m|]` for the expected mispricing such an order exploits, the zero-profit half-spread
solves

```
(1 - pi) * delta        =        pi * E[ |V - m| ]
 \______________/                 \_________________/
  spread captured from             expected loss to
  uninformed flow                  informed flow

    =>   delta* = ( pi / (1 - pi) ) * E[ |V - m| ]
```

The quantity on the right is not under the dealer's control: it is a property of the information
environment. The spread is therefore not a source of dealer profit; it is a
transfer from uninformed to informed traders that *passes through* the dealer, sized by the
market's information asymmetry. A dealer who is too aggressive on the size of this transfer
attracts more uninformed flow but loses more to informed flow, and competition drives the
spread to the level at which these exactly cancel.

**Wyart, Bouchaud, Kockelkoren, Potters & Vettorazzo (2008).** This result translates the
same competitive logic to order-driven (limit order book) markets and connects it to
*volatility per trade*. If the quoted spread is wider than the typical price change between
consecutive trades, new limit orders can profitably queue in front of the existing best quote
and tighten the spread; if it is narrower, existing limit orders are picked off by the price
moves between trades faster than they are compensated by spread capture, and the spread
widens. The equilibrium spread is therefore pinned to the *volatility realized over the
timescale of one trade*:

```
delta*  ~  sigma_trade  =  sigma / sqrt(A)        (A = trade arrival rate)
```

equivalently `delta* = c * sigma / sqrt(A)` for a market-dependent constant `c`. Chapter 5
measures that constant directly on synthetic data with known ground truth and finds it stable at
`delta_be / sigma_$ ~ 76` across a tenfold range of volatility (Contribution 33), which is the
empirical content of this relation in this thesis. This is a spread-level restatement of the same zero-profit logic:
competitive liquidity provision earns the volatility it bears, not more.

**Grossman & Miller (1988).** Both results above explain the spread as a *cost* being
recovered — of adverse selection, or of volatility borne between trades — and both drive
liquidity provision to zero profit. Grossman & Miller supply the counterweight, and it is the
one classical result in this chapter that predicts a strictly positive expected return for
providing liquidity. Their market has a liquidity demander who must trade *now* and a finite
number `M` of market makers willing to take the other side and hold the position until the
natural counterparty arrives. Because those `M` suppliers are risk-averse and few, the demander
pays a price concession — the **immediacy premium** — that compensates them for the inventory
risk borne over the waiting interval. For CARA preferences with risk aversion `a`, a position of
size `Q` shared among `M` suppliers over a holding interval of variance `sigma^2`, the concession
per unit is

```
premium  =  ( a * sigma^2 * Q ) / ( M + 1 )        ~  1/M  for large M
```

Three readings matter here. It **scales with the risk borne** (`sigma^2 Q`), so it is
compensation rather than an edge. It **falls as 1/M**, so it is a function of how many
competitors arrived, not of how well anyone quotes. And it **vanishes only as M → ∞**: at finite
competition the competitive spread is strictly above the adverse-selection cost.

This reframes what the zero-profit results actually assert. Glosten-Milgrom's condition is zero
*economic* profit — a dealer compensated exactly for the risk and adverse selection they bear,
not a dealer earning nothing. On a book with hundreds of competing quoters, `M` is large, the
risk-bearing compensation is driven down to the point where it is indistinguishable from zero
at any measurable resolution, and the Wyart-Bouchaud spread is the whole story. On a book with
two or three makers at the touch, the same theory says the premium should be *measurable*. The
two families are therefore not in conflict; they describe the same market at different values
of `M`.

The practical consequence is a search instruction, and Part II follows it literally: to find
positive liquidity-provision returns, condition on the number of competing suppliers rather
than on the quoting formula. Chapter 8 tests this on books with `M` of two to three at the
touch, and the theory's comparative static — the premium should decay as competition arrives —
is what that chapter's bridge control measures directly, observing a single instrument's
premium fall from +32.4 bps to approximately zero over two months as its tail tightened.

**The combined prediction.** Read together, these results say that in a competitive market
the spread (Wyart–Bouchaud) and the fill-decay rate κ that A-S/GLFT take as a free input are
*the same equilibrium object viewed from two sides* — a market that has reached this
equilibrium has `κ ≈ 1/δ_be` where `δ_be ∝ σ/√A` is the breakeven half-spread. **κ is not
independent of σ**, as §2–4's models assume; it is pinned to σ by competition. A fixed-κ
quoter is calibrated to whichever σ prevailed when κ was estimated, and is *structurally*
miscalibrated — too aggressive, in the zero-profit sense — whenever σ has since moved.

One further wrinkle, specific to markets with a non-negligible tick size, is what happens
when this equilibrium spread is *narrower than one tick* — the smallest the exchange allows.
The spread cannot tighten further, so (as Chapter 5 develops at length, Contribution 33) the
zero-profit condition is instead enforced on a different axis: the depth of the queue at the
one-tick spread grows until the marginal (back-of-queue) order is the one that breaks even.
On such an asset, §5's queue-position rent and this section's spread-equilibrium condition
are not two separate phenomena — they are the same zero-profit law, enforced through whichever
variable (spread width, or queue depth) is free to adjust.

---

## 8. What Market Were These Models Built For? The Dealer Lineage

The preceding three sections catalogued, one assumption at a time, where the A-S/GLFT
formalism and the order-driven market part ways: fills gated by queue position rather than
by distance alone (§5), a reference price that a coarse book renders uninformative (§6), and
a fill-decay rate κ that competition pins to σ rather than leaving free (§7). This section
makes the case that these are not three independent oversights but a single one, visible in
the models' ancestry: **A-S is a dealer model, and the limit order book is not a dealer
market.**

**The lineage.** Avellaneda & Stoikov (2008) do not derive their framework from order-book
first principles; they explicitly adapt Ho & Stoll (1981), a model of a *dealer* — a single
intermediary who observes a reference price and quotes a bid and an ask around it, facing a
stochastic arrival of client demand. In Ho & Stoll's world there is no order book at all.
The intensity `λ(δ)` is the dealer's *private demand curve*: quote further from the
reference price and clients trade with you less often, but every client who trades does so
at your quote, because you are the counterparty they came to. Three structural features
follow, and all three survive intact into A-S and GLFT: **(i)** there are no competing
quotes in the model — the trade-off is only between the dealer's spread and the client's
patience, never between the dealer's quote and a better one displayed next to it;
**(ii)** there is no queue — a client's order cannot be intercepted by someone else's
resting order at the same price, so `λ(δ)` alone determines fills; **(iii)** price is
continuous — δ is a real number, not a multiple of a tick. The familiar picture is a
commodity or FX dealer quoted on request: the client calls to buy, the dealer looks at the
screen price and decides whether to quote one tick or ten above it. Everything the dealer
needs to know is the reference price and their own demand curve — which is exactly, and
only, what A-S's state and primitives encode.

**What the order book adds is precisely what §5–7 documented.** Transplant this dealer into
a lit order book and each of the three features above fails in a specific, by-now-familiar
way — and the reference price the dealer simply reads off a screen becomes, as §6 showed,
something that has to be estimated. Competition (i) is §7: the spread the dealer's formula wants to capture is an
equilibrium object that other liquidity providers have already bid down to the zero-profit
level, and κ — far from being a private demand curve — is the public residue of that
competition, pinned to σ. Priority (ii) is §5: at a shared price level the dealer is not
"the counterparty the client came to" but one order in a FIFO queue, and the fills that do
reach the back of the queue are adversely selected. Discreteness (iii) is the tick-size
wrinkle of §7 and the reason Guilbaud & Pham's formulation (§5) loses the closed form. Read
this way, the empirical failures documented in Chapters 4–5 — the GLFT spread that lands in
the momentum plateau whatever the calibration (Contribution 27), the γ that must be
inflated by orders of magnitude to move at all (Contribution 26), the honest-engine
zero-profit verdict itself (Contributions 30, 33) — are not defects being discovered
*inside* the model so much as a category error about its habitat: the model answers "how
should a monopolistic dealer quote?", and the backtest asks "what does a marginal,
queue-anonymous order in a competitive book earn?". Those are different questions, and the
zero-profit theory of §7 says the second has a known answer that no quoting formula can
improve.

**The literature's own trajectory corroborates the reading.** The most direct descendants
of the A-S/GLFT framework found their least-qualified applications not in lit order books
but back in dealer markets: optimal market making for corporate bond dealers and multi-asset
OTC desks (Bergault & Guéant, 2021; Guéant, 2016, pt. III) and for FX dealers internalizing
client flow (Barzykin, Bergault & Guéant, 2022, 2023). In an RFQ or streaming-quote market
the model's primitives are literally true: each dealer faces their own arrival process,
`λ(δ)` is estimable from that dealer's request-and-hit history, there is no queue, and
quotes are private. The framework did not fail and get replaced; it migrated home.

**The exception that proved the rule — twice.** This reading also reorganizes the fate of
the thesis's one apparent *positive* result. The OBI-conditional inside-spread placement of
Contributions 42–46 was, mechanically, the act of posting at a price level where no other
order rests: for the life of that quote the strategy would be alone at its price, facing the
arrival flow directly, subject to no queue — a momentary, self-constructed reconstruction of
the dealer's situation inside the order book. The mechanism appeared profitable precisely
and only when conditioned on a directional signal (the unconditional version is the `{B+}`
choice of §5, which buys fills but not favorable ones). Contribution 54, however, shows the
reconstruction was illusory: LINK's exchange tick was 0.01, not the 0.001 the experiments
assumed, so the price levels the strategy stood alone at *did not exist* — there was no
queue at them because no real order can rest at an invalid price, which is the dealer
premise counterfeited rather than recreated. On the true grid the mechanism collapses to the
equilibrium (exp 85), exactly as on the one-tick books where it was never available
(Contributions 43, 47). The corrected empirical statement is stark: **no book tested in this
thesis offers a price at which a quoter can stand alone**, and the dealer model
correspondingly never regains traction — its one apparent foothold was a phantom of the
price grid. The dealer-window reading survives as a *prediction*: on a book whose spread is
genuinely several true ticks wide, signal-conditioned inside-spread placement should work
for exactly the reasons developed here.

That test awaits data rather than an asset. Earlier drafts said it awaited "an asset the
dataset does not contain", which conflated the two: Contribution 75 screens the live Binance
USDT spot cross-section on spread measured in *ticks* as well as in basis points, and such
books exist. GLMR/USDT holds a spread of **7.0 to 11.5 true ticks on a 1.5 bps grid on every
one of seven consecutive days**, confirmed from exchange trade data independently of the
quote screen that found it, against LINK's 1.0 ticks on the same days. It is a centralised,
margin-enabled, retail-accessible book. What is missing is the tick-level quote history: the
venue publishes trades for free but not quotes, and Contribution 75 establishes that
reconstructing quotes from trades alone — accurate to 0.01 bps on BTC — **fails at the trade
density these books have**. So the prediction is now blocked on collecting a tape, not on
finding an instrument.

---

## 9. Synthesis: What This Chapter Predicts for Parts I and II

Five things follow from §2–7 that the rest of the thesis tests directly. The first three
concern Part I, and predict a zero; the last two concern Part II, and predict where that zero
is escapable.

1. **A-S and GLFT, calibrated to a fixed (κ, σ, A) and run against a price-only fill model,
   should be profitable** — they are explicitly the solution to the profit-maximization
   problem under exactly that fill model (§2–3). Chapter 4's "apparently profitable" results
   are therefore the *expected* output of this theory, not a surprise — the open question is
   what the price-only fill model is silently assuming away (§5).

2. **If §5's price-time-priority point is what the price-only model assumes away, then
   re-fitting the same strategies against a queue-position-aware fill model should remove
   the profit** — not necessarily to exactly zero (real markets are not in perfect
   equilibrium at every instant), but toward the zero-profit benchmark of §7. Chapter 5
   tests this directly.

3. **§7 predicts *why* the result of (2) should be zero/negative rather than merely smaller**:
   a fixed-κ quoter calibrated from historical data is, by the Wyart–Bouchaud argument,
   calibrated to a stale σ the moment volatility changes — and §4 already found that BTC and
   LINK's fill curves are *not* the clean, σ-independent exponentials §2–3 assume. Chapter 5
   (Contribution 33) closes the loop: it derives the breakeven spread `δ_be ∝ σ` directly from
   data and synthetic ground truth, and shows the honest-regime result is this equilibrium
   condition being satisfied, not violated.

To these, §8 adds a fourth, about where any *positive* result should be found:

4. **If the dealer-lineage reading of §8 is right, surviving positive performance should be
   confined to the times and places where the order book locally reproduces the dealer
   setting** — assets whose spread leaves room to stand alone at a price level, and quoting
   policies that claim that position selectively rather than unconditionally. Chapters 5 and 6
   confirm the prediction's negative half exhaustively: on every centralised book tested no
   such place exists, and no positive performance survives — including the apparent
   counter-example (Contributions 42–51), which turned out to be standing on price levels the
   exchange's grid did not contain (Contribution 54). The affirmative half is no longer
   untested. Chapter 8 supplies the asset class the earlier data did not contain — books whose
   spreads are genuinely several true ticks wide, with two or three makers at the touch — and
   there the prediction holds: the spread exceeds the adverse-selection cost, on an
   inventory-aware round trip, at base fees.

And §7's third result adds a fifth, which is the sharper version of the fourth:

5. **The immediacy premium should be found by conditioning on the number of competing
   suppliers, not on the strategy.** Grossman-Miller's `1/M` scaling makes competition, rather
   than quoting skill, the state variable that determines whether liquidity provision pays.
   This predicts three things that Part II tests separately: that a screen over instruments
   ranked by touch competition should find positive books where a screen over strategies does
   not (Chapter 8's route-5 screen); that the premium should *decay* as competition arrives,
   observable as a time series on a single instrument (Chapter 8's bridge control); and that
   the horizon over which adverse selection is realised should track the venue's own repricing
   speed rather than any universal constant (Part II's organising law, measured from about
   15 ms on Binance to beyond ten seconds in the Hyperliquid tail). §6 adds a rider: on the
   coarse books where `M` is small, the fair-value anchor matters most, so the micro-price
   should outperform the mid there — which is where Chapter 8 finds it does.

The theory in this chapter is therefore used three times in the thesis: first, conventionally,
as the source of the strategies under test (Chapter 4); second, as the explanation for why
those strategies' honest performance comes out the way it does (Chapters 5 and 6); and third,
as the map that says where a positive result could still exist and how to look for it
(Part II) — the same formulas, read for what they assume rather than what they prescribe.
