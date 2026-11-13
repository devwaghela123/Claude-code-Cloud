"""Enrich v3 style test: cut the ~29 s teaser from the rendered shots (render/results/f05v3/<name>/) with snap zooms,
a speed ramp, a whip, a split screen, an x-ray scan wipe, type that rides the picture, a 120 BPM pulse, Foley-style
hits and Lily's Film 05 takes. 1280x720, 60 fps.   python edit.py <shots_dir> <vo_dir> <out.mp4>"""
import os, sys, subprocess, wave, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import prod_sound as SND

D, VO, OUT = sys.argv[1:4]   # D: shot clips + stills; VO: d1..d7 .mp3 (new Lily takes)
W, H, FPS = 1280, 720, 30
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


print("loading shots")
M = {n: clip(n) for n in ("d1_street", "d2_dolly", "d3_wash", "d4_door", "d5_alley", "d6_yard_push", "d7_pullback_open")}
S = {n: still(n) for n in ("x1_mirror", "x2_cassette", "x3_water", "x4_avitor_hero")}
def vo_len(k):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{VO}/{k}.mp3"], capture_output=True, text=True).stdout
    return float(out.strip() or 0) - 0.25
# voice slots: line starts at its slot, or just after the previous line
SLOT = {"d1": 1.3, "d2": 5.0, "d3": 9.5, "d4": 14.5, "d5": 17.4, "d6": 20.9, "d7": 28.1}
VS, t_end = {}, 0.0
for k in ("d1", "d2", "d3", "d4", "d5", "d6", "d7"):
    VS[k] = max(SLOT[k], t_end + 0.15); t_end = VS[k] + vo_len(k)
T = max(30.0, t_end + 0.6); END = T - 2.6
tb, tm, tr = F("b", 46), F("m", 24), F("r", 16)
def fr(n, t0, t): return M[n][min(len(M[n]) - 1, int((t - t0) * FPS))]
def frame(t):
    if t < 0.9:                                                # three cuts on the beat
        k = int(t / 0.3); n = ("x1_mirror", "x2_cassette", "x3_water")[k]
        return zoom(S[n], 1.14 - 0.10 * ease((t - 0.3 * k) / 0.12))
    if t < 4.1: return fr("d1_street", 0.9, t)
    if t < 9.1: return fr("d2_dolly", 4.1, t)
    if t < 13.1: return fr("d3_wash", 9.1, t)
    if t < 17.1:
        im = fr("d4_door", 13.1, t)
        if t > 16.85: im = hblur(im, int((t - 16.85) / 0.25 * 140))     # whip out of the door
        return im
    if t < 20.1:                                               # the wall of machines: three punch-ins on the beat
        u = t - 17.1; k = int(u); s = 1.0 + 0.10 * k + 0.05 * (1 - ease((u - k) / 0.12))
        im = zoom(fr("d5_alley", 17.1, t), s)
        if u < 0.2: im = hblur(im, int((0.2 - u) / 0.2 * 140))
        return im
    if t < 24.6:                                               # speed ramp: 45 frames at 3x, then real time; light sweep
        u = (t - 20.1) * FPS; src = int(u * 3) if u < 15 else int(45 + (u - 15))
        im = M["d6_yard_push"][min(len(M["d6_yard_push"]) - 1, src)]
        if 20.5 < t < 21.0:
            x = int(W * (t - 20.5) / 0.5); a = np.asarray(im, np.float32)
            g = np.exp(-((np.arange(W) - x) / 60.0) ** 2)[None, :, None] * 70; im = Image.fromarray(np.clip(a + g, 0, 255).astype(np.uint8))
        im = text(im, "Cools the salon.", tb, (64, 560), fill=BLUE, a=fade_in(t - 22.0))
        return text(im, "Heats its water. At the same time.", tb, (64, 620), fill=RED, a=fade_in(t - 23.0))
    if t < 26.0:
        im = zoom(S["x4_avitor_hero"], 1.0 + 0.04 * (t - 24.6))
        im = text(im, "Cools the salon.", tb, (64, 560), fill=BLUE)
        return text(im, "Heats its water. At the same time.", tb, (64, 620), fill=RED)
    if t < END:
        im = fr("d7_pullback_open", 26.0, t)
        im = text(im, "Up to 40% less power.*", F("b", 56), (64, 590), a=fade_in(t - 26.3))
        return text(im, "*Compared with a separate AC and water heaters. Savings depend on use.", tr, (66, 672), a=fade_in(t - 26.5))
    u = t - END; im = Image.new("RGB", (W, H), (11, 13, 16)); a = fade_in(u, 0.4)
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
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "/tmp/f05v3d_pic.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    enc.stdin.write(np.asarray(frame(i / FPS).convert("RGB"), np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("picture done", N, "frames")

