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
- **Totals (medians of the joint totals)**: 181.0M people in need (P10–P90
  175.8–186.1); 231.0M weighted (209.3–245.6).

## Downloading the chart

A **Download PNG** button sits under the treemap and saves it as
`humanitarian-needs-treemap-2026.png` — 1808×1248, drawn on the page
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
frames. See `methodology-v2.md` for the full write-up, the multi-source table,
and the judgement calls (including the ones that did not verify cleanly).

## Files

- `index.html` — the report itself (self-contained, inline SVG).
- `build_treemap_v2.py` — rebuilds `index.html` from `weighted-v2.json`.
- `render_check.py` — render-checks the page via WeasyPrint to PDF/PNG
  (the step that catches layout errors before delivery).
- `export_check.py` — checks the PNG-export contract: that every `<svg>` on the
  page sits in an exportable `figure.chart` with a real, labelled, print-hidden
  button, and (given PNG paths) that each file is a structurally valid,
  non-blank, fully opaque PNG. Stdlib only: `python3 export_check.py [*.png]`.
- `data-v2.csv` — every figure with its source and what it actually counts
  (79 rows).
- `mc-spec-v2.json`, `mc-spec-notes.md` — the Monte Carlo spec and notes.
- `weighted-v2.json` — per-crisis P10/P50/P90 of need, deaths, multiplier and
  weighted area, plus the joint totals.
- `methodology-v2.md` — the full methodology write-up.

## Rebuilding

The Monte Carlo step lives in [gavmor/sipkit](https://github.com/gavmor/sipkit)
(PR #11, branch `metalog-fit`): `cargo run --example treemap_v2 --
mc-spec-v2.json weighted-v2.json`. That regenerates `weighted-v2.json`;
`python3 build_treemap_v2.py` then rebuilds the page. The HTML rebuild needs
only Python 3 and the committed JSON — no sipkit checkout required.

## Sources

Need: UN OCHA Global Humanitarian Overview 2026 and country Humanitarian
Response Plans, via Concern Worldwide's 2026 ranking. Deaths: UCDP (Uppsala
Conflict Data Program, v26.1), ACLED, IISS Armed Conflict Survey 2025, and
UN-verified counts (OHCHR/BINUH). Severity: ACAPS INFORM Severity Index,
September 2026. Full per-figure sourcing is in `data-v2.csv`.

## Licence

CC BY 4.0 — see `LICENSE`. The underlying figures remain the property of
their sources; cite them as `data-v2.csv` does.
