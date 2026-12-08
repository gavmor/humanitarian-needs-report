#!/usr/bin/env python3
"""Build the humanitarian-needs treemap v7 as a self-contained HTML file.

v8 (this build): the corrected-need-fits rebuild, from SLURP v5
(humanitarian-needs-v2.5.slurp.json) and mc-spec-v6.json. Three need fits
are corrected to their sources (flagged-fit-point-fixes.md): Sudan's low
anchor 30.0 -> 30.4M (the exact 2025 figure), Yemen's unsourced low point
18.6M replaced by the 2026 HNRP revision 22.3M (the 2026-only spread
22.3/23.1M), Myanmar's P10 16.0 -> 16.2M and P90 20.0 -> 21.9M (the
scope-disagreement tail). Every other SIP is bit-identical to the v4
SLURP, so every other number on the page is unchanged; the totals move to
need 186.12M (180.00–194.56) and weighted 236.55M (215.04–252.73) at the
median. See methodology-v8.md.

Consequences, all handled here: Yemen's treemap band tightens to
22.70–23.75M weighted and Myanmar's P90 frame widens to 23.44M; the boxes
now sum to 232.4M at their medians. The coupling Spearman values are
identical to v7 (monotone refits preserve need rank order). The IPC
section moves too and is recomputed from the SLURP v5 trials
(make_ipc_gap_v6.py): Yemen's crossing falls to 0.00% — it is no longer a
crossing at all — Sudan's single crossing trial is gone, and the summed
gap has no negative trial; DR Congo still crosses in 99.68% of trials.
data-v5.csv closes the provenance gap: data-v4.csv had no people-in-need
rows at all for Sudan, Yemen or Myanmar.

v6 (previous build): a page addition only — the one-picture scatter, built from
one-picture-v6.json (compute_one_picture_v6.py, from the v2.3 SLURP's 10,000
trials + ipc-gap-v5.json). All 14 crises on one log-log plot, deaths against
need, as 500-trial clouds with median markers and IPC segments. No model
change, no SLURP change, no need-figure change: Syria stays 16.5M,
Venezuela stays 7.9M, the SLURP stays v3, and every v5 number on the page
is unchanged. The new section sits between the treemap legend and "The
coupling, shown" — the coupling section then reads as the per-crisis detail
of what the one picture shows in aggregate.

v5: the IPC-as-SIPs section, built from ipc-gap-v5.json (make_ipc_gap_v5.py,
from scratch-ipc/ipc-gap-results.json, itself computed from the v2.3 SLURP's
10,000 trials). No model change, no SLURP change, no need-figure change:
Syria stays 16.5M, Venezuela stays 7.9M, the SLURP stays v3, and every v4
number on the page is unchanged. The new section sits between "The coupling,
shown" and "What this chart does not show". See methodology-v5.md.

v4 spec (methodology-v4.md, mc-spec-notes.md):
- 14 crises (v1's ten + Chad, Venezuela, Colombia, Burkina Faso).
- Every crisis's deaths and need are FITTED DISTRIBUTIONS (sipkit metalogs,
  branch metalog-fit, 10,000 HDR trials, seed 1956, Gaussian copula rho=0.5),
  not single numbers. Numbers come from weighted-v3.json (Monte Carlo output);
  this script reads that file so the chart and the simulation cannot drift.
v4 (this build): same quantile points, seed, trials and rho as v3, except
  Afghanistan deaths, now the UCDP v26.1 low/best/high 180/332/870 as
  P10/P50/P90 instead of the point 332 (methodology-v4.md,
  afghanistan-range-impact.md). The 3-term fit needed no compromise — it was
  already monotone and hits all three points exactly. Afghanistan's weighted
  area is now 22.05M-22.24M (P10-P90) around the unchanged 22.09M median;
  the totals move under 0.1% in every cell. Everything else is v3: the
  monotone-constrained refit (13 of 20 v2 fits dipped, worst Myanmar deaths
  drop 9,620; sampled Spearman recovers to 0.48).
- Box area = MEDIAN weighted area. Weighted = need x (1 + deaths / 78,350),
  the v1 formula and denominator, kept for comparability. Consequence: the
  multiplier is no longer capped at 2.00 (Ukraine's median is 2.19).
- Each box carries an inner core at P10 area and an outer dashed frame at P90
  area, same centre. Venezuela has a visible core and frame since v7 (a distribution,
  not a point); Afghanistan's weighted P10-P90 band is 22.05M-22.24M, too
  narrow to draw at this scale — likewise the honest picture, not a bug.
- Colour = INFORM Severity Index (ACAPS, Sept 2026), a single numeric 0-10
  scale, rendered as a red ramp. Scores are stated on the box where they fit
  and in the legend table.
- All need figures are OCHA-family (GHO 2026 / HNRPs / HPC); the v1 blue
  outline distinction no longer applies and is dropped.
 - Coupling displays (Phase 3): a "The coupling, shown" section built from
  coupling-v6.json (compute_coupling_v6.py, from the SLURP trial arrays) —
  per-crisis deaths-vs-need scatters (every 20th trial, 500 per crisis),
  sampled Spearman per coupled crisis, and need P10/P50/P90 conditional on
  deaths quartile. All 14 crises appear: the five with a point-valued need
  (Syria, Ukraine, Haiti, Gaza & OPT, Afghanistan) plot as horizontal lines at
  that need (Spearman n/a, flat conditional rows), and Venezuela — its deaths
  a point, its need a distribution since v7 — as a vertical line at 2 deaths.
  No crisis is a point in both dimensions any more.
"""
import html
import json
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent

WEIGHTED = json.load(open(HERE / "weighted-v6.json"))
BY_NAME = {c["name"]: c for c in WEIGHTED["crises"]}
TOTALS = WEIGHTED["totals"]

# Coupling displays (Phase 3): computed from the stored SLURP trials by
# compute_coupling_v6.py — Spearman per coupled crisis, need conditional on
# deaths quartile, and a stride-20 scatter subsample. The build fails loudly
# if this file is absent, so the page can never silently show stale coupling
# numbers.
COUPLING = json.load(open(HERE / "coupling-v6.json"))

# IPC-as-SIPs gap (v6): IPC Phase 3+ counts as point SIPs alongside the v5
# PiN trials, gap PiN - IPC computed trial by trial. Generated by
# make_ipc_gap_v6.py from the SLURP v5 trials — recomputed, not copied from
# the v3 experiment results; the four crises whose need trials did not move
# are cross-checked against the vendored ipc-gap-source.json and match
# exactly. Never hand-typed. Three crises move in v8 (Sudan, Yemen,
# Myanmar); Yemen is no longer a crossing.
IPC_GAP = json.load(open(HERE / "ipc-gap-v6.json"))

# One-picture scatter (v6, data v8): all 14 crises on one log-log plot,
# deaths vs need, as stride-20 trial clouds with median markers and IPC
# segments. Generated by compute_one_picture_v8.py from the SLURP v5 trial
# arrays + ipc-gap-v6.json — never hand-typed. Venezuela is a vertical
# cloud at deaths = 2; Syria's need point is 15.6M. Sudan, Yemen and
# Myanmar clouds move with the corrected need fits.
ONE_PICTURE = json.load(open(HERE / "one-picture-v8.json"))

# Distinct colours per crisis (Tableau-ish, extended to 14) — the draft's
# palette, kept. The scatter colours are per-crisis identities, unrelated to
# the treemap's severity ramp: a crisis is recognised here by its colour and
# its label, not by its severity.
OP_COLORS = {
    "Sudan": "#1f77b4", "Yemen": "#ff7f0e", "Afghanistan": "#2ca02c",
    "Syria": "#d62728", "Myanmar": "#9467bd", "DR Congo": "#8c564b",
    "Ukraine": "#e377c2", "South Sudan": "#7f7f7f", "Haiti": "#bcbd22",
    "Gaza & OPT": "#17becf", "Chad": "#393b79", "Venezuela": "#637939",
    "Colombia": "#8c6d31", "Burkina Faso": "#843c39",
}

# name, INFORM Severity (ACAPS Sept 2026), driver
META = {
    "Sudan":       (9.5, "Army\u2013RSF war; famine risk"),
    "Yemen":       (9.3, "Civil war; Houthi escalation"),
    "Afghanistan": (9.2, "Chronic conflict and economic crisis"),
    "Syria":       (8.9, "Protracted war and recovery"),
    "Myanmar":     (9.5, "Civil war and earthquake"),
    "DR Congo":    (9.2, "M23 rebellion in the east; Ebola outbreak"),
    "Ukraine":     (9.1, "Full-scale invasion; deadliest war by combat deaths"),
    "South Sudan": (9.5, "Spillover from Sudan\u2019s war, flooding, hunger"),
    "Haiti":       (8.9, "Gang violence"),
    "Gaza & OPT":  (8.4, "War; famine conditions"),
    "Chad":        (8.4, "Refugee influx from Sudan; Sahel crisis"),
    "Venezuela":   (8.5, "Economic collapse; displacement"),
    "Colombia":    (8.5, "Armed conflict; displacement"),
    "Burkina Faso": (8.4, "Jihadist insurgency; displacement"),
}

W, H = 880, 600

# Chart identity, used for the figcaption-free <figure> metadata and for the
# filename of the PNG the download button produces.
CHART_TITLE = ("People needing humanitarian aid in 2026, "
               "weighted by 2025 conflict deaths")
CHART_SLUG = "humanitarian-needs-treemap-2026"

# Attribution carried by the PNG export only. These are literals, not derived
# from the clock: the build is byte-deterministic and datetime.now().year would
# silently invalidate that on 1 January. REPORT_YEAR is the year the chart is
# about (it is also inside CHART_TITLE and CHART_SLUG); BUILT_DATE matches the
# "Built ..." sentence in p.sources.
REPORT_YEAR = 2026
BUILT_DATE = "8 December 2026"
REPORT_URL = "https://www.gavmor.com/humanitarian-needs-report/"

# The citation block, verbatim from p.sources below (entities and <i> flattened
# to plain text). The PNG footer wraps this, so the exported image cites exactly
# what the page cites.
SOURCES_TEXT = (
    "Sources. People in need: OCHA Global Humanitarian Overview 2026 and "
    "country Humanitarian Needs and Response Plans / Humanitarian Programme "
    "Cycle data, via Concern Worldwide\u2019s 2026 ranking. 2025 conflict "
    "deaths: UCDP Country-Year Dataset on Organized Violence v26.1 "
    "(low/best/high per country), ACLED, IISS Armed Conflict Survey 2025, "
    "UN-verified counts (BINUH for Haiti). Severity: ACAPS INFORM Severity "
    "Index, September 2026. Method: per-crisis metalog distributions fitted "
    "from the source spread and sampled 10,000 times with the sipkit kernel "
    "(branch metalog-fit, HDR PRNG seed 1956, Gaussian copula rho 0.5); full "
    "data and fitted numbers in data-v5.csv, mc-spec-v6.json and "
    "weighted-v6.json. IPC Phase 3+ counts in the section above, with "
    "their sources, are in ipc-gap-v6.json, verified against "
    "ipc-provenance.md. Built "
    + BUILT_DATE + ". Supersedes the 8 December v7 chart."
)

# Page background (#faf7f2) is painted under the chart so the PNG is never
# transparent; 2x plus a 12px quiet margin on all four sides gives a 1808x2018
# export off the 880x600 SVG plus the 385-unit export-only legend band
# (see build_export_legend, which owns PNG_LEGEND_H).
PNG_BG = "#faf7f2"
PNG_SCALE = 2
PNG_PAD = 12

