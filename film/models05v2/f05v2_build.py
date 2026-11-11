"""Film 05 v2 ("A day at Enrich"), the whole film as ONE Blender scene for Cycles, 1280x720, 60 fps, timed to
film/mg/src/f05/timeline05.json (the recorded Lily voice). Sets live apart in space and in collections whose render
visibility is keyframed per scene; one camera cuts and glides between shots at eye level.
Look targets (docs/research/realism_board): R7 (beauty centre), R1-R6 (light), R15 (station), R17 (outdoor unit).
Usage: blender -b --factory-startup --python f05v2_build.py -- <repo> <cache_dir> <out.blend> [preview]
Writes <out.blend> and <out>.pins.json (2D screen positions of named anchors per frame, for the type layer)."""
import bpy, bmesh, math, json, os, sys, urllib.request, addon_utils
from mathutils import Vector, Euler
args = sys.argv[sys.argv.index("--") + 1:]
REPO, CACHE, OUT = args[0], args[1], args[2]
PREVIEW = len(args) > 3 and args[3] == "preview"
FPS = 60
TL = json.load(open(os.path.join(REPO, "film/mg/src/f05/timeline05.json")))
SC = {s["name"]: s for s in TL["scenes"]}
LIB = os.path.join(REPO, "film/models05v2/lib")
os.makedirs(CACHE, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
F = lambda t: int(round(t * FPS)) + 1                     # seconds -> frame (1-based)

def norm(w): return "".join(c for c in w.lower() if c.isalnum()).replace("avatar", "avitor")
def at(name, word, frac=0.0, li=-1, n=0):
    s = SC[name]; want = [norm(w) for w in (word if isinstance(word, list) else [word])]; c = 0
    for i, v in enumerate(s["vo"]):
        if li >= 0 and i != li: continue
        for w in v.get("words", []):
            x = norm(w["w"])
            if any(x == q or (len(q) >= 4 and x.startswith(q)) for q in want):
                if c == n: return v["start"] + w["s"]
                c += 1
    v = s["vo"][max(0, li)]; return v["start"] + v["dur"] * frac
def lstart(name, i): return SC[name]["vo"][i]["start"]

def fcurves_of(action):
    """Blender 5 stores curves in layered actions (layers > strips > channelbags); older files use action.fcurves"""
    layers = getattr(action, "layers", None)
    if layers:
        for layer in layers:
            for strip in layer.strips:
                for cb in getattr(strip, "channelbags", []): yield from cb.fcurves
    else: yield from getattr(action, "fcurves", [])

# ------------------------------------------------------------------ textures (Poly Haven, CC0), cached
def ph(tex, res="2k"):
    d = os.path.join(CACHE, tex); os.makedirs(d, exist_ok=True)
    files = None
    for kind, key in (("diff", "Diffuse"), ("rough", "Rough"), ("nor", "nor_gl")):
        p = os.path.join(d, f"{kind}.jpg")
        if not os.path.exists(p):
            if files is None:
                files = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{tex}", headers={"User-Agent": "avitor-film/1.0"}), timeout=60).read())
            if key in files:
                u = files[key][res]["jpg"]["url"]
                open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "avitor-film/1.0"}), timeout=120).read())
    return d
def hdri(name):
    p = os.path.join(CACHE, name + "_2k.hdr")
    if not os.path.exists(p):
        files = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{name}", headers={"User-Agent": "avitor-film/1.0"}), timeout=60).read())
        open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(files["hdri"]["2k"]["hdr"]["url"], headers={"User-Agent": "avitor-film/1.0"}), timeout=300).read())
    return p

# ------------------------------------------------------------------ materials
M = {}
def pbr(name, tex, tile=1.0, tint=(1, 1, 1), rough=None, metal=0.0, nstr=0.6, rough_mul=1.0):
    if name in M: return M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1 / tile)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d = ph(tex)
    def img(kind, color):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, f"{kind}.jpg")); t.projection = "BOX"; t.projection_blend = 0.2
        if not color: t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    dt = img("diff", True); mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1
    mix.inputs[6].default_value = (*tint, 1); nt.links.new(dt.outputs["Color"], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    if rough is None and os.path.exists(os.path.join(d, "rough.jpg")):
        rt = img("rough", False); mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = rough_mul
        nt.links.new(rt.outputs["Color"], mm.inputs[0]); nt.links.new(mm.outputs[0], b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rough if rough is not None else 0.5
    if os.path.exists(os.path.join(d, "nor.jpg")):
        nm = img("nor", False); n = nt.nodes.new("ShaderNodeNormalMap"); n.inputs["Strength"].default_value = nstr
        nt.links.new(nm.outputs["Color"], n.inputs["Color"]); nt.links.new(n.outputs["Normal"], b.inputs["Normal"])
    M[name] = m; return m
def flat(name, col, rough=0.5, metal=0.0, emit=None, ek=1.0, alpha=1.0, transmission=0.0, coat=0.0):
    if name in M: return M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = ek
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if transmission: b.inputs["Transmission Weight"].default_value = transmission
    if coat: b.inputs["Coat Weight"].default_value = coat
    M[name] = m; return m
def emission(name, col, k):
    if name in M: return M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*col, 1); e.inputs["Strength"].default_value = k
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); M[name] = m; return m

MARBLE = lambda: pbr("marble_floor", "marble_01", 1.6, (0.98, 0.96, 0.93), rough=0.12, nstr=0.2)
PLASTER = lambda: pbr("plaster", "painted_plaster_wall", 2.0, (0.95, 0.93, 0.89), nstr=0.35)
WALNUT = lambda: pbr("walnut", "wood_table_001", 0.9, (0.75, 0.55, 0.40), nstr=0.4, rough_mul=0.8)
OAK = lambda: pbr("oak", "oak_veneer_01", 0.8, (1, 0.95, 0.88), nstr=0.3)
STONE = lambda: pbr("stone_dark", "concrete_wall_008", 2.0, (0.22, 0.22, 0.23), nstr=0.5)
CONC = lambda: pbr("concrete", "concrete_floor_02", 3.0, (0.75, 0.74, 0.72), nstr=0.5)
ASPH = lambda: pbr("asphalt", "asphalt_02", 4.0, (0.8, 0.8, 0.8), nstr=0.6)
BRASS = lambda: flat("brass", (0.80, 0.60, 0.32), 0.25, 1.0)
BLACKAL = lambda: flat("black_alu", (0.02, 0.02, 0.022), 0.35, 0.8)
GLASS = lambda: flat("glass", (0.95, 0.97, 0.98), 0.02, 0.0, transmission=1.0)
WHITE = lambda: flat("white_satin", (0.88, 0.88, 0.87), 0.35)
GREENTILE = lambda: flat("green_tile", (0.05, 0.16, 0.12), 0.18, coat=0.6)
MIRROR = lambda: flat("mirror", (0.92, 0.93, 0.95), 0.02, 1.0)

# ------------------------------------------------------------------ geometry helpers
COLS = {}
def col(name):
    if name not in COLS:
        c = bpy.data.collections.new(name); scene.collection.children.link(c); COLS[name] = c
    return COLS[name]
