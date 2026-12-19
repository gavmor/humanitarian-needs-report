#!/usr/bin/env python3
"""Regenerate every page data file and the page itself, in one pass.

Single entry point for the humanitarian-needs-report build:

    SLURP v8 (input, NOT regenerated)
      ├─ compute_weighted_v9.py  ──▶ weighted-v9.json
      ├─ compute_coupling_v9.py  ──▶ coupling-v9.json
      ├─ make_ipc_gap_v9.py      ──▶ ipc-gap-v9.json   (recomputed from the
      │                                                 SLURP v8 trials;
      │                                                 ipc-gap-source.json
      │                                                 is a cross-check only
      │                                                 for DR Congo + South
      │                                                 Sudan; Afghanistan +
      │                                                 Haiti IPC numbers move
      │                                                 in v13)
      ├─ compute_one_picture_v11.py ──▶ one-picture-v11.json
      │                              (reads ipc-gap-v9.json + weighted-v9.json)
      └─ build_treemap_v13.py    ──▶ index.html
                         (reads acled-deaths-source.json for the ACLED
                          comparison material; the deaths dimension is the
                          combined UCDP + ACLED distribution, SLURP v8 /
                          spec v9 — see methodology-v10.md for the deaths
                          span and methodology-v13.md for the four
                          cross-vintage need spreads; v11's prose +
                          section order kept)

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
build-audit.md §5. To regenerate the SLURP from the spec, use rerun-slurp-v8
in the working directory (needs the sipkit checkout); that path is NOT part
of this build.

Known-stale inputs are surfaced in the build report only — no data value is
changed here (none are known at v13: mc-spec-v9.json's
fits.coefficients_file points at constrained-coeffs-v9.json, the file SLURP
v8 was built from; see verify_page.py WARN/VINTAGE).
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

SLURP = HERE / "humanitarian-needs-v2.8.slurp.json"
SPEC = HERE / "mc-spec-v9.json"
DATA_CSV = HERE / "data-v5.csv"
IPC_SOURCE = HERE / "ipc-gap-source.json"
ACLED_SOURCE = HERE / "acled-deaths-source.json"

# sha256 of the vendored IPC results (byte-identical to the working
# directory's scratch-ipc/ipc-gap-results.json at vendoring time, 2026-12-08).
# The vendored file is a hand-entered upstream: if it ever changes, that is a
# data decision, not a rebuild artifact — fail loudly instead of silently
# rebuilding the page on different IPC points.
IPC_SOURCE_SHA256 = (
    "36046866b682448141c669aa818df46e5b34a60b60e2fd1f90cfe21763673b0e")

# sha256 of the vendored ACLED figures (transcribed from the 2026-12-08
# digs in ~/workspace/humanitarian-treemap/scratch-two-deaths/ at
# vendoring time, 2026-12-08). Same rule as the IPC file: a change is a
# data decision, not a rebuild artifact — fail loudly.
ACLED_SOURCE_SHA256 = (
    "47fbf240669019c9bee7331b3c627ae8ab8a01a26e2cbd496402f122c1ec7d14")

GENERATORS = [
    ("weighted", ["python3", "compute_weighted_v9.py",
                  "humanitarian-needs-v2.8.slurp.json", "weighted-v9.json"]),
    ("coupling", ["python3", "compute_coupling_v9.py"]),
    ("ipc-gap", ["python3", "make_ipc_gap_v9.py"]),
    ("one-picture", ["python3", "compute_one_picture_v11.py"]),
    ("page", ["python3", "build_treemap_v13.py"]),
]

OUTPUTS = ["weighted-v9.json", "coupling-v9.json", "ipc-gap-v9.json",
           "one-picture-v11.json", "index.html"]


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

    Reads data-v5.csv; the page's seven percentages each match exactly one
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
          f"(sha256 {sha256(IPC_SOURCE)[:16]}…), {ACLED_SOURCE.name} "
          f"(sha256 {sha256(ACLED_SOURCE)[:16]}…)")
    print()
    print("KNOWN-STALE INPUTS (surfaced, not changed — see verify_page.py "
          "WARN/VINTAGE):")
    print("  - None known at v13: mc-spec-v9.json's fits.coefficients_file "
          "points at constrained-coeffs-v9.json, the file SLURP v8 was "
          "built from (slurp-v8-build-note.md).")
    print("  - Footnote-11 funding: the page states the mixed vintages "
          "(four as of about 1 December 2026; Colombia August 2026, "
          "South Sudan 4 September 2026, Haiti 26 July 2026):")
    for crisis, value, asof in funding_vintages():
        print(f"      {crisis}: {value}% (as of {asof})")
    print("  - The page links methodology-v13.md and methodology-v12.md "
          "and methodology-v11.md and methodology-v10.md and "
          "methodology-v5.md; methodology-v9.md is cited for the second "
          "count of deaths, methodology-v8.md for the three corrected "
          "need fits, methodology-v7.md for the Venezuela/Syria change.")
    print("  - IPC points' provenance is vendored in ipc-provenance.md "
          "(transcribed from need-sources-dig.md); the vendored "
          "ipc-gap-source.json carries the points, not their sources.")
    print("  - ACLED figures' provenance is vendored in "
          "acled-provenance.md (transcribed from the 2026-12-08 ACLED "
          "digs); acled-deaths-source.json carries the figures, windows, "
          "coverage classes and sources. Class A (full-year 2025, all "
          "event types, ACLED-published) is empty: no crisis has one.")
    print("  - IPC gap: DR Congo's 28.8M forecast through Dec 2026 was not "
          "used (ipc-gap-v9.json source string).")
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

    for path in (SLURP, SPEC, DATA_CSV, IPC_SOURCE, ACLED_SOURCE):
        if not path.exists():
            raise SystemExit(f"missing input: {path}")
    for script in ("compute_weighted_v9.py", "compute_coupling_v9.py",
                   "make_ipc_gap_v9.py", "compute_one_picture_v11.py",
                   "build_treemap_v13.py"):
        if not (HERE / script).exists():
            raise SystemExit(f"missing generator: {script}")
    if sha256(IPC_SOURCE) != IPC_SOURCE_SHA256:
        raise SystemExit(
            f"ipc-gap-source.json sha256 mismatch: got {sha256(IPC_SOURCE)}\n"
            f"expected {IPC_SOURCE_SHA256}\n"
            "The vendored IPC points changed — that is a data decision, "
            "not a rebuild artifact. Update the recorded hash deliberately "
            "or restore the vendored file.")
    if sha256(ACLED_SOURCE) != ACLED_SOURCE_SHA256:
        raise SystemExit(
            f"acled-deaths-source.json sha256 mismatch: got {sha256(ACLED_SOURCE)}\n"
            f"expected {ACLED_SOURCE_SHA256}\n"
            "The vendored ACLED figures changed — that is a data decision, "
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
