"""Enrich v3 long film: the edit. Picture (render/results/f05v3/f05v3_long_a: one mp4 per moving shot, 60 fps) + the social
test's stills (render/results/f05v3/f05v3_social_a) + Lily (render/results/f05v3/f05v3_long_vo/vo) + type system A
(Clash Grotesk + General Sans, Dev 13 Nov) on frosted glass, never black cards. 1280x720, 60 fps, -16 LUFS.
   FONT_DIR=<fontshare dir> python edit_long.py <out.mp4> [workers]"""
import os, sys, json, glob, math, subprocess, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "film", "tools")); import prod_sound as SND
OUT = sys.argv[1]; NW = int(sys.argv[2]) if len(sys.argv) > 2 else 4
W, H, FPS = 1280, 720, 60
CL = os.environ.get("CLIPS_DIR") or os.path.join(ROOT, "render/results/f05v3/f05v3_long_a"); STL = os.path.join(ROOT, "render/results/f05v3/f05v3_social_a")
VOD = os.path.join(ROOT, "render/results/f05v3/f05v3_long_vo/vo"); VO = json.load(open(f"{VOD}/vo.json"))["durations"]
SH = {s["name"]: s for s in json.load(open(f"{CL}/shots.json"))}
FD = os.environ["FONT_DIR"]; TMP = os.environ.get("EDIT_TMP", "/tmp/edit_long"); os.makedirs(TMP, exist_ok=True)
_FC = {}
def font(name, size):
    k = (name, size)
    if k not in _FC: _FC[k] = ImageFont.truetype(glob.glob(f"{FD}/**/{name}.otf", recursive=True)[0], size)
    return _FC[k]
BIG, MID, SMALL, KICK, NUM = "ClashGrotesk-Medium", "GeneralSans-Medium", "GeneralSans-Regular", "GeneralSans-Semibold", "ClashGrotesk-Light"
LEAD, GAP, TAIL = 0.55, 0.45, 0.75

# ---------------------------------------------------------------- the timeline: (kind, source, lines, card)
# card: dict(k=kicker, t=title, s=sub, n=small note, num=big number, at=line index the card appears on, pos="ll"/"lr"/"ul")
TL = [
    ("clip", "o1_water", ["a01"], dict(t="Warm water. Cool air.")),
    ("clip", "o2_cassette", ["a02"], dict(t="Felt by every guest.", s="Seen by none.")),
    ("clip", "o3_street", ["a03"], dict(k="ENRICH  ·  7 CITIES", t="100+ salons.", s="Cool air and warm water, all day, at the same time.")),
    ("clip", "day_glide", ["a04"], dict(k="10:30 AM", t="Every chair. Every basin.")),
    ("clip", "ow_alley", ["a05", "a06"], dict(k="11:00 AM  ·  THE REGULAR WAY", t="Two systems.", s="The AC heats the air outside.", fx="shimmer")),
    ("still", "s_geyser", ["a07"], dict(k="THE REGULAR WAY", t="Water heaters", s="make the same heat again.")),
    ("split", ("ow_alley", "s_geyser"), ["a08"], dict(t="Two machines. Two bills.", s="The same heat, paid for twice.", labels=("Regular AC", "Water heater"))),
    ("clip", "meet_orbit", ["a09", "a10"], dict(t="Meet AVITOR.", s="Cools your salon. Heats its water. At the same time.", at=0, wordmark=True)),
    ("num", [("s_cassette", "16 °C", "cool air", "cool"), ("s_tank_band", "55 °C", "hot water, up to", None), ("s_ports", "7 °C", "chilled water", None)], ["a11"], {}),
    ("num", [("s_cassette", "30 °C", "warm air in winter, up to", "warm")], ["a12"], {}),
    ("clip", "g_pipes", ["a13"], dict(t="Only water comes inside.", s="The gas stays in the machine.")),
    ("clip", "fit_yard", ["a14"], dict(k="12:30 PM  ·  THE BACK", t="AVITOR, with its tank.")),
    ("clip", "fit_xray_blue", ["a15"], dict(k="CHILLED WATER", t="Two blue pipes.", s="To a slim unit in every ceiling, and back.")),
    ("clip", "fit_xray_red", ["a16"], dict(k="HOT WATER", t="Two red pipes.", s="To every basin.")),
    ("clip", "c_terrace", ["a17", "a18"], dict(k="CONFIGURATIONS", t="Configured to fit.", s="Back yard  ·  Terrace", at=0)),
    ("clip", "c_pair", ["a19"], dict(k="CONFIGURATIONS", t="Two machines, side by side.", s="For a flagship.")),
    ("still", "s_tank_band", ["a20"], dict(k="CONFIGURATIONS", t="One large tank,", s="or a few smaller ones.", n="Sized for each salon with Jivo's own software.")),
    ("clip", "r_glide", ["a21", "a22"], dict(k="SATURDAY, 4 PM", t="The busiest hour.", s="The more it cools, the more hot water it makes.", at=0)),
    ("clip", "r_water", ["a23", "a24"], dict(k="HOT WATER", num="570 L", s="an hour, about 70 hair washes.*", n="*5 TR model, 55 °C mixed to 40 °C, ~15 L a wash. Estimate.", pos="lr")),
    ("clip", "w_salon", ["a25"], dict(k="DECEMBER, 9 AM", t="Warm air, up to 30 °C.", s="The same machine, warming the salon.", fx="winter")),
    ("compare", ("ow_alley", "c_pair"), ["a26", "a27", "a28", "a29"], {}),
    ("clip", "safe", ["a30", "a31"], dict(fx="safe")),
    ("clip", "svc_ports", ["a32", "a33"], dict(fx="service")),
    ("clip", "sizes", ["a34"], dict(fx="sizes")),
    ("clip", "end_pull", ["a35"], dict(t="Weather changes.", s="AVITOR doesn't.")),
    ("end", "end_pull", [], {}),
]
def seg_len(kind, src, lines):
    if kind == "clip": return SH[src]["end"] - SH[src]["start"] + 1
    if kind == "end": return int(5.0 * FPS)
    return int(round((0.4 + sum(VO[k] for k in lines) + GAP * (len(lines) - 1) + 0.65) * FPS))
