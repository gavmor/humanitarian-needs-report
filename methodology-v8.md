# Humanitarian treemap — methodology v8

## What v8 is

v8 is a **model change**, not a page addition. Three need figures move —
the flagged fit points from the need-more-data dig
(`need-more-data-dig.md`, worked up in `flagged-fit-point-fixes.md`) —
and the page rebuilds from the new run:

- **Sudan P10 30.0 → 30.4M** — the model's low anchor was the rounding of
  the exact 2025 figure (OCHA Sudan HNRP 2025 Executive Summary, Dec 2024:
  30,440,770). No choice involved: a rounding corrected to the figure it
  rounded.
- **Yemen need is now the 2026-only spread 22.3/23.1M** — the low point
  18.6M had no source in any 2023–2026 OCHA publication. It is replaced by
  the 2026 HNRP revision (22.3M, HPC plan record as of 4 Sep 2026), so all
  three fit points are 2026 OCHA figures and the spread is revision spread
  between two 2026 publications, not measurement uncertainty.
- **Myanmar need P10 16.0 → 16.2M, P90 20.0 → 21.9M** — the 16.0M had no
  source (every 2026 source gives 16.2M, OCHA Myanmar HNRP 2026), and the
  20.0M matched the *pre-earthquake* 2025 figure (19.9M), not the revised
  21.9M (HNRP Flash Addendum, Apr 2025: 19.9M + 2.0M earthquake caseload).
  The spread is labelled as **scope disagreement**: the in-plan count over
  227 townships (16.2M) against the whole-country-equivalent count (21.9M)
  — parallel to Venezuela's definitional-disagreement spread in v7.

SLURP v5 (`humanitarian-needs-v2.5.slurp.json`, name
`humanitarian-needs-v2`, version 5, 10,000 trials, seed 1956, rho 0.5),
spec `mc-spec-v6.json`, coefficients `constrained-coeffs-v6.json`.
Every other SIP is bit-identical to SLURP v4, so every other number on
the page is unchanged. Deliverable:
`workspace/goals/humanitarian-needs-treemap/files/humanitarian-treemap.html`
(the user-facing copy; the repo page is `index.html`).
Generators: `compute_weighted_v6.py`, `compute_coupling_v6.py`,
`make_ipc_gap_v6.py`, `compute_one_picture_v8.py`, `build_treemap_v8.py`,
driven by `rebuild_all.py`. Verification: `verify_page.py` (recomputes
everything from the SLURP v5 trials and checks the HTML).
`data-v5.csv` closes the provenance gap the dig found: `data-v4.csv` had
no people-in-need rows at all for Sudan, Yemen or Myanmar; v5 adds the six
sourced fit points (two per crisis).

The v3/v4/v5/v7 background is in `methodology-v3.md` /
`methodology-v4.md` / `methodology-v5.md` / `methodology-v7.md` and is not
repeated here. This file is the v8 delta.

## The three fixes

All three fits use the same 3-term Lower(0) metalog, least squares on
ln(x) subject to M′(y) ≥ 0 on a 0.001 grid (SLSQP), as every other crisis.
Unlike the v7 Venezuela fit, none of the three was already monotone — the
unconstrained fits dipped, so the constraint binds and the analytic
quantiles deviate from the stated points by up to ~3%. That deviation is
the cost of a valid (non-decreasing) quantile function, stated here rather
than hidden; the sampled percentiles are what the page shows.

| Crisis | Fit points (P10/P50/P90) | Coefficients | Analytic vs stated | Sampled P10/P50/P90 |
|---|---|---|---|---|
| Sudan need | 30.4 / 33.7 / 33.7 | [3.507531, 0.024964, −0.041617] | +0.17% / −0.99% / +0.83% | 30.55 / 33.41 / 33.98 |
| Yemen need | 22.3 / 23.1 / 23.1 | [3.136424, 0.008538, −0.014234] | +0.06% / −0.34% / +0.29% | 22.31 / 23.02 / 23.17 |
| Myanmar need | 16.2 / 16.2 / 21.9 | [2.814169, 0.073028, 0.121746] | −2.40% / +2.96% / −0.48% | 15.81 / 16.68 / 21.78 |

### Sudan: a rounding, not a judgement

