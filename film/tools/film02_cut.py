"""Film 02 cut: photoreal plates moved with depth-based (2.5D) camera moves, real AVITOR renders, SF Pro type, Lily,
sound design. One look for every shot (same grade, same grain, same type).

  python film02_cut.py <job.json> <plates_dir> <frames_dir> <vo_dir|-> <out.mp4>

Job "shots": [{"kind": "plate", "plate": "ext", "dur": 4, "move": {"zoom": [1.0, 1.10], "pan": [0, 0], "par": 0.04}},
              {"kind": "clip", "prefix": "m_studio_studio", "dur": 2.5}], "lines": [{"key", "at"}], "type": [{"text", "t0", "t1", ...}]
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prod_sound as SND   # noqa: E402

W, H, FPS = 1920, 1080, 30
SF = os.path.join(HERE, "..", "..", "print", "brochure", "fonts", "sf")
WORDMARK = os.path.join(HERE, "..", "brand", "avitor_wordmark-R_white.png")


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_io(x):                      # gentle cinematic ease (slower in, slower out)
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * x)


def font(size, w="MEDIUM"):
    return ImageFont.truetype(os.path.join(SF, f"SFPRODISPLAY{w}.OTF"), size)


def load_plate(d, pid):
    c = sorted(glob.glob(os.path.join(d, pid + ".png"))) or sorted(glob.glob(os.path.join(d, pid + "_*[0-9].png")))
    if not c:
        raise FileNotFoundError(pid)
    img = cv2.cvtColor(cv2.imread(c[0]), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    dp = c[0][:-4] + "_depth.png"
    dep = cv2.imread(dp, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535 if os.path.exists(dp) else np.zeros(img.shape[:2], np.float32)
    dep = cv2.GaussianBlur(dep, (0, 0), 3)
    return img, dep


def parallax(img, dep, t, mv):
    """2.5D camera move: zoom + pan, near pixels move more than far ones (depth 1 = near)."""
    h, w = img.shape[:2]
    k = ease_io(t)
    z0, z1 = mv.get("zoom", [1.0, 1.08])
    px0, px1 = mv.get("pan", [0.0, 0.0])
    par = mv.get("par", 0.04)
    z = z0 + (z1 - z0) * k
    pan = (px0 + (px1 - px0) * k) * w
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx, sy = w / W, h / H
    cx, cy = w / 2, h / 2
    X, Y = xx * sx, yy * sy
    d = cv2.remap(dep, X, Y, cv2.INTER_LINEAR)
    zz = 1 + (z - 1) * (0.55 + 0.9 * d)              # near zooms faster: depth reveal on push-ins
    shift = pan * (0.35 + 1.3 * d) + par * w * (d - 0.5) * k * np.sign(pan if pan else 1)
    mx = cx + (X - cx) / zz - shift
    my = cy + (Y - cy) / zz
    return cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def grade(x):
    """One look for everything: blue-hour shadows, warm highlights, soft highlight roll-off, a touch of contrast."""
    knee = 0.78
    x = np.where(x > knee, knee + (1 - knee) * (1 - np.exp(-(x - knee) / (1 - knee))), x)
    l = (x * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True)
    x = x + (np.array([-0.010, 0.004, 0.022], np.float32) * (1 - l) + np.array([0.020, 0.008, -0.012], np.float32) * l)
    x = 0.5 + (x - 0.5) * 1.05
    return np.clip(x, 0, 1)


rng = np.random.default_rng(5)
GRAIN = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 0.010 for _ in range(3)]


def finish(x, i):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.18 * (((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) * 2)
    return np.clip(x * v[..., None] + GRAIN[(i // 2) % 3], 0, 1)


def overlay(frame, items, t):
    im = Image.fromarray((np.clip(frame, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(lay)
    for it in items:
        a = ease((t - it["t0"]) / 0.6) * (1 - ease((t - it.get("t1", 1e9)) / 0.5))
        if a <= 0:
            continue
        if it.get("wordmark"):
            wm = Image.open(WORDMARK).convert("RGBA")
            ww = it.get("w", 520)
            wm = wm.resize((ww, int(wm.height * ww / wm.width)), Image.LANCZOS)
            wm.putalpha(Image.eval(wm.getchannel("A"), lambda q: int(q * a)))
            x = int(it.get("x", (W - ww) / 2))
            y = int(it.get("y", H - 260) + (1 - a) * 10)
            lay.alpha_composite(wm, (x, y))
            continue
        f = font(it.get("size", 58), it.get("w", "MEDIUM"))
        x, y = it.get("x", 120), it.get("y", H - 150) + (1 - a) * 10
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x, y + 2), it["text"], font=f, fill=(0, 0, 0, int(110 * a)), anchor=it.get("anchor", "ls"))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
        dr.text((x, y), it["text"], font=f, fill=(255, 255, 255, int(255 * a)), anchor=it.get("anchor", "ls"))
    im.alpha_composite(lay)
    return np.asarray(im.convert("RGB")).astype(np.float32) / 255


def main():
    job, plates, frames, vo, out = sys.argv[1:6]
    J = json.load(open(job))
    vo = None if vo in ("-", "") or not os.path.isdir(vo) else vo
    durs = json.load(open(os.path.join(vo, "vo.json")))["durations"] if vo and os.path.exists(os.path.join(vo, "vo.json")) else {}
    shots, t = [], 0.0
    for s in J["shots"]:
        shots.append(dict(s, start=t))
        t += s["dur"]
    total = t
    tmp = tempfile.mkdtemp()
    pic = os.path.join(tmp, "pic.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", pic], stdin=subprocess.PIPE)
    cache = {}
    prev, i = None, 0
    for si, s in enumerate(shots):
        n = int(round(s["dur"] * FPS))
        for k in range(n):
            tt = k / FPS
            if s["kind"] == "plate":
                if s["plate"] not in cache:
                    cache[s["plate"]] = load_plate(plates, s["plate"])
                img, dep = cache[s["plate"]]
                f = parallax(img, dep, tt / s["dur"], s.get("move", {}))
            else:
                fs = sorted(glob.glob(os.path.join(frames, s["prefix"] + "_[0-9][0-9][0-9].png")))
                j = min(int(tt * FPS) + s.get("from", 0), len(fs) - 1)
                f = cv2.cvtColor(cv2.imread(fs[j]), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
                if f.shape[:2] != (H, W):
                    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
            f = grade(f)
            if prev is not None and k < 12 and si > 0 and s.get("in", "dissolve") == "dissolve":   # 0.4 s dissolve
                a = (k + 1) / 13
                f = prev * (1 - a) + f * a
            g = finish(f, i)
            g = overlay(g, J.get("type", []), s["start"] + tt)
            p.stdin.write((g * 255).astype(np.uint8).tobytes())
            i += 1
        prev = f
    p.stdin.close()
    p.wait()
    voice, free = [], 0.0
    for ln in J.get("lines", []):              # "at" is the earliest start; a line never talks over the one before
        wav = os.path.join(vo, ln["key"] + ".wav") if vo else ""
        if vo and os.path.exists(wav):
            t0 = max(ln["at"], free)
            voice.append((t0, wav))
            free = t0 + durs.get(ln["key"], 0) + ln.get("gap", 0.35)
            print(f"line {ln['key']} at {t0:.2f}s, ends {free:.2f}s")
    track = os.path.join(tmp, "track.wav")
    SND.build(total, J.get("sfx", []), voice, track, pad=False)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", pic, "-i", track, "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(f"DONE {out} {total:.1f}s voice lines {len(voice)}")


if __name__ == "__main__":
    main()
