# Humanitarian Needs Report

People needing humanitarian aid in 2026, weighted by 2025 conflict deaths —
drawn as a treemap of **estimate distributions**, not single averages.

Live: https://gavmor.github.io/humanitarian-needs-report/

## How to read it

- **Box area** is the median weighted need: people in need × (1 + deaths / 78,350),
  where 78,350 is Ukraine's 2025 toll, the highest single figure. The multiplier
  is a display choice, stated on the chart — it is not a severity score.
- **Each box carries its uncertainty**: a dark inner core at P10 and a faint
  dashed frame at P90. No crisis is a point in both dimensions any more:
  Venezuela's need is now a distribution (stated points 7.9/12.4/18.2M), so its
  box has a visible core and frame; Afghanistan's weighted P10–P90 band is
  22.05–22.24M, too narrow to draw at this scale — likewise the honest picture,
  not a bug.
- **Colour** is the ACAPS INFORM Severity Index (September 2026, 0–10), a single
  current numeric scale. All fourteen crises score 8.4–9.5, i.e. Very High.
- **Totals (medians of the joint totals)**: 184.6M people in need (P10–P90
  177.8–192.6); 234.6M weighted (212.8–250.8).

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
v5 (7 December 2026) adds the IPC gap section: IPC Phase 3+ food-insecurity
counts alongside the PiN distributions, per crisis and summed, with the gap
computed trial by trial — DR Congo's IPC count sits above its PiN in 99.68% of
trials, Yemen in 7.67%. The seven IPC point values and their sources are
vendored in `ipc-provenance.md`; see `methodology-v5.md`.
v6 (8 December 2026) adds "Fourteen crises, one picture": one log–log scatter
of all fourteen crises' deaths-vs-need clouds, with the IPC segments drawn on
the same axes. See `compute_one_picture_v6.py` (v7's build uses
`compute_one_picture_v7.py`).
v7 (8 December 2026) turns Venezuela's need from a point into a distribution:
OCHA 7.9M, the HumVenezuela critical tier 12.4M, and the HumVenezuela broad
count 18.2M as the three fitted points — the spread is definitional
disagreement between two counters, not measurement error. Syria's need moves
to OCHA's revised 15.6M (HNRP, 2 April 2026). No crisis is a point in both
dimensions any more; the totals move to 184.6M / 234.6M. See
`methodology-v7.md`.

## Files

- `index.html` — the report itself (self-contained, inline SVG).
- `build_treemap_v7.py` — rebuilds `index.html` from `weighted-v5.json`.
- `rebuild_all.py` — the single rebuild entry point: regenerates
  `weighted-v5.json`, `coupling-v5.json`, `ipc-gap-v5.json`,
  `one-picture-v7.json` and `index.html` in one pass, byte-deterministically.
- `compute_weighted_v5.py` — computes `weighted-v5.json` from the SLURP
  trials (percentile method "lower").
- `compute_coupling_v5.py` — computes `coupling-v5.json` from the SLURP.
- `make_ipc_gap_v5.py` — computes `ipc-gap-v5.json` from the SLURP and the
  IPC points in `ipc-provenance.md`.
- `compute_one_picture_v7.py` — computes `one-picture-v7.json` from the
  SLURP, `coupling-v5.json` and `ipc-gap-v5.json`.
- `weighted-v5.json`, `coupling-v5.json`, `ipc-gap-v5.json`,
  `one-picture-v7.json` — the v7 data files behind the page.
- `ipc-gap-source.json` — the vendored IPC-gap results the page was built
  against; `ipc-provenance.md` — the seven IPC point values, their sources
  and midpoint flags, transcribed from `need-sources-dig.md`.
- `data-v4.csv` — every figure with its source and what it actually counts
  (79 data rows + header; the Afghanistan low/high filled in, the Venezuela
  note corrected).
- `mc-spec-v5.json`, `mc-spec-notes.md`, `constrained-coeffs-v5.json` — the
  Monte Carlo spec, notes and constrained fit coefficients.
- `methodology-v7.md` — the v7 delta: the Venezuela fit, the Syria revision,
  what moved. (`methodology-v5.md`, `methodology-v3.md`,
  `methodology-v2.md` cover the earlier deltas.)
- `humanitarian-needs-v2.4.slurp.json` — the SLURP storing the v7 run
  (version 4 of the `humanitarian-needs-v2` model; 10,000 trials, seed 1956).
- `verify_page.py` — the whole-page verifier: checks all 1,151 displayed
  numbers on the page exactly against the data files (exit 0 on a clean run).
- `number-inventory.md` — the inventory of every displayed number, with
  source and verification status. `build-audit.md` — the build audit.
- `render_check.py` — render-checks the page via WeasyPrint to PDF/PNG
  (the step that catches layout errors before delivery).
- Older v6/v5/v4/v3/v2 files remain in the repo for the record.

## Rebuilding

`python3 rebuild_all.py` regenerates the four data JSONs and the page in one
pass; run it twice and the outputs are byte-identical. The SLURP is an input,
not regenerated — the Monte Carlo step lives in
[gavmor/sipkit](https://github.com/gavmor/sipkit) (PR #11, branch
`metalog-fit`) and in `rerun-slurp-v4` (working directory): it regenerates the
SLURP from `mc-spec-v5.json` and `constrained-coeffs-v5.json`. The HTML rebuild
needs only Python 3 and the committed JSON — no sipkit checkout required.
`python3 verify_page.py` then rechecks every displayed number on the page.

## Sources

Need: UN OCHA Global Humanitarian Overview 2026 and country Humanitarian
Response Plans, via Concern Worldwide's 2026 ranking. Deaths: UCDP (Uppsala
Conflict Data Program, v26.1), ACLED, IISS Armed Conflict Survey 2025, and
UN-verified counts (OHCHR/BINUH). Severity: ACAPS INFORM Severity Index,
September 2026. IPC points: see `ipc-provenance.md`. Full per-figure sourcing
is in `data-v4.csv`.

## Licence

CC BY 4.0 — see `LICENSE`. The underlying figures remain the property of
their sources; cite them as `data-v4.csv` does.
