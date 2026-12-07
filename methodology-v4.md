# Humanitarian treemap — methodology v4

## What v4 is

v4 is a **data change, not a refit**. One crisis's deaths distribution
changes: Afghanistan's deaths go from the point 332 to the UCDP v26.1
low/best/high 180/332/870 as P10/P50/P90. Everything else — every other
crisis's quantile points, the seed (1956), the trial count (10,000), the
copula rho (0.5), the weighting formula, and the monotone-constrained fit
procedure — is identical to v3. The SLURP is now
`humanitarian-needs-v2.3.slurp.json` (version 3 of the `humanitarian-needs-v2`
model; coherence id
`dedb9b40da3548d33ba964c6eba938392cd53bbbe28d8350325d32f66c2c0348`).

Deliverable: `workspace/goals/humanitarian-needs-treemap/files/humanitarian-treemap.html`
(the user-facing copy; the repo page is `index.html`).
Generator: `build_treemap_v4.py` (reads `weighted-v4.json`, so chart and
simulation cannot drift). Data: `data-v4.csv` — the Afghanistan low/high
(180/870) filled in and the Venezuela note corrected (see below); all other
rows identical to `data-v3.csv`. Spec: `mc-spec-v4.json` (same quantile
points as `mc-spec-v3.json` except Afghanistan deaths).
Coefficients: `constrained-coeffs-v4.json` (only the Afghanistan deaths fit
differs from `constrained-coeffs.json`). Output: `weighted-v4.json`.
Coupling: `coupling-v4.json`, computed by `compute_coupling_v4.py` from the
v2.3 SLURP and checked by `verify_coupling_v4.py`.

The v3 background — why the fits are monotone-constrained, what the refit
cost, the Spearman recovery — is in `methodology-v3.md` and is not repeated
here. This file is the v4 delta.

## The retrieval: UCDP low/high were in the file all along

In v2/v3 the Afghanistan low and high were "NOT RETRIEVED from accessible
mirrors". The deaths dig (`deaths-dig-afg-ven.md`, in the working directory)
went to UCDP's own file — the Country-Year Dataset on Organized Violence
within Country Borders, version 26.1
(`OrganizedViolenceCYDataSet26_1.csv`, downloaded from UCDP) — and found
them, cross-checked against the Nations Inquiry mirror (rows identical) and
a PlainRecord brief for the 332 best estimate:

| Afghanistan 2025, UCDP v26.1 | Best | Low | High |
|---|---:|---:|---:|
| State-based conflict | 306 | 162 | 806 |
| Non-state conflict | 0 | 0 | 0 |
| One-sided violence | 26 | 18 | 64 |
| **Total organised violence** | **332** | **180** | **870** |

Per the model's own convention (mc-spec-notes.md: UCDP low/best/high =
P10/P50/P90), that turns Afghanistan deaths from a point into a 3-point
distribution. No other source was introduced: ACLED's H1 2025 figure (475)
is a broader quantity (gang/criminal violence included) and is not a
like-for-like fourth point, so it stays out of the fit, as the dig argues.

The dig also closed the Venezuela gap — UCDP low/high 0/2 — and the
"NOT RETRIEVED" note in `data-v3.csv` is now obsolete for both countries.
Venezuela still stays a point in the model: the low of 0 cannot go through
a log-Metalog fit at all (ln 0 is undefined), and 0–2 is effectively a
point anyway. `data-v4.csv` records the retrieved 0/2 in the Venezuela
note instead of adding rows the model does not use.

## The fit: no compromise needed

Same procedure as v3 (`monotone-fit-analysis.py:fit_constrained`): 3-term
Lower(0) Metalog, least squares on ln(x), constrained non-decreasing
(SLSQP, M′(y) ≥ 0 on a 0.001 grid), points (0.1, 180), (0.5, 332),
(0.9, 870). The analysis is `afghanistan-range-impact.md` (working
directory); the script is `scratch-afg/afg-range-impact.py`.

The unconstrained 3-term fit is **already monotone** (min scaled derivative
+0.239, zero dip), so constrained = unconstrained, and it hits all three
stated points **exactly** (0.0% deviation at P10/P50/P90). There is no
v3-style price of monotonicity to pay here — nothing was given up at any
point. The 2-term fallback is worse (median +12.4% off the stated 332)
and is not needed anywhere here.

## What changed

### Afghanistan: sampled vs analytic

