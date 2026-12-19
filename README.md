# Humanitarian Needs Report

People needing humanitarian aid in 2026, weighted by 2025 violence deaths
(UCDP organised violence + ACLED political violence, combined) — drawn as
a treemap of **estimate distributions**, not single averages.

Live: https://gavmor.github.io/humanitarian-needs-report/

## How to read it

- **Box area** is the median weighted need: people in need × (1 + deaths / 78,350),
  where 78,350 is Ukraine's 2025 toll, the highest single figure. The multiplier
  is a display choice, stated on the chart — it is not a severity score.
- **Each box carries its uncertainty**: a dark inner core at P10 and a faint
  dashed frame at P90. No crisis is a point in both dimensions any more, and
  only Ukraine's need is a single published figure (10.8M; its 2025 figure is
  not fitted, as the step is mostly redefinition). Four need spreads are
  cross-vintage — Syria, Haiti, Gaza & OPT and Afghanistan, each labelled
  wherever it appears; Gaza & OPT's step is a West Bank reassessment while
  Gaza sits at its whole population in both vintages, so that spread does not
  measure uncertainty about Gaza.
- **Colour** is the ACAPS INFORM Severity Index (September 2026, 0–10), a single
  current numeric scale. All fourteen crises score 8.4–9.5, i.e. Very High.
