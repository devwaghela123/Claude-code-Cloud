"""Composite the Twin Test teaser: 11 s, 1280x720, 60 fps, no voice-over.

python -I twin_comp.py <plates_dir> <plates.json> <fonts_dir> <out.mp4>
Plates come from film/scenes/twin_test.py (8 times of day + x-ray layers + anchors.json).
Story: one day on the same power. 6 AM -> 4:48 PM the AC + geysers tower runs out, greys out and freezes;
the AVITOR tower keeps going to midnight, turns to x-ray and hot water climbs to the top floor.
"""
import json
import math
import subprocess
import sys
import wave

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PD, PJ, FD, OUT = sys.argv[1:5]
W, H, FPS, DUR = 1280, 720, 60, 11.0
N = int(DUR * FPS)
rng = np.random.default_rng(3)

plates = json.load(open(PJ))
HOURS = [6.0, 9.0, 12.0, 15.0, 16.75, 18.5, 20.0, 23.0]
IM = [cv2.imread(f"{PD}/plate_{p['name']}.png", cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float32) / 65535.0
      for p in plates]
PH, PW = IM[0].shape[:2]
XB = cv2.imread(f"{PD}/xray_base.png", cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float32) / 65535.0
XH = cv2.imread(f"{PD}/xray_hot.png", cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float32) / 65535.0
AN = json.load(open(f"{PD}/anchors.json"))


def font(name, size):
    return ImageFont.truetype(f"{FD}/{name}", size)


F_LABEL = font("SFPRODISPLAYMEDIUM.OTF", 20)
F_CLOCK = font("SFPRODISPLAYMEDIUM.OTF", 38)
F_SMALL = font("SFPRODISPLAYREGULAR.OTF", 14)
F_TITLE = font("SFPRODISPLAYBOLD.OTF", 46)
F_SUB = font("SFPRODISPLAYMEDIUM.OTF", 20)
F_FOOT = font("SFPRODISPLAYREGULAR.OTF", 12)


def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- clock
T_START, T_FREEZE, T_MID = 0.8, 6.0, 9.4
H_FREEZE = 6.0 + 0.6 * 18.0           # on AVITOR's daily budget the other tower lasts 60% of 6 AM-midnight


def hour_at(t):
    if t <= T_START:
        return 6.0
    if t <= T_FREEZE:
        return 6.0 + (H_FREEZE - 6.0) * (t - T_START) / (T_FREEZE - T_START)
    return min(24.0, H_FREEZE + (24.0 - H_FREEZE) * (t - T_FREEZE) / (T_MID - T_FREEZE))


def clock_text(h):
    h = min(h, 23.999)
    hh, mm = int(h), int(round((h % 1) * 60, 3))
    mm = mm if abs(h - H_FREEZE) < 1e-6 else mm - mm % 3
    suf = "AM" if hh < 12 else "PM"
    h12 = hh % 12 or 12
    return f"{h12}:{mm:02d} {suf}"


def plate_at(h):
    h = min(max(h, HOURS[0]), HOURS[-1])
    for i in range(len(HOURS) - 1):
        if h <= HOURS[i + 1]:
            a = (h - HOURS[i]) / (HOURS[i + 1] - HOURS[i])
            a = a * a * (3 - 2 * a)
            return IM[i] * (1 - a) + IM[i + 1] * a
    return IM[-1]


# ---------------------------------------------------------------- heat plumes over every split AC (left tower)
yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
plume_sprites = []
for a in AN["ac"]:
    if a["tower"] != 0:
        continue
    cx = (a["l"] + a["r"]) / 2 * PW
    cy = a["top"][1] * PH
    w = max(6.0, (a["r"] - a["l"]) * PW)
    plume_sprites.append((cx, cy, w))


