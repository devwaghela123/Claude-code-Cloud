"""Enclosed AVITOR outdoor unit (5 TR, 990 x 460 x 1270 mm, tech sheet) with the v2 stickers applied at real size,
exported as one GLB per sticker family, plus two preview renders each.
   <blender-python> build_machine.py -- <out_dir> [preview=1]
Form follows the original closed CAD renders (camera-solved for the approved desk miniature): corner posts, flat lid,
panels split at 46 % of the height, fan centred in the upper front, coil grille on the upper back, hose connections low on
the left side. Pipes: four insulated stubs with isolation valves (chilled pair above, hot pair below)."""
import bpy, bmesh, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "out"; PREVIEW = (argv[1] != "0") if len(argv) > 1 else True
ONLY = argv[2].split(",") if len(argv) > 2 else None
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
sys.path.insert(0, os.path.join(HERE, ".."))
FAMS = [("F1", "blue_hour", "Blue Hour", 6.0), ("F2", "porcelain", "Porcelain", 10.0), ("F3", "machined_plate", "Machined Plate", 2.0),
        ("F4", "thermal", "Thermal", 14.0), ("F5", "signal", "Signal", 3.0), ("F6", "terracotta", "Terracotta", 8.0),
        ("F7", "instrument", "Instrument", 4.0), ("F8", "editorial_brutalism", "Editorial Brutalism", 0.0)]
SIZES = {"B01": (300, 90), "B02": (220, 110), "B03": (320, 110), "B04": (180, 100), "B05": (180, 110), "B06": (110, 110), "W01": (180, 120),
         "B08": (170, 80), "T01": (170, 125), "T02": (160, 110), "T03": (170, 105), "T04": (170, 105), "T05": (170, 90), "T06": (240, 80),
         "P02": (450, 100), "P03": (450, 100), "P06": (450, 100), "P07": (450, 100), "V01": (100, 50), "V03": (100, 50), "E01": (45, 45)}
SAFETY = {"T02", "T03", "T04", "T05", "T06"}
CIRCLE = {"B06", "E01"}

W, D, H = 0.990, 0.460, 1.270
FOOT, LID = 0.030, 0.040
ZT = H - LID                      # top of the body
SEAM = 0.46 * H
POST, INS = 0.054, 0.004
FX, FZ, FR = -0.05 * H, 0.72 * H, 0.20 * H
YF, YB, XL, XR = -(D / 2 - INS), D / 2 - INS, -(W / 2 - INS), W / 2 - INS

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection

def mat(name, rgb, rough=0.5, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m
M = dict(coat=mat("powder_coat_white", (0.80, 0.79, 0.76), 0.42), post=mat("powder_coat_post", (0.77, 0.76, 0.73), 0.40),
         seam=mat("panel_gap", (0.10, 0.10, 0.11), 0.7), dark=mat("fan_shroud", (0.035, 0.037, 0.04), 0.6),
         blade=mat("fan_blade", (0.22, 0.23, 0.25), 0.45), guard=mat("fan_guard", (0.62, 0.63, 0.65), 0.3, 0.9),
         fin=mat("coil_fins", (0.10, 0.105, 0.11), 0.5, 0.5), grille=mat("coil_grille", (0.62, 0.63, 0.65), 0.35, 0.85),
         rail=mat("foot_rail", (0.12, 0.12, 0.13), 0.6), fit=mat("hose_fitting", (0.86, 0.86, 0.84), 0.35),
         pipe=mat("pipe_steel", (0.55, 0.56, 0.58), 0.35, 0.9), insul=mat("pipe_insulation_nitrile", (0.025, 0.026, 0.028), 0.75),
         brass=mat("valve_brass", (0.72, 0.55, 0.25), 0.3, 1.0), blue=mat("valve_lever_chilled", (0.05, 0.22, 0.70), 0.4),
         red=mat("valve_lever_hot", (0.75, 0.06, 0.06), 0.4))

def obj(name, me, m):
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.data.materials.append(m); return o

def box(name, cx, cy, cz, sx, sy, sz, m, bevel=0.0, seg=4, vert_only=False):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * sx + cx, v.co.y * sy + cy, v.co.z * sz + cz))
    if bevel:
        edges = [e for e in bm.edges if (not vert_only) or abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=seg, affect="EDGES", profile=0.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = bevel > 0
    return obj(name, me, m)

def cyl(name, p0, p1, r, m, seg=48, caps=True):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r, depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts); bmesh.ops.translate(bm, vec=(p0 + p1) / 2, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return obj(name, me, m)

def torus(name, c, axis, R, r, m, seg=96, rseg=12):
    bm = bmesh.new(); verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; ring = []
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            x, z = (R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a)
            ring.append(bm.verts.new((x, r * math.sin(b), z)))
        verts.append(ring)
    for i in range(seg):
        for j in range(rseg):
            bm.faces.new((verts[i][j], verts[(i + 1) % seg][j], verts[(i + 1) % seg][(j + 1) % rseg], verts[i][(j + 1) % rseg]))
    rot = Vector((0, 1, 0)).rotation_difference(Vector(axis)).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts); bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return obj(name, me, m)

