"""AVITOR Standard Kit: pipe_kit (insulated CHW / HW pipe modules, fittings, valve, supports, hose, UPVC drain).
Run: cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/pipe_kit/build.py
Each module is its own root STD_pipe_kit__<module> (origin and ports in SPEC.md). STD_pipe_kit__demo_runs shows
style.bent_pipe in use (S-offset, 90-degree drop to a cassette) and is a demo, not a module.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import std  # noqa: E402
import style  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONT_CANDIDATES = [
    os.path.join(REPO, "print", "stickers_v2", "fonts", "Inter-700.ttf"),
    os.path.join(REPO, "film", "brand", "fonts", "Figtree-600.ttf"),
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "/System/Library/Fonts/SFNS.ttf",
]
FONT = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)

m = std.M
X90, Y90 = (math.pi / 2, 0, 0), (0, math.pi / 2, 0)       # std.cyl rotations: along Y, along X
SHORT = {"cold": "chw", "hot": "hw"}


# ---------------------------------------------------------------- printed label tiles (texture, 1 m of pipe)
def make_labels():
    os.makedirs(style.TEX, exist_ok=True)
    for kind, txt in (("cold", "CHW"), ("hot", "HW")):
        for flow in "SR":
            std.reset()
            sc = bpy.context.scene
            C = 2 * math.pi * style.R_JACKET[kind]
            W = 4096
            sc.render.engine = "CYCLES"
            sc.cycles.device = "CPU"
            sc.cycles.samples = 24
            sc.cycles.use_denoising = False
            sc.render.resolution_x, sc.render.resolution_y = W, int(round(W * C))
            sc.render.resolution_percentage = 100
            sc.view_settings.view_transform = "Standard"
            sc.render.image_settings.file_format = "PNG"
            sc.render.image_settings.color_mode = "RGB"
            w = bpy.data.worlds.new("w")
            sc.world = w
            bg = w.node_tree.nodes["Background"]
            bg.inputs["Color"].default_value = (*std.LIB[style.JACKET_KEY[kind]]["base"], 1)
            bg.inputs["Strength"].default_value = 1.0
            cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = 1.0
            cam.location = (0, 0, 1)
            sc.collection.objects.link(cam)
            sc.camera = cam
            ink = bpy.data.materials.new("ink")
            nt = ink.node_tree
            for n in list(nt.nodes):
                if n.type != "OUTPUT_MATERIAL":
                    nt.nodes.remove(n)
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (0.86, 0.86, 0.84, 1)
            nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])

            def put(ob, loc, scale):
                ob.location = loc
                ob.scale = scale
                ob.data.materials.append(ink)
                sc.collection.objects.link(ob)

            def text(body, x, y, sx, sy):
                cu = bpy.data.curves.new("t", "FONT")
                cu.body = body
                cu.size = 0.046
                cu.align_x, cu.align_y = "CENTER", "CENTER"
                cu.font = bpy.data.fonts.load(FONT, check_existing=True)
                put(bpy.data.objects.new("t", cu), (x, y, 0), (sx, sy, 1))

            def arrow(x, y, s):        # points +x (s=1) or -x (s=-1); 85 mm long
                outline = [(-0.045, -0.007), (0.012, -0.007), (0.012, -0.018), (0.045, 0.0), (0.012, 0.018),
                           (0.012, 0.007), (-0.045, 0.007)]
                bm = bmesh.new()
                bm.faces.new([bm.verts.new((px, py, 0)) for px, py in outline])
                me = bpy.data.meshes.new("a")
                bm.to_mesh(me)
                bm.free()
                put(bpy.data.objects.new("a", me), (x, y, 0), (s, 1, 1))

            def band(x, wdt):
                bm = bmesh.new()
                bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
                bmesh.ops.scale(bm, vec=(wdt, C * 1.2, 1), verts=bm.verts)
                me = bpy.data.meshes.new("b")
                bm.to_mesh(me)
                bm.free()
                put(bpy.data.objects.new("b", me), (x, 0, 0), (1, 1, 1))

            s = 1 if flow == "S" else -1
            label = f"{txt} {flow}"
            # V = 0 is the -Y side of a pipe running +X (mep / style frames); the UV is mirrored seen from outside,
            # so the copy at V=0 is flipped in V and the copy at V=0.5 is flipped in U: both read upright.
            for y, sx, sy in ((-C / 2, 1, -1), (C / 2, 1, -1), (0.0, -1, 1)):
                text(label, 0, y, sx, sy)
                for x in (-0.155, 0.155):
                    arrow(x, y, s)
            for y in (-C / 4, C / 4):
                for x in (-0.11, 0.0, 0.11):
                    arrow(x, y, s)
            for x in (-0.235, 0.235):
                band(x, 0.014)
            sc.render.filepath = os.path.join(style.TEX, f"label_{kind}_{flow}.png")
            bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- small geometry helpers
def flat_bar(name, pts, nrms, w, t, mat, parent, xc=0.0, bev=0.0008):
    """Bent flat bar in the YZ plane: centre line pts [(y, z)], outward normals nrms, width w along X, thickness t."""
    bm = bmesh.new()
    quads = []
    for (y, z), (ny, nz) in zip(pts, nrms):
        quads.append([bm.verts.new((xc + sx * w / 2, y + ny * o, z + nz * o)) for sx, o in
                      ((-1, 0), (1, 0), (1, t), (-1, t))])
    for a, b in zip(quads[:-1], quads[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(quads[0])
    bm.faces.new(quads[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = std._mesh_obj(name, bm, mat, parent)
    std.bevel(ob, bev, 2, angle=30)
    return ob


def arc(r, a0, a1, n):
    pts = [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    nrm = [(math.cos(a0 + (a1 - a0) * i / n), math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    return pts, nrm


def hexnut(name, r, h, loc, mat, parent, rot=(0, 0, 0)):
    return std.cyl(name, r, h, loc, mat, parent, rot=rot, verts=6, bev=0.0007, seg=1)


def rod_material():
    name = "PK_threaded_rod"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    d = dict(std.LIB["galvanized"])
    d["bump"] = 0.0
    mt = std._principled(name, **d)
    nt = mt.node_tree
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 210.0      # ~1.5 mm pitch (M10)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.7
    bp.inputs["Distance"].default_value = 0.0005
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return mt


def concrete():
    return std._principled("PK_concrete", std._srgb("#9A9893"), rough=0.85, noise=0.1, bump=0.3)


def ceiling_plate(name, top, parent):
    """Rod hanger ceiling flange under the slab: plate, threaded boss, two anchor bolt heads."""
    x, y, z = top
    std.rbox(name, (0.07, 0.07, 0.006), (x, y, z - 0.003), m("galvanized"), parent, bev=0.0012)
    std.cyl(name + "_boss", 0.011, 0.022, (x, y, z - 0.017), m("galvanized"), parent, bev=0.001)
    for dx in (-0.024, 0.024):
        hexnut(name + "_anchor", 0.0075, 0.005, (x + dx, y, z - 0.0085), m("galvanized"), parent)


def rod(name, z0, z1, x, y, parent):
    return std.cyl(name, 0.005, z1 - z0, (x, y, (z0 + z1) / 2), rod_material(), parent, verts=16, bev=0)


# ---------------------------------------------------------------- modules
def straight(kind, flow):
    root = std.root(f"pipe_kit__{SHORT[kind]}_straight_{flow.lower()}")
    style.bent_pipe("pipe", [(-0.5, 0, 0), (0.5, 0, 0)], kind, flow, parent=root)
    r = style.R_JACKET[kind]
    # cladding lap of the next sheet at +X and the longitudinal lap seam (upper back, sheds water)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("flow")
    style.collar_bm(bm, uvl, Vector((0.5 - 0.035, 0, 0)), Vector((1, 0, 0)), Vector((0, -1, 0)), r, 0,
                    width=0.035, t=0.0009)
    style.new_obj("lap_joint", bm, [style.jacket_material(kind)], root, bevel=0)
    pts, nr = arc(r - 0.0003, math.radians(38), math.radians(44), 3)
    flat_bar("lap_seam", pts, nr, 0.93, 0.0009, style.jacket_material(kind), root, xc=-0.0175, bev=0.0003)
    style.port(f"PORT_{SHORT[kind]}_{'supply' if flow == 'S' else 'return'}_0", (-0.5, 0, 0), (-1, 0, 0), root)
    style.port(f"PORT_{SHORT[kind]}_{'supply' if flow == 'S' else 'return'}_1", (0.5, 0, 0), (1, 0, 0), root)
    return root


def elbow(kind):
    root = std.root(f"pipe_kit__{SHORT[kind]}_elbow90")
    style.bent_pipe("elbow", [(-0.2, 0, 0), (0, 0, 0), (0, 0, -0.2)], kind, None, parent=root)
    style.port(f"PORT_{SHORT[kind]}_supply_0", (-0.2, 0, 0), (-1, 0, 0), root)
    style.port(f"PORT_{SHORT[kind]}_supply_1", (0, 0, -0.2), (0, 0, -1), root)
    return root


def tee(kind):
    root = std.root(f"pipe_kit__{SHORT[kind]}_tee")
    r = style.R_JACKET[kind]
    style.bent_pipe("tee_run", [(-0.2, 0, 0), (0.2, 0, 0)], kind, None, parent=root)
    style.bent_pipe("tee_branch", [(0, 0, 0), (0, 0, -0.2)], kind, None, parent=root, ends=(False, True))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("flow")
    style.collar_bm(bm, uvl, Vector((0, 0, -r - 0.004)), Vector((0, 0, -1)), Vector((1, 0, 0)), r, 0)
    style.new_obj("branch_collar", bm, [style.jacket_material(kind)], root, bevel=0)
    for i, (p, d) in enumerate((((-0.2, 0, 0), (-1, 0, 0)), ((0.2, 0, 0), (1, 0, 0)), ((0, 0, -0.2), (0, 0, -1)))):
        style.port(f"PORT_{SHORT[kind]}_supply_{i}", p, d, root)
    return root


def valve(kind):
    """1" full-bore brass ball valve between two jacketed stubs; cladding end caps; lever open (along the pipe)."""
    root = std.root(f"pipe_kit__{SHORT[kind]}_ball_valve")
    r, rc = style.R_JACKET[kind], style.R_CORE[kind]
    brass, core = m("brass"), style.core_material(kind)
    grip = m("label_blue" if kind == "cold" else "label_red", rough=0.3, coat=0.4)
    for sgn in (-1, 1):
        a, b = (sgn * 0.2, 0, 0), (sgn * 0.1, 0, 0)
        style.bent_pipe(f"stub{'LR'[sgn > 0]}", [a, b], kind, None, parent=root, ends=(True, False))
        # cladding end cap: cone from the jacket down onto the pipe
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.new("flow")
        d = Vector((-sgn, 0, 0))
        rings = [style._ring(bm, Vector(b) + d * x, Vector((0, -1, 0)), d.cross(Vector((0, -1, 0))), rr, style.NSEG)
                 for x, rr in ((0.0, r + 0.0006), (0.003, r + 0.0006), (0.016, rc + 0.0025), (0.018, rc + 0.0006))]
        for i in range(3):
            style._bridge(bm, rings[i], rings[i + 1], uvl, 0, 0, 0, True)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        style.new_obj(f"end_cap{'LR'[sgn > 0]}", bm, [style.jacket_material(kind)], root, bevel=0)
        std.cyl(f"pipe{'LR'[sgn > 0]}", rc, 0.04, (sgn * 0.09, 0, 0), core, root, rot=Y90, bev=0.0005)
        std.cyl(f"adaptor{'LR'[sgn > 0]}", rc + 0.0045, 0.03, (sgn * 0.0605, 0, 0), core, root, rot=Y90, bev=0.0012)
        hexnut(f"valve_end{'LR'[sgn > 0]}", 0.0237, 0.016, (sgn * 0.038, 0, 0), brass, root, rot=Y90)
    std.cyl("valve_body", 0.0215, 0.06, (0, 0, 0), brass, root, rot=Y90, bev=0.002)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.027)
    bmesh.ops.scale(bm, vec=(0.85, 1, 1), verts=bm.verts)
    ob = std._mesh_obj("valve_ball_housing", bm, brass, root, smooth=True)
    hexnut("body_nut", 0.0262, 0.012, (0.024, 0, 0), brass, root, rot=Y90)
    std.cyl("neck", 0.0105, 0.016, (0, 0, 0.031), brass, root, bev=0.001)
    hexnut("packing_nut", 0.0105, 0.007, (0, 0, 0.0425), brass, root)
    std.cyl("stem", 0.0042, 0.012, (0, 0, 0.049), m("steel_brushed"), root, verts=16, bev=0.0005)
    std.rbox("lever", (0.075, 0.017, 0.0035), (0.022, 0, 0.0505), m("galvanized"), root, bev=0.001)
    std.rbox("lever_grip", (0.085, 0.022, 0.009), (0.088, 0, 0.0515), grip, root, bev=0.0035, seg=3)
    hexnut("lever_nut", 0.0068, 0.005, (0, 0, 0.0548), m("steel_brushed"), root)
    std.cyl("flow_mark", 0.0035, 0.002, (0, -0.0262, 0.0), brass, root, rot=X90, bev=0.0005)
    for i, (x, d) in enumerate(((-0.2, -1), (0.2, 1))):
        style.port(f"PORT_{SHORT[kind]}_supply_{i}", (x, 0, 0), (d, 0, 0), root)
    return root


