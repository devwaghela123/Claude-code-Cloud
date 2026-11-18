"""AVITOR visiting cards, laid out like the NITCO reference: black and white, only the logo in brand colour, front only.
python card.py [out_dir]  ->  avitor_cards_all.pdf (one card per page: 3.5 x 2 in + 0.125 in bleed, crop marks, vector, CMYK)
and a PNG preview per person in out_dir/preview/."""
import os
import sys

import segno
from reportlab.lib.colors import CMYKColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "stickers"))
from kit import IN, INK, LOGOS  # noqa: E402  (registers Inter as TEXT/TEXTM/TEXTB; the AVITOR logo paths)

K = CMYKColor(0, 0, 0, 1)                  # pure black: crisp small type, no registration fringe
K55 = CMYKColor(0, 0, 0, 0.55)
K30 = CMYKColor(0, 0, 0, 0.3)
W, H, BLEED = 3.5, 2.0, 0.125
PX = W / 736                               # the reference card measured at 736 px wide
TOP = 590                                  # its top edge in that screenshot

DOMAIN = "jivoscs.com"
TBD = "+91 00000 00000"                    # placeholder until the real number is in
# name, title ("Role - Department" sets on two lines), phone. Email = first name @ DOMAIN unless in EMAILS.
PEOPLE = [
    ("Jayessh Dharamshi", "Chairman", "+91 91677 23531"),
    ("Vasant Chheda", "Chief Mentor", TBD),                   # title agreed 18 Nov; his own mobile still to come
    ("Diviyang Chheda", "Managing Director", "+91 98203 14722"),
    ("Keran Dharamshi", "Director - Product & Innovation", "+91 95948 41234"),
    ("Smeet Dharamshi", "General Manager - Sales & Business Development", "+91 88288 12340"),
    ("Hetavi Dharamshi", "Manager - Human Resource & Administration", "+91 98337 13156"),
    ("Bhavesh Mistry", "General Manager - SCM", "+91 99781 28728"),
    ("Vrushali Yadav", "Manager - Product Development", "+91 91526 13999"),
    ("Jash Dharamshi", "General Manager - Service Operations", "+91 99302 12340"),
    ("Dev Waghela", "Senior Executive - Brand Communication & Marketing", "+91 95944 39233"),
    ("Hardik Shah", "Software & Tech Consultant", "+91 93210 12106"),
]
COMPANY = "JIVO SMART CLIMTECH SOLUTIONS PVT. LTD."
ADDRESS = ["A701, 7th Floor, Integrated Arcade (Karma Siddhi),", "Above Laxmi Farsan, Near Natural Ice Creams,",
           "RB Mehta Marg, Patel Chowk, Ghatkopar (E),", "Mumbai - 400077 (INDIA)"]
OFFICE = ["+91 98201 12340", "+91 91526 13999"]    # a person whose own number is one of these does not repeat it in the address
# each card's QR opens that person's contact page (contact_page/: save contact, call, WhatsApp, in one tap).
# live on Vercel. If the address changes, set CARD_URL and rebuild the cards and the pages (contact_page/README.md).
CARD_URL = "https://contacts-page-rho.vercel.app/{slug}"

# everything on the card 15% larger: the first print read too small in hand (Dev, 18 Nov). The card stays 3.5 x 2 in;
# the margins tighten to make room (left/right/top 30 ref px = 0.143 in, still inside the 0.125 in safe zone).
S = 1.15
ML, MR, MT = 30, 706, 36               # new left edge, right edge, top margin (reference px; were 42, 689, 38)
Y0 = 764                               # first contact row (reference px; was 772): pulled up so the larger block keeps a safe bottom margin
# type sizes (pt): the 15 Nov sizes x S
S_NAME, S_TITLE, S_ROW, S_CO, S_ADDR = (round(v * S, 2) for v in (9.0, 5.3, 6.4, 5.1, 4.85))
ADDR_STEP = 16.5                       # address line pitch in reference px, before S


