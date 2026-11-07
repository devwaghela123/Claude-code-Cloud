"""Signature dual-view sculpture: from the front it reads as the full logo (symbol + "Signature"), from the right side
(looking straight along the length) it reads as the S symbol. Made by intersecting two extrusions: the front logo pushed
back through the depth, and the symbol pushed across the width; what survives in both is the sculpture.
   python signature_sculpture.py <logo.png|webp> <out_dir> [length_mm=220] [depth_mm=71.5] [gap_px=36]
Size (Dev, 7 Nov): about 1.5 x an iPhone 12's height long (146.7 mm -> 220 mm with the base), an iPhone 12's width deep (71.5 mm).
Writes: signature_logo_tight.png (the logo with the gap reduced), signature_sculpture.stl / .glb (white, on a base,
clear pins under any piece that would otherwise float), and the two masks it used."""
import sys, os, numpy as np
from PIL import Image
from skimage import measure
from scipy.ndimage import gaussian_filter, zoom
import manifold3d as mf
import trimesh

src, OUT = sys.argv[1], sys.argv[2]
LEN = float(sys.argv[3]) if len(sys.argv) > 3 else 220.0
DEP = float(sys.argv[4]) if len(sys.argv) > 4 else 71.5
GAP = int(sys.argv[5]) if len(sys.argv) > 5 else 36
MX = 8.0                                   # base margin at each end
# printer-friendly (7 Nov): strokes thickened so the thinnest tail is ~1.2 mm, sturdy flared pins, no crumbs
FRONT_GROW, SIDE_GROW = 0.35, 0.15         # mm added to every edge of the front logo / the side symbol
PIN_R, PIN_R_TALL, FLARE_R = 1.2, 1.4, 2.2 # pin radius (tall pins > 25 mm get the thicker one), flared foot radius
MIN_PIECE = 4.0                            # mm^3: smaller fragments are dropped
os.makedirs(OUT, exist_ok=True)

a = np.asarray(Image.open(src).convert("RGBA")).astype(int)
ink = (a[..., 0] > 140) & (a[..., 1] < 110) & (a[..., 2] < 120) & (a[..., 3] > 100)
cols = ink.any(0)
# the symbol is everything left of the widest empty column run after it; the wordmark is everything right of it
xs = np.where(cols)[0]
gaps = [(x0, x1) for x0, x1 in zip(xs[:-1], xs[1:]) if x1 - x0 > 40]
g0, g1 = gaps[0]
sym = ink[:, :g0 + 1]
word = ink[:, g1:]
# 1) the logo with the gap reduced
tight = np.zeros((ink.shape[0], sym.shape[1] + GAP + word.shape[1]), bool)
tight[:, :sym.shape[1]] = sym; tight[:, sym.shape[1] + GAP:] = word
rgba = np.zeros(tight.shape + (4,), np.uint8); rgba[tight] = (228, 0, 27, 255)
Image.fromarray(rgba).save(os.path.join(OUT, "signature_logo_tight.png"))
wb = np.full(tight.shape + (3,), 255, np.uint8); wb[tight] = (228, 0, 27)
Image.fromarray(wb).save(os.path.join(OUT, "signature_logo_tight_white.png"))
print("gap", g1 - g0 - 1, "->", GAP, "px")

def crop(m):
    r = np.where(m.any(1))[0]; c = np.where(m.any(0))[0]
    return m[r[0]:r[-1] + 1, c[0]:c[-1] + 1]
front = crop(tight)                       # rows = height, cols = width
side = crop(sym)                          # the symbol alone
HMM = (LEN - 2 * MX) * front.shape[0] / front.shape[1]     # the height follows from the length and the logo's proportions
k = HMM / front.shape[0]                  # mm per front pixel
ks = HMM / side.shape[0]                  # the symbol is scaled to the full height, so it covers every row of the logo
W, Dp = front.shape[1] * k, side.shape[1] * ks
print("sculpture", round(W, 1), "x", round(Dp, 1), "x", HMM, "mm")

def section(mask, sx, sy, x0, y0, up=3):
    """Mask -> manifold CrossSection in (u, v) mm; u along columns, v up. The mask is upsampled and softened first so the
    outline follows the logo's curves instead of its pixel steps."""
    pad = np.pad(mask.astype(float), 2)
    f = gaussian_filter(zoom(pad, up, order=1), sigma=up * 0.9)
    loops = []
    for c in measure.find_contours(f, 0.5):
        c = measure.approximate_polygon(c / up, tolerance=0.08)
        if len(c) < 4: continue
        u = (c[:, 1] - 2) * sx + x0; v = (mask.shape[0] - (c[:, 0] - 2)) * sy + y0
        loops.append(np.c_[u, v][:-1])
    return mf.CrossSection(loops, mf.FillRule.EvenOdd)

