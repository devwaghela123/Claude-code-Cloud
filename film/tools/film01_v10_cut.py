"""Film 01 v10: cut the full film from the rendered shots: grade, Apple-style type in the frame, the two big moments
("No geysers", "Up to 40% less power"), the end card, sound design and Lily's voice.

  python film01_v10_cut.py <frames_root> <floor_frames> <vo_dir> <font_dir> <wordmark_white.png> <out.mp4>

frames_root/<shot>/f0001.png… for every shot in SEQ; the floor shot is the v9 render (floor_frames).
No pointing: at most one headline per shot; colour carries meaning (blue chilled, orange hot); the voice says the rest.
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT, FLOOR, VO, FONTS, WM, OUT = sys.argv[1:7]
W, H, FPS, SR = 1920, 1080, 30, 48000
bold = ImageFont.truetype(f"{FONTS}/SF-BOLD.ttf", 66)
big = ImageFont.truetype(f"{FONTS}/SF-BOLD.ttf", 120)
med = ImageFont.truetype(f"{FONTS}/SF-MEDIUM.ttf", 34)
small = ImageFont.truetype(f"{FONTS}/SF-REGULAR.ttf", 27)
clockf = ImageFont.truetype(f"{FONTS}/SF-MEDIUM.ttf", 40)

# shot, frames, first source frame, look, sound bed
SEQ = [
    ("ext_open", 255, 1, "warm", "city"),
    ("vrf_shaft", 165, 1, "vrf", "hum"),
    ("vrf_ceiling", 195, 1, "vrf", "room"),
    ("bath_vrf", 285, 1, "vrf", "geyser"),
    ("shaft", 240, 1, "warm", "hum"),
    ("shaft2", 225, 1, "warm", "hum"),
    ("ceiling", 285, 1, "warm", "room"),
    ("bath_avitor", 165, 1, "warm", "shower"),      # 15 frames: the VRF bathroom's last frame, then the geyser fades
    ("bedroom", 102, 1, "warm", "room"),
    ("shower", 102, 1, "warm", "shower"),
    ("kitchen", 102, 1, "warm", "tap"),
    ("floor", 102, 10, "warm", "room"),
    ("room", 255, 1, "warm", "room"),
    ("deck_crane", 180, 1, "warm", "deck"),
    ("deck_row", 150, 1, "warm", "deck"),
    ("pipes", 195, 1, "warm", "room"),
    ("drop", 180, 1, "warm", "drip"),
    ("alert", 165, 1, "warm", "hum"),
    ("ext_close", 180, 1, "warm", "city"),
    ("end", 150, 0, "end", "chord"),
]
VO_AT = {"v01": ("ext_open", 0.8), "v02": ("vrf_shaft", 0.5), "v03": ("bath_vrf", 0.5), "v04": ("shaft", 0.4),
         "v05": ("ceiling", 0.5), "v06": ("bath_avitor", 1.1), "v07": ("bedroom", 0.3), "v08": ("room", 0.6),
         "v09": ("deck_crane", 0.4), "v10": ("pipes", 0.4), "v11": ("alert", 0.5), "v12": ("ext_close", 0.4)}
START = {}
t = 0
for name, n, *_ in SEQ:
    START[name] = t
    t += n
TOTAL = t
YY, XX = np.mgrid[0:H, 0:W]
R = np.sqrt(((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2)
SHADE = ((1 - 0.10 * np.clip(R - 0.55, 0, 1)) * (1 - 0.40 * np.clip((YY / H - 0.70) / 0.30, 0, 1) ** 1.5))[..., None]


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def grade(img, look):
    a = np.asarray(img).astype(np.float32) / 255
    a = a + 0.06 * (a - 0.5) * (1 - np.abs(2 * a - 1))
    lum = a.mean(2, keepdims=True)
    if look == "vrf":                                   # today: a touch cooler and flatter, never ugly
        a = lum + (a - lum) * 0.80
        a = a * np.array([0.965, 0.985, 1.02]) * 0.97
    else:
        a = a + np.clip(lum - 0.6, 0, 1) * np.array([0.02, 0.008, -0.012])
    a *= SHADE
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


def text_layer(base, text, font, xy, e, anchor="ls", fill=(255, 255, 255), rise=14, halo=150):
    """Fade up out of a soft blur with a small rise; a soft dark halo keeps white type readable on any picture."""
    if e <= 0:
        return
    x, y = xy[0], xy[1] + rise * (1 - e)
    hl = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).text((x, y + 3), text, font=font, fill=(0, 0, 0, int(halo * e)), anchor=anchor)
    base.alpha_composite(hl.filter(ImageFilter.GaussianBlur(14)))
    ly = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(ly).text((x, y), text, font=font, fill=(*fill, int(255 * e)), anchor=anchor)
    b = 6 * (1 - e)
    base.alpha_composite(ly.filter(ImageFilter.GaussianBlur(b)) if b > 0.3 else ly)


def window(f, n, start, fade=18, out=10):
    """0→1 from `start` (frames), back to 0 over the shot's last `out` frames, so nothing ghosts across a cut."""
    return min(ease((f - start) / fade), 1 - ease((f - (n - out)) / out))


