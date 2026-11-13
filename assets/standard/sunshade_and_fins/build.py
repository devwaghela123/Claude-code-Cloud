"""Tier 6 Part 1 #3: sunshade_and_fins — Concrete chajjas, vertical aluminium fins & wooden/metal louvre screens."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_sunshade(name, origin_x, style, w, mat_hex, accent_hex):
    r = std.root(f"sunshade_and_fins__{name}", loc=(origin_x, 0, 0))
    main_m = std._principled(f"{name}_main", std._srgb(mat_hex), metal=0.65 if style != "chajja" else 0.0, rough=0.35)
    acc_m = std._principled(f"{name}_acc", std._srgb(accent_hex), metal=0.50, rough=0.30)

    if style == "chajja":
        # Molded RCC window chajja with side brackets & drip groove
        std.rbox("hood", (w, 0.55, 0.08), (0, -0.275, 0.44), rot=(0.06, 0, 0), bev=0.010, mat=main_m, parent=r)
        std.rbox("fascia", (w, 0.04, 0.11), (0, -0.54, 0.42), bev=0.008, mat=acc_m, parent=r)
        for sx in (-w * 0.46, w * 0.46):
            std.rbox(f"cheek_{sx:.2f}", (0.07, 0.42, 0.40), (sx, -0.21, 0.22), bev=0.008, mat=main_m, parent=r)
    elif style == "fins":
        # Vertical architectural fin array with top & bottom carrier channels
        std.rbox("rail_bot", (w, 0.08, 0.05), (0, 0, 0.025), bev=0.005, mat=acc_m, parent=r)
        std.rbox("rail_top", (w, 0.08, 0.05), (0, 0, 1.55), bev=0.005, mat=acc_m, parent=r)
        n_fins = 7
        for i in range(n_fins):
            fx = -w * 0.45 + i * (w * 0.90 / (n_fins - 1))
            std.rbox(f"fin_{i}", (0.032, 0.26, 1.50), (fx, -0.08, 0.79), rot=(0, 0, 0.22), bev=0.006, mat=main_m, parent=r)
    else:
        # Horizontal louvre screen frame (timber-finish aluminium blades)
        wood_m = craft.make_wood_mat(f"{name}_wd", "#7D5434", "#553720", rough=0.38)
        std.rbox("frame_L", (0.05, 0.09, 1.56), (-w * 0.5 + 0.025, 0, 0.78), bev=0.006, mat=acc_m, parent=r)
        std.rbox("frame_R", (0.05, 0.09, 1.56), (w * 0.5 - 0.025, 0, 0.78), bev=0.006, mat=acc_m, parent=r)
        std.rbox("frame_T", (w, 0.09, 0.05), (0, 0, 1.56), bev=0.006, mat=acc_m, parent=r)
        std.rbox("frame_B", (w, 0.09, 0.05), (0, 0, 0.025), bev=0.006, mat=acc_m, parent=r)
        n_slats = 16
        for i in range(n_slats):
            sz = 0.10 + i * (1.40 / (n_slats - 1))
            std.rbox(f"louvre_{i}", (w - 0.08, 0.085, 0.018), (0, 0, sz), rot=(0.45, 0, 0), bev=0.004, mat=wood_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_sunshade("normal_light", -2.8, "chajja", 1.70, "#DFDDD7", "#B8B5AE"),
        build_sunshade("warm_indian_lived_in", 0.0, "fins", 1.80, "#8B5E3C", "#2B2E33"),
        build_sunshade("premium_busy", 2.9, "louvres", 1.80, "#23262B", "#23262B"),
    ]
    stats = std.finish("sunshade_and_fins", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