# Client-side PNG export. No chart library is in play here — the figure is
# hand-built inline SVG — so the native browser path is used end to end:
# XMLSerializer -> data: URL -> <img> -> <canvas> -> canvas.toBlob(). The SVG
# is self-contained (no external images, no web fonts), so the canvas is never
# tainted and no dependency is needed. Kept as a plain string, not part of the
# f-string template, so the JS braces need no escaping.
#
# The export is self-contained in the other sense too: the on-page legend is an
# HTML <aside> whose styling lives in page CSS and therefore does not survive
# XMLSerializer, so a legend + attribution band (build_export_legend) is parsed
# and appended to the DETACHED clone only. The live <svg> — and with it the
# on-screen and printed page — is never touched.
_CHART_DOWNLOAD_JS = r"""
(function () {
  'use strict';
  var SCALE = %(scale)d;
  var PAD = %(pad)d;
  var BG = '%(bg)s';
  var SVGNS = 'http://www.w3.org/2000/svg';
  var LEGEND_H = %(legend_h)s;
  var LEGEND_MARKUP = %(legend_markup)s;
  var figures = document.querySelectorAll('figure.chart');
  if (!figures.length) { return; }
  var probe = document.createElement('canvas');
  if (!probe.getContext || !probe.getContext('2d')) { return; }

  function svgSize(svg) {
    var w = parseFloat(svg.getAttribute('width'));
    var h = parseFloat(svg.getAttribute('height'));
    if (!w || !h) {
      var vb = (svg.getAttribute('viewBox') || '').split(/[\s,]+/);
      w = w || parseFloat(vb[2]);
      h = h || parseFloat(vb[3]);
    }
    return [w || 880, h || 600];
  }

  function save(blobOrUrl, name) {
    var a = document.createElement('a');
    var url = typeof blobOrUrl === 'string'
      ? blobOrUrl : URL.createObjectURL(blobOrUrl);
    a.href = url;
    a.download = name;
    a.rel = 'noopener';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    if (typeof blobOrUrl !== 'string') {
      setTimeout(function () { URL.revokeObjectURL(url); }, 10000);
    }
  }

  // Move the chart's own children into a nested <svg> viewport of exactly the
  // live chart's size. On the page the root viewBox clips everything outside
  // 880x600 (the P90 dashed frames overhang that edge by design); the export
  // grows the root viewBox to make room for the legend, which would otherwise
  // un-clip that overhang and leak stray marks into the gap below the treemap.
  // The nested viewport restores the page's clip, and because the legend is
  // appended AFTER this it sits outside the clip and still renders.
  function clipChart(clone, w, h) {
    var inner = document.createElementNS(SVGNS, 'svg');
    inner.setAttribute('x', '0');
    inner.setAttribute('y', '0');
    inner.setAttribute('width', w);
    inner.setAttribute('height', h);
    inner.setAttribute('viewBox', clone.getAttribute('viewBox') || ('0 0 ' + w + ' ' + h));
    inner.setAttribute('overflow', 'hidden');
    while (clone.firstChild) { inner.appendChild(clone.firstChild); }
    clone.appendChild(inner);
  }

  // Append the export-only legend/attribution band to a DETACHED clone.
  // Returns the user-space height it added, or 0 if it could not be built —
  // a failure here degrades to the previous chart-only PNG, never to no PNG.
  function appendLegend(clone) {
    if (!LEGEND_MARKUP || typeof DOMParser === 'undefined') { return 0; }
    var doc;
    try {
      doc = new DOMParser().parseFromString(
        '<svg xmlns="' + SVGNS + '">' + LEGEND_MARKUP + '</svg>',
        'image/svg+xml');
    } catch (e) { return 0; }
    if (!doc || !doc.documentElement) { return 0; }
    if (doc.getElementsByTagName('parsererror').length) { return 0; }
    var nodes = Array.prototype.slice.call(doc.documentElement.childNodes);
    if (!nodes.length) { return 0; }
    for (var i = 0; i < nodes.length; i++) {
      clone.appendChild(document.importNode(nodes[i], true));
    }
    return LEGEND_H;
  }

  function render(fig, done) {
    var svg = fig.querySelector('svg');
    if (!svg) { done('no chart found'); return; }
    var size = svgSize(svg);
    var clone = svg.cloneNode(true);
    clone.setAttribute('xmlns', SVGNS);
    // Keep the chart inside its own 880x600 viewport before the root viewBox
    // grows for the legend, so the export clips exactly as the page does.
    clipChart(clone, size[0], size[1]);
    // The legend is authored in the chart's own user units, directly below
    // y = size[1], so the clone grows in the viewBox as well as in the
    // width/height attributes. The live svg keeps 880x600 / '0 0 880 600'.
    var extra = appendLegend(clone);
    var outW = size[0];
    var outH = size[1] + extra;
    clone.setAttribute('width', outW);
    clone.setAttribute('height', outH);
    clone.setAttribute('viewBox', '0 0 ' + outW + ' ' + outH);
    // Opaque fill as the clone's first child, so the serialized SVG stands on
    // its own; the canvas fillRect below stays as belt and braces.
    var bg = document.createElementNS(SVGNS, 'rect');
    bg.setAttribute('x', '0');
    bg.setAttribute('y', '0');
    bg.setAttribute('width', outW);
    bg.setAttribute('height', outH);
    bg.setAttribute('fill', BG);
    clone.insertBefore(bg, clone.firstChild);
    var markup = new XMLSerializer().serializeToString(clone);
    var img = new Image();
    img.onload = function () {
      var canvas = document.createElement('canvas');
      canvas.width = Math.round((outW + PAD * 2) * SCALE);
      canvas.height = Math.round((outH + PAD * 2) * SCALE);
      var ctx = canvas.getContext('2d');
      ctx.fillStyle = BG;
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, PAD * SCALE, PAD * SCALE,
                    Math.round(outW * SCALE), Math.round(outH * SCALE));
      var name = (fig.getAttribute('data-chart-slug') || 'chart') + '.png';
      if (canvas.toBlob) {
        canvas.toBlob(function (blob) {
          if (!blob) { done('export failed'); return; }
          save(blob, name);
          done(null);
        }, 'image/png');
      } else {
        save(canvas.toDataURL('image/png'), name);
        done(null);
      }
    };
    img.onerror = function () { done('export failed'); };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(markup);
  }

  Array.prototype.forEach.call(figures, function (fig) {
    var btn = fig.querySelector('.dl-png');
    var status = fig.querySelector('.chart-status');
    if (!btn) { return; }
    btn.hidden = false;
    btn.addEventListener('click', function () {
      var label = btn.textContent;
      btn.disabled = true;
      btn.textContent = 'Preparing\u2026';
      if (status) { status.textContent = 'Preparing PNG\u2026'; }
      render(fig, function (err) {
        btn.disabled = false;
        btn.textContent = label;
        if (status) {
          status.textContent = err ? ('PNG ' + err) : 'PNG downloaded.';
          setTimeout(function () { status.textContent = ''; }, 6000);
        }
      });
    });
  });
}());
"""


def sev_color(score):
    """Red ramp: 8.0 -> #dc2626, 10.0 -> #450a0a. All 14 scores lie 8.4-9.5."""
    t = min(1.0, max(0.0, (score - 8.0) / 2.0))
    lo = (0xDC, 0x26, 0x26)
    hi = (0x45, 0x0A, 0x0A)
    rgb = tuple(round(lo[i] + (hi[i] - lo[i]) * t) for i in range(3))
    return "#%02x%02x%02x" % rgb


def darken(hexcol, f=0.62):
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (round(r * f), round(g * f), round(b * f))


def build_export_legend():
    """SVG markup for the export-only legend/attribution band, plus its height.

    The on-page legend is an HTML <aside> styled by page CSS, and page CSS does
    not travel with a serialized SVG, so the band is re-authored here in SVG
    with presentation attributes only (font-size, fill, font-family on the
    wrapping <g>) and no <foreignObject>, no <image>, no web fonts — the
    export canvas must stay untainted.

    Coordinates are the chart's own user units and start at y = H, i.e. the
    band hangs directly below the 880x600 treemap. The markup is appended to
    the DETACHED export clone only; it never enters the live DOM, so neither
    the screen rendering nor the print/PDF text changes.

    Every line is hard-wrapped at authoring time rather than fitted to measured
    text width: Georgia is absent on Linux and the substituted serif differs in
    metrics, so width-fitted layout would differ per machine. The 14-row
    severity table is deliberately left out — it restates chart data rather
    than explaining an encoding.
    """
    pal = sev_color(9.1)          # a mid-ramp fill, as used by Ukraine's box
    core = darken(pal)            # inner-core fill, exactly as on the chart
    ink, body, mute = "#1c1917", "#44403c", "#57534e"
    rule = "#d6d3d1"

    def n(v):
        return f"{v:g}"

    def esc(s):
        return html.escape(s, quote=False)

    def text(x, y, inner, size, fill, weight=None, extra=""):
        w = f' font-weight="{weight}"' if weight else ""
        return (f'<text x="{n(x)}" y="{n(y)}" font-size="{n(size)}" '
                f'fill="{fill}"{w}{extra}>{inner}</text>')

    def term(label, rest):
        """A bold lead-in term followed by plain prose, as in the page legend."""
        return (f'<tspan font-weight="700" fill="{ink}">{esc(label)}</tspan>'
                f'{esc(rest)}')

    # --- vertical rhythm ------------------------------------------------
    y_rule_top = H + 18
    y_head = y_rule_top + 26
    mark_top = y_head + 14
    mark_h = 40
    y_mark_label = mark_top + 58
    y_ramp = y_mark_label + 32
    y_f1 = y_ramp + 32
    y_f2 = y_f1 + 19
    y_rule_bot = y_f2 + 20
    y_title = y_rule_bot + 22
    y_url = y_title + 18
    y_src = y_url + 22
    src_lead = 15.0
    src_lines = textwrap.wrap(SOURCES_TEXT, width=118)
    bottom = y_src + (len(src_lines) - 1) * src_lead + 14
    legend_h = bottom - H

    cols = (0, 250, 500)
    box_w = 64

    parts = [
        '<defs><linearGradient id="exportRamp" x1="0" y1="0" x2="1" y2="0">'
        + "".join(
            f'<stop offset="{n(i / 4)}" stop-color="{sev_color(8.0 + i * 0.5)}"/>'
            for i in range(5)
        )
        + "</linearGradient></defs>",
        '<g font-family="Georgia, \'Times New Roman\', serif">',
        f'<line x1="0" y1="{n(y_rule_top)}" x2="{n(W)}" y2="{n(y_rule_top)}" '
        f'stroke="{rule}" stroke-width="1"/>',
        text(0, y_head, esc("HOW TO READ IT"), 15, ink, "700",
             ' letter-spacing="0.6"'),

        # 1. box = median weighted area
        f'<rect x="{n(cols[0])}" y="{n(mark_top)}" width="{n(box_w)}" '
        f'height="{n(mark_h)}" fill="{pal}" stroke="#ffffff" stroke-width="2"/>',
        text(cols[0], y_mark_label,
             term("Area", " \u2014 median weighted area"), 12.5, body),

        # 2. inner core = P10 area, same centre
        f'<rect x="{n(cols[1])}" y="{n(mark_top)}" width="{n(box_w)}" '
        f'height="{n(mark_h)}" fill="{pal}" stroke="#ffffff" stroke-width="2"/>',
        f'<rect x="{n(cols[1] + 12)}" y="{n(mark_top + 7.5)}" width="40" '
        f'height="25" fill="{core}" opacity="0.85"/>',
        text(cols[1], y_mark_label,
             term("Inner core", " \u2014 P10 area"), 12.5, body),

        # 3. dashed frame = P90 area, same centre
        f'<rect x="{n(cols[2])}" y="{n(mark_top - 5)}" width="80" height="50" '
        f'fill="none" stroke="#a8a29e" stroke-width="1" stroke-dasharray="4 3"/>',
        f'<rect x="{n(cols[2] + 8)}" y="{n(mark_top)}" width="{n(box_w)}" '
        f'height="{n(mark_h)}" fill="{pal}" stroke="#ffffff" stroke-width="2"/>',
        text(cols[2], y_mark_label,
             term("Dashed frame", " \u2014 P90 area"), 12.5, body),

        # 4. colour ramp
        text(0, y_ramp, "8.0", 13, body),
        f'<rect x="28" y="{n(y_ramp - 10)}" width="150" height="12" rx="2" '
        f'fill="url(#exportRamp)"/>',
        text(186, y_ramp, "10.0", 13, body),
        text(228, y_ramp,
             term("Colour", " \u2014 INFORM Severity Index (ACAPS, September "
                  "2026); all fourteen crises score 8.4\u20139.5 (Very High)"),
             13, body),

        # 5. the weighting formula
        text(0, y_f1, esc(
            "Weighted area = need \u00d7 (1 + deaths \u00f7 78,350) \u2014 "
            "78,350 is Ukraine\u2019s 2025 toll as counted by ACLED,"), 13, body),
        text(0, y_f2, esc(
            "the normaliser from v1, kept so the multipliers stay comparable. "
            "Ukraine\u2019s median multiplier is 2.19."), 13, body),

        # 6. attribution footer
        f'<line x1="0" y1="{n(y_rule_bot)}" x2="{n(W)}" y2="{n(y_rule_bot)}" '
        f'stroke="{rule}" stroke-width="1"/>',
        text(0, y_title, esc(CHART_TITLE), 12.5, ink, "700"),
        text(0, y_url, esc(f"{REPORT_URL} \u00b7 {REPORT_YEAR}"), 12, mute),
    ]
    parts += [
        text(0, y_src + i * src_lead, esc(line), 11.5, mute)
        for i, line in enumerate(src_lines)
    ]
    parts.append("</g>")
    return "".join(parts), legend_h


EXPORT_LEGEND_SVG, PNG_LEGEND_H = build_export_legend()

