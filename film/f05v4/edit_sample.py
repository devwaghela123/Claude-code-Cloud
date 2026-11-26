"""Enrich v4, 30 s sample: rendered 30 fps plates -> motion-interpolated 60 fps per shot (never across a cut) ->
type without boxes (rule 4b), tracked tags at sub-pixel positions every frame, soft glare + light grain (5d), sound.

  FONT_DIR=<fontshare dir> CLIPS_DIR=render/results/f05v3/f05v4_sample_a python edit_sample.py <out.mp4>
"""
import glob
import json
import os
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "film", "tools")); import prod_sound as SND  # noqa: E402
FD = os.environ["FONT_DIR"]; CLIPS = os.environ.get("CLIPS_DIR", os.path.join(ROOT, "render/results/f05v3/f05v4_sample_a"))
TMP = os.environ.get("EDIT_TMP", "/tmp/edit_v4s"); os.makedirs(TMP, exist_ok=True)
OUT = sys.argv[1]; FPS = 60; W, H = 1280, 720
SH = {s["name"]: s for s in json.load(open(f"{CLIPS}/shots.json"))}
_FC = {}


def font(name, size):
    k = (name, size)
    if k not in _FC: _FC[k] = ImageFont.truetype(glob.glob(f"{FD}/**/{name}.otf", recursive=True)[0], size)
    return _FC[k]


BIG, MID, SMALL, KICK = "ClashGrotesk-Medium", "GeneralSans-Medium", "GeneralSans-Regular", "GeneralSans-Semibold"
INK = (246, 243, 237)


def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def text(d, xy, s, f, a, track=0, fill=INK):
    x, y = xy
    if not track: d.text((x, y), s, font=f, fill=(*fill, int(255 * a))); return
    for ch in s:
        d.text((x, y), ch, font=f, fill=(*fill, int(255 * a))); x += f.getlength(ch) + track


def layer_with_shadow(lay, blur=10, strength=0.55):
    """Type over the picture with a soft shadow, never a panel."""
    al = np.asarray(lay.split()[-1], np.float32) / 255
    sh = Image.fromarray((al * 255 * strength).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
    shadow = Image.new("RGBA", lay.size, (8, 8, 10, 0)); shadow.putalpha(sh)
    return Image.alpha_composite(shadow, lay)


def fade(t, t0, t1, ramp=0.45):
    return ease((t - t0) / ramp) * (1 - ease((t - (t1 - ramp)) / ramp))


# ---------------------------------------------------------------- the information on each shot (one idea at a time)
def g_aisle(t, dur, im):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    a = fade(t, 0.6, 4.0); rise = (1 - ease((t - 0.6) / 0.6)) * 10       # gone before a ceiling unit slides under it
    text(d, (84, 92 + rise), "Cool air.", font(BIG, 72), a, -1)
    a2 = fade(t, 1.2, 4.0); rise2 = (1 - ease((t - 1.2) / 0.6)) * 10
    text(d, (84, 170 + rise2), "Hot water.", font(BIG, 72), a2, -1)
    return Image.alpha_composite(im, layer_with_shadow(lay, 14, 0.5))


def g_stations(t, dur, im):
    """Lower third, no box: kicker + thin rule + title over a soft bottom shadow."""
    a = fade(t, 0.6, dur - 0.3)
    g = np.zeros((H, W), np.float32); ys = np.arange(H)[:, None]
    g[:] = np.clip((ys - H * 0.62) / (H * 0.38), 0, 1) ** 1.6 * 0.55 * a
    grad = Image.new("RGBA", (W, H), (6, 6, 8, 0)); grad.putalpha(Image.fromarray((g * 255).astype(np.uint8)))
    im = Image.alpha_composite(im, grad)
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); x0, y0 = 84, H - 150
    text(d, (x0, y0), "ENRICH  ·  SATURDAY, 4 PM", font(KICK, 17), a, 2.2)
    w = 46 + 160 * ease((t - 0.8) / 0.7); d.line([(x0, y0 + 34), (x0 + w, y0 + 34)], fill=(*INK, int(200 * a)), width=2)
    text(d, (x0, y0 + 50), "Every station ready.", font(MID, 44), a, -0.5)
    return Image.alpha_composite(im, layer_with_shadow(lay, 8, 0.45))


