"""Enrich v4 full film: rendered 30 fps plates (1080p) -> 60 fps per shot (motion interpolation, never across a cut)
-> information without boxes (rule 4b), tracked graphics every frame at sub-pixel positions, glare + grain (5d),
Lily on the timeline over real room sound, a quiet pad, loudness -16 LUFS.

  FONT_DIR=<fontshare dir> CLIPS_DIR=<shot mp4s + shots.json> VO_DIR=<lily wavs> AMB=<ambience.wav> python edit_film.py out.mp4
"""
import glob
import json
import math
import os
import shutil
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "film", "tools")); import prod_sound as SND  # noqa: E402
FD = os.environ["FONT_DIR"]; CLIPS = os.environ["CLIPS_DIR"]; VOD = os.environ["VO_DIR"]; AMB = os.environ.get("AMB", "")
TMP = os.environ.get("EDIT_TMP", "/tmp/edit_v4f"); os.makedirs(TMP, exist_ok=True)
OUT = sys.argv[1] if len(sys.argv) > 1 else "/dev/null"; FPS = 60; W, H = 1920, 1080; U = 1.5   # type scale vs 720p
SH = {}
for d_ in [CLIPS] + ([os.environ["CLIPS_B"]] if os.environ.get("CLIPS_B") else []):      # first render + the inserts
    for s_ in json.load(open(f"{d_}/shots.json")): s_["dir"] = d_; SH[s_["name"]] = s_
ORDER = ["street", "aisle", "yard_reg", "wash_reg", "avitor", "capture", "tank", "pipes_out", "cassette", "cas_air", "wash",
         "chat_wash", "xray_blue", "xray_cas", "xray_red", "floor", "stations", "chat_desk", "busy", "winter", "modes", "split_reg",
         "safe2", "app", "service", "lineup7", "recap", "close"]
ORDER = [n for n in ORDER if n in SH] if "tank" in SH else [s_ for s_ in SH if s_ != "split_av"]
VODS = [VOD] + ([os.environ["VO_DIR_B"]] if os.environ.get("VO_DIR_B") else [])
VO = {}
for d_ in VODS: VO.update(json.load(open(f"{d_}/vo.json"))["durations"])


def vo_wav(k):
    return next(f"{d_}/{k}.wav" for d_ in VODS if os.path.exists(f"{d_}/{k}.wav"))
_FC = {}
BIG, MID, SMALL, KICK, LIGHT = "ClashGrotesk-Medium", "GeneralSans-Medium", "GeneralSans-Regular", "GeneralSans-Semibold", "ClashGrotesk-Light"
INK = (246, 243, 237); COOL = (124, 196, 255); HOT = (255, 120, 84); OK = (120, 214, 150)
M = int(84 * U)        # safe margin


def font(name, size):
    k = (name, int(size))
    if k not in _FC: _FC[k] = ImageFont.truetype(glob.glob(f"{FD}/**/{name}.otf", recursive=True)[0], int(size))
    return _FC[k]


def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def fade(t, t0, t1, ramp=0.45): return ease((t - t0) / ramp) * (1 - ease((t - (t1 - ramp)) / ramp))


def tw(s, f, track=0): return f.getlength(s) + track * (len(s) - 1)


def text(d, xy, s, f, a, track=0, fill=INK):
    x, y = xy
    if a <= 0: return
    if not track: d.text((x, y), s, font=f, fill=(*fill, int(255 * a))); return
    for ch in s: d.text((x, y), ch, font=f, fill=(*fill, int(255 * a))); x += f.getlength(ch) + track


