"""Builds clean high-resolution BEFORE vs AFTER comparison boards for all 3 New-Method Cycles renders,
with measured quantitative metrics badges and clear visual callouts.
Saves final boards into the artifact directory so they can be viewed cleanly.
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AM_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REPO = os.path.abspath(os.path.join(AM_DIR, ".."))
ARTIFACT_DIR = os.path.join(AM_DIR, "renders", "comparisons")
RENDERS = os.path.join(AM_DIR, "renders", "standalone")


def load_font(size, bold=False):
    cands = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def measure(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im, dtype=np.float32)
    luma = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    p2, p50, p98 = np.percentile(luma, [2, 50, 98])
    clipped = float(np.mean(np.max(a, axis=2) >= 254.0) * 100.0)
    crushed = float(np.mean(luma <= 2.0) * 100.0)
    rg = a[..., 0] - a[..., 1]
    yb = 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
    C = float(math.hypot(np.std(rg), np.std(yb)) + 0.3 * math.hypot(np.mean(rg), np.mean(yb)))
    return dict(p2=p2, p50=p50, p98=p98, clip=clipped, crush=crushed, C=C)


def make_board(title, subtitle, before_path, before_label, after_path, after_label,
               out_name, before_inset=None, inset_label=None):
    W_TILE, H_TILE = 1280, 720
    PAD = 28
    HEADER_H = 92
    LABEL_H = 44
    FOOTER_H = 54
    TOTAL_W = PAD * 3 + W_TILE * 2
    TOTAL_H = HEADER_H + LABEL_H + H_TILE + FOOTER_H + PAD

    canvas = Image.new("RGB", (TOTAL_W, TOTAL_H), (18, 19, 22))
    draw = ImageDraw.Draw(canvas)

    f_title = load_font(34, bold=True)
    f_sub = load_font(20, bold=False)
    f_lbl = load_font(22, bold=True)
    f_met = load_font(18, bold=False)
    f_tag = load_font(16, bold=True)

    # Header
    draw.text((PAD, 18), title, fill=(244, 242, 236), font=f_title)
    draw.text((PAD, 60), subtitle, fill=(168, 174, 184), font=f_sub)

    # Load and fit tiles cleanly to 1280x720
    im_b = Image.open(before_path).convert("RGB").resize((W_TILE, H_TILE), Image.Resampling.LANCZOS)
    im_a = Image.open(after_path).convert("RGB").resize((W_TILE, H_TILE), Image.Resampling.LANCZOS)

    # Optional inset on BEFORE tile (e.g., Enrich v4 naive flow frame)
    if before_inset and os.path.exists(before_inset):
        iw, ih = 420, 236
        ins = Image.open(before_inset).convert("RGB").resize((iw, ih), Image.Resampling.LANCZOS)
        # Subtle border around inset
        bx, by = W_TILE - iw - 18, 18
        bd = ImageDraw.Draw(im_b)
        bd.rectangle([bx - 3, by - 3, bx + iw + 3, by + ih + 3], fill=(220, 95, 70))
        im_b.paste(ins, (bx, by))
        if inset_label:
            bd.rectangle([bx, by + ih - 28, bx + iw, by + ih], fill=(20, 20, 24))
            bd.text((bx + 10, by + ih - 24), inset_label, fill=(245, 190, 170), font=f_tag)

    x_b = PAD
    x_a = PAD * 2 + W_TILE
    y_img = HEADER_H + LABEL_H

    # Panel Labels
    draw.rectangle([x_b, HEADER_H, x_b + 112, HEADER_H + 34], fill=(175, 58, 48))
    draw.text((x_b + 14, HEADER_H + 5), "BEFORE", fill=(255, 255, 255), font=f_lbl)
    draw.text((x_b + 126, HEADER_H + 6), before_label, fill=(215, 212, 206), font=f_lbl)

    draw.rectangle([x_a, HEADER_H, x_a + 102, HEADER_H + 34], fill=(42, 138, 102))
    draw.text((x_a + 14, HEADER_H + 5), "AFTER", fill=(255, 255, 255), font=f_lbl)
    draw.text((x_a + 116, HEADER_H + 6), after_label, fill=(235, 244, 238), font=f_lbl)

    canvas.paste(im_b, (x_b, y_img))
    canvas.paste(im_a, (x_a, y_img))

    # Metrics Footer
    mb = measure(before_path)
    ma = measure(after_path)
    fb_txt = (f"Luma p2/p50/p98: {mb['p2']:.0f} / {mb['p50']:.0f} / {mb['p98']:.0f}   |   "
              f"Clipped (255): {mb['clip']:.2f}%   |   Crushed (0): {mb['crush']:.2f}%   |   Colourfulness C: {mb['C']:.1f}")
    fa_txt = (f"Luma p2/p50/p98: {ma['p2']:.0f} / {ma['p50']:.0f} / {ma['p98']:.0f}   |   "
              f"Clipped (255): {ma['clip']:.2f}%   |   Crushed (0): {ma['crush']:.2f}%   |   Colourfulness C: {ma['C']:.1f}")

    y_ft = y_img + H_TILE + 16
    draw.text((x_b, y_ft), fb_txt, fill=(205, 165, 158), font=f_met)
    draw.text((x_a, y_ft), fa_txt, fill=(165, 224, 195), font=f_met)

    out_path = os.path.join(ARTIFACT_DIR, out_name)
    canvas.save(out_path, quality=94)
    print(f"SAVED BOARD: {out_path} ({canvas.size})")
    return out_path, mb, ma


if __name__ == "__main__":
    boards = [
        dict(
            title="01 / LIVING ROOM + COOL AIRFLOW  —  Before vs New Method (100% Blender Cycles)",
            subtitle="0.72 linear limewash + bevelled honed travertine + shadow-transparent slider & Portal + IES downlights + forward-scattered Coanda mist",
            before_path=os.path.join(REPO, "docs/films/img/keynote_v2/after_living.jpg"),
            before_label="Keynote v2 Living (black Z-fight floor, brown cave, zero daylight)",
            after_path=os.path.join(RENDERS, "living_final.png"),
            after_label="New Method Cycles (real cassette_4way + physical Coanda airflow)",
            out_name="compare_01_living_airflow.jpg",
            before_inset=os.path.join(REPO, "docs/films/keynote_v2_pack/screenshots/enrich_v4/30_v4insert_cas_air.jpg"),
            inset_label="Enrich v4 naive 2D blue-oval airflow",
        ),
        dict(
            title="02 / AVITOR v4 COURT + WATER FLOW  —  Before vs New Method (100% Blender Cycles)",
            subtitle="Unobstructed 1:1 STD_avitor__5tr_closed + hw_tank 500L + mep.py 4-pipe bundle (0 errors) + linear HDR pu/pk/pd AOV directional waves",
            before_path=os.path.join(REPO, "docs/films/img/keynote_v2/after_court.jpg"),
            before_label="Keynote v2 Court (slats cut logo, black wall Z-fight, bare grass)",
            after_path=os.path.join(RENDERS, "court_final.png"),
            after_label="New Method Cycles (1:1 AVITOR v4 + mep.py AOV linear flow)",
            out_name="compare_02_court_waterflow.jpg",
            before_inset=os.path.join(REPO, "docs/films/keynote_v2_pack/screenshots/enrich_v4/07_v4_pipes_out.jpg"),
            inset_label="Enrich v4: 17.7% blown-out AVITOR + flat pipes",
        ),
        dict(
            title="03 / MASTER BATHROOM + HOT SHOWER  —  Before vs New Method (100% Blender Cycles)",
            subtitle="Enclosed 4-wall spa + backlit halo mirrors + brass faucets + frameless glass + refractive IOR 1.333 water streams & backlit rising steam",
            before_path=os.path.join(REPO, "docs/films/img/keynote_v2/after_bathroom.jpg"),
            before_label="Keynote v2 Bath (sky in mirror, no faucets, dry opaque shower)",
            after_path=os.path.join(RENDERS, "bathroom_final.png"),
            after_label="New Method Cycles (running refractive hot water + rising steam)",
            out_name="compare_03_bathroom_hotwater.jpg",
            before_inset=None,
            inset_label=None,
        ),
    ]
    for b in boards:
        if os.path.exists(b["after_path"]):
            make_board(**b)
        else:
            print(f"SKIP (not yet rendered): {b['after_path']}")
