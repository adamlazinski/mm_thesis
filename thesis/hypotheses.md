# Hypothesis Register

The full space of hypotheses tested (and pending) across the project, organized by theme.
This is the thesis's organizing skeleton — update the status markers as results land.

**Status:** `✓` confirmed · `✗` refuted · `◐` true-but-nuanced · `⧖` pending data ·
`⊘` **retracted or superseded by a later contribution**

Cross-references point to numbered entries in [contributions.md](contributions.md)
(C1–C75) and to experiment folders. The `→` marker on each section head gives the chapter that
now carries it.

**Reading the `⊘` entries.** Four entries below — plus the meta-hypothesis itself — were
positions this project held and later work removed. They are kept rather than deleted, because
the register's value as evidence depends on showing what was believed and when. The two largest
are the directional-skew arc (§H) and the cross-venue null (§F), and both were overturned by
measurement rather than by argument. Two further retractions are recorded inside entries rather
than as entries: the defended maker (§K, C64) and a depth-conditioned anchor rule that improved
in sample and failed out of sample (C66).

---

## A. Classical market-making models (Avellaneda-Stoikov & GLFT) → Ch2, Ch4

- `✗` **A-S inventory skew is meaningful on crypto at standard γ.** No — σ² is so small that γ must be
  ~1000× larger than the equity-literature value; the hardcoded ×1000 factor was a cross-asset
  calibration bug (catastrophic on LINK, whose σ² is ~40,000× BTC's). *(C3, C26)*
- `✗` **The fill curve is exponential (the GLFT premise).** No — BTC has a two-component structure with a
  momentum floor `A_mom`; LINK is a step function (flat inside the spread, flat outside). *(C6, C15)*
- `✗` **GLFT's ergodic inventory management beats A-S.** No — on LINK, flat A-S beats GLFT, and more
  decisively once the closed form is implemented as published: the search winner rerun on the
  corrected formula earns +$25.44/day against the mis-transcribed +$88.56 and the flat control's
  +$149.45, so the control wins by 5.9× rather than 69%. The formula also blows up at LINK's low
  κ via `(1+κ/γ)^(1+κ/γ)`. *(C17 + 2026-11-19 addendum, C27, C28)*
- `✓` **The correctly specified GLFT half-spread prices itself to the competitive zero.** Mean markout
  per fill falls from +1.270 bps (mis-transcribed) to **+0.055 bps** (corrected) — the policy,
  solved properly, quotes where a fill earns nothing after adverse selection. The error had been
  flattering the model by making it accidentally too wide. This is Ch6's conclusion arriving in
  Ch4 by a different route. *(C17 addendum)*
- `◐` **The A-S optimal spread is derivable from κ.** Yes — and for LINK it collapses to touch-posting
  (`2/κ ≈ 1 tick`); the "flat MM" is the formula's own recommendation, not a simplification. *(C25, C28)*
- `✗` **Inventory skew adds value.** No on LINK — fills are sweep-driven, uncorrelated with inventory
  state, so skew only reduces inventory-unwinding fills without protecting against adverse sweeps. *(C28)*
- `✗` **Solving the HJB numerically for the true (two-component) intensity rescues the models.** No — the
  numerical solution confirms the linear-decay calibration's limits rather than escaping them. *(C38)*
- `✗` **Multi-asset closed forms matter on correlated crypto pairs.** No — correct for the setting
  (LINK spot/perp, ρ = 0.76, net-inventory weight 0.85) and empirically inert: the cross-asset skew is
  ~0.04 ticks at calibrated γ and quantizes to zero on a one-tick grid. *(Ch2 §3)*

## B. The queue-priority verdict (the MM unifier) → Ch5 §2

- `✗` **Low-frequency MM (sit, modify only on risk change) climbs the queue and escapes the priority
  problem.** No — at-touch under the L2 queue model, risk-gated sitting does not beat mid-chasing; all
  configs sit at the ~$0.6–0.8/day noise floor. The standing queue is too deep to climb through ordinary
  flow; patience does not substitute for priority. *(C32, exp 56)*
- `✗` **Deep-limit reversion MM (post 50–500t out, bet on reversion) escapes both gates.** No — reversion is
  a shallow near-touch phenomenon (8–50t, ~+1 tick); it vanishes by ~50t and turns strongly negative beyond,
  monotonically worse with depth, with an explosive left tail (LINK p5: −20t→−2,611t). BTC negative at all
  depths. Mechanism: *adverse selection by selection* — a move large enough to reach a deep limit is
  selectively informed, so it continues. Robust to fill-time censoring. *(C32, exp 57)*
- `✗` **Backtested MM profit is retail-accessible.** No — every profitable MM run sits in a quote regime
  the fill model misprices. Inside the spread the orders were placed off the venue's $0.01 grid and would
  have been rejected (C54); at the touch the price-only rule grants priority over the ~8,600-LINK natural-bid
  queue that the order has not earned (41×, C20). *(C20, C30, C54)*
- `✗` **Some regime/parameter makes honest MM positive.** No — regime-conditional honest markout found
  only one positive cell (high-vol overshoot-catch, +0.38 bps, ~$0.01/day), economically negligible. *(C30 addendum)*
- `◐` **Honest MM (outside-spread / L2-queue-modeled) is viable.** Breakeven — the price-only model
  overstates touch fills 41× and total PnL ~2.4×; realistic queue position pins PnL at a sub-$1/day noise
  floor with negative markout. On the corrected engine the honest number is **−$9.78/day (1 s),
  −$2.87 (10 s), +$1.35 (30 s)** against a foresight ceiling of $28.62–$47.24 — negative before
  fees at short horizons. *(C20, C29, C30, C34)*

## C. Asset structure — the organizing axis is relative tick size → Ch4 §7, Ch5 §7

- `✓` **Relative tick size, not the asset name, is the organizing axis.** Where the spread is free to move
  (BTC) competition compresses it to breakeven and the equilibrium is enforced on the *spread axis*; where
  the tick floors the spread wider than breakeven (LINK) it is enforced on the *queue axis*. One law, two
  axes. Confirmed independently from markouts alone. *(C30, C33, C52, C59)*
- `⊘` **LINK's "10-tick" spread supports the cycling edge; BTC's 1-tick cannot.** Retracted in its stated
  form: LINK's exchange tick was $0.01, so its spread was **one** true tick, not ten. The axis above
  survives; this instance of it does not. *(C16, C24 → superseded by C54)*
- `⊘` **The LINK edge is structurally stable (9-month zero-shot transfer).** The transfer is real and
  reproducible, but what transferred was the queue rent at prices the exchange would have rejected. The
  surviving at-touch baseline is the equilibrium (−$0.24/day at 10 ms). *(C19, C30 → superseded by C54, C42)*
- `✓` **The spread-width gate is real** — identical strategy, notional-matched: LINK +$99/day vs
  BTC −$133/day. Read post-C54, this is a statement about where the *artifact* can form, and its honest
  counterpart is §K's competition gate. *(C52)*

## D. Reinforcement learning → Ch4 §6

- `◐` **RL beats A-S on LINK.** Yes by ~5% in PnL/day (+$2.16), but it's the same inside-spread artifact plus a
  genuine learned regime-dependent halting behavior. *(C23, C30)*
- `✓` **RL transfers across regimes.** LINK zero-shot to Apr 2026, no recalibration. *(C23)*
- `✗` **DQN beats TabularQ.** No — low-data regime (17 IS days); the simpler tabular representation wins. *(C23)*
- `✗` **RL works on BTC.** No — the 19-action space (3–9 ticks) all lands outside BTC's 1-tick spread, so
  every fill is pure adverse selection and the value function gets no positive signal. *(C24)*
- `✗` **RL discovers a genuine (non-artifact) edge.** No — it leans into the queue artifact *harder* than the
  hand-tuned configs, which is the clearest single sign that what was being optimised was the simulation.
  *(C30)*
- `✗` **A causal RL policy over observable state profits under the honest fill model.** No — paired
  demonstration: the same TabularQ overfits to +$58/day under the no-queue artifact model but cannot beat the
  ±$1/day noise floor under L2-queue even memorizing 3 days × 200 epochs; a continuous-state DQN learns to
  halt. *(C30, C33, exp 58)*
- `◐` **In-sample honest profit exists at all.** Yes, but only with FORESIGHT — a perfect-foresight oracle
  keeping only positive-markout fills earns ~$29–47/day against a causal result that is negative
  before fees at short horizons. The edge is real, and
  information-gated. *(C34, exp 60)*
- `◐` **RL can win on the honest engine.** Once: a DQN cancel-controller degrades more gracefully than the
  hand-written rule under regime shift — the first honest-engine RL win in the project, but on the
  mechanism C54 then retracted. *(C53)*

## E. Trend-following / taker → Ch6 §3, Ch7 §6

- `◐` **Momentum (return autocorrelation) is taker-exploitable.** Signal real, ~1 bps, below fees. *(C1, C31)*
- `◐` **OBI predicts direction exploitably.** Real (~1 bps), the single best own-book signal, but below
  fees. *(C22, C31)*
- `✗` **Overshoot-catch (fade large sweeps) works.** No on BTC — sweeps *continue* (informed), fading loses;
  only a negligible positive cell on LINK. *(C30 addendum, C31)*
- `✗` **Selectivity / conviction / hold raise the per-trade edge.** No — capped ~1 bps; the momentum edge
  actually *decreases* with selectivity (latency adverse selection on the biggest moves). *(C31)*
- `✗` **Latency is the binding constraint for the taker.** No — ~1 bps even at 10 ms; the edge plays out over
  seconds, not a sub-second pop. *(C31)*
- `✗` **ML (XGBoost on 8 features, strict OOS) beats simple signals.** No — marginally worse than plain OBI
  despite genuine directional skill (AUC 0.75); OBI saturates the tradeable predictability. *(C31 addendum)*
- `✗` **Own-venue momentum clears the toll on a fast venue.** No — it beats random entry on every tight book
  (so the signal is real) at +0.8 to +1.9 bps against a 2.8 bps toll, and is negative in every cell. This is
  the control that isolates §K's cross-venue mechanism. *(exp 116)*
- `◐` **The fee tier is the binding constraint for the taker.** Binding, but *crossable* when the signal is
  large enough: the same venue and fee schedule that kills own-venue momentum admits the cross-venue
  dislocation taker at the 1.4 bps tier and refuses it at 4.5 bps. A gate, not a wall. *(C31, C63)*

## F. Spot vs perpetual, and the cross-venue question → Ch6 §3, Ch7

- `✓` **Perp spread is tighter than spot.** Confirmed LINK April (30d): perp $0.001 (1 tick) vs spot $0.01
  (1 true tick, at 10× the dollar width). *(exp 54, exp 61)*
- `✓` **Perp passive MM behaves like BTC (tight → loses).** Confirmed directly, not only mechanistically:
  the LINK PERP honest baseline is **−$74.94/day**, and OBI skew acts there as post-only gating rather than
  as inside-spread placement, because a 1-tick spread leaves no room. *(C47)*
- `⊘` **Cross-venue spot↔perp lead-lag yields no exploitable signal (θ = 0, contemporaneous).**
  **Superseded.** The θ = 0 finding was a resolution artifact of a 100 ms correlation grid; on captured data
  the perpetual **leads spot by 40–100 ms**, event-level and placebo-proof. The escape still closes, but for
  the opposite reason: the signal is real, out-of-sample robust, and its optimal use nets **+$0.13/day** —
  the market has priced the lead into the spread exactly. *(C36 → superseded by C56, C57, C60)*
- `✓` **A venue-level lead exists somewhere in the captured universe.** Exactly one: the centralised complex
  leads Hyperliquid by 200–500 ms. The 25 pairs showing it are one relationship times the market factor;
  Hyperliquid's own assets are contemporaneous with each other, and Binance↔Coinbase self-validates at 0 ms.
  *(C63, exp 110)*
- `✓` **Funding rate is a queue-independent carry return.** Confirmed — and it is the purest form of being
  paid to bear a risk rather than to predict: a contractual cash flow, +5.4% to +7.8%/yr net of Binance on
  all four majors. *(C67)*
- `◐` **Lower perp fees make the taker viable.** Not for own-venue signals (exp 116, negative at every
  tier); yes for cross-venue dislocation, at the high-volume tier only. *(C63, exp 116)*
- `✗` **Perp order flow is a usefully incremental signal for spot quoting.** Real but mostly redundant with
  spot OBI, weak and slow-building; as a secondary skew term it *dilutes* an already near-optimal spot-OBI
  skew, and as defensive widening it reproduces the same negative. *(C39, C40, C41)*

## G. Methodology / cross-cutting → Ch3 §7

- `✓` **Kappa estimation:** execution-aware (Approach B) and crossing-intensity (Approach C) beat the
  unconditional market-distance estimate (Approach A). *(C5, C25)*
- `✓` **Backtest fill-model optimism is quantifiable** via an L2 queue-clearing model. *(C29)*
- `✓` **The engine under-modeled latency adverse selection (fixed).** Marketable-on-arrival orders are
  takers that cross and bypass the same-side queue, not patient makers at a stale limit. Correcting this
  turns the honest at-touch LINK MM from ≈breakeven to −$7.93/day at 100 ms, 0/30 days positive.
  *(C30 corrected-engine addendum, exp 62)* — **note:** −$7.93/day is superseded as *the* honest number by
  C42's **−$0.24/day at 10 ms**; speed restores latency tolerance, so the 100 ms figure measures the
  latency penalty rather than the equilibrium. *(C37, C42)*
- `✓` **Adverse selection is structural at the requote frequency** (post-fill markout analysis). *(C1, C12)*
- `✓` **The engine + A-S/GLFT are sound (synthetic ground truth).** Constant-value world books closed-form
  spread capture to floating precision; fed true σ both strategies profit and widen ∝σ; they lose only to
  the σ² short-gamma cost a too-tight spread cannot cover. Honest-regime breakeven is not an engine bug.
  *(C33, exp 59)*
- `✓` **Honest MM breakeven is a zero-profit equilibrium, not bad data.** Breakeven half-spread δ_be ∝ σ
  (Wyart–Bouchaud) ⟹ market-clearing κ ∝ 1/σ, with δ_be/σ_$ constant at ≈76 across a tenfold volatility
  range; on large-tick LINK the same law is enforced via queue depth (= the C30 rent). *(C33, exp 59)*
- `✓` **Regime determines profitability more than model or parameters** (May vs June 2025). *(C13)*
- `✓` **Vendor tick metadata must be validated against the venue's live feed.** The single most expensive
  methodological lesson in the project: a backtest quoting on a finer grid than the exchange's manufactures
  phantom room inside the spread where no real order can rest. Signature: a spread pinned at a constant "N
  ticks" with every price on a coarser sub-grid. *(C54)*
- `✓` **Correlation-based lead-lag is not robust to the choice of clock; large-event studies are.** Exchange
  stamps and a common local receive clock disagree by hundreds of milliseconds on cross-venue pairs. The
  correlation measure attenuates (errors-in-variables); the ≥5 bps event study is indifferent, and survived
  the recomputation by *improving*. Every cross-venue claim is validated on the common clock. *(C63)*
- `✓` **Per-fill mark-to-mid can invert under an inventory-aware round trip.** +1.01 bps per fill became
  negative once the paired exit had to clear at an executable touch against a maker filled *to* its cap.
  *(C64)*
- `✓` **Pre-registration and placebo controls change conclusions.** A wallet-shuffle placebo, an anti-signal
  control, a matched-frequency regime placebo, and a prediction registered in version control before the
  data was examined each either validated or killed a result that raw comparison would have passed.
  *(C60, C62, C66, exps 114–115)*

## H. The directional-skew arc, and its retraction → Ch5 §3

The project's one sustained apparent exception, built over C39–C53 and removed by C54. Retained in full
because the seduction and the retraction are both evidence.

- `⊘` **OBI-conditional inside-spread placement breaks the equilibrium on LINK.** Appeared confirmed across
  an unusually thorough campaign: asymmetric alpha grids with superadditive sides (C48), a one-sided-quoting
  null showing the continuous skew already implements adverse-side avoidance (C49), a recompute/requote
  decoupling at 10 ms (C50), a **fresh 182-day out-of-sample window** on untouched data at +$80/day (C51),
  a spread-width gate (C52) and a fee gate (C53). **Retracted:** every placement was at a price off the
  exchange's $0.01 grid. Rerun at the true tick, +$0.36/day. *(C42, C44–C46, C48–C53 → C54)*
- `✓` **What survived the retraction.** The at-touch baselines quote real book prices, so C42's
  −$0.24/day equilibrium at 10 ms stands, as do the queue verdict (C29/C30), the zero-profit law (C33), all
  BTC results, BTC-PERP (C43) and LINK-PERP (C47). *(C54)*
- `✓` **The framework predicted the corrected outcome before it was measured.** A true one-tick LINK must
  behave like the one-tick perpetual (C47) — and it does (exp 85). *(C54)*
- `✓` **Fill realism is regime-dependent in a way that explains the whole arc.** Inside-spread, at-touch and
  outside-spread placements are three different physical situations, and the price-only model is exactly
  correct in the first, wrong by 41× in the second, and wrong by ~18× in the third. *(C46, C20)*

## I. Accounting: the five mirages → Ch5

- `✓` **Mirage 1 — queue priority.** A price-only fill model grants absolute priority at a *shared* price,
  overstating touch fills 41-fold and collapsing +$33/day to ~$1 under L2 clearing. It does **not** explain the
  inside-spread regimes, where a better price carries genuine priority and the two fill models agree exactly —
  those are Mirage 2. *(C20, C29, C30)*
- `✓` **Mirage 2 — prices that do not exist.** A mis-specified tick grid manufactures room inside the
  spread. *(C54)*
- `✓` **Mirage 3 — mark-to-mid.** Overstates at the level of a single fill, and more severely at the level
  of a position. *(C60, C64)*
- `✓` **Mirage 4 — fee tiers a strategy's own volume cannot earn.** *(C53, C63)*
- `✓` **Mirage 5 — the winner's curse in maker fill selection.** The fills a maker gets are selected against
  it, so measuring fill quality on realised fills alone is not neutral. *(C59, C61)*
- `✓` **All five bias the same direction, and the residue after removing them is the equilibrium.** Ch4's
  +$154/day becomes approximately zero — negative before fees at short horizons — with a negative
  mean markout and 35.9–48.2% of fills profitable. *(C33, C34)*

## J. Information: the four instruments → Ch6

Each instrument asks whether a different *class* of information opens the gate. All four terminate at zero
rather than below it, which is the register's single most important pattern.

- `✓` **Adverse selection is measurable model-free from the tape alone.** The maker's realised half-spread
  is negative within 100 ms on all four books; the protective window is 75–87 ms on large-relative-tick
  books and ≤15–20 ms on small-tick ones, and it coincides with the perp-lead clock. *(C59)*
- `✗` **Instrument 1 — being faster opens the gate.** No. Rerun 2026-11-20 as a matched 2 × 3 grid
  (10 ms / 1 ms × front / mid / back of queue, both captured days) after the earlier sweep was found
  to have the queue direction *inverted* — the engine computes `queue_ahead × fraction`, so qf=0.0 is
  the front — which meant true front-of-queue had never been run at 1 ms. It has now: the full
  co-location package earns **+$0.38/day**, breakeven rebate 0.04 bps, and the whole grid spans
  $1.70/day. A 15 ms gate already fires inside a 40–100 ms lead. *(C60 colo addendum, rerun)*
- `✓` **…and 1 ms is actually *worse* than 10 ms.** Averaged over queue positions, −$0.40/day worse: at a
  1 ms requote cadence the quotes churn and shed the queue position they just bought. *(C60)*
- `◐` **Queue position orders the result where latency does not — but not with a stable sign.** At 10 ms:
  front −$0.03 → mid −$0.06 → back −$0.57. Yet the ordering **reverses by day** (10 Jul front best, back
  −$5 to −$6; 12 Jul back best at +$3 to +$4): being at the front means taking more of the marginal fill,
  and on this book that fill is sometimes the one you did not want. The selection mechanism of the broken
  gates, visible as a sign flip. *(C60)*
- `✗` **Instrument 2 — observable state isolates benign flow.** Toxicity is genuinely rankable by flow,
  imbalance, volatility and intensity, and the cleanest quintile is still negative at a **zero** fee. *(C61)*
- `✗` **Instrument 3 — counterparty identity isolates benign flow.** The strongest sorting instrument that
  can exist, available only because Hyperliquid discloses both wallets: it separates flow at the **100th
  percentile** against a wallet-shuffle placebo, and the benign pocket is **+0.15 ± 0.20 bps** across
  ten asset-days — an order of magnitude below the cheapest 1.0 bps maker fee. *(C62)*
- `✗` **Instrument 4 — a price-process regime filter works.** No — a matched-frequency placebo reproduces
  the entire apparent improvement. *(exps 114–115)*
- `◐` **A real, placebo-proof, OOS-robust signal nets a positive return.** No: the sharpest signal in the
  project, used optimally, nets **+$0.13/day** against a ~$5 spread. Avoiding the adverse fills forfeits
  exactly their spread revenue. This is the strongest form of the zero-profit statement the thesis makes.
  *(C60)*
- `✓` **The three premises the verdict rests on are measured, not assumed.** One-tick modal spread,
  cancellation as roughly half of all touch deaths, spread self-repair in ~100 ms, hollow touch as a
  small-tick phenomenon, and `queue_fraction = 0.5` inside the identifiable band. *(C55, C58)*

## K. Structural positions: what the boundary pays → Ch7–Ch9

- `✓` **Renting a slow venue's clock pays.** +4.8 to +5.8 bps per event, two days, two independent leaders,
  priced at executable touches on both legs, 85–96% hit rate, median ≈ mean, and it survived the
  common-clock recomputation by improving. *(C63)*
- `✓` **…and it is bounded on exactly three sides.** Below a 5 bps threshold the large population is
  decisively negative; it is negative at the 4.5 bps base taker fee; and the touch holds only $1.4k–$8k at
  event times because Hyperliquid's own makers withdraw on the same signal. The capacity bound is the
  *answer* to why a public-data edge persists. *(C63)*
- `✗` **The exit leg is the binding capacity constraint.** It looked like it should be — the touch is thin
  because makers withdraw on the same signal — but no. Capping both legs at `min(entry, exit, cap)`
  changes the BTC result by at most 7%, because the exit is five seconds after the event and the
  median exit touch holds $0.2–0.7M against an entry touch of $1.3–8.5k. The withdrawal is a
  tens-of-milliseconds reaction; the hold is two orders of magnitude longer. Capacity is set on
  entry. *(C63 addendum, 2026-11-19)*
- `✓` **The immediacy premium exists where competition is thin.** Four of six tail books clear **base** fees
  on an inventory-aware round trip over five days, residual liquidated across the closing spread
  (HMSTR +13.36 bps, USUAL +12.65, ZORA +7.42, CELO +3.33; VINE +0.63 and EIGEN −1.16 do not).
  Only EIGEN is persistently negative, and the per-coin cross-section supports the spread-width
  reading only weakly (ρ = 0.60, n = 6). *(Corrected 2026-11-16; terminal-mark audit 2026-11-19;
  see C66.)* *(C66)*
- `✓` **…and it is not an artefact of the terminal mark.** This was the live alternative explanation:
  the residual position sits at the ±$2,000 cap on most coin-days, so a mid mark could have
  manufactured the whole result. Pooled over thirty coin-days the round trip is +6.36 bps
  mid-marked, **+6.04 liquidated** and +6.05 on matched volume alone — the mark carries ~5%, not
  the result, because the residual's *size* is large (100–1,000 bps of notional) while the
  *marking error* on it is only half a spread. One reclassification: VINE's positive figure was
  entirely terminal mark. *(C66)*
- `◐` **…but it is a portfolio property, not a per-instrument one.** Per-coin P&L is sign-unstable day to
  day; the equal-weighted basket is positive on 5/5 days of the original sample and 4/4 of a
  **pre-registered** replication on disjoint coins, with micro-price ≥ mid on 3/4 — a majority,
  which is what was registered. All hold under liquidation and on the venue's tick grid; micro ≥
  mid was 4/4 before the grid correction. *(C66)*
- `✗` **Holding out for a wider exit after a fill beats flattening.** No — and it is the cleanest
  survivorship trap in the thesis. Quoting the exit 2/3/4x out instead of 1x loses monotonically
  (+$35 → +$9 → +$3 → −$11/day, micro anchor, 30 book-days), because the exit does not fill,
  inventory pins at the cap and the adding side stops too. **But per completed round trip it earns
  5x more** (+$14.67 vs +$2.85): the rule does what it was meant to, completes 20x fewer trips,
  and its per-trip figure is conditioned on the trips that *closed* — 29/30 book-days for the
  control against 9/30 for the patient version. In A-S terms this is negative γ, a quadrant the
  project's sweeps (5e-5 to 3.7e4, all positive) had never sampled. *(C69)*
- `✗` **…and a time stop repairs it.** No. Crossing out after 60s restores the trip count (8.6 → 257/day)
  but **254 of those 257 exits are crossings rather than fills**, so the strategy pays the spread on
  98% of its unwinds and margin collapses to ≈0 (−$12.50/day against the control's +$35.39).
  Patience fails because the exit does not fill; impatience fails because crossing costs the
  spread; no horizon in between recovers the control. *(C69)*
- `✓` **…and its magnitude is priced by competition, not by technique.** The bridge control is the cleanest
  evidence in the thesis: USUAL, same coin and same strategy, fell from **+32.4 bps in July to
  −1.0 bps in August** (15 of 16 configurations fall; median 16.6 bps) as the tail's widest spread
  compressed from 56 to 14 bps. The decay *survived* the tick-grid correction by growing, from a
  23.4 bps fall off-grid to 33.4 on-grid. **Caveat:** USUAL is a 1.0–1.2 tick book in both
  windows, so competition arriving and the grid tightening underneath it are not separable here.
  *(C66)*
- `✓` **The adverse-selection horizon is the venue's repricing clock.** 15 ms (Binance BTC) → 75–88 ms
  (large relative tick) → 0.46 s (CB LINK perp) → 1.3–4.2 s (HL LINK) → 6.2 s (HL EIGEN) → >10 s,
  never crossing (HL tail). Part II's organising law, and the reason Ch7 and Ch8 are one
  observation from two sides. *(C59, C66)*
- `✗` **The ordering is a sampling artefact of the freshness gate.** It was the obvious objection — the old
  rule dropped a trade when no quote arrived within 0.5 s of *t + h*, keeping as little as **26%**
  of the thin books' trades at ten seconds, and the attrition was worst exactly where the long
  readings came from. Redone with carry-forward quotes and retention reported per horizon, every
  crossing moves **later and none earlier**, because the trades the gate kept were those in busy
  periods and so repriced faster: the gate had been flattering the slow books. The law's span
  widens from ~2 orders of magnitude to nearly 3. *(C59/C66 addendum, 2026-11-19)*
- `✓` **Cross-venue funding carry pays, and the basis is the actual risk.** +8.4%/yr at a gross Sharpe ≈1.26
  on BTC where the basis happened to help, ≈0 on LINK where it did not; basis volatility 7–12%/yr against a
  ~7% funding signal, so any short window measures the basis. Costs invert: 5.6 bps round trip amortises to
  +0.68%/yr monthly and **20%/yr churned daily**. *(C67)*
- `✗` **Intraday cointegration between correlated majors is tradeable.** No — five of ten pairs pass a
  significance test (itself a finding about multiple testing), and the trade loses 6–12 bps because a
  45–140 minute reversion does not cover an 8.6 bps round trip. *(C67)*
- `✗` **Maker withdrawal is tradeable.** The lead is real on a slow venue, and sub-toll. The defended maker
  built on it is retracted under inventory-aware accounting. *(C64)*
- `✗` **The flow-analysis family yields anything tradeable.** Closed: institutional meta-order drift — the
  best-documented flow effect in the literature — is priced to within **0.06 bps** of the fee wall.
  *(C65)*
- `✗` **Premium-gating stacks with the dislocation trade.** Clean null — Hyperliquid's premium is ≈ −dev, a
  slower read of the same quantity, because the oracle is built from centralised prices. The dislocation
  taker and the funding carry are one object at two timescales. *(C63, C67)*
- `◐` **A cascade is simply "more of the same", only worse.** No — and this was the natural
  expectation. The one cascade in the data (2025-10-10, LINK 67.8% range, 13x median, the only
  >5x day in 242) is a **±7 standard-deviation day whose sign flips with configuration**: A-S
  +$141 (best day of its month, rescuing 36% of the month's loss), GLFT −$365 (worst day,
  destroying a profitable month). Being picked off often and cheaply beat being picked off
  rarely and expensively — a low adverse-fill rate was a liability. Every headline window in the
  thesis is calm (1.6–2.5x median), so the intervals of Ch3 §8 are conditional on no such day.
  *(C71)*
- `◐` **The cascade tail of the *carry* book.** Measured, and it survives. The earlier entry here
  said the quantity was unmeasurable with the data in hand; that was wrong, because both legs are
  published at **daily** resolution back to 2023 and daily is the mark a monthly-rebalanced book
  bears. Over **1,058 days containing three cascade days**, the book earns +5.47 to +8.57%/yr with
  max drawdown 0.4–0.9%, and the worst cascade reading is SOL at −15.5 bps (−2.2σ, 10th worst of
  1,058, ≈ eight days of carry) while LINK on the *same* event returned +16.4 bps. Two of C67's
  numbers were short-window artifacts: LINK's −8.6%/yr adverse basis drift is **+0.01%/yr** over
  three years, and the 6.6–11.9%/yr basis volatility is **1.09–1.58%/yr** at the daily mark.
  **The mechanism inverts** — the cascade loss arrives through the funding rate flipping sign
  (SOL −31.0 bps of funding), not through the basis, which moved only −6.4 to +12.1 bps.
  *(C74, exp 121)*
- `⧖` **The intraday liquidation tail.** What is left of the above, and genuinely unreachable from
  the data in hand. A leveraged carry book can be auto-deleveraged on an intraday excursion that
  leaves no trace in a daily close, and auto-deleveraging is what Hyperliquid did on 2025-10-10.
  Two attempts to reach it failed and both are recorded: the hourly `premium_HL − premium_BN`
  proxy does not track the realised basis (correlation 0.08–0.29 on changes, residual SD exceeding
  the signal), and the daily high/low bound is vacuous (median width 625–1,164 bps against a ~5 bps
  basis, because the venues' extremes are not simultaneous). Needs intraday cross-venue capture
  through an episode. *(C74)*

## L. Other asset classes and remaining gaps

- `✗` **Options market making (take gamma/vega inventory, hedge delta) works.** No — it fails on Deribit
  even at a hypothetical **zero** maker fee, so no fee schedule rescues it. *(exp 112)*
- `✗` **Implied volatility exhibits exploitable autocorrelation.** No — the large negative lag-1
  autocorrelation (−0.26 to −0.37) in a pooled ATM-IV series is a **composition artifact** of mixing
  strikes and expiries; per-instrument it is +0.012/+0.036, i.e. zero. *(exp 113)*
- `◐` **A genuinely wide-spread *centralised* book behaves like the Hyperliquid tail.** Half
  answered: the **book exists**, which earlier entries here denied. Screening the live Binance USDT
  spot cross-section on spread in *ticks* as well as bps, **7 of 359 books quote 7.0–39.0 true
  ticks wide on fine (0.8–2.3 bps) grids** — GNO, GTC, GLMR, SPK, FF, EDEN, DYDX — six of them
  margin-enabled and all retail-accessible, against BTC and LINK at exactly 1.0 ticks. GLMR's
  width is confirmed on seven consecutive days from independent trade data (7.0–11.5 ticks, median
  8.0). Whether such a book *behaves* like the Hyperliquid tail is still untested, because the
  venue publishes trades for free but not quotes and the trades-only reconstruction **fails at
  these books' density** (exact on BTC at 1.43M trades/day, broken on LINK at 80k; candidates run
  3,279–51,557). A collection problem with a named target, needing neither an event nor a
  purchase. Incidental and general: **53% of the 359 books screened are one-tick books**, so
  Chapter 8's HMSTR trap is a property of crypto order books rather than of that sample.
  *(C75, exp 123)*
- `✗` **Ladder / multi-level quoting changes the verdict.** Tested 2026-11-25 and it does not — the
  prior was right. Over 30 book-days, **every one of ten ladder configurations' paired differences
  from the single-order control spans zero** (cluster bootstrap on coin; widest +$2.05
  [−$6.85, +$10.57]). The queue-priority argument applies per level, as C29/C30 implies. What
  per-book variation there is runs with grid fineness — gains on CELO (54.6 ticks/spread) and
  EIGEN, the one loss on HMSTR, the one-tick book where snapping leaves barely two distinct levels
  out of five nominal. A ladder needs a grid to stand on. *(C70)*
- `◐` **The market reacts to our own orders.** Every *simulation* is frozen-tape, but the reaction
  itself turned out to be measurable rather than needing a model: Hyperliquid reports the filled
  `maker_wallet` on every trade, so maker entry is a natural experiment. Over 1,057 book-hours the
  **median maker's fill rate scales as 1/M** (elasticity −0.913, CI [−1.014, −0.813], containing
  −1 exactly) — Grossman-Miller's `1/M` measured for the first time here. The **top** maker is
  insulated: fills fall at half the rate and **notional not at all** (−0.08, CI containing 0).
  And the fill model, checked against real per-wallet rates for the first time, runs at 0.82x the
  busiest real participant — but **1.4-3.0x on HMSTR**, a position nobody held. *(C72)*
- `⧖` **…and a queue-reactive simulator would add to that.** Unresolved, and now looks lower-value:
  its output would be a monotone function of assumed reaction parameters, where C72 measures the
  quantity directly. What remains unmeasured is the *dynamic* — whether competitors withdraw in
  response to our quote specifically, which entry data cannot separate from entry itself.

---

## Meta-hypothesis (the thesis's central claim)

The original formulation was a two-gate access claim:

> ~~Every real edge in crypto market microstructure is gated by a piece of professional infrastructure that
> retail lacks — queue priority for the maker, sub-1-bps fees for the taker. The signals are real; the
> access is not.~~

`⊘` **Superseded** — not refuted, but subsumed by something stronger. Infrastructure turned out to be one of
several ways to sit outside the equilibrium rather than the thing that defines it, and the claim's
"signal-blind" framing could not accommodate §J's result that a *real* signal, used optimally, also nets
zero. The current claim is in two parts:

> **1.** For a participant without co-location or a negotiated fee schedule, competitive liquidity provision
> on a lit crypto book earns a return **indistinguishable from zero** — argued, not proved, to be the enforced
> outcome of a zero-profit equilibrium rather than
> an accident of sample. Every apparently profitable backtest decomposes into one of five accounting errors
> (§I), and no class of information opens the gate: not speed, not observable state, not counterparty
> identity, not regime, and not the sharpest causal signal in the data (§J).
>
> **2.** Positive expected returns *are* available at the boundary of that equilibrium, and all of them are
> compensation for bearing a risk or occupying a structural position rather than for prediction (§K). Each
> is bounded by the thing that makes it available — capacity, competition, or an unmeasured tail — and each
> is as small as that bound permits.
>
> **In one sentence:** markets pay for risk-bearing and structural position, not for prediction a single
> participant can compute.

The supporting regularity, which is what makes this more than one dataset's result: **seven** genuine,
placebo-validated effects were measured at or just under the cost of acting on them — momentum (+0.8–1.9 bps
vs a 2.8 bps toll), OBI, the perpetual lead (+1.72 bps vs a 2–10 bps wall), meta-order drift (**within
0.06 bps** of the wall), maker withdrawal, wallet-level toxicity, and intraday cointegration. One such
coincidence is an observation; seven is a description of how the market allocates the returns to
information.

## Narrative arc

**Part I — the competitive zero.** Classical models fail on their own terms (§A) → but a degenerate flat MM
looks robustly profitable, and neither the formula nor a directional overlay nor RL improves on it (§C, §D)
→ which turns out to be a queue-priority artifact, one of five accounting mirages all biasing the same way
(§B, §I) → the residue has the shape theory predicts, and reads as the zero-profit equilibrium enforced
on the spread axis where the spread is free and the queue axis where the tick floors it (§G) → the taker
pivot needs no queue but is capped ~1 bps, sub-fee even with ML and even when fast (§E) → the cross-venue
lever looked closed on a contemporaneity finding that later proved to be a grid artifact; on captured data
the perpetual genuinely leads by 40–100 ms, and acting on it optimally nets +$0.13/day (§F) → four
independent instruments — markout, speed, observable state, counterparty identity — all terminate at exactly
zero (§J). Along the way the project's one celebrated exception, the OBI inside-spread arc, survived a
182-day fresh out-of-sample window and fell to a live-feed check of the price grid (§H).

**Part II — the boundary.** If the zero is exact, a positive return requires leaving the competitive game.
Three ways exist, and each is bounded by what makes it available: trading against a venue whose makers
reprice on a seconds clock (capacity-gated at a few thousand dollars of touch depth), providing immediacy on
a book with two or three makers (priced by spread width, and decaying to approximately zero in two months as
competition arrived), and being paid to carry a cross-venue basis (where the basis, not the funding, is the
risk, and the cascade tail is unmeasured) (§K). Options market making fails even at zero fees (§L). The
organising law of the second half is that **the adverse-selection horizon is the venue's repricing clock** —
the same quantity as Part I's relative-tick axis, seen at a different resolution.
