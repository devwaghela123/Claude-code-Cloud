"""Tier 6 Part 1 #11: rooftop_misc — Stair headroom/lift machine room, louvred door & tilted solar PV array."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_rooftop(name, origin_x, wall_hex, pv_hex, n_panels):
    r = std.root(f"rooftop_misc__{name}", loc=(origin_x, 0, 0))
    wall_m = std._principled(f"{name}_wall", std._srgb(wall_hex), rough=0.62)
    pv_m = std._principled(f"{name}_pv", std._srgb(pv_hex), metal=0.35, rough=0.14)
    alu_m = std._principled(f"{name}_alu", std._srgb("#C4C9CE"), metal=0.88, rough=0.24)
    door_m = std._principled(f"{name}_door", std._srgb("#4A5056"), metal=0.70, rough=0.32)

    # Terrace slab + headroom / lift machine room
    std.rbox("terrace_slab", (2.80, 1.85, 0.10), (0, 0, 0.05), bev=0.005, mat=wall_m, parent=r)
    std.rbox("headroom", (1.20, 1.20, 2.05), (-0.70, 0.15, 0.10 + 1.025), bev=0.008, mat=wall_m, parent=r)
    std.rbox("headroom_cap", (1.32, 1.32, 0.08), (-0.70, 0.15, 2.19), bev=0.008, mat=wall_m, parent=r)
    std.rbox("louvre_door", (0.72, 0.04, 1.80), (-0.70, -0.46, 1.00), bev=0.004, mat=door_m, parent=r)

    # Tilted solar PV array on galvanized struts
    for i in range(n_panels):
        px = 0.28 + i * 0.68
        std.cyl(f"strut_f_{i}", 0.018, 0.25, (px, -0.30, 0.225), mat=alu_m, parent=r)
        std.cyl(f"strut_b_{i}", 0.018, 0.50, (px, 0.30, 0.35), mat=alu_m, parent=r)
        std.rbox(f"pv_frame_{i}", (0.62, 0.96, 0.035), (px, 0.0, 0.50), rot=(0.45, 0, 0), bev=0.004, mat=alu_m, parent=r)
        std.rbox(f"pv_cell_{i}", (0.58, 0.92, 0.038), (px, 0.0, 0.502), rot=(0.45, 0, 0), bev=0.002, mat=pv_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_rooftop("normal_light", -3.5, "#DEDBD3", "#1A2B45", 1),
        build_rooftop("warm_indian_lived_in", 0.0, "#E4DCCE", "#16243B", 2),
        build_rooftop("premium_busy", 3.5, "#C8C6C0", "#101B2D", 2),
    ]
    stats = std.finish("rooftop_misc", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

