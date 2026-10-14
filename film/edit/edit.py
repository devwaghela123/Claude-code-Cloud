"""Final edit: 3D plates + Apple-style motion graphics + type + film look, piped to ffmpeg.

python edit.py <frames_root> <gfx_dir> <font_dir> <out.mp4> [--only seg] [--still t]
"""
import argparse
import math
import os
import subprocess
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("frames")
ap.add_argument("gfx")
ap.add_argument("fonts")
ap.add_argument("out")
ap.add_argument("--still", type=float, nargs="*", default=None)
a = ap.parse_args()
W, H, FPS = 1280, 720, 24
DUR = 124.0
BG = np.array([14, 17, 23], np.float32) / 255
CARD = (27, 33, 43)
AMBER = ((255, 210, 122), (255, 122, 61))
COOL = ((212, 243, 255), (111, 168, 255))
GREEN = ((138, 240, 122), (45, 212, 191))
WHITE = ((255, 255, 255), (255, 255, 255))


# ---------------------------------------------------------------- helpers
def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


@lru_cache(maxsize=None)
def font(weight, size):
    return ImageFont.truetype(os.path.join(a.fonts, f"SFPRODISPLAY{weight}.OTF"), size)


@lru_cache(maxsize=256)
def text_rgba(text, weight, size, grad=None, track=-0.5):
    """Text as RGBA. grad = ((r,g,b),(r,g,b)) left-to-right gradient."""
    f = font(weight, size)
    w = int(sum(f.getlength(c) + track for c in text)) + 8
    h = int(size * 1.35)
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    x = 2
    for c in text:
        d.text((x, 0), c, font=f, fill=255)
        x += f.getlength(c) + track
    if grad is None:
        grad = WHITE
    g = np.linspace(0, 1, w)[None, :, None]
    col = (np.array(grad[0])[None, None] * (1 - g) + np.array(grad[1])[None, None] * g)
    col = np.repeat(col, h, axis=0).astype(np.uint8)
    im = Image.fromarray(col, "RGB").convert("RGBA")
    im.putalpha(mask)
    return im


def rich(parts, size, weight="BOLD"):
    """Concatenate (text, grad) parts on one line."""
    ims = [text_rgba(t, weight, size, g) for t, g in parts]
    w = sum(i.width for i in ims) - 8 * (len(ims) - 1)
    h = max(i.height for i in ims)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = 0
    for i in ims:
        out.alpha_composite(i, (x, 0))
        x += i.width - 8
    return out


def put(base, im, x, y, alpha=1.0, blur=0.0, anchor="lt", shadow=0.0, scale=1.0):
    """Composite an RGBA PIL image onto the float frame."""
    if alpha <= 0.003:
        return base
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if anchor[0] == "m":
        x -= im.width / 2
    elif anchor[0] == "r":
        x -= im.width
    if anchor[1] == "m":
        y -= im.height / 2
    elif anchor[1] == "b":
        y -= im.height
    x, y = int(round(x)), int(round(y))
    layers = []
    if shadow > 0:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh.putalpha(im.getchannel("A").point(lambda v: int(v * shadow)))
        pad = 30
        shb = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        shb.alpha_composite(sh, (pad, pad + 3))
        layers.append((shb.filter(ImageFilter.GaussianBlur(14)), x - pad, y - pad))
    if blur > 0.3:
        pad = int(blur * 3)
        b = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        b.alpha_composite(im, (pad, pad))
        layers.append((b.filter(ImageFilter.GaussianBlur(blur)), x - pad, y - pad))
    else:
        layers.append((im, x, y))
    for li, lx, ly in layers:
        arr = np.asarray(li, np.float32) / 255
        x0, y0 = max(lx, 0), max(ly, 0)
        x1, y1 = min(lx + li.width, W), min(ly + li.height, H)
        if x1 <= x0 or y1 <= y0:
            continue
        sub = arr[y0 - ly:y1 - ly, x0 - lx:x1 - lx]
        al = sub[..., 3:4] * alpha
        base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - al) + sub[..., :3] * al
    return base


