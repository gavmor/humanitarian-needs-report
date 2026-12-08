#!/usr/bin/env python3
"""Regenerate every page data file and the page itself, in one pass.

Single entry point for the humanitarian-needs-report build:

    SLURP v4 (input, NOT regenerated)
      ├─ compute_weighted_v5.py  ──▶ weighted-v5.json
      ├─ compute_coupling_v5.py  ──▶ coupling-v5.json
      ├─ make_ipc_gap_v5.py      ──▶ ipc-gap-v5.json   (reads ipc-gap-source.json)
      ├─ compute_one_picture_v7.py ──▶ one-picture-v7.json
      │                              (reads ipc-gap-v5.json + weighted-v5.json)
      └─ build_treemap_v7.py     ──▶ index.html

Run:  python3 rebuild_all.py [--skip-page] [--report-only]
  --skip-page    regenerate the three JSON data files but not index.html
  --report-only  do not regenerate anything; print the build report for the
                 current files (SLURP identity, spec version, known staleness)

Determinism: every generator is byte-deterministic for fixed inputs (no clock,
no randomness — the page builder's BUILT_DATE is a literal). Re-running this
script on unchanged inputs reproduces all four outputs byte-for-byte.

The SLURP itself is an INPUT, not regenerated: its coherence id is freshly
random on every run by design (CoherenceId::fresh_stored() in rerun-slurp-v4),
so regenerating it would change the file without changing any trial. See
build-audit.md §5. To regenerate the SLURP from the spec, use rerun-slurp-v4
in the working directory (needs the sipkit checkout); that path is NOT part
of this build.

Known-stale inputs are surfaced in the build report only — no data value is
changed here (e.g. the IPC section still reads ipc-gap-v5.json, computed
from the v3 SLURP's trials — but the seven IPC crises' trials are
bit-identical between SLURP v3 and v4, and the file regenerates
byte-identical; see verify_page.py WARN/VINTAGE).
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

SLURP = HERE / "humanitarian-needs-v2.4.slurp.json"
SPEC = HERE / "mc-spec-v5.json"
DATA_CSV = HERE / "data-v4.csv"
IPC_SOURCE = HERE / "ipc-gap-source.json"

# sha256 of the vendored IPC results (byte-identical to the working
# directory's scratch-ipc/ipc-gap-results.json at vendoring time, 2026-12-08).
# The vendored file is a hand-entered upstream: if it ever changes, that is a
# data decision, not a rebuild artifact — fail loudly instead of silently
# rebuilding the page on different IPC points.
IPC_SOURCE_SHA256 = (
    "36046866b682448141c669aa818df46e5b34a60b60e2fd1f90cfe21763673b0e")

GENERATORS = [
    ("weighted", ["python3", "compute_weighted_v5.py",
                  "humanitarian-needs-v2.4.slurp.json", "weighted-v5.json"]),
    ("coupling", ["python3", "compute_coupling_v5.py"]),
    ("ipc-gap", ["python3", "make_ipc_gap_v5.py"]),
    ("one-picture", ["python3", "compute_one_picture_v7.py"]),
    ("page", ["python3", "build_treemap_v7.py"]),
]

OUTPUTS = ["weighted-v5.json", "coupling-v5.json", "ipc-gap-v5.json",
           "one-picture-v7.json", "index.html"]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def slurp_identity():
    """Name / version / trials / coherence id of the SLURP input.

    The coherence id lives in every SIP's metadata and must agree across all
    56 SIPs; a disagreement means the file is not one coherent run.
    """
    s = json.load(open(SLURP))
    ids = {sip.get("metadata", {}).get("coherenceId") for sip in s["sips"]}
    if len(ids) != 1 or None in ids:
        raise SystemExit(f"SLURP coherence ids disagree or missing: {ids}")
    return {"name": s.get("name"), "version": str(s.get("version")),
            "trials": s.get("PM_Trials"), "coherence_id": ids.pop(),
            "sha256": sha256(SLURP)}


def funding_vintages():
    """(crisis, page value, as-of string) for the footnote-11 funding rows.

    Reads data-v4.csv; the page's seven percentages each match exactly one
    funding row per crisis, and that row's year field carries its vintage.
    """
    import csv
    import re
    page = {"Venezuela": 60.8, "Gaza & OPT": 49.5, "Chad": 49.0,
            "Colombia": 47.2, "Haiti": 38.8, "South Sudan": 35.7,
            "Burkina Faso": 31.7}
    rows = []
    with open(DATA_CSV, newline="") as f:
        for row in csv.DictReader(f):
            if row["figure"] != "funding coverage":
                continue
            crisis = row["crisis"]
            if crisis in page and float(row["value"]) == page[crisis]:
                m = re.search(r"as of (.+)$", row["year"])
                rows.append((crisis, page[crisis],
                             m.group(1) if m else row["year"]))
    return rows


def build_report(slurp, spec):
    """Print the build report: inputs, identity, and known staleness."""
    print("=" * 70)
    print("BUILD REPORT — humanitarian-needs-report")
    print("=" * 70)
    print(f"SLURP:            {SLURP.name}")
    print(f"  model name:     {slurp['name']}")
    print(f"  version:        {slurp['version']}")
    print(f"  trials:         {slurp['trials']}")
    print(f"  sha256:         {slurp['sha256']}")
    print(f"  coherence id:   {slurp['coherence_id']}")
    print(f"spec:             {SPEC.name} "
          f"(rho={spec['rho']}, seed={spec['seed']}, "
          f"trials={spec['trials']}, max_deaths={spec['max_deaths']})")
    print(f"data:             {DATA_CSV.name}, {IPC_SOURCE.name} "
          f"(sha256 {sha256(IPC_SOURCE)[:16]}…)")
    print()
    print("KNOWN-STALE INPUTS (surfaced, not changed — see verify_page.py "
          "WARN/VINTAGE):")
    print("  - The IPC section still reads ipc-gap-v5.json, generated by "
          "make_ipc_gap_v5.py from the v3 SLURP's trials. The seven IPC "
          "crises' trials are bit-identical between SLURP v3 and v4, the "
          "file regenerates byte-identical, and verify_page.py "
          "cross-checks it against the v4 trials — so this is a stale "
          "label, not stale data.")
    print("  - Footnote-11 funding: the page says 'As of about 1 December "
          "2026', but the matching data-v4.csv rows are older for 3 of 7:")
    for crisis, value, asof in funding_vintages():
        flag = "  <-- older than the footnote's claim" \
            if asof != "~1 Dec 2026" else ""
        print(f"      {crisis}: {value}% (as of {asof}){flag}")
    print("  - README.md still describes v4 as current "
          "(build_treemap_v4.py) and never mentions the v7 files.")
    print("  - The page links methodology-v7.md and methodology-v5.md; "
          "methodology-v4.md is cited only for the v4 Afghanistan change.")
    print("  - IPC points' provenance is need-sources-dig.md, which lives "
          "in the working directory, not this repo; the vendored "
          "ipc-gap-source.json carries the points, not their sources.")
    print("  - IPC gap: DR Congo's 28.8M forecast through Dec 2026 was not "
          "used (ipc-gap-v5.json source string).")
    print()
    for out in OUTPUTS:
        p = HERE / out
        print(f"  {out}: {p.stat().st_size} bytes  sha256 {sha256(p)}")
    print("=" * 70)


def run_step(label, cmd):
    print(f"--- {label}: {' '.join(cmd)}")
    r = subprocess.run(cmd, cwd=HERE, text=True, capture_output=True)
    sys.stdout.write(r.stdout)
    if r.stderr:
        sys.stderr.write(r.stderr)
    if r.returncode != 0:
        raise SystemExit(f"rebuild FAILED at step '{label}' "
                         f"(exit {r.returncode})")
    print(f"--- {label}: ok")


def main(argv):
    report_only = "--report-only" in argv
    skip_page = "--skip-page" in argv

    for path in (SLURP, SPEC, DATA_CSV, IPC_SOURCE):
        if not path.exists():
            raise SystemExit(f"missing input: {path}")
    for script in ("compute_weighted_v5.py", "compute_coupling_v5.py",
                   "make_ipc_gap_v5.py", "compute_one_picture_v7.py",
                   "build_treemap_v7.py"):
        if not (HERE / script).exists():
            raise SystemExit(f"missing generator: {script}")
    if sha256(IPC_SOURCE) != IPC_SOURCE_SHA256:
        raise SystemExit(
            f"ipc-gap-source.json sha256 mismatch: got {sha256(IPC_SOURCE)}\n"
            f"expected {IPC_SOURCE_SHA256}\n"
            "The vendored IPC points changed — that is a data decision, "
            "not a rebuild artifact. Update the recorded hash deliberately "
            "or restore the vendored file.")

    slurp = slurp_identity()
    spec = json.load(open(SPEC))

    if not report_only:
        steps = GENERATORS[:-1] if skip_page else GENERATORS
        for label, cmd in steps:
            run_step(label, cmd)

    build_report(slurp, spec)
    print("rebuild_all.py: done")


if __name__ == "__main__":
    main(sys.argv[1:])
