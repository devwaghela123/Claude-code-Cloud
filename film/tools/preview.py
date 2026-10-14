"""Local CPU preview: python preview.py -- scene.blend out_prefix width samples f1,f2,..."""
import sys, bpy
blend, prefix, width, samples, frames = sys.argv[-5:]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.cycles.device = "CPU"
sc.cycles.samples = int(samples)
sc.render.resolution_percentage = int(100 * int(width) / sc.render.resolution_x)
for f in frames.split(","):
    sc.frame_set(int(f))
    sc.render.filepath = f"{prefix}_{int(f):03d}.png"
    bpy.ops.render.render(write_still=True)
