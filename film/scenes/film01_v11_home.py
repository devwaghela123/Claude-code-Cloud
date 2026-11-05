"""Film 01 v11: a 3BHK flat (~1,650 sq ft) as an open-top dollhouse on a dark stage, for the "At home with AVITOR" film.

  python film01_v11_home.py -- <out.blend> <shot>     env: ASSETS (Poly Haven set for v11), ASSETS9 (v9 set), AVITOR_LOGO_SVG

Every room is its own group, so a shot can lift it out, turn it and put it back (bedroom, living, bath, kitchen).
AVITOR and its tank live in the utility area behind the kitchen (a back door, open floor). Four water pipes rise there
and run over the corridor to every room (shown in the x-ray shots). STATE vrf swaps in a VRF unit, copper gas lines to
every cassette and a geyser on each bathroom wall. Tank is drawn just smaller than the unit (Dev, 5 Nov).
Palette: graphite/umber stage, warm interiors kept dim; chilled water ice blue, hot water amber, gas copper.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Matrix, Vector
import avitor
import kit
import shots
import vrf

OUT, SHOT = sys.argv[-2], sys.argv[-1]
A = os.environ["ASSETS"]
A9 = os.environ.get("ASSETS9", A)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
M = avitor.materials()
WH = 2.1                                   # dollhouse walls, cut at model height so every room reads from above
ZP = 2.80                                  # pipe level over the rooms

SHOT_CFG = {
    # frames, state, pipes shown, x-ray ghosting, lifted room
    "open": (255, "avitor", False, False, None),
    "vrf": (240, "vrf", True, False, None),
    "utility": (300, "avitor", False, False, None),
    "home": (180, "avitor", False, False, None),
    "bedroom": (180, "avitor", False, False, "MB"),
    "living": (240, "avitor", False, False, "LIV"),
    "bath": (240, "avitor", False, False, "CB"),
    "kitchen": (210, "avitor", False, False, "KIT"),
    "xray": (360, "avitor", True, True, None),
    "split_vrf": (210, "vrf", True, True, None),
    "split_av": (210, "avitor", True, True, None),
    "safe": (330, "avitor", True, True, None),
}
N, STATE, PIPES, XRAY, LIFT = SHOT_CFG[SHOT]


def tex(name, base=A):
    return kit.material_from(f"{base}/tex/{name}/{name}_1k.blend" if os.path.exists(f"{base}/tex/{name}/{name}_1k.blend")
                             else f"{base}/tex/{name}/{name}_2k.blend")


def model(name, coll, loc, deg=0, scale=1.0):
    for base in (A, A9):
        p = f"{base}/models/{name}/{name}_1k.blend"
        if os.path.exists(p):
            h = kit.append_asset(p, coll, loc, scale=scale)
            kit.face(h, deg)
            return h
    return None


def emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def marble(name, base=(0.80, 0.79, 0.76), vein=(0.56, 0.55, 0.53), rough=0.12, scale=1.2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    pb = nt.nodes["Principled BSDF"]
    pb.inputs["Roughness"].default_value = rough
    co = nt.nodes.new("ShaderNodeTexCoord")
    warp = nt.nodes.new("ShaderNodeTexNoise")
    warp.inputs["Scale"].default_value, warp.inputs["Detail"].default_value = 1.2 * scale, 6.0
    nt.links.new(co.outputs["Object"], warp.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "VECTOR"
    mx.inputs["Factor"].default_value = 0.45
    nt.links.new(co.outputs["Object"], mx.inputs[4])
    nt.links.new(warp.outputs["Color"], mx.inputs[5])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.6 * scale
    nt.links.new(mx.outputs[1], vo.inputs["Vector"])
    vr = nt.nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].position, vr.color_ramp.elements[0].color = 0.0, (*vein, 1)
    vr.color_ramp.elements[1].position, vr.color_ramp.elements[1].color = 0.035, (*base, 1)
    nt.links.new(vo.outputs["Distance"], vr.inputs["Fac"])
    nt.links.new(vr.outputs["Color"], pb.inputs["Base Color"])
    return m


def linear_keys(idb):
    ad = getattr(idb, "animation_data", None)
    act = ad.action if ad else None
    if not act:
        return
    curves = list(getattr(act, "fcurves", []) or [])
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                curves += list(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


# ---------------------------------------------------------------- materials (dim, warm, real)
paint = avitor.mat_basic("wall_paint", (0.52, 0.50, 0.47), rough=0.85)
wall_cut = avitor.mat_basic("wall_cut", (0.72, 0.70, 0.66), rough=0.7)            # the cut top of every wall
floor_marble = marble("floor_marble")
floor_wood = tex("wood_floor")
terrazzo = tex("terrazzo_tiles")
bath_marble = marble("bath_marble", base=(0.84, 0.83, 0.80), vein=(0.60, 0.59, 0.57), rough=0.10, scale=1.4)
walnut = avitor.mat_basic("walnut", (0.20, 0.12, 0.07), rough=0.4)
linen = avitor.mat_basic("linen", (0.86, 0.85, 0.82), rough=0.85)
fabric = avitor.mat_basic("fabric_sand", (0.48, 0.41, 0.33), rough=0.9)
brass = avitor.mat_basic("brass", (0.70, 0.52, 0.30), rough=0.3, metal=1.0)
blackm = avitor.mat_basic("frame_black", (0.02, 0.02, 0.022), rough=0.3, metal=0.6)
glass = kit.glass_material()
ceilm = avitor.mat_basic("ceiling_white", (0.80, 0.79, 0.77), rough=0.75)
quartz = avitor.mat_basic("quartz", (0.86, 0.85, 0.83), rough=0.18)
sage = avitor.mat_basic("lacquer_sage", (0.30, 0.36, 0.32), rough=0.35)
ceramic = avitor.mat_basic("ceramic", (0.92, 0.92, 0.91), rough=0.15)
satin = avitor.mat_powder("tank_shell", (0.80, 0.80, 0.79), rough=0.35)          # light powder-coat: reads on a dark stage
screed = avitor.mat_basic("screed", (0.40, 0.39, 0.37), rough=0.9)
upvc = avitor.mat_basic("upvc_white", (0.86, 0.86, 0.84), rough=0.35)

# ---------------------------------------------------------------- the stage: a dark plinth on a graphite-umber cyclorama
stage_m = bpy.data.materials.new("stage")
stage_m.use_nodes = True
snt = stage_m.node_tree
sb = snt.nodes["Principled BSDF"]
sb.inputs["Roughness"].default_value = 0.6
gco = snt.nodes.new("ShaderNodeTexCoord")
gsep = snt.nodes.new("ShaderNodeSeparateXYZ")
snt.links.new(gco.outputs["Object"], gsep.inputs["Vector"])
gmr = snt.nodes.new("ShaderNodeMapRange")
gmr.inputs["From Min"].default_value, gmr.inputs["From Max"].default_value = -2.0, 14.0
snt.links.new(gsep.outputs["Z"], gmr.inputs["Value"])
grp = snt.nodes.new("ShaderNodeValToRGB")
grp.color_ramp.elements[0].color = (0.050, 0.043, 0.038, 1)                   # warm umber at the floor
grp.color_ramp.elements[1].color = (0.016, 0.017, 0.020, 1)                   # graphite up the wall
snt.links.new(gmr.outputs["Result"], grp.inputs["Fac"])
snt.links.new(grp.outputs["Color"], sb.inputs["Base Color"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(7.8, 6.0, -0.36))
cyc = bpy.context.object
cyc.name = "cyclorama"
cyc.scale = (120, 120, 1)
cyc.data.materials.append(stage_m)
bpy.ops.mesh.primitive_cylinder_add(radius=40, depth=60, location=(7.8, 6.0, 26.0), vertices=96)
wallc = bpy.context.object
wallc.name = "cyclorama_wall"
wallc.data.materials.append(stage_m)
for p in wallc.data.polygons:
    p.use_smooth = True
wallc.modifiers.new("flip", "SOLIDIFY").thickness = 0.2
plinth_m = avitor.mat_basic("plinth", (0.06, 0.05, 0.045), rough=0.45)
kit.slab("plinth", C, (-0.8, -2.6, -0.36), (16.4, 12.8, -0.02), plinth_m)

# ---------------------------------------------------------------- rooms
ROOMS = {}


def own(ob, root):
    mw = ob.matrix_world.copy()
    ob.parent = root
    ob.matrix_world = mw


def room(key, x0, y0, x1, y1, floor_m, wall_m=paint, doors=(), glass_sides=(), light=1.0, low=()):
    """Floor, four walls (with door gaps and glass sides), a warm light; all owned by one root at the room's centre."""
    root = bpy.data.objects.new(f"room_{key}", None)
    C.objects.link(root)
    root.location = ((x0 + x1) / 2, (y0 + y1) / 2, 0)
    bpy.context.view_layer.update()
    obs = [kit.slab(f"{key}_floor", C, (x0, y0, -0.02), (x1, y1, 0.0), floor_m, tile=1.6)]
    T = 0.06
    sides = {"S": (x0, y0, x1, y0 + T, "x"), "N": (x0, y1 - T, x1, y1, "x"), "W": (x0, y0, x0 + T, y1, "y"), "E": (x1 - T, y0, x1, y1, "y")}
    for sname, (a0, b0, a1, b1, ax) in sides.items():
        wh = 1.05 if sname in low else WH
        if sname in glass_sides:
            obs.append(kit.slab(f"{key}_glass", C, (a0, b0, 0.0), (a1, b1, WH), glass))
            continue
        gaps = sorted([d for d in doors if d[0] == sname], key=lambda d: d[1])
        cur = a0 if ax == "x" else b0
        end = a1 if ax == "x" else b1
        for _, pos, width in gaps + [(sname, end, 0.0)]:
            s0, s1 = cur, pos - width / 2 if width else end
            if s1 - s0 > 0.02:
                mn = (s0, b0, 0.0) if ax == "x" else (a0, s0, 0.0)
                mx = (s1, b1, wh) if ax == "x" else (a1, s1, wh)
                obs.append(kit.slab(f"{key}_wall_{sname}", C, mn, mx, wall_m, tile=2.4))
                cmn = (mn[0], mn[1], wh - 0.004)
                obs.append(kit.slab(f"{key}_wallcut_{sname}", C, cmn, (mx[0], mx[1], wh + 0.002), wall_cut))
            if width and wh > 2.1:
                mn = (pos - width / 2, b0, 2.1) if ax == "x" else (a0, pos - width / 2, 2.1)
                mx = (pos + width / 2, b1, wh) if ax == "x" else (a1, pos + width / 2, wh)
                obs.append(kit.slab(f"{key}_lintel_{sname}", C, mn, mx, wall_m))
            cur = pos + width / 2
    bpy.ops.object.light_add(type="AREA", location=((x0 + x1) / 2, (y0 + y1) / 2, WH - 0.15))
    L = bpy.context.object
    L.data.shape, L.data.size, L.data.size_y = "RECTANGLE", (x1 - x0) * 0.7, (y1 - y0) * 0.7
    L.data.energy, L.data.color = 9 * (x1 - x0) * (y1 - y0) * light, (1.0, 0.80, 0.58)
    L.visible_camera = L.visible_glossy = False
    obs.append(L)
    for ob in obs:
        own(ob, root)
    ROOMS[key] = root
    return root


