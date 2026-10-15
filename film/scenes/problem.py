"""'The hard way' panels, framed for a vertical centre strip of a 1280x720 frame.
P1: split-AC outdoor units on a building wall, blowing heat away. P2: a water heater burning power.

python problem.py -- <out.blend>      env: ASSETS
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
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
M = avitor.materials()
wallmat = kit.material_from(f"{A}/tex/damaged_plaster/damaged_plaster_2k.blend")
tiles = kit.material_from(f"{A}/tex/concrete_floor_02/concrete_floor_02_2k.blend")
ac_white = avitor.mat_powder("ac_body", (0.72, 0.72, 0.70), rough=0.5, bottom=(0.0, 0.6))


def heat_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = 0.0
    vol.inputs["Emission Color"].default_value = (1.0, 0.32, 0.05, 1)
    vol.inputs["Color"].default_value = (1.0, 0.6, 0.4, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "heat_map"
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.5
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Distortion"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["From Min"].default_value = 0.5
    r.inputs["From Max"].default_value = 0.8
    nt.links.new(nz.outputs["Fac"], r.inputs["Value"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    fade = nt.nodes.new("ShaderNodeMapRange")          # strongest at the grille, fading into the street
    fade.interpolation_type = "SMOOTHSTEP"
    fade.inputs["From Min"].default_value = 0.0
    fade.inputs["From Max"].default_value = 1.0
    fade.inputs["To Min"].default_value = 0.0
    fade.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Y"], fade.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(r.outputs["Result"], mul.inputs[0])
    nt.links.new(fade.outputs["Result"], mul.inputs[1])
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.name = "heat_gain"
    k.inputs[1].default_value = 14.0
    nt.links.new(mul.outputs[0], k.inputs[0])
    nt.links.new(k.outputs[0], vol.inputs["Emission Strength"])
    dk = nt.nodes.new("ShaderNodeMath"); dk.operation = "MULTIPLY"; dk.inputs[1].default_value = 2.5
    nt.links.new(mul.outputs[0], dk.inputs[0])
    nt.links.new(dk.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], nt.nodes["Material Output"].inputs["Volume"])
    return m


# ---------------------------------------------------------------- P1: building wall with three split ACs
kit.slab("building", C, (-6, 0.0, -2), (6, 0.3, 14), wallmat, tile=3.0)
for i in range(6):
    z = -0.2 + i * 3.0
    kit.slab("floor_band", C, (-6, -0.06, z), (6, 0.0, z + 0.25), avitor.mat_basic("band", (0.55, 0.53, 0.5), 0.8), bevel=0.01)
heat = heat_material("heat_air")
for i, z in enumerate((1.0, 4.0, 7.0)):
    x = -0.3 + 0.25 * (i % 2)
    avitor.box("ac_case", C, (x - 0.42, -0.32, z), (x + 0.42, -0.02, z + 0.58), ac_white, bevel=0.012)
    gx, gz = x - 0.12, z + 0.29
    avitor.cyl("ac_hole", C, 0.22, 0.02, (gx, -0.325, gz), (math.pi / 2, 0, 0), M["dark"], verts=64)
    for k in range(7):
        avitor.torus("ac_ring", C, 0.04 + k * 0.03, 0.0025, (gx, -0.335, gz), (math.pi / 2, 0, 0), M["grille"], seg=64)
    for k in range(2):
        a = math.radians(45 + 90 * k)
        d = Vector((math.cos(a), 0, math.sin(a))) * 0.23
        avitor.poly_tube("ac_spoke", C, [Vector((gx, -0.338, gz)) - d, Vector((gx, -0.338, gz)) + d], 0.003, M["grille"])
    for k in range(10):
        avitor.box("ac_vent", C, (x + 0.2, -0.325, z + 0.08 + k * 0.045), (x + 0.38, -0.32, z + 0.1 + k * 0.045), M["dark"], bevel=0)
    for sx in (-1, 1):
        avitor.box("ac_bracket", C, (x + sx * 0.3 - 0.02, -0.4, z - 0.06), (x + sx * 0.3 + 0.02, 0.0, z - 0.02), M["galv"], bevel=0.003)
    avitor.poly_tube("ac_pipe", C, avitor.rounded_path([(x + 0.42, -0.15, z + 0.12), (x + 0.6, -0.15, z + 0.12), (x + 0.6, -0.06, z + 0.12), (x + 0.6, -0.06, z - 1.5)], 0.06), 0.012, M["foam"])
    dom = kit.slab("heat", C, (gx - 0.45, -2.4, gz - 0.45), (gx + 0.45, -0.34, gz + 0.5), heat)
    dom.data.materials.clear()
    dom.data.materials.append(heat)
    # generated Y runs 0 (street) -> 1 (grille): mirror so the fade starts at the grille
    dom.scale = (1, 1, 1)

# ---------------------------------------------------------------- P2: water heater in a utility room (offset far away)
O = Vector((40, 0, 0))
kit.slab("room_floor", C, O + Vector((-2, -3, -0.1)), O + Vector((2, 1, 0)), tiles, tile=1.2)
kit.slab("room_wall", C, O + Vector((-2, 0.6, 0)), O + Vector((2, 0.8, 3)), avitor.mat_basic("tile_wall", (0.62, 0.62, 0.6), 0.25), bevel=0.0)
for i in range(13):
    kit.slab("grout", C, O + Vector((-2 + i * 0.3, 0.598, 0)), O + Vector((-1.995 + i * 0.3, 0.6, 3)), M["dark"])
heater = avitor.cyl("heater", C, 0.32, 1.5, tuple(O + Vector((0, 0.15, 0.95))), (0, 0, 0), M["panel"], verts=96, bevel=0.03)
cut = avitor.box("heater_cut", C, tuple(O + Vector((-0.2, -0.4, 0.35))), tuple(O + Vector((0.2, 0.22, 1.45))), M["dark"], bevel=0)
bo = heater.modifiers.new("cutaway", "BOOLEAN")
bo.object = cut
heater.modifiers.move(len(heater.modifiers) - 1, 0)
cut.hide_render = cut.hide_viewport = True
glow = bpy.data.materials.new("element_glow")
glow.use_nodes = True
gn = glow.node_tree
gn.nodes.remove(gn.nodes["Principled BSDF"])
ge = gn.nodes.new("ShaderNodeEmission")
ge.name = "glow"
ge.inputs["Color"].default_value = (1.0, 0.22, 0.03, 1)
ge.inputs["Strength"].default_value = 18.0
gn.links.new(ge.outputs[0], gn.nodes["Material Output"].inputs["Surface"])
coil = []
for k in range(260):
    t = k / 259
    a = t * math.pi * 2 * 9
    coil.append(O + Vector((0.11 * math.cos(a), 0.15 + 0.11 * math.sin(a), 0.45 + 0.9 * t)))
avitor.poly_tube("element", C, coil, 0.012, glow)
avitor.cyl("gauge", C, 0.06, 0.03, tuple(O + Vector((0.22, -0.18, 1.55))), (math.radians(80), 0, math.radians(-35)), M["steel"], bevel=0.006)
for x in (-0.12, 0.12):
    avitor.poly_tube("heater_pipe", C, avitor.rounded_path([O + Vector((x, 0.15, 1.7)), O + Vector((x, 0.15, 2.2)), O + Vector((x, 0.55, 2.2))], 0.08), 0.022, M["steel"])
avitor.poly_tube("cable", C, avitor.rounded_path([O + Vector((0.3, 0.2, 0.6)), O + Vector((0.7, 0.2, 0.6)), O + Vector((0.7, 0.55, 0.6)), O + Vector((0.7, 0.55, 2.5))], 0.06), 0.01, M["dark"])

# ---------------------------------------------------------------- light, shots
kit.hdri_world(f"{A}/hdri/qwantani_late_afternoon_puresky_4k.hdr", rot_deg=60.0, strength=1.0)
bpy.ops.object.light_add(type="AREA", location=tuple(O + Vector((-1.0, -1.5, 2.6))))
ul = bpy.context.object
ul.data.size = 1.2
ul.data.energy = 120
ul.data.color = (0.85, 0.9, 1.0)
kit.look_at(ul, O + Vector((0, 0.2, 1.0)))
shots.render_defaults(sc, samples=160)
sc.render.fps = 30
sc.view_settings.exposure = -0.6
s1 = shots.camera_shot(sc, C, "P1_acs", 1, 420, lambda e: Vector((0.9, -9.0, 1.4)).lerp(Vector((0.7, -7.6, 1.6)), e),
                       lambda e: Vector((-0.25, -0.3, 4.2)).lerp(Vector((-0.25, -0.3, 4.3)), e), 35, 5.6)
s2 = shots.camera_shot(sc, C, "P2_heater", 421, 330, lambda e: (O + Vector((0.5, -3.9, 1.25))).lerp(O + Vector((0.3, -3.3, 1.2)), e),
                       lambda e: (O + Vector((0.0, 0.1, 0.95))).lerp(O + Vector((0.0, 0.1, 0.95)), e), 40, 4.0)
sc.frame_start, sc.frame_end = 1, 750
hm = heat.node_tree.nodes["heat_map"]
for f in range(1, 751, 3):
    hm.inputs["Location"].default_value = (0.0, f * 0.028, -f * 0.0048)     # blows away from the wall and rises
    hm.inputs["Location"].keyframe_insert("default_value", frame=f)
for f in range(421, 751, 6):                                              # the element flickers as it burns
    ge.inputs["Strength"].default_value = 18.0 + 3.0 * math.sin(f * 0.7)
    ge.inputs["Strength"].keyframe_insert("default_value", frame=f)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
