"""Film 01 v9 proof: cut the two rendered shots, grade them lightly, set Apple-style type in the frame, write the MP4.

python film01_v9_proof_cut.py <frames_p1> <frames_p2> <anchors_p1.json> <font_dir> <out.mp4>
Type: one headline per shot (SF Pro Display), two small labels pinned to the pipes in P1 (they follow the camera).
"""
import json
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

F1, F2, ANCH, FONTS, OUT = sys.argv[1:6]
W, H, FPS = 1920, 1080, 30
anch = json.load(open(ANCH))
bold = ImageFont.truetype(f"{FONTS}/SF-BOLD.ttf", 66)
label = ImageFont.truetype(f"{FONTS}/SF-MEDIUM.ttf", 31)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def grade(img):
    """A light finish: gentle S-curve, a breath of warmth in the highlights, a soft vignette."""
    a = np.asarray(img).astype(np.float32) / 255
    a = a + 0.06 * (a - 0.5) * (1 - np.abs(2 * a - 1))            # S-curve, strongest in the mids
    lum = a.mean(2, keepdims=True)
    a = a + np.clip(lum - 0.6, 0, 1) * np.array([0.02, 0.008, -0.012])
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    a *= (1 - 0.10 * np.clip(r - 0.55, 0, 1))[..., None]
    a *= (1 - 0.38 * np.clip((yy / H - 0.70) / 0.30, 0, 1) ** 1.5)[..., None]   # soft scrim under the headline
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def fade_text(base, text, font, xy, t, anchor="ls", shadow=True):
    """The line rises 14 px out of a soft blur while it fades up (t: 0 → 1)."""
    if t <= 0:
        return base
    e = ease(t)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = xy[0], xy[1] + 14 * (1 - e)
    if shadow:
        d.text((x, y + 2), text, font=font, fill=(0, 0, 0, int(110 * e)), anchor=anchor)
    d.text((x, y), text, font=font, fill=(255, 255, 255, int(255 * e)), anchor=anchor)
    blur = 6 * (1 - e)
    if blur > 0.3:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)
    return base


def pin(base, text, p, side, t):
    """A small label on a short leader line, pinned to a point that moves with the camera."""
    if t <= 0:
        return base
    e = ease(t)
    x, y = p[0] * W, (1 - p[1]) * H
    dx = -1 if side == "left" else 1
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ex, ey = x + dx * 110 * e, y + 120                 # drop below the bundle onto the plain wall, then out to the side
    d.line([(x, y + 6), (x, ey), (ex, ey)], fill=(255, 255, 255, int(220 * e)), width=2)
    d.ellipse([x - 5, y + 1, x + 5, y + 11], fill=(255, 255, 255, int(240 * e)))
    an = "rm" if dx < 0 else "lm"
    tx = ex + dx * 14
    bb = d.textbbox((tx, ey), text, font=label, anchor=an)
    d.rounded_rectangle([bb[0] - 14, bb[1] - 9, bb[2] + 14, bb[3] + 9], radius=18, fill=(12, 14, 20, int(150 * e)))
    d.text((tx, ey), text, font=label, fill=(255, 255, 255, int(255 * e)), anchor=an)
    base.alpha_composite(layer)
    return base


ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                       "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
N1, N2 = 150, 120
for i in range(N1 + N2):
    if i < N1:
        f = i + 1
        img = grade(Image.open(f"{F1}/f{f:04d}.png").convert("RGB")).convert("RGBA")
        a = anch[str(f)]
        img = pin(img, "hot water", a["hot"], "left", (f - 24) / 16)
        img = pin(img, "chilled water", a["chilled"], "right", (f - 32) / 16)
        out = 1 - ease((f - 140) / 10)
        img = fade_text(img, "Water, not gas.", bold, (120, 960), min((f - 48) / 18, out))
    else:
        f = i - N1 + 1
        img = grade(Image.open(f"{F2}/f{f:04d}.png").convert("RGB")).convert("RGBA")
        img = fade_text(img, "One machine. Both at once.", bold, (120, 960), (f - 22) / 18)
    ff.stdin.write(np.asarray(img.convert("RGB")).tobytes())
ff.stdin.close()
ff.wait()
print("OUT", OUT)
