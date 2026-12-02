"""AVITOR for Hotels v3 (2 Dec 2026): a process film, written fresh for this film on the canonical stack only
(std + archkit + lookdev + mep). No code or sets from earlier films.

Sets: the lobby (walk-in), the guest corridor + room + bathroom (walkthrough; an x-ray ceiling shows the water at work),
the service riser, the basement boiler room (today's way), the roof court (today's outdoor units vs AVITOR + tanks),
the machine in a studio (closed / opened), the spa pool + hot tub, the kitchen pot-wash, and the hotel laundry.
Water moves in every pipe, steam rises, fans spin, doors slide. Picture only: titles, voice and music go on in the cut.

  python film/hotel/v3/film_v3.py -- --shot H01 --frames 1-120 --out <dir> [--res 1920] [--spp 24] [--fps 60] [--mid]
  python film/hotel/v3/film_v3.py -- --list
Same CLI as film/tools/modal_hotel_film.py expects (job "script": "film/hotel/v3/film_v3.py").
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for _p in ("assets/standard/_lib", "assets/standard/arch_kit", "film/lib"):
    _fp = os.path.join(REPO, _p)
    if _fp not in sys.path:
        sys.path.insert(0, _fp)
os.environ.setdefault("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")
CACHE = os.environ["AVITOR_WORK_DIR"]

import archkit as K     # noqa: E402
import lookdev          # noqa: E402
import mep              # noqa: E402
import std              # noqa: E402

sc = std.reset()
C = sc.collection
K.reset_materials()
KM = K.mats()
mep.reset()
HDRI_DIR = os.path.join(REPO, "assets", "library", "polyhaven", "hdri")
FPS = 60
FLOWS = []          # (phase ADD node, speed m/s, wavelength m, material)
ANIM = []           # callables(n) after the shot length is known
MISSING = []
_LIB = {}


# ====================================================================================================== basics
def coll(name):
    c = bpy.data.collections.new(name)
    C.children.link(c)
    return c


def asset(c, a, root, name, loc, rz=0.0):
    """Instance a standard asset variant from its .blend at loc, turned rz degrees."""
    if root not in _LIB:
        _LIB[root] = std.load_variant(os.path.join(REPO, "assets", "standard", a, a + ".blend"), root, "L_" + root)
    return std.place(_LIB[root], name, loc, rot_z=math.radians(rz), parent_coll=c)


def port_of(inst, prefix):
    """World position + outward direction of a port empty inside an instanced variant."""
    lib = inst.instance_collection
    for o in lib.objects:
        if o.name.split(".")[0] == prefix or o.name.startswith(prefix + "."):
            Mw = inst.matrix_world @ Matrix.Translation(-lib.instance_offset) @ std.world_of(o)
            d = (Mw.to_3x3() @ Vector((0, 0, -1))).normalized()
            return Mw.translation.copy(), d
    raise KeyError(prefix)


def prop(c, model, name, loc, rz=0.0, s=1.0):
    for p in (os.path.join(REPO, "assets", "library", "polyhaven", "models", model, model + ".blend"),
              os.path.join(CACHE, "ph", "models", model, model + ".blend")):
        if os.path.exists(p):
            return std.load_polyhaven_blend(p, c, name, loc=loc, rot_z_deg=rz, scale=s, ground_z=loc[2])
    MISSING.append(model)
    return None


def light(c, name, kind, loc, energy, temp, size=0.1, size_y=None, target=None, cam=False):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    if kind == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size
        ld.size_y = size_y if size_y is not None else size
    elif kind in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    ld.use_nodes = True
    nt = ld.node_tree
    bb = nt.nodes.new("ShaderNodeBlackbody")
    bb.inputs["Temperature"].default_value = temp
    nt.links.new(bb.outputs["Color"], nt.nodes["Emission"].inputs["Color"])
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = cam
    c.objects.link(o)
    return o


def emit(name, rgb, strength):
    return std._principled(name, rgb, rough=0.5, emis=rgb, emis_s=strength, noise=0.0, unclamped=True)


def ball(c, name, r, loc, mat, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=max(8, seg // 2))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    for cc in list(o.users_collection):
        cc.objects.unlink(o)
    c.objects.link(o)
    return o


def box(c, name, lo, hi, mat, bev=0.0):
    return K.box(c, name, lo, hi, mat, bev)


def rb(c, name, size, loc, mat, bev=0.02, rot=(0, 0, 0)):
    return std.rbox(name, size, loc, mat=mat, bev=bev, rot=rot, coll=c)


def cyl(c, name, r, a, b, mat, v=32):
    return K.cyl(c, name, r, a, b, mat, v)


def dl(c, tag, pts, z, power=60.0, temp=3200.0, ies="downlight_36deg.ies"):
    for k, (x, y) in enumerate(pts):
        lookdev.add_recessed_downlight(f"{tag}_DL{k}", (x, y, z), ies, power=power, temp_k=temp, coll=c)


def kf_linear(idb):
    ad = getattr(idb, "animation_data", None)
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


# ====================================================================================================== palette
def pbr(name, tex, uv, tint, alb, rough=(0.4, 0.8), nstr=0.25, sat=0.2, **kw):
    return std.pbr_mat(name, tex_id=tex, uv_scale=(uv, uv), base_tint=tint, target_albedo=alb, sat_mult=sat,
                       rough_to=rough, normal_strength=nstr, **kw)


P = {
    "wall":     pbr("v3_wall", "white_plaster_02", 0.6, (0.97, 0.955, 0.93), 0.62, (0.70, 0.92), 0.12, 0.05),
    "wall_warm": pbr("v3_wall_warm", "painted_plaster_wall", 0.6, (0.93, 0.88, 0.82), 0.48, (0.70, 0.92), 0.15, 0.25),
    "plaster_dk": pbr("v3_plaster_dk", "plaster_grey_04", 0.5, (0.80, 0.80, 0.80), 0.22, (0.65, 0.90), 0.25, 0.1),
    "stone":    pbr("v3_travertine", "Travertine009", 0.55, (0.96, 0.92, 0.86), 0.50, (0.35, 0.70), 0.28, 0.25),
    "marble":   pbr("v3_marble", "marble_01", 0.6, (0.97, 0.97, 0.96), 0.66, (0.10, 0.25), 0.10, 0.05, coat=0.25),
    "marble_dk": pbr("v3_marble_dk", "marble_01", 0.7, (0.38, 0.38, 0.40), 0.10, (0.12, 0.28), 0.12, 0.1, coat=0.3),
    "oak":      pbr("v3_oak", "oak_veneer_01", 0.6, (0.96, 0.92, 0.86), 0.36, (0.30, 0.50), 0.22, 0.4, coat=0.1),
    "walnut":   pbr("v3_walnut", "fine_grained_wood", 0.7, (0.85, 0.78, 0.72), 0.10, (0.28, 0.46), 0.22, 0.3, coat=0.15),
    "linen":    pbr("v3_linen", "rough_linen", 1.3, (0.99, 0.985, 0.97), 0.74, (0.82, 0.96), 0.3, 0.05, sheen=0.6),
    "boucle":   pbr("v3_boucle", "wool_boucle", 1.0, (0.94, 0.91, 0.86), 0.55, (0.85, 0.98), 0.4, 0.15, sheen=0.7),
    "terrazzo": pbr("v3_terrazzo", "terrazzo_tiles", 0.6, (0.95, 0.95, 0.94), 0.50, (0.22, 0.42), 0.18, 0.1),
    "pavers":   pbr("v3_pavers", "concrete_pavers_02", 0.5, (0.94, 0.93, 0.91), 0.40, (0.55, 0.85), 0.4, 0.1),
    "rect_pav": pbr("v3_rect_pav", "rectangular_paving", 0.45, (0.92, 0.90, 0.88), 0.36, (0.55, 0.85), 0.4, 0.1),
    "concrete": pbr("v3_concrete", "concrete_wall_006", 0.45, (0.92, 0.91, 0.90), 0.34, (0.55, 0.85), 0.35, 0.1),
    "grass":    pbr("v3_grass", "leafy_grass", 0.25, (0.72, 0.85, 0.58), 0.16, (0.75, 0.96), 0.6, 1.0),
    "sand":     pbr("v3_render", "beige_wall_001", 0.4, (0.96, 0.94, 0.90), 0.58, (0.55, 0.85), 0.18, 0.1),
    "carpet":   std._principled("v3_carpet", (0.15, 0.16, 0.17), rough=0.95, sheen=0.5, noise=0.06),
    "fabric_g": std._principled("v3_fabric_grey", (0.30, 0.31, 0.33), rough=0.9, sheen=0.8, noise=0.05),
    "fabric_t": std._principled("v3_fabric_teal", (0.02, 0.17, 0.19), rough=0.8, sheen=0.9, noise=0.05),
    "fabric_o": std._principled("v3_fabric_ochre", (0.42, 0.26, 0.07), rough=0.8, sheen=0.9, noise=0.05),
    "leather":  std._principled("v3_leather", (0.12, 0.07, 0.045), rough=0.5, coat=0.1, noise=0.04),
    "black":    std._principled("v3_black", (0.025, 0.025, 0.027), rough=0.35, noise=0.02),
    "screen":   std._principled("v3_tv", (0.01, 0.01, 0.012), rough=0.08, coat=0.6, noise=0.0),
    "sheer":    std._principled("v3_sheer", (0.96, 0.96, 0.95), rough=0.7, trans=0.82, noise=0.03),
    "drape":    std._principled("v3_drape", (0.44, 0.41, 0.37), rough=0.9, sheen=0.6, noise=0.05),
    "ceramic":  std._principled("v3_ceramic", (0.86, 0.86, 0.84), rough=0.15, coat=0.4, noise=0.01),
    "tile_w":   std._principled("v3_tile_white", (0.80, 0.81, 0.80), rough=0.2, coat=0.3, noise=0.03),
    "quarry":   std._principled("v3_quarry", (0.28, 0.27, 0.26), rough=0.6, noise=0.06),
    "pool":     std._principled("v3_pool_tile", (0.38, 0.60, 0.62), rough=0.22, coat=0.4, noise=0.05),
    "brass":    std.metal_mat("v3_brass", "#B08D57", rough=0.28, metallic=1.0, bump_str=0.01),
    "bronze":   std.metal_mat("v3_bronze", "#2B2824", rough=0.32, metallic=0.85, bump_str=0.012),
    "steel":    std.metal_mat("v3_steel", "#B4B8BC", rough=0.22, metallic=1.0, bump_str=0.015),
    "galv":     std.metal_mat("v3_galv", "#9EA3A7", rough=0.42, metallic=0.9, bump_str=0.02),
    "copper":   std.metal_mat("v3_copper", "#B87333", rough=0.30, metallic=1.0, bump_str=0.01),
    "glass":    KM["glass"],
    "lamp":     emit("v3_lamp", (1.0, 0.86, 0.68), 4.0),
    "cove":     emit("v3_cove", (1.0, 0.82, 0.60), 3.0),
    "window_lit": emit("v3_win_lit", (1.0, 0.80, 0.55), 1.6),
    "plenum":   std._principled("v3_plenum", (0.03, 0.03, 0.032), rough=0.9, noise=0.0),
}


def art_png(name, seed):
    """A simple abstract canvas, generated here (no stock images)."""
    import tempfile
    p = os.path.join(tempfile.gettempdir(), f"v3_art_{name}.png")
    if not os.path.exists(p):
        import numpy as np
        rnd = random.Random(seed)
        h, w = 600, 450
        img = np.ones((h, w, 4), np.float32)
        img[..., :3] = (0.93, 0.90, 0.85)
        cols = [(0.72, 0.42, 0.26), (0.20, 0.30, 0.32), (0.85, 0.70, 0.45), (0.36, 0.40, 0.30)]
        yy, xx = np.mgrid[0:h, 0:w]
        for k in range(3):
            cx, cy, r = rnd.uniform(80, 370), rnd.uniform(120, 480), rnd.uniform(60, 150)
            m = (xx - cx) ** 2 + (yy - cy) ** 2 < r * r if k != 1 else (abs(xx - cx) < r) & (abs(yy - cy) < r * 0.6)
            img[m, :3] = cols[(seed + k) % 4]
        im = bpy.data.images.new(f"v3art_{name}", w, h, alpha=True)
        im.pixels = img[::-1].ravel()
        im.filepath_raw = p
        im.file_format = "PNG"
        im.save()
    return p


def frame_art(c, name, loc, w, h, rz, seed):
    """A framed canvas on a wall; rz: 0 faces -Y, 90 faces +X ..."""
    r = math.radians(rz)
    fx, fy = -math.sin(r), -math.cos(r)
    x, y, z = loc
    o = rb(c, f"{name}_Frame", (w + 0.06, 0.03, h + 0.06), (x - fx * 0.015, y - fy * 0.015, z), P["bronze"], 0.004, (0, 0, r))
    std.image_plane(f"{name}_Canvas", art_png(name, seed), w, h, (x + fx * 0.002, y + fy * 0.002, z), rot=(math.pi / 2, 0, r))
    return o


def city(c, x0, x1, y0, y1, z0=-0.3, seed=3, hmin=10.0, hmax=36.0, lit=0.0):
    rnd = random.Random(seed)
    win = emit(f"v3_citywin{seed}", (1.0, 0.78, 0.52), lit) if lit else KM["glass"]
    x = x0
    while x < x1:
        w, d, h = rnd.uniform(14, 30), rnd.uniform(12, 22), rnd.uniform(hmin, hmax)
        y = rnd.uniform(y0, y1)
        box(c, f"City{seed}_{int(x)}", (x, y, z0), (x + w, y + d, z0 + h), P["sand"] if rnd.random() < 0.6 else P["stone"])
        for fz in range(1, int(h / 3.4)):
            box(c, f"City{seed}_{int(x)}_b{fz}", (x + 0.6, y - 0.05, z0 + fz * 3.4 + 0.9), (x + w - 0.6, y, z0 + fz * 3.4 + 2.5),
                win if (lit and rnd.random() < 0.55) else KM["glass"])
        x += w + rnd.uniform(4, 14)


# ====================================================================================================== moving things
def flow_mat(name, kind, flow, lam=0.8, v=0.6, amp=0.6):
    """Water that visibly moves: a soft band travels along the pipe ('flow' UV = metres along the run)."""
    key = f"v3flow_{name}"
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    base, band, em = {"cold": ("#163C69", "#8CC4F2", (0.35, 0.70, 1.0, 1)),
                      "hot": ("#7A1D18", "#F09A7C", (1.0, 0.36, 0.12, 1)),
                      "copper": ("#8A5432", "#F2B07A", (1.0, 0.55, 0.25, 1))}[kind]
    b.inputs["Roughness"].default_value = 0.34
    b.inputs["Coat Weight"].default_value = 0.25
    if kind == "copper":
        b.inputs["Metallic"].default_value = 0.85
    uv = N.new("ShaderNodeUVMap")
    uv.uv_map = "flow"
    sp = N.new("ShaderNodeSeparateXYZ")
    L.new(uv.outputs["UV"], sp.inputs["Vector"])
    mu = N.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = (1.0 if flow == "S" else -1.0) / lam
    L.new(sp.outputs["X"], mu.inputs[0])
    ad = N.new("ShaderNodeMath")
    ad.operation = "ADD"
    L.new(mu.outputs[0], ad.inputs[0])
    fr = N.new("ShaderNodeMath")
    fr.operation = "FRACT"
    L.new(ad.outputs[0], fr.inputs[0])
    rp = N.new("ShaderNodeValToRGB")
    rp.color_ramp.interpolation = "EASE"
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0, 0, 0, 1)
    e[1].position, e[1].color = 0.62, (0, 0, 0, 1)
    e.new(0.86).color = (1, 1, 1, 1)
    e.new(0.97).color = (0, 0, 0, 1)
    L.new(fr.outputs[0], rp.inputs["Fac"])
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (*std._srgb(base), 1)
    mx.inputs["B"].default_value = (*std._srgb(band), 1)
    L.new(rp.outputs["Color"], mx.inputs["Factor"])
    L.new(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = em
    eg = N.new("ShaderNodeMath")
    eg.operation = "MULTIPLY"
    eg.inputs[1].default_value = amp
    L.new(rp.outputs["Color"], eg.inputs[0])
    L.new(eg.outputs[0], b.inputs["Emission Strength"])
    FLOWS.append((ad, v, lam, m))
    return m


def animate_flows(n):
    for ad, v, lam, m in FLOWS:
        i = ad.inputs[1]
        i.default_value = 0.0
        i.keyframe_insert("default_value", frame=1)
        i.default_value = -v * ((n - 1) / FPS) / lam
        i.keyframe_insert("default_value", frame=n)
        kf_linear(m.node_tree)


def tube(c, name, pts, r, mat, bend=None):
    path = mep.fillet([Vector(p) for p in pts], bend or max(r * 3.0, 0.06))
    ob, _ = mep.sweep(name, c, path, r, mat)
    return ob


def vol_mat(name, col, density, rise=0.3, scale=2.6, emission=0.0, ecol=None, aniso=0.2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    vo = N.new("ShaderNodeVolumePrincipled")
    vo.inputs["Color"].default_value = (*col, 1)
    vo.inputs["Anisotropy"].default_value = aniso
    if emission:
        vo.inputs["Emission Strength"].default_value = emission
        vo.inputs["Emission Color"].default_value = (*(ecol or col), 1)
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 3.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    gr = N.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    L.new(tc.outputs["Object"], gr.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.45
    cr.color_ramp.elements[1].position = 0.75
    L.new(nz.outputs["Fac"], cr.inputs["Fac"])
    m1 = N.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    L.new(cr.outputs["Color"], m1.inputs[0])
    L.new(gr.outputs["Fac"], m1.inputs[1])
    m2 = N.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m2.inputs[1].default_value = density * 14.0          # noise ramp x falloff average ~0.05: this makes `density` read as intended
    L.new(m1.outputs[0], m2.inputs[0])
    L.new(m2.outputs[0], vo.inputs["Density"])
    L.new(vo.outputs["Volume"], out.inputs["Volume"])

    def anim(n, mp=mp, nt=nt):
        mp.inputs["Location"].default_value = (0, 0, 0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=1)
        mp.inputs["Location"].default_value = (0, 0, -rise * n / FPS)
        mp.inputs["Location"].keyframe_insert("default_value", frame=n)
        kf_linear(nt)
    ANIM.append(anim)
    return m


def blob(c, name, center, size, mat):
    o = ball(c, name, 1.0, center, mat, 24)
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    return o


def steam(c, name, center, size, density=0.5):
    return blob(c, name, center, size, vol_mat(name + "_M", (0.96, 0.97, 0.98), density, rise=0.35, scale=3.0))


def water(name, tint=(0.82, 0.94, 0.95), wave=1.4, speed=0.3):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Transmission Weight"].default_value = 1.0
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = wave
    nz.inputs["Detail"].default_value = 4.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    bu = N.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.22
    bu.inputs["Distance"].default_value = 0.02
    L.new(nz.outputs["Fac"], bu.inputs["Height"])
    L.new(bu.outputs["Normal"], b.inputs["Normal"])

    def anim(n, nz=nz, nt=nt):
        nz.inputs["W"].default_value = 0.0
        nz.inputs["W"].keyframe_insert("default_value", frame=1)
        nz.inputs["W"].default_value = speed * n / FPS
        nz.inputs["W"].keyframe_insert("default_value", frame=n)
        kf_linear(nt)
    ANIM.append(anim)
    return m


def flicker(o, base, amp=0.3, seed=1):
    rnd = random.Random(seed)

    def anim(n, o=o):
        for f in range(1, n + 1, 5):
            o.data.energy = base * (1.0 + amp * (rnd.random() - 0.5) * 2)
            o.data.keyframe_insert("energy", frame=f)
    ANIM.append(anim)


def rain(c, name, head, floor_z, n=12, r=0.12):
    for k in range(n):
        a = 2 * math.pi * k / n + 0.3 * (k % 2)
        rr = r * (0.35 + 0.65 * ((k * 5) % 4) / 3)
        lookdev.add_water_stream_and_steam(c, f"{name}{k}", (head[0] + rr * math.cos(a), head[1] + rr * math.sin(a), head[2]),
                                           floor_z, stream_r=0.0026, steam_density=0.0)


def spin_fans():
    n = 0
    for o in bpy.data.objects:
        if o.type == "EMPTY" and o.name.split(".")[0] in ("fan", "fan_spin"):
            if o.name.split(".")[0] == "fan":
                o.rotation_mode = "ZXY"
            o.driver_remove("rotation_euler", 2)
            d = o.driver_add("rotation_euler", 2).driver
            d.type = "SCRIPTED"
            d.expression = "0.30*frame"
            n += 1
    return n


def tank_clean():
    """Our tanks carry no printed capacity and no (R) wordmark."""
    lc = bpy.data.collections.get("L_STD_hw_tank__L500_PLANT")
    if lc:
        for o in lc.all_objects:
            if o.name.split(".")[0] in ("band_capacity", "band_capacity_b", "wordmark"):
                o.hide_render = True


# ====================================================================================================== furniture
def bed(c, tag, x0, yc, z=0.0, rz=0.0, w=1.9, accent=None):
    """A hotel king bed against a wall at x0 (headboard), lying along +X."""
    box(c, f"{tag}_Head", (x0, yc - w / 2 - 0.1, z + 0.25), (x0 + 0.09, yc + w / 2 + 0.1, z + 1.35), P["fabric_g"], 0.02)
    box(c, f"{tag}_Base", (x0 + 0.09, yc - w / 2, z), (x0 + 2.2, yc + w / 2, z + 0.32), P["walnut"], 0.01)
    rb(c, f"{tag}_Matt", (2.1, w, 0.26), (x0 + 1.15, yc, z + 0.45), P["linen"], 0.05)
    rb(c, f"{tag}_Duvet", (1.55, w + 0.06, 0.08), (x0 + 1.42, yc, z + 0.60), P["linen"], 0.035)
    rb(c, f"{tag}_Runner", (0.5, w + 0.08, 0.03), (x0 + 1.85, yc, z + 0.655), accent or P["fabric_t"], 0.012)
    for k, dy in enumerate((-w / 4, w / 4)):
        rb(c, f"{tag}_Pillow{k}", (0.32, 0.68, 0.17), (x0 + 0.33, yc + dy, z + 0.72), P["linen"], 0.07)
        rb(c, f"{tag}_Cush{k}", (0.16, 0.42, 0.30), (x0 + 0.56, yc + dy * 0.8, z + 0.74), accent or P["fabric_t"], 0.06, (0, math.radians(-12), 0))


def nightstand(c, tag, x, y, z=0.0, lit=True):
    box(c, f"{tag}_NS", (x - 0.24, y - 0.24, z), (x + 0.24, y + 0.24, z + 0.52), P["walnut"], 0.006)
    box(c, f"{tag}_NSdr", (x + 0.236, y - 0.2, z + 0.3), (x + 0.245, y + 0.2, z + 0.32), P["brass"])
    cyl(c, f"{tag}_LampB", 0.07, (x, y, z + 0.52), (x, y, z + 0.82), P["ceramic"], 24)
    shade = std._principled(f"{tag}_shade", (0.95, 0.90, 0.80), rough=0.8, trans=0.5, emis=(1.0, 0.82, 0.6), emis_s=1.2 if lit else 0.0)
    cyl(c, f"{tag}_Shade", 0.16, (x, y, z + 0.82), (x, y, z + 1.04), shade, 32)
    if lit:
        light(c, f"{tag}_LampL", "POINT", (x, y, z + 0.93), 22.0, 2800.0, size=0.12)


def desk(c, tag, x0, y0, x1, y1, z=0.0):
    box(c, f"{tag}_Top", (x0, y0, z + 0.74), (x1, y1, z + 0.78), P["walnut"], 0.004)
    for k, (xx, yy) in enumerate(((x0 + 0.04, y0 + 0.04), (x1 - 0.06, y0 + 0.04), (x0 + 0.04, y1 - 0.06), (x1 - 0.06, y1 - 0.06))):
        box(c, f"{tag}_Leg{k}", (xx, yy, z), (xx + 0.03, yy + 0.03, z + 0.74), P["bronze"])


def tv(c, tag, x, y0, y1, zc, facing="+x"):
    box(c, f"{tag}_TV", (x, y0, zc - 0.36), (x + 0.04, y1, zc + 0.36), P["screen"], 0.004)


def drapes(c, tag, x0, x1, y, h, gap=0.0):
    for k in range(int((x1 - x0) / 0.14)):
        dy = 0.03 * math.sin(k * 1.9)
        xa = x0 + k * 0.14
        box(c, f"{tag}_Sh{k}", (xa, y + dy, 0.03), (xa + 0.145, y + 0.012 + dy, h), P["sheer"])
    for k, (a, b) in enumerate(((x0 - 0.45, x0 + 0.05), (x1 - 0.05, x1 + 0.45))):
        for j in range(4):
            dy = 0.04 * math.sin(j * 2.3 + k)
            box(c, f"{tag}_Dr{k}{j}", (a + j * 0.125, y + 0.08 + dy, 0.02), (a + j * 0.125 + 0.13, y + 0.13 + dy, h), P["drape"])


# ====================================================================================================== A  lobby
LOB = 0.0


def s_lobby(ox=LOB):
    """A double-height lobby behind glass: the porte-cochere outside, reception, two lounges, a bar counter, art."""
    c = coll("V3_Lobby")
    W, D, H = 20.0, 15.0, 6.4
    box(c, "LB_Floor", (ox - 0.2, 0.0, -0.12), (ox + W + 0.2, D + 0.2, 0.0), P["marble"])
    box(c, "LB_Inlay", (ox + 7.5, 4.0, 0.0), (ox + 12.5, 8.0, 0.004), P["stone"])
    box(c, "LB_Plaza", (ox - 50.0, -50.0, -0.22), (ox + W + 50.0, 0.0, -0.04), P["rect_pav"])
    box(c, "LB_Drive", (ox - 50.0, -22.0, -0.24), (ox + W + 50.0, -9.0, -0.20), P["concrete"])
    box(c, "LB_Ceil", (ox - 0.2, 0.0, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["wall"])
    box(c, "LB_Cof", (ox + 3.0, 2.5, H - 0.35), (ox + 17.0, 12.5, H - 0.33), P["wall"])
    box(c, "LB_CofCove", (ox + 3.05, 2.55, H - 0.33), (ox + 16.95, 12.45, H - 0.32), P["cove"])
    box(c, "LB_WallL", (ox - 0.3, 0.0, 0.0), (ox, D + 0.2, H), P["stone"], 0.004)
    box(c, "LB_WallR", (ox + W, 0.0, 0.0), (ox + W + 0.3, D + 0.2, H), P["wall_warm"], 0.004)
    box(c, "LB_Back", (ox - 0.3, D, 0.0), (ox + W + 0.3, D + 0.3, H), P["wall_warm"], 0.004)
    box(c, "LB_Feature", (ox + 5.0, D - 0.12, 0.0), (ox + 15.0, D, H - 0.6), P["stone"], 0.004)
    for k in range(13):
        x = ox + 5.15 + k * 0.78
        box(c, f"LB_Fin{k}", (x, D - 0.22, 0.0), (x + 0.08, D - 0.12, H - 0.6), P["walnut"], 0.003)
    box(c, "LB_FeatCove", (ox + 5.0, D - 0.32, H - 0.62), (ox + 15.0, D - 0.12, H - 0.6), P["cove"])
    sign = std._principled("v3_sign", (0.55, 0.45, 0.30), rough=0.3, metal=1.0, noise=0.0)
    for k, x in enumerate((ox + 8.2, ox + 11.8)):
        box(c, f"LB_SignBar{k}", (x - 1.6, D - 0.26, 3.45), (x + 1.6, D - 0.22, 3.48), sign)
    # reception desk
    box(c, "LB_Desk", (ox + 7.0, D - 3.4, 0.0), (ox + 13.0, D - 2.5, 1.02), P["walnut"], 0.01)
    box(c, "LB_DeskTop", (ox + 6.9, D - 3.5, 1.02), (ox + 13.1, D - 2.4, 1.08), P["marble"], 0.006)
    box(c, "LB_DeskCove", (ox + 7.0, D - 3.42, 0.06), (ox + 13.0, D - 3.4, 0.09), P["cove"])
    prop(c, "brass_vase_03", "LB_DeskVase", (ox + 7.6, D - 2.9, 1.08), 0.0, 1.4)
    for k, x in enumerate((ox + 9.0, ox + 11.0)):
        box(c, f"LB_Screen{k}", (x - 0.25, D - 2.75, 1.08), (x + 0.25, D - 2.72, 1.38), P["screen"], 0.003)
    # lounges
    for side, x0, rz in (("L", ox + 2.0, 90.0), ("R", ox + W - 2.0, -90.0)):
        sgn = 1 if side == "L" else -1
        prop(c, "sofa_03", f"LB_Sofa{side}", (x0, 6.0, 0.0), rz, 1.0)
        for k, y in enumerate((4.2, 7.8)):
            prop(c, "modern_arm_chair_01", f"LB_Arm{side}{k}", (x0 + sgn * 3.1, y, 0.0), rz + 180.0, 1.0)
        prop(c, "modern_coffee_table_01", f"LB_Cof{side}", (x0 + sgn * 1.6, 6.0, 0.0), 0.0, 1.0)
        prop(c, "ceramic_vase_02", f"LB_CofVase{side}", (x0 + sgn * 1.6, 6.0, 0.42), 20.0, 1.0)
        box(c, f"LB_Rug{side}", (min(x0, x0 + sgn * 3.7) - 0.5, 3.4, 0.0), (max(x0, x0 + sgn * 3.7) + 0.5, 8.6, 0.012), P["boucle"], 0.004)
        ball(c, f"LB_Pend{side}", 0.42, (x0 + sgn * 1.6, 6.0, H - 1.9), P["lamp"], 32)
        cyl(c, f"LB_PendRod{side}", 0.006, (x0 + sgn * 1.6, 6.0, H - 1.48), (x0 + sgn * 1.6, 6.0, H), P["bronze"], 8)
        light(c, f"LB_PendL{side}", "POINT", (x0 + sgn * 1.6, 6.0, H - 1.9), 120.0, 2800.0, size=0.42)
        prop(c, "side_table_01", f"LB_Side{side}", (x0, 8.3, 0.0), 0.0, 1.0)
    frame_art(c, "LB_ArtR1", (ox + W - 0.02, 6.0, 2.6), 1.6, 2.1, 90.0, 3)
    frame_art(c, "LB_ArtR2", (ox + W - 0.02, 9.6, 2.6), 1.2, 1.6, 90.0, 6)
    # a coffee bar on the left wall
    box(c, "LB_Bar", (ox + 0.0, 10.6, 0.0), (ox + 0.9, 14.0, 1.05), P["walnut"], 0.01)
    box(c, "LB_BarTop", (ox + 0.0, 10.5, 1.05), (ox + 1.0, 14.1, 1.1), P["marble_dk"], 0.004)
    for k in range(3):
        cyl(c, f"LB_Stool{k}", 0.2, (ox + 1.45, 11.0 + k * 1.1, 0.70), (ox + 1.45, 11.0 + k * 1.1, 0.76), P["leather"], 24)
        cyl(c, f"LB_StoolLeg{k}", 0.02, (ox + 1.45, 11.0 + k * 1.1, 0.0), (ox + 1.45, 11.0 + k * 1.1, 0.70), P["bronze"], 12)
        ball(c, f"LB_BarPend{k}", 0.12, (ox + 0.5, 11.0 + k * 1.1, 2.4), P["lamp"], 20)
        light(c, f"LB_BarPL{k}", "POINT", (ox + 0.5, 11.0 + k * 1.1, 2.4), 18.0, 2700.0, size=0.1)
    for k, (x, y, mdl, s) in enumerate(((ox + 0.9, 1.2, "potted_plant_02", 1.6), (ox + W - 0.9, 1.2, "potted_plant_02", 1.6),
                                         (ox + 4.4, D - 1.0, "potted_plant_01", 1.5), (ox + 15.6, D - 1.0, "potted_plant_01", 1.5),
                                         (ox + W - 0.8, D - 0.9, "potted_plant_04", 1.4))):
        prop(c, mdl, f"LB_Plant{k}", (x, y, 0.0), 30.0 * k, s)
    for k, x in enumerate((ox + 5.6, ox + 14.4)):
        cyl(c, f"LB_Col{k}", 0.34, (x, 9.6, 0.0), (x, 9.6, H), P["stone"], 48)
    for k, y in enumerate((2.4, 12.6)):                                  # linear slot diffusers + their cool air
        box(c, f"LB_Slot{k}", (ox + 3.0, y - 0.04, H - 0.355), (ox + 17.0, y + 0.04, H - 0.35), P["plenum"])

    dl(c, "LB", [(ox + x, y) for x in (1.5, 18.5) for y in (2.5, 6.0, 9.5, 13.0)] + [(ox + x, 11.0) for x in (7.5, 10.0, 12.5)],
       H - 0.35, power=75.0, temp=3000.0)
    # glass facade, slim bronze mullions, a 3 m sliding entrance
    for k in range(11):
        if k == 5:
            box(c, "LB_MullTop5", (ox + 9.97, -0.06, 3.28), (ox + 10.03, 0.06, H), P["bronze"], 0.002)
            continue
        box(c, f"LB_Mull{k}", (ox + k * 2.0 - 0.03, -0.06, 0.0), (ox + k * 2.0 + 0.03, 0.06, H), P["bronze"], 0.002)
    box(c, "LB_Transom", (ox, -0.06, 3.2), (ox + W, 0.06, 3.28), P["bronze"], 0.002)
    for k in range(10):
        x0, x1 = ox + k * 2.0 + 0.03, ox + (k + 1) * 2.0 - 0.03
        if k == 4:
            box(c, "LB_GlassTop", (x0, -0.01, 3.28), (ox + 11.97, 0.01, H), P["glass"])
            continue
        if k == 5:
            continue
        box(c, f"LB_Glass{k}", (x0, -0.01, 0.0), (x1, 0.01, H), P["glass"])
    leaves = [box(c, f"LB_Door{k}", (a, -0.03, 0.0), (b, -0.01, 3.2), P["glass"]) for k, (a, b) in
              enumerate(((ox + 8.03, ox + 10.0), (ox + 10.0, ox + 11.97)))]

    def doors(n, leaves=leaves):
        if CUR_KEY != "H01":                  # only the walk-in opens the doors
            return
        for k, lf in enumerate(leaves):
            lf.location.x = 0.0
            lf.keyframe_insert("location", index=0, frame=1)
            lf.keyframe_insert("location", index=0, frame=int(0.8 * FPS))
            lf.location.x = -1.9 if k == 0 else 1.9
            lf.keyframe_insert("location", index=0, frame=int(2.2 * FPS))
    ANIM.append(doors)
    # porte-cochere
    box(c, "LB_Canopy", (ox + 4.0, -9.0, 4.6), (ox + 16.0, 0.0, 5.0), P["sand"], 0.01)
    box(c, "LB_CanFascia", (ox + 4.0, -9.05, 4.55), (ox + 16.0, -8.95, 5.05), P["bronze"], 0.004)
    dl(c, "LBC", [(ox + x, y) for x in (6.0, 10.0, 14.0) for y in (-6.5, -2.5)], 4.6, power=90.0, temp=2900.0)
    for k, x in enumerate((ox + 4.6, ox + 15.4)):
        cyl(c, f"LB_CanCol{k}", 0.24, (x, -8.3, 0.0), (x, -8.3, 4.6), P["stone"], 32)
    for k in range(7):
        prop(c, "tree_small_02", f"LB_Tree{k}", (ox - 10.0 + k * 7.0, -26.0 - (k % 2) * 3.0, 0.0), 40.0 * k, 1.7)
    for k, x in enumerate((ox + 1.2, ox + 4.6, ox + 15.4, ox + 18.8)):
        box(c, f"LB_Planter{k}", (x - 0.7, -1.6, -0.04), (x + 0.7, -0.6, 0.45), P["stone"], 0.01)
        prop(c, "shrub_01" if k % 2 else "shrub_02", f"LB_Shrub{k}", (x, -1.1, 0.45), 55.0 * k, 1.0)
    city(c, ox - 240.0, ox + 260.0, -280.0, -130.0, z0=-0.3, seed=5, lit=1.4)


# ====================================================================================================== B  guest floor
GF = 300.0
RX0, RX1, RY0, RY1, RH = GF + 7.5, GF + 12.5, 2.0, 9.0, 2.9


def s_guest(ox=GF, mode="day"):
    """Corridor -> our room -> its bathroom. mode: day | today (x-ray, copper gas lines) | avitor (x-ray, chilled water)
    | winter (x-ray, hot water to the cassette, winter light)."""
    c = coll("V3_Guest")
    xray = mode in ("today", "avitor", "winter")
    floorx = mode == "winterfloor"
    if xray:
        ghost = bpy.data.materials.new("v3_ghost")
        ghost.use_nodes = True
        nt = ghost.node_tree
        nt.nodes.clear()
        o_ = nt.nodes.new("ShaderNodeOutputMaterial")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.6
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        pr = nt.nodes.new("ShaderNodeBsdfPrincipled")
        pr.inputs["Base Color"].default_value = (0.92, 0.93, 0.94, 1)
        mx = nt.nodes.new("ShaderNodeMixShader")
        mth = nt.nodes.new("ShaderNodeMath")
        mth.operation = "MULTIPLY_ADD"
        mth.inputs[1].default_value = 0.20
        mth.inputs[2].default_value = 0.02
        nt.links.new(lw.outputs["Facing"], mth.inputs[0])
        nt.links.new(mth.outputs[0], mx.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(pr.outputs["BSDF"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], o_.inputs["Surface"])
        ceil_m = ghost
    else:
        ceil_m = P["wall"]
    CL = 2.0
    # --- corridor: carpet, walnut doors, sconces, art
    box(c, "GC_Floor", (ox - 0.2, -0.2, -0.12), (ox + 17.0, CL, 0.0), P["carpet"])
    box(c, "GC_Runner", (ox + 0.3, 0.42, 0.0), (ox + 16.6, 1.58, 0.008), P["fabric_g"], 0.003)
    box(c, "GC_Ceil", (ox, 0.0, RH), (ox + 16.8, CL, RH + 0.03), ceil_m)
    if not xray:
        box(c, "GC_WallS", (ox - 0.2, -0.2, 0.0), (ox + 17.0, 0.0, RH + 0.65), P["wall"], 0.003)
    box(c, "GC_Dado", (ox - 0.2, 0.0, 0.0), (ox + 17.0, 0.02, 1.0), P["walnut"], 0.002)
    box(c, "GC_End", (ox - 0.2, 0.0, 0.0), (ox, CL, RH + 0.65), P["stone"], 0.003)
    box(c, "GC_Riser", (ox + 16.8, -0.2, 0.0), (ox + 17.6, CL + 0.2, RH + 0.65), P["wall_warm"], 0.004)
    box(c, "GC_RiserDoor", (ox + 16.79, 0.5, 0.0), (ox + 16.8, 1.5, 2.2), P["galv"], 0.003)
    doors_x = [ox + 1.4, ox + 4.6, RX0 + 1.9, ox + 13.8]
    K.wall(c, "GC_WallN", ox - 0.2, ox + 17.0, 0.0, RH + 0.65, CL, 0.16, ceil_m if xray else P["wall"], [(x, x + 1.0, 0.0, 2.3) for x in doors_x])
    for k, x in enumerate(doors_x):
        box(c, f"GC_Frame{k}", (x - 0.06, CL - 0.03, 0.0), (x + 1.06, CL + 0.19, 2.36), P["walnut"], 0.003)
        if x != RX0 + 1.9:
            box(c, f"GC_Door{k}", (x, CL + 0.04, 0.0), (x + 1.0, CL + 0.09, 2.3), P["walnut"], 0.004)
            box(c, f"GC_Num{k}", (x + 1.12, CL - 0.02, 1.45), (x + 1.26, CL, 1.6), P["brass"], 0.002)
        else:
            if not xray:
                box(c, "GC_DoorOpen", (x, CL + 0.04, 0.0), (x + 0.05, CL + 1.04, 2.3), P["walnut"], 0.004)
        for s_, xx in enumerate((x - 0.35, x + 1.35)):
            box(c, f"GC_Sc{k}{s_}", (xx - 0.06, CL - 0.08, 1.7), (xx + 0.06, CL - 0.01, 2.0), P["lamp"], 0.01)
            light(c, f"GC_ScL{k}{s_}", "POINT", (xx, CL - 0.15, 1.85), 5.0, 3000.0, size=0.06)
    for k in range(5 if not xray else 0):
        x = ox + 0.8 + k * 3.3
        box(c, f"GC_DoorS{k}", (x, -0.02, 0.0), (x + 1.0, 0.03, 2.3), P["walnut"], 0.004)
        if k < 4:
            frame_art(c, f"GC_Art{k}", (x + 2.15, 0.01, 1.55), 0.6, 0.8, 180.0, 10 + k)
    dl(c, "GC", [(ox + 1.5 + k * 2.3, 1.0) for k in range(7)], RH, power=30.0, temp=3300.0)
    # --- the room
    if floorx:
        box(c, "GR_Floor", (RX0 - 0.1, RY0, -0.03), (RX1 + 0.1, RY1 + 0.1, 0.0), scan_floor(c, "GR", P["oak"], RX0 + 0.2, RX1 - 0.2, RY0, RY1, 0.0, width=1.6))
        box(c, "GR_Screed", (RX0 - 0.1, RY0, -0.2), (RX1 + 0.1, RY1 + 0.1, -0.14), P["concrete"])
        floor_loops(c, "GR", RX0 + 0.25, RX1 - 0.25, RY0 + 0.4, RY1 - 0.4, -0.08, pitch=0.2, r=0.016, amp=0.7)
    else:
        box(c, "GR_Floor", (RX0 - 0.1, RY0, -0.12), (RX1 + 0.1, RY1 + 0.1, 0.0), P["oak"])
    box(c, "GR_Ceil", (RX0, RY0 + 0.16, RH), (RX1, RY1, RH + 0.03), ceil_m)
    box(c, "GR_WallW", (RX0 - 0.16, RY0, 0.0), (RX0, RY1, RH + 0.65), P["wall_warm"], 0.003)
    box(c, "GR_WallE", (RX1, RY0, 0.0), (RX1 + 0.16, RY1, RH + 0.65), P["wall_warm"], 0.003)
    box(c, "GR_Slab", (ox - 0.2, -0.2, RH + 0.65), (ox + 17.6, RY1 + 0.2, RH + 0.85), P["concrete"])
    K.wall(c, "GR_Win", RX0 - 0.16, RX1 + 0.16, 0.0, RH + 0.65, RY1, 0.2, P["wall_warm"], [(RX0 + 0.3, RX1 - 0.3, 0.3, RH - 0.15)])
    K.slider(c, "GR_Slider", RX0 + 0.3, RX1 - 0.3, 0.3, RH - 0.15, RY1, panels=3, portal=True)
    box(c, "GR_Balcony", (RX0 - 3.0, RY1 + 0.2, -0.14), (RX1 + 3.0, RY1 + 1.5, -0.02), P["stone"])
    K.balustrade(c, "GR_Rail", RX0 - 1.0, RX1 + 1.0, RY1 + 1.4, -0.02)
    box(c, "GR_Ground", (RX0 - 400.0, RY1 + 2.0, -30.4), (RX1 + 400.0, RY1 + 500.0, -30.0), P["concrete"])
    city(c, RX0 - 180.0, RX1 + 180.0, RY1 + 50.0, RY1 + 240.0, z0=-30.0, seed=17, hmin=12.0, hmax=46.0,
         lit=(1.6 if mode == "winter" else 0.0))
    # bed wall: walnut slats + upholstered headboard
    by = 6.7
    for k in range(20):
        y = by - 1.95 + k * 0.2
        box(c, f"GR_Slat{k}", (RX0, y, 0.0), (RX0 + 0.05, y + 0.12, RH), P["walnut"], 0.003)
    bed(c, "GR_Bed", RX0 + 0.05, by)
    nightstand(c, "GR_N0", RX0 + 0.35, by - 1.35, lit=True)
    nightstand(c, "GR_N1", RX0 + 0.35, by + 1.35, lit=True)
    rb(c, "GR_Bench", (0.42, 1.5, 0.44), (RX0 + 2.55, by, 0.22), P["fabric_t"], 0.04)
    if not floorx:
        box(c, "GR_Rug", (RX0 + 1.3, by - 1.6, 0.0), (RX0 + 3.4, by + 1.6, 0.012), P["boucle"], 0.004)
    # TV wall opposite the bed with a walnut console
    box(c, "GR_Console", (RX1 - 0.48, by - 1.1, 0.0), (RX1, by + 1.1, 0.48), P["walnut"], 0.006)
    tv(c, "GR", RX1 - 0.07, by - 0.75, by + 0.75, 1.35)
    prop(c, "ceramic_vase_02", "GR_ConsVase", (RX1 - 0.25, by - 0.8, 0.48), 0.0, 0.8)
    # window corner: armchair, side table, a tea tray; desk + chair by the bathroom wall
    prop(c, "modern_arm_chair_01", "GR_Chair", (RX1 - 1.0, RY1 - 1.0, 0.0), 220.0, 1.0)
    prop(c, "side_table_01", "GR_Side", (RX1 - 1.85, RY1 - 0.8, 0.0), 0.0, 1.0)
    box(c, "GR_Tray", (RX1 - 2.0, RY1 - 0.95, 0.52), (RX1 - 1.7, RY1 - 0.65, 0.535), P["brass"], 0.003)
    for k in range(2):
        cyl(c, f"GR_Cup{k}", 0.035, (RX1 - 1.93 + k * 0.14, RY1 - 0.8, 0.535), (RX1 - 1.93 + k * 0.14, RY1 - 0.8, 0.6), P["ceramic"], 16)
    prop(c, "potted_plant_04", "GR_Plant", (RX0 + 0.45, RY1 - 0.5, 0.0), 0.0, 1.1)
    desk(c, "GR_Desk", RX0 + 0.1, 4.55, RX0 + 1.5, 5.15)
    prop(c, "modern_arm_chair_01", "GR_DeskChair", (RX0 + 0.8, 5.55, 0.0), 0.0, 0.85)
    box(c, "GR_Lamp2", (RX0 + 1.25, 4.75, 0.78), (RX0 + 1.35, 4.85, 1.15), P["brass"], 0.004)
    frame_art(c, "GR_Art", (RX1 - 0.02, 4.1, 1.6), 0.8, 1.0, 90.0, 21)
    drapes(c, "GR", RX0 + 0.4, RX1 - 0.4, RY1 - 0.32, RH - 0.06)
    box(c, "GR_Track", (RX0 + 0.1, RY1 - 0.36, RH - 0.06), (RX1 - 0.1, RY1 - 0.1, RH), P["bronze"])
    box(c, "GR_Cove", (RX0 + 0.2, RY1 - 0.45, RH - 0.03), (RX1 - 0.2, RY1 - 0.4, RH - 0.01), P["cove"])
    # wardrobe in the entry, luggage on the rack
    box(c, "GR_Ward", (RX0, RY0 + 0.2, 0.0), (RX0 + 0.62, RY0 + 2.3, 2.5), P["walnut"], 0.006)
    box(c, "GR_Rack", (RX0 + 0.75, RY0 + 1.3, 0.0), (RX0 + 1.35, RY0 + 1.8, 0.45), P["bronze"], 0.004)
    rb(c, "GR_Suitcase", (0.5, 0.3, 0.7), (RX0 + 1.05, RY0 + 1.55, 0.8), P["fabric_g"], 0.04, (math.radians(90), 0, 0))
    # --- bathroom (marble, brass rain shower with steam, robe, vanity)
    BX0, BY1 = RX0 + 3.0, 4.6
    box(c, "GB_Floor", (BX0, RY0 + 0.16, 0.0), (RX1, BY1, 0.02), P["marble"])
    box(c, "GB_GlassW", (BX0, RY0 + 0.16, 0.0), (BX0 + 0.02, BY1, RH), P["glass"])
    box(c, "GB_WallN", (BX0, BY1, 0.0), (RX1, BY1 + 0.12, RH), P["marble"], 0.003)
    box(c, "GB_WallE", (RX1 - 0.04, RY0 + 0.16, 0.0), (RX1, BY1, RH), P["marble"], 0.003)
    box(c, "GB_ShowerGlass", (BX0 + 0.02, 3.3, 0.0), (RX1 - 0.04, 3.32, 2.1), P["glass"])
    sx, sy = BX0 + 1.0, 4.0
    cyl(c, "GB_Head", 0.16, (sx, sy, 2.36), (sx, sy, 2.38), P["brass"], 32)
    cyl(c, "GB_Arm", 0.012, (sx, sy, 2.38), (sx, BY1, 2.38), P["brass"], 12)
    rain(c, "GB_Rain", (sx, sy, 2.355), 0.02, n=18, r=0.13)
    steam(c, "GB_Steam", (sx, sy, 1.7), (1.5, 1.1, 2.4), density=0.35)
    rb(c, "GB_Robe", (0.09, 0.46, 1.05), (RX1 - 0.12, 2.75, 1.25), P["linen"], 0.04)
    box(c, "GB_Vanity", (BX0 + 0.05, 2.2, 0.82), (BX0 + 1.4, 2.8, 0.88), P["marble_dk"], 0.004)
    cyl(c, "GB_Basin", 0.2, (BX0 + 0.7, 2.5, 0.88), (BX0 + 0.7, 2.5, 1.0), P["ceramic"], 32)
    box(c, "GB_Mirror", (BX0 + 0.25, RY0 + 0.17, 1.1), (BX0 + 1.15, RY0 + 0.19, 2.1), P["steel"], 0.003)
    light(c, "GB_Light", "AREA", (sx, 3.9, RH - 0.05), 30.0, 4600.0, size=0.6, target=(sx, 3.9, 0.0))
    for k in range(2):
        rb(c, f"GB_Towel{k}", (0.06, 0.5, 0.55), (BX0 + 0.06, 2.55 + k * 0.0, 1.35 - k * 0.0), P["linen"], 0.03)
    # --- the cassette + its pipes in the ceiling void, from the riser at the corridor's end
    CAS = Vector((RX0 + 2.6, by, RH))
    asset(c, "cassette_4way", "STD_cassette_4way", "GR_Cassette", tuple(CAS), 0.0)
    ZP = RH + 0.3
    if mode in ("day", "avitor"):
        kinds = (("cold", "S", -0.12), ("cold", "R", 0.12))
    elif mode in ("winter", "winterfloor"):
        kinds = (("hot", "S", -0.12), ("hot", "R", 0.12))
    else:
        kinds = (("copper", "R", -0.07), ("copper", "R", 0.07))
    for kind, fl, dy in kinds:
        m = flow_mat(f"room_{kind}_{fl}{dy:+.2f}", kind, fl, lam=0.8, v=0.55, amp=1.3 if xray else 0.0)
        r = (0.042 if xray else 0.03) if kind != "copper" else 0.04
        pts = [(ox + 17.0, 1.0 + dy, ZP + 0.18), (CAS.x + dy, 1.0 + dy, ZP + 0.18), (CAS.x + dy, CAS.y - 0.6, ZP + 0.18),
               (CAS.x + dy, CAS.y - 0.6, ZP), (CAS.x + dy, CAS.y - 0.25, ZP), (CAS.x + dy, CAS.y - 0.25, RH + 0.12)]
        tube(c, f"GR_Pipe{kind}{fl}{dy:+.2f}", pts, r, m)
    for k in range(6):
        x = ox + 16.0 - k * 1.5
        cyl(c, f"GR_Hanger{k}", 0.006, (x, 1.0, ZP + 0.18), (x, 1.0, RH + 0.65), P["galv"], 8)
    lookdev.add_coanda_airflow(c, "GR_Air", (CAS.x, CAS.y, RH - 0.35), (2.6, 2.6, 0.6), density=0.08)
    dl(c, "GR", [(RX0 + 1.2, 3.6), (RX1 - 0.9, 5.2), (RX1 - 0.9, 8.0)], RH, power=40.0, temp=2900.0)


# ====================================================================================================== C  riser + boiler
RIS = 600.0


def s_riser(ox=RIS, mode="avitor"):
    """The service riser: pipes rise floor after floor to the roof. today: copper gas pairs; avitor: chilled + hot water."""
    c = coll("V3_Riser")
    W, D = 2.6, 1.6
    for f in range(5):
        z = f * 3.4
        for nm, lo, hi in (("a", (ox - 3.0, 0.0, z - 0.3), (ox + 0.2, D + 1.5, z)), ("b", (ox + W - 0.2, 0.0, z - 0.3), (ox + W + 3.0, D + 1.5, z)),
                           ("c", (ox + 0.2, D, z - 0.3), (ox + W - 0.2, D + 1.5, z))):
            box(c, f"RS_Slab{f}{nm}", lo, hi, P["concrete"], 0.004)
        light(c, f"RS_Bulk{f}", "POINT", (ox + 0.35, D - 0.15, z + 2.4), 18.0, 3600.0, size=0.06)
        box(c, f"RS_BulkB{f}", (ox + 0.25, D - 0.08, z + 2.33), (ox + 0.45, D, z + 2.47), P["lamp"], 0.01)
    box(c, "RS_Back", (ox - 0.2, D + 0.1, -0.5), (ox + W + 0.2, D + 0.3, 17.5), P["plaster_dk"], 0.004)
    box(c, "RS_WallL", (ox - 0.2, -0.2, -0.5), (ox, D + 0.3, 17.5), P["plaster_dk"], 0.004)
    box(c, "RS_WallR", (ox + W, -0.2, -0.5), (ox + W + 0.2, D + 0.3, 17.5), P["plaster_dk"], 0.004)
    xs = (ox + 0.6, ox + 1.05, ox + 1.55, ox + 2.0)
    if mode == "today":
        m = flow_mat("riser_cu", "copper", "S", lam=1.2, v=1.2, amp=0.6)
        for k, x in enumerate(xs[:2]):
            tube(c, f"RS_Cu{k}", [(x, D - 0.4, -0.5), (x, D - 0.4, 17.0)], 0.03, m)
        box(c, "RS_Note", (ox + 1.4, D - 0.02, 0.0), (ox + 2.4, D, 17.0), P["plaster_dk"])
    else:
        ms = [flow_mat("riser_cs", "cold", "R", lam=1.2, v=1.2), flow_mat("riser_cr", "cold", "S", lam=1.2, v=1.2),
              flow_mat("riser_hs", "hot", "R", lam=1.2, v=1.2), flow_mat("riser_hr", "hot", "S", lam=1.2, v=1.2)]
        for k, (x, m) in enumerate(zip(xs, ms)):
            tube(c, f"RS_P{k}", [(x, D - 0.4, -0.5), (x, D - 0.4, 17.0)], 0.045, m)
    for f in range(5):
        for k, x in enumerate(xs):
            cyl(c, f"RS_Clamp{f}{k}", 0.055, (x, D - 0.4, f * 3.4 + 1.2), (x, D - 0.4, f * 3.4 + 1.24), P["galv"], 16)
        box(c, f"RS_Strut{f}", (ox + 0.2, D - 0.42, f * 3.4 + 1.16), (ox + W - 0.2, D - 0.38, f * 3.4 + 1.2), P["galv"])


def s_boiler(ox=900.0):
    """Today's basement boiler room: a fuel-fired boiler with its flame, its flue up through the building, steel pipes."""
    c = coll("V3_Boiler")
    W, D, H = 10.0, 8.0, 4.2
    box(c, "BO_Floor", (ox - 0.2, -0.2, -0.12), (ox + W + 0.2, D + 0.2, 0.0), P["concrete"])
    box(c, "BO_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["concrete"])
    for nm, lo, hi in (("B", (ox - 0.2, D, 0.0), (ox + W + 0.2, D + 0.2, H)), ("L", (ox - 0.2, -0.2, 0.0), (ox, D, H)),
                       ("R", (ox + W, -0.2, 0.0), (ox + W + 0.2, D, H))):
        box(c, f"BO_Wall{nm}", lo, hi, P["concrete"], 0.004)
    box(c, "BO_Line", (ox + 0.5, 1.0, 0.0), (ox + W - 0.5, 1.06, 0.003), std._principled("v3_yellow", (0.6, 0.45, 0.05), rough=0.6))
    asset(c, "asm_boiler_room", "STD_asm_boiler_room__diesel_fired_boiler_skid", "BO_Boiler", (ox + 5.0, 4.6, 0.0), 0.0)
    fl = light(c, "BO_FlameL", "POINT", (ox + 6.3, 3.3, 1.0), 90.0, 1700.0, size=0.25)
    flicker(fl, 220.0, 0.35, 7)
    m = flow_mat("boiler_hw", "hot", "S", lam=0.8, v=0.7, amp=0.7)
    tube(c, "BO_HW", [(ox + 6.0, 5.6, 1.6), (ox + 6.0, 5.6, 3.6), (ox + 9.6, 5.6, 3.6), (ox + 9.6, 5.6, H + 0.3)], 0.05, m)
    box(c, "BO_Tank", (ox + 0.6, 6.0, 0.0), (ox + 2.4, 7.6, 1.6), std._principled("v3_fueltank", (0.18, 0.20, 0.22), rough=0.5), 0.02)
    for k, x in enumerate((ox + 2.5, ox + 7.5)):
        box(c, f"BO_Fit{k}", (x - 0.6, 3.0, H - 0.1), (x + 0.6, 3.15, H - 0.05), P["lamp"])
        light(c, f"BO_FitL{k}", "AREA", (x, 3.07, H - 0.12), 90.0, 4200.0, size=1.2, size_y=0.15, target=(x, 3.07, 0.0))
    box(c, "BO_Gauge", (ox + 5.9, 3.9, 1.5), (ox + 6.1, 3.92, 1.7), P["ceramic"])


# ====================================================================================================== D  roof court
ROOF = 1200.0


def roof_module(c, X, tag):
    """One AVITOR (1:1) + its hot-water tank, every pipe from a real nozzle, along that nozzle's own axis, through
    mep.py into the stone riser wall behind (y = 0.62)."""
    av = asset(c, "avitor", "STD_avitor__5tr_closed", f"AVITOR_{tag}", (X, 0.0, 0.12), 0.0)
    box(c, f"{tag}_Pad", (X - 2.75, -0.75, 0.0), (X + 0.65, 0.62, 0.12), P["concrete"], 0.006)
    tk = asset(c, "hw_tank", "STD_hw_tank__L500_PLANT", f"Tank_{tag}", (X - 1.95, 0.075, 0.12), -45.0)
    bpy.context.view_layer.update()
    A = {q: port_of(av, f"PORT_{q}_1") for q in ("chw_supply", "chw_return", "hw_supply", "hw_return")}
    T = {q: port_of(tk, f"PORT_{q}_1") for q in ("heat_in", "heat_out", "hw_supply", "cold_in", "hw_return")}
    for q, (p, d) in A.items():
        mep.port(f"{tag}_A_{q}", p, tuple(d))
    for q, (p, d) in T.items():
        mep.port(f"{tag}_T_{q}", p, tuple(d))
    mep.BEND["tight"] = 0.05
    WY = 0.62
    for q, x, z in (("cs", X - 0.70, 1.25), ("cr", X - 0.66, 1.35), ("ds", X - 1.95, 2.70), ("cw", X - 1.20, 0.40)):
        mep.port(f"{tag}_W_{q}", (x, WY, z), (0, -1, 0), kind="wall")
    cold = {f: flow_mat("roof_c" + f, "cold", f, lam=0.72, v=0.6) for f in "SR"}
    hot = {f: flow_mat("roof_h" + f, "hot", f, lam=0.72, v=0.6) for f in "SR"}
    feed = mep.pipe_material("feed", "S", "feed")
    R1, R2 = 0.026, 0.024
    (pcs, dcs), (pcr, dcr) = A["chw_supply"], A["chw_return"]
    mep.run(c, f"{tag}_CHW_S", "cold", "S", [pcs, (X - 0.70, pcs.y, pcs.z), (X - 0.70, pcs.y, 1.25), (X - 0.70, WY, 1.25)], R1,
            f"{tag}_A_chw_supply", f"{tag}_W_cs", cold["S"])
    mep.run(c, f"{tag}_CHW_R", "cold", "R", [pcr, (X - 0.66, pcr.y, pcr.z), (X - 0.66, pcr.y, 1.35), (X - 0.66, WY, 1.35)], R1,
            f"{tag}_A_chw_return", f"{tag}_W_cr", cold["R"])
    (phs, _), (phr, _) = A["hw_supply"], A["hw_return"]
    (pti, dti), (pto, dto) = T["heat_in"], T["heat_out"]
    ti1 = pti + dti * 0.20
    to1 = pto + dto * 0.20
    mep.run(c, f"{tag}_HEAT_S", "hot", "S", [phs, (X - 0.86, phs.y, phs.z), (X - 0.86, phs.y, ti1.z), ti1, pti], R2,
            f"{tag}_A_hw_supply", f"{tag}_T_heat_in", hot["S"], size="tight")
    mep.run(c, f"{tag}_HEAT_R", "hot", "R", [pto, to1, (X - 0.98, to1.y, to1.z), (X - 0.98, phr.y, to1.z), (X - 0.98, phr.y, phr.z), phr], R2,
            f"{tag}_T_heat_out", f"{tag}_A_hw_return", hot["R"], size="tight")
    (pts, dts) = T["hw_supply"]
    mep.run(c, f"{tag}_DHW_S", "hot", "S", [pts, (pts.x, pts.y, 2.70), (pts.x, WY, 2.70)], R2, f"{tag}_T_hw_supply", f"{tag}_W_ds", hot["S"])
    (pdr, ddr) = T["hw_return"]
    d1 = pdr + ddr * 0.22
    mep.port(f"{tag}_W_dr", (X - 1.30, WY, d1.z), (0, -1, 0), kind="wall")
    mep.run(c, f"{tag}_DHW_R", "hot", "R", [(X - 1.30, WY, d1.z), (X - 1.30, d1.y, d1.z), d1, pdr], R2,
            f"{tag}_W_dr", f"{tag}_T_hw_return", hot["R"])
    (pcw, dcw) = T["cold_in"]
    c1 = pcw + dcw * 0.22
    mep.run(c, f"{tag}_CW", "feed", "S", [(X - 1.20, WY, 0.40), (X - 1.20, c1.y, 0.40), (c1.x, c1.y, 0.40), (c1.x, c1.y, c1.z), pcw], 0.02,
            f"{tag}_W_cw", f"{tag}_T_cold_in", feed, size="branch")
    # supports where a run is longer than 1.5 m: a wall bracket, a hanger to the shade, a floor stand
    pipe_support(c, f"{tag}_HEAT_S", Vector((X - 0.86, phs.y, 1.0)), Vector((X - 0.86, WY, 1.0)), (0, 0, 1))
    pipe_support(c, f"{tag}_DHW_R", Vector((X - 1.30, -0.30, d1.z)), Vector((X - 1.30, -0.30, 0.12)), (0, 1, 0), plate=True)
    pipe_support(c, f"{tag}_CW", Vector((X - 1.20, 0.04, 0.40)), Vector((X - 1.20, 0.04, 0.12)), (0, 1, 0), plate=True)
    return av


def pipe_support(c, run, p, end, axis, plate=False):
    G = mep.support_materials()
    rr = mep.RUNS[run]["r"]
    mep.ring(c, p, Vector(axis), rr, G["galv"])
    d = (end - p).normalized()
    mep._bar(c, p + d * rr, end, 0.012, G["galv"])
    if plate:
        mep._plate(c, end + Vector((0, 0, 0.006)), G["galv"])
    mep.RODS.append((p + d * (rr + 0.004), end, 0.012, run))
    mep.RUNS[run]["supports"].append(p)


def s_roof(ox=ROOF, mode="avitor"):
    """The hotel's roof court: three modules in a row against a stone riser wall, louvred screens, planters, the city."""
    c = coll("V3_Roof")
    box(c, "RF_Slab", (ox - 18.0, -16.0, -0.35), (ox + 28.0, 14.0, 0.0), P["pavers"])
    box(c, "RF_Court", (ox - 0.5, -1.5, 0.0), (ox + 12.5, 0.62, 0.02), P["concrete"], 0.004)
    box(c, "RF_Wall", (ox - 0.8, 0.62, 0.0), (ox + 12.8, 1.0, 3.3), P["stone"], 0.006)
    box(c, "RF_WallCap", (ox - 0.85, 0.58, 3.3), (ox + 12.85, 1.05, 3.4), P["concrete"], 0.004)
    K.fins(c, "RF_ScrW", ox - 3.8, ox - 0.9, 0.5, 0.0, 2.8, pitch=0.12)
    K.fins(c, "RF_ScrE", ox + 12.9, ox + 15.8, 0.5, 0.0, 2.8, pitch=0.12)
    box(c, "RF_Parapet", (ox - 18.0, -16.25, 0.0), (ox + 28.0, -16.0, 1.1), P["sand"], 0.004)
    box(c, "RF_Ground", (ox - 500.0, -500.0, -40.4), (ox + 500.0, 700.0, -40.0), P["concrete"])
    city(c, ox - 320.0, ox + 320.0, 40.0, 340.0, z0=-40.0, seed=41, hmin=14.0, hmax=52.0, lit=1.2)
    for i, (x, y, mdl) in enumerate(((ox - 5.0, -3.5, "potted_plant_02"), (ox + 15.5, -3.0, "shrub_01"), (ox - 8.0, -9.0, "shrub_02"),
                                     (ox + 18.0, -10.0, "potted_plant_02"))):
        box(c, f"RF_Planter{i}", (x - 0.55, y - 0.4, 0.0), (x + 0.55, y + 0.4, 0.6), P["concrete"], 0.006)
        prop(c, mdl, f"RF_Plant{i}", (x, y, 0.6), 37.0 * i, 1.3 if "potted" in mdl else 1.0)
    for k, x in enumerate((ox + 1.0, ox + 4.8, ox + 8.6, ox + 12.2)):        # wall washers (warm) on the riser wall
        box(c, f"RF_Sconce{k}", (x - 0.06, 0.55, 2.9), (x + 0.06, 0.62, 3.15), P["bronze"], 0.004)
        light(c, f"RF_ScL{k}", "SPOT", (x, 0.5, 3.02), 120.0, 2800.0, size=0.05, target=(x, -0.2, 0.0))
    for k in range(56 if mode == "avitor" else 0):         # slatted shade over the court: the hangers' anchor
        x = ox - 0.8 + k * 0.245
        box(c, f"RF_Slat{k}", (x, -1.8, 3.3), (x + 0.07, 0.62, 3.42), P["walnut"], 0.002)
    if mode == "avitor":
        box(c, "RF_FrontBeam", (ox - 0.8, -1.95, 3.18), (ox + 12.8, -1.8, 3.3), P["bronze"], 0.002)
    for k, x in enumerate((ox - 0.8, ox + 12.65) if mode == "avitor" else ()):
        box(c, f"RF_Post{k}", (x, -1.95, 0.0), (x + 0.15, -1.8, 3.18), P["bronze"], 0.002)
    mep.FLOOR_Z = 0.02
    mep.SLAB_Z = 3.3
    mep.WALLS.append((Vector((ox - 0.8, 0.62, 0.0)), Vector((ox + 12.8, 1.0, 3.3))))
    if mode == "avitor":
        for tag, X in (("A", ox + 3.0), ("B", ox + 6.8), ("C", ox + 10.6)):
            roof_module(c, X, tag)
        mep.wall_sleeves(c)
        mep.tee_fittings(c)
        tank_clean()
        amber = std._principled("v3_amber", (0.04, 0.04, 0.045), rough=0.3, emis=(1.0, 0.45, 0.04), emis_s=0.0, noise=0.0, unclamped=True)
        ball(c, "RF_SafeLamp", 0.022, (ox + 6.8 + 0.33, -0.37, 1.14), amber, 12)
    else:
        heat = vol_mat("v3_heat", (0.96, 0.90, 0.84), 0.22, rise=1.6, scale=2.4, emission=0.012, ecol=(1.0, 0.62, 0.38), aniso=0.0)
        cu = flow_mat("roof_cu", "copper", "R", lam=0.72, v=0.6)
        for k, X in enumerate((ox + 2.6, ox + 6.4, ox + 10.2)):
            box(c, f"RF_PadT{k}", (X - 1.2, -1.2, 0.0), (X + 1.2, 0.4, 0.12), P["concrete"], 0.006)
            asset(c, "vrf_outdoor", "STD_vrf_outdoor__single", f"RF_ODU{k}", (X, -0.4, 0.12), 0.0)
            blob(c, f"RF_Heat{k}", (X, -0.4, 3.9), (1.1, 1.1, 3.6), heat)
            for dy in (-0.05, 0.05):
                tube(c, f"RF_Cu{k}{dy:+.2f}", [(X - 0.6, -0.4 + dy, 0.5), (X - 0.9, -0.4 + dy, 0.5), (X - 0.9, -0.4 + dy, 2.4),
                                               (X - 0.9, 0.62, 2.4)], 0.012, cu)


# ====================================================================================================== E  studio
STU = 1500.0


def s_studio(ox=STU, open_=False):
    """A dark studio: one AVITOR (1:1) with its four water connections running off into the floor, water moving.
    open_: the same machine with its panels off - the sealed circuit inside."""
    c = coll("V3_Studio")
    fm = std._principled("v3_stage", (0.04, 0.042, 0.046), rough=0.38, coat=0.25, noise=0.02)
    box(c, "ST_Floor", (ox - 30.0, -30.0, -0.1), (ox + 30.0, 30.0, 0.0), fm)
    box(c, "ST_Back", (ox - 30.0, 5.0, 0.0), (ox + 30.0, 5.3, 12.0), std._principled("v3_stage_wall", (0.035, 0.036, 0.04), rough=0.95, noise=0.02))
    root = "STD_avitor__5tr_open" if open_ else "STD_avitor__5tr_closed"
    av = asset(c, "avitor", root, "ST_AV", (ox, 0.0, 0.0), 0.0)
    bpy.context.view_layer.update()
    for q, kind, fl in (("chw_supply", "cold", "S"), ("chw_return", "cold", "R"), ("hw_supply", "hot", "S"), ("hw_return", "hot", "R")):
        try:
            p, d = port_of(av, f"PORT_{q}_1")
        except KeyError:
            continue
        m = flow_mat(f"stu_{q}", kind, fl, lam=0.5, v=0.45, amp=1.0)
        tube(c, f"ST_{q}", [p, p + d * 0.5, Vector((p.x + d.x * 0.5, p.y, 0.05)), Vector((p.x - 3.5, p.y - 0.3, 0.05))], 0.028, m)
    light(c, "ST_Key", "AREA", (ox - 2.4, -3.2, 3.2), 700.0, 5200.0, size=2.2, target=(ox, 0.0, 0.8))
    light(c, "ST_Rim", "AREA", (ox + 2.6, 2.6, 2.8), 600.0, 6500.0, size=1.6, target=(ox, 0.0, 0.9))
    light(c, "ST_Fill", "AREA", (ox + 3.0, -2.6, 1.2), 80.0, 4800.0, size=2.4, target=(ox, 0.0, 0.7))
    if open_:
        light(c, "ST_Inner", "AREA", (ox, -1.6, 1.2), 120.0, 5000.0, size=1.0, target=(ox, 0.0, 0.7))


# ====================================================================================================== F  spa
SPA = 1800.0


def s_spa(ox=SPA):
    """An indoor pool hall in the evening: warm water, a steaming hot tub, stone and teak, a glass wall onto a garden."""
    c = coll("V3_Spa")
    W, D, H = 20.0, 13.0, 5.2
    for nm, lo, hi in (("S", (ox - 0.2, -0.2, -0.12), (ox + W + 0.2, 3.0, 0.0)), ("N", (ox - 0.2, 9.0, -0.12), (ox + W + 0.2, D + 0.2, 0.0)),
                       ("W", (ox - 0.2, 3.0, -0.12), (ox + 3.0, 9.0, 0.0)), ("E", (ox + 15.0, 3.0, -0.12), (ox + W + 0.2, 9.0, 0.0))):
        box(c, f"SP_Floor{nm}", lo, hi, P["marble"])
    box(c, "SP_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["wall"], 0.003)
    for k in range(30):
        x = ox + 0.3 + k * 0.66
        box(c, f"SP_Beam{k}", (x, 0.0, H - 0.22), (x + 0.09, D, H), P["oak"], 0.002)
    box(c, "SP_WallW", (ox - 0.3, -0.2, 0.0), (ox, D + 0.2, H), P["marble"], 0.004)
    box(c, "SP_WallE", (ox + W, -0.2, 0.0), (ox + W + 0.3, D + 0.2, H), P["marble"], 0.004)
    box(c, "SP_WallS", (ox - 0.3, -0.5, 0.0), (ox + W + 0.3, -0.2, H), P["wall"], 0.004)
    K.wall(c, "SP_WallN", ox - 0.3, ox + W + 0.3, 0.0, H, D, 0.25, P["wall"], [(ox + 1.0, ox + W - 1.0, 0.0, H - 0.4)])
    K.slider(c, "SP_Glass", ox + 1.0, ox + W - 1.0, 0.0, H - 0.4, D, panels=6, portal=True)
    px0, px1, py0, py1 = ox + 3.0, ox + 15.0, 3.0, 9.0
    box(c, "SP_Basin", (px0, py0, -1.5), (px1, py1, -1.45), P["pool"])
    for nm, lo, hi in (("N", (px0, py1, -1.5), (px1, py1 + 0.05, 0.0)), ("S", (px0, py0 - 0.05, -1.5), (px1, py0, 0.0)),
                       ("W", (px0 - 0.05, py0, -1.5), (px0, py1, 0.0)), ("E", (px1, py0, -1.5), (px1 + 0.05, py1, 0.0))):
        box(c, f"SP_PW{nm}", lo, hi, P["pool"])
    for nm, lo, hi in (("N", (px0 - 0.3, py1, -0.02), (px1 + 0.3, py1 + 0.3, 0.02)), ("S", (px0 - 0.3, py0 - 0.3, -0.02), (px1 + 0.3, py0, 0.02)),
                       ("W", (px0 - 0.3, py0, -0.02), (px0, py1, 0.02)), ("E", (px1, py0, -0.02), (px1 + 0.3, py1, 0.02))):
        box(c, f"SP_Cope{nm}", lo, hi, P["marble"])
    box(c, "SP_Water", (px0, py0, -0.12), (px1, py1, -0.10), water("v3_pool_w", wave=1.1, speed=0.3))
    for k in range(6):
        light(c, f"SP_UW{k}", "POINT", (px0 + 1.0 + k * 2.0, py0 + 0.12, -0.9), 26.0, 4300.0, size=0.08)
    steam(c, "SP_PoolSteam", ((px0 + px1) / 2, (py0 + py1) / 2, 0.45), (12.0, 6.2, 0.9), density=0.045)
    tx, ty = ox + 17.6, 9.6
    cyl(c, "SP_TubBase", 1.35, (tx, ty, 0.0), (tx, ty, 0.30), P["marble"], 64)
    for k in range(36):                                         # a hollow stone ring, so the water shows
        a = 2 * math.pi * k / 36
        rb(c, f"SP_TubRing{k}", (0.24, 0.26, 0.28), (tx + 1.24 * math.cos(a), ty + 1.24 * math.sin(a), 0.44), P["marble"], 0.01, (0, 0, a))
    cyl(c, "SP_TubW", 1.14, (tx, ty, 0.30), (tx, ty, 0.50), water("v3_tub_w", wave=3.0, speed=1.2), 64)
    cyl(c, "SP_TubFloor", 1.14, (tx, ty, 0.29), (tx, ty, 0.30), P["pool"], 64)
    steam(c, "SP_TubSteam", (tx, ty, 1.3), (2.6, 2.6, 1.8), density=0.45)
    light(c, "SP_TubL", "POINT", (tx, ty, 0.3), 22.0, 3600.0, size=0.2)
    for k in range(5):
        x = ox + 3.4 + k * 2.4
        box(c, f"SP_Lounger{k}", (x, 0.8, 0.0), (x + 0.75, 2.6, 0.32), P["oak"], 0.01)
        rb(c, f"SP_Cushion{k}", (0.7, 1.75, 0.08), (x + 0.375, 1.7, 0.37), P["linen"], 0.03)
        cyl(c, f"SP_Towel{k}", 0.08, (x + 0.1, 2.5, 0.49), (x + 0.65, 2.5, 0.49), P["fabric_t"], 20)
        if k < 4:
            prop(c, "side_table_01", f"SP_Side{k}", (x + 1.55, 1.4, 0.0), 0.0, 0.9)
    for k, (x, y) in enumerate(((ox + 1.2, 1.2), (ox + W - 1.2, 1.2), (ox + 1.2, D - 1.2), (ox + W - 3.2, D - 1.0))):
        prop(c, "potted_plant_02", f"SP_Plant{k}", (x, y, 0.0), 20.0 * k, 1.6)
    for k in range(7):
        prop(c, "tree_small_02", f"SP_Garden{k}", (ox - 2.0 + k * 3.8, D + 6.0 + (k % 2) * 3.0, 0.0), 50.0 * k, 1.5)
    box(c, "SP_Lawn", (ox - 60.0, D + 0.3, -0.2), (ox + W + 60.0, D + 80.0, -0.05), P["grass"])
    box(c, "SP_GardenWall", (ox - 30.0, D + 13.0, 0.0), (ox + W + 30.0, D + 13.4, 2.8), P["wall"], 0.01)
    for k in range(12):
        prop(c, "shrub_01" if k % 2 else "shrub_02", f"SP_Hedge{k}", (ox - 4.0 + k * 2.4, D + 12.2, 0.0), 30.0 * k, 1.6)
    for k in range(4):
        box(c, f"SP_Sconce{k}", (ox + 0.0, 2.0 + k * 3.0, 2.2), (ox + 0.08, 2.3 + k * 3.0, 2.8), P["lamp"], 0.01)
        light(c, f"SP_ScL{k}", "POINT", (ox + 0.2, 2.15 + k * 3.0, 2.5), 25.0, 2700.0, size=0.1)
    dl(c, "SP", [(ox + x, y) for x in (2.5, 7.0, 11.0, 15.0, 18.0) for y in (1.6, 11.4)], H - 0.22, power=55.0, temp=3400.0)


# ====================================================================================================== G  kitchen + laundry
KIT = 2100.0


def s_kitchen(ox=KIT):
    """The hotel kitchen's pot-wash: stainless line, a pre-rinse tap running hot, steam, racks of plates and pots."""
    c = coll("V3_Kitchen")
    H = 3.2
    box(c, "KT_Floor", (ox - 0.2, -0.2, -0.12), (ox + 9.2, 7.2, 0.0), P["quarry"])
    box(c, "KT_Ceil", (ox - 0.2, -0.2, H), (ox + 9.2, 7.2, H + 0.2), P["wall"])
    box(c, "KT_Back", (ox - 0.2, 6.0, 0.0), (ox + 9.2, 6.2, H), P["tile_w"], 0.002)
    box(c, "KT_WallW", (ox - 0.2, -0.2, 0.0), (ox, 6.2, H), P["tile_w"], 0.002)
    box(c, "KT_WallE", (ox + 9.0, -0.2, 0.0), (ox + 9.2, 6.2, H), P["tile_w"], 0.002)
    box(c, "KT_Counter", (ox + 0.6, 5.2, 0.0), (ox + 8.4, 6.0, 0.9), P["steel"], 0.004)
    for k, x in enumerate((ox + 2.0, ox + 3.4)):
        box(c, f"KT_Bowl{k}", (x, 5.3, 0.55), (x + 1.2, 5.9, 0.905), std._principled(f"v3_bowl{k}", (0.10, 0.10, 0.11), rough=0.3))
    box(c, "KT_Splash", (ox + 0.6, 5.95, 0.9), (ox + 8.4, 6.0, 1.6), P["steel"], 0.002)
    cyl(c, "KT_Tap", 0.018, (ox + 2.6, 5.85, 0.9), (ox + 2.6, 5.85, 1.75), P["steel"], 16)
    cyl(c, "KT_TapArm", 0.016, (ox + 2.6, 5.85, 1.75), (ox + 2.6, 5.55, 1.75), P["steel"], 16)
    lookdev.add_water_stream_and_steam(c, "KT_Stream", (ox + 2.6, 5.55, 1.72), 0.62, stream_r=0.009, steam_density=0.0)
    steam(c, "KT_Steam", (ox + 2.6, 5.6, 1.25), (1.4, 0.9, 1.5), density=0.55)
    for k in range(4):
        cyl(c, f"KT_Pot{k}", 0.2 - 0.02 * k, (ox + 5.0 + k * 0.6, 5.6, 0.9), (ox + 5.0 + k * 0.6, 5.6, 1.15 - 0.03 * k), P["steel"], 32)
    for k in range(3):
        box(c, f"KT_Shelf{k}", (ox + 0.6, 5.6, 1.9 + k * 0.42), (ox + 8.4, 6.0, 1.93 + k * 0.42), P["steel"], 0.002)
        for j in range(10):
            cyl(c, f"KT_Plate{k}{j}", 0.13, (ox + 1.0 + j * 0.7, 5.8, 1.93 + k * 0.42), (ox + 1.0 + j * 0.7, 5.8, 1.99 + k * 0.42), P["ceramic"], 24)
    for k in range(4):
        box(c, f"KT_Rack{k}", (ox + 6.0, 1.8 + k * 0.02, 0.2 + k * 0.38), (ox + 8.4, 2.9, 0.22 + k * 0.38), P["steel"], 0.002)
        for j in range(8):
            cyl(c, f"KT_RP{k}{j}", 0.12, (ox + 6.15 + j * 0.3, 2.35, 0.22 + k * 0.38), (ox + 6.15 + j * 0.3, 2.35, 0.25 + k * 0.38), P["ceramic"], 20)
    box(c, "KT_Hood", (ox + 0.6, 4.6, 2.5), (ox + 8.4, 6.0, 2.9), P["steel"], 0.004)
    box(c, "KT_DW", (ox + 4.6, 5.1, 0.9), (ox + 5.9, 6.0, 2.05), P["steel"], 0.01)         # pass-through dishwasher
    box(c, "KT_DWwin", (ox + 4.75, 5.09, 1.2), (ox + 5.75, 5.1, 1.7), P["screen"], 0.004)
    steam(c, "KT_DWsteam", (ox + 5.25, 5.3, 2.25), (1.2, 0.8, 0.6), density=0.4)
    for k in range(3):                                                                     # trays of cups waiting
        box(c, f"KT_Tray{k}", (ox + 6.1 + k * 0.7, 5.25, 0.9), (ox + 6.7 + k * 0.7, 5.85, 0.95), P["galv"], 0.003)
        for j in range(9):
            cyl(c, f"KT_Cup{k}{j}", 0.035, (ox + 6.2 + k * 0.7 + (j % 3) * 0.18, 5.35 + (j // 3) * 0.18, 0.95),
                (ox + 6.2 + k * 0.7 + (j % 3) * 0.18, 5.35 + (j // 3) * 0.18, 1.03), P["ceramic"], 12)
    box(c, "KT_Trolley", (ox + 0.8, 1.2, 0.15), (ox + 2.0, 1.9, 0.95), P["steel"], 0.01)       # a trolley of pots
    for k in range(3):
        cyl(c, f"KT_TPot{k}", 0.17, (ox + 1.1 + k * 0.35, 1.55, 0.95), (ox + 1.1 + k * 0.35, 1.55, 1.2), P["steel"], 28)
    for k in range(4):
        box(c, f"KT_Tile{k}", (ox + 0.0, 0.0, 1.0 + k * 0.4), (ox + 0.01, 6.0, 1.02 + k * 0.4), P["galv"])
    hw = flow_mat("kit_hw", "hot", "S", lam=0.72, v=0.6, amp=0.8)
    tube(c, "KT_HW", [(ox + 0.0, 5.9, 3.0), (ox + 2.9, 5.9, 3.0), (ox + 2.9, 5.9, 1.62)], 0.02, hw)
    for k, x in enumerate((ox + 2.0, ox + 6.0)):
        box(c, f"KT_Fit{k}", (x - 1.0, 3.0, H - 0.06), (x + 1.0, 3.2, H - 0.01), P["lamp"])
        light(c, f"KT_FitL{k}", "AREA", (x, 3.1, H - 0.08), 120.0, 3600.0, size=2.0, size_y=0.2, target=(x, 3.1, 0.0))


LAU = 2400.0


def s_laundry(ox=LAU):
    """The hotel laundry: a row of washer-extractors on plinths fed by the hot-water main, dryers, a flatwork ironer
    with steam, folding tables piled with sheets and towels, linen carts, shelves of folded linen."""
    c = coll("V3_Laundry")
    W, D, H = 18.0, 10.0, 4.0
    box(c, "LD_Floor", (ox - 0.2, -0.2, -0.12), (ox + W + 0.2, D + 0.2, 0.0), std._principled("v3_epoxy", (0.30, 0.32, 0.34), rough=0.35, coat=0.3, noise=0.04))
    box(c, "LD_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["concrete"])
    box(c, "LD_Back", (ox - 0.2, D, 0.0), (ox + W + 0.2, D + 0.2, H), P["wall"], 0.003)
    box(c, "LD_WallW", (ox - 0.2, -0.2, 0.0), (ox, D, H), P["wall"], 0.003)
    box(c, "LD_WallE", (ox + W, -0.2, 0.0), (ox + W + 0.2, D, H), P["wall"], 0.003)
    box(c, "LD_Dado", (ox, D - 0.02, 0.0), (ox + W, D, 1.2), P["tile_w"])
    for k in range(3):                                               # high windows (morning light)
        x = ox + 2.0 + k * 5.0
        box(c, f"LD_WinGlass{k}", (x, D - 0.02, 2.6), (x + 3.0, D + 0.25, 3.6), P["glass"])
        lookdev.add_window_portal(f"LD_Portal{k}", (x + 1.5, D + 0.1, 3.1), (3.0, 1.0), (math.radians(90), 0, 0), coll=c)
    # washer-extractors on plinths along the back wall, each fed by hot water
    hw = flow_mat("lau_hw", "hot", "S", lam=0.72, v=0.6, amp=0.8)
    tube(c, "LD_HWmain", [(ox - 0.1, D - 0.3, 2.4), (ox + 12.6, D - 0.3, 2.4)], 0.035, hw)
    for k in range(5):
        x = ox + 1.2 + k * 2.2
        box(c, f"LD_Plinth{k}", (x - 0.1, D - 1.6, 0.0), (x + 1.7, D - 0.05, 0.18), P["concrete"], 0.004)
        asset(c, "laundry_washer", "STD_laundry_washer__freestanding_rigid_mount", f"LD_Washer{k}", (x + 0.8, D - 0.85, 0.18), 0.0)
        tube(c, f"LD_HWd{k}", [(x + 1.45, D - 0.3, 2.4), (x + 1.45, D - 0.3, 1.5)], 0.016, hw)
    # dryers (stacked) on the east wall
    for k in range(3):
        y = 1.5 + k * 1.6
        for j in range(2):
            box(c, f"LD_Dry{k}{j}", (ox + W - 1.2, y, j * 1.0), (ox + W - 0.05, y + 1.3, j * 1.0 + 0.98), P["steel"], 0.02)
            cyl(c, f"LD_DryDoor{k}{j}", 0.34, (ox + W - 1.21, y + 0.65, j * 1.0 + 0.5), (ox + W - 1.23, y + 0.65, j * 1.0 + 0.5), P["glass"], 32)
            box(c, f"LD_DryPanel{k}{j}", (ox + W - 1.215, y + 0.15, j * 1.0 + 0.82), (ox + W - 1.205, y + 1.15, j * 1.0 + 0.92), P["screen"])
    # flatwork ironer with steam
    box(c, "LD_IronBody", (ox + 3.0, 3.2, 0.0), (ox + 9.0, 4.4, 1.1), std._principled("v3_ironer", (0.55, 0.57, 0.6), rough=0.4, noise=0.03), 0.03)
    cyl(c, "LD_IronRoll", 0.28, (ox + 3.0, 3.6, 1.15), (ox + 9.0, 3.6, 1.15), P["steel"], 48)
    box(c, "LD_Sheet", (ox + 3.3, 2.2, 0.95), (ox + 8.7, 3.4, 0.96), P["linen"])
    steam(c, "LD_IronSteam", (ox + 6.0, 3.8, 1.6), (5.4, 1.0, 0.9), density=0.12)
    # folding tables with stacks of white linen + towels; carts; shelves
    for t, (x0, y0) in enumerate(((ox + 10.5, 2.0), (ox + 10.5, 5.0))):
        box(c, f"LD_Table{t}", (x0, y0, 0.88), (x0 + 4.0, y0 + 1.1, 0.92), P["steel"], 0.003)
        for k in range(6):
            for j in range(3 + (k % 3)):
                rb(c, f"LD_Lin{t}{k}{j}", (0.55, 0.42, 0.065), (x0 + 0.4 + k * 0.62, y0 + 0.55, 0.96 + j * 0.068),
                   P["linen"], 0.02)
        for k in range(4):
            box(c, f"LD_TLeg{t}{k}", (x0 + (k % 2) * 3.94, y0 + (k // 2) * 1.04, 0.0), (x0 + (k % 2) * 3.94 + 0.05, y0 + (k // 2) * 1.04 + 0.05, 0.88), P["steel"])
    for k in range(3):
        x = ox + 1.0 + k * 1.6
        box(c, f"LD_Cart{k}", (x, 0.6, 0.15), (x + 1.2, 1.4, 0.95), P["galv"], 0.01)
        for j in range(5):
            rb(c, f"LD_CartLin{k}{j}", (0.5, 0.35, 0.2), (x + 0.3 + (j % 2) * 0.55, 0.85 + (j // 2) * 0.22, 0.98 + (j % 3) * 0.05), P["linen"], 0.06)
        for w_ in range(4):
            cyl(c, f"LD_CartW{k}{w_}", 0.06, (x + 0.1 + (w_ % 2) * 1.0, 0.7 + (w_ // 2) * 0.6, 0.06), (x + 0.1 + (w_ % 2) * 1.0, 0.75 + (w_ // 2) * 0.6, 0.06), P["black"], 16)
    for k in range(4):                                                # linen shelves on the west wall
        box(c, f"LD_Shelf{k}", (ox, 1.5, 0.4 + k * 0.5), (ox + 0.6, 8.0, 0.43 + k * 0.5), P["galv"], 0.002)
        for j in range(10):
            rb(c, f"LD_ShLin{k}{j}", (0.5, 0.55, 0.16), (ox + 0.3, 1.9 + j * 0.62, 0.55 + k * 0.5), P["linen"] if j % 4 else P["fabric_t"], 0.03)
    for k, x in enumerate((ox + 3.0, ox + 7.5, ox + 12.0, ox + 16.0)):
        for y in (2.5, 6.5):
            box(c, f"LD_Fit{k}{y}", (x - 0.8, y - 0.1, H - 0.08), (x + 0.8, y + 0.1, H - 0.02), P["lamp"])
            light(c, f"LD_FitL{k}{y}", "AREA", (x, y, H - 0.1), 110.0, 4200.0, size=1.6, size_y=0.2, target=(x, y, 0.0))


# ====================================================================================================== H  v4 additions
def ghost_mat(name, amount=0.18):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.6
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    pr = nt.nodes.new("ShaderNodeBsdfPrincipled")
    pr.inputs["Base Color"].default_value = (0.9, 0.9, 0.9, 1)
    mx = nt.nodes.new("ShaderNodeMixShader")
    mth = nt.nodes.new("ShaderNodeMath")
    mth.operation = "MULTIPLY_ADD"
    mth.inputs[1].default_value = amount
    mth.inputs[2].default_value = 0.03
    nt.links.new(lw.outputs["Facing"], mth.inputs[0])
    nt.links.new(mth.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(pr.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], o_.inputs["Surface"])
    return m


def floor_loops(c, tag, x0, x1, y0, y1, z, pitch=0.2, r=0.012, kind="hot", amp=0.9):
    """A serpentine underfloor heating loop (hot water, flowing) between x0..x1, y0..y1 at height z."""
    pts = []
    y = y0
    k = 0
    while y <= y1:
        a, b = (x0, x1) if k % 2 == 0 else (x1, x0)
        pts += [(a, y, z), (b, y, z)]
        y += pitch
        k += 1
    m = flow_mat(f"{tag}_floorloop_{kind}", kind, "S", lam=0.6, v=0.35, amp=amp)
    path = mep.fillet([Vector(p) for p in pts], pitch * 0.45)
    ob, _ = mep.sweep(f"{tag}_Loop", c, path, r, m)
    return ob



def scan_floor(c, tag, base_mat, x_from, x_to, y0, y1, z_top, width=2.2):
    """X-ray scan: the floor stays a real floor; a band travels across it and, inside the band, the floor turns to
    glass so the pipes beneath show. Two thin light lines mark the band's edges (a scanner, not a glowing block)."""
    m = base_mat.copy()
    m.name = f"{tag}_scanfloor"
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial")
    src = out.inputs["Surface"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])
    cen = nt.nodes.new("ShaderNodeValue")
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    nt.links.new(sep.outputs["X"], sub.inputs[0])
    nt.links.new(cen.outputs[0], sub.inputs[1])
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    nt.links.new(sub.outputs[0], ab.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = width / 2
    nt.links.new(ab.outputs[0], lt.inputs[0])
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = 0.88
    nt.links.new(lt.outputs[0], k.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(k.outputs[0], mx.inputs["Fac"])
    nt.links.new(src, mx.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    line_m = emit(f"{tag}_scanline", (0.85, 0.95, 1.0), 6.0)
    lines = [box(c, f"{tag}_ScanL{i}", (-0.006, y0, z_top + 0.001), (0.006, y1, z_top + 0.004), line_m) for i in range(2)]

    def anim(n, cen=cen, nt=nt, lines=lines):
        for f, xc in ((1, x_from), (n, x_to)):
            cen.outputs[0].default_value = xc
            cen.outputs[0].keyframe_insert("default_value", frame=f)
            for i, ob in enumerate(lines):
                ob.location.x = xc + (-1 if i == 0 else 1) * width / 2
                ob.keyframe_insert("location", index=0, frame=f)
        kf_linear(nt)
        for ob in lines:
            kf_linear(ob)
    ANIM.append(anim)
    return m


def chair(c, name, x, y, rz, mat):
    r = math.radians(rz)
    for nm, sz, loc in (("S", (0.46, 0.46, 0.06), (0, 0, 0.46)), ("B", (0.46, 0.06, 0.5), (0, 0.22, 0.74))):
        lx, ly = loc[0] * math.cos(r) - loc[1] * math.sin(r), loc[0] * math.sin(r) + loc[1] * math.cos(r)
        rb(c, f"{name}{nm}", sz, (x + lx, y + ly, loc[2]), mat, 0.02, (0, 0, r))
    for k, (dx, dy) in enumerate(((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2))):
        lx, ly = dx * math.cos(r) - dy * math.sin(r), dx * math.sin(r) + dy * math.cos(r)
        cyl(c, f"{name}L{k}", 0.015, (x + lx, y + ly, 0.0), (x + lx, y + ly, 0.43), P["brass"], 8)


BQ = 2700.0


def s_banquet(ox=BQ):
    """A banquet hall set for a wedding dinner: round tables in white linen, gold chairs, chandeliers, a floral stage,
    linear slot diffusers in the coffered ceiling breathing cool air."""
    c = coll("V4_Banquet")
    W, D, H = 26.0, 18.0, 6.0
    satin = std._principled("v41_satin_white", (0.74, 0.745, 0.75), rough=0.55, coat=0.1, noise=0.01)
    box(c, "BQ_Floor", (ox - 0.2, -0.2, -0.12), (ox + W + 0.2, D + 0.2, 0.0), P["marble"])
    box(c, "BQ_Carpet", (ox + 1.0, 1.0, 0.0), (ox + W - 1.0, D - 4.0, 0.012), std._principled("v41_carpet", (0.035, 0.07, 0.08), rough=0.95, sheen=0.6, noise=0.08))
    box(c, "BQ_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), satin)
    for k in range(4):
        x = ox + 2.0 + k * 5.8
        box(c, f"BQ_Cof{k}", (x, 2.0, H - 0.4), (x + 4.4, D - 4.0, H - 0.38), satin)
        box(c, f"BQ_CofCove{k}", (x + 0.05, 2.05, H - 0.38), (x + 4.35, D - 4.05, H - 0.37), P["cove"])
        box(c, f"BQ_Slot{k}", (x + 0.2, 1.7, H - 0.402), (x + 4.2, 1.78, H - 0.4), P["plenum"])
    for nm, lo, hi in (("W", (ox - 0.3, -0.2, 0.0), (ox, D + 0.2, H)), ("E", (ox + W, -0.2, 0.0), (ox + W + 0.3, D + 0.2, H)),
                       ("S", (ox - 0.3, -0.3, 0.0), (ox + W + 0.3, 0.0, H)), ("N", (ox - 0.3, D, 0.0), (ox + W + 0.3, D + 0.3, H))):
        box(c, f"BQ_Wall{nm}", lo, hi, satin, 0.004)
    for k in range(10):                                         # fluted wall panels with sconces
        x = ox + 1.0 + k * 2.6
        box(c, f"BQ_PanelS{k}", (x, 0.0, 0.0), (x + 2.2, 0.06, 4.2), P["marble"], 0.003)
        box(c, f"BQ_ScS{k}", (x + 2.3, 0.06, 2.6), (x + 2.5, 0.12, 2.95), P["lamp"], 0.01)
        light(c, f"BQ_ScSL{k}", "POINT", (x + 2.4, 0.2, 2.8), 12.0, 2900.0, size=0.08)
    # stage with a floral backdrop
    box(c, "BQ_Stage", (ox + 6.0, D - 3.6, 0.0), (ox + 20.0, D - 0.2, 0.6), P["walnut"], 0.01)
    box(c, "BQ_Backdrop", (ox + 6.5, D - 0.5, 0.6), (ox + 19.5, D - 0.3, 5.2), std._principled("v41_backdrop", (0.80, 0.81, 0.80), rough=0.6, sheen=0.4), 0.01)
    flower = std._principled("v4_marigold", (0.85, 0.42, 0.04), rough=0.7, sheen=0.5, noise=0.08)
    blush = std._principled("v4_blush", (0.85, 0.62, 0.58), rough=0.7, sheen=0.5, noise=0.08)
    rnd = random.Random(4)
    for k in range(70):
        x = ox + 6.6 + rnd.random() * 12.8
        z = 0.7 + (abs(x - (ox + 13.0)) / 6.4) ** 2 * 4.0 * rnd.random()
        ball(c, f"BQ_Fl{k}", 0.12 + 0.08 * rnd.random(), (x, D - 0.55, z), flower if k % 3 else blush, 12)
    for k, x in enumerate((ox + 9.5, ox + 13.0, ox + 16.5)):
        rb(c, f"BQ_Sofa{k}", (1.6, 0.8, 0.8), (x, D - 1.6, 1.0), P["linen"], 0.08)
    # round tables, linen, chairs, centrepieces
    cloth = P["linen"]
    gold = std.metal_mat("v4_gold", "#C9A45C", rough=0.3, metallic=1.0, bump_str=0.01)
    chair_m = std._principled("v41_chair", (0.72, 0.72, 0.70), rough=0.5, sheen=0.4)
    for i in range(3):
        for j in range(4):
            x, y = ox + 4.0 + j * 6.0, 3.2 + i * 3.6
            cyl(c, f"BQ_T{i}{j}", 0.9, (x, y, 0.0), (x, y, 0.76), cloth, 48)
            cyl(c, f"BQ_TT{i}{j}", 0.95, (x, y, 0.74), (x, y, 0.77), cloth, 48)
            cyl(c, f"BQ_CP{i}{j}", 0.06, (x, y, 0.77), (x, y, 1.15), gold, 16)
            ball(c, f"BQ_CPf{i}{j}", 0.18, (x, y, 1.25), flower if (i + j) % 2 else blush, 16)
            for k in range(8):
                a = 2 * math.pi * k / 8
                chair(c, f"BQ_C{i}{j}{k}", x + 1.25 * math.cos(a), y + 1.25 * math.sin(a), math.degrees(a) + 90.0, chair_m)
                cyl(c, f"BQ_Pl{i}{j}{k}", 0.13, (x + 0.7 * math.cos(a), y + 0.7 * math.sin(a), 0.77), (x + 0.7 * math.cos(a), y + 0.7 * math.sin(a), 0.785), P["ceramic"], 20)
    for k, (x, y) in enumerate(((ox + 7.0, 6.8), (ox + 13.0, 6.8), (ox + 19.0, 6.8))):
        for j in range(12):
            a = 2 * math.pi * j / 12
            ball(c, f"BQ_Ch{k}{j}", 0.07, (x + 0.6 * math.cos(a), y + 0.6 * math.sin(a), H - 1.3 - 0.15 * (j % 3)), P["lamp"], 12)
        ball(c, f"BQ_ChC{k}", 0.25, (x, y, H - 1.4), P["lamp"], 20)
        light(c, f"BQ_ChL{k}", "POINT", (x, y, H - 1.4), 140.0, 3200.0, size=0.6)
    lookdev.add_coanda_airflow(c, "BQ_Air", (ox + W / 2, 2.4, H - 0.9), (20.0, 1.4, 0.9), density=0.05)
    dl(c, "BQ", [(ox + x, y) for x in (3.0, 9.0, 15.0, 21.0) for y in (4.5, 10.5)], H - 0.4, power=55.0, temp=3600.0)


GYM = 3000.0


def s_gym(ox=GYM):
    """The hotel gym at sunrise: treadmills facing the glass, a rack of dumbbells, a mirror wall, cassettes."""
    c = coll("V4_Gym")
    W, D, H = 14.0, 9.0, 3.2
    box(c, "GY_Floor", (ox - 0.2, -0.2, -0.12), (ox + W + 0.2, D + 0.2, 0.0), std._principled("v4_rubber", (0.06, 0.065, 0.07), rough=0.85, noise=0.08))
    box(c, "GY_Wood", (ox + 0.2, 0.2, 0.0), (ox + 5.0, D - 0.2, 0.01), P["oak"])
    box(c, "GY_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["plaster_dk"])
    box(c, "GY_WallW", (ox - 0.3, -0.2, 0.0), (ox, D + 0.2, H), P["wall"], 0.004)
    box(c, "GY_Mirror", (ox + 0.0, 0.5, 0.3), (ox + 0.03, D - 0.5, 2.6), P["steel"], 0.002)
    box(c, "GY_WallS", (ox - 0.3, -0.3, 0.0), (ox + W + 0.3, 0.0, H), P["wall"], 0.004)
    box(c, "GY_WallE", (ox + W, -0.2, 0.0), (ox + W + 0.3, D + 0.2, H), P["walnut"], 0.004)
    K.wall(c, "GY_WallN", ox - 0.3, ox + W + 0.3, 0.0, H, D, 0.25, P["wall"], [(ox + 0.5, ox + W - 0.5, 0.0, H - 0.3)])
    K.slider(c, "GY_Glass", ox + 0.5, ox + W - 0.5, 0.0, H - 0.3, D, panels=5, portal=True)
    city(c, ox - 200.0, ox + 200.0, D + 60.0, D + 220.0, z0=-20.0, seed=33, hmin=10.0, hmax=40.0)
    box(c, "GY_Ground", (ox - 400.0, D + 2.0, -20.4), (ox + 400.0, D + 500.0, -20.0), P["concrete"])
    tm = std._principled("v4_tm", (0.05, 0.05, 0.055), rough=0.4, noise=0.02)
    belt = std._principled("v4_belt", (0.02, 0.02, 0.02), rough=0.8, noise=0.1)
    for k in range(5):                                         # treadmills facing the window
        x = ox + 5.6 + k * 1.6
        box(c, f"GY_TMBase{k}", (x, 5.2, 0.0), (x + 0.9, 7.3, 0.22), tm, 0.02)
        box(c, f"GY_TMBelt{k}", (x + 0.1, 5.3, 0.22), (x + 0.8, 7.0, 0.235), belt)
        for sx in (x + 0.05, x + 0.8):
            box(c, f"GY_TMPost{k}{sx:.1f}", (sx, 7.0, 0.2), (sx + 0.05, 7.1, 1.3), P["steel"], 0.01)
        box(c, f"GY_TMCon{k}", (x, 7.0, 1.25), (x + 0.9, 7.35, 1.45), tm, 0.02)
        box(c, f"GY_TMScr{k}", (x + 0.2, 7.0, 1.3), (x + 0.7, 7.01, 1.42), emit(f"v4_scr{k}", (0.3, 0.6, 1.0), 1.5))
        rb(c, f"GY_Towel{k}", (0.5, 0.06, 0.3), (x + 0.45, 7.36, 1.25), P["linen"], 0.02)
    for k in range(2):                                         # dumbbell rack along the mirror
        box(c, f"GY_Rack{k}", (ox + 0.6, 1.0 + k * 2.6, 0.2 + k * 0.0), (ox + 1.2, 3.2 + k * 2.6, 0.24), P["steel"], 0.005)
        for j in range(8):
            y = 1.15 + k * 2.6 + j * 0.27
            cyl(c, f"GY_DB{k}{j}", 0.06 + 0.005 * j, (ox + 0.75, y, 0.32), (ox + 1.05, y, 0.32), tm, 16)
    for k in range(3):
        box(c, f"GY_Bench{k}", (ox + 2.4, 1.2 + k * 2.4, 0.0), (ox + 3.8, 1.6 + k * 2.4, 0.45), P["leather"], 0.03)
    prop(c, "potted_plant_02", "GY_Plant", (ox + W - 0.8, D - 0.8, 0.0), 0.0, 1.5)
    for k, x in enumerate((ox + 4.0, ox + 9.5)):
        asset(c, "cassette_4way", "STD_cassette_4way", f"GY_Cas{k}", (x, 4.5, H), 0.0)
        lookdev.add_coanda_airflow(c, f"GY_Air{k}", (x, 4.5, H - 0.35), (2.4, 2.4, 0.6), density=0.06)
    dl(c, "GY", [(ox + x, y) for x in (2.0, 6.5, 11.5) for y in (2.0, 7.0)], H, power=50.0, temp=4000.0)


SPS = 3300.0


def s_spa_suite(ox=SPS, xray=False):
    """The spa (v4.1, Dev: 'no tan walls, no backrooms, a real interior'): a white-marble treatment room with a proper
    treatment bed, towel shelves, oil trolley, heated towel rail, pendant and a garden window; a relaxation lounge with
    oak loungers, tea, plants and a fluted white wall. Neutral light. xray: the lounge floor turns to glass and the
    underfloor hot-water loops show, flowing."""
    c = coll("V4_SpaSuite")
    W, D, H = 14.0, 8.0, 3.2
    white_m = P["wall"]
    floor_m = scan_floor(c, f"SS{xray}", P["marble"], ox + 6.6, ox + W - 0.8, 0.0, D, 0.0, width=2.4) if xray else P["marble"]
    fluted = std._principled("v41_fluted", (0.86, 0.86, 0.85), rough=0.35, coat=0.2, noise=0.02)
    charcoal = std._principled("v41_charcoal", (0.05, 0.055, 0.06), rough=0.5, noise=0.02)
    box(c, "SS_Floor", (ox - 0.2, -0.2, -0.03), (ox + W + 0.2, D + 0.2, 0.0), floor_m)
    box(c, "SS_Screed", (ox - 0.2, -0.2, -0.22), (ox + W + 0.2, D + 0.2, -0.15), P["concrete"])
    if xray:
        box(c, "SS_Insul", (ox - 0.2, -0.2, -0.15), (ox + W + 0.2, D + 0.2, -0.13), std._principled("v41_insul", (0.55, 0.57, 0.6), rough=0.8))
        floor_loops(c, "SS", ox + 6.4, ox + W - 0.3, 0.3, D - 0.3, -0.08, pitch=0.2, r=0.018, kind=xray, amp=0.7)
    box(c, "SS_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), white_m)
    box(c, "SS_Cove", (ox + 0.3, 0.3, H - 0.02), (ox + W - 0.3, 0.34, H), P["cove"])
    box(c, "SS_WallW", (ox - 0.3, -0.2, 0.0), (ox, D + 0.2, H), white_m, 0.004)
    box(c, "SS_WallE", (ox + W, -0.2, 0.0), (ox + W + 0.3, D + 0.2, H), white_m, 0.004)
    box(c, "SS_WallS", (ox - 0.3, -0.3, 0.0), (ox + W + 0.3, 0.0, H), white_m, 0.004)
    K.wall(c, "SS_WallN", ox - 0.3, ox + W + 0.3, 0.0, H, D, 0.25, white_m, [(ox + 0.8, ox + 5.0, 0.5, H - 0.3), (ox + 7.0, ox + 13.4, 0.0, H - 0.3)])
    K.slider(c, "SS_Win1", ox + 0.8, ox + 5.0, 0.5, H - 0.3, D, panels=2, portal=True)
    K.slider(c, "SS_Win2", ox + 7.0, ox + 13.4, 0.0, H - 0.3, D, panels=4, portal=True)
    box(c, "SS_Garden", (ox - 40.0, D + 0.3, -0.2), (ox + W + 40.0, D + 40.0, -0.05), P["grass"])
    box(c, "SS_GWall", (ox - 20.0, D + 9.0, 0.0), (ox + W + 20.0, D + 9.4, 2.6), white_m, 0.01)
    for k in range(9):
        prop(c, "tree_small_02" if k % 2 else "shrub_02", f"SS_GTree{k}", (ox - 2.0 + k * 2.2, D + 4.0 + (k % 3), 0.0), 40.0 * k, 1.4 if k % 2 else 1.6)
    # divider with a wide opening
    box(c, "SS_DivA", (ox + 6.0, 0.0, 0.0), (ox + 6.15, 2.6, H), white_m, 0.003)
    box(c, "SS_DivB", (ox + 6.0, 5.0, 0.0), (ox + 6.15, D, H), white_m, 0.003)
    box(c, "SS_DivTop", (ox + 6.0, 2.6, 2.5), (ox + 6.15, 5.0, H), white_m, 0.003)
    # --- treatment room (0..6): fluted white feature wall, treatment bed, shelves, trolley, towel rail, pendant
    for k in range(26):
        y = 1.2 + k * 0.17
        rb(c, f"SS_Flute{k}", (0.06, 0.12, 2.6), (ox + 0.05, y, 1.3), fluted, 0.03)
    box(c, "SS_FluteCove", (ox + 0.12, 1.1, 2.62), (ox + 0.16, 5.7, 2.64), P["cove"])
    bx, by = ox + 2.4, 3.4
    for k, (dx, dy) in enumerate(((-0.32, -0.85), (0.32, -0.85), (-0.32, 0.85), (0.32, 0.85))):
        box(c, f"SS_BedLeg{k}", (bx + dx - 0.03, by + dy - 0.03, 0.0), (bx + dx + 0.03, by + dy + 0.03, 0.62), P["oak"], 0.005)
    box(c, "SS_BedFrame", (bx - 0.36, by - 0.95, 0.55), (bx + 0.36, by + 0.95, 0.62), P["oak"], 0.01)
    rb(c, "SS_BedPad", (0.74, 1.92, 0.1), (bx, by, 0.68), std._principled("v41_pad", (0.80, 0.80, 0.79), rough=0.7, sheen=0.4), 0.04)
    rb(c, "SS_FaceCradle", (0.3, 0.26, 0.08), (bx, by + 1.06, 0.66), std._principled("v41_pad2", (0.80, 0.80, 0.79), rough=0.7), 0.04)
    rb(c, "SS_BedTowel", (0.76, 0.9, 0.02), (bx, by - 0.4, 0.745), P["linen"], 0.008)
    rb(c, "SS_BedRunner", (0.78, 0.18, 0.025), (bx, by - 0.65, 0.755), P["fabric_t"], 0.008)
    for k in range(3):                                         # rolled towels at the foot of the bed
        cyl(c, f"SS_BedRoll{k}", 0.05, (bx - 0.25 + k * 0.17, by - 0.85, 0.79), (bx - 0.25 + k * 0.17, by - 0.6, 0.79), P["linen"], 16)
    box(c, "SS_Rug", (bx - 1.0, by - 1.6, 0.0), (bx + 1.0, by + 1.6, 0.01), std._principled("v41_rug", (0.55, 0.56, 0.57), rough=0.95, sheen=0.4, noise=0.06))
    # open oak shelves: folded towels, bowls, plants, candles
    sx0 = ox + 4.4
    for k in range(4):
        box(c, f"SS_Shelf{k}", (sx0, 0.15, 0.3 + k * 0.5), (sx0 + 1.4, 0.55, 0.34 + k * 0.5), P["oak"], 0.004)
    for k in range(2):
        box(c, f"SS_ShelfSide{k}", (sx0 + k * 1.36, 0.15, 0.0), (sx0 + k * 1.36 + 0.04, 0.55, 2.0), P["oak"], 0.003)
    for k in range(3):
        for j in range(3):
            rb(c, f"SS_TowelSt{k}{j}", (0.36, 0.32, 0.07), (sx0 + 0.25 + k * 0.45, 0.35, 0.38 + j * 0.075), P["linen"], 0.02)
    for k in range(3):
        cyl(c, f"SS_Bowl{k}", 0.09, (sx0 + 0.3 + k * 0.45, 0.35, 0.84), (sx0 + 0.3 + k * 0.45, 0.35, 0.9), P["ceramic"], 24)
    prop(c, "ceramic_vase_02", "SS_ShVase", (sx0 + 1.0, 0.35, 1.34), 0.0, 0.9)
    prop(c, "potted_plant_04", "SS_ShPlant", (sx0 + 0.4, 0.35, 1.84), 0.0, 0.55)
    for k in range(3):
        cyl(c, f"SS_Candle{k}", 0.035, (sx0 + 0.2 + k * 0.12, 0.35, 1.34), (sx0 + 0.2 + k * 0.12, 0.35, 1.42 + 0.04 * k), P["ceramic"], 16)
        light(c, f"SS_CandleL{k}", "POINT", (sx0 + 0.2 + k * 0.12, 0.35, 1.5 + 0.04 * k), 1.2, 2000.0, size=0.02)
    # oil trolley (charcoal + amber glass bottles + stones)
    box(c, "SS_Trolley", (bx + 0.7, by + 0.2, 0.0), (bx + 1.2, by + 0.7, 0.85), charcoal, 0.01)
    amber = std._principled("v41_amber_glass", (0.45, 0.22, 0.05), rough=0.08, trans=0.7, ior=1.5)
    for k in range(4):
        cyl(c, f"SS_Oil{k}", 0.03, (bx + 0.78 + (k % 2) * 0.14, by + 0.3 + (k // 2) * 0.18, 0.85), (bx + 0.78 + (k % 2) * 0.14, by + 0.3 + (k // 2) * 0.18, 1.0), amber, 16)
    for k in range(5):
        ball(c, f"SS_Stone{k}", 0.035, (bx + 1.02 + (k % 2) * 0.05, by + 0.32 + k * 0.07, 0.88), charcoal, 12)
    # heated towel rail (chrome) by the door, fed by hot water
    for k in range(7):
        tube(c, f"SS_Rail{k}", [(ox + 5.95, 5.3, 0.55 + k * 0.18), (ox + 5.95, 6.4, 0.55 + k * 0.18)], 0.012, P["steel"])
    for y in (5.3, 6.4):
        cyl(c, f"SS_RailPost{y:.0f}", 0.016, (ox + 5.95, y, 0.45), (ox + 5.95, y, 1.75), P["steel"], 12)
    rb(c, "SS_RailTowel", (0.05, 0.9, 0.6), (ox + 5.9, 5.85, 1.3), P["linen"], 0.02)
    ball(c, "SS_Pendant", 0.22, (bx, by, 2.15), P["lamp"], 32)
    cyl(c, "SS_PendCord", 0.004, (bx, by, 2.37), (bx, by, H), charcoal, 8)
    light(c, "SS_PendL", "POINT", (bx, by, 2.15), 35.0, 3000.0, size=0.2)
    drapes(c, "SS_Tr", ox + 0.9, ox + 4.9, D - 0.3, H - 0.1)
    prop(c, "potted_plant_02", "SS_Plant1", (ox + 5.4, D - 0.7, 0.0), 0.0, 1.4)
    stool = std._principled("v41_stool", (0.82, 0.80, 0.76), rough=0.6, sheen=0.4)
    cyl(c, "SS_Stool", 0.22, (bx + 0.9, by - 0.9, 0.45), (bx + 0.9, by - 0.9, 0.52), stool, 24)
    cyl(c, "SS_StoolLeg", 0.03, (bx + 0.9, by - 0.9, 0.0), (bx + 0.9, by - 0.9, 0.45), P["steel"], 12)
    # --- relaxation lounge (6.15..14): loungers facing the garden, tea, plants, fluted wall
    for k in range(24):
        x = ox + 6.6 + k * 0.3
        rb(c, f"SS_LFlute{k}", (0.12, 0.06, 2.6), (x, 0.05, 1.3), fluted, 0.03)
    for k in range(4):
        x = ox + 7.0 + k * 1.6
        box(c, f"SS_LngBase{k}", (x, 3.2, 0.0), (x + 0.75, 5.2, 0.32), P["oak"], 0.02)
        rb(c, f"SS_LngSeat{k}", (0.72, 1.3, 0.1), (x + 0.375, 4.55, 0.38), P["linen"], 0.04)
        rb(c, f"SS_LngBack{k}", (0.72, 0.75, 0.1), (x + 0.375, 3.6, 0.6), P["linen"], 0.04, (math.radians(-40), 0, 0))
        rb(c, f"SS_LngThrow{k}", (0.74, 0.35, 0.03), (x + 0.375, 4.9, 0.45), P["fabric_t"], 0.01)
        if k < 3:
            prop(c, "side_table_01", f"SS_LngT{k}", (x + 1.18, 4.0, 0.0), 0.0, 0.8)
            cyl(c, f"SS_Tea{k}", 0.04, (x + 1.18, 4.0, 0.48), (x + 1.18, 4.0, 0.56), P["ceramic"], 16)
    for k, (x, y) in enumerate(((ox + 6.5, 0.8), (ox + 13.4, 0.8), (ox + 13.4, 6.0))):
        prop(c, "potted_plant_02", f"SS_LPlant{k}", (x, y, 0.0), 30.0 * k, 1.5)
    prop(c, "sofa_02", "SS_Sofa", (ox + 10.2, 1.2, 0.0), 0.0, 1.0)
    prop(c, "modern_coffee_table_01", "SS_Coffee", (ox + 10.2, 2.3, 0.0), 0.0, 1.0)
    dl(c, "SS", [(ox + x, y) for x in (1.5, 3.4, 5.0, 7.8, 10.2, 12.6) for y in (1.6, 5.6)], H, power=32.0, temp=2900.0)


LINE = 3600.0


def s_lineup(ox=LINE):
    """All seven sizes, side by side in the studio: one AVITOR design, scaled by model (3 to 20 TR)."""
    c = coll("V4_Lineup")
    fm = std._principled("v4_stage", (0.04, 0.042, 0.046), rough=0.38, coat=0.25, noise=0.02)
    box(c, "LN_Floor", (ox - 40.0, -30.0, -0.1), (ox + 40.0, 30.0, 0.0), fm)
    box(c, "LN_Back", (ox - 40.0, 6.0, 0.0), (ox + 40.0, 6.3, 14.0), std._principled("v4_stage_wall", (0.035, 0.036, 0.04), rough=0.95, noise=0.02))
    scales = [0.80, 1.0, 1.18, 1.27, 1.35, 1.48, 1.60]
    x = ox
    for k, s_ in enumerate(scales):
        w = 1.08 * s_
        x += w / 2 + (0.35 if k else 0.0)
        o = asset(c, "avitor", "STD_avitor__5tr_closed", f"LN_AV{k}", (x, 0.0, 0.0), -8.0)
        o.scale = (s_, s_, s_)
        box(c, f"LN_Pad{k}", (x - w / 2 - 0.05, -0.32 * s_, 0.0), (x + w / 2 + 0.05, 0.32 * s_, 0.02), P["marble_dk"], 0.004)
        x += w / 2
    light(c, "LN_Key", "AREA", (ox + 4.0, -6.0, 5.0), 2600.0, 5200.0, size=6.0, target=(ox + 4.5, 0.0, 1.0))
    light(c, "LN_Rim", "AREA", (ox + 4.5, 4.5, 4.5), 1400.0, 6500.0, size=5.0, target=(ox + 4.5, 0.0, 1.2))
    light(c, "LN_Fill", "AREA", (ox - 2.0, -4.0, 1.5), 300.0, 4800.0, size=3.0, target=(ox + 4.5, 0.0, 0.8))


# ====================================================================================================== shots
LIGHT = {   # world: hdri, strength, rotation, tint; sun; exposure. Shaped light, never flat: low sun, practicals on.
    "arrival":  dict(hdri="evening_road_01_puresky", ws=0.55, wr=210.0, tint=(0.92, 0.95, 1.05), exposure=0.2,
                     sun=dict(elev=9.0, az=200.0, energy=2.4, temp=3800.0)),
    "lobby_eve": dict(hdri="evening_road_01_puresky", ws=0.30, wr=80.0, tint=(0.80, 0.88, 1.10), exposure=0.6, sun=None),
    "room":     dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=0.55, wr=140.0, tint=(1.0, 0.97, 0.93), exposure=0.0,
                     sun=dict(elev=22.0, az=10.0, energy=3.0, temp=4600.0)),
    "room_eve": dict(hdri="evening_road_01_puresky", ws=0.35, wr=300.0, tint=(0.85, 0.90, 1.08), exposure=0.5,
                     sun=dict(elev=4.0, az=10.0, energy=1.2, temp=3300.0)),
    "winter":   dict(hdri="kloppenheim_06_puresky", ws=0.40, wr=60.0, tint=(0.82, 0.88, 1.0), exposure=0.5,
                     sun=dict(elev=7.0, az=10.0, energy=0.5, temp=7000.0)),
    "service":  dict(hdri="kloppenheim_06_puresky", ws=0.05, wr=0.0, tint=(1, 1, 1), exposure=0.5, sun=None),
    "dusk":     dict(hdri="evening_road_01_puresky", ws=0.75, wr=210.0, tint=(0.76, 0.88, 1.12), exposure=0.35,
                     sun=dict(elev=3.0, az=230.0, energy=1.0, temp=3200.0)),
    "night":    dict(hdri="dikhololo_night", ws=0.45, wr=0.0, tint=(0.85, 0.9, 1.1), exposure=0.9, sun=None),
    "day":      dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=0.60, wr=140.0, tint=(1.0, 0.98, 0.95), exposure=-0.5,
                     sun=dict(elev=32.0, az=55.0, energy=3.6, temp=5400.0)),
    "studio":   dict(hdri="kloppenheim_06_puresky", ws=0.02, wr=0.0, tint=(1, 1, 1), exposure=0.1, sun=None),
    "spa":      dict(hdri="evening_road_01_puresky", ws=0.35, wr=30.0, tint=(0.80, 0.88, 1.1), exposure=0.5,
                     sun=dict(elev=3.0, az=5.0, energy=0.8, temp=3200.0)),
    "kitchen":  dict(hdri="kloppenheim_06_puresky", ws=0.08, wr=0.0, tint=(1, 1, 1), exposure=0.25, sun=None),
    "banquet":  dict(hdri="evening_road_01_puresky", ws=0.05, wr=0.0, tint=(1, 1, 1), exposure=-0.2, sun=None),
    "gym":      dict(hdri="evening_road_01_puresky", ws=0.6, wr=100.0, tint=(1.0, 0.95, 0.9), exposure=0.1,
                     sun=dict(elev=6.0, az=0.0, energy=2.2, temp=3600.0)),
    "spa_in":   dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=0.5, wr=200.0, tint=(0.94, 0.97, 1.04), exposure=0.35,
                     sun=dict(elev=18.0, az=190.0, energy=1.8, temp=6200.0)),
    "laundry":  dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=0.35, wr=180.0, tint=(1.0, 0.97, 0.92), exposure=-0.35,
                     sun=dict(elev=20.0, az=180.0, energy=2.2, temp=4300.0)),
}
LX = LOB + 10.0
SHOTS_FILM = [
    # key, secs, scene, light, camera keys [(t, loc, target)], extras
    ("H01", 11.0, "lobby", "arrival", [(0, (LX, -12.0, 1.65), (LX, 15.0, 2.2)), (0.5, (LX, -1.6, 1.65), (LX, 15.0, 2.2)), (1, (LX - 0.3, 7.6, 1.7), (LX - 0.3, 15.0, 2.1))], dict(lens=24.0, shift_y=0.06)),
    ("H03", 6.4, "guest", "room_eve", [(0, (GF + 1.2, 1.0, 1.6), (GF + 16.0, 1.0, 1.5)), (0.55, (RX0 + 1.6, 1.0, 1.6), (RX0 + 6.0, 1.7, 1.5)), (1, (RX0 + 2.35, 3.1, 1.6), (RX0 + 2.0, RY1, 1.4))], dict(lens=22.0)),
    ("H04", 4.5, "guest", "room", [(0, (RX0 + 1.3, 3.2, 1.5), (RX1 - 0.8, 3.7, 1.4)), (1, (RX0 + 1.6, 3.3, 1.5), (RX1 - 0.8, 3.75, 1.38))], dict(lens=24.0)),
    ("H16b", 5.5, "spa", "spa", [(0, (SPA + 14.4, 6.2, 2.05), (SPA + 17.5, 9.5, 0.35)), (1, (SPA + 14.9, 6.5, 1.95), (SPA + 17.5, 9.5, 0.35))], dict(lens=26.0)),
    ("H05", 5.0, "guest_today", "room", [(0, (RX0 + 2.4, -2.4, 3.0), (RX0 + 2.4, 8.0, 3.3)), (1, (RX0 + 1.2, -2.2, 3.0), (RX0 + 4.0, 8.0, 3.3))], dict(lens=20.0)),
    ("H05b", 2.2, "riser_today", "service", [(0, (RIS + 1.3, -2.6, 1.6), (RIS + 1.3, 1.6, 1.8)), (1, (RIS + 1.3, -2.6, 12.0), (RIS + 1.3, 1.6, 12.2))], dict(lens=24.0)),
    ("H05c", 5.4, "roof_today", "dusk", [(0, (ROOF + 6.4, -7.2, 1.5), (ROOF + 6.4, 1.0, 3.2)), (1, (ROOF + 6.4, -6.7, 1.5), (ROOF + 6.4, 1.0, 3.5))], dict(lens=22.0, shift_y=0.16)),
    ("H06", 8.6, "boiler", "service", [(0, (900.0 + 1.0, 0.8, 1.6), (900.0 + 5.0, 5.0, 1.3)), (1, (900.0 + 2.0, 1.4, 1.55), (900.0 + 4.6, 5.0, 1.2))], dict(lens=24.0)),
    ("H07", 7.0, "studio", "studio", [(0, (STU - 1.2, -4.6, 1.0), (STU, 0.0, 0.75)), (1, (STU - 0.7, -3.4, 0.95), (STU, 0.0, 0.75))], dict(lens=40.0, rise=True, fan=True)),
    ("H08", 9.0, "guest_avitor", "room", [(0, (RX0 + 2.4, -2.6, 3.0), (RX0 + 2.4, 8.0, 3.3)), (1, (RX0 + 2.4, -1.6, 2.95), (RX0 + 2.4, 8.0, 3.25))], dict(lens=20.0)),
    ("H09", 10.0, "studio_open", "studio", [(0, (STU - 1.9, -2.9, 1.1), (STU, 0.0, 0.75)), (1, (STU + 0.9, -3.2, 1.05), (STU, 0.0, 0.75))], dict(lens=35.0)),
    ("H10", 7.6, "roof_avitor", "dusk", [(0, (ROOF + 6.6, -8.0, 1.75), (ROOF + 6.6, 1.0, 1.2)), (1, (ROOF + 6.6, -6.4, 1.65), (ROOF + 6.6, 1.0, 1.2))], dict(lens=26.0, fan=True)),
    ("H11", 10.4, "guest_avitor", "room_eve", [(0, (RX1 - 0.4, RY1 - 0.5, 1.6), (RX0 + 1.1, 6.3, 1.3)), (1, (RX1 - 0.5, RY1 - 1.0, 1.6), (RX0 + 1.0, 6.4, 1.3))], dict(lens=17.0, shift_y=0.14)),
    ("H12", 6.0, "roof_avitor", "night", [(0, (ROOF + 3.0, -3.8, 1.6), (ROOF + 1.6, 0.2, 1.1)), (1, (ROOF + 3.4, -3.4, 1.6), (ROOF + 1.4, 0.2, 1.1))], dict(lens=26.0, fan=True)),
    ("H13", 4.6, "guest", "room", [(0, (RX0 + 1.3, 3.2, 1.5), (RX1 - 0.8, 3.7, 1.4)), (1, (RX0 + 1.6, 3.3, 1.5), (RX1 - 0.8, 3.75, 1.38))], dict(lens=24.0)),
    ("H14", 4.3, "kitchen", "kitchen", [(0, (KIT + 3.9, 3.4, 1.6), (KIT + 2.6, 5.7, 1.15)), (1, (KIT + 3.6, 3.7, 1.58), (KIT + 2.6, 5.7, 1.12))], dict(lens=24.0)),
    ("H15", 6.5, "laundry", "laundry", [(0, (LAU + 1.2, 6.2, 1.6), (LAU + 12.0, 9.3, 1.05)), (1, (LAU + 6.5, 6.4, 1.6), (LAU + 16.0, 9.3, 1.05))], dict(lens=22.0)),
    ("H15b", 4.0, "laundry", "laundry", [(0, (LAU + 15.8, 1.2, 1.6), (LAU + 12.5, 5.6, 1.0)), (1, (LAU + 15.2, 1.6, 1.5), (LAU + 12.0, 5.6, 0.95))], dict(lens=28.0)),
    ("H16", 6.6, "spa", "spa", [(0, (SPA + 1.6, 1.0, 1.55), (SPA + 12.0, 9.0, 0.6)), (1, (SPA + 4.6, 1.4, 1.55), (SPA + 17.6, 9.6, 0.8))], dict(lens=22.0)),
    ("H17", 10.8, "guest_winter", "winter", [(0, (RX1 - 0.5, 5.0, 1.65), (RX0 + 0.8, RY1 - 0.4, 2.0)), (1, (RX1 - 0.7, 5.5, 1.6), (RX0 + 0.8, RY1 - 0.2, 2.0))], dict(lens=20.0, shift_y=0.14)),
    ("H18", 10.2, "roof_avitor", "day", [(0, (ROOF + 1.0, -3.6, 1.55), (ROOF + 5.0, 0.4, 1.1)), (1, (ROOF + 5.6, -3.6, 1.55), (ROOF + 9.6, 0.4, 1.1))], dict(lens=26.0, fan=True)),
    ("H19", 5.4, "roof_today", "day", [(0, (ROOF + 6.4, -9.5, 2.1), (ROOF + 6.4, 1.0, 1.9)), (1, (ROOF + 6.4, -8.9, 2.1), (ROOF + 6.4, 1.0, 1.9))], dict(lens=24.0)),
    ("H20", 9.0, "roof_avitor", "day", [(0, (ROOF + 6.4, -8.9, 2.1), (ROOF + 6.4, 1.0, 1.9)), (1, (ROOF + 6.4, -8.0, 2.0), (ROOF + 6.4, 1.0, 1.8))], dict(lens=24.0, fan=True)),
    ("H21", 9.8, "roof_avitor", "dusk", [(0, (ROOF + 9.0, -2.4, 1.45), (ROOF + 6.6, 0.2, 1.0)), (1, (ROOF + 8.6, -2.0, 1.4), (ROOF + 6.6, 0.2, 1.0))], dict(lens=30.0, fan=True, safe=True)),
    ("H23", 6.2, "studio_open", "studio", [(0, (STU + 1.6, -2.4, 1.3), (STU, 0.0, 0.8)), (1, (STU + 2.2, -1.6, 1.3), (STU, 0.0, 0.8))], dict(lens=35.0)),
    ("H24", 6.6, "roof_avitor", "dusk", [(0, (ROOF + 6.6, -4.5, 1.6), (ROOF + 6.6, 1.0, 1.4)), (1, (ROOF + 6.6, -16.0, 7.0), (ROOF + 6.6, 1.0, 0.8))], dict(lens=26.0, fan=True, level=False)),
    ("H25", 6.6, "lobby", "lobby_eve", [(0, (LOB + 7.6, 12.2, 1.6), (LOB + 12.0, 0.0, 2.2)), (1, (LOB + 8.4, 11.8, 1.6), (LOB + 12.5, 0.0, 2.2))], dict(lens=24.0, shift_y=0.06)),
    ("H30", 9.0, "banquet", "banquet", [(0, (BQ + 1.4, 1.0, 1.7), (BQ + 14.0, 14.0, 1.6)), (1, (BQ + 5.0, 1.6, 1.75), (BQ + 15.0, 14.5, 1.6))], dict(lens=22.0, shift_y=0.06)),
    ("H31", 6.5, "gym", "gym", [(0, (GYM + 3.2, 1.0, 1.6), (GYM + 9.0, 7.2, 1.2)), (1, (GYM + 4.6, 1.4, 1.6), (GYM + 10.5, 7.2, 1.2))], dict(lens=22.0, shift_y=0.06)),
    ("H32", 8.0, "spa_suite", "spa_in", [(0, (SPS + 5.3, 0.9, 1.6), (SPS + 1.6, 4.6, 0.9)), (1, (SPS + 4.9, 1.3, 1.55), (SPS + 1.5, 4.8, 0.9))], dict(lens=22.0)),
    ("H33", 8.0, "spa_suite", "spa_in", [(0, (SPS + 7.0, 1.6, 1.6), (SPS + 8.0, 7.5, 1.4)), (1, (SPS + 8.6, 1.9, 1.6), (SPS + 8.4, 7.5, 1.35))], dict(lens=22.0)),
    ("H34", 7.0, "spa_suite_x", "spa_in", [(0, (SPS + 6.6, 0.8, 1.75), (SPS + 10.2, 4.8, 0.0)), (1, (SPS + 7.2, 0.9, 1.7), (SPS + 10.8, 4.8, 0.0))], dict(lens=20.0, level=False)),
    ("H37", 6.0, "spa_suite_c", "spa_in", [(0, (SPS + 13.4, 0.9, 1.75), (SPS + 9.8, 4.8, 0.0)), (1, (SPS + 12.8, 1.0, 1.7), (SPS + 9.2, 4.8, 0.0))], dict(lens=20.0, level=False)),
    ("H35", 8.0, "guest_floor", "winter", [(0, (RX1 - 0.5, 5.0, 1.7), (RX0 + 2.6, 7.4, 0.0)), (1, (RX1 - 0.7, 5.6, 1.65), (RX0 + 2.4, 7.6, 0.0))], dict(lens=20.0, level=False)),
    ("H36", 9.0, "lineup", "studio", [(0, (LINE + 4.0, -12.5, 1.5), (LINE + 5.2, 0.0, 1.0)), (1, (LINE + 6.0, -12.0, 1.45), (LINE + 5.6, 0.0, 1.0))], dict(lens=28.0, fan=True)),
    ("H26", 4.4, "studio", "studio", [(0, (STU - 0.4, -4.4, 0.95), (STU, 0.0, 0.75)), (1, (STU - 0.2, -4.0, 0.95), (STU, 0.0, 0.75))], dict(lens=40.0, fan=True)),
]
BUILD = {"lobby": lambda: s_lobby(), "guest": lambda: s_guest(mode="day"), "guest_today": lambda: s_guest(mode="today"),
         "guest_avitor": lambda: s_guest(mode="avitor"), "guest_winter": lambda: s_guest(mode="winter"),
         "riser_today": lambda: s_riser(mode="today"), "riser_avitor": lambda: s_riser(mode="avitor"), "boiler": lambda: s_boiler(),
         "roof_today": lambda: s_roof(mode="today"), "roof_avitor": lambda: s_roof(mode="avitor"), "studio": lambda: s_studio(),
         "studio_open": lambda: s_studio(open_=True), "spa": lambda: s_spa(), "kitchen": lambda: s_kitchen(), "laundry": lambda: s_laundry(),
         "banquet": lambda: s_banquet(), "gym": lambda: s_gym(), "spa_suite": lambda: s_spa_suite(), "spa_suite_x": lambda: s_spa_suite(xray="hot"), "spa_suite_c": lambda: s_spa_suite(xray="cold"),
         "guest_floor": lambda: s_guest(mode="winterfloor"), "lineup": lambda: s_lineup()}


def frames_of(secs):
    return int(round(secs * FPS))


def cam_path(name, keys, lens=28.0, fstop=5.6, shift_y=0.0, frames=120, level=True):
    cd = bpy.data.cameras.new(name)
    o = bpy.data.objects.new(name, cd)
    C.objects.link(o)
    for t, loc, tgt in keys:
        f = 1 + round(t * (frames - 1))
        o.location = loc
        lookdev.aim_camera(o, tgt, lens_mm=lens, fstop=fstop, focus_dist=(Vector(tgt) - Vector(loc)).length, shift_y=shift_y, level=level)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f)
    return o


def world(L):
    lookdev.setup_hdri_world(sc, os.path.join(HDRI_DIR, f"{L['hdri']}_2k.hdr"), strength=L["ws"], rot_z_deg=L["wr"], tint=L["tint"])
    su = L.get("sun")
    if su:
        sd = bpy.data.lights.new("V3_Sun", "SUN")
        sd.angle = math.radians(0.6)
        sd.energy = su["energy"]
        sd.use_nodes = True
        bb = sd.node_tree.nodes.new("ShaderNodeBlackbody")
        bb.inputs["Temperature"].default_value = su["temp"]
        sd.node_tree.links.new(bb.outputs["Color"], sd.node_tree.nodes["Emission"].inputs["Color"])
        so = bpy.data.objects.new("V3_Sun", sd)
        C.objects.link(so)
        el, az = math.radians(su["elev"]), math.radians(su["az"])
        src = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
        so.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()


CUR_KEY = ""


def setup_shot(key):
    global CUR_KEY
    CUR_KEY = key
    _, secs, scene, light_k, keys, ex = next(r for r in SHOTS_FILM if r[0] == key)
    n = frames_of(secs)
    BUILD[scene]()
    L = LIGHT[light_k]
    world(L)
    o = cam_path(f"Cam_{key}", keys, lens=ex.get("lens", 28.0), shift_y=ex.get("shift_y", 0.0), frames=n, level=ex.get("level", True))
    sc.camera = o
    sc.frame_start, sc.frame_end = 1, n
    animate_flows(n)
    for a in ANIM:
        a(n)
    if ex.get("fan"):
        print("fans:", spin_fans())
    if ex.get("rise"):
        for nm in ("ST_Key", "ST_Rim", "ST_Fill"):
            lo = bpy.data.objects.get(nm)
            if lo:
                e = lo.data.energy
                lo.data.energy = e * 0.05
                lo.data.keyframe_insert("energy", frame=1)
                lo.data.energy = e
                lo.data.keyframe_insert("energy", frame=int(n * 0.6))
    if ex.get("safe"):
        m = bpy.data.materials.get("v3_amber")
        if m:
            bs = next(nn for nn in m.node_tree.nodes if nn.bl_idname == "ShaderNodeBsdfPrincipled")
            i = bs.inputs["Emission Strength"]
            i.default_value = 0.0
            i.keyframe_insert("default_value", frame=int(n * 0.35))
            i.default_value = 25.0
            i.keyframe_insert("default_value", frame=int(n * 0.35) + 24)
    return n, L


def render(key, f0, f1, out, res, spp, pick=None):
    n, L = setup_shot(key)
    backend = lookdev.setup_cycles(sc, res=(res, res * 9 // 16), samples=spp, adaptive=0.02, volume_bounces=1, diffuse_bounces=4,
                                   exposure=L["exposure"])
    sc.view_settings.exposure = L["exposure"]
    sc.render.use_persistent_data = True
    sc.render.fps = FPS
    cy = sc.cycles
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 6, 3, 3
    cy.transmission_bounces, cy.transparent_max_bounces, cy.volume_bounces = 8, 8, 1
    cy.adaptive_threshold, cy.adaptive_min_samples = 0.04, 8
    cy.volume_step_rate = 1.0
    cy.volume_max_steps = 256
    lookdev.setup_compositor(sc, vignette=0.16)
    os.makedirs(out, exist_ok=True)
    errs = mep.check(verbose=False)
    print(f"{key}: frames {n}, device {backend}, mep problems {len(errs)}", errs[:4], "MISSING", MISSING[:6], flush=True)
    frames = pick(n) if pick else range(max(1, f0), min(n, f1) + 1)
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f"{key}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]

    def arg(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    FPS = int(arg("--fps", 60))
    if "--list" in a:
        for r in SHOTS_FILM:
            print(r[0], r[1], r[2])
        print("TOTAL secs", round(sum(r[1] for r in SHOTS_FILM), 1), "frames at 60:", sum(int(round(r[1] * 60)) for r in SHOTS_FILM))
        sys.exit(0)
    pick = (lambda n: [1, n // 2, n]) if "--pick" in a else ((lambda n: [max(1, n // 2)]) if "--mid" in a else None)
    fr = arg("--frames", "1-99999").split("-")
    render(arg("--shot"), int(fr[0]), int(fr[1]), arg("--out"), int(arg("--res", 1920)), int(arg("--spp", 24)), pick)