def put(name, key, loc, deg=0, scale=1.0):
    h = model(name, C, loc, deg, scale)
    if h is not None:
        own(h, ROOMS[key])
    return h


def boxr(name, key, mn, mx, mat, bevel=0.006):
    ob = avitor.box(name, C, mn, mx, mat, bevel=bevel)
    own(ob, ROOMS[key])
    return ob


def cylr(name, key, r, d, loc, rot, mat, verts=32, bevel=0.0):
    ob = avitor.cyl(name, C, r, d, loc, rot, mat, verts=verts, bevel=bevel)
    own(ob, ROOMS[key])
    return ob


room("LIV", 0.0, 0.0, 8.5, 5.6, floor_marble, doors=(("N", 6.4, 1.2),), glass_sides=("S",))
room("MB", 8.6, 0.0, 15.6, 4.9, floor_wood, doors=(("N", 10.2, 0.9),), glass_sides=("S",))
room("EB", 12.8, 5.0, 15.6, 7.6, floor_marble, bath_marble, doors=(("W", 6.3, 0.8),))
room("B2", 0.0, 5.7, 4.1, 9.8, floor_wood, doors=(("E", 6.2, 0.9),))
room("B3", 4.2, 6.7, 8.0, 9.8, floor_wood, doors=(("S", 5.0, 0.9),))
room("CB", 8.1, 6.7, 10.2, 9.8, floor_marble, bath_marble, doors=(("S", 9.1, 0.8),))
room("KIT", 10.3, 7.7, 15.6, 9.8, floor_marble, doors=(("S", 11.5, 1.0), ("N", 11.2, 0.9)))
room("COR", 4.2, 5.7, 12.7, 6.6, floor_marble, doors=(("W", 6.15, 0.8), ("N", 5.0, 0.9), ("N", 9.1, 0.8), ("N", 11.5, 1.6), ("S", 6.4, 1.2), ("S", 10.2, 0.9), ("E", 6.15, 0.8)), light=0.6)
room("UTIL", 10.3, 9.9, 15.6, 12.4, terrazzo, wall_m=screed, doors=(("S", 11.2, 0.9),), light=0.55, low=("N", "W"))   # open-air back area