# ------------------------------------------------------------------ cabinet (closed)
box("cabinet_panels", 0, 0, (FOOT + ZT) / 2, W - 2 * INS, D - 2 * INS, ZT - FOOT, M["coat"])
for sx in (-1, 1):
    for sy in (-1, 1):
        box(f"corner_post_{sx}{sy}", sx * (W / 2 - POST / 2), sy * (D / 2 - POST / 2), (FOOT + ZT) / 2, POST, POST, ZT - FOOT, M["post"], bevel=0.022, seg=6, vert_only=True)
box("lid", 0, 0, ZT + LID / 2, W + 0.016, D + 0.016, LID, M["coat"], bevel=0.012, seg=5)
for sx in (-1, 1): box(f"foot_rail_{sx}", sx * (W / 2 - 0.07), 0, FOOT / 2, 0.08, D - 0.03, FOOT, M["rail"], bevel=0.004)
g = 0.0035          # panel split, all round
box("seam_front", 0, YF - 0.0004, SEAM, W - 2 * POST, 0.002, g, M["seam"]); box("seam_back", 0, YB + 0.0004, SEAM, W - 2 * POST, 0.002, g, M["seam"])
box("seam_left", XL - 0.0004, 0, SEAM, 0.002, D - 2 * POST, g, M["seam"]); box("seam_right", XR + 0.0004, 0, SEAM, 0.002, D - 2 * POST, g, M["seam"])
for (x, z) in [(-W / 2 + POST + 0.02, SEAM + 0.02), (W / 2 - POST - 0.02, SEAM + 0.02), (-W / 2 + POST + 0.02, ZT - 0.022), (W / 2 - POST - 0.02, ZT - 0.022),
               (-W / 2 + POST + 0.02, SEAM - 0.02), (W / 2 - POST - 0.02, SEAM - 0.02), (-W / 2 + POST + 0.02, FOOT + 0.022), (W / 2 - POST - 0.02, FOOT + 0.022)]:
    cyl("screw", (x, YF, z), (x, YF - 0.0015, z), 0.004, M["guard"], seg=16)

# ------------------------------------------------------------------ fan (front, upper)
cyl("fan_shroud", (FX, YF + 0.001, FZ), (FX, YF - 0.0008, FZ), FR, M["dark"], seg=96)
cyl("fan_hub", (FX, YF - 0.0008, FZ), (FX, YF - 0.02, FZ), 0.045, M["blade"], seg=48)
for k in range(4):
    a = math.radians(k * 90 + 25)
    bm = bmesh.new()
    pts = [(0.05, -0.03), (FR * 0.93, -0.075), (FR * 0.95, 0.06), (0.05, 0.03)]
    vs = [bm.verts.new((FX + math.cos(a) * px - math.sin(a) * pz, YF - 0.006 - 0.004 * (px / FR), FZ + math.sin(a) * px + math.cos(a) * pz)) for px, pz in pts]
    bm.faces.new(vs); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.003)
    me = bpy.data.meshes.new(f"fan_blade_{k}"); bm.to_mesh(me); bm.free(); obj(f"fan_blade_{k}", me, M["blade"])
for i in range(1, 9):
    torus(f"fan_guard_ring_{i}", (FX, YF - 0.022, FZ), (0, 1, 0), FR * (i + 0.4) / 9.0, 0.0022, M["guard"], seg=96, rseg=8)
torus("fan_guard_rim", (FX, YF - 0.022, FZ), (0, 1, 0), FR + 0.006, 0.006, M["guard"])
for a in (45, -45):
    ang = math.radians(a); dx, dz = math.sin(ang) * (FR + 0.03), math.cos(ang) * (FR + 0.03)
    cyl(f"fan_strut_{a}", (FX - dx, YF - 0.024, FZ - dz), (FX + dx, YF - 0.024, FZ + dz), 0.004, M["guard"], seg=12)
    for e in (-1, 1): box("strut_foot", FX + e * dx, YF - 0.006, FZ + e * dz, 0.022, 0.012, 0.022, M["guard"])

