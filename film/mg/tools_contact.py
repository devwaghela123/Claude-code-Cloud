"""Tile rendered stills (out/sheet/t*.png) into contact sheets, 3 per row."""
import glob, sys
from PIL import Image, ImageDraw
fs = sorted(glob.glob("out/sheet/t*.png"), key=lambda f: float(f.split("/t")[-1][:-4]))
per = int(sys.argv[1]) if len(sys.argv) > 1 else 18
W, H = 427, 240
for p in range(0, len(fs), per):
    grp = fs[p:p + per]
    rows = (len(grp) + 2) // 3
    sh = Image.new("RGB", (W * 3, H * rows), "gray")
    for i, f in enumerate(grp):
        im = Image.open(f).convert("RGB").resize((W - 4, H - 4))
        ImageDraw.Draw(im).text((6, 4), f.split("/t")[-1][:-4], fill="yellow")
        sh.paste(im, ((i % 3) * W + 2, (i // 3) * H + 2))
    sh.save(f"out/sheet_{p // per}.jpg", quality=86)
    print(f"out/sheet_{p // per}.jpg")
