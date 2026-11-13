"""Tier 6 Part 1 #8: corridor_module — Apartment/office corridor bay with fire doors, skirting, ceiling lights & exit sign."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_corridor(name, origin_x, wall_hex, door_hex, floor_hex):
    r = std.root(f"corridor_module__{name}", loc=(origin_x, 0, 0))
    wall_m = std._principled(f"{name}_wall", std._srgb(wall_hex), rough=0.50)
    door_m = craft.make_wood_mat(f"{name}_door", door_hex, "#3C2618", rough=0.35)
    flr_m = std._principled(f"{name}_flr", std._srgb(floor_hex), rough=0.28)
    metal_m = std._principled(f"{name}_met", std._srgb("#C8CCD0"), metal=0.88, rough=0.20)
    exit_m = std._principled(f"{name}_exit", std._srgb("#2FA84F"), rough=0.20)
    em_m = std._principled(f"{name}_em", std._srgb("#FFF7E6"), rough=0.15)

    w, d, h = 2.60, 1.65, 2.55
    # Floor + skirting + back wall (single-sided cut-away view)
    std.rbox("floor", (w, d, 0.08), (0, 0, 0.04), bev=0.005, mat=flr_m, parent=r)
    std.rbox("back_wall", (w, 0.14, h), (0, d * 0.5 - 0.07, 0.08 + h * 0.5), bev=0.005, mat=wall_m, parent=r)
    std.rbox("skirting", (w, 0.025, 0.10), (0, d * 0.5 - 0.15, 0.13), bev=0.003, mat=flr_m, parent=r)

    # Twin apartment/office entry doors with frames, lever handles & number plates
    for dx in (-0.70, 0.70):
        std.rbox(f"dframe_{dx:.2f}", (0.98, 0.06, 2.12), (dx, d * 0.5 - 0.15, 0.08 + 1.06), bev=0.005, mat=metal_m, parent=r)
        std.rbox(f"dleaf_{dx:.2f}", (0.88, 0.045, 2.04), (dx, d * 0.5 - 0.16, 0.08 + 1.02), bev=0.004, mat=door_m, parent=r)
        std.rbox(f"handle_{dx:.2f}", (0.12, 0.04, 0.022), (dx + 0.32, d * 0.5 - 0.20, 1.08), bev=0.004, mat=metal_m, parent=r)
        std.rbox(f"plate_{dx:.2f}", (0.10, 0.01, 0.05), (dx, d * 0.5 - 0.19, 1.65), bev=0.003, mat=metal_m, parent=r)

    # Overhead soffit + 2 recessed downlights + illuminated EXIT sign
    std.rbox("ceiling_beam", (w, 0.55, 0.12), (0, 0.20, h + 0.02), bev=0.005, mat=wall_m, parent=r)
    for lx in (-0.75, 0.75):
        std.cyl(f"downlight_{lx:.2f}", 0.07, 0.02, (lx, 0.20, h - 0.04), mat=em_m, parent=r)
    std.rbox("exit_sign", (0.34, 0.04, 0.14), (0, 0.20, h - 0.14), bev=0.005, mat=exit_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_corridor("normal_light", -3.4, "#ECEAE4", "#9C734B", "#CFCBC3"),
        build_corridor("warm_indian_lived_in", 0.0, "#EFE6D5", "#7C4E2C", "#B8A896"),
        build_corridor("premium_busy", 3.4, "#363A3F", "#4D3423", "#2A2C2E"),
    ]
    stats = std.finish("corridor_module", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