The 30.0M was the 2025 figure rounded to one significant figure; the
exact figure is 30,440,770 (OCHA Sudan HNRP 2025 Executive Summary, Dec
2024). The P50/P90 point 33.7M is the GHO 2026 headline, confirmed by the
Sudan HNRP 2026 summary (30 Mar 2026). Nothing else about Sudan changes:
its deaths distribution is untouched, and the totals move by at most
0.16% on Sudan alone.

### Yemen: the 2026-only spread (option A)

Three options were worked up; A was adopted. The 18.6M low point could
not be sourced anywhere — the nearest published figure is 2024's 18.2M —
so the choice was between replacing it with the 2024 figure (option B,
which changes essentially nothing) or with the 2026 HNRP revision 22.3M
(option A, following the model convention exactly: fit points are the
current cycle's publications). Option A collapses Yemen's spread from
~4.9M wide to ~0.85M wide: the 2026 publications agree within 0.8M, and
the sampled need range narrows to 20.06–23.32M. The narrow spread is
revision spread, not measurement uncertainty — it says OCHA's own 2026
publications agree this closely, nothing about how well 22–23M measures
the people in need. The old lower tail below 20M is gone entirely, which
is what removes Yemen from the IPC crossings (below).

### Myanmar: the scope-disagreement tail (option B)

The in-plan figure 16.2M (HNRP 2026, 227 townships) and the
whole-country-equivalent 21.9M (HNRP Flash Addendum, Apr 2025) are not
two estimates of the same quantity: the HNRP itself scopes the 2026 plan
to the townships it covers, while the 21.9M adds the earthquake caseload
the plan's scope excludes. Carrying both as P10/P50/P90 (16.2 / 16.2 /
21.9) makes the spread a statement about scope, labelled as such on the
page — the same treatment as Venezuela's definitional disagreement in v7.
Two artefacts of the fit, stated plainly:

- **The ~3% bow at the middle.** The coincident lower points (16.2 at
  both P10 and P50) force the fitted curve to bow: M(0.1) = 15.81M
  (−2.40% vs stated) and M(0.5) = 16.68M (+2.96% vs stated). The sampled
  P10/P50 are 15.81/16.68M, not 16.2/16.2M. The bow is the fit
  accommodating two equal stated points with a smooth monotone curve; it
  is not data.
- **The far tail extends to ~58M.** The sampled Myanmar need trials run
  14.87–57.83M, far past the stated P90 of 21.9M. That is the metalog's
  tail behaviour, the same phenomenon as Afghanistan's deaths tail to
  ~179,000 (v4) and Venezuela's need tail to 84.95M (v7). The published
  P10/P50/P90 are exact to the fit; the tails are where the fit goes when
  it is not pinned. One consequence on the page: in the one-picture
  scatter, one plotted Myanmar trial (56.53M) sits above the 45M axis top
  and is off-chart — emitted in the SVG, outside the viewBox, invisible.
  The axis top is unchanged from v6.

The scope-purist alternative (option A, a point at 16.2M) and the literal
fix (option C, 19.9M in place of 20.0M — which "fixes the typo" while
keeping the error, omitting the earthquake caseload) were both rejected
in the work-up; see `flagged-fit-point-fixes.md`.

## What moved (v7 → v8)

Only Sudan, Yemen, Myanmar, and the totals they feed. Everything else is
bit-identical to SLURP v4.

| | v7 | v8 |
|---|---|---|
| Sudan need P10 / P50 / P90 | 30.17 / 33.37 / 34.02 | 30.55 / 33.41 / 33.98 |
| Sudan weighted P10 / P50 / P90 | 41.84 / 62.59 / 73.47 | 42.21 / 62.82 / 73.41 |
| Yemen need P10 / P50 / P90 | 18.66 / 22.62 / 23.51 | 22.31 / 23.02 / 23.17 |
| Yemen weighted P10 / P50 / P90 | 19.01 / 23.10 / 24.09 | 22.70 / 23.49 / 23.75 |
| Myanmar need P10 / P50 / P90 | 15.81 / 16.44 / 19.94 | 15.81 / 16.68 / 21.78 |
| Myanmar weighted P10 / P50 / P90 | 16.21 / 17.10 / 21.48 | 16.21 / 17.37 / 23.44 |
| Total need P10 / P50 / P90 | 177.83 / 184.61 / 192.63 | 180.00 / 186.12 / 194.56 |
| Total weighted P10 / P50 / P90 | 212.84 / 234.61 / 250.77 | 215.04 / 236.55 / 252.73 |
| Boxes sum at medians | 231.5M | 232.4M |
| Mean sampled Spearman, 8 coupled crises | 0.4792 | 0.4792 (unchanged) |

