"""Film 01 v8 cut (docs/films/01_v8_script.md): keynote spine + rendered proof, 1920x1080, 30 fps.

Diagrams are vector (skia), drawn large, one idea at a time; renders come in as big panels. Backgrounds are layered
gradients with grain and moving light, never flat colour.

  plan:   python film01_v8_cut.py plan <vo_dir|-> <plan.json>
  scene:  python film01_v8_cut.py scene <frames_dir> <plan.json> <index> <out.mp4>
  local:  python film01_v8_cut.py all <frames_dir> <vo_dir|-> <out_dir>      (plan + every scene + concat, no audio)
"""
import glob
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prod_comp as P                                   # noqa: E402  (frame loading, tags)
from film01_vo import LINES_V8                          # noqa: E402

W, H, FPS = 1920, 1080, 30
P.W, P.H = W, H
FONT_DIR = os.path.join(HERE, "..", "brand", "fonts")
LOGO = os.path.join(HERE, "..", "brand", "avitor_lockup_black.png")

# palette: never flat; these are the anchor colours of gradients and glows
NAVY = (0.020, 0.040, 0.110)
NAVY_D = (0.008, 0.014, 0.040)
RED = (0.898, 0.035, 0.078)          # Netflix red
RED_D = (0.080, 0.008, 0.014)
AMBER = (1.0, 0.62, 0.20)
GLACIER = (0.45, 0.80, 1.0)
VIOLET = (0.66, 0.40, 1.0)
WHITE = (1, 1, 1)

_tf = {}


def tf(w=600):
    if w not in _tf:
        _tf[w] = skia.Typeface.MakeFromFile(os.path.join(FONT_DIR, f"Figtree-{w}.ttf"))
    return _tf[w]


def col(c, a=1.0):
    return skia.Color4f(c[0], c[1], c[2], a)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fade(t, t0, t1=None, d=0.35):
    a = ease((t - t0) / d)
    if t1 is not None:
        a *= 1 - ease((t - t1) / d)
    return a


