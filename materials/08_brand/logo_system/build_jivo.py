"""Rebuild the JIVO logo as clean, drawn vectors -> jivo_master.json (element -> SVG path data, logo units = source px).
Source: jivo_source.png (1428 x 504, cut out of Dev's photo of the old card; no vector original exists).
- JIV (red): colour coverage, 4x upsampled, potrace, then vecclean (exact lines, snapped horizontals/verticals,
  one cap line and one baseline). I and V are polygons by design, rebuilt with sharp corners.
- The O ring (navy) and the star (red): smooth curves by design, kept as curves (only the slot's edges are lines,
  exactly horizontal). The photo clips the O's right edge; it is restored from an ellipse fitted to the ring's outer edge.
- HYDRONIC CHILLER SYSTEM: set in Montserrat ExtraBold (SIL Open Font License), converted to curves. At 49 px the
  photographed letters are too small to trace cleanly; Montserrat ExtraBold was the closest of 12 open typefaces
  tested. Size, tracking and word spacing are fitted to the original letter positions.
python build_jivo.py"""
import json, os
import cv2, numpy as np
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
import vecclean as V

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "Montserrat-ExtraBold.ttf")
UP = 4
im = Image.open(f"{HERE}/jivo_source.png").convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im)
A = np.array(bg.convert("RGB")).astype(np.float32); R, G = A[..., 0], A[..., 1]
W, H = im.size
red_cov = np.clip((R - G) / 200.0, 0, 1)
navy_cov = np.clip((255 - R) / (255 - 18.0), 0, 1) * (1 - red_cov)
TAG_Y = 418                                     # the tagline starts below this row
red_cov[TAG_Y:] = 0; navy_cov[TAG_Y:] = 0
# the cut-out clips the O's right edge flat (x = 1428): pad the canvas and restore the edge from the ring's own outer
# outline (ellipse fitted to the whole outer edge: centre 1199.5, 208.4; axes 326.6 x 521.1; 49.8 deg)
PAD = 16
red_cov = np.pad(red_cov, ((0, 0), (0, PAD))); navy_cov = np.pad(navy_cov, ((0, 0), (0, PAD))); W += PAD
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy, ea, eb, th = 1199.52, 208.35, 326.59 / 2, 521.05 / 2, np.radians(49.76)
u = ((xx - cx) * np.cos(th) + (yy - cy) * np.sin(th)) / ea; v = (-(xx - cx) * np.sin(th) + (yy - cy) * np.cos(th)) / eb
inside = np.clip((1 - np.sqrt(u * u + v * v)) * 180 + 0.5, 0, 1)
fix = (xx >= 1405) & (yy < 191)                                           # right edge, above the slot
navy_cov[fix] = np.maximum(navy_cov[fix], inside[fix])


