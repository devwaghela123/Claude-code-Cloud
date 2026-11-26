"""Tier 6 Part 2 #25: curtains_and_blinds — Pleated full-height drapes, sheer+blackout & venetian blinds (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def make_pleated_panel(name, x_start, width, height, y_pos, mat, parent):
    g = bpy.data.objects.new(name, None)
    g.location = (x_start, y_pos, 0)
    craft.link_obj(g, parent)
    n_pleats = max(5, int(width / 0.065))
    pw = width / n_pleats
    for i in range(n_pleats):
        px = i * pw + pw * 0.5
        py = 0.025 if i % 2 == 0 else -0.025
        std.cyl(f"{name}_p_{i}", pw * 0.65, height, (px, py, height * 0.5), mat=mat, parent=g, verts=16, bev=0.004)
    return g


def build_variant(name, origin_x, mode):
    r = std.root(f"curtains_and_blinds__{name}", loc=(origin_x, 0, 0))
    rod_m = std._principled(f"{name}_rod",
                            std._srgb("#27292C" if mode == "normal" else "#C9A154"), metal=0.88, rough=0.22)
    drape_m = craft.make_woven_mat(f"{name}_drape",
                                   "#E5E0D5" if mode == "normal" else ("#C47D59" if mode == "indian" else "#4C5E53"),
                                   rough=0.90)
    sheer_m = craft.make_woven_mat(f"{name}_sheer", "#F7F5F0", rough=0.85)
    wood_slat = craft.make_wood_mat(f"{name}_slat", "#8E6542", "#6A472B", rough=0.38)

    h = 2.40
    if mode in ("normal", "indian"):
        # Curtain rod with turned finials
        std.cyl("rod", 0.014, 2.00, (0, 0, h), rot=(0, math.pi / 2, 0), mat=rod_m, parent=r)
        for sx in (-1.02, 1.02):
            std.cyl(f"finial_{sx}", 0.024, 0.05, (sx, 0, h), rot=(0, math.pi / 2, 0), mat=rod_m, parent=r)
        # Left & right pleated drape panels
        make_pleated_panel("drape_L", -0.92, 0.44, h - 0.02, -0.02, drape_m, r)
        make_pleated_panel("drape_R", 0.48, 0.44, h - 0.02, -0.02, drape_m, r)
        if mode == "indian":
            # Inner sheer curtain across center
            make_pleated_panel("sheer_C", -0.50, 1.00, h - 0.03, 0.04, sheer_m, r)
    else:
        # Timber venetian blind + outer framed drapes
        std.rbox("pelmet", (1.84, 0.14, 0.08), (0, 0, h), bev=0.008, mat=wood_slat, parent=r)
        for k in range(28):
            sz = 0.65 + k * 0.06
            std.rbox(f"slat_{k}", (1.10, 0.045, 0.006), (0, 0.02, sz), rot=(0.35, 0, 0), bev=0.002, mat=wood_slat, parent=r)
        make_pleated_panel("drape_L", -0.88, 0.36, h - 0.02, -0.03, drape_m, r)
        make_pleated_panel("drape_R", 0.52, 0.36, h - 0.02, -0.03, drape_m, r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.5, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.5, "premium"),
    ]
    stats = std.finish("curtains_and_blinds", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