# ---------------------------------------------------------------- canvas helpers
class Frame:
    def __init__(self):
        self.s = skia.Surface(W, H)
        self.c = self.s.getCanvas()

    def bg(self, t, top=NAVY, bottom=NAVY_D, glow=None, glow_at=(0.5, 0.42), glow_r=0.75):
        c = self.c
        p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [col(top).toColor(), col(bottom).toColor()]))
        c.drawRect(skia.Rect(0, 0, W, H), p)
        gx = W * (glow_at[0] + 0.03 * math.sin(t * 0.25))
        gy = H * glow_at[1]
        g = glow or tuple(min(1, x * 2.6 + 0.02) for x in top)
        p = skia.Paint(Shader=skia.GradientShader.MakeRadial((gx, gy), W * glow_r,
                                                            [col(g, 0.55).toColor(), col(g, 0.0).toColor()]))
        c.drawRect(skia.Rect(0, 0, W, H), p)
        sweep = (t * 0.06) % 1.6 - 0.3                  # a slow light sweep across the stage
        p = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [(W * sweep - 400, 0), (W * sweep + 400, H)],
            [skia.Color4f(1, 1, 1, 0).toColor(), skia.Color4f(1, 1, 1, 0.035).toColor(), skia.Color4f(1, 1, 1, 0).toColor()]))
        c.drawRect(skia.Rect(0, 0, W, H), p)

    def image(self, arr, rect, radius=28, alpha=1.0, shadow=True):
        """Place a float RGB image into rect (x, y, w, h), cover-fit, rounded corners, soft shadow."""
        x, y, w, h = rect
        ih, iw = arr.shape[:2]
        s = max(w / iw, h / ih)
        cw, ch = w / s, h / s
        x0, y0 = (iw - cw) / 2, (ih - ch) / 2
        crop = arr[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
        crop = cv2.resize(crop, (int(w), int(h)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
        rgba = np.dstack([(np.clip(crop, 0, 1) * 255).astype(np.uint8), np.full(crop.shape[:2], 255, np.uint8)])
        img = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.ColorType.kRGBA_8888_ColorType)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), radius, radius)
        if shadow:
            sp = skia.Paint(Color=skia.Color4f(0, 0, 0, 0.55 * alpha).toColor(), ImageFilter=skia.ImageFilters.Blur(28, 28))
            self.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + 22, w, h), radius, radius), sp)
        self.c.save()
        self.c.clipRRect(rr, doAntiAlias=True)
        self.c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.FilterMode.kLinear),
                             skia.Paint(Alphaf=alpha))
        self.c.restore()
        bp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.5,
                        Color=skia.Color4f(1, 1, 1, 0.10 * alpha).toColor())
        self.c.drawRRect(rr, bp)

    def full(self, arr, alpha=1.0):
        self.image(arr, (0, 0, W, H), radius=0, alpha=alpha, shadow=False)

    def text(self, s, x, y, size, a=1.0, w=600, color=WHITE, align="left", glow=None):
        if a <= 0:
            return
        f = skia.Font(tf(w), size)
        f.setSubpixel(True)
        tw = f.measureText(s)
        xx = x - tw / 2 if align == "center" else (x - tw if align == "right" else x)
        if glow:
            gp = skia.Paint(AntiAlias=True, Color=col(glow, 0.55 * a).toColor(), ImageFilter=skia.ImageFilters.Blur(18, 18))
            self.c.drawString(s, xx, y, f, gp)
        self.c.drawString(s, xx, y, f, skia.Paint(AntiAlias=True, Color=col(color, a).toColor()))
        return tw

    def title(self, s, t, t0, y=150, size=72, t1=None, color=WHITE, align="center", x=None, glow=None):
        a = fade(t, t0, t1)
        self.text(s, (x if x is not None else W / 2), y + (1 - a) * 18, size, a, 600, color, align, glow)

    def rrect(self, x, y, w, h, r, fill, a=1.0, stroke=None, sw=2.0):
        p = skia.Paint(AntiAlias=True, Color=col(fill, a).toColor())
        self.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), p)
        if stroke:
            sp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=sw, Color=col(stroke, a).toColor())
            self.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), sp)

    def line(self, pts, color, width, a=1.0, glow=True, dash=None, phase=0.0):
        path = skia.Path()
        path.moveTo(*pts[0])
        for q in pts[1:]:
            path.lineTo(*q)
        if glow:
            gp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width * 3.2, StrokeCap=skia.Paint.kRound_Cap,
                            StrokeJoin=skia.Paint.kRound_Join, Color=col(color, 0.35 * a).toColor(),
                            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, width * 1.6))
            self.c.drawPath(path, gp)
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width, StrokeCap=skia.Paint.kRound_Cap,
                       StrokeJoin=skia.Paint.kRound_Join, Color=col(color, a).toColor())
        if dash:
            p.setPathEffect(skia.DashPathEffect.Make(dash, phase))
        self.c.drawPath(path, p)

    def circle(self, x, y, r, color, a=1.0, stroke=None, sw=3.0, glow=False):
        if glow:
            gp = skia.Paint(AntiAlias=True, Color=col(color, 0.5 * a).toColor(), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.6))
            self.c.drawCircle(x, y, r * 1.1, gp)
        if stroke is None:
            self.c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=col(color, a).toColor()))
        else:
            self.c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=sw,
                                                  Color=col(stroke, a).toColor()))

    def grain_vignette(self, arr):
        h, w = arr.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = ((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) * 2
        arr = arr * (1 - 0.22 * r)[..., None]
        return arr

    def out(self):
        a = self.s.makeImageSnapshot().toarray()
        if self.s.imageInfo().colorType() == skia.ColorType.kBGRA_8888_ColorType:
            a = a[..., [2, 1, 0]]
        a = a[..., :3].astype(np.float32) / 255.0
        a = self.grain_vignette(a) + GRAIN[np.random.randint(0, 4)]
        return np.clip(a, 0, 1)


rng = np.random.default_rng(3)
GRAIN = [(rng.standard_normal((H, W, 1)).astype(np.float32) * 0.012) for _ in range(4)]


# ---------------------------------------------------------------- render plates (graded, with pipe effects)
def grade(img):
    x = img.astype(np.float32)
    knee = 0.70
    x = np.where(x > knee, knee + (1 - knee) * (1 - np.exp(-(x - knee) / (1 - knee) * 1.4)), x)
    x = 0.40 + (x - 0.40) * 1.12
    l = (x * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True)
    x = l + (x - l) * 1.10
    return np.clip(x + np.array([0.018, 0.004, -0.016], np.float32) * (l - 0.35), 0, 1)


HOT, GAS, COLD = np.array([1.0, 0.42, 0.08]), np.array([0.66, 0.40, 1.0]), np.array([0.12, 0.52, 1.0])


def tint(d, t, k=0.42, pulse=0.8, speed=0.6, lam=0.9):
    img = grade(d["img"])
    pk = d["pk"]
    cov = np.clip(pk.sum(-1), 0, 1)
    covs = np.maximum(pk.sum(-1), 1e-4)
    u = d["pu"] / covs
    dirn = np.sign(d["pd"])
    c = (pk[..., 0:1] * HOT + pk[..., 1:2] * GAS + pk[..., 2:3] * COLD) / covs[..., None]
    kk = k + (1 - k) * 0.45 * pk[..., 0] / covs
    out = img * (1 - (kk * cov)[..., None]) + c * (kk * cov)[..., None] * (0.62 + 0.55 * img.mean(-1, keepdims=True))
    if pulse:
        ph = np.mod((u - dirn * speed * t) / lam, 1.0)
        pz = np.clip((ph - 0.78) / 0.17, 0, 1) * (1 - np.clip((ph - 0.95) / 0.05, 0, 1))
        add = c * (pz * cov)[..., None] * pulse
        out = out + add + 0.8 * cv2.GaussianBlur(add.astype(np.float32), (0, 0), 4)
    return np.clip(out, 0, 1)


def plate(prefix, t, k=None):
    """Frame of a rendered clip at time t (holds the last frame), graded; with pipe tint if k is given."""
    ts = P.tags(prefix)
    if not ts:
        return None, None
    i = min(int(t * FPS), len(ts) - 1)
    d = P.load(ts[i])
    return (tint(d, t, k) if k is not None else grade(d["img"])), d


def anchor(d, name, rect):
    """Projected anchor of a plate placed in rect (cover-fit) -> canvas coords."""
    a = d["anc"].get(name) if d else None
    if not a or a[2] <= 0:
        return None
    ih, iw = d["img"].shape[:2]
    x, y, w, h = rect
    s = max(w / iw, h / ih)
    cw, ch = w / s, h / s
    px, py = a[0] * iw - (iw - cw) / 2, a[1] * ih - (ih - ch) / 2
    return x + px * s, y + py * s


def label(F, p, s, a, dx=70, dy=-60, size=34):
    if p is None or a <= 0:
        return
    x, y = p
    F.circle(x, y, 9, WHITE, a, stroke=WHITE, sw=3)
    F.line([(x + (6 if dx > 0 else -6), y + (dy > 0 and 6 or -6)), (x + dx, y + dy)], WHITE, 2.5, a, glow=False)
    F.rrect(x + dx + (8 if dx > 0 else -18 - 0.56 * size * len(s)), y + dy - size * 0.95, 0.56 * size * len(s) + 10,
            size * 1.35, 10, (0, 0, 0), 0.45 * a)
    F.text(s, x + dx + (14 if dx > 0 else -14), y + dy + size * 0.1, size, a, 500, WHITE, "left" if dx > 0 else "right")


# ---------------------------------------------------------------- diagrams
ROOMS4 = [("Bedroom", 0, 0), ("Bedroom", 1, 0), ("Living", 0, 1), ("Bathroom", 1, 1)]


def house4(F, t, mode, x0=560, y0=230, cw=560, ch=290, gap=26, state=None, draw=1.0, leak=None, paused=None):
    """Four rooms, big. mode 'vrf' (violet gas lines from an outdoor unit) or 'avitor' (blue/orange water lines)."""
    state = state or {}
    mx, my = x0 - 300, y0 + ch + gap / 2                     # the machine, outside, to the left
    on = []
    for i, (name, cx, cy) in enumerate(ROOMS4):
        x, y = x0 + cx * (cw + gap), y0 + cy * (ch + gap)
        st = state.get(i, "on")
        off = st == "off" or (paused == i)
        fillc = (0.10, 0.12, 0.18) if off else (0.05, 0.09, 0.20)
        F.rrect(x, y, cw, ch, 26, fillc, 0.92, stroke=(0.3, 0.38, 0.55) if not off else (0.22, 0.22, 0.25), sw=2)
        F.text(name, x + 28, y + 52, 30, 0.85, 500, (0.85, 0.88, 0.95) if not off else (0.5, 0.5, 0.55))
        ux, uy = x + cw / 2, y + 34
        F.rrect(ux - 90, uy + 30, 180, 22, 11, (0.9, 0.92, 0.95) if not off else (0.45, 0.45, 0.48), 0.95)   # indoor unit
        if not off and name != "Bathroom":
            for k in range(3):                                # cool air
                ph = (t * 0.8 + k / 3) % 1
                F.line([(ux - 60 + 60 * k, uy + 70 + ph * 120), (ux - 70 + 60 * k, uy + 100 + ph * 120)], GLACIER, 5, (1 - ph) * 0.8, glow=True)
        if name == "Bathroom":
            if mode == "vrf":
                F.rrect(x + cw - 120, y + 90, 70, 110, 20, (0.92, 0.92, 0.92), 0.95)          # geyser
                F.circle(x + cw - 85, y + 180, 9, RED, 0.6 + 0.4 * math.sin(t * 5), glow=True)
            elif not off:
                F.circle(x + cw - 90, y + 150, 26, AMBER, 0.9, glow=True)                  # hot tap
        if off:
            F.text("PAUSED" if paused == i else "OFF", x + cw / 2, y + ch / 2 + 30, 44, 0.95, 600, (0.75, 0.75, 0.8), "center")
        on.append((ux, uy + 30, x, y))
    # machine
    F.rrect(mx - 110, my - 120, 220, 240, 26, (0.86, 0.87, 0.88) if mode == "avitor" else (0.78, 0.77, 0.72), 0.95)
    F.circle(mx, my - 20, 70, (0.25, 0.27, 0.30), 0.9)
    F.text("AVITOR" if mode == "avitor" else "VRF", mx, my + 92, 26, 0.9, 600, (0.15, 0.15, 0.17), "center")
    if mode == "avitor":
        F.rrect(mx - 85, my + 140, 170, 120, 40, (0.7, 0.72, 0.75), 0.95)                  # tank
        F.text("tank", mx, my + 212, 24, 0.8, 500, (0.15, 0.15, 0.17), "center")
    # pipes
    bus_y = y0 + ch + gap / 2
    sys_off = any(v == "off" for v in state.values()) and paused is None
    for i, (ux, uy, x, y) in enumerate(on):
        name = ROOMS4[i][0]
        if mode == "vrf":
            colr = VIOLET if not sys_off else (0.35, 0.33, 0.40)
            path = [(mx + 110, bus_y), (ux, bus_y), (ux, uy + 10)]
            F.line(path[:2] if draw < 0.5 else path, colr, 7, min(1, draw * 1.5), dash=(26, 18) if not sys_off else None,
                   phase=-t * 60)
            if not sys_off:
                F.circle(ux, bus_y, 11, VIOLET, 0.6 + 0.4 * math.sin(t * 4 + i), glow=True)          # brazed joint
        else:
            hot = name == "Bathroom"
            colr = AMBER if hot else (0.20, 0.58, 1.0)
            if paused == i:
                colr = (0.35, 0.37, 0.42)
            off_y = 14 if hot else -14
            path = [(mx + 110, bus_y + off_y), (ux, bus_y + off_y), (ux, uy + 10)]
            F.line(path, colr, 7, min(1, draw * 1.5), dash=(26, 18) if paused != i else None, phase=-t * 60)
            if paused == i:                                  # the room's two valves, closed
                for dx in (-16, 16):
                    F.circle(ux + dx, bus_y - 40, 13, (0.95, 0.75, 0.25), 1.0, glow=True)
    if leak is not None and mode == "vrf":
        lx, ly = on[leak][0], bus_y
        F.circle(lx, ly, 30 + 20 * math.sin(t * 6), VIOLET, 0.35, glow=True)


# ---------------------------------------------------------------- scenes
def sc01(t, T, V):
    F = Frame()
    img, _ = plate("m1_tower_avitor", t)
    if img is not None:
        F.full(img * 0.85)
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, H * 0.45), (0, H)], [skia.Color4f(0, 0, 0, 0).toColor(),
                                                                                    col(NAVY_D, 0.85).toColor()]))
    F.c.drawRect(skia.Rect(0, 0, W, H), p)
    a1, a2 = fade(t, 0.4 + 0.45 * V), fade(t, 0.4 + 0.75 * V)
    F.circle(W / 2 - 260, H - 300, 70, GLACIER, a1, stroke=GLACIER, sw=6, glow=True)
    F.text("Cool air.", W / 2 - 260, H - 170, 52, a1, 600, WHITE, "center")
    F.circle(W / 2 + 260, H - 300, 70, AMBER, a2, stroke=AMBER, sw=6, glow=True)
    F.text("Hot water.", W / 2 + 260, H - 170, 52, a2, 600, WHITE, "center")
    return F.out()