# balcony in front of the living room and the master bedroom
kit.slab("balcony", C, (0.0, -1.8, -0.06), (15.6, 0.0, -0.02), terrazzo, tile=1.2)
kit.slab("bal_glass", C, (0.0, -1.80, -0.02), (15.6, -1.78, 1.05), glass)
kit.slab("bal_rail", C, (0.0, -1.81, 1.05), (15.6, -1.77, 1.09), avitor.mat_basic("rail_steel", (0.70, 0.71, 0.73), 0.25, 1.0))

# ---------------------------------------------------------------- furnishing
# living + dining
put("sofa_02", "LIV", (1.6, 3.0, 0.0), 90)
put("modern_arm_chair_01", "LIV", (4.2, 1.6, 0.0), 230)
put("modern_coffee_table_01", "LIV", (2.8, 3.0, 0.0), 0)
put("Shelf_01", "LIV", (0.25, 0.9, 0.0), 90)
put("potted_plant_02", "LIV", (0.5, 5.1, 0.0))
put("potted_plant_04", "LIV", (8.0, 0.4, 0.0))
put("WoodenTable_03", "LIV", (6.4, 3.6, 0.0), 90)
for dx in (-0.55, 0.55):
    for dy, deg in ((-0.55, 0), (0.55, 180)):
        put("dining_chair_02", "LIV", (6.4 + dx, 3.6 + dy, 0.0), deg)
boxr("rug_liv", "LIV", (1.9, 1.6, 0.0), (4.4, 4.4, 0.012), avitor.mat_basic("rug", (0.42, 0.38, 0.33), 0.95), bevel=0.004)
# master bedroom
bx0, bx1 = 11.2, 13.2
boxr("headboard", "MB", (bx0 - 0.25, 4.70, 0.0), (bx1 + 0.25, 4.84, 1.25), fabric, bevel=0.03)
boxr("bed_base", "MB", (bx0, 2.65, 0.12), (bx1, 4.70, 0.42), walnut, bevel=0.02)
boxr("mattress", "MB", (bx0 + 0.02, 2.67, 0.42), (bx1 - 0.02, 4.68, 0.62), linen, bevel=0.05)
boxr("duvet", "MB", (bx0 - 0.03, 2.62, 0.58), (bx1 + 0.03, 4.05, 0.68), linen, bevel=0.05)
boxr("throw", "MB", (bx0 - 0.04, 2.90, 0.66), (bx1 + 0.04, 3.20, 0.70), avitor.mat_basic("throw", (0.24, 0.27, 0.30), 0.9), bevel=0.02)
for x in (bx0 + 0.5, bx1 - 0.5):
    boxr("pillow", "MB", (x - 0.36, 4.30, 0.60), (x + 0.36, 4.60, 0.80), linen, bevel=0.07)
for x in (bx0 - 0.6, bx1 + 0.1):
    boxr("side_table", "MB", (x, 4.25, 0.0), (x + 0.5, 4.70, 0.52), walnut, bevel=0.01)
    cylr("lamp", "MB", 0.13, 0.22, (x + 0.25, 4.47, 0.74), (0, 0, 0), emit(f"shade_{x}", (1.0, 0.74, 0.48), 2.2), verts=40)
for i in range(30):
    x = 9.0 + i * 0.2
    boxr("slat", "MB", (x, 4.84, 0.0), (x + 0.10, 4.87, 2.05), walnut, bevel=0.003)
