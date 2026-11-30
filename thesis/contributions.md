# Thesis Contributions

Empirical and methodological contributions from the implementation and analysis of
Avellaneda-Stoikov and GLFT market making on BTC/USDT and LINK/USDT tick data (CoinAPI,
Binance Spot, May–Jun 2025, Jun–Jul 2025, and April 2026).

> **Verification status (2026-11-19).** `scripts/verify_contributions.py` pools every number
> in the experiment JSONs each entry names and checks the entry's table cells and bold figures
> against that pool at 1.2% tolerance. Of the 75 entries, **51 name at least one experiment and
> are machine-checked**: 39 match every claim and 12 carry a small number of unmatched values. The flags are legitimate in every case inspected — derived
> quantities the pool cannot contain (C60's "edge" column is real minus placebo, e.g.
> −$0.48 − (−$6.87) = +$6.4) and date fragments parsed as negative numbers. The screen is a
> screen, not a proof; its value is that a *large* unmatched count on an entry whose numbers
> should all be primary is visible, which is how C34 was caught quoting a superseded
> pre-engine-fix table. That entry was restated on its committed run on 2026-11-25; the
> superseded rows are retained there, labelled, as the one table in this log with no JSON
> behind it.
>
> **The remaining 22 cannot be reached by that check**: C1–C14, C16, C18, C19, C21, C24, C26,
> C27 and C31. These are the oldest work in the project — the microstructure characterisation behind
> Chapter 3 and the first classical results behind Chapter 4 — and they predate the
> `experiments/NN_*` convention. Their source material is in `analysis/` notebooks and in
> figures committed alongside them, not in a results JSON a script can pool. Where a committed
> artefact does back an entry it is now named in the entry (C6 and C15 point at
> `analysis/fill_intensity_calibration.json`, C20 and C25 at exps 44 and 51). For the rest the
> honest statement is that **they are reproducible from the notebooks and are not
> machine-verified**, and no attempt has been made to retro-fit pointers that would make the
> screen pass without adding evidence.
>
> What this does and does not threaten: the unverified set is characterisation and early
> strategy results, both of which are *superseded* where they matter. C6's and C15's fill-curve
> shapes are re-measured on L2 data in C20 and C44; C16's +$154/day is re-derived from exp 37
> in Chapter 4 and then dismantled in Chapter 5; C26's and C27's calibration findings are
> re-established on the corrected formula in C17's addendum. No claim in Part II depends on any
> of the 22. Closing the gap properly means re-running the notebook analyses as numbered
> experiments, which is listed in Chapter 10 §8.

> **Metric note (2026-06-10) — "Sharpe" figures below are deprecated.** Entries written
> before this date quote "Sharpe" numbers of two kinds, neither of which should survive into
> the thesis: (a) √365-annualized daily Sharpe over ≤30-day windows (values like 38–58),
> where annualization manufactures a large number from a few weeks of data; (b) the engine's
> per-step quantity (values like −530), which is mean/std of per-100-event PnL increments
> × √N — a *t-statistic*, not a Sharpe ratio (now stored as `pnl_tstat`; the `sharpe` key is
> a deprecated alias). Risk-adjusted ratios are in any case not meaningful for this project's
> verdict: the honest-regime PnL is ≈0/negative, and a ratio of a near-zero mean to its noise
> is noise. Thesis tables should report **mean ± std of daily PnL, win rate (days > 0), and
> markout (bps)**; where a relative risk-adjusted comparison is genuinely needed (e.g., the
> Sharpe paradox in Contribution 29), use the *unannualized* daily mean/std ratio and label
> it as such. Relative comparisons quoted in Sharpe terms (e.g., "RL +24% over A-S") remain
> directionally valid — both sides used the same metric — but should be restated in PnL terms.

---

## 1. Adverse Selection at the Requote Frequency

**Finding:** BTC/USDT return autocorrelation at the 300ms horizon — the exact requote
frequency of the baseline strategy — is approximately 0.18 at lag 1 and 0.08 at lag 2,
both statistically significant. At the 20-second horizon autocorrelation is indistinguishable
from zero.

**Implication:** A market maker requoting at 300ms operates at precisely the frequency where
momentum is strongest. Each fill is systematically adverse: after a bid fill, price continues
downward with approximately 59% probability (0.5 + 0.18/2). This is not parameter
miscalibration — it is a structural feature of BTC microstructure at that timescale.

**Evidence:** Round-trip analysis of backtest fills shows that losing round trips have
significantly shorter hold times than winning ones (94s vs 299s average), confirming
immediate adverse selection rather than slow inventory drift.

**Contribution:** Quantifies the relationship between requote frequency and adverse selection
on a major crypto venue. Demonstrates that the optimal requote interval lies between the
momentum decay horizon (~5s) and the inventory accumulation horizon, providing an empirically
grounded framework for requote frequency selection.

**Corroborating literature:** Adverse selection as the structural cost of passive liquidity
provision is the foundational result of Glosten & Milgrom (1985); the conditional-on-fill
losing position of limit orders ("the limit order trader's winner's curse") is Handa &
Schwartz (1996). This contribution reproduces both at crypto tick frequency.

---

## 2. Requote Interval Sweep with Theoretically Scaled Spreads

**Finding:** PnL varies non-monotonically with requote interval. Too frequent = systematic
adverse selection from momentum. Too infrequent = inventory accumulation and stale quotes.

**Method:** Swept requote intervals from 0.3s to 60s with minimum spread scaled to the
theoretically correct level at each interval:

```
min_spread = 2 × sigma × sqrt(exposure_window)
```

where `exposure_window = requote_interval` (cancel latency extends the window by exactly
as much as activation latency delays it).

**Contribution:** Derives the theoretically correct minimum spread as a function of exposure
window and volatility. Shows that naive spread floors ignore the relationship between quoting
frequency and required adverse selection compensation.

---

## 3. A-S Gamma Miscalibration on BTC

**Finding:** The A-S inventory skew formula:

```
r = mid - inventory × gamma × sigma² × T
```

produces negligible skew on BTC at standard gamma values (e.g. gamma=0.1). With
sigma≈2.9e-5 per second, `sigma² = 8.4e-10` — squaring an already tiny number renders
the inventory penalty effectively zero for any practical gamma value used in the equity
market literature.

**Implication:** Gamma must be in the range 30-100 on BTC to produce dollar-meaningful
inventory skew. Papers calibrated to equity markets (Ho-Stoll, original A-S) use gamma≈0.1
which is approximately 400x too small for crypto at these volatility levels.

**Contribution:** Provides the correct gamma scaling for BTC and derives the minimum gamma
required to produce meaningful reservation price deviation:

```
gamma_min = target_skew_dollars × 2 × A × kappa / (sigma_dollar² × inventory)
```

---

## 4. Kappa Conflation in A-S and GLFT

**Finding:** Both A-S and GLFT use a parameter variously called kappa or lambda that conflates
two distinct quantities: (1) the baseline order arrival rate A (trades per second), and (2)
the price sensitivity of order flow kappa (how quickly fill probability decays with spread).

In the A-S literature kappa is typically proxied by total trade arrival rate (~44/sec on BTC).
This proxy produces spreads that are either negligibly small (when T is large) or unrealistically
wide (when T is small), with no stable calibration.

**Contribution:** Separates A and kappa estimation:
- A is estimated directly from the fill probability at the touch (δ=0.5 ticks)
- kappa is estimated by fitting the exponential decay to the fill curve beyond the touch
- Shows that kappa so estimated is regime-dependent and approximately follows a power law
  in dollar volatility: `kappa(σ_$) ∝ σ_$^(-b)` with b≈1

---

## 5. Execution-Aware Kappa Estimation

**Finding:** The standard approach to kappa estimation uses the unconditional distribution
of market trade distances from mid. This is an overestimate of fill sensitivity because it
includes trades that occur outside the market maker's exposure window.

**Method:** Proposed execution-aware simulation: at each requote interval (0.5s), place a
synthetic limit order and check whether any market trade during the exposure window
`[t + latency, t + quote_interval + latency]` would have filled it. Sweeping over spread
distances gives a fill rate curve conditioned on actual execution parameters.

**Finding:** Execution-aware kappa (Approach B) is approximately 5x higher than the
unconditional estimate (0.311 vs 0.065 on 2025-05-13), and produces a better fit (R²=0.46
vs 0.38). This makes intuitive sense: large price moves that produce trades far from mid
typically occur over timescales longer than the 0.5s exposure window and would not fill a
resting order.

**Contribution:** Introduces execution-aware kappa estimation as a calibration methodology
for market making strategies. Shows that standard kappa estimates significantly understate
fill sensitivity, leading to spreads that are too wide relative to the strategy's actual
execution.

---

## 6. Two-Component Fill Probability Model

Source: `analysis/fill_intensity_calibration.json` (per-day and per-window fits; the same file Figure 8 is drawn from). This entry predates the `experiments/NN_*` convention and is not reachable by `scripts/verify_contributions.py`.

**Finding:** Empirical fill probability on BTC/USDT does not follow the pure exponential
decay assumed by GLFT:

```
lambda(delta) = A × exp(-kappa × delta)     [GLFT assumption — incorrect]
```

Instead it follows a two-component structure:

```
lambda(delta) = A_liq × exp(-kappa × delta) + A_mom
```

Where:
- `A_liq × exp(-kappa × delta)` is the liquidity component — uninformed traders crossing
  the spread. This decays rapidly (kappa≈1.85/tick in good windows, halving every 0.37 ticks).
- `A_mom` is the momentum component — informed momentum traders moving price through multiple
  levels. This is invariant to spread distance and creates a flat floor in the fill curve.

**Evidence:** Even in the best-fitting 15-minute windows (R²>0.8), fill probability stabilises
at approximately 10% for spreads beyond 1.5 ticks rather than decaying to zero. Poor windows
show floors as high as 42%. The pure exponential cannot capture this structure.

**Implication:** `A_mom / (A_liq + A_mom)` is the fraction of fills that are inevitably
adverse regardless of spread width. The market maker cannot escape momentum adverse selection
by widening quotes — only liquidity-driven fills respond to spread choice.

**Contribution:** Proposes and fits the shifted exponential model. Derives the modified GLFT
ergodic solution under this fill intensity, showing that A in all formulas is replaced by
`A_total = A_liq + A_mom`, tightening the inventory skew while leaving the adverse selection
spread term unchanged.

**Corroborating literature:** The exponential intensity λ(δ) = A·exp(−κδ) is a *modeling
assumption* of Avellaneda & Stoikov (2008) and Guéant, Lehalle & Fernández-Tapia (2013), not
an empirical claim; the empirical execution literature has long found limit-order fill times
poorly described by simple parametric forms (Lo, MacKinlay & Zhang 2002, survival analysis of
limit-order executions). Finding a two-component deviation therefore contradicts no empirical
result — it refines the assumption with data.

---

## 7. Regime-Dependent Model Validity

**Finding:** The exponential fill model (and therefore GLFT) is only empirically valid during
approximately 12% of 15-minute windows in the dataset (34/276 windows with R²>0.8). These
windows are characterised by:
- Dollar volatility below σ_$≈3 $/√s
- Concentration in EU morning (06:00-11:00 UTC) and US evening (19:00-21:00 UTC) sessions
- High-quality windows yield kappa≈1.85/tick (vs 0.31 full-day average)

**Implication:** GLFT is not universally applicable on BTC. The Poisson exponential assumption
holds during calm, liquidity-driven periods but breaks down during momentum/trending regimes
when informed flow dominates.

**Contribution:** Proposes a regime filter for GLFT application: quote with the calibrated
model only when rolling volatility is below threshold and the exponential fit quality is
acceptable. Outside these windows, either pause quoting or widen spreads significantly to
account for elevated momentum flow.

---

## 8. Latency Model and Exposure Window

**Finding:** The standard backtest implementation of cancel latency (`cancel_all()` without
timestamp) effectively disables latency modelling for cancellations, as `cancel_from = 0 +
latency` is immediately effective for all Unix timestamps.

**Contribution:** Corrects the latency model to pass current timestamp to all cancel calls.
Derives the correct exposure window formula:

```
exposure_window = quote_interval
```

Cancel latency extends the live window by exactly as much as activation latency delays the
start, so the two effects cancel and exposure equals the requote interval exactly. This is
non-obvious and commonly misimplemented.

---

## 9. Fill Condition for Discontinuous Trade Series

**Finding:** Standard A-S fill models condition on aggressor side:
- Bid fills when a SELL trade arrives at price ≤ bid
- Ask fills when a BUY trade arrives at price ≥ ask

This is appropriate for continuous order book data but incorrect for CoinAPI trade series,
which may be discontinuous. A trade printing at $101,900 with a resting bid at $102,000 means
the market traded through that price level — the bid would have been filled regardless of
aggressor side.

**Contribution:** Implements price-only fill condition for discontinuous trade series and
quantifies the impact on fill rate and PnL relative to the side-conditioned model.

---

## 10. OFI and Momentum Integration

**Finding:** Order Flow Imbalance (OFI) and short-horizon price momentum (measured as
log return over a configurable window, normalised by expected sigma move) provide directional
signals that partially predict the direction of price moves after fills.

**Contribution:** Implements OFIAsymmetricAS — an extension of A-S that uses OFI and momentum
to asymmetrically skew quotes. When buy pressure is high, raises both quotes and widens the
ask. When sell pressure or downward momentum is detected, lowers both quotes and widens the
bid. Provides ablation study comparing: pure A-S → OFI asymmetric → OFI + momentum → full
aggressiveness stack.

---

## 11. GLFT Ergodic Solution Implementation and Sigma Units

**Finding:** The GLFT paper uses dollar volatility σ_$ = σ × S (arithmetic Brownian motion,
price in dollars) while market data provides log-return volatility σ (geometric Brownian
motion). Plugging log-return sigma directly into the GLFT formula produces inventory skew
that is 10,000x too small at BTC price levels.

**Contribution:** Implements the GLFT ergodic closed-form solution with correct unit
conversion: `sigma_dollar = sigma_log_return × mid_price`. Provides the first open-source
implementation of the GLFT ergodic solution calibrated to crypto tick data, with a
`ShiftedGLFTMarketMaker` class extending the framework to the two-component fill model.

---

## 12. Post-Fill Markout Analysis and Adverse Selection Quantification

**Finding:** By measuring the mid price 1 second after each fill and comparing to fill price,
we can directly quantify adverse selection per fill across strategies and regimes — a direct
replication of the metric used in Albers et al. 2025.

**Implementation:** Added `avg_markout_bps` and `pct_adverse_fills` to every backtest metrics
output. For a bid fill at price P and mid M one second later:

```
markout = (M - P) / P × 10000 bps
```

Positive = favorable (price moved up after buying). Negative = adverse selection.

**Findings on June 2025 data (all strategies):**
- 60–100% of fills are adversely selected
- Mean markout ranges from −1.4 bps to −12.6 bps depending on strategy and day
- Wider spreads do not eliminate adverse selection — they only reduce fill rate
- Jun 12 is the worst day: directional trending caused inventory to accumulate to the cap

**Contribution:** Provides an empirical adverse selection benchmark for BTC market making
that is directly comparable with academic literature. Confirms that the June 2025 regime
is structurally unfavorable for passive market making under all tested strategies.

**Corroborating literature:** The markout methodology (post-fill mid drift at a fixed
horizon, signed by fill side) follows Albers et al. (2025); the finding that the majority of
passive fills are adversely selected echoes Glosten & Milgrom (1985) and the empirical
limit-order literature (Handa & Schwartz 1996; Hollifield, Miller & Sandås 2004).

---

## 13. Regime Contrast: May vs June 2025

**Finding:** Pure A-S is profitable on May 2025 (calmer, mean-reverting) but not on June
2025 (volatile, directional). Random search over gamma and T on May 13–15 found:

| gamma | T_scaling | Mean PnL/day | Fills/day |
|-------|-----------|--------------|-----------|
| 0.010 | 6535      | +$11.48      | 465       |
| 0.002 | 4278      | +$2.56       | 167       |
| 0.003 | 4094      | +$2.15       | 136       |

The same strategy on June 2025 produced a best result of −$4.89/day. This contrast is itself
a thesis contribution: it isolates regime as the primary determinant of market making
profitability, not model or parameter choice.

**Contribution:** Provides quantitative evidence that market making profitability on BTC is
highly regime-dependent. Characterises the May vs June 2025 contrast in terms of sigma,
autocorrelation, fill rate, and adverse selection metrics. Motivates the regime filter as a
necessary (not optional) component of any practical market making strategy on crypto.

---

## 14. OBI-Based Counter-Trade Strategy and Queue Limitation

**Finding:** Albers et al. 2025 ("The Market Maker's Dilemma") show that counter-trading
the instantaneous order book imbalance (OBI = (bid_size − ask_size)/(bid_size + ask_size))
achieves near-zero adverse selection (−0.058 bps markout) on BTC perpetuals. We replicated
this finding using `OBIDirectedFilter` — post ASK when OBI > threshold (buy pressure), post
BID when OBI < −threshold (sell pressure), suppress both when balanced.

**Implementation:** Added `stats.obi` (instantaneous top-of-book size imbalance) to
`MicrostructureStats`, distinct from the lagged 60s trade-flow `stats.ofi`. Implemented
`OBIDirectedFilter` wrapping any base strategy.

**Finding:** The OBI counter-trade strategy is unprofitable in our backtest (best: −$238/day
on June data). The mechanism requires queue position — the paper's orders fill during
reversals because they are at the front of the queue and only get hit when the expected move
doesn't materialise. Our fill model fills any order at the price level immediately, regardless
of queue depth, so the reversal-selection mechanism cannot operate.

**Contribution:** Identifies the queue position gap between the Albers et al. mechanism and
a standard backtest fill model. Validates the paper's core finding (adverse selection
asymmetry documented via markout analysis) while demonstrating that replication requires
LOB depth data not available in trade/quote tick feeds.

---

---

## 15. Step-Function Fill Curve on LINK/USDT

Source: `analysis/fill_intensity_calibration.json` and exp 44. Predates the `experiments/NN_*` convention.

**Finding:** LINK/USDT (Binance Spot) exhibits a qualitatively different fill curve from BTC.
The market maintains a permanent 10-tick ($0.010) bid-ask spread essentially 100% of the time.
This produces a step-function fill probability rather than the smooth exponential assumed by GLFT:

- Inside natural spread (δ < 5 ticks from mid): fill rate 17–37% — captures all taker flow
- At or outside natural spread (δ ≥ 5 ticks): fill rate drops to 1–14%, adversely selected
  (avg markout −1.89 bps, 66% adverse vs 40% inside-spread)

The exponential fit breaks down entirely: κ → 0 in the exponential model as the fill curve
flattens. The GLFT optimal spread formula diverges when κ → 0, making it theoretically
inapplicable.

**Contribution:** Documents the step-function fill structure on a mid-cap crypto asset.
Shows that the exponential fill model is not universal and that asset-specific fill curve
shape determines which model class is appropriate. Provides a methodology for detecting
step-function structure from tick data.

**Corroborating literature:** LINK (spread pinned at 10 ticks, deep standing queues) is a
textbook *large-tick asset* in the sense of Dayri & Rosenbaum (2015): price dynamics are
dominated by queue dynamics rather than continuous price discovery, which is exactly the
regime where a distance-from-mid fill model loses meaning and queue position becomes the
relevant state variable.

---

## 16. Degenerate Flat Market Maker as Optimal Strategy on Step-Function Assets

**Finding:** Random search over A-S and GLFT parameters on LINK/USDT converges to a
theoretically degenerate parameter regime:

```
gamma ≈ 0          (zero reservation price skew)
min_spread = 6.44 bps  (3.86 ticks — one tick inside natural 5-tick side)
max_inventory = 38 LINK
daily_loss_limit = $25
```

This is a **constrained flat market maker** — no inventory skew, fixed spread, tight position
cap, and a hard kill switch. The model-theoretic components of A-S and GLFT contribute nothing.

**Performance on LINK Jun 11 – Jul 10 2025 (30 days):**
- Mean PnL: +$154/day, total +$4,633
- Win rate: 30/30 (100%), including Jun 22 (−4.3% trending day, +$114) and Jun 23 (+10%, +$128)
- Sharpe (daily, √365): 56.5
- Avg markout: +1.2 to +2.5 bps (positive — fills are mean-reverting)
- Avg adverse fills: 17–35% (vs 60–100% on BTC)

**Why it works:** The inside-spread floor guarantees taker flow (strategy is the NBBO). The
tight `max_inventory` cap forces rapid inventory cycling — when long, only the ask is quoted,
so the strategy sells into local highs; when short, only the bid is quoted, buying from local
lows. This produces ~1,800 inventory sign changes per day. Each round trip captures
approximately the bid-ask spread in mean-reversion profit.

**Contribution:** Demonstrates that on assets with step-function fill curves, classical
market making model-theoretic machinery (reservation price, optimal spread formula) is
replaced by a structurally simpler insight: quote inside the spread, cap the position, stop
on large losses. Provides quantitative evidence that the edge is mean-reversion, not
spread-capture in the traditional sense.

---

## 17. GLFT Adds No Value Over Flat Market Maker on LINK

**Experiment:** Ran pure A-S (γ≈0) with identical inventory/limit/spread parameters as the
GLFT search winner on the same OOS period (Jun 28 – Jul 10 2025, 13 days).
Sources: exp 34 (GLFT search winner OOS), exp 37 (A-S γ≈0 control), exp 117 (the same winner on
the corrected closed form; see the addendum below). Per the metric note at the head of this file, the
comparison is reported as mean ± std of daily PnL with a bootstrap interval, not as an
annualized Sharpe. (The original C17 table's "27.4 / 57.7" were √365 daily Sharpe with the
population standard deviation, which is the deprecated convention; they are retained in the
original table above for the record and should not be carried into the thesis.)

**Result:**

| Metric | GLFT search-opt | A-S γ≈0 (control) |
|---|---|---|
| Mean PnL/day | +$88.56 | **+$149.45** |
| Win rate | 13/13 | 13/13 |
| Sharpe | 27.4 | **57.7** |
| Avg spread | 11.9 bps | **7.4 bps** |
| Avg fills/day | 8,812 | **11,060** |

