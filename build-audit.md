# Build-pipeline audit: humanitarian-needs-report, page v5

- **Audited:** `~/workspace/humanitarian-needs-report/`, HEAD `ade7358` (page v5), 2026-12-08
- **Method:** read every listed file in full; then re-ran each generator to `/tmp`
  and diffed against the committed file (byte-for-byte where stated). No repo
  file was modified; nothing was committed.
- **Headline:** every displayed number on the live page is either regenerated
  from the v3 SLURP by a runnable script or hand-typed prose that checks out
  against the data files. **Nothing on the page is patch-carried** — including
  the v4 coupling display, which contradicts the prior history (see §6).

## Verdict table

| Page figure / section | Producer script | Data file | Class |
|---|---|---|---|
| Treemap tiles (areas, P10 cores, P90 frames) | `build_treemap_v5.py` | `weighted-v4.json` | REGENERATED |
| Lede totals (180.9M need, 230.9M weighted) | `build_treemap_v5.py` | `weighted-v4.json` totals | REGENERATED |
| Legend table (need / deaths / × / weighted / sev. per crisis) | `build_treemap_v5.py` | `weighted-v4.json` + `META` dict in script | REGENERATED, except severity + driver columns (see below) |
| Severity scores (colour + "Sev." column) | hand-typed `META` dict in `build_treemap_v5.py` | none in repo for 9 of 14 | HAND-CARRIED |
| Driver one-liners in legend table | hand-typed `META` dict in `build_treemap_v5.py` | none anywhere | HAND-CARRIED |
| "The coupling, shown": 14 scatter panels | `build_treemap_v5.py` | `coupling-v4.json` | REGENERATED |
| Spearman table (8 values, mean 0.4792, expectation 0.4826) | `build_treemap_v5.py` | `coupling-v4.json` | REGENERATED |
| Need-given-deaths-quartile table (incl. flat degenerate rows) | `build_treemap_v5.py` | `coupling-v4.json` | REGENERATED |
| Coupling prose (lowest/highest Spearman, steepest P90 lifts) | `build_treemap_v5.py` (computed from JSON at build time) | `coupling-v4.json` | REGENERATED |
| IPC gap table + gap-range chart | `build_treemap_v5.py` | `ipc-gap-v5.json` | REGENERATED |
| IPC summed gap, negative trial 1374, cross-crisis corr | `build_treemap_v5.py` | `ipc-gap-v5.json` | REGENERATED |
| IPC prose (DRC 32 trials, Yemen "1 in 13", "everywhere else" medians) | `build_treemap_v5.py` (computed from JSON at build time, except Gaza/Venezuela no-gap paragraph) | `ipc-gap-v5.json` | REGENERATED, except no-gap paragraph HAND-CARRIED |
| Footnotes 1–12 ("What this chart does not show") | hand-typed template literals in `build_treemap_v5.py` | `data-v4.csv`, `weighted-v4.json`, `monotone-fit-impact.md` (work dir) | HAND-CARRIED |
| Sources paragraph + PNG-export citation | hand-typed `SOURCES_TEXT` literal in `build_treemap_v5.py` | — (names the data files) | HAND-CARRIED |
| Methodology docs (`methodology-v5.md`, `-v4.md`) | hand-written | `ipc-gap-v5.json`, `weighted-v4.json`, `coupling-v4.json` | HAND-CARRIED (values spot-checked, all match) |

## 1. Treemap, lede, legend table — REGENERATED

`build_treemap_v5.py` reads only three repo files (`weighted-v4.json`,
`coupling-v4.json`, `ipc-gap-v5.json`; stdlib only) and writes `index.html`.
Re-running it reproduces the live `index.html` **byte-for-byte** (verified
2026-12-08). Tile areas, P10 cores, P90 dashed frames, box labels, legend-table
cells and lede totals all come from `weighted-v4.json` (medians of per-trial
sums for the totals, not sums of medians).

`weighted-v4.json` itself is REGENERATED: `compute_weighted_v4.py
humanitarian-needs-v2.3.slurp.json <out>` reproduces it **byte-for-byte**
(percentile method `"lower"`). Its own cross-check also holds: the same
script run on the v2.2 SLURP reproduces `weighted-v3.json` byte-for-byte.

Two hand-typed exceptions inside the treemap section:

