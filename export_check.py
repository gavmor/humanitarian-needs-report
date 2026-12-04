#!/usr/bin/env python3
"""Check the PNG-export feature: the page contract, and optionally a produced PNG.

Zero dependencies, same spirit as render_check.py.

  python3 export_check.py                      # structural checks on index.html
  python3 export_check.py some-export.png ...  # also validate produced PNG files

Exit 0 if every check passes, 1 otherwise.
"""
import re
import struct
import sys
import zlib
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

failures = []
checks = 0


def check(ok, label, detail=""):
    global checks
    checks += 1
    print(("  ok   " if ok else "  FAIL ") + label + (" -- " + detail if detail else ""))
    if not ok:
        failures.append(label)


class Collector(HTMLParser):
    """Collect the bits of the export contract we care about."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.figures = []          # one dict per <figure class="chart">
        self.svg_total = 0
        self.has_script = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if tag == "figure" and "chart" in cls:
            self.figures.append({"slug": a.get("data-chart-slug"), "svgs": 0,
                                 "buttons": [], "status": []})
        if tag == "svg":
            self.svg_total += 1
            if self.figures and self._in_figure():
                self.figures[-1]["svgs"] += 1
        if self.figures and self._in_figure():
            if "dl-png" in cls:
                self.figures[-1]["buttons"].append((tag, a))
            if "chart-status" in cls:
                self.figures[-1]["status"].append((tag, a))
        if tag == "script":
            self.has_script = True
        if tag not in ("br", "img", "meta", "link", "input", "hr"):
            self.stack.append((tag, cls))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def _in_figure(self):
        return any(t == "figure" and "chart" in c for t, c in self.stack)


def check_html(path):
    print("page contract: %s" % path.name)
    html = path.read_text(encoding="utf-8")
    p = Collector()
    p.feed(html)

    check(len(p.figures) > 0, "at least one figure.chart", "found %d" % len(p.figures))
    # every data visualisation on the page must be inside an exportable figure
    inside = sum(f["svgs"] for f in p.figures)
    check(inside == p.svg_total,
          "every <svg> on the page sits in an exportable figure.chart",
          "%d of %d" % (inside, p.svg_total))

    slugs = []
    for i, f in enumerate(p.figures):
        tag = "figure.chart[%d]" % i
        check(bool(f["slug"]), tag + " has data-chart-slug", repr(f["slug"]))
        slugs.append(f["slug"])
        check(f["svgs"] == 1, tag + " wraps exactly one <svg>", "%d" % f["svgs"])
        check(len(f["buttons"]) == 1, tag + " has exactly one .dl-png", "%d" % len(f["buttons"]))
        if f["buttons"]:
            btag, battrs = f["buttons"][0]
            check(btag == "button", tag + " .dl-png is a real <button>", btag)
            check(battrs.get("type") == "button", tag + " button has type=button",
                  repr(battrs.get("type")))
            check(bool(battrs.get("aria-label")), tag + " button has an aria-label",
                  repr(battrs.get("aria-label")))
            check("hidden" in battrs, tag + " button starts hidden (needs JS to enable)")
        check(len(f["status"]) == 1, tag + " has a .chart-status region")
        if f["status"]:
            _, sattrs = f["status"][0]
            check(sattrs.get("aria-live") == "polite", tag + " status is aria-live=polite",
                  repr(sattrs.get("aria-live")))

    check(len(set(slugs)) == len(slugs), "chart slugs are unique", repr(slugs))
    check(p.has_script, "export script is present")
    check("canvas.toBlob" in html or "toDataURL" in html, "export uses a canvas encoder")
    check(re.search(r"@media\s+print", html) is not None
          and re.search(r"\.chart-toolbar\s*\{[^}]*display:\s*none", html) is not None,
          "toolbar is hidden in print")
    print("")


def check_png(path):
    print("png: %s" % path.name)
    data = path.read_bytes()
    check(len(data) > 1024, "non-zero, non-trivial size", "%d bytes" % len(data))
    check(data[:8] == PNG_MAGIC, "PNG magic bytes 89 50 4E 47 0D 0A 1A 0A",
          data[:8].hex(" "))
    if data[:8] != PNG_MAGIC:
        print("")
        return

    off, types, crc_ok, truncated = 8, [], True, False
    while off < len(data):
        if off + 8 > len(data):
            truncated = True
            break
        (ln,) = struct.unpack(">I", data[off:off + 4])
        typ = data[off + 4:off + 8].decode("latin1")
        if off + 12 + ln > len(data):
            truncated = True
            types.append(typ)
            break
        (crc,) = struct.unpack(">I", data[off + 8 + ln:off + 12 + ln])
        if zlib.crc32(data[off + 4:off + 8 + ln]) & 0xFFFFFFFF != crc:
            crc_ok = False
        types.append(typ)
        off += 12 + ln
        if typ == "IEND":
            break
    check(not truncated, "chunk stream is complete (file not truncated)")
    check(crc_ok, "every chunk CRC is valid")
    check(bool(types) and types[0] == "IHDR" and types[-1] == "IEND",
          "IHDR first, IEND last", " ".join(types[:3] + (["..."] if len(types) > 4 else []) + types[-1:]))
    check(off == len(data), "no trailing bytes after IEND", "%d extra" % (len(data) - off))
    if truncated or not crc_ok:
        print("")
        return

    w, h, depth, ctype, _, _, inter = struct.unpack(">IIBBBBB", data[16:29])
    check(w > 200 and h > 200, "sensible dimensions", "%dx%d" % (w, h))
    check(depth == 8 and ctype in (2, 6) and inter == 0,
          "8-bit truecolour, non-interlaced", "depth=%d type=%d interlace=%d" % (depth, ctype, inter))
    if not (depth == 8 and ctype in (2, 6) and inter == 0):
        print("")
        return

    bpp = 4 if ctype == 6 else 3
    idat, off = b"", 8
    while off < len(data):
        (ln,) = struct.unpack(">I", data[off:off + 4])
        typ = data[off + 4:off + 8]
        if typ == b"IDAT":
            idat += data[off + 8:off + 8 + ln]
        off += 12 + ln
        if typ == b"IEND":
            break
    raw = None
    try:
        raw = zlib.decompress(idat)
    except zlib.error as exc:
        check(False, "IDAT stream decompresses", str(exc))
        print("")
        return
    check(len(raw) == h * (w * bpp + 1), "decoded scanlines match IHDR",
          "%d vs %d" % (len(raw), h * (w * bpp + 1)))
    if len(raw) != h * (w * bpp + 1):
        print("")
        return

    # Sample filtered bytes only where the filter is None/Up, cheap non-blank proxy:
    # decode properly instead, it is only a few megapixels.
    stride = w * bpp
    prev = bytearray(stride)
    pos = 0
    colors = {}
    opaque = True
    ystep = max(1, h // 200)
    for y in range(h):
        ft = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if ft == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ft == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ft == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                c = prev[i - bpp] if i >= bpp else 0
                b = prev[i]
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        elif ft != 0:
            check(False, "valid filter byte on every row", "row %d has %d" % (y, ft))
            return
        if y % ystep == 0:
            for x in range(0, w, max(1, w // 200)):
                o = x * bpp
                colors[bytes(line[o:o + bpp])] = 1
                if bpp == 4 and line[o + 3] != 255:
                    opaque = False
        prev = line

    check(len(colors) > 8, "image is not blank", "%d distinct colours sampled" % len(colors))
    if bpp == 4:
        check(opaque, "every sampled pixel is fully opaque (no transparent export)")
    print("")


def main(argv):
    check_html(HERE / "index.html")
    for p in argv:
        path = Path(p)
        if not path.is_file():
            check(False, "png file exists: %s" % p)
            continue
        check_png(path)
    print("%d checks, %d failed" % (checks, len(failures)))
    for f in failures:
        print("  FAILED: " + f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
