# SLURP v7 build note — Syria need cross-vintage pilot (Phase 1)

**Status: built and verified 2026-12-18. Page untouched — Phase 2 (v12) follows.**

Gavin approved fitting Syria's need as a spread after being told the
provenance check failed: "Fit it anyway, labelled cross-vintage."
15.6M is OCHA's HNRP 2026 estimate (2 Apr 2026), the first actual
2026-vintage figure; 16.5M is the 2025 planning figure carried into
GHO 2026 as a placeholder while HNRP 2026 was unfinished (OCHA:
"currently using 2025 planning figures"; UNICEF 2026 HAC: "figures are
sourced from HNRP 2025",
https://www.unicef.org/media/177106/file/2026-HAC-Syrian-Arab-Republic.pdf).
See the correction note in `methodology-v7.md` (2026-12-18). Fitting
the pair is a deliberate relaxation of the same-vintage rule for Syria
only, so the spread reads partly as change over time / methodology
break, not pure uncertainty about 2026 need, and the fitted median
sits on the older, higher figure, above OCHA's current 2026 estimate.
The other four need-points (Ukraine, Haiti, Gaza & OPT, Afghanistan)
stay points; cross-vintage fitting is not extended to them.

## What changed

- **Spec `mc-spec-v8.json`** (from v7): only Syria's need changed, from
  `need_point` 15.6 to `need_quantiles` (0.1, 15.6), (0.5, 16.5),
  (0.9, 16.5) — the Yemen pattern (22.3/23.1/23.1). Seed 1956, 10,000
  trials, rho 0.5, denominator 78,350, all deaths fits and all other
  need fits: unchanged.
- **Coefficients `constrained-coeffs-v8.json`** (24 fits, same machinery
  as v7: `monotone-fit-analysis.py fit_constrained` via
  `export-constrained-coeffs-v8.py`): the only new fit is Syria/need
  (a = [2.797936, 0.013587, −0.022651]); every other fit reproduces v7
  coefficient-for-coefficient (worst deviation 0.00e+00). Syria/need
  analytic fitted P10/P50/P90 = 15.6141/16.4107/16.5748 against stated
  15.6/16.5/16.5 (+0.09%/−0.54%/+0.45% — the constrained fit does not
  pass exactly through the stated points, as with Yemen/need).
- **SLURP `humanitarian-needs-v2.7.slurp.json`** (name
  `humanitarian-needs-v2`, version 7, 56 stored SIPs, 10,000 trials,
  one shared coherence id
  `da2181b890052d38605811aaa4bcd46fb03d5845ef4144af1307232476218517`,
  content hash
  `77975c1ebc451e64047b13ae50a1c7a845242f418c3c6c49848e87a2aae31546`,
  printed by the builder via sipkit's `Slurp::content_hash`; the
  coherence id is as persisted in the file — the builder's
  `CoherenceId::to_hex()` print hashes the digest again and does not
  match the persisted form). Provenance carries the cross-vintage
  labelling above. Built with `rerun-slurp-v7` (same sampling path as
  v6 — same HDR seeds, copula, counter scheme).

## Verification (all gates passed, builder-asserted)

- **Strict `Slurp::from_json` reload**: OK; all 56 SIPs share the saved
  coherence id.
- **Bit-identity vs v6**: every SIP except Syria's four is
  trial-for-trial identical to `humanitarian-needs-v2.6.slurp.json`
  (max abs deviation 0.000e+00 across the other 52 SIPs).
- **Syria need**: sampled P10/P50/P90 15.5988/16.4078/16.5748 (v6:
  point 15.6). The median sits ~0.81M above OCHA's current 2026
  estimate, on the older figure — the stated consequence of the pilot.
- **Syria weighted**: sampled 16.2661/17.1830/18.0951 (v6:
  16.2088/16.3100/17.1448); median +0.87M.
- **Syria deaths**: same marginal, new realisation — as a coupled
  crisis the deaths uniform is copula-mixed instead of the raw HDR
  uniform. Sampled 3057.5/3570.0/7621.2 vs v6 3057.7/3566.1/7758.5
  (P90 −1.8%, Monte Carlo noise on the same fit).
- **Spearman**: Syria gains **0.4918** (v6 n/a, need was a point); the
  nine previously coupled crises are identical to v6 (dev +0.0000,
  asserted <1e-9). Mean across the 10 coupled crises 0.4801
  (min Yemen 0.4524, max Colombia 0.4965). Four need-point crises
  remain: Ukraine, Haiti, Gaza & OPT, Afghanistan.
- **Totals**: need 180.55/186.75/195.24 (v6: 180.00/186.12/194.56;
  +0.31%/+0.34%/+0.35%). Weighted 213.19/238.16/255.81 (v6:
  212.46/237.54/254.97; +0.34%/+0.26%/+0.33%).

## Files (this repo)

- `mc-spec-v8.json`, `constrained-coeffs-v8.json`,
  `humanitarian-needs-v2.7.slurp.json`, `slurp-v7-build-note.md` (new)
- v6 SLURP and v7 spec untouched. `build_treemap_v11.py`, `index.html`
  and all page files untouched (Phase 2).

## Working files (not in this repo)

- `~/workspace/humanitarian-treemap/export-constrained-coeffs-v8.py`
- `~/workspace/humanitarian-treemap/rerun-slurp-v7/` (Rust build program)
