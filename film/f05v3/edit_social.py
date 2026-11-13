"""AVITOR social style test: the 30.0 s text-led cut (45 fps, 112.5 BPM, one beat = 24 frames). The text box is the
narrator; problem images get a warm duotone, answer images a cool one, AVITOR / x-ray / water stay true colour.
   python edit_social.py <shots_dir> <out.mp4>"""
import os, sys, subprocess, wave, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import prod_sound as SND
D, OUT = sys.argv[1:3]
W, H, FPS, T = 1280, 720, 45, 30.0
BEAT = 60 / 112.5
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SF = "/home/user/Claude-code-Cloud/print/brochure/fonts/sf/"
def F(w, s): return ImageFont.truetype(SF + {"b": "SFPRODISPLAYBOLD.OTF", "m": "SFPRODISPLAYMEDIUM.OTF", "r": "SFPRODISPLAYREGULAR.OTF"}[w], s)
rng = np.random.default_rng(7)
def clip(n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/{n}.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return [Image.fromarray(a) for a in np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)]
def still(n): return Image.open(f"{D}/{n}.jpg").convert("RGB").resize((W, H))
def _z(im, s, dx, dy):
    a = 1 / s; return im.transform((W, H), Image.AFFINE, (a, 0, W / 2 - a * W / 2 + dx, 0, a, H / 2 - a * H / 2 + dy), Image.BICUBIC)
MV = {n: clip(n) for n in ("m_xray_push", "m_orbit", "m_water", "m_wall_units")}
ST = {n: still(n) for n in ("s_roof_vrf", "s_thermal", "s_geyser", "s_meter", "s_boiler", "t_villa", "t_apartment", "t_hotel", "t_factory",
                             "t_kitchen", "t_salon", "s_cassette", "s_tank_band", "s_ports", "s_hero")}
ST["s_thermal"] = _z(ST["s_thermal"], 1.4, -90, -70)          # crop the asset's own "IRONBOW / 15C" labels out
def mv(n, t0, t, speed=1.0, off=0): return MV[n][min(len(MV[n]) - 1, off + int((t - t0) * FPS * speed))]
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def zoom(im, s, dx=0, dy=0):
    a = 1 / s; return im.transform((W, H), Image.AFFINE, (a, 0, W / 2 - a * W / 2 + dx, 0, a, H / 2 - a * H / 2 + dy), Image.BICUBIC)
def duo(im, lo, hi):
    g = np.asarray(im.convert("L"), np.float32)[..., None] / 255.0; g = np.clip((g - 0.08) / 0.84, 0, 1) ** 0.9
    return Image.fromarray(np.clip(np.array(lo) * (1 - g) + np.array(hi) * g, 0, 255).astype(np.uint8))
WARM = lambda im: duo(im, (22, 8, 6), (255, 128, 70)); COOL = lambda im: duo(im, (4, 10, 24), (150, 205, 255))
def box_text(im, s, size=40, y=None, alpha=1.0, inv=False, cursor=False):
    f = F("m", size); d = ImageDraw.Draw(im); tw = d.textlength(s or " ", font=f); y = H // 2 if y is None else y
    pad = 14; x0 = W / 2 - tw / 2 - pad; x1 = W / 2 + tw / 2 + pad + (12 if cursor else 0)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
    bg, fg = ((20, 20, 22), (255, 255, 255)) if inv else ((255, 255, 255), (20, 20, 22))
    od.rounded_rectangle((x0, y - size * 0.75, x1, y + size * 0.75), radius=8, fill=(*bg, int(240 * alpha)))
    od.text((x0 + pad, y), s, font=f, fill=(*fg, int(255 * alpha)), anchor="lm")
    if cursor: od.rectangle((x0 + pad + tw + 3, y - size * 0.45, x0 + pad + tw + 12, y + size * 0.45), fill=(*fg, int(255 * alpha)))
    return Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")
def typed(words, t0, t, per_word=BEAT):
    k = int((t - t0) / per_word) + 1; s = " ".join(words[:max(0, min(len(words), k))]); return s
def bubble(im, s, x, y, t):
    a = ease(t / 0.12); sc = 0.85 + 0.15 * a
    if a <= 0: return im
    f = F("m", int(26 * sc)); d = ImageDraw.Draw(im); tw = d.textlength(s, font=f)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
    od.rounded_rectangle((x, y, x + tw + 36, y + 50 * sc), radius=int(22 * sc), fill=(64, 132, 255, int(235 * a)))
    od.text((x + 18, y + 25 * sc), s, font=f, fill=(255, 255, 255, int(255 * a)), anchor="lm")
    return Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")