def sc02(t, T, V):
    F = Frame()
    F.bg(t, top=(0.10, 0.012, 0.02), bottom=RED_D, glow=RED, glow_r=0.6)
    s1, s2 = 0.18 * V + 0.6, 0.55 * V + 0.6
    img, d = plate("m_ac_vrf", t)
    if img is not None:
        F.image(img, (120, 200, 820, 620), alpha=fade(t, 0.1))
        for k in range(7):                                    # heat leaving the outdoor unit
            ph = (t * 0.5 + k / 7) % 1
            F.circle(530 + 60 * math.sin(k * 2.1 + t), 300 - ph * 240, 16 + 30 * ph, RED, (1 - ph) * 0.55 * fade(t, 0.5), glow=True)
    F.text("Heat thrown out.", 530, 900, 50, fade(t, 0.6), 600, WHITE, "center")
    img2, d2 = plate("p_geyser_vrf", t)
    if img2 is not None:
        F.image(img2, (980, 200, 820, 620), alpha=fade(t, s1))
        F.circle(1390, 520, 120, RED, 0.18 * fade(t, s1) * (1 + 0.3 * math.sin(t * 4)), glow=True)
    F.text("Heat made again.", 1390, 900, 50, fade(t, s1 + 0.3), 600, WHITE, "center")
    F.title("You pay twice.", t, s2 + 0.6, y=130, size=84, glow=RED)
    return F.out()


