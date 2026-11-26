"""AVITOR hot-water storage tank (Standard Kit, hw_tank v1). bpy 5.2.2.

Vertical insulated cylinder on three legs: light-grey powder-coat jacket (AVITOR cabinet colour), dark domed caps
with rolled beads, red hot-water band, AVITOR wordmark, combined T/P dial gauge, brass/stainless nozzles in one
vertical line on the front-right, T&P relief valve on top, drain ball valve, sensor pocket, rating plate.
Variants: 300 L and 500 L (dimensions and sources in SPEC.md).

Origin per variant: floor, bottom centre. Front (gauge, wordmark) faces -Y. Nozzles at azimuth 75 deg (front-right).
Ports: PORT_hw_supply_1 (top), PORT_hw_return_1, PORT_cold_in_1, PORT_drain_1 (drain valve), PORT_drain_2 (T&P
discharge). Local -Z of each port points along the pipe leaving the nozzle.

Run: cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/hw_tank/build.py
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Quaternion, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

FONT = os.path.join(REPO, "film", "brand", "fonts", "Figtree-600.ttf")
WORDMARK = os.path.join(REPO, "film", "brand", "avitor_wordmark-R_black.png")
SEG = 128          # lathe segments around the tank
NZ_AZ = 75.0       # azimuth of the nozzle line, degrees from front (-Y) towards +X

# ---------------------------------------------------------------- local materials
def mats():
    S = std._srgb
    return dict(
        jacket=std.M("powder_coat"),
        cap=std.M("powder_coat_dark"),
        red=std._principled("tank_red_coat", S("#B5121B"), rough=0.36, noise=0.05, bump=0.06),
        brass=std.M("brass"), stainless=std.M("stainless"), chrome=std.M("chrome"), steel=std.M("steel_brushed"),
        rubber=std.M("rubber"), glass=std.M("glass"), black=std.M("black_plastic"), copper=std.M("copper"),
        face=std._principled("gauge_face", S("#F4F3EE"), rough=0.35, noise=0.02),
        ink=std._principled("print_ink", S("#141414"), rough=0.45, noise=0.0),
        ink_red=std._principled("print_red", S("#C8102E"), rough=0.45, noise=0.0),
        ink_blue=std._principled("print_blue", S("#0057B8"), rough=0.45, noise=0.0),
        white=std._principled("print_white", S("#F7F7F4"), rough=0.4, noise=0.0),
        vinyl=std._principled("label_vinyl", S("#F2F2EE"), rough=0.3, noise=0.02),
        handle=std._principled("valve_handle_red", S("#B3121B"), rough=0.35, noise=0.04),
        insul_red=std._principled("insulation_red", S("#C0161F"), rough=0.7, noise=0.08, bump=0.2),   # red-jacketed foam
        plinth=std._principled("plinth_concrete", S("#8E8B85"), rough=0.92, noise=0.12, bump=0.3),
    )

# ---------------------------------------------------------------- geometry helpers
def new_obj(name, bm, mat, parent, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    if mat is not None: me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    return ob

def lathe(name, prof, mat, parent, seg=SEG, split=None):
    """Surface of revolution around Z. prof = [(r, z), ...] ordered bottom -> top along the outside."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), z)) for j in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            j1 = (j + 1) % seg
            if len(a) == 1: bm.faces.new((a[0], b[j], b[j1]))
            elif len(b) == 1: bm.faces.new((a[j], a[j1], b[0]))
            else: bm.faces.new((a[j], a[j1], b[j1], b[j]))
    ob = new_obj(name, bm, mat, parent)
    if split:
        m = ob.modifiers.new("split", "EDGE_SPLIT"); m.split_angle = math.radians(split); m.use_edge_sharp = False
    return ob

def superellipse_dome(Rc, z_rim, hd, n=2.4, steps=28, up=True):
    """(r, z) points from the rim (vertical tangent) to the apex (flat). up=False: bottom dome."""
    pts = []
    for i in range(steps + 1):
        t = (math.pi / 2) * i / steps
        r = Rc * max(math.cos(t), 0) ** (2 / n); dz = hd * max(math.sin(t), 0) ** (2 / n)
        pts.append((r if i < steps else 0.0, z_rim + dz if up else z_rim - dz))
    return pts

def dome_z(r, Rc, z_rim, hd, n=2.4, up=True):
    t = math.acos(min(1.0, (r / Rc) ** (n / 2)))
    dz = hd * math.sin(t) ** (2 / n)
    return z_rim + dz if up else z_rim - dz

