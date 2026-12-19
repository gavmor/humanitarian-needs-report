#!/usr/bin/env python3
"""Compute the one-picture scatter data from the v2.8 SLURP trial arrays.

Everything here is computed from the stored trial arrays in
humanitarian-needs-v2.8.slurp.json — never from quantile summaries.
Writes one-picture-v11.json (the numbers the page displays) and prints a
verification report.

v11: Haiti's, Gaza & OPT's and Afghanistan's needs are fitted
cross-vintage spreads (Haiti 6.0/6.4/6.4, Gaza & OPT 3.3/3.6/3.6 with
the saturation caveat, Afghanistan 21.9/22.9/22.9; Syria's v12 spread
unchanged), so their clouds gain vertical spread and Afghanistan's
median marker rises to ~22.8M; Ukraine's cloud stays a horizontal line
at 10.8M, the sole need-point. Everything else is bit-identical to
SLURP v7.
The scatter is the aggregate view of the coupling section — all 14
crises on one log-log plot, deaths (x) against need (y). Each crisis is a
cloud of its every-20th trial (500 points, as stored), a median marker
sized by median weighted need, and, for the seven crises with an IPC
food-insecurity count, a vertical segment from median PiN to the IPC
point. The deaths axis is now the combined violence-deaths distribution
(UCDP organised violence + ACLED political violence, S4 span): Syria's
and Myanmar's clouds stretch right to where the v9 ACLED diamonds sat,
and Venezuela is a real cloud (2-point fit, sampled 2–1,303,805) instead
of the vertical line at deaths = 2. No
crisis is a point in either dimension any more, so no crisis collapses to
a line or a single stored point.

Medians are statistics.median of the 500-point subsample (not the
published full-trial P50s in weighted-v9.json): the marker sits at the
centre of the cloud as drawn. The subsample medians are cross-checked
against the published P50s in the report below — a few percent off is
expected for a 500-point subsample and is not an error.
"""
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLURP = HERE / "humanitarian-needs-v2.8.slurp.json"
IPC = HERE / "ipc-gap-v9.json"
PUB = HERE / "weighted-v9.json"
OUT = HERE / "one-picture-v11.json"

CRISES = ["Sudan", "Yemen", "Afghanistan", "Syria", "Myanmar", "DR Congo",
          "Ukraine", "South Sudan", "Haiti", "Gaza & OPT", "Chad",
          "Venezuela", "Colombia", "Burkina Faso"]

STRIDE = 20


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
        # v8: no crisis collapses to a single point any more — Venezuela's
        # deaths are a point but its need varies, so its 500 trials are a
        # vertical cloud at deaths = 2, stored like every other crisis.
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

    out = {"source": "humanitarian-needs-v2.8.slurp.json (10,000 trials)",
           "stride": STRIDE,
           "scatter_note": "every 20th trial (500 points per crisis)",
           "per_crisis": per_crisis,
           "scatter": scatter}
    json.dump(out, open(OUT, "w"), indent=1)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
