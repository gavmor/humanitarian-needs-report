#!/usr/bin/env python3
"""Whole-page verifier for the humanitarian-needs-report (page v9).

Recomputes every displayed number from the inputs and fails (non-zero exit,
listing each mismatch) on any page-vs-data disagreement.

Two layers:
  DATA  — the four JSON data files recomputed from the SLURP (and, for IPC,
          recomputed from the SLURP v5 trials; the vendored
          ipc-gap-source.json cross-checks only the four crises whose need
          trials did not move): weighted-v6.json (percentile method
          "lower"), coupling-v6.json ("linear", scipy Spearman),
          ipc-gap-v6.json (nearest-rank), one-picture-v8.json
          (stride-20 subsample + subsample medians). A DATA failure
          means the page's data files disagree with the simulation.
          The vendored acled-deaths-source.json is a hand-entered
          upstream (transcribed from the 2026-12-08 ACLED digs), not a
          recomputation: the DATA layer pins its sha256 and cross-checks
          its figures and classes against acled-provenance.md and the
          design table in two-deaths-dimensions-design.md §3; the PAGE
          layer recomputes every displayed ACLED number from it.
  PAGE  — the exact displayed strings in index.html, checked against the
          JSONs / mc-spec-v6.json / data-v5.csv / the builders' literals /
          the methodology docs. Formatting follows number-inventory.md §0:
          treemap "lower", coupling "linear", IPC nearest-rank; legend-table
          multiplier 1dp vs tile multiplier 2dp off the same JSON value;
          IPC negatives as &minus;.

Result classes:
  FAIL        page-vs-data mismatch (or data-vs-SLURP mismatch). Fails the build.
  UNANCHORED  page matches its stated source, but that source is a hand-carried
              doc or literal with no upstream data file in the repo (severity
              for 9 of 14 crises, driver strings, the 62,775 / 15,468 figures
              via methodology-v2.md, the refit percentages via
              methodology-v3.md, the 19.4M via build_treemap_v2.py, the
              build date / supersedes line). Recorded, never silently passed
              as verified. A page-vs-stated-source mismatch here is a FAIL.
  JUDGEMENT   a stated judgement, computed nowhere ("sampling noise is about
              ±0.01"). Recorded, not a computed value.
  WARN / VINTAGE  data-vs-world staleness. Never fails the build. One
              warning fires at v9: mc-spec-v6.json's fits.coefficients_file
              still points at constrained-coeffs-v5.json while SLURP v5 was
              built from constrained-coeffs-v6.json — a stale pointer in a
              Phase 1 input the v8 build did not edit (methodology-v8.md).
              The v7 warnings are gone: the three footnote-11 funding-vintage
              warns (the page states the mixed vintages, checked per crisis
              against data-v5.csv), the README warning (README describes v9),
              and the IPC-provenance VINTAGE warning (provenance vendored in
              ipc-provenance.md, checked exactly against ipc-gap-v6.json).
              The v6 Syria/Venezuela VINTAGE warns are gone: both figures
              moved in v7 (methodology-v7.md). The ACLED provenance is
              vendored in acled-provenance.md and checked exactly against
              acled-deaths-source.json below, so no ACLED VINTAGE warning
              is needed either.

Tally note (2026-12-08): this verifier checks 1515 displayed numbers;
number-inventory.md lists 1513. The 2-number difference is the verifier's
DRC "Only 32 trials" overweight (n=4 for a 3-number string, +1) and its
Venezuela net overweight (+1: the conditional-table overweight of 2, partly
offset by the scatter-Venezuela sentence underweight of 1), both left open
deliberately — fixing either means changing this verifier's weight, which is
the verifier author's call; the inventory counts the displayed numbers.
The old +4 gap (verifier 1116 vs inventory 1112 at v6: coupling 443 vs 445,
IPC 160 vs 155, footnotes 100 vs 99) is reconciled, cause by cause, in
number-inventory.md §11 items 4–7: the inventory overcounted coupling by 2
(a 0.48 the intro does not display; a 10,000 the method note does not
display), undercounted IPC by 4 ("1" in "1 in 13", "3" in "Phase 3+", two
2026s in the method note) and footnotes by 1 ("v26.1"), and the verifier
overweights the DRC check by 1. Do not "fix" the remaining 2 by adjusting
an n= weight to hit a total.
v7 adds +30 over v6 (coupling +10, footnotes +18, one-picture +2) and the
footnote-11 mixed vintages add +5 (F11 9 → 14): 1116 → 1146 → 1151 here,
1112 → 1142 → 1145 → 1150 in the inventory. The v7 tally is recorded here
and reconciled against the inventory in number-inventory.md §11.
v8 adds +26 over v7 (footnotes +24, coupling +4, tiles -2, IPC 0):
1151 → 1177 here;
the inventory reconciliation is in number-inventory.md §11 item 8.
v9 adds +338 over v8 (comparison 267, legend 24, one-picture 21,
footnotes 19, sources 5, coupling 2): 1177 → 1515 here;
the inventory reconciliation is in number-inventory.md §11 item 10.
Counting rule for the v9 material (item 10): digit-runs count and
spelled-out counts count ("two", "fourteen", "single"); label digits
do not — H1/Q1/Q2/Q4, P10/P50/P90/P05/P95, version tokens (v6/v7/v8/v9,
filenames) — and neither do the fixed terms "one-picture" (section
name) and "one-sided" (violence type). Geometry counts alongside its
text twin, as before: a comparison-chart bar is 3 (P10/P50/P90), a
marker or diamond is 1 (the ACLED deaths value; its height duplicates
the median-need value already counted at the median circle).

Run:  python3 verify_page.py [html-path]     (default: index.html next to this script)
Reads only; never writes.
"""
import ast
import csv
import hashlib
import html as _html
import json
import math
import re
import statistics
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
HTML_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "index.html"

FAILS = []
WARNS = []
UNANCHORED = []
JUDGEMENTS = []
NUMBERS = 0        # displayed numbers checked (verifier tally 1515 at v9; see docstring note)
UNANCH_NUM = 0     # of NUMBERS, unanchored
JUDGE_NUM = 0      # of NUMBERS, judgements
DATA_CHECKS = 0    # JSON-vs-SLURP checks (not displayed numbers)

IPC_SOURCE_SHA256 = (
    "36046866b682448141c669aa818df46e5b34a60b60e2fd1f90cfe21763673b0e")

# sha256 of the vendored ACLED figures (transcribed from the 2026-12-08
# digs at vendoring time, 2026-12-08) — recorded in rebuild_all.py too.
ACLED_SOURCE_SHA256 = (
    "47fbf240669019c9bee7331b3c627ae8ab8a01a26e2cbd496402f122c1ec7d14")


def _n_text(s):
    """Displayed numbers in visible text s, per inventory §11 item 10:
    digit-runs count; spelled-out counts count; label digits do not
    (H1/Q1/Q2/Q4, P10/P50/P90/P05/P95, version tokens and filenames);
    'one-picture' (section name) and 'one-sided' (fixed term) do not.
    Numeric HTML entities (e.g. &#x27;) are unescaped first: without
    that, the '27' inside '&#x27;' would be counted as a displayed
    number (it inflated the v9 class-key total 21 -> 26 before the fix)."""
    t = _html.unescape(s)
    t = re.sub(r"one-picture", " ", t)
    t = re.sub(r"one-sided", " ", t)
    t = re.sub(r"\b[HQ][124]\b", " ", t)
    t = re.sub(r"\bP\d\d\b", " ", t)
    t = re.sub(r"\bv\d+\b", " ", t)
    t = re.sub(r"[\w.-]*-v\d+(?:\.\w+)?", " ", t)
    return len(re.findall(r"\d[\d,]*\.?\d*", t)) + len(re.findall(
        r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|"
        r"twelve|fourteen|single)\b", t, re.I))

CRISES_DISPLAY = ["Sudan", "Ukraine", "Yemen", "Afghanistan", "DR Congo",
                  "Syria", "Myanmar", "South Sudan", "Venezuela", "Colombia",
                  "Haiti", "Burkina Faso", "Gaza & OPT", "Chad"]
CRISES_WEIGHTED = ["Sudan", "Yemen", "Afghanistan", "Syria", "Myanmar",
                   "DR Congo", "Ukraine", "South Sudan", "Haiti",
                   "Gaza & OPT", "Chad", "Venezuela", "Colombia",
                   "Burkina Faso"]
CRISES_COUPLING = ["Sudan", "Yemen", "Myanmar", "DR Congo", "South Sudan",
                   "Chad", "Colombia", "Burkina Faso",
                   "Afghanistan", "Syria", "Ukraine", "Haiti", "Gaza & OPT",
                   "Venezuela"]


def fail(label, detail=""):
    FAILS.append((label, detail))
    print(f"FAIL {label}" + (f" — {detail}" if detail else ""))


def check(label, cond, detail="", n=0, unanchored=0, judgement=0):
    """A displayed-number check. n = numbers covered; unanchored/judgement
    = how many of those n are unanchored / judgements."""
    global NUMBERS, UNANCH_NUM, JUDGE_NUM
    NUMBERS += n
    UNANCH_NUM += unanchored
    JUDGE_NUM += judgement
    if cond:
        if unanchored:
            UNANCHORED.append((label, detail))
            print(f"UNANCHORED {label}"
                  + (f" — {detail}" if detail else ""))
        elif judgement:
            JUDGEMENTS.append((label, detail))
            print(f"JUDGEMENT {label}"
                  + (f" — {detail}" if detail else ""))
        return True
    fail(label, detail)
    return False


def data_check(label, cond, detail=""):
    global DATA_CHECKS
    DATA_CHECKS += 1
    if not cond:
        fail("DATA " + label, detail)
    return cond


def warn(label, detail=""):
    WARNS.append((label, detail))
    print(f"WARN {label}" + (f" — {detail}" if detail else ""))


def section(name):
    print(f"\n== {name} ==")


# --- percentile methods: one per section, never mixed (inventory §0.1) ---
def pct_lower(a, q):
    return float(np.percentile(a, q, method="lower"))


def pct_linear(a, q):
    return float(np.percentile(a, q, method="linear"))


def pct_nearest(a, p):
    s = np.sort(a)
    return float(s[int(np.ceil(p / 100.0 * len(s))) - 1])


def fmt_int(n):
    return f"{n:,.0f}"


def m2(v):
    """2dp rendering of a possibly-negative number, as in HTML (&minus;)."""
    return f"&minus;{abs(v):.2f}" if v < 0 else f"{v:.2f}"


def sgn2(v):
    """Signed 2dp number for HTML: &minus; for negatives, + for positives."""
    return f"&minus;{abs(v):.2f}" if v < 0 else f"+{v:.2f}"


def sev_color(score):
    t = min(1.0, max(0.0, (score - 8.0) / 2.0))
    lo = (0xDC, 0x26, 0x26)
    hi = (0x45, 0x0A, 0x0A)
    rgb = tuple(round(lo[i] + (hi[i] - lo[i]) * t) for i in range(3))
    return "#%02x%02x%02x" % rgb


def load_json(name):
    return json.load(open(HERE / name))


# --- load inputs ------------------------------------------------------------
section("inputs")
slurp = load_json("humanitarian-needs-v2.5.slurp.json")
check("SLURP is v5, 10,000 trials", slurp["version"] == "5"
      and slurp["PM_Trials"] == 10000,
      f"version={slurp.get('version')} trials={slurp.get('PM_Trials')}")
ids = {s.get("metadata", {}).get("coherenceId") for s in slurp["sips"]}
check("SLURP coherence id agrees across all 56 SIPs", len(ids) == 1
      and None not in ids, f"{len(ids)} distinct ids")
print(f"  SLURP {slurp.get('name')} v{slurp.get('version')} "
      f"coherence {next(iter(ids))[:16]}… "
      f"sha256 {hashlib.sha256((HERE / 'humanitarian-needs-v2.5.slurp.json').read_bytes()).hexdigest()[:16]}…")
d = {sip["name"]: np.asarray(sip["arguments"]["value"], dtype=float)
     for sip in slurp["sips"]}
weighted = load_json("weighted-v6.json")
coupling = load_json("coupling-v6.json")
coupling_v5 = load_json("coupling-v5.json")
ipc = load_json("ipc-gap-v6.json")
one = load_json("one-picture-v8.json")
spec = load_json("mc-spec-v6.json")
ipc_src = load_json("ipc-gap-source.json")
check("vendored ipc-gap-source.json sha256 matches the recorded hash",
      hashlib.sha256((HERE / "ipc-gap-source.json").read_bytes()).hexdigest()
      == IPC_SOURCE_SHA256)
acled_src = load_json("acled-deaths-source.json")
check("vendored acled-deaths-source.json sha256 matches the recorded hash",
      hashlib.sha256(
          (HERE / "acled-deaths-source.json").read_bytes()).hexdigest()
      == ACLED_SOURCE_SHA256)
check("ACLED denominator is 78,350 (the v1 normaliser)",
      acled_src["denominator"] == 78350
      and spec["max_deaths"] == 78350)
with open(HERE / "data-v5.csv", newline="") as f:
    csv_rows = list(csv.DictReader(f))
print(f"  data-v5.csv: {len(csv_rows)} rows")

# Builder literals, read from source (AST — no import side effects).
_b9 = ast.parse((HERE / "build_treemap_v9.py").read_text())
META, BUILT_DATE, OP_COLORS, _SHORT_SOURCE = None, None, None, None
for node in _b9.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 \
            and isinstance(node.targets[0], ast.Name):
        if node.targets[0].id == "META":
            META = ast.literal_eval(node.value)
        elif node.targets[0].id == "BUILT_DATE":
            BUILT_DATE = ast.literal_eval(node.value)
        elif node.targets[0].id == "OP_COLORS":
            OP_COLORS = ast.literal_eval(node.value)
        elif node.targets[0].id == "_SHORT_SOURCE":
            _SHORT_SOURCE = ast.literal_eval(node.value)
assert META and BUILT_DATE and OP_COLORS and _SHORT_SOURCE, \
    "META / BUILT_DATE / OP_COLORS / _SHORT_SOURCE not found in " \
    "build_treemap_v9.py"
_b9_src = (HERE / "build_treemap_v9.py").read_text()
_b2_src = (HERE / "build_treemap_v2.py").read_text()
_m2 = (HERE / "methodology-v2.md").read_text()
_m3 = (HERE / "methodology-v3.md").read_text()
_m4 = (HERE / "methodology-v4.md").read_text()
_m5 = (HERE / "methodology-v5.md").read_text()
_m7 = (HERE / "methodology-v7.md").read_text()
_m7f = re.sub(r"\s+", " ", _m7)  # flattened: prose phrases can span lines
_m8 = (HERE / "methodology-v8.md").read_text()
_m8f = re.sub(r"\s+", " ", _m8)  # flattened: prose phrases can span lines
_m9 = (HERE / "methodology-v9.md").read_text()
_m9f = re.sub(r"\s+", " ", _m9)  # flattened: prose phrases can span lines
_prov_acled = (HERE / "acled-provenance.md").read_text()
_readme = (HERE / "README.md").read_text()
# IPC_META / NO_GAP literals from make_ipc_gap_v6.py.
_mg = ast.parse((HERE / "make_ipc_gap_v6.py").read_text())
IPC_META, NO_GAP_LIT = None, None
for node in _mg.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 \
            and isinstance(node.targets[0], ast.Name):
        if node.targets[0].id == "IPC_META":
            IPC_META = ast.literal_eval(node.value)
        elif node.targets[0].id == "NO_GAP":
            NO_GAP_LIT = ast.literal_eval(node.value)
assert IPC_META and NO_GAP_LIT

html = HTML_PATH.read_text()
flat = re.sub(r"\s+", " ", html)
fig = html[html.index('<figure class="map chart"'):html.index("</figure>") + 9]
legend = html[html.index('<aside class="legend">'):html.index("</aside>") + 8]
legendf = re.sub(r"\s+", " ", legend)
op_start = html.index('<section class="one-picture">')
cpl_start = html.index('<section class="coupling">')
comp_start = html.index('<section class="coupling acled-comp">')
ipc_start = html.index('<section class="coupling ipc-gap">')
op_sec = html[op_start:cpl_start]
opf = re.sub(r"\s+", " ", op_sec)
cpl = html[cpl_start:comp_start]
comp_sec = html[comp_start:ipc_start]
compf = re.sub(r"\s+", " ", comp_sec)
ipc_sec = html[ipc_start:html.index("</section>", ipc_start) + 10]
ipcf = re.sub(r"\s+", " ", ipc_sec)
notes = html[html.index('<div class="notes">'):]
notes_ol = notes[notes.index("<ol>"):notes.index("</ol>") + 5]
lis = notes_ol.split("<li>")[1:]
assert len(lis) == 16, f"expected 16 footnotes, found {len(lis)}"
sources_p = re.search(r'<p class="sources">.*?</p>', html, re.DOTALL).group(0)
sources_f = re.sub(r"\s+", " ", sources_p)
script = html[html.index("<script>"):html.index("</script>") + 9]
by_name = {c["name"]: c for c in weighted["crises"]}
spec_by_name = {c["name"]: c for c in spec["crises"]}


def csv_val(crisis, figure, field="value"):
    """Value(s) of a data-v5.csv figure for a crisis (exact figure name)."""
    return [r[field] for r in csv_rows
            if r["crisis"] == crisis and r["figure"] == figure]


def csv_funding(crisis):
    return [r for r in csv_rows
            if r["crisis"] == crisis and r["figure"] == "funding coverage"]


# =====================================================================
# DATA LAYER — JSON files recomputed from the SLURP
# =====================================================================
section("DATA weighted-v6.json vs SLURP (method 'lower')")
for c in CRISES_WEIGHTED:
    row = by_name[c]
    for var in ("need", "deaths", "multiplier", "weighted"):
        for key, q in (("p10", 10), ("p50", 50), ("p90", 90)):
            raw = pct_lower(d[f"{c}/{var}"], q)
            exp = float(round(raw)) if var == "deaths" else round(raw, 2)
            data_check(f"{c} {var} {key}", row[var][key] == exp,
                       f"json {row[var][key]} vs recomputed {exp}")
for var in ("need", "weighted"):
    tot = sum(d[f"{c}/{var}"] for c in CRISES_WEIGHTED)
    for key, q in (("p10", 10), ("p50", 50), ("p90", 90)):
        data_check(f"totals {var} {key}",
                   weighted["totals"][var][key]
                   == round(pct_lower(tot, q), 2))
data_check("weighted rho/seed/trials vs mc-spec",
           weighted["rho"] == spec["rho"] and weighted["seed"] == spec["seed"]
           and weighted["trials"] == spec["trials"])
print(f"  weighted data checks done ({DATA_CHECKS} so far)")

section("DATA coupling-v6.json vs SLURP (method 'linear', scipy Spearman)")


def is_constant(a):
    lo, hi = float(a.min()), float(a.max())
    return hi - lo <= 1e-9 * max(1.0, abs(float(np.median(a))))


