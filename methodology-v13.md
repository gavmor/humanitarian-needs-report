# Humanitarian treemap — methodology v13

## What v13 is

v13 fits **Haiti's, Gaza & OPT's and Afghanistan's need as
cross-vintage spreads**, joining Syria's v12 spread — four
cross-vintage crises in all. Gavin chose "Fit Haiti, Gaza and
Afghanistan too" (2026-12-18), extending Syria's deliberate
relaxation of the same-vintage rule. Research
(`need-points-four-research.md`, 2026-12-18) found no Syria trap in
the three: every current figure is a genuine 2026-vintage estimate,
not a 2025 carryforward, and no same-vintage second estimate exists
for any of them — cross-vintage is the only route, as with Syria.
Each spread therefore reads partly as change over time or
redefinition, not pure uncertainty about 2026 need, and that is
stated wherever a spread is introduced or tabulated (see Labelling
below), not buried.

- **Haiti** (most defensible): stated quantiles (P10, 6.0M), (P50,
  6.4M), (P90, 6.4M). 6.4M is the HNRP 2026 estimate (exact
  6,414,193), 6.0M the HNRP 2025 figure (exact 5,986,456). The
  +7.1% step is measured deterioration (IDPs doubled Sep 2024 →
  Oct 2025; severity phases 4+5 rose 1.50M → 2.10M), not rescoping.
  The stated median is OCHA's current estimate; the fitted median
  (6.36M) sits slightly below it, and the spread reaches down to
  last year's figure.
- **Gaza & OPT** (saturation caveat, load-bearing): (P10, 3.3M),
  (P50, 3.6M), (P90, 3.6M). 3.6M is the Flash Appeal 2026 figure
  (3.62M = Gaza 2.10M + West Bank 1.52M), 3.3M the Flash Appeal
  2025 figure (Gaza 2.1M + West Bank 1.2M). The whole step is a
  West Bank reassessment (1.2M → 1.52M) while Gaza sits at its
  whole population, 2.1M, in both — Gaza is saturated and cannot
  rise, so the spread does not measure uncertainty about Gaza,
  where true uncertainty is far wider than the fitted width and is
  not represented in PiN. Without the saturation sentence the
  narrow spread would falsely imply Gaza need is well-measured, so
  the sentence appears wherever the spread is introduced.
- **Afghanistan** (Syria-analogous): (P10, 21.9M), (P50, 22.9M),
  (P90, 22.9M). 21.9M is the HNRP 2026 estimate (exact
  21,889,283) under a sharpened, shock-based scope, 22.9M the HNRP
  2025 figure (exact 22,887,726) under the broader scope. The
  −4.4% fall is rescoping, not improvement, so — as with Syria —
  the fitted median (22.80M) sits on the older, broader count,
  above OCHA's current estimate, and the spread reads partly as
  redefinition. Fitting the pair also moves the model off its
  rounded 22.0 point (the published figure is 21.9M).
- **Ukraine stays the sole need-point** (10.8M, exact 10,849,697,
  HNRP 2026), deliberately not fitted: its 2025 figure was 12.7M
  (exact 12,708,866) and the −14.6% step is mostly redefinition
  (the count now starts at severity 3, dropping severity 2; OCHA
  says the decrease does not signal an improvement in conditions),
  so the same construction would put the median ~17% above OCHA's
  current estimate, on a superseded definition, for the crisis
  with the page's highest multiplier. The page says so wherever
  Ukraine's point is introduced, or it would read as an oversight
  — and as certainty, which it is not.

Everything else stands: Syria's v12 cross-vintage spread, the v10
combined deaths distribution (span across UCDP organised violence
+ ACLED political violence, never disagreement), the v11 critique
incorporation (span framing, "Using the spread", IPC gap ahead of
the coupling), seed 1956, 10,000 trials, rho 0.5, denominator
78,350.

## The explainer rework

