"""Edit shots on Modal CPUs, one container per shot, all at once (the local edit takes ~6 min per shot on 4 cores).
Each container runs film/f05v4/edit_film.py's own per-shot steps (60 fps interpolation, graphics, grain, encode) and
returns the shot mp4; the sound mix and the splice stay local (seconds).

  SHOTS=tank,cas_air,... CLIPS_DIR=... CLIPS_B=... VO_DIR=... VO_DIR_B=... FONT_DIR=... OUT_DIR=... \
    modal run film/tools/modal_edit.py

Cost guard: CPU 8 cores x N containers, 25 min timeout each (worst case ~$1.6 for 10 shots); ~$0.05-0.10 per shot (estimate).
"""
import os

import modal

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
E = {k: os.environ.get(k, "") for k in ("CLIPS_DIR", "CLIPS_B", "VO_DIR", "VO_DIR_B", "FONT_DIR")}
R = "/repo"


def rel(p): return os.path.relpath(os.path.abspath(p), ROOT)


image = (modal.Image.debian_slim(python_version="3.12").apt_install("ffmpeg").pip_install("numpy", "pillow")
         .add_local_dir(os.path.join(ROOT, "film/f05v4"), f"{R}/film/f05v4")
         .add_local_dir(os.path.join(ROOT, "film/tools"), f"{R}/film/tools")
         .add_local_dir(os.path.join(ROOT, "film/brand"), f"{R}/film/brand")
         .add_local_dir(E["FONT_DIR"], "/fonts")
         .add_local_file(os.path.join(E["CLIPS_DIR"], "shots.json"), f"{R}/clips_a/shots.json")
         .add_local_dir(E["CLIPS_B"], f"{R}/clips_b")
         .add_local_dir(E["VO_DIR"], f"{R}/vo_a")
         .add_local_dir(E["VO_DIR_B"], f"{R}/vo_b"))
app = modal.App("avitor-edit", image=image)


@app.function(cpu=16.0, memory=16384, timeout=1500)
def shot(name):
    import glob, shutil, subprocess, sys
    from multiprocessing import Pool
    os.environ.update({"FONT_DIR": "/fonts", "CLIPS_DIR": f"{R}/clips_a", "CLIPS_B": f"{R}/clips_b", "VO_DIR": f"{R}/vo_a",
                       "VO_DIR_B": f"{R}/vo_b", "EDIT_TMP": "/tmp/e"})
    sys.path.insert(0, f"{R}/film/f05v4"); sys.argv = ["edit_film.py", "/dev/null"]
    import edit_film as EF
    files = EF.interp(f"{EF.SH[name]['dir']}/{name}.mp4", f"/tmp/e/{name}_f")
    dur = len(files) / EF.FPS
    with Pool(16) as pool:
        pool.map(EF.frame, [(name, i, p, dur, None) for i, p in enumerate(files)], chunksize=6)
    out = f"/tmp/e/{name}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-i", f"/tmp/e/{name}_f/f%05d.jpg", "-vf", "noise=alls=2:allf=t+u",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", out], check=True)
    return name, open(out, "rb").read()


@app.local_entrypoint()
def main():
    names = [s for s in os.environ["SHOTS"].split(",") if s]
    od = os.environ["OUT_DIR"]; os.makedirs(od, exist_ok=True)
    for name, data in shot.map(names):
        open(os.path.join(od, f"{name}.mp4"), "wb").write(data); print("EDITED", name, len(data) // 1024, "KB", flush=True)