def cond_rows(deaths, need):
    order = np.argsort(deaths, kind="stable")
    quart = np.empty(10000, dtype=int)
    for i in range(4):
        quart[order[i * 2500:(i + 1) * 2500]] = i
    cond = {}
    for i, label in enumerate(["Q1", "Q2", "Q3", "Q4"]):
        sub, sub_d = need[quart == i], deaths[quart == i]
        cond[label] = {"p10": pct_linear(sub, 10), "p50": pct_linear(sub, 50),
                       "p90": pct_linear(sub, 90),
                       "deaths_p50": pct_linear(sub_d, 50)}
    return cond


kinds = {}
for c in CRISES_COUPLING:
    dc, nc = is_constant(d[f"{c}/deaths"]), is_constant(d[f"{c}/need"])
    kinds[c] = ("both-points" if (dc and nc) else
                "need-point" if nc else
                "deaths-point" if dc else "coupled")
data_check("coupled_crises list",
           coupling["coupled_crises"]
           == [c for c in CRISES_COUPLING if kinds[c] == "coupled"])
data_check("degenerate kinds",
           {c: coupling["degenerate"][c]["kind"]
            for c in coupling["degenerate"]} ==
           {c: kinds[c] for c in CRISES_COUPLING if kinds[c] != "coupled"})
data_check("scatter_stride == 20", coupling["scatter_stride"] == 20)
data_check("gaussian expectation == 6/pi*asin(0.25)",
           abs(coupling["gaussian_expectation_rho_0.5"]
               - 6 / math.pi * math.asin(0.25)) < 1e-12)
vals = []
for c in coupling["coupled_crises"]:
    deaths, need = d[f"{c}/deaths"], d[f"{c}/need"]
    rho, _ = spearmanr(deaths, need)
    vals.append(rho)
    row = coupling["per_crisis"][c]
    data_check(f"{c} spearman", abs(rho - row["spearman"]) < 1e-12,
               f"slurp {rho:.6f} vs json {row['spearman']}")
    for key, q in (("q1", 25), ("q2", 50), ("q3", 75)):
        data_check(f"{c} deaths {key}",
                   abs(pct_linear(deaths, q) - row["deaths_quartiles"][key]) < 1e-6)
    cond = cond_rows(deaths, need)
    for q in ("Q1", "Q2", "Q3", "Q4"):
        for key in ("p10", "p50", "p90", "deaths_p50"):
            data_check(f"{c} {q} {key}",
                       abs(cond[q][key]
                           - row["need_given_deaths_quartile"][q][key]) < 1e-9)
    idx = np.arange(0, 10000, 20)
    for key, arr in (("deaths", deaths), ("need", need)):
        stored = np.asarray(coupling["scatter"][c][key])
        data_check(f"{c} scatter {key} == every-20th trial",
                   len(stored) == 500
                   and np.allclose(stored, arr[idx], atol=0.06))
data_check("spearman_mean",
           abs(float(np.mean(vals)) - coupling["spearman_mean"]) < 1e-12)
for c in CRISES_COUPLING:
    if kinds[c] == "coupled":
        continue
    deaths, need = d[f"{c}/deaths"], d[f"{c}/need"]
    row = coupling["per_crisis"][c]
    if kinds[c] == "deaths-point":
        # Conditioning on a constant deaths figure conditions on nothing:
        # every quartile cell is the overall need distribution, and the
        # quartile cut-offs are all the point itself. Ranking constant
        # deaths would give an arbitrary slice of the trial order, so the
        # verifier must NOT recompute cond rows by ranking here.
        dc = round(float(np.median(deaths)))
        data_check(f"{c} spearman is None", row["spearman"] is None)
        data_check(f"{c} deaths_constant == {dc}",
                   row["deaths_constant"] == dc)
        data_check(f"{c} deaths_quartiles all == {dc}",
                   row["deaths_quartiles"] == {"q1": dc, "q2": dc, "q3": dc})
        data_check(f"{c} deaths_range == [{dc}, {dc}]",
                   row["deaths_range"] == [dc, dc])
        data_check(f"{c} need_range == full sampled range",
                   abs(row["need_range"][0] - float(need.min())) < 1e-9
                   and abs(row["need_range"][1] - float(need.max())) < 1e-9)
        data_check(f"{c} has no need_constant", "need_constant" not in row)
        overall = {"p10": pct_linear(need, 10), "p50": pct_linear(need, 50),
                   "p90": pct_linear(need, 90), "deaths_p50": dc}
        for q in ("Q1", "Q2", "Q3", "Q4"):
            for key in ("p10", "p50", "p90", "deaths_p50"):
                data_check(f"{c} {q} {key} == overall need percentile",
                           abs(overall[key]
                               - row["need_given_deaths_quartile"][q][key])
                           < 1e-9)
        sc = coupling["scatter"][c]
        data_check(f"{c} scatter deaths all == {dc}",
                   len(sc["deaths"]) == 500 and set(sc["deaths"]) == {dc})
        data_check(f"{c} scatter need == every 20th trial",
                   np.allclose(np.asarray(sc["need"]),
                               need[np.arange(0, 10000, 20)], atol=0.001))
        continue
    need_c = float(need[0])
    data_check(f"{c} spearman is None", row["spearman"] is None)
    data_check(f"{c} need_constant == {need_c}",
               row["need_constant"] == need_c)
    cond = cond_rows(deaths, need)
    for q in ("Q1", "Q2", "Q3", "Q4"):
        for key in ("p10", "p50", "p90", "deaths_p50"):
            data_check(f"{c} {q} {key} (degenerate)",
                       abs(cond[q][key]
                           - row["need_given_deaths_quartile"][q][key]) < 1e-9)
    if kinds[c] == "both-points":
        dc = round(float(np.median(deaths)))
        data_check(f"{c} deaths_constant == {dc}",
                   row["deaths_constant"] == dc)
        data_check(f"{c} scatter is the single point",
                   coupling["scatter"][c] == {"deaths": [dc],
                                              "need": [need_c]})
    else:
        sc = coupling["scatter"][c]
        data_check(f"{c} scatter need all == {need_c}",
                   len(sc["need"]) == 500 and set(sc["need"]) == {need_c})
        data_check(f"{c} scatter deaths == every 20th trial",
                   np.allclose(np.asarray(sc["deaths"]),
                               deaths[np.arange(0, 10000, 20)], atol=0.06))
        for key, q in (("q1", 25), ("q2", 50), ("q3", 75)):
            data_check(f"{c} deaths {key}",
                       abs(pct_linear(deaths, q)
                           - row["deaths_quartiles"][key]) < 1e-6)
print(f"  coupling data checks done ({DATA_CHECKS} so far)")

section("DATA ipc-gap-v6.json vs SLURP (nearest-rank) + vendored cross-check")
need = {s["name"][:-5]: np.asarray(s["arguments"]["value"], dtype=float)
        for s in slurp["sips"] if s["name"].endswith("/need")}
# v8: the gap is RECOMPUTED from the SLURP v5 trials, not copied from the
# vendored v3 experiment results. The vendored file cross-checks only the
# four crises whose need trials are bit-identical to the v3 SLURP
# (Afghanistan, DR Congo, South Sudan, Haiti); Sudan, Yemen and Myanmar
# moved in v8, so only their IPC points must match the vendored file.
UNCHANGED_IPC = ("Afghanistan", "DR Congo", "South Sudan", "Haiti")
gaps = {}
for c in sorted(ipc["per_crisis"]):
    r = ipc_src["per_crisis"][c]
    g = ipc["per_crisis"][c]
    pin, ipc_pt = need[c], IPC_META[c]["ipc_point"]
    gap = pin - ipc_pt
    gaps[c] = gap
    data_check(f"{c} ipc_point == IPC_META literal",
               g["ipc_point"] == ipc_pt, f"{g['ipc_point']} vs {ipc_pt}")
    for key, arr, q in (("pin_p10", pin, 10), ("pin_p50", pin, 50),
                        ("pin_p90", pin, 90), ("gap_p10", gap, 10),
                        ("gap_p50", gap, 50), ("gap_p90", gap, 90)):
        data_check(f"{c} {key} from SLURP",
                   abs(pct_nearest(arr, q) - g[key]) < 1e-9)
    data_check(f"{c} P(IPC>PiN) from SLURP",
               abs(float(np.mean(pin < ipc_pt)) - g["p_ipc_gt_pin"]) < 1e-9)
    data_check(f"{c} pin_min from SLURP",
               abs(g["pin_min"] - float(np.min(pin))) < 1e-9)
    data_check(f"{c} pin_max from SLURP",
               abs(g["pin_max"] - float(np.max(pin))) < 1e-9)
    data_check(f"{c} source/midpoint == IPC_META literal",
               g["source"] == IPC_META[c]["source"]
               and g["midpoint"] == IPC_META[c]["midpoint"])
    if c in UNCHANGED_IPC:
        for key in ("pin_p10", "pin_p50", "pin_p90", "gap_p10",
                    "gap_p50", "gap_p90", "p_ipc_gt_pin"):
            data_check(f"{c} {key} == vendored v3 experiment",
                       g[key] == r[key], f"{g[key]} vs {r[key]}")
    else:
        data_check(f"{c} ipc_point == vendored v3 experiment (count unchanged)",
                   g["ipc_point"] == r["ipc_point"])
total_gap = np.sum(np.vstack([gaps[c] for c in sorted(gaps)]), axis=0)
sg = ipc["summed_gap"]
for key, q in (("p10", 10), ("p50", 50), ("p90", 90)):
    data_check(f"summed gap {key} from SLURP",
               abs(pct_nearest(total_gap, q) - sg[key]) < 1e-9)
data_check("sum of medians from SLURP",
           abs(sum(pct_nearest(gaps[c], 50) for c in gaps)
               - sg["sum_of_medians"]) < 1e-9)
data_check("sum of P10s from SLURP",
           abs(sum(pct_nearest(gaps[c], 10) for c in gaps)
               - sg["sum_of_p10s"]) < 1e-9)
data_check("sum of P90s from SLURP",
           abs(sum(pct_nearest(gaps[c], 90) for c in gaps)
               - sg["sum_of_p90s"]) < 1e-9)
data_check("median_minus_sum_of_medians from SLURP",
           abs(sg["p50"] - sg["sum_of_medians"]
               - sg["median_minus_sum_of_medians"]) < 1e-9)
data_check("P(total<0) from SLURP",
           abs(float(np.mean(total_gap < 0)) - sg["p_total_gap_lt_0"]) < 1e-9)
neg = np.where(total_gap < 0)[0]
data_check("negative_trials == recomputed list from SLURP (any length)",
           sg["negative_trials"] == [
               {"trial": int(i), "total_gap": float(total_gap[i])}
               for i in neg],
           f"json {sg['negative_trials']} vs recomputed {list(neg)}")
data_check("summed_ipc_points == sum of IPC_META points",
           abs(sg["summed_ipc_points"]
               - sum(IPC_META[c]["ipc_point"] for c in IPC_META)) < 1e-9)
data_check("summed_pin_p50s == sum of recomputed pin_p50s",
           abs(sg["summed_pin_p50s"]
               - sum(pct_nearest(need[c], 50) for c in gaps)) < 1e-9)
varying = {c: v for c, v in need.items() if len(np.unique(v)) > 1}
M = np.vstack([varying[c] for c in sorted(varying)])
C = np.corrcoef(M)
off = C[np.triu_indices(len(varying), 1)]
cc = ipc["checks"]["cross_crisis_need_corr"]
data_check("cross-crisis corr min/max from SLURP",
           abs(float(off.min()) - cc["min"]) < 1e-9
           and abs(float(off.max()) - cc["max"]) < 1e-9)
data_check("cross-crisis corr within +/-0.02 of zero",
           float(off.min()) > -0.02 and float(off.max()) < 0.02,
           f"{off.min():+.4f} to {off.max():+.4f} "
           f"({len(varying)} varying SIPs)")
data_check("no_gap == NO_GAP literal in make_ipc_gap_v6.py",
           ipc["no_gap"] == NO_GAP_LIT)
print(f"  IPC data checks done ({DATA_CHECKS} total data checks)")

section("DATA one-picture-v8.json vs SLURP + ipc-gap-v6.json + weighted-v6.json")
op_per = one["per_crisis"]
op_sc = one["scatter"]
data_check("one-picture stride == 20", one["stride"] == 20)
data_check("one-picture has all 14 crises",
           set(op_per) == set(CRISES_DISPLAY) and set(op_sc) == set(CRISES_DISPLAY))
_wmax = max(statistics.median(d[f"{c}/weighted"][::20])
            for c in CRISES_DISPLAY)
for c in CRISES_DISPLAY:
    de = d[f"{c}/deaths"][::20]
    ne = d[f"{c}/need"][::20]
    we = d[f"{c}/weighted"][::20]
    row = op_per[c]
    # v8: no crisis collapses to a single point — Venezuela's
    # deaths are a point but its need varies, so its 500 trials are a
    # vertical cloud at deaths = 2, stored like every other crisis.
    data_check(f"{c} scatter deaths == rounded every-20th trial",
               op_sc[c]["deaths"] == [round(float(v), 1) for v in de])
    data_check(f"{c} scatter need == rounded every-20th trial",
               op_sc[c]["need"] == [round(float(v), 3) for v in ne])
    data_check(f"{c} scatter n == 500", len(op_sc[c]["deaths"]) == 500
               and len(op_sc[c]["need"]) == 500)
    if c == "Venezuela":
        data_check("Venezuela scatter is a vertical cloud at deaths = 2",
                   set(op_sc[c]["deaths"]) == {2.0}
                   and len(op_sc[c]["need"]) == 500
                   and min(op_sc[c]["need"])
                   < by_name["Venezuela"]["need"]["p10"]
                   and max(op_sc[c]["need"])
                   > by_name["Venezuela"]["need"]["p90"])
    for key, arr in (("deaths_median", de), ("need_median", ne),
                     ("weighted_median", we)):
        data_check(f"{c} {key} == statistics.median of the subsample",
                   row[key] == statistics.median(arr))
    data_check(f"{c} radius == 4 + 9*sqrt(w_med / WMAX)",
               abs(row["radius"]
                   - (4.0 + 9.0 * (row["weighted_median"] / _wmax) ** 0.5)) < 1e-9)
    exp_ipc = ipc["per_crisis"][c]["ipc_point"] if c in ipc["per_crisis"] else None
    data_check(f"{c} ipc_point == ipc-gap-v6.json (None if absent)",
               row["ipc_point"] == exp_ipc)
    # Subsample medians vs published full-trial P50s: a few percent off is
    # expected for 500 points; the compute script flags >5% as CHECK.
    for key, pub_key in (("deaths_median", "deaths"),
                         ("need_median", "need"),
                         ("weighted_median", "weighted")):
        want = by_name[c][pub_key]["p50"]
        got = row[key]
        pct = 100.0 * (got - want) / want if want else 0.0
        data_check(f"{c} {key} within 5% of published P50",
                   abs(pct) <= 5, f"subsample {got:.2f} vs published {want:.2f} ({pct:+.2f}%)")
print(f"  one-picture data checks done ({DATA_CHECKS} total data checks)")

section("DATA acled-deaths-source.json vs acled-provenance.md + design §3")
# The vendored ACLED figures are a hand-entered upstream, not a
# recomputation: pin the file (sha256 above), cross-check every plotted
# figure and class against the provenance table, and recompute every
# multiplier / ACLED-weighted median from weighted-v6.json — the design
# §3 table (secondary figures) and the plotted-figure recomputations
# (Myanmar/Sudan) are the independent anchors.
_prov_rows = {}
for _m in re.finditer(r"^\| ([A-Za-z &]+) \| ([^|]+) \| ([A-Z]) —",
                      _prov_acled, re.MULTILINE):
    _prov_rows[_m.group(1).strip()] = (_m.group(2).strip(), _m.group(3))
data_check("ACLED provenance table has all 14 crises",
           set(_prov_rows) == set(CRISES_DISPLAY),
           f"provenance crises: {sorted(_prov_rows)}")
_SUPER = {"A": "\u1d2c", "B": "\u1d2e", "C": "\u1d9c", "D": "\u1d30",
          "E": "\u1d31", "F": "\u1da0", "G": "\u1d33"}
# Marker form per coverage class (design §4): solid diamond = class B
# (full-year, three event types); open diamond with a rightward arrow =
# a lower bound (class C "over"/"≥" figures and class E H1-only figures);
# triangle = class D (shifted 12-month window). No marker = class F/G.
# All three plotted class-C figures happen to be lower bounds, so no
# solid diamond is drawn for a class-C crisis in v9.
_ACLED_MARKER = {"Burkina Faso": "solid-diamond", "Chad": "solid-diamond",
                 "DR Congo": "solid-diamond",
                 "Afghanistan": "lower-bound", "Venezuela": "lower-bound",
                 "Yemen": "lower-bound", "Myanmar": "lower-bound",
                 "Sudan": "lower-bound", "Syria": "lower-bound",
                 "Gaza & OPT": "triangle", "Ukraine": "triangle"}
ACLED = {}
for _name, _row in acled_src["per_crisis"].items():
    _v = _row["plotted_value"]
    _prov_val, _prov_cls = _prov_rows[_name]
    data_check(f"ACLED {_name} class {_row['class']} == provenance table",
               _prov_cls == _row["class"])
    if _v is None:
        data_check(f"ACLED {_name} no plotted figure (class "
                   f"{_row['class']})",
                   _prov_val in ("—", "927, table-only")
                   and _row.get("table_only_value") in (None, 927))
        ACLED[_name] = {"value": None, "multiplier": None,
                        "weighted_median": None,
                        "table_only": _row.get("table_only_value"),
                        "class": _row["class"],
                        "window": _row["window"],
                        "secondary": _row["secondary"]}
        continue
    data_check(f"ACLED {_name} plotted {_row['plotted_display']} in "
               f"provenance table",
               _row["plotted_display"] in _prov_val
               or _row["plotted_display"] == _prov_val.split(" (")[0])
    _mult = 1 + _v / acled_src["denominator"]
    _wtd = by_name[_name]["need"]["p50"] * _mult
    _qual = "≥" if _row["lower_bound"] else (
        "~" if _row["approximate"] else "")
    ACLED[_name] = {"value": _v, "multiplier": _mult,
                    "weighted_median": _wtd, "qualifier": _qual,
                    "display": _row["plotted_display"],
                    "class": _row["class"],
                    "window": _row["window"],
                    "secondary": _row["secondary"],
                    "table_only": _row.get("table_only_value")}
data_check("ACLED South Sudan has no multiplier (table-only Q2 927)",
           ACLED["South Sudan"]["multiplier"] is None
           and ACLED["South Sudan"]["table_only"] == 927)
data_check("ACLED class key: A–G rows exist in the provenance class table",
           all(re.search(rf"^\| {k} \|", _prov_acled, re.MULTILINE)
               for k in "ABCDEFG")
           and set(acled_src["classes"]) == set("ABCDEFG"))
# Design §3 table (secondary figures where two exist) + the plotted
# recomputations for Myanmar/Sudan (design §3 uses the secondaries
# ~15,100 / ~19,000; the page plots the ACLED-primary figures).
_DESIGN_V3 = {"Afghanistan": (475, 1.0061, 22.13),
              "Burkina Faso": (5209, 1.0665, 4.70),
              "Chad": (247, 1.0032, 4.06),
              "DR Congo": (6969, 1.0889, 16.57),
              "Gaza & OPT": (18350, 1.2342, 4.44),
              "Myanmar": (15100, 1.1927, 19.89),
              "Sudan": (19000, 1.2425, 41.51),
              "Syria": (7692, 1.0982, 17.13),
              "Ukraine": (78000, 1.9955, 21.55),
              "Venezuela": (239, 1.0031, 12.37),
              "Yemen": (1896, 1.0242, 23.58)}
