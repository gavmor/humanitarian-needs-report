#!/usr/bin/env python3
"""Build ipc-gap-v5.json for the humanitarian-needs-report page from the
IPC-as-SIPs experiment results — numbers are copied from the results JSON,
never transcribed by hand.

Inputs:
  results JSON  ipc-gap-source.json (vendored copy of
                scratch-ipc/ipc-gap-results.json from the working directory,
                byte-identical — sha256
                36046866b682448141c669aa818df46e5b34a60b60e2fd1f90cfe21763673b0e;
                written by scratch-ipc/ipc-gap.py from
                humanitarian-needs-v2.3.slurp.json, 10,000 trials, seed 1956)
  SLURP         humanitarian-needs-v2.3.slurp.json (only for the single
                negative-total-gap trial: its index and total gap, which the
                results JSON does not carry at trial level)

Outputs: ipc-gap-v5.json in this repo, read by build_treemap_v5.py.

IPC source strings and midpoint flags are prose metadata, transcribed from
need-sources-dig.md and vendored in ipc-provenance.md (same values, same
wording); they carry no numbers the page displays, so they are the only
hand-authored part of this file. Every displayed number comes from the
results JSON.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# Vendored in-repo copy of the experiment results (see module docstring).
# The step used to read the working directory's scratch-ipc/ipc-gap-results.json;
# vendoring it makes the whole page build repo-contained.
RESULTS = HERE / "ipc-gap-source.json"
SLURP = HERE / "humanitarian-needs-v2.3.slurp.json"

# IPC source labels, verbatim from need-sources-dig.md via
# ipc-as-sips-experiment.md — vendored in ipc-provenance.md (same values,
# same wording). Midpoint flags mark the two IPC points that are
# midpoints of two published counts, not single published figures.
IPC_META = {
    "Afghanistan": {"source": "WFP/IPC, lean season 2025\u201326",
                    "midpoint": None},
    "Sudan": {"source": "IPC Special Report, Jun 2026, Feb\u2013May 2026",
              "midpoint": None},
    "Yemen": {"source": "IPC, \u201cneed food assistance\u201d (~18.1M in the dig)",
              "midpoint": None},
    "Myanmar": {"source": "Midpoint of 12.4\u201313.3M (WFP 12.4M / 13.3M "
                          "\u201cfacing hunger\u201d)",
                "midpoint": [12.4, 13.3]},
    "DR Congo": {"source": "IPC Phase 3+ (28.8M forecast through Dec 2026 "
                           "not used)",
                 "midpoint": None},
    "South Sudan": {"source": "IPC, Apr\u2013Jul 2026", "midpoint": None},
    "Haiti": {"source": "Midpoint of 5.7\u20135.94M (IPC / FEWS NET)",
              "midpoint": [5.7, 5.94]},
}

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
    res = json.load(open(RESULTS))
    slurp = json.load(open(SLURP))
    assert slurp["PM_Trials"] == 10000 and str(slurp["version"]) == "3"
    need = {s["name"][:-5]: np.asarray(s["arguments"]["value"], dtype=float)
            for s in slurp["sips"] if s["name"].endswith("/need")}

    out = {"per_crisis": {}, "summed_gap": {}, "checks": {}, "no_gap": NO_GAP,
           "meta": {"results_json": "scratch-ipc/ipc-gap-results.json",
                    "slurp": "humanitarian-needs-v2.3.slurp.json",
                    "trials": 10000, "seed": 1956,
                    "method": "IPC Phase 3+ counts as point SIPs alongside "
                              "the v3 PiN trials; gap PiN - IPC computed "
                              "trial by trial (nearest-rank percentiles)."}}

    # Per-crisis numbers: copied verbatim from the results JSON, then
    # cross-checked against the SLURP trials right here so a stale or
    # mistyped results file fails loudly instead of reaching the page.
    gaps = {}
    for c in sorted(res["per_crisis"]):
        r = res["per_crisis"][c]
        pin, ipc = need[c], r["ipc_point"]
        gap = pin - ipc
        gaps[c] = gap
        for key, arr, q in (("pin_p10", pin, 10), ("pin_p50", pin, 50),
                            ("pin_p90", pin, 90), ("gap_p10", gap, 10),
                            ("gap_p50", gap, 50), ("gap_p90", gap, 90)):
            assert abs(pct(arr, q) - r[key]) < 1e-9, (c, key)
        assert abs(float(np.mean(pin < ipc)) - r["p_ipc_gt_pin"]) < 1e-9, c
        entry = dict(r)
        entry["source"] = IPC_META[c]["source"]
        entry["midpoint"] = IPC_META[c]["midpoint"]
        # Tails named in the page prose (Yemen/Sudan lower tail, DRC upper
        # tail) — from the SLURP trials, not the experiment note.
        entry["pin_min"] = float(np.min(pin))
        entry["pin_max"] = float(np.max(pin))
        out["per_crisis"][c] = entry

    # Summed gap: copied verbatim, cross-checked against the SLURP.
    total_gap = np.sum(np.vstack([gaps[c] for c in sorted(gaps)]), axis=0)
    s = res["summed_gap"]
    for key, q in (("p10", 10), ("p50", 50), ("p90", 90)):
        assert abs(pct(total_gap, q) - s[key]) < 1e-9, key
    assert abs(float(np.mean(total_gap < 0)) - s["p_total_gap_lt_0"]) < 1e-9
    assert abs(sum(pct(gaps[c], 50) for c in gaps) - s["sum_of_medians"]) < 1e-9
    out["summed_gap"] = dict(s)
    out["summed_gap"]["summed_ipc_points"] = sum(
        res["per_crisis"][c]["ipc_point"] for c in res["per_crisis"])
    out["summed_gap"]["summed_pin_p50s"] = sum(
        res["per_crisis"][c]["pin_p50"] for c in res["per_crisis"])
    # The one trial where the total gap goes negative — its index and value,
    # from the SLURP (the results JSON carries only the share, 0.0001).
    neg = np.where(total_gap < 0)[0]
    assert len(neg) == 1, neg
    out["summed_gap"]["negative_trials"] = [
        {"trial": int(neg[0]), "total_gap": float(total_gap[neg[0]])}]

    out["checks"] = dict(res["checks"])

    with open(HERE / "ipc-gap-v5.json", "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("wrote ipc-gap-v5.json")
    for c in sorted(out["per_crisis"]):
        r = out["per_crisis"][c]
        print(f"{c:12s} PiN {r['pin_p10']:.2f}/{r['pin_p50']:.2f}/{r['pin_p90']:.2f} "
              f"IPC {r['ipc_point']:.2f} gap {r['gap_p10']:.2f}/{r['gap_p50']:.2f}/"
              f"{r['gap_p90']:.2f} P(IPC>PiN) {r['p_ipc_gt_pin']:.4f}")
    sg = out["summed_gap"]
    print(f"summed gap P10 {sg['p10']:.2f} P50 {sg['p50']:.2f} P90 {sg['p90']:.2f} "
          f"P(total<0) {sg['p_total_gap_lt_0']:.4f} "
          f"negative trial {sg['negative_trials'][0]['trial']} "
          f"gap {sg['negative_trials'][0]['total_gap']:.2f}")


if __name__ == "__main__":
    main()
