#!/usr/bin/env python3
"""Compute the need-deaths coupling displays from the v2.8 SLURP trial arrays.

Everything here is computed from the coupled trial arrays in
humanitarian-needs-v2.8.slurp.json — never from quantile summaries.
Writes coupling-v9.json (the numbers the page displays) and prints a
verification report.

v9: Haiti, Gaza & OPT and Afghanistan need cross-vintage spreads
(spec v9, SLURP v8; Syria's v12 spread unchanged) — Haiti (0.1, 6.0),
(0.5, 6.4), (0.9, 6.4), Gaza & OPT (0.1, 3.3), (0.5, 3.6), (0.9, 3.6)
(saturation caveat: the step is a West Bank reassessment, Gaza at its
whole population in both vintages), Afghanistan (0.1, 21.9),
(0.5, 22.9), (0.9, 22.9); deliberate relaxation of the same-vintage
rule, labelled cross-vintage. Each gains a Spearman of its own, so the
coupling goes from 10 coupled + 4 need-point to 13 coupled + 1
need-point (Ukraine, deliberately not fitted — its -14.6% step is
mostly redefinition). The ten previously coupled crises' Spearman must
come out identical to coupling-v8.json: their trial arrays are
bit-identical to SLURP v7.

A deaths-point crisis has no Spearman (undefined, not zero) and no
meaningful deaths quartiles: conditioning on a constant deaths figure
conditions on nothing, so every deaths-quartile cell of the conditional
table is the overall need distribution, and the quartile cut-offs are all
the point itself. No crisis is deaths-point in v9; the branch is kept
defensively.
"""
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
SLURP = HERE / "humanitarian-needs-v2.8.slurp.json"
OUT = HERE / "coupling-v9.json"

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
    """Point-valued at any precision the page displays.

    Afghanistan/Venezuela deaths are 332/2 plus float noise ~1e-13 from the
    metalog evaluation — twelve orders below the published figure. Exact float
    equality would call them varying; a 1e-9 relative tolerance calls them
    what they are: points.
    """
    lo, hi = float(a.min()), float(a.max())
    return hi - lo <= 1e-9 * max(1.0, abs(float(np.median(a))))


def pct(a, q):
    return float(np.percentile(a, q, method="linear"))


def cond_rows(deaths, need):
    """Need P10/P50/P90 + deaths median within each deaths quartile.

    Quartile membership by rank: exact quarters of the 10,000 trials.
    """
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
    return cond


