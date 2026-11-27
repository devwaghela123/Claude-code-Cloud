"""Keynote v2 edit (runs locally, $0): 1920x1080 at 60 fps from
  - plates (2560x1440 Cycles stills) moved slowly at 60 fps (sub-pixel bicubic, no upscaling past the plate),
  - native 60 fps camera moves (1920x1080 frame folders),
  - 4b type (Clash Grotesk + General Sans, no boxes, bottom vignette only under a lower third),
  - voice (19 Lily lines at the original scene offsets), a synthesised score, light Foley; mixed to -16 LUFS.

  FONT_DIR=<dir with ClashGrotesk-*.otf, GeneralSans-*.otf> python film/keynote_v2/kv2_edit.py <out.mp4> [--scenes a,b] [--proof]
--proof writes one 1080p contact frame per shot instead of the film (single-frame check before the full edit).
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
R = os.path.join(REPO, "render", "results", "sets")
PL = os.path.join(R, "kv2_plates")
MO = os.path.join(R, "kv2_motion")
FX = os.path.join(R, "kv2_fix")          # re-renders (no glowing pipes) win over the first takes
EXR = os.path.join(R, "kv2_extra")
VO = os.path.join(REPO, "render", "results", "f05v3", "kv2_vo", "vo")
TL = json.load(open(os.path.join(os.path.dirname(__file__), "kv2_timeline.json")))
FD = os.environ.get("FONT_DIR", "/tmp/kv2_fonts")
W, H, FPS = 1920, 1080, 60
TMP = os.environ.get("KV2_TMP", "/tmp/kv2_edit")


def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


def plate(pid, frame=1):
    for root in (FX, EXR, PL, MO):
        p = os.path.join(root, pid, f"f{frame:04d}.jpg")
        if os.path.exists(p):
            return p
    if os.environ.get("KV2_PROOF_OK"):
        return os.path.join(PL, "stage", "f0004.jpg")
    raise FileNotFoundError(f"{pid} f{frame}")


def seq(mid):
    f = os.path.join(FX, mid)
    return f if os.path.isdir(f) and len(os.listdir(f)) > 30 else os.path.join(MO, mid)


# ---------------------------------------------------------------- shots: (t0, t1 within scene, source, move)
# source: ("p", plate_id, frame) | ("m", motion_id, start_frame) | ("x", [(plate_id, frame, t_switch), ...]) | ("k",)
# move: (zoom0, zoom1, (cx0, cy0), (cx1, cy1)) on plates, zoom 1.0 = whole plate
SLOW_IN = (1.00, 1.06, (0.5, 0.5), (0.5, 0.5))
SHOTS = {
    "intro": [(0, 3.6, ("m", "m_pool", 1), None), (3.6, 5.3, ("p", "ag_bedroom", 1), (1.02, 1.08, (0.5, 0.5), (0.52, 0.5))),
              (5.3, 99, ("p", "ag_bathroom", 1), (1.04, 1.10, (0.5, 0.5), (0.5, 0.47)))],
    "waste": [(0, 5.2, ("p", "regular", 1), (1.00, 1.07, (0.5, 0.55), (0.5, 0.5))), (5.2, 99, ("m", "m_wastehot", 1), None)],
    "twice": [(0, 99, ("p", "regular", 3), (1.02, 1.12, (0.45, 0.45), (0.42, 0.42)))],
    "three": [(0, 99, ("x", [("stage", 1, 0.0), ("stage", 2, "p1"), ("stage", 3, "p2"), ("stage", 4, "p3")]), (1.00, 1.05, (0.5, 0.55), (0.5, 0.55)))],
    "again": [(0, 99, ("p", "stage", 4), (1.05, 1.12, (0.5, 0.55), (0.5, 0.55)))],
    "one": [(0, 99, ("m", "m_one", 1, 450), None)],      # the push ends before the unit touches the frame edge
    "both": [(0, 5.4, ("m", "m_court", 1), None), (5.4, 9.0, ("p", "nm8b_study", 1), SLOW_IN),
             (9.0, 13.0, ("p", "stage", 11), (1.00, 1.07, (0.5, 0.5), (0.48, 0.5))),
             (13.0, 99, ("p", "ag_living", 1), (1.02, 1.09, (0.5, 0.5), (0.47, 0.5)))],
    "liters": [(0, 3.4, ("p", "stage", 5), (1.00, 1.04, (0.5, 0.5), (0.5, 0.5))), (3.4, 7.6, ("p", "stage", 6), (1.04, 1.08, (0.5, 0.5), (0.5, 0.5))),
               (7.6, 9.3, ("p", "ag_bathroom", 1), (1.10, 1.16, (0.5, 0.45), (0.5, 0.45))), (9.3, 11.0, ("p", "ag_kitchen", 1), (1.08, 1.14, (0.55, 0.5), (0.55, 0.5))),
               (11.0, 99, ("p", "nm8b_laundry", 3), (1.06, 1.12, (0.7, 0.75), (0.7, 0.72)))],
    "power": [(0, 99, ("p", "stage", 7), (1.00, 1.05, (0.5, 0.5), (0.5, 0.5)))],
    "temps": [(0, 4.4, ("p", "nm8b_study", 1), (1.06, 1.12, (0.5, 0.35), (0.5, 0.35))), (4.4, 8.8, ("p", "ag_living", 1), (1.04, 1.10, (0.5, 0.5), (0.53, 0.5))),
              (8.8, 99, ("p", "ag_kitchen", 1), (1.10, 1.18, (0.5, 0.5), (0.5, 0.48)))],
    "heater": [(0, 4.0, ("p", "floor", 3), (1.00, 1.06, (0.5, 0.5), (0.52, 0.5))), (4.0, 99, ("p", "ag_living", 1), (1.12, 1.18, (0.45, 0.55), (0.45, 0.55)))],
    "compare": [(0, 5.6, ("p", "stage", 8), (1.00, 1.04, (0.5, 0.5), (0.5, 0.5))), (5.6, 99, ("p", "stage", 9), (1.00, 1.06, (0.5, 0.5), (0.5, 0.5)))],
    "property": [(0, 3.5, ("p", "ag_bedroom", 1), SLOW_IN), (3.5, 7.0, ("p", "ag_living", 1), (1.00, 1.06, (0.5, 0.5), (0.5, 0.52))),
                 (7.0, 10.0, ("p", "ag_bathroom", 1), SLOW_IN), (10.0, 13.6, ("p", "ag_kitchen", 1), SLOW_IN),
                 (13.6, 99, ("p", "ag_pool", 1), (1.00, 1.08, (0.5, 0.5), (0.5, 0.5)))],
    "who": [(0, 2.0, ("p", "ag_pool", 1), (1.10, 1.14, (0.5, 0.5), (0.5, 0.5))), (2.0, 4.6, ("p", "regular", 4), (1.00, 1.06, (0.5, 0.45), (0.5, 0.45))),
            (4.6, 6.3, ("p", "stage", 9), (1.30, 1.36, (0.66, 0.55), (0.68, 0.55))), (6.3, 99, ("p", "stage", 10), (1.00, 1.04, (0.5, 0.5), (0.5, 0.5)))],
    "fits": [(0, 2.0, ("p", "regular", 4), (1.04, 1.08, (0.5, 0.5), (0.5, 0.5))), (2.0, 4.0, ("p", "ag_pool", 1), (1.00, 1.04, (0.45, 0.5), (0.45, 0.5))),
             (4.0, 6.0, ("p", "ag_court", 1), (1.00, 1.05, (0.5, 0.5), (0.5, 0.5))), (6.0, 8.0, ("p", "regular", 5), (1.00, 1.05, (0.5, 0.5), (0.5, 0.5))),
             (8.0, 99, ("p", "nm8b_roof", 2), (1.00, 1.05, (0.5, 0.5), (0.5, 0.5)))],
    "recap": [(0, 4.6, ("p", "stage", 4), (1.00, 1.04, (0.5, 0.55), (0.5, 0.55))), (4.6, 99, ("p", "stage", 10), (1.04, 1.08, (0.5, 0.5), (0.5, 0.5)))],
    "omt": [(0, 99, ("p", "ag_court", 1), (1.08, 1.14, (0.5, 0.55), (0.5, 0.55)))],
    "promise": [(0, 6.0, ("m", "m_cutaway", 1), None), (6.0, 99, ("p", "stage", 10), (1.02, 1.05, (0.5, 0.5), (0.5, 0.5)))],
    "close": [(0, 4.2, ("p", "ag_pool", 1), (1.06, 1.10, (0.5, 0.5), (0.5, 0.5))), (4.2, 99, ("k",), None)],
}
GROUP = ["villas", "bungalows"]   # not used; fits labels below name each plate
FOOT_40 = "*Compared with a separate air conditioner and water heater doing the same work; savings depend on use. Terms and conditions apply."
# ---------------------------------------------------------------- type: (t0, t1, kind, payload) times in scene seconds or "pN" (Nth phrase start)
TYPE = {
    "intro": [("v0", 99, "lower", ("Cool air.", "Hot water."))],
    "waste": [("p1", 99, "lower", ("The outdoor unit heats the air outside.", None))],
    "twice": [("p1", 99, "center", "You pay twice.")],
    "three": [("p1", 99, "label3", ("Cooling system", 0)), ("p2", 99, "label3", ("Water heater", 1)), ("p3", 99, "label3", ("Energy saver", 2))],
    "again": [("v0", 99, "label3", ("Cooling system", 0)), ("v0", 99, "label3", ("Water heater", 1)), ("v0", 99, "label3", ("Energy saver", 2))],
    "one": [("p2", 99, "wordmark", None)],
    "both": [("p1", 9.0, "lower", ("Cools your rooms. Heats your water.", "At the same time.")),
             (9.0, 13.0, "lower", ("Inside: a water coil, two blowers, a drip tray.", "Only water reaches the room. The gas stays outside.")),
             (13.0, 99, "lower", ("Cooling and heating,", "both at the same time."))],
    "liters": [(3.4, 7.6, "count", (570, "litres of hot water an hour", "5 TR AVITOR")), (7.6, 99, "lower", ("About 10 hot showers, every hour.", None))],
    "power": [("v0", 99, "big40", None), ("v0", 99, "foot", FOOT_40)],
    "temps": [(0.3, 4.4, "num", ("16 °C", "Cool air")), (4.4, 8.8, "num", ("30 °C", "Warm air")), (8.8, 99, "num", ("55 °C", "Hot water")),
              ("p4", 99, "top", "Day and night. It switches by itself.")],
    "heater": [("v0", 4.0, "lower", ("Winter: warm floors", "Hot water through the floor")), (4.0, 99, "num", ("30 °C", "Warm rooms in winter"))],
    "compare": [(0.3, 5.6, "vs", ("Standard VRF", "Cool air only", "AVITOR", "")),
                (5.6, 99, "list", ["Cools your air", "Warms your air", "Heats your water", "Chills water", "Warms your floors", "Warms your pool"])],
    "property": [(0.2, 3.5, "lower", ("A chilled bedroom", None)), (3.5, 7.0, "lower", ("Warm floors in the living room", None)),
                 (7.0, 10.0, "lower", ("A hot shower upstairs", None)), (10.0, 13.6, "lower", ("A cool kitchen, hot water at the tap", None)),
                 (13.6, 99, "lower", ("A warm pool outside", "All at the same time"))],
    "who": [(0.1, 2.0, "lower", ("Homes", None)), (2.0, 4.6, "lower", ("Hotels · Hospitals · Offices", None)), (4.6, 6.3, "lower", ("Industry · Defence", None)),
            (6.3, 99, "scale", ("Seven models", "3 · 5 · 8 · 10 · 12 · 16 · 20 TR", "Shown: the 5 TR AVITOR."))],
    "fits": [(0.1, 2.0, "lower", ("Flats", None)), (2.0, 4.0, "lower", ("Bungalows", None)), (4.0, 6.0, "lower", ("Villas", None)),
             (6.0, 8.0, "lower", ("Row houses", None)), (8.0, 99, "lower", ("Penthouses", "Tailored to fit every home"))],
    "recap": [("v0", 4.6, "label3", ("Cool air", 0)), ("p1", 4.6, "label3", ("Hot water", 1)), ("p2", 4.6, "label3", ("Less power", 2)),
              (4.6, 99, "top", "One machine.")],
    "omt": [("v0", 99, "center", "One more thing.")],
    "promise": [("v0", 6.0, "lower", ("No gas inside your home.", "Only water.")),
                (6.0, 99, "warranty", ("3-year warranty on the outdoor unit*", "*Terms and conditions apply."))],
    "close": [("v0", 4.2, "center", "Weather changes. AVITOR doesn’t."), (4.2, 99, "endcard", None)],
}


def phrases(wav):
    """Starts (s) of the phrases in a voice line, from its pauses."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "silencedetect=n=-34dB:d=0.16", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    ends = [float(l.split("silence_end: ")[1].split()[0]) for l in r.splitlines() if "silence_end" in l]
    return [0.0] + ends