def sc03(t, T, V):
    F = Frame()
    F.bg(t, top=(0.05, 0.03, 0.12), bottom=NAVY_D, glow=VIOLET, glow_r=0.55)
    leak_t, cool_t = 0.45 * V + 0.5, 0.75 * V + 0.5
    state = {i: "off" for i in range(4)} if t > leak_t + 0.8 else {}
    house4(F, t, "vrf", state=state, draw=ease(t / 1.2), leak=1 if t > leak_t else None)
    F.title("Gas in every ceiling.", t, 0.5, y=150, size=64, t1=leak_t)
    F.title("One leak. Whole system off.", t, leak_t + 0.6, y=150, size=64, t1=cool_t, color=(1, 0.85, 0.9))
    F.title("Cooling only. Heat paid for again.", t, cool_t, y=150, size=64, glow=RED)
    return F.out()


def sc04(t, T, V):
    F = Frame()
    img, _ = plate("m_studio_studio", t)
    if img is not None:
        F.full(img)
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, H * 0.6), (0, H)], [skia.Color4f(0, 0, 0, 0).toColor(),
                                                                                    col(NAVY_D, 0.9).toColor()]))
    F.c.drawRect(skia.Rect(0, 0, W, H), p)
    F.title("One machine. Both at once.", t, 0.6, y=H - 110, size=76)
    return F.out()


def sc05(t, T, V):
    F = Frame()
    F.bg(t, top=NAVY, bottom=NAVY_D, glow=(0.3, 0.45, 0.9))
    rx, ry, mx, my, tx, ty = 330, 540, 960, 540, 1560, 540
    F.rrect(rx - 200, ry - 150, 400, 300, 30, (0.05, 0.10, 0.22), 0.95, stroke=(0.3, 0.45, 0.7))
    F.text("Your rooms", rx, ry - 170, 34, 0.9, 500, WHITE, "center")
    F.rrect(mx - 140, my - 150, 280, 300, 30, (0.88, 0.88, 0.9), 0.95)
    F.text("AVITOR", mx, my + 120, 30, 0.95, 600, (0.1, 0.1, 0.12), "center")
    F.circle(mx, my - 20, 90, (0.25, 0.27, 0.3), 0.95)
    lvl = ease(t / (0.55 * T))
    F.rrect(tx - 130, ty - 220, 260, 440, 90, (0.45, 0.47, 0.5), 0.9)
    F.c.save()
    F.c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(tx - 130, ty - 220, 260, 440), 90, 90), True)
    F.rrect(tx - 130, ty + 220 - 440 * lvl, 260, 440 * lvl, 0, AMBER, 0.9)
    F.c.restore()
    F.text("hot water", tx, ty + 270, 34, 0.9, 500, WHITE, "center")
    F.line([(rx + 200, ry), (mx - 140, my)], (0.25, 0.6, 1.0), 10, dash=(30, 20), phase=-t * 90)
    F.line([(mx + 140, my), (tx - 130, ty)], AMBER, 10, dash=(30, 20), phase=-t * 90)
    full = lvl > 0.98
    if full:                                                    # tank full: the spare heat goes out
        a = fade(t, 0.55 * T + 0.2)
        F.line([(mx, my - 150), (mx, my - 330)], RED, 10, a, dash=(26, 18), phase=-t * 90)
        F.text("spare heat, out", mx, my - 350, 32, a, 500, (1, 0.8, 0.8), "center")
    F.title("Your heat becomes hot water.", t, 0.4, y=130, size=64, t1=0.55 * T)
    F.title("24×7. It switches by itself.", t, 0.55 * T + 0.5, y=130, size=64)
    return F.out()


ICONS = ["Showers", "Taps", "Warm floors", "Heated pools", "Jacuzzis", "Laundry"]