fs = section(front, k, k, -W / 2, 0).offset(FRONT_GROW, mf.JoinType.Round)   # (x, z)
ss = section(side, ks, ks, -Dp / 2, 0).offset(SIDE_GROW, mf.JoinType.Round)   # (y, z): image left = viewer's left from the right side
F = fs.extrude(Dp + 2).rotate((90, 0, 0)).translate((0, Dp / 2 + 1, 0))          # front prism, through the depth
Sd = ss.extrude(W + 2).rotate((90, 0, 0)).rotate((0, 0, 90)).translate((-W / 2 - 1, 0, 0))   # side prism, across the width
body = F ^ Sd
parts = [p for p in body.decompose() if p.volume() > MIN_PIECE]
body = parts[0]
for p in parts[1:]: body = body + p
print("pieces", len(parts))
# base: a chamfered slab under it; flared pins under any piece that does not reach the base (two under long ones)
BT = 8.0
MY = max(4.0, (DEP - Dp) / 2)
BL, BD = W + 2 * MX, Dp + 2 * MY
bs = mf.CrossSection.square((BL, BD), center=True)
base = (mf.Manifold.extrude(bs.offset(-0.8, mf.JoinType.Miter), 0.8, scale_top=((BL) / (BL - 1.6), (BD) / (BD - 1.6)))     # bottom chamfer
        + mf.Manifold.extrude(bs, BT - 1.6).translate((0, 0, 0.8))
        + mf.Manifold.extrude(bs, 0.8, scale_top=((BL - 1.6) / BL, (BD - 1.6) / BD)).translate((0, 0, BT - 0.8))).translate((0, 0, -BT + 0.4))
pins = []
def pin_at(x, y, z):
    r = PIN_R_TALL if z > 25 else PIN_R
    shaft = mf.Manifold.cylinder(z + BT * 0.5 + 1.0, r, r, 32).translate((x, y, -BT * 0.5))
    foot = mf.Manifold.cylinder(3.0, FLARE_R, r, 32).translate((x, y, 0.4))                    # a cone where it meets the base
    return shaft + foot
for p in parts:
    v = p.to_mesh().vert_properties[:, :3]
    if v[:, 2].min() <= 0.6: continue
    i = np.argmin(v[:, 2]); pins.append(pin_at(*v[i]))
    if np.ptp(v[:, 0]) > 30:                                    # a long slab: a second pin at its other end
        far = v[np.abs(v[:, 0] - v[i, 0]) > 0.6 * np.ptp(v[:, 0])]
        if len(far): j = np.argmin(far[:, 2]); pins.append(pin_at(*far[j]))
pin = pins[0] if pins else None
for q in pins[1:]: pin = pin + q
print("pins", len(pins))
def tm(man):
    m = man.to_mesh(); return trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts)
solid = body + base + (pin if pin else mf.Manifold())
# knife contacts (two slices touching along a line) confuse slicers: put a 0.7-1.0 mm bead on each until none are left
np.random.seed(7)
for it in range(10):
    t = tm(solid); t.merge_vertices(digits_vertex=4)
    u, c = np.unique(t.edges_sorted, axis=0, return_counts=True)
    bad = u[c != 2]
    print("knife edges", len(bad))
    if not len(bad): break
    r = 0.35 if it < 3 else 0.5                                  # later rounds: a bigger bead, also on the edge ends
    mids = t.vertices[bad].mean(1) if it < 3 else np.r_[t.vertices[bad].mean(1), t.vertices[np.unique(bad)]]
    beads = None
    for q in mids:
        b = mf.Manifold.sphere(r, 12).translate(tuple(q + np.random.uniform(-0.01, 0.01, 3)))
        beads = b if beads is None else beads + b
    solid = solid + beads
t.export(os.path.join(OUT, "signature_sculpture.stl"))
print("stl watertight", t.is_watertight, "bodies", t.body_count, "size", t.extents.round(1))
# coloured GLB (metres): white sculpture, soft white base, clear acrylic pins
sc = trimesh.Scene()
def add(man, name, rgba, metal=0.0, rough=0.5):
    if man is None: return
    g = tm(man); g.apply_scale(0.001)
    g.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))   # glTF is Y-up: our Z-up -> Y-up
    g.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=name, baseColorFactor=rgba, metallicFactor=metal, roughnessFactor=rough,
                                                                                      alphaMode="BLEND" if rgba[3] < 255 else "OPAQUE"))
    sc.add_geometry(g, node_name=name)
add(body, "signature", [246, 245, 241, 255], 0.0, 0.45)
add(base, "base", [236, 234, 229, 255], 0.0, 0.6)
add(pin, "clear_pins", [220, 235, 245, 70], 0.0, 0.05)
sc.export(os.path.join(OUT, "signature_sculpture.glb"))
Image.fromarray(front.astype(np.uint8) * 255).save(os.path.join(OUT, "mask_front.png"))
Image.fromarray(side.astype(np.uint8) * 255).save(os.path.join(OUT, "mask_side.png"))
print("done")
