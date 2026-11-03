"""Film 01 draft: one Mumbai 4BHK (~2,200 sq ft carpet, 4 bedrooms, 4 bathrooms), cut open at ceiling height.

blender -b --factory-startup --python flat_4bhk.py -- <variant> <shot> <out_dir> <res_x> <res_y> <engine> <samples> [step]
  variant: neutral | vrf | avitor      shot: s1 | s2 | s3 | s5 | s6 | s8 | plate_day | plate_eve | plate_night
  engine: EEVEE | CYCLES               env: ASSETS (Poly Haven sky in $ASSETS/hdri), DEVICE=GPU on the RTX PC
Same flat both sides; only the system changes. VRF: one generic outdoor unit on the service ledge, copper gas lines to
every cassette, a geyser in each of the 4 bathrooms. AVITOR: one AVITOR + tank on the same ledge, chilled water to the
cassettes, hot water to the 4 bathrooms and the kitchen, no geysers. Floors below show each flat's own unit on its ledge.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import bpy
import bmesh
from mathutils import Vector
import avitor
import kit

argv = sys.argv[sys.argv.index("--") + 1:]
VARIANT, SHOT, OUT = argv[0], argv[1], argv[2]
RX, RY, ENGINE, SAMPLES = int(argv[3]), int(argv[4]), argv[5], int(argv[6])
STEP = int(argv[7]) if len(argv) > 7 else 1
A = os.environ.get("ASSETS", "")
FPS = 30
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
LOGO = os.path.join(REPO, "materials", "08_brand", "logos_black", "AVITOR-wordmark-R-black.svg")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
sc.render.fps = FPS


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
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8.0
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (*c0, 1)
    rp.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def glow(name, color, strength):
    """Emission-only material whose strength is keyframed (pipes, geyser elements, cassette air)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


WALL = noisy("wall", (0.84, 0.80, 0.74), (0.88, 0.85, 0.79), 3.0, 0.85)          # warm white paint
OAK = noisy("oak", (0.42, 0.29, 0.18), (0.58, 0.43, 0.28), 2.0, 0.45, (1.0, 14.0, 1.0))
MARBLE = noisy("marble", (0.74, 0.74, 0.72), (0.90, 0.90, 0.88), 6.0, 0.25)
SLAB = noisy("slab", (0.55, 0.55, 0.53), (0.65, 0.65, 0.63), 5.0, 0.8)
TOWER = noisy("tower", (0.76, 0.67, 0.54), (0.84, 0.76, 0.63), 2.0, 0.8)          # sand facade
FABRIC = mat("fabric", (0.62, 0.44, 0.16), 0.85)          # ochre
CHARCOAL = mat("charcoal", (0.07, 0.075, 0.08), 0.5)
TINT = mat("tinted_glass", (0.05, 0.12, 0.13), 0.05, 0.3)
GREEN = noisy("greenery", (0.05, 0.16, 0.04), (0.14, 0.28, 0.07), 9.0, 0.8)
OLIVE = mat("olive_cabinet", (0.20, 0.24, 0.13), 0.45)
NAVY_T = mat("throw_navy", (0.04, 0.07, 0.16), 0.9)
RUST_T = mat("throw_rust", (0.45, 0.14, 0.06), 0.9)
SAGE_T = mat("throw_sage", (0.30, 0.38, 0.28), 0.9)
CURTAIN = mat("curtain", (0.80, 0.74, 0.64), 0.95)
ACCENT = {"teal": mat("accent_teal", (0.04, 0.19, 0.20), 0.8), "sage": mat("accent_sage", (0.36, 0.44, 0.34), 0.85),
          "terracotta": mat("accent_terracotta", (0.55, 0.24, 0.14), 0.85), "dusty": mat("accent_blue", (0.24, 0.33, 0.44), 0.85),
          "ochre": mat("accent_ochre", (0.62, 0.44, 0.17), 0.85), "green_tile": mat("bath_green_tile", (0.03, 0.17, 0.12), 0.15)}