A-S control outperforms GLFT winner by **69%**. The performance gap arises from GLFT's
dynamic spread formula widening to 10–18 bps when the rolling arrival rate estimate A_hat
is low (which occurs during 33% of quoting steps on LINK's sparse order flow). Each widening
episode costs ~2,250 fills per day relative to a fixed floor.

**Contribution:** Provides a direct controlled experiment isolating the contribution of
the GLFT formula from the parameter regime. Demonstrates that on LINK, the formula's
theoretical advantage (no finite horizon, inventory-proportional skew) is outweighed by
instability in A_hat estimation during sparse periods. The inventory constraint, not the
formula, is the primary risk management mechanism.

**Addendum, 2026-11-19 — rerun on the corrected closed form (exp 117).** The GLFT closed form was
transcribed with gamma and kappa exchanged -- `(1/kappa)*ln(1 + kappa/gamma)` where the paper has
`(1/gamma)*ln(1 + gamma/kappa)` -- in the *implementation*, not only the comment; corrected
2026-06-16 (commit 8a3d8e7), after every GLFT experiment above had been generated (latest exp 64,
2026-06-13). Exp 34's OOS search winner was therefore rerun verbatim on the corrected expression:
same 13 days, same gamma/kappa/floor/cap/loss-limit, same tick, nothing varied but the formula.

| Metric | GLFT mis-transcribed | GLFT corrected | A-S gamma~0 control |
|---|---|---|---|
| Mean PnL/day | +$88.56 | **+$25.44** | +$149.45 |
| 95% CI (block bootstrap) | [+47, +120] | [+20, +30] | [+118, +177] |
| Std of daily PnL | $64.32 | $10.61 | $51.53 |
| Daily mean/std (unannualized) | 1.38 | 2.40 | 2.90 |
| Win rate | 13/13 | 13/13 | 13/13 |
| Avg spread | 11.90 bps | 9.14 bps | 7.41 bps |
| Avg fills/day | 8,812 | 9,410 | 11,060 |
| Adverse fills | 0.27% | 0.43% | 0.25% |
| Mean markout/fill | +1.270 bps | **+0.055 bps** | +1.977 bps |

C17 **survives and strengthens**: the flat control beats the correctly implemented policy by
5.9x where it beat the mis-transcribed one by 69%, and the corrected formula is worse than the
error it replaced on 11 of 13 days (-$63.11/day paired, median -$61.24). Fixing the formula
removed an accident that had been flattering the model.

The mechanism is the markout row, and it is this thesis's own thesis arriving in Ch4. The
corrected policy quotes *tighter* (9.14 vs 11.90 bps) and takes more fills, but mean markout per
fill collapses from +1.27 bps to **+0.055 bps** -- indistinguishable from zero. Correctly
implemented on this book, the GLFT half-spread lands essentially exactly where a fill earns
nothing after adverse selection: the optimal-control solution, solved properly, *is* the
Glosten-Milgrom zero (C59-C62 measure the same quantity four other ways). The mis-transcribed
version was accidentally too wide and therefore accidentally paid.

Two scope limits. The A-S control is tightest of the three AND has the best markout, so this is
not a monotone "wider earns more" result -- the control quotes inside the spread at its floor and
collects mean reversion, i.e. the C29/C30 queue-rent mirage. And all three arms sit inside the
C54 tick mis-specification, so no absolute level here is a claim about anything; what the
experiment establishes is the *ranking*, which is what C17 asserts.

---

## 18. OFI and Momentum Overlays Degrade Performance

**Experiment:** Tested OFI-directed one-sided quoting and momentum suppression as overlays
on the A-S winner across all thresholds (0.05–1.0) on the full 30-day LINK period.

**Results:**

| Overlay | IS win rate | IS mean/day | OOS mean/day |
|---|---|---|---|
| Baseline (no overlay) | 100% | +$71.8 | +$83.0 |
| OFI directed (best) | 35% | −$67 | +$129 |
| Momentum suppress (best) | 35% | −$50 | +$132 |

Both overlays show IS win rates of 35% and large losses on trending IS days. OOS numbers
look better only because the overlays coincidentally avoided the Jun 22–23 trending days in
the IS set. The worst-day drawdowns (−$923 to −$1,004) are catastrophic compared to the
baseline's clean performance.

**Contribution:** Shows that directional signal overlays on a mean-reversion cycling
strategy are counterproductive — they interrupt profitable cycling during the exact periods
(volatile, high-OFI) that generate the most fills and spread revenue. The regime that
looks "dangerous" for a directional strategy is often the most profitable for a
mean-reversion cycler.

---

## 19. Nine-Month Zero-Shot Transfer: LINK April 2026

**Experiment:** Applied the Jun 2025 IS winner parameters unchanged to LINK/USDT April 2026
data (30 days, Apr 1–30). LINK price had fallen from ~$13 to ~$9 (-30%). No recalibration.

**Results:**

| Metric | Jun–Jul 2025 | Apr 2026 (zero-shot) |
|---|---|---|
| Mean PnL/day | +$154 | +$43.78 |
| Win rate | 30/30 | 30/30 |
| Sharpe | 56.5 | 38.7 |
| Avg markout | +1.8 bps | +1.25 bps |
| Avg adverse fills | 22% | 22% |

The lower PnL is fully explained by the lower price level (same tick count, ~31% lower
notional per fill). The natural spread remained 10 ticks. Adverse selection profile
(markout, % adverse) is essentially identical 9 months later.

**Contribution:** Demonstrates that the mean-reversion cycling mechanism is structurally
stable across regimes and price levels on LINK, not an artefact of a specific volatile
period. The asset's microstructure (permanent 10-tick spread, step-function fill curve)
is the persistent feature that enables the strategy, not the specific 2025 market conditions.

---

---

## 20. Step-Function Fill Curve and Queue Penalty — LINK L2 Analysis

> **ℹ POST-HOC NOTE (2026-07-10 — see C54).** The geometry documented here is now explained rather than invalidated: LINK's exchange tick in this data was 0.01, and measuring a 0.01-grid book at 0.001 resolution makes nine of ten fine-grid price levels structurally empty. The observations are real; their interpretation changes.


Source: exp 44 (`experiments/44_fill_curve_l2`), the L2 queue-clearing fill curve.

**Experiment:** Computed the empirical fill probability curve P(fill | δ, T=0.5s) for LINK/USDT
over 30 days of April 2026 using CoinAPI L2 orderbook snapshots and trade data. Two models were
compared: (1) price-only (the backtest model — fill if a sell trade occurs at or below our bid),
and (2) queue-aware (fill requires cumulative sell volume to exceed all orders ahead of us in
the L2 queue). δ is measured in ticks from mid; LINK's natural spread is 10 ticks (5 per side).

**Results:**

| Delta (ticks from mid) | Region | Price-only fill prob | Queue-aware fill prob |
|---|---|---|---|
| 1–4 | Inside spread | 2.97% | 2.97% |
| 5 | At natural bid | 2.97% | **0.073%** |
| 6–15 | Outside spread | 0.10% | 0.0055% |

Key ratios:
- Price-only: 28.5× drop from inside/at-touch to outside (2.97% → 0.10%)
- Queue-aware, at-touch vs inside: **41× drop** (2.97% → 0.073%) — the L2 queue at
  the natural bid level almost entirely blocks fills from outside
- Queue-aware exponential fit: A=0.051, κ=0.318, R²=0.76. Poor fit (R²<0.8) because
  the curve is not exponential — it is flat inside, drops sharply at the touch, flat again outside.

The price-only model (used in the backtest) overstates fill probability at the natural bid by 41×.
Inside-spread quotes fill at the same rate as at-touch in the price-only model because any sell
trade at the best bid fills all inside-spread orders simultaneously — the model has no queue.

**Mechanistic explanation (fig14, extended analysis):** The queue penalty is explained by the
size mismatch between typical trades and the L1 queue. Over 30 days and 1.6M trades:

| Metric | Value |
|---|---|
| Median trade size | **2 LINK** |
| Median L1 queue depth | **3,937 LINK** |
| Queue / trade ratio | **1,968×** |
| % of individual trades that clear the L1 queue | **0.1%** |

The typical trade (2 LINK) is 1,968× smaller than the typical queue. Only 0.1% of individual
trades — very large block orders (>4,000 LINK) — can clear the queue. In 0.5s, the cumulative
sell volume of ~0.3 trades × 2 LINK ≈ 0.6 LINK against a queue of ~4,000 LINK. This directly
explains the 0.073% queue-aware fill rate at the touch: fills only happen during rare burst
events, not through ordinary trade flow. Inside-spread orders face no queue — any arrival fills
them immediately — which is the sole reason the inside-spread strategy generates ~4,000 fills/day.

**L1 depth distribution (fig15):** The L1 queue is bimodal: a thin mode at 1–5 LINK (transiently
depleted, immediately post-block-trade) and a normal mode at 3,000–10,000 LINK. Bid depth:
p5=2,109 LINK, median=7,260 LINK, p90=11,667 LINK. The occasional thin-touch episodes are
when outside-spread orders have any chance of filling.

**Contribution:** Provides direct empirical evidence that the fill curve on LINK is a step
function, not the exponential P(fill | δ) ∝ exp(−κδ) assumed by GLFT, and supplies a
quantitative mechanistic explanation: the queue is ~2,000× the size of the median trade. The
inside-spread strategy achieves its fill rate not through price dynamics but by queue-jumping —
a structural feature invisible to the exponential fill model. This finding has direct implications
for any market making model on assets with large standing queues: the relevant variable is not
the distance from mid but whether the order is inside or outside the existing queue.

**Corroborating literature:** That queue position — not distance from mid — is the economically
dominant state variable on large-tick instruments is the central result of Moallemi & Yuan
(2017), who show queue position carries value comparable to a large fraction of the spread;
the large-tick taxonomy is Dayri & Rosenbaum (2015). This contribution provides the crypto
analogue with direct L2 measurement.

---

## 21. LOB Shape: Hollow Touch and Structural Stability

> **ℹ POST-HOC NOTE (2026-07-10 — see C54).** The geometry documented here is now explained rather than invalidated: LINK's exchange tick in this data was 0.01, and measuring a 0.01-grid book at 0.001 resolution makes nine of ten fine-grid price levels structurally empty. The observations are real; their interpretation changes.


**Experiment:** Analysed the full 50-level LOB structure on LINK/USDT April 2026 (30 days,
~518k snapshots sampled every 5s). Computed mean depth profiles, cumulative depth distribution,
day-to-day shape stability, and intraday variation at the best bid/ask.

**Results:**

| Metric | Value |
|---|---|
| L2/L1 depth ratio (bid) | **6.5×** |
| L5/L1 depth ratio | ~15× |
| L10/L1 depth ratio | ~30× |
| 50% of book within | L~5 |
| 90% of book within | **L~43** |
| Intraday depth variation (peak vs trough) | ~10% |
| Day-to-day shape variation (σ / mean) | <5% at L1–L20 |

The "hollow touch" structure: L1 (best bid/ask) carries disproportionately little depth
relative to deeper levels. L2 has 6.5× more volume than L1. The touch level is thin because
HFT activity refreshes it constantly — orders at the touch are picked off faster than they are
replenished. The book only becomes deep further from the mid.

The IC heatmap of per-level OBI vs future returns (using clean book-mid, all observations)
reveals a non-monotone pattern: L1 OBI IC rises from 0.20 at 0.5s to a peak of 0.39 at 30s,
then decays to 0.29 at 120s. This is explained by OBI persistence (see Contribution 22 extension):
the imbalance at the touch is autocorrelated for 30–60s, so the signal at t=0 continues to be
"right" over a window of several tens of seconds, not just instantaneously. Deep levels add
almost no information: L3 IC peaks at 0.20 (vs 0.39 for L1), and beyond L5 the IC is below 0.10
at all horizons. The ask side is slightly more depth-concentrated than the bid (50th percentile:
L12 vs L15), consistent with the positive price trend in April 2026 creating a deeper bid book.

Intraday depth is remarkably flat — only ~10% variation across UTC hours (mean L1 depth ~7k LINK
bid, ~6.7k LINK ask), with no pronounced open/close effect.

**Contribution:** Documents that LINK/USDT has a structurally thin touch relative to the
deeper book — a feature that (a) explains why fill rates inside the spread are driven by trade
arrivals rather than depth, and (b) makes the queue penalty at the touch especially severe.
The IC heatmap corrects the naive interpretation of OBI as a short-horizon signal: the
0.20 IC at 0.5s understates the signal's true persistence; the peak predictive power is
at 30s, driven by OBI autocorrelation. The shape stability finding (< 5% day-to-day variation)
validates using a fixed depth ratio in the queue model rather than calibrating it daily.

---

## 22. OBI Predictive Power: Signal Exists but is Unexploitable for Market Making

**Experiment:** Measured the predictive power of OBI (order book imbalance at L1, L3, L5, L10)
for future price direction on LINK/USDT April 2026 (30 days). Two methods were applied:

- **obi_analysis.py** (Exp 44b): Spearman IC vs future returns at horizons 0.5–120s, excluding
  zero returns from the IC calculation (`y ≠ 0` filter)
- **lob_shape.py** (Exp 44c): Same IC computation using all observations (including zero returns)
  from clean book-mid returns

**Results:**

| Method | OBI L1 IC @ 0.5s | Hit rate @ 0.5s | Notes |
|---|---|---|---|
| Excluding zero returns | 0.70 (IC), 0.86 (Pearson) | 95.5% | **Artefact** |
| All observations (book-mid) | **~0.20** | ~60% | Correct measure |

The 0.70 IC is an artefact of excluding zero returns. LINK's mid price moves rarely at 0.5s
resolution (the 10-tick permanent spread means the mid changes only when the entire spread
shifts). Conditioning on the rare non-zero return periods creates a highly selected sample
where OBI is trivially predictive — those are exactly the periods when the order book was
heavily imbalanced before the spread moved. Including all observations gives IC≈0.20, which
is genuinely informative but much lower.

OBI L1 IC is 0.20 at 0.5s, peaks at 0.39 at 30s, then decays to 0.29 at 120s (see fig9).
The peak at 30s reflects OBI autocorrelation — the imbalance persists for 30–60s, so the
signal's predictive power extends over that window. Beyond L3 the IC drops sharply
(L3 IC ≈ 0.11 at 0.5s, peak 0.20), confirming the signal is concentrated at the touch.

**Exp 45 confirmation:** Ran a 200-trial random search over the OBI-adjusted reservation
price formula r = mid + α × obi_l1 × mid − q × γ × σ² × T on April 2026 LINK data.
Best trial: α=0.00154, IS PnL = $29.99/day vs A-S baseline $34.82/day — symmetric OBI
exploitation **hurts** performance by 14%. The mechanism: shifting both quotes toward the
market increases fills but also adverse selection; the net effect is negative.

**Contribution:** Reconciles two apparently contradictory results: OBI has genuine predictive
power (IC=0.20) but symmetric exploitation of that signal reduces market making PnL. The
resolution is that OBI predicts the *direction* of the next price move, not its *timing*.
A market maker who shifts quotes toward the expected direction gets more fills on the adverse
side (the side expected to move against them) while the fills on the "right" side are
unchanged — the net effect is worse adverse selection. The correct use of OBI for market
making is asymmetric: widen the quote on the predicted-adverse side. The IC value of 0.20
is also calibrated: it is a useful input for regime detection but insufficient to build a
profitable standalone signal at 0.5s horizon.

**Corroborating literature:** Order-book/order-flow imbalance as the strongest short-horizon
return predictor is established in Cont, Kukanov & Stoikov (2014) and operationalized as the
micro-price in Stoikov (2018); Silantyev (2019) confirms it transfers to crypto. The
consensus in the crypto microstructure literature is precisely this contribution's finding:
the predictability is real and universal but "not strong enough to be the source of a
statistical arbitrage" net of spread and fees (e.g., arXiv:2602.00776).

---

## 23. Reinforcement Learning: TabularQ Outperforms A-S on LINK

**Experiment:** Trained a tabular Q-learning agent (120 states × 19 actions) on LINK/USDT
Jun 11–27 2025 (IS, 17 days) with OOS evaluation on Jun 28–Jul 10 (13 days) and zero-shot
transfer to April 2026 (30 days). State: (inv_bin, vol_ratio, momentum, spike). Action space:
19 combinations of bid/ask spread (3–9 ticks) and hold time (0.25–2.0s). Reward: ΔPnL −
λ_inv × |q| × σ / max_inv. Compared DQN (6-dim continuous state, 2-layer MLP) over 22/50
epochs before instance shutdown.

The greedy rollout (ε=0) uses checkpoint epoch_030 with exploration fully removed.

**Results (ε=0 greedy rollout):**

| Period | Days | Mean PnL/day | Total PnL | Win rate | Sharpe | Fills/day |
|--------|------|-------------|----------|----------|--------|-----------|
| IS (Jun 11–27 2025)      | 17 | +$68.17 | +$1,159 | 100% | 42.7 | 11,688 |
| OOS (Jun 28–Jul 10 2025) | 13 | +$71.24 | +$926   | 100% | 38.6 |  8,884 |
| Apr 2026 (zero-shot)     | 30 | +$45.94 | +$1,378 | 100% | 48.0 |  4,965 |

**A-S baseline (Exp 40, Apr 2026): +$43.78/day, 100%, Sharpe 38.7**

TabularQ vs A-S on Apr 2026: +$2.16/day (+5% absolute), +9.3 Sharpe (+24%). The RL policy
has lower daily variance ($15.19 vs ~$25) because it learned to modulate aggressiveness —
deploying halt actions 3–116 times/day in calm periods (vs 138–1,926 times/day in volatile
Jun/Jul data). ε=0 outperforms ε=0.05 by +$4/day OOS: the learned Q-values are the source
of performance, not exploration noise.

DQN (22 epochs): OOS PnL declined monotonically from +$129/day (epoch 5) to +$42/day (epoch 20),
reaching parity with A-S before the run was cut. The low-data regime (17 IS days) is
insufficient for stable DQN convergence; the replay buffer remains underpopulated relative
to network capacity.

**Contribution:** Demonstrates that a 120-state tabular Q-learner is sample-efficient enough
to learn a market making policy from 17 days of data that transfers robustly to a different
market regime 10 months later — without any parameter recalibration. The policy's primary
learned behaviour (regime-dependent halting) is interpretable and inspectable via the Q-table
heatmap. The DQN comparison provides the negative result: expressive neural architectures
do not help in this low-data, step-function-fill-curve setting. Simpler representations
outperform richer ones when data is scarce and the value function is smooth.

---

## 24. Reinforcement Learning Fails on BTC: Action Space–Microstructure Mismatch

**Experiment:** Applied the same TabularQ architecture (120 states × 19 actions) to BTC/USDT
with identical IS/OOS split (Jun 11–27 2025 IS, Jun 28–Jul 10 OOS). BTC parameters: tick_size
= $0.01, order_size = 0.001 BTC (~$107 notional), daily_loss_limit = $2.0.

**Result:** After 30 training epochs, train PnL = -$2.12/day, OOS PnL = -$2.09/day, win rate
= 0% throughout. The agent shows no improvement across all 30 epochs (mean_loss = 0.000 every
epoch — no gradient signal at all from the tabular updates).

| Epoch | Train PnL/day | OOS PnL/day | Win rate | Fills/day | ε |
|-------|-------------|------------|----------|-----------|---|
| 5  | −$2.25 | −$2.08 | 0% | 108 | 0.708 |
| 10 | −$2.16 | −$2.15 | 0% | 106 | 0.499 |
| 20 | −$2.15 | −$2.11 | 0% | 116 | 0.231 |
| 30 | −$2.12 | −$2.09 | 0% | 96  | 0.104 |

**Greedy eval (ε=0, epoch_030):** −$2.08/day, −$27.08 total (13 days), Sharpe −529.8, win
rate 0%, 135.8 fills/day. Per-day PnL is strikingly uniform (~−$2.10) regardless of fill
count (28 to 388). Peak inventory hits max_inventory = 0.02 BTC on 12/13 OOS days, exposing
the full $2,140 notional to each ~0.1% adverse move.

**Diagnosis — structural action space mismatch:**

The 19-action space spans 3–9 ticks from mid. On BTC, the natural market spread is 1 tick
($0.01). Posting at 3 ticks from mid means posting $0.03 outside mid — 3× outside the natural
spread. In LINK's environment (10-tick natural spread), the same 3-tick action posts *inside*
the spread, earning at-touch fill rates. The critical difference:

| Asset | Natural spread | 3-tick action | Fill regime |
|-------|---------------|---------------|-------------|
| LINK  | 10 ticks | inside spread (7 ticks from touch) | At-touch (99% fills) |
| BTC   | 1 tick   | outside spread (3× wider than touch) | Exponential decay (exp(−0.93)≈39%) |

**Economics of failure:**

- Spread capture per round-trip at 3-tick quote: 6 ticks × $0.01 × 0.001 BTC = **$0.000060**
- Observed net loss per fill: $2.10 / 100 fills = **$0.021**
- Adverse selection ratio: $0.021 / $0.000060 = **350×**

The $0.000060 spread revenue is drowned by inventory mark-to-market losses. With ~10 net BTC
filled on unbalanced sides, a 0.2% adverse price move ($210 on $107k BTC) produces exactly
the -$2.10/day loss observed. BTC's daily volatility (~1.5%, or ~$1,600/day) means this
adverse inventory exposure is hit on virtually every trading day.

The mean_loss = 0.000 reflects that the Q-table receives no usable gradient: because no
episode ever has a positive PnL, all state-action pairs receive uniformly negative TD updates
and the table converges to a plateau of equally bad values.

**Comparison with LINK:**

| Metric | LINK TabularQ | BTC TabularQ |
|--------|--------------|-------------|
| Natural spread | 10 ticks | 1 tick |
| Action regime | Inside spread | Outside spread |
| Fill rate/day | ~5,000–12,000 | ~100 |
| Spread capture/RT | ~$0.07 | $0.000060 |
| OOS PnL/day | +$71 | −$2.09 |
| Win rate (OOS) | 100% | 0% |
| Learning | ✓ converges | ✗ no signal |

**Contribution:** Identifies action space–microstructure alignment as the critical precondition
for RL market making success. When all quoted positions fall outside the natural spread,
fills are pure adverse selection events with negligible spread compensation — the value
function receives no positive signal and learning is impossible. This failure mode is not
detectable from the reward design alone; it requires understanding the relationship between
the action space (spread range) and the asset's natural spread regime. For BTC, a valid RL
strategy would require at-touch quoting (1-2 tick actions) with correspondingly larger order
sizes to generate economically meaningful spread capture relative to BTC's price volatility.

---

## 25. Approach C: Model-Free Crossing Intensity Kappa Estimation (LINK)

Source: exp 51 (`experiments/51_crossing_intensity`), the model-free crossing-intensity fit.

**Motivation:** Approaches A and B to kappa estimation both rely on fitting an exponential
fill curve to empirical data, which is unreliable when the underlying curve is not exponential.
A third approach avoids exponential curve fitting entirely by using the *mid-price crossing
intensity* directly.

**Method (Approach C):** For each spread distance δ, estimate the arrival rate of price moves
that cross δ ticks from mid as:

```
λ(δ) = P(|Δm(h)| ≥ δ) / h
```

where Δm(h) is the mid price change over horizon h (typically 60s, 120s). This is the
model-free limit of the theoretical GLFT arrival intensity. Fitting λ(δ) to an exponential
decay extracts kappa without any fill simulation or order placement model.

**Result on LINK/USDT April 2026 (30 days, h=60s):**
- κ = 2.08 / tick, R² = 0.97, pure exponential fit
- No A_mom component (A_mom ≈ 0): the crossing intensity decays cleanly to zero
- This contrasts with BTC (Contribution 6) where a momentum floor A_mom ≈ 15% of total
  arrivals persists at large δ

**Interpretation:** LINK price moves are small and infrequent relative to the natural 10-tick
spread (5 ticks per side). The probability of a ≥5-tick price move in 60s is low, and
decays exponentially beyond that — there is no fat-tailed momentum floor. This finding is
consistent with the step-function fill curve (Contribution 15): the fill curve is flat
*inside* the natural spread (because any trade at the touch fills everything inside), and
flat *outside* (because no trades cross to that level), not because of a momentum floor.

**A-S optimal spread at γ→0:** With κ=2.08/tick, the A-S formula spread limit is:

```
lim_{γ→0} spread = 2/κ = 2/2.08 ≈ 0.96 ticks ≈ 1 tick
```

At LINK's $9 price, 1 tick = $0.01 ≈ 11 bps. The formula itself prescribes touch posting —
min_spread_bps=11 is not an arbitrary floor but exactly what the theory recommends. This
provides empirical grounding for the "flat MM" result: the optimal A-S policy at LINK's
microstructure is approximately a fixed-spread touch-poster with zero inventory skew.

**Contribution:** Introduces crossing-intensity kappa as a third estimation approach that
requires no order placement simulation and is robust to non-exponential fill curves (the
exponential fit is applied to the crossing intensity, not the fill probability). Provides
calibration of κ=2.08/tick for LINK April 2026 with R²=0.97, and derives the implication
that the A-S formula prescribes touch posting for this asset.

---

## 26. A-S Gamma×1000 Calibration Bug: Cross-Asset Failure Mode

**Bug identification:** The `avellaneda_stoikov.py` implementation contained:

```python
self.gamma = gamma * 1000   # compensate for tiny BTC sigma
```

This was intentional for BTC/USDT where σ ≈ 2.9e-5/sec, σ² ≈ 8.4e-10, and the formula
skew `q × γ × σ² × T` requires γ ~ 10,000 to produce a $0.01 reservation price shift at
q=50. The ×1000 hack was applied at construction so config files could use human-scale
gamma values (e.g., 1e-6 instead of 1e-3).

**Failure on LINK:** LINK/USDT has σ ≈ 5.9e-3/sec (log-return), σ² ≈ 3.5e-5 — approximately
40,000× larger per unit time than BTC. With the ×1000 hack and config gamma=1e-6:

```
effective gamma = 1e-6 × 1000 = 1e-3
skew at q=50  = 50 × 1e-3 × 3.5e-5 × 3600 × 9.0 ≈ 56.7 ticks
```

The reservation price is shifted 56.7 ticks ($0.567) from mid for a 50 LINK inventory
— 5.67 natural spreads. Every requote places an inventory-skewed bid or ask far outside
any rational pricing, producing catastrophic adverse fills and essentially zero fill rate
on the un-skewed side.

**Fix:** Removed the ×1000 factor entirely. All configs must now supply the actual gamma
value that produces the desired dollar skew. For the calibrated A-S on LINK with 2-tick
(≈$0.02) skew at q=50:

```
γ = target_skew / (q × σ² × T × mid)
  = 0.02 / (50 × 3.47e-5 × 3600 × 8.98)
  = 3.57e-4
```

**Breaking change:** All BTC configs using gamma=0.086 (calibrated for the ×1000 era)
now produce 1000× smaller skew. BTC configs need gamma ≈ 86 for equivalent behaviour.

**Contribution:** Documents this cross-asset calibration failure mode. Identifies the root
cause (implicit unit rescaling at construction that was not visible in config files) and
provides the correct per-asset gamma derivation formula. Shows that sigma² varies by
40,000× across BTC and LINK, making it impossible for a single hardcoded scaling constant
to be appropriate for both assets.

---

## 27. GLFT Formula Spread Blowup on Low-Kappa Assets

**Finding:** The GLFT ergodic spread formula contains the term:

```
(1 + κ/γ)^(1 + κ/γ)
```

which grows superexponentially as κ/γ increases. For LINK parameters
(σ_d=0.053 $/√s, A=0.072 /s, κ=208 /tick, γ=feasible values):

| γ | κ/γ | (1+κ/γ)^(1+κ/γ) | Half-spread |
|---|-----|-----------------|-------------|
| 4.3 | 48 | ~10^78 | >> $1 |
| 43 | 4.8 | ~8,300 | ~8.5 ticks |
| 430 | 0.48 | ~1.6 | ~1.0 tick |

Even at γ=430 (producing 200× stronger inventory skew than desired), the formula spread
is barely touch-posting. For any economically sensible γ the spread blows up to dozens
of ticks — the formula makes GLFT unquotable on LINK.

**Root cause:** LINK has κ ≈ 2.08/tick (from Contribution 25), but the GLFT formula uses
κ in units of 1/dollar. At $9 price, 1 tick = $0.01/9 = $0.0011 in fractional terms. The
GLFT A=0.072 and κ=208 are calibrated from the fill curve in tick units, but the dollar
sigma σ_d=0.053 interacts with these parameters to make the spread term dominate.

**Fix:** Added `max_spread_bps` parameter to GLFT strategy. When set, the formula spread
is capped:

```python
if self.max_spread_bps is not None:
    max_half_spread = self.max_spread_bps * mid / 20000.0
    half_spread = min(half_spread, max_half_spread)
```

With `max_spread_bps=11.0` (≈1.1 ticks for $9 LINK), GLFT posts at touch while its
reservation price formula continues to manage inventory. This decouples the spread
decision from the spread formula and uses the formula only for inventory skew.

**Implication:** GLFT is practically unusable on assets where the formula spread dominates
inventory considerations. The `max_spread_bps` ceiling is a pragmatic fix that preserves
the reservation price component while discarding the (blowup-prone) formula spread. This
exposes a design limitation of the original GLFT framework for assets outside the
parameter range it was calibrated for.

**Contribution:** Characterises the GLFT spread blowup phenomenon for low-kappa, moderate-
volatility assets. Provides the `max_spread_bps` ceiling as a minimal fix, and identifies
the underlying cause (superexponential growth in (1+κ/γ)^(1+κ/γ)) as a warning for applying
GLFT outside its originally intended parameter range.

---

## 28. Classical MM Calibration Workflow on LINK: Flat A-S Outperforms Calibrated by 2×

**Experiment (Exp 52):** Ran three variants of the A-S/GLFT framework on LINK/USDT April 2026
(30 days, Apr 1–30) using Approach C kappa (κ=2.08) and corrected calibration throughout:

| Strategy | Description | Total PnL | Mean/day | Std/day | Sharpe | Win rate | Fills |
|---|---|---|---|---|---|---|---|
| **A-S flat** (γ≈0) | No inventory skew, touch posting | **+$1,428** | +$47.6 | $49.0 | **0.97** | **90%** | 94,226 |
| A-S calibrated v2 | γ=3.57e-4, 2-tick skew at q=50 | +$677 | +$22.6 | $37.0 | 0.61 | 67% | 95,651 |
| GLFT touch v2 | γ=4.3, max_spread=11bps | +$648 | +$21.6 | $37.3 | 0.58 | 67% | 95,672 |

Both calibrated variants are matched to produce identical theoretical skew (2 ticks at q=50
LINK) using correctly derived parameters. All three post at touch (11 bps). Fill counts are
nearly identical (~95k). The flat A-S outperforms by **2.1× in PnL** and **60% in Sharpe**.

**Mechanistic explanation:** LINK fills are sweep-driven, not spread-sensitive. With a permanent
10-tick natural spread, fills occur when a large market order sweeps through the entire book to
our price level. These sweeps are not correlated with our inventory state — they arrive randomly.
The moment a sweep arrives, it fills us regardless of which direction the inventory is being
managed. The reservation price skew means that:

- When long, our bid is shifted down → we quote further from mid → fewer fills on the ask
  side (where we *want* to fill to reduce inventory)
- When short, our ask is shifted up → symmetrically, fewer fills where we want them

The net effect is that inventory skew *reduces* the rate of inventory-unwinding fills without
protecting against adverse sweeps. The flat MM stays at touch on both sides and lets the
inventory cycle naturally, capturing both sides of random sweeps.

**A-S optimal spread insight:** At γ→0, the formula spread = 2/κ ≈ 1 tick = 11 bps. The
flat A-S is not an arbitrary simplification — it is the formula's own recommendation when
inventory skew is zero. The calibrated v2 provides no spread advantage because both post at
the same 11 bps min_spread_bps floor.

**Contribution:** Provides a direct controlled experiment showing that inventory skew management
is counterproductive on step-function fill curve assets. Derives a general condition: when fills
are sweep-driven rather than spread-sensitive, reservation price skew reduces fill rate on the
desired side without compensating protection. The result generalises beyond LINK: any asset where
the fill curve is approximately flat (or step-function) across the range of inventory skew applied
will exhibit this same degradation under calibrated A-S or GLFT.

---

## 29. L2 Queue Simulation: Quantifying Backtest Optimism on LINK

**Motivation:** The standard backtest fill model (`queue_model='none'`) fills any resting order
immediately when price is matched. Contribution 20 showed that the L2 queue at LINK's best bid
contains ~4,000–8,700 LINK of resting orders — 1,000×–4,000× our 5-LINK order. The backtest
model thus over-counts fills severely at any quoted price outside the inside-spread regime.

**Implementation:** Extended the `OrderManager` with a `queue_model='l2'` mode using a proper
queue-clearing fill mechanism. Each submitted order carries `queue_ahead` — the estimated depth
ahead of us at submission (scaled by `queue_fraction`). Fills accumulate traded volume from
the moment of submission; the order only fills once cumulative volume exceeds `queue_ahead`:

```python
vol_to_us = vol_after - max(order.queue_ahead, vol_before)
fill_qty = min(order.remaining, vol_to_us)
```

**Queue scaling:** Raw Binance best-bid depth is ~8,600 LINK (mean). Posting a 5-LINK order at
the touch, queue_fraction=1.0 would mean 8,600 LINK must trade before we fill — essentially
never in a 0.5s window (median trade = 2 LINK, ~1 trade/window). `queue_fraction=0.001` models
~1 competing MM of our size: 8.6 LINK ahead, still at the conservative end.

**Results (A-S flat + L2 queue, queue_fraction=0.001 vs no queue).** Source:
`experiments/52_link_classical_mm/` — `results_as_flat` for the no-queue column and
`results_as_flat_queue` for the L2 column, both 30 days, verified 2026-11-16.

| Metric | No queue | L2 queue | Change |
|---|---|---|---|
| Total PnL (30 days) | +$1,428 | +$588 | **−59%** |
| Mean PnL/day | +$47.6 | +$19.6 | −59% |
| Daily std | $49.0 | $18.3 | **−63%** |
| Daily Sharpe | 0.97 | **1.07** | +10% |
| Win rate | 90% | 83% | −7pp |
| Fill records | 94,226 | 107,562 | +14% (partial fills) |
| Avg markout bps | +4.14 | +2.73 | −34% |
| Typical adverse fill rate | ~24% | ~45% | +21pp |

**Key insight — Sharpe paradox:** Despite a 59% PnL drop, Sharpe *increases* from 0.97 to 1.07.
The queue model eliminates most fills on normal days (only large sweeps clear the queue), so
daily PnL variance collapses from $49² to $18². P&L now comes in infrequent large pulses
(bulk fills when a sweep clears the queue), making each "fill day" highly profitable and most
days near-zero.

**Adverse selection under queue model:** Adverse fill rate rises from 24% to 45%. When an order
*does* fill (i.e., a sweep large enough to clear ~8 LINK), it is almost always an informed sweep
— the market was already moving against us while we waited in the queue. This is the actual
adverse selection cost that the no-queue model cannot capture.

**Fill record vs fill volume:** Fill records increase (+14%) because each partial fill as volume
trickles past queue_ahead creates a separate `Fill` entry. However, filled volume *per record*
is lower on average. The total filled notional is less, not more.

**Interpretation:** The no-queue model overstates PnL by ~2.4× for LINK touch posting. The queue
model provides a lower bound: in reality queue position is dynamic (we may be placed anywhere in
the queue based on order submission timing). The true answer lies between the two models. The
+$588 result should be viewed as a conservative estimate and +$1,428 as an upper bound.

**Contribution:** Implements and validates an L2-based queue-clearing fill mechanism in the
backtest engine. Quantifies the optimism of the standard fill model at 2.4× on LINK — a
significant source of backtest overstatement. Introduces `queue_fraction` as a calibration
handle for the "effective competing depth" ahead of our order, derived from L2 snapshot data
(Contribution 20's finding that median depth is ~8,600 LINK). Demonstrates the Sharpe paradox:
queue models simultaneously reduce PnL and improve risk-adjusted metrics because they select
only the rarest, most adversely selected fills, concentrating P&L variance while reducing its
mean. The adverse selection spike (24% → 45%) is the direct empirical consequence of queue
position: resting deeper in the queue means filling only when the market has already moved.

**Corroborating literature:** The economic value of queue position quantified here is the
empirical counterpart of Moallemi & Yuan (2017); the result that orders which *do* fill from
deep queue positions are more adversely selected is the adverse-selection/latency mechanism
modeled by Lehalle & Mounjid (2017). The 2.4× optimism of first-touch fill models also
explains why published crypto-MM backtests using that model report profits. Lalor &
Swishchuk (2024, arXiv:2409.12721) document the same general failure mode on CME futures
(ES/NQ/CL/ZN): simulating the price process and the order-fill process independently — i.e.
"price touched my level" ⇒ "I was filled" — systematically overstates short-horizon MM
performance, and folding adverse selection into the fill simulation brings results back down
to realistic levels. The L2 queue model here, and the exp 62 marketable-on-arrival fix (C30),
are this project's own instances of exactly that correction.

---

## 30. The Queue-Priority Decomposition: All Profitable Results Are Inside-Spread Artifacts

Sources: exp 53 (the quoted-width and queue-fraction sweeps), exp 58, exp 62 (the corrected
engine). Interval estimates for the sweep are in `thesis/intervals.md`.

**Motivation:** Across the entire project, every profitable backtest (classical A-S/GLFT and RL,
on LINK) shares one structural feature: it quotes *inside* the natural bid-ask spread. The
backtest fill model (`order_manager.py`, `queue_model='none'`) fills a resting order on the
**first** trade that touches its price, granting the simulated market maker **absolute queue
priority** — as if it were the only participant at that price level. This contribution decomposes
all results by quote regime and shows that profitability is entirely a function of this
unphysical priority assumption, not of strategy class.

**The fill-model artifact (verified in code):** The strategy posts a bid at `mid − δ` ticks
(`avellaneda_stoikov.py:157`, `reinforcement_learning.py:433`). LINK's natural spread is exactly
10 ticks (5 per side) for 99.9% of April 2026 (median = mean = 10 ticks, p10 = p90 = 10).
The fill condition (`order_manager.py:181`) fills the bid on **any** sell trade at price ≤ bid.
Ordinary sells print at the natural bid (`mid − 5t`), which is ≤ any inside quote (`mid − δ`,
δ < 5), so **every** ordinary sell fills the inside order. The backtest thus credits the inside
quote with the entire taker flow that, in reality, would clear against the ~8,600 LINK of orders
already resting at the natural bid ahead of it.

**Regime decomposition (LINK April 2026, 30 days, zero fees, A-S flat):**

| Regime | Half-spread | Inside natural touch? | Honest fill model? | Fills/day | PnL/day | 1s markout |
|---|---|---|---|---|---|---|
| Deep inside | 2 ticks | yes (3t inside) | **no** | 7,673 | +$35 | +0.98 bps |
| Inside (opt) | 4 ticks | yes (1t inside) | **no** | 7,288 | **+$94** | +2.80 bps |
| At touch | 5 ticks | at | partial | 2,502 | +$33 | −0.41 bps |
| Outside | 8 ticks | no (3t outside) | **yes** | 216 | +$2.5 | −0.65 bps |

The only regime where the price-only fill model is physically honest is **outside the natural
spread**: there, filling genuinely requires the price to trade *through* your level (a sweep),
so there is no queue to jump. That regime earns **+$2.5/day** with a *negative* 1s markout —
i.e. every fill is initially adverse, and the small positive total comes only from longer-horizon
inventory mean-reversion.

**Queue-position sensitivity (at-touch + L2 queue model, `queue_fraction` = share of visible
depth ahead of us):**

| Position | Depth ahead | PnL/day | Markout |
|---|---|---|---|
| Front (~1 competing order) | 9 LINK | +$11.8 | — |
| ~17 orders | 86 LINK | +$2.8 | — |
| ~86 orders | 431 LINK | +$0.4 | — |
| ~170 orders | 863 LINK | +$0.9 | — |
| Mid-queue (realistic retail) | 4,313 LINK | +$1.0 | **−2.9 bps** |

From 5% of visible depth onward, PnL is pinned at a sub-$1/day noise floor with a negative
markout: the only fills that clear a large queue are informed sweeps moving against the maker.

**RL is the same artifact, harder.** The TabularQ policy (Contribution 23, +$45.94/day on
April 2026) runs through the identical engine and fill model. Its action space
(`reinforcement_learning.py:124`) is anchored on the natural spread with explicit
`inside_sym` / `near_sym` / `at_sym` / `outside_sym` actions. The trained greedy policy chose
inside/at-touch actions almost exclusively — proven by its fill rate: **median 4,970 fills/day
(min 1,495, max 8,311)**, every single day 7–38× above the honest outside-spread ceiling of
216 fills/day. The RL did not discover a real edge; it discovered that the backtest rewards
inside-spread quoting with free priority and learned to harvest it (the genuine, transferable
part of its behaviour is regime-dependent halting, not the spread capture). Contribution 23's
"TabularQ outperforms A-S" is therefore true only *relative to* A-S within the same fictitious
fill regime — both are inside-spread artifacts.

*Overfit demonstration (exp 58).* To close the "you never gave RL a fair chance under the honest
model" objection, a paired test runs the **same TabularQ** on the same 3 LINK days under two fill
models, with train = eval and 200 epochs (licensed to memorise). The control (19-action space,
`queue_model='none'`) overfits to **+$58/day** (best +$88) — reproducing the artifact. The honest
arms (a 63-action at-touch/outside-only space so no inside quote can inherit the first-touch
artifact under `queue_model='l2'`) **cannot overfit to profit at all**: best stable PnL +$0.7/day,
single-epoch bests $4.7–8.5 of pure noise, the control's *worst* eval far above every honest *best*.
A generous queue assumption (qf=0.05) and a continuous-state DQN both fail too — the DQN converges
to **~0 fills/day** (given no edge, not quoting dominates). RL given the artifact finds +$45–88/day;
under the honest L2 model **no policy over the observable state** profits, even by memorisation.
This is a statement about *causal* policies, not about whether in-sample profit exists at all — a
foresight strategy would profit (see Contribution 34). (See
`experiments/58_rl_honest_overfit/findings.md`.)

**BTC is the control that confirms the mechanism.** BTC RL (Contribution 24, −$2.09/day, 0% win)
is not an independent failure. BTC's natural spread is 1 tick; the BTC action space
(`reinforcement_learning.py:169`) starts at 5 ticks and ranges to 80 — **every action posts
outside the natural touch**. BTC RL is therefore forced into the honest fill regime and loses,
exactly as LINK does in its outside-spread (+$2.5) and at-touch-with-real-queue (~$1) regimes.
The asset that *cannot* quote inside its spread (because the spread is 1 tick) cannot produce
the artifact, and produces no profit.

**The unified law:**

> Every positive backtest in this project lives inside the natural spread under the no-queue
> fill model. Every result in the physically honest regime — outside the spread, or at-touch
> behind a realistic L2 queue — is ≈0 or negative. This holds across both assets (BTC, LINK)
> and both strategy classes (classical A-S/GLFT, tabular/deep RL). The microstructure "edge"
> is not a strategy edge at all; it is a **queue-priority rent**. No strategy can capture it
> without being first in the queue, which is a function of latency and venue infrastructure,
> not of quoting logic.

**Contribution:** Provides a single decomposition that explains every result in the project —
profitable and unprofitable, classical and RL, LINK and BTC — through one variable: whether the
quote sits inside the natural spread under an absolute-priority fill model. Demonstrates that the
LINK "profitability" (including the RL outperformance) is an artifact of unmodelled queue
position, and that the only physically honest regime (outside-spread / behind-queue) is
break-even-to-negative on every asset and strategy tested. Reframes Contributions 16–23 as
measurements *within* the artifact rather than evidence of a retail-accessible edge, and
establishes that distinguishing a genuine market-making edge from a queue-priority rent requires
either L2 queue-position modelling or live order placement — neither of which is captured by
the standard trade/quote backtest.

**Addendum — regime-conditional honest markout (does any regime escape?).** To test whether a
regime/timing filter could rescue honest passive MM, the outside-spread (8-tick) fills were
re-run with per-fill capture (`config_spread_17p8_full.json`, `save_full=true`) and each fill's
1s markout was conditioned on UTC hour, trailing-120s realized-vol tercile, and post-sweep
timing (largest trade in prior 5s ≥ p95). Across 6,476 fills over 30 days
(`analyze_honest_markout.py`):

- **Overall: −0.634 bps, 12.6% positive** — adverse, confirming the verdict.
- **By hour:** every hour negative except hour 23 UTC (+0.020 bps — a statistical zero).
- **By vol:** adverse selection shrinks sharply with volatility (low −0.91, med −0.90,
  **high −0.095 bps**).
- **By post-sweep:** *less* adverse after a sweep (−0.46 vs −0.64) — refuting the prior
  hypothesis that thin-queue post-sweep fills would be more adverse.
- **high-vol × post-sweep: +0.381 bps (n=142)** — the only genuinely positive cell.

The positive cell is the **overshoot-catch** effect: a large sweep in volatile conditions
overshoots, and a passive order resting beyond the touch catches the bounce-back. It is real and
directionally sensible, but **economically negligible for passive MM**: 142 fills over 30 days
(~5/day) at +0.38 bps ≈ **$0.24 total over the month** (~$0.01/day), and statistically marginal
given single-fill markout noise. The regime/timing escape is therefore effectively closed: the
honest passive-MM edge is zero-to-negative in every economically meaningful regime. Notably, the
overshoot-catch is the *first positive-markout signal* found in the project, and it is naturally
a **taker** trigger (deliberately place to catch the bounce, instantly, no queue), not a passive
one — motivating the maker→taker pivot rather than rescuing passive MM.

**Corroborating literature:** The decomposition's verdict — MM profitability is gated by queue
priority, which is bought with speed/infrastructure — is consistent across the empirical HFT
literature: modern MM profits accrue to the fastest, queue-privileged participants (Menkveld
2013; Baron, Brogaard, Hagströmer & Kirilenko 2019), the contest for priority is an arms race
in speed (Budish, Cramton & Shim 2015), and queue position itself carries quantifiable value
on large-tick instruments (Moallemi & Yuan 2017). The contribution does not contradict
published *profitable* crypto-MM backtests — it explains them, since they overwhelmingly use
the same first-touch fill model dissected here.

**Scope and rebates.** All claims are scoped to: Binance **spot** BTC/USDT and LINK/USDT,
May 2025 – April 2026 data, the ~100ms retail latency class, order sizes ≪ L1 depth, and
zero fees (which makes every negative result an *upper bound* on retail economics). One
deliberate exclusion: on venues with **maker rebates** the maker leg carries an additional
revenue term not modeled here. This does not alter the verdict — rebates accrue only on
fills, and fills require queue priority, so the rebate is captured by whoever owns the queue;
it is one more component of the same queue-priority rent, not an escape from it.

**Corrected-engine addendum (latency adverse selection — exp 62).** A later audit found
the fill engine treated a *marketable-on-arrival* order (one that becomes active into a
market already through its limit, because the mid moved during the 100ms latency) as a
passive maker: it filled at the stale limit and, under the L2 model, made it wait in the
same-side queue (so it usually never filled). In reality such an order is a **taker** — it
crosses the spread, takes the opposing liquidity immediately, and bypasses the same-side
queue. The engine was corrected (commit `24a687f`; marketable-on-arrival → taker at the
touch, priced off references at-or-before arrival, no look-ahead; verified by 6 unit + 5
integration invariants; latency-0 results byte-identical). Re-running the honest at-touch
LINK MM on the corrected engine over all 30 April days, with a realistic 4.5bps taker fee
on those crossing fills, moves the honest cell from "≈breakeven noise floor" to
**−$7.93/day, negative on 30/30 days** (~10–15% of fills are toxic latency-adverse takers,
1s markout ≈ −4 ticks). The old engine was systematically *too kind* to the honest MM by
burying these crossings in the queue. This **strengthens** the verdict: honest market
making is not merely unprofitable-at-the-margin but *reliably money-losing* once latency
adverse selection and fees are modeled; the inside-spread artifact (which never crosses the
ask, hence never converts to a taker) is unaffected. RL re-eval is unchanged (the honest
policies avoid the bleed by halting/quoting wide and still cannot profit; the control
artifact prints ~+$26/day as before). See `experiments/62_engine_fix_reruns/`.

---

## 31. Taker Pivot: A Real Signal Capped at ~1 bps — Latency-Robust, Fee-Tier-Bound

**Motivation:** Every market-making result is an inside-spread queue-priority artifact
(Contribution 30). A taker crosses the spread for instant fills and needs no queue priority,
so it sidesteps that constraint entirely. This tests whether short-horizon directional signals
can be monetised by a taker, using tick data + a realistic 100ms latency model.

**Method (latency-aware, tick-resolution):** signal computed at time *t* from data ≤ *t*;
order sent at *t* fills at *t*+latency at the **actual ask** (long) / bid (short); exit crosses
back at *t*+latency+hold. PnL = exit_fill − entry_fill in ticks — spread cost and latency
slippage both emerge from real fills, no hardcoded cost. BTC spot, 41 days across May 2025,
Jun–Jul 2025, Apr 2026. Signals: momentum (trailing return sign), OBI (L1 imbalance),
overshoot-fade (fade large sweeps in high vol), plus a random-direction control.

**The signal is real and queue-independent.** Top-decile momentum/OBI, per-day mean round-trip:

| Signal | 0.5s | 5s | 10s | days>0 | control (random) |
|---|---|---|---|---|---|
| Momentum | +122 t | +471 t | +588 t | 100% | −1.7 t |
| OBI | +182 t | +692 t | +882 t | 100% | −1.7 t |

The random control sits at the −1.7-tick spread floor everywhere; momentum/OBI are positive on
100% of days **including the volatile Jun–Jul 2025 regime where every MM strategy failed.** The
edge genuinely predicts direction net of latency+spread — not a lookahead artifact.

**Sub-finding — BTC sweeps continue, they do not revert.** Overshoot-fade is strongly negative
(0% of days positive, −481 to −877 ticks): fading large sweeps loses, riding wins. This is the
*opposite* of the LINK honest-markout overshoot-catch — the reversal effect does not transfer to
BTC. Internally consistent (overshoot-fade ≈ −momentum).

**But the per-trade edge is capped at ~1 bps and nothing lifts it.** Converting to bps
(tick = $0.01 at ~$103k mid ≈ 0.001 bps), a 30-day selectivity/conviction/hold sweep shows the
gross edge plateaus at ~1.1 bps and refuses to grow:

| Lever | Result |
|---|---|
| Selectivity (p90 → p99 → p99.9) | OBI flat ~0.8–1.1 bps; **momentum *decreases*** (latency adverse selection bites hardest on the biggest moves — by t+100ms the big move is already done) |
| Conviction (momentum ∧ OBI agree) | ~1.0–1.1 bps, no better than OBI alone |
| Hold (10 → 60s) | marginal (+0.2 bps) |
| **Latency (10 → 500ms)** | **OBI 0.90 → 0.69 bps; even at 10ms only ~1 bps** |

**The latency sweep is the key diagnostic: the edge is NOT latency-gated.** Dropping from 100ms
to 10ms (near-co-located) recovers only ~0.1 bps, because the OBI/momentum edge plays out over
*seconds*, not a sub-second pop. So being fast does not help — the signal is simply thin (~1 bps).

**Conclusion — the unified "edges belong to professional infrastructure" verdict, completed:**

| Edge | Real? | Binding constraint | Captured by |
|---|---|---|---|
| Market making | yes | **queue priority** | co-located (front of queue) |
| Taker (momentum/OBI) | yes (~1 bps) | **fee tier** (not latency, not queue) | sub-1-bps-fee players (MM/VIP rebate) |

A ~1 bps gross edge at 66–72% win is a viable HFT strategy *for a player paying <1 bps
round-trip* (market-maker rebate tier), but it is **negative net of even the lowest retail-ish
perp taker fee (3.6 bps round-trip), and hopeless against spot taker fees (~15 bps).** Both the
MM edge and the taker edge are real; both are claimed by professional infrastructure (queue
priority and fee tier respectively); **retail captures neither.**

**Caveats:** these are per-eval-point predictive means with overlapping positions (a
predictive-power metric, not a realisable position-constrained PnL), and market impact is not
modelled. Both make the realisable edge *smaller*, strengthening the negative conclusion.
Selection thresholds (signal decile, sweep-size percentile, vol median) are **trailing-window,
strictly ex-ante** (1h rolling, shifted) — verified by rerun to leave all conclusions
unchanged, as expected since the random-direction control at the same selection points already
bounded any selection effect at the spread floor. Scope: Binance spot BTC/USDT, 41–43 days
across three regimes, ~100ms base latency (swept 10–500ms), sizes ≪ L1 depth.

**Contribution:** Establishes that short-horizon directional predictability on BTC (OBI/momentum)
is real, robust across regimes, queue-independent, and — unlike intuition — **not latency-gated**;
its ~1 bps magnitude is a hard ceiling unmoved by selectivity, conviction, hold, or speed. Reframes
the binding constraint for the taker as the **fee tier** rather than queue position or latency,
completing a unified account in which every captured edge in crypto market microstructure is gated
by a piece of professional infrastructure retail lacks. Identifies cross-venue (spot↔perp lead-lag)
signal fusion as the only remaining lever that could produce a *larger* signal rather than a cheaper
cost.

**Addendum — supervised ML does not lift the ceiling (strict OOS).** A 3-class XGBoost on all 8
microstructure features (OFI, momentum, OBI, σ, spike ratio, λ-imbalance, lagged return, spread),
trained on Jun 2025 and evaluated out-of-sample on Jul 2025 (same regime, later) and May 2025
(different regime), using the identical latency-aware fill model:

| Regime (OOS) | XGBoost | OBI baseline | AUC(up) |
|---|---|---|---|
| Jun–Jul 2025 | +0.66 bps | +0.70 bps | 0.78 |
| May 2025 | +0.87 bps | +0.88 bps | 0.71 |
| **All OOS** | **+0.75 bps** | **+0.78 bps** | 0.75 |

XGBoost has genuine directional skill (OOS AUC 0.75) but **does not beat plain OBI on the
per-trade taker metric — it is marginally worse in both regimes**, and neither clears the 3.6 bps
perp fee. Two conclusions: (1) OBI already saturates the *tradeable* predictability — the residual
signal the other features add lives in sub-spread moves that don't clear the crossing cost; (2) the
model's probability margin is not aligned with move *magnitude* (higher AUC, lower per-trade bps),
so OBI magnitude is itself a better proxy for expected move size than a classifier's confidence.
The ~1 bps within-venue ceiling is therefore a genuine predictability wall, not an artifact of using
a simple signal — confirmed ML-proof under strict OOS. The fee tier remains the binding constraint;
cross-venue spot↔perp fusion is the sole remaining lever.

**Corroborating literature:** Each leg of this contribution lands on an established result.
(1) Signal real but sub-cost: the crypto microstructure consensus is that imbalance/flow
predictability "does not beat transaction costs" when taken (Cont, Kukanov & Stoikov 2014
for the signal; arXiv:2602.00776 for the crypto cost verdict). (2) ML adds classification
skill but little economics: the standard finding for LOB deep learning (Zhang, Zohren &
Roberts 2019 report strong classification metrics; Kearns & Nevmyvaka 2013 note the gap
between predictability and profit). (3) Latency *not* binding here is not in tension with
the latency-race literature (Budish, Cramton & Shim 2015): those races are *maker-side
queue/cancel races at the touch* — exactly the queue gate of Contribution 30 — whereas this
taker edge plays out over seconds and is therefore fee-gated, not speed-gated.

---

## 32. Reversion Is Shallow and Queue-Gated: Deep Liquidity Provision Is Concentrated Adverse Selection

**Motivation:** Two follow-ups to the queue-priority verdict. (1) Does *low-frequency* market making
— commit to a price, sit, and only modify on a genuine risk change — let a maker climb the L2 queue
through patience rather than buy priority via co-location? (2) Does a *deep-limit* reversion strategy
(post 50–500 ticks from mid, fill only on a dislocation, bet on mean-reversion) escape both
infrastructure gates at once — deep means little/no queue, maker means low fees?

**Methodological contribution — risk-based requote gate.** The standard tolerance compares the *new
optimal* quote (which tracks mid) to the resting price, so it makes the quote chase the mid and, under
a queue model, resets queue position on every drift — making "sit" impossible. We implemented a
config-flagged `requote_policy="risk"` that decouples requoting from mid drift: a mid approaching a
resting quote is allowed to ride into the fill (the option going in-the-money), and requoting fires
only on (a) σ change > threshold, (b) directional toxicity `|OFI|` against the resting side (which
*pulls* that side — distinguishing an informed approach from a noise approach), or (c) a change in the
quotable-side set. Per-side reconciliation leaves persisting sides untouched, preserving queue position.

**Finding 1 — queue-climbing does not rescue at-touch MM (exp 56).** LINK at-touch under the L2 queue
model, comparing price vs risk policy at queue_fraction ∈ {0.05, 0.5} (≈430 / ≈4,300 LINK ahead):
all configurations sit at the ~$0.6–0.8/day noise floor, and the risk-gated "sit and climb" policy is
**worse than the mid-chasing policy at both queue fractions** (30-day totals: risk −$4.1 / +$4.0 vs
price +$18.4 / +$23.2 at qf = 0.05 / 0.5), with *worse* adverse selection (markout −3.0 / −3.8 bps vs
−2.7 / −2.9 bps). The mechanism is the opposite of the climbing hypothesis: sitting longer increases
exposure to informed flow picking off the resting order, and that added adverse selection swamps any
queue-advancement benefit — the standing queue (thousands of LINK) is in any case too deep to climb
through ordinary flow within a holding window. Patience does not substitute for queue priority; if
anything it makes fills more toxic. Queue *depth* barely affects the result, confirming the binding
constraint is queue *position*, which sitting cannot manufacture.

**Finding 2 — deep-limit reversion is refuted; reversion is a shallow phenomenon (exp 57).** A
conditional-reversion study (fade a displacement of depth X over a 30s window, measure the 60s
reversion PnL in ticks), pooled over all LINK (~60 days) and BTC (43 days). *Note on n:* events
are sampled on a 1s grid with 30s windows, so observations overlap and the raw counts are
inflated ~30×; all conclusions rest on conditional means and the monotonic depth gradient, not
on n-dependent significance tests. The same applies to the touch-based addendum below
(overlapping placements at 1s spacing).

| Depth from mid | LINK mean | LINK P(profit) | LINK p5 tail | BTC mean | BTC p5 tail |
|---|---|---|---|---|---|
| 8–20t | +1.0t | 36% | −20t | (shallow +) | huge |
| 20–50t | +0.6t | 43% | −40t | −134t | −6,669t |
| 50–100t | 0.0t | 47% | −80t | −213t | −6,921t |
| 100–200t | −13.9t | 47% | −250t | −150t | −7,123t |
| 200–500t | −136.7t | 43% | −1,109t | −192t | −6,894t |
| 500t+ | −682t | 27% | −2,611t | −209t | −8,688t |

The reversion edge is confined to the **shallow near-touch band (8–50 ticks, ~+1 tick/fill)** — which is
exactly the queue-priority-rent regime already documented (the +$2.5/day outside-spread, Contribution 30).
Contrary to the deep-liquidity hypothesis, the edge does **not** grow with depth: it vanishes by ~50 ticks
and turns strongly negative beyond, *monotonically worse with depth*, with an explosively growing left
tail (LINK p5: −20t at the touch → −2,611t at 500t). BTC is negative at every depth with −$60 to −$87/unit
tails. No clean ex-ante separating signal exists at depth (the OFI/vol discriminator that appeared in a
3-day sample collapsed on full data; the few positive deep cells have n≈100 or catastrophic tails).

**Mechanism — adverse selection by selection.** A price move large enough to reach a deep limit is, almost
by construction, an *informed/regime* move rather than noise, so it continues. Noise reverts, but noise does
not travel 100+ ticks to reach you. Therefore **the deeper a maker posts, the more adversely selected every
fill is, monotonically** — deep liquidity provision is not "catching reverting overshoots" but standing in
front of informed moves with a fat left tail. Risk guardrails cannot rescue this: there is no
positive-expectation deep zone to gate into, and the only positive zone (the touch) is itself a queue rent.

**Contribution:** Establishes that the mean-reversion premium in crypto market making is a *shallow,
near-touch* phenomenon co-located with the queue-priority rent, and does **not** extend to deep liquidity
provision — the reversion-vs-continuation balance flips monotonically against the maker with depth, because
deep-reaching moves are selectively informed. Closes the "deep mean-reversion MM with risk guardrails"
branch with a clean negative, and adds the monotonic *adverse-selection-with-depth* result. Also delivers a
reusable risk-based requote policy (sit unless vol/toxicity/inventory changes) and the negative result that
low-frequency queue-climbing does not substitute for queue priority. Together with Contributions 30–31 this
completes the verdict: every positive zone in maker or taker space is gated by professional infrastructure
(queue position or fee tier), and the structural alternatives that appear to escape it — RL, low-frequency
sitting, deep reversion — each collapse back onto the same two gates.

**Corroborating literature:** "Adverse selection by selection" is the limit-order winner's
curse of Handa & Schwartz (1996) — a limit order fills exactly when the market most wants to
trade through it — sharpened here into a monotonic depth gradient. Conditional-on-fill
adverse selection of standing limit orders is the core empirical finding of Hollifield,
Miller & Sandås (2004), and the interaction of resting time, queue, and being picked off by
informed flow is modeled in Lehalle & Mounjid (2017). Finding 1 (sitting longer makes fills
*more* toxic, not better-queued) is that mechanism observed directly.

**Robustness addendum — touch-based fills (censoring check).** The grid study conditions on
displacement *sustained* at exactly t, which censors wick fills (price touches the level and
reverts within the window) — a real resting limit would have filled those *profitably*, so the
grid design could overstate deep adversity. A touch-based rerun (`touch_reversion.py`: limit
rests X ticks from mid for 30s; fill = **first** crossing of the level on a 250ms grid, at the
limit price; reversion measured 60s from the *fill* time) removes the censoring and confirms
the conclusion — if anything more sharply, because fills anchor at first touch and then absorb
the remainder of the move:

| Depth | LINK mean (ticks) | LINK p5 | LINK fills/day | BTC mean |
|---|---|---|---|---|
| 10t | +2.3 | −30 | 57,660 | −1,713 |
| 20t | +1.7 | −40 | 13,705 | −1,708 |
| 50t | −1.9 | −90 | 828 | −1,691 |
| 100t | −34.7 | −443 | 78 | −1,663 |
| 200t | −160.9 | −1,543 | 16 | −1,613 |
| 500t | −536.2 | −2,553 | 3.6 | −1,514 |

Same sign structure, same monotonic depth gradient, same explosive left tail. Mean time-to-fill
is 9–19s, i.e. deep fills happen *mid-move* and then ride the continuation — the
adverse-selection-by-selection mechanism observed at the fill itself rather than inferred from
end-of-window displacement. (Mid-touch is used as the fill trigger, which is *optimistic* for
the strategy; BTC depths of 10–500 ticks are 0.1–5 bps and thus all inside ordinary 30s noise,
so BTC is uniformly negative — consistent with the grid study.) The deep-reversion refutation
is therefore not an artifact of fill-time censoring.

---

## 33. Synthetic Ground-Truth Validation and the Zero-Profit Law Behind the Queue Verdict

**Motivation:** Two questions hang over every negative result in this thesis. (1) Is the
breakeven-to-negative honest regime a *bug* — a flaw in the engine's fill or P&L accounting, or in
the A-S/GLFT implementations? (2) If the code is sound, *why* is honest market making structurally
unprofitable, rather than merely unprofitable on this data? Contribution 33 answers both by
validating the machinery on markets whose profitability is known in closed form, then deriving the
equilibrium that makes the queue-priority verdict (Contribution 30) inevitable.
(See `experiments/59_synthetic_engine_validation/`.)

**(a) The engine is exact.** A fixed-spread quoter at the BBO, run through the real engine on a
market with a *constant* true value and Poisson taker flow, books P&L equal to the closed-form
spread capture to floating precision:

```
expected = n_fills × half_spread × size = 38,520 × $0.02 × 1.0 = $770.40
realized = $769.44   (residual −$0.96 = the 36-unit open inventory marked at mid)
```

With no adverse selection (constant value) every fill earns exactly the half-spread; the fill
condition and `cash + inventory × mid` accounting are correct. Mean-reverting (OU, +$558) and
mild-brownian (+$690) worlds are likewise profitable.

**(b) The negative control — short-gamma, not a rigged engine.** In a high-vol *martingale*
(σ=0.20 $/√s) the same fixed 2-tick quoter loses robustly across seeds (mean −$920, 12 seeds). This
is **not** informational adverse selection — the mid is driftless. It is the structural short-gamma
cost: the MM's ask is lifted as price rises and bid hit as price falls, so inventory and price are
negatively correlated and the realized inventory-variance cost scales with σ². A passive MM is
short a straddle; the spread is the premium. The engine books the loss correctly — it is not
mechanically positive.

**(c) The strategies are sound when fed the truth.** Real `AvellanedaStoikov` and `GLFTMarketMaker`,
**injected with the true σ** and run on an exponential-fill (A-S/GLFT-faithful) market, are clearly
profitable across constant, mild, and medium vol (100% of seeds positive), and **widen their
half-spread monotonically with σ and risk aversion** (A-S 1.0t→24.6t; GLFT 2.0t→16.2t) — the
`γσ²`/`θ` vol term doing its job. At the deliberately extreme σ=0.20 the profitable width band is
narrow (~8t) and each formula's own optimum brackets it (A-S overshoots via its κ·T scaling —
Contribution 27's miscalibration seen again; GLFT bottoms at ~16t because the σ-driven inventory
term dominates while the `(1+κ/γ)^(1+κ/γ)` factor explodes for γ≪κ), so both land at ≈breakeven
rather than clearly positive. The verdict is unchanged at realistic vol: the code finds the profit
whenever it should be there.

**(d) The zero-profit law — why honest MM is breakeven.** Parts (a)–(c) hold σ and the flow
parameters (A, κ) **independent**, which is the only reason the synthetic MM can be made profitable:
the vol-to-flow ratio `σ²/(Aκ)` is a free knob. In a real order-driven market they are coupled. Two
facts (Glosten & Milgrom 1985; Wyart, Bouchaud, Kockelkoren, Potters & Vettorazzo 2008):

1. *Volatility is flow.* Over time `t` there are `N = A·t` trades, so `σ_$²·t = N·σ_trade²`,
   giving the volatility per trade `σ_trade = σ_$/√A` — the irreducible adverse-selection cost
   between quoting and filling.
2. *Market-maker zero-profit.* Free entry competes the half-spread down to `δ* ≈ σ_trade`. The fill
   curve decays on scale `1/κ`, and in equilibrium the quoted spread sits there, so

   ```
   κ_equilibrium ≈ √A / σ_$        (κ falls as σ rises — a flatter fill curve)
   ```

`equilibrium_pinning.py` confirms this with real adverse selection (a fraction φ=0.5 of takers trade
in the direction of the next 5 s move). Locating the breakeven half-spread δ_be(σ) where mean PnL=0:

| σ_$ | fixed 2t quoter | δ_be (ticks) | δ_be/σ_$ | implied κ = 1/δ_be |
|---|---|---|---|---|
| 0.02 | +$118 | 2.0 (floored) | 100 | 0.500 |
| 0.05 | −$540 | 3.9 | 77.5 | 0.258 |
| 0.10 | −$1,436 | 7.6 | 76.0 | 0.132 |
| 0.20 | −$2,843 | 15.2 | 75.9 | 0.066 |

δ_be/σ_$ is constant (~76) — the breakeven half-spread is **linear in σ** (Wyart–Bouchaud), so the
market-clearing **κ = 1/δ_be ∝ 1/σ** (it halves each time σ doubles). κ is not free; zero-profit
pins it to σ. A fixed-κ quoter is living in a disequilibrium — profitable while σ is small,
catastrophic once σ exceeds the level its spread was set for. At the equilibrium κ the premium
exactly equals the adverse-selection cost: **honest expected profit = 0.** Breakeven is the fixed
point, not bad data.

**(e) The unification with Contribution 30.** `δ* ≈ σ_$/√A` assumes the spread can move freely. On a
**large-tick** asset (LINK, 1-tick floor) the spread *cannot* tighten to the zero-profit width, so
the market enforces breakeven on the **queue-depth** axis instead: the touch queue grows until the
marginal back-of-queue order breaks even — the ~8,600 LINK observed in Contributions 20/30. The
Wyart–Bouchaud spread equilibrium (small-tick, e.g. BTC) and the C30 queue-priority rent (large-tick,
LINK) are the **same zero-profit law**, enforced through whichever variable is free — **spread width
or queue position**. Queue priority is the scarce, retail-inaccessible resource precisely *because*
the spread lever is jammed on large-tick assets. This is the constructive complement to C30: when the
profit should be there (no queue, no informational adverse selection) the engine and both classical
strategies find it; in the real market the same theory that prices the spread predicts the
zero-profit honest regime.

**Corroborating literature:** Glosten & Milgrom (1985) — the adverse-selection spread that yields MM
zero-profit. Wyart, Bouchaud, Kockelkoren, Potters & Vettorazzo (2008) — the empirical "spread ≈
volatility per trade" law confirmed here as δ_be ∝ σ. Dayri & Rosenbaum (2015) — large-tick implicit
spread, the regime where the spread is floored and the balance shifts to the queue. Smith, Farmer,
Gillemot & Krishnamurthy (2003) — zero-intelligence order-book model in which spread and volatility
emerge jointly from flow, the theoretical basis for treating κ and σ as coupled rather than free.

---

## 34. The Perfect-Foresight Oracle: the In-Sample Edge Is Real but Information-Gated

**Motivation:** Contribution 30/exp 58 establish that no *causal* policy — over observable
microstructure state — profits under the honest L2-queue fill model. A natural objection: an
overfit strategy that *knew the future* (which fills will be followed by favourable vs adverse
moves) should profit even honestly. It should — and quantifying by how much sharpens the verdict
into its final form. (See `experiments/60_foresight_oracle/`.)

**Method:** an honest touch-quoter (post at best_bid/ask) is run through the real engine on LINK
April 1–3 2026 under `queue_model='l2'`, `queue_fraction=0.5` — the fills a realistic honest MM
actually receives (3,595/day). Each fill's forward markout is computed at horizons H ∈ {1,5,10,30}s
(`bid → mid(t+H)−price`, `ask → price−mid(t+H)`). Two sums are compared: over **all** fills (the
honest MM, no foresight) and over **positive-markout** fills only (a perfect-foresight oracle that
skips every adverse fill).

**Primary result — corrected engine** (`experiments/60_foresight_oracle/results/foresight_oracle.json`,
5,768 fills/day). This is the run the committed JSON holds and the one the chapters cite:

| Horizon | honest PnL/day (Σ all) | oracle ceiling/day (Σ positive) | % fills positive | mean markout (ticks) |
|---|---|---|---|---|
| 1 s | **−$9.78** | **$28.62** | 35.9% | −1.41 |
| 5 s | −$3.87 | **$34.03** | 43.0% | −0.71 |
| 10 s | −$2.87 | **$37.24** | 44.4% | −0.63 |
| 30 s | +$1.35 | **$47.24** | 48.2% | −0.24 |

*(Superseded pre-engine-fix run, retained for the record. Before marketable-on-arrival orders were
converted to takers the same quoter took 3,595 fills/day and the honest side was weakly positive:
$0.60 / $2.18 / $2.03 / $4.06 against ceilings $19.76 / $22.41 / $24.07 / $30.03 at
H = 1 / 5 / 10 / 30 s. The rerun overwrote that file in place, so these four rows are the one table
in this log with no committed JSON behind them — which is why `verify_contributions.py` flags this
entry, and the flag is doing its job. The correction moves the honest side from ≈breakeven to
negative and raises the ceiling by about 50%: the conclusion below is unchanged and sharpened.)*

**Findings:**
- **In-sample honest profit exists — but only with foresight.** Keeping only the 36–48% of fills
  with positive markout earns **$28.62–$47.24/day**, on a book where the causal quoter taking *all*
  of those fills **loses money at every horizon under thirty seconds**. The ratio is not a multiple;
  it is a sign change. Mean markout is negative at every horizon (−1.41 to −0.24 ticks) — the
  at-touch adverse selection of C30, now unmasked by the taker correction.
- **Exp 58's null is representational, not absolute.** A TabularQ over 120 microstructure buckets
  (or a 9-feature DQN) cannot condition on the future, so within any state bucket favourable and
  adverse fills aggregate and the learnable optimum is the bucket average — ≈0 honestly. The RL
  found ≈0 because its state cannot *separate* the good fills from the bad, not because no in-sample
  edge exists.
- **Foresight and the queue artifact are worth about the same, and the correction reversed their
  order.** On the pre-fix engine the ~$24/day ceiling sat *below* the queue-priority artifact
  (+$45–58/day, exp 58 control). On the corrected engine the artifact falls to **+$25.9/day**
  (`experiments/62_engine_fix_reruns/results/eval_rl_corrected.json`, control arm) while the ceiling
  rises to **$37.24/day** at ten seconds — so foresight now *exceeds* free priority rather than
  trailing it. Both remain the same order of magnitude, which is the point: perfect selection and
  free priority are substitutes of comparable value, and neither is retail-accessible. The ceiling
  is still conservative — it only keeps or drops the touch-quoter's existing fills, not where or
  when to quote.

**Conclusion:** the honest edge is **negative causally, +$37/day with perfect 10 s foresight.** Both
halves are the thesis. The profit lives entirely in *information retail does not have* — knowing
which fills are adverse — or equivalently in the *queue priority* that substitutes for that
information by letting uninformed flow fill you first. This refines Contribution 30's verdict to its
sharpest form: it is not that honest market making is mechanically unprofitable, but that all of its
profit is gated behind foresight or priority, neither of which is retail-accessible. Constructive
counterpart to Contribution 33: when an omniscient selector is allowed, the in-sample profit appears
exactly where the theory says the adverse-selection cost is being avoided.

---

## 35. Framing: Market Making Is a Short-Gamma (Short-Straddle) Position

This contribution is a *framing* result: it shows that the entire empirical arc above —
the zero-profit equilibrium (C33), the synthetic vol experiments (exp 59), the deep-reversion
refutation (C32), and the foresight oracle (C34) — is the textbook P&L of a **short-gamma
options position**, expressed in microstructure variables. The correspondence is exact at the
level of the P&L decomposition and breaks in exactly one place, which is itself the thesis.

**The identification.** Track inventory `q(t)` as the *delta* of the book. A passive maker
accumulates the wrong delta: price up → ask lifted → `q` falls; price down → bid hit → `q`
rises, so `dq/dS < 0` (negative gamma). Locally, `q(S) ≈ −(φ/Δ)(S − S_ref)`, where `φ` is the
fill intensity and `Δ` the tick — the linear-decreasing delta of a **short straddle struck at
the mid**. This is not an analogy; the resting two-sided quote *is* a written straddle
(Copeland & Galai 1983: the bid is a written put, the ask a written call).

**P&L decomposition.** Total P&L (`cash + inventory × mid`) splits into two flows:

```
dPnL = δ · dN      (spread capture: half-spread δ per fill, dN fills)   ← THETA
     + q · dS      (inventory mark-to-market)                            ← DELTA·dS
```

Over a price excursion, with `q ≈ −(φ/Δ)(S − S_ref)`:

```
∫ q dS ≈ −½ (φ/Δ) (ΔS)²        (negative convexity ∝ (ΔS)²)             ← GAMMA BLEED
```

Compare a delta-hedged short straddle, from the Black–Scholes identity `Θ = −½ σ² S² Γ`:

```
dΠ_short = ½|Γ| σ_impl² S² dt   (theta, premium decaying in your favour)
         − ½|Γ| (dS)²            (gamma bleed, cost of realised moves)
```

The map is term-for-term:

| Market making | Short straddle | Role |
|---|---|---|
| half-spread `δ` per fill | option premium / implied vol | what you **charge** |
| spread-capture rate `δ·dN/dt` | theta `½\|Γ\|σ_impl²S²` | positive carry for writing |
| inventory `q` | delta | unwanted directional exposure |
| fill intensity / tick `φ/Δ` | gamma `\|Γ\|` | speed of accumulating wrong delta |
| `∫q dS ≈ −½(φ/Δ)(ΔS)²` | gamma bleed `−½\|Γ\|(dS)²` | cost of **realised** vol |
| inventory skew (reservation shift) | delta hedging | pushing `q` → 0 |
| spread widens with σ (`δ*∝σ`, C33) | short vega | lose when vol rises |

The post-fill **markout** (C1, C12, exp 60) is the direct measurement of the gamma bleed
`−½|Γ|(dS)²`; the captured spread is the theta. Honest net ≈ 0 (exp 60: +$2/day, mean markout
−0.5 ticks) is theta ≈ gamma cost.

**Zero expected profit = a fairly-priced straddle.** A short straddle written at fair implied
vol (`σ_impl = E[σ_real]`) has `E[P&L] = 0`: the premium exactly funds the expected gamma bleed.
The Black–Scholes hedging identity `Θ = −½σ²S²Γ` says theta offsets expected gamma cost
*by construction*. The competitive market-making spread does the same: free entry sets
`δ* ≈ σ_trade = σ_$/√A` (C33), at which spread-capture rate = expected inventory/adverse cost →
`E[PnL] = 0`. **C33's zero-profit law is the Black–Scholes fair-pricing identity transplanted
into spread/queue variables**; the competitive spread is the market's fair *implied vol* for
liquidity provision.

**When the edge is non-zero — implied vs realised.** A short straddle profits iff realised
vol < implied; the maker profits iff realised vol < the vol its spread was priced for. The
synthetic experiments (exp 59) are exactly a short-vol book with implied (the spread) held while
realised σ varies: constant world = selling vol into dead calm (pure premium, large profit);
high-vol martingale = gamma blowup (−$920); the breakeven half-spread `δ_be ∝ σ` (exp 59c) is the
fair-implied-vol line, and `κ ∝ 1/σ` is the market continuously re-marking implied to realised,
pinning the book to breakeven. Regime dependence (C13, May vs June) is the textbook short-vol
signature: earn in quiet regimes, give it back in violent ones. A persistent edge therefore
requires forecasting realised vol/flow better than the spread reflects — the **variance-risk-
premium** of the options world, i.e. an *information* edge.

**The one place the analogy breaks — and it is the thesis.** A pure short-gamma book assumes the
underlying is *exogenous*: symmetric moves, `E[dS] = 0`, only `(dS)²` bleed. A maker's fills are
*selected*: the counterparty lifting the ask may be informed, so `E[dS | filled] ≠ 0` — an
adverse **drift** on top of the symmetric bleed (Bagehot/Treynor 1971; Glosten–Milgrom 1985).
This is short gamma to a counterparty with a superior forecast who trades only when right —
strictly worse than fair short gamma, and with no vanilla-option analog. The book has two layers:

- **Layer 1 — symmetric short gamma:** present even with uninformed flow (the synthetic −$920).
  Curable by charging enough spread (theta).
- **Layer 2 — adverse-selection drift:** the informed-counterparty selection; what makes the
  competitive spread adverse-selection-driven (Glosten–Milgrom) and honest markout negative even
  after spread.

**Queue priority is the Layer-2 defence with no options analog.** Being early in the queue means
being filled by *uninformed* flow before the informed arrive — writing the straddle only to noise
traders. The foresight oracle (C34) attacks Layer 2 from the other side: knowing future `dS` lets
you decline the adverse fills. Both convert the breakeven book to profit; both are retail-
inaccessible. This is why deep/wide quoting does **not** rescue high-vol making (C32): a price
move large enough to reach a deep quote is selectively informed and *continues* (adverse selection
by selection), so wide quotes in real markets carry *more* Layer-2 drift, not less — exactly the
monotonic deep-reversion loss. The synthetic wide-quote profit (exp 59, +$113 at 8 ticks) exists
only because the synthetic flow is Layer-1-only (uninformed) and non-competitive.

**Practical corollary (high-vol conservatism).** Quoting wider in high vol raises your implied vol
(premium per fill) and, if `κ` flattens so fills still arrive, *can* be profitable — but only
against Layer 1, and only out of equilibrium. In a competitive market `κ ∝ 1/σ` means the
conservative width that still gets filled *is* the fair-vol width → breakeven; quoting wider than
that gets you crowded to the back of the queue and unfilled. The legitimate "make money in stress"
edge — quoting wide when competitors flee so the spread overshoots realised vol — is the variance-
risk-premium earned for **bearing risk with capital**, and on a large-tick asset (LINK) it is
unavailable anyway because the spread lever is jammed at one tick and competition runs on the
queue, not the spread (C30/C33). So conservative quoting helps against symmetric vol but cannot
manufacture a retail edge: it neither removes Layer-2 adverse selection nor escapes the zero-
profit pin.

**Literature.** Copeland & Galai (1983) — dealer quotes as a written put + call; the spread is the
option premium (the foundational "limit order = short option"). Bagehot/Treynor (1971);
Glosten & Milgrom (1985) — adverse selection (Layer 2). Stoll (1978); Ho & Stoll (1981) — dealer
inventory risk (Layer 1). Grossman & Miller (1988) — liquidity suppliers compensated for risk-
bearing. Bouchaud, Bonart, Donier & Gould (2018), *Trades, Quotes and Prices* — the modern
microstructure treatment of maker P&L, the short-vol framing, and the spread–vol relation.
Sinclair (2013), *Volatility Trading*; Taleb (1997), *Dynamic Hedging* — the short-gamma P&L
decomposition (theta vs gamma, realised vs implied). Foucault, Pagano & Röell (2013),
*Market Liquidity* — the limit order as a free option. Wyart, Bouchaud et al. (2008) — spread ≈
volatility per trade (the fair-implied-vol line empirically).

---

## 36. The Cross-Venue Escape Closes: LINK Spot↔Perp Are Contemporaneously Integrated

**Motivation:** the register's one unrefuted hypothesis was that a *cross-venue spot↔perp lead-lag*
could yield a **larger** signal — the single lever that might produce a bigger edge rather than just
a cheaper cost, escaping both the queue gate (maker) and the fee gate (taker). LINK April 2026,
30 days, spot + perp. (See `experiments/61_link_spot_perp/`.)

**Spread structure.** Median dollar spreads: spot $0.0100 (10 ticks), perp $0.0010 (1 tick) — the
perp is 10× tighter, confirming exp 54. The perp is the tight, liquid, BTC-like venue; a passive
maker on it is forced outside the spread into the honest/losing regime (the C24/C30 mechanism), so
**the perp offers no inside-spread artifact and cannot rescue passive making.** Basis is a stable
≈ −5.5 bps (perp below spot).

**Lead-lag — the make-or-break number.** A naive BBO cross-correlation (1 s grid) reported "spot
leads perp by ~1 s" (ρ=0.31), but the perp top-of-book is sampled at **1 Hz** (orderbook-snapshot
rate), so the perp mid is a stale snapshot that *always* appears to lag — a pure sampling artifact.
The **Hayashi–Yoshida estimator** (Hayashi & Yoshida 2005; lead-lag contrast Hoffmann, Rosenbaum &
Yoshida 2013) on **trade-vs-trade** prices — event-time, asynchronous, no gridding, no staleness —
overturns it:

