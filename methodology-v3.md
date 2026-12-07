# Humanitarian treemap — methodology v3

## What v3 is

v3 is a **refit, not new data**. Every quantile point, the seed (1956), the
trial count (10,000), the copula rho (0.5) and the weighting formula are
identical to v2. The only thing that changed is how the metalog coefficients
are fitted — because the v2 fits turned out to be non-monotone, and that
broke the one thing the simulation was built to do: couple need and deaths
per crisis.

Deliverable: `workspace/goals/humanitarian-needs-treemap/files/humanitarian-treemap.html`
(the user-facing copy; the repo page is `index.html`).
Generator: `build_treemap_v3.py` (reads `weighted-v3.json`, so chart and
simulation cannot drift). Data: `data-v3.csv` — byte-identical to
`data-v2.csv`; the data did not change. Spec: `mc-spec-v3.json` (same
quantile points as `mc-spec-v2.json`; only the fit procedure changed).
Output: `weighted-v3.json`. The SLURP now stores the constrained run:
`humanitarian-needs-v2.2.slurp.json` (supersedes the v2 SLURP on remote
main; the v1 SLURP, `~/workspace/humanitarian-treemap/humanitarian-needs-v2.slurp.json`,
is untouched).

## The problem found in the v2 fits

A metalog quantile function must be non-decreasing in y — that is what
makes it a quantile function. The v2 fits were unconstrained least
squares, and **13 of the 20 fitted distributions dip**:

- **Deaths (5 of 12 dip):** Myanmar (worst drop 9,620), Gaza (2,846),
  DR Congo (2,726), Haiti (2,212), Burkina Faso (683). Monotone already:
  Sudan, Yemen, Syria, Ukraine, South Sudan, Chad, Colombia deaths (plus
  the two constant deaths fits, Afghanistan 332 and Venezuela 2).
- **Need (all 8 fitted need distributions dip):** Sudan (2.4), Yemen
  (3.0), Myanmar (1.3), DR Congo (2.1), Chad (0.3), Colombia (0.7),
  Burkina Faso (0.1), South Sudan (<0.05, a rounding-level wiggle).

The need dips are small in absolute terms but wide enough in y to
scramble ranks — which is why Sudan's sampled Spearman was 0.34 even
though its deaths fit is monotone. A dipping fit has no well-defined
inverse, so a uniform drawn at y does not come back as the y-th
percentile of the sampled values: the published P10 is the 10th
percentile of the *scrambled* values, while M(0.10) is just the curve
value at y = 0.10. That is why analytic M(y) diverges from the published
percentiles by up to 35% at the dipping distributions (Myanmar deaths
P10: analytic 2,367 vs published 1,750) while agreeing within ~5% at the
monotone ones. The divergence is diagnostic of the dip, not of the
analysis code.

The visible symptom: the sampled need–deaths Spearman correlation was
**mean 0.341 across the 8 coupled crises** (Myanmar 0.25, DR Congo 0.34,
Sudan 0.34) against the **0.4826** the Gaussian copula at rho 0.5
implies. The coupling the chart is built on was mostly not there.

## The refit

Same procedure, one constraint added. 3-term Lower(0) Metalog, least
squares on ln(x) on the Keelin basis (g1 = 1, g2 = logit(y),
g3 = (y − 1/2)·logit(y)), term count min(3, number of points) — exactly
as `fit_from_quantiles` does — **subject to M′(y) ≥ 0 on a 0.001 grid**,
solved with SLSQP (analytic objective and constraint Jacobians). The
derivative is linear in the coefficients, so the constraint is a set of
linear inequalities; scaled by y(1−y) it reads a2 + a3·h(y) ≥ 0 with h
bounded. Non-decreasing, not strictly increasing — the need data has
flat tops (Sudan 33.7 at P50 and P90). Every constrained fit was verified
on a 0.0001 grid: min scaled derivative ≥ −0.00005, worst dip < 0.00005
in value units. Monotone to the resolution of the check.

Coefficients: `constrained-coeffs.json`. The full analysis (method,
validation gate, per-distribution numbers, Spearman recovery, cost):
`monotone-fit-impact.md` (+ `monotone-fit-impact.csv`,
`monotone-fit-analysis.py`, `monotone-fit-summary.json`) in the working
directory.

The refit was validated as a **paired comparison**: the same fresh
uniforms (`default_rng(1956)`, numpy — the HDR stream was not re-used,
because the saved SLURP holds transformed trials, not uniforms, and the
dipping fits have no well-defined inverse) drive the unconstrained and
constrained arms, so every delta below isolates the fit effect. The
baseline gate reproduces the published v2 numbers (worst deviation
2.66%, Sudan deaths P10 — Monte Carlo noise on a steep part of the
curve; most cells within 1%; totals within 0.2%).

