"""Tier 6 Part 2 #26: office_workstations — 2-desk, 4-desk & 6-desk linear/back-to-back workstation clusters (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_cluster(name, origin_x, n_cols, back_to_back, top_a, top_b, frame_hex, screen_hex):
    r = std.root(f"office_workstations__{name}", loc=(origin_x, 0, 0))
    top_m = craft.make_wood_mat(f"{name}_top", top_a, top_b, rough=0.35) if top_a != top_b else std._principled(f"{name}_top", std._srgb(top_a), rough=0.36)
    frame_m = std._principled(f"{name}_frm", std._srgb(frame_hex), metal=0.75, rough=0.30)
    part_m = craft.make_woven_mat(f"{name}_part", screen_hex, rough=0.88)

    desk_w = 1.20
    desk_d = 0.62
    desk_h = 0.74
    total_w = n_cols * desk_w
    rows = (-desk_d * 0.52, desk_d * 0.52) if back_to_back else (0.0,)

    # Steel goal-post legs at bay dividers
    for c in range(n_cols + 1):
        lx = -total_w * 0.5 + c * desk_w
        y_min = rows[0] - desk_d * 0.44
        y_max = rows[-1] + desk_d * 0.44
        std.rbox(f"leg_f_{c}", (0.04, 0.04, desk_h - 0.025), (lx, y_min, (desk_h - 0.025) * 0.5), bev=0.004, mat=frame_m, parent=r)
        std.rbox(f"leg_b_{c}", (0.04, 0.04, desk_h - 0.025), (lx, y_max, (desk_h - 0.025) * 0.5), bev=0.004, mat=frame_m, parent=r)
        std.rbox(f"leg_bar_{c}", (0.04, y_max - y_min, 0.04), (lx, (y_min + y_max) * 0.5, desk_h - 0.04), bev=0.004, mat=frame_m, parent=r)

    # Desktops + under-desk pedestal drawers
    for ri, ry in enumerate(rows):
        for c in range(n_cols):
            dx = -total_w * 0.5 + (c + 0.5) * desk_w
            std.rbox(f"top_{ri}_{c}", (desk_w - 0.015, desk_d, 0.025), (dx, ry, desk_h - 0.0125), bev=0.006, mat=top_m, parent=r)
            ped_x = dx + desk_w * 0.28
            std.rbox(f"ped_{ri}_{c}", (0.40, 0.48, 0.56), (ped_x, ry, 0.28), bev=0.008, mat=frame_m, parent=r)

    # Acoustic fabric privacy screen
    scr_y = 0.0 if back_to_back else desk_d * 0.48
    std.rbox("acoustic_screen", (total_w - 0.04, 0.028, 0.36), (0, scr_y, desk_h + 0.16), bev=0.010, mat=part_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_cluster("normal_light", -3.4, 2, False, "#F0ECE4", "#F0ECE4", "#2E3136", "#5D7A8C"),
        build_cluster("warm_indian_lived_in", 0.0, 2, True, "#A47A53", "#815A3A", "#27292C", "#4D7366"),
        build_cluster("premium_busy", 4.0, 3, True, "#7D5232", "#58371E", "#1E2024", "#3E5247"),
    ]
    stats = std.finish("office_workstations", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

