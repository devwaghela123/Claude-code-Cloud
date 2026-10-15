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
SC = 1.28                      # the machine reads 28% bigger in its surroundings
_before = set(bpy.data.objects)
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
rig = bpy.data.objects.new("equipment_rig", None)
C.objects.link(rig)
for ob in set(bpy.data.objects) - _before:
    if ob.parent is None and ob is not rig:
        ob.parent = rig
rig.scale = (SC, SC, SC)
s = [v * SC for v in s]
cold = []
for k, st in enumerate(s[2:]):
    off = 0.16 * k
    pts = [st, Vector((-0.75 + off * 0.0, st.y, st.z)), Vector((-0.75, st.y, 0.10 + off * 0.0)),
           Vector((-0.75, -1.35 - off, 0.10)), Vector((PX0 + 0.35 + off, -1.35 - off, 0.10)),
           Vector((PX0 + 0.35 + off, -1.35 - off, PH + 0.18 + off)), Vector((PX0 - 0.45 - off, -1.35 - off, PH + 0.18 + off)),
           Vector((PX0 - 0.45 - off, -1.35 - off, -3.0))]
    pts[1].x = -0.75 + 0.0
    pts = [pts[0], Vector((-0.70 * SC - off, st.y, st.z)), Vector((-0.70 * SC - off, st.y, 0.10)), Vector((-0.70 * SC - off, -1.35 - off, 0.10)),
           Vector((PX0 + 0.35 + off, -1.35 - off, 0.10)), Vector((PX0 + 0.35 + off, -1.35 - off, PH + 0.2 + off)),
           Vector((PX0 - 0.45 - off, -1.35 - off, PH + 0.2 + off)), Vector((PX0 - 0.45 - off, -1.35 - off, -3.0))]
    cold += avitor.pipe_run(C, f"cold_{k}", pts, "cold", radius=0.034 * SC)
# galvanised cable tray carrying the cold pair along the floor
for mn, mx in (((PX0 + 0.2, -1.75, 0.03), (-0.75, -1.3, 0.045)), ((PX0 + 0.2, -1.75, 0.03), (-0.75, -1.74, 0.11)),
               ((PX0 + 0.2, -1.31, 0.03), (-0.75, -1.30, 0.11))):
    avitor.box("tray", C, mn, mx, M["galv"], bevel=0.002)
for x in [PX0 + 0.5 + i * 0.8 for i in range(4)]:
    kit.slab("tray_block", C, (x - 0.12, -1.85, 0), (x + 0.12, -1.2, 0.03), blocks, tile=2.0, bevel=0.005)

# ---------------------------------------------------------------- surroundings
P = f"{A}/bk/Palm_Tree_Medium_Dense_f9c65ca8.blend"
for (x, y, sc_, rz) in ((-7.5, 6.0, 0.75, 0.3), (-10.5, -2.0, 0.65, 1.9), (9.5, 7.5, 0.8, 4.0), (12.0, 1.5, 0.6, 2.6), (-4.5, 13.0, 0.85, 5.1)):
    kit.append_asset(P, C, (x, y, -9.2), rot_z=rz, scale=sc_)
