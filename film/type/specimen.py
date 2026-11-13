"""Typography study for Enrich v3 (long film): three type systems shown on our own renders, info on frosted glass, not black.
   FONT_DIR=<fontshare unzip dir> python specimen.py <renders_dir> <out_dir>      (fonts: film/type/fetch_fonts.sh)"""
import os, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
FD = os.environ["FONT_DIR"]; W, H = 1280, 720
_FC = {}
def font(name, size):
    """`Name` = a static cut; `SF-Pro@Expanded Semibold` = a named instance of Apple's variable SF Pro (widths 30-150)."""
    base, _, inst = name.partition("@"); key = (name, size)
    if key in _FC: return _FC[key]
    ext = "ttf" if inst else "otf"
    p = [q for d in FD.split(":") for q in glob.glob(f"{d}/**/{base}.{ext}", recursive=True)]
    f = ImageFont.truetype(p[0], size)
    if inst: f.set_variation_by_name(inst)
    _FC[key] = f; return f
def bg(n):
    p = f"{R}/{n}.jpg"
    if os.path.exists(p): return Image.open(p).convert("RGB")
    import subprocess; raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{R}/{n.split('@')[0]}.mp4", "-vf", f"select=eq(n\\,{n.split('@')[1]})", "-frames:v", "1",
                                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), raw)
rng = np.random.default_rng(3)
def glass(im, box, tone="light", r=22):
    """Frosted glass: blur what is behind, tint it, add a 1 px lit edge, a soft shadow and fine grain. Never a black box."""
    x0, y0, x1, y1 = box; base = im.convert("RGBA")
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x1, y1 + 10), r, fill=(0, 0, 0, 70))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(18)))
    crop = base.crop(box).filter(ImageFilter.GaussianBlur(44 if tone == "light" else 30))
    a = np.asarray(crop, np.float32); tint = (np.array([255, 255, 255, 255]) if tone == "light" else np.array([18, 20, 26, 255]))
    a = a * (0.42 if tone == "light" else 0.58) + tint * (0.58 if tone == "light" else 0.42)   # tint until the worst background is safe; a[..., :3] += rng.normal(0, 2.2, a.shape[:2])[..., None]
    pane = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); m = Image.new("L", pane.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), r, fill=255)
    base.paste(pane, (x0, y0), m)
    edge = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(edge).rounded_rectangle(box, r, outline=(255, 255, 255, 90 if tone == "light" else 55), width=1)
    return Image.alpha_composite(base, edge).convert("RGB")
def txt(d, xy, s, f, fill, track=0, anchor="ls", feat=("kern", "liga")):
    """Text with real tracking (letter-spacing in 1/1000 em, like a type tool), kerning and ligatures kept on."""
    if not track: d.text(xy, s, font=f, fill=fill, anchor=anchor, features=list(feat)); return d.textlength(s, font=f, features=list(feat))
    x, y = xy; sp = f.size * track / 1000
    for ch in s: d.text((x, y), ch, font=f, fill=fill, anchor=anchor); x += d.textlength(ch, font=f) + sp
    return x - xy[0]