def card(word, white, size=150, sub=None):
    im = Image.new("RGB", (W, H), (244, 241, 234) if white else (8, 8, 9)); d = ImageDraw.Draw(im)
    d.text((W // 2, H // 2), word, font=F("b", size), fill=(10, 10, 10) if white else (250, 250, 250), anchor="mm")
    if sub: d.text((W // 2, H // 2 + 110), sub, font=F("m", 26), fill=(90, 90, 90) if white else (170, 170, 170), anchor="mm")
    return im
def grid(tiles, n, t0, t, step):
    """n x n grid; tiles appear one per `step` seconds, each with a small punch-in."""
    im = Image.new("RGB", (W, H), (10, 10, 11)); cw, ch = W // n, H // n
    for i, tile in enumerate(tiles[: n * n]):
        ta = t - (t0 + i * step)
        if ta < 0: continue
        s = 1.12 - 0.12 * ease(ta / 0.15); cell = zoom(tile, s).resize((cw - 4, ch - 4))
        im.paste(cell, ((i % n) * cw + 2, (i // n) * ch + 2))
    return im
def glitch(im, k):
    if k <= 0: return im
    a = np.asarray(im).copy(); sh = int(6 + 18 * k)
    a[..., 0] = np.roll(a[..., 0], sh, axis=1); a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
    for _ in range(int(6 * k)):
        y = rng.integers(0, H - 20); h = rng.integers(4, 20); a[y:y + h] = np.roll(a[y:y + h], rng.integers(-60, 60), axis=1)
    return Image.fromarray(a)
def leak(im, k):
    if k <= 0: return im
    a = np.asarray(im, np.float32); xx = np.linspace(0, 1, W)[None, :, None]
    g = np.exp(-((xx - 0.85) / 0.25) ** 2) * np.array([255, 150, 70]) * 0.55 * k
    return Image.fromarray(np.clip(a + g, 0, 255).astype(np.uint8))
def finish(im, t):
    """The designed layer: faint registration grid + film grain + gentle vignette."""
    a = np.asarray(im, np.float32)
    for x in (W // 3, 2 * W // 3): a[:, x] = a[:, x] * 0.86 + 255 * 0.14
    for y in (H // 3, 2 * H // 3): a[y, :] = a[y, :] * 0.86 + 255 * 0.14
    a += rng.normal(0, 3.5, (H, W, 1))
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.22 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))
b = lambda n: n * BEAT
HOOK = [("m_wall_units", 0), ("s_roof_vrf", None), ("s_thermal", None), ("m_wall_units", 18), ("s_boiler", None), ("s_roof_vrf", None), ("s_thermal", None), ("m_wall_units", 36)]
def frame(t):
    if t < b(4):                                                   # HOOK: typed line over 8 half-beat cuts, warm
        k = int(t / (BEAT / 2)); n, off = HOOK[k]; u = t - k * BEAT / 2
        im = WARM(MV[n][min(53, off + int(u * FPS))] if off is not None else zoom(ST[n], 1.06 + 0.08 * u / (BEAT / 2)))
        s = typed(["Your", "AC", "makes", "heat."], 0.0, t)
        if b(3) <= t < b(3) + 0.3: s = s.replace("heat.", random.choice(["h3@t.", "he#t.", "h-1@t"])); im = glitch(im, 1.0)
        return box_text(im, s, cursor=int(t * 3) % 2 == 0)
    if t < b(9):                                                   # GRID: the regular way fills up
        tiles = [WARM(ST["s_geyser"]), WARM(ST["s_roof_vrf"]), WARM(ST["s_boiler"]), WARM(MV["m_wall_units"][40])]
        im = grid(tiles, 2, b(4), t, BEAT)
        if t > b(8): im = grid(tiles + [WARM(ST["s_roof_vrf"]), WARM(ST["s_thermal"]), WARM(ST["s_geyser"]), WARM(MV["m_wall_units"][10]), WARM(ST["s_boiler"])], 3, b(8), t, BEAT / 8)
        return box_text(im, typed(["Then", "you", "pay", "to", "make", "it", "again."], b(4.5), t, BEAT / 2), size=36)
    if t < b(12):                                                  # FLASH: paid / for / twice
        k = int((t - b(9)) / BEAT); return [card("Paid", False), card("for", True), card("twice.", False)][min(2, k)]
    if t < b(18):                                                  # ANSWER: AVITOR, true colour, chat bubbles
        im = zoom(ST["s_hero"], 1.0 + 0.05 * (t - b(12)) / b(6)) if t < b(13.5) else mv("m_orbit", b(13.5), t, 0.6)
        im = leak(im, max(0, 1 - (t - b(12)) / 0.4))
        ImageDraw.Draw(im).text((48, 40), "AVITOR", font=F("b", 30), fill=(255, 255, 255))
        im = bubble(im, "Cools your rooms.", 120, 430, t - b(13)); im = bubble(im, "Heats your water.", 120, 492, t - b(14.5))
        return bubble(im, "At the same time.", 120, 554, t - b(16))
    if t < b(18) + 0.3: return glitch(card("", False), 1.2 - (t - b(18)) / 0.3)        # ink / glitch reset
    t2 = t - 0.3
    if t2 < b(24):                                                 # COOL. HEAT. AT ONCE. one word per image
        k = int((t2 - b(18)) / (2 * BEAT)); u = t2 - b(18) - k * 2 * BEAT
        if k == 0: im = COOL(zoom(ST["s_cassette"], 1.05 + 0.06 * u / (2 * BEAT))); w = "Cool."
        elif k == 1: im = mv("m_water", b(18) + 2 * BEAT, t2, 0.5); w = "Heat."
        else: im = mv("m_xray_push", b(22), t2, 0.6); w = "At once."
        return box_text(im, w, size=40)
    if t2 < b(30):                                                 # HOLD: the open ceiling, style-A pipes
        im = mv("m_xray_push", b(22), t2, 0.6)
        im = box_text(im, typed(["Water", "inside."], b(24.5), t2, BEAT), size=36, y=H - 150)
        return box_text(im, typed(["The", "gas", "stays", "outside."], b(27), t2, BEAT / 2), size=36, y=H - 95) if t2 > b(27) else im
    if t2 < b(36):                                                 # EVERYWHERE: a 3 x 3 grid fills on eighth notes
        tiles = [COOL(ST[n]) for n in ("t_villa", "t_apartment", "t_hotel", "t_factory", "t_kitchen", "t_salon")] + [ST["s_tank_band"], ST["s_ports"], ST["s_hero"]]
        im = grid(tiles, 3, b(30), t2, BEAT / 2)
        return box_text(im, typed(["Homes.", "Hotels.", "Salons.", "Factories."], b(31), t2, BEAT), size=36)
    if t2 < b(42):                                                 # PRODUCT: the one premium moment
        im = mv("m_orbit", b(36), t2, 0.8, off=28); im = leak(im, max(0, 1 - (t2 - b(36)) / 0.5))
        im = box_text(im, "One machine." if t2 < b(39) else "Seven models. 3 to 20 TR.", size=36, y=H - 110, alpha=ease((t2 - b(36.5)) / 0.2))
        return im
    if t2 < b(46):                                                 # NUMBERS: one per beat
        k = min(3, int((t2 - b(42)) / BEAT)); u = t2 - b(42) - k * BEAT
        n, num, lab, f = (("s_cassette", "16 °C", "cool air", COOL), ("s_tank_band", "55 °C", "hot water, up to", None),
                          ("s_ports", "7 °C", "chilled water", None), ("s_cassette", "30 °C", "winter warm air, up to", WARM))[k]
        im = zoom(ST[n], 1.3 - 0.25 * ease(u / 0.12)); im = f(im) if f else im
        d = ImageDraw.Draw(im); d.text((W // 2, H // 2 - 10), num, font=F("b", 150), fill=(255, 255, 255), anchor="mm")
        d.text((W // 2, H // 2 + 90), lab, font=F("m", 30), fill=(255, 255, 255), anchor="mm"); return im
    if t2 < b(51):                                                 # END: one word per beat, black / white
        k = min(4, int((t2 - b(46)) / BEAT))
        return [card("Cool.", False), card("Hot.", True), card("Together.", False), card("One machine.", True, 120), card("", False)][k] if k < 4 else end(t2 - b(50))
    return end(t2 - b(50))
def end(u):
    im = Image.new("RGB", (W, H), (8, 8, 9)); a = ease(u / 0.4)
    wm = Image.open(f"{ROOT}/film/brand/avitor_wordmark-R_white.png").convert("RGBA"); wm = wm.resize((520, int(520 * wm.height / wm.width)))
    wm.putalpha(wm.split()[3].point(lambda v: int(v * a))); im.paste(wm, (W // 2 - 260, 280 - wm.height // 2), wm)
    d = ImageDraw.Draw(im); c = int(170 * ease((u - 0.5) / 0.4))
    d.text((W // 2, 420), "Seven models, 3 to 20 TR  ·  3-year warranty on the outdoor unit  ·  Patent applied", font=F("m", 25), fill=(c, c, c), anchor="mm")
    return im

N = int(T * FPS)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "/tmp/social_pic.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS; enc.stdin.write(np.asarray(finish(frame(t), t), np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("picture done", N)

# ---------------------------------------------------------------- sound: 112.5 BPM, built with the cut
SR = SND.SR; n = int(T * SR); mix = np.zeros(n)
def put(t, x, g=1.0):
    i = int(t * SR); j = min(n, i + len(x)); mix[i:j] += x[:j - i] * g
tt = np.arange(int(0.4 * SR)) / SR
kick = np.sin(2 * np.pi * (48 + 90 * np.exp(-tt * 28)) * tt) * np.exp(-tt * 8)
clap = SND._bp_fft(SND.noise(int(0.18 * SR)), 900, 6000) * np.exp(-np.arange(int(0.18 * SR)) / SR * 22)
hat = SND._bp_fft(SND.noise(int(0.04 * SR)), 7000, 15000) * np.exp(-np.arange(int(0.04 * SR)) / SR * 110)
tick = SND._bp_fft(SND.noise(int(0.02 * SR)), 2500, 9000) * np.exp(-np.arange(int(0.02 * SR)) / SR * 250)
def bass(t, f, dur):
    d = np.arange(int(dur * SR)) / SR; put(t, np.tanh(2.5 * np.sin(2 * np.pi * f * d)) * np.exp(-d * 3) * 0.28)
SEC = [(0, 9, 1.0), (9, 12, 0.0), (12, 18, 0.8), (18.55, 36.55, 1.0), (36.55, 42.55, 0.7), (42.55, 46.55, 1.0)]
for s0, s1, lvl in SEC:
    for k in np.arange(s0, s1, 1.0):
        t = b(k)
        if lvl == 0: continue
        put(t, kick, 0.55 * lvl); put(t + BEAT / 2, hat, 0.22 * lvl); put(t + BEAT / 4, hat, 0.10 * lvl); put(t + 3 * BEAT / 4, hat, 0.10 * lvl)
        if int(k) % 2 == 1: put(t, clap, 0.35 * lvl)
        if int(k) % 4 == 0: bass(t, [55.0, 55.0, 43.65, 49.0][int(k / 4) % 4], 4 * BEAT)
for k in range(9, 12): put(b(k), SND.sfx("hit"), 1.2); put(b(k), kick, 0.8)           # the flash cards: impacts
for k in range(46, 50): put(b(k), SND.sfx("hit"), 0.9); put(b(k), kick, 0.7)
for t0 in (b(10.5), b(35.0)):                                                         # risers into the answer and the product
    r = np.arange(int(1.5 * BEAT * SR)) / SR; put(t0, SND._bp_fft(SND.noise(len(r)), 600, 9000) * (r / r[-1]) ** 2 * 0.3)
put(b(12), SND.sfx("hit"), 1.5); put(b(12), SND.sfx("swell"), 1.0); put(b(36.55), SND.sfx("hit"), 1.3); put(b(36.55), SND.sfx("chime"), 0.8)
put(b(3), SND._bp_fft(SND.noise(int(0.3 * SR)), 300, 8000) * 0.25)                   # the h3@t glitch
put(b(18), SND._bp_fft(SND.noise(int(0.3 * SR)), 300, 8000) * 0.3); put(b(18), SND.sfx("whoosh"), 1.5)
for k in range(4): put(b(42 + k) + 0.3, SND.sfx("tap"), 1.4)                           # number snaps
for t0, words, step in ((0, 4, BEAT), (b(4.5), 7, BEAT / 2), (b(24.8), 2, BEAT), (b(27.3), 4, BEAT / 2), (b(31.3), 4, BEAT)):   # typing clicks
    for w in range(words):
        for c in range(4): put(t0 + w * step + c * 0.035, tick, 0.5)
put(b(50), SND.sfx("chime"), 1.0)
mix = np.tanh(mix * 1.3) / np.tanh(1.3); mix /= max(1e-6, np.abs(mix).max() / 0.9)
wf = wave.open("/tmp/social_mix.wav", "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes()); wf.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/social_pic.mp4", "-i", "/tmp/social_mix.wav", "-af", "loudnorm=I=-14:TP=-1.0:LRA=6",
                "-ar", "48000", "-ac", "2", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("FINAL", OUT)
