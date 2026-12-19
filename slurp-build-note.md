# SLURP v8 build note — Haiti, Gaza & OPT, Afghanistan need cross-vintage spreads (Phase 1)

**Status: built and verified 2026-12-18. Page untouched — Phase 2 (v13) follows.**

Gavin chose "Fit Haiti, Gaza and Afghanistan too", extending Syria's
v7 labelled cross-vintage construction. Four crises are now fitted
cross-vintage (Syria, Haiti, Gaza & OPT, Afghanistan): a deliberate
relaxation of the same-vintage rule, so each spread reads partly as
change over time / methodology break, not pure uncertainty about
2026 need. Research (`need-points-four-research.md`, 2026-12-18)
found no Syria trap in the three: every current figure is a genuine
2026-vintage estimate, not a 2025 carryforward, and no same-vintage
second estimate exists for any of them — cross-vintage is the only
route, as with Syria.

- **Haiti** (most defensible): 6.4M is the HNRP 2026 estimate (exact
  6,414,193), 6.0M the HNRP 2025 figure (exact 5,986,456). The
  +7.1% step is measured deterioration (IDPs doubled Sep 2024 →
  Oct 2025; severity phases 4+5 rose 1.50M → 2.10M), not rescoping.
  The stated median is OCHA's current estimate; the spread reaches
  down to last year's figure.
- **Gaza & OPT** (saturation caveat): 3.6M is the Flash Appeal 2026
  figure (3.62M = Gaza 2.10M + West Bank 1.52M), 3.3M the Flash
  Appeal 2025 figure (Gaza 2.1M + West Bank 1.2M). The whole step
  is a West Bank reassessment (1.2M → 1.52M) while Gaza sits at its
  whole population, 2.1M, in both — Gaza is saturated and cannot
  rise, so the spread does not measure uncertainty about Gaza,
  where true uncertainty is far wider than the fitted width and is
  not represented in PiN. The stated median is the current estimate.
- **Afghanistan** (Syria-analogous): 21.9M is the HNRP 2026 estimate
  (exact 21,889,283) under a sharpened, shock-based scope, 22.9M
  the HNRP 2025 figure (exact 22,887,726) under the broader scope.
  The −4.4% fall is rescoping, not improvement, so — as with Syria
  — the fitted median sits on the older, broader count, above
  OCHA's current estimate, and the spread reads partly as
  redefinition. Fitting the pair also moves the model off its
  rounded 22.0 point (the published figure is 21.9M).
- **Ukraine stays the sole need-point** (10.8M, exact 10,849,697,
  HNRP 2026), deliberately not fitted: its 2025 figure was 12.7M
  (exact 12,708,866) and the −14.6% step is mostly redefinition
  (the count now starts at severity 3; OCHA says the decrease does
  not signal an improvement in conditions), so the same
  construction would put the median ~17% above OCHA's current
  estimate, on a superseded definition, for the crisis with the
  page's highest multiplier. It needs its own sentence on the page
  in Phase 2, or it will read as an oversight.

## What changed

- **Spec `mc-spec-v9.json`** (from v8): only three needs changed,
  each from a point to `need_quantiles` with the lower figure at
  P10 and the higher at P50/P90 (the Yemen/Syria pattern): Haiti
  6.4 → (0.1, 6.0), (0.5, 6.4), (0.9, 6.4); Gaza & OPT 3.6 →
  (0.1, 3.3), (0.5, 3.6), (0.9, 3.6); Afghanistan 22.0 → (0.1,
  21.9), (0.5, 22.9), (0.9, 22.9). `fits.note` updated (coeffs
  file v9; four cross-vintage crises, Ukraine sole point and why,
  per-crisis provenance/caveats incl. Gaza saturation). Seed 1956,
  10,000 trials, rho 0.5, denominator 78,350, all deaths fits and
  all other need fits (incl. Syria's cross-vintage spread):
  unchanged.
- **Coefficients `constrained-coeffs-v9.json`** (27 fits, same
  machinery as v8: `monotone-fit-analysis.py fit_constrained` via
  `export-constrained-coeffs-v9.py`): the only new fits are
  Haiti/need (a = [1.850056, 0.015634, −0.026063]), Gaza & OPT/need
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
  Syria/need. Note the fitted medians for Haiti (6.36) and
  Gaza & OPT (3.57) sit slightly below the stated P50 / current
  estimate, while Afghanistan's (22.80) sits ~0.90M above OCHA's
  current 21.9M.
- **SLURP `humanitarian-needs-v2.8.slurp.json`** (name
  `humanitarian-needs-v2`, version 8, 56 stored SIPs, 10,000
  trials, one shared coherence id
  `5ebf9ace05e4c182c3626abf0effff986673c2cb190a735da8a3303303a3069d`,
  content hash
  `8c3509d7818af9f3644eec972eab041af98b07f9e695dedcdf60e80e6d621f4d`,
  printed by the builder via sipkit's `Slurp::content_hash`; the
  coherence id is as persisted in the file — the builder's
  `CoherenceId::to_hex()` print hashes the digest again and does
  not match the persisted form). Provenance carries the
  cross-vintage labelling for all four crises plus the Ukraine
  exclusion reason. Built with `rerun-slurp-v8` (same sampling
  path as v7 — same HDR seeds, copula, counter scheme).

## Verification (all gates passed, builder-asserted)

- **Strict `Slurp::from_json` reload**: OK; all 56 SIPs share the
  saved coherence id.
- **Bit-identity vs v7**: every SIP except the three changed
  crises' twelve (Haiti, Gaza & OPT, Afghanistan ×
  deaths/need/multiplier/weighted) is trial-for-trial identical
  to `humanitarian-needs-v2.7.slurp.json` (max abs deviation
  0.000e+00 across the other 44 SIPs; counts asserted in the
  builder). Totals are not stored SIPs; they are recomputed
  index-wise from the saved trials.
