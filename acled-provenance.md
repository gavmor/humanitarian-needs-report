# ACLED provenance

The ACLED political-violence deaths figures behind the v9 comparison
section (`acled-deaths-source.json`, read by `build_treemap_v9.py`).
Transcribed from the 2026-12-08 digs in
`~/workspace/humanitarian-treemap/scratch-two-deaths/`
(`worker-a-acled-dig.md` — Afghanistan, Burkina Faso, Chad, Colombia,
DR Congo; `worker-b-acled-dig.md` — Gaza & OPT, Haiti, Myanmar, South
Sudan, Sudan; `worker-c-acled-dig.md` — Syria, Ukraine, Venezuela,
Yemen), worked up in `two-deaths-dimensions-design.md`. Values not
re-derived, not changed. The digs are the only source for these figures;
they do not appear in `data-v5.csv`.

ACLED publishes one fatality estimate per event (most conservative
reliable estimate; ACLED warns to employ extreme caution with fatality
numbers) and no low/high range, so each ACLED figure is a point, not a
distribution — no spread is manufactured anywhere. The figures do not
share a window, a scope, or a vintage. They are shown together so the
two death counts can be compared crisis by crisis — not so they can be
summed, averaged, or ranked as one series. **There is no ACLED total
across crises on this page.**

Coverage classes (the key is printed once, in the comparison section):

| Class | Meaning |
|---|---|
| A | Full-year 2025, all event types, ACLED-published. **No crisis has this.** |
| B | Full-year 2025, three event types only (battles + explosions/remote violence + violence against civilians), secondary aggregation of ACLED's public Africa aggregated data file. |
| C | Near-year 1 Jan–28 Nov 2025, ACLED-published (Conflict Watchlist, Dec 2025). December 2025 missing; "over"/"≥" figures are lower bounds. |
| D | Shifted 12-month window 1 Dec 2024–28 Nov 2025, ACLED Conflict Index. Not calendar 2025. |
| E | H1 2025 only (ACCORD Q1+Q2 sums, ACLED dataset as of 1 Aug 2025). A lower bound on the year, not a total. |
| F | Q2 2025 only (South Sudan; Q1 PDF not retrievable). Table-only. |
| G | No published ACLED 2025 figure (Colombia, Haiti). |

| Crisis | ACLED figure (plotted) | Class / window | Source as stated in the dig |
|---|---|---|---|
| Afghanistan | 475 | E — H1 2025 only (Q1 301 + Q2 174) | ACCORD Q1 + Q2 via ecoi.net; ACLED dataset 1 Aug 2025 |
| Burkina Faso | 5,209 (also 3,539 H1) | B — full-year 2025, three event types only | Darkwater casualty tracker (secondary aggregation of ACLED's public Africa file, data as of week of 2026-11-21); H1 from ACCORD Q1 + Q2 |
| Chad | 247 | B — full-year 2025, three event types only | Darkwater casualty tracker (as above); no ACCORD coverage exists |
| Colombia | — | G — nothing published | No ACCORD coverage; ACLED overviews give incident detail only |
| DR Congo | 6,969 (also 3,453 H1) | B — full-year 2025, three event types only | Darkwater casualty tracker (as above); H1 from ACCORD Q1 + Q2 |
| Gaza & OPT | ~18,350 | D — 1 Dec 2024–28 Nov 2025, OPT-wide | ACLED Conflict Index, Dec 2025, via Kyiv Independent 12 Dec 2025 |
| Haiti | — | G — nothing published | ACLED LAC overviews, monthly snippets only. Vintage break: ORDEDH integration 31 Mar 2026 added 4,011 deaths (Jan 2024–Oct 2025); pre/post-break figures not comparable |
| Myanmar | over 13,700 (also ~15,100 shifted) | C — 1 Jan–28 Nov 2025 | ACLED Conflict Watchlist report, Dec 2025; shifted figure via Kyiv Independent on the Conflict Index |
| South Sudan | 927, table-only | F — Q2 2025 only | ACCORD Q2 via ecoi.net; ACLED dataset 1 Aug 2025 |
| Sudan | over 17,000 (also ~19,000 secondary) | C — 1 Jan–28 Nov 2025 | ACLED Conflict Watchlist report, Dec 2025; secondary via PRIO/The Conversation, 6 Oct 2026 (rounded) |
| Syria | ≥7,692 | C — 1 Jan–28 Nov 2025 | ACLED year review, Dec 2025 |
| Ukraine | ~78,000 | D — 1 Dec 2024–28 Nov 2025 | ACLED Conflict Index, published 11 Dec 2025 |
| Venezuela | 239 | E — H1 2025 only (Q1 137 + Q2 102) | ACCORD Q1 + Q2 via ecoi.net; ACLED dataset 1 Aug 2025. Boat-strike deaths (≥114, 2 Sep–31 Dec) NOT added |
| Yemen | 1,896 | E — H1 2025 only (Q1 952 + Q2 944) | ACCORD Q1 + Q2 via ecoi.net; ACLED dataset 1 Aug 2025 |

## Which figure is plotted where two exist

The plotted figure is the ACLED-primary near-year figure (Myanmar over
13,700; Sudan over 17,000); the secondary/shifted figure is tabled
alongside it in the comparison table. For Burkina Faso and DR Congo the
plotted figure is the full-year 3-type secondary (5,209 / 6,969) and the
H1 ACCORD figure (3,539 / 3,453) is tabled alongside it.

## Lower bounds

Partial-year figures are rigorous lower bounds, not estimates: deaths
are cumulative, so a count of events in H1 2025 cannot fall as the year
completes — the full-year total under the same counting method is at
least the H1 figure. The same holds for the "over"/"≥" near-year
figures. Multipliers and ACLED-weighted medians derived from lower-bound
figures carry the lower-bound qualifier (≥) on the page. One caveat:
ACLED revises its event data continually, so an H1 count itself can be
restated slightly in a later pull; the bound holds modulo those
revisions.

## The denominator is itself an ACLED figure

78,350 — the multiplier denominator since v1 — is the v1 ACLED Ukraine
toll. It is kept so multipliers stay comparable across versions. The
plotted Ukraine figure (~78,000, Conflict Index shifted window) is a
different ACLED Ukraine number and must never be substituted for it.