def _fmt_deaths(n):
    return f"{n:,.0f}"


def _fmt_need_tick(v, decimals):
    return f"{v:.{decimals}f}"


def build_scatter_panel(name, sev):
    """One small-multiple scatter: deaths (log x) vs need (linear y).

    Points are the stride-20 subsample stored in coupling-v3.json (every 20th
    trial, 500 per crisis, as stored). The dark dots joined by a line are the
    median deaths and median need within each deaths quartile, computed from
    all 10,000 trials. Axes span the plotted points.
    """
    import math
    row = COUPLING["per_crisis"][name]
    sc = COUPLING["scatter"][name]
    color = sev_color(sev)
    PW, PH = 440, 235
    ML, MR, MT, MB = 46, 10, 10, 34
    plot_w, plot_h = PW - ML - MR, PH - MT - MB
    deaths = sc["deaths"]
    need = sc["need"]
    kind = row.get("kind", "coupled")
    lx = [math.log10(v) for v in deaths]
    lx0, lx1 = min(lx), max(lx)
    if lx1 - lx0 < 1e-9:
        # a single point in deaths (Venezuela: its deaths are the point 2):
        # pad the log axis to deaths/2 .. deaths*2 so the vertical line has
        # room to be seen
        mid = (lx1 + lx0) / 2
        lx0, lx1 = mid - 0.3, mid + 0.3
    else:
        lx0 -= 0.02 * (lx1 - lx0)
        lx1 += 0.02 * (lx1 - lx0)
    n0, n1 = min(need), max(need)
    need_flat = n1 - n0 < 1e-9
    if need_flat:
        # a vertical line at a point-valued need: pad to a window around it
        pad = max(0.5, 0.05 * n0)
        n0, n1 = n0 - pad, n1 + pad
    else:
        n0 -= 0.04 * (n1 - n0)
        n1 += 0.04 * (n1 - n0)

    def X(v):
        return ML + (math.log10(v) - lx0) / (lx1 - lx0) * plot_w

    def Y(v):
        return MT + (1 - (v - n0) / (n1 - n0)) * plot_h

    parts = [f'<svg width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}" '
             f'xmlns="http://www.w3.org/2000/svg" role="img" '
             f'aria-label="Scatter of deaths against need for {html.escape(name)}">']
    # gridlines + ticks: powers of ten on log deaths; nice ticks on need
    xticks = [10 ** k for k in range(math.ceil(lx0), math.floor(lx1) + 1)]
    if len(xticks) < 2:
        xticks = [10 ** lx0, 10 ** lx1]
    for t in xticks:
        x = X(t)
        parts.append(f'<line x1="{x:.1f}" y1="{MT}" x2="{x:.1f}" y2="{MT + plot_h}" '
                     f'stroke="#e7e5e4" stroke-width="1"/>')
        lab = _fmt_deaths(t)
        # Edge labels: middle-anchored text hangs off the SVG when its tick
        # sits near an edge — the fallback end-ticks sit exactly on the plot
        # edges, and the rightmost label was clipped by up to 6px even at
        # 10px. Anchor inward when the label would overflow; width estimated
        # at 13px, the largest size the label renders at (phones bump SVG
        # text to 13px), so it holds at every width.
        half = len(lab) * 13 * 0.62 / 2
        if x + half > PW - 1:
            anchor, xx = "end", PW - 1
        elif x - half < 1:
            anchor, xx = "start", 1
        else:
            anchor, xx = "middle", x
        parts.append(f'<text x="{xx:.1f}" y="{MT + plot_h + 14:.1f}" font-size="10" '
                     f'fill="#78716c" text-anchor="{anchor}">{lab}</text>')
    dec = 1 if (n1 - n0) >= 1.0 else 2
    dmin, dmax = min(need), max(need)
    # flat need: the data ticks would all read the same number; tick the
    # padded axis instead
    yticks = (n0, (n0 + n1) / 2, n1) if need_flat else (dmin, (dmin + dmax) / 2, dmax)
    for t in yticks:
        y = Y(t)
        parts.append(f'<line x1="{ML}" y1="{y:.1f}" x2="{ML + plot_w}" y2="{y:.1f}" '
                     f'stroke="#e7e5e4" stroke-width="1"/>')
        parts.append(f'<text x="{ML - 5:.1f}" y="{y + 3:.1f}" font-size="10" '
                     f'fill="#78716c" text-anchor="end">{_fmt_need_tick(t, dec)}</text>')
    # axes
    parts.append(f'<line x1="{ML}" y1="{MT + plot_h}" x2="{ML + plot_w}" y2="{MT + plot_h}" '
                 f'stroke="#a8a29e" stroke-width="1"/>')
    parts.append(f'<line x1="{ML}" y1="{MT}" x2="{ML}" y2="{MT + plot_h}" '
                 f'stroke="#a8a29e" stroke-width="1"/>')
    parts.append(f'<text x="{ML + plot_w / 2:.1f}" y="{PH - 6:.1f}" font-size="10" '
                 f'fill="#78716c" text-anchor="middle">deaths in 2025 (log scale)</text>')
    parts.append(f'<text x="11" y="{MT + plot_h / 2:.1f}" font-size="10" fill="#78716c" '
                 f'text-anchor="middle" transform="rotate(-90 11 {MT + plot_h / 2:.1f})">'
                 f'in need (millions)</text>')
    # the 500 subsampled trials
    pts = "".join(
        f'<circle cx="{X(d):.1f}" cy="{Y(n):.1f}" r="1.8"/>'
        for d, n in zip(deaths, need))
    parts.append(f'<g fill="{color}" fill-opacity="0.32">{pts}</g>')
    # quartile medians (full 10,000 trials): dark dots joined by a line.
    # For a both-points crisis the four medians coincide at the single point,
    # and for a deaths-point crisis they coincide at (deaths point, need
    # median) — conditioning on a constant deaths figure is no conditioning:
    # one larger dot instead of a zero-length line.
    cond = row["need_given_deaths_quartile"]
    qpts = [(cond[q]["deaths_p50"], cond[q]["p50"]) for q in ("Q1", "Q2", "Q3", "Q4")]
    qxy = [(X(d), Y(n)) for d, n in qpts]
    for (x, y) in qxy:
        assert ML - 1 <= x <= ML + plot_w + 1 and MT - 1 <= y <= MT + plot_h + 1, \
            (name, x, y)
    if kind in ("both-points", "deaths-point"):
        x, y = qxy[0]
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#1c1917" '
                     f'stroke="#ffffff" stroke-width="1.5"/>')
    else:
        line = " ".join(f"{x:.1f},{y:.1f}" for x, y in qxy)
        parts.append(f'<polyline points="{line}" fill="none" stroke="#1c1917" '
                     f'stroke-width="1.5"/>')
        # No per-dot labels: the quartile medians sit close together and the
        # labels collided. The dots run left to right Q1 to Q4 by construction
        # (deaths quartiles are ordered), stated in the section text.
        for (x, y) in qxy:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#1c1917" '
                         f'stroke="#ffffff" stroke-width="1"/>')
    parts.append('</svg>')
    return "".join(parts)


def build_coupling_section():
    """The three coupling displays: scatters, Spearman table, conditional table.

    All numbers come from COUPLING (coupling-v6.json), computed from the SLURP
    trial arrays by compute_coupling_v6.py — nothing here is hand-typed.
    """
    coupled = COUPLING["coupled_crises"]
    degen = COUPLING["degenerate"]
    # v7: Venezuela moves from both-points to deaths-point (its deaths are
    # still the point 2, its need is now the distribution 7.9–18.2M), so no
    # crisis is a point in both dimensions any more. The five need-point
    # crises are unchanged since v4. Panel order kept from v6, so the other
    # thirteen panels sit exactly where they sat.
    need_point = [c for c in ("Syria", "Ukraine", "Haiti", "Gaza & OPT",
                              "Afghanistan")
                  if degen[c]["kind"] == "need-point"]
    deaths_point = [c for c in ("Venezuela",)
                    if degen[c]["kind"] == "deaths-point"]
    per = COUPLING["per_crisis"]

    panels = []
    for name in coupled:
        sev = META[name][0]
        rho = per[name]["spearman"]
        panels.append(
            f'<div class="panel"><h4>{html.escape(name)} '
            f'<span>&mdash; Spearman {rho:.3f} &middot; 500 plotted trials</span></h4>'
            f'{build_scatter_panel(name, sev)}</div>')
    for name in need_point:
        panels.append(
            f'<div class="panel"><h4>{html.escape(name)} '
            f'<span>&mdash; Spearman n/a &mdash; need is a point &middot; 500 plotted trials</span></h4>'
            f'{build_scatter_panel(name, META[name][0])}</div>')
    for name in deaths_point:
        panels.append(
            f'<div class="panel"><h4>{html.escape(name)} '
            f'<span>&mdash; Spearman n/a &mdash; deaths are a point &middot; 500 plotted trials</span></h4>'
            f'{build_scatter_panel(name, META[name][0])}</div>')
    scatter_grid = '<div class="scatter-grid">' + "".join(panels) + "</div>"

    srows = []
    for name in coupled:
        srows.append(f'<tr><td><span class="sw" style="background:{sev_color(META[name][0])}"></span>'
                     f'{html.escape(name)}</td>'
                     f'<td class="num">{per[name]["spearman"]:.3f}</td></tr>')
    for name in need_point + deaths_point:
        reason = ("need is a point" if degen[name]["kind"] == "need-point"
                  else "deaths are a point")
        srows.append(f'<tr><td><span class="sw" style="background:{sev_color(META[name][0])}"></span>'
                     f'{html.escape(name)} <span class="rg">({reason})</span></td>'
                     f'<td class="num">n/a</td></tr>')
    spearman_table = (
        '<div class="table-scroll"><table><tr><th>Crisis</th>'
        '<th class="num">Sampled Spearman (deaths, need)</th></tr>'
        + "".join(srows) +
        f'<tr><td><b>Mean, 8 coupled crises</b></td>'
        f'<td class="num"><b>{COUPLING["spearman_mean"]:.4f}</b></td></tr>'
        f'<tr><td>Gaussian-copula expectation at rho&nbsp;=&nbsp;0.5</td>'
        f'<td class="num">{COUPLING["gaussian_expectation_rho_0.5"]:.4f}</td></tr>'
        '</table></div>')

    def cond_cell(q):
        c = q
        return (f'{c["p50"]:.2f} <span class="rg">({c["p10"]:.2f}\u2013{c["p90"]:.2f})</span>')

    crows = []
    for name in coupled:
        row = per[name]
        cond = row["need_given_deaths_quartile"]
        dq = row["deaths_quartiles"]
        shift = cond["Q4"]["p50"] - cond["Q1"]["p50"]
        crows.append(
            f'<tr><td>{html.escape(name)}<br><span class="rg" style="white-space:nowrap">'
            f'Q1 &lt; {_fmt_deaths(dq["q1"])}</span><br>'
            f'<span class="rg" style="white-space:nowrap">Q4 &ge; {_fmt_deaths(dq["q3"])}</span></td>'
            + "".join(f'<td class="num">{cond_cell(cond[q])}</td>'
                      for q in ("Q1", "Q2", "Q3", "Q4"))
            + f'<td class="num">+{shift:.2f}M</td></tr>')
    for name in need_point + deaths_point:
        row = per[name]
        cond = row["need_given_deaths_quartile"]
        shift = cond["Q4"]["p50"] - cond["Q1"]["p50"]
        if degen[name]["kind"] == "need-point":
            dq = row["deaths_quartiles"]
            sub = (f'Q1 &lt; {_fmt_deaths(dq["q1"])}</span><br>'
                   f'<span class="rg" style="white-space:nowrap">Q4 &ge; {_fmt_deaths(dq["q3"])}')
        else:
            # deaths-point: every quartile cell is the overall need
            # distribution (conditioning on a constant is no conditioning),
            # so the row is flat at the overall P10–P90.
            sub = (f'deaths = {_fmt_deaths(row["deaths_constant"])} &middot; '
                   f'need {cond["Q1"]["p10"]:.1f}&ndash;{cond["Q1"]["p90"]:.1f}M '
                   f'(P10&ndash;P90) in every quartile')
        crows.append(
            f'<tr><td>{html.escape(name)}<br><span class="rg" style="white-space:nowrap">'
            f'{sub}</span></td>'
            + "".join(f'<td class="num">{cond_cell(cond[q])}</td>'
                      for q in ("Q1", "Q2", "Q3", "Q4"))
            + f'<td class="num">+{shift:.2f}M</td></tr>')
    cond_table = (
        '<div class="table-scroll"><table><tr><th>Crisis</th>'
        '<th class="num">Bottom quarter of deaths</th>'
        '<th class="num">Second quarter</th>'
        '<th class="num">Third quarter</th>'
        '<th class="num">Top quarter of deaths</th>'
        '<th class="num">Top &minus; bottom (median)</th></tr>'
        + "".join(crows) + '</table></div>')

    shown_line = (
        f'Six crises are shown in degenerate form: {", ".join(need_point)} have a '
        f'point-valued need, so their scatters are horizontal lines at that need and '
        f'their need-given-deaths rows are flat; Venezuela&rsquo;s deaths are a point, '
        f'so its scatter is a vertical line at 2 deaths and its need-given-deaths row '
        f'is the same distribution in every quartile. No correlation is computed for '
        f'any of the six.')
    lo = min(coupled, key=lambda c: per[c]["spearman"])
    hi = max(coupled, key=lambda c: per[c]["spearman"])
    # the two crises where the P90 lift across quartiles is steepest in
    # absolute terms, named in the paragraph below
    lift = {c: per[c]["need_given_deaths_quartile"]["Q4"]["p90"]
            - per[c]["need_given_deaths_quartile"]["Q1"]["p90"] for c in coupled}
    lift_names = sorted(coupled, key=lambda c: -lift[c])[:2]
    lift_sentence = "; ".join(
        f'{html.escape(c)}&rsquo;s need P90 goes from '
        f'{per[c]["need_given_deaths_quartile"]["Q1"]["p90"]:.2f}M in the '
        f'bottom deaths quartile to '
        f'{per[c]["need_given_deaths_quartile"]["Q4"]["p90"]:.2f}M in the top'
        for c in lift_names)

    return f"""
  <section class="coupling">
    <h2>The coupling, shown</h2>
    <p>The treemap shows the two distributions side by side; this section shows
    them <b>jointly</b>. In the simulation each crisis&rsquo;s deaths and need are
    drawn together with a Gaussian copula at rho&nbsp;=&nbsp;0.5 &mdash; a judgement
    call, no source estimates the correlation &mdash; so a trial with high deaths
    tends to be a trial with high need. The v2 fits broke that link (sampled
    Spearman 0.34); the v3 refit restores it. v8 corrects three need fits
    &mdash; Sudan&rsquo;s low anchor 30.0M&nbsp;&rarr;&nbsp;30.4M, Yemen&rsquo;s
    low point 18.6M replaced by the 2026 HNRP revision 22.3M, Myanmar&rsquo;s
    tail 20.0M&nbsp;&rarr;&nbsp;21.9M &mdash; and the eight coupled crises&rsquo;
    Spearman values are identical to v7: the monotone refits preserve the
    need trials&rsquo; rank order within each crisis. Everything below is
    computed from the 10,000 stored trials in
    <i>humanitarian-needs-v2.5.slurp.json</i>, never from the quantile
    summaries.</p>

    <h3>Deaths against need, trial by trial</h3>
    <p>One point per plotted trial, deaths on a log scale. Each panel shows every
    20th trial &mdash; 500 of the 10,000 per crisis, as stored. The dark dots
    joined by a line are the median deaths and median need within each deaths
    quartile, computed from all 10,000 trials and running left to right from
    the bottom quartile (Q1) to the top (Q4): the cloud is the subsample, the
    line is the full run. The five horizontal lines are the crises whose need
    is a point while their deaths vary &mdash; Afghanistan among them since v4.
    Venezuela plots as a vertical line: its deaths are the point 2 while its
    need runs 7.9&ndash;18.2M, so the cloud is a line up, not a dot. No crisis is
    a point in both dimensions any more.</p>
    {scatter_grid}

    <h3>Sampled Spearman correlation, deaths vs need</h3>
    <p>The rank correlation of the stored trial pairs, per coupled crisis. The
    Gaussian copula at rho&nbsp;=&nbsp;0.5 implies {COUPLING["gaussian_expectation_rho_0.5"]:.4f}; sampling noise is
    about &plusmn;0.01. {html.escape(lo)} is the lowest at {per[lo]["spearman"]:.3f}, {html.escape(hi)} the highest at
    {per[hi]["spearman"]:.3f}. {shown_line}</p>
    {spearman_table}

    <h3>Need given deaths: P10 / median / P90 of need in each deaths quartile</h3>
    <p>Quartiles are quarters of the 10,000 deaths trials, ranked; each holds
    exactly 2,500 trials. Each cell is the median people in need within that
    deaths quartile, with its P10&ndash;P90 in grey. The coupling lifts the top
    of the need distribution most: the P10 of need barely moves across deaths
    quartiles, while the median rises and the P90 rises steeply &mdash; {lift_sentence}.</p>
    {cond_table}
    <p class="method-note">Method note. Spearman is the rank correlation of the
    stored (deaths, need) trial pairs; the Gaussian-copula expectation
    6/&pi;&nbsp;&middot;&nbsp;arcsin(0.25)&nbsp;=&nbsp;0.4826 is what rho&nbsp;=&nbsp;0.5
    implies for a Spearman. The displays use the trials as stored in the SLURP,
    including the metalog&rsquo;s far-tail draws; the axes of each scatter span
    its plotted points (padded around Venezuela&rsquo;s vertical line at 2 deaths).
    Exact per-crisis numbers, including the deaths
    quartile cut-offs, are in <i>coupling-v6.json</i>.</p>
  </section>
"""


