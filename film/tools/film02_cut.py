"""Film 02 cut: photoreal plates moved with depth-based (2.5D) camera moves, real AVITOR renders, SF Pro type, Lily,
sound design. One look for every shot (same grade, same grain, same type).

  python film02_cut.py <job.json> <plates_dir> <frames_dir> <vo_dir|-> <out.mp4>

Job "shots": [{"kind": "plate", "plate": "ext", "dur": 4, "move": {"zoom": [1.0, 1.10], "pan": [0, 0], "par": 0.04}},
              {"kind": "clip", "prefix": "m_studio_studio", "dur": 2.5}], "lines": [{"key", "at"}], "type": [{"text", "t0", "t1", ...}]
"""
import glob
import json
import multiprocessing as mp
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
    # Heavy smoothing: a noisy depth map bends straight lines (window mullions went wavy in full cut v1). Only the broad
    # near/far layout is kept, so the move reads as a gentle dolly, never as a morph.
    small = cv2.resize(dep, (dep.shape[1] // 8, dep.shape[0] // 8), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 6)
    dep = cv2.resize(small, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC)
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
    zz = 1 + (z - 1) * (0.9 + 0.2 * d)                # near zooms a little faster: depth on push-ins, no bending
    shift = pan * (0.75 + 0.5 * d) + 0.35 * par * w * (d - 0.5) * k * np.sign(pan if pan else 1)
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


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.18 * (((_xx / W - 0.5) ** 2 + (_yy / H - 0.5) ** 2) * 2))[..., None]


def finish(x, i):
    return np.clip(x * VIG + GRAIN[(i // 2) % 3], 0, 1)


_WM = {}


def wordmark(ww):
    if ww not in _WM:
        wm = Image.open(WORDMARK).convert("RGBA")
        _WM[ww] = wm.resize((ww, int(wm.height * ww / wm.width)), Image.LANCZOS)
    return _WM[ww].copy()


def overlay(frame, items, t):
    live = [it for it in items if ease((t - it["t0"]) / 0.6) * (1 - ease((t - it.get("t1", 1e9)) / 0.5)) > 0]
    if not live:
        return frame
    items = live
    im = Image.fromarray((np.clip(frame, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(lay)
    for it in items:
        a = ease((t - it["t0"]) / 0.6) * (1 - ease((t - it.get("t1", 1e9)) / 0.5))
        if a <= 0:
            continue
        if it.get("wordmark"):
            ww = it.get("w", 520)
            wm = wordmark(ww)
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
        dr.text((x, y), it["text"], font=f, fill=tuple(it.get("color", (255, 255, 255))) + (int(255 * a * it.get("alpha", 1.0)),),
                anchor=it.get("anchor", "ls"))
    im.alpha_composite(lay)
    return np.asarray(im.convert("RGB")).astype(np.float32) / 255


def shot_frame(ctx, s, tt, cache):
    if s["kind"] == "plate":
        if s["plate"] not in cache:
            cache[s["plate"]] = load_plate(ctx["plates"], s["plate"])
        img, dep = cache[s["plate"]]
        f = parallax(img, dep, tt / s["dur"], s.get("move", {}))
    else:
        if s["prefix"] not in cache:
            cache[s["prefix"]] = sorted(glob.glob(os.path.join(ctx["frames"], s["prefix"] + "_[0-9][0-9][0-9].png")))
        fs = cache[s["prefix"]]
        f0 = s.get("from", 0)
        speed = min(1.0, (len(fs) - 1 - f0) / max(s["dur"] * FPS - 1, 1))   # a clip shorter than its shot plays slower
        pos = min(f0 + tt * FPS * speed, len(fs) - 1)
        j, w = int(pos), pos - int(pos)
        f = cv2.cvtColor(cv2.imread(fs[j]), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        if w > 0.02 and j + 1 < len(fs):
            f2 = cv2.cvtColor(cv2.imread(fs[j + 1]), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
            f = f * (1 - w) + f2 * w
        if f.shape[:2] != (H, W):
            f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
    if s.get("dim"):                           # end card: the same world, darker and softer behind the type
        f = cv2.GaussianBlur(f, (0, 0), s.get("blur", 0) or 0.01) * s["dim"]
    fade = s.get("fade")                       # [in_s, out_s] from/to black (start and end of the film only)
    if fade:
        if fade[0]:
            f = f * ease(tt / fade[0])
        if fade[1]:
            f = f * (1 - ease((tt - (s["dur"] - fade[1])) / fade[1]))
    return grade(f)


def render_shot(ctx, si):
    """One shot to its own segment (shots render in parallel); a dissolve uses the previous shot's last frame."""
    shots, J = ctx["shots"], ctx["J"]
    s = shots[si]
    cache = {}
    n = int(round(s["dur"] * FPS))
    i0 = int(round(s["start"] * FPS))
    prev = None
    if si > 0 and s.get("in", "dissolve") == "dissolve":
        ps = shots[si - 1]
        prev = shot_frame(ctx, ps, ps["dur"] - 1 / FPS, {})
    seg = os.path.join(ctx["tmp"], f"seg_{si:03d}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "60", seg],
                         stdin=subprocess.PIPE)
    for k in range(n):
        tt = k / FPS
        f = shot_frame(ctx, s, tt, cache)
        if prev is not None and k < 12:                         # 0.4 s dissolve
            a = (k + 1) / 13
            f = prev * (1 - a) + f * a
        g = finish(f, i0 + k)
        g = overlay(g, J.get("type", []), s["start"] + tt)
        p.stdin.write((g * 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    print(f"shot {si} done ({n} frames)", flush=True)
    return seg


def timeline(J, durs):
    """Absolute timeline: shot starts and lengths (from the voice), and every line, word and sound placed on it."""
    shots, t = [], 0.0
    J.setdefault("lines", [])
    J.setdefault("type", [])
    J.setdefault("sfx", [])
    for s in J["shots"]:                         # a shot with "say" lasts as long as its lines, plus lead and tail
        s = dict(s, start=t)
        if "say" in s:
            c = s.get("lead", 0.8)
            for k, (key, text) in enumerate(s["say"]):
                J["lines"].append({"key": key, "text": text, "at": t + c, "gap": 0})
                c += durs.get(key, len(text.split()) / 2.4) + s.get("gap", 0.45)
            c -= s.get("gap", 0.45)
            s["dur"] = round(max(s.get("dur", 0), c + s.get("tail", 1.2)) * FPS) / FPS
        for it in s.get("type", []):
            J["type"].append(dict(it, t0=t + it["t0"], t1=t + it.get("t1", s["dur"] - 0.3)))
        for e in s.get("sfx", []):
            e = dict(e, t=t + e.get("t", 0))
            if "t1" in e or e["k"] in ("hum", "water", "room"):
                e["t1"] = t + (s["dur"] if e.get("t1", "end") == "end" else min(e["t1"], s["dur"]))
            J["sfx"].append(e)
        shots.append(s)
        t += s["dur"]
    print(f"timeline {t:.1f}s: " + " | ".join(f"{s.get('plate', s.get('prefix'))} {s['dur']:.1f}" for s in shots))
    return shots, t


def load_durs(vo):
    p = os.path.join(vo, "vo.json") if vo else ""
    return json.load(open(p))["durations"] if p and os.path.exists(p) else {}


def finish_film(J, total, segs, vo, out, tmp):
    """Join the shot segments, build the sound (voice placed so no line talks over another), mux, fit under 100 MB."""
    durs = load_durs(vo)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{x}'\n" for x in segs))
    pic = os.path.join(tmp, "pic.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", pic], check=True)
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
    mb = os.path.getsize(out) / 1e6
    if mb > 92:                                 # GitHub's 100 MB file limit: two-pass to a size that fits
        kbps = int(88e6 * 8 / total / 1000) - 200
        fin = out + ".tmp.mp4"
        base = ["ffmpeg", "-y", "-v", "error", "-i", out, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k", "-pix_fmt", "yuv420p"]
        subprocess.run(base + ["-pass", "1", "-passlogfile", os.path.join(tmp, "p"), "-an", "-f", "mp4", os.devnull], check=True)
        subprocess.run(base + ["-pass", "2", "-passlogfile", os.path.join(tmp, "p"), "-c:a", "copy", "-movflags", "+faststart", fin], check=True)
        os.replace(fin, out)
        print(f"re-encoded {mb:.0f} MB to {os.path.getsize(out) / 1e6:.0f} MB at {kbps} kbps")
    print(f"DONE {out} {total:.1f}s voice lines {len(voice)}")



def main():
    job, plates, frames, vo, out = sys.argv[1:6]
    J = json.load(open(job))
    vo = None if vo in ("-", "") or not os.path.isdir(vo) else vo
    shots, total = timeline(J, load_durs(vo))
    tmp = tempfile.mkdtemp()
    ctx = dict(J=J, plates=plates, frames=frames, shots=shots, tmp=tmp)
    with mp.get_context("fork").Pool(min(os.cpu_count() or 2, 6)) as pool:
        segs = pool.starmap(render_shot, [(ctx, si) for si in range(len(shots))])
    finish_film(J, total, segs, vo, out, tmp)


if __name__ == "__main__":
    main()
