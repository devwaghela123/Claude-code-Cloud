"""Labelled contact boards of the mock-ups: board_options.jpg (shots 01-09) and board_closeups.jpg (10-17).
python3 print/stickers_v3/make_board.py      (titles are read from mockup.py so they never drift)
"""
import ast
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "mockups")
src = open(os.path.join(HERE, "mockup.py")).read()
shots = ast.literal_eval(src[src.index("SHOTS = [") + 8: src.index("]\n\ncam =") + 1].replace("FULL", "0").replace("UR", "0"))
TITLE = {s[0]: s[1] for s in shots}
FONT = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
fb = ImageFont.truetype(FONT, 26) if os.path.exists(FONT) else ImageFont.load_default()
fh = ImageFont.truetype(FONT, 40) if os.path.exists(FONT) else ImageFont.load_default()


def board(ids, name, heading, cols=3, tw=760):
    th, cap, pad = int(tw * 2 / 3), 46, 24
    rows = -(-len(ids) // cols)
    W, H = cols * tw + (cols + 1) * pad, 90 + rows * (th + cap + pad) + pad
    b = Image.new("RGB", (W, H), (24, 27, 31))
    d = ImageDraw.Draw(b)
    d.text((pad, 26), heading, font=fh, fill=(238, 241, 244))
    for i, sid in enumerate(ids):
        x, y = pad + (i % cols) * (tw + pad), 90 + (i // cols) * (th + cap + pad)
        b.paste(Image.open(os.path.join(MOCK, f"{sid}.jpg")).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 10), f"{sid}  {TITLE[sid]}", font=fb, fill=(200, 206, 212))
    b.save(os.path.join(MOCK, name), quality=90)
    print("board", name, b.size)


board([f"{i:02d}" for i in range(1, 10)], "board_options.jpg",
      "AVITOR sticker mock-ups  ·  options A / B / C  ·  6x6 in and 4x6 in at true size")
board([f"{i:02d}" for i in range(10, 18)], "board_closeups.jpg", "AVITOR sticker mock-ups  ·  close-ups")
