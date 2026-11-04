"""Film 01 final cut (script v7, docs/films/01_final_script.md): picture from rendered frames + passes, Lily's voice,
generated sound, one MP4.

  python film01_cut.py <frames_dir> <vo_dir|-> <out.mp4> [sheet.jpg]

Scene lengths follow the voice: each scene lasts its planned time or its line plus a breath, whichever is longer.
Without a voice dir (no ElevenLabs key yet) the timing uses estimated line lengths and the film has sound but no voice.
"""
import glob
import json
import math
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prod_comp as P          # noqa: E402
import prod_sound as SND       # noqa: E402
from film01_vo import LINES    # noqa: E402
from prod_comp import (W, H, FPS, ease, smooth, fade, frame_view, to_out, native, Type, vignette, bloom,  # noqa: E402
                       geysers, tank_fill, shimmer, wisps, HOT, GAS, COLD)

BLUE = (0, 118, 255)
LOGO = os.path.join(HERE, "..", "brand", "avitor_lockup_black.png")


# ---------------------------------------------------------------- grade and focus
def grade(img):
    """Darker, contrasty, highlights rolled off: things separate instead of blending into white."""
    x = img.astype(np.float32)
    knee = 0.70
    hi = x > knee
    x = np.where(hi, knee + (1 - knee) * (1 - np.exp(-(x - knee) / (1 - knee) * 1.4)) / 1.0, x)
    x = 0.40 + (x - 0.40) * 1.12
    l = (x * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True)
    x = l + (x - l) * 1.10
    x = x + np.array([0.018, 0.004, -0.016], np.float32) * (l - 0.35)
    return np.clip(x, 0, 1)


def pipes(d, t, k=0.85, front=None, nop=None, pulse=0.9, speed=1.1, lam=1.6, dim=0.0, base=None):
    """prod_comp.pipes on the graded frame, plus 'dim': the house falls back so the pipes carry the frame."""
    img = grade(d["img"]) if base is None else base
    pk = d["pk"]
    cov = np.clip(pk.sum(-1), 0, 1)
    covs = np.maximum(pk.sum(-1), 1e-4)
    u = d["pu"] / covs
    dirn = np.sign(d["pd"])
    col = (pk[..., 0:1] * HOT + pk[..., 1:2] * GAS + pk[..., 2:3] * COLD) / covs[..., None]
    if front is not None:
        m = cov * np.clip((front - u) / 0.5, 0, 1)
        if nop is not None:
            img = grade(nop["img"]) * (1 - m[..., None]) + img * m[..., None]
        edge = cov * np.exp(-((u - front) / 0.45) ** 2) * (u < front + 0.3)
    else:
        m, edge = cov, None
    if dim > 0:
        l = img.mean(-1, keepdims=True)
        faded = (img * 0.55 + l * 0.45) * 0.52
        img = img * (1 - dim) + faded * dim
    kk = k + (1 - k) * 0.45 * pk[..., 0] / covs if k < 0.6 else np.full_like(cov, k)
    luma = img.mean(-1, keepdims=True)
    out = img * (1 - (kk * m)[..., None]) + col * (kk * m)[..., None] * (0.62 + 0.55 * luma)
    add = np.zeros_like(out)
    if edge is not None:
        add += col * edge[..., None] * 1.1
    if pulse:
        ph = np.mod((u - dirn * speed * t) / lam, 1.0)
        p = smooth(0.78, 0.95, ph) * (1 - smooth(0.95, 1.0, ph))
        add += col * (p * m)[..., None] * pulse
    return out, add