FABRIC2 = mat("fabric_dark", (0.03, 0.17, 0.17), 0.8)    # teal velvet
LINEN = mat("linen", (0.86, 0.84, 0.80), 0.95)
WALNUT = noisy("walnut", (0.16, 0.10, 0.06), (0.26, 0.17, 0.10), 3.0, 0.4, (1.0, 10.0, 1.0))
STONE = mat("counter", (0.88, 0.87, 0.84), 0.2)
PORCELAIN = mat("porcelain", (0.92, 0.92, 0.92), 0.15)
CHROME = mat("chrome", (0.8, 0.8, 0.8), 0.12, 1.0)
DARK = mat("frame", (0.03, 0.03, 0.035), 0.4, 0.6)
GLASS = mat("glass", (0.85, 0.92, 0.95), 0.02, alpha=0.18)
CASSETTE = mat("cassette", (0.93, 0.93, 0.92), 0.35)
SLAT = noisy("slat", (0.30, 0.20, 0.13), (0.40, 0.28, 0.18), 3.0, 0.6, (1.0, 1.0, 12.0))
CONCRETE = noisy("ledge_concrete", (0.50, 0.50, 0.48), (0.62, 0.61, 0.58), 8.0, 0.9)
PVC = mat("drain_pvc", (0.88, 0.88, 0.86), 0.35)
INSUL = mat("black_insulation", (0.02, 0.02, 0.022), 0.75)
ODU = mat("vrf_cabinet", (0.80, 0.79, 0.74), 0.45)
GAS = glow("gas_line", (0.72, 0.42, 1.0), 0.0)         # refrigerant lines, violet in the x-ray key (copper in life)
COLD = glow("chilled_line", (0.10, 0.45, 1.0), 0.0)
HOT = glow("hot_line", (1.0, 0.42, 0.08), 0.0)
HEATER = glow("geyser_element", (1.0, 0.12, 0.04), 0.0)
AIR = glow("cassette_air", (0.45, 0.75, 1.0), 0.0)
TANKGLOW = glow("tank_glow", (0.62, 0.62, 0.62), 0.0)
TANKGLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.42, 0.08, 1)
TANKGLOW.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
if hasattr(GLASS, "surface_render_method"):
    GLASS.surface_render_method = "BLENDED"