- **Totals (medians of the joint totals)**: 187.1M people in need (P10–P90
  180.9–195.6); 238.6M weighted (213.5–256.2).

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
(UCDP) to 15,468–16,927 (ACLED/IISS); Sudan's run 17,000 (ACLED) to 90,837
(UCDP high). Every crisis's deaths and need are therefore fitted distributions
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
(mean 0.4820 across the thirteen coupled crises), and need conditional on deaths quartile — see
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
v8 (8 December 2026) corrects three need fits to their sources
(`flagged-fit-point-fixes.md`): Sudan's low anchor 30.0M → 30.4M (the exact
2025 figure), Yemen's unsourced low point 18.6M replaced by the 2026 HNRP
revision 22.3M (the 2026-only spread 22.3–23.1M), Myanmar's P10 16.0M →
16.2M and P90 20.0M → 21.9M (the scope-disagreement tail). The totals move
to 186.1M / 236.6M. The IPC section moves too and is recomputed from the
SLURP v5 trials: Yemen is no longer a crossing (0.00%), Sudan's single
crossing trial is gone, and the summed gap has no negative trial; DR Congo
still crosses in 99.68% of trials. See `methodology-v8.md`.
v9 (8 December 2026) adds a second count of deaths, comparison-only: ACLED
political-violence deaths as a standalone point per crisis, compared with
the UCDP organised-violence distributions and never merged with them. No
model change — the treemap stays UCDP-weighted and every v8 number is
unchanged. New on the page: two legend-table columns ("ACLED deaths 2025",
value + coverage-class superscript, and "ACLED-weighted", median only),
ACLED diamonds on the one-picture scatter (solid diamond = full-year
three event types, open diamond + arrow = lower bound, triangle = shifted
12-month window), and a comparison section ("A second count of deaths")
after the coupling section, with a dot-and-range chart and a per-crisis
table plus the coverage-class key. Class A (full-year 2025, all event
types, ACLED-published) is empty: no crisis has one. The plotted figure
is the ACLED-primary one where two exist, so Myanmar's ACLED-weighted
median uses over 13,700 (≥19.60M) and Sudan's uses over 17,000 (≥40.66M).
See `methodology-v9.md`; figures and sources are vendored in
`acled-deaths-source.json` / `acled-provenance.md`.
v10 (8 December 2026) merges the two counts into one deaths dimension: the
combined distribution of UCDP organised-violence deaths and ACLED
political-violence deaths, fitted as a span (S4) — (P10, min(UCDP low,
ACLED)), (P50, UCDP best), (P90, max(UCDP high, ACLED)) — not an estimate
of one quantity. The combined distribution is a span across two different
definitions of violence deaths, and the page labels it that way throughout.
Sudan's superseded P05 anchor is dropped; South Sudan's Q2-only 927 enters
as the P90 and is plotted with a multiplier, reversing v9's table-only call;
Colombia and Haiti stay UCDP-only. The ACLED diamonds leave the one-picture
scatter (they would duplicate the main dimension's input); the comparison
section is kept and reframed as the record of the difference the combination
spans. Venezuela gains a deaths distribution (sampled P10/P50/P90 2/21/232)
and a Spearman of 0.4762 — the steepest quartile gradient on the page (need
median 10.20M → 14.94M). Need is untouched; the weighted totals move to
212.5M / 237.5M / 255.0M. See `methodology-v10.md` and
`combined-deaths-distribution-design.md` (working directory).
v11 (10 December 2026) is prose + section order only, incorporating Gavin's
voice-note critique of 2026-12-09: the legend gains a span-framing sentence
(the two definitions together cover the full spectrum of violence that
disrupts aid delivery — not a claim the two counts estimate one death toll)
and a "Using the spread" paragraph stating what a planner should do with the
tails (Myanmar's fitted P90 under its ACLED bound, Sudan's wide span, the
Venezuela flat multiplier); the IPC gap section moves up to directly after
the one-picture section, ahead of the coupling, with a hook sentence (DR
Congo: IPC exceeds PiN in 99.68% of trials). No model change, no number
moves. See `methodology-v11.md`.
v12 (18 December 2026) fits Syria's need as a cross-vintage spread:
15.6M (OCHA's HNRP 2026 estimate, 2 April 2026, the first actual
2026-vintage figure) at P10 and 16.5M (the 2025 planning figure carried
into GHO 2026 as a placeholder) at P50/P90. The provenance check failed
first — 16.5M is not a pre-revision 2026 estimate — and the pair was
fitted anyway, labelled cross-vintage, as a deliberate pilot relaxation
of the same-vintage rule for Syria only; the other four need-points
(Ukraine, Haiti, Gaza & OPT, Afghanistan) stay points. The spread reads
partly as change over time, not pure uncertainty about 2026 need, and
the fitted median (~16.4M) sits on the older, higher figure, above
OCHA's current 2026 estimate. Syria gains a Spearman of 0.4918 (ten
coupled crises, four need-point); the totals move to 186.8M / 238.2M;
everything except Syria and the totals is bit-identical to v11 and no
IPC number moves. See `methodology-v12.md`.
v13 (18 December 2026) fits Haiti's, Gaza & OPT's and Afghanistan's need as
cross-vintage spreads too, joining Syria's — four in all. Haiti 6.0M (2025) →
6.4M (2026 HNRP estimate), a year of measured deterioration, median near the
current estimate; Gaza & OPT 3.3M → 3.6M, the whole step a West Bank
reassessment (1.2M → 1.52M) while Gaza sits at its whole population, 2.1M, in
both vintages — the spread does not measure uncertainty about Gaza;
Afghanistan 21.9M (2026, sharpened shock-based scope) → 22.9M (2025, broader
scope), median on the older count. Ukraine stays the sole need-point at
10.8M: its 2025 figure (12.7M) is not fitted, as the −14.6% step is mostly
redefinition (severity 2 dropped; OCHA says it does not signal an
improvement) and fitting it would median ~17% above the current estimate.
Thirteen crises are coupled (Haiti Spearman 0.4742, Gaza & OPT 0.4906,
Afghanistan 0.4998; mean 0.4820), one horizontal line remains, and the totals
move to 187.1M / 238.6M. IPC numbers move: Haiti's P(IPC > PiN) goes 0.00% →
3.73%, in the fitted lower tail only (neither stated figure crosses), and
Afghanistan's gap gains spread around a higher median. The legend's "How to
read it" is reworked to lead with why a distribution at all — nobody counted
everyone — in plain language before the mechanics. Everything except the
three crises and the totals is bit-identical to v12. See
`methodology-v13.md`.
v14 (18 December 2026) restructures the page into reading order, prose and
order only — no model change, no number moves. Nine sections: The picture
(minimal key), Why a spread not a single number (definitions in plain
language), What the picture says (bold-lead findings), The fourteen crises
in numbers (the table, out of the legend), Food insecurity against need,
Two counts of deaths, How need and deaths move together (one-picture
scatter folded in), How this was built (formula, cross-vintage, Ukraine,
changelog), Limits. Caveats are stated in full once with short labels and
pointers, except load-bearing qualifiers ("at least" floors, Haiti's
tail-only caveat, the UCDP/ACLED span framing), which stay attached.
Visible words 9,236 → 7,489. See `methodology-v14.md`.
v15 (19 December 2026) labels the rho = 0.5 judgement in "How this was
built" with its sensitivity sweep: rho = 0.5 asserts roughly a 2-in-3
chance need and deaths fall on the same side of their medians; sweeping
rho from 0 to 0.9 moves the weighted total's median 237.4M → 239.3M and
P90 254.2M → 258.0M, no finding changes, and cross-crisis independence
is named as a second unexamined assumption. Sweep numbers are read from
the vendored `rho-sweep.json` (generated by `make_rho_sweep.py`; the
rho = 0.5 arm reproduces SLURP v8 trial-for-trial). Model untouched, no
model number moves. See `methodology-v15.md`.

## Files

- `index.html` — the report itself (self-contained, inline SVG).
- `build_treemap_v15.py` — rebuilds `index.html` from `weighted-v9.json`,
  `acled-deaths-source.json` and `rho-sweep.json`.
- `rebuild_all.py` — the single rebuild entry point: regenerates
  `weighted-v9.json`, `coupling-v9.json`, `ipc-gap-v9.json`,
  `one-picture-v11.json` and `index.html` in one pass, byte-deterministically.
