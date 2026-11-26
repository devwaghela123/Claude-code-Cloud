"""arch_kit: build every kit module once, laid out on a row, save arch_kit.blend and a proof sheet.
cd /tmp && /home/user/bpyenv/bin/python <repo>/assets/standard/arch_kit/build.py [spp]"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import archkit as K  # noqa: E402

SPP = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 48
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; C = bpy.data.collections.new("KIT"); sc.collection.children.link(C); M = K.mats()

bm = K.brick_module(C); bm.location = (-6.0, 0, 0)                                   # the 3 x 4 module itself
K.brick_wall(C, "KIT_brick_wall", -4.8, -2.64, 0.0, 2.04, 0.0, module=bm)           # 3 x 6 modules, repeated
K.wall(C, "KIT_wall_window", -2.2, 0.4, 0.0, 2.6, 0.0, 0.23, M["plaster"], [(-1.7, -0.1, 0.8, 2.2)])
K.window(C, "KIT_window", -1.7, -0.1, 0.8, 2.2, 0.0, panes=2)
K.wall(C, "KIT_wall_door", 0.8, 2.6, 0.0, 2.8, 0.0, 0.23, M["plaster_warm"], [(1.1, 2.3, 0.0, 2.4)])
K.pivot_door(C, "KIT_pivot_door", 1.1, 2.3, 0.0, 2.4, 0.0)
K.slider(C, "KIT_slider", 3.0, 5.4, 0.0, 2.6, 0.0, panels=2)
K.balustrade(C, "KIT_balustrade", 5.8, 7.8, 0.0, 0.0)
K.fins(C, "KIT_fins", 8.2, 9.6, 0.0, 0.0, 2.6)
K.box(C, "KIT_parapet", (10.0, 0.0, 0.0), (11.6, 0.15, 0.9), M["plaster"], 0.004); K.coping(C, "KIT_coping", 10.0, 11.6, 0.0, 0.15, 0.9)
K.plinth(C, "KIT_plinth", 10.0, 11.6, -0.2)
K.downpipe(C, "KIT_downpipe", 12.2, 0.0, 2.8)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "arch_kit.blend"), compress=True)

# proof: one front view, soft daylight
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
bpy.ops.mesh.primitive_plane_add(size=60, location=(3, 5, 0)); bpy.context.object.data.materials.append(M["concrete"])
L = bpy.data.lights.new("Sun", "SUN"); L.energy = 3.5; L.angle = math.radians(2); L.color = (1, 0.92, 0.82)
s = bpy.data.objects.new("Sun", L); s.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(s)
cd = bpy.data.cameras.new("Cam"); cd.lens = 22; cd.shift_y = 0.05; cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam)
cam.location = (3.2, -10.5, 1.3); cam.rotation_euler = (math.radians(90), 0, 0); sc.camera = cam
sc.render.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
sc.render.resolution_x, sc.render.resolution_y = 2160, 720; sc.view_settings.view_transform = "AgX"
sc.render.filepath = os.path.join(HERE, "proof.jpg"); sc.render.image_settings.file_format = "JPEG"
bpy.ops.render.render(write_still=True)
print("KIT built:", len([o for o in C.objects]), "objects")
