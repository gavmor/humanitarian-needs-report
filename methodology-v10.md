# Humanitarian treemap — methodology v10

## What v10 is

v10 is a **model change in one dimension**: the deaths dimension becomes
the combined distribution of UCDP organised-violence deaths and ACLED
political-violence deaths, fitted as one span (S4, worked out in
`combined-deaths-distribution-design.md` §§2–5 in
`~/workspace/humanitarian-treemap/`). Gavin overruled the design's S4
withdrawal ("ship it"): the combined distribution is a span across two
different definitions of violence deaths, not an estimate of one
quantity, and the page labels it that way throughout. SLURP v6
(`humanitarian-needs-v2.6.slurp.json`, name `humanitarian-needs-v2`,
version 6, 10,000 trials, seed 1956, rho 0.5), spec `mc-spec-v7.json`,
coefficients `constrained-coeffs-v7.json`. Need is untouched; the IPC
section's numbers are identical to v9 (need trials bit-identical).
Deliverable: `index.html` (the repo page). Generators:
`compute_weighted_v7.py`, `compute_coupling_v7.py`,
`make_ipc_gap_v7.py`, `compute_one_picture_v9.py`,
`build_treemap_v10.py`, driven by `rebuild_all.py`. Verification is
Phase 2's: `verify_page.py` and `number-inventory.md` are updated there,
not here. The SLURP v6 build is recorded in `slurp-v6-build-note.md`.

The v3/v4/v5/v7/v8/v9 background is in `methodology-v3.md` /
`methodology-v4.md` / `methodology-v5.md` / `methodology-v7.md` /
`methodology-v8.md` / `methodology-v9.md` and is not repeated here. This
file is the v10 delta.

## The combination (S4 span)

Each crisis's combined deaths distribution is fitted to **(P10,
min(UCDP low, ACLED)), (P50, UCDP best), (P90, max(UCDP high,
ACLED))**, keeping the existing P05/P95 cross-source anchors, with two
cleanups: Sudan's superseded P05 anchor is dropped (a v2-era ACLED
figure, window/vintage unstated; the documented near-year figure
supersedes it at the low end); Ukraine's P05 anchor is kept (it is the
v1 ACLED toll and the multiplier denominator; the new ~78,000 is
approximate and shifted-window and must never be substituted for it).
Lower-bound ACLED figures enter as span points, not bound constraints
(the bound-constraint form was tested and rejected — it collapses Syria
to a constant 7,692; see the design §2.3). Colombia and Haiti stay
UCDP-only (no ACLED figure exists). Venezuela boat strikes excluded, as
v9 did. South Sudan's Q2-only 927 enters as the P90. The fit machinery
is unchanged: 3-term Lower(0) Metalog by least squares on ln(x) with the
monotone-constrained SLSQP refit where the plain fit is non-monotone.

| Crisis | Combined deaths points (S4) | Fitted P10 / P50 / P90, sampled | Baseline fitted P10 / P50 / P90 (v9) |
|---|---|---|---|
| Sudan | P10 17,000 · P50 75,174 · P90 90,837 (P05 anchor dropped) | 18,311 / 72,255 / 94,879 | 26,074 / 71,334 / 91,858 |
| Yemen | unchanged (1,048 / 1,718 / 2,056) | 1,056 / 1,716 / 2,055 | 1,056 / 1,716 / 2,055 |
| Afghanistan | unchanged (180 / 332 / 870) | 180 / 331 / 852 | 180 / 331 / 852 |
| Syria | P10 3,141 · P50 3,449 · P90 7,692 | 3,058 / 3,566 / 7,758 | 3,148 / 3,450 / 3,758 |
| Myanmar | P10 2,280 · P50 2,317 · P90 13,700 · P95 16,927 (IISS) | 2,077 / 2,726 / 10,727 | 1,900 / 2,327 / 6,475 |
| DR Congo | P10 6,969 · P50 9,172 · P90 29,659 | 6,979 / 9,200 / 29,404 | 7,865 / 9,819 / 29,099 |
| Ukraine | P05 78,350 · P10 78,000 · P50 90,345 · P90 137,336 · P95 140,889 | 79,518 / 91,943 / 129,376 | 81,684 / 93,254 / 129,558 |
| South Sudan | P10 621 · P50 661 · P90 927 | 620 / 661 / 923 | 621 / 660 / 823 |
| Haiti | unchanged (2,311 / 2,448 / 2,587 · P95 5,915 BINUH) | 2,164 / 2,368 / 3,761 | 2,164 / 2,368 / 3,761 |
| Gaza & OPT | P10 13,947 · P50 14,563 · P90 18,350 · P95 20,990 (IISS) | 13,869 / 14,575 / 18,637 | 13,708 / 14,274 / 17,440 |
| Chad | P10 150 · P50 174 · P90 247 | 150 / 175 / 248 | 150 / 174 / 190 |
| Venezuela | P10 2 · P90 239 (2-point fit, k=2) | 2 / 21 / 232 | 2 / 2 / 2 |
| Colombia | unchanged (817 / 986 / 1,193) | 818 / 987 / 1,194 | 818 / 987 / 1,194 |
| Burkina Faso | unchanged (4,370 / 4,441 / 6,319) | 4,275 / 4,551 / 6,237 | 4,275 / 4,551 / 6,237 |

