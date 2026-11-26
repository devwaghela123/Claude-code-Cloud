"""cassette_1way: 1-way slim ceiling cassette for narrow rooms, chilled-water. One long outlet along the front (-Y),
return grille behind it. Body 1102 x 360 x 185, panel 1200 x 424 x 24 (see SPEC.md for sources).
Origin: ceiling plane centre (z = 0). Panel top seats on the ceiling at z = 0, face at z = -0.024 facing down;
body, connections and hangers above (+Z). Air is thrown towards -Y (the front).
Run: cd /tmp && /home/user/bpyenv/bin/python <this file>      (PROOF_RES=360 for a quick proof)
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, std_indoor as ind

PW, PD, PH = 1.200, 0.424, 0.024           # panel
BW, BD, BH = 1.102, 0.360, 0.185           # body
SX = 0.470                                 # half length of outlet and grille
SLOT = (-0.172, -0.104)                    # outlet slot y range (68 mm)
GRL = (-0.080, 0.160)                      # grille opening y range (240 mm)
SEAM = 0.490                               # end-cap seams
LOUVRE_DEG = 30

std.reset(); m = std.M; M = ind.mats(); W, G, BLK = m("white_abs"), M["gloss"], m("black_plastic")
root = std.root("cassette_1way")
face = -PH

# --- panel
def cutters(bm):
    sy0, sy1 = SLOT; gy0, gy1 = GRL
    ind.bm_prism(bm, ind.rrect_pts(2 * SX, sy1 - sy0, 0.006, 3, 0, (sy0 + sy1) / 2), face - 0.02, 0.01)
    ind.bm_prism(bm, ind.rrect_pts(2 * SX + 0.004, gy1 - gy0 + 0.004, 0.008, 4, 0, (gy0 + gy1) / 2), face - 0.02, 0.01)
    for sx in (-1, 1):
        ind.bm_prism(bm, ind.rrect_pts(0.0016, PD + 0.04, 0.0, 1, sx * SEAM, 0), face - 0.02, -0.004)
ind.panel_slab("panel", PW, PD, PH, 0.024, G, root, cutters)

# --- outlet well + long louvre (open 30 deg, outer edge down: air thrown forward along the ceiling)
sy0, sy1 = SLOT; sw = sy1 - sy0; my = (sy0 + sy1) / 2
ind.slot_liner("outlet_well", 2 * SX - 0.0012, sw - 0.0012, PH, BLK, root, 0, my)
sec = ind.blade_section(sw - 0.012, 0.0045, 0.003)
ind.mesh("louvre", lambda bm: ind.bm_extrude_x(bm, sec, -SX + 0.004, SX - 0.004), W, root,
         loc=(0, my, face + 0.007), rot=(-math.radians(LOUVRE_DEG), 0, math.pi), bev=0.0006, seg=2)
# centre support of the long louvre + end pins
std.rbox("louvre_support", (0.006, 0.010, 0.020), (0, my + 0.024, face + 0.016), m("grey_plastic"), root, bev=0.001)
for sx in (-1, 1):
    std.cyl(f"louvre_pin_{'a' if sx < 0 else 'b'}", 0.003, 0.004, (sx * (SX - 0.002), my, face + 0.007), m("grey_plastic"),
            root, rot=(0, math.pi / 2, 0), verts=12, bev=0)

# --- return grille (frame + fine bars along the length), filter behind
gy0, gy1 = GRL; gcy = (gy0 + gy1) / 2; gd = gy1 - gy0; fr = 0.018; gz0 = face + 0.0015
outer = ind.rrect_pts(2 * SX, gd, 0.007, 4, 0, gcy); inner = ind.rrect_pts(2 * SX - 2 * fr, gd - 2 * fr, 0.003, 4, 0, gcy)
ind.mesh("grille_frame", lambda bm: ind.bm_ring(bm, outer, inner, gz0, gz0 + 0.010), W, root, bev=0.0008, seg=2)
Ld = gd - 2 * fr; pitch = 0.0105; n = int(Ld / pitch); y0 = gcy - (n - 1) * pitch / 2
bar = std.rbox("grille_bars", (2 * SX - 2 * fr + 0.004, 0.0045, 0.008), (0, y0, gz0 + 0.0044), W, root, bev=0.0011, seg=2)
std.array_grid(bar, ny=n, dy=pitch)
std.rbox("filter", (2 * SX - 2 * fr + 0.006, Ld + 0.006, 0.002), (0, gcy, gz0 + 0.019), M["filter"], root, bev=0)
std.rbox("grille_plenum", (2 * SX + 0.004, gd + 0.004, 0.002), (0, gcy, -0.001), BLK, root, bev=0)
for sx in (-1, 1):
    std.rbox(f"grille_latch_{'a' if sx < 0 else 'b'}", (0.030, 0.007, 0.0012), (sx * SX * 0.5, gy0 + fr / 2, gz0 - 0.0004),
             m("grey_plastic"), root, bev=0.0004, seg=2)

# --- display on the right end cap, reading from the room (front)
ind.display_corner(root, (SEAM + PW / 2 - 0.0125) / 2, -0.135, face, 0.0, M)

# --- body above the ceiling
GALV = m("galvanized"); hbx, hby = BW / 2, BD / 2
ind.mesh("body", lambda bm: ind.bm_prism(bm, ind.rrect_pts(BW, BD, 0.02, 3), 0.002, BH), GALV, root, bev=0.004, seg=2)
ind.mesh("body_top_panel", lambda bm: ind.bm_prism(bm, ind.rrect_pts(BW - 0.10, BD - 0.08, 0.02, 3), BH, BH + 0.004),
         GALV, root, bev=0.002, seg=2)
std.rbox("electrical_box", (0.05, 0.20, 0.12), (-hbx - 0.025, 0.0, BH * 0.52), GALV, root, bev=0.003)
std.cyl("cable_gland", 0.009, 0.02, (-hbx - 0.03, 0.11, BH * 0.45), BLK, root, rot=(math.pi / 2, 0, 0), verts=16)
std.rbox("rating_label", (0.09, 0.0008, 0.06), (-0.3, hby + 0.0004, BH * 0.55), M["sticker"], root, bev=0)

# --- chilled-water connections + drain on the +X end
BR = m("brass"); xs = hbx; rotx = (0, math.pi / 2, 0); lab_rot = (math.pi / 2, 0, math.pi / 2)
for kind, (yy, zz), lab in (("chw_supply", (-0.075, 0.095), "CHW IN"), ("chw_return", (0.025, 0.095), "CHW OUT")):
    std.cyl(f"{kind}_grommet", 0.024, 0.006, (xs + 0.003, yy, zz), m("rubber"), root, rot=rotx, verts=24)
    std.cyl(f"{kind}_hex", 0.0165, 0.02, (xs + 0.016, yy, zz), BR, root, rot=rotx, verts=6, bev=0.0015)
    std.cyl(f"{kind}_thread", 0.0105, 0.026, (xs + 0.039, yy, zz), BR, root, rot=rotx, verts=24)
    ind.port(f"PORT_{kind}_1", (xs + 0.052, yy, zz), (1, 0, 0), root)
    std.rbox(f"{kind}_tag", (0.0008, 0.058, 0.016), (xs + 0.0004, yy, zz + 0.04), M["sticker"], root, bev=0)
    ind._text_parented(f"{kind}_tag_text", lab, 0.0095, (xs + 0.0010, yy, zz + 0.04), BLK, root, lab_rot)
yy, zz = 0.115, 0.125
std.cyl("drain_socket", 0.013, 0.05, (xs + 0.025, yy, zz), m("upvc_white"), root, rot=rotx, verts=24)
std.cyl("drain_socket_collar", 0.016, 0.008, (xs + 0.004, yy, zz), m("upvc_white"), root, rot=rotx, verts=24)
ind.port("PORT_drain_1", (xs + 0.05, yy, zz), (1, 0, 0), root)
std.rbox("drain_tag", (0.0008, 0.050, 0.016), (xs + 0.0004, yy, zz + 0.036), M["sticker"], root, bev=0)
ind._text_parented("drain_tag_text", "DRAIN", 0.0095, (xs + 0.0010, yy, zz + 0.036), BLK, root, lab_rot)

# --- hangers: brackets on the long sides near the ends, M10 rods
STEEL = m("steel_brushed"); rz = BH * 0.70; rod_top = BH + 0.20
for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
    x = sx * (hbx - 0.06); y = sy * hby
    std.rbox(f"hanger_{i}_plate", (0.07, 0.003, 0.06), (x, y + sy * 0.0015, rz - 0.01), STEEL, root, bev=0.0008, seg=2)
    std.rbox(f"hanger_{i}_tab", (0.07, 0.058, 0.003), (x, y + sy * 0.03, rz + 0.0185), STEEL, root, bev=0.0008, seg=2)
    ry = y + sy * 0.038
    std.cyl(f"hanger_{i}_rod", 0.005, rod_top - (rz - 0.03), (x, ry, (rod_top + rz - 0.03) / 2), STEEL, root, verts=12, bev=0)
    for j, zn in enumerate((rz + 0.027, rz + 0.010)):
        std.cyl(f"hanger_{i}_nut_{j}", 0.0085, 0.008, (x, ry, zn), STEEL, root, verts=6, bev=0.0008)
    for j, zn in enumerate((rz + 0.021, rz + 0.016)):
        std.cyl(f"hanger_{i}_washer_{j}", 0.011, 0.0015, (x, ry, zn), STEEL, root, verts=20, bev=0)

# --- internals for x-ray / cutaway (cross-flow fan, inclined coil, drain pan)
it = ind.group("internals", root)
std.cyl("crossflow_fan", 0.045, 2 * SX - 0.02, (0, 0.06, 0.075), m("fan_blade"), it, rot=(0, math.pi / 2, 0), verts=32)
std.cyl("fan_motor", 0.035, 0.07, (-hbx + 0.06, 0.06, 0.075), m("grey_plastic"), it, rot=(0, math.pi / 2, 0), verts=24)
std.rbox("coil", (2 * SX, 0.035, 0.13), (0, -0.07, 0.10), m("aluminium_fin"), it, rot=(math.radians(-25), 0, 0), bev=0.002)
std.rbox("drain_pan", (2 * SX + 0.04, 0.12, 0.03), (0, -0.09, 0.02), m("upvc_grey"), it, bev=0.002)
for j, yy in enumerate((-0.075, 0.025)):
    ind.pipe(f"coil_header_link_{j}", [(SX, -0.07 + j * 0.02, 0.10), (SX + 0.03, -0.07 + j * 0.02, 0.10), (SX + 0.03, yy, 0.095),
                                         (hbx, yy, 0.095)], 0.0085, m("copper"), it, bend=0.02)
std.rbox("drain_pump", (0.06, 0.05, 0.07), (hbx - 0.05, 0.10, 0.06), m("grey_plastic"), it, bev=0.003)

res = int(os.environ.get("PROOF_RES", 720))
st = std.finish("cassette_1way", [root], HERE, do_proof=False)
ind.ceiling_proof(os.path.join(HERE, "proof.jpg"), [root],
                  views=((-30, -35), (0, -55), (150, -30), (35, 32)), res=res, samples=48 if res >= 720 else 24)
print("STATS", st)