def flares(img, pts, t, starts, color=GAS, size=14):
    """Brazed joints flare one by one (violet glints at projected joint positions)."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    add = np.zeros_like(img)
    for p, t0 in zip(pts, starts):
        if p is None:
            continue
        a = math.exp(-((t - t0 - 0.35) / 0.45) ** 2) + 0.35 * ease((t - t0) / 0.4)
        if a < 0.02:
            continue
        r2 = (xx - p[0]) ** 2 + (yy - p[1]) ** 2
        add += np.array(color, np.float32) * (np.exp(-r2 / (2 * size ** 2)) * a * 1.4)[..., None]
    return img + add


def drains_glow(d, img, a):
    m = d.get("dr")
    if m is None or a <= 0:
        return img
    glow = np.array([0.75, 0.92, 1.0], np.float32) * (m * a * 0.85)[..., None]
    return np.clip(img * (1 - (m * a * 0.4)[..., None]) + bloom(glow, 4), 0, 1)


def load(tag):
    d = P.load(tag)
    if d is not None and "dr" not in d:
        a = np.load(os.path.join(P.FR, tag + ".npz"))
        d["dr"] = cv2.resize(a["dr"].astype(np.float32), (d["img"].shape[1], d["img"].shape[0]),
                             interpolation=cv2.INTER_NEAREST) / 255.0 if "dr" in a else None
    return d


def first(prefix):
    t = P.tags(prefix)
    return load(t[0]) if t else None


def clip(prefix, t):
    ts = P.tags(prefix)
    if not ts:
        return None, 1.0
    i = int(t * FPS)
    if i < len(ts):
        return load(ts[i]), 1.0
    return load(ts[-1]), 1.0 + 0.012 * (i - len(ts) + 1) / FPS


def nframes(prefix):
    return len(P.tags(prefix))


def big(ty, s, t0, t, y=None, size=50, t1=None):
    ty.text((84, y if y else H - 104), s, size, fade(t, t0, t1), 600)


def pts_of(d, view, names):
    return [to_out(view, d, n) for n in names]


# ---------------------------------------------------------------- scenes (t: seconds into the scene, T: its length, V: line length)
def s01_mumbai(t, T, V):
    d, z = clip("m1_tower_avitor", t)
    v, _ = frame_view(grade(d["img"]), z)
    ty = Type(vignette(v, 0.28))
    big(ty, "Cool rooms.", 0.5 + 0.60 * V, t, H - 176, 56)
    big(ty, "Hot water.", 0.5 + 0.82 * V, t, H - 106, 56)
    return ty.out()


def s02_paytwice(t, T, V):
    split = max(4.2, 0.45 * V + 0.6)
    if t < split:
        d = first("p3_corner_vrf")
        img = grade(d["img"])
        p = native(d, "fan_top")
        if p:
            h, w = img.shape[:2]
            img = shimmer(img, p[0], p[1], t, 0.28 * w, 0.46 * h, strength=6.0 * w / 1408)
        v, view = frame_view(img, 1.04 + 0.05 * ease(t / split), (0.62, 0.42))
        ty = Type(vignette(v))
        ty.label(to_out(view, d, "fan_top"), "outdoor unit", fade(t, 0.8), dx=-90, dy=-40)
        big(ty, "Heat thrown away.", 1.2, t)
        return ty.out()
    t2 = t - split
    d = first("p2_plan_vrf")
    img, add = pipes(d, t2, k=0.85, pulse=0.0, dim=0.35)
    add = add + geysers(d, t2, [0.5, 0.85, 1.2, 1.55], 0.7)
    img = np.clip(img + bloom(add, 5), 0, 1)
    v, view = frame_view(img, 1.02 + 0.05 * ease(t2 / (T - split)), (0.55, 0.5))
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "geyser0"), "geyser", fade(t2, 1.0), dx=80, dy=-55)
    big(ty, "Heat made again.", 0.4, t2, H - 170, 50)
    ty.text((84, H - 96), "4 geysers  ·  8 kW", 32, fade(t2, 1.9), 500)
    return ty.out()


def s03_gas(t, T, V):
    split = min(nframes("m6_plenum_v_vrf") / FPS, 0.5 * T) if nframes("m6_plenum_v_vrf") else 0
    if t < split:
        d, z = clip("m6_plenum_v_vrf", t)
        img, add = pipes(d, t, k=0.55, pulse=0.6, speed=0.8, lam=1.3)
        v, view = frame_view(np.clip(img + bloom(add, 3), 0, 1), z)
        names = [k for k in sorted(d["anc"]) if k.startswith("joint")][:6]
        pts = pts_of(d, view, names)
        v = flares(v, pts, t, [0.6 + 0.35 * i for i in range(len(pts))])
        ty = Type(vignette(np.clip(v, 0, 1), 0.3))
        if pts and pts[0]:
            ty.label(pts[0], "brazed joints", fade(t, 1.1), dx=90, dy=60)
        big(ty, "Gas in every ceiling.", 1.6, t)
        return ty.out()
    t2 = t - split
    d = first("p2_plan_vrf")
    img, add = pipes(d, t2, k=0.9, pulse=0.8, speed=1.0, dim=0.55)
    z = 1.08 + 0.18 * ease(t2 / max(T - split, 1))
    v, view = frame_view(np.clip(img + bloom(add, 4), 0, 1), z, (0.55, 0.42))
    names = [k for k in sorted(d["anc"]) if k.startswith("joint")]
    v = flares(v, pts_of(d, view, names), t2, [0.3 + 0.18 * i for i in range(len(names))], size=10)
    ty = Type(vignette(np.clip(v, 0, 1)))
    big(ty, "Gas in every ceiling.", 0.0 if split else 1.0, t2)
    return ty.out()


def s04_turn(t, T, V):
    a, b = first("p3_corner_vrf"), first("p3_corner_avitor")
    wipe = ease((t - 0.4) / 0.9)
    h, w = b["img"].shape[:2]
    xx = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
    m = smooth(wipe - 0.06, wipe + 0.06, 1 - xx) if wipe < 1 else np.ones_like(xx)
    A = grade(a["img"])
    p = native(a, "fan_top")
    if p:
        A = shimmer(A, p[0], p[1], t + 5, 0.28 * w, 0.46 * h, strength=6.0 * w / 1408)
    B = np.clip(grade(b["img"]) + tank_fill(b, ease((t - 1.4) / 2.0)), 0, 1)
    v, view = frame_view(A * (1 - m) + B * m, 1.05 + 0.04 * ease(t / T), (0.6, 0.45))
    ty = Type(vignette(v))
    big(ty, "AVITOR stops you paying twice.", 1.6, t)
    return ty.out()


def s05_nogeysers(t, T, V):
    cut = 2.8
    if t >= cut:
        base = np.ones((H, W, 3), np.float32) * np.array([0.03, 0.03, 0.035], np.float32)
        ty = Type(base)
        a = fade(t - cut, 0.1)
        ty.text((W / 2, H / 2 - 20), "No geysers.", 104, a, 600, anchor="mm", shadow=False)
        ty.text((W / 2, H / 2 + 70), "Up to 570 L of hot water an hour  ·  5 TR", 28, fade(t - cut, 0.8), 400,
                (200, 200, 205), anchor="mm", shadow=False)
        return ty.out()
    a, b = first("p4_bath_vrf"), first("p4_bath_avitor")
    wipe = ease((t - 0.6) / 0.9)
    h, w = b["img"].shape[:2]
    xx = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
    m = smooth(wipe - 0.06, wipe + 0.06, 1 - xx)
    A = np.clip(grade(a["img"]) + bloom(geysers(a, t, [0.0], 0.7), 5), 0, 1)
    B = grade(b["img"])
    p = native(b, "head")
    if p:
        B = wisps(B, p[0], p[1] + 0.05 * h, t, 0.24 * w, 0.6 * h, (0.92, 0.92, 0.92), 0.26, direction=-1)
    v, _ = frame_view(A * (1 - m) + B * m, 1.03 + 0.03 * ease(t / cut))
    return vignette(v)


def s06_plumbing(t, T, V):
    d, z = clip("m5_ports_avitor", t)
    img, add = pipes(d, t, k=0.42, pulse=0.85, speed=0.55, lam=0.9)
    v, view = frame_view(np.clip(img + bloom(add, 3), 0, 1), z)
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "av.chw_out"), "cold water out, 7 °C", fade(t, 1.0), dx=-110, dy=-110)
    ty.label(to_out(view, d, "tk.hw_S"), "hot water, up to 55 °C", fade(t, 2.2), dx=110, dy=80)
    ty.label(to_out(view, d, "pumps"), "twin built-in pumps", fade(t, 3.4), dx=90, dy=90)
    big(ty, "Only water goes into your home.", max(5.0, 0.72 * V), t)
    return ty.out()


def s07_through(t, T, V):
    d, nop = first("p2_plan_avitor"), first("p2_plan_avitor_np")
    front = max(0, (t - 0.2) * 9.0)
    img, add = pipes(d, t, k=0.9, front=front, nop=nop, pulse=0.95 * ease((t - 3.0) / 0.6), dim=0.55 * ease(t / 1.2))
    v, view = frame_view(np.clip(img + bloom(add, 4), 0, 1), 1.0 + 0.06 * ease(t / T), (0.55, 0.5))
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "bed3.S"), "cold water", fade(t, 1.4), dx=-60, dy=-60)
    ty.label(to_out(view, d, "mbath.hw_S"), "hot water", fade(t, 1.9), dx=60, dy=60)
    big(ty, "To every room. To every bathroom.", 2.6, t)
    return ty.out()


def s08_ceiling(t, T, V):
    split = min(max(nframes("m6_plenum_avitor") / FPS, 3.0), 0.52 * T)
    if t < split:
        d, z = clip("m6_plenum_avitor", t)
        img, add = pipes(d, t, k=0.42, pulse=0.9, speed=1.0, lam=1.4)
        v, view = frame_view(np.clip(img + bloom(add, 3), 0, 1), z)
        ty = Type(vignette(v, 0.3))
        ty.label(to_out(view, d, "bundle"), "insulated", fade(t, 0.9), dx=-110, dy=70)
        big(ty, "Pressure-tested for 24 hours.", min(2.2, split - 1.4), t)
        return ty.out()
    t2 = t - split
    d = first("p8_cassette_avitor")
    img, add = pipes(d, t2, k=0.42, pulse=0.8, speed=0.6, lam=0.8)
    img = drains_glow(d, np.clip(img + bloom(add, 3), 0, 1), ease((t2 - 0.3) / 0.6))
    v, view = frame_view(img, 1.02 + 0.06 * ease(t2 / max(T - split, 1)), (0.55, 0.42))
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "drain"), "drain: every AC has one", fade(t2, 0.5), dx=-120, dy=90)
    ty.label(to_out(view, d, "chw"), "cold water in and out", fade(t2, 1.2), dx=110, dy=-60)
    big(ty, "A leak is a wet patch you can see.", max(2.0, T - split - 3.4), t2)
    return ty.out()


VALVE_TURN = (55 / FPS, 95 / FPS)


def s09_swap(t, T, V):
    d, z = clip("m9_valves_avitor", t)
    img, add = pipes(d, t, k=0.42, pulse=0.6 * (1 - ease((t - VALVE_TURN[0]) / 1.0)), speed=0.5, lam=0.9)
    v, view = frame_view(np.clip(img + bloom(add, 3), 0, 1), z)
    ty = Type(vignette(v))
    names = [k for k in ("valve_cold_S", "valve_hot_R") if k in d["anc"]]
    for i, nm in enumerate(names):
        ty.label(to_out(view, d, nm), "valves" if i == 0 else "", fade(t, 0.7), dx=-100, dy=-70 if i == 0 else 70)
    big(ty, "Swap the machine. Keep the pipes.", max(3.4, 0.62 * V), t)
    return ty.out()


def phone_ui(t):
    """The AVITOR app on a phone (generic UI, drawn here)."""
    pw, ph, r = 300, 610, 46
    im = Image.new("RGBA", (pw + 24, ph + 24), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((12, 18, pw + 12, ph + 18), r, fill=(0, 0, 0, 90))              # shadow
    dr.rounded_rectangle((6, 6, pw + 6, ph + 6), r, fill=(18, 18, 20, 255))               # body
    sx0, sy0, sx1, sy1 = 16, 16, pw - 4, ph - 4
    dr.rounded_rectangle((sx0, sy0, sx1, sy1), r - 10, fill=(14, 15, 18, 255))           # screen
    dr.rounded_rectangle((pw / 2 - 40, 26, pw / 2 + 52, 46), 10, fill=(0, 0, 0, 255))    # island
    F = P.font
    dr.text((sx0 + 22, 58), "7:42", font=F(15, 600), fill=(235, 235, 240))
    dr.text((sx0 + 22, 92), "AVITOR", font=F(26, 600), fill=(255, 255, 255))
    dr.text((sx0 + 22, 126), "Home  ·  Mumbai", font=F(15, 400), fill=(150, 150, 160))
    dr.rounded_rectangle((sx0 + 22, 156, sx0 + 170, 184), 14, fill=(28, 44, 34))
    dr.ellipse((sx0 + 34, 165, sx0 + 44, 175), fill=(64, 210, 110))
    dr.text((sx0 + 52, 161), "Running 24×7", font=F(15, 500), fill=(170, 235, 190))
    for i, (lab, val, sub, col) in enumerate((("Rooms", "24 °C", "cooling", (90, 160, 255)),
                                              ("Hot water", "52 °C", "tank ready", (255, 150, 80)))):
        x0 = sx0 + 22 + i * 132
        dr.rounded_rectangle((x0, 204, x0 + 122, 318), 18, fill=(28, 29, 34))
        dr.text((x0 + 14, 216), lab, font=F(14, 500), fill=(160, 160, 170))
        dr.text((x0 + 14, 244), val, font=F(30, 600), fill=col)
        dr.text((x0 + 14, 286), sub, font=F(13, 400), fill=(140, 140, 150))
    alert = ease((t - 2.6) / 0.5)
    if alert > 0:
        y0 = 340 + (1 - alert) * 40
        a = int(255 * alert)
        dr.rounded_rectangle((sx0 + 22, y0, sx1 - 22, y0 + 112), 18, fill=(52, 40, 18, a))
        dr.text((sx0 + 38, y0 + 14), "Safe mode", font=F(17, 600), fill=(255, 196, 90, a))
        dr.text((sx0 + 38, y0 + 42), "One part needs a check.", font=F(14, 400), fill=(230, 220, 200, a))
        dr.text((sx0 + 38, y0 + 62), "Cooling and hot water stay on.", font=F(14, 400), fill=(230, 220, 200, a))
    btn = ease((t - 3.2) / 0.4)
    if btn > 0:
        done = t > 4.9
        y0 = 474
        col = (40, 170, 90, int(255 * btn)) if done else (*BLUE, int(255 * btn))
        dr.rounded_rectangle((sx0 + 22, y0, sx1 - 22, y0 + 54), 27, fill=col)
        lab = "Service booked" if done else "Book service"
        f = F(18, 600)
        tw = dr.textlength(lab, font=f) + (26 if done else 0)
        x0t = (sx0 + sx1) / 2 - tw / 2
        dr.text((x0t, y0 + 15), lab, font=f, fill=(255, 255, 255, int(255 * btn)))
        if done:                                    # a drawn tick (the font has no check-mark glyph)
            cx = x0t + tw - 12
            dr.line((cx - 7, y0 + 28, cx - 2, y0 + 33, cx + 7, y0 + 21), fill=(255, 255, 255, int(255 * btn)), width=3)
        if done:
            dr.text((sx0 + 22, y0 + 66), "Tomorrow, 11:00", font=F(14, 500), fill=(160, 220, 180))
        tap = (t - 4.5) / 0.5
        if 0 < tap < 1:
            rr = 8 + 40 * tap
            cx, cy = (sx0 + sx1) / 2 + 40, y0 + 27
            dr.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255, int(200 * (1 - tap))), width=3)
    return im


def s10_phone(t, T, V):
    d = first("p7_bed_avitor")
    img = grade(d["img"])
    p = native(d, "slot")
    if p:
        h, w = img.shape[:2]
        img = wisps(img, p[0], p[1], t, 0.30 * w, 0.42 * h, (0.80, 0.90, 1.0), 0.16, direction=1, seed=9)
    v, view = frame_view(img, 1.0 + 0.06 * ease(t / T), (0.45, 0.4))
    up = ease((t - 1.8) / 0.8)
    v = v * (1 - 0.35 * up)
    ty = Type(vignette(v))
    ty.label(to_out(view, d, "slot"), "Air at 16 °C", fade(t, 0.4, 1.9), dx=80, dy=40, size=30)
    big(ty, "Safe mode, not breakdown.", 2.8, t, H - 170, 44, t1=T - 0.3)
    big(ty, "Service in one tap.", 5.0, t, H - 104, 44)
    out = ty.im.convert("RGBA")
    if up > 0:
        ph = phone_ui(t - 1.8)
        x = int(W * 0.66)
        y = int(H + 20 - (H + 20 - 48) * up)
        out.alpha_composite(ph, (x, y))
    return np.asarray(out.convert("RGB")).astype(np.float32) / 255.0


def s11_power(t, T, V):
    ts = P.tags("m1_tower_avitor")
    d = load(ts[-1]) if ts else None
    bg = grade(d["img"]) * np.array([0.45, 0.52, 0.78], np.float32) if d else np.zeros((H, W, 3), np.float32)
    v, _ = frame_view(bg, 1.08)
    base = v * 0.32 + np.array([0.02, 0.02, 0.03], np.float32) * 0.68
    ty = Type(base)
    a = fade(t, 0.2, T - 0.4)
    ty.text((W / 2, H / 2 - 30), "Up to 40% less power.*", 78, a, 600, anchor="mm", shadow=False)
    ty.text((W / 2, H / 2 + 52), "Every kW in returns over 7 kW of cooling and hot water.", 26, fade(t, 1.4, T - 0.4), 400,
            (205, 205, 212), anchor="mm", shadow=False)
    ty.text((W / 2, H - 58), "*Compared with separate cooling and water heating. Savings depend on how much cooling and hot "
            "water you use together.", 17, fade(t, 0.8, T - 0.4) * 0.9, 400, (170, 170, 178), anchor="mm", shadow=False)
    return ty.out()


def s12_bigger(t, T, V):
    d = first("p9_roof_commercial")
    img, add = pipes(d, t, k=0.42, pulse=0.7, speed=0.6, lam=1.0)
    v, _ = frame_view(np.clip(img + bloom(add, 3), 0, 1), 1.0 + 0.07 * ease(t / T), (0.5, 0.55))
    ty = Type(vignette(v))
    big(ty, "Homes. Hotels. Hospitals. Offices. Industry.", 0.6, t, size=44)
    return ty.out()


def s13_close(t, T, V):
    hero = min(nframes("m10_hero_avitor") / FPS, T - 3.6) if nframes("m10_hero_avitor") else 0
    if t < hero:
        d, z = clip("m10_hero_avitor", t)
        v, _ = frame_view(grade(d["img"]), z)
        return vignette(v)
    t2 = t - hero
    base = np.ones((H, W, 3), np.float32) * np.array([0.95, 0.945, 0.93], np.float32)
    a = fade(t2, 0.1)
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.resize((400, int(lg.height * 400 / lg.width)), Image.LANCZOS)
    im = Image.fromarray((base * 255).astype(np.uint8)).convert("RGBA")
    la = Image.new("RGBA", im.size, (0, 0, 0, 0))
    la.paste(lg, ((W - lg.width) // 2, 128))
    la.putalpha(Image.eval(la.getchannel("A"), lambda q: int(q * a)))
    im = Image.alpha_composite(im, la).convert("RGB")
    ty = Type(np.asarray(im).astype(np.float32) / 255.0)
    dark = (24, 24, 26)
    ty.text((W / 2, 412), "Weather changes. AVITOR doesn't.", 42, fade(t2, 0.5), 600, dark, "mm", False)
    ty.text((W / 2, 474), "3-year comprehensive warranty.*", 24, fade(t2, 0.9), 500, (60, 60, 64), "mm", False)
    ty.text((W / 2, 520), "Jivo Smart Climtech", 22, fade(t2, 1.1), 500, (80, 80, 84), "mm", False)
    ty.text((W / 2, 660), "*Terms and conditions apply.", 15, fade(t2, 1.2), 400, (110, 110, 114), "mm", False)
    return ty.out()


# name, planned seconds, voice line, voice start within the scene, function
SCENES = [("mumbai", 7.0, "v01", 0.5, s01_mumbai), ("paytwice", 13.0, "v02", 0.6, s02_paytwice),
          ("gas", 12.0, "v03", 0.5, s03_gas), ("turn", 9.0, "v04", 0.9, s04_turn),
          ("nogeysers", 8.0, "v05", 2.6, s05_nogeysers), ("plumbing", 11.5, "v06", 0.6, s06_plumbing),
          ("through", 8.0, "v07", 0.8, s07_through), ("ceiling", 15.0, "v08", 0.5, s08_ceiling),
          ("swap", 8.5, "v09", 0.5, s09_swap), ("phone", 10.0, "v10", 0.6, s10_phone),
          ("power", 8.5, "v11", 0.4, s11_power), ("bigger", 7.5, "v12", 0.5, s12_bigger),
          ("close", 8.5, "v13", 5.2, s13_close)]


def plan(vo_dir):
    durs = {}
    if vo_dir and os.path.exists(os.path.join(vo_dir, "vo.json")):
        durs = json.load(open(os.path.join(vo_dir, "vo.json")))["durations"]
    out, t = [], 0.0
    for name, T, key, at, fn in SCENES:
        V = durs.get(key) or len(LINES[key].split()) / 2.55
        T2 = max(T, at + V + 0.7)
        out.append(dict(name=name, start=t, T=T2, key=key, at=at, V=V, fn=fn, voiced=key in durs))
        t += T2
    return out, t


def sound_events(S):
    ev = []
    for s in S[1:]:
        ev.append({"t": max(0, s["start"] - 0.4), "k": "whoosh"})
    by = {s["name"]: s for s in S}
    p = by["paytwice"]
    ev.append({"t": p["start"], "t1": p["start"] + max(4.2, 0.45 * p["V"] + 0.6), "k": "hum", "pan": 0.3})
    g = by["gas"]
    ev.append({"t": g["start"], "t1": g["start"] + g["T"] * 0.5, "k": "hum"})
    for nm in ("plumbing", "through", "ceiling"):
        s = by[nm]
        ev.append({"t": s["start"] + 0.3, "t1": s["start"] + s["T"], "k": "water"})
    ev.append({"t": by["turn"]["start"] + 1.5, "k": "swell"})
    ev.append({"t": by["nogeysers"]["start"] + 2.8, "k": "swell"})
    ev.append({"t": by["swap"]["start"] + VALVE_TURN[1] - 0.05, "k": "clunk"})
    ph = by["phone"]["start"] + 1.8
    ev += [{"t": ph + 4.55, "k": "tap"}, {"t": ph + 4.95, "k": "chime"}]
    ev.append({"t": by["power"]["start"] + 0.2, "k": "swell"})
    c = by["close"]
    hero = min(len(P.tags("m10_hero_avitor")) / FPS, c["T"] - 3.6)
    ev.append({"t": c["start"] + hero, "k": "hit"})
    return ev


def main():
    fr, vo_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
    sheet = sys.argv[4] if len(sys.argv) > 4 else None
    vo_dir = None if vo_dir in ("-", "") or not os.path.isdir(vo_dir) else vo_dir
    P.FR = fr
    P.ANC = {}
    for j in glob.glob(os.path.join(fr, "*.json")):
        try:
            P.ANC[os.path.basename(j)[:-5]] = json.load(open(j))
        except ValueError:
            pass
    S, total = plan(vo_dir)
    print("timeline", [(s["name"], round(s["start"], 1), round(s["T"], 1)) for s in S], "total", round(total, 1))
    tmp = tempfile.mkdtemp()
    silent = os.path.join(tmp, "picture.mp4")
    ff = os.environ.get("FFMPEG", "ffmpeg")
    p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
                          str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                          silent], stdin=subprocess.PIPE)
    thumbs, prev = [], None
    for s in S:
        n = int(round(s["T"] * FPS))
        for i in range(n):
            t = i / FPS
            try:
                f = s["fn"](t, s["T"], s["V"])
            except Exception as e:                      # a missing render never kills the film
                print(f"{s['name']} t={t:.2f}: {e!r}", flush=True)
                f = prev if prev is not None else np.zeros((H, W, 3), np.float32)
            if i < 8 and prev is not None:
                f = prev * (1 - (i + 1) / 9) + f * ((i + 1) / 9)
            img = (np.clip(f, 0, 1) * 255).astype(np.uint8)
            p.stdin.write(img.tobytes())
            if i == int(n * 0.66):
                thumbs.append(img)
        prev = f
        print(f"{s['name']}: {s['T']:.1f} s", flush=True)
    p.stdin.close()
    p.wait()
    voice = [(s["start"] + s["at"], os.path.join(vo_dir, s["key"] + ".wav")) for s in S if s["voiced"]] if vo_dir else []
    track = os.path.join(tmp, "track.wav")
    SND.build(total, sound_events(S), voice, track)
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", silent, "-i", track, "-c:v", "copy", "-af",
                    "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    out], check=True)
    json.dump({"total_s": round(total, 2), "voiced": bool(voice), "scenes": [{k: v for k, v in s.items() if k != "fn"}
                                                                             for s in S]},
              open(os.path.splitext(out)[0] + "_timeline.json", "w"), indent=1)
    print(f"DONE {out} {total:.1f} s, voice: {'yes' if voice else 'NO (no ElevenLabs key)'}")
    if sheet:
        tw, th = 426, 240
        rows = math.ceil(len(thumbs) / 3)
        Sh = Image.new("RGB", (3 * tw, rows * th), (12, 12, 12))
        for k, im in enumerate(thumbs):
            Sh.paste(Image.fromarray(im).resize((tw, th), Image.LANCZOS), ((k % 3) * tw, (k // 3) * th))
        Sh.save(sheet, quality=88)


if __name__ == "__main__":
    main()