def headline(img, text, f, n, start_s):
    text_layer(img, text, bold, (120, 960), window(f, n, start_s * FPS))


def meters(img, f, n):
    """Two meters run for the same evening: separate AC + geysers, and AVITOR (up to 40% less: 0.6x the AC + geysers)."""
    p = ease((f - 1.2 * FPS) / (5.5 * FPS))
    e = window(f, n, 0.8 * FPS)
    if e <= 0:
        return
    ly = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ly)
    x0, w = 120, 760
    for i, (label, frac, col) in enumerate((("AC + geysers", 1.0, (235, 235, 235)), ("AVITOR", 0.6, (255, 196, 120)))):
        y = 700 + i * 96
        d.text((x0, y), label, font=med, fill=(255, 255, 255, int(235 * e)), anchor="ls")
        d.rounded_rectangle([x0, y + 18, x0 + w, y + 30], radius=6, fill=(255, 255, 255, int(60 * e)))
        d.rounded_rectangle([x0, y + 18, x0 + max(12, int(w * frac * p)), y + 30], radius=6, fill=(*col, int(240 * e)))
        d.text((x0 + w + 24, y + 30), f"{10.0 * frac * p:4.1f} kWh", font=med, fill=(255, 255, 255, int(220 * e)), anchor="ls")
    hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.rectangle([80, 640, 1180, 900], fill=(0, 0, 0, int(70 * e)))
    img.alpha_composite(hl.filter(ImageFilter.GaussianBlur(40)))
    img.alpha_composite(ly)
    text_layer(img, "Up to 40% less power.*", bold, (120, 980), window(f, n, 3.6 * FPS))
    text_layer(img, "*Illustration, vs separate AC and geysers. Savings depend on how much cooling and hot water you use together.",
               small, (120, 1040), window(f, n, 3.6 * FPS), rise=0, halo=120)


wm = Image.open(WM).convert("RGBA")
wm = wm.crop(wm.getbbox())
wm = wm.resize((int(wm.width * 640 / wm.width), int(wm.height * 640 / wm.width)), Image.LANCZOS)


