"""Tier 6 Part 1 #10: parking_and_basement — Stilt/basement bay, hazard-striped RCC column, wheel stops & overhead MEP tray."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_parking(name, origin_x, floor_hex, line_hex, col_hex):
    r = std.root(f"parking_and_basement__{name}", loc=(origin_x, 0, 0))
    flr_m = std._principled(f"{name}_flr", std._srgb(floor_hex), rough=0.35)
    line_m = std._principled(f"{name}_ln", std._srgb(line_hex), rough=0.40)
    col_m = std._principled(f"{name}_col", std._srgb(col_hex), rough=0.65)
    yel_m = std._principled(f"{name}_yel", std._srgb("#E3B228"), rough=0.35)
    blk_m = std._principled(f"{name}_blk", std._srgb("#1E2023"), rough=0.45)
    galv_m = std._principled(f"{name}_galv", std._srgb("#B0B6BC"), metal=0.88, rough=0.28)

    # Epoxy/concrete bay slab + painted stall lines
    std.rbox("bay_slab", (2.80, 3.20, 0.06), (0, 0, 0.03), bev=0.004, mat=flr_m, parent=r)
    for lx in (-1.28, 1.28):
        std.rbox(f"line_{lx:.2f}", (0.08, 3.00, 0.008), (lx, 0, 0.064), bev=0.001, mat=line_m, parent=r)

    # Rubber/concrete wheel stopper
    std.rbox("wheel_stop", (1.65, 0.15, 0.10), (0, 1.15, 0.11), bev=0.015, mat=blk_m, parent=r)
    for sx in (-0.50, 0.0, 0.50):
        std.rbox(f"stop_stripe_{sx:.2f}", (0.22, 0.155, 0.102), (sx, 1.15, 0.11), bev=0.005, mat=yel_m, parent=r)

    # Structural RCC column with yellow/black corner guard
    std.rbox("column", (0.42, 0.42, 2.55), (-1.15, 1.30, 0.06 + 1.275), bev=0.008, mat=col_m, parent=r)
    for bi in range(4):
        m = yel_m if bi % 2 == 0 else blk_m
        std.rbox(f"guard_{bi}", (0.44, 0.44, 0.22), (-1.15, 1.30, 0.25 + bi * 0.22), bev=0.005, mat=m, parent=r)

    # Overhead MEP cable tray + chilled/fire pipe
    std.rbox("cable_tray", (2.60, 0.28, 0.05), (0, 1.10, 2.38), bev=0.004, mat=galv_m, parent=r)
    std.cyl("mep_pipe", 0.045, 2.60, (0, 0.72, 2.40), rot=(0, math.pi / 2, 0), mat=galv_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_parking("normal_light", -3.6, "#888C90", "#EAECEF", "#C4C6C8"),
        build_parking("warm_indian_lived_in", 0.0, "#757A7F", "#F2C94C", "#BEB8AC"),
        build_parking("premium_busy", 3.6, "#364440", "#E8ECEF", "#42484E"),
    ]
    stats = std.finish("parking_and_basement", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

