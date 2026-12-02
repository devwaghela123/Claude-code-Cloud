"""AVITOR for Spas (2 Dec 2026): one film for upper-mid to top-tier Indian spas, on the canonical stack only
(std + archkit + lookdev + mep). Helpers (moving water, steam, flow bands, scan floors, the studio, the size line-up and
the one treatment suite) come from film/hotel/v3/film_v3.py; every other set is new for this film.

Sets: the welcome lounge (urli, jali, the foot ritual), the thermal suite (vitality pool, cold plunge, heated loungers,
sauna and steam room; an x-ray of the floor), the Ayurveda room (droni, Shirodhara, the oil warming in hot water; a winter
floor scan), the changing room with rain showers, the linen room, the roof terrace plant court (two AVITORs + tanks at 1.1x
the machine's height; and today's way: outdoor units + a plunge chiller), today's back room (a gas-fired boiler), the
treatment suite, the studio, the line-up. Picture only: titles, voice and music go on in the cut.

  python film/hotel/spa/film_spa.py -- --shot K01 --frames 1-120 --out <dir> [--res 1920] [--spp 24] [--fps 60] [--mid]
  python film/hotel/spa/film_spa.py -- --list
Same CLI as film/tools/modal_hotel_film.py expects (job "script": "film/hotel/spa/film_spa.py").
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
    "cove":     emit("v3_cove", (1.0, 0.88, 0.74), 1.8),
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


def rain(c, name, head, floor_z, n=12, r=0.12, mat=None, stream_r=0.0026):
    for k in range(n):
        a = 2 * math.pi * k / n + 0.3 * (k % 2)
        rr = r * (0.25 + 0.75 * ((k * 7) % 5) / 4)
        lookdev.add_water_stream_and_steam(c, f"{name}{k}", (head[0] + rr * math.cos(a), head[1] + rr * math.sin(a), head[2]),
                                           floor_z, stream_r=stream_r, steam_density=0.0)
        sv = bpy.data.objects.get(f"{name}{k}_Steam")          # the helper's own (empty) steam box: one shared plume instead
        if sv:
            bpy.data.objects.remove(sv, do_unlink=True)
        if mat:
            bpy.data.objects[f"{name}{k}_Stream"].data.materials[0] = mat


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



STU = 2100.0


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




SPS = 2400.0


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
    box(c, "SS_WallS", (ox - 0.28, -0.3, 0.0), (ox + W + 0.28, 0.0, H), white_m, 0.004)
    K.wall(c, "SS_WallN", ox - 0.28, ox + W + 0.28, 0.0, H, D, 0.25, white_m, [(ox + 0.8, ox + 5.0, 0.5, H - 0.3), (ox + 7.0, ox + 13.4, 0.0, H - 0.3)])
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


LINE = 2700.0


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


# ====================================================================================================== spa: helpers
P["stone_w"] = pbr("sp_stone_c", "concrete_wall_006", 0.45, (0.62, 0.62, 0.63), 0.12, (0.55, 0.85), 0.35, 0.05)
P["pool_sp"] = std._principled("sp_pool_tile", (0.16, 0.26, 0.27), rough=0.25, coat=0.4, noise=0.05)


def lathe(c, name, prof, loc, mat, seg=64, smooth=True):
    """Revolve a (r, z) outline around Z at loc: bowls, the urli, vessels, the lamp."""
    import bmesh
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-5:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings[:-1], rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for i in range(seg):
                bm.faces.new((a[0], b[i], b[(i + 1) % seg]))
        elif len(b) == 1:
            for i in range(seg):
                bm.faces.new((a[i], b[0], a[(i + 1) % seg]))
        else:
            for i in range(seg):
                bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    o.location = loc
    o.data.materials.append(mat)
    c.objects.link(o)
    return o


def bowl_prof(R, depth, wall=0.012, foot=0.45):
    """Outline of a wide, shallow vessel: outer surface up to the rim lip, then the inner surface back down."""
    return [(0.0, 0.0), (R * foot, 0.0), (R * 0.72, depth * 0.22), (R * 0.93, depth * 0.70), (R, depth), (R + wall, depth + 0.006),
            (R + wall * 0.6, depth + wall * 1.6), (R - wall * 0.4, depth + 0.004), (R * 0.93 - wall, depth * 0.70 + wall * 0.4),
            (R * 0.72 - wall, depth * 0.22 + wall), (R * foot - wall, wall), (0.0, wall)]


def bowl_fill(c, name, x, y, z, R, depth, frac, mat, wall=0.012):
    """A liquid surface in a bowl_prof vessel at frac of its depth; its edge sits inside the wall (no gap, no poke-through)."""
    p = bowl_prof(R, depth, wall)

    def at(pts, h):
        for (r0, h0), (r1, h1) in zip(pts[:-1], pts[1:]):
            if h0 <= h <= h1:
                return r0 + (r1 - r0) * (h - h0) / max(1e-6, h1 - h0)
        return pts[-1][0]
    h = depth * frac
    r = 0.5 * (at(p[1:5], h) + at([p[10], p[9], p[8], p[7]], h))
    cyl(c, name, r, (x, y, z + h - 0.005), (x, y, z + h), mat, 72)
    return z + h, r


FLOWER = {}


def flower_mats():
    if not FLOWER:
        FLOWER["marigold"] = std._principled("sp_marigold", (0.80, 0.32, 0.02), rough=0.6, sheen=0.5, noise=0.12)
        FLOWER["rose"] = std._principled("sp_rose", (0.55, 0.03, 0.09), rough=0.5, sheen=0.6, noise=0.08)
        FLOWER["jasmine"] = std._principled("sp_jasmine", (0.80, 0.79, 0.74), rough=0.5, sheen=0.6, noise=0.05)
        FLOWER["wax"] = std._principled("sp_wax", (0.78, 0.76, 0.70), rough=0.35, trans=0.4, noise=0.02)
        FLOWER["flame"] = emit("sp_flame", (1.0, 0.62, 0.22), 40.0)
    return FLOWER


def float_flowers(c, tag, x, y, z, R, n_marigold=6, n_petal=22, candles=0, seed=3):
    """Marigolds, rose petals and jasmine floating on a water disc of radius R at height z; floating tea-light candles."""
    F = flower_mats()
    rnd = random.Random(seed)

    def spot(rr):
        a = rnd.random() * 2 * math.pi
        d = math.sqrt(rnd.random()) * rr
        return x + d * math.cos(a), y + d * math.sin(a)
    for k in range(n_marigold):
        px, py = spot(R * 0.8)
        o = ball(c, f"{tag}_Mari{k}", 0.034, (px, py, z + 0.012), F["marigold"], 16)
        o.scale = (1.0, 1.0, 0.55)
    for k in range(n_petal):
        px, py = spot(R * 0.92)
        o = ball(c, f"{tag}_Pet{k}", 0.016, (px, py, z + 0.002), F["rose"] if k % 4 else F["jasmine"], 10)
        o.scale = (1.0, 0.65, 0.12)
        o.rotation_euler = (0, 0, rnd.random() * 6.28)
    for k in range(candles):
        a = 2 * math.pi * k / max(1, candles) + 0.4
        px, py = x + R * 0.55 * math.cos(a), y + R * 0.55 * math.sin(a)
        cyl(c, f"{tag}_Cand{k}", 0.032, (px, py, z - 0.01), (px, py, z + 0.03), F["wax"], 20)
        ball(c, f"{tag}_Flame{k}", 0.006, (px, py, z + 0.045), F["flame"], 8).scale = (0.6, 0.6, 1.6)
        lo = light(c, f"{tag}_CandL{k}", "POINT", (px, py, z + 0.07), 0.9, 1900.0, size=0.01)
        flicker(lo, 0.9, 0.25, seed + k)


def urli(c, tag, x, y, z, R=0.55, depth=0.16, candles=5, n_marigold=8, n_petal=30, seed=3):
    """A wide, shallow brass urli with water, flowers and floating candles (the Indian spa welcome)."""
    lathe(c, f"{tag}_Urli", bowl_prof(R, depth), (x, y, z), P["brass"], 72)
    wz, wr = bowl_fill(c, f"{tag}_UrliW", x, y, z, R, depth, 0.8, water(f"{tag}_uw", tint=(0.86, 0.82, 0.66), wave=6.0, speed=0.25))
    float_flowers(c, tag, x, y, wz, wr * 0.92, n_marigold, n_petal, candles, seed)


def jali(c, tag, a0_, a1_, z0, z1, pos, mat, pitch=0.16, bar=0.022, t=0.05, axis="x"):
    """A carved lattice screen: a frame and two sets of diagonal bars clipped to the panel.
    axis 'x': the panel runs along x (a0_..a1_) at y = pos; axis 'y': along y at x = pos."""
    def put(name, a0, a1, zz0, zz1):
        if axis == "x":
            box(c, name, (a0, pos - t / 2, zz0), (a1, pos + t / 2, zz1), mat, 0.002)
        else:
            box(c, name, (pos - t / 2, a0, zz0), (pos + t / 2, a1, zz1), mat, 0.002)
    fw = 0.05
    put(f"{tag}_FrB", a0_, a1_, z0, z0 + fw)
    put(f"{tag}_FrT", a0_, a1_, z1 - fw, z1)
    put(f"{tag}_FrL", a0_, a0_ + fw, z0, z1)
    put(f"{tag}_FrR", a1_ - fw, a1_, z0, z1)
    W, H = (a1_ - a0_) - 2 * fw, (z1 - z0) - 2 * fw
    ax0, az0 = a0_ + fw, z0 + fw
    k = 0
    for sgn in (1, -1):
        cmin, cmax = (-H, W) if sgn == 1 else (0.0, W + H)
        cc = cmin + pitch / 2
        while cc < cmax:
            if sgn == 1:                      # a = cc + h
                h0, h1 = max(0.0, -cc), min(H, W - cc)
            else:                             # a = cc - h
                h0, h1 = max(0.0, cc - W), min(H, cc)
            if h1 - h0 > 0.02:
                a0, a1 = cc + sgn * h0, cc + sgn * h1
                L = math.hypot(a1 - a0, h1 - h0)
                ma, mh = (a0 + a1) / 2, (h0 + h1) / 2
                ang = math.atan2(h1 - h0, a1 - a0)
                if axis == "x":
                    rb(c, f"{tag}_Bar{k}", (L, t * 0.8, bar), (ax0 + ma, pos, az0 + mh), mat, 0.002, (0, -ang, 0))
                else:
                    rb(c, f"{tag}_Bar{k}", (t * 0.8, L, bar), (pos, ax0 + ma, az0 + mh), mat, 0.002, (ang, 0, 0))
                k += 1
            cc += pitch


def towel_stack(c, tag, x, y, z, n=4, w=0.34, d=0.28, rz=0.0):
    for j in range(n):
        rb(c, f"{tag}_T{j}", (w, d, 0.06), (x, y, z + 0.03 + j * 0.062), P["linen"], 0.022, (0, 0, math.radians(rz)))


def towel_roll(c, tag, x, y, z, L=0.34, r=0.05, axis="x"):
    a = (x - L / 2, y, z) if axis == "x" else (x, y - L / 2, z)
    b = (x + L / 2, y, z) if axis == "x" else (x, y + L / 2, z)
    cyl(c, tag, r, a, b, P["linen"], 20)


def oil_mat(name="sp_oil"):
    return bpy.data.materials.get(name) or std._principled(name, (0.62, 0.36, 0.06), rough=0.04, trans=0.85, ior=1.47, coat=0.6, noise=0.0)


def flow_bump(m, speed=1.2, scale=(40.0, 40.0, 4.0), strength=0.6):
    """Small swells sliding down a falling stream (oil thread, shower water): a 4D noise bump moving along -Z."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(nn for nn in N if nn.bl_idname == "ShaderNodeBsdfPrincipled")
    tc, mp, nz, bu = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeBump")
    mp.inputs["Scale"].default_value = scale
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 6.0
    bu.inputs["Strength"].default_value = strength
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    L.new(nz.outputs["Fac"], bu.inputs["Height"])
    L.new(bu.outputs["Normal"], b.inputs["Normal"])

    def anim(n, mp=mp, nt=nt):
        mp.inputs["Location"].default_value = (0.0, 0.0, 0.0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=1)
        mp.inputs["Location"].default_value = (0.0, 0.0, speed * n / FPS)
        mp.inputs["Location"].keyframe_insert("default_value", frame=n)
        kf_linear(nt)
    ANIM.append(anim)
    return m


