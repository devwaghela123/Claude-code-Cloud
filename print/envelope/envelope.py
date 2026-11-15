"""Jivo + AVITOR envelopes for documents and cheques. Same system as the visiting cards: black and white, only the
AVITOR wordmark in brand colour, Inter type, the red | blue bar as the one accent.

python envelope.py  ->  out/
  avitor_envelope_DL.pdf        DL 220 x 110 mm (cheques, A4 folded in three): front, back, inside security tint
  avitor_envelope_C4.pdf        C4 229 x 324 mm (A4 flat): front, back, inside security tint
  avitor_envelope_DL_flat.pdf   DL flat die layout (wallet flap), for a printer who converts the envelope himself
  preview/*.png                 page previews
Each print page: 3 mm bleed, crop marks, CMYK, vector.

Why a security tint inside: a dense printed pattern on the inner face stops a cheque or a document from being read
through the paper against the light (standard for cheque / payslip envelopes). Print it on the inside face only.
"""
import os
import sys

from reportlab.lib.colors import CMYKColor, CMYKColorSep, Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "stickers"))
from kit import IN, INK, CUT, logo, logo_h  # noqa: E402  (registers Inter: TEXT / TEXTM / TEXTB)

MM = IN / 25.4
K = CMYKColor(0, 0, 0, 1)
K60 = CMYKColor(0, 0, 0, 0.6)
K35 = CMYKColor(0, 0, 0, 0.35)
K12 = CMYKColor(0, 0, 0, 0.12)
TINT = CMYKColor(0, 0, 0, 0.42)
# invisible UV-fluorescent ink: its own spot plate. Alternate is 0% so it never prints visibly by mistake.
UV = CMYKColorSep(0, 0, 0, 0, spotName="UV_INVISIBLE")
JIVO_AR = 504 / 1428   # height / width of jivo_logo.png
BLEED = 3.0  # mm

# company details: same source as the visiting cards (print/cards/card.py)
COMPANY = "JIVO SMART CLIMTECH SOLUTIONS PVT. LTD."
ADDRESS = ["A701, 7th Floor, Integrated Arcade (Karma Siddhi),", "Above Laxmi Farsan, Near Natural Ice Creams,",
           "RB Mehta Marg, Patel Chowk, Ghatkopar (E),", "Mumbai - 400077 (INDIA)"]
PHONES = "+91 98201 12340  |  +91 91526 13999"
WEB = "jivoscs.com"
# Jivo logo (Dev, 14 Nov: "we need both logos"). Drop the official file here as jivo_logo.png (transparent, high-res)
# or jivo_logo.svg-converted PNG; until then a marked placeholder box shows where it goes. Never redraw their logo.
JIVO_LOGO = os.path.join(HERE, "jivo_logo.png")


def jivo(c, x, y, w, h, align="r"):
    """Jivo logo in a box w x h mm whose bottom-right (align r) / bottom-centre (align c) is at x, y mm."""
    x0 = x - w if align == "r" else x - w / 2
    if os.path.exists(JIVO_LOGO):
        from reportlab.lib.utils import ImageReader
        img = ImageReader(JIVO_LOGO); iw, ih = img.getSize()
        k = min(w / iw, h / ih); dw, dh = iw * k, ih * k
        dx = x0 + (w - dw) if align == "r" else x0 + (w - dw) / 2
        c.drawImage(img, dx * MM, y * MM, dw * MM, dh * MM, mask="auto")
    else:
        c.setStrokeColor(CMYKColor(0, 0, 0, 0.35)); c.setLineWidth(0.5); c.setDash(2, 1.5)
        c.rect(x0 * MM, y * MM, w * MM, h * MM, stroke=1, fill=0); c.setDash()
        t(c, "JIVO LOGO", x0 + w / 2, y + h / 2 - 1.2, 6.0, "TEXTB", CMYKColor(0, 0, 0, 0.4), "c", track=0.2)


def t(c, s, x, y, size, face="TEXT", col=K, align="l", track=0.0):
    """text at x, y in mm (baseline); align l / c / r; track in em"""
    c.setFillColor(col)
    w = pdfmetrics.stringWidth(s, face, size) + track * size * (len(s) - 1)
    X = x * MM - (w if align == "r" else w / 2 if align == "c" else 0)
    o = c.beginText(); o.setFont(face, size); o.setCharSpace(track * size); o.setTextOrigin(X, y * MM); o.textLine(s)
    c.drawText(o)