def wrap(me, R, az, v0, w0):
    """Bend a flat mesh (x = along the surface, y = up, z = outward) onto the cylinder of radius R at azimuth az."""
    for v in me.vertices:
        u, h, w = v.co
        a = az + u / R; rr = R + w0 + w
        v.co = (rr * math.sin(a), -rr * math.cos(a), v0 + h)

def flat_box(name, w, h, t, mat, parent, R, az, v0, w0=0.0, bev=0.0015, seg=2):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=max(2, int(w / 0.01)), y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(w, h, 1), verts=bm.verts)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-t)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = new_obj(name, bm, mat, parent); wrap(ob.data, R, az, v0, w0)
    if bev: std.bevel(ob, bev, seg)
    return ob

def flat_disc(name, r_out, r_in, t, mat, parent, R, az, v0, w0=0.0, seg=48):
    bm = bmesh.new()
    if r_in > 0:
        ring_o = [bm.verts.new((r_out * math.cos(2 * math.pi * j / seg), r_out * math.sin(2 * math.pi * j / seg), 0)) for j in range(seg)]
        ring_i = [bm.verts.new((r_in * math.cos(2 * math.pi * j / seg), r_in * math.sin(2 * math.pi * j / seg), 0)) for j in range(seg)]
        for j in range(seg):
            j1 = (j + 1) % seg; bm.faces.new((ring_i[j], ring_i[j1], ring_o[j1], ring_o[j]))
    else:
        bmesh.ops.create_circle(bm, cap_ends=True, segments=seg, radius=r_out)
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z += t
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = new_obj(name, bm, mat, parent); wrap(ob.data, R, az, v0, w0)
    std.bevel(ob, min(0.0015, t * 0.4), 2)
    return ob

def text_mesh(name, body, size, mat, parent, extrude=0.0004, align="CENTER", res=None):
    """Text as a mesh. Small print is flat (no extrude) with a low curve resolution: it is ink, not geometry."""
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size
    cu.extrude = extrude if size >= 0.02 else 0.0
    cu.resolution_u = res if res else (4 if size >= 0.03 else 2 if size >= 0.008 else 1)
    cu.align_x = align; cu.align_y = "CENTER"
    if os.path.exists(FONT): cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    tob = bpy.data.objects.new(name + "_tmp", cu); bpy.context.scene.collection.objects.link(tob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tob, do_unlink=True); bpy.data.curves.remove(cu)
    for v in me.vertices: v.co.z += extrude          # lifts the print off the surface
    me.materials.clear(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    return ob

def wrapped_text(name, body, size, mat, parent, R, az, v0, w0=0.0003, extrude=0.0003):
    ob = text_mesh(name, body, size, mat, parent, extrude)
    wrap(ob.data, R, az, v0, w0); return ob

def decal(name, img, w, h, parent, R, az, v0, w0=0.0004):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=32, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(w, h, 1), verts=bm.verts)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
    mat = bpy.data.materials.get("wordmark_decal")
    if mat is None:
        mat = bpy.data.materials.new("wordmark_decal")
        mat.use_nodes = True
        nt = mat.node_tree
        b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(img, check_existing=True); t.interpolation = "Cubic"
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = 0.35
    ob = new_obj(name, bm, mat, parent); wrap(ob.data, R, az, v0, w0)
    return ob

def orient(ob, d):
    d = Vector(d).normalized(); ob.rotation_mode = "QUATERNION"
    if abs(d.z) > 0.999: ob.rotation_quaternion = Quaternion() if d.z > 0 else Quaternion((1, 0, 0), math.pi)
    else: ob.rotation_quaternion = d.to_track_quat("Z", "Y")

def ocyl(name, r, h, center, d, mat, parent, verts=32, bev=0.0012, seg=2):
    ob = std.cyl(name, r, h, (0, 0, 0), mat=mat, parent=parent, verts=verts, bev=bev, seg=seg)
    ob.location = center; orient(ob, d); return ob

def otorus(name, R, r, center, d, mat, parent, major=40, minor=8):
    ob = std.torus(name, R, r, (0, 0, 0), mat=mat, parent=parent, major=major, minor=minor)
    ob.location = center; orient(ob, d); return ob

def port(name, p, d, parent):
    e = bpy.data.objects.new(name, None); e.empty_display_type = "SINGLE_ARROW"; e.empty_display_size = 0.08
    bpy.context.scene.collection.objects.link(e); e.parent = parent; e.location = p
    d = Vector(d).normalized(); e.rotation_mode = "QUATERNION"
    if abs(d.z) > 0.999: e.rotation_quaternion = Quaternion((1, 0, 0), math.pi) if d.z > 0 else Quaternion()
    else: e.rotation_quaternion = (-d).to_track_quat("Z", "Y")   # local -Z along d
    return e