def type_in(base, im, x, y, t, t0, t1, anchor="lt", shadow=0.55, rise=14):
    """Apple-style: fades up out of a soft blur, holds, then leaves upward."""
    if t < t0 or t > t1:
        return base
    i = ease((t - t0) / 0.6)
    o = 1 - smooth((t - (t1 - 0.45)) / 0.45)
    k = min(i, o)
    return put(base, im, x, y + rise * (1 - i) - 8 * (1 - o), alpha=k, blur=10 * (1 - i), anchor=anchor, shadow=shadow * k)


@lru_cache(maxsize=96)
def load(path):
    return np.asarray(Image.open(path).convert("RGB"), np.float32) / 255


def plate(name, start, t, offset=0.0):
    """3D frame for segment-local time t from a rendered sequence."""
    d = os.path.join(a.frames, name)
    n = int(t * FPS + offset * FPS)
    f = start + max(0, n)
    path = os.path.join(d, f"f{f:04d}.png")
    while not os.path.exists(path) and f > start:
        f -= 1
        path = os.path.join(d, f"f{f:04d}.png")
    return load(path).copy()


def fit(img, w, h, cx=0.5):
    """Crop an image (float HxWx3) to aspect w:h around horizontal centre cx, resize to w x h."""
    ih, iw = img.shape[:2]
    cw = min(iw, int(ih * w / h))
    x0 = int(np.clip(cx * iw - cw / 2, 0, iw - cw))
    pil = Image.fromarray((img[:, x0:x0 + cw] * 255).astype(np.uint8))
    return np.asarray(pil.resize((w, h), Image.LANCZOS), np.float32) / 255


@lru_cache(maxsize=64)
def rmask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return np.asarray(m, np.float32)[..., None] / 255


def panel(base, img, x, y, w, h, alpha=1.0, r=26):
    x, y = int(x), int(y)
    m = rmask(w, h, r) * alpha
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return base
    sub = img[y0 - y:y1 - y, x0 - x:x1 - x]
    mm = m[y0 - y:y1 - y, x0 - x:x1 - x]
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - mm) + sub * mm
    return base


def bg():
    return np.ones((H, W, 3), np.float32) * BG


def gfx(name):
    return Image.open(os.path.join(a.gfx, name)).convert("RGBA")


@lru_cache(maxsize=None)
def gfx_np(name, w, h, blur=0):
    im = Image.open(os.path.join(a.gfx, name)).convert("RGB")
    sc = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((l, t, l + w, t + h))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im, np.float32) / 255


def zoom(img, s, cx=0.5, cy=0.5):
    if abs(s - 1) < 1e-4:
        return img
    pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    w, h = W / s, H / s
    box = (cx * W - w / 2, cy * H - h / 2, cx * W + w / 2, cy * H + h / 2)
    return np.asarray(pil.transform((W, H), Image.EXTENT, box, Image.BICUBIC), np.float32) / 255


