"""Three ways to show the same line on the same frame, for Dev to choose the information system (fonts + layout).
python type_options.py <after_living.png> <fonts_dir> <out.jpg>"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, FD, OUT = sys.argv[1:4]
W, H = 1280, 720
F = lambda path, s: ImageFont.truetype(path, s)
CLASH, GEN, GENR = f"{FD}/ClashGrotesk-Medium.otf", f"{FD}/GeneralSans-Semibold.otf", f"{FD}/GeneralSans-Regular.otf"
INTER = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
INTERB = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def project(p):                        # the living-room camera of concepts.f_living (level, 24 mm, shift_y 0.14)
    c = np.array((2.75, 0.75, 1.25)); t = np.array((-1.4, 4.6, 1.45)); f = np.array([t[0] - c[0], t[1] - c[1], 0.0])
    f /= np.linalg.norm(f); r = np.array([f[1], -f[0], 0.0]); d = np.array(p) - c; z = d @ f
    fp = 24 / 36 * W
    return W / 2 + fp * (d @ r) / z, H / 2 - fp * d[2] / z + 0.14 * W


def shade(im, top=0.55, a=150):
    sh = Image.new("L", (1, H)); sh.putdata([int(a * max(0, (y - H * top) / (H * (1 - top))) ** 1.6) for y in range(H)])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.putalpha(sh.resize((W, H))); return Image.alpha_composite(im, lay)


def soft(im, lay):
    g = lay.filter(ImageFilter.GaussianBlur(6)); a = g.getchannel("A").point(lambda v: v * 0.4)
    s_ = Image.new("RGBA", im.size, (0, 0, 0, 0)); s_.putalpha(a); return Image.alpha_composite(Image.alpha_composite(im, s_), lay)


base = Image.open(SRC).convert("RGBA").resize((W, H))
# A: lower third, no box (Clash Grotesk + General Sans) — the 4b default
a = shade(base); L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
d.text((64, H - 140), "PICTURE IT AT HOME", font=F(GEN, 17), fill=(255, 255, 255, 215)); d.line([(64, H - 110), (120, H - 110)], fill=(255, 255, 255, 200), width=2)
d.text((64, H - 98), "A living room with warm floors.", font=F(CLASH, 40), fill=(255, 255, 255, 250))
A = soft(a, L)
# B: one centred statement, Apple-like (Inter Display), nothing else
b = shade(base, 0.6, 120); L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); f = F(INTERB, 46)
t = "A living room with warm floors."; w = d.textlength(t, font=f); d.text(((W - w) / 2, H - 120), t, font=f, fill=(255, 255, 255, 250))
B = soft(b, L)
# C: facts pinned to the real objects (dot + thin leader + label), tracked to the camera, plus a small line
c = base.copy(); L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
for (p, label, sub, col) in (((-1.4, 3.6, 3.12), "Cool air", "down to 16 °C", (124, 196, 255)),
                             ((-1.2, 3.4, 0.46), "Warm floor", "up to 30 °C", (255, 150, 90))):
    x, y = project(p); x2, y2 = x + 70, y - 60 if p[2] < 1 else y + 70
    d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(*col, 255)); d.ellipse([x - 12, y - 12, x + 12, y + 12], outline=(*col, 160), width=2)
    d.line([(x, y), (x2, y2), (x2 + 26, y2)], fill=(255, 255, 255, 220), width=2)
    d.text((x2 + 34, y2 - 22), label, font=F(GEN, 24), fill=(255, 255, 255, 250)); d.text((x2 + 34, y2 + 6), sub, font=F(GENR, 19), fill=(255, 255, 255, 220))
C = soft(c, L)
board = Image.new("RGB", (W * 3 + 48, H + 64), (12, 12, 14)); dd = ImageDraw.Draw(board); fl = F(GEN, 26)
for i, (im, lab) in enumerate(((A, "A · Lower third, no box — Clash Grotesk + General Sans"), (B, "B · One centred line — Inter Display"),
                               (C, "C · Facts pinned to real objects — General Sans"))):
    board.paste(im.convert("RGB"), (i * (W + 24), 64)); dd.text((i * (W + 24) + 8, 16), lab, font=fl, fill=(255, 255, 255))
board.save(OUT, quality=88); print("type options ->", OUT)
