"""AVITOR for Hotels v3: the cut. Shot clips (from Modal) + Lily + titles + a synthesised sound bed -> one mp4.

  python3 film/hotel/v3/cut_v3.py --batch v3f --out film/out/AVITOR_for_Hotels_v3_1080p60.mp4 [--fps 60 --height 1080]
  python3 film/hotel/v3/cut_v3.py --batch v3t --out /tmp/test30.mp4 --fps 30 --height 720 --until 30
Shot order and lengths come from film_v3.py (SHOTS_FILM); every voice line is placed at a fixed time, so cuts land on
the words they illustrate (word times from ElevenLabs' alignment in render/hotel_v3/vo/vo.json).
Titles are short, large and calm, never over the machine's face; numbers appear only after the picture has shown them.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
VO_DIR = os.path.join(REPO, "render", "hotel_v3", "vo")
FONT = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
FONT_B = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
END = 7.0


def arg(k, d=None):
    a = sys.argv[1:]
    return a[a.index(k) + 1] if k in a else d


BATCH, OUT = arg("--batch", "v3f"), arg("--out", os.path.join(REPO, "film", "out", "AVITOR_for_Hotels_v3_1080p60.mp4"))
FPS, HGT = int(arg("--fps", 60)), int(arg("--height", 1080))
WID = HGT * 16 // 9
UNTIL = float(arg("--until", 0)) or None
TMP = arg("--tmp", "/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/cut_v3")
os.makedirs(TMP, exist_ok=True)
CLIPS = [os.path.join(REPO, "render", "hotel_film", b) for b in BATCH.split(",")]   # first batch that has a shot wins (fix batches first)

src = open(os.path.join(HERE, "film_v3.py")).read()
body = src[src.index("SHOTS_FILM = ["):src.index("BUILD = {")]
SHOTS = [(k, float(s)) for k, s in re.findall(r'\("(H[0-9]+[a-z]?)", ([0-9.]+),', body)]
T0 = {}
t = 0.0
for k, s in SHOTS:
    T0[k] = t
    t += s
PIC = t
TOTAL = PIC + END

VO_AT = {"L01": 3.0, "L02": 13.0, "L03": 28.2, "L04": 40.6, "L05": 50.0, "L06": 56.4, "L07": 65.2, "L08": 75.4, "L09": 82.8,
         "L10": 93.6, "L11": 104.0, "L12": 118.6, "L13": 125.4, "L14": 136.4, "L15": 146.6, "L16": 161.0, "L17": 170.6,
         "L18": 183.4, "L19": 190.0}

# (start, duration, lines, style)  styles: low = lower-left statement, mid = centred statement, foot = small footnote
TITLES = [
    (29.0, 3.2, ["Heat pulled out of every room"], "low"),
    (34.6, 4.6, ["...and thrown into the sky"], "low"),
    (42.0, 3.4, ["A boiler burns fuel to make heat again"], "low"),
    (45.6, 2.8, ["You pay twice."], "mid"),
    (58.2, 4.6, ["Chilled water to every room", "It carries the room's heat back"], "low"),
    (66.0, 3.8, ["A sealed circuit lifts that heat"], "up"),
    (70.2, 3.6, ["Rooms: colder water back", "Tanks: hotter"], "up"),
    (76.0, 4.6, ["Cooling + hot water, at the same time"], "low"),
    (86.2, 5.0, ["Only water inside the hotel", "The gas stays sealed on the roof"], "low"),
    (94.2, 3.8, ["Night: heat banked in the tanks"], "low"),
    (99.2, 3.6, ["7 am: hot water already waiting"], "low"),
    (104.4, 2.8, ["Kitchen: hot water for every wash"], "low"),
    (108.2, 5.4, ["Laundry: every sheet and towel washed warm"], "low"),
    (119.0, 4.4, ["Pool + hot tub, warmed by the same heat"], "low"),
    (126.0, 4.2, ["Winter: rooms up to 30 °C"], "low"),
    (130.4, 3.6, ["Warm floors too"], "low"),
    (136.8, 2.0, ["Cool air down to 16 °C"], "low"),
    (138.9, 2.0, ["Hot water up to 55 °C"], "low"),
    (141.0, 4.2, ["Up to 40% less power*"], "mid"),
    (141.0, 4.2, ["*Compared with a separate AC and water heater doing the same work. Savings depend on use."], "foot"),
    (147.0, 3.8, ["Standard HVAC system: cools your air"], "low"),
    (151.4, 6.0, ["AVITOR: cools your air · heats your water", "warms your pool and floors"], "low"),
    (157.6, 2.2, ["Same space."], "mid"),
    (163.6, 5.6, ["Safe mode · the others keep running", "An alert on your phone"], "low"),
    (171.0, 4.6, ["Standard, proven parts"], "up"),
    (176.2, 4.6, ["Seven models · 3 to 20 TR · side by side"], "low"),
    (184.6, 3.6, ["3-year warranty on the outdoor unit*"], "mid"),
    (184.6, 3.6, ["*Terms and conditions apply."], "foot"),
]


def sh(*a, **kw):
    r = subprocess.run(a, capture_output=True, text=True, **kw)
    if r.returncode:
        print(" ".join(a)[:300], r.stderr[-1500:])
        raise SystemExit(1)
    return r


# ---------------------------------------------------------------- titles (PIL -> transparent PNG at output size)
def title_png(i, lines, style):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    im = Image.new("RGBA", (WID, HGT), (0, 0, 0, 0))
    s = HGT / 1080.0
    if style == "mid":
        f = ImageFont.truetype(FONT_B, int(64 * s))
    elif style == "foot":
        f = ImageFont.truetype(FONT, int(22 * s))
    else:
        f = ImageFont.truetype(FONT, int(50 * s))
    d = ImageDraw.Draw(im)
    lh = int(f.size * 1.3)
    if style == "mid":
        y = (HGT - lh * len(lines)) // 2
    elif style == "foot":
        y = HGT - int(50 * s)
    elif style == "up":
        y = int(110 * s)
    else:
        y = HGT - int(120 * s) - lh * (len(lines) - 1)
    pos = []
    for k, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        x = (WID - w) / 2 if style in ("mid", "foot") else int(96 * s)
        pos.append((x, y + k * lh, ln))
    sha = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sha)
    if style in ("low", "up"):                     # a soft dark falloff behind the words (no box): readable on bright walls
        x1 = max(d.textlength(ln, font=f) for ln in lines) + int(96 * s)
        y0 = pos[0][1] - int(40 * s)
        y1 = pos[-1][1] + lh + int(30 * s)
        ds.ellipse([-int(240 * s), y0 - int(60 * s), x1 + int(160 * s), y1 + int(60 * s)], fill=(0, 0, 0, 120))
        sha = sha.filter(ImageFilter.GaussianBlur(int(60 * s)))
        ds = ImageDraw.Draw(sha)
    for x, yy, ln in pos:
        ds.text((x, yy), ln, font=f, fill=(0, 0, 0, 230))
    sha2 = sha.filter(ImageFilter.GaussianBlur(int(6 * s)))
    im.alpha_composite(sha2)
    for x, yy, ln in pos:
        d.text((x, yy), ln, font=f, fill=(246, 245, 242, 255))
    if style in ("low", "up"):                    # a thin accent rule above the first line (red / blue, the brand bar)
        x0, y0 = int(96 * s), pos[0][1] - int(16 * s)
        d.rectangle([x0, y0, x0 + int(28 * s), y0 + int(4 * s)], fill=(230, 40, 50, 255))
        d.rectangle([x0 + int(28 * s), y0, x0 + int(56 * s), y0 + int(4 * s)], fill=(30, 110, 240, 255))
    p = os.path.join(TMP, f"title_{i:02d}.png")
    im.save(p)
    return p


def end_card():
    from PIL import Image, ImageDraw, ImageFont
    s = HGT / 1080.0
    im = Image.new("RGB", (WID, HGT), (13, 15, 18))
    d = ImageDraw.Draw(im)
    wm = Image.open(os.path.join(REPO, "print", "stickers_v3", "art", "wordmark_4x10.png")).convert("RGBA")
    wm = wm.crop(wm.getbbox())
    px = wm.load()
    for yy in range(wm.height):                    # black letters -> white on the dark card; the red / blue bar stays
        for xx in range(wm.width):
            r, g, b, a = px[xx, yy]
            if a and r < 90 and g < 90 and b < 90:
                px[xx, yy] = (245, 245, 245, a)
    ww = int(620 * s)
    wm = wm.resize((ww, int(wm.height * ww / wm.width)))
    y = int(380 * s)
    im.paste(wm, ((WID - ww) // 2, y), wm)

    def ctext(txt, yy, size, font=FONT, fill=(235, 235, 232)):
        f = ImageFont.truetype(font, int(size * s))
        w = d.textlength(txt, font=f)
        d.text(((WID - w) / 2, yy), txt, font=f, fill=fill)
    ctext("Weather changes. AVITOR doesn't.", int(270 * s), 44, FONT_B)
    y2 = y + wm.height + int(60 * s)
    ctext("PATENT APPLIED", y2, 20, FONT, (200, 200, 196))
    ctext("3-year warranty on the outdoor unit*", y2 + int(56 * s), 28)
    ctext("+91 98201 12340   |   +91 91526 13999", y2 + int(116 * s), 26)
    ctext("A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077",
          y2 + int(162 * s), 19, FONT, (180, 180, 176))
    ctext("*Terms and conditions apply.", HGT - int(60 * s), 17, FONT, (150, 150, 146))
    p = os.path.join(TMP, "endcard.png")
    im.save(p)
    return p


# ---------------------------------------------------------------- picture
def shot_clip(k, secs):
    out = os.path.join(TMP, f"shot_{k}.mp4")
    d = next((os.path.join(b, k) for b in CLIPS if os.path.isdir(os.path.join(b, k))), os.path.join(CLIPS[0], k))
    parts = sorted((f for f in os.listdir(d) if re.match(rf"{k}_\d{{4}}\.mp4$", f)), key=lambda f: int(f.split("_")[-1][:4])) if os.path.isdir(d) else []
    n = int(round(secs * FPS))
    if not parts:
        print("MISSING SHOT", k)
        sh("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x101214:s={WID}x{HGT}:r={FPS}:d={secs}",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", out)
        return out
    lst = os.path.join(TMP, f"list_{k}.txt")
    open(lst, "w").write("".join(f"file '{os.path.join(d, p)}'\n" for p in parts))
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf",
       f"fps={FPS},scale={WID}:{HGT}:flags=lanczos,tpad=stop_mode=clone:stop_duration=2", "-frames:v", str(n),
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "15", "-preset", "medium", "-an", out)
    return out


def picture():
    clips = [shot_clip(k, s) for k, s in SHOTS if not UNTIL or T0[k] < UNTIL]
    ec = os.path.join(TMP, "endcard.mp4")
    if not UNTIL:
        sh("ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", end_card(), "-t", str(END), "-r", str(FPS), "-vf",
           f"fade=t=in:st=0:d=0.8,fade=t=out:st={END - 1.0}:d=1.0,format=yuv420p", "-c:v", "libx264", "-crf", "15", ec)
        clips.append(ec)
    lst = os.path.join(TMP, "shots.txt")
    open(lst, "w").write("".join(f"file '{c}'\n" for c in clips))
    base = os.path.join(TMP, "picture.mp4")
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base)
    return base


def with_titles(base, dur):
    ins, fc, last = ["-i", base], [], "[0:v]"
    k = 1
    for i, (t0, d, lines, style) in enumerate(TITLES):
        if t0 >= dur:
            continue
        p = title_png(i, lines, style)
        ins += ["-loop", "1", "-t", f"{d:.2f}", "-i", p]
        fc.append(f"[{k}:v]format=rgba,fade=t=in:st=0:d=0.45:alpha=1,fade=t=out:st={d - 0.5:.2f}:d=0.5:alpha=1,"
                  f"setpts=PTS+{t0:.3f}/TB[t{k}]")
        fc.append(f"{last}[t{k}]overlay=eof_action=pass:enable='between(t,{t0:.3f},{t0 + d:.3f})'[v{k}]")
        last = f"[v{k}]"
        k += 1
    fc.append(f"{last}fade=t=in:st=0:d=1.2,format=yuv420p[vout]")
    out = os.path.join(TMP, "titled.mp4")
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[vout]", "-t", f"{dur:.3f}",
       "-c:v", "libx264", "-crf", "17" if HGT >= 1080 else "19", "-preset", "medium", "-r", str(FPS), out)
    return out


# ---------------------------------------------------------------- sound: voice + a quiet pad + room / water / machine beds
AMB = {   # per shot: (noise colour, filter chain, gain dB)
    "lobby": ("brown", "lowpass=f=500", -38), "guest": ("pink", "lowpass=f=1800,highpass=f=120", -42),
    "shower": ("white", "bandpass=f=3500:width_type=o:w=2.0,lowpass=f=7000", -37), "spa": ("pink", "bandpass=f=700:width_type=o:w=1.6,tremolo=f=0.4:d=0.4", -36),
    "riser": ("brown", "lowpass=f=200", -34), "roof": ("pink", "lowpass=f=900,highpass=f=60", -36),
    "boiler": ("brown", "lowpass=f=320,tremolo=f=6:d=0.15", -30), "studio": ("brown", "lowpass=f=300", -50),
    "kitchen": ("white", "bandpass=f=3000:width_type=o:w=2,lowpass=f=7000", -37), "laundry": ("brown", "lowpass=f=260,tremolo=f=1.1:d=0.35", -32),
}
SHOT_AMB = {"H01": "lobby", "H03": "guest", "H04": "shower", "H16b": "spa", "H05": "guest", "H05b": "riser", "H05c": "roof",
            "H06": "boiler", "H07": "studio", "H08": "guest", "H09": "studio", "H10": "roof", "H11": "guest", "H12": "roof",
            "H13": "shower", "H14": "kitchen", "H15": "laundry", "H15b": "laundry", "H16": "spa", "H17": "guest", "H18": "roof",
            "H19": "roof", "H20": "roof", "H21": "roof", "H23": "studio", "H24": "roof", "H25": "lobby", "H26": "studio"}


def soundtrack(dur):
    ins, fc, labs = [], [], []
    k = 0
    for key, t0 in sorted(VO_AT.items(), key=lambda x: x[1]):
        if t0 >= dur:
            continue
        ins += ["-i", os.path.join(VO_DIR, f"{key}.wav")]
        ms = int(t0 * 1000)
        fc.append(f"[{k}:a]aresample=48000,adelay={ms}|{ms},apad[v{k}]")
        labs.append(f"[v{k}]")
        k += 1
    fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{dur:.3f}[vo]")
    # ambience: one segment per shot, short crossfades
    amb = []
    for key, secs in SHOTS:
        t0 = T0[key]
        if t0 >= dur:
            continue
        col, flt, g = AMB[SHOT_AMB[key]]
        d_ = min(secs, dur - t0) + 0.6
        fc.append(f"anoisesrc=c={col}:r=48000:a=1:d={d_:.3f}:seed={k},{flt},volume={g}dB,afade=t=in:d=0.3,"
                  f"afade=t=out:st={d_ - 0.6:.3f}:d=0.6,adelay={int(max(0, t0 - 0.3) * 1000)}|{int(max(0, t0 - 0.3) * 1000)},apad[a{k}]")
        amb.append(f"[a{k}]")
        k += 1
    fc.append(f"{''.join(amb)}amix=inputs={len(amb)}:normalize=0:duration=longest,atrim=0:{dur:.3f}[amb]")
    # a quiet A-minor pad, slow shimmer; rises at the machine (50 s) and the close
    expr = ("0.05*sin(2*PI*110*t)+0.035*sin(2*PI*164.81*t)+0.03*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*t/17))"
            "+0.022*sin(2*PI*261.63*t)*(0.5+0.5*sin(2*PI*t/11+1))+0.018*sin(2*PI*329.63*t)*(0.5+0.5*sin(2*PI*t/13+2))"
            "+0.012*sin(2*PI*392*t)*(0.5+0.5*sin(2*PI*t/19+3))")
    env = f"(0.55+0.45*between(t,48,60)+0.35*between(t,{PIC - 6:.1f},{TOTAL:.1f}))"
    fc.append(f"aevalsrc='({expr})*{env}':s=48000:d={dur:.3f},lowpass=f=1400,aecho=0.8:0.6:70|140:0.35|0.22,"
              f"volume=-20dB,afade=t=in:d=3,afade=t=out:st={dur - 3:.3f}:d=3[pad]")
    fc.append("[vo]asplit=2[vo1][vo2]")
    fc.append("[pad][vo2]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[padd]")
    fc.append("[vo1][padd][amb]amix=inputs=3:normalize=0:weights=1 1 1,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    out = os.path.join(TMP, "mix.wav")
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", "-t", f"{dur:.3f}", out)
    return out


if __name__ == "__main__":
    dur = UNTIL or TOTAL
    base = picture()
    v = with_titles(base, dur)
    a = soundtrack(dur)
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    sh("ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
       "-shortest", "-movflags", "+faststart", OUT)
    print("CUT", OUT, round(dur, 2), "s", f"{WID}x{HGT}@{FPS}")
