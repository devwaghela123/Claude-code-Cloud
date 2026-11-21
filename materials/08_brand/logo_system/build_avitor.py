"""Rebuild the AVITOR lockup as clean, drawn vectors -> avitor_master.json (element -> SVG path data, logo units).
Source: ../logos_black/AVITOR-lockup-black.svg, a rough trace (jagged edges, notches, a seam in the bars).
Method: render each element at 6x, iron out the notches (0.6-unit blur), potrace, then vecclean: straight edges
become exact lines, horizontals/verticals snap, shared edges align, parallel strokes become parallel.
Polygons by design (the delta, A V I T, the bars) are rebuilt from their edges with sharp corners; the bars are drawn
geometrically (rectangles; the mark's bars continue the delta's outer legs) and meet with no seam.
python build_avitor.py"""
import io, json, re
import cairosvg, cv2, numpy as np
from PIL import Image
import vecclean as V

HERE = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
SRC = open(f"{HERE}/../logos_black/AVITOR-lockup-black.svg").read()
VB = [float(v) for v in re.search(r'viewBox="([^"]+)"', SRC).group(1).split()]
GROUPS = re.findall(r'(<g id="([^"]+)"[^>]*>.*?</g>)', SRC, re.S)
K, BLUR = 6.0, 0.6
BIG = dict(line_tol=0.5, merge_deg=2.5, max_dev=1.5, snap_deg=3.0, cluster=1.2, rdp=1.0, min_len=2.5, ang_cluster=1.2)
SMALL = dict(line_tol=0.25, merge_deg=3.0, max_dev=0.6, snap_deg=3.0, cluster=0.5, rdp=0.45, min_len=0.7, ang_cluster=2.0)


def raster(svg_body, w):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, VB))}" width="{VB[2]}" height="{VB[3]}">{svg_body}</svg>'
    return np.array(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=int(w), background_color="white"))).convert("L"))


raw = {}
for g, gid in GROUPS:
    a = cv2.GaussianBlur(raster(re.sub(r'fill="#[0-9A-Fa-f]{6}"', 'fill="#000000"', g), VB[2] * K).astype(np.float32), (0, 0), K * BLUR) < 128
    ys, xs = np.where(a); y0, x0 = max(ys.min() - 8, 0), max(xs.min() - 8, 0)
    raw[gid] = V.trace(a[y0:ys.max() + 8, x0:xs.max() + 8], 1 / K, (VB[0] + x0 / K, VB[1] + y0 / K), 1.0, 0.2, int(K * K * 2))

clean = {gid: V.clean(c, **(SMALL if gid in ("tagline", "registered") else BIG)) for gid, c in raw.items()}
clean["mark"] = V.snap(V.polygonize(clean["mark"], 6.0), 3.0, 1.2)
wm = clean["wordmark"]
poly = [k for k, s in enumerate(wm) if V.bbox([s])[0][0] < 820]          # A (+counter), V, I, T: polygons by design
clean["wordmark"] = V.snap(V.polygonize([wm[k] for k in poly], 6.0), 3.0, 1.2) + [s for k, s in enumerate(wm) if k not in poly]


def rect(x0, y0, x1, y1):
    P = [np.array(p, float) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return [[("L", P[i], P[(i + 1) % 4]) for i in range(4)]]


def quad(P):
    P = [np.array(p, float) for p in P]; return [[("L", P[i], P[(i + 1) % 4]) for i in range(4)]]


# wordmark bars: two rectangles meeting exactly at the seam
r0, r1 = V.bbox(raw["bar-red"]); b0, b1 = V.bbox(raw["bar-blue"])
top, bot = round((r0[1] + b0[1]) / 2, 2), round((r1[1] + b1[1]) / 2, 2)
seam = round((r1[0] + b0[0]) / 2, 2)
clean["bar-red"] = rect(round(r0[0], 2), top, seam, bot)
clean["bar-blue"] = rect(seam, top, round(b1[0], 2), bot)
# mark bars: the delta's outer legs continue down through the bars; red | blue meet at the seam
mp = clean["mark"][0]; pts = [g[1] for g in mp]
ybot = max(p[1] for p in pts)
legs = sorted([g for g in mp if abs(g[2][1] - g[1][1]) > 100], key=lambda g: min(g[1][0], g[2][0]))
outerL, outerR = legs[0], legs[-1]
def x_at(g, y):
    (x1, y1), (x2, y2) = g[1], g[2]; return x1 + (x2 - x1) * (y - y1) / (y2 - y1)
m0, m1 = V.bbox(raw["mark-bar-red"]); n0, n1 = V.bbox(raw["mark-bar-blue"])
mt, mb = ybot, round((m1[1] + n1[1]) / 2, 2)
mseam = round((m1[0] + n0[0]) / 2, 2)
clean["mark-bar-red"] = quad([(x_at(outerL, mt), mt), (mseam, mt), (mseam, mb), (x_at(outerL, mb), mb)])
clean["mark-bar-blue"] = quad([(mseam, mt), (x_at(outerR, mt), mt), (x_at(outerR, mb), mb), (mseam, mb)])

fills = {gid: re.search(r'fill="(#[0-9A-Fa-f]{6})"', g).group(1) for g, gid in GROUPS}
out = {"viewBox": VB, "elements": {gid: {"d": V.svg_d(c), "fill": fills[gid], "stats": V.stats(c)} for gid, c in clean.items()}}
json.dump(out, open(f"{HERE}/avitor_master.json", "w"), indent=1)

# check against the source
src = raster(re.sub(r'fill="#[0-9A-Fa-f]{6}"', 'fill="#000000"', "".join(g for g, _ in GROUPS)), 4000) < 128
new = raster("".join(f'<path d="{e["d"]}" fill="#000" fill-rule="evenodd"/>' for e in out["elements"].values()), 4000) < 128
print("AVITOR rebuilt:", {k: v["stats"] for k, v in out["elements"].items()})
print(f"overlap with the old trace (IoU): {(src & new).sum() / (src | new).sum():.4f}")