SYS = {
 "A_engineered": dict(title="A · Engineered calm  (recommended)", big=("ClashGrotesk-Medium", -20), mid=("GeneralSans-Medium", -5), small=("GeneralSans-Regular", 0),
                      kick=("GeneralSans-Semibold", 120), num=("ClashGrotesk-Light", -30), note="Clash Grotesk · General Sans  — engineered, Indian foundry (ITF), every glyph we need incl. ₹ °"),
 "B_editorial": dict(title="B · Editorial warmth", big=("Gambetta-LightItalic", -10), mid=("Satoshi-Medium", -5), small=("Satoshi-Regular", 0),
                     kick=("Satoshi-Bold", 120), num=("Satoshi-Light", -30), note="Gambetta italic for the feeling words · Satoshi for facts — the serif/sans contrast in your reference"),
 "C_character": dict(title="C · Character display", big=("Boska-Light", -15), mid=("CabinetGrotesk-Bold", 0), small=("Satoshi-Light", 0),
                     kick=("CabinetGrotesk-Extrabold", 140), num=("Boska-Light", -25), note="Boska (high-contrast serif, the FahKwang-like flare) · Cabinet Grotesk · Satoshi"),
  "D_apple_full": dict(title="D · Full SF family + New York (Apple's own pairing)", big=("SF-Pro@Semibold", -22), mid=("SF-Pro-Text-Medium", -5),
                      small=("SF-Pro-Text-Regular", 0), kick=("SF-Pro@Expanded Semibold", 90), num=("SF-Pro-Display-Thin", -30),
                      note="SF Pro Display / Text / Expanded (kickers) / Thin (numbers) · New York italic for the feeling words",
                      feel=("NewYorkExtraLarge-RegularItalic", -10)),
}
def board(key, S):
    """Three uses per system: a chapter title (lower-left glass), a hero number (side glass), the end lockup line."""
    out = []
    # 1. chapter title on the salon frame
    im = bg("t_salon"); im = glass(im, (64, 430, 700, 660), "dark"); d = ImageDraw.Draw(im)
    txt(d, (96, 482), "12:30 PM  ·  THE PIPES", font(S["kick"][0], 15), (255, 255, 255, ), S["kick"][1])
    txt(d, (94, 560), "Water inside.", font(S.get("feel", S["big"])[0], 64), (255, 255, 255), S.get("feel", S["big"])[1])
    txt(d, (96, 600), "The gas stays at the machine, outside.", font(S["mid"][0], 26), (232, 234, 238), S["mid"][1])
    txt(d, (96, 636), "Two blue pipes to every ceiling unit and back. Two red to every basin.", font(S["small"][0], 15), (190, 194, 202), S["small"][1])
    out.append(im)
    # 2. hero number on the tank band, light glass
    im = bg("s_tank_band"); im = glass(im, (760, 150, 1216, 560), "light"); d = ImageDraw.Draw(im)
    txt(d, (796, 200), "SATURDAY, 4 PM", font(S["kick"][0], 15), (30, 32, 38), S["kick"][1])
    txt(d, (790, 352), "570", font(S["num"][0], 170), (16, 18, 22), S["num"][1])
    txt(d, (796, 398), "litres of hot water an hour", font(S["mid"][0], 26), (30, 32, 38), S["mid"][1])
    txt(d, (796, 432), "About seventy hair washes.", font(S["mid"][0], 26), (70, 74, 82), S["mid"][1])
    txt(d, (796, 520), "5 TR model, 55 °C mixed to 40 °C, ~15 L a wash. Estimate.", font(S["small"][0], 14), (80, 84, 92), S["small"][1])
    out.append(im)
    # 3. money line on the hero frame
    im = bg("s_hero"); im = glass(im, (64, 64, 620, 300), "dark"); d = ImageDraw.Draw(im)
    txt(d, (96, 112), "PER 1,000 SQ FT", font(S["kick"][0], 15), (255, 255, 255), S["kick"][1])
    txt(d, (94, 200), "Up to ₹9,800", font(S["big"][0], 64), (255, 255, 255), S["big"][1])
    txt(d, (96, 240), "less on power, every month.", font(S["mid"][0], 26), (232, 234, 238), S["mid"][1])
    txt(d, (96, 274), "Seven models, 3 to 20 TR  ·  3-year warranty on the outdoor unit", font(S["small"][0], 15), (190, 194, 202), S["small"][1])
    out.append(im)
    for i, im in enumerate(out): im.save(f"{OUT}/{key}_{i + 1}.png")
    # the hierarchy card, like Dev's reference
    c = Image.new("RGB", (W, H), (238, 236, 230)); d = ImageDraw.Draw(c)
    txt(d, (64, 150), "Big — " + S["big"][0].split("-")[0].split("@")[0], font(S["big"][0], 92), (12, 12, 14), S["big"][1])
    txt(d, (66, 225), "Mid — " + S["mid"][0].split("-")[0], font(S["mid"][0], 44), (12, 12, 14), S["mid"][1])
    txt(d, (68, 270), "Small information — " + S["small"][0].replace("-", " "), font(S["small"][0], 18), (40, 40, 44), S["small"][1])
    txt(d, (68, 330), "KICKER — " + S["kick"][0].replace("-", " ").replace("@", " "), font(S["kick"][0], 15), (40, 40, 44), S["kick"][1])
    txt(d, (64, 520), "16° 30° 55° 7°  ₹9,800", font(S["num"][0], 110), (12, 12, 14), S["num"][1])
    txt(d, (68, 600), S["note"], font(S["small"][0], 17), (90, 90, 96), S["small"][1])
    txt(d, (68, 690), S["title"], font(S["kick"][0], 14), (60, 60, 66), 80)
    c.save(f"{OUT}/{key}_0.png")
    sheet = Image.new("RGB", (W * 2, H * 2)); [sheet.paste(im, ((i % 2) * W, (i // 2) * H)) for i, im in enumerate([c] + out)]
    sheet.save(f"{OUT}/{key}.png"); print(key)
for k, S in SYS.items():
    if len(sys.argv) < 4 or k in sys.argv[3:]: board(k, S)