def crop_marks(c, W, H):
    c.setStrokeColor(K); c.setLineWidth(0.25)
    b, L, g = BLEED, 5.0, 1.0
    for x in (0, W):
        for y in (0, H):
            sx = -1 if x == 0 else 1; sy = -1 if y == 0 else 1
            c.line((x + b) * MM, (y + b + sy * (b + g)) * MM, (x + b) * MM, (y + b + sy * (b + g + L)) * MM)
            c.line((x + b + sx * (b + g)) * MM, (y + b) * MM, (x + b + sx * (b + g + L)) * MM, (y + b) * MM)


def page(c, W, H, name, draw):
    """one print page: trim W x H mm + bleed + crop marks; draw(c) works in trim coordinates (mm, origin bottom-left)"""
    m = BLEED + 9
    c.setPageSize(((W + 2 * m) * MM, (H + 2 * m) * MM))
    c.saveState(); c.translate((m - BLEED) * MM, (m - BLEED) * MM)
    c.saveState(); c.translate(BLEED * MM, BLEED * MM); draw(c); c.restoreState()
    crop_marks(c, W, H)
    c.restoreState()
    t(c, name, m, m - BLEED - 6.5, 5.5, col=K60)
    c.showPage()


def bar(c, x, y, w, h):
    """the red | blue brand bar (as under the AVITOR wordmark)"""
    c.setFillColor(INK["red"]); c.rect(x * MM, y * MM, w / 2 * MM, h * MM, stroke=0, fill=1)
    c.setFillColor(INK["blue"]); c.rect((x + w / 2) * MM, y * MM, w / 2 * MM, h * MM, stroke=0, fill=1)


def front(W, H, s):
    """s = scale (DL = 1). Wordmark top left, company line under it, the brand bar along the bottom edge (into the
    bleed), a quiet 'To' line for the addressee."""
    def draw(c):
        mx, my = 14 * s, 14 * s
        lw = 46 * s
        lh = logo_h("wordmark", lw / 25.4) * 25.4
        logo(c, "wordmark", mx / 25.4, (H - my - lh) / 25.4, lw / 25.4, ink=K)
        jw = 34 * s; jh = jw * JIVO_AR
        jivo(c, W - mx, H - my - jh, jw, jh, "r")
        t(c, COMPANY, W - mx, H - my - jh - 5.0 * s, 5.4 * s, "TEXTM", K60, "r", track=0.14)
        # microtext above the brand bar: reads as a fine rule; under a loupe it says the line (banknote-style)
        mt = "WEATHER CHANGES. AVITOR DOESN'T.   " * 40
        c.saveState(); p_ = c.beginPath(); p_.rect(mx * MM, 0, (W - 2 * mx) * MM, 10 * MM); c.clipPath(p_, stroke=0)
        t(c, mt, mx, 1.6 * s + 1.2, 1.3, "TEXTM", K35, track=0.05); c.restoreState()
        uv_front(c, W, H, s, UV)
        # addressee block: right of centre, lower half
        ax = W * 0.48; ay = H * 0.47
        t(c, "TO", ax, ay, 6.0 * s, "TEXTB", K35, track=0.3)
        c.setStrokeColor(K12); c.setLineWidth(0.4)
        for k in range(4):
            yy = ay - (8.5 + k * 8.5) * s
            c.line(ax * MM, yy * MM, (W - 14 * s) * MM, yy * MM)
        bar(c, -BLEED, -BLEED, W + 2 * BLEED, BLEED + 1.6 * s)
    return draw


def back(W, H, s, flap):
    """flap = flap depth in mm on the back (where the return address sits, as on the cards' address block)"""
    def draw(c):
        cy = H - 26 * s
        jivo(c, W / 2, cy + 12.5 * s, 24 * s, 24 * s * JIVO_AR, "c")
        t(c, "IF UNDELIVERED, PLEASE RETURN TO", W / 2, cy + 9.5 * s, 5.0 * s, "TEXTB", K35, "c", track=0.28)
        t(c, COMPANY, W / 2, cy + 3.8 * s, 6.4 * s, "TEXTB", K, "c", track=0.08)
        lines = [" ".join(ADDRESS[:2]), " ".join(ADDRESS[2:]), PHONES + "   ·   " + WEB]
        for i, line in enumerate(lines):
            t(c, line, W / 2, cy - (1.8 + i * 3.6) * s, 5.6 * s, "TEXT", K60, "c")
        # small wordmark low on the back, centred
        lw = 20 * s
        lh = logo_h("wordmark", lw / 25.4) * 25.4
        logo(c, "wordmark", (W / 2 - lw / 2) / 25.4, (10 * s) / 25.4, lw / 25.4, ink=K)
        uv_back(c, W, H, s, UV)
    return draw