| θ (perp shift) | −1.0s | −0.5s | **0.0s** | +0.5s | +1.0s |
|---|---|---|---|---|---|
| ρ(θ) | 0.196 | 0.214 | **0.236 (peak)** | 0.151 | 0.132 |

The peak is at **θ = 0 (contemporaneous)**; the 1 s "spot leads" was the BBO staleness. A weak,
diffuse spot-leads tilt remains (Σρ spot-side 3.93 vs perp-side 2.71) but it is smeared across lags,
not a sharp exploitable peak.

**Verdict.** The cross-venue lead-lag *signal* route is **closed**: at the 100 ms–2 s scale the
venues are contemporaneously integrated, so "trade spot on perp's lead" has no foundation. The only
surviving cross-venue construction is the capital/hedge play (warehouse on one venue, hedge the
directional continuation on the other) — which is the variance-risk-premium for risk-bearing
(Contribution 35), not retail alpha, and requires two-venue infrastructure. *Caveat:* resolution is
~100 ms (trade frequency ~4/s); a sub-100 ms HFT-race lead is unresolved but lies below the 100 ms
latency assumption and inside the infrastructure-gated regime, irrelevant to a retail strategy.

**Implication for the meta-verdict.** This was the last untested escape. It closes negative: every
real edge in crypto microstructure tested in this thesis is gated by queue priority (maker), fees
(taker), information/foresight (C34), or risk-bearing capital (C35) — none retail-accessible. There
is no third door in cross-venue. The two-gate meta-hypothesis stands across the full hypothesis
register.

---

## 37. Mapping the Curable Boundary: Widen + Speed Restores Latency Tolerance in the Layer-1-Only World

**Motivation:** Contribution 33 showed that the synthetic high-volatility world (σ=0.20) is
*Layer-1-only* — no informational adverse selection — so its short-gamma loss should in
principle be fully curable by pricing (widen the spread) and/or speed (track the mid). This
contribution maps that curable region precisely, including under the latency that the
corrected-engine addendum to Contribution 30 (exp 62) showed to be decisive. It does **not**
reopen the two-gate meta-verdict (C30/C36): the result is confined to the Layer-1-only synthetic
world by construction, and its purpose is to sharpen the Layer-1/Layer-2 boundary in C35's
framing, not to claim a retail edge. (See `experiments/59_synthetic_engine_validation/findings.md`,
Parts E–F; `high_vol_profit.py`, `breakeven_sweep.py`.)

**Part E — levers in isolation, on the corrected engine.** The exp 62 taker-on-arrival fix
changes how latency-adverse fills are priced, so Part E reruns the high-vol lever sweep
(exponential fills, 10 seeds) to confirm the levers behave as C33 predicts and to characterise
the latency gate honestly:

- **Widen** (Lever 1): 2t → 6t lifts −$514 → +$67 (50% days positive) — cushions the
  short-gamma bleed, but marginal and noisy; too wide starves fills.
- **Inventory skew** (Lever 2): *hurts the mean* (+$67 → −$369) while crushing variance
  ($590 → $41) — the high-vol cost here is a drift, not a variance, so flattening trades away
  return for nothing.
- **Speed** (Lever 3): requote 0.5s → 0.05s turns −$898 → **+$169 (80% days positive)** —
  tracking the mid removes the staleness pick-off. Levers 1–3 use latency=0 and are
  byte-identical to the pre-fix engine (the exp 62 fix is scoped to latency>0).
- **The latency gate** (Lever 4, now charged honestly): at the Lever-3 configuration (4t,
  requote 0.02s), **only exact zero latency is positive** — 0 ms +$153 (70%), 20 ms −$95
  (50%), 50 ms −$389 (40%), 100 ms −$786 (10%), 200 ms −$1,580 (0%). The pre-fix engine had
  estimated 20 ms as a marginal −$12; the corrected engine shows it is already solidly
  negative.

Read in isolation, Lever 4 suggests speed "fails" the moment any realistic latency is added — an
overly pessimistic reading of how curable Layer 1 actually is, because 4t/0.02s is only one
point in a 2-D (spread, requote) space.

**Part F — the joint sweep.** A single combined probe (8t, requote=0.05s, latency=0.05s) gave
**+$389.8 (70% days positive)** — sharply better than the 4t/0.02s/50ms cell (−$388.9).
`breakeven_sweep.py` generalises this to a full sweep: half-spread ∈ {6, 8, 12, 16} ticks ×
latency ∈ {0, 20, 50, 100, 200} ms, fixed requote=0.05s, β=0, 10 seeds/cell. Mean P&L
(days>0 in parentheses):

| half-spread | 0 ms | 20 ms | 50 ms | 100 ms | 200 ms |
|---|---|---|---|---|---|
| 6t | +$255 (60%) | +$165 (70%) | +$14 (60%) | −$309 (30%) | −$1060 (0%) |
| **8t** | +$262 (60%) | **+$463 (90%)** | **+$390 (70%)** | **+$188 (70%)** | −$581 (10%) |
| 12t | +$32 (50%) | +$196 (60%) | −$169 (40%) | +$175 (70%) | +$19 (50%) |
| 16t | +$106 (60%) | +$157 (80%) | −$50 (50%) | +$56 (70%) | +$127 (60%) |

**8t + 0.05s requote is robustly profitable across the entire 0–100 ms latency range**
(+$188 to +$463, 60–90% days positive), only collapsing at 200 ms (−$581, 10%). This extends
the latency-tolerant band from "zero only" (4t/0.02s) to roughly 100 ms — a realistic
non-co-located venue latency. 6t shows the monotone decay the 4t cell already hinted at
(positive at 0–20 ms, breakeven ~50 ms, negative beyond); 12t/16t are too noisy ($500–850 std
vs. $20–200 means) to read either way.

**Verdict — the boundary, and why it stays a boundary.** Yes: in the Layer-1-only synthetic
world, there is a combination — widen to the vol-appropriate ~8t *and* requote fast (0.05s) —
that is robustly profitable at realistic, non-zero latency. This refines C33's "the code finds
profit whenever it should be there" to a precise statement of *how much* spread and speed Layer
1 alone requires. But per C35's Layer-1/Layer-2 decomposition, an 8-tick resting quote that is
profitable against *uninformed* flow is, on a real venue, exactly the kind of stale level that
Layer-2 informed flow targets (the deep-reversion mechanism of C32) — so the boundary mapped
here does not relocate the C30/C36 meta-verdict. Its value is diagnostic: it shows the curable
Layer-1 problem has a real, latency-tolerant solution, which sharpens the claim that the
*remaining* honest-MM loss on real data (C30 exp 62: −$7.93/day) is a Layer-2, not a Layer-1,
phenomenon.

Reproduce:
```
python experiments/59_synthetic_engine_validation/high_vol_profit.py
python experiments/59_synthetic_engine_validation/breakeven_sweep.py
```

---

## 38. A Numerically-Solved HJB Model for the Two-Component Fill Intensity, and the Limits of the Linear-Decay Calibration

**Motivation:** `shifted_glft.py` (deferred C03) patches the two-component fill intensity
`λ(δ) = A_liq·e^{-κδ} + A_mom` into GLFT's closed-form formulas via `A_total = A_liq + A_mom`.
That substitution is exact only when λ itself is a pure exponential — for the two-component
form it silently changes `λ'(δ)`, which is exactly what the FOC for the optimal quote distance
depends on. This contribution (a) extends the empirical fill-intensity calibration to test
whether the "floor" should instead decay linearly to zero at some finite cutoff (the informal
proposal was: "the floor can't be constant, or fills would continue until eternity — propose a
slow linear decay"), and (b) replaces the closed-form hack with a numerically-solved HJB model,
`ShiftedGLFTNumerical` (`hft_market_maker/strategies/shifted_glft_numerical.py`), valid for
*any* λ(δ), not just exponential. `shifted_glft.py` itself is left untouched.

**Part A — does the data support a finite linear-decay cutoff?**
`scripts/calibrate_fill_intensity.py` refits

    λ(δ) = A_liq·e^{-κδ} + max(a - b·δ, 0)

against the constant-floor model `λ(δ) = A_liq·e^{-κδ} + A_floor`, using survival-based hazard
MLE (`fit_exponential_hazard` — correctly handles right-censored orders via `λ̂ =
n_events/Σ observed_time`) over δ ∈ {0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 7.5, 10, 15, 20, 30, 50, 75,
100} ticks, across four days (2025-05-13, 2025-05-20, 2025-06-15, 2025-07-05).

Result: **b ≈ 0 on all four days** (aggregate mean and median both round to 0.00000, range
[0.00000, 0.00000] to 5 d.p.), i.e. an implied cutoff `a/b → ∞`. The linear-decay model is
AIC-preferred over the constant floor on two of the four days (Δaic ≈ 31), but only because the
extra degree of freedom lets `(A_liq, κ, a)` fit the near-touch exponential decay slightly
better — not because a finite cutoff is detected. **Within 0.5–100 ticks, the toxic/momentum
floor is statistically indistinguishable from a true constant.** Aggregate linear-decay fit:
`A_liq=4.866/sec, κ=2.388/tick, a=0.0871/sec, r²=0.992`
(`analysis/fill_intensity_calibration.json`).

**Part B — `ShiftedGLFTNumerical`: solving the HJB for general λ(δ).** With the standard CARA
ansatz `u(t,x,s,q) = -e^{-γ(x+qs)}·e^{-γh_q(t)}`, the HJB reduces — for *any* λ(δ) — to a
coupled ODE system in `(t,q)`:

    h_q'(t) = ½σ_$²γq² − (1/γ)[g*(h_{q+1}-h_q) + g*(h_{q-1}-h_q)]
    g*(Δh) = sup_{δ≥0} λ(δ)·(1 - e^{-γ(δ+Δh)})

with terminal condition `h_q(T)=0` for all q — no liquidation penalty, matching the
`total_pnl = cash + inventory·last_mid` mark-to-market convention. The sup is found via Newton's
method on the FOC `F(δ) = λ'(δ)(1-z) + γλ(δ)z = 0`, warm-started from the pure-exponential
closed form `δ* = (1/γ)ln(1+γ/κ) - Δh`. At `Δh=0` this is exactly
`GLFTMarketMaker.optimal_half_spread`'s adverse-selection term `(1/γ)ln(1+γ/κ)`, and Newton
reproduces it to floating-point precision when `a=b=0` — the FOC is satisfied identically at
the warm start in that limit (see `tests/test_shifted_glft_numerical.py::FOCSolverTests`). The
PDE is integrated by stepping `τ=T-t` forward via explicit Euler over a reflecting-boundary
inventory grid (`q_max = ⌈max_inventory/order_size⌉ + q_buffer`); `h_q(τ)` grows at a
q-independent linear rate, so `Δh_q=h_{q+1}-h_q` converges to a stationary value — the
`τ=horizon` slice is the ergodic policy, exactly as GLFT's closed form is the ergodic
(infinite-horizon) solution for the exponential case. PDE solutions are cached on log-spaced
`σ_$` buckets (and `A_liq` buckets, if `kappa_from_stats=True`).

**Part C — why the default `b` is not 0, despite Part A.** With `b=0`, `g(δ;Δh)→a` as `δ→∞`
(approached, never attained). For the calibrated `(A_liq=4.87, κ=239/$, a=0.0871, γ=30)` this is
harmless — the near-touch local max of `g` (≈0.22) exceeds `a` (≈0.087), so the global sup is
attained at a finite `δ*≈0.5` ticks regardless. But this is parameter-dependent: if `a` were
ever larger relative to `A_liq/κ/γ` — a different instrument, a different regime, or a
`kappa_from_stats`-shrunk `A_liq` — `g` could become *monotonically increasing* toward `a` with
no finite maximizer, and Newton would run off toward an arbitrary numerical bound rather than a
true optimum. This is the formal version of "if the floor never decays, the optimal quote is
infinitely wide" — consistent with neither the math (no argmax exists) nor reality (BTC doesn't
move $billions in the time an order is live). A finite cutoff fixes this unconditionally:
`λ(δ)→0 ⟹ g(δ)→0` as `δ→∞`, so a finite global maximizer is guaranteed for *any*
`(A_liq,κ,a,γ)`. The default `b = a/1000` (cutoff = 1000 ticks = $10 ≈ 1bps on $100k BTC, 10×
past the calibrated range) is a pure tail regularizer: `e^{-κ·1000ticks}=e^{-2390}≈0`, so it
cannot move the near-touch optimum (verified by
`test_thousand_tick_cutoff_is_noop_near_the_touch`).