def box(name, mn, mx, m, parent=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(tuple(mn[i] + (v.co[i] + 0.5) * (mx[i] - mn[i]) for i in range(3)))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    C.objects.link(ob)
    ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    return ob


def cyl(name, r, depth, loc, m, axis="z", verts=32):
    rot = {"z": (0, 0, 0), "x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def tube(name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    ob = bpy.data.objects.new(name, cu)
    C.objects.link(ob)
    ob.data.materials.append(m)
    return ob


# ---------------------------------------------------------------- the flat (x 0..17, y 0..12, floor at z = 0)
H = 3.0                       # floor to ceiling; the cut is at the ceiling so we look in from above
T = 0.15                      # wall thickness
box("slab", (-0.3, -2.2, -0.30), (18.6, 12.3, 0.0), CHARCOAL)
box("floor", (0, 0, 0), (17, 12, 0.02), OAK)
BATHS = {"master": (13.5, 0.0, 17.0, 3.0), "bath2": (4.0, 6.8, 6.2, 9.2), "bath3": (4.0, 9.6, 6.2, 12.0),
         "bath4": (10.2, 10.0, 12.2, 12.0)}
for k, (x0, y0, x1, y1) in BATHS.items():
    box(f"{k}_floor", (x0, y0, 0.0), (x1, y1, 0.03), MARBLE)
box("kitchen_floor", (13.6, 6.8, 0.0), (17.0, 12.0, 0.025), MARBLE)


def wall(x0, y0, x1, y1, gaps=(), h=H, m=WALL):
    """Wall along x or y from (x0, y0) to (x1, y1) with door gaps given as (start, end) along its length."""
    horiz = abs(y1 - y0) < 1e-6
    a, b = (x0, x1) if horiz else (y0, y1)
    cuts = sorted(gaps)
    s = a
    for g0, g1 in cuts + [(b, b)]:
        if g0 > s:
            if horiz:
                box("wall", (s, y0 - T / 2, 0), (g0, y0 + T / 2, h), m)
            else:
                box("wall", (x0 - T / 2, s, 0), (x0 + T / 2, g0, h), m)
        s = g1


# exterior: glass on the front (sea side) for living and master, windows at the back for the bedrooms
wall(0, 0, 17, 0, gaps=[(0.3, 7.7), (8.4, 13.1)], h=H)
for (a, b) in ((0.3, 7.7), (8.4, 13.1)):
    box("front_glass", (a, -0.03, 0.02), (b, 0.03, H - 0.05), GLASS)
    for x in [a + i * (b - a) / 4 for i in range(5)]:
        box("mullion", (x - 0.03, -0.05, 0), (x + 0.03, 0.05, H), DARK)
box("balcony", (0.0, -2.0, -0.25), (8.0, 0.0, -0.02), SLAB)
box("balcony_rail", (0.0, -2.0, 0.0), (8.0, -1.96, 1.05), GLASS)
wall(0, 12, 17, 12, gaps=[(1.0, 3.2), (7.0, 9.4), (12.6, 13.4)], h=H)
for (a, b) in ((1.0, 3.2), (7.0, 9.4), (12.6, 13.4)):
    box("back_sill", (a, 11.93, 0), (b, 12.07, 0.8), WALL)
    box("back_glass", (a, 11.97, 0.8), (b, 12.03, 2.4), GLASS)
    box("back_lintel", (a, 11.93, 2.4), (b, 12.07, H), WALL)
wall(0, 0, 0, 12, gaps=[(7.6, 9.6)])
box("side_glass", (-0.03, 7.6, 0.8), (0.03, 9.6, 2.4), GLASS)
wall(17, 0, 17, 12, gaps=[(10.6, 11.5)])        # utility door to the service ledge
# interior
wall(0, 5.5, 13.5, 5.5, gaps=[(9.0, 10.0)])            # living is open to the foyer from x 1..8
wall(13.5, 5.5, 17, 5.5, gaps=[(14.0, 15.0)])
wall(0, 6.8, 17, 6.8, gaps=[(2.6, 3.5), (4.6, 5.4), (8.0, 8.9), (11.0, 11.9), (14.2, 15.6)])
wall(8.0, 0, 8.0, 5.5, gaps=[])
wall(13.5, 0, 13.5, 5.5, gaps=[(3.6, 4.5)])
wall(13.5, 3.0, 17, 3.0, gaps=[(15.0, 15.8)])
wall(4.0, 6.8, 4.0, 12.0, gaps=[])
wall(6.2, 6.8, 6.2, 12.0, gaps=[])
wall(4.0, 9.2, 6.2, 9.2, gaps=[])
wall(4.0, 9.6, 6.2, 9.6, gaps=[(4.4, 5.2)])
wall(10.2, 6.8, 10.2, 12.0, gaps=[])
wall(10.2, 10.0, 13.6, 10.0, gaps=[(12.4, 13.2)])
wall(12.2, 10.0, 12.2, 12.0, gaps=[])
wall(13.6, 6.8, 13.6, 12.0, gaps=[(7.2, 8.2)])
# make the wall at y = 5.5 open for the living room (remove x 0.8..7.6)
for ob in list(bpy.data.objects):
    if ob.name.startswith("wall") and ob.type == "MESH":
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        ys = {round(v.y, 2) for v in bb}
        xs = [v.x for v in bb]
        if ys <= {5.42, 5.58} and min(xs) < 1.0 and max(xs) > 7.0:
            bpy.data.objects.remove(ob)
box("wall", (0, 5.42, 0), (0.8, 5.58, H), WALL)
box("wall", (7.6, 5.42, 0), (9.0, 5.58, H), WALL)

# ---------------------------------------------------------------- finishes and furniture (real colours)
def tex(name, fallback):
    blend = os.path.join(A, "tex", name, f"{name}_1k.blend")
    return kit.material_from(blend) if A and os.path.exists(blend) else fallback


def textured(name, mn, mx, m, tile):
    ob = box(name, mn, mx, m)
    kit.world_uv(ob, tile)
    return ob


def asset(aid, loc, rot_deg=0.0, scale=1.0):
    blend = os.path.join(A, "models", aid, f"{aid}_1k.blend")
    if not (A and os.path.exists(blend)):
        return None
    return kit.append_asset(blend, C, location=loc, rot_z=math.radians(rot_deg), scale=scale, name=aid)


MARBLE_T = tex("marble_01", MARBLE)
PARQUET = tex("herringbone_parquet", OAK)
TILES = tex("large_floor_tiles_02", MARBLE)
RUG = tex("fabric_pattern_07", FABRIC)
textured("floor_marble", (0, 0, 0.0), (17, 12, 0.02), MARBLE_T, 1.6)
for name, (x0, y0, x1, y1) in (("master", (8.0, 0.0, 13.5, 5.5)), ("bed2", (0.0, 6.8, 4.0, 12.0)),
                               ("bed3", (6.2, 6.8, 10.2, 12.0)), ("bed4", (10.2, 6.8, 13.6, 10.0))):
    textured(f"floor_{name}", (x0, y0, 0.0), (x1, y1, 0.026), PARQUET, 1.2)
for k, (x0, y0, x1, y1) in BATHS.items():
    textured(f"{k}_tiles", (x0, y0, 0.0), (x1, y1, 0.032), TILES, 1.2)
# accent walls (paint on the room side of an existing wall)
for (mn, mx, key) in (((0.08, 0.2, 0.03), (0.10, 5.35, H), "teal"),                 # living
                      ((13.40, 0.1, 0.03), (13.42, 3.5, H), "sage"),                # master, behind the bed
                      ((0.08, 6.9, 0.03), (0.10, 11.9, H), "terracotta"),           # bedroom 2
                      ((6.28, 6.9, 0.03), (6.30, 11.9, H), "dusty"),                # bedroom 3
                      ((10.3, 9.90, 0.03), (13.5, 9.92, H), "ochre")):              # bedroom 4
    box(f"accent_{key}", mn, mx, ACCENT[key])
for k, (x0, y0, x1, y1) in BATHS.items():                                         # green tile shower wall
    box(f"{k}_green_tile", (x1 - 1.15, y1 - 0.095, 0.03), (x1 - 0.08, y1 - 0.075, 2.3), ACCENT["green_tile"])
# living and dining
textured("rug", (1.2, 1.0, 0.02), (4.8, 4.0, 0.034), RUG, 2.0)
if not asset("sofa_02", (3.0, 4.55, 0.02), 0):
    box("sofa_seat", (1.2, 3.9, 0.0), (4.8, 4.8, 0.45), FABRIC2)
asset("modern_arm_chair_01", (1.35, 1.5, 0.02), 150)
asset("modern_arm_chair_01", (4.65, 1.5, 0.02), 210)
asset("modern_coffee_table_01", (3.0, 2.8, 0.03), 0)
if not asset("dining_table", (6.5, 2.7, 0.02), 90):
    box("dining", (5.6, 1.6, 0.72), (7.4, 3.8, 0.76), WALNUT)
for (x, y, r) in ((5.65, 2.2, 90), (5.65, 3.2, 90), (7.35, 2.2, -90), (7.35, 3.2, -90)):
    asset("dining_chair_02", (x, y, 0.02), r)
for (x, y, aid) in ((0.55, 0.55, "potted_plant_02"), (7.45, 4.95, "potted_plant_04"), (12.95, 0.55, "potted_plant_02"),
                    (0.55, 7.35, "potted_plant_04"), (9.65, 7.35, "potted_plant_02"), (16.5, 5.0, "potted_plant_04")):
    asset(aid, (x, y, 0.02), (x * 37) % 360)
for (mn, mx) in (((0.3, 0.06, 0.02), (0.75, 0.16, H - 0.1)), ((7.25, 0.06, 0.02), (7.7, 0.16, H - 0.1)),
                 ((8.4, 0.06, 0.02), (8.85, 0.16, H - 0.1)), ((12.65, 0.06, 0.02), (13.1, 0.16, H - 0.1))):
    box("curtain", mn, mx, CURTAIN)
# bedrooms: walnut frame, white linen, a coloured throw, two pillows, side tables
for name, (x0, y0, x1, y1), head, throw in (("master", (11.2, 0.9, 13.3, 3.1), "x1", NAVY_T),
                                            ("bed2", (0.6, 9.0, 2.6, 11.8), "y1", RUST_T),
                                            ("bed3", (7.2, 9.3, 9.2, 11.8), "y1", SAGE_T),
                                            ("bed4", (10.6, 7.3, 12.4, 9.8), "y1", NAVY_T)):
    box(f"{name}_frame", (x0, y0, 0.0), (x1, y1, 0.32), WALNUT)
    box(f"{name}_mattress", (x0 + 0.04, y0 + 0.04, 0.32), (x1 - 0.04, y1 - 0.04, 0.55), LINEN)
    if head == "x1":
        box(f"{name}_head", (x1 - 0.1, y0 - 0.1, 0.0), (x1, y1 + 0.1, 1.15), WALNUT)
        box(f"{name}_throw", (x0 + 0.02, y0 + 0.02, 0.55), (x0 + 0.75, y1 - 0.02, 0.6), throw)
        for yy in (y0 + 0.55, y1 - 0.55):
            box(f"{name}_pillow", (x1 - 0.5, yy - 0.32, 0.55), (x1 - 0.15, yy + 0.32, 0.68), LINEN)
        asset("side_table_01", (x1 - 0.3, y0 - 0.45, 0.02), 0)
    else:
        box(f"{name}_head", (x0 - 0.1, y1 - 0.1, 0.0), (x1 + 0.1, y1, 1.15), WALNUT)
        box(f"{name}_throw", (x0 + 0.02, y0 + 0.02, 0.55), (x1 - 0.02, y0 + 0.75, 0.6), throw)
        for xx in (x0 + 0.5, x1 - 0.5):
            box(f"{name}_pillow", (xx - 0.32, y1 - 0.5, 0.55), (xx + 0.32, y1 - 0.15, 0.68), LINEN)
        asset("side_table_01", (x1 + 0.4, y1 - 0.35, 0.02), 0)
# kitchen: olive cabinets, stone tops, island, a vase
for (mn, mx) in (((16.35, 6.95, 0.0), (16.95, 10.4, 0.86)), ((13.75, 9.8, 0.0), (16.35, 10.4, 0.86)),
                 ((14.4, 7.6, 0.0), (15.6, 8.8, 0.86))):
    box("cabinet", mn, mx, OLIVE)
    box("worktop", (mn[0] - 0.02, mn[1] - 0.02, 0.86), (mx[0] + 0.02, mx[1] + 0.02, 0.9), STONE)
box("sink", (16.45, 9.1, 0.86), (16.85, 9.7, 0.91), CHROME)
box("upper_cabinets", (16.6, 6.95, 1.5), (16.95, 9.0, 2.3), OLIVE)
asset("ceramic_vase_02", (15.0, 8.2, 0.9), 0)
for k, (x0, y0, x1, y1) in BATHS.items():
    box(f"{k}_vanity", (x0 + 0.15, y0 + 0.15, 0.0), (x0 + 1.0, y0 + 0.65, 0.85), WALNUT)
    box(f"{k}_basin", (x0 + 0.35, y0 + 0.25, 0.85), (x0 + 0.8, y0 + 0.55, 0.92), PORCELAIN)
    cyl(f"{k}_wc", 0.2, 0.42, (x1 - 0.45, y0 + 0.45, 0.21), PORCELAIN)
    box(f"{k}_shower_glass", (x1 - 1.15, y1 - 1.2, 0.03), (x1 - 1.12, y1 - 0.15, 2.1), GLASS)
    cyl(f"{k}_shower", 0.12, 0.02, (x1 - 0.6, y1 - 0.6, 2.2), CHROME)

# ceiling cassettes (both systems use them) + their cool-air glow
CASS = {"living_a": (2.6, 2.6), "living_b": (6.0, 2.6), "master": (10.8, 2.6), "bed2": (2.0, 8.6), "bed3": (8.2, 8.6),
        "bed4": (11.6, 8.3)}
ZP = 2.80                     # pipe level, just under the (cut) ceiling
for k, (x, y) in CASS.items():
    box(f"cass_{k}", (x - 0.31, y - 0.31, ZP + 0.02), (x + 0.31, y + 0.31, ZP + 0.14), CASSETTE)
    box(f"cass_air_{k}", (x - 0.33, y - 0.33, ZP + 0.005), (x + 0.33, y + 0.33, ZP + 0.02), AIR)

# ---------------------------------------------------------------- the service ledge (east side, beside the utility)
LX0, LX1, LY0, LY1 = 17.0, 18.5, 9.2, 12.2
box("ledge_floor", (LX0, LY0, -0.30), (LX1, LY1, 0.12), CONCRETE)
box("ledge_side_a", (LX0, LY0 - 0.2, -0.3), (LX1, LY0, H + 0.3), TOWER)
box("ledge_side_b", (LX0, LY1, -0.3), (LX1, LY1 + 0.2, H + 0.3), TOWER)
box("ledge_upstand", (LX1 - 0.15, LY0, 0.12), (LX1, LY1, 0.55), CONCRETE)
for y in (LY0 + 0.25, LY1 - 0.25):              # white drain stacks
    cyl("drain", 0.055, H + 0.6, (LX0 + 0.12, y, (H + 0.6) / 2 - 0.3), PVC)
UNIT_C = Vector((17.75, 10.7, 0.12))


def tower_below():
    """The building under this floor: a few floors, each with its own unit on its own ledge."""
    box("tower_body", (-0.3, -0.3, -40.0), (18.6, 12.3, -0.31), TOWER)
    for f in range(1, 13):
        z = -3.2 * f
        box("band", (-0.32, -0.32, z - 0.05), (18.62, 12.32, z + 0.2), CHARCOAL)
        box("glass_band", (0.3, -0.34, z + 0.45), (16.5, -0.31, z + 2.75), TINT)
        box("glass_band_side", (-0.34, 0.6, z + 0.6), (-0.31, 11.4, z + 2.4), TINT)
        box("bal_slab", (0.0, -2.0, z - 0.05), (8.0, -0.32, z + 0.2), CHARCOAL)
        box("bal_rail", (0.0, -2.0, z + 0.2), (8.0, -1.96, z + 1.2), GLASS)
        box("bal_planter", (0.2, -1.9, z + 0.2), (7.8, -1.55, z + 0.62), CHARCOAL)
        box("bal_green", (0.25, -1.88, z + 0.62), (7.75, -1.57, z + 1.0), GREEN)
        box("ledge_below", (LX0, LY0, z - 0.3), (LX1, LY1, z + 0.12), CONCRETE)
        if VARIANT == "vrf":
            vrf_unit(Vector((UNIT_C.x, UNIT_C.y, z + 0.12)), simple=True)
        elif VARIANT == "avitor":
            box("avitor_below", (UNIT_C.x - 0.30, UNIT_C.y - 0.50, z + 0.12), (UNIT_C.x + 0.30, UNIT_C.y + 0.50, z + 1.39),
                avitor.materials()["panel"])


def vrf_unit(c, simple=False):
    """Generic top-discharge VRF outdoor unit (no brand): cabinet ~0.92 x 0.76 x 1.40 m, round fan bell on top."""
    w, d, h = 0.76, 0.92, 1.40
    box("vrf_cab", (c.x - w / 2, c.y - d / 2, c.z + 0.08), (c.x + w / 2, c.y + d / 2, c.z + h), ODU)
    box("vrf_base", (c.x - w / 2 - 0.02, c.y - d / 2 - 0.02, c.z), (c.x + w / 2 + 0.02, c.y + d / 2 + 0.02, c.z + 0.08), DARK)
    if simple:
        cyl("vrf_bell", 0.30, 0.22, (c.x, c.y, c.z + h + 0.11), ODU)
        return None
    box("vrf_seam", (c.x + w / 2, c.y - d / 2 + 0.01, c.z + 0.75), (c.x + w / 2 + 0.004, c.y + d / 2 - 0.01, c.z + 0.76), DARK)
    bell = cyl("vrf_bell", 0.33, 0.26, (c.x, c.y, c.z + h + 0.13), ODU, verts=64)
    cyl("vrf_bell_lip", 0.36, 0.03, (c.x, c.y, c.z + h + 0.255), ODU, verts=64)
    cyl("vrf_fan_dark", 0.30, 0.02, (c.x, c.y, c.z + h + 0.245), DARK, verts=64)
    for k in range(6):
        b = box("vrf_guard", (-0.30, -0.006, 0.0), (0.30, 0.006, 0.008), CHROME)
        b.location = (c.x, c.y, c.z + h + 0.262)
        b.rotation_euler = (0, 0, k * math.pi / 6)
    for gx in range(6):                         # side coil grilles
        x = c.x - w / 2 + 0.08 + gx * (w - 0.16) / 5
        box("vrf_grille", (x - 0.004, c.y + d / 2, c.z + 0.82), (x + 0.004, c.y + d / 2 + 0.006, c.z + h - 0.06), DARK)
    return bell


SYS = {}                      # objects whose look is animated per shot
if VARIANT == "vrf":
    vrf_unit(UNIT_C)
    # black insulated gas pair up the ledge wall and into the flat, like the site photo
    for dy in (-0.06, 0.06):
        tube("gas_insul", [(UNIT_C.x - 0.40, UNIT_C.y - 0.55 + dy, 0.4), (17.15, UNIT_C.y - 0.55 + dy, 0.4),
                           (17.15, UNIT_C.y - 0.55 + dy, ZP), (16.6, UNIT_C.y - 0.55 + dy, ZP)], 0.045, INSUL)
    # inside: copper refrigerant lines to every cassette (trunk along the passage, a branch to each room)
    entry = (16.6, UNIT_C.y - 0.55, ZP)
    trunk = [entry, (16.6, 6.15, ZP), (0.8, 6.15, ZP)]
    SYS["lines"] = [tube("gas_trunk", trunk, 0.035, GAS)]
    for k, (x, y) in CASS.items():
        SYS["lines"].append(tube(f"gas_{k}", [(x, 6.15, ZP), (x, y, ZP)], 0.028, GAS))
    # a 2 kW geyser in every bathroom
    SYS["geysers"] = []
    for k, (x0, y0, x1, y1) in BATHS.items():
        gx, gy = x1 - 0.6, y1 - 0.18
        body = cyl(f"geyser_{k}", 0.22, 0.62, (gx, gy - 0.05, 2.05), PORCELAIN, axis="z", verts=48)
        ring = cyl(f"geyser_glow_{k}", 0.225, 0.08, (gx, gy - 0.05, 1.90), HEATER, axis="z", verts=48)
        SYS["geysers"].append((body, ring))
elif VARIANT == "avitor":
    unit = avitor.build_unit(C, logo_svg=LOGO if os.path.exists(LOGO) else None,
                             location=(UNIT_C.x, UNIT_C.y - 0.05, UNIT_C.z + 0.02), rot_z=math.radians(90))
    tank = avitor.build_tank(C, (UNIT_C.x - 0.05, LY1 - 0.38, UNIT_C.z + 0.02), radius=0.30, height=1.55)
    SYS["unit"] = unit
    stubs = [Vector(s) for s in unit["stubs"]]          # hot pair upper, chilled pair lower (world space)
    # unit ↔ tank (hot loop), short and insulated
    for i, s in enumerate(stubs[:2]):
        avitor.pipe_run(C, f"hot_loop{i}", [tuple(s), (s.x, s.y - 0.12 - 0.08 * i, s.z),
                                            (UNIT_C.x - 0.5 + 0.06 * i, LY1 - 0.05, s.z), (UNIT_C.x - 0.05 + 0.06 * i, LY1 - 0.05, 0.6 + 0.2 * i)],
                        "hot", radius=0.028)
    # chilled water pair into the flat
    for i, s in enumerate(stubs[2:]):
        avitor.pipe_run(C, f"chw{i}", [tuple(s), (s.x, s.y - 0.25, s.z), (17.15, s.y - 0.25, s.z),
                                      (17.15, s.y - 0.25, ZP - 0.06 * i)], "cold", radius=0.03)
    entry = (16.6, UNIT_C.y - 0.75, ZP)
    SYS["lines"] = [tube("chw_trunk", [entry, (16.6, 6.15, ZP), (0.8, 6.15, ZP)], 0.035, COLD)]
    for k, (x, y) in CASS.items():
        SYS["lines"].append(tube(f"chw_{k}", [(x, 6.15, ZP), (x, y, ZP)], 0.028, COLD))
    # hot water from the tank to the four bathrooms and the kitchen (a second run, just below the chilled one)
    ZH = ZP - 0.18
    hot = [(16.8, LY1 - 0.4, ZH), (16.8, 6.35, ZH), (0.8, 6.35, ZH)]
    SYS["hot"] = [tube("hot_trunk", hot, 0.03, HOT)]
    for k, (x0, y0, x1, y1) in BATHS.items():
        sx, sy = x1 - 0.6, y1 - 0.6
        if k == "master":
            pts = [(15.2, 6.35, ZH), (15.2, sy, ZH), (sx, sy, ZH)]
        else:
            pts = [(sx, 6.35, ZH), (sx, sy, ZH)]
        SYS["hot"].append(tube(f"hot_{k}", pts, 0.024, HOT))
    SYS["hot"].append(tube("hot_kitchen", [(16.8, 9.4, ZH), (16.65, 9.4, ZH)], 0.024, HOT))
    tank_glow = cyl("tank_glow", 0.305, 0.9, (UNIT_C.x - 0.05, LY1 - 0.38, UNIT_C.z + 0.75), TANKGLOW)
if VARIANT != "neutral" or SHOT == "s1":
    tower_below()

# ---------------------------------------------------------------- light
w = bpy.data.worlds.new("sky")
sc.world = w
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes["Background"]
hdri = next((os.path.join(A, "hdri", f) for f in sorted(os.listdir(os.path.join(A, "hdri")))
             if f.startswith("qwantani_late_afternoon_puresky")), "") if A and os.path.isdir(os.path.join(A, "hdri")) else ""
if os.path.exists(hdri):
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(hdri)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(-36 - (-150)))   # sun from the front-left
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
else:
    bg.inputs["Color"].default_value = (0.55, 0.65, 0.8, 1)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(-30)))
    bpy.context.object.data.energy = 4.0
