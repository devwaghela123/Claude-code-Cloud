"""Tier 6 Part 1 #1: facade_window_kit — Sliding, casement & ribbon/French window assemblies with grilles & tinted glazing."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_window(name, origin_x, style, w, h, frame_hex, glass_hex, has_grille, sill_mat):
    r = std.root(f"facade_window_kit__{name}", loc=(origin_x, 0, 0))
    frame = std._principled(f"{name}_frm", std._srgb(frame_hex), metal=0.65, rough=0.30)
    glass = craft.make_glass_mat(f"{name}_gl", glass_hex)
    steel = std._principled(f"{name}_stl", std._srgb("#C5C9CD"), metal=0.90, rough=0.20)

    ft = 0.055  # outer frame thickness
    fd = 0.090  # outer frame depth
    cz = h * 0.5 + 0.04

    # Stone/concrete sill at bottom
    std.rbox("sill", (w + 0.08, fd + 0.06, 0.04), (0, -0.015, 0.02), bev=0.006, mat=sill_mat, parent=r)

    # Outer perimeter frame
    std.rbox("frame_bot", (w, fd, ft), (0, 0, 0.04 + ft * 0.5), bev=0.005, mat=frame, parent=r)
    std.rbox("frame_top", (w, fd, ft), (0, 0, 0.04 + h - ft * 0.5), bev=0.005, mat=frame, parent=r)
    std.rbox("frame_L", (ft, fd, h - ft * 2), (-w * 0.5 + ft * 0.5, 0, cz), bev=0.005, mat=frame, parent=r)
    std.rbox("frame_R", (ft, fd, h - ft * 2), (w * 0.5 - ft * 0.5, 0, cz), bev=0.005, mat=frame, parent=r)

    inner_w = w - ft * 2
    inner_h = h - ft * 2
    n_panes = 2 if style == "sliding" else (3 if style == "ribbon" else 2)
    pw = inner_w / n_panes

    for i in range(n_panes):
        px = -inner_w * 0.5 + (i + 0.5) * pw
        y_off = (-0.012 if i % 2 == 0 else 0.012) if style == "sliding" else 0.0
        # Sash stiles & rails
        st = 0.032
        sd = 0.034
        std.rbox(f"sash_L_{i}", (st, sd, inner_h), (px - pw * 0.5 + st * 0.5, y_off, cz), bev=0.004, mat=frame, parent=r)
        std.rbox(f"sash_R_{i}", (st, sd, inner_h), (px + pw * 0.5 - st * 0.5, y_off, cz), bev=0.004, mat=frame, parent=r)
        std.rbox(f"sash_B_{i}", (pw - st * 2, sd, st), (px, y_off, 0.04 + ft + st * 0.5), bev=0.004, mat=frame, parent=r)
        std.rbox(f"sash_T_{i}", (pw - st * 2, sd, st), (px, y_off, 0.04 + h - ft - st * 0.5), bev=0.004, mat=frame, parent=r)
        # Glazing pane
        std.rbox(f"glass_{i}", (pw - st * 2, 0.010, inner_h - st * 2), (px, y_off, cz), bev=0.001, mat=glass, parent=r)
        # Latch / handle
        std.rbox(f"latch_{i}", (0.014, 0.025, 0.09), (px + pw * 0.5 - st * 0.5, y_off - 0.022, cz), bev=0.004, mat=steel, parent=r)

    if has_grille:
        # Indian MS safety grille bars (outer Y side)
        n_bars = 5
        for b in range(n_bars):
            bz = 0.04 + ft + (b + 1) * (inner_h / (n_bars + 1))
            std.cyl(f"grille_h_{b}", 0.007, inner_w, (0, -fd * 0.42, bz), rot=(0, math.pi / 2, 0), mat=frame, parent=r)
        for vx in (-inner_w * 0.25, 0.0, inner_w * 0.25):
            std.cyl(f"grille_v_{vx:.2f}", 0.007, inner_h, (vx, -fd * 0.42, cz), mat=frame, parent=r)

    return r


def main():
    std.reset()
    sill_light = std._principled("fw_sill_l", std._srgb("#D6D3CB"), rough=0.45)
    sill_dark = std._principled("fw_sill_d", std._srgb("#33363A"), rough=0.30)
    roots = [
        build_window("normal_light", -2.8, "sliding", 1.50, 1.35, "#D9DDE0", "#DDF0F5", False, sill_light),
        build_window("warm_indian_lived_in", 0.0, "casement", 1.60, 1.45, "#4E3A2E", "#CBE4EA", True, sill_light),
        build_window("premium_busy", 3.0, "ribbon", 2.40, 2.10, "#23272B", "#9EC4D0", False, sill_dark),
    ]
    stats = std.finish("facade_window_kit", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
