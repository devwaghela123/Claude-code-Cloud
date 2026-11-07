import bpy, sys, math, mathutils, numpy as np
stl, campath, out, W_IMG, H_IMG, sy = sys.argv[-6], sys.argv[-5], sys.argv[-4], int(sys.argv[-3]), int(sys.argv[-2]), float(sys.argv[-1])
p = np.load(campath)
Wf, Df, yaw, pitch, dist, f, cx, cy, tz = p
UX, YC, FOOT, HB = 26.25, 3.0, 1.2, 81.3
k = HB - FOOT
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=stl); o = bpy.context.selected_objects[0]
m = bpy.data.materials.new("w"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.85, 0.84, 0.8, 1); o.data.materials.append(m)
t = mathutils.Vector((UX, YC, FOOT + tz * k))
c = t + mathutils.Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch))) * dist * k
if sy < 0:   # the coil-side view: the camera looked at the back, so mirror it through the machine centre
    c = mathutils.Vector((2 * UX - c.x, 2 * YC - c.y, c.z))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
cam.location = c; cam.rotation_euler = (t - c).to_track_quat('-Z', 'Y').to_euler()
cd = cam.data; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = f * 36 / W_IMG; cd.clip_start = 1; cd.clip_end = 5000
cd.shift_x = -(cx - W_IMG / 2) / max(W_IMG, H_IMG); cd.shift_y = (cy - H_IMG / 2) / max(W_IMG, H_IMG)
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = W_IMG, H_IMG; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16
sc.render.film_transparent = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1.5
l = bpy.data.lights.new("s", 'SUN'); l.energy = 3; lo = bpy.data.objects.new("s", l); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(50), 0, math.radians(-30))
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