bpy.ops.object.light_add(type="AREA", location=(8.5, 6.0, 9.0))
fill = bpy.context.object
fill.data.energy = 1800
fill.data.size = 14
fill.data.color = (1.0, 0.95, 0.88)
LAMPS = []
for (x, y) in ((3.0, 2.8), (6.5, 2.7), (12.2, 2.0), (1.6, 9.4), (8.2, 9.6), (11.5, 8.5), (15.2, 8.3)):
    bpy.ops.object.light_add(type="POINT", location=(x, y, 2.5))
    lp = bpy.context.object
    lp.data.energy = 60
    lp.data.color = (1.0, 0.78, 0.52)
    lp.data.shadow_soft_size = 0.4
    LAMPS.append(lp)


# ---------------------------------------------------------------- animation helpers
def key_strength(m, frame, value):
    s = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    s.default_value = value
    s.keyframe_insert("default_value", frame=frame)


def key_draw(ob, f0, f1):
    """Pipe draws itself along its length between frames f0 and f1."""
    cu = ob.data
    cu.bevel_factor_mapping_end = "SPLINE"
    cu.bevel_factor_end = 0.0
    cu.keyframe_insert("bevel_factor_end", frame=f0)
    cu.bevel_factor_end = 1.0
    cu.keyframe_insert("bevel_factor_end", frame=f1)


