"""Print-ready sticker PDFs at 100 %: trim size + 3 mm bleed, magenta cut line (rounded 3 mm corners) on its own,
plus a one-page proof sheet with every sticker at true size.   python3 print/stickers_v3/make_print.py
"""
import os

from reportlab.lib.colors import CMYKColor
from reportlab.lib.units import inch, mm
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
ART, OUT = os.path.join(HERE, "art"), os.path.join(HERE, "print")
os.makedirs(OUT, exist_ok=True)
BLEED, RAD = 3 * mm, 3 * mm
CUT = CMYKColor(0, 1, 0, 0, spotName="CutContour")
STICKERS = [  # file, trim width x height (inches): 6x6 = 6 x 6, 4x6 = 6 long x 4 tall
    ("wordmark_4x10", 10, 4), ("lockup_8x8", 8, 8), ("symbol_6x6", 6, 6),
    ("symbol_4x6", 6, 4), ("seal_6x6", 6, 6), ("seal_4x6", 6, 4),
]


def one(name, w_in, h_in):
    w, h = w_in * inch, h_in * inch
    c = canvas.Canvas(os.path.join(OUT, f"{name}.pdf"), pagesize=(w + 2 * BLEED, h + 2 * BLEED))
    c.setTitle(f"AVITOR sticker {name} ({w_in} x {h_in} in, 3 mm bleed)")
    c.drawImage(os.path.join(ART, f"{name}.png"), BLEED, BLEED, w, h, mask="auto")   # art is 300 dpi at trim size
    c.setStrokeColor(CUT)
    c.setLineWidth(0.25)
    c.roundRect(BLEED, BLEED, w, h, RAD, stroke=1, fill=0)
    c.showPage()
    c.save()


for s in STICKERS:
    one(*s)

# proof sheet: A3 landscape, everything at 100 %
A3 = (420 * mm, 297 * mm)
c = canvas.Canvas(os.path.join(OUT, "proof_sheet_A3_100pc.pdf"), pagesize=A3)
c.setFont("Helvetica-Bold", 14)
c.drawString(15 * mm, A3[1] - 15 * mm, "AVITOR stickers v3 - all at 100 %  (print A3, no scaling; check with a ruler)")
x, y, row_h = 15 * mm, A3[1] - 30 * mm, 0
for name, w_in, h_in in STICKERS:
    w, h = w_in * inch, h_in * inch
    if x + w > A3[0] - 15 * mm:
        x, y, row_h = 15 * mm, y - row_h - 14 * mm, 0
    if y - h < 15 * mm:                     # page full: next page
        c.showPage()
        x, y, row_h = 15 * mm, A3[1] - 20 * mm, 0
    c.drawImage(os.path.join(ART, f"{name}.png"), x, y - h, w, h, mask="auto")
    c.setStrokeColor(CUT)
    c.setLineWidth(0.4)
    c.roundRect(x, y - h, w, h, RAD, stroke=1, fill=0)
    c.setFont("Helvetica", 8)
    c.setFillColorRGB(0, 0, 0)
    c.drawString(x, y - h - 5 * mm, f"{name}  ·  {w_in} in long x {h_in} in tall  ({w_in * 25.4:.1f} x {h_in * 25.4:.1f} mm)")
    x += w + 10 * mm
    row_h = max(row_h, h)
c.showPage()
c.save()
print("PDFs in", OUT, sorted(os.listdir(OUT)))