The legend "How to read it" is reworked (Gavin's direction; no
separate box). It previously led with the mechanics ("Area —
median weighted area. Inner core — P10 area. Dashed frame — P90
area…"). It now leads with the layperson question — why a
distribution, don't we know concrete numbers? — in plain
language, then the mechanics: nobody counted everyone; people in
need is an estimate from surveys, assessments and judgement where
counting everyone is impossible; deaths are counted differently
by different organisations (organised violence in one count,
broader political violence in another) and partial counts are
floors, not totals; headline figures look concrete because
agencies publish one planning figure and that precision is
presentational; revisions and second counters show how much the
number can move; the distribution is a middle figure (the median)
with lower and upper ends (P10 and P90) drawn around it instead
of pretending the middle is exact; planning to the middle alone
leaves the upper end uncovered; a narrow spread is not proof a
crisis is well measured (Gaza's whole-population saturation,
Ukraine's single-figure line); a line or point means only one
figure exists to draw, not certainty. Median/P10/P90 are defined
plainly on first use. The rework adds no new numbers — every
figure in it was already displayed — and the one-picture "Each
crisis is a cloud, not a dot" note stays the scatter's own, with
a clause pointing back to the legend rather than duplicating it.
The PNG-export legend labels carry the same plain definitions
("middle (median)", "lower end (P10)", "upper end (P90)").

## The fit and the run

- **Spec `mc-spec-v9.json`** (from v8): only three needs changed,
  each from a point to `need_quantiles` with the lower figure at
  P10 and the higher at P50/P90 (the Yemen/Syria pattern): Haiti
  6.4 → (0.1, 6.0), (0.5, 6.4), (0.9, 6.4); Gaza & OPT 3.6 →
  (0.1, 3.3), (0.5, 3.6), (0.9, 3.6); Afghanistan 22.0 → (0.1,
  21.9), (0.5, 22.9), (0.9, 22.9). `fits.note` states the four
  cross-vintage crises, Ukraine as sole point and why, and the
  per-crisis provenance/caveats including Gaza saturation.
- **Coefficients `constrained-coeffs-v9.json`** (27 fits, same
  machinery as v8): the only new fits are Haiti/need
  (a = [1.850056, 0.015634, −0.026063]), Gaza & OPT/need
  (a = [1.272518, 0.021077, −0.035138]) and Afghanistan/need
  (a = [3.126819, 0.010816, −0.018031]); every other fit
  reproduces v8 coefficient-for-coefficient (worst deviation
  0.00e+00). Analytic fitted P10/P50/P90 against stated:
  Haiti/need 6.0062/6.3602/6.4334 vs 6.0/6.4/6.4
  (+0.10%/−0.62%/+0.52%); Gaza & OPT/need 3.3046/3.5698/3.6253 vs
  3.3/3.6/3.6 (+0.14%/−0.84%/+0.70%); Afghanistan/need
  21.9158/22.8013/22.9826 vs 21.9/22.9/22.9
  (+0.07%/−0.43%/+0.36%) — the constrained fit does not pass
  exactly through the stated points, as with Yemen/need and
  Syria/need.
- **SLURP `humanitarian-needs-v2.8.slurp.json`** (SLURP v8, 56
  stored SIPs, 10,000 trials, one shared coherence id
  `5ebf9ace05e4c182c3626abf0effff986673c2cb190a735da8a3303303a3069d`
  as persisted in the file, content hash
  `8c3509d7818af9f3644eec972eab041af98b07f9e695dedcdf60e80e6d621f4d`).
  Strict reload OK. Build record: `slurp-v8-build-note.md`. The
  SLURP is an input to the page build, never regenerated there
  (a fresh coherence id on every run, by design).
- **Page data**: `weighted-v9.json`, `coupling-v9.json`,
  `ipc-gap-v9.json`, `one-picture-v11.json`, regenerated by
  `compute_weighted_v9.py`, `compute_coupling_v9.py`,
  `make_ipc_gap_v9.py`, `compute_one_picture_v11.py`;
  `build_treemap_v13.py` builds `index.html`; `rebuild_all.py` is
  the single entry point.

## What moves, and what does not

- **Bit-identity**: every SIP except the three changed crises'
  twelve (Haiti, Gaza & OPT, Afghanistan ×
  deaths/need/multiplier/weighted) is trial-for-trial identical
  to SLURP v7 (max abs deviation 0.000e+00 across the other 44
  SIPs). Everything except the three crises and the totals is
  bit-identical to v12.
- **Haiti need**: sampled P10/P50/P90 6.01/6.36/6.43M (v12: point
  6.4M). **Weighted**: 6.19/6.57/6.72M (v12: 6.58/6.59/6.71M);
  median −0.03M. Its tile gains an inner core.
- **Gaza & OPT need**: sampled 3.31/3.57/3.63M (v12: point 3.6M).
  **Weighted**: 3.91/4.24/4.46M (v12: 4.24/4.27/4.46M); median
  −0.03M. Its tile gains an inner core; its ACLED-weighted median
  moves ~4.44M → ~4.41M (need median × the same multiplier).
- **Afghanistan need**: sampled 21.92/22.80/22.98M (v12: point
  22.0M). The median sits ~0.90M above OCHA's current 2026
  estimate (21.9M), on the older, broader count — the stated
  consequence, as with Syria. **Weighted**: 21.99/22.91/23.20M
  (v12: 22.05/22.09/22.24M); median +0.82M. Its tile gains an
  inner core; its ACLED-weighted median moves ≥22.13M → ≥22.94M.
- **Deaths** (all three): same marginals, new realisations — as
  coupled crises the deaths uniforms are copula-mixed instead of
  the raw HDR uniforms. Sampled P10/P50/P90: Haiti
  2,164/2,371/3,758 (v12: 2,164/2,368/3,761); Gaza & OPT
  13,869/14,582/18,740 (v12: 13,869/14,575/18,637); Afghanistan
  181/328/883 (v12: 180/331/852). Monte Carlo noise on the same
  fits; coefficients bit-identical to v8.
- **Coupling**: Haiti gains a Spearman of 0.4742, Gaza & OPT
  0.4906, Afghanistan 0.4998; thirteen crises are coupled, Ukraine
  alone remains need-point, one horizontal line remains. The ten
  previously coupled crises' Spearman values are identical to
  v12. Mean across the thirteen: 0.4820 (min Yemen 0.4524, max
  Afghanistan 0.4998). Need-given-deaths rows rise 6.22M → 6.42M
  (Haiti, across measured deterioration), 3.46M → 3.62M (Gaza &
  OPT, across a West Bank reassessment — not uncertainty about
  Gaza) and 22.45M → 22.96M (Afghanistan, across a range whose top
  end is the older, broader count).
- **Totals**: need 180.94/187.13/195.64M (v12:
  180.55/186.75/195.24M); weighted 213.47/238.55/256.16M (v12:
  213.19/238.16/255.81M). Afghanistan's median rise dominates;
  Haiti's and Gaza & OPT's fitted medians sit slightly below
  their old points. Boxes sum to 234.3M at their medians; joint
  weighted median 238.6M.
- **IPC**: Afghanistan and Haiti are in the seven-crisis IPC set;
  Gaza & OPT stays `no_gap` (Gaza-only IPC vs OPT-wide PiN). IPC
  numbers move. Afghanistan gap 4.52/5.40/5.58M (v12: 4.60M flat,
  both points), P(IPC > PiN) still 0.00% — the median gap rises
  because the need median sits on the older count, not because
  IPC moved. Haiti gap 0.19/0.54/0.61M (v12: 0.58M flat),
  P(IPC > PiN) 0.00% → 3.73% — a new page-visible fact, read
  honestly: neither stated figure crosses (6.0M and 6.4M both sit
  above the 5.82M IPC point, and the gap's P10 is positive); the
  crossing lives in the fitted lower tail below P10, where the
  metalog extrapolates past the stated points (sampled PiN min
  4.95M). It is a fact about the fitted tail's shape, not a claim
  that either vintage puts food insecurity above need. Summed gap
  16.63/19.86/25.76M (v12: 16.24/19.33/25.25M), sum of medians
  19.54M (v12: 18.77M), P(total gap < 0) still 0. The vendored
  cross-check list shrinks to DR Congo and South Sudan, the only
  IPC crises still bit-identical to the vendored experiment.

## Labelling

Wherever a cross-vintage spread is introduced or tabulated, the
page says it is cross-vintage, what each end is, and what the
spread does and does not measure; Syria's v12 substance is kept,
generalised from Syria-only to four crises, and every Syria-only
claim ("No other crisis is fitted cross-vintage") is deleted:

- **Legend aside**, the generalised paragraph after "Using the
  spread": "Four need spreads are cross-vintage. Syria's,
  Haiti's, Gaza & OPT's and Afghanistan's in-need figures are each
  fitted to two vintages, deliberately relaxing the same-vintage
  rule this page otherwise keeps, so each spread reads partly as
  change over time or redefinition, not pure uncertainty about
  2026 need. Syria's is fitted to 15.6M at P10 and 16.5M at
  P50/P90: 15.6M is OCHA's HNRP 2026 estimate (2 April 2026), the
  first actual 2026 figure, while 16.5M is the 2025 planning
  figure carried into GHO 2026 as a placeholder while the 2026
  plan was unfinished, so its fitted median (~16.4M) sits on the
  older, higher figure, above OCHA's current 2026 estimate.
  Haiti's need spread is cross-vintage: 6.4M is the 2026 HNRP
  estimate, 6.0M the 2025 figure; the spread spans a year of
  measured deterioration, not uncertainty about the 2026 count
  alone, and its median stays near the current estimate. Gaza &
  OPT's need spread is cross-vintage: 3.6M is the 2026 Flash
  Appeal figure, 3.3M the 2025 figure; the whole step is a West
  Bank reassessment (1.2M → 1.52M) while Gaza sits at its whole
  population, 2.1M, in both — the spread does not measure
  uncertainty about Gaza. Afghanistan's need spread is
  cross-vintage: 21.9M is the 2026 HNRP estimate under a
  sharpened, shock-based scope, 22.9M the 2025 figure under the
  broader scope; the median sits on the older, broader count, and
  the spread reads partly as redefinition, not uncertainty.
  Ukraine is now the only crisis whose need is a single published
  figure, at 10.8M: its 2025 figure was 12.7M, but the −14.6%
  step is mostly rescoping — the count now starts at severity 3,
  dropping severity 2, and OCHA says the decrease does not signal
  an improvement — so fitting the pair would put the median about
  17% above the current estimate, on a superseded definition. The
  point is a redefinition held apart, not certainty."
- **Legend table**, driver rows: Syria's as in v12; Haiti
  "Gang violence; need spread is cross-vintage — 6.0M (HNRP 2025)
  to 6.4M (HNRP 2026), a year of measured deterioration"; Gaza &
  OPT "War; famine conditions; need spread is cross-vintage —
  3.3M (Flash Appeal 2025) to 3.6M (Flash Appeal 2026), the step a
  West Bank reassessment while Gaza sits at its whole population,
  2.1M, in both"; Afghanistan "Chronic conflict and economic
  crisis; need spread is cross-vintage — 21.9M (HNRP 2026,
  sharpened shock-based scope) to 22.9M (HNRP 2025, broader
  scope)"; Ukraine "Full-scale invasion; deadliest war by combat
  deaths; need is a single figure — the 2025 figure is not fitted,
  as the step is mostly redefinition".
- **Coupling intro**: the v12 Syria sentences kept, then "v13 fits
  three more needs the same way (SLURP v8, spec v9, see
  methodology-v13.md), so four spreads are cross-vintage in all",
  each with its own provenance sentence (Haiti measured
  deterioration; Gaza & OPT West Bank reassessment with the
  saturation sentence; Afghanistan sharpened scope, median on the
  older count), the three new Spearmans, thirteen coupled,
  Ukraine alone need-point, ten previously coupled identical to
  v12.
- **Scatter intro**: "The one horizontal line is Ukraine, whose
  need is a point while its deaths vary"; Syria's cloud since
  v12; "Haiti's, Gaza & OPT's and Afghanistan's panels are clouds
  since v13, their need the cross-vintage spreads described above
  (Gaza & OPT's a West Bank reassessment, Gaza saturated at its
  whole population in both vintages — not uncertainty about
  Gaza)".
- **Coupling closing**: Syria's row as in v12; Haiti's, Gaza &
  OPT's and Afghanistan's rows since v13 with their Q1 → Q4 rises
  and provenance (Gaza saturation repeated); "Ukraine's row stays
  flat: its 2025 figure is not fitted, as the step to the current
  10.8M is mostly redefinition."
- **One-picture "How to read it"**: "Each crisis is a cloud, not a
  dot" kept as the scatter's own note, with a clause pointing
  back to the legend explainer; Ukraine's the only horizontal
  line; "Four clouds have vertical extent on cross-vintage need
  spreads", each named with its ends and provenance, Gaza
  saturation sentence included.
- **IPC section**: intro states two crises move in v13
  (Afghanistan and Haiti gain cross-vintage spreads, Haiti's
  lower tail now crosses its IPC point in some trials; other five
  bit-identical to v12); gap-chart note states Afghanistan's and
  Haiti's bars have width since v13; new subsections "Haiti: a
  crossing appears, in the tail" and "Afghanistan: the gap gains
  spread, and its median rises" carry the honest readings above;
  the no-gap paragraph states Gaza's PiN is OPT-wide, a
  cross-vintage spread of 3.3–3.6M with the saturation sentence.
- **Does-not-show**, footnote 1 bold **v13** note (fit points and
  provenance for all three, Gaza saturation, sampled percentiles,
  weighted-median moves, Spearmans, thirteen coupled, Ukraine
  sole need-point and why, totals, bit-identity, IPC moves, and
  the explainer rework); the Gaza geography item (need median
  3.57M, cross-vintage spread, saturation); the need-range item
  ("four cross-vintage spans, which are not disagreement", each
  named, Ukraine alone a point and why); the coupling items
  (thirteen coupled, one horizontal line).
- **Sources paragraph and PNG citation**: "Four need spreads are
  cross-vintage, fitted deliberately: Syria's (15.6M HNRP 2026
  estimate to 16.5M, the 2025 planning figure carried into GHO
  2026 as a placeholder), Haiti's (6.0M in 2025 to 6.4M in 2026,
  measured deterioration), Gaza & OPT's (3.3M to 3.6M, the step a
  West Bank reassessment while Gaza sits at its whole population,
  2.1M, in both — the spread does not measure uncertainty about
  Gaza) and Afghanistan's (21.9M under the 2026 sharpened,
  shock-based scope to 22.9M under the broader 2025 scope);
  Ukraine's need is a single figure, 10.8M, its 2025 figure not
  fitted as the step is mostly redefinition (see
  methodology-v13.md)."

## Verification

`rebuild_all.py` regenerates `weighted-v9.json`,
`coupling-v9.json`, `ipc-gap-v9.json`, `one-picture-v11.json` and
`index.html` in one pass from SLURP v8 + `mc-spec-v9.json` +
`acled-deaths-source.json`; running it twice reproduces all five
outputs byte-for-byte. `verify_page.py` exits 0 (tally recorded in
`number-inventory.md` §11 item 14, which reconciles the v13
deltas; the verifier–inventory difference stays the DRC +1
only). Render checks at 360/768/1280px and print (WeasyPrint)
cover the three new coupling clouds, Ukraine's horizontal line,
the reworked "How to read it", the legend table and driver rows,
the treemap tiles with their new cores, and the IPC Haiti
crossing.
