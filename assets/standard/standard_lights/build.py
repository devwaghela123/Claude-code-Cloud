"""Tier 6 Part 1 #14: standard_lights — LED batten, ceiling panel, recessed downlight, bulkhead & street light pole."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_lights(name, origin_x, body_hex, diff_hex):
    r = std.root(f"standard_lights__{name}", loc=(origin_x, 0, 0))
    body_m = std._principled(f"{name}_body", std._srgb(body_hex), metal=0.75, rough=0.28)
    diff_m = std._principled(f"{name}_diff", std._srgb(diff_hex), rough=0.14)

    # 1. Street light pole (4.2m scaled to 2.2m for compact kit) + curved luminaire arm
    std.cyl("pole_base", 0.09, 0.14, (-0.70, 0, 0.07), mat=body_m, parent=r)
    craft.make_tapered_leg("pole_shaft", 0.055, 0.036, (-0.70, 0, 0.14), (-0.70, 0, 2.15), body_m, r)
    craft.make_tapered_leg("pole_arm", 0.032, 0.022, (-0.70, 0, 2.08), (-0.25, 0, 2.22), body_m, r)
    std.rbox("luminaire", (0.36, 0.14, 0.055), (-0.12, 0, 2.22), bev=0.012, mat=body_m, parent=r)
    std.rbox("lum_lens", (0.28, 0.10, 0.015), (-0.12, 0, 2.19), bev=0.004, mat=diff_m, parent=r)

    # 2. LED 2x2 ceiling panel + 1200mm LED batten + circular bulkhead & downlight on plinth
    std.rbox("panel_frame", (0.60, 0.60, 0.032), (0.55, 0.15, 0.016), bev=0.005, mat=body_m, parent=r)
    std.rbox("panel_diff", (0.54, 0.54, 0.014), (0.55, 0.15, 0.030), bev=0.003, mat=diff_m, parent=r)

    std.rbox("batten_base", (1.10, 0.05, 0.024), (0.55, -0.35, 0.012), bev=0.004, mat=body_m, parent=r)
    std.rbox("batten_diff", (1.06, 0.042, 0.028), (0.55, -0.35, 0.032), bev=0.010, mat=diff_m, parent=r)

    std.cyl("downlight_rim", 0.085, 0.018, (0.05, -0.35, 0.009), mat=body_m, parent=r)
    std.cyl("downlight_diff", 0.068, 0.012, (0.05, -0.35, 0.018), mat=diff_m, parent=r)

    std.rbox("bulkhead_rim", (0.22, 0.13, 0.045), (0.05, 0.15, 0.0225), bev=0.015, mat=body_m, parent=r)
    std.rbox("bulkhead_diff", (0.18, 0.10, 0.025), (0.05, 0.15, 0.045), bev=0.010, mat=diff_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_lights("normal_light", -3.0, "#D8DCE0", "#F8FBFF"),
        build_lights("warm_indian_lived_in", 0.0, "#4A4E54", "#FFF0D6"),
        build_lights("premium_busy", 3.0, "#1E2125", "#FFEAD0"),
    ]
    stats = std.finish("standard_lights", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

