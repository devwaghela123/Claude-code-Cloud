"""Film 01 v10: a hotel's rooftop plant deck at blue hour. Four AVITORs side by side, each with its tank, sharing
chilled- and hot-water headers that drop into the building's riser shaft (the commercial case: several machines,
one plant deck).

  python film01_v10_deck.py -- <out.blend> <shot: deck_crane | deck_row>     env: AVITOR_LOGO_SVG
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Vector
import avitor
import city
import kit
import shots

OUT, SHOT = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
M = avitor.materials()
concrete = avitor.mat_basic("roof_concrete", (0.36, 0.35, 0.33), rough=0.85)
A = os.environ.get("ASSETS")
roof_tiles = kit.material_from(f"{A}/tex/large_grey_tiles/large_grey_tiles_2k.blend") if A else concrete
screed = avitor.mat_basic("screed", (0.42, 0.41, 0.39), rough=0.9)
coping = avitor.mat_basic("coping", (0.55, 0.54, 0.51), rough=0.7)
wallm = avitor.mat_basic("plantroom_wall", (0.62, 0.61, 0.58), rough=0.8)
anod = avitor.mat_basic("louvre_anodised", (0.045, 0.045, 0.05), rough=0.38, metal=0.85)
satin = avitor.mat_basic("tank_satin", (0.78, 0.79, 0.80), rough=0.22, metal=1.0)

X0, X1, Y0, Y1 = -6.0, 16.0, -9.0, 5.0
kit.slab("roof", C, (X0, Y0, -0.3), (X1, Y1, 0.0), roof_tiles, tile=1.2)
for mn, mx in (((X0, Y1, 0), (X1, Y1 + 0.25, 1.1)), ((X0 - 0.25, Y0, 0), (X0, Y1 + 0.25, 1.1)), ((X1, Y0, 0), (X1 + 0.25, Y1 + 0.25, 1.1))):
    kit.slab("parapet", C, mn, mx, concrete, tile=2.5)
for mn, mx in (((X0 - 0.3, Y1 - 0.05, 1.1), (X1 + 0.3, Y1 + 0.30, 1.16)), ((X0 - 0.3, Y0, 1.1), (X0 + 0.05, Y1 + 0.3, 1.16)), ((X1 - 0.05, Y0, 1.1), (X1 + 0.3, Y1 + 0.3, 1.16))):
    kit.slab("coping", C, mn, mx, coping)
# the plant room / riser at the west end: a wall with a steel door and a louvred vent
kit.slab("plantroom", C, (X0, -3.0, 0.0), (X0 + 2.6, 3.0, 3.0), wallm, tile=2.5)
kit.slab("plantroom_roof", C, (X0 - 0.1, -3.1, 3.0), (X0 + 2.7, 3.1, 3.12), coping)
avitor.box("door", C, (X0 + 2.6, -1.6, 0.0), (X0 + 2.63, -0.6, 2.1), avitor.mat_basic("steel_door", (0.18, 0.19, 0.20), 0.5, 0.6), bevel=0.004)
for i in range(14):
    z = 0.9 + i * 0.1
    b = avitor.box("vent", C, (X0 + 2.6, 0.6, z), (X0 + 2.68, 2.2, z + 0.006), anod, bevel=0)
    b.rotation_euler = (0, math.radians(12), 0)
bpy.ops.object.light_add(type="AREA", location=(X0 + 2.9, -1.1, 2.4))
dl = bpy.context.object
dl.rotation_euler = (0, math.radians(60), 0)
dl.data.size, dl.data.energy, dl.data.color = 0.4, 60, (1.0, 0.80, 0.58)
avitor.box("door_lamp", C, (X0 + 2.6, -1.3, 2.3), (X0 + 2.7, -0.9, 2.36), avitor.mat_basic("lamp_body", (0.1, 0.1, 0.1), 0.4), bevel=0.004)

# ---------------------------------------------------------------- four AVITORs in a row, each with its tank
STAND_H, SC = 0.32, 1.22
GAP = 3.4
HEADER_Y = -1.15
rows = []
for r in range(4):
    before = set(bpy.data.objects)
    avitor.build_stand(C, 0.0, 0.0, 1.25, 0.72, height=STAND_H, block_mat=screed)
    unit = avitor.build_unit(C, logo_svg=os.environ["AVITOR_LOGO_SVG"], location=(0, 0, STAND_H))
    kit.slab("tank_pad", C, (-1.6, -0.4, 0), (-0.9, 0.3, 0.08), screed, tile=2.0, bevel=0.008)
    stubs = [Vector(v) for v in unit["stubs"]]
    tank = avitor.build_tank(C, location=(-1.25, -0.05, 0.08))
    for ob in tank.children:
        if ob.name.startswith(("TK_body", "TK_dome")):
            ob.data.materials.clear()
            ob.data.materials.append(satin)
    tk = Vector((-1.25 + 0.22 + 0.06, 0, 0))
    for k, st in enumerate(stubs[:2]):
        end = Vector((tk.x, st.y, st.z))
        avitor.cyl("TK_fit", C, 0.024, 0.07, (end.x - 0.035, st.y, st.z), (0, math.pi / 2, 0), M["steel"], bevel=0.003)
        avitor.pipe_run(C, f"tank_hot_{r}_{k}", [st, end], "hot", clamp_every=10)
    rig = bpy.data.objects.new(f"rig_{r}", None)
    C.objects.link(rig)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not rig:
            ob.parent = rig
    rig.location = (1.6 + r * GAP, 0.6, 0.0)
    rig.scale = (SC, SC, SC)
    bpy.context.view_layer.update()
    W = rig.matrix_world
    rows.append(([W @ v for v in stubs[2:]], [W @ Vector((-1.25, 0.28, z)) for z in (0.42, 0.72)]))

# ---------------------------------------------------------------- shared headers on pipe stands, dropping into the riser
HZ = (0.55, 0.70, 0.85, 1.00)                     # chilled supply, chilled return, hot supply, hot return
HY = (HEADER_Y, HEADER_Y - 0.14, HEADER_Y - 0.28, HEADER_Y - 0.42)
xr = X0 + 2.6
xe = 1.6 + 3 * GAP + 0.6
for k, kind in enumerate(("cold", "cold", "hot", "hot")):
    avitor.pipe_run(C, f"header_{k}", [Vector((xe, HY[k], HZ[k])), Vector((xr + 0.3, HY[k], HZ[k])), Vector((xr + 0.3, HY[k], 0.0))],
                    kind, radius=0.045, clamp_every=2.0)
for r, (cold, house) in enumerate(rows):
    for k, st in enumerate(cold):                 # unit chilled stubs drop to the chilled headers
        hy, hz = HY[k], HZ[k]
        avitor.pipe_run(C, f"chw_{r}_{k}", [st, Vector((st.x, st.y - 0.25 - 0.1 * k, st.z)), Vector((st.x, hy, st.z)), Vector((st.x, hy, hz + 0.08))],
                        "cold", radius=0.030, clamp_every=3)
    for k, st in enumerate(house):                # tank house lines to the hot headers
        hy, hz = HY[2 + k], HZ[2 + k]
        avitor.pipe_run(C, f"hw_{r}_{k}", [st, Vector((st.x, st.y + 0.18, st.z)), Vector((st.x - 0.25 - 0.12 * k, st.y + 0.18, st.z)),
                                           Vector((st.x - 0.25 - 0.12 * k, hy, st.z)), Vector((st.x - 0.25 - 0.12 * k, hy, hz + 0.08))],
                        "hot", radius=0.026, clamp_every=3)
for x in [xr + 1.0 + i * 1.8 for i in range(8)]:  # pipe stands
    avitor.box("stand_post", C, (x - 0.03, HY[3] - 0.08, 0.0), (x + 0.03, HY[3] - 0.02, 1.08), M["galv"], bevel=0.002)
    avitor.box("stand_post", C, (x - 0.03, HY[0] + 0.02, 0.0), (x + 0.03, HY[0] + 0.08, 1.08), M["galv"], bevel=0.002)
    for z in HZ:
        avitor.box("stand_bar", C, (x - 0.03, HY[3] - 0.08, z - 0.06), (x + 0.03, HY[0] + 0.08, z - 0.045), M["galv"], bevel=0.002)
# a cable tray along the parapet and a few roof bollard lights
avitor.box("cable_tray", C, (xr, Y1 - 0.45, 0.35), (X1 - 0.5, Y1 - 0.15, 0.40), M["galv"], bevel=0.002)
for x in (0.0, 6.0, 12.0):
    avitor.cyl("bollard", C, 0.06, 0.7, (x, Y0 + 1.0, 0.35), (0, 0, 0), M["dark"], verts=24)
    avitor.cyl("bollard_lamp", C, 0.055, 0.06, (x, Y0 + 1.0, 0.62), (0, 0, 0), avitor.mat_basic("lens", (1, 0.9, 0.7), 0.2), verts=24)
    bpy.ops.object.light_add(type="POINT", location=(x, Y0 + 1.0, 0.62))
    bpy.context.object.data.energy, bpy.context.object.data.color = 25, (1.0, 0.75, 0.48)

# ---------------------------------------------------------------- the city at blue hour around the hotel
city.night_world(sc)
city.towers(C, (5.0, -2.0), ground=-88.0, arc=(-180, 180), n=800, dist=(260, 1600), seed=31)
bpy.ops.object.light_add(type="AREA", location=(5.0, -14.0, 9.0))
fill = bpy.context.object
fill.rotation_euler = (math.radians(55), 0, 0)
fill.data.size, fill.data.energy, fill.data.color = 14.0, 1300, (0.55, 0.64, 1.0)
fill.visible_camera = fill.visible_glossy = fill.visible_transmission = False
bpy.ops.object.light_add(type="AREA", location=(5.0, 6.5, 6.0))
rim = bpy.context.object
rim.rotation_euler = (math.radians(-60), 0, 0)
rim.data.size, rim.data.energy, rim.data.color = 10.0, 900, (1.0, 0.70, 0.45)
rim.visible_camera = rim.visible_glossy = rim.visible_transmission = False

shots.render_defaults(sc, samples=64)
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
for nm, k in (("FLOW_hot", 5.0), ("FLOW_cold", 3.0)):
    nt = bpy.data.materials[nm].node_tree
    nt.nodes["flow_gate"].inputs[1].default_value = 1.0
    nt.nodes["flow_emit"].inputs["Strength"].default_value = k
    mp = nt.nodes["flow_mapping"]
    for f, v in ((1, 0.0), (301, -2.8)):
        mp.inputs["Location"].default_value[0] = v
        mp.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)
SHOTS = {
    "deck_crane": (180, (4.0, -11.5, 9.5), (2.0, -8.0, 4.2), (7.0, 0.6, 0.6), (6.5, 0.3, 0.9), 28, 8.0),
    "deck_row": (150, (-2.4, -2.6, 1.45), (-1.2, -2.3, 1.35), (9.0, 0.9, 0.85), (9.0, 0.8, 0.85), 24, 5.6),
}
n, p0, p1, t0, t1, lens, fs = SHOTS[SHOT]
shots.camera_shot(sc, C, f"v10_{SHOT}", 1, n, lambda e, a=Vector(p0), b=Vector(p1): a.lerp(b, e),
                  lambda e, a=Vector(t0), b=Vector(t1): a.lerp(b, e), lens, fs, drift=0.003)
sc.frame_start, sc.frame_end = 1, n
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