- **Haiti need**: sampled P10/P50/P90 6.0105/6.3614/6.4334 (v7:
  point 6.4). **Weighted**: 6.1882/6.5659/6.7185 (v7:
  6.5768/6.5934/6.7072); median −0.03M.
- **Gaza & OPT need**: sampled 3.3060/3.5694/3.6253 (v7: point
  3.6). **Weighted**: 3.9115/4.2427/4.4631 (v7:
  4.2372/4.2697/4.4563); median −0.03M.
- **Afghanistan need**: sampled 21.9211/22.8012/22.9826 (v7: point
  22.0). The median sits ~0.90M above OCHA's current 2026
  estimate (21.9M), on the older, broader count — the stated
  consequence, as with Syria. **Weighted**:
  21.9932/22.9128/23.1951 (v7: 22.0504/22.0928/22.2393); median
  +0.82M.
- **Deaths** (all three): same marginals, new realisations — as
  coupled crises the deaths uniforms are copula-mixed instead of
  the raw HDR uniforms. Sampled vs v7: Haiti
  2164.3/2370.8/3758.0 vs 2164.3/2368.2/3761.4; Gaza & OPT
  13868.9/14582.0/18739.5 vs 13869.0/14575.0/18637.5;
  Afghanistan 181.3/327.7/883.3 vs 179.6/330.5/852.2. The builder
  checks sampled deaths against the analytic fitted quantiles
  (<3%), not against the v7 sampled quantiles: Afghanistan's P90
  is +3.6% realisation-to-realisation but only +1.5% vs analytic
  (870.0), and its coefficients are bit-identical to v8 — Monte
  Carlo noise on the same fit.
- **Spearman**: Afghanistan gains **0.4998**, Haiti **0.4742**,
  Gaza & OPT **0.4906** (v7 n/a, needs were points); the ten
  previously coupled crises are identical to v7 (dev +0.0000,
  asserted <1e-9). Mean across the 13 coupled crises 0.4820
  (min Yemen 0.4524, max Afghanistan 0.4998). Ukraine is the sole
  remaining need-point.
- **Totals**: need 180.94/187.13/195.64 (v7: 180.55/186.75/195.24;
  +0.22%/+0.20%/+0.21%). Weighted 213.47/238.55/256.16 (v7:
  213.19/238.16/255.81; +0.13%/+0.16%/+0.14%). Afghanistan's
  median rise dominates; Haiti's and Gaza & OPT's fitted medians
  sit slightly below their old points.
- **IPC (Phase 2 preview, recomputed from the saved trials; no
  page files touched)**: Afghanistan and Haiti are in the
  seven-crisis IPC set (`ipc-gap-v8.json`); Gaza & OPT is
  `no_gap` (Gaza-only IPC vs OPT-wide PiN) and stays so. IPC
  numbers **will move** in Phase 2: Afghanistan gap
  4.52/5.40/5.58 (v8: 4.60 flat), P(IPC>PiN) still 0.0; Haiti
  gap 0.19/0.54/0.61 (v8: 0.58 flat), P(IPC>PiN) 0.0 → **0.0373**
  (the need lower tail now crosses the 5.82 IPC point; sampled
  PiN min 4.95); summed gap 16.63/19.86/25.76 (v8:
  16.24/19.33/25.25), sum of medians 19.54 (v8: 18.77),
  P(total gap < 0) still 0.0. `make_ipc_gap_v8.py`'s vendored
  cross-check list (`UNCHANGED = Afghanistan, DR Congo, South
  Sudan, Haiti`) must shrink in Phase 2 — only DR Congo and
  South Sudan remain bit-identical to the vendored experiment.

## Files (this repo)

- `mc-spec-v9.json`, `constrained-coeffs-v9.json`,
  `humanitarian-needs-v2.8.slurp.json`, `slurp-v8-build-note.md`
  (new)
- v7 SLURP and v8 spec untouched. `index.html`, builders,
  `rebuild_all.py`, `verify_page.py`, README, methodology and all
  page files untouched (Phase 2).

## Working files (not in this repo)

- `~/workspace/humanitarian-treemap/export-constrained-coeffs-v9.py`
- `~/workspace/humanitarian-treemap/rerun-slurp-v8/` (Rust build
  program)