def clevis_hanger(kind, drop=0.35, name=None):
    """Adjustable clevis with a galvanised insulation shield, M10 rod, ceiling flange. Origin: pipe axis."""
    root = std.root(name or f"pipe_kit__{SHORT[kind]}_clevis_hanger")
    rj, sh, t = style.R_JACKET[kind], 0.0012, 0.003
    R = rj + sh + 0.0002
    hb = rj + 0.03                         # cross-bolt height
    galv = m("galvanized")
    # shield: 180 degree saddle under the insulation, 250 mm long
    pts, nr = arc(rj + 0.0001, math.radians(175), math.radians(365), 24)
    flat_bar("shield", pts, nr, 0.25, sh, galv, root, bev=0.0004)
    # lower strap: U round the shield, legs up to the bolt
    p1, n1 = arc(R, math.pi, 2 * math.pi, 24)
    pts = [(-R, hb + 0.012)] + p1 + [(R, hb + 0.012)]
    nrm = [(-1, 0)] + n1 + [(1, 0)]
    flat_bar("clevis_strap", pts, nrm, 0.025, t, galv, root)
    # upper yoke (inverted U) outside the strap, rod boss on top
    yo = R + t
    ytop = hb + 0.032
    for s in (-1, 1):
        std.rbox("yoke_leg", (0.022, t, ytop - hb + 0.012), (0, s * (yo + t / 2), (ytop + hb - 0.012) / 2), galv,
                 root, bev=0.0008)
    std.rbox("yoke_bridge", (0.022, 2 * yo + 2 * t, t), (0, 0, ytop + t / 2), galv, root, bev=0.0008)
    std.cyl("yoke_boss", 0.009, 0.01, (0, 0, ytop + t + 0.005), galv, root, bev=0.0008)
    L = 2 * (yo + t) + 0.022
    std.cyl("cross_bolt", 0.005, L, (0, 0.002, hb), galv, root, rot=X90, verts=16, bev=0.0005)
    hexnut("bolt_head", 0.0092, 0.006, (0, -(yo + t + 0.003), hb), galv, root, rot=X90)
    hexnut("bolt_nut", 0.0092, 0.008, (0, yo + t + 0.004, hb), galv, root, rot=X90)
    z0 = ytop + t + 0.01
    hexnut("lock_nut", 0.0092, 0.008, (0, 0, z0 + 0.004), galv, root)
    rod("rod", z0, drop - 0.028, 0, 0, root)
    ceiling_plate("ceiling_plate", (0, 0, drop), root)
    return root


