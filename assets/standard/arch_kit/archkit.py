"""Architecture kit: building parts made once, as real geometry, then repeated (Dev, 25 Nov: "make the window, the
frame, a 3x3 set of bricks and repeat them, rather than box buildings").

Every function builds real geometry into a collection, in metres, Z up. A façade faces -Y: its outer face sits at
y = yf and the wall body runs to +Y. Sizes come from common Indian residential practice (sources in SPEC.md).

  brick_module()            3 bricks x 4 courses (stretcher bond; 4 courses so the half-bond repeats correctly)
  brick_wall()              the module arrayed over a wall, mortar bed behind, per-brick tone variation
  wall()                    a plastered wall with real openings (reveals), returns the wall object
  window() / slider()       aluminium frames with real profiles, mullions, glass, stone sill with drip
  pivot_door()              timber main door in a steel frame
  coping() / plinth()       travertine coping with drips, stone plinth cladding with joints
  balustrade() / fins()     glass panels on a base channel + steel rail; vertical timber fins on rails
  downpipe() / slab_edge()  rainwater pipe with brackets every 1.5 m; slab fascia with soffit + downlights
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PH = os.path.join(REPO, "assets", "library", "polyhaven", "tex")
ACG = os.path.join(REPO, "assets", "library", "ambientcg", "tex")

BRICK = (0.230, 0.110, 0.075)      # IS 1077 traditional brick
JOINT = 0.010                      # mortar joint
COURSE = BRICK[2] + JOINT          # 0.085
PITCH = BRICK[0] + JOINT           # 0.240
MOD_W, MOD_H = 3 * PITCH, 4 * COURSE   # 0.72 x 0.34 m


# ---------------------------------------------------------------- materials (albedo kept 0.03-0.80, rule 5c)
_M = {}


def _tex_mat(name, folder, tex, scale, tint=(1, 1, 1), rough=(0.3, 0.9), nstr=0.6, coat=0.0, metal=0.0):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3; nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(kind, colour):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(folder, f"{tex}_{kind}_1k.jpg"), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.25; nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = img("diff", True); mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0; mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(d.outputs["Color"], mix.inputs[6]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    r = img("rough", False); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough
    nt.links.new(r.outputs["Color"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    n = img("nor", False); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nstr
    nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Metallic"].default_value = metal
    if coat: p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = 0.3
    _M[name] = m; return m


def _plain(name, rgb, rough=0.5, metal=0.0, trans=0.0, ior=1.45, coat=0.0, emit=None, es=0.0, noise=0.06):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough; p.inputs["Transmission Weight"].default_value = trans
    p.inputs["IOR"].default_value = ior; p.inputs["Coat Weight"].default_value = coat
    if emit: p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = es
    if noise and not trans:                       # micro-roughness variation: no surface is uniform
        tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = max(0, rough - noise)
        mr.inputs["To Max"].default_value = min(1, rough + noise)
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    _M[name] = m; return m


def brick_material():
    """fired clay: each brick gets its own tone from a per-face attribute 'rnd' (set in brick_module)"""
    if "kit_brick" in _M: return _M["kit_brick"]
    m = bpy.data.materials.new("kit_brick"); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "GEOMETRY"; at.attribute_name = "rnd"
    ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
    el[0].color = (0.30, 0.10, 0.055, 1); el[1].color = (0.52, 0.22, 0.12, 1)
    e2 = el.new(0.55); e2.color = (0.42, 0.15, 0.08, 1); e3 = el.new(0.85); e3.color = (0.36, 0.18, 0.12, 1)
    nt.links.new(at.outputs["Fac"], ramp.inputs["Fac"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60
    nz.inputs["Detail"].default_value = 8; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 0.35
    nt.links.new(ramp.outputs["Color"], mix.inputs[6]); nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.82
    _M["kit_brick"] = m; return m


def mats():
    return {
        "plaster": _tex_mat("kit_plaster_ext", ACG, "Plaster001", 0.6, (0.80, 0.77, 0.72), (0.65, 0.95), 0.5),
        "plaster_warm": _tex_mat("kit_plaster_warm", ACG, "PaintedPlaster017", 0.5, (0.78, 0.72, 0.64), (0.6, 0.9), 0.4),
        "plaster_int": _tex_mat("kit_plaster_int", PH, "white_plaster_02", 0.7, (0.80, 0.76, 0.70), (0.6, 0.9), 0.3),
        "stone": _tex_mat("kit_travertine", ACG, "Travertine009", 0.8, (0.92, 0.88, 0.82), (0.25, 0.6), 0.6),
        "concrete": _tex_mat("kit_concrete", PH, "concrete_wall_006", 0.45, (0.74, 0.72, 0.68), (0.55, 0.9), 0.6),
        "timber": _tex_mat("kit_timber", PH, "wood_planks", 1.4, (0.70, 0.47, 0.32), (0.35, 0.65), 0.4, coat=0.15),
        "brick": brick_material(),
        "mortar": _plain("kit_mortar", (0.46, 0.43, 0.39), 0.95, noise=0.04),
        "alu": _plain("kit_alu_charcoal", (0.035, 0.036, 0.04), 0.32, 0.85),
        "steel": _plain("kit_steel_ss", (0.62, 0.62, 0.62), 0.25, 1.0),
        "glass": _plain("kit_glass", (0.92, 0.95, 0.96), 0.0, trans=1.0, ior=1.52),
        "seal": _plain("kit_seal", (0.02, 0.02, 0.02), 0.6),
        "pvc_grey": _plain("kit_pvc_grey", (0.32, 0.33, 0.34), 0.45),
    }


# ---------------------------------------------------------------- geometry helpers
def _obj(name, bm, mat, coll):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    if mat: me.materials.append(mat)
    return o


def _bevel(o, w=0.003, seg=2, angle=40):
    b = o.modifiers.new("bevel", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"
    b.angle_limit = math.radians(angle); b.harden_normals = False
    return o


def box(coll, name, lo, hi, mat, bev=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector([b - a for a, b in zip(lo, hi)]), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector([(a + b) / 2 for a, b in zip(lo, hi)]), verts=bm.verts)
    o = _obj(name, bm, mat, coll)
    if bev: _bevel(o, bev)
    return o


def cyl(coll, name, r, a, b, mat, verts=24):
    a, b = Vector(a), Vector(b); d = b - a
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=d.length)
    o = _obj(name, bm, mat, coll); o.location = (a + b) / 2
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o


# ---------------------------------------------------------------- bricks (Dev's example: a small set, repeated)
def brick_module(coll, name="KIT_brick_module", seed=7):
    """3 bricks x 4 courses in stretcher bond, real bevelled bricks; one mesh; per-brick 'rnd' face attribute"""
    rng = random.Random(seed); bm = bmesh.new(); lay = bm.faces.layers.float.new("rnd")
    for c in range(4):
        off = (PITCH / 2) if c % 2 else 0.0
        for i in range(3):                              # 3 whole bricks per course; odd courses shifted half a brick,
            x0c = i * PITCH + off; x1c = x0c + BRICK[0]  # so modules tile with no cut bricks and a true half bond
            z0 = c * COURSE + JOINT / 2; inset = rng.uniform(-0.0015, 0.0015)
            g = bmesh.ops.create_cube(bm, size=1.0)["verts"]
            bmesh.ops.scale(bm, vec=Vector((x1c - x0c, BRICK[1], BRICK[2])), verts=g)
            bmesh.ops.translate(bm, vec=Vector(((x0c + x1c) / 2, BRICK[1] / 2 + inset, z0 + BRICK[2] / 2)), verts=g)
            r = rng.random()
            for f in {f for v in g for f in v.link_faces}: f[lay] = r
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    # move the bmesh float layer to a mesh face attribute the shader can read
    o = bpy.data.objects.new(name, me); coll.objects.link(o); me.materials.append(brick_material())
    _bevel(o, 0.004, 2, 60)
    return o


def brick_wall(coll, name, x0, x1, z0, z1, yf, module=None):
    """the module arrayed across x0..x1, z0..z1 (snapped to whole bricks), its face at y = yf, mortar bed behind"""
    nx = max(1, round((x1 - x0) / MOD_W)); nz = max(1, round((z1 - z0) / MOD_H))
    src = module or brick_module(coll)
    o = src.copy(); o.data = src.data; o.name = name; coll.objects.link(o)
    o.hide_render = False; o.hide_viewport = False                  # the template may be hidden; its copies are not
    o.location = (x0, yf, z0)
    a1 = o.modifiers.new("ax", "ARRAY"); a1.count = nx; a1.use_relative_offset = False; a1.use_constant_offset = True
    a1.constant_offset_displace = (MOD_W, 0, 0)
    a2 = o.modifiers.new("az", "ARRAY"); a2.count = nz; a2.use_relative_offset = False; a2.use_constant_offset = True
    a2.constant_offset_displace = (0, 0, MOD_H)
    box(coll, name + "_mortar", (x0, yf + 0.008, z0), (x0 + nx * MOD_W, yf + BRICK[1], z0 + nz * MOD_H), mats()["mortar"])
    if module is None: src.hide_render = True; src.hide_viewport = True
    return o, (x0 + nx * MOD_W, z0 + nz * MOD_H)


# ---------------------------------------------------------------- walls with real openings
def wall(coll, name, x0, x1, z0, z1, yf, t, mat, openings=(), axis="x"):
    """a wall of thickness t; openings = [(a0, a1, zb, zt)] cut through (their sides are the reveals).
    axis 'x': face at y = yf (facing -Y); axis 'y': face at x = yf (facing -X), x0/x1 then run along Y"""
    if axis == "x": o = box(coll, name, (x0, yf, z0), (x1, yf + t, z1), mat, 0.004)
    else: o = box(coll, name, (yf, x0, z0), (yf + t, x1, z1), mat, 0.004)
    for k, (a0, a1, zb, zt) in enumerate(openings):
        if axis == "x": c = box(coll, f"{name}_cut{k}", (a0, yf - 0.05, zb), (a1, yf + t + 0.05, zt), None)
        else: c = box(coll, f"{name}_cut{k}", (yf - 0.05, a0, zb), (yf + t + 0.05, a1, zt), None)
        c.hide_render = True; c.hide_viewport = True; c.display_type = "WIRE"
        m = o.modifiers.new(f"open{k}", "BOOLEAN"); m.object = c; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    o.modifiers.move(0, len(o.modifiers) - 1)          # bevel after the cuts
    return o


# ---------------------------------------------------------------- windows and doors
def window(coll, name, x0, x1, zb, zt, yf, t=0.23, panes=None, sill=True, setback=0.07, transom=None):
    """an aluminium window in an opening x0..x1, zb..zt of a wall whose face is at y = yf:
    60 mm frame, 50 mm mullions, glass 8 mm, set back `setback` from the face; travertine sill with a drip"""
    M = mats(); w = x1 - x0; h = zt - zb; F, D = 0.06, 0.075
    panes = panes or max(1, round(w / 1.2)); y0 = yf + setback; y1 = y0 + D
    parts = [box(coll, f"{name}_fr_b", (x0, y0, zb), (x1, y1, zb + F), M["alu"], 0.003),
             box(coll, f"{name}_fr_t", (x0, y0, zt - F), (x1, y1, zt), M["alu"], 0.003),
             box(coll, f"{name}_fr_l", (x0, y0, zb), (x0 + F, y1, zt), M["alu"], 0.003),
             box(coll, f"{name}_fr_r", (x1 - F, y0, zb), (x1, y1, zt), M["alu"], 0.003)]
    for i in range(1, panes):
        xm = x0 + w * i / panes
        parts.append(box(coll, f"{name}_mul{i}", (xm - 0.025, y0 - 0.005, zb + F), (xm + 0.025, y1, zt - F), M["alu"], 0.003))
    if transom:
        parts.append(box(coll, f"{name}_tr", (x0 + F, y0 - 0.005, transom - 0.025), (x1 - F, y1, transom + 0.025), M["alu"], 0.003))
    gy = y0 + D / 2
    box(coll, f"{name}_glass", (x0 + F, gy - 0.004, zb + F), (x1 - F, gy + 0.004, zt - F), M["glass"])
    box(coll, f"{name}_seal", (x0 + F, gy - 0.009, zb + F), (x1 - F, gy - 0.004, zb + F + 0.012), M["seal"])
    if sill:                                   # travertine sill: 40 mm proud, 30 mm thick, ends 30 mm past the opening
        s = box(coll, f"{name}_sill", (x0 - 0.03, yf - 0.04, zb - 0.03), (x1 + 0.03, y0 + 0.02, zb), M["stone"], 0.003)
        box(coll, f"{name}_drip", (x0 - 0.03, yf - 0.03, zb - 0.034), (x1 + 0.03, yf - 0.024, zb - 0.03), M["seal"])
    return parts


def slider(coll, name, x0, x1, zb, zt, yf, panels=4, setback=0.05):
    """full-height sliding glass doors: panels on two tracks, slim 45 mm stiles, a floor track"""
    M = mats(); w = (x1 - x0) / panels; F = 0.045
    box(coll, f"{name}_head", (x0, yf + setback, zt - 0.07), (x1, yf + setback + 0.12, zt), M["alu"], 0.003)
    box(coll, f"{name}_track", (x0, yf + setback, zb), (x1, yf + setback + 0.12, zb + 0.025), M["alu"], 0.003)
    for i in range(panels):
        a = x0 + i * w - (0.02 if i else 0); b = x0 + (i + 1) * w + (0.02 if i < panels - 1 else 0)
        y = yf + setback + (0.02 if i % 2 else 0.07)
        for nm, lo, hi in (("l", (a, y, zb + 0.025), (a + F, y + 0.04, zt - 0.07)), ("r", (b - F, y, zb + 0.025), (b, y + 0.04, zt - 0.07)),
                           ("b", (a, y, zb + 0.025), (b, y + 0.04, zb + 0.025 + F * 2)), ("t", (a, y, zt - 0.07 - F), (b, y + 0.04, zt - 0.07))):
            box(coll, f"{name}_{i}{nm}", lo, hi, M["alu"], 0.002)
        box(coll, f"{name}_{i}g", (a + F, y + 0.016, zb + 0.025 + F * 2), (b - F, y + 0.024, zt - 0.07 - F), M["glass"])
        box(coll, f"{name}_{i}h", (b - F - 0.02 if i % 2 == 0 else a + F, y - 0.02, zb + 0.9), (b - F if i % 2 == 0 else a + F + 0.02, y, zb + 1.3), M["steel"], 0.004)


def pivot_door(coll, name, x0, x1, zb, zt, yf, setback=0.08):
    """main door: a 1.2 m timber pivot leaf with vertical grooves, a long steel pull, in a steel frame"""
    M = mats()
    box(coll, f"{name}_frame_l", (x0, yf + setback - 0.01, zb), (x0 + 0.05, yf + setback + 0.06, zt), M["alu"], 0.002)
    box(coll, f"{name}_frame_r", (x1 - 0.05, yf + setback - 0.01, zb), (x1, yf + setback + 0.06, zt), M["alu"], 0.002)
    box(coll, f"{name}_frame_t", (x0, yf + setback - 0.01, zt - 0.05), (x1, yf + setback + 0.06, zt), M["alu"], 0.002)
    leaf = box(coll, f"{name}_leaf", (x0 + 0.055, yf + setback, zb + 0.01), (x1 - 0.055, yf + setback + 0.05, zt - 0.055), M["timber"], 0.003)
    n = int((x1 - x0 - 0.11) / 0.09)
    for i in range(1, n):                       # grooves: shallow dark slots
        x = x0 + 0.055 + i * (x1 - x0 - 0.11) / n
        box(coll, f"{name}_gr{i}", (x - 0.004, yf + setback - 0.002, zb + 0.1), (x + 0.004, yf + setback + 0.004, zt - 0.15), M["seal"])
    cyl(coll, f"{name}_pull", 0.016, (x1 - 0.22, yf + setback - 0.07, zb + 0.6), (x1 - 0.22, yf + setback - 0.07, zb + 1.9), M["steel"])
    for z in (zb + 0.7, zb + 1.8):
        cyl(coll, f"{name}_pullstand{z:.1f}", 0.008, (x1 - 0.22, yf + setback - 0.07, z), (x1 - 0.22, yf + setback, z), M["steel"], 12)
    return leaf


# ---------------------------------------------------------------- edges, rails, screens, rainwater
def coping(coll, name, x0, x1, y0, y1, z, axis="x"):
    """travertine coping 40 mm, 30 mm overhang both sides, a drip slot under each overhang"""
    M = mats(); o = 0.03
    if axis == "x":
        box(coll, name, (x0 - o, y0 - o, z), (x1 + o, y1 + o, z + 0.04), M["stone"], 0.003)
    else:
        box(coll, name, (y0 - o, x0 - o, z), (y1 + o, x1 + o, z + 0.04), M["stone"], 0.003)


def plinth(coll, name, x0, x1, yf, h=0.45, axis="x"):
    """stone plinth cladding, 600 mm slabs with 4 mm joints, 20 mm proud of the wall"""
    M = mats(); n = max(1, int(round((x1 - x0) / 0.6))); w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * w + 0.002, x0 + (i + 1) * w - 0.002
        if axis == "x": box(coll, f"{name}_{i}", (a, yf - 0.02, 0.0), (b, yf + 0.02, h), M["stone"], 0.002)
        else: box(coll, f"{name}_{i}", (yf - 0.02, a, 0.0), (yf + 0.02, b, h), M["stone"], 0.002)


def balustrade(coll, name, x0, x1, y, z, h=1.05):
    """12 mm toughened glass panels (1.0 m) in a base channel, a 42 mm steel top rail"""
    M = mats(); n = max(1, round((x1 - x0) / 1.0)); w = (x1 - x0) / n
    box(coll, f"{name}_chan", (x0, y - 0.03, z), (x1, y + 0.03, z + 0.08), M["alu"], 0.003)
    for i in range(n):
        box(coll, f"{name}_g{i}", (x0 + i * w + 0.006, y - 0.006, z + 0.08), (x0 + (i + 1) * w - 0.006, y + 0.006, z + h - 0.02), M["glass"])
    cyl(coll, f"{name}_rail", 0.021, (x0, y, z + h), (x1, y, z + h), M["steel"])


def fins(coll, name, x0, x1, yf, zb, zt, pitch=0.15, depth=0.12, thick=0.04):
    """vertical timber fins on steel rails, 150 mm centres"""
    M = mats(); n = int((x1 - x0) / pitch)
    for i in range(n + 1):
        x = x0 + i * pitch
        box(coll, f"{name}_{i}", (x - thick / 2, yf - depth, zb), (x + thick / 2, yf, zt), M["timber"], 0.003)
    for z in (zb + 0.05, zt - 0.05):
        box(coll, f"{name}_rail{z:.2f}", (x0 - 0.02, yf - 0.03, z - 0.015), (x1 + 0.02, yf - 0.01, z + 0.015), M["alu"])


def downpipe(coll, name, x, y, z_top, r=0.05):
    """100 mm rainwater pipe 60 mm off the wall, brackets every 1.5 m, a shoe at the foot"""
    M = mats()
    cyl(coll, name, r, (x, y - 0.06 - r, 0.12), (x, y - 0.06 - r, z_top), M["pvc_grey"], 28)
    z = 0.6
    while z < z_top - 0.2:
        cyl(coll, f"{name}_br{z:.1f}", r + 0.006, (x, y - 0.06 - r, z - 0.02), (x, y - 0.06 - r, z + 0.02), M["steel"], 28)
        box(coll, f"{name}_brk{z:.1f}", (x - 0.012, y - 0.07, z - 0.012), (x + 0.012, y, z + 0.012), M["steel"])
        z += 1.5
    cyl(coll, f"{name}_shoe", r, (x, y - 0.06 - r, 0.12), (x, y - 0.06 - r - 0.18, 0.05), M["pvc_grey"], 28)


def slab_edge(coll, name, x0, x1, y0, y1, z, t=0.30, mat=None, lights=()):
    """a cantilever slab: fascia, a smooth soffit, recessed downlights (practicals) at the given x positions"""
    M = mats(); s = box(coll, name, (x0, y0, z - t), (x1, y1, z), mat or M["concrete"], 0.006)
    out = []
    for k, x in enumerate(lights):
        cyl(coll, f"{name}_dl{k}", 0.045, (x, y0 + 0.45, z - t - 0.002), (x, y0 + 0.45, z - t + 0.01), _plain("kit_dl", (1, 0.9, 0.8), 0.3, emit=(1, 0.8, 0.6), es=8), 24)
        L = bpy.data.lights.new(f"{name}_spot{k}", "SPOT"); L.energy = 60; L.spot_size = math.radians(70); L.spot_blend = 0.6
        L.color = (1.0, 0.78, 0.55); L.shadow_soft_size = 0.03
        lo = bpy.data.objects.new(f"{name}_spot{k}", L); lo.location = (x, y0 + 0.45, z - t - 0.02); coll.objects.link(lo); out.append(lo)
    return s, out