def cam_path(keys):
    """keys: list of (frame, location, target, lens)."""
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    C.objects.link(cam)
    tgt = bpy.data.objects.new("target", None)
    C.objects.link(tgt)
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
    for ob in (cam, tgt):
        if ob.animation_data and ob.animation_data.action:
            try:
                for fc in ob.animation_data.action.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "BEZIER"
                        kp.easing = "EASE_IN_OUT"
            except AttributeError:
                pass
    sc.camera = cam
    return cam


def pipes_on(f0, f1):
    """Lines draw in and glow between f0 and f1."""
    lines = SYS.get("lines", [])
    for i, ob in enumerate(lines):
        key_draw(ob, f0 + i * 4, f0 + i * 4 + (f1 - f0))
    for m, v in ((GAS, 3.0), (COLD, 4.0)):
        key_strength(m, f0 - 1, 0.0)
        key_strength(m, f0 + 6, v)


def hot_on(f0, f1):
    for i, ob in enumerate(SYS.get("hot", [])):
        key_draw(ob, f0 + i * 5, f0 + i * 5 + (f1 - f0))
    key_strength(HOT, f0 - 1, 0.0)
    key_strength(HOT, f0 + 6, 5.0)


def geysers_on(f0, gap):
    for i, (body, ring) in enumerate(SYS.get("geysers", [])):
        body.hide_render = True
        body.keyframe_insert("hide_render", frame=0)
        body.hide_render = False
        body.keyframe_insert("hide_render", frame=f0 + i * gap)
        ring.hide_render = True
        ring.keyframe_insert("hide_render", frame=0)
        ring.hide_render = False
        ring.keyframe_insert("hide_render", frame=f0 + i * gap)
    key_strength(HEATER, f0 - 1, 0.0)
    key_strength(HEATER, f0 + 8, 6.0)