**Part D — an overflow bug, its fix, and the PDE-vs-closed-form gap on real data.**
The first solve against real σ_$ revealed that `_solve` overflows to `H(τ)=-1.06e301`
(uniform across all `q`) for σ_$ above the 10th percentile of real BTC volatility, silently
freezing the solver at the σ=0 answer (0.412 ticks) for every higher-vol input. Root cause:
`_delta_max` (the Newton search-domain bound in `_solve_foc`) defaulted to
`max(50/κ, 100·tick) = $1 = 100` ticks — *below* the cutoff `a/b = $10 = 1000` ticks. For `Δh`
whose true `g*`-maximizer lies beyond `_delta_max`, Newton clips `δ` to `_delta_max`, where
`λ($1)>0` still, so `g($1;Δh)=λ($1)(1-e^{-γ($1+Δh)})` blows up exponentially as `|Δh|→∞`
instead of `→0`. This fed into `H(τ)`'s RHS and drove the uniform `-1.06e301` within ~2 Euler
steps. **Fix:** `_delta_max = max(50/κ, 100·tick, a/b)`. At `δ=cutoff`, `λ=λ'=λ''=0` ⟹ `F=F'=0`
⟹ Newton is stuck (by construction) at `g*(cutoff;Δh)=0` for *any* `Δh` — the Part B
boundedness theorem (`g*(Δh)∈[0,A_liq+a]` ∀Δh, since `λ(cutoff)=0`) is now reachable. All 29
unit tests pass; `scripts/debug_pde.py` confirms `H(τ)` now grows smoothly/linearly in `τ` at
every tested σ_$.

Re-running against the realised σ_$ distribution of BTC/USDT 2025-05-13
(`scripts/check_shifted_glft_numerical.py`), same `(γ,κ,A_liq,a)=(30,239,4.87,0.0871)` for
all three models:

| σ_$ percentile | σ_$ | PDE half-spread (ticks) | GLFT (ticks) | ShiftedGLFT (ticks) |
|---|---|---|---|---|
| 10th | 0.0022  | 0.412 | 0.42   | 236.8     |
| 25th | 0.1205  | 0.413 | 1.56   | 12,651.6  |
| 50th | 1.2352  | 0.424 | 12.31  | 129,688.5 |
| 75th | 4.0352  | 0.455 | 39.31  | 423,674.0 |
| 90th | 7.3737  | 0.492 | 71.51  | 774,201.3 |
| 99th | 15.389  | 0.596 | 148.82 | 1,615,754.0 |

Across the full empirical range — the 99th-percentile σ_$ is 7,000× the 10th — the PDE
half-spread moves only **0.41→0.60 ticks**, independently reproducing the empirically observed
~1-tick BTC/USDT market spread (CLAUDE.md), while GLFT's closed form widens 350× and
ShiftedGLFT's `A_total` patch diverges to 1.6M ticks — the ill-conditioning already flagged for
`shifted_glft.py` (deferred C03) is visible at *every* σ_$ above the 10th percentile, not just
in extreme cases. Inventory skew at `q=±20` lots (max inventory) at median σ_$: PDE ±0.46 ticks
≈ GLFT's ±0.48 ticks (ShiftedGLFT's ±0.04 ticks reflects the same ill-conditioning). The PDE's
well-posedness (Part C) and its agreement with the observed market spread are independent lines
of evidence for the same conclusion: the regularized numerical model, not the closed-form
`A_total` patch, is the economically sound member of this family.

**Aside — why `g*(Δh)`, not `λ(δ)·δ`, is the right myopic objective.** Dropping risk-aversion
(γ→0) suggests a simpler objective: maximize expected profit per unit time,
`δ* = argmax_{δ≥0} λ(δ)·δ`. For the calibrated parameters this has a closed form
(`scripts/myopic_objective.py`, confirmed to 6 d.p.): the exponential piece peaks at
`δ=1/κ≈0.42` ticks (`f=A_liq/(κe)≈0.0075`), but the **floor piece dominates globally** at
`δ=a/(2b)=cutoff/2=500` ticks (`f=a²/(4b)≈0.2177`) — **29×** larger. Taken at face value this
objective recommends quoting 500 ticks ($5) from mid, absurd for a 1-tick-spread asset. The
flaw: `λ(δ)·δ` prices every fill at distance `δ` as a clean `+δ` profit, but the floor term
`a-bδ` *is* the momentum/toxic-flow component (Contribution 6) — a fill there means the
reference price already moved `~δ` toward the quote, so its true expected mark-to-market is
≈0, not `+δ`. `g*(Δh)=λ(δ)(1-e^{-γ(δ+Δh)})` has no such flaw: it rewards `λ(δ)` directly
(weighted by `1-e^{-γ(δ+Δh)}∈[0,1]`, never by `δ`), so `g*(cutoff)=0` because `λ(cutoff)=0`,
not via any `δ`-penalty. A "simpler" risk-neutral objective is therefore not simpler to get
*right* for a fill curve with a momentum floor — it would need its own adverse-selection
correction, which CARA's `(1-e^{-γ·})` weighting already provides.

**Closing synthesis.** Stepping back from the mechanics: Part A found `b≈0` on all four
calibration days — the linear-decay floor is statistically indistinguishable from a constant —
so the cutoff `a/b`, and anything computed from it, is *empirically unidentified*, not a
calibrated number. The myopic objective's `δ*=a/(2b)=cutoff/2≈500` ticks is exactly such a
quantity: even taken at face value, it lands deep inside the region Contribution 32 already
showed is a monotonic adverse-selection sink (reversion vanishes by ~50 ticks and the left tail
explodes beyond it), so the "simpler" objective's recommendation would be a guaranteed loser
even if the parameter were real. The two-component model is mathematically well-posed (Parts
B–C — consistent with the general existence/characterization results for this class of HJB
market-making problem in Guéant (2017)) and empirically reproduces the observed ~1-tick
spread (Part D's table) — a genuine, if modest, contribution — but it opens no new edge: the part of the model that looks "interesting"
(the floor/cutoff) is exactly the part the data cannot pin down, and the one place a literal
reading of it points (deep, wide quotes) is a region this thesis already closed.

**Part E — backtest ablation: PDE vs closed-form GLFT at the Part A calibration.** Two 11-day
backtests (2025-05-13→2025-05-24, 2025-05-23 skipped — no quote file) at the identical Part A
calibration `(γ,κ,A_liq,a)=(30,239,4.87,0.0871)`, `min_spread_bps=0` (Part D's BTC-appropriate
setting), differing only in the quoting model: `experiments/63_shifted_glft_numerical/` =
`ShiftedGLFTNumerical` (the PDE), `experiments/64_glft_calibrated/` = `GLFTMarketMaker` closed
form (the σ-sensitive widening curve from Part D's table).

| | exp 63 (PDE) | exp 64 (GLFT closed form) |
|---|---|---|
| Total PnL | -$2,693.51 | -$2,646.47 |
| Mean daily PnL | -$244.86 | -$240.59 |
| Std daily PnL | $70.25 | $79.92 |
| Daily Sharpe (unann.) | -3.486 | -3.010 |
| Days profitable | 0/11 (0%) | 0/11 (0%) |
| Total fills | 2,787,780 | 1,345,243 |
| Avg fill rate | 141.3% | 52.9% |
| Avg spread quoted | 0.01 bps | 0.05 bps |

The PDE quotes roughly 5× tighter on average (consistent with Part D's 0.41–0.60 vs 0.42–150
tick range across the σ_$ distribution) and fills ~2.1× more often (>100% fill rate implies
rapid requote-and-refill cycling right at the touch). None of that converts into PnL: total PnL
is **$47 more negative** for the PDE (-1.8%), and both runs land at essentially the same
≈-$240/day, 0/11 days profitable. The lower daily-PnL std for the PDE (\$70 vs \$80) makes its
Sharpe *more* negative (-3.486 vs -3.010) — it is more *reliably* unprofitable, not less.

This is exactly the queue-priority/adverse-selection mechanism from C29/C30/C32: quoting closer
to the touch (PDE) buys more fills, but each one is more exposed to adverse selection and none
of them carry the inside-spread queue priority the corrected engine no longer grants — so more
fills at a tighter spread nets to the same (or a slightly worse) loss. **Results don't change,
conclusions don't change**: the PDE's realism gain (Part D) and the closed form's widening
defect both wash out at the PnL level, exactly as the Closing synthesis above anticipated.

**Part F — markout-path evidence: fills sit exactly where the market is about to move
against the new position.** Using the same exp 64 `_view.parquet` files as Part E (11
days, ~0.6s quote-log resolution), detect fills via Δinventory (±0.001 BTC = a bid or ask
fill) — 255,897 fills total (129,478 buy-side / bid hit, 126,419 sell-side / ask hit). For
each fill, track the forward mid-price path E[mid(t+k)−mid(t)] for k=1..60 steps (0.6s–36s)
and the trailing-60s order-flow imbalance (OFI) at the fill instant, against the
unconditional (all-steps) baseline (`scripts/adverse_selection_at_fills.py`):

| seconds after fill | after buy fill (now +0.001 BTC) | after sell fill (now −0.001 BTC) | unconditional baseline |
|---|---|---|---|
| 0.6  | −$1.29 | +$1.44 | +$0.01 |
| 1.2  | −$1.91 | +$2.19 | +$0.01 |
| 3.0  | −$2.88 | +$3.39 | +$0.04 |
| 6.0  | −$3.63 | +$4.27 | +$0.07 |
| 12.0 | −$4.01 | +$5.01 | +$0.15 |
| 24.0 | −$4.17 | +$5.44 | +$0.29 |
| 36.0 | −$4.08 | +$5.55 | +$0.44 |

In both directions the mid moves against the position the fill just created — 100–300× the
unconditional drift at the shortest horizon — and the effect persists (does not mean-revert)
out to 36s. On the 0.001 BTC clip just traded this is −$0.0013/−$0.0014 at 0.6s, growing to
−$0.0041/−$0.0055 by 36s (buy/sell). The strategy's average captured half-spread at this
calibration is ≈0.025bps of ≈$103k ≈ $0.00026 per clip, so the adverse-selection cost per
fill is **≈5× the spread revenue at 0.6s and ≈16–20× by 36s**.

This reproduces C12's `avg_markout_bps`/`pct_adverse_fills` metrics on exp 64 itself (−0.56
to −0.81bps, 63–80% adverse fills across the 11 days) — same sign, same order of magnitude —
but traces it out as a path rather than a single 1s snapshot, and converts it into a direct
ratio against the spread revenue per fill.

OFI at fill time: sell fills cluster on positive OFI (mean +0.046 vs −0.033 unconditional,
P(OFI>0)=54% vs 47.7%) — taker buying pressure is elevated exactly when our ask gets hit.
Buy fills show no analogous shift in the 60s-trailing OFI (−0.025 vs −0.033) — the 60s
window is too slow to resolve the sub-second dynamics the markout path captures directly.

**Synthesis.** This is the tick-level mechanism behind C30's queue-priority verdict and
C33's zero-profit equilibrium: expected PnL isn't "zero on average over the dataset" in some
abstract sense — every individual fill carries a visible, growing adverse drift that dwarfs
the spread it earns. The corrected engine (C29) removed the free queue priority that let the
broken fill model harvest these same fills without paying for them; Part F shows what each
of those fills actually costs once the queue model is honest.

**Note on flow-composition inference.** Barucci, Mathieu & Sánchez-Betancourt (2025,
arXiv:2501.03658) argue a market maker can stay profitable despite informed flow *if* it can
infer the prevailing mix of informed/uninformed/"fad" flow from observables. The OFI
asymmetry above (a detectable shift for sell fills, none for buy fills) is a small-scale
instance of exactly such an inferable signal — a follow-up check (conditioning the markout
path on OFI quintile at fill time, both sides) found the adverse markout shrinks somewhat in
the most favorable quintile but never changes sign. Part G's magnitude result (ζ(δ*₀) exceeds
δ*₀ by 1–3 orders of magnitude) sets the bar for what "inferring the mix" would need to buy:
not a shift in the markout distribution, but cancelling nearly all of it.

**Part G — the paper's own first-order correction, calibrated to exp 64: the correction term
dwarfs δ*₀ by 1–3 orders of magnitude.** Barzykin, Bergault, Guéant & Lemmel (2025,
arXiv:2508.20225) model adverse selection as a deterministic reference-price jump ζ(δ)≥0
triggered by the market maker's own fill at distance δ from mid, and derive a first-order
(small-ε) correction to GLFT's optimal half-spread. For ζ(δ)=α·e^(βδ), re-deriving from the
GLFT FOC `F(δ)=λ'(δ)[1−e^{−γ(δ+Δθ)}]+γλ(δ)e^{−γ(δ+Δθ)}=0` by perturbing the fill-exponent
`δ→δ−(q+1)ζ(δ)` and applying the implicit function theorem at ε=0 gives:

  `δ*₁(q) = δ*₀ + (q+1)·(1−β/(κ+γ))·ζ(δ*₀)`

with `δ*₀=(1/γ)ln(1+γ/κ)` — exactly GLFT's own AS term, recovered at q=0, ζ=0 (a passing sanity
check on the derivation).

`scripts/calibrate_zeta_glft_correction.py` re-detects the same 255,856 fills as Part F in
exp 64's 11-day `_view.parquet` set, now also recording `δ=(ask−bid)/2` (the quoted half-spread
— resting distance from mid — at fill time) alongside the forward markout `ζ_obs=E[markout|fill]`
at 0.6s and 12s. At exp 64's calibration (`γ=30, κ=239/$`), `δ*₀=$0.003942` (0.394 ticks),
matching Part D's σ→0 limit (0.412 ticks). Evaluating the q=0 correction
`(1−β/(κ+γ))·ζ(δ*₀)` four ways:

| ζ(δ*₀) estimate | horizon | correction `(1−β/(κ+γ))·ζ(δ*₀)` | ÷ δ*₀ |
|---|---|---|---|
| **Direct** — lowest-δ quantile bin, δ≈0.39t≈δ*₀, n=74,284, no extrapolation | 0.6s | $0.1259 | **32.0×** |
| **Direct** — same bin | 12s | $0.8584 | **217.8×** |
| Fitted `α·e^(βδ)` (β=1.238/$, R²=0.42), evaluated at δ*₀ | 0.6s | $0.5966 | 151.4× |
| Pooled mean over all fills (β=0 / "slow signal" bound) | 0.6s | $1.3612 | 345.4× |
| Pooled mean over all fills (β=0 / "slow signal" bound) | 12s | $4.5030 | 1,142.4× |

The "direct" row is the most defensible: these 74,284 fills (29% of the sample) were quoted at
δ almost exactly equal to δ*₀, so ζ(δ*₀) is read off directly rather than extrapolated from a
fitted exponential whose β is partly confounded with the volatility regime (in exp 64,
`kappa_from_stats=false` makes δ a deterministic function of σ_$ — Part D's table — so δ and σ
are collinear across the bins). Even this most conservative number is **32×** the baseline at
0.6s and **218×** at 12s. Since `δ*₁=δ*₀+correction` and the correction already exceeds δ*₀ by
1–3 orders of magnitude in every row, `δ*₁≈correction` and `δ*₁/δ*₀≈(÷δ*₀ above)+1` — the `+1`
is immaterial.

**Synthesis.** The paper's correction is a first-order Taylor expansion, valid when `ε`
(loosely, `ζ/δ*₀`) is small. Here it is not small by any measure — the correction term computed
from this market's own fills is **larger than the entire baseline GLFT AS half-spread by 1–3
orders of magnitude**, even using the most direct, least-extrapolated estimate. This is a
third, independent confirmation of C30/C33's zero-profit verdict, now from inside the cited
paper's own diagnostic: not merely "GLFT's spread doesn't cover the adverse-selection cost we
measure" (Part F), but "the correction GLFT's own extension proposes for that cost is itself
1–3 orders of magnitude larger than GLFT's existing AS term" — i.e. by this framework's own
small-ε criterion, this market is far outside the regime in which GLFT (corrected or not) is a
sensible local approximation. A market maker who actually priced in the measured ζ(δ*₀) would
have to quote at a half-spread 30–200× wider than δ*₀ — i.e. roughly 12–86 ticks, where the
calibrated fill intensity `λ(δ)=A_liq·e^{−κδ}` (κ=2.39/tick) is essentially zero
(`e^{−2.39×12.6}≈9e-14`): the liquidity-driven fill channel vanishes entirely, leaving only the
momentum floor. The paper's framework, taken at its own word on this data, points to the same
corner as C29/C30/C33: honest pricing of adverse selection collapses toward zero
(liquidity-driven) activity, not toward a wider-but-still-profitable quote.

**Status:** `ShiftedGLFTNumerical` is implemented, unit-tested (29 tests total, 14 on this
module), numerically validated against the realised BTC σ_$ distribution (Part D), registered
in `make_strategy()` as `"shifted_glft_numerical"`, and run as an 11-day backtest ablation
against the closed-form GLFT at the identical calibration (Part E). The PDE-vs-closed-form
spread gap (Part D, 0.41–0.60 vs 0.42–150 ticks) does not translate into a PnL gap: both are
uniformly unprofitable, 0/11 days, at essentially the same ≈-$240/day, with the PDE marginally
worse despite ~2.1× the fill volume. This is the experimental confirmation of the Closing
synthesis above — the two-component model is mathematically sound and empirically realistic
(Part D) but opens no new edge (Part E). `min_spread_bps≈0` (relying on the existing 1-tick
post-rounding floor in `compute_quotes`) is the BTC-appropriate setting and was used throughout
Parts D–E; `08_shifted_glft`'s `min_spread_bps=0.5` (≈259-tick half-spread floor at BTC's price
level) would have dominated the PDE's ~0.5-tick economic optimum entirely. Part F traces the
per-fill mechanism behind both runs' losses directly on exp 64: a markout path showing the mid
moves against every fill by ≈5–20× the spread it earns, persisting (not reverting) out to 36s.
Part G applies Barzykin/Bergault/Guéant/Lemmel (2025)'s first-order adverse-selection
correction to this same calibration: the correction term itself is 32–1,142× larger than
GLFT's baseline AS half-spread δ*₀, depending on estimator — a third, independent confirmation
of the zero-profit verdict from inside that paper's own small-ε framework.

Reproduce:
```
python scripts/calibrate_fill_intensity.py
python -m unittest tests.test_shifted_glft_numerical
python scripts/check_shifted_glft_numerical.py [DATE]
python scripts/debug_pde.py
python scripts/myopic_objective.py
python scripts/run_daily.py --config experiments/63_shifted_glft_numerical/config.json
python scripts/run_daily.py --config experiments/63_shifted_glft_numerical/config.json --aggregate
python scripts/run_daily.py --config experiments/64_glft_calibrated/config.json
python scripts/run_daily.py --config experiments/64_glft_calibrated/config.json --aggregate
python scripts/adverse_selection_at_fills.py
python scripts/calibrate_zeta_glft_correction.py
```

---

## 39. Perp Order Flow as a Cross-Venue Signal for Spot: Real, Mostly-Incremental, but Weak and Slow-Building

**Motivation:** C36 closed the cross-venue *lead-lag* door — spot↔perp returns are contemporaneous
(θ=0), so "trade spot on perp's lead" has no foundation. The remaining open question is whether
perp order-flow signals (OBI, OFI) carry information about SPOT's near-term forward returns that
is INCREMENTAL over spot's own order flow — a same-timestamp cross-venue read that could feed spot
quoting/skew without requiring any timing edge. LINK April 2026, 30 overlapping spot+perp days.
(See `experiments/65_spot_perp_signal/`.)

**1s-grid characterization** (`characterize_perp_signal.py`, 2.59M pooled rows).

(a) Own-venue IC — corr(signal, own-venue fwd log-return):

| horizon | spot_obi | spot_ofi | perp_obi | perp_ofi |
|---|---|---|---|---|
| 1s | 0.207 | 0.044 | 0.204 | 0.062 |
| 5s | 0.323 | 0.007 | 0.192 | 0.055 |
| 10s | 0.361 | -0.005 | 0.161 | 0.041 |
| 30s | 0.361 | -0.013 | 0.102 | 0.025 |
| 60s | 0.310 | -0.012 | 0.073 | 0.014 |

spot_obi's IC builds to a broad 10-30s peak (~0.36, consistent with C22's 0.20-0.36 range);
perp_obi's own-venue IC peaks immediately at 1s (~0.20) and decays monotonically — the perp,
being the tight/liquid/BTC-like venue (C36), digests its own OBI signal faster.

(b) Cross-venue IC — corr(PERP signal, SPOT fwd log-return), the core question:

| horizon | perp_obi | perp_ofi |
|---|---|---|
| 1s | 0.044 | 0.032 |
| 5s | 0.061 | 0.031 |
| 10s | 0.063 | 0.030 |
| 30s | 0.055 | 0.031 |
| 60s | 0.047 | 0.027 |

perp_obi vs spot_fwd peaks around 5-10s at ~0.06 — about a fifth to a third of spot_obi's own IC
at the same horizon (5s: 0.061 vs 0.323).

(c) Redundancy — corr(spot_signal, perp_signal): **obi = 0.036, ofi = 0.258**. perp_obi is nearly
orthogonal to spot_obi; perp_ofi and spot_ofi share a substantial common component (both reflect
aggregate signed trade flow, plausibly a shared market-wide factor).

(d) Incremental info — corr(resid[perp_signal ~ spot_signal], spot_fwd_ret):

| horizon | resid_obi | resid_ofi |
|---|---|---|
| 1s | 0.037 | 0.022 |
| 5s | 0.050 | 0.030 |
| 10s | 0.050 | 0.033 |
| 30s | 0.042 | 0.036 |
| 60s | 0.036 | 0.031 |

Because redundancy(obi) ≈ 0.036 is so low, resid_obi ≈ raw perp_obi_vs_spot_fwd — almost ALL of
perp_obi's cross-venue correlation with spot forward returns is incremental over spot_obi.
perp_ofi's incremental info is slightly below its raw IC, reflecting the higher obi/ofi redundancy.

**Sub-second decomposition** (`characterize_perp_signal_10ms.py`, 10ms grid, 259.2M obs via exact
single-pass accumulators — perp quotes remain ~1Hz step functions, but spot's reaction is now
resolved at ~10-50ms instead of averaged into the next full second):

| horizon | spot_obi_vs_spot_fwd | perp_obi_vs_spot_fwd (cross-venue) |
|---|---|---|
| 10ms | 0.032 | 0.007 |
| 50ms | 0.066 | 0.016 |
| 100ms | 0.088 | 0.023 |
| 250ms | 0.126 | 0.033 |
| 500ms | 0.163 | 0.044 |
| 1s | 0.207 | 0.054 |

Both ICs grow monotonically and smoothly from 10ms to 1s — there is NO sub-second spike or
"first-mover" jump in the cross-venue edge; it builds gradually over multiple seconds, exactly as
the 1s grid suggested. redundancy(obi) at the 10ms grid = 0.0387, essentially identical to the 1s
grid's 0.0359 — a stable property, not a sampling artifact.

**Verdict.** perp_obi carries a real, almost-fully-incremental, but small (IC ~0.04-0.06, peaking
5-10s) same-timestamp cross-venue signal for spot forward returns — about a fifth of spot's own
OBI signal at the same horizon, and slow to build (no exploitable sub-second component). This sets
up C40/C41's tests of whether this small incremental edge can be operationalized as a skew input
or a defensive-widening trigger.

Reproduce:
```
python experiments/65_spot_perp_signal/characterize_perp_signal.py
python experiments/65_spot_perp_signal/characterize_perp_signal_10ms.py
```

---

## 40. perp_obi as a Secondary Skew Term Dilutes an Already Near-Optimal Spot-OBI Skew

**Motivation:** C39 found perp_obi carries a real, mostly-incremental (redundancy ~0.04 with
spot_obi) cross-venue IC (~0.04-0.06) for spot forward returns. C22 found spot_obi itself has
IC~0.20-0.36, but exp45 (pre-engine-fix) found a SYMMETRIC OBI-based reservation-price shift HURTS
— it doubles fills but lowers per-fill quality, leaving the "fade vs lean" sign question open.
exp66 reproduces the spot_obi-only cell from scratch on the corrected engine and tests whether
adding perp_obi as a second skew term changes the picture, and resolves the fade-vs-lean question
for perp_obi. `queue_model="none"` (the fast, fill-count-driven "inside-spread artifact" regime —
see caveat below), LINK April 2026, 30 days, TouchMM control. (See `experiments/66_perp_obi_skew/`.)

**Mechanism:** symmetric reservation-price shift
`shift = (spot_alpha*spot_obi + perp_alpha*perp_obi) * tick_size`; bid/ask/reservation all shift by
`shift`, spread unchanged.

| variant | mean_pnl | std_pnl | days_pos | mean_fills |
|---|---|---|---|---|
| baseline | 69.94 | 23.10 | 100% | 12,571 |
| spot1 (α=1) | 71.48 | 24.57 | 100% | 7,525 |
| spot2 (α=2) | 63.60 | 21.30 | 100% | 4,739 |
| spot1_perp1 | 60.98 | 20.97 | 100% | 6,701 |
| spot1_perpneg1 | 54.89 | 17.61 | 100% | 8,467 |
| spot1_perp2 | 44.89 | 16.83 | 100% | 6,299 |
| spot1_perpneg2 | 34.35 | 11.54 | 100% | 8,304 |

A small spot-only skew (spot1, α=1) gives a modest +2.2% over baseline despite cutting fill count
by 40% — a small directional lean on spot_obi mildly improves per-fill quality, consistent with
C22's spot_obi IC. Doubling it (spot2, α=2) already overshoots: -9.1% vs baseline. Layering
perp_obi on top of spot1 (the best spot-only cell) monotonically DEGRADES PnL with `|perp_alpha|`,
**regardless of sign**: spot1_perp1 is -14.7% vs spot1, spot1_perpneg1 -23.2%, spot1_perp2 -37.2%,
spot1_perpneg2 -51.9%. The "fade" sign (perpneg, leaning against perp_obi) hurts MORE than the
"lean" sign (perp, leaning with it) at equal magnitude — exp45's open fade-vs-lean question is
answered here: neither direction helps, and fading is the worse of the two.

**Verdict.** perp_obi's incremental cross-venue IC (~0.04-0.06, C39) is too weak relative to the
execution noise a symmetric skew shift introduces (it moves BOTH quotes, changing fill rates and
inventory dynamics non-trivially) — it dilutes an already-near-its-optimum spot-only skew rather
than adding value. Combined with C39, this closes the "perp_obi as skew input" direction: a real,
incremental, but small signal does not survive being folded into this mechanism.

**Caveat (carries to C41):** all PnL here is under `queue_model="none"` — the C30 "inside-spread
artifact" regime where measured PnL is roughly monotonic in fill COUNT, not the honest engine (C30
corrected: -$7.93/day, 0/30 days). These numbers are a fast, relative comparison of skew variants
against each other and against the unskewed control, not an absolute profitability claim.

Reproduce:
```
python experiments/66_perp_obi_skew/perp_obi_skew_mm.py
```

---

## 41. Perp-Derived Defensive Spread Widening: Same Negative Result, Different Mechanism — and the Open Question for the Honest Engine

**Motivation:** Both C40's directional skew and the underlying "ride the perp's lead" premise
failed. A DEFENSIVE mechanism — widen spot quotes when a perp-derived "something
informed/large/toxic is happening right now" signal fires, the same multiplicative-widening
pattern as `SpreadMultiplierFilter` (`mult = min(1+alpha*toxicity, max_mult)`, `max_mult=5`) — is
the natural next test: rather than betting on perp_obi's direction, treat an extreme perp signal
as a toxicity flag and step back from the spot book. Three signals tested independently:
`obi`=|perp L1 OBI|, `ret`=z-scored |5-sample (~5s) perp mid log-return| (a "jump" detector,
clipped ≥0), `vol`=z-scored 10-sample (~10s) rolling std of perp log-returns (a "vol spike"
detector, clipped ≥0). Same engine/regime as exp66 (`queue_model="none"`, LINK April 2026, 30
days, TouchMM control + widening only). (See `experiments/67_perp_toxicity_filter/`.)

| variant | mean_pnl | days_pos | mean_fills | Δ pnl vs baseline | Δ fills vs baseline |
|---|---|---|---|---|---|
| baseline | 69.94 | 100% | 12,571 | — | — |
| obi_a1 | 9.31 | 93.3% | 1,621 | -86.7% | -87.1% |
| obi_a2 | 6.99 | 86.7% | 960 | -90.0% | -92.4% |
| ret_a1 | 46.97 | 100% | 6,861 | -32.8% | -45.4% |
| ret_a2 | 44.95 | 100% | 6,517 | -35.7% | -48.2% |
| vol_a1 | 38.92 | 100% | 5,386 | -44.3% | -57.2% |
| vol_a2 | 36.90 | 100% | 5,073 | -47.2% | -59.6% |

(baseline reproduces C40's baseline exactly — 69.9355 — a consistency check: identical TouchMM
control under `queue_model="none"`.)

Every widening variant underperforms the unwidened baseline, monotonically with `alpha`.
`obi_a1/a2` are the most extreme by far (-87% to -92% fills, -87% to -90% PnL): `|perp_obi|` has a
persistently HIGH mean (~0.53 on a representative day), so at `alpha=1` the implied multiplier
`1+alpha*|perp_obi|` averages ~1.5× and is rarely near 1 — this is closer to "always quote ~50%
wider" than a rare-event toxicity flag. `ret`/`vol` (genuine jump/vol-spike detectors, mean near 0
with occasional large z-scores) are comparatively spike-like, cutting fills by 45-60% while losing
"only" 33-47% of PnL.

**Verdict.** Same shape as C40, different mechanism: in `queue_model="none"`, measured PnL is
roughly monotonic in fill count, so ANY mechanism that suppresses fills — whether by directional
skew (C40) or defensive widening (here) — looks like a pure loss, irrespective of whether the
suppressed fills were good or bad for the trader. **This is the open question the honest L2
engine is built to answer**: if the fills that `ret_a1`/`obi_a1` suppress are disproportionately
the adverse-selected ones that C30's corrected engine showed are responsible for the -$7.93/day
honest loss, a defensive filter could be a net win in the honest regime even while looking like a
loss here.

Reproduce:
```
python experiments/67_perp_toxicity_filter/perp_toxicity_filter_mm.py
```

---

