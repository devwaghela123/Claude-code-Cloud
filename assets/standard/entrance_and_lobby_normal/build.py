"""Tier 6 Part 1 #9: entrance_and_lobby_normal — Entrance steps, cantilevered canopy, brass letterbox bank & lobby bench."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_entrance(name, origin_x, stone_hex, metal_hex, wood_hex):
    r = std.root(f"entrance_and_lobby_normal__{name}", loc=(origin_x, 0, 0))
    stone_m = std._principled(f"{name}_st", std._srgb(stone_hex), rough=0.38)
    metal_m = std._principled(f"{name}_met", std._srgb(metal_hex), metal=0.85, rough=0.24)
    wood_m = craft.make_wood_mat(f"{name}_wd", wood_hex, "#4A311E", rough=0.35)
    glass_m = craft.make_glass_mat(f"{name}_gl", "#C4E0EA")

    # 3 granite entrance steps + back pier
    for s in range(3):
        std.rbox(f"step_{s}", (2.40, 1.35 - s * 0.30, 0.12), (0, 0.15 * s, 0.06 + s * 0.12), bev=0.006, mat=stone_m, parent=r)

    # Steel-framed glass entrance canopy with tie rods
    std.rbox("canopy_frame", (2.40, 1.25, 0.06), (0, -0.10, 2.38), bev=0.008, mat=metal_m, parent=r)
    std.rbox("canopy_glass", (2.28, 1.12, 0.018), (0, -0.10, 2.40), bev=0.002, mat=glass_m, parent=r)
    for rx in (-1.05, 1.05):
        std.rbox(f"pier_{rx:.2f}", (0.16, 0.24, 2.95), (rx, 0.45, 1.475), bev=0.006, mat=stone_m, parent=r)
        craft.make_tapered_leg(f"tie_rod_{rx:.2f}", 0.014, 0.014, (rx, -0.52, 2.40), (rx, 0.45, 2.85), metal_m, r)

    # Letterbox bank mounted on back wall between piers + slatted wooden lobby bench on deck
    std.rbox("back_screen", (1.96, 0.12, 2.15), (0, 0.48, 0.36 + 1.075), bev=0.006, mat=stone_m, parent=r)
    std.rbox("letterbox_cab", (0.52, 0.14, 0.65), (0.62, 0.36, 1.35), bev=0.006, mat=metal_m, parent=r)
    for row in range(3):
        for col in range(2):
            std.rbox(f"mbox_{row}_{col}", (0.21, 0.02, 0.16), (0.50 + col * 0.24, 0.285, 1.15 + row * 0.20),
                     bev=0.003, mat=stone_m, parent=r)

    # Slatted lobby bench
    bx = -0.35
    for lx in (bx - 0.42, bx + 0.42):
        std.rbox(f"bench_leg_{lx:.2f}", (0.04, 0.38, 0.42), (lx, 0.28, 0.36 + 0.21), bev=0.005, mat=metal_m, parent=r)
    for si in range(4):
        std.rbox(f"bench_slat_{si}", (0.98, 0.075, 0.03), (bx, 0.14 + si * 0.095, 0.36 + 0.43), bev=0.005, mat=wood_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_entrance("normal_light", -3.4, "#D6D3CB", "#2D3136", "#B68F62"),
        build_entrance("warm_indian_lived_in", 0.0, "#C9B99F", "#C89F54", "#8B5A36"),
        build_entrance("premium_busy", 3.4, "#323539", "#D4B064", "#6B4326"),
    ]
    stats = std.finish("entrance_and_lobby_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

