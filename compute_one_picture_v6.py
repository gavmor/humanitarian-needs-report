#!/usr/bin/env python3
"""Compute the one-picture scatter data from the v2.3 SLURP trial arrays.

Everything here is computed from the stored trial arrays in
humanitarian-needs-v2.3.slurp.json — never from quantile summaries.
Writes one-picture-v6.json (the numbers the page displays) and prints a
verification report.

v6: the scatter is the aggregate view of the coupling section — all 14
crises on one log-log plot, deaths (x) against need (y). Each crisis is a
cloud of its every-20th trial (500 points, as stored), a median marker
sized by median weighted need, and, for the seven crises with an IPC
food-insecurity count, a vertical segment from median PiN to the IPC
point. Venezuela is a single point in both dimensions, so one point is
stored (same rule as coupling-v4.json). No model change, no SLURP change:
Syria stays 16.5M, Venezuela stays 7.9M.

Medians are statistics.median of the 500-point subsample (not the
published full-trial P50s in weighted-v4.json): the marker sits at the
centre of the cloud as drawn. The subsample medians are cross-checked
against the published P50s in the report below — a few percent off is
expected for a 500-point subsample and is not an error.
"""
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLURP = HERE / "humanitarian-needs-v2.3.slurp.json"
IPC = HERE / "ipc-gap-v5.json"
PUB = HERE / "weighted-v4.json"
OUT = HERE / "one-picture-v6.json"

CRISES = ["Sudan", "Yemen", "Afghanistan", "Syria", "Myanmar", "DR Congo",
          "Ukraine", "South Sudan", "Haiti", "Gaza & OPT", "Chad",
          "Venezuela", "Colombia", "Burkina Faso"]

STRIDE = 20


def is_constant(a):
    """Point-valued at any precision the page displays.

    Afghanistan/Venezuela deaths are 332/2 plus float noise ~1e-13 from the
    metalog evaluation — twelve orders below the published figure. Exact
    float equality would call them varying; a 1e-9 relative tolerance calls
    them what they are: points. (Same rule as compute_coupling_v4.py.)
    """
    lo, hi = min(a), max(a)
    return hi - lo <= 1e-9 * max(1.0, abs(statistics.median(a)))


def main():
    slurp = json.load(open(SLURP))
    assert slurp["PM_Trials"] == 10000, slurp["PM_Trials"]
    sips = {s["name"]: s["arguments"]["value"] for s in slurp["sips"]}
    ipc = json.load(open(IPC))["per_crisis"]
    pub = {c["name"]: c for c in json.load(open(PUB))["crises"]}

    per_crisis = {}
    scatter = {}
    for c in CRISES:
        de = sips[c + "/deaths"][::STRIDE]
        ne = sips[c + "/need"][::STRIDE]
        we = sips[c + "/weighted"][::STRIDE]
        assert len(de) == 500 and len(ne) == 500 and len(we) == 500, c
        # Venezuela: 500 coincident points -> store 1 (same rule as
        # coupling-v4.json). The stored point is the rounded median, so the
        # single plotted dot sits exactly on the published figures.
        if is_constant(de) and is_constant(ne):
            pts = [(round(float(statistics.median(de)), 1),
                    round(float(statistics.median(ne)), 3))]
        else:
            pts = list(zip(de, ne))
        scatter[c] = {
            "deaths": [round(float(v), 1) for v, _ in pts],
            "need": [round(float(v), 3) for _, v in pts],
        }
        per_crisis[c] = {
            "deaths_median": statistics.median(de),
            "need_median": statistics.median(ne),
            "weighted_median": statistics.median(we),
            "ipc_point": ipc[c]["ipc_point"] if c in ipc else None,
        }

    # Marker radius: 4.0 + 9.0 * sqrt(w_med / WMAX), WMAX the largest
    # subsample weighted median across the 14 crises (draft rule, kept).
    wmax = max(r["weighted_median"] for r in per_crisis.values())
    for c in CRISES:
        r = per_crisis[c]
        r["radius"] = 4.0 + 9.0 * (r["weighted_median"] / wmax) ** 0.5

    print("Subsample median vs published P50 (full 10,000 trials)")
    worst = 0.0
    for c in CRISES:
        for key, got in (("deaths", per_crisis[c]["deaths_median"]),
                         ("need", per_crisis[c]["need_median"]),
                         ("weighted", per_crisis[c]["weighted_median"])):
            want = pub[c][key]["p50"]
            pct = 100.0 * (got - want) / want if want else 0.0
            worst = max(worst, abs(pct))
            flag = "  <-- CHECK" if abs(pct) > 5 else ""
            print(f"  {c:14s} {key:9s} plotted {got:10.2f}  "
                  f"published {want:10.2f}  {pct:+6.2f}%{flag}")
    print(f"  worst deviation: {worst:.2f}% "
          f"(subsample of 500; expect a few %)")
    n_seg = sum(1 for c in CRISES if per_crisis[c]["ipc_point"] is not None)
    print(f"  crises present: {len(per_crisis)} / 14; IPC segments: {n_seg}")
    assert len(per_crisis) == 14 and n_seg == 7

    out = {"source": "humanitarian-needs-v2.3.slurp.json (10,000 trials)",
           "stride": STRIDE,
           "scatter_note": ("every 20th trial (500 points) except Venezuela, "
                            "whose 10,000 trials coincide at a single point "
                            "(1 point stored)"),
           "per_crisis": per_crisis,
           "scatter": scatter}
    json.dump(out, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