def build_one_picture_section():
    """The one-picture scatter: all 14 crises on one log-log plot.

    Deaths (x, log) against need (y, log). Each crisis is a cloud of its
    every-20th trial (500 points as stored in one-picture-v8.json), a median
    marker sized by median weighted need, and — for the seven crises with an
    IPC count — a vertical segment from median PiN to the IPC point. The
    geometry (axes, clouds, markers, segments, label placement) is the
    draft's, unchanged: the builder only reads its data from the JSON
    instead of the SLURP. Myanmar's wide cloud genuinely overlaps Syria's
    narrow band — that is in the data, not the drawing; the geometry is not
    distorted to fix it.
    """
    import math
    per = ONE_PICTURE["per_crisis"]
    sc = ONE_PICTURE["scatter"]
    crises = list(per)
    n_ipc = sum(1 for c in crises if per[c]["ipc_point"] is not None)
    # The note below hard-types "seven crises with an IPC count", "500
    # sampled trials" and "every 20th trial": fail loudly if the data ever
    # stop matching those words, instead of printing a wrong count.
    assert len(crises) == 14 and n_ipc == 7, (len(crises), n_ipc)
    assert ONE_PICTURE["stride"] == 20
    assert max(len(sc[c]["deaths"]) for c in crises) == 500

    # --- geometry: the draft's constants, unchanged ---
    W6, H6 = 1340, 880
    ML, MR, MT, MB = 78, 24, 34, 62
    PW, PH = W6 - ML - MR, H6 - MT - MB
    X0, X1 = 1.0, 1_000_000.0      # deaths, log10 0..6
    Y0, Y1 = 3.0, 45.0             # need, millions, log10

    def X(v):
        return ML + (math.log10(max(v, X0)) - math.log10(X0)) / (
            math.log10(X1) - math.log10(X0)) * PW

    def Y(v):
        return MT + PH - (math.log10(max(v, Y0)) - math.log10(Y0)) / (
            math.log10(Y1) - math.log10(Y0)) * PH

    # --- label placement: greedy, 8 candidate offsets, no overlap ---
    placed = []  # (x0, y0, x1, y1)

    def box_overlaps(b):
        return any(not (b[2] < p[0] or b[0] > p[2] or b[3] < p[1]
                        or b[1] > p[3]) for p in placed)

    CANDIDATES = [  # (dx, dy, anchor) relative to marker centre
        (14, -5, "start"), (-14, -5, "end"), (14, 12, "start"),
        (-14, 12, "end"), (0, -20, "middle"), (0, 24, "middle"),
        (16, -18, "start"), (-16, -18, "end"),
    ]
    labels = {}
    # place largest markers first (they constrain most), then the rest by
    # name order
    order = sorted(crises, key=lambda c: -per[c]["radius"])
    fallbacks = []
    for c in order:
        mx, my = X(per[c]["deaths_median"]), Y(per[c]["need_median"])
        r = per[c]["radius"]
        lw = 7.2 * len(c) + 4
        lh = 15
        chosen = None
        for dx, dy, anchor in CANDIDATES:
            if anchor == "start":
                bx0, bx1 = mx + dx, mx + dx + lw
            elif anchor == "end":
                bx0, bx1 = mx + dx - lw, mx + dx
            else:
                bx0, bx1 = mx - lw / 2, mx + lw / 2
            by0, by1 = my + dy - lh / 2, my + dy + lh / 2
            if bx0 < ML + 2 or bx1 > W6 - MR - 2 \
                    or by0 < MT + 2 or by1 > H6 - MB - 2:
                continue
            if not (bx1 < mx - r - 2 or bx0 > mx + r + 2 or
                    by1 < my - r - 2 or by0 > my + r + 2):
                continue
            if not box_overlaps((bx0, by0, bx1, by1)):
                chosen = (bx0, by0, bx1, by1, anchor, dx, dy)
                break
        if chosen is None:  # fall back: above, accept overlap, flag it
            bx0, by0 = mx - lw / 2, my - r - 20
            chosen = (bx0, by0, bx0 + lw, by0 + lh, "middle", 0, -r - 20)
            fallbacks.append(c)
        placed.append(chosen[:4])
        labels[c] = chosen
    if fallbacks:
        print(f"one-picture: label fallback (overlap accepted): "
              f"{', '.join(fallbacks)}")

    # --- build SVG ---
    svg = []
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" '
               f'viewBox="0 0 {W6} {H6}" font-family="Georgia, serif" '
               f'role="img" aria-label="Scatter of deaths against need for '
               f'all fourteen crises">')
    svg.append(f'<rect x="0" y="0" width="{W6}" height="{H6}" fill="#fdfcf8"/>')
    for e in range(0, 7):
        v = 10.0 ** e
        x = X(v)
        lab = {0: "1", 1: "10", 2: "100", 3: "1,000", 4: "10,000",
               5: "100,000", 6: "1,000,000"}[e]
        # The last tick sits on the plot's right edge: centred, "1,000,000"
        # overflows the viewBox and its final digit is clipped (caught in the
        # v6 render check). Right-anchor it to its gridline instead — the
        # gridline does not move, only the label's anchor.
        anchor = "end" if e == 6 else "middle"
        svg.append(f'<line x1="{x:.1f}" y1="{MT}" x2="{x:.1f}" y2="{MT + PH}" '
                   f'stroke="#e3ddd0" stroke-width="1"/>')
        svg.append(f'<text x="{x:.1f}" y="{MT + PH + 22}" font-size="12" '
                   f'text-anchor="{anchor}" fill="#555">{lab}</text>')
    for v, lab in ((3, "3"), (5, "5"), (10, "10"), (20, "20"), (40, "40")):
        y = Y(v)
        svg.append(f'<line x1="{ML}" y1="{y:.1f}" x2="{ML + PW}" y2="{y:.1f}" '
                   f'stroke="#e3ddd0" stroke-width="1"/>')
        svg.append(f'<text x="{ML - 8}" y="{y + 4:.1f}" font-size="12" '
                   f'text-anchor="end" fill="#555">{lab}</text>')
    svg.append(f'<rect x="{ML}" y="{MT}" width="{PW}" height="{PH}" fill="none" '
               f'stroke="#999" stroke-width="1.2"/>')
    svg.append(f'<text x="{ML + PW / 2:.0f}" y="{H6 - 12}" font-size="14" '
               f'text-anchor="middle" fill="#222">Deaths in 2025, organised violence '
               f'(UCDP low / best / high as fitted distributions) — log scale</text>')
    svg.append(f'<text x="18" y="{MT + PH / 2:.0f}" font-size="14" '
               f'text-anchor="middle" fill="#222" '
               f'transform="rotate(-90 18 {MT + PH / 2:.0f})">People in need, millions '
               f'(OCHA) — log scale</text>')
    # trial clouds (faint dots)
    for c in crises:
        col = OP_COLORS[c]
        for d, n in zip(sc[c]["deaths"], sc[c]["need"]):
            svg.append(f'<circle cx="{X(d):.1f}" cy="{Y(n):.1f}" r="2.1" '
                       f'fill="{col}" fill-opacity="0.32"/>')
    # IPC segments: vertical, PiN median -> IPC point, at deaths median
    for c in crises:
        if per[c]["ipc_point"] is None:
            continue
        col = OP_COLORS[c]
        x = X(per[c]["deaths_median"])
        y_pin, y_ipc = Y(per[c]["need_median"]), Y(per[c]["ipc_point"])
        up = per[c]["ipc_point"] > per[c]["need_median"]  # IPC above PiN
        stroke = "#b30000" if up else "#333333"
        svg.append(f'<line x1="{x:.1f}" y1="{y_pin:.1f}" x2="{x:.1f}" '
                   f'y2="{y_ipc:.1f}" stroke="{stroke}" stroke-width="3"/>')
        for yy in (y_pin, y_ipc):
            svg.append(f'<line x1="{x - 5:.1f}" y1="{yy:.1f}" x2="{x + 5:.1f}" '
                       f'y2="{yy:.1f}" stroke="{stroke}" stroke-width="3"/>')
        svg.append(f'<circle cx="{x:.1f}" cy="{y_ipc:.1f}" r="4.5" fill="{stroke}"/>')
        # label the DR Congo IPC end — the one that reads against the grain
        if up:
            svg.append(f'<text x="{x + 10:.1f}" y="{y_ipc + 4:.1f}" font-size="13" '
                       f'font-weight="bold" fill="#b30000">IPC {per[c]["ipc_point"]:.1f}M '
                       f'— food-insecure exceeds people in need</text>')
    # median markers (sized by median weighted need) + labels
    for c in crises:
        mx, my = X(per[c]["deaths_median"]), Y(per[c]["need_median"])
        r = per[c]["radius"]
        svg.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{r:.1f}" '
                   f'fill="{OP_COLORS[c]}" stroke="#ffffff" stroke-width="1.6"/>')
    for c in crises:
        bx0, by0, bx1, by1, anchor, dx, dy = labels[c]
        mx, my = X(per[c]["deaths_median"]), Y(per[c]["need_median"])
        tx = {"start": bx0, "end": bx1, "middle": (bx0 + bx1) / 2}[anchor]
        lx = mx + (dx * 0.55 if anchor != "middle" else 0)
        ly = my + dy * 0.55
        svg.append(f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" '
                   f'stroke="#888" stroke-width="0.8"/>')
        svg.append(f'<text x="{tx:.1f}" y="{(by0 + by1) / 2 + 4.5:.1f}" font-size="13.5" '
                   f'font-weight="bold" text-anchor="{anchor}" '
                   f'fill="#1a1a1a">{c}</text>')
    svg.append("</svg>")
    svg_text = "\n".join(svg)

    # --- note figures, computed from the JSONs, not typed ---
    ven = BY_NAME["Venezuela"]
    drc = IPC_GAP["per_crisis"]["DR Congo"]
    ven_txt = (f'Venezuela, {fmt_int(ven["deaths"]["p50"])} deaths and '
               f'{ven["need"]["p10"]:.1f}&ndash;{ven["need"]["p90"]:.1f} million in need')
    drc_txt = (f'{drc["ipc_point"]:.1f} million food-insecure against about '
               f'{drc["pin_p50"]:.0f} million in need — in '
               f'{100 * drc["p_ipc_gt_pin"]:.2f}% of trials')

    return f"""
  <section class="one-picture">
    <h2>Fourteen crises, one picture</h2>
    <p>Deaths against people in need, with the food-insecurity gap drawn in.
    The treemap shows the two distributions side by side; this is the same
    two distributions on one plot, so the shape of each crisis &mdash; and
    where the crises sit against each other &mdash; is visible at a glance.
    The section after this one breaks the same picture down crisis by
    crisis.</p>
    <figure>
    <div class="fig-scroll">
{svg_text}
    </div>
    </figure>
    <div class="op-legend">
<span class="op-dot"></span> one trial &mdash; each cloud is 500 of 10,000 trials, every 20th trial &nbsp;&middot;&nbsp;
<b>&#9679;</b> median, sized by median weighted need (a display choice, not a measurement) &nbsp;&middot;&nbsp;
<span class="op-swatch"></span> segment from people in need to the IPC food-insecurity count &nbsp;&middot;&nbsp;
<span class="op-swatch red"></span> IPC above people in need (DR Congo only)
    </div>
    <div class="op-note">
<p><b>How to read it.</b> Each crisis is a cloud, not a dot: 500 sampled trials
from the same 10,000-trial run behind the treemap, plotted deaths (across) against
people in need (up), both on log scales. Where need is a single published figure
the cloud is a horizontal line; where deaths are a point, the cloud is a vertical
line ({ven_txt}). Nothing here is collapsed to a single number &mdash; the spread you see
is the spread in the model.</p>
<p><b>The segments.</b> For the seven crises with an IPC food-insecurity count,
a vertical line runs from the median people-in-need figure to the IPC count: that
line is the gap, and its direction says which number is bigger. Everywhere except
DR Congo it runs down. In DR Congo it runs up &mdash; {drc_txt}. The two measurement
systems disagree there, and the disagreement is drawn, not averaged away.</p>
<p><b>What is not in this picture.</b> Factions and causes are not drawn: they are
unmeasured claims, not counts, and there is nothing here to couple them to yet.
The seven crises without an IPC figure have no segment. Marker size is median
weighted need (need &times; the deaths multiplier); it is a display choice only.</p>
<p class="op-small">Sources: trial clouds and medians from SLURP v5
(humanitarian-needs-v2.5.slurp.json, seed 1956); IPC counts from ipc-gap-v6.json,
themselves from IPC / WFP / FEWS NET via the need-sources dig. The plotted
subsample, medians and marker sizes are in
<i>one-picture-v8.json</i>.</p>
    </div>
  </section>
"""