- **Severity scores and driver strings** live in the `META` dict at the top
  of `build_treemap_v5.py`. The 5 scores for the v2-added crises (Gaza 8.4,
  Chad 8.4, Venezuela 8.5, Colombia 8.5, Burkina Faso 8.4) are in
  `data-v4.csv` and match. The other 9 (Sudan 9.5, Myanmar 9.5, South Sudan
  9.5, Yemen 9.3, Afghanistan 9.2, DR Congo 9.2, Ukraine 9.1, Haiti 8.9,
  Syria 8.9) exist **only as prose** in `methodology-v2.md` ("Severity:
  replace the ACLED categories…") and as literals in the builders — in no
  machine-readable data file. The driver strings ("Army–RSF war; famine
  risk", etc.) exist nowhere else at all.
- **Lede prose claims** ("Sudan is by far the largest box; Ukraine carries
  the highest multiplier") are hand-typed sentences; both verified true
  against `weighted-v4.json` (Sudan weighted median 62.59M largest;
  Ukraine multiplier median 2.19 highest). The "boxes sum to 228.0M" in
  footnote 8 is hand-typed but checks out: the 14 weighted medians sum to
  227.98M; the joint weighted median is 230.91M.

## 2. "The coupling, shown" — REGENERATED

All three displays (14 scatter panels, Spearman table, conditional-quartile
table) plus the computed prose (lowest/highest Spearman, steepest P90 lifts)
are built from `coupling-v4.json` at build time; nothing is typed in.

`coupling-v4.json` is REGENERATED: re-running `compute_coupling_v4.py`
against `humanitarian-needs-v2.3.slurp.json` reproduces it **byte-for-byte**
(verified 2026-12-08; same for `coupling-v3.json` from the v2.2 SLURP via
`compute_coupling.py`). `verify_coupling_v4.py` independently recomputes
every displayed coupling number from the SLURP and checks it against the
JSON and the HTML: **0 failures**.

## 3. IPC gap section — REGENERATED (from 7 hand-entered IPC points)

`ipc-gap-v5.json` is REGENERATED: re-running `make_ipc_gap_v5.py` (with
output redirected to `/tmp`) reproduces it **byte-for-byte**. That script
copies per-crisis numbers from
`~/workspace/humanitarian-treemap/scratch-ipc/ipc-gap-results.json` and
asserts each one against the v2.3 SLURP trials before writing; the
negative-trial entry (trial 1374, −0.25M) and `pin_min`/`pin_max` are
computed from the SLURP directly.

The one hand-entry point is upstream: the 7 IPC point SIPs are typed as
literals in `scratch-ipc/ipc-gap.py` (Afghanistan 17.4, Sudan 19.5, Yemen
18.1, Myanmar 12.85 = midpoint of 12.4–13.3, DR Congo 26.5, South Sudan 7.8,
Haiti 5.82 = midpoint of 5.7–5.94), transcribed from `need-sources-dig.md`.
Everything downstream of those 7 numbers is computed, and
`verify_ipc_v5.py` recomputes the gaps, summed gap, correlations and chart
geometry from the SLURP and checks them against the JSON and HTML.

Hand-carried inside the IPC section: the IPC source strings and midpoint
flags (`IPC_META` in `make_ipc_gap_v5.py`, prose metadata — no displayed
numbers), the Gaza 1.4M / Venezuela no-IPC entries (`NO_GAP`, reported not
computed — the "3.6 − 1.4 = 2.2M" warning is prose), and the no-gap paragraph
in the builder.

## 4. Footnotes, sources, methodology — HAND-CARRIED (verified)

Footnotes 1–12, the sources paragraph, `SOURCES_TEXT` (PNG-export citation),
`BUILT_DATE`, and both methodology files are hand-written prose in the
builder / `.md` files. Samples checked against the data files, all correct:

- Footnote 1: Myanmar fitted P90 deaths 6,475 = `weighted-v4.json` Myanmar
  deaths P90; Afghanistan weighted 22.05–22.24M = `weighted-v4.json`.
- Footnote 3: Sudan fitted median 71,334 = `weighted-v4.json` Sudan deaths P50.
- Footnote 6: Ukraine multiplier P90 2.65 = `weighted-v4.json`.
- Footnote 11 funding: all 7 percentages are in `data-v4.csv` — **but with
  mixed vintages**: Venezuela 60.8, Chad 49.0, Gaza 49.5 and Burkina Faso 31.7
  are "~1 Dec 2026", while Colombia 47.2 is "Aug 2026", South Sudan 35.7 is
  "4 Sep 2026" and Haiti 38.8 is "26 Jul 2026". The footnote's "As of about
  1 December 2026" overstates the freshness of 3 of the 7 figures.
- Footnote 1 refit percentages (Myanmar deaths P10 +8.5% / P50 +7.2% / P90
  +4.3%, DR Congo deaths P50 +4.9%, Haiti +2.8%/+2.4%/+1.8%, "13 of 20
  dipped, worst drop 9,620", "sampled Spearman 0.34") come from
  `monotone-fit-impact.md` in the work dir — no repo data file carries them.
- `methodology-v5.md` results table matches `ipc-gap-v5.json` on every cell
  spot-checked (per-crisis gaps, summed 13.47/18.33/23.10M, trial 1374,
  sum-of-medians 18.09M, corr −0.015 to +0.017, summed IPC 107.97M).
- `methodology-v4.md` Afghanistan claims check out against
  `coupling-v4.json` (quartiles Q1 < 238 / median 331 / Q3 ≥ 514; scatter
  deaths 75–10,405; full-trial range 18–178,760 from the SLURP).

## 5. The SLURP itself — reproducible except for the coherence id

`humanitarian-needs-v2.3.slurp.json` (version 3) was produced by
`rerun-slurp-v3` (Rust, work dir) from `mc-spec-v4.json` +
`constrained-coeffs-v4.json`. Re-running the prebuilt binary to `/tmp`
reproduces **all 56 trial arrays byte-identically**; the only difference in
the whole file is the `metadata.coherenceId`, which is freshly random on
every run by design (`CoherenceId::fresh_stored()` in `main.rs`). The
committed id is `dedb9b40da3548d33ba964c6eba938392cd53bbbe28d8350325d32f66c2c0348`
(as stated in `methodology-v4.md`). Its verification block also passes on
the re-run (Spearman mean 0.4792, totals 209.50/230.91/245.24).

Only one fit changed v3 → v4: `Afghanistan/deaths` in
`constrained-coeffs-v4.json` (2-term → 3-term, coefficients
5.805/0.359/0.200; already monotone). `data-v4.csv` differs from
`data-v3.csv` in exactly 3 lines (Afghanistan low 180 / high 870 filled in;
Venezuela note corrected). Neither `data-v4.csv` nor `mc-spec-v4.json` is
read by the page builder — they are provenance/spec records.

## 6. Contradiction of the known history

**The v4 coupling display was NOT patched from `coupling-v3.json`.**
`coupling-v4.json` is byte-identical to a fresh run of
`compute_coupling_v4.py` on the v2.3 SLURP, and `verify_coupling_v4.py`
recomputes all of it from the SLURP (0 failures). The 8 coupled crises and
the 5 need-point degenerate crises are byte-identical to `coupling-v3.json`
because their trials are bit-identical between the v2.2 and v2.3 SLURPs;
only Afghanistan changed (both-points → need-point), exactly as the SLURP
change implies. The file was committed together with its generator at
`e594647`. Whatever patching happened, it left no trace in the committed
artifact: the file is regeneration-equivalent, and the regeneration path is
what should be trusted going forward.

## 7. Pipeline diagram (text)

```
data-v4.csv (80 rows, provenance only — NOT read by any builder)
mc-spec-v4.json + constrained-coeffs-v4.json
        │  rerun-slurp-v3  (Rust, work dir; sipkit crates/sipkit)
        ▼
humanitarian-needs-v2.3.slurp.json  (v3, 10,000 trials, 56 SIPs)  [repo + work dir, identical]
        ├─ compute_weighted_v4.py ──▶ weighted-v4.json ──────────┐
        ├─ compute_coupling_v4.py ──▶ coupling-v4.json ──────────┤
        │                                                          ▼
        │                                              build_treemap_v5.py ──▶ index.html (v5)
        │                                                          ▲
        └─ scratch-ipc/ipc-gap.py ──▶ scratch-ipc/ipc-gap-results.json
                        (7 hand-entered IPC points, from need-sources-dig.md)
                                │  make_ipc_gap_v5.py (asserts vs SLURP)
                                ▼
                         ipc-gap-v5.json ────────────────────────┘

Verification:  verify_coupling_v4.py (SLURP → JSON → HTML, 0 failures)
               verify_ipc_v5.py     (SLURP → results JSON → JSON → HTML; see §8)
               render_check.py     (WeasyPrint render check, repo index.html only)
```

## 8. Exact commands that currently build the page

Full rebuild from the spec (only needed if the model changes):

```sh
cd ~/workspace/humanitarian-treemap
./rerun-slurp-v3/target/release/rerun-slurp-v3 \
    mc-spec-v4.json /home/hatch/workspace/humanitarian-needs-report/humanitarian-needs-v2.3.slurp.json
# NOTE: rewrites the SLURP with a fresh random coherenceId; trial arrays identical.
# (Or `cargo run --release -- mc-spec-v4.json <out>`; needs the sipkit checkout at
#  ~/workspace/sipkit — path dependency in rerun-slurp-v3/Cargo.toml.)

cd ~/workspace/humanitarian-needs-report
python3 compute_weighted_v4.py humanitarian-needs-v2.3.slurp.json weighted-v4.json
python3 compute_coupling_v4.py            # writes coupling-v4.json
python3 ~/workspace/humanitarian-treemap/scratch-ipc/ipc-gap.py   # writes scratch-ipc/ipc-gap-results.json
python3 make_ipc_gap_v5.py                # writes ipc-gap-v5.json (reads scratch-ipc results + SLURP)
python3 build_treemap_v5.py               # writes index.html
python3 verify_coupling_v4.py
python3 verify_ipc_v5.py
python3 render_check.py /tmp/treemap-wide.pdf
```

Page-only rebuild (the normal case — everything it needs is committed):

```sh
cd ~/workspace/humanitarian-needs-report
python3 build_treemap_v5.py               # index.html, byte-deterministic
```

Older builders still run and reproduce their commits' pages byte-for-byte:
`python3 build_treemap_v4.py <out>` reproduces `e594647:index.html`;
`python3 build_treemap_v3.py <out>` reproduces `940caa0:index.html`
(not `957b85d`, which predates the coupling section). `verify_coupling.py`
(the v3 verifier) now fails 1 check against the v5 page — the Afghanistan
single-point note it looks for no longer exists; that verifier is stale,
not the page.

## 9. Staleness risks and findings

1. **Out-of-repo dependencies.** The page rebuild needs only the repo, but
   regenerating the data needs the work dir: `make_ipc_gap_v5.py` and
   `verify_ipc_v5.py` hardcode
   `/home/hatch/workspace/humanitarian-treemap/scratch-ipc/ipc-gap-results.json`;
   the SLURP regen needs `rerun-slurp-v3` + the sipkit checkout, and the
   fit provenance (`monotone-fit-analysis.py`, `export-constrained-coeffs-v4.py`,
   `scratch-afg/afg-range-impact.py`, `need-sources-dig.md`,
   `monotone-fit-impact.md`) lives only in the work dir. The repo is not
   self-contained for a from-scratch rebuild.
2. **`README.md` is stale.** It still describes v4 as current
   ("`build_treemap_v4.py` — rebuilds `index.html`") and never mentions
   `build_treemap_v5.py`, `make_ipc_gap_v5.py`, or `ipc-gap-v5.json`. Its
   "Rebuilding" section also omits the IPC step.
3. **Stale comments in the builders.** `build_treemap_v5.py` still says
   "Numbers come from weighted-v3.json" (line 16) and its coupling
   docstrings cite "coupling-v3.json" / "compute_coupling.py" (lines 462,
   572–573) while actually loading `coupling-v4.json`. Same stale refs in
   `build_treemap_v4.py` (lines 446, 556–557). The code is right; the
   comments name the wrong files.
4. **`mc-spec-v4.json` points at the wrong coefficients file.**
   `fits.coefficients_file` is `"constrained-coeffs.json"` (the v3 file);
   the v4 run actually used `constrained-coeffs-v4.json` (per
   `rerun-slurp-v3/src/main.rs` and `methodology-v4.md`).
5. **Verifiers assume a pre-commit HEAD.** `verify_ipc_v5.py` checks 6 and 7
   fail now that v5 is committed (`HEAD` is `ade7358`, not `e594647`, and
   the working tree is clean). Both are artifacts, not real failures:
   re-running check 6's strip logic against `e594647:index.html` passes
   byte-for-byte, confirming no v4 content moved. `verify_coupling.py`
   (v3) likewise fails 1 check only because the page is v5.
6. **Hand-carried numbers with no generator.** Severity scores for 9 of 14
   crises, all driver strings, all footnotes, the sources paragraph, the
   IPC source labels, and the funding-vintage wording exist only as
   literals in scripts/prose. A future data change that moves one of these
   (e.g. a new INFORM release, the Syria 16.5M → 15.6M revision noted as
   undecided in `methodology-v5.md`) will silently leave the page stale
   unless the literal is found by hand. The footnote-11 vintage mismatch
   (§4) is a live instance of this failure mode.
7. **No step re-checks the IPC points.** The 7 IPC values are typed once
   in `scratch-ipc/ipc-gap.py` and then copied verbatim downstream with
   asserts that only check internal consistency (results JSON vs SLURP),
   not the values against `need-sources-dig.md`. A typo at the hand-entry
   point would propagate undetected by any script in the pipeline.
