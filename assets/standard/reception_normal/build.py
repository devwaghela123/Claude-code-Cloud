"""Tier 6 Part 2 #29: reception_normal — Curved & stepped L-reception desks with wood slat front & brass trim (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_variant(name, origin_x, width, wood_a, wood_b, stone_hex, brass_mat):
    r = std.root(f"reception_normal__{name}", loc=(origin_x, 0, 0))
    wood = craft.make_wood_mat(f"{name}_wood", wood_a, wood_b, rough=0.35)
    stone = std._principled(f"{name}_stone", std._srgb(stone_hex), rough=0.18)
    kick = std._principled(f"{name}_kick", std._srgb("#1E2024"), metal=0.6, rough=0.35)

    depth = 0.68
    # Main body + kickplate
    std.rbox("kick", (width - 0.04, depth - 0.06, 0.08), (0, 0, 0.04), bev=0.004, mat=kick, parent=r)
    std.rbox("desk_body", (width, depth - 0.04, 0.68), (0, 0.02, 0.42), bev=0.012, mat=stone, parent=r)
    # Work surface inside
    std.rbox("work_top", (width - 0.04, 0.56, 0.03), (0, 0.06, 0.76), bev=0.008, mat=wood, parent=r)
    # Raised transaction counter hood
    std.rbox("trans_riser", (width * 0.72, 0.04, 0.34), (0, -depth * 0.42, 0.92), bev=0.008, mat=stone, parent=r)
    std.rbox("trans_cap", (width * 0.74, 0.28, 0.035), (0, -depth * 0.38, 1.09), bev=0.010, mat=wood, parent=r)

    # Vertical fluted wood slats on front face
    n_slats = int(width / 0.08)
    for i in range(n_slats):
        sx = -width * 0.46 + i * (width * 0.92 / max(1, n_slats - 1))
        std.rbox(f"slat_{i}", (0.028, 0.018, 0.64), (sx, -depth * 0.5 + 0.025, 0.42), bev=0.006, mat=wood, parent=r)

    if brass_mat is not None:
        std.rbox("brass_trim", (width * 0.74, 0.014, 0.018), (0, -depth * 0.5 - 0.002, 0.76), bev=0.003, mat=brass_mat, parent=r)

    return r


def main():
    std.reset()
    brass = std._principled("rn_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    roots = [
        build_variant("normal_light", -3.4, 1.85, "#A47A53", "#815A3A", "#F0EEE9", None),
        build_variant("warm_indian_lived_in", 0.0, 2.20, "#7D5232", "#58371E", "#EAE3D6", brass),
        build_variant("premium_busy", 3.6, 2.45, "#5A3B24", "#3D2514", "#272A2E", brass),
    ]
    stats = std.finish("reception_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