def pipe_clamp(name, kind, y, z_axis, z_lip, root):
    """Two-piece band clamp with rubber insert, side ears and screws, boss + stud into a channel nut."""
    rj = style.R_JACKET[kind]
    galv, rub = m("galvanized"), m("rubber")
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("flow")
    c = Vector((-0.017, y, z_axis))
    style.collar_bm(bm, uvl, c, Vector((1, 0, 0)), Vector((0, -1, 0)), rj - 0.0005, 0, width=0.034, t=0.0035)
    style.new_obj(name + "_rubber", bm, [rub], root, bevel=0)
    rb = rj + 0.003
    pts, nr = arc(rb, 0, 2 * math.pi, 40)
    pts = [(py + y, pz + z_axis) for py, pz in pts]
    flat_bar(name + "_band", pts, nr, 0.025, 0.002, galv, root, bev=0.0005)
    for s in (-1, 1):
        for dz in (0.0025, -0.0025):
            std.rbox(name + "_ear", (0.025, 0.018, 0.002), (0, y + s * (rb + 0.009), z_axis + dz), galv, root,
                     bev=0.0005)
        std.cyl(name + "_screw", 0.0028, 0.016, (0, y + s * (rb + 0.011), z_axis), m("steel_brushed"), root,
                verts=12, bev=0.0004)
        hexnut(name + "_screw_head", 0.0055, 0.004, (0, y + s * (rb + 0.011), z_axis + 0.0065), m("steel_brushed"),
               root)
    zb = z_axis - rb - 0.002
    std.cyl(name + "_boss", 0.0085, 0.012, (0, y, zb - 0.006), galv, root, bev=0.0008)
    std.cyl(name + "_stud", 0.004, zb - 0.012 - z_lip, (0, y, (zb - 0.012 + z_lip) / 2), rod_material(), root,
            verts=12, bev=0)
    hexnut(name + "_nut", 0.0075, 0.006, (0, y, z_lip + 0.003), galv, root)