# ------------------------------------------------------------------ coil grille (back, upper)
gx0, gx1, gz0, gz1 = -W / 2 + 0.01, W / 2 - POST - 0.005, 0.47 * H, ZT - 0.008
gw, gh = gx1 - gx0, gz1 - gz0
box("coil_fins", (gx0 + gx1) / 2, YB + 0.0006, (gz0 + gz1) / 2, gw, 0.001, gh, M["fin"])
for i in range(16): box(f"grille_v{i}", gx0 + i * gw / 15, YB + 0.007, (gz0 + gz1) / 2, 0.004, 0.012, gh, M["grille"])
for j in range(13): box(f"grille_h{j}", (gx0 + gx1) / 2, YB + 0.007, gz0 + j * gh / 12, gw, 0.012, 0.004, M["grille"])

# ------------------------------------------------------------------ connections (left side): chilled pair above, hot pair below
PIPES = [("chw_supply", -0.09, 0.37 * H, "blue"), ("chw_return", 0.09, 0.37 * H, "blue"), ("hw_supply", -0.09, 0.22 * H, "red"), ("hw_return", 0.09, 0.22 * H, "red")]
RP, RI = 0.0167, 0.0415           # 1" pipe (33 mm OD); insulated OD 83 mm (25 mm nitrile)
X0 = XL
for name, y, z, lever in PIPES:
    cyl(f"{name}_fitting", (X0, y, z), (X0 - 0.03, y, z), 0.034, M["fit"])
    cyl(f"{name}_pipe", (X0 - 0.03, y, z), (X0 - 0.95, y, z), RP, M["pipe"], seg=32)
    cyl(f"{name}_valve_body", (X0 - 0.12, y, z), (X0 - 0.20, y, z), 0.03, M["brass"], seg=32)
    cyl(f"{name}_valve_stem", (X0 - 0.16, y, z + 0.025), (X0 - 0.16, y, z + 0.05), 0.007, M["brass"], seg=16)
    box(f"{name}_valve_lever", X0 - 0.16 - 0.05, y, z + 0.055, 0.12, 0.016, 0.008, M[lever], bevel=0.003)
    cyl(f"{name}_insulation", (X0 - 0.23, y, z), (X0 - 0.95, y, z), RI, M["insul"], seg=64)

# ------------------------------------------------------------------ stickers (decals at real size)
def outline(w, h, r, circle=False, n=10):
    if circle:
        return [(w / 2 * math.cos(2 * math.pi * i / 96), h / 2 * math.sin(2 * math.pi * i / 96)) for i in range(96)]
    r = min(r, w / 2, h / 2); pts = []
    if r <= 0: return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

DECALS = []
def decal_mat(code):
    m = bpy.data.materials.new(f"sticker_{code}"); m.use_nodes = True; m.use_backface_culling = False
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.32
    img = nt.nodes.new("ShaderNodeTexImage"); nt.links.new(img.outputs["Color"], b.inputs["Base Color"])
    return m, img

def flat_decal(code, centre, U, N, radius_mm):
    w, h = (v / 1000 for v in SIZES[code]); r = radius_mm / 1000
    pts = outline(w, h, r, code in CIRCLE)
    c = Vector(centre) + Vector(N) * 0.0009; U = Vector(U); Z = Vector((0, 0, 1)) if abs(Vector(N).z) < 0.9 else Vector((0, 1, 0))
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(c + U * u + Z * v) for u, v in pts]
    f = bm.faces.new(vs)
    if f.normal.dot(Vector(N)) < 0: f.normal_flip()
    for lp in f.loops:
        loc = lp.vert.co - c; lp[uv].uv = (loc.dot(U) / w + 0.5, loc.dot(Z) / h + 0.5)
    me = bpy.data.meshes.new(f"sticker_{code}"); bm.to_mesh(me); bm.free()
    m, img = decal_mat(code); o = obj(f"sticker_{code}", me, m); DECALS.append((code, img)); return o

