# Methodology v14 — restructure to reading order

18 December 2026. Page v14; model untouched (SLURP v8 / spec v9, same
data JSONs as v13: weighted-v9, coupling-v9, ipc-gap-v9,
one-picture-v11). No displayed number changes value. Plan:
`~/workspace/humanitarian-treemap/restructure-plan-v14.md` (audit,
mapping, decisions D1–D6, draft lede/key, design rationale), approved
by Gavin 2026-12-18.

## Why

The v13 section order was build history, not reading order: treemap →
legend doing five jobs (why-a-spread, encoding key, formula, planner
guidance, cross-vintage caveats) plus the 14-row table → one-picture
scatter → IPC gap → coupling → second count → "What this chart does
not show" (the largest section, 2,728 of ~8,700 visible words, limits
mixed with version changelog). Terms were used before defined: PiN
never expanded, its all-sector scope never stated, "point SIP" never
defined in plain language, coupling named ~1,900 words before
explained. Gavin's diagnosis: laypersons struggle first with "why is
this a distribution? don't we know concrete numbers?", and the page
was ill-organized at a high level.

## What changed

Nine sections in reading order, layered Layperson (§1–§3) / Planner
(§4–§6) / Methods (§7–§9); a reader can stop after §3:

1. **The picture** — lede with P10–P90 totals kept (D6 dropped:
   expressiveness — show the whole distribution, not a collapsed
   proxy; Flaw of Averages), treemap, minimal 40-word encoding key.
2. **Why a spread, not a single number?** — the v13 legend explainer
   promoted, plus plain-language definitions before first use:
   people in need (OCHA all-sector) vs IPC Phase 3+ (food-only, not
   nested), median/P10/P90, multiplier/weighted, combined deaths
   (span across two definitions, never disagreement), cross-vintage,
   coupling, INFORM Severity (colour only).
3. **What the picture says** — bold-lead findings (D5): totals, DR
   Congo crossing, Sudan fog, Myanmar bound, Venezuela multiplier,
   Haiti tail-only crossing (caveat attached), Gaza saturation
   (self-explanatory standalone), "Using the spread" planner close.
   Numbers formatted from the same data objects as elsewhere.
4. **The fourteen crises, in numbers** — the 14-row table moved out
   of the legend (D1), driver-row cross-vintage labels kept, short
   cross-vintage note with pointer to §8.
5. **Food insecurity against need** — IPC gap, definitions first,
   "point SIP" replaced with plain words, version history removed
   to §8's version note.
6. **Two counts of deaths** — comparison section renamed plainly;
   span framing stated in full here.
7. **How need and deaths move together** — coupling kept full (D2),
   one-picture scatter folded in as opening figure ("All fourteen at
   once"), Spearman defined at first use, version history removed.
8. **How this was built** — formula + normaliser, severity-is-colour
   (why severity is not in the weighting: 8.4–9.5 band barely
   separates the fourteen; folding it in would double-count), fitted
   distributions, rho = 0.5 judgement, full cross-vintage paragraph
   + Ukraine decision, one-paragraph version note (changelog lives
   here, not in Limits).
9. **Limits** — true limits only (different years, Myanmar/Sudan
   tolls, Gaza geography, Venezuela multiplier, funding, ACLED
   windows, factions unmeasured, deaths meaning), sources close it.

Caveat policy (D3, adopted): full statement at first appearance +
short label + pointer, replacing v12/v13 label-everywhere practice.
Load-bearing qualifiers stay attached wherever their number appears:
"at least" floors, Haiti's tail-only caveat, UCDP/ACLED span
framing. §3's Gaza label is self-explanatory for a reader who stops
after §3.

All 46 v13 blocks mapped per plan (keep 13, move 11, merge 11,
rewrite 10, cut 1 — the note that merely announced the coupling
section exists). Version-history prose that carried numbers (v3–v13
changelog in old footnote 1, coupling/IPC intro histories) is
consolidated into §8's version note without its figures; the figures
remain in the methodology documents, which the version note cites.

## Numbers

Visible words 9,236 → 7,489 (script/style excluded; SVG labels
included in both counts).

Numeric-multiset diff of visible text, v13 → v14: 25 tokens added,
445 removed. Added tokens are duplicates of values already displayed
in v13 (findings in §3 restating totals, DR Congo 26.5M/99.68%,
Sudan 90,837, Myanmar 13,700, severity band in the key) plus version
labels in §8's version note. Removed tokens are deduplicated caveat
repetitions and changelog figures relocated to the methodology docs.
No value changed: every number displayed in v14 either appeared in
v13 with the same value or is a version label; the verifier
recomputes each against the data.

Verifier: 1,632 displayed numbers checked (inventory lists 1,631;
the 1-number difference is the DR Congo overweight, left open as
before), 809 data-layer checks, FAIL 0, WARN 0, 40 unanchored
entries (34 numbers), 1 judgement. See number-inventory.md for the
reconciliation. Rebuild twice byte-identical; renders checked at
360/768/1280px and print; PNG export citation updated to the new
section names and "Supersedes the 18 December v13 chart".

## Deviations from plan

- §1 heading is "The picture" as an aside heading under the treemap
  (the lede + treemap precede it), rather than a section heading
  above the lede; the title and lede carry §1's opening.
- Findings (§3) number seven bold-lead paragraphs plus the planner
  close: Gaza saturation, which the plan carried as a short label,
  is its own finding so it is self-explanatory standalone.
