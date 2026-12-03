# Humanitarian treemap — methodology v2

## Why v1 is not good enough

The v1 chart (2 Dec 2026, `workspace/your_files/humanitarian-treemap.html`) multiplies one
point estimate by another point estimate, and its own footnotes list the problems: deaths
known for only 4 of 10 crises (the other six get a neutral ×1.00), the 1–2 weighting is
arbitrary, severity mixes ACLED index years (2025 for Extreme, July 2024 for High/Turbulent),
Gaza's deaths and need cover different ground, Sudan's toll depends on who counts, DRC's need
figure is unresolved (14.9M vs 18.5M), and the years mismatch (need 2026, deaths 2025).

## New data found (2 Dec 2026)

### Deaths: every crisis now has at least one figure; most have several

| Crisis | ACLED 2025 | UCDP 2025, organised violence (in-country) | UCDP battle deaths, best (low–high) | IISS Jul 2024–Jun 2025 | UN-verified / other |
|---|---|---|---|---|---|
| Ukraine | 78,350 | 90,345 | 94,741 (87,321–140,889) | 82,298 | — |
| Sudan | 18,447 | 75,174 | 12,269 battle (11,718–12,661); one-sided 62,775 | 20,198 | OWID 62,775 |
| Gaza & OPT | 16,933 (whole conflict) | 14,525 (counted under Israel: 14,563) | — | 20,990 | — |
| Myanmar | 15,468 | 2,317 | — | 16,927 | Wikipedia 15,824 |
| DR Congo | n/a | 9,172 | — | — | — |
| Syria | n/a | 3,449 | — | — | — |
| Yemen | n/a | 1,718 | — | — | — |
| Afghanistan | n/a | 332 | — | — | — |
| South Sudan | n/a | 661 | 282 battle (277–446) | — | — |
| Haiti | n/a | 2,448 | 1,211 battle (1,113–1,336) | — | BINUH 5,915+ killed in 2025; UN-verified 5,519 (Mar 2025–Jan 2026) |

Sources: UCDP via Uppsala University press release and the UCDP Battle-Related Deaths Dataset
v26.1; ACLED figures as relayed in the v1 session; IISS Armed Conflict Survey 2025;
OHCHR/BINUH for Haiti.

Two findings matter more than any single number:

1. **The spreads are enormous, and they are definitional, not errors.** Myanmar: 2,317
   (UCDP) vs 15,468–16,927 (ACLED/IISS) — a 7× spread. Sudan: 18,447 (ACLED) vs 75,174
   (UCDP) — a 4× spread. UCDP counts deaths where they happen, in three buckets (state-based
   battle deaths, non-state conflict, one-sided violence against civilians); ACLED counts
   conflict events; IISS covers Jul–Jun, not the calendar year. Averaging them into one
   number would hide exactly what a reader needs to see.
2. **One v1 "discrepancy" resolves itself.** OWID's Sudan figure of 62,775 is UCDP's
   one-sided-violence component (62,775 of the 75,174 total: 12,269 battle + 130 non-state +
   62,775 one-sided). It was never a competing total.

Also: **UCDP publishes low/best/high for each conflict** — a distribution straight from the
source (e.g. Ukraine 87,321 / 94,741 / 140,889). That is the within-source layer; the
cross-source spread is the second layer.

### Severity: replace the ACLED categories with the INFORM Severity Index

ACAPS INFORM Severity Index, September 2026 release, 0–10, monthly (not to be confused with
the annual INFORM *Risk* Index): Sudan 9.5, Myanmar 9.5, South Sudan 9.5, Yemen 9.3,
Afghanistan 9.2, DR Congo 9.2, Ukraine 9.1, Haiti 8.9, Syria 8.9. Gaza's score not yet
retrieved. This is a single current numeric scale with three components (impact, conditions
of affected people, complexity/aid access) — it replaces the mixed-year ACLED categories and
can itself be a colour scale rather than four buckets.

### Need: ranges exist too

Myanmar 16–20M disputed between agencies; Yemen 18.6–22M disputed; DRC 14.9M vs 18.5M;
Sudan 30M+ vs 33.7M. The other six have single figures — treat those as points, do not
invent spreads. (OCHA "targeted for assistance" vs "in need", e.g. Myanmar 4.9M vs 16.2M,
is coverage, not a range — do not conflate.)

### More crises available

Chad 4.0M (Concern #9), Venezuela 7.9M, Colombia 6.9M, Burkina Faso 4.4M (UN GHO 2026
top-10 list). Expanding the set is Gavin's call.

## The sipkit design — yes, it fits, with one new piece

Checked against the repo at `~/workspace/sipkit/` (main `071a7b0`):

