"""Render chosen frames of a built Film 05 v2 scene on the GPU (OptiX if present, else CUDA, else CPU).
blender -b <scene.blend> --python render_frames.py -- <out_dir> <frames: "a-b" or "f1,f2,..."> [preview]"""
import bpy, sys, os, time
args = sys.argv[sys.argv.index("--") + 1:]
out, spec = args[0], args[1]; preview = len(args) > 2 and args[2] == "preview"
os.makedirs(out, exist_ok=True)
prefs = bpy.context.preferences.addons["cycles"].preferences
kind = "NONE"
for k in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = k; prefs.get_devices()
        if any(d.type == k for d in prefs.devices): kind = k; break
    except TypeError: pass
for d in prefs.devices: d.use = d.type == kind
sc = bpy.context.scene; sc.cycles.device = "GPU" if kind != "NONE" else "CPU"
sc.render.use_persistent_data = True          # keep the synced scene + BVH between frames (was rebuilt every frame)
if kind == "OPTIX": sc.cycles.denoiser = "OPTIX"
if preview: sc.render.resolution_x, sc.render.resolution_y = 640, 360; sc.cycles.samples = 24
frames = [f for part in spec.split(",") for f in (range(int(part.split("-")[0]), int(part.split("-")[1]) + 1) if "-" in part else [int(part)])]
print("DEVICE", kind, "frames", len(frames))
for f in frames:
    p = os.path.join(out, f"f{f:05d}.jpg")
    if os.path.exists(p): continue
    t0 = time.time(); sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    print("FRAME", f, round(time.time() - t0, 2), "s", flush=True)