def strut_channel(name, y0, y1, z_top, root, x=0.0):
    """41.3 x 41.3 x 2.5 mm slotted strut channel, open side up, along Y."""
    galv, L, W, t = m("galvanized"), y1 - y0, 0.0413, 0.0025
    yc = (y0 + y1) / 2
    zb = z_top - W
    std.rbox(name + "_web", (W, L, t), (x, yc, zb + t / 2), galv, root, bev=0.0008)
    for s in (-1, 1):
        std.rbox(name + "_wall", (t, L, W), (x + s * (W - t) / 2, yc, zb + W / 2), galv, root, bev=0.0008)
        std.rbox(name + "_lip", (0.009, L, t), (x + s * (W / 2 - 0.0045), yc, z_top - t / 2), galv, root, bev=0.0008)
        std.rbox(name + "_lip_return", (t, L, 0.008), (x + s * (W / 2 - 0.009 + t / 2), yc, z_top - 0.004), galv,
                 root, bev=0.0006)
    # slots on the web (dark recesses read as the punched slots)
    for k in range(int(L / 0.05)):
        yy = y0 + 0.025 + k * 0.05
        std.rbox(name + "_slot", (0.009, 0.028, 0.0006), (x, yy, zb - 0.00005), m("black_plastic"), root, bev=0.0003)


