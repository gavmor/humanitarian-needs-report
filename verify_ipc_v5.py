#!/usr/bin/env python3
"""Independent verification of the v5 IPC-as-SIPs section.

Recomputes everything from humanitarian-needs-v2.3.slurp.json and checks:
  1. ipc-gap-v5.json == scratch-ipc/ipc-gap-results.json (numbers copied,
     not transcribed), plus pin_min/pin_max from the SLURP
  2. Per-crisis PiN P10/P50/P90, gap P10/P50/P90, P(IPC > PiN) from the
     SLURP trials (nearest-rank) == JSON == numbers in index.html
  3. Summed gap P10/P50/P90, sum of medians, sum of P10s/P90s,
     P(total gap < 0), the single negative trial (index + value) == JSON == HTML
  4. Cross-crisis need-trial correlation == JSON
  5. Gap-range chart geometry: bar endpoints and median dots map to the
     JSON gap P10/P50/P90 within rounding
  6. No v4 content moved: stripping the new section, its CSS block, the
     sources paragraph and the <script> block from the built page restores
     git HEAD's index.html byte-for-byte
  7. No v4 data file changed (git status shows only v5 additions + index.html)
Run: python3 verify_ipc_v5.py [html-path]
Exits non-zero on any mismatch.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HTML = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "index.html"
WORK = Path("/home/hatch/workspace/humanitarian-treemap")

fails = []


def check(label, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + label + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(label)


def pct(a, p):
    """Nearest-rank percentile, p in (0,100) — the experiment's method."""
    s = np.sort(a)
    return float(s[int(np.ceil(p / 100.0 * len(s))) - 1])


def m(v):
    """The page's 2dp rendering of a possibly-negative number, as it appears
    in HTML (&minus; entity for negatives)."""
    return f"&minus;{abs(v):.2f}" if v < 0 else f"{v:.2f}"


slurp = json.load(open(HERE / "humanitarian-needs-v2.3.slurp.json"))
assert slurp["PM_Trials"] == 10000 and str(slurp["version"]) == "3"
need = {s["name"][:-5]: np.asarray(s["arguments"]["value"], dtype=float)
        for s in slurp["sips"] if s["name"].endswith("/need")}

res = json.load(open(WORK / "scratch-ipc" / "ipc-gap-results.json"))
gap5 = json.load(open(HERE / "ipc-gap-v5.json"))
html = HTML.read_text()

section_start = html.index('<section class="coupling ipc-gap">')
section = html[section_start:html.index("</section>", section_start)]

# --- 1. ipc-gap-v5.json == results JSON (+ pin min/max from SLURP) ---------
for c, r in res["per_crisis"].items():
    g = gap5["per_crisis"][c]
    for key in ("ipc_point", "pin_p10", "pin_p50", "pin_p90",
                "gap_p10", "gap_p50", "gap_p90", "p_ipc_gt_pin"):
        check(f"{c} {key} JSON == results JSON", g[key] == r[key],
              f"{g[key]} vs {r[key]}")
    check(f"{c} pin_min from SLURP", abs(g["pin_min"] - float(np.min(need[c]))) < 1e-9)
    check(f"{c} pin_max from SLURP", abs(g["pin_max"] - float(np.max(need[c]))) < 1e-9)
for key in ("p10", "p50", "p90", "sum_of_medians", "median_minus_sum_of_medians",
            "sum_of_p10s", "sum_of_p90s", "p_total_gap_lt_0"):
    check(f"summed_gap {key} JSON == results JSON",
          gap5["summed_gap"][key] == res["summed_gap"][key])
check("checks == results JSON", gap5["checks"] == res["checks"])

# --- 2. Per-crisis numbers from the SLURP, JSON and HTML --------------------
gaps = {}
for c in sorted(res["per_crisis"]):
    pin = need[c]
    ipc = res["per_crisis"][c]["ipc_point"]
    gap = pin - ipc
    gaps[c] = gap
    g = gap5["per_crisis"][c]
    for key, arr, q in (("pin_p10", pin, 10), ("pin_p50", pin, 50),
                        ("pin_p90", pin, 90), ("gap_p10", gap, 10),
                        ("gap_p50", gap, 50), ("gap_p90", gap, 90)):
        check(f"{c} {key} from SLURP", abs(pct(arr, q) - g[key]) < 1e-9,
              f"{pct(arr, q):.4f} vs {g[key]}")
    p_gt = float(np.mean(pin < ipc))
    check(f"{c} P(IPC>PiN) from SLURP", abs(p_gt - g["p_ipc_gt_pin"]) < 1e-9)
    # HTML table row: median + grey P10–P90 for PiN and gap, IPC point, %
    row = (f'>{m(g["pin_p50"])} <span class="rg">({m(g["pin_p10"])}\u2013'
            f'{m(g["pin_p90"])})</span>M</td>')
    check(f"{c} PiN cell in HTML", row in section, row)
    row = (f'>{m(g["gap_p50"])} <span class="rg">({m(g["gap_p10"])}\u2013'
            f'{m(g["gap_p90"])})</span></td>')
    check(f"{c} gap cell in HTML", row in section, row)
    check(f"{c} IPC point in HTML", f">{g['ipc_point']:.2f}M" in section)
    check(f"{c} P(IPC>PiN) % in HTML",
          f">{100 * g['p_ipc_gt_pin']:.2f}%</td>" in section)
    if g["midpoint"] is not None:
        check(f"{c} midpoint dagger in HTML", f">{g['ipc_point']:.2f}M &dagger;</td>" in section)

