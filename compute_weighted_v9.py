#!/usr/bin/env python3
"""Compute weighted-v9.json from the v8 SLURP trial arrays.

Per-crisis P10/P50/P90 of need, deaths, multiplier and weighted area, plus
the joint totals (medians of the per-trial sums across crises, not sums of
medians) — same layout and rounding as weighted-v4.json.

v9: Haiti, Gaza & OPT and Afghanistan need cross-vintage spreads
(spec v9, SLURP v8; Syria's v12 spread unchanged) — Haiti 6.4 ->
(0.1, 6.0), (0.5, 6.4), (0.9, 6.4) (measured deterioration, median on
the current estimate); Gaza & OPT 3.6 -> (0.1, 3.3), (0.5, 3.6),
(0.9, 3.6) (whole step a West Bank reassessment, Gaza saturated at its
whole population 2.1M in both vintages — the spread does not measure
uncertainty about Gaza); Afghanistan 22.0 -> (0.1, 21.9), (0.5, 22.9),
(0.9, 22.9) (sharpened shock-based rescoping, median on the older
broader count). Deliberate relaxation of the same-vintage rule,
labelled cross-vintage. Only those three crises' cells and the totals
move; every other crisis must come out identical to weighted-v8.json
in every cell. Their deaths cells move slightly (same marginals,
copula-mixed uniforms). Ukraine stays the sole need-point.

Method check: run with the v2.2 SLURP and it must reproduce weighted-v3.json
byte-for-byte. The percentile method is "lower" (numpy's inverted_cdf):
"linear" disagrees in 4 cells (Sudan deaths P10, DR Congo deaths P90 and
weighted P90, weighted-total P10); "lower" reproduces v3 exactly.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CRISES = ["Sudan", "Yemen", "Afghanistan", "Syria", "Myanmar", "DR Congo",
          "Ukraine", "South Sudan", "Haiti", "Gaza & OPT", "Chad",
          "Venezuela", "Colombia", "Burkina Faso"]


def pcts(a):
    return {"p10": float(np.percentile(a, 10, method="lower")),
            "p50": float(np.percentile(a, 50, method="lower")),
            "p90": float(np.percentile(a, 90, method="lower"))}


def main(slurp_path, out_path):
    s = json.load(open(slurp_path))
    assert s["PM_Trials"] == 10000, s["PM_Trials"]
    d = {sip["name"]: np.asarray(sip["arguments"]["value"], dtype=float)
         for sip in s["sips"]}
    crises = []
    for c in CRISES:
        row = {"name": c}
        for var in ("need", "deaths", "multiplier", "weighted"):
            p = pcts(d[f"{c}/{var}"])
            row[var] = {k: (float(round(v)) if var == "deaths" else round(v, 2))
                        for k, v in p.items()}
        crises.append(row)
    totals = {}
    for var in ("need", "weighted"):
        tot = sum(d[f"{c}/{var}"] for c in CRISES)
        totals[var] = {k: round(v, 2) for k, v in pcts(tot).items()}
    out = {"crises": crises,
           "rho": 0.5,
           "seed": 1956,
           "totals": totals,
           "trials": 10000}
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(f"wrote {out_path}")
    afg = crises[2]
    assert afg["name"] == "Afghanistan"
    print("Afghanistan deaths", afg["deaths"], "weighted", afg["weighted"])
    print("totals", totals)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
