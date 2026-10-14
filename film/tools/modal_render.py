"""Render frames of a packed .blend on Modal GPUs and bring the PNGs back here.

  modal run modal_render.py --blend clipA.blend --frames 36 --outdir out/
  modal run modal_render.py --blend clipA.blend --frames 1-72 --outdir out/ --chunk 18

Cost guards: at most MAX_GPUS containers at once, a hard timeout per chunk, and
containers shut down 2 s after their last job. The .blend must already be in the
`avitor-scenes` volume (modal volume put avitor-scenes <file> /<file>).
"""
import os
import time

import modal

GPU = "L40S"
MAX_GPUS = 8

app = modal.App("avitor-render")
image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libgl1", "libegl1",
                 "libxkbcommon0", "libsm6", "libice6", "libx11-6")
    .pip_install("bpy==5.2.2")
)
scenes = modal.Volume.from_name("avitor-scenes", create_if_missing=True)


@app.function(gpu=GPU, image=image, volumes={"/scenes": scenes}, timeout=1500,
              max_containers=MAX_GPUS, scaledown_window=2)
def render_frames(blend: str, frames: list, samples: int = 0, border: str = "") -> list:
    import bpy
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=f"/scenes/{blend}")
    prefs = bpy.context.preferences.addons["cycles"].preferences
    chosen = None
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                chosen = kind
                break
        except TypeError:
            continue
    for d in prefs.devices:
        d.use = d.type == chosen
    sc = bpy.context.scene
    sc.cycles.device = "GPU"
    sc.cycles.denoising_use_gpu = True
    if samples:
        sc.cycles.samples = samples
    if border:                                   # render only a vertical strip (triptych panels)
        x0, x1 = (float(v) for v in border.split(","))
        sc.render.use_border = True
        sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = x0, x1
        sc.render.border_min_y, sc.render.border_max_y = 0.0, 1.0
    print(f"device={chosen} gpus={[d.name for d in prefs.devices if d.use]} load={time.time() - t0:.1f}s")
    out = []
    for f in frames:
        t = time.time()
        sc.frame_set(f)
        path = f"/tmp/f{f:04d}.png"
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        out.append((f, open(path, "rb").read(), round(time.time() - t, 1)))
        print(f"frame {f}: {out[-1][2]}s")
    return out


def _parse(frames: str) -> list:
    res = []
    for part in frames.split(","):
        a, _, b = part.partition("-")
        res += list(range(int(a), int(b or a) + 1))
    return res


@app.local_entrypoint()
def main(blend: str, frames: str, outdir: str, chunk: int = 18, samples: int = 0, border: str = ""):
    os.makedirs(outdir, exist_ok=True)
    todo = [f for f in _parse(frames) if not os.path.exists(f"{outdir}/f{f:04d}.png")]
    chunks = [todo[i:i + chunk] for i in range(0, len(todo), chunk)]
    t0 = time.time()
    total = 0.0
    for result in render_frames.starmap([(blend, c, samples, border) for c in chunks]):
        for f, png, secs in result:
            open(f"{outdir}/f{f:04d}.png", "wb").write(png)
            total += secs
    print(f"DONE {len(todo)} frames, wall {time.time() - t0:.0f}s, gpu-render {total:.0f}s")