put("mid_century_lounge_chair", "MB", (9.6, 1.2, 0.0), 40) or put("modern_arm_chair_01", "MB", (9.6, 1.2, 0.0), 40)
boxr("mb_rug", "MB", (10.3, 1.6, 0.0), (14.1, 3.6, 0.012), avitor.mat_basic("rug2", (0.50, 0.47, 0.42), 0.95), bevel=0.004)
# bedrooms 2 and 3
for key, (x0, y0, x1, y1) in (("B2", (0.5, 7.3, 2.3, 9.4)), ("B3", (5.0, 7.7, 6.8, 9.6))):
    boxr("bed", key, (x0, y0, 0.12), (x1, y1, 0.55), linen, bevel=0.05)
    boxr("headboard", key, (x0 - 0.1, y1, 0.0), (x1 + 0.1, y1 + 0.1, 1.1), fabric, bevel=0.03)
    boxr("throw", key, (x0 - 0.02, y0 + 0.3, 0.53), (x1 + 0.02, y0 + 0.65, 0.58), avitor.mat_basic(f"throw_{key}", (0.30, 0.34, 0.40), 0.9), bevel=0.02)
put("decorative_book_set_01", "B2", (3.5, 6.2, 0.0))
put("potted_plant_04", "B3", (7.6, 7.1, 0.0))
# common bathroom (lifted in "bath"): walk-in rain shower, vanity, basin, no geyser on the AVITOR side
boxr("vanity", "CB", (8.20, 6.85, 0.42), (8.75, 8.0, 0.86), walnut)
boxr("vanity_top", "CB", (8.18, 6.83, 0.86), (8.78, 8.02, 0.89), quartz)
cylr("basin", "CB", 0.19, 0.13, (8.48, 7.42, 0.955), (0, 0, 0), ceramic, verts=64, bevel=0.03)
cylr("spout", "CB", 0.011, 0.30, (8.22, 7.42, 1.04), (0, 0, 0), brass, verts=24)
boxr("mirror", "CB", (8.16, 6.95, 1.10), (8.18, 7.90, 1.90), avitor.mat_basic("mirror", (0.9, 0.9, 0.9), 0.03, 1.0), bevel=0.004)
kit.slab("cb_glass", C, (8.95, 8.55, 0.0), (10.15, 8.56, 2.0), glass)
own(bpy.data.objects["cb_glass"], ROOMS["CB"])
boxr("rain_head", "CB", (9.40, 9.05, 2.08), (9.70, 9.35, 2.10), brass, bevel=0.003)
boxr("rain_arm", "CB", (9.53, 9.20, 2.08), (9.57, 9.74, 2.10), brass, bevel=0.002)
boxr("mixer", "CB", (9.50, 9.74, 1.00), (9.60, 9.75, 1.22), brass, bevel=0.003)
# kitchen: a run of sage units, quartz top, sink and pull-down tap, a cassette above
boxr("k_units", "KIT", (10.4, 9.12, 0.10), (15.5, 9.74, 0.88), sage)
boxr("k_top", "KIT", (10.4, 9.10, 0.88), (15.5, 9.76, 0.92), quartz)
boxr("k_sink", "KIT", (12.8, 9.22, 0.72), (13.5, 9.62, 0.925), M["steel"], bevel=0.01)
black_tap = avitor.mat_basic("tap_black", (0.03, 0.03, 0.035), 0.35, 0.6)
cylr("k_tap", "KIT", 0.02, 0.32, (13.15, 9.70, 1.08), (0, 0, 0), black_tap, verts=24)
tap_arc = avitor.poly_tube("k_tap_arc", C, avitor.rounded_path([(13.15, 9.70, 1.22), (13.15, 9.70, 1.40), (13.15, 9.46, 1.40), (13.15, 9.46, 1.28)], 0.08), 0.013, black_tap)
own(tap_arc, ROOMS["KIT"])
boxr("k_upper", "KIT", (10.4, 9.40, 1.55), (15.5, 9.76, 2.05), sage)
boxr("k_island_stool", "KIT", (14.2, 8.0, 0.0), (14.6, 8.4, 0.65), walnut)
# ensuite: a basin and shower glass (so it reads as a bathroom from above)
boxr("eb_vanity", "EB", (14.9, 5.1, 0.42), (15.5, 6.0, 0.86), walnut)
cylr("eb_basin", "EB", 0.17, 0.12, (15.2, 5.55, 0.94), (0, 0, 0), ceramic, verts=48, bevel=0.03)
kit.slab("eb_glass", C, (12.9, 6.5, 0.0), (14.2, 6.51, 2.0), glass)
own(bpy.data.objects["eb_glass"], ROOMS["EB"])
# utility area: back door from the kitchen, open floor, a drain, a tap
boxr("u_drain", "UTIL", (11.0, 11.6, 0.0), (11.3, 11.9, 0.004), M["steel"], bevel=0)

# ---------------------------------------------------------------- cassettes (in each room's ceiling, z = 2.62)
CASS = {"LIV1": (2.7, 3.0), "LIV2": (6.2, 2.3), "MB": (11.2, 2.0), "B2": (2.0, 7.6), "B3": (6.0, 8.1), "KIT": (12.0, 8.55)}


def cassette(key, room_key, cx, cy, z=2.62, w=1.18, d=0.465, lit=False):
    parts = [avitor.box(f"cas_{key}", C, (cx - w / 2, cy - d / 2, z - 0.025), (cx + w / 2, cy + d / 2, z), ceilm, bevel=0.005),
             avitor.box(f"cas_slot_{key}", C, (cx - w / 2 + 0.08, cy - d / 2 + 0.07, z - 0.029), (cx + w / 2 - 0.08, cy - d / 2 + 0.16, z - 0.025),
                        emit(f"cas_glow_{key}", (0.35, 0.72, 1.0), 2.5 if lit else 0.0) if lit else M["dark"], bevel=0.001),
             avitor.box(f"cas_body_{key}", C, (cx - w / 2 + 0.06, cy - d / 2 + 0.02, z), (cx + w / 2 - 0.06, cy + d / 2 - 0.02, z + 0.17),
                        avitor.mat_basic("cas_body", (0.55, 0.56, 0.57), 0.45, 0.3), bevel=0.004)]
    for p in parts:
        own(p, ROOMS[room_key])
    return parts


