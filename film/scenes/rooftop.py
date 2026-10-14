"""Rooftop set: AVITOR on its stand, the steel tank, four insulated pipes, a lived-in Mumbai roof.

python rooftop.py -- <day|dusk> <out.blend>        env: ASSETS, AVITOR_LOGO_SVG
Every shot is its own camera bound to a timeline marker, so one file renders all of them.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Vector
import avitor
import kit
import shots

MODE, OUT = sys.argv[-2], sys.argv[-1]
SUN_ROT = float(os.environ.get("SUN_ROT", "0"))
A = os.environ["ASSETS"]
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection

# ---------------------------------------------------------------- materials
concrete = kit.material_from(f"{A}/tex/concrete_floor_02/concrete_floor_02_2k.blend")
plaster = kit.material_from(f"{A}/tex/grey_plaster_02/grey_plaster_02_2k.blend")
painted = kit.material_from(f"{A}/tex/painted_plaster_wall/painted_plaster_wall_2k.blend")
slats = kit.material_from(f"{A}/tex/brown_planks_05/brown_planks_05_2k.blend")
blocks = kit.material_from(f"{A}/tex/concrete_floor_worn_001/concrete_floor_worn_001_2k.blend")
M = avitor.materials()

# ---------------------------------------------------------------- roof
kit.slab("roof", C, (-9, -9, -0.3), (9, 9, 0.0), concrete, tile=2.2)
PX0, PX1, PY0, PY1, PH = -3.9, 6.5, -6.5, 3.6, 1.05
for mn, mx in (((PX0 - 0.22, PY0, -0.3), (PX0, PY1, PH)), ((PX0, PY1, -0.3), (PX1, PY1 + 0.22, PH)),
               ((PX1, PY0, -0.3), (PX1 + 0.22, PY1, PH))):
    kit.slab("parapet", C, mn, mx, plaster, tile=2.0, bevel=0.01)
for mn, mx in (((PX0 - 0.26, PY0, PH), (PX0 + 0.04, PY1, PH + 0.06)), ((PX0, PY1 - 0.04, PH), (PX1, PY1 + 0.26, PH + 0.06)),
               ((PX1 - 0.04, PY0, PH), (PX1 + 0.26, PY1, PH + 0.06))):
    kit.slab("coping", C, mn, mx, blocks, tile=2.0, bevel=0.008)
kit.slab("facade_left", C, (PX0 - 0.25, PY0, -14), (PX0 - 0.2, PY1 + 0.25, -0.3), painted, tile=3.0)
kit.slab("facade_back", C, (PX0 - 0.25, PY1 + 0.2, -14), (PX1 + 0.25, PY1 + 0.25, -0.3), painted, tile=3.0)

# stair-head room: concrete box, cantilevered slab, wood-slat feature wall, door, services
kit.slab("stair_room", C, (3.6, 2.0, 0), (6.4, 3.6, 2.55), painted, tile=2.5, bevel=0.01)
kit.slab("stair_slab", C, (3.3, 1.6, 2.55), (6.5, 3.6, 2.85), plaster, tile=2.5, bevel=0.01)
kit.slab("slat_wall", C, (5.0, 1.97, 0.05), (6.3, 2.01, 2.5), slats, tile=1.2)
for i in range(14):
    x = 5.02 + i * 0.092
    kit.slab("slat", C, (x, 1.92, 0.05), (x + 0.05, 1.97, 2.5), slats, tile=1.2, bevel=0.004)
door = avitor.mat_basic("door_glass", (0.02, 0.025, 0.03), rough=0.08, metal=0.0)
kit.slab("door", C, (3.9, 1.98, 0.0), (4.85, 2.0, 2.2), door)
kit.slab("door_frame", C, (3.85, 1.97, 0.0), (4.9, 1.99, 2.25), avitor.mat_basic("frame_black", (0.02, 0.02, 0.02), 0.4, 0.5))
for x in (3.75 + 0.0, 4.95 + 0.0):
    avitor.box("elec_box", C, (x - 0.16, 1.92, 1.15), (x + 0.16, 2.0, 1.55), avitor.mat_basic("elec_grey", (0.42, 0.43, 0.42), 0.5), bevel=0.006)
    avitor.poly_tube("conduit", C, [(x - 0.05, 1.95, 1.15), (x - 0.05, 1.95, 0.02)], 0.012, M["pvc"])
    avitor.poly_tube("conduit", C, [(x + 0.05, 1.95, 1.15), (x + 0.05, 1.95, 0.02)], 0.012, M["pvc"])
# black water tank on a platform, grey drain pipe on the parapet
kit.slab("tank_platform", C, (-3.6, 2.0, 0), (-2.2, 3.4, 0.35), blocks, tile=2.0, bevel=0.01)
wt = avitor.cyl("water_tank", C, 0.6, 1.25, (-2.9, 2.7, 0.35 + 0.625), (0, 0, 0), avitor.mat_basic("tank_black", (0.012, 0.012, 0.014), 0.45), verts=96, bevel=0.03)
for z in (0.55, 0.9, 1.25):
    avitor.torus("tank_rib", C, 0.605, 0.012, (-2.9, 2.7, z), (0, 0, 0), avitor.mat_basic("tank_black", (0.012, 0.012, 0.014), 0.45))
avitor.poly_tube("drain", C, avitor.rounded_path([(PX0 + 0.12, 0.8, -0.1), (PX0 + 0.12, 0.8, 0.85), (PX0 - 0.35, 0.8, 0.85), (PX0 - 0.35, 0.8, -3)], 0.12), 0.05, M["pvc"])

# ---------------------------------------------------------------- AVITOR, stand, tank, pipes
STAND_H = 0.32
avitor.build_stand(C, 0.0, 0.0, 1.25, 0.72, height=STAND_H, block_mat=blocks)
unit = avitor.build_unit(C, logo_svg=os.environ["AVITOR_LOGO_SVG"], location=(0, 0, STAND_H))
kit.slab("tank_pad", C, (-1.6, -0.4, 0), (-0.9, 0.3, 0.1), blocks, tile=2.0, bevel=0.008)
s = [Vector(v) for v in unit["stubs"]]
tank = avitor.build_tank(C, location=(-1.25, -0.05, 0.1))
# tank fittings face the unit at the same height and spacing as the hot pair -> straight, parallel runs
tk = Vector((-1.25 + 0.22 + 0.06, 0, 0))
hot = []
for k, st in enumerate(s[:2]):
    end = Vector((tk.x, st.y, st.z))
    avitor.cyl("TK_fit", C, 0.024, 0.07, (end.x - 0.035, st.y, st.z), (0, math.pi / 2, 0), M["steel"], bevel=0.003)
    hot += avitor.pipe_run(C, f"hot_{k}", [st, end], "hot", clamp_every=10)
cold = []
for k, st in enumerate(s[2:]):
    off = 0.16 * k
    pts = [st, Vector((-0.75 + off * 0.0, st.y, st.z)), Vector((-0.75, st.y, 0.10 + off * 0.0)),
           Vector((-0.75, -1.35 - off, 0.10)), Vector((PX0 + 0.35 + off, -1.35 - off, 0.10)),
           Vector((PX0 + 0.35 + off, -1.35 - off, PH + 0.18 + off)), Vector((PX0 - 0.45 - off, -1.35 - off, PH + 0.18 + off)),
           Vector((PX0 - 0.45 - off, -1.35 - off, -3.0))]
    pts[1].x = -0.75 + 0.0
    pts = [pts[0], Vector((-0.70 - off, st.y, st.z)), Vector((-0.70 - off, st.y, 0.10)), Vector((-0.70 - off, -1.35 - off, 0.10)),
           Vector((PX0 + 0.35 + off, -1.35 - off, 0.10)), Vector((PX0 + 0.35 + off, -1.35 - off, PH + 0.2 + off)),
           Vector((PX0 - 0.45 - off, -1.35 - off, PH + 0.2 + off)), Vector((PX0 - 0.45 - off, -1.35 - off, -3.0))]
    cold += avitor.pipe_run(C, f"cold_{k}", pts, "cold")
# galvanised cable tray carrying the cold pair along the floor
for mn, mx in (((PX0 + 0.2, -1.75, 0.03), (-0.55, -1.3, 0.045)), ((PX0 + 0.2, -1.75, 0.03), (-0.55, -1.74, 0.11)),
               ((PX0 + 0.2, -1.31, 0.03), (-0.55, -1.30, 0.11))):
    avitor.box("tray", C, mn, mx, M["galv"], bevel=0.002)
for x in [PX0 + 0.5 + i * 0.8 for i in range(4)]:
    kit.slab("tray_block", C, (x - 0.12, -1.85, 0), (x + 0.12, -1.2, 0.03), blocks, tile=2.0, bevel=0.005)

# ---------------------------------------------------------------- surroundings
P = f"{A}/bk/Palm_Tree_Medium_Dense_f9c65ca8.blend"
for (x, y, sc_, rz) in ((-7.5, 6.0, 0.75, 0.3), (-10.5, -2.0, 0.65, 1.9), (9.5, 7.5, 0.8, 4.0), (12.0, 1.5, 0.6, 2.6), (-4.5, 13.0, 0.85, 5.1)):
    kit.append_asset(P, C, (x, y, -9.2), rot_z=rz, scale=sc_)
# neighbouring roofs and distant towers (soft in depth of field)
for i in range(6):
    x, y = random.uniform(-14, 14), random.uniform(10, 18)
    kit.slab("neighbour", C, (x - 3, y - 3, -6), (x + 3, y + 3, -0.4 + random.uniform(-1.5, 1.0)), plaster, tile=3.0)

# ---------------------------------------------------------------- light
if MODE == "day":
    kit.hdri_world(f"{A}/hdri/kloofendal_43d_clear_puresky_4k.hdr", rot_deg=SUN_ROT, strength=1.0)
    sc.view_settings.exposure = -0.35
else:
    kit.hdri_world(f"{A}/hdri/qwantani_dusk_2_puresky_4k.hdr", rot_deg=-107.4, strength=0.9)
    bpy.ops.object.light_add(type="AREA", location=(2.9, 1.05, 2.35))
    porch = bpy.context.object
    porch.data.size = 0.4
    porch.data.energy = 90
    porch.data.color = (1.0, 0.72, 0.45)
    porch.location = (4.4, 1.7, 2.35)
    porch.rotation_euler = (math.radians(180), 0, 0)
    sc.view_settings.exposure = 0.6

# ---------------------------------------------------------------- shots
FAN = bpy.data.objects[unit["fan"]]
shots.render_defaults(sc)
U = Vector((0, 0, STAND_H))
fan_c = Vector((0, -0.3, STAND_H + 0.895))
if MODE == "day":
    shot_list = [
        # name, frames, cam_from, cam_to, target_from, target_to, lens, fstop
        ("R1_macro", 120, fan_c + Vector((-0.10, -0.85, 0.04)), fan_c + Vector((-0.05, -0.60, 0.02)), fan_c, fan_c, 50, 2.0),
        ("R2_reveal", 168, fan_c + Vector((-0.25, -1.0, -0.1)), (-3.3, -4.7, 2.3), fan_c, U + Vector((-0.55, 0.3, 0.55)), 32, 4.0),
        ("R3_hero", 120, (-2.45, -2.95, 0.55), (-2.15, -2.6, 0.6), U + Vector((-0.45, 0, 0.78)), U + Vector((-0.45, 0, 0.8)), 28, 4.0),
        ("R4_flow", 192, (-1.05, -1.95, 1.3), (-1.75, -1.8, 1.15), Vector((-0.75, -0.1, 0.62)), Vector((-1.05, -0.6, 0.35)), 35, 2.8),
        ("R5_close", 264, (-3.1, -3.7, 1.6), (-2.25, -2.75, 1.42), U + Vector((-0.45, 0, 0.6)), U + Vector((-0.45, 0, 0.62)), 35, 4.0),
    ]
else:
    shot_list = [
        ("D1_switch", 264, None, None, U + Vector((-0.45, 0, 0.5)), U + Vector((-0.45, 0, 0.5)), 30, 3.2),
        ("D2_water", 144, (-1.4, -2.35, 0.45), (-2.05, -2.3, 0.45), Vector((-2.4, -1.45, 0.1)), Vector((-3.0, -1.45, 0.1)), 40, 2.2),
    ]
frame = 1
ranges = {}
for name, n, p0, p1, t0, t1, lens, fstop in shot_list:
    if name == "D1_switch":
        def path(e, c=t0):
            az = math.radians(-60 - 70 * e)
            return c + Vector((math.cos(az) * 3.3, math.sin(az) * 3.3, 1.05 - 0.15 * e))
    else:
        def path(e, a=Vector(p0), b=Vector(p1)):
            return a.lerp(b, e)
    shots.camera_shot(sc, C, name, frame, n, path, lambda e, a=Vector(t0), b=Vector(t1): a.lerp(b, e), lens, fstop)
    ranges[name] = (frame, frame + n - 1)
    frame += n
sc.frame_start, sc.frame_end = 1, frame - 1

# fan: spins up in the opening macro, then runs; at dusk it speeds up when the tank is full
ang = 0.0
for f in range(1, frame + 1):
    if MODE == "day":
        spd = 0.45 * min(1.0, f / 120.0) ** 2 if f <= 120 else 0.45
    else:
        spd = 0.45 if f < 150 else 0.45 + 0.25 * min(1.0, (f - 150) / 40)
    ang += spd
    FAN.rotation_euler[1] = ang
    FAN.keyframe_insert("rotation_euler", index=1, frame=f)

# flow pulses: (material, frames on, direction +1 = along the path from the unit)
def flow(mat_name, segments, color_keys=None):
    m = bpy.data.materials.get(mat_name)
    if not m:
        return
    nt = m.node_tree
    mp, em, gate = nt.nodes["flow_mapping"], nt.nodes["flow_emit"], nt.nodes["flow_gate"]
    mp.inputs["Scale"].default_value = (2.6, 1, 1)
    loc = 0.0
    for f in range(1, frame + 1):
        d, on = 0, 0.0
        for (a, b, direction) in segments:
            if a <= f <= b:
                d, on = direction, min(1.0, (f - a) / 12, (b - f) / 12)
        loc -= 0.16 * d
        mp.inputs["Location"].default_value[0] = loc
        mp.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)
        gate.inputs[1].default_value = on
        gate.inputs[1].keyframe_insert("default_value", frame=f)
    em.inputs["Strength"].default_value = 14.0 if mat_name == "FLOW_hot" else 4.5
    for f, col in (color_keys or []):
        em.inputs["Color"].default_value = (*col, 1)
        em.inputs["Color"].keyframe_insert("default_value", frame=f)

AMBER, BLUE = (1.0, 0.28, 0.02), (0.05, 0.35, 1.0)
if MODE == "day":
    a, b = ranges["R4_flow"]
    flow("FLOW_hot", [(a, b, +1)])
    flow("FLOW_cold", [(a, b, -1)], [(1, AMBER)])          # heat arriving from the rooms
else:
    a, b = ranges["D1_switch"]
    flow("FLOW_hot", [(a, a + 150, +1)])                     # tank fills, then that loop rests
    a2, b2 = ranges["D2_water"]
    flow("FLOW_cold", [(a, b, +1), (a2, b2, +1)], [(1, BLUE)])

sc["shot_ranges"] = {k: list(v) for k, v in ranges.items()}
print("SHOTS", ranges)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