def resolve(scn, t):
    if isinstance(t, (int, float)):
        return float(t)
    vo_off = scn["vo_at"] - scn["start"]
    if t == "v0":
        return vo_off
    ph = scn["phrases"]
    k = int(t[1:])
    return vo_off + (ph[k] if k < len(ph) else ph[-1])


# ---------------------------------------------------------------- drawing
def shadow_text(base, xy, text, font, fill=(245, 245, 247), alpha=1.0, anchor="la", glow=0.55):
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((xy[0] + 2, xy[1] + 3), text, font=font, fill=(0, 0, 0, int(160 * alpha * glow)), anchor=anchor)
    lay = lay.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(lay)
    d.text(xy, text, font=font, fill=fill + (int(255 * alpha),), anchor=anchor)
    base.alpha_composite(lay)


def vignette(base, a):
    g = np.linspace(0, 1, H // 3)[:, None] ** 1.6
    m = np.zeros((H, W), np.float32)
    m[H - H // 3:, :] = g
    v = Image.fromarray((m * 170 * a).astype(np.uint8), "L")
    blk = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    blk.putalpha(v)
    base.alpha_composite(blk)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


LOCKUP = None


def draw_type(img, scn_name, scn, t, dur):
    global LOCKUP
    for (a, b, kind, pay) in TYPE.get(scn_name, []):
        t0, t1 = resolve(scn, a), min(float(b) if not isinstance(b, str) else resolve(scn, b), dur)
        if not (t0 <= t < t1 + 0.35):
            continue
        al = ease((t - t0) / 0.35) * (1 - ease((t - t1) / 0.35))
        if al <= 0:
            continue
        if kind == "lower":
            vignette(img, al)
            shadow_text(img, (120, H - 190), pay[0], F("ClashGrotesk-Medium.otf", 58), alpha=al)
            if pay[1]:
                shadow_text(img, (122, H - 118), pay[1], F("GeneralSans-Regular.otf", 34), fill=(222, 226, 232), alpha=al)
        elif kind == "center":
            shadow_text(img, (W // 2, H - 150), pay, F("ClashGrotesk-Medium.otf", 64), alpha=al, anchor="mm")
        elif kind == "top":
            shadow_text(img, (W // 2, 130), pay, F("ClashGrotesk-Medium.otf", 64), alpha=al, anchor="mm")
        elif kind == "label3":
            txt, i = pay
            x = (W // 2 - 520, W // 2, W // 2 + 520)[i]
            shadow_text(img, (x, H - 120), txt, F("GeneralSans-Medium.otf", 38), alpha=al, anchor="mm")
        elif kind == "wordmark":
            if LOCKUP is None:
                import fitz
                d = fitz.open(os.path.join(REPO, "materials", "08_brand", "logos_white", "AVITOR-wordmark-white.svg"))
                pm = d[0].get_pixmap(matrix=fitz.Matrix(4, 4), alpha=True)
                LOCKUP = Image.frombytes("RGBA", (pm.width, pm.height), pm.samples)
                LOCKUP = LOCKUP.resize((520, int(520 * pm.height / pm.width)), Image.LANCZOS)
            lk = LOCKUP.copy()
            lk.putalpha(lk.getchannel("A").point(lambda v: int(v * al)))
            img.alpha_composite(lk, (W // 2 - lk.width // 2, H - 170 - lk.height))
        elif kind == "count":
            n, unit, sub = pay
            k = ease((t - t0) / max(t1 - t0 - 0.6, 0.1))
            shadow_text(img, (1180, 360), f"{int(round(n * k))}", F("ClashGrotesk-Semibold.otf", 210), alpha=al)
            shadow_text(img, (1188, 600), unit, F("GeneralSans-Medium.otf", 40), alpha=al)
            shadow_text(img, (1188, 656), sub, F("GeneralSans-Regular.otf", 30), fill=(200, 205, 212), alpha=al)
        elif kind == "big40":
            shadow_text(img, (W // 2, 150), "Up to 40% less power*", F("ClashGrotesk-Medium.otf", 76), alpha=al, anchor="mm")
            shadow_text(img, (W // 2 - 420, H - 300), "AC + geyser", F("GeneralSans-Medium.otf", 34), alpha=al, anchor="mm")
            shadow_text(img, (W // 2 + 420, H - 300), "One AVITOR", F("GeneralSans-Medium.otf", 34), alpha=al, anchor="mm")
        elif kind == "foot":
            shadow_text(img, (W // 2, H - 52), pay, F("GeneralSans-Regular.otf", 22), fill=(205, 210, 216), alpha=al, anchor="mm")
        elif kind == "num":
            vignette(img, al * 0.8)
            shadow_text(img, (120, H - 330), pay[0], F("ClashGrotesk-Semibold.otf", 150), alpha=al)
            shadow_text(img, (126, H - 140), pay[1], F("GeneralSans-Medium.otf", 40), alpha=al)
        elif kind == "vs":
            shadow_text(img, (W // 2 - 520, 140), pay[0], F("ClashGrotesk-Medium.otf", 52), alpha=al, anchor="mm")
            shadow_text(img, (W // 2 - 520, 200), pay[1], F("GeneralSans-Regular.otf", 32), fill=(210, 214, 220), alpha=al, anchor="mm")
            shadow_text(img, (W // 2 + 520, 140), pay[2], F("ClashGrotesk-Medium.otf", 52), alpha=al, anchor="mm")
        elif kind == "list":
            for i, item in enumerate(pay):
                ai = al * ease((t - t0 - 0.9 * i) / 0.35)
                if ai > 0:
                    if i == 0:
                        vignette(img, al)
                    shadow_text(img, (120 + (i // 3) * 620, H - 250 + (i % 3) * 58), item, F("GeneralSans-Medium.otf", 40), alpha=ai)
        elif kind == "scale":
            shadow_text(img, (W // 2, 120), pay[0], F("ClashGrotesk-Medium.otf", 64), alpha=al, anchor="mm")
            shadow_text(img, (W // 2, 210), pay[1], F("ClashGrotesk-Medium.otf", 52), alpha=al, anchor="mm")
            shadow_text(img, (W // 2, H - 60), pay[2], F("GeneralSans-Regular.otf", 24), fill=(200, 205, 212), alpha=al, anchor="mm")
        elif kind == "warranty":
            shadow_text(img, (W // 2, 130), pay[0], F("ClashGrotesk-Medium.otf", 60), alpha=al, anchor="mm")
            shadow_text(img, (W // 2, H - 60), pay[1], F("GeneralSans-Regular.otf", 26), fill=(205, 210, 216), alpha=al, anchor="mm")
        elif kind == "endcard":
            if LOCKUP is None:
                draw_type  # noqa: B018
            import fitz
            d = fitz.open(os.path.join(REPO, "materials", "08_brand", "logos_white", "AVITOR-lockup-white.svg"))
            pm = d[0].get_pixmap(matrix=fitz.Matrix(4, 4), alpha=True)
            lk = Image.frombytes("RGBA", (pm.width, pm.height), pm.samples)
            lk = lk.resize((560, int(560 * pm.height / pm.width)), Image.LANCZOS)
            lk.putalpha(lk.getchannel("A").point(lambda v: int(v * al)))
            img.alpha_composite(lk, (W // 2 - lk.width // 2, 210))
            y0 = 210 + lk.height + 70
            shadow_text(img, (W // 2, y0), "PATENT APPLIED", F("GeneralSans-Medium.otf", 26), fill=(243, 214, 184), alpha=al, anchor="mm", glow=0)
            shadow_text(img, (W // 2, y0 + 90), "+91 98201 12340   |   +91 91526 13999", F("GeneralSans-Medium.otf", 46), alpha=al, anchor="mm", glow=0)
            for k, line in enumerate(("A701, 7th Floor, Integrated Arcade (Karma Siddhi), Above Laxmi Farsan,",
                                      "Near Natural Ice Creams, RB Mehta Marg, Patel Chowk,", "Ghatkopar (E), Mumbai 400 077")):
                shadow_text(img, (W // 2, y0 + 170 + k * 40), line, F("GeneralSans-Regular.otf", 28), fill=(185, 194, 208), alpha=al, anchor="mm", glow=0)


_cache = {}


def load(path):
    if path not in _cache:
        if len(_cache) > 6:
            _cache.clear()
        _cache[path] = Image.open(path).convert("RGB")
    return _cache[path]


def moved(im, mv, k):
    z0, z1, c0, c1 = mv
    e = ease(k) * 0.5 + k * 0.5
    z = z0 + (z1 - z0) * e
    cx, cy = c0[0] + (c1[0] - c0[0]) * e, c0[1] + (c1[1] - c0[1]) * e
    sw, sh = im.width / z, im.height / z
    x0 = min(max(cx * im.width - sw / 2, 0), im.width - sw)
    y0 = min(max(cy * im.height - sh / 2, 0), im.height - sh)
    sx, sy = sw / W, sh / H
    return im.transform((W, H), Image.AFFINE, (sx, 0, x0, 0, sy, y0), resample=Image.BICUBIC)


def frame(scn_name, scn, shot, t, dur):
    t0, t1, src, mv = shot
    k = (t - t0) / max(min(t1, dur) - t0, 0.01)
    if src[0] == "k":
        img = Image.new("RGB", (W, H), (6, 7, 9))
    elif src[0] == "m" and not os.path.isdir(seq(src[1])):     # proof before the moves are rendered
        img = Image.new("RGB", (W, H), (40, 10, 10))
    elif src[0] == "m":
        d = seq(src[1])
        n = len([f for f in os.listdir(d) if f.endswith(".jpg")])
        if len(src) > 3:                      # time-remap: play frames src[2]..src[3] across the whole shot
            i = int(round(src[2] + (src[3] - src[2]) * min(max((t - t0) / max(min(t1, dur) - t0, 0.01), 0), 1)))
        else:
            i = min(src[2] + int((t - t0) * FPS), n)
        img = load(os.path.join(d, f"f{i:04d}.jpg"))
        if img.size != (W, H):
            img = img.resize((W, H), Image.LANCZOS)
    elif src[0] == "p":
        img = moved(load(plate(src[1], src[2])), mv or SLOW_IN, k)
    else:  # "x": cross-dissolve plates at phrase times
        steps = [(pid, fr, resolve(scn, ts) if isinstance(ts, str) else float(ts)) for pid, fr, ts in src[1]]
        cur = steps[0]
        img = moved(load(plate(cur[0], cur[1])), mv, k)
        for (pid, fr, ts) in steps[1:]:
            a = ease((t - ts) / 0.5)
            if a > 0:
                img = Image.blend(img, moved(load(plate(pid, fr)), mv, k), a)
    out = img.convert("RGBA")
    draw_type(out, scn_name, scn, t, dur)
    return out.convert("RGB")


def render_scene(args):
    name, scn, proof = args
    dur = scn["dur"]
    shots = SHOTS[name]
    if proof:
        out = []
        for sh in shots:
            tm = (sh[0] + min(sh[1], dur)) / 2
            p = os.path.join(TMP, f"proof_{name}_{sh[0]:04.1f}.jpg")
            frame(name, scn, sh, tm, dur).save(p, quality=88)
            out.append(p)
        return out
    seg = os.path.join(TMP, f"seg_{name}.mp4")
    nfr = int(round(dur * FPS))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", "noise=alls=3:allf=t", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", seg],
                          stdin=subprocess.PIPE)
    for i in range(nfr):
        t = i / FPS
        sh = next(s for s in shots if s[0] <= t < min(s[1], dur) or s is shots[-1])
        ff.stdin.write(frame(name, scn, sh, t, dur).tobytes())
    ff.stdin.close()
    ff.wait()
    return seg


def main():
    out = sys.argv[1]
    proof = "--proof" in sys.argv
    only = sys.argv[sys.argv.index("--scenes") + 1].split(",") if "--scenes" in sys.argv else None
    os.makedirs(TMP, exist_ok=True)
    scenes = []
    for i, s in enumerate(TL["scenes"]):
        s = dict(s)
        s["phrases"] = phrases(os.path.join(VO, f"{i + 1:02d}_{s['name']}.wav"))
        s["idx"] = i + 1
        if not only or s["name"] in only:
            scenes.append(s)
    with Pool(int(os.environ.get("KV2_PROCS", "4"))) as pool:
        res = pool.map(render_scene, [(s["name"], s, proof) for s in scenes], chunksize=1)
    if proof:
        print("PROOFS", sum(len(r) for r in res))
        return
    lst = os.path.join(TMP, "segs.txt")             # every scene in film order (re-cut ones replace their old segment)
    allseg = [os.path.join(TMP, f"seg_{s['name']}.mp4") for s in TL["scenes"]]
    missing = [p for p in allseg if not os.path.exists(p)]
    if missing:
        raise SystemExit(f"missing segments: {missing}")
    open(lst, "w").write("".join(f"file '{r}'\n" for r in allseg))
    vid = os.path.join(TMP, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    aud = os.path.join(TMP, "mix.wav")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "kv2_audio.py"), aud], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", aud, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    print("WROTE", out)


if __name__ == "__main__":
    main()
