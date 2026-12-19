#!/usr/bin/env python3
"""Whole-page verifier for the humanitarian-needs-report (page v16).

Recomputes every displayed number from the inputs and fails (non-zero exit,
listing each mismatch) on any page-vs-data disagreement.

Two layers:
  DATA  — the four JSON data files recomputed from the SLURP (and, for IPC,
          recomputed from the SLURP v8 trials; the vendored
          ipc-gap-source.json cross-checks only the two crises whose need
          trials did not move, DR Congo and South Sudan): weighted.json (percentile method
          "lower"), coupling.json ("linear", scipy Spearman),
          ipc-gap.json (nearest-rank), one-picture.json
          (stride-20 subsample + subsample medians). A DATA failure
          means the page's data files disagree with the simulation.
          The vendored acled-deaths-source.json is a hand-entered
          upstream (transcribed from the 2026-12-08 ACLED digs), not a
          recomputation: the DATA layer pins its sha256 and cross-checks
          its figures and classes against acled-provenance.md and the
          design table in two-deaths-dimensions-design.md §3; the PAGE
          layer recomputes every displayed ACLED number from it.
  PAGE  — the exact displayed strings in index.html, checked against the
          JSONs / mc-spec.json / data.csv / the builders' literals /
          the methodology docs. Formatting follows number-inventory.md §0:
          treemap "lower", coupling "linear", IPC nearest-rank; section-4
          table multiplier 1dp vs tile multiplier 2dp off the same JSON
          value;
          IPC negatives as &minus;.

Result classes:
  FAIL        page-vs-data mismatch (or data-vs-SLURP mismatch). Fails the build.
  UNANCHORED  page matches its stated source, but that source is a hand-carried
              doc or literal with no upstream data file in the repo (severity
              for 9 of 14 crises, driver strings, the 62,775 / 15,468 figures
              via methodology-v2.md, the v1 1.00–2.00 scale bounds, the
              build date / supersedes line). Recorded, never silently passed
              as verified. A page-vs-stated-source mismatch here is a FAIL.
  JUDGEMENT   a stated judgement, computed nowhere ("sampling noise is about
              ±0.01"). Recorded, not a computed value.
  WARN / VINTAGE  data-vs-world staleness. Never fails the build. None
              fires at v15: mc-spec.json's fits.coefficients_file points
              at constrained-coeffs.json, the file SLURP v8 was built
              from; README describes v15 (build_treemap.py); the page
              links methodology.md (and methodology-v13.md in the
              sources paragraph; the v10/v11/v12 per-version link
              warnings are retired — section 8 links the methodology
              range v2 through v15). The funding-vintage warns are gone
              (the page states the mixed vintages, checked per crisis
              against data.csv), as are the IPC-provenance and ACLED
              VINTAGE warnings (provenance vendored in
              ipc-provenance.md / acled-provenance.md, checked exactly
              against ipc-gap.json / acled-deaths-source.json).

Tally note (2026-12-08): this verifier checks 1515 displayed numbers at v9;
number-inventory.md lists 1513. The 2-number difference is the verifier's
DRC "Only 32 trials" overweight (n=4 for a 3-number string, +1) and its
Venezuela net overweight (+1: the conditional-table overweight of 2, partly
offset by the scatter-Venezuela sentence underweight of 1), both left open
deliberately — fixing either means changing this verifier's weight, which is
the verifier author's call; the inventory counts the displayed numbers.
At v10 the Venezuela overweight is gone (Venezuela is a normal coupled row
now) and the DRC +1 remains; the v10 tally is 1564 and the inventory lists
1563 — the 1-number difference is the DRC overweight alone. The v10
reconciliation is in number-inventory.md §11 item 11.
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
v10 adds +49 over v9: 1515 → 1564 here. The largest moves are the new
F1 v10 paragraph (+27), the rewritten comparison method note (+10), and
the removed one-picture diamonds (−21: 11 markers + 8 legend-key numbers
+ 2 note numbers); the remainder is the net of small check changes
(F2 +5, F3 +3, F5 +4, F12 +3, F14 +2, coupling intro +1, coupling
method note +1, one-picture note −2, F16 −1, coupling end paragraph
−1) and dynamic table-row counts (South Sudan's comparison row and
legend row now carry its multiplier and ACLED-weighted median). The
inventory reconciliation is in number-inventory.md §11 item 11.
v16 adds +313 over v15: 1640 -> 1953 here (attribution section bars,
top-mechanism/party intervals, estimand totals, L8 rewrite, sources
filenames; DATA layer 815 -> 912: corpus/summary sha pins, granularity
rule, per-crisis n and mechanism shares recomputed from the CSV).
v15 adds +8 over v14: 1632 → 1640 here. The section-8 rho paragraph
gains the sensitivity-sweep sentence (methodology.md): 2, 3, 0,
0.9 and the four sweep totals 237.4/239.3/254.2/258.0, read from
rho-sweep.json (vendored, sha256-pinned; the rho = 0.5 arm
reproduces SLURP v8 trial-for-trial, checked in make_rho_sweep.py
and cross-checked here against weighted.json). Model and every
pre-existing number unchanged; DATA layer 809 → 815 (six rho-sweep
checks). The inventory reconciliation is in number-inventory.md
§11 item 16; the verifier–inventory difference stays the DRC +1.
v14 drops −246 from v13: 1878 → 1632 here. Reading-order restructure
only (methodology-v14.md); model and every number's value unchanged
(SLURP v8 / spec v9, same data JSONs), so the DATA layer is untouched
(809 checks) and the drop is deduplicated caveats and the deleted
changelog. Per verifier block: title/lede +4 (9 → 13; the lede now
states both years twice), sections 1–4 + 8 +77 (legend block 296 →
373: minimal key 6, section-2 explainer 4 + definitions 15 replacing
explainer 5 + scale 3 + span framing 3, section-3 findings 24
replacing "Using the spread" 7, section-4 table intro 6 replacing
legend intro 1, and section 8's formula 8 / severity 7 /
distributions 26 / rho-totals 4 / version note 2, whose content
mostly moves out of the footnotes; cross-vintage paragraph 40,
driver rows, table rows and ramp unchanged), coupling −49 (528 →
479: intro changelog sentences deleted, scatter intro and end
paragraph trimmed to label + pointer), comparison +2 (280 → 282:
"Two" heading, "fourteen" table pointer), IPC +1 (182 → 183 weighed,
181 → 182 displayed: intro rewritten definitions-first, Yemen
subsection recounted in full, Haiti/Afghanistan/Myanmar historical
sentences deleted, method-note "single" added), one-picture −17
(142 → 125: four-cloud note trimmed to label + pointer), limits
−265 (footnotes 323 → 58: footnote 1 changelog deleted outright,
F12/F14/F16 deleted as duplicated by sections 2/7, F6/F7/F8/F10
moved to section 8, retained limits trimmed), sources +1 (38 → 39:
"Two counts" pointer). The inventory reconciliation is in
number-inventory.md §11 item 15; the verifier–inventory difference
stays the DRC +1 only. Unanchored 49 → 34 numbers (footnote-1
refit percentages, the 19.4M, the duplicate v1-scale statement and
the coupling-intro 0.34 leave with their prose; the legend-key and
section-8 severity 9.5 maxima and the section-8 v1 scale bounds
enter); judgements 1 unchanged.
v13 adds +215 over v12: 1663 → 1878 here. Haiti, Gaza & OPT and
Afghanistan need become fitted cross-vintage spreads joining Syria's
(methodology-v13.md), Ukraine stays the sole need-point, and the legend
"How to read it" is reworked to lead with why a distribution at all:
tiles +3 (three new inner cores), legend +46 (explainer rework 5,
generalised four-crisis cross-vintage paragraph 40 replacing Syria's
14, driver rows Haiti 4 / Gaza & OPT 5 / Afghanistan 4 / Ukraine 2),
coupling +37 (intro cross-vintage sentences 23, three panel-header
Spearmans 3, three Spearman-table values 3, end paragraph 8), IPC +19
(intro 1, Haiti crossing subsection 11, Afghanistan gap subsection 10,
everywhere-else rows -2, no-gap Gaza -1), one-picture +17 (four-cloud
cross-vintage note), footnotes +78 (F1 v13 note 56, F4 3, F7 ranges 6
+ prose 11, F14 2), sources +15 (four-spread sentence replacing
Syria's); comparison 0. The inventory reconciliation is in
number-inventory.md §11 item 14; the verifier–inventory difference
stays the DRC +1 only.
v12 adds +85 over v11: 1578 → 1663 here. Syria's need becomes a fitted
cross-vintage spread (15.6M HNRP 2026 at P10, 16.5M 2025 carryforward at
P50/P90; methodology-v12.md), so Syria gains a coupling row, a Spearman
and a treemap core, and the cross-vintage labelling prose is new
displayed numbers: tiles +1 (Syria inner core), legend +19 (cross-vintage
paragraph 14, Syria driver row 5), coupling +19 (intro 10, scatter-intro
Syria sentence 2, Syria panel-header Spearman 1, Syria Spearman-table
value 1, mean-label "10" now weighed 1, end paragraph 4), footnotes +35
(F1 v12 note 29, F7 Syria range + cross-vintage sentence 5, F14 1),
sources +5 (cross-vintage sentence), one-picture +6 (Syria cloud
sentence); comparison and IPC 0. The inventory reconciliation is in
number-inventory.md §11 item 13; the verifier–inventory difference stays
the DRC +1 only.
v11 adds +14 over v10: 1564 → 1578 here. The moves are the new prose
numbers only — the legend span-framing sentence (+3: "two" × 2, "one"),
the "Using the spread" paragraph (+7: 10,727, 13,700, 17,000, 90,837,
72,255, 1.00, 6,884), the IPC intro hook sentence (+3: 99.68, "two" × 2)
and the footnote-1 v11 note (+1: "two"). No number moves and no section
gains or loses a number otherwise; the section reorder moves no tally.
The inventory reconciliation is in number-inventory.md §11 item 12.
Counting rule for the v9 material (item 10): digit-runs count and
spelled-out counts count ("two", "fourteen", "single"); label digits
do not — H1/Q1/Q2/Q4, P10/P50/P90/P05/P95, version tokens (v6/v7/v8/v9,
filenames) — and neither do the fixed terms "one-picture" (section
name) and "one-sided" (violence type). Geometry counts alongside its
text twin, as before: a comparison-chart bar is 3 (P10/P50/P90), a
marker is 1 (the ACLED deaths value; its height duplicates the
median-need value already counted at the median circle). v10 adds no new
counting rule; the diamonds are gone, so the one-picture diamond counts
(11 + legend 8 + note 2) drop out and the comparison-chart markers stay
(12 plotted markers, South Sudan included). v11 adds no new counting
rule either; its new prose numbers are digit-runs and spelled-out counts
under the v9 rule. v12 likewise; the one weight change beyond new prose
is the Spearman-table mean label ("Mean, 10 coupled crises"), whose "10"
is now weighed where the v11 label's "9" was not — counted in both the
verifier tally and the inventory from v12. v13 adds no new counting
rule; its new prose numbers are digit-runs and spelled-out counts
under the v9 rule (the explainer rework's five spelled counts are
weighed in its own check). v14 adds no new counting rule; its new
prose numbers are digit-runs and spelled-out counts under the v9
rule, including spelled numbers inside quoted section titles
("Two counts of deaths", "The fourteen crises, in numbers") where
they are displayed. Three weights now count prose numbers the v13
checks left uncounted, itemised in inventory §11 item 15: the
section-8 formula's "1", the second rho 0.5, and the Yemen IPC
subsection in full.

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
NUMBERS = 0        # displayed numbers checked (verifier tally 1953 at v16; see docstring note)
UNANCH_NUM = 0     # of NUMBERS, unanchored
JUDGE_NUM = 0      # of NUMBERS, judgements
DATA_CHECKS = 0    # JSON-vs-SLURP checks (not displayed numbers)

IPC_SOURCE_SHA256 = (
    "36046866b682448141c669aa818df46e5b34a60b60e2fd1f90cfe21763673b0e")

# sha256 of the vendored ACLED figures (transcribed from the 2026-12-08
# digs at vendoring time, 2026-12-08) — recorded in rebuild_all.py too.
ACLED_SOURCE_SHA256 = (
    "47fbf240669019c9bee7331b3c627ae8ab8a01a26e2cbd496402f122c1ec7d14")

# sha256 of the vendored rho-sweep totals (generated by
# make_rho_sweep.py from the sweep trial artefacts in the working
# directory, 2026-12-19) — recorded in rebuild_all.py too. A change
# is a data decision, not a rebuild artifact.
RHO_SWEEP_SHA256 = (
    "b295adaf829c7b2eea5f83e5fd600c42e92628f98c236cd22c7e3712212c60cc")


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
                   "Afghanistan", "Syria", "Haiti", "Gaza & OPT",
                   "Venezuela", "Ukraine"]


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
slurp = load_json("humanitarian-needs.slurp.json")
check("SLURP is v8, 10,000 trials", slurp["version"] == "8"
      and slurp["PM_Trials"] == 10000,
      f"version={slurp.get('version')} trials={slurp.get('PM_Trials')}")
ids = {s.get("metadata", {}).get("coherenceId") for s in slurp["sips"]}
check("SLURP coherence id agrees across all 56 SIPs", len(ids) == 1
      and None not in ids, f"{len(ids)} distinct ids")
print(f"  SLURP {slurp.get('name')} v{slurp.get('version')} "
      f"coherence {next(iter(ids))[:16]}… "
      f"sha256 {hashlib.sha256((HERE / 'humanitarian-needs.slurp.json').read_bytes()).hexdigest()[:16]}…")
d = {sip["name"]: np.asarray(sip["arguments"]["value"], dtype=float)
     for sip in slurp["sips"]}
weighted = load_json("weighted.json")
coupling = load_json("coupling.json")
ipc = load_json("ipc-gap.json")
one = load_json("one-picture.json")
spec = load_json("mc-spec.json")
ipc_src = load_json("ipc-gap-source.json")
check("vendored ipc-gap-source.json sha256 matches the recorded hash",
      hashlib.sha256((HERE / "ipc-gap-source.json").read_bytes()).hexdigest()
      == IPC_SOURCE_SHA256)
rho_sweep = load_json("rho-sweep.json")
check("vendored rho-sweep.json sha256 matches the recorded hash",
      hashlib.sha256((HERE / "rho-sweep.json").read_bytes()).hexdigest()
      == RHO_SWEEP_SHA256)
acled_src = load_json("acled-deaths-source.json")
check("vendored acled-deaths-source.json sha256 matches the recorded hash",
      hashlib.sha256(
          (HERE / "acled-deaths-source.json").read_bytes()).hexdigest()
      == ACLED_SOURCE_SHA256)
check("ACLED denominator is 78,350 (the v1 normaliser)",
      acled_src["denominator"] == 78350
      and spec["max_deaths"] == 78350)
with open(HERE / "data.csv", newline="") as f:
    csv_rows = list(csv.DictReader(f))
print(f"  data.csv: {len(csv_rows)} rows")

# Builder literals, read from source (AST — no import side effects).
_b11 = ast.parse((HERE / "build_treemap.py").read_text())
META, BUILT_DATE, OP_COLORS, _SHORT_SOURCE = None, None, None, None
for node in _b11.body:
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
    "build_treemap.py"
_b11_src = (HERE / "build_treemap.py").read_text()
# methodology.md carries the provenance anchors the page needs
# (62,775 / 15,468 limit figures, the three corrected fits, the
# cross-vintage and IPC method pointers); the per-version
# methodology-vN.md docs live in git history (declutter 2026-12-19).
_meth = (HERE / "methodology.md").read_text()
_prov_acled = (HERE / "acled-provenance.md").read_text()
_readme = (HERE / "README.md").read_text()
# IPC_META / NO_GAP literals from make_ipc_gap.py.
_mg = ast.parse((HERE / "make_ipc_gap.py").read_text())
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
# v14 reading order (nine sections): 1 The picture (treemap + minimal
# legend key), 2 Why a spread, 3 What the picture says, 4 The fourteen
# crises in numbers (the table, moved out of the legend), 5 Food
# insecurity against need (IPC gap), 6 Two counts of deaths
# (comparison), 7 How need and deaths move together (coupling, with the
# one-picture scatter folded in as its opening figure), 8 How this was
# built, 9 Limits (div.notes, 9 items) + sources. Sections 2/3/4/7/8
# all carry class="coupling", so slices are anchored on headings.
legend = html[html.index('<aside class="legend">'):html.index("</aside>") + 8]
legendf = re.sub(r"\s+", " ", legend)


def _section_slice(heading, next_heading=None):
    """HTML from the <section> opening tag before <h2>heading</h2> to
    the next section's opening tag (or to div.notes for section 8)."""
    h = html.index(f"<h2>{heading}</h2>")
    start = html.rindex("<section", 0, h)
    if next_heading is None:
        end = html.index('<div class="notes">')
    else:
        nh = html.index(f"<h2>{next_heading}</h2>")
        end = html.rindex("<section", 0, nh)
    return start, html[start:end]


