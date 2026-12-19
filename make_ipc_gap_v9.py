#!/usr/bin/env python3
"""Build ipc-gap-v9.json for the humanitarian-needs-report page by
recomputing the IPC gap from the SLURP v8 trial arrays — nothing is copied
from the v3 experiment results.

Inputs:
  SLURP         humanitarian-needs-v2.8.slurp.json (10,000 trials, seed 1956)
  IPC points    the seven IPC Phase 3+ counts and their source labels,
                verbatim from need-sources-dig.md via ipc-provenance.md
                (same values, same wording as ipc-gap-v5.json)
  vendored      ipc-gap-source.json — used ONLY as a cross-check for the
                two crises whose need trials are bit-identical to the v3
                SLURP (DR Congo, South Sudan): their recomputed numbers
                must match the experiment exactly. Sudan, Yemen and
                Myanmar moved in v8 (corrected need fits) and Afghanistan
                and Haiti move in v9 (cross-vintage need spreads), so
                their numbers are recomputed, not cross-checked.

Outputs: ipc-gap-v9.json in this repo, read by build_treemap_v13.py.

Method (unchanged from the experiment): IPC Phase 3+ counts as point SIPs
alongside the PiN trials; gap PiN - IPC computed trial by trial
(nearest-rank percentiles); P(IPC > PiN) = mean(PiN < IPC) over trials.

v9: Afghanistan's and Haiti's IPC numbers move — both gain fitted
cross-vintage need spreads in SLURP v8 (Afghanistan 21.9/22.9/22.9,
Haiti 6.0/6.4/6.4), so their gaps gain spread and Haiti's need lower
tail crosses its 5.82 IPC point in some trials (P(IPC > PiN) > 0 for
the first time). Gaza & OPT stays no_gap (Gaza-only IPC vs OPT-wide
PiN). The other five IPC crises' need trials are bit-identical to
SLURP v7. The v6 moves, all from
the corrected need fits: Yemen's crossing rate falls to
0.0% (its IPC point now sits below the entire sampled need range, whose
lower tail below 20M is gone); Sudan's single-trial crossing falls to
0.0%; Myanmar's upper percentiles and full range move; the summed gap
moves too. The negative-total-gap trial list is computed, not asserted —
it may be empty.
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

SLURP = HERE / "humanitarian-needs-v2.8.slurp.json"
# Vendored v3 experiment results — cross-check only, for the two crises
# whose need trials did not move (see module docstring).
VENDORED = HERE / "ipc-gap-source.json"

# IPC source labels, verbatim from need-sources-dig.md via
# ipc-as-sips-experiment.md — vendored in ipc-provenance.md (same values,
# same wording). Midpoint flags mark the two IPC points that are
# midpoints of two published counts, not single published figures.
IPC_META = {
    "Afghanistan": {"ipc_point": 17.4,
                    "source": "WFP/IPC, lean season 2025\u201326",
                    "midpoint": None},
    "Sudan": {"ipc_point": 19.5,
              "source": "IPC Special Report, Jun 2026, Feb\u2013May 2026",
              "midpoint": None},
    "Yemen": {"ipc_point": 18.1,
              "source": "IPC, \u201cneed food assistance\u201d (~18.1M in the dig)",
              "midpoint": None},
    "Myanmar": {"ipc_point": 12.85,
                "source": "Midpoint of 12.4\u201313.3M (WFP 12.4M / 13.3M "
                          "\u201cfacing hunger\u201d)",
                "midpoint": [12.4, 13.3]},
    "DR Congo": {"ipc_point": 26.5,
                 "source": "IPC Phase 3+ (28.8M forecast through Dec 2026 "
                           "not used)",
                 "midpoint": None},
    "South Sudan": {"ipc_point": 7.8,
                    "source": "IPC, Apr\u2013Jul 2026", "midpoint": None},
    "Haiti": {"ipc_point": 5.82,
              "source": "Midpoint of 5.7\u20135.94M (IPC / FEWS NET)",
              "midpoint": [5.7, 5.94]},
}

# Crises whose need trials are bit-identical to the v3 SLURP, so the
# recomputed gap numbers must match the vendored experiment exactly.
UNCHANGED = ("DR Congo", "South Sudan")

# No gap by design — reported, not computed. No numbers here are displayed
# as gaps; the IPC figures are shown as reported counts.
NO_GAP = {
    "Gaza & OPT": {"ipc_point": 1.4,
                   "source": "IPC Phase 3+ in Gaza, Jul\u2013Dec 2026",
                   "reason": "Gaza-only; the model\u2019s PiN is OPT-wide "
                             "(3.6M) with no Gaza-only PiN SIP, so a gap "
                             "would mix geographies."},
    "Venezuela": {"ipc_point": None,
                  "source": "3.0\u20133.49M is food assistance "
                            "post-earthquake, not IPC Phase 3+",
                  "reason": "No IPC figure exists in the dig; the "
                            "3.0\u20133.49M figure is a different quantity "
                            "and was not used."},
}


def pct(a, p):
    """Nearest-rank percentile, p in (0,100) — the experiment's method."""
    s = np.sort(a)
    return float(s[int(np.ceil(p / 100.0 * len(s))) - 1])