def icon(F, i, x, y, a):
    """Simple line icons for the hot-water uses."""
    w = (1, 0.92, 0.8)
    if i == 0:                                            # shower head + drops
        F.line([(x - 30, y - 30), (x + 10, y - 30), (x + 10, y - 10)], w, 6, a, glow=False)
        F.rrect(x - 10, y - 14, 40, 10, 5, w, a)
        for k in range(4):
            F.line([(x - 4 + 10 * k, y + 4), (x - 8 + 10 * k, y + 26)], (0.6, 0.85, 1.0), 4, a, glow=False)
    elif i == 1:                                          # tap
        F.line([(x - 30, y - 18), (x + 18, y - 18), (x + 18, y + 6)], w, 8, a, glow=False)
        F.line([(x - 6, y - 32), (x - 6, y - 18)], w, 8, a, glow=False)
        F.circle(x + 18, y + 22, 6, (0.6, 0.85, 1.0), a)
    elif i == 2:                                          # warm floor: waves over a slab
        for k in range(3):
            F.line([(x - 30 + 20 * k, y + 8), (x - 22 + 20 * k, y - 4), (x - 30 + 20 * k, y - 16), (x - 22 + 20 * k, y - 28)],
                   AMBER, 4, a, glow=False)
        F.line([(x - 40, y + 22), (x + 40, y + 22)], w, 6, a, glow=False)
    elif i == 3:                                          # pool: two waves + ladder
        for k in range(2):
            F.line([(x - 36, y + 4 + 16 * k), (x - 18, y - 4 + 16 * k), (x, y + 4 + 16 * k), (x + 18, y - 4 + 16 * k),
                    (x + 36, y + 4 + 16 * k)], (0.6, 0.85, 1.0), 5, a, glow=False)
        F.line([(x + 14, y - 30), (x + 14, y - 6)], w, 5, a, glow=False)
        F.line([(x + 30, y - 30), (x + 30, y - 6)], w, 5, a, glow=False)
    elif i == 4:                                          # jacuzzi: tub + bubbles
        F.rrect(x - 38, y - 2, 76, 30, 14, w, a)
        for k, (dx, dy, r) in enumerate(((-16, -16, 7), (2, -26, 9), (20, -14, 6))):
            F.circle(x + dx, y + dy, r, (0.6, 0.85, 1.0), a, stroke=(0.6, 0.85, 1.0), sw=3)
    else:                                                 # laundry: machine front
        F.rrect(x - 30, y - 34, 60, 68, 10, w, a, stroke=w, sw=4)
        F.circle(x, y + 6, 18, (0.05, 0.05, 0.08), a)
        F.circle(x, y + 6, 18, w, a, stroke=w, sw=4)


def sc06(t, T, V):
    F = Frame()
    F.bg(t, top=(0.10, 0.05, 0.02), bottom=NAVY_D, glow=AMBER, glow_at=(0.5, 0.35))
    n = int(570 * ease(t / 2.0))
    F.text(f"{n}", W / 2, 360, 190, 1.0, 600, AMBER, "center", glow=AMBER)
    F.text("litres of hot water an hour · 5 TR", W / 2, 430, 36, fade(t, 0.5), 500, (1, 0.9, 0.8), "center")
    t_ic = 0.28 * V
    for i, s in enumerate(ICONS):
        a = fade(t, t_ic + 0.25 * i)
        x = 260 + i * 280
        F.circle(x, 590, 70, AMBER, a, stroke=AMBER, sw=4, glow=True)
        icon(F, i, x, 590, a)
        F.text(s, x, 700, 30, a, 500, WHITE, "center")
    t_r = 0.62 * V
    for i, (lo, hi, lab, c1, c2) in enumerate((("16°", "30°", "Air", GLACIER, AMBER), ("7°", "55°", "Water", GLACIER, AMBER))):
        a = fade(t, t_r + 0.4 * i)
        x = W / 2 - 330 + i * 660
        F.text(lab, x, 830, 34, a, 500, (0.85, 0.88, 0.95), "center")
        F.text(lo, x - 120, 930, 70, a, 600, c1, "center", glow=c1)
        F.line([(x - 50, 905), (x + 50, 905)], WHITE, 4, a * 0.7, glow=False)
        F.text(hi, x + 120, 930, 70, a, 600, c2, "center", glow=c2)
    return F.out()


def sc07(t, T, V):
    F = Frame()
    F.bg(t, top=NAVY, bottom=NAVY_D, glow=(0.2, 0.6, 0.6))
    base, top = 900, 300
    g = ease((t - 0.3) / 1.4)
    hAC, hG = 330 * g, 270 * g
    F.rrect(560, base - hAC, 260, hAC, 16, (0.30, 0.55, 0.95), 0.95)
    F.rrect(560, base - hAC - hG, 260, hG, 16, RED, 0.95 * (1 - 0.6 * ease((t - 0.5 * V) / 1.0)))
    F.text("AC", 690, base - hAC / 2, 34, g, 600, WHITE, "center")
    F.text("geysers", 690, base - hAC - hG / 2, 34, g * (1 - ease((t - 0.5 * V) / 1.0)), 600, WHITE, "center")
    hA = (hAC + hG) * 0.6 * ease((t - 0.35 * V) / 1.2)
    F.rrect(1100, base - hA, 260, hA, 16, (0.25, 0.85, 0.75), 0.95)
    F.text("AVITOR", 1230, base + 50, 34, 1, 600, WHITE, "center")
    F.text("AC + geysers", 690, base + 50, 34, 1, 600, WHITE, "center")
    F.title("Up to 40% less power.*", t, 0.4 * V, y=180, size=84, glow=(0.25, 0.85, 0.75))
    F.text("Every kW in returns over 7 kW of cooling and hot water.", W / 2, 245, 32, fade(t, 0.7 * V), 400,
           (0.85, 0.9, 0.95), "center")
    F.text("*Compared with a separate AC and geysers. Savings depend on how much cooling and hot water you use together.",
           W / 2, H - 40, 22, 0.8, 400, (0.7, 0.72, 0.78), "center")
    return F.out()


