"""blender -b --python gpu_test.py -- <out.json>: which GPU Cycles sees, and how fast Cycles and EEVEE render 720p."""
import json, sys, time
import bpy

out = sys.argv[-1]
prefs = bpy.context.preferences.addons["cycles"].preferences
found = {}
for kind in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        found[kind] = [d.name for d in prefs.devices if d.type == kind]
    except TypeError:
        found[kind] = []
kind = "OPTIX" if found.get("OPTIX") else "CUDA"
prefs.compute_device_type = kind
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == kind
sc = bpy.context.scene
bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 1))
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.object.light_add(type="SUN", location=(3, -3, 6))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.location = (0, -6, 2.5)
cam.rotation_euler = (1.25, 0, 0)
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
res = {"devices": found, "using": kind}
sc.render.engine = "CYCLES"
sc.cycles.device = "GPU"
sc.cycles.samples = 128
sc.cycles.use_denoising = True
sc.render.filepath = out.replace(".json", "_cycles.png")
t = time.time(); bpy.ops.render.render(write_still=True); res["cycles_720p_128spp_s"] = round(time.time() - t, 2)
sc.render.engine = "BLENDER_EEVEE"
sc.render.filepath = out.replace(".json", "_eevee.png")
t = time.time(); bpy.ops.render.render(write_still=True); res["eevee_720p_s"] = round(time.time() - t, 2)
json.dump(res, open(out, "w"), indent=1)
print("GPUTEST", json.dumps(res))