Sampled vs analytic: the table above is sampled (method "lower", as the
page displays). The design §2.2 table is analytic (the Metalog
evaluated at the quantile). The two differ where the fit is steep —
Sudan P10 sampled 18,311 vs analytic 17,149 (+6.8%), Myanmar P90
sampled 10,727 vs analytic 11,044 (−2.9%), Afghanistan P90 sampled 852
vs analytic 870 (−2.0%). That gap is real and expected: the v9 baseline
shows the same behaviour (Sudan analytic P10 24,862 vs sampled 26,074,
+4.9%). The page displays sampled values; where the prose cites an
analytic value (Myanmar's fitted P90 11,044, Venezuela's fitted median
22) it says so. Max deviation from the stated points: Myanmar 19.4%,
Ukraine 6.1%, Sudan 5.1% (cleaned), Syria 3.3%, Gaza 1.9%, South Sudan
0.3%, DR Congo / Chad / Venezuela 0.0%.

## Why this is a span, not an estimate

The two counts measure different things (organised violence vs
political violence) and are never described as disagreeing — the
2026-12-08 framing correction (commit 64bfb97) stands, and the v9
comparison section stands as the record of the difference. The combined
distribution's spread shows how much the count depends on the
definition of violence. Its fitted values are artifacts of the fit, not
measurements: Venezuela's fitted median (21 sampled; 22 analytically)
is an interpolation of the 2-point fit, not a figure either source
states; its fitted P95 (517 sampled; 539 analytically) is an
extrapolation past the ACLED figure. The far tail is the fit's shape,
not data: Venezuela's sampled max is 1,303,805 in 10,000 trials (the
design's draw gave 9.9M — the max of this tail is draw-dependent, not a
stable statistic), P99 3,258, P99.9 76,861; 43 trials (0.43%) above
10,000 deaths; 539 trials (5.4%) below 1 death. No mean and no max is
published anywhere on the page, so nothing displayed breaks — but any
future use of a mean or a max over these trials needs the tail trimmed
or the Venezuela fit changed first.

Every tail value that comes from a lower-bound ACLED figure is a floor,
written "at least": Syria P90 ≥ 7,692, Myanmar P90 ≥ 13,700, Venezuela
P90 ≥ 239, South Sudan P90 ≥ 927, Sudan P10 ≥ 17,000. Two fitted values
sit under their bound and the page says so: Myanmar's fitted P90
(11,044 analytically, 10,727 sampled) understates its bound by 19%
analytic (21.7% sampled); South Sudan's fitted P90 (923 sampled) sits
just under its bound of 927 (0.4%, sampled-vs-analytic noise). Syria's
fitted P90 (7,758 sampled) sits above its bound of 7,692; Sudan's
fitted P10 (18,311 sampled) sits above its floor of 17,000.

## Downstream impact

