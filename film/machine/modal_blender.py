"""Render the machine film on Modal GPUs (Blender 4.2 Cycles, OptiX), in parallel chunks; each chunk comes back as a
near-lossless MP4 and is joined locally.
  modal run modal_blender.py --work <dir with machine_scene.blend + textures> --out <file.mp4> --frames 1-900 --chunk 90 [--gpu L4]
Only the files the scene needs are uploaded. Credentials come from the local Modal profile."""
import os, subprocess, tempfile
import modal

GPU = os.environ.get("MACHINE_GPU", "L4")
WORK = os.environ.get("MACHINE_WORK", "")
FILES = ["machine_scene.blend"]                 # textures are packed inside
image = (modal.Image.debian_slim(python_version="3.11")
         .apt_install("libxrender1", "libxi6", "libxkbcommon0", "libsm6", "libgl1", "libxxf86vm1", "libxfixes3", "libegl1", "ffmpeg")
         .pip_install("bpy==4.2.0"))
if WORK:
    for f in FILES: image = image.add_local_file(os.path.join(WORK, f), f"/work/{f}")
    image = image.add_local_file(os.path.join(os.path.dirname(__file__), "render_frames.py"), "/work/render_frames.py")
app = modal.App("avitor-machine")


@app.function(image=image, gpu=GPU, timeout=3600, max_containers=10, scaledown_window=2)
def render(a: int, b: int, samples: int) -> bytes:
    out = tempfile.mkdtemp()
    subprocess.run(["python", "/work/render_frames.py", "/work", out, f"{a}-{b}", "100", str(samples), "gpu"], check=True)
    mp4 = f"/tmp/c{a:04d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-start_number", str(a), "-i", f"{out}/f%04d.png",
                    "-c:v", "libx264", "-crf", "10", "-preset", "medium", "-pix_fmt", "yuv420p", mp4], check=True)
    return open(mp4, "rb").read()


@app.local_entrypoint()
def main(out: str, frames: str = "1-900", chunk: int = 90, samples: int = 96):
    a0, b0 = (int(v) for v in frames.split("-"))
    parts = [(a, min(a + chunk - 1, b0)) for a in range(a0, b0 + 1, chunk)]
    tmp = tempfile.mkdtemp(); paths = []
    for (a, b), data in zip(parts, render.map([p[0] for p in parts], [p[1] for p in parts], [samples] * len(parts))):
        p = os.path.join(tmp, f"c{a:04d}.mp4"); open(p, "wb").write(data); paths.append(p); print("chunk", a, b, len(data) // 1024, "KB", flush=True)
    lst = os.path.join(tmp, "l.txt"); open(lst, "w").writelines(f"file '{p}'\n" for p in paths)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print("JOINED", out)
