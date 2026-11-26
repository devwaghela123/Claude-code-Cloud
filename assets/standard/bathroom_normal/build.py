"""Tier 6 Part 2 #23: bathroom_normal — Floating vanity + vessel basin, mirror, WC & glass shower enclosure (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_variant(name, origin_x, wood_a, wood_b, stone_hex, metal_hex, has_shower):
    r = std.root(f"bathroom_normal__{name}", loc=(origin_x, 0, 0))
    wood = craft.make_wood_mat(f"{name}_wood", wood_a, wood_b, rough=0.35)
    stone = std._principled(f"{name}_stone", std._srgb(stone_hex), rough=0.22)
    porcelain = std._principled(f"{name}_porc", std._srgb("#F5F4F0"), rough=0.14)
    metal = std._principled(f"{name}_met", std._srgb(metal_hex), metal=0.90, rough=0.18)
    glass = craft.make_glass_mat(f"{name}_glass", "#E6F0F2")
    mirror_m = std._principled(f"{name}_mir", std._srgb("#E8EEF2"), metal=0.96, rough=0.04)

    # Floating vanity + stone top + ceramic vessel basin (x = -0.45)
    std.rbox("vanity_cab", (0.82, 0.46, 0.42), (-0.45, 0.14, 0.56), bev=0.010, mat=wood, parent=r)
    std.rbox("vanity_top", (0.85, 0.48, 0.03), (-0.45, 0.14, 0.785), bev=0.008, mat=stone, parent=r)
    craft.make_lathe("vessel_basin", [
        (0.0, 0.0), (0.14, 0.0), (0.19, 0.06), (0.20, 0.12), (0.185, 0.12), (0.175, 0.06), (0.0, 0.025)
    ], segments=32, mat=porcelain, parent=r, loc=(-0.45, 0.12, 0.80), subsurf=1)
    std.cyl("faucet_post", 0.013, 0.18, (-0.45, 0.32, 0.89), mat=metal, parent=r)
    std.torus("faucet_arc", 0.055, 0.009, (-0.45, 0.265, 0.98), rot=(0, math.pi / 2, 0), mat=metal, parent=r)

    # Framed wall mirror above vanity
    std.rbox("mirror_frame", (0.74, 0.024, 0.92), (-0.45, 0.36, 1.54), bev=0.010, mat=metal, parent=r)
    std.rbox("mirror_glass", (0.70, 0.010, 0.88), (-0.45, 0.348, 1.54), bev=0.004, mat=mirror_m, parent=r)

    # Sculpted 1-piece WC (x = 0.32)
    craft.make_lathe("wc_pedestal", [
        (0.0, 0.0), (0.14, 0.0), (0.13, 0.16), (0.19, 0.36), (0.195, 0.40), (0.0, 0.40)
    ], segments=32, mat=porcelain, parent=r, loc=(0.32, 0.06, 0.0), subsurf=1)
    std.rbox("wc_seat", (0.36, 0.44, 0.032), (0.32, 0.04, 0.415), bev=0.014, mat=porcelain, parent=r)
    std.rbox("wc_tank", (0.36, 0.16, 0.38), (0.32, 0.26, 0.58), bev=0.022, mat=porcelain, parent=r)

    if has_shower:
        # Frameless glass shower screen + rain shower arm (x = 0.96)
        std.rbox("shower_glass", (0.012, 0.85, 2.00), (0.74, 0.0, 1.00), bev=0.003, mat=glass, parent=r)
        std.cyl("shower_arm", 0.012, 0.38, (1.12, 0.22, 2.04), rot=(math.pi / 2, 0, 0), mat=metal, parent=r)
        std.cyl("rain_head", 0.12, 0.016, (1.12, 0.04, 2.02), mat=metal, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.5, "#A47A53", "#815A3A", "#F0EEE9", "#D2D6DA", False),
        build_variant("warm_indian_lived_in", 0.0, "#7D5232", "#58371E", "#EAE4D8", "#C9A154", True),
        build_variant("premium_busy", 2.7, "#523622", "#382314", "#2B2D30", "#C9A154", True),
    ]
    stats = std.finish("bathroom_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