def pinned_tag(im, p, a, big, small, side=1, dx=70, dy=-70):
    """A small dot on the object + a thin leader + two lines of type, drawn at 4x and reduced: sub-pixel exact."""
    S = 4; x, y = p; ox, oy = int(x) - 420, int(y) - 110; fx, fy = x - ox, y - oy
    tile = Image.new("RGBA", (840 * S, 300 * S)); d = ImageDraw.Draw(tile)
    cx, cy = fx * S, fy * S; ex, ey = cx + side * dx * S, cy + dy * S
    d.ellipse([cx - 5 * S, cy - 5 * S, cx + 5 * S, cy + 5 * S], fill=(*INK, int(255 * a)))
    d.ellipse([cx - 11 * S, cy - 11 * S, cx + 11 * S, cy + 11 * S], outline=(*INK, int(150 * a)), width=S)
    d.line([(cx, cy), (ex, ey), (ex + side * 26 * S, ey)], fill=(*INK, int(230 * a)), width=2 * S)
    fb, fs = font(BIG, 46 * S), font(SMALL, 17 * S)
    tx = ex + side * 36 * S if side > 0 else ex - 36 * S - fb.getlength(big)
    d.text((tx, ey - 40 * S), big, font=fb, fill=(*INK, int(255 * a)))
    d.text((tx + 2 * S, ey + 14 * S), small, font=fs, fill=(*INK, int(235 * a)))
    tile = tile.resize((840, 300), Image.LANCZOS)
    lay = Image.new("RGBA", (W + 1680, H + 600)); lay.alpha_composite(tile, (ox + 840, oy + 300)); lay = lay.crop((840, 300, 840 + W, 300 + H))
    return Image.alpha_composite(im, layer_with_shadow(lay, 6, 0.5))


def pin_at(name, obj, t):
    tr = SH[name]["pins"][obj]; u = t * SH[name]["fps"]; i = int(u); f = u - i
    a, b = tr[min(i, len(tr) - 1)], tr[min(i + 1, len(tr) - 1)]
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f


def g_cassette(t, dur, im):
    a = fade(t, 0.8, dur - 0.2)
    return pinned_tag(im, pin_at("cassette", "Inst_Cassette_4", t), a, "16 °C", "cool air", side=-1, dx=150, dy=125)


def g_wash(t, dur, im):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    a = fade(t, 0.8, dur - 0.2); rise = (1 - ease((t - 0.8) / 0.6)) * 10
    text(d, (84, 96 + rise), "55 °C", font("ClashGrotesk-Light", 112), a, -2)
    text(d, (90, 228 + rise), "hot water at every basin, up to", font(SMALL, 21), fade(t, 1.2, dur - 0.2))
    return Image.alpha_composite(im, layer_with_shadow(lay, 14, 0.5))


def g_avitor(t, dur, im):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    a = fade(t, 1.0, dur + 1.0); rise = (1 - ease((t - 1.0) / 0.7)) * 10
    fb = font(BIG, 64); text(d, (W - 84 - fb.getlength("One machine.") + 0.0, 46 + rise), "One machine.", fb, a, -1)
    k = "COOLS THE SALON  ·  HEATS ITS WATER"; fk = font(KICK, 16)
    text(d, (W - 84 - fk.getlength(k) - 1.8 * (len(k) - 1), 124 + rise), k, fk, fade(t, 1.8, dur + 1.0), 1.8)
    return Image.alpha_composite(im, layer_with_shadow(lay, 14, 0.5))


