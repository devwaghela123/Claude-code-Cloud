"""Architecture kit: building parts made once, as real geometry, then repeated (Dev, 25 Nov).

Merged New-Method standard (2026-11-26):
- Every box carries real metric cube-projected UVs (`std.apply_metric_box_uvs`) so tangent normal maps & 2K PBR work.
- All surface materials go through `std.pbr_mat()` with explicit physical `target_albedo` calibration (0.03..0.80 linear),
  eliminating the 1K dark-tint albedo collapse that turned interiors into brown bunkers.
- Window/slider/balustrade glass uses `std.arch_glass()` (passes 100% of sun/sky shadow & diffuse rays into interiors).
- Canopy soffit downlights use `lookdev.add_recessed_downlight()` with canonical LM-63 IES profiles.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
for _p in (os.path.join(REPO, "assets", "standard", "_lib"), os.path.join(REPO, "film", "lib")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import std      # noqa: E402
import lookdev  # noqa: E402

PH = os.path.join(REPO, "assets", "library", "polyhaven", "tex")
ACG = os.path.join(REPO, "assets", "library", "ambientcg", "tex")

BRICK = (0.230, 0.110, 0.075)          # IS 1077 traditional brick
JOINT = 0.010                          # mortar joint
COURSE = BRICK[2] + JOINT              # 0.085
PITCH = BRICK[0] + JOINT               # 0.240
MOD_W, MOD_H = 3 * PITCH, 4 * COURSE   # 0.72 x 0.34 m


# ---------------------------------------------------------------- materials (calibrated via std.py)
_M = {}


def reset_materials():
    _M.clear()


def _tex_mat(name, folder, tex, scale, tint=(1, 1, 1), rough=(0.3, 0.9), nstr=0.45,
             coat=0.0, metal=0.0, target_albedo=None):
    """Build calibrated PBR material via canonical std.pbr_mat (never dark-tint raw 1K maps)."""
    if name in _M and _M[name] and _M[name].name in bpy.data.materials:
        return _M[name]
    m = std.pbr_mat(
        name, tex_id=tex, folder=folder, uv_scale=(scale, scale),
        base_tint=tint, target_albedo=target_albedo,
        rough_from=(0.15, 0.85), rough_to=rough, normal_strength=nstr,
        macro_var=0.06, ao_dist=0.35, ao_dark=0.14,
        coat=coat, coat_rough=0.22, metallic=metal, use_box=False,
    )
    _M[name] = m
    return m


def _plain(name, rgb, rough=0.5, metal=0.0, trans=0.0, ior=1.45, coat=0.0, emit=None, es=0.0, noise=0.06):
    if name in _M and _M[name] and _M[name].name in bpy.data.materials:
        return _M[name]
    if trans >= 0.9 and rough <= 0.05:
        m = std.arch_glass(name, tint=rgb, rough=max(0.012, rough), ior=ior)
    else:
        m = std._principled(name, rgb, rough=rough, metal=metal, coat=coat, trans=trans, ior=ior,
                            emis=emit, emis_s=es, noise=0.0 if trans else noise,
                            unclamped=(metal > 0.5 or trans > 0.5 or es > 0))
    _M[name] = m
    return m


def brick_material():
    """Fired clay: each brick gets its own tone from a per-face attribute 'rnd' (set in brick_module)."""
    if "kit_brick" in _M and _M["kit_brick"].name in bpy.data.materials:
        return _M["kit_brick"]
    m = bpy.data.materials.new("kit_brick")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type = "GEOMETRY"
    at.attribute_name = "rnd"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].color = (0.30, 0.10, 0.055, 1)
    el[1].color = (0.52, 0.22, 0.12, 1)
    e2 = el.new(0.55)
    e2.color = (0.42, 0.15, 0.08, 1)
    e3 = el.new(0.85)
    e3.color = (0.36, 0.18, 0.12, 1)
    nt.links.new(at.outputs["Fac"], ramp.inputs["Fac"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(nz.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.82
    _M["kit_brick"] = m
    return m


def mats():
    """Canonical calibrated kit material palette (Rule 5c: true physical linear albedo 0.03..0.80, daylight-passing glass)."""
    return {
        "plaster":      _tex_mat("kit_plaster_ext", ACG, "Plaster001", 0.55, (0.99, 0.97, 0.94), (0.65, 0.92), 0.34, target_albedo=0.68),
        "plaster_warm": _tex_mat("kit_plaster_warm", ACG, "PaintedPlaster017", 0.50, (0.99, 0.96, 0.92), (0.62, 0.88), 0.24, target_albedo=0.66),
        "plaster_int":  std.pbr_mat("kit_plaster_int", tex_id="Plaster001", folder=ACG, uv_scale=(0.55, 0.55),
                                    base_tint=(0.99, 0.98, 0.96), target_albedo=0.72, sat_mult=0.35,
                                    rough_to=(0.72, 0.92), normal_strength=0.16, macro_var=0.04, ao_dark=0.12),
        "stone":        _tex_mat("kit_travertine", ACG, "Travertine009", 0.65, (0.98, 0.95, 0.90), (0.24, 0.52), 0.42, target_albedo=0.56),
        "concrete":     _tex_mat("kit_concrete", PH, "concrete_wall_006", 0.45, (0.95, 0.94, 0.91), (0.50, 0.82), 0.42, target_albedo=0.40),
        "timber":       _tex_mat("kit_timber", PH, "wood_planks", 0.95, (0.90, 0.65, 0.44), (0.30, 0.52), 0.36, coat=0.15, target_albedo=0.32),
        "brick":        brick_material(),
        "mortar":       _plain("kit_mortar", (0.46, 0.43, 0.39), 0.95, noise=0.04),
        "alu":          std.metal_mat("kit_alu_charcoal", "#1D1E20", rough=0.30, metallic=0.88, bump_str=0.015),
        "steel":        std.metal_mat("kit_steel_ss", "#AEB2B6", rough=0.24, metallic=1.0, bump_str=0.02),
        "glass":        std.arch_glass("kit_glass", tint=(0.94, 0.97, 0.98), rough=0.014, ior=1.52),
        "seal":         _plain("kit_seal", (0.03, 0.03, 0.03), 0.6),
        "pvc_grey":     _plain("kit_pvc_grey", (0.32, 0.33, 0.34), 0.45),
    }


# ---------------------------------------------------------------- geometry helpers (real metric UVs!)
def _obj(name, bm, mat, coll):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    if mat:
        me.materials.append(mat)
    return o


def _bevel(o, w=0.003, seg=2, angle=40):
    b = o.modifiers.new("bevel", "BEVEL")
    b.width = w
    b.segments = seg
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(angle)
    b.harden_normals = True
    wn = o.modifiers.new("wn", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def box(coll, name, lo, hi, mat, bev=0.0, uv_scale=1.0):
    """Box from corner `lo` to `hi` with real metric cube-projected UVs (so tangent normals & PBR tile cleanly)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector([b - a for a, b in zip(lo, hi)]), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector([(a + b) / 2 for a, b in zip(lo, hi)]), verts=bm.verts)
    std.apply_metric_box_uvs(bm, uv_scale=uv_scale)
    o = _obj(name, bm, mat, coll)
    if bev:
        _bevel(o, bev)
    return o