SEG, t0 = [], 0
for kind, src, lines, card in TL:
    n = seg_len(kind, src, lines); starts, t = [], t0 / FPS + (LEAD if kind == "clip" else 0.4)
    for k in lines: starts.append(t); t += VO[k] + GAP
    SEG.append(dict(kind=kind, src=src, lines=lines, card=card, f0=t0, n=n, starts=starts)); t0 += n
TOTAL = t0

# ---------------------------------------------------------------- drawing
rng = np.random.default_rng(5)
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def glass(im, box, tone="dark", r=20, alpha=1.0):
    x0, y0, x1, y1 = [int(v) for v in box]; base = im.convert("RGBA")
    if alpha <= 0: return im
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x1, y1 + 10), r, fill=(0, 0, 0, int(60 * alpha)))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(16)))
    crop = base.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(30 if tone == "dark" else 44))
    a = np.asarray(crop, np.float32); tint = np.array([18, 20, 26, 255]) if tone == "dark" else np.array([255, 255, 255, 255])
    k = 0.42 if tone == "dark" else 0.58; a = a * (1 - k) + tint * k
    pane = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); m = Image.new("L", pane.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), r, fill=int(255 * alpha)); base.paste(pane, (x0, y0), m)
    e = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(e).rounded_rectangle((x0, y0, x1, y1), r, outline=(255, 255, 255, int(60 * alpha)), width=1)
    return Image.alpha_composite(base, e).convert("RGB")
def tw(s, f, track=0):
    if not track: return ImageDraw.Draw(Image.new("L", (1, 1))).textlength(s, font=f)
    return sum(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(c, font=f) + f.size * track / 1000 for c in s)
def text(d, xy, s, f, fill, track=0, a=1.0):
    fill = (*fill[:3], int(255 * a))
    if not track: d.text(xy, s, font=f, fill=fill, anchor="ls"); return
    x, y = xy
    for c in s: d.text((x, y), c, font=f, fill=fill, anchor="ls"); x += d.textlength(c, font=f) + f.size * track / 1000
