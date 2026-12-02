"""AVITOR for Spas: the cut. Every shot is new for this film (film/hotel/spa/film_spa.py, rendered on Modal); cut block by
block on Lily's lines (render/hotel_v3/vo_spa); titles without boxes, panels for the conversions (from
docs/reference/AVITOR_TECH_SPEC_3-12TR.md only), the temperatures, up to 40%, the safe-mode alert and the seven sizes;
music in three parts, a quiet ambience bed under every room.

  python3 film/hotel/spa/cut_spa.py --batch spa_f1[,spa_f1b] --out <mp4> [--res 1920 --fps 60] [--check]
  test cut (720p30):  --batch spa_t30 --res 1280 --fps 30 --from 7 --to 9   (blocks 7..9, 0-based: S08 to S10)
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
VO = os.path.join(REPO, "render", "hotel_v3", "vo_spa")
EX = os.path.join(REPO, "render", "hotel_v3", "extras_spa")
FONT = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
FONT_B = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"


def arg(k, d=None):
    a = sys.argv[1:]
    return a[a.index(k) + 1] if k in a else d


W_ = int(arg("--res", 1920))
H_ = W_ * 9 // 16
FPS = int(arg("--fps", 60))
S = W_ / 1920.0                                     # graphics are laid out at 1080p and scaled
BATCH = [os.path.join(REPO, "render", "hotel_film", b) for b in arg("--batch", "spa_f1").split(",")]
OUT = arg("--out")
TMP = arg("--tmp", "/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/cut_spa")
os.makedirs(TMP, exist_ok=True)
D = json.load(open(os.path.join(VO, "vo.json")))["durations"]

# ---------------------------------------------------------------- the timeline: blocks of (length, [(voice, at)], segments, titles, panel, ambience)
# segment: ("K01", in, dur) from a shot, or ("CARD:<name>", 0, dur) for a full-frame card. Title styles: low, mid, foot.
B = [
    # 0 the hook: four temperatures
    dict(L=10.2, vo=[("S01", 0.6)], seg=[("K01", 0.2, 2.9), ("K02", 0.2, 2.0), ("K03", 0.4, 2.05), ("K04", 0.0, 3.25)],
         amb=["SA_lounge", "SA_drip", "SA_pool", "SA_room"], panel="hook"),
    # 1 hot and cold, side by side
    dict(L=7.2, vo=[("S02", 0.4)], seg=[("K05", 0.0, 7.2)], amb="SA_pool",
         t=[(2.9, 3.9, ["Hot and cold, side by side, all day"], "low")]),
    # 2 today: the standard HVAC system throws the room heat outside
    dict(L=9.4, vo=[("S03", 0.3)], seg=[("K18", 0.0, 2.6), ("K06", 0.0, 6.8)], amb=["SA_room", "SA_terrace"],
         t=[(2.7, 3.2, ["Standard HVAC system: heat pulled out of every room"], "low"), (6.1, 3.0, ["...and thrown into the air outside"], "low")]),
    # 3 a boiler burns gas; the plunge needs its own chiller
    dict(L=8.2, vo=[("S04", 0.2)], seg=[("K07", 0.0, 4.3), ("K06b", 0.0, 3.9)], amb=[None, "SA_terrace"],
         t=[(0.7, 3.3, ["A boiler burns gas, just to heat water"], "low"), (4.8, 3.2, ["+ a separate chiller for the plunge pool"], "low")]),
    # 4 three machines
    dict(L=7.0, vo=[("S05", 0.4)], seg=[("CARD:three", 0, 7.0)], panel="three"),
    # 5 one machine: the reveal, the logo
    dict(L=9.0, vo=[("S06", 2.4)], seg=[("K09", 0.0, 6.2), ("CARD:logo", 0, 2.8)]),
    # 6 the idea
    dict(L=8.3, vo=[("S07", 0.3)], seg=[("K09b", 0.0, 8.3)],
         t=[(0.6, 3.6, ["Heat out of your rooms", "and your plunge pool"], "low"), (4.6, 3.6, ["...into your hot water"], "low")]),
    # 7 this spa: two 12 TR on the terrace
    dict(L=10.9, vo=[("S08", 0.3)], seg=[("K11", 0.0, 10.9)], amb="SA_terrace",
         t=[(1.7, 3.5, ["Two AVITOR 12 TR, on the terrace"], "low"),
            (5.4, 5.2, ["Only water comes down into the spa", "The gas stays sealed in the machines"], "low")]),
    # 8 the welcome
    dict(L=6.4, vo=[("S09", 0.3)], seg=[("K12b", 0.0, 3.4), ("K12", 0.2, 3.0)], amb="SA_lounge",
         t=[(1.1, 2.2, ["Foot ritual: warm water"], "low"), (3.6, 2.6, ["Lounge: cool, calm air"], "low")]),
    # 9 the showers: conversion 1
    dict(L=13.2, vo=[("S10", 0.3)], seg=[("K13a", 0.0, 7.2), ("K13b", 0.0, 6.0)], amb="SA_shower", panel="conv1"),
    # 10 the thermal suite: 12 and 35
    dict(L=8.9, vo=[("S11", 0.3)], seg=[("K14", 0.0, 8.9)], amb="SA_pool", panel="pools"),
    # 11 the plunge's heat -> hot water: conversion 2 (x-ray)
    dict(L=14.4, vo=[("S12", 0.3)], seg=[("K15", 0.0, 14.4)], amb="SA_pool", panel="conv2",
         t=[(0.6, 4.6, ["Plunge pool heat -> hot water, the pool, the floors"], "low")]),
    # 12 loungers and floors
    dict(L=6.2, vo=[("S13", 0.3)], seg=[("K16", 0.0, 6.2)], amb="SA_pool",
         t=[(0.6, 5.2, ["Heated stone loungers · warm floors"], "low")]),
    # 13 the Ayurveda room
    dict(L=7.2, vo=[("S14", 0.3)], seg=[("K17a", 0.0, 2.0), ("K17b", 0.0, 2.4), ("K02", 3.0, 2.8)], amb="SA_drip",
         t=[(2.3, 4.5, ["Oil kept warm in a hot-water bath"], "low")]),
    # 14 every treatment room
    dict(L=4.3, vo=[("S15", 0.3)], seg=[("K18", 2.8, 4.3)], amb="SA_room",
         t=[(0.5, 3.6, ["Every room, its own temperature"], "low")]),
    # 15 towels
    dict(L=6.3, vo=[("S16", 0.3)], seg=[("K19", 0.0, 6.3)], amb="SA_linen",
         t=[(0.6, 5.2, ["About 6 towels a guest, every one washed warm"], "low")]),
    # 16 the pair: conversion 3
    dict(L=12.6, vo=[("S17", 0.3)], seg=[("K20", 0.0, 12.6)], amb="SA_terrace", panel="conv3"),
    # 17 winter
    dict(L=8.8, vo=[("S18", 0.3)], seg=[("K21", 0.0, 8.8)], amb="SA_room",
         t=[(4.0, 2.7, ["Winter: rooms up to 30 °C"], "low"), (7.0, 1.8, ["Warm floors too"], "low")]),
    # 18 up to 40% less power
    dict(L=6.6, vo=[("S19", 0.4)], seg=[("K22", 0.0, 6.6)], amb="SA_terrace", panel="forty"),
    # 19 why two: safe mode
    dict(L=14.8, vo=[("S20", 0.3)], seg=[("K23", 0.0, 14.8)], amb="SA_terrace", panel="phone",
         t=[(0.6, 3.3, ["Why two? Every booking matters"], "low"), (6.2, 3.8, ["Safe mode · the other keeps the spa running"], "top")]),   # top: the low line covered the logo
    # 20 seven models
    dict(L=6.6, vo=[("S21", 0.4)], seg=[("K24", 0.0, 6.6)], panel="sizes",
         t=[(3.6, 2.9, ["Sized for your spa by our engineers"], "low")]),
    # 21 the recap
    dict(L=7.2, vo=[("S22", 0.3)], seg=[("K01", 1.0, 1.1), ("K13b", 2.0, 0.9), ("K03", 0.5, 0.8), ("K05", 3.0, 0.8), ("K02", 1.0, 0.9),
                                         ("K04", 0.5, 1.0), ("K11", 8.0, 1.7)],
         amb=["SA_lounge", "SA_shower", "SA_pool", "SA_pool", "SA_drip", "SA_room", "SA_terrace"]),
    # 22 one more thing: the warranty
    dict(L=7.0, vo=[("S23", 0.5), ("S24", 2.4)], seg=[("K26", 0.0, 7.0)], amb="SA_lounge",
         t=[(3.0, 3.9, ["3-year warranty on the outdoor unit*"], "mid"), (3.0, 3.9, ["*Terms and conditions apply."], "foot")]),
    # 23 the end line
    dict(L=7.0, vo=[("S25", 0.6)], seg=[("CARD:end", 0, 7.0)]),
]
B_FROM, B_TO = int(arg("--from", 0)), int(arg("--to", len(B) - 1))
T0 = []
t = 0.0
for b in B:
    T0.append(t)
    t += b["L"]
for b in B:                                                     # sanity: segments fill the block exactly, voice fits
    s = sum(x[2] for x in b["seg"])
    assert abs(s - b["L"]) < 0.02, (b, s)
    for k, at in b["vo"]:
        assert at + D[k] <= b["L"] + 0.05, (k, at, D[k], b["L"])
OFF = T0[B_FROM]                                                # a part cut (the 30 s test) starts at its first block
TOTAL = T0[B_TO] + B[B_TO]["L"] - OFF


def sel():
    return [(bi, b) for bi, b in enumerate(B) if B_FROM <= bi <= B_TO]


def sh(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(a)[:400], r.stderr[-1500:])
        raise SystemExit(1)


# ---------------------------------------------------------------- graphics (PIL), laid out at 1920x1080, scaled by S
from PIL import Image, ImageDraw, ImageFilter, ImageFont   # noqa: E402


def F(sz, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, max(12, int(round(sz * S))))


def z(v):
    return int(round(v * S))


def blank():
    return Image.new("RGBA", (W_, H_), (0, 0, 0, 0))


def shadowed(im, draw_fn):
    sh_ = blank()
    draw_fn(ImageDraw.Draw(sh_), (0, 0, 0, 220))
    sh_ = sh_.filter(ImageFilter.GaussianBlur(z(7)))
    im.alpha_composite(sh_)
    draw_fn(ImageDraw.Draw(im), None)
    return im


def save(im, name):
    p = os.path.join(TMP, name + ".png")
    im.save(p)
    return p


def soft_dark(im, box):
    sh_ = blank()
    ImageDraw.Draw(sh_).ellipse(box, fill=(0, 0, 0, 120))
    im.alpha_composite(sh_.filter(ImageFilter.GaussianBlur(z(60))))


def text_block(im, items):
    """items: (x, y, text, font, colour) at 1080p coordinates; drawn with a soft shadow."""
    def dr(dd, col):
        for x, y, txt, f, c in items:
            dd.text((z(x), z(y)), txt, font=f, fill=col or c)
    shadowed(im, dr)


def title_png(name, lines, style):
    im = blank()
    f = F(64, True) if style == "mid" else (F(24) if style == "foot" else F(50))
    d = ImageDraw.Draw(im)
    lh = int(f.size * 1.3)
    if style == "mid":
        y = (H_ - lh * len(lines)) // 2
    elif style == "foot":
        y = H_ - z(50)
    elif style == "top":                       # same caption, top-left, where a machine fills the bottom of the frame
        y = z(110)
    else:
        y = H_ - z(120) - lh * (len(lines) - 1)
    pos = []
    for k, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        x = (W_ - w) / 2 if style in ("mid", "foot") else z(96)
        pos.append((x, y + k * lh, ln))
    if style in ("low", "top"):
        x1 = max(d.textlength(ln, font=f) for ln in lines) + z(96)
        soft_dark(im, [-z(240), pos[0][1] - z(100), x1 + z(160), pos[-1][1] + lh + z(90)])

    def dr(dd, col):
        for x, yy, ln in pos:
            dd.text((x, yy), ln, font=f, fill=col or (246, 245, 242, 255))
    shadowed(im, dr)
    if style in ("low", "top"):
        d = ImageDraw.Draw(im)
        d.rectangle([z(96), pos[0][1] - z(16), z(124), pos[0][1] - z(12)], fill=(230, 40, 50, 255))
        d.rectangle([z(124), pos[0][1] - z(16), z(152), pos[0][1] - z(12)], fill=(30, 110, 240, 255))
    return save(im, name)


def glass_panel(im, box, r=28, alpha=150):
    bx = [z(v) for v in box]
    sh_ = blank()
    ImageDraw.Draw(sh_).rounded_rectangle(bx, z(r), fill=(8, 10, 14, alpha))
    im.alpha_composite(sh_)
    ImageDraw.Draw(im).rounded_rectangle(bx, z(r), outline=(255, 255, 255, 60), width=max(1, z(2)))


def wordmark(width, white=True):
    wm = Image.open(os.path.join(REPO, "print", "stickers_v3", "art", "wordmark_4x10.png")).convert("RGBA")
    wm = wm.crop(wm.getbbox())
    if white:
        px = wm.load()
        for yy in range(wm.height):
            for xx in range(wm.width):
                r, g, b, a = px[xx, yy]
                if a and r < 90 and g < 90 and b < 90:
                    px[xx, yy] = (245, 245, 245, a)
    w = z(width)
    return wm.resize((w, int(wm.height * w / wm.width)), Image.LANCZOS)


def card_bg():
    im = Image.new("RGBA", (W_, H_), (12, 14, 18, 255))
    g = blank()
    ImageDraw.Draw(g).ellipse([W_ * 0.2, H_ * 0.05, W_ * 0.8, H_ * 0.95], fill=(40, 46, 58, 255))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(z(220))))
    return im


def make_cards():
    out = {"three": save(card_bg(), "card_three")}
    lg = card_bg()
    wm = wordmark(760)
    lg.alpha_composite(wm, ((W_ - wm.width) // 2, (H_ - wm.height) // 2))
    out["logo"] = save(lg, "card_logo")
    ec = card_bg()
    d = ImageDraw.Draw(ec)

    def ct(txt, y, f, col=(235, 235, 232, 255)):
        w = d.textlength(txt, font=f)
        d.text(((W_ - w) / 2, z(y)), txt, font=f, fill=col)
    ct("Weather changes. AVITOR doesn't.", 270, F(44, True))
    wm2 = wordmark(620)
    ec.alpha_composite(wm2, ((W_ - wm2.width) // 2, z(380)))
    y2 = 380 + wm2.height / S + 60
    ct("PATENT APPLIED", y2, F(24), (200, 200, 196, 255))
    ct("3-year warranty on the outdoor unit*", y2 + 56, F(28))
    ct("+91 98201 12340   |   +91 91526 13999", y2 + 116, F(26))
    ct("A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077", y2 + 162, F(24), (180, 180, 176, 255))
    ct("*Terms and conditions apply.", 1080 - 64, F(24), (160, 160, 156, 255))
    out["end"] = save(ec, "card_end")
    return out


def tiles(ov, t0, L, tl, ats, y0=330, name="tiles"):
    """Temperature tiles: [(big, small, colour)] appearing at ats (block-relative)."""
    n = len(tl)
    wt, gap = 345, 30
    x0 = (1920 - (n * wt + (n - 1) * gap)) / 2
    bg = blank()
    glass_panel(bg, (x0 - 40, y0, x0 + n * wt + (n - 1) * gap + 40, y0 + 430))
    ov.append((t0 + ats[0] - 0.2, L - ats[0] + 0.2, save(bg, f"{name}_bg")))
    for k, ((big, small, col), at) in enumerate(zip(tl, ats)):
        im = blank()
        d = ImageDraw.Draw(im)
        x = x0 + k * (wt + gap)
        d.rounded_rectangle((z(x), z(y0 + 40), z(x + wt), z(y0 + 390)), z(22), fill=(255, 255, 255, 18), outline=(*col, 200), width=max(1, z(3)))
        f = F(96, True)
        w = d.textlength(big, font=f)
        d.text((z(x) + (z(wt) - w) / 2, z(y0 + 110)), big, font=f, fill=(*col, 255))
        f2 = F(34)
        w2 = d.textlength(small, font=f2)
        d.text((z(x) + (z(wt) - w2) / 2, z(y0 + 260)), small, font=f2, fill=(235, 235, 232, 255))
        ov.append((t0 + at, L - at, save(im, f"{name}_{k}")))


def overlays():
    """(abs start, dur, png) overlays: titles + panels."""
    ov = []
    n = 0
    for bi, b in sel():
        t0 = T0[bi] - OFF
        L = b["L"]
        for (ts, du, lines, st) in b.get("t", []):
            ov.append((t0 + ts, du, title_png(f"t{n:03d}", lines, st)))
            n += 1
        p = b.get("panel")
        if p == "hook":                                 # one big temperature per close-up, on the word
            hook = [("40 °C", "the welcome", (255, 170, 90), 0.6, 2.1), ("38 °C", "the oil", (255, 150, 70), 3.15, 1.75),
                    ("12 °C", "the plunge", (120, 200, 255), 5.1, 1.85), ("24 °C", "the room", (200, 230, 255), 7.1, 2.6)]
            for k, (big, small, col, at, du) in enumerate(hook):
                im = blank()
                soft_dark(im, [z(-200), z(700), z(900), z(1200)])
                text_block(im, [(96, 790, big, F(120, True), (*col, 255)), (100, 945, small, F(40), (240, 240, 238, 255))])
                ov.append((t0 + at, du, save(im, f"hook_{k}")))
        if p == "three":                                # three machines, three bills, then the heat thrown away
            words = [("Air conditioning", (30, 140, 255)), ("Boiler", (235, 70, 60)), ("Plunge chiller", (120, 200, 255))]
            for k, ((wd, col), at) in enumerate(zip(words, [0.5, 0.95, 1.4])):
                im = blank()
                d = ImageDraw.Draw(im)
                f = F(70, True)
                w = d.textlength(wd, font=f)
                yy = z(300 + k * 150)
                d.text(((W_ - w) / 2, yy), wd, font=f, fill=(245, 245, 242, 255))
                d.rectangle([(W_ - w) / 2, yy + z(92), (W_ - w) / 2 + z(80), yy + z(98)], fill=(*col, 255))
                ov.append((t0 + at, L - at, save(im, f"three_{k}")))
            for k, (wd, at, y) in enumerate((("3 machines · 3 bills", 1.9, 790), ("...and all that heat, thrown away", 4.0, 860))):
                im = blank()
                d = ImageDraw.Draw(im)
                f = F(44 if k else 40, k == 0)
                w = d.textlength(wd, font=f)
                d.text(((W_ - w) / 2, z(y)), wd, font=f, fill=(200, 205, 215, 255) if k else (250, 250, 248, 255))
                ov.append((t0 + at, L - at, save(im, f"three_t{k}")))
        if p == "conv1":                                # one 12 TR: litres -> showers
            im = blank()
            glass_panel(im, (1060, 230, 1830, 850))
            text_block(im, [(1110, 270, "ONE AVITOR 12 TR", F(26), (170, 180, 195, 255)),
                            (1110, 318, "≈ 1,800 litres", F(84, True), (250, 250, 248, 255)),
                            (1110, 425, "of hot water at 50 °C, every hour", F(32), (230, 230, 228, 255))])
            ov.append((t0 + 3.9, L - 3.9, save(im, "conv1_a")))
            im2 = blank()
            d = ImageDraw.Draw(im2)
            text_block(im2, [(1110, 515, "≈ 30 hot showers", F(56, True), (255, 140, 110, 255)),
                             (1110, 590, "every single hour", F(32), (230, 230, 228, 255))])
            for k in range(30):
                cx, cy = 1115 + (k % 15) * 44, 660 + (k // 15) * 52
                d.ellipse([z(cx), z(cy), z(cx + 18), z(cy + 26)], fill=(255, 140, 110, 230))
            text_block(im2, [(1110, 772, "10-min shower at 40 °C ≈ 60 L of 50 °C water,", F(24), (180, 180, 180, 255)),
                             (1110, 804, "from 25 °C mains. Estimate.", F(24), (180, 180, 180, 255))])
            ov.append((t0 + 9.2, L - 9.2, save(im2, "conv1_b")))
        if p == "pools":                                # the two pools, on the words
            tiles(ov, t0, L, [("12 °C", "cold plunge", (120, 200, 255)), ("35 °C", "vitality pool", (255, 170, 90))], [1.9, 4.4], y0=300, name="pools")
        if p == "conv2":                                # the plunge's heat -> litres of hot water
            im = blank()
            glass_panel(im, (1060, 200, 1830, 860))
            text_block(im, [(1110, 240, "COLD PLUNGE · 2,000 LITRES", F(26), (170, 180, 195, 255)),
                            (1110, 290, "25 °C → 12 °C", F(72, True), (140, 205, 255, 255))])
            ov.append((t0 + 5.8, L - 5.8, save(im, "conv2_a")))
            im2 = blank()
            text_block(im2, [(1110, 400, "≈ 30 kWh of heat", F(56, True), (250, 250, 248, 255)),
                             (1110, 470, "pulled out of the water", F(30), (230, 230, 228, 255))])
            ov.append((t0 + 8.3, L - 8.3, save(im2, "conv2_b")))
            im3 = blank()
            text_block(im3, [(1110, 560, "≈ 1,000 litres", F(72, True), (255, 140, 110, 255)),
                             (1110, 655, "of hot water at 50 °C, from that heat*", F(30), (230, 230, 228, 255)),
                             (1110, 772, "*From 25 °C; the compressor's own work", F(24), (180, 180, 180, 255)),
                             (1110, 804, "adds more. Estimate.", F(24), (180, 180, 180, 255))])
            ov.append((t0 + 10.9, L - 10.9, save(im3, "conv2_c")))
        if p == "conv3":                                # the pair: litres -> the gas it saves
            im = blank()
            glass_panel(im, (1060, 200, 1830, 860))
            text_block(im, [(1110, 240, "TWO AVITOR 12 TR", F(26), (170, 180, 195, 255)),
                            (1110, 288, "≈ 3,600 litres", F(84, True), (250, 250, 248, 255)),
                            (1110, 395, "of hot water at 50 °C, every hour", F(32), (230, 230, 228, 255))])
            ov.append((t0 + 1.3, L - 1.3, save(im, "conv3_a")))
            im2 = blank()
            text_block(im2, [(1110, 500, "= the heat of ≈ 9 kg of LPG", F(52, True), (255, 190, 90, 255)),
                             (1110, 570, "about half a 19 kg commercial cylinder,", F(30), (230, 230, 228, 255)),
                             (1110, 612, "every hour, with nothing burned", F(30), (230, 230, 228, 255)),
                             (1110, 772, "LPG 12.8 kWh/kg in a 90% burner;", F(24), (180, 180, 180, 255)),
                             (1110, 804, "from 25 °C mains. Estimate.", F(24), (180, 180, 180, 255))])
            ov.append((t0 + 6.4, L - 6.4, save(im2, "conv3_b")))
        if p == "forty":                                # up to 40% less power: two bars
            bg = blank()
            glass_panel(bg, (300, 300, 1620, 800))
            text_block(bg, [(360, 340, "POWER FOR THE SAME WORK: COOLING + HOT WATER", F(26), (170, 180, 195, 255))])
            ov.append((t0 + 0.3, L - 0.3, save(bg, "forty_bg")))
            steps = 10
            for k in range(steps + 1):
                im = blank()
                d = ImageDraw.Draw(im)
                fr = k / steps
                d.text((z(360), z(410)), "Separate AC + water heater", font=F(32), fill=(235, 235, 232, 255))
                d.rounded_rectangle((z(360), z(460), z(360 + 1180 * min(1, fr * 1.6)), z(530)), z(12), fill=(150, 155, 165, 255))
                d.text((z(360), z(580)), "AVITOR", font=F(32, True), fill=(255, 255, 255, 255))
                d.rounded_rectangle((z(360), z(630), z(360 + 708 * max(0.001, min(1, fr * 1.6 - 0.6))), z(700)), z(12), fill=(40, 200, 140, 255))
                ov.append((t0 + 0.5 + k * 0.1, 0.1 if k < steps else L - 0.5 - k * 0.1, save(im, f"forty_{k:02d}")))
            im = blank()
            d = ImageDraw.Draw(im)
            d.text((z(1100), z(610)), "Up to 40% less power*", font=F(46, True), fill=(40, 220, 150, 255))
            d.text((z(360), z(740)), "*Compared with a separate AC and water heater doing the same work. Savings depend on use.", font=F(24), fill=(180, 180, 180, 255))
            ov.append((t0 + 2.0, L - 2.0, save(im, "forty_txt")))
        if p == "phone":                                # the alert on the spa manager's phone
            im = blank()
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((z(1390), z(210), z(1800), z(1010)), z(48), fill=(14, 16, 20, 245), outline=(80, 84, 90, 255), width=max(1, z(6)))
            d.rounded_rectangle((z(1420), z(300), z(1770), z(470)), z(22), fill=(40, 44, 52, 255))
            d.text((z(1445), z(318)), "AVITOR · now", font=F(24), fill=(170, 175, 185, 255))
            d.text((z(1445), z(352)), "Unit A in safe mode", font=F(28, True), fill=(255, 190, 90, 255))
            d.text((z(1445), z(398)), "Unit B running.", font=F(24), fill=(230, 230, 230, 255))
            d.text((z(1445), z(430)), "Our team is on it.", font=F(24), fill=(230, 230, 230, 255))
            ov.append((t0 + 10.4, L - 10.4, save(im, "phone")))
        if p == "sizes":                                # all seven models
            im = blank()
            d = ImageDraw.Draw(im)
            f = F(40, True)
            labels = ["3", "5", "8", "10", "12", "16", "20"]
            total = sum(d.textlength(l_, font=f) for l_ in labels) + 6 * z(120)
            x = (W_ - total) / 2
            for l_ in labels:
                d.text((x, z(870)), l_, font=f, fill=(245, 245, 242, 255))
                x += d.textlength(l_, font=f) + z(120)
            wd = "Seven models · tons of refrigeration (TR)"
            w = d.textlength(wd, font=F(28))
            d.text(((W_ - w) / 2, z(935)), wd, font=F(28), fill=(190, 195, 205, 255))
            ov.append((t0 + 0.6, L - 0.6, save(im, "sizes")))
    return ov


# ---------------------------------------------------------------- picture
def shot(k):
    p = os.path.join(TMP, f"shot_{k}.mp4")
    if os.path.exists(p):
        return p
    for b in BATCH[::-1]:                              # later batches replace earlier versions of a shot
        d = os.path.join(b, k)
        if os.path.isdir(d):
            parts = sorted((f for f in os.listdir(d) if re.match(rf"{k}_\d{{4}}\.mp4$", f)), key=lambda f: int(f.split("_")[-1][:4]))
            lst = os.path.join(TMP, f"l_{k}.txt")
            open(lst, "w").write("".join(f"file '{os.path.join(d, x)}'\n" for x in parts))
            sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", p)
            return p
    raise SystemExit(f"missing shot {k}")


def picture(cards):
    segs = []
    i = 0
    for bi, b in sel():
        for (k, tin, du) in b["seg"]:
            out = os.path.join(TMP, f"seg_{i:03d}.mp4")
            n = int(round(du * FPS))
            if k.startswith("CARD:"):
                sh("ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", cards[k[5:]], "-frames:v", str(n), "-r", str(FPS), "-vf",
                   "fade=t=in:st=0:d=0.5,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "16", out)
            else:
                sh("ffmpeg", "-v", "error", "-y", "-ss", f"{tin:.3f}", "-i", shot(k), "-frames:v", str(n), "-vf",
                   f"fps={FPS},scale={W_}:{H_},tpad=stop_mode=clone:stop_duration=3,format=yuv420p", "-an",
                   "-c:v", "libx264", "-preset", "fast", "-crf", "16", out)
            segs.append(out)
            i += 1
    lst = os.path.join(TMP, "segs.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    base = os.path.join(TMP, "base.mp4")
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base)
    return base


def with_overlays(base, ov):
    ins, fc, last = ["-i", base], [], "[0:v]"
    k = 1
    for (t0, du, p) in ov:
        fade = 0.35 if du > 0.6 else 0.0
        ins += ["-loop", "1", "-t", f"{du:.3f}", "-i", p]
        f_ = f"fade=t=in:st=0:d={fade}:alpha=1,fade=t=out:st={max(0.0, du - fade):.3f}:d={fade}:alpha=1," if fade else ""
        fc.append(f"[{k}:v]format=rgba,{f_}setpts=PTS+{t0:.3f}/TB[o{k}]")
        fc.append(f"{last}[o{k}]overlay=eof_action=pass:enable='between(t,{t0:.3f},{t0 + du:.3f})'[v{k}]")
        last = f"[v{k}]"
        k += 1
    fc.append(f"{last}fade=t=in:st=0:d=1.0,fade=t=out:st={TOTAL - 1.2:.3f}:d=1.2,format=yuv420p[vout]")
    out = os.path.join(TMP, "titled.mp4")
    script = os.path.join(TMP, "fc.txt")
    open(script, "w").write(";".join(fc))
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", script, "-map", "[vout]", "-t", f"{TOTAL:.3f}",
       "-c:v", "libx264", "-crf", "17", "-preset", "faster", "-r", str(FPS), out)
    return out


# ---------------------------------------------------------------- sound
def soundtrack():
    ins, fc, labs = [], [], []
    k = 0
    for bi, b in sel():                                    # voice
        for key, at in b["vo"]:
            ms = int((T0[bi] - OFF + at) * 1000)
            ins += ["-i", os.path.join(VO, f"{key}.wav")]
            fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad[v{k}]")
            labs.append(f"[v{k}]")
            k += 1
    fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{TOTAL:.3f}[vo]")
    gains = {}                                            # level-match the ambience files (mean -> -24 dB) before the bed gain
    for f in os.listdir(EX):
        if f.startswith("SA_") and f.endswith(".wav"):
            r = subprocess.run(["ffmpeg", "-v", "info", "-i", os.path.join(EX, f), "-af", "volumedetect", "-f", "null", "-"],
                               capture_output=True, text=True).stderr
            m_ = re.search(r"mean_volume: (-?[0-9.]+) dB", r)
            gains[f[:-4]] = (-24.0 - float(m_.group(1))) if m_ else 0.0
    amb = []
    for bi, b in sel():
        a = b.get("amb")
        if not a:
            continue
        lst = a if isinstance(a, list) else [a] * len(b["seg"])
        t = T0[bi] - OFF
        for (seg, name) in zip(b["seg"], lst):
            du = seg[2]
            p = os.path.join(EX, f"{name}.wav") if name else None
            if p and os.path.exists(p):
                ins += ["-stream_loop", "-1", "-i", p]
                ms = int(max(0, t - 0.25) * 1000)
                fc.append(f"[{k}:a]atrim=0:{du + 0.5:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                          f"afade=t=in:d=0.25,afade=t=out:st={du + 0.25:.3f}:d=0.25,volume={gains.get(name, 0.0) - 14.0:.1f}dB,adelay={ms}|{ms},apad[a{k}]")
                amb.append(f"[a{k}]")
                k += 1
            t += du
    fc.append(f"{''.join(amb)}amix=inputs={max(1, len(amb))}:normalize=0:duration=longest,atrim=0:{TOTAL:.3f}[amb]")
    logo_t = T0[5] + 6.2                                  # music in three parts: the opening to the logo, the spa journey, the close
    cues = [("MS_open", 0.3, logo_t + 2.6 - 0.3, -17, 0.0), ("MS_journey", T0[8] - 0.4, T0[16] - T0[8] + 0.4, -19, 0.0),
            ("MS_end", T0[18], T0[23] + B[23]["L"] - T0[18], -16, 0.0)]
    mus = []
    for name, st, du, g, src_in in cues:
        p = os.path.join(EX, f"{name}.wav")
        st -= OFF
        if not os.path.exists(p) or st + du <= 0 or st >= TOTAL:
            continue
        cut = max(0.0, -st)
        ins += ["-i", p]
        ms = int(max(0, st) * 1000)
        dd = du - cut
        fc.append(f"[{k}:a]atrim={src_in + cut:.3f}:{src_in + du:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"afade=t=in:d=2.0,afade=t=out:st={max(0.0, dd - 3.0):.3f}:d=3.0,volume={g}dB,adelay={ms}|{ms},apad[m{k}]")
        mus.append(f"[m{k}]")
        k += 1
    if mus:
        fc.append(f"{''.join(mus)}amix=inputs={len(mus)}:normalize=0:duration=longest,atrim=0:{TOTAL:.3f}[mus]")
        fc.append("[vo]asplit=2[vo1][vo2]")
        fc.append("[mus][vo2]sidechaincompress=threshold=0.04:ratio=5:attack=30:release=500[musd]")
        fc.append("[vo1][musd][amb]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    else:
        fc.append("[vo][amb]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    out = os.path.join(TMP, "mix.wav")
    script = os.path.join(TMP, "afc.txt")
    open(script, "w").write(";".join(fc))
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", script, "-map", "[out]", "-ar", "48000", "-t", f"{TOTAL:.3f}", out)
    return out


if __name__ == "__main__":
    print("TOTAL", round(TOTAL, 2), "s, blocks", B_FROM, "-", B_TO, "of", len(B), "| full film", round(T0[-1] + B[-1]["L"], 2), "s", flush=True)
    if "--check" in sys.argv:
        uses = {}
        for b in B:
            for k, tin, du in b["seg"]:
                if not k.startswith("CARD:"):
                    uses[k] = max(uses.get(k, 0.0), tin + du)
        print("shot use (s):", {k: round(v, 2) for k, v in sorted(uses.items())})
        sys.exit(0)
    cards = make_cards()
    ov = overlays()
    a = soundtrack()
    print("sound ok", flush=True)
    base = picture(cards)
    print("picture ok", flush=True)
    v = with_overlays(base, ov)
    sh("ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
       "-shortest", "-movflags", "+faststart", OUT)
    print("CUT", OUT, round(TOTAL, 2))
