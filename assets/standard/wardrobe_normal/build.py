"""Tier 6 Part 2 #19: wardrobe_normal — 2-door, 3-door & sliding-door wardrobe with fluted handles (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_wardrobe(name, origin_x, width, n_doors, sliding, body_hex, door_hex_a, door_hex_b, handle_mat):
    r = std.root(f"wardrobe_normal__{name}", loc=(origin_x, 0, 0))
    body_m = craft.make_wood_mat(f"{name}_body", door_hex_a, door_hex_b, rough=0.38)
    laminate = std._principled(f"{name}_lam", std._srgb(body_hex), rough=0.40)

    depth = 0.60
    leg_h = 0.10
    h = 2.08

    # Tapered plinth legs
    for lx in (-width * 0.44, width * 0.44):
        for ly in (-depth * 0.40, depth * 0.40):
            craft.make_tapered_leg(f"leg_{lx:.2f}_{ly:.2f}", 0.024, 0.016,
                                   (lx, ly, leg_h), (lx, ly, 0.0), body_m, r)

    # Carcass with bevelled crown
    std.rbox("carcass", (width, depth - 0.03, h), (0, 0.015, leg_h + h * 0.5), bev=0.008, mat=laminate, parent=r)

    door_w = (width - 0.03) / n_doors - 0.006
    for i in range(n_doors):
        dx = -(width - 0.03) * 0.5 + (i + 0.5) * ((width - 0.03) / n_doors)
        dy = -depth * 0.5 + (0.012 if (sliding and i % 2 == 1) else -0.008)
        d_mat = laminate if (i == 1 and n_doors == 3) else body_m
        std.rbox(f"door_{i}", (door_w, 0.022, h - 0.03), (dx, dy, leg_h + h * 0.5), bev=0.004, mat=d_mat, parent=r)

        # Long sculpted vertical wood/brass handle
        if sliding:
            hx = dx + (door_w * 0.40 if i == 0 else -door_w * 0.40)
            std.rbox(f"handle_{i}", (0.016, 0.014, 0.42), (hx, dy - 0.014, leg_h + 1.05), bev=0.004, mat=handle_mat, parent=r)
        else:
            side = 1 if i % 2 == 0 else -1
            hx = dx + side * (door_w * 0.42)
            std.cyl(f"handle_{i}", 0.008, 0.36, (hx, dy - 0.022, leg_h + 1.05), mat=handle_mat, parent=r)
            for hz in (-0.14, 0.14):
                std.cyl(f"standoff_{i}_{hz}", 0.006, 0.02, (hx, dy - 0.011, leg_h + 1.05 + hz),
                        rot=(math.pi / 2, 0, 0), mat=handle_mat, parent=r)

    return r


def main():
    std.reset()
    brass = std._principled("wn_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    steel = std._principled("wn_steel", std._srgb("#C8CCD0"), metal=0.90, rough=0.18)
    roots = [
        build_wardrobe("normal_light", -2.5, 1.18, 2, False, "#EAE6DF", "#A47A53", "#815A3A", steel),
        build_wardrobe("warm_indian_lived_in", 0.0, 1.68, 3, False, "#E5DCCF", "#7D5232", "#58371E", brass),
        build_wardrobe("premium_busy", 2.5, 1.82, 2, True, "#4A4E52", "#6A472B", "#4B301B", brass),
    ]
    stats = std.finish("wardrobe_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

