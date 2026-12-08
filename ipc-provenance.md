# IPC provenance

The seven IPC Phase 3+ point counts behind the IPC gap section
(`ipc-gap-v5.json`, built by `make_ipc_gap_v5.py`), and the two no-gap
figures. Transcribed exactly from `need-sources-dig.md` (2026-12-08,
working directory `~/workspace/humanitarian-treemap/`) — values not
re-derived, not changed. The dig is the only source for these figures;
they do not appear in `data-v4.csv`.

IPC counts are food insecurity only, not people-in-need counts. IPC
publishes point counts, so each is a point SIP by design — no IPC
uncertainty is carried. Where the dig gave two published counts, the
page uses their midpoint, listed below.

| Crisis | IPC Phase 3+ (M) | Source as stated in the dig | Midpoint of two published counts? |
|---|---|---|---|
| Afghanistan | 17.4 | WFP/IPC, lean season 2025–26 | — |
| Sudan | 19.5 | IPC Special Report, Jun 2026, Feb–May 2026 | — |
| Yemen | 18.1 | IPC, “need food assistance” (~18.1M in the dig) | — |
| Myanmar | 12.85 | Midpoint of 12.4–13.3M (WFP 12.4M / 13.3M “facing hunger”) | 12.4–13.3 |
| DR Congo | 26.5 | IPC Phase 3+ (28.8M forecast through Dec 2026 not used) | — |
| South Sudan | 7.8 | IPC, Apr–Jul 2026 | — |
| Haiti | 5.82 | Midpoint of 5.7–5.94M (IPC / FEWS NET) | 5.7–5.94 |

## No gap by design — reported, not computed

| Crisis | IPC figure (M) | Why no gap |
|---|---|---|
| Gaza & OPT | 1.4 — IPC Phase 3+ in Gaza, Jul–Dec 2026 | Gaza-only; the model's PiN is OPT-wide (3.6M) with no Gaza-only PiN SIP, so a gap would mix geographies. |
| Venezuela | none — 3.0–3.49M is food assistance post-earthquake, not IPC Phase 3+ | No IPC figure exists in the dig; the 3.0–3.49M figure is a different quantity and was not used. |

`verify_page.py` checks this file against `ipc-gap-v5.json`: every IPC
point and midpoint above, and both no-gap figures, must match the JSON
exactly.