def link(o, c): c.objects.link(o); return o
def uvbox(bm, tile=1.0):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co; u, v = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][ax]; l[uv].uv = (u / tile, v / tile)
def box(name, c, x0, y0, z0, x1, y1, z1, m, bevel=0.004):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector(((x0 + x1) / 2 + v.co.x * abs(x1 - x0), (y0 + y1) / 2 + v.co.y * abs(y1 - y0), (z0 + z1) / 2 + v.co.z * abs(z1 - z0)))
    bm.normal_update(); uvbox(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(m)
    if bevel > 0:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 2; md.limit_method = "ANGLE"
    return link(o, c)
def cyl(name, c, r, h, loc, m, axis="Z", segs=48, r2=None, bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(m); o.location = loc
    if axis == "X": o.rotation_euler = (0, math.pi / 2, 0)
    if axis == "Y": o.rotation_euler = (math.pi / 2, 0, 0)
    for p in me.polygons: p.use_smooth = True
    if bevel: md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 2; md.limit_method = "ANGLE"
    return link(o, c)
def plane(name, c, w, h, loc, rot, m):
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, cc in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = cc
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(m)
    o.location = loc; o.rotation_euler = rot; return link(o, c)
def lib(name, c, loc, rz=0.0, fit_h=None, fit_w=None):
    """append an asset from film/models05v2/lib, scale it to a real size, put it on the floor at loc"""
    with bpy.data.libraries.load(os.path.join(LIB, name + ".blend"), link=False) as (a, b): b.objects = list(a.objects)
    root = None
    for o in b.objects:
        if o is None: continue
        c.objects.link(o)
        if o.name.startswith("ASSET_"): root = o
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(cc) for o in b.objects if o and o.type == "MESH" for cc in o.bound_box]
    mn = Vector([min(p[k] for p in pts) for k in range(3)]); mx = Vector([max(p[k] for p in pts) for k in range(3)])
    d = mx - mn; s = fit_h / d.z if fit_h else fit_w / max(d.x, d.y) if fit_w else 1.0
    piv = bpy.data.objects.new("PIV_" + name, None); link(piv, c)
    root.parent = piv; root.location = (-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)
    piv.scale = (s, s, s); piv.location = loc; piv.rotation_euler = (0, 0, rz)
    return piv
def glb(path, c, loc, rz=0.0, s=1.0):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]
    piv = bpy.data.objects.new("PIV_" + os.path.basename(path), None); link(piv, c)
    for o in new:
        for cc in o.users_collection: cc.objects.unlink(o)
        c.objects.link(o)
        if o.parent is None: o.parent = piv
    piv.location = loc; piv.rotation_euler = (0, 0, rz); piv.scale = (s, s, s); return piv, new
def area(name, c, loc, target, size, energy, color=(1, 1, 1), shape="RECTANGLE", sy=None, spread=None):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); l.data.shape = shape; l.data.size = size
    if sy: l.data.size_y = sy
    l.data.energy = energy; l.data.color = color
    if spread: l.data.spread = spread
    l.location = loc; l.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return link(l, c)
def point(name, c, loc, energy, color=(1, 0.85, 0.7), radius=0.05):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); l.data.energy = energy; l.data.color = color; l.data.shadow_soft_size = radius
    l.location = loc; return link(l, c)
def spot(name, c, loc, energy, angle=0.8, color=(1, 0.88, 0.74), target=None):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SPOT")); l.data.energy = energy; l.data.spot_size = angle; l.data.spot_blend = 0.6
    l.data.color = color; l.data.shadow_soft_size = 0.08; l.location = loc
    tgt = Vector(target) if target else Vector(loc) - Vector((0, 0, 1)); l.rotation_euler = (tgt - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return link(l, c)
def anchor(name, loc):
    e = bpy.data.objects.new("PIN_" + name, None); e.location = loc; link(e, col("pins")); return e
LOGO_PNG = os.path.join(REPO, "film/models05v2/enrich_white.png")
def logo_plate(c, height, loc, strength, name="logo"):
    """the real Enrich logo (white letters, pink heart) as a lit plate facing -y; exact, never garbled"""
    img = bpy.data.images.load(LOGO_PNG); w = height * img.size[0] / img.size[1]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Cubic"
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength; nt.links.new(t.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(t.outputs["Alpha"], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0], o_.inputs[0])
    return plane(name, c, w, height, loc, (math.pi / 2, 0, 0), m)
def svg_logo(path, c, height, loc, face_mat, side_mat, depth=0.03, rx=math.pi / 2, color_to=None):
    addon_utils.enable("io_curve_svg")
    before = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=path); new = [o for o in bpy.data.objects if o not in before and o.type == "CURVE"]
    for o in new:
        o.data.extrude = depth / 2; o.data.dimensions = "2D"; o.data.fill_mode = "BOTH"; o.data.materials.clear()
        o.data.materials.append(face_mat)
        for cc in o.users_collection: cc.objects.unlink(o)
        c.objects.link(o)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(cc) for o in new for cc in o.bound_box]
    mn = Vector([min(p[k] for p in pts) for k in range(3)]); mx = Vector([max(p[k] for p in pts) for k in range(3)])
    piv = bpy.data.objects.new("PIV_logo", None); link(piv, c)
    for o in new: o.parent = piv; o.location -= Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, 0))
    s = height / (mx.y - mn.y); piv.scale = (s, s, s); piv.location = loc; piv.rotation_euler = (rx, 0, 0)
    return piv

def geyser(c, loc, rz=0.0, s=1.0, name="geyser"):
    piv = bpy.data.objects.new("PIV_" + name, None); link(piv, c); piv.location = loc; piv.rotation_euler = (0, 0, rz); piv.scale = (s, s, s)
    parts = [cyl(name + "_body", c, 0.2, 0.62, (0, 0, 0), flat("geyser_white", (0.9, 0.9, 0.88), 0.3, coat=0.4), "X", 48, bevel=0.01)]
    for sx in (-1, 1): parts.append(cyl(name + f"_cap{sx}", c, 0.203, 0.04, (sx * 0.31, 0, 0), flat("geyser_grey", (0.55, 0.56, 0.58), 0.35, 0.6), "X", 48, bevel=0.006))
    parts.append(cyl(name + "_dial", c, 0.045, 0.02, (0.16, -0.2, 0.0), flat("dial", (0.08, 0.08, 0.08), 0.4), "Y", 32))
    parts.append(cyl(name + "_led", c, 0.012, 0.01, (-0.16, -0.205, -0.08), emission("geyser_led", (1.0, 0.25, 0.05), 6.0), "Y", 16))
    for dx in (-0.1, 0.1): parts.append(cyl(name + f"_pipe{dx}", c, 0.012, 0.5, (dx, 0.0, -0.42), flat("chrome", (0.8, 0.8, 0.82), 0.15, 1.0), "Z", 16))
    for p_ in parts: p_.parent = piv
    return piv
# ================================================================== SET 1: the salon, its storefront, street and yard
S = col("salon"); XW, YD, ZC = 9.4, 15.0, 3.0
# floor, walls, ceiling (the ceiling stays: it gets ghosted for the x-ray, never removed)
box("floor", S, -XW / 2, 0, -0.05, XW / 2, YD, 0, MARBLE(), 0)
for sx in (-1, 1): box(f"wall{sx}", S, sx * XW / 2, 0, 0, sx * (XW / 2 + 0.2), YD, 3.6, PLASTER(), 0)
box("wall_back", S, -XW / 2, YD, 0, XW / 2, YD + 0.2, 3.6, PLASTER(), 0)
ceil = box("ceiling", S, -XW / 2, 0, ZC, XW / 2, YD, ZC + 0.05, flat("ceiling_white", (0.92, 0.92, 0.91), 0.6), 0)
box("slab", S, -XW / 2 - 0.2, -0.4, 3.6, XW / 2 + 0.2, YD + 0.2, 3.85, CONC(), 0)
# skirting and linear light coves along both long walls (the R7/R8 glow)
for sx in (-1, 1):
    x = sx * XW / 2
    box(f"skirt{sx}", S, x - sx * 0.015, 0, 0, x, YD, 0.09, flat("skirt", (0.85, 0.84, 0.82), 0.4), 0.002)
    box(f"cove{sx}", S, x - sx * 0.35, 0.3, ZC - 0.12, x - sx * 0.33, YD - 0.3, ZC - 0.02, emission("cove", (1.0, 0.86, 0.68), 5.0), 0)
    box(f"cove_lip{sx}", S, x - sx * 0.4, 0.3, ZC - 0.16, x - sx * 0.33, YD - 0.3, ZC - 0.12, flat("ceiling_white", (0.92, 0.92, 0.91), 0.6), 0.003)