# ---------------------------------------------------------------- the easter egg: invisible UV ink (Dev, 15 Nov)
# Like the model label Apple hides on its boxes, but ours is a deadpan "rating plate" for the envelope itself.
# Invisible in daylight; glows blue-white under a UV torch. Printed as its own plate in invisible UV-fluorescent ink.
PLATE = [("UNDER UV? YOU'RE OUR KIND OF ENGINEER.", "TEXTB", 6.4, 0.14),
         ("MODEL  ENVELOPE · {model}", "TEXTM", 5.0, 0.12),
         ("CONTENTS  IMPORTANT", "TEXTM", 5.0, 0.12),
         ("REFRIGERANT  NONE.  OURS STAYS SEALED IN THE MACHINE.", "TEXTM", 5.0, 0.12),
         ("WARRANTY  3 YEARS ON THE OUTDOOR UNIT*.  NOT ON THIS ENVELOPE.", "TEXTM", 5.0, 0.12),
         ("*Terms and conditions apply.", "TEXT", 4.0, 0.06)]


def uv_back(c, W, H, s, col, model=None):
    model = model or ("DL" if W < 250 else "C4")
    bw, bh = 128 * s, 34 * s
    x0, y0 = W / 2 - bw / 2, 22 * s
    c.saveState(); c.setStrokeColor(col); c.setFillColor(col); c.setLineWidth(0.6)
    if isinstance(col, CMYKColorSep): c.setStrokeOverprint(True); c.setFillOverprint(True)
    c.roundRect(x0 * MM, y0 * MM, bw * MM, bh * MM, 2.2 * s * MM, stroke=1, fill=0)
    c.line((x0 + 4 * s) * MM, (y0 + bh - 9.5 * s) * MM, (x0 + bw - 4 * s) * MM, (y0 + bh - 9.5 * s) * MM)
    y = y0 + bh - 6.6 * s
    for i, (line, face, size, tr) in enumerate(PLATE):
        t(c, line.format(model=model), W / 2, y, size * s, face, col, "c", track=tr)
        y -= (5.8 if i == 0 else 4.6) * s
    c.restoreState()


def uv_front(c, W, H, s, col):
    c.saveState()
    if isinstance(col, CMYKColorSep): c.setFillOverprint(True)
    t(c, "PSST. FLIP ME OVER. BRING A UV LIGHT.", 14 * s, 10 * s, 5.6 * s, "TEXTB", col, track=0.22)
    c.restoreState()


def uv_plate(W, H, s):
    """the UV plate on its own, in black, for the plate maker (print in invisible UV ink, not black!)"""
    def draw(c):
        uv_back(c, W, H, s, K)
    return draw


def uv_front_plate(W, H, s):
    def draw(c):
        uv_front(c, W, H, s, K)
    return draw


def inside(W, H, s):
    """security tint: fine interlocking diagonal lines + repeated micro-wordmark text; ~40% black, defeats see-through"""
    def draw(c):
        c.saveState()
        p = c.beginPath(); p.rect(-BLEED * MM, -BLEED * MM, (W + 2 * BLEED) * MM, (H + 2 * BLEED) * MM); c.clipPath(p, stroke=0)
        c.setFillColor(CMYKColor(0, 0, 0, 0.18)); c.rect(-BLEED * MM, -BLEED * MM, (W + 2 * BLEED) * MM, (H + 2 * BLEED) * MM, stroke=0, fill=1)
        c.setStrokeColor(TINT); c.setLineWidth(0.55)
        step = 1.6
        n = int((W + H) / step) + 10
        for k in range(-n, n):
            x0 = k * step
            c.line(x0 * MM, -BLEED * MM, (x0 + H + 2 * BLEED) * MM, (H + BLEED) * MM)
            c.line((x0 + H + 2 * BLEED) * MM, -BLEED * MM, x0 * MM, (H + BLEED) * MM)
        word = "AVITOR · JIVO SMART CLIMTECH · CONFIDENTIAL · "
        c.setFillColor(CMYKColor(0, 0, 0, 0.55))
        size = 4.2; y = -BLEED + 2
        row = 0
        while y < H + BLEED:
            off = (row % 2) * 12
            line = word * 30
            t(c, line, -BLEED - off, y, size, "TEXTB", CMYKColor(0, 0, 0, 0.55), track=0.12)
            y += 3.2; row += 1
        c.restoreState()
    return draw