def trapeze(kind, drop=0.35, spacing=style.PAIR_SPACING, name=None):
    """Two-pipe trapeze: strut channel under a supply/return pair, two M10 rods to the slab. Origin: midway
    between the pipe axes; the pipes run along X at y = +-spacing/2."""
    root = std.root(name or f"pipe_kit__{SHORT[kind]}_trapeze_2pipe")
    rj = style.R_JACKET[kind]
    z_lip = -(rj + 0.003 + 0.002 + 0.03)
    half = spacing / 2 + 0.125
    strut_channel("channel", -half, half, z_lip, root)
    galv = m("galvanized")
    for s in (-1, 1):
        y = s * (half - 0.03)
        zb = z_lip - 0.0413
        std.rbox("washer", (0.04, 0.04, 0.004), (0, y, zb - 0.002), galv, root, bev=0.0008)
        hexnut("nut_below", 0.0092, 0.008, (0, y, zb - 0.008), galv, root)
        hexnut("nut_above", 0.0092, 0.008, (0, y, z_lip + 0.004), galv, root)
        rod("rod", zb - 0.016, drop - 0.028, 0, y, root)
        ceiling_plate("ceiling_plate", (0, y, drop), root)
        pipe_clamp(f"clamp{'AB'[s > 0]}", kind, s * spacing / 2, 0.0, z_lip, root)
    return root