def blur_np(img, r):
    if r < 0.3:
        return img
    pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    return np.asarray(pil.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


# ---------------------------------------------------------------- film look
RNG = np.random.default_rng(3)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
R2 = ((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2
VIGN = (1 - 0.22 * np.clip(R2, 0, 2) ** 1.3)[..., None]


def film(img, grain=0.012, bloom=0.16):
    lum = img.mean(axis=2, keepdims=True)
    hi = np.clip((lum - 0.72) / 0.28, 0, 1) * img
    small = Image.fromarray((np.clip(hi, 0, 1) * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    glow = np.asarray(small.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR), np.float32) / 255
    img = img + glow * bloom * np.array([1.0, 0.93, 0.85], np.float32)
    # lateral chromatic aberration: red slightly larger, blue slightly smaller, towards the edges
    r = Image.fromarray((np.clip(img[..., 0], 0, 1) * 255).astype(np.uint8))
    b = Image.fromarray((np.clip(img[..., 2], 0, 1) * 255).astype(np.uint8))
    s = 1.0012
    r = r.transform((W, H), Image.EXTENT, (W / 2 - W / 2 / s, H / 2 - H / 2 / s, W / 2 + W / 2 / s, H / 2 + H / 2 / s), Image.BILINEAR)
    b = b.transform((W, H), Image.EXTENT, (W / 2 - W / 2 * s, H / 2 - H / 2 * s, W / 2 + W / 2 * s, H / 2 + H / 2 * s), Image.BILINEAR)
    img = np.stack([np.asarray(r, np.float32) / 255, img[..., 1], np.asarray(b, np.float32) / 255], axis=2)
    img = img * VIGN
    img = img + RNG.normal(0, grain, (H, W, 1)).astype(np.float32)
    return np.clip(img, 0, 1)


# ---------------------------------------------------------------- the timeline
VO = [("v01", 5.4), ("v02", 12.6), ("v03", 25.0), ("v04", 29.4), ("v05", 35.3), ("v06", 43.4), ("v07", 51.0),
      ("v08", 62.8), ("v09", 74.5), ("v10", 83.0), ("v11", 88.9), ("v12", 101.3), ("v13", 106.8), ("v14", 115.6)]
SEG = [  # name, start, end
    ("macro", 0.0, 5.0), ("reveal", 5.0, 12.0), ("hardway", 12.0, 24.0), ("merge", 24.0, 29.0), ("lift", 29.0, 35.0),
    ("flow", 35.0, 43.0), ("liters", 43.0, 50.5), ("evening", 50.5, 62.5), ("switch", 62.5, 73.5), ("phone", 73.5, 82.5),
    ("water", 82.5, 88.5), ("grid", 88.5, 101.0), ("who", 101.0, 106.5), ("models", 106.5, 110.5), ("close", 110.5, 120.5),
    ("end", 120.5, 124.0)]


def seg_hardway(t, T):
    img = bg()
    k = ease((t - 0.2) / 0.7) * (1 - smooth((t - 2.3) / 0.4))
    img = put(img, rich([("Most homes do it the ", WHITE), ("hard way.", AMBER)], 64), W / 2, H / 2, alpha=k,
              blur=8 * (1 - ease((t - 0.2) / 0.7)), anchor="mm")
    pw, ph, gap = 392, 560, 30
    x0 = (W - 3 * pw - 2 * gap) / 2
    starts = (2.6, 4.7, 8.0)
    srcs = [lambda tt: fit(plate("problem", 1, tt + 2.6), pw, ph),
            lambda tt: fit(plate("problem", 337, tt), pw, ph),
            None]
    labels = [[("Heat, ", WHITE), ("thrown out.", AMBER)], [("Heat, ", WHITE), ("made again.", AMBER)], [("Paid for, ", WHITE), ("twice.", AMBER)]]
    for i in range(3):
        if t < starts[i]:
            continue
        lt = t - starts[i]
        e = ease(lt / 0.8)
        x = x0 + i * (pw + gap) + 90 * (1 - e)
        if i < 2:
            pimg = srcs[i](lt)
        else:
            pimg = meter(lt, pw, ph)
        img = panel(img, pimg, x, 44, pw, ph, alpha=e)
        img = put(img, rich(labels[i], 34), x + pw / 2, 650, alpha=ease((lt - 0.4) / 0.6), anchor="mm")
    return img


def meter(lt, w, h):
    """An electricity meter racing: digits spin, a bar fills red."""
    p = Image.new("RGB", (w, h), CARD)
    d = ImageDraw.Draw(p)
    d.rounded_rectangle([40, 150, w - 40, 330], radius=18, fill=(10, 12, 16))
    val = 48213.0 + (lt ** 1.6) * 260
    s = f"{val:08.1f}"
    d.text((w / 2, 240), s, font=font("BOLD", 64), fill=(255, 150, 70), anchor="mm")
    d.text((w / 2, 120), "ELECTRICITY  ·  kWh", font=font("MEDIUM", 22), fill=(150, 156, 168), anchor="mm")
    fill = min(1.0, 0.25 + lt * 0.18)
    d.rounded_rectangle([60, 420, w - 60, 444], radius=12, fill=(45, 50, 60))
    d.rounded_rectangle([60, 420, 60 + (w - 120) * fill, 444], radius=12, fill=(255, 106, 61))
    d.text((w / 2, 480), "AC  +  heater", font=font("MEDIUM", 24), fill=(190, 195, 205), anchor="mm")
    return np.asarray(p, np.float32) / 255


def seg_merge(t, T):
    hero = plate("roof_day", 289, t)
    if t >= 1.0:
        img = hero
    else:
        img = bg()
        e = ease(t / 1.0)
        pw, ph, gap = 392, 560, 30
        x0 = (W - 3 * pw - 2 * gap) / 2
        for i, src in enumerate((fit(plate("problem", 1, 12.0 + t), pw, ph), fit(plate("problem", 337, 7.3 + t), pw, ph), meter(4.0 + t, pw, ph))):
            cx = x0 + i * (pw + gap) + pw / 2
            nx = cx + (W / 2 - cx) * e
            img = panel(img, src, nx - pw / 2, 44, pw, ph, alpha=1 - e)
        # the centre panel grows into the full AVITOR shot
        w = int(pw + (W - pw) * e)
        h = int(ph + (H - ph) * e)
        img = panel(img, fit(hero, w, h), (W - w) / 2, 44 * (1 - e), w, h, r=int(26 * (1 - e)) + 1)
    return type_in(img, rich([("AVITOR stops you ", WHITE), ("paying twice.", AMBER)], 54), W / 2, 600, t, 1.4, 4.8, anchor="mm")


def seg_liters(t, T):
    img = zoom(gfx_np("deck/image-5-11.png", W, H, blur=3), 1.0 + 0.05 * t / T) * 0.55
    n = int(570 * ease((t - 0.4) / 1.8))
    big = text_rgba(f"{n}", "BOLD", 230, AMBER, track=-4)
    img = put(img, big, W / 2, 300, alpha=ease((t - 0.3) / 0.5), anchor="mm", shadow=0.4)
    img = type_in(img, text_rgba("liters of hot water. Every hour.", "MEDIUM", 40), W / 2, 450, t, 1.2, T, anchor="mm")
    img = type_in(img, text_rgba("From a 5 TR AVITOR", "REGULAR", 22, ((160, 168, 180), (160, 168, 180))), W / 2, 515, t, 1.8, T, anchor="mm", shadow=0)
    return img


def seg_evening(t, T):
    img = bg()
    pw, ph, gap = 392, 560, 30
    x0 = (W - 3 * pw - 2 * gap) / 2
    shots_ = [("interior", 145, 0.40), ("interior", 433, 0.55), ("interior", 721, 0.63)]
    labels = [[("Cool air, ", COOL), ("down to 16 °C", WHITE)], [("Warm air, ", AMBER), ("up to 30 °C", WHITE)], [("Hot water, ", AMBER), ("up to 55 °C", WHITE)]]
    lab_t = (0.5, 2.0, 3.5)
    for i, (nm, st, cx) in enumerate(shots_):
        e = ease((t - 0.15 * i) / 0.8)
        src = fit(plate(nm, st, t), pw, ph, cx=cx)
        if i == 1:
            src = np.clip(src * np.array([1.08, 1.0, 0.88], np.float32), 0, 1)   # warm-air room reads warmer
        x = x0 + i * (pw + gap)
        img = panel(img, src, x, 44 + 40 * (1 - e), pw, ph, alpha=e)
        chip = rich([("●  ", ((52, 199, 89), (52, 199, 89))), ("On · 7:42 PM", WHITE)], 20, "MEDIUM")
        cbg = Image.new("RGBA", (chip.width + 28, chip.height + 10), (0, 0, 0, 0))
        ImageDraw.Draw(cbg).rounded_rectangle([0, 0, cbg.width - 1, cbg.height - 1], radius=cbg.height // 2, fill=(14, 17, 23, 170))
        cbg.alpha_composite(chip, (14, 6))
        img = put(img, cbg, x + 18, 62 + 40 * (1 - e), alpha=e)
        img = put(img, rich(labels[i], 30), x + pw / 2, 650, alpha=ease((t - lab_t[i]) / 0.6), anchor="mm")
    k = ease((t - 5.2) / 0.7)
    if k > 0:
        img = img * (1 - 0.55 * k)
        img = put(img, text_rgba("All at the same time.", "BOLD", 64), W / 2, H / 2, alpha=k, blur=8 * (1 - k), anchor="mm", shadow=0.6)
    return img


TILES = [  # x, y, w, h, texture, lines
    (40, 40, 900, 620, "image-5-3.png", [("Up to", "MEDIUM", 44, WHITE), ("40%", "BOLD", 200, GREEN), ("less power*", "BOLD", 56, WHITE), ("than a separate AC and geyser", "REGULAR", 30, WHITE)]),
    (968, 40, 520, 300, "image-5-8.png", [("Cool air, down to", "MEDIUM", 32, WHITE), ("16 °C", "BOLD", 110, COOL)]),
    (968, 368, 520, 292, "image-5-7.png", [("Warm air, up to", "MEDIUM", 32, WHITE), ("30 °C", "BOLD", 110, AMBER)]),
    (1516, 40, 520, 620, "image-5-6.png", []),
    (2064, 40, 456, 300, None, [("24×7", "BOLD", 120, COOL), ("Cooling and hot water, together", "REGULAR", 26, WHITE)]),
    (2064, 368, 456, 292, None, [("Twin built-in", "BOLD", 48, WHITE), ("pumps", "BOLD", 48, WHITE)]),
    (40, 688, 600, 330, "image-5-10.png", [("Chilled water, down to", "MEDIUM", 32, WHITE), ("7 °C", "BOLD", 120, COOL)]),
    (668, 688, 600, 330, "image-5-11.png", [("Hot water, up to", "MEDIUM", 32, WHITE), ("55 °C", "BOLD", 120, AMBER)]),
    (1296, 688, 440, 330, None, [("Anti-corrosive", "BOLD", 44, WHITE), ("coil", "BOLD", 44, WHITE)]),
    (1764, 688, 756, 330, None, [("Alerts on", "BOLD", 56, WHITE), ("your phone", "BOLD", 56, GREEN)]),
    (40, 1046, 1000, 354, "image-5-12.png", [("3-year", "BOLD", 130, AMBER), ("comprehensive warranty*", "MEDIUM", 36, WHITE)]),
    (1068, 1046, 700, 354, None, [("Safe mode,", "BOLD", 60, WHITE), ("not breakdown", "BOLD", 60, AMBER)]),
    (1796, 1046, 724, 354, None, [("Only water", "BOLD", 60, COOL), ("inside your home", "BOLD", 44, WHITE)]),
]


@lru_cache(maxsize=1)
def grid_canvas():
    cv = Image.new("RGB", (2560, 1440), tuple(int(c * 255) for c in BG))
    for (x, y, w, h, tex, lines) in TILES:
        if tex:
            src = Image.open(os.path.join(a.gfx, "deck", tex)).convert("RGB")
            sc = max(w / src.width, h / src.height)
            src = src.resize((int(src.width * sc) + 1, int(src.height * sc) + 1), Image.LANCZOS)
            l, tp = (src.width - w) // 2, (src.height - h) // 2
            tile = src.crop((l, tp, l + w, tp + h))
            if tex != "image-5-6.png":
                tile = Image.blend(tile, Image.new("RGB", tile.size, (8, 10, 14)), 0.38)
        else:
            tile = Image.new("RGB", (w, h), CARD)
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=34, fill=255)
        cv.paste(tile, (x, y), m)
        hs = [int(s * 1.25) for (_, _, s, _) in lines]
        yy = y + h / 2 - sum(hs) / 2
        for (txt, wt, s, g), hh in zip(lines, hs):
            im = text_rgba(txt, wt, s, g, track=-1 if s > 80 else -0.5)
            cv.paste(im, (int(x + w / 2 - im.width / 2), int(yy + (hh - im.height) / 2)), im)
            yy += hh
    return np.asarray(cv, np.float32) / 255


def seg_grid(t, T):
    cv = grid_canvas()
    e = ease((t - 0.6) / 3.2)
    z = 2.6 + (0.985 - 2.6) * e + 0.012 * t / T
    c0, c1 = np.array([490, 350]), np.array([1280, 720])
    c = c0 + (c1 - c0) * e
    vw, vh = 2560 / z / 1, 1440 / z
    pil = Image.fromarray((cv * 255).astype(np.uint8))
    box = (c[0] - vw / 2, c[1] - vh / 2, c[0] + vw / 2, c[1] + vh / 2)
    img = np.asarray(pil.transform((W, H), Image.EXTENT, box, Image.BICUBIC), np.float32) / 255
    return img * ease(t / 0.4)


def seg_who(t, T):
    img = bg()
    names = ["Homes", "Hospitality", "Healthcare", "Commercial", "Industry", "Defence"]
    subs = ["1500 sq ft and up", "Hotels, resorts, spas", "Hospitals", "Offices", "Pharma, dairy, plants", "Barracks, messes, camps"]
    cw, ch, gap = 380, 256, 24
    x0 = (W - 3 * cw - 2 * gap) / 2
    y0 = (H - 2 * ch - gap) / 2 + 10
    for i in range(6):
        e = ease((t - 0.12 * i) / 0.7)
        if e <= 0:
            continue
        ph = gfx_np(f"deck/image-8-{i + 1}.png", cw, ch)
        ph = ph * (1 - 0.45 * np.linspace(0, 1, ch)[:, None, None] ** 2)
        x = x0 + (i % 3) * (cw + gap)
        y = y0 + (i // 3) * (ch + gap) + 30 * (1 - e)
        img = panel(img, ph, x, y, cw, ch, alpha=e, r=22)
        img = put(img, text_rgba(names[i], "BOLD", 30), x + 20, y + ch - 70, alpha=e)
        img = put(img, text_rgba(subs[i], "REGULAR", 18, ((210, 214, 222), (210, 214, 222))), x + 20, y + ch - 32, alpha=e)
    return zoom(img, 1.0 + 0.03 * t / T)


def seg_models(t, T):
    img = bg()
    img = type_in(img, rich([("Five models. ", WHITE), ("3 to 16 TR.", COOL)], 72), W / 2, 170, t, 0.1, T, anchor="mm", shadow=0)
    sizes = [(3, 0.76), (5, 1.0), (8, 1.26), (12, 1.5), (16, 1.7)]
    base_y = 560
    xs = np.linspace(W / 2 - 360, W / 2 + 360, 5)
    for i, ((tr, s), x) in enumerate(zip(sizes, xs)):
        e = ease((t - 0.5 - 0.12 * i) / 0.8)
        if e <= 0:
            continue
        w, h = int(70 * s), int(110 * s * e)
        tile = Image.new("RGBA", (w, max(1, h)), (0, 0, 0, 0))
        ImageDraw.Draw(tile).rounded_rectangle([0, 0, w - 1, max(1, h) - 1], radius=10, fill=(200, 204, 210, 255))
        if h > 30:
            ImageDraw.Draw(tile).ellipse([w * 0.18, 8, w * 0.82, 8 + w * 0.64], outline=(90, 96, 108, 255), width=3)
        img = put(img, tile, x, base_y, alpha=e, anchor="mb")
        img = put(img, text_rgba(f"{tr} TR", "MEDIUM", 26), x, base_y + 34, alpha=e, anchor="mm")
    img = type_in(img, text_rgba("Each kW of power returns over 7 kW.", "MEDIUM", 30, ((160, 168, 180), (160, 168, 180))), W / 2, 650, t, 1.4, T, anchor="mm", shadow=0)
    return img


def seg_end(t, T):
    img = bg()
    logo = gfx("AVITOR-lockup-white.png")
    img = put(img, logo, W / 2, 300, alpha=ease(t / 0.8), anchor="mm", scale=440 / logo.width, blur=6 * (1 - ease(t / 0.8)))
    g = ((150, 156, 168), (150, 156, 168))
    img = put(img, text_rgba("Jivo Smart Climtech Solutions Pvt. Ltd.", "MEDIUM", 24, g), W / 2, 470, alpha=ease((t - 0.4) / 0.8), anchor="mm")
    fn = "*Savings depend on how much cooling and hot water you use together. Warranty terms and conditions apply."
    img = put(img, text_rgba(fn, "REGULAR", 15, ((110, 116, 128), (110, 116, 128))), W / 2, 668, alpha=ease((t - 0.6) / 0.8), anchor="mm")
    img = put(img, text_rgba("Music: “D-Funk Express” by Doctor Frost, CC BY 3.0", "REGULAR", 13, ((90, 96, 108), (90, 96, 108))), W / 2, 694, alpha=ease((t - 0.6) / 0.8), anchor="mm")
    return img * (1 - smooth((t - (T - 0.6)) / 0.6))


def render_seg(name, t, T):
    if name == "macro":
        return plate("roof_day", 1, t) * ease(t / 0.8)
    if name == "reveal":
        img = plate("roof_day", 121, t)
        logo = gfx("AVITOR-wordmark-R-white.png")
        img = type_in(img, logo.resize((460, int(460 * logo.height / logo.width)), Image.LANCZOS), W / 2, 92, t, 3.0, 6.9, anchor="mm", shadow=0.6)
        return type_in(img, text_rgba("Cools your home. Heats your water.", "MEDIUM", 36), W / 2, 640, t, 4.0, 6.9, anchor="mm")
    if name == "hardway":
        return seg_hardway(t, T)
    if name == "merge":
        return seg_merge(t, T)
    if name == "lift":
        return plate("interior", 1, t)
    if name == "flow":
        img = plate("roof_day", 409, t)
        return type_in(img, rich([("Wasted heat becomes ", WHITE), ("hot water.", AMBER)], 50), 70, 610, t, 2.8, 7.6)
    if name == "liters":
        return seg_liters(t, T)
    if name == "evening":
        return seg_evening(t, T)
    if name == "switch":
        img = plate("roof_dusk", 1, t)
        return type_in(img, rich([("It switches by itself. ", WHITE), ("Day and night.", COOL)], 50), W / 2, 630, t, 6.2, 10.8, anchor="mm")
    if name == "phone":
        img = plate("interior", 1009, t)
        return type_in(img, rich([("Safe mode, ", WHITE), ("not breakdown.", AMBER)], 52), W / 2, 630, t, 4.6, 8.8, anchor="mm")
    if name == "water":
        img = plate("roof_dusk", 265, t)
        return type_in(img, rich([("No gas inside your home. ", WHITE), ("Only water.", COOL)], 50), W / 2, 630, t, 1.6, 5.8, anchor="mm")
    if name == "grid":
        return seg_grid(t, T)
    if name == "who":
        return seg_who(t, T)
    if name == "models":
        return seg_models(t, T)
    if name == "close":
        img = plate("roof_day", 601, t)
        k = smooth((t - 4.6) / 1.2)
        img = img * (1 - 0.35 * k)
        return type_in(img, rich([("Weather changes. ", WHITE), ("AVITOR doesn't.", WHITE)], 62), W / 2, 600, t, 5.1, T + 1, anchor="mm")
    if name == "end":
        return seg_end(t, T)
    return bg()


def frame_at(t):
    for i, (name, s, e) in enumerate(SEG):
        if s <= t < e:
            img = render_seg(name, t - s, e - s)
            # soft cross-dissolve with the previous segment's last moment (8 frames), skipped for designed transitions
            if i > 0 and t - s < 8 / FPS and name not in ("merge",):
                pn, ps, pe = SEG[i - 1]
                k = smooth((t - s) / (8 / FPS))
                prev = blur_np(render_seg(pn, pe - ps - 1 / FPS, pe - ps), 6 * k)
                img = prev * (1 - k) + img * k
            three_d = name in ("macro", "reveal", "merge", "lift", "flow", "switch", "phone", "water", "close")
            return film(img, grain=0.014 if three_d else 0.008, bloom=0.16 if three_d else 0.08)
    return film(bg())


if a.still:
    for t in a.still:
        Image.fromarray((frame_at(t) * 255).astype(np.uint8)).save(f"{a.out}_{t:06.2f}.png")
    raise SystemExit

n = int(DUR * FPS)
p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                      "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
for i in range(n):
    p.stdin.write((frame_at(i / FPS) * 255).astype(np.uint8).tobytes())
    if i % 240 == 0:
        print("frame", i, "/", n, flush=True)
p.stdin.close()
p.wait()
print("VIDEO DONE", a.out)
