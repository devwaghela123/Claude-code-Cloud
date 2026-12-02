"""Kunwar Info India logo: trace their own 389 px web logo (kunwarinfoindia.com/assets/imgs/logo.png) into a clean
3-colour vector (red K, cyan ii, blue orbit), same shapes and colours, so it prints sharp.
  python3 print/catalogue/trace_kunwar_logo.py
"""
import os
import numpy as np
import potrace
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(HERE, "assets", "kunwar_logo_source.png")).convert("RGBA")
S = 8
big = im.resize((im.width * S, im.height * S), Image.LANCZOS)
a = np.asarray(big).astype(np.int16)
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
solid = al > 110
masks = {
    "red": solid & (r > g + 70) & (r > b + 55),
    "cyan": solid & (b > r + 60) & (g > r + 30) & (g > 110),
    "blue": solid & (b > r - 8) & (b > g + 35) & ~((g > r + 30) & (g > 110)),
}
cols = {}
paths = []
for name, m in masks.items():
    mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    m2 = np.asarray(mi) > 127
    px = np.asarray(im.resize(big.size))[m2]
    cols[name] = "#%02x%02x%02x" % tuple(int(np.median(px[:, i])) for i in range(3))
    bm = potrace.Bitmap(~m2)
    pl = bm.trace(turdsize=60, alphamax=1.0, opticurve=True, opttolerance=0.3)
    d = []
    for curve in pl:
        sp = curve.start_point
        d.append(f"M{sp.x / S:.2f},{sp.y / S:.2f}")
        for seg in curve.segments:
            if seg.is_corner:
                d.append(f"L{seg.c.x / S:.2f},{seg.c.y / S:.2f}L{seg.end_point.x / S:.2f},{seg.end_point.y / S:.2f}")
            else:
                d.append(f"C{seg.c1.x / S:.2f},{seg.c1.y / S:.2f} {seg.c2.x / S:.2f},{seg.c2.y / S:.2f} {seg.end_point.x / S:.2f},{seg.end_point.y / S:.2f}")
        d.append("Z")
    paths.append((name, "".join(d)))
# draw order: orbit behind? In the source the orbit passes in front of the K's leg and behind the ii; keep source layering
order = ["red", "cyan", "blue"]
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {im.width} {im.height}" width="{im.width}" height="{im.height}">',
       "<title>Kunwar Info India (KII) logo, traced from kunwarinfoindia.com</title>"]
for n in order:
    d = dict(paths)[n]
    svg.append(f'<path fill="{cols[n]}" fill-rule="evenodd" d="{d}"/>')
svg.append("</svg>")
open(os.path.join(HERE, "assets", "kunwar_logo.svg"), "w").write("\n".join(svg))
print(cols)