def up(cov, blur=0.7):
    c = cv2.resize(cov, (W * UP, H * UP), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(c, (0, 0), UP * blur) > 0.5


STRAIGHT = dict(line_tol=0.6, merge_deg=2.5, max_dev=1.8, snap_deg=3.0, cluster=3.0, rdp=1.2, min_len=3.0, ang_cluster=1.5)
CURVY = dict(line_tol=0.08, merge_deg=1.0, max_dev=0.2, snap_deg=2.0, cluster=0.5, rdp=0.0, min_len=0.0, ang_cluster=0.0)
red_m = up(red_cov)
letters_m = red_m.copy(); letters_m[:, 1050 * UP:] = False
star_m = red_m.copy(); star_m[:, :1050 * UP] = False
letters = V.clean(V.trace(letters_m, 1 / UP, (0, 0), 1.0, 0.2, UP * UP * 30), **STRAIGHT)
xr = lambda s: (V.bbox([s])[0][0], V.bbox([s])[1][0])
J = [s for s in letters if xr(s)[1] < 350]
import jgeom
im_ = letters_m.copy(); im_[:, :350 * UP] = False; im_[:, 520 * UP:] = False      # I
vm_ = letters_m.copy(); vm_[:, :520 * UP] = False                                  # V
IV = jgeom.polygon_from_mask(im_, UP, 4) + jgeom.polygon_from_mask(vm_, UP, 7)
# the ring is drawn closed (an O with no slot), faired as two smooth closed curves, then the slot is cut out as an
# exact horizontal band (y 191.0 to 203.4, measured at 50% coverage), so its edges are straight and its corners sharp
SLOT = (191.0, 203.4)
closed = navy_cov.copy()
band = slice(184, 211)
closed[band, 1240:] = np.maximum(closed[band, 1240:], np.linspace(closed[183, 1240:], closed[211, 1240:], 211 - 184 + 2)[1:-1])
navy = V.clean(V.trace(up(closed, 1.0), 1 / UP, (0, 0), 1.1, 0.4, UP * UP * 30), **CURVY)
star = V.clean(V.trace(star_m, 1 / UP, (0, 0), 1.0, 0.3, UP * UP * 30), **CURVY)
# fairing: corners stay sharp, every curve between them is re-fitted smooth with few nodes
# J: constructed (stem, terminal, four quarter-curves for the bowl), 14 parameters fitted to the original
jm = letters_m.copy(); jm[:, 340 * UP:] = False
JQ = dict(stem_l=212.5, stem_r=308.5, cap=35.5, jo=285.0, cxo=162.5, yb=407.5, term_l=16.5, term_t=261.5,
          term_r=107.5, ji=290.0, cxi=160.0, ybi=328.5, ko=0.62, ki=0.6)
JQ, j_iou = jgeom.fit_params(JQ, list(JQ), jm, UP)
# one cap line and one baseline for J, I, V (taken from the I, the plainest letter)
# one cap line and one baseline for J, I, V (mean of the I's and V's flat tops / bottoms)
tops = [p[1] for c in IV for g in c for p in g[1:] if p[1] < 60]; bots = [p[1] for c in IV for g in c for p in g[1:] if p[1] > 380]
CAP, BASE = float(np.mean(tops)), float(np.mean(bots))
IV = [[("L", *[np.array([p[0], CAP if p[1] < 60 else BASE if p[1] > 380 else p[1]]) for p in g[1:]]) for g in c] for c in IV]
JQ["cap"] = round(CAP, 2)
J = jgeom.J_path(JQ)
navy = V.fair(navy, corner_deg=55, window=8.0, sigma=4.0, tol=1.2, straight=1.0, min_line=1e9)
slot = [[("L", np.array(a, float), np.array(b, float)) for a, b in
         [((1160, SLOT[0]), (1470, SLOT[0])), ((1470, SLOT[0]), (1470, SLOT[1])), ((1470, SLOT[1]), (1160, SLOT[1])), ((1160, SLOT[1]), (1160, SLOT[0]))]]]
navy = V.boolean(navy, slot, "difference")
star, star_fit = jgeom.star_from_mask(star_m, UP)       # 4 tips + 4 fitted cubics
star_info = {}


# tagline: Montserrat ExtraBold fitted to the original letters
gray = A.mean(2); m = (gray < 128); m[:TAG_Y] = False
n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype("uint8"), 8)
comps = sorted([s for s in st[1:] if s[4] > 80], key=lambda s: s[0])
TEXT = "HYDRONIC CHILLER SYSTEM"
letters_only = TEXT.replace(" ", "")
assert len(comps) == len(letters_only), len(comps)
cap_top = float(np.median([s[1] for s in comps])); cap_h = float(np.median([s[3] for s in comps]))
font = TTFont(FONT); gs = font.getGlyphSet(); cmap = font.getBestCmap(); upm = font["head"].unitsPerEm
capH = font["OS/2"].sCapHeight; sc = cap_h / capH
hmtx = font["hmtx"]
# glyph centres along the line at tracking 0, then solve x0, tracking, extra word space by least squares
xs, cen, k_letter, k_space = 0.0, [], 0, 0
rows = []
for ch in TEXT:
    gname = cmap[ord(ch)]; adv = hmtx[gname][0]
    if ch == " ":
        k_space += 1; xs += adv; continue
    bp = BoundsPen(gs); gs[gname].draw(bp); bx0, _, bx1, _ = bp.bounds
    rows.append((xs + (bx0 + bx1) / 2, k_letter, k_space)); xs += adv; k_letter += 1
obs = np.array([s[0] + s[2] / 2 for s in comps])
M = np.array([[1.0, k, sp] for _, k, sp in rows]); y = obs - sc * np.array([r[0] for r in rows])
x0, track, wsp = np.linalg.lstsq(M, y, rcond=None)[0]
pen = SVGPathPen(gs); xs = 0.0; k_letter = k_space = 0
for ch in TEXT:
    gname = cmap[ord(ch)]; adv = hmtx[gname][0]
    if ch == " ":
        xs += adv; k_space += 1; continue
    ox = x0 + sc * xs + track * k_letter + wsp * k_space
    tp = TransformPen(pen, (sc, 0, 0, -sc, ox, cap_top + cap_h))
    gs[gname].draw(tp); xs += adv; k_letter += 1
tag_d = pen.getCommands()

out = {"viewBox": [0, 0, W, H], "elements": {
    "J": {"d": V.svg_d(J), "fill": "red", "stats": V.stats(J), "params": {k: round(v, 2) for k, v in JQ.items()}, "fit_iou": round(float(j_iou), 4)},
    "I_V": {"d": V.svg_d(IV), "fill": "red", "stats": V.stats(IV)},
    "O_ring": {"d": V.svg_d(navy), "fill": "navy", "stats": V.stats(navy)},
    "star": {"d": V.svg_d(star), "fill": "red", "stats": V.stats(star), "side_error_mean_max": star_fit},
    "tagline": {"d": tag_d, "fill": "navy", "stats": f"Montserrat ExtraBold, cap height {cap_h:.1f}, tracking {track:.2f}"},
}}
json.dump(out, open(f"{HERE}/jivo_master.json", "w"), indent=1)
for k, v in out["elements"].items(): print(k, v["stats"])

