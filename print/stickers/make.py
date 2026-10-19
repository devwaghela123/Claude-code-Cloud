"""Build the five sticker drafts.
  SF_TTF_DIR=<dir with SF-BOLD/MEDIUM/REGULAR.ttf> python make.py <out_dir>
Per draft: <n>_<name>.pdf  (page 1: 36 x 36 in placement guide at 100%; then one page per sticker at 100%
with 0.125 in bleed, CutContour die line, crop marks) and <n>_<name>_preview.png."""
import os
import sys

import pymupdf
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.dirname(__file__))
from kit import print_page, layout_page  # noqa: E402
from drafts import DRAFTS  # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for i, mk in enumerate(DRAFTS, start=1):
    name, note, stickers = mk()
    # sanity: inside the 3 ft panel, no overlaps (with a 0.4 in gap)
    for s in stickers:
        x, y = s.at
        assert x >= 0 and y >= 0 and x + s.w <= 36 and y + s.h <= 36, f"{name} {s.sid} off panel"
    for a in stickers:
        for b in stickers:
            if a is b: continue
            if a.at[0] < b.at[0] + b.w + 0.4 and b.at[0] < a.at[0] + a.w + 0.4 and a.at[1] < b.at[1] + b.h + 0.4 and b.at[1] < a.at[1] + a.h + 0.4:
                if a.shape[0] != "poly" and b.shape[0] != "poly":
                    print(f"  ! {name}: {a.sid} and {b.sid} are closer than 0.4 in")
    slug = name.split(" - ")[1].lower().replace(" ", "_")
    pdf = os.path.join(out, f"{i}_{slug}.pdf")
    c = canvas.Canvas(pdf)
    c.setTitle(f"AVITOR stickers - {name}")
    c.setAuthor("Jivo Smart Climtech Solutions")
    layout_page(c, stickers, name, note=note)
    for s in stickers:
        print_page(c, s, name)
    c.save()
    doc = pymupdf.open(pdf)
    pix = doc[0].get_pixmap(dpi=24)
    pix.save(os.path.join(out, f"{i}_{slug}_preview.png"))
    area = sum(s.w * s.h for s in stickers)
    print(f"{name}: {len(stickers)} stickers, {area / 1296 * 100:.0f}% of the panel, {doc.page_count} pages -> {pdf}")