## What changed

### Spearman recovers fully

| Crisis | Unconstrained | Constrained (analysis arm) |
|---|---|---|
| Sudan | 0.3412 | 0.4937 |
| Yemen | 0.3341 | 0.4842 |
| Myanmar | 0.2529 | 0.4825 |
| DR Congo | 0.3374 | 0.4895 |
| South Sudan | 0.4392 | 0.4766 |
| Chad | 0.3467 | 0.4800 |
| Colombia | 0.3543 | 0.4876 |
| Burkina Faso | 0.3225 | 0.4762 |
| **Mean** | **0.3410** | **0.4838** |

Gaussian expectation at rho 0.5 is 0.4826; sampling noise is ~±0.01.
Every constrained value is within noise of it. The SLURP's own
constrained run gives mean **0.4792**. South Sudan was already 0.44
unconstrained — its need dip is a rounding-level wiggle, so it had the
least rank scrambling to undo.

### Published percentiles: the largest movers

Distributions that were already monotone show exactly 0.00% — the
constrained fit is identical to the unconstrained one, as it should be.
The movers are exactly the dipping distributions. (SLURP values; the
analysis arm ran slightly lower — Myanmar deaths P10 +6.9% / P50 +4.1%
there vs +8.5% / +7.2% in the SLURP — Monte Carlo noise between the HDR
and numpy uniform streams, within the 2.73% SLURP-vs-CSV band; expected,
not a discrepancy.)

| Crisis | Deaths P10 | Deaths P50 | Deaths P90 |
|---|---|---|---|
| Myanmar | 1,750 → 1,900 (**+8.5%**) | 2,171 → 2,327 (**+7.2%**) | 6,207 → 6,475 (**+4.3%**) |
| DR Congo | 7,932 → 7,865 (−0.8%) | 9,365 → 9,819 (**+4.9%**) | 29,396 → 29,099 (−1.0%) |
| Haiti | 2,105 → 2,164 (**+2.8%**) | 2,312 → 2,368 (**+2.4%**) | 3,694 → 3,761 (**+1.8%**) |
| Gaza & OPT | 13,661 → 13,708 (+0.3%) | 14,170 → 14,274 (+0.7%) | 17,334 → 17,440 (+0.6%) |
| Burkina Faso | 4,277 → 4,275 (−0.0%) | 4,502 → 4,551 (+1.1%) | 6,257 → 6,237 (−0.3%) |

Everything else in deaths is unchanged. Need moves at most ±0.8%
(largest: Yemen P50 −0.79%, Myanmar P50 +0.67%). Weighted areas move
at most ±1.6% (largest: DR Congo P50 +1.56%, Myanmar P50 +1.06%).
Myanmar's median weighted area is 16.9M → 17.1M.

### Totals (joint, medians of the totals, not sums of medians)

| | P10 | P50 | P90 |
|---|---|---|---|
| Need, v2 | 175.78 | 180.95 | 186.12 |
| Need, v3 | 175.99 | 180.89 | 185.84 |
| Weighted, v2 | 209.34 | 230.98 | 245.55 |
| Weighted, v3 | 209.43 | 230.86 | 245.20 |

Totals move **under 0.2% in every cell**. Boxes sum to 228.0M at their
medians in both versions (227.95 → 227.98); the joint weighted median is
231.0M → 230.9M. Sudan's fitted median is unchanged at 71,334; Ukraine's
multiplier is still 2.19.

## The cost: deviation from the stated points

The constraint is not free: where the unconstrained fit interpolated or
nearly interpolated the stated points, the constrained fit has to give
some of them up.

- **Myanmar deaths** (stated P10 2,280 / P50 2,317 / P90 3,322 /
  P95 16,927): +3.8% / −20.4% / +89.4% / −36.2% → −16.7% / +0.9% /
  +99.2% / −40.3%. The constraint trades the tails for the median: the
  median goes from −20% to +1%, while P10 worsens to −17% and P90 to
  +99%. The +99% looks alarming but the unconstrained fit was already
  +89% there; the constraint adds ~10 points, it does not create the
  problem. The problem is the stated P90→P95 jump (3,322 → 16,927):
  no smooth monotone curve can honour both.
- **Haiti deaths** (stated 2,448 / 2,448 / 2,587 / 5,915): +2.1% /
  −11.7% / +41.9% / −21.8% → −6.3% / −3.1% / +44.7% / −23.8%. Same
  pattern: the median improves a lot, P90 worsens slightly. The stated
  P90→P95 jump (2,587 → 5,915) is the same shape as Myanmar's.