# the left wall: walnut slats behind 6 stations; the right wall: a green garden wall (wash side) and plaster
y = 3.0
while y < 10.0:
    box(f"slat{y:.2f}", S, -XW / 2, y, 0.09, -XW / 2 + 0.04, y + 0.035, ZC - 0.2, WALNUT(), 0.002); y += 0.055
# stations: round backlit mirror, floating walnut console with brass edge, the chair, a dryer and products
STATIONS = []
for i in range(5):
    yy = 3.7 + i * 1.3; x0 = -XW / 2 + 0.04
    cyl(f"mirror_halo{i}", S, 0.47, 0.01, (x0 + 0.012, yy, 1.62), emission("halo", (1.0, 0.9, 0.76), 3.5), "X", 96)
    cyl(f"mirror{i}", S, 0.44, 0.012, (x0 + 0.028, yy, 1.62), MIRROR(), "X", 96)
    box(f"console{i}", S, x0, yy - 0.5, 0.74, x0 + 0.42, yy + 0.5, 0.86, WALNUT(), 0.006)
    box(f"console_edge{i}", S, x0 + 0.42, yy - 0.5, 0.74, x0 + 0.43, yy + 0.5, 0.86, BRASS(), 0.002)
    lib("styling_chair", S, (x0 + 1.15, yy, 0), -math.pi / 2, fit_h=1.12)
    lib("hair_dryer", S, (x0 + 0.24, yy + 0.25, 0.86), 0.5, fit_w=0.26)
    lib("shampoo", S, (x0 + 0.2, yy - 0.3, 0.86), 0.0, fit_h=0.2)
    STATIONS.append((x0 + 1.15, yy))
# wash zone: green tiled wall + 3 backwash units + towels shelf; water heaters (old way only)
box("wash_wall", S, 1.2, 10.2, 0, XW / 2, 10.32, ZC, GREENTILE(), 0.002)
BASINS = []
for i in range(3):
    lib("wash_basin", S, (2.0 + i * 0.95, 9.65, 0), math.pi, fit_h=1.0); BASINS.append((2.0 + i * 0.95, 9.65))
HEAT = col("old_heaters")
for i, x in enumerate((2.3, 3.8)): geyser(HEAT, (x, 9.98, 2.15), 0.0, 1.0, f"geyser{i}")
# garden wall (right wall, front half) with planters, and plants about
lib("vertical_garden", S, (XW / 2 - 0.35, 5.5, 0), math.pi / 2, fit_h=2.4)
for k, (x, yy, n, h) in enumerate(((-3.9, 1.0, "monstera_big", 1.5), (3.9, 2.9, "monstera_small", 0.9), (1.0, 10.9, "plant_kit", 1.1), (-0.6, 2.8, "monstera_small", 0.8))):
    lib(n, S, (x, yy, 0), k * 1.3, fit_h=h)
# reception: a marble-clad desk, brass lamp, the Enrich logo lit on the wall behind
box("desk", S, -3.0, 1.6, 0, -1.2, 2.25, 1.05, MARBLE(), 0.01)
box("desk_top", S, -3.05, 1.55, 1.05, -1.15, 2.3, 1.09, WALNUT(), 0.004)
lib("lamp_brass", S, (-2.7, 1.9, 1.09), 0, fit_h=0.42)
box("logo_wall", S, -3.6, 3.0, 0, -0.6, 3.12, ZC, STONE(), 0.004)
ENRICH = os.path.join(REPO, "film/brand/enrich/enrich-ink.svg")
logo_plate(S, 0.62, (-2.1, 2.985, 1.85), 1.6, "logo_inside")
# waiting: leather sofa, side table, pendants
lib("leather_sofa", S, (2.6, 1.2, 0), 0, fit_w=2.1)
lib("side_table", S, (1.2, 1.2, 0), 0, fit_h=0.5)
for k, x in enumerate((-2.6, -1.9)): lib("pendant_rattan", S, (x, 1.9, 2.25), 0, fit_h=0.75)
lib("track_lights", S, (0.0, 6.5, ZC - 0.3), math.pi / 2, fit_w=4.0)
# nail + pedicure (front right by the glass)
lib("pedicure_chair", S, (3.9, 4.0, 0), math.pi / 2, fit_h=1.25)
lib("manicure_table", S, (2.3, 3.6, 0), -math.pi / 2, fit_h=0.78)
# skin room (back right) behind glass, staff door (back left)
box("skin_wall", S, 1.2, 10.32, 0, 1.32, YD, ZC, PLASTER(), 0)
lib("facial_bed", S, (3.2, 12.7, 0), 0, fit_w=1.9)
box("skin_glass", S, 1.32, 11.0, 0.0, 1.34, 13.5, 2.4, GLASS(), 0)
box("staff_door", S, -3.0, YD - 0.03, 0, -2.0, YD, 2.15, WALNUT(), 0.004)
# ceiling units: one-way slim cassettes flush with the ceiling (9) + downlights
CAS = [(-2.6, 4.3), (-2.6, 7.6), (0.6, 4.3), (0.6, 7.6), (2.9, 9.4), (-2.4, 1.6), (2.4, 2.2), (2.9, 12.7), (-2.4, 12.2)]
for i, (x, yy) in enumerate(CAS):
    box(f"cas{i}", S, x - 0.5, yy - 0.18, ZC - 0.012, x + 0.5, yy + 0.18, ZC, flat("cassette", (0.9, 0.9, 0.89), 0.4), 0.003)
    box(f"cas_slot{i}", S, x - 0.44, yy - 0.05, ZC - 0.014, x + 0.44, yy + 0.05, ZC - 0.012, flat("slot", (0.03, 0.03, 0.03), 0.6), 0)
    anchor(f"cas{i}", (x, yy, ZC - 0.1))
for x in (-1.4, 1.6):
    for yy in (2.0, 5.0, 8.0, 11.0, 13.8):
        cyl(f"dl{x}{yy}", S, 0.06, 0.01, (x, yy, ZC - 0.006), emission("downlight", (1, 0.9, 0.78), 25), "Z", 24)
        spot(f"dls{x}{yy}", S, (x, yy, ZC - 0.03), 60, 1.0)