def oil_thread_mat(name="sp_oil_thread"):
    """Warm sesame oil falling in a thread: amber, glossy, with small swells sliding down it (~1.2 m/s)."""
    return bpy.data.materials.get(name) or flow_bump(oil_mat(name), speed=1.2)


def facing(dx, dy):
    """rz (degrees) that turns a Poly Haven model (front = -Y) to face direction (dx, dy)."""
    return math.degrees(math.atan2(dx, -dy))


# ====================================================================================================== spa 1: welcome lounge
WEL = 0.0


def s_welcome(ox=WEL, mode="day"):
    """The arrival lounge: white marble with a dark inlay, a fluted oak wall behind a white-marble desk, a brass urli with
    floating marigolds, petals and candles on a low plinth, a carved jali screen, a sofa group with tea, and the
    foot-ritual chair by the garden glass (warm water in a brass bowl, petals, steam, a rolled towel). Cool air from slots."""
    c = coll("SP_Welcome")
    W, D, H = 12.0, 9.0, 3.4
    box(c, "WL_Floor", (ox - 0.2, -0.2, -0.03), (ox + W + 0.2, D + 0.2, 0.0), P["marble"])
    box(c, "WL_Inlay", (ox + 4.2, 2.6, 0.0), (ox + 7.8, 5.8, 0.002), P["marble_dk"])
    box(c, "WL_Inlay2", (ox + 4.32, 2.72, 0.0), (ox + 7.68, 5.68, 0.003), P["marble"])
    box(c, "WL_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["wall"])
    box(c, "WL_Soffit", (ox - 0.2, -0.2, H - 0.25), (ox + 1.0, D + 0.2, H), P["wall"])
    box(c, "WL_CoveA", (ox + 1.0, 0.2, H - 0.26), (ox + 1.04, D - 0.2, H - 0.24), P["cove"])
    for k, y in enumerate((2.0, 6.5)):                             # linear supply slots (cool air)
        box(c, f"WL_Slot{k}", (ox + 3.0, y, H - 0.005), (ox + 9.5, y + 0.06, H), P["black"])
    box(c, "WL_WallW", (ox - 0.3, -0.2, 0.0), (ox, D + 0.2, H), P["wall"], 0.004)
    box(c, "WL_WallS", (ox - 0.28, -0.3, 0.0), (ox + W + 0.28, 0.0, H), P["wall"], 0.004)
    box(c, "WL_WallE", (ox + W, -0.2, 0.0), (ox + W + 0.3, D + 0.2, H), P["wall"], 0.004)
    for k in range(40):                                            # fluted oak feature wall (east)
        rb(c, f"WL_Flute{k}", (0.07, 0.15, H - 0.3), (ox + W - 0.04, 0.4 + k * 0.205, (H - 0.3) / 2), P["oak"], 0.03)
    box(c, "WL_FluteCove", (ox + W - 0.12, 0.3, H - 0.31), (ox + W - 0.08, D - 0.3, H - 0.29), P["cove"])
    K.wall(c, "WL_WallN", ox - 0.28, ox + W + 0.28, 0.0, H, D, 0.25, P["wall"], [(ox + 0.6, ox + 6.4, 0.0, H - 0.3)])
    K.slider(c, "WL_Glass", ox + 0.6, ox + 6.4, 0.0, H - 0.3, D, panels=3, portal=True)
    box(c, "WL_Garden", (ox - 40.0, D + 0.3, -0.2), (ox + W + 40.0, D + 40.0, -0.05), P["grass"])
    box(c, "WL_GWall", (ox - 20.0, D + 8.0, 0.0), (ox + W + 20.0, D + 8.4, 2.8), P["wall"], 0.01)
    for k in range(8):
        prop(c, "tree_small_02" if k % 2 else "shrub_02", f"WL_GTree{k}", (ox - 1.0 + k * 2.0, D + 3.5 + (k % 3) * 1.2, 0.0), 40.0 * k, 1.5)
    # reception desk (north-east): white marble block, a brass line, walnut top, a brass vase and a lantern
    box(c, "WL_Desk", (ox + 8.6, 6.2, 0.0), (ox + 11.0, 7.0, 1.05), P["marble"], 0.01)
    box(c, "WL_DeskLine", (ox + 8.6, 6.195, 0.82), (ox + 11.0, 6.2, 0.84), P["brass"])
    box(c, "WL_DeskTop", (ox + 8.55, 6.15, 1.05), (ox + 11.05, 7.05, 1.09), P["walnut"], 0.006)
    prop(c, "brass_vase_01", "WL_DeskVase", (ox + 10.6, 6.6, 1.09), 0.0, 1.0)
    prop(c, "brass_diya_lantern", "WL_DeskLamp", (ox + 9.0, 6.6, 1.09), 20.0, 0.9)
    light(c, "WL_DeskLampL", "POINT", (ox + 9.0, 6.6, 1.25), 6.0, 2200.0, size=0.05)
    # the urli on a low dark-marble plinth, on the inlay
    box(c, "WL_UrliPlinth", (ox + 5.35, 3.55, 0.0), (ox + 6.65, 4.85, 0.36), P["marble_dk"], 0.01)
    urli(c, "WL", ox + 6.0, 4.2, 0.36, R=0.58, depth=0.17, candles=5, seed=5)
    prop(c, "brass_diya_lantern", "WL_Lantern", (ox + 6.0, 4.2, 2.35), 0.0, 1.6)
    cyl(c, "WL_LanternChain", 0.004, (ox + 6.0, 4.2, 2.8), (ox + 6.0, 4.2, H), P["brass"], 8)
    light(c, "WL_LanternL", "POINT", (ox + 6.0, 4.2, 2.55), 12.0, 2200.0, size=0.06)
    # carved jali screen between the lounge and the reception
    jali(c, "WL_Jali", ox + 8.0, ox + 11.6, 0.0, H - 0.3, 4.9, P["wall"], pitch=0.17)
    # sofa group (west), facing into the room, with tea
    prop(c, "sofa_02", "WL_Sofa", (ox + 2.4, 7.5, 0.0), 0.0, 1.0)
    prop(c, "modern_arm_chair_01", "WL_Arm1", (ox + 0.9, 5.7, 0.0), facing(1.5, 0.5), 1.0)
    prop(c, "modern_coffee_table_01", "WL_Coffee", (ox + 2.4, 6.2, 0.0), 0.0, 1.0)
    prop(c, "tea_set_01", "WL_Tea", (ox + 2.4, 6.2, 0.41), 30.0, 1.0)
    prop(c, "throw_pillows_01", "WL_Pillows", (ox + 2.4, 7.4, 0.42), 0.0, 1.0)
    box(c, "WL_Rug", (ox + 0.4, 5.0, 0.0), (ox + 4.2, 8.4, 0.01), std._principled("sp_rug_w", (0.60, 0.58, 0.55), rough=0.95, sheen=0.4, noise=0.06))
    # the foot-ritual chair by the glass: brass bowl on a marble tray, warm water, petals, steam, towel, brass pitcher
    fx, fy = ox + 5.2, 7.0
    prop(c, "modern_arm_chair_01", "WL_RitualChair", (fx, fy + 0.75, 0.0), 0.0, 1.0)
    box(c, "WL_Tray", (fx - 0.38, fy - 0.38, 0.0), (fx + 0.38, fy + 0.38, 0.05), P["marble_dk"], 0.008)
    lathe(c, "WL_FootBowl", bowl_prof(0.27, 0.15), (fx, fy, 0.05), P["brass"], 64)
    wz, wr = bowl_fill(c, "WL_FootW", fx, fy, 0.05, 0.27, 0.15, 0.8, water("sp_foot_w", tint=(0.92, 0.86, 0.70), wave=9.0, speed=0.35))
    float_flowers(c, "WL_Foot", fx, fy, wz, wr * 0.9, n_marigold=3, n_petal=16, candles=0, seed=11)
    steam(c, "WL_FootSteam", (fx, fy, wz + 0.3), (0.55, 0.55, 0.6), density=0.32)
    towel_roll(c, "WL_FootTowel", fx + 0.5, fy + 0.05, 0.05 + 0.05, L=0.38, r=0.05, axis="y")
    prop(c, "brass_pot_01", "WL_Pitcher", (fx - 0.55, fy - 0.1, 0.0), 0.0, 0.55)
    for k, (x, y) in enumerate(((ox + 0.5, 0.6), (ox + 7.3, 8.5), (ox + 11.3, 0.6), (ox + 0.5, 8.5))):
        prop(c, "potted_plant_02", f"WL_Plant{k}", (x, y, 0.0), 25.0 * k, 1.45)
    dl(c, "WL", [(ox + x, y) for x in (2.2, 4.4, 7.6, 9.8) for y in (1.4, 4.2, 7.4)], H, power=30.0, temp=3400.0)
    if mode == "dusk":
        for k in range(4):
            light(c, f"WL_Floor{k}", "POINT", (ox + 0.25, 1.5 + k * 2.0, 0.12), 5.0, 2400.0, size=0.05)


# ====================================================================================================== spa 2: thermal suite
THR = 300.0


def s_thermal(ox=THR, xray=False):
    """The thermal suite: a long vitality pool (35 C) in dark mosaic beside a round cold plunge in dark stone (12 C, cool
    light), heated stone loungers, a sauna (cedar behind glass) and a steam room (fogged glass) that keep their own
    heaters, oak ceiling slats, a glass wall onto a planted court.
    xray: the floor becomes a scan band; beneath it the plunge's chilled loop (blue) runs to the riser in the east wall,
    and the warm loop (red) comes back to the vitality pool and under the loungers."""
    c = coll("SP_Thermal")
    W, D, H = 18.0, 12.0, 4.2
    stone = pbr("sp_marble_honed", "marble_01", 0.6, (0.97, 0.97, 0.96), 0.66, (0.32, 0.5), 0.10, 0.05)   # honed (slip-safe) white marble:
                                              # no polish by the pools; dark stone stays for the west wall and the plunge
    floor_m = scan_floor(c, "TH", stone, ox + 17.6, ox + 0.4, 0.0, D, 0.0, width=2.6) if xray else stone
    px0, px1, py0, py1 = ox + 2.0, ox + 10.5, 4.0, 8.6                   # vitality pool
    cx, cy, cr = ox + 13.4, 6.4, 0.95                                     # cold plunge (round)
    hole = cr + 0.05
    for nm, lo, hi in (("S", (ox - 0.2, -0.2), (ox + W + 0.2, py0)), ("N", (ox - 0.2, py1), (ox + W + 0.2, D + 0.2)),
                       ("W", (ox - 0.2, py0), (px0, py1)), ("E", (px1, py0), (cx - hole, py1)), ("E2", (cx + hole, py0), (ox + W + 0.2, py1)),
                       ("Pa", (cx - hole, py0), (cx + hole, cy - hole)), ("Pb", (cx - hole, cy + hole), (cx + hole, py1))):
        box(c, f"TH_Floor{nm}", (lo[0], lo[1], -0.03), (hi[0], hi[1], 0.0), floor_m)
    if xray:
        box(c, "TH_Under", (ox - 0.2, -0.2, -0.75), (ox + W + 0.2, D + 0.2, -0.7), P["concrete"])
        cold = flow_mat("th_plunge_c", "cold", "S", lam=0.55, v=0.5, amp=1.0)
        cold_r = flow_mat("th_plunge_r", "cold", "R", lam=0.55, v=0.5, amp=1.0)
        hot = flow_mat("th_pool_h", "hot", "S", lam=0.55, v=0.5, amp=1.0)
        hot_r = flow_mat("th_pool_r", "hot", "R", lam=0.55, v=0.5, amp=1.0)
        RX = ox + W + 0.15                                                # into the riser in the east wall, below the floor
        yb = cy - cr - 0.25
        tube(c, "TH_PlC1", [(cx + 0.3, cy - cr + 0.03, -0.6), (cx + 0.3, yb, -0.6), (cx + 0.3, yb, -0.12), (cx + 0.3, 1.6, -0.12), (RX, 1.6, -0.12)], 0.035, cold)
        tube(c, "TH_PlC2", [(RX, 1.35, -0.12), (cx - 0.3, 1.35, -0.12), (cx - 0.3, yb, -0.12), (cx - 0.3, yb, -0.6), (cx - 0.3, cy - cr + 0.03, -0.6)], 0.035, cold_r)
        tube(c, "TH_PoH1", [(RX, 2.2, -0.12), (ox + 6.0, 2.2, -0.12), (ox + 6.0, py0 - 0.3, -0.12), (ox + 6.0, py0 - 0.3, -0.5), (ox + 6.0, py0 - 0.02, -0.5)], 0.035, hot)
        tube(c, "TH_PoH2", [(ox + 7.0, py0 - 0.02, -0.5), (ox + 7.0, py0 - 0.3, -0.5), (ox + 7.0, py0 - 0.3, -0.12), (ox + 7.0, 2.45, -0.12), (RX, 2.45, -0.12)], 0.035, hot_r)
        floor_loops(c, "TH", ox + 1.0, ox + 9.6, 0.7, 1.9, -0.09, pitch=0.2, r=0.016, kind="hot", amp=0.8)
    # vitality pool: dark mosaic basin, white marble coping, warm underwater light, a faint haze
    box(c, "TH_PBasin", (px0, py0, -1.2), (px1, py1, -1.15), P["pool_sp"])
    for nm, lo, hi in (("N", (px0, py1, -1.2), (px1, py1 + 0.05, -0.02)), ("S", (px0, py0 - 0.05, -1.2), (px1, py0, -0.02)),
                       ("W", (px0 - 0.05, py0 - 0.05, -1.2), (px0, py1 + 0.05, -0.02)), ("E", (px1, py0 - 0.05, -1.2), (px1 + 0.05, py1 + 0.05, -0.02))):
        box(c, f"TH_PW{nm}", lo, hi, P["pool_sp"])
    for nm, lo, hi in (("N", (px0 - 0.3, py1, -0.02), (px1 + 0.3, py1 + 0.3, 0.03)), ("S", (px0 - 0.3, py0 - 0.3, -0.02), (px1 + 0.3, py0, 0.03)),
                       ("W", (px0 - 0.3, py0, -0.02), (px0, py1, 0.03)), ("E", (px1, py0, -0.02), (px1 + 0.3, py1, 0.03))):
        box(c, f"TH_Cope{nm}", lo, hi, stone)                          # honed coping: no polished edge by the water
    box(c, "TH_PWater", (px0, py0, -0.12), (px1, py1, -0.10), water("sp_vital_w", tint=(0.78, 0.90, 0.90), wave=1.3, speed=0.35))
    for k in range(5):
        light(c, f"TH_PUW{k}", "POINT", (px0 + 0.9 + k * 1.7, py0 + 0.12, -0.7), 20.0, 3600.0, size=0.08)
    steam(c, "TH_PSteam", ((px0 + px1) / 2, (py0 + py1) / 2, 0.35), (8.6, 4.6, 0.7), density=0.025)
    for k, x in enumerate((px0 + 0.6, px1 - 0.6)):
        tube(c, f"TH_Rail{k}", [(x, py0 - 0.25, 0.03), (x, py0 - 0.25, 0.9), (x, py0 + 0.25, 0.9), (x, py0 + 0.25, -0.4)], 0.018, P["steel"])
    # cold plunge: a round dark-stone basin with a raised coping, a stone surround, cool light, a steel rail
    lathe(c, "TH_PlungeWall", [(0.0, -0.94), (cr - 0.06, -0.94), (cr - 0.06, 0.06), (cr + 0.28, 0.06), (cr + 0.28, 0.0), (cr, 0.0), (cr, -1.0)],
          (cx, cy, 0.0), P["marble_dk"], 72, smooth=False)
    lathe(c, "TH_PlungeRing", [(hole - 0.01, -0.03), (1.45, -0.03), (1.45, 0.006), (hole - 0.01, 0.006), (hole - 0.01, -0.03)],
          (cx, cy, 0.0), P["marble_dk"], 72, smooth=False)
    lathe(c, "TH_PlungeLiner", [(0.0, -0.935), (cr - 0.062, -0.935), (cr - 0.062, 0.05)], (cx, cy, 0.0),
          std._principled("sp_plunge_tile", (0.52, 0.66, 0.70), rough=0.2, coat=0.4, noise=0.05), 72, smooth=False)
    cyl(c, "TH_PlungeW", cr - 0.065, (cx, cy, -0.14), (cx, cy, -0.12), water("sp_plunge_w", tint=(0.70, 0.86, 0.93), wave=2.0, speed=0.12), 72)
    light(c, "TH_PlungeL", "POINT", (cx, cy, -0.55), 14.0, 9000.0, size=0.15)
    tube(c, "TH_PlRail", [(cx + cr - 0.12, cy, -0.5), (cx + cr - 0.12, cy, 0.95), (cx + cr + 0.35, cy, 0.95), (cx + cr + 0.35, cy, 0.006)], 0.018, P["steel"])
    # heated stone loungers along the south wall (over the warm floor loops), matte teal mats
    lng_mat = std._principled("sp_lng_teal", (0.03, 0.20, 0.22), rough=0.85, sheen=0.15, noise=0.05)
    for k in range(4):
        x = ox + 1.4 + k * 2.0
        box(c, f"TH_LngBase{k}", (x, 0.6, 0.0), (x + 0.8, 2.0, 0.34), P["marble"], 0.02)
        rb(c, f"TH_LngBack{k}", (0.8, 0.6, 0.08), (x + 0.4, 0.75, 0.55), P["marble"], 0.03, (math.radians(-38), 0, 0))
        towel_roll(c, f"TH_LngTowel{k}", x + 0.4, 1.0, 0.82, L=0.6, r=0.045)
        rb(c, f"TH_LngMat{k}", (0.72, 1.0, 0.02), (x + 0.4, 1.45, 0.35), lng_mat, 0.008)
    # sauna (cedar behind clear glass) and steam room (fogged glass) along the north wall, east of the glazing
    cedar = pbr("sp_cedar", "fine_grained_wood", 0.6, (1.0, 0.82, 0.62), 0.32, (0.45, 0.7), 0.2, 0.6)
    fog = std._principled("sp_fog", (0.95, 0.96, 0.97), rough=0.55, trans=0.85, noise=0.02)
    for nm, x0, x1, kind in (("Sauna", ox + 11.2, ox + 13.8, "sauna"), ("Steam", ox + 14.2, ox + 17.4, "steam")):
        inner = cedar if kind == "sauna" else P["marble"]
        box(c, f"TH_{nm}Back", (x0, D - 0.4, 0.0), (x1, D - 0.3, H - 0.6), inner, 0.003)
        box(c, f"TH_{nm}Top", (x0, D - 2.0, H - 0.65), (x1, D - 0.3, H - 0.6), inner, 0.003)
        box(c, f"TH_{nm}Glass", (x0, D - 2.02, 0.0), (x1, D - 2.0, H - 0.6), P["glass"] if kind == "sauna" else fog)
        box(c, f"TH_{nm}SideA", (x0 - 0.06, D - 2.0, 0.0), (x0, D - 0.3, H - 0.6), P["wall"], 0.003)
        box(c, f"TH_{nm}SideB", (x1, D - 2.0, 0.0), (x1 + 0.06, D - 0.3, H - 0.6), P["wall"], 0.003)
        box(c, f"TH_{nm}Head", (x0 - 0.06, D - 2.05, H - 0.6), (x1 + 0.06, D - 0.3, H), P["wall"], 0.003)
        if kind == "sauna":
            for j in range(2):
                box(c, f"TH_SaunaBench{j}", (x0 + 0.05, D - 0.9 - j * 0.5, 0.0), (x1 - 0.05, D - 0.4 - j * 0.5, 0.45 + (1 - j) * 0.45), cedar, 0.006)
            sl = light(c, "TH_SaunaL", "AREA", ((x0 + x1) / 2, D - 1.1, H - 0.7), 28.0, 2500.0, size=2.0, size_y=0.8, target=((x0 + x1) / 2, D - 1.1, 0.0))
            sl.visible_transmission = False     # no bare light panel seen through the sauna glass
            sl.data.spread = math.radians(40.0)  # keep the amber inside the sauna, not across the white floor outside
        else:
            box(c, "TH_SteamBench", (x0 + 0.05, D - 0.9, 0.0), (x1 - 0.05, D - 0.4, 0.45), P["marble"], 0.006)
            steam(c, "TH_SteamIn", ((x0 + x1) / 2, D - 1.15, 1.3), (x1 - x0 - 0.2, 1.5, 2.4), density=0.6)
            light(c, "TH_SteamL", "POINT", ((x0 + x1) / 2, D - 1.15, H - 0.9), 40.0, 3400.0, size=0.2)
    # walls: dark stone west, white south and east, glass north onto a planted court
    box(c, "TH_WallW", (ox - 0.3, -0.2, 0.0), (ox, D + 0.2, H), P["marble_dk"], 0.004)
    box(c, "TH_WallS", (ox - 0.28, -0.3, 0.0), (ox + W + 0.28, 0.0, H), P["wall"], 0.004)
    box(c, "TH_Clad", (ox + 0.9, 0.002, 0.0), (ox + 8.7, 0.03, H - 0.35), P["oak"], 0.002)     # fluted oak behind the loungers
    for i in range(52):
        x = ox + 0.95 + i * 0.15
        box(c, f"TH_CladF{i}", (x, 0.031, 0.0), (x + 0.06, 0.058, H - 0.35), P["oak"], 0.004)
    light(c, "TH_CladL", "AREA", (ox + 4.8, 0.28, H - 0.42), 45.0, 2700.0, size=7.6, size_y=0.08, target=(ox + 4.8, 0.06, 0.0))
    box(c, "TH_WallE", (ox + W, -0.2, 0.0), (ox + W + 0.3, D + 0.2, H), P["wall"], 0.004)
    K.wall(c, "TH_WallN", ox - 0.28, ox + W + 0.28, 0.0, H, D, 0.25, P["wall"], [(ox + 0.6, ox + 10.8, 0.0, H - 0.3)])
    K.slider(c, "TH_Glass", ox + 0.6, ox + 10.8, 0.0, H - 0.3, D, panels=4, portal=True)
    box(c, "TH_Court", (ox - 30.0, D + 0.3, -0.2), (ox + W + 30.0, D + 30.0, -0.05), P["grass"])
    box(c, "TH_CourtWall", (ox - 20.0, D + 9.0, 0.0), (ox + W + 20.0, D + 9.4, 2.4), P["wall"], 0.01)
    for k, x in enumerate((-11.0, -7.0, 10.5, 14.5, 18.5, 22.5)):         # tall trees beyond the wall, outside the sun's corridor
        prop(c, "tree_small_02", f"TH_Tree{k}", (ox + x, D + 20.0 + (k % 2) * 2.5, 0.0), 50.0 * k, 1.7)
    for k, x in enumerate((0.0, 3.6, 7.2)):                               # small ones in the corridor: the low sun passes over them
        prop(c, "tree_small_02", f"TH_TreeS{k}", (ox + x, D + 24.0, 0.0), 40.0 * k + 20.0, 1.0)
    for k in range(4):                                                    # low planting in the court: dappled light near the glass
        prop(c, "shrub_02", f"TH_Shrub{k}", (ox + 1.4 + k * 3.0, D + 1.8 + (k % 2) * 0.6, 0.0), 35.0 * k, 1.0)
    box(c, "TH_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["wall"], 0.003)
    for k in range(28):
        x = ox + 0.3 + k * 0.64
        box(c, f"TH_Slat{k}", (x, 0.0, H - 0.2), (x + 0.08, D, H - 0.001), P["oak"], 0.002)
    for k in range(4):                                                    # warm grazing light on the dark stone
        light(c, f"TH_Wash{k}", "SPOT", (ox + 0.3, 1.5 + k * 2.8, H - 0.4), 70.0, 2700.0, size=0.05, target=(ox + 0.0, 1.5 + k * 2.8, 0.0))
    for k, (x, y) in enumerate(((ox + 0.7, 3.3), (ox + 17.3, 3.0), (ox + 10.4, 0.6))):
        prop(c, "potted_plant_02", f"TH_Plant{k}", (x, y, 0.0), 30.0 * k, 1.5)
    prop(c, "brass_diya_lantern", "TH_Lantern", (ox + 12.0, 2.6, 0.0), 0.0, 1.3)
    light(c, "TH_LanternL", "POINT", (ox + 12.0, 2.6, 0.25), 3.0, 2000.0, size=0.05)
    dl(c, "TH", [(ox + x, y) for x in (3.0, 6.3, 9.6, 13.4, 16.0) for y in (1.4, 10.0)], H - 0.2, power=34.0, temp=3200.0)


# ====================================================================================================== spa 3: Ayurveda room
AYU = 600.0


def s_ayur(ox=AYU, mode="day"):
    """The Ayurveda room: a teak droni (the oil table), a Shirodhara stand with its brass vessel and a thin thread of warm
    oil, the oil warming in a brass pot inside a hot-water bath (steam), a tall brass lamp, shelves of herbs and oils,
    white lime walls, an oak floor, teak beams, and morning sun through a carved jali in the east wall.
    mode 'winter': the oak floor becomes a scan band and the warm loops beneath show."""
    c = coll("SP_Ayur")
    W, D, H = 6.5, 6.0, 3.3
    teak = P["walnut"]
    floor_m = scan_floor(c, "AY", P["oak"], ox + 6.3, ox + 0.2, 0.0, D, 0.0, width=1.8) if mode == "winter" else P["oak"]
    box(c, "AY_Floor", (ox - 0.2, -0.2, -0.03), (ox + W + 0.2, D + 0.2, 0.0), floor_m)
    if mode == "winter":
        box(c, "AY_Screed", (ox - 0.2, -0.2, -0.22), (ox + W + 0.2, D + 0.2, -0.16), P["concrete"])
        floor_loops(c, "AY", ox + 0.3, ox + W - 0.3, 0.3, D - 0.3, -0.08, pitch=0.2, r=0.016, kind="hot", amp=0.8)
    box(c, "AY_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["wall"])
    for k in range(8):
        box(c, f"AY_Beam{k}", (ox + 0.25, 0.3 + k * 0.75, H - 0.16), (ox + W - 0.25, 0.42 + k * 0.75, H - 0.001), teak, 0.003)
    box(c, "AY_WallW", (ox - 0.3, -0.2, 0.0), (ox, D + 0.2, H), P["wall"], 0.004)
    box(c, "AY_WallS", (ox - 0.28, -0.3, 0.0), (ox + W + 0.28, 0.0, H), P["wall"], 0.004)
    K.wall(c, "AY_WallN", ox - 0.28, ox + W + 0.28, 0.0, H, D, 0.3, P["wall"], [(ox + 0.9, ox + 2.7, 0.45, 2.75)])
    K.slider(c, "AY_WinN", ox + 0.9, ox + 2.7, 0.45, 2.75, D, panels=2, portal=True)
    box(c, "AY_GardenN", (ox - 30.0, D + 0.3, -0.2), (ox + W + 0.3, D + 30.0, -0.05), P["grass"])
    box(c, "AY_GWallN", (ox - 20.0, D + 6.0, 0.0), (ox + W + 7.0, D + 6.4, 3.0), P["wall"], 0.01)
    for k in range(3):
        prop(c, "shrub_02" if k % 2 else "tree_small_02", f"AY_NTree{k}", (ox + 0.5 + k * 1.4, D + 2.6 + (k % 2) * 1.2, 0.0), 70.0 * k, 1.5)
    jy0, jy1, jz0, jz1 = 1.9, 4.5, 0.6, 2.7                              # east wall with the jali window
    for nm, lo, hi in (("a", (ox + W, -0.2, 0.0), (ox + W + 0.3, jy0, H)), ("b", (ox + W, jy1, 0.0), (ox + W + 0.3, D + 0.2, H)),
                       ("c", (ox + W, jy0, 0.0), (ox + W + 0.3, jy1, jz0)), ("d", (ox + W, jy0, jz1), (ox + W + 0.3, jy1, H))):
        box(c, f"AY_WallE{nm}", lo, hi, P["wall"], 0.004)
    jali(c, "AY_Jali", jy0, jy1, jz0, jz1, ox + W + 0.04, P["wall"], pitch=0.15, bar=0.03, t=0.08, axis="y")
    box(c, "AY_JaliGlass", (ox + W + 0.14, jy0, jz0), (ox + W + 0.15, jy1, jz1), P["glass"])
    lookdev.add_window_portal("AY_Portal", (ox + W + 0.22, (jy0 + jy1) / 2, (jz0 + jz1) / 2), (jy1 - jy0, jz1 - jz0),
                              (math.radians(90), 0, math.radians(-90)), coll=c)
    box(c, "AY_Garden", (ox + W + 0.3, -30.0, -0.2), (ox + W + 30.0, D + 30.0, -0.05), P["grass"])
    box(c, "AY_GWall", (ox + W + 7.0, -20.0, 0.0), (ox + W + 7.4, D + 20.0, 3.0), P["wall"], 0.01)
    for k in range(5):
        prop(c, "tree_small_02", f"AY_Tree{k}", (ox + W + 3.0 + (k % 2), -2.0 + k * 2.4, 0.0), 50.0 * k, 1.6)
    # the droni: a teak table with a raised rim on four turned legs, linen on top, a brass bowl at its foot end
    dx, dy = ox + 3.1, 3.0
    for k, (ax, ay) in enumerate(((-0.95, -0.28), (0.95, -0.28), (-0.95, 0.28), (0.95, 0.28))):
        lathe(c, f"AY_Leg{k}", [(0.0, 0.0), (0.05, 0.0), (0.055, 0.08), (0.04, 0.18), (0.05, 0.45), (0.045, 0.62), (0.0, 0.62)], (dx + ax, dy + ay, 0.0), teak, 24)
    box(c, "AY_DroniBase", (dx - 1.1, dy - 0.38, 0.62), (dx + 1.1, dy + 0.38, 0.70), teak, 0.02)
    for nm, lo, hi in (("N", (dx - 1.1, dy + 0.32, 0.70), (dx + 1.1, dy + 0.38, 0.80)), ("S", (dx - 1.1, dy - 0.38, 0.70), (dx + 1.1, dy - 0.32, 0.80)),
                       ("E", (dx + 1.04, dy - 0.32, 0.70), (dx + 1.1, dy + 0.32, 0.80)), ("W", (dx - 1.1, dy - 0.32, 0.70), (dx - 1.04, dy + 0.32, 0.80))):
        box(c, f"AY_DroniRim{nm}", lo, hi, teak, 0.012)
    rb(c, "AY_DroniLinen", (2.06, 0.62, 0.015), (dx, dy, 0.708), P["linen"], 0.005)
    rb(c, "AY_DroniHead", (0.3, 0.3, 0.06), (dx - 0.85, dy, 0.745), P["linen"], 0.025)
    # the Shirodhara stand over the head end: two teak posts, a beam, the brass dhara vessel, a thread of warm oil
    hx = dx - 1.32
    lathe(c, "AY_CatchBowl", bowl_prof(0.13, 0.09), (hx, dy, 0.38), P["brass"], 48)
    box(c, "AY_CatchStand", (hx - 0.13, dy - 0.13, 0.0), (hx + 0.13, dy + 0.13, 0.38), teak, 0.01)
    oil = oil_mat()
    oz, orr = bowl_fill(c, "AY_OilPool", hx, dy, 0.38, 0.13, 0.09, 0.6, oil)
    for k, y in enumerate((dy - 0.55, dy + 0.55)):
        box(c, f"AY_Post{k}", (hx - 0.04, y - 0.04, 0.0), (hx + 0.04, y + 0.04, 1.95), teak, 0.006)
    box(c, "AY_PostBeam", (hx - 0.05, dy - 0.6, 1.95), (hx + 0.05, dy + 0.6, 2.03), teak, 0.006)
    lathe(c, "AY_Dhara", [(0.0, 0.0), (0.012, 0.0), (0.03, 0.03), (0.11, 0.16), (0.14, 0.24), (0.145, 0.255), (0.13, 0.25), (0.10, 0.17),
                          (0.025, 0.04), (0.0, 0.03)], (hx, dy, 1.28), P["brass"], 48)
    for k in range(3):
        a = 2 * math.pi * k / 3
        cyl(c, f"AY_Chain{k}", 0.003, (hx + 0.13 * math.cos(a), dy + 0.13 * math.sin(a), 1.53), (hx, dy, 1.95), P["brass"], 6)
    cyl(c, "AY_OilThread", 0.0035, (hx, dy, oz), (hx, dy, 1.28), oil_thread_mat(), 12)
    # the oil warmer: a steel water bath on a teak cabinet (south-east), a brass pot of oil inside, steam, a hot tap
    box(c, "AY_Cab", (ox + 4.9, 0.35, 0.0), (ox + 6.3, 1.0, 0.85), teak, 0.01)
    bx_, by_ = ox + 5.35, 0.68
    cyl(c, "AY_Bath", 0.24, (bx_, by_, 0.85), (bx_, by_, 1.05), P["steel"], 48)
    cyl(c, "AY_BathW", 0.226, (bx_, by_, 1.0), (bx_, by_, 1.02), water("sp_bath_w", tint=(0.92, 0.94, 0.94), wave=8.0, speed=0.3), 48)
    lathe(c, "AY_OilPot", [(0.0, 0.88), (0.09, 0.88), (0.12, 0.94), (0.12, 1.04), (0.10, 1.08), (0.11, 1.095), (0.09, 1.09), (0.105, 1.04),
                           (0.105, 0.94), (0.0, 0.91)], (bx_, by_, 0.0), P["brass"], 40)
    cyl(c, "AY_OilIn", 0.1, (bx_, by_, 1.05), (bx_, by_, 1.06), oil, 40)
    steam(c, "AY_BathSteam", (bx_, by_, 1.4), (0.6, 0.6, 0.7), density=0.35)
    tube(c, "AY_HotTap", [(ox + 6.25, 0.9, 0.85), (ox + 6.25, 0.9, 1.35), (ox + 5.8, 0.9, 1.35), (ox + 5.64, 0.78, 1.2)], 0.012, P["brass"])
    prop(c, "wooden_bowl_01", "AY_Bowl", (ox + 5.95, 0.55, 0.85), 30.0, 0.45)
    for k in range(3):                                               # herbal poultices (kizhi): linen bundles
        ball(c, f"AY_Kizhi{k}", 0.05, (ox + 6.05, 0.75 + k * 0.08, 0.9), P["linen"], 12)
    # shelves of herbs, oils and brass on the west wall
    for k in range(3):
        box(c, f"AY_Shelf{k}", (ox + 0.02, 1.2, 1.0 + k * 0.45), (ox + 0.35, 3.2, 1.04 + k * 0.45), teak, 0.003)
    amber = std._principled("sp_amber_glass", (0.45, 0.22, 0.05), rough=0.08, trans=0.7, ior=1.5)
    for k in range(6):
        cyl(c, f"AY_Jar{k}", 0.05, (ox + 0.18, 1.35 + k * 0.3, 1.04), (ox + 0.18, 1.35 + k * 0.3, 1.2), amber, 16)
    for k in range(3):
        prop(c, "brass_pot_01", f"AY_BrassPot{k}", (ox + 0.18, 1.5 + k * 0.6, 1.49), 0.0, 0.35)
    prop(c, "wooden_bowl_01", "AY_HerbBowl", (ox + 0.18, 2.2, 1.94), 0.0, 0.5)
    # the tall brass lamp (nilavilakku) in the north-east corner, five small flames
    lx, ly = ox + 5.7, 5.3
    lathe(c, "AY_Lamp", [(0.0, 0.0), (0.16, 0.0), (0.16, 0.03), (0.05, 0.08), (0.025, 0.2), (0.03, 0.9), (0.02, 1.05), (0.13, 1.12),
                         (0.14, 1.15), (0.0, 1.13)], (lx, ly, 0.0), P["brass"], 48)
    F = flower_mats()
    for k in range(5):
        a = 2 * math.pi * k / 5
        p = (lx + 0.11 * math.cos(a), ly + 0.11 * math.sin(a), 1.17)
        ball(c, f"AY_LampFl{k}", 0.008, p, F["flame"], 8).scale = (0.6, 0.6, 1.8)
        flicker(light(c, f"AY_LampL{k}", "POINT", (p[0], p[1], p[2] + 0.04), 1.4, 1900.0, size=0.01), 1.4, 0.25, k)
    prop(c, "potted_plant_02", "AY_Plant", (ox + 0.6, 5.3, 0.0), 40.0, 1.3)
    prop(c, "wicker_basket_02", "AY_Basket", (ox + 0.5, 0.6, 0.0), 10.0, 0.8)
    towel_stack(c, "AY_Towels", ox + 6.0, 1.6, 0.0, n=0)
    rb(c, "AY_Mat", (2.8, 1.6, 0.012), (dx, dy, 0.006), std._principled("sp_mat_ay", (0.20, 0.24, 0.30), rough=0.95, sheen=0.3, noise=0.06), 0.004)
    dl(c, "AY", [(ox + 1.6, 1.6), (ox + 4.8, 1.6), (ox + 1.6, 4.4), (ox + 4.8, 4.4)], H - 0.16, power=16.0, temp=4000.0)
    lathe(c, "AY_Pendant", [(0.0, 0.0), (0.012, 0.0), (0.012, -0.08), (0.11, -0.2), (0.115, -0.21)], (bx_, by_, 2.05), P["brass"], 40)
    cyl(c, "AY_PendantCord", 0.003, (bx_, by_, 2.05), (bx_, by_, H), P["black"], 6)
    light(c, "AY_PendantL", "SPOT", (bx_, by_, 1.92), 20.0, 2900.0, size=0.04, target=(bx_, by_, 0.85))


# ====================================================================================================== spa 4: showers
SHW = 900.0


def onyx_mat(name="sp_onyx", strength=0.55):
    """Backlit honey onyx: cloudy amber veins (distorted noise into the emission colour), lit from behind."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = std._principled(name, (0.62, 0.42, 0.22), rough=0.2, coat=0.5, emis=(1.0, 0.7, 0.4), emis_s=strength, noise=0.0, unclamped=True)
    N, Lk = m.node_tree.nodes, m.node_tree.links
    bs = next(n for n in N if n.bl_idname == "ShaderNodeBsdfPrincipled")
    tc, nz, cr = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 10.0
    nz.inputs["Roughness"].default_value = 0.62
    nz.inputs["Distortion"].default_value = 2.5
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.3, 0.72
    cr.color_ramp.elements[0].color = (0.50, 0.17, 0.03, 1.0)
    cr.color_ramp.elements[1].color = (1.0, 0.66, 0.30, 1.0)
    Lk.new(tc.outputs["Object"], nz.inputs["Vector"])
    Lk.new(nz.outputs["Fac"], cr.inputs["Fac"])
    Lk.new(cr.outputs["Color"], bs.inputs["Emission Color"])
    return m


def s_showers(ox=SHW):
    """The changing room: four rain showers behind glass on dark stone (two running, steam), a white-marble vanity with
    brass taps and round mirrors, an oak bench with rolled towels, oak lockers, and a long skylight."""
    c = coll("SP_Showers")
    W, D, H = 11.0, 6.4, 3.1
    box(c, "SH_Floor", (ox - 0.2, -0.2, -0.03), (ox + W + 0.2, D + 0.2, 0.0), P["marble"])
    sx0, sx1, sy0, sy1 = ox + 2.0, ox + 8.0, 2.0, 3.6                    # skylight over the bench
    for nm, lo, hi in (("S", (ox - 0.2, -0.2), (ox + W + 0.2, sy0)), ("N", (ox - 0.2, sy1), (ox + W + 0.2, D + 0.2)),
                       ("W", (ox - 0.2, sy0), (sx0, sy1)), ("E", (sx1, sy0), (ox + W + 0.2, sy1))):
        box(c, f"SH_Ceil{nm}", (lo[0], lo[1], H), (hi[0], hi[1], H + 0.3), P["wall"])
    box(c, "SH_SkyGlass", (sx0, sy0, H + 0.26), (sx1, sy1, H + 0.27), P["glass"])
    lookdev.add_window_portal("SH_SkyPortal", ((sx0 + sx1) / 2, (sy0 + sy1) / 2, H + 0.32), (sx1 - sx0, sy1 - sy0), (math.pi, 0, 0), coll=c)
    box(c, "SH_WallW", (ox - 0.3, -0.2, 0.0), (ox, D + 0.2, H), P["wall"], 0.004)
    box(c, "SH_WallE", (ox + W, -0.2, 0.0), (ox + W + 0.3, D + 0.2, H), P["wall"], 0.004)
    box(c, "SH_WallS", (ox - 0.28, -0.3, 0.0), (ox + W + 0.28, 0.0, H), P["wall"], 0.004)
    box(c, "SH_WallN", (ox - 0.28, D, 0.0), (ox + W + 0.28, D + 0.3, H), P["marble_dk"], 0.004)
    rain_w = flow_bump(std._principled("sp_rain_w", (0.93, 0.96, 0.99), rough=0.12, trans=0.55, ior=1.33, coat=0.3, noise=0.0),
                       speed=3.0, scale=(60.0, 60.0, 3.0))           # aerated rain-shower water: silvery, catches the light
    onyx = onyx_mat()                                                     # backlit honey onyx niche: the warm practical
    for k in range(4):                                                    # shower bays along the north wall
        x0 = ox + 1.2 + k * 1.7
        box(c, f"SH_Bay{k}Back", (x0, D - 0.06, 0.0), (x0 + 1.5, D, H), P["marble_dk"], 0.003)
        box(c, f"SH_Bay{k}Tray", (x0, D - 1.45, 0.0), (x0 + 1.5, D - 0.06, 0.012), P["marble_dk"])
        box(c, f"SH_Bay{k}Drain", (x0 + 0.3, D - 0.25, 0.012), (x0 + 1.2, D - 0.2, 0.014), P["brass"])
        box(c, f"SH_Bay{k}Wall", (x0 + 1.5, D - 1.45, 0.0), (x0 + 1.56, D - 0.06, H), P["marble_dk"], 0.003)
        box(c, f"SH_Bay{k}Glass", (x0 + 0.5, D - 1.47, 0.0), (x0 + 1.5, D - 1.45, 2.15), P["glass"])
        cyl(c, f"SH_Bay{k}Arm", 0.012, (x0 + 0.75, D - 0.06, 2.35), (x0 + 0.75, D - 0.75, 2.35), P["brass"], 12)
        cyl(c, f"SH_Bay{k}Head", 0.15, (x0 + 0.75, D - 0.75, 2.30), (x0 + 0.75, D - 0.75, 2.34), P["brass"], 40)
        cyl(c, f"SH_Bay{k}Valve", 0.05, (x0 + 1.2, D - 0.06, 1.05), (x0 + 1.2, D - 0.09, 1.05), P["brass"], 24)
        box(c, f"SH_Bay{k}Niche", (x0 + 0.15, D - 0.1, 1.1), (x0 + 0.65, D - 0.06, 1.45), onyx, 0.002)
        light(c, f"SH_BayL{k}", "SPOT", (x0 + 0.75, D - 0.35, 2.95), 90.0, 2700.0, size=0.05, target=(x0 + 0.75, D - 0.75, 0.0))
        if k in (1, 2):
            rain(c, f"SH_Rain{k}_", (x0 + 0.75, D - 0.75, 2.29), 0.012, n=48, r=0.125, mat=rain_w, stream_r=0.0019)
            steam(c, f"SH_Steam{k}", (x0 + 0.75, D - 0.75, 1.9), (1.5, 1.4, 2.4), density=0.045)
            light(c, f"SH_BayBk{k}", "SPOT", (x0 + 0.75, D - 0.12, 2.1), 45.0, 4200.0, size=0.04, target=(x0 + 0.75, D - 1.6, 0.4))
    box(c, "SH_Vanity", (ox + 1.0, 0.0, 0.75), (ox + 7.5, 0.62, 0.85), P["marble"], 0.006)
    box(c, "SH_VanityUnder", (ox + 1.05, 0.0, 0.25), (ox + 7.45, 0.55, 0.75), P["oak"], 0.006)
    mirror = std.metal_mat("sp_mirror", "#E8EAEC", rough=0.02, metallic=1.0, bump_str=0.0)
    for k in range(3):
        x = ox + 2.0 + k * 2.15
        cyl(c, f"SH_Basin{k}", 0.2, (x, 0.32, 0.85), (x, 0.32, 0.95), P["ceramic"], 40)
        tube(c, f"SH_Tap{k}", [(x, 0.06, 0.85), (x, 0.06, 1.1), (x, 0.2, 1.1), (x, 0.2, 1.04)], 0.012, P["brass"])
        cyl(c, f"SH_Mirror{k}", 0.36, (x, 0.02, 1.65), (x, 0.03, 1.65), mirror, 64)
    box(c, "SH_Bench", (ox + 2.0, 2.6, 0.0), (ox + 6.5, 3.05, 0.45), P["oak"], 0.01)
    for k in range(8):
        towel_roll(c, f"SH_BTow{k}", ox + 2.3 + k * 0.5, 2.82, 0.5, L=0.36, r=0.05, axis="y")
    for k in range(6):
        box(c, f"SH_Locker{k}", (ox + W - 0.6, 0.6 + k * 0.75, 0.0), (ox + W - 0.02, 1.33 + k * 0.75, 2.2), P["oak"], 0.004)
        box(c, f"SH_LockerPull{k}", (ox + W - 0.62, 1.2 + k * 0.75, 1.0), (ox + W - 0.6, 1.24 + k * 0.75, 1.3), P["brass"])
    light(c, "SH_LockL", "AREA", (ox + W - 0.5, 2.85, H - 0.35), 38.0, 2900.0, size=0.06, size_y=4.4, target=(ox + W - 0.1, 2.85, 0.6))
    prop(c, "wicker_basket_02", "SH_Basket", (ox + 7.6, 2.8, 0.0), 0.0, 0.9)
    prop(c, "potted_plant_02", "SH_PlantA", (ox + 1.45, 2.82, 0.0), 0.4, 1.3)            # green under the skylight at the bench ends
    prop(c, "potted_plant_02", "SH_PlantB", (ox + 7.0, 2.85, 0.0), 2.1, 1.2)
    prop(c, "potted_plant_04", "SH_Plant", (ox + 0.6, 0.6, 0.0), 0.0, 1.2)
    box(c, "SH_Cove", (ox + 1.0, D - 1.6, H - 0.02), (ox + 8.0, D - 1.56, H), P["cove"])
    dl(c, "SH", [(ox + x, y) for x in (1.2, 4.0, 6.1, 9.0) for y in (1.0, 4.4)], H, power=26.0, temp=3000.0)


# ====================================================================================================== spa 5: terrace plant court
PLT = 1200.0
TANK_S = (1.45 * 1.10) / 1.74        # Dev, 2 Dec: AVITOR 100 -> tank 110. The L500 PLANT tank (1.74 m) scaled to 1.6 m.


def plant_module(c, X, tag):
    """One AVITOR (1:1) + its hot-water tank at 1.1x the AVITOR's height, every pipe from a real nozzle along its own axis,
    through mep.py into the stone riser wall behind (y = 0.62)."""
    av = asset(c, "avitor", "STD_avitor__5tr_closed", f"AVITOR_{tag}", (X, 0.0, 0.12), 0.0)
    box(c, f"{tag}_Pad", (X - 2.55, -0.75, 0.0), (X + 0.65, 0.62, 0.12), P["concrete"], 0.006)
    tk = asset(c, "hw_tank", "STD_hw_tank__L500_PLANT", f"Tank_{tag}", (X - 1.85, 0.075, 0.12), -45.0)
    tk.scale = (TANK_S, TANK_S, TANK_S)
    bpy.context.view_layer.update()
    A = {q: port_of(av, f"PORT_{q}_1") for q in ("chw_supply", "chw_return", "hw_supply", "hw_return")}
    T = {q: port_of(tk, f"PORT_{q}_1") for q in ("heat_in", "heat_out", "hw_supply", "cold_in", "hw_return")}
    for q, (p, d) in A.items():
        mep.port(f"{tag}_A_{q}", p, tuple(d))
    for q, (p, d) in T.items():
        mep.port(f"{tag}_T_{q}", p, tuple(d))
    mep.BEND["tight"] = 0.05
    WY = 0.62
    for q, x, z in (("cs", X - 0.70, 1.25), ("cr", X - 0.66, 1.35), ("ds", X - 1.85, 2.45), ("cw", X - 1.15, 0.40)):
        mep.port(f"{tag}_W_{q}", (x, WY, z), (0, -1, 0), kind="wall")
    cold = {f: flow_mat("pl_c" + f, "cold", f, lam=0.72, v=0.6) for f in "SR"}
    hot = {f: flow_mat("pl_h" + f, "hot", f, lam=0.72, v=0.6) for f in "SR"}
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
    mep.run(c, f"{tag}_DHW_S", "hot", "S", [pts, (pts.x, pts.y, 2.45), (pts.x, WY, 2.45)], R2, f"{tag}_T_hw_supply", f"{tag}_W_ds", hot["S"])
    (pdr, ddr) = T["hw_return"]
    d1 = pdr + ddr * 0.22
    mep.port(f"{tag}_W_dr", (X - 1.25, WY, d1.z), (0, -1, 0), kind="wall")
    mep.run(c, f"{tag}_DHW_R", "hot", "R", [(X - 1.25, WY, d1.z), (X - 1.25, d1.y, d1.z), d1, pdr], R2,
            f"{tag}_W_dr", f"{tag}_T_hw_return", hot["R"])
    (pcw, dcw) = T["cold_in"]
    c1 = pcw + dcw * 0.22
    mep.run(c, f"{tag}_CW", "feed", "S", [(X - 1.15, WY, 0.40), (X - 1.15, c1.y, 0.40), (c1.x, c1.y, 0.40), (c1.x, c1.y, c1.z), pcw], 0.02,
            f"{tag}_W_cw", f"{tag}_T_cold_in", feed, size="branch")
    zs = 0.5 * (phs.z + ti1.z)
    pipe_support(c, f"{tag}_HEAT_S", Vector((X - 0.86, phs.y, zs)), Vector((X - 0.86, WY, zs)), (0, 0, 1))
    pipe_support(c, f"{tag}_DHW_R", Vector((X - 1.25, -0.30, d1.z)), Vector((X - 1.25, -0.30, 0.12)), (0, 1, 0), plate=True)
    pipe_support(c, f"{tag}_CW", Vector((X - 1.15, 0.04, 0.40)), Vector((X - 1.15, 0.04, 0.12)), (0, 1, 0), plate=True)
    print(f"plant {tag}: tank top {tk.matrix_world.translation.z + 1.74 * TANK_S:.3f} m, AVITOR top {0.12 + 1.45:.3f} m; HEAT_S z {phs.z:.2f}->{ti1.z:.2f}")
    return av


def s_plant(ox=PLT, mode="avitor"):
    """The spa's roof terrace: a timber deck under a pergola with planters, the city beyond; past louvred screens, the plant
    court: two AVITORs (the 12 TR pair, shown with the one 1:1 body) and their tanks against a charcoal riser wall.
    mode 'today': the same court with two standard outdoor units (heat rising) and the plunge pool's own chiller."""
    c = coll("SP_Plant")
    box(c, "PL_Slab", (ox - 18.0, -16.0, -0.35), (ox + 24.0, 14.0, 0.0), P["pavers"])
    box(c, "PL_Court", (ox - 0.5, -1.5, 0.0), (ox + 9.6, 0.62, 0.02), P["concrete"], 0.004)
    box(c, "PL_Wall", (ox - 0.8, 0.62, 0.0), (ox + 9.9, 1.0, 3.2), P["stone_w"], 0.006)
    box(c, "PL_WallCap", (ox - 0.85, 0.58, 3.2), (ox + 9.95, 1.05, 3.3), P["concrete"], 0.004)
    K.fins(c, "PL_ScrW", ox - 3.6, ox - 0.9, 0.5, 0.0, 2.7, pitch=0.12)
    K.fins(c, "PL_ScrE", ox + 10.0, ox + 12.7, 0.5, 0.0, 2.7, pitch=0.12)
    deck = pbr("sp_deck", "oak_veneer_01", 0.5, (0.86, 0.80, 0.72), 0.22, (0.5, 0.8), 0.3, 0.4)
    box(c, "PL_Deck", (ox - 14.0, -14.0, 0.0), (ox - 4.0, -3.0, 0.08), deck, 0.004)
    box(c, "PL_Parapet", (ox - 18.0, -16.25, 0.0), (ox + 24.0, -16.0, 1.1), P["wall"], 0.004)
    box(c, "PL_Ground", (ox - 500.0, -500.0, -40.4), (ox + 500.0, 700.0, -40.0), P["concrete"])
    city(c, ox - 320.0, ox + 320.0, 40.0, 340.0, z0=-40.0, seed=17, hmin=12.0, hmax=46.0, lit=1.0)
    for nm, lo, hi in (("E", (ox + 24.0, -16.0, 0.0), (ox + 24.25, 14.25, 1.1)), ("W", (ox - 18.25, -16.0, 0.0), (ox - 18.0, 14.25, 1.1)),
                       ("N", (ox - 17.99, 14.0, 0.0), (ox + 23.99, 14.25, 1.1))):  # the roof's parapet on every side (no shared faces)
        box(c, f"PL_Parapet{nm}", lo, hi, P["wall"], 0.004)
    city(c, ox + 70.0, ox + 420.0, -260.0, 40.0, z0=-40.0, seed=23, hmin=26.0, hmax=64.0, lit=1.0)     # the city east and west
    city(c, ox - 420.0, ox - 70.0, -260.0, 40.0, z0=-40.0, seed=29, hmin=26.0, hmax=64.0, lit=1.0)
    for k in range(11):                                    # pergola over the deck
        box(c, f"PL_Perg{k}", (ox - 14.0 + k * 1.0, -14.0, 2.8), (ox - 13.9 + k * 1.0, -3.0, 2.95), P["walnut"], 0.003)
    for k, (x, y) in enumerate(((ox - 14.0, -14.0), (ox - 4.15, -14.0), (ox - 14.0, -3.15), (ox - 4.15, -3.15))):
        box(c, f"PL_PergPost{k}", (x, y, 0.08), (x + 0.15, y + 0.15, 2.8), P["walnut"], 0.003)
    for k in range(3):
        rb(c, f"PL_Lounger{k}", (0.75, 1.9, 0.3), (ox - 11.5 + k * 2.4, -8.0, 0.23), P["linen"], 0.06)
    for i, (x, y, mdl) in enumerate(((ox - 5.0, -2.2, "potted_plant_02"), (ox + 13.5, -2.6, "shrub_01"), (ox - 8.0, -1.6, "shrub_02"),
                                     (ox + 16.0, -9.0, "potted_plant_02"), (ox - 2.4, -2.4, "potted_plant_02"))):
        box(c, f"PL_Planter{i}", (x - 0.55, y - 0.4, 0.0), (x + 0.55, y + 0.4, 0.6), P["concrete"], 0.006)
        prop(c, mdl, f"PL_Plant{i}", (x, y, 0.6), 37.0 * i, 1.3 if "potted" in mdl else 1.0)
    for k, x in enumerate((ox + 0.8, ox + 4.6, ox + 8.4)):
        box(c, f"PL_Sconce{k}", (x - 0.06, 0.55, 2.8), (x + 0.06, 0.62, 3.05), P["bronze"], 0.004)
        light(c, f"PL_ScL{k}", "SPOT", (x, 0.5, 2.92), 110.0, 2800.0, size=0.05, target=(x, -0.2, 0.0))
    mep.FLOOR_Z = 0.02
    mep.SLAB_Z = 3.2
    mep.WALLS.append((Vector((ox - 0.8, 0.62, 0.0)), Vector((ox + 9.9, 1.0, 3.2))))
    if mode == "avitor":
        for k in range(44):                               # slatted shade: the hangers' anchor
            x = ox - 0.8 + k * 0.245
            box(c, f"PL_Slat{k}", (x, -1.8, 3.2), (x + 0.07, 0.62, 3.32), P["walnut"], 0.002)
        box(c, "PL_FrontBeam", (ox - 0.8, -1.95, 3.08), (ox + 9.9, -1.8, 3.2), P["bronze"], 0.002)
        for k, x in enumerate((ox - 0.8, ox + 9.75)):
            box(c, f"PL_Post{k}", (x, -1.95, 0.0), (x + 0.15, -1.8, 3.08), P["bronze"], 0.002)
        for tag, X in (("A", ox + 3.4), ("B", ox + 7.6)):
            plant_module(c, X, tag)
        mep.wall_sleeves(c)
        mep.tee_fittings(c)
        tank_clean()
        amber = std._principled("v3_amber", (0.04, 0.04, 0.045), rough=0.3, emis=(1.0, 0.45, 0.04), emis_s=0.0, noise=0.0, unclamped=True)
        ball(c, "PL_SafeLamp", 0.022, (ox + 3.4 + 0.33, -0.37, 1.14), amber, 12)
    else:
        heat = vol_mat("sp_heat", (0.96, 0.90, 0.84), 0.22, rise=1.6, scale=2.4, emission=0.012, ecol=(1.0, 0.62, 0.38), aniso=0.0)
        cu = flow_mat("pl_cu", "copper", "R", lam=0.72, v=0.6)
        for k, X in enumerate((ox + 1.8, ox + 4.9)):
            box(c, f"PL_PadT{k}", (X - 1.2, -1.2, 0.0), (X + 1.2, 0.4, 0.12), P["concrete"], 0.006)
            asset(c, "vrf_outdoor", "STD_vrf_outdoor__single", f"PL_ODU{k}", (X, -0.4, 0.12), 0.0)
            blob(c, f"PL_Heat{k}", (X, -0.4, 3.9), (1.1, 1.1, 3.6), heat)
            for dy in (-0.05, 0.05):
                tube(c, f"PL_Cu{k}{dy:+.2f}", [(X - 0.6, -0.4 + dy, 0.5), (X - 0.9, -0.4 + dy, 0.5), (X - 0.9, -0.4 + dy, 2.4),
                                               (X - 0.9, 0.62, 2.4)], 0.012, cu)
        # the plunge pool's own chiller: a smaller packaged unit, its heat rising too, chilled water into the wall
        box(c, "PL_PadC", (ox + 7.0, -1.0, 0.0), (ox + 9.0, 0.4, 0.12), P["concrete"], 0.006)
        ch = asset(c, "vrf_outdoor", "STD_vrf_outdoor__single", "PL_Chiller", (ox + 8.0, -0.3, 0.12), 0.0)
        ch.scale = (0.72, 0.72, 0.72)
        blob(c, "PL_HeatC", (ox + 8.0, -0.3, 3.2), (0.9, 0.9, 2.8), heat)
        pw = flow_mat("pl_plw", "cold", "S", lam=0.72, v=0.5)
        tube(c, "PL_ChW", [(ox + 7.55, -0.3, 0.45), (ox + 7.35, -0.3, 0.45), (ox + 7.35, -0.3, 1.9), (ox + 7.35, 0.62, 1.9)], 0.022, pw)


# ====================================================================================================== spa 6: the back room, today
BCK = 1500.0


def s_back(ox=BCK):
    """Today's back of house: a fired boiler (its flame through the window), a yellow gas line, hot pipes up."""
    c = coll("SP_Back")
    W, D, H = 9.0, 7.0, 3.6
    box(c, "BK_Floor", (ox - 0.2, -0.2, -0.12), (ox + W + 0.2, D + 0.2, 0.0), P["concrete"])
    box(c, "BK_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["concrete"])
    for nm, lo, hi in (("B", (ox - 0.2, D, 0.0), (ox + W + 0.2, D + 0.2, H)), ("L", (ox - 0.2, -0.2, 0.0), (ox, D, H)),
                       ("R", (ox + W, -0.2, 0.0), (ox + W + 0.2, D, H))):
        box(c, f"BK_Wall{nm}", lo, hi, P["plaster_dk"], 0.004)
    box(c, "BK_WallF", (ox - 0.18, -0.22, 0.0), (ox + W + 0.18, 0.0, H), P["plaster_dk"], 0.004)     # the wall behind the camera
    box(c, "BK_Line", (ox + 0.5, 0.9, 0.0), (ox + W - 0.5, 0.96, 0.003), std._principled("v3_yellow", (0.6, 0.45, 0.05), rough=0.6))
    asset(c, "asm_boiler_room", "STD_asm_boiler_room__diesel_fired_boiler_skid", "BK_Boiler", (ox + 4.4, 4.0, 0.0), 0.0)
    fl = light(c, "BK_FlameL", "POINT", (ox + 5.7, 2.7, 1.0), 12.0, 1700.0, size=0.25)
    flicker(fl, 14.0, 0.35, 9)
    m = flow_mat("bk_hw", "hot", "S", lam=0.8, v=0.7, amp=0.7)
    tube(c, "BK_HW", [(ox + 5.4, 5.0, 1.6), (ox + 5.4, 5.0, 3.1), (ox + 8.6, 5.0, 3.1), (ox + 8.6, 5.0, H + 0.3)], 0.05, m)
    gas = std._principled("sp_gas_yellow", (0.72, 0.52, 0.03), rough=0.45, noise=0.03)
    tube(c, "BK_Gas", [(ox - 0.1, 6.4, 2.9), (ox + 2.6, 6.4, 2.9), (ox + 2.6, 6.4, 0.9), (ox + 3.3, 5.6, 0.9)], 0.025, gas)
    box(c, "BK_GasValve", (ox + 2.55, 6.35, 1.5), (ox + 2.65, 6.45, 1.62), std._principled("sp_valve_red", (0.55, 0.04, 0.03), rough=0.4))
    for k, x in enumerate((ox + 2.2, ox + 6.6)):
        box(c, f"BK_Fit{k}", (x - 0.6, 2.6, H - 0.1), (x + 0.6, 2.75, H - 0.05), P["lamp"])
        light(c, f"BK_FitL{k}", "AREA", (x, 2.67, H - 0.12), 110.0, 5000.0, size=1.2, size_y=0.15, target=(x, 2.67, 0.0))


# ====================================================================================================== spa 7: linen room
LIN = 1800.0


def s_linen(ox=LIN):
    """The linen room: oak shelves stacked with white towels, wicker baskets, two washer-extractors fed from the hot main,
    a towel-warming cabinet glowing behind glass, a folding table, and a window in the east wall."""
    c = coll("SP_Linen")
    W, D, H = 7.0, 5.0, 3.0
    box(c, "LN_Floor", (ox - 0.2, -0.2, -0.03), (ox + W + 0.2, D + 0.2, 0.0), P["terrazzo"])
    box(c, "LN_Ceil", (ox - 0.2, -0.2, H), (ox + W + 0.2, D + 0.2, H + 0.3), P["wall"])
    for nm, lo, hi in (("N", (ox - 0.28, D, 0.0), (ox + W + 0.28, D + 0.3, H)), ("W", (ox - 0.3, -0.2, 0.0), (ox, D, H)),
                       ("S", (ox - 0.28, -0.3, 0.0), (ox + W + 0.28, 0.0, H))):
        box(c, f"LN_Wall{nm}", lo, hi, P["wall"], 0.004)
    wy0, wy1, wz0, wz1 = 0.9, 4.1, 0.7, 2.7
    for nm, lo, hi in (("a", (ox + W, -0.2, 0.0), (ox + W + 0.3, wy0, H)), ("b", (ox + W, wy1, 0.0), (ox + W + 0.3, D + 0.2, H)),
                       ("c", (ox + W, wy0, 0.0), (ox + W + 0.3, wy1, wz0)), ("d", (ox + W, wy0, wz1), (ox + W + 0.3, wy1, H))):
        box(c, f"LN_WallE{nm}", lo, hi, P["wall"], 0.004)
    box(c, "LN_WinGlass", (ox + W + 0.12, wy0, wz0), (ox + W + 0.13, wy1, wz1), P["glass"])
    lookdev.add_window_portal("LN_Portal", (ox + W + 0.2, (wy0 + wy1) / 2, (wz0 + wz1) / 2), (wy1 - wy0, wz1 - wz0),
                              (math.radians(90), 0, math.radians(-90)), coll=c)
    for k in range(5):                                        # shelves on the west wall, stacked with towels
        box(c, f"LN_Shelf{k}", (ox + 0.02, 0.6, 0.3 + k * 0.45), (ox + 0.5, 3.6, 0.33 + k * 0.45), P["oak"], 0.003)
        for j in range(6):
            towel_stack(c, f"LN_St{k}{j}", ox + 0.26, 0.85 + j * 0.47, 0.33 + k * 0.45, n=4 if (j + k) % 3 else 5, w=0.38, d=0.32, rz=90.0)
    for k in range(2):
        box(c, f"LN_ShelfSide{k}", (ox + 0.02, 0.56 + k * 3.04, 0.0), (ox + 0.5, 0.6 + k * 3.04, 2.6), P["oak"], 0.003)
    hot = flow_mat("ln_hot", "hot", "S", lam=0.6, v=0.5, amp=0.8)
    tube(c, "LN_HotMain", [(ox + 1.9, D - 0.15, H + 0.2), (ox + 1.9, D - 0.15, 2.6), (ox + 4.8, D - 0.15, 2.6)], 0.022, hot)
    for k, x in enumerate((ox + 2.6, ox + 3.75)):             # two washer-extractors, each fed at its hot-water valve
        wsh = asset(c, "laundry_washer", "STD_laundry_washer__freestanding_rigid_mount", f"LN_Washer{k}", (x, D - 0.68, 0.0), 0.0)
        bpy.context.view_layer.update()
        try:
            p, d = port_of(wsh, "PORT_avitor_hot_water_inlet")
            tube(c, f"LN_Drop{k}", [(p.x, D - 0.15, 2.6), (p.x, D - 0.15, p.z), (p.x, p.y + 0.0001, p.z)], 0.014, hot)
        except KeyError:
            tube(c, f"LN_Drop{k}", [(x + 0.55, D - 0.15, 2.6), (x + 0.55, D - 0.15, 1.2)], 0.014, hot)
    # towel-warming cabinet on the north wall (east end): steel, a glass door, rolled towels on warm shelves
    wx0, wx1 = ox + 4.85, ox + 5.65
    box(c, "LN_Warmer", (wx0, D - 0.7, 0.0), (wx1, D - 0.02, 1.9), P["steel"], 0.01)
    box(c, "LN_WarmerGlass", (wx0 + 0.05, D - 0.72, 0.15), (wx1 - 0.05, D - 0.70, 1.8), P["glass"])
    for j in range(4):
        box(c, f"LN_WShelf{j}", (wx0 + 0.05, D - 0.65, 0.3 + j * 0.42), (wx1 - 0.05, D - 0.08, 0.32 + j * 0.42), P["steel"])
        for i in range(4):
            towel_roll(c, f"LN_WRoll{j}{i}", wx0 + 0.18 + i * 0.15, D - 0.37, 0.37 + j * 0.42, L=0.5, r=0.05, axis="y")
    light(c, "LN_WarmerL", "AREA", ((wx0 + wx1) / 2, D - 0.36, 1.85), 45.0, 2600.0, size=0.5, target=((wx0 + wx1) / 2, D - 0.36, 0.0))
    for k in range(3):
        prop(c, "wicker_basket_02", f"LN_Basket{k}", (ox + 1.4 + k * 0.7, 0.5, 0.0), 20.0 * k, 0.8)
    box(c, "LN_Table", (ox + 2.2, 1.6, 0.85), (ox + 3.8, 2.6, 0.9), P["oak"], 0.004)
    box(c, "LN_TableLeg", (ox + 2.25, 1.65, 0.0), (ox + 3.75, 2.55, 0.85), P["wall"], 0.004)
    towel_stack(c, "LN_TableSt", ox + 2.6, 2.1, 0.9, n=6, w=0.38, d=0.32)
    towel_stack(c, "LN_TableSt2", ox + 3.2, 2.1, 0.9, n=4, w=0.38, d=0.32)
    prop(c, "potted_plant_04", "LN_Plant", (ox + 6.5, 0.6, 0.0), 0.0, 1.1)
    dl(c, "LN", [(ox + x, y) for x in (1.5, 3.5, 5.5) for y in (1.4, 3.6)], H, power=26.0, temp=3500.0)


# ====================================================================================================== shots
LIGHT = {   # world: hdri, strength, rotation, tint; sun; exposure. Shaped light, never flat: low sun, practicals on.
    "lounge":   dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=1.0, wr=140.0, tint=(0.98, 0.99, 1.02), exposure=0.6, wb=4700.0,
                     sun=dict(elev=18.0, az=320.0, energy=4.5, temp=5200.0)),
    "lounge_dusk": dict(hdri="evening_road_01_puresky", ws=0.40, wr=300.0, tint=(0.80, 0.88, 1.10), exposure=0.55, wb=4300.0,
                     sun=dict(elev=3.0, az=300.0, energy=0.8, temp=3000.0)),
    "thermal":  dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=0.85, wr=140.0, tint=(0.97, 0.99, 1.03), exposure=0.35, wb=4800.0,
                     sun=dict(elev=16.0, az=350.0, energy=4.2, temp=5300.0)),
    "ayur":     dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=1.0, wr=200.0, tint=(0.98, 0.99, 1.02), exposure=0.8, wb=5000.0,
                     sun=dict(elev=22.0, az=95.0, energy=4.5, temp=5200.0)),
    "winter":   dict(hdri="kloppenheim_06_puresky", ws=0.60, wr=60.0, tint=(0.82, 0.88, 1.0), exposure=0.9, wb=5600.0,
                     sun=dict(elev=8.0, az=100.0, energy=0.7, temp=7000.0)),
    "showers":  dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=0.50, wr=140.0, tint=(1.0, 0.98, 0.96), exposure=0.3, wb=5400.0,
                     sun=dict(elev=55.0, az=150.0, energy=2.4, temp=5600.0)),
    "suite":    dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=0.5, wr=200.0, tint=(0.94, 0.97, 1.04), exposure=0.35,
                     sun=dict(elev=18.0, az=190.0, energy=1.8, temp=6200.0)),
    "linen":    dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=1.0, wr=180.0, tint=(1.0, 0.99, 0.97), exposure=0.6, wb=5000.0,
                     sun=dict(elev=24.0, az=100.0, energy=3.6, temp=5000.0)),
    "service":  dict(hdri="kloppenheim_06_puresky", ws=0.05, wr=0.0, tint=(1, 1, 1), exposure=0.3, wb=5200.0, sun=None),
    "dusk":     dict(hdri="evening_road_01_puresky", ws=0.75, wr=210.0, tint=(0.76, 0.88, 1.12), exposure=0.35,
                     sun=dict(elev=3.0, az=230.0, energy=1.0, temp=3200.0)),
    "day":      dict(hdri="kloofendal_48d_partly_cloudy_puresky", ws=0.60, wr=140.0, tint=(1.0, 0.98, 0.95), exposure=-0.5,
                     sun=dict(elev=32.0, az=55.0, energy=3.6, temp=5400.0)),
    "studio":   dict(hdri="kloppenheim_06_puresky", ws=0.02, wr=0.0, tint=(1, 1, 1), exposure=0.1, sun=None),
}
FX, FY = WEL + 5.2, 7.0                          # the foot bowl
HX, HY = AYU + 3.1 - 1.32, 3.0                   # the Shirodhara thread
PX, PY = THR + 13.4, 6.4                         # the cold plunge
SHOTS_FILM = [
    # key, secs, scene, light, camera keys [(t, loc, target)], extras
    # --- the hook: four temperatures
    ("K01", 3.3, "welcome", "lounge", [(0, (FX + 0.28, FY - 1.05, 0.66), (FX, FY, 0.13)), (1, (FX + 0.22, FY - 0.86, 0.6), (FX, FY, 0.13))], dict(lens=50.0, level=False)),
    ("K02", 6.0, "ayur", "ayur", [(0, (HX - 1.22, HY - 0.32, 1.07), (HX, HY, 1.05)), (1, (HX - 1.1, HY - 0.25, 1.06), (HX, HY, 1.04))], dict(lens=24.0)),
    ("K03", 2.7, "thermal", "thermal", [(0, (PX - 1.55, PY - 1.6, 0.95), (PX, PY, -0.12)), (1, (PX - 1.4, PY - 1.45, 0.9), (PX, PY, -0.12))], dict(lens=40.0, level=False)),
    ("K04", 3.4, "suite", "suite", [(0, (SPS + 3.7, 1.5, 1.3), (SPS + 2.4, 3.7, 0.7)), (1, (SPS + 3.55, 1.7, 1.28), (SPS + 2.4, 3.7, 0.7))], dict(lens=35.0, level=False)),
    # --- hot and cold side by side
    ("K05", 7.4, "thermal", "thermal", [(0, (THR + 11.2, 0.9, 1.7), (THR + 10.0, 7.6, 0.9)), (1, (THR + 11.8, 1.3, 1.65), (THR + 10.4, 7.6, 0.9))], dict(lens=24.0, shift_y=-0.1, ev=-0.55)),
    # --- today
    ("K06", 7.0, "plant_today", "dusk", [(0, (PLT + 4.2, -7.6, 1.5), (PLT + 4.2, 1.0, 3.0)), (1, (PLT + 4.2, -6.9, 1.5), (PLT + 4.2, 1.0, 3.2))], dict(lens=24.0, shift_y=0.16)),
    ("K07", 4.5, "back", "service", [(0, (BCK + 0.6, 0.4, 1.6), (BCK + 4.4, 4.4, 1.3)), (1, (BCK + 1.4, 0.9, 1.55), (BCK + 4.0, 4.4, 1.2))], dict(lens=24.0)),
    ("K06b", 4.0, "plant_today", "dusk", [(0, (PLT + 9.9, -3.5, 1.45), (PLT + 8.0, 0.0, 1.0)), (1, (PLT + 9.6, -3.1, 1.42), (PLT + 8.0, 0.0, 1.0))], dict(lens=30.0)),
    # --- one machine
    ("K09", 6.4, "studio", "studio", [(0, (STU - 1.2, -4.6, 1.0), (STU, 0.0, 0.75)), (1, (STU - 0.7, -3.4, 0.95), (STU, 0.0, 0.75))], dict(lens=40.0, rise=True, fan=True)),
    ("K09b", 8.5, "studio", "studio", [(0, (STU + 2.5, -3.1, 1.35), (STU - 0.5, 0.0, 0.5)), (1, (STU + 1.7, -3.5, 1.2), (STU - 0.6, 0.0, 0.5))], dict(lens=35.0, fan=True)),
    ("K11", 11.0, "plant", "dusk", [(0, (PLT + 5.5, -9.0, 4.4), (PLT + 5.5, 0.4, 1.0)), (1, (PLT + 5.5, -6.9, 1.9), (PLT + 5.5, 0.4, 1.1))], dict(lens=26.0, fan=True, level=False)),
    # --- the spa, room by room
    ("K12", 3.4, "welcome", "lounge", [(0, (WEL + 0.9, 0.9, 1.6), (WEL + 8.0, 7.0, 1.3)), (1, (WEL + 1.6, 1.1, 1.6), (WEL + 8.4, 7.0, 1.3))], dict(lens=24.0, shift_y=0.04, ev=-0.15)),
    ("K12b", 3.6, "welcome", "lounge", [(0, (FX + 1.5, FY - 2.3, 1.15), (FX - 0.2, FY + 0.5, 0.45)), (1, (FX + 1.3, FY - 2.0, 1.1), (FX - 0.2, FY + 0.5, 0.45))], dict(lens=32.0, level=False)),
    ("K13a", 7.3, "showers", "showers", [(0, (SHW + 0.6, 0.9, 1.6), (SHW + 6.0, 5.6, 1.3)), (1, (SHW + 2.0, 1.0, 1.6), (SHW + 7.2, 5.6, 1.3))], dict(lens=24.0, shift_y=0.04)),
    ("K13b", 6.1, "showers", "showers", [(0, (SHW + 4.32, 4.02, 1.5), (SHW + 5.35, 5.65, 1.72)), (1, (SHW + 4.42, 4.16, 1.52), (SHW + 5.35, 5.65, 1.74))], dict(lens=35.0, level=False, ev=0.5)),
    ("K14", 9.0, "thermal", "thermal", [(0, (THR + 17.0, 9.0, 1.6), (THR + 6.0, 3.0, 0.4)), (1, (THR + 16.6, 8.4, 1.6), (THR + 5.6, 2.6, 0.4))], dict(lens=24.0, ev=-0.15)),
    ("K15", 14.5, "thermal_x", "thermal", [(0, (THR + 17.2, 0.6, 2.5), (THR + 9.5, 4.0, 0.0)), (1, (THR + 16.6, 0.8, 2.45), (THR + 9.0, 4.0, 0.0))], dict(lens=24.0, level=False, ev=-0.15)),
    ("K16", 6.3, "thermal", "thermal", [(0, (THR + 10.4, 3.1, 1.15), (THR + 3.0, 1.2, 0.45)), (1, (THR + 9.9, 3.0, 1.1), (THR + 2.6, 1.2, 0.45))], dict(lens=35.0)),
    ("K17a", 2.2, "ayur", "ayur", [(0, (AYU + 0.5, 0.5, 1.6), (AYU + 4.5, 3.5, 1.0)), (1, (AYU + 0.8, 0.6, 1.6), (AYU + 4.7, 3.5, 1.0))], dict(lens=24.0)),
    ("K17b", 2.6, "ayur", "ayur", [(0, (AYU + 4.4, 1.9, 1.5), (AYU + 5.35, 0.68, 1.0)), (1, (AYU + 4.55, 1.75, 1.47), (AYU + 5.35, 0.68, 1.0))], dict(lens=45.0, level=False)),
    ("K18", 7.2, "suite", "suite", [(0, (SPS + 0.8, 7.2, 1.55), (SPS + 3.2, 2.0, 0.8)), (1, (SPS + 1.1, 7.0, 1.55), (SPS + 3.4, 2.0, 0.8))], dict(lens=24.0)),
    ("K19", 6.4, "linen", "linen", [(0, (LIN + 6.4, 0.5, 1.6), (LIN + 3.0, 4.2, 1.0)), (1, (LIN + 6.1, 0.8, 1.6), (LIN + 2.8, 4.2, 1.0))], dict(lens=24.0)),
    # --- the numbers, the winter, the power, the pair
    ("K20", 12.7, "plant", "day", [(0, (PLT + 1.3, -3.8, 1.55), (PLT + 4.8, 0.4, 1.1)), (1, (PLT + 6.6, -3.8, 1.55), (PLT + 10.1, 0.4, 1.1))], dict(lens=26.0, fan=True)),
    ("K21", 8.9, "ayur_winter", "winter", [(0, (AYU + 0.5, 0.5, 2.0), (AYU + 4.0, 3.4, 0.2)), (1, (AYU + 0.7, 0.7, 1.95), (AYU + 4.1, 3.5, 0.2))], dict(lens=24.0, level=False)),
    ("K22", 6.7, "plant", "day", [(0, (PLT - 3.0, -8.6, 1.6), (PLT + 5.0, 0.0, 1.2)), (1, (PLT - 2.6, -8.2, 1.6), (PLT + 5.2, 0.0, 1.2))], dict(lens=28.0, fan=True)),
    ("K23", 14.9, "plant", "dusk", [(0, (PLT + 6.3, -5.0, 1.6), (PLT + 5.5, 0.0, 1.0)), (1, (PLT + 4.4, -2.2, 1.35), (PLT + 3.6, -0.2, 1.05))], dict(lens=30.0, fan=True, safe=True, safe_at=0.38)),
    ("K24", 6.7, "lineup", "studio", [(0, (LINE + 4.0, -12.5, 1.5), (LINE + 5.2, 0.0, 1.0)), (1, (LINE + 6.0, -12.0, 1.45), (LINE + 5.6, 0.0, 1.0))], dict(lens=28.0, fan=True)),
    ("K26", 7.1, "welcome_dusk", "lounge_dusk", [(0, (WEL + 11.0, 1.0, 1.55), (WEL + 3.0, 7.5, 1.2)), (1, (WEL + 10.6, 1.3, 1.55), (WEL + 2.8, 7.6, 1.2))], dict(lens=24.0, shift_y=0.04)),
]
BUILD = {"welcome": lambda: s_welcome(), "welcome_dusk": lambda: s_welcome(mode="dusk"), "thermal": lambda: s_thermal(),
         "thermal_x": lambda: s_thermal(xray=True), "ayur": lambda: s_ayur(), "ayur_winter": lambda: s_ayur(mode="winter"),
         "showers": lambda: s_showers(), "plant": lambda: s_plant(), "plant_today": lambda: s_plant(mode="today"),
         "back": lambda: s_back(), "linen": lambda: s_linen(), "suite": lambda: s_spa_suite(), "studio": lambda: s_studio(),
         "lineup": lambda: s_lineup()}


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
            fs = int(n * ex.get("safe_at", 0.35))
            i.keyframe_insert("default_value", frame=fs)
            i.default_value = 6.0
            i.keyframe_insert("default_value", frame=fs + 24)
    return n, L


def render(key, f0, f1, out, res, spp, pick=None):
    n, L = setup_shot(key)
    ev = L["exposure"] + next(r for r in SHOTS_FILM if r[0] == key)[5].get("ev", 0.0)     # per-shot exposure offset
    backend = lookdev.setup_cycles(sc, res=(res, res * 9 // 16), samples=spp, adaptive=0.02, volume_bounces=1, diffuse_bounces=4,
                                   exposure=ev)
    sc.view_settings.exposure = ev
    if L.get("wb"):                     # camera white point for mixed interiors: practicals stay warm, white walls read white
        sc.view_settings.use_white_balance = True
        sc.view_settings.white_balance_temperature = L["wb"]
        sc.view_settings.white_balance_tint = 0.0
    sc.render.use_persistent_data = True
    sc.render.fps = FPS
    cy = sc.cycles
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 6, 3, 3
    cy.transmission_bounces, cy.transparent_max_bounces, cy.volume_bounces = 8, 8, 1
    cy.adaptive_threshold, cy.adaptive_min_samples = 0.04, 8
    cy.volume_step_rate = 2.5                 # soft steam: coarser steps look the same and cost far less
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
