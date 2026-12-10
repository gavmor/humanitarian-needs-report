# Humanitarian treemap — methodology v11

## What v11 is

v11 is a **prose + section-order change only**, incorporating Gavin's
voice-note critique of 2026-12-09 (audio
`~/workspace/user/files/Making_Humanitarian_Risk_Models_Actionable_0_uqnd.m4a`,
transcript `~/workspace/humanitarian-treemap/critique/transcript.txt`,
faster-whisper small, 3,994 words, two-host podcast style; design in
`~/workspace/humanitarian-treemap/critique-incorporation-design.md`).
**No model change, no SLURP/spec/data change**: SLURP v6
(`humanitarian-needs-v2.6.slurp.json`, 10,000 trials, seed 1956, rho
0.5), spec `mc-spec-v7.json`, coefficients
`constrained-coeffs-v7.json`; all five data JSONs (`weighted-v7.json`,
`coupling-v7.json`, `ipc-gap-v7.json`, `one-picture-v9.json`,
`acled-deaths-source.json`) byte-identical to v10. No number on the
page moves; three pieces of prose are added and one section moves.
Deliverable: `index.html` (the repo page). Generator:
`build_treemap_v11.py` (copy of v10 + the three changes below), driven
by `rebuild_all.py`. Verification is Phase 2's: `verify_page.py` and
`number-inventory.md` are updated there, not here.

The v10 background is in `methodology-v10.md` and is not repeated
here. This file is the v11 delta.

## The three changes

### 1. Span framing — legend "How to read it" paragraph

One sentence appended to the paragraph ending "...except where a
column says otherwise.":

> Spanning the two definitions is deliberate: UCDP's strict organised
> violence and ACLED's broader political unrest together cover the full
> spectrum of violence that disrupts aid delivery — a riot can stop a
> food convoy as surely as a battle — so the combined spread measures
> that volatility. It is not a claim that the two counts estimate one
> death toll.

The last sentence is load-bearing. The span is not an estimate of one
quantity — Gavin's position from the 2026-12-08 framing correction
stands, and the v10 comparison section stands as the record of the
difference. The framing justifies the weight's operational meaning
(the full spectrum of violence disrupting delivery), never a single
death toll. Sudan is the worked example the critique cites: UCDP high
90,837 vs ACLED over 17,000 — the span bounds operational uncertainty
(fog of war), not a disagreement to average away.

### 2. "Using the spread" — new paragraph in the legend aside

Immediately after the formula paragraph, before the severity ramp:

> **Using the spread.** A P90 that sits under a published lower bound
> is a floor, not a worst case. Myanmar's fitted P90 is 10,727 deaths;
> the published ACLED figure is at least 13,700. A plan built to the
> fitted P90 is built below a number already on the record. The wide
> spans read the same way: Sudan's deaths run from at least 17,000 to
> 90,837, and the fitted median (72,255) is the middle of that fog, not
> a forecast — resourcing to the median leaves the upper end uncovered.
> And a flat multiplier is not a safe delivery route: Venezuela's
> combined multiplier is ~1.00 because the model counts organised and
> political violence only, while criminal homicide runs ~6,884 a year
> and is not in the fit at all. A convoy's risk there is set by
> violence the weight does not see.

Every number in this paragraph is already displayed elsewhere on the
page (Myanmar P90 and bound, Sudan span and fitted median, Venezuela
multiplier and 6,884) — verifier-checkable, nothing new asserted. The
guidance stays qualitative and in the project's own terms: plan to the
bound, not the fitted P90; a P90 under a published lower bound is a
floor. **No reserve percentage is stated anywhere** — the critique's
"hold 20% of their budget in reserve for Myanmar" is an invented
illustration, not a derived number, and is not incorporated (see
below).

### 3. Reorder — IPC gap section moves up, ahead of the coupling

Assembly order becomes: treemap + legend, one-picture, **IPC gap**,
coupling, comparison, "What this chart does not show". The DR Congo
crossing (IPC exceeds PiN in 99.68% of trials) is the hook that earns
the reader's investment in the methodology, so it now leads the
structural material instead of sitting behind the coupling mechanics.

Cross-reference fixes (only one breaks):