for _n, (_v, _m, _w) in _DESIGN_V3.items():
    data_check(f"design §3 {_n}: 1+{_v}/78350 == {_m}, weighted == {_w}M",
               abs(1 + _v / 78350 - _m) < 0.00005
               and abs(by_name[_n]["need"]["p50"] * (1 + _v / 78350)
                       - _w) < 0.005)
data_check("plotted Myanmar over 13,700 -> multiplier >=1.1749, "
           "weighted >=19.60M",
           abs(ACLED["Myanmar"]["multiplier"] - 1.1749) < 0.00005
           and abs(ACLED["Myanmar"]["weighted_median"] - 19.60) < 0.005)
data_check("plotted Sudan over 17,000 -> multiplier >=1.2170, "
           "weighted >=40.66M",
           abs(ACLED["Sudan"]["multiplier"] - 1.2170) < 0.00005
           and abs(ACLED["Sudan"]["weighted_median"] - 40.66) < 0.005)
for _n in _DESIGN_V3:
    if _n in ("Myanmar", "Sudan"):
        continue
    data_check(f"plotted {_n} == design §3 figure "
               f"(multiplier {ACLED[_n]['multiplier']:.4f})",
               abs(ACLED[_n]["multiplier"] - _DESIGN_V3[_n][1]) < 0.00005
               and abs(ACLED[_n]["weighted_median"]
                       - _DESIGN_V3[_n][2]) < 0.005)
print(f"  ACLED data checks done ({DATA_CHECKS} total data checks)")

# =====================================================================
# PAGE CHECKS
# =====================================================================
# PAGE LAYER — index.html vs the data
# =====================================================================
section("PAGE title + lede")
need_years = {r["year"] for r in csv_rows
              if r["figure"].startswith("people in need")}
# The two 2025 need rows are vintage fit-point anchors, documented in
# methodology-v8.md — Sudan's exact 2025 figure and Myanmar's revised
# 2025 figure — not current-cycle PiN.
need_2025_rows = [(r["crisis"], r["value"]) for r in csv_rows
                  if r["figure"].startswith("people in need")
                  and r["year"] == "2025"]
death_years = {r["year"] for r in csv_rows if "deaths" in r["figure"]
               and "homicides" not in r["figure"]}
check("title years 2026 / 2025 (not displayed on the page)",
      "<title>People needing aid in 2026, weighted by 2025 "
      "organised-violence deaths (UCDP)" in html
      and need_years == {"2026", "2025"}
      and need_2025_rows == [("Sudan", "30.4"), ("Myanmar", "21.9")]
      and death_years == {"2025"},
      f"need years {need_years}, 2025 rows {need_2025_rows}, "
      f"deaths years {death_years}", n=0)
check("H1 years 2026 / 2025",
      "<h1>People needing humanitarian aid in 2026, weighted by 2025 "
      "organised-violence deaths (UCDP)</h1>" in html, n=2)
check("lede 'Fourteen crises' (word = count)",
      "Fourteen crises" in html and len(weighted["crises"]) == 14, n=1)
nt, wt = weighted["totals"]["need"], weighted["totals"]["weighted"]
check("lede need total 186.1 (180.0–194.6)",
      f"{nt['p50']:.1f} million people" in flat
      and f"P10&ndash;P90 {nt['p10']:.1f}&ndash;{nt['p90']:.1f}M" in flat,
      n=3)
check("lede weighted total 236.6 (215.0–252.7)",
      f"The weighted total is <b>{wt['p50']:.1f}M</b>" in flat
      and f"P10&ndash;P90 {wt['p10']:.1f}&ndash;{wt['p90']:.1f}M" in flat,
      n=3)
check("lede claim: Sudan is the largest box",
      max(CRISES_DISPLAY, key=lambda c: by_name[c]["weighted"]["p50"])
      == "Sudan")
check("lede claim: Ukraine carries the highest multiplier",
      max(CRISES_DISPLAY, key=lambda c: by_name[c]["multiplier"]["p50"])
      == "Ukraine")

section("PAGE treemap tiles — text (recomputed layout) + geometry")


def squarify(items, x, y, w, h):
    total = sum(v for _, v in items)
    scale = (w * h) / total
    items = [(k, v * scale) for k, v in items]
    rects = {}
    _bisect(items, x, y, w, h, rects)
    return rects


def _bisect(items, x, y, w, h, rects):
    if not items:
        return
    if len(items) == 1:
        rects[items[0][0]] = (x, y, w, h)
        return
    total = sum(v for _, v in items)
    half = total / 2.0
    cum, cut = 0.0, 1
    for i, (_, v) in enumerate(items):
        cum += v
        if abs(cum - half) <= abs(cum - v - half):
            cut = i + 1
        else:
            break
    cut = max(1, min(cut, len(items) - 1))
    a, b = items[:cut], items[cut:]
    sa = sum(v for _, v in a)
    if w >= h:
        wa = w * sa / total
        _bisect(a, x, y, wa, h, rects)
        _bisect(b, x + wa, y, w - wa, h, rects)
    else:
        ha = h * sa / total
        _bisect(a, x, y, w, ha, rects)
        _bisect(b, x, y + ha, w, h - ha, rects)


def wrap(text, fs, bold, maxw):
    cw = fs * (0.60 if bold else 0.52)
    words, lines, cur = text.split(" "), [], ""
    for wd in words:
        trial = f"{cur} {wd}".strip()
        if len(trial) * cw <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


W, H = 880, 600
order = sorted(CRISES_DISPLAY, key=lambda c: -by_name[c]["weighted"]["p50"])
rects = squarify([(c, by_name[c]["weighted"]["p50"]) for c in order], 0, 0, W, H)
exp_texts, tile_numbers = [], 0
sev_shown_map = {}
for name in order:
    sev, _drv = META[name]
    c = by_name[name]
    x, y, w, h = rects[name]
    pad, maxw, avail_h = 8, w - 16, h - 16
    name_fs = 16 if w >= 170 else (14 if w >= 120 else 12)
    cands = [(ln, name_fs, True) for ln in wrap(name, name_fs, True, maxw)]
    need_line = f'{c["need"]["p50"]:.1f}M in need'
    joined = f'{need_line} \u00b7 severity {sev:.1f}'
    cands.append((joined, 12.5, False) if len(joined) * 12.5 * 0.52 <= maxw
                 else (need_line, 12.5, False))
    det_full = (f'\u00d7{c["multiplier"]["p50"]:.2f} \u00b7 '
                f'{fmt_int(c["deaths"]["p50"])} organised-violence '
                f'deaths in 2025')
    det_mid = (f'\u00d7{c["multiplier"]["p50"]:.2f} \u00b7 '
               f'{fmt_int(c["deaths"]["p50"])} organised-violence deaths')
    det_short = f'\u00d7{c["multiplier"]["p50"]:.2f}'
    chosen = None
    for det in (det_full, det_mid, det_short):
        if len(det) * 11.5 * 0.52 <= maxw:
            cands.append((det, 11.5, False))
            chosen = det
            break
    if chosen == det_short and c["deaths"]["p50"] > 0:
        num = fmt_int(c["deaths"]["p50"])
        if len(num) * 11.5 * 0.52 <= maxw:
            cands.append((num, 11.5, False))
    while cands and sum(fs + 4 for _, fs, _ in cands) - 4 > avail_h:
        non_name = [j for j, (_, _, b) in enumerate(cands) if not b]
        cands.pop(non_name[-1] if non_name else -1)
    exp_texts.extend(t for t, _, _ in cands)
    sev_shown_map[name] = any("severity" in t for t, _, _ in cands)
    # numbers carried by this tile's text: need 1 + severity (if shown) 1
    # + multiplier 1 + deaths 1
    tile_numbers += 3 + (1 if sev_shown_map[name] else 0)
got_texts = [_html.unescape(t) for t in
             re.findall(r'<text[^>]*>([^<]*)</text>', fig)]
check("treemap tile text: all 45 label strings match the recomputed layout",
      got_texts == exp_texts,
      f"got {len(got_texts)} texts, expected {len(exp_texts)}"
      + ("" if got_texts == exp_texts else
         f"; first diff: {[ (a, b) for a, b in zip(got_texts, exp_texts) if a != b][:3]}"),
      n=tile_numbers)
# severity shown on tiles: the 7 largest only (layout) — the 9 unanchored
# severities are flagged here too (page-vs-META literal).
sev_shown = [c for c in order if sev_shown_map[c]]
# per-tile text groups, in display order (severity values collide across
# crises — 9.2 is both DR Congo's and Afghanistan's — so a global substring
# search cannot attribute a severity to a tile).
_groups = re.findall(r'<g clip-path="url\(#c\d+\)"[^>]*>(.*?)</g>',
                     fig, re.DOTALL)
assert len(_groups) == 14, f"expected 14 tile groups, found {len(_groups)}"
group_texts = [[_html.unescape(t) for t in
                re.findall(r'<text[^>]*>([^<]*)</text>', g)]
               for g in _groups]
for _i, c in enumerate(order):
    # only the severities actually shown on a tile count here (7); the other
    # 7 live in the legend table only and are counted there. Of the 7 shown,
    # none is among the 5 in data-v5.csv — all 7 are META-only.
    n_un = 1 if (sev_shown_map[c]
                 and c not in ("Gaza & OPT", "Chad", "Venezuela",
                               "Colombia", "Burkina Faso")) else 0
    _shown = any("severity" in t for t in group_texts[_i])
    check(f"tile severity {c} {META[c][0]:.1f}",
          _shown == sev_shown_map[c]
          and (not _shown
               or f"severity {META[c][0]:.1f}" in " | ".join(group_texts[_i])),
          "shown on tile" if _shown else "table only",
          n=0, unanchored=n_un)

# --- geometry: tile / core / frame rects, 0.1 px ---
trect = re.findall(
    r'<rect x="(-?[\d.]+)" y="(-?[\d.]+)" width="([\d.]+)" height="([\d.]+)" '
    r'fill="#[0-9a-f]+" stroke="#ffffff" stroke-width="2"/>', fig)
frect = re.findall(
    r'<rect x="(-?[\d.]+)" y="(-?[\d.]+)" width="([\d.]+)" height="([\d.]+)" '
    r'fill="none" stroke="#a8a29e" stroke-width="1" '
    r'stroke-dasharray="4 3"/>', fig)
crect = re.findall(
    r'<rect x="(-?[\d.]+)" y="(-?[\d.]+)" width="([\d.]+)" height="([\d.]+)" '
    r'fill="#[0-9a-f]+" opacity="0.85"/>', fig)


def _f4(t):
    return tuple(float(v) for v in t)


def _close(a, b, tol=0.051):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def _centre_in(r, tile):
    cx, cy = r[0] + r[2] / 2, r[1] + r[3] / 2
    return tile[0] - 1 <= cx <= tile[0] + tile[2] + 1 \
        and tile[1] - 1 <= cy <= tile[1] + tile[3] + 1


geo_n = 0
for name in order:
    c = by_name[name]
    x, y, w, h = rects[name]
    med, p10, p90 = (c["weighted"]["p50"], c["weighted"]["p10"],
                     c["weighted"]["p90"])
    check(f"tile rect {name}",
          any(_close(_f4(r), (x, y, w, h)) for r in trect),
          f"expected {x:.1f},{y:.1f} {w:.1f}x{h:.1f}")
    geo_n += 1
    s10, s90 = (p10 / med) ** 0.5, (p90 / med) ** 0.5
    if s10 < 0.98:
        cw, ch = w * s10, h * s10
        exp = (x + (w - cw) / 2, y + (h - ch) / 2, cw, ch)
        check(f"tile core {name} (s10={s10:.3f} < 0.98)",
              any(_close(_f4(r), exp) for r in crect),
              f"expected {tuple(f'{v:.1f}' for v in exp)}")
        geo_n += 1
    else:
        check(f"tile core {name} correctly absent (s10={s10:.3f} >= 0.98)",
              not any(_centre_in(_f4(r), (x, y, w, h)) for r in crect))
    if s90 > 1.02:
        fw, fh = w * s90, h * s90
        exp = (x + (w - fw) / 2, y + (h - fh) / 2, fw, fh)
        check(f"tile frame {name} (s90={s90:.3f} > 1.02)",
              any(_close(_f4(r), exp) for r in frect),
              f"expected {tuple(f'{v:.1f}' for v in exp)}")
        geo_n += 1
    else:
        check(f"tile frame {name} correctly absent (s90={s90:.3f} <= 1.02)",
              not any(_centre_in(_f4(r), (x, y, w, h)) for r in frect))
# Expected cores/frames from the JSON, not hardcoded: v8 Yemen's band
# tightens past both thresholds (s10 0.983, s90 1.006), so it loses the
# core and frame it had in v7.
_exp_cores = sum(1 for c in CRISES_DISPLAY
                 if (by_name[c]["weighted"]["p10"]
                     / by_name[c]["weighted"]["p50"]) ** 0.5 < 0.98)
_exp_frames = sum(1 for c in CRISES_DISPLAY
                  if (by_name[c]["weighted"]["p90"]
                      / by_name[c]["weighted"]["p50"]) ** 0.5 > 1.02)
check(f"tile geometry counts: 14 tiles, {_exp_cores} cores, {_exp_frames} frames",
      len(trect) == 14 and len(crect) == _exp_cores
      and len(frect) == _exp_frames,
      f"tiles={len(trect)} cores={len(crect)} frames={len(frect)}")
NUMBERS += geo_n  # 14 areas + cores + frames geometry numbers

section("PAGE legend — intro, formula, ramp, table")


def rng(d, unit=""):
    return (f'{d["p50"]:.1f}{unit} <span class="rg">'
            f'({d["p10"]:.1f}\u2013{d["p90"]:.1f})</span>')


def rng_int(d):
    return (f'{fmt_int(d["p50"])} <span class="rg">'
            f'({fmt_int(d["p10"])}\u2013{fmt_int(d["p90"])})</span>')


check("legend scale 0–10, September 2026",
      "(ACAPS, September 2026), 0&ndash;10" in legend
      and {r["year"] for r in csv_rows
           if r["figure"] == "INFORM Severity Index"} == {"2026"}, n=3)
check("legend formula denominator 78,350 (both occurrences)",
      legend.count("78,350") == 2
      and spec["max_deaths"] == 78350
      and "Ukraine&rsquo;s 2025 toll" in legend, n=3)
check("legend v1 scale 1.00–2.00 (historical, hand-carried literal)",
      "no longer a 1.00&ndash;2.00 scale" in legend
      and "1.00&ndash;2.00" in _b9_src,
      "v1 scale bounds; no data file states them",
      n=2, unanchored=2)
check("legend Ukraine multiplier 2.19",
      "Ukraine&rsquo;s median multiplier is 2.19" in legend
      and by_name["Ukraine"]["multiplier"]["p50"] == 2.19, n=1)
check("legend v9 intro: ACLED deaths column is a single published figure, "
      "ACLED-weighted a median only",
      "except the ACLED deaths column, which is a single published figure "
      "per crisis with its coverage class as a superscript" in legendf
      and "the ACLED-weighted column, which is a median only: a point has "
      "no P10/P90, so none is shown" in legendf, n=1)
check("legend v9 formula: ACLED-weighted uses the same denominator and "
      "formula, rescales need without changing its shape",
      "The ACLED-weighted column uses the same denominator and the same "
      "formula, with the ACLED point in place of the UCDP distribution"
      in legendf
      and "so it rescales the need figure without changing its shape"
      in legendf)
check("legend ramp 8.0 / 10.0 (scale bounds)",
      "<span>8.0</span>" in legend and "<span>10.0</span>" in legend, n=2)
sev_vals = [META[c][0] for c in CRISES_DISPLAY]
check("legend ramp claim 8.4–9.5 = min/max of META severities",
      "all fourteen crises score 8.4&ndash;9.5" in legend
      and min(sev_vals) == 8.4 and max(sev_vals) == 9.5,
      "min/max of the hand-carried META literal",
      n=3, unanchored=2)
csv_sev = {r["crisis"]: float(r["value"]) for r in csv_rows
           if r["figure"] == "INFORM Severity Index"}
for c in csv_sev:
    check(f"severity {c} {csv_sev[c]:.1f} in data-v5.csv == META",
          META[c][0] == csv_sev[c])
# legend table rows, in display order, exact strings.
# v9: two added columns — "ACLED deaths 2025" (value + class superscript;
# 1 number where a figure is shown) and "ACLED-weighted" (median only;
# 1 number where shown). The "(H1)"/"(Q2)" label digits are not counted
# (inventory §11 item 10).
def _acled_cell(name):
    a = ACLED[name]
    if a["value"] is None:
        if a["table_only"] is not None:
            return f'{a["table_only"]}<sup>F</sup> (Q2)'
        return "—"
    disp = _html.escape(a["display"])
    if name in ("Afghanistan", "Venezuela", "Yemen"):
        disp += " (H1)"
    return f'{disp}<sup>{a["class"]}</sup>'


def _acled_wtd_cell(name):
    a = ACLED[name]
    if a["weighted_median"] is None:
        return "—"
    return f'{a["qualifier"]}{a["weighted_median"]:.2f}M'


check("legend table headers: Deaths 2025 (UCDP), UCDP ×, UCDP-weighted, "
      "ACLED deaths 2025, ACLED-weighted",
      '<th class="num">Deaths 2025 (UCDP)</th>' in legend
      and '<th class="num">UCDP &times;</th>' in legend
      and '<th class="num">UCDP-weighted</th>' in legend
      and '<th class="num">ACLED deaths 2025</th>' in legend
      and '<th class="num">ACLED-weighted</th>' in legend)
positions = []
for name in order:
    sev, drv = META[name]
    c = by_name[name]
    a = ACLED[name]
    n_acled = (1 if a["value"] is not None or a["table_only"] is not None
               else 0) + (1 if a["weighted_median"] is not None else 0)
    row = (
        f'<tr><td><span class="sw" style="background:{sev_color(sev)}"></span>'
        f'{_html.escape(name)}</td>'
        f'<td class="num">{rng(c["need"], "M")}</td>'
        f'<td class="num">{rng_int(c["deaths"])}</td>'
        f'<td class="num">{rng(c["multiplier"], "")}</td>'
        f'<td class="num">{rng(c["weighted"], "M")}</td>'
        f'<td class="num">{_acled_cell(name)}</td>'
        f'<td class="num">{_acled_wtd_cell(name)}</td>'
        f'<td class="num">{sev:.1f}</td></tr>')
    un = 1 if name not in csv_sev else 0
    check(f"legend table row {name}",
          row in legend, "13 numbers (need 3, deaths 3, × 3, weighted 3, "
          f"sev 1{'; sev unanchored' if un else ''}) + {n_acled} ACLED "
          f"(deaths + weighted)",
          n=13 + n_acled, unanchored=un)
    positions.append(legend.index(row) if row in legend else -1)
    drow = (f'<tr class="driver"><td colspan="8">'
            f'{_html.escape(drv)}</td></tr>')
    check(f"legend driver {name} (hand-carried literal)",
          drow in legend,
          "driver strings exist nowhere else in the repo",
          unanchored=0)
    if drow in legend:
        UNANCHORED.append((f"driver {name}",
                           "page matches the META literal; no upstream"))
