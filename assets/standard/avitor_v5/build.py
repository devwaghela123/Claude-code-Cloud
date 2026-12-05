"""AVITOR v5, 5 TR (Jivo Smart Climtech): new body from Dev's factory video (5 Dec). bpy 5.2.2.  Revision 2.

Dev, 5 Dec (rev 1 rejected: "bright from all sides, dimensions not good, pipes formed the wrong way, logo low effort,
looks like a toy ... keep it realistic"):
  * size: front 48 in wide, 22 in deep; 56 in was measured WITH the pallet, so the cabinet is 52 in tall
    (1219 x 559 x 1321 mm). The front sits between square and the old tall rectangle, as in the video.
  * logo: the big AVITOR lockup printed on the right side panel; the triangle mark top-left on the front, lined up with
    the left fan. Printed on the paint (no white plate), matte like the paint.
  * realistic: guard-mounted external-rotor fans standing proud of the panel (deep wire guards, struts, feet, motor in
    front; no fan wiring), threaded UPVC water adaptors on brass nipples, hex bolts, fine coil fins, thin real bevels,
    powder-coat texture; proofs in daylight (sky HDRI + sun) on a concrete pad, not a flat studio.
Body (from the video): front = fan panel over a mid rail and two lower doors; back + left = L-shaped finned coil over
lower panels; right = service panel (knob, two brass valves) over the water-connection panel (2 x 2 sockets).
Origin = bottom centre of the cabinet, metres, Z up, front (fans) faces -Y.

Run (Mac runner, via film/tools/mac/job.sh):  build.py --preview <frames> <out_dir> <width> <spp>
   frames: 1 hero (front + logo side), 2 front, 3 rear (coil), 4 water connections, 5 logo side.
   The .glb and .blend (cabinet only, no ground) are written to <out_dir> with frame 1.
Run (build only):  build.py --build-only <out_dir>
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for _p in ("assets/standard/_lib", "film/lib"):
    sys.path.insert(0, os.path.join(REPO, _p))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import std  # noqa: E402

# v4 helpers (lathe, sweep, boxes, ports); its main() is guarded, so importing it builds nothing
_spec = importlib.util.spec_from_file_location("avitor_v4", os.path.join(REPO, "assets/standard/avitor/build.py"))
v4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v4)
PI = math.pi
TEX = os.path.join(REPO, "assets/standard/avitor/tex")

# ----------------------------------------------------------------------------------------------------------- size
IN = 0.0254
W, D, H = 48 * IN, 22 * IN, 52 * IN          # 1.2192 x 0.5588 x 1.3208 m (56 in incl. ~4 in pallet)
XO, YO = W / 2, D / 2
F = 0.040            # post section and rail face
BASE = 0.065         # base channel height
LID = 0.028          # lid sheet incl. down-turned skirt
OVH = 0.006          # lid overhang
TR = 0.034           # top rail height (under the lid)
ZM = 0.355           # mid-rail centre (video: 0.27 H)
MR = 0.034           # mid-rail height
REC = 0.004          # panels sit 4 mm behind the frame face
PT = 0.010           # panel (folded pan) depth
OVL = 0.008          # panels run behind the frame members (no see-through gaps)
ZU0, ZU1 = ZM + MR / 2, H - LID - TR          # upper band
ZL0, ZL1 = BASE, ZM - MR / 2                  # lower band
RV = 0.216           # venturi (panel hole) radius
RO = 0.232           # guard outer ring radius (~465 mm guard, video: 0.375 of the front width)
FXS = (-0.252, 0.252)
FZ = 0.805           # fan centre height (video: 0.61 H)
KHAKI = "#8C7D63"    # warm khaki albedo, toned from the video's panel (greyer than the rev-1 gold)


def mats():
    M = v4.mats()
    P, s = std._principled, std._srgb
    M.update(
        coat=P("v5_khaki_powder_coat", s(KHAKI), rough=0.52, noise=0.06, bump=0.025),
        frame=P("v5_khaki_frame", s(KHAKI), rough=0.48, noise=0.06, bump=0.025),
        bolt=P("v5_bolt_zinc_dark", s("#3A3C3E"), rough=0.38, metal=0.85, noise=0.05),
        fin=P("v5_coil_fin", s("#628A83"), rough=0.36, metal=0.6, noise=0.08),
        tube=P("v5_coil_tube_sheet", s("#9DA3A6"), rough=0.35, metal=1.0, noise=0.08),
        coil_core=P("v5_coil_core", s("#101716"), rough=0.7, noise=0.0),
        guard=P("v5_fan_guard", s("#141516"), rough=0.32, metal=0.4, coat=0.2, noise=0.04),
        motor=P("v5_fan_motor", s("#1B1C1D"), rough=0.42, metal=0.3, noise=0.05),
        blade=P("v5_fan_blade", s("#161718"), rough=0.4, noise=0.04),
        upvc=P("v5_upvc_white", s("#E4E3DE"), rough=0.38, noise=0.04),
        brass=std.M("brass"),
        knob=P("v5_knob", s("#151617"), rough=0.45, noise=0.02),
    )
    return M


# ----------------------------------------------------------------------------------------------------------- parts
def box(name, x0, x1, y0, y1, z0, z1, mat, root, bev=0.0015, seg=2):
    return v4.rbox(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat, root,
                   bev=bev, seg=seg)


_BOLT = {}


def bolt(loc, normal, M, root, name="frame_bolt"):
    """M8 hex bolt head on a washer, dark zinc, head along `normal`."""
    if "me" not in _BOLT:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.0095, radius2=0.0095, depth=0.0016)
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0075, radius2=0.0075, depth=0.0055)
        bmesh.ops.translate(bm, vec=(0, 0, 0.0035), verts=r["verts"])
        bmesh.ops.translate(bm, vec=(0, 0, 0.0008), verts=bm.verts)
        me = bpy.data.meshes.new("bolt")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(M["bolt"])
        _BOLT["me"] = me
    ob = bpy.data.objects.new(name, _BOLT["me"])
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = root
    ob.location = loc
    ob.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    return ob


def frame(root, M):
    zt = H - LID
    # base channel and lid (lid overhangs a little with a down-turned skirt)
    box("base_channel", -XO, XO, -YO, YO, 0.0, BASE, M["frame"], root, bev=0.002)
    box("lid", -XO - OVH, XO + OVH, -YO - OVH, YO + OVH, zt, H, M["frame"], root, bev=0.003, seg=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * XO, sx * (XO - F)))
            y0, y1 = sorted((sy * YO, sy * (YO - F)))
            box("corner_post", x0, x1, y0, y1, BASE - 0.001, zt + 0.001, M["frame"], root)
    for sy in (-1, 1):   # front / back rails and lower mullions
        y0, y1 = sorted((sy * YO, sy * (YO - F)))
        box("top_rail", -XO + F - 0.001, XO - F + 0.001, y0, y1, zt - TR, zt + 0.001, M["frame"], root)
        box("mid_rail", -XO + F - 0.001, XO - F + 0.001, y0, y1, ZM - MR / 2, ZM + MR / 2, M["frame"], root)
        box("mullion", -F / 2, F / 2, y0, y1, BASE - 0.001, ZL1 + 0.001, M["frame"], root)
    for sx in (-1, 1):   # side rails
        x0, x1 = sorted((sx * XO, sx * (XO - F)))
        box("top_rail_side", x0, x1, -YO + F - 0.001, YO - F + 0.001, zt - TR, zt + 0.001, M["frame"], root)
        box("mid_rail_side", x0, x1, -YO + F - 0.001, YO - F + 0.001, ZM - MR / 2, ZM + MR / 2, M["frame"], root)
    # bolts where the rails meet the posts, on both faces of every post, and at the mullion ends
    e = 0.0
    for z in (BASE + 0.020, ZM, zt - TR / 2):
        for sx in (-1, 1):
            for sy in (-1, 1):
                bolt((sx * (XO - F / 2), sy * (YO + e), z), (0, sy, 0), M, root)
                bolt((sx * (XO + e), sy * (YO - F / 2), z), (sx, 0, 0), M, root)
    for sy in (-1, 1):
        for z in (BASE + 0.020, ZL1 - 0.017):
            bolt((0.0, sy * (YO + e), z), (0, sy, 0), M, root)
        for x in (-XO / 2, XO / 2):
            bolt((x, sy * (YO + e), zt - TR / 2), (0, sy, 0), M, root)


def panel_xz(name, x0, x1, z0, z1, sy, M, root):
    yf = sy * (YO - REC)
    y0, y1 = sorted((yf, yf - sy * PT))
    return box(name, x0 - OVL, x1 + OVL, y0, y1, z0 - OVL, z1 + OVL, M["coat"], root, bev=0.0012)


def panel_yz(name, y0, y1, z0, z1, sx, M, root):
    xf = sx * (XO - REC)
    x0, x1 = sorted((xf, xf - sx * PT))
    return box(name, x0, x1, y0 - OVL, y1 + OVL, z0 - OVL, z1 + OVL, M["coat"], root, bev=0.0012)


def fan_panel(root, M):
    """Front upper panel with the two venturi openings (exact boolean, then a thin edge bevel)."""
    x0, x1 = -XO + F - OVL, XO - F + OVL
    z0, z1 = ZU0 - OVL, ZU1 + OVL
    yf = -(YO - REC)
    me = bpy.data.meshes.new("panel_front_upper")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, PT, z1 - z0), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("panel_front_upper", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = ((x0 + x1) / 2, yf + PT / 2, (z0 + z1) / 2)
    me.materials.append(M["coat"])
    cutters = []
    for i, fx in enumerate(FXS):
        c = std.cyl(f"_cut{i}", RV, 0.08, (fx, yf + PT / 2, FZ), rot=(PI / 2, 0, 0), verts=160, bev=0.0)
        cutters.append(c)
        b = ob.modifiers.new(f"hole{i}", "BOOLEAN")
        b.operation, b.solver, b.object = "DIFFERENCE", "EXACT", c
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    for c in cutters:
        bpy.data.objects.remove(c, do_unlink=True)
    bm = bmesh.new()
    bm.from_mesh(me)
    std.apply_metric_box_uvs(bm)
    bm.to_mesh(me)
    bm.free()
    ob.parent = root
    std.bevel(ob, 0.0012, 2, angle=35)
    return yf


# ----------------------------------------------------------------------------------------------------------- fan
def fan(root, M, name, fx, yf):
    """Guard-mounted external-rotor axial fan (~465 mm), as in the video, minus the cable: venturi ring in the panel,
    five sickle blades on the rotor, a deep conical wire guard with four struts and bolted feet, the motor in front."""
    g = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(g)
    g.parent = root
    g.location = (fx, yf, FZ)
    g.rotation_euler = (PI / 2, 0, 0)          # local +Z -> world -Y (outwards), local +Y -> world +Z (up)
    # venturi: rolled inlet lip on the panel face, short drum behind it (panel colour)
    v4.lathe(name + "_venturi", [[(RV - 0.0015, -0.11), (RV, -0.11), (RV, -0.004), (RV + 0.010, 0.0015),
                                  (RV + 0.016, 0.0015), (RV + 0.016, 0.0), (RV + 0.008, 0.0), (RV - 0.0015, -0.006)]],
             M["coat"], g, segs=160, smooth=True)
    # rotor (external-rotor motor, black) with five sickle blades riveted to it
    v4.lathe(name + "_rotor", [[(0.0, -0.060), (0.074, -0.060), (0.080, -0.054), (0.080, 0.010), (0.076, 0.016),
                                (0.0, 0.016)]], M["motor"], g, segs=64, smooth=True)
    for k in range(22):   # rotor cooling ribs
        a = 2 * PI * k / 22
        v4.rbox(f"{name}_rib", (0.004, 0.006, 0.050), (0.081 * math.cos(a), 0.081 * math.sin(a), -0.030), M["motor"], g,
                bev=0.001, seg=1, rot=(0, 0, a))
    r0, rt = 0.080, RV - 0.010
    NS, NT = 16, 9
    for b in range(5):
        bm = bmesh.new()
        grid = []
        for i in range(NS + 1):
            u = i / NS
            s_ = r0 + (rt - r0) * u
            chord = 0.085 + 0.075 * u
            f = 1.0 if u < 0.8 else math.sqrt(max(0.0, 1 - ((u - 0.8) / 0.2) ** 2))
            chord *= max(f, 0.2)
            beta = math.radians(36 - 18 * u)
            phi = 0.6 * u * u
            row = []
            for j in range(NT + 1):
                t = j / NT - 0.5
                c = t * chord
                ang = b * 2 * PI / 5 + phi + c * math.cos(beta) / s_
                zz = -0.030 + c * math.sin(beta) + 0.05 * chord * (1 - 4 * t * t)
                row.append(bm.verts.new((s_ * math.cos(ang), s_ * math.sin(ang), zz)))
            grid.append(row)
        for i in range(NS):
            for j in range(NT):
                bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        ob = v4.mesh_obj(f"{name}_blade_{b}", bm, M["blade"], g, True)
        so = ob.modifiers.new("thick", "SOLIDIFY")
        so.thickness, so.offset = 0.0025, 0
        ob.modifiers.new("sub", "SUBSURF").levels = 1
    # stator / mount boss in front of the rotor, held by the guard's centre ring
    v4.lathe(name + "_stator", [[(0.0, 0.016), (0.060, 0.016), (0.060, 0.070), (0.055, 0.078), (0.0, 0.078)]],
             M["motor"], g, segs=48, smooth=True)
    # small terminal box on the underside of the motor (no cable)
    v4.rbox(f"{name}_terminal_box", (0.052, 0.040, 0.034), (0.0, -0.078, 0.048), M["motor"], g, bev=0.003, seg=2)
    # conical wire guard: rings from the outer ring (at the panel) up to the centre ring round the motor
    def zg(r):
        return 0.090 - 0.080 * ((r - 0.075) / (RO - 0.075)) ** 1.25
    rings, r = [], 0.075
    while r < RO - 0.008:
        w_ = 0.0021
        zc = zg(r)
        rings.append([(r + w_ * math.cos(k * PI / 4), zc + w_ * math.sin(k * PI / 4)) for k in range(8)])
        r += 0.0115
    v4.lathe(name + "_guard_rings", rings, M["guard"], g, segs=128, smooth=True)
    v4.lathe(name + "_guard_outer", [[(RO - 0.003, 0.004), (RO + 0.003, 0.004), (RO + 0.003, 0.012), (RO - 0.003, 0.012)]],
             M["guard"], g, segs=128, smooth=True, bev=0.001)
    v4.lathe(name + "_guard_centre", [[(0.062, 0.086), (0.075, 0.086), (0.075, 0.096), (0.062, 0.096)]], M["guard"], g,
             segs=64, smooth=True, bev=0.001)
    for k in range(4):   # four flat struts from the centre ring to the feet, on the diagonals (as in the video)
        a = PI / 4 + k * PI / 2
        ca, sa = math.cos(a), math.sin(a)
        path = [Vector((0.072 * ca, 0.072 * sa, 0.094)), Vector((RO * ca, RO * sa, zg(RO - 0.008) + 0.004)),
                Vector(((RO + 0.022) * ca, (RO + 0.022) * sa, 0.006))]
        v4.sweep(f"{name}_strut_{k}", path, 0.0036, M["guard"], g, nseg=8)
        fx_, fy_ = (RO + 0.026) * ca, (RO + 0.026) * sa
        v4.rbox(f"{name}_foot_{k}", (0.030, 0.020, 0.004), (fx_, fy_, 0.002), M["guard"], g, bev=0.001, seg=1, rot=(0, 0, a))
        b_ = bolt(Vector((0, 0, 0)), (0, 0, 1), M, g, name=f"{name}_foot_bolt_{k}")
        b_.location = (fx_, fy_, 0.004)
        b_.rotation_euler = (0, 0, 0)
    return g


# ----------------------------------------------------------------------------------------------------------- coil
def coil(root, M, side):
    """Finned air coil in the upper band: fine horizontal fin edges (5 mm pitch) over a dark core, galvanised tube
    sheets at the ends. Back face and left side form one L-shaped coil."""
    z0, z1 = ZU0 - OVL, ZU1 + OVL
    pitch = 0.005
    zs = z0 + 0.004
    n = int((z1 - z0 - 0.008) / pitch) + 1
    if side == "back":
        yf = YO - 0.010
        box("coil_core_back", -XO + F - OVL, XO - F + OVL, yf - 0.085, yf - 0.012, z0, z1, M["coil_core"], root, bev=0.0)
        fin = box("coil_fins_back", -XO + F - OVL, XO - F + OVL, yf - 0.018, yf, zs, zs + 0.0008, M["fin"], root, bev=0.0)
        box("coil_tube_sheet_R", XO - F - 0.004, XO - F + 0.002, yf - 0.090, yf - 0.002, z0, z1, M["tube"], root, bev=0.0005)
    else:
        xf = -(XO - 0.010)
        box("coil_core_left", xf + 0.012, xf + 0.085, -YO + F - OVL, YO - F + OVL, z0, z1, M["coil_core"], root, bev=0.0)
        fin = box("coil_fins_left", xf, xf + 0.018, -YO + F - OVL, YO - F + OVL, zs, zs + 0.0008, M["fin"], root, bev=0.0)
        box("coil_tube_sheet_F", xf + 0.002, xf + 0.090, -YO + F - 0.002, -YO + F + 0.004, z0, z1, M["tube"], root, bev=0.0005)
    std.array_grid(fin, nz=n, dz=pitch)
    return fin


# ----------------------------------------------------------------------------------------------------------- water side
def socket(name, y, z, M, root, brass=False):
    """Water connection on the right panel: brass hex nipple through the panel, threaded white UPVC adaptor on it
    (open socket facing out, ready for the pipe). Local Z = world +X."""
    xf = XO - REC
    g = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(g)
    g.parent = root
    g.location = (xf, y, z)
    g.rotation_euler = (0, PI / 2, 0)
    v4.lathe(name + "_locknut", [[(0.0, 0.0), (0.033, 0.0), (0.033, 0.007), (0.0, 0.007)]], M["brass"], g, segs=6,
             smooth=False, bev=0.0008)
    z_up = 0.007
    if brass:   # longer brass male adaptor (as on the lower-front connection in the video)
        v4.lathe(name + "_brass_hex", [[(0.0, z_up), (0.031, z_up), (0.031, z_up + 0.014), (0.0, z_up + 0.014)]],
                 M["brass"], g, segs=6, smooth=False, bev=0.0008)
        v4.lathe(name + "_brass_thread", [[(0.0, z_up + 0.014), (0.0255, z_up + 0.014), (0.0255, z_up + 0.030),
                                           (0.0, z_up + 0.030)]], M["brass"], g, segs=48, smooth=True)
        z_up += 0.026
    else:
        v4.lathe(name + "_nipple", [[(0.0, z_up), (0.0255, z_up), (0.0255, z_up + 0.010), (0.0, z_up + 0.010)]],
                 M["brass"], g, segs=48, smooth=True)
        z_up += 0.006
    prof = [(0.0, z_up), (0.0345, z_up), (0.0345, z_up + 0.016), (0.0320, z_up + 0.019), (0.0320, z_up + 0.068),
            (0.0300, z_up + 0.071), (0.0255, z_up + 0.071), (0.0250, z_up + 0.030), (0.0, z_up + 0.030)]
    v4.lathe(name + "_upvc_adaptor", [prof], M["upvc"], g, segs=64, smooth=True)
    v4.lathe(name + "_upvc_grip", [[(0.0, z_up), (0.0365, z_up), (0.0365, z_up + 0.015), (0.0, z_up + 0.015)]],
             M["upvc"], g, segs=8, smooth=False, bev=0.001)
    v4.port("PORT_" + name, (xf + z_up + 0.071, y, z), root, direction=(1, 0, 0))
    return g


def right_side(root, M):
    xf = XO - REC
    panel_yz("panel_right_lower", -YO + F, YO - F, ZL0, ZL1, 1, M, root)
    panel_yz("panel_right_upper", -YO + F, YO - F, ZU0, ZU1, 1, M, root)
    yk = -YO + F + 0.040
    # service-door knob (quarter-turn) and two small brass service valves near the front edge, as in the video
    v4.lathe("door_knob", [[(0.0, 0.0), (0.016, 0.0), (0.016, 0.006), (0.013, 0.022), (0.011, 0.026), (0.0, 0.026)]],
             M["knob"], root, loc=(xf, yk, 0.640), rot=(0, PI / 2, 0), segs=40)
    for i, zv in enumerate((0.520, 0.440)):
        v4.cyl(f"service_valve_{i}_hex", 0.011, 0.010, (xf + 0.005, yk, zv), M["brass"], root, axis="X", verts=6, bev=0.0008)
        v4.cyl(f"service_valve_{i}_body", 0.0085, 0.030, (xf + 0.022, yk, zv), M["brass"], root, axis="X", verts=24, bev=0.001)
        v4.cyl(f"service_valve_{i}_cap", 0.0100, 0.013, (xf + 0.043, yk, zv), M["brass"], root, axis="X", verts=6, bev=0.0012)
        v4.cyl(f"service_valve_{i}_stem", 0.0050, 0.012, (xf + 0.022, yk, zv + 0.012), M["brass"], root, axis="Z", verts=16,
               bev=0.0008)
        v4.cyl(f"service_valve_{i}_stem_cap", 0.0068, 0.008, (xf + 0.022, yk, zv + 0.020), M["brass"], root, axis="Z",
               verts=6, bev=0.0008)
    # water connections, 2 x 2 (video: upper pair high, lower pair low, near the panel edges)
    zc = (ZL0 + ZL1) / 2
    for i, (y, z, br) in enumerate(((-0.150, zc + 0.068, False), (0.135, zc + 0.068, False),
                                    (-0.150, zc - 0.072, True), (0.135, zc - 0.072, False))):
        socket(f"water_{i + 1}", y, z, M, root, brass=br)
    # LOGO (Dev, 5 Dec): the big lockup on the right side panel, printed, upper part of the panel
    ar = 1031 / 2048
    lw = 0.355
    lg = std.image_plane("brand_lockup_side", os.path.join(TEX, "avitor_lockup_color.png"), lw, lw * ar,
                         (xf + 0.0004, 0.0, ZU0 + 0.66 * (ZU1 - ZU0)), parent=root, rot=(PI / 2, 0, PI / 2))
    _printed(lg)


def _printed(ob):
    """Printed on the powder coat: same sheen as the paint, not a glossy sticker."""
    b = ob.active_material.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Specular IOR Level"].default_value = 0.35


def front(root, M):
    yf = fan_panel(root, M)
    for i, fx in enumerate(FXS):
        fan(root, M, f"fan_{i + 1}", fx, yf)
    panel_xz("panel_front_lower_L", -XO + F, -F / 2, ZL0, ZL1, -1, M, root)
    panel_xz("panel_front_lower_R", F / 2, XO - F, ZL0, ZL1, -1, M, root)
    # the triangle mark, top-left of the fan panel, its left edge on the left fan guard's edge
    ar = 800 / 1024
    dw = 0.105
    x = FXS[0] - RO + dw / 2
    z = ZU1 - 0.070 - dw * ar / 2
    dm = std.image_plane("brand_delta_front", os.path.join(TEX, "avitor_delta_color.png"), dw, dw * ar,
                         (x, yf - 0.0004, z), parent=root, rot=(PI / 2, 0, 0))
    _printed(dm)


def back_left(root, M):
    coil(root, M, "back")
    coil(root, M, "left")
    panel_xz("panel_back_lower_L", -XO + F, -F / 2, ZL0, ZL1, 1, M, root)
    panel_xz("panel_back_lower_R", F / 2, XO - F, ZL0, ZL1, 1, M, root)
    panel_yz("panel_left_lower", -YO + F, YO - F, ZL0, ZL1, -1, M, root)


def build():
    std.reset()
    _BOLT.clear()   # the scene reset removes the shared bolt mesh
    M = mats()
    root = std.root("avitor_v5__5tr", loc=(0, 0, 0))
    root["model_TR"] = 5
    root["L_W_H_mm"] = f"{W * 1000:.0f} x {D * 1000:.0f} x {H * 1000:.0f} (56 in incl. pallet)"
    root["source"] = "Dev's factory video, 5 Dec 2026; realistic, not a 1:1 copy"
    frame(root, M)
    front(root, M)
    back_left(root, M)
    right_side(root, M)
    lo, hi = std.bbox([root])
    d = hi - lo
    print(f"BUILD avitor_v5 cabinet {W * 1000:.0f} x {D * 1000:.0f} x {H * 1000:.0f} mm; overall {d.x * 1000:.0f} x "
          f"{d.y * 1000:.0f} x {d.z * 1000:.0f} mm (fans, sockets, lid); tris {std.tri_count([root])}")
    return root


# ----------------------------------------------------------------------------------------------------------- daylight set
PAD_H = 0.10


def daylight(view, res, spp):
    """Real daylight: sky HDRI + sun, the unit on a cast concrete pad over pavers. Shaded sides stay shaded."""
    import lookdev
    sc = bpy.context.scene
    ground = std.pbr_mat("v5_ground_pavers", tex_id="concrete_pavers_02", uv_scale=0.45)
    padm = std.pbr_mat("v5_pad_concrete", tex_id="concrete_wall_006", uv_scale=1.2)
    std.rbox("ground", (40.0, 40.0, 0.04), (0, 0, -0.02), mat=ground, bev=0.0)
    std.rbox("pad", (W + 0.24, D + 0.24, PAD_H), (0, 0, PAD_H / 2), mat=padm, bev=0.012, seg=3)
    # a plastered terrace wall behind the unit, square to the camera's line, so no view runs off to a fake horizon
    wallm = std.pbr_mat("v5_wall_plaster", tex_id="painted_plaster_wall", uv_scale=2.0, target_albedo=0.58)
    yw = math.radians(VIEWS[view][0])
    dwall = 2.6
    std.rbox("terrace_wall", (9.0, 0.20, 3.2), (-dwall * math.sin(yw), dwall * math.cos(yw), 1.6), mat=wallm, bev=0.0,
             rot=(0, 0, yw))
    std.rbox("wall_coping", (9.0, 0.26, 0.06), (-dwall * math.sin(yw), dwall * math.cos(yw), 3.23), mat=padm, bev=0.004,
             rot=(0, 0, yw))
    # world: partly cloudy sky; sun from the front-right, high (lights the logo side and rakes across the front)
    w = bpy.data.worlds.new("Sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = std.load_img(os.path.join(REPO, "assets/library/polyhaven/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr"),
                             "Linear Rec.709")
    mp = nt.nodes.new("ShaderNodeMapping")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(SUN_FOR.get(view, SUN_AZ) + 180))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    nt.nodes["Background"].inputs["Strength"].default_value = 0.9
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy = 4.2
    sd.angle = math.radians(0.9)
    sd.color = (1.0, 0.955, 0.90)
    sun = bpy.data.objects.new("Sun", sd)
    sc.collection.objects.link(sun)
    az, el = math.radians(SUN_FOR.get(view, SUN_AZ)), math.radians(SUN_EL)
    to_sun = Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
    sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
    # camera: real eye height, 50 mm, verticals level (shift, no tilt)
    yaw, dist, camz, aim, lens = VIEWS[view]
    a = math.radians(yaw)
    ax, ay, az_ = aim
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    cam.location = (ax + dist * math.sin(a), ay - dist * math.cos(a), camz)
    lookdev.aim_camera(cam, (ax, ay, camz), lens_mm=lens, fstop=8.0, focus_dist=dist, shift_y=0.0, level=True)
    cam.data.dof.use_dof = False
    cam.data.shift_y = (az_ - camz) / (dist * 36.0 / lens)
    sc.camera = cam
    backend = lookdev.setup_cycles(sc, res=(res, int(res * 2 / 3) if view != "4" else res), samples=spp, adaptive=0.015)
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = float(os.environ.get("EV", "-0.6"))
    print("Device:", sc.cycles.device, backend or lookdev.enable_best_cycles_device(sc))


SUN_AZ, SUN_EL = 48.0, 42.0      # sun bearing from the front (+ = towards the right side), elevation
SUN_FOR = {"6": -48.0, "7": 155.0}   # the other corners: sun lights them the way it lights the hero
Hc = PAD_H + H / 2
# view: (yaw deg: camera bearing from the front, + = right side; distance; camera height; aim (x, y, z); lens mm)
VIEWS = {
    "1": (38.0, 4.3, 1.55, (0.08, 0.0, Hc - 0.04), 50.0),        # hero: front + logo side + water connections
    "2": (0.0, 4.2, 1.30, (0.0, 0.0, Hc - 0.04), 50.0),          # front, straight on
    "3": (215.0, 4.3, 1.55, (0.0, 0.0, Hc - 0.04), 50.0),        # rear-left: back + left coil
    "4": (68.0, 1.75, 0.70, (XO, -0.02, 0.30), 50.0),     # water connections close-up
    "5": (90.0, 3.4, 1.40, (XO, 0.0, Hc - 0.04), 50.0),          # logo side, straight on
    "6": (-38.0, 4.3, 1.55, (-0.08, 0.0, Hc - 0.04), 50.0),      # core: front-left (front + left coil)
    "7": (145.0, 4.3, 1.55, (0.0, 0.0, Hc - 0.04), 50.0),        # core: rear-right (back coil + logo side)
}
NAMES = {"1": "hero", "2": "front", "3": "rear", "4": "connections", "5": "logo_side", "6": "front_left", "7": "rear_right"}


def main():
    a = sys.argv
    if "--build-only" in a:
        out = a[a.index("--build-only") + 1]
        os.makedirs(out, exist_ok=True)
        root = build()
        std.export_glb(os.path.join(out, "avitor_v5_5tr.glb"), [root])
        print("WROTE", os.path.join(out, "avitor_v5_5tr.glb"))
        return
    i = a.index("--preview")
    frames = [f for f in a[i + 1].split(",") if f]
    out, width, spp = a[i + 2], int(a[i + 3]), int(a[i + 4])
    os.makedirs(out, exist_ok=True)
    for f in frames:
        root = build()
        if f == frames[0] and "1" in frames:
            glb = os.path.join(out, "avitor_v5_5tr.glb")
            std.export_glb(glb, [root])
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "avitor_v5_5tr.blend"), compress=True)
            print("WROTE", glb, f"{os.path.getsize(glb) / 1e6:.1f} MB")
        root.location.z = PAD_H          # stands on the concrete pad in the proofs
        daylight(f, width, spp)
        sc = bpy.context.scene
        sc.render.filepath = os.path.join(out, f"{int(f):02d}_{NAMES[f]}.png")
        bpy.ops.render.render(write_still=True)
        print("WROTE", sc.render.filepath)


if __name__ == "__main__":
    main()