## 42. L2-Honest Rerun at Realistic Latency: the Unconditional Baseline Reaches the Zero-Profit Equilibrium, and Spot-OBI Skew Breaks It

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Motivation:** C40/C41 left an explicit open question: both perp_obi skew (C40) and perp-toxicity
widening (C41) looked uniformly negative under `queue_model="none"`, a regime where measured PnL
is roughly monotonic in fill COUNT — any mechanism that reduces fills looks like a loss regardless
of fill QUALITY. This rerun moves the four most informative cells (baseline TouchMM, exp66's best
skew `spot1`, and exp67's most-aggressive `obi_a1` / best-"smart" `ret_a1` widening filters) onto
the corrected engine's honest regime: `queue_model="l2"`, `queue_fraction=0.5`, `L2BookTracker`
from `orderbooks_LINK_{date}.parquet` (exp62's pattern), `taker_fee=0.00045` post-hoc. Per explicit
request, latency was dropped to 10ms (from exp62's 100ms) and — since 10ms latency is wasted if
the strategy only recomputes every 500ms — `requote_interval` was correspondingly dropped to 50ms
(from exp66/67's 500ms and exp62's 100ms). LINK April 2026, 30 days. (See
`experiments/68_l2_perp_filter_rerun/`.)

| variant | mean_pnl (4.5bps) | std | days_pos | mean_fills | taker% |
|---|---|---|---|---|---|
| baseline | -0.24 | 6.76 | 46.7% (14/30) | 3,232 | 0.0% |
| spot1 | **+22.32** | 10.33 | **100.0% (30/30)** | 1,583 | 0.0% |
| obi_a1 | +0.46 | 6.98 | 56.7% | 285 | 0.0% |
| ret_a1 | -1.71 | 7.49 | 46.7% | 727 | 0.0% |

**(1) Speed restores latency tolerance — on real data, confirming C37.** The unconditional
baseline at 10ms/50ms (-$0.24/day, 14/30 days positive) is dramatically better than exp62's
identical strategy at 100ms/100ms (-$7.93/day, 0/30 days) — it has moved from "solidly negative"
to sitting almost exactly ON the C33 zero-profit equilibrium (mean≈$0, roughly half the days on
each side). This is the first REAL-DATA confirmation of C37's synthetic finding that requoting
faster (tracking the mid) substantially restores the latency-adverse-selection cost a
slow-requoting honest MM pays.

**(2) spot_obi skew breaks the equilibrium — a robust +$22.32/day, 30/30 days positive.** `spot1`
(spot_alpha=1, the same cell that was a marginal +2.2% over baseline in C40's artifact regime —
71.48 vs 69.94) produces the dominant effect here: every one of the 30 days is positive (range
+$6.68 to +$49.72), at roughly HALF the baseline's fill count (1,583 vs 3,232, -51%). `taker_pct
=0.0%` for all four variants confirms no explicit marketable orders are sent. At alpha=1 with
LINK's ~10-tick spread (half ≈ 5 ticks), the shift `spot_alpha × OBI × tick ≤ 0.001` rarely
exceeds 1 tick, placing quotes close to but potentially slightly inside the spread under strong OBI
readings. The mechanism is better characterised as **OBI-conditional spread placement** — a passive
market maker that leans into the signal direction rather than sitting symmetrically at the touch —
than as a pure at-touch result. The strategy remains market making: all fills come through passive
limit orders gated by the real L2 queue.

**(3) Defensive widening does NOT show the same flip — C41's open question is answered.**
`obi_a1` (+$0.46/day, 56.7% days positive) is within one std of baseline — essentially noise.
`ret_a1` (-$1.71/day, 46.7% days positive) is actually WORSE than baseline despite cutting fills
by 77.5%. Neither toxicity filter converts C41's artifact-regime loss into an honest-regime gain.

**Synthesis — why skew works and widening doesn't.** The contrast is mechanism, not magnitude:
`spot_obi` (IC~0.20-0.36, C22) is DIRECTIONALLY informative about near-term price drift, so
shifting both quotes by `spot_alpha*spot_obi*tick` changes WHICH fills occur and how
adverse-selected they are — it edits fill QUALITY. Defensive widening (`obi_a1`/`ret_a1`) is
directionally agnostic — it scales fill QUANTITY without touching quality, and at an equilibrium
sitting near zero, scaling quantity by a constant factor scales both the (small) wins and the
(small) losses by roughly the same factor, landing near zero either way. This refines rather than
overturns C30/C33: queue priority still caps the fill RATE available to an unconditional maker
(pinning the baseline near zero, C33's law), but a directionally-informed skew using the SAME
signal that barely moved the needle in the artifact regime (C40) extracts a large, robust edge
from the (fewer) fills that survive queue priority once adverse selection is honestly priced.

**Caveats — this needs a robustness pass before being load-bearing.** (a) Single
`queue_fraction=0.5` point — `queue_fraction` is itself a heuristic for queue position (a planned
L2-diff-depth validation against real order-flow data would directly test it); spot1's magnitude
should be checked across a `queue_fraction` sweep. (b) `spot_alpha=1` was C40's best
*artifact-regime* cell, not optimized for the honest regime — given the size and uniformity of the
effect here (30/30 days), a small alpha sweep under L2/10ms/50ms is a natural and cheap follow-up.
(c) Per-fill markout analysis (as in C32/C38) would clarify the mechanism directly — does the skew
reduce the adverse move after fill on both legs, or mostly on one side?

Reproduce:
```
python experiments/68_l2_perp_filter_rerun/l2_perp_filter_rerun.py
```

---

## 43. BTC-PERP Spread-Rule × Skew Grid at L2-Honest 10ms/50ms: the Overcrowded Equilibrium Confirms, and Spot-OBI Skew Makes It Worse

**Motivation:** C42 found that LINK's spot_obi skew (`spot1`) turns the C33 zero-profit-equilibrium
baseline into a robust +$22.32/day, 30/30 days positive. Does this generalize to BTC — the most
heavily-traded, smallest-relative-tick instrument in the dataset? BTC spot has no L2 orderbook data
at all, so this rerun runs C42's same spread-rule × skew grid (touch / A-S γ→0 / constant
half-spread, × baseline/spot1) on BTC-PERP itself — its own quotes/trades/L2 book — at the
identical L2-honest settings (`queue_model="l2"`, `queue_fraction=0.5`, `latency=0.01`,
`requote_interval=0.05`), recalibrated for BTC-PERP's $0.1 tick / ~$68k price (`AS_KAPPA_MIN=20`,
`AS_MIN_SPREAD_BPS=0.01`, `CONST_HALF_TICKS=0.5`). 5 days (2026-04-01..05, the only days with
BTC-PERP L2 snapshots). (See `experiments/71_btc_perp_spread_rule_grid/`.)

| rule | variant | mean_pnl (4.5bps) | std | days_pos | mean_fills | taker% |
|---|---|---|---|---|---|---|
| touch | baseline | -181.84 | 125.00 | 0/5 | 69,939 | 0.0% |
| touch | spot1 | -233.32 | 148.72 | 0/5 | 60,829 | 0.0% |
| as | baseline | -182.08 | 125.08 | 0/5 | 69,891 | 0.0% |
| as | spot1 | -233.53 | 149.55 | 0/5 | 60,984 | 0.0% |
| constant | baseline | -181.97 | 125.08 | 0/5 | 69,990 | 0.0% |
| constant | spot1 | -233.54 | 148.80 | 0/5 | 60,873 | 0.0% |

**(1) The three spread rules are indistinguishable — confirms BTC-PERP sits at a 1-tick spread
essentially always.** touch/as/constant agree to within ~$0.3/day for both baseline and spot1
(noise is std≈125). Unlike LINK, where touch≈10 ticks and constant=5 ticks gave the rule axis room
to matter (C40/C42's groundwork), BTC-PERP's market spread is pinned at 1 tick (TICK=$0.1) almost
continuously, so all three rules collapse to the same ~1-tick half-spread. The spread-RULE choice
is simply not a free variable on this instrument.

**(2) Uniformly, deeply negative — 0/5 days positive for every cell, an order of magnitude beyond
LINK's baseline.** -$182/day vs LINK's -$0.24/day (C42) — not "near the C33 zero-profit
equilibrium" but solidly on the losing side. With ~70,000 fills/day at 0.001 BTC each (≈$68
notional/fill), the maker is being adversely selected at a scale LINK's queue-axis economics never
reach.

**(3) spot_obi skew makes it WORSE, not better — the opposite sign from C42, and the opposite
mechanism.** `spot1` loses an additional ~$51/day vs baseline (-233 vs -182, all three rules),
consistent in direction across all 5 days (range -$13 to -$104 worse per day). Fill count drops by
only ~13% (69,939→60,829) — far less than LINK's -51% (C42) — so the shift filters out
comparatively few fills, and the ones that remain are, if anything, MORE adversely selected.
`taker_pct=0.0%` throughout — a genuine L2-queue-gated maker result, not a reopening of C30's
artifact mechanism via a different door.

**Synthesis — the spread-axis/queue-axis contrast completes.** BTC-PERP's relative tick size is
~0.15bps (TICK=$0.1 on a ~$68,000 mid) vs LINK's ~11bps (TICK=$0.001 on a ~$9 mid) — roughly 70×
smaller. In the Wyart-Bouchaud framing underlying C33/C34, the zero-profit rent on a
small-relative-tick instrument is extracted almost entirely on the SPREAD axis: sub-millisecond
participants compress the spread to the point where a 10ms maker is structurally too slow to
capture queue priority at any meaningful rate, and a directional skew (`spot1`) can only ever
re-pick among an already-adversely-selected fill set — making things WORSE by tilting toward the
side about to move against the resting order, rather than better. LINK's much larger relative tick
leaves room on the QUEUE axis: queue priority caps the unconditional baseline near zero (C33), but
a directionally-informed skew can still select higher-quality fills FROM WITHIN that queue-gated
set (C42). BTC-PERP is the "fully arbitraged, nothing left" case that the tick-size/HFT-crowding-out
literature (Yao & Ye; the US Tick Size Pilot) predicts for the most liquid, smallest-relative-tick
instruments; LINK is the "less crowded, queue-axis rent still available" case. This rerun is
**confirmatory** of the existing BTC narrative (overcrowded, at-or-below zero-profit) at the new
10ms/50ms L2-honest settings — it does not change prior BTC conclusions, only restates them under
the latency/requote calibration now used for C39-42.

**Caveat.** Single instrument/window (BTC-PERP, 5 days) and a single `queue_fraction=0.5` point —
same caveat class as C42(a). Given the magnitude (-$182/day, far beyond the std≈125 noise band) and
uniform sign across all 5 days and all 3 spread rules, a `queue_fraction` sweep is very unlikely to
flip the sign — unlike C42, where the effect sat close to the equilibrium and robustness mattered
more.

Reproduce:
```
python experiments/71_btc_perp_spread_rule_grid/btc_perp_spread_rule_grid.py
```

---

## 44. C42 Robustness Pass: Queue-Fraction Sweep, Spread-Rule Grid, and Spot-Alpha Optimization — alpha=1 Was Leaving More Than Half the Edge on the Table

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Motivation:** C42's caveats (a)-(c) flagged `spot1` (+$22.32/day, 30/30 days+) as not yet
load-bearing: a single `queue_fraction=0.5` point, an `spot_alpha=1` inherited from C40's
*artifact-regime* triage and never re-optimized for the honest regime, and no per-fill markout.
This entry resolves (a) and (b) via four follow-up runs, all LINK April 2026, 30 days, at C42's
L2-honest settings (`queue_model="l2"`, `latency=0.01`, `requote_interval=0.05`) unless noted.

**(A) queue_fraction sweep, 0.3-0.7 (exp69) — spot1's edge is flat.**

| variant | qf | mean_pnl (4.5bps) | std | days_pos | mean_fills |
|---|---|---|---|---|---|
| baseline | 0.3 | -0.45 | 6.76 | 46.7% | 3,480 |
| baseline | 0.4 | -0.05 | 6.38 | 50.0% | 3,354 |
| baseline | 0.5 | -0.24 | 6.76 | 46.7% | 3,232 |
| baseline | 0.6 | +0.06 | 6.79 | 46.7% | 3,184 |
| baseline | 0.7 | -0.08 | 6.50 | 43.3% | 3,161 |
| spot1 | 0.3 | 22.30 | 10.41 | 100% | 1,670 |
| spot1 | 0.4 | 22.28 | 10.21 | 100% | 1,614 |
| spot1 | 0.5 | 22.32 | 10.33 | 100% | 1,583 |
| spot1 | 0.6 | 22.14 | 10.27 | 100% | 1,558 |
| spot1 | 0.7 | 21.93 | 10.41 | 100% | 1,538 |

Across the entire 0.3-0.7 range, `spot1` varies by less than 2% (21.93-22.32) and is **100% days
positive at every point**; `baseline` is noise-level and non-monotonic (-0.45 to +0.06). Both
results are consistent with a flat dependence on `queue_fraction` over this band.

**(B) queue_fraction sweep, 0.0/0.1/0.2 (exp72) — a cliff at qf=0, not a gradient.**

| variant | qf | mean_pnl (4.5bps) | std | days_pos | mean_fills |
|---|---|---|---|---|---|
| baseline | 0.0 | **+71.45** | 23.18 | 100% | 13,786 |
| baseline | 0.1 | -1.67 | 7.03 | 50.0% | 4,137 |
| baseline | 0.2 | -0.60 | 7.15 | 46.7% | 3,723 |
| spot1 | 0.0 | **+81.62** | 27.07 | 100% | 7,216 |
| spot1 | 0.1 | +22.50 | 9.67 | 100% | 1,905 |
| spot1 | 0.2 | +22.67 | 10.20 | 100% | 1,754 |

`qf=0.1` and `qf=0.2` sit on the same plateau as (A) — `baseline` near zero, `spot1`≈22.5-22.7,
fill counts in the same range. `qf=0.0` (`queue_ahead=0` always) is a **discontinuous jump**:
fills roughly quadruple and `baseline` alone goes to +$71/day. `queue_fraction=0` is precisely the
L2-honest engine degenerating into the pre-correction "no queue" artifact regime (C29/30) — this
pins down *why* the old artifact numbers were so large, and confirms that (A)+(B) together describe
a genuine plateau, `qf∈[0.1, 0.7]`, with C42's `qf=0.5` safely in the middle, bounded by a sharp,
identifiable edge rather than an unknown gradient.

**(C) spread-rule grid at qf=0.5 (exp70) — touch≈as≈constant on LINK too.**

| rule | variant | mean_pnl (4.5bps) | std | days_pos | mean_fills |
|---|---|---|---|---|---|
| touch | baseline | -0.236 | 6.763 | 46.7% | 3,232 |
| touch | spot1 | 22.321 | 10.335 | 100% | 1,583 |
| as | baseline | -0.218 | 6.780 | 46.7% | 3,239 |
| as | spot1 | 22.269 | 10.318 | 100% | 1,583 |
| constant | baseline | -0.218 | 6.780 | 46.7% | 3,239 |
| constant | spot1 | 22.268 | 10.318 | 100% | 1,583 |

All three rules agree to within ~$0.05/day for both `baseline` and `spot1` (`touch` is exactly
C42's headline cell). `as` and `constant` are *bit-identical* — at this calibration
(`AS_GAMMA=1e-8`, `AS_KAPPA_MIN=200`), A-S's `gamma->0` adverse-selection term collapses to
`2/kappa = 10 ticks` total spread, i.e. a 5-tick half-spread, numerically equal to
`CONST_HALF_TICKS=5.0`. `touch`'s market half-spread averages close enough to 5 ticks that it lands
in the same place. The spread-rule axis is not a free variable for C42 either, for a different
reason than C43's BTC-PERP result (there the market spread is pinned at 1 tick; here all three
formulas independently land near the same value).

**(D) spot_alpha sweep, 0-5 at qf=0.5 (exp74) — alpha=1 was leaving more than half the edge on the
table.**

| alpha | mean_pnl (4.5bps) | std | days_pos | mean_fills | taker% | inside% |
|---|---|---|---|---|---|---|
| 0.0 | -0.24 | 6.76 | 46.7% | 3,232 | 0.0% | 0.00% |
| 1.0 | 22.32 | 10.33 | 100% | 1,583 | 0.0% | 0.00% |
| 1.5 | 40.46 | 13.25 | 100% | 1,661 | 0.0% | 0.00% |
| 2.0 | 48.52 | 14.73 | 100% | 1,844 | 0.0% | 0.00% |
| 2.5 | 53.16 | 16.37 | 100% | 1,995 | 0.0% | 0.00% |
| 3.0 | 55.47 | 17.66 | 100% | 2,105 | 0.0% | 0.00% |
| **4.0** | **56.00** | 18.21 | 100% | 2,245 | 0.0% | 0.00% |
| 5.0 | 55.36 | 18.70 | 100% | 2,342 | 0.0% | 0.00% |

`alpha=0` and `alpha=1` reproduce C42 exactly (consistency check). PnL climbs monotonically from
alpha=1 to a broad plateau at alpha=3-5 (55.47 / **56.00** / 55.36 — flat well within
std≈18), peaking near **alpha=4 at +$56.00/day, 100% days positive** — roughly **2.5x C42's
original +$22.32**. Unlike the 0->1 transition (which roughly halved fill count, 3,232->1,583),
1->4 *increases* fills (1,583->2,245) while also increasing PnL per fill (~$0.0141 -> ~$0.0249) —
both the quantity and the quality of the fill set improve together as the skew is sharpened.

`taker_pct=0.0%` at every alpha confirms no explicit marketable orders. `inside_frac=0.00%`
throughout requires a careful reading: the diagnostic flags quotes with `|shift| >= half_spread`
(i.e. shift crossing the **mid**), but with LINK's ~10-tick market spread `half ≈ 5 ticks =
$0.005`. The maximum shift at alpha=4 is `4 × 1.0 × TICK = $0.004 < $0.005`, so the diagnostic
is silent even when the bid sits up to 4 ticks **inside the spread** (between best_bid and mid).
The correct characterisation at high alpha is therefore not "at-touch" but
**OBI-conditional inside-spread placement**: when OBI > 0, the bid is shifted 1–4 ticks above
best_bid (inside the spread) and the ask is shifted the same distance above best_ask (outside);
when OBI < 0, the pattern reverses. Both legs remain passive limit orders; no explicit taker
orders are ever sent. This is still market making — quotes lean into the signal direction rather
than sitting symmetrically at the touch.

The critical distinction from C40's inside-spread artifact (and from `qf=0` in part B above) is
that in the real L2 orderbook data used here, inside-spread price levels carry **actual queue
depth** from other participants already resting there. The fill model therefore still imposes a
non-trivial `queue_ahead` even for inside-spread orders, and fills remain genuinely gated by
cumulative trade volume — not handed out for free as under `queue_model="none"` or `qf=0`. The
mechanism is OBI-conditional spread management rather than unconditional inside-spread priority
capture.

**(E) per-fill markout analysis at qf=0.5, alpha in {0, 1, 4} (exp75) — alpha=4's extra PnL is
measurably less adverse selection, not an artifact.**

Signed markout = `sign * (mid(t+h) - fill.price)`, `sign=+1` for bid fills (we bought), `-1` for
ask fills (we sold); positive = price moved in our favor after the fill. `%adverse` = share of
fills with negative markout. Horizons span the ~5-10s momentum-decay window from CLAUDE.md;
"all" pools both sides (n given for "all").

| horizon | alpha=0 mean (ticks) | alpha=0 %adv | alpha=1 mean (ticks) | alpha=1 %adv | alpha=4 mean (ticks) | alpha=4 %adv |
|---|---|---|---|---|---|---|
| 0.5s | -1.26 | 62.6% | +1.54 | 32.8% | +2.88 | 9.8% |
| 1.0s | -1.17 | 61.5% | +1.65 | 32.8% | +3.01 | 10.0% |
| 2.0s | -0.96 | 59.3% | +1.87 | 32.1% | +3.24 | 10.0% |
| 5.0s | -0.59 | 55.6% | +2.25 | 31.1% | +3.65 | 10.3% |
| 10.0s | -0.41 | 53.7% | +2.48 | 31.4% | +4.06 | 11.1% |

(n_all = 96,953 / 47,485 / 67,338 fills for alpha=0/1/4 respectively, pooled across 30 days;
bid/ask markouts are symmetric to within ~0.1-0.2 ticks at every alpha/horizon, as expected for a
symmetric OBI-driven skew.)

The three regimes are cleanly separated at *every* horizon, with no sign changes or crossovers:

- `alpha=0` is adverse-selected outright — negative mean markout at all five horizons (-1.26 to
  -0.41 ticks) and 54-63% of fills land on the wrong side of subsequent price movement. This is
  the per-fill signature behind the near-zero/slightly-negative baseline PnL: the signal-blind
  quote gets run over by informed flow more often than not.
- `alpha=1` flips the sign at every horizon (+1.54 to +2.48 ticks) and roughly halves the
  adverse-fill rate to 31-34%. This is the per-fill mechanism behind C42's +$22.32/day.
- `alpha=4` does not merely continue this trend — it roughly **doubles alpha=1's markout
  magnitude at every horizon** (+2.88 to +4.06 ticks) and **cuts the adverse-fill rate to ~10%**,
  a further 3x reduction from alpha=1's ~32%. Sharpening the skew doesn't just shift more volume
  into already-good fills; it makes the *marginal* fills measurably better too.

This reconciles with (D)'s PnL numbers: the ~1.6-1.9x markout improvement (alpha=1->4) combined
with (D)'s ~1.42x fill-count increase (1,583->2,245) multiplies out to roughly the observed
2.5x PnL ratio (22.32->56.00). Both legs of (D)'s "quantity and quality improve together" finding
are now independently confirmed at the per-fill level: alpha=4's edge over alpha=1 is a genuine,
measurable reduction in adverse selection, not an artifact of sample size or inventory mix. The
bid/ask markout symmetry (within ~0.1-0.2 ticks at every alpha/horizon) is consistent with
OBI-conditional inside-spread placement: both legs shift toward the signal direction, so the
signal predicts fill quality on both sides equally.

**Synthesis.** (A)+(B) show `queue_fraction` robustness is excellent: a wide, flat honest plateau
(`qf∈[0.1,0.7]`) bounded by a sharp, mechanistically-understood cliff at `qf=0` (the old artifact
regime) — C42's `qf=0.5` sits centered in that plateau, not near an edge. (C) shows the
spread-RULE axis is inert on LINK — A-S/GLFT's spread-width formula contributes little once the
engine is L2-honest; what the formula mostly does is set the base half-spread (~5 ticks) within
which the skew then operates. (D) is the one axis that mattered all along but was never tuned:
`spot_alpha=1` was C40's artifact-regime optimum, carried into C42 unchanged. In the honest regime
the true optimum is `alpha≈4`, **+$56.00/day, 100% days+**. The mechanism at this alpha is
**OBI-conditional inside-spread placement** (see (D) above): the strategy leans the bid inside
the spread when OBI is positive and pulls the ask outside, and reverses when OBI is negative. This
is market making — both legs are passive limit orders, taker_pct=0% — but the quotes are
conditionally placed 1-4 ticks inside the market spread rather than sitting symmetrically at the
touch. (E) confirms the per-fill mechanism: alpha=0/1/4 form a cleanly ordered sequence of
decreasing adverse selection (54-63% → 31-34% → ~10%), so the PnL ordering is a direct
consequence of fill quality. C42's number stands as the first demonstration that the mechanism
exists; this entry shows its magnitude at the tuned optimum is roughly 2.5x larger.

**Caveats.** (a)-(c) of C42's robustness pass are now resolved: `queue_fraction` is flat over
`[0.1,0.7]` with a sharp, understood cliff at 0 (A/B), the spread-rule axis is inert (C), and
`alpha≈4` is the honest-regime optimum with a confirmed per-fill adverse-selection mechanism (D/E).
(d) Out-of-sample validation (same caveat as C42) remains open — both +$22.32 and +$56.00 (and the
(E) markout numbers) come from the same 30-day LINK April 2026 window used throughout C39-44. The
alpha=3-5 plateau is flat enough (range $0.64, well inside std≈18) that a finer grid around the
optimum is likely not worth the compute; alpha≈4 is reported as the practical optimum rather than a
precisely-located one.

Reproduce:
```
python experiments/69_queue_fraction_sweep/queue_fraction_sweep.py
python experiments/70_spread_rule_grid/spread_rule_grid.py
python experiments/72_queue_fraction_sweep_low/queue_fraction_sweep_low.py
python experiments/74_spot_alpha_sweep_confirm/spot_alpha_sweep_confirm.py
python experiments/75_markout_analysis/markout_analysis.py
```

---

## 45. OOS Validation of Spot-OBI Skew on LINK June–July 2025: Signal Generalises; Proxy Limitation Identified at High Alpha

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Motivation:** C44's caveat (d): every in-sample result (C42: +$22.32/day, C44: +$56.00/day)
comes from the same 30-day LINK April 2026 window. This entry tests on a fully held-out window:
LINK June 11 – July 10 2025 (30 days, 9 months before the in-sample period).

No L2 orderbook parquets exist for June–July 2025 (CoinAPI L2 capture began April 2026). A
**quote-based proxy** L2 tracker is constructed from the standard quotes file: each snapshot has
`bid_levels = ((best_bid, best_bid_size),)`, giving `queue_ahead(at_touch_bid) = best_bid_size ×
queue_fraction` — mathematically exact for at-touch orders. Settings otherwise mirror C44 exactly
(`queue_model="l2"`, `queue_fraction=0.5`, `latency=10ms`, `requote_interval=50ms`,
`TICK=0.001`, `ORDER_SIZE=5.0 LINK`, `MAX_INV=38 LINK`, `TAKER_FEE=4.5bps`).
Alphas tested: {0, 1, 4}. (See `experiments/76_link_oos_validation/`.)

| alpha | mean PnL/day | std | days+ | mean_fills/day | taker% | inside% |
|---|---|---|---|---|---|---|
| 0 (baseline) | **−$17.28** | 16.25 | 10.0% (3/30) | 1,030 | 0.0% | 0.00% |
| 1 | **+$27.04** | 18.14 | 93.3% (28/30) | 1,714 | 0.0% | 0.00% |
| 4 | **+$100.85** | 33.80 | 100% (30/30) | 4,517 | 0.0% | 0.00% |

**(1) Alpha=0 baseline: OOS is materially worse (−$17.28/day vs −$0.24/day in-sample).** The
Jun–Jul 2025 period was more volatile and directional (daily price ranges of 10–15% common,
overall declining from ~$15 in mid-June to a trough near $11 before recovering). A symmetric
at-touch maker in a fast-trending market accumulates adverse inventory; the baseline's loss
rate reflects this regime, not a calibration or proxy artefact.

**(2) Alpha=1 OOS: +$27.04/day, 93.3% days positive — the signal generalises.** The effect size
is larger OOS than in-sample (+$27 vs +$22), and the proxy tracker is approximately valid at
alpha=1: with LINK's ~10-tick spread and shift ≤ 1 tick for most OBI readings, quotes stay close
to the touch and the single-level proxy introduces only minor error. This is the cleanest OOS
confirmation: a different market regime, different month, same direction and roughly same
magnitude.

**(3) Alpha=4 OOS: +$100.85/day — plausible upper bound, but proxy limitation applies.** The
fill count at alpha=4 is 4,517/day OOS vs 2,245/day in-sample. This large discrepancy reveals
the proxy's scope condition: at alpha=4 with meaningful OBI, the bid is placed 1–4 ticks inside
the spread (C44-D), meaning `bid > best_bid`. The proxy's single-level representation then gives
`queue_ahead = 0` for this order (no bid_levels at a price above best_bid), producing instant
fills on any sell trade. In the real L2 data (in-sample), inside-spread price levels carry actual
queue depth from other resting orders, so fills at those prices are still gated. The OOS fill
count explosion (4,517 vs 1,030 at alpha=0) is therefore a proxy artefact for alpha=4, not a
property of the real market. The alpha=4 OOS PnL of +$100.85 should be read as an upper bound;
the true OOS figure, with real L2 inside-spread depth, is unknown. Real L2 data for Jun–Jul 2025
does not exist in this dataset (CoinAPI L2 capture started April 2026).

**What this validates and what it doesn't.** The OBI signal's predictive content — its ability to
identify which side of the spread will be adversely selected — is confirmed OOS by alpha=1's
result (+$27.04/day, 28/30 days positive on fully held-out data). The alpha=4 mechanism (deeper
inside-spread placement) is confirmed in-sample with real L2 data (+$56.00/day, real inside-spread
queue gating) and is directionally supported OOS, but the exact OOS magnitude is not
independently verifiable without L2 orderbook data for the OOS period.

**Synthesis.** The OBI-conditional spread-placement mechanism (C42, C44) generalises out of
sample: a held-out period 9 months earlier, in a materially different volatility/trend regime,
produces a similar directional result at alpha=1 and a plausible amplification at alpha=4. The
caveat (d) from C44 is closed for alpha=1; for alpha=4, L2 OOS validation remains open.

Reproduce:
```
python experiments/76_link_oos_validation/oos_validation.py
```

---

## C46 — Fill realism: inside-spread vs at-touch vs outside-spread (exp 77)

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Exp 77.** `experiments/77_fill_realism/fill_realism.py`  
LINK Apr-2026, 5 days (Apr 1–5), alpha ∈ {0, 4}, L2-honest (qf=0.5, 10ms/50ms).

**Motivation.** C44 confirmed alpha=4 is profitable (+$56/day, 100% days) and showed per-fill
markouts improve monotonically with alpha. C45 raised the concern that the alpha=4 mechanism
requires real L2 inside-spread queue depth to gate fills correctly. This contribution directly
categorises every maker fill by its price position relative to the natural NBBO at fill time
and reports markout quality per category — answering concretely where the edge lives.

**Categorisation** (per fill, against nearest L2 snapshot):
- **inside_spread**: `fill.price > natural_best_bid + ε` (bid) — our order is new NBBO
- **at_touch**: `fill.price ≈ natural_best_bid` — we're at queue position `≥1`
- **outside_spread**: `fill.price < natural_best_bid − ε` — behind touch, fills on dips

| alpha | category | n | % | markout_1s (ticks) | adverse% |
|---|---|---|---|---|---|
| 0 | inside_spread | 2,446 | 19.8% | −0.90 | 60.1% |
| 0 | at_touch | 9,440 | 76.5% | −1.40 | 64.1% |
| 0 | outside_spread | 447 | 3.6% | −3.24 | 74.3% |
| **4** | **inside_spread** | **6,504** | **63.5%** | **+3.40** | **4.3%** |
| 4 | at_touch | 332 | 3.2% | +1.59 | 35.8% |
| 4 | outside_spread | 3,411 | 33.3% | +2.36 | 24.0% |

**Inside-spread fills at alpha=4: the edge is here.** OBI-conditional inside-spread placement
shifts 63.5% of fills to the new-NBBO category (vs only 19.8% at alpha=0). Those fills have
markout_1s = +3.40 ticks, with only 4.3% adverse selection — because a bid placed inside the
spread at OBI > 0 fills only when a sell taker arrives, and OBI > 0 predicted an upward mid,
so we bought before the rise. The quality gap vs alpha=0's inside-spread (+3.40 vs −0.90 ticks,
4.3% vs 60.1% adverse) confirms the OBI signal is doing the directional work: at alpha=0 inside-
spread fills happen randomly; at alpha=4 they happen only when OBI is positive.

**At-touch fills almost disappear at alpha=4** (3.2% of fills vs 76.5% at alpha=0). The OBI
shift displaces nearly all orders away from the touch. The few at-touch fills remaining (+1.59t,
35.8% adverse) occur when OBI is near zero, so no shift is applied.

**Outside-spread fills at alpha=4 are also favorable** (+2.36t, 24% adverse). These arise when
OBI < 0 shifts the bid below the natural best_bid; the market falls to fill us, then partially
reverts (mean reversion). This is not the core mechanism but is self-consistent: the very sell
flow that triggers the outside-spread fill is the mean-reverting order that is absorbed by our
resting liquidity below the touch.

**Markouts grow with horizon** for all alpha=4 categories: inside-spread +3.29t (0.5s) →
+3.40t (1s) → +3.98t (5s) → +4.26t (10s). The OBI-predicted directional move unfolds over at
least 10 seconds after the fill, consistent with the ~5–10s momentum decay observed in
microstructure studies of LINK-class assets. At alpha=0, all categories decay toward zero
over 10s — the classic adverse-selection-plus-mean-reversion profile.

**Confirms C45's proxy concern for alpha=4.** The inside-spread fill count at alpha=4 (6,504
over 5 days = ~1,300/day) would be grossly inflated under the quote-proxy L2, which gives
queue_ahead=0 for any bid above natural best_bid. C45's +$100.85/day OOS figure at alpha=4
must be read as a proxy-inflated upper bound; the in-sample result (+$56/day with real L2) is
the honest benchmark.

Reproduce:
```
python experiments/77_fill_realism/fill_realism.py
```

---

## C47 — LINK PERP baseline: 1-tick spread arbitraged, OBI skew acts as post_only gating (exp 80)

**Experiment:** LINK/USDT perpetual market making at L2-honest settings (10ms latency, 50ms
requote, 5 LINK order size, QF=0.5, 30 days Apr-2026). L2 model: quote-proxy (perp quote
bid_size/ask_size as L1 depth, since real PERP orderbook parquets are mislabeled as LINK spot).
Four configs: baseline (symmetric at-touch), perp_obi_a1/a4 (PERP own OBI skew), spot_obi_a1
(cross-venue LINK spot OBI on PERP quotes).

**Results:**

| Config          | Mean PnL/day | Days+ | Fills/day | Taker% |
|-----------------|-------------|-------|-----------|--------|
| baseline        | -$74.94     | 0%    | 11,289    | 0.0%   |
| perp_obi_a1     | -$46.52     | 0%    |  5,850    | 0.0%   |
| perp_obi_a4     | -$16.99     | 3%    |  2,141    | 0.0%   |
| spot_obi_a1     | -$63.28     | 0%    |  9,240    | 0.0%   |

All configs: 0% taker rate, 0/30 positive days (except perp_obi_a4: 1/30).

**Mechanism — 1-tick spread vs inside-spread placement:**

LINK PERP has a 1-tick spread (0.001 = 1.11 bps at $9) on every quote (100% of 85,937
quotes/day). With `half = max(spread/2, TICK) = TICK`, the baseline bid is:

```
bid = round((mid - TICK) / TICK) * TICK
```

Python's banker's rounding at the half-tick mid (e.g., mid=8.7775):
- `round(8776.5) = 8776` → bid = 8.776 (1 tick BELOW best_bid = 8.777)
- `round(8778.5) = 8778` → ask = 8.778 (AT best_ask = 8.778)

The baseline is effectively **ask-only**: bid is 1 tick below touch, ask is at touch.
Adverse selection from ask fills at 8.778 drives the -$74.94/day loss.

**Why taker% = 0 despite aggressive OBI shifts:** The engine uses `order_type="post_only"` (the
correct mode for a maker-rebate strategy). With LINK PERP's 1-tick spread, any bid shift > 0.25
ticks makes the bid marketable on arrival (bid ≥ best_ask). Post_only rejects these silently:

```
At OBI=0.5, alpha=4: shift = 4×0.5×0.001 = 0.002 → bid = 8.779 > best_ask = 8.778 → REJECTED
```

Diagnostic confirmed 58,756 post_only rejections per day at alpha=4 (30-35% of all orders, matching
P(OBI > 0.33) ≈ 30% empirically). These are not taker fills — they are orders that would cross the
spread on a 1-tick market, correctly rejected.

**The OBI skew improvement is OBI-gated bid suppression, not inside-spread selection:**

The improvement from alpha=4 (-$74.94 → -$16.99/day, 2,141 vs 11,289 fills) arises because:
1. When OBI > 0.33 (buy pressure): bid would cross ask → POST_ONLY REJECT → no bid fill
2. When OBI ≤ 0.33 (neutral/sell pressure): bid stays below touch → normal maker placement

This is mechanically equivalent to "suppress bid when OBI > threshold", i.e., OBI-gated
one-sided quoting. The 5.3× fill reduction at alpha=4 vs baseline explains most of the PnL
improvement. The mechanism is **avoidance** (fewer adverse bid fills), not **selection** (choosing
directionally-correct inside-spread fills as in LINK spot C42/C44).

**Contrast with LINK spot (C42/C44):** In LINK spot, the 10-tick natural spread allows
inside-spread bid placement (bid > best_bid but < best_ask) → resting maker fills on
directionally-correct trades → +$22/day improvement. In LINK PERP, the 1-tick spread leaves no
room: bid > best_bid ≡ bid ≥ best_ask → post_only reject. The LINK spot mechanism requires a
wider spread to work.

**Cross-venue signal fails to rescue PERP:** spot_obi_a1 (-$63.28/day) is worse than
perp_obi_a4. The cross-venue LINK spot OBI signal (proven in C39-C45 to be valuable for LINK
spot) does not help LINK PERP because the fundamental constraint is the spread, not the signal
quality.

**Hypothesis confirmed:** LINK PERP behaves like BTC-PERP (C43: -$182/day) in that the 1-tick
spread equilibrium is fully arbitraged. No market-making strategy tested produces positive
expected PnL. OBI skew improves PnL only through bid suppression (reducing adverse fill
exposure), not through a positive alpha. The Wyart-Bouchaud zero-profit law (C33) holds for
tight-spread perpetuals as well as spot.

Reproduce:
```
python experiments/80_link_perp_baseline/link_perp_baseline.py
```

---

## C48 — Asymmetric bid/ask OBI alpha: the symmetric diagonal is optimal and the two sides are superadditive (exp 78)

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Experiment:** LINK spot Apr-2026, 30 days, real L2 orderbooks (`queue_model="l2"`,
`queue_fraction=0.5`), latency=10ms, requote=50ms, tolerance=0.5 ticks — identical engine
settings to C44. Grid: `bid_alpha × ask_alpha ∈ {0,2,4,6,8}²` (25 cells), where
`bid_shift = bid_alpha × OBI × tick` and `ask_shift = ask_alpha × OBI × tick` independently.
C44's symmetric sweep is the diagonal. Taker fills: 0% in every cell (post-only regime).

| bid_alpha | ask_alpha | mean PnL/day | std | days+ | fills/day |
|---|---|---|---|---|---|
| **4** | **4** | **+$56.00** | 18.21 | 100% | 2,245 |
| 4 | 6 | +$54.94 | 18.32 | 100% | 2,335 |
| 6 | 4 | +$54.24 | 17.77 | 100% | 2,299 |
| 2 | 2 | +$48.52 | 14.73 | 100% | 1,844 |
| 8 | 8 | +$48.22 | 17.62 | 100% | 2,479 |
| 0 | 2 | +$15.00 | 9.89 | 97% | 1,813 |
| 2 | 0 | +$10.77 | 7.43 | 93% | 1,492 |
| 4 | 0 | +$8.78 | 7.35 | 93% | 1,335 |
| 0 | 0 | −$0.24 | 6.76 | 47% | 3,232 |

**(1) No asymmetric improvement exists.** The global optimum is the symmetric (4,4) cell at
+$56.00/day; the best off-diagonal cells ((4,6), (6,4)) sit within one std error below it. The
entire region with both alphas ≥ 2 is a plateau (+$46–56/day, 100% days+), so the optimum is
robust, but leaning the bid harder than the ask (or vice versa) never helps.

**(2) One alpha alone earns far less than half the joint edge.** Setting either alpha to zero
collapses PnL to +$6–15/day. The interaction is strongly superadditive: (2,0) + (0,2) sum to
+$25.77/day while the joint (2,2) earns +$48.52/day. Each side's alpha does two jobs for its own
side — it leans that quote inside the spread when the signal favors it *and* retreats it when the
signal opposes it. But the P&L is earned on round-trips: a favorable inside-spread buy (OBI > 0)
is monetised when the ask, leaning down after OBI flips negative, sells favorably. With one alpha
at zero, every round-trip has one signal-timed leg and one naive leg, and the naive leg gives most
of the edge back. The mechanism is a *pair* strategy — a reservation-price shift at constant
quoted width — not two independent side hedges.

**(3) Degradation beyond alpha=4 is symmetric and mild** ((8,8): +$48.22), matching C44-D's
finding that too-aggressive leaning trades signal quality for placement depth.

Reproduce:
```
python experiments/78_asymmetric_skew/asymmetric_skew.py
```

---

## C49 — One-sided quoting is a null: the continuous skew already implements adverse-side avoidance (exp 79)

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Experiment:** same engine and window as C48 (real L2, 30 days Apr-2026). Strategy: symmetric
alpha=4 skew plus a hard gate — when `OBI > θ` suppress the ask entirely (don't sell into buy
pressure); when `OBI < −θ` suppress the bid; otherwise quote both sides.
θ ∈ {0.1, 0.2, 0.3, 0.5, 0.7} plus θ=∞ (never suppress = C48's (4,4)). Control: the same gate
with alpha=0 (suppression without skew).

| config | mean PnL/day | days+ | fills/day (bid/ask) |
|---|---|---|---|
| alpha=4, θ=∞ (reference) | **+$56.00** | 100% | 2,245 (1,125/1,119) |
| alpha=4, θ=0.1 | +$55.68 | 100% | 2,067 (1,036/1,031) |
| alpha=4, θ=0.3 | +$55.43 | 100% | 2,089 (1,048/1,042) |
| alpha=4, θ=0.7 | +$55.41 | 100% | 2,174 (1,090/1,084) |
| alpha=0, θ=0.2 | −$0.34 | 53% | 346 (183/163) |
| alpha=0, θ=0.5 | −$1.18 | 47% | 1,697 (885/812) |
| alpha=0, θ=∞ (baseline) | −$0.24 | 47% | 3,232 (1,689/1,543) |

Every gated variant sits $0.3–0.7/day *below* the ungated reference — a monotone-in-suppression
null. The gate-only control (alpha=0) is indistinguishable from the zero-profit baseline even
though it cuts fills by up to 10×. Two conclusions:

**(1) C44's residual ~10% adverse fills are not identifiable by an OBI threshold.** The
continuous shift already prices the signal: by the time OBI exceeds any θ, the adverse-side
quote has *already* retreated by `4×OBI` ticks and rarely fills. Hard suppression removes the
few remaining small-but-favorable fills on that side along with the adverse ones, netting
slightly negative. Bid/ask fill counts stay balanced (~50/50) in every config — the skew never
turns the strategy one-sided in practice.

**(2) Contrast with C47 (LINK PERP):** on the 1-tick perp, OBI "skew" only worked *as* gating
(post-only rejection = forced one-sidedness, −$74.94 → −$16.99/day, still negative). On 10-tick
spot, explicit gating adds nothing because inside-spread *selection* (C46: 63.5% of fills at new
NBBO, +3.40 ticks markout) dominates mere avoidance. Avoidance is what you're left with when the
spread leaves no room to select.

Reproduce:
```
python experiments/79_one_sided_quoting/one_sided_quoting.py
```

---

## C50 — Decoupling recompute from requote: a strategy-level cancel gate at 10ms; the gate only matters where queue priority matters (exp 81)

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Experiment:** recompute every 10ms, but the *strategy* gates the cancel: it returns the
last-posted prices (backtest hysteresis sees zero movement, skips) unless the ideal bid/ask has
moved more than `gate_ticks` from the last posting, or the mid has drifted more than 5 ticks
(staleness trigger). `tolerance_ticks=0` so the engine is neutral. Grid: alpha ∈ {1, 4} ×
gate ∈ {0.5, 1.5, 3.0}, on two windows: in-sample Apr-2026 (30 days) and OOS Jun 11 – Jul 10
2025 (30 days). Both windows use the **quote-proxy L2 tracker** (single-level book from the
quotes file, per C45), which also enables an in-sample proxy-vs-real cross-check against C44.

| window | alpha | gate | mean PnL/day | days+ | fills/day | cancel% |
|---|---|---|---|---|---|---|
| IS Apr-2026 | 1 | 0.5 | +$19.38 | 100% | 970 | 2.4% |
| IS Apr-2026 | 1 | 1.5 | +$35.88 | 100% | 2,273 | 0.7% |
| IS Apr-2026 | 4 | 0.5 | +$56.34 | 100% | 2,269 | 6.2% |
| IS Apr-2026 | 4 | 1.5 | +$54.75 | 100% | 2,358 | 1.9% |
| IS Apr-2026 | 4 | 3.0 | +$49.65 | 100% | 2,475 | 1.1% |
| OOS Jun–Jul 2025 | 1 | 0.5 | +$23.47 | 90% | 1,803 | 5.2% |
| OOS Jun–Jul 2025 | 1 | 1.5 | **−$2.72** | 43% | 3,780 | 1.6% |
| OOS Jun–Jul 2025 | 1 | 3.0 | **−$11.37** | 27% | 3,815 | 1.5% |
| OOS Jun–Jul 2025 | 4 | 0.5 | +$99.01 | 100% | 4,666 | 13.4% |
| OOS Jun–Jul 2025 | 4 | 1.5 | +$98.97 | 100% | 4,981 | 4.8% |
| OOS Jun–Jul 2025 | 4 | 3.0 | +$97.62 | 100% | 5,487 | 2.9% |

**(1) At alpha=4 the gate barely matters** (IS: 56.3/54.8/49.7; OOS: 99.0/99.0/97.6 across a 6×
range of gate widths and cancel rates from 1.1% to 13.4%). Inside-spread placements have little
or no queue ahead of them, so cancelling costs almost nothing — the alpha=4 edge is *placement*,
not *priority*. This is the requote-policy analogue of C44's flat queue-fraction plateau.

**(2) At alpha=1 the gate is decisive and its optimum inverts across regimes.** In-sample, the
looser 1.5-tick gate nearly doubles PnL over 0.5 ticks (+$35.88 vs +$19.38) — fewer cancels keep
at-touch queue position. Out-of-sample, in the fast-trending Jun–Jul 2025 regime, the same
loosening is catastrophic: −$2.72/day (43% days+) at gate=1.5 and −$11.37 (27% days+) at 3.0,
with fills doubling to ~3,800/day. A weakly-shifted quote left standing in a trending market is
a stale-quote target: the fills you keep by not cancelling are precisely the adverse ones. The
naive hypothesis motivating this experiment — "every cancel destroys valuable queue priority" —
is *inverted* in the honest regime: at-touch queue position on LINK is an asset only in the
artifact regime (C30); in the honest regime it is a liability under trend.

**(3) Proxy-vs-real cross-check.** IS alpha=4/gate=1.5 under the quote-proxy gives +$54.75/day
on 2,358 fills — nearly identical to C44's +$56.00/day on 2,245 fills with real L2 orderbooks
(engines differ in requote machinery, so this is consistency, not proof). The proxy inflation
flagged in C45/C46 is evidently modest in April-2026 book conditions, consistent with C21's
hollow-touch finding (real inside-spread depth is usually near zero anyway). The 2025-window
alpha=4 figures remain upper bounds.

Selected config going forward: **alpha=4, gate=1.5** (top of the IS plateau at 2.5× lower churn
than gate=0.5).

Reproduce:
```
python experiments/81_smart_requote/smart_requote.py
```

---

## C51 — Fresh OOS on 182 untouched days (Oct 2025 – Mar 2026): the alpha=4 mechanism generalises at scale (exp 82)

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Experiment:** the exp-81 configuration (GatedSpotSkewMM, 10ms recompute, strategy-level gate,
mid-drift=5 ticks, quote-proxy L2, qf=0.5, zero maker fee, 4.5bps taker fee on 0% taker fills)
run on six completely untouched months: LINK Oct 2025 – Mar 2026, 182 days. No parameter was
chosen on any part of this window. Arms: alpha=4/gate=1.5 (the C50 selection) and
alpha=1/gate=0.5 (the C45-proven conservative reference).

| config | mean PnL/day | std | days+ | worst day | fills/day |
|---|---|---|---|---|---|
| alpha=4, gate=1.5 | **+$80.15** | 84.81 | **99.5% (181/182)** | −$1.44 | 5,725 |
| alpha=1, gate=0.5 | +$16.84 | 52.67 | 77.5% | −$69.77 | 2,583 |

Monthly means, alpha=4: Oct +$123.4 → Nov +$107.7 → Dec +$70.2 → Jan +$59.7 → Feb +$62.6 →
Mar +$56.5. All six months positive for both arms.

**(1) Persistence.** Combined with C44 (Apr 2026 IS), C45/C50 (Jun–Jul 2025) and this window,
every tested month from Jun 2025 through Apr 2026 is positive at alpha=4. This closes C44's
caveat (d) on the time axis: the result is not specific to LINK April 2026.

**(2) The amplitude decays roughly monotonically** from ~$123/day (Oct 2025) to ~$55–57/day
(Mar–Apr 2026). Whether this is regime (declining volatility/volumes) or genuine crowding-out
of the signal is not identified by this experiment.

**(3) Tail behaviour favors the aggressive config.** Alpha=4's worst day over 182 days is
−$1.44; alpha=1's is −$69.77 (and its std is *lower* only relative to its mean). Stronger
leaning means fewer stale at-touch fills (the C50 mechanism), so the aggressive config is less
tail-risky, not more — the opposite of the usual aggressiveness/risk intuition.

**(4) Caveats.** Quote-proxy L2 (no real orderbook data before Apr 2026), so the alpha=4 level
is an upper bound per C45/C46 — though the C50 cross-check suggests the inflation is modest —
and zero maker fee (see C53 for what a realistic maker fee does). The near-total absence of
losing days should be read within those two caveats.

Reproduce:
```
python experiments/82_fresh_oos/fresh_oos.py
```

---

## C52 — The spread-width gate: identical strategy, notional-matched, LINK +$99/day vs BTC −$133/day (exp 83)

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Experiment:** the same GatedSpotSkewMM run on LINK spot and BTC spot over the *same* 30 days
(Jun 11 – Jul 10 2025), with order sizes matched to ~$44–45 notional (5 LINK vs 0.0004 BTC),
inventory caps at ~7.5× order size on both, quote-proxy L2, identical latency/requote/gate
settings. The only economically meaningful difference is book geometry: LINK's mean spread is
**10.0 ticks**, BTC's is **1.16 ticks**.

| asset | spread (ticks) | config | mean PnL/day | days+ | fills/day | PnL/fill |
|---|---|---|---|---|---|---|
| LINK | 10.0 | a4/g1.5 | **+$98.97** | 100% | 4,981 | +$0.0204 |
| LINK | 10.0 | a1/g0.5 | +$23.47 | 90% | 1,803 | +$0.0142 |
| BTC | 1.16 | a4/g1.5 | **−$133.21** | **0%** | 20,175 | −$0.0066 |
| BTC | 1.16 | a1/g0.5 | −$131.57 | 0% | 26,805 | −$0.0047 |

**(1) The mechanism requires room between the touches.** On a 1.16-tick book there is no
inside-spread price to place at: the OBI shift either rounds back to the touch or crosses. The
strategy degrades to high-churn at-touch making — 20–27K fills/day — which is the known
zero-to-negative honest regime. Alpha choice becomes irrelevant (−$133 vs −$132).

**(2) The economics are three orders of magnitude apart.** BTC's spread capture per fill is
`1.16 ticks × $0.01 × 0.0004 BTC ≈ $5×10⁻⁶`, while the realised −$0.0066/fill is ~1,000×
larger: on a small-relative-tick asset the P&L is pure adverse-selection and inventory noise;
spread revenue is a rounding error. On LINK, capture per fill (~$0.02 ≈ 4.5 ticks × $0.001 ×
5 LINK) is the *dominant* term. Equal notional, same code, same days — the tick-normalised
spread alone flips the sign.

**(3) This completes a clean 2×2 over every book tested** with the honest engine and the OBI
mechanism: LINK spot (10 ticks) profitable; BTC spot (1.16 ticks, this entry), BTC-PERP
(~1 tick, C43: −$182/day), LINK-PERP (1 tick, C47: −$75/day) all negative. One binding state
variable — spread width in ticks, i.e. relative tick size — separates the profitable cell from
the three unprofitable ones, exactly as C33's two-axis framing predicts: on small-relative-tick
assets the spread axis is already arbitraged to zero-profit; LINK spot's wide spread is the one
place where an information signal still has room to select its fills.

Reproduce:
```
python experiments/83_spread_viability/spread_viability.py
```

**Addendum (2026-07-10) — what survives of C52, rebuilt on the true grid.** The LINK leg of
the contrast is retracted per C54 (its "10.0-tick spread" was one real tick; the +$98.97/day
was phantom inside-spread placement). The BTC leg is valid as measured. The rebuilt claim is
narrower and better supported: **every book in this dataset is a one-true-tick book, and on
every one of them, every implementable variant tested — signal-blind or OBI-skewed, spot or
perp — earns at most the zero-profit equilibrium** (BTC spot −$133/day under churn; BTC-PERP
−$182/day, C43; LINK-PERP −$75/day, C47; LINK spot at the true tick +$0.36/day ≈ 0, exp 85).
The spread-width gate therefore survives as the *hypothesis* that fill-quality selection
requires genuine room between the touches — now untested rather than confirmed, since no
tested book has such room. External evidence that the tick-normalised spread is the right
axis comes from the futures literature: Kurth, et al. (2026) find post-2008 short-horizon
trend-following survives only on **large volatility-normalised-tick** contracts, attributing
the split to the same dense-book/sparse-book dichotomy as C33's queue-axis/spread-axis law —
independent, cross-market corroboration that this variable partitions strategy viability.
The wide-book test is the thesis's outstanding empirical gap (see Future Work).

---

## C53 — Maker fees gate the edge, and a DQN cancel-controller degrades more gracefully than the rule when the regime shifts (exp 84)

> **⚠ POST-HOC CORRECTION (2026-07-10 — see C54).** This entry assumed LINK tick = 0.001. The exchange tick throughout this data period was in fact **0.01** (100% of quotes, trades and L2 prices sit on the 0.01 grid; the "10-tick spread" is one real tick, constant). Every inside-spread placement analysed here was at an exchange-invalid price, so the positive PnL does not describe an implementable strategy. Text retained unedited for the audit trail; C54 carries the reinterpretation.


**Motivation:** every result in C48–C52 assumes zero maker fee. Binance spot maker fees range
from 10bps (VIP0) to ~0bps (top tiers). The strategy's gross capture is ~3–5bps of notional per
fill (IS: $54.75/2,358 fills on ~$46 notional ≈ 5.1bps; Jun–Jul: ≈3.0bps), so the maker fee is
*the* first-order external parameter: 10bps is hopeless, ~2bps is marginal. This experiment
prices the strategy at **2bps maker fee** and asks whether a learned, fee-aware cancel policy
beats the fixed rule.

**Setup:** rule = GatedSpotSkewMM (alpha=4, gate=1.5). RL = DQN (7-dim state: OBI, OBI-vol,
inventory, time-since-cancel, mid-drift, log-vol, time-of-day; 6 actions: HOLD, cancel-repost
at α ∈ {+4,+2,0,−4}, post-at-touch; reward = spread-captured − maker fee per step), trained on
a simplified 100ms environment over the 30 IS days (Apr 2026, 4 epochs), then evaluated inside
the real 10ms backtest engine. Three windows: IS, OOS Jun–Jul 2025, and a fresh-OOS spot-check
(first 20 available days of Nov–Dec 2025 — a window C51 identifies as high-churn/high-gross).

| window | strategy | net/day | days+ | gross/day | fills/day |
|---|---|---|---|---|---|
| IS Apr 2026 | rule | +$33.24 | 100% | +$54.75 | 2,358 |
| IS Apr 2026 | DQN | +$32.33 | 100% | +$48.89 | 1,815 |
| OOS Jun–Jul 2025 | rule | +$32.41 | 100% | +$98.97 | 4,981 |
| OOS Jun–Jul 2025 | DQN | +$33.11 | 100% | +$80.73 | 3,568 |
| Fresh OOS Nov 2025 | rule | **−$1.58** | 60% | +$119.46 | 8,141 |
| Fresh OOS Nov 2025 | DQN | **+$11.89** | 75% | +$100.76 | 5,985 |

**(1) At 2bps the edge survives — except where it churns.** IS and Jun–Jul both net +$32–33/day
(100% days+). But the Nov 2025 window — the *highest-gross* window of the three (+$119/day) —
nets **negative** for the rule: fills scale faster than gross (8,141/day at ~$75 notional ⇒
~$121/day of maker fees), so the fee bill exactly consumes the gross. Gross P&L and net
viability decouple: the fee-tier gate that bounded the taker strategy (C31) binds the maker
strategy through *churn*, not through the spread.

**(2) The DQN matches the rule in-regime and beats it out-of-regime.** On IS and Jun–Jul the
two are statistically indistinguishable (±$1/day). On Nov 2025 the DQN nets +$11.89/day vs
−$1.58 (75% vs 60% days+) by trading 27% less (5,985 vs 8,141 fills): it surrenders $19/day of
gross to save ~$32/day of fees. The fixed rule's implicit regime assumption (Apr-2026-like
churn) breaks; the learned policy's state (OBI-vol, mid-drift, realised vol) lets it modulate
participation.

**(3) What the agent actually learned is fill selection, not queue preservation.** Its cancel
rate is ~100% — it never learned to HOLD; it re-decides the posting level (which α, or at-touch)
every 10ms. Consistent with C50: queue priority is not the asset here, so the only fee lever
that matters is *which fills you stand for*, and that is what the action space over α controls.

**(4) Context.** C23/C24 found RL beat A-S only inside the artifact engine. This is the first
honest-engine result where RL adds value — and it adds it precisely as a regime/fee adaptor on
top of a known signal, not as a signal discoverer. Caveats: one seed, one 20-day fresh window,
simplified training environment, quote-proxy L2, and the 2bps fee is a mid-tier assumption —
at VIP0's 10bps every row above is deeply negative.

Reproduce:
```
python experiments/84_rl_fee_gate/rl_fee_gate.py
```

---

## C54 — The LINK Tick-Size Mis-specification: the Inside-Spread Mechanism Was Placing at Exchange-Invalid Prices (live-capture validation + exp 85)

**Discovery.** On the first day of live Binance L2 capture (2026-07-10, built to validate the
quote-proxy L2 tracker), LINK spot traded at $7.90 with a **one-tick spread on a 0.001 price
grid** (bookTicker: p50 = p90 = 1 tick) — while every historical file in the thesis dataset
shows a "10-tick" spread. Grid analysis of the historical data resolved the discrepancy:

| dataset | window | % of prices on 0.01 grid | mean spread (milli-ticks) |
|---|---|---|---|
| LINK spot (CoinAPI) | Jun 2025 | **100.00%** | 10.00 |
| LINK spot (CoinAPI) | Nov 2025 | **100.00%** | 10.00 |
| LINK spot (CoinAPI) | Mar 2026 | **100.00%** | 10.01 |
| LINK spot (CoinAPI) | Apr 2026 (quotes, trades, L2 levels) | **100.00%** | 10.00–10.01 |
| LINK **PERP** (CoinAPI) | Apr 2026 | 9.9% (chance) | 1.00 |
| BTC spot (CoinAPI, control at 0.1 grid) | Jun 2025 | 16.2% (chance) | — |
| LINK spot (live capture) | Jul 2026 | 0.001 grid | 1.02 |

1.18M quotes and 50K trades per day, all exactly on the 0.01 grid, with consecutive L2
levels spaced exactly 0.01 apart and a spread pinned at exactly 10 milli-ticks all day:
**LINK/USDT's exchange tick size throughout the historical data was 0.01, not 0.001.**
Binance's current `exchangeInfo` reports `tickSize=0.001` (spot and perp) — the tick was
reduced between April and July 2026 as the price fell toward $8. The perp row is the
internal control: its data really is on a 0.001 grid (tick correctly specified in C47), so
the spot grid is a property of the market, not of CoinAPI's pipeline.

**What this invalidates.** Every LINK spot experiment assumed `TICK = 0.001`. The "10 ticks
of room" between best bid and ask never existed — between 9.08 and 9.09 there is no valid
price. Every inside-spread placement in the C42–C53 arc (+$22.32, +$56.00, +$80.15/day) was
at an exchange-invalid price no real order could occupy. Those results are engine-consistent
but not implementable; correction banners now mark C42, C44–C46, and C48–C53. The
mechanism's own diagnostics are retroactively explained: the "step-function fill curve"
(§20) and "hollow touch" (§21) are what a 0.01-grid book looks like when measured at 0.001
resolution (nine of ten fine-grid levels structurally empty); C46's `queue_ahead = 0` on
inside-spread placements reflects prices where no order *could* rest; C44's queue-fraction
cliff at zero marks the artifact boundary exactly.

**What survives.** All at-touch results — the alpha=0 baselines quote real book prices, so
C42's −$0.24/day zero-profit equilibrium at 10ms stands. The queue-priority verdict
(C29/C30), the zero-profit law (C33), all BTC results (its 0.01 tick was correct), BTC-PERP
(C43), and LINK-PERP (C47, tick verified correct). The honest-engine negative verdict is
untouched; what falls is only the celebrated exception to it.

**Exp 85 — the rerun at the true tick.** Same 30-day Apr-2026 window, real L2, identical
engine settings (qf=0.5, 10ms/50ms, post_only), `TICK = 0.01`, alpha ∈ {0, 1, 4}:

| alpha | mean PnL/day | std | days+ | fills/day | vs. TICK=0.001 result |
|---|---|---|---|---|---|
| 0 | −$0.24 | 6.76 | 47% | 3,232 | −$0.24 (identical — at-touch prices are real) |
| 1 | −$1.07 | 6.18 | 40% | 838 | +$22.32 |
| 4 | **+$0.36** | 6.83 | 63% | **56** | **+$56.00** |

At the true tick the +$56.00/day becomes +$0.36/day (t ≈ 0.3 over 30 days — indistinguishable
from zero), and the fill count collapses from 2,245 to 56 per day. The mechanism degenerates
exactly as C47 predicted for one-tick books: with no valid price inside the spread, any OBI
shift beyond a quarter-tick makes the quote marketable and post_only rejects it, so alpha
acts as a coarse OBI-gated quote-suppression rule — the strategy barely quotes (98% fewer
fills than baseline), avoids some adverse selection, and earns the zero-profit equilibrium.
The alpha=0 row is the regression test: byte-identical to the original baseline, confirming
that only the phantom inside-spread placements — never the at-touch results — were affected
by the mis-specification.

**Synthesis.** With LINK reclassified, every book tested in this thesis — LINK spot, BTC
spot, LINK-PERP, BTC-PERP — is a one-tick(-ish) book, and every honest, implementable
market-making result is zero or negative. The zero-profit law (C33) now holds without
exception, and C52's spread-width gate survives as theory but loses its positive evidence
leg: no genuinely wide-spread asset has been tested, because none was in the dataset. The
§7 dealer-window reading of the theory chapter inverts cleanly: no tested book ever offered
a price at which a quoter could stand alone.

**Methodological contribution.** The error was catchable only by comparing vendor historical
data against the venue's live feed and `exchangeInfo` — a constant "N-tick" spread with all
prices on a coarser sub-grid is the signature of tick-size mis-specification, and it
silently manufactures phantom room inside the spread for any backtest that quotes on the
finer grid. Validating tick size against the exchange filter should precede any
tick-denominated calibration.

Reproduce:
```
python experiments/85_true_tick_rerun/true_tick_rerun.py
```

---

## C55 — Live-Capture Day One: the Proxy Is Unbiased Where Placements Are Real, queue_fraction=0.5 Is Inside the Identifiable Band, and the Dealer Window Is Sub-Second (exps 86–87)

**Data.** First captured day (2026-07-10, ~17.5h across LINK/BTC spot + both perps),
processed through the reconstruction pipeline (snapshot + diff replay, update-id-chain
verified, clock offset recv-vs-exchange p50 ≈ 14–16ms). Three measurements that were
impossible with vendor snapshots:

**(1) Proxy-vs-real L2 — the same day, same strategy, two trackers (exp 87).** The
quote-proxy L2 tracker (single-level book, used for every 2025-window result) against the
full 20-level reconstructed book, identical engine (qf=0.5, 10ms/50ms, post_only):

| config | real L2 | proxy L2 | fills real/proxy |
|---|---|---|---|
| LINK alpha=0 | −$19.03 | −$19.03 (identical) | 4,343 / 4,343 |
| LINK alpha=4 | +$2.66 | +$2.79 | 249 / 242 |
| BTC alpha=0 | −$53.38 | −$53.38 (identical) | 22,169 / 22,169 |
| BTC alpha=4 | −$51.35 | −$51.35 | 16,456 / 16,437 |

At-touch (alpha=0) results are **byte-identical** — the proxy is exact for at-touch orders,
as C45 argued and this proves. At alpha=4 the divergence is pennies and a handful of fills:
on a one-tick book there are no inside-spread placements for the proxy to inflate (shifted
quotes post_only-reject identically under both trackers). Together with C54 this closes the
proxy question cleanly: **the proxy was never the source of error — the tick was.** The
C45/C46 "proxy inflation" concern was real only for placements that C54 shows were
impossible anyway. Incidentally, the captured day's honest baselines are themselves
negative (LINK −$19/day, BTC −$53/day at-touch): one Saturday, so only suggestive, but
consistent with the tick-reduction reading — Binance's 0.01→0.001 LINK tick change moved
LINK from the large-tick (queue-axis, ≈$0 equilibrium) regime into the small-tick
(spread-axis, below-equilibrium) regime of C33/C43.

**(2) queue_fraction is bounded, and 0.5 is inside the band (exp 86).** ~4,000 virtual
orders per asset placed at the best bid every 10s with the full displayed depth ahead,
replayed against reality under the two L2-identifiable bounds (all cancellations behind us
vs pro-rata):

| asset | effective qf, trades-only bound (p50) | pro-rata bound (p50) | episodes ending price-moved |
|---|---|---|---|
| LINK | 1.01 | 0.067 | 91% |
| BTC | 1.02 | 0.324 | 81% |

The engine's `queue_fraction = 0.5` sits inside the identifiable band on both assets, and
C44 already showed results are flat across [0.1, 0.7] — the assumption is now bracketed by
measurement, not just insensitive. The sharper finding is the outcome distribution: **only
8–19% of at-touch resting episodes end with the queue clearing at all** (within 120s); the
rest end with the price moving away — up (order left stale behind the touch, 47–51%) or
down (order becomes the new front, 34–40%). Queue position on these books is mostly a race
against repricing, not against the queue — the C50 finding ("cancels are cheap because the
queue is not the asset") measured directly.

**(3) The dealer window is sub-second and nearly non-existent (exp 86).** New price levels
created strictly inside the spread — the §7 "momentary dealer" of the theory chapter —
occurred only 49 times (LINK) and 37 times (BTC) in ~17.5 hours, because both books quote a
one-tick spread ≥99.99% of the time (measured mean 1.0003 / 1.051 ticks). When such a level
does appear, its median time alone is **0.2–0.6 seconds** before being joined, traded, or
overtaken. The theory chapter's dealer-window prediction gets its empirical scale: on
one-tick books the window is a few dozen sub-second events per day — no habitat at all.

**(4) BTC spot↔perp lead-lag: C36's blocked symmetry check, completed (exp 88).** The
Hayashi–Yoshida estimator of exp 61, run unchanged on the captured day's trade streams
(307,777 spot / 471,854 perp trades — the clean BTC-PERP trade data whose absence had
blocked this check since C36): the cross-correlation peaks at **θ = −0.1s (ρ = 0.145)** with
near-symmetric mass on both sides (Σρ spot-leads 0.61 vs perp-leads 0.54) and decays to
noise by ±1s. BTC's two venues are contemporaneously integrated at the sub-second scale,
with at most a one-grid-step (~100ms) spot-leads tilt — the same "no third door" verdict as
LINK (C36), now confirmed cross-asset. One captured day; the running week of capture will
add replication.

Reproduce:
```
python scripts/process_binance_capture.py --date 2026-07-10
python experiments/86_capture_diagnostics/capture_diagnostics.py --date 2026-07-10
python experiments/87_proxy_vs_real/proxy_vs_real.py --date 2026-07-10
python experiments/88_btc_hy_captured/btc_hy.py --date 2026-07-10
```

---

## C56 — Spot Trails Perp by 40–100ms: Event-Level Cross-Venue Structure, and Liquidity Withdrawal as Repricing (exp 89)

**Motivation.** C36/exp 88 established contemporaneous spot↔perp integration at the 100ms
grid — but deferred the faster regime, which vendor data (1Hz perp books) could not resolve.
The captured event-level books on both venues make the sub-100ms question measurable for the
first time. Three measurements, both pairs, captured day 2026-07-10.

**(A) HY lead-lag at a 10ms grid, on BBO mid-change events:** the cross-correlation now
peaks at **θ = +50ms on LINK and +40ms on BTC — the perp leads**. The apparent θ≈0 of
C36/exp 88 was a resolution artifact: the lead is real but lives entirely inside one 100ms
bin. (Caveat: with shifted overlapping intervals the HY normalisation can exceed 1 — LINK's
peak ρ=1.13 — so the peak *location*, not its level, is the robust content.)

**(B) Divergence-closure — the "trailing" measured directly.** Basis deviations beyond a
threshold (2 LINK ticks ≈ 2.5bps; $3 ≈ 0.5bps BTC) against a 60s-EWMA baseline:

| pair | episodes/day | closure p50 | opened by perp | closed by laggard repricing |
|---|---|---|---|---|
| LINK | 503 | 104ms | 72% | 82% |
| BTC | 6,547 | 1.2s | 80% | 78% |

The structure is unambiguous: the perp moves first (3–4:1), the gap lives ~0.1–1.2s, and in
~80% of episodes it closes by the *laggard* (usually spot) repricing toward the perp — spot
trails perp, hundreds to thousands of times per day. Exploitability is fee-gated exactly as
C31/C36 predicted: capturing a 0.5–2.5bps gap requires taking the laggard's spread within
~100ms against ~4.5–10bps taker fees. A measurement contribution, not an edge.

**(C) Cross-venue liquidity withdrawal manifests as repricing, not depth-fading.** After a
mid move on venue A, venue B's best-quote depth *at the standing price* is unchanged (ratio
p50 = 1.0 at 50ms) — but B has **repriced** within 50ms in 14–24% of events vs 1–2% at
random control times (a ~10–20× hazard elevation), rising to 30–49% by 200ms. Depth-fading
at a standing price does appear, asymmetrically: the *slower* venue (spot) fades before
repricing (LINK spot book: 22% faded at 50ms after a perp move, 39–40% by 100–200ms, vs
1–3% control), while the faster venue (perp) responds by outright cancel-and-reprice. On
one-tick books the Kurth-et-al liquidity-withdrawal mechanism is real but takes the only
form the geometry allows: when the whole game is one price level, you don't trim your queue
— you leave it. This is also the cross-venue face of exp 86's finding that 81–91% of
at-touch episodes end by repricing: the repricing *is* the withdrawal.

**Caveats:** one captured day; fixed divergence thresholds; unknown (assumed ≤ few ms)
spot-vs-futures engine timestamp skew; HY normalisation caveat above. The capture week
supports replication.

Reproduce:
```
python experiments/89_crossvenue_event_level/crossvenue_event_level.py --date 2026-07-10
```

---

## C57 — The Exploitation Test: the Sharpest Signal in the Project Cannot Cross the Equilibrium (exps 90–91)

**Question.** C56 established the most causal, freshest signal the thesis has produced: a
*realized* mid move on the leading venue, 40–100ms ahead of the laggard, firing 500–6,500
times a day. Can it be exploited by a retail-accessible strategy? Both feasible expressions,
priced honestly:

**(1) Taker on the laggard (exp 90, captured day).** Gross mid-to-mid edge per divergence
event: LINK +1.72bps at 100ms → +2.38bps at 5s (488 events/day); BTC +0.27–0.74bps (6,564
events/day). Costs: crossing LINK's one-tick spread consumes ~1.3bps, leaving ~1bps gross
per round trip against spot taker fees of ~2–10bps depending on tier — negative at every
tier, and ~$2–4/day at retail clips even at *zero* fee. BTC's gross clears its (negligible)
spread but not any fee tier. C31's ~1bps predictability wall is thereby re-measured with a
sharper instrument: the gross roughly doubles, the wall stands.

**(2) Signal-gated passive at-touch (exp 90, captured day; exp 91, April true-tick).** The
only passive expression a one-tick book admits: quote the touch, suppress the side the
perp-implied deviation (15ms signal lag) marks as about-to-be-adverse. On the captured
(small-tick-regime) day the gate recovers a large fraction of the baseline loss — LINK
−$23.54 → −$16.95 (28%), BTC −$72.30 → −$19.68 (73%) — proving the signal's causal value,
but never flips the sign. The decisive test is exp 91: the same strategy on LINK April 2026
at the true tick, where the ungated baseline sits *at* the equilibrium (exp 85: −$0.24/day):

| config | mean PnL/day | days+ | fills/day | gated% |
|---|---|---|---|---|
| ungated baseline (exp 85) | −$0.24 | 47% | 3,232 | — |
| OBI-gate (exp 85, alpha=4) | +$0.36 | 63% | 56 | — |
| perp-gate 0.2 ticks | **+$0.31** (t ≈ 0.2) | 47% | 254 | 56% |
| perp-gate 0.5 ticks | +$0.15 | 50% | 1,546 | 9% |

Statistically zero, three times over, with two different signals of very different quality.
**From the equilibrium, gating is PnL-invariant**: suppressing predicted-adverse fills
removes their losses and their spread revenue together, and breaks the round-trip pairing
that monetises the favorable leg (the C48 superadditivity, in reverse). Below the
equilibrium (the small-tick regime), gating recovers part of the distance back *to* the
equilibrium — avoidance is worth exactly the excess loss, never more.

**Synthesis.** This closes the exploitation question with the strongest instrument
available. The binding constraints were never signal quality: they are the fee tier (taker
expression) and the book geometry (maker expression — a one-tick book admits only
avoidance, and avoidance cannot cross zero). The two-gate law survives its sharpest test,
and the thesis's signal-side program ends where the theory chapter's §7 said it must: with
no book on which a quoter can stand alone, there is nowhere for even a true, causal,
40ms-fresh signal to be *paid*.

Reproduce:
```
python experiments/90_perp_lead_exploit/perp_lead_exploit.py --date 2026-07-10
python experiments/91_perp_gate_april/perp_gate_april.py
```

---

## C58 — Book Geometry, Observed: the Hollow Touch Is a Small-Tick Phenomenon, Cancellation Is Half of All Touch Deaths, and the Spread Self-Repairs in ~100ms (exp 92)

**Question.** The queue-rent / zero-profit verdict (C30/C33) rests on three empirical
premises that had only ever been inferred: that these are one-tick books, that the touch
is left before it trades roughly half the time (the queue_fraction ≈ 0.5 bracket of C55),
and that the tick binds the spread on a sub-latency timescale (Wyart-Bouchaud, assumed).
Exp 92 measures all three directly from the live L2 capture (2026-07-11, event-level, 20
levels, true price grids, all four books).

**Books are one-tick, always.** Median spread = 1.00 tick for LINK spot, BTC spot, LINK
perp, and BTC perp alike. The maker-side premise of the whole verdict is not an
approximation — it is the modal state of every instrument.

**The hollow touch is asset-specific, and it tracks the Kurth ρ.** The honest true-grid
redo of C21 splits sharply:

| book | touch depth | within 10t | touch / 10t | occupied /10t | Kurth ρ | rel-tick |
|---|---|---|---|---|---|---|
| LINK spot | $2,257 | $85,631 | 2.6% | 10 | 0.0070 | 1.25bps |
| LINK perp | $14,056 | $246,551 | 5.7% | 10 | 0.0072 | 1.25bps |
| BTC spot | $180,346 | $185,794 | **97%** | 3 | 0.0001 | 0.002bps |
| BTC perp | $320,235 | $359,829 | **89%** | 7 | 0.0002 | 0.016bps |

BTC is a genuinely *hollow* book — 89–97% of the near depth collapsed onto a single touch
level, only 3–7 of 10 levels occupied — while LINK is a full *ladder* whose depth climbs
steeply away from the touch. The discriminating variable is the volatility-normalised tick
ρ = tick / daily-σ($): BTC's is ~30–70× smaller, and where the tick is a negligible
fraction of daily vol, liquidity has no reason to spread across levels and piles at the
touch. "Hollow touch" is therefore not a crypto universal (as a naive reading of C21 would
have it) — it is what a small *relative* tick does to book shape, and BTC is the extreme.

**Half of every touch death is a cancellation, not a trade.** Allocating each best-level
depth reduction to traded volume vs. cancellation: the fraction of touch-level
*disappearances* caused by a cancel is 55% (LINK spot), 51% (BTC spot), 60% (LINK perp),
56% (BTC perp) — 51–60% across the board, on 3,456–6,024 disappearance events per book.
The cancel:trade *volume* ratio is 9–20:1. This is the direct population quantity behind
the fill-side queue_fraction bracket of C55/exp 86: a resting touch order sees the queue in
front of it evaporate by cancellation about as often as it clears by trade, so roughly half
of touch exposure never converts to a fill. Two unrelated methods — the fill-side
simulation bound and this book-side disappearance census — independently land on ≈ 0.5.

**The spread self-repairs in ~100ms.** Each time the spread widens beyond one tick, the
time to repair back to one tick has p50 ≈ 100ms (97–102ms p25–p75, tight) across all four
books, over 42–286 widenings/day. The tick binds the spread on a timescale *below* the
100ms latency a retail quoter operates at: by the time such a quoter could react to a
widening, the rent has already re-closed it. This is Wyart-Bouchaud enforcement observed,
not assumed — and it is the mechanical reason the spread axis never opens on these assets.

**Synthesis.** The three inferred premises of the central verdict are now measured facts of
the book, not conveniences of the model: one-tick modal spread, ≈ 50% cancel-driven touch
turnover (reproducing qf ≈ 0.5 from the book side), and sub-latency spread repair. The C21
hollow-touch observation is corrected and generalised — it is a small-relative-tick effect,
scaling with Kurth ρ, with BTC as the limiting hollow case and LINK a counter-example
ladder. Nothing here reopens the profit question; it hardens the floor under it.

Reproduce:
```
python experiments/92_book_geometry/book_geometry.py --date 2026-07-11
```

---

## C59 — Adverse Selection, Measured Model-Free: the Maker's Half-Spread Is Eaten Within 100ms on Every Book, and the LINK Window Coincides with the Perp-Lead Clock (exp 93)

**Question.** The queue-rent / zero-profit verdict (C30/C33) asserts that the maker's gross
half-spread is consumed by adverse-selection drift. Every prior measurement of this rode on
the engine (a fill simulation, a queue model, a `queue_fraction`). Can it be shown as a bare
property of the trades-and-quotes stream, with no engine, no strategy, no free parameters?

**Method.** A Glosten-Milgrom / Hasbrouck markout decomposition on the captured tape, per
market trade, signed from the resting maker's side (a taker-buy lifts the ask ⇒ the maker
*sold*, D=+1; a taker-sell hits the bid ⇒ the maker *bought*, D=−1):

- `effective_half(t) = D·(price − mid_t)` — gross edge banked at the fill,
- `impact_half(t,h) = D·(mid_{t+h} − mid_t)` — adverse drift over horizon h,
- `realized_half(t,h) = effective − impact = D·(price − mid_{t+h})` — what the maker keeps.

`mid_t` is the prevailing top-of-book mid (as-of backward, fresh within 0.5s); horizons swept
0.015–10s; per book, per day, across 2026-07-10/11/12, all four books.

**Result.** On **all four books the realized half-spread is already negative by 100ms** — the
gross edge is fully eaten almost instantly. The sub-100ms detail splits cleanly by *relative*
tick:

| book | eff half | realized@15ms | realized@50ms | adv-selection horizon (10/11/12) |
|---|---|---|---|---|
| LINK (0.001, ~1.25bps/tick) | 0.87t | **+0.69t** | +0.30t | **75 / 78 / 79 ms** |
| LINK_PERP | 0.73t | +0.63t | +0.37t | **87 / 87 / 82 ms** |
| BTC (0.01, ~0.0006bps/tick) | 0.70t | −22t (−0.1bps) | −80t | ≤20 / ≤15 / ≤15 ms |
| BTC_PERP | 0.72t | −1.5t | −6.2t | ≤20 / ≤15 / ≤15 ms |

On the large-relative-tick books (LINK) the maker holds a real ~1bp gross edge that survives
~**80ms** before adverse selection overtakes it; that horizon is stable to the millisecond
across three days and lands squarely on the **C56 perp-lead clock (40–100ms)** — the informed
flow that eats the maker's edge is the same flow that moves the perp first. On the small-tick
books (BTC) the crossing is before the 15ms grid floor and the gross half-spread is *sub-bp*
(the tick is economically negligible): there is no protective window at all.

**Synthesis.** This is the model-free mechanism under the whole verdict, and it re-derives the
spread-axis/queue-axis split of C30 from markouts alone: a large-tick book gives the maker a
genuine spread to defend for a measurable ~80ms window (the queue-priority regime), while a
small-tick book gives essentially no gross spread to begin with (the spread-equilibrium
regime). No engine, no `queue_fraction`, no fitted parameter is involved — the adverse
selection is visible in the tape itself.

Reproduce:
```
python experiments/93_adverse_selection/adverse_selection.py --date 2026-07-10
```

---

## C60 — The Perp Lead Is Real, Placebo-Proof, and OOS-Robust Information — and Correctly Acting on It Nets Zero (exp 94)

**Question.** C57 showed the perp-gate recovers part of the below-equilibrium loss on the
captured LINK day but is PnL-null at the true-tick equilibrium — and left two gaps: it only
pushed the gate to 0.0005 (28% recovery), and it never proved the recovery was *signal*
rather than mere quote-suppression (fewer fills ⇒ less loss trivially). Throw the full lever
set at the one book with a window (C59), and add the controls that decide it.

**Method.** Honest engine throughout (real L2, `post_only`, qf=0.5, 10ms order latency).
Levers swept on LINK spot: gate threshold, signal latency (5–30ms), response mode
(gate / widen 1 tick / lean into the move), queue fraction. The optimum is the *lowest* gate
(5e-05): the deviation exceeds it ~93% of calls, so the strategy reduces to a directional lean
on `sign(perp − spot basis)` — quote only the favorable side, ~1,450 fills/day. The decisive
controls, at that config, on three days: **placebo** (dev time-scrambled — same gating
frequency, no real timing), **anti-signal** (dev negated — gate the *favorable* side), and
ungated baseline.

**Result.**

| day | real signal | placebo | anti-signal | baseline | edge (real − placebo) |
|---|---|---|---|---|---|
| 07-10 | −$0.48 | −$6.87 | −$20.51 | −$23.54 | **+$6.4** |
| 07-11 | −$2.15 | −$6.03 | −$9.84 | −$16.69 | **+$3.9** |
| 07-12 | **+$3.03** | −$7.24 | −$18.06 | −$21.76 | **+$10.3** |

Two findings, in tension, and both true. **(1) The signal is genuine and robust.** The
real-vs-placebo edge is large and positive *every day*; the ordering `real > placebo > anti
> none` never breaks; kept fills are ~6× less toxic per-fill than placebo; deliberately gating
the wrong side (anti) collapses back to baseline. This is causal information, not survivorship.
**(2) The net is pinned to the equilibrium.** real_signal = {−0.48, −2.15, +3.03}, mean
**+$0.13/day** with a ~$5 spread — statistically indistinguishable from zero, on trivial volume.
And that mean coincides with C57's April true-tick null (+$0.31): deep-enough gating recovers
the *entire* below-equilibrium excess loss and stops exactly at zero — the below-equilibrium
book and the equilibrium book land in the same place. (Latency is non-monotonic across
5/15/30ms — a noise floor, confirming we are at the resolution limit, not climbing a gradient.)

**Synthesis.** This is the strongest form of the zero-profit statement the thesis makes: not a
strategy that bleeds, but a true, placebo-validated, out-of-sample-robust signal whose optimal
use nets *zero*, because the market has priced the 40–100ms perp lead into the spread so
exactly that avoiding the adverse fills forfeits precisely their spread revenue in return.
C57's two-gate law is re-confirmed with proper controls: signal quality was never the binding
constraint — the equilibrium is.

**Co-location addendum (`--colo`): speed is not the missing ingredient either.** One remaining
objection: our reaction was ~15ms; a co-located maker pulls the toxic order in ~1ms. Collapsing
cancel + order + signal latency and the requote cadence toward 1ms — an *optimistic* frozen-tape
bound, since it lets us dodge fills while every competitor stays still — changes essentially
nothing. The reason is C59: the perp leads by 40–100ms, so a 15ms gate already fires inside the
lead — there is nothing left for 1ms to catch.

**Rerun as a matched grid, 2026-11-20.** The original sweep had two defects. It swept latency and
queue position *separately*, although co-location buys both at once; and its `queue_fraction`
labels were **inverted** — the engine computes depth ahead as `queue_ahead(price, side) ×
fraction`, so qf=0.0 is the FRONT of the queue (nothing ahead) and qf=1.0 is behind the whole
visible book. The entry therefore described "front-of-queue (qf=1.0)" when that arm was the
deepest position tested, and **true front-of-queue was never run at 1ms at all**. Labels fixed in
`link_harvest.py`; rerun as a 2 × 3 grid (10ms/1ms × front/mid/back), both days, everything else
held:

| mean P&L/day | front (qf=0.0) | mid (qf=0.5) | back (qf=1.0) |
|---|---|---|---|
| 10ms | −$0.03 | −$0.06 | −$0.57 |
| 1ms | **+$0.38** | −$0.93 | −$1.32 |

The whole grid spans **$1.70/day**, and the best cell — the full co-location package, 1ms wire at
the front of the queue, the configuration that had never been run — earns **+$0.38/day**
(−$0.394 on 07-10, +$1.154 on 07-12). The rebate that would close the gap is **0.042bps** on the
losing day and none on the other: under a twentieth of a basis point from breakeven either way. Three readings. (i) **1ms is worse than 10ms**, by $0.40/day
averaged over queue positions: at a 1ms requote cadence the quotes churn and shed the position
they just bought. (ii) **Queue position orders the result where latency does not** (10ms: front
−$0.03 → mid −$0.06 → back −$0.57), which is C30 reappearing inside the speed experiment.
(iii) The ordering **reverses by day** — 07-10 front best and back −$5 to −$6; 07-12 back best at
+$3 to +$4 — because being at the front means taking more of the marginal fill, and on this book
that fill is sometimes the one you did not want. Even rigged in our favour, co-location nets the
same ~zero. Latency was never the constraint, and neither is queue position, because the best
queue position at the best latency is still zero.

Reproduce:
```
python experiments/94_link_harvest/link_harvest.py --date 2026-07-10               # full sweep
python experiments/94_link_harvest/link_harvest.py --date 2026-07-12 --validate    # placebo controls
python experiments/94_link_harvest/link_harvest.py --date 2026-07-10 --colo        # co-location limit
```

---

## C61 — Adverse Selection Is Rankable but Has No Escape Hatch: No Selectable State Isolates Benign Flow (exp 96)

**Question.** C59/C60 show the *average* passive fill nets ≈zero — the Glosten-Milgrom
competitive condition, measured. But adverse selection is an average. The canonical way a real
maker earns is to *not face the average*: to quote only into states whose flow is benign
(the flow-segmentation / PFOF escape). Since a maker posts passively and cannot choose *who*
hits the order — only *when* to be quoting — the test is whether any state observable **strictly
before** the fill isolates a sub-population with positive realized half-spread.

**Method.** Extend the C59 markout: for every trade, alongside `realized_half(t,h) = D·(price −
mid_{t+h})`, compute pre-fill state signed toward the maker's side (so higher always predicts an
adverse move *against* the maker): `press_perp = D·dev` (C56 basis lead), `press_ofi = D·recent
signed flow` (sweep in progress), `press_obi = D·book imbalance`, recent realized vol, trade
intensity, and spread. Bucket `realized_half` by quintile of each feature and of a combined
z-scored toxicity score; report the benign vs toxic corners net of maker fees. LINK and BTC spot,
2026-07-10/11/12.

**Result.** Adverse selection is genuinely **rankable** — the benign-minus-toxic gap in realized
half-spread at 1s is +0.5 to +1.3 bps every day, every book; order-flow sweeps and intensity are
the sharpest separators. **But there is no positive pocket to stand in.** The cleanest 20% of
flow, selected purely from pre-quote state, still keeps *negative* realized half-spread at every
bankable horizon, net of a *zero* fee:

| | benign@0.1s | benign@1s | benign@5s | toxic@1s |
|---|---|---|---|---|
| LINK (10/11/12) | +0.02 / +0.05 / +0.12 | −0.99 / −0.58 / −0.28 | −0.98 / −0.85 / +0.03 | −1.49 / −1.87 / −1.38 |
| BTC (10/11/12) | −0.17 / −0.08 / −0.05 | −0.31 / −0.15 / −0.08 | −0.33 / −0.12 / −0.03 | −0.87 / −0.67 / −0.58 |

(bps.) The only positive readings are LINK at 0.1s (+0.02..+0.12 bps) — mark-to-mid, not bankable
(C60), inside the noise, and gone by 1s; BTC is negative at every horizon. A fitted classifier
cannot beat the most-benign observable bucket, and those are negative, so the result is robust to
model sophistication.

**Synthesis.** This is the empirical face of Glosten-Milgrom pooling being unbreakable *from the
maker's side*: the toxicity that is predictable is already priced into who trades and when, so no
selectable state leaves a maker facing benign-enough flow to cover even a zero fee. Together with
C60's co-location addendum, two of the four ways out of the competitive-lit baseline are now
closed on these books — sorting flow (C61) and being faster (C60) — leaving only external subsidy
(rebates / MM agreements) and a different book (carry, OTC, cross-venue). Real maker profit lives
*outside* the competitive lit game, exactly as the theory predicts.

Reproduce:
```
python experiments/96_toxicity_heterogeneity/toxicity_heterogeneity.py --date 2026-07-10
```

---

## C62 — Counterparty Identity Is the Strongest Sorting Instrument That Can Exist, and It Reaches the Equilibrium Exactly (exp 97)

**Question.** C61 closed flow-sorting using *anonymous* state, but left the strongest version
untested: a maker who knows *who* is trading. On a central limit order book that information does
not exist. On Hyperliquid it does — every trade on the public feed carries both counterparty
wallet addresses (`users: [buyer, seller]`). If adverse selection is a property of *traders*
rather than of *states*, a maker who can identify and avoid the toxic ones should escape the
zero. This is the sharpest possible test of the Glosten-Milgrom pooling assumption.

**Method.** The C59 markout, conditioned on the *taker wallet*. Per wallet: mean realized
half-spread; then (1) **concentration** — what share of total adverse selection the worst wallets
carry; (2) **persistence** — Spearman correlation of a wallet's toxicity between the first and
second half of the day (necessary for it to be learnable); (3) **benign-pocket OOS** — rank
wallets on the train half, and on the held-out half measure the realized half-spread of fills
from the benign-ranked wallets, net of fees. Control: **wallet-label placebo** — shuffle
identities, preserving class sizes and trade counts but destroying identity, repeated N times.
Five Hyperliquid assets, two full days (2026-07-15, 07-16).

**Result.** Identity is real, learnable, and worth exactly nothing.

| | HYPE | BTC | ETH | SOL | LINK |
|---|---|---|---|---|---|
| top-5% share of adverse selection | 90% | 88% | 90% | 84% | 91% |
| persistence ρ (train→test) | 0.22–0.30 | 0.27–0.31 | 0.20–0.36 | 0.30 | 0.58–0.68 |
| benign-pocket realized @5s (bps) | +0.30 | −0.07 | +0.14 | −0.01 | +0.45 |
| placebo percentile of the real split | 100th | 100th | 100th | 100th | 100th |

Toxicity is extremely concentrated (top 5% of takers carry **84–91%**), genuinely persistent
across the day, and the identity-based split beats its wallet-shuffled placebo at the **100th
percentile on all five assets, on both days** — this is not survivorship, it is causal
information. And the benign pocket it buys is **+0.15 ± 0.20 bps** (mean ± s.d. over the ten asset-days;
earlier drafts rounded this to "+0.0 ± 0.3"), an order of magnitude below the cheapest maker
fee of 1.0bps: the maker is lifted from the
pooled −0.4 bps to *zero*, and no further.

**Synthesis.** Three instruments, three years of the literature's best ideas, one number:
gating on a causal signal (C60), sorting on observable state (C61), and sorting on counterparty
identity (C62) all terminate at the competitive equilibrium. C62 is the strongest form of the
statement because the instrument is maximal — there is no better sorting variable than knowing
exactly who your counterparty is, and it still does not cross zero. The pooling in
Glosten-Milgrom is not an artifact of anonymity: the toxicity that is *predictable* is already
priced into who trades, when, and at what spread, so perfect sorting recovers the maker to the
equilibrium and stops. Positive P&L from this instrument requires an external subsidy (a
top-tier maker rebate), not better information.

Reproduce:
```
python experiments/97_wallet_toxicity/wallet_toxicity.py --date 2026-07-16
```

---

## C63 — The One Venue-Level Lead in the Data: Renting a Slow Venue's Clock, Priced Honestly and Clock-Validated (exps 99, 109, 110)

**Question.** C57 killed cross-venue exploitation on Binance: a 40–100ms lead yields ~1.7bps of
drift against a 2–10bps fee wall. But that inequality has two sides, and both are venue
properties. On a venue whose makers reprice on a *seconds* clock rather than a millisecond one,
the drift per event should be far larger against the same toll. Is there such a venue, and does
the trade survive honest accounting?

**Method.** Leader-laggard divergence taker. `dev(t) = leader_mid − laggard_mid`, EWMA-detrended
(removing the USDT/USD stablecoin basis and any structural perp basis). An event opens when
`|dev|` crosses a threshold and re-arms at half of it, so bursts count once. At event + 250ms we
enter as a **taker at the laggard's executable touch** (ask for buys, bid for sells) and exit by
**crossing back** at the touch — a full round trip at transactable prices, never mark-to-mid.
Net of Hyperliquid taker tiers. Capacity is bounded by filling only what the touch actually
holds, capped per event. Two days, two independent leaders (Binance perp, Coinbase spot).

**Result.** Hyperliquid trails the CEX consensus, and the tail of that distribution clears its
costs.

| leader → HL_BTC | events (thr=5bps) | gross round trip @5s | hit | P&L/day, both legs capped |
|---|---|---|---|---|
| Binance perp, 07-15 | 91 | +4.83bps | 87% | +$235 |
| Coinbase, 07-15 | 90 | +4.91bps | 89% | +$168 |
| Binance perp, 07-16 | 55 | +4.79bps | 85% | +$73 |
| Coinbase, 07-16 | 49 | +5.77bps | 96% | +$104 |

Median ≈ mean (not outlier-driven), and the result is *leader-agnostic* — the signal is "HL is
stretched from consensus", not any one venue's feed. Three structural gates bound it: the 2bps
threshold population is decisively **negative** (~1,300 events/day under the wall — threshold
discipline *is* the strategy); it is negative at the 4.5bps base taker tier; and the HL touch
holds only $1.4–8k at event times, because HL's own makers pull on the same signal. **Capacity
is the reason the edge is not competed away.**

**Exit-side depth cap, 2026-11-19.** The clip was originally capped by the depth at the laggard's
touch *on entry* only, then unwound in full at the touch 5s later without checking what was
resting there — and since the touch is thin precisely because HL's makers withdraw on the same
signal, the exit looked like the leg most likely to bind. `oracle_lag.py` now caps both legs at
`min(entry touch, exit touch, cap)` and reports which constraint binds. The correction is small
and the reason is instructive: the exit is 5 seconds after the event, by which time the book has
repaired, so the median **exit** touch holds **$0.2-0.7M** against an entry touch of $1.3-8.5k.
The withdrawal is a tens-of-milliseconds reaction and the hold is two orders of magnitude longer.
Exit binds on 6-16% of BTC events, costing at most 7% of the $10k-cap P&L. Capacity on the BTC
pairs is set by the *entry*, which is C63's claim, now measured rather than asserted. Two
cautions: a tighter cap shrinks P&L in both directions, so on a losing configuration the
both-legs figure looks *better* (honesty, not edge); and the HL_LINK pairs are where the exit
genuinely binds (21-43% of events, that touch holding ~$500 on both sides), but every LINK row is
negative at these thresholds so no positive claim rested on the unconstrained leg.

Two further tests bound the interpretation. **Exp 109** conditioned the trade on HL's own premium
(perp vs oracle) and found a clean null — the premium is ≈ −dev, a slower redundant read of the
same basis, so the dislocation taker and the funding carry (C67) are *the same object at two
timescales*, not combinable signals. **Exp 110** built the lead-lag matrix across all captured
venues and assets: Binance↔Coinbase peak at 0ms (one clock), and every nonzero-lag pair is a CEX
venue leading a Hyperliquid series — one relationship times the market factor, not many. There is
no untested pair carrying an exploitable lead.

**The clock check.** At 10ms resolution the measured 200–500ms "HL lag" proved partly an
inter-venue **clock offset**: under our common local receive clock, `CB_BTC|HL_BTC` becomes
contemporaneous. Since the `dev` signal is built on exchange stamps, the alpha itself was rerun
end-to-end on the common clock — the decision-relevant basis, being what a trader at our location
actually observes. It **survives and improves**: +5.27bps (from +4.79), hit 93% (from 85%),
+$101/day (from +$73). The correlation measure is attenuated by receive jitter across *all*
times; the event study selects ≥5bps dislocations where millisecond jitter is irrelevant.

**Synthesis.** This is the single strategy in the project that survives every test applied to it:
two days, two leaders, executable round-trip pricing, depth-capped capacity, and a clock-artifact
check. It is not a signal the market failed to price — it is **rent from a structural seam**, a
venue whose repricing clock runs seconds behind consensus, and it is exactly as small as the seam
(capacity-gated, fee-tier-gated, threshold-gated). Its existence confirms rather than contradicts
the zero-profit law: profit persists only where competition physically cannot arrive in time, and
only at a size that does not attract it.

Reproduce:
```
python experiments/99_oracle_lag/oracle_lag.py --date 2026-07-16 --leader BTC_PERP --laggard HL_BTC --clock recv
python experiments/110_leadlag_matrix/leadlag_matrix.py --dates 2026-07-15,2026-07-16 --grid-ms 10 --max-lag-ms 500 --clock recv
```

---

## C64 — Maker Withdrawal Leads Price on a Slow Venue, and the Defended Maker Is Still Retracted (exps 102, 103)

**Question.** Two linked questions about maker behaviour as a signal. First: when liquidity
providers pull quotes, does price follow? On Binance the answer was no — C56/C58 showed
withdrawal and repricing are the *same* event at ~50ms, so the pull is not observable in advance.
On a seconds-clock venue the lead might be actionable. Second: if withdrawal, consensus
divergence, and toxic-flow presence are each free to act on *defensively* (pulling a quote costs
nothing), can a maker on the one book with seconds of adverse-selection protection assemble them
into a profitable passive strategy?

**Method.** (a) Withdrawal detection: one-sided touch collapse — a side's notional falls below
20% of its own trailing 60s median while the other side stays healthy — with per-side cooldown,
then signed markout toward the withdrawn side, plus an honest crossing round trip, against a
random-timestamp placebo. (b) The defended maker: quote both sides of HL_LINK with three
zero-cost gates (consensus dev, withdrawal-follow, toxic-tier flow), ablated, fills from the tape
under the project-standard price-only convention with a `qf=0.5` at-price haircut.

**Result (a): the lead is real and sub-toll.** On HL_BTC, 7,674 withdrawal events/day precede
drift of **+0.40bps @1s** and **+0.91bps @15s** against a placebo of ≈0.00, with 61–64%
directional hit. The seconds-clock hypothesis is confirmed: what is simultaneous on Binance is
*separated* on Hyperliquid. But acting on it as a taker means crossing into the **thinned** side —
a degraded entry — and the honest round trip nets **−2.3bps** at the good tier. Real information,
smaller than the cost of acting on it: the C57 pattern on a third venue. The user's interaction
hypothesis is also confirmed: taker aggression rises **×1.3–1.4** in the 10s after a withdrawal.

**Result (b): retraction.** Per-fill mark-to-mid accounting made the defended maker look like the
project's first positive passive configuration (realized @5s +1.01/+0.62bps with the consensus +
withdrawal gates, net positive at a rebate tier). The **inventory-aware round-trip simulation
reverses it**:

| A+W gates, round trip | 07-15 | 07-16 | 07-17 |
|---|---|---|---|
| bps of notional | **−1.60** | +0.12 | **−4.21** |

Sign-unstable across `qf ∈ {0.25, 0.5, 1.0}`, negative at base fees everywhere, and inventory
pins at the cap every single day. The mechanism: trend flow is one-sided, so the market fills you
*to* your cap and the "positive realized half-spread" was unrealized mark on a position whose
paired exit never fills at those mids. The gates made the round trip **worse** on two of three
days — C57's pairing-breakage (gating removes the losses and the exit fills together), reproduced
on a new venue.

**Synthesis.** Two results that sharpen the same edge of the argument. Maker withdrawal is a
genuine leading indicator where the venue clock is slow enough to separate the pull from the
reprice — a new microstructure fact — and it is still priced below the cost of trading it. And
the defended maker is the project's second self-retraction: a mark-to-mid positive killed within
a day by its own inventory-aware follow-up. C60 taught that mark-to-mid overstates at the level
of a single fill; C64 shows the same error at the level of a *position*. Only the round trip
counts.

Reproduce:
```
python experiments/102_withdrawal_lead/withdrawal_lead.py --date 2026-07-16 --asset HL_BTC
python experiments/103_defended_maker/defended_maker.py --train 2026-07-15 --date 2026-07-16 --inventory
```

---

## C65 — The Flow-Analysis Family, Closed: Meta-Order Drift Is Real and Priced to Within 0.06bps of the Wall (exps 98, 101, 104, 105)

**Question.** Flow analysis is the canonical answer to "where does HFT alpha come from". Wallet
identity makes four of its variants directly testable on the same tape: following informed
traders, detecting bursts of informed aggression, reconstructing institutional meta-orders, and
fading uninformed liquidity demand. Does any of them clear its access cost?

**Method and result, by variant.**

**(1) Wallet-follow taker (exp 98).** Score wallets by signed markout on the train half, copy the
winners' trades on the test half as a taker at the executable touch, with a random-follow-set
placebo. Informed wallets' per-trade forward drift is **0.1–2.7bps** — under the fee wall at every
horizon and asset, with placebo percentiles inconsistent across assets (100/25/7.5/99.5/90.5).
Identity tells you *who* is informed; their edge per trade is too small to tax as a follower.

**(2) Toxic-flow bursts (exp 101).** Aggregate the informed tier's signed flow over a rolling
window and trade the surges. Informed wallets do not act as a crowd: tradeable-size bursts occur
**0–1 times per day**. Dead as a standalone signal — but the Part B gate is informative: **45 of
49** exp-99 dislocations show no informed-flow involvement at all, independently confirming that
those events are stale-lag repricing rather than informed leading.

**(3) Meta-order drift (exp 104).** The strongest of the four, and the most precisely priced.
Streaks of same-wallet, same-direction prints reconstruct institutional executions in real time —
a measurement that elsewhere requires proprietary broker data. ~4,000–6,000 streaks/day/asset,
median ride ~20s, median $9–22k detected. The Kyle/Almgren execution drift **exists**:
ride-to-end gross **+1.80 / +1.88 / +2.74 bps** (BTC/HYPE/ETH) at 60–62% hit, and identity is
what carries it — real streaks beat the wallet-shuffled placebo at the **100th percentile on all
three assets**, while shuffled streaks mean-revert. Net at the 1.4bps tier: **−1.00 / −0.92 /
−0.06**. The best-documented flow effect in market microstructure is priced by this market to
within **six hundredths of a basis point** of the fee wall on ETH.

**(4) Sweep-fade (exp 105).** Fade liquidity-demand sweeps not confirmed by the leader venue. The
population is nearly empty — **90%** of large HL_BTC sweeps *are* leader-confirmed, i.e. big flow
on a laggard venue is cross-venue repricing, not someone paying for immediacy — and on HL_LINK
the few unconfirmed sweeps **continue** rather than revert (fading them: −4.1bps @60s, 17% hit).

**Synthesis.** The flow family is now fully mapped and uniformly closed: toxicity classification
lands at zero (C61/C62), OFI/momentum is walled (C31), VPIN-style gating is PnL-invariant (C57),
meta-order drift is real and priced to the penny, and the uninformed-sweep population does not
exist at these sizes. The meta-order result deserves emphasis because of how *precisely* it
fails: this is not a market that leaves flow information unpriced and happens to fall short —
it is a market that prices the single most-documented flow effect to within 0.06bps of the cost
of acting on it. That precision is the strongest available evidence that the equilibrium is
enforced rather than approximate.

Reproduce:
```
python experiments/104_metaorder_drift/metaorder_drift.py --date 2026-07-16 --asset HL_ETH
python experiments/105_sweep_fade/sweep_fade.py --date 2026-07-16 --laggard HL_BTC --leader BTC_PERP
```

---

## C66 — The Immediacy Premium: Where Competition Is Thin, the Spread Exceeds Adverse Selection — and It Is Priced by Spread Width (exps 93, 103, 111)

**Question.** Every zero in this thesis was measured on densely-competed books, where the spread
is compressed to the adverse-selection cost tick by tick. But that compression is performed *by
competitors*. Grossman-Miller predicts an immediacy premium wherever entry is costly enough that
few providers show up. Crypto's long tail is the natural test: does a book with two or three
makers at the touch sit *above* the Wyart-Bouchaud equilibrium?

**Method.** A screening tool ranks all 232 Hyperliquid perpetuals by spread × √volume within a
volume band; six candidates spanning 9–56bps were captured for five days. Three tests, in the
order that matters: (1) the C59 markout, to see whether the adverse-selection horizon is longer
than on dense books; (2) the **inventory-aware round-trip simulation** — run first, mark-to-mid
banned as a headline after the C64 retraction; (3) fair-value anchoring and quote distance —
quote at `anchor ± k·(rolling median half-spread)` with anchors mid / micro-price (Stoikov,
imbalance-weighted) / trade-EWMA, sweeping k.

**Result.** The tail is a different regime. On five of six books the realized half-spread never
goes negative within **10s** — the adverse-selection horizon runs off the end of the measurement
window, against 15ms on Binance BTC, 75–88ms on large-relative-tick books and 1.3–4.2s on
HL_LINK. Competition is directly observable as thin: **13–101 unique makers/day** against
thousands on the majors.

**Sample-rule audit of the horizon curve, 2026-11-19 (exp 93 rerun).** Each horizon's markout
needs a mid at `t+h`; the original rule required a quote within `QUOTE_TOL=0.5s` and dropped the
trade otherwise, recomputing the mask per horizon. That is a selection on the outcome, and it bit
hardest where the long readings came from: at h=10s the gate retained **26%** of VINE's and
ZORA's clean trades, 28% of HMSTR's, against 97–100% on Binance BTC. `_asof_mid` now takes
`carry=True` for the future mid (an unchanged BBO *is* the prevailing mid; right-censor only past
the last observed quote), and the JSON carries all three sample rules — `gated` (original,
retained for reproducibility), `carry` (headline) and `common` (carry restricted to the trades
surviving the longest horizon, so every point is the same set) — with per-horizon retention for
each.

Carry retention is 100% at every horizon on every book and `common` equals `carry` to three
decimals, so right-censoring is negligible against 10–22h sessions. **Every crossing moves later
and none earlier:** HL_LINK 3.41→4.16s (07-16) and 0.94→1.35s (07-17), HL_EIGEN 3.31→6.23s,
CB_LINK_PERP 0.446→0.459s, while Binance BTC holds at 0.015s and Binance LINK at 0.0734–0.0786s
to four decimals. The direction is what the mechanism predicts — the gate kept the trades in busy
periods, which reprice faster, so it was **flattering the slow books by making them look fast**.
The law's span widens from 15ms–3.4s to 15ms–beyond 10s.

The round trip clears the 1.5bps **base fee** on four of six coins. Over all five captured days
(2026-07-17..21, exp 103 config `none`, qf=0.5, residual liquidated across the closing spread),
the gross round trip is HMSTR **+13.36**bps of notional (4/5 days positive), USUAL **+12.65**
(4/5), ZORA **+7.42** (4/5), CELO **+3.33** (4/5), VINE **+0.63** (4/5) and EIGEN **−1.16** (2/5) — only EIGEN is persistently negative, and it is
the one book in the screen whose competition has already arrived (~8bps on $3.3M/day, the majors'
regime in miniature). Per-coin P&L is **sign-unstable day to day**, but the equal-weight basket is
positive on **all five days** (+$101/+$118/+$363/+$202/+$39, mean **+$164**/day gross).

*Correction (2026-11-16).* An earlier version of this entry reported +20.6/+16.4/+8–9 and stated
that "the two tightest and most-competed, ZORA and EIGEN, are negative". Those figures were not
reproducible from the committed runs, and on the complete five-day set the membership claim is
**false**: ZORA is the tightest book in the screen (6bps) and the third most profitable. The
count of four-of-six survives; the identity of the four does not. Consequently the per-coin
cross-section supports the spread-width thesis only weakly (Spearman ρ = 0.60, n = 6), and the
weight of that claim moves to the within-instrument bridge control below. The error arose from
aggregating a two-day subset in which 2026-07-17 is a partial 10.3h session; the five-day table
above is computed from all thirty committed coin-days.

Fair-value anchoring improves it further. The micro-price anchor beats the mid anchor on the
basket on 3 of 5 days on the tick grid (+$212 vs +$192/day liquidated; it was 4 of 5 and +$278
vs +$230 before the grid correction), and wider
quoting raises margin per unit: on HMSTR,
k = 0.5/1.0/1.5 gives **+35.5 / +42.2 / +61.8 bps of notional** liquidated (+34.9 / +42.0 /
+55.8 on matched volume alone) on 937/635/297 fills/day, averaged over all five captured days.
A fourth setting k = 2.5 reports the highest headline in the sweep, 82bps, on 4.7 fills/day and
**exactly zero** matched-volume P&L — at that distance the strategy opens positions and never
closes one, so the whole margin is a terminal mark. The
mechanism is the one that killed C64 — a mid anchor lags and keeps buying into a downtrend; a
leading anchor skews away from it. A *depth-conditioned* refinement of the anchor choice was
fitted and then **failed out of sample** (+$228/day vs +$218 for using micro everywhere) and is
reported as a negative.

**The pre-registered replication.** Because the six coins were *selected* for wide spreads, the
result was re-tested on a disjoint sample (six new coins plus one bridge control), with the
prediction committed to version control before the data was seen. Both checks pass: the basket is
positive **4/4 days** (also excluding an outlier coin) and micro ≥ mid **4/4 days**. The effect is
not a selection artifact *(on the tick grid: basket 4/4, micro >= mid **3/4** — a majority, which
is what was registered; it was 4/4 off-grid)*. But the **bridge control** carries the real
finding: USUAL — the same coin, same micro-price anchor (k=1) — fell from **+32.4bps** of
notional in July to **−1.0bps** in August while the tail's widest spread compressed from 56bps
(HMSTR, July) to 14bps (SAGA, August). The decay holds in **15 of the 16** anchor x distance
configurations swept, median fall 16.6bps, so it is not an artefact of the configuration chosen.
Nor of the terminal mark: off-grid, liquidated, USUAL fell +22.9 -> −0.5bps and on matched volume
alone +20.3 -> −3.1bps, 15/16 configurations falling by a median 24.0 and 22.8bps. Nor of the
price grid — it **survived that correction by growing**, 23.4bps off-grid to 33.4bps on-grid.
**Caveat:** USUAL is a 1.0–1.2 tick book in both windows, so "competition arrived" and "the grid
tightened underneath the same competition" are not separable on this sample. The magnitude is **regime**, not technique. *(Corrected
2026-11-16: previously quoted as +40 -> +0.39bps, which no committed run reproduces; the spread
compression 56 -> 14bps is confirmed exactly.)*

**Terminal-mark audit (2026-11-19).** The round-trip simulators of exps 103 and 111 originally
closed each day by valuing the open position at the final *mid* — the third mirage applied to a
position rather than a fill, and material here because the residual sits at or near the ±$2,000
cap on most coin-days. Both now book P&L on matched volume by average cost and report the
residual twice, marked at the mid and crossed out at the closing touch
(`hft_market_maker/terminal_accounting.py`; the two sum back to the old figure by construction,
and every previously reported mid-marked number reproduces to the last digit). Pooled over the
thirty coin-days: **+6.36bps mid-marked, +6.04bps liquidated, +6.05bps on matched volume only**
(23/30, 22/30, 23/30 days positive). The terminal mark was carrying ~5% of the result, not the
result. The arithmetic worth stating: the residual's *size* is 100-1,000bps of a day's notional,
but the *marking error* on it is only half a spread — USUAL on 07-17, the worst-looking case at
$1,624 residual on $15,871 notional, differs by $1.07 between treatments, 0.07bps against a
+22.04bps result. One reclassification follows: VINE's +0.96bps was entirely terminal mark
(−0.13bps on matched volume) and no longer counts as nearly clearing fees. HMSTR takes the
largest haircut, 1.04bps, and drops 5/5 -> 4/5 days positive. No other sign or rank changes.

**Tick-grid and post-only audit, 2026-11-20 (exp 111).** The fair-value simulator generated
continuous quotes at `anchor ± k·half_ref` **without snapping them to the venue's price grid**
and without a post-only lifecycle — the error class of C54, reappearing inside Part II. Both are
now enforced: bid rounds down and ask rounds up (away from the mid, never optimistic), and a
quote that would cross the prevailing touch on arrival is skipped rather than filled. The
*touch-joining* round trip of exp 103 is unaffected, because it quotes the observed bid and ask,
which are on-grid by construction.

Post-only does not bind: **0% of quotes rejected** on any book on any day, since a quote half a
spread from fair value never crosses. The grid binds hard, and recovering it (GCD of the gaps
between observed prices) produces the more important finding:

| book | tick | tick bps | spread in **ticks** |
|---|---|---|---|
| HMSTR | 1e-6 | **55.7** | **1.0** |
| USUAL (Jul) | 1e-5 | 10.9 | **1.2** |
| EIGEN | 1e-4 | 4.3 | **1.8** |
| ZORA | 1e-6 | 1.5 | 4.0 |
| VINE | 1e-6 | 1.2 | 13.5 |
| CELO | 1e-6 | 0.14 | 54.6 |

**The route-5 screen ranked on spread in basis points, which conflates a coarse tick with wide
quoting.** HMSTR's 56bps spread is 56bps because its *tick* is; the book is ONE tick and has no
price strictly inside it. Same for EIGEN, ACE, TURBO, W; USUAL is 1–2. These are
large-relative-tick books — C33's queue axis, not a thin-competition spread. Only ZORA, VINE and
CELO have grids where "quote further out" describes a real choice. Round trip vs spread **in
ticks** gives Spearman ρ = **−0.60**, the mirror of the +0.60 against spread in bps, same n=6;
neither is decisive and the premium cannot be cleanly attributed to thin competition rather than
to a coarse grid.

Effect on the numbers: July basket (micro_k1, liquidated) **+$270 → +$212/day**, one of five days
turning negative; micro ≥ mid falls 4/5 → 3/5 in July and 4/4 → 3/4 in August (still the
registered majority); the HMSTR k-sweep rises to +37.6 / +48.8 / +67.1bps on 552 / 361 / 173
fills, and on that one-tick book k=0.5 and k=1.0 **round to the same grid points and return
identical results**, so the sweep measures tick distance rather than a continuum. The bridge
control **strengthened**: 23.4bps fall off-grid → 33.4bps on-grid, 15/16 configurations still
falling.

**Synthesis.** This is the affirmative half of the zero-profit law and its cleanest confirmation.
Where competition is thin, the spread genuinely exceeds adverse selection and a maker is paid —
but the payment is an immediacy *premium*, compensation for warehousing inventory and bearing
jump risk in illiquid names, and it is **priced by spread width**, shrinking as the tail tightens.
It is not a fixed edge and not a signal; it is the market's price for a service, and it is
harvestable only as a diversified, hard-flattened basket. The zero-profit law is not violated at
the boundary — it is *parameterised* there.

Reproduce:
```
python scripts/screen_hl_universe.py
python experiments/93_adverse_selection/adverse_selection.py --date 2026-07-18
python experiments/111_fair_value_wide/fair_value_wide.py --date 2026-07-18 --asset HL_HMSTR
```

---

## C67 — Carry: the Cross-Venue Funding Basis Pays, Intraday Cointegration Does Not (exps 106, 107, 108)

**Question.** Two families that trade the same underlying without providing liquidity:
statistical arbitrage between correlated assets, and carry on the perpetual funding basis. Both
are standard answers to "how do market-neutral desks earn". Do they survive the same accounting
discipline that dissolved the market-making results?

**Method.** (a) **Cointegration (exp 106):** Engle-Granger on log-mids of five
Hyperliquid majors (`statsmodels` `coint` + `adfuller`; **Johansen was planned and not run** —
an earlier draft of this entry claimed it), 2,164 aligned 60s bars, OU half-life from an AR(1) fit, and an in-sample /
out-of-sample z-score backtest with real per-leg costs. (b) **Funding carry (exps 107–108):**
the delta-neutral book — short the high-funding venue's perp, long the low-funding venue's — where
P&L is funding collected **plus** the continuous basis mark-to-market, because the two price legs
do not fully cancel; their difference *is* the basis, and it moves.

**Result (a): the intraday cointegration edge does not exist.** Five of ten pairs "pass"
cointegration at p<0.05 (ETH/LINK 0.006, LINK/HYPE 0.004). *(Corrected 2026-11-19: an earlier
draft called this "the multiple-testing trap", implying five passes is what chance produces.
It is not — under ten **independent** nulls the expected count at a 5% threshold is 0.5, so five
is an order of magnitude more than chance, and the p-values are not evidence against the
relationships being real.* The reason to discount them has to be argued instead: the ten pairs
come from five assets sharing a dominant market factor, so the tests are strongly *dependent*;
the sample is a short intraday window where Engle-Granger over-rejects on persistent series; and
no multiplicity adjustment was applied. This design cannot separate genuine cointegration from
size distortion under dependence, which is why the verdict rests on the **trading** result
below.)* Half-lives run 45–140 minutes, and net P&L per trade is negative essentially
everywhere (IS −6 to −12bps/trade): the reversion does not cover the ~8.6bps pair round trip. The
marginally-positive OOS pairs had negative IS — sign-flip noise on small samples. Sound
econometrics, priced out at retail fees at this frequency; a genuine edge here would need
months-to-years of daily data, breadth, and dynamic hedging — a different thesis on public bars.

**Result (b): the funding basis pays, and the basis is the risk.** Hyperliquid funding ran
**72–100% positive** over the captured window depending on the asset — 99.9–100% on BTC, ETH and
LINK at ~11% annualised, but only **71.9% on SOL at 3.7%** *(corrected 2026-11-19 from "92–100%",
which conflicts with the committed exp 107 SOL result)*; against Binance the net
differential is **+6.4% BTC / +7.8% ETH / +6.8% LINK / +5.4% SOL** annualised. The book-level
simulation decomposes it:

| short HL / long Binance | funding leg | basis drift | gross carry | basis vol | Sharpe |
|---|---|---|---|---|---|
| BTC, 36h | +6.7%/yr | **+1.7%/yr** (aligned) | **+8.4%/yr** | 6.6%/yr | ~1.26 |
| LINK, 12h | +8.3%/yr | **−8.6%/yr** (adverse) | ~0 | 11.9%/yr | ~0 |

On BTC the basis *helps* — the short leg profits as the rich perp converges, partly self-hedging
the funding. On LINK an adverse basis drift ate the entire funding leg. Costs are the swing
factor: the one-time 5.6bps round trip amortises to +0.68%/yr at monthly rebalance but **20%/yr
if churned daily** — this is a hold-and-collect book, dead if traded.

**Synthesis.** Carry is the third and cleanest survivor, and the most honest about what it is.
Over any short window the realized P&L is **basis-dominated** (7–12%/yr of basis vol against a
~7%/yr funding signal), so the funding expectation is harvestable only by holding long enough for
the mean-reverting basis to average out — bearing that volatility, and a fat left tail, the whole
time. That tail is the one quantity this thesis could not measure: both captured windows were
benign (max drawdown <20bps), and the cascade that spikes a perp against a short leg is precisely
what kills carry desks. The result therefore takes the same shape as C66: a real risk premium,
per-unit and per-window unstable, positive only as a held and diversified position — and, again,
compensation for bearing a risk rather than payment for a forecast.

Reproduce:
```
python experiments/106_cointegration/cointegration.py --dates 2026-07-15,2026-07-16,2026-07-17,2026-07-18
python experiments/107_funding_carry/funding_carry.py
python experiments/108_funding_book/funding_book.py --dates 2026-07-15,2026-07-16
```

---

## C68 — Options Market Making on Deribit Fails at a Hypothetical Zero Fee (exp 112)

**Experiment:** Eight days of hourly Deribit BTC and ETH options-chain snapshots (2026-08-18..25,
captured for this thesis), decomposing every market trade from the resting maker's side into
entry edge and subsequent gamma-theta and vega P&L, at horizons 60s / 300s / 1800s / 7200s, in
basis points of *underlying* notional. Maker fee set to **zero** — an upper bound, so a negative
result here cannot be rescued by any fee schedule. Deribit's fee cap (12.5% of premium) is
applied. Black-76 is inverted on the venue's own marks rather than on spot.

**Result.** The entry edge is real and small: **+0.9 to +1.9bps** of underlying across the six
runs. It does not survive the hedge. Net of gamma-theta and vega, at zero fees:

| run | span | trades | instruments | entry | 60s | 300s | 1800s | 7200s |
|---|---|---|---|---|---|---|---|---|
| BTC capture | 38.0h | 29,647 | 678 | +1.07 | −1.16 | +0.17 | −2.94 | −3.29 |
| BTC 24h | 23.9h | 4,790 | 347 | +0.91 | −4.18 | −1.72 | −1.20 | −0.86 |
| ETH capture | 37.9h | 15,274 | 654 | +1.85 | +0.56 | −1.62 | −0.77 | −5.34 |
| ETH 24h | 23.7h | 1,520 | 214 | +1.14 | +0.76 | +1.04 | +1.73 | −1.27 |

Signs are unstable across horizon and run, hit rates sit at 0.46–0.50, and the longest horizon —
where a real options maker's inventory actually lives — is negative in every run. Sliced by
moneyness at 300s the picture is the same: ATM −0.00bps on 11,388 trades, OTM put-side −0.20,
OTM call-side −0.04. There is no pocket. **This is the same zero as Part I, reached on a
different asset class and at a fee of zero.**

**Two corrections recorded as method**, both of which flipped a sign before being caught:

1. **Deribit's REST trade history silently truncates.** It returns roughly a quarter of the
   tape, keeping the *most recent* slice — a biased subsample, not a random one, and biased
   toward whatever regime ended the window. The capture runs (29,647 and 15,274 trades) come
   from the websocket feed; the 24h/120h runs from REST are the truncated ones, which is why
   they disagree. Any options study built on that endpoint is studying the last quarter of its
   own window.
2. **Pooling "ATM implied volatility" across strikes and expiries manufactures
   autocorrelation.** The pooled series showed large negative autocorrelation that vanishes
   entirely when computed per instrument: it was a composition artefact of the changing strike
   mix, not a property of volatility (exp 113).

**Contribution:** Extends the thesis's central result to a second asset class and a second
venue type, at the strongest possible fee assumption. Also documents two data-handling traps
specific to options microstructure, either of which is severe enough to produce a false
positive on its own.

---

## C69 — The Patient Exit: Holding Out for a Wider Unwind Earns More Per Round Trip and Loses Overall (exp 118)

**Motivation.** A natural rule that the project had never sampled: quote the bid 1x the reference
half-spread from fair value; when it is hit, place the ask **3x** out and wait, and mirror for a
short. In Avellaneda-Stoikov terms this is a **negative gamma** — A-S skews the reservation price
*against* inventory, pulling the exit side closer to the mid to offload faster, so it pays to
flatten. This rule pays to wait instead. The project's gamma sweeps span 5e-5 to 3.7e4 and are
all positive, so the quadrant was never tested. C16 found LINK's profitable configuration to be a
mean-reversion cycler with ~1,800 inventory sign changes a day, which is the regime where waiting
ought to pay if it ever does.

**Experiment (exp 118).** Exp 111's accounting unchanged and honest by construction — venue tick
grid, post-only, per-fill notional cap, +/-$2,000 inventory cap, average-cost matched-volume P&L,
terminal residual liquidated at the closing touch. Entry fixed at `k_in = 1`; exit swept at
`k_out` in {1, 2, 3, 4}, where **k_out = 1 is the symmetric control**. Two readings of "3x from
the same mid", because they differ: `floating` measures the exit from the current anchor (the
target follows the mid), `anchored` fixes it at the anchor observed when the position opened (the
strategy waits for a price). Anchors mid and micro. Six HL tail books x 5 days = 30 book-days,
plus LINK spot x 5 days.

**Result: it loses, monotonically.** Tail books, mean over 30 book-days, liquidated:

| k_out | mid anchor $/day | micro anchor $/day | fills/day (mid) | round trips/day | mean hold |
|---|---|---|---|---|---|
| **1 (symmetric)** | **+$31.93** | **+$35.39** | 957 | 12.4 | 2.0 h |
| 2 | +$11.70 | +$9.07 | 234 | 2.3 | 2.9 h |
| 3 | −$2.95 | +$3.43 | 115 | 1.1 | 4.4 h |
| 4 | −$9.22 | −$11.34 | 76 | 0.4 | 4.9 h |

The `anchored` variant is worse still, negative at every k_out. On LINK every configuration is
negative; widening reduces the loss only by trading less, which is not an edge.

**But the steelman is where the finding is.** Per *completed* round trip the patient exit earns
**more**, and substantially: micro-anchored at k_out = 4 returns **+$14.67 per round trip against
the symmetric control's +$2.85**, over five times as much, with matched-volume margin of +21.2bps
against +12.6. The rule does what it was supposed to do. It still loses, for two compounding
reasons. It completes **twenty times fewer** round trips (0.4/day against 12.4), because the exit
does not fill, inventory pins at the cap, and the adding side then stops quoting too — C64's
failure mechanism arriving by a different route. And the per-trip figure is **conditioned on
success**: the symmetric control completes a round trip on 29 of 30 book-days, k_out = 4 on only
9. The sixteen-odd book-days where the position never closed contribute no "trip" to the average
and all of the loss.

**The obvious repair fails too.** The rule's failure mode is that the exit never fills, so the
natural fix is a **time stop**: hold out, but cross out at the touch after N seconds rather than
wait indefinitely. Swept at 60s / 300s / 1800s, the stop does exactly what it should to the trip
count and nothing good to the P&L:

| exit, with stop | $/day | bps of notional | round trips/day | of which **time stops** |
|---|---|---|---|---|
| symmetric control | **+$35.39** | +14.15 | 8.6 | — |
| 3x, stop 1800s | +$3.90 | +1.62 | 33.0 | 30.3 |
| 3x, stop 300s | −$6.96 | −0.17 | 124.6 | 121.5 |
| 3x, stop 60s | −$12.50 | −0.24 | 257.0 | **254.7** |

The last column is the whole story: at a 60-second stop, **254 of 257 daily exits are crossings
rather than fills**. The stop restores the trip count by converting the strategy into one that
pays the spread on 98% of its exits — precisely the cost a maker exists to avoid. Margin per unit
of notional collapses to approximately zero. Patience fails because the exit does not fill;
impatience fails because crossing costs the spread; and there is no horizon in between that
recovers the symmetric control.

**Contribution.** Closes the negative-gamma quadrant the project had never sampled, in both its
pure and time-stopped forms, and supplies
the cleanest in-sample instance of the thesis's fifth mirage (C32, maker fill selection) in a new
guise: *evaluating only the round trips that completed*. A per-trip statistic conditioned on the
position having closed is a survivorship statistic, and here it points the opposite way to the
P&L. The user's own description of the rule — that it "slowly stops being market making" — is
confirmed quantitatively: at k_out = 4 the strategy completes 0.4 round trips a day.

---

## C70 — Ladder Quoting Changes Nothing, and a Budget Bug That Looked Like a Clean Negative (exp 119)

**Motivation.** The hypothesis register carried this as an outstanding gap: every simulation in
this thesis posts a **single order per side**, and a real maker ladders. The register's prior was
that it changes nothing, because C29/C30's queue-priority argument applies at each level
independently — a ladder is N single-level quotes, each with its own queue, not a way around one.

**Experiment (exp 119).** Exp 111's accounting unchanged (venue tick grid, post-only, inventory
cap, average-cost matched volume, terminal liquidation). N levels per side at `k0, k0+step, ...`
from the anchor, sized `size_mult^level`; each level snapped to the grid **independently** and
levels colliding after snapping dropped, since the exchange holds one order per price. Inventory
capped across the whole ladder, not per level. `n=1` is exp 111 and is the control. Six HL tail
books x 5 days.

**Result: nothing, and the nothing is well measured.** Pooled over 30 book-days, mid anchor:
control +$15.81/day, best ladder (5 levels) +$17.86. Micro anchor: control +$16.70, best ladder
+$15.68. Paired by book-day and bootstrapped **clustered on the coin**, *every one of the ten
ladder configurations' differences from the control spans zero* — widest +$2.05
[−$6.85, +$10.57], narrowest −$1.35 [−$6.94, +$4.09]. The register's prior is confirmed.

The per-book differences, though not separable from noise at n=5 days, do run in the direction
the mechanism predicts: a ladder needs a **grid** to stand on. Gains concentrate on the fine
grids (CELO, 54.6 ticks/spread: +$14 → +$29; EIGEN: −$11 → +$5) and the one loss is on HMSTR, the
one-tick book, where snapping leaves barely two distinct levels no matter how many are nominally
posted (+$91 → +$81). Mean postable levels against five nominal: **3.57**.

**A bug worth recording as method.** The first implementation applied the per-fill notional
budget to the ladder as a whole, so the first level absorbed it entirely and no deeper level ever
filled. Every ladder configuration then returned results **identical to the control, to the last
decimal** — which reads exactly like a clean, strong negative result, and was instead a
simulator defect. The fix is the economically right comparison anyway: a maker with a fixed risk
limit splits one clip across its levels rather than posting a full clip at each, so the budget is
divided by the postable levels. Identical outputs across a swept parameter are evidence that the
parameter is not wired up, not evidence that it does not matter; the distinction is easy to miss
when the expected answer is "no effect".

**Contribution.** Closes the last of the register's testable outstanding gaps, confirming that
the queue-priority argument is per level and that laddering is not a route around it. Documents a
failure mode of negative results — a sweep that silently does not vary.

---

## C71 — One Cascade Is in the Data, and It Is a +/-7 Sigma Day Whose Sign Depends on Configuration (exp 43)

**Motivation.** Chapter 9 §5 and Chapter 10 §7 both name the cascade tail as the principal
unmeasured quantity in this thesis, and Chapter 10's scope note says the capture covers "a period
with no market-wide stress event". The second claim is true of the *windows the headlines are
computed on*, and false of the data as a whole. Scanning all 320 committed instrument-days for
realised volatility and daily range locates one:

| | LINK daily range | multiple of median |
|---|---|---|
| median, 242 LINK days | 5.21% | 1.0x |
| >2x median | 10.4% | **21 days (8.7%)** |
| >3x median | 15.6% | 6 days (2.5%) |
| >5x median | 26.0% | **1 day (0.4%)** |
| **2025-10-10** | **67.80%** | **13.0x** |

**The headline windows really are calm**, which the scan now establishes rather than assumes: the
Ch4 headline window (Jun 11 – Jul 10 2025) tops out at 2.5x median, the GLFT OOS window at 1.6x,
the April 2026 sweeps at 1.8x. The only window containing the cascade is October 2025, which exp
43 ran and which was never written up as a stress result.

**Result.** The cascade is the largest-magnitude day of its month for both strategies, at seven
standard deviations — **and its sign flips with configuration**:

| | calm days (n=30) | **cascade 2025-10-10** | |
|---|---|---|---|
| A-S, P&L | −$17.79 ± 22.15 | **+$141.26** | **+7.2 sd — best day of the month** |
| A-S, max drawdown | worst −$85.17 | **−$395.40** | 4.6x the worst calm day |
| A-S, adverse fills | 87.4% | 81.3% | 2,086 fills, max inventory 45 |
| GLFT, P&L | +$4.24 ± 52.52 | **−$365.27** | **−7.0 sd — worst day of the month** |
| GLFT, max drawdown | worst −$143.30 | **−$1,023.11** | 7.1x the worst calm day |
| GLFT, adverse fills | 33.3% | 9.0% | 244 fills, max inventory 75 |

The cascade moves A-S's month from −$534 to −$392 (it **rescues** 36% of the month's loss) and
GLFT's month from +$127 to −$238 (it **destroys** a profitable month, 153% of the total).

**Mechanism.** The two strategies meet the cascade from opposite sides of the fill/inventory
trade-off. A-S quotes tight, takes 2,086 fills at 81% adverse, and is run over continuously — but
in a day with a 68% range the reversion between those fills is enormous, and the round trips pay.
GLFT quotes wide, takes 244 fills at only 9% adverse, and those few fills are *directional*: its
inventory reaches 75 against A-S's 45 and the price keeps going. **Being picked off often and
cheaply beat being picked off rarely and expensively.** A low adverse-fill rate was a liability
here, which inverts its usual reading.

**What this settles and what it does not.** It settles that a cascade is not "more of the same" —
it does not simply make a zero-to-negative result more negative, which is the natural expectation.
It is a tail event that dominates the month, in whichever direction the configuration points, and
the thesis's daily-mean-with-interval framing cannot represent it: a 7-sigma day in a 31-day
window is not a draw from the distribution the other 30 days describe.

It does **not** settle the quantity Chapter 9 actually needs. That chapter's exposure is the
*carry*, whose risk is the cross-venue **basis**, and measuring a cascade there requires
simultaneous funding and price data on both venues. The only cross-venue data in this project is
the July-August 2026 capture, whose worst day is unremarkable. The cascade is in the purchased
single-venue history; the carry lives in the captured cross-venue window; the two do not overlap.
So C67's "+8.4%/yr conditional on no cascade" remains conditional on this project's own
captured data. *(Superseded 2026-11-30 by C74: the conclusion drawn here — that the quantity is
"unmeasurable with the data in hand" — was too strong. Both legs of the carry are published at
**daily** resolution back to 2023, which is the resolution a monthly-rebalanced book is marked
at, so the book has now been run over 1,058 days containing this cascade and two more. It
survives them; the risk arrives through the funding rate rather than the basis; and what is
genuinely unmeasurable from daily data is the narrower **intraday liquidation tail**.)*

**Contribution.** Converts the thesis's largest acknowledged gap from an assumption into a
measurement on the half of it that the data can reach, and specifies exactly what data would
reach the other half. Supplies a counter-example to the intuition that stress testing a
negative result can only confirm it.

---

## C72 — The Competition Elasticity Is 1/M, and the Simulated Maker Out-Fills the Busiest Real One on HMSTR (exp 120)

**Motivation.** Every result in this thesis is frozen-tape: the market does not react to our own
orders. The standard remedy is a queue-reactive simulator, which requires *assuming* a reaction
model — whether competitors withdraw when we quote, at what latency, with what probability. None
of those is measured, so the output is a monotone function of the assumptions, and an
acknowledged optimism would be replaced by an unacknowledged parameter choice.

On Hyperliquid it does not have to be assumed. Every trade carries the **`maker_wallet` that was
filled**, so the competitive structure of the book is directly observable, and the entry of a new
maker is a natural experiment for exactly the counterfactual "what if we joined this book".

**Measurement 1: the competition elasticity.** Per book-hour, M = distinct maker wallets filled.
Regressing `log(incumbent fills)` on `log(M)` and `log(total flow)` with book fixed effects, over
**1,057 book-hours across 12 books**:

| incumbent | elasticity to M | 95% CI | elasticity to flow |
|---|---|---|---|
| **median maker's fills** | **−0.913** (se 0.051) | **[−1.014, −0.813]** | +0.68 |
| top maker's fills | −0.522 (se 0.035) | [−0.590, −0.453] | +1.03 |
| top maker's **notional** | −0.078 (se 0.077) | [−0.228, +0.072] | +1.26 |

The median maker's fill rate scales as **1/M to within the measurement error — the interval
contains −1.000 exactly**. This is Grossman-Miller's `1/M` (Ch2 §7), which this thesis has
invoked since Chapter 2 and never measured. Adding a maker to one of these books costs the
typical incumbent proportionally, as the theory requires.

**The dilution is not uniform, and that is the second finding.** The *top* maker is largely
insulated: its fill count falls at half the rate (−0.52), and its **notional does not fall at
all** (−0.08, interval containing zero). Competition arrives and the dominant participant keeps
its volume while the median participant is diluted one-for-one. That is a queue-priority result
obtained from outside the simulator: C29/C30 argued that the rent accrues to whoever is at the
front, and here the front is observably protected from entry while the middle of the book is not.

**Measurement 2: validating the fill model against ground truth.** The project's fill model has
been audited against L2 queue clearing (C20's 41x) but never against *what real makers on the
same book actually achieved*. Comparing exp 103's simulated fills/day with the per-wallet fills
on the same thirty book-days:

| book | simulated / busiest real maker |
|---|---|
| **HMSTR** | **1.58** |
| EIGEN | 1.10 |
| USUAL | 0.98 |
| ZORA | 0.69 |
| CELO | 0.54 |
| VINE | 0.49 |

Median across 30 book-days: **0.82x the busiest real participant, and 108x the median one.**

Two readings, both true. The simulator is modelling an *aggressive, top-decile* maker rather
than a marginal one — which is what the chapter intends, and on four of six books it sits at or
below what a real participant achieved. But **on HMSTR it takes 1.4 to 3.0 times more fills than
the single busiest wallet on the book**, which is not an attainable queue position: that wallet
won its fills against 34-58 competitors and the simulator did not compete for them. HMSTR is also
the largest contributor to C66's premium (+13.36bps), so the qualification lands where it matters
most.

**Contribution.** Replaces the frozen-tape assumption with two measurements where the literature
and this project would both have used a model. Supplies the first direct empirical estimate of
Grossman-Miller's `1/M` in this thesis, finds it holds for the median maker and fails for the
top one, and gives the fill model its first validation against observed per-participant fill
rates — which it passes on four of six books and fails on the one that matters most.

---


---

## C73 — Maker Revenue on BTC Is 591-1,183x the Spread It Is Nominally Earned On (exp 122)

**Question.** Since C30 this project has concluded that positive maker P&L on a competitive lit
book "requires an external subsidy (a top-tier maker rebate), not better information". That
sentence has never been checked. Both of its quantities are obtainable: the subsidy is published
by the exchange, and the deficit it would have to cover is C59's realized half-spread. Put them
in the same units and the claim becomes arithmetic. It also answers the most common objection
this thesis attracts -- that profitable BTC market makers demonstrably exist.

**Method.** (a) The **gross** maker half-spread, live, across the whole Binance USDT spot
cross-section: median quoted spread over 8-12 snapshots per book, 355 books clearing $200k of
24h volume, in bps and in ticks. (b) The **realized** half-spread from exp 93's model-free
markout decomposition on the captured tape (C59), pooled over six book-days, per book per
horizon -- what the maker keeps after adverse selection, which is what a rebate must offset.
(c) The **published** Binance maker rebates and their volume qualification thresholds, recorded
as of 2026-11-30.

**Result 1: BTC's gross spread is economically negligible.** BTC/USDT quotes **one tick wide**,
and one tick is **0.0017 bps**, so the gross maker half-spread is **0.0008 bps per fill** --
against ETH 0.0305, LINK 0.5521 and a long tail reaching 61 bps. BTC sits at the bottom of a
five-order-of-magnitude cross-section. This is C59's small-tick limit stated in money rather
than ticks.

**Result 2: the rebate is three orders of magnitude larger than the spread.**

| | bps | multiple of BTC's entire gross half-spread |
|---|---|---|
| Altcoin LiquidityBoost tier 2 | +1.00 | **1,183x** |
| Spot Maker Program, top tier | +0.80 | 946x |
| USDT-M Futures LP (promo) | +0.60 | 710x |
| USDT-M Futures LP | +0.50 | 591x |
| retail base maker fee | -10.00 | 11,821x against |

**Maker revenue on BTC is not spread revenue.** It is a payment for quoting, and the quoting
earns ~0 on its own terms.

**Result 3: the published rebates cover the measured deficit on three of four books.**

| book | realized @100ms | @1s | @10s | rebate needed | covered? |
|---|---|---|---|---|---|
| BTC | -0.250 | -0.457 | -0.698 | 0.25-0.70 bps | **yes, every horizon** |
| BTC_PERP | -0.218 | -0.380 | -0.501 | 0.22-0.50 bps | **yes, every horizon** |
| LINK_PERP | -0.186 | -0.614 | -0.773 | 0.19-0.77 bps | yes, every horizon |
| LINK | -0.356 | **-1.041** | **-1.368** | 0.36-1.37 bps | only at 100ms |

On BTC the top spot tier clears the one-second deficit with **+0.34 bps per fill to spare**: a
real, positive, rebate-funded market-making business, implied by this thesis's own markouts.
The gate is the qualification -- 30-day volume above **1,000 BTC spot / 3,000 BTC futures**
(~$59M / ~$177M at measurement-time prices), four to five orders of magnitude above every order
size used in this project.

**Result 4 (incidental, and it settles a standing objection): patience makes it worse.** The
realized half-spread is monotonically *more negative* as the horizon lengthens, on all four
books without exception -- BTC -0.250 -> -0.457 -> -0.698 from 100ms to 10s. "Hold longer" is
not an untested escape; it is tested, and it is the wrong direction. The 10s column is the worst
one everywhere.

**Result 5: priced against its own book, and converted to money, the margin is razor-thin.**
Each programme belongs to a different book, so the spot tiers are netted against BTC spot and
the futures tier against BTC perp (`yield_table.py`):

| programme | book | rebate | net @100ms | net @1s | net @10s |
|---|---|---|---|---|---|
| Spot Maker Program, top tier | BTC | +0.80 | +0.550 | **+0.343** | +0.102 |
| Altcoin LiquidityBoost tier 2 | BTC | +1.00 | +0.750 | **+0.543** | +0.302 |
| Altcoin LiquidityBoost tier 1 | BTC | +0.50 | +0.250 | +0.043 | −0.198 |
| USDT-M Futures LP | BTC_PERP | +0.50 | +0.282 | +0.120 | **−0.001** |
| USDT-M Futures LP (promo) | BTC_PERP | +0.60 | +0.382 | +0.220 | +0.099 |

Only the two top tiers clear the deficit with a margin worth the name. **Tier 1 of the altcoin
programme and the standard futures LP rate are breakeven-to-negative past a second** — the
competitive zero reappearing *inside* the subsidy. The futures row is the one worth staring at:
0.5 bps against BTC perp's 10-second adverse selection of 0.501 bps nets **−0.001 bps**. On a
single book at a single horizon that is a coincidence and is reported as one, but the direction
is the Glosten-Milgrom logic applied to the fee schedule — an exchange setting the inducement
near the level that leaves the marginal provider indifferent, and keeping the surplus.

In money, via `$/day = net_bps × 1e-4 × maker_notional/day`:

| | top tier @1s, +0.343 bps |
|---|---|
| per $1M of maker notional/day | **$34.28/day** |
| at the programme's own gate, 1,000 BTC/30d = $1.97M/day | $68/day = **$24,649/yr** |
| at 5% of the live BTC/USDT book ($61M/day) | $2,094/day = $0.76M/yr |
| at 25% of the book ($305M/day) | $10,472/day = $3.82M/yr |
| turnover needed for $10,000/day | **$292M/day = 23.9% of the whole book** |

Without the rebate the same arithmetic runs **−$45.72/day per $1M** at one second. So the
subsidy flips the sign and leaves three and a half cents per $1,000 traded. **The required
turnover is the barrier, not the rebate**: this is Baron et al.'s (2019) concentration result
arriving from the cost side, and C72's insulated top maker arriving from the revenue side, and
it is why the qualification floor pays roughly one salary.

**Caveat, and it runs in the firm's favour.** The deficit used here is exp 93's *book-average*
markout — the representative maker. C72 showed the top maker is insulated from competition, so
a genuine top-tier participant plausibly realises better than −0.457 bps and the margins above
are a conservative floor for them. What that cannot do is change the scale conclusion, because
the rebate itself caps the per-fill revenue at 1 bps.

**Contribution.** Converts the project's standing qualitative claim into a measured identity,
and reframes the headline so it cannot be misread: the competitive zero is a statement about
**the spread**, not about the industry. It says the quoting decision earns nothing, which is
precisely why the revenue must be a fee-schedule term. An exchange does not pay for a service
its providers would supply for free, so the existence of the rebate is itself evidence for the
zero rather than against it. Written into Chapter 6 §9.

Reproduce:
```
python experiments/122_rebate_ledger/rebate_ledger.py --snapshots 12
```

## Future Work

The items below were drafted before the queue-priority verdict (C30) and the zero-profit
equilibrium (C33) became the thesis's central results. They are reframed here against that
finding rather than dropped — some still test it directly, others are superseded by it.

- **Cross-asset generalization of the queue-rent mechanism** (extends C30/C33): C43 covers the
  small-relative-tick end (BTC-PERP, ~0.15bps) and finds it fully arbitraged on the spread axis,
  consistent with C33's "same zero-profit law, enforced through whichever variable is free"
  framing. The open end is the large-relative-tick side: testing another LINK-like asset (similar
  tick-to-price ratio) to see whether queue-axis rent — and the `spot1` skew mechanism (C42) — is
  LINK-specific or general. `data/real` currently has only LINK/BTC (+perps), so this requires a
  new CoinAPI data pull, a separate scoping decision from the LINK-depth robustness items below.
- **BTC cross-asset symmetry for C36**: re-pull BTC perp trade data (the current CoinAPI file
  is mislabeled — byte-identical to the orderbook snapshot) to complete the spot↔perp
  Hayashi-Yoshida check on BTC and confirm C36's "contemporaneous, no third door" result
  generalises beyond LINK.
- **Stressed-regime check on the corrected-engine result** (extends C30/exp 62/C42): the
  honest at-touch baseline is now known to be highly latency/speed-sensitive — −$7.93/day at
  100ms latency/100ms requote (exp 62) vs ≈$0/day, 46.7% days positive at 10ms/50ms (C42).
  Re-run the honest at-touch backtest on high-volatility or crash-period data, at a stated
  latency/requote point. Open question, not assumed: does the queue-priority loss widen,
  narrow, or hold flat under stress, and does that depend on the latency regime?
- **OOS validation for the alpha≈4 optimum (+$56.00/day, 100% days at 10ms/50ms/queue_fraction=0.5)**:
  (a)-(c) of C42's robustness pass are now resolved by C44 — `queue_fraction` is flat over
  `[0.1,0.7]` with a sharp cliff at 0, the spread-rule axis is inert, `spot_alpha≈4` (not 1) is the
  honest-regime optimum, and exp75's per-fill markouts confirm the mechanism is a genuine,
  monotonically-increasing reduction in adverse selection (54-63% -> 31-34% -> ~10% adverse fills
  for alpha=0/1/4). Remaining: (d) out-of-sample validation — a different window (different month,
  or a held-out asset with similar tick-to-price ratio) to check both the +$56.00/day level and the
  alpha≈4 optimum location are not specific to LINK April 2026. **Update:** C51 closes (d) on the
  time axis (182 fresh days Oct 2025 – Mar 2026, +$80.15/day, 99.5% days+, quote-proxy-L2 caveat);
  the held-out-asset axis remains open — C52 shows BTC fails for structural spread-width reasons,
  so a third LINK-like (large-relative-tick) asset is still the missing test.
- **L2 diff-depth validation of `queue_fraction`** (motivated by C42(a) above, now de-prioritized
  by C44's flat-plateau result, but still useful for the absolute fill-rate calibration): buy or capture
  full Binance L2 order-book-update streams (current CoinAPI orderbook files are ~1Hz
  snapshots) for a few days, reconstruct true queue position, and compare against the
  `queue_fraction=0.5` heuristic's implied fill rate — calibrate a correction factor and apply
  it to C42's headline numbers.
- **Largely superseded by C33**: (a) ML-based kappa estimation — C33 shows κ is not a free
  parameter but pinned to σ by zero-profit (`κ_eq ≈ √A/σ_$`), so a better *estimate* of κ
  doesn't relax the binding constraint; (b) multi-level ladder quoting — every level is still
  an inside-spread resting order subject to the same queue-priority rent as the touch, so
  laddering doesn't escape C30's mechanism (whether it changes the *per-level* rent is
  untested and could be a short follow-up, but is not expected to overturn C30).
- **Two small untested threads from `hypotheses.md` §F**: whether a lower perp fee tier makes
  the within-venue taker (exp 55) viable (reasoned "likely no" — 3.6 bps round-trip vs ~1 bps
  edge — but untested), and funding rate as a queue-independent carry return (a different
  strategy class — carry, not market making — so out of scope for this thesis but worth
  flagging).

---

## References

The bibliography lives in **`thesis/references.md`**, grouped by theme, with page numbers
checked against the originals on 2026-11-19. The "Corroborating literature" notes above cite
it by author and year.

Three gaps flagged in an earlier draft are closed there. The incomplete Albers et al.
placeholder resolves to Albers, Cucuringu, Howison & Shestopaloff (2025), arXiv:2502.18625 — a
live trading experiment on the Binance BTC perpetual, the same venue and instrument class as
Part I. Kyle (1985), Easley-Kiefer-O'Hara-Paperman (1996) on PIN, Easley-Lopez de
Prado-O'Hara (2012) on VPIN and Hasbrouck (1995) on information shares are now cited, each
positioned against the result it bears on: C62's wallet-identity estimate against PIN, C63's
lead-lag matrix against information shares, and C33's breakeven ratio against Kyle's lambda.

---

## C74 — The Carry Book Over 1,058 Days and Two Cascades: It Survives Them, and the Risk Is the Funding Rate, Not the Basis (exp 121)

**Question.** C67 priced the cross-venue funding carry on **36 hours** of BTC and 12 of the
others, and C71 concluded that the cascade tail was "unmeasurable with the data in hand" because
the only cascade was in the purchased single-venue history and the only cross-venue data was the
2026 capture. The second claim is false, and the route to showing it is the first claim's own
logic: C67 establishes that this is a **hold-and-collect** book — the 5.6bps round trip amortises
to 0.67%/yr monthly but costs 20.4%/yr churned daily — so the mark that matters is the **daily**
one, and daily cross-venue data is public and long.

**Method.** Short Hyperliquid perp / long Binance perp, equal notional, delta-neutral, monthly
rebalance. `basis_t = log(P_HL,t / P_BN,t)` from **actual daily closes on both venues**
(Hyperliquid `candleSnapshot` 1d reaches 2023-01-01, 1,430 days); funding from Hyperliquid's
hourly `fundingRate` summed per day (short receives) minus Binance's 8h settlements (long pays).
`dPnL_t = funding_t − Δbasis_t`, because short-HL/long-BN gains when the basis narrows. 1,058
days, 2024-01-02 to 2026-11-24, containing **2025-10-10** (13.0x median range, C71) and
**2026-02-05/06** (5.4–6.3x). Block-bootstrap intervals via `hft_market_maker.inference`.

**Result.**

| short HL / long BN | carry/yr | funding | basis | vol/yr | Sharpe | max DD | mean bps/day | 95% CI |
|---|---|---|---|---|---|---|---|---|
| BTC | **+6.80%** | +6.79% | +0.01% | 1.09% | 6.25 | 0.4% | +1.864 | [+1.44, +2.29] |
| ETH | +5.47% | +5.46% | +0.01% | 1.09% | 5.02 | 0.6% | +1.500 | [+1.14, +1.88] |
| SOL | +7.03% | +6.99% | +0.04% | 1.38% | 5.10 | 0.9% | +1.925 | [+1.37, +2.49] |
| LINK | **+8.57%** | +8.56% | +0.01% | 1.58% | 5.43 | 0.6% | +2.348 | [+1.76, +2.93] |

**Three of C67's conclusions are revised.** (1) The funding leg **replicates**: BTC +6.79%/yr
against the capture's +6.7%. A 36-hour window got the contractual cash flow right. (2) C67's
**LINK adverse basis drift of −8.6%/yr was a 12-hour artifact** — over 1,058 days it is
**+0.01%/yr**, and LINK's carry is the *best* of the four rather than ~0. (3) C67's basis
volatility of 6.6–11.9%/yr came from annualising *hourly* marks over 36 hours; at the daily mark
it is **1.09–1.58%/yr**. Both are correct for what they measure; the daily one is the one a
monthly-rebalanced book bears. Hence ratios of 5.0–6.3 rather than 1.26 — and **a Sharpe of six
is a reason for suspicion, not satisfaction**: it is a steady contractual accrual divided by the
volatility of a mark that barely moves, not a risk-adjusted return for a leveraged book.

**The cascades, and the mechanism inversion.** Twelve coin-cascade-days, mixed in sign:

| | 2025-10-10 | 2026-02-05 | 2026-02-06 |
|---|---|---|---|
| BTC | +1.6 bps (+0.3σ) | −0.3 (−0.1σ) | +7.2 (+1.3σ) |
| ETH | −3.3 (−0.6σ) | +1.0 (+0.2σ) | +10.7 (+1.9σ) |
| SOL | **−15.5 (−2.2σ)** | −0.3 (−0.0σ) | −7.2 (−1.0σ) |
| LINK | **+16.4 (+2.0σ)** | −7.8 (−0.9σ) | +11.6 (+1.4σ) |

Worst reading: SOL at −15.5 bps, the **10th-worst of 1,058 days**, about eight days of carry. On
the same event LINK returned **+16.4 bps**, among its best. The daily-close basis moved only −6.4
to +12.1 bps on those days. SOL's loss is almost entirely **funding, at −31.0 bps**: Hyperliquid's
rate went sharply negative and a short perp pays when it does. **That inverts C67's framing —
at the daily mark the cascade risk is the funding rate flipping sign, not the basis blowing out.**

**Two failures, recorded because they bound what is knowable.** (a) The basis was first
reconstructed *hourly* as `premium_HL − premium_BN`, both published back to 2024. Validated
against realised prices where both are observable (`validate_basis.py`, 2,497 hours per coin),
the proxy **fails**: correlation with the actual basis change is **0.08–0.29** and the residual
SD **exceeds** the signal's, because the two premium indices average differently over different
constituents. Rejected. (b) The intraday excursion was bounded from daily extremes as
`log(HL_high/BN_low)` vs `log(HL_low/BN_high)`. **Vacuous** — median width 625–1,164 bps against
a ~5 bps basis — because the venues' extremes are not simultaneous, so it recovers the sum of
their daily ranges.

**Contribution.** Replaces the thesis's largest acknowledged gap with a measurement on three
years and two cascades, revises three quantities of C67 and inverts its risk mechanism, and
narrows what remains to one precisely-stated thing: the **intraday liquidation tail**. A
leveraged book can be auto-deleveraged on an excursion leaving no trace in a daily close, and
auto-deleveraging is what Hyperliquid did on 2025-10-10. No daily series can see it and no bound
from daily data constrains it. The practitioner consequence is sharper, not weaker: size against
a liquidation never observed, not against a 1.1%/yr volatility that has been. Written into
Chapter 9 §6; C71's "unmeasurable with the data in hand" is superseded and marked.

Reproduce:
```
python experiments/121_carry_cascade/fetch.py
python experiments/121_carry_cascade/validate_basis.py    # the rejected proxy
python experiments/121_carry_cascade/carry_cascade.py
python experiments/121_carry_cascade/intraday_bound.py    # the vacuous bound
```

---

## C75 — The Wide Centralised Book Exists: 7 of 359 Binance Spot Books Quote 7-39 True Ticks Wide, and 53% Are One-Tick Books (exp 123)

**Question.** Chapter 2 §8 ended on a prediction it could not test — that signal-conditioned
inside-spread placement should work on a book whose spread is genuinely several *true* ticks wide
— and concluded the test "awaits an asset the dataset does not contain". Chapter 10's limitations
list said the same. Neither claim had been checked against the live market, and the review
close-out supplies the reason it needed checking: half of Chapter 8's "wide" Hyperliquid books
were **one-tick** books, so any screen for a centralised counterpart must rank on spread in
**ticks** and not in basis points.

**Method.** (a) Live screen of the whole Binance USDT spot cross-section: 18 book-ticker
snapshots over ~4 minutes, 359 books clearing $200k of 24h volume, tick from each symbol's
`PRICE_FILTER`, spread recorded in both bps and ticks. Restricted listings are detected by the
**number** of permission groups (tokenised equities carry ~207 against ~223 for crypto on the
same venue) because they fail "retail-accessible" whatever their microstructure. (b) Independent
confirmation from free daily `aggTrades`: within 60s buckets the lowest taker-buy price bounds
the ask and the highest taker-sell bounds the bid, giving a trade-implied spread from a different
vendor path. (c) A full trades-only quote proxy, validated against real quotes.

**Result 1: the HMSTR trap is general, not a Hyperliquid artifact.** **192 of 359 books (53%)
quote under 1.5 ticks.** Chapter 8's finding — that ranking tail books on spread in bps conflates
a coarse grid with wide quoting — is a property of crypto order books at large.

**Result 2: the instrument exists, and is retail-accessible.** Eleven books are wide in *both*
bps and ticks; four are tokenised equities and excluded; **seven are genuine candidates**:

| book | tick | spread | in ticks | min ticks | $vol/day | trades/day | margin |
|---|---|---|---|---|---|---|---|
| GNO | 1.164 bps | 45.41 bps | **39.0** | 37.0 | $0.26M | 6,931 | no |
| GTC | 0.836 | 11.69 | 14.0 | 12.0 | $1.25M | 17,903 | yes |
| GLMR | 1.709 | 20.47 | 12.0 | 9.0 | $0.38M | 8,276 | yes |
| SPK | 0.826 | 9.09 | 11.0 | 7.0 | $0.58M | 15,347 | yes |
| FF | 1.097 | 10.96 | 10.0 | 6.0 | $1.78M | 51,557 | yes |
| EDEN | 2.339 | 18.70 | 8.0 | 7.0 | $0.22M | 3,279 | yes |
| DYDX | 1.415 | 9.90 | 7.0 | 5.0 | $0.27M | 4,964 | yes |
| *BTC (ref)* | *0.002* | *0.0017* | *1.0* | *1.0* | *$1,432M* | *5,685,402* | *yes* |
| *LINK (ref)* | *1.100* | *1.1002* | *1.0* | *1.0* | *$12.1M* | *176,627* | *yes* |

Each has a **fine** tick — 0.8 to 2.3 bps, comparable to LINK's 1.10 — so the width is quoting
behaviour and not grid coarseness. This is C33's two axes separating cleanly for the first time
on a centralised venue.

**Result 3: the width is persistent, and confirmed independently.** GLMR's trade-implied spread
over seven consecutive days: **11.5, 7.0, 11.0, 7.0, 8.0, 9.0, 7.0 ticks** (10.9–17.4 bps),
median 8.0. LINK over the same seven days reads **exactly 1.0 ticks every day**, which is the
control working. GNO reads 11.0 ticks on its one available day against 39.0 live — its width is
real but unstable, and its $0.26M daily volume is the reason.

**Result 4: the free route is validated and rejected, with a criterion.** Binance publishes
trades for every spot book but no quotes (spot `bookTicker` and `bookDepth` both 404), so the
whole test turns on whether quotes can be rebuilt from signed trades. Carrying the last price on
each side gives a touch; measured against real quotes on the purchased tape:

| | real | proxy (carry-forward) | proxy (two-sided) |
|---|---|---|---|
| BTC effective half | +0.184 bps | +0.173 | — |
| BTC realized @5s | −1.010 | **−1.003** | −1.021 |
| BTC realized @30s | −1.151 | **−1.160** | −1.155 |
| BTC zero-crossing | <0.1s | **<0.1s** | <0.1s |
| LINK realized @5s | +0.839 | +3.266 | −0.961 |
| LINK zero-crossing | >60s | >60s | **1–5s** |

On BTC the proxy reproduces the realized half-spread to **0.01 bps** and the crossing exactly. On
LINK the carry-forward version **flatters the maker by up to +2.4 bps** (a stale mid understates
adverse drift), and a two-sided fix overcorrects and invents a crossing at 1–5s where the truth
is beyond 60s. The discriminator is **trade density**: BTC 1.43M trades/day works, LINK 80k does
not, and every candidate above runs **3,279–51,557**. The free route is therefore unusable on
exactly the books it would be needed for, and the gap is a genuine data-collection problem.

**Two self-corrections, recorded because both were nearly reported as findings.** (a) A first
screen sampled for **sixty seconds** and returned eight candidates including CELO, called "the
keystone" because it also sits in Chapter 8's Hyperliquid basket. Re-sampled over four minutes
CELO reads **4.0 ticks** and fails the bar: a short window catches wide moments, not the
prevailing spread, and `spread_persistence.py` exists so that no candidate rests on one window.
(b) Restricted listings were first detected by the presence of permission group `TRD_GRP_017`,
inferred from a truncated print. **BTC carries that group too**, so the test flagged everything
and mislabelled all seven candidates as restricted. The count of groups is the discriminator, not
the presence of one.

**Contribution.** Converts Chapter 2 §8's open prediction from "awaits an asset that does not
exist" to "awaits a tape, on these seven named books", establishes that the one-tick trap is a
general property of crypto order books rather than a feature of Chapter 8's sample, and settles
by measurement whether the free data path can substitute for quotes — it cannot, at the density
that matters, and the criterion is stated. Written into Chapter 2 §8 and Chapter 10 §7.

Reproduce:
```
python experiments/123_centralised_wide/tick_screen.py --snapshots 18
python experiments/123_centralised_wide/validate_proxy.py
python experiments/123_centralised_wide/spread_persistence.py --books GLMRUSDT GNOUSDT LINKUSDT
```
