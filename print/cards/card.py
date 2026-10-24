"""AVITOR visiting card, laid out like the NITCO reference: black and white, only the logo in brand colour.
python card.py <out_dir>  ->  avitor_card_<name>.pdf per person, avitor_cards_all.pdf (print: 3.5 x 2 in + 0.125 in bleed, crop marks, vector, CMYK) and a PNG preview.
The QR is a placeholder (it reads "AVITOR - QR placeholder"): swap QR_DATA for the real link before printing."""
import os
import sys

import segno
from reportlab.lib.colors import CMYKColor
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "stickers"))
from kit import IN, logo, logo_h  # noqa: E402  (registers Inter as TEXT/TEXTM/TEXTB; the AVITOR logo paths)

K = CMYKColor(0, 0, 0, 1)                  # pure black: crisp small type, no registration fringe
K60 = CMYKColor(0, 0, 0, 0.6)
K35 = CMYKColor(0, 0, 0, 0.35)
W, H, BLEED = 3.5, 2.0, 0.125
PX = W / 736                               # the reference card measured at 736 px wide
TOP = 590                                  # its top edge in that screenshot

PEOPLE = [                                 # "+91 00000 00000" = placeholder until the real number is in
    {"name": "Diviyang Chheda", "title": "Board Member", "phone": "+91 7738388683"},
    {"name": "Jayesh Dharamshi", "title": "Board Member", "phone": "+91 00000 00000"},
    {"name": "Smeet Dharamshi", "title": "Sales Head", "phone": "+91 00000 00000"},
    {"name": "Keran Dharamshi", "title": "Technical Head", "phone": "+91 00000 00000"},
]
COMPANY = "JIVO SMART CLIMTECH SOLUTIONS PVT. LTD."
ADDRESS = ["A701, 7th Floor, Integrated Arcade (Karma Siddhi),", "Above Laxmi Farsan, Near Natural Ice Creams,",
           "RB Mehta Marg, Patel Chowk, Ghatkopar (E),", "Mumbai - 400077 (INDIA)", "Tel No.: +91 95941 32813"]
QR_DATA = "AVITOR Smart Hydronic System - QR placeholder, replace with the real link before printing"


def px(x, y):                              # reference screenshot pixels -> card inches (bottom-left origin)
    return x * PX, H - (y - TOP) * PX


def text(c, s, x, y, size, face="TEXT", col=K, right=False):
    c.setFillColor(col); c.setFont(face, size)
    (c.drawRightString if right else c.drawString)(x * IN, y * IN, s)


def icon_ring(c, cx, cy):
    c.setStrokeColor(K35); c.setLineWidth(0.45)
    c.circle(cx * IN, cy * IN, 0.068 * IN, stroke=1, fill=0)


def icon_phone(c, cx, cy):
    icon_ring(c, cx, cy)
    s = 0.034 * IN; x0, y0 = cx * IN, cy * IN
    c.saveState(); c.translate(x0, y0); c.rotate(-45)
    p = c.beginPath()                       # a handset: two ear/mouth pads joined by a curved grip
    p.roundRect(-1.0 * s, -0.42 * s, 0.55 * s, 0.84 * s, 0.2 * s); p.roundRect(0.45 * s, -0.42 * s, 0.55 * s, 0.84 * s, 0.2 * s)
    p.moveTo(-0.6 * s, -0.42 * s); p.curveTo(-0.3 * s, -0.95 * s, 0.3 * s, -0.95 * s, 0.6 * s, -0.42 * s)
    p.lineTo(0.6 * s, -0.12 * s); p.curveTo(0.3 * s, -0.55 * s, -0.3 * s, -0.55 * s, -0.6 * s, -0.12 * s); p.close()
    c.setFillColor(K); c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def icon_pin(c, cx, cy):
    icon_ring(c, cx, cy)
    r = 0.022; x0, y0 = cx, cy + 0.008
    p = c.beginPath()
    p.moveTo(x0 * IN, (y0 - 2.2 * r) * IN)
    p.curveTo((x0 - 0.5 * r) * IN, (y0 - 1.3 * r) * IN, (x0 - r) * IN, (y0 - 0.6 * r) * IN, (x0 - r) * IN, y0 * IN)
    p.curveTo((x0 - r) * IN, (y0 + 0.56 * r) * IN, (x0 - 0.56 * r) * IN, (y0 + r) * IN, x0 * IN, (y0 + r) * IN)
    p.curveTo((x0 + 0.56 * r) * IN, (y0 + r) * IN, (x0 + r) * IN, (y0 + 0.56 * r) * IN, (x0 + r) * IN, y0 * IN)
    p.curveTo((x0 + r) * IN, (y0 - 0.6 * r) * IN, (x0 + 0.5 * r) * IN, (y0 - 1.3 * r) * IN, x0 * IN, (y0 - 2.2 * r) * IN)
    p.close()
    c.setStrokeColor(K); c.setLineWidth(0.6); c.drawPath(p, stroke=1, fill=0)
    c.circle(x0 * IN, y0 * IN, 0.38 * r * IN, stroke=1, fill=0)