def flat_dl(c):
    """DL wallet envelope, flat: body 220 x 110 front panel + back panel (folded at the bottom), wallet flap 40 mm,
    side flaps 15 mm. CutContour = cut, dashed = fold. Artwork placed on the faces as they end up outside."""
    W, H = 220.0, 110.0
    FL, SF = 40.0, 15.0
    TW, TH = W + 2 * SF, H + H + FL        # sheet layout: front panel at bottom, back panel above it, flap on top
    m = 14
    c.setPageSize(((TW + 2 * m) * MM, (TH + 2 * m) * MM))
    c.translate(m * MM, m * MM)
    ox = SF
    # artwork: front panel (y 0..H), back panel (H..2H) rotated? back panel reads from the back after folding, so draw upright
    c.saveState(); c.translate(ox * MM, 0); front(W, H, 1.0)(c); c.restoreState()
    c.saveState(); c.translate(ox * MM, H * MM); back(W, H, 1.0, FL + 30)(c); c.restoreState()
    # cut line
    c.setStrokeColor(CUT); c.setLineWidth(0.5)
    p = c.beginPath()
    p.moveTo(ox * MM, 0)
    p.lineTo((ox + W) * MM, 0)
    p.lineTo((ox + W) * MM, 6 * MM); p.lineTo((ox + W + SF) * MM, 14 * MM); p.lineTo((ox + W + SF) * MM, (2 * H - 14) * MM)
    p.lineTo((ox + W) * MM, (2 * H - 6) * MM); p.lineTo((ox + W) * MM, 2 * H * MM)
    p.curveTo((ox + W) * MM, (2 * H + FL * 0.7) * MM, (ox + W - 20) * MM, (2 * H + FL) * MM, (ox + W - 30) * MM, (2 * H + FL) * MM)
    p.lineTo((ox + 30) * MM, (2 * H + FL) * MM)
    p.curveTo((ox + 20) * MM, (2 * H + FL) * MM, ox * MM, (2 * H + FL * 0.7) * MM, ox * MM, 2 * H * MM)
    p.lineTo(ox * MM, (2 * H - 6) * MM); p.lineTo(0, (2 * H - 14) * MM); p.lineTo(0, 14 * MM); p.lineTo(ox * MM, 6 * MM)
    p.close(); c.drawPath(p, stroke=1, fill=0)
    # fold lines
    c.setStrokeColor(K35); c.setDash(3, 2); c.setLineWidth(0.4)
    c.line(ox * MM, H * MM, (ox + W) * MM, H * MM)
    c.line(ox * MM, 2 * H * MM, (ox + W) * MM, 2 * H * MM)
    c.line(ox * MM, 6 * MM, ox * MM, (2 * H - 6) * MM); c.line((ox + W) * MM, 6 * MM, (ox + W) * MM, (2 * H - 6) * MM)
    c.setDash()
    t(c, "DL wallet envelope, flat die layout · magenta = cut (CutContour) · dashed = fold · gum strip on the flap underside",
      0, -8, 6, col=K60)
    c.showPage()


def build(out):
    os.makedirs(out, exist_ok=True)
    for name, (W, H, s, flap) in {"DL": (220.0, 110.0, 1.0, 40.0), "C4": (324.0, 229.0, 1.45, 60.0)}.items():
        path = os.path.join(out, f"avitor_envelope_{name}.pdf")
        c = canvas.Canvas(path); c.setTitle(f"AVITOR envelope {name}"); c.setAuthor("Jivo Smart Climtech Solutions")
        page(c, W, H, f"AVITOR envelope {name} {W:.0f} x {H:.0f} mm · FRONT · 3 mm bleed · CMYK", front(W, H, s))
        page(c, W, H, f"AVITOR envelope {name} {W:.0f} x {H:.0f} mm · BACK (flap side; return address on the flap)", back(W, H, s, flap))
        page(c, W, H, f"AVITOR envelope {name} {W:.0f} x {H:.0f} mm · INSIDE security tint (print on the inner face only)", inside(W, H, s))
        page(c, W, H, f"AVITOR envelope {name} · UV PLATE, FRONT: print in INVISIBLE UV-FLUORESCENT ink (spot UV_INVISIBLE), shown here in black", uv_front_plate(W, H, s))
        page(c, W, H, f"AVITOR envelope {name} · UV PLATE, BACK: print in INVISIBLE UV-FLUORESCENT ink (spot UV_INVISIBLE), shown here in black", uv_plate(W, H, s))
        c.save(); print("wrote", path)
    path = os.path.join(out, "avitor_envelope_DL_flat.pdf")
    c = canvas.Canvas(path); c.setTitle("AVITOR DL envelope flat"); flat_dl(c); c.save(); print("wrote", path)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out"))