# interior fill (soft) so nothing goes black
for yy in (2.5, 6.5, 10.5, 13.5): area(f"fill{yy}", S, (0, yy, ZC - 0.05), (0, yy, 0), 2.2, 160, (1, 0.9, 0.8))
# storefront: glass in black frames, door, a dark stone fascia with the lit 3D Enrich logo; the shutter
FR = col("front")
for x0, x1 in ((-4.7, -0.75), (0.75, 4.7)): box(f"glass{x0}", FR, x0, -0.02, 0.12, x1, 0.0, 2.95, GLASS(), 0)
for x in (-4.7, -2.7, -0.75, 0.75, 2.7, 4.7): box(f"mull{x}", FR, x - 0.035, -0.07, 0, x + 0.035, 0.02, 3.0, BLACKAL(), 0.003)
for sx in (-1, 1): box(f"door{sx}", FR, sx * 0.02, -0.03, 0, sx * 0.72, -0.01, 2.95, GLASS(), 0)
for sx in (-1, 1): box(f"handle{sx}", FR, sx * 0.06, -0.12, 0.8, sx * 0.095, -0.08, 1.9, BRASS(), 0.006)
box("fascia", FR, -4.9, -0.45, 3.0, 4.9, 0.0, 3.85, STONE(), 0.01)
logo_plate(FR, 0.66, (0.0, -0.455, 3.43), 2.4, "logo_sign")
area("sign_wash", FR, (0, -1.2, 3.9), (0, -0.45, 3.4), 3.0, 60, (1, 0.95, 0.9))
SH = col("shutter"); z = 0.0
while z < 2.95:
    box(f"sh{z:.2f}", SH, -4.75, -0.43, z, 4.75, -0.40, z + 0.075, flat("shutter", (0.6, 0.61, 0.62), 0.35, 1.0), 0.003); z += 0.08
# the building above and the street
UP = col("upper")
box("upper", UP, -XW / 2 - 0.2, -0.3, 3.85, XW / 2 + 0.2, YD + 0.2, 16.0, PLASTER(), 0)
for fl in range(4):
    z0 = 4.3 + fl * 3.0
    for x0 in (-4.0, -1.1, 1.8):
        box(f"win{fl}{x0}", UP, x0, -0.36, z0 + 0.5, x0 + 2.2, -0.3, z0 + 2.2, flat("win", (0.15, 0.2, 0.24), 0.05, 0.4), 0)
        box(f"winlight{fl}{x0}", UP, x0 + 0.1, -0.31, z0 + 0.6, x0 + 2.1, -0.3, z0 + 2.1, emission("winlit", (1, 0.8, 0.55), 0.6 if (fl + int(x0)) % 3 else 0.0), 0)
        box(f"rail{fl}{x0}", UP, x0 - 0.1, -0.9, z0, x0 + 2.3, -0.3, z0 + 0.12, PLASTER(), 0.005)
ST = col("street")
box("pavement", ST, -14, -3.2, -0.05, 14, 0.0, 0.14, CONC(), 0.01)
box("road", ST, -40, -14, -0.1, 40, -3.2, -0.05, ASPH(), 0)
for x in range(-38, 40, 5): box(f"lane{x}", ST, x, -8.7, -0.05, x + 2.4, -8.55, -0.045, flat("paint", (0.85, 0.85, 0.8), 0.6), 0)
for x in (-6.5, 6.5):
    cyl(f"pole{x}", ST, 0.06, 6.0, (x, -2.6, 3.0), BLACKAL(), "Z", 16)
    point(f"street{x}", ST, (x, -2.2, 5.9), 600, (1, 0.75, 0.45), 0.2)
# the yard behind: concrete, compound wall, AVITOR + tank on a plinth, the regular AC unit (old way)
YA = col("yard")
box("yard_floor", YA, -XW / 2 - 0.2, YD + 0.2, -0.05, XW / 2 + 0.2, YD + 4.0, 0, CONC(), 0)
box("yard_wall", YA, -XW / 2 - 0.2, YD + 4.0, 0, XW / 2 + 0.2, YD + 4.2, 2.0, PLASTER(), 0.005)
box("plinth", YA, -3.6, YD + 1.3, 0, -0.4, YD + 2.7, 0.15, CONC(), 0.01)
AV = os.path.join(REPO, "film/models05/out/avitor.glb"); TK = os.path.join(REPO, "film/models05/out/tank.glb")
AVY = col("avitor_yard")
glb(AV, AVY, (-1.5, YD + 2.0, 0.15), math.pi)
glb(TK, AVY, (-3.0, YD + 2.0, 0.15), math.pi)
ODU = col("old_odu")
lib("ac_outdoor", ODU, (2.4, YD + 2.0, 0), math.pi, fit_w=1.3)
yl = point("yard_lamp", YA, (0, YD + 0.4, 3.0), 300, (1, 0.85, 0.65), 0.3)
anchor("avitor_yard", (-2.2, YD + 2.0, 1.6)); anchor("odu", (2.4, YD + 2.0, 1.5)); anchor("heaters", (3.05, 10.1, 2.35))
anchor("styling", (-3.3, 5.6, 2.2)); anchor("wash", (3.0, 9.6, 1.6)); anchor("nail", (3.1, 3.8, 1.5)); anchor("reception", (-2.1, 1.9, 1.5))
anchor("paused", (0.6, 7.6, 2.5))
# x-ray pipework (blue pair to every ceiling unit, red pair to basins / pedicure / washroom) in the ceiling void
PI = col("pipes")
def pipe(name, pts, color, r=0.05, c=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); cu.materials.append(flat("pipe_" + color, {"blue": (0.1, 0.3, 0.95), "red": (0.95, 0.15, 0.08)}[color], 0.25,
        emit={"blue": (0.1, 0.35, 1.0), "red": (1.0, 0.18, 0.06)}[color], ek=1.6)); return link(o, c or PI)
zb, zr = ZC + 0.22, ZC + 0.36
pipe("b_main", [(-1.5, YD + 1.7, 0.7), (-1.5, YD + 1.0, 0.7), (-1.5, YD + 1.0, zb), (-1.5, YD - 0.1, zb), (-0.9, YD - 0.1, zb), (-0.9, 1.2, zb)], "blue")
pipe("b_ret", [(-0.7, 1.2, zb + 0.08), (-0.7, YD - 0.25, zb + 0.08), (-1.3, YD - 0.25, zb + 0.08), (-1.3, YD + 0.9, zb + 0.08), (-1.3, YD + 0.9, 0.55), (-1.3, YD + 1.7, 0.55)], "blue")
for i, (x, yy) in enumerate(CAS):
    pipe(f"b_{i}", [(-0.9, yy - 0.1, zb), (x - 0.1, yy - 0.1, zb), (x - 0.1, yy - 0.1, ZC + 0.05)], "blue", 0.035)
    pipe(f"br_{i}", [(x + 0.1, yy + 0.1, ZC + 0.05), (x + 0.1, yy + 0.1, zb + 0.08), (-0.7, yy + 0.1, zb + 0.08)], "blue", 0.035)