# a dense Mumbai block: close towers with window grids, services on every surface
def facade_mat(name, base):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    def grid(sock, period, duty):
        d = nt.nodes.new("ShaderNodeMath"); d.operation = "WRAP"; d.inputs[1].default_value = period; d.inputs[2].default_value = 0.0
        nt.links.new(sock, d.inputs[0])
        c = nt.nodes.new("ShaderNodeMath"); c.operation = "LESS_THAN"; c.inputs[1].default_value = period * duty
        nt.links.new(d.outputs[0], c.inputs[0])
        return c.outputs[0]
    hx = nt.nodes.new("ShaderNodeMath"); hx.operation = "ADD"
    nt.links.new(sep.outputs["X"], hx.inputs[0]); nt.links.new(sep.outputs["Y"], hx.inputs[1])
    win = nt.nodes.new("ShaderNodeMath"); win.operation = "MULTIPLY"
    nt.links.new(grid(hx.outputs[0], 2.4, 0.42), win.inputs[0]); nt.links.new(grid(sep.outputs["Z"], 3.0, 0.42), win.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*base, 1); mix.inputs["B"].default_value = (0.16, 0.19, 0.22, 1)
    nt.links.new(win.outputs[0], mix.inputs["Factor"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.4; nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    dirt = nt.nodes.new("ShaderNodeMix"); dirt.data_type = "RGBA"; dirt.blend_type = "MULTIPLY"
    dirt.inputs["Factor"].default_value = 0.5
    nt.links.new(mix.outputs["Result"], dirt.inputs["A"]); nt.links.new(nz.outputs["Color"], dirt.inputs["B"])
    nt.links.new(dirt.outputs["Result"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.85; rr.inputs["To Max"].default_value = 0.18
    nt.links.new(win.outputs[0], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m
fac = [facade_mat(f"facade_{i}", c) for i, c in enumerate(((0.55, 0.5, 0.42), (0.62, 0.6, 0.56), (0.48, 0.42, 0.36), (0.66, 0.62, 0.52)))]
for (x, y, w, d, h) in ((-12, 14, 9, 8, 26), (-2, 18, 11, 9, 38), (9, 15, 8, 10, 22), (17, 6, 9, 9, 30), (-17, 3, 8, 12, 18),
                        (-24, 18, 10, 10, 44), (22, 22, 12, 10, 52), (4, 32, 14, 12, 60), (-9, 30, 10, 10, 34), (14, -6, 8, 9, 16)):
    x, y, h = x * 1.8, y * 1.8, h + 12
    kit.slab("tower", C, (x - w / 2, y - d / 2, -15), (x + w / 2, y + d / 2, h - 15), random.choice(fac), tile=4.0)
# water tanks on the stair-room roof, satellite dish, solar array, ducting, more plants
for (x, y) in ((4.3, 2.8), (5.6, 2.8)):
    avitor.cyl("roof_tank", C, 0.55, 1.15, (x, y, 2.85 + 0.575), (0, 0, 0), avitor.mat_basic("tank_black2", (0.012, 0.012, 0.014), 0.45), verts=64, bevel=0.03)
    for z in (3.2, 3.55, 3.85):
        avitor.torus("tank_rib", C, 0.555, 0.012, (x, y, z), (0, 0, 0), avitor.mat_basic("tank_black2", (0.012, 0.012, 0.014), 0.45))
dish = avitor.cyl("dish", C, 0.3, 0.05, (PX1 - 0.4, 3.2, PH + 0.7), (math.radians(60), 0, math.radians(200)), M["pvc"], verts=64, bevel=0.02)
avitor.poly_tube("dish_arm", C, [(PX1 - 0.15, 3.3, PH), (PX1 - 0.3, 3.25, PH + 0.55)], 0.02, M["galv"])
panel_mat = avitor.mat_basic("solar", (0.02, 0.04, 0.09), 0.12, 0.3, coat=0.8)
for r in range(2):
    for c in range(4):
        x0 = 2.4 + c * 1.05
        y0 = -4.6 + r * 1.9
        pn = avitor.box("solar_panel", C, (x0, y0, 0.0), (x0 + 1.0, y0 + 1.65, 0.035), panel_mat, bevel=0.004)
        pn.location.z = 0.55
        pn.rotation_euler = (math.radians(-18), 0, 0)
        for lx in (x0 + 0.1, x0 + 0.9):
            avitor.box("solar_leg", C, (lx - 0.02, y0 + 0.1, 0), (lx + 0.02, y0 + 0.14, 0.95), M["galv"], bevel=0.003)
avitor.box("duct", C, (-3.5, 3.0, 0.15), (3.5, 3.4, 0.55), M["galv"], bevel=0.006)
for x in [-3.0 + i * 1.2 for i in range(6)]:
    avitor.box("duct_seam", C, (x, 2.98, 0.13), (x + 0.04, 3.42, 0.57), M["galv"], bevel=0.003)
for (x, y, f, scl) in ((-1.8, 2.5, "potted_plant_01/potted_plant_01_1k.blend", 1.6), (-0.6, 2.6, "potted_plant_02/potted_plant_02_2k.blend", 1.3),
                       (1.2, 2.5, "pachira_aquatica_01/pachira_aquatica_01_2k.blend", 1.0), (-3.3, -5.5, "potted_plant_02/potted_plant_02_2k.blend", 1.4)):
    kit.append_asset(f"{A}/models/{f}", C, (x, y, 0), rot_z=random.uniform(0, 6), scale=scl)
# neighbouring roofs and distant towers (soft in depth of field)
for i in range(6):
    x, y = random.uniform(-14, 14), random.uniform(10, 18)
    kit.slab("neighbour", C, (x - 3, y - 3, -6), (x + 3, y + 3, -0.4 + random.uniform(-1.5, 1.0)), plaster, tile=3.0)

# ---------------------------------------------------------------- light
if MODE == "day":
    kit.hdri_world(f"{A}/hdri/qwantani_late_afternoon_puresky_4k.hdr", rot_deg=99.0, strength=1.0)
    sc.view_settings.exposure = -0.75
else:
    kit.hdri_world(f"{A}/hdri/qwantani_dusk_2_puresky_4k.hdr", rot_deg=-107.4, strength=0.9)
    bpy.ops.object.light_add(type="AREA", location=(2.9, 1.05, 2.35))
    porch = bpy.context.object
    porch.data.size = 0.4
    porch.data.energy = 90
    porch.data.color = (1.0, 0.72, 0.45)
    porch.location = (4.4, 1.7, 2.35)
    porch.rotation_euler = (math.radians(180), 0, 0)
    sc.view_settings.exposure = 0.15

# ---------------------------------------------------------------- shots
FAN = bpy.data.objects[unit["fan"]]
shots.render_defaults(sc, samples=220)
sc.render.fps = 30
U = Vector((0, 0, STAND_H)) * SC
fan_c = Vector((0, -0.3, STAND_H + 0.895)) * SC
if MODE == "day":
    shot_list = [
        # name, frames, cam_from, cam_to, target_from, target_to, lens, fstop
        ("R1_macro", 150, fan_c + Vector((-0.12, -1.05, 0.05)), fan_c + Vector((-0.06, -0.75, 0.02)), fan_c, fan_c, 50, 2.0),
        ("R2_reveal", 210, fan_c + Vector((-0.3, -1.2, -0.1)), Vector((-3.6, -5.6, 2.6)), fan_c, U + Vector((-0.6, 0.4, 0.7)), 30, 4.0),
        ("R3_hero", 150, Vector((-2.9, -3.5, 0.6)), Vector((-2.55, -3.1, 0.66)), U + Vector((-0.55, 0, 0.95)), U + Vector((-0.55, 0, 1.0)), 28, 4.0),
        ("R4_flow", 240, Vector((-1.3, -2.4, 1.6)), Vector((-2.15, -2.25, 1.4)), Vector((-0.95, -0.1, 0.8)), Vector((-1.4, -0.75, 0.45)), 35, 2.8),
        ("R5_close", 330, Vector((-3.8, -4.6, 1.9)), Vector((-2.8, -3.45, 1.7)), U + Vector((-0.55, 0, 0.75)), U + Vector((-0.55, 0, 0.78)), 35, 4.0),
    ]
else:
    shot_list = [
        ("D1_switch", 330, None, None, U + Vector((-0.55, 0, 0.65)), U + Vector((-0.55, 0, 0.65)), 30, 3.2),
        ("D2_water", 180, (-1.5, -2.4, 0.5), (-2.15, -2.35, 0.5), Vector((-2.4, -1.45, 0.1)), Vector((-3.0, -1.45, 0.1)), 40, 2.2),
    ]
frame = 1
ranges = {}
for name, n, p0, p1, t0, t1, lens, fstop in shot_list:
    if name == "D1_switch":
        def path(e, c=t0):
            az = math.radians(-60 - 70 * e)
            return c + Vector((math.cos(az) * 4.2, math.sin(az) * 4.2, 1.3 - 0.2 * e))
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
        spd = 0.36 * min(1.0, f / 150.0) ** 2 if f <= 150 else 0.36
    else:
        spd = 0.36 if f < 188 else 0.36 + 0.2 * min(1.0, (f - 188) / 50)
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
                d, on = direction, min(1.0, (f - a) / 15, (b - f) / 15)
        loc -= 0.128 * d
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
    flow("FLOW_hot", [(a, a + 188, +1)])                     # tank fills, then that loop rests
    a2, b2 = ranges["D2_water"]
    flow("FLOW_cold", [(a, b, +1), (a2, b2, +1)], [(1, BLUE)])

sc["shot_ranges"] = {k: list(v) for k, v in ranges.items()}
print("SHOTS", ranges)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