WM = Image.open(os.path.join(ROOT, "film/brand/avitor_wordmark-R_white.png")).convert("RGBA")
def card(im, c, a, rise):
    """A frosted-glass info card. Kicker (General Sans Semibold, +120 tracking), title (Clash Grotesk, -20), sub (General Sans)."""
    if a <= 0 or not c: return im
    fk, ft, fs, fn, fnum = font(KICK, 15), font(BIG, 52), font(MID, 24), font(SMALL, 14), font(NUM, 120)
    lines_w = [tw(c.get("k", ""), fk, 120), tw(c.get("t", ""), ft, -20), tw(c.get("s", ""), fs), tw(c.get("n", ""), fn), tw(c.get("num", ""), fnum, -30)]
    w = int(max(lines_w) + 64); hh = 32 + (26 if c.get("k") else 0) + (60 if c.get("t") else 0) + (112 if c.get("num") else 0) + (34 if c.get("s") else 0) + (26 if c.get("n") else 0) + 10
    pos = c.get("pos", "ll"); x0 = 64 if pos == "ll" else W - 64 - w; y0 = H - 64 - hh + int(10 * (1 - rise))
    im = glass(im, (x0, y0, x0 + w, y0 + hh), "dark", alpha=a)
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); x = x0 + 32; y = y0 + 32
    if c.get("k"): y += 14; text(d, (x, y), c["k"], fk, (236, 238, 242), 120, a); y += 12
    if c.get("num"): y += 104; text(d, (x - 4, y), c["num"], fnum, (255, 255, 255), -30, a); y += 8
    if c.get("t"): y += 50; text(d, (x - 2, y), c["t"], ft, (255, 255, 255), -20, a); y += 10
    if c.get("s"): y += 28; text(d, (x, y), c["s"], fs, (228, 230, 236), 0, a); y += 6
    if c.get("n"): y += 22; text(d, (x, y), c["n"], fn, (186, 190, 198), 0, a)
    im = Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")
    if c.get("wordmark"):
        ww = 300; wm = WM.resize((ww, int(ww * WM.height / WM.width))); al = wm.split()[3].point(lambda v: int(v * a)); wm.putalpha(al)
        im.paste(wm, (W - 64 - ww, 64), wm)
    return im
def chip(im, xy, s, a, dot=None, tone="dark"):
    f = font(MID, 17); w = int(tw(s, f) + (44 if dot else 28)); x, y = int(xy[0] - w / 2), int(xy[1])
    im = glass(im, (x, y, x + w, y + 34), tone, r=17, alpha=a); d = ImageDraw.Draw(im)
    if dot: d.ellipse((x + 14, y + 12, x + 24, y + 22), fill=dot)
    d.text((x + (32 if dot else 14), y + 23), s, font=f, fill=(255, 255, 255) if tone == "dark" else (20, 22, 26), anchor="ls"); return im