- One-picture intro: "The section after this one breaks the same
  picture down crisis by crisis." → "The next section takes the
  food-insecurity gap the segments show and works it trial by trial;
  the coupling section after that breaks the same picture down crisis
  by crisis."
- No other positional reference breaks (checked 2026-12-10): the
  coupling intro says "The treemap shows..."; the IPC intro has no
  positional refs; the coupling closing "The comparison section below
  ..." still holds; the one-picture "How to read it" "see the
  comparison section below" still holds; the does-not-show rho item
  "in the section above" still holds.

IPC intro hook sentence — appended after "...the same rule the treemap
follows for need and deaths.":

> The finding that justifies the method sits in this section: in DR
> Congo the IPC food-insecurity count exceeds the people-in-need count
> in 99.68% of trials — two measurement systems that are not nested, a
> fact a comparison of two medians would hide.

It is wired to the `drc` variable in `build_ipc_section`
(`{100 * drc["p_ipc_gt_pin"]:.2f}%`), not hardcoded.

Footnote 1 gains a **v11** note: the IPC gap section moves up ahead
of the coupling; a "Using the spread" paragraph states what a planner
should do with the tails; the legend states why the two death counts
are spanned.

## What the critique asks, and what was verified

The critique's three items (connect the spreads to resource
allocation; lead with the structural anomalies; conceptual
justification for spanning UCDP + ACLED) are the three changes above.
Its load-bearing numbers were checked 2026-12-10 against the live
page and data before building; all check out:

- Myanmar fitted P90 10,727 sampled / 11,044 analytic vs ACLED bound
  ≥13,700 (19% understatement analytic) — matches
  `methodology-v10.md` and the page's own "does not show" item.
- Venezuela criminal homicide ~6,884/yr (US State Dept OSAC, 2024) —
  already on the page, and in `mc-spec-notes.md:55`. Multiplier
  ~1.00 — as stated on the page.
- DRC: IPC 26.5M, PiN median 15.22M, P(IPC > PiN) = 0.9968 —
  `ipc-gap-source.json`. The critique's "around 15.2M" and "99.68%"
  are exact.
- Spearman: Sudan 0.4763, Colombia 0.4965 — the critique's "0.476 and
  0.496" are exact (`coupling-v7.json`).
- Sudan UCDP high 90,837, ACLED over 17,000, fitted median 72,255 —
  exact per `methodology-v10.md` and the page.
- rho = 0.5 Gaussian copula judgement call — as documented.

## What the critique gets wrong, and what is NOT incorporated

- **It treats the Myanmar / Venezuela / Sudan material as absent.**
  It is present — in the "What this chart does not show" list at the
  bottom of the page. The critique is right about placement (buried at
  the back) and about the missing operational sentences, wrong that the
  facts are missing. v11 adds the operational sentences and moves the
  IPC section up; it does not re-report facts already on the page.
- **"Hold 20% of their budget in reserve for Myanmar."** Invented
  illustration, not a derived number. NOT incorporated. The guidance
  stays qualitative and in the project's own terms: plan to the bound,
  not the fitted P90; a P90 under a published lower bound is a floor.
  No reserve percentage, no invented prescription, anywhere.
- **"Dense 50-page report."** The page prints at 22 pages (v9 print
  check). Ignore.
- Nothing in the critique changes any number, fit, SLURP, or spec.
  **v11 is prose + section order only. No model change.**

## Verification

`rebuild_all.py` regenerates `weighted-v7.json`, `coupling-v7.json`,
`ipc-gap-v7.json`, `one-picture-v9.json` and `index.html` in one pass
from SLURP v6 + `mc-spec-v7.json` + `acled-deaths-source.json`; running
it twice reproduces all five outputs byte-for-byte. `verify_page.py`
and `number-inventory.md` are Phase 2's to update (they hard-check v10
strings and the v10 inventory); the new prose numbers are checked
there against `weighted-v7.json` / `acled-deaths-source.json` /
`ipc-gap-v7.json` / `data-v5.csv`, and the section order is checked
there too. The render check (`render_check.py`, WeasyPrint) covers the
reordered sections and the lengthened legend aside.
