"""Studio look-dev of the AVITOR unit + tank. Args: out.png width samples [view]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Vector
import avitor

out, width, samples = sys.argv[-4], int(sys.argv[-3]), int(sys.argv[-2])
view = sys.argv[-1]
LOGO = os.environ["AVITOR_LOGO_SVG"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
coll = sc.collection
unit = avitor.build_unit(coll, logo_svg=LOGO)
tank = avitor.build_tank(coll, location=(-1.0, 0.02, 0))
avitor.build_pipes(coll, unit, tank)
bpy.ops.mesh.primitive_plane_add(size=30)
fl = bpy.context.object
m = bpy.data.materials.new("floor"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.35, 0.36, 1)
m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
fl.data.materials.append(m)
def look(ob, target):
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (Vector(target) - ob.location).to_track_quat("-Z", "Y")
for loc, size, power, col in (((-3, -3, 3.2), 3, 900, (1, 0.97, 0.92)), ((3.5, -1.5, 2.2), 2, 350, (0.9, 0.95, 1)), ((0.5, 3.5, 2.5), 2.5, 500, (1, 1, 1))):
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object
    L.data.size = size; L.data.energy = power; L.data.color = col; look(L, (0, 0, 0.7))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.055, 1)
cams = {"front34": ((-2.2, -3.2, 1.35), (-0.35, 0, 0.62), 45), "back34": ((2.4, 3.0, 1.5), (-0.1, 0, 0.62), 45),
        "fan": ((-0.35, -1.25, 1.05), (0, -0.23, 0.93), 60), "logo": ((0.25, -0.9, 0.62), (0, -0.23, 0.53), 70)}
loc, tgt, lens = cams[view]
bpy.ops.object.camera_add(location=loc); cam = bpy.context.object; look(cam, tgt); cam.data.lens = lens
sc.camera = cam
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x = width; sc.render.resolution_y = int(width * 9 / 16); sc.render.filepath = out
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
bpy.ops.render.render(write_still=True)
