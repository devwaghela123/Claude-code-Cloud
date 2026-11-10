"""Cut every sticker out of the family print PDFs at its trim (no bleed, no marks) as a texture: 5 px per mm."""
import os, sys, pymupdf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import stickers as ST
from families import FAMILIES
PX_MM = 5.0
OUT = os.path.join(HERE, "tex")
for S in FAMILIES:
    fn = os.path.join(HERE, "..", "out", "families", f"{S['code']}_{S['key']}.pdf")
    d = pymupdf.open(fn); od = os.path.join(OUT, S["key"]); os.makedirs(od, exist_ok=True)
    for i, st in enumerate(ST.STICKERS):
        w, h = st[2], st[3]; pt = 72 / 25.4
        clip = pymupdf.Rect(17.4 * pt, 17.4 * pt, (16.6 + w) * pt, (16.6 + h) * pt)   # 0.4 mm inside the trim: no die line in the texture
        k = PX_MM * 25.4 / 72; pix = d[i + 1].get_pixmap(clip=clip, matrix=pymupdf.Matrix(k, k), alpha=False)
        pix.pil_save(os.path.join(od, f"{st[0]}.jpg"), quality=90)
    print(S["key"], "ok")
