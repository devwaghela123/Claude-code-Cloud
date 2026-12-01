"""AVITOR for Hotels film on Modal: every shot is cut into frame chunks, each chunk renders on its own L40S and comes
back as a short H.264 clip (plus a first-frame still), so a bad shot is re-rendered alone.

  modal run film/tools/modal_hotel_film.py --outdir render/hotel_film/r720 --shots S01,S02a --fps 30 --res 1280 --spp 24
  modal run film/tools/modal_hotel_film.py --outdir render/hotel_film/r1080 --shots all --fps 60 --res 1920 --spp 32

Guards: L40S, at most MAXC containers, 30 min hard timeout per chunk, containers stop 2 s after their job.
"""
import json
import os
import subprocess
import time

import modal

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CACHE = os.environ.get("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")
MAXC = int(os.environ.get("HOTEL_MAXC", "10"))

image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libgl1", "libegl1", "ffmpeg",
                 "libxkbcommon0", "libsm6", "libice6", "libx11-6")
    .pip_install("bpy==5.2.2", "numpy", "pillow")
)
for sub in ("assets/standard", "assets/library", "film/lib", "film/tools", "film/hotel", "film/keynote_v2",
            "antigravity_method/art", "antigravity_method/lib", "antigravity_method/ies"):
    image = image.add_local_dir(os.path.join(REPO, sub), f"/repo/{sub}",
                                ignore=["**/renders/**", "**/*.mp4", "**/*.mov", "**/__pycache__/**", "**/*.blend1"])
image = image.add_local_dir(CACHE, "/cache")
app = modal.App("avitor-hotel-film")


@app.function(gpu="L40S", image=image, timeout=1800, max_containers=MAXC, scaledown_window=2)
def chunk(key: str, f0: int, f1: int, res: int, spp: int, fps: int, script: str = "film/hotel/hotel_film.py") -> dict:
    t0 = time.time()
    import shutil
    out = f"/tmp/o_{key}_{f0}"
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, AVITOR_WORK_DIR="/cache")
    p = subprocess.run(["python", f"/repo/{script}", "--", "--shot", key, "--frames", f"{f0}-{f1}",
                        "--out", out, "--res", str(res), "--spp", str(spp), "--fps", str(fps)],
                       capture_output=True, text=True, env=env, cwd="/repo")
    t_render = time.time() - t0
    pngs = sorted(f for f in os.listdir(out) if f.endswith(".png"))
    res_d = {"key": key, "f0": f0, "f1": f1, "rc": p.returncode, "n": len(pngs), "secs": round(time.time() - t0, 1),
             "render_secs": round(t_render, 1)}
    res_d["log"] = "\n".join(l for l in (p.stdout + p.stderr).splitlines()
                             if any(k in l for k in ("frames", "Traceback", "Error", "fans:", "MISSING", "mep problems")))[-3000:]
    if pngs:
        first = int(pngs[0].split("_")[-1][:4])
        mp4 = f"/tmp/{key}_{f0:04d}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-start_number", str(first), "-i",
                        os.path.join(out, f"{key}_%04d.png"), "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                        "-pix_fmt", "yuv420p", mp4], check=True)
        res_d["mp4"] = open(mp4, "rb").read()
        from PIL import Image
        import io
        for kk, fn in (("still", pngs[0]), ("still_last", pngs[-1])):
            buf = io.BytesIO()
            Image.open(os.path.join(out, fn)).convert("RGB").save(buf, "JPEG", quality=88)
            res_d[kk] = buf.getvalue()
    for f in os.listdir(out):
        if f.endswith(".json"):
            res_d["json"] = open(os.path.join(out, f)).read()
    return res_d


@app.local_entrypoint()
def main(outdir: str, shots: str = "all", fps: int = 60, res: int = 1920, spp: int = 32, chunk_frames: int = 150,
         only: str = "", script: str = "film/hotel/hotel_film.py"):
    import sys
    sys.path.insert(0, os.path.join(REPO, "film", "hotel"))
    import re
    src = open(os.path.join(REPO, script)).read()
    body = src[src.index("SHOTS_FILM = ["):src.index("\n\n\ndef frames_of")]
    plan = re.findall(r'\("([A-Z][0-9a-z]+)", ([0-9.]+),', body)
    want = None if shots == "all" else set(shots.split(","))
    jobs = []
    for key, secs in plan:
        if want and key not in want:
            continue
        n = int(round(float(secs) * fps))
        for f0 in range(1, n + 1, chunk_frames):
            jobs.append((key, f0, min(n, f0 + chunk_frames - 1), res, spp, fps, script))
    if only:                                    # re-render named chunks only, e.g. "S09:151,S10:1"
        keep = {tuple(x.split(":")) for x in only.split(",")}
        jobs = [j for j in jobs if (j[0], str(j[1])) in keep]
    os.makedirs(outdir, exist_ok=True)
    print(f"{len(jobs)} chunks, {sum(j[2] - j[1] + 1 for j in jobs)} frames")
    t0 = time.time()
    gpu_s = 0.0
    for r in chunk.starmap(jobs, order_outputs=False, return_exceptions=True):
        if isinstance(r, Exception):
            print("CHUNK FAILED:", repr(r)[:400])
            continue
        d = os.path.join(outdir, r["key"])
        os.makedirs(d, exist_ok=True)
        if "mp4" in r:
            open(os.path.join(d, f"{r['key']}_{r['f0']:04d}.mp4"), "wb").write(r["mp4"])
            open(os.path.join(d, f"{r['key']}_{r['f0']:04d}.jpg"), "wb").write(r["still"])
            open(os.path.join(d, f"{r['key']}_{r['f1']:04d}_last.jpg"), "wb").write(r["still_last"])
        if "json" in r:
            open(os.path.join(d, f"{r['key']}_meta.json"), "w").write(r["json"])
        gpu_s += r["secs"]
        per = r["render_secs"] / max(1, r["n"])
        print(f"{r['key']} {r['f0']}-{r['f1']}: rc={r['rc']} n={r['n']} {r['secs']}s ({per:.2f}s/frame incl. build)"
              f" | {r['log'][-300:]}", flush=True)
    print(f"DONE {time.time() - t0:.0f}s wall, {gpu_s / 3600:.2f} GPU-h (~${gpu_s / 3600 * 1.95:.2f} at L40S list price)")