def shadowed(im, lay, blur=14, k=0.5):
    al = np.asarray(lay.split()[-1], np.float32) / 255
    sh = Image.fromarray((al * 255 * k).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
    s = Image.new("RGBA", lay.size, (8, 8, 10, 0)); s.putalpha(sh)
    return Image.alpha_composite(Image.alpha_composite(im, s), lay)


def L(): lay = Image.new("RGBA", (W, H)); return lay, ImageDraw.Draw(lay)


def line_start(s, key):   # seconds into the shot at which Lily starts this line
    return s["starts"][s["lines"].index(key)]


def vo_end(s, key):
    return line_start(s, key) + VO[key]


def bottom_shade(im, a, h0=0.60, k=0.55):
    g = np.clip((np.arange(H)[:, None] - H * h0) / (H * (1 - h0)), 0, 1) ** 1.6 * k * a
    sh = Image.new("RGBA", (W, H), (6, 6, 8, 0)); sh.putalpha(Image.fromarray(np.broadcast_to(g * 255, (H, W)).astype(np.uint8)))
    return Image.alpha_composite(im, sh)


def lower_third(im, t, kick, title, t0, t1):
    a = fade(t, t0, t1); im = bottom_shade(im, a); lay, d = L(); x0, y0 = M, H - int(150 * U)
    text(d, (x0, y0), kick, font(KICK, 17 * U), a, 2.2 * U)
    w = 46 * U + 160 * U * ease((t - t0 - 0.2) / 0.7); d.line([(x0, y0 + 34 * U), (x0 + w, y0 + 34 * U)], fill=(*INK, int(200 * a)), width=3)
    text(d, (x0, y0 + 50 * U), title, font(MID, 44 * U), a, -0.5)
    return shadowed(im, lay, 10, 0.45)


def statement(im, t, lines_, t0, t1, where="tl", size=72, sub=None):
    a = fade(t, t0, t1); rise = (1 - ease((t - t0) / 0.6)) * 10 * U; lay, d = L(); f = font(BIG, size * U)
    y = int(92 * U) if where[0] == "t" else H // 2 - int(len(lines_) * size * U * 0.55)
    for i, s in enumerate(lines_):
        x = M if where[1] == "l" else (W - M - tw(s, f, -1) if where[1] == "r" else (W - tw(s, f, -1)) / 2)
        text(d, (x, y + rise + i * size * 1.08 * U), s, f, fade(t, t0 + 0.35 * i, t1), -1)
    if sub:
        fs = font(KICK, 16 * U); yy = y + rise + len(lines_) * size * 1.08 * U + 14 * U
        x = M if where[1] == "l" else (W - M - tw(sub, fs, 1.8 * U) if where[1] == "r" else (W - tw(sub, fs, 1.8 * U)) / 2)
        text(d, (x, yy), sub, fs, fade(t, t0 + 0.7, t1), 1.8 * U)
    return shadowed(im, lay, 14, 0.5)


def centred_over_dim(im, t, line, t0, t1, sub=None):
    a = fade(t, t0, t1); dim = Image.new("RGBA", (W, H), (0, 0, 0, int(110 * a))); im = Image.alpha_composite(im, dim)
    return statement(im, t, [line], t0, t1, where="cc", size=60, sub=sub)


def number(im, t, big, small, t0, t1, where="tl"):
    a = fade(t, t0, t1); rise = (1 - ease((t - t0) / 0.6)) * 10 * U; lay, d = L(); fb = font(LIGHT, 112 * U); fs = font(SMALL, 21 * U)
    x = M if where == "tl" else W - M - tw(big, fb, -2)
    text(d, (x, int(96 * U) + rise), big, fb, a, -2); text(d, (x + 6, int(228 * U) + rise), small, fs, fade(t, t0 + 0.4, t1))
    return shadowed(im, lay, 14, 0.5)


def footnote(im, t, s, t0, t1):
    lay, d = L(); f = font(SMALL, 16 * U); text(d, (M, H - int(46 * U)), s, f, fade(t, t0, t1) * 0.92)
    return shadowed(im, lay, 6, 0.6)


def pin_at(name, obj, t):
    tr = SH[name]["pins"][obj]; u = t * SH[name]["fps"]; i = int(u); f = u - i
    a, b = tr[min(i, len(tr) - 1)], tr[min(i + 1, len(tr) - 1)]
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f


def sub_px(lay_fn, p, size=(1400, 800), anchor=(700, 400)):
    """Draw a tracked graphic at 4x around integer origin, then reduce: the result lands at sub-pixel p."""
    S = 4; x, y = p; ox, oy = int(x) - anchor[0], int(y) - anchor[1]; fx, fy = x - ox, y - oy
    tile = Image.new("RGBA", (size[0] * S, size[1] * S)); lay_fn(ImageDraw.Draw(tile), fx * S, fy * S, S)
    tile = tile.resize(size, Image.LANCZOS); big = Image.new("RGBA", (W + 2 * size[0], H + 2 * size[1]))
    big.alpha_composite(tile, (ox + size[0], oy + size[1])); return big.crop((size[0], size[1], size[0] + W, size[1] + H))


def tag(im, p, a, big, small, dx=-150, dy=125, colour=INK):
    if a <= 0: return im

    def draw(d, cx, cy, S):
        ex, ey = cx + dx * U * S, cy + dy * U * S; side = 1 if dx > 0 else -1
        d.ellipse([cx - 5 * U * S, cy - 5 * U * S, cx + 5 * U * S, cy + 5 * U * S], fill=(*colour, int(255 * a)))
        d.ellipse([cx - 11 * U * S, cy - 11 * U * S, cx + 11 * U * S, cy + 11 * U * S], outline=(*colour, int(150 * a)), width=int(1.5 * S))
        d.line([(cx, cy), (ex, ey), (ex + side * 26 * U * S, ey)], fill=(*INK, int(230 * a)), width=int(2 * S))
        fb, fs = font(BIG, 46 * U * S), font(SMALL, 18 * U * S)
        tx = ex + side * 36 * U * S if side > 0 else ex - 36 * U * S - fb.getlength(big)
        d.text((tx, ey - 40 * U * S), big, font=fb, fill=(*INK, int(255 * a)))
        d.text((tx + 2 * S, ey + 14 * U * S), small, font=fs, fill=(*INK, int(235 * a)))
    return shadowed(im, sub_px(draw, p), 6, 0.5)


def heat_haze(im, pts, t, a):
    """Warm air thrown out of the regular AC: a shimmering, rising warm gradient above each fan (no particles)."""
    if a <= 0: return im
    arr = np.asarray(im.convert("RGB"), np.float32)
    for (x, y) in pts:
        x0, x1, y0, y1 = int(x - 170), int(x + 170), int(y - 520), int(y + 40)
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
        if x1 <= x0 or y1 <= y0: continue
        reg = arr[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]
        off = (np.sin(yy / 9.0 + t * 7.0) * 3.0 * a * np.clip((y - yy) / 400, 0, 1)).astype(int)
        src = np.clip(xx + off, 0, W - 1); reg = arr[yy, src]
        wgt = np.exp(-((xx - x) / 150) ** 2) * np.clip((y + 40 - yy) / 560, 0, 1) * 0.28 * a
        arr[y0:y1, x0:x1] = reg * (1 - wgt[..., None]) + np.array(HOT, np.float32) * wgt[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


def flow(im, pts, t, a, colour=HOT):
    """Heat carried along the pipes into the tank: soft dots moving along the tracked path."""
    if a <= 0 or len(pts) < 2: return im
    lay, d = L(); seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(seg)
    for k in range(14):
        s = ((k / 14) + t * 0.22) % 1.0 * tot; i = 0
        while i < len(seg) - 1 and s > seg[i]: s -= seg[i]; i += 1
        f = s / max(seg[i], 1e-6); x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
        r = 7 * U; d.ellipse([x - r, y - r, x + r, y + r], fill=(*colour, int(220 * a)))
    lay = lay.filter(ImageFilter.GaussianBlur(3)); return Image.alpha_composite(im, lay)


def cool_air(im, p, t, a):
    """Cool air leaving the four slots: faint blue sheets sliding down and out (a real cassette's throw)."""
    if a <= 0: return im
    lay, d = L(); x, y = p
    for k in range(4):
        ph = (t * 0.35 + k * 0.25) % 1.0; al = int(70 * a * (1 - ph))
        for sx in (-1, 1):
            cx = x + sx * (60 + ph * 260) * U; cy = y + (30 + ph * 330) * U
            d.ellipse([cx - 120 * U, cy - 26 * U, cx + 120 * U, cy + 26 * U], fill=(*COOL, al))
    return Image.alpha_composite(im, lay.filter(ImageFilter.GaussianBlur(28)))


def grade(im, warm):
    """Winter: a cold morning (blue, flat) warming as the units bring warm air."""
    a = np.asarray(im.convert("RGB"), np.float32) / 255
    cold = a * np.array([0.86, 0.95, 1.12]); cold = cold * 0.92 + a.mean(axis=2, keepdims=True) * 0.08
    hot = a * np.array([1.06, 1.0, 0.90])
    out = cold * (1 - warm) + hot * warm
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


def phone(im, t, a, x, y):
    """The AVITOR app on a phone (an object in the scene's empty space, not a panel)."""
    if a <= 0: return im
    lay, d = L(); w, h = 300 * U, 610 * U; r = 46 * U; y = y + (1 - ease(a)) * 30
    d.rounded_rectangle([x, y, x + w, y + h], r, fill=(18, 18, 20, int(250 * a)), outline=(120, 120, 126, int(255 * a)), width=4)
    d.rounded_rectangle([x + 12 * U, y + 12 * U, x + w - 12 * U, y + h - 12 * U], r - 12 * U, fill=(246, 244, 240, int(255 * a)))
    d.rounded_rectangle([x + w / 2 - 44 * U, y + 22 * U, x + w / 2 + 44 * U, y + 44 * U], 11 * U, fill=(18, 18, 20, int(255 * a)))
    ink = (24, 24, 28, int(255 * a)); grey = (110, 110, 118, int(255 * a)); X = x + 34 * U
    d.text((X, y + 80 * U), "AVITOR", font=font(KICK, 20 * U), fill=ink)
    d.text((X, y + 108 * U), "Enrich · Andheri W", font=font(SMALL, 16 * U), fill=grey)
    rows = [("Station 6", "Paused", HOT), ("Stations 1–5, 7, 8", "Running", OK), ("Hot water", "55 °C", OK)]
    for i, (k, v, c) in enumerate(rows):
        yy = y + (170 + i * 70) * U; d.line([(X, yy - 14 * U), (x + w - 34 * U, yy - 14 * U)], fill=(220, 218, 214, int(255 * a)), width=2)
        d.text((X, yy), k, font=font(MID, 17 * U), fill=ink); d.ellipse([X, yy + 32 * U, X + 10 * U, yy + 42 * U], fill=(*c, int(255 * a)))
        d.text((X + 18 * U, yy + 26 * U), v, font=font(SMALL, 15 * U), fill=grey)
    by = y + h - 130 * U; d.rounded_rectangle([X, by, x + w - 34 * U, by + 58 * U], 29 * U, fill=(24, 24, 28, int(255 * a)))
    lbl = "Call our team"; fb = font(MID, 18 * U); d.text((x + (w - fb.getlength(lbl)) / 2, by + 17 * U), lbl, font=fb, fill=(246, 244, 240, int(255 * a)))
    return shadowed(im, lay, 24, 0.55)


PAUSED = {"safe": 1, "safe2": 3}   # safe2: Inst_Cassette_4, the east unit at the back pair


def chips_safe(im, s, t, a_on):
    """Safe mode: one station veiled and marked Paused; the rest marked Running."""
    if a_on <= 0: return im
    pins = sorted(s["pins"].keys()); out = im
    for i, nm in enumerate(pins):
        x, y = pin_at(s["name"], nm, t); paused = i == PAUSED.get(s["name"], 1)
        if not (60 < x < W - 60 and 60 < y < H - 60): continue
        if s["name"] == "safe2": y += 46 * U; x += 40 * U         # under the ceiling unit
        if paused:
            r_ = 330 if s["name"] == "safe" else 150
            veil, dv = L(); dv.rounded_rectangle([x - r_ * 0.7, y - r_, x + r_ * 0.7, y + r_ * 1.2], 30, fill=(0, 0, 0, int(120 * a_on)))
            out = Image.alpha_composite(out, veil.filter(ImageFilter.GaussianBlur(40)))
        lay, d = L(); c = HOT if paused else OK; lab = "Paused" if paused else "Running"; f = font(MID, 22 * U)
        d.ellipse([x - 60, y - 6, x - 44, y + 10], fill=(*c, int(255 * a_on))); text(d, (x - 34, y - 16), lab, f, a_on)
        out = shadowed(out, lay, 8, 0.6)
    return out


CONTACT = ["+91 98201 12340   |   +91 91526 13999",
           "A701, 7th Floor, Integrated Arcade (Kamna Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077"]


def end_card(im, t, t0):
    a = ease((t - t0) / 0.8)
    if a <= 0: return im
    soft = im.filter(ImageFilter.GaussianBlur(18 * a)); dim = Image.new("RGBA", (W, H), (6, 6, 8, int(150 * a)))
    im = Image.alpha_composite(soft, dim); lay, d = L()
    wm = Image.open(os.path.join(ROOT, "film/brand/avitor_wordmark-R_white.png")).convert("RGBA"); ww = int(560 * U * 0.6)
    wm = wm.resize((ww, int(wm.height * ww / wm.width)), Image.LANCZOS); wm.putalpha(Image.fromarray((np.asarray(wm.split()[-1]) * a).astype(np.uint8)))
    lay.alpha_composite(wm, ((W - ww) // 2, int(H * 0.30)))
    fk = font(KICK, 18 * U); s = "MADE FOR ENRICH"; text(d, ((W - tw(s, fk, 3 * U)) / 2, H * 0.30 + wm.height + 40 * U), s, fk, a, 3 * U)
    fp = font(KICK, 15 * U); pa = "PATENT APPLIED"; pw_ = tw(pa, fp, 2.5 * U) + 44 * U; px = (W - pw_) / 2; py = H * 0.30 - 70 * U
    d.rounded_rectangle([px, py, px + pw_, py + 40 * U], 20 * U, outline=(243, 214, 184, int(150 * a)), width=2)
    text(d, (px + 22 * U, py + 10 * U), pa, fp, a, 2.5 * U, fill=(243, 214, 184))
    strip = ["3 to 20 TR", "Up to 40% less power*", "3-year warranty on the outdoor unit*"]; f = font(MID, 26 * U)
    total = sum(tw(x, f) for x in strip) + 2 * 90 * U; x = (W - total) / 2; y = H * 0.30 + wm.height + 110 * U
    for i, s in enumerate(strip):
        text(d, (x, y), s, f, a); x += tw(s, f)
        if i < 2: d.line([(x + 45 * U, y + 6 * U), (x + 45 * U, y + 34 * U)], fill=(*INK, int(150 * a)), width=2); x += 90 * U
    fs = font(SMALL, 18 * U)
    for i, s in enumerate(CONTACT): text(d, ((W - tw(s, fs)) / 2, H * 0.78 + i * 30 * U), s, fs, a * 0.9)
    fn = "*Savings vs a separate air conditioner and water heaters doing the same work; they depend on use.  *Terms and conditions apply."
    text(d, ((W - tw(fn, font(SMALL, 15 * U))) / 2, H - 40 * U), fn, font(SMALL, 15 * U), a * 0.8)
    return Image.alpha_composite(im, lay)


# ---------------------------------------------------------------- one function per shot: the information it carries
def caption(im, t, s_, key, who):
    """A line someone in the salon says: a quiet subtitle, bottom centre."""
    t0 = line_start(s_, key); a = fade(t, t0 - 0.1, t0 + VO[key] + 0.35, 0.25)
    if a <= 0: return im
    lay, d = L(); f = font(MID, 30 * U); fk = font(KICK, 14 * U); line = TXT.get(key, ""); y = H - int(118 * U)
    text(d, ((W - tw(who, fk, 2 * U)) / 2, y - 30 * U), who, fk, a * 0.85, 2 * U)
    text(d, ((W - tw(line, f)) / 2, y), line, f, a)
    return shadowed(bottom_shade(im, a * 0.8), lay, 8, 0.6)


def compare(im, t, t0, t1):
    """Standard VRF vs AVITOR: what each one does (keynote fact)."""
    a = fade(t, t0, t1)
    if a <= 0: return im
    im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (0, 0, 0, int(130 * a)))); lay, d = L()
    fk, fr = font(KICK, 17 * U), font(MID, 34 * U); cols = [("STANDARD VRF", ["Cool air"]), ("AVITOR", ["Cool air", "Warm air", "Hot water", "Chilled water", "Floor heating"])]
    for c, (head, rows) in enumerate(cols):
        x = W * (0.24 if c == 0 else 0.56); y = H * 0.26
        text(d, (x, y), head, fk, a, 2.2 * U); d.line([(x, y + 34 * U), (x + 300 * U, y + 34 * U)], fill=(*INK, int(160 * a)), width=2)
        for i, r in enumerate(rows):
            ai = a * fade(t, t0 + 0.4 + i * 0.45 * (c == 1), t1); yy = y + (62 + i * 58) * U
            col = COOL if r in ("Cool air", "Chilled water") else HOT
            d.ellipse([x, yy + 12 * U, x + 14 * U, yy + 26 * U], fill=(*col, int(255 * ai))); text(d, (x + 30 * U, yy), r, fr, ai)
    return shadowed(im, lay, 10, 0.5)


def nums3(im, t, t0s_, t1):
    """Cool air down to 16, warm air up to 30, hot water up to 55 (keynote numbers), one after another."""
    lay, d = L(); fb, fs = font(LIGHT, 104 * U), font(SMALL, 20 * U)
    rows = [("16 °C", "Cool air, down to", COOL), ("30 °C", "Warm air, up to", HOT), ("55 °C", "Hot water, up to", HOT)]
    for i, (big, small, col) in enumerate(rows):
        a = fade(t, t0s_[i], t1); x = M + i * 440 * U; y = int(92 * U) + (1 - ease((t - t0s_[i]) / 0.6)) * 10 * U
        if a <= 0: continue
        text(d, (x + 4, y), small, fs, a); text(d, (x, y + 30 * U), big, fb, a, -2)
        d.line([(x + 4, y + 168 * U), (x + 4 + 80 * U, y + 168 * U)], fill=(*col, int(230 * a)), width=4)
    return shadowed(im, lay, 14, 0.5)


def words(im, t, items, t1, where="tl"):
    lay, d = L(); f = font(BIG, 70 * U)
    for i, (w_, t0) in enumerate(items):
        a = fade(t, t0, t1)
        if a > 0: text(d, (M, int(92 * U) + i * 78 * U + (1 - ease((t - t0) / 0.6)) * 8 * U), w_, f, a, -1)
    return shadowed(im, lay, 14, 0.5)


TXT = {"c01": "“It’s so hot outside. How is it this cool in here?”", "c02": "“New system. The same machine heats our water, too.”",
       "c03": "“Mm. The water’s just right.”", "c04": "“It’s like this all day now. Even on a Saturday.”"}


def gfx(name, t, dur, im, extra=None):
    s = SH[name]; st = lambda k: line_start(s, k); en = lambda k: vo_end(s, k)
    if name == "street":
        im = lower_third(im, t, "ENRICH  ·  100+ SALONS, 7 CITIES", "Two things never stop.", st("v01"), en("v01") + 0.3)
        return statement(im, t, ["Cool air.", "Hot water."], st("v02"), dur - 0.1, "tl")
    if name == "aisle": return statement(im, t, ["All day.", "At the same time."], 0.4, dur - 0.1, "tl")
    if name == "yard_reg":
        im = heat_haze(im, [pin_at(name, k, t) for k in sorted(s["pins"])], t, fade(t, st("v05"), dur + 2))
        return lower_third(im, t, "THE REGULAR WAY", "Two systems." if t < st("v05") else "Its heat goes into the air outside.", st("v04"), dur - 0.2)
    if name == "wash_reg":
        im = lower_third(im, t, "THE REGULAR WAY", "A water heater at every basin.", st("v06"), en("v06") + 0.2)
        return centred_over_dim(im, t, "The same heat, paid for twice.", st("v07"), dur - 0.1)
    if name == "avitor": return lower_third(im, t, "COOLS THE SALON  ·  HEATS ITS WATER", "Meet AVITOR.", st("v08"), dur - 0.1)
    if name == "capture":
        pts = [pin_at(name, k, t) for k in sorted(s["pins"])]
        im = flow(im, pts, t, fade(t, st("v10") + 0.6, dur - 0.1))
        return lower_third(im, t, "IT BECOMES HOT WATER IN THE TANK", "The heat stays.", st("v10") + 3.2, dur - 0.1)
    if name == "pipes_out": return tag(im, pin_at(name, s["pins_of"][0], t), fade(t, st("v11"), dur - 0.1), "7 °C", "chilled water", dx=150, dy=-110, colour=COOL)
    if name == "cassette":
        p = pin_at(name, "Inst_Cassette_4", t); im = cool_air(im, p, t, fade(t, st("v12"), dur + 1))
        return tag(im, p, fade(t, st("v12") + 0.5, dur - 0.1), "16 °C", "cool air", colour=COOL)
    if name == "wash": return number(im, t, "55 °C", "hot water at every basin, up to", st("v13"), dur - 0.1)
    if name == "xray_blue": return lower_third(im, t, "INSIDE THE CEILING", "Two blue pipes, out and back.", st("v14"), dur - 0.1)
    if name == "xray_red":
        im = lower_third(im, t, "INSIDE THE WALL", "Two red pipes to the basins.", st("v15"), en("v15") + 0.2)
        return centred_over_dim(im, t, "Only water comes inside.", st("v16"), dur - 0.1, sub="THE GAS STAYS IN THE MACHINE")
    if name == "stations": return lower_third(im, t, "ENRICH  ·  SATURDAY, 4 PM", "Every station on.", st("v17"), dur - 0.1)
    if name == "busy": return centred_over_dim(im, t, "The more it cools, the more hot water it makes.", st("v18"), dur - 0.1)
    if name == "winter":
        im = grade(im, ease((t - st("v19") - 1.0) / 3.0))
        im = lower_third(im, t, "DECEMBER  ·  9 AM", "Warm air, from the same units.", st("v19"), st("v19") + 3.6)
        return number(im, t, "30 °C", "warm air in winter, up to", st("v19") + 3.6, dur - 0.1, "tr")
    if name == "split_reg":
        b = extra; split = int(W / 2 + (1 - ease((t - 0.2) / 0.9)) * W / 2)
        out = im.copy(); out.paste(b.crop((split, 0, W, H)), (split, 0)); lay, d = L()
        d.line([(split, 0), (split, H)], fill=(*INK, 220), width=3); a = fade(t, 0.9, dur - 0.1); f = font(KICK, 18 * U)
        text(d, (M, int(70 * U)), "THE REGULAR WAY", f, a, 2.2 * U); text(d, (W - M - tw("AVITOR", f, 2.2 * U), int(70 * U)), "AVITOR", f, a, 2.2 * U)
        out = shadowed(out, lay, 8, 0.5)
        out = centred_over_dim(out, t, "Up to 40% less power*", st("v20") + 0.8, dur - 0.1)
        return footnote(out, t, "*Compared with a separate air conditioner and water heaters doing the same work. Savings depend on use.", st("v20") + 1.2, dur - 0.1)
    if name == "safe": return chips_safe(im, s, t, fade(t, st("v21") + 0.6, dur - 0.1))
    if name == "app": return phone(im, t, fade(t, st("v22"), dur - 0.1), M, int(H * 0.16))
    if name == "service":
        im = lower_third(im, t, "AFTER-SALES", "Standard, proven parts.", st("v23"), en("v23") + 0.2)
        im = statement(im, t, ["3-year warranty", "on the outdoor unit*"], st("v24"), dur - 0.1, "tr", 58)
        return footnote(im, t, "*Terms and conditions apply.", st("v24") + 0.4, dur - 0.1)
    if name == "lineup":
        for k, lab in zip(sorted(s["pins"]), ("3 TR", "5 TR", "8 TR")):
            x, y = pin_at(name, k, t); lay, d = L(); f = font(MID, 30 * U); text(d, (x - tw(lab, f) / 2, y - 70 * U), lab, f, fade(t, 0.8, dur - 0.1))
            im = shadowed(im, lay, 8, 0.5)
        return statement(im, t, ["Seven models, 3 to 20 TR."], st("v25"), dur - 0.1, "tl", 60, sub="ALSO 10, 12, 16 AND 20 TR")
    if name == "tank":
        p = pin_at(name, "Pin_Tank", t)
        im = tag(im, p, fade(t, st("w01") + 0.4, st("w02") - 0.2), "Hot water tank", "not a separate water heater", dx=170, dy=-120, colour=HOT)
        n = int(round(570 * ease((t - st("w02") - 0.3) / 2.6)))
        return lower_third(im, t, "FROM A 5 TR AVITOR  ·  ABOUT TEN HOT SHOWERS", f"{n} litres of hot water, every hour.", st("w02"), dur - 0.1)
    if name == "cas_air":
        p = pin_at(name, "Inst_Cassette_3", t); im = cool_air(im, p, t, fade(t, st("w03") - 0.2, dur + 1))
        return lower_third(im, t, "4-WAY CEILING UNIT", "Cool air, four ways, across every chair.", st("w03"), dur - 0.1)
    if name in ("chat_wash", "chat_desk"):
        who = {"c01": "CLIENT", "c02": "RECEPTION", "c03": "CLIENT", "c04": "STYLIST"}
        for k in s["lines"]: im = caption(im, t, s, k, who[k])
        return im
    if name == "xray_cas":
        im = lower_third(im, t, "INSIDE THE CEILING", "Hung on steel rods. Two water pipes in.", st("w04"), en("w04") + 0.2)
        return centred_over_dim(im, t, "No gas inside. Only water.", st("w05"), dur - 0.1, sub="NOT IN THE CEILING, NOT IN THE WALLS")
    if name == "floor":
        im = lower_third(im, t, "UNDER THE FLOOR", "Warm floors, from the same hot water.", st("w06"), en("w06") + 0.2)
        return compare(im, t, st("w07"), dur - 0.1)
    if name == "modes":
        ws_ = st("w08"); D_ = VO["w08"]
        im = nums3(im, t, [ws_, ws_ + D_ * 0.22, ws_ + D_ * 0.42], dur - 0.1)
        return lower_third(im, t, "DAY AND NIGHT", "It switches by itself.", ws_ + D_ * 0.66, dur - 0.1)
    if name == "safe2": return chips_safe(im, s, t, fade(t, st("w10") + 0.6, dur - 0.1))
    if name == "lineup7":
        labs = ("3 TR", "5 TR", "8 TR", "10 TR", "12 TR", "16 TR", "20 TR")
        for k, lab in zip(sorted(s["pins"]), labs):
            x, y = pin_at(name, k, t); lay, d = L(); f = font(MID, 26 * U); text(d, (x - tw(lab, f) / 2, y - 56 * U), lab, f, fade(t, 0.8, dur - 0.1))
            im = shadowed(im, lay, 8, 0.5)
        im = statement(im, t, ["Seven models, 3 to 20 TR."], st("v25"), dur - 0.1, "tl", 60)
        return footnote(im, t, "10 to 20 TR shown to indicative scale.", st("v25") + 0.6, dur - 0.1)
    if name == "recap":
        w0 = st("w09"); D_ = VO["w09"]
        return words(im, t, [("Cool air.", w0 + D_ * 0.28), ("Hot water.", w0 + D_ * 0.45), ("Less power.", w0 + D_ * 0.62), ("One machine.", w0 + D_ * 0.82)], dur - 0.1)
    if name == "close":
        im = lower_third(im, t, "AVITOR  ·  MADE FOR ENRICH", "Weather changes. AVITOR doesn't.", st("v26"), st("v26") + 3.2)
        return end_card(im, t, st("v26") + 3.3)
    return im


def glare(im, mix=0.06):
    a = np.asarray(im.convert("RGB"), np.float32) / 255; hi = np.clip((a - 0.78) / 0.22, 0, 1) * a
    b = np.asarray(Image.fromarray((hi * 255).astype(np.uint8)).resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(6)).resize((W, H)), np.float32) / 255
    return Image.fromarray((np.clip(a + b * mix * 4, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


def frame(job):
    name, i, p, dur, pb = job; t = i / FPS; im = glare(Image.open(p))
    im = gfx(name, t, dur, im, glare(Image.open(pb)) if pb else None)
    im.convert("RGB").save(p, quality=95)


def interp(src, dst):
    os.makedirs(dst, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
                    "-q:v", "2", f"{dst}/f%05d.jpg"], check=True)
    return sorted(glob.glob(f"{dst}/f*.jpg"))


if __name__ == "__main__":
    total, t0s = 0.0, {}
    for name in ORDER:
        mp4 = f"{TMP}/{name}.mp4"; t0s[name] = total
        files_n = SH[name]["end"] - SH[name]["start"] + 1
        if not os.path.exists(mp4):
            files = interp(f"{SH[name]['dir']}/{name}.mp4", f"{TMP}/{name}_f")
            other = interp(f"{CLIPS}/split_av.mp4", f"{TMP}/split_av_f") if name == "split_reg" else None
            dur = len(files) / FPS
            with Pool(int(os.environ.get("WORKERS", "4"))) as pool:
                pool.map(frame, [(name, i, p, dur, other[min(i, len(other) - 1)] if other else None) for i, p in enumerate(files)], chunksize=6)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-i", f"{TMP}/{name}_f/f%05d.jpg", "-vf", "noise=alls=2:allf=t+u",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", mp4], check=True)
            shutil.rmtree(f"{TMP}/{name}_f"); shutil.rmtree(f"{TMP}/split_av_f", ignore_errors=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout)
        SH[name]["dur"] = dur; total += dur; print(name, f"{dur:.2f} s", flush=True)
    open(f"{TMP}/list.txt", "w").writelines(f"file '{TMP}/{n}.mp4'\n" for n in ORDER)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/pic.mp4"], check=True)
    # ---- sound: Lily first; synthesised room tone inside (no recording could be downloaded), the machine's hum in the yard, water at basins, a quiet pad
    SR = SND.SR; n = int((total + 1) * SR); vo = np.zeros(n); bed = np.zeros(n)

    def put(buf, t, x, g=1.0):
        i = int(t * SR); j = min(n, i + len(x)); buf[i:j] += x[:j - i] * g

    def rd(p):
        w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
        return x.reshape(-1, w.getnchannels()).mean(axis=1) if w.getnchannels() > 1 else x
    amb = rd(AMB) if AMB and os.path.exists(AMB) else None
    for name in ORDER:
        s = SH[name]; t0 = t0s[name]; dur = s["dur"]
        for k, stt in zip(s["lines"], s["starts"]): put(vo, t0 + stt, rd(vo_wav(k)), 0.85 if k.startswith("c") else 1.0)
        inside = name in ("aisle", "wash_reg", "cassette", "wash", "stations", "busy", "winter", "safe", "app", "xray_blue", "xray_red")
        if inside and amb is not None:
            o = int((t0 * 7.3) % max(1, len(amb) / SR - dur - 1) * SR); seg = amb[o:o + int(dur * SR)]
            env = np.minimum(1, np.arange(len(seg)) / (0.4 * SR)) * np.minimum(1, (len(seg) - np.arange(len(seg))) / (0.4 * SR)); put(bed, t0, seg * env, 0.35)
        if name in ("wash_reg", "wash", "chat_wash"): put(bed, t0, SND.sfx("water", dur), 0.45)
        if name in ("tank", "recap"): put(bed, t0, SND.sfx("hum", dur), 0.35)
        if name in ("chat_desk", "chat_wash", "stations", "busy"): put(bed, t0, SND.sfx("room", dur), 0.3)
        if name in ("yard_reg",): put(bed, t0, SND.sfx("hum", dur), 0.7)
        if name in ("avitor", "capture", "pipes_out", "service"): put(bed, t0, SND.sfx("hum", dur), 0.35)
        if name in ("street", "close"): put(bed, t0, SND.sfx("room", dur), 0.25)
    tt = np.arange(n) / SR; chords = [(110.0, 164.8, 220.0, 277.2), (98.0, 146.8, 196.0, 246.9), (87.3, 130.8, 174.6, 220.0), (98.0, 146.8, 196.0, 293.7)]
    for ci in range(int(total / 8) + 1):
        a0 = ci * 8.0; Lg = int(8.6 * SR); dd = np.arange(Lg) / SR; env = np.minimum(1, dd / 2.5) * np.minimum(1, (8.6 - dd) / 2.5)
        put(bed, a0, sum(np.sin(2 * np.pi * f * dd + ci) * (0.5 if j == 0 else 0.28) for j, f in enumerate(chords[ci % 4])) * env * 0.05)
    env = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same"); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
    end = int(total * SR); fo = np.ones(n); fo[max(0, end - int(1.5 * SR)):end] = np.linspace(1, 0, min(end, int(1.5 * SR))); fo[end:] = 0
    mix = (vo + bed * duck) * fo; mix /= max(1e-6, np.abs(mix).max() / 0.9)
    wf = wave.open(f"{TMP}/mix.wav", "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes()); wf.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/pic.mp4", "-i", f"{TMP}/mix.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=9",
                    "-ar", "48000", "-ac", "2", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print("FINAL", OUT, f"{total:.1f} s")