Display consequences: Yemen's treemap tile gains a visible P10 core and
P90 frame — as a wide distribution it had a broad band; as a narrow one
its band tightens to 22.70–23.75M weighted. Myanmar's tile gains a wider
P90 frame (weighted P90 21.48M → 23.44M). Sudan's tile barely moves. In
the coupling section the three crises' conditional rows move with their
need distributions; their Spearman values are identical to v7 (Spearman
depends only on ranks, and the monotone refits preserve the need trials'
rank order within each crisis). In the one-picture scatter Yemen's cloud
collapses to a narrow band and Myanmar's stretches up to its 21.9M tail.

## The IPC section moves too — and Yemen stops crossing

The IPC section is **not** unchanged in v8, unlike in v7. All three fixed
crises have IPC points, and every gap statistic derives from the need
trials, which changed. `make_ipc_gap_v6.py` recomputes the gap from the
SLURP v5 trials instead of copying the v3 experiment results (the four
crises whose need trials did not move are cross-checked against the
vendored experiment and match exactly).

| | v7 | v8 |
|---|---|---|
| Yemen gap P10 / P50 / P90 | 0.56 / 4.52 / 5.41 | 4.21 / 4.92 / 5.07 |
| Yemen P(IPC > PiN) | 7.67% (767 trials) | 0.00% (no trial) |
| Sudan gap P10 / P50 / P90 | 10.67 / 13.87 / 14.52 | 11.05 / 13.91 / 14.48 |
| Sudan P(IPC > PiN) | 0.01% (1 trial) | 0.00% (no trial) |
| Myanmar gap P10 / P50 / P90 | 2.96 / 3.59 / 7.09 | 2.96 / 3.83 / 8.93 |
| Summed gap P10 / P50 / P90 | 13.47 / 18.33 / 23.10 | 16.24 / 19.33 / 25.25 |
| Summed gap P(total < 0) | 0.01% (trial 1374, −0.25M) | 0.00% (no negative trial) |
| DR Congo P(IPC > PiN) | 99.68% | 99.68% (unchanged) |

Yemen is no longer a crossing at all: its IPC point (18.1M) now sits
below the entire sampled need range (20.06–23.32M), so the "only other
crossing" subsection is rewritten, not updated. Sudan's single crossing
trial is gone too — but only just: its sampled need minimum is 19.54M
against the 19.5M IPC point, a 0.04M margin. The crossing's disappearance
hangs on that hair, and the page says so where Sudan is discussed. The
summed gap is positive in 100.00% of trials — the one negative trial in
v7 (trial 1374, −0.25M) does not recur. DR Congo still crosses in 99.68%
of trials: the only crossing left, and the per-crisis table remains the
picture, not the total.

## Verification

`rebuild_all.py` regenerates `weighted-v6.json`, `coupling-v6.json`,
`ipc-gap-v6.json`, `one-picture-v8.json` and `index.html` in one pass
from SLURP v5 + `mc-spec-v6.json`; running it twice reproduces all five
outputs byte-for-byte. `verify_page.py` recomputes every displayed number
from the SLURP v5 trials (weighted "lower", coupling "linear" + scipy
Spearman, IPC nearest-rank, one-picture stride-20 subsample) and checks
the HTML strings, including the three corrected fits, the IPC moves
(Yemen and Sudan at 0.00% crossings, the summed gap with no negative
trial), and the new `data-v5.csv` rows. Both exit 0; the render check
covers the treemap, coupling, one-picture, IPC sections and footnotes.

One staleness surfaced by the build, not fixed: `mc-spec-v6.json`'s
`fits.coefficients_file` still points at `constrained-coeffs-v5.json`,
while SLURP v5 was built from `constrained-coeffs-v6.json` (the three
corrected fits match that file exactly). The spec file is Phase 1's
already-pushed input and was not edited here; `verify_page.py` warns
about the stale pointer instead of failing on it.
