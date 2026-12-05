"""AVITOR v5, 5 TR (Jivo Smart Climtech): new body from Dev's factory video (5 Dec). bpy 5.2.2.

Size (Dev): L 48 x W 22 x H 56 in = 1219 x 559 x 1422 mm. Origin = bottom centre, metres, Z up, front (fans) faces -Y.
Dev's brief: aesthetic and clean, same warm-khaki colour, NOT a 1:1 copy, no fan wiring, no white sticker plate;
the AVITOR logo is printed on the paint, centred above the fans (where the video's sticker sits).

Body (read from the video, tidied):
  front   two axial fans side by side in the upper band, printed AVITOR lockup top centre; mid rail; two lower panels
  back    finned air coil fills the upper band (wraps round to the left side: L-shaped coil); two lower panels
  left    coil (upper), one lower panel
  right   plain service panel (upper, cam lock); lower panel with four white UPVC water sockets (2 x 2) + drain cock
  frame   corner posts, top, mid and base rails in the same khaki, dark bolt heads at the joints; flat lid

Run (Mac runner, via film/tools/mac/job.sh):  build.py --preview <frames> <out_dir> <width> <spp>
   frames: 1 hero (front + right), 2 front, 3 rear (coil + left), 4 right-side detail (sockets).
   The .glb and .blend are written to <out_dir> with frame 1.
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

# v4 helpers (fan, lathe, boxes); its main() is guarded, so importing it builds nothing
_spec = importlib.util.spec_from_file_location("avitor_v4", os.path.join(REPO, "assets/standard/avitor/build.py"))
v4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v4)
PI = math.pi
TEX = os.path.join(REPO, "assets/standard/avitor/tex")

# ----------------------------------------------------------------------------------------------------------- size
IN = 0.0254
W, D, H = 48 * IN, 22 * IN, 56 * IN          # 1.2192 x 0.5588 x 1.4224 m
XO, YO = W / 2, D / 2
F = 0.045            # frame member face (posts, rails)
BASE = 0.070         # base rail height
LID = 0.045          # lid thickness
ZM = 0.375           # mid-rail centre (video: 0.26-0.27 H)
REC = 0.006          # panels sit 6 mm behind the frame face
PT = 0.012           # panel thickness
OVL = 0.010          # panels run 10 mm behind the frame members (no see-through gaps)
RG = 0.235           # fan guard radius (video: ~0.46 m guards)
FXS = (-0.272, 0.272)
FZ = 0.850           # fan centre height
LOGO_H = 0.170       # printed lockup height, centred above the fans
LOGO_Z = 1.237

# Warm khaki: albedo #8A7444, so a .glb viewer shows a khaki close to Dev's approved lit panel (#9E8861, 4 Dec) and
# the studio proofs (EV -2.0) are exposed so the front-lit panel reads close to #9E8861.
KHAKI = "#8A7444"


def mats():
    M = v4.mats()
    P, s = std._principled, std._srgb
    M.update(
        coat=P("v5_khaki_powder_coat", s(KHAKI), rough=0.48, noise=0.05, bump=0.06),
        frame=P("v5_khaki_frame", s(KHAKI), rough=0.44, noise=0.05, bump=0.06),
        bolt=P("v5_bolt_dark", s("#2A2B2D"), rough=0.35, metal=0.6, noise=0.03),
        fin=P("v5_coil_fin", s("#40605C"), rough=0.34, metal=0.55, coat=0.2, noise=0.06),
        coil_back=P("v5_coil_core", s("#14201F"), rough=0.6, noise=0.0),
        upvc=std.M("upvc_white"), rubber=std.M("rubber"), brass=std.M("brass"),
        lock=P("v5_cam_lock", s("#18191A"), rough=0.4, noise=0.02),
    )
    return M


# ----------------------------------------------------------------------------------------------------------- parts
def box(name, x0, x1, y0, y1, z0, z1, mat, root, bev=0.002, seg=2):
    return v4.rbox(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat, root,
                   bev=bev, seg=seg)


_BOLT = {}


def bolt(loc, normal, M, root):
    """Low dome bolt head, dark, pointing along `normal`."""
    if "me" not in _BOLT:
        prof = [(0.0, 0.0032), (0.0035, 0.0029), (0.0058, 0.0018), (0.0068, 0.0006), (0.0070, 0.0), (0.0, 0.0)]
        o = v4.lathe("_bolt_tmp", [prof], None, None, segs=20, smooth=True)
        _BOLT["me"] = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        _BOLT["me"].materials.append(M["bolt"])
    ob = bpy.data.objects.new("frame_bolt", _BOLT["me"])
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = root
    ob.location = loc
    ob.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    return ob


def frame(root, M):
    zt = H - LID
    box("base_rail", -XO, XO, -YO, YO, 0.0, BASE, M["frame"], root, bev=0.004, seg=3)
    box("lid", -XO, XO, -YO, YO, zt, H, M["frame"], root, bev=0.006, seg=4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * XO, sx * (XO - F)))
            y0, y1 = sorted((sy * YO, sy * (YO - F)))
            box("corner_post", x0, x1, y0, y1, BASE - 0.001, zt + 0.001, M["frame"], root, bev=0.004, seg=3)
    z0, z1 = ZM - F / 2, ZM + F / 2
    for sy in (-1, 1):   # front / back mid rails and lower centre mullions
        y0, y1 = sorted((sy * YO, sy * (YO - F)))
        box("mid_rail", -XO + F - 0.001, XO - F + 0.001, y0, y1, z0, z1, M["frame"], root, bev=0.003, seg=3)
        box("mullion", -F / 2, F / 2, y0, y1, BASE - 0.001, z0 + 0.001, M["frame"], root, bev=0.003, seg=3)
    for sx in (-1, 1):   # side mid rails
        x0, x1 = sorted((sx * XO, sx * (XO - F)))
        box("mid_rail_side", x0, x1, -YO + F - 0.001, YO - F + 0.001, z0, z1, M["frame"], root, bev=0.003, seg=3)
    # bolt heads: one per member end, centred on the post face, on every face; a pair on each mullion
    e = 0.0005
    for z in (BASE + F / 2 - 0.012, ZM, zt - F / 2 + 0.012):
        for sx in (-1, 1):
            for sy in (-1, 1):
                bolt((sx * (XO - F / 2), sy * (YO + e), z), (0, sy, 0), M, root)
                bolt((sx * (XO + e), sy * (YO - F / 2), z), (sx, 0, 0), M, root)
    for sy in (-1, 1):
        for z in (BASE + 0.022, z0 - 0.022):
            bolt((0.0, sy * (YO + e), z), (0, sy, 0), M, root)


def panel_xz(name, x0, x1, z0, z1, sy, M, root):
    """Panel on the front (sy=-1) or back (sy=+1) between frame members, recessed REC."""
    yf = sy * (YO - REC)
    y0, y1 = sorted((yf, yf - sy * PT))
    return box(name, x0 - OVL, x1 + OVL, y0, y1, z0 - OVL, z1 + OVL, M["coat"], root, bev=0.0025, seg=2)


def panel_yz(name, y0, y1, z0, z1, sx, M, root):
    xf = sx * (XO - REC)
    x0, x1 = sorted((xf, xf - sx * PT))
    return box(name, x0, x1, y0 - OVL, y1 + OVL, z0 - OVL, z1 + OVL, M["coat"], root, bev=0.0025, seg=2)


def fan_panel(root, M):
    """Front upper panel with two round fan openings (exact boolean, then a soft edge bevel)."""
    x0, x1 = -XO + F - OVL, XO - F + OVL
    z0, z1 = ZM + F / 2 - OVL, H - LID + OVL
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
        c = std.cyl(f"_cut{i}", RG - 0.006, 0.08, (fx, yf + PT / 2, FZ), rot=(PI / 2, 0, 0), verts=128, bev=0.0)
        cutters.append(c)
        b = ob.modifiers.new(f"hole{i}", "BOOLEAN")
        b.operation = "DIFFERENCE"
        b.solver = "EXACT"
        b.object = c
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    for c in cutters:
        bpy.data.objects.remove(c, do_unlink=True)
    for p in me.polygons:
        p.use_smooth = False
    # parent after applying, keeping the world placement
    ob.parent = root
    std.bevel(ob, 0.0025, 2, angle=35)
    return ob, yf


def coil(root, M, side):
    """Finned air coil, recessed in the upper band: horizontal fin lines over a dark core (back or left side)."""
    z0, z1 = ZM + F / 2 - OVL, H - LID + OVL
    pitch = 0.010
    zs = z0 + 0.006
    n = int((z1 - z0 - 0.012) / pitch) + 1
    if side == "back":
        yf = YO - 0.010   # fin face, 10 mm behind the frame face
        box("coil_core_back", -XO + F - OVL, XO - F + OVL, yf - 0.080, yf - 0.016, z0, z1, M["coil_back"], root, bev=0.0)
        fin = box("coil_fins_back", -XO + F - OVL, XO - F + OVL, yf - 0.020, yf, zs, zs + 0.0016, M["fin"], root, bev=0.0004, seg=1)
    else:
        xf = -(XO - 0.010)
        box("coil_core_left", xf + 0.016, xf + 0.080, -YO + F - OVL, YO - F + OVL, z0, z1, M["coil_back"], root, bev=0.0)
        fin = box("coil_fins_left", xf, xf + 0.020, -YO + F - OVL, YO - F + OVL, zs, zs + 0.0016, M["fin"], root, bev=0.0004, seg=1)
    std.array_grid(fin, nz=n, dz=pitch)
    return fin


def upvc_socket(name, y, z, M, root):
    """White UPVC water socket through the right panel (local Z = +X), on a black rubber grommet."""
    xf = XO - REC
    g = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(g)
    g.parent = root
    g.location = (xf, y, z)
    g.rotation_euler = (0, PI / 2, 0)   # local +Z -> world +X
    v4.lathe(name + "_grommet", [[(0.0168, -0.002), (0.0290, -0.002), (0.0290, 0.0030), (0.0260, 0.0052), (0.0168, 0.0052)]],
             M["rubber"], g, segs=48, smooth=True)
    prof = [(0.0, -0.02), (0.0167, -0.02), (0.0167, 0.030), (0.0212, 0.0325), (0.0216, 0.040), (0.0216, 0.082),
            (0.0206, 0.085), (0.0174, 0.085), (0.0172, 0.060), (0.0, 0.060)]
    v4.lathe(name + "_body", [prof], M["upvc"], g, segs=64, smooth=True)
    v4.port("PORT_" + name, (xf + 0.085, y, z), root, direction=(1, 0, 0))
    return g


def right_side(root, M):
    sx = 1
    zl0, zl1 = BASE, ZM - F / 2
    zu0, zu1 = ZM + F / 2, H - LID
    y0, y1 = -YO + F, YO - F
    panel_yz("panel_right_lower", y0, y1, zl0, zl1, sx, M, root)
    panel_yz("panel_right_upper", y0, y1, zu0, zu1, sx, M, root)
    xf = XO - REC
    # service-door cam lock near the front edge (no wiring, no loose fittings)
    v4.lathe("cam_lock", [[(0.0, 0.0), (0.017, 0.0), (0.017, 0.004), (0.014, 0.0075), (0.0, 0.0075)]], M["lock"], root,
             loc=(xf, -YO + F + 0.050, (zu0 + zu1) / 2 - 0.08), rot=(0, PI / 2, 0), segs=40)
    v4.rbox("cam_lock_slot", (0.002, 0.016, 0.0035), (xf + 0.0076, -YO + F + 0.050, (zu0 + zu1) / 2 - 0.08), M["bolt"], root,
            bev=0.0005, seg=1)
    # four water sockets, 2 x 2, centred in the lower panel
    zc = (zl0 + zl1) / 2
    for i, (y, z) in enumerate(((-0.105, zc + 0.062), (0.105, zc + 0.062), (-0.105, zc - 0.062), (0.105, zc - 0.062))):
        upvc_socket(f"water_{i + 1}", y, z, M, root)
    # small brass drain cock near the back, low
    dy, dz = 0.205, zl0 + 0.045
    v4.cyl("drain_cock_body", 0.009, 0.040, (xf + 0.020, dy, dz), M["brass"], root, axis="X", verts=24, bev=0.0015)
    v4.cyl("drain_cock_hex", 0.0125, 0.010, (xf + 0.005, dy, dz), M["brass"], root, axis="X", verts=6, bev=0.001)
    v4.rbox("drain_cock_lever", (0.008, 0.034, 0.006), (xf + 0.030, dy - 0.012, dz + 0.012), M["lock"], root, bev=0.002)
    v4.port("PORT_drain_1", (xf + 0.040, dy, dz), root, direction=(1, 0, 0))


def front(root, M):
    _, yf = fan_panel(root, M)
    for i, fx in enumerate(FXS):
        g = v4.fan_assembly(root, M, yf, fx, FZ, RG)
        g.name = f"fan_{i + 1}"
    # two lower panels either side of the mullion
    zl0, zl1 = BASE, ZM - F / 2
    panel_xz("panel_front_lower_L", -XO + F, -F / 2, zl0, zl1, -1, M, root)
    panel_xz("panel_front_lower_R", F / 2, XO - F, zl0, zl1, -1, M, root)
    # PRINTED AVITOR lockup (delta over the wordmark, SMART HYDRONIC SYSTEM), matte, straight on the paint, centred
    # on the unit's centreline above the fans. No sticker plate (Dev, 5 Dec).
    ar = 1031 / 2048
    lw = LOGO_H / ar
    lg = std.image_plane("brand_lockup_front", os.path.join(TEX, "avitor_lockup_color.png"), lw, LOGO_H,
                         (0.0, yf - 0.0004, LOGO_Z), parent=root, rot=(PI / 2, 0, 0))
    _matte(lg)


def _matte(ob):
    m = ob.active_material
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.15


def back_left(root, M):
    zl0, zl1 = BASE, ZM - F / 2
    coil(root, M, "back")
    coil(root, M, "left")
    panel_xz("panel_back_lower_L", -XO + F, -F / 2, zl0, zl1, 1, M, root)
    panel_xz("panel_back_lower_R", F / 2, XO - F, zl0, zl1, 1, M, root)
    panel_yz("panel_left_lower", -YO + F, YO - F, zl0, zl1, -1, M, root)


def build():
    std.reset()
    _BOLT.clear()   # the scene reset removes the shared bolt mesh
    M = mats()
    root = std.root("avitor_v5__5tr", loc=(0, 0, 0))
    root["model_TR"] = 5
    root["L_W_H_mm"] = f"{W * 1000:.0f} x {D * 1000:.0f} x {H * 1000:.0f}"
    root["source"] = "Dev's factory video, 5 Dec 2026; aesthetic, not a 1:1 copy"
    frame(root, M)
    front(root, M)
    back_left(root, M)
    right_side(root, M)
    lo, hi = std.bbox([root])
    d = hi - lo
    print(f"BUILD avitor_v5 bbox {d.x * 1000:.0f} x {d.y * 1000:.0f} x {d.z * 1000:.0f} mm (incl. fan guards and sockets), "
          f"tris {std.tri_count([root])}")
    return root


# ----------------------------------------------------------------------------------------------------------- studio
def studio(view, res, spp):
    import lookdev
    sc = bpy.context.scene
    C = sc.collection
    # seamless light-grey cyclorama
    verts, faces = [], []
    R, W2, back, depth = 1.2, 8.0, 5.0, 6.0
    prof = [(-depth, 0.0)]
    for k in range(13):
        a = math.radians(90.0 * k / 12)
        prof.append((back - R + R * math.sin(a), R - R * math.cos(a)))
    prof.append((back, 6.0))
    for i, (y, z) in enumerate(prof):
        verts += [(-W2, y, z), (W2, y, z)]
        if i:
            b = 2 * (i - 1)
            faces.append((b, b + 1, b + 3, b + 2))
    me = bpy.data.meshes.new("Cyc")
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    cyc = bpy.data.objects.new("Cyc", me)
    C.objects.link(cyc)
    cyc.data.materials.append(std._principled("cyc_grey", (0.80, 0.805, 0.815), rough=0.55, noise=0.0, unclamped=True))
    yaw, dist, camz, aimz = VIEWS[view]
    cx = 0.45 if view == "4" else 0.0   # the socket close-up looks at the right side, not the body centre
    cyc.rotation_euler = (0, 0, math.radians(-yaw))
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.5, 0.5, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25

    def rot(x, y, deg):
        a = math.radians(deg)
        return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))

    tgt = Vector((0, 0, H * 0.5))
    for nm, (x, y, z), e, s in (("Key", (-2.6, -2.4, 2.9), 900.0, 2.2), ("Fill", (2.9, -1.6, 1.6), 260.0, 2.6),
                                ("Rim", (1.2, 2.8, 2.8), 520.0, 1.6), ("Top", (0.0, 0.0, 3.6), 180.0, 2.0)):
        rx, ry = rot(x, y, -yaw)
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.shape, ld.size, ld.size_y = e, "RECTANGLE", s, s * 0.7
        o = bpy.data.objects.new(nm, ld)
        o.location = (cx + rx, ry, z)
        o.rotation_euler = (tgt - o.location).to_track_quat("-Z", "Y").to_euler()
        C.objects.link(o)
    cd = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cd)
    C.objects.link(cam)
    dx, dy = rot(0.0, -dist, -yaw)
    cam.location = (cx + dx, dy, camz)
    lookdev.aim_camera(cam, (cx, 0, camz), lens_mm=70.0, fstop=11.0, focus_dist=dist, shift_y=0.0, level=True)
    cd.dof.use_dof = False
    cd.shift_y = (aimz - camz) / (dist * 36.0 / 70.0)
    sc.camera = cam
    backend = lookdev.setup_cycles(sc, res=(res, res), samples=spp, adaptive=0.02, exposure=0.0) or ""
    try:
        sc.view_settings.look = "AgX - Medium Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = float(os.environ.get("EV", "-2.0"))
    print("Device:", sc.cycles.device, lookdev.enable_best_cycles_device(sc) if not backend else backend)
    return cam


# view: (yaw deg, distance, camera height, aim height)
VIEWS = {
    "1": (-32.0, 5.0, 1.05, H * 0.5),     # hero: front + right side (sockets)
    "2": (0.0, 5.0, H * 0.55, H * 0.5),  # front, straight on
    "3": (145.0, 5.0, 1.15, H * 0.5),    # rear-left: back and left coil
    "4": (-72.0, 2.3, 0.50, 0.33),        # right side, lower: water sockets
}
NAMES = {"1": "hero", "2": "front", "3": "rear", "4": "sockets"}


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
        studio(f, width, spp)
        sc = bpy.context.scene
        sc.render.filepath = os.path.join(out, f"{int(f):02d}_{NAMES[f]}.png")
        bpy.ops.render.render(write_still=True)
        print("WROTE", sc.render.filepath)


if __name__ == "__main__":
    main()
