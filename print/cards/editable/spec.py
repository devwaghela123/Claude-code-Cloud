"""Export the card layout from card.py as a spec for the editable PowerPoint (build_pptx.js):
positions of every text line (inches from the card's top-left), plus the logo, icons and QR as high-res PNGs
clipped from the print PDF (so they match it exactly).  python editable/spec.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import card as C  # noqa: E402
import pymupdf  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402

PX, H, W = C.PX, C.H, C.W
pdf = os.path.join(os.path.dirname(HERE), "out", "avitor_cards_all.pdf")
ph = H + 2 * C.BLEED + 0.5
ox = oy = 0.25 + C.BLEED
assets = os.path.join(HERE, "assets"); os.makedirs(assets, exist_ok=True)
doc = pymupdf.open(pdf)
page = doc[0]


def top(y_card):                       # card y (inches, from bottom) -> inches from the card's top
    return H - y_card


def clip(name, x0, t0, x1, t1, dpi=1200, pg=None):
    r = pymupdf.Rect((ox + x0) * 72, (ph - oy - H + t0) * 72, (ox + x1) * 72, (ph - oy - H + t1) * 72)
    (pg or page).get_pixmap(dpi=dpi, clip=r).save(os.path.join(assets, name))
    return {"file": name, "x": x0, "y": t0, "w": x1 - x0, "h": t1 - t0}


dummy = canvas.Canvas(os.devnull)
lw, lx, ltop = 232 * C.S * PX, C.lx(42) * PX, C.MT * PX
lh = C.wordmark(dummy, 0, 0, lw)
right, tx, ix = C.rx(689) * PX, C.lx(76) * PX, C.lx(50) * PX
y0, step = C.Y0, 27.5
ay = y0 + step * 3
qs = 122 * C.S * PX
qbot = top(C.px(0, ay + 4.3 + C.ADDR_STEP * (len(C.ADDRESS) + 1) + 2)[1])
icons = []
for k, nm in enumerate(["phone", "mail", "globe", "pin"]):
    cy = top(C.px(0, y0 + step * k)[1]); r = C.R * C.S + 0.01
    icons.append(clip(f"icon_{nm}.png", ix - r, cy - r, ix + r, cy + r))
qbox = {"x": right - qs - 0.004, "y": qbot - qs - 0.004, "w": qs + 0.008, "h": qs + 0.008}
qrs = [clip(f"qr_{C.slug(n)}.png", qbox["x"], qbox["y"], qbox["x"] + qbox["w"], qbox["y"] + qbox["h"], pg=doc[k])["file"]
       for k, (n, _, _) in enumerate(C.PEOPLE)]
spec = {
    "card": {"w": W, "h": H},
    "logo": clip("logo.png", lx - 0.005, ltop - lh * 0.16, C.seal_box(lh)[0] + C.seal_box(lh)[2] + 0.005, ltop + lh * 1.16),   # wordmark + seal
    "qr": qbox,                                  # every person has their own QR (their contact page): qr_<slug>.png
    "icons": icons,
    "type": {"name": C.S_NAME, "title": C.S_TITLE, "row": C.S_ROW, "company": C.S_CO, "addr": C.S_ADDR},
    "base": {                                    # text baselines, inches from the card top
        "name": top(C.px(0, 652)[1]), "title": top(C.px(0, 672)[1]), "titleStep": 20 * C.S * PX,
        "rows": [top(C.px(0, y0 + step * k + 4.3)[1]) for k in range(3)],
        "company": top(C.px(0, ay + 4.3)[1]), "addrStep": C.ADDR_STEP * C.S * PX,
    },
    "x": {"right": right, "text": tx},
    "company": C.COMPANY, "address": C.ADDRESS, "office": C.OFFICE,
    "people": [{"name": n, "title": C.title_lines(t), "phone": p, "email": C.email(n), "web": f"www.{C.DOMAIN}",
                "qr": q, "url": C.CARD_URL.format(slug=C.slug(n))} for (n, t, p), q in zip(C.PEOPLE, qrs)],
}
json.dump(spec, open(os.path.join(HERE, "spec.json"), "w"), indent=1)
print("spec + assets ->", HERE, len(spec["people"]), "people")