def cyl(coll, name, r, a, b, mat, verts=24):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=d.length)
    std.apply_metric_box_uvs(bm, uv_scale=1.0)
    o = _obj(name, bm, mat, coll)
    o.location = (a + b) / 2
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    for p in o.data.polygons:
        p.use_smooth = True
    return o


# ---------------------------------------------------------------- bricks
def brick_module(coll, name="KIT_brick_module", seed=7):
    """3 bricks x 4 courses in stretcher bond, real bevelled bricks; one mesh; per-brick 'rnd' face attribute."""
    rng = random.Random(seed)
    bm = bmesh.new()
    lay = bm.faces.layers.float.new("rnd")
    for c in range(4):
        off = (PITCH / 2) if c % 2 else 0.0
        for i in range(3):
            x0c = i * PITCH + off
            x1c = x0c + BRICK[0]
            z0 = c * COURSE + JOINT / 2
            inset = rng.uniform(-0.0015, 0.0015)
            g = bmesh.ops.create_cube(bm, size=1.0)["verts"]
            bmesh.ops.scale(bm, vec=Vector((x1c - x0c, BRICK[1], BRICK[2])), verts=g)
            bmesh.ops.translate(bm, vec=Vector(((x0c + x1c) / 2, BRICK[1] / 2 + inset, z0 + BRICK[2] / 2)), verts=g)
            r = rng.random()
            for f in {f for v in g for f in v.link_faces}:
                f[lay] = r
    std.apply_metric_box_uvs(bm, uv_scale=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    me.materials.append(brick_material())
    _bevel(o, 0.004, 2, 60)
    return o


def brick_wall(coll, name, x0, x1, z0, z1, yf, module=None):
    """The module arrayed across x0..x1, z0..z1 (snapped to whole bricks), its face at y = yf, mortar bed behind."""
    nx = max(1, round((x1 - x0) / MOD_W))
    nz = max(1, round((z1 - z0) / MOD_H))
    src = module or brick_module(coll)
    o = src.copy()
    o.data = src.data
    o.name = name
    coll.objects.link(o)
    o.hide_render = False
    o.hide_viewport = False
    o.location = (x0, yf, z0)
    a1 = o.modifiers.new("ax", "ARRAY")
    a1.count = nx
    a1.use_relative_offset = False
    a1.use_constant_offset = True
    a1.constant_offset_displace = (MOD_W, 0, 0)
    a2 = o.modifiers.new("az", "ARRAY")
    a2.count = nz
    a2.use_relative_offset = False
    a2.use_constant_offset = True
    a2.constant_offset_displace = (0, 0, MOD_H)
    box(coll, name + "_mortar", (x0, yf + 0.008, z0), (x0 + nx * MOD_W, yf + BRICK[1], z0 + nz * MOD_H), mats()["mortar"])
    if module is None:
        src.hide_render = True
        src.hide_viewport = True
    return o, (x0 + nx * MOD_W, z0 + nz * MOD_H)


# ---------------------------------------------------------------- walls with real openings
def wall(coll, name, x0, x1, z0, z1, yf, t, mat, openings=(), axis="x"):
    """A wall of thickness t; openings = [(a0, a1, zb, zt)] cut through (their sides are the reveals)."""
    if axis == "x":
        o = box(coll, name, (x0, yf, z0), (x1, yf + t, z1), mat, 0.004)
    else:
        o = box(coll, name, (yf, x0, z0), (yf + t, x1, z1), mat, 0.004)
    for k, (a0, a1, zb, zt) in enumerate(openings):
        if axis == "x":
            c = box(coll, f"{name}_cut{k}", (a0, yf - 0.05, zb), (a1, yf + t + 0.05, zt), None)
        else:
            c = box(coll, f"{name}_cut{k}", (yf - 0.05, a0, zb), (yf + t + 0.05, a1, zt), None)
        c.hide_render = True
        c.hide_viewport = True
        c.display_type = "WIRE"
        m = o.modifiers.new(f"open{k}", "BOOLEAN")
        m.object = c
        m.operation = "DIFFERENCE"
        m.solver = "EXACT"
    # Keep bevel + weighted_normal after boolean cuts (only when openings actually added BOOLEAN modifiers!)
    if openings:
        while o.modifiers[0].type in ("BEVEL", "WEIGHTED_NORMAL"):
            o.modifiers.move(0, len(o.modifiers) - 1)
    return o


# ---------------------------------------------------------------- windows and doors
def window(coll, name, x0, x1, zb, zt, yf, t=0.23, panes=None, sill=True, setback=0.07, transom=None, portal=True):
    """Aluminium window with daylight-passing arch_glass + optional Cycles Light Portal."""
    M = mats()
    w = x1 - x0
    h = zt - zb
    F, D = 0.06, 0.075
    panes = panes or max(1, round(w / 1.2))
    y0 = yf + setback
    y1 = y0 + D
    parts = [
        box(coll, f"{name}_fr_b", (x0, y0, zb), (x1, y1, zb + F), M["alu"], 0.003),
        box(coll, f"{name}_fr_t", (x0, y0, zt - F), (x1, y1, zt), M["alu"], 0.003),
        box(coll, f"{name}_fr_l", (x0, y0, zb), (x0 + F, y1, zt), M["alu"], 0.003),
        box(coll, f"{name}_fr_r", (x1 - F, y0, zb), (x1, y1, zt), M["alu"], 0.003),
    ]
    for i in range(1, panes):
        xm = x0 + w * i / panes
        parts.append(box(coll, f"{name}_mul{i}", (xm - 0.025, y0 - 0.005, zb + F), (xm + 0.025, y1, zt - F), M["alu"], 0.003))
    if transom:
        parts.append(box(coll, f"{name}_tr", (x0 + F, y0 - 0.005, transom - 0.025), (x1 - F, y1, transom + 0.025), M["alu"], 0.003))
    gy = y0 + D / 2
    box(coll, f"{name}_glass", (x0 + F, gy - 0.004, zb + F), (x1 - F, gy + 0.004, zt - F), M["glass"])
    box(coll, f"{name}_seal", (x0 + F, gy - 0.009, zb + F), (x1 - F, gy - 0.004, zb + F + 0.012), M["seal"])
    if portal:
        lookdev.add_window_portal(f"{name}_portal", ((x0 + x1) / 2, gy + 0.04, (zb + zt) / 2),
                                  (max(0.2, w - 2 * F), max(0.2, h - 2 * F)),
                                  (math.radians(90), 0.0, 0.0), coll=coll)
    if sill:
        box(coll, f"{name}_sill", (x0 - 0.03, yf - 0.04, zb - 0.03), (x1 + 0.03, y0 + 0.02, zb), M["stone"], 0.003)
        box(coll, f"{name}_drip", (x0 - 0.03, yf - 0.03, zb - 0.034), (x1 + 0.03, yf - 0.024, zb - 0.03), M["seal"])
    return parts


def slider(coll, name, x0, x1, zb, zt, yf, panels=4, setback=0.05, portal=True):
    """Full-height sliding glass doors with daylight-passing arch_glass + Cycles Light Portal."""
    M = mats()
    w = (x1 - x0) / panels
    F = 0.045
    box(coll, f"{name}_head", (x0, yf + setback, zt - 0.07), (x1, yf + setback + 0.12, zt), M["alu"], 0.003)
    box(coll, f"{name}_track", (x0, yf + setback, zb), (x1, yf + setback + 0.12, zb + 0.025), M["alu"], 0.003)
    for i in range(panels):
        a = x0 + i * w - (0.02 if i else 0)
        b = x0 + (i + 1) * w + (0.02 if i < panels - 1 else 0)
        y = yf + setback + (0.02 if i % 2 else 0.07)
        for nm, lo, hi in (("l", (a, y, zb + 0.025), (a + F, y + 0.04, zt - 0.07)),
                           ("r", (b - F, y, zb + 0.025), (b, y + 0.04, zt - 0.07)),
                           ("b", (a, y, zb + 0.025), (b, y + 0.04, zb + 0.025 + F * 2)),
                           ("t", (a, y, zt - 0.07 - F), (b, y + 0.04, zt - 0.07))):
            box(coll, f"{name}_{i}{nm}", lo, hi, M["alu"], 0.002)
        box(coll, f"{name}_{i}g", (a + F, y + 0.016, zb + 0.025 + F * 2), (b - F, y + 0.024, zt - 0.07 - F), M["glass"])
        box(coll, f"{name}_{i}h",
            (b - F - 0.02 if i % 2 == 0 else a + F, y - 0.02, zb + 0.9),
            (b - F if i % 2 == 0 else a + F + 0.02, y, zb + 1.3), M["steel"], 0.004)
    if portal:
        lookdev.add_window_portal(f"{name}_portal", ((x0 + x1) / 2, yf + setback + 0.14, (zb + zt) / 2),
                                  (max(0.3, (x1 - x0) - 0.1), max(0.3, (zt - zb) - 0.12)),
                                  (math.radians(90), 0.0, 0.0), coll=coll)


def pivot_door(coll, name, x0, x1, zb, zt, yf, setback=0.08):
    """Main door: 1.2 m timber pivot leaf with vertical grooves, steel pull, in a steel frame."""
    M = mats()
    box(coll, f"{name}_frame_l", (x0, yf + setback - 0.01, zb), (x0 + 0.05, yf + setback + 0.06, zt), M["alu"], 0.002)
    box(coll, f"{name}_frame_r", (x1 - 0.05, yf + setback - 0.01, zb), (x1, yf + setback + 0.06, zt), M["alu"], 0.002)
    box(coll, f"{name}_frame_t", (x0, yf + setback - 0.01, zt - 0.05), (x1, yf + setback + 0.06, zt), M["alu"], 0.002)
    leaf = box(coll, f"{name}_leaf", (x0 + 0.055, yf + setback, zb + 0.01), (x1 - 0.055, yf + setback + 0.05, zt - 0.055), M["timber"], 0.003)
    n = int((x1 - x0 - 0.11) / 0.09)
    for i in range(1, n):
        x = x0 + 0.055 + i * (x1 - x0 - 0.11) / n
        box(coll, f"{name}_gr{i}", (x - 0.004, yf + setback - 0.002, zb + 0.1), (x + 0.004, yf + setback + 0.004, zt - 0.15), M["seal"])
    cyl(coll, f"{name}_pull", 0.016, (x1 - 0.22, yf + setback - 0.07, zb + 0.6), (x1 - 0.22, yf + setback - 0.07, zb + 1.9), M["steel"])
    for z in (zb + 0.7, zb + 1.8):
        cyl(coll, f"{name}_pullstand{z:.1f}", 0.008, (x1 - 0.22, yf + setback - 0.07, z), (x1 - 0.22, yf + setback, z), M["steel"], 12)
    return leaf


# ---------------------------------------------------------------- edges, rails, screens, rainwater
def coping(coll, name, x0, x1, y0, y1, z, axis="x"):
    M = mats()
    o = 0.03
    if axis == "x":
        box(coll, name, (x0 - o, y0 - o, z), (x1 + o, y1 + o, z + 0.04), M["stone"], 0.003)
    else:
        box(coll, name, (y0 - o, x0 - o, z), (y1 + o, x1 + o, z + 0.04), M["stone"], 0.003)


def plinth(coll, name, x0, x1, yf, h=0.45, axis="x"):
    M = mats()
    n = max(1, int(round((x1 - x0) / 0.6)))
    w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * w + 0.002, x0 + (i + 1) * w - 0.002
        if axis == "x":
            box(coll, f"{name}_{i}", (a, yf - 0.02, 0.0), (b, yf + 0.02, h), M["stone"], 0.002)
        else:
            box(coll, f"{name}_{i}", (yf - 0.02, a, 0.0), (yf + 0.02, b, h), M["stone"], 0.002)


def balustrade(coll, name, x0, x1, y, z, h=1.05):
    M = mats()
    n = max(1, round((x1 - x0) / 1.0))
    w = (x1 - x0) / n
    box(coll, f"{name}_chan", (x0, y - 0.03, z), (x1, y + 0.03, z + 0.08), M["alu"], 0.003)
    for i in range(n):
        box(coll, f"{name}_g{i}", (x0 + i * w + 0.006, y - 0.006, z + 0.08), (x0 + (i + 1) * w - 0.006, y + 0.006, z + h - 0.02), M["glass"])
    cyl(coll, f"{name}_rail", 0.021, (x0, y, z + h), (x1, y, z + h), M["steel"])


def fins(coll, name, x0, x1, yf, zb, zt, pitch=0.15, depth=0.12, thick=0.04):
    M = mats()
    n = int((x1 - x0) / pitch)
    for i in range(n + 1):
        x = x0 + i * pitch
        box(coll, f"{name}_{i}", (x - thick / 2, yf - depth, zb), (x + thick / 2, yf, zt), M["timber"], 0.003)
    for z in (zb + 0.05, zt - 0.05):
        box(coll, f"{name}_rail{z:.2f}", (x0 - 0.02, yf - 0.03, z - 0.015), (x1 + 0.02, yf - 0.01, z + 0.015), M["alu"])


def downpipe(coll, name, x, y, z_top, r=0.05):
    M = mats()
    cyl(coll, name, r, (x, y - 0.06 - r, 0.12), (x, y - 0.06 - r, z_top), M["pvc_grey"], 28)
    z = 0.6
    while z < z_top - 0.2:
        cyl(coll, f"{name}_br{z:.1f}", r + 0.006, (x, y - 0.06 - r, z - 0.02), (x, y - 0.06 - r, z + 0.02), M["steel"], 28)
        box(coll, f"{name}_brk{z:.1f}", (x - 0.012, y - 0.07, z - 0.012), (x + 0.012, y, z + 0.012), M["steel"])
        z += 1.5
    cyl(coll, f"{name}_shoe", r, (x, y - 0.06 - r, 0.12), (x, y - 0.06 - r - 0.18, 0.05), M["pvc_grey"], 28)


def slab_edge(coll, name, x0, x1, y0, y1, z, t=0.30, mat=None, lights=()):
    """Cantilever slab with fascia, soffit, and calibrated IES recessed downlights (Rule 5b)."""
    M = mats()
    s = box(coll, name, (x0, y0, z - t), (x1, y1, z), mat or M["concrete"], 0.006)
    out = []
    for k, x in enumerate(lights):
        dl = lookdev.add_recessed_downlight(
            f"{name}_dl{k}", (x, y0 + 0.45, z - t),
            ies_name="downlight_55deg.ies", power=65.0, temp_k=2850.0, coll=coll,
        )
        out.append(dl)
    return s, out
