"""Tier 6 Part 2 #20: study_desk — Writing desk with tapered legs, under-top drawers & ergonomic chair (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_variant(name, origin_x, width, has_hutch, wood_a, wood_b, body_hex, chair_hex, brass_mat):
    r = std.root(f"study_desk__{name}", loc=(origin_x, 0, 0))
    wood = craft.make_wood_mat(f"{name}_wood", wood_a, wood_b, rough=0.35)
    body_m = std._principled(f"{name}_body", std._srgb(body_hex), rough=0.38)
    chair_fab = craft.make_woven_mat(f"{name}_cfab", chair_hex, rough=0.86)
    dark_m = std._principled(f"{name}_dark", std._srgb("#2B2D30"), metal=0.65, rough=0.32)

    depth = 0.62
    desk_h = 0.75

    # Tapered legs
    for lx in (-width * 0.45, width * 0.45):
        for ly in (-depth * 0.40, depth * 0.40):
            craft.make_tapered_leg(f"dleg_{lx:.2f}_{ly:.2f}", 0.024, 0.014,
                                   (lx, ly, desk_h - 0.12), (lx * 1.03, ly * 1.03, 0.0), wood, r, ferrule_mat=brass_mat)

    # Drawer apron + 2 drawers
    std.rbox("apron", (width - 0.04, depth - 0.06, 0.11), (0, 0, desk_h - 0.075), bev=0.008, mat=body_m, parent=r)
    for dx in (-width * 0.24, width * 0.24):
        std.rbox(f"drawer_{dx:.2f}", (width * 0.44, 0.016, 0.085), (dx, -depth * 0.5 + 0.022, desk_h - 0.075), bev=0.004, mat=wood, parent=r)
        std.cyl(f"knob_{dx:.2f}", 0.011, 0.02, (dx, -depth * 0.5 + 0.004, desk_h - 0.075),
                rot=(math.pi / 2, 0, 0), mat=brass_mat or dark_m, parent=r)

    # Chamfered desktop
    std.rbox("desktop", (width, depth, 0.028), (0, 0, desk_h - 0.014), bev=0.010, mat=wood, parent=r)

    if has_hutch:
        std.rbox("hutch_top", (width - 0.04, 0.20, 0.022), (0, depth * 0.30, desk_h + 0.15), bev=0.006, mat=wood, parent=r)
        for sx in (-width * 0.44, 0.0, width * 0.44):
            std.rbox(f"hutch_div_{sx:.2f}", (0.022, 0.19, 0.14), (sx, depth * 0.30, desk_h + 0.07), bev=0.004, mat=body_m, parent=r)

    # Sculpted study chair tucked in front (y = -0.52)
    craft.make_lathe("chair_base", [
        (0.0, 0.0), (0.24, 0.0), (0.23, 0.018), (0.032, 0.045), (0.024, 0.40), (0.0, 0.40)
    ], segments=28, mat=dark_m, parent=r, loc=(0, -0.52, 0.0), subsurf=1)
    craft.make_pillow_cushion("chair_seat", 0.44, 0.42, 0.08, (0, -0.52, 0.44), (0, 0, 0), chair_fab, r)
    craft.make_pillow_cushion("chair_back", 0.42, 0.07, 0.34, (0, -0.70, 0.66), (0.14, 0, 0), chair_fab, r)

    return r


def main():
    std.reset()
    brass = std._principled("sd_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    roots = [
        build_variant("normal_light", -2.3, 1.18, False, "#A47A53", "#815A3A", "#EAE6DF", "#7B8791", None),
        build_variant("warm_indian_lived_in", 0.0, 1.28, True, "#7D5232", "#58371E", "#E3D9C8", "#B46D4D", brass),
        build_variant("premium_busy", 2.3, 1.38, True, "#5F3E27", "#412817", "#363A3E", "#5A7063", brass),
    ]
    stats = std.finish("study_desk", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

