"""AVITOR 5 TR outdoor unit + hot-water tank, modelled in Blender (bpy 5.2) from the CAD renders
(materials/02_product_renders) at the deck's size, 990 x 460 x 1270 mm. Proportions of the features follow the miniature's
camera-solved measurements (print/miniature/avitor_miniature.py): seam 0.46 H, fan dia 0.40 H at 0.72 H, 0.05 H left of
centre; chilled pair at 0.37 H and hot pair at 0.22 H on the left side. Exports glTF binaries for the three.js engine.
Usage: bpyenv/bin/python build_avitor.py <out_dir> <wordmark.png>"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
OUT, LOGO = sys.argv[-2], sys.argv[-1]
W, D, H = 0.99, 0.46, 1.27
SEAM, FR, FZ, FX = 0.46 * H, 0.20 * H, 0.72 * H, -0.05 * H
POST, LID, SKID = 0.055, 0.03, 0.06

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name, col, rough=0.5, metal=0.0, tex=None, emit=None, alpha=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex)
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha: m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"]); m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 4.0
    return m
def obj_from(bm, name, m, parent=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def cube(name, size, loc, m, bevel=0.0, segs=3, parent=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(loc)
    o = obj_from(bm, name, m, parent)
    if bevel > 0:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = segs; md.limit_method = "ANGLE"; md.harden_normals = False
    return o
def cyl(name, r, depth, loc, m, axis="Z", segs=48, bevel=0.0, parent=None, r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r2 if r2 is not None else r, depth=depth)
    o = obj_from(bm, name, m, parent); o.location = loc
    if axis == "X": o.rotation_euler = (0, math.pi / 2, 0)
    if axis == "Y": o.rotation_euler = (math.pi / 2, 0, 0)
    if bevel > 0: md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 2; md.limit_method = "ANGLE"
    for f in o.data.polygons: f.use_smooth = True
    return o
def torus(name, R, r, loc, m, axis="Y", parent=None):
    bm = bmesh.new()
    seg, ring = 96, 10
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; row = []
        for j in range(ring):
            b = 2 * math.pi * j / ring
            p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            row.append(bm.verts.new(p))
        verts.append(row)
    for i in range(seg):
        for j in range(ring):
            bm.faces.new((verts[i][j], verts[(i + 1) % seg][j], verts[(i + 1) % seg][(j + 1) % ring], verts[i][(j + 1) % ring]))
    o = obj_from(bm, name, m, parent); o.location = loc
    if axis == "Y": o.rotation_euler = (math.pi / 2, 0, 0)
    for f in o.data.polygons: f.use_smooth = True
    return o
def smooth_all():
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.data.shade_smooth() if hasattr(o.data, "shade_smooth") else None
            md = o.modifiers.new("wn", "WEIGHTED_NORMAL"); md.keep_sharp = True

def unit():
    root = bpy.data.objects.new("AVITOR", None); bpy.context.collection.objects.link(root)
    paint = mat("powder", (0.80, 0.79, 0.76), 0.42, 0.0)
    paint2 = mat("powder_post", (0.86, 0.85, 0.83), 0.38, 0.0)
    dark = mat("dark", (0.04, 0.045, 0.05), 0.5)
    zinc = mat("guard", (0.72, 0.73, 0.75), 0.28, 1.0)
    blade = mat("blade", (0.18, 0.19, 0.2), 0.45, 0.2)
    steel = mat("steel", (0.6, 0.61, 0.62), 0.35, 1.0)
    white = mat("fitting", (0.93, 0.93, 0.92), 0.3)
    rubber = mat("rubber", (0.02, 0.02, 0.02), 0.8)
    alu = mat("fins", (0.75, 0.77, 0.8), 0.35, 0.8)
    led = mat("led", (0.1, 0.9, 0.6), 0.3, emit=(0.15, 1.0, 0.65)); led.name = "led"
    fy = -D / 2                                                                      # front face (Blender -Y)
    # corner posts (rounded), side/front/back panels inset 6 mm, lid with an overhang and rounded corners, skid rails
    for sx in (-1, 1):
        for sy in (-1, 1):
            cube(f"post{sx}{sy}", (POST, POST, H - SKID - LID), (sx * (W / 2 - POST / 2), sy * (D / 2 - POST / 2), SKID + (H - SKID - LID) / 2), paint2, 0.018, 4, root)
    t = 0.012
    for nm, z0, z1 in (("low", SKID, SEAM - 0.003), ("up", SEAM + 0.003, H - LID)):
        cube(f"front_{nm}", (W - 2 * POST + 0.004, t, z1 - z0), (0, fy + 0.006, (z0 + z1) / 2), paint, 0.003, 2, root)
        for sx in (-1, 1): cube(f"side_{nm}{sx}", (t, D - 2 * POST + 0.004, z1 - z0), (sx * (W / 2 - 0.006), 0, (z0 + z1) / 2), paint, 0.003, 2, root)
    cube("back_low", (W - 2 * POST + 0.004, t, SEAM - SKID), (0, D / 2 - 0.006, (SEAM + SKID) / 2), paint, 0.003, 2, root)
    cube("lid", (W + 0.02, D + 0.02, LID), (0, 0, H - LID / 2), paint2, 0.012, 4, root)
    for sx in (-1, 1): cube(f"skid{sx}", (0.07, D - 0.02, SKID), (sx * (W / 2 - 0.09), 0, SKID / 2), steel, 0.006, 2, root)
    cube("base", (W - 0.02, D - 0.02, 0.02), (0, 0, SKID + 0.01), steel, 0.004, 1, root)
    # the fan opening: a recessed dark ring + shroud, 4 blades + hub, then the guard (8 rings + 4 spokes) and its rim
    cy = fy - 0.001
    sh = cyl("shroud", FR, 0.10, (FX, fy + 0.05, FZ), dark, "Y", 96, parent=root)
    sh2 = cyl("shroud_lip", FR + 0.012, 0.006, (FX, fy + 0.0035, FZ), dark, "Y", 96, parent=root)
    hub = cyl("hub", 0.06, 0.06, (FX, fy + 0.05, FZ), blade, "Y", 48, 0.008, root)
    for k in range(4):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            x, y, z = v.co.x, v.co.y, v.co.z
            v.co = Vector((x * 0.11 * (1 + 0.6 * (z + 0.5)), y * 0.012, (z + 0.5) * (FR - 0.07) + 0.05))
        o = obj_from(bm, f"blade{k}", blade, root); o.location = (FX, fy + 0.05, FZ)
        o.rotation_euler = (math.radians(14), math.radians(k * 90 + 20), 0)
        o.rotation_mode = "YXZ"; o.rotation_euler = (math.radians(18), math.radians(k * 90 + 20), 0)
        md = o.modifiers.new("bev", "BEVEL"); md.width = 0.004; md.segments = 2
    for i, rr in enumerate([0.06 + j * (FR - 0.06) / 8 for j in range(1, 9)]):
        torus(f"ring{i}", rr, 0.0028, (FX, cy - 0.012, FZ), zinc, "Y", root)
    for a in (45, 135):
        s = cyl(f"spoke{a}", 0.0045, 2 * FR + 0.02, (FX, cy - 0.016, FZ), zinc, "X", 12, parent=root); s.rotation_euler = (0, math.radians(a), 0)
        s.rotation_mode = "XYZ"; s.rotation_euler = (0, 0, 0); s.rotation_euler.y = 0
        s.rotation_euler = (math.pi / 2, 0, math.radians(0)); s.rotation_mode = "XYZ"
        s.rotation_euler = (0, math.radians(a), 0)
        # spokes lie in the XZ plane (front face): a cylinder along X, turned about Y
        s.rotation_euler = (0, math.radians(a), 0)
    torus("guard_rim", FR + 0.008, 0.005, (FX, cy - 0.01, FZ), zinc, "Y", root)
    for a in range(0, 360, 90):                                                      # guard clips
        x, z = FX + (FR + 0.03) * math.cos(math.radians(a + 45)), FZ + (FR + 0.03) * math.sin(math.radians(a + 45))
        cube(f"clip{a}", (0.03, 0.01, 0.018), (x, fy - 0.004, z), zinc, 0.003, 1, root)
    # screws: panel corners
    for (x, z) in [(-W / 2 + POST + 0.02, SEAM + 0.025), (W / 2 - POST - 0.02, SEAM + 0.025), (-W / 2 + POST + 0.02, H - LID - 0.025), (W / 2 - POST - 0.02, H - LID - 0.025),
                   (-W / 2 + POST + 0.02, SKID + 0.03), (W / 2 - POST - 0.02, SKID + 0.03), (-W / 2 + POST + 0.02, SEAM - 0.025), (W / 2 - POST - 0.02, SEAM - 0.025)]:
        cyl(f"screw{x:.2f}{z:.2f}", 0.0045, 0.004, (x, fy - 0.001, z), steel, "Y", 12, parent=root)
    # back: the finned coil behind a wire grid (upper back, like the render), lower back panel solid
    gx0, gx1, gz0, gz1 = -W / 2 + POST + 0.01, W / 2 - POST - 0.01, SEAM + 0.01, H - LID - 0.01
    fins = cube("coil", (gx1 - gx0, 0.04, gz1 - gz0), (0, D / 2 - 0.04, (gz0 + gz1) / 2), alu, 0.0, 1, root)
    nf = 140
    for i in range(nf):                                                              # fin edges, so the coil reads at any distance
        x = gx0 + (i + 0.5) * (gx1 - gx0) / nf
        cube(f"fin{i}", (0.0012, 0.004, gz1 - gz0), (x, D / 2 - 0.018, (gz0 + gz1) / 2), alu, 0.0, 1, fins)
    nc, nr = 12, 9
    for i in range(nc + 1):
        x = gx0 + i * (gx1 - gx0) / nc; cube(f"gv{i}", (0.006, 0.012, gz1 - gz0), (x, D / 2 - 0.002, (gz0 + gz1) / 2), paint2, 0.002, 1, root)
    for j in range(nr + 1):
        z = gz0 + j * (gz1 - gz0) / nr; cube(f"gh{j}", (gx1 - gx0, 0.012, 0.006), (0, D / 2 - 0.002, z), paint2, 0.002, 1, root)
    # left side: the four water ports (chilled pair above, hot pair below) with white unions and rubber collars
    lx = -W / 2
    ports = {"chilled_out": (0.056 * H, 0.37 * H), "chilled_in": (-0.007 * H, 0.37 * H), "hot_out": (0.055 * H, 0.22 * H), "hot_in": (-0.008 * H, 0.22 * H)}
    for nm, (y, z) in ports.items():
        y = -y + 0.02
        cyl(f"collar_{nm}", 0.032, 0.012, (lx - 0.004, y, z), rubber, "X", 32, parent=root)
        cyl(f"union_{nm}", 0.024, 0.05, (lx - 0.03, y, z), white, "X", 32, 0.004, root)
        cyl(f"nut_{nm}", 0.028, 0.018, (lx - 0.05, y, z), white, "X", 6, 0.003, root)
        e = bpy.data.objects.new(f"port_{nm}", None); e.location = (lx - 0.06, y, z); e.parent = root; bpy.context.collection.objects.link(e)
    # LED and the wordmark on the lower front panel
    cube("led", (0.02, 0.006, 0.006), (W / 2 - POST - 0.05, fy - 0.001, H - LID - 0.05), led, 0.002, 1, root)
    lm = mat("wordmark", (1, 1, 1), 0.4, tex=LOGO, alpha=True)
    bm = bmesh.new(); s = 0.17
    vs = [bm.verts.new(v) for v in ((-2.05 * s, 0, -0.5 * s), (2.05 * s, 0, -0.5 * s), (2.05 * s, 0, 0.5 * s), (-2.05 * s, 0, 0.5 * s))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
    o = obj_from(bm, "wordmark", lm, root); o.location = (0.0, fy - 0.0015, SEAM * 0.52)
    return root

def tank():
    root = bpy.data.objects.new("TANK", None); bpy.context.collection.objects.link(root)
    R, HT = 0.26, 0.9 * H
    shell = mat("tank_white", (0.88, 0.88, 0.86), 0.3); red = mat("tank_red", (0.72, 0.08, 0.06), 0.35)
    steel = mat("tank_steel", (0.6, 0.61, 0.62), 0.3, 1.0); brass = mat("brass", (0.78, 0.6, 0.3), 0.3, 1.0)
    dark = mat("tank_dark", (0.05, 0.05, 0.05), 0.5); glass = mat("gauge_face", (0.95, 0.95, 0.93), 0.2)
    body_h = HT - 0.08 - 2 * 0.09
    cyl("body", R, body_h, (0, 0, 0.08 + 0.09 + body_h / 2), shell, "Z", 96, parent=root)
    for z, sgn in ((0.08 + 0.09, -1), (0.08 + 0.09 + body_h, 1)):                    # domed ends
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=24, radius=R)
        for v in list(bm.verts):
            if v.co.z * sgn < -1e-4: bm.verts.remove(v)
        for v in bm.verts: v.co.z *= 0.35
        o = obj_from(bm, f"dome{sgn}", shell, root); o.location = (0, 0, z)
        for p in o.data.polygons: p.use_smooth = True
    cyl("stripe", R + 0.004, 0.06, (0, 0, 0.08 + 0.09 + body_h - 0.12), red, "Z", 96, parent=root)
    for z in (0.08 + 0.09 + 0.02, 0.08 + 0.09 + body_h - 0.02): torus(f"band{z:.2f}", R + 0.002, 0.004, (0, 0, z), steel, "Z", root)
    for k in range(3):                                                               # three legs on a ring
        a = k * 2 * math.pi / 3
        cyl(f"leg{k}", 0.018, 0.14, (math.cos(a) * R * 0.7, math.sin(a) * R * 0.7, 0.07), steel, "Z", 16, parent=root)
        cyl(f"foot{k}", 0.035, 0.01, (math.cos(a) * R * 0.7, math.sin(a) * R * 0.7, 0.005), dark, "Z", 24, parent=root)
    for nm, z in (("in", 0.32), ("out", 0.95), ("loop_out", 0.75), ("loop_in", 0.45)):  # side ports facing the unit (+X)
        y = 0.07 if "loop" in nm else -0.07
        if "loop" in nm: y = -y
        cyl(f"tport_{nm}", 0.02, 0.06, (R + 0.02, y, z), brass, "X", 24, parent=root)
        cyl(f"tnut_{nm}", 0.026, 0.016, (R + 0.045, y, z), brass, "X", 6, 0.002, root)
        e = bpy.data.objects.new(f"tankport_{nm}", None); e.location = (R + 0.06, y, z); e.parent = root; bpy.context.collection.objects.link(e)
    cyl("gauge", 0.045, 0.03, (0, -R - 0.01, 0.62), steel, "Y", 32, 0.004, root)
    cyl("gauge_face", 0.038, 0.004, (0, -R - 0.026, 0.62), glass, "Y", 32, parent=root)
    cube("needle", (0.002, 0.002, 0.03), (0.006, -R - 0.03, 0.628), red, 0, 1, root).rotation_euler = (0, math.radians(-35), 0)
    cyl("relief", 0.012, 0.05, (0.08, 0, HT + 0.02), brass, "Z", 16, parent=root)
    cube("plate", (0.12, 0.003, 0.07), (0, -R - 0.002, 0.42), steel, 0.002, 1, root)
    return root

def export(name, root):
    for o in bpy.data.objects: o.select_set(False)
    def sel(o):
        o.select_set(True)
        for c in o.children: sel(c)
    sel(root)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name), export_format="GLB", use_selection=True, export_apply=True, export_yup=True)

reset(); u = unit(); smooth_all(); export("avitor.glb", u)
reset(); t = tank(); smooth_all(); export("tank.glb", t)
print("done")
