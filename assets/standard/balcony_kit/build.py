"""Tier 6 Part 1 #2: balcony_kit — Slab balconies with MS, toughened glass & masonry-parapet railings."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_balcony(name, origin_x, style, w, d, slab_hex, rail_hex):
    r = std.root(f"balcony_kit__{name}", loc=(origin_x, 0, 0))
    slab_m = std._principled(f"{name}_slab", std._srgb(slab_hex), rough=0.65)
    tile_m = std._principled(f"{name}_tile", std._srgb("#9B9286"), rough=0.45)
    rail_m = std._principled(f"{name}_rail", std._srgb(rail_hex), metal=0.80 if style != "masonry" else 0.0, rough=0.28)
    wood_m = craft.make_wood_mat(f"{name}_wd", "#7E5636", "#583A22", rough=0.35)
    glass_m = craft.make_glass_mat(f"{name}_gl", "#C4E2EA")

    slab_t = 0.16
    # Cantilevered RCC slab + drip edge + anti-skid tile deck
    std.rbox("slab", (w, d, slab_t), (0, 0, slab_t * 0.5), bev=0.008, mat=slab_m, parent=r)
    std.rbox("deck_tile", (w - 0.06, d - 0.06, 0.015), (0, 0.02, slab_t + 0.0075), bev=0.003, mat=tile_m, parent=r)

    rh = 1.05
    y_f = -d * 0.5 + 0.045
    x_l = -w * 0.5 + 0.045
    x_r = w * 0.5 - 0.045

    if style == "masonry":
        # Dwarf masonry parapet + stone coping + top SS rail
        ph = 0.72
        std.rbox("parapet_f", (w, 0.11, ph), (0, y_f, slab_t + ph * 0.5), bev=0.008, mat=slab_m, parent=r)
        std.rbox("parapet_L", (0.11, d - 0.11, ph), (x_l, 0.05, slab_t + ph * 0.5), bev=0.008, mat=slab_m, parent=r)
        std.rbox("parapet_R", (0.11, d - 0.11, ph), (x_r, 0.05, slab_t + ph * 0.5), bev=0.008, mat=slab_m, parent=r)
        std.rbox("coping_f", (w + 0.03, 0.15, 0.035), (0, y_f, slab_t + ph + 0.018), bev=0.006, mat=tile_m, parent=r)
        # Top SS rail above parapet
        for px in (x_l, -w * 0.18, w * 0.18, x_r):
            std.cyl(f"p_post_{px:.2f}", 0.016, 0.30, (px, y_f, slab_t + ph + 0.17), mat=rail_m, parent=r)
        std.cyl("top_rail_f", 0.022, w - 0.06, (0, y_f, slab_t + rh), rot=(0, math.pi / 2, 0), mat=rail_m, parent=r)
    elif style == "ms":
        # MS vertical balusters + horizontal top & mid rails
        n_posts = 5
        for i in range(n_posts):
            px = x_l + i * ((x_r - x_l) / (n_posts - 1))
            std.rbox(f"post_f_{i}", (0.036, 0.036, rh), (px, y_f, slab_t + rh * 0.5), bev=0.004, mat=rail_m, parent=r)
        n_bal = 17
        for i in range(n_bal):
            bx = x_l + 0.06 + i * ((w - 0.21) / (n_bal - 1))
            std.cyl(f"bal_{i}", 0.008, rh - 0.10, (bx, y_f, slab_t + rh * 0.5), mat=rail_m, parent=r)
        for py in (0.0, d * 0.5 - 0.06):
            std.rbox(f"post_L_{py:.2f}", (0.036, 0.036, rh), (x_l, py, slab_t + rh * 0.5), bev=0.004, mat=rail_m, parent=r)
            std.rbox(f"post_R_{py:.2f}", (0.036, 0.036, rh), (x_r, py, slab_t + rh * 0.5), bev=0.004, mat=rail_m, parent=r)
        std.rbox("handrail_f", (w - 0.04, 0.055, 0.035), (0, y_f, slab_t + rh), bev=0.008, mat=rail_m, parent=r)
        std.rbox("handrail_L", (0.055, d - 0.04, 0.035), (x_l, 0, slab_t + rh), bev=0.008, mat=rail_m, parent=r)
        std.rbox("handrail_R", (0.055, d - 0.04, 0.035), (x_r, 0, slab_t + rh), bev=0.008, mat=rail_m, parent=r)
    else:
        # Toughened glass balustrade with SS spigots & teak cap handrail
        for sx in (-w * 0.36, 0.0, w * 0.36):
            std.rbox(f"spigot_{sx:.2f}", (0.05, 0.05, 0.14), (sx, y_f, slab_t + 0.07), bev=0.005, mat=rail_m, parent=r)
        std.rbox("glass_f", (w - 0.08, 0.016, rh - 0.08), (0, y_f, slab_t + 0.04 + (rh - 0.08) * 0.5), bev=0.002, mat=glass_m, parent=r)
        std.rbox("glass_L", (0.016, d - 0.08, rh - 0.08), (x_l, 0, slab_t + 0.04 + (rh - 0.08) * 0.5), bev=0.002, mat=glass_m, parent=r)
        std.rbox("glass_R", (0.016, d - 0.08, rh - 0.08), (x_r, 0, slab_t + 0.04 + (rh - 0.08) * 0.5), bev=0.002, mat=glass_m, parent=r)
        std.rbox("cap_f", (w - 0.04, 0.055, 0.04), (0, y_f, slab_t + rh), bev=0.010, mat=wood_m, parent=r)
        std.rbox("cap_L", (0.055, d - 0.04, 0.04), (x_l, 0, slab_t + rh), bev=0.010, mat=wood_m, parent=r)
        std.rbox("cap_R", (0.055, d - 0.04, 0.04), (x_r, 0, slab_t + rh), bev=0.010, mat=wood_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_balcony("normal_light", -3.4, "ms", 2.40, 1.15, "#DCDAD4", "#2B2E33"),
        build_balcony("warm_indian_lived_in", 0.0, "masonry", 2.50, 1.25, "#E6DFD3", "#C5C8CC"),
        build_balcony("premium_busy", 3.5, "glass", 2.80, 1.40, "#42464B", "#C8CCD0"),
    ]
    stats = std.finish("balcony_kit", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
