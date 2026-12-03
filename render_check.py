#!/usr/bin/env python3
"""Render-check the treemap page: WeasyPrint with a wide page so the whole
flex row (map + legend side by side) fits on one sheet, then rasterize."""
import sys
from pathlib import Path
from weasyprint import HTML, CSS

html_path = str(Path(__file__).resolve().parent / "index.html")
out_pdf = sys.argv[1] if len(sys.argv) > 1 else "/tmp/treemap-wide.pdf"
# 14in x 9.5in landscape, small margins -> ~1296px content width at 96dpi
css = CSS(string="@page { size: 14in 9.5in landscape; margin: 0.35in; }")
HTML(filename=html_path).write_pdf(out_pdf, stylesheets=[css])
print(f"wrote {out_pdf}")