- **Gaza deaths** (stated 14,563 / 14,563 / 15,244 / 20,990): +0.8% /
  −4.6% / +14.1% / −8.8% → −1.7% / −2.0% / +14.7% / −9.5%. Barely
  changes.
- **DR Congo deaths** (stated 8,305 / 9,172 / 29,659): 0.0% / 0.0% /
  0.0% → −5.3% / +6.8% / −1.1%. The unconstrained fit interpolated
  exactly (3 points, 3 terms), so this is the cleanest measure of the
  price of monotonicity: up to 6.8% against a stated point.
- Sudan deaths: 19.0% max deviation, unchanged by the constraint
  (already monotone) — that is the pre-existing smoothing cost the
  methodology already documents (fitted P10 26,074 vs stated 20,890).

**2-term reference.** Every 2-term fit is monotone (a2 > 0 in all
cases), but on the median it is worse than the 3-term constrained fit
wherever it matters: Myanmar P50 3,311 vs stated 2,317 (+43%,
constrained 3-term: +0.9%); Haiti P50 2,760 vs 2,448 (+13%,
constrained: −3.1%); Gaza P50 15,255 vs 14,563 (+4.8%, constrained:
−2.0%); DR Congo P50 13,122 vs 9,172 (+43%, constrained: +6.8%). No
distribution needs the 2-term fallback; the 3-term constrained fit
dominates it. (Full 2-term P10/P50/P90 in the CSV.)

## What changed on the page

- Footnote 1 gains the refit paragraph (dips found, monotone-constrained
  refit, Spearman recovery, largest movers) and Myanmar's fitted P90
  deaths 6,207 → 6,475.
- Footnote 2: Myanmar's median weighted area 16.9M → 17.1M.
- Footnote 8: joint weighted median 231.0M → 230.9M.
- Built date 3 December 2026 → 7 December 2026; supersedes the 3
  December v2 chart. Everything else on the page is unchanged — the
  data, the sources and the other footnotes are the same as v2.

## The coupling, shown (Phase 3)

The v3 refit restores the coupling; this section draws it. A new
"The coupling, shown" section on the page, built by `build_treemap_v3.py`
from `coupling-v3.json`, which `compute_coupling.py` computes from the
10,000 stored trials in `humanitarian-needs-v2.2.slurp.json` — never from
quantile summaries. `verify_coupling.py` recomputes every displayed number
from the SLURP and checks it against the JSON and the page; it passes.

Three displays, all for the 8 coupled crises (both deaths and need vary):

- **Scatters, one panel per crisis.** Deaths on a log scale against need,
  every 20th trial — 500 of the 10,000 per crisis, as stored. The dark dots
  joined by a line are the median deaths and median need within each deaths
  quartile, computed from all 10,000 trials, running left to right Q1 to Q4.
  Axes span the 500 plotted points.
- **Sampled Spearman(deaths, need) per crisis.** Mean **0.4792** over the 8
  (Yemen lowest 0.4524, Colombia highest 0.4965) against the 0.4826 the
  Gaussian copula at rho 0.5 implies; sampling noise ~±0.01. Every value is
  within noise of the expectation.
- **Need given deaths: P10 / median / P90 of need in each deaths quartile.**
  Quartiles are quarters of the 10,000 deaths trials, ranked (2,500 each).
  The median need rises across quartiles in all eight crises (top-minus-bottom
  median: Yemen +2.33M, Sudan +1.82M, Myanmar +1.78M, DR Congo +1.77M,
  Colombia +0.59M, South Sudan +0.37M, Chad +0.24M, Burkina Faso +0.05M),
  and the P90 rises more steeply than the median — the coupling lifts the top
  of the need distribution most, while the P10 barely moves (Myanmar's need
  P90 goes 17.44M → 22.41M from the bottom to the top deaths quartile;
  DR Congo's 16.18M → 20.74M).

Six crises have no coupling to show: Syria, Ukraine, Haiti and Gaza & OPT
have a single published need figure (a point, not a distribution), and
Afghanistan and Venezuela have both need and deaths as points. Page footnote
12 records this; footnote 8 points at the section.

## What v3 does not change

- No new data, no new crises, no new judgement calls. rho stays 0.5
  (no source estimates the need–deaths correlation). The denominator
  stays 78,350 (v1's ACLED Ukraine toll). Myanmar is still UCDP as
  central estimate with ACLED/IISS in the upper tail, and the footnote
  still says a unimodal metalog cannot represent the two-cluster reality.
- The sipkit kernel was not modified for this refit: the constraint was
  applied in the analysis (numpy/SLSQP) and the SLURP rebuilt from the
  constrained coefficients. Whether `fit_from_quantiles` should gain a
  monotone option upstream is an open question for the sipkit work, not
  decided here.
