# Humanitarian treemap — methodology v7

## What v7 is

v7 is a **model change**, not a page addition. Two need figures move, and
the page rebuilds from the new run:

- **Venezuela need is now a distribution, not a point** — OCHA 7.9M /
  HumVenezuela critical 12.4M / HumVenezuela broad 18.2M as P10/P50/P90,
  fitted with the same 3-term Lower(0) metalog as every other crisis.
- **Syria need moves 16.5M → 15.6M** — OCHA's own HNRP revision, 2 Apr
  2026. Same quantity, same year, still OCHA: a revision, not a
  distribution.

SLURP v4 (`humanitarian-needs-v2.4.slurp.json`, name
`humanitarian-needs-v2`, version 4, 10,000 trials, seed 1956, rho 0.5),
spec `mc-spec-v5.json`, coefficients `constrained-coeffs-v5.json`.
Every non-Venezuela, non-Syria SIP is bit-identical to SLURP v3, so every
other number on the page is unchanged. Deliverable:
`workspace/goals/humanitarian-needs-treemap/files/humanitarian-treemap.html`
(the user-facing copy; the repo page is `index.html`).
Generators: `compute_weighted_v5.py`, `compute_coupling_v5.py`,
`compute_one_picture_v7.py`, `build_treemap_v7.py`, driven by
`rebuild_all.py`. Verification: `verify_page.py` (recomputes everything
from the SLURP v4 trials and checks the HTML).

The v3/v4/v5 background is in `methodology-v3.md` / `methodology-v4.md` /
`methodology-v5.md` and is not repeated here. This file is the v7 delta.

## Venezuela: three points, two sources, one definition gap

The fit points (from `need-sources-dig.md`, § Venezuela):

| Quantile | Value | Source |
|---|---|---|
| P10 | 7.9M | OCHA HRP 2026 via Humanitarian Programme Cycle tools (exact 7,943,720) — "7.9 million people across Venezuela needed humanitarian support at the start of 2026" |
| P50 | 12.4M | HumVenezuela, *2025 Follow-up Report on the Complex Humanitarian Emergency in Venezuela*, Jan 2026 — "12.4 millones tiene necesidades humanitarias críticas" (critical-needs tier) |
| P90 | 18.2M | Same HumVenezuela report — "18,2 millones de personas en necesidad por privaciones múltiples" (multiple-deprivation count) |

HumVenezuela is an independent Venezuelan civil-society platform (created
2019) with its own data collection: community diagnosis / household survey
(5th household survey, 24 states) plus a 600+-indicator assessment model.
It cites OCHA's HRP only as a contrast, it does not derive from it. It is
the only genuinely independent second figure found across all 14 crises
(`need-sources-dig.md` headline finding).

The fit: 3-term Lower(0) metalog, coefficients
[2.517696, 0.189912, −0.038178] (`constrained-coeffs-v5.json`,
`Venezuela/need`, `was_already_monotone: true`). **No compromise was
needed** — the unconstrained fit was already monotone, and the analytic
quantiles hit all three points exactly: M(0.1) = 7.9, M(0.5) = 12.4,
M(0.9) = 18.2. The sampled percentiles from the 10,000 stored trials
(method "lower") are 7.93 / 12.33 / 18.17M — the small deviations from the
stated points are sampling of the fitted distribution, not fit error.
Venezuela deaths stay the point 2 (UCDP v26.1; the low of 0 cannot go
through the log-Metalog fit), so the multiplier is 1.000026 and weighted
need is 7.93 / 12.33 / 18.17M sampled.

### What the spread means — read this first

The 7.9–18.2M spread is a **definitional disagreement between two
measurement systems, not sampling uncertainty and not measurement error.**
OCHA's PiN is a severity-based humanitarian caseload: people meeting a
severity threshold for humanitarian assistance. HumVenezuela's 18.2M is a
broader count of people in need by multiple deprivations; its 12.4M
critical-needs tier is the closer analogue to OCHA's PiN — and still well
above 7.9M. The two series are parallel estimates of overlapping but
differently-bounded populations, the same kind of disagreement as DR
Congo's IPC count exceeding its PiN (v5). Do not read the P10–P90 band
as a confidence interval around a true value, and do not read the median
12.4M as a compromise or an average of the two sources: it is the
HumVenezuela critical tier, a published figure in its own right, which
happens to sit between the two endpoints. The distribution says the
sources disagree by this much; it does not say where between them the
truth lies.

The choice of tiers as P10/P50/P90 is a modelling call, stated plainly:
OCHA's figure anchors the low end (it is the narrower, severity-based
count), HumVenezuela's broad count anchors the high end, and the
critical tier — the closest analogue to OCHA PiN — is the median. Either
tier alone would have turned Venezuela into a distribution (7.9M vs
18.2M, or 7.9M vs 12.4M); using both tiers uses all of what the source
publishes instead of discarding one.

### The 5.5M severe tier was NOT fitted