def shimmer(im, pins, i, t):
    a = np.asarray(im).copy()
    for tr in pins.values():
        p = tr[min(len(tr) - 1, i // 2)]
        if p[2] <= 0: continue
        x0, x1 = int(max(0, p[0] - 70)), int(min(W, p[0] + 70)); y0, y1 = int(max(0, p[1] - 150)), int(max(0, p[1] - 4))
        if x1 - x0 < 10 or y1 - y0 < 10: continue
        reg = a[y0:y1, x0:x1].copy()
        for yy in range(reg.shape[0]):
            k = (1 - yy / reg.shape[0]); sft = int(round(2.2 * k * math.sin(yy * 0.21 + t * 9.0)))
            a[y0 + yy, x0:x1] = np.roll(reg[yy], sft, axis=0)
    return Image.fromarray(a)
def grade(im, warm):
    a = np.asarray(im, np.float32); cool, wrm = np.array([0.86, 0.95, 1.10]), np.array([1.10, 1.00, 0.84])
    return Image.fromarray(np.clip(a * (cool * (1 - warm) + wrm * warm), 0, 255).astype(np.uint8))
def finish(im):
    a = np.asarray(im, np.float32) + rng.normal(0, 2.2, (H, W, 1)); return np.clip(a, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- per-segment frame source
class Clip:
    def __init__(self, name, scale=None):
        args = ["ffmpeg", "-v", "error", "-i", f"{CL}/{name}.mp4"] + (["-vf", f"scale={scale[0]}:{scale[1]}"] if scale else []) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.p = subprocess.Popen(args, stdout=subprocess.PIPE); self.sz = scale or (W, H); self.last = None
    def next(self):
        b = self.p.stdout.read(self.sz[0] * self.sz[1] * 3)
        if len(b) == self.sz[0] * self.sz[1] * 3: self.last = Image.frombytes("RGB", self.sz, b)
        return self.last
def still(n): return Image.open(f"{STL}/{n}.jpg").convert("RGB").resize((W, H))
def card_alpha(seg, t):
    c = seg["card"]; st = seg["starts"][c.get("at", 0)] if seg["starts"] else seg["f0"] / FPS
    end = (seg["f0"] + seg["n"]) / FPS; return ease((t - st + 0.15) / 0.35) * ease((end - t) / 0.3), ease((t - st + 0.15) / 0.45)
CONTACT = ["+91 98201 12340   |   +91 91526 13999", "A701, 7th Floor, Integrated Arcade (Kamna Siddhi), Above Laxmi Farsan, Near Natural Ice Cream,",
           "RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400 077"]
def render_seg(si):
    seg = SEG[si]; kind, src, c = seg["kind"], seg["src"], seg["card"]; path = f"{TMP}/seg_{si:02d}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    clip = Clip(src) if kind == "clip" else None
    if kind == "split": L, Rs = Clip(src[0], (560, 315)), still(src[1]).resize((560, 315)); bgc = Clip("day_glide")
    if kind == "compare": L, Rr = Clip(src[0], (560, 315)), Clip(src[1], (560, 315)); bgc = Clip("day_glide")
    if kind == "end": endbg = Image.open(f"{TMP}/end_last_raw.png").convert("RGB")
    for i in range(seg["n"]):
        t = (seg["f0"] + i) / FPS; u = i / max(1, seg["n"] - 1)
        if kind == "clip":
            im = clip.next(); fx = c.get("fx")
            if src == "end_pull" and i == seg["n"] - 1: im.save(f"{TMP}/end_last_raw.png")
            if fx == "shimmer": im = shimmer(im, SH[src]["pins"], i, t)
            if fx == "winter": im = grade(im, ease((u - 0.25) / 0.5))
            if fx == "safe":
                pins = SH[src]["pins"]; a = ease((t - seg["starts"][0] - 0.6) / 0.4)
                for j, (nm, tr) in enumerate(sorted(pins.items())):
                    p = tr[min(len(tr) - 1, i // 2)]
                    if p[2] <= 0 or not (60 < p[0] < W - 60 and 40 < p[1] < H - 120): continue
                    pause = nm.endswith("_4"); im = chip(im, (p[0], p[1] + 14), "Paused" if pause else "Running", a, (255, 176, 64) if pause else (80, 210, 140))
                b = ease((t - seg["starts"][1] + 0.1) / 0.35)
                if b > 0:
                    x0, y0 = W - 64 - 380, 64 + int(8 * (1 - b)); im = glass(im, (x0, y0, x0 + 380, y0 + 132), "light", alpha=b); d = ImageDraw.Draw(im)
                    d.text((x0 + 24, y0 + 36), "AVITOR  ·  Enrich", font=font(KICK, 14), fill=(40, 42, 48), anchor="ls")
                    d.text((x0 + 24, y0 + 70), "Ceiling unit 4 needs attention.", font=font(MID, 20), fill=(16, 18, 22), anchor="ls")
                    d.rounded_rectangle((x0 + 24, y0 + 86, x0 + 190, y0 + 116), 15, fill=(20, 22, 26)); d.text((x0 + 107, y0 + 107), "Call our team", font=font(MID, 15), fill=(255, 255, 255), anchor="ms")
                im = card(im, dict(k="7:30 PM", t="Only that station pauses.", s="Everything else keeps running."), *card_alpha(dict(seg, card=dict(at=0)), t))
            elif fx == "service":
                a1 = card_alpha(dict(seg, card=dict(at=0)), t); a1 = (a1[0] * ease((seg["starts"][1] - t) / 0.3), a1[1])
                im = card(im, dict(k="AFTER-SALES", t="Standard, proven parts.", s="Any trained technician can work on it. Our team is always ready."), *a1)
                a2 = card_alpha(dict(seg, card=dict(at=1)), t)
                im = card(im, dict(k="WARRANTY", t="3-year warranty", s="on the outdoor unit.*", n="*Terms and conditions apply."), *a2)
            elif fx == "sizes":
                a = ease((t - seg["starts"][0] - 0.2) / 0.4)
                for tr_ in ("3", "5", "8", "10", "12", "16", "20"):
                    nm, lab = f"Inst_Lineup_{tr_}TR", f"{tr_} TR"
                    p = SH[src]["pins"][nm][min(len(SH[src]["pins"][nm]) - 1, i // 2)]; im = chip(im, (p[0], p[1] - 46), lab, a)
                ca = card_alpha(dict(seg, card=dict(at=0)), t)
                im = card(im, dict(k="THE RANGE", t="Seven models, 3 to 20 TR.", s="One for every Enrich, mall salon to flagship.", n="10–20 TR sizes shown for illustration."), *ca)
            else:
                im = card(im, c, *card_alpha(seg, t))
        elif kind == "still":
            im = still(src); im = card(im, c, *card_alpha(seg, t))
        elif kind == "num":
            items = src; per = seg["n"] / len(items); k = min(len(items) - 1, int(i / per)); n_, num, lab, g = items[k]
            im = still(n_); im = grade(im, 0.0 if g == "cool" else 1.0) if g else im
            v = i - k * per; a = ease(v / (0.3 * FPS)) * ease((per - v) / (0.25 * FPS)); im = card(im, dict(num=num, s=lab, pos="lr"), a, ease(v / (0.45 * FPS)))
        elif kind in ("split", "compare"):
            bg = bgc.next().filter(ImageFilter.GaussianBlur(24)); im = Image.fromarray(np.clip(np.asarray(bg, np.float32) * 0.55, 0, 255).astype(np.uint8))
            lf = L.next(); rf = Rs if kind == "split" else Rr.next()
            for (x0, fr, lab) in ((64, lf, (c.get("labels") or ("The regular way", ""))[0] if kind == "split" else "The regular way"),
                                  (W - 64 - 560, rf, (c.get("labels") or ("", "Water heater"))[1] if kind == "split" else "AVITOR")):
                im = glass(im, (x0 - 10, 150 - 10, x0 + 570, 150 + 325), "dark", r=18); im.paste(fr, (x0, 150)); im = chip(im, (x0 + 280, 150 + 340), lab, 1.0)
            if kind == "split":
                d = ImageDraw.Draw(im); a = ease((t - seg["starts"][0] + 0.1) / 0.35)
                text(d, (64, 104), c["t"], font(BIG, 46), (255, 255, 255), -20, a); text(d, (66, 640), c["s"], font(MID, 24), (230, 232, 238), 0, a)
            else:
                st = seg["starts"]; d = ImageDraw.Draw(im)
                ttl = "Side by side." if t < st[1] - 0.2 else ("The regular way: an AC outside, gas pipes above the ceiling," if t < st[2] - 0.2 else "With AVITOR: no water heaters. Only water pipes inside.")
                sub = "" if t < st[1] - 0.2 else ("and a water heater at every basin, each on its own power point." if t < st[2] - 0.2 else "The gas work stays at the machine, outside.")
                text(d, (64, 104), ttl, font(BIG, 34 if len(ttl) > 30 else 46), (255, 255, 255), -15)
                if sub: text(d, (66, 640), sub, font(MID, 22), (230, 232, 238))
                b = ease((t - st[3] + 0.1) / 0.4)
                if b > 0:
                    im = Image.blend(im, Image.fromarray(np.clip(np.asarray(bg, np.float32) * 0.5, 0, 255).astype(np.uint8)), b * 0.85)
                    im = card(im, dict(k="POWER", num="Up to 40%", s="less power.*", n="*Compared with a regular AC plus water heaters. Savings depend on use."), b, b)
        elif kind == "end":
            im = endbg.copy(); a = ease(i / (0.6 * FPS))
            im = glass(im, (W / 2 - 360, 150, W / 2 + 360, 590), "dark", r=24, alpha=a); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            ww = 380; wm = WM.resize((ww, int(ww * WM.height / WM.width))); al = wm.split()[3].point(lambda v: int(v * a)); wm.putalpha(al); im.paste(wm, (int(W / 2 - ww / 2), 205), wm)
            fk, fs, fn = font(KICK, 15), font(MID, 19), font(SMALL, 15)
            for y, s, f, col in ((330, "MADE FOR ENRICH", fk, (236, 238, 242)), (378, "Seven models, 3 to 20 TR  ·  3-year warranty on the outdoor unit*  ·  Patent applied", fs, (230, 232, 238)),
                                 (440, CONTACT[0], font(MID, 22), (255, 255, 255)), (482, CONTACT[1], fn, (190, 194, 202)), (504, CONTACT[2], fn, (190, 194, 202)), (556, "*Terms and conditions apply.", fn, (170, 174, 182))):
                d.text((W / 2, y), s, font=f, fill=(*col, int(255 * a)), anchor="ms")
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        enc.stdin.write(finish(im).tobytes())
    enc.stdin.close(); enc.wait(); return path

if __name__ == "__main__":
    if os.environ.get("SOUND_ONLY") != "1":
        order = list(range(len(SEG)))
        end_i = next(i for i, s in enumerate(SEG) if s["kind"] == "end")
        with Pool(NW) as pool: parts = pool.map(render_seg, [i for i in order if i != end_i])
        parts.insert(end_i, render_seg(end_i))                      # needs the end_pull's last frame
        lst = f"{TMP}/list.txt"; open(lst, "w").writelines(f"file '{p}'\n" for p in parts)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{TMP}/pic.mp4"], check=True)
    # ------------------------------------------------------------ sound: Lily on the timeline, a quiet warm bed, small real sounds, voice first
    SR = SND.SR; n = int(TOTAL / FPS * SR) + SR; vo = np.zeros(n); bed = np.zeros(n)
    def put(buf, t, x, g=1.0):
        i = int(t * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i] * g
    def rd(p):
        w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768; return x
    for s in SEG:
        for k, st in zip(s["lines"], s["starts"]): put(vo, st, rd(f"{VOD}/{k}.wav"), 1.0)
    tt = np.arange(n) / SR; chords = [(110.0, 164.8, 220.0, 277.2), (98.0, 146.8, 196.0, 246.9), (87.3, 130.8, 174.6, 220.0), (98.0, 146.8, 196.0, 293.7)]
    for ci in range(int(TOTAL / FPS / 8) + 1):                 # slow pad, 8 s per chord, soft attack and release
        a0 = ci * 8.0; seglen = int(8.6 * SR); d_ = np.arange(seglen) / SR; env = np.minimum(1, d_ / 2.5) * np.minimum(1, (8.6 - d_) / 2.5)
        x = sum(np.sin(2 * np.pi * f * d_ + ci) * (0.5 if j == 0 else 0.28) for j, f in enumerate(chords[ci % 4])) * env * 0.06; put(bed, a0, x)
    for s in SEG:
        t0s = s["f0"] / FPS; dur = s["n"] / FPS
        if s["src"] in ("o1_water", "r_water"): put(bed, t0s, SND.sfx("water", dur), 0.8)
        if s["src"] in ("ow_alley", "c_pair", "meet_orbit", "fit_yard", "svc_ports", "g_pipes"): put(bed, t0s, SND.sfx("hum", dur), 0.5)
        if s["src"] in ("day_glide", "r_glide", "w_salon", "safe", "o2_cassette"): put(bed, t0s, SND.sfx("room", dur), 0.6)
    env = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same"); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
    mix = vo + bed * duck; mix /= max(1e-6, np.abs(mix).max() / 0.9)
    wf = wave.open(f"{TMP}/mix.wav", "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix * 32767).astype(np.int16).tobytes()); wf.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/pic.mp4", "-i", f"{TMP}/mix.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "48000", "-ac", "2",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print("FINAL", OUT, f"{TOTAL / FPS:.1f} s")
