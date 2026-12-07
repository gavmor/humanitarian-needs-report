# Humanitarian Needs Report

People needing humanitarian aid in 2026, weighted by 2025 conflict deaths —
drawn as a treemap of **estimate distributions**, not single averages.

Live: https://gavmor.github.io/humanitarian-needs-report/

## How to read it

- **Box area** is the median weighted need: people in need × (1 + deaths / 78,350),
  where 78,350 is Ukraine's 2025 toll, the highest single figure. The multiplier
  is a display choice, stated on the chart — it is not a severity score.
- **Each box carries its uncertainty**: a dark inner core at P10 and a faint
  dashed frame at P90. Venezuela has no visible frame (a point in both
  dimensions); Afghanistan's weighted P10–P90 band is 22.05–22.24M, too narrow
  to draw at this scale — likewise the honest picture, not a bug.
- **Colour** is the ACAPS INFORM Severity Index (September 2026, 0–10), a single
  current numeric scale. All fourteen crises score 8.4–9.5, i.e. Very High.
- **Totals (medians of the joint totals)**: 180.9M people in need (P10–P90
  176.0–185.8); 230.9M weighted (209.5–245.2).

## Downloading the chart

A **Download PNG** button sits under the treemap and saves it as
`humanitarian-needs-treemap-2026.png` — 1808×2018, drawn on the page
background so it is never transparent. It uses only the browser: the inline
SVG is serialised with `XMLSerializer`, loaded into an `<img>`, painted onto a
`<canvas>` and handed to `canvas.toBlob()`. No chart library, no dependency.
The button is injected by script, so it never appears in the printed page or
the WeasyPrint render.

## Why distributions

Sources disagree wildly because they use different definitions, not because of
errors — and averaging them would hide that. Myanmar's 2025 deaths run 2,317
(UCDP) to 15,468–16,927 (ACLED/IISS); Sudan's run 18,447 (ACLED) to 75,174
(UCDP). Every crisis's deaths and need are therefore fitted distributions
(Metalogs), sampled 10,000 times, and the chart shows the medians with P10–P90
frames. See `methodology-v3.md` for the full write-up, the multi-source table,
and the judgement calls (including the ones that did not verify cleanly).
v3 (7 December 2026) refits the same data with monotone-constrained metalogs:
the unconstrained v2 fits dipped (13 of 20 distributions), scrambling the
need–deaths ranks; the refit recovers the expected correlation and moves the
published percentiles by under 2% except Myanmar deaths (P10 +8.5%, P50 +7.2%),
DR Congo deaths P50 (+4.9%) and Haiti deaths (+2.8%/+2.4%/+1.8%). The page also
shows the coupling itself ("The coupling, shown"): per-crisis deaths-vs-need
scatters from the stored trials, the sampled Spearman per coupled crisis
(mean 0.4792), and need conditional on deaths quartile — see
`methodology-v3.md` and `coupling-v3.json`.
v4 (7 December 2026) turns Afghanistan's deaths from a point into a range:
UCDP v26.1 low/best/high 180/332/870 as P10/P50/P90, retrieved from UCDP's
own country-year file (the low/high were "NOT RETRIEVED" in v2/v3). The
3-term fit needed no compromise — it was already monotone and hits all three
points exactly. Afghanistan's weighted area is now 22.05M–22.24M (P10–P90)
around the unchanged 22.09M median; the totals move under 0.1% in every
cell. Afghanistan joins the vertical-line group in "The coupling, shown";
Venezuela is the only single point left. See `methodology-v4.md`.

## Files

- `index.html` — the report itself (self-contained, inline SVG).
- `build_treemap_v4.py` — rebuilds `index.html` from `weighted-v4.json`.
- `render_check.py` — render-checks the page via WeasyPrint to PDF/PNG
  (the step that catches layout errors before delivery).
- `data-v4.csv` — every figure with its source and what it actually counts
  (80 rows; the Afghanistan low/high filled in, the Venezuela note corrected).
- `mc-spec-v4.json`, `mc-spec-notes.md` — the Monte Carlo spec and notes.
- `weighted-v4.json` — per-crisis P10/P50/P90 of need, deaths, multiplier and
  weighted area, plus the joint totals.
- `compute_weighted_v4.py` — computes `weighted-v4.json` from the SLURP
  trials; run against the v2.2 SLURP it reproduces `weighted-v3.json`
  byte-for-byte (percentile method "lower").
- `methodology-v4.md` — the v4 delta: the retrieval, the fit, what moved.
- `humanitarian-needs-v2.3.slurp.json` — the SLURP storing the v4 run
  (version 3 of the `humanitarian-needs-v2` model).
- `coupling-v4.json` — the coupling displays' numbers: sampled Spearman per
  coupled crisis, need P10/P50/P90 conditional on deaths quartile, and the
  stride-20 scatter subsample — all computed from the SLURP trials.
- `compute_coupling_v4.py` — computes `coupling-v4.json` from the SLURP.
- `verify_coupling_v4.py` — recomputes every displayed coupling number from
  the SLURP and checks it against `coupling-v4.json` and `index.html`.
- v3 files (`build_treemap_v3.py`, `data-v3.csv`, `mc-spec-v3.json`,
  `weighted-v3.json`, `methodology-v3.md`, `coupling-v3.json`,
  `compute_coupling.py`, `verify_coupling.py`) and v2 files
  (`build_treemap_v2.py`, `data-v2.csv`, `mc-spec-v2.json`,
  `weighted-v2.json`, `methodology-v2.md`) remain in the repo for the record.

## Rebuilding

The Monte Carlo step lives in [gavmor/sipkit](https://github.com/gavmor/sipkit)
(PR #11, branch `metalog-fit`) and in `rerun-slurp-v3` (working directory):
it regenerates the SLURP from `mc-spec-v4.json` and
`constrained-coeffs-v4.json`. `python3 compute_weighted_v4.py
humanitarian-needs-v2.3.slurp.json weighted-v4.json` then computes the
weighted percentiles from the stored trials, `python3
compute_coupling_v4.py` recomputes `coupling-v4.json` from the SLURP, and
`python3 build_treemap_v4.py` rebuilds the page (it fails loudly if
`coupling-v4.json` is absent, so the page can never show stale coupling
numbers). `python3 verify_coupling_v4.py` rechecks every displayed coupling
number against the SLURP. The HTML rebuild needs only Python 3 and the
committed JSON — no sipkit checkout required.

## Sources

Need: UN OCHA Global Humanitarian Overview 2026 and country Humanitarian
Response Plans, via Concern Worldwide's 2026 ranking. Deaths: UCDP (Uppsala
Conflict Data Program, v26.1), ACLED, IISS Armed Conflict Survey 2025, and
UN-verified counts (OHCHR/BINUH). Severity: ACAPS INFORM Severity Index,
September 2026. Full per-figure sourcing is in `data-v4.csv`.

## Licence

CC BY 4.0 — see `LICENSE`. The underlying figures remain the property of
their sources; cite them as `data-v4.csv` does.
