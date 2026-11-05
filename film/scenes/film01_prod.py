"""Film 01 production set: one Mumbai 4BHK (~2,200 sq ft), the same flat for VRF + geysers and for AVITOR, plus a
commercial roof. Built to real consultant layouts (docs/reference/hvac_layouts): one-way cassettes in the bedrooms, a
ducted unit in the corridor ceiling with a slot grille to the living room, the pipe bundle in the corridor ceiling on
trapeze hangers, a drain from every indoor unit, the machine and its tank on the service ledge outside the kitchen.
Every pipe is routed port to port and checked (film/lib/mep.py) before anything renders.

Use as a module:  build(variant)  ->  setup_shot(name)  ->  render(frame, out_prefix)
  variant: vrf | avitor | commercial
Metres. Flat x 0..17, y 0..12 (sea side y = 0), floor z = 0, slab soffit 3.20. Ledge x 17..18.5, y 9.2..12.2.
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import bpy
import bmesh
from mathutils import Vector

import avitor
import kit
import mep

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
LOGO = os.path.join(REPO, "materials", "08_brand", "logos_black", "AVITOR-wordmark-R-black.svg")
A = os.environ.get("ASSETS", "")
FPS = 30
SS, CUT = 3.20, 2.40            # slab soffit; walls split here so plan views can cut them
FC, CC, BC, KC = 2.85, 2.60, 2.60, 2.75     # false ceilings: rooms, corridor, bathrooms, kitchen
T = 0.15
DOOR_H = 2.10
G = {}                          # collections and state


# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.5, metal=0.0, emit=None, estr=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def noisy(name, c0, c1, scale=4.0, rough=0.6, stretch=(1, 1, 1)):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (*c0, 1)
    rp.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def glass(name="glass", tint=(0.86, 0.93, 0.95), frosted=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = kit.glass_material(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint, 1)
    if frosted:
        b.inputs["Roughness"].default_value = 0.35
    return m


def tile_mat():
    """Large-format warm-white porcelain wall tile, 60 x 120 cm, thin grout lines."""
    m = bpy.data.materials.get("tile_wall")
    if m:
        return m
    m = bpy.data.materials.new("tile_wall")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeUVMap")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Color1"].default_value = (0.20, 0.19, 0.18, 1)        # dark stone porcelain
    br.inputs["Color2"].default_value = (0.23, 0.22, 0.21, 1)
    br.inputs["Mortar"].default_value = (0.40, 0.39, 0.37, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Brick Width"].default_value = 0.6
    br.inputs["Row Height"].default_value = 1.2
    nt.links.new(uv.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.12
    rr = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(br.outputs["Fac"], rr.inputs["Value"])
    rr.inputs["To Min"].default_value = 0.12
    rr.inputs["To Max"].default_value = 0.6
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def materials():
    M = dict(
        wall=noisy("wall", (0.64, 0.60, 0.55), (0.69, 0.65, 0.60), 3.0, 0.85),        # warm greige, not white
        ceiling=mat("ceiling", (0.74, 0.72, 0.69), 0.9),
        slab=noisy("slab", (0.50, 0.50, 0.48), (0.60, 0.60, 0.58), 5.0, 0.9),
        tower=noisy("tower", (0.50, 0.47, 0.43), (0.58, 0.55, 0.50), 2.0, 0.75),
        tile_wall=tile_mat(),
        charcoal=mat("charcoal", (0.07, 0.075, 0.08), 0.5),
        tint=mat("tinted_glass", (0.04, 0.09, 0.11), 0.05, 0.3),
        green=noisy("greenery", (0.05, 0.16, 0.04), (0.14, 0.28, 0.07), 9.0, 0.8),
        olive=mat("olive_cabinet", (0.20, 0.24, 0.13), 0.45),
        walnut=noisy("walnut", (0.16, 0.10, 0.06), (0.26, 0.17, 0.10), 3.0, 0.4, (1.0, 10.0, 1.0)),
        linen=mat("linen", (0.86, 0.84, 0.80), 0.95),
        stone=mat("counter", (0.88, 0.87, 0.84), 0.2),
        porcelain=mat("porcelain", (0.93, 0.93, 0.92), 0.12),
        chrome=mat("chrome", (0.85, 0.85, 0.85), 0.08, 1.0),
        dark=mat("frame", (0.03, 0.03, 0.035), 0.4, 0.6),
        glass=glass(),
        frost=glass("frosted_glass", (0.92, 0.94, 0.95), frosted=True),
        unit_white=mat("indoor_unit", (0.93, 0.93, 0.91), 0.35),
        unit_body=mat("unit_body", (0.62, 0.63, 0.63), 0.45, 0.6),
        slot=mat("slot_dark", (0.02, 0.02, 0.022), 0.6),
        alu=mat("alu_grille", (0.80, 0.80, 0.79), 0.3, 0.9),
        concrete=noisy("ledge_concrete", (0.50, 0.50, 0.48), (0.62, 0.61, 0.58), 8.0, 0.9),
        odu=mat("vrf_cabinet", (0.80, 0.79, 0.74), 0.45),
        curtain=mat("curtain", (0.80, 0.74, 0.64), 0.95),
        socket=mat("socket", (0.95, 0.95, 0.94), 0.3),
        lit=mat("window_lit", (0.9, 0.7, 0.45), 0.5, emit=(1.0, 0.72, 0.42), estr=3.0),
        heater=mat("geyser_element", (0.9, 0.9, 0.9), 0.3),
        accent_teal=mat("accent_teal", (0.04, 0.19, 0.20), 0.8),
        accent_sage=mat("accent_sage", (0.36, 0.44, 0.34), 0.85),
        accent_terra=mat("accent_terracotta", (0.55, 0.24, 0.14), 0.85),
        accent_blue=mat("accent_blue", (0.24, 0.33, 0.44), 0.85),
        accent_ochre=mat("accent_ochre", (0.62, 0.44, 0.17), 0.85),
        tile_green=mat("bath_green_tile", (0.03, 0.17, 0.12), 0.15),
        throw_navy=mat("throw_navy", (0.04, 0.07, 0.16), 0.9),
        throw_rust=mat("throw_rust", (0.45, 0.14, 0.06), 0.9),
        throw_sage=mat("throw_sage", (0.30, 0.38, 0.28), 0.9),
        fabric=mat("fabric_dark", (0.03, 0.17, 0.17), 0.8),
        roof=noisy("roof_tile", (0.55, 0.53, 0.50), (0.63, 0.61, 0.58), 3.0, 0.85),
    )
    def tex(name, fallback, tile):
        blend = os.path.join(A, "tex", name, f"{name}_1k.blend")
        return (kit.material_from(blend) if A and os.path.exists(blend) else fallback), tile
    M["marble"], _ = tex("marble_01", M["stone"], 1.6)
    M["parquet"], _ = tex("herringbone_parquet", M["walnut"], 1.2)
    M["tiles"], _ = tex("large_floor_tiles_02", M["stone"], 1.2)
    M["rug"], _ = tex("fabric_pattern_07", M["fabric"], 2.0)
    return M


# ---------------------------------------------------------------- primitives
def coll(name):
    if name in G:
        return G[name]
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    G[name] = c
    return c


def box(name, mn, mx, m, c=None, uv_tile=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(tuple(mn[i] + (v.co[i] + 0.5) * (mx[i] - mn[i]) for i in range(3)))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    (c or coll("set")).objects.link(ob)
    ob.data.materials.append(m)
    if uv_tile:
        kit.world_uv(ob, uv_tile)
    return ob


def cyl(name, r, depth, loc, m, axis="z", verts=32, c=None):
    rot = {"z": (0, 0, 0), "x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = True
    for cc in list(ob.users_collection):
        cc.objects.unlink(ob)
    (c or coll("set")).objects.link(ob)
    return ob


def asset(aid, loc, rot_deg=0.0, scale=1.0):
    blend = os.path.join(A, "models", aid, f"{aid}_1k.blend")
    if not (A and os.path.exists(blend)):
        return None
    return kit.append_asset(blend, coll("set"), location=loc, rot_z=math.radians(rot_deg), scale=scale, name=aid)


def wall(x0, y0, x1, y1, gaps=(), m=None, top=SS):
    """Wall from floor to slab, split at CUT (the upper part hides in plan views); door gaps get a lintel."""
    M = G["M"]
    m = m or M["wall"]
    horiz = abs(y1 - y0) < 1e-6
    a, b = (x0, x1) if horiz else (y0, y1)
    pieces, s = [], a
    for g0, g1 in sorted(gaps) + [(b, b)]:
        if g0 > s:
            pieces.append((s, g0, 0.0))
        if g1 > g0:
            pieces.append((g0, g1, DOOR_H))
        s = g1
    for (s0, s1, z0) in pieces:
        for (za, zb, cn) in ((z0, CUT, "set"), (CUT, top, "upper")):
            if zb <= za:
                continue
            if horiz:
                mn, mx = (s0, y0 - T / 2, za), (s1, y0 + T / 2, zb)
            else:
                mn, mx = (x0 - T / 2, s0, za), (x0 + T / 2, s1, zb)
            box("wall", mn, mx, m, coll(cn))
        if horiz:
            mep.WALLS.append((Vector((s0, y0 - T / 2, z0)), Vector((s1, y0 + T / 2, top))))
        else:
            mep.WALLS.append((Vector((x0 - T / 2, s0, z0)), Vector((x0 + T / 2, s1, top))))


def ceiling(name, x0, y0, x1, y1, z, holes=()):
    """False-ceiling board at z with rectangular holes (cassette panels, grilles, trap doors)."""
    M = G["M"]
    x0, y0, x1, y1 = x0 + T / 2, y0 + T / 2, x1 - T / 2, y1 - T / 2
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[2] for h in holes]})
    ys = sorted({y0, y1, *[h[1] for h in holes], *[h[3] for h in holes]})
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(h[0] <= cx <= h[2] and h[1] <= cy <= h[3] for h in holes):
                continue
            box(name, (xs[i], ys[j], z), (xs[i + 1], ys[j + 1], z + 0.012), M["ceiling"], coll("ceilings"))
    mep.solid(name, (x0, y0, z - 0.004), (x1, y1, z + 0.012))


# ---------------------------------------------------------------- the flat
ROOMS = {   # name: (x0, y0, x1, y1, ceiling z)
    "living": (0.0, 0.0, 8.0, 5.0, FC), "living_bh": (0.0, 5.0, 8.0, 5.5, CC), "master": (8.0, 0.0, 13.5, 5.5, FC), "mbath": (13.5, 0.0, 17.0, 3.0, BC),
    "dress": (13.5, 3.0, 17.0, 5.5, FC), "corridor": (0.0, 5.5, 17.0, 6.8, CC), "bed2": (0.0, 6.8, 4.0, 12.0, FC),
    "bath2": (4.0, 6.8, 6.2, 9.2, BC), "duct": (4.0, 9.2, 6.2, 9.6, BC), "bath3": (4.0, 9.6, 6.2, 12.0, BC),
    "bed3": (6.2, 6.8, 10.2, 12.0, FC), "bed4": (10.2, 6.8, 13.6, 10.0, FC), "bath4": (10.2, 10.0, 12.2, 12.0, BC),
    "robe": (12.2, 10.0, 13.6, 12.0, FC), "kitchen": (13.6, 6.8, 17.0, 12.0, KC),
}
BATHS = {"mbath": dict(drop=(16.20, 3.0), shower=(15.85, 1.85, 17.0, 3.0), wall="y1"),
         "bath2": dict(drop=(6.2, 8.60), shower=(5.2, 8.0, 6.2, 9.2), wall="x1"),
         "bath3": dict(drop=(6.2, 11.40), shower=(5.2, 10.8, 6.2, 12.0), wall="x1"),
         "bath4": dict(drop=(12.2, 11.50), shower=(11.2, 10.9, 12.2, 12.0), wall="x1")}
# indoor units. cassette: centre, size (small 1.054 x 0.425 x 0.169 body / 1.18 x 0.465 panel; big 1.60 x 0.60 x 0.235 /
# 1.78 x 0.66), which end carries the connections (+1 = east end, -1 = west end).
CASS = {"master": dict(c=(10.75, 4.55), big=True, end=+1, room="master"),
        "bed2": dict(c=(2.00, 7.55), big=False, end=+1, room="bed2"),
        "bed3": dict(c=(8.20, 7.55), big=False, end=-1, room="bed3"),
        "bed4": dict(c=(11.60, 7.55), big=False, end=-1, room="bed4")}
FCU = dict(x0=3.0, x1=4.10, y0=5.78, y1=6.51, z0=2.62, z1=2.87)       # ducted unit in the corridor ceiling (living)
LANES = {"hot_R": 5.97, "hot_S": 6.09, "cold_S": 6.21, "cold_R": 6.33}  # corridor bundle, z = ZB
ZB, ZX = 2.98, 3.12            # bundle centre line; crossover level for branches


def build_flat():
    M = G["M"]
    box("slab_floor", (-0.3, -2.2, -0.30), (18.6, 12.3, 0.0), M["charcoal"])
    box("floor_marble", (0, 0, 0.0), (17, 12, 0.02), M["marble"], uv_tile=1.6)
    for name in ("master", "bed2", "bed3", "bed4", "robe"):
        x0, y0, x1, y1, _ = ROOMS[name]
        box(f"floor_{name}", (x0, y0, 0.0), (x1, y1, 0.026), M["parquet"], uv_tile=1.2)
    for name in ("mbath", "bath2", "bath3", "bath4"):
        x0, y0, x1, y1, _ = ROOMS[name]
        box(f"floor_{name}", (x0, y0, 0.0), (x1, y1, 0.032), M["tiles"], uv_tile=1.2)
    box("slab_roof", (-0.3, -0.3, SS), (17.15, 12.3, SS + 0.2), M["slab"], coll("slab"))
    box("slab_roof_ledge", (17.15, 9.0, SS + 0.0), (18.6, 12.4, SS + 0.25), M["concrete"], coll("slab"))
    # exterior: glass to the sea (y = 0) for living and master, windows at the back
    wall(0, 0, 17, 0, gaps=[(0.3, 7.7), (8.4, 13.1)])
    for (a, b) in ((0.3, 7.7), (8.4, 13.1)):
        for (za, zb, cn) in ((0.02, CUT, "set"), (CUT, FC - 0.05, "upper")):
            box("front_glass", (a, -0.03, za), (b, 0.03, zb), M["glass"], coll(cn))
            for x in [a + i * (b - a) / 4 for i in range(5)]:
                box("mullion", (x - 0.03, -0.05, za), (x + 0.03, 0.05, zb), M["dark"], coll(cn))
        box("spandrel", (a, -0.075, FC - 0.05), (b, 0.075, SS), M["wall"], coll("upper"))
    box("balcony", (0.0, -2.0, -0.25), (8.0, 0.0, -0.02), M["slab"])
    kit.glass_railing(coll("set"), (0.0, -1.98, 0.0), (8.0, -1.98, 0.0), M["slab"], M["dark"])
    wall(0, 12, 17, 12, gaps=[(1.0, 3.2), (7.0, 9.4), (12.6, 13.4)])
    for (a, b) in ((1.0, 3.2), (7.0, 9.4), (12.6, 13.4)):
        box("back_sill", (a, 11.93, 0), (b, 12.07, 0.8), M["wall"])
        box("back_glass", (a, 11.97, 0.8), (b, 12.03, CUT), M["glass"])
        box("back_lintel", (a, 11.93, CUT), (b, 12.07, SS), M["wall"], coll("upper"))
    wall(0, 0, 0, 12, gaps=[])
    box("mbath_window", (16.0, -0.03, 1.6), (16.8, 0.03, 2.2), M["frost"])
    wall(17, 0, 17, 12, gaps=[(10.6, 11.5)])
    # interior walls
    wall(0, 5.5, 0.8, 5.5)
    wall(7.6, 5.5, 13.5, 5.5, gaps=[(9.0, 10.0)])
    wall(13.5, 5.5, 17, 5.5, gaps=[(14.0, 15.0)])
    wall(0, 6.8, 17, 6.8, gaps=[(2.6, 3.5), (4.6, 5.4), (7.0, 7.9), (11.0, 11.9), (14.2, 15.6)])
    wall(8.0, 0, 8.0, 5.5)
    wall(13.5, 0, 13.5, 5.5, gaps=[(3.6, 4.5)])
    wall(13.5, 3.0, 17, 3.0, gaps=[(14.2, 15.0)])
    wall(4.0, 6.8, 4.0, 12.0, gaps=[(9.75, 10.5)])
    wall(6.2, 6.8, 6.2, 12.0)
    wall(4.0, 9.2, 6.2, 9.2)
    wall(4.0, 9.6, 6.2, 9.6)
    wall(10.2, 6.8, 10.2, 12.0)
    wall(10.2, 10.0, 13.6, 10.0, gaps=[(10.5, 11.3), (12.4, 13.2)])
    wall(12.2, 10.0, 12.2, 12.0)
    wall(13.6, 6.8, 13.6, 12.0, gaps=[(7.2, 8.2)])
    # accent walls and finishes
    box("accent", (0.08, 0.2, 0.03), (0.10, 4.9, FC), M["accent_teal"])
    box("accent", (13.40, 0.1, 0.03), (13.42, 3.5, FC), M["accent_sage"])
    box("accent", (0.08, 6.9, 0.03), (0.10, 11.9, FC), M["accent_terra"])
    box("accent", (6.28, 6.9, 0.03), (6.30, 11.9, FC), M["accent_blue"])
    box("accent", (10.3, 9.90, 0.03), (13.5, 9.92, FC), M["accent_ochre"])
    for k, b in BATHS.items():
        s = b["shower"]
        if b["wall"] == "y1":
            box(f"{k}_tile", (s[0], s[3] - 0.105, 0.03), (s[2] - 0.09, s[3] - 0.091, BC - 0.01), M["tile_green"])
        elif b["wall"] == "x0":
            box(f"{k}_tile", (s[0] + 0.091, s[1], 0.03), (s[0] + 0.105, s[3] - 0.09, BC - 0.01), M["tile_green"])
        else:
            box(f"{k}_tile", (s[2] - 0.105, s[1], 0.03), (s[2] - 0.091, s[3] - 0.09, BC - 0.01), M["tile_green"])
    furnish()
    build_ceilings()
    build_indoor_units()


def furnish():
    M = G["M"]
    box("rug", (1.2, 1.0, 0.02), (4.8, 4.0, 0.034), M["rug"], uv_tile=2.0)
    if not asset("sofa_02", (3.0, 4.55, 0.02), 0):
        box("sofa_seat", (1.2, 3.9, 0.0), (4.8, 4.8, 0.45), M["fabric"])
    asset("modern_arm_chair_01", (1.35, 1.5, 0.02), 150)
    asset("modern_arm_chair_01", (4.65, 1.5, 0.02), 210)
    asset("modern_coffee_table_01", (3.0, 2.8, 0.03), 0)
    if not asset("dining_table", (6.5, 2.7, 0.02), 90):
        box("dining", (5.6, 1.6, 0.72), (7.4, 3.8, 0.76), M["walnut"])
    for (x, y, r) in ((5.65, 2.2, 90), (5.65, 3.2, 90), (7.35, 2.2, -90), (7.35, 3.2, -90)):
        asset("dining_chair_02", (x, y, 0.02), r)
    for (x, y, aid) in ((0.55, 0.55, "potted_plant_02"), (7.45, 4.95, "potted_plant_04"), (12.95, 0.55, "potted_plant_02"),
                        (0.55, 7.35, "potted_plant_04"), (9.65, 11.45, "potted_plant_02"), (16.5, 5.0, "potted_plant_04")):
        asset(aid, (x, y, 0.02), (x * 37) % 360)
    for (mn, mx) in (((0.3, 0.06, 0.02), (0.75, 0.16, FC - 0.02)), ((7.25, 0.06, 0.02), (7.7, 0.16, FC - 0.02)),
                     ((8.4, 0.06, 0.02), (8.85, 0.16, FC - 0.02)), ((12.65, 0.06, 0.02), (13.1, 0.16, FC - 0.02))):
        box("curtain", mn, mx, M["curtain"])
    for name, (x0, y0, x1, y1), head, throw in (("master", (11.2, 0.9, 13.3, 3.1), "x1", "throw_navy"),
                                                ("bed2", (0.6, 9.0, 2.6, 11.8), "y1", "throw_rust"),
                                                ("bed3", (7.2, 9.3, 9.2, 11.8), "y1", "throw_sage"),
                                                ("bed4", (10.9, 7.9, 12.7, 9.85), "y1", "throw_navy")):
        box(f"{name}_frame", (x0, y0, 0.0), (x1, y1, 0.32), M["walnut"])
        box(f"{name}_mattress", (x0 + 0.04, y0 + 0.04, 0.32), (x1 - 0.04, y1 - 0.04, 0.55), M["linen"])
        if head == "x1":
            box(f"{name}_head", (x1 - 0.1, y0 - 0.1, 0.0), (x1, y1 + 0.1, 1.15), M["walnut"])
            box(f"{name}_throw", (x0 + 0.02, y0 + 0.02, 0.55), (x0 + 0.75, y1 - 0.02, 0.6), M[throw])
            for yy in (y0 + 0.55, y1 - 0.55):
                box(f"{name}_pillow", (x1 - 0.5, yy - 0.32, 0.55), (x1 - 0.15, yy + 0.32, 0.68), M["linen"])
            asset("side_table_01", (x1 - 0.3, y0 - 0.45, 0.02), 0)
        else:
            box(f"{name}_head", (x0 - 0.1, y1 - 0.1, 0.0), (x1 + 0.1, y1, 1.15), M["walnut"])
            box(f"{name}_throw", (x0 + 0.02, y0 + 0.02, 0.55), (x1 - 0.02, y0 + 0.75, 0.6), M[throw])
            for xx in (x0 + 0.5, x1 - 0.5):
                box(f"{name}_pillow", (xx - 0.32, y1 - 0.5, 0.55), (xx + 0.32, y1 - 0.15, 0.68), M["linen"])
            asset("side_table_01", (x1 + 0.4, y1 - 0.35, 0.02), 0)
    for (mn, mx) in (((16.35, 6.95, 0.0), (16.95, 10.4, 0.86)), ((13.75, 11.3, 0.0), (16.35, 11.9, 0.86)),
                     ((14.4, 7.9, 0.0), (15.6, 9.1, 0.86))):
        box("cabinet", mn, mx, M["olive"])
        box("worktop", (mn[0] - 0.02, mn[1] - 0.02, 0.86), (mx[0] + 0.02, mx[1] + 0.02, 0.9), M["stone"])
    box("sink", (16.45, 9.1, 0.86), (16.85, 9.7, 0.91), M["chrome"])
    # bedroom 3 (seen up close): wardrobe on the corridor wall, art on the accent wall, a bedside lamp
    box("wardrobe", (8.05, 6.88, 0.0), (10.08, 7.45, 2.40), M["walnut"])
    for x in (8.55, 9.06, 9.57):
        box("wardrobe_seam", (x - 0.003, 7.451, 0.05), (x + 0.003, 7.456, 2.35), M["dark"])
    box("art", (6.30, 8.7, 1.25), (6.33, 10.3, 2.05), noisy("art_canvas", (0.62, 0.30, 0.14), (0.86, 0.70, 0.45), 1.6, 0.8))
    box("art_frame", (6.295, 8.66, 1.21), (6.315, 10.34, 2.09), M["dark"])
    box("curtain", (7.0, 11.82, 0.02), (7.45, 11.92, FC - 0.02), M["curtain"])
    box("curtain", (8.95, 11.82, 0.02), (9.4, 11.92, FC - 0.02), M["curtain"])
    cyl("lamp_base", 0.06, 0.30, (9.6, 11.45, 0.70), M["chrome"], verts=24)
    cyl("lamp_shade", 0.15, 0.22, (9.6, 11.45, 0.95), mat("lamp_shade", (0.95, 0.88, 0.75), 0.8,
        emit=(1.0, 0.78, 0.5), estr=4.0), verts=32)
    box("rug_bed3", (7.0, 8.3, 0.026), (9.6, 9.35, 0.034), M["rug"], uv_tile=2.0)
    box("upper_cabinets", (16.6, 6.95, 1.5), (16.95, 9.0, 2.3), M["olive"])
    asset("ceramic_vase_02", (15.0, 8.5, 0.9), 0)
    for k, b in BATHS.items():
        x0, y0, x1, y1, _ = ROOMS[k]
        i = T / 2 + 0.004
        for (mn, mx) in (((x0 + i, y1 - i - 0.012, 0.03), (x1 - i, y1 - i, BC)), ((x0 + i, y0 + i, 0.03), (x1 - i, y0 + i + 0.012, BC)),
                         ((x0 + i, y0 + i, 0.03), (x0 + i + 0.012, y1 - i, BC)), ((x1 - i - 0.012, y0 + i, 0.03), (x1 - i, y1 - i, BC))):
            box(f"{k}_wall_tile", mn, mx, M["tile_wall"], uv_tile=1.0)
        s = b["shower"]
        vy = y0 + 0.15 if k == "mbath" else y1 - 0.65
        box(f"{k}_vanity", (x0 + 0.15, vy, 0.0), (x0 + 1.0, vy + 0.5, 0.85), M["walnut"])
        box(f"{k}_basin", (x0 + 0.35, vy + 0.1, 0.85), (x0 + 0.8, vy + 0.4, 0.92), M["porcelain"])
        cyl(f"{k}_wc", 0.2, 0.42, ((x0 + x1) / 2 + 0.3, y0 + 0.45, 0.21), M["porcelain"])
        # shower glass on the open side, mixer and head on the wet wall under the hot-water drop
        dx, dy = b["drop"]
        if b["wall"] == "y1":
            box(f"{k}_glass", (s[0], s[1], 0.03), (s[0] + 0.012, s[3] - 0.1, 2.1), M["glass"])
            wet = Vector((dx, s[3] - 0.085, 0))
            out = Vector((0, -1, 0))
        elif b["wall"] == "x0":
            box(f"{k}_glass", (s[0] + 0.1, s[1], 0.03), (s[2], s[1] + 0.012, 2.1), M["glass"])
            wet = Vector((s[0] + 0.085, dy, 0))
            out = Vector((1, 0, 0))
        else:
            box(f"{k}_glass", (s[0], s[1], 0.03), (s[2] - 0.1, s[1] + 0.012, 2.1), M["glass"])
            wet = Vector((s[2] - 0.085, dy, 0))
            out = Vector((-1, 0, 0))
        G.setdefault("wet", {})[k] = (wet, out)
        mixer = wet + out * 0.03 + Vector((0, 0, 1.05))
        cyl(f"{k}_mixer", 0.035, 0.06, tuple(mixer), M["chrome"], axis="x" if abs(out.x) else "y", verts=24)
        arm0 = wet + Vector((0, 0, 2.05))
        arm1 = wet + out * 0.32 + Vector((0, 0, 2.05))
        mep._bar(coll("set"), arm0, arm1, 0.012, M["chrome"])
        cyl(f"{k}_head", 0.11, 0.015, tuple(arm1 - Vector((0, 0, 0.02))), M["chrome"], verts=40)
        mep._bar(coll("set"), wet + Vector((0, 0, 1.05)), wet + Vector((0, 0, 2.05)), 0.011, M["chrome"])


def build_ceilings():
    holes = {k: [] for k in ROOMS}
    for k, cs in CASS.items():
        (cx, cy), big = cs["c"], cs["big"]
        pw, pd = (1.73, 0.63) if big else (1.12, 0.44)
        holes[cs["room"]].append((cx - pw / 2, cy - pd / 2, cx + pw / 2, cy + pd / 2))
    holes["living_bh"].append((2.2, 5.18, 4.9, 5.34))              # slot grille from the ducted unit
    holes["corridor"] += [(1.75, 5.95, 2.65, 6.35), (10.65, 5.85, 11.25, 6.45), (14.25, 5.85, 14.85, 6.45),
                          (7.95, 5.85, 8.55, 6.45)]
    for k, (x0, y0, x1, y1, z) in ROOMS.items():
        ceiling(f"ceil_{k}", x0, y0, x1, y1, z, holes[k])
    M = G["M"]
    # slot grille: four dark slots in an aluminium frame
    box("bulkhead_face", (0.0, 4.994, CC), (8.0, 5.006, FC), M["ceiling"], coll("ceilings"))
    box("grille_frame", (2.2, 5.18, CC - 0.004), (4.9, 5.34, CC + 0.004), M["alu"], coll("ceilings"))
    for i in range(4):
        y = 5.20 + i * 0.035
        box("grille_slot", (2.24, y, CC - 0.006), (4.86, y + 0.02, CC - 0.003), mep.fx_material(M["slot"], "B"),
            coll("ceilings"))
    box("return_grille", (1.75, 5.95, CC - 0.004), (2.65, 6.35, CC + 0.004), M["alu"], coll("ceilings"))
    for (x0, x1) in ((10.65, 11.25), (14.25, 14.85), (7.95, 8.55)):   # open trap doors (light into the ceiling)
        box("trap_lid", (x0, 5.85, CC - 0.3), (x0 + 0.012, 6.45, CC), M["ceiling"], coll("ceilings"))
    G["trap_lights"] = [(10.95, 6.15), (14.55, 6.15), (8.25, 6.15)]


def build_indoor_units():
    """Cassettes and the ducted unit, each with named water/gas ports and a drain port."""
    M = G["M"]
    c = coll("units")
    for k, cs in CASS.items():
        (cx, cy), big, end = cs["c"], cs["big"], cs["end"]
        L, W, Hb = (1.60, 0.60, 0.235) if big else (1.054, 0.425, 0.169)
        pl, pw = (1.78, 0.66) if big else (1.18, 0.465)
        box(f"cass_body_{k}", (cx - L / 2, cy - W / 2, FC + 0.01), (cx + L / 2, cy + W / 2, FC + Hb), M["unit_body"], c)
        mep.solid(f"cass_{k}", (cx - L / 2, cy - W / 2, FC + 0.01), (cx + L / 2, cy + W / 2, FC + Hb))
        box(f"cass_panel_{k}", (cx - pl / 2, cy - pw / 2, FC - 0.025), (cx + pl / 2, cy + pw / 2, FC), M["unit_white"], c)
        # discharge slot along the long side facing into the room (away from the corridor)
        into = -1 if cy < 6.0 else 1
        ys = cy + into * (pw / 2 - 0.09)
        box(f"cass_slot_{k}", (cx - pl / 2 + 0.06, ys - 0.03, FC - 0.028), (cx + pl / 2 - 0.06, ys + 0.03, FC - 0.024),
            mep.fx_material(M["slot"], "B"), c)
        box(f"cass_intake_{k}", (cx - pl / 2 + 0.08, cy - into * 0.06 - 0.09, FC - 0.027),
            (cx + pl / 2 - 0.08, cy - into * 0.06 + 0.07, FC - 0.025), M["alu"], c)
        xe = cx + end * (L / 2 + 0.04)
        zp = FC + (0.12 if big else 0.10)
        for nm, dy, z in (("S", -0.05, zp), ("R", 0.07, zp), ("D", 0.17 if not big else 0.20, FC + Hb - 0.035)):
            p = Vector((xe, cy + dy, z))
            mep.port(f"{k}.{nm}", p, (end, 0, 0))
            cyl(f"cass_stub_{k}_{nm}", 0.012 if nm != "D" else 0.010, 0.05, tuple(p - Vector((end * 0.025, 0, 0))),
                M["chrome"] if nm != "D" else M["porcelain"], axis="x", verts=16, c=c)
    f = FCU
    box("fcu_body", (f["x0"], f["y0"], f["z0"]), (f["x1"], f["y1"], f["z1"]), M["unit_body"], c)
    mep.solid("fcu", (f["x0"], f["y0"], f["z0"]), (f["x1"], f["y1"], f["z1"]))
    box("fcu_plenum", (2.2, 5.12, CC + 0.014), (4.9, 5.78, f["z1"]), M["unit_body"], c)        # supply box to the grille
    mep.solid("fcu_plenum", (2.2, 5.12, CC + 0.014), (4.9, 5.78, f["z1"]))
    box("fcu_return", (1.75, 5.95, CC + 0.01), (f["x0"], 6.35, f["z1"] - 0.03), M["unit_body"], c)
    mep.solid("fcu_return", (1.75, 5.95, CC + 0.01), (f["x0"], 6.35, f["z1"] - 0.03))
    for nm, y, z in (("S", LANES["cold_S"], 2.76), ("R", LANES["cold_R"], 2.76), ("D", 6.45, 2.67)):
        p = Vector((f["x1"] + 0.04, y, z))
        mep.port(f"fcu.{nm}", p, (1, 0, 0))
        cyl(f"fcu_stub_{nm}", 0.012, 0.05, tuple(p - Vector((0.025, 0, 0))), M["chrome"], axis="x", verts=16, c=c)


# ---------------------------------------------------------------- the service ledge and the machines
LX0, LX1, LY0, LY1 = 17.0, 18.5, 9.2, 12.2
TANK_C, TANK_R, TANK_H = (17.88, 9.90), 0.27, 1.20


def build_ledge():
    M = G["M"]
    box("ledge_floor", (LX0, LY0, -0.30), (LX1, LY1, 0.12), M["concrete"])
    box("ledge_side_a", (LX0, LY0 - 0.2, -0.3), (LX1, LY0, SS + 0.25), M["tower"])
    box("ledge_side_b", (LX0, LY1, -0.3), (LX1, LY1 + 0.2, SS + 0.25), M["tower"])
    box("ledge_upstand", (LX1 - 0.15, LY0, 0.12), (LX1, LY1, 0.55), M["concrete"])
    mep.WALLS.append((Vector((LX0 - 0.2, LY0 - 0.2, -0.3)), Vector((LX1, LY0, SS))))
    mep.WALLS.append((Vector((LX0 - 0.2, LY1, -0.3)), Vector((LX1, LY1 + 0.2, SS))))
    mep.WALLS.append((Vector((LX0 - T / 2, LY0, -0.3)), Vector((LX0 + T / 2, LY1, SS))))


def build_tank(c, center, r=TANK_R, height=TANK_H, floor=0.12):
    """Hot-water tank on three legs; every nozzle is a named port with a pipe on it (no open stubs)."""
    M = avitor.materials()
    cx, cy = center
    legs = 0.12
    z0 = floor + legs
    body_h = height - legs - r * 0.35 * 2
    zc = z0 + r * 0.35 + body_h / 2
    cyl("TK_body", r, body_h, (cx, cy, zc), M["steel"], verts=96, c=c)
    for sgn in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=24, radius=r, location=(cx, cy, zc + sgn * body_h / 2))
        d = bpy.context.object
        d.scale = (1, 1, 0.35)
        bm = bmesh.new()
        bm.from_mesh(d.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * sgn < -1e-4], context="VERTS")
        bm.to_mesh(d.data)
        bm.free()
        d.data.materials.append(mep.fx_material(M["steel"], "G"))
        for p in d.data.polygons:
            p.use_smooth = True
        for cc in list(d.users_collection):
            cc.objects.unlink(d)
        c.objects.link(d)
    for ob in [o for o in c.objects if o.name.startswith("TK_body")]:
        ob.data.materials[0] = mep.fx_material(M["steel"], "G")
    cyl("TK_band", r + 0.003, 0.07, (cx, cy, z0 + r * 0.35 + body_h * 0.72), M["band"], verts=96, c=c)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        cyl("TK_leg", 0.02, legs + 0.06, (cx + r * 0.7 * math.cos(a), cy + r * 0.7 * math.sin(a), floor + (legs + 0.06) / 2),
            M["galv"], verts=16, c=c)
    mep.solid("tank", (cx - r, cy - r, z0), (cx + r, cy + r, zc + body_h / 2 + r * 0.35))
    top = zc + body_h / 2 + r * 0.35
    return top


def nozzle(name, p, d, r=0.024, c=None):
    """A short threaded nozzle on a tank/unit, ending at port `name`."""
    M = avitor.materials()
    d = Vector(d)
    cyl(name, r, 0.07, tuple(Vector(p) - d * 0.035), M["steel"], axis="x" if abs(d.x) > 0.5 else ("y" if abs(d.y) > 0.5 else "z"),
        verts=20, c=c)
    mep.port(name, p, d)


def plant(c, ox, oy, exit_="wall", tag=""):
    """AVITOR + tank + the hot loop between them + the four home pipes, laid out on a 1.5 x 3.0 m ledge whose
    building wall is at x = ox. exit_='wall': the home pipes rise the wall and enter the flat at ZB (ports *.in_*);
    exit_='curb': they drop into a roof pipe curb. Returns the names of the four home-side runs."""
    M = avitor.materials()
    P = lambda x, y, z=0.0: Vector((ox + (x - 17.0), oy + (y - 9.2), z))     # ledge coordinates -> world
    stand_z = 0.44
    unit_c = P(17.90, 11.45)
    avitor.build_stand(c, unit_c.x, unit_c.y, 0.56, 1.05, height=stand_z - 0.12)
    for ob in [o for o in bpy.data.objects if o.name.startswith("ST_")]:
        if abs(ob.location.z) < 1e-6:
            ob.location.z = 0.12
    unit = avitor.build_unit(c, logo_svg=LOGO if os.path.exists(LOGO) else None,
                             location=(unit_c.x, unit_c.y, stand_z), rot_z=math.radians(90))
    unit.name = f"AVITOR_unit{tag}"
    mep.solid(f"avitor{tag}", (unit_c.x - avitor.D / 2, unit_c.y - 0.50, stand_z), (unit_c.x + avitor.D / 2, unit_c.y + 0.50, stand_z + avitor.H))
    stubs = [Vector(s) for s in unit["stubs"]]      # [hot outer, hot inner, chilled outer, chilled inner]
    names = ["hot_in", "hot_out", "chw_out", "chw_in"]   # outer hot = back from tank; inner hot = out to tank
    for nm, s in zip(names, stubs):
        mep.port(f"av{tag}.{nm}", s, (0, -1, 0))
    top = build_tank(c, (P(*TANK_C).x, P(*TANK_C).y))
    tc = P(*TANK_C)
    r = TANK_R
    def on_face(x, y_sign):
        return tc.y + y_sign * math.sqrt(r * r - (x - tc.x) ** 2)
    so, si = stubs[0], stubs[1]
    nozzle(f"tk{tag}.loop_in", (si.x, on_face(si.x, 1) + 0.07, 1.10), (0, 1, 0), c=c)
    nozzle(f"tk{tag}.loop_out", (tc.x + r + 0.04, tc.y, 0.40), (1, 0, 0), c=c)
    nozzle(f"tk{tag}.hw_S", (tc.x, tc.y + 0.05, top + 0.05), (0, 0, 1), c=c)
    nozzle(f"tk{tag}.hw_R", (tc.x - math.sqrt(r * r - 0.10 ** 2) - 0.04, tc.y - 0.10, 0.95), (-1, 0, 0), c=c)
    xf = tc.x - 0.18
    nozzle(f"tk{tag}.feed", (xf, on_face(xf, -1) - 0.04, 0.35), (0, -1, 0), c=c)
    HOT_S, HOT_R = mep.pipe_material("hot", "S"), mep.pipe_material("hot", "R")
    hot_r = 0.030
    # hot loop: machine -> tank top (inner stub), tank bottom -> machine (outer stub)
    mep.run(c, f"loop_out{tag}", "hot", "S",
            [si, si + Vector((0, -0.195, 0)), Vector((si.x, si.y - 0.195, 1.10)), Vector((si.x, on_face(si.x, 1) + 0.07, 1.10))],
            hot_r, f"av{tag}.hot_out", f"tk{tag}.loop_in", HOT_S, size="branch", u0=0.0)
    ex = ox + 1.24
    mep.run(c, f"loop_back{tag}", "hot", "R",
            [Vector((tc.x + r + 0.04, tc.y, 0.40)), Vector((ex, tc.y, 0.40)), Vector((ex, so.y - 0.115, 0.40)),
             Vector((ex, so.y - 0.115, so.z)), so + Vector((0, -0.115, 0)), so],
            hot_r, f"tk{tag}.loop_out", f"av{tag}.hot_in", HOT_R, size="branch", u0=0.0)
    # building cold supply riser -> tank feed
    riser_x, riser_y = ox + 0.12, oy + 0.20
    FEED = mep.pipe_material("feed", "S", finish="feed")
    fy = on_face(xf, -1) - 0.04
    if exit_ == "wall":          # the building's cold-water riser passes the ledge; a tee feeds the tank
        mep.port(f"riser{tag}.a", (riser_x, riser_y, -0.30), kind="open")
        mep.port(f"riser{tag}.b", (riser_x, riser_y, SS + 0.30), kind="open")
        mep.run(c, f"riser{tag}", "feed", "S", [Vector((riser_x, riser_y, -0.30)), Vector((riser_x, riser_y, SS + 0.30))],
                0.022, f"riser{tag}.a", f"riser{tag}.b", FEED, supports="none")
        t = mep.tee(f"riser{tag}", (riser_x, riser_y, 0.35))
        pts = [Vector((riser_x, riser_y, 0.35))]
    else:                        # roof: the cold supply comes up through the pipe curb
        t = f"curb{tag}.feed"
        mep.port(t, (riser_x, riser_y, 0.30), (0, 0, 1))
        pts = [Vector((riser_x, riser_y, 0.30)), Vector((riser_x, riser_y, 0.35))]
    pts += [Vector((xf, riser_y, 0.35)), Vector((xf, fy, 0.35))]
    mep.run(c, f"feed{tag}", "feed", "S", pts, 0.020, t, f"tk{tag}.feed", FEED, size="branch")
    # four home pipes, laid along the building wall
    COLD_S, COLD_R = mep.pipe_material("cold", "S"), mep.pipe_material("cold", "R")
    so_c, si_c = stubs[2], stubs[3]
    wx = ox + 0.12 if exit_ == "wall" else ox + 0.14
    lane = {"cold_S": oy + 1.10, "cold_R": oy + 1.26, "hot_S": oy + 0.75, "hot_R": oy + 0.60}
    zt = ZB if exit_ == "wall" else 0.30
    runs = {}
    def up(p0, z):
        return [Vector((wx, p0.y, p0.z)), Vector((wx, p0.y, z))]
    # chilled supply (outer stub) and return (inner stub)
    pts = [so_c, Vector((so_c.x, lane["cold_S"], so_c.z)), Vector((wx, lane["cold_S"], so_c.z)), Vector((wx, lane["cold_S"], zt))]
    runs["cold_S"] = (pts, f"av{tag}.chw_out", "cold", "S", COLD_S, 0.039)
    pts = [si_c, Vector((si_c.x, lane["cold_R"], si_c.z)), Vector((wx, lane["cold_R"], si_c.z)), Vector((wx, lane["cold_R"], zt))]
    runs["cold_R"] = (pts, f"av{tag}.chw_in", "cold", "R", COLD_R, 0.039)
    hs = Vector((tc.x, tc.y + 0.05, top + 0.05))
    pts = [hs, Vector((hs.x, hs.y, 1.85)), Vector((hs.x, lane["hot_S"], 1.85)), Vector((wx + 0.03, lane["hot_S"], 1.85)),
           Vector((wx + 0.03, lane["hot_S"], zt))]
    runs["hot_S"] = (pts, f"tk{tag}.hw_S", "hot", "S", HOT_S, 0.030)
    hr = Vector((tc.x - math.sqrt(r * r - 0.10 ** 2) - 0.04, tc.y - 0.10, 0.95))
    pts = [hr, Vector((wx + 0.03, hr.y, 0.95)), Vector((wx + 0.03, lane["hot_R"], 0.95)), Vector((wx + 0.03, lane["hot_R"], zt))]
    runs["hot_R"] = (pts, f"tk{tag}.hw_R", "hot", "R", HOT_R, 0.030)
    return runs, lane, wx


def build_avitor():
    c = coll("mep")
    runs, lane, wx = plant(c, LX0, LY0)
    # inside the flat: through the wall at ZB, west in the kitchen ceiling, south into the corridor, west along it
    turn_x = {"hot_R": 16.80, "hot_S": 16.68, "cold_S": 16.56, "cold_R": 16.44}
    for key, (pts, a, kind, flow, m, r) in runs.items():
        x_end = {"cold_S": 2.82, "cold_R": 2.94, "hot_S": 5.40, "hot_R": 5.55}[key]
        p = pts + [Vector((turn_x[key], lane[key], ZB)), Vector((turn_x[key], LANES[key], ZB)),
                   Vector((x_end, LANES[key], ZB))]
        if key == "cold_S":
            p += [Vector((2.82, LANES[key], ZX)), Vector((2.82, 7.50, ZX)), Vector((2.82, 7.50, 2.95)), mep.PORTS["bed2.S"]["p"]]
            b = "bed2.S"
        elif key == "cold_R":
            p += [Vector((2.94, LANES[key], ZX)), Vector((2.94, 7.62, ZX)), Vector((2.94, 7.62, 2.95)), mep.PORTS["bed2.R"]["p"]]
            b = "bed2.R"
        elif key == "hot_S":
            p += [Vector((5.40, LANES[key], ZX)), Vector((5.40, 11.40, ZX)), Vector((6.20, 11.40, ZX)), Vector((6.20, 11.40, CUT))]
            b = "bath3.hw_S"
            mep.port(b, (6.20, 11.40, CUT), (0, 0, 1))
        else:
            p += [Vector((5.55, LANES[key], ZX)), Vector((5.55, 11.25, ZX)), Vector((6.20, 11.25, ZX)), Vector((6.20, 11.25, CUT))]
            b = "bath3.hw_R"
            mep.port(b, (6.20, 11.25, CUT), (0, 0, 1))
        mep.run(c, f"main_{key}", kind, flow, p, r, a, b, m, supports="none")
    branches_water(c)
    drains(c)
    bundle_supports(c, ["main_hot_R", "main_hot_S", "main_cold_S", "main_cold_R"])
    # every indoor unit has its own pair of valves: shut one room for service, the rest keep running (MACHINE §5)
    G["room_valves"] = [mep.valve(c, "valve_bed4_S", "br_bed4_S", (10.92, 7.50, FC + 0.10), "cold", side=(0, 0, -1)),
                        mep.valve(c, "valve_bed4_R", "br_bed4_R", (10.86, 7.62, FC + 0.10), "cold", side=(0, 0, -1))]
    # isolation valves on the four home pipes, at hand height on the ledge
    G["valves"] = [mep.valve(c, "valve_cold_S", "main_cold_S", (LX0 + 0.12, LY0 + 1.10, 1.55), "cold"),
                   mep.valve(c, "valve_cold_R", "main_cold_R", (LX0 + 0.12, LY0 + 1.26, 1.55), "cold"),
                   mep.valve(c, "valve_hot_R", "main_hot_R", (LX0 + 0.15, LY0 + 0.60, 1.55), "hot"),
                   mep.valve(c, "valve_hot_S", "main_hot_S", (17.45, LY0 + 0.75, 1.85), "hot")]


def _branch_cold(c, mains, unit, xs, xr, ys_port, yr_port, z_port, r, kind="cold", via_down=False):
    """Supply tee on the S main at x = xs, return tee on the R main at x = xr; both rise to ZX, cross, drop to the
    unit ports (or drop straight down to a unit under the bundle when via_down)."""
    ms, mr = mains
    pS, pR = mep.PORTS[f"{unit}.S"]["p"], mep.PORTS[f"{unit}.R"]["p"]
    yS, yR = LANES["cold_S"], LANES["cold_R"]
    mS = mep.pipe_material(kind, "S")
    mR = mep.pipe_material(kind, "R")
    if via_down:
        tS = mep.tee(ms, (xs, yS, ZB))
        mep.run(c, f"br_{unit}_S", kind, "S", [Vector((xs, yS, ZB)), Vector((xs, yS, z_port)), pS], r, tS, f"{unit}.S", mS,
                size="branch")
        tR = mep.tee(mr, (xr, yR, ZB))
        mep.run(c, f"br_{unit}_R", kind, "R", [Vector((xr, yR, ZB)), Vector((xr, yR, z_port)), pR], r, tR, f"{unit}.R", mR,
                size="branch")
        return
    tS = mep.tee(ms, (xs, yS, ZB))
    mep.run(c, f"br_{unit}_S", kind, "S", [Vector((xs, yS, ZB)), Vector((xs, yS, ZX)), Vector((xs, ys_port, ZX)),
                                          Vector((xs, ys_port, z_port)), pS], r, tS, f"{unit}.S", mS, size="branch")
    tR = mep.tee(mr, (xr, yR, ZB))
    mep.run(c, f"br_{unit}_R", kind, "R", [Vector((xr, yR, ZB)), Vector((xr, yR, ZX)), Vector((xr, yr_port, ZX)),
                                          Vector((xr, yr_port, z_port)), pR], r, tR, f"{unit}.R", mR, size="branch")


def branches_water(c, kind="cold", mains=("main_cold_S", "main_cold_R"), r=0.028):
    m = CASS["master"]["c"]
    _branch_cold(c, mains, "master", 11.85, 11.97, m[1] - 0.05, m[1] + 0.07, FC + 0.12, r, kind)
    _branch_cold(c, mains, "bed4", 10.80, 10.68, 7.50, 7.62, FC + 0.10, r, kind)
    _branch_cold(c, mains, "bed3", 7.40, 7.28, 7.50, 7.62, FC + 0.10, r, kind)
    fS, fR = mep.PORTS["fcu.S"]["p"], mep.PORTS["fcu.R"]["p"]
    _branch_cold(c, mains, "fcu", 4.55, 4.40, None, None, fS.z, r, kind, via_down=True)
    if kind != "cold":
        return
    HOT = mep.pipe_material("hot", "S")
    for bath, x in (("mbath", 16.20), ("bath4", 12.30), ("bath2", 5.85)):
        dx, dy = BATHS[bath]["drop"]
        t = mep.tee("main_hot_S", (x, LANES["hot_S"], ZB))
        mep.port(f"{bath}.hw_S", (dx, dy, CUT), (0, 0, 1))
        if bath == "mbath":
            pts = [Vector((x, LANES["hot_S"], ZB)), Vector((x, LANES["hot_S"], ZX)), Vector((x, dy, ZX)), Vector((dx, dy, CUT))]
        elif bath == "bath4":
            pts = [Vector((x, LANES["hot_S"], ZB)), Vector((x, LANES["hot_S"], ZX)), Vector((x, dy, ZX)), Vector((dx, dy, ZX)),
                   Vector((dx, dy, CUT))]
        else:
            pts = [Vector((x, LANES["hot_S"], ZB)), Vector((x, LANES["hot_S"], ZX)), Vector((x, dy, ZX)), Vector((dx, dy, ZX)),
                   Vector((dx, dy, CUT))]
        mep.run(c, f"br_{bath}_hw", "hot", "S", pts, 0.024, t, f"{bath}.hw_S", HOT, size="branch")


def drains(c):
    DR = mep.pipe_material("drain", "S", finish="pvc")
    r = 0.016
    def fall(pts):
        """Give a drain path a 1:80 fall along its horizontal length (the drop stays vertical)."""
        out, z = [Vector(pts[0])], pts[0][2]
        for i in range(1, len(pts)):
            a, b = Vector(pts[i - 1]), Vector(pts[i])
            h = math.hypot(b.x - a.x, b.y - a.y)
            if h > 1e-6 and abs(b.z - a.z) < 1e-6:
                z -= h / 80
                out.append(Vector((b.x, b.y, z)))
            else:
                out.append(Vector((b.x, b.y, b.z if abs(b.z - a.z) > 1e-6 else z)))
        return out
    def drain(name, start, pts_xy, drop):
        mep.port(f"{name}.out", (drop[0], drop[1], CUT), (0, 0, 1))
        z = start.z
        pts = [start] + [Vector((x, y, z)) for (x, y) in pts_xy] + [Vector((drop[0], drop[1], z))]
        pts = fall(pts)
        pts.append(Vector((drop[0], drop[1], CUT)))
        mep.run(c, f"drain_{name}", "drain", "S", pts, r, f"{name}.D", f"{name}.out", DR, size="branch")
    m = mep.PORTS["master.D"]["p"]
    drain("master", m, [(12.10, m.y), (12.10, 2.60)], (13.50, 2.60))
    b4 = mep.PORTS["bed4.D"]["p"]
    drain("bed4", b4, [(10.95, b4.y), (10.95, 9.40), (11.80, 9.40)], (11.80, 10.0))
    b3 = mep.PORTS["bed3.D"]["p"]
    drain("bed3", b3, [(7.50, b3.y), (7.50, 8.90)], (6.20, 8.90))
    b2 = mep.PORTS["bed2.D"]["p"]
    drain("bed2", b2, [(2.70, b2.y), (2.70, 9.00)], (4.00, 9.00))
    f = mep.PORTS["fcu.D"]["p"]
    drain("fcu", f, [(4.30, f.y)], (4.30, 6.80))


def bundle_supports(c, mains):
    """Trapeze hangers along the corridor bundle and the kitchen run, kept clear of every branch."""
    avoid = [mep.PORTS[k]["p"].x for k in mep.PORTS if k.startswith("tee:")]
    avoid += [2.82, 2.94, 5.40, 5.55, 4.30]
    xs, x = [], 16.25
    while x > 2.6:
        while any(abs(x - a) < 0.16 for a in avoid):
            x -= 0.05
        xs.append(round(x, 3))
        x -= 1.2
    for x in xs:
        here = [m for m in mains if _covers(m, x)]
        if here:
            mep.trapeze(c, x, 5.86, 6.44, ZB - 0.041, here, axis="x")
    for y in (9.55, 8.25, 6.95):
        here = [m for m in mains if _covers(m, y, axis="y")]
        mep.trapeze(c, y, 16.36, 16.90, ZB - 0.041, here, axis="y")
    for m in mains:
        mep.auto_supports(c, m)


def _covers(name, v, axis="x"):
    k = 0 if axis == "x" else 1
    pts = mep.RUNS[name]["raw"]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        if abs(a.z - ZB) < 1e-6 and abs(b.z - ZB) < 1e-6 and (a[k] - v) * (b[k] - v) <= 0 and abs(b[k] - a[k]) > 1e-6:
            o = 1 - k
            if axis == "x" and 5.8 < a[o] < 6.5:
                return True
            if axis == "y" and 16.3 < a[o] < 16.95:
                return True
    return False


def build_vrf():
    """Generic VRF outdoor unit (no brand), liquid + gas copper lines with branch joints to the same five indoor units,
    the same drains, and a 2 kW geyser in every bathroom."""
    M = G["M"]
    c = coll("mep")
    cx, cy, z0 = 17.85, 11.42, 0.44
    w, d, h = 0.74, 0.92, 1.65
    avitor.build_stand(c, cx, cy, 0.80, 1.0, height=z0 - 0.12)
    for ob in [o for o in bpy.data.objects if o.name.startswith("ST_")]:
        if abs(ob.location.z) < 1e-6:
            ob.location.z = 0.12
    box("vrf_cab", (cx - w / 2, cy - d / 2, z0), (cx + w / 2, cy + d / 2, z0 + h), M["odu"], c)
    mep.solid("vrf", (cx - w / 2, cy - d / 2, z0), (cx + w / 2, cy + d / 2, z0 + h))
    for gx in range(7):
        x = cx - w / 2 + 0.08 + gx * (w - 0.16) / 6
        box("vrf_grille", (x - 0.004, cy + d / 2, z0 + 0.25), (x + 0.004, cy + d / 2 + 0.006, z0 + h - 0.08), M["dark"], c)
        box("vrf_grille", (cx + w / 2, cy - d / 2 + 0.08 + gx * (d - 0.16) / 6 - 0.004, z0 + 0.25),
            (cx + w / 2 + 0.006, cy - d / 2 + 0.08 + gx * (d - 0.16) / 6 + 0.004, z0 + h - 0.08), M["dark"], c)
    cyl("vrf_bell", 0.34, 0.24, (cx, cy, z0 + h + 0.12), M["odu"], verts=64, c=c)
    cyl("vrf_fan_dark", 0.31, 0.02, (cx, cy, z0 + h + 0.235), M["dark"], verts=64, c=c)
    for k in range(8):
        b = box("vrf_guard", (-0.32, -0.005, 0.0), (0.32, 0.005, 0.008), M["chrome"], c)
        b.location = (cx, cy, z0 + h + 0.245)
        b.rotation_euler = (0, 0, k * math.pi / 8)
    G["fan_top"] = Vector((cx, cy, z0 + h + 0.25))
    # service valves on the south face: liquid (outer, low), gas (inner)
    vy = cy - d / 2 - 0.04
    pl, pg = Vector((18.03, vy, 0.62)), Vector((17.88, vy, 0.72))
    for nm, p in (("liq", pl), ("gas", pg)):
        cyl(f"vrf_valve_{nm}", 0.018, 0.06, tuple(p + Vector((0, 0.03, 0))), M["chrome"], axis="y", verts=16, c=c)
        mep.port(f"vrf.{nm}", p, (0, -1, 0))
    LQ, GS = mep.pipe_material("gas", "S"), mep.pipe_material("gas", "R")
    wx = LX0 + 0.12
    lane = {"cold_S": 10.30, "cold_R": 10.46}
    turn_x = {"cold_S": 16.56, "cold_R": 16.44}
    for key, p0, a, m, r in (("cold_S", pl, "vrf.liq", LQ, 0.022), ("cold_R", pg, "vrf.gas", GS, 0.036)):
        x_end = {"cold_S": 2.82, "cold_R": 2.94}[key]
        yp = 7.50 if key == "cold_S" else 7.62
        b = "bed2.S" if key == "cold_S" else "bed2.R"
        pts = [p0, Vector((p0.x, lane[key], p0.z)), Vector((wx, lane[key], p0.z)), Vector((wx, lane[key], ZB)),
               Vector((turn_x[key], lane[key], ZB)), Vector((turn_x[key], LANES[key], ZB)), Vector((x_end, LANES[key], ZB)),
               Vector((x_end, LANES[key], ZX)), Vector((x_end, yp, ZX)), Vector((x_end, yp, 2.95)), mep.PORTS[b]["p"]]
        mep.run(c, f"main_{key}", "gas", "S" if key == "cold_S" else "R", pts, r, a, b, m, supports="none")
    branches_water(c, kind="gas", r=0.022)
    drains(c)
    bundle_supports(c, ["main_cold_S", "main_cold_R"])
    # geysers: 25-litre wall heaters above each shower mixer, with their socket
    G["geysers"] = []
    for i, (k, b) in enumerate(BATHS.items()):
        wet, out = G["wet"][k]
        p = wet + out * 0.25 + Vector((0, 0, 1.95))
        body = cyl(f"geyser_{k}", 0.20, 0.50, tuple(p), mep.id_material(M["porcelain"], i + 1), c=c)
        ring_ = cyl(f"geyser_lamp_{k}", 0.025, 0.01, tuple(p + out * 0.20 + Vector((0, 0, 0.12))),
                    mep.id_material(mep.fx_material(M["heater"], "R"), i + 1), axis="x" if abs(out.x) else "y", c=c)
        for dx in (-0.06, 0.06):
            side = Vector((-out.y, out.x, 0)) * dx
            mep._bar(c, p + side - Vector((0, 0, 0.25)), wet + side + Vector((0, 0, 1.62)), 0.010, M["chrome"])
        sock = wet + Vector((-out.y, out.x, 0)) * 0.42 + Vector((0, 0, 2.0)) + out * 0.01
        box(f"socket_{k}", tuple(sock - Vector((0.04, 0.04, 0.04))), tuple(sock + Vector((0.04, 0.04, 0.04))), M["socket"], c)
        G["geysers"].append(p)


# ---------------------------------------------------------------- tower around the flat (exterior shots)
def build_tower():
    M = G["M"]
    c = coll("tower")
    box("tower_body", (-0.3, -0.3, -45.0), (18.6, 12.3, -0.31), M["tower"], c)
    import random
    rnd = random.Random(7)
    for f in list(range(1, 14)) + [-k for k in range(1, 6)]:
        z = -3.4 * f if f > 0 else SS + 0.2 + 3.4 * (-f - 1)
        if f < 0:
            box("upper_body", (-0.3, -0.3, z), (18.6, 12.3, z + 3.4), M["tower"], c)
        box("band", (-0.32, -0.32, z - 0.05), (18.62, 12.32, z + 0.25), M["charcoal"], c)
        for i in range(6):
            x0 = 0.4 + i * 2.75
            lit = rnd.random() < 0.7
            box("win", (x0, -0.34, z + 0.5), (x0 + 2.45, -0.31, z + 2.9), M["lit"] if lit else M["tint"], c)
        box("bal_slab", (0.0, -2.0, z - 0.05), (8.0, -0.32, z + 0.2), M["charcoal"], c)
        box("bal_rail", (0.0, -2.0, z + 0.2), (8.0, -1.97, z + 1.2), M["glass"], c)
        box("bal_green", (0.25, -1.88, z + 0.2), (7.75, -1.57, z + 0.8), M["green"], c)
        for i in range(5):                                       # west facade windows
            y0 = 0.6 + i * 2.3
            box("win_w", (-0.34, y0, z + 0.5), (-0.31, y0 + 1.9, z + 2.9), M["lit"] if rnd.random() < 0.6 else M["tint"], c)
        for x in [0.3 + i * 2.75 for i in range(7)]:              # vertical fins
            box("fin", (x - 0.06, -0.55, z - 0.05), (x + 0.06, -0.31, z + 3.35), M["charcoal"], c)
    build_city(c)


def build_city(c, center=(8.5, 6.0), seed=3, r0=70, r1=220, n=26):
    """Distant towers for context (simple massing with lit and dark glass)."""
    import random
    M = G["M"]
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(r0, r1)
        x, y = center[0] + d * math.cos(a), center[1] + d * math.sin(a)
        if y < center[1] - 40 and abs(x - center[0]) < 60:
            continue                                   # keep the sea side open
        w, dd, h = rnd.uniform(14, 30), rnd.uniform(14, 28), rnd.uniform(40, 140)
        box("city", (x - w / 2, y - dd / 2, -60), (x + w / 2, y + dd / 2, h - 60), M["tint"] if i % 3 else M["tower"], c)
        for k in range(int(h / 9)):
            if rnd.random() < 0.35:
                z = -60 + 4 + k * 9
                box("city_lit", (x - w / 2 - 0.05, y - dd / 2 - 0.05, z), (x + w / 2 + 0.05, y - dd / 2 + 0.2, z + 2.2),
                    M["lit"], c)


# ---------------------------------------------------------------- commercial roof
def build_roof():
    M = G["M"]
    box("roof_deck", (-2.0, -2.0, -0.3), (12.0, 12.0, 0.12), M["roof"], uv_tile=1.0)
    for (mn, mx) in (((-2.0, -2.0, 0.12), (12.0, -1.8, 1.2)), ((11.8, -2.0, 0.12), (12.0, 12.0, 1.2)),
                     ((-2.0, 11.8, 0.12), (12.0, 12.0, 1.2))):
        box("parapet", mn, mx, M["concrete"])
    box("stair_core", (-2.0, 9.5, 0.12), (1.0, 11.8, 3.3), M["tower"])
    build_city(coll("tower"), center=(5.0, 5.0), seed=11, r0=45, r1=160, n=30)
    c = coll("mep")
    G["plants"] = []
    for i in range(4):
        oy = -1.2 + i * 3.1
        ox = 3.0
        deck_plant(c, ox, oy, i)
        G["plants"].append((ox, oy))


def deck_plant(c, ox, oy, i):
    """One AVITOR + tank on a deck, its home pipes dropping into a pipe curb (roof or studio plinth)."""
    M = G["M"]
    if True:
        mep.WALLS.append((Vector((ox - 0.5, oy, -0.3)), Vector((ox - 0.2, oy + 3.0, 0.0))))
        runs, lane, wx = plant(c, ox, oy, exit_="curb", tag=f"_{i}")
        box(f"pipe_frame_{i}", (ox + 0.02, oy + 0.45, 0.30), (ox + 0.06, oy + 1.45, 1.95), avitor.materials()["galv"])
        mep.WALLS.append((Vector((ox + 0.02, oy + 0.45, 0.30)), Vector((ox + 0.06, oy + 1.45, 1.95))))
        box(f"curb_{i}", (ox - 0.05, oy + 0.08, 0.0), (ox + 0.32, oy + 1.45, 0.30), M["concrete"])
        mep.solid(f"curb_{i}", (ox - 0.05, oy + 0.08, -0.5), (ox + 0.32, oy + 1.45, 0.27))
        for key, (pts, a, kind, flow, m, r) in runs.items():
            b = f"curb{i}.{key}"
            mep.port(b, pts[-1], (0, 0, 1))
            mep.run(c, f"{key}_{i}", kind, flow, pts, r, a, b, m)


def build_studio():
    """AVITOR hero on a deep-navy cyclorama: never a flat background (gradient floor-to-wall, rim lights)."""
    M = G["M"]
    navy = noisy("studio_navy", (0.010, 0.016, 0.040), (0.016, 0.026, 0.060), 0.6, 0.55)
    box("studio_floor", (-12, -12, -0.2), (14, 14, 0.12), navy)
    me = bpy.data.meshes.new("cyc")
    bm = bmesh.new()
    R, z0 = 7.0, 0.12
    verts = []
    for k in range(25):                                   # curved back wall (quarter-pipe sweep into a wall)
        a = math.radians(-70 + 140 * k / 24)
        row = []
        for j in range(12):
            t = j / 11
            rr = R + 2.5 * (1 - math.cos(t * math.pi / 2))
            zz = z0 + 2.5 * math.sin(t * math.pi / 2) + (6 * max(0, t - 0.999))
            row.append(bm.verts.new((0.9 - rr * math.cos(a), 1.6 + rr * math.sin(a), zz if j < 11 else 9.0)))
        verts.append(row)
    for k in range(24):
        for j in range(11):
            f = bm.faces.new((verts[k][j], verts[k + 1][j], verts[k + 1][j + 1], verts[k][j + 1]))
            f.smooth = True
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("cyc", me)
    coll("set").objects.link(ob)
    ob.data.materials.append(navy)
    c = coll("mep")
    deck_plant(c, 0.0, 0.0, 0)
    G["studio_c"] = Vector((0.85, 1.55, 0.85))


# ---------------------------------------------------------------- light
def world(sky="day", strength=1.0, rot=0.0):
    sc = bpy.context.scene
    name = {"day": "qwantani_late_afternoon_puresky", "dusk": "qwantani_dusk_2_puresky"}[sky]
    path = ""
    if A and os.path.isdir(os.path.join(A, "hdri")):
        path = next((os.path.join(A, "hdri", f) for f in sorted(os.listdir(os.path.join(A, "hdri"))) if f.startswith(name)), "")
    if path:
        kit.hdri_world(path, rot_deg=rot, strength=strength)
    else:
        w = bpy.data.worlds.new("sky")
        sc.world = w
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.65, 0.8, 1)
        w.node_tree.nodes["Background"].inputs["Strength"].default_value = strength


def area(name, loc, size, energy, color=(1.0, 0.92, 0.82), rot=(0, 0, 0), shape="SQUARE"):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    lp = bpy.context.object
    lp.name = name
    lp.data.energy = energy
    lp.data.size = size
    lp.data.color = color
    lp.data.shape = shape
    for cc in list(lp.users_collection):
        cc.objects.unlink(lp)
    coll("lights").objects.link(lp)
    return lp


# ---------------------------------------------------------------- build
def build(variant):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    G.clear()
    mep.reset()
    mep._SUP.clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    G["variant"] = variant
    G["M"] = materials()
    mep.setup_aovs(bpy.context.view_layer)
    t0 = time.time()
    if variant == "commercial":
        build_roof()
    elif variant == "studio":
        build_studio()
    else:
        build_flat()
        build_ledge()
        (build_vrf if variant == "vrf" else build_avitor)()
        build_tower()
    mep.wall_sleeves(coll("mep"))
    mep.tee_fittings(coll("mep"))
    errs = mep.check()
    if errs and not os.environ.get("ALLOW_MEP_ERRORS"):
        raise SystemExit(f"MEP check failed with {len(errs)} problems; nothing rendered")
    G["build_s"] = round(time.time() - t0, 1)
    return errs


# ---------------------------------------------------------------- shots
def camera(keys):
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    tgt = bpy.data.objects.new("target", None)
    bpy.context.scene.collection.objects.link(tgt)
    tr = cam.constraints.new("TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    for f, loc, at, lens in keys:
        cam.location = loc
        cam.keyframe_insert("location", frame=f)
        tgt.location = at
        tgt.keyframe_insert("location", frame=f)
        cd.lens = lens
        cd.keyframe_insert("lens", frame=f)
    cd.sensor_width = 36
    bpy.context.scene.camera = cam
    return cam


def _orbit(c, r, z, angles, frames, lens):
    return [(f, (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)), z), (c[0], c[1], 0.85), lens)
            for a, f in zip(angles, frames)]


SHOTS = {
    "m_studio": dict(v="studio", n=150, over=1.0, sky="dusk", look="studio", dof=4.0,
                     cam=_orbit((0.85, 1.55), 4.6, 1.45, (-32, -8, 16), (1, 75, 150), 50)),
    # Film 02 hero: the machine leads the frame (unit in front, tank behind it), slow push, calm light
    "m_hero2": dict(v="studio", n=120, over=1.0, sky="dusk", look="studio2", dof=8.0,
                    cam=[(1, (4.9, 3.55, 1.35), (0.95, 2.05, 0.82), 42), (120, (4.0, 3.1, 1.15), (0.95, 2.05, 0.80), 42)]),
    # Film 02: low lateral glide along the machine (one axis), and a slow orbit; same calm light as m_hero2
    "m_glide2": dict(v="studio", n=150, over=1.0, sky="dusk", look="studio2", dof=6.0,
                     cam=[(1, (3.95, 3.86, 0.60), (0.83, 2.38, 0.95), 50), (150, (4.45, 2.54, 0.60), (1.07, 1.72, 0.95), 50)]),
    "m_orbit2": dict(v="studio", n=150, over=1.0, sky="dusk", look="studio2", dof=6.0,
                     cam=_orbit((0.85, 1.55), 4.8, 1.25, (-24, -6, 12), (1, 75, 150), 45)),
    "m_ac": dict(v="vrf", n=120, over=1.0, sky="day", look="ledge", dof=4.0,
                 cam=[(1, (20.6, 9.45, 2.75), (17.85, 11.42, 1.55), 30), (120, (20.3, 9.85, 2.60), (17.85, 11.42, 1.55), 30)]),
    "p_geyser": dict(v="vrf", n=1, over=1.08, sky="dusk", look="interior", dof=3.5,
                     cam=[(1, (15.55, 1.35, 1.70), (16.20, 2.66, 1.95), 32)]),
    "m_ledge": dict(v="avitor", n=120, over=1.0, sky="day", look="ledge",
                    cam=[(1, (20.7, 8.9, 2.5), (17.70, 10.70, 1.00), 28), (120, (20.3, 9.6, 2.2), (17.70, 10.70, 1.00), 28)]),
    "m_room_valves": dict(v="avitor", n=120, over=1.0, sky="dusk", look="cutaway", dof=2.8,
                          turn=("valve_bed4_S", "valve_bed4_R", 40, 80),
                          cam=[(1, (10.55, 8.45, 2.40), (10.95, 7.58, 2.92), 26), (120, (10.45, 8.30, 2.50), (10.95, 7.58, 2.92), 26)]),
    "p8_closed": dict(v="avitor", n=1, over=1.10, sky="dusk", look="interior", dof=5.6,
                      cam=[(1, (10.62, 9.35, 2.32), (11.20, 7.62, 2.97), 20)]),
    "m1_tower": dict(v="avitor", n=150, over=1.0, sky="dusk", look="exterior",
                     cam=[(1, (-56, -70, -2.0), (8.5, 2.0, 1.6), 70), (210, (-44, -55, -0.2), (8.5, 2.0, 1.8), 70)]),
    "m6_plenum_v": dict(v="vrf", n=120, over=1.0, sky="day", look="plenum",
                        cam=[(1, (15.7, 6.15, 2.74), (7.0, 6.15, 2.98), 15), (120, (13.9, 6.15, 2.74), (5.2, 6.15, 2.98), 15)]),
    "m9_valves": dict(v="avitor", n=150, over=1.0, sky="day", look="ledge", dof=2.8,
                      cam=[(1, (19.35, 9.55, 2.15), (17.18, 10.12, 1.62), 34), (150, (19.15, 10.35, 1.95), (17.18, 10.12, 1.60), 34)]),
    "p8_cassette": dict(v="avitor", n=1, over=1.10, sky="dusk", look="cutaway", dof=5.6,
                        cam=[(1, (10.62, 9.35, 2.32), (11.20, 7.62, 2.97), 20)]),
    # name: variant, frames (1 = still), oversize, camera keys, look
    "p1_tower": dict(v="avitor", n=1, over=1.15, sky="dusk", look="exterior",
                     cam=[(1, (-52, -66, -1.0), (8.5, 2.0, 1.9), 70)]),
    "p2_plan": dict(v="*", n=1, over=1.12, sky="day", look="plan",
                    cam=[(1, (9.2, -9.5, 21.0), (9.2, 6.2, 0.0), 38)]),
    "p3_corner": dict(v="*", n=1, over=1.12, sky="day", look="ledge",
                      cam=[(1, (20.3, 8.55, 2.05), (17.70, 10.75, 1.05), 26)]),
    "p4_bath": dict(v="*", n=1, over=1.10, sky="dusk", look="interior",
                    cam=[(1, (14.70, 0.70, 1.55), (16.2, 2.9, 1.62), 24)]),
    "m5_ports": dict(v="avitor", n=240, over=1.0, sky="day", look="ledge", dof=2.8,
                     cam=[(1, (20.2, 9.75, 1.55), (17.85, 10.55, 0.80), 30), (240, (19.55, 10.95, 1.05), (17.85, 10.55, 0.80), 30)]),
    "m6_plenum": dict(v="avitor", n=180, over=1.0, sky="day", look="plenum",
                      cam=[(1, (15.7, 6.15, 2.74), (7.0, 6.15, 2.98), 15), (180, (12.9, 6.15, 2.74), (4.2, 6.15, 2.98), 15)]),
    "p7_bed": dict(v="avitor", n=1, over=1.10, sky="dusk", look="interior",
                   cam=[(1, (9.9, 11.7, 1.75), (7.8, 7.9, 1.85), 16)]),
    "p9_roof": dict(v="commercial", n=1, over=1.12, sky="day", look="roof",
                    cam=[(1, (8.3, -3.6, 1.9), (3.6, 3.6, 0.8), 24)]),
    "m10_hero": dict(v="avitor", n=150, over=1.0, sky="day", look="ledge", dof=4.0,
                     cam=[(1, (21.6, 12.10, 1.60), (17.90, 11.30, 0.95), 38), (150, (20.9, 11.70, 1.32), (17.90, 11.30, 0.92), 38)]),
}


def setup_shot(name, res=(1280, 720), samples=96, nopipes=False):
    sh = SHOTS[name]
    sc = bpy.context.scene
    for ob in [o for o in bpy.data.objects if o.type in ("CAMERA",) or o.name.startswith("target")]:
        bpy.data.objects.remove(ob)
    for ob in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(ob)
    look = sh["look"]
    hide = {"plan": ("upper", "ceilings", "slab", "tower"), "exterior": (), "ledge": ("tower",), "interior": ("tower",),
            "plenum": ("tower",), "roof": (), "cutaway": ("tower", "ceilings"), "studio": (), "studio2": ()}[look]
    for cn, c in G.items():
        if isinstance(c, bpy.types.Collection):
            c.hide_render = cn in hide
    if nopipes:
        for rn in mep.RUNS.values():
            if rn["kind"] in ("cold", "hot", "gas"):
                rn["ob"].hide_render = True
    else:
        for rn in mep.RUNS.values():
            rn["ob"].hide_render = False
    strength = {"interior": 0.25, "cutaway": 0.25, "exterior": 1.1, "studio": 0.04, "studio2": 0.05}.get(look, 1.0)
    world(sh["sky"], strength=strength, rot={"plan": 40, "ledge": 160, "roof": 60}.get(look, 110))
    if look in ("plan", "ledge", "roof"):
        kit.sun(205 if look != "ledge" else 25, 48 if look == "plan" else 32, 3.2, color=(1.0, 0.86, 0.70), angle_deg=1.5)
    if look in ("interior", "cutaway"):
        for (x, y) in ((14.6, 1.0), (15.6, 2.2), (16.5, 1.2), (8.2, 9.8), (7.4, 8.2), (9.2, 10.6), (2.2, 9.5), (11.0, 8.9),
                       (12.0, 7.2)):
            area("downlight", (x, y, BC - 0.03 if x > 13 else FC - 0.04), 0.10, 38, (1.0, 0.78, 0.55), shape="DISK",
                 rot=(0, 0, 0))
        area("lamp_glow", (9.6, 11.45, 0.95), 0.25, 30, (1.0, 0.70, 0.42))
        area("cove", (12.0, 3.0, FC - 0.05), 1.2, 25, (1.0, 0.80, 0.60))
    if look == "studio":
        c = G["studio_c"]
        area("key", (c.x + 3.2, c.y - 2.4, 3.2), 2.2, 420, (1.0, 0.95, 0.88), rot=(math.radians(55), 0, math.radians(55)))
        area("rim_red", (c.x - 2.2, c.y - 2.8, 2.0), 1.2, 260, (0.90, 0.03, 0.05), rot=(math.radians(70), 0, math.radians(-40)))
        area("rim_blue", (c.x - 2.4, c.y + 3.0, 2.2), 1.2, 260, (0.05, 0.25, 1.0), rot=(math.radians(70), 0, math.radians(-140)))
        area("top", (c.x, c.y, 4.5), 3.0, 120, (0.85, 0.9, 1.0))
    if look == "studio2":                        # one warm key, one soft cool rim, a gentle top: nothing arbitrary
        c = Vector((0.9, 2.1, 0.8))
        area("key", (c.x + 3.0, c.y + 2.2, 2.8), 3.0, 520, (1.0, 0.90, 0.78), rot=(math.radians(55), 0, math.radians(125)))
        area("rim", (c.x - 2.6, c.y + 1.6, 2.4), 2.0, 260, (0.55, 0.68, 1.0), rot=(math.radians(60), 0, math.radians(-120)))
        area("top", (c.x, c.y, 4.0), 3.0, 90, (0.9, 0.92, 1.0))
    if look == "ledge":                          # warm kitchen light through the utility door, so it isn't a void
        area("kitchen_glow", (16.0, 11.0, KC - 0.05), 1.0, 60, (1.0, 0.82, 0.62))
    if look == "cutaway":
        area("ceiling_fill", (11.0, 8.9, 1.2), 1.0, 10, (1.0, 0.86, 0.70), rot=(math.radians(-145), 0, 0))   # soft uplight towards the unit
    if look == "plenum":
        for (x, y) in G.get("trap_lights", []):
            area("trap_light", (x, y, CC - 0.45), 0.55, 300, (1.0, 0.90, 0.78))
        for x in (14.8, 11.2, 7.6):
            area("plenum_fill", (x, 6.15, SS - 0.02), 0.25, 12, (1.0, 0.93, 0.85), rot=(math.pi, 0, 0))
    if look == "exterior":
        for lp in range(6):
            area("room_glow", (1.5 + lp * 2.6, 2.5, 2.6), 2.0, 120, (1.0, 0.75, 0.48))
    cam = camera(sh["cam"])
    if sh.get("dof"):
        cam.data.dof.use_dof = True
        cam.data.dof.focus_object = bpy.data.objects["target"]
        cam.data.dof.aperture_fstop = sh["dof"]
    over = sh["over"]
    sc.render.resolution_x, sc.render.resolution_y = int(res[0] * over), int(res[1] * over)
    sc.render.resolution_percentage = 100
    sc.frame_start, sc.frame_end = 1, sh["n"]
    render_settings(samples, motion=sh["n"] > 1)
    sc.view_settings.exposure = {"plan": -0.25, "ledge": -0.35, "roof": -0.35, "exterior": 0.0, "plenum": 0.1,
                                 "studio": 0.0, "studio2": 0.0}.get(look, 0.0)
    turn = sh.get("turn") or (("valve_cold_S", "valve_cold_R", "valve_hot_R", "valve_hot_S", 55, 95) if name == "m9_valves" else None)
    if turn:                                    # the handles close a quarter turn
        names, f0, f1 = turn[:-2], turn[-2], turn[-1]
        for (vn, p, d, lever) in [v for v in mep.VALVES if v[0] in names]:
            lever.keyframe_insert("rotation_quaternion", frame=f0)
            ax = Vector(lever["stem_axis"])
            from mathutils import Quaternion
            lever.rotation_quaternion = Quaternion(ax, math.radians(90)) @ d.to_track_quat("Z", "Y")
            lever.keyframe_insert("rotation_quaternion", frame=f1)


def render_settings(samples, motion):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.samples = samples
    cy.adaptive_threshold = 0.03
    cy.adaptive_min_samples = 16
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    cy.max_bounces = 6
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 3
    cy.transmission_bounces = 6
    cy.transparent_max_bounces = 8
    cy.volume_bounces = 0
    cy.sample_clamp_indirect = 8.0
    cy.blur_glossy = 0.6
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    sc.render.use_motion_blur = motion
    sc.render.motion_blur_shutter = 0.5
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - High Contrast"
    except TypeError:
        sc.view_settings.look = "AgX - Medium High Contrast"
    dev = os.environ.get("DEVICE", "CPU")
    if dev == "GPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = os.environ.get("GPU_API", "CUDA")
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == prefs.compute_device_type
        cy.device = "GPU"
        cy.denoising_use_gpu = True


def anchors(name):
    """3D points the compositor labels (projected per frame)."""
    P = mep.PORTS
    out = {}
    if name in ("m5_ports", "p3_corner", "m10_hero"):
        for k in ("av.chw_out", "av.hot_out", "tk.hw_S", "tk.feed"):
            if k in P:
                out[k] = list(P[k]["p"])
        out["tank"] = [TANK_C[0], TANK_C[1], 1.0]
        if "fan_top" in G:
            out["fan_top"] = list(G["fan_top"])
        out["unit"] = [17.90, 11.45, 1.10]
    if name == "m_ac" and "fan_top" in G:
        out["fan_top"] = list(G["fan_top"])
    if name == "p_geyser" and G.get("geysers"):
        out["geyser"] = list(G["geysers"][0])
    if name == "m_room_valves":
        for (vn, p, d, lever) in mep.VALVES:
            if "bed4" in vn:
                out[vn] = list(p)
        out["unit"] = [11.6, 7.55, FC + 0.09]
    if name == "m_ledge":
        out["unit"] = [17.90, 11.45, 1.10]
        out["tank"] = [TANK_C[0], TANK_C[1], 1.0]
    if name in ("m5_ports", "m9_valves"):
        out["pumps"] = [17.90, 11.0, 0.62]
        for (vn, p, d, lever) in mep.VALVES:
            out[vn] = list(p)
    if name == "m6_plenum_v":
        tees = [v["p"] for k, v in P.items() if k.startswith("tee:")]
        for i, p in enumerate(sorted(tees, key=lambda q: -q.x)):
            out[f"joint{i}"] = list(p)
        out["bundle"] = [12.0, 6.27, ZB]
    if name == "m6_plenum":
        out["bundle"] = [12.0, 6.15, ZB]
        out["trapeze"] = [13.95, 6.15, ZB - 0.06]
    if name == "p8_cassette":
        out["drain"] = list(P["bed4.D"]["p"] + Vector((-0.06, 0, 0)))
        out["chw"] = list(P["bed4.S"]["p"] + Vector((-0.10, 0, 0)))
        out["unit"] = [11.6, 7.55, FC + 0.09]
    if name == "p2_plan":
        for k in ("bed3.S", "master.S", "mbath.hw_S", "bath2.hw_S", "fcu.S"):
            if k in P:
                out[k] = list(P[k]["p"])
        for i, p in enumerate(G.get("geysers", [])):
            out[f"geyser{i}"] = list(p)
        out["ledge"] = [17.80, 10.6, 1.0]
        out["bundle"] = [9.5, 6.15, ZB]
        if G.get("variant") == "vrf":
            for i, (k, v) in enumerate(sorted(((k, v) for k, v in P.items() if k.startswith("tee:")), key=lambda kv: -kv[1]["p"].x)):
                out[f"joint{i}"] = list(v["p"])
    if name == "p4_bath":
        out["wall"] = list(G["wet"]["mbath"][0] + Vector((0, 0, 1.95)))
        out["head"] = list(G["wet"]["mbath"][0] + Vector((0, -0.32, 2.0)))
    if name == "p7_bed":
        out["slot"] = [8.2, 7.55 + 0.14, FC - 0.03]
    return out


def project(points):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    res = {}
    for k, p in points.items():
        v = world_to_camera_view(sc, sc.camera, Vector(p))
        res[k] = [round(v.x, 5), round(1 - v.y, 5), round(v.z, 3)]
    return res


def render(frame, prefix):
    """Render one frame: <prefix>.png (graded), <prefix>.npz (AOVs for the compositor)."""
    import numpy as np
    sc = bpy.context.scene
    sc.frame_set(frame)
    t = time.time()
    exr = prefix + ".exr"
    ims = sc.render.image_settings
    if hasattr(ims, "media_type"):
        ims.media_type = "MULTI_LAYER_IMAGE"
    ims.file_format = "OPEN_EXR_MULTILAYER"
    sc.render.image_settings.color_depth = "32"
    sc.render.image_settings.exr_codec = "ZIP"
    sc.render.filepath = exr
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images["Render Result"]
    if hasattr(ims, "media_type"):
        ims.media_type = "IMAGE"
    ims.file_format = "PNG"
    ims.color_depth = "8"
    img.save_render(prefix + ".png", scene=sc)
    secs = time.time() - t
    passes = read_exr(exr)
    os.remove(exr)
    def ch(name, chans):
        got = [passes.get(f"ViewLayer.{name}.{c}") for c in chans]
        if any(g is None for g in got):
            return np.zeros(passes["ViewLayer.Combined.R"].shape + (len(chans),), np.float32)
        return np.stack(got, -1)
    pu, pk, pd, fx, idv = ch("pu", "X"), ch("pk", "RGB"), ch("pd", "X"), ch("fx", "RGB"), ch("id", "X")
    dr = ch("dr", "X")
    np.savez_compressed(prefix + ".npz", pu=pu.astype(np.float16), pk=(np.clip(pk, 0, 1) * 255).astype(np.uint8),
                        pd=np.clip(pd * 127, -127, 127).astype(np.int8), fx=(np.clip(fx, 0, 1) * 255).astype(np.uint8),
                        id=np.clip(idv * 20, 0, 255).astype(np.uint8), dr=(np.clip(dr, 0, 1) * 255).astype(np.uint8))
    return secs


def read_exr(path):
    import OpenEXR
    import numpy as np
    with OpenEXR.File(path, separate_channels=True) as f:
        out = {}
        for part in f.parts:
            for name, chn in part.channels.items():
                out[name] = np.asarray(chn.pixels, dtype=np.float32)
        return out
