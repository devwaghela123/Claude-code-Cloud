"""Render frames of the machine film.  python render_frames.py <work_dir> <out_dir> <frames: 1,2,5-9> [pct] [samples] [gpu]"""
import bpy, sys, os
W, out, spec = sys.argv[-6], sys.argv[-5], sys.argv[-4]
pct, samples, gpu = int(sys.argv[-3]), int(sys.argv[-2]), sys.argv[-1] == "gpu"
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "machine_scene.blend"))
sc = bpy.context.scene
sc.render.resolution_percentage = pct; sc.cycles.samples = samples
if gpu:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend; prefs.get_devices()
            if any(d.type == backend for d in prefs.devices): break
        except Exception: pass
    for d in prefs.devices: d.use = d.type != "CPU"
    sc.cycles.device = "GPU"; sc.cycles.denoiser = "OPENIMAGEDENOISE"      # OptiX denoiser can't load in the container
    try: sc.cycles.denoising_use_gpu = True
    except Exception: pass
    print("GPU", prefs.compute_device_type, [d.name for d in prefs.devices if d.use])
frames = []
for part in spec.split(","):
    a, _, b = part.partition("-"); frames += list(range(int(a), int(b or a) + 1))
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