def bent_tube(name, pts, r, mat, parent, bend=0.03, res=10):
    """Polyline with filleted corners (radius `bend`), as a curve tube."""
    P = [Vector(p) for p in pts]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        d1 = (b - a).normalized(); d2 = (c - b).normalized()
        ang = d1.angle(d2) if (d1 - d2).length > 1e-6 else 0.0
        if ang < 1e-3: out.append(b); continue
        t = min(bend * math.tan(ang / 2), (b - a).length * 0.49, (c - b).length * 0.49)
        p0 = b - d1 * t; p1 = b + d2 * t
        for k in range(res + 1):           # quadratic Bezier approximates the fillet arc
            s = k / res; out.append(p0 * (1 - s) ** 2 + b * 2 * s * (1 - s) + p1 * s * s)
    out.append(P[-1])
    ob = std.tube(name, [tuple(p) for p in out], r, mat=mat, parent=parent, res=12)
    return ob

# ---------------------------------------------------------------- the tank
def nozzle(M, root, R, az_deg, z, name, r_pipe=0.0168, hot=True, label=None, length=0.085):
    az = math.radians(az_deg); d = Vector((math.sin(az), -math.cos(az), 0)); p0 = Vector((0, 0, z)) + d * R
    otorus(name + "_grommet", r_pipe + 0.012, 0.0045, p0 + d * 0.0005, d, M["rubber"], root, 40, 8)
    flat_disc(name + "_escutcheon", r_pipe + 0.03, r_pipe + 0.002, 0.0025, M["stainless"], root, R, az, z, 0.0)
    ocyl(name + "_nipple", r_pipe, length, p0 + d * (length / 2 - 0.01), d, M["stainless"], root, 32)
    ocyl(name + "_hex", r_pipe * 1.55, 0.024, p0 + d * (length - 0.035), d, M["brass"], root, 6, 0.0015, 2)
    ocyl(name + "_union", r_pipe * 1.18, 0.03, p0 + d * (length - 0.01), d, M["brass"], root, 32)
    for k in range(4):   # male thread crests at the connection end
        otorus(f"{name}_thread{k}", r_pipe * 1.18, 0.0011, p0 + d * (length + 0.0035 + 0.0036 * k), d, M["brass"], root, 32, 5)
    ocyl(name + "_thread_core", r_pipe * 1.13, 0.016, p0 + d * (length + 0.013), d, M["brass"], root, 32, 0.0008, 1)
    ocyl(name + "_bore", r_pipe * 0.78, 0.002, p0 + d * (length + 0.0205), d, M["black"], root, 24, 0, 1)
    ocyl(name + "_tape", r_pipe * 1.005 + 0.0004, 0.014, p0 + d * 0.022, d, M["red"] if hot else std.M("label_blue"), root, 32, 0.0005, 1)
    if label:
        flat_box(name + "_label", 0.075, 0.022, 0.0004, M["vinyl"], root, R, az, z + 0.07, 0.0, bev=0.0008, seg=1)
        wrapped_text(name + "_label_txt", label, 0.0115, M["ink_red"] if hot else M["ink_blue"], root, R, az, z + 0.07, 0.0006)
    return p0 + d * (length + 0.022), d