SR = SND.SR; n = int(T * SR); mus = np.zeros(n); fx = np.zeros(n); vo = np.zeros(n)
def put(buf, t, x, g=1.0):
    i = int(t * SR); j = min(n, i + len(x)); buf[i:j] += x[:j - i] * g
tt = np.arange(int(0.35 * SR)) / SR
kick = np.sin(2 * np.pi * (45 + 70 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
hat = SND._bp_fft(SND.noise(int(0.05 * SR)), 6000, 14000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 90)
beat = 0.6                                                      # 100 BPM
for b in np.arange(0.9, T - 2.0, beat):
    if 20.1 <= b < 20.6: continue
    full = b >= 20.6
    put(mus, b, kick, 0.45 if full else 0.30)
    if full or b > 13.1: put(mus, b + beat / 2, hat, 0.18)
d = np.arange(int(4.8 * SR)) / SR
for b0 in np.arange(0.9, T - 2.0, 4.8):                       # a low pad per bar of four beats
    put(mus, b0, (np.sin(2 * np.pi * 55.0 * d) * 0.25 + sum(np.sin(2 * np.pi * f * d) for f in (220.0, 277.18, 329.63)) * 0.025) * np.sin(np.pi * d / 4.8))
for b in (0.0, 0.3, 0.6): put(fx, b, SND.sfx("tap"), 1.5)
put(fx, 1.0, SND.sfx("whoosh"), 0.6)                          # street air, a scooter pass
put(fx, 14.4, SND.sfx("clunk"), 1.4)                          # the door latch
put(fx, 16.85, SND.sfx("whoosh"), 2.2); put(fx, 17.1, SND.sfx("hit"), 1.3)
for k in range(3): put(fx, 17.1 + k, SND.sfx("tap"), 1.4)
put(fx, 17.1, SND.sfx("hum", 3.0), 2.5)                        # the wall of machines droning
r = np.arange(int(0.5 * SR)) / SR; put(fx, 20.1, SND._bp_fft(SND.noise(len(r)), 800, 9000) * (r / 0.5) ** 2 * 0.25)
put(fx, 20.6, SND.sfx("hit"), 1.8); put(fx, 20.6, SND.sfx("swell"), 1.0)
put(fx, END, SND.sfx("chime"), 1.0)
def mp3(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768
for k, t0 in VS.items(): put(vo, t0, mp3(f"{VO}/{k}.mp3"))
duck = np.convolve((np.abs(vo) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
mix = mus * (1 - 0.6 * np.clip(duck * 3, 0, 1)) + fx * 0.8 + vo
mix = np.tanh(mix * 1.2) / np.tanh(1.2); mix /= max(1e-6, np.abs(mix).max() / 0.9)
wf = wave.open("/tmp/f05v3d_mix.wav", "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
wf.writeframes((mix * 32767).astype(np.int16).tobytes()); wf.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/f05v3d_pic.mp4", "-i", "/tmp/f05v3d_mix.wav", "-af", "loudnorm=I=-15:TP=-1.0:LRA=8",
                "-ar", "48000", "-ac", "2", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("FINAL", OUT, round(T, 2), "s")