check("legend table rows in weighted-P50 descending order",
      positions == sorted(positions) and all(p >= 0 for p in positions))

section("PAGE coupling — intro, panels, Spearman, conditional")
per = coupling["per_crisis"]
coupled = coupling["coupled_crises"]
degen = coupling["degenerate"]
need_point = [c for c in ("Syria", "Ukraine", "Haiti", "Gaza & OPT",
                          "Afghanistan")
              if degen[c]["kind"] == "need-point"]
both_points = [c for c in ("Venezuela",)
               if degen[c]["kind"] == "both-points"]
deaths_point = [c for c in ("Venezuela",)
                if degen[c]["kind"] == "deaths-point"]
check("coupling intro rho 0.5 (mc-spec)",
      "Gaussian copula at rho&nbsp;=&nbsp;0.5" in cpl
      and spec["rho"] == 0.5, n=1)
check("coupling intro v2 Spearman 0.34 (methodology-v3.md)",
      "sampled Spearman 0.34" in flat
      and "mean 0.341" in _m3,
      "v2 mean 0.3410 lives only in methodology-v3.md; the v2.2 SLURP "
      "already carries the constrained refit (mean 0.4792), so no repo "
      "data file can recompute 0.34",
      n=1, unanchored=1)
check("coupling intro v8: Spearman identical to v7 (monotone refits "
      "preserve rank order)",
      "the eight coupled crises&rsquo; Spearman values are identical to v7"
      in flat
      and len(coupled) == 8
      and all(abs(coupling["per_crisis"][c]["spearman"]
                 - coupling_v5["per_crisis"][c]["spearman"]) < 1e-12
              for c in coupled), n=1)
check("coupling intro 10,000 stored trials (SLURP)",
      "10,000 stored trials" in flat and slurp["PM_Trials"] == 10000
      and "humanitarian-needs-v2.5.slurp.json" in cpl, n=1)
check("coupling intro v8: three corrected need fits",
      "v8 corrects three need fits" in flat
      and "Sudan&rsquo;s low anchor 30.0M&nbsp;&rarr;&nbsp;30.4M" in flat
      and "Yemen&rsquo;s low point 18.6M replaced by the 2026 HNRP revision "
      "22.3M" in flat
      and "Myanmar&rsquo;s tail 20.0M&nbsp;&rarr;&nbsp;21.9M" in flat
      and spec_by_name["Sudan"]["need_quantiles"]
      == [[0.1, 30.4], [0.5, 33.7], [0.9, 33.7]]
      and spec_by_name["Yemen"]["need_quantiles"]
      == [[0.1, 22.3], [0.5, 23.1], [0.9, 23.1]]
      and spec_by_name["Myanmar"]["need_quantiles"]
      == [[0.1, 16.2], [0.5, 16.2], [0.9, 21.9]], n=8)
check("coupling intro no crisis is a point in both dimensions",
      "No crisis is a point in both dimensions any more" in flat
      and both_points == [] and len(deaths_point) == 1, n=1)
check("scatter intro every 20th trial, 500 of 10,000",
      "Each panel shows every 20th trial" in flat
      and "500 of the 10,000 per crisis, as stored" in flat
      and coupling["scatter_stride"] == 20
      and all(len(coupling["scatter"][c]["deaths"]) == 500
              for c in CRISES_COUPLING), n=3)
check("scatter intro five horizontal lines (need-point crises)",
      "The five horizontal lines are the crises whose need is a point" in flat
      and len(need_point) == 5, n=1)
check("scatter intro Venezuela a vertical line at 2 deaths",
      "Venezuela plots as a vertical line" in flat
      and "its deaths are the point 2 while its need runs "
      "7.9&ndash;18.2M" in flat, n=2)


def panel_geometry(name):
    """The builder's X/Y pixel mapping for one scatter panel."""
    sc = coupling["scatter"][name]
    deaths, needv = sc["deaths"], sc["need"]
    PW, PH, ML, MR, MT, MB = 440, 235, 46, 10, 10, 34
    plot_w, plot_h = PW - ML - MR, PH - MT - MB
    lx = [math.log10(v) for v in deaths]
    lx0, lx1 = min(lx), max(lx)
    if lx1 - lx0 < 1e-9:
        mid = (lx1 + lx0) / 2
        lx0, lx1 = mid - 0.3, mid + 0.3
    else:
        lx0 -= 0.02 * (lx1 - lx0)
        lx1 += 0.02 * (lx1 - lx0)
    n0, n1 = min(needv), max(needv)
    flat_need = n1 - n0 < 1e-9
    if flat_need:
        pad = max(0.5, 0.05 * n0)
        n0, n1 = n0 - pad, n1 + pad
    else:
        n0 -= 0.04 * (n1 - n0)
        n1 += 0.04 * (n1 - n0)

    def X(v):
        return ML + (math.log10(v) - lx0) / (lx1 - lx0) * plot_w

    def Y(v):
        return MT + (1 - (v - n0) / (n1 - n0)) * plot_h

    xticks = [10 ** k for k in range(math.ceil(lx0), math.floor(lx1) + 1)]
    if len(xticks) < 2:
        xticks = [10 ** lx0, 10 ** lx1]
    dec = 1 if (n1 - n0) >= 1.0 else 2
    dmin, dmax = min(needv), max(needv)
    yticks = (n0, (n0 + n1) / 2, n1) if flat_need \
        else (dmin, (dmin + dmax) / 2, dmax)
    return X, Y, [fmt_int(t) for t in xticks], \
        [f"{t:.{dec}f}" for t in yticks]


panels = cpl.split('<div class="panel">')[1:]
check("14 scatter panels, all 14 crises",
      len(panels) == 14
      and {re.search(r"<h4>([^<]+)", p).group(1).strip()
           for p in panels} == {_html.escape(c) for c in CRISES_COUPLING},
      f"found {len(panels)}")
panel_order = [re.search(r"<h4>([^<]+)", p).group(1).strip() for p in panels]
check("panel order: 8 coupled, 5 need-point, Venezuela (deaths-point)",
      panel_order == [_html.escape(c) for c in
                      coupled + need_point + deaths_point])
