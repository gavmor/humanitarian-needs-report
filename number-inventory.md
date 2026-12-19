# Displayed-number inventory — humanitarian-needs-report v16 (page v16, verifier tally 1953)

Spec for a whole-page verifier. Every number visible on the page, mapped to its
source. Status: **V** = an existing verifier check directly establishes the displayed
string; **P** = the value is established (JSON vs SLURP, or the same value in another
rendering) but the exact displayed string is not checked; **U** = no existing verifier
covers it. Verifiers in repo: `verify_page.py` (whole page, v16 — every section), plus the
older `verify_coupling_v4.py` (coupling) and `verify_ipc_v5.py` (IPC) —
both deleted in the 2026-12-19 declutter and recoverable from git history
(tag `pre-declutter-2026-12-19`), as are all other superseded vN filenames
cited below; current files carry unversioned names (`weighted.json`,
`mc-spec.json`, `data.csv`, …).

Counts (see §10 for the tally): **1,952 displayed numbers** in total.
The verifier checks 1,953: the 1-number difference is the known overweight in its
DRC "Only 32 trials" check (n=4 for a 3-number string, +1), left open — see §11 items 6
and 15. The Venezuela net overweight from item 9 is gone (see item 11).
Geometry-encoded values (tile areas, quartile-marker coordinates, gap bars, one-picture
marker positions) are counted;
the 7,000 individual scatter dots are one class, not 7,000 rows (their arrays are
checked in JSON by `verify_coupling_v4.py` check 3), and the one-picture's 7,000 cloud
dots are likewise one class (their arrays are checked in JSON by `verify_page.py`'s
DATA one-picture section). The PNG-export legend inside the
`<script>` block repeats on-page numbers and is listed once in §8 as duplicates, not
counted again. Spelled-out counts ("Fourteen crises", "thirteen coupled") are
counted as displayed numbers and marked *(word)*, including spelled numbers inside
quoted section titles ("Two counts of deaths") where they are displayed.

**v15 labels rho with its sensitivity sweep** (`methodology.md`): section 8's
rho paragraph gains the sweep sentence (2-in-3 same-side assertion; rho 0 → 0.9
moves the weighted median 237.4M → 239.3M and P90 254.2M → 258.0M; cross-crisis
independence named), numbers read from the vendored `rho-sweep.json`. Model and
every pre-existing number unchanged; +8 displayed numbers (§11 item 16).

**v14 is a reading-order restructure only** (`methodology-v14.md`): nine sections —
1 The picture (treemap + minimal legend key), 2 Why a spread not a single number
(explainer + definitions), 3 What the picture says (findings), 4 The fourteen crises
in numbers (the table, moved out of the legend), 5 Food insecurity against need
(IPC gap), 6 Two counts of deaths (comparison), 7 How need and deaths move together
(coupling, one-picture scatter folded in as its opening figure), 8 How this was built
(formula, severity, distributions, rho/totals, cross-vintage full statement, version
note), 9 Limits (9 items, was 16 footnotes) + sources. Model and every number's value
are unchanged (SLURP v8 / spec v9, same data JSONs as v13); the count drops
1,877 → 1,631 because caveats are stated once with short pointers elsewhere and the
footnote-1 changelog is deleted. The row-level sections below (§§1–9) predate the
restructure and keep their v13 organisation as the record of where each value was
established; §11 item 15 maps every moved, trimmed and deleted check to its v14 home
and reconciles the tally. `verify_page.py` checks every v15 number exactly, except
the unanchored / judgement items it reports separately (34 unanchored numbers,
1 judgement at v15).

Row-level source filenames below cite the version where each value was established
(v4–v7 files); the whole-page verifier checks the current files
(`weighted.json`, `coupling.json`, `mc-spec.json`, `ipc-gap.json`,
`one-picture.json`, `rho-sweep.json`, builder literals from
`build_treemap.py`). Four needs are
fitted cross-vintage spreads (Syria since v12; Haiti 6.0/6.4M, Gaza & OPT 3.3/3.6M
with the saturation caveat, Afghanistan 21.9/22.9M since v13; Ukraine sole
need-point; `methodology-v13.md`); the §11 item 15 reconciliation records the v14
deltas. The V/P/U split in the row tables is the v5-era classification (which
verifier covered what when they were written).

## 0. Conventions a verifier must implement

### 0.1 Percentile methods — three different ones, per section

| Section | Method | Where defined |
|---|---|---|
| Treemap / section-4 table / lede (`weighted.json`) | numpy `percentile(method="lower")` (inverted CDF) on the 10,000 SLURP trials; deaths rounded to int, need/multiplier/weighted to 2dp in the JSON | `compute_weighted.py` docstring + `pcts()`; "linear" disagrees in 4 cells (Sudan deaths P10, DR Congo deaths P90 and weighted P90, weighted-total P10) |
| Coupling (`coupling.json`) | numpy `percentile(method="linear")` for conditional P10/P50/P90, quartile cut-offs q1/q2/q3 and deaths_p50; Spearman = `scipy.stats.spearmanr` on stored trial pairs | `compute_coupling.py` |
| IPC gap (`ipc-gap.json`) | **Nearest-rank**: sorted trial `ceil(p/100*n)-1`, n=10,000; P(IPC>PiN) = mean(PiN < IPC) over trials | `make_ipc_gap.py` (true recomputation from the SLURP; Afghanistan/Haiti numbers move in v13, vendored cross-check shrinks to DR Congo + South Sudan), `verify_ipc_v5.py:pct()` |
| One picture (`one-picture.json`) | **statistics.median of the 500-point stride-20 subsample** — not a percentile of the full 10,000-trial run; the plotted marker sits at the centre of the cloud as drawn. Stored scatter rounded as in `coupling.json` (deaths 0.1, need 0.001); Venezuela stored as a cloud like any other crisis since v10 (its deaths are now a distribution) | `compute_one_picture.py` |
| ACLED dimension (`acled-deaths-source.json`, v9; combined fit v10) | **No percentile method — a point, not a distribution.** One published figure per crisis (with qualifier ≥ / ~ / "over" where the source states one); the ACLED multiplier is 1 + figure ÷ 78,350 (the v1 denominator) and the ACLED-weighted need is need P50 × that multiplier, a median only (no P10/P90, no core/frame). South Sudan's Q2-only 927 has a multiplier (≥1.0118) and a lower-bound marker since v10 — it is the combined fit's P90. | `acled-provenance.md` (the dig) → `acled-deaths-source.json`; design §3 |