CAS_ROOM = {"LIV1": "LIV", "LIV2": "LIV", "MB": "MB", "B2": "B2", "B3": "B3", "KIT": "KIT"}
show_cassettes = PIPES or LIFT in ("MB", "KIT")
if show_cassettes:
    for k, (cx, cy) in CASS.items():
        cassette(k, CAS_ROOM[k], cx, cy, lit=(SHOT in ("safe", "xray", "split_av", "bedroom", "kitchen") and STATE == "avitor"))

# lifted rooms get their false ceiling back, floating above them, so the cassette reads in place
if LIFT == "MB":
    x0, y0, x1, y1 = (8.6, 0.0, 15.6, 4.9)
    ceil = kit.slab(f"{LIFT}_ceiling", C, (x0 + 0.06, y0 + 0.06, 2.64), (x1 - 0.06, y1 - 0.06, 2.66), ceilm)   # floats 0.5 m over the cut walls
    own(ceil, ROOMS[LIFT])

# ---------------------------------------------------------------- the machine in the utility area
RIG_LOC = Vector((13.6, 11.15, 0.0))
if STATE == "avitor":
    STAND_H, SC = 0.32, 1.0
    before = set(bpy.data.objects)
    avitor.build_stand(C, 0.0, 0.0, 1.25, 0.72, height=STAND_H, block_mat=screed)
    unit = avitor.build_unit(C, logo_svg=os.environ["AVITOR_LOGO_SVG"], location=(0, 0, STAND_H))
    stubs = [Vector(v) for v in unit["stubs"]]
    TR, TH = 0.30, 1.30                          # tank just smaller than the unit on its stand (unit 0.99 x 0.60 x 1.27 + 0.32)
    kit.slab("tank_pad", C, (-1.45, -0.38, 0), (-0.75, 0.32, 0.06), screed, tile=2.0, bevel=0.008)
    tank = avitor.build_tank(C, location=(-1.10, -0.03, 0.06), radius=TR, height=TH)
    for ob in tank.children:
        if ob.name.startswith(("TK_body", "TK_dome")):
            ob.data.materials.clear()
            ob.data.materials.append(satin)
    tk = Vector((-1.10 + TR + 0.06, 0, 0))
    for k, st in enumerate(stubs[:2]):
        end = Vector((tk.x, st.y, st.z))
        avitor.cyl("TK_fit", C, 0.024, 0.07, (end.x - 0.035, st.y, st.z), (0, math.pi / 2, 0), M["steel"], bevel=0.003)
        avitor.pipe_run(C, f"tank_hot_{k}", [st, end], "hot", clamp_every=10)
    rig = bpy.data.objects.new("avitor_rig", None)
    C.objects.link(rig)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not rig:
            ob.parent = rig
    rig.location = RIG_LOC
    rig.rotation_euler = (0, 0, math.pi)          # fan to the open air (north), tank to the west
    bpy.context.view_layer.update()
    W = rig.matrix_world
    cold_src = [W @ v for v in stubs[2:]]
    hot_src = [W @ Vector((-1.10, 0.30, z)) for z in (0.40, 0.70)]
else:
    vrig, vst = vrf.build_vrf_unit(C, (RIG_LOC.x, RIG_LOC.y, 0.10), rot_z=math.pi)
    kit.slab("vrf_plinth", C, (RIG_LOC.x - 0.55, RIG_LOC.y - 0.48, 0.0), (RIG_LOC.x + 0.55, RIG_LOC.y + 0.48, 0.10), screed, bevel=0.006)
    cold_src = vst
    hot_src = []
    # a geyser on each bathroom wall, its lamp on
    gm = avitor.mat_powder("geyser_shell", (0.92, 0.92, 0.90), rough=0.25)
    lamp = emit("geyser_lamp", (1.0, 0.25, 0.05), 8.0)
    for key, (gx, gy, rz) in (("CB", (10.0, 7.4, 0.0)), ("EB", (13.0, 7.1, 0.0))):
        g = avitor.cyl(f"geyser_{key}", C, 0.19, 0.60, (gx, gy, 2.15), (math.pi / 2, 0, 0), gm, verts=48, bevel=0.06)
        own(g, ROOMS[key])
        l_ = avitor.cyl(f"geyser_lamp_{key}", C, 0.012, 0.006, (gx - 0.19, gy - 0.2, 2.15), (0, math.pi / 2, 0), lamp, verts=16)
        own(l_, ROOMS[key])
        bpy.ops.object.light_add(type="POINT", location=(gx - 0.3, gy, 2.15))
        gl = bpy.context.object
        gl.data.energy, gl.data.color, gl.data.shadow_soft_size = 6, (1.0, 0.3, 0.08), 0.1
        own(gl, ROOMS[key])

