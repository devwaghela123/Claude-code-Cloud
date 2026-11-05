"""Film 01 v9 proof, shot P1: the living room at dusk with the false ceiling cut open over the pipe bundle.
Four water pipes on hangers (chilled pair into a 1-way linear cassette, hot pair carrying on to the bathrooms),
a UPVC condensate drain. Real-scale parts from the consultant drawings (docs/research/2026-11-04_hvac_drawings_and_render.md).

python film01_v9_proof.py -- <out.blend>      env: ASSETS
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Vector
import avitor
import kit
import shots

OUT = sys.argv[-1]
A = os.environ["ASSETS"]
MD = f"{A}/models"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
X0, X1, Y0, Y1, ZT = -3.2, 3.6, -3.2, 3.0, 3.0

wood = kit.material_from(f"{A}/tex/laminate_floor_02/laminate_floor_02_2k.blend")
wall = kit.material_from(f"{A}/tex/painted_plaster_wall/painted_plaster_wall_2k.blend")
marble = kit.material_from(f"{A}/tex/marble_01/marble_01_2k.blend")
slats = avitor.mat_basic("oak_slat", (0.30, 0.17, 0.08), rough=0.5)
M = avitor.materials()
white = avitor.mat_basic("ceiling_white", (0.78, 0.77, 0.75), rough=0.7)
oak = avitor.mat_basic("oak_cabinet", (0.36, 0.22, 0.12), rough=0.45)
black = avitor.mat_basic("frame_black", (0.02, 0.02, 0.02), rough=0.35, metal=0.5)

# ---------------------------------------------------------------- shell
T = 0.2
kit.slab("floor", C, (X0 - T, Y0 - T, -T), (X1 + T, Y1 + T, 0), wood, tile=2.0)
kit.slab("ceiling", C, (X0 - T, Y0 - T, ZT), (X1 + T, Y1 + T, ZT + T), white)
kit.slab("wall_left", C, (X0 - T, Y0, 0), (X0, Y1, ZT), wall, tile=2.5)
kit.slab("wall_right", C, (X1, Y0, 0), (X1 + T, Y1, ZT), wall, tile=2.5)
kit.slab("wall_front", C, (X0, Y0 - T, 0), (X1, Y0, ZT), wall, tile=2.5)
# feature wall of vertical oak slats behind the sofa (left wall)
for i in range(30):
    y = -1.8 + i * 0.09
    kit.slab("slat", C, (X0, y, 0.0), (X0 + 0.04, y + 0.05, ZT), slats, tile=1.2, bevel=0.003)
# glass wall with slim black frames, balcony rail outside
kit.slab("sill", C, (X0, Y1, -0.05), (X1, Y1 + 0.25, 0.02), marble, tile=2.0)
kit.slab("head", C, (X0, Y1, ZT - 0.25), (X1, Y1 + 0.25, ZT), white)
kit.slab("glass", C, (X0, Y1 + 0.12, 0.02), (X1, Y1 + 0.13, ZT - 0.25), kit.glass_material())
for i in range(6):
    x = X0 + i * (X1 - X0) / 5
    kit.slab("mullion", C, (x - 0.025, Y1 + 0.10, 0.0), (x + 0.025, Y1 + 0.16, ZT - 0.25), black, bevel=0.003)
kit.slab("balcony", C, (X0 - 1, Y1 + 0.25, -0.1), (X1 + 1, Y1 + 1.8, 0.0), marble, tile=2.0)
kit.slab("rail", C, (X0 - 1, Y1 + 1.75, 0.95), (X1 + 1, Y1 + 1.8, 1.0), black)
kit.slab("rail_glass", C, (X0 - 1, Y1 + 1.76, 0.0), (X1 + 1, Y1 + 1.77, 0.95), kit.glass_material())

# ---------------------------------------------------------------- false ceiling with a clean cut-open window
ZF, TF = 2.70, 0.0125                       # false ceiling soffit and gypsum thickness
gyp = avitor.mat_basic("gypsum", (0.80, 0.79, 0.77), rough=0.8)
HX0, HX1, HY0, HY1 = -2.05, -0.25, Y0, -0.70     # the opening
for mn, mx in (((X0, Y0, ZF), (HX0, Y1 - 0.25, ZF + TF)), ((HX1, Y0, ZF), (X1, Y1 - 0.25, ZF + TF)),
               ((HX0, HY1, ZF), (HX1, Y1 - 0.25, ZF + TF))):
    kit.slab("false_ceiling", C, mn, mx, gyp)
# cut edges read as a section: a thin warm line where the board is cut
edge = avitor.mat_basic("cut_edge", (0.95, 0.62, 0.30), rough=0.6)
for mn, mx in (((HX0 - 0.003, HY0, ZF), (HX0, HY1, ZF + TF)), ((HX1, HY0, ZF), (HX1 + 0.003, HY1, ZF + TF)),
               ((HX0, HY1, ZF), (HX1, HY1 + 0.003, ZF + TF))):
    kit.slab("cut_line", C, mn, mx, edge)

# ---------------------------------------------------------------- 1-way linear cassette (1.5 TR: panel 1180 x 465, body 1054 x 425 x 169)
CX, CY0, CY1 = -1.00, -0.92, 0.26
avitor.box("cas_panel", C, (CX - 0.2325, CY0, ZF - 0.025), (CX + 0.2325, CY1, ZF), white, bevel=0.005)
avitor.box("cas_slot", C, (CX - 0.16, CY0 + 0.08, ZF - 0.029), (CX - 0.07, CY1 - 0.08, ZF - 0.025), M["dark"], bevel=0.001)
avitor.box("cas_louvre", C, (CX - 0.155, CY0 + 0.09, ZF - 0.036), (CX - 0.075, CY1 - 0.09, ZF - 0.029), white, bevel=0.002)
avitor.box("cas_grille", C, (CX + 0.02, CY0 + 0.08, ZF - 0.028), (CX + 0.19, CY1 - 0.08, ZF - 0.025), avitor.mat_basic("cas_grille", (0.62, 0.62, 0.60), 0.6), bevel=0.001)
avitor.box("cas_body", C, (CX - 0.2125, CY0 + 0.06, ZF + TF), (CX + 0.2125, CY1 - 0.06, ZF + TF + 0.169), avitor.mat_basic("cas_body", (0.55, 0.56, 0.57), 0.45, 0.3), bevel=0.004)

# ---------------------------------------------------------------- the four-pipe bundle on hangers
ZP = 2.86
chs, chr_ = -1.07, -0.93                    # chilled supply / return, straight into the cassette end
hts, htr = -0.62, -0.48                     # hot supply / return, turning off towards the bathrooms
end = CY0 + 0.12
avitor.pipe_run(C, "chw_s", [(chs, Y0, ZP), (chs, end - 0.06, ZP), (chs, end, ZF + TF + 0.10)], "cold", radius=0.030, clamp_every=1.5, flow=True)
avitor.pipe_run(C, "chw_r", [(chr_, Y0, ZP), (chr_, end - 0.06, ZP), (chr_, end, ZF + TF + 0.10)], "cold", radius=0.030, clamp_every=1.5, flow=True)
avitor.pipe_run(C, "hw_s", [(hts, Y0, ZP), (hts, -1.65, ZP), (X1 - 0.3, -1.65, ZP)], "hot", radius=0.024, clamp_every=1.5, flow=True)
avitor.pipe_run(C, "hw_r", [(htr, Y0, ZP), (htr, -1.85, ZP), (X1 - 0.3, -1.85, ZP)], "hot", radius=0.024, clamp_every=1.5, flow=True)
upvc = avitor.mat_basic("upvc_white", (0.86, 0.86, 0.84), rough=0.35)
avitor.poly_tube("condensate", C, avitor.rounded_path([(CX + 0.12, end + 0.02, ZF + TF + 0.04), (CX + 0.12, Y0, ZF + TF + 0.04)], 0.05), 0.011, upvc)
# hangers: strut channel under the bundle, threaded rods to the slab, every 1.5 m
galv = M["galv"]
for y in (-2.85, -1.35):
    avitor.box("strut", C, (-1.17, y - 0.02, ZP - 0.058), (-0.38, y + 0.02, ZP - 0.034), galv, bevel=0.002)
    for x in (-1.15, -0.40):
        avitor.cyl("rod", C, 0.005, ZT - (ZP - 0.058), (x, y, (ZT + ZP - 0.058) / 2), (0, 0, 0), galv, verts=12)
# a soft warm light inside the opening so the bundle reads
bpy.ops.object.light_add(type="AREA", location=(-1.15, -2.0, ZT - 0.04))
pl = bpy.context.object
pl.data.shape, pl.data.size, pl.data.size_y = "RECTANGLE", 1.6, 2.2
pl.data.energy, pl.data.color = 35, (1.0, 0.86, 0.72)

# ---------------------------------------------------------------- living room
kit.append_asset(f"{A}/bk/Modern_Persian_Rug_37b8e902.blend", C, (-1.4, -0.3, 0.003), rot_z=math.pi / 2, scale=1.0)
kit.face(kit.append_asset(f"{A}/bk/Modern_Sofa___White_7659b663.blend", C, (-2.55, -0.3, 0)), 0)
kit.face(kit.append_asset(f"{MD}/mid_century_lounge_chair/mid_century_lounge_chair_1k.blend", C, (-0.35, -1.6, 0)), 150)
kit.face(kit.append_asset(f"{MD}/modern_arm_chair_01/modern_arm_chair_01_1k.blend", C, (-0.4, 1.3, 0)), 215)
kit.slab("table_top", C, (-1.75, -0.85, 0.36), (-1.15, 0.25, 0.40), marble, tile=1.0, bevel=0.006)
for lx, ly in ((-1.7, -0.8), (-1.2, -0.8), (-1.7, 0.2), (-1.2, 0.2)):
    kit.slab("table_leg", C, (lx - 0.02, ly - 0.02, 0), (lx + 0.02, ly + 0.02, 0.36), oak, bevel=0.003)
for i, c in enumerate(((0.55, 0.05, 0.04), (0.12, 0.2, 0.35), (0.85, 0.8, 0.75))):
    avitor.box("book", C, (-1.68, -0.78 + i * 0.002, 0.40 + i * 0.028), (-1.42, -0.58, 0.425 + i * 0.028), avitor.mat_basic(f"book_{i}", c, 0.6), bevel=0.002)
kit.append_asset(f"{MD}/wooden_bowl_01/wooden_bowl_01_1k.blend", C, (-1.4, 0.0, 0.40), rot_z=0.0)
for i, (dx, dy) in enumerate(((0, 0), (0.05, 0.04), (-0.04, 0.05))):
    kit.append_asset(f"{MD}/food_pomegranate_01/food_pomegranate_01_1k.blend", C, (-1.4 + dx, 0.0 + dy, 0.43 + 0.02 * (i == 2)), rot_z=i)
kit.append_asset(f"{MD}/side_table_01/side_table_01_1k.blend", C, (-2.75, -1.55, 0), rot_z=0.0)
kit.append_asset(f"{MD}/ceramic_vase_02/ceramic_vase_02_1k.blend", C, (-2.75, -1.55, 0.55), rot_z=0.0)
kit.append_asset(f"{MD}/potted_plant_02/potted_plant_02_1k.blend" if os.path.exists(f"{MD}/potted_plant_02/potted_plant_02_1k.blend") else f"{MD}/potted_plant_02/potted_plant_02_2k.blend", C, (-2.7, 2.35, 0), rot_z=1.0, scale=1.4)
kit.append_asset(f"{MD}/pachira_aquatica_01/pachira_aquatica_01_2k.blend", C, (0.2, 2.45, 0), rot_z=2.0, scale=1.1)
kit.append_asset(f"{MD}/potted_plant_01/potted_plant_01_1k.blend", C, (-2.85, -2.75, 0), rot_z=0.5, scale=1.2)
kit.append_asset(f"{MD}/standing_picture_frame_01/standing_picture_frame_01_1k.blend", C, (-2.8, -1.45, 0.55), rot_z=-1.2)

# ---------------------------------------------------------------- kitchen island
IX, IY = 2.2, 0.6
kit.slab("island_body", C, (IX - 1.1, IY - 0.45, 0), (IX + 1.1, IY + 0.45, 0.88), oak, tile=1.0, bevel=0.004)
for mn, mx in (((IX - 1.15, IY - 0.5, 0.88), (IX + 0.06, IY + 0.5, 0.92)), ((IX + 0.64, IY - 0.5, 0.88), (IX + 1.15, IY + 0.5, 0.92)),
               ((IX + 0.06, IY - 0.5, 0.88), (IX + 0.64, IY - 0.19, 0.92)), ((IX + 0.06, IY + 0.19, 0.88), (IX + 0.64, IY + 0.5, 0.92))):
    kit.slab("island_top", C, mn, mx, marble, tile=1.5, bevel=0.003)
kit.slab("counter", C, (X1 - 0.65, -2.6, 0), (X1, 2.4, 0.9), oak, tile=1.0, bevel=0.004)
kit.slab("counter_top", C, (X1 - 0.68, -2.6, 0.9), (X1, 2.4, 0.94), marble, tile=1.5, bevel=0.004)
kit.slab("backsplash", C, (X1 - 0.02, -2.6, 0.94), (X1, 2.4, 1.6), marble, tile=1.5)
faucet = kit.append_asset(f"{A}/bk/Weymouth_Kitchen_Faucet_65b2812a.blend", C, (IX + 0.35, IY + 0.25, 0.92), rot_z=0.0)
steel_dark = avitor.mat_basic("sink_steel", (0.45, 0.45, 0.47), 0.28, 1.0)
kit.slab("sink_floor", C, (IX + 0.08, IY - 0.17, 0.70), (IX + 0.62, IY + 0.17, 0.71), steel_dark)
for mn, mx in (((IX + 0.06, IY - 0.19, 0.70), (IX + 0.08, IY + 0.19, 0.925)), ((IX + 0.62, IY - 0.19, 0.70), (IX + 0.64, IY + 0.19, 0.925)),
               ((IX + 0.06, IY - 0.19, 0.70), (IX + 0.64, IY - 0.17, 0.925)), ((IX + 0.06, IY + 0.17, 0.70), (IX + 0.64, IY + 0.19, 0.925))):
    kit.slab("sink_wall", C, mn, mx, steel_dark, bevel=0.002)
kit.append_asset(f"{MD}/wooden_cutting_board/wooden_cutting_board_1k.blend", C, (IX - 0.6, IY - 0.1, 0.92), rot_z=0.3)
kit.append_asset(f"{MD}/modern_ceiling_lamp_01/modern_ceiling_lamp_01_1k.blend", C, (IX - 0.5, IY, ZF), rot_z=0.0)
kit.append_asset(f"{MD}/modern_ceiling_lamp_01/modern_ceiling_lamp_01_1k.blend", C, (IX + 0.5, IY, ZF), rot_z=0.0)

# ---------------------------------------------------------------- light: dusk through the glass, warm lamps inside
kit.hdri_world(f"{A}/hdri/sunset_jhbcentral_8k.hdr", rot_deg=60.0, strength=0.2)
for (x, y, e) in ((-1.9, 0.6, 160), (1.6, 1.2, 120), (-2.6, -2.5, 70)):
    bpy.ops.object.light_add(type="AREA", location=(x, y, ZF - 0.02))
    L = bpy.context.object
    L.data.shape = "DISK"
    L.data.size = 0.12
    L.data.energy = e
    L.data.color = (1.0, 0.76, 0.52)
bpy.ops.object.light_add(type="POINT", location=(-2.75, -1.55, 0.95))      # table lamp glow by the vase
lamp = bpy.context.object
lamp.data.energy = 25
lamp.data.color = (1.0, 0.62, 0.32)
lamp.data.shadow_soft_size = 0.15
for x in (IX - 0.5, IX + 0.5):
    bpy.ops.object.light_add(type="POINT", location=(x, IY, ZF - 0.75))
    p = bpy.context.object
    p.data.energy = 30
    p.data.color = (1.0, 0.7, 0.42)
    p.data.shadow_soft_size = 0.08
sc.view_settings.exposure = -0.25

# ---------------------------------------------------------------- shot P1: a slow glide under the opening
shots.render_defaults(sc, samples=128)
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots.camera_shot(sc, C, "P1_ceiling", 1, 150, lambda e, a=Vector((1.45, 0.15, 1.30)), b=Vector((0.55, -0.70, 1.55)): a.lerp(b, e),
                  lambda e, a=Vector((-1.45, -1.90, 2.05)), b=Vector((-1.15, -1.95, 2.55)): a.lerp(b, e), 20, 4.0, drift=0.002)
# water moving in the pipes: soft pulses travel along each run, hot warm, chilled cool
for nm, k in (("FLOW_hot", 5.0), ("FLOW_cold", 3.0)):
    nt = bpy.data.materials[nm].node_tree
    nt.nodes["flow_gate"].inputs[1].default_value = 1.0
    nt.nodes["flow_emit"].inputs["Strength"].default_value = k
    mp = nt.nodes["flow_mapping"]
    for f, v in ((1, 0.0), (150, -1.2)):
        mp.inputs["Location"].default_value[0] = v
        mp.inputs["Location"].keyframe_insert("default_value", index=0, frame=f)
    for fc in nt.animation_data.action.fcurves if hasattr(nt.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
sc.frame_start, sc.frame_end = 1, 150
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