def _sgn(v, decimals=2):
    """Signed 2dp number for HTML: &minus; for negatives, + for positives."""
    return (f"&minus;{abs(v):.{decimals}f}" if v < 0
            else f"+{v:.{decimals}f}")


def _rng2(p10, p50, p90):
    """Median with its P10–P90 in grey, minus signs as &minus; entities."""
    def m(v):
        return f"&minus;{abs(v):.2f}" if v < 0 else f"{v:.2f}"
    return (f'{m(p50)} <span class="rg">({m(p10)}\u2013{m(p90)})</span>')


def build_gap_chart(order):
    """Per-crisis gap ranges: horizontal P10–P90 bars with a median dot.

    One row per crisis, sorted by gap median descending (same order as the
    table). Bars left of the zero line are the crises where IPC exceeds PiN.
    All values come from IPC_GAP; the axis is fixed at -13 to +16 so the
    chart cannot silently rescale if the data move.
    """
    PW, PH = 880, 302
    ML, MR, MT, MB = 150, 70, 26, 26
    X0, X1 = -13.0, 16.0
    plot_w = PW - ML - MR
    row_h = 36

    def X(v):
        return ML + (v - X0) / (X1 - X0) * plot_w

    parts = [f'<svg width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}" '
             f'xmlns="http://www.w3.org/2000/svg" role="img" '
             f'aria-label="Per-crisis gap ranges, PiN minus IPC, in millions">']
    for t in (-10, -5, 0, 5, 10, 15):
        x = X(t)
        dash = ' stroke-dasharray="4 3"' if t == 0 else ""
        parts.append(f'<line x1="{x:.1f}" y1="{MT - 6}" x2="{x:.1f}" '
                     f'y2="{PH - MB}" stroke="#a8a29e" stroke-width="1"{dash}/>')
        parts.append(f'<text x="{x:.1f}" y="{MT - 10:.1f}" font-size="10.5" '
                     f'fill="#78716c" text-anchor="middle">{t}</text>')
    for i, name in enumerate(order):
        r = IPC_GAP["per_crisis"][name]
        cy = MT + i * row_h + 18
        neg = r["gap_p50"] < 0
        fill = "#b91c1c" if neg else "#a8a29e"
        parts.append(f'<text x="{ML - 10:.1f}" y="{cy + 3.5:.1f}" font-size="12.5" '
                     f'fill="#1c1917" text-anchor="end">{html.escape(name)}</text>')
        parts.append(f'<rect x="{X(r["gap_p10"]):.1f}" y="{cy - 5:.1f}" '
                     f'width="{X(r["gap_p90"]) - X(r["gap_p10"]):.1f}" height="10" '
                     f'fill="{fill}"/>')
        parts.append(f'<circle cx="{X(r["gap_p50"]):.1f}" cy="{cy:.1f}" r="3.5" '
                     f'fill="#1c1917" stroke="#ffffff" stroke-width="1"/>')
        # Label sits just past the bar's right end, never on the bar: the
        # DRC median dot is inside its (red) bar, so a label at the dot
        # would print dark text on red.
        parts.append(f'<text x="{X(r["gap_p90"]) + 8:.1f}" y="{cy + 3.5:.1f}" '
                     f'font-size="11.5" fill="#44403c">{_sgn(r["gap_p50"])}M</text>')
    parts.append(f'<text x="{ML + plot_w / 2:.1f}" y="{PH - 6:.1f}" font-size="10.5" '
                 f'fill="#78716c" text-anchor="middle">gap in millions '
                 f'(PiN \u2212 IPC) \u2014 left of zero, IPC exceeds PiN</text>')
    parts.append('</svg>')
    return "".join(parts)