def lx(x):                                 # a left-anchored reference x -> scaled reference x
    return ML + (x - 42) * S


def rx(x):                                 # a right-anchored reference x -> scaled reference x
    return MR - (689 - x) * S


def px(x, y):                              # reference screenshot pixels -> card inches (bottom-left origin), y scaled from the top
    return x * PX, H - (MT + (y - TOP - 38) * S) * PX


def text(c, s, x, y, size, face="TEXT", col=K, right=False, track=0.0):
    c.setFillColor(col)
    t = c.beginText(); t.setFont(face, size); t.setCharSpace(track * size)
    w = pdfmetrics.stringWidth(s, face, size) + track * size * (len(s) - 1)
    t.setTextOrigin((x * IN - w) if right else x * IN, y * IN); t.textLine(s)
    c.drawText(t)


# ---------------------------------------------------------------- line icons in a hairline ring (inches)
R = 0.056


def scaled(f):                             # draw an icon S times larger about its centre
    def g(c, cx, cy):
        c.saveState(); c.translate(cx * IN, cy * IN); c.scale(S, S); c.translate(-cx * IN, -cy * IN)
        f(c, cx, cy); c.restoreState()
    return g


def ring(c, cx, cy):
    c.setStrokeColor(K30); c.setLineWidth(0.4)
    c.circle(cx * IN, cy * IN, R * IN, stroke=1, fill=0)
    c.setStrokeColor(K); c.setFillColor(K); c.setLineWidth(0.5); c.setLineCap(1); c.setLineJoin(1)


@scaled
def icon_phone(c, cx, cy):
    ring(c, cx, cy)
    s = 0.027 * IN
    c.saveState(); c.translate(cx * IN, cy * IN); c.rotate(-45)
    p = c.beginPath()                       # a handset: two pads joined by a curved grip
    p.roundRect(-1.0 * s, -0.42 * s, 0.55 * s, 0.84 * s, 0.2 * s); p.roundRect(0.45 * s, -0.42 * s, 0.55 * s, 0.84 * s, 0.2 * s)
    p.moveTo(-0.6 * s, -0.42 * s); p.curveTo(-0.3 * s, -0.95 * s, 0.3 * s, -0.95 * s, 0.6 * s, -0.42 * s)
    p.lineTo(0.6 * s, -0.12 * s); p.curveTo(0.3 * s, -0.55 * s, -0.3 * s, -0.55 * s, -0.6 * s, -0.12 * s); p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


@scaled
def icon_mail(c, cx, cy):
    ring(c, cx, cy)
    w, h = 0.05, 0.034
    c.rect((cx - w / 2) * IN, (cy - h / 2) * IN, w * IN, h * IN, stroke=1, fill=0)
    p = c.beginPath(); p.moveTo((cx - w / 2) * IN, (cy + h / 2) * IN); p.lineTo(cx * IN, (cy - 0.002) * IN); p.lineTo((cx + w / 2) * IN, (cy + h / 2) * IN)
    c.drawPath(p, stroke=1, fill=0)


@scaled
def icon_globe(c, cx, cy):
    ring(c, cx, cy)
    r = 0.024
    c.setLineWidth(0.4)
    c.circle(cx * IN, cy * IN, r * IN, stroke=1, fill=0)
    c.ellipse((cx - r * 0.42) * IN, (cy - r) * IN, (cx + r * 0.42) * IN, (cy + r) * IN, stroke=1, fill=0)
    c.line((cx - r) * IN, cy * IN, (cx + r) * IN, cy * IN)


