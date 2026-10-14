"""Apple-style type over rendered frames: the line fades up out of a soft blur with a small rise.

python type_overlay.py <in_dir> <out_dir> "<text>" <font.otf> --size 58 --x 110 --y 250 --start 20 --dur 22
"""
import argparse
import glob
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("text")
ap.add_argument("font")
ap.add_argument("--size", type=int, default=58)
ap.add_argument("--x", type=int, default=110)
ap.add_argument("--y", type=int, default=250)
ap.add_argument("--start", type=int, default=20)
ap.add_argument("--dur", type=int, default=22)
ap.add_argument("--rise", type=int, default=16)
ap.add_argument("--blur", type=float, default=12.0)
ap.add_argument("--tracking", type=float, default=-0.6)
a = ap.parse_args()
os.makedirs(a.dst, exist_ok=True)
font = ImageFont.truetype(a.font, a.size)


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def text_layer(size, x, y, alpha, blur):
    """White text with a soft, low shadow, drawn letter by letter so tracking is exact."""
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    shadow = Image.new("RGBA", size, (0, 0, 0, 0))
    dl, ds = ImageDraw.Draw(layer), ImageDraw.Draw(shadow)
    cx = x
    for ch in a.text:
        ds.text((cx, y + 3), ch, font=font, fill=(0, 0, 0, int(95 * alpha)))
        dl.text((cx, y), ch, font=font, fill=(255, 255, 255, int(255 * alpha)))
        cx += font.getlength(ch) + a.tracking
    shadow = shadow.filter(ImageFilter.GaussianBlur(10 + blur))
    if blur > 0.3:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(shadow, layer)


frames = sorted(glob.glob(os.path.join(a.src, "f*.png")))
for i, path in enumerate(frames, start=1):
    im = Image.open(path).convert("RGBA")
    t = ease_out((i - a.start) / a.dur)
    if t > 0:
        im = Image.alpha_composite(im, text_layer(im.size, a.x, a.y + round(a.rise * (1 - t)), t, a.blur * (1 - t)))
    im.convert("RGB").save(os.path.join(a.dst, os.path.basename(path)))
print("type done", len(frames))
