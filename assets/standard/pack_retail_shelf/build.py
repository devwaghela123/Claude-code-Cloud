"""Tier 6 #48: pack_retail_shelf — Folded apparel, shoe boxes, bottles & folded bags (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_bottle(name, loc, r, h, mat_body, mat_cap, parent):
    g = bpy.data.objects.new(name, None); g.location = loc; craft.link_obj(g, parent)
    craft.make_lathe("bottle_body", [
        (0.0, 0.0), (r, 0.0), (r * 1.04, h * 0.65), (r * 0.42, h * 0.80), (r * 0.42, h * 0.88), (0.0, h * 0.88)
    ], segments=28, mat=mat_body, parent=g, loc=(0, 0, 0), subsurf=1)
    craft.make_lathe("bottle_cap", [
        (0.0, 0.0), (r * 0.45, 0.0), (r * 0.45, h * 0.12), (0.0, h * 0.12)
    ], segments=24, mat=mat_cap, parent=g, loc=(0, 0, h * 0.88), subsurf=1)
    return g


def build_variant(name, origin_x, mode):
    r = std.root(f"pack_retail_shelf__{name}", loc=(origin_x, 0, 0))

    linen_cream = craft.make_woven_mat("rs_cream", "#ECE6DA", rough=0.88)
    denim = craft.make_woven_mat("rs_denim", "#3B5270", rough=0.86)
    terracotta = craft.make_woven_mat("rs_terra", "#B85D43", rough=0.85)
    olive = craft.make_woven_mat("rs_olive", "#5E6B4C", rough=0.86)
    kraft = std._principled("rs_kraft", std._srgb("#C7A77F"), rough=0.72)
    white_box = std._principled("rs_wbox", std._srgb("#F2F0EB"), rough=0.45)
    dark_box = std._principled("rs_dbox", std._srgb("#25272B"), rough=0.38)
    amber_glass = craft.make_glass_mat("rs_amber", "#B86E2B")
    clear_glass = craft.make_glass_mat("rs_clear", "#EAF2F0")
    brass = std._principled("rs_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    wood = craft.make_wood_mat("rs_wood", "#8E6542", "#6A472B", rough=0.35)

    craft.make_folded_cloth(f"{name}_stack_1", 0.30, 0.24, 0.032, 4, (-0.42, 0.0, 0.0), 0.05, linen_cream, r)
    craft.make_folded_cloth(f"{name}_stack_2", 0.28, 0.23, 0.034, 3, (-0.12, 0.02, 0.0), -0.06,
                            denim if mode == "normal" else terracotta, r)
    if mode in ("indian", "premium"):
        craft.make_folded_cloth(f"{name}_stack_3", 0.26, 0.21, 0.030, 3, (-0.12, 0.02, 0.072), 0.08, olive, r)

    box_m = white_box if mode == "normal" else (kraft if mode == "indian" else dark_box)
    std.rbox(f"{name}_shoebox_1", (0.32, 0.20, 0.12), (0.20, 0.0, 0.06), bev=0.005, mat=box_m, parent=r)
    std.rbox(f"{name}_shoebox_1_lid", (0.33, 0.21, 0.03), (0.20, 0.0, 0.11), bev=0.005, mat=box_m, parent=r)
    std.rbox(f"{name}_shoebox_2", (0.30, 0.19, 0.11), (0.21, 0.0, 0.18), rot=(0, 0, 0.14), bev=0.005, mat=kraft, parent=r)

    std.rbox(f"{name}_riser", (0.36, 0.18, 0.035), (0.58, 0.0, 0.0175), bev=0.008, mat=wood, parent=r)
    build_bottle(f"{name}_btl_1", (0.48, 0.0, 0.035), 0.036, 0.16,
                 amber_glass if mode != "normal" else clear_glass, brass, r)
    build_bottle(f"{name}_btl_2", (0.58, 0.02, 0.035), 0.030, 0.13, clear_glass, dark_box, r)
    build_bottle(f"{name}_btl_3", (0.68, -0.02, 0.035), 0.034, 0.145, amber_glass, brass, r)

    if mode == "premium":
        std.rbox(f"{name}_bag", (0.24, 0.10, 0.30), (0.90, 0.0, 0.15), rot=(0, 0, -0.18), bev=0.006, mat=dark_box, parent=r)
        std.torus(f"{name}_bag_h1", 0.045, 0.004, (0.90, 0.03, 0.30), rot=(math.pi / 2, 0, -0.18), mat=brass, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.1, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.2, "premium"),
    ]
    stats = std.finish("pack_retail_shelf", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