pipe("r_tank", [(-3.0, YD + 1.7, 1.0), (-3.0, YD + 0.9, 1.0), (-3.0, YD + 0.9, zr), (-3.0, YD - 0.15, zr), (0.9, YD - 0.15, zr), (0.9, 3.2, zr)], "red")
for k, (x, yy) in enumerate(BASINS): pipe(f"r_b{k}", [(0.9, yy + 0.35, zr), (x, yy + 0.35, zr), (x, yy + 0.35, 1.0)], "red", 0.035)
pipe("r_pedi", [(0.9, 4.0, zr), (3.9, 4.0, zr), (3.9, 4.0, 0.5)], "red", 0.035)
pipe("r_wc", [(0.9, 13.6, zr), (-2.6, 13.6, zr), (-2.6, 13.6, 1.0)], "red", 0.035)
pipe("r_ret", [(1.1, 3.2, zr + 0.07), (1.1, YD - 0.3, zr + 0.07), (-3.2, YD - 0.3, zr + 0.07), (-3.2, YD + 0.85, zr + 0.07), (-3.2, YD + 0.85, 0.5), (-3.2, YD + 1.7, 0.5)], "red")
# air under the ceiling units: soft light curtains (blue = cool, amber = warm); never dots
AIR = col("air_cool"); WARM = col("air_warm")
def curtain(c, name, x, yy, colr):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "LINEAR"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.pi / 2)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0, 0, 0, 1); ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(gr.outputs["Fac"], ramp.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*colr, 1); em.inputs["Strength"].default_value = 0.9
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.35
    nt.links.new(ramp.outputs["Color"], mul.inputs[0]); nt.links.new(mul.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(mx.outputs[0], o_.inputs[0])
    for k, dx in enumerate((-0.3, 0.0, 0.3)):
        p = plane(f"{name}{k}", c, 0.9, 1.5, (x + dx * 0.4, yy + dx, ZC - 0.78), (math.radians(-12 + 12 * k), 0, 0), m)
        p.visible_shadow = False; p.visible_diffuse = False; p.visible_glossy = False
for i, (x, yy) in enumerate(CAS[:5]):
    curtain(AIR, f"cool{i}", x, yy + 0.25, (0.55, 0.78, 1.0)); curtain(WARM, f"warm{i}", x, yy + 0.25, (1.0, 0.62, 0.3))
# the paused station (safe mode): an amber ring under its ceiling unit + a grey veil over the station area
SAFE = col("safe")
cyl("safe_ring", SAFE, 0.62, 0.02, (0.6, 7.6, ZC - 0.25), emission("amber", (1.0, 0.55, 0.12), 8.0), "Z", 64)

# ================================================================== SET 2: the studio sweep (AVITOR + tank, the old pair, the phone)
STUDIO = Vector((80, 0, 0)); STU = col("studio")
def sweep(c, ctr, w=34, d=12, h=7, r=2.5):
    bm = bmesh.new(); segs = 16; rows = []
    prof = [(0, -d / 2, 0)] + [(0, (d / 2 - r) + r * math.sin(t * math.pi / 2 / segs), r - r * math.cos(t * math.pi / 2 / segs)) for t in range(segs + 1)] + [(0, d / 2, h)]
    for x in (-w / 2, w / 2): rows.append([bm.verts.new((x, y, z)) for _, y, z in prof])
    for i in range(len(prof) - 1): bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    me = bpy.data.meshes.new("sweep"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("sweep", me); me.materials.append(flat("sweep", (0.16, 0.165, 0.17), 0.45))
    for p in me.polygons: p.use_smooth = True
    o.location = ctr; return link(o, c)
sweep(STU, STUDIO)
SAV = col("studio_avitor")
glb(AV, SAV, STUDIO + Vector((0.55, 0.3, 0)), math.radians(20))
glb(TK, SAV, STUDIO + Vector((-0.75, 0.55, 0)), math.radians(20))
area("key", STU, STUDIO + Vector((-3.0, -3.5, 3.5)), STUDIO + Vector((0, 0, 0.7)), 3.0, 900, (1, 0.97, 0.93))
area("fill", STU, STUDIO + Vector((3.5, -2.5, 2.0)), STUDIO + Vector((0, 0, 0.7)), 2.5, 250, (0.92, 0.95, 1.0))
area("rim", STU, STUDIO + Vector((0.5, 3.5, 3.0)), STUDIO + Vector((0, 0, 1.0)), 2.0, 700, (1, 0.9, 0.8))
area("top", STU, STUDIO + Vector((0, 0, 5.0)), STUDIO, 4.0, 300, (1, 1, 1))
anchor("studio_unit", tuple(STUDIO + Vector((0.55, 0.3, 1.45))))
OLD = col("studio_old")
lib("ac_outdoor", OLD, STUDIO + Vector((0.8, 0.4, 0)), math.radians(20), fit_w=1.3)
box("heater_board", OLD, STUDIO.x - 1.6, STUDIO.y + 0.8, 0, STUDIO.x - 0.6, STUDIO.y + 0.9, 2.2, PLASTER(), 0.005)
for k, zz in enumerate((1.15, 1.75)): geyser(OLD, STUDIO + Vector((-1.1, 0.62, zz)), 0.0, 1.0, f"sgeyser{k}")
PH = col("phone")
ph_piv = lib("iphone17", PH, STUDIO + Vector((-0.9, -1.4, 0.0)), math.radians(15), fit_h=0.163)
ph_piv.scale = tuple(v * 5.0 for v in ph_piv.scale); ph_piv.rotation_euler = (math.radians(78), 0, math.radians(15)); ph_piv.location = STUDIO + Vector((-0.9, -1.2, 0.42))

# ================================================================== SET 3: per 1,000 sq ft, two white architectural models
PLATES = Vector((80, -40, 0)); PL = col("plates")
sweep(PL, PLATES, 44, 26, 8, 4)
COPPER = lambda: flat("copper", (0.85, 0.45, 0.25), 0.22, 1.0)
def cpipe(name, pts, r=0.03):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p_, q in zip(sp.points, pts): p_.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); cu.materials.append(COPPER()); return link(o, PL)
def bay(ctr, kind):
    """a real 1,000 sq ft salon bay (8.6 x 10.8 m), cut open from above: 4 stations, 2 basins, 4 ceiling units"""
    W2, D2, H = 4.3, 5.4, 3.0
    X = lambda x: ctr.x + x; Y = lambda y: ctr.y + y
    box(f"bay_floor_{kind}", PL, X(-W2), Y(-D2), 0.0, X(W2), Y(D2), 0.06, MARBLE(), 0)
    box(f"bay_wall_back_{kind}", PL, X(-W2), Y(D2), 0, X(W2), Y(D2) + 0.18, 1.2, PLASTER(), 0)
    box(f"bay_wall_l_{kind}", PL, X(-W2) - 0.18, Y(-D2), 0, X(-W2), Y(D2) + 0.18, H, PLASTER(), 0)
    box(f"bay_wall_r_{kind}", PL, X(W2), Y(-D2), 0, X(W2) + 0.18, Y(D2) + 0.18, 1.2, PLASTER(), 0)
    y = -D2 + 0.6
    while y < D2 - 0.4:
        box(f"bay_slat_{kind}{y:.2f}", PL, X(-W2), Y(y), 0.09, X(-W2) + 0.04, Y(y) + 0.035, H - 0.25, WALNUT(), 0.002); y += 0.055
    for i in range(4):
        yy = -D2 + 1.4 + i * 1.6; x0 = X(-W2) + 0.04
        cyl(f"bay_halo_{kind}{i}", PL, 0.47, 0.01, (x0 + 0.012, Y(yy), 1.62), emission("halo", (1.0, 0.9, 0.76), 3.5), "X", 96)
        cyl(f"bay_mirror_{kind}{i}", PL, 0.44, 0.012, (x0 + 0.028, Y(yy), 1.62), MIRROR(), "X", 96)
        box(f"bay_console_{kind}{i}", PL, x0, Y(yy) - 0.5, 0.74, x0 + 0.42, Y(yy) + 0.5, 0.86, WALNUT(), 0.006)
        lib("styling_chair", PL, (x0 + 1.15, Y(yy), 0.06), -math.pi / 2, fit_h=1.12)
    box(f"bay_tile_{kind}", PL, X(0.9), Y(D2) - 0.12, 0, X(3.5), Y(D2), 2.6, GREENTILE(), 0.002)
    for k in range(2): lib("wash_basin", PL, (X(1.6 + k * 1.1), Y(D2) - 0.7, 0.06), math.pi, fit_h=1.0)
    lib("monstera_big", PL, (X(W2) - 0.6, Y(-D2) + 0.7, 0), 0.4, fit_h=1.4)
    cas = [(-1.6, -2.6), (1.4, -2.6), (-1.6, 1.2), (1.4, 1.6)]
    for j, (cx, cy) in enumerate(cas):
        box(f"bay_cas_{kind}{j}", PL, X(cx) - 0.5, Y(cy) - 0.18, H - 0.24, X(cx) + 0.5, Y(cy) + 0.18, H - 0.2, flat("cassette", (0.9, 0.9, 0.89), 0.4), 0.003)
        box(f"bay_slot_{kind}{j}", PL, X(cx) - 0.44, Y(cy) - 0.05, H - 0.242, X(cx) + 0.44, Y(cy) + 0.05, H - 0.24, flat("slot", (0.03, 0.03, 0.03), 0.6), 0)
    for k_ in range(3): area(f"bay_light_{kind}{k_}", PL, (X(0), Y(-3.2 + k_ * 3.2), H + 0.6), (X(0), Y(-3.2 + k_ * 3.2), 0), 2.6, 260, (1, 0.9, 0.8))
    zp = H + 0.12
    if kind == "old":
        lib("ac_outdoor", PL, (X(W2) + 1.0, Y(0.4), 0), math.pi / 2, fit_w=1.3)
        for j, (cx, cy) in enumerate(cas):          # copper gas lines over the ceiling to every unit
            cpipe(f"gas_{j}", [(X(W2) + 0.45, Y(0.3), 0.9), (X(W2) - 0.25, Y(0.3), 0.9), (X(W2) - 0.25, Y(0.3), zp), (X(W2) - 0.25, Y(cy), zp), (X(cx), Y(cy), zp), (X(cx), Y(cy), H - 0.2)], 0.03)
            cpipe(f"gas2_{j}", [(X(W2) + 0.45, Y(0.5), 0.75), (X(W2) - 0.4, Y(0.5), 0.75), (X(W2) - 0.4, Y(0.5), zp + 0.08), (X(W2) - 0.4, Y(cy) + 0.12, zp + 0.08), (X(cx) + 0.12, Y(cy) + 0.12, zp + 0.08), (X(cx) + 0.12, Y(cy) + 0.12, H - 0.2)], 0.022)
        for k, gx in enumerate((1.6, 2.7)):         # a geyser over each basin, each on its own power point
            geyser(PL, (X(gx), Y(D2) - 0.38, 2.25), 0.0, 1.0, f"bgeyser{k}")
            box(f"bay_socket{k}", PL, X(gx) + 0.42, Y(D2) - 0.14, 1.95, X(gx) + 0.52, Y(D2) - 0.12, 2.05, flat("socket", (0.95, 0.95, 0.94), 0.4), 0.003)
            cpipe(f"cable{k}", [(X(gx) + 0.3, Y(D2) - 0.2, 2.2), (X(gx) + 0.47, Y(D2) - 0.2, 2.2), (X(gx) + 0.47, Y(D2) - 0.15, 2.05)], 0.006)
    else:
        glb(AV, PL, (X(W2) + 1.0, Y(-0.8), 0), math.pi / 2); glb(TK, PL, (X(W2) + 1.0, Y(0.9), 0), math.pi / 2)
        for j, (cx, cy) in enumerate(cas):          # chilled water to every unit (blue), out and back
            pipe(f"wb_{j}", [(X(W2) + 0.5, Y(-0.8), 0.9), (X(W2) - 0.25, Y(-0.8), 0.9), (X(W2) - 0.25, Y(-0.8), zp), (X(W2) - 0.25, Y(cy), zp), (X(cx), Y(cy), zp), (X(cx), Y(cy), H - 0.2)], "blue", 0.04, PL)
        pipe("wr_main", [(X(W2) + 0.7, Y(0.9), 1.1), (X(W2) - 0.45, Y(0.9), 1.1), (X(W2) - 0.45, Y(0.9), zp + 0.1), (X(W2) - 0.45, Y(D2) - 0.3, zp + 0.1), (X(1.6), Y(D2) - 0.3, zp + 0.1)], "red", 0.04, PL)
        for k in range(2): pipe(f"wr_{k}", [(X(1.6 + k * 1.1), Y(D2) - 0.3, zp + 0.1), (X(1.6 + k * 1.1), Y(D2) - 0.3, 1.0)], "red", 0.035, PL)
    anchor(f"plate_{kind}", (ctr.x, ctr.y + 1.0, H + 1.4))
bay(PLATES + Vector((-6.0, 0, 0)), "old"); bay(PLATES + Vector((5.4, 0, 0)), "new")
area("pl_key", PL, PLATES + Vector((-6, -9, 12)), PLATES, 8, 2600, (1, 0.97, 0.93)); area("pl_fill", PL, PLATES + Vector((8, -6, 9)), PLATES, 6, 900, (0.9, 0.95, 1))

# ================================================================== SET 4: seven models, 3 to 20 TR
LINE = Vector((80, 40, 0)); LI = col("lineup")
sweep(LI, LINE, 20, 10, 6, 3)
for k, (x, s) in enumerate(((-4.6, 0.55), (-3.2, 0.65), (-1.75, 0.75), (-0.15, 0.85), (1.55, 0.95), (3.35, 1.05), (5.3, 1.15))):
    glb(AV, LI, LINE + Vector((x, 0, 0)), math.radians(15), s); anchor(f"tr{k}", tuple(LINE + Vector((x, -0.6, 0.0))))
area("li_key", LI, LINE + Vector((-4, -6, 6)), LINE, 5, 1800, (1, 0.97, 0.93)); area("li_rim", LI, LINE + Vector((2, 4, 4)), LINE + Vector((0, 0, 1)), 4, 900)

# ================================================================== world light: morning sky -> night, keyframed per scene
w = bpy.data.worlds.new("world"); scene.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]; env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdri("kloofendal_48d_partly_cloudy_puresky"))
nt.links.new(env.outputs["Color"], bg.inputs["Color"])
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.angle = math.radians(1.5); sun.rotation_euler = (math.radians(52), 0, math.radians(-35)); link(sun, col("sky"))