# ---------------------------------------------------------------- pipes (only in the shots that show them)
RISER = Vector((12.0, 10.25, 0.0))
COR_Y = (6.02, 6.12, 6.22, 6.32)                  # corridor lanes: chilled supply, chilled return, hot supply, hot return
if PIPES:
    if STATE == "avitor":
        lanes = [("cold", cold_src[0], COR_Y[0]), ("cold", cold_src[1], COR_Y[1]), ("hot", hot_src[0], COR_Y[2]), ("hot", hot_src[1], COR_Y[3])]
    else:
        lanes = [("gas", cold_src[0], COR_Y[0]), ("gas", cold_src[1], COR_Y[1])]
    for k, (kind, st, ly) in enumerate(lanes):
        rx = RISER.x - 0.30 + 0.12 * k
        pts = [st, Vector((st.x, RISER.y + 0.2, st.z)), Vector((rx, RISER.y + 0.2, st.z)), Vector((rx, RISER.y + 0.2, ZP + 0.04 * k)),
               Vector((rx, ly, ZP + 0.04 * k)), Vector((4.6, ly, ZP + 0.04 * k))]
        r = 0.030 if kind != "gas" else (0.016, 0.026)[k]
        avitor.pipe_run(C, f"main_{k}", pts, kind, radius=r, clamp_every=1.2, flow=kind != "gas")
    # branches to the cassettes (chilled, or gas on a VRF) and, on AVITOR, hot water to the bathrooms, kitchen and floor
    copper = avitor.mat_basic("copper_bare", (0.80, 0.42, 0.24), rough=0.28, metal=1.0)
    for name, (cx, cy) in CASS.items():
        for k in range(2):
            kind = "cold" if STATE == "avitor" else "gas"
            ox = -0.12 + 0.24 * k
            pts = [Vector((cx + ox, COR_Y[k], ZP + 0.04 * k)), Vector((cx + ox, cy, ZP + 0.04 * k)), Vector((cx + ox, cy, 2.80))]
            avitor.pipe_run(C, f"br_{name}_{k}", pts, kind, radius=0.016, clamp_every=2.0, flow=kind != "gas")
            if STATE == "vrf":
                avitor.cyl("brazed", C, 0.026, 0.07, (cx + ox, COR_Y[k], ZP + 0.04 * k), (math.pi / 2, 0, 0), copper, verts=24, bevel=0.003)
    if STATE == "avitor":
        HOT = {"CB": (9.55, 9.6), "EB": (13.6, 6.9), "KIT": (13.15, 9.6), "FLOOR": (7.4, 4.8)}
        for name, (hx, hy) in HOT.items():
            for k in range(2):
                ox = -0.06 + 0.12 * k
                pts = [Vector((hx + ox, COR_Y[2 + k], ZP + 0.08 + 0.04 * k)), Vector((hx + ox, hy, ZP + 0.08 + 0.04 * k)), Vector((hx + ox, hy, 1.2 if name != "FLOOR" else 0.05))]
                avitor.pipe_run(C, f"hw_{name}_{k}", pts, "hot", radius=0.014, clamp_every=2.0)
    for x in (5.5, 7.0, 8.5, 10.0, 11.5):          # hangers over the corridor
        avitor.box("hanger", C, (x - 0.02, 5.95, ZP - 0.055), (x + 0.02, 6.40, ZP - 0.035), M["galv"], bevel=0.002)

# the warm-floor loop under part of the living room (shown in "living", "xray", "safe")
if STATE == "avitor" and (LIFT == "LIV" or PIPES):
    loop, x, d = [], 3.2, 1
    while x <= 7.2:
        loop += [Vector((x, 1.0 if d > 0 else 4.4, -0.012)), Vector((x, 4.4 if d > 0 else 1.0, -0.012))]
        x += 0.32
        d = -d
    pr = avitor.pipe_run(C, "floor_loop", [Vector((7.4, 4.8, -0.012))] + loop, "hot", radius=0.012, clamp_every=0.5)
    for o in pr:
        own(o, ROOMS["LIV"])
    if LIFT == "LIV":                                 # cut the floor open over the loop (a window in the marble)
        lf = bpy.data.objects["LIV_floor"]
        cutter = avitor.box("floor_cutter", C, (3.0, 0.8, -0.05), (7.5, 4.6, 0.05), screed, bevel=0)
        mod = lf.modifiers.new("open", "BOOLEAN")
        mod.object, mod.operation = cutter, "DIFFERENCE"
        cutter.hide_render = cutter.hide_viewport = True
        own(cutter, ROOMS["LIV"])
        board = kit.slab("liv_board", C, (3.0, 0.8, -0.03), (7.5, 4.6, -0.026), avitor.mat_basic("insulation", (0.55, 0.62, 0.70), 0.7))
        own(board, ROOMS["LIV"])
        for o in [bpy.data.objects[n] for n in ("rug_liv",) if n in bpy.data.objects]:
            o.hide_render = True