A whole-page verifier must NOT use one percentile method for all three sections.
Recompute-then-compare goes SLURP → JSON (with the section's method) → HTML string
(with the section's formatting).

### 0.2 Formatting (all Python `format` specs, from `build_treemap_v14.py`)

| Number class | Display format | Tolerance rule for the verifier |
|---|---|---|
| Lede totals (millions) | `:.1f` | exact formatted string, or \|computed − shown\| < 0.05 |
| Tile need | `:.1f` + `M in need` | < 0.05 |
| Tile multiplier | `:.2f` after `×` | < 0.005 |
| Tile deaths | `:,` integer (`fmt_int`) | exact integer |
| Tile severity | `:.1f` (`severity {sev:.1f}`) | < 0.05 |
| Section-4 table need / multiplier / weighted | `:.1f` (+ `M` for need/weighted) | < 0.05 |
| Section-4 table deaths | `:,` integer | exact integer |
| Section-4 table severity | `:.1f` | < 0.05 |
| Spearman (headers + table) | `:.3f` | < 0.0005 |
| Spearman mean / Gaussian expectation | `:.4f` | < 0.00005 |
| Conditional cells (need) | `:.2f` (P50 + grey P10–P90) | < 0.005 |
| Conditional quartile cut-offs | `,.0f` integer (`Q1 < {q1:,.0f}`, `Q4 ≥ {q3:,.0f}`) | exact integer after rounding |
| Conditional Top−bottom shift | `+{shift:.2f}M` | < 0.005 |
| Scatter axis ticks, deaths | `:,` integer (powers of 10) | exact |
| Scatter axis ticks, need | `:.1f` if plotted range ≥ 1.0 else `:.2f` | < 0.05 / < 0.005 |
| IPC table PiN / gap | `:.2f` (negatives as `&minus;` entity) | < 0.005 |
| IPC table IPC point | `:.2fM` (+ `†` if midpoint) | < 0.005 |
| IPC table P(IPC>PiN) | `{100*p:.2f}%` | < 0.005 pp |
| IPC prose / chart labels | `:.2f` / `:.1f` as noted per row | per format |
| Footnote / sources integers | `:,` integer or plain | exact |
| ACLED figure (section-4 table, comparison table/chart) | as published: `:,` integer, or `over {n:,}` / `≥{n:,}` / `~{n:,}` with the qualifier | exact string incl. qualifier |
| ACLED multiplier (comparison table) | `{qualifier}{1 + acled/78350:.4f}` | exact 4dp string |
| ACLED-weighted need (section-4 table, comparison table) | `{qualifier}{need_p50 * multiplier:.2f}M` | < 0.005 |
| ACLED window / class superscript | class letter as Unicode superscript (ᴬ–ᴳ); `(H1)` / `(Q2)` labels | exact |

Rounding is Python `format` (round-half-even on the decimal representation).
Note the deliberate double rounding in the treemap: the section-4 table multiplier is **1dp**
while the tile multiplier is **2dp** off the same JSON value (Sudan 1.91 → table 1.9).
Deaths are integers already in `weighted-v4.json` (`round(v)` in `compute_weighted_v4.py`).
IPC negatives render as the `&minus;` entity, not `-`; the verifier must match
`verify_ipc_v5.py`'s `m()` helper for those strings.

### 0.3 Geometry encodings (displayed as shape, not text)

| Geometry | Encoding | Drawn iff | Tolerance |
|---|---|---|---|
| Tile area | ∝ weighted P50 (`squarify`, 880×600 canvas) | always | rect dims at 0.1 px |
| Inner core | same centre, linear scale √(P10/P50) | √(P10/P50) < 0.98 | 0.1 px |
| Dashed frame | same centre, linear scale √(P90/P50) | √(P90/P50) > 1.02 | 0.1 px |
| Quartile markers (scatter) | polyline through (deaths_p50, need_p50) per quartile, log-x / linear-y | always (single dot for Venezuela) | marker inside plot bounds (verifier check 4); exact px not checked |
| Gap bars | x = P10→P90 on −13..+16 scale, ML=150, MR=70, PW=880; dot = P50 | always | 0.15 px (`verify_ipc_v5.py` check 5) |
| One-picture cloud dots | (deaths, need) per stored trial, log–log, X 1..1,000,000 / Y 3..45M | always (1 dot for Venezuela) | 0.1 px on the stored (rounded) values |
| One-picture median markers | (subsample median deaths, subsample median need); r = 4 + 9·√(w_med / WMAX) | always | 0.1 px |
| One-picture IPC segments | vertical at median deaths, PiN median → IPC point; red iff IPC > PiN | 7 crises with an IPC count | 0.1 px |
| One-picture labels | greedy 8-candidate placement, largest markers first, no overlap | always (fallback would be a build defect) | exact pixel position |
| One-picture ACLED diamond (v9) | diamond at (ACLED deaths, median need), log-x / linear-y, half-size 9; leader line (dashed, 1.2) to the median circle; open diamond + rightward arrow iff lower bound; triangle iff shifted window | plotted ACLED figure (11 crises) | 0.1 px on the (ACLED value, need median) |
| Comparison-chart bar (v9) | x = P10→P90 on log 1..200,000 (X(v) = 150 + log10(max(v,1))/log10(200000)×540), y = row cy−5, h = 10; median tick y cy−8..cy+8 | always | 0.1 px |
| Comparison-chart marker (v9) | diamond/triangle at (ACLED value, row cy), half-size 7; lower-bound arrow at dx+9; tag text at x=700 | plotted ACLED figure; gap rows show a label, never a marker | 0.1 px |
| Scatter x-axis | log10 deaths, 2% padding each side; ticks = powers of 10 in range; Venezuela padded ±0.3 in log10 | always | tick labels exact |
| Scatter y-axis | linear need; ticks = plotted min / midpoint / max; flat need → padded axis (pad = max(0.5, 5% of value)); 1dp if range ≥ 1.0 else 2dp | always | tick labels exact |

### 0.4 Derived / computed-on-the-page values

- **Gaussian-copula expectation 0.4826** = 6/π · arcsin(0.25) = 0.4825837… → `:.4f`.
  Formula only; no data file.
- **Boxes sum to 234.3M** = Σ weighted P50 over 14 crises from `weighted.json`
  (234.30) → `:.1f`. Uses the JSON 2dp values, then rounds.
- **DRC "about 15M"** = DRC PiN P50 `:.0f` (15.22 → 15). **"1 in 13"** — gone in
  v8: Yemen's crossing rate is 0.00%, so no reciprocal is displayed (the v7
  `round(1 / 0.0767)` = 13 would now divide by zero). **Trial counts** 32 =
  `round((1−p)·10000)` off `p_ipc_gt_pin` (DRC only; Sudan and Yemen are 0 in v8).
- **Midpoint half-widths** ±0.45M (Myanmar: (13.3−12.4)/2), ±0.12M (Haiti: (5.94−5.7)/2).
- **"−0.25M" negative trial** = total gap −0.2539… → `:.2f`.

## 1. Title + lede

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 1.1 | 2026 | `<title>` + H1: "…aid in 2026, weighted by 2025…" | Year the need figures are for (`mc-spec-v4.json`: need for 2026) | U |
| 1.2 | 2025 | `<title>` + H1 (same string, twice) | Year the deaths cover (`mc-spec-v4.json`) | U |
| 1.3 | Fourteen *(word)* | Lede: "Fourteen crises" | Count of crises in `weighted-v4.json` / `mc-spec-v4.json` | U |
| 1.4 | 186.1 | Lede: "186.1 million people in need" | `weighted-v8.json` totals.need.p50 = 186.12 → `:.1f` | U |
| 1.5 | 180.0 | Lede: "P10–P90 180.0–194.6M" | totals.need.p10 = 180.00 → `:.1f` | U |
| 1.6 | 194.6 | Lede: same range | totals.need.p90 = 194.56 → `:.1f` | U |
| 1.7 | 237.5 | Lede: "The weighted total is 237.5M" | totals.weighted.p50 = 237.54 → `:.1f` | U |
| 1.8 | 212.5 | Lede: "P10–P90 212.5–255.0M" | totals.weighted.p10 = 212.46 → `:.1f` | U |
| 1.9 | 255.0 | Lede: same range | totals.weighted.p90 = 254.97 → `:.1f` | U |

Totals are medians of the per-trial joint sums across crises (not sums of medians);
see `compute_weighted_v8.py`. Lede totals at 1dp: 237.54→237.5, 254.97→255.0.
(v9 lede: 186.1 / 180.0–194.6 / 236.6 / 215.0–252.7 — the need totals are unchanged
at v10; only the weighted totals move, on the combined deaths fit; see footnote 1.)
At v9 the title and H1 name the deaths dimension: "…weighted by 2025
organised-violence deaths (UCDP)" (was "…weighted by 2025 conflict deaths"); the
lede's "death multiplier" is likewise "UCDP death multiplier". At v10 the title and
H1 read "…weighted by 2025 violence deaths (UCDP + ACLED, combined)" and the lede's
multiplier is the "combined violence-deaths multiplier". The weighted lede totals
move: 236.6→237.5, 215.0→212.5, 252.7→255.0.

## 2. Treemap tiles (text + geometry)

Tile text: need `:.1f`M, severity `:.1f` (only where it fits — the 5 tiles whose
width takes the joined line), multiplier `:.2f`, deaths integer. Source for every
cell: `weighted-v8.json` crises[] (need/deaths/multiplier p50) + severity from the
`META` literal in `build_treemap_v12.py` (see §9: 9 of 14 severities exist nowhere
else in the repo). Tile order below is the display order (weighted P50 descending).
All U — no verifier covers any tile value.

| Crisis | Need (M) | Severity | × multiplier | Deaths 2025 | Tile area (weighted P50) | Core (P10) | Frame (P90) |
|---|---|---|---|---|---|---|---|
| Sudan | 33.4 | 9.5 (shown) | 1.92 | 72,255 | 63.17M | drawn √(39.17/63.17)=0.787 | drawn √(74.90/63.17)=1.089 |
| Yemen | 23.0 | 9.3 (shown) | 1.02 | 1,716 | 23.49M | — (s10 ≥ 0.98) | — (s90 ≤ 1.02) |
| Ukraine | 10.8 | 9.1 (shown) | 2.17 | 91,943 | 23.47M | drawn √(21.76/23.47)=0.963 | drawn √(28.63/23.47)=1.104 |
| Afghanistan | 22.0 | 9.2 (in table only) | 1.00 | 331 | 22.09M | — (s10 ≥ 0.98) | — (s90 ≤ 1.02) |
| Myanmar | 16.7 | 9.5 (in table only) | 1.03 | 2,726 | 17.56M | drawn √(16.25/17.56)=0.962 | drawn √(24.58/17.56)=1.183 |
| DR Congo | 15.2 | 9.2 (in table only) | 1.12 | 9,200 | 17.41M | drawn √(15.99/17.41)=0.958 | drawn √(24.60/17.41)=1.189 |
| Syria | 15.6 | 8.9 (shown) | 1.05 | 3,566 | 16.31M | — (s10 ≥ 0.98) | drawn √(17.14/16.31)=1.025 |
| Venezuela | 12.3 | 8.5 (shown) | 1.00 | 21 | 12.35M | drawn √(7.93/12.35)=0.801 | drawn √(18.28/12.35)=1.217 |
| South Sudan | 10.0 | 9.5 (in table only) | 1.01 | 661 | 10.11M | — (s10 ≥ 0.98) | drawn √(10.80/10.11)=1.034 |
| Colombia | 7.0 | 8.5 (in table only) | 1.01 | 987 | 7.10M | — (s10 ≥ 0.98) | drawn √(8.19/7.10)=1.074 |
| Haiti | 6.4 | 8.9 (in table only) | 1.03 | 2,368 | 6.59M | — (s10 ≥ 0.98) | — (s90 ≤ 1.02) |
| Burkina Faso | 4.4 | 8.4 (in table only) | 1.06 | 4,551 | 4.68M | — (s10 ≥ 0.98) | — (s90 ≤ 1.02) |
| Gaza & OPT | 3.6 | 8.4 (in table only) | 1.19 | 14,575 | 4.27M | — (s10 ≥ 0.98) | drawn √(4.46/4.27)=1.022 |
| Chad | 4.0 | 8.4 (in table only) | 1.00 | 175 | 4.06M | — (s10 ≥ 0.98) | drawn √(4.51/4.06)=1.054 |

Text numbers in this table: 47 (unchanged — the same 5 tiles show severity:
Sudan, Ukraine, Yemen, Syria, Venezuela). Geometry numbers: 14 tile areas + 5 cores
(Sudan, Ukraine, DR Congo, Myanmar, Venezuela — Yemen's core is gone: its s10 is
0.983 ≥ 0.98) + 10 frames (those 5 plus South Sudan, Colombia, Chad, Syria, Gaza &
OPT — Syria's frame is new in v10: its weighted P90 rises 4.8% on the combined
deaths fit, s90 1.002 → 1.025; Gaza & OPT's is new too, s90 1.016 → 1.022) = 29.
Section total 74 → 76. Tile order changed: Yemen (23.49M) now sits above Ukraine
(23.47M), and Myanmar (17.56M) above DR Congo (17.41M).
Core/frame presence verified against the s10<0.98 / s90>1.02 rules
and the rect sizes in the HTML; the verifier's tile-geometry check recomputes every
core/frame ratio from `weighted-v8.json`.
Small-tile detail lines: Colombia and Gaza & OPT and Chad show "×1.01" / "×1.19" / "×1.00"
with the deaths figure on a second line ("987", "14,575", "175"); Venezuela shows
"×1.00 · 21 violence deaths in 2025 (combined)".
At v10 the detail strings name the dimension: "violence deaths in 2025 (combined)" /
"violence deaths (combined)" (was "organised-violence deaths in 2025" /
"organised-violence deaths").

## 3. Legend ("How to read it")

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 3.1 | 0 | Legend intro: "INFORM Severity Index (ACAPS, September 2026), 0–10" | Scale bounds (ACAPS INFORM 0–10) | U |
| 3.2 | 10 | Same string | Same | U |
| 3.3 | 2026 | Same string ("September 2026") | ACAPS release date; `data-v4.csv` severity rows | U |
| 3.4 | 78,350 | Formula: "Weighted area = need × (1 + deaths ÷ 78,350)" | `mc-spec-v4.json` max_deaths = 78350 (Ukraine ACLED toll, P05 of Ukraine deaths quantiles) | U |
| 3.5 | 78,350 | Formula, 2nd sentence: "78,350 is Ukraine's 2025 toll as counted by ACLED" | Same | U |
| 3.6 | 2025 | Same sentence | Year of the toll | U |
| 3.7 | 1.00 | "It is no longer a 1.00–2.00 scale" | v1 scale bounds (historical; v1 normaliser) | U |
| 3.8 | 2.00 | Same string | Same | U |
| 3.9 | 2.17 | "Ukraine's median multiplier is 2.17" | `weighted-v8.json` Ukraine multiplier.p50 = 2.17 | U |
| 3.10 | 8.0 | Ramp left end | Scale bounds | U |
| 3.11 | 10.0 | Ramp right end | Scale bounds | U |
| 3.12 | 8.4 | Ramp label: "all fourteen crises score 8.4–9.5" | Min of the 14 META severities (Burkina Faso / Gaza / Chad 8.4) | U |
| 3.13 | 9.5 | Same label | Max of the 14 META severities (Sudan / Myanmar / South Sudan 9.5) | U |
| 3.14 | fourteen *(word)* | Same label | Count of crises | U |
| 3.15 | single *(word)* | v9 intro: "…except the ACLED deaths column, which is a single published figure per crisis with its coverage class as a superscript…, and the ACLED-weighted column, which is a median only: a point has no P10/P90, so none is shown" | `acled-deaths-source.json`: one figure per crisis | U |

The v9 formula sentence ("The ACLED-weighted column uses the same denominator and
the same formula, with the ACLED point in place of the UCDP distribution — so it
rescales the need figure without changing its shape") displays no numeral: +0.
Legend prose total 14 → 15.
The v10 formula adds one clause — "It is also Ukraine's P05 anchor in the combined
deaths fit" — which displays no new numeral (78,350 already counted at 3.4/3.5;
P05 is a label), and the ACLED-weighted sentence is now "with the ACLED point
alone in place of the combined distribution — a counterfactual weighting, not a
second model" (no numeral). The v10 intro adds "Deaths are the combined
violence-deaths distribution (UCDP organised violence + ACLED political violence,
combined) except where a column says otherwise" (no numeral). Legend prose total
stays 15.

The v11 legend adds **+10**: the span-framing sentence (+3) and the "Using the
spread" paragraph (+7).

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 3.16 | two *(word)* | v11 span framing: "Spanning the two definitions is deliberate" | — | U |
| 3.17 | two *(word)* | v11 span framing: "It is not a claim that the two counts estimate one death toll" | — | U |
| 3.18 | one *(word)* | Same sentence ("estimate one death toll") | — | U |
| 3.19 | 10,727 | v11 "Using the spread": "Myanmar's fitted P90 is 10,727 deaths" | `weighted-v8.json` Myanmar deaths.p90 = 10727 | U |
| 3.20 | 13,700 | Same paragraph: "the published ACLED figure is at least 13,700" | `acled-deaths-source.json` Myanmar plotted_value = 13700 | U |
| 3.21 | 17,000 | Same paragraph: "Sudan's deaths run from at least 17,000 to 90,837" | `acled-deaths-source.json` Sudan plotted_value = 17000 | U |
| 3.22 | 90,837 | Same sentence ("to 90,837") | `data.csv` Sudan deaths organised violence high estimate = 90837 | U |
| 3.23 | 72,255 | Same paragraph: "the fitted median (72,255)" | `weighted-v8.json` Sudan deaths.p50 = 72255 | U |
| 3.24 | 1.00 | Same paragraph: "Venezuela's combined multiplier is ~1.00" | `weighted-v8.json` Venezuela multiplier.p50 = 1.0 | U |
| 3.25 | 6,884 | Same paragraph: "criminal homicide runs ~6,884 a year" | `data.csv` Venezuela intentional homicides (comparability anchor) = 6884 | U |

Legend prose total at v11: **25** (15 + 10); legend section total 221 → **231**.

### 3b. Legend table — one row per crisis: need P50 (P10–P90), deaths P50 (P10–P90),
multiplier P50 (P10–P90) at **1dp**, weighted P50 (P10–P90), severity. All from
`weighted-v8.json` crises[] except severity (`META` literal). 13 numbers × 14 crises = 182. All U.
Row order is weighted-P50 descending (Yemen now above Ukraine; Myanmar above DR Congo).

v9 adds two columns — **ACLED deaths 2025** (the published figure + coverage-class
superscript; 1 number where a figure is shown, 0 for the two gaps) and **ACLED-weighted**
(the median only, `:.2f`M; 1 number where shown, 0 where no multiplier exists).
12 ACLED cells + 11 weighted cells = **+23**. Legend table total 182 → 205; legend
section total 196 → 220.

| Crisis | In need (M) | Deaths 2025 | × | Weighted (M) | ACLED deaths 2025 | ACLED-weighted | Sev. |
|---|---|---|---|---|---|---|---|
| Sudan | 33.4 (30.6–34.0) | 72,255 (18,311–94,879) | 1.9 (1.2–2.2) | 63.2 (39.2–74.9) | over 17,000ᶜ | ≥40.66M | 9.5 |
| Yemen | 23.0 (22.3–23.2) | 1,716 (1,056–2,055) | 1.0 (1.0–1.0) | 23.5 (22.7–23.8) | 1,896ᴱ (H1) | ≥23.58M | 9.3 |
| Ukraine | 10.8 (10.8–10.8) | 91,943 (79,518–129,376) | 2.2 (2.0–2.6) | 23.5 (21.8–28.6) | ~78,000ᴰ | ~21.55M | 9.1 |
| Afghanistan | 22.0 (22.0–22.0) | 331 (180–852) | 1.0 (1.0–1.0) | 22.1 (22.1–22.2) | 475ᴱ (H1) | ≥22.13M | 9.2 |
| Myanmar | 16.7 (15.8–21.8) | 2,726 (2,077–10,727) | 1.0 (1.0–1.1) | 17.6 (16.2–24.6) | over 13,700ᶜ | ≥19.60M | 9.5 |
| Syria | 15.6 (15.6–15.6) | 3,566 (3,058–7,758) | 1.1 (1.0–1.1) | 16.3 (16.2–17.1) | ≥7,692ᶜ | ≥17.13M | 8.9 |
| DR Congo | 15.2 (14.6–18.5) | 9,200 (6,979–29,404) | 1.1 (1.1–1.4) | 17.4 (16.0–24.6) | 6,969ᴮ | 16.57M | 9.2 |
| Venezuela | 12.3 (7.9–18.2) | 21 (2–232) | 1.0 (1.0–1.0) | 12.3 (7.9–18.3) | 239ᴱ (H1) | ≥12.37M | 8.5 |
| South Sudan | 10.0 (9.9–10.7) | 661 (620–923) | 1.0 (1.0–1.0) | 10.1 (10.0–10.8) | 927ᶠ | ≥10.14M | 9.5 |
| Colombia | 7.0 (6.8–8.1) | 987 (818–1,194) | 1.0 (1.0–1.0) | 7.1 (6.9–8.2) | — | — | 8.5 |
| Haiti | 6.4 (6.4–6.4) | 2,368 (2,164–3,761) | 1.0 (1.0–1.1) | 6.6 (6.6–6.7) | — | — | 8.9 |
| Burkina Faso | 4.4 (4.4–4.5) | 4,551 (4,275–6,237) | 1.1 (1.1–1.1) | 4.7 (4.6–4.8) | 5,209ᴮ | 4.70M | 8.4 |
| Gaza & OPT | 3.6 (3.6–3.6) | 14,575 (13,869–18,637) | 1.2 (1.2–1.2) | 4.3 (4.2–4.5) | ~18,350ᴰ | ~4.44M | 8.4 |
| Chad | 4.0 (4.0–4.5) | 175 (150–248) | 1.0 (1.0–1.0) | 4.1 (4.0–4.5) | 247ᴮ | 4.06M | 8.4 |

The `(H1)` label digits are not counted (inventory §11 item 10: label
digits never count). The class superscripts are letters, not numbers. The weighted
cells are medians only — a point has no P10/P90, so no interval is shown, and the
qualifier (≥ / ~) carries over from the figure. South Sudan's Q2-only 927 now has
a weighted cell (≥10.14M): it is the combined fit's P90, so it is plotted and
given a multiplier on the same rules as the other fitted crises (v10, reversing
v9's table-only call). Legend table total 205 → 206; legend section total
220 → 221.

Note the 1dp/2dp split: table multiplier Sudan 1.9 (1.3–2.2) vs tile ×1.91 — same JSON
value 1.91/1.33/2.17. Rounding traps: Sudan need P10 30.55→30.6 (the binary value is just above
30.55, so `:.1f` rounds up); DR Congo weighted P90 24.51→24.5; Chad need P50
4.05→4.0 in the table (JSON 4.05, `:.1f` → 4.0 — Python round-half-even on the
binary value).

## 4. "The coupling, shown"

### 4a. Intro prose

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 4a.1 | 0.5 | "Gaussian copula at rho = 0.5" | `mc-spec-v4.json` rho = 0.5; `weighted-v4.json` rho; `coupling-v4.json` (copula assumption) | U |
| 4a.2 | 0.34 | "The v2 fits broke that link (sampled Spearman 0.34)" | v2 mean Spearman 0.3410 — `methodology-v3.md:50,97` only; NOT recomputable from `humanitarian-needs-v2.2.slurp.json` (that file already carries the constrained refit; its 8-crisis mean Spearman is 0.4792) | U |
| 4a.3 | — | "the v3 refit restores it" — **no numeral displayed** (corrected 2026-12-08; see §11 item 6). The 0.48 lives in footnote 1 ("the sampled Spearman recovers to 0.48") and in §4d prose as 0.4826, not in this sentence. | v3 mean 0.4792 — `methodology-v3.md:101`, `coupling-v4.json` spearman_mean | — |
| 4a.4 | eight *(word)* | "the eight coupled crises are untouched" | `coupling-v4.json` coupled_crises (8) | U |
| 4a.5 | 10,000 | "computed from the 10,000 stored trials in humanitarian-needs-v2.5.slurp.json" | SLURP `PM_Trials` = 10000 | U |
| 4a.6 | 7.9–18.2 | v7 only — replaced by 4a.8 in v8: "v7 changes Venezuela's need, now a distribution (7.9–18.2M)" | `weighted-v5.json` Venezuela need P10/P90 (sampled 7.93/18.17); stated points `mc-spec-v5.json` 7.9/18.2 | U |
| 4a.7 | 16.5 / 15.6 | v7 only — replaced by 4a.8 in v8: "and Syria's need point (16.5M → 15.6M)" | `weighted-v5.json` Syria need P50 15.6 (was 16.5); OCHA HNRP revision 2 Apr 2026 | U |
| 4a.8 | three *(word)* + 30.0 / 30.4 / 18.6 / 2026 / 22.3 / 20.0 / 21.9 | v8: "v8 corrects three need fits — Sudan's low anchor 30.0M → 30.4M, Yemen's low point 18.6M replaced by the 2026 HNRP revision 22.3M, Myanmar's tail 20.0M → 21.9M" — 8 numerals (the verifier weights this check 8) | `data.csv` need rows; `mc-spec-v6.json` need_quantiles | U |

Intro prose total at v8: **12** (4a.1, 4a.2, 4a.4, 4a.5, 4a.8 ×8). The v7 rows
4a.6–4a.7 (7.9–18.2, 16.5/15.6) are gone in v8, replaced by 4a.8; net +4 over the
v7 total of 8. The verifier's intro checks weight the same 12 (its v8 check covers
4a.8 as n=8).

| 4a.9 | nine *(word)* + 0.4762 + eight *(word)* | v10: "Venezuela gains a deaths distribution, so nine crises are coupled and its Spearman is 0.4762, and the eight previously coupled crises' Spearman values are identical to v9" — 3 numerals (the verifier weights this check 2: it counts "nine" and 0.4762 in one fragment and "eight" is inside the second fragment it does not weight separately — an undercount of 1, see §11 item 11) | `coupling-v8.json` coupled_crises (9), per_crisis[Venezuela].spearman = 0.476222… → `:.4f`; the eight previously coupled identical to v9 to 5 decimals | U |

Intro prose total at v10: **15** (4a.1, 4a.2, 4a.4, 4a.5, 4a.8 ×8, 4a.9 ×3).

### 4b. Scatter intro prose

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 4b.1 | 20th | "Each panel shows every 20th trial" | `coupling-v4.json` scatter_stride = 20 | U |
| 4b.2 | 500 | "500 of the 10,000 per crisis, as stored" | `coupling-v4.json` scatter arrays, len 500 each (checked in JSON, not the HTML string) | P |
| 4b.3 | 10,000 | Same sentence | SLURP trials | U |
| 4b.4 | 10,000 | "computed from all 10,000 trials" (quartile medians) | SLURP trials | U |
| 4b.5 | five *(word)* | "The five horizontal lines are the crises whose need is a point" | `coupling-v4.json` degenerate need-point kind (5: Syria, Ukraine, Haiti, Gaza & OPT, Afghanistan) | U |
| 4b.6 | 2 / 232 | v10: "No crisis has point-valued deaths any more: Venezuela's deaths are a distribution since v10 (combined fit, sampled P10 2 to P90 232), so its panel is a cloud, not a line" — 2 numerals displayed (the verifier weights this check 2) | `coupling-v8.json` Venezuela coupled kind; sampled deaths P10/P90 2/232 | U |
| 4b.7 | No *(word: zero)* | v7: "No crisis is a point in both dimensions any more" — the sentence states a zero count, weighted 1 like the other word-counts | `coupling-v5.json` degenerate (no both-points kind) | U |

Scatter-intro total at v10: **8** (4b.1–4b.5, 4b.6 ×2, 4b.7). The verifier's
scatter-intro weights total 6 (3 + 1 + 2): it counts the second 10,000 (4b.4)
once, inside its method-note check (§4f) via a whole-page match; it weights
4b.6 as 2; and it counts 4b.7 under its "coupling intro" check — attribution
differences, not total differences; see §11 item 6.

### 4c. Scatter panels — headers, axis ticks, quartile markers

Per panel: header Spearman (`:.3f`, coupled) or "n/a" (degenerate); "500 plotted trials";
x-ticks = powers of 10 in the padded log range of the plotted deaths; y-ticks = plotted
need min / midpoint / max (flat need → padded axis). Marker polyline = (deaths_p50,
need_p50) per quartile from `coupling-v8.json` per_crisis[].need_given_deaths_quartile.
Panel order: 9 coupled, then 5 need-point (Syria, Ukraine, Haiti, Gaza & OPT,
Afghanistan). Venezuela is the ninth coupled panel (since v10).

| Panel | Header Spearman | Plotted | X ticks (deaths) | Y ticks (need, M) | Marker Q1→Q4 (deaths_p50, need_p50) |
|---|---|---|---|---|---|
| Sudan | 0.476 | 500 | 10,000, 100,000 | 25.9, 30.1, 34.3 | (22,146, 32.29); (57,073, 33.22); (83,965, 33.58); (94,801, 33.90) |
| Yemen | 0.452 | 500 | 355, 2,637 | 21.1, 22.1, 23.2 | (1,129, 22.75); (1,570, 22.97); (1,835, 23.07); (2,030, 23.14) |
| Myanmar | 0.481 | 500 | 10,000, 100,000 | 15.5, 36.0, 56.5 | (2,080, 15.92); (2,352, 16.46); (3,433, 17.00); (8,932, 18.43) |
| DR Congo | 0.489 | 500 | 10,000, 100,000 | 14.5, 20.5, 26.5 | (7,025, 14.72); (8,030, 15.03); (11,207, 15.42); (25,135, 16.49) |
| South Sudan | 0.482 | 500 | 580, 1,878 | 9.8, 11.0, 12.1 | (620, 9.90); (638, 9.97); (700, 10.07); (882, 10.27) |
| Chad | 0.473 | 500 | 117, 478 | 3.9, 5.0, 6.0 | (152, 3.98); (166, 4.02); (187, 4.08); (237, 4.21) |
| Colombia | 0.496 | 500 | 424, 1,821 | 6.7, 9.8, 13.0 | (834, 6.84); (946, 6.94); (1,032, 7.10); (1,168, 7.43) |
| Burkina Faso | 0.483 | 500 | 4,070, 12,233 | 4.38, 4.53, 4.69 | (4,276, 4.39); (4,394, 4.40); (4,818, 4.42); (6,004, 4.44) |
| Syria | n/a | 500 | 2,775, 31,191 | 14.8, 15.6, 16.4 | (3,060, 15.60); (3,273, 15.60); (4,057, 15.60); (6,906, 15.60) |
| Ukraine | n/a | 500 | 65,431, 256,332 | 10.3, 10.8, 11.3 | (80,342, 10.80); (87,568, 10.80); (97,796, 10.80); (123,959, 10.80) |
| Haiti | n/a | 500 | 2,071, 9,158 | 5.9, 6.4, 6.9 | (2,165, 6.40); (2,253, 6.40); (2,568, 6.40); (3,549, 6.40) |
| Gaza & OPT | n/a | 500 | 13,281, 30,924 | 3.10, 3.60, 4.10 | (13,872, 3.60); (14,181, 3.60); (15,211, 3.60); (18,046, 3.60) |
| Afghanistan | n/a | 500 | 100, 1,000, 10,000 | 20.9, 22.0, 23.1 | (192, 22.00); (280, 22.00); (400, 22.00); (765, 22.00) |
| Venezuela | 0.476 | 500 | 0, 1, 10, 100, 1,000, 10,000 | 4.2, 24.8, 45.3 | (3, 10.20); (12, 11.69); (37, 12.88); (182, 14.94) — a real cloud since v10 (was a single dot at (2, 12.33M)) |

Status per panel element:
- **Header Spearman (9 coupled): P.** Value verified only via the table-cell check
  (`verify_coupling_v4.py` check 1 looks for `>0.476<`, which matches the table cell,
  not the header string `Spearman 0.476 &middot;`). Same JSON field, same formatting.
  (The whole-page verifier checks the header string exactly — V in its scheme —
  but this inventory keeps the v5-era P here; the §10 V total counts it V.)
- **Header "n/a" (5 degenerate): V** (regex check 7, panel-header form).
- **"500 plotted trials" (14 panels at v7): P.** `verify_coupling_v4.py` check 3 verifies
  `len(scatter)==500` and every-20th-trial equality in JSON, not the HTML string.
  The whole-page verifier counts the "500" inside each panel-header check (coupled
  headers n=2, degenerate headers n=1).
- **Axis ticks (all panels): U.** Derived from `coupling-v4.json` scatter min/max
  (x: powers of 10 in padded log range; y: plotted need min/mid/max, or padded axis
  for flat need) — no verifier checks any tick label.
- **Marker coordinates: P for the 9 coupled** (deaths_p50 + need_p50 verified in JSON vs
  SLURP by check 2; pixel positions only bounds-checked by check 4, never exact);
  **U for the 5 degenerate** (check 2's JSON loop is coupled-only; only the flat need
  values are checked, via the flat-cell string).
- **Venezuela quartile polyline at v10 (was a single dot at (2, 12.33)):** the polyline's
  8 coordinates (4 points × x, y) are geometry numbers, U; the deaths_p50 values are
  the same numbers the conditional table's cut-offs bound.
- **Scatter dots themselves: 500 per panel × 14 = 7,000 plotted points.** JSON arrays
  verified vs SLURP (check 3, atol 0.06); SVG `<circle>` coordinates in the HTML are
  **U** (never compared to the JSON).

### 4d. Spearman table + prose

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 4d.1 | 0.5 | Prose: "The Gaussian copula at rho = 0.5 implies 0.4826" | `mc-spec-v4.json` rho | U |
| 4d.2 | 0.4826 | Same sentence + table row "Gaussian-copula expectation at rho = 0.5" | 6/π·arcsin(0.25) = 0.4825837… → `:.4f`; `coupling-v4.json` gaussian_expectation_rho_0.5 (formula, no data file) | U |
| 4d.3 | ±0.01 | "sampling noise is about ±0.01" | Judgement, no source (not computed anywhere in repo) | U |
| 4d.4 | 0.452 | "Yemen is the lowest at 0.452" | `coupling-v4.json` Yemen spearman 0.45238… → `:.3f` (same value V in the table) | P |
| 4d.5 | 0.496 | "Colombia the highest at 0.496" | Colombia spearman 0.49647… → `:.3f` (same value V in the table) | P |
| 4d.6 | Five *(word)* | "Five crises are shown in degenerate form" | `coupling-v8.json` degenerate (5) | U |
| 4d | 0.476 | Table: Sudan sampled Spearman | `coupling-v8.json` per_crisis[Sudan].spearman = 0.476322 → `:.3f`; recomputed from SLURP by verifier check 1 | V |
| 4d | 0.452 | Table: Yemen sampled Spearman | `coupling-v8.json` per_crisis[Yemen].spearman = 0.452386 → `:.3f`; recomputed from SLURP by verifier check 1 | V |
| 4d | 0.481 | Table: Myanmar sampled Spearman | `coupling-v8.json` per_crisis[Myanmar].spearman = 0.480642 → `:.3f`; recomputed from SLURP by verifier check 1 | V |
| 4d | 0.489 | Table: DR Congo sampled Spearman | `coupling-v8.json` per_crisis[DR Congo].spearman = 0.488803 → `:.3f`; recomputed from SLURP by verifier check 1 | V |
| 4d | 0.482 | Table: South Sudan sampled Spearman | `coupling-v8.json` per_crisis[South Sudan].spearman = 0.482463 → `:.3f`; recomputed from SLURP by verifier check 1 | V |
| 4d | 0.473 | Table: Chad sampled Spearman | `coupling-v8.json` per_crisis[Chad].spearman = 0.473063 → `:.3f`; recomputed from SLURP by verifier check 1 | V |
| 4d | 0.496 | Table: Colombia sampled Spearman | `coupling-v8.json` per_crisis[Colombia].spearman = 0.496476 → `:.3f`; recomputed from SLURP by verifier check 1 | V |
| 4d | 0.483 | Table: Burkina Faso sampled Spearman | `coupling-v8.json` per_crisis[Burkina Faso].spearman = 0.483213 → `:.3f`; recomputed from SLURP by verifier check 1 | V |
| 4d | n/a | Table: Syria (need is a point) | `coupling-v4.json` per_crisis[Syria].spearman = null; verifier check 7 regex | V (marker) |
| 4d | n/a | Table: Ukraine (need is a point) | `coupling-v4.json` per_crisis[Ukraine].spearman = null; verifier check 7 regex | V (marker) |
| 4d | n/a | Table: Haiti (need is a point) | `coupling-v4.json` per_crisis[Haiti].spearman = null; verifier check 7 regex | V (marker) |
| 4d | n/a | Table: Gaza & OPT (need is a point) | `coupling-v4.json` per_crisis[Gaza & OPT].spearman = null; verifier check 7 regex | V (marker) |
| 4d | n/a | Table: Afghanistan (need is a point) | `coupling-v4.json` per_crisis[Afghanistan].spearman = null; verifier check 7 regex | V (marker) |
| 4d | 0.476 | Table: Venezuela sampled Spearman | `coupling-v8.json` per_crisis[Venezuela].spearman = 0.476222 → `:.3f`; recomputed from SLURP by verifier check 1 | V |
| 4d | 0.4788 | Table: "Mean, 9 coupled crises" 0.4788 | Mean of the 9 Spearman values = 0.478843 → `:.4f`; verifier check 1 | V |

### 4e. Conditional table — need P10 / median / P90 in each deaths quartile

Cut-offs: `Q1 < {q1:,.0f}`, `Q4 ≥ {q3:,.0f}` from `deaths_quartiles` (linear percentiles).
Cells: `{p50:.2f} ({p10:.2f}–{p90:.2f})`. Shift: `+{Q4 p50 − Q1 p50:.2f}M`.
Status: coupled **P50 cells + cut-offs V** (verifier check 2); coupled **P10/P90 cells P**
(JSON vs SLURP verified, HTML strings not checked); **shifts U**; degenerate **flat cells V**
(check 7 flat-string), **cut-offs + shifts U** (check 2 loop is coupled-only).

| Crisis | Q1 < | Q4 ≥ | Q1 need P10/P50/P90 | Q2 need P10/P50/P90 | Q3 need P10/P50/P90 | Q4 need P10/P50/P90 | Top−bottom |
|---|---|---|---|---|---|---|---|
| Sudan | 40,409 | 91,545 | 28.95/32.29/33.84 | 30.57/33.22/33.97 | 31.48/33.58/33.98 | 32.56/33.90/33.99 | +1.62M |
| Yemen | 1,388 | 1,932 | 21.91/22.75/23.14 | 22.32/22.97/23.16 | 22.50/23.07/23.17 | 22.79/23.14/23.17 | +0.39M |
| Myanmar | 2,154 | 4,850 | 15.79/15.92/18.10 | 15.81/16.46/20.05 | 15.83/17.00/21.69 | 16.00/18.43/25.57 | +2.51M |
| DR Congo | 7,355 | 15,052 | 14.63/14.72/16.18 | 14.64/15.03/17.27 | 14.66/15.42/18.47 | 14.77/16.49/20.74 | +1.77M |
| South Sudan | 624 | 764 | 9.88/9.90/10.21 | 9.89/9.97/10.45 | 9.89/10.07/10.68 | 9.91/10.27/11.12 | +0.37M |
| Chad | 159 | 205 | 3.96/3.98/4.19 | 3.96/4.02/4.32 | 3.96/4.08/4.50 | 3.99/4.21/4.78 | +0.24M |
| Colombia | 898 | 1,086 | 6.81/6.84/7.27 | 6.81/6.94/7.64 | 6.82/7.10/8.08 | 6.86/7.43/8.81 | +0.59M |
| Burkina Faso | 4,306 | 5,236 | 4.39/4.39/4.43 | 4.39/4.40/4.47 | 4.39/4.42/4.50 | 4.40/4.44/4.55 | +0.05M |
| Syria | 3,120 | 4,947 | 15.60/15.60/15.60 | 15.60/15.60/15.60 | 15.60/15.60/15.60 | 15.60/15.60/15.60 | +0.00M |
| Ukraine | 83,939 | 106,560 | 10.80/10.80/10.80 | 10.80/10.80/10.80 | 10.80/10.80/10.80 | 10.80/10.80/10.80 | +0.00M |
| Haiti | 2,189 | 2,903 | 6.40/6.40/6.40 | 6.40/6.40/6.40 | 6.40/6.40/6.40 | 6.40/6.40/6.40 | +0.00M |
| Gaza & OPT | 13,957 | 16,205 | 3.60/3.60/3.60 | 3.60/3.60/3.60 | 3.60/3.60/3.60 | 3.60/3.60/3.60 | +0.00M |
| Afghanistan | 238 | 514 | 22.00/22.00/22.00 | 22.00/22.00/22.00 | 22.00/22.00/22.00 | 22.00/22.00/22.00 | +0.00M |
| Venezuela | 7 | 70 | 6.29/10.20/14.42 | 7.87/11.69/16.27 | 9.00/12.88/17.99 | 10.49/14.94/22.03 | +4.74M |

Conditional-table total at v10: **210** (14 rows × 15). Venezuela is a normal coupled
row since v10 (Q1 < 7 / Q4 ≥ 70, gradient +4.74M — the steepest on the page); the
need cells are bit-identical to v9 for the 8 previously coupled crises and the 5
need-point rows, and only the deaths cut-offs moved. The verifier weights the table
212 (14 × 15 + a separate Venezuela check n=2): the Venezuela check's 2 numerals
(the Q1/Q4 medians 10.20/14.94) are counted twice across its generic-row and extra
checks — a verifier overweight of 2 on the table, exactly offset by the
scatter-Venezuela sentence underweight (n=2 for 3 numerals, −1) and the coupling-intro
undercount (n=2 for 3 numerals, −1); see §11 items 9 and 11.

Prose (conditional intro): "Quartiles are quarters of the 10,000 deaths trials, ranked;
each holds exactly 2,500 trials" — **10,000 U, 2,500 U** (2,500 = 10000/4, by construction).
"Venezuela's need P90 goes from 14.42M in the bottom deaths quartile to 22.03M in the
top" — **14.42 / 22.03: P** (JSON values verified vs SLURP by check 2; the prose
strings are not checked). Myanmar's and DR Congo's lifts are unchanged from v9.

### 4f. Coupling method note

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 4f.1 | 6 | "6/π · arcsin(0.25) = 0.4826" | Spearman-from-rho formula for a Gaussian copula | U |
| 4f.2 | 0.25 | Same formula (ρ/2) | ρ = 0.5 | U |
| 4f.3 | 0.4826 | Same formula | 6/π·arcsin(0.25) = 0.4825837… | U |
| 4f.4 | 0.5 | "what rho = 0.5 implies for a Spearman" | `mc-spec-v4.json` rho | U |

| 4f.5 | 1,303,805 | v10: "Venezuela's panel spans its fitted range, so its far tail (sampled max 1,303,805 deaths) stretches its axis far past the visible mass of the cloud" | `coupling-v8.json` per_crisis[Venezuela].deaths_range[1] = 1,303,804.65… → `:,` | U |

Method-note total: **5**. An earlier version of this table listed a different fifth row,
"10,000 — 'computed from all 10,000 trials'": that string occurs exactly once on
the page, in the scatter intro, where §4b.4 already counts it — the method note
itself displays no 10,000 (corrected 2026-12-08; see §11 item 6). The verifier's
method-note check still weights 5, borrowing that occurrence via a whole-page
match.

### 4g. Coupling end paragraph (v10) — Venezuela has a coupling row

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 4g.1 | two *(word)* | "The comparison section below is the record of the two source counts the combination spans" | The UCDP and ACLED dimensions (§5) | U |

End-paragraph total: **1**. The paragraph states Venezuela now has a coupling row like
any other crisis and the section covers the combined deaths distribution throughout.
Coupling section total 458 → 472 (intro +3, scatter-intro −1, panels +5 — header
Spearman +1, Venezuela x-ticks +4 — marker geometry +6, Spearman table +1, method
note +1, end paragraph −1).

## 5. Comparison — "A second count of deaths" (v10 reframe)

A section between the coupling and IPC sections. Two death counts, never merged:
UCDP organised violence against ACLED political violence (one published point per
crisis, no spread), shown against the combined fit they went into. The combined
deaths distribution on the rest of the page is a span across two different
definitions of violence deaths, not an estimate of one quantity — this section is
the record of the difference the combination spans. All values from
`acled-deaths-source.json` (vendored, sha256-checked by the verifier) and
`weighted-v8.json`; the class key is the source JSON's `classes` dict verbatim.
Section total **280**, all V — `verify_page.py` checks every row, bar, marker, tag
and prose number exactly.

### 5a. Intro prose

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 5a.1 | 25 | "each bucket with a 25-death-per-year threshold" | UCDP event-count threshold (design §2) | V |
| 5a.2 | two *(word)* | "The chart below shows the two source figures against the combined fit they went into" | The two death counts | V |
| 5a.3 | two *(word)* | "the combined deaths distribution on the rest of this page is a span across two different definitions of violence deaths, not an estimate of one quantity" (first "two") | The combined span | V |
| 5a.4 | one *(word)* | Same sentence ("not an estimate of one quantity") | Same | V |
| 5a.5 | one *(word)* | "one fatality estimate per event" | ACLED methodology (design §2) | V |
| 5a.6 | two *(word)* | "The two counts are never described as disagreeing" | The framing correction (2026-12-08) | V |
| 5a.7 | one *(word)* | "ranked as one series" | No ACLED total; the two counts are not one series | V |

Intro total: **7**. ("one-sided" in "one-sided violence" is a fixed term and is not
counted — inventory §11 item 10.)

### 5b. Comparison chart — UCDP bar vs ACLED marker, log deaths axis

Axis X(v) = 150 + log10(max(v,1)) / log10(200000) × 540, rows at cy = 28 + i×34 + 17
in combined fitted-median-deaths descending order. Grey bar = combined fitted P10–P90
(3 numbers), median tick; marker = ACLED point (1 number); tag = the figure + class
superscript (1 number where plotted). Gap rows show "no published ACLED 2025 figure"
(1 number: 2025); South Sudan's Q2-only 927 is plotted as a lower-bound marker since
v10 (it is the combined fit's P90).

| Item | Numbers |
|---|---|
| X ticks: 1, 10, 100, 1,000, 10,000, 100,000 | 6 |
| Bars: 14 × (P10, P50, P90) | 42 |
| Markers: 12 plotted ACLED figures | 12 |
| Tags: 12 figure tags + 2 gap labels ("no published ACLED 2025 figure") | 14 |
| Chart subhead: "The grey bar is the combined fitted distribution (P10–P90, median tick); the marker is the single ACLED published figure…" — 12 (the "12-month window" in "a shifted 12-month window"), 2025, "single", "three" (three event types) | 4 |
| **Chart total** | **78** |

Marker forms (design §4): solid diamond = class B (Burkina Faso, DR Congo, Chad);
open diamond + rightward arrow = a lower bound (class C "over"/"≥": Myanmar, Sudan,
Syria; class E H1-only: Afghanistan, Venezuela, Yemen; class F Q2-only: South Sudan);
triangle = class D shifted window (Gaza & OPT, Ukraine). No marker = class G
(Colombia, Haiti).

### 5c. Comparison table — one row per crisis, combined fitted-median-deaths descending

Columns: crisis; combined fitted P10 / median / P90 (3); ACLED figure + class (1 where
shown); coverage class & window / vintage (window dates and secondary-figure
breakdowns as stated in the source); other ACLED figure (1 where one exists, with
its window); ACLED multiplier (1 where computed); ACLED-weighted need, median (1
where computed). Per-row counts (verifier's exact-row checks): Ukraine 12, Sudan 12,
Gaza & OPT 12, DR Congo 12, Burkina Faso 12, Syria 10, Haiti 9, Myanmar 16, Yemen 12,
Colombia 4, South Sudan 12, Afghanistan 12, Chad 8, Venezuela 12. **Table total 155.**

| Crisis | UCDP fitted P10 / median / P90 | ACLED figure | Window / vintage | Other ACLED figure | ACLED multiplier | ACLED-weighted need |
|---|---|---|---|---|---|---|
| Ukraine | 91,943 (79,518–129,376) | ~78,000ᴰ | 1 Dec 2024–28 Nov 2025 (shifted 12-month window) ACLED Conflict Index, Dec 2025 | — | ~1.9955 | ~21.55M |
| Sudan | 72,255 (18,311–94,879) | over 17,000ᶜ | 1 Jan–28 Nov 2025 ACLED Conflict Watchlist report, Dec 2025 | ~19,000 — Full calendar year 2025 (secondary, rounded) | ≥1.2170 | ≥40.66M |
| Gaza & OPT | 14,575 (13,869–18,637) | ~18,350ᴰ | 1 Dec 2024–28 Nov 2025 (shifted 12-month window), OPT-wide ACLED Conflict Index, Dec 2025 | — | ~1.2342 | ~4.44M |
| DR Congo | 9,200 (6,979–29,404) | 6,969ᴮ | Full-year 2025, three event types only — Darkwater casualty tracker (secondary) | 3,453ᴱ H1 2025 only (Q1 2,583 + Q2 870) | 1.0889 | 16.57M |
| Burkina Faso | 4,551 (4,275–6,237) | 5,209ᴮ | Full-year 2025, three event types only — Darkwater casualty tracker (secondary) | 3,539ᴱ H1 2025 only (Q1 1,819 + Q2 1,720) | 1.0665 | 4.70M |
| Syria | 3,566 (3,058–7,758) | ≥7,692ᶜ | 1 Jan–28 Nov 2025 ACLED year review, Dec 2025 | — | ≥1.0982 | ≥17.13M |
| Myanmar | 2,726 (2,077–10,727) | over 13,700ᶜ | 1 Jan–28 Nov 2025 ACLED Conflict Watchlist report, Dec 2025 | ~15,100ᴰ 1 Dec 2024–28 Nov 2025 (shifted 12-month window) | ≥1.1749 | ≥19.60M |
| Haiti | 2,368 (2,164–3,761) | — | No published ACLED 2025 figure. Vintage break: ACLED's 31 Mar 2026 ORDEDH integration added 4,011 deaths (Jan 2024–Oct 2025); pre- and post-break figures are not comparable. | — | — | — |
| Yemen | 1,716 (1,056–2,055) | 1,896ᴱ (H1) | H1 2025 only (1 Jan–30 Jun 2025) ACCORD Q1+Q2 (ACLED dataset 1 Aug 2025) | — | ≥1.0242 | ≥23.58M |
| Colombia | 987 (818–1,194) | — | No published ACLED 2025 figure | — | — | — |
| South Sudan | 661 (620–923) | 927ᶠ | Q2 2025 only (1 Apr–30 Jun 2025) ACCORD Q2 (ACLED dataset 1 Aug 2025) | — | ≥1.0118 | ≥10.14M |
| Afghanistan | 331 (180–852) | 475ᴱ (H1) | H1 2025 only (1 Jan–30 Jun 2025) ACCORD Q1+Q2 (ACLED dataset 1 Aug 2025) | — | ≥1.0061 | ≥22.13M |
| Chad | 175 (150–248) | 247ᴮ | Full-year 2025, three event types only — Darkwater casualty tracker (secondary) | — | 1.0032 | 4.06M |
| Venezuela | 21 (2–232) | 239ᴱ (H1) | H1 2025 only (1 Jan–30 Jun 2025) ACCORD Q1+Q2 (ACLED dataset 1 Aug 2025) | — | ≥1.0031 | ≥12.37M |

The plotted figure is the ACLED-primary one where two exist (Myanmar over 13,700,
Sudan over 17,000); the secondaries are tabled alongside (Myanmar ~15,100 shifted,
Sudan ~19,000 full-year rounded, DR Congo 3,453 H1, Burkina Faso 3,539 H1). The
Haiti vintage break (31 Mar 2026 ORDEDH integration, 4,011 deaths Jan 2024–Oct 2025)
lives in Haiti's window cell. South Sudan's Q2-only 927 is plotted as a lower-bound
marker and given a multiplier (≥1.0118) and ACLED-weighted median (≥10.14M) since
v10 — it is the combined fit's P90, so it can no longer stay table-only.

### 5d. Method note + class-A paragraph

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 5d.1 | 1 | "The ACLED multiplier is 1 + (ACLED figure ÷ 78,350)" | Design §3; v1 denominator | V |
| 5d.2 | 78,350 | Same formula | `mc-spec-v4.json` max_deaths | V |
| 5d.3 | 927 | "South Sudan's Q2-only 927, which is the combined fit's P90 and is plotted as a lower-bound marker above" | `acled-deaths-source.json`; `weighted-v8.json` South Sudan deaths.p90 = 923 | V |
| 5d.4 | 7,692 | "Syria's P90 is at least 7,692" (floor) | `acled-deaths-source.json` | V |
| 5d.5 | 13,700 | "Myanmar's at least 13,700" (floor) | `acled-deaths-source.json` | V |
| 5d.6 | 239 | "Venezuela's at least 239" (floor) | `acled-deaths-source.json` | V |
| 5d.7 | 927 | "South Sudan's at least 927" (floor) | `acled-deaths-source.json` | V |
| 5d.8 | 17,000 | "Sudan's P10 at least 17,000" (floor) | `acled-deaths-source.json` | V |
| 5d.9 | 11,044 | "Myanmar's fitted P90 (11,044 analytically; 10,727 in the sampled trials shown here) sits below its bound of 13,700" | `constrained-coeffs-v7.json` (analytic); `weighted-v8.json` (sampled) | V |
| 5d.10 | 10,727 | Same sentence (sampled P90) | `weighted-v8.json` Myanmar deaths.p90 = 10727 | V |
| 5d.11 | 13,700 | Same sentence (the bound) | `acled-deaths-source.json` | V |
| 5d.12 | 19 | "the fit understates the bound by 19%" | 11,044 / 13,700 = 0.806 | V |
| 5d.13 | 923 | "South Sudan's fitted P90 (923 sampled) sits just under its bound of 927" | `weighted-v8.json` South Sudan deaths.p90 = 923 | V |
| 5d.14 | 927 | Same sentence (the bound) | `acled-deaths-source.json` | V |
| 5d.15 | 2025 | Class-A paragraph: "no full-year 2025 ACLED figure…" | `acled-deaths-source.json` classes.A | V |
| 5d.16 | 2025 | Same paragraph: "the ACCORD quarterly series stopped after Q2 2025" | ACCORD series end | V |
| 5d.17 | 2024 | Same paragraph: "the 2024 pattern of a February annual was not repeated for 2025" | 2024 annual pattern | V |
| 5d.18 | 2025 | Same sentence ("…was not repeated for 2025") | Same | V |
| 5d.19 | fourteen *(word)* | Same paragraph: "…exists for any of the fourteen crises" | Count of crises | V |

Method note total: **14** (5d.1–5d.14). Class-A paragraph total: **5** (5d.15–5d.19,
renumbered — the old 5d.5–5d.9).
The class-A emptiness is itself the finding: no full-year 2025 ACLED figure,
covering all event types and published by ACLED, exists for any crisis.

Note on the old 5d.4 (corrected in the v9 verify pass, superseded in v10): the builder
first carried the method note as "UCDP P90 (825)" — 825 is the UCDP **stated high**
for South Sudan (`data.csv`), carried over from the design doc's §2 table, which
lists low/best/high (621/661/825). The fitted P90 is 823 (`weighted-v6.json`, and the
v9 comparison table showed 660 (621–823)). The v9 note said 823, matching the table.
In v10 the note no longer cites South Sudan's fitted P90 at all: it states the Q2-only
927 is the combined fit's P90 and is plotted as a lower-bound marker, and that the
fitted P90 (923 sampled) sits just under its bound of 927. The design doc's §2 note
still says "(825)" and `methodology-v9.md`'s paraphrase of the design doc's §2 notes
still mixes stated and fitted figures in the same way (Gaza P90 15,244 is the stated
high; the fitted P90 is 17,440; Sudan P50 75,174 is the stated best; the fitted P50
is 71,334) — the claims hold under either number, but the labels conflate the two.
Flagged for the design doc, not the page: the page uses fitted values throughout.

### 5e. Coverage-class key table

Exact rows from `acled-deaths-source.json` `classes` (A–G). Per-row counts:
A 1, B 2, C 5, D 8, E 3, F 1, G 1. **Key total 21.**

| Class | Meaning (as displayed) |
|---|---|
| A | Full-year 2025, all event types, ACLED-published. No crisis has this. |
| B | Full-year 2025, three event types only (battles + explosions/remote violence + violence against civilians), secondary aggregation of ACLED's public Africa aggregated data file. Riots, protests, strategic developments excluded. |
| C | Near-year 1 Jan–28 Nov 2025, ACLED-published (Conflict Watchlist reports, Dec 2025). December 2025 missing; 'over'/'≥' figures are lower bounds. |
| D | Shifted 12-month window 1 Dec 2024–28 Nov 2025, ACLED Conflict Index. Includes December 2024, excludes December 2025. Not calendar 2025. |
| E | H1 2025 only (ACCORD Q1+Q2 sums, ACLED dataset as of 1 Aug 2025). A lower bound on the year, not a total. |
| F | Q2 2025 only. South Sudan (Q1 PDF not retrievable, so no H1 sum can be formed). |
| G | No published ACLED 2025 figure. |

Class A is empty — no crisis has one. The key's window dates are the same dates as
the table's window cells; the per-crisis figures and classes are cross-checked
against `acled-provenance.md` by the verifier's DATA section.

Section 5 arithmetic: intro 7 + chart 78 + table 155 + method note 14 + class-A 5 +
key 21 = **280**.

### 5a. Intro prose

| # | Displayed | Location | Source | Status |
| 5a.1 | three *(word)* | "Three crises in this section moved in v8" | — | U |
| 5a.2 | 2025 | "Sudan's low anchor is corrected to the exact 2025 figure" | `data.csv` Sudan need rows; `mc-spec-v6.json` | U |
| 5a.3 | 2026 | "Yemen's unsourced low point is replaced by the 2026 HNRP revision" | `data.csv` Yemen need rows; `mc-spec-v6.json` | U |
| 5a.4 | 99.68 | v11 hook: "in DR Congo the IPC food-insecurity count exceeds the people-in-need count in 99.68% of trials" | `ipc-gap-v8.json` DR Congo p_ipc_gt_pin = 0.9968 | U |
| 5a.5 | two *(word)* | v11 hook: "two measurement systems that are not nested" | — | U |
| 5a.6 | two *(word)* | v11 hook: "a fact a comparison of two medians would hide" | — | U |

Intro total: **6** (was 3 at v10; the v11 hook sentence adds 99.68 and "two" × 2).

### 5b. Gap table — PiN P10/P50/P90, IPC point, gap P10/P50/P90, P(IPC>PiN)
All cells V (verifier check 2: PiN cell, gap cell, IPC point, P% strings in HTML;
nearest-rank percentiles recomputed from the SLURP). Order in the HTML table is gap-median
descending: Sudan, Yemen, Afghanistan, Myanmar, South Sudan, Haiti, DR Congo
(Yemen passes Afghanistan in v8: its gap median is now 4.92M vs 4.60M).

| Crisis | PiN P10/P50/P90 (M) | IPC Phase 3+ (M) | Gap P10/P50/P90 (M) | P(IPC>PiN) |
|---|---|---|---|---|
| Sudan | 30.55/33.41/33.98 | 19.50 | 11.05/13.91/14.48 | 0.00% |
| Yemen | 22.31/23.02/23.17 | 18.10 | 4.21/4.92/5.07 | 0.00% |
| Afghanistan | 22.00/22.00/22.00 | 17.40 | 4.60/4.60/4.60 | 0.00% |
| Myanmar | 15.81/16.68/21.78 | 12.85 † | 2.96/3.83/8.93 | 0.00% |
| South Sudan | 9.89/10.02/10.68 | 7.80 | 2.09/2.22/2.88 | 0.00% |
| Haiti | 6.40/6.40/6.40 | 5.82 † | 0.58/0.58/0.58 | 0.00% |
| DR Congo | 14.64/15.22/18.50 | 26.50 | -11.86/-11.28/-8.00 | 99.68% |

IPC points trace to `ipc-gap-v8.json` per_crisis[].ipc_point + `source` field, verified
against `need-sources-dig.md` (not in this repo): Sudan 19.5M (IPC Special Report, Jun 2026,
Feb–May 2026); Afghanistan 17.4M (WFP/IPC lean season 2025–26); Yemen 18.1M ("~18.1M",
approximate); Myanmar 12.85M = midpoint of 12.4–13.3M †; South Sudan 7.8M (Apr–Jul 2026);
Haiti 5.82M = midpoint of 5.7–5.94M †; DR Congo 26.5M (28.8M forecast through Dec 2026 not used).
Dagger markers: V (check 2 midpoint-dagger check). PiN P10/P50/P90 here are nearest-rank
on the SLURP — note they differ in the last digit from the "lower"-percentile values in
`weighted-v8.json` (e.g. Sudan PiN P50 33.41 both ways; DR Congo pin_p50 15.21538… vs
weighted 15.22). A verifier must not cross-check IPC PiN cells against weighted-v8.json.

### 5c. Gap-range chart

Axis ticks −10, −5, 0, 5, 10, 15 (fixed scale −13..+16): **U** (scale literals, unchecked).
Bars (P10→P90, 14 endpoint values), median dots (7 positions), median labels (7): **V**
(verifier check 5, 0.15 px). Chart total: 6 ticks + 14 bar endpoints + 7 dots + 7 labels = 34.

| Crisis (chart order) | Bar P10→P90 (M) | Median dot / label |
|---|---|---|
| Sudan | 11.05 → 14.48 | +13.91M |
| Yemen | 4.21 → 5.07 | +4.92M |
| Afghanistan | 4.60 → 4.60 | +4.60M |
| Myanmar | 2.96 → 8.93 | +3.83M |
| South Sudan | 2.09 → 2.88 | +2.22M |
| Haiti | 0.58 → 0.58 | +0.58M |
| DR Congo | -11.86 → -8.00 | −11.28M |

### 5d. Summed gap + findings prose

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 5d.1 | 16.24 | "PiN exceeds IPC by 16.24–25.25M (P10–P90)" | `ipc-gap-v8.json` summed_gap.p10 = 16.24141 (nearest-rank on trial-by-trial sum) | V |
| 5d.2 | 25.25 | Same range | summed_gap.p90 = 25.24988 | V |
| 5d.3 | 19.33 | "median 19.33M" | summed_gap.p50 = 19.33125 | V |
| 5d.4 | 100.00% | "the total gap is positive in 100.00% of trials" | 1 − summed_gap.p_total_gap_lt_0 (0.0000) | V |
| 5d.5 | 10,000 | "no trial in 10,000 goes the other way" | SLURP trials | U |
| 5d.6 | — | gone in v8: the single-trial parenthetical "(trial 1374, total gap −0.25M)" is gone — no trial goes negative | — | — |
| 5d.7 | — | gone in v8 (same parenthetical) | — | — |
| 5d.8 | 0.56 | "0.56M above the sum of the medians" | summed_gap.median_minus_sum_of_medians = 0.55708 | V |
| 5d.9 | 18.77 | "the sum of the medians (18.77M)" | summed_gap.sum_of_medians = 18.77417 (checked in JSON vs results, not the HTML string) | P |
| 5d.10 | 16.24 | "the sum's own P10–P90 span (16.24–25.25M)" | summed_gap.p10 (2nd occurrence; checked string `(16.24–25.25M)`) | V |
| 5d.11 | 25.25 | Same span | summed_gap.p90 | V |
| 5d.12 | 13.63 | "the sum of the per-crisis spans (13.63–28.54M)" | summed_gap.sum_of_p10s = 13.63156 | V |
| 5d.13 | 28.54 | Same span | summed_gap.sum_of_p90s = 28.53572 | V |
| 5d.14 | −0.015 | "cross-crisis correlation −0.015 to 0.018" | checks.cross_crisis_need_corr.min = -0.01455 → `:.3f` | V |
| 5d.15 | 0.018 | Same range | checks.cross_crisis_need_corr.max = 0.01823 → `:.3f` | V |

DR Congo finding ("IPC exceeds PiN in 99.68% of trials"):

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 5d.16 | 99.68% | H3 (heading) | DR Congo p_ipc_gt_pin × 100 (table cell V; heading string unchecked) | P |
| 5d.17 | 32 | "Only 32 trials in 10,000 have PiN above the 26.5M IPC count" | round((1−0.9968)·10000) = 32 | U |
| 5d.18 | 10,000 | Same sentence | SLURP trials | U |
| 5d.19 | 26.5 | Same sentence ("the 26.5M IPC count") | DR Congo ipc_point 26.5 → `:.1f` (table cell `26.50M` V) | P |
| 5d.20 | −11.86 | "the gap is negative throughout: P10 −11.86M" | gap_p10 = −11.85739… → `:.2f` (table cell V; prose string unchecked) | P |
| 5d.21 | −11.28 | "median −11.28M" | gap_p50 = −11.28461… (table cell V; prose unchecked) | P |
| 5d.22 | −8.00 | "P90 −8.00M" | gap_p90 = −8.00252… (table cell V; prose unchecked) | P |
| 5d.23 | 26.5 | "IPC counts 26.5M food-insecure people" | ipc_point → `:.1f` | P |
| 5d.24 | 15 | "OCHA's severity-based PiN is about 15M" | pin_p50 15.21538… → `:.0f` | U |
| 5d.25 | 44.72 | "the DRC need fit's upper tail runs to 44.72M" | pin_max = 44.71785… → `:.2f` (JSON pin_max verified from SLURP, check 1; HTML string unchecked) | P |
| 5d.26 | 18.50 | "far above its stated P90 of 18.50M" | pin_p90 = 18.49748… → `:.2f` (table cell V; prose unchecked) | P |
| 5d.27 | 32 | "that tail is where the 32 trials live" | Same 32 as 5d.17 | U |

DRC total: **12** (5d.16–5d.27). The verifier weights the DRC finding 13: its
"Only 32 trials in 10,000 above the 26.5M IPC count" check carries n=4 for a
string displaying exactly three numerals (32, 10,000, 26.5) — a verifier
overweight of 1, left open (the weight is the verifier's to change, not this
inventory's to absorb by inventing a number); see §11 item 6.

Yemen finding ("no longer a crossing"):

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 5d.28 | 0.00% | H3 "Yemen: no longer a crossing" | Yemen p_ipc_gt_pin × 100 (table cell V; heading unchecked) | P |
| 5d.29 | +4.92 | "The gap median is +4.92M" | gap_p50 = 4.92175… (table cell V; prose unchecked) | P |
| 5d.30 | +4.21 | "the lower tail reaches +4.21M at P10" | gap_p10 = 4.21196… (table cell V; prose unchecked) | P |
| 5d.31 | +5.07 | "P90 +5.07M" | gap_p90 = 5.06569… (table cell V; prose unchecked) | P |
| 5d.32 | 20.06 / 23.32 | "the entire sampled need range, 20.06–23.32M" — **two** numbers | pin_min = 20.06464…, pin_max = 23.32367… (JSON pin_min/pin_max verified from SLURP, check 1; HTML string unchecked) | P |
| 5d.33 | 9.72 | "The lower tail that used to run to 9.72M is gone" | v7 pin_min = 9.71650… (`ipc-gap-v5.json`) | P |
| 5d.34 | 18.1 | "18.1M now sits below the entire sampled need range" | ipc_point 18.1 → `:.1f` (table cell `18.10M` V) | P |

"Everywhere else, PiN is comfortably above IPC": Sudan +13.91M, Afghanistan +4.60M,
Myanmar +3.83M, South Sudan +2.22M, Haiti +0.58M — **all P** (table gap-median cells V,
prose strings unchecked). "Sudan's crossing is gone too, but only just" — "its sampled
need minimum is 19.54M against the 19.5M IPC point" — **19.54 P, 19.5 P** (pin_min
verified in JSON, check 1; table `19.50M` V), "a 0.04M margin" — **0.04 P**.
"Myanmar's gap widens at the top with its scope tail: P90 +8.93M, up from 7.09M in v7" —
**8.93 P, 7.09 P** (v6/v5 gap_p90, table cells V).

"Two crises have no gap, by design": Gaza's IPC count is **1.4M** Phase **3+** in Gaza,
July–December **2026**; model's PiN OPT-wide at **3.6M**; "3.6 − 1.4 = 2.2M" — **all U**
(values in `ipc-gap-v8.json` no_gap["Gaza & OPT"], which no verifier check touches;
3.6M is `weighted-v8.json` Gaza need.p50). The "3" in "Phase 3+" is a displayed number
(corrected 2026-12-08; an earlier version of this paragraph counted only 1.4M, 2026,
3.6M — the verifier weights the Gaza no-gap check 4). Venezuela: "the 3.0–3.49M figure" — **3.0, 3.49 U**
(no_gap["Venezuela"], unchecked; source is the dig, not in repo). "Syria, Ukraine, Chad,
Colombia and Burkina Faso have no IPC figures in the dig" — count only, no number.

IPC method note: "the deaths–need rho 0.5" — **0.5 U**. "Myanmar's and Haiti's IPC points
are midpoints of two published counts (12.4–13.3M and 5.7–5.94M)" — **12.4, 13.3, 5.7,
5.94 U** (in `ipc-gap-v8.json` midpoint fields, which check 1 does not verify; dig not in
repo). "Myanmar ±0.45M on a +3.83M median gap; Haiti ±0.12M on a +0.58M gap" —
**±0.45, ±0.12 U** (computed half-widths); **+3.83, +0.58 P** (table cells V).
"DR Congo's 28.8M forecast through December 2026 was not used" — **28.8 U, 2026 U**.
"Sudan's IPC is February–May 2026, South Sudan's April–July 2026" — **2026 U, 2026 U**
(two vintage ranges, two displayed years — corrected 2026-12-08; an earlier version
of this paragraph counted one 2026 for both ranges, and §10 counted one 2026 for the
whole method note). "Yemen's '~18.1M' is approximate" — **18.1 P** (table cell V).
Method-note total: **14** (0.5 + 12.4, 13.3, 5.7, 5.94 + ±0.45, ±0.12 + +3.83,
+0.58 + 28.8 + three 2026s + 18.1).

## 7. Footnotes — "What this chart does not show" (16 items)

At v5 no verifier touched the notes (all U below). `verify_page.py` now checks every
footnote number exactly against `data.csv`, `mc-spec-v6.json`,
`weighted-v6.json`, `coupling-v6.json` or the methodology docs; the unanchored ones
(F1's `methodology-v3.md` figures, F2's 15,468, F3's 62,775, F6's 1–2 scale) are
checked against their stated doc or literal, not a data file. Sources given per
number; "external" = the underlying analysis note lives outside this repo
(`~/workspace/humanitarian-treemap/`), which the whole-page verifier cannot rely on
unless it is vendored in — the IPC provenance now is (`ipc-provenance.md`, §9 item 5).

### Footnote 1 — distributions, v3 refit, v4 (one `<li>`, three parts)

| Displayed | Location / wording | Source |
|---|---|---|
| 10,000 | "sampled 10,000 times" | SLURP `PM_Trials`; `mc-spec-v4.json` trials |
| three-term *(word)* | "smoothed three-term metalogs" | `mc-spec-v4.json` fits.method: "3-term Lower(0) Metalog" |
| 6,475 | "Myanmar, whose fitted P90 deaths (6,475)" | `weighted-v4.json` Myanmar deaths.p90 = 6475 |
| 3,322 | "sit between UCDP's high (3,322)" | `data-v4.csv` Myanmar deaths high = 3322; `mc-spec-v4.json` deaths_quantiles P90 |
| 16,927 | "and the IISS figure (16,927)" | `mc-spec-v4.json` Myanmar deaths_quantiles P95 = 16927 |
| 13 | "13 of the 20 fitted distributions were non-monotone" | `methodology-v3.md:27-29`, `mc-spec-v3.json` note |
| 20 | Same | 20 = fitted (non-point) distributions: 14 need + 14 deaths − 8 points |
| 9,620 | "worst: Myanmar deaths, a drop of 9,620" | `methodology-v3.md:29`, `mc-spec-v3.json` note |
| 0.34 | "the sampled Spearman correlation was 0.34" | v2 mean 0.3410, `methodology-v3.md:50,97` |
| 0.48 | "against the 0.48 the Gaussian copula at rho = 0.5 implies" | 6/π·arcsin(0.25) = 0.4826 → 0.48 at 2dp |
| 0.5 | "rho = 0.5" | `mc-spec-v4.json` rho |
| 0 | "monotone constraint (M′(y) ≥ 0)" | `mc-spec-v4.json` fits.method (M′(y) ≥ 0 on a 0.001 grid) |
| 0.48 | "the sampled Spearman recovers to 0.48" | v3 mean 0.4792 → 0.48 at 2dp; `coupling-v4.json` spearman_mean |
| 2% | "moves the published percentiles by under 2%" | `methodology-v3.md:81` ("most cells within 1%; totals within 0.2%") |
| +8.5% | "Myanmar deaths (P10 +8.5% …)" | `methodology-v3.md:117` (1,750 → 1,900) |
| +7.2% | "P50 +7.2%" | `methodology-v3.md:117` (2,171 → 2,327) |
| +4.3% | "P90 +4.3%" | `methodology-v3.md:117` (6,207 → 6,475) |
| +4.9% | "DR Congo deaths P50 (+4.9%)" | `methodology-v3.md:118` (9,365 → 9,819) |
| +2.8% | "Haiti deaths (+2.8%/+2.4%/+1.8%)" | `methodology-v3.md:119` (2,105 → 2,164) |
| +2.4% | Same | `methodology-v3.md:119` (2,312 → 2,368) |
| +1.8% | Same | `methodology-v3.md:119` (3,694 → 3,761) |
| 0.2% | "the totals move under 0.2% in every cell" | `methodology-v3.md:81,137` |
| 3-term | "The 3-term fit needed no compromise" | `mc-spec-v4.json` fits.method |
| 180 / 332 / 870 | "UCDP v26.1 low/best/high 180/332/870 as P10/P50/P90" | `data-v4.csv` Afghanistan deaths low/best/high; `mc-spec-v4.json` deaths_quantiles |
| 26.1 | "UCDP v26.1" | Dataset version, `data-v4.csv` |
| 22.05–22.24 | "Afghanistan's weighted area is now 22.05M–22.24M (P10–P90)" | `weighted-v4.json` Afghanistan weighted.p10/p90 = 22.05/22.24 |
| 22.09 | "around the unchanged 22.09M median" | Afghanistan weighted.p50 = 22.09 |
| 0.1% | "the totals move under 0.1% in every cell" | `methodology-v4.md` (v4 impact) |
| 7.9 / 12.4 / 18.2 | v7: "Venezuela's need is now a distribution, not a point: OCHA's 7.9M, HumVenezuela's 12.4M critical tier and 18.2M broad count as P10/P50/P90" | `mc-spec-v5.json` Venezuela need_quantiles; `methodology-v7.md` |
| 7.93 / 12.33 / 18.17 | v7: "the sampled P10/P50/P90 are 7.93/12.33/18.17M" (the repeated "3-term fit … three points" wording is the v4 sentence's, not separately weighted — the verifier weights only the three sampled values) | `weighted-v5.json` Venezuela need P10/P50/P90 |
| 16.5 / 15.6 | v7: "Syria's need point moves 16.5M → 15.6M (OCHA's own HNRP revision, 2 Apr 2026)" — the date counts once, so 3 numbers (the verifier weights this check 3) | `weighted-v5.json` Syria need P50 15.6; OCHA HNRP 2 Apr 2026 |
| 180.89→184.61 / 175.99→177.83 / 185.84→192.63 / 230.91→234.61 / 209.50→212.84 / 245.24→250.77 | v7: "The totals move: need 180.89M → 184.61M at the median (P10 175.99 → 177.83M, P90 185.84 → 192.63M); weighted 230.91M → 234.61M (P10 209.50 → 212.84M, P90 245.24 → 250.77M)" — the verifier weights the six new totals (n=6); the six superseded v4 totals in the same sentence are not separately weighted | `weighted-v4.json` → `weighted-v5.json` totals |
| No *(word: zero)* | v7: "No crisis is a point in both dimensions any more" — the sentence states a zero count, weighted 1 like the other word-counts | `coupling-v5.json` degenerate (no both-points kind) |
| 30.0→30.4 (move) / 2025 / 2025 | v8: "Sudan's need low anchor 30.0M → 30.4M (the exact 2025 figure, HNRP 2025)" — the move counts once, the year twice (3) | `data.csv` Sudan need rows; `mc-spec-v6.json` need_quantiles |
| 18.6 / 2026 / 22.3 / 2026 / 22.3 / 23.1 | v8: "Yemen's low point 18.6M is replaced by the 2026 HNRP revision 22.3M; the 2026-only spread is 22.3–23.1M" — six occurrences (6) | `data.csv` Yemen need rows; `mc-spec-v6.json` need_quantiles |
| 16.0→16.2 (move) / 2026 / 20.0→21.9 (move) | v8: "Myanmar's tail 20.0M → 21.9M (the revised post-earthquake figure)" and "P10 16.0M → 16.2M (HNRP 2026)" — two moves + the year (3) | `data.csv` Myanmar need rows; `mc-spec-v6.json` need_quantiles |
| ~3% / 0.1 / 15.81 / 0.5 / 16.68 / 16.2 | v8: "The ~3% bow at the middle: M(0.1) = 15.81M, M(0.5) = 16.68M against stated 16.2M" (6) | `methodology-v8.md`; `constrained-coeffs-v6.json` |
| 184.61→186.12 / 177.83→180.00 / 192.63→194.56 / 234.61→236.55 / 212.84→215.04 / 250.77→252.73 | v8: "need 184.61M → 186.12M at the median (P10 177.83 → 180.00M, P90 192.63 → 194.56M); weighted 234.61M → 236.55M (P10 212.84 → 215.04M, P90 250.77 → 252.73M)" — the verifier weights the six new totals (n=6); the six superseded v7 totals in the same sentence are not separately weighted (6) | `weighted-v5.json` → `weighted-v6.json` totals |

Footnote 1 total at v8: **71** (47 + 24 v8: 3 + 6 + 3 + 6 + 6).

v9 adds a fourth part to footnote 1 — "A second count of deaths" (see
`methodology-v9.md`), **+11**:

| Displayed | Location / wording | Source |
|---|---|---|
| 1 | "rescaling the need figure by 1 + (ACLED figure ÷ 78,350)" — the "1" in the formula | Design §3; v1 denominator |
| 78,350 | Same formula | `mc-spec-v4.json` max_deaths |
| 2025 | "Class A is empty: no full-year 2025 ACLED figure exists for any crisis" | `acled-deaths-source.json` classes.A |
| one *(word)* | "The plotted figure is the ACLED-primary one where two exist" | Myanmar + Sudan have secondaries |
| two *(word)* | Same sentence ("where two exist") | Same |
| 13,700 | "Myanmar's ACLED-weighted median uses over 13,700 (≥19.60M)" | `acled-deaths-source.json` Myanmar |
| 19.60 | Same (Myanmar ACLED-weighted median) | Need P50 16.7M × ≥1.1749 |
| 17,000 | "Sudan's uses over 17,000 (≥40.66M)" | `acled-deaths-source.json` Sudan |
| 40.66 | Same (Sudan ACLED-weighted median) | Need P50 33.4M × ≥1.2170 |
| 15,100 | "the shifted/secondary figures (~15,100 and ~19,000) are tabled alongside" | `acled-deaths-source.json` Myanmar secondary |
| 19,000 | Same (Sudan secondary) | `acled-deaths-source.json` Sudan secondary |
| — | "No model figure moves: the treemap stays UCDP-weighted" displays no numeral | — |

Footnote 1 total at v9: **82** (71 + 11: the v9 part's two checks weigh 3 + 8).

v10 adds a fifth part to footnote 1 — "The deaths dimension is now the combined
distribution" (see `methodology-v10.md`), **+27**:

| Displayed | Location / wording | Source |
|---|---|---|
| two *(word)* | "The combined distribution is a span across two different definitions of violence deaths" | Design §2.2; `mc-spec-v7.json` |
| one *(word)* | "not an estimate of one quantity" | Same |
| 186.12 | "need 186.12M at the median" | `weighted-v8.json` need.p50 = 186.12 |
| 180.00 | "P10 180.00M" | `weighted-v8.json` need.p10 = 180.00 |
| 194.56 | "P90 194.56M" | `weighted-v8.json` need.p90 = 194.56 |
| 236.55 | "weighted 236.55M → 237.54M" (superseded v9 median) | `weighted-v6.json` weighted.p50 |
| 237.54 | Same (new median) | `weighted-v8.json` weighted.p50 |
| 215.04 | "P10 215.04M → 212.46M" (superseded v9 P10) | `weighted-v6.json` weighted.p10 |
| 212.46 | Same (new P10) | `weighted-v8.json` weighted.p10 |
| 252.73 | "P90 252.73M → 254.97M" (superseded v9 P90) | `weighted-v6.json` weighted.p90 |
| 254.97 | Same (new P90) | `weighted-v8.json` weighted.p90 |
| 1.1 | "Per-crisis weighted medians move by at most 1.1% (Myanmar)" | `weighted-v6.json` → `weighted-v8.json` per-crisis weighted.p50 |
| 7.2 | "Sudan's weighted P10 falls 7.2%" | Sudan weighted.p10 42.21 → 39.17 |
| 4.8 | "Syria's weighted P90 rises 4.8%" | Syria weighted.p90 16.40 → 17.14 |
| 4.9 | "Myanmar's weighted P90 rises 4.9%" | Myanmar weighted.p90 23.44 → 24.58 |
| 2 | "Venezuela gains a deaths distribution (sampled P10/P50/P90 2/21/232)" | `weighted-v8.json` Venezuela deaths.p10 = 2 |
| 21 | Same (P50) | `weighted-v8.json` Venezuela deaths.p50 = 21 |
| 232 | Same (P90) | `weighted-v8.json` Venezuela deaths.p90 = 232 |
| 0.4762 | "a Spearman of 0.4762" | `coupling-v8.json` Venezuela Spearman |
| 10.20 | "need median 10.20M in the bottom deaths quartile" | `coupling-v8.json` Venezuela Q1 need.p50 |
| 14.94 | "to 14.94M in the top" | `coupling-v8.json` Venezuela Q4 need.p50 |
| 517 | "its sampled P95 (517) an extrapolation past the ACLED figure" | `weighted-v8.json` Venezuela deaths P95 sampled = 517 |
| 927 | "South Sudan's Q2-only 927 enters as the P90" | `acled-deaths-source.json` South Sudan |
| 11,044 | "Myanmar's fitted P90 understates its ACLED lower bound (11,044 analytically against at least 13,700, 19%)" | `constrained-coeffs-v7.json` (analytic P90) |
| 13,700 | Same (the bound) | `acled-deaths-source.json` Myanmar |
| 19 | Same (the understatement) | 11,044 / 13,700 = 0.806 |
| 2 | "an interpolation of the 2-point fit" | `mc-spec-v7.json` Venezuela deaths_quantiles (2 points) |

Footnote 1 total at v10: **109** (82 + 27). The "v10" in the part's heading and the
"P05/P95" labels are not counted.

v11 adds a sixth part to footnote 1 — **+1**:

| Displayed | Location / wording | Source |
|---|---|---|
| two *(word)* | "the legend states why the two death counts are spanned" | — |

Footnote 1 total at v11: **110** (109 + 1). The v11 note's other clauses
("The IPC gap section moves up ahead of the coupling", "a 'Using the spread'
paragraph in the legend states what a planner should do with the tails")
display no numeral.

### Footnote 2 — Myanmar's toll

| Displayed | Location / wording | Source |
|---|---|---|
| 2,317 | "Myanmar's toll is the widest spread on the chart: 2,317 to 16,927 deaths" | `data-v4.csv` Myanmar deaths best = 2317 |
| 16,927 | Same range | `mc-spec-v4.json` P95 = 16927 |
| 2,317 | "UCDP counts 2,317" | `data-v4.csv` |
| 15,468 | "ACLED counts 15,468" | **UNTRACEABLE in repo** — in no data file (see §9) |
| 16,927 | "and IISS 16,927" | `mc-spec-v4.json` P95 |
| 2,726 | v10: "The combined fit's median is 2,726 deaths" | `weighted-v8.json` Myanmar deaths.p50 = 2726 |
| 10,727 | v10: "and its P90 is 10,727" | `weighted-v8.json` Myanmar deaths.p90 = 10727 |
| 13,700 | v10: "below the ACLED lower bound of at least 13,700" | `acled-deaths-source.json` Myanmar |
| 19 | v10: "which the fit understates by 19%" | 11,044 / 13,700 = 0.806 |
| 11,044 | v10: "(11,044 analytically)" | `constrained-coeffs-v7.json` (analytic P90) |
| 17.6 | "Myanmar's median weighted area (17.6M)" | `weighted-v8.json` Myanmar weighted.p50 = 17.56 |
| 19.4 | "below the v1 figure (19.4M)" | v1 Myanmar weighted area, hardcoded in `build_treemap_v2.py:702` |

Footnote 2 total at v10: **12** (was 7; +5).

### Footnote 3 — Sudan's toll

| Displayed | Location / wording | Source |
|---|---|---|
| 17,000 | v10: "Sudan's toll runs 17,000 to 90,837" | `acled-deaths-source.json` Sudan (ACLED lower bound) |
| 90,837 | Same range | `data-v4.csv` Sudan deaths high = 90837; `mc-spec-v4.json` P90 |
| 17,000 | v10: "ACLED counts over 17,000" | `acled-deaths-source.json` Sudan |
| 18,447 | v10: "the v2-era 18,447 is superseded and its P05 anchor dropped in v10" | `mc-spec-v6.json` Sudan deaths_quantiles P05 (superseded) |
| 75,174 | "UCDP's organised-violence total is 75,174" | `data-v4.csv` Sudan deaths best = 75174 |
| 20,890 | "(low 20,890, high 90,837)" | `data-v4.csv` Sudan deaths low = 20890 |
| 90,837 | Same parenthetical | `data-v4.csv` high |
| 62,775 | "of which 62,775 are one-sided killings of civilians" | **UNTRACEABLE in repo** — in no data file (see §9) |
| 72,255 | v10: "The fitted median is 72,255 deaths" | `weighted-v8.json` Sudan deaths.p50 = 72255 |
| 18,311 | v10: "the fitted P10 (18,311) sits above the ACLED floor" | `weighted-v8.json` Sudan deaths.p10 = 18311 |
| 17,000 | v10: "of at least 17,000" | `acled-deaths-source.json` Sudan |

Footnote 3 total at v10: **11** (was 8; +3). The "v2-era" and "v10" version tokens are
not counted.

### Footnote 4 — Gaza

| Displayed | Location / wording | Source |
|---|---|---|
| 3.6 | "the 3.6M in need covers Gaza and the occupied Palestinian territories only" | `weighted-v4.json` Gaza need.p50 = 3.6 |
| 14,563 | "UCDP counts Gaza's deaths under Israel (14,563 in dataset v26.1 …)" | `data-v4.csv` Gaza deaths best = 14563 |
| 26.1 | Same parenthetical — "dataset v26.1" (corrected 2026-12-08; an earlier version of this table listed only 3.6 / 14,563 / 14,525 — the verifier weights the F4 check 4) | Dataset version, `data-v4.csv` |
| 14,525 | "an earlier version read 14,525" | `data-v4.csv` Gaza row notes (cross-check flag) |

### Footnote 5 — Venezuela's multiplier

| Displayed | Location / wording | Source |
|---|---|---|
| ~1.00 | "Venezuela's multiplier is ~1.00 by construction" | `weighted-v4.json` Venezuela multiplier.p50 = 1.0 |
| 2 | "UCDP counts 2 organised-conflict deaths in Venezuela in 2025" | `data-v4.csv` Venezuela deaths best = 2 |
| 2025 | Same sentence | Year |
| 239 | v10: "ACLED counts 239 in H1" | `acled-deaths-source.json` Venezuela |
| 21 | v10: "The combined fit's median of 21 deaths is an interpolation of the 2-point fit" | `weighted-v8.json` Venezuela deaths.p50 = 21 |
| 2 | v10: Same sentence ("the 2-point fit") | `mc-spec-v7.json` Venezuela deaths_quantiles (2 points) |
| 517 | v10: "its sampled P95 of 517 is an extrapolation past the ACLED figure" | `weighted-v8.json` Venezuela deaths P95 sampled = 517 |
| ~6,884 | "Criminal homicide runs ~6,884 a year (US State Department OSAC, 2024 data)" | `data-v4.csv` Venezuela homicides = 6884 |
| 2024 | Same parenthetical | Year of OSAC data |

Footnote 5 total at v10: **9** (was 5; +4).

### Footnote 6 — the 1–2 weighting

| Displayed | Location / wording | Source |
|---|---|---|
| 1 | "The 1–2 weighting is a display choice" | v1 scale bounds (historical) |
| 2 | Same heading | Same |
| 78,350 | "Keeping v1's denominator (78,350)" | `mc-spec-v4.json` max_deaths = 78350 |
| 2.17 | v10: "Ukraine's median multiplier is 2.17" | `weighted-v8.json` Ukraine multiplier.p50 = 2.17 |
| 2.65 | "and its P90 is 2.65" | `weighted-v4.json` Ukraine multiplier.p90 = 2.65 |

### Footnote 7 — need is also a range

| Displayed | Location / wording | Source |
|---|---|---|
| 16.2–21.9 | "Myanmar 16.2–21.9M" | `mc-spec-v6.json` Myanmar need_quantiles P10 16.2 / P90 21.9 (stated points, NOT fitted P10/P90) |
| 22.3–23.1 | "Yemen 22.3–23.1M" | `mc-spec-v6.json` Yemen need P10 22.3 / P90 23.1 |
| 14.9–18.5 | "DR Congo 14.9–18.5M" | `mc-spec-v4.json` DR Congo need P10 14.9 / P90 18.5 |
| 30.4–33.7 | "Sudan 30.4–33.7M" | `mc-spec-v6.json` Sudan need P10 30.4 / P90 33.7 |
| 4.0–4.5 | "Chad 4.0–4.5M" | `mc-spec-v4.json` Chad need P10 4.0 / P90 4.5 |
| 6.9–8.1 | "Colombia 6.9–8.1M" | `mc-spec-v4.json` Colombia need P10 6.9 / P90 8.1 |
| 4.4–4.5 | "Burkina Faso 4.4–4.5M" | `mc-spec-v4.json` Burkina Faso need P10 4.4 / P90 4.5 |
| 9.9–10.7 | "South Sudan 9.9–10.7M" | `mc-spec-v4.json` South Sudan need P10 9.9 / P90 10.7 |
| 7.9–18.2 | v7: "Venezuela 7.9–18.2M" | `mc-spec-v4.json` Venezuela need P10 7.9 / P90 18.2 (stated points, NOT fitted P10/P90) |
| five *(word)* | v7: "The other five crises have single published figures" (was six — Venezuela now has a range) | `mc-spec-v4.json` need_point (Afghanistan 22.0, Syria 15.6, Ukraine 10.8, Haiti 6.4, Gaza 3.6) |

Footnote 7 total at v7: **19** (9 ranges × 2 + "five").

Trap for the verifier: these ranges are the **stated quantile points** in `mc-spec-v7.json`
(the need fits are unchanged at v7, so the stated points are the same as in v6),
not the fitted P10/P90 in `weighted-v8.json` (which differ in the last digit, e.g. Sudan
fitted need P10 30.55 vs stated 30.4; DR Congo fitted P10 14.64 vs stated 14.9).

### Footnote 8 — need and deaths are correlated in the simulation

| Displayed | Location / wording | Source |
|---|---|---|
| 0.5 | "correlated in the simulation (rho = 0.5)" | `mc-spec-v4.json` rho |
| 232.7 | v10: "the boxes sum to 232.7M at their medians" | Σ weighted P50 = 232.66 → `:.1f` (`weighted-v8.json`) |
| 237.5 | v10: "the joint weighted total's median is 237.5M" | `weighted-v8.json` totals.weighted.p50 = 237.54 → `:.1f` |

### Footnote 9 — different years

| Displayed | Location / wording | Source |
|---|---|---|
| 2026 | "The need figures are for 2026" | `mc-spec-v4.json` (need year) |
| 2025 | "the deaths cover 2025 only" | `mc-spec-v4.json` (deaths year) |

### Footnote 10 — severity is one current scale

| Displayed | Location / wording | Source |
|---|---|---|
| 0 | "INFORM Severity Index, ACAPS September 2026 release, 0–10" | Scale bounds |
| 10 | Same | Scale bounds |
| 2026 | "September 2026 release" | `data-v4.csv` severity rows |
| 8.4 | "Gaza uses the Palestine country roll-up (8.4)" | `data-v4.csv` Gaza severity = 8.4 |

**CORRECTED 2026-12-08:** an earlier version of this table listed 8.3 ("scored 8.3 in the
Nov 2026 release"), 8.1 ("and 8.1 in Dec 2026") and Nov/Dec 2026 as displayed. They are
NOT on the live page — footnote 10 says only "the Gaza-specific September score could not
be isolated from the ACAPS archive". Those values live only in `data-v4.csv` Gaza row
notes. 4 numbers removed from the count (footnotes 103 → 99, total 997 → 993).

### Footnote 11 — funding is thin almost everywhere

"OCHA's Financial Tracking Service has Venezuela 60.8% funded, Palestine 49.5%, Chad
49.0%, Colombia 47.2%, Haiti 38.8%, South Sudan 35.7% and Burkina Faso 31.7% of
requirements. The vintages differ: Venezuela, Palestine, Chad and Burkina Faso are as
of about **1 December 2026**, while Colombia's figure is **August 2026**, South Sudan's
is **4 September 2026** and Haiti's is **26 July 2026**." — **14 numbers**: the seven
percentages plus 1, 2026 (the ~1 Dec group) + 2026 (August) + 4, 2026 (September) +
26, 2026 (July). All seven percentages are in `data-v4.csv` (funding coverage); the
vintages are each row's year field. An earlier version of this footnote claimed all
seven figures were "as of about 1 December 2026" — three were older (Colombia Aug 2026,
South Sudan 4 Sep 2026, Haiti 26 Jul 2026); corrected 2026-12-08, see §11 item 7.

| Crisis | Displayed | Source row |
|---|---|---|
| Venezuela | 60.8% | `data-v4.csv` Venezuela funding 60.8 ($566M of $931M) |
| Palestine (Gaza & OPT) | 49.5% | `data-v4.csv` Gaza funding 49.5 ($2.01B of $4.06B) |
| Chad | 49.0% | `data-v4.csv` Chad funding 49.0 ($483M of $986M) |
| Colombia | 47.2% | `data-v4.csv` Colombia funding 47.2 (revised requirements $619M) |
| Haiti | 38.8% | `data-v4.csv` Haiti funding 38.8 ($341.5M of $880.3M) |
| South Sudan | 35.7% | `data-v4.csv` South Sudan funding 35.7 ($522.6M of $1.46B) |
| Burkina Faso | 31.7% | `data-v4.csv` Burkina Faso funding 31.7 ($208M of $658M) |

### Footnote 12 — the combined deaths distribution spans two different counts

| Displayed | Location / wording | Source |
|---|---|---|
| two *(word)* | v10: "The combined deaths distribution spans two different counts of different things" | Design §2.2; `mc-spec-v7.json` |
| two *(word)* | v10: "not two estimates of one thing" | Same |
| one *(word)* | v10: Same sentence ("of one thing") | Same |
| two *(word)* | v10: "the two counts are never described as disagreeing" | The framing correction (2026-12-08) |

Footnote 12 total at v10: **4** (was 1; +3). The old "ACLED publishes one fatality figure
per crisis" wording is gone; the ACLED-weighted counterfactual sentence displays no numeral
("a median only, with no P10/P90 and no core/frame" — P10/P90 are labels). "second"
in "not a second model" is an ordinal, not a count, and is not weighted.

### Footnote 13 — the ACLED figures do not share one window, scope, or vintage

| Displayed | Location / wording | Source |
|---|---|---|
| one *(word)* | "The ACLED figures do not share one window, scope, or vintage" | The two dimensions (§5) |
| three *(word)* | "H1-only, near-year, shifted-window and three-event-type figures sit in the same comparison figure" | Coverage classes C/D/E/B |
| one *(word)* | "They must not be summed, averaged, or ranked as one series" | No ACLED total |

Footnote 13 total: **3**. The class range "A–G" is letters, not a number.

### Footnote 14 — the coupling now covers the combined deaths distribution

| Displayed | Location / wording | Source |
|---|---|---|
| nine *(word)* | v10: "Nine crises have a full coupling" | `coupling-v8.json` coupled_crises (9) |
| 0.4762 | v10: "(Venezuela since v10, Spearman 0.4762)" | `coupling-v8.json` Venezuela Spearman |
| five *(word)* | v10: "the five need-point crises have flat conditional rows and no Spearman" | `coupling-v8.json` degenerate need-point (5) |

Footnote 14 total at v10: **3** (was 1; +2). The old "single ACLED figure" wording is
gone; the coupling section now covers the combined distribution (§4g).

### Footnote 15 — "UCDP" means UCDP-centred, not UCDP-pure

| Displayed | Location / wording | Source |
|---|---|---|
| 78,350 | v10: "Ukraine's P05 (78,350) is an ACLED figure" | `mc-spec-v7.json` Ukraine deaths_quantiles P05; also the multiplier denominator |
| 16,927 | v10: "Myanmar's P95 (16,927) is IISS" | `mc-spec-v7.json` Myanmar deaths_quantiles P95 (IISS tail anchor) |
| 18,447 | v10: "Sudan's superseded P05 (18,447) was dropped in v10" | `mc-spec-v6.json` Sudan deaths_quantiles P05 (superseded) |

Footnote 15 total at v10: **3** (unchanged). The heading is now ""Deaths" on this page
means the combined distribution, except where stated", and the note states Colombia and
Haiti are UCDP-only.

### Footnote 16 — the coupling is drawn, not just stated

| Displayed | Location / wording | Source |
|---|---|---|
| fourteen *(word)* | "All fourteen crises are shown" | Count of crises |
| nine *(word)* | v10: "nine with a full coupling" | `coupling-v8.json` coupled_crises (9) |
| five *(word)* | "five as horizontal lines at their point-valued need (Syria, Ukraine, Haiti, Gaza & OPT and, since v4, Afghanistan)" (v7: was "vertical lines" — the lines are horizontal in the scatters; the wording changed, the count did not) | `coupling-v8.json` degenerate need-point (5) |
| 0.5 | "The correlation is a modelling choice (rho = 0.5, Gaussian copula)" | `mc-spec-v4.json` rho |

Footnote 16 total at v10: **4** (was 5; −1). The v7 Venezuela vertical-line row is gone:
Venezuela now has a full coupling, and the note states "no vertical lines".

## 8. Sources paragraph (+ PNG-export duplicate)

| # | Displayed | Location | Source | Status |
|---|---|---|---|---|
| 8.1 | 2026 | "OCHA Global Humanitarian Overview 2026" | Need source year | U |
| 8.2 | 2026 | "via Concern Worldwide's 2026 ranking" | Ranking year | U |
| 8.3 | 2025 | "2025 deaths, violence (UCDP + ACLED, combined)" (v10 wording; was "2025 deaths, organised violence (UCDP)") | Deaths year | U |
| 8.4 | 26.1 | "UCDP Country-Year Dataset on Organized Violence v26.1" | Dataset version, `data-v4.csv` | U |
| 8.5 | 2025 | "IISS Armed Conflict Survey 2025" | Survey year | U |
| 8.6 | 2026 | "ACAPS INFORM Severity Index, September 2026" | Release date | U |
| 8.7 | 10,000 | "sampled 10,000 times with the sipkit kernel" | SLURP trials | U |
| 8.8 | 1956 | "HDR PRNG seed 1956" | `mc-spec-v4.json` seed; `weighted-v4.json` seed | U |
| 8.9 | 0.5 | "Gaussian copula rho 0.5" | `mc-spec-v4.json` rho | U |
| 8.10 | 8 | "Built 8 December 2026" | Build date (build-time literal `BUILT_DATE`) | U |
| 8.11 | 2026 | Same sentence | Build year | U |
| 8.12 | 8 | "Supersedes the 8 December v9 chart" | Previous build date | U |
| 8.13 | 8 | "8 December v8 chart" — the superseded version digit is displayed but not counted (the verifier weights the supersedes check 1, for the day) | — | U |
| 8.14 | 3 | "IPC Phase 3+ counts" | IPC phase label (categorical, not a quantity) | U |
| 8.15 | 2025 | v9: "2025 deaths, political violence (ACLED): one published figure per crisis, with its coverage class — ACLED / ACCORD quarterly updates (ACLED dataset 1 Aug 2025); ACLED Conflict Watchlist / Conflict Index Dec 2025; darkwater-research.com casualty tracker (secondary aggregation of ACLED's public Africa file) — each figure's source is named in the comparison table, and the full sources are in <i>acled-deaths-source.json</i>, verified against <i>acled-provenance.md</i>" — the leading 2025 | Deaths year (ACLED dimension) | U |
| 8.16 | one *(word)* | Same sentence ("one published figure per crisis") | `acled-deaths-source.json` | U |
| 8.17 | 1 | Same sentence ("ACLED dataset 1 Aug 2025") | ACCORD dataset vintage | U |
| 8.18 | 2025 | Same sentence ("1 Aug 2025") | Same | U |
| 8.19 | 2025 | Same sentence ("Conflict Index Dec 2025") | ACLED Conflict Index vintage | U |

Note on 8.13: the literal text is "Supersedes the 8 December v9 chart." — the version
digit 9 is displayed but not weighted, matching the verifier's supersedes check (n=1).
Sources-paragraph total is **18 numbers**
(8.1–8.12 + 8.14 + 8.15–8.19). The H1 years in §1 are counted once each (the `<title>` repeats them,
but the title is not displayed on the page).

The `<script>` block's `SOURCES_TEXT` and export legend repeat these numbers verbatim
(plus legend numbers 8.0 / 10.0 / 8.4–9.5 / 78,350 / 2.17 and the URL year 2026) for the
PNG export footer. They are duplicates of on-page numbers, not separately displayed, and
are **not counted**. Non-data numbers in the script (PNG scale 2, pad 12, 880×600,
1808×2018 export, 385-unit legend band) are layout constants, not displayed data.

## 9. Methodology references on the page

- At v14 the page links the methodology range **`methodology-v2.md` through
  `methodology-v14.md`** in section 8's version note, **`methodology-v13.md`** in the
  sources paragraph (cross-vintage spreads) and **`methodology-v5.md`** in the IPC
  method note. The per-version footnote-1 links (v4/v7/v8/v9/v10) left with the
  changelog; the bullets below record what those docs established, as history.
- Numbers in methodology-v10.md that also appear on the page: the S4 span method and
  point sets, the sampled-vs-analytic fitted P10/P50/P90 table, the floors (Syria
  ≥7,692, Myanmar ≥13,700 with fitted 11,044, Venezuela ≥239, South Sudan ≥927,
  Sudan ≥17,000), the weighted table v9→v10 per crisis, the totals (need 186.12M,
  weighted 237.54M), the coupling (9 coupled, Venezuela Spearman 0.4762, mean
  0.4788), and the one-picture cloud stretches (Venezuela subsample median +45.8%
  over its published P50).
- Numbers in methodology-v9.md that also appear on the page: the ACLED dimension
  (§5) — the eleven plotted figures, the two secondaries (Myanmar ~15,100, Sudan
  ~19,000), the multipliers and ACLED-weighted medians (Myanmar ≥19.60M, Sudan
  ≥40.66M), the class key, South Sudan's Q2-only 927 against UCDP P90 823, and the
  UCDP-centred tail anchors (Sudan P05 18,447, Ukraine P05 78,350, Myanmar P95
  16,927). The doc's §2-notes paraphrase mixes stated low/best/high with fitted
  P10/P50/P90 labels in the same way the design doc does (see §5d note on 823);
  the page itself uses fitted values throughout. In v10 South Sudan's Q2-only 927
  is the combined fit's P90 and is plotted as a lower-bound marker; the v9
  "against UCDP P90 823" framing is superseded.
- Numbers in methodology-v8.md that also appear on the page: the three corrected fits
  (Sudan 30.4/33.7, Yemen 22.3/23.1, Myanmar 16.2/21.9), the ~3% bow (M(0.1) 15.81M,
  M(0.5) 16.68M vs stated 16.2M), the v8 totals (need 186.12M, weighted 236.55M), the
  IPC consequences (Yemen 0.00%, Sudan 0.00%, Myanmar gap P90 8.93M, summed gap
  16.24/19.33/25.25M).
- Numbers in methodology-v5.md that also appear on the page: the full IPC table (§6b),
  summed gap 13.47/18.33/23.10M, 99.99%, trial 1374 / −0.25M, sum of medians 18.09M
  (+0.24M), spans 9.60/27.08M, correlation −0.015 to +0.017, counts 32 / 767 / 1,
  pin_min/max 44.72 / 9.72 / 18.22, midpoints 12.4–13.3 / 5.7–5.94 (±0.45 / ±0.12),
  Gaza 1.4M, Venezuela 3.0–3.49M, DRC 28.8M — all superseded at v8 (summed gap
  16.24/19.33/25.25M, 100.00%, no negative trial, sum of medians 18.77M (+0.56M),
  spans 13.63/28.54M, correlation −0.015 to +0.018, counts 32 only, pin_min/max
  44.72 / 20.06 / 19.54).
- Numbers in methodology-v5.md that do **not** appear on the page (verifier must not look
  for them): summed IPC points 107.97M; summed PiN P50s 126.06M; cross-crisis correlation
  mean −0.002; trial-1374 decomposition (DRC −11.20M + Yemen PiN 12.58M).
- The sources paragraph names `data.csv`, `mc-spec.json`, `weighted.json`,
  `ipc-gap.json`, `ipc-provenance.md`, `acled-deaths-source.json` and
  `acled-provenance.md`.
- The ACLED dimension is vendored in-repo like the IPC provenance: every figure,
  class, window and secondary in `acled-deaths-source.json`, transcribed from the
  dig in `acled-provenance.md` (values, sources and coverage classes, transcribed
  exactly, not re-derived). `verify_page.py` checks the vendored file's sha256, its
  denominator (78,350), every per-crisis figure/class against the provenance doc,
  and the recomputed multipliers and ACLED-weighted medians against design §3 —
  so the ACLED provenance is now checked in-repo. The dig itself stays in the
  working directory; at v9 the sources paragraph and the comparison method note
  cite `acled-deaths-source.json` instead of the dig by name.

### Numbers whose source could NOT be traced

1. **62,775** — Sudan limit (L3): "of which 62,775 are one-sided killings of civilians".
   In no repo data file (`data.csv` Sudan rows carry only best/low/high 75174/20890/
   90837). Presumably a UCDP component breakdown / Our World in Data figure; no file in
   this repo states it.
2. **15,468** — Myanmar limit (L2): "ACLED counts 15,468". In no repo data file (`data.csv`
   Myanmar rows carry only UCDP 2317/2280/3322; `mc-spec-v4.json` carries 16927 as P95).
3. **Severity for 9 of 14 crises** — Sudan 9.5, Yemen 9.3, Afghanistan 9.2, Syria 8.9,
   Myanmar 9.5, DR Congo 9.2, Ukraine 9.1, South Sudan 9.5, Haiti 8.9. These exist only as
   the hand-typed `META` literal in `build_treemap_v14.py`. `data.csv` carries
   severity rows for only 5 crises (Gaza 8.4, Chad 8.4, Venezuela 8.5, Colombia 8.5,
   Burkina Faso 8.4). The Gaza row's note says the other nine "match the project's
   already-verified list exactly" — that list is not a file in this repo. (At v14 the
   unanchored severity occurrences are 4 tile severities, 9 section-4 table
   severities, and the 9.5 maximum in the legend key, the ramp claim and section 8.)
4. **±0.01** — coupling prose, "sampling noise is about ±0.01". A judgement, computed
   nowhere in the repo.
5. **IPC provenance below the JSON — now vendored in-repo** (2026-12-08). The IPC points
   themselves are in `ipc-gap-v8.json`; their underlying published counts (Sudan
   Feb–May 2026 window, Yemen "~18.1M", Myanmar 12.4/13.3M, Haiti 5.7/5.94M, DRC
   28.8M forecast, Gaza 1.4M, Venezuela 3.0–3.49M) are transcribed from
   `need-sources-dig.md` into `ipc-provenance.md` in this repo (values, sources and
   midpoint flags, transcribed exactly, not re-derived). `verify_page.py` checks the
   vendored file's 7 points and 2 midpoint flags against `ipc-gap-v8.json` and the
   no-gap figures against its `no_gap` block, so the provenance is now checked
   in-repo; the VINTAGE warning is retired. The dig itself stays in the working
   directory; at v8 the sources paragraph and the IPC method note cite
   `ipc-provenance.md` instead of the dig by name.
6. **19.4M** — Myanmar v1 weighted area, deleted from the page at v14 (the Myanmar
   limit's consequence sentence was dropped in the restructure). It was traceable only
   to a hardcoded literal in `build_treemap_v2.py`; no v1 data file survives in the
   repo. The v1 1.00–2.00 scale bounds in section 8's formula paragraph are likewise
   a hand-carried literal with no data file behind them (unanchored, 2 numbers).

## 10. Coverage summary

Counts below count each displayed occurrence separately (a value shown in both tile and
table counts twice), by `verify_page.py` block at v15. The `n/a` markers and dagger
markers are non-numeric and excluded.

| Block (page sections) | Displayed | Verifier weight |
|---|---|---|
| Title + lede | 13 | 13 |
| Treemap tiles (text 47 + geometry 33) | 80 | 80 |
| Sections 1–4 + 8 (legend key/ramp, why-a-spread + definitions, findings, table + drivers, how built) | 381 | 381 |
| Coupling (§7 intro, panels, Spearman, conditional, end + method note) | 479 | 479 |
| Comparison (§6, "Two counts of deaths") | 282 | 282 |
| IPC gap (§5) | 182 | 183 |
| One picture (§7 opening figure) | 125 | 125 |
| Attribution (mechanism bars, top mechanism/party) | 312 | 312 |
| Limits (§10, 9 items) | 59 | 59 |
| Sources paragraph | 39 | 39 |
| **Total** | **1,952** | **1,953** |

Arithmetic: 13+80+381+479+282+182+125+312+59+39 = 1,952 displayed; the verifier weighs
1,953. The 1-number difference is the verifier's DRC "Only 32 trials" overweight
(n=4 for a 3-number string, +1) in the IPC block, left open; see §11 items 6 and 15.
Counting rule: every displayed occurrence counts separately (a value in both tile text
and the section-4 table counts twice; a geometry encoding counts alongside its text
twin); digit-runs and spelled-out counts count, label digits (H1/Q1/Q2/Q4,
P10/P50/P90/P05/P95, version tokens, filenames) and the fixed terms "one-picture" /
"one-sided" do not (§11 item 10). The 7,000 scatter dots and the one-picture's 7,000
cloud dots are classes, not rows, and are excluded — their coordinates are checked
against `coupling.json` / `one-picture.json`. Data-layer checks (JSON vs SLURP
and vendored sources, not displayed numbers): 912 (815 through v15, +97
attribution checks at v16). Unanchored:
34 numbers in 40 entries (the 14 extra entries are the zero-number section-4 driver
rows); judgements: 1 (sampling noise ±0.01).

Block detail at v14 (verifier weights; the pre-v14 detail paragraphs this replaces
described the v11 page and are superseded by §11 items 12–15):

- **Sections 1–4 + 8 (381):** legend key 6 + ramp 5, section-2 explainer 4 +
  definitions 15, section-3 findings 24, section-4 intro 6 + driver-row labels 20 +
  table rows 206, section-8 formula 8 + severity 7 + distributions 26 (prose 8 +
  nine need ranges 18) + rho/totals 12 (4 at v14 + 8 sweep numbers at v15) +
  cross-vintage statement 40 + version note 2.
  (Table rows: 14 × 13 base numbers + ACLED deaths/weighted cells; driver strings
  themselves are zero-number unanchored entries, their cross-vintage label numbers
  weighed in the driver-row checks.)
- **Coupling (479):** intro 10, scatter intro 5, panels (headers, ticks, quartile
  markers, dot class), Spearman prose + table, conditional intro + table (14 rows
  × 15), end paragraph 4, method note 6 — as at v13 except intro/scatter/end,
  trimmed from 47/8/13 to 10/5/4 (changelog sentences deleted).
- **Comparison (282):** as at v13 (280) plus the "Two" heading and the "fourteen"
  table pointer in the method note.
- **IPC (182 displayed):** intro 7, table 56, chart 34, summed-gap and findings
  prose, Yemen subsection 11, Haiti 10, Afghanistan 9, everywhere-else, no-gap,
  method note — see item 15 for the weight changes.
- **One picture (125):** H3 "fourteen" 1, axis titles/ticks, median markers 42,
  IPC segments 21, DR Congo label 1, crisis labels 28, legend 3, note 16 (500 +
  10,000, single/two/Two, seven × 2, DR Congo 26.5 + 15 + 99.68, four-cloud
  sentence 5, seed 1956).
- **Limits (58):** L1 years 2, L2 Myanmar 10, L3 Sudan 10, L4 Gaza 7, L5 Venezuela
  9, L6 funding 14, L7 ACLED windows 4, L8 factions 0, L9 deaths-meaning 2.
- **Sources (39):** as at v13 (38) plus the "Two counts" pointer; the PNG-export
  duplicate in the `<script>` block repeats these and is not counted again.

## 11. Corrections (2026-12-08, folded in during the regenerate-everything step)

1. **Footnote 10 does not display 8.3 / 8.1** (see the correction note in the footnote-10
   table above). The live page says only "the Gaza-specific September score could not be
   isolated". 4 numbers removed: footnotes 103 → 99, total 997 → 993.
2. **"0.34 recomputable from the v2.2 SLURP" is wrong** (§4a.2 source corrected). The v2.2
   SLURP already carries the constrained refit — recomputing its 8-crisis mean Spearman
   gives 0.4792, not 0.3410. The 0.34 lives only in `methodology-v3.md`.
3. **`weighted-v3.json` is the v3 (refit) file, not v2.** Its Myanmar deaths are already
   1900/2327/6475 and its totals are the methodology's v3 row — so the v2→v3 "under 0.2%"
   claim can only be checked against `methodology-v3.md`'s own totals table (max move
   0.150%, arithmetic confirmed), while "under 0.1%" is fully verified from
   `weighted-v3.json` → `weighted-v4.json` totals (max 0.033%). `data-v4.csv` "80 rows"
   is 79 data rows + header.
4. **Per-section tally gap — reconciled 2026-12-08 (was open; see item 6 for the one
   piece left open):** `verify_page.py`'s computed tally was 997 displayed numbers at
   v6-pre-one-picture; this inventory listed 993 after the corrections above.
   Per-section: coupling 443 (verifier) vs 445 (inventory), IPC 160 vs 155, footnotes 100
   vs 99 — net +4. Before the corrections the two totals coincided at 997 only because
   the per-section differences cancelled (−2 +5 −3 = 0); the footnote correction
   removes that cancellation. Every FAIL-class check in the verifier is
   exact and the run exits 0; the gap was between the two tallies' counting weights.
   Line-by-line comparison (verifier `n=` weights vs this inventory's rows, using the
   v6 verifier run instrumented per section) found the exact cause of each piece:
   - **Coupling −2: the inventory overcounted by 2.** (a) §4a.3 counted "0.48" in the
     intro prose, but the intro sentence ("the v3 refit restores it") displays no
     numeral — the 0.48 lives in footnote 1 and in §4d prose as 0.4826. (b) §4f.5
     counted a "10,000" in the coupling method note, but the method note displays no
     10,000: "computed from all 10,000 trials" occurs exactly once on the page, in
     the scatter intro, where §4b.4 already counts it. Both rows are removed above;
     the verifier's 443 was correct.
   - **IPC +5: the inventory undercounted by 4, and the verifier overweights by 1.**
     (a) Yemen +1: "about 1 in 13" displays two numbers (1 and 13); the inventory
     listed only 13. (b) No-gap +1: the Gaza sentence's "Phase 3+" displays a 3 the
     inventory did not list. (c) Method note +2: the page displays three 2026s (DR
     Congo forecast through December 2026; Sudan February–May 2026; South Sudan
     April–July 2026); the inventory's §6d prose listed two 2026 entries and its §10
     tally counted one. (d) DRC +1: the verifier's "Only 32 trials in 10,000 above
     the 26.5M IPC count" check carries n=4 for a string displaying exactly three
     numerals (32, 10,000, 26.5) — a verifier overweight of 1; the inventory's 12
     for the DRC finding is correct. (a)–(c) are corrected above (IPC 155 → 159);
     (d) is left open, see item 6.
   - **Footnotes +1: the inventory undercounted by 1.** Footnote 4 displays "dataset
     v26.1", which the inventory's F4 table did not list (the verifier weights its
     F4 check 4). Corrected above (footnotes 99 → 100).
   Net −2 +5 +1 = +4, as recorded. No `n=` weight was adjusted to hit a total.
5. **v6 addition (2026-12-08):** the one-picture section adds 119 displayed numbers,
   all V, to both tallies equally — verifier 997 → 1,116, inventory 993 → 1,112. The
   +4 gap above is unchanged (1,116 vs 1,112), since the new section's `n=` weights
   were counted the same way in both places. The inventory header's old "970 total"
   figure is corrected to 1,112 here (it predated the §10 table).
6. **v7 reconciliation (2026-12-08) and the one piece left open.** The v7 additions
   are +30 in the verifier (coupling +10, footnotes +18, one-picture +2) and +30 in
   this inventory: coupling 443 → 453 (intro-v7 4, "No crisis" 1, scatter-Venezuela
   3 numerals, Venezuela header 500, conditional Venezuela row 15 → 16), footnotes
   100 → 118 (F1 v7 16, F7 Venezuela range 2), one-picture 119 → 121 (Venezuela note
   +1, horizontal/vertical note +1). Two attribution differences cancel inside the
   coupling total: the verifier counts the scatter intro's second 10,000 inside its
   method-note check (this inventory counts it in §4b.4, where it is displayed) and
   counts "No crisis" under its "coupling intro" check (this inventory counts it in
   §4b.7, where the sentence lives); and the verifier weights the scatter-Venezuela
   sentence 2 for its 3 numerals while overweighting the Venezuela conditional row
   by 1 (its generic-row + extra checks count the sub's 3 numerals 4 times) — net 0.
   After the item-4 corrections and the v7 additions, this inventory totals 1,145
   (1,150 with the footnote-11 mixed vintages, item 7) against the verifier's 1,146
   (1,151 with item 7). **The remaining 1-number difference is the DRC overweight
   from item 4(d), left open deliberately:** the verifier's "Only 32 trials" check
   carries n=4 for a 3-number string. Fixing it means changing the verifier's weight
   (and its headline tally), which is the verifier author's call — this inventory
   counts the 3 displayed numbers and will not invent a fourth to match.
7. **Footnote-11 funding vintages (2026-12-08).** The page claimed all seven funding
   percentages were "as of about 1 December 2026"; three are older (Colombia 47.2%
   Aug 2026, South Sudan 35.7% 4 Sep 2026, Haiti 38.8% 26 Jul 2026 — each row's year
   field in `data-v4.csv`). The footnote now states the mixed vintages (the other
   four are ~1 Dec 2026). The footnote displays 5 more numbers than before (F11
   9 → 14; footnotes 118 → 123; inventory total 1,145 → 1,150; verifier 1,146 →
   1,151), and `verify_page.py` checks each vintage against its CSV row instead of
   warning about it.
8. **v8 reconciliation (2026-12-08).** The v8 additions are +26 in the verifier
   (footnotes +24, coupling +4, tiles −2, IPC 0) and +26 in this inventory: footnotes
   123 → 147 (F1 47 → 71: Sudan 3, Yemen 6, Myanmar 3, bow 6, totals 6), coupling
   453 → 457 (intro 8 → 12: the v8 three-fits sentence displays 8 numerals — the
   word-number "three" plus 30.0, 30.4, 18.6, 2026, 22.3, 20.0, 21.9 — replacing
   the v7 Venezuela/Syria sentences' 4), tiles 76 → 74 (Yemen loses its core and
   frame: s10 0.983 ≥ 0.98, s90 1.006 ≤ 1.02), IPC 159 → 159 (intro +1, summed-gap
   −2, everywhere-else +1, Yemen 0). Data checks 800 → 774: the IPC DATA section
   was rewritten as a true recomputation from the SLURP, dropping the vendored-
   equality checks for the four crises whose need trials moved. Unanchored 49
   unchanged. **The remaining 1-number difference is still the DRC overweight
   from item 4(d), left open deliberately** — the verifier's "Only 32 trials"
   check carries n=4 for a 3-number string. Three verifier weights were corrected
   during the v8 run to match the numbers their own strings display (not tuned to
   hit a total): F1 Yemen n=3 → 6, F1 bow n=2 → 6, IPC Sudan n=4 → 3, plus a new
   IPC Myanmar-P90 check (n=2) and the coupling-intro weight n=7 → 8 for the
   word-number "three".
9. **Venezuela conditional row made uniform (2026-12-08).** The deaths-point
   special-case sub ("deaths = 2 · need 7.9–18.2M (P10–P90) in every quartile")
   is gone; Venezuela's row now reads Q1 < 2 / Q4 ≥ 2 like every other row, and
   the prose says the cut-offs coincide because deaths are a point at 2 — the
   identical cells are the finding, not a formatting accident. The row displays
   15 numbers instead of 16 (sub 3 → 2), so the per-row check's n=15 weight,
   which undercounted the row by 1, is now exact; coupling 457 → 456,
   inventory total 1,176 → 1,175, V 358 → 357 (the v7 "conditional Venezuela
   sub 1" leaves the V list — a degenerate row's cut-offs are U). The verifier
   total is unchanged at 1,177: its generic-row check still weighs 15 and its
   separate Venezuela check still weighs 2, so it now counts the table at 212
   against 210 displayed (overweight 2, was 1). The scatter-Venezuela sentence
   is still weighted n=2 for its 3 numerals (underweight 1), so the Venezuela
   net overweight is 1 (was 0); with the DRC overweight of 1, the remaining
   verifier–inventory difference is 2 (was 1), both pieces left open
   deliberately — the weights are the verifier's to change, not this
   inventory's to absorb.
10. **v9 reconciliation (2026-12-08) — the comparison section, and the counting
    rule.** The v9 additions are +338 in both tallies: legend +24 (intro "single"
    1, table ACLED cells 12 + weighted 11), one-picture +21 (11 diamond markers +
    legend line 8 + diamonds paragraph 2), footnotes +19 (F1 v9 part 11, F12 1,
    F13 3, F14 1, F15 3), sources +5 (the ACLED sentence), coupling +2 (the
    no-ACLED-coupling end paragraph), comparison section +267 (intro 7, chart 77,
    table 153, method note 4, class-A paragraph 5, class key 21). Inventory
    1,175 → 1,513; verifier 1,177 → 1,515. The remaining 2-number difference is
    unchanged: the DRC overweight (+1, item 4(d)) and the Venezuela net overweight
    (+1, item 9), both left open deliberately. Data checks 774 → 827 (the new
    ACLED DATA section). Unanchored 49 unchanged; no new unanchored item — every
    v9 number anchors to `acled-deaths-source.json` / `weighted-v6.json` /
    design §3. Sections renumbered for the new top-level §5 (comparison): IPC
    §6, footnotes §7, sources §8, methodology §9, coverage §10, corrections §11;
    the old F12 (coupling drawn) is now F16.
    - **Counting rule (the verifier author's call, implemented in
      `verify_page.py:_n_text`):** digit-runs count; spelled-out counts count
      ("one", "two", "three", "fourteen", "single"); label digits do NOT count
      (H1/Q1/Q2/Q4, P10/P50/P90/P05/P95, version tokens v6/v7/v8/v9 and
      filenames); "one-picture" (the section name) and "one-sided" (fixed term)
      do not count. Geometry counts alongside its text twin: a comparison-chart
      bar = 3 (P10/P50/P90), a marker/diamond = 1 (the ACLED deaths value; its
      height duplicates the median-need value already counted at the median
      circle). The `(H1)` / `(Q2)` label digits in the legend and comparison
      tags are not counted.
    - **One counting bug found and fixed in the v9 pass:** `_n_text` counted the
      "27" inside numeric HTML entities (`&#x27;`, the apostrophe in "ACLED's"
      and in "'over'/'≥'") as displayed numbers. That inflated the class-key
      total 21 → 26 (B +1, C +4) and the verifier tally to 1,520. `_n_text` now
      unescapes entities before counting; the class key is 21 and the verifier
      tally is 1,515.
    - **One page number corrected in the v9 pass (not a counting question):**
      the comparison method note said South Sudan's Q2-only 927 "already exceeds
      the model's UCDP P90 (825)". 825 is the UCDP *stated high* (`data.csv`),
      carried from the design doc's §2 table (low/best/high 621/661/825); the
      fitted P90 is 823 (`weighted-v6.json`, and the comparison table on the same
      page shows 660 (621–823)). The builder literal is now 823, and
      `methodology-v9.md`'s matching sentence is corrected the same way. The
      claim holds under either number (927 exceeds both). The design doc's §2
      note still says "(825)", and its §2-notes paraphrase in `methodology-v9.md`
      still mixes stated and fitted labels (Gaza P90 15,244 is the stated high;
      the fitted P90 is 17,440; Sudan P50 75,174 is the stated best; the fitted
      P50 is 71,334) — flagged for the design doc, not the page, which uses
      fitted values throughout.
    - **The four new footnotes are not the four the v9 plan sketched.** An early
      v9 note described F12–F15 as Haiti vintage break / South Sudan Q2-only /
      H1-only / shifted window; the page as built carries four conceptual notes
      instead (F12 point-not-distribution, F13 windows differ, F14 no coupling,
      F15 UCDP-centred) and puts the vintage-break / Q2-only / H1-only / shifted
      detail in the comparison table's window cells and the class key, where the
      verifier checks them exactly. The inventory documents the page as built.

11. **v10 reconciliation (2026-12-08/09):** inventory 1,513 → 1,563 (+50), verifier
    1,515 → 1,564 (+49). Per-section deltas: tiles +2 (two new frames — Syria s90
    1.002 → 1.025, Gaza & OPT s90 1.016 → 1.022), legend +1 (South Sudan's
    ACLED-weighted cell), coupling +14, comparison +13 (chart +1 marker, table +2,
    method note +10), IPC 0, footnotes +43 (F1 +27, F2 +5, F3 +3, F5 +4, F12 +3,
    F14 +2, F6 0, F15 0, F16 −1), sources 0, one-picture −23 (diamonds −21, Venezuela
    note −2). The 1-number gap between the inventory delta (+50) and the verifier
    delta (+49) is the Venezuela net overweight disappearing from the verifier while
    displayed numbers don't include overweights: the conditional-table overweight (+2)
    is exactly offset by the scatter-sentence underweight (−1) and the coupling-intro
    undercount (−1, the intro check weighs n=2 for 3 displayed numbers). The remaining
    verifier–inventory difference is the DRC +1 only (item 6). Data checks 827 → 825;
    displayed numbers checked 1,564; UNANCHORED 53 entries (49 numbers + 4 zero-number
    legend driver rows — the verifier's summary line now says so explicitly);
    JUDGEMENT 1.

12. **v11 reconciliation (2026-12-10):** inventory 1,563 → 1,577 (+14), verifier
    1,564 → 1,578 (+14). Prose + section order only — no number moves, no data
    file changes, SLURP v6 / spec v7 throughout. Per-section deltas: legend +10
    (span-framing sentence +3, "Using the spread" paragraph +7), IPC +3 (intro
    hook sentence: 99.68, "two" × 2), footnotes +1 (F1 v11 note: "two"); tiles,
    coupling, comparison, sources and one-picture 0. The section reorder (IPC
    gap ahead of the coupling) moves no tally: the moved section's numbers are
    counted where they are displayed, and the one broken cross-reference (the
    one-picture intro sentence) displays no numeral. The verifier–inventory
    difference stays the DRC +1 only (item 6); the new checks' `n=` weights
    equal the numbers their strings display (span 3, spread 7, hook 3, F1 v11
    1). Data checks 825 unchanged; displayed numbers checked 1,578;
    UNANCHORED unchanged from v10 — the new checks anchor every number
    they weigh (the sources Built/supersedes checks still weigh 2 + 1
    unanchored, as at v10).

13. **v12 reconciliation (2026-12-18):** inventory 1,577 → 1,662 (+85), verifier
    1,578 → 1,663 (+85). Syria's need becomes a fitted cross-vintage spread
    (15.6M HNRP 2026 at P10, 16.5M 2025 carryforward at P50/P90;
    `methodology-v12.md`, SLURP v7 / spec v8). Per-section deltas: tiles +1
    (Syria inner core now drawn, √(16.27/17.18) = 0.973 < 0.98), legend +19
    (cross-vintage paragraph 14, Syria driver row 5), coupling +19 (intro
    cross-vintage sentences 10, scatter-intro Syria-cloud sentence 2, Syria
    panel-header Spearman 1, Syria Spearman-table value 1, mean label "10"
    now counted 1, end paragraph 4), footnotes +35 (F1 v12 note 29, F7 Syria
    range + cross-vintage sentence 5, F14 1), sources +5 (cross-vintage
    sentence), one-picture +6 (Syria cloud sentence); comparison and IPC 0
    (Syria is not in the IPC set; no IPC number moves). The mean-label "10"
    is the one weight change beyond new prose: the v11 label's "9" was not
    counted in either tally, the v12 "10" is counted in both. The
    verifier–inventory difference stays the DRC +1 only (item 6). Data
    checks 825 → 824; displayed numbers checked 1,663; UNANCHORED 53 entries
    (49 numbers + 4 zero-number legend driver rows); JUDGEMENT 1.

14. **v13 reconciliation (2026-12-18):** inventory 1,662 → 1,877 (+215),
    verifier 1,663 → 1,878 (+215). Haiti, Gaza & OPT and Afghanistan need
    become fitted cross-vintage spreads joining Syria's — four in all
    (Haiti 6.0/6.4M measured deterioration; Gaza & OPT 3.3/3.6M, the step a
    West Bank reassessment while Gaza sits at its whole population, 2.1M, in
    both, so the spread does not measure uncertainty about Gaza; Afghanistan
    21.9/22.9M sharpened-scope to broader count; `methodology-v13.md`, SLURP
    v8 / spec v9); Ukraine stays the sole need-point (10.8M, 2025 12.7M not
    fitted, −14.6% mostly redefinition), and the legend "How to read it" is
    reworked to lead with why a distribution at all, in plain language, with
    no new numbers beyond its five spelled counts. Per-section deltas: tiles
    +3 (Haiti, Gaza & OPT and Afghanistan inner cores now drawn), legend +46
    (explainer rework 5, generalised four-crisis cross-vintage paragraph 40
    replacing Syria's 14, driver rows Haiti 4 / Gaza & OPT 5 / Afghanistan 4 /
    Ukraine 2), coupling +37 (intro cross-vintage sentences 23, three
    panel-header Spearmans 3, three Spearman-table values 3, end paragraph
    8; thirteen coupled, one horizontal line), IPC +19 (intro 1, Haiti
    crossing subsection 11 — P(IPC > PiN) 0.00% → 3.73% in the fitted lower
    tail only — Afghanistan gap subsection 10, everywhere-else rows −2,
    no-gap Gaza −1), one-picture +17 (four-cloud cross-vintage note, Gaza
    saturation included), footnotes +78 (F1 v13 note 56 including the
    explainer-rework sentence, F4 3, F7 ranges 6 + prose 11, F14 2), sources
    +15 (four-spread sentence replacing Syria's); comparison 0. The
    verifier–inventory difference stays the DRC +1 only (item 6). Data checks
    824 → 809 (the vendored IPC cross-check shrinks to DR Congo and South
    Sudan); displayed numbers checked 1,878; UNANCHORED 53 entries (49
    numbers + 4 zero-number legend driver rows); JUDGEMENT 1.
15. **v14 reconciliation (2026-12-18):** inventory 1,877 → 1,631 (−246), verifier
    1,878 → 1,632 (−246). Reading-order restructure only (`methodology-v14.md`, nine
    sections; SLURP v8 / spec v9, same data JSONs, no displayed number changes
    value), so the DATA layer is untouched (809 checks) and the whole drop is
    deduplicated caveats and deleted changelog prose. Per-block deltas (verifier
    weights; displayed deltas identical except IPC, where the DRC overweight sits):
    title/lede +4 (9 → 13: the lede states need-2026 and deaths-2025 twice each);
    sections 1–4 + 8 +77 (legend block 296 → 373, itemised below); coupling −49
    (528 → 479); comparison +2 (280 → 282: "Two" heading, "fourteen" table pointer);
    IPC +1 weighed / +1 displayed (182 → 183 weighed, 181 → 182 displayed);
    one-picture −17 (142 → 125); limits −265 (footnotes 323 → 58); sources +1
    (38 → 39: "Two counts" pointer); tiles 0. The verifier–inventory difference
    stays the DRC +1 only (item 6); no `n=` weight was adjusted to hit a total.
    - **Sections 1–4 + 8 (+77):** the legend explainer becomes section 2 (explainer
      4, trimmed of the Gaza/Ukraine specifics, + definitions list 15, replacing
      explainer 5 + scale 3 + span framing 3); the minimal legend key adds 6
      (0–10, fourteen, 8.4–9.5, "one"); section 3 findings 24 replace the legend
      "Using the spread" paragraph's 7 (totals, DR Congo crossing, Sudan fog,
      Myanmar floor, Venezuela route, Haiti tail crossing, Gaza saturation, using
      the spread — each occurrence counted where displayed); the section-4 table
      intro is 6 replacing the legend intro's 1 (fourteen heading, single × 3, Two
      pointer, Four cross-vintage); section 8 carries formula 8, severity 7,
      distributions 26, rho/totals 4, version note 2 — content moved out of
      footnotes F6/F7/F8/F10 and footnote 1 (see limits below), plus the
      cross-vintage full statement 40 moved unchanged from the legend. Driver-row
      labels (20), table rows (206) and ramp (5) are unchanged, retargeted from
      the legend aside to section 4.
    - **Coupling (−49):** the intro changelog sentences are deleted (v2 Spearman
      0.34, v8 three-fits, v10 nine-coupled/Venezuela 0.4762, v12 Syria, v13
      three-spreads — their checks are removed, not retargeted; the values remain
      checked where they still appear: panel headers, Spearman table, section 8's
      cross-vintage statement and version note). What remains is weighed in full:
      rho/Spearman definition 5, thirteen/single/Four/fourteen 4, 10,000 trials 1.
      Scatter intro 8 → 5 (Syria/Venezuela cloud sentences deleted, label +
      pointer only); end paragraph 13 → 4 (per-crisis conditional-row prose
      deleted; Ukraine-flat + four cross-vintage rows + "Two counts" pointer).
      Panels, Spearman table, conditional table and method note unchanged.
    - **IPC (+1):** intro rewritten definitions-first, weighed 7 as before (Two,
      Phase 3, 99.68, single × 2, two, Seven; the v8/v13 changelog sentences and
      their check are deleted). Yemen subsection recounted in full, 8 → 11 (see
      counting corrections); Haiti 11 → 10 and Afghanistan 10 → 9 (historical
      v12 sentences deleted); Myanmar everywhere-else 2 → 1 (v7 P90 comparison
      deleted); method note +1 ("a single published figure" replaces "a point
      SIP"). Table, chart, summed-gap and DR Congo checks unchanged, DRC
      overweight included.
    - **One picture (−17):** folded into section 7 as its opening figure; H3 "All
      fourteen at once" replaces the H2 (fourteen 1, unchanged). The four-cloud
      cross-vintage note is trimmed to label + pointer, 23 → 5 (one × 2, Four,
      2026, single; the per-crisis values live in section 8's full statement);
      the combined-deaths sentence gains the "Two counts" pointer, 2 → 3.
      Axes, clouds, markers, segments, labels and legend unchanged.
    - **Limits (−265):** 16 footnotes → 9 limits (58). Deleted outright, checks
      removed and not retargeted: footnote 1, the version changelog (195 weighed,
      of which the distributions/Myanmar sentences — sampled 10,000, three-term,
      Myanmar P90 10,727, UCDP high 3,322, IISS 16,927 — move to section 8; the
      remaining 190, including the v3 refit percentages, v4/v7/v8/v9/v10/v11/
      v12/v13 notes and their totals, leave the page; the condensed history is
      section 8's version note, weighed 2, and the full history is the
      methodology documents); F12 span framing (4; now section 2's combined-deaths
      definition); F14 coupling coverage (6) and F16 coupling drawn (4; now
      section 7's intro/end paragraph). Moved to section 8: F6 weighting (5 →
      formula 8 with the legend formula's 6), F7 need ranges (26 → nine ranges
      18 in distributions; the four cross-vintage ranges and F7's prose 15 are
      covered by section 8's cross-vintage statement, already counted at 40),
      F8 rho/totals (3 → 4), F10 severity (4 → 7). Retained and renumbered:
      F9→L1 years (2), F2→L2 Myanmar (12 → 10; consequence sentence with 17.6M /
      19.4M dropped), F3→L3 Sudan (11 → 10; superseded 18,447 clause dropped),
      F4→L4 Gaza (7), F5→L5 Venezuela (9), F11→L6 funding (14), F13→L7 ACLED
      windows (3 → 4, "Two counts" pointer), F15→L9 deaths-meaning (3 → 2, Sudan
      P05 18,447 clause dropped); L8 factions (0) is new, from the one-picture
      note. Every retained limit's numbers are checked exactly as before.
    - **Counting corrections (weights now count prose numbers the v13 checks left
      uncounted; displayed at v13 too, so these are tally corrections, not new
      prose):** the section-8 formula's "1" (+1, inside formula 8), the second
      rho 0.5 in section 8 (+1, inside rho/totals 4), and the Yemen IPC subsection
      weighed in full (+3: 0.00% / 10,000 / 18.1M and the 2026-only spread were
      undercounted at v13). Quoted section titles' spelled numbers ("Two counts
      of deaths", "The fourteen crises, in numbers") are counted where displayed,
      per the item-10 rule.
    - **Unanchored 49 → 34 numbers** (53 → 40 entries; the extra entries are the
      14 zero-number driver rows — item 14's "4" was a miscount of the entry
      list, corrected here): footnote-1 refit percentages and historical totals
      (−13), Myanmar 19.4M (−1), the duplicate v1-scale statement in F6 (−2) and
      the coupling-intro 0.34 (−1) leave with their prose; the legend-key 9.5
      maximum (+1), section-8 severity 9.5 maximum (+1) and section-8 v1 scale
      bounds 1.00/2.00 (+2) enter. JUDGEMENT 1 unchanged (sampling noise ±0.01).
      Builder literals (META/drivers, BUILT_DATE, OP_COLORS, _SHORT_SOURCE) are
      now read from `build_treemap_v14.py`; META is byte-identical to v13's.
16. **v15 reconciliation (2026-12-19):** inventory 1,631 → 1,639 (+8), verifier
    1,632 → 1,640 (+8). Section 8's rho paragraph gains the sensitivity-sweep
    sentence (`methodology.md`): 2, 3 (the 2-in-3 same-side assertion,
    exact for a Gaussian copula at rho = 0.5), 0, 0.9 (the swept range) and
    237.4 / 239.3 / 254.2 / 258.0 (weighted median and P90 at rho 0 and 0.9,
    formatted from `rho-sweep.json`); the P90 label digit is not counted
    (item 10). Rho/totals 4 → 12 inside sections 1–4 + 8 (373 → 381); every
    other block unchanged. The boxes-sum 234.3M is now read from
    `rho-sweep.json` (rho = 0.5 arm) instead of hand-typed; value unchanged.
    Built/supersedes dates roll (19 December 2026 / 18 December v14 chart)
    at the same count; version tokens (v15 in the version note and
    methodology range) are not counted. DATA layer 809 → 815: six rho-sweep
    checks (provenance vs spec, arm list, need-total invariance, rho = 0.5
    weighted and need totals vs `weighted.json`, median/P90 rise across
    the sweep). The verifier–inventory difference stays the DRC +1 only
    (item 6); no `n=` weight was adjusted to hit a total. Unanchored and
    judgements unchanged (34 numbers / 40 entries; 1). Builder literals now
    read from `build_treemap.py`.

17. **v16 reconciliation (2026-12-19):** inventory 1,639 → 1,952 (+313),
    verifier 1,640 → 1,953 (+313). New attribution section ("Who
    publications point at, and how", after the coupling section; methods
    sections renumber in reading order only — headings are unnumbered):
    estimand totals (2025, 1,043 claims, 425 publications), per-crisis
    publication/claim counts, per-condition claim counts (n=), bar segment
    percentages ≥9%, and each crisis's largest-mechanism and
    most-pointed-at-party shares with 95% bootstrap intervals — all read
    from `attribution-summary.json`, recomputed from
    `attribution-corpus.csv` in the DATA layer. Limit 8 rewritten
    (attribution shares are not blame; +1 for 2025). Sources paragraph
    names the two attribution files (filenames not counted); built/
    supersedes roll to 19 December v15 at the same count. DATA layer
    815 → 912: corpus/summary sha256 pins, granularity-rule uniqueness,
    per-crisis n and mechanism shares recomputed from the CSV. The
    verifier–inventory difference stays the DRC +1 only. No model number
    changes value.