sec2_start, sec2 = _section_slice(
    "Why a spread, not a single number?", "What the picture says")
sec2f = re.sub(r"\s+", " ", sec2)
sec3_start, sec3 = _section_slice(
    "What the picture says", "The fourteen crises, in numbers")
sec3f = re.sub(r"\s+", " ", sec3)
sec4_start, sec4 = _section_slice(
    "The fourteen crises, in numbers", "Food insecurity against need")
sec4f = re.sub(r"\s+", " ", sec4)
ipc_start = html.index('<section class="coupling ipc-gap">')
ipc_sec = html[ipc_start:html.index("</section>", ipc_start) + 10]
ipcf = re.sub(r"\s+", " ", ipc_sec)
comp_start = html.index('<section class="coupling acled-comp">')
comp_sec = html[comp_start:html.index("</section>", comp_start) + 10]
compf = re.sub(r"\s+", " ", comp_sec)
cpl_start, cpl = _section_slice(
    "How need and deaths move together", "Who publications point at, and how")
attr_start, attr_sec = _section_slice(
    "Who publications point at, and how", "How this was built")
attrf = re.sub(r"\s+", " ", attr_sec)
cplf = re.sub(r"\s+", " ", cpl)
# The one-picture block inside section 7: from its H3 to the scatter
# panels' H3. op_sec includes the intro prose and div.one-picture.
op_start = html.index('<div class="one-picture">')
op_sec = html[op_start:html.index(
    "<h3>Deaths against need, trial by trial</h3>")]
opf = re.sub(r"\s+", " ", op_sec)
built_start, built = _section_slice("How this was built")
builtf = re.sub(r"\s+", " ", built)
notes_start = html.index('<div class="notes">')
notes = html[notes_start:]
notes_ol = notes[notes.index("<ol>"):notes.index("</ol>") + 5]
lis = notes_ol.split("<li>")[1:]
assert len(lis) == 9, f"expected 9 limits, found {len(lis)}"
sources_p = re.search(r'<p class="sources">.*?</p>', html, re.DOTALL).group(0)
sources_f = re.sub(r"\s+", " ", sources_p)
script = html[html.index("<script>"):html.index("</script>") + 9]
by_name = {c["name"]: c for c in weighted["crises"]}
spec_by_name = {c["name"]: c for c in spec["crises"]}


def csv_val(crisis, figure, field="value"):
    """Value(s) of a data.csv figure for a crisis (exact figure name)."""
    return [r[field] for r in csv_rows
            if r["crisis"] == crisis and r["figure"] == figure]


def csv_funding(crisis):
    return [r for r in csv_rows
            if r["crisis"] == crisis and r["figure"] == "funding coverage"]


# =====================================================================
# DATA LAYER — JSON files recomputed from the SLURP
# =====================================================================
section("DATA weighted.json vs SLURP (method 'lower')")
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

section("DATA rho-sweep.json vs spec / weighted.json (v15)")
_rho_arms = {a["rho"]: a for a in rho_sweep["arms"]}
_rho_prov = rho_sweep["provenance"]
data_check("rho-sweep provenance seed/trials/denominator vs spec",
           _rho_prov["seed"] == spec["seed"]
           and _rho_prov["trials"] == spec["trials"]
           and _rho_prov["denominator"] == spec["max_deaths"]
           and _rho_prov["spec"] == "mc-spec.json")
data_check("rho-sweep arms are 0, 0.25, 0.5, 0.75, 0.9",
           sorted(_rho_arms) == [0.0, 0.25, 0.5, 0.75, 0.9])
data_check("rho-sweep need total exactly invariant across arms",
           len({tuple(a["need_total"].values())
                for a in rho_sweep["arms"]}) == 1)
data_check("rho-sweep rho=0.5 weighted total is the published total",
           all(round(_rho_arms[0.5]["weighted_total"][k], 2)
               == weighted["totals"]["weighted"][k]
               for k in ("p10", "p50", "p90")))
data_check("rho-sweep rho=0.5 need total is the published total",
           all(round(_rho_arms[0.5]["need_total"][k], 2)
               == weighted["totals"]["need"][k]
               for k in ("p10", "p50", "p90")))
data_check("rho-sweep weighted median and P90 rise rho 0 -> 0.9",
           _rho_arms[0.0]["weighted_total"]["p50"]
           < _rho_arms[0.9]["weighted_total"]["p50"]
           and _rho_arms[0.0]["weighted_total"]["p90"]
           < _rho_arms[0.9]["weighted_total"]["p90"])
print(f"  rho-sweep data checks done ({DATA_CHECKS} so far)")

section("DATA coupling.json vs SLURP (method 'linear', scipy Spearman)")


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

section("DATA ipc-gap.json vs SLURP (nearest-rank) + vendored cross-check")
need = {s["name"][:-5]: np.asarray(s["arguments"]["value"], dtype=float)
        for s in slurp["sips"] if s["name"].endswith("/need")}
# v7: the gap is RECOMPUTED from the SLURP trials, not copied from the
# vendored v3 experiment results. The vendored file cross-checks only the
# crises whose need trials are bit-identical to the v3 SLURP: DR Congo and
# South Sudan since v13 (Afghanistan and Haiti moved in v13 with their
# cross-vintage need spreads; Sudan, Yemen and Myanmar moved in v8), so
# only their IPC points must match the vendored file.
UNCHANGED_IPC = ("DR Congo", "South Sudan")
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
data_check("cross-crisis corr within +/-0.03 of zero (13 varying SIPs; "
           "sampling noise on 10,000 trials)",
           float(off.min()) > -0.03 and float(off.max()) < 0.03,
           f"{off.min():+.4f} to {off.max():+.4f} "
           f"({len(varying)} varying SIPs)")
data_check("no_gap == NO_GAP literal in make_ipc_gap.py",
           ipc["no_gap"] == NO_GAP_LIT)
print(f"  IPC data checks done ({DATA_CHECKS} total data checks)")

