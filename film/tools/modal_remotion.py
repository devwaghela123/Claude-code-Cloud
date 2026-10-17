"""Render a Remotion bundle in parallel on Modal CPU containers (software WebGL), then join the slices locally.

  cd film/mg && npx remotion bundle src/index.ts --out-dir build
  modal run modal_remotion.py --comp Keynote --frames 9612 --out ../mg/out/keynote.mp4 [--chunk 600]   (bundle read from film/mg/build)

Credentials come from the local Modal profile; nothing secret lives in this file.
"""
import os
import subprocess
import tempfile

import modal

CPU = 16
APT = ["curl", "ca-certificates", "ffmpeg", "libnss3", "libdbus-1-3", "libatk1.0-0", "libgbm-dev", "libasound2", "libxrandr2",
       "libxkbcommon-dev", "libxfixes3", "libxcomposite1", "libxdamage1", "libatk-bridge2.0-0", "libpango-1.0-0", "libcairo2",
       "libcups2", "fonts-liberation"]
PKG = os.path.join(os.path.dirname(__file__), "..", "mg")
image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install(*APT)
    .run_commands("curl -fsSL https://deb.nodesource.com/setup_22.x | bash -", "apt-get install -y nodejs")
    .add_local_file(os.path.join(PKG, "package.json"), "/app/package.json", copy=True)
    .add_local_file(os.path.join(PKG, "package-lock.json"), "/app/package-lock.json", copy=True)
    .run_commands("cd /app && npm ci --no-audit --no-fund", "cd /app && npx remotion browser ensure")
    .add_local_dir(os.path.join(PKG, "build"), "/bundle")      # mounted at start; re-uploaded only when the bundle changes
)
app = modal.App("avitor-remotion")


@app.function(image=image, cpu=CPU, memory=16384, timeout=1800, max_containers=16, scaledown_window=2)
def render_slice(a: int, b: int, comp: str, conc: int) -> bytes:
    out = f"/tmp/s{a:05d}.mp4"
    cmd = ["npx", "remotion", "render", "/bundle", comp, out, f"--frames={a}-{b}", "--gl=swangle", f"--concurrency={conc}",
           "--crf=14", "--muted", "--timeout=300000", "--log=info"]
    subprocess.run(cmd, cwd="/app", check=True)
    with open(out, "rb") as f:
        return f.read()


@app.function(image=image, cpu=CPU, memory=16384, timeout=3000, max_containers=8, scaledown_window=2)
def render_group(rs: list, comp: str, conc: int) -> list:
    """several short ranges in one container: one boot instead of one per range"""
    return [render_slice.local(a, b, comp, conc) for a, b in rs]


@app.local_entrypoint()
def main(comp: str, frames: int, out: str, chunk: int = 600, conc: int = 12, start: int = 0, ranges: str = ""):
    if ranges:                                   # "a-b,c-d": patch only these frame ranges (each written as its own file)
        slices = [tuple(int(v) for v in r.split("-")) for r in ranges.split(",")]
    else:
        slices = [(a, min(a + chunk, frames) - 1) for a in range(start, frames, chunk)]
    print(f"{len(slices)} slices of ~{chunk} frames")
    tmp = tempfile.mkdtemp()
    paths = []
    if ranges:
        groups = [slices[i::4] for i in range(4)]
        results = [x for grp, datas in zip(groups, render_group.map(groups, [comp] * 4, [conc] * 4)) for x in zip(grp, datas)]
    else:
        results = zip(slices, render_slice.map([s[0] for s in slices], [s[1] for s in slices], [comp] * len(slices), [conc] * len(slices)))
    for (a, b), data in results:
        p = os.path.join(tmp, f"s{a:05d}.mp4")
        with open(p, "wb") as f:
            f.write(data)
        paths.append(p)
        print("slice", a, b, len(data) // 1024, "KB", flush=True)
    if ranges:
        os.makedirs(out, exist_ok=True)
        for p in paths:
            os.replace(p, os.path.join(out, os.path.basename(p)))
        print("PATCHES", out)
        return
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in paths)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print("JOINED", out)