def main():
    slurp = json.load(open(SLURP))
    assert slurp["PM_Trials"] == 10000 and str(slurp["version"]) == "8"
    need = {s["name"][:-5]: np.asarray(s["arguments"]["value"], dtype=float)
            for s in slurp["sips"] if s["name"].endswith("/need")}
    vendored = json.load(open(VENDORED))

    out = {"per_crisis": {}, "summed_gap": {}, "checks": {}, "no_gap": NO_GAP,
           "meta": {"slurp": "humanitarian-needs-v2.8.slurp.json",
                    "trials": 10000, "seed": 1956,
                    "method": "IPC Phase 3+ counts as point SIPs alongside "
                              "the v8 PiN trials; gap PiN - IPC computed "
                              "trial by trial (nearest-rank percentiles). "
                              "Recomputed from the SLURP v8 trials — no "
                              "copied results file."}}

    # Per-crisis numbers, recomputed from the SLURP v8 trials.
    gaps = {}
    for c in sorted(IPC_META):
        pin, ipc = need[c], IPC_META[c]["ipc_point"]
        gap = pin - ipc
        gaps[c] = gap
        entry = {"ipc_point": ipc,
                 "pin_p10": pct(pin, 10), "pin_p50": pct(pin, 50),
                 "pin_p90": pct(pin, 90),
                 "gap_p10": pct(gap, 10), "gap_p50": pct(gap, 50),
                 "gap_p90": pct(gap, 90),
                 "p_ipc_gt_pin": float(np.mean(pin < ipc)),
                 "source": IPC_META[c]["source"],
                 "midpoint": IPC_META[c]["midpoint"],
                 "pin_min": float(np.min(pin)),
                 "pin_max": float(np.max(pin))}
        if c in UNCHANGED:
            # Cross-check against the vendored v3 experiment: identical
            # need trials must give identical gap numbers.
            r = vendored["per_crisis"][c]
            for key in ("pin_p10", "pin_p50", "pin_p90", "gap_p10",
                        "gap_p50", "gap_p90", "p_ipc_gt_pin"):
                assert abs(entry[key] - r[key]) < 1e-9, (c, key)
            assert abs(entry["ipc_point"] - r["ipc_point"]) < 1e-9, c
        else:
            # Moved by design in v8 — only the IPC point itself must match
            # the vendored experiment (the counts did not change).
            assert abs(entry["ipc_point"]
                       - vendored["per_crisis"][c]["ipc_point"]) < 1e-9, c
        out["per_crisis"][c] = entry

    # Summed gap, recomputed trial by trial.
    total_gap = np.sum(np.vstack([gaps[c] for c in sorted(gaps)]), axis=0)
    sg = {"p10": pct(total_gap, 10), "p50": pct(total_gap, 50),
          "p90": pct(total_gap, 90),
          "sum_of_medians": float(sum(pct(gaps[c], 50) for c in gaps)),
          "sum_of_p10s": float(sum(pct(gaps[c], 10) for c in gaps)),
          "sum_of_p90s": float(sum(pct(gaps[c], 90) for c in gaps)),
          "p_total_gap_lt_0": float(np.mean(total_gap < 0)),
          "summed_ipc_points": float(sum(IPC_META[c]["ipc_point"]
                                          for c in IPC_META)),
          "summed_pin_p50s": float(sum(out["per_crisis"][c]["pin_p50"]
                                       for c in out["per_crisis"]))}
    sg["median_minus_sum_of_medians"] = sg["p50"] - sg["sum_of_medians"]
    # Every trial where the total gap goes negative — computed, not
    # asserted: v5 had exactly one; v8 may have none.
    neg = np.where(total_gap < 0)[0]
    sg["negative_trials"] = [
        {"trial": int(i), "total_gap": float(total_gap[i])} for i in neg]
    out["summed_gap"] = sg

    # Cross-crisis need correlation over the truly varying need SIPs
    # (constants identified by unique-value count — std of a constant
    # array is ~1e-15, not 0.0).
    varying = [need[c] for c in sorted(need) if len(np.unique(need[c])) > 1]
    corr = np.corrcoef(np.vstack(varying))
    off = corr[~np.eye(len(varying), dtype=bool)]
    out["checks"] = {"cross_crisis_need_corr": {
        "min": float(off.min()), "max": float(off.max()),
        "mean": float(off.mean())}}

    with open(HERE / "ipc-gap-v9.json", "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("wrote ipc-gap-v9.json")
    for c in sorted(out["per_crisis"]):
        r = out["per_crisis"][c]
        print(f"{c:12s} PiN {r['pin_p10']:.2f}/{r['pin_p50']:.2f}/{r['pin_p90']:.2f} "
              f"IPC {r['ipc_point']:.2f} gap {r['gap_p10']:.2f}/{r['gap_p50']:.2f}/"
              f"{r['gap_p90']:.2f} P(IPC>PiN) {r['p_ipc_gt_pin']:.4f}")
    print(f"summed gap P10 {sg['p10']:.2f} P50 {sg['p50']:.2f} P90 {sg['p90']:.2f} "
          f"P(total<0) {sg['p_total_gap_lt_0']:.4f} "
          f"negative trials: {len(sg['negative_trials'])}")
    print(f"cross-crisis need corr {off.min():+.4f} to {off.max():+.4f} "
          f"({len(varying)} varying SIPs)")


if __name__ == "__main__":
    main()