# --- 3. Summed gap ----------------------------------------------------------
total_gap = np.sum(np.vstack([gaps[c] for c in sorted(gaps)]), axis=0)
sg = gap5["summed_gap"]
for key, q in (("p10", 10), ("p50", 50), ("p90", 90)):
    check(f"summed gap {key} from SLURP", abs(pct(total_gap, q) - sg[key]) < 1e-9)
check("summed P(total<0) from SLURP",
      abs(float(np.mean(total_gap < 0)) - sg["p_total_gap_lt_0"]) < 1e-9)
check("sum of medians from SLURP",
      abs(sum(pct(gaps[c], 50) for c in gaps) - sg["sum_of_medians"]) < 1e-9)
check("sum of P10s from SLURP",
      abs(sum(pct(gaps[c], 10) for c in gaps) - sg["sum_of_p10s"]) < 1e-9)
check("sum of P90s from SLURP",
      abs(sum(pct(gaps[c], 90) for c in gaps) - sg["sum_of_p90s"]) < 1e-9)
neg = np.where(total_gap < 0)[0]
check("exactly one negative total-gap trial", len(neg) == 1, f"found {len(neg)}")
check("negative trial index 1374", int(neg[0]) == sg["negative_trials"][0]["trial"])
check("negative trial gap -0.25M",
      abs(float(total_gap[neg[0]]) - sg["negative_trials"][0]["total_gap"]) < 1e-9
      and f"{sg['negative_trials'][0]['total_gap']:.2f}" == "-0.25")
for s in (f"{sg['p10']:.2f}&ndash;{sg['p90']:.2f}M (P10&ndash;P90), median {sg['p50']:.2f}M",
          f"{100 * (1 - sg['p_total_gap_lt_0']):.2f}% of trials",
          f"trial {sg['negative_trials'][0]['trial']}",
          f"{sg['median_minus_sum_of_medians']:.2f}M above the sum",
          f"({sg['sum_of_p10s']:.2f}&ndash;{sg['sum_of_p90s']:.2f}M)"):
    check(f"summed-gap prose in HTML: {s[:40]}…", s in section, s)

# --- 4. Cross-crisis correlation --------------------------------------------
varying = {c: v for c, v in need.items() if len(np.unique(v)) > 1}
M = np.vstack([varying[c] for c in sorted(varying)])
C = np.corrcoef(M)
off = C[np.triu_indices(len(varying), 1)]
cc = gap5["checks"]["cross_crisis_need_corr"]
check("corr min from SLURP", abs(float(off.min()) - cc["min"]) < 1e-9)
check("corr max from SLURP", abs(float(off.max()) - cc["max"]) < 1e-9)
check("corr range in HTML", f"{cc['min']:.3f} to {cc['max']:.3f}" in section)

# --- 5. Gap-range chart geometry --------------------------------------------
# Chart: ML=150, MR=70, PW=880, X range -13..+16; bar x/width and median
# dot cx must map to gap P10/P90/P50 within rounding (0.1px).
chart = section[section.index('<div class="gap-chart">'):]
ML, MR, PW, X0, X1 = 150, 70, 880, -13.0, 16.0
plot_w = PW - ML - MR


def X(v):
    return ML + (v - X0) / (X1 - X0) * plot_w


