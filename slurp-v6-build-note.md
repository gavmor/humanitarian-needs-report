# SLURP v6 build note — S4 span combination (Phase 1)

**Status: built and verified 2026-12-08. Page untouched — Phase 2 follows.**
Gavin overruled the design's S4 withdrawal ("ship it"): the combined
distribution is a span across two different definitions of violence
deaths, not an estimate of one quantity. See
`combined-deaths-distribution-design.md` §§1–2 (in
`~/workspace/humanitarian-treemap/`) for the method and the labelling the
combination must carry.

## What changed

- **Spec `mc-spec-v7.json`** (from v6): only `deaths_quantiles` changed,
  to the S4 anchored point sets — (P10, min(UCDP low, ACLED)), (P50, UCDP
  best), (P90, max(UCDP high, ACLED)), keeping the P05/P95 anchors,
  except Sudan's superseded P05 anchor (dropped) and Ukraine's (kept).
  South Sudan's Q2-only 927 enters as the P90. Colombia and Haiti stay
  UCDP-only. Venezuela boat strikes excluded, as v9 did. Seed 1956,
  10,000 trials, rho 0.5, denominator 78,350, all need fits: unchanged.
- **Coefficients `constrained-coeffs-v7.json`** (23 fits, same machinery
  as v6: `monotone-fit-analysis.py fit_constrained`): exactly the nine
  changed deaths fits moved; all 14 need fits and the five unchanged
  deaths fits (Yemen, Afghanistan, Haiti, Colombia, Burkina Faso)
  reproduce v6 coefficient-for-coefficient (worst deviation 0.00e+00).
  The nine changed fits match Worker C's independently computed A-S4
  coefficients exactly (0.00e+00) and the design §2.2 analytic fitted
  values (worst 0.05%; Venezuela's median is 21.86, rounded to 22 in the
  design table). Max deviation from stated points: Myanmar 19.4%,
  Ukraine 6.1%, Sudan 5.1% (cleaned), Syria 3.3%, Gaza 1.9%, South Sudan
  0.3%, DR Congo / Chad / Venezuela 0.0%.
- **SLURP `humanitarian-needs-v2.6.slurp.json`** (name
  `humanitarian-needs-v2`, version 6, 56 stored SIPs, 10,000 trials,
  one shared coherence id `f647a773c3106ebc7fbd15a12b10012b3c1fb83c0cbd913b3a5bafe4b681d2a3`,
  content hash
  `033cc305d7b72cbc9f0c3ba8f76cb535814067264c15a5d58d2de8eb971badc9`).
  Correction (2026-12-09): the note previously recorded content hash
  `b14c81cfc8df514e1852c2e2a47aeb395deae2cde9afb47967ecb0184d6a3ec0`,
  which matches no committed SLURP — it came from an uncommitted
  intermediate run. The builder mints a fresh random coherence id on
  every run and the manifest hash commits to it, so a hash from any
  other run cannot match the committed file. Recomputed from the
  committed file with the sipkit manifest rule (`content_hash.rs`,
  `Slurp::content_hash`); the recomputation reproduces both of sipkit's
  fixture-pinned hashes exactly. The stray `f016f11a…` fragment on this
  line matched nothing in the file and is removed.
  Provenance cites both sources, the span method, and the corrected
  framing, including Myanmar's bound understatement and Venezuela's
  interpolation/extrapolation. Built with `rerun-slurp-v6` (same sampling
  path as v5 — same HDR seeds, copula, counter scheme).

## Verification (all gates passed)

- **Strict `Slurp::from_json` reload**: OK; all 56 SIPs share the saved
  coherence id.
- **Non-deaths SIPs bit-identical to v5**: max absolute deviation
  0.000e+00 across all 14 need SIPs and the deaths/multiplier/weighted
  SIPs of the five unchanged-deaths crises, trial for trial.
- **Changed deaths shapes**: sampled P10/P50/P90 match Worker C's
  independent resampling (`downstream-impact.json` A-S4) to ≤0.21%
  everywhere (Venezuela 2.9% — the fresh-uniform realisation, see below).
