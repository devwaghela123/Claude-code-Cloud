"""Proof clip A, "Meet AVITOR": the unit and its tank on a Mumbai-style terrace at golden hour.

Run:  python clipA_terrace.py -- <out.blend>
Needs env ASSETS (asset root) and AVITOR_LOGO_SVG.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Vector
import avitor
import kit

OUT = sys.argv[-1]
A = os.environ["ASSETS"]
FRAMES = 72

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
sc.frame_start, sc.frame_end = 1, FRAMES

# ---- the product
unit = avitor.build_unit(C, logo_svg=os.environ["AVITOR_LOGO_SVG"])
tank = avitor.build_tank(C, location=(-1.0, 0.02, 0))
avitor.build_pipes(C, unit, tank, floor_z=0.0)
fan = bpy.data.objects[unit["fan"]]
drv = fan.driver_add("rotation_euler", 1).driver
drv.expression = "frame * 0.42"

# ---- the terrace
deck = kit.material_from(f"{A}/tex/wood_floor_deck/wood_floor_deck_2k.blend")
_b = next(n for n in deck.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
_lk = _b.inputs["Roughness"].links
_add = deck.node_tree.nodes.new("ShaderNodeMath"); _add.operation = "ADD"; _add.use_clamp = True
_add.inputs[1].default_value = 0.28
if _lk:
    deck.node_tree.links.new(_lk[0].from_socket, _add.inputs[0])
else:
    _add.inputs[0].default_value = _b.inputs["Roughness"].default_value
deck.node_tree.links.new(_add.outputs[0], _b.inputs["Roughness"])   # drier, sun-baked deck
plaster = kit.material_from(f"{A}/tex/painted_plaster_wall/painted_plaster_wall_2k.blend")
coping = kit.material_from(f"{A}/tex/concrete_floor_02/concrete_floor_02_2k.blend")
kit.slab("deck", C, (-6, -6, -0.05), (6, 2.0, 0.0), deck, tile=1.8)
steel = avitor.materials()["steel"]
kit.glass_railing(C, (-3.5, 1.25), (6.0, 1.25), coping, steel)
kit.glass_railing(C, (-3.5, -6.0), (-3.5, 1.25), coping, steel)
# built-in planter along the back parapet
kit.slab("planter_bed", C, (0.9, 0.62, 0), (3.6, 1.15, 0.42), plaster, tile=2.0, bevel=0.004)
soil = bpy.data.materials.new("soil")
soil.use_nodes = True
soil.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.035, 0.022, 0.014, 1)
soil.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
kit.slab("planter_soil", C, (0.94, 0.66, 0.40), (3.56, 1.11, 0.41), soil)

# ---- plants (Poly Haven, CC0)
M = f"{A}/models"
kit.append_asset(f"{M}/shrub_02/shrub_02_2k.blend", C, (1.7, 0.92, 0.40), rot_z=0.4, scale=0.55)
kit.append_asset(f"{M}/shrub_02/shrub_02_2k.blend", C, (3.0, 0.90, 0.40), rot_z=2.2, scale=0.5)
kit.append_asset(f"{M}/potted_plant_02/potted_plant_02_2k.blend", C, (0.95, -0.35, 0), rot_z=1.0, scale=1.25)
kit.append_asset(f"{M}/pachira_aquatica_01/pachira_aquatica_01_2k.blend", C, (-1.75, 0.70, 0), rot_z=0.3, scale=1.0)
kit.append_asset(f"{M}/planter_box_01/planter_box_01_2k.blend", C, (-2.75, 0.85, 0), rot_z=0.0)
kit.append_asset(f"{M}/calathea_orbifolia_01/calathea_orbifolia_01_2k.blend", C, (-2.95, 0.85, 0.40), rot_z=0.8, scale=0.8)
kit.append_asset(f"{M}/potted_plant_04/potted_plant_04_2k.blend", C, (-2.45, 0.85, 0.40), rot_z=0.2, scale=1.3)

# ---- light: low golden sun from behind-left, city sky all around
kit.hdri_world(f"{A}/hdri/sunset_jhbcentral_8k.hdr", rot_deg=152.0, strength=0.6)
kit.sun(azimuth_deg=195, elevation_deg=11, strength=7.0, color=(1.0, 0.64, 0.36), angle_deg=1.2)
bpy.ops.object.light_add(type="AREA", location=(-2.4, -3.6, 1.6))   # soft bounce from camera side
bounce = bpy.context.object
bounce.data.size = 2.5
bounce.data.energy = 35
bounce.data.color = (1.0, 0.86, 0.74)
kit.look_at(bounce, (-0.4, 0, 0.7))

# ---- camera: slow lateral glide past the foreground plant, revealing unit + tank
bpy.ops.object.camera_add()
cam = bpy.context.object
sc.camera = cam
cam.data.lens = 40
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 1.8
target = bpy.data.objects.new("cam_target", None)
C.objects.link(target)
target.location = (-0.45, 0.0, 0.66)
cam.data.dof.focus_object = target
tc = cam.constraints.new("TRACK_TO")
tc.target = target
tc.track_axis = "TRACK_NEGATIVE_Z"
tc.up_axis = "UP_Y"
# slow orbit around the target with a gentle pull-back (Apple-style reveal)
for f in range(1, FRAMES + 1, 4):
    t = (f - 1) / (FRAMES - 1)
    e = t * t * (3 - 2 * t)                       # smoothstep ease
    az = math.radians(243 - 13 * e)
    dist = 3.35 + 0.55 * e
    p = target.location + Vector((math.cos(az) * dist, math.sin(az) * dist, 0.34 + 0.10 * e))
    kit.key(cam, "location", f, p)
for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
    for kp in fc.keyframe_points:
        kp.interpolation = "BEZIER"
        kp.easing = "EASE_IN_OUT"

kit.render_settings(sc)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