def bezier(p0, p1, p2, p3, n):
    out = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t)
        out.append(p0 * a ** 3 + p1 * 3 * a * a * t + p2 * 3 * a * t * t + p3 * t ** 3)
    return out


def flex_hose():
    """3/4" stainless braided hose, 0.5 m, swivel female nut at the pipe end, male nipple at the cassette end."""
    root = std.root("pipe_kit__flex_hose")
    rh = style.R["hose"]
    p0, p3 = Vector((0.045, 0, 0)), Vector((0.33, 0, -0.17))
    path = bezier(p0, p0 + Vector((0.14, 0, 0)), p3 - Vector((0.14, 0, 0)), p3, 48)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("flow")
    style.tube_bm(bm, uvl, path, rh, 0, 32)
    style.new_obj("hose_braid", bm, [style.braid_material()], root)
    ss, ch = m("stainless"), m("chrome")
    hexnut("swivel_nut", 0.0175, 0.016, (0.008, 0, 0), ch, root, rot=Y90)
    std.cyl("neck_in", 0.011, 0.008, (0.019, 0, 0), ss, root, rot=Y90, bev=0.0006)
    std.cyl("ferrule_in", 0.0145, 0.03, (0.037, 0, 0), ss, root, rot=Y90, bev=0.0012)
    std.cyl("ferrule_out", 0.0145, 0.03, (p3.x - 0.008 + 0.015, 0, p3.z), ss, root, rot=Y90, bev=0.0012)
    hexnut("male_hex", 0.016, 0.012, (p3.x + 0.028, 0, p3.z), ch, root, rot=Y90)
    std.cyl("male_thread", 0.0118, 0.014, (p3.x + 0.041, 0, p3.z), rod_material(), root, rot=Y90, verts=24, bev=0.0006)
    style.port("PORT_chw_supply_0", (0, 0, 0), (-1, 0, 0), root)
    style.port("PORT_chw_supply_1", (p3.x + 0.048, 0, p3.z), (1, 0, 0), root)
    return root


def drain_straight():
    root = std.root("pipe_kit__drain_straight")
    style.bent_pipe("drain", [(-0.5, 0, 0), (0.5, 0, 0)], "drain", parent=root, collars=False)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("flow")
    style.collar_bm(bm, uvl, Vector((0.5 - 0.04, 0, 0)), Vector((1, 0, 0)), Vector((0, -1, 0)), style.R["drain"], 0,
                    width=0.04, t=0.0032)
    style.new_obj("socket", bm, [m("upvc_grey")], root, bevel=0)
    style.port("PORT_drain_0", (-0.5, 0, 0), (-1, 0, 0), root)
    style.port("PORT_drain_1", (0.5, 0, 0), (1, 0, 0), root)
    return root


def drain_elbow():
    root = std.root("pipe_kit__drain_elbow90")
    style.bent_pipe("drain_bend", [(-0.11, 0, 0), (0, 0, 0), (0, 0, -0.11)], "drain", parent=root)
    style.port("PORT_drain_0", (-0.11, 0, 0), (-1, 0, 0), root)
    style.port("PORT_drain_1", (0, 0, -0.11), (0, 0, -1), root)
    return root