# ================================================================== the edit: per scene, which sets render, the camera, the state
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); link(cam, scene.collection); scene.camera = cam
cam.data.sensor_width = 36; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0
tgt = bpy.data.objects.new("cam_target", None); link(tgt, scene.collection)
tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
cam.data.dof.focus_object = tgt
ALL = ["salon", "front", "shutter", "upper", "street", "yard", "avitor_yard", "old_odu", "old_heaters", "pipes", "air_cool", "air_warm", "safe",
       "studio", "studio_avitor", "studio_old", "phone", "plates", "lineup"]
SHOTS = []
def shot(name, t0, t1, cam0, tgt0, cam1, tgt1, lens, sets, state):
    SHOTS.append(dict(name=name, f0=F(t0), f1=F(t1) - 1, cam0=cam0, tgt0=tgt0, cam1=cam1, tgt1=tgt1, lens=lens, sets=sets, state=state))
SAL = ["salon", "front", "upper", "street", "yard", "avitor_yard"]
def sc(n): return SC[n]["start"], SC[n]["end"]
s0, s1 = sc("open"); shot("open", s0, s1, (5.5, -11.5, 1.55), (0.0, 0.0, 2.6), (2.2, -6.0, 1.5), (0.0, 0.0, 2.4), 32, SAL + ["shutter"], {"shutter_up": at("open", "open") - 0.3, "sky": 1.0, "inside": 1.0})
s0, s1 = sc("day"); shot("day", s0, s1, (0.9, -1.2, 1.55), (-2.1, 3.0, 1.55), (1.4, 2.0, 1.5), (-3.2, 8.0, 1.15), 24, SAL, {"sky": 1.0, "inside": 1.0, "cool": 0.7})
s0, s1 = sc("oldway"); b = at("oldway", "water", 0.2, 2)
shot("oldway_a", s0, b - 0.15, (4.4, YD + 3.75, 1.65), (2.2, YD + 1.8, 0.85), (4.0, YD + 3.6, 1.55), (2.3, YD + 1.9, 0.85), 22, SAL + ["old_odu"], {"sky": 1.0, "haze": 1.0})
shot("oldway_b", b - 0.15, s1, (0.4, 5.2, 1.6), (3.0, 10.0, 1.7), (0.8, 6.0, 1.55), (3.0, 10.0, 1.75), 26, SAL + ["old_heaters", "old_odu"], {"sky": 1.0, "inside": 1.0})
s0, s1 = sc("twice"); shot("twice", s0, s1, STUDIO + Vector((-3.6, -5.2, 1.5)), STUDIO + Vector((-0.2, 0.5, 0.95)), STUDIO + Vector((-2.8, -4.4, 1.4)), STUDIO + Vector((-0.2, 0.5, 0.95)), 40, ["studio", "studio_old"], {"studio": 1})
s0, s1 = sc("meet"); shot("meet", s0, s1, STUDIO + Vector((-1.6, -5.4, 1.1)), STUDIO + Vector((0.0, 0.4, 0.75)), STUDIO + Vector((-2.6, -4.2, 1.35)), STUDIO + Vector((0.0, 0.4, 0.75)), 45, ["studio", "studio_avitor"], {"studio": 1, "reveal": at("meet", "meet") - 0.3})
s0, s1 = sc("numbers"); shot("numbers", s0, s1, STUDIO + Vector((-2.6, -4.2, 1.35)), STUDIO + Vector((0.6, 0.4, 0.8)), STUDIO + Vector((-1.6, -4.6, 1.2)), STUDIO + Vector((0.7, 0.4, 0.8)), 45, ["studio", "studio_avitor"], {"studio": 1})
s0, s1 = sc("gas"); shot("gas", s0, s1, STUDIO + Vector((-1.9, -1.6, 0.85)), STUDIO + Vector((0.1, 0.35, 0.5)), STUDIO + Vector((-1.6, -1.2, 0.75)), STUDIO + Vector((0.12, 0.35, 0.5)), 40, ["studio", "studio_avitor"], {"studio": 1})
s0, s1 = sc("fit"); t1 = lstart("fit", 1) - 0.3; t2 = lstart("fit", 2) - 0.3
shot("fit_yard", s0, t1, (-4.4, YD + 3.75, 1.65), (-2.2, YD + 1.9, 0.8), (-3.9, YD + 3.6, 1.55), (-2.2, YD + 1.9, 0.8), 22, SAL, {"sky": 1.0})
shot("fit_blue", t1, t2, (5.6, 1.6, 5.0), (-0.4, 7.2, 1.6), (5.0, 3.4, 4.5), (-0.6, 7.8, 1.6), 24, SAL + ["pipes", "air_cool"], {"sky": 1.0, "inside": 0.7, "xray": 1, "blue": 1})
shot("fit_red", t2, s1, (5.0, 3.4, 4.5), (1.0, 9.0, 1.4), (4.2, 6.0, 4.0), (2.0, 10.0, 1.2), 24, SAL + ["pipes", "air_cool"], {"sky": 1.0, "inside": 0.7, "xray": 1, "blue": 1, "red": 1})
s0, s1 = sc("rush"); t2 = at("rush", "harder", 0, 1) - 0.4; t3 = at("rush", "five", 0.1, 2) - 0.3
shot("rush_a", s0, t2, (1.3, 2.2, 1.45), (-3.2, 5.6, 1.1), (1.1, 4.6, 1.45), (-3.3, 7.4, 1.1), 26, SAL + ["air_cool"], {"sky": 1.0, "inside": 1.0, "cool": 1, "dryers": 1})
shot("rush_b", t2, t3, (5.6, 1.6, 5.0), (-0.2, 7.6, 1.6), (4.6, 4.6, 4.4), (1.2, 9.4, 1.4), 24, SAL + ["pipes", "air_cool"], {"sky": 1.0, "inside": 0.7, "xray": 1, "blue": 1, "red": 1})
shot("rush_c", t3, s1, (0.5, 7.2, 1.5), (3.0, 9.6, 1.0), (0.9, 7.8, 1.45), (3.0, 9.7, 1.0), 26, SAL + ["air_cool"], {"sky": 1.0, "inside": 1.0, "cool": 1})
s0, s1 = sc("winter"); shot("winter", s0, s1, (0.8, 2.2, 1.5), (-3.0, 7.0, 1.4), (0.6, 4.0, 1.5), (-3.0, 8.6, 1.4), 24, SAL + ["air_warm"], {"sky": 0.5, "inside": 1.0, "warm": 1, "winter": 1})
s0, s1 = sc("per1000"); shot("per1000", s0, s1, PLATES + Vector((0.6, -17.0, 13.0)), PLATES + Vector((0.7, 0.8, 0.6)), PLATES + Vector((0.9, -15.6, 11.9)), PLATES + Vector((0.8, 0.9, 0.6)), 28, ["plates"], {"studio": 1})
s0, s1 = sc("power"); shot("power", s0, s1, PLATES + Vector((0.9, -15.6, 11.9)), PLATES + Vector((0.8, 0.9, 0.6)), PLATES + Vector((0.7, -18.0, 14.0)), PLATES + Vector((0.8, 1.0, 0.7)), 28, ["plates"], {"studio": 1})
s0, s1 = sc("safe"); shot("safe", s0, s1, (2.6, 3.0, 1.6), (0.2, 7.6, 1.9), (2.4, 4.0, 1.6), (0.2, 7.6, 2.0), 26, SAL + ["air_cool", "safe"], {"sky": 0.35, "inside": 1.0, "cool": 1, "safe": at("safe", "attention", 0.4) - 0.6})
s0, s1 = sc("app"); shot("app", s0, s1, STUDIO + Vector((-3.4, -3.6, 1.2)), STUDIO + Vector((-0.3, 0.4, 0.7)), STUDIO + Vector((-3.0, -3.2, 1.15)), STUDIO + Vector((-0.3, 0.4, 0.7)), 45, ["studio", "studio_avitor"], {"studio": 1})
s0, s1 = sc("sizes"); shot("sizes", s0, s1, LINE + Vector((-0.6, -9.6, 2.4)), LINE + Vector((0.4, 0, 0.75)), LINE + Vector((-0.2, -8.8, 2.1)), LINE + Vector((0.4, 0, 0.75)), 34, ["lineup"], {"studio": 1})
s0, s1 = sc("close"); shot("close", s0, s1 + 0.2, (2.2, -6.0, 1.5), (0.0, 0.0, 2.4), (6.0, -13.0, 1.7), (0.0, 0.0, 3.0), 32, SAL + ["shutter"], {"night": 1, "inside": 0.6, "shutter_down": s0 + 0.6})

