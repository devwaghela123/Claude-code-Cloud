"""AVITOR for Hotels: the cut. Shots (chunk clips from Modal) -> titles per shot -> end card -> sound -> master.

  python film/hotel/hotel_cut.py <render_dir> <out.mp4> [--fps 60] [--w 1920] [--upto SECONDS]

Titles, the grey room, the end card and the whole mix live here, so a wording or timing fix never needs a re-render.
Voice: render/hotel_film/vo (film/hotel/hotel_vo.py). Score: synthesised here (pad + soft pulse), Foley light.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FONTS = os.path.join(HERE, "fonts")
VO = os.path.join(REPO, "render", "hotel_film", "vo")
SR = 48000

a = sys.argv[1:]
RD, OUT = a[0], a[1]
FPS = int(a[a.index("--fps") + 1]) if "--fps" in a else 60
W = int(a[a.index("--w") + 1]) if "--w" in a else 1920
H = W * 9 // 16
UPTO = float(a[a.index("--upto") + 1]) if "--upto" in a else 1e9
U = W / 1920.0
TMP = os.path.join(os.path.dirname(os.path.abspath(OUT)), "cut_tmp")
os.makedirs(TMP, exist_ok=True)

src = open(os.path.join(HERE, "hotel_film.py")).read()
body = src[src.index("SHOTS_FILM = ["):src.index("\n\n\ndef frames_of")]
DUR = {k: round(float(s) * FPS) / FPS for k, s in re.findall(r'\("(S[0-9a-z]+)", ([0-9.]+),', body)}
ORDER = ["S01", "S02a", "S02b", "S02c", "S03a", "S03b", "S03c", "S04", "S05", "S06", "S07", "S08", "S09", "S10", "S11",
         "S12", "S13a", "S13b", "S14a", "S14b", "S15", "S16", "S17", "S18", "S19a", "S19b", "S20", "S21", "S22", "END"]
DUR["END"] = 8.0

# voice line -> (shot, offset s)
VOICE = {"h01": ("S01", 1.6), "h02": ("S02a", 0.25), "h03": ("S03a", 0.25), "h04": ("S04", 0.5), "h05": ("S05", 0.5),
         "h06": ("S06", 0.4), "h07": ("S07", 0.5), "h08": ("S08", 3.0), "h09": ("S09", 0.6), "h10": ("S10", 0.8),
         "h11": ("S11", 0.5), "h12": ("S12", 0.4), "h13": ("S13a", 0.5), "h14": ("S14a", 0.3), "h15": ("S15", 0.5),
         "h16": ("S16", 0.6), "h17": ("S17", 0.5), "h18": ("S18", 0.5), "h19": ("S19a", 0.3), "h20": ("S20", 0.5),
         "h21": ("S21", 0.5), "h22": ("S22", 0.8), "h23": ("END", 0.6)}

FOOT40 = "*Compared with a separate air conditioner and water heater doing the same work; savings depend on use. Terms and conditions apply."
FOOTHW = ("Estimate: a 20 TR AVITOR's ~70 kW of cooling plus its compressor power (as measured on the 5 TR) gives ~93 kW of heat, "
          "~2,000 L/hr heated 15 to 55 °C. 57 L of 55 °C water per 10-minute shower. Tanks heated overnight. Jivo sizes every hotel.")
# titles: shot -> [(t0, t1, kind, text...)]   kinds: big / label / list / foot / center
TITLES = {
    "S02a": [(0.3, 2.3, "label", "Cool air")],
    "S03a": [(0.3, 2.1, "label", "Hot water")],
    "S04": [(0.6, 4.4, "label", "Warmth")],
    "S06": [(3.65, 4.98, "center", "You pay twice.")],
    "S08": [(4.55, 5.7, "side", "A cooling system."), (5.75, 6.75, "side", "A water heater."),
            (6.8, 7.95, "side", "An energy saver."), (8.6, 10.95, "wordmark", "")],
    "S09": [(12.3, 13.3, "top", "Cool air."), (13.3, 14.2, "top", "Hot water."), (14.2, 15.1, "top", "Warmth."),
            (15.1, 16.0, "top", "Energy saving."), (16.0, 17.35, "topbig", "One system.")],
    "S10": [(1.0, 12.8, "label", "Only water inside")],
    "S11": [(0.5, 4.0, "label", "16 °C")],
    "S12": [(0.5, 4.8, "label", "up to 55 °C")],
    "S13a": [(1.2, 9.5, "list", "One AVITOR 20 TR", "≈ 70 kW of cooling  →  ≈ 93 kW of heat", "≈ 2,000 litres an hour at 55 °C",
              "(the bigger machine is measured, not multiplied)"), (1.2, 9.5, "foot", FOOTHW)],
    "S13b": [(0.2, 9.6, "list", "Morning rush, 7 to 9 am", "2 × AVITOR 20 TR  +  2 × 1,200 L tanks", "≈ 100 hot showers   5,700 L",
              "Kitchen dishwash + pot-wash   1,600 L", "Laundry pre-heat   2,000 L", "Spa and gym   1,100 L",
              "≈ 10,400 L at up to 55 °C"), (0.2, 9.6, "foot", FOOTHW)],
    "S14a": [(0.6, 5.3, "label", "Warm floors  ·  warm air up to 30 °C")],
    "S14b": [(0.3, 4.7, "label", "Cool floors in summer")],
    "S15": [(0.6, 7.6, "label", "Switches by itself, day and night")],
    "S16": [(0.5, 14.9, "compare", "")],
    "S17": [(0.6, 5.3, "big", "Up to 40% less power*"), (0.6, 5.3, "foot", FOOT40)],
    "S18": [(0.6, 4.6, "label", "No gas above any guest. Only water.")],
    "S19a": [(0.6, 4.9, "label", "Safe mode")],
    "S20": [(0.5, 5.1, "label", "Standard, proven parts")],
    "S21": [(1.0, 4.6, "label", "Homes · Hotels · Hospitals · Offices · Industry · Defence"),
            (4.8, 13.9, "label", "Seven models · 3 to 20 TR · side by side")],
    "S22": [(1.0, 5.9, "label", "3-year warranty on the outdoor unit*"), (1.0, 5.9, "foot", "*Terms and conditions apply.")],
    "END": [(0.4, 7.9, "end1", ""), (1.3, 7.9, "end2", ""), (2.6, 7.9, "end3", "")],
}


def F(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), int(size * U))


def wordmark(width):
    """The AVITOR wordmark with its dark letters turned white (for dark backgrounds); the red / blue bars stay."""
    wm = Image.open(os.path.join(REPO, "assets", "standard", "avitor", "tex", "avitor_wordmark_color.png")).convert("RGBA")
    a = np.array(wm).astype(np.int16)
    rgb = a[..., :3]
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    dark = (sat < 40) & (a[..., 3] > 0)
    a[dark, 0:3] = 246
    wm = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
    s = width / wm.width
    return wm.resize((int(wm.width * s), int(wm.height * s)), Image.LANCZOS)


INTER = "InterDisplay-Medium.otf"
SERIF = "CormorantGaramond.ttf"


def shadowed(layer_fn):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer_fn(ImageDraw.Draw(sh), (0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(6 * U))
    im.alpha_composite(sh)
    layer_fn(ImageDraw.Draw(im), None)
    return im


def title_png(kind, texts, path):
    WHITE = (246, 247, 249, 255)
    if kind == "label":
        def L(d, c):
            d.text((96 * U, H - 120 * U), texts[0], font=F(INTER, 44), fill=c or WHITE, anchor="ls")
        im = shadowed(L)
    elif kind in ("top", "topbig"):
        def L(d, c):
            d.text((W / 2, H * 0.14), texts[0], font=F(INTER, 60 if kind == "top" else 78), fill=c or WHITE, anchor="mm")
        im = shadowed(L)
    elif kind == "side":                  # left third, clear of the machine
        def L(d, c):
            d.text((W * 0.22, H * 0.48), texts[0], font=F(INTER, 56), fill=c or WHITE, anchor="mm")
        im = shadowed(L)
    elif kind in ("center", "centerbig"):
        def L(d, c):
            d.text((W / 2, H / 2), texts[0], font=F(INTER, 64 if kind == "center" else 84), fill=c or WHITE, anchor="mm")
        im = shadowed(L)
    elif kind == "big":
        def L(d, c):
            d.text((W / 2, H * 0.44), texts[0], font=F(INTER, 76), fill=c or WHITE, anchor="mm")
        im = shadowed(L)
    elif kind == "list":
        grad = Image.new("L", (W, H), 0)
        g = np.zeros((H, W), np.float32)
        xs = np.linspace(0, 1, W)[None, :]
        ys = np.linspace(0, 1, H)[:, None]
        g = np.clip((xs - 0.45) / 0.45, 0, 1) * np.clip(1.0 - (ys - 0.15) / 0.65, 0, 1)
        grad = Image.fromarray((g * 120).astype(np.uint8), "L")

        def L(d, c):
            y = H * 0.20
            for i, t in enumerate(texts):
                d.text((W - 96 * U, y), t, font=F(INTER, 46 if i == 0 else 34), fill=c or (WHITE if i == 0 else (232, 236, 240, 255)),
                       anchor="ra")
                y += (70 if i == 0 else 54) * U
        base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        base.putalpha(grad)
        base.alpha_composite(shadowed(L))
        im = base
    elif kind == "foot":
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((0, H - 52 * U, W, H), fill=(0, 0, 0, 120))
        f = F(INTER, 17 if len(texts[0]) < 140 else 15)
        d.text((W / 2, H - 26 * U), texts[0], font=f, fill=(225, 228, 232, 255), anchor="mm")
    elif kind == "wordmark":
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wm = wordmark(400 * U)
        im.alpha_composite(wm, (int(W * 0.19 - wm.width / 2), int(H * 0.48 - wm.height / 2)))
    elif kind == "compare":
        def L(d, c):
            d.text((W / 2, 70 * U), "Same space.", font=F(INTER, 52), fill=c or WHITE, anchor="mm")
            x0, x1 = 120 * U, W * 0.56
            d.text((x0, 150 * U), "Standard cooling system", font=F(INTER, 34), fill=c or WHITE, anchor="la")
            d.text((x0, 196 * U), "Cools your air. That's it.", font=F(INTER, 26), fill=c or (226, 230, 235, 255), anchor="la")
            d.text((x1, 150 * U), "AVITOR", font=F(INTER, 34), fill=c or WHITE, anchor="la")
            for i, t in enumerate(("Cools your air, and heats your water up to 55 °C", "Chilled water at 7 °C · warm air up to 30 °C in winter",
                                   "Warms floors and the pool · up to 40% less power*", "Safe mode, and alerts on your phone")):
                d.text((x1, (196 + 38 * i) * U), t, font=F(INTER, 26), fill=c or (226, 230, 235, 255), anchor="la")
        im = shadowed(L)
        d = ImageDraw.Draw(im)
        d.rectangle((0, H - 52 * U, W, H), fill=(0, 0, 0, 120))
        d.text((W / 2, H - 26 * U), FOOT40, font=F(INTER, 17), fill=(225, 228, 232, 255), anchor="mm")
    elif kind == "end1":
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((W / 2, H * 0.17), "Weather changes. AVITOR doesn't.", font=F(INTER, 54), fill=WHITE, anchor="mm")
    elif kind == "end2":
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wm = wordmark(560 * U)
        im.alpha_composite(wm, (int(W / 2 - wm.width / 2), int(H * 0.36 - wm.height / 2)))
    else:  # end3
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        gold = (243, 214, 184, 255)
        f = F(INTER, 24)
        d.rounded_rectangle((W / 2 - 150 * U, H * 0.505 - 26 * U, W / 2 + 150 * U, H * 0.505 + 26 * U), int(26 * U), outline=gold, width=max(1, int(2 * U)))
        d.text((W / 2, H * 0.505), "PATENT APPLIED", font=f, fill=gold, anchor="mm")
        d.text((W / 2, H * 0.60), "3-year warranty on the outdoor unit*", font=F(INTER, 34), fill=WHITE, anchor="mm")
        d.text((W / 2, H * 0.68), "+91 98201 12340   |   +91 91526 13999", font=F(INTER, 40), fill=WHITE, anchor="mm")
        for i, t in enumerate(("A701, 7th Floor, Integrated Arcade (Karma Siddhi), Above Laxmi Farsan,",
                               "Near Natural Ice Creams, RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077")):
            d.text((W / 2, H * (0.75 + 0.04 * i)), t, font=F(INTER, 24), fill=(185, 194, 208, 255), anchor="mm")
        d.text((W / 2, H * 0.93), "*Terms and conditions apply.", font=F(INTER, 18), fill=(160, 168, 180, 255), anchor="mm")
    im.save(path)


def run(cmd):
    subprocess.run(cmd, check=True)


def shot_base(key):
    """Concat a shot's chunk clips (or a black slate if the shot has not been rendered yet)."""
    out = os.path.join(TMP, f"{key}_base.mp4")
    d = os.path.join(RD, key)
    clips = sorted(f for f in os.listdir(d) if f.endswith(".mp4")) if os.path.isdir(d) else []
    if key == "END" or not clips:
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x07080a:s={W}x{H}:r={FPS}:d={DUR[key]}",
             "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out])
        if key != "END":
            print("MISSING SHOT", key)
        return out
    lst = os.path.join(TMP, f"{key}.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(os.path.join(d, c))}'\n" for c in clips))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", f"scale={W}:{H},fps={FPS}",
         "-t", f"{DUR[key]:.4f}", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out])
    return out