STEPS = [("1", "Place", "m_ledge_avitor", None), ("2", "Connect", "m5_ports_avitor", 0.42),
         ("3", "Support", "m6_plenum_avitor", 0.42), ("4", "Test", "m6_plenum_avitor", 0.42),
         ("5", "Insulate", "m5_ports_avitor", 0.42), ("6", "Close", "p8_cassette_avitor", None)]


def sc08(t, T, V):
    F = Frame()
    F.bg(t, top=(0.02, 0.06, 0.13), bottom=NAVY_D, glow=(0.15, 0.4, 0.8))
    seg = T / len(STEPS)
    k = min(int(t / seg), len(STEPS) - 1)
    tl = t - k * seg
    num, name, prefix, kk = STEPS[k]
    rect = (560, 150, 1240, 780)
    off = 0 if k not in (3, 4) else (seg * 1.0 if k == 3 else seg * 0.5)
    img, d = plate(prefix, tl + off, kk)
    if k == 5:
        img2, _ = plate("p8_closed_avitor", 0)
        if img is not None and img2 is not None:
            m = ease((tl - seg * 0.45) / 0.8)
            img = img * (1 - m) + cv2.resize(img2, (img.shape[1], img.shape[0])) * m
    if img is not None:
        F.image(img, rect)
    for i, (n, nm, _, _) in enumerate(STEPS):                 # the step rail
        a = 1.0 if i == k else 0.35
        y = 230 + i * 118
        F.circle(170, y - 14, 34, AMBER if i == k else (0.3, 0.36, 0.5), a, glow=i == k)
        F.text(n, 170, y, 34, 1, 600, (0.05, 0.05, 0.08) if i == k else WHITE, "center")
        F.text(nm, 230, y, 44 if i == k else 36, a, 600 if i == k else 500)
    if k == 1:
        label(F, anchor(d, "av.chw_out", rect), "cold water out", fade(tl, 0.4), dx=-60, dy=-90)
        label(F, anchor(d, "tk.hw_S", rect), "hot water out", fade(tl, 0.8), dx=70, dy=80)
    if k == 2:
        label(F, anchor(d, "trapeze", rect), "hangers every 1.5 m", fade(tl, 0.4), dx=80, dy=110)
    if k == 3:                                               # pressure gauge overlay
        cx, cy = rect[0] + rect[2] - 210, rect[1] + 200
        F.circle(cx, cy, 120, (0.05, 0.07, 0.12), 0.88)
        F.circle(cx, cy, 120, WHITE, 0.9, stroke=WHITE, sw=4)
        ang = math.radians(-220 + 200 * ease(tl / 1.2))
        F.line([(cx, cy), (cx + 90 * math.cos(ang), cy + 90 * math.sin(ang))], RED, 6, glow=False)
        F.text("10 bar · 24 h", cx, cy + 170, 36, 1, 600, WHITE, "center")
    if k == 4:
        label(F, anchor(d, "av.chw_in", rect) or anchor(d, "tk.hw_S", rect), "insulated", fade(tl, 0.4), dx=80, dy=-80)
    F.title("Installing it? Water pipes.", t, 0.2, y=95, size=54, t1=seg * 0.9)
    if k == 5:
        F.text("The gas stays at the machine.", rect[0] + rect[2] / 2, rect[1] + rect[3] + 70, 40, fade(tl, seg * 0.5), 600,
               WHITE, "center")
    return F.out()


def sc09(t, T, V):
    F = Frame()
    F.bg(t, top=NAVY, bottom=NAVY_D, glow=AMBER, glow_r=0.5)
    a, _ = plate("p4_bath_vrf", 0)
    b, _ = plate("p4_bath_avitor", 0)
    if a is not None and b is not None:
        m = ease((t - 0.35 * V) / 1.0)
        F.image(a * (1 - m) + cv2.resize(b, (a.shape[1], a.shape[0])) * m, (360, 190, 1200, 700))
    F.title("Already living there?", t, 0.3, y=130, size=64)
    F.text("AVITOR feeds the hot-water lines your geysers use today.", W / 2, 970, 40, fade(t, 0.45 * V), 500, WHITE, "center")
    return F.out()


def sc10(t, T, V):
    F = Frame()
    F.bg(t, top=(0.02, 0.07, 0.12), bottom=NAVY_D, glow=GLACIER, glow_r=0.5)
    split = 0.5 * V + 0.4
    ts = P.tags("p8_cassette_avitor")
    if ts and t < split:
        d = P.load(ts[0])
        img = tint(d, t, 0.42)
        m = d.get("dr")
        if m is None and os.path.exists(os.path.join(P.FR, ts[0] + ".npz")):
            z = np.load(os.path.join(P.FR, ts[0] + ".npz"))
            m = cv2.resize(z["dr"].astype(np.float32), (img.shape[1], img.shape[0])) / 255.0 if "dr" in z else None
        if m is not None:
            g = np.array([0.75, 0.92, 1.0], np.float32) * (m * 0.85 * fade(t, 0.5))[..., None]
            img = np.clip(img + g + cv2.GaussianBlur(g, (0, 0), 6), 0, 1)
        rect = (360, 190, 1200, 700)
        F.image(img, rect)
        label(F, anchor(d, "drain", rect), "every AC has a drain", fade(t, 0.7), dx=-80, dy=100)
        F.title("Water in your ceiling?", t, 0.2, y=130, size=64)
    else:
        tt = t - split
        F.circle(640, 560, 160, GLACIER, 0.95 * fade(tt, 0.1), glow=True)
        F.text("A leak you can see.", 640, 830, 46, fade(tt, 0.3), 600, WHITE, "center")
        F.circle(1280, 560, 160, (0.5, 0.5, 0.6), 0.25 * fade(tt, 0.6), stroke=(0.7, 0.6, 0.9), sw=3)
        F.text("Gas you can't.", 1280, 830, 46, fade(tt, 0.8), 600, (0.75, 0.7, 0.85), "center")
    return F.out()