def main():
    d = load()
    kinds, degenerate = {}, {}
    for c in CRISES:
        deaths, need = d[f"{c}/deaths"], d[f"{c}/need"]
        dc, nc = is_constant(deaths), is_constant(need)
        if dc and nc:
            kinds[c] = "both-points"
        elif nc:
            kinds[c] = "need-point"
        elif dc:
            kinds[c] = "deaths-point"
        else:
            kinds[c] = "coupled"
        if kinds[c] != "coupled":
            degenerate[c] = {
                "kind": kinds[c],
                "reason": ("need and deaths are both single published "
                           "figures (points)" if kinds[c] == "both-points" else
                           "need is a single published figure (point)"
                           if kinds[c] == "need-point" else
                           "deaths are a single published figure (point)"),
            }
    coupled = [c for c in CRISES if kinds[c] == "coupled"]
    print(f"coupled ({len(coupled)}): {', '.join(coupled)}")
    print(f"degenerate ({len(degenerate)}): {degenerate}")

    rows = {}
    for c in coupled:
        deaths, need = d[f"{c}/deaths"], d[f"{c}/need"]
        rho, _ = spearmanr(deaths, need)
        # deaths quartiles (trial quartiles, linear interpolation)
        q1, q2, q3 = pct(deaths, 25), pct(deaths, 50), pct(deaths, 75)
        cond = cond_rows(deaths, need)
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

    # Degenerate rows: no Spearman is computed for a constant (it is
    # undefined, not zero). need-point crises keep real deaths quartiles and a
    # flat conditional row; both-points crises are a single point in both
    # dimensions, with quartiles and range set to that point. A deaths-point
    # crisis keeps a real need range and a vertical scatter, but its
    # conditional row cannot be computed by ranking constant deaths: the
    # quartile split would be an arbitrary slice of the trial order. Every
    # quartile cell is the overall need distribution instead — conditioning
    # on a constant is no conditioning at all.
    for c in CRISES:
        if kinds[c] == "coupled":
            continue
        deaths, need = d[f"{c}/deaths"], d[f"{c}/need"]
        if kinds[c] == "deaths-point":
            deaths_c = round(float(np.median(deaths)))
            overall = {"p10": pct(need, 10), "p50": pct(need, 50),
                       "p90": pct(need, 90), "deaths_p50": deaths_c}
            row = {
                "kind": kinds[c],
                "spearman": None,
                "deaths_constant": deaths_c,
                "deaths_quartiles": {"q1": deaths_c, "q2": deaths_c,
                                     "q3": deaths_c},
                "deaths_range": [deaths_c, deaths_c],
                "need_range": [float(need.min()), float(need.max())],
                "need_given_deaths_quartile": {q: dict(overall) for q in
                                               ("Q1", "Q2", "Q3", "Q4")},
            }
            rows[c] = row
            print(f"{c:12s} {kinds[c]}: deaths = {deaths_c:,}; need "
                  f"{overall['p10']:.2f}/{overall['p50']:.2f}/"
                  f"{overall['p90']:.2f}M in every deaths quartile")
            continue
        need_c = float(need[0])
        cond = cond_rows(deaths, need)
        row = {
            "kind": kinds[c],
            "spearman": None,
            "deaths_range": [float(deaths.min()), float(deaths.max())],
            "need_range": [need_c, need_c],
            "need_constant": need_c,
            "need_given_deaths_quartile": cond,
        }
        if kinds[c] == "both-points":
            deaths_c = round(float(np.median(deaths)))
            row["deaths_constant"] = deaths_c
            row["deaths_quartiles"] = {"q1": deaths_c, "q2": deaths_c, "q3": deaths_c}
            row["deaths_range"] = [deaths_c, deaths_c]
        else:
            row["deaths_quartiles"] = {"q1": pct(deaths, 25),
                                       "q2": pct(deaths, 50),
                                       "q3": pct(deaths, 75)}
        rows[c] = row
        print(f"{c:12s} {kinds[c]}: need flat at {need_c}M; "
              f"deaths {'= ' + format(row['deaths_constant'], ',.0f') if kinds[c] == 'both-points' else 'varies'}")

    vals = [rows[c]["spearman"] for c in coupled]
    print(f"mean spearman = {np.mean(vals):.4f}  min = {min(vals):.4f} "
          f"({coupled[int(np.argmin(vals))]})  max = {max(vals):.4f} "
          f"({coupled[int(np.argmax(vals))]})")
    print("Gaussian-copula expectation at rho=0.5: 6/pi*asin(0.25) = "
          f"{6 / np.pi * np.arcsin(0.25):.4f}")

    # Scatter subsample: every 20th trial -> 500 points per crisis. A
    # deaths-point crisis would plot as a vertical line at its deaths
    # point (none in v9); a both-points crisis, if one ever recurred,
    # would collapse to its single point. Verify the subsample keeps the
    # extremes of each crisis.
    stride = 20
    scatter = {}
    for c in CRISES:
        deaths, need = d[f"{c}/deaths"], d[f"{c}/need"]
        if kinds[c] == "both-points":
            scatter[c] = {"deaths": [rows[c]["deaths_constant"]],
                          "need": [rows[c]["need_constant"]]}
            print(f"{c:12s} scatter n=1 single point "
                  f"({rows[c]['deaths_constant']:,.0f}, "
                  f"{rows[c]['need_constant']})")
            continue
        idx = np.arange(0, 10000, stride)
        sub_d, sub_n = deaths[idx], need[idx]
        scatter[c] = {"deaths": [round(float(v), 1) for v in sub_d],
                      "need": [round(float(v), 3) for v in sub_n]}
        print(f"{c:12s} scatter n={len(idx)} deaths range "
              f"{sub_d.min():,.0f}-{sub_d.max():,.0f} (full "
              f"{deaths.min():,.0f}-{deaths.max():,.0f})  need range "
              f"{sub_n.min():.2f}-{sub_n.max():.2f} (full "
              f"{need.min():.2f}-{need.max():.2f})")

    out = {"source": "humanitarian-needs-v2.8.slurp.json (10,000 trials)",
           "coupled_crises": coupled,
           "degenerate": degenerate,
           "spearman_mean": float(np.mean(vals)),
           "gaussian_expectation_rho_0.5": float(6 / np.pi * np.arcsin(0.25)),
           "per_crisis": rows,
           "scatter_stride": stride,
           "scatter_note": "every 20th trial (500 points per crisis)",
           "scatter": scatter}
    json.dump(out, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