def pipe_decal(code, x_left, y, z, phi_c, name):
    """sticker wrapped on the insulation: image left at x_left (-X), image top towards larger phi; n(phi) = (0, -cos, sin)"""
    w, h = (v / 1000 for v in SIZES[code]); rd = RI + 0.0012
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    nu, nv = 2, 40; grid = []
    for i in range(nu + 1):
        row = []
        for j in range(nv + 1):
            t = j / nv; phi = phi_c + (t - 0.5) * h / rd
            row.append(bm.verts.new((x_left + w * i / nu, y - rd * math.cos(phi), z + rd * math.sin(phi))))
        grid.append(row)
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uv].uv = (a / nu, b / nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(f"sticker_{code}_{name}"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    m, img = decal_mat(f"{code}_{name}"); o = obj(f"sticker_{code}_{name}", me, m); DECALS.append((code, img)); return o

def place_all(radius):
    rr = lambda code: (radius if code not in SAFETY else radius) if code[0] != "P" else min(radius, 4)
    front, back, left, right = ((0, YF, 0), (1, 0, 0), (0, -1, 0)), ((0, YB, 0), (-1, 0, 0), (0, 1, 0)), ((XL, 0, 0), (0, -1, 0), (-1, 0, 0)), ((XR, 0, 0), (0, 1, 0), (1, 0, 0))
    def at(face, code, u, z):
        o, U, N = face; c = Vector(o) + Vector(U) * u + Vector((0, 0, z)); flat_decal(code, c, U, N, rr(code))
    at(front, "W01", 0.316, 1.08); at(front, "T03", 0.316, 0.72); at(front, "B01", 0.0, 0.50); at(front, "B06", 0.335, 0.135)
    at(left, "B03", 0.0, 1.10); at(left, "B02", 0.0, 0.93); at(left, "B04", 0.0, 0.73); at(left, "T04", 0.0, 0.14)
    at(right, "B05", 0.0, 1.10); at(right, "T02", 0.0, 0.93); at(right, "B08", 0.0, 0.75); at(right, "T01", 0.0, 0.42)
    at(right, "E01", 0.0, 0.30); at(right, "T05", 0.0, 0.16)
    at(back, "T06", 0.0, 0.45); at(back, "V01", 0.30, 0.10)
    xl = X0 - 0.95 + 0.06
    for code, (name, y, z, _) in zip(("P02", "P03", "P06", "P07"), PIPES):
        pipe_decal(code, xl, y, z, math.radians(20) if y < 0 else math.radians(90), name)
    pipe_decal("V03", X0 - 0.31, PIPES[0][1], PIPES[0][2], math.radians(20), "chw_supply")
    pipe_decal("V03", X0 - 0.31, PIPES[2][1], PIPES[2][2], math.radians(20), "hw_supply")

# ------------------------------------------------------------------ preview set-up
def preview_setup():
    scene.render.engine = "CYCLES"; scene.cycles.samples = 28; scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1100, 1250
    scene.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.64, 0.67, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0)); fl = bpy.context.object; fl.name = "PREVIEW_floor"
    fm = mat("PREVIEW_floor", (0.33, 0.33, 0.34), 0.8); fl.data.materials.append(fm)
    for name, loc, e, s in (("PREVIEW_key", (-2.6, -2.8, 3.2), 650, 2.0), ("PREVIEW_fill", (3.0, -1.0, 1.6), 160, 2.5), ("PREVIEW_back", (1.5, 3.0, 2.5), 150, 2.0)):
        l = bpy.data.lights.new(name, "AREA"); l.energy = e; l.size = s; o = bpy.data.objects.new(name, l); col.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("PREVIEW_cam", bpy.data.cameras.new("PREVIEW_cam")); col.objects.link(cam); scene.camera = cam
    return cam

def shoot(cam, loc, tgt, lens, path):
    cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    scene.render.filepath = path; bpy.ops.render.render(write_still=True)

os.makedirs(OUT, exist_ok=True)
place_all(6.0)
cam = preview_setup() if PREVIEW else None
for code_f, key, name, radius in FAMS:
    if ONLY and code_f not in ONLY: continue
    # rebuild the decal outlines for this family's corner radius
    for o in [o for o in col.objects if o.name.startswith("sticker_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    DECALS.clear(); place_all(radius)
    for code, img in DECALS:
        img.image = bpy.data.images.load(os.path.join(TEX, key, f"{code}.jpg"), check_existing=True)
    for o in col.objects: o.hide_render = False
    preview_objs = [o for o in col.objects if o.name.startswith("PREVIEW")]
    for o in col.objects: o.select_set(not o.name.startswith("PREVIEW"))
    fn = os.path.join(OUT, f"AVITOR_5TR_{code_f}_{key}.glb")
    bpy.ops.export_scene.gltf(filepath=fn, export_format="GLB", use_selection=True, export_apply=True, export_image_format="AUTO",
                              export_yup=True, export_cameras=False, export_lights=False)
    print("GLB", fn, round(os.path.getsize(fn) / 1e6, 1), "MB")
    if PREVIEW:
        shoot(cam, (-2.1, -2.45, 1.45), (-0.30, 0, 0.64), 46, os.path.join(OUT, f"preview_{code_f}_{key}_front-left.png"))
        shoot(cam, (2.15, 2.1, 1.45), (0.02, 0, 0.64), 46, os.path.join(OUT, f"preview_{code_f}_{key}_back-right.png"))
print("done")
