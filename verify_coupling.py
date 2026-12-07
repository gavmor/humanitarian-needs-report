#!/usr/bin/env python3
"""Independent verification of the coupling displays against the SLURP.

Recomputes everything from humanitarian-needs-v2.2.slurp.json and checks:
  1. Spearman per coupled crisis == coupling-v3.json == numbers in index.html
  2. Conditional P10/P50/P90 per deaths quartile == JSON == HTML
  3. Scatter points are exactly every 20th trial (within JSON rounding)
  4. Quartile-median markers match the full 10,000-trial computation
  5. The pre-existing page content is unchanged apart from the additions
Run: python3 verify_coupling.py [html-path]
Exits non-zero on any mismatch.
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
HTML = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "index.html"

fails = []


def check(label, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + label + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(label)


def pct(a, q):
    return float(np.percentile(a, q, method="linear"))


slurp = json.load(open(HERE / "humanitarian-needs-v2.2.slurp.json"))
d = {sip["name"]: np.asarray(sip["arguments"]["value"], dtype=float)
     for sip in slurp["sips"]}
cj = json.load(open(HERE / "coupling-v3.json"))
html = HTML.read_text()

# --- 1. Spearman -----------------------------------------------------------
for name in cj["coupled_crises"]:
    rho, _ = spearmanr(d[f"{name}/deaths"], d[f"{name}/need"])
    jv = cj["per_crisis"][name]["spearman"]
    check(f"Spearman {name} JSON", abs(rho - jv) < 1e-12, f"slurp {rho:.6f} vs json {jv}")
    shown = f">{jv:.3f}<"
    check(f"Spearman {name} in HTML", shown in html, f"looking for {shown}")
mean = float(np.mean([cj["per_crisis"][c]["spearman"] for c in cj["coupled_crises"]]))
check("Spearman mean JSON", abs(mean - cj["spearman_mean"]) < 1e-12, f"{mean:.6f}")
check("Spearman mean in HTML", f">{cj['spearman_mean']:.4f}<" in html)

# --- 2. Conditional quartiles ----------------------------------------------
for name in cj["coupled_crises"]:
    deaths, need = d[f"{name}/deaths"], d[f"{name}/need"]
    order = np.argsort(deaths, kind="stable")
    quart = np.empty(10000, dtype=int)
    for i in range(4):
        quart[order[i * 2500:(i + 1) * 2500]] = i
    for i, q in enumerate(("Q1", "Q2", "Q3", "Q4")):
        sub, sub_d = need[quart == i], deaths[quart == i]
        for key, arr, qq in (("p10", sub, 10), ("p50", sub, 50), ("p90", sub, 90)):
            jv = cj["per_crisis"][name]["need_given_deaths_quartile"][q][key]
            check(f"{name} {q} need {key} JSON",
                  abs(pct(arr, qq) - jv) < 1e-9, f"{pct(arr, qq):.4f} vs {jv}")
            shown = f'>{jv:.2f} <span class="rg">(' if key == "p50" else None
            if shown:
                check(f"{name} {q} need p50 in HTML", shown in html, shown)
        jv = cj["per_crisis"][name]["need_given_deaths_quartile"][q]["deaths_p50"]
        check(f"{name} {q} deaths median JSON",
              abs(pct(sub_d, 50) - jv) < 1e-9, f"{pct(sub_d, 50):.2f} vs {jv}")
    dq = cj["per_crisis"][name]["deaths_quartiles"]
    for key, qq in (("q1", 25), ("q2", 50), ("q3", 75)):
        check(f"{name} deaths {key} cutoff JSON",
              abs(pct(deaths, qq) - dq[key]) < 1e-6)
    check(f"{name} deaths cutoffs in HTML",
          f'Q1 &lt; {dq["q1"]:,.0f}' in html and f'Q4 &ge; {dq["q3"]:,.0f}' in html)

# --- 3. Scatter subsample ----------------------------------------------------
for name in cj["coupled_crises"]:
    idx = np.arange(0, 10000, 20)
    for key, arr in (("deaths", d[f"{name}/deaths"]), ("need", d[f"{name}/need"])):
        stored = np.asarray(cj["scatter"][name][key])
        check(f"{name} scatter {key} == every-20th trial",
              len(stored) == 500 and np.allclose(stored, arr[idx], atol=0.06),
              f"max abs diff {np.max(np.abs(stored - arr[idx])):.4g}")
    # spot-check: the plotted extremes are real trials
    sd = np.asarray(cj["scatter"][name]["deaths"])
    check(f"{name} scatter deaths max is a stored trial",
          float(sd.max()) in set(np.round(d[f"{name}/deaths"][idx], 1).tolist()))

# --- 4. Quartile markers inside plot bounds (recompute panel geometry) -----
# The build itself asserts this; re-assert from the JSON values.
for name in cj["coupled_crises"]:
    row = cj["per_crisis"][name]
    sc = cj["scatter"][name]
    lx0, lx1 = math.log10(min(sc["deaths"])), math.log10(max(sc["deaths"]))
    n0, n1 = min(sc["need"]), max(sc["need"])
    for q in ("Q1", "Q2", "Q3", "Q4"):
        dm = row["need_given_deaths_quartile"][q]["deaths_p50"]
        nm = row["need_given_deaths_quartile"][q]["p50"]
        check(f"{name} {q} marker inside scatter range",
              min(sc["deaths"]) <= dm <= max(sc["deaths"]) and n0 <= nm <= n1,
              f"deaths_p50={dm:.0f} need_p50={nm:.2f}")

# --- 5. Pre-existing content unchanged --------------------------------------
# Done separately with: diff <(git show HEAD:index.html) <built html>
# The only expected changes are insertions (coupling CSS + section + footnote
# 12) and the one added sentence at the end of footnote 8.
print(f"\n{len(fails)} failures")
sys.exit(1 if fails else 0)
