"""AVITOR for Hotels v4: the cut. Re-uses the v3 shot clips + the new v4 shots, cut block by block on Lily's new lines;
adds the build-up (three things -> one machine -> the logo), panels (conversion, temperatures, 40%, same-space
checklist, safe-mode alert, the seven sizes), music only in parts (build-up, spa, close) and quiet ambience.

  python3 film/hotel/v3/cut_v4.py --shots <dir of shot_<KEY>.mp4> --newbatch v4n --out <mp4>
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
VO = os.path.join(REPO, "render", "hotel_v3", "vo4")
EX = os.path.join(REPO, "render", "hotel_v3", "extras")
FONT = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
FONT_B = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
W_, H_, FPS = 1920, 1080, 60


def arg(k, d=None):
    a = sys.argv[1:]
    return a[a.index(k) + 1] if k in a else d


SHOTDIR = arg("--shots")
NEWB = [os.path.join(REPO, "render", "hotel_film", b) for b in arg("--newbatch", "v4n").split(",")]
OUT = arg("--out")
TMP = arg("--tmp", "/tmp/claude-0/-home-user/bd039af1-d125-501e-b739-6e3aa22d3e55/scratchpad/cut_v4")
os.makedirs(TMP, exist_ok=True)
D = json.load(open(os.path.join(VO, "vo.json")))["durations"]

# ---------------------------------------------------------------- the timeline: blocks of (length, [(voice, at)], segments, titles, panels, ambience)
# segment: ("H01", in, dur) from a shot, or ("CARD:<name>", 0, dur) for a full-frame card
B = [
    dict(L=11.0, vo=[("V01", 2.4)], seg=[("H01", 0, 11.0)], amb="A_lobby"),
    dict(L=15.9, vo=[("V02", 0.4)], seg=[("H03", 0, 2.6), ("H30", 2.0, 1.9), ("H31", 1.5, 1.6), ("H04", 0.0, 4.3), ("H16b", 0, 5.5)],
         amb=["A_room", None, None, "A_shower", "A_pool"]),
    dict(L=11.5, vo=[("V03", 0.3)], seg=[("H05", 0, 5.0), ("H05b", 0, 2.2), ("H05c", 0, 4.3)], amb=["A_room", None, "A_city"],
         t=[(3.0, 3.2, ["Heat pulled out of every room"], "low"), (8.6, 2.9, ["...and thrown into the air outside"], "low")]),
    dict(L=10.0, vo=[("V04", 0.0)], seg=[("H06", 0, 7.0), ("CARD:twice", 0, 3.0)],
         t=[(1.2, 4.6, ["A boiler burns fuel to make heat again"], "low")]),
    dict(L=8.6, vo=[("V05", 0.6)], seg=[("CARD:three", 0, 8.6)], panel="three1"),
    dict(L=6.6, vo=[("V06", 0.3)], seg=[("CARD:three", 0, 6.6)], panel="three2"),
    dict(L=9.0, vo=[("V07", 0.3)], seg=[("H07", 0, 6.0), ("CARD:logo", 0, 3.0)]),
    dict(L=14.6, vo=[("V08", 0.4)], seg=[("H19", 0, 5.4), ("H05c", 0.5, 3.5), ("H10", 0, 5.7)], amb="A_city",
         t=[(1.2, 6.8, ["Standard HVAC system: the heat is thrown away, outside"], "low"),
            (9.7, 4.6, ["AVITOR: the same heat -> your hot water"], "low")]),
    dict(L=14.6, vo=[("V09", 0.3)], seg=[("H08", 0, 9.0), ("H18", 0, 5.6)], amb=["A_room", "A_city"],
         t=[(0.8, 4.8, ["Chilled water to every room", "It carries the room's heat back"], "low"),
            (6.3, 4.2, ["Cooling + hot water, at the same time"], "low")]),
    dict(L=10.0, vo=[("V10", 0.3)], seg=[("H11", 0, 10.0)], amb="A_room",
         t=[(3.5, 5.6, ["Only water inside the hotel", "The gas stays sealed on the roof"], "low")]),
    dict(L=10.3, vo=[("V11", 0.2)], seg=[("H18", 4.4, 5.8), ("H04", 0, 4.5)], amb=["A_city", "A_shower"], panel="convert"),
    dict(L=10.6, vo=[("V12", 0.2)], seg=[("H12", 0, 6.0), ("H13", 0, 4.6)], amb=["A_city", "A_shower"], panel="convert2",
         t=[(0.8, 5.0, ["Night: heat banked in the tanks"], "low"), (6.8, 3.6, ["7 am: hot water already waiting"], "low")]),
    dict(L=13.3, vo=[("V13", 0.4)], seg=[("H20", 0, 9.0), ("H24", 0, 4.3)], amb="A_city", panel="temps"),
    dict(L=12.6, vo=[("V14", 0.3)], seg=[("H14", 0, 3.3), ("H15", 0, 6.5), ("H15b", 0, 2.8)], amb=[None, "A_laundry", "A_laundry"],
         t=[(0.4, 2.8, ["Kitchen: hot water for every wash"], "low"), (3.9, 7.0, ["Laundry: every sheet, every towel, washed warm"], "low")]),
    dict(L=6.0, vo=[("V15", 0.4)], seg=[("H31", 0, 6.0)], amb="A_room",
         t=[(1.0, 4.4, ["Gym: cool and fresh, all day"], "low")]),
    dict(L=8.6, vo=[("V16", 0.5)], seg=[("H30", 0, 8.6)], amb="A_hall",
         t=[(1.0, 6.6, ["Banquet hall: a full house, cool all night"], "low")]),
    dict(L=4.0, vo=[("V17", 0.8)], seg=[("H16", 0, 4.0)], amb="A_pool", t=[(1.4, 2.4, ["The spa"], "mid")]),
    dict(L=11.3, vo=[("V18", 0.4)], seg=[("H34", 0, 3.0), ("H32", 0, 5.0), ("H37", 0, 3.3)], amb=["A_room", "A_room", "A_room"],
         t=[(0.4, 2.6, ["Warm floors, under bare feet"], "low"), (3.1, 2.8, ["Hot water for every shower and treatment room"], "low"),
            (6.0, 2.2, ["Warm towels, always ready"], "low"), (8.4, 2.8, ["Summer: the same floor runs cool"], "low")]),
    dict(L=12.1, vo=[("V19", 0.2)], seg=[("H16", 0, 6.6), ("H16b", 0, 5.5)], amb="A_pool",
         t=[(1.6, 4.0, ["Standard system: + a separate heat pump for the pool"], "low"),
            (5.9, 2.4, ["AVITOR: no extra heat pump"], "low"), (8.4, 3.5, ["Room heat -> a warm pool + hot tub"], "low")]),
    dict(L=9.6, vo=[("V20", 0.3)], seg=[("H17", 0, 5.8), ("H35", 0, 3.8)], amb="A_room",
         t=[(1.0, 4.4, ["Winter: rooms up to 30 °C"], "low"), (6.4, 3.0, ["Warm floors too"], "low")]),
    dict(L=8.5, vo=[("V21", 0.5)], seg=[("H18", 0, 8.5)], amb="A_city", panel="forty"),
    dict(L=12.9, vo=[("V22", 0.3)], seg=[("H19", 0, 3.9), ("H20", 0, 9.0)], amb="A_city", panel="check",
         t=[(0.5, 3.3, ["Standard HVAC system: cools your air. That's it."], "low"), (11.0, 1.9, ["Same space."], "mid")]),
    dict(L=11.7, vo=[("V23", 0.2)], seg=[("H21", 0, 9.8), ("H10", 5.7, 1.9)], amb="A_city", panel="phone",
         t=[(3.2, 5.0, ["Safe mode · the others keep running"], "low")]),
    dict(L=5.2, vo=[("V24", 0.3)], seg=[("H26", 0, 4.4), ("H07", 6.2, 0.8)],
         t=[(0.6, 4.2, ["Standard, proven parts", "Any trained technician can work on it"], "low")]),
    dict(L=9.0, vo=[("V25", 0.4)], seg=[("H36", 0, 9.0)], panel="sizes",
         t=[(3.9, 4.6, ["Sized for your hotel by our engineers"], "low")]),
    dict(L=9.4, vo=[("V26", 0.3)], seg=[("H03", 3.6, 2.0), ("H13", 1.0, 2.0), ("H16", 2.0, 2.4), ("H18", 6.0, 1.2), ("H26", 1.0, 1.8)],
         amb=["A_room", "A_shower", "A_pool", "A_city", None]),
    dict(L=6.6, vo=[("V27", 0.5), ("V28", 2.4)], seg=[("H25", 0, 6.6)], amb="A_lobby",
         t=[(3.0, 3.4, ["3-year warranty on the outdoor unit*"], "mid"), (3.0, 3.4, ["*Terms and conditions apply."], "foot")]),
    dict(L=8.0, vo=[("V29", 0.6)], seg=[("CARD:end", 0, 8.0)]),
]
T0 = []
t = 0.0
for b in B:
    T0.append(t)
    t += b["L"]
TOTAL = t
for b in B:                                                     # sanity: segments fill the block exactly
    s = sum(x[2] for x in b["seg"])
    assert abs(s - b["L"]) < 0.02, (b, s)
    for k, at in b["vo"]:
        assert at + D[k] <= b["L"] + 0.05 or k == "V29", (k, at, D[k], b["L"])


def sh(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(a)[:400], r.stderr[-1500:])
        raise SystemExit(1)


# ---------------------------------------------------------------- graphics (PIL)
from PIL import Image, ImageDraw, ImageFilter, ImageFont   # noqa: E402


def F(sz, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, sz)


def blank():
    return Image.new("RGBA", (W_, H_), (0, 0, 0, 0))


def shadowed(im, draw_fn):
    sh_ = blank()
    draw_fn(ImageDraw.Draw(sh_), (0, 0, 0, 220))
    sh_ = sh_.filter(ImageFilter.GaussianBlur(7))
    im.alpha_composite(sh_)
    draw_fn(ImageDraw.Draw(im), None)
    return im


def save(im, name):
    p = os.path.join(TMP, name + ".png")
    im.save(p)
    return p


def title_png(name, lines, style):
    im = blank()
    f = F(64, True) if style == "mid" else (F(22) if style == "foot" else F(50))
    d = ImageDraw.Draw(im)
    lh = int(f.size * 1.3)
    if style == "mid":
        y = (H_ - lh * len(lines)) // 2
    elif style == "foot":
        y = H_ - 50
    else:
        y = H_ - 120 - lh * (len(lines) - 1)
    pos = []
    for k, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        x = (W_ - w) / 2 if style in ("mid", "foot") else 96
        pos.append((x, y + k * lh, ln))
    if style == "low":
        sh_ = blank()
        ds = ImageDraw.Draw(sh_)
        x1 = max(d.textlength(ln, font=f) for ln in lines) + 96
        ds.ellipse([-240, pos[0][1] - 100, x1 + 160, pos[-1][1] + lh + 90], fill=(0, 0, 0, 120))
        im.alpha_composite(sh_.filter(ImageFilter.GaussianBlur(60)))

    def dr(dd, col):
        for x, yy, ln in pos:
            dd.text((x, yy), ln, font=f, fill=col or (246, 245, 242, 255))
    shadowed(im, dr)
    if style == "low":
        d = ImageDraw.Draw(im)
        d.rectangle([96, pos[0][1] - 16, 124, pos[0][1] - 12], fill=(230, 40, 50, 255))
        d.rectangle([124, pos[0][1] - 16, 152, pos[0][1] - 12], fill=(30, 110, 240, 255))
    return save(im, name)


def glass_panel(im, box, r=28, alpha=150):
    sh_ = blank()
    ImageDraw.Draw(sh_).rounded_rectangle(box, r, fill=(8, 10, 14, alpha))
    im.alpha_composite(sh_)
    ImageDraw.Draw(im).rounded_rectangle(box, r, outline=(255, 255, 255, 60), width=2)


def wordmark(width, white=True):
    wm = Image.open(os.path.join(REPO, "print", "stickers_v3", "art", "wordmark_4x10.png")).convert("RGBA")
    wm = wm.crop(wm.getbbox())
    if white:
        px = wm.load()
        for yy in range(wm.height):
            for xx in range(wm.width):
                r, g, b, a = px[xx, yy]
                if a and r < 90 and g < 90 and b < 90:
                    px[xx, yy] = (245, 245, 245, a)
    return wm.resize((width, int(wm.height * width / wm.width)), Image.LANCZOS)


def card_bg():
    im = Image.new("RGBA", (W_, H_), (12, 14, 18, 255))
    g = blank()
    ImageDraw.Draw(g).ellipse([W_ * 0.2, H_ * 0.05, W_ * 0.8, H_ * 0.95], fill=(40, 46, 58, 255))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(220)))
    return im


def make_cards():
    out = {}
    out["twice"] = save(card_bg(), "card_twice")       # text comes as an overlay
    out["three"] = save(card_bg(), "card_three")
    lg = card_bg()
    wm = wordmark(760)
    lg.alpha_composite(wm, ((W_ - wm.width) // 2, (H_ - wm.height) // 2))
    out["logo"] = save(lg, "card_logo")
    ec = card_bg()
    d = ImageDraw.Draw(ec)

    def ct(txt, y, f, col=(235, 235, 232, 255)):
        w = d.textlength(txt, font=f)
        d.text(((W_ - w) / 2, y), txt, font=f, fill=col)
    ct("Weather changes. AVITOR doesn't.", 270, F(44, True))
    wm2 = wordmark(620)
    ec.alpha_composite(wm2, ((W_ - wm2.width) // 2, 380))
    y2 = 380 + wm2.height + 60
    ct("PATENT APPLIED", y2, F(20), (200, 200, 196, 255))
    ct("3-year warranty on the outdoor unit*", y2 + 56, F(28))
    ct("+91 98201 12340   |   +91 91526 13999", y2 + 116, F(26))
    ct("A701, 7th Floor, Integrated Arcade (Karma Siddhi), RB Mehta Marg, Patel Chowk, Ghatkopar (E), Mumbai 400077", y2 + 162, F(19), (180, 180, 176, 255))
    ct("*Terms and conditions apply.", H_ - 60, F(17), (150, 150, 146, 255))
    out["end"] = save(ec, "card_end")
    return out


def overlays():
    """(abs start, dur, png) overlays: titles + panels. Panels are built from several PNGs that appear one after another."""
    ov = []
    n = 0
    for bi, b in enumerate(B):
        t0 = T0[bi]
        for (ts, du, lines, st) in b.get("t", []):
            ov.append((t0 + ts, du, title_png(f"t{n:03d}", lines, st)))
            n += 1
        p = b.get("panel")
        if not p:
            continue
        if p in ("three1", "three2"):                    # the rule of three, built word by word, then "Are you getting it?"
            words = ["A cooling system", "A water heater", "An energy saver"]
            ats = [3.6, 5.0, 6.5] if p == "three1" else [0.3, 1.6, 2.9]
            for k, (wd, at) in enumerate(zip(words, ats)):
                im = blank()
                f = F(70, True)
                d = ImageDraw.Draw(im)
                w = d.textlength(wd, font=f)
                yy = 330 + k * 150
                d.text(((W_ - w) / 2, yy), wd, font=f, fill=(245, 245, 242, 255))
                col = [(30, 140, 255), (235, 70, 60), (60, 190, 120)][k]
                d.rectangle([(W_ - w) / 2, yy + 92, (W_ - w) / 2 + 80, yy + 98], fill=(*col, 255))
                ov.append((t0 + at, b["L"] - at + (0.0 if p == "three1" else 0.0), save(im, f"three_{p}_{k}")))
            if p == "three2":
                im = blank()
                d = ImageDraw.Draw(im)
                f = F(44)
                wd = "Are you getting it?"
                w = d.textlength(wd, font=f)
                d.text(((W_ - w) / 2, 820), wd, font=f, fill=(200, 205, 215, 255))
                ov.append((t0 + 5.2, b["L"] - 5.2, save(im, "three_q")))
        if p == "convert":                              # the 20 TR conversion: litres -> showers
            im = blank()
            glass_panel(im, (1060, 250, 1830, 830))
            d = ImageDraw.Draw(im)
            d.text((1110, 290), "ONE 20 TR AVITOR", font=F(26), fill=(170, 180, 195, 255))
            d.text((1110, 340), "≈ 2,000 litres", font=F(84, True), fill=(250, 250, 248, 255))
            d.text((1110, 445), "of hot water, every hour", font=F(34), fill=(230, 230, 228, 255))
            ov.append((t0 + 0.8, b["L"] - 0.8, save(im, "conv_a")))
            im2 = blank()
            d = ImageDraw.Draw(im2)
            d.text((1110, 540), "≈ 35 hot showers", font=F(56, True), fill=(255, 140, 110, 255))
            d.text((1110, 615), "every single hour", font=F(32), fill=(230, 230, 228, 255))
            for k in range(35):                          # 35 small shower drops
                cx, cy = 1115 + (k % 18) * 38, 690 + (k // 18) * 48
                d.ellipse([cx, cy, cx + 18, cy + 26], fill=(255, 140, 110, 230))
            ov.append((t0 + 6.0, b["L"] - 6.0, save(im2, "conv_b")))
            im3 = blank()
            ImageDraw.Draw(im3).text((1110, 800), "At 55 °C, ~57 L per 10-min shower. Estimate; sized by Jivo.", font=F(18), fill=(170, 170, 170, 255))
            ov.append((t0 + 6.0, b["L"] - 6.0, save(im3, "conv_c")))
        if p == "convert2":                             # a second conversion: the fuel a boiler no longer burns
            im = blank()
            glass_panel(im, (1060, 230, 1830, 690))
            d = ImageDraw.Draw(im)
            d.text((1110, 270), "THE SAME 20 TR AVITOR", font=F(26), fill=(170, 180, 195, 255))
            d.text((1110, 318), "≈ 93 kWh of heat", font=F(64, True), fill=(250, 250, 248, 255))
            d.text((1110, 405), "recovered every hour, while it cools", font=F(30), fill=(230, 230, 228, 255))
            ov.append((t0 + 0.6, 5.4, save(im, "conv2_a")))
            im2 = blank()
            d = ImageDraw.Draw(im2)
            d.text((1110, 480), "≈ 10 litres of diesel", font=F(54, True), fill=(255, 190, 90, 255))
            d.text((1110, 552), "a boiler doesn't have to burn, every hour", font=F(30), fill=(230, 230, 228, 255))
            d.text((1110, 640), "Estimate: 20 TR ≈ 70 kW of cooling ≈ 93 kW of heat; diesel boiler at 90%. Sized by Jivo.", font=F(17), fill=(170, 170, 170, 255))
            ov.append((t0 + 2.6, 3.4, save(im2, "conv2_b")))
        if p == "temps":                                # the four temperatures in one clear panel
            tiles = [("16 °C", "cool air", (90, 170, 255)), ("30 °C", "warm air", (255, 170, 90)),
                     ("55 °C", "hot water", (255, 95, 80)), ("7 °C", "chilled water", (120, 200, 255))]
            ats = [0.4, 2.85, 5.14, 7.46]
            x0, wt, gap = 210, 345, 30
            bg = blank()
            glass_panel(bg, (x0 - 40, 330, x0 + 4 * wt + 3 * gap + 40, 760))
            ov.append((t0 + 0.2, b["L"] - 0.2, save(bg, "temps_bg")))
            for k, ((big, small, col), at) in enumerate(zip(tiles, ats)):
                im = blank()
                d = ImageDraw.Draw(im)
                x = x0 + k * (wt + gap)
                d.rounded_rectangle((x, 370, x + wt, 720), 22, fill=(255, 255, 255, 18), outline=(*col, 200), width=3)
                f = F(96, True)
                w = d.textlength(big, font=f)
                d.text((x + (wt - w) / 2, 440), big, font=f, fill=(*col, 255))
                f2 = F(34)
                w2 = d.textlength(small, font=f2)
                d.text((x + (wt - w2) / 2, 590), small, font=f2, fill=(235, 235, 232, 255))
                ov.append((t0 + at, b["L"] - at, save(im, f"temps_{k}")))
            im = blank()
            d = ImageDraw.Draw(im)
            f = F(34)
            wd = "Day and night, it switches by itself"
            w = d.textlength(wd, font=f)
            d.text(((W_ - w) / 2, 790), wd, font=f, fill=(225, 230, 235, 255))
            ov.append((t0 + 10.3, b["L"] - 10.3, save(im, "temps_day")))
        if p == "forty":                                # up to 40% less power: two bars
            bg = blank()
            glass_panel(bg, (300, 300, 1620, 800))
            d = ImageDraw.Draw(bg)
            d.text((360, 340), "POWER FOR THE SAME WORK: COOLING + HOT WATER", font=F(26), fill=(170, 180, 195, 255))
            ov.append((t0 + 0.4, b["L"] - 0.4, save(bg, "forty_bg")))
            steps = 12
            for k in range(steps + 1):                   # bars grow in steps (a smooth fill)
                im = blank()
                d = ImageDraw.Draw(im)
                fr = k / steps
                d.text((360, 410), "Separate AC + water heater", font=F(32), fill=(235, 235, 232, 255))
                d.rounded_rectangle((360, 460, 360 + int(1180 * min(1, fr * 1.6)), 530), 12, fill=(150, 155, 165, 255))
                d.text((360, 580), "AVITOR", font=F(32, True), fill=(255, 255, 255, 255))
                d.rounded_rectangle((360, 630, 360 + int(708 * max(0, min(1, fr * 1.6 - 0.6))), 700), 12, fill=(40, 200, 140, 255))
                ov.append((t0 + 0.6 + k * 0.12, 0.12 if k < steps else b["L"] - 0.6 - k * 0.12, save(im, f"forty_{k:02d}")))
            im = blank()
            d = ImageDraw.Draw(im)
            d.text((1100, 610), "Up to 40% less power*", font=F(46, True), fill=(40, 220, 150, 255))
            d.text((360, 740), "*Compared with a separate AC and water heater doing the same work. Savings depend on use.", font=F(20), fill=(175, 175, 175, 255))
            ov.append((t0 + 2.4, b["L"] - 2.4, save(im, "forty_txt")))
        if p == "check":                                # same space: what each one does
            bg = blank()
            glass_panel(bg, (1130, 180, 1840, 760))
            d = ImageDraw.Draw(bg)
            d.text((1180, 215), "AVITOR, in the same space", font=F(30, True), fill=(250, 250, 248, 255))
            ov.append((t0 + 3.9, b["L"] - 3.9 - 2.0, save(bg, "check_bg")))
            rows = ["Cools your air", "Warms your air", "Heats your water", "Chills water", "Warms floors + pool"]
            for k, rtxt in enumerate(rows):
                im = blank()
                d = ImageDraw.Draw(im)
                y = 290 + k * 88
                d.ellipse((1180, y, 1226, y + 46), fill=(40, 200, 140, 255))
                d.line((1192, y + 24, 1202, y + 34, 1216, y + 14), fill=(255, 255, 255, 255), width=5)
                d.text((1250, y + 2), rtxt, font=F(36), fill=(240, 240, 238, 255))
                ov.append((t0 + 4.1 + k * 1.15, b["L"] - (4.1 + k * 1.15) - 2.0, save(im, f"check_{k}")))
        if p == "phone":                                # the alert on the GM's phone
            im = blank()
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((1390, 210, 1800, 1010), 48, fill=(14, 16, 20, 245), outline=(80, 84, 90, 255), width=6)
            d.rounded_rectangle((1420, 300, 1770, 470), 22, fill=(40, 44, 52, 255))
            d.text((1445, 318), "AVITOR · now", font=F(20), fill=(170, 175, 185, 255))
            d.text((1445, 352), "Unit 2 in safe mode", font=F(28, True), fill=(255, 190, 90, 255))
            d.text((1445, 395), "Units 1 and 3 running.", font=F(22), fill=(230, 230, 230, 255))
            d.text((1445, 427), "Our team is on it.", font=F(22), fill=(230, 230, 230, 255))
            ov.append((t0 + 8.9, b["L"] - 8.9, save(im, "phone")))
        if p == "sizes":                                # all seven models
            im = blank()
            d = ImageDraw.Draw(im)
            f = F(40, True)
            labels = ["3", "5", "8", "10", "12", "16", "20"]
            total = sum(d.textlength(l_, font=f) for l_ in labels) + 6 * 120
            x = (W_ - total) / 2
            for l_ in labels:
                d.text((x, 870), l_, font=f, fill=(245, 245, 242, 255))
                x += d.textlength(l_, font=f) + 120
            wd = "Seven models · tons of refrigeration (TR)"
            w = d.textlength(wd, font=F(28))
            d.text(((W_ - w) / 2, 935), wd, font=F(28), fill=(190, 195, 205, 255))
            ov.append((t0 + 0.6, b["L"] - 0.6, save(im, "sizes")))
    # the "You pay twice." card text, the logo line
    bi = 3
    im = blank()
    d = ImageDraw.Draw(im)
    f = F(84, True)
    wd = "You pay twice."
    w = d.textlength(wd, font=f)
    d.text(((W_ - w) / 2, 470), wd, font=f, fill=(250, 250, 248, 255))
    ov.append((T0[bi] + 7.05, 2.9, save(im, "twice_txt")))
    return ov


# ---------------------------------------------------------------- picture
def new_shot(k):
    p = os.path.join(TMP, f"new_{k}.mp4")
    if os.path.exists(p):
        return p
    for b in NEWB:
        d = os.path.join(b, k)
        if os.path.isdir(d):
            parts = sorted((f for f in os.listdir(d) if re.match(rf"{k}_\d{{4}}\.mp4$", f)), key=lambda f: int(f.split("_")[-1][:4]))
            lst = os.path.join(TMP, f"l_{k}.txt")
            open(lst, "w").write("".join(f"file '{os.path.join(d, x)}'\n" for x in parts))
            sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", p)
            return p
    raise SystemExit(f"missing shot {k}")


def src_of(k):
    for b in NEWB:                                     # new renders first (they replace older versions of a shot)
        if os.path.isdir(os.path.join(b, k)):
            return new_shot(k)
    return os.path.join(SHOTDIR, f"shot_{k}.mp4")


def picture(cards):
    segs = []
    i = 0
    for bi, b in enumerate(B):
        for (k, tin, du) in b["seg"]:
            out = os.path.join(TMP, f"seg_{i:03d}.mp4")
            n = int(round(du * FPS))
            if k.startswith("CARD:"):
                sh("ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", cards[k[5:]], "-frames:v", str(n), "-r", str(FPS), "-vf",
                   f"fade=t=in:st=0:d=0.5,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "16", out)
            else:
                sh("ffmpeg", "-v", "error", "-y", "-ss", f"{tin:.3f}", "-i", src_of(k), "-frames:v", str(n), "-vf",
                   f"fps={FPS},scale={W_}:{H_},tpad=stop_mode=clone:stop_duration=3,format=yuv420p", "-an",
                   "-c:v", "libx264", "-preset", "fast", "-crf", "16", out)
            segs.append(out)
            i += 1
    lst = os.path.join(TMP, "segs.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    base = os.path.join(TMP, "base.mp4")
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base)
    return base


def with_overlays(base, ov):
    ins, fc, last = ["-i", base], [], "[0:v]"
    k = 1
    for (t0, du, p) in ov:
        fade = 0.35 if du > 0.6 else 0.0
        ins += ["-loop", "1", "-t", f"{du:.3f}", "-i", p]
        f_ = f"fade=t=in:st=0:d={fade}:alpha=1,fade=t=out:st={max(0.0, du - fade):.3f}:d={fade}:alpha=1," if fade else ""
        fc.append(f"[{k}:v]format=rgba,{f_}setpts=PTS+{t0:.3f}/TB[o{k}]")
        fc.append(f"{last}[o{k}]overlay=eof_action=pass:enable='between(t,{t0:.3f},{t0 + du:.3f})'[v{k}]")
        last = f"[v{k}]"
        k += 1
    fc.append(f"{last}fade=t=in:st=0:d=1.0,fade=t=out:st={TOTAL - 1.2:.3f}:d=1.2,format=yuv420p[vout]")
    out = os.path.join(TMP, "titled.mp4")
    script = os.path.join(TMP, "fc.txt")
    open(script, "w").write(";".join(fc))
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", script, "-map", "[vout]", "-t", f"{TOTAL:.3f}",
       "-c:v", "libx264", "-crf", "17", "-preset", "faster", "-r", str(FPS), out)
    return out


# ---------------------------------------------------------------- sound
def soundtrack():
    ins, fc, labs = [], [], []
    k = 0
    for bi, b in enumerate(B):                             # voice
        for key, at in b["vo"]:
            ms = int((T0[bi] + at) * 1000)
            ins += ["-i", os.path.join(VO, f"{key}.wav")]
            fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad[v{k}]")
            labs.append(f"[v{k}]")
            k += 1
    fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{TOTAL:.3f}[vo]")
    gains = {}                                            # level-match the ambience files (mean -> -24 dB) before the bed gain
    for f in os.listdir(EX):
        if f.startswith("A_") and f.endswith(".wav"):
            r = subprocess.run(["ffmpeg", "-v", "info", "-i", os.path.join(EX, f), "-af", "volumedetect", "-f", "null", "-"],
                               capture_output=True, text=True).stderr
            m_ = re.search(r"mean_volume: (-?[0-9.]+) dB", r)
            gains[f[:-4]] = (-24.0 - float(m_.group(1))) if m_ else 0.0
    amb = []                                              # ambience, per segment, quiet
    for bi, b in enumerate(B):
        a = b.get("amb")
        if not a:
            continue
        lst = a if isinstance(a, list) else [a] * len(b["seg"])
        t = T0[bi]
        for (seg, name) in zip(b["seg"], lst):
            du = seg[2]
            p = os.path.join(EX, f"{name}.wav") if name else None
            if p and os.path.exists(p):
                ins += ["-stream_loop", "-1", "-i", p]
                ms = int(max(0, t - 0.25) * 1000)
                fc.append(f"[{k}:a]atrim=0:{du + 0.5:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                          f"afade=t=in:d=0.25,afade=t=out:st={du + 0.25:.3f}:d=0.25,volume={gains.get(name, 0.0) - 14.0:.1f}dB,adelay={ms}|{ms},apad[a{k}]")
                amb.append(f"[a{k}]")
                k += 1
            t += du
    fc.append(f"{''.join(amb)}amix=inputs={len(amb)}:normalize=0:duration=longest,atrim=0:{TOTAL:.3f}[amb]")
    logo_t = T0[6] + 6.0                                 # music only in parts: build-up -> logo, the spa, the close
    cues = [("M_build", logo_t + 3.5 - 46.0, 46.0, -16), ("M_spa", T0[16], min(62.0, T0[21] - T0[16]), -18), ("M_end", TOTAL - 50.0, 50.0, -16)]
    mus = []
    for name, st, du, g in cues:
        p = os.path.join(EX, f"{name}.wav")
        if not os.path.exists(p):
            continue
        ins += ["-i", p]
        ms = int(max(0, st) * 1000)
        fc.append(f"[{k}:a]atrim=0:{du:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=2.5,"
                  f"afade=t=out:st={du - 3.0:.3f}:d=3.0,volume={g}dB,adelay={ms}|{ms},apad[m{k}]")
        mus.append(f"[m{k}]")
        k += 1
    fc.append(f"{''.join(mus)}amix=inputs={len(mus)}:normalize=0:duration=longest,atrim=0:{TOTAL:.3f}[mus]")
    fc.append("[vo]asplit=2[vo1][vo2]")
    fc.append("[mus][vo2]sidechaincompress=threshold=0.04:ratio=5:attack=30:release=500[musd]")
    fc.append("[vo1][musd][amb]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    out = os.path.join(TMP, "mix.wav")
    script = os.path.join(TMP, "afc.txt")
    open(script, "w").write(";".join(fc))
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", script, "-map", "[out]", "-ar", "48000", "-t", f"{TOTAL:.3f}", out)
    return out


if __name__ == "__main__":
    print("TOTAL", round(TOTAL, 2), "s, blocks", len(B), flush=True)
    if "--check" in sys.argv:
        sys.exit(0)
    cards = make_cards()
    ov = overlays()
    a = soundtrack()
    print("sound ok", flush=True)
    base = picture(cards)
    print("picture ok", flush=True)
    v = with_overlays(base, ov)
    sh("ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
       "-shortest", "-movflags", "+faststart", OUT)
    print("CUT", OUT, round(TOTAL, 2))
