#!/usr/bin/env python3
"""Compute the need-deaths coupling displays from the v2.2 SLURP trial arrays.

Everything here is computed from the coupled trial arrays in
humanitarian-needs-v2.2.slurp.json — never from quantile summaries.
Writes coupling-v3.json (the numbers the page displays) and prints a
verification report.
"""
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
SLURP = HERE / "humanitarian-needs-v2.2.slurp.json"
OUT = HERE / "coupling-v3.json"

CRISES = ["Sudan", "Yemen", "Myanmar", "DR Congo", "South Sudan",
          "Chad", "Colombia", "Burkina Faso",
          "Afghanistan", "Syria", "Ukraine", "Haiti", "Gaza & OPT", "Venezuela"]


def load():
    s = json.load(open(SLURP))
    assert s["PM_Trials"] == 10000, s["PM_Trials"]
    d = {}
    for sip in s["sips"]:
        name = sip["name"]
        vals = np.asarray(sip["arguments"]["value"], dtype=float)
        assert len(vals) == 10000, (name, len(vals))
        d[name] = vals
    return d


def is_constant(a):
    return float(a.min()) == float(a.max())


def pct(a, q):
    return float(np.percentile(a, q, method="linear"))


def main():
    d = load()
    coupled, excluded = [], {}
    for c in CRISES:
        deaths, need = d[f"{c}/deaths"], d[f"{c}/need"]
        dc, nc = is_constant(deaths), is_constant(need)
        if dc or nc:
            excluded[c] = ("both constant" if dc and nc else
                           "deaths constant" if dc else "need constant")
        else:
            coupled.append(c)
    print(f"coupled ({len(coupled)}): {', '.join(coupled)}")
    print(f"excluded ({len(excluded)}): {excluded}")

    rows = {}
    for c in coupled:
        deaths, need = d[f"{c}/deaths"], d[f"{c}/need"]
        rho, _ = spearmanr(deaths, need)
        # deaths quartiles (trial quartiles, linear interpolation)
        q1, q2, q3 = pct(deaths, 25), pct(deaths, 50), pct(deaths, 75)
        # quartile membership by rank: exact quarters of 10,000 trials
        order = np.argsort(deaths, kind="stable")
        quart = np.empty(10000, dtype=int)
        for i in range(4):
            quart[order[i * 2500:(i + 1) * 2500]] = i
        cond = {}
        for i, label in enumerate(["Q1", "Q2", "Q3", "Q4"]):
            sub = need[quart == i]
            sub_d = deaths[quart == i]
            assert len(sub) == 2500
            cond[label] = {"p10": pct(sub, 10), "p50": pct(sub, 50),
                           "p90": pct(sub, 90),
                           "deaths_p50": pct(sub_d, 50)}
        rows[c] = {
            "spearman": float(rho),
            "deaths_quartiles": {"q1": q1, "q2": q2, "q3": q3},
            "deaths_range": [float(deaths.min()), float(deaths.max())],
            "need_range": [float(need.min()), float(need.max())],
            "need_given_deaths_quartile": cond,
        }
        print(f"{c:12s} spearman={rho:.4f}  deaths Q1<{q1:,.0f} Q2<{q2:,.0f} "
              f"Q3<{q3:,.0f}  need|Q1 p50={cond['Q1']['p50']:.2f} "
              f"need|Q4 p50={cond['Q4']['p50']:.2f} "
              f"(Q4-Q1 p50 = {cond['Q4']['p50'] - cond['Q1']['p50']:+.2f}M)")

    vals = [rows[c]["spearman"] for c in coupled]
    print(f"mean spearman = {np.mean(vals):.4f}  min = {min(vals):.4f} "
          f"({coupled[int(np.argmin(vals))]})  max = {max(vals):.4f} "
          f"({coupled[int(np.argmax(vals))]})")
    print("Gaussian-copula expectation at rho=0.5: 6/pi*asin(0.25) = "
          f"{6 / np.pi * np.arcsin(0.25):.4f}")

    # Scatter subsample: every 20th trial -> 500 points per coupled crisis.
    # Verify the subsample keeps the extremes of each crisis.
    stride = 20
    scatter = {}
    for c in coupled:
        idx = np.arange(0, 10000, stride)
        deaths, need = d[f"{c}/deaths"], d[f"{c}/need"]
        sub_d, sub_n = deaths[idx], need[idx]
        scatter[c] = {"deaths": [round(float(v), 1) for v in sub_d],
                      "need": [round(float(v), 3) for v in sub_n]}
        print(f"{c:12s} scatter n={len(idx)} deaths range "
              f"{sub_d.min():,.0f}-{sub_d.max():,.0f} (full "
              f"{deaths.min():,.0f}-{deaths.max():,.0f})  need range "
              f"{sub_n.min():.2f}-{sub_n.max():.2f} (full "
              f"{need.min():.2f}-{need.max():.2f})")

    out = {"source": "humanitarian-needs-v2.2.slurp.json (10,000 trials)",
           "coupled_crises": coupled,
           "excluded": excluded,
           "spearman_mean": float(np.mean(vals)),
           "gaussian_expectation_rho_0.5": float(6 / np.pi * np.arcsin(0.25)),
           "per_crisis": rows,
           "scatter_stride": stride,
           "scatter": scatter}
    json.dump(out, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
