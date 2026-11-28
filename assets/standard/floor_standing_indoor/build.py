"""floor_standing_indoor: floor-standing ("pillar" / tower) indoor unit, hydronic fan-coil on the AVITOR side:
chilled / hot water in, no refrigerant indoors. Unbranded white, generic premium design.
Body 520 W x 1800 H x 330 D mm (in range of real tower units: Panasonic CS-J28FFP8 500 x 1680 x 298,
CS-J45FFP8 600 x 1880 x 350; Hisense 580 x 1870 x 380; Samsung AC048 610 x 1850 x 400).
Front: gloss panel, tall air outlet column (horizontal louvres + vertical swing vanes behind), display "24" + run lamp,
lower intake grille; side intake grilles; dark plinth. Back: insulated water supply / return with brass unions and
a drain hose, leaving the back low and running out to the right along the wall.
Origin: wall plane (y = 0), centred in X, z = 0 on the floor. Body towards -Y (front faces -Y).
Run: cd /tmp && /home/user/bpyenv/bin/python <this file>      (PROOF_RES=360 for a quick proof)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std                 # noqa: E402
import std_indoor as ind   # noqa: E402

W, H, D = 0.520, 1.800, 0.330
GAP = 0.040                      # stand-off from the wall (pipes run in it)
std.reset()
m = std.M
M = ind.mats()
WH, GL, BLK, GR = m("white_abs"), m("white_gloss"), m("black_plastic"), m("grey_plastic")
root = std.root("floor_standing_indoor")
y0, y1 = -GAP - D, -GAP          # body front / back planes

# --- body: rounded cabinet on a recessed dark plinth
std.rbox("plinth", (W - 0.03, D - 0.03, 0.060), (0, (y0 + y1) / 2, 0.030), BLK, root, bev=0.004)
std.rbox("cabinet", (W, D, H - 0.060), (0, (y0 + y1) / 2, 0.060 + (H - 0.060) / 2), WH, root, bev=0.030, seg=6)
# gloss front panel (stands 6 mm proud), the outlet column and display sit in it
std.rbox("front_panel", (W - 0.050, 0.008, H - 0.200), (0, y0 - 0.002, 0.100 + (H - 0.200) / 2), GL, root, bev=0.006, seg=4)
# top cap (slightly darker band, a classic tower detail)
std.rbox("top_cap", (W - 0.010, D - 0.010, 0.018), (0, (y0 + y1) / 2, H - 0.009), GR, root, bev=0.008, seg=3)

# --- air outlet column: dark recess, horizontal louvres in front, vertical swing vanes behind
ox_w, oz0, oz1 = 0.150, 0.950, 1.640
std.rbox("outlet_recess", (ox_w, 0.020, oz1 - oz0), (0, y0 - 0.004, (oz0 + oz1) / 2), BLK, root, bev=0.010, seg=3)
for nm_, sz, loc in (("t", (ox_w + 0.020, 0.004, 0.010), (0, y0 - 0.007, oz1 + 0.005)),       # thin frame round the outlet
                     ("b", (ox_w + 0.020, 0.004, 0.010), (0, y0 - 0.007, oz0 - 0.005)),
                     ("l", (0.010, 0.004, oz1 - oz0 + 0.020), (-ox_w / 2 - 0.005, y0 - 0.007, (oz0 + oz1) / 2)),
                     ("r", (0.010, 0.004, oz1 - oz0 + 0.020), (ox_w / 2 + 0.005, y0 - 0.007, (oz0 + oz1) / 2))):
    std.rbox(f"outlet_trim_{nm_}", sz, loc, m("grey_plastic"), root, bev=0.002)
n_l = 16
for i in range(n_l):                              # each louvre tilted 18 deg down, stacked straight up the column
    std.rbox(f"louvre_{i:02d}", (ox_w - 0.012, 0.010, 0.006), (0, y0 - 0.021, oz0 + 0.025 + i * (oz1 - oz0 - 0.05) / (n_l - 1)),
             WH, root, bev=0.002, seg=2, rot=(math.radians(-18), 0, 0))
for i, x in enumerate((-0.045, -0.015, 0.015, 0.045)):
    std.rbox(f"swing_vane_{i}", (0.004, 0.004, oz1 - oz0 - 0.03), (x, y0 - 0.0155, (oz0 + oz1) / 2), GR, root,
             rot=(0, 0, math.radians(14)), bev=0.001)

# --- display: smoked window, set temperature, run lamp
dz = 0.800
ind.mesh("display_window", lambda bm: ind.bm_prism(bm, ind.rrect_pts(0.110, 0.050, 0.008, 4), -0.0008, 0.0008), M["smoked"], root,
         loc=(0, y0 - 0.0065, dz), rot=(math.pi / 2, 0, 0), bev=0.0005)
digits = std._principled("ind_led_digits", (1, 1, 1), rough=0.5, emis=(0.85, 0.93, 1.0), emis_s=3.0, noise=0.0)
ind._text_parented("display_digits", "24", 0.030, (-0.020, y0 - 0.0075, dz - 0.010), digits, root, (math.pi / 2, 0, 0))
std.cyl("run_lamp", 0.003, 0.001, (0.040, y0 - 0.0075, dz + 0.012), m("led_blue"), root, rot=(math.pi / 2, 0, 0), verts=16, bev=0)

# --- intake: lower front grille (horizontal slots) and both side grilles
for i in range(22):
    z = 0.140 + i * 0.022
    std.rbox(f"front_slot_{i}", (W - 0.120, 0.004, 0.010), (0, y0 - 0.006, z), BLK, root, bev=0.002)
for sx in (-1, 1):
    for i in range(26):
        z = 0.150 + i * 0.024
        std.rbox(f"side_slot_{'L' if sx < 0 else 'R'}_{i}", (0.004, D - 0.120, 0.010), (sx * (W / 2 + 0.001), (y0 + y1) / 2, z), BLK, root, bev=0.002)

# --- water connections (AVITOR: chilled / hot water, no refrigerant indoors) + drain, out to the right along the wall
INS, CU, BR = m("insulation_black"), m("copper"), m("brass")
xe = W / 2 + 0.150
for kind, z in (("chw_supply", 0.240), ("chw_return", 0.180)):
    yy = -GAP / 2
    ind.pipe(f"{kind}_insulation", [(0.120, yy, z), (xe - 0.035, yy, z)], 0.017, INS, root)
    std.cyl(f"{kind}_tape_end", 0.0178, 0.012, (xe - 0.041, yy, z), GR, root, rot=(0, math.pi / 2, 0), verts=24, bev=0.0005)
    std.cyl(f"{kind}_copper", 0.0075, 0.03, (xe - 0.022, yy, z), CU, root, rot=(0, math.pi / 2, 0), verts=20, bev=0)
    std.cyl(f"{kind}_union", 0.0125, 0.018, (xe - 0.008, yy, z), BR, root, rot=(0, math.pi / 2, 0), verts=6, bev=0.001)
    ind.port(f"PORT_{kind}_1", (xe, yy, z), (1, 0, 0), root)
ind.pipe("drain_hose", [(0.120, -GAP / 2, 0.110), (xe, -GAP / 2, 0.100)], 0.0085, GR, root)
ind.port("PORT_drain_1", (xe, -GAP / 2, 0.100), (1, 0, 0), root)
std.rbox("tail_wrap", (0.030, GAP - 0.004, 0.170), (W / 2 + 0.020, -GAP / 2, 0.180), m("upvc_white"), root, bev=0.006, seg=3)

res = int(os.environ.get("PROOF_RES", 720))
st = std.finish("floor_standing_indoor", [root], HERE, do_proof=True, res=res, samples=48 if res >= 720 else 24,
                proof_views=((-35, 8), (0, 4)))
print("STATS", st)