def build_ipc_section():
    """The IPC-as-SIPs section: the gap PiN - IPC, trial by trial.

    All numbers come from IPC_GAP (ipc-gap-v6.json), recomputed from the
    SLURP v5 trials by make_ipc_gap_v6.py — nothing here is hand-typed.
    The gap is a distribution: P10/median/P90 and P(IPC > PiN)
    are read off the trials, never a difference of means.
    """
    per = IPC_GAP["per_crisis"]
    sg = IPC_GAP["summed_gap"]
    order = sorted(per, key=lambda c: -per[c]["gap_p50"])
    # The summed gap's negative trials, if any: v5 had exactly one
    # (trial 1374, -0.25M); v8 has none. Never index [0] unguarded.
    neg_trials = sg["negative_trials"]
    if neg_trials:
        neg_txt = (f"a single trial in 10,000 "
                   f"(trial {neg_trials[0]['trial']}, total gap "
                   f"{_sgn(neg_trials[0]['total_gap'])}M) goes the other way")
    else:
        neg_txt = "no trial in 10,000 goes the other way"

    trows = []
    for name in order:
        r = per[name]
        dagger = " &dagger;" if r["midpoint"] is not None else ""
        trows.append(
            f'<tr><td><span class="sw" style="background:{sev_color(META[name][0])}"></span>'
            f'{html.escape(name)}</td>'
            f'<td class="num">{_rng2(r["pin_p10"], r["pin_p50"], r["pin_p90"])}M</td>'
            f'<td class="num">{r["ipc_point"]:.2f}M{dagger}</td>'
            f'<td class="num">{_rng2(r["gap_p10"], r["gap_p50"], r["gap_p90"])}</td>'
            f'<td class="num">{100 * r["p_ipc_gt_pin"]:.2f}%</td></tr>')
    gap_table = (
        '<div class="table-scroll"><table><tr><th>Crisis</th><th class="num">People in need (PiN)</th>'
        '<th class="num">IPC Phase 3+</th><th class="num">Gap, PiN &minus; IPC</th>'
        '<th class="num">P(IPC &gt; PiN)</th></tr>'
        + "".join(trows) + '</table></div>')

    drc = per["DR Congo"]
    yem = per["Yemen"]
    sud = per["Sudan"]
    drc_count = round((1 - drc["p_ipc_gt_pin"]) * 10000)
    corr = IPC_GAP["checks"]["cross_crisis_need_corr"]

    def mid_half(name):
        lo, hi = per[name]["midpoint"]
        return (hi - lo) / 2

    return f"""
  <section class="coupling ipc-gap">
    <h2>Food insecurity against need: the IPC gap, trial by trial</h2>
    <p>A second measurement system counts food insecurity, not need: the IPC&rsquo;s
    Phase 3+ counts (crisis or worse). This section carries those counts as
    <b>point SIPs</b> alongside the PiN trials and subtracts them trial by
    trial &mdash; PiN minus IPC &mdash; so the gap is itself a distribution, with
    a P10, a median, a P90, and a share of trials where IPC is the larger
    number. Nothing is collapsed to a single number: the gap is never a
    difference of two medians, and P(IPC&nbsp;&gt;&nbsp;PiN) is read off the
    trials. That is what avoids the Flaw of Averages &mdash; the same rule the
    treemap follows for need and deaths. Three crises in this section moved
    in v8: Sudan&rsquo;s low anchor is corrected to the exact 2025 figure,
    Yemen&rsquo;s unsourced low point is replaced by the 2026 HNRP revision,
    and Myanmar&rsquo;s tail is the revised post-earthquake figure (see
    methodology-v8.md). The other four crises&rsquo; trials are bit-identical
    to v7.</p>

    <h3>The gap per crisis, in millions</h3>
    {gap_table}
    <p class="method-note">&dagger; IPC point is the midpoint of two published
    counts (see method note). Every cell is in millions; PiN and gap cells show
    the median with P10&ndash;P90 in grey. P(IPC&nbsp;&gt;&nbsp;PiN) is the share
    of the 10,000 trials in which the IPC count exceeds that trial&rsquo;s PiN.</p>

    <h3>The gap ranges, drawn</h3>
    <p>Bars run P10 to P90 of the gap; the dot is the median. Left of the zero
    line, IPC exceeds PiN. Only DR Congo sits there.</p>
    <div class="gap-chart">{build_gap_chart(order)}</div>

    <h3>The total, and what it hides</h3>
    <p>Across the seven crises with matching geographies, PiN exceeds IPC by
    <b>{sg["p10"]:.2f}&ndash;{sg["p90"]:.2f}M (P10&ndash;P90), median {sg["p50"]:.2f}M</b>,
    and the total gap is positive in
    <b>{100 * (1 - sg["p_total_gap_lt_0"]):.2f}% of trials</b> &mdash; {neg_txt}.
    Two cautions against
    reading the total as the picture. First, the median of the sum
    ({sg["p50"]:.2f}M) is {sg["median_minus_sum_of_medians"]:.2f}M above the sum
    of the medians ({sg["sum_of_medians"]:.2f}M): the median of a sum is not the
    sum of the medians when the components are skewed, and that is expected,
    not an error. Second, the sum&rsquo;s own P10&ndash;P90 span
    ({sg["p10"]:.2f}&ndash;{sg["p90"]:.2f}M) is narrower than the sum of the
    per-crisis spans ({sg["sum_of_p10s"]:.2f}&ndash;{sg["sum_of_p90s"]:.2f}M):
    the crises&rsquo; PiN trials are near-independent across crises
    (cross-crisis correlation {corr["min"]:.3f} to {corr["max"]:.3f}), so
    extremes partly cancel in the total. The total hides the DR Congo crossing
    below; the per-crisis table is the picture, the total is a summary.</p>

    <h3>DR Congo: IPC exceeds PiN in {100 * drc["p_ipc_gt_pin"]:.2f}% of trials</h3>
    <p>Only {drc_count} trials in 10,000 have PiN above the {drc["ipc_point"]:.1f}M
    IPC count, and the gap is negative throughout: P10 {_sgn(drc["gap_p10"])}M,
    median {_sgn(drc["gap_p50"])}M, P90 {_sgn(drc["gap_p90"])}M. The two
    quantities are not nested: IPC counts {drc["ipc_point"]:.1f}M food-insecure
    people in a country where OCHA&rsquo;s severity-based PiN is about
    {drc["pin_p50"]:.0f}M. Treating food insecurity as a component of need, or
    adding the two, would be incoherent here &mdash; the overlap structure is
    unknown and the counts cross. The crossing is a fact about the two
    measurement systems, not a fact about need: IPC classifies food insecurity
    across the whole population; OCHA&rsquo;s PiN is a severity-based humanitarian
    caseload. Neither contains the other. (The DRC need fit&rsquo;s upper tail runs
    to {drc["pin_max"]:.2f}M, far above its stated P90 of {drc["pin_p90"]:.2f}M;
    that tail is where the {drc_count} trials live.)</p>

    <h3>Yemen: no longer a crossing</h3>
    <p>The gap median is {_sgn(yem["gap_p50"])}M (P10 {_sgn(yem["gap_p10"])}M,
    P90 {_sgn(yem["gap_p90"])}M), and P(IPC&nbsp;&gt;&nbsp;PiN) is
    {100 * yem["p_ipc_gt_pin"]:.2f}%: no trial in 10,000 has PiN below the
    {yem["ipc_point"]:.1f}M IPC point. The v7 crossing is gone because the need
    fit changed, not because IPC moved: the unsourced 18.6M low point is
    replaced by the 2026 HNRP revision 22.3M, so the sampled need range is now
    {yem["pin_min"]:.2f}&ndash;{yem["pin_max"]:.2f}M, entirely above the IPC point.
    The lower tail that used to run to 9.72M is gone.</p>

    <h3>Everywhere else, PiN is comfortably above IPC</h3>
    <p>Sudan {_sgn(sud["gap_p50"])}M at the median, Afghanistan
    {_sgn(per["Afghanistan"]["gap_p50"])}M (both points, so the gap has no
    spread), Myanmar {_sgn(per["Myanmar"]["gap_p50"])}M, South Sudan
    {_sgn(per["South Sudan"]["gap_p50"])}M, Haiti
    {_sgn(per["Haiti"]["gap_p50"])}M. Sudan&rsquo;s crossing is gone too, but
    only just: its sampled need minimum is {sud["pin_min"]:.2f}M against the
    {sud["ipc_point"]:.1f}M IPC point &mdash; a 0.04M margin &mdash; so the single
    trial that crossed in v7 does not recur. Myanmar&rsquo;s gap widens at the
    top with its scope tail: P90 {_sgn(per["Myanmar"]["gap_p90"])}M, up from
    7.09M in v7.</p>

    <h3>Two crises have no gap, by design</h3>
    <p>Gaza&rsquo;s IPC count is {IPC_GAP["no_gap"]["Gaza & OPT"]["ipc_point"]:.1f}M
    Phase 3+ in Gaza, July&ndash;December 2026 &mdash; Gaza-only &mdash; while the
    model&rsquo;s PiN is OPT-wide at 3.6M, with no Gaza-only PiN SIP; a
    3.6&nbsp;&minus;&nbsp;1.4&nbsp;=&nbsp;2.2M &ldquo;gap&rdquo; would mix geographies,
    so Gaza is reported, not computed. Venezuela has no IPC figure at all: the
    3.0&ndash;3.49M figure in the dig is food assistance after the earthquake,
    not IPC Phase 3+, and was not used. Syria, Ukraine, Chad, Colombia and
    Burkina Faso have no IPC figures in the dig.</p>
    <p class="method-note">Method note. IPC publishes point counts, so no IPC
    uncertainty is carried: the gap&rsquo;s spread comes entirely from PiN, and
    the true gap distribution is wider than shown, by however much IPC itself
    is uncertain &mdash; that width is unmeasured here. No dependence between
    IPC and PiN is modelled, and none is needed: a point SIP has no trials to
    correlate, so the gap&rsquo;s distribution is the PiN distribution shifted by
    a constant; if IPC were ever carried as a distribution, the within-crisis
    IPC&ndash;PiN dependence would need a stated assumption, as the
    deaths&ndash;need rho&nbsp;0.5 is. Myanmar&rsquo;s and Haiti&rsquo;s IPC points are
    midpoints of two published counts (12.4&ndash;13.3M and 5.7&ndash;5.94M),
    flagged &dagger; in the table; the ranges are narrow against the gaps
    (Myanmar &plusmn;{mid_half("Myanmar"):.2f}M on a
    {_sgn(per["Myanmar"]["gap_p50"])}M median gap; Haiti
    &plusmn;{mid_half("Haiti"):.2f}M on a {_sgn(per["Haiti"]["gap_p50"])}M gap)
    and neither midpoint choice changes any conclusion. Geographies and
    vintages are as the dig states them: Sudan&rsquo;s IPC is February&ndash;May
    2026, South Sudan&rsquo;s April&ndash;July 2026, Yemen&rsquo;s &ldquo;~18.1M&rdquo; is
    approximate, and DR Congo&rsquo;s 28.8M forecast through December 2026 was
    not used. IPC figures verified against <i>ipc-provenance.md</i>; exact
    numbers, including the IPC sources per crisis, are in
    <i>ipc-gap-v6.json</i>; the method is <i>methodology-v5.md</i>.</p>
  </section>
"""


CHART_DOWNLOAD_JS = _CHART_DOWNLOAD_JS % {
    "scale": PNG_SCALE,
    "pad": PNG_PAD,
    "bg": PNG_BG,
    "legend_h": f"{PNG_LEGEND_H:g}",
    # json.dumps gives an ASCII-safe JS string literal, so the apostrophes and
    # dashes in the legend copy need no hand-escaping.
    "legend_markup": json.dumps(EXPORT_LEGEND_SVG),
}


def fmt_int(n):
    return f"{n:,.0f}"


def squarify(items, x, y, w, h):
    """Recursive bisection treemap (v1's layout, proven on this data)."""
    total = sum(v for _, v in items)
    scale = (w * h) / total
    items = [(k, v * scale) for k, v in items]
    rects = {}
    _bisect(items, x, y, w, h, rects)
    return rects


def _bisect(items, x, y, w, h, rects):
    if not items:
        return
    if len(items) == 1:
        rects[items[0][0]] = (x, y, w, h)
        return
    total = sum(v for _, v in items)
    half = total / 2.0
    cum, cut = 0.0, 1
    for i, (_, v) in enumerate(items):
        cum += v
        if abs(cum - half) <= abs(cum - v - half):
            cut = i + 1
        else:
            break
    cut = max(1, min(cut, len(items) - 1))
    a, b = items[:cut], items[cut:]
    sa = sum(v for _, v in a)
    if w >= h:
        wa = w * sa / total
        _bisect(a, x, y, wa, h, rects)
        _bisect(b, x + wa, y, w - wa, h, rects)
    else:
        ha = h * sa / total
        _bisect(a, x, y, w, ha, rects)
        _bisect(b, x, y + ha, w, h - ha, rects)


