"""Before | after boards for the keynote v2 plan: the old keynote frame (left) and the concept frame (right) with the
new information style (rule 4b: no boxes, a soft shade at the bottom, General Sans / Clash Grotesk), plus grain (5d).
python pairs.py <frames_dir> <fonts_dir> <out_dir>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FR, FD, OUT = sys.argv[1:4]
F = lambda n, s: ImageFont.truetype(os.path.join(FD, n + ".otf"), s)
PAIRS = [  # key, old time, kicker, title, small: the words are the original keynote's, unchanged (Dev, 26 Nov)
    ("home_dusk", "0:04", "", "Every home needs two things,", "cool air and hot water."),
    ("regular", "0:14", "", "Your AC cools your room", "while its outdoor unit heats up the air outside."),
    ("hero", "0:45", "", "", ""),
    ("court", "0:58", "", "Cooling and heating,", "both at the same time."),
    ("bedroom", "1:59", "", "A chilled bedroom,", ""),
    ("living", "2:01", "", "a living room with warm floors,", ""),
    ("bathroom", "2:04", "", "a hot shower upstairs.", ""),
    ("home_night", "3:03", "", "Weather changes. AVITOR doesn't.", ""),
]
W, H = 1280, 720


def finish(im):
    a = np.asarray(im).astype(np.float32)
    rng = np.random.default_rng(1); a += rng.normal(0, 2.2, a.shape[:2])[..., None]       # light grain (5d)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def type_layer(im, kicker, title, small, big=False):
    im = im.convert("RGBA"); W_, H_ = im.size
    if title:
        sh = Image.new("L", (1, H_)); sh.putdata([int(150 * max(0, (y - H_ * 0.55) / (H_ * 0.45)) ** 1.6) for y in range(H_)])
        shade = Image.new("RGBA", im.size, (0, 0, 0, 0)); shade.putalpha(sh.resize(im.size)); im = Image.alpha_composite(im, shade)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); M = 64
    if big and title:                                    # a statement: one centred line (4b)
        f = F("ClashGrotesk-Medium", 54); w = d.textlength(title, font=f)
        d.text(((W_ - w) / 2, H_ - 150), title, font=f, fill=(255, 255, 255, 245))
    elif title:                                          # lower third, no box: kicker + thin rule + title + line
        y = H_ - 170
        if kicker:
            d.text((M, y), kicker, font=F("GeneralSans-Semibold", 17), fill=(255, 255, 255, 210), spacing=4)
            d.line([(M, y + 30), (M + 56, y + 30)], fill=(255, 255, 255, 200), width=2)
        d.text((M, y + 42), title, font=F("ClashGrotesk-Medium", 40), fill=(255, 255, 255, 250))
        if small: d.text((M, y + 96), small, font=F("GeneralSans-Regular", 22), fill=(255, 255, 255, 215))
    glow = lay.filter(ImageFilter.GaussianBlur(6)); glow.putalpha(glow.getchannel("A").point(lambda v: v * 0.35))
    sh2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh2.putalpha(glow.getchannel("A"))
    return Image.alpha_composite(Image.alpha_composite(im, sh2), lay).convert("RGB")


def label(im, text):
    d = ImageDraw.Draw(im); f = F("GeneralSans-Semibold", 22); w = d.textlength(text, font=f)
    d.rectangle([0, 0, w + 36, 44], fill=(10, 10, 12)); d.text((18, 10), text, font=f, fill=(255, 255, 255))
    return im


os.makedirs(OUT, exist_ok=True)
for k, t, kick, title, small in PAIRS:
    b = Image.open(f"{FR}/B_{k}.png").convert("RGB").resize((W, H))
    a = Image.open(f"{FR}/F_{k}.png").convert("RGB").resize((W, H))
    a = finish(type_layer(a, kick, title, small, big=(k == "home_night")))
    a.save(f"{OUT}/after_{k}.jpg", quality=90)
    board = Image.new("RGB", (W * 2 + 24, H + 0), (12, 12, 14))
    board.paste(label(b.copy(), f"BEFORE · old keynote {t}"), (0, 0)); board.paste(label(a.copy(), "AFTER · concept frame"), (W + 24, 0))
    board.save(f"{OUT}/pair_{k}.jpg", quality=88)
    print("pair", k)