@scaled
def icon_pin(c, cx, cy):
    ring(c, cx, cy)
    r = 0.017; x0, y0 = cx, cy + 0.006
    p = c.beginPath()
    p.moveTo(x0 * IN, (y0 - 2.2 * r) * IN)
    p.curveTo((x0 - 0.5 * r) * IN, (y0 - 1.3 * r) * IN, (x0 - r) * IN, (y0 - 0.6 * r) * IN, (x0 - r) * IN, y0 * IN)
    p.curveTo((x0 - r) * IN, (y0 + 0.56 * r) * IN, (x0 - 0.56 * r) * IN, (y0 + r) * IN, x0 * IN, (y0 + r) * IN)
    p.curveTo((x0 + 0.56 * r) * IN, (y0 + r) * IN, (x0 + r) * IN, (y0 + 0.56 * r) * IN, (x0 + r) * IN, y0 * IN)
    p.curveTo((x0 + r) * IN, (y0 - 0.6 * r) * IN, (x0 + 0.5 * r) * IN, (y0 - 1.3 * r) * IN, x0 * IN, (y0 - 2.2 * r) * IN)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.circle(x0 * IN, y0 * IN, 0.38 * r * IN, stroke=1, fill=0)


def qr(c, x, y, size, data):
    m = [list(row) for row in segno.make(data, error="m").matrix]
    n = len(m); cell = size / n
    c.setFillColor(K)
    for j, row in enumerate(m):
        for i, v in enumerate(row):
            if v: c.rect((x + i * cell) * IN, (y + size - (j + 1) * cell) * IN, cell * IN * 1.02, cell * IN * 1.02, stroke=0, fill=1)


SLUGS = {"Jayessh Dharamshi": "jayesh"}   # card spelling differs from the mailbox / contact-page address


def slug(name):
    return SLUGS.get(name, name.split()[0].lower())


EMAILS = {"Hardik Shah": "hardik@valueye.in"}     # anyone not on @jivoscs.com


def email(name):
    return EMAILS.get(name, slug(name) + "@" + DOMAIN)


def title_lines(title):
    """"Role - Department" always sits on two lines (role, then department), so every card in the set reads the same"""
    return title.split(" - ", 1)


def wordmark(c, x, top, w):
    """AVITOR + its red/blue bar + SMART HYDRONIC SYSTEM, without the delta mark: top-left at (x, top) inches, width w"""
    _, parts = LOGOS["lockup"]
    parts = [p for p in parts if not p[0].startswith("mark") and p[0] != "registered"]   # no delta mark, no (R) (Dev, 14 Nov)
    xs = [v for _, _, ops in parts for o in ops for v in o[1::2]]
    ys = [v for _, _, ops in parts for o in ops for v in o[2::2]]
    x0, y0 = min(xs), min(ys)
    k = w * IN / (max(xs) - x0)
    for gid, fill, ops in parts:
        p = c.beginPath()
        X = lambda v: x * IN + (v - x0) * k
        Y = lambda v: top * IN - (v - y0) * k
        for o in ops:
            if o[0] == "M": p.moveTo(X(o[1]), Y(o[2]))
            elif o[0] == "L": p.lineTo(X(o[1]), Y(o[2]))
            elif o[0] == "C": p.curveTo(X(o[1]), Y(o[2]), X(o[3]), Y(o[4]), X(o[5]), Y(o[6]))
            else: p.close()
        c.setFillColor(K if fill == "#FFFFFF" else INK["red"] if fill in ("#F71426", "#F1041C") else INK["blue"])
        c.drawPath(p, stroke=0, fill=1, fillMode=0)
    return (max(ys) - y0) * k / IN


SEAL = os.path.join(os.path.dirname(__file__), "..", "..", "materials", "08_brand", "energy_saving", "avitor_energy_saving_seal.png")
SEAL_GAP = 0.12


def seal_box(lw):                          # (x, y-centre, size) of the seal, inches; y from the card bottom
    h = lw * 1.30
    return lx(42 + 232) * PX + SEAL_GAP * S * 1.6, H - MT * PX - lw / 2, h


