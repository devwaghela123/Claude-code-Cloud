"""Film 01 v11 "At home with AVITOR": cut renders + keynote graphics + Lily + generated sound into one film.

  python film01_v11_cut.py <frames_root> <vo_dir> <font_dir> <wordmark_white.png> <out.mp4>

Spine (each beat answers one homeowner question): three needs → today (VRF + geysers) → meet AVITOR → what it does →
numbers → the home, room by room → behind the ceiling → VRF, gently → one team → safe mode → where it fits → power
and hot water in everyday terms → commercial → recap → close. Palette: graphite/umber, brass hairlines, ivory type;
ice blue = chilled water, amber = hot water, copper = gas. One headline at a time; graphics sit on blurred real renders.
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT, VO, FONTS, WM, OUT = sys.argv[1:6]
W, H, FPS, SR = 1920, 1080, 30, 48000
F = {k: ImageFont.truetype(f"{FONTS}/SF-{v}.ttf", s) for k, (v, s) in {
    "h1": ("BOLD", 72), "h0": ("BOLD", 132), "h2": ("BOLD", 54), "num": ("BOLD", 150), "big": ("BOLD", 200),
    "t": ("MEDIUM", 36), "t2": ("MEDIUM", 30), "s": ("REGULAR", 26), "cap": ("MEDIUM", 24)}.items()}
IVORY, BRASS, MUTED = (243, 238, 230), (201, 164, 110), (165, 157, 147)
ICE, AMBER, COPPER = (110, 190, 236), (242, 154, 74), (205, 128, 80)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def win(f, a, b=None, fade=14):
    """Visible from frame a (fade in) to frame b (fade out); b=None stays."""
    v = ease((f - a) / fade)
    if b is not None:
        v = min(v, 1 - ease((f - b) / fade))
    return v


# ---------------------------------------------------------------- pictures
def jpg(shot, i):
    p = f"{ROOT}/{shot}/f{i:04d}"
    return Image.open(p + ".jpg" if os.path.exists(p + ".jpg") else p + ".png").convert("RGB")


YY, XX = np.mgrid[0:H, 0:W]
VIG = (1 - 0.22 * np.clip(np.sqrt(((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) - 0.45, 0, 1))[..., None]
SCRIM = (1 - 0.35 * np.clip((YY / H - 0.72) / 0.28, 0, 1) ** 1.5)[..., None]


def grade(img, cool=False, scrim=True):
    a = np.asarray(img).astype(np.float32) / 255
    a = a + 0.05 * (a - 0.5) * (1 - np.abs(2 * a - 1))
    if cool:
        lum = a.mean(2, keepdims=True)
        a = (lum + (a - lum) * 0.82) * np.array([0.96, 0.985, 1.03])
    a *= VIG
    if scrim:
        a *= SCRIM
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


BLUR = {}


def backdrop(shot, i, f, n, dim=0.42):
    """A real render, softly blurred and dimmed, drifting in slowly: the stage for keynote graphics (never a void)."""
    key = (shot, i)
    if key not in BLUR:
        im = jpg(shot, i).filter(ImageFilter.GaussianBlur(16))
        a = np.asarray(im).astype(np.float32) * dim
        BLUR[key] = Image.fromarray(a.astype(np.uint8))
    im = BLUR[key]
    z = 1.0 + 0.035 * f / max(1, n)
    w2, h2 = int(W / z), int(H / z)
    im = im.crop(((W - w2) // 2, (H - h2) // 2, (W - w2) // 2 + w2, (H - h2) // 2 + h2)).resize((W, H), Image.BILINEAR)
    return grade(im, scrim=False)


def text(img, s, font, xy, e, anchor="ls", fill=IVORY, rise=12, halo=140):
    if e <= 0:
        return
    x, y = xy[0], xy[1] + rise * (1 - e)
    hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).text((x, y + 3), s, font=font, fill=(0, 0, 0, int(halo * e)), anchor=anchor)
    img.alpha_composite(hl.filter(ImageFilter.GaussianBlur(12)))
    ly = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ly).text((x, y), s, font=font, fill=(*fill, int(255 * e)), anchor=anchor)
    b = 5 * (1 - e)
    img.alpha_composite(ly.filter(ImageFilter.GaussianBlur(b)) if b > 0.3 else ly)


def caption(img, s, e):
    """Chapter cue, top left: brass caps over a hairline (the spine the viewer can follow)."""
    if e <= 0:
        return
    d = ImageDraw.Draw(img)
    d.line([(120, 128), (120 + int(70 * e), 128)], fill=(*BRASS, int(230 * e)), width=2)
    text(img, s.upper(), F["cap"], (120, 116), e, rise=0, fill=BRASS, halo=90)


def headline(img, s, f, a, b=None):
    text(img, s, F["h1"], (120, 968), win(f, a, b))


def layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def ring(d, c, r, frac, col, e, width=10):
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=(255, 255, 255, int(40 * e)), width=width)
    if frac > 0:
        d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], -90, -90 + 360 * frac, fill=(*col, int(255 * e)), width=width)


def glyph(d, kind, c, s, col, e):
    """Line icons drawn in place (no clip art): snowflake, flame, wrench, drop, car, shower, phone."""
    a = int(255 * e)
    if a < 3:
        return
    x, y = c
    if kind == "snow":
        for k in range(3):
            t = math.radians(90 + 60 * k)
            d.line([(x - s * math.cos(t), y - s * math.sin(t)), (x + s * math.cos(t), y + s * math.sin(t))], fill=(*col, a), width=5)
    elif kind == "flame":
        d.polygon([(x, y - s), (x + s * 0.55, y + s * 0.2), (x + s * 0.3, y + s * 0.75), (x - s * 0.3, y + s * 0.75), (x - s * 0.55, y + s * 0.2)], outline=(*col, a), width=5)
    elif kind == "wrench":
        d.line([(x - s * 0.7, y + s * 0.7), (x + s * 0.3, y - s * 0.3)], fill=(*col, a), width=9)
        d.ellipse([x + s * 0.1, y - s * 0.8, x + s * 0.8, y - s * 0.1], outline=(*col, a), width=6)
    elif kind == "drop":
        d.polygon([(x, y - s), (x + s * 0.6, y + s * 0.2), (x, y + s * 0.8), (x - s * 0.6, y + s * 0.2)], outline=(*col, a), width=5)
    elif kind == "shower":
        d.arc([x - s * 0.6, y - s, x + s * 0.6, y - s * 0.1], 180, 360, fill=(*col, a), width=5)
        d.line([(x - s * 0.6, y - s * 0.55), (x + s * 0.6, y - s * 0.55)], fill=(*col, a), width=5)
        for k in range(-2, 3):
            d.line([(x + k * s * 0.22, y - s * 0.35), (x + k * s * 0.3, y + s * 0.8)], fill=(*col, int(a * 0.8)), width=3)
    elif kind == "car":
        d.rounded_rectangle([x - s, y - s * 0.15, x + s, y + s * 0.45], radius=int(s * 0.2), outline=(*col, a), width=5)
        d.polygon([(x - s * 0.55, y - s * 0.15), (x - s * 0.3, y - s * 0.55), (x + s * 0.35, y - s * 0.55), (x + s * 0.6, y - s * 0.15)], outline=(*col, a), width=5)
        for wx in (-0.55, 0.55):
            d.ellipse([x + wx * s - s * 0.2, y + s * 0.3, x + wx * s + s * 0.2, y + s * 0.7], outline=(*col, a), width=5)


# ---------------------------------------------------------------- keynote beats (graphics on blurred renders)
def g_vendors(img, f, n):
    L, d = layer()
    cols = [("AC company", "snow"), ("Geyser brand", "flame"), ("Plumber", "wrench")]
    for i, (name, g) in enumerate(cols):
        e = win(f, 10 + 22 * i)
        cx = 480 + i * 480
        glyph(d, g, (cx, 400), 58, COPPER, e)
        d.text((cx, 540), name, font=F["h2"], fill=(*IVORY, int(255 * e)), anchor="ms")
        for j, line in enumerate(("its own installer", "its own warranty", "its own bill")):
            ej = win(f, 70 + 18 * j)
            d.text((cx, 600 + 46 * j), line, font=F["t2"], fill=(*MUTED, int(235 * min(e, ej))), anchor="ms")
    img.alpha_composite(L)
    caption(img, "Today", win(f, 0))


def g_heat(img, f, n):
    L, d = layer()
    e1, e2, e3 = win(f, 6), win(f, 40), win(f, 74)
    y = 470
    d.ellipse([360 - 46, y - 46, 360 + 46, y + 46], outline=(*ICE, int(255 * e1)), width=6)
    d.text((360, y + 110), "Your rooms", font=F["t"], fill=(*IVORY, int(255 * e1)), anchor="ms")
    d.rounded_rectangle([W / 2 - 90, y - 70, W / 2 + 90, y + 70], radius=22, outline=(*IVORY, int(255 * e2)), width=5)
    d.text((W / 2, y + 10), "AVITOR", font=F["t2"], fill=(*IVORY, int(255 * e2)), anchor="ms")
    d.rounded_rectangle([1560 - 50, y - 80, 1560 + 50, y + 80], radius=46, outline=(*AMBER, int(255 * e3)), width=6)
    d.text((1560, y + 140), "Hot-water tank", font=F["t"], fill=(*IVORY, int(255 * e3)), anchor="ms")
    for x0, x1, col, e in ((430, W / 2 - 110, ICE, e2), (W / 2 + 110, 1490, AMBER, e3)):   # heat moves: rooms → AVITOR → tank
        xe = x0 + (x1 - x0) * e
        d.line([(x0, y), (xe, y)], fill=(*col, int(230 * e)), width=6)
        if e > 0.95:
            d.polygon([(x1, y), (x1 - 20, y - 12), (x1 - 20, y + 12)], fill=(*col, 230))
    img.alpha_composite(L)
    text(img, "Instead of heating the air outside, it heats your water.", F["h2"], (W // 2, 800), win(f, 90), anchor="ms")
    text(img, "Day and night, it switches by itself.", F["t"], (W // 2, 870), win(f, 160), anchor="ms", fill=MUTED)
    caption(img, "What it does", win(f, 0))


def g_temps(img, f, n):
    L, d = layer()
    for i, (val, lab, col) in enumerate(((16, "cool air", ICE), (30, "warm air", (238, 196, 140)), (55, "hot water", AMBER))):
        e = win(f, 8 + 62 * i)
        cx = 520 + i * 440
        ring(d, (cx, 470), 150, ease((f - 8 - 62 * i) / 40) * (val / 60), col, e, width=12)
        d.text((cx, 520), f"{val}°", font=F["num"], fill=(*IVORY, int(255 * e)), anchor="ms")
        d.text((cx, 690), lab, font=F["t"], fill=(*MUTED, int(255 * e)), anchor="ms")
    img.alpha_composite(L)
    caption(img, "The numbers", win(f, 0))


def g_pipes(img, f, n):
    L, d = layer()
    rows = [(ICE, "Two chilled-water pipes", "to every room"), (AMBER, "Two hot-water pipes", "to the bathrooms and the kitchen")]
    for i, (col, a, b) in enumerate(rows):
        e = win(f, 4 + 26 * i)
        y = 400 + i * 150
        for k in range(2):
            d.line([(300, y + k * 22), (300 + 420 * e, y + k * 22)], fill=(*col, int(255 * e)), width=8)
        d.text((780, y + 20), a, font=F["h2"], fill=(*IVORY, int(255 * e)), anchor="ls")
        d.text((780, y + 62), b, font=F["t2"], fill=(*MUTED, int(255 * e)), anchor="ls")
    img.alpha_composite(L)
    text(img, "Tested with water for 24 hours. The gas never leaves the machine.", F["t"], (W // 2, 820), win(f, 70), anchor="ms")
    caption(img, "Behind the ceiling", win(f, 0))


def phone(img, f, a):
    L, d = layer()
    e = win(f, a, fade=18)
    x0, y0, w, h = 1240, 210, 400, 780
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=58, fill=(14, 15, 17, int(235 * e)), outline=(*MUTED, int(200 * e)), width=3)
    d.text((x0 + 40, y0 + 92), "AVITOR", font=F["t2"], fill=(*IVORY, int(255 * e)))
    for i, (lab, val, col) in enumerate((("Living room", "24°", ICE), ("Bedroom", "22°", ICE), ("Hot water", "55°", AMBER))):
        yy = y0 + 160 + i * 110
        d.rounded_rectangle([x0 + 30, yy, x0 + w - 30, yy + 90], radius=20, fill=(30, 31, 34, int(230 * e)))
        d.text((x0 + 56, yy + 56), lab, font=F["t2"], fill=(*IVORY, int(240 * e)))
        d.text((x0 + w - 56, yy + 58), val, font=F["h2"], fill=(*col, int(255 * e)), anchor="rs")
    pressed = ease((f - (a + 120)) / 10)
    by = y0 + h - 170
    d.rounded_rectangle([x0 + 30, by, x0 + w - 30, by + 96], radius=48,
                        fill=(int(201 * (1 - 0.25 * pressed)), int(164 * (1 - 0.25 * pressed)), int(110 * (1 - 0.25 * pressed)), int(255 * e)))
    lab = "Book a service" if pressed < 0.5 else "Technician booked ✓"
    d.text((x0 + w / 2, by + 60), lab, font=F["t2"], fill=(20, 18, 16, int(255 * e)), anchor="ms")
    if pressed >= 0.5:
        d.text((x0 + w / 2, by - 24), "Tomorrow, 10:00 AM", font=F["s"], fill=(*MUTED, int(255 * e)), anchor="ms")
    img.alpha_composite(L)


def g_team(img, f, n):
    L, d = layer()
    eA = win(f, 6, 300)
    d.text((300, 300), "VRF + geysers", font=F["h2"], fill=(*MUTED, int(255 * eA)))
    for i, (g, name) in enumerate((("snow", "AC company"), ("flame", "Geyser brand"), ("wrench", "Plumber"))):
        e = min(eA, win(f, 30 + 40 * i))
        if e <= 0.01:
            continue
        y = 400 + i * 130
        glyph(d, g, (330, y + 10), 34, COPPER, e)
        d.text((400, y + 22), name, font=F["t"], fill=(*IVORY, int(255 * e)))
        d.text((400, y + 62), "own warranty · own number", font=F["s"], fill=(*MUTED, int(230 * e)))
    img.alpha_composite(L)
    L, d = layer()
    eB = win(f, 300)
    if eB > 0.01:
        d.text((300, 330), "AVITOR", font=F["h0"], fill=(*IVORY, int(255 * eB)))
    for i, s in enumerate(("One team.", "One app.", "One warranty.")):
        e = min(eB, win(f, 330 + 28 * i))
        if e > 0.01:
            d.text((300, 470 + 86 * i), s, font=F["h2"], fill=(*(BRASS if i == 2 else IVORY), int(255 * e)))
    img.alpha_composite(L)
    if f > 380:
        phone(img, f, 390)
    text(img, "3-year comprehensive warranty on the outdoor unit", F["t"], (300, 860), win(f, 560), fill=BRASS)
    caption(img, "Living with it", win(f, 0))


def g_power(img, f, n):
    L, d = layer()
    eT = win(f, 6, 200)
    if eT > 0.01:
        d.text((W / 2, 470), "Up to 40%", font=F["big"], fill=(*IVORY, int(255 * eT)), anchor="ms")
        d.text((W / 2, 560), "less power than a separate AC and geysers*", font=F["t"], fill=(*MUTED, int(255 * eT)), anchor="ms")
    img.alpha_composite(L)
    L, d = layer()
    eB = win(f, 200, 330)
    if eB > 0.01:
        p = ease((f - 205) / 60)
        for i, (lab, frac, col, val) in enumerate((("AC + geysers", 1.0, (225, 220, 212), 1000), ("AVITOR", 0.6, AMBER, 600))):
            y = 430 + i * 150
            d.text((300, y + 8), lab, font=F["t"], fill=(*IVORY, int(255 * eB)), anchor="ls")
            d.rounded_rectangle([300, y + 24, 1500, y + 46], radius=11, fill=(255, 255, 255, int(40 * eB)))
            d.rounded_rectangle([300, y + 24, 300 + max(22, int(1200 * frac * p)), y + 46], radius=11, fill=(*col, int(240 * eB)))
            d.text((1540, y + 46), f"{int(val * p):,} units", font=F["t"], fill=(*IVORY, int(255 * eB)))
        e4 = min(eB, win(f, 270, 330))
        if e4 > 0.01:
            d.text((W / 2, 820), "up to 400 units saved, every month", font=F["h2"], fill=(*BRASS, int(255 * e4)), anchor="ms")
    img.alpha_composite(L)
    L, d = layer()
    eC = win(f, 330)
    if eC > 0.01:
        k = min(10, max(0, int((f - 360) / 9) + 1)) if f >= 360 else 0
        glyph(d, "car", (W / 2 - 520, 470), 90, IVORY, eC)
        for i in range(10):
            x = W / 2 - 330 + i * 92
            full = i < k
            d.rounded_rectangle([x, 420, x + 64, 520], radius=10, outline=(*IVORY, int(200 * eC)), width=3)
            if full:
                d.rounded_rectangle([x + 7, 427, x + 57, 513], radius=6, fill=(*ICE, int(230 * eC)))
        d.text((W / 2 + 80, 650), f"≈ {k if k else ''} full charges of an electric car, every month".replace("≈  ", "≈ "),
               font=F["h2"], fill=(*IVORY, int(255 * eC)), anchor="ms")
    img.alpha_composite(L)
    text(img, "*Illustration: a home using 1,000 kWh (units) a month on AC and geysers; 40 kWh car battery. Savings depend on how much cooling and hot water you use together.",
         F["s"], (120, 1040), win(f, 200), rise=0, halo=110, fill=MUTED)
    caption(img, "What you save", win(f, 0))


def g_water(img, f, n):
    L, d = layer()
    e = win(f, 4)
    fill = ease((f - 10) / 70)
    x0, y0, w, h = 300, 300, 180, 460
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=80, outline=(*IVORY, int(220 * e)), width=5)
    d.rounded_rectangle([x0 + 12, y0 + 12 + (h - 24) * (1 - fill), x0 + w - 12, y0 + h - 12], radius=70, fill=(*AMBER, int(200 * e)))
    d.text((x0 + w + 80, 560), f"{int(570 * fill)} liters", font=F["num"], fill=(*IVORY, int(255 * e)), anchor="ls")
    d.text((x0 + w + 84, 618), "of hot water an hour, from the 5 TR model", font=F["t"], fill=(*MUTED, int(255 * e)), anchor="ls")
    k = min(10, max(0, int((f - 120) / 8) + 1)) if f >= 120 else 0
    for i in range(10):
        glyph(d, "shower", (x0 + w + 120 + i * 120, 740), 40, AMBER if i < k else (90, 86, 80), win(f, 110))
    img.alpha_composite(L)
    text(img, "About ten hot showers, every single hour.", F["h2"], (x0 + w + 84, 880), win(f, 150))
    caption(img, "And the hot water", win(f, 0))


def g_recap(img, f, n):
    for i, s in enumerate(("Cool air.", "Hot water.", "Less power.")):
        text(img, s, F["h1"], (480 + i * 480, 470), win(f, 6 + 26 * i), anchor="ms", fill=(ICE, AMBER, IVORY)[i])
    text(img, "One machine. One team. One warranty.", F["h2"], (W // 2, 640), win(f, 120), anchor="ms", fill=BRASS)


wm = Image.open(WM).convert("RGBA")
wm = wm.crop(wm.getbbox())
wm = wm.resize((620, int(wm.height * 620 / wm.width)), Image.LANCZOS)


def end_card(img, f, n):
    e = ease((f - 4) / 24)
    w2 = wm.copy()
    w2.putalpha(w2.getchannel("A").point(lambda v: int(v * e)))
    img.alpha_composite(w2, ((W - wm.width) // 2, 270))
    for i, (s, font, y, col) in enumerate((("Seven models · 3 to 20 TR", F["t"], 560, IVORY), ("Patent applied", F["t2"], 610, BRASS),
                                           ("Weather changes. AVITOR doesn't.", F["h2"], 730, IVORY),
                                           ("jivoscs.com  ·  +91 98201 12340  ·  +91 91526 13999", F["s"], 850, MUTED),
                                           ("A701, 7th Floor, Integrated Arcade, RB Mehta Marg, Ghatkopar (E), Mumbai 400077", F["s"], 892, MUTED))):
        text(img, s, font, (W // 2, y), ease((f - 14 - 8 * i) / 22), anchor="ms", rise=8, halo=80, fill=col)


# ---------------------------------------------------------------- the timeline: (name, frames, picture, overlay, VO key, VO offset s, sound)
def R(shot, n, cool=False, hold_from=None):
    """Render clip: frame i of `shot` (held on its last frame past `hold_from`)."""
    return lambda f: grade(jpg(shot, min(f, hold_from or n)), cool=cool)


def B(shot, i, dim=0.42):
    return lambda f, n=None: backdrop(shot, i, f, 300, dim)


def split(f):
    i = min(f, 210)
    a = grade(jpg("split_vrf", i), cool=True)
    b = grade(jpg("split_av", i))
    out = b.copy()
    out.paste(a.crop((0, 0, W // 2, H)), (0, 0))
    d = ImageDraw.Draw(out)
    d.line([(W // 2, 80), (W // 2, H - 80)], fill=(*BRASS, 200), width=2)
    return out


SEQ = [
    ("open", 275, R("open", 255, hold_from=255), lambda im, f, n: [text(im, w_, F["h2"], (120 + 380 * i, 968), win(f, t_), fill=c_)
                                                   for i, (w_, t_, c_) in enumerate((("Cool air.", 84, ICE), ("Warm air.", 120, (238, 196, 140)), ("Hot water.", 180, AMBER)))],
     "c01", 0.6, "room"),
    ("vrf", 240, R("vrf", 240, cool=True), lambda im, f, n: (caption(im, "Today", win(f, 4)), headline(im, "Gas in every ceiling.", f, 90, 230)), "c02", 0.5, "hum"),
    ("vendors", 225, B("vrf", 240), g_vendors, None, 0, "room"),
    ("hero", 120, R("hero", 180), lambda im, f, n: im.alpha_composite(
        (lambda w2: (w2.putalpha(w2.getchannel("A").point(lambda v: int(v * win(f, 30)))), w2)[1])(wm.copy()), ((W - wm.width) // 2, 860)),
     "c03", 0.3, "hum"),
    ("utility", 300, R("utility", 300), lambda im, f, n: (caption(im, "Meet AVITOR", win(f, 4)), headline(im, "Cools your rooms. Heats your water.", f, 150)), "c04", 0.3, "hum"),
    ("heat", 255, B("utility", 300), g_heat, None, 0, "room"),
    ("temps", 255, B("hero", 120, 0.36), g_temps, "c05", 0.4, "room"),
    ("home", 180, R("home", 180), lambda im, f, n: (caption(im, "Your home", win(f, 4)), headline(im, "3 BHK · about 1,600 sq ft", f, 60)), "c06", 0.3, "room"),
    ("bedroom", 180, R("bedroom", 180), lambda im, f, n: caption(im, "The bedroom", win(f, 6, n - 14)), "c07", 0.4, "room"),
    ("living", 240, R("living", 240), lambda im, f, n: (caption(im, "The living room", win(f, 6, n - 14)), headline(im, "Warm floors.", f, 100, n - 16)), "c08", 0.4, "room"),
    ("bath", 240, R("bath", 240), lambda im, f, n: (caption(im, "The bathroom", win(f, 6, n - 14)),
                                                    text(im, "No geysers.", F["h0"], (W // 2, 600), win(f, 120, n - 16), anchor="ms", halo=170)), "c09", 0.4, "water"),
    ("kitchen", 210, R("kitchen", 210), lambda im, f, n: (caption(im, "The kitchen", win(f, 6, n - 14)), headline(im, "Both at once.", f, 120, n - 16)), "c10", 0.4, "water"),
    ("xray", 360, R("xray", 360), lambda im, f, n: (caption(im, "Behind the ceiling", win(f, 4)), headline(im, "Just water pipes.", f, 60, 340)), "c11", 0.4, "flow"),
    ("pipes", 180, B("xray", 360), g_pipes, None, 0, "flow"),
    ("split", 360, split, lambda im, f, n: (text(im, "VRF", F["cap"], (W // 4, 120), win(f, 6), anchor="ms", fill=COPPER, rise=0),
                                            text(im, "AVITOR", F["cap"], (3 * W // 4, 120), win(f, 6), anchor="ms", fill=ICE, rise=0),
                                            headline(im, "Gas you can't see.", f, 60, 200), headline(im, "A leak you can see.", f, 225)), "c12", 0.3, "flow"),
    ("team", 705, B("home", 180, 0.34), g_team, "c13", 0.4, "room"),
    ("safe", 380, R("safe", 330, hold_from=330), lambda im, f, n: (caption(im, "If something needs fixing", win(f, 4)), headline(im, "Safe mode, not breakdown.", f, 150)), "c14", 0.4, "room"),
    ("highrise", 90, R("highrise", 90), lambda im, f, n: (caption(im, "Where it fits", win(f, 4)), headline(im, "Flats in high-rises", f, 6, n - 10)), "c15", 0.3, "room"),
    ("penthouse", 90, R("penthouse", 90), lambda im, f, n: headline(im, "Penthouses", f, 6, n - 10), None, 0, "room"),
    ("rowhouse", 90, R("rowhouse", 90), lambda im, f, n: headline(im, "Row houses", f, 6, n - 10), None, 0, "room"),
    ("bungalow", 90, R("bungalow", 90), lambda im, f, n: headline(im, "Bungalows", f, 6, n - 10), None, 0, "room"),
    ("hotel", 105, R("hotel", 90), lambda im, f, n: headline(im, "Hotels · hospitals · offices", f, 6, n - 10), None, 0, "room"),
    ("power", 510, B("open", 200, 0.34), g_power, "c16", 0.4, "room"),
    ("water", 315, B("bath", 150, 0.34), g_water, "c17", 0.4, "water"),
    ("hotel2", 180, R("hotel", 90), lambda im, f, n: (caption(im, "For hotels", win(f, 4)), headline(im, "More of the building, at no extra cost.", f, 40)), "c18", 0.4, "room"),
    ("recap", 255, B("hero", 160, 0.36), g_recap, "c19", 0.3, "room"),
    ("close", 150, R("hero", 180), None, "c20", 0.3, "hum"),
    ("end", 165, B("hero", 180, 0.30), end_card, None, 0, "chord"),
]
START, t = {}, 0
for s in SEQ:
    START[s[0]] = t
    t += s[1]
TOTAL = t


def main():
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", OUT + ".video.mp4"], stdin=subprocess.PIPE)
    for name, n, pic, over, *_ in SEQ:
        for f in range(1, n + 1):
            img = pic(f)
            if over:
                over(img, f, n)
            ff.stdin.write(np.asarray(img.convert("RGB")).tobytes())
    ff.stdin.close()
    ff.wait()
    mix_audio()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".video.mp4", "-i", OUT + ".wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
    os.remove(OUT + ".video.mp4")
    os.remove(OUT + ".wav")
    print("OUT", OUT, f"{TOTAL / FPS:.1f}s")


# ---------------------------------------------------------------- sound: generated beds (no music), VO on top
def band(x, lo, hi):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(X, len(x)).astype(np.float32)


def db(v):
    return 10 ** (v / 20)


def bed(kind, n, seed):
    rng = np.random.default_rng(seed)
    nz = rng.standard_normal(n).astype(np.float32)
    tt = np.arange(n) / SR
    if kind == "hum":
        x = band(nz, 250, 1800) * db(-40) + (np.sin(2 * math.pi * 100 * tt) * 0.6 + np.sin(2 * math.pi * 200 * tt) * 0.25) * db(-44)
    elif kind == "water":
        x = band(nz, 900, 7000) * db(-38) + band(nz, 120, 600) * db(-50)
    elif kind == "flow":
        x = band(nz, 80, 500) * db(-46) + np.sin(2 * math.pi * 55 * tt) * db(-52)
    elif kind == "chord":
        env = np.minimum(1, tt / 1.2) * np.minimum(1, (n / SR - tt) / 1.5)
        x = sum(np.sin(2 * math.pi * fq * tt) * g for fq, g in ((110, 1.0), (164.8, 0.7), (220, 0.5), (277.2, 0.35))) * db(-34) * env
    else:
        x = band(nz, 60, 600) * db(-52)
    return x.astype(np.float32)


def mix_audio():
    n_total = int(TOTAL / FPS * SR) + SR
    mix = np.zeros(n_total, np.float32)
    xf = int(0.25 * SR)
    for i, (name, n, _, _, _, _, kind) in enumerate(SEQ):
        a = int(START[name] / FPS * SR)
        ln = int(n / FPS * SR)
        seg = bed(kind, ln + 2 * xf, 200 + i)
        env = np.ones(len(seg), np.float32)
        env[:xf], env[-xf:] = np.linspace(0, 1, xf), np.linspace(1, 0, xf)
        s0 = max(0, a - xf)
        seg = (seg * env)[s0 - (a - xf):]
        mix[s0:s0 + len(seg)] += seg[: n_total - s0]
    for name, n, _, _, key, off, _ in SEQ:
        if not key:
            continue
        with wave.open(f"{VO}/{key}.wav") as w:
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        a = int((START[name] / FPS + off) * SR)
        mix[a:a + len(v)] += v[: n_total - a]
    mix = mix[: int(TOTAL / FPS * SR)]
    with wave.open(OUT + ".raw.wav", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".raw.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2",
                    OUT + ".wav"], check=True)
    os.remove(OUT + ".raw.wav")


def check_vo():
    """Every voice line must end before the next one starts (and before its section's end for the last ones)."""
    starts = [(START[name] / FPS + off, key) for name, n, _, _, key, off, _ in SEQ if key]
    durs = {}
    for _, key in starts:
        with wave.open(f"{VO}/{key}.wav") as w:
            durs[key] = w.getnframes() / w.getframerate()
    starts.sort()
    for (t0, k0), (t1, k1) in zip(starts, starts[1:] + [(TOTAL / FPS, "END")]):
        gap = t1 - (t0 + durs[k0])
        print(f"{k0} {t0:6.1f}s +{durs[k0]:5.1f}s → next {k1} at {t1:6.1f}s  gap {gap:+.1f}s" + ("  OVERLAP" if gap < 0.2 else ""))


if __name__ == "__main__":
    if len(sys.argv) > 6 and sys.argv[6] == "check":
        check_vo()
    else:
        main()