section("DATA one-picture.json vs SLURP + ipc-gap.json + weighted.json")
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
    # v10: no crisis collapses to a single point or a line — Venezuela's
    # deaths are a distribution now, so its 500 trials are a real cloud,
    # stored like every other crisis.
    data_check(f"{c} scatter deaths == rounded every-20th trial",
               op_sc[c]["deaths"] == [round(float(v), 1) for v in de])
    data_check(f"{c} scatter need == rounded every-20th trial",
               op_sc[c]["need"] == [round(float(v), 3) for v in ne])
    data_check(f"{c} scatter n == 500", len(op_sc[c]["deaths"]) == 500
               and len(op_sc[c]["need"]) == 500)
    if c == "Venezuela":
        # v10: a real cloud, not a vertical line — deaths span the fitted
        # range (sampled min below 1, max above 10,000 in the subsample).
        # Deaths are rounded to 1 decimal in the JSON, so small values
        # collide: 408 distinct values here, not 500 — a vertical line
        # would have exactly 1.
        data_check("Venezuela scatter is a real cloud (deaths vary)",
                   len(set(op_sc[c]["deaths"])) > 100
                   and min(op_sc[c]["deaths"]) < 1.0
                   and max(op_sc[c]["deaths"]) > 10000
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
    data_check(f"{c} ipc_point == ipc-gap.json (None if absent)",
               row["ipc_point"] == exp_ipc)
    # Subsample medians vs published full-trial P50s: a few percent off is
    # expected for 500 points; the compute script flags >5% as CHECK.
    # One exception: Venezuela's deaths subsample median (+45.8% here) — the
    # median of 500 draws from a steep 2-point log-linear fit is a noisy
    # draw, not a published number; the marker sits at the centre of the
    # cloud as drawn, by the builder's standing rule. It is checked
    # separately below (within 50%), not against the 5% bar.
    for key, pub_key in (("deaths_median", "deaths"),
                         ("need_median", "need"),
                         ("weighted_median", "weighted")):
        if c == "Venezuela" and key == "deaths_median":
            continue
        want = by_name[c][pub_key]["p50"]
        got = row[key]
        pct = 100.0 * (got - want) / want if want else 0.0
        data_check(f"{c} {key} within 5% of published P50",
                   abs(pct) <= 5, f"subsample {got:.2f} vs published {want:.2f} ({pct:+.2f}%)")
    if c == "Venezuela":
        want = by_name[c]["deaths"]["p50"]
        got = row["deaths_median"]
        pct = 100.0 * (got - want) / want if want else 0.0
        data_check("Venezuela deaths subsample median within 50% of "
                   "published P50 (steep 2-point fit — noisy draw, not a "
                   "published number)",
                   abs(pct) <= 50,
                   f"subsample {got:.2f} vs published {want:.2f} ({pct:+.2f}%)")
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
# triangle = class D (shifted 12-month window). No marker = class G.
# All three plotted class-C figures happen to be lower bounds, so no
# solid diamond is drawn for a class-C crisis in v9. v10: South Sudan's
# Q2-only 927 is plotted as a lower-bound marker (it is the combined
# fit's P90).
_ACLED_MARKER = {"Burkina Faso": "solid-diamond", "Chad": "solid-diamond",
                 "DR Congo": "solid-diamond",
                 "Afghanistan": "lower-bound", "Venezuela": "lower-bound",
                 "Yemen": "lower-bound", "Myanmar": "lower-bound",
                 "Sudan": "lower-bound", "Syria": "lower-bound",
                 "South Sudan": "lower-bound",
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
# v10: South Sudan's Q2-only 927 is a fit input (the combined P90), so it
# is plotted and given a multiplier on the same rules as the other fitted
# crises — reversing v9's table-only call. Mirror the builder's promotion
# (build_treemap_v14.py): the source JSON stays table-only; the page's
# ACLED dict promotes it here.
_ss = ACLED["South Sudan"]
assert _ss["value"] is None and _ss["table_only"] == 927
_ss["value"] = 927
_ss["multiplier"] = 1 + 927 / acled_src["denominator"]
_ss["weighted_median"] = (by_name["South Sudan"]["need"]["p50"]
                          * _ss["multiplier"])
_ss["qualifier"] = "≥"
_ss["display"] = "927"
data_check("ACLED South Sudan plotted as the combined P90 (927, ≥1.0118, "
           "≥10.14M)",
           abs(ACLED["South Sudan"]["multiplier"] - 1.0118) < 0.00005
           and abs(ACLED["South Sudan"]["weighted_median"] - 10.14) < 0.005)
data_check("ACLED class key: A–G rows exist in the provenance class table",
           all(re.search(rf"^\| {k} \|", _prov_acled, re.MULTILINE)
               for k in "ABCDEFG")
           and set(acled_src["classes"]) == set("ABCDEFG"))
# Design §3 table (secondary figures where two exist) + the plotted
# recomputations for Myanmar/Sudan (design §3 uses the secondaries
# ~15,100 / ~19,000; the page plots the ACLED-primary figures).
_DESIGN_V3 = {"Afghanistan": (475, 1.0061, 22.94),  # v13: need median 22.80 cross-vintage
              "Burkina Faso": (5209, 1.0665, 4.70),
              "Chad": (247, 1.0032, 4.06),
              "DR Congo": (6969, 1.0889, 16.57),
              "Gaza & OPT": (18350, 1.2342, 4.41),  # v13: need median 3.57 cross-vintage
              "Myanmar": (15100, 1.1927, 19.89),
              "Sudan": (19000, 1.2425, 41.51),
              "Syria": (7692, 1.0982, 18.02),  # v12: need median 16.41 cross-vintage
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
      "<title>People needing humanitarian aid in 2026, weighted by 2025 "
      "violence deaths \u2014 distributions, not points</title>" in html
      and need_years == {"2026", "2025"}
      and need_2025_rows == [("Sudan", "30.4"), ("Myanmar", "21.9")]
      and death_years == {"2025"},
      f"need years {need_years}, 2025 rows {need_2025_rows}, "
      f"deaths years {death_years}", n=0)
check("H1 years 2026 / 2025",
      "<h1>People needing humanitarian aid in 2026, weighted by 2025 "
      "violence deaths</h1>" in html, n=2)
# v14: the nine sections in reading order. Heading numbers are weighed
# in their own sections' checks (single in section 2, fourteen in
# section 4, two in section 6); this check is order only.
_headings = ["The picture", "Why a spread, not a single number?",
             "What the picture says", "The fourteen crises, in numbers",
             "Food insecurity against need", "Two counts of deaths",
             "How need and deaths move together", "How this was built",
             "Limits"]
_hpos = [html.index(f"<h2>{h}</h2>") for h in _headings]
check("v14 nine sections in reading order (1 picture, 2 why a spread, "
      "3 what it says, 4 table, 5 IPC, 6 two counts, 7 coupling, "
      "8 built, 9 limits)",
      _hpos == sorted(_hpos)
      and html.index('<aside class="legend">') < sec2_start
      and sec4_start < ipc_start < comp_start < cpl_start
      < built_start < notes_start)
check("lede 'Fourteen crises' (word = count)",
      "Fourteen crises" in html and len(weighted["crises"]) == 14, n=1)
nt, wt = weighted["totals"]["need"], weighted["totals"]["weighted"]
check("lede need total 187.1M in 2026 (180.9–195.6M)",
      f"<b>{nt['p50']:.1f} million people in need</b>" in flat
      and f"in 2026 (P10&ndash;P90: {nt['p10']:.1f}&ndash;{nt['p90']:.1f}M)"
      in flat,
      n=4)  # 187.1, 2026, 180.9, 195.6
check("lede weighted total 238.6M (213.5–256.2M), deaths 2025",
      "sized by need weighted for 2025 violence deaths; the weighted "
      "total is" in flat
      and f"<b>{wt['p50']:.1f}M</b> ({wt['p10']:.1f}&ndash;{wt['p90']:.1f}M)"
      in flat,
      n=4)  # 2025, 238.6, 213.5, 256.2
check("lede closing years: need 2026, deaths 2025",
      "Need is for 2026, deaths for 2025." in flat, n=2)
check("lede claim: Sudan is the largest box",
      max(CRISES_DISPLAY, key=lambda c: by_name[c]["weighted"]["p50"])
      == "Sudan")
check("lede claim: Ukraine carries the highest violence weight",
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
                f'{fmt_int(c["deaths"]["p50"])} violence deaths in 2025 '
                f'(combined)')
    det_mid = (f'\u00d7{c["multiplier"]["p50"]:.2f} \u00b7 '
               f'{fmt_int(c["deaths"]["p50"])} violence deaths (combined)')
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
    # 7 live in the section-4 table only and are counted there. Of the 7 shown,
    # none is among the 5 in data.csv — all 7 are META-only.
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

section("PAGE sections 1-4 + 8 — legend key, why a spread, findings, "
        "table, how built")


def rng(d, unit=""):
    return (f'{d["p50"]:.1f}{unit} <span class="rg">'
            f'({d["p10"]:.1f}\u2013{d["p90"]:.1f})</span>')


def rng_int(d):
    return (f'{fmt_int(d["p50"])} <span class="rg">'
            f'({fmt_int(d["p10"])}\u2013{fmt_int(d["p90"])})</span>')


# --- section 1: the minimal legend key (v14; the table moved to
# section 4, the explainer to section 2, the formula to section 8) ---
sev_vals = [META[c][0] for c in CRISES_DISPLAY]
check("legend key: INFORM 0–10, all fourteen score 8.4–9.5; a spread "
      "exists (one)",
      "INFORM Severity Index, 0&ndash;10 (all fourteen score "
      "8.4&ndash;9.5, Very High)" in legendf
      and "the next section explains why there is one" in legendf
      and len(CRISES_DISPLAY) == 14
      and min(sev_vals) == 8.4 and max(sev_vals) == 9.5,
      "max severity 9.5 is META-literal only",
      n=6, unanchored=1)  # 0, 10, fourteen, 8.4, 9.5, one
check("legend ramp 8.0 / 10.0 (scale bounds)",
      "<span>8.0</span>" in legend and "<span>10.0</span>" in legend, n=2)
check("legend ramp claim 8.4–9.5 = min/max of META severities",
      "all fourteen crises score 8.4&ndash;9.5" in legend
      and min(sev_vals) == 8.4 and max(sev_vals) == 9.5,
      "min/max of the hand-carried META literal",
      n=3, unanchored=2)
csv_sev = {r["crisis"]: float(r["value"]) for r in csv_rows
           if r["figure"] == "INFORM Severity Index"}
for c in csv_sev:
    check(f"severity {c} {csv_sev[c]:.1f} in data.csv == META",
          META[c][0] == csv_sev[c])

# --- section 2: why a spread + definitions (the v13 legend explainer,
# trimmed, plus a definitions list; definitions before first use) ---
check("section 2 explainer: why a spread, not a single number — nobody "
      "counted everyone; estimate from surveys/assessments/judgement; "
      "deaths counted differently (one count / another), partial counts "
      "are floors; headline precision presentational (one planning "
      "figure); revisions/second counters show movement; median/P10/P90 "
      "defined plainly; narrow spread is not well-measured, a line "
      "means one figure exists",
      "<h2>Why a spread, not a single number?</h2>" in sec2
      and "Because nobody counted everyone" in sec2f
      and "People in need is an estimate, built from surveys, assessments "
      "and judgement in places where counting everyone is impossible"
      in sec2f
      and "deaths are counted differently by different organisations "
      "&mdash; organised violence in one count, broader political "
      "violence in another" in sec2f
      and "partial counts are floors, not totals" in sec2f
      and "agencies publish one planning figure; that precision is "
      "presentational" in sec2f
      and "When a figure is revised, or a second organisation counts, the "
      "gap between the figures shows how much the number can move"
      in sec2f
      and "a middle figure (the median) with lower and upper ends (P10 "
      "and P90) drawn around it, instead of pretending the middle is exact"
      in sec2f
      and "planning to the middle alone leaves the upper end uncovered"
      in sec2f
      and "A narrow spread is not proof a crisis is well measured, and a "
      "line is not certainty: a line means only one figure exists to draw"
      in sec2f, n=4)  # single, one count, one planning figure, one figure
check("section 2 definitions: PiN all-sector; IPC Phase 3+ food-only, "
      "the two counts can cross",
      "<b>People in need (PiN)</b> &mdash; OCHA&rsquo;s estimate of people "
      "needing humanitarian assistance of any kind" in sec2f
      and "An all-sector figure, not a food count" in sec2f
      and "<b>IPC Phase 3+</b> &mdash; a food-only count from a different "
      "system" in sec2f
      and "Not a subset of people in need; the two counts can cross"
      in sec2f
      and len(ipc["per_crisis"]) == 7, n=2)  # Phase 3, two
check("section 2 definitions: median/P10/P90, one trial in ten each side",
      "in the model, one trial in ten falls below P10 and one in ten "
      "above P90" in sec2f, n=4)  # one, ten, one, ten
check("section 2 definitions: multiplier/weighted need; combined deaths "
      "spanned across two counts, not one death toll, never disagreeing, "
      "floors written 'at least'",
      "<b>Multiplier, weighted need</b> &mdash; need scaled up by violence "
      "deaths" in sec2f
      and "<b>Combined deaths</b> &mdash; deaths spanned across two counts of "
      "different things: UCDP organised violence and ACLED political "
      "violence" in sec2f
      and "together they cover the full spectrum of violence that "
      "disrupts aid delivery; a riot can stop a food convoy as surely "
      "as a battle" in sec2f
      and "It is not a claim that the two counts estimate one death "
      "toll, and they are never described as disagreeing" in sec2f
      and "written as a floor: &ldquo;at least&rdquo;" in sec2f,
      n=3)  # two, two, one
check("section 2 definitions: cross-vintage across two years, four "
      "crises; coupling defined",
      "<b>Cross-vintage</b> &mdash; a need spread fitted across two "
      "years&rsquo; published figures" in sec2f
      and "not pure uncertainty about 2026 need. Four crises are fitted "
      "this way, deliberately and labelled" in sec2f
      and "<b>Coupling</b> &mdash; deaths and need drawn together in the "
      "simulation, so high-death trials tend to be high-need trials"
      in sec2f, n=3)  # two, 2026, Four
check("section 2 definitions: INFORM Severity 0–10, September 2026, "
      "colour only, not in the arithmetic",
      "<b>INFORM Severity</b> &mdash; ACAPS&rsquo;s 0&ndash;10 severity scale, "
      "September 2026. Colour only: it is not in the arithmetic" in sec2f
      and {r["year"] for r in csv_rows
           if r["figure"] == "INFORM Severity Index"} == {"2026"},
      n=3)  # 0, 10, 2026

# --- section 3: what the picture says (findings; the v11 "Using the
# spread" numbers live here now, each occurrence counted) ---
check("section 3 total is a spread: 187.1M across fourteen "
      "(180.9–195.6M), 238.6M weighted (213.5–256.2M); Sudan largest, "
      "Ukraine highest multiplier ×2.17",
      f"{nt['p50']:.1f} million people in need across the fourteen "
      f"crises (P10&ndash;P90 {nt['p10']:.1f}&ndash;{nt['p90']:.1f}M), "
      f"{wt['p50']:.1f}M weighted for violence deaths "
      f"({wt['p10']:.1f}&ndash;{wt['p90']:.1f}M)" in sec3f
      and "Sudan is by far the largest box; Ukraine carries the highest "
      "multiplier, &times;2.17 at the median" in sec3f
      and by_name["Ukraine"]["multiplier"]["p50"] == 2.17,
      n=8)  # 187.1, fourteen, 180.9, 195.6, 238.6, 213.5, 256.2, 2.17
_drc_ipc = ipc["per_crisis"]["DR Congo"]
check("section 3 DR Congo: IPC 26.5M exceeds need about 15M in 99.68% "
      "of trials; the two counts are not nested",
      f"IPC counts {_drc_ipc['ipc_point']:.1f}M food-insecure people "
      f"where OCHA&rsquo;s people-in-need figure is about "
      f"{_drc_ipc['pin_p50']:.0f}M" in sec3f
      and f"the food count is larger in "
      f"{100 * _drc_ipc['p_ipc_gt_pin']:.2f}% of trials" in sec3f
      and "The two counts are not nested; neither contains the other"
      in sec3f, n=4)  # 26.5, 15, 99.68, two
check("section 3 Sudan fog: at least 17,000 to 90,837, median 72,255 "
      "not a forecast; Myanmar fitted P90 10,727 under the at-least "
      "13,700 bound, plan to the bound",
      "It runs from at least 17,000 to 90,837 depending on the count; "
      "the fitted median (72,255) is the middle of that fog, not a "
      "forecast" in sec3f
      and ACLED["Sudan"]["value"] == 17000
      and csv_val("Sudan", "deaths organised violence high estimate")
      == ["90837"]
      and by_name["Sudan"]["deaths"]["p50"] == 72255
      and "The fitted P90 is 10,727 deaths; the published ACLED figure "
      "is at least 13,700" in sec3f
      and by_name["Myanmar"]["deaths"]["p90"] == 10727
      and ACLED["Myanmar"]["value"] == 13700
      and "plan to the bound" in sec3f, n=5)
check("section 3 Venezuela flat multiplier ~1.00, criminal homicide "
      "~6,884 not in the fit; one Haiti crossing in the fitted tail, "
      "3.73%; Gaza saturation, whole population 2.1M in both vintages",
      "Venezuela&rsquo;s combined multiplier is ~1.00 because the model "
      "counts organised and political violence only, while criminal "
      "homicide runs ~6,884 a year and is not in the fit at all" in sec3f
      and by_name["Venezuela"]["multiplier"]["p50"] == 1.0
      and csv_val("Venezuela",
                  "intentional homicides (comparability anchor)")
      == ["6884"]
      and "<b>One crossing lives only in a fitted tail.</b> In Haiti "
      "the IPC food count exceeds people in need in 3.73% of trials"
      in sec3f
      and ipc["per_crisis"]["Haiti"]["p_ipc_gt_pin"] == 0.0373
      and "neither published need figure crosses the IPC count" in sec3f
      and "Gaza itself is already counted at its whole population, "
      "2.1M, in both vintages &mdash; the spread does not measure "
      "uncertainty about Gaza" in sec3f,
      n=5)  # 1.00, 6,884, one, 3.73, 2.1
check("section 3 using the spread: P90 under a lower bound is a floor; "
      "a single line means one figure exists, not certainty",
      "A P90 that sits under a published lower bound is a floor, not a "
      "worst case" in sec3f
      and "Where a figure is a single line, that means one figure "
      "exists to draw &mdash; not that it is certain" in sec3f,
      n=2)  # single, one

# --- section 4: the fourteen crises in numbers (table + drivers) ---
check("section 4 intro: fourteen heading; ACLED deaths a single "
      "published figure, class key in 'Two counts of deaths'; "
      "ACLED-weighted a median only (a single figure has no P10/P90); "
      "four cross-vintage spreads labelled in driver rows; Ukraine a "
      "single published figure",
      "<h2>The fourteen crises, in numbers</h2>" in sec4
      and "except the ACLED deaths column, a single published figure "
      "per crisis with its coverage class as a superscript (the class "
      "key is in &ldquo;Two counts of deaths&rdquo;)" in sec4f
      and "the ACLED-weighted column, a median only: a single figure "
      "has no P10/P90, so none is shown" in sec4f
      and "Deaths are the combined violence-deaths distribution except "
      "where a column says otherwise" in sec4f
      and "Four need spreads are cross-vintage &mdash; Syria&rsquo;s, "
      "Haiti&rsquo;s, Gaza &amp; OPT&rsquo;s and Afghanistan&rsquo;s, "
      "each labelled in its driver row" in sec4f
      and "Ukraine&rsquo;s need is a single published figure" in sec4f,
      n=6)  # fourteen, single, Two, single, Four, single
check("section 4 Syria driver row labels the spread cross-vintage "
      "(15.6M HNRP 2026 to 16.5M 2025 figure in GHO 2026)",
      "need spread is cross-vintage \u2014 15.6M (HNRP 2026) to 16.5M "
      "(2025 figure carried into GHO 2026)" in sec4f, n=5)
check("section 4 Haiti driver row labels the spread cross-vintage "
      "(6.0M HNRP 2025 to 6.4M HNRP 2026, measured deterioration)",
      "need spread is cross-vintage \u2014 6.0M (HNRP 2025) to 6.4M "
      "(HNRP 2026), a year of measured deterioration" in sec4f, n=4)
check("section 4 Gaza & OPT driver row labels the spread cross-vintage "
      "(3.3M Flash Appeal 2025 to 3.6M 2026, West Bank reassessment, "
      "Gaza whole population 2.1M in both)",
      "need spread is cross-vintage \u2014 3.3M (Flash Appeal 2025) to "
      "3.6M (Flash Appeal 2026), the step a West Bank reassessment while "
      "Gaza sits at its whole population, 2.1M, in both" in sec4f, n=5)
check("section 4 Afghanistan driver row labels the spread cross-vintage "
      "(21.9M HNRP 2026 sharpened scope to 22.9M HNRP 2025 broader)",
      "need spread is cross-vintage \u2014 21.9M (HNRP 2026, sharpened "
      "shock-based scope) to 22.9M (HNRP 2025, broader scope)" in sec4f,
      n=4)
check("section 4 Ukraine driver row: single figure, 2025 not fitted, "
      "step mostly redefinition",
      "need is a single figure \u2014 the 2025 figure is not fitted, as "
      "the step is mostly redefinition" in sec4f, n=2)

# --- section 8: how this was built (formula, severity, distributions,
# rho/totals, cross-vintage full statement, version note) ---
check("section 8 formula: weighted area = need × (1 + deaths ÷ 78,350); "
      "78,350 is Ukraine's 2025 ACLED toll and P05 anchor; no longer a "
      "1.00–2.00 scale, Ukraine median multiplier 2.17, P90 2.65; "
      "display choice; ACLED-weighted counterfactual, same denominator "
      "and formula, rescales need without changing shape",
      "Weighted area = need &times; (1 + deaths &divide; 78,350)"
      in builtf
      and built.count("78,350") == 2
      and spec["max_deaths"] == 78350
      and "78,350 is Ukraine&rsquo;s 2025 toll as counted by ACLED"
      in builtf
      and "It is also Ukraine&rsquo;s P05 anchor in the combined deaths "
      "fit" in builtf
      and spec_by_name["Ukraine"]["deaths_quantiles"][0] == [0.05, 78350]
      and "It is no longer a 1.00&ndash;2.00 scale: Ukraine&rsquo;s "
      "median multiplier is 2.17, its P90 2.65" in builtf
      and by_name["Ukraine"]["multiplier"]["p50"] == 2.17
      and by_name["Ukraine"]["multiplier"]["p90"] == 2.65
      and "The weighting is a display choice, not a severity score"
      in builtf
      and "The ACLED-weighted column in the table uses the same "
      "denominator and formula, with the ACLED figure alone in place of "
      "the combined distribution &mdash; a counterfactual weighting, "
      "not a second model &mdash; so it rescales the need figure "
      "without changing its shape" in builtf,
      "v1 scale bounds 1.00/2.00 are a hand-carried literal; no data "
      "file states them",
      n=8, unanchored=2)  # 1, 78,350, 78,350, 2025, 1.00, 2.00, 2.17, 2.65
check("section 8 severity is colour, not arithmetic: ACAPS September "
      "2026, 0–10, all fourteen score 8.4–9.5; Gaza Palestine roll-up "
      "8.4, Gaza-specific score not isolated",
      "INFORM Severity (ACAPS, September 2026, 0&ndash;10) colours the "
      "boxes and nothing more: all fourteen crises score "
      "8.4&ndash;9.5, Very High" in builtf
      and "Gaza uses the Palestine country roll-up (8.4); the "
      "Gaza-specific September score could not be isolated from the "
      "ACAPS archive" in builtf
      and csv_sev["Gaza & OPT"] == 8.4
      and min(sev_vals) == 8.4 and max(sev_vals) == 9.5,
      "max severity 9.5 is META-literal only",
      n=7, unanchored=1)  # 2026, 0, 10, fourteen, 8.4, 9.5, 8.4
check("section 8 distributions fitted and sampled 10,000 times, seed "
      "1956; smoothed three-term metalogs, monotone-constrained; "
      "Myanmar fitted P90 10,727 between UCDP high 3,322 and IISS "
      "16,927, below the at-least-13,700 bound; need a range where "
      "more than one figure is published",
      "then sampled 10,000 times with the sipkit kernel (HDR PRNG seed "
      "1956)" in builtf
      and slurp["PM_Trials"] == 10000 and spec["seed"] == 1956
      and "The fits are smoothed three-term metalogs, "
      "monotone-constrained" in builtf
      and "3-term" in spec["fits"]["method"]
      and "Myanmar, whose fitted P90 deaths (10,727) sit between "
      "UCDP&rsquo;s high (3,322) and the IISS figure (16,927), and "
      "below the ACLED lower bound of at least 13,700" in builtf
      and by_name["Myanmar"]["deaths"]["p90"] == 10727
      and csv_val("Myanmar", "deaths organised violence high estimate")
      == ["3322"]
      and spec_by_name["Myanmar"]["deaths_quantiles"][3][1] == 16927
      and ACLED["Myanmar"]["value"] == 13700
      and "Need is a range where agencies publish more than one figure:"
      in builtf,
      n=8)  # 10,000, 1956, three, 10,727, 3,322, 16,927, 13,700, one
# Need ranges are hand-typed literals in the builder (note Chad "4.0",
# not :g "4"); the mc-spec stated points are checked alongside. The
# four cross-vintage ranges are not listed here in v14 — their values
# are in the cross-vintage paragraph below.
_built_disp = {"Myanmar": "16.2–21.9", "Yemen": "22.3–23.1",
               "DR Congo": "14.9–18.5", "Sudan": "30.4–33.7",
               "Chad": "4.0–4.5", "Colombia": "6.9–8.1",
               "Burkina Faso": "4.4–4.5", "South Sudan": "9.9–10.7",
               "Venezuela": "7.9–18.2"}
for _name, _lo, _hi in (("Myanmar", 16.2, 21.9), ("Yemen", 22.3, 23.1),
                        ("DR Congo", 14.9, 18.5), ("Sudan", 30.4, 33.7),
                        ("Chad", 4.0, 4.5), ("Colombia", 6.9, 8.1),
                        ("Burkina Faso", 4.4, 4.5),
                        ("South Sudan", 9.9, 10.7),
                        ("Venezuela", 7.9, 18.2)):
    _q = spec_by_name[_name]["need_quantiles"]
    check(f"section 8 need range {_name} {_built_disp[_name]}M "
          f"(stated mc-spec points)",
          f"{_html.escape(_name)} "
          f"{_built_disp[_name].replace('–', '&ndash;')}M" in builtf
          and _q[0][1] == _lo and _q[2][1] == _hi
          and _q[0][0] == 0.1 and _q[2][0] == 0.9, n=2)
check("section 8 rho 0.5 judgement call labelled with the sweep: "
      "2-in-3 same-side assertion; sweeping rho 0 to 0.9 moves "
      "weighted median 237.4M -> 239.3M, P90 254.2M -> 258.0M, no "
      "finding changes; cross-crisis independence named; boxes sum "
      "234.3M, joint weighted median 238.6M",
      "correlated in the simulation (rho&nbsp;=&nbsp;0.5)" in builtf
      and "No source estimates that correlation. Rho&nbsp;=&nbsp;0.5 "
      "is a judgement call &mdash; it asserts roughly a 2-in-3 chance "
      "that need and deaths fall on the same side of their medians" in builtf
      and abs((0.5 + math.asin(0.5) / math.pi) - 2 / 3) < 1e-12
      and spec["rho"] == 0.5
      and "Sweeping rho from 0 to 0.9 moves the weighted "
      "total&rsquo;s median from "
      f"{_rho_arms[0.0]['weighted_total']['p50']:.1f}M to "
      f"{_rho_arms[0.9]['weighted_total']['p50']:.1f}M and its P90 from "
      f"{_rho_arms[0.0]['weighted_total']['p90']:.1f}M to "
      f"{_rho_arms[0.9]['weighted_total']['p90']:.1f}M; no finding on "
      "this page changes" in builtf
      and "Crises are also drawn independently of each other, a second "
      "unexamined assumption" in builtf
      and f"the boxes sum to "
      f"{_rho_arms[0.5]['sum_of_box_medians']:.1f}M at their medians"
      in builtf
      and f"{sum(by_name[c]['weighted']['p50'] for c in CRISES_DISPLAY):.1f}"
      == "234.3"
      and "the joint weighted total&rsquo;s median is 238.6M" in builtf
      and wt["p50"] == 238.55,
      n=12)  # 0.5, 0.5, 2, 3, 0, 0.9, 237.4, 239.3, 254.2, 258.0, 234.3, 238.6
check("section 8 four cross-vintage spreads full statement: Syria "
      "15.6M HNRP 2026 (2 April 2026) to 16.5M 2025 placeholder, "
      "median ~16.4M on the older figure; Haiti 6.4M/6.0M measured "
      "deterioration; Gaza & OPT 3.3M/3.6M West Bank reassessment, "
      "Gaza whole population 2.1M in both, spread does not measure "
      "uncertainty about Gaza; Afghanistan 21.9M sharpened scope / "
      "22.9M broader, median on older count; Ukraine sole single "
      "figure 10.8M, 2025 12.7M not fitted, -14.6% rescoping, "
      "severity 3/2, does not signal improvement, ~17% median, no "
      "other spread invented",
      "Four need spreads are cross-vintage" in builtf
      and "each fitted to two vintages, deliberately relaxing the "
      "same-vintage rule" in builtf
      and "each spread reads partly as change over time or redefinition, "
      "not pure uncertainty about 2026 need" in builtf
      and "Syria&rsquo;s is fitted to 15.6M at P10 and 16.5M at P50/P90"
      in builtf
      and "15.6M is OCHA&rsquo;s HNRP 2026 estimate (2 April 2026), the "
      "first actual 2026 figure" in builtf
      and "16.5M is the 2025 planning figure carried into GHO 2026 as a "
      "placeholder while the 2026 plan was unfinished" in builtf
      and "fitted median (~16.4M) sits on the older, higher figure, above "
      "OCHA&rsquo;s current 2026 estimate" in builtf
      and "Haiti&rsquo;s need spread is cross-vintage: 6.4M is the 2026 "
      "HNRP estimate, 6.0M the 2025 figure; the spread spans a year of "
      "measured deterioration, not uncertainty about the 2026 count alone"
      in builtf
      and "Gaza &amp; OPT&rsquo;s need spread is cross-vintage: 3.6M is "
      "the 2026 Flash Appeal figure, 3.3M the 2025 figure; the whole step "
      "is a West Bank reassessment (1.2M&nbsp;&rarr;&nbsp;1.52M) while Gaza "
      "sits at its whole population, 2.1M, in both &mdash; the spread does "
      "not measure uncertainty about Gaza" in builtf
      and "Afghanistan&rsquo;s need spread is cross-vintage: 21.9M is the "
      "2026 HNRP estimate under a sharpened, shock-based scope, 22.9M the "
      "2025 figure under the broader scope; the median sits on the older, "
      "broader count" in builtf
      and "Ukraine is the only crisis whose need is a single published "
      "figure, at 10.8M: its 2025 figure was 12.7M, but the "
      "&minus;14.6% step is mostly rescoping" in builtf
      and "the count now starts at severity 3, dropping severity 2, and "
      "OCHA says the decrease does not signal an improvement" in builtf
      and "fitting the pair would put the median about 17% above the "
      "current estimate, on a superseded definition" in builtf
      and "no other spread was invented" in builtf
      and spec_by_name["Syria"]["need_quantiles"]
      == [[0.1, 15.6], [0.5, 16.5], [0.9, 16.5]]
      and spec_by_name["Haiti"]["need_quantiles"]
      == [[0.1, 6.0], [0.5, 6.4], [0.9, 6.4]]
      and spec_by_name["Gaza & OPT"]["need_quantiles"]
      == [[0.1, 3.3], [0.5, 3.6], [0.9, 3.6]]
      and spec_by_name["Afghanistan"]["need_quantiles"]
      == [[0.1, 21.9], [0.5, 22.9], [0.9, 22.9]]
      and spec_by_name["Ukraine"].get("need_point") == 10.8, n=40)
check("section 8 version note: history in git, current notes in "
      "methodology.md; distributions replaced single averages; "
      "three need fits corrected; v14 restructures, no number moves; "
      "v15 labels rho with its sweep, no model number moves",
      "the full history is in this repository's git history, and "
      "the current method notes are in <i>methodology.md</i>"
      in builtf
      and "distributions replaced single averages" in builtf
      and "three need fits were corrected to their sources" in builtf
      and "Three need figures move" in _meth
      and "v14 restructures the page into reading order; no number "
      "moves. v15 labels rho with its sensitivity sweep; no model "
      "number moves" in builtf, n=2)  # single, three (version tokens excluded)

# Section 4 table rows, in display order, exact strings.
# Two ACLED columns — "ACLED deaths 2025" (value + class superscript;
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


check("section 4 table headers: Deaths 2025 (combined), Combined ×, "
      "Combined-weighted, ACLED deaths 2025, ACLED-weighted",
      '<th class="num">Deaths 2025 (combined)</th>' in sec4
      and '<th class="num">Combined &times;</th>' in sec4
      and '<th class="num">Combined-weighted</th>' in sec4
      and '<th class="num">ACLED deaths 2025</th>' in sec4
      and '<th class="num">ACLED-weighted</th>' in sec4)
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
    check(f"section 4 table row {name}",
          row in sec4, "13 numbers (need 3, deaths 3, × 3, weighted 3, "
          f"sev 1{'; sev unanchored' if un else ''}) + {n_acled} ACLED "
          f"(deaths + weighted)",
          n=13 + n_acled, unanchored=un)
    positions.append(sec4.index(row) if row in sec4 else -1)
    drow = (f'<tr class="driver"><td colspan="8">'
            f'{_html.escape(drv)}</td></tr>')
    check(f"section 4 driver {name} (hand-carried literal)",
          drow in sec4,
          "driver strings exist nowhere else in the repo",
          unanchored=0)
    if drow in sec4:
        UNANCHORED.append((f"driver {name}",
                           "page matches the META literal; no upstream"))
check("section 4 table rows in weighted-P50 descending order",
      positions == sorted(positions) and all(p >= 0 for p in positions))

section("PAGE coupling (section 7) — intro, panels, Spearman, "
        "conditional")
per = coupling["per_crisis"]
coupled = coupling["coupled_crises"]
degen = coupling["degenerate"]
need_point = [c for c in ("Ukraine",)
              if degen[c]["kind"] == "need-point"]
both_points = [c for c in ("Venezuela",)
               if degen.get(c, {}).get("kind") == "both-points"]
deaths_point = [c for c in ("Venezuela",)
                if degen.get(c, {}).get("kind") == "deaths-point"]
# v14 intro: the changelog sentences (v2/v8/v10/v12/v13 Spearman
# history) are deleted; what remains is the modelling choice, the
# Spearman definition, thirteen coupled / Ukraine single figure, four
# cross-vintage spreads, and the 10,000 stored trials.
check("coupling intro rho 0.5 judgement call; Spearman defined "
      "(0 independent, 1 lockstep; rho 0.5 implies about 0.48)",
      "a Gaussian copula at rho&nbsp;=&nbsp;0.5, a judgement call no "
      "source estimates" in cplf
      and spec["rho"] == 0.5
      and "<b>Spearman</b> correlation, used throughout, is a rank "
      "correlation: 0 means deaths and need ranks move independently, "
      "1 means they move in lockstep; rho&nbsp;=&nbsp;0.5 implies a "
      "Spearman of about 0.48" in cplf
      and f"{6 / math.pi * math.asin(0.25):.2f}" == "0.48",
      n=5)  # 0.5, 0, 1, 0.5, 0.48
check("coupling intro thirteen coupled, Ukraine alone not (single "
      "published figure); four cross-vintage spreads (Gaza saturation), "
      "labelled in the fourteen-crises table",
      "Thirteen crises are coupled; Ukraine alone is not, because its "
      "need is a single published figure" in cplf
      and len(coupled) == 13 and need_point == ["Ukraine"]
      and "Four need spreads are cross-vintage &mdash; Syria&rsquo;s, "
      "Haiti&rsquo;s, Gaza &amp; OPT&rsquo;s (a West Bank reassessment; "
      "Gaza saturated at its whole population in both vintages, so the "
      "spread does not measure uncertainty about Gaza) and "
      "Afghanistan&rsquo;s &mdash; each labelled in the table in "
      "&ldquo;The fourteen crises, in numbers&rdquo;" in cplf,
      n=4)  # Thirteen, single, Four, fourteen
check("coupling intro 10,000 stored trials (SLURP)",
      "10,000 stored trials" in cplf and slurp["PM_Trials"] == 10000
      and "humanitarian-needs.slurp.json" in cpl, n=1)
check("scatter intro every 20th trial, 500 of 10,000",
      "Each panel shows every 20th trial" in cplf
      and "500 of the 10,000 per crisis, as stored" in cplf
      and coupling["scatter_stride"] == 20
      and all(len(coupling["scatter"][c]["deaths"]) == 500
              for c in CRISES_COUPLING), n=3)
check("scatter intro one horizontal line (Ukraine, single figure); "
      "every other panel a cloud, no point in both dimensions, no "
      "point-valued deaths, no vertical lines",
      "The one horizontal line is Ukraine, whose need is a single "
      "figure while its deaths vary" in cplf
      and len(need_point) == 1
      and "Every other panel is a cloud: no crisis is a point in both "
      "dimensions, and none has point-valued deaths, so there are no "
      "vertical lines" in cplf
      and both_points == [] and len(deaths_point) == 0,
      n=2)  # one, single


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
check("panel order: 13 coupled, 1 need-point",
      panel_order == [_html.escape(c) for c in
                      coupled + need_point + deaths_point]
      and len(coupled) == 13 and len(need_point) == 1
      and deaths_point == [])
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
      f"1640 — inventory §10)")
# v10: Venezuela is a normal coupled row — its Q1/Q4 cut-offs are real
# (sampled deaths quartiles ~7 / ~70) and its gradient is the steepest on
# the page. The generic conditional-row loop below checks the exact row;
# here only the gradient claim is checked.
_ven_cond = per["Venezuela"]["need_given_deaths_quartile"]
check("Venezuela conditional row: steepest gradient, Q1 10.20 → Q4 14.94M",
      abs(_ven_cond["Q4"]["p50"] - _ven_cond["Q1"]["p50"] - 4.74) < 0.01
      and abs(_ven_cond["Q1"]["p50"] - 10.20) < 0.005
      and abs(_ven_cond["Q4"]["p50"] - 14.94) < 0.005
      and max(per[c]["need_given_deaths_quartile"]["Q4"]["p50"]
              - per[c]["need_given_deaths_quartile"]["Q1"]["p50"]
              for c in coupled) ==
      _ven_cond["Q4"]["p50"] - _ven_cond["Q1"]["p50"], n=2)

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
check("Spearman prose: one degenerate crisis (Ukraine)",
      "One crisis is shown in degenerate form: Ukraine has a "
      "point-valued need" in flat
      and "No correlation is computed for Ukraine" in flat
      and len(degen) == 1, n=1)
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
check("Spearman table mean 0.4820 (13 coupled)",
      f"<b>{coupling['spearman_mean']:.4f}</b>" in cpl
      and "Mean, 13 coupled crises" in cpl
      and abs(coupling["spearman_mean"] - 0.4820) < 0.00005, n=2)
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
check("coupling method note: 6/pi arcsin(0.25) = 0.4826, rho 0.5, 10,000, "
      "coupling.json; Venezuela far tail stated",
      "6/&pi;&nbsp;&middot;&nbsp;arcsin(0.25)&nbsp;=&nbsp;0.4826" in cpl
      and "rho&nbsp;=&nbsp;0.5" in cpl
      and "computed from all 10,000 trials" in flat
      and "coupling.json" in cpl
      and "Venezuela&rsquo;s panel spans its fitted range, so its far tail "
      "(sampled max 1,303,805 deaths) stretches its axis far past the "
      "visible mass of the cloud" in flat
      and fmt_int(per["Venezuela"]["deaths_range"][1]) == "1,303,805", n=6)
check("coupling end paragraph: Ukraine flat (single need figure, "
      "identical cells are the finding); the four cross-vintage rows "
      "rise across change/redefinition ranges (Syria/Afghanistan top "
      "ends older figures, Gaza West Bank reassessment); 'Two counts "
      "of deaths' is the record of the two source counts",
      "Ukraine&rsquo;s row stays flat: with a single need figure there "
      "is nothing to correlate, and the identical cells are the "
      "finding, not a formatting accident" in cplf
      and "The four cross-vintage rows rise across ranges that read "
      "partly as change over time or redefinition &mdash; Syria&rsquo;s "
      "and Afghanistan&rsquo;s top ends are older figures, not current "
      "estimates; Gaza &amp; OPT&rsquo;s rise is a West Bank "
      "reassessment, not uncertainty about Gaza" in cplf
      and "&ldquo;Two counts of deaths&rdquo;, above, is the record of "
      "the two source counts the combined deaths distribution spans"
      in cplf,
      n=4)  # single, four, Two, two

section("PAGE comparison (section 6) — 'Two counts of deaths'")
check("comparison section sits between the IPC gap and the coupling "
      "(v14 reading order); heading 'Two counts of deaths'",
      ipc_start < comp_start < cpl_start
      and comp_sec.startswith('<section class="coupling acled-comp">')
      and "<h2>Two counts of deaths</h2>" in comp_sec, n=1)  # Two
check("comparison intro: two source figures against the combined fit; "
      "span across two definitions, never disagreement; no ACLED total",
      "The chart below shows the two source figures against the combined "
      "fit they went into" in compf
      and "each bucket with a 25-death-per-year threshold" in compf
      and "one fatality estimate per event, and publishes no low/high "
      "range" in compf
      and "These figures do not share a window, a scope, or a vintage"
      in compf
      and "the combined deaths distribution on the rest of this page is a "
      "span across two different definitions of violence deaths, not an "
      "estimate of one quantity" in compf
      and "The two counts are never described as disagreeing" in compf
      and "This section is the record of the difference the combination "
      "spans" in compf
      and "not so they can be summed, averaged, or ranked as one series"
      in compf
      and "There is no ACLED total across crises on this page" in compf,
      n=7)
check("comparison chart subhead: grey bar combined P10–P90, marker ACLED, "
      "gaps labelled never zero, South Sudan plotted",
      "The grey bar is the combined fitted distribution (P10&ndash;P90, "
      "median tick); the marker is the single ACLED published figure, "
      "with its coverage class beside it" in compf
      and "Marker forms: solid diamond, full-year three event types"
      in compf
      and "triangle, a shifted 12-month window" in compf
      and "Colombia and Haiti have no published ACLED 2025 figure and are "
      "shown as a labelled gap, never as zero" in compf
      and "South Sudan&rsquo;s Q2-only figure is plotted as a lower-bound "
      "marker: it is the combined fit&rsquo;s P90" in compf, n=4)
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
check("comparison chart axis label (combined bar, ACLED marker, log scale)",
      "deaths \u2014 log scale (grey bar: combined fitted P10\u2013P90, "
      "tick: median; marker: ACLED figure)" in _comp_chart)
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
      '<th class="num">Deaths, violence (UCDP + ACLED, combined), fitted '
      'P10 / median / P90</th>' in comp_sec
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
check("comparison method note: combined first column (weighted.json), "
      "counterfactual ACLED-weighted, floors 'at least', Myanmar P90 below "
      "its bound, South Sudan fitted P90 just under 927",
      "The first column is the combined fitted deaths distribution from "
      "<i>weighted.json</i> (the same numbers the table in "
      "&ldquo;The fourteen crises, in numbers&rdquo; shows)" in compf
      and "The ACLED multiplier is 1&nbsp;+&nbsp;(ACLED figure&nbsp;"
      "&divide;&nbsp;78,350)" in compf
      and "a point has no P10/P90 and no core/frame" in compf
      and "It is a counterfactual weighting: what the weighted need would "
      "be if the ACLED figure alone were used, not a second model" in compf
      and "South Sudan&rsquo;s Q2-only 927, which is the combined "
      "fit&rsquo;s P90 and is plotted as a lower-bound marker above"
      in compf
      and "Syria&rsquo;s P90 is at least 7,692" in compf
      and "Myanmar&rsquo;s at least 13,700" in compf
      and "Venezuela&rsquo;s at least 239" in compf
      and "South Sudan&rsquo;s at least 927" in compf
      and "Sudan&rsquo;s P10 at least 17,000" in compf
      and "Myanmar&rsquo;s fitted P90 (11,044 analytically; 10,727 in the "
      "sampled trials shown here) sits below its bound of 13,700" in compf
      and "the fit understates the bound by 19%" in compf
      and "South Sudan&rsquo;s fitted P90 (923 sampled) sits just under "
      "its bound of 927" in compf
      and "The full source for every ACLED figure is in "
      "<i>acled-deaths-source.json</i>, verified against "
      "<i>acled-provenance.md</i>" in compf, n=15)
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

section("PAGE IPC gap (section 5) — table, chart, prose")
check("IPC intro: two different counts defined (PiN all-sector, IPC "
      "Phase 3+ food-only, not a subset); DR Congo IPC exceeds PiN in "
      "99.68% of trials; each IPC count a single published figure, gap "
      "subtracted trial by trial, never a difference of two medians, "
      "nothing collapsed to a single number; seven crises with both "
      "counts",
      "<h2>Food insecurity against need</h2>" in ipc_sec
      and "Two different counts" in ipcf
      and "<b>People in need (PiN)</b> is OCHA&rsquo;s estimate of "
      "people "
      "needing humanitarian assistance of any kind" in ipcf
      and "<b>IPC Phase 3+</b> is a food-only count from a different "
      "measurement system" in ipcf
      and "The food count is not a subset of people in need by "
      "construction" in ipcf
      and f"in DR Congo it is the larger number, exceeding PiN in "
      f"{100 * ipc['per_crisis']['DR Congo']['p_ipc_gt_pin']:.2f}% "
      f"of trials" in ipcf
      and ipc["per_crisis"]["DR Congo"]["p_ipc_gt_pin"] == 0.9968
      and "This section carries each IPC count as a single published "
      "figure, as published, alongside the PiN trials and subtracts "
      "them trial by trial" in ipcf
      and "Nothing is collapsed to a single number: the gap is never a "
      "difference of two medians" in ipcf
      and "Seven crises have both counts on matching geographies"
      in ipcf and len(ipc["per_crisis"]) == 7,
      n=7)  # Two, Phase 3, 99.68, single, single, two, Seven
# IPC provenance is vendored in-repo (ipc-provenance.md, transcribed from
# need-sources-dig.md) — the 7 IPC points, midpoint flags and no-gap figures
# must match ipc-gap.json exactly. This retires the VINTAGE warning that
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
check("IPC table order is gap-median descending (Afghanistan passes "
      "Yemen in v13: 5.40 > 4.92, median on the older count)",
      order_ipc == ["Sudan", "Afghanistan", "Yemen", "Myanmar",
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
check("summed gap median vs sum of medians (+0.33M, 19.54M)",
      f"{sg['median_minus_sum_of_medians']:.2f}M above the sum" in ipc_sec
      and f"({sg['sum_of_medians']:.2f}M)" in ipc_sec, n=2)
check("summed gap spans (16.63–25.76 vs 13.16–29.55)",
      f"({sg['p10']:.2f}&ndash;{sg['p90']:.2f}M)" in ipc_sec
      and f"({sg['sum_of_p10s']:.2f}&ndash;{sg['sum_of_p90s']:.2f}M)"
      in ipc_sec, n=4)
corr = ipc["checks"]["cross_crisis_need_corr"]
check("summed gap cross-crisis correlation -0.016 to 0.027",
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
check("Yemen heading: no crossing (0.00%, no trial in 10,000 below "
      "the 18.1M IPC point)",
      "Yemen: no crossing</h3>" in ipc_sec
      and f"P(IPC&nbsp;&gt;&nbsp;PiN) is {100 * yem['p_ipc_gt_pin']:.2f}%: "
      f"no trial in 10,000 has PiN below the {yem['ipc_point']:.1f}M "
      f"IPC point" in ipcf
      and yem_count == 0, n=3)  # 0.00, 10,000, 18.1
check("Yemen gap median +4.92, P10 +4.21, P90 +5.07",
      f"The gap median is {sgn2(yem['gap_p50'])}M" in ipcf
      and f"P10 {sgn2(yem['gap_p10'])}M" in ipcf
      and f"P90 {sgn2(yem['gap_p90'])}M" in ipcf, n=3)
check("Yemen need spread is the 2026-only 22.3–23.1M; sampled range "
      "20.06–23.32M entirely above the IPC point",
      "Yemen&rsquo;s need spread is the 2026-only 22.3&ndash;23.1M; "
      "the sampled need range is" in ipcf
      and f"{yem['pin_min']:.2f}&ndash;{yem['pin_max']:.2f}M, entirely "
      f"above the IPC point" in ipcf
      and spec_by_name["Yemen"]["need_quantiles"]
      == [[0.1, 22.3], [0.5, 23.1], [0.9, 23.1]],
      n=5)  # 2026, 22.3, 23.1, 20.06, 23.32
for nm, key in (("Sudan", "Sudan"), ("Myanmar", "Myanmar"),
                ("South Sudan", "South Sudan")):
    r = ipc["per_crisis"][key]
    check(f"everywhere-else {nm} {sgn2(r['gap_p50'])}M at the median",
          f"{_html.escape(nm)} {sgn2(r['gap_p50'])}M" in ipcf, n=1)
_hai = ipc["per_crisis"]["Haiti"]
check("IPC Haiti crossing in the tail: gap +0.54 (P10 +0.19, P90 +0.61), "
      "P(IPC>PiN) 3.73%, neither stated figure crosses (6.0/6.4 above "
      "5.82), sampled PiN min 4.95M in the fitted tail",
      "Haiti: a crossing appears, in the tail" in ipcf
      and f"Haiti&rsquo;s gap median is {sgn2(_hai['gap_p50'])}M" in ipcf
      and f"P10 {sgn2(_hai['gap_p10'])}M, P90 {sgn2(_hai['gap_p90'])}M"
      in ipcf
      and f"P(IPC&nbsp;&gt;&nbsp;PiN) is "
      f"{100 * _hai['p_ipc_gt_pin']:.2f}%" in ipcf
      and _hai["p_ipc_gt_pin"] == 0.0373
      and "neither stated figure crosses" in ipcf
      and "the 2025 figure (6.0M) and the 2026 estimate (6.4M) both sit "
      "above the IPC point" in ipcf
      and "The crossing lives in the fitted lower tail below P10" in ipcf
      and f"sampled PiN runs down to {_hai['pin_min']:.2f}M" in ipcf
      and "not a claim that either vintage puts food insecurity above need"
      in ipcf, n=10)
_afg = ipc["per_crisis"]["Afghanistan"]
check("IPC Afghanistan wide gap, median on the older count: +5.40 "
      "(P10 +4.52, P90 +5.58); median sits on 22.9M (2025) rather than "
      "21.9M, cross-vintage; P(IPC>PiN) 0.00%, sampled min above IPC",
      "Afghanistan: a wide gap, median on the older count" in ipcf
      and f"Afghanistan&rsquo;s gap is {sgn2(_afg['gap_p50'])}M at the "
      "median" in ipcf
      and f"P10 {sgn2(_afg['gap_p10'])}M, P90 {sgn2(_afg['gap_p90'])}M"
      in ipcf
      and "the need median sits on the older, broader count (22.9M, "
      "the 2025 figure) rather than the current 21.9M estimate under "
      "the sharpened scope &mdash; Afghanistan&rsquo;s need spread is "
      "cross-vintage" in ipcf
      and f"P(IPC&nbsp;&gt;&nbsp;PiN) is "
      f"{100 * _afg['p_ipc_gt_pin']:.2f}%" in ipcf
      and f"sampled PiN minimum ({_afg['pin_min']:.2f}M" in ipcf
      and f"above the {_afg['ipc_point']:.1f}M IPC count" in ipcf, n=9)
check("Myanmar gap widest at the top, scope tail: P90 +8.93M",
      f"Myanmar&rsquo;s gap is widest at the top, with its scope tail: "
      f"P90 {sgn2(ipc['per_crisis']['Myanmar']['gap_p90'])}M" in ipcf,
      n=1)
check("Sudan margin thinnest: need minimum 19.54M vs IPC 19.5M, a "
      "0.04M margin, no trial crosses",
      "Sudan&rsquo;s margin is the thinnest: its sampled need minimum "
      "is" in ipcf
      and f"{sud['pin_min']:.2f}M against the "
      f"{sud['ipc_point']:.1f}M IPC point" in ipcf
      and "a 0.04M margin &mdash; so no trial crosses" in ipcf
      and sud_count == 0, n=3)
# no-gap paragraph
ng_gaza = ipc["no_gap"]["Gaza & OPT"]
check("no-gap Gaza IPC 1.4M, Jul–Dec 2026, OPT-wide PiN cross-vintage "
      "spread 3.3–3.6M, Gaza saturation sentence",
      f"Gaza&rsquo;s IPC count is {ng_gaza['ipc_point']:.1f}M" in ipc_sec
      and "July&ndash;December 2026" in ipc_sec
      and "model&rsquo;s people-in-need figure is OPT-wide, a "
      "cross-vintage spread of 3.3&ndash;3.6M" in flat
      and "the step a West Bank reassessment while Gaza sits at its whole "
      "population, 2.1M, in both vintages &mdash; the spread does not "
      "measure uncertainty about Gaza" in flat
      and "a &ldquo;gap&rdquo; would mix geographies, so Gaza is "
      "reported, not computed" in flat
      and by_name["Gaza & OPT"]["need"]["p50"] == 3.57, n=6)
check("no-gap Venezuela 3.0–3.49M is not IPC (dig figure)",
      "3.0&ndash;3.49M figure in the dig is food assistance" in flat
      and "3.0\u20133.49M" in ipc["no_gap"]["Venezuela"]["source"],
      "figure lives only in the dig / the JSON no_gap source string",
      n=2, unanchored=2)
# IPC method note
check("IPC method note: a single published figure has no trials to "
      "correlate; rho 0.5",
      "a single published figure has no trials to correlate, so the "
      "gap&rsquo;s distribution is the PiN distribution shifted by a "
      "constant" in ipcf
      and "deaths&ndash;need rho&nbsp;0.5 is" in ipc_sec
      and spec["rho"] == 0.5, n=2)  # single, 0.5
for nm in ("Myanmar", "Haiti"):
    lo_, hi_ = ipc["per_crisis"][nm]["midpoint"]
    check(f"IPC method note {nm} midpoint {lo_}–{hi_}M",
          f"({lo_}&ndash;{hi_}M and 5.7&ndash;5.94M)" in ipc_sec
          if nm == "Myanmar" else
          f"(12.4&ndash;13.3M and {lo_}&ndash;{hi_}M)" in ipc_sec,
          "midpoint ranges live only in ipc-gap.json (from the dig)",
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
check("IPC method note points to ipc-provenance.md + ipc-gap.json + "
      "methodology.md",
      "IPC figures verified against <i>ipc-provenance.md</i>" in ipcf
      and "are in <i>ipc-gap.json</i>" in ipcf
      and "the method is recorded in <i>methodology.md</i>" in ipcf)

section("PAGE one picture (section 7 figure) — axes, clouds, markers, segments, labels, note")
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


check("one-picture block sits inside section 7, before the scatter "
      "panels (v14: folded into the coupling as its opening figure)",
      cpl_start < op_start < html.index(
          "<h3>Deaths against need, trial by trial</h3>")
      and '<div class="one-picture">' in op_sec)
check("one-picture H3 'All fourteen at once' (word = count)",
      "<h3>All fourteen at once</h3>" in op_sec
      and len(op_per) == 14, n=1)
check("one-picture intro: deaths against need, food-insecurity gap "
      "drawn in; panels below break it down crisis by crisis",
      "Deaths against people in need, with the food-insecurity gap "
      "drawn in:" in opf
      and "The panels below break this picture down crisis by crisis."
      in opf)
check("one-picture axis titles (2025 combined deaths, OCHA need)",
      "Deaths in 2025, violence (UCDP + ACLED, combined) — log scale"
      in op_sec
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
check("one-picture note: horizontal line where need is a single "
      "figure; deaths a span across two definitions (see 'Two counts "
      "of deaths'); no vertical lines",
      "Where need is a single published figure the cloud is a "
      "horizontal line" in opf
      and "Deaths are the combined violence-deaths distribution "
      "&mdash; a span across two definitions, organised violence and "
      "political violence (see &ldquo;Two counts of deaths&rdquo;)"
      in opf
      and "No crisis is a point in either dimension, so there are "
      "no vertical lines" in opf, n=3)  # single, two, Two
check("one-picture note: seven crises with an IPC count",
      "For the seven crises with an IPC food-insecurity count" in opf
      and len(ipc_crises) == 7, n=1)
check("one-picture note: DR Congo runs up, 26.5M vs about 15M, 99.68%",
      f"In DR Congo it runs up &mdash; {drc['ipc_point']:.1f} million "
      f"food-insecure against about {drc['pin_p50']:.0f} million in need "
      f"— in {100 * drc['p_ipc_gt_pin']:.2f}% of trials" in opf, n=3)
check("one-picture note: factions/causes not drawn (see Limits); the "
      "seven without an IPC figure have no segment; marker size is "
      "median weighted need, display choice only",
      "Factions and causes are not drawn here: they are claims, not "
      "counts, and get their own section below (&ldquo;Who publications "
      "point at, and how&rdquo;)" in opf
      and "The seven crises without an IPC figure have no segment" in opf
      and len(op_order) - len(ipc_crises) == 7
      and "Marker size is median weighted need; it is a display "
      "choice only" in opf, n=1)
check("one-picture note: Ukraine the only line left, a line means one "
      "figure exists; four cross-vintage clouds (full statement in "
      "'How this was built'), Gaza saturation; nothing collapsed to a "
      "single number",
      "Ukraine&rsquo;s, the only one left; a line means one figure "
      "exists to draw, not certainty" in opf
      and "Four clouds have vertical extent on cross-vintage need "
      "spreads, each reading partly as change over time or "
      "redefinition, not pure uncertainty about 2026 need (full "
      "statement in &ldquo;How this was built&rdquo;)" in opf
      and "Gaza &amp; OPT&rsquo;s is a West Bank reassessment, Gaza "
      "saturated at its whole population in both vintages, so it does "
      "not measure uncertainty about Gaza" in opf
      and "Nothing here is collapsed to a single number" in opf,
      n=5)  # one, one, Four, 2026, single
check("one-picture sources line: SLURP v8 seed 1956, ipc-gap.json, "
      "one-picture.json",
      "trial clouds and medians from SLURP v8" in opf
      and "humanitarian-needs.slurp.json, seed 1956" in opf
      and spec["seed"] == 1956 and "ipc-gap.json" in opf
      and "one-picture.json" in opf, n=1)
# --- ACLED diamonds REMOVED in v10: they would duplicate the main
# dimension's own input on the same axis — the clouds carry the width the
# diamonds used to show. The one-picture block must contain no diamond
# markers, dashed leaders, lower-bound arrows, or diamond legend key.
check("one-picture: no ACLED diamonds (v10 — removed, duplicates the main "
      "dimension's input)",
      'stroke-dasharray="3 2"' not in op_sec
      and '&#9670;' not in op_sec
      and '<polygon points=' not in op_sec
      and "ACLED political-violence deaths, single published figure per "
      "crisis" not in opf
      and "open diamond with a rightward arrow" not in opf
      and "What the diamond shows is horizontal" not in opf
      and "A dashed leader joins each diamond" not in opf)

section("PAGE limits (section 9) — 9 items")
# v14: the 16 footnotes become 9 limits. Deleted outright: footnote 1
# (the version changelog — condensed to section 8's version note; its
# distributions/Myanmar sentences move to section 8), F12 (span
# framing, now section 2's combined-deaths definition), F14/F16
# (coupling coverage/drawn, now section 7's intro and end paragraph).
# Moved to section 8: F6 (weighting -> formula), F7 (need ranges ->
# distributions; cross-vintage prose -> the full statement), F8
# (rho/totals), F10 (severity). Retained, renumbered: F9->L1, F2->L2
# (consequence sentence dropped), F3->L3 (superseded-anchor clause
# dropped), F4->L4, F5->L5, F11->L6, F13->L7, F15->L9 (Sudan P05
# clause dropped); L8 (factions) is new, from the one-picture note.
f1, f2, f3, f4, f5, f6, f7, f8, f9 = lis
# whitespace-flattened copies: the builder wraps prose across lines, so a
# prose fragment can span a newline in the raw HTML.
ff1, ff2, ff3, ff4, ff5, ff6, ff7, ff8, ff9 = (
    re.sub(r"\s+", " ", x) for x in lis)
check("no 'single point' language anywhere on the page",
      "single point" not in flat and "a single dot" not in flat
      and "single-point" not in flat, n=0)
# --- limit 1: different years (was F9) ---
check("L1 need 2026; deaths 2025 only (two 2025 fit-point anchors "
      "documented in methodology.md)",
      "The need figures are for 2026" in ff1
      and "the deaths cover 2025 only" in ff1
      and need_years == {"2026", "2025"}
      and need_2025_rows == [("Sudan", "30.4"), ("Myanmar", "21.9")]
      and death_years == {"2025"}, n=2)
# --- limit 2: Myanmar's toll (was F2) ---
check("L2 Myanmar toll 2,317 to 16,927 (UCDP best, IISS P95)",
      "Myanmar&rsquo;s toll is the widest spread on the chart: 2,317 to "
      "16,927 deaths" in ff2
      and csv_val("Myanmar", "deaths organised violence best estimate")
      == ["2317"]
      and spec_by_name["Myanmar"]["deaths_quantiles"][3][1] == 16927, n=2)
check("L2 'UCDP counts 2,317' (2nd occurrence)",
      ff2.count("2,317") == 2, n=1)
check("L2 ACLED counts 15,468 (methodology.md)",
      "ACLED counts 15,468" in ff2 and "15,468" in _meth,
      "in no repo data file; methodology.md's provenance anchors "
      "states it (ACLED column)", n=1, unanchored=1)
check("L2 'and IISS 16,927' (2nd occurrence)",
      ff2.count("16,927") == 2, n=1)
check("L2 combined fit median 2,726, P90 10,727 below the bound at least "
      "13,700 (19%, 11,044 analytically)",
      "The combined fit&rsquo;s median is 2,726 deaths and its P90 is "
      "10,727" in ff2
      and "below the ACLED lower bound of at least 13,700, which the fit "
      "understates by 19% (11,044 analytically)" in ff2
      and by_name["Myanmar"]["deaths"]["p50"] == 2726
      and by_name["Myanmar"]["deaths"]["p90"] == 10727
      and abs(ACLED["Myanmar"]["weighted_median"] - 19.60) < 0.005, n=5)
# --- limit 3: Sudan's toll (was F3) ---
check("L3 Sudan toll 17,000 to 90,837 (combined P10 is the ACLED floor)",
      "Sudan&rsquo;s toll runs 17,000 to 90,837" in ff3
      and spec_by_name["Sudan"]["deaths_quantiles"][0][1] == 17000
      and csv_val("Sudan", "deaths organised violence high estimate")
      == ["90837"], n=2)
check("L3 ACLED over 17,000 (near-year) / UCDP 75,174 "
      "(low 20,890, high 90,837)",
      "ACLED counts over 17,000 (near-year); UCDP&rsquo;s "
      "organised-violence total is 75,174 (low 20,890, high 90,837)"
      in ff3
      and csv_val("Sudan", "deaths organised violence best estimate")
      == ["75174"]
      and csv_val("Sudan", "deaths organised violence low estimate")
      == ["20890"], n=4)
check("L3 62,775 one-sided killings (methodology.md)",
      "of which 62,775 are one-sided killings of civilians" in ff3
      and "62,775" in _meth,
      "in no repo data file; methodology.md states it (OWID / UCDP "
      "one-sided component)", n=1, unanchored=1)
check("L3 fitted median 72,255 deaths; fitted P10 18,311 above the floor",
      "The fitted median is 72,255 deaths" in ff3
      and "the fitted P10 (18,311) sits above the ACLED floor of at "
      "least 17,000" in ff3
      and by_name["Sudan"]["deaths"]["p50"] == 72255
      and by_name["Sudan"]["deaths"]["p10"] == 18311, n=3)
# --- limit 4: Gaza (was F4) ---
check("L4 Gaza need median 3.57M, cross-vintage 3.3–3.6M saturation; "
      "UCDP 14,563 (v26.1); earlier 14,525",
      "the need figure (median 3.57M, cross-vintage spread "
      "3.3&ndash;3.6M" in ff4
      and "the step a West Bank reassessment while Gaza sits at its whole "
      "population, 2.1M, in both vintages, so the spread does not measure "
      "uncertainty about Gaza" in ff4
      and by_name["Gaza & OPT"]["need"]["p50"] == 3.57
      and "14,563 in dataset v26.1" in ff4
      and csv_val("Gaza & OPT",
                  "deaths organised violence best estimate "
                  "(Israel - where UCDP counts Gaza deaths)") == ["14563"]
      and "an earlier version read 14,525" in ff4
      and "14525" in " ".join(r["notes"] for r in csv_rows
                              if r["crisis"] == "Gaza & OPT"), n=7)
# --- limit 5: Venezuela's multiplier (was F5) ---
check("L5 Venezuela multiplier ~1.00; UCDP 2 deaths in 2025; ACLED 239 "
      "H1; combined median 21 interpolation, P95 517 extrapolation",
      "multiplier is ~1.00 by construction" in ff5
      and by_name["Venezuela"]["multiplier"]["p50"] == 1.0
      and "UCDP counts 2 organised-conflict deaths in Venezuela in 2025"
      in ff5
      and csv_val("Venezuela", "deaths organised violence best estimate")
      == ["2"]
      and "ACLED counts 239 in H1" in ff5
      and "The combined fit&rsquo;s median of 21 deaths is an "
      "interpolation of the 2-point fit, not a figure either source "
      "states, and its sampled P95 of 517 is an extrapolation past the "
      "ACLED figure" in ff5
      and by_name["Venezuela"]["deaths"]["p50"] == 21.0, n=7)
check("L5 criminal homicide ~6,884 a year (OSAC, 2024 data)",
      "Criminal homicide runs ~6,884 a year" in ff5
      and csv_val("Venezuela", "intentional homicides (comparability anchor)")
      == ["6884"]
      and "2024 data" in ff5
      and csv_val("Venezuela",
                  "intentional homicides (comparability anchor)",
                  "year") == ["2024"], n=2)
# --- limit 6: funding, mixed vintages (was F11) ---
# The page states the vintages honestly: the four ~1 Dec 2026 figures share
# one clause ("are as of about 1 December 2026", n=2 for its two numerals);
# the three older figures each carry their own spelled vintage, checked
# per crisis below (n = numerals in the spelled vintage).
check("L6 mixed vintages: four as of about 1 December 2026; old blanket "
      "claim gone",
      "are as of about 1 December 2026" in ff6
      and "As of about 1 December 2026" not in ff6, n=2)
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
    check(f"L6 {label} {page_val}% (data.csv funding row)",
          f"{label} {page_val}%" in ff6 and len(match) == 1,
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
            check(f"L6 {label} vintage spelled: {spelled}",
                  f"{label}&rsquo;s {prefix}{spelled}" in ff6,
                  f"CSV vintage is '{vintage}'",
                  n=len(re.findall(r"\d+", spelled)))
# --- limit 7: ACLED windows differ (was F13) ---
check("L7 ACLED figures do not share one window, scope, or vintage "
      "(class key in 'Two counts of deaths'; no summing, no ACLED total)",
      "<b>The ACLED figures do not share one window, scope, or vintage."
      "</b>" in ff7
      and "H1-only, near-year, shifted-window and three-event-type "
      "figures sit in the same comparison figure" in ff7
      and "each carrying its coverage class (A&ndash;G) &mdash; see "
      "the class key in &ldquo;Two counts of deaths&rdquo;" in ff7
      and "They must not be summed, averaged, or ranked as one series, "
      "and there is no ACLED total across crises on this page" in ff7,
      n=4)  # one, three, Two, one
# --- limit 8: factions and causes (new in v14) ---
check("L8 attribution shares are not blame (defined 2025 corpus, "
      "not coupled to simulation)",
      "<b>Attribution shares are not blame.</b> The attribution section "
      "counts who publications point at, in a defined 2025 corpus; it does "
      "not measure causation, responsibility, or how much suffering any "
      "party or mechanism produced, and it is not coupled to the simulation."
      in ff8, n=1)
# --- limit 9: 'deaths' means the combined distribution (was F15) ---
check("L9 'deaths' means the combined distribution; Colombia/Haiti "
      "UCDP-only; Ukraine P05 78,350 ACLED; Myanmar P95 16,927 IISS",
      "<b>&ldquo;Deaths&rdquo; on this page means the combined "
      "distribution, except where stated.</b>" in ff9
      and "Colombia and Haiti are UCDP-only &mdash; no ACLED figure "
      "exists for them" in ff9
      and "The combined fits still carry tail anchors: Ukraine&rsquo;s "
      "P05 (78,350) is an ACLED figure and Myanmar&rsquo;s P95 "
      "(16,927) is IISS" in ff9
      and spec_by_name["Ukraine"]["deaths_quantiles"][0] == [0.05, 78350]
      and spec_by_name["Myanmar"]["deaths_quantiles"][3][1] == 16927
      and all(q[0] != 0.05
              for q in spec_by_name["Sudan"]["deaths_quantiles"]), n=2)

section("PAGE sources paragraph (+ PNG-export duplicate)")
_src_csv = " ".join(r["source"] for r in csv_rows)
for label, frag, n in (
        ("GHO 2026", "OCHA Global Humanitarian Overview 2026", 1),
        ("Concern 2026", "Concern Worldwide&rsquo;s 2026 ranking", 1),
        ("2025 deaths", "2025 deaths, violence (UCDP + ACLED, "
         "combined)", 1),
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
        ("Two counts pointer",
         "spanned to the ACLED political-violence figure at the "
         "P10/P90 ends (see &ldquo;Two counts of deaths&rdquo;)", 1),
        ("IPC Phase 3+", "IPC Phase 3+ counts (&ldquo;Food insecurity "
         "against need&rdquo;)", 1)):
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
check("sources Built 19 December 2026 (builder literal)",
      f"Built {BUILT_DATE}." in sources_f and BUILT_DATE == "19 December 2026",
      "build date is a hand-carried literal in build_treemap.py",
      n=2, unanchored=2)
check("sources supersedes the 19 December v15 chart (builder literal)",
      "Supersedes the 19 December v15 chart" in sources_f
      and "Supersedes the 19 December v15 chart" in _b11_src,
      "hand-carried literal in build_treemap.py", n=1, unanchored=1)
for fname in ("data.csv", "mc-spec.json", "weighted.json",
              "rho-sweep.json", "ipc-gap.json", "ipc-provenance.md",
              "acled-deaths-source.json", "attribution-corpus.csv",
              "attribution-summary.json"):
    check(f"sources names {fname}", f"<i>{fname}</i>" in sources_f)
check("sources four cross-vintage spreads + Ukraine single figure + "
      "methodology.md",
      "Four need spreads are cross-vintage, fitted deliberately: "
      "Syria&rsquo;s (15.6M HNRP 2026 estimate to 16.5M, the 2025 "
      "planning figure carried into GHO 2026 as a placeholder), "
      "Haiti&rsquo;s (6.0M in 2025 to 6.4M in 2026, measured "
      "deterioration), Gaza &amp; OPT&rsquo;s (3.3M to 3.6M, the step a "
      "West Bank reassessment while Gaza sits at its whole population, "
      "2.1M, in both &mdash; the spread does not measure uncertainty "
      "about Gaza) and Afghanistan&rsquo;s (21.9M under the 2026 "
      "sharpened, shock-based scope to 22.9M under the broader 2025 "
      "scope); Ukraine&rsquo;s need is a single figure, 10.8M, its 2025 "
      "figure not fitted as the step is mostly redefinition (see "
      "methodology.md)" in sources_f, n=20)
check("PNG-export duplicate carries the same citation",
      # the duplicate re-wraps the sources paragraph into SVG text lines,
      # the duplicate re-wraps at text-element boundaries; the final
      # line carries the built/supersedes sentence whole at v15
      "ipc-gap.json" in script
      and "verified against ipc-provenance.md" in script
      and "Built" in script
      and "19 December 2026. Supersedes the 19 December v15 chart."
      in script
      and "rho-sweep.json" in script
      and "Four need spreads are cross-vintage, fitted deliberately"
      in script
      and "weighted.json" in script
      and "acled-deaths-source.json" in script)


section("PAGE attribution (v16 mechanism bars)")
import hashlib as _hl
_attr_csv = list(csv.DictReader(open(HERE / "attribution-corpus.csv")))
_attr = load_json("attribution-summary.json")
data_check("attribution corpus sha256 pinned",
           _hl.sha256((HERE / "attribution-corpus.csv").read_bytes()).hexdigest()
           == "14344fdeefe2fbc2c379e2cb1dfac2387e0de58182f1c91695325964d041d2fa")
data_check("attribution summary sha256 pinned",
           _hl.sha256((HERE / "attribution-summary.json").read_bytes()).hexdigest()
           == "6943be60d180b80eecde398a8ed3e235aeaf7dbf22c15d641724e82ecd5e8cfa")
# granularity rule holds in vendored corpus: <=1 claim per pub x condition x party, no mentioned
_keys = [(r["crisis"], r["pub_id"], r["condition"], r["party_attributed"]) for r in _attr_csv]
data_check("attribution granularity: unique pub x condition x party, no passing mentions",
           len(_keys) == len(set(_keys))
           and all(r["stance_strength"] != "mentioned" for r in _attr_csv))
for _cname, _e in _attr["crises"].items():
    _sub = [r for r in _attr_csv if r["crisis"] == _cname]
    data_check(f"attribution {_cname} n pubs/claims recomputed from CSV",
               _e["n_claims"] == len(_sub)
               and _e["n_publications"] == len(set(r["pub_id"] for r in _sub)))
    for _mech, _d in _e["mechanism_shares"].items():
        _k = sum(1 for r in _sub if r["mechanism"] == _mech)
        data_check(f"attribution {_cname} mechanism {_mech} share recomputed",
                   _d["claims"] == _k and abs(_d["share"] - _k / len(_sub)) < 0.0001)
_MECH_LABEL = {"direct-violence": "direct violence", "siege-blockade": "siege/blockade",
               "aid-obstruction": "aid obstruction", "economic-policy": "economic policy",
               "governance-failure": "governance failure", "climate": "climate",
               "other": "other"}
_tot_pubs = sum(e["n_publications"] for e in _attr["crises"].values())
_tot_claims = sum(e["n_claims"] for e in _attr["crises"].values())
check("attribution estimand sentence + totals on figure",
      "<b>These bars are shares of attribution claims in a defined 2025 "
      "corpus &mdash; who publications point at, not blame or causation.</b>"
      in attrf
      and f"We coded {_tot_claims:,} claims from {_tot_pubs} publications"
      in attrf, n=_n_text(f"2025 {_tot_claims:,} {_tot_pubs}"))
_attr_n = 0
for _cname in CRISES_DISPLAY:
    _e = _attr["crises"][_cname]
    _frag = (f'{_cname.replace("&", "&amp;")}'
             + (' <span class="attr-frame">English-language frame</span>'
                if _cname in ("Syria", "Afghanistan") else "")
             + f' <span class="attr-npub">{_e["n_publications"]} publications, '
               f'{_e["n_claims"]} claims</span>')
    _ok = _frag in attrf
    _attr_n += 2
    for _cond in ("need", "hunger", "deaths", "displacement"):
        _bc = _e["mechanism_by_condition"][_cond]
        _ok = _ok and f'<span class="attr-n">n={_bc["n_claims"]}</span>' in attrf
        _attr_n += 1
        for _mech, _d in _bc["mechanisms"].items():
            if _d["claims"] and 100 * _d["share"] >= 9:
                _ok = _ok and (f'title="{_MECH_LABEL[_mech]} '
                               f'{100*_d["share"]:.0f}%">{100*_d["share"]:.0f}%<'
                               in attrf)
                _attr_n += 1
    _tm, _td = max(_e["mechanism_shares"].items(), key=lambda kv: kv[1]["share"])
    _tp, _pd = max(_e["overall"].items(), key=lambda kv: kv[1]["share"])
    _top = (f'Largest mechanism: {_MECH_LABEL[_tm]} {100*_td["share"]:.0f}% '
            f'(95% interval {100*_td["ci95"][0]:.0f}&ndash;{100*_td["ci95"][1]:.0f}%). '
            f'Most-pointed-at party: {_tp.replace("&", "&amp;")} '
            f'{100*_pd["share"]:.0f}% ({100*_pd["ci95"][0]:.0f}'
            f'&ndash;{100*_pd["ci95"][1]:.0f}%).')
    _ok = _ok and _top in attrf
    _attr_n += 7  # 95, share, lo, hi, share, lo, hi
    check(f"attribution {_cname} bars + top mechanism/party", _ok, n=0)
NUMBERS += _attr_n
check("attribution method note: corpus/summary named, not wired into simulation",
      "<i>attribution-corpus.csv</i>" in attrf
      and "<i>attribution-summary.json</i>" in attrf
      and "Nothing here is wired into the" in attrf, n=0)

section("DOC-LEVEL warnings (never fail the build)")
if "build_treemap.py" not in _readme:
    warn("README does not describe v15 as current",
         "never mentions build_treemap.py")
if spec["fits"].get("coefficients_file") != "constrained-coeffs.json":
    warn("mc-spec.json coefficients_file does not point at the v9 file",
         f"fits.coefficients_file is "
         f"'{spec['fits'].get('coefficients_file')}'")
# The page links methodology.md (current notes + provenance anchors);
# per-version methodology-vN.md docs are in git history.
if "methodology.md" not in html:
    warn("page does not link methodology.md",
         "the current methodology doc is unlinked from the page")
# Retired 2026-12-08: the VINTAGE warning that IPC provenance lived only in
# need-sources-dig.md (working directory). The provenance is now vendored in
# ipc-provenance.md and checked exactly against ipc-gap.json above.
print("\n== summary ==")
print(f"displayed numbers checked: {NUMBERS} "
      f"(inventory lists 1952; the 1-number difference is the DRC "
      f"overweight, left open — see docstring note; "
      f"unanchored {UNANCH_NUM} numbers ({len(UNANCHORED)} entries; "
      f"the 14 extra entries are the zero-number section-4 driver rows), "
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
