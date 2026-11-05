"""Film 01 v9: one Mumbai high-rise 4BHK, built fresh (no sets from earlier films).

Living room with a full glass wall onto the flat's balcony, the city at night beyond. AVITOR and its tank do not sit on
the balcony: they live in the flat's own HVAC service shaft beside it (Dev, 5 Nov), a concrete niche behind a full-height
aluminium louvre screen on the facade, reached through a flush service door from the balcony. Proportions follow the
Hong Kong BD guideline for AC platforms (screen >= 70 % open, <= 50 mm thick; 400 mm working space in front, 300 mm at the
sides; docs/research/2026-11-05_hvac_service_shafts.md). Four water pipes rise inside the shaft, pass through the wall
into the living-room false ceiling (chilled pair to a 1-way linear cassette, hot pair on to the bathrooms). A cut-open patch of
floor shows the warm-floor loop fed by the same hot water. Sizes from the consultant drawings
(docs/research/2026-11-04_hvac_drawings_and_render.md); copper and UPVC pipes (Dev).

python film01_v9_flat.py -- <out.blend> <shot: see SHOTS>     env STATE=avitor|vrf     env: ASSETS (fresh Poly Haven set), AVITOR_LOGO_SVG
Built and rendered with bpy 5.2.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector
import avitor
import kit
import shots
import vrf

OUT, SHOT = sys.argv[-2], sys.argv[-1]
STATE = os.environ.get("STATE", "avitor")          # avitor | vrf (the same flat, the other system)
A = os.environ["ASSETS"]
MD = f"{A}/models"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
M = avitor.materials()

def tex(name):
    return kit.material_from(f"{A}/tex/{name}/{name}_2k.blend")

def polished_floor():
    """Large-format polished Italian-marble tiles (1.2 x 0.6 m), the floor of a premium Mumbai flat: soft veins, a fine joint."""
    m = bpy.data.materials.new("polished_marble")
    m.use_nodes = True
    nt = m.node_tree
    pb = nt.nodes["Principled BSDF"]
    pb.inputs["Roughness"].default_value = 0.09
    co = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value = 0.9, 9.0
    wv.inputs["Detail"].default_value, wv.inputs["Detail Roughness"].default_value = 8.0, 0.62
    nt.links.new(co.outputs["Object"], wv.inputs["Vector"])
    vr = nt.nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].position, vr.color_ramp.elements[0].color = 0.0, (0.62, 0.60, 0.58, 1)
    vr.color_ramp.elements[1].position, vr.color_ramp.elements[1].color = 0.25, (0.86, 0.84, 0.81, 1)
    nt.links.new(wv.outputs["Fac"], vr.inputs["Fac"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 1.2, 0.6
    br.inputs["Mortar Size"].default_value = 0.0025
    br.inputs["Mortar"].default_value = (0.30, 0.28, 0.26, 1)
    nt.links.new(co.outputs["Object"], br.inputs["Vector"])
    nt.links.new(vr.outputs["Color"], br.inputs["Color1"])
    nt.links.new(vr.outputs["Color"], br.inputs["Color2"])
    nt.links.new(br.outputs["Color"], pb.inputs["Base Color"])
    return m

marble = polished_floor()
plaster = tex("white_plaster_02")
patio = tex("large_floor_tiles_02")
ceiling = avitor.mat_basic("ceiling_white", (0.80, 0.79, 0.77), rough=0.75)
gyp = avitor.mat_basic("gypsum", (0.80, 0.79, 0.77), rough=0.8)
black = avitor.mat_basic("frame_black", (0.02, 0.02, 0.022), rough=0.3, metal=0.6)
screed = avitor.mat_basic("screed", (0.42, 0.41, 0.39), rough=0.9)
board = avitor.mat_basic("insulation_board", (0.62, 0.70, 0.78), rough=0.7)
cut = avitor.mat_basic("cut_edge", (0.95, 0.62, 0.30), rough=0.6)
upvc = avitor.mat_basic("upvc_white", (0.86, 0.86, 0.84), rough=0.35)
glass = kit.glass_material()

def linear_keys(idblock):
    """Make every keyframe on an ID linear (works with Blender 5 layered actions and older flat ones)."""
    ad = getattr(idblock, "animation_data", None)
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

# ---------------------------------------------------------------- the flat: living room + deck
RX0, RX1, RY0, RY1 = 0.0, 7.0, 0.0, 5.5          # living room
DY1 = 8.6                                       # deck runs from the glass to the railing
ZF, TF, ZT = 2.75, 0.0125, 3.0                  # false ceiling, board, structural slab
GX1 = 5.2                                       # glass wall from x=0 to 5.2, solid wall beyond (the shaft is behind it)
SX0, SX1 = 5.20, 5.35                            # shaft side wall (balcony face, shaft face); the shaft runs to the right wall
T = 0.2
# floor with a cut-open patch for the warm-floor loop
FH = (1.15, 3.15, 0.65, 1.75)                   # x0, x1, y0, y1 of the opening
fx0, fx1, fy0, fy1 = FH
for mn, mx in (((RX0, RY0, -0.012), (fx0, RY1, 0)), ((fx1, RY0, -0.012), (RX1, RY1, 0)),
               ((fx0, RY0, -0.012), (fx1, fy0, 0)), ((fx0, fy1, -0.012), (fx1, RY1, 0))):
    kit.slab("floor_tile", C, mn, mx, marble, tile=1.6)
kit.slab("screed", C, (RX0, RY0, -0.07), (RX1, RY1, -0.012), screed, tile=2.0)
kit.slab("subfloor", C, (RX0 - T, RY0 - T, -0.4), (RX1 + T, DY1 + T, -0.07), screed, tile=2.0)
# cut the screed open too: an inner box shows the loop lying on its insulation board
kit.slab("hole_floor", C, (fx0, fy0, -0.070), (fx1, fy1, -0.066), board)
for mn, mx in (((fx0 - 0.004, fy0, -0.07), (fx0, fy1, 0.0)), ((fx1, fy0, -0.07), (fx1 + 0.004, fy1, 0.0)),
               ((fx0, fy0 - 0.004, -0.07), (fx1, fy0, 0.0)), ((fx0, fy1, -0.07), (fx1, fy1 + 0.004, 0.0))):
    kit.slab("floor_cut", C, mn, mx, cut)
# the screed and tile are removed only inside the hole: carve the screed slab with a boolean
hole = avitor.box("floor_hole_cutter", C, (fx0, fy0, -0.08), (fx1, fy1, 0.01), screed, bevel=0)
scr = bpy.data.objects["screed"]
mod = scr.modifiers.new("hole", "BOOLEAN")
mod.object, mod.operation = hole, "DIFFERENCE"
hole.hide_render = hole.hide_viewport = True
# walls
kit.slab("wall_left", C, (RX0 - T, RY0, 0), (RX0, RY1, ZT), plaster, tile=2.5)
kit.slab("wall_back", C, (RX0, RY0 - T, 0), (RX1, RY0, ZT), plaster, tile=2.5)
kit.slab("wall_right", C, (RX1, RY0, 0), (RX1 + T, RY1 + 0.2, ZT), plaster, tile=2.5)
kit.slab("wall_front_solid", C, (GX1, RY1, 0), (RX1, RY1 + 0.2, ZT), plaster, tile=2.5)
kit.slab("ceiling_slab", C, (RX0 - T, RY0 - T, ZT), (RX1 + T, DY1 + T, ZT + T), ceiling)
# glass wall with slim black frames
kit.slab("glass_head", C, (RX0, RY1, ZF), (GX1, RY1 + 0.2, ZT), ceiling)
kit.slab("glass", C, (RX0, RY1 + 0.09, 0.0), (GX1, RY1 + 0.11, ZF), glass)
for i in range(5):
    x = RX0 + i * GX1 / 4
    kit.slab("mullion", C, (x - 0.025, RY1 + 0.07, 0.0), (x + 0.025, RY1 + 0.13, ZF), black, bevel=0.003)
kit.slab("transom", C, (RX0, RY1 + 0.07, ZF - 0.04), (GX1, RY1 + 0.13, ZF), black)
# false ceiling with the cut-open window over the pipe bundle
HX0, HX1, HY0, HY1 = 4.15, RX1, 3.25, RY1
for mn, mx in (((RX0, RY0, ZF), (HX0, RY1, ZF + TF)), ((HX0, RY0, ZF), (RX1, HY0, ZF + TF))):
    kit.slab("false_ceiling", C, mn, mx, gyp)
for mn, mx in (((HX0 - 0.003, HY0, ZF), (HX0, HY1, ZF + TF)), ((HX0, HY0 - 0.003, ZF), (HX1, HY0, ZF + TF))):
    kit.slab("ceiling_cut", C, mn, mx, cut)
# cove light along the false-ceiling edge by the glass, recessed downlights
kit.slab("cove", C, (RX0 + 0.1, RY1 - 0.06, ZF - 0.012), (HX0 - 0.1, RY1 - 0.03, ZF - 0.002), emit("cove_led", (1.0, 0.78, 0.55), 9.0))
for (x, y) in ((1.2, 1.2), (3.0, 1.2), (1.2, 3.4), (3.0, 3.4), (5.4, 1.2), (5.6, 2.6)):
    bpy.ops.object.light_add(type="AREA", location=(x, y, ZF - 0.01))
    L = bpy.context.object
    L.data.shape, L.data.size, L.data.energy, L.data.color = "DISK", 0.10, 70, (1.0, 0.78, 0.55)
    avitor.cyl("downlight", C, 0.045, 0.006, (x, y, ZF - 0.002), (0, 0, 0), emit(f"dl_{x}_{y}", (1.0, 0.85, 0.65), 4.0), verts=32)

# deck: tiles, glass balustrade with a steel top rail, side wall, soffit
kit.slab("deck", C, (RX0, RY1 + 0.11, -0.03), (RX1, DY1, 0.0), patio, tile=1.4)
kit.slab("deck_edge", C, (RX0 - 0.3, DY1, -0.4), (RX1 + 0.2, DY1 + 0.08, 0.0), plaster, tile=2.0)
kit.slab("rail_glass", C, (RX0, DY1 - 0.02, 0.0), (SX0, DY1 - 0.008, 1.05), glass)
kit.slab("rail_top", C, (RX0, DY1 - 0.035, 1.05), (SX0, DY1 + 0.005, 1.09), avitor.mat_basic("rail_steel", (0.75, 0.76, 0.78), 0.25, 1.0), bevel=0.004)
kit.slab("deck_soffit", C, (RX0, RY1 + 0.2, ZT - 0.01), (RX1, DY1, ZT), avitor.mat_basic("soffit", (0.30, 0.29, 0.28), rough=0.85))
kit.slab("deck_wall_left", C, (RX0 - T, RY1, 0.0), (RX0, DY1, ZT), plaster, tile=2.5)
kit.append_asset(f"{MD}/planter_box_02/planter_box_02_1k.blend", C, (1.0, DY1 - 0.55, 0.0), rot_z=0.0)
bpy.ops.object.light_add(type="AREA", location=(2.6, 7.1, ZT - 0.05))
dl = bpy.context.object
dl.data.shape, dl.data.size, dl.data.size_y, dl.data.energy, dl.data.color = "RECTANGLE", 2.4, 1.8, 35, (1.0, 0.82, 0.62)

# ---------------------------------------------------------------- the HVAC service shaft beside the balcony
# A corner shaft: louvre screens on the two outside faces (north and east), so the unit's fan blows straight out of the
# building and fresh air comes in round it. Service door from the balcony opens onto the working space behind the unit.
shaft_paint = avitor.mat_basic("shaft_paint", (0.50, 0.50, 0.49), rough=0.85)
anod = avitor.mat_basic("louvre_anodised", (0.045, 0.045, 0.05), rough=0.38, metal=0.85)
door_mat = avitor.mat_basic("service_door", (0.11, 0.11, 0.115), rough=0.45, metal=0.5)
SY0 = RY1 + 0.2                                  # shaft runs from the flat's outer wall to the facade
DOOR_Y0, DOOR_Y1, DOOR_H = 6.95, 7.80, 2.10
for mn, mx in (((SX0, RY1 + 0.11, 0.0), (SX1, DOOR_Y0, ZT)), ((SX0, DOOR_Y1, 0.0), (SX1, DY1, ZT)),
               ((SX0, DOOR_Y0, DOOR_H), (SX1, DOOR_Y1, ZT))):
    kit.slab("shaft_wall", C, mn, (SX0 + 0.05, mx[1], mx[2]), plaster, tile=2.5)          # balcony face: the flat's plaster
    kit.slab("shaft_wall_in", C, (SX0 + 0.05, mn[1], mn[2]), mx, shaft_paint, tile=2.5)   # shaft face: plain service paint
kit.slab("shaft_floor", C, (SX1, SY0, 0.0), (RX1, DY1 - 0.02, 0.006), screed, tile=2.0)
trap = avitor.mat_basic("trap", (0.25, 0.25, 0.25), 0.4, 0.8)
kit.slab("floor_trap", C, (SX1 + 0.08, SY0 + 0.08, 0.006), (SX1 + 0.23, SY0 + 0.23, 0.009), trap)
# door frame and a flush charcoal leaf (closed: it opens out onto the balcony)
for mn, mx in (((SX0 - 0.02, DOOR_Y0 - 0.04, 0.0), (SX0 + 0.01, DOOR_Y0, DOOR_H + 0.04)),
               ((SX0 - 0.02, DOOR_Y1, 0.0), (SX0 + 0.01, DOOR_Y1 + 0.04, DOOR_H + 0.04)),
               ((SX0 - 0.02, DOOR_Y0, DOOR_H), (SX0 + 0.01, DOOR_Y1, DOOR_H + 0.04))):
    avitor.box("door_frame", C, mn, mx, door_mat, bevel=0.002)
avitor.box("door_leaf", C, (SX0 - 0.01, DOOR_Y0 + 0.005, 0.005), (SX0 + 0.04, DOOR_Y1 - 0.005, DOOR_H - 0.005), door_mat, bevel=0.003)
avitor.box("door_pull", C, (SX0 - 0.04, DOOR_Y1 - 0.12, 0.85), (SX0 - 0.01, DOOR_Y1 - 0.10, 1.25), M["steel"], bevel=0.004)

def louvre_screen(name, a0, a1, along_x):
    """Full-height horizontal aluminium blades, 12 deg tilt, 120 mm pitch: ~80 % open in elevation (HK BD: >= 70 %)."""
    bm = bmesh.new()
    z = 0.08
    while z < ZT - 0.06:
        for v in bmesh.ops.create_cube(bm, size=1.0)["verts"]:
            if along_x:
                co = Matrix.Rotation(math.radians(-12), 3, "X") @ Vector((v.co.x * (a1 - a0), v.co.y * 0.090, v.co.z * 0.006))
                v.co = co + Vector(((a0 + a1) / 2, DY1 - 0.045, z))
            else:
                co = Matrix.Rotation(math.radians(12), 3, "Y") @ Vector((v.co.x * 0.090, v.co.y * (a1 - a0), v.co.z * 0.006))
                v.co = co + Vector((RX1 + 0.045, (a0 + a1) / 2, z))
        z += 0.12
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    C.objects.link(ob)
    me.materials.append(anod)

louvre_screen("louvre_north", SX1 + 0.05, RX1, True)
louvre_screen("louvre_east", SY0, DY1 - 0.05, False)
for x0 in (SX1, RX1 - 0.05):
    avitor.box("louvre_post", C, (x0, DY1 - 0.10, 0.0), (x0 + 0.05, DY1, ZT), anod, bevel=0.002)
avitor.box("louvre_post", C, (RX1, SY0, 0.0), (RX1 + 0.10, SY0 + 0.05, ZT), anod, bevel=0.002)
avitor.box("louvre_post", C, (RX1, DY1 - 0.10, 0.0), (RX1 + 0.10, DY1, ZT), anod, bevel=0.002)
# the stack's drain riser, a power isolator and a cool LED batten
avitor.cyl("drain_riser", C, 0.055, ZT + 0.4, (SX1 + 0.12, DY1 - 0.25, ZT / 2), (0, 0, 0), upvc, verts=32)
avitor.box("isolator", C, (SX1, 8.05, 1.30), (SX1 + 0.03, 8.25, 1.55), avitor.mat_basic("isolator", (0.82, 0.82, 0.80), 0.4), bevel=0.004)
avitor.box("isolator_handle", C, (SX1 + 0.03, 8.12, 1.40), (SX1 + 0.05, 8.18, 1.47), avitor.mat_basic("isolator_red", (0.6, 0.05, 0.04), 0.4), bevel=0.003)
kit.slab("batten", C, (SX1 + 0.28, 6.4, ZT - 0.045), (SX1 + 0.34, 8.0, ZT - 0.01), emit("batten_led", (0.92, 0.96, 1.0), 6.0))
bpy.ops.object.light_add(type="AREA", location=(SX1 + 0.31, 7.2, ZT - 0.05))
bt = bpy.context.object
bt.data.shape, bt.data.size, bt.data.size_y, bt.data.energy, bt.data.color = "RECTANGLE", 0.06, 1.6, 45, (0.92, 0.96, 1.0)
bt.visible_camera = bt.visible_glossy = False

ZP = 2.86
CAS = (3.42, 4.60, 3.77, 4.23)                  # 1-way linear cassette, panel 1180 x 465 (1.5 TR)
if STATE == "avitor":
    # ---------------------------------------------------------------- AVITOR, stand and tank in the shaft
    # Fan face to the east louvres (100 mm gap), working space behind it by the door, tank at the south end.
    STAND_H, SC = 0.32, 1.22
    before = set(bpy.data.objects)
    avitor.build_stand(C, 0.0, 0.0, 1.25, 0.72, height=STAND_H, block_mat=screed)
    unit = avitor.build_unit(C, logo_svg=os.environ["AVITOR_LOGO_SVG"], location=(0, 0, STAND_H))
    kit.slab("tank_pad", C, (-1.6, -0.4, 0), (-0.9, 0.3, 0.08), screed, tile=2.0, bevel=0.008)
    stubs = [Vector(v) for v in unit["stubs"]]
    tank = avitor.build_tank(C, location=(-1.25, -0.05, 0.08))
    satin = avitor.mat_basic("tank_satin", (0.78, 0.79, 0.80), rough=0.22, metal=1.0)
    for ob in tank.children:
        if ob.name.startswith(("TK_body", "TK_dome")):
            ob.data.materials.clear()
            ob.data.materials.append(satin)
    tk = Vector((-1.25 + 0.22 + 0.06, 0, 0))
    for k, st in enumerate(stubs[:2]):                                    # unit <-> tank, straight and parallel
        end = Vector((tk.x, st.y, st.z))
        avitor.cyl("TK_fit", C, 0.024, 0.07, (end.x - 0.035, st.y, st.z), (0, math.pi / 2, 0), M["steel"], bevel=0.003)
        avitor.pipe_run(C, f"tank_hot_{k}", [st, end], "hot", clamp_every=10)
    for k, z in enumerate((0.42, 0.72)):                                  # the house's hot supply / return leave the tank's back
        avitor.cyl("TK_house_fit", C, 0.022, 0.06, (-1.25, 0.25, z), (math.pi / 2, 0, 0), M["steel"], bevel=0.003)
    rig = bpy.data.objects.new("equipment_rig", None)
    C.objects.link(rig)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not rig:
            ob.parent = rig
    RIG = Vector((6.44, 7.55, 0.0))
    rig.location, rig.rotation_euler, rig.scale = RIG, (0, 0, math.pi / 2), (SC, SC, SC)
    bpy.context.view_layer.update()
    W = rig.matrix_world
    cold_stubs = [W @ v for v in stubs[2:]]
    tank_house = [W @ Vector((-1.25, 0.28, z)) for z in (0.42, 0.72)]
    print("COLD STUBS", [tuple(round(c, 2) for c in v) for v in cold_stubs], "TANK HOUSE", [tuple(round(c, 2) for c in v) for v in tank_house])

    # ---------------------------------------------------------------- the four-pipe bundle: up the shaft -> through the wall -> living-room plenum
    XH = (6.88, 6.76)       # hot pair nearest the right wall in the plenum
    XC = (6.12, 6.25)       # chilled pair on the cassette side, so it turns off to the cassette without crossing
    for k, st in enumerate(cold_stubs):             # out of the unit's tank side, across under the tank link, up, then into the flat
        yk = 6.60 + 0.10 * k
        yt = 4.12 - 0.12 * k
        pts = [st, Vector((st.x, yk, st.z)), Vector((XC[k], yk, st.z)), Vector((XC[k], yk, ZP)),
               Vector((XC[k], yt, ZP)), Vector((CAS[1] + 0.02, yt, ZP)), Vector((CAS[1] - 0.05, yt, ZF + TF + 0.11))]
        avitor.pipe_run(C, f"chw_{k}", pts, "cold", radius=0.030, clamp_every=1.5)
    for k, st in enumerate(tank_house):             # out of the tank's back, up the shaft wall, over the tank, into the flat
        yk, zk = 5.95 + 0.16 * k, 2.50 + 0.12 * k
        pts = [st, Vector((5.98, st.y, st.z)), Vector((5.98, yk, st.z)), Vector((5.98, yk, zk)),
               Vector((XH[k], yk, zk)), Vector((XH[k], yk, ZP)), Vector((XH[k], 0.8, ZP))]
        avitor.pipe_run(C, f"hw_{k}", pts, "hot", radius=0.026, clamp_every=1.5)
    # hangers: strut channel under the bundle and threaded rods to the slab every 1.5 m in the plenum
    for y in (5.2, 3.65):
        avitor.box("strut", C, (6.05, y - 0.02, ZP - 0.058), (6.95, y + 0.02, ZP - 0.034), M["galv"], bevel=0.002)
        for x in (6.07, 6.93):
            avitor.cyl("rod", C, 0.005, ZT - (ZP - 0.058), (x, y, (ZT + ZP - 0.058) / 2), (0, 0, 0), M["galv"], verts=12)
    # wall sleeves where the bundle passes through the solid wall
    for x in XH + XC:
        avitor.cyl("sleeve", C, 0.045, 0.22, (x, RY1 + 0.1, ZP), (math.pi / 2, 0, 0), upvc, verts=32)
else:
    # ------------------------------------------------------------ the same shaft with a VRF instead (like-for-like)
    # A plain top-discharge VRF outdoor unit; two refrigerant lines (liquid + gas), insulated, rise in the shaft and run
    # through the same wall into every ceiling, with bare brazed copper joints where they branch.
    vrig, vstubs = vrf.build_vrf_unit(C, (6.42, 7.55, 0.12), rot_z=-math.pi / 2)   # service side to the door, coil to the louvres
    kit.slab("vrf_plinth", C, (5.90, 7.05, 0.006), (6.94, 8.05, 0.12), screed, tile=2.0, bevel=0.006)
    copper = avitor.mat_basic("copper_bare", (0.80, 0.42, 0.24), rough=0.28, metal=1.0)
    XG = (6.12, 6.25)                                     # same lanes as AVITOR's chilled pair
    for k, st in enumerate(vstubs):
        yk = 6.60 + 0.10 * k
        yt = 4.12 - 0.12 * k
        r = (0.020, 0.030)[k]
        pts = [st, Vector((st.x, yk, st.z)), Vector((XG[k], yk, st.z)), Vector((XG[k], yk, ZP)),
               Vector((XG[k], 0.8, ZP))]
        avitor.pipe_run(C, f"ref_{k}", pts, "gas", radius=r, clamp_every=1.5, flow=False)   # gas: nothing to see
        br = [Vector((XG[k], yt, ZP)), Vector((CAS[1] + 0.02, yt, ZP)), Vector((CAS[1] - 0.05, yt, ZF + TF + 0.11))]
        avitor.pipe_run(C, f"ref_branch_{k}", br, "gas", radius=r * 0.8, clamp_every=1.5, flow=False)
        for y in (yt, 2.2):                               # brazed branch joints, bare copper, at each tee
            avitor.cyl("brazed_joint", C, r + 0.008, 0.09, (XG[k], y, ZP), (math.pi / 2, 0, 0), copper, verts=32, bevel=0.003)
        avitor.cyl("brazed_joint", C, r * 0.8 + 0.008, 0.08, (XG[k] - 0.07, yt, ZP), (0, math.pi / 2, 0), copper, verts=32, bevel=0.003)
    for y in (5.2, 3.65):
        avitor.box("strut", C, (6.05, y - 0.02, ZP - 0.058), (6.35, y + 0.02, ZP - 0.034), M["galv"], bevel=0.002)
        for x in (6.07, 6.33):
            avitor.cyl("rod", C, 0.005, ZT - (ZP - 0.058), (x, y, (ZT + ZP - 0.058) / 2), (0, 0, 0), M["galv"], verts=12)
    for x in XG:
        avitor.cyl("sleeve", C, 0.045, 0.22, (x, RY1 + 0.1, ZP), (math.pi / 2, 0, 0), upvc, verts=32)

# the linear cassette (panel, slot, louvre, body above the board) and its UPVC condensate drain
cx0, cx1, cy0, cy1 = CAS
avitor.box("cas_panel", C, (cx0, cy0, ZF - 0.025), (cx1, cy1, ZF), ceiling, bevel=0.005)
avitor.box("cas_slot", C, (cx0 + 0.08, cy0 + 0.07, ZF - 0.029), (cx1 - 0.08, cy0 + 0.16, ZF - 0.025), M["dark"], bevel=0.001)
avitor.box("cas_louvre", C, (cx0 + 0.09, cy0 + 0.075, ZF - 0.036), (cx1 - 0.09, cy0 + 0.155, ZF - 0.029), ceiling, bevel=0.002)
avitor.box("cas_grille", C, (cx0 + 0.08, cy0 + 0.22, ZF - 0.028), (cx1 - 0.08, cy1 - 0.03, ZF - 0.025), avitor.mat_basic("cas_grille", (0.62, 0.62, 0.60), 0.6), bevel=0.001)
avitor.box("cas_body", C, (cx0 + 0.06, cy0 + 0.02, ZF + TF), (cx1 - 0.06, cy1 - 0.02, ZF + TF + 0.169), avitor.mat_basic("cas_body", (0.55, 0.56, 0.57), 0.45, 0.3), bevel=0.004)
avitor.poly_tube("condensate", C, avitor.rounded_path([(cx1 - 0.04, cy1 - 0.08, ZF + TF + 0.03), (6.50, cy1 - 0.08, ZF + TF + 0.03),
                                                       (6.50, SY0 + 0.15, ZF + TF + 0.03), (SX1 + 0.155, SY0 + 0.15, ZF + TF + 0.03),
                                                       (SX1 + 0.155, SY0 + 0.15, 0.03)], 0.06), 0.011, upvc)   # down the shaft to its floor trap
bpy.ops.object.light_add(type="AREA", location=(5.6, 4.4, ZT - 0.04))
pl = bpy.context.object
pl.data.shape, pl.data.size, pl.data.size_y, pl.data.energy, pl.data.color = "RECTANGLE", 2.4, 2.0, 30, (1.0, 0.86, 0.72)

# ---------------------------------------------------------------- the warm-floor loop in the cut-open patch
loop_pts, x, step, d = [], fx0 + 0.12, 0.22, 1
yA, yB = fy0 + 0.12, fy1 - 0.12
loop_pts.append(Vector((fx0 - 0.4, yA, -0.055)))
while x <= fx1 - 0.1:
    loop_pts += [Vector((x, yA if d > 0 else yB, -0.055)), Vector((x, yB if d > 0 else yA, -0.055))]
    x += step
    d = -d
loop_pts.append(Vector((fx1 + 0.4, loop_pts[-1].y, -0.055)))
avitor.pipe_run(C, "floor_loop", [tuple(p) for p in loop_pts], "hot", radius=0.010, clamp_every=0.35)

# ---------------------------------------------------------------- furniture (fresh Poly Haven set)
def put(name, loc, deg, scale=1.0):
    return kit.face(kit.append_asset(f"{MD}/{name}/{name}_1k.blend", C, loc, scale=scale), deg)

put("sofa_03", (0.55, 2.55, 0), 90)
put("coffee_table_round_01", (1.85, 2.55, 0), 0)
put("ceramic_vase_04", (1.85, 2.4, 0.42), 0)
put("GreenChair_01", (3.1, 3.65, 0), 220)
put("Ottoman_01", (3.7, 2.9, 0), 0)
put("modern_wooden_cabinet", (0.9, 0.3, 0), 0)
put("side_table_tall_01", (0.5, 4.55, 0), 0)
put("brass_vase_02", (0.5, 4.55, 0.68), 0)
put("dining_table", (5.4, 1.6, 0), 0)
for (dx, dy, deg) in ((-0.45, -0.55, 0), (0.45, -0.55, 0), (-0.45, 0.55, 180), (0.45, 0.55, 180)):
    put("dining_chair_02", (5.4 + dx, 1.6 + dy, 0), deg)

# ---------------------------------------------------------------- the city at night, seen from the 30th floor
# Background built here, not a street-level photo: a dusk-to-night sky, and ~300 distant towers whose lit windows
# fall softly out of focus. The flat's floor is ~95 m up, so the towers stand on ground 95 m below the deck.
import random
random.seed(11)
world = bpy.data.worlds.new("v9_world")
sc.world = world
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]
tc = wn.nodes.new("ShaderNodeTexCoord")
sep = wn.nodes.new("ShaderNodeSeparateXYZ")
wn.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
ramp = wn.nodes.new("ShaderNodeValToRGB")
cr = ramp.color_ramp
cr.elements[0].position, cr.elements[0].color = 0.0, (0.020, 0.018, 0.030, 1)      # below the horizon: haze over the city
cr.elements[1].position, cr.elements[1].color = 0.52, (0.012, 0.022, 0.060, 1)     # deep navy overhead
e = cr.elements.new(0.08)
e.color = (0.115, 0.060, 0.070, 1)                                                     # a last warm band on the horizon
e2 = cr.elements.new(0.20)
e2.color = (0.040, 0.040, 0.090, 1)
mr = wn.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.15, 1.0
wn.links.new(sep.outputs["Z"], mr.inputs["Value"])
wn.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
wn.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0

def window_mat():
    m = bpy.data.materials.new("tower_windows")
    m.use_nodes = True
    nt = m.node_tree
    pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.010, 0.011, 0.015, 1)
    pb.inputs["Roughness"].default_value = 0.4
    co = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 1.1
    br.inputs["Brick Width"].default_value = 4.0
    br.inputs["Row Height"].default_value = 3.4
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value = (1, 1, 1, 1), (1, 1, 1, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Object"], sx.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "ADD"
    nt.links.new(sx.outputs["X"], ad.inputs[0])
    nt.links.new(sx.outputs["Y"], ad.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ")                  # facade coordinates: along the wall, and up
    nt.links.new(ad.outputs[0], cb.inputs["X"])
    nt.links.new(sx.outputs["Z"], cb.inputs["Y"])
    nt.links.new(cb.outputs["Vector"], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexWhiteNoise")
    nz.noise_dimensions = "3D"
    snap = nt.nodes.new("ShaderNodeVectorMath")
    snap.operation = "SNAP"
    snap.inputs[1].default_value = (4.0, 4.0, 3.4)
    nt.links.new(co.outputs["Object"], snap.inputs[0])
    nt.links.new(snap.outputs[0], nz.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.90                     # about a quarter of the windows lit
    nt.links.new(nz.outputs["Value"], gt.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(br.outputs["Color"], mul.inputs[0])
    nt.links.new(gt.outputs[0], mul.inputs[1])
    pb.inputs["Emission Color"].default_value = (1.0, 0.78, 0.50, 1)
    st = nt.nodes.new("ShaderNodeMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = 3.5
    nt.links.new(mul.outputs[0], st.inputs[0])
    dv = nt.nodes.new("ShaderNodeVectorMath")
    dv.operation = "DISTANCE"
    dv.inputs[1].default_value = (3.5, 8.6, 0.0)
    nt.links.new(co.outputs["Object"], dv.inputs[0])
    hz = nt.nodes.new("ShaderNodeMapRange")
    hz.inputs["From Min"].default_value, hz.inputs["From Max"].default_value = 500.0, 1700.0
    hz.inputs["To Min"].default_value, hz.inputs["To Max"].default_value = 1.0, 0.25
    nt.links.new(dv.outputs["Value"], hz.inputs["Value"])
    fade = nt.nodes.new("ShaderNodeMath")
    fade.operation = "MULTIPLY"
    nt.links.new(st.outputs[0], fade.inputs[0])
    nt.links.new(hz.outputs["Result"], fade.inputs[1])
    nt.links.new(fade.outputs[0], pb.inputs["Emission Strength"])
    return m

wm = window_mat()
bm = bmesh.new()
GROUND = -95.0
for i in range(520):
    ang = math.radians(random.uniform(-15, 165))               # an arc of the city in front of the balcony and the shaft's east face
    dist = random.uniform(550, 1600)
    cx, cy = 3.5 + dist * math.cos(ang), DY1 + dist * math.sin(ang)
    w, d = random.uniform(18, 40), random.uniform(18, 40)
    h = random.uniform(35, 105) if random.random() < 0.85 else random.uniform(105, 150)
    for v in bmesh.ops.create_cube(bm, size=1.0)["verts"]:
        v.co = Vector((cx + v.co.x * w, cy + v.co.y * d, GROUND + (v.co.z + 0.5) * h))
mesh = bpy.data.meshes.new("city")
bm.to_mesh(mesh)
bm.free()
city = bpy.data.objects.new("city", mesh)
C.objects.link(city)
mesh.materials.append(wm)
city.visible_shadow = False
kit.slab("city_ground", C, (-900, DY1 + 40, GROUND - 1), (900, 1200, GROUND), avitor.mat_basic("ground_dark", (0.008, 0.008, 0.01), 0.9))
# a soft cool fill from the night sky for the balcony and, through the louvres, the shaft
bpy.ops.object.light_add(type="AREA", location=(4.5, DY1 + 1.5, 2.4))
sky = bpy.context.object
sky.rotation_euler = Euler((math.radians(70), 0, math.radians(180)))
sky.data.size, sky.data.energy, sky.data.color = 4.0, 130, (0.55, 0.65, 1.0)
# the big fill lights light the set but are never seen: not by the camera, not through the glass, not in reflections
for L in (sky, dl, pl):
    L.visible_camera = L.visible_glossy = L.visible_transmission = False

# ---------------------------------------------------------------- water moving: soft pulses along every run
shots.render_defaults(sc, samples=160)
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
for nm, k in (("FLOW_hot", 5.0), ("FLOW_cold", 3.0), ("FLOW_gas", 1.6)):
    if nm not in bpy.data.materials:
        continue
    nt = bpy.data.materials[nm].node_tree
    nt.nodes["flow_gate"].inputs[1].default_value = 1.0
    nt.nodes["flow_emit"].inputs["Strength"].default_value = k
    mp = nt.nodes["flow_mapping"]
    for f, v in ((1, 0.0), (301, -2.8)):                 # steady speed for shots up to 10 s
        mp.inputs["Location"].default_value[0] = v
        mp.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)
    linear_keys(nt)

# ---------------------------------------------------------------- props for the v10 close-ups
if STATE == "avitor":
    # the water pressure test: a gauge teed off the chilled line in the plenum, needle at 10 bar on a 0-16 dial
    gx, gy, gz = XC[0] - 0.035, 4.90, ZP
    avitor.cyl("gauge_stem", C, 0.008, 0.07, (gx - 0.035, gy, gz), (0, math.pi / 2, 0), M["steel"], verts=16)
    avitor.cyl("gauge_case", C, 0.055, 0.03, (gx - 0.085, gy, gz), (0, math.pi / 2, 0), M["steel"], verts=64, bevel=0.004)
    avitor.cyl("gauge_face", C, 0.050, 0.003, (gx - 0.1015, gy, gz), (0, math.pi / 2, 0), avitor.mat_basic("gauge_face", (0.92, 0.92, 0.90), 0.6), verts=64)
    tick = avitor.mat_basic("gauge_ink", (0.03, 0.03, 0.03), 0.5)
    for i in range(0, 17, 4):                            # major ticks 0, 4, 8, 12, 16 bar over 270 degrees
        a = math.radians(225 - 270 * i / 16)
        c = Vector((gx - 0.1052, gy + 0.038 * math.cos(a), gz + 0.038 * math.sin(a)))
        t = avitor.box("gauge_tick", C, (-0.0004, -0.0016, -0.006), (0.0004, 0.0016, 0.006), tick, bevel=0)
        t.location, t.rotation_euler = c, (a - math.pi / 2, 0, 0)
    a = math.radians(225 - 270 * 10 / 16)
    nd = avitor.box("gauge_needle", C, (-0.0005, -0.0012, 0.0), (0.0005, 0.0012, 0.034), avitor.mat_basic("gauge_needle", (0.75, 0.05, 0.03), 0.4), bevel=0)
    nd.location, nd.rotation_euler = (gx - 0.1056, gy, gz), (a - math.pi / 2, 0, 0)
    avitor.cyl("gauge_pin", C, 0.003, 0.002, (gx - 0.1062, gy, gz), (0, math.pi / 2, 0), tick, verts=16)
    # AVITOR's controller on the shaft wall, its status light pulses when it reports to the team
    avitor.box("controller", C, (SX1, 8.06, 1.66), (SX1 + 0.07, 8.36, 1.98), avitor.mat_basic("controller", (0.80, 0.80, 0.79), 0.45), bevel=0.006)
    avitor.box("controller_screen", C, (SX1 + 0.070, 8.10, 1.80), (SX1 + 0.073, 8.32, 1.94), avitor.mat_basic("screen_glass", (0.01, 0.012, 0.015), 0.15), bevel=0.002)
    led_m = emit("status_led", (0.15, 0.85, 1.0), 0.6)
    avitor.cyl("status_led", C, 0.007, 0.006, (SX1 + 0.073, 8.21, 1.72), (0, math.pi / 2, 0), led_m, verts=24)
    scr_m = emit("screen_line", (0.15, 0.85, 1.0), 0.0)
    avitor.box("screen_line", C, (SX1 + 0.0735, 8.13, 1.86), (SX1 + 0.0745, 8.29, 1.875), scr_m, bevel=0)
    for m_, vals in ((led_m, ((1, 0.6), (60, 0.6), (66, 14.0), (84, 14.0), (96, 3.0), (165, 3.0))),
                     (scr_m, ((1, 0.0), (64, 0.0), (72, 4.0), (165, 4.0)))):
        es = m_.node_tree.nodes["Emission"].inputs["Strength"]
        for f, v in vals:
            es.default_value = v
            es.keyframe_insert("default_value", frame=f)
    # one water drop falls to the marble under the open ceiling, and spreads into a small wet patch you can see
    water = bpy.data.materials.new("water")
    water.use_nodes = True
    wb = water.node_tree.nodes["Principled BSDF"]
    wb.inputs["Base Color"].default_value = (0.9, 0.95, 1.0, 1)
    wb.inputs["Roughness"].default_value = 0.02
    wb.inputs["IOR"].default_value = 1.33
    wb.inputs["Transmission Weight"].default_value = 1.0
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=(5.0, 3.2, 1.4), segments=24, ring_count=12)
    drop = bpy.context.object
    drop.data.materials.append(water)
    drop.scale = (1, 1, 1.3)
    for f, z in ((1, 1.4), (24, 1.4), (40, 0.006)):
        drop.location.z = z
        drop.keyframe_insert("location", index=2, frame=f)
    drop.hide_render = False
    drop.keyframe_insert("hide_render", frame=40)
    drop.hide_render = True
    drop.keyframe_insert("hide_render", frame=41)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(5.0, 3.2, 0.0), segments=48, ring_count=12)
    patch = bpy.context.object
    wet = bpy.data.materials.new("wet_sheen")                    # a wet patch reads as a glossy, slightly darker stain
    wet.use_nodes = True
    wsb = wet.node_tree.nodes["Principled BSDF"]
    wsb.inputs["Base Color"].default_value = (0.50, 0.48, 0.45, 1)
    wsb.inputs["Roughness"].default_value = 0.02
    wsb.inputs["Specular IOR Level"].default_value = 0.7
    patch.data.materials.append(wet)
    dis = patch.modifiers.new("edge", "DISPLACE")
    nt_ = bpy.data.textures.new("patch_noise", "CLOUDS")
    nt_.noise_scale = 0.6
    dis.texture, dis.strength, dis.direction = nt_, 0.35, "X"
    for f, r in ((1, 0.0005), (40, 0.004), (70, 0.045), (180, 0.075)):
        patch.scale = (r, r * 0.8, 0.0005)              # a film of water, not a puddle
        patch.keyframe_insert("scale", frame=f)
    for o in (patch,):
        for p_ in o.data.polygons:
            p_.use_smooth = True

# ---------------------------------------------------------------- shots (each its own file so containers stay small)
SHOTS = {
    # name: frames, cam from, cam to, target from, target to, lens, f-stop
    "room": (255, (1.2, 0.9, 1.30), (1.85, 1.80, 1.32), (5.2, 6.2, 1.25), (5.5, 6.3, 1.30), 26, 4.0),
    "shaft": (240, (5.46, 6.25, 1.85), (5.52, 6.45, 1.62), (6.75, 8.15, 1.05), (6.72, 8.12, 1.00), 18, 4.0),
    "shaft2": (225, (5.55, 7.05, 0.55), (5.60, 6.95, 0.95), (6.25, 5.85, 2.45), (6.25, 5.80, 2.60), 18, 4.0),
    "ceiling": (285, (4.75, 2.35, 1.45), (5.20, 2.85, 1.62), (6.45, 4.75, 2.80), (6.35, 4.60, 2.82), 20, 4.0),
    "floor": (120, (4.05, 0.85, 0.82), (3.65, 0.95, 0.64), (2.0, 1.35, -0.03), (2.05, 1.3, -0.04), 26, 3.2),
    "pipes": (195, (5.30, 4.35, 2.40), (5.45, 4.70, 2.48), (6.10, 4.92, 2.86), (6.12, 5.02, 2.86), 50, 3.5),
    "drop": (180, (4.35, 2.55, 0.30), (4.45, 2.65, 0.26), (5.0, 3.2, 0.02), (5.0, 3.2, 0.01), 50, 2.8),
    "alert": (165, (5.95, 7.62, 1.80), (5.88, 7.72, 1.80), (5.36, 8.21, 1.80), (5.36, 8.21, 1.80), 35, 2.4),
    "vrf_shaft": (165, (5.46, 6.25, 1.85), (5.50, 6.38, 1.68), (6.75, 8.15, 1.05), (6.72, 8.12, 1.02), 18, 4.0),
    "vrf_ceiling": (195, (4.75, 2.35, 1.45), (5.15, 2.80, 1.60), (6.45, 4.75, 2.80), (6.35, 4.60, 2.82), 20, 4.0),
}
n, p0, p1, t0, t1, lens, fs = SHOTS[SHOT]
shots.camera_shot(sc, C, f"v9_{SHOT}", 1, n, lambda e, a=Vector(p0), b=Vector(p1): a.lerp(b, e),
                  lambda e, a=Vector(t0), b=Vector(t1): a.lerp(b, e), lens, fs, drift=0.002)
sc.frame_start, sc.frame_end = 1, n
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
