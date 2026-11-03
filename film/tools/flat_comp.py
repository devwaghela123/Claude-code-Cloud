"""Film 01 draft v1 compositor: cards, captions, headlines, power meters, the day test. 1280x720, 30 fps, no voice.

python flat_comp.py <frames_dir> <fonts_dir> <out.mp4>
frames_dir holds <shot>_<variant>/fNNNN.png sequences, <shot>_<variant>_track.json and plate_<t>_<variant>.png stills.
"""
import glob
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FR, FD, OUT = sys.argv[1:4]
W, H, FPS = 1280, 720, 30
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
STEP = int(os.environ.get("STEP", "1"))
rng = np.random.default_rng(1)
NAVY = np.array([0x0c, 0x1d, 0x42], np.float32) / 255 * 0.6


def font(n, s):
    return ImageFont.truetype(os.path.join(FD, n), s)


F_BIG = font("SFPRODISPLAYBOLD.OTF", 64)
F_H2 = font("SFPRODISPLAYBOLD.OTF", 40)
F_LBL = font("SFPRODISPLAYMEDIUM.OTF", 22)
F_CAP = font("SFPRODISPLAYMEDIUM.OTF", 21)
F_SM = font("SFPRODISPLAYREGULAR.OTF", 15)
F_FOOT = font("SFPRODISPLAYREGULAR.OTF", 13)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def fade(t, a, b, d=0.4):
    """1 inside [a, b] with soft edges."""
    return ease((t - a) / d) * (1 - ease((t - (b - d)) / d))


_cache = {}