def build(variant, x_off):
    M = mats()
    V = dict(
        # R: jacket radius; Hj: height of the top cap apex above the floor; leg: leg height (floor to bottom apex)
        L300=dict(R=0.310, top=1.640, leg=0.100, hd_top=0.080, hd_bot=0.060, litres=300, kw="300 L"),
        L500=dict(R=0.375, top=1.740, leg=0.100, hd_top=0.095, hd_bot=0.070, litres=500, kw="500 L"),
        L500_PLANT=dict(R=0.375, top=1.740, leg=0.100, hd_top=0.095, hd_bot=0.070, litres=500, kw="500 L"),
    )[variant]
    plant = variant.endswith("_PLANT")
    R = V["R"]; Rc = R + 0.003; root = std.root("hw_tank__" + variant, (x_off, 0, 0))
    root["std_version"] = "v1"; root["capacity_l"] = V["litres"]
    z_bot_apex = V["leg"]; z_bot_rim = z_bot_apex + V["hd_bot"]; z_bot_bead = z_bot_rim + 0.035
    z_top_apex = V["top"]; z_top_rim = z_top_apex - V["hd_top"]; z_top_bead = z_top_rim - 0.035
    H = z_top_apex

    # jacket (hidden ends tuck inside the cap skirts) + back lock seam
    lathe("jacket", [(R, z_bot_rim - 0.002), (R, z_top_rim + 0.002)], M["jacket"], root)
    flat_box("jacket_seam", 0.012, z_top_bead - z_bot_bead - 0.012, 0.0022, M["jacket"], root, R, math.pi,
             (z_top_bead + z_bot_bead) / 2, 0.0, bev=0.001, seg=2)
    # caps: skirt over the jacket, superelliptic dome, rolled bead at the skirt edge, centre boss
    top = [(Rc, z_top_bead), (Rc, z_top_rim)] + superellipse_dome(Rc, z_top_rim, V["hd_top"])[1:]
    lathe("cap_top", top, M["cap"], root)
    bot = list(reversed([(Rc, z_bot_bead), (Rc, z_bot_rim)] + superellipse_dome(Rc, z_bot_rim, V["hd_bot"], up=False)[1:]))
    lathe("cap_bottom", bot, M["cap"], root)
    for nm, z in (("bead_top", z_top_bead), ("bead_bottom", z_bot_bead)):
        std.torus(nm, Rc, 0.0036, (0, 0, z), mat=M["cap"], parent=root, major=SEG, minor=10)
    # a pressed ring on each dome (stiffening swage, real caps have one)
    for nm, up, zr, hd in (("swage_top", True, z_top_rim, V["hd_top"]), ("swage_bottom", False, z_bot_rim, V["hd_bot"])):
        rr = Rc * 0.72; zz = dome_z(rr, Rc, zr, hd, up=up)
        std.torus(nm, rr, 0.0025, (0, 0, zz + (-0.001 if up else 0.001)), mat=M["cap"], parent=root, major=96, minor=8)
    std.cyl("boss_top", 0.05, 0.016, (0, 0, z_top_apex + 0.004), mat=M["cap"], parent=root, verts=48, bev=0.003, seg=3)

    # red hot-water band (slightly proud, rounded edges) + white lettering
    zb = z_bot_rim + 0.72 * (z_top_rim - z_bot_rim); bh = 0.105
    lathe("band_red", [(R - 0.0005, zb - bh / 2), (R + 0.0011, zb - bh / 2 + 0.0008), (R + 0.0016, zb - bh / 2 + 0.003),
                       (R + 0.0016, zb + bh / 2 - 0.003), (R + 0.0011, zb + bh / 2 - 0.0008), (R - 0.0005, zb + bh / 2)],
          M["red"], root)
    wrapped_text("band_text", "HOT WATER", 0.042, M["white"], root, R + 0.0016, 0.0, zb, 0.0002)
    wrapped_text("band_capacity", V["kw"], 0.034, M["white"], root, R + 0.0016, math.radians(-62), zb, 0.0002)
    wrapped_text("band_capacity_b", V["kw"], 0.034, M["white"], root, R + 0.0016, math.radians(118), zb, 0.0002)
    # AVITOR wordmark decal above the band
    wm_w = 0.26 if variant == "L300" else 0.30
    decal("wordmark", WORDMARK, wm_w, wm_w * 343 / 1400, root, R, 0.0, zb + bh / 2 + 0.11)

    # combined temperature / pressure dial gauge on a short stem, front
    zg = zb - bh / 2 - 0.13; yj = -R
    std.cyl("gauge_stem", 0.009, 0.03, (0, yj - 0.012, zg), mat=M["brass"], parent=root, rot=(math.pi / 2, 0, 0), verts=24)
    std.cyl("gauge_hex", 0.014, 0.012, (0, yj - 0.008, zg), mat=M["brass"], parent=root, rot=(math.pi / 2, 0, 0), verts=6, bev=0.001)
    gy = yj - 0.027
    std.cyl("gauge_case", 0.05, 0.026, (0, gy - 0.013, zg), mat=M["stainless"], parent=root, rot=(math.pi / 2, 0, 0), verts=64, bev=0.004, seg=3)
    std.torus("gauge_bezel", 0.0475, 0.0035, (0, gy - 0.027, zg), mat=M["chrome"], parent=root, rot=(math.pi / 2, 0, 0), major=64, minor=10)
    fy = gy - 0.0262
    std.cyl("gauge_face", 0.044, 0.001, (0, fy, zg), mat=M["face"], parent=root, rot=(math.pi / 2, 0, 0), verts=64, bev=0)
    # scale: 0..120 degC over 270 degrees, majors every 20, minors every 5; red zone 90..120
    def ang(t): return math.radians(225 - 270 * t / 120)
    for t in range(0, 121, 5):
        a = ang(t); major = t % 20 == 0; L = 0.008 if major else 0.0045; r0 = 0.0395 - L / 2
        tk = std.rbox(f"tick{t}", (0.0012 if major else 0.0006, 0.0006, L), (r0 * math.cos(a), fy - 0.0007, zg + r0 * math.sin(a)),
                      mat=M["ink_red"] if t >= 90 else M["ink"], parent=root, bev=0)
        tk.rotation_euler = (0, -(a - math.pi / 2), 0)
        if major:
            tx = text_mesh(f"num{t}", str(t), 0.0056, M["ink"], root, 0.0002)
            rr = 0.0255; tx.location = (rr * math.cos(a), fy - 0.0004, zg + rr * math.sin(a)); tx.rotation_euler = (math.pi / 2, 0, 0)
    # red arc 90..120
    bm = bmesh.new(); n = 16; vs = []
    for i in range(n + 1):
        a = ang(90 + 30 * i / n)
        for rr in (0.0405, 0.0435): vs.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
    for i in range(n): bm.faces.new((vs[2 * i], vs[2 * i + 1], vs[2 * i + 3], vs[2 * i + 2]))
    arc = new_obj("gauge_redzone", bm, M["ink_red"], root); arc.location = (0, fy - 0.0006, zg)
    for nm, txt, dz, sz in (("gauge_unit", "°C", -0.015, 0.0075), ("gauge_bar", "TEMP", -0.024, 0.0045)):
        t_ = text_mesh(nm, txt, sz, M["ink"], root, 0.0002); t_.location = (0, fy - 0.0004, zg + dz); t_.rotation_euler = (math.pi / 2, 0, 0)
    nd = std.rbox("gauge_needle", (0.0016, 0.0008, 0.036), (0, fy - 0.0025, zg), mat=M["ink_red"], parent=root, bev=0.0003, seg=1)
    a60 = ang(62); nd.location = (0.012 * math.cos(a60), fy - 0.0025, zg + 0.012 * math.sin(a60)); nd.rotation_euler = (0, -(a60 - math.pi / 2), 0)
    std.cyl("gauge_hub", 0.0035, 0.003, (0, fy - 0.003, zg), mat=M["ink"], parent=root, rot=(math.pi / 2, 0, 0), verts=24, bev=0.0006)
    std.cyl("gauge_glass", 0.0455, 0.002, (0, gy - 0.0285, zg), mat=M["glass"], parent=root, rot=(math.pi / 2, 0, 0), verts=64, bev=0.0006)

    # rating plate (front-left) and the inspection / element flange (front, low)
    zp = z_bot_bead + 0.42
    az_p = math.radians(-28)
    flat_box("rating_plate", 0.105, 0.064, 0.0006, M["stainless"], root, R, az_p, zp, 0.0, bev=0.0008, seg=1)
    lines = ["AVITOR  HOT WATER STORAGE", f"Capacity {V['litres']} L    Max 6 bar / 90 °C",
             "Inner: SS 316L   Insulation: 50 mm PUF", "Made in India"]
    for i, ln in enumerate(lines):
        wrapped_text(f"rating_line{i}", ln, 0.0058 if i else 0.0072, M["ink"], root, R, az_p, zp + 0.019 - i * 0.0125, 0.0007)
    for sx in (-1, 1):
        for sz_ in (-1, 1):
            a = az_p + sx * 0.047 / R; p = Vector((math.sin(a) * (R + 0.0008), -math.cos(a) * (R + 0.0008), zp + sz_ * 0.026))
            ocyl(f"rivet{sx}{sz_}", 0.0022, 0.0016, p, (math.sin(a), -math.cos(a), 0), M["chrome"], root, 16, 0.0006, 1)
    zf = z_bot_bead + 0.17
    flat_disc("element_cover", 0.082, 0.0, 0.006, M["cap"], root, R, 0.0, zf, 0.0, seg=64)
    flat_disc("element_cover_ring", 0.082, 0.072, 0.0015, M["cap"], root, R, 0.0, zf, 0.006, seg=64)
    for k in range(6):
        a2 = k * math.pi / 3 + math.pi / 6; u = 0.064 * math.cos(a2); v = 0.064 * math.sin(a2)
        a = u / R; p = Vector((math.sin(a) * (R + 0.0075), -math.cos(a) * (R + 0.0075), zf + v))
        ocyl(f"cover_screw{k}", 0.0042, 0.003, p, (math.sin(a), -math.cos(a), 0), M["stainless"], root, 6, 0.0006, 1)

    # nozzles in one vertical line, front-right
    span = z_top_rim - z_bot_rim
    p_cold, d_cold = nozzle(M, root, R, NZ_AZ, z_bot_bead + 0.11, "cold_in", hot=False, label="COLD IN")
    p_ret, d_ret = nozzle(M, root, R, NZ_AZ, z_bot_rim + 0.62 * span, "hw_return", hot=True, label="HW RETURN")
    port("PORT_cold_in_1", p_cold, d_cold, root); port("PORT_hw_return_1", p_ret, d_ret, root)   # (were missing; SPEC lists them)
    # sensor pocket (between cold and return): brass bush, pocket, black sensor head with cable gland
    az = math.radians(NZ_AZ); d = Vector((math.sin(az), -math.cos(az), 0)); zs = z_bot_rim + 0.40 * span; p0 = Vector((0, 0, zs)) + d * R
    flat_disc("sensor_escutcheon", 0.022, 0.0, 0.002, M["stainless"], root, R, az, zs, 0.0)
    ocyl("sensor_bush", 0.016, 0.016, p0 + d * 0.009, d, M["brass"], root, 6, 0.0012)
    ocyl("sensor_stem", 0.007, 0.03, p0 + d * 0.03, d, M["brass"], root, 24)
    ocyl("sensor_head", 0.011, 0.022, p0 + d * 0.052, d, M["black"], root, 24, 0.002)
    ocyl("sensor_gland", 0.0065, 0.012, p0 + d * 0.069, d, M["black"], root, 6, 0.0008)
    flat_box("sensor_label", 0.06, 0.018, 0.0004, M["vinyl"], root, R, az, zs + 0.042, 0.0, bev=0.0008, seg=1)
    wrapped_text("sensor_label_txt", "SENSOR", 0.0105, M["ink"], root, R, az, zs + 0.042, 0.0006)

    # drain ball valve, low on the front-right: nipple, valve body, lever handle, hose tail elbow down
    azd = math.radians(NZ_AZ - 30); dd = Vector((math.sin(azd), -math.cos(azd), 0)); zd = z_bot_bead + 0.045
    pd = Vector((0, 0, zd)) + dd * R
    otorus("drain_grommet", 0.02, 0.0035, pd + dd * 0.0005, dd, M["rubber"], root, 32, 8)
    ocyl("drain_nipple", 0.0107, 0.04, pd + dd * 0.012, dd, M["stainless"], root, 24)
    ocyl("drain_hex_in", 0.0175, 0.014, pd + dd * 0.034, dd, M["brass"], root, 6, 0.001)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.019)
    vb = new_obj("drain_valve_body", bm, M["brass"], root); vb.location = pd + dd * 0.058; vb.scale = (1, 1, 1)
    ocyl("drain_hex_out", 0.0175, 0.014, pd + dd * 0.082, dd, M["brass"], root, 6, 0.001)
    ocyl("drain_stem", 0.004, 0.022, pd + dd * 0.058 + Vector((0, 0, 0.026)), (0, 0, 1), M["brass"], root, 16)
    tng = Vector((math.cos(azd), math.sin(azd), 0))
    hdl = std.rbox("drain_handle", (0.075, 0.013, 0.004), (0, 0, 0), mat=M["handle"], parent=root, bev=0.0015, seg=2)
    hdl.location = pd + dd * 0.058 + Vector((0, 0, 0.038)) - tng * 0.03; hdl.rotation_euler = (0, 0, azd)
    std.cyl("drain_nut", 0.006, 0.005, tuple(pd + dd * 0.058 + Vector((0, 0, 0.0415))), mat=M["stainless"], parent=root, verts=6, bev=0.0008)
    tail0 = pd + dd * 0.089
    bent_tube("drain_tail", [tuple(tail0), tuple(tail0 + dd * 0.03), tuple(tail0 + dd * 0.03 - Vector((0, 0, 0.05)))], 0.0085, M["brass"], root, bend=0.018)
    for k in range(3):
        std.cyl(f"drain_barb{k}", 0.0102 - 0.0008 * k, 0.006, tuple(tail0 + dd * 0.03 - Vector((0, 0, 0.032 + 0.007 * k))), mat=M["brass"], parent=root, verts=24, bev=0.0008)
    port("PORT_drain_1", tail0 + dd * 0.03 - Vector((0, 0, 0.05)), (0, 0, -1), root)

    # hot-water outlet: vertical stainless nipple from the top boss with a brass union
    zt = z_top_apex + 0.012
    std.torus("hw_supply_grommet", 0.03, 0.004, (0, 0, zt), mat=M["rubber"], parent=root, major=40, minor=8)
    std.cyl("hw_supply_nipple", 0.0168, 0.07, (0, 0, zt + 0.03), mat=M["stainless"], parent=root, verts=32)
    std.cyl("hw_supply_tape", 0.0173, 0.014, (0, 0, zt + 0.018), mat=M["red"], parent=root, verts=32, bev=0.0005, seg=1)
    std.cyl("hw_supply_hex", 0.026, 0.024, (0, 0, zt + 0.05), mat=M["brass"], parent=root, verts=6, bev=0.0015)
    std.cyl("hw_supply_union", 0.0198, 0.03, (0, 0, zt + 0.075), mat=M["brass"], parent=root, verts=32)
    for k in range(4):
        std.torus(f"hw_supply_thread{k}", 0.0198, 0.0011, (0, 0, zt + 0.0935 + 0.0036 * k), mat=M["brass"], parent=root, major=32, minor=5)
    std.cyl("hw_supply_thread_core", 0.019, 0.016, (0, 0, zt + 0.103), mat=M["brass"], parent=root, verts=32, bev=0.0008, seg=1)
    std.cyl("hw_supply_bore", 0.013, 0.002, (0, 0, zt + 0.1105), mat=M["black"], parent=root, verts=24, bev=0)
    port("PORT_hw_supply_1", (0, 0, zt + 0.112), (0, 0, 1), root)
    flat_box("hw_supply_label", 0.07, 0.022, 0.0004, M["vinyl"], root, R, 0.0, z_top_bead - 0.03, 0.0, bev=0.0008, seg=1)
    wrapped_text("hw_supply_label_txt", "HOT OUT ↑ TOP", 0.0105, M["ink_red"], root, R, 0.0, z_top_bead - 0.03, 0.0006)

    # T&P relief valve on the top dome (+X side), discharge pipe out and down the side to an open end
    rp = 0.15; zr = dome_z(rp, Rc, z_top_rim, V["hd_top"]); bx = Vector((rp, 0, zr))
    std.cyl("prv_boss", 0.022, 0.012, tuple(bx + Vector((0, 0, 0.002))), mat=M["cap"], parent=root, verts=32, bev=0.002)
    std.cyl("prv_hex", 0.019, 0.016, tuple(bx + Vector((0, 0, 0.016))), mat=M["brass"], parent=root, verts=6, bev=0.0012)
    std.cyl("prv_body", 0.016, 0.045, tuple(bx + Vector((0, 0, 0.046))), mat=M["brass"], parent=root, verts=32, bev=0.002)
    std.cyl("prv_bonnet", 0.0125, 0.036, tuple(bx + Vector((0, 0, 0.086))), mat=M["brass"], parent=root, verts=32, bev=0.002)
    std.cyl("prv_cap", 0.009, 0.01, tuple(bx + Vector((0, 0, 0.108))), mat=M["brass"], parent=root, verts=24, bev=0.002)
    lv = std.rbox("prv_lever", (0.045, 0.008, 0.003), tuple(bx + Vector((-0.018, 0, 0.116))), mat=M["handle"], parent=root, bev=0.001, seg=1)
    lv.rotation_euler = (0, math.radians(-8), 0)
    std.cyl("prv_outlet", 0.012, 0.03, tuple(bx + Vector((0.025, 0, 0.044))), mat=M["brass"], parent=root, rot=(0, math.pi / 2, 0), verts=24)
    std.cyl("prv_outlet_nut", 0.016, 0.012, tuple(bx + Vector((0.042, 0, 0.044))), mat=M["brass"], parent=root, rot=(0, math.pi / 2, 0), verts=6, bev=0.001)
    xo = R + 0.045; zdis = zr + 0.044; z_end = z_top_bead - 0.30
    bent_tube("prv_discharge", [(rp + 0.046, 0, zdis), (xo, 0, zdis), (xo, 0, z_end)], 0.0075, M["copper"], root, bend=0.03)
    # clip that holds the discharge pipe to the jacket (no floating pipe)
    zc = zdis - 0.17
    std.rbox("prv_clip_strap", (0.040, 0.016, 0.004), (R + 0.018, 0, zc), mat=M["steel"], parent=root, bev=0.001, seg=1)
    otorus("prv_clip_ring", 0.0092, 0.0018, Vector((xo, 0, zc)), (0, 0, 1), M["steel"], root, 24, 6)
    flat_disc("prv_clip_pad", 0.014, 0.0, 0.002, M["rubber"], root, R, math.pi / 2, zc, 0.0, seg=24)
    port("PORT_drain_2", (xo, 0, z_end), (0, 0, -1), root)

    if plant:
        plant_manifold(M, root, R, z_bot_rim, z_top_rim)
    # legs: three square tubes welded to pads on the bottom dome, levelling feet
    for k, a_deg in enumerate((60, 180, 300)):
        a = math.radians(a_deg); rl = Rc * 0.62
        cx, cy = rl * math.sin(a), -rl * math.cos(a)
        ztop = dome_z(rl, Rc, z_bot_rim, V["hd_bot"], up=False) + 0.006
        h = ztop - 0.03
        std.rbox(f"leg{k}", (0.04, 0.04, h), (cx, cy, 0.03 + h / 2), mat=M["cap"], parent=root, bev=0.003, seg=2, rot=(0, 0, a))
        std.rbox(f"leg_pad{k}", (0.07, 0.07, 0.006), (cx, cy, ztop - 0.004), mat=M["cap"], parent=root, bev=0.002, seg=2, rot=(0, 0, a))
        std.rbox(f"leg_endcap{k}", (0.036, 0.036, 0.003), (cx, cy, 0.0285), mat=M["black"], parent=root, bev=0.001, seg=1, rot=(0, 0, a))
        std.cyl(f"foot_stud{k}", 0.006, 0.016, (cx, cy, 0.019), mat=M["steel"], parent=root, verts=16, bev=0.0006)
        std.cyl(f"foot_nut{k}", 0.0095, 0.006, (cx, cy, 0.022), mat=M["steel"], parent=root, verts=6, bev=0.0008)
        std.cyl(f"foot_pad{k}", 0.026, 0.012, (cx, cy, 0.006), mat=M["rubber"], parent=root, verts=32, bev=0.002, seg=2)
    if plant:   # 120 mm concrete plinth under the legs (the tank in a plant yard never stands on bare ground)
        for o in root.children:
            o.location.z += 0.12
        pad = std.rbox("plinth", (2 * R + 0.30, 2 * R + 0.30, 0.12), (0, 0, 0.06), mat=M["plinth"], parent=root, bev=0.012, seg=3)
    return root