The same HumVenezuela sentence gives a third tier: 5.5M with severe
needs, *inside* the 12.4M critical tier ("de las cuales 12,4 millones
tiene necesidades humanitarias críticas y, dentro de éstas, 5,5 millones
presenta necesidades severas"). It is a subset of the 12.4M, not a fourth
estimate of total need, so it is not a fourth fit point and is not
fitted. Fitting it as one would double-count the same people.

### Caveats

- **Verification note (from the dig):** direct open of the HumVenezuela
  ReliefWeb report page returned HTTP 403; the 18.2M/12.4M/5.5M figures
  are verified from ReliefWeb's own search-indexed abstract of that
  report plus two independent secondary citations (US House Tom Lantos
  Human Rights Commission written testimony, 15 Jul 2026, Laura Cristina
  Dib; Aguaclara summary, Feb 2026). The underlying PDF itself was not
  read.
- **Vintage:** the HumVenezuela report is titled "2025", published Jan
  2026; its analysis period is 2025. It is the current-cycle (2026)
  independent estimate, just as the GHO 2026 PiN rests on 2025 analysis.
- **Far tails are fit extrapolation:** the sampled Venezuela need trials
  run 1.43–84.95M, far outside the stated 7.9–18.2M points. That is the
  metalog's tail behaviour, the same phenomenon as DR Congo's need tail
  to 44.72M against a stated P90 of 18.5M (v5). The published P10/P50/P90
  are exact; the tails are where the fit goes when it is not pinned.
- **Deaths are still a point, so Venezuela has no Spearman.** The
  coupling section shows Venezuela as a vertical line at 2 deaths; its
  need-given-deaths row is the same distribution in every quartile,
  because conditioning on a constant deaths figure conditions on
  nothing.

## Syria: 16.5M → 15.6M, a revision

OCHA, Syria HNRP 2026, issued 2 Apr 2026
(https://www.unocha.org/syria): PiN revised to 15.6M. The 16.5M figure
the model carried was the pre-revision GHO 2026 figure, repeated by WHO,
Sida, Save the Children and the EU Commission in early 2026; UNICEF HAC
Rev. 1 (Aug 2026), CARE (7 Dec 2026), ECHO and Sida HCA Sep 2026 all
carry 15.6M, explicitly attributing the HNRP 2026. Same quantity, same
year, still OCHA — not a second source, but the model point was stale
against OCHA's own current 2026 figure (`need-sources-dig.md`, § Syria).
Syria's weighted area moves 17.23M → 16.29M at the median (sampled
16.23/16.29/16.35M); its deaths distribution is unchanged.

**Correction (2026-12-18):** "pre-revision GHO 2026 figure" above is
wrong. The GHO 2026 Syria triple (PiN 16.5M, targeted 10.3M, $3.2B) is
the 2025 planning figure carried forward as a placeholder while HNRP
2026 was unfinished — OCHA's Syria page said it was "currently using
2025 planning figures", and UNICEF's 2026 HAC appeal, headlining the
same 16.5M, states "The figures are sourced from HNRP 2025"
(https://www.unicef.org/media/177106/file/2026-HAC-Syrian-Arab-Republic.pdf).
The April 2026 HNRP 15.6M is the first actual 2026-vintage estimate, not
a revision of a prior 2026 estimate. So the 16.5/15.6 pair is
cross-vintage and cannot be fitted as a within-vintage revision spread
under the same-vintage rule; Syria stays a need-point at 15.6M. (Checked
2026-12-18 when Gavin approved fitting that pair as a pilot; the
provenance check stopped it.)

## What moved (v6 → v7)

Only Venezuela, Syria, and the totals they feed. Everything else is
bit-identical to SLURP v3.

| | v6 | v7 |
|---|---|---|
| Venezuela need P10 / P50 / P90 | 7.9 / 7.9 / 7.9 (point) | 7.93 / 12.33 / 18.17 (sampled) |
| Venezuela weighted P10 / P50 / P90 | 7.9 / 7.9 / 7.9 | 7.93 / 12.33 / 18.17 |
| Syria need | 16.5 (point) | 15.6 (point) |
| Syria weighted P10 / P50 / P90 | 17.16 / 17.23 / 17.29 | 16.23 / 16.29 / 16.35 |
| Total need P10 / P50 / P90 | 175.99 / 180.89 / 185.84 | 177.83 / 184.61 / 192.63 |
| Total weighted P10 / P50 / P90 | 209.50 / 230.91 / 245.24 | 212.84 / 234.61 / 250.77 |
| Boxes sum at medians | 228.0M | 231.5M |
| Mean sampled Spearman, 8 coupled crises | 0.4792 | 0.4792 (unchanged) |

Display consequences: Venezuela's treemap tile gains an inner core (P10
area) and a dashed frame (P90 area) — it had neither as a point — and
moves up the tile order (weighted median 7.9M → 12.33M); Syria's tile
shrinks slightly. In the coupling section Venezuela is a vertical line at
2 deaths and **no single point remains** — the section's six degenerate
crises are five horizontal lines (point-valued need) and one vertical
line (point-valued deaths). In the one-picture scatter Venezuela is a
vertical cloud at deaths = 2, need 7.9–18.2M. The IPC section is
unchanged: no IPC figure exists for Venezuela, and the seven IPC crises'
trials are bit-identical between SLURP v3 and v4, so `ipc-gap-v5.json`
regenerates byte-identical.

## Verification

`rebuild_all.py` regenerates `weighted-v5.json`, `coupling-v5.json`,
`ipc-gap-v5.json`, `one-picture-v7.json` and `index.html` in one pass
from SLURP v4 + `mc-spec-v5.json`; running it twice reproduces all five
outputs byte-for-byte. `verify_page.py` recomputes every displayed number
from the SLURP v4 trials (weighted "lower", coupling "linear" + scipy
Spearman, IPC nearest-rank, one-picture stride-20 subsample) and checks
the HTML strings, including the new Venezuela distribution, the Syria
move, and that no "single point" language for Venezuela remains anywhere
on the page. Both exit 0; the render check covers the treemap, coupling,
one-picture, IPC sections and footnotes.