circles_total = 0
for name in coupled + need_point + deaths_point:
    idx = (coupled + need_point + deaths_point).index(name)
    p = panels[idx]
    row = per[name]
    if kinds[name] == "coupled":
        hdr = (f"<h4>{_html.escape(name)} <span>&mdash; Spearman "
               f"{row['spearman']:.3f} &middot; 500 plotted trials</span></h4>")
        check(f"panel header {name} Spearman {row['spearman']:.3f}",
              hdr in p, n=2)  # Spearman value + "500 plotted trials"
    elif kinds[name] == "need-point":
        hdr = (f"<h4>{_html.escape(name)} <span>&mdash; Spearman n/a "
               f"&mdash; need is a point &middot; 500 plotted trials</span></h4>")
        check(f"panel header {name} n/a, need is a point, 500 plotted",
              hdr in p, n=1)
    else:
        hdr = (f"<h4>{_html.escape(name)} <span>&mdash; Spearman n/a "
               f"&mdash; deaths are a point &middot; 500 plotted trials</span></h4>")
        check(f"panel header {name} n/a, deaths are a point, 500 plotted",
              hdr in p, n=1)
    X, Y, xt, yt = panel_geometry(name)
    got_xt = re.findall(r'<text x="[\d.]+" y="215\.0"[^>]*>([^<]+)</text>', p)
    got_yt = re.findall(r'<text x="41\.0" y="[\d.]+"[^>]*>([^<]+)</text>', p)
    check(f"panel {name} x-tick labels {xt}",
          got_xt == xt, f"got {got_xt}", n=len(xt))
    check(f"panel {name} y-tick labels {yt}",
          got_yt == yt, f"got {got_yt}", n=len(yt))
    cond = row["need_given_deaths_quartile"]
    qpts = [(cond[q]["deaths_p50"], cond[q]["p50"])
            for q in ("Q1", "Q2", "Q3", "Q4")]
    if kinds[name] in ("both-points", "deaths-point"):
        x, y = X(qpts[0][0]), Y(qpts[0][1])
        m = re.search(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="5"', p)
        check(f"panel {name} single dot at ({qpts[0][0]:,.0f}, "
              f"{qpts[0][1]:.1f}M)",
              m is not None and abs(float(m.group(1)) - x) <= 0.051
              and abs(float(m.group(2)) - y) <= 0.051,
              f"expected {x:.1f},{y:.1f}", n=2)
    else:
        exp_line = " ".join(f"{X(dd):.1f},{Y(nn):.1f}" for dd, nn in qpts)
        m = re.search(r'<polyline points="([^"]+)"', p)
        check(f"panel {name} quartile-marker polyline",
              m is not None and m.group(1) == exp_line,
              f"expected {exp_line}", n=8)  # 4 markers x 2 coords
    dots = re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="1\.8"/>', p)
    sc = coupling["scatter"][name]
    circles_total += len(dots)
    ok = len(dots) == len(sc["deaths"])
    maxdev = 0.0
    if ok:
        for (cx, cy), dd, nn in zip(dots, sc["deaths"], sc["need"]):
            maxdev = max(maxdev, abs(float(cx) - X(dd)),
                         abs(float(cy) - Y(nn)))
        ok = maxdev <= 0.051
    check(f"panel {name} scatter dots ({len(dots)} plotted)",
          ok, f"max pixel deviation {maxdev:.3f}")
print(f"  scatter dots checked: {circles_total} (class, not counted in the "
      f"1150 — inventory §10)")
_ven_cond = per["Venezuela"]["need_given_deaths_quartile"]["Q1"]
_ven_dq = per["Venezuela"]["deaths_quartiles"]
check("Venezuela conditional row: Q1 < 2, Q4 ≥ 2 (deaths a point)",
      f"Q1 &lt; {fmt_int(_ven_dq['q1'])}</span><br>"
      f"<span class=\"rg\" style=\"white-space:nowrap\">Q4 &ge; "
      f"{fmt_int(_ven_dq['q3'])}" in cpl
      and all(per["Venezuela"]["need_given_deaths_quartile"][q] == _ven_cond
              for q in ("Q1", "Q2", "Q3", "Q4")), n=2)

lo = min(coupled, key=lambda c: per[c]["spearman"])
hi = max(coupled, key=lambda c: per[c]["spearman"])
check("Spearman prose: Gaussian expectation 0.4826",
      f"implies {coupling['gaussian_expectation_rho_0.5']:.4f}" in cpl
      and abs(6 / math.pi * math.asin(0.25) - 0.4826) < 0.00005, n=2)
check("Spearman prose: sampling noise ±0.01 (judgement)",
      "sampling noise is about &plusmn;0.01" in flat,
      "a judgement, computed nowhere in the repo",
      n=1, judgement=1)
check("Spearman prose: lowest / highest",
      f"{_html.escape(lo)} is the lowest at {per[lo]['spearman']:.3f}" in flat
      and f"{_html.escape(hi)} the highest at {per[hi]['spearman']:.3f}"
      in flat, n=2)
check("Spearman prose: six degenerate crises",
      "Six crises are shown in degenerate form" in cpl
      and len(degen) == 6, n=1)
# Spearman table rows, in order
spos = []
for name in coupled:
    r = (f'<tr><td><span class="sw" style="background:'
         f'{sev_color(META[name][0])}"></span>{_html.escape(name)}</td>'
         f'<td class="num">{per[name]["spearman"]:.3f}</td></tr>')
    check(f"Spearman table {name} {per[name]['spearman']:.3f}",
          r in cpl, n=1)
    spos.append(cpl.index(r) if r in cpl else -1)
for name in need_point + deaths_point:
    reason = ("need is a point" if degen[name]["kind"] == "need-point"
              else "deaths are a point")
    r = (f'<tr><td><span class="sw" style="background:'
         f'{sev_color(META[name][0])}"></span>{_html.escape(name)} '
         f'<span class="rg">({reason})</span></td>'
         f'<td class="num">n/a</td></tr>')
    check(f"Spearman table {name} n/a ({reason})", r in cpl)
    spos.append(cpl.index(r) if r in cpl else -1)
check("Spearman table mean 0.4792",
      f"<b>{coupling['spearman_mean']:.4f}</b>" in cpl, n=1)
check("Spearman table Gaussian expectation 0.4826",
      f">{coupling['gaussian_expectation_rho_0.5']:.4f}</td>" in cpl, n=1)
check("Spearman table rows in order",
      spos == sorted(spos) and all(p >= 0 for p in spos))


def cond_cell(q):
    return (f'{q["p50"]:.2f} <span class="rg">'
            f'({q["p10"]:.2f}\u2013{q["p90"]:.2f})</span>')


cpos = []
for name in coupled + need_point + deaths_point:
    row = per[name]
    cond = row["need_given_deaths_quartile"]
    shift = cond["Q4"]["p50"] - cond["Q1"]["p50"]
    # every row gets the same Q1/Q4 sub, including the deaths-point one
    # (Venezuela's cut-offs coincide at 2); the flatness is in the cells.
    dq = row["deaths_quartiles"]
    sub = (f'Q1 &lt; {fmt_int(dq["q1"])}</span><br>'
           f'<span class="rg" style="white-space:nowrap">Q4 &ge; '
           f'{fmt_int(dq["q3"])}')
    r = (f'<tr><td>{_html.escape(name)}<br>'
         f'<span class="rg" style="white-space:nowrap">{sub}</span></td>'
         + "".join(f'<td class="num">{cond_cell(cond[q])}</td>'
                   for q in ("Q1", "Q2", "Q3", "Q4"))
         + f'<td class="num">+{shift:.2f}M</td></tr>')
    check(f"conditional row {name}",
          r in cpl, "4 cells x 3 + cut-offs 2 + shift 1 = 15 numbers",
          n=15)
    cpos.append(cpl.index(r) if r in cpl else -1)
check("conditional table rows in order",
      cpos == sorted(cpos) and all(p >= 0 for p in cpos))
check("conditional intro: 10,000 trials, 2,500 per quartile",
      "Quartiles are quarters of the 10,000 deaths trials, ranked" in flat
      and "each holds exactly 2,500 trials" in flat, n=2)
lift = {c: per[c]["need_given_deaths_quartile"]["Q4"]["p90"]
        - per[c]["need_given_deaths_quartile"]["Q1"]["p90"] for c in coupled}
lift_names = sorted(coupled, key=lambda c: -lift[c])[:2]
for c in lift_names:
    q1p = per[c]["need_given_deaths_quartile"]["Q1"]["p90"]
    q4p = per[c]["need_given_deaths_quartile"]["Q4"]["p90"]
    check(f"conditional intro lift: {c} P90 {q1p:.2f} → {q4p:.2f}M",
          f"{_html.escape(c)}&rsquo;s need P90 goes from {q1p:.2f}M in the "
          f"bottom deaths quartile to {q4p:.2f}M in the top" in flat, n=2)
check("coupling method note: 6/pi arcsin(0.25) = 0.4826, rho 0.5, 10,000",
      "6/&pi;&nbsp;&middot;&nbsp;arcsin(0.25)&nbsp;=&nbsp;0.4826" in cpl
      and "rho&nbsp;=&nbsp;0.5" in cpl
      and "computed from all 10,000 trials" in flat
      and "coupling-v6.json" in cpl, n=5)
check("coupling v9 end paragraph: no ACLED coupling panel (a point has "
      "no quartiles, no correlation)",
      "The ACLED deaths dimension has no coupling panel" in flat
      and "ACLED publishes one fatality figure per crisis, not a "
      "distribution, so there are no deaths quartiles to condition on "
      "and no correlation to compute" in flat
      and "the same reason Venezuela&rsquo;s UCDP panel is a vertical "
      "line with no Spearman" in flat
      and "Both counts are drawn side by side in the one-picture "
      "scatter above (diamonds and triangles) and tabulated in the "
      "comparison below, not coupled; they measure different things, "
      "so there is nothing to couple" in flat, n=2)

section("PAGE comparison — 'A second count of deaths' (v9)")
check("comparison section sits between the coupling and IPC sections",
      html.index("</section>", cpl_start) < comp_start < ipc_start
      and comp_sec.startswith('<section class="coupling acled-comp">')
      and "<h2>A second count of deaths</h2>" in comp_sec)
check("comparison intro: two different quantities, not two estimates; "
      "no ACLED total",
      "Deaths, organised violence (UCDP) against deaths, political "
      "violence (ACLED)" in compf
      and "two different quantities, not two estimates of one thing"
      in compf
      and "each bucket with a 25-death-per-year threshold" in compf
      and "one fatality estimate per event, and publishes no low/high "
      "range" in compf
      and "These figures do not share a window, a scope, or a vintage"
      in compf
      and "They are shown together so the two death counts can be compared "
      "crisis by crisis &mdash; not so they can be summed, averaged, or "
      "ranked as one series" in compf
      and "There is no ACLED total across crises on this page" in compf,
      n=7)
check("comparison chart subhead: grey bar UCDP P10–P90, marker ACLED, "
      "gaps labelled never zero",
      "The grey bar is the UCDP fitted distribution (P10&ndash;P90, median "
      "tick); the marker is the single ACLED published figure, with its "
      "coverage class beside it" in compf
      and "solid diamond, full-year three event types" in compf
      and "triangle, a shifted 12-month window" in compf
      and "Colombia and Haiti have no published ACLED 2025 figure and are "
      "shown as a labelled gap, never as zero" in compf
      and "South Sudan&rsquo;s Q2-only figure is not plotted as a marker"
      in compf, n=4)
# --- comparison chart: log deaths axis 1..100,000, one row per crisis
# sorted by UCDP fitted median deaths descending; grey bar = fitted
# P10–P90 with median tick, marker = ACLED point (same forms as the
# scatter), tag text at the right. Bar = 3 numbers, marker = 1, tag =
# its displayed numbers (n via _n_text on the tag text).
comp_order = sorted(CRISES_DISPLAY, key=lambda c: -by_name[c]["deaths"]["p50"])


def COMP_X(v):
    return 150 + (math.log10(max(v, 1.0)) - 0.0) / (
        math.log10(200000.0)) * 540


_comp_chart = comp_sec[comp_sec.index('<div class="comp-chart">'):
                       comp_sec.index("</svg>") + 6]
_got_xt = re.findall(r'<text x="[\d.]+" y="18\.0" font-size="10\.5" '
                     r'fill="#78716c" text-anchor="middle">([^<]+)</text>',
                     _comp_chart)
check("comparison chart x ticks 1 .. 100,000",
      _got_xt == ["1", "10", "100", "1,000", "10,000", "100,000"],
      f"got {_got_xt}", n=6)
check("comparison chart axis label (both death counts, log scale)",
      "deaths, organised violence (UCDP) and political violence (ACLED) "
      "\u2014 log scale (grey bar: UCDP fitted P10\u2013P90, tick: "
      "median; marker: ACLED figure)" in _comp_chart)
for _i, _name in enumerate(comp_order):
    _c = by_name[_name]
    _a = ACLED[_name]
    _cy = 28 + _i * 34 + 17
    _exp_bar = (f'<rect x="{COMP_X(_c["deaths"]["p10"]):.1f}" '
                f'y="{_cy - 5:.1f}" '
                f'width="{COMP_X(_c["deaths"]["p90"]) - COMP_X(_c["deaths"]["p10"]):.1f}" '
                f'height="10" fill="#a8a29e"/>')
    _exp_tick = (f'<line x1="{COMP_X(_c["deaths"]["p50"]):.1f}" '
                 f'y1="{_cy - 8:.1f}" x2="{COMP_X(_c["deaths"]["p50"]):.1f}" '
                 f'y2="{_cy + 8:.1f}" stroke="#1c1917" stroke-width="2"/>')
    check(f"comparison chart bar {_name} UCDP P10–P90 + median tick",
          _exp_bar in _comp_chart and _exp_tick in _comp_chart, n=3)
    _dx = COMP_X(_a["value"]) if _a["value"] is not None else None
    _col = OP_COLORS[_name]
    if _a["value"] is not None:
        if _ACLED_MARKER[_name] == "solid-diamond":
            _exp_m = (f'<polygon points="{_dx:.1f},{_cy - 7:.1f} '
                      f'{_dx + 7:.1f},{_cy:.1f} {_dx:.1f},{_cy + 7:.1f} '
                      f'{_dx - 7:.1f},{_cy:.1f}" fill="{_col}" '
                      f'stroke="#ffffff" stroke-width="1.2"/>')
        elif _ACLED_MARKER[_name] == "lower-bound":
            _exp_m = (f'<polygon points="{_dx:.1f},{_cy - 7:.1f} '
                      f'{_dx + 7:.1f},{_cy:.1f} {_dx:.1f},{_cy + 7:.1f} '
                      f'{_dx - 7:.1f},{_cy:.1f}" fill="#ffffff" '
                      f'stroke="{_col}" stroke-width="1.8"/>')
            _exp_arr = (f'<text x="{_dx + 9:.1f}" y="{_cy + 4:.1f}" '
                        f'font-size="12" font-weight="bold" '
                        f'fill="{_col}">\u2192</text>')
            check(f"comparison chart lower-bound arrow {_name}",
                  _exp_arr in _comp_chart)
        else:  # triangle
            _exp_m = (f'<polygon points="{_dx:.1f},{_cy - 7:.1f} '
                      f'{_dx + 7:.1f},{_cy + 6:.1f} {_dx - 7:.1f},'
                      f'{_cy + 6:.1f}" fill="{_col}" stroke="#ffffff" '
                      f'stroke-width="1.2"/>')
        _tag = (f'{_html.escape(_a["display"])}{_SUPER[_a["class"]]}'
                + (" (H1)" if _name in ("Afghanistan", "Venezuela",
                                        "Yemen") else ""))
        _exp_tag = (f'<text x="700.0" y="{_cy + 3.5:.1f}" font-size="11.5" '
                    f'fill="#44403c">{_tag}</text>')
        check(f"comparison chart marker + tag {_name} {_tag}",
              _exp_m in _comp_chart and _exp_tag in _comp_chart,
              n=1 + _n_text(_tag))
    elif _a["table_only"] is not None:
        _exp_tag = (f'<text x="700.0" y="{_cy + 3.5:.1f}" font-size="11.5" '
                    f'fill="#44403c">927{_SUPER["F"]} \u2014 Q2 only, see '
                    f'table</text>')
        check("comparison chart South Sudan Q2-only tag, no marker",
              _exp_tag in _comp_chart, n=1)
    else:
        _exp_tag = (f'<text x="700.0" y="{_cy + 3.5:.1f}" font-size="11.5" '
                    f'fill="#78716c">no published ACLED 2025 figure</text>')
        check(f"comparison chart gap row {_name} (labelled, never zero)",
              _exp_tag in _comp_chart, n=1)


def _comp_window_cell(name, a):
    if a["value"] is None and a["table_only"] is None:
        note = ""
        if name == "Haiti":
            note = ("<br><span class=\"rg\">Vintage break: ACLED&rsquo;s "
                    "31 Mar 2026 ORDEDH integration added 4,011 deaths "
                    "(Jan 2024&ndash;Oct 2025); pre- and post-break "
                    "figures are not comparable.</span>")
        return f'No published ACLED 2025 figure{note}'
    short = _SHORT_SOURCE[name]
    win = _html.escape(a["window"])
    return (f'{win}<br><span class="rg">{_html.escape(short)}</span>')


def _comp_secondary_cell(a):
    s = a["secondary"]
    if s is None:
        return "—"
    sup = f"<sup>{s['class']}</sup>" if s["class"] else ""
    return (f'{_html.escape(s["display"])}{sup}<br>'
            f'<span class="rg">{_html.escape(s["window"])}</span>')


# --- comparison table: exact rows, UCDP median-deaths descending ---
check("comparison table headers",
      '<th class="num">Deaths, organised violence (UCDP), fitted P10 / '
      'median / P90</th>' in comp_sec
      and '<th class="num">Deaths, political violence (ACLED)</th>'
      in comp_sec
      and '<th>Coverage class &amp; window / vintage</th>' in comp_sec
      and '<th class="num">Other ACLED figure</th>' in comp_sec
      and '<th class="num">ACLED multiplier</th>' in comp_sec
      and '<th class="num">ACLED-weighted need (median)</th>' in comp_sec)
_cpos = []
for _name in comp_order:
    _c = by_name[_name]
    _a = ACLED[_name]
    if _a["value"] is not None:
        _acled = (f'{_html.escape(_a["display"])}<sup>{_a["class"]}</sup>'
                  + (" (H1)" if _name in ("Afghanistan", "Venezuela",
                                          "Yemen") else ""))
        _mult = f'{_a["qualifier"]}{_a["multiplier"]:.4f}'
        _wtd = f'{_a["qualifier"]}{_a["weighted_median"]:.2f}M'
    elif _a["table_only"] is not None:
        _acled = f'{_a["table_only"]}<sup>F</sup>'
        _mult = "—"
        _wtd = "—"
    else:
        _acled = "—"
        _mult = "—"
        _wtd = "—"
    _row = (
        f'<tr><td><span class="sw" style="background:'
        f'{sev_color(META[_name][0])}"></span>{_html.escape(_name)}</td>'
        f'<td class="num">{rng_int(_c["deaths"])}</td>'
        f'<td class="num">{_acled}</td>'
        f'<td>{_comp_window_cell(_name, _a)}</td>'
        f'<td class="num">{_comp_secondary_cell(_a)}</td>'
        f'<td class="num">{_mult}</td>'
        f'<td class="num">{_wtd}</td></tr>')
    _n_row = _n_text(re.sub(r"<[^>]+>", " ", _row))
    check(f"comparison table row {_name}",
          _row in comp_sec,
          "UCDP 3 + ACLED + window + secondary + multiplier + weighted",
          n=_n_row)
    _cpos.append(comp_sec.index(_row) if _row in comp_sec else -1)
check("comparison table rows in UCDP-median-deaths descending order",
      _cpos == sorted(_cpos) and all(p >= 0 for p in _cpos))
check("comparison method note: multiplier 1 + (ACLED ÷ 78,350), median "
      "only, South Sudan Q2 927 exceeds UCDP P90 825",
      "UCDP columns are the fitted sampled quantiles from "
      "<i>weighted-v6.json</i>" in compf
      and "The ACLED multiplier is 1&nbsp;+&nbsp;(ACLED figure&nbsp;"
      "&divide;&nbsp;78,350)" in compf
      and "a point has no P10/P90 and no core/frame" in compf
      and "South Sudan&rsquo;s Q2-only 927 already exceeds the "
      "model&rsquo;s UCDP P90 (823)" in compf
      and "The full source for every ACLED figure is in "
      "<i>acled-deaths-source.json</i>, verified against "
      "<i>acled-provenance.md</i>" in compf, n=4)
check("comparison class-A paragraph: empty class is itself the finding",
      "Every ACLED figure on this page carries its class. Class A is "
      "empty: no full-year 2025 ACLED figure, covering all event types "
      "and published by ACLED, exists for any of the fourteen crises"
      in compf
      and "the ACCORD quarterly series stopped after Q2 2025 everywhere "
      "it covered" in compf
      and "the 2024 pattern of a February annual was not repeated for "
      "2025" in compf, n=5)
# --- coverage-class key table: exact rows from acled-deaths-source.json ---
for _k in "ABCDEFG":
    _krow = (f'<tr><td><b>{_k}</b></td>'
             f'<td>{_html.escape(acled_src["classes"][_k])}</td></tr>')
    check(f"comparison class key {_k}",
          _krow in comp_sec,
          n=_n_text(re.sub(r"<[^>]+>", " ", _krow)))

section("PAGE IPC gap — table, chart, prose")
check("IPC intro: three crises moved in v8 (Sudan, Yemen, Myanmar); "
      "other four bit-identical to v7",
      "Three crises in this section moved in v8" in flat
      and "Sudan&rsquo;s low anchor is corrected to the exact 2025 figure"
      in flat
      and "Yemen&rsquo;s unsourced low point is replaced by the 2026 HNRP "
      "revision" in flat
      and "Myanmar&rsquo;s tail is the revised post-earthquake figure" in flat
      and "The other four crises&rsquo; trials are bit-identical to v7"
      in flat
      and "see methodology-v8.md" in flat, n=3)
# IPC provenance is vendored in-repo (ipc-provenance.md, transcribed from
# need-sources-dig.md) — the 7 IPC points, midpoint flags and no-gap figures
# must match ipc-gap-v6.json exactly. This retires the VINTAGE warning that
# the provenance lived only in the working directory.
_prov = (HERE / "ipc-provenance.md").read_text()
_prov_rows = {}
for _m in re.finditer(
        r"^\| ([A-Za-z &]+) \| ([\d.]+) \| ([^|]+) \| ([^|]+) \|$",
        _prov, re.MULTILINE):
    _crisis, _val, _src, _mid = (g.strip() for g in _m.groups())
    _prov_rows[_crisis] = (_val, _src, _mid)
check("IPC provenance: all 7 points in ipc-provenance.md",
      set(_prov_rows) == set(ipc["per_crisis"]),
      f"provenance crises: {sorted(_prov_rows)}")
for _c, (_val, _src, _mid) in sorted(_prov_rows.items()):
    _r = ipc["per_crisis"][_c]
    _mid_json = _r["midpoint"]
    _mid_m = re.fullmatch(r"([\d.]+)[\u2013-]([\d.]+)", _mid)
    _mid_ok = (_mid == "\u2014" and _mid_json is None) or (
        _mid_json is not None and _mid_m is not None
        and [float(x) for x in _mid_m.groups()]
        == [float(x) for x in _mid_json])
    check(f"IPC provenance {_c} point {_val}M, midpoint {_mid}",
          float(_val) == _r["ipc_point"] and _mid_ok
          and _src == _r["source"],
          f"JSON: {_r['ipc_point']}M midpoint={_mid_json}")
_no_gap_prov = {}
for _m in re.finditer(r"^\| (Gaza & OPT|Venezuela) \| ([^|]+) \| ([^|]+) \|$",
                      _prov, re.MULTILINE):
    _no_gap_prov[_m.group(1).strip()] = _m.group(2).strip()
check("IPC provenance no-gap: Gaza 1.4M, Venezuela none",
      _no_gap_prov.get("Gaza & OPT")
      == "1.4 \u2014 " + ipc["no_gap"]["Gaza & OPT"]["source"]
      and _no_gap_prov.get("Venezuela")
      == "none \u2014 " + ipc["no_gap"]["Venezuela"]["source"]
      and ipc["no_gap"]["Gaza & OPT"]["ipc_point"] == 1.4
      and ipc["no_gap"]["Venezuela"]["ipc_point"] is None)
# gap table rows, gap-median descending, exact strings
order_ipc = sorted(ipc["per_crisis"],
                   key=lambda c: -ipc["per_crisis"][c]["gap_p50"])
check("IPC table order is gap-median descending (Yemen passes Afghanistan "
      "in v8: 4.92 > 4.60)",
      order_ipc == ["Sudan", "Yemen", "Afghanistan", "Myanmar",
                    "South Sudan", "Haiti", "DR Congo"])
ipos = []


def rng2(p10, p50, p90):
    return (f'{m2(p50)} <span class="rg">({m2(p10)}\u2013{m2(p90)})</span>')


for name in order_ipc:
    r = ipc["per_crisis"][name]
    dagger = " &dagger;" if r["midpoint"] is not None else ""
    row = (
        f'<tr><td><span class="sw" style="background:'
        f'{sev_color(META[name][0])}"></span>{_html.escape(name)}</td>'
        f'<td class="num">{rng2(r["pin_p10"], r["pin_p50"], r["pin_p90"])}M</td>'
        f'<td class="num">{r["ipc_point"]:.2f}M{dagger}</td>'
        f'<td class="num">{rng2(r["gap_p10"], r["gap_p50"], r["gap_p90"])}</td>'
        f'<td class="num">{100 * r["p_ipc_gt_pin"]:.2f}%</td></tr>')
    check(f"IPC table row {name}",
          row in ipc_sec, "PiN 3 + IPC 1 + gap 3 + P% 1 = 8 numbers",
          n=8)
    ipos.append(ipc_sec.index(row) if row in ipc_sec else -1)
    if r["midpoint"] is not None:
        check(f"IPC table {name} midpoint dagger",
              f">{r['ipc_point']:.2f}M &dagger;</td>" in ipc_sec)
check("IPC table rows in order",
      ipos == sorted(ipos) and all(p >= 0 for p in ipos))
# gap-range chart geometry (ML=150, MR=70, PW=880, X -13..+16)
_g0 = ipc_sec.index('<div class="gap-chart">')
chart = ipc_sec[_g0:ipc_sec.index("</svg>", _g0) + 7]
ML, MR, PW, X0, X1 = 150, 70, 880, -13.0, 16.0
plot_w = PW - ML - MR


def GX(v):
    return ML + (v - X0) / (X1 - X0) * plot_w


ticks = re.findall(r'<text x="[\d.]+" y="16\.0"[^>]*>([^<]+)</text>', chart)
check("gap chart axis ticks -10 -5 0 5 10 15 (fixed scale literals)",
      ticks == ["-10", "-5", "0", "5", "10", "15"], f"got {ticks}", n=6)
rects_g = re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" '
                     r'height="10"', chart)
dots_g = re.findall(r'<circle cx="([\d.]+)" cy="[\d.]+" r="3.5"', chart)
check("gap chart has 7 bars and 7 median dots",
      len(rects_g) == 7 and len(dots_g) == 7,
      f"bars={len(rects_g)} dots={len(dots_g)}")
for i, name in enumerate(order_ipc):
    r = ipc["per_crisis"][name]
    x, w = float(rects_g[i][0]), float(rects_g[i][1])
    ok = abs(x - GX(r["gap_p10"])) < 0.15 \
        and abs(x + w - GX(r["gap_p90"])) < 0.15 \
        and abs(float(dots_g[i]) - GX(r["gap_p50"])) < 0.15
    check(f"gap chart {name} bar P10→P90 + median dot",
          ok, f"bar {x:.1f}+{w:.1f} dot {dots_g[i]} vs "
          f"P10 {GX(r['gap_p10']):.1f} P50 {GX(r['gap_p50']):.1f} "
          f"P90 {GX(r['gap_p90']):.1f}", n=3)  # P10, P50, P90
    lab = (f">{'+' if r['gap_p50'] >= 0 else '&minus;'}"
           f"{abs(r['gap_p50']):.2f}M</text>")
    check(f"gap chart {name} median label",
          lab in chart
          and f'x="{GX(r["gap_p90"]) + 8:.1f}"' in chart, n=1)
check("gap chart zero line (dashed)", 'stroke-dasharray="4 3"' in chart)
# summed-gap prose (v8: no negative trial — the list is empty, so there is
# no [0] to index; the builder writes "no trial in 10,000 goes the other way")
sg = ipc["summed_gap"]
check("summed gap range + median",
      f"{sg['p10']:.2f}&ndash;{sg['p90']:.2f}M (P10&ndash;P90), median "
      f"{sg['p50']:.2f}M" in ipc_sec, n=3)
check("summed gap positive in 100.00% of trials",
      f"{100 * (1 - sg['p_total_gap_lt_0']):.2f}% of trials" in ipc_sec, n=1)
check("summed gap has no negative trial (v7's trial 1374 does not recur)",
      sg["negative_trials"] == []
      and "no trial in 10,000 goes the other way" in ipc_sec
      and "a single trial in 10,000" not in flat, n=1)
check("summed gap median vs sum of medians (+0.56M, 18.77M)",
      f"{sg['median_minus_sum_of_medians']:.2f}M above the sum" in ipc_sec
      and f"({sg['sum_of_medians']:.2f}M)" in ipc_sec, n=2)
check("summed gap spans (16.24–25.25 vs 13.63–28.54)",
      f"({sg['p10']:.2f}&ndash;{sg['p90']:.2f}M)" in ipc_sec
      and f"({sg['sum_of_p10s']:.2f}&ndash;{sg['sum_of_p90s']:.2f}M)"
      in ipc_sec, n=4)
corr = ipc["checks"]["cross_crisis_need_corr"]
check("summed gap cross-crisis correlation -0.015 to 0.018",
      f"{corr['min']:.3f} to {corr['max']:.3f}" in ipc_sec, n=2)
# DR Congo finding
drc = ipc["per_crisis"]["DR Congo"]
yem = ipc["per_crisis"]["Yemen"]
sud = ipc["per_crisis"]["Sudan"]
drc_count = round((1 - drc["p_ipc_gt_pin"]) * 10000)
yem_count = round(yem["p_ipc_gt_pin"] * 10000)
sud_count = round(sud["p_ipc_gt_pin"] * 10000)
check("DRC heading 99.68%",
      f"DR Congo: IPC exceeds PiN in {100 * drc['p_ipc_gt_pin']:.2f}% "
      f"of trials" in ipc_sec, n=1)
check("DRC only 32 trials in 10,000 above the 26.5M IPC count",
      f"Only {drc_count} trials in 10,000 have PiN above the "
      f"{drc['ipc_point']:.1f}M IPC count" in flat
      and drc_count == 32, n=4)
check("DRC gap negative throughout: P10 -11.86, median -11.28, P90 -8.00",
      f"P10 {sgn2(drc['gap_p10'])}M" in ipc_sec
      and f"median {sgn2(drc['gap_p50'])}M" in ipc_sec
      and f"P90 {sgn2(drc['gap_p90'])}M" in ipc_sec, n=3)
check("DRC IPC counts 26.5M; PiN about 15M",
      f"IPC counts {drc['ipc_point']:.1f}M food-insecure" in flat
      and f"PiN is about {drc['pin_p50']:.0f}M" in flat, n=2)
check("DRC upper tail 44.72M vs stated P90 18.50M; 32 trials live there",
      f"upper tail runs to {drc['pin_max']:.2f}M" in flat
      and f"stated P90 of {drc['pin_p90']:.2f}M" in flat
      and f"that tail is where the {drc_count} trials live" in flat, n=3)