The multiplier definition is unchanged (denominator 78,350 — which is
now also Ukraine's P05 anchor inside the combined fit). Weighted need,
treemap, one-picture scatter, coupling and quartile table all regenerate
from SLURP v6 through `rebuild_all.py`.

Per-crisis weighted P10 / P50 / P90 (millions), v9 → v10. Need is
untouched, so every movement is deaths-driven:

| Crisis | v9 | v10 | Movement |
|---|---|---|---|
| Sudan | 42.21 / 62.82 / 73.41 | 39.17 / 63.17 / 74.90 | P10 −7.2%, P50 +0.6%, P90 +2.0% |
| Yemen | 22.70 / 23.49 / 23.75 | unchanged | 0% |
| Afghanistan | 22.05 / 22.09 / 22.24 | unchanged | 0% |
| Syria | 16.23 / 16.29 / 16.35 | 16.21 / 16.31 / 17.14 | P50 +0.1%, P90 +4.8% |
| Myanmar | 16.21 / 17.37 / 23.44 | 16.25 / 17.56 / 24.58 | P50 +1.1%, P90 +4.9% |
| DR Congo | 16.15 / 17.53 / 24.51 | 15.99 / 17.41 / 24.60 | P50 −0.7%, P90 +0.4% |
| Ukraine | 22.06 / 23.65 / 28.66 | 21.76 / 23.47 / 28.63 | P50 −0.8%, P10 −1.4% |
| South Sudan | 9.97 / 10.10 / 10.79 | 9.97 / 10.11 / 10.80 | ≤0.1% |
| Haiti | 6.58 / 6.59 / 6.71 | unchanged | 0% |
| Gaza & OPT | 4.23 / 4.26 / 4.40 | 4.24 / 4.27 / 4.46 | P50 +0.2%, P90 +1.4% |
| Chad | 3.97 / 4.06 / 4.51 | unchanged | 0% |
| Venezuela | 7.93 / 12.33 / 18.17 | 7.94 / 12.35 / 18.28 | P50 +0.2%, P90 +0.6% |
| Colombia | 6.89 / 7.10 / 8.19 | unchanged | 0% |
| Burkina Faso | 4.63 / 4.68 / 4.83 | unchanged | 0% |

Totals (median-of-sum across crises): need identical (180.00 / 186.12 /
194.56). Weighted 215.04 / 236.55 / 252.73 → **212.46 / 237.54 /
254.97** (P10 −1.2%, P50 +0.4%, P90 +0.9%). The totals barely move
because the per-crisis movements mostly cancel and the medians barely
move; the one total that moves by more than ~1% is Sudan's weighted P10
(−7.2%: the dropped P05 anchor plus the P10 17,000 span point lowers the
bottom of Sudan's deaths distribution). The boxes sum to 232.7M at their
medians (was 232.4M); the joint weighted total's median is 237.5M.

**Coupling: 9 coupled + 5 need-point.** Spearman is identical to 5
decimal places for all 8 previously coupled crises (rank-preserving
resampling). Venezuela gains a Spearman of **0.4762** (design expected
0.4769; the 0.0007 gap is the fresh-uniform realisation — Venezuela's
deaths uniform is unrecoverable from v5, where its deaths were a
constant, so it was built fresh from the recovered need uniform plus a
fresh normal component). Mean Spearman across the 9 coupled crises
0.4788 (design 0.4789); the Gaussian expectation 0.4826 is unchanged.
Venezuela's quartile gradient is the steepest on the page: need median
Q1→Q4 **10.20 → 14.94M** (+4.74M; design 10.08 → 14.79, +4.71M). Full
row: Q1 10.20 (6.28–14.42), Q2 11.68 (7.87–16.27), Q3 12.88 (9.00–17.99),
Q4 14.94 (10.48–22.02). The gradient is driven by Venezuela's need
spread (7.9–18.2M, the widest in relative terms), not by deaths. The
quartile table's need cells are bit-identical to v9 for the 8 previously
coupled crises; only the deaths-quartile cut-offs move, and Venezuela
gains a row.

**Treemap: no tile moves materially.** Box area is the weighted median,
and weighted medians move by ≤1.1% everywhere; colour is the INFORM
Severity Index, unchanged. What moves is the core/frame geometry:
Sudan core (P10) shrinks 7.2%, Syria frame grows 4.8%, Myanmar frame
grows 4.9%. Ukraine's median multiplier is 2.17 (was 2.19); its P90
stays 2.65.

**One-picture scatter: clouds stretch, markers stay put.** Same fixed
axes (deaths 1–1,000,000, need 3–45M, both log). Median markers move by
the weighted-median changes (≤1.5%). IPC segments are untouched. Each
cloud's horizontal extent: Syria 2,703–4,260 → 2,907–29,746; Myanmar
1,795–43,139 → 1,926–135,869; DR Congo 7,323–510,428 → 5,991–619,321;
Venezuela 2–2 (vertical line) → 0.1–22,137 in the plotted subsample
(full-trial max 1,303,805). Afghanistan, Burkina Faso, Yemen are exactly
unchanged. One subsample caveat: Venezuela's plotted (500-trial) deaths
median is 30.62 against the published full-trial P50 of 21 (+45.8%) —
the median of 500 draws from a steep 2-point log-linear fit is a noisy
draw, not a published number; the marker sits at the centre of the cloud
as drawn, by the builder's standing rule. Its need and weighted
subsample medians are within 5% of the published P50s.

## What v10 changes on the page

- **Treemap legend table:** the deaths column is now "Deaths 2025
  (combined)", the multiplier and weighted columns "Combined ×" /
  "Combined-weighted". The formula line gains one clause: 78,350 "is
  also Ukraine's P05 anchor in the combined deaths fit". The
  ACLED-weighted column is now labelled a counterfactual weighting, not
  a second model. South Sudan's ACLED column now shows 927ᶠ (plotted)
  and its ACLED-weighted column ≥10.14M.
- **One-picture scatter:** the ACLED diamonds are removed — they would
  duplicate the main dimension's own input on the same axis — with their
  legend line and "The diamonds" paragraph. The axis label is now
  "Deaths in 2025, violence (UCDP + ACLED, combined)". The clouds carry
  the width the diamonds used to show.
- **Comparison section, "A second count of deaths":** kept, reframed as
  the record of the difference the combination spans. The grey bar is
  now the combined fitted P10–P90 with the combined median tick, and the
  first table column is the combined fit's P10/median/P90. The ACLED
  column, coverage-class key, ACLED multiplier and ACLED-weighted
  columns stay as the source record, with one added sentence: the
  ACLED-weighted column is the counterfactual weighting if the ACLED
  figure alone were used, not a second model. South Sudan's 927 is
  plotted with a lower-bound arrow and given a multiplier (≥1.0118) and
  ACLED-weighted median (≥10.14M), reversing v9's table-only call — it
  is the combined fit's P90, so it can no longer stay table-only. The
  comparison section's own numbers do not change.
- **Coupling section:** Venezuela is a ninth coupled crisis (Spearman
  0.476, panel a cloud, not a line; quartile row with the steepest
  gradient on the page). The paragraph about the two counts having no
  coupling is deleted, replaced by one sentence noting Venezuela now has
  a coupling row and the section covers the combined deaths distribution
  like any other. No vertical line remains anywhere on the page.
- **"What this chart does not show":** three items rewritten — the
  ACLED-point item becomes the combined-span item (spread shows
  definition-dependence, never disagreement), the no-ACLED-coupling item
  becomes the coupling-covers-the-combined-distribution item, and the
  UCDP-centred item becomes the "deaths means the combined
  distribution, except where stated" item (Colombia and Haiti UCDP-only).
  Footnote 1 gains the v10 paragraph; footnotes 2, 3, 5, 6, 8 and 16 are
  updated to the v10 numbers.
- **Labelling:** the quantity is "violence deaths (UCDP organised
  violence + ACLED political violence, combined)" — bare "deaths" is no
  longer accurate for the combined fit. The v9 wording for the two
  separate counts stays for the comparison section. The title, H1, lede,
  tile detail lines, legend headers and all axis labels carry the
  combined wording.

## Verification

`rebuild_all.py` regenerates `weighted-v7.json`, `coupling-v7.json`,
`ipc-gap-v7.json`, `one-picture-v9.json` and `index.html` in one pass
from SLURP v6 + `mc-spec-v7.json` + `acled-deaths-source.json`; running
it twice reproduces all five outputs byte-for-byte. `verify_page.py`
and `number-inventory.md` are Phase 2's to update (they hard-check v9
strings and the v9 inventory); the new combined numbers are checked
there against SLURP v6 and `weighted-v7.json`. The render check
(`render_check.py`, WeasyPrint) covers the reframed comparison section,
the diamond-free scatter, the Venezuela coupling panel and the widened
legend table.

## Route (ii) — not this build

A uniform self-computed aggregation over ACLED's public files (one
window, one scope, one vintage for all 14 crises) would change the ACLED
inputs to the S4 fits and deserve a fresh fit comparison; the S4 method
would survive that change and the numbers would not. It stays a
separate, gated step.
