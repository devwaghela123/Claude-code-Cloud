"""Tier 6 Part 1 #6: curtain_wall_kit — Stick-system glazing modules, structural mullions & opaque spandrels."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_curtain_wall(name, origin_x, mullion_hex, glass_hex, spandrel_hex, n_bays):
    r = std.root(f"curtain_wall_kit__{name}", loc=(origin_x, 0, 0))
    mul_m = std._principled(f"{name}_mul", std._srgb(mullion_hex), metal=0.82, rough=0.25)
    gl_m = craft.make_glass_mat(f"{name}_gl", glass_hex)
    sp_m = std._principled(f"{name}_sp", std._srgb(spandrel_hex), metal=0.40, rough=0.18)

    w = n_bays * 1.15
    h = 2.60
    sp_h = 0.65

    # Vertical structural mullions
    for i in range(n_bays + 1):
        mx = -w * 0.5 + i * (w / n_bays)
        std.rbox(f"mullion_{i}", (0.06, 0.16, h), (mx, 0.02, h * 0.5), bev=0.004, mat=mul_m, parent=r)

    # Horizontal transoms (bottom, spandrel top, mid, top)
    for tz in (0.03, sp_h, sp_h + (h - sp_h) * 0.55, h - 0.03):
        std.rbox(f"transom_{tz:.2f}", (w, 0.12, 0.055), (0, 0.0, tz), bev=0.004, mat=mul_m, parent=r)

    # Spandrel panels + vision glazing bays
    bw = w / n_bays
    for i in range(n_bays):
        bx = -w * 0.5 + (i + 0.5) * bw
        std.rbox(f"spandrel_{i}", (bw - 0.06, 0.035, sp_h - 0.06), (bx, -0.02, sp_h * 0.5), bev=0.003, mat=sp_m, parent=r)
        std.rbox(f"vision_{i}", (bw - 0.06, 0.018, h - sp_h - 0.06), (bx, -0.02, sp_h + (h - sp_h) * 0.5), bev=0.002, mat=gl_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_curtain_wall("normal_light", -3.4, "#8E949A", "#CBE5EE", "#4B5660", 2),
        build_curtain_wall("warm_indian_lived_in", 0.0, "#4B3B31", "#B5D5DE", "#3A444C", 2),
        build_curtain_wall("premium_busy", 3.8, "#1F2226", "#9EC2D0", "#1E252B", 3),
    ]
    stats = std.finish("curtain_wall_kit", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