def end_card(bg, f):
    img = bg.filter(ImageFilter.GaussianBlur(18))
    a = np.asarray(img).astype(np.float32) * 0.45
    img = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
    e = ease((f - 6) / 24)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    w2 = wm.copy()
    w2.putalpha(w2.getchannel("A").point(lambda v: int(v * e)))
    layer.alpha_composite(w2, ((W - wm.width) // 2, 300 + int(10 * (1 - e))))
    img.alpha_composite(layer)
    lines = [("Seven models · 3 to 20 TR", med, 560), ("3-year comprehensive warranty on the outdoor unit", med, 615),
             ("Weather changes. AVITOR doesn't.", bold, 735), ("Patent applied · jivoscs.com · +91 98201 12340 · +91 91526 13999", small, 860),
             ("A701, 7th Floor, Integrated Arcade, RB Mehta Marg, Ghatkopar (E), Mumbai 400077", small, 900)]
    for i, (txt, font, y) in enumerate(lines):
        text_layer(img, txt, font, (W // 2, y), ease((f - 14 - 8 * i) / 22), anchor="ms", rise=8, halo=90)
    return img


def frame_of(name, src):
    if name == "floor":
        return Image.open(f"{FLOOR}/f{src:04d}.png").convert("RGB")
    p = f"{ROOT}/{name}/f{src:04d}"
    return Image.open(p + ".jpg" if os.path.exists(p + ".jpg") else p + ".png").convert("RGB")


def main():
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", OUT + ".video.mp4"], stdin=subprocess.PIPE)
    last_vrf_bath = None
    last = None
    for name, n, src0, look, _ in SEQ:
        for f in range(1, n + 1):
            if name == "end":
                img = end_card(last, f)
            elif name == "bath_avitor":
                if last_vrf_bath is None:
                    last_vrf_bath = grade(frame_of("bath_vrf", 285), "vrf")
                k = f - 15
                if k < 1:                                                  # hold on the geyser
                    img = last_vrf_bath.copy()
                else:
                    cur = grade(frame_of("bath_avitor", k), "warm")
                    m = ease(k / 24)                                       # the geyser fades off the wall
                    img = Image.blend(last_vrf_bath, cur, m) if m < 1 else cur
                big_e = window(f, n, 1.4 * FPS, fade=20, out=12)
                text_layer(img, "No geysers.", big, (W // 2, 600), big_e, anchor="ms", rise=18, halo=170)
            else:
                img = grade(frame_of(name, src0 + f - 1), look)
                if name == "vrf_ceiling":
                    headline(img, "Gas in every ceiling.", f, n, 1.3)
                elif name == "bath_vrf":
                    headline(img, "It only cools.", f, n, 1.2)
                elif name == "shaft":
                    headline(img, "One machine. Both at once.", f, n, 1.0)
                elif name == "ceiling":
                    headline(img, "Water, not gas.", f, n, 1.2)
                elif name == "floor":
                    text_layer(img, "570 liters of hot water an hour", bold, (120, 960), window(f, n, 0.2 * FPS, fade=12))
                    text_layer(img, "from a 5 TR AVITOR", med, (122, 1012), window(f, n, 0.4 * FPS, fade=12), rise=8)
                elif name == "room":
                    meters(img, f, n)
                elif name == "deck_row":
                    headline(img, "Hotels. Hospitals. Offices.", f, n, 0.6)
                elif name == "pipes":
                    headline(img, "Tested for 24 hours.", f, n, 1.5)
                if name in ("bedroom", "shower", "kitchen", "floor"):          # one clock over all four: the same moment
                    ce = 1.0
                    if name == "bedroom":
                        ce = ease((f - 4) / 14)
                    if name == "floor":
                        ce = 1 - ease((f - (n - 10)) / 10)
                    text_layer(img, "8:40 PM", clockf, (W - 120, 130), ce, anchor="rs", rise=0, halo=140)
            if name == "ext_close":
                last = img.convert("RGB")
            ff.stdin.write(np.asarray(img.convert("RGB")).tobytes())
    ff.stdin.close()
    ff.wait()
    mix_audio()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".video.mp4", "-i", OUT + ".wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
    os.remove(OUT + ".video.mp4")
    os.remove(OUT + ".wav")
    print("OUT", OUT, f"{TOTAL / FPS:.1f}s")


# ---------------------------------------------------------------- sound design (generated, no music) + voice
def noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def band(x, lo, hi):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(X, len(x)).astype(np.float32)


def db(v):
    return 10 ** (v / 20)


def bed(kind, n, seed):
    tt = np.arange(n) / SR
    if kind == "city":
        x = band(noise(n, seed), 60, 900) * db(-34) + band(noise(n, seed + 1), 1500, 6000) * db(-50)
    elif kind == "hum":                                   # an outdoor unit nearby: fan air + a low compressor hum (same for both systems)
        x = band(noise(n, seed), 250, 1800) * db(-36) + (np.sin(2 * math.pi * 100 * tt) * 0.6 + np.sin(2 * math.pi * 200 * tt) * 0.25) * db(-40) * (1 + 0.1 * np.sin(2 * math.pi * 0.3 * tt))
    elif kind == "geyser":                                # room tone, a mains hum and the heater's element ticking
        x = band(noise(n, seed), 80, 700) * db(-50) + np.sin(2 * math.pi * 50 * tt) * db(-46)
        for k in np.arange(0.7, n / SR, 1.35):
            i = int(k * SR)
            click = np.exp(-np.arange(400) / 60.0) * np.sin(2 * math.pi * 2400 * np.arange(400) / SR)
            x[i:i + 400] += click[: len(x[i:i + 400])] * db(-30)
    elif kind in ("shower", "tap"):
        x = band(noise(n, seed), 900, 7000) * db(-32 if kind == "shower" else -36) + band(noise(n, seed + 2), 120, 600) * db(-46)
    elif kind == "deck":
        x = band(noise(n, seed), 60, 900) * db(-38) + band(noise(n, seed + 3), 250, 1800) * db(-38)
    elif kind == "drip":
        x = band(noise(n, seed), 80, 700) * db(-52)
        i = int(1.30 * SR)                                # the drop lands
        dropf = np.exp(-np.arange(2400) / 300.0) * np.sin(2 * math.pi * (900 + 600 * np.exp(-np.arange(2400) / 500.0)) * np.arange(2400) / SR)
        x[i:i + 2400] += dropf[: len(x[i:i + 2400])] * db(-24)
    elif kind == "chord":                                 # a warm low chord to close
        env = np.minimum(1, tt / 1.5) * np.minimum(1, (n / SR - tt) / 1.5)
        x = sum(np.sin(2 * math.pi * fq * tt) * g for fq, g in ((110, 1.0), (164.8, 0.7), (277.2, 0.45), (329.6, 0.3))) * db(-34) * env
    else:                                                 # quiet room tone
        x = band(noise(n, seed), 60, 600) * db(-50)
    return x.astype(np.float32)


def mix_audio():
    n_total = int(TOTAL / FPS * SR) + SR
    mix = np.zeros(n_total, np.float32)
    xf = int(0.25 * SR)
    for i, (name, n, _, _, kind) in enumerate(SEQ):
        a = int(START[name] / FPS * SR)
        ln = int(n / FPS * SR)
        seg = bed(kind, ln + 2 * xf, 100 + i)
        env = np.ones(len(seg), np.float32)
        env[:xf] = np.linspace(0, 1, xf)
        env[-xf:] = np.linspace(1, 0, xf)
        s0 = max(0, a - xf)
        seg = (seg * env)[s0 - (a - xf):]
        mix[s0:s0 + len(seg)] += seg[: n_total - s0]
    if "ext_close" in START:                              # the chord starts under the last tower shot
        a = int(START["ext_close"] / FPS * SR)
        c = bed("chord", int((180 + 150) / FPS * SR), 999)
        mix[a:a + len(c)] += c[: n_total - a]
    for key, (shot, off) in VO_AT.items():
        with wave.open(f"{VO}/{key}.wav") as w:
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        a = int((START[shot] / FPS + off) * SR)
        mix[a:a + len(v)] += v[: n_total - a]
    mix = mix[: int(TOTAL / FPS * SR)]
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(OUT + ".raw.wav", "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".raw.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2",
                    OUT + ".wav"], check=True)
    os.remove(OUT + ".raw.wav")


if __name__ == "__main__":
    if len(sys.argv) > 7 and sys.argv[7] == "audio":
        mix_audio()
        print("AUDIO", OUT + ".wav")
    else:
        main()