def energy_seal(c, lw):
    from reportlab.lib.utils import ImageReader
    x, cy, h = seal_box(lw); xd = lx(42 + 232) * PX + SEAL_GAP * S * 0.8
    c.setStrokeColor(K30); c.setLineWidth(0.35); c.line(xd * IN, (cy - lw * 0.55) * IN, xd * IN, (cy + lw * 0.55) * IN)
    c.drawImage(ImageReader(SEAL), x * IN, (cy - h / 2) * IN, h * IN, h * IN, mask="auto")


# ---------------------------------------------------------------- one card
def card(c, ox, oy, person):
    name, title, phone = person
    c.saveState(); c.translate(ox * IN, oy * IN)
    right = rx(689) * PX
    # logo, top-left, where NITCO's sits: wordmark + tagline in black, the red/blue bar in brand colour, no delta mark
    lw = wordmark(c, lx(42) * PX, H - MT * PX, 232 * S * PX)
    energy_seal(c, lw)                     # the Energy Saving seal beside the wordmark (Dev, 14 Nov)
    # name and title, top-right
    text(c, name, right, px(0, 652)[1], S_NAME, "TEXTB", right=True, track=0.005)
    for k, line in enumerate(title_lines(title)):
        text(c, line, right, px(0, 672 + 20 * k)[1], S_TITLE, "TEXT", right=True)            # all type black (Dev, 14 Nov)
    # contact rows, the reference's rhythm: icon ring, then the line
    ix, tx = lx(50) * PX, lx(76) * PX
    rows = [(icon_phone, phone), (icon_mail, email(name)), (icon_globe, f"www.{DOMAIN}")]
    y0, step = Y0, 27.5
    for k, (icon, s) in enumerate(rows):
        yy = y0 + step * k
        icon(c, ix, px(0, yy)[1])
        text(c, s, tx, px(0, yy + 4.3)[1], S_ROW)
    ay = y0 + step * 3
    icon_pin(c, ix, px(0, ay)[1])
    text(c, COMPANY, tx, px(0, ay + 4.3)[1], S_CO, "TEXTM", track=0.02)
    lines = ADDRESS + ["Tel No.: " + " | ".join(n for n in OFFICE if n != phone)]
    for k, line in enumerate(lines):
        text(c, line, tx, px(0, ay + 4.3 + ADDR_STEP * (k + 1))[1], S_ADDR)
    # QR (this person's contact page), bottom-right, in a hairline frame
    qs = 122 * S * PX
    qx, qy = right - qs, px(0, ay + 4.3 + ADDR_STEP * (len(ADDRESS) + 1) + 2)[1]
    c.setStrokeColor(K30); c.setLineWidth(0.35); c.rect(qx * IN, qy * IN, qs * IN, qs * IN, stroke=1, fill=0)
    qr(c, qx + 6 * S * PX, qy + 6 * S * PX, qs - 12 * S * PX, CARD_URL.format(slug=slug(name)))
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
    import pymupdf
    os.makedirs(os.path.join(out, "preview"), exist_ok=True)
    pw, ph = W + 2 * BLEED + 0.5, H + 2 * BLEED + 0.5           # page = card + bleed + room for crop marks
    pdf = os.path.join(out, "avitor_cards_all.pdf")
    c = canvas.Canvas(pdf, pagesize=(pw * IN, ph * IN))
    c.setTitle("AVITOR visiting cards"); c.setAuthor("Jivo Smart Climtech Solutions")
    for person in PEOPLE:
        ox, oy = page(c, person, ph)
    c.save()
    doc = pymupdf.open(pdf)
    clip = pymupdf.Rect(ox * 72, (ph - oy - H) * 72, (ox + W) * 72, (ph - oy) * 72)
    for k, person in enumerate(PEOPLE):
        doc[k].get_pixmap(dpi=600, clip=clip).save(os.path.join(out, "preview", f"{k + 1:02d}_{person[0].lower().replace(' ', '_')}.png"))
    print("->", pdf, doc.page_count, "cards")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "out"))