def ball_valve(name, M, root, p, d, r):
    """Inline full-bore ball valve on an insulated line: brass body, two hex ends, red lever (open = along the pipe)."""
    d = Vector(d).normalized()
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r * 1.7)
    vb = new_obj(name + "_body", bm, M["brass"], root); vb.location = p
    for k, s_ in enumerate((-1, 1)):
        ocyl(f"{name}_hex{k}", r * 1.5, r * 0.9, p + d * (s_ * r * 1.9), d, M["brass"], root, 6, 0.001)
    ocyl(name + "_stem", r * 0.3, r * 1.6, p + Vector((0, 0, r * 2.2)), (0, 0, 1), M["brass"], root, 16)
    h = std.rbox(name + "_lever", (r * 5.0, r * 0.9, r * 0.35), (0, 0, 0), mat=M["handle"], parent=root, bev=0.001, seg=1)
    h.location = p + Vector((0, 0, r * 3.0)) + d * (r * 1.8); h.rotation_euler = (0, 0, math.atan2(d.y, d.x))

def plant_manifold(M, root, R, z_bot_rim, z_top_rim):
    """The AVITOR heat loop: two large nozzles on the front-left (FROM AVITOR high, TO AVITOR low), each with a ball
    valve and an insulated red stub (OD 60 mm) that the set's pipe run continues. With HOT OUT (top) and HW RETURN this
    makes the four-pipe manifold a real plant-room cylinder has, so it never reads as a domestic water heater."""
    span = z_top_rim - z_bot_rim
    for tag, frac, lab in (("heat_in", 0.80, "FROM AVITOR"), ("heat_out", 0.16, "TO AVITOR")):
        az = 135.0     # back-right: in a plant yard the tank's front faces the viewer, the manifold faces the machines
        p, d = nozzle(M, root, R, az, z_bot_rim + frac * span, tag, r_pipe=0.021, hot=True, label=lab, length=0.07)
        ball_valve(tag + "_valve", M, root, p + d * 0.05, d, 0.021)
        stub = [tuple(p + d * 0.09), tuple(p + d * 0.22)]
        std.tube(tag + "_insulation", stub, 0.030, mat=M["insul_red"], parent=root, res=16)
        port(f"PORT_{tag}_1", p + d * 0.22, d, root)

if __name__ == "__main__":
    std.reset()
    roots = [build("L300", -1.10), build("L500", 0.0), build("L500_PLANT", 1.25)]
    stats = std.finish("hw_tank", roots, HERE, proof_views=((32, 10), (0, 4), (205, 14)))
    for r in roots:
        lo, hi = std.bbox([r]); d = hi - lo
        print(f"  {r.name}: {d.x:.3f} x {d.y:.3f} x {d.z:.3f} m, tris {std.tri_count([r])}")