def air_on(f0):
    key_strength(AIR, f0 - 1, 0.0)
    key_strength(AIR, f0 + 15, 2.5)


# ---------------------------------------------------------------- shots
CENTER = Vector((8.5, 6.0, 0.0))
TOP_LOC, TOP_AT = (8.5, -6.5, 24.0), (8.5, 5.6, 0.0)
if SHOT == "s1":
    n = 180
    cam_path([(1, (-22, -26, 22), (8.5, 6.0, -2.0), 32), (n, (-10, -17, 15.5), (8.5, 6.0, -0.5), 32)])
elif SHOT == "s2":
    n = 240
    cam_path([(1, (24.5, 4.0, 7.5), (17.6, 10.6, 1.8), 30), (n, (22.0, 8.2, 1.9), (17.6, 10.7, 1.1), 30)])
elif SHOT == "s3":
    n = 420
    cam_path([(1, TOP_LOC, TOP_AT, 30), (n, (8.5, -4.5, 21.0), TOP_AT, 30)])
    air_on(20)
    pipes_on(45, 140)
    if VARIANT == "vrf":
        geysers_on(200, 24)
    if VARIANT == "avitor":
        hot_on(200, 280)
elif SHOT == "s5":
    n = 300
    cam_path([(1, (8.5, -4.5, 21.0), TOP_AT, 30), (n, (8.5, -3.2, 19.5), TOP_AT, 30)])
    key_strength(AIR, 1, 2.5)
    for m, v in ((GAS, 3.0), (COLD, 4.0), (HOT, 5.0)):
        key_strength(m, 1, v)
    if VARIANT == "vrf":
        geysers_on(30, 45)
    if VARIANT == "avitor":
        key_strength(TANKGLOW, 1, 0.0)
        key_strength(TANKGLOW, 40, 4.0)