- `compute_weighted_v9.py` — computes `weighted-v9.json` from the SLURP
  trials (percentile method "lower").
- `compute_coupling_v9.py` — computes `coupling-v9.json` from the SLURP.
- `make_ipc_gap_v9.py` — recomputes `ipc-gap-v9.json` from the SLURP
  trials (the two crises whose need trials did not move, DR Congo and South
  Sudan, are cross-checked against the vendored `ipc-gap-source.json`).
- `compute_one_picture_v11.py` — computes `one-picture-v11.json` from the
  SLURP, `coupling-v9.json` and `ipc-gap-v9.json`.
- `weighted-v9.json`, `coupling-v9.json`, `ipc-gap-v9.json`,
  `one-picture-v11.json` — the v15 data files (unchanged from v13) behind the page.
- `rho-sweep.json` — per-rho weighted totals from the rho sensitivity
  sweep (vendored, sha256-pinned; generated by `make_rho_sweep.py` from
  the sweep trial artefacts in the working directory).
- `acled-deaths-source.json` — the vendored ACLED political-violence
  deaths figures the v9 comparison material is built from (plotted figure,
  secondaries, windows, coverage classes A–G, sources);
  `acled-provenance.md` — the fourteen figures with their sources,
  transcribed from the 2026-12-08 ACLED digs.
- `ipc-gap-source.json` — the vendored IPC-gap results the v5 page was built
  against; `ipc-provenance.md` — the seven IPC point values, their sources
  and midpoint flags, transcribed from `need-sources-dig.md`.
- `data-v5.csv` — every figure with its source and what it actually counts
  (85 data rows + header; the six sourced need rows for Sudan, Yemen and
  Myanmar added — `data-v4.csv` had none for those three crises).
- `mc-spec-v9.json`, `mc-spec-notes.md`, `constrained-coeffs-v9.json` — the
  Monte Carlo spec, notes and constrained fit coefficients.
- `methodology-v15.md` — the v15 delta: rho labelled with its
  sensitivity sweep, cross-crisis independence named.
- `methodology-v14.md` — the v14 delta: reading-order restructure,
  definitions, caveat policy, numeric-multiset diff.
- `methodology-v13.md` — the v13 delta: Haiti, Gaza & OPT and Afghanistan
  need fitted cross-vintage joining Syria (four in all, Gaza saturation
  caveat, Ukraine sole need-point and why), the explainer rework, the
  labelling, and the downstream moves. `slurp-v8-build-note.md` records the
  SLURP v8 build.
- `methodology-v12.md` — the v12 delta: Syria's need fitted cross-vintage
  (15.6M HNRP 2026 to 16.5M 2025 carryforward), the labelling, and the
  downstream moves. `slurp-v7-build-note.md` records the SLURP v7 build.
- `methodology-v11.md` — the v11 delta: the critique incorporation (span
  framing, "Using the spread", IPC section moved up), prose + section order
  only, no model change.
- `methodology-v10.md` — the v10 delta: the combined deaths distribution,
  the span labelling, the South Sudan promotion, and the downstream moves.
  (`methodology-v9.md`, `methodology-v8.md`, `methodology-v7.md`,
  `methodology-v5.md`, `methodology-v3.md`, `methodology-v2.md` cover the
  earlier deltas.)
- `humanitarian-needs-v2.8.slurp.json` — the SLURP storing the v15 run (unchanged from v13)
  (version 8 of the `humanitarian-needs-v2` model; 10,000 trials, seed 1956).
- `verify_page.py` — the whole-page verifier: checks all 1,640 displayed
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
`metalog-fit`) and in `rerun-slurp-v8` (working directory): it regenerates the
SLURP from `mc-spec-v9.json` and `constrained-coeffs-v9.json`. The HTML rebuild
needs only Python 3 and the committed JSON — no sipkit checkout required.
`python3 verify_page.py` then rechecks every displayed number on the page.

The page is responsive: a viewport meta tag, tables and figures scroll
horizontally inside their own containers instead of forcing the whole page
sideways, and each figure keeps a legible minimum width below 640px
(treemap 700px, one-picture scatter 1000px, gap chart 760px, coupling
panels 440px). The layout change moves no displayed number — the verifier
checked all 1,878 at the time — and the print rendering (WeasyPrint) is unchanged.

## Sources

Need: UN OCHA Global Humanitarian Overview 2026 and country Humanitarian
Response Plans, via Concern Worldwide's 2026 ranking. Deaths: UCDP (Uppsala
Conflict Data Program, v26.1), ACLED, IISS Armed Conflict Survey 2025, and
UN-verified counts (OHCHR/BINUH). Severity: ACAPS INFORM Severity Index,
September 2026. IPC points: see `ipc-provenance.md`. Full per-figure sourcing
is in `data-v5.csv`.

## Licence

CC BY 4.0 — see `LICENSE`. The underlying figures remain the property of
their sources; cite them as `data-v4.csv` does.
