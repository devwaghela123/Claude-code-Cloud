"""Hotel stills on Modal GPUs: one container per scene group, all in parallel, PNGs back here.

  modal run film/tools/modal_hotel_stills.py --outdir render/results/hotel_stills_v4 [--res 1920] [--spp 128]

Each container runs film/hotel/hotel_stills.py --preview <group> (the same builder, preflight, mep.check and
light_check as a local run). Groups keep memory per container low: 1 | 2,9 | 3 | 7 | 4,5,8 | 6 | 10,11.
Cost guards: L40S, at most 7 containers, 15 min hard timeout, containers stop 2 s after their job.
"""
import os
import time

import modal

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CACHE = os.environ.get("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")
GROUPS = ["1", "2,9", "3", "7", "4,5,8", "6", "10,11"]

image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libgl1", "libegl1",
                 "libxkbcommon0", "libsm6", "libice6", "libx11-6")
    .pip_install("bpy==5.2.2", "numpy", "pillow")
)
for sub in ("assets/standard", "assets/library", "film/lib", "film/tools", "film/hotel", "film/keynote_v2",
            "antigravity_method/art", "antigravity_method/lib", "antigravity_method/ies"):
    image = image.add_local_dir(os.path.join(REPO, sub), f"/repo/{sub}",
                                ignore=["**/renders/**", "**/*.mp4", "**/*.mov", "**/__pycache__/**"])
image = image.add_local_dir(CACHE, "/cache")

app = modal.App("avitor-hotel-stills")


@app.function(gpu="L40S", image=image, timeout=900, max_containers=7, scaledown_window=2)
def render_group(group: str, res: int, spp: int) -> dict:
    import subprocess
    t0 = time.time()
    out = "/tmp/out"
    env = dict(os.environ, AVITOR_WORK_DIR="/cache")
    p = subprocess.run(["python", "/repo/film/hotel/hotel_stills.py", "--preview", group, out, str(res), str(spp)],
                       capture_output=True, text=True, env=env, cwd="/repo")
    files = {f: open(os.path.join(out, f), "rb").read() for f in sorted(os.listdir(out))} if os.path.isdir(out) else {}
    tail = "\n".join([l for l in (p.stdout + p.stderr).splitlines()
                      if any(k in l for k in ("Device", "MEP problems", "FAIL", "PASS", "ISSUE", "Error", "Traceback"))][-30:])
    return {"group": group, "files": files, "log": tail, "rc": p.returncode, "secs": round(time.time() - t0, 1)}


@app.local_entrypoint()
def main(outdir: str, res: int = 1920, spp: int = 128):
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    for r in render_group.starmap([(g, res, spp) for g in GROUPS]):
        for name, data in r["files"].items():
            open(os.path.join(outdir, name), "wb").write(data)
        print(f"group {r['group']}: rc={r['rc']} {r['secs']}s files={len(r['files'])}\n{r['log']}\n")
    print(f"ALL DONE in {time.time() - t0:.0f}s wall; GPU-seconds are listed per group above")