Need stays constant at 22.0M, so multiplier = 1 + deaths/78,350 and
weighted = 22.0 × multiplier follow the deaths percentiles directly, and
Spearman stays n/a (need constant). The published numbers are the
**sampled** percentiles of the 10,000 stored trials (percentile method
"lower" — the method that reproduces `weighted-v3.json` byte-for-byte
from the v2.2 SLURP; see `compute_weighted_v4.py`), so they sit a hair
off the analytic fit values. That is sampling noise, not a fit error:
the analytic fit hits 180/332/870 exactly.

| Afghanistan | P10 | P50 | P90 |
|---|---:|---:|---:|
| Deaths, analytic (fit) | 180 | 332 | 870 |
| Deaths, sampled (published) | 180 | 331 | 852 |
| Multiplier, sampled | 1.00 | 1.00 | 1.01 |
| Weighted (M), analytic | 22.051 | 22.093 | 22.244 |
| Weighted (M), sampled (published) | 22.05 | 22.09 | 22.24 |

The sampled P50 deaths reads 331 rather than the stated 332 — one death
on 332, Monte Carlo noise on a steep part of the curve (the linear-method
sampled median is 330.6). The box on the chart is labelled with the
sampled median, 331, as in v3 the chart shows the simulation, not the
stated points.

### Totals (joint, medians of the totals, not sums of medians)

| | P10 | P50 | P90 |
|---|---|---|---|
| Need, v3 | 175.99 | 180.89 | 185.84 |
| Need, v4 | 175.99 | 180.89 | 185.84 |
| Weighted, v3 | 209.43 | 230.86 | 245.20 |
| Weighted, v4 | 209.50 | 230.91 | 245.24 |

Totals move **under 0.1% in every cell** (+0.03% / +0.02% / +0.02%).
Need totals are unchanged (no need distribution moved). Boxes sum to
228.0M at their medians in both versions; the joint weighted median is
230.9M in both.

### Coupling: nothing coupled moves

The eight coupled crises' trials are identical to the v2.2 SLURP, so
their Spearman values and conditional rows are identical to
`coupling-v3.json` (mean **0.4792**, Yemen lowest 0.4524, Colombia
highest 0.4965) — `verify_coupling_v4.py` checks this against git HEAD.
Syria, Ukraine, Haiti and Gaza & OPT are likewise byte-identical, and
Venezuela is still the single point (2, 7.9M). Only Afghanistan moves,
from both-points to need-point: its scatter is now a **vertical line**
at need 22.0M (500 plotted trials, deaths 75–10,405 in the subsample;
the full 10,000 run 18–178,760, the metalog's far tail), its deaths
quartiles are Q1 < 238 / median 331 / Q3 ≥ 514, and its conditional row
is flat at 22.00M across all four quartiles. That leaves Venezuela as
the only single point in the section.

## What changed on the page

- Lede: weighted-total P10 209.4M → 209.5M (P50/P90 unchanged at 1dp).
- Legend table, Afghanistan row: deaths 332 (332–332) → 331 (180–852);
  multiplier P90 1.00 → 1.01; weighted 22.1M (22.1–22.1) → 22.1M
  (22.1–22.2). The treemap box is unchanged in size (median 22.09M) and
  still shows no P10 core or P90 frame — the 22.05–22.24M band is too
  narrow to draw at this scale.
- Footnote 1 gains the v4 paragraph (range retrieved, fit needed no
  compromise, weighted now 22.05–22.24M, totals under 0.1%).
- Footnote 12: five vertical lines, Venezuela the only single point.
- "The coupling, shown": Afghanistan's panel is a vertical line at
  22.0M (header "need is a point · 500 plotted trials"); the intro and
  method note name the v2.3 SLURP and `coupling-v4.json` and state that
  Venezuela is the only single point left.
- Sources: `data-v4.csv`, `mc-spec-v4.json`, `weighted-v4.json`;
  supersedes the 7 December v3 chart.
- Everything else on the page is unchanged — the other thirteen crises'
  panels, rows and boxes are byte-identical to v3.

## What v4 does not change

- No new crises, no new judgement calls. rho stays 0.5 (no source
  estimates the need–deaths correlation). The denominator stays 78,350
  (v1's ACLED Ukraine toll). Venezuela stays a point (see above).
- The sipkit kernel was not modified: the constraint was applied in the
  analysis (numpy/SLSQP) and the SLURP rebuilt from the constrained
  coefficients, as in v3.