def build():
    rows = []
    for name, (sev, driver) in META.items():
        c = BY_NAME[name]
        rows.append({
            "name": name, "sev": sev, "driver": driver,
            "need": c["need"], "deaths": c["deaths"],
            "mult": c["multiplier"], "weighted": c["weighted"],
        })
    order = sorted(rows, key=lambda r: -r["weighted"]["p50"])
    rects = squarify([(r["name"], r["weighted"]["p50"]) for r in order], 0, 0, W, H)
    need_tot, wtd_tot = TOTALS["need"], TOTALS["weighted"]

    def wrap(text, fs, bold, maxw):
        cw = fs * (0.60 if bold else 0.52)
        words, lines, cur = text.split(" "), [], ""
        for wd in words:
            trial = f"{cur} {wd}".strip()
            if len(trial) * cw <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    svg = []
    svg.append(f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
               f'xmlns="http://www.w3.org/2000/svg" role="img" '
               f'aria-label="Treemap of fourteen humanitarian crises">')
    svg.append('<defs>' + "".join(
        f'<clipPath id="c{i}"><rect x="{rects[r["name"]][0]:.1f}" y="{rects[r["name"]][1]:.1f}" '
        f'width="{rects[r["name"]][2]:.1f}" height="{rects[r["name"]][3]:.1f}"/></clipPath>'
        for i, r in enumerate(order)) + '</defs>')
    for i, r in enumerate(order):
        x, y, w, h = rects[r["name"]]
        fill = sev_color(r["sev"])
        med, p10, p90 = r["weighted"]["p50"], r["weighted"]["p10"], r["weighted"]["p90"]
        # outer frame at P90 area, same centre (dashed: it is an interval, not a box)
        s90 = (p90 / med) ** 0.5
        fw, fh = w * s90, h * s90
        fx, fy = x + (w - fw) / 2, y + (h - fh) / 2
        if s90 > 1.02:
            svg.append(f'<rect x="{fx:.1f}" y="{fy:.1f}" width="{fw:.1f}" height="{fh:.1f}" '
                       f'fill="none" stroke="#a8a29e" stroke-width="1" stroke-dasharray="4 3"/>')
        svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                   f'fill="{fill}" stroke="#ffffff" stroke-width="2"/>')
        # inner core at P10 area, same centre
        s10 = (p10 / med) ** 0.5
        cw, ch = w * s10, h * s10
        cx, cy = x + (w - cw) / 2, y + (h - ch) / 2
        if s10 < 0.98:
            # no stroke: a white edge here would strike through any label line
            # the core boundary crosses (e.g. Sudan's need line)
            svg.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cw:.1f}" height="{ch:.1f}" '
                       f'fill="{darken(fill)}" opacity="0.85"/>')
        # labels, wrapped to the box and clipped to it
        pad = 8
        maxw = w - 2 * pad
        avail_h = h - 2 * pad
        name_fs = 16 if w >= 170 else (14 if w >= 120 else 12)
        cands = []
        for ln in wrap(r["name"], name_fs, True, maxw):
            cands.append((ln, name_fs, True, "#ffffff"))
        need_line = f'{r["need"]["p50"]:.1f}M in need'
        sev_line = f'severity {r["sev"]:.1f}'
        joined = f'{need_line} \u00b7 {sev_line}'
        if len(joined) * 12.5 * 0.52 <= maxw:
            cands.append((joined, 12.5, False, "#ffffff"))
        else:
            cands.append((need_line, 12.5, False, "#ffffff"))
        det_full = (f'\u00d7{r["mult"]["p50"]:.2f} \u00b7 '
                    f'{fmt_int(r["deaths"]["p50"])} deaths in 2025')
        det_mid = (f'\u00d7{r["mult"]["p50"]:.2f} \u00b7 '
                   f'{fmt_int(r["deaths"]["p50"])} deaths')
        det_short = f'\u00d7{r["mult"]["p50"]:.2f}'
        for det in (det_full, det_mid, det_short):
            if len(det) * 11.5 * 0.52 <= maxw:
                cands.append((det, 11.5, False, "#fde8e8"))
                chosen_det = det
                break
        if chosen_det == det_short and r["deaths"]["p50"] > 0:
            num = fmt_int(r["deaths"]["p50"])
            if len(num) * 11.5 * 0.52 <= maxw:
                cands.append((num, 11.5, False, "#fde8e8"))
        while cands and sum(fs + 4 for _, fs, _, _ in cands) - 4 > avail_h:
            non_name = [j for j, (_, _, b, _) in enumerate(cands) if not b]
            cands.pop(non_name[-1] if non_name else -1)
        ty = y + pad
        out = []
        for text, fs, bold, color in cands:
            ty += fs
            out.append(f'<text x="{x + pad:.1f}" y="{ty:.1f}" font-size="{fs}" '
                       f'{"font-weight=\"700\" " if bold else ""}fill="{color}">'
                       f'{html.escape(text)}</text>')
            ty += 4
        svg.append(f'<g clip-path="url(#c{i})" font-family="Georgia, \'Times New Roman\', serif">'
                   f'{"".join(out)}</g>')
    svg.append('</svg>')

    def rng(d, unit=""):
        return f'{d["p50"]:.1f}{unit} <span class="rg">({d["p10"]:.1f}\u2013{d["p90"]:.1f})</span>'

    def rng_int(d):
        return (f'{fmt_int(d["p50"])} <span class="rg">'
                f'({fmt_int(d["p10"])}\u2013{fmt_int(d["p90"])})</span>')

    trows = []
    for r in order:
        trows.append(
            f'<tr><td><span class="sw" style="background:{sev_color(r["sev"])}"></span>'
            f'{html.escape(r["name"])}</td>'
            f'<td class="num">{rng(r["need"], "M")}</td>'
            f'<td class="num">{rng_int(r["deaths"])}</td>'
            f'<td class="num">{rng(r["mult"], "")}</td>'
            f'<td class="num">{rng(r["weighted"], "M")}</td>'
            f'<td class="num">{r["sev"]:.1f}</td></tr>'
            f'<tr class="driver"><td colspan="6">{html.escape(r["driver"])}</td></tr>'
        )

    coupling_section = build_coupling_section()
    ipc_section = build_ipc_section()
    one_picture_section = build_one_picture_section()

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>People needing aid in 2026, weighted by 2025 conflict deaths — distributions, not points</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #faf7f2; color: #1c1917;
         font-family: Georgia, 'Times New Roman', serif; }}
  .page {{ max-width: 1020px; margin: 0 auto; padding: 28px 28px 40px; }}
  h1 {{ font-size: 29px; line-height: 1.2; margin: 0 0 8px; }}
  .lede {{ font-size: 16px; line-height: 1.5; color: #44403c; margin: 0 0 20px; max-width: 940px; }}
  .lede b {{ color: #1c1917; }}
  .map {{ margin: 0 0 20px; }}
  .map svg {{ display: block; margin: 0 auto; }}
  .chart-toolbar {{ display: flex; justify-content: flex-end; align-items: center;
                   gap: 10px; max-width: {W}px; margin: 8px auto 0; }}
  .chart-status {{ font-size: 12.5px; color: #78716c; }}
  .btn {{ font-family: inherit; font-size: 14px; line-height: 1; color: #44403c;
        background: #ffffff; border: 1px solid #d6d3d1; border-radius: 4px;
        padding: 12px 16px; min-height: 44px; cursor: pointer; }}
  .btn:hover {{ background: #f5f5f4; color: #1c1917; }}
  .btn:focus-visible {{ outline: 2px solid #6b1111; outline-offset: 2px; }}
  .btn[disabled] {{ opacity: 0.6; cursor: default; }}
  .legend {{ background: #ffffff; border: 1px solid #e7e5e4; border-radius: 6px;
            padding: 16px 18px; margin-bottom: 6px; }}
  .legend h2 {{ font-size: 15px; margin: 0 0 8px; text-transform: uppercase;
               letter-spacing: 0.04em; }}
  .legend p {{ font-size: 13.5px; line-height: 1.5; margin: 0 0 10px; color: #44403c; }}
  .legend p b {{ color: #1c1917; }}
  .formula {{ font-size: 14px; background: #f5f5f4; border-radius: 4px;
             padding: 8px 10px; margin: 0 0 12px; }}
  .ramp {{ display: flex; align-items: center; gap: 8px; font-size: 13px; margin: 0 0 12px; }}
  .ramp .bar {{ flex: 1; height: 12px; border-radius: 2px;
    background: linear-gradient(to right, {sev_color(8.0)}, {sev_color(8.5)},
      {sev_color(9.0)}, {sev_color(9.5)}, {sev_color(10.0)}); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 6px; }}
  /* Wide tables scroll inside their own container instead of forcing the
     whole page sideways (the coupling quartile table is 759px at minimum). */
  .table-scroll {{ overflow-x: auto; -webkit-overflow-scrolling: touch;
                   max-width: 100%; }}
  .fig-scroll {{ overflow-x: auto; -webkit-overflow-scrolling: touch;
                 max-width: 100%; }}
  th {{ text-align: left; font-size: 11.5px; text-transform: uppercase;
       letter-spacing: 0.03em; color: #78716c; border-bottom: 1px solid #e7e5e4;
       padding: 4px 4px; }}
  td {{ padding: 5px 4px 1px; vertical-align: top; }}
  td.num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
  th.num {{ text-align: right; }}
  td .rg {{ color: #78716c; font-size: 11.5px; }}
  tr.driver td {{ padding: 0 4px 6px; font-size: 12px; color: #78716c;
                 border-bottom: 1px solid #f5f5f4; }}
  .sw {{ display: inline-block; width: 11px; height: 11px; border-radius: 2px;
        margin-right: 6px; vertical-align: -1px; }}
  .notes {{ margin-top: 22px; border-top: 1px solid #d6d3d1; padding-top: 14px; }}
  .notes h2 {{ font-size: 15px; margin: 0 0 8px; text-transform: uppercase;
              letter-spacing: 0.04em; }}
  .notes ol {{ margin: 0; padding-left: 20px; font-size: 13.5px; line-height: 1.55; color: #44403c; }}
  .notes li {{ margin-bottom: 6px; }}
  .sources {{ margin-top: 16px; font-size: 13px; line-height: 1.55; color: #57534e; }}
  .coupling {{ margin-top: 22px; border-top: 1px solid #d6d3d1; padding-top: 14px; }}
  .coupling h2 {{ font-size: 15px; margin: 0 0 8px; text-transform: uppercase;
              letter-spacing: 0.04em; }}
  .coupling h3 {{ font-size: 14px; margin: 18px 0 6px; }}
  .coupling h3:first-of-type {{ margin-top: 12px; }}
  .coupling p {{ font-size: 13.5px; line-height: 1.55; color: #44403c; margin: 0 0 10px; }}
  .coupling p b {{ color: #1c1917; }}
  .coupling p.method-note {{ font-size: 12.5px; color: #78716c; }}
  /* ipc-gap (v5) */
  .ipc-gap .gap-chart {{ margin: 6px 0 4px; overflow-x: auto;
                        -webkit-overflow-scrolling: touch; max-width: 100%; }}
  .ipc-gap .gap-chart svg {{ display: block; width: 100%; height: auto; }}
  /* end ipc-gap (v5) */
  /* one-picture (v6) */
  .one-picture {{ margin-top: 22px; border-top: 1px solid #d6d3d1; padding-top: 14px; }}
  .one-picture h2 {{ font-size: 15px; margin: 0 0 8px; text-transform: uppercase;
              letter-spacing: 0.04em; }}
  .one-picture p {{ font-size: 13.5px; line-height: 1.55; color: #44403c; margin: 0 0 10px; }}
  .one-picture p b {{ color: #1c1917; }}
  .one-picture figure {{ margin: 0; }}
  .one-picture figure svg {{ display: block; width: 100%; height: auto; }}
  .op-legend {{ font-size: 14px; line-height: 1.6; margin: 10px 0 0; color: #44403c; }}
  .op-swatch {{ display: inline-block; width: 22px; height: 0; vertical-align: middle;
            border-top: 3px solid #333; margin: 0 4px; }}
  .op-swatch.red {{ border-top-color: #b30000; }}
  .op-dot {{ display: inline-block; width: 10px; height: 10px; border-radius: 50%;
        background: #1f77b4; vertical-align: middle; margin: 0 4px; }}
  .op-note {{ font-size: 13.5px; line-height: 1.55; color: #44403c; }}
  .op-note p {{ margin: 8px 0; }}
  .op-note p.op-small {{ font-size: 12.5px; color: #78716c; }}
  /* end one-picture (v6) */
  .scatter-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px 16px;
                   margin: 10px 0 4px; }}
  .panel {{ background: #ffffff; border: 1px solid #e7e5e4; border-radius: 6px;
           padding: 10px 12px 8px; }}
  .panel h4 {{ font-size: 13.5px; margin: 0 0 4px; }}
  .panel h4 span {{ color: #78716c; font-weight: 400; }}
  .panel svg {{ display: block; width: 100%; height: auto; }}
  @page {{ size: Letter landscape; margin: 0.5in; }}
  @media print {{
    .map svg {{ width: 100%; height: auto; }}
    .chart-toolbar {{ display: none !important; }}
    .table-scroll, .fig-scroll, .ipc-gap .gap-chart, .scatter-grid {{
      overflow: visible; }}
  }}
  @media screen and (max-width: 900px) {{
    .map svg {{ width: 100%; height: auto; }}
    .scatter-grid {{ grid-template-columns: 1fr; }}
  }}
  @media screen and (max-width: 640px) {{
    .page {{ padding: 20px 16px 32px; }}
    h1 {{ font-size: 24px; }}
    /* Figures keep a legible minimum width and scroll inside their own
       container instead of shrinking to unreadability: treemap min text
       11.5px renders at 9.1px, one-picture axis ticks 12px at 9.0px, gap
       chart 10.5px at 9.1px. The page itself never scrolls sideways;
       each figure scrolls within its own box. The coupling panels are
       the exception: they fill the width (width: 100%, no scroller), so
       their 440px-wide SVGs shrink to the content width and their 10px
       text would render at ~7px. They get 13px SVG text instead
       (~9.2px at 360px), and the rotated y-axis label is hidden on
       phones — at 13px its tick neighbours would collide with it, and
       "Deaths against need" plus the section text already say the
       vertical axis is need. */
    .map .fig-scroll svg {{ min-width: 700px; }}
    .one-picture .fig-scroll svg {{ min-width: 1000px; }}
    .ipc-gap .gap-chart svg {{ min-width: 760px; }}
    .scatter-grid {{ grid-template-columns: 1fr; width: 100%; margin: 0 auto;
                    overflow-x: visible; }}
    .panel {{ padding: 8px 8px 6px; }}
    .panel svg text {{ font-size: 13px; }}
    .panel svg text[transform] {{ display: none; }}
  }}
</style>
</head>
<body>
<div class="page">
  <h1>People needing humanitarian aid in 2026, weighted by 2025 conflict deaths</h1>
  <p class="lede">Fourteen crises, <b>{need_tot["p50"]:.1f} million people</b> in need
  (P10&ndash;P90 {need_tot["p10"]:.1f}&ndash;{need_tot["p90"]:.1f}M). Each box&rsquo;s area is the
  <b>median</b> of its weighted area: people needing aid multiplied by a death multiplier.
  The weighted total is <b>{wtd_tot["p50"]:.1f}M</b>
  (P10&ndash;P90 {wtd_tot["p10"]:.1f}&ndash;{wtd_tot["p90"]:.1f}M).
  A darker inner core marks the P10 area, a dashed frame the P90 area &mdash; the spread
  between sources, drawn on the chart instead of averaged away. Colour is the INFORM
  Severity Index. Sudan is by far the largest box; Ukraine carries the highest multiplier.</p>

  <figure class="map chart" data-chart-slug="{CHART_SLUG}"
          data-chart-title="{html.escape(CHART_TITLE)}">
    <div class="fig-scroll">{''.join(svg)}</div>
    <div class="chart-toolbar">
      <span class="chart-status" role="status" aria-live="polite"></span>
      <button type="button" class="btn dl-png" hidden
              aria-label="Download this treemap as a PNG image">Download PNG</button>
    </div>
  </figure>

  <aside class="legend">
    <h2>How to read it</h2>
    <p><b>Area</b> &mdash; median weighted area. <b>Inner core</b> &mdash; P10 area.
    <b>Dashed frame</b> &mdash; P90 area. <b>Colour</b> &mdash; INFORM Severity Index
    (ACAPS, September 2026), 0&ndash;10. Every figure below is a median, with its P10&ndash;P90
    interval in grey.</p>
    <p class="formula">Weighted area = need &times; (1 + deaths &divide; 78,350)<br>
    78,350 is Ukraine&rsquo;s 2025 toll as counted by ACLED &mdash; the normaliser from v1,
    kept so the multipliers stay comparable. It is no longer a 1.00&ndash;2.00 scale:
    Ukraine&rsquo;s median multiplier is 2.19.</p>
    <div class="ramp"><span>8.0</span><span class="bar"></span><span>10.0</span>
    <span>&larr; INFORM Severity (all fourteen crises score 8.4&ndash;9.5, i.e. Very High)</span></div>
    <div class="table-scroll"><table>
      <tr><th>Crisis</th><th class="num">In need</th><th class="num">Deaths 2025</th>
      <th class="num">&times;</th><th class="num">Weighted</th><th class="num">Sev.</th></tr>
      {''.join(trows)}
    </table></div>
  </aside>

  {one_picture_section}

  {coupling_section}

  {ipc_section}

  <div class="notes">
    <h2>What this chart does not show</h2>
    <ol>
      <li><b>These are distributions, not counts.</b> Each crisis&rsquo;s deaths and need were
      fitted as metalog distributions from the spread across sources (UCDP low/best/high
      as P10/P50/P90, widened with the cross-source minimum and maximum as P5/P95), then
      sampled 10,000 times. The chart shows medians with P10&ndash;P90. The fits are
      smoothed three-term metalogs: fitted quantiles deviate from the stated source
      points at the tails &mdash; most visibly Myanmar, whose fitted P90 deaths (6,475)
      sit between UCDP&rsquo;s high (3,322) and the IISS figure (16,927).
      <b>v3 refit.</b> The unconstrained v2 fits dipped &mdash; 13 of the 20 fitted
      distributions were non-monotone (worst: Myanmar deaths, a drop of 9,620),
      which scrambled the need&ndash;deaths ranks in the simulation: the sampled
      Spearman correlation was 0.34 against the 0.48 the Gaussian copula at
      rho&nbsp;=&nbsp;0.5 implies. v3 refits the <i>same</i> quantile points with a
      monotone constraint (M&prime;(y)&nbsp;&ge;&nbsp;0); the sampled Spearman
      recovers to 0.48. The refit moves the published percentiles by under 2%
      except Myanmar deaths (P10 +8.5%, P50 +7.2%, P90 +4.3%), DR Congo deaths
      P50 (+4.9%) and Haiti deaths (+2.8%/+2.4%/+1.8%); the totals move under
      0.2% in every cell. The data are unchanged; only the fit changed.
      <b>v4.</b> Afghanistan&rsquo;s deaths are now a range, not a point: UCDP
      v26.1 low/best/high 180/332/870 as P10/P50/P90 (the low and high were
      retrieved from UCDP&rsquo;s own country-year file; see methodology-v4.md).
      The 3-term fit needed no compromise &mdash; it was already monotone and
      hits all three points exactly. Afghanistan&rsquo;s weighted area is now
      22.05M&ndash;22.24M (P10&ndash;P90) around the unchanged 22.09M median; the
      totals move under 0.1% in every cell.
      <b>v7.</b> Venezuela&rsquo;s need is now a distribution, not a point:
      OCHA&rsquo;s 7.9M, HumVenezuela&rsquo;s 12.4M critical tier and 18.2M broad
      count as P10/P50/P90 (see methodology-v7.md). The 3-term fit needed no
      compromise &mdash; it was already monotone and hits all three points
      exactly; the sampled P10/P50/P90 are 7.93/12.33/18.17M. Syria&rsquo;s need
      point moves 16.5M&nbsp;&rarr;&nbsp;15.6M (OCHA&rsquo;s own HNRP revision,
      2&nbsp;Apr&nbsp;2026). The totals move: need 180.89M&nbsp;&rarr;&nbsp;184.61M
      at the median (P10 175.99&nbsp;&rarr;&nbsp;177.83M,
      P90 185.84&nbsp;&rarr;&nbsp;192.63M); weighted
      230.91M&nbsp;&rarr;&nbsp;234.61M (P10 209.50&nbsp;&rarr;&nbsp;212.84M,
      P90 245.24&nbsp;&rarr;&nbsp;250.77M). No crisis is a point in both
      dimensions any more.
      <b>v8.</b> Three need fits are corrected to their sources (see
      methodology-v8.md): Sudan&rsquo;s low anchor
      30.0M&nbsp;&rarr;&nbsp;30.4M (the exact 2025 figure, OCHA Sudan HNRP 2025
      Executive Summary); Yemen&rsquo;s low point 18.6M &mdash; unsourced in any
      OCHA publication &mdash; is replaced by the 2026 HNRP revision 22.3M, so
      Yemen is now the 2026-only spread 22.3&ndash;23.1M; Myanmar&rsquo;s P10
      16.0M&nbsp;&rarr;&nbsp;16.2M (OCHA Myanmar HNRP 2026) and P90
      20.0M&nbsp;&rarr;&nbsp;21.9M (the revised post-earthquake figure), the
      spread labelled as scope disagreement between the in-plan count and the
      whole-country count. Unlike v7&rsquo;s Venezuela fit, none of the three
      was already monotone, so the constraint binds: the analytic quantiles
      deviate from the stated points by up to ~3% (Myanmar&rsquo;s bow:
      M(0.1)&nbsp;=&nbsp;15.81M, M(0.5)&nbsp;=&nbsp;16.68M against stated 16.2M).
      The totals move: need 184.61M&nbsp;&rarr;&nbsp;186.12M at the median (P10
      177.83&nbsp;&rarr;&nbsp;180.00M, P90 192.63&nbsp;&rarr;&nbsp;194.56M);
      weighted 234.61M&nbsp;&rarr;&nbsp;236.55M (P10
      212.84&nbsp;&rarr;&nbsp;215.04M, P90 250.77&nbsp;&rarr;&nbsp;252.73M).</li>
      <li><b>Myanmar&rsquo;s toll is the widest spread on the chart: 2,317 to 16,927 deaths.</b>
      UCDP counts 2,317; ACLED counts 15,468 and IISS 16,927. The median sits on
      UCDP&rsquo;s count, the ACLED/IISS figures in the upper tail. Consequence: Myanmar&rsquo;s
      median weighted area (17.4M) is <i>below</i> the v1 figure (19.4M) &mdash; not
      because Myanmar improved, but because v1 used ACLED&rsquo;s toll alone and v2&rsquo;s
      median uses UCDP&rsquo;s.</li>
      <li><b>Sudan&rsquo;s toll runs 18,447 to 90,837.</b> ACLED counts 18,447; UCDP&rsquo;s
      organised-violence total is 75,174 (low 20,890, high 90,837), of which 62,775
      are one-sided killings of civilians &mdash; the figure Our World in Data reports.
      The fitted median is 71,334 deaths.</li>
      <li><b>Gaza&rsquo;s death figure and need figure cover different ground.</b> The deaths
      cover the whole Israel&ndash;Palestine conflict (Gaza, the West Bank and Israel); the
      3.6M in need covers Gaza and the occupied Palestinian territories only. UCDP
      counts Gaza&rsquo;s deaths under Israel (14,563 in dataset v26.1; an earlier version
      read 14,525).</li>
      <li><b>Venezuela&rsquo;s multiplier is ~1.00 by construction, not by peace.</b> UCDP counts
      2 organised-conflict deaths in Venezuela in 2025. Criminal homicide runs
      ~6,884 a year (US State Department OSAC, 2024 data) &mdash; a different phenomenon,
      not counted here and not in the fit.</li>
      <li><b>The 1&ndash;2 weighting is a display choice, not a severity score.</b> Keeping
      v1&rsquo;s denominator (78,350) means Ukraine&rsquo;s median multiplier is 2.19 and its
      P90 is 2.65. A different denominator would rescale every box.</li>
      <li><b>Need is also a range where agencies disagree.</b> Myanmar 16.2&ndash;21.9M, Yemen
      22.3&ndash;23.1M, DR Congo 14.9&ndash;18.5M, Sudan 30.4&ndash;33.7M, Chad 4.0&ndash;4.5M, Colombia
      6.9&ndash;8.1M, Burkina Faso 4.4&ndash;4.5M, South Sudan 9.9&ndash;10.7M, Venezuela
      7.9&ndash;18.2M. The other five
      crises have single published figures, treated as points &mdash; no spread was invented.</li>
      <li><b>Need and deaths are correlated in the simulation (rho&nbsp;=&nbsp;0.5).</b> No
      source estimates that correlation; 0.5 is a judgement call. Totals are medians
      of the joint totals across crises, not sums of the per-crisis medians (the boxes
      sum to 232.4M at their medians; the joint weighted total&rsquo;s median is 236.6M).
      The coupling is drawn, not just stated, in the section above.</li>
      <li><b>Different years.</b> The need figures are for 2026; the deaths cover 2025 only.</li>
      <li><b>Severity is one current scale.</b> INFORM Severity Index, ACAPS September 2026
      release, 0&ndash;10. Gaza uses the Palestine country roll-up (8.4); the Gaza-specific
      September score could not be isolated from the ACAPS archive.</li>
      <li><b>Funding is thin almost everywhere.</b> OCHA&rsquo;s Financial Tracking Service
      has Venezuela 60.8% funded, Palestine 49.5%, Chad 49.0%, Colombia 47.2%, Haiti
      38.8%, South Sudan 35.7% and Burkina Faso 31.7% of requirements. The vintages
      differ: Venezuela, Palestine, Chad and Burkina Faso are as of about 1 December
      2026, while Colombia&rsquo;s figure is August 2026, South Sudan&rsquo;s is 4 September
      2026 and Haiti&rsquo;s is 26 July 2026.</li>
      <li><b>The coupling is drawn, not just stated.</b> The section above plots the joint
      trials: per-crisis scatters of deaths against need, the sampled Spearman
      correlation for each coupled crisis, and need conditional on deaths quartile.
      All fourteen crises are shown: eight with a full coupling, five as horizontal
      lines at their point-valued need (Syria, Ukraine, Haiti, Gaza &amp; OPT and,
      since v4, Afghanistan), and Venezuela as a vertical line at its point-valued
      deaths (2). Where there is nothing to correlate, no correlation
      is computed. The correlation is a modelling choice (rho&nbsp;=&nbsp;0.5,
      Gaussian copula), not a measured fact &mdash; the displays show what that
      choice does to the joint distribution, not what the world does.</li>
    </ol>
    <p class="sources"><b>Sources.</b> People in need: OCHA Global Humanitarian Overview 2026
    and country Humanitarian Needs and Response Plans / Humanitarian Programme Cycle data,
    via Concern Worldwide&rsquo;s 2026 ranking. 2025 conflict deaths: UCDP Country-Year Dataset
    on Organized Violence v26.1 (low/best/high per country), ACLED, IISS Armed Conflict
    Survey 2025, UN-verified counts (BINUH for Haiti). Severity: ACAPS INFORM Severity
    Index, September 2026. Method: per-crisis metalog distributions fitted from the source
    spread and sampled 10,000 times with the sipkit kernel (branch <i>metalog-fit</i>,
    HDR PRNG seed 1956, Gaussian copula rho 0.5); full data and fitted numbers in
    <i>data-v5.csv</i>, <i>mc-spec-v6.json</i> and <i>weighted-v6.json</i>. IPC
    Phase 3+ counts in the section above, with their sources, are in
    <i>ipc-gap-v6.json</i>, verified against <i>ipc-provenance.md</i>.
    Built 8 December 2026. Supersedes the 8 December v7 chart.</p>
  </div>
</div>
<script>{CHART_DOWNLOAD_JS}</script>
</body>
</html>
"""

    out = sys.argv[1] if len(sys.argv) > 1 else str(HERE / "index.html")
    with open(out, "w") as f:
        f.write(page)
    print(f"wrote {out} ({len(page)} bytes)")
    print(f"need total median {need_tot['p50']:.2f}M (P10 {need_tot['p10']:.2f}, P90 {need_tot['p90']:.2f})")
    print(f"weighted total median {wtd_tot['p50']:.2f}M (P10 {wtd_tot['p10']:.2f}, P90 {wtd_tot['p90']:.2f})")
    for r in order:
        x, y, w, h = rects[r["name"]]
        print(f"{r['name']:12s} x={x:6.1f} y={y:6.1f} w={w:6.1f} h={h:6.1f} "
              f"wtd_med={r['weighted']['p50']:6.2f} sev={r['sev']:.1f}")


if __name__ == "__main__":
    build()
