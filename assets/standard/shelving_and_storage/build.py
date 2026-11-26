"""Tier 6 Part 2 #30: shelving_and_storage — Open ladder shelf, steel+wood bookcase & credenza (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_variant(name, origin_x, width, has_cabinet, wood_a, wood_b, frame_hex, cab_hex):
    r = std.root(f"shelving_and_storage__{name}", loc=(origin_x, 0, 0))
    wood = craft.make_wood_mat(f"{name}_wood", wood_a, wood_b, rough=0.36)
    frame = std._principled(f"{name}_frm", std._srgb(frame_hex), metal=0.82, rough=0.28)
    cab_m = std._principled(f"{name}_cab", std._srgb(cab_hex), rough=0.40)

    depth = 0.36
    h = 1.86

    # Tubular steel side frames
    for sx in (-width * 0.48, width * 0.48):
        for sy in (-depth * 0.44, depth * 0.44):
            std.cyl(f"post_{sx:.2f}_{sy:.2f}", 0.012, h, (sx, sy, h * 0.5), mat=frame, parent=r)

    # 5 wood shelves
    for k, sz in enumerate([0.16, 0.58, 1.00, 1.42, 1.82]):
        std.rbox(f"shelf_{k}", (width - 0.03, depth - 0.02, 0.026), (0, 0, sz), bev=0.006, mat=wood, parent=r)

    if has_cabinet:
        # Lower closed storage cabinet between shelves 0 & 1
        std.rbox("cab_box", (width - 0.05, depth - 0.04, 0.39), (0, 0.01, 0.37), bev=0.006, mat=cab_m, parent=r)
        for dx in (-width * 0.23, width * 0.23):
            std.rbox(f"cab_door_{dx:.2f}", (width * 0.44, 0.018, 0.36), (dx, -depth * 0.5 + 0.02, 0.37), bev=0.004, mat=wood, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.2, 0.92, False, "#A47A53", "#815A3A", "#27292C", "#EAE6DF"),
        build_variant("warm_indian_lived_in", 0.0, 1.18, True, "#7D5232", "#58371E", "#232528", "#E5DCCD"),
        build_variant("premium_busy", 2.4, 1.38, True, "#5A3B24", "#3D2514", "#C9A154", "#2E3136"),
    ]
    stats = std.finish("shelving_and_storage", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