- **What exists:** `Metalog` takes a coefficient array (2–16 terms) plus bounds
  (unbounded / lower / upper / bounded) and evaluates quantiles; `metalogBatch` in the WASM
  bridge samples a whole batch from HDR uniforms; the Gaussian copula couples dimensions
  (one varId per dimension) — the same machinery built for the BLS prototype.
- **What does not exist:** a fit-from-quantiles helper. Nothing in the kernel or the TS shell
  derives coefficients from quantile points. This is the same missing piece as the BLS
  developers prototype (still awaiting Gavin's spread choice) — one piece of new work serves
  both projects.
- **The fit is small.** The metalog quantile function is linear in its coefficients,
  `M(y) = Σ a_j g_j(y)`, so fitting coefficients to quantile points is linear least squares
  on the basis functions: normal equations plus a Cholesky solve — and the kernel already
  has a Cholesky factorisation (in `copula.rs`). New work: a `fit_from_quantiles` function
  in the kernel, a WASM endpoint, and TS shell wiring. No new math library.

### Proposed pipeline

1. Per crisis, two Metalogs: **deaths** and **need**. Quantile points come from the source
   spread: UCDP low/best/high as P10/P50/P90 where available, widened with the cross-source
   min/max as P5/P95 where they fall outside. Need likewise from agency ranges where they
   exist, a point elsewhere.
2. Sample 10,000 trials per crisis through the batch bridge (HDR uniforms → metalogBatch).
   Couple need and deaths per crisis with the Gaussian copula — they are correlated (bigger
   wars mean more need and more deaths), and the copula is already built for exactly this.
3. Weighted area per trial = need × (1 + deaths / 78,350). **Keep the v1 formula** — the
   cap stays a stated display choice; the change is that uncertainty propagates through it
   instead of being rounded away.
4. Treemap draws **median** weighted areas. Each box carries an inner core at P10 and an
   outer frame at P90 (same centre), so the interval width is visible in one static image.
   The legend gains a P10–P90 table. Alternative: a P10 / median / P90 toggle — his call.

## What v2 actually built (3 Dec 2026)

Deliverable: `workspace/your_files/humanitarian-treemap.html` (v1 backed up to
`workspace/humanitarian-treemap/humanitarian-treemap-v1.html`).
Generator: `workspace/humanitarian-treemap/build_treemap_v2.py` (reads
`weighted-v2.json`, so chart and simulation cannot drift). Data: `data-v2.csv`
(79 rows). Spec: `mc-spec-v2.json` + `mc-spec-notes.md`. Output:
`weighted-v2.json`.

### sipkit

Branch `metalog-fit` (off main `071a7b0`), **unpushed, unmerged** — new
`crates/sipkit/src/fit.rs` (`fit_from_quantiles`, least squares on the metalog
basis, normal equations + the existing Cholesky from `copula.rs`, no new
dependency), `basis_row` exposed from `metalog.rs`, Monte Carlo binary
`crates/sipkit/examples/treemap_v2.rs`, WASM endpoint `fitMetalogFromQuantiles`
(+ TS interface entry; no runner-class wrapper). `cargo test`: **39 passed,
0 failed** (incl. Ukraine UCDP points recovered within 1%). WASM node tests:
19 passed. `cargo clippy` and `cargo fmt --check` clean. Term-count default 3:
k=4 was non-monotone on the Sudan set and k=5 dipped at low y (both pinned by
tests), so exact interpolation is not automatically safe. This same helper
unblocks the BLS developers prototype; no BLS work was done.

### Monte Carlo results (10,000 trials, HDR seed 1956, copula rho 0.5)

Totals (joint, medians of the totals, not sums of medians): **need 181.0M
(P10 175.8, P90 186.1); weighted 231.0M (P10 209.3, P90 245.6)**. Boxes sum to
228.0M at their medians. v1 was 157.2M / 179.9M for ten crises; the bridge
checks: +23.2M need from the four new crises, +~24M weighted from multipliers
now above 1.00 for the six crises v1 had no deaths for, +21.3M from Sudan's
multiplier (1.24 → 1.91), −2.5M from Myanmar's median moving onto UCDP's count.

| Crisis | Need P10–P50–P90 (M) | Deaths P10–P50–P90 | × P10–P50–P90 | Weighted P10–P50–P90 (M) |
|---|---|---|---|---|
| Sudan | 30.1–33.5–34.1 | 26,074–71,334–91,858 | 1.33–1.91–2.17 | 42.0–62.9–73.2 |
| Ukraine | 10.8–10.8–10.8 | 81,684–93,254–129,558 | 2.04–2.19–2.65 | 22.1–23.6–28.7 |
| Yemen | 18.6–22.8–23.6 | 1,056–1,716–2,055 | 1.01–1.02–1.03 | 18.9–23.3–24.1 |
| Afghanistan | 22.0 | 332 | 1.00 | 22.1 |
| DR Congo | 14.6–15.1–18.6 | 7,932–9,365–29,396 | 1.10–1.12–1.38 | 16.2–17.3–24.7 |
| Syria | 16.5 | 3,148–3,450–3,758 | 1.04–1.04–1.05 | 17.2–17.2–17.3 |
| Myanmar | 15.8–16.3–20.0 | 1,750–2,171–6,207 | 1.02–1.03–1.08 | 16.2–16.9–21.6 |
| South Sudan | 9.9–10.0–10.7 | 621–660–823 | 1.01–1.01–1.01 | 10.0–10.1–10.8 |
| Venezuela | 7.9 | 2 | 1.00 | 7.9 |
| Colombia | 6.8–7.0–8.1 | 818–987–1,194 | 1.01–1.01–1.02 | 6.9–7.1–8.2 |
| Haiti | 6.4 | 2,105–2,312–3,694 | 1.03–1.03–1.05 | 6.6–6.6–6.7 |
| Burkina Faso | 4.4–4.4–4.5 | 4,277–4,502–6,257 | 1.05–1.06–1.08 | 4.6–4.7–4.8 |
| Gaza & OPT | 3.6 | 13,661–14,170–17,334 | 1.17–1.18–1.22 | 4.2–4.3–4.4 |
| Chad | 4.0–4.0–4.5 | 150–174–190 | 1.00–1.00–1.00 | 4.0–4.0–4.5 |

### Fit quality — fitted vs stated points (the smoothing cost)

The 3-term least-squares fit does not reproduce the stated points exactly.
Largest deviations: Myanmar deaths P90 fitted 6,207 vs stated 3,322 (+87%,
pulled up by the IISS 16,927 at P95); Haiti deaths P90 3,694 vs 2,587 (+43%,
pulled up by BINUH 5,915 at P95); Sudan deaths P10 26,074 vs 20,890 (+25%);
Gaza deaths P90 17,334 vs 15,244 (+14%). All other fitted quantiles are
within ~6% of stated. The chart shows fitted values and states the source
spreads in the footnotes; it does not pretend the fit reproduces the inputs.

### Judgement calls made (all stated on the chart or here)

- UCDP low/best/high = P10/P50/P90; cross-source min/max = P5/P95. Where the
  cross-source max equals the UCDP high, no P95 point was added.
- Myanmar: UCDP as central estimate, ACLED/IISS cluster as upper tail. A
  unimodal metalog cannot represent the two-cluster reality; the right-skewed
  fit is the best unimodal approximation, and the footnote says so.
- rho = 0.5 (no source estimates the need–deaths correlation).
- Denominator kept at 78,350 (v1's ACLED Ukraine toll): Ukraine's median
  multiplier is 2.19, P90 2.65 — the 1.00–2.00 cap is gone, stated on the chart.
- Afghanistan (332) and Venezuela (2) deaths fitted as degenerate two-point
  distributions — their low/high were not published in any accessible mirror.
  Immaterial to the chart (multipliers 1.004 and 1.000).
- Gaza UCDP figure is 14,563 (v26.1 as published), not the context's 14,525
  (+38, likely a version revision). Gaza's INFORM score is the Palestine
  country roll-up (8.4); the Gaza-specific September score could not be
  isolated from the ACAPS archive.
- Need: flat tails where the headline equals one end of the range (no
  extrapolation beyond published figures); single-figure crises are points.
- Rendering: P90 frames drawn as faint 1px light-grey dashes (the first pass
  used 2px dark dashes and read as stray marks crossing neighbours); inner
  cores carry no white stroke (the first pass struck through Sudan's need line).
  Venezuela/Afghanistan/Syria have no visible frame — no spread, no frame.

### What was not done

- No BLS prototype work (the helper unblocks it; the prototype still awaits
  Gavin's spread choice).
- Funding coverage is footnote-only (FTS snapshots as of ~1 Dec 2026).
- No P10/median/P90 toggle layout — the static median + core/frame design
  was built as specified.

## Still to pull (after the source decision)

- Gaza's INFORM Severity score; need ranges for South Sudan and Haiti if any exist; Chad's
  deaths (UCDP) if the set expands; Venezuela / Colombia / Burkina Faso need + deaths if the
  set expands; funding coverage per crisis (OCHA FTS: requested vs received — a possible
  second encoding, or a footnote).
- Open methodology question, not a data question: the UCDP Myanmar figure (2,317) sits 7×
  below ACLED/IISS (~15–17k). The multi-source option preserves that as spread; the
  UCDP-only option takes 2,317 at face value. Either way it must be stated on the chart,
  not averaged away.