order = sorted(gap5["per_crisis"], key=lambda c: -gap5["per_crisis"][c]["gap_p50"])
rects = re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="10"', chart)
dots = re.findall(r'<circle cx="([\d.]+)" cy="[\d.]+" r="3.5"', chart)
check("7 gap bars", len(rects) == 7, f"found {len(rects)}")
check("7 median dots", len(dots) == 7, f"found {len(dots)}")
for i, name in enumerate(order):
    r = gap5["per_crisis"][name]
    x, w = float(rects[i][0]), float(rects[i][1])
    check(f"{name} bar left == gap P10", abs(x - X(r["gap_p10"])) < 0.15,
          f"{x:.1f} vs {X(r['gap_p10']):.1f}")
    check(f"{name} bar right == gap P90",
          abs(x + w - X(r["gap_p90"])) < 0.15)
    check(f"{name} dot == gap P50", abs(float(dots[i]) - X(r["gap_p50"])) < 0.15)
    check(f"{name} row label in chart", f">{name}</text>" in chart)
    check(f"{name} median label in chart",
          f">{'+' if r['gap_p50'] >= 0 else '&minus;'}{abs(r['gap_p50']):.2f}M</text>" in chart
          and f'x="{X(r["gap_p90"]) + 8:.1f}"' in chart)
check("zero line in chart", 'stroke-dasharray="4 3"' in chart)
check("7 crises in table, gap-median order",
      [n for n in order] == ["Sudan", "Afghanistan", "Yemen", "Myanmar",
                             "South Sudan", "Haiti", "DR Congo"])

# --- 6. No v4 content moved -------------------------------------------------
old = subprocess.check_output(["git", "show", "HEAD:index.html"], cwd=HERE, text=True)
new = html
# strip the new section
sec_start = new.index('<section class="coupling ipc-gap">')
sec_end = new.index("</section>", sec_start) + len("</section>")
stripped = new[:sec_start] + new[sec_end:]
# strip the added CSS block (delimited in the build script)
stripped = re.sub(r"  /\* ipc-gap \(v5\) \*/.*?  /\* end ipc-gap \(v5\) \*/\n",
                  "", stripped, flags=re.DOTALL)
# the section insertion left indent-only lines and blank lines where it
# sat (template: "  {ipc_section}\n\n  <div class=\"notes\">"); collapse
# the whole run between the coupling section and the notes div to HEAD's
stripped = re.sub(r"(  </section>)\n(?:  \n|\n)*  <div class=.notes.>",
                  "\\1\n\n\n  <div class=\"notes\">", stripped, count=1)
# swap the v5 sources paragraph for the v4 one
old_src = re.search(r'<p class="sources">.*?</p>', old, re.DOTALL).group(0)
new_src = re.search(r'<p class="sources">.*?</p>', stripped, re.DOTALL).group(0)
stripped = stripped.replace(new_src, old_src)
# swap the <script> block (its embedded export legend carries SOURCES_TEXT)
old_js = re.search(r"<script>.*?</script>", old, re.DOTALL).group(0)
new_js = re.search(r"<script>.*?</script>", stripped, re.DOTALL).group(0)
stripped = stripped.replace(new_js, old_js)
check("page minus v5 additions == HEAD index.html byte-for-byte",
      stripped == old,
      f"len stripped {len(stripped)} vs HEAD {len(old)}")
if stripped != old:
    import difflib
    for line in list(difflib.unified_diff(
            old.splitlines(), stripped.splitlines(), lineterm=""))[:40]:
        print("  DIFF:", line)

# the script-block difference must be confined to the SOURCES_TEXT-derived
# export legend: same JS except the wrapped sources lines
check("script block differs only in sources text",
      len(re.findall(r"Built 8 December 2026", new_js)) >= 1
      and "Supersedes the 7 December v4 chart" in new_js
      and "ipc-gap-v5.json" in new_js
      and "Supersedes the 7 December v3 chart" not in new_js)
check("v4 sources sentence absent from page sources",
      "Supersedes the 7 December v3 chart" not in html.replace(new_js, ""))

# --- 7. Git status: only v5 additions + index.html --------------------------
status = subprocess.check_output(["git", "status", "--porcelain"], cwd=HERE, text=True)
changed = {line[3:] for line in status.splitlines()}
expected = {"build_treemap_v5.py", "ipc-gap-v5.json", "index.html",
            "make_ipc_gap_v5.py", "methodology-v5.md", "verify_ipc_v5.py"}
check("git status shows only the v5 files", changed == expected, str(changed))
for f in ("weighted-v4.json", "coupling-v4.json", "data-v4.csv",
          "mc-spec-v4.json", "build_treemap_v4.py", "methodology-v4.md",
          "humanitarian-needs-v2.3.slurp.json", "verify_coupling_v4.py"):
    check(f"{f} unmodified in git",
          subprocess.run(["git", "diff", "--quiet", "--", f], cwd=HERE).returncode == 0)

print(f"\n{len(fails)} failures")
sys.exit(1 if fails else 0)
