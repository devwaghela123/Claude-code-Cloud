"""Render many shots in one Modal run, so each GPU container starts once and works through many chunks.

  modal run modal_batch.py --jobs jobs.json --samples 64

jobs.json: [{"blend": "v10_shaft.blend", "frames": "1-240", "outdir": "/local/dir"}, ...]  (blends already in the
`avitor-scenes` volume). Chunks from all shots are interleaved, so a warm container keeps its compiled GPU kernels.
OptiX's kernel cache lives on the volume too, so new containers skip most of the compile.

Cost guards: MAX_GPUS containers at most, a hard timeout per chunk, containers stop 20 s after their last chunk.
Frames already on disk are skipped, so a re-run only renders what's missing.
"""
import json
import os
import time

import modal

GPU = "L40S"
MAX_GPUS = int(os.environ.get("MAX_GPUS", "8"))   # per job (render/f05v2/*.json "gpus")
CACHE = "/scenes/_optix_cache"

app = modal.App("avitor-batch")
image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libgl1", "libegl1",
                 "libxkbcommon0", "libsm6", "libice6", "libx11-6")
    .pip_install("bpy==5.2.2")
    .env({"OPTIX_CACHE_PATH": CACHE, "OPTIX_CACHE_MAXSIZE": "4294967296"})
)
scenes = modal.Volume.from_name("avitor-scenes", create_if_missing=True)


@app.function(gpu=GPU, image=image, volumes={"/scenes": scenes}, timeout=1500,
              max_containers=MAX_GPUS, scaledown_window=20)
def render_chunk(blend: str, frames: list, samples: int) -> list:
    import bpy
    os.makedirs(CACHE, exist_ok=True)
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
    sc.render.use_persistent_data = True
    if samples:
        sc.cycles.samples = samples
    sc.render.image_settings.file_format = "JPEG"           # ~0.6 MB a 1080p frame at q95 instead of ~3 MB as PNG
    sc.render.image_settings.quality = 95
    out = []
    for f in frames:
        t = time.time()
        sc.frame_set(f)
        path = f"/tmp/f{f:04d}.jpg"
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        out.append((f, open(path, "rb").read(), round(time.time() - t, 1), blend))   # results arrive out of order: carry the blend
    print(f"{blend} {frames[0]}-{frames[-1]} device={chosen} open={time.time() - t0 - sum(o[2] for o in out):.0f}s "
          f"frames={[o[2] for o in out][:3]}...")
    try:
        scenes.commit()                          # keep the compiled kernels for the next container
    except Exception as e:                      # noqa: BLE001 (a cache that fails to save only costs compile time)
        print("cache commit skipped:", e)
    return out


def _parse(frames: str) -> list:
    res = []
    for part in frames.split(","):
        a, _, b = part.partition("-")
        res += list(range(int(a), int(b or a) + 1))
    return res


@app.local_entrypoint()
def main(jobs: str, samples: int = 64, chunk: int = 30):
    plan = json.load(open(jobs))
    per_shot = []
    for j in plan:
        os.makedirs(j["outdir"], exist_ok=True)
        todo = [f for f in _parse(j["frames"]) if not any(os.path.exists(f"{j['outdir']}/f{f:04d}.{x}") for x in ("jpg", "png"))]
        per_shot.append([(j["blend"], todo[i:i + chunk], j["outdir"]) for i in range(0, len(todo), chunk)])
    calls = []
    while any(per_shot):                         # interleave shots so no container waits on one long shot
        for q in per_shot:
            if q:
                calls.append(q.pop(0))
    print(f"{len(calls)} chunks, {sum(len(c[1]) for c in calls)} frames")
    t0, total, done = time.time(), 0.0, 0
    outdirs = {c[0]: c[2] for c in calls}
    # spend guard: containers bill ~CONTAINER_USD_S each second they are up (measured: $3.54 for 8 L40S x 622 s);
    # stop the run (Modal cancels the queued chunks) once the estimate reaches BUDGET_USD
    budget = float(os.environ.get("BUDGET_USD", "0") or 0); rate = float(os.environ.get("CONTAINER_USD_S", "0.00071"))
    nframes = sum(len(c[1]) for c in calls)
    for result in render_chunk.starmap([(c[0], c[1], samples) for c in calls], order_outputs=False):
        for f, png, secs, blend in result:
            open(f"{outdirs[blend]}/f{f:04d}.jpg", "wb").write(png)
            total += secs
            done += 1
        wall = time.time() - t0; spent = wall * min(MAX_GPUS, len(calls)) * rate
        proj = spent + (nframes - done) * (total / max(done, 1)) / max(MAX_GPUS, 1) * min(MAX_GPUS, len(calls)) * rate / 0.75 if done else 0
        print(f"chunk {result[0][0]}-{result[-1][0]} ok · {done}/{nframes} frames · {wall:.0f}s · spent ~${spent:.2f} · projected ~${proj:.2f}", flush=True)
        if budget and spent >= budget:
            print(f"BUDGET STOP at ~${spent:.2f}: {done} of {nframes} frames done"); break
    print(f"DONE {done} frames, wall {time.time() - t0:.0f}s, gpu-render {total:.0f}s, shots {len(outdirs)}")