check("Yemen heading: no longer a crossing (0.00%)",
      "Yemen: no longer a crossing</h3>" in ipc_sec
      and f"P(IPC&nbsp;&gt;&nbsp;PiN) is {100 * yem['p_ipc_gt_pin']:.2f}%"
      in ipcf
      and yem_count == 0, n=2)
check("Yemen gap median +4.92, P10 +4.21, P90 +5.07",
      f"The gap median is {sgn2(yem['gap_p50'])}M" in ipcf
      and f"P10 {sgn2(yem['gap_p10'])}M" in ipcf
      and f"P90 {sgn2(yem['gap_p90'])}M" in ipcf, n=3)
check("Yemen need range 20.06–23.32M entirely above the 18.1M IPC point; "
      "the 9.72M lower tail is gone",
      f"the sampled need range is now {yem['pin_min']:.2f}&ndash;"
      f"{yem['pin_max']:.2f}M, entirely above the IPC point" in ipcf
      and "The lower tail that used to run to 9.72M is gone" in ipcf
      and "The v7 crossing is gone because the need fit changed" in ipcf, n=3)
for nm, key in (("Sudan", "Sudan"), ("Afghanistan", "Afghanistan"),
                ("Myanmar", "Myanmar"), ("South Sudan", "South Sudan"),
                ("Haiti", "Haiti")):
    r = ipc["per_crisis"][key]
    check(f"everywhere-else {nm} {sgn2(r['gap_p50'])}M at the median",
          f"{_html.escape(nm)} {sgn2(r['gap_p50'])}M" in ipcf
          if nm != "Afghanistan" else
          f"Afghanistan {sgn2(r['gap_p50'])}M" in ipcf, n=1)
check("Myanmar gap P90 +8.93M, up from 7.09M in v7 (scope tail)",
      f"Myanmar&rsquo;s gap widens at the top with its scope tail: P90 "
      f"{sgn2(ipc['per_crisis']['Myanmar']['gap_p90'])}M, up from "
      f"{ipc_src['per_crisis']['Myanmar']['gap_p90']:.2f}M in v7" in ipcf,
      "v7 P90 lives only in the vendored v3 experiment results", n=2)
check("Sudan crossing gone, but only just: need minimum 19.54M vs IPC "
      "19.5M, a 0.04M margin",
      "Sudan&rsquo;s crossing is gone too, but only just" in ipcf
      and f"its sampled need minimum is {sud['pin_min']:.2f}M against the "
      f"{sud['ipc_point']:.1f}M IPC point" in ipcf
      and "a 0.04M margin" in ipcf
      and "the single trial that crossed in v7 does not recur" in ipcf
      and sud_count == 0, n=3)
# no-gap paragraph
ng_gaza = ipc["no_gap"]["Gaza & OPT"]
check("no-gap Gaza IPC 1.4M, Jul–Dec 2026, OPT-wide PiN 3.6M",
      f"Gaza&rsquo;s IPC count is {ng_gaza['ipc_point']:.1f}M" in ipc_sec
      and "July&ndash;December 2026" in ipc_sec
      and "model&rsquo;s PiN is OPT-wide at 3.6M" in flat
      and by_name["Gaza & OPT"]["need"]["p50"] == 3.6, n=4)
check("no-gap Gaza arithmetic 3.6 − 1.4 = 2.2M (not a computed gap)",
      "3.6&nbsp;&minus;&nbsp;1.4&nbsp;=&nbsp;2.2M" in ipc_sec
      and abs(3.6 - 1.4 - 2.2) < 1e-9, n=3)
check("no-gap Venezuela 3.0–3.49M is not IPC (dig figure)",
      "3.0&ndash;3.49M figure in the dig is food assistance" in flat
      and "3.0\u20133.49M" in ipc["no_gap"]["Venezuela"]["source"],
      "figure lives only in the dig / the JSON no_gap source string",
      n=2, unanchored=2)
# IPC method note
check("IPC method note rho 0.5",
      "deaths&ndash;need rho&nbsp;0.5 is" in ipc_sec
      and spec["rho"] == 0.5, n=1)
for nm in ("Myanmar", "Haiti"):
    lo_, hi_ = ipc["per_crisis"][nm]["midpoint"]
    check(f"IPC method note {nm} midpoint {lo_}–{hi_}M",
          f"({lo_}&ndash;{hi_}M and 5.7&ndash;5.94M)" in ipc_sec
          if nm == "Myanmar" else
          f"(12.4&ndash;13.3M and {lo_}&ndash;{hi_}M)" in ipc_sec,
          "midpoint ranges live only in ipc-gap-v6.json (from the dig)",
          n=2, unanchored=2)
    half = (hi_ - lo_) / 2
    check(f"IPC method note {nm} half-width ±{half:.2f}M (computed)",
          f"&plusmn;{half:.2f}M on a "
          f"{sgn2(ipc['per_crisis'][nm]['gap_p50'])}M" in ipcf, n=2)
check("IPC method note DRC 28.8M forecast not used",
      "DR Congo&rsquo;s 28.8M forecast through December 2026 was not used"
      in flat
      and "28.8M forecast through Dec 2026 not used"
      in ipc["per_crisis"]["DR Congo"]["source"],
      "28.8M lives only in the JSON source string (from the dig)",
      n=2, unanchored=2)
check("IPC method note vintages Feb–May / Apr–Jul 2026, Yemen ~18.1M",
      "Sudan&rsquo;s IPC is February&ndash;May 2026" in flat
      and "South Sudan&rsquo;s April&ndash;July 2026" in flat
      and "Yemen&rsquo;s &ldquo;~18.1M&rdquo; is approximate" in flat,
      "vintages live only in the JSON source strings (from the dig)",
      n=3, unanchored=2)
check("IPC method note points to ipc-provenance.md + ipc-gap-v6.json + "
      "methodology-v5.md",
      "IPC figures verified against <i>ipc-provenance.md</i>" in ipcf
      and "are in <i>ipc-gap-v6.json</i>" in ipcf
      and "the method is <i>methodology-v5.md</i>" in ipcf)

section("PAGE one picture — axes, clouds, markers, segments, labels, note")
op_order = list(one["per_crisis"])
op_per = one["per_crisis"]
op_sc = one["scatter"]
OP_W, OP_H = 1340, 880
OP_ML, OP_MR, OP_MT, OP_MB = 78, 24, 34, 62
OP_PW, OP_PH = OP_W - OP_ML - OP_MR, OP_H - OP_MT - OP_MB


def OP_X(v):
    return OP_ML + (math.log10(max(v, 1.0)) - 0.0) / 6.0 * OP_PW


def OP_Y(v):
    return OP_MT + OP_PH - (math.log10(max(v, 3.0)) - math.log10(3.0)) / (
        math.log10(45.0) - math.log10(3.0)) * OP_PH


check("one-picture section sits between the legend aside and the coupling",
      html.index("</aside>") < op_start < cpl_start
      and op_sec.startswith('<section class="one-picture">'))
check("one-picture H2 'Fourteen crises, one picture' (word = count)",
      "<h2>Fourteen crises, one picture</h2>" in op_sec
      and len(op_per) == 14, n=1)
check("one-picture intro: deaths against need, coupling follows",
      "Deaths against people in need, with the food-insecurity gap drawn in."
      in opf
      and "The section after this one breaks the same picture down crisis by "
      "crisis." in opf)
check("one-picture axis titles (2025 deaths, OCHA need)",
      "Deaths in 2025, organised violence (UCDP low / best / high as fitted "
      "distributions) — log scale" in op_sec
      and "People in need, millions (OCHA) — log scale" in op_sec, n=1)
got_xt = re.findall(r'<text x="[\d.]+" y="840" font-size="12" '
                    r'text-anchor="(?:middle|end)" fill="#555">([^<]+)</text>', op_sec)
check("one-picture x ticks 1 .. 1,000,000",
      got_xt == ["1", "10", "100", "1,000", "10,000", "100,000", "1,000,000"],
      f"got {got_xt}", n=7)
check("one-picture last x tick right-anchored to its gridline (fits)",
      '<text x="1316.0" y="840" font-size="12" text-anchor="end" '
      'fill="#555">1,000,000</text>' in op_sec)
got_yt = re.findall(r'<text x="70" y="[\d.]+" font-size="12" '
                    r'text-anchor="end" fill="#555">([^<]+)</text>', op_sec)
check("one-picture y ticks 3 5 10 20 40",
      got_yt == ["3", "5", "10", "20", "40"], f"got {got_yt}", n=5)
# --- cloud dots: 7,000, one class (inventory §10) — coordinates exact ---
# The regex allows a negative cy: one Myanmar far-tail trial (56.53M)
# plots above the 45M axis top, outside the viewBox — emitted, invisible.
dots = re.findall(r'<circle cx="(-?[\d.]+)" cy="(-?[\d.]+)" r="2\.1" '
                  r'fill="(#[0-9a-f]+)" fill-opacity="0\.32"/>', op_sec)
check("one-picture cloud dots: 7,000 (14 x 500)",
      len(dots) == 7000
      and sum(len(op_sc[c]["deaths"]) for c in op_order) == 7000,
      f"found {len(dots)}")
_off_viewbox = [(c, dd, nn) for c in op_order
                for dd, nn in zip(op_sc[c]["deaths"], op_sc[c]["need"])
                if OP_Y(nn) < 0]
_above_frame = [(c, dd, nn) for c in op_order
                for dd, nn in zip(op_sc[c]["deaths"], op_sc[c]["need"])
                if OP_Y(nn) < OP_MT]
check("one-picture: exactly one trial outside the viewBox (Myanmar far tail)",
      len(_off_viewbox) == 1 and _off_viewbox[0][0] == "Myanmar"
      and _off_viewbox[0][2] == max(op_sc["Myanmar"]["need"]),
      f"outside viewBox: {_off_viewbox}; above frame: {len(_above_frame)}")
_dot_i = 0
_dots_ok, _dots_maxdev = True, 0.0
for c in op_order:
    col = OP_COLORS[c]
    for dd, nn in zip(op_sc[c]["deaths"], op_sc[c]["need"]):
        cx, cy, fcol = dots[_dot_i]
        _dot_i += 1
        _dots_maxdev = max(_dots_maxdev, abs(float(cx) - OP_X(dd)),
                           abs(float(cy) - OP_Y(nn)))
        if fcol != col:
            _dots_ok = False
    # dots are grouped per crisis in builder order; colour is the grouping key
_dots_ok = _dots_ok and _dots_maxdev <= 0.051
check("one-picture cloud dots at the stored trials' coordinates",
      _dots_ok, f"max pixel deviation {_dots_maxdev:.3f}")
print(f"  one-picture cloud dots checked: {len(dots)} (class, not counted "
      f"in the tally — inventory §10)")
# --- median markers ---
markers = re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)" '
                     r'fill="(#[0-9a-f]+)" stroke="#ffffff" '
                     r'stroke-width="1\.6"/>', op_sec)
check("one-picture has 14 median markers",
      len(markers) == 14, f"found {len(markers)}")
for _i, c in enumerate(op_order):
    row = op_per[c]
    cx, cy, r, fcol = markers[_i]
    check(f"one-picture marker {c} at subsample medians, r={row['radius']:.1f}",
          abs(float(cx) - OP_X(row["deaths_median"])) <= 0.051
          and abs(float(cy) - OP_Y(row["need_median"])) <= 0.051
          and abs(float(r) - row["radius"]) <= 0.051
          and fcol == OP_COLORS[c],
          f"got {cx},{cy} r={r} {fcol}", n=3)
# --- IPC segments, caps, endpoint dots ---
seg_lines = re.findall(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" '
                       r'y2="([\d.]+)" stroke="(#[0-9a-f]+)" '
                       r'stroke-width="3"/>', op_sec)
segs = [s for s in seg_lines if s[0] == s[2]]
caps = [s for s in seg_lines if s[1] == s[3]]
end_dots = re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="4\.5" '
                      r'fill="(#[0-9a-f]+)"/>', op_sec)
ipc_crises = [c for c in op_order if op_per[c]["ipc_point"] is not None]
check("one-picture IPC: 7 segments, 14 end caps, 7 endpoint dots",
      len(segs) == 7 and len(caps) == 14 and len(end_dots) == 7,
      f"segments={len(segs)} caps={len(caps)} dots={len(end_dots)}")
for _i, c in enumerate(ipc_crises):
    row = op_per[c]
    x, y_pin, y_ipc = OP_X(row["deaths_median"]), OP_Y(row["need_median"]), \
        OP_Y(row["ipc_point"])
    up = row["ipc_point"] > row["need_median"]
    stroke = "#b30000" if up else "#333333"
    sx1, sy1, sx2, sy2, scol = segs[_i]
    check(f"one-picture segment {c} PiN median -> IPC point",
          abs(float(sx1) - x) <= 0.051 and abs(float(sx2) - x) <= 0.051
          and abs(float(sy1) - y_pin) <= 0.051
          and abs(float(sy2) - y_ipc) <= 0.051 and scol == stroke,
          f"got {sx1},{sy1} -> {sx2},{sy2} {scol}", n=3)
    cap_ys = sorted(float(s[1]) for s in caps if abs(float(s[0]) - (x - 5)) <= 0.051)
    check(f"one-picture end caps {c} at both segment ends",
          len(cap_ys) == 2 and abs(cap_ys[0] - min(y_pin, y_ipc)) <= 0.051
          and abs(cap_ys[1] - max(y_pin, y_ipc)) <= 0.051,
          f"got {cap_ys}")
    dcx, dcy, dcol = end_dots[_i]
    check(f"one-picture IPC endpoint dot {c}",
          abs(float(dcx) - x) <= 0.051 and abs(float(dcy) - y_ipc) <= 0.051
          and dcol == stroke)
check("one-picture DR Congo the only red segment (IPC above PiN)",
      [s[4] for s in segs].count("#b30000") == 1
      and segs[ipc_crises.index("DR Congo")][4] == "#b30000")
drc = ipc["per_crisis"]["DR Congo"]
check("one-picture DR Congo IPC-end label 26.5M",
      f"IPC {drc['ipc_point']:.1f}M — food-insecure exceeds people in need"
      in op_sec, n=1)
# --- label placement: mirror the builder's greedy algorithm exactly ---
_placed = []


def _op_overlaps(b):
    return any(not (b[2] < p[0] or b[0] > p[2] or b[3] < p[1] or b[1] > p[3])
               for p in _placed)


_cands = [(14, -5, "start"), (-14, -5, "end"), (14, 12, "start"),
          (-14, 12, "end"), (0, -20, "middle"), (0, 24, "middle"),
          (16, -18, "start"), (-16, -18, "end")]
_op_labels = {}
for c in sorted(op_order, key=lambda c: -op_per[c]["radius"]):
    _mx, _my = OP_X(op_per[c]["deaths_median"]), OP_Y(op_per[c]["need_median"])
    _r = op_per[c]["radius"]
    _lw = 7.2 * len(c) + 4
    _lh = 15
    _chosen = None
    for _dx, _dy, _anchor in _cands:
        if _anchor == "start":
            _bx0, _bx1 = _mx + _dx, _mx + _dx + _lw
        elif _anchor == "end":
            _bx0, _bx1 = _mx + _dx - _lw, _mx + _dx
        else:
            _bx0, _bx1 = _mx - _lw / 2, _mx + _lw / 2
        _by0, _by1 = _my + _dy - _lh / 2, _my + _dy + _lh / 2
        if _bx0 < OP_ML + 2 or _bx1 > OP_W - OP_MR - 2 \
                or _by0 < OP_MT + 2 or _by1 > OP_H - OP_MB - 2:
            continue
        if not (_bx1 < _mx - _r - 2 or _bx0 > _mx + _r + 2 or
                _by1 < _my - _r - 2 or _by0 > _my + _r + 2):
            continue
        if not _op_overlaps((_bx0, _by0, _bx1, _by1)):
            _chosen = (_bx0, _by0, _bx1, _by1, _anchor, _dx, _dy)
            break
    check(f"one-picture label {c} placed without fallback",
          _chosen is not None)
    if _chosen is None:
        continue
    _placed.append(_chosen[:4])
    _op_labels[c] = _chosen
for c in op_order:
    if c not in _op_labels:
        continue
    bx0, by0, bx1, by1, anchor, dx, dy = _op_labels[c]
    mx, my = OP_X(op_per[c]["deaths_median"]), OP_Y(op_per[c]["need_median"])
    tx = {"start": bx0, "end": bx1, "middle": (bx0 + bx1) / 2}[anchor]
    exp = (f'<text x="{tx:.1f}" y="{(by0 + by1) / 2 + 4.5:.1f}" '
           f'font-size="13.5" font-weight="bold" text-anchor="{anchor}" '
           f'fill="#1a1a1a">{c}</text>')
    check(f"one-picture label {c} at the recomputed position",
          exp in op_sec, f"expected {exp}", n=2)  # label x + y
    lx = mx + (dx * 0.55 if anchor != "middle" else 0)
    ly = my + dy * 0.55
    exp_line = (f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{lx:.1f}" '
                f'y2="{ly:.1f}" stroke="#888" stroke-width="0.8"/>')
    check(f"one-picture leader line {c}", exp_line in op_sec)
# --- legend + note figures ---
check("one-picture legend: 500 of 10,000, every 20th trial",
      "each cloud is 500 of 10,000 trials, every 20th trial" in opf
      and max(len(op_sc[c]["deaths"]) for c in op_order) == 500
      and slurp["PM_Trials"] == 10000 and one["stride"] == 20, n=3)
check("one-picture legend: median sized by median weighted need; segments",
      "median, sized by median weighted need (a display choice, not a "
      "measurement)" in opf
      and "segment from people in need to the IPC food-insecurity count"
      in opf
      and "IPC above people in need (DR Congo only)" in opf)
ven = by_name["Venezuela"]
check("one-picture note: 500 sampled trials, same 10,000-trial run",
      "500 sampled trials" in opf
      and "the same 10,000-trial run behind the treemap" in opf, n=2)
check("one-picture note: horizontal lines where need is a point, vertical "
      "where deaths are a point",
      "Where need is a single published figure the cloud is a horizontal "
      "line" in opf
      and "where deaths are a point, the cloud is a vertical line" in opf,
      n=1)
check("one-picture note: Venezuela 2 deaths and 7.9–18.2M in need",
      f"Venezuela, {fmt_int(ven['deaths']['p50'])} deaths and "
      f"{ven['need']['p10']:.1f}&ndash;{ven['need']['p90']:.1f} million in need"
      in opf, n=3)
check("one-picture note: seven crises with an IPC count",
      "For the seven crises with an IPC food-insecurity count" in opf
      and len(ipc_crises) == 7, n=1)
check("one-picture note: DR Congo runs up, 26.5M vs about 15M, 99.68%",
      f"In DR Congo it runs up &mdash; {drc['ipc_point']:.1f} million "
      f"food-insecure against about {drc['pin_p50']:.0f} million in need "
      f"— in {100 * drc['p_ipc_gt_pin']:.2f}% of trials" in opf, n=3)
check("one-picture note: the seven without an IPC figure have no segment",
      "The seven crises without an IPC figure have no segment" in opf
      and len(op_order) - len(ipc_crises) == 7, n=1)