def seq(name, i):
    files = _cache.get(name)
    if files is None:
        files = sorted(glob.glob(os.path.join(FR, name, "f*.png")))
        _cache[name] = files
    if not files:
        return None
    f = files[min(max(i // STEP, 0), len(files) - 1)]     # drafts may render every 2nd frame
    return cv2.imread(f, cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255


def still(name):
    p = os.path.join(FR, name + ".png")
    return cv2.imread(p, cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255 if os.path.exists(p) else None


def track(name):
    p = os.path.join(FR, name + "_track.json")
    return {int(k): v for k, v in json.load(open(p)).items()} if os.path.exists(p) else {}


def at(tr, f, key):
    if not tr:
        return None
    ks = sorted(tr)
    f = min(max(f, ks[0]), ks[-1])
    lo = max(k for k in ks if k <= f)
    hi = min(k for k in ks if k >= f)
    a = 0 if hi == lo else (f - lo) / (hi - lo)
    return [tr[lo][key][j] * (1 - a) + tr[hi][key][j] * a for j in range(2)]


# ---------------------------------------------------------------- layout
M, G, R = 14, 12, 18
CW, CH = (W - 2 * M - G) // 2, H - 2 * M
CARD_X = (M, M + CW + G)


def rounded(w, h, r):
    m = np.zeros((h * 3, w * 3), np.uint8)
    cv2.rectangle(m, (r * 3, 0), (w * 3 - r * 3, h * 3), 255, -1)
    cv2.rectangle(m, (0, r * 3), (w * 3, h * 3 - r * 3), 255, -1)
    for cx, cy in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        cv2.circle(m, (cx * 3, cy * 3), r * 3, 255, -1)
    return (cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)[..., None]


CARD_MASK = rounded(CW, CH, R)


def fit(img, w, h):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    r = cv2.resize(img, (int(iw * s + 0.5), int(ih * s + 0.5)), interpolation=cv2.INTER_AREA)
    y0, x0 = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y0:y0 + h, x0:x0 + w]


def grey(img, a):
    l = (img * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
    return img * (1 - a) + (l * 0.8) * a


def cards(left, right, grey_left=0.0):
    fr = np.empty((H, W, 3), np.float32)
    fr[:] = NAVY
    for img, x0, g in ((left, CARD_X[0], grey_left), (right, CARD_X[1], 0.0)):
        if img is None:
            continue
        c = fit(img, CW, CH)
        if g:
            c = grey(c, g)
        fr[M:M + CH, x0:x0 + CW] = fr[M:M + CH, x0:x0 + CW] * (1 - CARD_MASK) + c * CARD_MASK
    return fr


class Ov:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def text(self, xy, s, f, a, col=(255, 255, 255), anchor="la"):
        if a > 0.01:
            self.d.text(xy, s, font=f, fill=(*col, int(255 * min(a, 1))), anchor=anchor)

    def pill(self, xy, s, f, a, anchor="ma"):
        """Caption on a soft dark pill so it reads on any picture."""
        if a <= 0.01:
            return
        x0, y0, x1, y1 = self.d.textbbox(xy, s, font=f, anchor=anchor)
        self.d.rounded_rectangle((x0 - 14, y0 - 9, x1 + 14, y1 + 9), radius=14, fill=(8, 14, 30, int(170 * a)))
        self.text(xy, s, f, a, anchor=anchor)

    def bar(self, x, y, w, level, a, col=(255, 255, 255)):
        if a <= 0.01:
            return
        self.d.rounded_rectangle((x, y, x + w, y + 8), radius=4, fill=(255, 255, 255, int(60 * a)))
        if level > 0.005:
            self.d.rounded_rectangle((x, y, x + max(8, int(w * min(level, 1))), y + 8), radius=4, fill=(*col, int(255 * a)))

    def comp(self, fr):
        a = np.asarray(self.im).astype(np.float32) / 255
        sh = cv2.GaussianBlur(a[..., 3], (0, 0), 3) * 0.35
        al = 1 - (1 - a[..., 3:4]) * (1 - sh[..., None])
        rgb = a[..., :3] * a[..., 3:4] / np.maximum(al, 1e-4)
        return fr * (1 - al) + rgb * al


def card_labels(o, t0, t, a=1.0):
    k = fade(t, t0 + 0.3, 1e9) * a
    o.pill((CARD_X[0] + CW // 2, M + 26), "VRF + geysers", F_LBL, k)
    o.pill((CARD_X[1] + CW // 2, M + 26), "AVITOR", F_LBL, k)


def caption2(o, t, a, b, left, right, y=H - M - 44):
    k = fade(t, a, b)
    if left:
        o.pill((CARD_X[0] + CW // 2, y), left, F_CAP, k)
    if right:
        o.pill((CARD_X[1] + CW // 2, y), right, F_CAP, k)


def heat_plume(img, t, p, scale):
    """Warm air rising from the VRF fan: shimmer + faint orange plume above the fan point (card pixel coords)."""
    if p is None:
        return img
    h, w = img.shape[:2]
    cx, cy = p[0] * w, p[1] * h
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rr = 60 * scale
    zone = np.exp(-(((xx - cx) / (rr * 0.9)) ** 2)) * np.clip((cy - yy) / (rr * 3), 0, 1) * np.exp(-np.clip(cy - yy, 0, None) / (rr * 3))
    n = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 3)
    dx = n * 2.5 * zone
    dy = (np.sin(yy / 9 + t * 8) * 1.5 - 1.0) * zone
    img = cv2.remap(img, (xx + dx).astype(np.float32), (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return img + zone[..., None] * np.array([1.0, 0.45, 0.15], np.float32) * 0.22


# ---------------------------------------------------------------- timeline (seconds)
SH = [("s1", 0, 6), ("s2", 6, 14), ("s3", 14, 28), ("h1", 28, 31.5), ("s5", 31.5, 41.5), ("s6", 41.5, 51.5),
      ("h2", 51.5, 54.5), ("day", 54.5, 66.5), ("s8", 66.5, 73)]
DUR = SH[-1][2]
tr6 = {v: track(f"s6_{v}") for v in ("vrf", "avitor")}
plates = {v: [still(f"plate_{p}_{v}") for p in ("day", "eve", "night")] for v in ("vrf", "avitor")}
last = {}


def hour_frame(v, h):
    """Day test lighting: day plate until 4:48 PM, then evening, then night."""
    day, eve, night = plates[v]
    if day is None:
        return None
    if h <= 16.8:
        a = 0.15 * ease((h - 6) / 10.8)
        return day * (1 - a) + eve * a
    if h <= 19.5:
        a = ease((h - 16.8) / 2.7)
        return day * (1 - a) + eve * a
    a = ease((h - 19.5) / 3.5)
    return eve * (1 - a) + night * a


def clock(h):
    h = min(h, 23.999)
    hh, mm = int(h), int(round((h % 1) * 60)) % 60
    return f"{hh % 12 or 12}:{mm:02d} {'AM' if hh < 12 else 'PM'}"


proc = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt",
                         "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
N = int(DUR * FPS)
for n in range(N):
    t = n / FPS
    name, a, b = next(s for s in SH if s[1] <= t < s[2]) if t < DUR else SH[-1]
    lt = t - a
    i = int(lt * FPS)
    o = Ov()
    if name == "s1":
        img = seq("s1_neutral", i)
        fr = fit(img, W, H) if img is not None else np.zeros((H, W, 3), np.float32)
        gy = (1 - np.clip(np.arange(H, dtype=np.float32) / (H * 0.35), 0, 1))[:, None, None]
        fr = fr * (1 - 0.45 * gy)
        o.text((70, 70), "One 4BHK in Mumbai.", F_H2, fade(lt, 0.8, 6.2))
        o.text((72, 124), "About 2,200 sq ft  ·  4 bedrooms  ·  4 bathrooms", F_CAP, fade(lt, 1.4, 6.2))
    elif name in ("s2", "s3", "s5", "s6"):
        L, Rr = seq(f"{name}_vrf", i), seq(f"{name}_avitor", i)
        if name == "s6" and L is not None:
            L = heat_plume(L, t, at(tr6["vrf"], i + 1, "fan"), L.shape[1] / 640)
        fr = cards(L, Rr)
        card_labels(o, a if name == "s2" else a - 1, t)
        if name == "s2":
            caption2(o, lt, 1.5, 8.2, "Same flat. Same service ledge.", "One outdoor unit each.")
        elif name == "s3":
            caption2(o, lt, 1.2, 7.0, "Gas pipes into every room", "Only water inside")
            caption2(o, lt, 7.0, 14.2, "A geyser in all 4 bathrooms", "Hot water from the tank to all 4")
        elif name == "s5":
            o.pill((W // 2, M + 70), "7 AM. Four showers.", F_LBL, fade(lt, 0.3, 10.2))
            k = fade(lt, 0.8, 10.2)
            gl = sum(1 for g in range(4) if lt > 1.0 + g * 1.5)
            lv_l = 0.35 + 0.16 * gl
            lv_r = 0.30 + 0.06 * ease(lt / 3)
            for x0, lv, txt in ((CARD_X[0], lv_l, f"Power drawn now  ·  {gl} of 4 geysers on"), (CARD_X[1], lv_r, "Power drawn now  ·  water already hot")):
                o.d.rounded_rectangle((x0 + 30, H - M - 92, x0 + CW - 30, H - M - 30), radius=16, fill=(8, 14, 30, int(170 * k)))
                o.text((x0 + 50, H - M - 82), txt, F_SM, k)
                o.bar(x0 + 50, H - M - 52, CW - 100, lv, k, (255, 150, 90) if x0 == CARD_X[0] else (150, 215, 255))
        elif name == "s6":
            caption2(o, lt, 1.0, 10.2, "Your rooms' heat, blown out of the ledge", "The same heat goes into your hot water first")
        last[name] = fr
    elif name in ("h1", "h2"):
        base = last.get("s3" if name == "h1" else "s6")
        fr = (cv2.GaussianBlur(base, (0, 0), 18) * 0.35 + NAVY * 0.65) if base is not None else np.zeros((H, W, 3), np.float32) + NAVY
        k = fade(lt, 0.2, b - a + 0.1)
        if name == "h1":
            o.text((W // 2, H // 2 - 50), "No geysers.", F_BIG, k, anchor="ma")
            o.text((W // 2, H // 2 + 36), "AVITOR heats your water with the heat it takes out of your rooms.", F_CAP, k * 0.95, anchor="ma")
        else:
            o.text((W // 2, H // 2 - 50), "Up to 40% less power.*", F_BIG, k, anchor="ma")
            o.text((W // 2, H // 2 + 36), "Cooling and hot water from one machine, at the same time.", F_CAP, k * 0.95, anchor="ma")
            o.text((W // 2, H - 40), "*vs separate AC + geysers; depends on how much cooling and hot water you use together.", F_FOOT, k * 0.7, anchor="ma")
    elif name == "day":
        HF = 6 + 0.6 * 18
        h_r = 6 + 18 * min(1.0, lt / 10.5)
        h_l = min(h_r, HF)
        frz = ease((h_r - HF) / 0.9) if h_r > HF else 0.0
        L, Rr = hour_frame("vrf", h_l), hour_frame("avitor", h_r)
        fr = cards(L, Rr, grey_left=frz)
        card_labels(o, a - 1, t)
        o.pill((W // 2, M + 70), "Same power for one day", F_LBL, fade(lt, 0.2, 12.2))
        for x0, hh, lv, col in ((CARD_X[0], h_l, max(0, 1 - (h_l - 6) / (HF - 6)), (255, 150, 90)),
                                (CARD_X[1], h_r, max(0, 1 - (h_r - 6) / 18), (150, 215, 255))):
            o.d.rounded_rectangle((x0 + 30, H - M - 100, x0 + CW - 30, H - M - 30), radius=16, fill=(8, 14, 30, 170))
            o.text((x0 + 50, H - M - 92), clock(hh) if hh < 24 else "12:00 AM", F_H2, 1.0)
            o.bar(x0 + 50, H - M - 44, CW - 100, lv, 1.0, col)
        o.text((CARD_X[0] + CW - 50, H - M - 84), "Out of power", F_CAP, ease((h_r - HF - 0.3) / 0.6), (255, 190, 160), anchor="ra")
        o.text((W // 2, H - 8), "*Illustration. Up to 40% less power vs separate AC + geysers; depends on use.", F_FOOT, fade(lt, 7.5, 12.2) * 0.75, anchor="md")
    else:  # s8
        img = seq("s8_avitor", i)
        fr = fit(img, W, H) if img is not None else np.zeros((H, W, 3), np.float32)
        k = fade(lt, 0.6, DUR - a + 1)
        gx = (1 - np.clip(np.arange(W, dtype=np.float32) / (W * 0.55), 0, 1))[None, :, None]
        fr = fr * (1 - 0.6 * gx * k)
        o.text((70, 70), "AVITOR", F_BIG, k)
        o.text((72, 150), "Up to 40% less power.  No geysers.", F_H2, fade(lt, 1.4, DUR - a + 1))
        o.text((72, 204), "Cools your home. Heats your water.", F_CAP, fade(lt, 2.2, DUR - a + 1))
    fr = o.comp(fr)
    fr = fr * ease(t / 0.6) * (1 - ease((t - (DUR - 0.6)) / 0.6))
    fr += rng.standard_normal((H, W, 1)).astype(np.float32) * 0.005
    proc.stdin.write(np.clip(fr * 255 + 0.5, 0, 255).astype(np.uint8).tobytes())
    if n % 150 == 0:
        print("frame", n, "/", N, flush=True)
proc.stdin.close()
proc.wait()
print("done", OUT)