GFX = {"aisle": g_aisle, "stations": g_stations, "cassette": g_cassette, "wash": g_wash, "avitor": g_avitor}
ORDER = ["aisle", "stations", "cassette", "wash", "avitor"]


def glare(im, mix=0.06):
    """Fog glow: highlights bloom softly, as a lens does (5d)."""
    a = np.asarray(im.convert("RGB"), np.float32) / 255; hi = np.clip((a - 0.78) / 0.22, 0, 1) * a
    b = np.asarray(Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18)), np.float32) / 255
    return Image.fromarray((np.clip(a + b * mix * 4, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


def frame(job):
    name, i, p, dur = job; t = i / FPS; im = glare(Image.open(p))
    im = GFX[name](t, dur, im)
    if name == ORDER[-1]:                              # a soft fade to black on the last half second
        k = 1 - ease((t - (dur - 0.6)) / 0.6); im = Image.fromarray((np.asarray(im.convert("RGB"), np.float32) * k).astype(np.uint8))
    im.convert("RGB").save(p)


if __name__ == "__main__":
    total = 0
    for name in ORDER:                                    # 30 -> 60 fps inside each shot, then grade + type per frame
        src = f"{CLIPS}/{name}.mp4"; fr = f"{TMP}/{name}"; os.makedirs(fr, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
                        "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1", f"{fr}/f%05d.png"], check=True)
        files = sorted(glob.glob(f"{fr}/f*.png")); dur = len(files) / FPS
        with Pool(int(os.environ.get("WORKERS", "4"))) as pool:
            pool.map(frame, [(name, i, p, dur) for i, p in enumerate(files)], chunksize=8)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-i", f"{fr}/f%05d.png", "-vf", "noise=alls=2:allf=t+u",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", f"{TMP}/{name}.mp4"], check=True)
        SH[name]["dur"] = dur; total += dur; print(name, f"{dur:.2f} s")
    open(f"{TMP}/list.txt", "w").writelines(f"file '{TMP}/{n}.mp4'\n" for n in ORDER)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/pic.mp4"], check=True)
    # sound: a slow warm pad, room tone inside, the machine's low hum in the yard
    SR = SND.SR; n = int((total + 1) * SR); bed = np.zeros(n)

    def put(t, x, g):
        i = int(t * SR); j = min(n, i + len(x)); bed[i:j] += x[:j - i] * g
    d_ = np.arange(n) / SR; chords = [(110.0, 164.8, 220.0, 277.2), (98.0, 146.8, 196.0, 246.9), (87.3, 130.8, 174.6, 220.0), (98.0, 146.8, 196.0, 293.7)]
    for ci in range(int(total / 7.5) + 1):
        a0 = ci * 7.5; L = int(8.2 * SR); dd = np.arange(L) / SR; env = np.minimum(1, dd / 2.0) * np.minimum(1, (8.2 - dd) / 2.0)
        put(a0, sum(np.sin(2 * np.pi * f * dd + ci) * (0.5 if j == 0 else 0.26) for j, f in enumerate(chords[ci % 4])) * env * 0.07, 1.0)
    t0 = 0.0
    for name in ORDER:
        dur = SH[name]["dur"]
        put(t0, SND.sfx("hum" if name == "avitor" else "room", dur), 0.55 if name == "avitor" else 0.45); t0 += dur
    fade_out = np.ones(n); k = int(1.2 * SR); e = int(total * SR); fade_out[max(0, e - k):e] = np.linspace(1, 0, min(k, e)); fade_out[e:] = 0
    mix = bed * fade_out; mix /= max(1e-6, np.abs(mix).max() / 0.9)
    wf = wave.open(f"{TMP}/mix.wav", "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((mix * 32767).astype(np.int16).tobytes()); wf.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/pic.mp4", "-i", f"{TMP}/mix.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=9",
                    "-ar", "48000", "-ac", "2", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print("FINAL", OUT, f"{total:.1f} s")