check("one-picture sources line: SLURP v5 seed 1956, ipc-gap-v6.json, "
      "one-picture-v8.json",
      "trial clouds and medians from SLURP v5" in opf
      and "humanitarian-needs-v2.5.slurp.json, seed 1956" in opf
      and spec["seed"] == 1956 and "ipc-gap-v6.json" in opf
      and "one-picture-v8.json" in opf, n=1)
# --- ACLED diamonds (v9): one marker per plotted crisis at (ACLED deaths,
# median need), leader line to the median circle. Marker form encodes the
# coverage class (see _ACLED_MARKER in the DATA ACLED section: solid
# diamond = class B, open diamond + arrow = lower bound, triangle =
# class D). No marker = class F/G (South Sudan, Colombia, Haiti). The
# diamond's height duplicates the median-need value already counted at
# the median circle, so each diamond counts 1 (its ACLED deaths
# x-position).
_plotted = [c for c in op_order if ACLED[c]["value"] is not None]
check("one-picture ACLED diamonds: 11 plotted (all but Colombia, Haiti, "
      "South Sudan)",
      len(_plotted) == 11
      and set(_plotted) == set(op_order) - {"Colombia", "Haiti",
                                            "South Sudan"})
for _c in _plotted:
    _a = ACLED[_c]
    _dx, _dy = OP_X(_a["value"]), OP_Y(op_per[_c]["need_median"])
    _mx, _my = OP_X(op_per[_c]["deaths_median"]), OP_Y(op_per[_c]["need_median"])
    _col = OP_COLORS[_c]
    _exp_leader = (f'<line x1="{_dx:.1f}" y1="{_dy:.1f}" x2="{_mx:.1f}" '
                   f'y2="{_my:.1f}" stroke="{_col}" stroke-width="1.2" '
                   f'stroke-dasharray="3 2"/>')
    if _ACLED_MARKER[_c] == "solid-diamond":
        _exp_marker = (f'<polygon points="{_dx:.1f},{_dy - 9:.1f} '
                       f'{_dx + 9:.1f},{_dy:.1f} {_dx:.1f},{_dy + 9:.1f} '
                       f'{_dx - 9:.1f},{_dy:.1f}" fill="{_col}" '
                       f'stroke="#ffffff" stroke-width="1.5"/>')
    elif _ACLED_MARKER[_c] == "lower-bound":
        _exp_marker = (f'<polygon points="{_dx:.1f},{_dy - 9:.1f} '
                       f'{_dx + 9:.1f},{_dy:.1f} {_dx:.1f},{_dy + 9:.1f} '
                       f'{_dx - 9:.1f},{_dy:.1f}" fill="#fdfcf8" '
                       f'stroke="{_col}" stroke-width="2"/>')
    else:
        _exp_marker = (f'<polygon points="{_dx:.1f},{_dy - 9:.1f} '
                       f'{_dx + 9:.1f},{_dy + 8:.1f} {_dx - 9:.1f},'
                       f'{_dy + 8:.1f}" fill="{_col}" stroke="#ffffff" '
                       f'stroke-width="1.5"/>')
    check(f"one-picture diamond {_c} at ACLED {_a['value']} "
          f"({_ACLED_MARKER[_c]}) + leader to median circle",
          _exp_leader in op_sec and _exp_marker in op_sec, n=1)
    if _ACLED_MARKER[_c] == "lower-bound":
        _exp_arrow = (f'<text x="{_dx + 12:.1f}" y="{_dy + 5:.1f}" '
                      f'font-size="15" font-weight="bold" fill="{_col}">'
                      f'\u2192</text>')
        check(f"one-picture lower-bound arrow {_c}",
              _exp_arrow in op_sec)
check("one-picture legend: ACLED diamond key (solid B, open+arrow lower "
      "bound, triangle shifted window, no marker F/G)",
      "ACLED political-violence deaths, single published figure per "
      "crisis" in opf
      and "solid diamond: full-year, three event types (class B)" in opf
      and "open diamond with a rightward arrow: a lower bound on the year "
      "(H1-only, or &ldquo;over&rdquo;/&ldquo;&ge;&rdquo; near-year)" in opf
      and "triangle: shifted 12-month window, 1 Dec 2024&ndash;28 Nov 2025 "
      "(class D)" in opf
      and "no marker: no published ACLED 2025 figure (Colombia, Haiti) or "
      "Q2 only (South Sudan)" in opf, n=8)
check("one-picture diamonds note: height is a plotting position, the "
      "finding is horizontal",
      "Each diamond sits at the crisis&rsquo;s median need from the model; "
      "ACLED publishes deaths, not a joint distribution with need, so the "
      "diamond&rsquo;s height is a plotting position, not a finding" in flat
      and "What the diamond shows is horizontal: where the ACLED "
      "political-violence figure sits against the UCDP organised-violence "
      "cloud on the deaths axis" in flat
      and "A dashed leader joins each diamond to its crisis&rsquo;s median "
      "circle, so the gap between the two death counts is drawn directly"
      in flat
      and "The two counts measure different things and must never be "
      "averaged or merged" in flat, n=2)

section("PAGE footnotes 1–16")
f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15, f16 = lis
# whitespace-flattened copies: the builder wraps prose across lines, so a
# prose fragment can span a newline in the raw HTML. Exact-format checks
# (table rows, cells) stay on the raw slices.
ff1, ff2, ff3, ff4, ff5, ff6, ff7, ff8, ff9, ff10, ff11, ff12, ff13, ff14, \
    ff15, ff16 = (
    re.sub(r"\s+", " ", x) for x in lis)
# --- footnote 1: distributions, v3 refit, v4 ---
check("F1 sampled 10,000 times", "sampled 10,000 times" in ff1
      and slurp["PM_Trials"] == 10000, n=1)
check("F1 three-term metalogs (mc-spec)",
      "smoothed three-term metalogs" in ff1
      and "3-term" in spec["fits"]["method"], n=1)
check("F1 Myanmar fitted P90 deaths 6,475",
      "fitted P90 deaths (6,475)" in ff1
      and by_name["Myanmar"]["deaths"]["p90"] == 6475, n=1)
check("F1 UCDP high 3,322 / IISS 16,927",
      "UCDP&rsquo;s high (3,322)" in ff1
      and "the IISS figure (16,927)" in ff1
      and spec_by_name["Myanmar"]["deaths_quantiles"][2][1] == 3322
      and spec_by_name["Myanmar"]["deaths_quantiles"][3][1] == 16927, n=2)
check("F1 13 of the 20 fitted distributions dipped (methodology-v3.md)",
      "13 of the 20 fitted" in ff1 and "13 of the 20 fitted" in _m3,
      "lives only in methodology-v3.md (hand-carried analysis note)",
      n=2, unanchored=2)
check("F1 worst dip Myanmar deaths 9,620 (methodology-v3.md)",
      "a drop of 9,620" in ff1 and "worst drop 9,620" in _m3,
      "lives only in methodology-v3.md", n=1, unanchored=1)
check("F1 v2 sampled Spearman 0.34 (methodology-v3.md)",
      "the sampled Spearman correlation was 0.34" in ff1
      and "mean 0.341" in _m3,
      "v2 mean 0.3410 lives only in methodology-v3.md; the v2.2 SLURP "
      "already carries the constrained refit",
      n=1, unanchored=1)
check("F1 0.48 the copula at rho 0.5 implies (formula)",
      "against the 0.48 the Gaussian copula" in ff1
      and f"{6 / math.pi * math.asin(0.25):.2f}" == "0.48"
      and spec["rho"] == 0.5, n=2)
check("F1 monotone constraint M′(y) ≥ 0 (mc-spec)",
      "M&prime;(y)&nbsp;&ge;&nbsp;0" in ff1
      and "M'(y) >= 0" in spec["fits"]["method"], n=1)
check("F1 sampled Spearman recovers to 0.48 (v3 mean 0.4792)",
      "the sampled Spearman recovers to 0.48" in ff1
      and f"{coupling['spearman_mean']:.2f}" == "0.48", n=1)
_pub = _m3[_m3.index("### Published percentiles"):_m3.index("### Totals")]
_pub_pcts = []
for _line in _pub.splitlines():
    if _line.startswith("|") and "%" in _line and "→" in _line:
        _pub_pcts.extend(float(p.replace("−", "-")) for p in
                         re.findall(r"([+\-−][\d.]+)%", _line))
_pub_ok = len(_pub_pcts) == 15 and all(
    abs(p) < 2 or round(p, 1) in (8.5, 7.2, 4.3, 4.9, 2.8, 2.4, 1.8)
    for p in _pub_pcts)
check("F1 refit moves percentiles under 2% except named (methodology-v3.md)",
      "moves the published percentiles by under 2%" in ff1
      and _pub_ok,
      "the doc's own movers table: every non-exception move is under 2%; "
      "the percentages themselves live only in the doc",
      n=1, unanchored=1)
for pct in ("+8.5%", "+7.2%", "+4.3%", "+4.9%", "+2.8%", "+2.4%", "+1.8%"):
    check(f"F1 refit {pct} (methodology-v3.md movers table)",
          pct in ff1 and pct in _m3,
          "old endpoints live only in methodology-v3.md; new endpoints "
          "are weighted-v6.json (Myanmar 1900/2327/6475, DR Congo 9819, "
          "Haiti 2164/2368/3761)",
          n=1, unanchored=1)
check("F1 refit new endpoints are weighted-v6.json",
      by_name["Myanmar"]["deaths"] == {"p10": 1900.0, "p50": 2327.0,
                                       "p90": 6475.0}
      and by_name["DR Congo"]["deaths"]["p50"] == 9819.0
      and by_name["Haiti"]["deaths"] == {"p10": 2164.0, "p50": 2368.0,
                                         "p90": 3761.0})
_m3_tot = re.findall(r"\| (Need|Weighted), v([23]) \| ([\d.]+) \| ([\d.]+) "
                     r"\| ([\d.]+) \|", _m3)
_tot = {(k, v): [float(a), float(b), float(c)]
        for k, v, a, b, c in _m3_tot}
_tot_move = max(abs((n - o) / o) * 100
                for k in ("Need", "Weighted")
                for o, n in zip(_tot[(k, "2")], _tot[(k, "3")])) \
    if len(_tot) == 4 else None
check("F1 totals move under 0.2% (methodology-v3.md totals table)",
      "the totals move under 0.2% in every cell" in ff1
      and _tot_move is not None and _tot_move < 0.2,
      f"doc's own v2→v3 totals move max {_tot_move:.3f}% "
      "(v2 totals live only in the doc)",
      n=1, unanchored=1)
check("F1 3-term fit needed no compromise (mc-spec)",
      "The 3-term fit needed no compromise" in ff1
      and "3-term" in spec["fits"]["method"], n=1)
check("F1 Afghanistan UCDP v26.1 low/best/high 180/332/870",
      "UCDP v26.1 low/best/high 180/332/870" in ff1
      and csv_val("Afghanistan", "deaths organised violence low estimate")
      == ["180"]
      and csv_val("Afghanistan", "deaths organised violence best estimate")
      == ["332"]
      and csv_val("Afghanistan", "deaths organised violence high estimate")
      == ["870"], n=4)
afg_w = by_name["Afghanistan"]["weighted"]
check("F1 Afghanistan weighted 22.05–22.24M around 22.09M",
      "22.05M&ndash;22.24M (P10&ndash;P90)" in ff1
      and "around the unchanged 22.09M median" in ff1
      and afg_w["p10"] == 22.05 and afg_w["p90"] == 22.24
      and afg_w["p50"] == 22.09, n=3)
_w3t = load_json("weighted-v3.json")["totals"]
_w4t = load_json("weighted-v4.json")["totals"]
_w5t = load_json("weighted-v5.json")["totals"]
_w6t = weighted["totals"]
_v34_move = max(abs((_w4t[v][k] - _w3t[v][k]) / _w3t[v][k]) * 100
                for v in ("need", "weighted") for k in ("p10", "p50", "p90"))
check("F1 totals move under 0.1% (v3→v4, weighted-v3/v4.json)",
      "the totals move under 0.1% in every cell" in ff1
      and "Totals move **under 0.1% in every cell**" in _m4
      and _v34_move < 0.1,
      f"v3→v4 totals move max {_v34_move:.3f}% (v3 totals are "
      "weighted-v3.json, v4 totals weighted-v4.json)", n=1)
# --- footnote 1, v7: Venezuela distribution, Syria revision ---
check("F1 v7 Venezuela distribution, three points (methodology-v7.md)",
      "Venezuela&rsquo;s need is now a distribution, not a point" in ff1
      and "OCHA&rsquo;s 7.9M, HumVenezuela&rsquo;s 12.4M critical tier and "
      "18.2M broad" in ff1
      and "see methodology-v7.md" in ff1
      and spec_by_name["Venezuela"]["need_quantiles"]
      == [[0.1, 7.9], [0.5, 12.4], [0.9, 18.2]]
      and "Venezuela need is now a distribution" in _m7, n=3)
check("F1 v7 fit no compromise, sampled 7.93/12.33/18.17M",
      "the sampled P10/P50/P90 are 7.93/12.33/18.17M" in ff1
      and by_name["Venezuela"]["need"] == {"p10": 7.93, "p50": 12.33,
                                           "p90": 18.17}
      and "No compromise was needed" in _m7f, n=3)
check("F1 v7 Syria 16.5→15.6M (OCHA HNRP 2 Apr 2026)",
      "Syria&rsquo;s need point moves 16.5M&nbsp;&rarr;&nbsp;15.6M" in ff1
      and "OCHA&rsquo;s own HNRP revision" in ff1
      and by_name["Syria"]["need"]["p50"] == 15.6, n=3)
check("F1 v7 totals move: need 180.89→184.61, weighted 230.91→234.61",
      "need 180.89M&nbsp;&rarr;&nbsp;184.61M" in ff1
      and "P10 175.99&nbsp;&rarr;&nbsp;177.83M" in ff1
      and "P90 185.84&nbsp;&rarr;&nbsp;192.63M" in ff1
      and "weighted 230.91M&nbsp;&rarr;&nbsp;234.61M" in ff1
      and "P10 209.50&nbsp;&rarr;&nbsp;212.84M" in ff1
      and "P90 245.24&nbsp;&rarr;&nbsp;250.77M" in ff1
      and _w4t["need"] == {"p10": 175.99, "p50": 180.89, "p90": 185.84}
      and _w5t["need"] == {"p10": 177.83, "p50": 184.61, "p90": 192.63}
      and _w4t["weighted"] == {"p10": 209.5, "p50": 230.91, "p90": 245.24}
      and _w5t["weighted"] == {"p10": 212.84, "p50": 234.61,
                               "p90": 250.77}, n=6)
check("F1 v7 no crisis is a point in both dimensions",
      "No crisis is a point in both dimensions any more" in ff1
      and all(not (is_constant(d[f"{c}/deaths"])
                   and is_constant(d[f"{c}/need"]))
              for c in CRISES_WEIGHTED), n=1)
# --- footnote 1, v8: three corrected need fits ---
check("F1 v8 Sudan low anchor 30.0→30.4 (exact 2025 figure, data-v5.csv)",
      "Sudan&rsquo;s low anchor 30.0M&nbsp;&rarr;&nbsp;30.4M" in ff1
      and "the exact 2025 figure, OCHA Sudan HNRP 2025 Executive Summary"
      in ff1
      and spec_by_name["Sudan"]["need_quantiles"]
      == [[0.1, 30.4], [0.5, 33.7], [0.9, 33.7]]
      and csv_val("Sudan", "people in need") == ["30.4", "33.7"], n=3)
check("F1 v8 Yemen 2026-only spread 22.3/23.1 (18.6 unsourced)",
      "Yemen&rsquo;s low point 18.6M" in ff1
      and "unsourced in any OCHA publication" in ff1
      and "replaced by the 2026 HNRP revision 22.3M" in ff1
      and "the 2026-only spread 22.3&ndash;23.1M" in ff1
      and spec_by_name["Yemen"]["need_quantiles"]
      == [[0.1, 22.3], [0.5, 23.1], [0.9, 23.1]]
      and csv_val("Yemen", "people in need") == ["22.3", "23.1"], n=6)
check("F1 v8 Myanmar 16.0→16.2, 20.0→21.9, scope disagreement",
      "Myanmar&rsquo;s P10 16.0M&nbsp;&rarr;&nbsp;16.2M" in ff1
      and "P90 20.0M&nbsp;&rarr;&nbsp;21.9M" in ff1
      and "the revised post-earthquake figure" in ff1
      and "labelled as scope disagreement between the in-plan count and "
      "the whole-country count" in ff1
      and spec_by_name["Myanmar"]["need_quantiles"]
      == [[0.1, 16.2], [0.5, 16.2], [0.9, 21.9]]
      and csv_val("Myanmar", "people in need") == ["16.2", "21.9"], n=3)
check("F1 v8 constraint binds; Myanmar bow M(0.1)=15.81, M(0.5)=16.68 "
      "(methodology-v8.md)",
      "none of the three was already monotone, so the constraint binds"
      in ff1
      and "deviate from the stated points by up to ~3%" in ff1
      and "M(0.1)&nbsp;=&nbsp;15.81M, M(0.5)&nbsp;=&nbsp;16.68M against "
      "stated 16.2M" in ff1
      and "The ~3% bow at the middle" in _m8, n=6)
check("F1 v8 totals move: need 184.61→186.12, weighted 234.61→236.55",
      "need 184.61M&nbsp;&rarr;&nbsp;186.12M" in ff1
      and "P10 177.83&nbsp;&rarr;&nbsp;180.00M" in ff1
      and "P90 192.63&nbsp;&rarr;&nbsp;194.56M" in ff1
      and "weighted 234.61M&nbsp;&rarr;&nbsp;236.55M" in ff1
      and "P10 212.84&nbsp;&rarr;&nbsp;215.04M" in ff1
      and "P90 250.77&nbsp;&rarr;&nbsp;252.73M" in ff1
      and _w5t["need"] == {"p10": 177.83, "p50": 184.61, "p90": 192.63}
      and _w6t["need"] == {"p10": 180.0, "p50": 186.12, "p90": 194.56}
      and _w5t["weighted"] == {"p10": 212.84, "p50": 234.61,
                               "p90": 250.77}
      and _w6t["weighted"] == {"p10": 215.04, "p50": 236.55,
                               "p90": 252.73}, n=6)
check("F1 v8 methodology-v8.md cited; data-v5.csv closes the provenance gap",
      "see methodology-v8.md" in ff1
      and "Three need fits are corrected to their sources" in ff1
      and "data-v5.csv" in _m8)
# --- footnote 1, v9: a second count of deaths (methodology-v9.md) ---
check("F1 v9 second count of deaths; no model figure moves; ACLED-weighted "
      "rescales by 1 + (ACLED ÷ 78,350); Class A empty",
      "A second count of deaths joins the page (see methodology-v9.md)"
      in ff1
      and "No model figure moves: the treemap stays UCDP-weighted" in ff1
      and "rescaling the need figure by 1&nbsp;+&nbsp;(ACLED "
      "figure&nbsp;&divide;&nbsp;78,350)" in ff1
      and "Class A is empty: no full-year 2025 ACLED figure exists for any "
      "crisis" in ff1
      and "A second count of deaths" in _m9, n=3)