# ---------------------------------------------------------------- demo: bent runs as a film would use them
def demo_runs():
    root = std.root("pipe_kit__demo_runs")
    zc = 0.66                      # pipe axis height above the cassette stand-in
    # 90-degree drop of a CHW pair into a ceiling cassette (stand-in body: 0.57 x 0.57 compact cassette top)
    std.rbox("cassette_standin", (0.57, 0.57, 0.20), (1.05, 0.30, 0.10), m("white_abs"), root, bev=0.006)
    for y, flow in ((0.225, "S"), (0.375, "R")):
        style.bent_pipe(f"chw_{flow.lower()}_drop", [(0.0, y, zc), (0.95, y, zc), (0.95, y, 0.2)], "cold", flow,
                        parent=root, ends=(True, False))
        std.cyl(f"grommet_{flow}", style.R["cold"] + 0.004, 0.008, (0.95, y, 0.204), m("rubber"), root, bev=0.001)
    trapeze("cold", drop=0.30, name="pipe_kit__demo_trapeze_chw").parent = root
    bpy.data.objects["STD_pipe_kit__demo_trapeze_chw"].location = (0.45, 0.30, zc)
    # S-offset (two 45-degree bends) of a HW pair stepping down under a beam
    for y, flow in ((-0.30, "S"), (-0.45, "R")):
        style.bent_pipe(f"hw_{flow.lower()}_offset", [(0.0, y, zc), (0.45, y, zc), (0.75, y, zc - 0.30),
                                                       (1.35, y, zc - 0.30)], "hot", flow, parent=root)
    for x, z, nm in ((0.2, zc, "a"), (1.15, zc - 0.30, "b")):
        tr = trapeze("hot", drop=0.30 + (zc - z), name=f"pipe_kit__demo_trapeze_hw_{nm}")
        tr.parent = root
        tr.location = (x, -0.375, z)
    return root


# ---------------------------------------------------------------- build
def main():
    make_labels()
    std.reset()
    roots = []
    lay = []                       # (root, location, rotation)

    def add(r, loc, rot=(0, 0, 0)):
        roots.append(r)
        r.location, r.rotation_euler = loc, rot

    rc, rh = style.R_JACKET["cold"], style.R_JACKET["hot"]
    z_tr = 0.0413 + rc + 0.035 + 0.02
    # back: straights along X (CHW pair on the trapeze, HW S in a clevis, HW R, drain)
    add(straight("cold", "S"), (0, 0.45, z_tr))
    add(straight("cold", "R"), (0, 0.60, z_tr))
    add(trapeze("cold"), (0.25, 0.525, z_tr))
    add(straight("hot", "S"), (0, 0.82, rh + 0.0044))
    add(clevis_hanger("hot"), (-0.25, 0.82, rh + 0.0044))
    add(straight("hot", "R"), (0, 0.98, rh))
    add(drain_straight(), (0, 1.10, style.R["drain"] + 0.0032))
    # front rows: fittings
    add(elbow("cold"), (-0.95, 0.10, 0.2 + 0.0))
    add(tee("cold"), (-0.45, 0.10, 0.2))
    add(valve("cold"), (0.12, 0.10, rc))
    add(clevis_hanger("cold"), (0.62, 0.10, rc + 0.0044))
    add(flex_hose(), (0.80, 0.05, 0.0175), (math.pi / 2, 0, 0))
    add(elbow("hot"), (-0.95, -0.35, 0.2))
    add(tee("hot"), (-0.45, -0.35, 0.2))
    add(valve("hot"), (0.12, -0.35, rh))
    add(drain_elbow(), (0.62, -0.35, 0.11))
    demo = demo_runs()
    demo.location = (4.0, 0, 0)

    bpy.context.view_layer.update()
    stats = {}
    for r in roots + [demo]:
        lo, hi = std.bbox([r])
        stats[r.name] = (tuple(round(v, 4) for v in (hi - lo)), std.tri_count([r]))
        print(f"  {r.name}: dims {stats[r.name][0]}, tris {stats[r.name][1]}")
    res = std.finish("pipe_kit", roots + [demo], HERE, do_proof=False)
    # catalogue proof (modules), then the bent-run demo proof
    def hide(objs, v):
        for o in objs:
            o.hide_render = v
    demo_objs = std._descendants(demo)
    mod_objs = [o for r in roots for o in std._descendants(r)]
    hide(demo_objs, True)
    std.proof(os.path.join(HERE, "proof.jpg"), roots, views=((-28, 30), (0, 26), (150, 30)), samples=40)
    hide(demo_objs, False)
    hide(mod_objs, True)
    std.proof(os.path.join(HERE, "proof_runs.jpg"), [demo], views=((-35, 18), (0, 8), (145, 22)), samples=40)
    hide(mod_objs, False)
    print("PIPE_KIT", res)


if __name__ == "__main__":
    main()