def shot_final(key):
    base = shot_base(key)
    out = os.path.join(TMP, f"{key}_final.mp4")
    ins, flt, last = ["-i", base], [], "[0:v]"
    k = 1
    if key == "S18":                     # one room's unit stops: only that room turns grey (from ~ "If one room's")
        meta = os.path.join(RD, "S18", "S18_meta.json")
        if os.path.exists(meta):
            u0, v0, u1, v1 = json.load(open(meta))["box_uv"]
            x, y = int(u0 * W) // 2 * 2, int((1 - v1) * H) // 2 * 2
            w, h = int((u1 - u0) * W) // 2 * 2, int((v1 - v0) * H) // 2 * 2
            flt.append(f"{last}split[a][b];[b]crop={w}:{h}:{x}:{y},hue=s=0,eq=brightness=-0.16:contrast=0.85[g];"
                       f"[a][g]overlay={x}:{y}:enable='gte(t,5.4)'[v0]")
            last = "[v0]"
    for i, (t0, t1, kind, *texts) in enumerate(TITLES.get(key, [])):
        png = os.path.join(TMP, f"{key}_t{i}.png")
        title_png(kind, texts, png)
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{DUR[key]:.3f}", "-i", png]
        fd = 0.35
        flt.append(f"[{k}:v]format=rgba,fade=t=in:st={t0}:d={fd}:alpha=1,fade=t=out:st={max(t0, t1 - fd)}:d={fd}:alpha=1[o{k}];"
                   f"{last}[o{k}]overlay=0:0:enable='between(t,{t0},{t1})'[v{k}]")
        last = f"[v{k}]"
        k += 1
    if not flt:
        return base
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(flt), "-map", last, "-c:v", "libx264",
         "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", "-t", f"{DUR[key]:.4f}", out])
    return out


