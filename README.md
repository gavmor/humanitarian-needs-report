# Humanitarian Needs Report

People needing humanitarian aid in 2026, weighted by 2025 conflict deaths —
drawn as a treemap of **estimate distributions**, not single averages.

Live: https://gavmor.github.io/humanitarian-needs-report/

## How to read it

- **Box area** is the median weighted need: people in need × (1 + deaths / 78,350),
  where 78,350 is Ukraine's 2025 toll, the highest single figure. The multiplier
  is a display choice, stated on the chart — it is not a severity score.
- **Each box carries its uncertainty**: a dark inner core at P10 and a faint
  dashed frame at P90. Boxes with no visible frame (Venezuela, Afghanistan) have
  no spread in the data — that is the honest picture, not a bug.
- **Colour** is the ACAPS INFORM Severity Index (September 2026, 0–10), a single
  current numeric scale. All fourteen crises score 8.4–9.5, i.e. Very High.
- **Totals (medians of the joint totals)**: 180.9M people in need (P10–P90
  176.0–185.8); 230.9M weighted (209.4–245.2).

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

## Files

- `index.html` — the report itself (self-contained, inline SVG).
- `build_treemap_v3.py` — rebuilds `index.html` from `weighted-v3.json`.
- `render_check.py` — render-checks the page via WeasyPrint to PDF/PNG
  (the step that catches layout errors before delivery).
- `data-v3.csv` — every figure with its source and what it actually counts
  (79 rows; identical to `data-v2.csv` — v3 changed the fit, not the data).
- `mc-spec-v3.json`, `mc-spec-notes.md` — the Monte Carlo spec and notes.
- `weighted-v3.json` — per-crisis P10/P50/P90 of need, deaths, multiplier and
  weighted area, plus the joint totals.
- `methodology-v3.md` — the full methodology write-up.
- `humanitarian-needs-v2.2.slurp.json` — the SLURP storing the constrained run.
- `coupling-v3.json` — the coupling displays' numbers: sampled Spearman per
  coupled crisis, need P10/P50/P90 conditional on deaths quartile, and the
  stride-20 scatter subsample — all computed from the SLURP trials.
- `compute_coupling.py` — computes `coupling-v3.json` from the SLURP.
- `verify_coupling.py` — recomputes every displayed coupling number from the
  SLURP and checks it against `coupling-v3.json` and `index.html`.
- v2 files (`build_treemap_v2.py`, `data-v2.csv`, `mc-spec-v2.json`,
  `weighted-v2.json`, `methodology-v2.md`) remain in the repo for the record.

## Rebuilding

The Monte Carlo step lives in [gavmor/sipkit](https://github.com/gavmor/sipkit)
(PR #11, branch `metalog-fit`): `cargo run --example treemap_v2 --
mc-spec-v3.json weighted-v3.json`. That regenerates `weighted-v3.json`;
`python3 compute_coupling.py` then recomputes `coupling-v3.json` from the
SLURP, and `python3 build_treemap_v3.py` rebuilds the page (it fails loudly
if `coupling-v3.json` is absent, so the page can never show stale coupling
numbers). `python3 verify_coupling.py` rechecks every displayed coupling
number against the SLURP. The HTML rebuild needs only Python 3 and the
committed JSON — no sipkit checkout required.

## Sources

Need: UN OCHA Global Humanitarian Overview 2026 and country Humanitarian
Response Plans, via Concern Worldwide's 2026 ranking. Deaths: UCDP (Uppsala
Conflict Data Program, v26.1), ACLED, IISS Armed Conflict Survey 2025, and
UN-verified counts (OHCHR/BINUH). Severity: ACAPS INFORM Severity Index,
September 2026. Full per-figure sourcing is in `data-v3.csv`.

## Licence

CC BY 4.0 — see `LICENSE`. The underlying figures remain the property of
their sources; cite them as `data-v3.csv` does.