def sc11(t, T, V):
    F = Frame()
    F.bg(t, top=NAVY, bottom=NAVY_D, glow=(0.2, 0.5, 1.0))
    pause = 0.18 * V + 0.4
    house4(F, t, "avitor", paused=1 if t > pause else None, x0=380, y0=240, cw=470, ch=270)
    img, d = plate("m_room_valves_avitor", max(0, t - pause) * 1.2)
    if img is not None and t > pause:
        rect = (1380, 300, 460, 380)
        F.image(img, rect, alpha=fade(t, pause))
        F.text("its two valves close", 1610, 740, 30, fade(t, pause + 0.4), 500, WHITE, "center")
    F.title("One room pauses.", t, pause, y=140, size=64, t1=0.6 * V)
    F.title("Everything else keeps running.", t, 0.6 * V + 0.4, y=140, size=64, glow=(0.3, 0.6, 1.0))
    return F.out()


def phone(F, t, x, y, s=1.55):
    c = F.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    F.rrect(6, 18, 300, 610, 46, (0, 0, 0), 0.4)
    F.rrect(0, 0, 300, 610, 46, (0.07, 0.07, 0.08), 1.0)
    F.rrect(10, 10, 280, 590, 38, (0.05, 0.055, 0.07), 1.0)
    F.rrect(110, 22, 80, 22, 11, (0, 0, 0), 1)
    F.text("AVITOR", 34, 100, 28, 1, 600)
    F.text("Home · Mumbai", 34, 132, 15, 0.7, 400)
    F.rrect(34, 150, 140, 30, 15, (0.10, 0.20, 0.13), 1)
    F.circle(50, 165, 6, (0.25, 0.85, 0.45))
    F.text("Running 24×7", 64, 171, 15, 1, 500, (0.65, 0.92, 0.72))
    for i, (lab, val, cc) in enumerate((("Rooms", "24 °C", (0.4, 0.65, 1.0)), ("Hot water", "52 °C", AMBER))):
        xx = 34 + i * 122
        F.rrect(xx, 196, 112, 108, 18, (0.11, 0.115, 0.14), 1)
        F.text(lab, xx + 14, 222, 14, 0.7, 500)
        F.text(val, xx + 14, 262, 28, 1, 600, cc)
    a = fade(t, 0.35 * T_PHONE[0])
    if a > 0:
        F.rrect(34, 326, 232, 116, 18, (0.22, 0.15, 0.05), a)
        F.text("Safe mode", 50, 356, 17, a, 600, (1, 0.78, 0.35))
        F.text("Cooling and hot water", 50, 384, 14, a, 400, (0.92, 0.88, 0.8))
        F.text("stay on.", 50, 404, 14, a, 400, (0.92, 0.88, 0.8))
    b = fade(t, 0.55 * T_PHONE[0])
    if b > 0:
        F.rrect(34, 460, 232, 64, 32, (0.13, 0.62, 0.36), b)
        F.text("Jivo team notified", 150, 499, 18, b, 600, WHITE, "center")
        F.line([(222, 492), (228, 498), (240, 484)], WHITE, 3, b, glow=False)
    c.restore()


T_PHONE = [10.0]


def sc12(t, T, V):
    F = Frame()
    F.bg(t, top=(0.02, 0.04, 0.10), bottom=(0.004, 0.006, 0.02), glow=(0.25, 0.35, 0.9), glow_at=(0.68, 0.45))
    T_PHONE[0] = V
    phone(F, t, 1150, 70 + 40 * (1 - ease(t / 0.8)))
    F.title("The AVITOR app.", t, 0.2, y=380, size=64, x=160, align="left")
    F.title("We're notified.", t, 0.55 * V, y=520, size=64, x=160, align="left", color=(0.65, 0.92, 0.72))
    F.title("You sleep.", t, 0.8 * V, y=620, size=64, x=160, align="left", glow=(0.3, 0.4, 1.0))
    return F.out()


PROPS = ["Flats", "Villas", "Row houses", "Penthouses"]


def building(F, x, y, kind, a):
    c = (0.85, 0.88, 0.95)
    if kind == 0:
        F.rrect(x - 50, y - 220, 100, 220, 8, c, a * 0.9)
    elif kind == 1:
        F.rrect(x - 110, y - 110, 220, 110, 10, c, a * 0.9)
        F.line([(x - 125, y - 105), (x, y - 175), (x + 125, y - 105)], c, 10, a, glow=False)
    elif kind == 2:
        for k in range(3):
            F.rrect(x - 120 + k * 82, y - 130, 74, 130, 8, c, a * 0.9)
    else:
        F.rrect(x - 60, y - 200, 120, 200, 8, c, a * 0.7)
        F.rrect(x - 90, y - 250, 180, 50, 8, AMBER, a * 0.9)
    for k in range(3):
        F.circle(x - 30 + 30 * k, y - 40 - 40 * (kind % 2), 6, AMBER, a)


def sc13(t, T, V):
    F = Frame()
    F.bg(t, top=NAVY, bottom=NAVY_D, glow=(0.3, 0.45, 0.9))
    split = 0.42 * V + 0.4
    if t < split:
        for i, nm in enumerate(PROPS):
            a = fade(t, 0.3 + 0.35 * i)
            x = 330 + i * 420
            building(F, x, 640, i, a)
            F.text(nm, x, 730, 40, a, 600, WHITE, "center")
        F.title("Every kind of home.", t, 0.2, y=200, size=64)
    else:
        tt = t - split
        img, _ = plate("p9_roof_commercial", 0, 0.42)
        if img is not None:
            F.image(img, (240, 170, 1440, 720), alpha=fade(tt, 0.05))
        F.text("Hotels. Hospitals. Offices.", W / 2, 990, 52, fade(tt, 0.3), 600, WHITE, "center")
        a = fade(tt, 0.55 * (T - split))
        F.circle(1600, 260, 110, AMBER, a, stroke=AMBER, sw=6, glow=True)
        F.text("3", 1600, 300, 120, a, 600, AMBER, "center")
        F.text("year warranty", 1600, 410, 28, a, 500, WHITE, "center")
    return F.out()