def heat_layer(t, load):
    """Warm rising haze above each AC: heat thrown into the street. load 0..1 scales with the day's heat."""
    out = np.zeros((PH, PW), np.float32)
    for k, (cx, cy, w) in enumerate(plume_sprites):
        for j in range(3):
            ph = (t * 0.9 + k * 0.137 + j / 3.0) % 1.0
            py = cy - ph * w * 3.2
            px = cx + math.sin(t * 2.1 + k + j * 2.0) * w * 0.25
            r = w * (0.45 + ph * 0.9)
            x0, x1 = int(max(px - 3 * r, 0)), int(min(px + 3 * r, PW))
            y0, y1 = int(max(py - 3 * r, 0)), int(min(py + 3 * r, PH))
            if x1 <= x0 or y1 <= y0:
                continue
            g = np.exp(-(((xx[y0:y1, x0:x1] - px) ** 2) + ((yy[y0:y1, x0:x1] - py) ** 2) / 1.6) / (2 * r * r))
            out[y0:y1, x0:x1] += g * (1 - ph) * 0.55
    return out * load


def shimmer(img, t, amt):
    """Heat-shimmer displacement around the left tower's units."""
    if amt <= 0:
        return img
    n1 = cv2.GaussianBlur(rng_field[(int(t * 30)) % len(rng_field)], (0, 0), 2.0)
    dx = n1 * amt * 1.6
    dy = n1 * amt * 0.8
    m = heat_mask
    mx_, my_ = (xx + dx * m).astype(np.float32), (yy + dy * m).astype(np.float32)
    return cv2.remap(img, mx_, my_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


heat_mask = np.zeros((PH, PW), np.float32)
for cx, cy, w in plume_sprites:
    cv2.rectangle(heat_mask, (int(cx - w), int(cy - w * 3.5)), (int(cx + w), int(cy)), 1.0, -1)
heat_mask = cv2.GaussianBlur(heat_mask, (0, 0), 3)
rng_field = [rng.standard_normal((PH, PW)).astype(np.float32) for _ in range(12)]

# ---------------------------------------------------------------- x-ray reveal maps (right tower)
floors = [f for f in AN["floors"] if f["tower"] == 1]
floors.sort(key=lambda f: -f["y1"])                   # bottom first
shaft_x = AN["shaft"][0]["x"] * PW
floor_idx = np.full((PH, PW), -1, np.int16)
for i, f in enumerate(floors):
    floor_idx[int(f["y0"] * PH):int(math.ceil(f["y1"] * PH)) + 1, :] = i
dist_x = np.abs(xx - shaft_x)
riser = dist_x < 3.0
tw = [t_ for t_ in AN["towers"] if t_["tower"] == 1][0]
T_SCAN0, T_SCAN1, T_CLIMB0, T_CLIMB1 = 7.0, 7.7, 7.75, 9.35
y_top, y_base = tw["top"] * PH, floors[0]["y1"] * PH
half_max = (tw["r"] - tw["l"]) * PW * 0.5


def xray_right(base, t):
    """Right tower turns to x-ray (scan from the bottom), then hot water climbs floor by floor."""
    s = ease((t - T_SCAN0) / (T_SCAN1 - T_SCAN0))
    if s <= 0:
        return base
    ys = y_base + 20 - s * (y_base + 20 - y_top + 30)
    rev = ss(yy, ys - 6, ys + 6)                       # 1 below the scan line
    dim = 1.0 - 0.62 * ss(t, T_SCAN0, T_SCAN1)
    img = base * dim + XB * 0.62 * rev[..., None]
    line = np.exp(-((yy - ys) ** 2) / 8.0) * (np.abs(xx - (tw["l"] + tw["r"]) / 2 * PW) < half_max + 18) * (1 - s ** 4)
    img += line[..., None] * np.array([0.55, 0.85, 1.0], np.float32) * 1.2
    if t > T_CLIMB0:
        span = (T_CLIMB1 - T_CLIMB0) / len(floors)
        ylev = y_base - min(1.0, (t - T_CLIMB0) / (T_CLIMB1 - T_CLIMB0)) * (y_base - y_top)
        prog = np.array([np.clip((t - T_CLIMB0 - i * span) / 0.28, 0, 1) for i in range(len(floors))], np.float32)
        p = np.where(floor_idx >= 0, prog[np.clip(floor_idx, 0, None)], 0.0)
        m = (dist_x < p * half_max).astype(np.float32)
        m = np.maximum(m, (riser & (yy > ylev)).astype(np.float32))
        m = cv2.GaussianBlur(m, (0, 0), 1.2)
        hot = XH * m[..., None]
        glow = cv2.GaussianBlur(hot, (0, 0), 6)
        under = cv2.GaussianBlur(hot.max(2), (0, 0), 3)[..., None]
        img = img * (1 - np.clip(under * 1.6, 0, 0.75)) + hot * 1.0 + glow * 1.4
        # the room each line feeds warms up as it arrives
        for i, f in enumerate(floors):
            if prog[i] >= 1.0:
                a = min(1.0, (t - T_CLIMB0 - i * span - 0.28) / 0.3)
                yc = (f["y0"] + f["y1"]) / 2 * PH
                for sx in (-1, 1):
                    xc = shaft_x + sx * half_max * 0.86
                    x0, x1, y0, y1 = int(xc - 30), int(xc + 30), int(yc - 20), int(yc + 20)
                    g = np.exp(-(((xx[y0:y1, x0:x1] - xc) ** 2) / 300 + ((yy[y0:y1, x0:x1] - yc) ** 2) / 60))
                    img[y0:y1, x0:x1] += g[..., None] * np.array([1.0, 0.45, 0.12], np.float32) * 0.35 * a
    return img


# ---------------------------------------------------------------- framing
def view(img, k, cx, cy, ow, oh):
    """Crop the plate around (cx, cy) (plate-normalised) with zoom k, resize to ow x oh."""
    base = PW / W                                       # plate px per output px at k = 1
    s = base / k
    M = np.array([[1 / s, 0, ow / 2 - cx * PW / s], [0, 1 / s, oh / 2 - cy * PH / s]], np.float32)
    return cv2.warpAffine(img, M, (ow, oh), flags=cv2.INTER_AREA if s > 1 else cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REPLICATE)


def rounded_mask(w, h, r):
    m = np.zeros((h * 4, w * 4), np.uint8)
    cv2.rectangle(m, (r * 4, 0), (w * 4 - r * 4, h * 4), 255, -1)
    cv2.rectangle(m, (0, r * 4), (w * 4, h * 4 - r * 4), 255, -1)
    for cx_, cy_ in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        cv2.circle(m, (cx_ * 4, cy_ * 4), r * 4, 255, -1)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0


BG = np.array([0x0c, 0x1d, 0x42], np.float32) / 255.0 * 0.55     # AVITOR navy, deepened


def grey(img, a):
    l = (img * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
    g = l * np.array([0.96, 0.98, 1.0], np.float32) * 0.78
    return img * (1 - a) + g * a


# ---------------------------------------------------------------- overlay (text, bars)
def draw_hud(d, x, align, label, clock, level, alpha, caption=None, cap_alpha=0.0, bar_col=(255, 255, 255)):
    a = int(255 * alpha)
    if a <= 0:
        return
    def txt(xy, s, f, fill, anchor):
        d.text(xy, s, font=f, fill=fill, anchor=anchor)
    anc = "la" if align == "l" else "ra"
    txt((x, 40), label, F_LABEL, (255, 255, 255, int(a * 0.92)), anc)
    txt((x, 66), clock, F_CLOCK, (255, 255, 255, a), anc)
    bw, bh, by = 150, 5, 128
    bx0 = x if align == "l" else x - bw
    d.rounded_rectangle((bx0, by, bx0 + bw, by + bh), radius=3, fill=(255, 255, 255, int(a * 0.22)))
    if level > 0.004:
        fw = max(bh, int(bw * level))
        fx0 = bx0 if align == "l" else bx0
        d.rounded_rectangle((fx0, by, fx0 + fw, by + bh), radius=3, fill=(*bar_col, a))
    txt((x, by + 14), "Power for the day", F_SMALL, (255, 255, 255, int(a * 0.6)), anc)
    if caption and cap_alpha > 0:
        txt((x, by + 36), caption, F_SUB, (255, 196, 160, int(255 * cap_alpha)), anc)


def overlay(t, h_left, h_right, lv_l, lv_r, split):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    hud_a = ease((t - 0.9) / 0.6)
    # each tower keeps its own scoreboard on its outer side; after the split they sit inside their cards
    xl = 40 + split * 8
    xr = W - 40 - split * 8
    cap_a = ease((t - (T_FREEZE + 0.35)) / 0.4)
    draw_hud(d, xl, "l", "AC + geysers", clock_text(h_left), lv_l, hud_a * (1 - 0.35 * split),
             caption="Out of power", cap_alpha=cap_a * (1 - ease((t - 9.5) / 0.5) * 0.5))
    draw_hud(d, xr, "r", "AVITOR", clock_text(h_right) if h_right < 24 else "12:00 AM", lv_r, hud_a,
             bar_col=(150, 220, 255))
    # x-ray caption
    xa = ease((t - 7.9) / 0.4) * (1 - ease((t - 9.45) / 0.3))
    if xa > 0:
        d.text((W - 52 - split * 6, H - 64), "Hot water on every floor", font=F_SUB, fill=(255, 190, 140, int(255 * xa)),
               anchor="ra")
    # end title
    ea = ease((t - 9.6) / 0.5)
    if ea > 0:
        d.rounded_rectangle((0, 0, 0, 0), radius=1)
        d.text((W / 2, H - 118), "Same power. All day.", font=F_TITLE, fill=(255, 255, 255, int(255 * ea)), anchor="ma")
        d.text((W / 2, H - 62), "Up to 40% less power than ACs + geysers.*", font=F_SUB,
               fill=(255, 255, 255, int(230 * ea)), anchor="ma")
        d.text((W / 2, H - 30), "*Illustration. Savings depend on how much cooling and hot water you use together.",
               font=F_FOOT, fill=(255, 255, 255, int(150 * ea)), anchor="ma")
    a = np.asarray(o).astype(np.float32) / 255.0
    sh = cv2.GaussianBlur(a[..., 3], (0, 0), 3.0) * 0.45            # soft shadow under all type
    out = np.zeros_like(a)
    out[..., 3] = 1 - (1 - a[..., 3]) * (1 - sh)
    out[..., :3] = a[..., :3] * a[..., 3:4] / np.maximum(out[..., 3:4], 1e-4)
    return out


# ---------------------------------------------------------------- render loop
MARGIN, GAP, RAD = 14, 12, 18
top_scrim = (1 - ss(np.arange(H, dtype=np.float32), 0, H * 0.32))[:, None, None]
cw = (W - 2 * MARGIN - GAP) // 2
ch = H - 2 * MARGIN
card_mask = rounded_mask(cw, ch, RAD)
frozen = None
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
                         "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT + ".video.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    t = n / FPS
    h_l = min(hour_at(t), H_FREEZE)
    h_r = hour_at(t)
    lv_l = max(0.0, 1 - (h_l - 6.0) / (H_FREEZE - 6.0))
    lv_r = max(0.0, 1 - (h_r - 6.0) / 18.0)
    load = 0.55 + 0.45 * math.sin(max(0.0, min(1.0, (h_l - 6.0) / 12.0)) * math.pi)
    k = 1.0 + 0.06 * (t / DUR)
    split = ease((t - T_FREEZE) / 0.7)
    # live plate for both towers (left only used until the freeze)
    if t < T_FREEZE or frozen is None:
        img = plate_at(h_l)
        img = shimmer(img, t, load * ss(t, 0.8, 1.6))
        heat = heat_layer(t, load * ss(t, 0.8, 1.8))
        img = img + heat[..., None] * np.array([1.0, 0.42, 0.12], np.float32) * 0.4
        if t >= T_FREEZE - 1e-6 or n == int(T_FREEZE * FPS):
            frozen = img.copy()
        left_src = img
    else:
        left_src = frozen
    right_src = plate_at(h_r)
    right_src = xray_right(right_src, t)
    if split <= 0:
        full = view(left_src if t < T_FREEZE else right_src, k, 0.5, 0.5, W, H)
        frame = full
    else:
        # the frame splits into two cards; each card re-centres on its own tower
        frame = np.empty((H, W, 3), np.float32)
        frame[:] = BG
        tl = [t_ for t_ in AN["towers"] if t_["tower"] == 0][0]
        cxl = (tl["l"] + tl["r"]) / 2
        cxr = (tw["l"] + tw["r"]) / 2
        # card-space view: blend from "half of the full frame" to "tower centred in its card"
        kz = k * (1.0 - 0.06 * split)
        lx = 0.5 * (1 - split) + (cxl - 0.022) * split      # towers sit a touch inward, scoreboards outward
        rx = 0.5 * (1 - split) + (cxr + 0.022) * split
        offl = (W / 2 - (MARGIN + cw / 2)) * (1 - split)       # where the card's centre sits in the full frame
        offr = ((MARGIN + cw + GAP + cw / 2) - W / 2) * (1 - split)
        lv = view(left_src, kz, lx, 0.5, W, H)
        rv = view(right_src, kz, rx, 0.5, W, H)
        # crop each view to its card
        lcx = int(W / 2 - offl)
        rcx = int(W / 2 + offr)
        lcard = lv[MARGIN:MARGIN + ch, max(0, lcx - cw // 2):max(0, lcx - cw // 2) + cw]
        rcard = rv[MARGIN:MARGIN + ch, rcx - cw // 2:rcx - cw // 2 + cw]
        lcard = grey(lcard, ease((t - T_FREEZE) / 0.5))
        sl = 1.0 - 0.025 * split
        lc = cv2.resize(lcard, (int(cw * sl), int(ch * sl)), interpolation=cv2.INTER_AREA)
        lm = cv2.resize(card_mask, (lc.shape[1], lc.shape[0]))[..., None]
        oy, ox = MARGIN + (ch - lc.shape[0]) // 2, MARGIN + (cw - lc.shape[1]) // 2
        # cross-fade from the seamless full frame to the cards so the split reads as a gentle break
        full = view(left_src, k, 0.5, 0.5, W, H)
        full[:, W // 2:] = view(right_src, k, 0.5, 0.5, W, H)[:, W // 2:]
        region = frame[oy:oy + lc.shape[0], ox:ox + lc.shape[1]]
        frame[oy:oy + lc.shape[0], ox:ox + lc.shape[1]] = region * (1 - lm) + lc * lm
        rm = card_mask[..., None]
        rx0 = MARGIN + cw + GAP
        frame[MARGIN:MARGIN + ch, rx0:rx0 + cw] = frame[MARGIN:MARGIN + ch, rx0:rx0 + cw] * (1 - rm) + rcard * rm
        sb = ease((t - T_FREEZE) / 0.35)
        frame = full * (1 - sb) + frame * sb
    # top scrim so the scoreboards read on any sky
    frame = frame * (1 - 0.32 * top_scrim)
    # bottom gradient for the end title
    ea = ease((t - 9.4) / 0.6)
    if ea > 0:
        g = ss(np.arange(H, dtype=np.float32), H * 0.62, H * 0.98)[:, None, None]
        frame = frame * (1 - 0.72 * g * ea)
    ov = overlay(t, h_l, h_r, lv_l, lv_r, split)
    frame = frame * (1 - ov[..., 3:4]) + ov[..., :3] * ov[..., 3:4]
    # vignette, fade in / out, grain
    fade = ease(t / 0.8) * (1 - ease((t - (DUR - 0.45)) / 0.45))
    frame = frame * fade
    frame += rng.standard_normal((H, W, 1)).astype(np.float32) * 0.006
    out = np.clip(frame * 255 + 0.5, 0, 255).astype(np.uint8)
    proc.stdin.write(out.tobytes())
    if n % 60 == 0:
        print("frame", n, flush=True)
proc.stdin.close()
proc.wait()

# ---------------------------------------------------------------- sound design (no voice)
SR = 48000
ts = np.arange(int(SR * DUR)) / SR
L = np.zeros_like(ts)
R = np.zeros_like(ts)


def env(a, b, c, d):
    return np.clip((ts - a) / max(b - a, 1e-3), 0, 1) * np.clip((d - ts) / max(d - c, 1e-3), 0, 1)


def lp_fast(x, hz):
    k = max(3, int(SR / hz) | 1)
    return np.convolve(x, np.hanning(k) / np.hanning(k).sum(), mode="same")


noise = rng.standard_normal(len(ts))
city = lp_fast(noise, 300) * 0.9 + lp_fast(rng.standard_normal(len(ts)), 900) * 0.15
bed = city * env(0, 1.0, DUR - 0.8, DUR) * 0.5
L += bed
R += bed
# left: many compressors + fans, louder at midday; slows and stops at the freeze ("power down")
t_f = T_FREEZE
slow = np.where(ts < t_f, 1.0, np.clip(1 - (ts - t_f) / 0.55, 0, 1) ** 1.5)
phase_rate = 0.55 + 0.45 * slow
hum = np.zeros_like(ts)
for i, f0 in enumerate((98, 104, 111, 117, 123, 131, 139, 147)):
    ph = np.cumsum(2 * math.pi * f0 * (0.98 + 0.04 * rng.random()) * phase_rate / SR)
    hum += np.sin(ph) * 0.12 + np.sin(2 * ph) * 0.05 + np.sin(3 * ph + 1) * 0.025
fan = lp_fast(rng.standard_normal(len(ts)), 1400) - lp_fast(rng.standard_normal(len(ts)), 250)
dayload = np.interp(ts, [0, 0.8, 3.5, 6.0], [0.4, 0.5, 1.0, 0.85])
left_sys = (hum * 0.55 + fan * 0.9) * dayload * env(0.6, 1.6, t_f + 0.45, t_f + 0.6) * slow
L += left_sys * 0.95
R += left_sys * 0.35
# thud at the freeze
th = np.exp(-np.clip(ts - t_f - 0.05, 0, None) * 18) * np.sin(2 * math.pi * 52 * (ts - t_f)) * (ts > t_f + 0.05)
L += th * 0.55
R += th * 0.3
# right: one soft distant hum all day
ph = np.cumsum(2 * math.pi * 86 / SR * np.ones_like(ts))
rh = (np.sin(ph) * 0.06 + np.sin(2 * ph) * 0.015) * env(0.6, 2.0, DUR - 0.8, DUR)
R += rh
L += rh * 0.3
# hour ticks during the time-lapse
for hr in range(7, 24):
    tt_ = None
    for n_ in range(N):
        if hour_at(n_ / FPS) >= hr:
            tt_ = n_ / FPS
            break
    if tt_ is None or tt_ > 9.4:
        continue
    pan = 0.5 if tt_ < t_f else 0.85
    click = np.exp(-np.clip(ts - tt_, 0, None) * 90) * (ts >= tt_) * np.sin(2 * math.pi * 2600 * (ts - tt_))
    L += click * 0.05 * (1 - pan) * 2
    R += click * 0.05 * pan * 2
# x-ray scan: airy rising sweep
sw = lp_fast(rng.standard_normal(len(ts)), 3000) * env(T_SCAN0 - 0.1, T_SCAN0 + 0.3, T_SCAN1 - 0.1, T_SCAN1 + 0.25)
R += sw * 0.35
L += sw * 0.12
# the climb: one soft note per floor, rising (pentatonic)
scale = [0, 2, 4, 7, 9]
span = (T_CLIMB1 - T_CLIMB0) / len(floors)
for i in range(len(floors)):
    t0 = T_CLIMB0 + i * span
    semi = scale[i % 5] + 12 * (i // 5)
    f = 392.0 * 2 ** (semi / 12)
    e = np.exp(-np.clip(ts - t0, 0, None) * 5.5) * (ts >= t0)
    note = (np.sin(2 * math.pi * f * (ts - t0)) + 0.3 * np.sin(4 * math.pi * f * (ts - t0))) * e
    R += note * 0.07
    L += note * 0.03
# resolve: warm chord under the title
for f in (196.0, 246.9, 293.7, 392.0):
    e = env(9.45, 10.0, DUR - 0.6, DUR)
    c = np.sin(2 * math.pi * f * ts) * e * 0.035
    L += c
    R += c
mix = np.stack([L, R], 1)
mix = lp_fast(mix[:, 0], 9000), lp_fast(mix[:, 1], 9000)
mix = np.stack(mix, 1)
mix /= np.abs(mix).max() / 0.85
with wave.open(OUT + ".wav", "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", OUT + ".video.mp4", "-i", OUT + ".wav", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
print("done", OUT)
