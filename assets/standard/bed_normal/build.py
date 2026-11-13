"""Tier 6 Part 2 #17: bed_normal — Queen & single bed with upholstered/slatted headboard, pillows & duvet (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_bed(name, origin_x, width, head_style, sheet_hex, duvet_hex, brass_mat):
    r = std.root(f"bed_normal__{name}", loc=(origin_x, 0, 0))
    wood = craft.make_wood_mat(f"{name}_wood", "#825838", "#5D3B22", rough=0.36)
    sheet = craft.make_woven_mat(f"{name}_sheet", sheet_hex, rough=0.88)
    duvet = craft.make_woven_mat(f"{name}_duvet", duvet_hex, rough=0.88)
    head_fab = craft.make_woven_mat(f"{name}_hfab", "#8C8881" if head_style == "upholstered" else "#6E7F72", rough=0.86)

    length = 2.08
    leg_h = 0.16

    for lx in (-width * 0.45, width * 0.45):
        for ly in (-length * 0.45, length * 0.45):
            craft.make_tapered_leg(f"leg_{lx:.2f}_{ly:.2f}", 0.028, 0.018,
                                   (lx, ly, leg_h), (lx, ly, 0.0), wood, r, ferrule_mat=brass_mat)

    # Bed frame rails
    std.rbox("frame", (width, length, 0.16), (0, 0, leg_h + 0.08), bev=0.015, mat=wood, parent=r)

    # Headboard
    if head_style == "slatted":
        for sx in (-width * 0.48, width * 0.48):
            std.rbox(f"hb_post_{sx:.2f}", (0.045, 0.055, 0.96), (sx, length * 0.48, leg_h + 0.48), bev=0.01, mat=wood, parent=r)
        std.rbox("hb_rail_top", (width, 0.045, 0.07), (0, length * 0.48, leg_h + 0.92), bev=0.01, mat=wood, parent=r)
        n_slats = 9
        for i in range(n_slats):
            sx = -width * 0.40 + i * (width * 0.80 / (n_slats - 1))
            std.rbox(f"slat_{i}", (0.045, 0.022, 0.62), (sx, length * 0.48, leg_h + 0.56), bev=0.006, mat=wood, parent=r)
    else:
        std.rbox("hb_pad", (width + 0.04, 0.10, 0.88), (0, length * 0.47, leg_h + 0.48), bev=0.035, seg=4, mat=head_fab, parent=r)

    # Mattress + folded duvet
    std.rbox("mattress", (width - 0.08, length - 0.10, 0.20), (0, -0.02, leg_h + 0.22), bev=0.04, seg=4, mat=sheet, parent=r)
    std.rbox("duvet", (width - 0.04, length * 0.64, 0.07), (0, -length * 0.16, leg_h + 0.31), bev=0.028, seg=4, mat=duvet, parent=r)
    craft.make_folded_cloth("duvet_fold", width - 0.06, 0.32, 0.030, 2, (0, 0.22, leg_h + 0.32), 0.0, duvet, r)

    # Pillows
    if width > 1.3:
        for px in (-width * 0.24, width * 0.24):
            craft.make_pillow_cushion(f"pillow_{px:.2f}", 0.58, 0.38, 0.13, (px, length * 0.30, leg_h + 0.38), (0.22, 0, 0), sheet, r)
    else:
        craft.make_pillow_cushion("pillow_0", 0.60, 0.38, 0.13, (0, length * 0.30, leg_h + 0.38), (0.22, 0, 0), sheet, r)

    return r


def main():
    std.reset()
    brass = std._principled("bn_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    roots = [
        build_bed("normal_light", -3.2, 1.62, "upholstered", "#F2EFE8", "#8FA0AD", None),
        build_bed("warm_indian_lived_in", 0.0, 1.68, "slatted", "#F3EDE2", "#C47D59", brass),
        build_bed("premium_busy", 3.2, 1.12, "tufted", "#EAE6DC", "#4F6457", brass),
    ]
    stats = std.finish("bed_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

