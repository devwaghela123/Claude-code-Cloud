"""Film 01 v10: the tower from across the street at dusk. Every floor has the same flats: a full glass living room, its
balcony, and beside it the louvred HVAC shaft where the flat's own outdoor unit lives (like the v9 flat, floor 0).

  python film01_v10_tower.py -- <out.blend> <shot: ext_open | ext_close>

The facade is one floor module instanced up and down the tower (cheap to render); the city is lib/city.py.
"""
import math
import os
import random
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
FLOOR_H = 3.2
DY1 = 8.6                      # facade line (the flat's balcony edge and shaft louvres)
BAY = 7.2                      # one flat's frontage: 5.2 m glass + balcony, 1.8 m shaft, 0.2 m wall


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


def interior_mat(name="interior_glow", strength=2.2, color=(1.0, 0.74, 0.46), dark_share=0.25):
    """A lit flat seen from outside; the same random per flat switches its cove, downlights and walls together."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    rg = nt.nodes.new("ShaderNodeValToRGB")
    rg.color_ramp.elements[0].position, rg.color_ramp.elements[0].color = dark_share, (0.0, 0.0, 0.0, 1)
    rg.color_ramp.elements[1].position, rg.color_ramp.elements[1].color = dark_share + 0.02, (1.0, 1.0, 1.0, 1)
    nt.links.new(oi.outputs["Random"], rg.inputs["Fac"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sz.inputs["Vector"])
    up = nt.nodes.new("ShaderNodeMapRange")
    up.inputs["To Min"].default_value, up.inputs["To Max"].default_value = 0.6, 1.4
    nt.links.new(sz.outputs["Z"], up.inputs["Value"])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(rg.outputs["Color"], m1.inputs[0])
    nt.links.new(up.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m2.inputs[1].default_value = strength
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(m2.outputs[0], e.inputs["Strength"])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


concrete = avitor.mat_basic("facade_white", (0.46, 0.45, 0.43), rough=0.7)
soffit = avitor.mat_basic("soffit", (0.30, 0.29, 0.28), rough=0.85)
anod = avitor.mat_basic("louvre_anodised", (0.045, 0.045, 0.05), rough=0.38, metal=0.85)
blackm = avitor.mat_basic("frame_black", (0.02, 0.02, 0.022), rough=0.3, metal=0.6)
glass = kit.glass_material()
back_wall = interior_mat("interior_wall", strength=0.22, color=(1.0, 0.80, 0.60))
cove = interior_mat("interior_cove", strength=7.0, color=(1.0, 0.76, 0.48))
spots = interior_mat("interior_spots", strength=9.0, color=(1.0, 0.80, 0.55))
floor_glow = interior_mat("interior_floor", strength=0.35, color=(1.0, 0.82, 0.62))
room_dark = avitor.mat_basic("room_dark", (0.05, 0.045, 0.04), rough=0.8)
shaft_inside = emit("shaft_batten_glow", (0.85, 0.92, 1.0), 0.35)

# ---------------------------------------------------------------- one floor module, two flats (mirrored), as a collection
mod = bpy.data.collections.new("floor_module")
bpy.context.scene.collection.children.link(mod)
for side in (0, 1):
    ox = side * BAY
    kit.slab("slab_edge", mod, (ox, DY1 - 3.1, -0.30), (ox + BAY, DY1 + 0.08, 0.0), concrete)
    kit.slab("balcony_soffit", mod, (ox, DY1 - 3.0, FLOOR_H - 0.31), (ox + 5.2, DY1, FLOOR_H - 0.30), soffit)
    kit.slab("glass_wall", mod, (ox, 5.6, 0.0), (ox + 5.2, 5.62, 2.75), glass)
    kit.slab("interior", mod, (ox, 0.0, 0.0), (ox + 5.2, 0.02, 2.75), back_wall)
    kit.slab("room_floor", mod, (ox, 0.0, -0.01), (ox + 5.2, 5.6, 0.0), floor_glow)
    kit.slab("room_ceiling", mod, (ox, 0.0, 2.75), (ox + 5.2, 5.6, 2.77), room_dark)
    kit.slab("room_side", mod, (ox - 0.02, 0.0, 0.0), (ox, 5.6, 2.75), room_dark)
    kit.slab("room_cove", mod, (ox + 0.1, 5.40, 2.73), (ox + 5.1, 5.45, 2.745), cove)
    for (dx, dy) in ((1.2, 1.4), (3.0, 1.4), (1.2, 3.6), (3.0, 3.6), (4.4, 2.5)):
        avitor.cyl("room_spot", mod, 0.05, 0.004, (ox + dx, dy, 2.745), (0, 0, 0), spots, verts=16)
    kit.slab("sofa_shape", mod, (ox + 0.6, 1.8, 0.0), (ox + 2.6, 2.7, 0.75), room_dark)
    for i in range(5):
        x = ox + i * 5.2 / 4
        kit.slab("mullion", mod, (x - 0.025, 5.58, 0.0), (x + 0.025, 5.64, 2.75), blackm)
    kit.slab("rail_glass", mod, (ox, DY1 - 0.02, 0.0), (ox + 5.2, DY1 - 0.008, 1.05), glass)
    kit.slab("rail_top", mod, (ox, DY1 - 0.035, 1.05), (ox + 5.2, DY1 + 0.005, 1.09), avitor.mat_basic("rail_steel", (0.75, 0.76, 0.78), 0.25, 1.0))
    kit.slab("party_wall", mod, (ox + 5.2, 5.6, 0.0), (ox + 5.35, DY1, FLOOR_H - 0.3), concrete)
    kit.slab("shaft_back", mod, (ox + 5.35, 5.6, 0.0), (ox + 7.0, 5.7, FLOOR_H - 0.3), shaft_inside)
    kit.slab("shaft_wall", mod, (ox + 7.0, 5.6, 0.0), (ox + BAY, DY1, FLOOR_H - 0.3), concrete)
    z = 0.08
    while z < FLOOR_H - 0.36:                                   # the louvre screen, blades at 12 deg
        b = avitor.box("louvre", mod, (ox + 5.36, DY1 - 0.09, z - 0.003), (ox + 6.99, DY1, z + 0.003), anod, bevel=0)
        b.rotation_euler = (math.radians(-12), 0, 0)
        z += 0.12
    for x0 in (ox + 5.35, ox + 6.95):
        kit.slab("louvre_post", mod, (x0, DY1 - 0.10, 0.0), (x0 + 0.05, DY1, FLOOR_H - 0.3), anod)
    kit.slab("planter", mod, (ox + 0.6, DY1 - 0.55, 0.0), (ox + 1.6, DY1 - 0.15, 0.45), avitor.mat_basic("planter", (0.25, 0.24, 0.23), 0.6))
bpy.context.view_layer.layer_collection.children["floor_module"].exclude = True   # rendered only through its instances

random.seed(5)
for fl in range(-18, 14):                                       # floors below and above ours (floor 0)
    for col in range(-2, 3):
        inst = bpy.data.objects.new(f"floor_{fl}_{col}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = mod
        inst.location = (col * 2 * BAY, 0, fl * FLOOR_H)
        C.objects.link(inst)
kit.slab("crown", C, (-2 * 2 * BAY, -22.0, 14 * FLOOR_H), (3 * 2 * BAY, DY1 + 0.2, 14 * FLOOR_H + 2.5), concrete)
tower_win = city.window_material("tower_side", centre=(3.5, DY1, 0.0), lit=0.55, strength=1.6, cell=(3.6, 3.2))
tw = avitor.box("tower_core", C, (-2 * 2 * BAY + 0.2, -22.0, -95.0), (3 * 2 * BAY - 0.2, -0.2, 14 * FLOOR_H), tower_win, bevel=0)
kit.slab("tower_side_E", C, (3 * 2 * BAY - 0.2, -22.0, -95.0), (3 * 2 * BAY, DY1 + 0.1, 14 * FLOOR_H), tower_win)

# ---------------------------------------------------------------- city, sky, a little street light on the facade
city.night_world(sc)
city.towers(C, (3.5, DY1), arc=(-170, 350), n=700, dist=(160, 1600), seed=21)
bpy.ops.object.light_add(type="AREA", location=(3.5, DY1 + 40, -20))
fill = bpy.context.object
fill.rotation_euler = (math.radians(-60), 0, 0)
fill.data.size, fill.data.energy, fill.data.color = 60, 9000, (0.55, 0.62, 0.95)
fill.visible_camera = fill.visible_glossy = fill.visible_transmission = False

shots.render_defaults(sc, samples=64)
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
SHOTS = {
    "ext_open": (255, (48.0, 82.0, -9.0), (27.0, 44.0, -2.5), (8.0, DY1, 6.0), (5.4, DY1, 1.6), 35, 8.0),
    "ext_close": (180, (27.0, 44.0, -2.5), (55.0, 96.0, -12.0), (5.4, DY1, 1.6), (8.0, DY1, 10.0), 35, 8.0),
}
n, p0, p1, t0, t1, lens, fs = SHOTS[SHOT]
shots.camera_shot(sc, C, f"v10_{SHOT}", 1, n, lambda e, a=Vector(p0), b=Vector(p1): a.lerp(b, e),
                  lambda e, a=Vector(t0), b=Vector(t1): a.lerp(b, e), lens, fs, drift=0.01)
sc.frame_start, sc.frame_end = 1, n
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
