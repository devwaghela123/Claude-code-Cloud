"""wall_split_indoor: wall-mounted split AC indoor unit, 1.5 TR class (the regular way). Unbranded, white.
Body 998 W x 345 H x 210 D mm (see SPEC.md for sources). Horizontal flap shown open (cooling swing), vertical vanes
in the outlet, gloss front panel, top intake grille, display, refrigerant tails (gas + liquid, black insulation) and
drain hose leaving the back and running out to the right along the wall.
Origin: wall plane (y = 0), centred in X, z = 0 at the underside of the casing. Body towards -Y (front faces -Y).
Run: cd /tmp && /home/user/bpyenv/bin/python <this file>      (PROOF_RES=360 for a quick proof)
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, std_indoor as ind
import bmesh

W, H, D = 0.998, 0.345, 0.210
OUT_X = 0.400            # outlet half width
FLAP_DEG = 35            # flap open angle below horizontal

std.reset(); m = std.M; M = ind.mats(); WH, BLK = m("white_abs"), m("black_plastic")
root = std.root("wall_split_indoor")

def arc(cy, cz, r, a0, a1, n=8):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]

# --- chassis: (y, z) section swept along X
sec = [(0.0, 0.010)] + [(0.0, H - 0.008)] + arc(-0.008, H - 0.008, 0.008, 0, 90, 3)[1:] \
    + arc(-0.165, H - 0.045, 0.045, 90, 180, 10) + arc(-0.150, 0.075, 0.060, 180, 270, 10) \
    + [(-0.020, 0.0)] + arc(-0.010, 0.010, 0.010, 270, 360, 3)[1:-1]
sec = [p for i, p in enumerate(sec) if i == 0 or (abs(p[0] - sec[i - 1][0]) + abs(p[1] - sec[i - 1][1])) > 1e-5]
chassis = ind.mesh("chassis", lambda bm: ind.bm_extrude_x(bm, sec, -W / 2, W / 2), WH, root)
for p in chassis.data.polygons: p.use_smooth = True

# outlet: elliptical scroll cut out of the bottom front (cut faces become the dark duct)
def outlet_cutter(bm):
    s = [(-0.26, -0.06), (-0.26, 0.050), (-0.205, 0.050), (-0.185, 0.072), (-0.160, 0.092), (-0.125, 0.106),
         (-0.095, 0.104), (-0.075, 0.090), (-0.066, 0.065), (-0.070, 0.035), (-0.080, 0.012), (-0.087, 0.0), (-0.087, -0.06)]
    ind.bm_extrude_x(bm, s, -OUT_X, OUT_X)
# top intake slots
def intake_cutter(bm):
    n = 54; pitch = 0.0165; x0 = -(n - 1) * pitch / 2
    for i in range(n):
        ind.bm_prism(bm, ind.rrect_pts(0.007, 0.085, 0.0035, 3, x0 + i * pitch, -0.066), H - 0.010, H + 0.02)
for name, fn in (("outlet", outlet_cutter), ("intake", intake_cutter)):
    cu = ind.mesh(name + "_cutter", fn, BLK, None)
    md = chassis.modifiers.new("cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = cu; md.solver = "EXACT"
    md.material_mode = "TRANSFER"; cu.hide_render = True; cu.hide_viewport = True
    ind.bake(chassis); bpy_ = sys.modules["bpy"]; bpy_.data.objects.remove(cu, do_unlink=True)
std.bevel(chassis, 0.0025, 2, 30)

# dark floor of the intake (behind the slots) so the slots read with depth
std.rbox("intake_plenum", (0.92, 0.095, 0.002), (0, -0.066, H - 0.011), BLK, root, bev=0)

# --- gloss front panel wrapping over the top-front radius
outer = [(-0.120, H + 0.003), (-0.165, H + 0.003)] + arc(-0.165, H - 0.045, 0.048, 90, 180, 12)[1:] + [(-0.213, 0.093)]
inner = [(-0.209, 0.093)] + arc(-0.165, H - 0.045, 0.044, 180, 90, 12)[:-1] + [(-0.165, H - 0.001), (-0.120, H - 0.001)]
ind.mesh("front_panel", lambda bm: ind.bm_extrude_x(bm, outer + inner, -0.486, 0.486), m("white_gloss"), root, bev=0.0015, seg=3)

# --- display window with set-temperature digits and run lamp (front, right)
dx, dz, dy = 0.330, 0.165, -0.2131
ind.mesh("display_window", lambda bm: ind.bm_prism(bm, ind.rrect_pts(0.074, 0.024, 0.006, 4), -0.0006, 0.0006), M["smoked"], root,
         loc=(dx, dy, dz), rot=(math.pi / 2, 0, 0), bev=0.0004)
digits = std._principled("ind_led_digits", (1, 1, 1), rough=0.5, emis=(0.85, 0.93, 1.0), emis_s=3.0, noise=0.0)
ind._text_parented("display_digits", "24", 0.016, (dx - 0.010, dy - 0.0008, dz), digits, root, (math.pi / 2, 0, 0))
std.cyl("run_lamp", 0.0018, 0.0006, (dx + 0.024, dy - 0.0008, dz), m("led_blue"), root, rot=(math.pi / 2, 0, 0), verts=16, bev=0)

# --- horizontal flap, open (hinged at its rear edge, front edge down)
c = 0.115; th = math.radians(FLAP_DEG); hinge = (-0.093, -0.002)
cy, cz = hinge[0] - c / 2 * math.cos(th), hinge[1] - c / 2 * math.sin(th)
fsec = ind.blade_section(c, 0.006, 0.007, 12)
ind.mesh("flap", lambda bm: ind.bm_extrude_x(bm, fsec, -OUT_X + 0.004, OUT_X - 0.004), WH, root,
         loc=(0, cy, cz), rot=(-th, 0, math.pi), bev=0.0008, seg=2)
for sx in (-1, 1):   # flap arms at the ends
    std.rbox(f"flap_arm_{'a' if sx < 0 else 'b'}", (0.004, 0.040, 0.010),
             (sx * (OUT_X - 0.012), hinge[0] - 0.012, hinge[1] + 0.002), m("grey_plastic"), root, rot=(-th * 0.5, 0, 0), bev=0.001)
# vertical vanes in the duct
n = 19; vp = 2 * (OUT_X - 0.02) / (n - 1)
vane = std.rbox("vanes", (0.0022, 0.046, 0.050), (-(OUT_X - 0.02), -0.122, 0.062), WH, root, bev=0.0008, seg=2)
std.array_grid(vane, nx=n, dx=vp)

# --- refrigerant tails + drain hose: leave the back, run out of the right-hand side along the wall
INS, CU, BR = m("insulation_black"), m("copper"), m("brass")
xe = W / 2 + 0.15   # tails end 150 mm right of the unit
runs = (("gas", (-0.020, 0.055), 0.0160, 0.00635, 0.0125),       # 1/2" gas line, 13 mm insulation wall
        ("liquid", (-0.020, 0.024), 0.0110, 0.003175, 0.0090))   # 1/4" liquid line
for kind, (yy, zz), r_ins, r_cu, r_nut in runs:
    ind.pipe(f"{kind}_insulation", [(0.20, yy, zz), (xe - 0.035, yy, zz)], r_ins, INS, root)
    std.cyl(f"{kind}_tape_end", r_ins + 0.0008, 0.012, (xe - 0.041, yy, zz), m("grey_plastic"), root, rot=(0, math.pi / 2, 0), verts=24, bev=0.0005)
    std.cyl(f"{kind}_copper", r_cu, 0.03, (xe - 0.022, yy, zz), CU, root, rot=(0, math.pi / 2, 0), verts=20, bev=0)
    std.cyl(f"{kind}_flare_nut", r_nut, 0.016, (xe - 0.008, yy, zz), BR, root, rot=(0, math.pi / 2, 0), verts=6, bev=0.001)
    ind.port(f"PORT_{kind}_1", (xe, yy, zz), (1, 0, 0), root)
# drain hose (ribbed look from rings)
dy_, dz_ = -0.048, 0.016
ind.pipe("drain_hose", [(0.20, dy_, dz_), (xe, dy_, dz_)], 0.0085, m("grey_plastic"), root)
for i in range(14):
    std.cyl(f"drain_rib_{i}", 0.0093, 0.004, (W / 2 + 0.01 + i * 0.010, dy_, dz_), m("grey_plastic"), root,
            rot=(0, math.pi / 2, 0), verts=16, bev=0)
ind.port("PORT_drain_1", (xe, dy_, dz_), (1, 0, 0), root)
# wrap band holding the bundle where it leaves the unit
std.rbox("tail_wrap", (0.03, 0.062, 0.066), (W / 2 + 0.02, -0.028, 0.036), m("upvc_white"), root, bev=0.006, seg=3)

res = int(os.environ.get("PROOF_RES", 720))
st = std.finish("wall_split_indoor", [root], HERE, do_proof=False)
ind.ceiling_proof(os.path.join(HERE, "proof.jpg"), [root], views=((-35, -14), (0, -4), (145, 16)), res=res,
                  samples=48 if res >= 720 else 24)
print("STATS", st)