def key_vis(c, frame, on):
    for o in list(c.all_objects):
        if o is None: continue
        o.hide_render = not on; o.keyframe_insert("hide_render", frame=frame)
STATE_FRAMES = []
for sh in SHOTS:
    for n in ALL:
        if n in COLS: key_vis(COLS[n], sh["f0"], n in sh["sets"])
    cam.location = sh["cam0"]; cam.keyframe_insert("location", frame=sh["f0"]); tgt.location = sh["tgt0"]; tgt.keyframe_insert("location", frame=sh["f0"])
    cam.location = sh["cam1"]; cam.keyframe_insert("location", frame=sh["f1"]); tgt.location = sh["tgt1"]; tgt.keyframe_insert("location", frame=sh["f1"])
    cam.data.lens = sh["lens"]; cam.data.keyframe_insert("lens", frame=sh["f0"]); cam.data.keyframe_insert("lens", frame=sh["f1"])
STATE_FRAMES = SHOTS
# easing: glides ease in/out; cuts are hard (constant across the shot boundary)
for o in (cam, tgt, cam.data):
    ad = o.animation_data
    if ad and ad.action:
        for fc in fcurves_of(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = "AUTO_CLAMPED"; kp.handle_right_type = "AUTO_CLAMPED"
for o in list(bpy.data.objects):
    ad = getattr(o, "animation_data", None)
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
# cuts: between shots the camera must jump, not glide: hold the end key one frame before the next shot's first key
def keyframe_cut():
    for o in (cam, tgt, cam.data):
        fcs = [fc for fc in fcurves_of(o.animation_data.action) if fc.data_path in ("location", "lens")] if o.animation_data and o.animation_data.action else []
        for fc in fcs:
            kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            for a, b in zip(kps[1::2], kps[2::2]):
                a.interpolation = "CONSTANT"
keyframe_cut()

# state keys: shutter, heaters' glow, sky/night, interior intensity, the ghosted ceiling for the x-ray, safe veil
shut = [o for o in COLS["shutter"].all_objects]
SH_Z = {o.name: o.matrix_world.translation.z for o in shut}
def shutter_at(frame, up):
    for o in shut:
        o.location.z = up * 3.05                     # slides up behind the stone fascia
        o.keyframe_insert("location", index=2, frame=frame)
sh_open = next(s for s in SHOTS if s["name"] == "open"); f_up = F(sh_open["state"]["shutter_up"])
shutter_at(1, 0.0); shutter_at(f_up, 0.0); shutter_at(f_up + 140, 1.0)
for o in shut:
    for fr_, hid in ((f_up + 141, True), (sh_close_f0 if False else 1, False)): pass
sh_close = next(s for s in SHOTS if s["name"] == "close"); f_dn = F(sh_close["state"]["shutter_down"])
shutter_at(sh_close["f0"], 1.0); shutter_at(f_dn, 1.0); shutter_at(f_dn + 200, 0.0)
for o in shut:
    for fr_, hid in ((1, False), (f_up + 141, True), (sh_close["f0"], False)):
        o.hide_render = hid; o.keyframe_insert("hide_render", frame=fr_)
# ghost ceiling + slab for the x-ray shots (the room stays readable, the pipes glow through)
gm = bpy.data.materials.new("ghost"); gm.use_nodes = True; gnt = gm.node_tree; gb = gnt.nodes["Principled BSDF"]
gb.inputs["Base Color"].default_value = (0.92, 0.92, 0.91, 1); gb.inputs["Roughness"].default_value = 0.6
tr_ = gnt.nodes.new("ShaderNodeBsdfTransparent"); mx_ = gnt.nodes.new("ShaderNodeMixShader"); outn = gnt.nodes["Material Output"]
gnt.links.new(gb.outputs[0], mx_.inputs[1]); gnt.links.new(tr_.outputs[0], mx_.inputs[2]); gnt.links.new(mx_.outputs[0], outn.inputs[0])
for o in (bpy.data.objects["ceiling"], bpy.data.objects["slab"]): o.data.materials.clear(); o.data.materials.append(gm)
fac = mx_.inputs["Fac"]
for sh in SHOTS:
    fac.default_value = 1.0 if sh["state"].get("xray") else 0.0; fac.keyframe_insert("default_value", frame=sh["f0"])
XR = [bpy.data.objects["slab"]] + [o for o in COLS["upper"].all_objects]
for sh in SHOTS:   # the slab and the building above disappear for the x-ray (camera above the roof)
    for o in XR:
        o.hide_render = bool(sh["state"].get("xray")) or ("upper" not in sh["sets"] and o.name != "slab"); o.keyframe_insert("hide_render", frame=sh["f0"])
# light per shot: sky strength, sun, interior multipliers via the world and the emission materials
for sh in SHOTS:
    st = sh["state"]; night = st.get("night", 0); studio = st.get("studio", 0)
    bg.inputs["Strength"].default_value = 0.02 if studio else (0.08 if night else st.get("sky", 1.0) * (0.55 if st.get("winter") else 1.0))
    bg.inputs["Strength"].keyframe_insert("default_value", frame=sh["f0"])
    sun.data.energy = 0.0 if (studio or night) else (1.6 if st.get("winter") else 3.2); sun.data.keyframe_insert("energy", frame=sh["f0"])
    sun.data.color = (0.82, 0.9, 1.0) if st.get("winter") else (1.0, 0.93, 0.84); sun.data.keyframe_insert("color", frame=sh["f0"])
for fc in (scene.world.node_tree.animation_data.action.fcurves if scene.world.node_tree.animation_data and hasattr(scene.world.node_tree.animation_data.action, "fcurves") else []):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

# every per-shot value switches at the cut, never drifts within a shot: CONSTANT on all state keys
def _const(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action: return
    for fc in fcurves_of(ad.action):
        if idb == cam or idb == tgt or idb == cam.data: continue
        if fc.data_path.startswith("location") and idb.name.startswith("sh"): continue     # the shutter glides
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
for o in bpy.data.objects: _const(o)
for l in bpy.data.lights: _const(l)
for m in bpy.data.materials:
    if m.node_tree: _const(m.node_tree)
if scene.world.node_tree: _const(scene.world.node_tree)
# ------------------------------------------------------------------ render settings (Cycles, 720p60, denoised)
r = scene.render; scene.render.engine = "CYCLES"; r.resolution_x, r.resolution_y = (640, 360) if PREVIEW else (1280, 720); r.resolution_percentage = 100
r.fps = FPS; scene.frame_start = 1; scene.frame_end = F(TL["total"]) - 1
cy = scene.cycles; cy.samples = 24 if PREVIEW else 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02; cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6
cy.sample_clamp_indirect = 8.0; cy.seed = 0; cy.use_animated_seed = False; cy.caustics_reflective = False; cy.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.35
scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"; scene.view_settings.exposure = 0.0
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 94
if os.environ.get("PACK") == "1": bpy.ops.file.pack_all()
for o in bpy.data.objects:
    if o.type == "LIGHT": o.visible_camera = False
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)

# ------------------------------------------------------------------ pins: 2D screen position (0..1280, 0..720) of every anchor, every 2nd frame
from bpy_extras.object_utils import world_to_camera_view
pins = {}
for o in COLS["pins"].objects:
    pins[o.name[4:]] = []
for f in range(1, scene.frame_end + 1, 2):
    scene.frame_set(f)
    for o in COLS["pins"].objects:
        v = world_to_camera_view(scene, cam, o.matrix_world.translation)
        pins[o.name[4:]].append([round(v.x * 1280, 1), round((1 - v.y) * 720, 1), round(v.z, 2)])
json.dump({"step": 2, "frames": scene.frame_end, "pins": pins, "shots": [{k: v for k, v in s.items() if k in ("name", "f0", "f1")} for s in SHOTS]},
          open(OUT + ".pins.json", "w"))
print("BUILT", OUT, "frames", scene.frame_end, "objects", len(bpy.data.objects))