def sc14(t, T, V):
    F = Frame()
    F.bg(t, top=(0.95, 0.945, 0.93), bottom=(0.86, 0.86, 0.85), glow=(1, 1, 1), glow_r=0.6)
    a = fade(t, 0.1)
    lg = cv2.cvtColor(cv2.imread(LOGO, cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
    lw = 560
    lh = int(lg.shape[0] * lw / lg.shape[1])
    lg = cv2.resize(lg, (lw, lh), interpolation=cv2.INTER_AREA)
    img = skia.Image.fromarray(np.ascontiguousarray(lg), colorType=skia.ColorType.kRGBA_8888_ColorType)
    F.c.drawImageRect(img, skia.Rect.MakeXYWH((W - lw) / 2, 150, lw, lh), skia.SamplingOptions(skia.FilterMode.kLinear),
                      skia.Paint(Alphaf=a))
    dark = (0.09, 0.09, 0.10)
    F.text("Tell us about your property.", W / 2, 560, 54, fade(t, 0.4), 600, dark, "center")
    F.text("We'll size AVITOR for it.", W / 2, 630, 54, fade(t, 0.8), 600, dark, "center")
    F.text("jivoscs.com", W / 2, 730, 40, fade(t, 1.1), 500, (0.75, 0.02, 0.06), "center")
    F.text("Weather changes. AVITOR doesn't.", W / 2, 880, 40, fade(t, 0.55 * V + 0.6), 600, (0.2, 0.2, 0.22), "center")
    F.text("Jivo Smart Climtech · 3-year comprehensive warranty on the outdoor unit, terms apply.", W / 2, 1030, 20, fade(t, 1.4),
           400, (0.35, 0.35, 0.37), "center")
    return F.out()


SCENES = [("need", 8.0, "v01", 0.5, sc01), ("twice", 13.0, "v02", 0.5, sc02), ("vrf", 14.0, "v03", 0.5, sc03),
          ("one", 10.0, "v04", 0.6, sc04), ("heat", 9.0, "v05", 0.5, sc05), ("numbers", 14.0, "v06", 0.6, sc06),
          ("power", 11.0, "v07", 0.5, sc07), ("install", 24.0, "v08", 0.6, sc08), ("existing", 7.5, "v09", 0.4, sc09),
          ("leak", 10.0, "v10", 0.4, sc10), ("oneroom", 9.0, "v11", 0.5, sc11), ("app", 10.0, "v12", 0.5, sc12),
          ("property", 11.0, "v13", 0.5, sc13), ("close", 9.0, "v14", 0.5, sc14)]


def plan(vo_dir):
    durs = {}
    if vo_dir and os.path.exists(os.path.join(vo_dir, "vo.json")):
        durs = json.load(open(os.path.join(vo_dir, "vo.json")))["durations"]
    out, t = [], 0.0
    for i, (name, T, key, at, fn) in enumerate(SCENES):
        V = durs.get(key) or len(LINES_V8[key].split()) / 2.6
        T2 = round(max(T * 0.85, at + V + 0.55), 3)            # never long pauses: line + a breath
        out.append(dict(i=i, name=name, start=round(t, 3), T=T2, key=key, at=at, V=V, voiced=key in durs))
        t += T2
    return out, t


def load_anchors(fr):
    P.FR = fr
    P.ANC = {}
    for j in glob.glob(os.path.join(fr, "*.json")):
        try:
            P.ANC[os.path.basename(j)[:-5]] = json.load(open(j))
        except ValueError:
            pass


def render_scene(fr, S, i, out_mp4, ff="ffmpeg"):
    load_anchors(fr)
    s = S[i]
    fn = SCENES[i][4]
    n = int(round(s["T"] * FPS))
    p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
                          str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                          out_mp4], stdin=subprocess.PIPE)
    prev = None
    errs = 0
    for k in range(n):
        t = k / FPS
        try:
            f = fn(t, s["T"], s["V"])
        except Exception as e:                                  # a missing plate never kills the film
            errs += 1
            if errs < 4:
                print(f"{s['name']} t={t:.2f}: {e!r}", flush=True)
            f = prev if prev is not None else np.zeros((H, W, 3), np.float32)
        # quick cross-dissolve in from black at scene starts is done at concat time
        p.stdin.write((np.clip(f, 0, 1) * 255).astype(np.uint8).tobytes())
        prev = f
    p.stdin.close()
    p.wait()
    return errs


def main():
    mode = sys.argv[1]
    if mode == "plan":
        S, total = plan(None if sys.argv[2] in ("-", "") else sys.argv[2])
        json.dump({"scenes": S, "total": total}, open(sys.argv[3], "w"), indent=1)
        print("total", round(total, 1))
    elif mode == "scene":
        J = json.load(open(sys.argv[3]))
        print("errors", render_scene(sys.argv[2], J["scenes"], int(sys.argv[4]), sys.argv[5]))
    elif mode == "all":
        fr, vo, od = sys.argv[2], sys.argv[3], sys.argv[4]
        os.makedirs(od, exist_ok=True)
        S, total = plan(None if vo in ("-", "") else vo)
        only = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(len(S))
        for i in only:
            e = render_scene(fr, S, i, os.path.join(od, f"seg_{i:02d}.mp4"))
            print(S[i]["name"], round(S[i]["T"], 1), "s, errors", e, flush=True)
        print("total", round(total, 1))


if __name__ == "__main__":
    main()