def read_wav(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def sound(starts, total):
    n = int((total + 1.0) * SR)
    t = np.arange(n) / SR
    vo = np.zeros(n, np.float32)
    duck = np.zeros(n, np.float32)
    for k, (shot, off) in VOICE.items():
        if shot not in starts:
            continue
        x = read_wav(os.path.join(VO, k + ".wav"))
        i = int((starts[shot] + off) * SR)
        if i >= n:
            continue
        x = x[: n - i]
        vo[i:i + len(x)] += x
        duck[max(0, i - SR // 4):i + len(x) + SR // 3] = 1.0
    k = SR // 5
    duck = np.convolve(duck, np.ones(k) / k, mode="same")
    # score: slow pad (Fmaj7 -> Dm9 -> Bbmaj7 -> C) with a soft pulse; lifts at "One system" and the close
    chords = [(174.6, 220.0, 261.6, 329.6), (146.8, 174.6, 220.0, 261.6), (116.5, 146.8, 174.6, 220.0), (130.8, 164.8, 196.0, 246.9)]
    pad = np.zeros(n, np.float32)
    bar = 4.0
    for ci in range(int(total / bar) + 2):
        ch = chords[ci % 4]
        i0, i1 = int(ci * bar * SR), min(n, int((ci + 1) * bar * SR + SR))
        if i0 >= n:
            break
        tt = t[i0:i1] - ci * bar
        e = np.minimum(1, tt / 1.2) * np.minimum(1, np.maximum(0, (bar + 1.0 - tt)) / 1.2)
        s = sum(np.sin(2 * np.pi * f * tt) * 0.5 + np.sin(2 * np.pi * f * 2.003 * tt) * 0.12 for f in ch)
        pad[i0:i1] += (s * e).astype(np.float32)
    pulse = (np.sin(2 * np.pi * 65.4 * t) * np.exp(-((t % 0.5) * 9.0))).astype(np.float32)
    lift = np.ones(n, np.float32) * 0.55
    for shot, a0, a1, g in (("S08", 0.0, 3.0, 0.9), ("S09", 12.0, 17.4, 1.2), ("S21", 0.0, 14.0, 0.9), ("END", 0.0, 8.0, 1.1)):
        if shot in starts:
            i0, i1 = int((starts[shot] + a0) * SR), min(n, int((starts[shot] + a1) * SR))
            lift[i0:i1] = g
    lift = np.convolve(lift, np.ones(SR) / SR, mode="same")
    music = (pad * 0.020 + pulse * 0.010) * lift * (1.0 - 0.55 * duck)
    # Foley: fan hum on roof / court shots, water on the bath, kitchen and laundry, a low rumble in the boiler room
    rng = np.random.default_rng(3)
    noise = rng.standard_normal(n).astype(np.float32)
    lp = np.convolve(noise, np.ones(40) / 40, mode="same")
    hum = (np.sin(2 * np.pi * 50 * t) * 0.6 + np.sin(2 * np.pi * 100 * t) * 0.3).astype(np.float32) + lp * 2.0
    water = noise - np.convolve(noise, np.ones(6) / 6, mode="same")
    fol = np.zeros(n, np.float32)
    for shots, sig, g in ((("S05", "S09", "S13a", "S13b", "S15", "S16", "S19a", "S21"), hum, 0.010),
                          (("S03a", "S03b", "S03c", "S12", "S14a"), water, 0.012), (("S06",), lp * 3.0, 0.03)):
        for s_ in shots:
            if s_ in starts:
                i0, i1 = int(starts[s_] * SR), min(n, int((starts[s_] + DUR[s_]) * SR))
                if i1 - i0 < SR:
                    continue
                e = np.ones(i1 - i0, np.float32)
                r = min(len(e) // 3, SR // 3)
                e[:r] = np.linspace(0, 1, r)
                e[-r:] = np.linspace(1, 0, r)
                fol[i0:i1] += sig[i0:i1] * g * e
    mix = vo + music + fol
    fade = np.ones(n, np.float32)
    fade[-int(2.0 * SR):] = np.linspace(1, 0, int(2.0 * SR))
    mix *= fade
    raw = os.path.join(TMP, "mix_raw.wav")
    import wave
    with wave.open(raw, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    outw = os.path.join(TMP, "mix.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", outw])
    return outw


def main():
    starts, t = {}, 0.0
    finals = []
    for key in ORDER:
        if t >= UPTO:
            break
        starts[key] = t
        finals.append(shot_final(key))
        t += DUR[key]
        print(f"{key} {starts[key]:7.2f} +{DUR[key]:.2f}", flush=True)
    total = min(t, UPTO)
    lst = os.path.join(TMP, "all.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in finals))
    picture = os.path.join(TMP, "picture.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", picture])
    aud = sound(starts, total)
    run(["ffmpeg", "-v", "error", "-y", "-i", picture, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", OUT])
    json.dump({"starts": starts, "total": total}, open(OUT + ".json", "w"), indent=1)
    print("WROTE", OUT, round(total, 2), "s")


if __name__ == "__main__":
    main()