- **Spearman**: identical to 5 decimals for all 8 previously coupled
  crises (dev ±0.00000). Venezuela gains a Spearman of **0.4762**
  (design expected 0.4769; the 0.0007 gap is the fresh-uniform
  realisation). Mean across the 9 coupled crises 0.4788 (design 0.4789).
  Venezuela's quartile gradient is the steepest on the page: need median
  Q1→Q4 10.20 → 14.94M (+4.74M; design 10.08 → 14.79, +4.71M).
  Full row: Q1 10.20 (6.28–14.42), Q2 11.68 (7.87–16.27),
  Q3 12.88 (9.00–17.99), Q4 14.94 (10.48–22.02).
- **Totals**: need identical 180.00 / 186.12 / 194.56. Weighted
  212.46 / 237.54 / 254.97 vs the design's 212.48 / 237.50 / 254.93
  (within 0.02%). Per-crisis weighted medians move ≤1.1% everywhere;
  Sudan weighted P10 −7.2%, Syria weighted P90 +4.8%, Myanmar weighted
  P90 +4.9% — all as predicted in design §5.1. Worst weighted deviation
  vs Worker C: 0.13%.
- **Myanmar bound**: fitted P90 analytic 11,044 (sampled 10,727) against
  the ACLED lower bound 13,700 — understated by 19.4% analytic (21.7%
  sampled). The bound is in the SLURP provenance and must be shown
  alongside as "at least" on the page (Phase 2).
- **Venezuela tail**: sampled max 1,303,805, P95 517 (design 539),
  P99 3,258, P99.9 76,861, min 0.0016; 43 trials (0.43%) above 10,000
  deaths (design 0.42%); 539 trials (5.4%) below 1 death. The published
  P10/P50/P90 (2.0 / 21.4 / 232.3) are usable — the pathology lives
  above P99. Weighted mean 13.00 vs median 12.35 (design's draw: 13.51
  vs 12.35).

## Three things the plan didn't anticipate (all benign, all measured)

1. **Sampled-vs-analytic gaps are larger than 1% in the steep tails.**
   The Rust build's first shape gate compared sampled percentiles to the
   design's analytic table at 1% and tripped on Sudan P10 (sampled
   18,311 vs analytic 17,149, +6.8%). That gap is real and expected: it
   is the same sampled-vs-analytic behaviour the v5 baseline already
   showed (Sudan analytic P10 24,862 vs sampled 26,074, +4.9%), and
   Worker C's independent resampling gives the identical sampled 18,311.
   The gate was corrected to compare sampled-vs-Worker-C-resampled
   (≤0.21% everywhere), which is the right comparison for a sampled
   distribution. Afghanistan P90 (−2.0%) and Myanmar P90 (−2.9%) show
   the same effect; both match Worker C exactly.
2. **The Venezuela tail max is draw-dependent.** This build's max is
   1.3M; the design's A-S4 draw gave 9.9M. Same pathology class (a
   2-point log-linear fit extrapolating past the ACLED figure), different
   draw — the max of this tail is not a stable statistic. The totals'
   weighted max inherits it (714.59 here vs 5,561.84 on the design's
   draw, vs 623.80 in v5). Neither the max nor any mean is published, so
   nothing displayed breaks; any future use of a mean or max over these
   trials needs the tail trimmed or the Venezuela fit changed first.
3. **A spurious v5 Venezuela Spearman of 0.4313 appears in the Rust
   build log.** It is meaningless: v5 Venezuela deaths trials are 2.0 ±
   1.3e-15 (7 distinct values in the last ulp — the 2-point fit's second
   coefficient is ~1e-16, not exactly 0), so sipkit's exact-equality
   `is_constant` check misses it and `spearman` ranks floating-point
   noise. Venezuela's v5 Spearman is properly n/a. Do not quote 0.4313.

## Files (this repo)

- `mc-spec-v7.json`, `constrained-coeffs-v7.json`,
  `humanitarian-needs-v2.6.slurp.json` (new)
- v5 SLURP and v6 spec untouched. `build_treemap_v9.py`, `index.html`
  and all page files untouched (Phase 2).

## Working files (not in this repo)

- `~/workspace/humanitarian-treemap/export-constrained-coeffs-v7.py`
- `~/workspace/humanitarian-treemap/rerun-slurp-v6/` (Rust build program)
- `~/workspace/humanitarian-treemap/scratch-combined-deaths/verify-slurp-v6.py`
  (independent Python verification; run log in the build output)
