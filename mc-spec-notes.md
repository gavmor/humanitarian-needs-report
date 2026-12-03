# Monte Carlo spec — quantile-point decisions (v2)

Spec: `mc-spec-v2.json`. Seed 1956, 10,000 trials, max_deaths 78,350 (v1 constant,
ACLED Ukraine toll — kept so multipliers stay comparable with v1), rho 0.5 (global
Gaussian-copula correlation between need and deaths within each crisis; a judgement
call, documented here, not a finding).

## Scheme (from methodology-v2.md, applied uniformly)

Deaths: UCDP organised-violence low/best/high as P10/P50/P90, widened with the
cross-source min/max as P5/P95 where they fall outside the UCDP range. All UCDP
figures are v26.1 (Nations Inquiry mirror; SOTW cross-check).

Need: where two published figures exist, (P10, low), (P50, headline GHO 2026 figure),
(P90, high). Where the headline equals one end, that tail is flat — no extrapolation
beyond published figures. Single-figure crises are `need_point` constants.

## Per-crisis notes

- Sudan deaths: P5 18,447 = ACLED (cross-source min); P10 20,890 = UCDP low;
  P50 75,174 = UCDP best; P90 90,837 = UCDP high. IISS 20,198 and OWID 62,775
  (UCDP one-sided component) fall inside the fitted range. Need: 30.0 = "30M+"
  presentation; 33.7 = GHO headline.
- Yemen deaths: UCDP low/best/high only (no other 2025 source found). Need: 18.6 =
  low end of the disputed range; 23.1 = GHO headline.
- Afghanistan deaths: POINT 332 (UCDP best only; low/high not published in any
  accessible mirror). Degenerate two-point fit [[0.10,332],[0.90,332]] — the
  multiplier is 1.004 either way, so this choice is immaterial to the chart.
- Syria deaths: UCDP low/best/high only. Need: point 16.5.
- Myanmar deaths: P50 2,317 = UCDP best; P95 16,927 = IISS (cross-source max;
  ACLED 15,468 and Wikipedia 15,824 fall inside). JUDGEMENT CALL, stated on the
  chart: the fit treats UCDP as the central estimate and the ACLED/IISS cluster as
  the upper tail. A unimodal metalog cannot represent the two-cluster reality;
  the right-skewed fit is the best unimodal approximation. Need: 16.0–16.2–20.0.
- DR Congo deaths: UCDP low 8,305 / best 9,172 / high 29,659 — the high is 3x the
  best; the upper tail is genuinely wide. Need: 14.9 = GHO headline; 18.5 = UN
  dashboard figure.
- Ukraine deaths: P5 78,350 = ACLED (cross-source min); P10 83,725 = UCDP low;
  P50 90,345 = UCDP best; P90 137,336 = UCDP high; P95 140,889 = UCDP
  battle-deaths high (cross-source max). Consequence: Ukraine's median multiplier
  is ~2.15, NOT capped at 2.00 — the v1 "1.00–2.00" range no longer holds and the
  chart must say so.
- South Sudan deaths: UCDP low/best/high only. Need: 9.9 = exact HNRP figure;
  10.0 = rounded headline; 10.7 = Sida Sept 2026 mid-year analysis.
- Haiti deaths: P95 5,915 = BINUH count of people killed in 2025 (broader than
  UCDP's organised-violence definition: includes gang killings, security-force
  operations and self-defence killings). Need: point 6.4 (6,414,193 exact).
- Gaza deaths: P10/P50/P90 = UCDP (Israel) low/best/high 13,947/14,563/15,244;
  P95 20,990 = IISS (cross-source max; ACLED 16,933 whole-conflict falls inside).
  NOTE: context figure was 14,525; v26.1 as published reads 14,563 (+38, likely a
  version revision). Using v26.1.
- Chad deaths: UCDP low/best/high 150/174/190. Need: 4.0 = GHO headline; 4.5 =
  revised HNRP (4,509,014).
- Venezuela deaths: POINT 2 (UCDP best only; low/high not published). UCDP counts
  2 organised-conflict deaths; criminal homicide ~6,884/yr (OSAC 2024) is a
  different phenomenon and is NOT in the fit — footnote must state this.
- Colombia deaths: UCDP low/best/high 817/986/1,193. Need: 6.9 = GHO headline;
  8.1 = revised HNRP after the Aug 2026 earthquake addendum.
- Burkina Faso deaths: UCDP low/best/high 4,370/4,441/6,319. Need: 4.4 = GHO
  headline; 4.5 = revised HPC (4,474,321).

## What was NOT put in the fit

- Funding coverage (FTS) — in data-v2.csv as footnote material only.
- The UCDP battle-deaths low/best/high (conflict-level scope) except Ukraine's
  high 140,889 as the P95 cross-source max. Sudan's battle range (11,718–12,661)
  is a different measure from the organised-violence total and was not mixed in.
- INFORM Severity scores — these colour the chart, they are not sampled.