check("F1 v9 plotted figure is the ACLED-primary one (Myanmar over 13,700 "
      "≥19.60M, Sudan over 17,000 ≥40.66M; secondaries tabled)",
      "The plotted figure is the ACLED-primary one where two exist" in ff1
      and "Myanmar&rsquo;s ACLED-weighted median uses over 13,700 "
      "(&ge;19.60M)" in ff1
      and "Sudan&rsquo;s uses over 17,000 (&ge;40.66M)" in ff1
      and "the shifted/secondary figures (~15,100 and ~19,000) are tabled "
      "alongside" in ff1
      and abs(ACLED["Myanmar"]["weighted_median"] - 19.60) < 0.005
      and abs(ACLED["Sudan"]["weighted_median"] - 40.66) < 0.005, n=8)
check("no 'single point' language anywhere on the page",
      "single point" not in flat and "a single dot" not in flat
      and "single-point" not in flat, n=0)
# --- footnote 2: Myanmar's toll ---
check("F2 Myanmar toll 2,317 to 16,927 (UCDP best, IISS P95)",
      "Myanmar&rsquo;s toll is the widest spread on the chart: 2,317 to "
      "16,927 deaths" in ff2
      and csv_val("Myanmar", "deaths organised violence best estimate")
      == ["2317"]
      and spec_by_name["Myanmar"]["deaths_quantiles"][3][1] == 16927, n=2)
check("F2 'UCDP counts 2,317' (2nd occurrence)",
      ff2.count("2,317") == 2, n=1)
check("F2 ACLED counts 15,468 (methodology-v2.md)",
      "ACLED counts 15,468" in ff2 and "15,468" in _m2,
      "in no repo data file; methodology-v2.md's multi-source table "
      "states it (ACLED column)", n=1, unanchored=1)
check("F2 'and IISS 16,927' (2nd occurrence)",
      ff2.count("16,927") == 2, n=1)
check("F2 Myanmar median weighted area 17.4M",
      "median weighted area (17.4M)" in ff2
      and by_name["Myanmar"]["weighted"]["p50"] == 17.37, n=1)
check("F2 v1 figure 19.4M (build_treemap_v2.py literal)",
      "the v1 figure (19.4M)" in ff2 and "v1 figure (19.4M)" in _b2_src,
      "traceable only to the hardcoded literal in build_treemap_v2.py",
      n=1, unanchored=1)
# --- footnote 3: Sudan's toll ---
check("F3 Sudan toll 18,447 to 90,837",
      "Sudan&rsquo;s toll runs 18,447 to 90,837" in ff3
      and spec_by_name["Sudan"]["deaths_quantiles"][0][1] == 18447
      and csv_val("Sudan", "deaths organised violence high estimate")
      == ["90837"], n=2)
check("F3 ACLED 18,447 / UCDP 75,174 (low 20,890, high 90,837)",
      "ACLED counts 18,447" in ff3
      and "organised-violence total is 75,174 (low 20,890, high 90,837)"
      in ff3
      and csv_val("Sudan", "deaths organised violence best estimate")
      == ["75174"]
      and csv_val("Sudan", "deaths organised violence low estimate")
      == ["20890"], n=4)
check("F3 62,775 one-sided killings (methodology-v2.md)",
      "of which 62,775 are one-sided killings of civilians" in ff3
      and "62,775" in _m2,
      "in no repo data file; methodology-v2.md states it (OWID / UCDP "
      "one-sided component)", n=1, unanchored=1)
check("F3 fitted median 71,334 deaths",
      "The fitted median is 71,334 deaths" in ff3
      and by_name["Sudan"]["deaths"]["p50"] == 71334, n=1)
# --- footnote 4: Gaza ---
check("F4 Gaza 3.6M in need; UCDP 14,563 (v26.1); earlier 14,525",
      "the 3.6M in need covers Gaza" in ff4
      and by_name["Gaza & OPT"]["need"]["p50"] == 3.6
      and "14,563 in dataset v26.1" in ff4
      and csv_val("Gaza & OPT",
                  "deaths organised violence best estimate "
                  "(Israel - where UCDP counts Gaza deaths)") == ["14563"]
      and "an earlier version read 14,525" in ff4
      and "14525" in " ".join(r["notes"] for r in csv_rows
                              if r["crisis"] == "Gaza & OPT"), n=4)
# --- footnote 5: Venezuela's multiplier ---
check("F5 Venezuela multiplier ~1.00; UCDP 2 deaths in 2025",
      "multiplier is ~1.00 by construction" in ff5
      and by_name["Venezuela"]["multiplier"]["p50"] == 1.0
      and "UCDP counts 2 organised-conflict deaths in Venezuela in 2025"
      in ff5
      and csv_val("Venezuela", "deaths organised violence best estimate")
      == ["2"], n=3)
check("F5 criminal homicide ~6,884 a year (OSAC, 2024 data)",
      "Criminal homicide runs ~6,884 a year" in ff5
      and csv_val("Venezuela", "intentional homicides (comparability anchor)")
      == ["6884"]
      and "2024 data" in ff5
      and csv_val("Venezuela",
                  "intentional homicides (comparability anchor)",
                  "year") == ["2024"], n=2)
# --- footnote 6: the 1–2 weighting ---
check("F6 1–2 weighting is a display choice (v1 scale, hand-carried)",
      "The 1&ndash;2 weighting is a display choice" in ff6
      and "1&ndash;2 weighting" in _b9_src,
      "v1 scale bounds; no data file states them",
      n=2, unanchored=2)
check("F6 denominator 78,350; Ukraine multiplier 2.19, P90 2.65",
      "Keeping v1&rsquo;s denominator (78,350)" in ff6
      and spec["max_deaths"] == 78350
      and "median multiplier is 2.19 and its P90 is 2.65" in ff6
      and by_name["Ukraine"]["multiplier"]["p50"] == 2.19
      and by_name["Ukraine"]["multiplier"]["p90"] == 2.65, n=3)
# --- footnote 7: need is also a range ---
# Footnote 7's ranges are hand-typed literals in the builder (note Chad
# "4.0", not :g "4"); the mc-spec values are checked numerically alongside.
_f7_disp = {"Myanmar": "16.2–21.9", "Yemen": "22.3–23.1",
            "DR Congo": "14.9–18.5", "Sudan": "30.4–33.7",
            "Chad": "4.0–4.5", "Colombia": "6.9–8.1",
            "Burkina Faso": "4.4–4.5", "South Sudan": "9.9–10.7",
            "Venezuela": "7.9–18.2"}
for name, lo_, hi_ in (("Myanmar", 16.2, 21.9), ("Yemen", 22.3, 23.1),
                       ("DR Congo", 14.9, 18.5), ("Sudan", 30.4, 33.7),
                       ("Chad", 4.0, 4.5), ("Colombia", 6.9, 8.1),
                       ("Burkina Faso", 4.4, 4.5),
                       ("South Sudan", 9.9, 10.7),
                       ("Venezuela", 7.9, 18.2)):
    q = spec_by_name[name]["need_quantiles"]
    check(f"F7 {name} {_f7_disp[name]}M (stated mc-spec points)",
          f"{name} {_f7_disp[name].replace('–', '&ndash;')}M" in ff7
          and q[0][1] == lo_ and q[2][1] == hi_
          and q[0][0] == 0.1 and q[2][0] == 0.9, n=2)
n_points = sum(1 for c in spec["crises"] if "need_point" in c)
check("F7 the other five crises have single published figures",
      "The other five crises have single published figures" in ff7
      and n_points == 5, n=1)
# --- footnote 8: correlation ---
check("F8 rho 0.5; boxes sum 232.4M; joint median 236.6M",
      "correlated in the simulation (rho&nbsp;=&nbsp;0.5)" in ff8
      and spec["rho"] == 0.5
      and "the boxes sum to 232.4M at their medians" in ff8
      and f"{sum(by_name[c]['weighted']['p50'] for c in CRISES_DISPLAY):.1f}"
      == "232.4"
      and "the joint weighted total&rsquo;s median is 236.6M" in ff8
      and wt["p50"] == 236.55, n=3)
# --- footnote 9: different years ---
check("F9 need 2026; deaths 2025 only (two 2025 fit-point anchors "
      "documented in methodology-v8.md)",
      "The need figures are for 2026" in ff9
      and "the deaths cover 2025 only" in ff9
      and need_years == {"2026", "2025"}
      and need_2025_rows == [("Sudan", "30.4"), ("Myanmar", "21.9")]
      and death_years == {"2025"}, n=2)
# --- footnote 10: severity is one current scale ---
check("F10 INFORM 0–10, September 2026; Gaza roll-up 8.4",
      "INFORM Severity Index, ACAPS September 2026 release, 0&ndash;10"
      in ff10
      and "Gaza uses the Palestine country roll-up (8.4)" in ff10
      and csv_sev["Gaza & OPT"] == 8.4, n=4)
# --- footnote 11: funding, mixed vintages ---
# The page states the vintages honestly: the four ~1 Dec 2026 figures share
# one clause ("are as of about 1 December 2026", n=2 for its two numerals);
# the three older figures each carry their own spelled vintage, checked
# per crisis below (n = numerals in the spelled vintage).
check("F11 mixed vintages: four as of about 1 December 2026; old blanket "
      "claim gone",
      "are as of about 1 December 2026" in ff11
      and "As of about 1 December 2026" not in ff11, n=2)
_fund_labels = {"Venezuela": "Venezuela", "Gaza & OPT": "Palestine",
                "Chad": "Chad", "Colombia": "Colombia", "Haiti": "Haiti",
                "South Sudan": "South Sudan",
                "Burkina Faso": "Burkina Faso"}
_month_full = {"Aug": "August", "Sep": "September", "Jul": "July",
               "Dec": "December"}
for crisis, label in _fund_labels.items():
    rows = csv_funding(crisis)
    page_val = {"Venezuela": 60.8, "Gaza & OPT": 49.5, "Chad": 49.0,
                "Colombia": 47.2, "Haiti": 38.8, "South Sudan": 35.7,
                "Burkina Faso": 31.7}[crisis]
    match = [r for r in rows if float(r["value"]) == page_val]
    check(f"F11 {label} {page_val}% (data-v5.csv funding row)",
          f"{label} {page_val}%" in ff11 and len(match) == 1,
          f"matching rows: {len(match)}", n=1)
    if match:
        asof = re.search(r"as of (.+)$", match[0]["year"])
        vintage = asof.group(1) if asof else match[0]["year"]
        if vintage != "~1 Dec 2026":
            # spell the CSV vintage in full, as the page states it:
            # "Aug 2026" -> "August 2026", "4 Sep 2026" -> "4 September 2026"
            spelled = " ".join(_month_full.get(tok, tok)
                               for tok in vintage.split())
            prefix = "figure is " if label == "Colombia" else "is "
            check(f"F11 {label} vintage spelled: {spelled}",
                  f"{label}&rsquo;s {prefix}{spelled}" in ff11,
                  f"CSV vintage is '{vintage}'",
                  n=len(re.findall(r"\d+", spelled)))
# --- new v9 footnotes: the ACLED dimension is a point, windows differ,
# no coupling, "UCDP" is UCDP-centred ---
check("F12 ACLED dimension is a point per crisis, not a distribution "
      "(median only, multiplier a scalar)",
      "<b>The ACLED dimension is a point per crisis, not a distribution."
      "</b>" in f12
      and "ACLED publishes one fatality figure per crisis and no low/high "
      "range, so no spread was invented" in ff12
      and "the ACLED-weighted column is a median only, with no P10/P90 "
      "and no core/frame" in ff12
      and "the ACLED multiplier is a scalar, not a distribution" in ff12,
      n=1)
check("F13 ACLED figures do not share one window, scope, or vintage "
      "(no summing, no ACLED total)",
      "<b>The ACLED figures do not share one window, scope, or vintage."
      "</b>" in f13
      and "H1-only, near-year, shifted-window and three-event-type "
      "figures sit in the same comparison figure" in ff13
      and "each carrying its coverage class (A&ndash;G)" in ff13
      and "They must not be summed, averaged, or ranked as one series, "
      "and there is no ACLED total across crises on this page" in ff13,
      n=3)
check("F14 no ACLED coupling exists or is shown (conditioning on a "
      "constant; coupling stays UCDP-only)",
      "<b>No ACLED coupling exists or is shown.</b>" in f14
      and "Conditioning need on a single ACLED figure per crisis is "
      "conditioning on a constant" in ff14
      and "there are no ACLED deaths quartiles and no correlation to "
      "compute" in ff14
      and "The coupling section stays UCDP-only by design" in ff14, n=1)
check("F15 'UCDP' means UCDP-centred, not UCDP-pure (Sudan P05 18,447 "
      "and Ukraine P05 78,350 are ACLED; Myanmar P95 16,927 is IISS)",
      "<b>&ldquo;UCDP&rdquo; on this page means UCDP-centred, not "
      "UCDP-pure.</b>" in ff15
      and "Sudan&rsquo;s P05 (18,447) and Ukraine&rsquo;s P05 (78,350) "
      "are ACLED figures" in ff15
      and "Myanmar&rsquo;s P95 (16,927) is IISS" in ff15
      and "a standalone point per crisis, not a tail anchor inside a "
      "UCDP fit" in ff15, n=3)
# --- footnote 16: the coupling is drawn (was F12 in v8) ---
check("F16 fourteen shown; eight coupled; five horizontal lines; rho 0.5",
      "All fourteen crises are shown" in ff16
      and "eight with a full coupling" in ff16
      and len(coupled) == 8
      and "five as horizontal lines at their point-valued need" in ff16
      and len(need_point) == 5
      and "rho&nbsp;=&nbsp;0.5" in ff16, n=4)
check("F16 Venezuela a vertical line at its point-valued deaths (2)",
      "Venezuela as a vertical line at its point-valued deaths (2)" in ff16
      and deaths_point == ["Venezuela"], n=1)

section("PAGE sources paragraph (+ PNG-export duplicate)")
_src_csv = " ".join(r["source"] for r in csv_rows)
for label, frag, n in (
        ("GHO 2026", "OCHA Global Humanitarian Overview 2026", 1),
        ("Concern 2026", "Concern Worldwide&rsquo;s 2026 ranking", 1),
        ("2025 deaths", "2025 deaths, organised violence (UCDP)", 1),
        ("ACLED 2025", "2025 deaths, political violence (ACLED): one "
         "published figure per crisis, with its coverage class &mdash; "
         "ACLED / ACCORD quarterly updates (ACLED dataset 1 Aug 2025); "
         "ACLED Conflict Watchlist / Conflict Index Dec 2025; "
         "darkwater-research.com casualty tracker (secondary aggregation "
         "of ACLED&rsquo;s public Africa file) &mdash; each figure&rsquo;s "
         "source is named in the comparison table, and the full sources "
         "are in <i>acled-deaths-source.json</i>, verified against "
         "<i>acled-provenance.md</i>", 5),
        ("UCDP v26.1", "UCDP Country-Year Dataset on Organized Violence "
         "v26.1", 1),
        ("IISS 2025", "IISS Armed Conflict Survey 2025", 1),
        ("ACAPS Sep 2026", "ACAPS INFORM Severity Index, September 2026", 1),
        ("10,000 trials", "sampled 10,000 times with the sipkit kernel", 1),
        ("seed 1956", "HDR PRNG seed 1956", 1),
        ("rho 0.5", "Gaussian copula rho 0.5", 1),
        ("IPC Phase 3+", "IPC Phase 3+ counts in the section above", 1)):
    extra = True
    if label in ("10,000 trials", "seed 1956", "rho 0.5"):
        extra = (slurp["PM_Trials"] == 10000 and spec["seed"] == 1956
                 and spec["rho"] == 0.5)
    elif label == "GHO 2026":
        extra = "GHO 2026" in _src_csv
    elif label == "Concern 2026":
        extra = "Concern Worldwide 2026 ranking" in _src_csv
    elif label == "UCDP v26.1":
        extra = "v26.1" in _src_csv
    elif label == "ACAPS Sep 2026":
        extra = "ACAPS INFORM Severity Index September 2026" in _src_csv
    check(f"sources {label}", frag in sources_f and extra, n=n)
check("sources Built 8 December 2026 (builder literal)",
      f"Built {BUILT_DATE}." in sources_f and BUILT_DATE == "8 December 2026",
      "build date is a hand-carried literal in build_treemap_v9.py",
      n=2, unanchored=2)
check("sources supersedes the 8 December v8 chart (builder literal)",
      "Supersedes the 8 December v8 chart" in sources_f
      and "Supersedes the 8 December v8 chart" in _b9_src,
      "hand-carried literal in build_treemap_v9.py", n=1, unanchored=1)
for fname in ("data-v5.csv", "mc-spec-v6.json", "weighted-v6.json",
              "ipc-gap-v6.json", "ipc-provenance.md",
              "acled-deaths-source.json"):
    check(f"sources names {fname}", f"<i>{fname}</i>" in sources_f)
check("PNG-export duplicate carries the same citation",
      # the duplicate re-wraps the sources paragraph into SVG text lines,
      # so "Built 8 December 2026" is split across two lines in v9
      "ipc-provenance.md. Built" in script
      and "8 December 2026. Supersedes the 8 December v8 chart." in script
      and "ipc-gap-v6.json" in script
      and "weighted-v6.json" in script
      and "acled-deaths-source.json" in script)

section("DOC-LEVEL warnings (never fail the build)")
if "build_treemap_v9.py" not in _readme:
    warn("README still describes v8 as current",
         "never mentions build_treemap_v9.py, compute_one_picture_v8.py, "
         "make_ipc_gap_v6.py or ipc-gap-v6.json")
if spec["fits"].get("coefficients_file") != "constrained-coeffs-v6.json":
    warn("mc-spec-v6.json coefficients_file does not point at the v6 file",
         f"fits.coefficients_file is "
         f"'{spec['fits'].get('coefficients_file')}'; the v8 run used "
         "constrained-coeffs-v6.json (methodology-v8.md)")
if "methodology-v9.md" not in html:
    warn("page does not link methodology-v9.md",
         "the v9 two-deaths-dimensions methodology doc is unlinked from "
         "the page")
# Retired 2026-12-08: the VINTAGE warning that IPC provenance lived only in
# need-sources-dig.md (working directory). The provenance is now vendored in
# ipc-provenance.md and checked exactly against ipc-gap-v6.json above.
print("\n== summary ==")
print(f"displayed numbers checked: {NUMBERS} "
      f"(inventory lists 1513; the 2-number difference is the DRC + "
      f"Venezuela overweights, left open — see docstring note; "
      f"unanchored {UNANCH_NUM}, "
      f"judgements {JUDGE_NUM})")
print(f"data-layer checks (JSON vs SLURP/source): {DATA_CHECKS}")
print(f"FAIL: {len(FAILS)}   WARN/VINTAGE: {len(WARNS)}   "
      f"UNANCHORED: {len(UNANCHORED)}   JUDGEMENT: {len(JUDGEMENTS)}")
if FAILS:
    print("\nFAILURES:")
    for label, detail in FAILS:
        print(f"  FAIL {label}" + (f" — {detail}" if detail else ""))
if WARNS:
    print("\nWARNINGS (do not fail the build):")
    for label, detail in WARNS:
        print(f"  WARN {label}" + (f" — {detail}" if detail else ""))
sys.exit(1 if FAILS else 0)
