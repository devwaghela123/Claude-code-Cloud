"""Indian modular switch + socket plate (Standard Kit, power_socket v1). bpy 5.2.2. Unbranded.

Variants
  6A  : 3-module plate: 6 A one-way switch (1M, red "on" window in the rocker) + 6 A 3-pin socket (2M, IS 1293 type D).
  16A : 4-module plate: 16 A one-way switch (1M) + red neon indicator (1M) + 6/16 A universal 3-pin socket (2M,
        type D + type M holes merged into the familiar figure-8 slots).
Origin: wall plane, plate centre; the plate stands proud of the wall towards -Y. Rocker shown ON (Indian
convention: bottom pressed). PORT_power_1 at the socket face centre, local -Z pointing out of the wall (-Y).

Other assets import plate() and plug16() from here (the geyser plugs into a 16A plate).
Run: cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/power_socket/build.py
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

FONT = os.path.join(REPO, "film", "brand", "fonts", "Figtree-500.ttf")
MOD_W, MOD_H = 0.0225, 0.045          # one Indian/European module face: 22.5 x 45 mm
PLATE = {3: (0.123, 0.092), 4: (0.155, 0.092)}   # plate W x H (m), see SPEC.md
PLATE_D = 0.0095                      # cover plate depth off the wall
FACE_Y = -0.0088                      # module faces sit 0.7 mm behind the cover front

def mats():
    S = std._srgb
    return dict(
        plate=std.M("white_gloss"),
        module=std._principled("module_white", S("#F1F1EC"), rough=0.22, coat=0.2, noise=0.03),
        hole=std._principled("socket_hole", S("#2A2B2C"), rough=0.6, noise=0.0),
        shutter=std._principled("socket_shutter", S("#B9BCBE"), rough=0.5, noise=0.0),
        gap=std._principled("plate_gap", S("#3A3B3C"), rough=0.7, noise=0.0),
        neon=std._principled("neon_red", S("#FF2A12"), rough=0.3, emis=S("#FF3A1A"), emis_s=8.0, noise=0.0),
        lens_off=std._principled("lens_red", S("#8E1010"), rough=0.15, coat=0.6, noise=0.0, trans=0.2),
        mark=std._principled("mould_grey", S("#9A9C9E"), rough=0.5, noise=0.0),
        cable=std._principled("cable_white", S("#ECECE6"), rough=0.35, noise=0.03),
        pin=std.M("brass"),
    )

def _obj(name, bm, mat, parent, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    if mat is not None: me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    return ob

def rr_prism(name, w, h, d, r, mat, parent, loc, y0=0.0, seg=8):
    """Rounded-rectangle prism in the XZ plane, from y0 towards -Y by depth d."""
    bm = bmesh.new(); pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg); pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    vs = [bm.verts.new((x, y0, z)) for x, z in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.y -= d
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _obj(name, bm, mat, parent); ob.location = loc
    return ob

def _apply_all(ob):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True)
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)

def _cut(ob, cutters):
    """Boolean-subtract cutters (their material goes onto the cut faces), apply, delete the cutters."""
    for c in cutters: c.parent = ob.parent        # cutters are placed in the same (root-local) frame as `ob`
    bpy.context.view_layer.update()
    for c in cutters:
        m = ob.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.object = c
        m.material_mode = "TRANSFER"
        _apply_all(ob)
    for c in cutters:
        me = c.data; bpy.data.objects.remove(c, do_unlink=True); bpy.data.meshes.remove(me)

def _cutter_cyl(r, depth, x, z, y_face, mat, verts=32):
    c = std.cyl("_cutter", r, depth * 2, (x, y_face, z), mat=mat, parent=None, rot=(math.pi / 2, 0, 0), verts=verts, bev=0)
    return c

def text_flat(name, body, size, mat, parent, loc, res=2):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.resolution_u = res
    if os.path.exists(FONT): cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    tob = bpy.data.objects.new("_t", cu); bpy.context.scene.collection.objects.link(tob); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tob, do_unlink=True); bpy.data.curves.remove(cu)
    me.materials.clear(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    ob.location = loc; ob.rotation_euler = (math.pi / 2, 0, 0)
    return ob

# ---------------------------------------------------------------- modules
def switch_module(M, parent, cx, amps, window=False):
    face = rr_prism(f"switch{amps}_face", MOD_W - 0.0006, MOD_H - 0.0006, 0.004, 0.0012, M["module"], parent, (cx, 0, 0), FACE_Y + 0.004)
    std.bevel(face, 0.0005, 2)
    # recess the rocker sits in
    rk = rr_prism(f"switch{amps}_rocker", 0.0172, 0.037, 0.0042, 0.0022, M["module"], parent, (cx, 0, 0), 0.0)
    # switch rocker tactile notch / finger groove (0.8 mm concave indent across switch face)
    grv = std.cyl(f"switch{amps}_rocker_groove", 0.0035, 0.024, (cx, -0.0034 - 0.0035, -0.002), mat=M["module"], parent=parent, rot=(0, math.pi / 2, 0), verts=32, bev=0)
    _cut(rk, [grv])
    rk.location = (cx, FACE_Y + 0.0002, 0); rk.rotation_euler = (math.radians(4.0), 0, 0)   # ON: bottom pressed in (Indian convention)
    std.bevel(rk, 0.0008, 3)
    # a fine dark shadow gap around the rocker
    gap = rr_prism(f"switch{amps}_gap", 0.0182, 0.0382, 0.0006, 0.0026, M["gap"], parent, (cx, 0, 0), FACE_Y - 0.00002, seg=6)
    gap.data.vertices.foreach_set("co", [c for v in gap.data.vertices for c in (v.co.x, max(v.co.y, FACE_Y - 0.0001), v.co.z)])
    if window:   # the red "on" window at the top of the rocker (6 A switch)
        w = rr_prism("switch_on_window", 0.006, 0.0035, 0.0006, 0.0012, M["neon"], parent, (0, 0, 0), 0.0)
        w.parent = rk; w.location = (0, -0.0040, 0.0125)
    text_flat(f"switch{amps}_rating", f"{amps}A", 0.0028, M["mark"], parent, (cx, FACE_Y - 0.00005, -0.0205))
    return face

def indicator_module(M, parent, cx):
    face = rr_prism("indicator_face", MOD_W - 0.0006, MOD_H - 0.0006, 0.004, 0.0012, M["module"], parent, (cx, 0, 0), FACE_Y + 0.004)
    std.bevel(face, 0.0005, 2)
    std.torus("indicator_bezel", 0.0052, 0.0011, (cx, FACE_Y - 0.0004, 0.004), mat=M["module"], parent=parent, rot=(math.pi / 2, 0, 0), major=32, minor=8)
    lens = std.cyl("indicator_lens", 0.0045, 0.002, (cx, FACE_Y - 0.0006, 0.004), mat=M["neon"], parent=parent, rot=(math.pi / 2, 0, 0), verts=32, bev=0.0008, seg=2)
    text_flat("indicator_mark", "ON", 0.0032, M["mark"], parent, (cx, FACE_Y - 0.00005, -0.010))
    return face

def socket_module(M, parent, cx, universal=False):
    w = 2 * MOD_W - 0.0006
    face = rr_prism("socket_face", w, MOD_H - 0.0006, 0.004, 0.0012, M["module"], parent, (cx, 0, 0), FACE_Y + 0.004)
    # holes, IS 1293: type D (6 A) L-N 19.1 mm apart, earth 22.2 mm above their line; type M (16 A) 25.4 / 28.6 mm
    yf = FACE_Y; depth = 0.0035; cut = []
    if universal:
        e = 0.0139
        cut.append(_cutter_cyl(0.0046, depth, cx, e, yf, M["hole"]))
        for s in (-1, 1):
            p1 = Vector((s * 0.00955, e - 0.0222)); p2 = Vector((s * 0.0127, e - 0.0286))
            cut.append(_cutter_cyl(0.0029, depth, cx + p1.x, p1.y, yf, M["hole"], 24))
            cut.append(_cutter_cyl(0.0038, depth, cx + p2.x, p2.y, yf, M["hole"], 24))
            mid = (p1 + p2) / 2; L = (p2 - p1).length
            b = std.rbox("_cutter", (0.0042, depth * 2, L), (cx + mid.x, yf, mid.y), mat=M["hole"], bev=0)
            b.rotation_euler = (0, math.atan2(p2.x - p1.x, p2.y - p1.y), 0)   # local Z along p1 -> p2
            cut.append(b)
    else:
        e = 0.0106
        cut.append(_cutter_cyl(0.0038, depth, cx, e, yf, M["hole"]))
        for s in (-1, 1): cut.append(_cutter_cyl(0.0029, depth, cx + s * 0.00955, e - 0.0222, yf, M["hole"], 24))
    bpy.context.view_layer.update()
    _cut(face, cut)
    std.bevel(face, 0.0004, 2, angle=40)
    # shutters visible at the bottom of the live/neutral holes (Indian sockets are shuttered)
    sh = std.rbox("socket_shutter", (0.036, 0.0004, 0.022), (cx, yf + depth - 0.0003, e - 0.024 if universal else e - 0.0222), mat=M["shutter"], parent=parent, bev=0)
    text_flat("socket_rating", "6/16A" if universal else "6A", 0.0032, M["mark"], parent,
              (cx + 0.0, FACE_Y - 0.00005, -0.0195))
    return face, (cx, e)

def plate(M, parent, variant):
    """Builds the plate into `parent` (origin = wall plane, plate centre). Returns the socket face centre (x, z)."""
    n = 3 if variant == "6A" else 4
    W, H = PLATE[n]
    cover = rr_prism("cover_plate", W, H, PLATE_D, 0.007, M["plate"], parent, (0, 0, 0), 0.0)
    ap = rr_prism("_cutter", n * MOD_W + 0.0012, MOD_H + 0.0012, 0.03, 0.0012, None, None, (0, 0, 0), 0.01)
    # 4.0 x 1.2 x 1.5 mm cover-plate screwdriver pry notch at bottom edge for modular plate detachment
    pry = std.rbox("_pry_notch", (0.0040, 0.0030, 0.0030), (0.0, -0.0006, -H / 2), mat=None, parent=parent, bev=0.0002)
    _cut(cover, [ap, pry])
    std.bevel(cover, 0.0022, 4, angle=40)
    # back box frame (grid plate) visible as a dark gap around the modules
    fr = rr_prism("module_frame", n * MOD_W + 0.0012, MOD_H + 0.0012, 0.001, 0.0012, M["gap"], parent, (0, 0, 0), FACE_Y + 0.0045)
    x0 = -n * MOD_W / 2
    # 0.3 mm gang separation grooves between modular gangs
    gang_divs = [x0 + MOD_W] if variant == "6A" else [x0 + MOD_W, x0 + 2 * MOD_W]
    for gi, gx in enumerate(gang_divs):
        std.rbox(f"gang_groove_{gi}", (0.0003, 0.0010, MOD_H - 0.001), (gx, FACE_Y + 0.0005, 0.0), mat=M["gap"], parent=parent, bev=0.00008)
        std.rbox(f"gang_notch_top_{gi}", (0.0003, 0.0008, 0.0015), (gx, FACE_Y - 0.0002, MOD_H / 2 + 0.0008), mat=M["gap"], parent=parent, bev=0.00005)
        std.rbox(f"gang_notch_bot_{gi}", (0.0003, 0.0008, 0.0015), (gx, FACE_Y - 0.0002, -MOD_H / 2 - 0.0008), mat=M["gap"], parent=parent, bev=0.00005)

    if variant == "6A":
        switch_module(M, parent, x0 + MOD_W / 2, 6, window=True)
        _, (sx, sz) = socket_module(M, parent, x0 + MOD_W * 2, universal=False)
    else:
        switch_module(M, parent, x0 + MOD_W / 2, 16)
        indicator_module(M, parent, x0 + MOD_W * 1.5)
        _, (sx, sz) = socket_module(M, parent, x0 + MOD_W * 3, universal=True)
    return sx, sz   # socket face centre x, earth-hole z

def socket_centre(variant):
    n = 3 if variant == "6A" else 4; x0 = -n * MOD_W / 2
    return (x0 + MOD_W * (2 if variant == "6A" else 3), 0.0)

def plug16(M, parent, cx, cz, cable_len=0.0):
    """Indian 16 A 3-pin plug pushed into the socket centred at (cx, cz). Returns the cable exit point (bottom)."""
    yb = FACE_Y
    body = std.rbox("plug_body", (0.042, 0.032, 0.050), (cx, yb - 0.016 - 0.001, cz - 0.002), mat=M["module"], parent=parent, bev=0.007, seg=4)
    flange = std.rbox("plug_flange", (0.046, 0.004, 0.054), (cx, yb - 0.0025, cz - 0.002), mat=M["module"], parent=parent, bev=0.0016, seg=2)
    for k in range(5):   # grip ribs on both sides
        for s in (-1, 1):
            std.rbox(f"plug_rib{s}{k}", (0.0016, 0.022, 0.003), (cx + s * 0.0212, yb - 0.018, cz + 0.012 - 0.006 * k), mat=M["module"], parent=parent, bev=0.0006, seg=1)
    std.cyl("plug_screw", 0.0032, 0.0012, (cx, yb - 0.0335, cz + 0.004), mat=std.M("chrome"), parent=parent, rot=(math.pi / 2, 0, 0), verts=16, bev=0.0004)
    std.rbox("plug_screw_slot", (0.0042, 0.0004, 0.0007), (cx, yb - 0.0341, cz + 0.004), mat=M["gap"], parent=parent, bev=0)
    text_flat("plug_rating", "16A", 0.0042, M["mark"], parent, (cx, yb - 0.0331, cz - 0.012))
    # strain-relief sleeve at the bottom
    std.cyl("plug_sleeve", 0.0058, 0.016, (cx, yb - 0.016, cz - 0.034), mat=M["module"], parent=parent, verts=24, bev=0.0012)
    std.cyl("plug_sleeve_tip", 0.0047, 0.008, (cx, yb - 0.016, cz - 0.045), mat=M["module"], parent=parent, verts=24, bev=0.001)
    return Vector((cx, yb - 0.016, cz - 0.049))

def build(variant, x_off):
    M = mats(); root = std.root("power_socket__" + variant, (x_off, 0, 0)); root["std_version"] = "v1"
    plate(M, root, variant)
    sx, _ = socket_centre(variant)
    e = bpy.data.objects.new("PORT_power_1", None); e.empty_display_type = "SINGLE_ARROW"; e.empty_display_size = 0.03
    bpy.context.scene.collection.objects.link(e); e.parent = root; e.location = (sx, FACE_Y, 0)
    e.rotation_mode = "QUATERNION"; e.rotation_quaternion = Vector((0, 1, 0)).to_track_quat("Z", "Y")   # local -Z = -Y
    return root

if __name__ == "__main__":
    std.reset()
    roots = [build("6A", -0.085), build("16A", 0.085)]
    std.finish("power_socket", roots, HERE, proof_views=((-30, 12), (0, 2), (35, 40)), extra_dist=0.9)
    for r in roots:
        lo, hi = std.bbox([r]); d = hi - lo
        print(f"  {r.name}: {d.x * 1000:.1f} x {d.y * 1000:.1f} x {d.z * 1000:.1f} mm, tris {std.tri_count([r])}")