def qr(c, x, y, size):
    m = [list(row) for row in segno.make(QR_DATA, error="m").matrix]
    n = len(m); cell = size / n
    c.setFillColor(K)
    for j, row in enumerate(m):
        for i, v in enumerate(row):
            if v: c.rect((x + i * cell) * IN, (y + size - (j + 1) * cell) * IN, cell * IN * 1.02, cell * IN * 1.02, stroke=0, fill=1)


def card(c, ox, oy, PERSON):
    c.saveState(); c.translate(ox * IN, oy * IN)
    # logo, top-left, where NITCO sits (wordmark + tagline, brand colours on the red/blue bars, black letters)
    lw = 205 * PX
    logo(c, "lockup", 42 * PX, H - 30 * PX - logo_h("lockup", lw), lw, ink=K)
    # name, top-right
    x, y = px(689, 652); text(c, PERSON["name"], x, y, 10.2, "TEXTB", right=True)
    x, y = px(689, 680); text(c, PERSON["title"], x, y, 7.6, "TEXT", col=K60, right=True)
    # contact rows (phone, then the company and its address), same rhythm as the reference
    tx = 80 * PX
    icon_phone(c, *px(52, 815))
    text(c, PERSON["phone"], tx, px(0, 820)[1], 7.6)
    ay = 851                                                   # company + address block ends level with the QR, like the reference
    icon_pin(c, *px(52, ay))
    text(c, COMPANY, tx, px(0, ay + 5)[1], 6.4, "TEXTM")
    for k, line in enumerate(ADDRESS):
        text(c, line, tx, px(0, ay + 5 + 22.5 * (k + 1))[1], 6.2)
    # QR, bottom-right, in a hairline frame
    qx, qs = 557 * PX, 136 * PX
    qy = px(0, 969)[1]
    c.setStrokeColor(K35); c.setLineWidth(0.4); c.rect(qx * IN, qy * IN, qs * IN, qs * IN, stroke=1, fill=0)
    qr(c, qx + 6 * PX, qy + 6 * PX, qs - 12 * PX)
    c.restoreState()


def page(c, person, ph):
    ox, oy = 0.25 + BLEED, 0.25 + BLEED
    c.setFillColor(CMYKColor(0, 0, 0, 0)); c.rect((ox - BLEED) * IN, (oy - BLEED) * IN, (W + 2 * BLEED) * IN, (H + 2 * BLEED) * IN, stroke=0, fill=1)
    card(c, ox, oy, person)
    c.setStrokeColor(K); c.setLineWidth(0.25)                   # crop marks, outside the bleed
    for x in (ox, ox + W):
        for y0, y1 in ((oy - BLEED - 0.22, oy - BLEED - 0.04), (oy + H + BLEED + 0.04, oy + H + BLEED + 0.22)):
            c.line(x * IN, y0 * IN, x * IN, y1 * IN)
    for y in (oy, oy + H):
        for x0, x1 in ((ox - BLEED - 0.22, ox - BLEED - 0.04), (ox + W + BLEED + 0.04, ox + W + BLEED + 0.22)):
            c.line(x0 * IN, y * IN, x1 * IN, y * IN)
    c.showPage()
    return ox, oy


def build(out):
    """one print PDF per person, one PDF with all of them (a page each), and a PNG preview per person"""
    import pymupdf
    os.makedirs(out, exist_ok=True)
    pw, ph = W + 2 * BLEED + 0.5, H + 2 * BLEED + 0.5           # page = card + bleed + room for crop marks
    every = canvas.Canvas(os.path.join(out, "avitor_cards_all.pdf"), pagesize=(pw * IN, ph * IN))
    every.setTitle("AVITOR visiting cards"); every.setAuthor("Jivo Smart Climtech Solutions")
    for person in PEOPLE:
        slug = person["name"].lower().replace(" ", "_")
        pdf = os.path.join(out, f"avitor_card_{slug}.pdf")
        c = canvas.Canvas(pdf, pagesize=(pw * IN, ph * IN))
        c.setTitle(f"AVITOR visiting card - {person['name']}"); c.setAuthor("Jivo Smart Climtech Solutions")
        ox, oy = page(c, person, ph); c.save()
        page(every, person, ph)
        clip = pymupdf.Rect(ox * 72, (ph - oy - H) * 72, (ox + W) * 72, (ph - oy) * 72)
        pymupdf.open(pdf)[0].get_pixmap(dpi=600, clip=clip).save(os.path.join(out, f"avitor_card_{slug}.png"))
        print("->", pdf)
    every.save()


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "out"))
