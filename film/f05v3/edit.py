"""Enrich v3 style test: cut the ~29 s teaser from the rendered shots (render/results/f05v3/<name>/) with snap zooms,
a speed ramp, a whip, a split screen, an x-ray scan wipe, type that rides the picture, a 120 BPM pulse, Foley-style
hits and Lily's Film 05 takes. 1280x720, 60 fps.   python edit.py <shots_dir> <vo_dir> <out.mp4>"""
import os, sys, subprocess, wave, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import prod_sound as SND

D, VO, OUT = sys.argv[1:4]
W, H, FPS, T = 1280, 720, 60, 29.0
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SF = "/home/user/Claude-code-Cloud/print/brochure/fonts/sf/"
def F(w, s): return ImageFont.truetype(SF + {"b": "SFPRODISPLAYBOLD.OTF", "m": "SFPRODISPLAYMEDIUM.OTF", "r": "SFPRODISPLAYREGULAR.OTF"}[w], s)
BLUE, RED, WHITE, PINK = (90, 160, 255), (255, 92, 70), (255, 255, 255), (248, 33, 72)

def clip(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/{name}.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return [Image.fromarray(a) for a in np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)]
def still(name): return Image.open(f"{D}/{name}.jpg").convert("RGB").resize((W, H))
def zoom(im, s, dx=0.0, dy=0.0):
    a = 1 / s; return im.transform((W, H), Image.AFFINE, (a, 0, W / 2 - a * W / 2 + dx, 0, a, H / 2 - a * H / 2 + dy), Image.BICUBIC)
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def text(im, s, font, xy, fill=WHITE, a=1.0, anchor="la", shadow=True):
    if a <= 0: return im
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 3), s, font=font, fill=(0, 0, 0, int(170 * a)), anchor=anchor)
        o = Image.alpha_composite(o, sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(o).text(xy, s, font=font, fill=(*fill, int(255 * a)), anchor=anchor)
    return Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")
def fade_in(t, d=0.18): return ease(t / d)
def hblur(im, k):
    if k < 2: return im
    a = np.asarray(im, np.float32); c = np.cumsum(np.pad(a, ((0, 0), (k, 0), (0, 0)), mode="edge"), axis=1)
    return Image.fromarray(np.clip((c[:, k:] - c[:, :-k]) / k, 0, 255).astype(np.uint8))

print("loading shots"); M = {n: clip(n) for n in ("m1_reception", "m2_styling_slide", "m3_yard_reveal", "m4_orbit", "m5_xray_push")}
S = {n: still(n) for n in ("s01_basin", "s02_mirror", "s03_cassette", "s05_old_geysers", "s06_old_splitac", "s07_tank_band",
                           "s08_avitor_ports", "s09_wash_wide", "s10_avitor_pair", "s11_xray_ceiling")}
tb, tm, tr = F("b", 46), F("m", 24), F("r", 16)
def frame(t):
    # 0.0-2.0 cold open: four macro inserts on the beat, each pushing in
    if t < 2.0:
        k = int(t / 0.5); n = ("s01_basin", "s02_mirror", "s03_cassette", "s09_wash_wide")[k]
        return zoom(S[n], 1.0 + 0.10 * ((t - 0.5 * k) / 0.5) + 0.06)
    if t < 3.3: return M["m1_reception"][min(77, int((t - 2.0) * 60))]
    if t < 4.6:
        im = M["m2_styling_slide"][min(77, int((t - 3.3) * 60))]
        return text(im, "Two systems.", tb, (64, 600), a=fade_in(t - 3.6))
    # 4.6-9.9 split screen: the regular AC throws heat out | water heaters make it again
    if t < 9.9:
        u = t - 4.6; sl = ease(u / 0.3); push = 1.06 + 0.05 * (u / 5.3)
        L = zoom(S["s06_old_splitac"], push).crop((320, 0, 960, H)); R = zoom(S["s05_old_geysers"], push).crop((320, 0, 960, H))
        warm = Image.new("RGB", (640, H), (255, 90, 40)); L = Image.blend(L, warm, 0.10 + 0.05 * math.sin(u * 6))
        im = Image.new("RGB", (W, H), (8, 8, 10)); im.paste(L, (int(-640 * (1 - sl)), 0)); im.paste(R, (int(640 + 640 * (1 - sl)), 0))
        ImageDraw.Draw(im).rectangle((638, 0, 641, H), fill=(8, 8, 10))
        im = text(im, "Throws the heat out", tm, (40, 560), fill=RED, a=fade_in(u - 0.5))
        im = text(im, "Makes heat again", tm, (680, 560), fill=RED, a=fade_in(u - 1.8))
        im = text(im, "Two bills. The same heat, paid for twice.", tb, (W // 2, 640), a=fade_in(u - 2.6), anchor="mm")
        if t > 9.65: im = hblur(im, int((t - 9.65) / 0.25 * 120))               # whip out
        return im
    if t < 10.2: return hblur(zoom(M["m3_yard_reveal"][0], 1.1), int((10.2 - t) / 0.3 * 120))   # whip in
    # 10.2-11.7 reveal with a speed ramp: first half at 2x, then real time; "Meet AVITOR."
    if t < 11.7:
        u = (t - 10.2) * 60; src = int(u * 2) if u < 30 else int(60 + (u - 30))
        im = M["m3_yard_reveal"][min(119, src)]
        return text(im, "Meet AVITOR.", F("b", 64), (W // 2, 640), a=fade_in(t - 10.85), anchor="mm")
    # 11.7-14.7 orbit: cools and heats at the same time
    if t < 14.7:
        im = M["m4_orbit"][min(179, int((t - 11.7) * 60))]
        im = text(im, "Cools your salon.", tb, (64, 560), fill=BLUE, a=fade_in(t - 12.6))
        return text(im, "Heats its water. At the same time.", tb, (64, 620), fill=RED, a=fade_in(t - 13.6))
    # 14.7-16.9 snap zooms: the four numbers
    if t < 16.9:
        k = min(3, int((t - 14.7) / 0.55)); u = t - 14.7 - 0.55 * k
        n, num, lab, col = (("s03_cassette", "16 °C", "Cool air", BLUE), ("s07_tank_band", "55 °C", "Hot water", RED),
                            ("s08_avitor_ports", "7 °C", "Chilled water", BLUE), ("s03_cassette", "30 °C", "Warm air in winter", RED))[k]
        im = zoom(S[n], 1.0 + 0.35 * (1 - ease(u / 0.12)) + 0.04 * u)
        if k == 3: im = Image.blend(im, Image.new("RGB", (W, H), (255, 140, 60)), 0.12)
        im = text(im, num, F("b", 120), (64, 470), fill=col)
        return text(im, lab, tm, (70, 610))
    # 16.9-17.8 x-ray scan: a light sweep strips the ceiling away
    if t < 17.8:
        x = int(W * ease((t - 17.25) / 0.5)) if t > 17.25 else 0
        a = S["s11_xray_ceiling"]; b = M["m5_xray_push"][min(199, int(max(0, t - 17.25) * 60))]
        im = a.copy(); im.paste(b.crop((0, 0, x, H)), (0, 0))
        if 0 < x < W: ImageDraw.Draw(im).rectangle((x - 3, 0, x + 3, H), fill=(200, 230, 255))
        return im
    if t < 21.2:
        im = M["m5_xray_push"][min(199, int((t - 17.25) * 60))]
        im = text(im, "Water inside.", tb, (64, 560), fill=BLUE, a=fade_in(t - 18.0))
        return text(im, "The gas stays at the machine, outside.", tb, (64, 620), a=fade_in(t - 19.2))
    if t < 24.4:
        u = t - 21.2; im = zoom(S["s09_wash_wide"], 1.04 + 0.06 * u / 3.2)
        im = text(im, "Up to 40% less power.*", F("b", 56), (64, 590), a=fade_in(u - 0.3))
        return text(im, "*Compared with a separate AC and water heaters. Savings depend on use.", tr, (66, 672), a=fade_in(u - 0.5))
    if t < 26.0:
        u = t - 24.4; im = zoom(S["s10_avitor_pair"], 1.0 + 0.06 * u / 1.6)
        im = text(im, "Doesn't ask you to change.", tb, (64, 560), a=fade_in(u - 0.1))
        return text(im, "It adapts.", tb, (64, 620), fill=BLUE, a=fade_in(u - 0.7))
    # 26.0-29.0 end lockup: AVITOR x Enrich
    u = t - 26.0; im = Image.new("RGB", (W, H), (11, 13, 16)); a = fade_in(u, 0.4)
    wm = Image.open(f"{ROOT}/film/brand/avitor_wordmark-R_white.png").convert("RGBA"); wm = wm.resize((300, int(300 * wm.height / wm.width)))
    en = Image.open(f"{ROOT}/film/models05v2/enrich_white.png").convert("RGBA"); en = en.resize((220, int(220 * en.height / en.width)))
    for lg, x in ((wm, W // 2 - 40 - wm.width), (en, W // 2 + 40)):
        lg2 = lg.copy(); lg2.putalpha(lg.split()[3].point(lambda v: int(v * a))); im.paste(lg2, (x, 250 - lg.height // 2), lg2)
    ImageDraw.Draw(im).rectangle((W // 2, 215, W // 2 + 1, 285), fill=(int(90 * a),) * 3)
    im = text(im, "Weather changes. AVITOR doesn't.", tb, (W // 2, 390), a=fade_in(u - 0.2), anchor="mm", shadow=False)
    return text(im, "Seven models, 3 to 20 TR  ·  3-year warranty on the outdoor unit  ·  Patent applied", tm, (W // 2, 460),
                fill=(190, 190, 195), a=fade_in(u - 0.8), anchor="mm", shadow=False)

N = int(T * FPS)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "/tmp/f05v3_pic.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    enc.stdin.write(np.asarray(frame(i / FPS).convert("RGB"), np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("picture done")

# ---------------------------------------------------------------- sound: 120 BPM pulse, hits, risers, Lily
SR = SND.SR; n = int(T * SR); mus = np.zeros(n); fx = np.zeros(n); vo = np.zeros(n)
def put(buf, t, x, g=1.0):
    i = int(t * SR); j = min(n, i + len(x)); buf[i:j] += x[:j - i] * g
tt = np.arange(int(0.35 * SR)) / SR
kick = np.sin(2 * np.pi * (45 + 70 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
hat = SND._bp_fft(SND.noise(int(0.05 * SR)), 6000, 14000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 90)
for b in np.arange(0, T, 0.5):
    if 9.9 <= b < 10.7 or b >= 28.0: continue
    put(mus, b, kick, 0.55); put(mus, b + 0.25, hat, 0.20)
    if int(b * 2) % 8 == 0:                                        # bass note each bar (A1 / F1 alternating)
        d = np.arange(int(2.0 * SR)) / SR; f = 55.0 if int(b / 2) % 2 == 0 else 43.65
        put(mus, b, np.sin(2 * np.pi * f * d) * np.exp(-d * 1.2) * 0.35)
pad_t = np.arange(int((T - 10.7) * SR)) / SR                           # pad after the reveal, swelling into the close
pad = sum(np.sin(2 * np.pi * f * pad_t) for f in (220.0, 261.63, 329.63)) * 0.03 * (0.6 + 0.4 * np.sin(np.pi * pad_t / (T - 10.7)))
put(mus, 10.7, pad)
for b in (0.0, 0.5, 1.0, 1.5): put(fx, b, SND.sfx("tap"), 1.4)
put(fx, 9.65, SND.sfx("whoosh"), 2.2)
r = np.arange(int(0.8 * SR)) / SR; riser = SND._bp_fft(SND.noise(len(r)), 800, 9000) * (r / 0.8) ** 2 * 0.25; put(fx, 9.9, riser)
put(fx, 10.65, SND.sfx("hit"), 1.6)
for b in (14.7, 15.25, 15.8, 16.35): put(fx, b, SND.sfx("tap"), 1.6); put(fx, b, SND.sfx("chime")[: int(0.5 * SR)], 0.8)
s = np.arange(int(0.5 * SR)) / SR; put(fx, 17.25, SND._bp_fft(SND.noise(len(s)), 2000, 12000) * np.sin(np.pi * s / 0.5) * 0.18)
put(fx, 26.0, SND.sfx("chime"), 1.0); put(fx, 26.0, SND.sfx("hit"), 0.9)
def mp3(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", "loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768
for name, t0 in (("e04", 2.15), ("e07", 4.70), ("e08", 10.85), ("e09", 11.80), ("e12", 17.25), ("e24", 21.40), ("e30", 26.10)):
    put(vo, t0, mp3(f"{VO}/{name}.mp3"))
duck = np.convolve((np.abs(vo) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
mix = mus * (1 - 0.6 * np.clip(duck * 3, 0, 1)) + fx * 0.8 + vo * 1.0
mix = np.tanh(mix * 1.2) / np.tanh(1.2); mix /= max(1e-6, np.abs(mix).max() / 0.9)
wf = wave.open("/tmp/f05v3_mix.wav", "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
wf.writeframes((mix * 32767).astype(np.int16).tobytes()); wf.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/f05v3_pic.mp4", "-i", "/tmp/f05v3_mix.wav", "-af", "loudnorm=I=-15:TP=-1.0:LRA=8",
                "-ar", "48000", "-ac", "2", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("FINAL", OUT)
