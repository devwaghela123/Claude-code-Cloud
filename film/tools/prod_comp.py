"""Film 01 production test: composite rendered frames + AOVs into the sampler MP4 (720p30).

  python prod_comp.py <frames_dir> <anchors.json> <out.mp4> [sheet.jpg]

Works from what the renders wrote into every pixel (film/scenes/film01_prod.py): pu = distance from the machine along
the pipe network, pk = hot / gas / cold coverage, pd = flow direction, fx = heater / tank / air masks, id = geyser index.
So pipes draw themselves out of the machine, water pulses travel the right way (out on supply, back on return), the
tank fills with heat and geysers light up, all without rendering extra frames. Stills get a slow camera drift from
their oversized frame; missing frames fall back to holding the last one (the budget guard may stop a clip early).
Env FFMPEG overrides the encoder binary.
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

W, H, FPS = 1280, 720, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "brand", "fonts")
LOGO = os.path.join(HERE, "..", "brand", "avitor_lockup_black.png")
HOT, GAS, COLD = np.array([1.0, 0.42, 0.08]), np.array([0.66, 0.40, 1.0]), np.array([0.12, 0.52, 1.0])
HEAT_RED = np.array([1.0, 0.16, 0.05])
FR, ANC = None, {}
_cache = {}


def font(size, weight=600):
    key = (size, weight)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join(FONTS, f"Figtree-{weight}.ttf"), size)
    return _cache[key]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def smooth(a, b, x):
    return np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


# ---------------------------------------------------------------- frames
def tags(prefix):
    return sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(FR, prefix + "_[0-9][0-9][0-9].png")))


def load(tag):
    if tag in _cache:
        return _cache[tag]
    png = os.path.join(FR, tag + ".png")
    if not os.path.exists(png):
        return None
    img = cv2.cvtColor(cv2.imread(png, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    a = np.load(os.path.join(FR, tag + ".npz"))
    h, w = img.shape[:2]
    def fit(x):
        x = x.astype(np.float32)
        if x.ndim == 2:
            x = x[..., None]
        if x.shape[:2] != (h, w):
            x = cv2.resize(x, (w, h), interpolation=cv2.INTER_NEAREST)
            if x.ndim == 2:
                x = x[..., None]
        return x
    d = {"img": img, "pu": fit(a["pu"])[..., 0], "pk": fit(a["pk"]) / 255.0, "pd": fit(a["pd"])[..., 0] / 127.0,
         "fx": fit(a["fx"]) / 255.0, "id": fit(a["id"])[..., 0] / 20.0, "anc": ANC.get(tag, {})}
    if len(_cache) > 40:
        for k in [k for k in _cache if not isinstance(k, tuple)][:20]:
            _cache.pop(k)
    _cache[tag] = d
    return d


def first(prefix):
    t = tags(prefix)
    return load(t[0]) if t else None


# ---------------------------------------------------------------- effects (on the native frame)
def pipes(d, t, k=0.85, front=None, nop=None, pulse=0.9, speed=1.1, lam=1.6, kinds=(1, 1, 1)):
    """Colour the pipes, optionally drawing them in from the machine (front = metres revealed) over a no-pipe plate."""
    img = d["img"]
    pk = d["pk"] * np.array(kinds, np.float32)
    cov = np.clip(pk.sum(-1), 0, 1)
    covs = np.maximum(pk.sum(-1), 1e-4)
    u = d["pu"] / covs
    dirn = np.sign(d["pd"])
    col = (pk[..., 0:1] * HOT + pk[..., 1:2] * GAS + pk[..., 2:3] * COLD) / covs[..., None]
    if front is not None:
        m = cov * np.clip((front - u) / 0.5, 0, 1)
        base = img if nop is None else nop["img"] * (1 - m[..., None]) + img * m[..., None]
        edge = cov * np.exp(-((u - front) / 0.45) ** 2) * (u < front + 0.3)
    else:
        m, base, edge = cov, img, 0
    luma = img.mean(-1, keepdims=True)
    kk = k + (1 - k) * 0.45 * pk[..., 0] / covs if k < 0.6 else k      # black foam: hot needs more push to read orange
    out = base * (1 - (kk * m)[..., None]) + col * (kk * m)[..., None] * (0.55 + 0.6 * luma)
    add = col * (edge[..., None] * 1.1 if front is not None else 0)
    if pulse:
        ph = np.mod((u - dirn * speed * t) / lam, 1.0)
        p = smooth(0.78, 0.95, ph) * (1 - smooth(0.95, 1.0, ph))
        add = add + col * (p * m)[..., None] * pulse
    return out, add


def bloom(add, sigma):
    if np.isscalar(add):
        return 0
    return add + 0.8 * cv2.GaussianBlur(add.astype(np.float32), (0, 0), sigma)


def geysers(d, t, ons, strength=0.55):
    ids = d["id"]
    add = np.zeros_like(d["img"])
    for i, t_on in enumerate(ons, start=1):
        a = ease((t - t_on) / 0.35)
        if a <= 0:
            continue
        m = np.clip(1 - np.abs(ids - i) * 2.5, 0, 1) * (ids > 0.5)
        add += HEAT_RED * (m * a * strength)[..., None]
    return add


def tank_fill(d, level):
    m = d["fx"][..., 1]
    ys = np.where(m.max(1) > 0.5)[0]
    if not len(ys) or level <= 0:
        return 0
    y0, y1 = ys.min(), ys.max()
    yy = np.arange(m.shape[0], dtype=np.float32)[:, None]
    fill = smooth(y1 - level * (y1 - y0) - 6, y1 - level * (y1 - y0) + 6, yy)
    return HOT * (m * fill * 0.42)[..., None]


def noise_field(h, w, t, scale, seed=0):
    rng = np.random.default_rng(seed)
    base = rng.random((h // scale + 3, w // scale + 3)).astype(np.float32)
    base = cv2.resize(base, (w + 3 * scale, h + 3 * scale), interpolation=cv2.INTER_CUBIC)
    oy = int(t * 40) % (2 * scale)
    return base[oy:oy + h, :w]


def shimmer(img, cx, cy, t, w, h, strength=4.0, haze=0.06):
    """Hot-air shimmer in a box above (cx, cy)."""
    H_, W_ = img.shape[:2]
    x0, x1 = int(max(cx - w / 2, 0)), int(min(cx + w / 2, W_))
    y0, y1 = int(max(cy - h, 0)), int(min(cy + 0.05 * h, H_))
    if x1 <= x0 or y1 <= y0:
        return img
    sub = img[y0:y1, x0:x1]
    hh, ww = sub.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    n = noise_field(hh, ww, t * 2.0, 18, 1) - 0.5
    rise = (1 - yy / hh)
    dx = n * strength * (0.4 + rise)
    dy = (noise_field(hh, ww, t * 2.0 + 3, 22, 2) - 0.5) * strength * 0.6
    mx = np.exp(-((xx - ww / 2) / (ww * 0.38)) ** 2) * smooth(0, 0.25, 1 - yy / hh) * smooth(0, 0.3, yy / hh)
    warped = cv2.remap(sub, xx + dx * mx, yy + dy * mx, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    warped = warped + np.array([0.10, 0.04, 0.0], np.float32) * (mx * haze * 10)[..., None] * 0.1
    out = img.copy()
    out[y0:y1, x0:x1] = warped
    return out


def wisps(img, cx, cy, t, w, h, color, alpha, direction=-1, seed=4):
    """Soft moving wisps (steam rising, cool air falling) in a box below (cx, cy)."""
    H_, W_ = img.shape[:2]
    x0, x1 = int(max(cx - w / 2, 0)), int(min(cx + w / 2, W_))
    y0, y1 = int(max(cy, 0)), int(min(cy + h, H_))
    if x1 <= x0 or y1 <= y0:
        return img
    hh, ww = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    n = noise_field(hh, ww, -direction * t * 1.5, 26, seed)
    n2 = noise_field(hh, ww, -direction * t * 0.9 + 7, 46, seed + 1)
    shape = np.exp(-((xx - ww / 2) / (ww * (0.18 + 0.25 * yy / hh))) ** 2) * smooth(0, 0.15, yy / hh) * (1 - smooth(0.6, 1, yy / hh))
    a = np.clip((n * 0.6 + n2 * 0.6 - 0.45), 0, 1) * shape * alpha
    out = img.copy()
    out[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a[..., None]) + np.array(color, np.float32) * a[..., None]
    return out


# ---------------------------------------------------------------- framing, type
def frame_view(img, z, focus=(0.5, 0.5)):
    """Crop a zoom window (z = 1: whole native frame) and resize to the output."""
    h, w = img.shape[:2]
    cw, ch = w / z, h / z
    cx = min(max(focus[0] * w, cw / 2), w - cw / 2)
    cy = min(max(focus[1] * h, ch / 2), h - ch / 2)
    M = np.float32([[W / cw, 0, -(cx - cw / 2) * W / cw], [0, H / ch, -(cy - ch / 2) * H / ch]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if cw > W else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out, (cx - cw / 2, cy - ch / 2, cw / W)


def to_out(view, d, name):
    """Anchor (normalised native coords) -> output pixel coords for the current view."""
    a = d["anc"].get(name) if d else None
    if not a or a[2] <= 0:
        return None
    h, w = d["img"].shape[:2]
    x0, y0, s = view
    return ((a[0] * w - x0) / s, (a[1] * h - y0) / s)


def native(d, name):
    a = d["anc"].get(name)
    if not a:
        return None
    h, w = d["img"].shape[:2]
    return a[0] * w, a[1] * h


class Type:
    def __init__(self, frame):
        self.im = Image.fromarray((np.clip(frame, 0, 1) * 255).astype(np.uint8))
        self.dr = ImageDraw.Draw(self.im, "RGBA")

    def text(self, xy, s, size, alpha=1.0, weight=600, color=(255, 255, 255), anchor="la", shadow=True):
        if alpha <= 0:
            return
        f = font(size, weight)
        a = int(255 * min(alpha, 1))
        if shadow:
            for o in ((0, 2), (1, 2), (0, 3)):
                self.dr.text((xy[0] + o[0], xy[1] + o[1]), s, font=f, fill=(0, 0, 0, int(a * 0.35)), anchor=anchor)
        self.dr.text(xy, s, font=f, fill=(*color, a), anchor=anchor)

    def label(self, p, s, alpha, dx=60, dy=-50, size=24):
        if p is None or alpha <= 0:
            return
        a = int(255 * min(alpha, 1))
        x, y = p
        if not (12 < x < W - 12 and 12 < y < H - 12):
            return
        tx, ty = min(max(x + dx, 40), W - 40), min(max(y + dy, 40), H - 40)
        self.dr.ellipse((x - 5, y - 5, x + 5, y + 5), outline=(255, 255, 255, a), width=2)
        self.dr.line((x + (4 if dx > 0 else -4), y + (dy / abs(dy) * 4 if dy else 0), tx, ty), fill=(255, 255, 255, a), width=2)
        self.text((tx + (8 if dx > 0 else -8), ty), s, size, alpha, 500, anchor="lm" if dx > 0 else "rm")

    def out(self):
        return np.asarray(self.im).astype(np.float32) / 255.0


def fade(t, t0, t1=None, T=None, d=0.4):
    a = ease((t - t0) / d)
    if t1 is not None:
        a *= 1 - ease((t - t1) / d)
    return a


def vignette(img, k=0.18):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = ((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) * 2
    return img * (1 - k * r)[..., None]


def card(t, T, lines, bg=(0.035, 0.035, 0.04), fg=(255, 255, 255), behind=None, foot=None):
    if behind is not None:
        base = behind * 0.25 + np.array(bg, np.float32) * 0.75
    else:
        base = np.ones((H, W, 3), np.float32) * np.array(bg, np.float32)
    ty = Type(base)
    a = fade(t, 0.15, T - 0.45)
    y = H / 2 - (len(lines) - 1) * 40
    for s, size in lines:
        ty.text((W / 2, y), s, size, a, 600, fg, anchor="mm", shadow=False)
        y += size * 1.25
    if foot:
        ty.text((W / 2, H - 70), foot, 19, a * 0.85, 400, fg, anchor="mm", shadow=False)
    return ty.out()


# ---------------------------------------------------------------- scenes of the sampler
def still(prefix, t, T, z0=1.0, z1=1.08, focus=(0.5, 0.5)):
    d = first(prefix)
    return d, ease(t / T) * (z1 - z0) + z0, focus


def clip_frame(prefix, t, T):
    ts = tags(prefix)
    if not ts:
        return None, 1.0
    i = int(t * FPS)
    if i < len(ts):
        return load(ts[i]), 1.0
    over = (i - len(ts) + 1) / FPS
    return load(ts[-1]), 1.0 + 0.012 * over


def s01_mumbai(t, T):
    d, z, f = still("p1_tower_avitor", t, T, 1.0, 1.10, (0.5, 0.45))
    v, view = frame_view(d["img"], z, f)
    ty = Type(vignette(v))
    ty.text((84, H - 190), "Cool rooms.", 54, fade(t, 0.9))
    ty.text((84, H - 120), "Hot water.", 54, fade(t, 1.9))
    return ty.out()


def s02_usual(t, T):
    d, nop = first("p2_plan_vrf"), first("p2_plan_vrf_np")
    if d is None:
        return np.zeros((H, W, 3), np.float32)
    img, add = pipes(d, t, k=0.8, front=max(0, (t - 0.4) * 11.0), nop=nop, pulse=0.0)
    add = (add if not np.isscalar(add) else 0) + geysers(d, t, [2.2, 2.55, 2.9, 3.25])
    img = np.clip(img + bloom(add, 4), 0, 1)
    z = 1.0 + 0.06 * ease(t / T)
    v, view = frame_view(img, z, (0.55, 0.5))
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "bundle"), "gas pipes", fade(t, 1.2), dx=-70, dy=-60)
    ty.label(to_out(view, d, "geyser0"), "geyser", fade(t, 2.4), dx=70, dy=-55)
    ty.text((84, 70), "The usual way", 30, fade(t, 0.2), 500)
    ty.text((84, H - 90), "1 outdoor unit  ·  4 geysers", 34, fade(t, 3.4))
    return ty.out()


def s03_heat(t, T):
    d = first("p3_corner_vrf")
    img = d["img"]
    p = native(d, "fan_top")
    if p:
        h, w = img.shape[:2]
        img = shimmer(img, p[0], p[1], t, 0.26 * w, 0.42 * h, strength=5.0 * w / 1472)
    z = 1.0 + 0.05 * ease(t / T)
    v, view = frame_view(img, z, (0.6, 0.45))
    ty = Type(vignette(v))
    ty.text((84, H - 100), "Every AC throws its heat outside.", 44, fade(t, 0.6))
    return ty.out()


def s04_turn(t, T):
    a, b = first("p3_corner_vrf"), first("p3_corner_avitor")
    wipe = ease((t - 0.5) / 0.9)
    h, w = b["img"].shape[:2]
    xx = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
    m = smooth(wipe - 0.06, wipe + 0.06, 1 - xx) if wipe < 1 else np.ones_like(xx)
    A = a["img"]
    p = native(a, "fan_top")
    if p:
        A = shimmer(A, p[0], p[1], t + 3.0, 0.26 * w, 0.42 * h, strength=5.0 * w / 1472)
    B = np.clip(b["img"] + tank_fill(b, ease((t - 1.5) / 1.6)), 0, 1)
    img = A * (1 - m) + B * m
    z = 1.05 + 0.04 * ease(t / T)
    v, view = frame_view(img, z, (0.6, 0.45))
    ty = Type(vignette(v))
    ty.text((84, H - 100), "AVITOR keeps it.", 54, fade(t, 1.7))
    return ty.out()


def s05_nogeysers(t, T):
    if t > 2.0:
        return card(t - 2.0, T - 2.0, [("No geysers.", 96)])
    a, b = first("p4_bath_vrf"), first("p4_bath_avitor")
    wipe = ease((t - 0.5) / 0.8)
    h, w = b["img"].shape[:2]
    xx = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
    m = smooth(wipe - 0.06, wipe + 0.06, 1 - xx)
    A = np.clip(a["img"] + bloom(geysers(a, t, [0.0]), 5), 0, 1)
    B = b["img"]
    p = native(b, "head")
    if p:
        B = wisps(B, p[0], p[1] + 0.05 * h, t, 0.22 * w, 0.55 * h, (0.95, 0.95, 0.95), 0.22, direction=-1)
    img = A * (1 - m) + B * m
    v, view = frame_view(img, 1.03 + 0.03 * ease(t / 2.0), (0.5, 0.5))
    return vignette(v)


def s06_ports(t, T):
    d, zz = clip_frame("m5_ports_avitor", t, T)
    img, add = pipes(d, t, k=0.35, pulse=0.8, speed=0.6, lam=0.9)
    img = np.clip(img + bloom(add, 3), 0, 1)
    v, view = frame_view(img, zz, (0.5, 0.5))
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "av.chw_out"), "cold water, to the rooms", fade(t, 0.5), dx=-90, dy=-120)
    ty.label(to_out(view, d, "tk.hw_S"), "hot water, to the taps", fade(t, 1.3), dx=110, dy=90)
    ty.text((84, H - 90), "Only water goes into your home.", 36, fade(t, 2.2))
    return ty.out()


def s07_through(t, T):
    d, nop = first("p2_plan_avitor"), first("p2_plan_avitor_np")
    front = max(0, (t - 0.3) * 10.5)
    img, add = pipes(d, t, k=0.85, front=front, nop=nop, pulse=0.9 * ease((t - 3.2) / 0.6))
    img = np.clip(img + bloom(add, 4), 0, 1)
    v, view = frame_view(img, 1.0 + 0.06 * ease(t / T), (0.55, 0.5))
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "bed3.S"), "cold water", fade(t, 1.6), dx=-60, dy=-60)
    ty.label(to_out(view, d, "mbath.hw_S"), "hot water", fade(t, 2.0), dx=60, dy=60)
    ty.text((84, H - 90), "No gas work inside your home.", 38, fade(t, 3.6))
    return ty.out()


def s08_ceiling(t, T):
    d, zz = clip_frame("m6_plenum_avitor", t, T)
    img, add = pipes(d, t, k=0.3, pulse=0.9, speed=1.0, lam=1.4)
    img = np.clip(img + bloom(add, 3), 0, 1)
    v, view = frame_view(img, zz, (0.5, 0.5))
    ty = Type(vignette(v, 0.25))
    ty.text((84, H - 90), "Just water pipes, tested with water.", 36, fade(t, 0.6))
    return ty.out()


def s09_room(t, T):
    d = first("p7_bed_avitor")
    img = d["img"]
    p = native(d, "slot")
    if p:
        h, w = img.shape[:2]
        img = wisps(img, p[0], p[1], t, 0.30 * w, 0.40 * h, (0.80, 0.90, 1.0), 0.12, direction=1, seed=9)
    v, view = frame_view(img, 1.0 + 0.07 * ease(t / T), (0.45, 0.4))
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "slot"), "Air at 16 °C", fade(t, 0.8), dx=80, dy=40, size=30)
    return ty.out()


def s10_shower(t, T):
    d = first("p4_bath_avitor")
    img = d["img"]
    p = native(d, "head")
    h, w = img.shape[:2]
    if p:
        img = wisps(img, p[0], p[1] + 0.05 * h, t + 2, 0.22 * w, 0.55 * h, (0.95, 0.95, 0.95), 0.26, direction=-1)
    v, view = frame_view(img, 1.04 + 0.05 * ease(t / T), (0.55, 0.45))
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "head"), "Water up to 55 °C", fade(t, 0.6), dx=90, dy=-30, size=30)
    return ty.out()


def s11_power(t, T):
    d = first("p1_tower_avitor")
    v, _ = frame_view(d["img"] * np.array([0.55, 0.62, 0.85], np.float32), 1.12, (0.5, 0.45))
    return card(t, T, [("Up to 40% less power.*", 72)], behind=v,
                foot="*Compared with a separate AC and geysers. Savings depend on how much cooling and hot water you use together.")


def s12_bigger(t, T):
    d = first("p9_roof_commercial")
    img, add = pipes(d, t, k=0.3, pulse=0.7, speed=0.6, lam=1.0)
    img = np.clip(img + bloom(add, 3), 0, 1)
    v, view = frame_view(img, 1.0 + 0.07 * ease(t / T), (0.5, 0.55))
    ty = Type(vignette(v))
    ty.text((84, H - 100), "Offices. Restaurants. Hotels.", 46, fade(t, 0.5))
    return ty.out()


def s13_close(t, T):
    if t < 2.2:
        d, zz = clip_frame("m10_hero_avitor", t, 2.2)
        v, _ = frame_view(d["img"], zz, (0.5, 0.5))
        return vignette(v)
    t2 = t - 2.2
    base = np.ones((H, W, 3), np.float32) * np.array([0.95, 0.945, 0.93], np.float32)
    a = fade(t2, 0.1)
    lg = Image.open(LOGO).convert("RGBA")
    s = 420 / lg.width
    lg = lg.resize((420, int(lg.height * s)), Image.LANCZOS)
    im = Image.fromarray((base * 255).astype(np.uint8)).convert("RGBA")
    la = Image.new("RGBA", im.size, (0, 0, 0, 0))
    la.paste(lg, ((W - lg.width) // 2, 150))
    la.putalpha(Image.eval(la.getchannel("A"), lambda v: int(v * a)))
    im = Image.alpha_composite(im, la).convert("RGB")
    ty = Type(np.asarray(im).astype(np.float32) / 255.0)
    dark = (28, 28, 30)
    ty.text((W / 2, 430), "Cool rooms. Hot water. One machine.", 40, fade(t2, 0.5), 600, dark, "mm", False)
    ty.text((W / 2, 500), "Jivo Smart Climtech", 24, fade(t2, 0.9), 500, (70, 70, 74), "mm", False)
    ty.text((W / 2, 640), "3-year comprehensive warranty on the outdoor unit.", 18, fade(t2, 1.1), 400, (90, 90, 94), "mm", False)
    return ty.out()


TIMELINE = [(4.0, s01_mumbai), (5.0, s02_usual), (3.4, s03_heat), (3.6, s04_turn), (4.6, s05_nogeysers),
            (3.6, s06_ports), (5.6, s07_through), (3.2, s08_ceiling), (3.4, s09_room), (3.0, s10_shower),
            (4.6, s11_power), (3.4, s12_bigger), (5.6, s13_close)]


def fit_clips():
    """A clip scene lasts as long as its frames (plus a short settle), never a frozen second and a half."""
    for i, (T, fn) in enumerate(TIMELINE):
        pre = {s06_ports: "m5_ports_avitor", s08_ceiling: "m6_plenum_avitor"}.get(fn)
        if pre:
            n = len(tags(pre))
            if n:
                TIMELINE[i] = (min(T, max(2.0, n / FPS + 0.35)), fn)


def main():
    global FR, ANC
    FR, anc, out = sys.argv[1], sys.argv[2], sys.argv[3]
    sheet = sys.argv[4] if len(sys.argv) > 4 else None
    ANC = {}
    for j in glob.glob(os.path.join(FR, "*.json")):
        try:
            ANC[os.path.basename(j)[:-5]] = json.load(open(j))
        except ValueError:
            pass
    if os.path.exists(anc):
        ANC.update(json.load(open(anc)))
    fit_clips()
    ff = os.environ.get("FFMPEG", "ffmpeg")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    thumbs, total, prev = [], 0, None
    for T, fn in TIMELINE:
        n = int(round(T * FPS))
        for i in range(n):
            t = i / FPS
            try:
                fr = fn(t, T)
            except Exception as e:                 # a missing render never kills the whole film
                print(f"{fn.__name__} t={t:.2f}: {e!r}", flush=True)
                fr = prev if prev is not None else np.zeros((H, W, 3), np.float32)
            if i < 6 and prev is not None and fn is not TIMELINE[0][1]:
                fr = prev * (1 - (i + 1) / 7) + fr * ((i + 1) / 7)     # 0.2 s dissolve between scenes
            img = (np.clip(fr, 0, 1) * 255).astype(np.uint8)
            p.stdin.write(img.tobytes())
            if i == int(n * 0.7):
                thumbs.append((fn.__name__, img))
        prev = fr
        total += T
        print(f"{fn.__name__}: {T:.1f} s", flush=True)
    p.stdin.close()
    p.wait()
    print(f"DONE {out} {total:.1f} s")
    if sheet:
        tw = 426
        th = int(tw * H / W)
        cols = 3
        rows = math.ceil(len(thumbs) / cols)
        S = Image.new("RGB", (cols * tw, rows * th), (12, 12, 12))
        for k, (name, im) in enumerate(thumbs):
            S.paste(Image.fromarray(im).resize((tw, th), Image.LANCZOS), ((k % cols) * tw, (k // cols) * th))
        S.save(sheet, quality=88)


if __name__ == "__main__":
    main()