elif SHOT == "s6":
    n = 300
    cam_path([(1, (22.5, 6.5, 4.6), (17.7, 10.6, 1.3), 30), (n, (21.6, 7.6, 3.6), (17.7, 10.6, 1.2), 30)])
    if VARIANT == "avitor":
        key_strength(TANKGLOW, 1, 0.0)
        key_strength(TANKGLOW, 120, 4.0)
        for ob in bpy.data.objects:
            if ob.name.endswith("_flow") and ob.data.materials:
                m = ob.data.materials[0]
                nodes = m.node_tree.nodes
                if "flow_gate" in nodes:
                    nodes["flow_gate"].inputs[1].default_value = 1.0
                    nodes["flow_emit"].inputs["Strength"].default_value = 6.0
                    loc = nodes["flow_mapping"].inputs["Location"]
                    loc.default_value = (0, 0, 0)
                    loc.keyframe_insert("default_value", frame=1)
                    loc.default_value = (-6.0, 0, 0)
                    loc.keyframe_insert("default_value", frame=n)
elif SHOT == "s8":
    n = 180
    cam_path([(1, (21.8, 7.0, 1.6), (17.75, 10.65, 0.8), 40), (n, (21.0, 9.4, 1.3), (17.75, 10.65, 0.8), 40)])