# ---------------------------------------------------------------- water in the lifted bathroom and kitchen
def water_rods(name, key, origin, size, n, length, r):
    import random
    random.seed(len(name))
    m = bpy.data.materials.new(name + "_water")
    m.use_nodes = True
    nt = m.node_tree
    wb = nt.nodes["Principled BSDF"]
    wb.inputs["Base Color"].default_value = (0.93, 0.97, 1.0, 1)
    wb.inputs["Roughness"].default_value = 0.03
    wb.inputs["IOR"].default_value = 1.33
    wb.inputs["Transmission Weight"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    co = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (40.0, 40.0, 2.5)
    nt.links.new(co.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rg = nt.nodes.new("ShaderNodeValToRGB")
    rg.color_ramp.elements[0].position, rg.color_ramp.elements[1].position = 0.48, 0.58
    nt.links.new(nz.outputs["Fac"], rg.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(rg.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(wb.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    for f, z in ((1, 0.0), (301, 30.0)):
        mp.inputs["Location"].default_value[2] = z
        mp.inputs["Location"].keyframe_insert("default_value", index=2, frame=f)
    linear_keys(nt)
    for i in range(n):
        ln = length * random.uniform(0.92, 1.0)
        rod = avitor.cyl(f"{name}_{i}", C, r * random.uniform(0.7, 1.3), ln,
                         (origin[0] + random.uniform(-1, 1) * size, origin[1] + random.uniform(-1, 1) * size, origin[2] - ln / 2), (0, 0, 0), m, verts=8)
        rod.visible_shadow = False
        own(rod, ROOMS[key])


if LIFT == "CB":
    water_rods("rain", "CB", (9.55, 9.20, 2.07), 0.12, 80, 2.03, 0.0017)
    water_rods("basin_w", "CB", (8.34, 7.42, 1.18), 0.004, 8, 0.24, 0.002)
    # the hot line in the opened shower wall: a short amber run into the mixer
    hw = avitor.pipe_run(C, "cb_wall_hot", [Vector((9.55, 9.78, 2.05)), Vector((9.55, 9.78, 1.12))], "hot", radius=0.014, clamp_every=3)
    for o in hw:
        own(o, ROOMS["CB"])
if LIFT == "KIT":
    water_rods("tap_w", "KIT", (13.15, 9.46, 1.27), 0.005, 10, 0.50, 0.0022)
if LIFT == "MB":                                     # cool air sliding out of the cassette slot: faint blue sheets
    air = bpy.data.materials.new("cool_air")
    air.use_nodes = True
    ant = air.node_tree
    ant.nodes.remove(ant.nodes["Principled BSDF"])
    em = ant.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.45, 0.75, 1.0, 1)
    em.inputs["Strength"].default_value = 0.6
    trn = ant.nodes.new("ShaderNodeBsdfTransparent")
    tco = ant.nodes.new("ShaderNodeTexCoord")
    sep = ant.nodes.new("ShaderNodeSeparateXYZ")
    ant.links.new(tco.outputs["Generated"], sep.inputs["Vector"])
    fade = ant.nodes.new("ShaderNodeMath")
    fade.operation = "POWER"
    fade.inputs[1].default_value = 2.0
    ant.links.new(sep.outputs["Z"], fade.inputs[0])
    mul = ant.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.35
    ant.links.new(fade.outputs[0], mul.inputs[0])
    mx = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(mul.outputs[0], mx.inputs["Fac"])
    ant.links.new(trn.outputs[0], mx.inputs[1])
    ant.links.new(em.outputs[0], mx.inputs[2])
    ant.links.new(mx.outputs[0], ant.nodes["Material Output"].inputs["Surface"])
    cx, cy = CASS["MB"]
    for i in range(3):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(cx, cy - 0.40 - 0.35 * i, 2.35 - 0.25 * i))
        sh = bpy.context.object
        sh.scale = (0.95, 0.30, 1)
        sh.rotation_euler = (math.radians(-35 - 8 * i), 0, 0)
        sh.data.materials.append(air)
        sh.visible_shadow = False
        own(sh, ROOMS["MB"])

# ---------------------------------------------------------------- safe mode: every cooled room glows faintly blue; one pauses
if SHOT == "safe":
    glowm = {}
    for key, (x0, y0, x1, y1) in {"LIV": (0.0, 0.0, 8.5, 5.6), "MB": (8.6, 0.0, 15.6, 4.9), "B2": (0.0, 5.7, 4.1, 9.8),
                                   "B3": (4.2, 6.7, 8.0, 9.8), "KIT": (10.3, 7.7, 15.6, 9.8)}.items():
        m = emit(f"cool_{key}", (0.30, 0.62, 1.0), 0.0)   # a gentle tint, peaking at 0.10
        glowm[key] = m
        kit.slab(f"cool_{key}", C, (x0 + 0.08, y0 + 0.08, 0.02), (x1 - 0.08, y1 - 0.08, 0.025), m)
        es = m.node_tree.nodes["Emission"].inputs["Strength"]
        if key == "B3":                           # B3's unit needs fixing: it turns amber, pauses, the rest stay cool
            m.node_tree.nodes["Emission"].inputs["Color"].default_value = (0.30, 0.62, 1.0, 1)
            for f, v in ((1, 0.0), (40, 0.10), (110, 0.10), (130, 0.0)):
                es.default_value = v
                es.keyframe_insert("default_value", frame=f)
            am = emit("pause_B3", (1.0, 0.55, 0.15), 0.0)
            kit.slab("pause_B3", C, (x0 + 0.08, y0 + 0.08, 0.026), (x1 - 0.08, y1 - 0.08, 0.03), am)
            ae = am.node_tree.nodes["Emission"].inputs["Strength"]
            for f, v in ((1, 0.0), (112, 0.0), (130, 0.22), (170, 0.12), (330, 0.12)):
                ae.default_value = v
                ae.keyframe_insert("default_value", frame=f)
        else:
            for f, v in ((1, 0.0), (40, 0.10), (330, 0.10)):
                es.default_value = v
                es.keyframe_insert("default_value", frame=f)

# ---------------------------------------------------------------- x-ray: rooms turn to dark glass, pipes and machine stay solid
if XRAY:
    ghost = bpy.data.materials.new("ghost")
    ghost.use_nodes = True
    gt = ghost.node_tree
    gt.nodes.remove(gt.nodes["Principled BSDF"])
    tr = gt.nodes.new("ShaderNodeBsdfTransparent")
    df = gt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (0.20, 0.19, 0.18, 1)
    lw = gt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.4
    mx = gt.nodes.new("ShaderNodeMixShader")
    gt.links.new(lw.outputs["Facing"], mx.inputs["Fac"])
    gt.links.new(tr.outputs[0], mx.inputs[1])
    gt.links.new(df.outputs[0], mx.inputs[2])
    gt.links.new(mx.outputs[0], gt.nodes["Material Output"].inputs["Surface"])
    floor_dark = avitor.mat_basic("floor_dark", (0.10, 0.095, 0.09), rough=0.6)
    keep = ("cas", "cool_", "pause_", "geyser")
    for root in ROOMS.values():
        for ob in root.children_recursive:
            if ob.type != "MESH" or ob.name.startswith(keep):
                continue
            mat = floor_dark if "_floor" in ob.name else ghost
            for i in range(len(ob.material_slots)):
                ob.material_slots[i].material = mat
            if not ob.material_slots:
                ob.data.materials.append(mat)
        for ob in root.children_recursive:
            if ob.type == "LIGHT":
                ob.data.energy *= 0.35

# ---------------------------------------------------------------- lift-out animation: up, a slow turn, back down
if LIFT:
    root = ROOMS[LIFT]
    if LIFT in ("CB", "KIT"):                            # small rooms open their camera-side walls (a cutaway) while lifted
        for ob in root.children:
            if ob.name.startswith((f"{LIFT}_wall_S", f"{LIFT}_wall_W", f"{LIFT}_wallcut_S", f"{LIFT}_wallcut_W", f"{LIFT}_lintel_S", f"{LIFT}_lintel_W")):
                ob.hide_render = True
    rise = {"MB": 3.4, "LIV": 3.4, "CB": 3.6, "KIT": 3.6}[LIFT]
    p0 = root.location.copy()
    keys = ((1, 0.0, 0.0), (36, 1.0, 0.0), (N - 36, 1.0, 1.0), (N, 0.0, 1.0))
    for f, up, turn in keys:
        root.location = p0 + Vector((0, 0, rise * up))
        root.rotation_euler = (0, 0, math.radians(-28 * turn))
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- the stage lights: a soft warm key, a cool rim, low fill
for loc, rot, size, energy, col in (((-4.0, -10.0, 14.0), (52, 0, -30), 10.0, 5200, (1.0, 0.86, 0.70)),
                                    ((20.0, 18.0, 10.0), (-60, 0, 140), 8.0, 2600, (0.55, 0.68, 1.0)),
                                    ((7.8, 5.0, 16.0), (0, 0, 0), 16.0, 900, (1.0, 0.92, 0.82))):
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.rotation_euler = tuple(math.radians(a) for a in rot)
    L.data.size, L.data.energy, L.data.color = size, energy, col
    L.visible_camera = L.visible_glossy = False
world = bpy.data.worlds.new("v11_world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.012, 0.014, 1)
sc.world = world

shots.render_defaults(sc, samples=64)
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.exposure = -0.35                    # dim: nothing blown out (Dev)
for nm, k in (("FLOW_hot", 4.0), ("FLOW_cold", 2.6)):
    if nm in bpy.data.materials:
        nt = bpy.data.materials[nm].node_tree
        nt.nodes["flow_gate"].inputs[1].default_value = 1.0
        nt.nodes["flow_emit"].inputs["Strength"].default_value = k
        mp = nt.nodes["flow_mapping"]
        for f, v in ((1, 0.0), (361, -3.4)):
            mp.inputs["Location"].default_value[0] = v
            mp.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)
        linear_keys(nt)

# ---------------------------------------------------------------- cameras
CX, CY = 7.8, 5.6                                    # the flat's centre
LIFT_AT = {"MB": (12.1, 2.45, 3.4), "LIV": (4.25, 2.8, 3.4), "CB": (9.15, 8.25, 3.6), "KIT": (12.95, 8.75, 3.6)}


def orbit(r, z, a0, a1, tz=0.4, lens=32, target=(CX, CY)):
    pos = lambda e: Vector((target[0] + r * math.cos(math.radians(a0 + (a1 - a0) * e)), target[1] + r * math.sin(math.radians(a0 + (a1 - a0) * e)), z))
    tgt = lambda e: Vector((target[0], target[1], tz))
    return pos, tgt, lens


CAMS = {
    "open": orbit(17.0, 17.0, -118, -92, lens=30),
    "vrf": orbit(14.0, 14.5, -40, -15, lens=30, target=(11.5, 8.5)),
    "home": orbit(17.0, 18.0, -95, -72, lens=30),
    "xray": orbit(19.0, 15.0, -110, -60, lens=30),
    "split_vrf": orbit(19.0, 16.0, -85, -78, lens=30),
    "split_av": orbit(19.0, 16.0, -85, -78, lens=30),
    "safe": (lambda e: Vector((CX + 1.5 * math.sin(e * 1.2), CY - 3.0 - 1.0 * e, 24.0 - 1.5 * e)), lambda e: Vector((CX, CY, 0.0)), 28),
    "utility": (lambda e: Vector((10.6 + 0.8 * e, 16.2 - 1.6 * e, 3.4 - 0.7 * e)), lambda e: Vector((13.2, 11.0, 0.75)), 32),
}
if LIFT:
    lx, ly, lz = LIFT_AT[LIFT]
    ox, oy, oz = {"MB": (-4.0, -7.5, 2.3), "LIV": (-4.0, -7.5, 4.6), "CB": (-1.7, -3.9, 4.5), "KIT": (-1.4, -3.7, 4.6)}[LIFT]
    CAMS[SHOT] = (lambda e, lx=lx, ly=ly, lz=lz: Vector((lx + ox * (1 - 0.15 * e), ly + oy * (1 - 0.12 * e), lz + oz - 0.2 * e)),
                  lambda e, lx=lx, ly=ly, lz=lz: Vector((lx, ly, lz + (0.9 if LIFT != "KIT" else 0.6))), 26)
pos_fn, tgt_fn, lens = CAMS[SHOT]
shots.camera_shot(sc, C, f"v11_{SHOT}", 1, N, pos_fn, tgt_fn, lens, 8.0, drift=0.004)
sc.frame_start, sc.frame_end = 1, N
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