else:                          # plates for the day test: one still per time of day, same framing as s1's end
    n = 1
    cam_path([(1, (-10, -17, 15.5), (8.5, 6.0, -0.5), 32)])
    if SHOT == "plate_night":
        for lp in LAMPS:
            lp.data.energy = 140
        bg.inputs["Strength"].default_value = 0.05
        fill.data.energy = 600
        fill.data.color = (1.0, 0.75, 0.5)
    elif SHOT == "plate_eve":
        bg.inputs["Strength"].default_value = 0.4
        fill.data.color = (1.0, 0.8, 0.6)
    if VARIANT != "neutral":
        key_strength(AIR, 1, 2.5)
        for m, v in ((GAS, 3.0), (COLD, 4.0), (HOT, 5.0)):
            key_strength(m, 1, v)

sc.frame_start, sc.frame_end = 1, n
if SHOT in ("s2", "s6", "s8") and VARIANT != "neutral":
    import json
    from bpy_extras.object_utils import world_to_camera_view
    sc.render.resolution_x, sc.render.resolution_y = RX, RY
    pts = {"fan": UNIT_C + Vector((0, 0, 1.66 if VARIANT == "vrf" else 0.95)),
           "tank": Vector((UNIT_C.x - 0.05, LY1 - 0.38, 0.9))}
    track = {}
    for f in range(1, n + 1, 5):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        track[f] = {k: [round(world_to_camera_view(sc, sc.camera, v).x, 4), round(1 - world_to_camera_view(sc, sc.camera, v).y, 4)]
                    for k, v in pts.items()}
    os.makedirs(OUT, exist_ok=True)
    json.dump(track, open(os.path.join(OUT, f"{SHOT}_{VARIANT}_track.json"), "w"))

# ---------------------------------------------------------------- render
sc.render.resolution_x, sc.render.resolution_y = RX, RY
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
if ENGINE == "CYCLES":
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    if os.environ.get("DEVICE") == "GPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                if any(d.type == kind for d in prefs.devices):
                    break
            except TypeError:
                continue
        for d in prefs.devices:
            d.use = d.type == prefs.compute_device_type
        sc.cycles.device = "GPU"
else:
    sc.render.engine = "BLENDER_EEVEE"
    ee = sc.eevee
    ee.taa_render_samples = SAMPLES
    for attr, val in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True)):
        if hasattr(ee, attr):
            setattr(ee, attr, val)
sc.render.use_persistent_data = True          # keep the scene between frames (no rebuild per frame)
sc.render.image_settings.file_format = "PNG"
os.makedirs(OUT, exist_ok=True)
tag = f"{SHOT}_{VARIANT}"
if os.environ.get("FRAME"):                  # stills for checking: FRAME=120 renders just that frame
    sc.frame_set(int(os.environ["FRAME"]))
    sc.render.filepath = os.path.join(OUT, f"{tag}_f{int(os.environ['FRAME']):04d}.png")
    bpy.ops.render.render(write_still=True)
elif n == 1:
    sc.frame_set(1)
    sc.render.filepath = os.path.join(OUT, f"{tag}.png")
    bpy.ops.render.render(write_still=True)
else:
    sc.frame_step = STEP
    sc.render.filepath = os.path.join(OUT, tag, "f")
    bpy.ops.render.render(animation=True)
print("DONE", tag, n)
