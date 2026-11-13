"""Tier 6 #55: pack_utility_laundry — Wicker laundry basket, detergent bottles, folded towels & iron (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_variant(name, origin_x, mode):
    r = std.root(f"pack_utility_laundry__{name}", loc=(origin_x, 0, 0))

    towel_w = craft.make_woven_mat("ul_towel_w", "#F2EFE9", rough=0.90)
    towel_s = craft.make_woven_mat("ul_towel_s", "#6D8376" if mode != "indian" else "#C27D54", rough=0.90)
    det_w = std._principled("ul_det_w", std._srgb("#EFEFEF"), rough=0.35)
    det_b = std._principled("ul_det_b", std._srgb("#3C6E9B"), rough=0.32)
    chrome = std._principled("ul_chrome", std._srgb("#D6DADE"), metal=0.92, rough=0.16)
    dark_p = std._principled("ul_darkp", std._srgb("#2E3136"), rough=0.38)
    wood = craft.make_wood_mat("ul_wood", "#8E6542", "#6A472B", rough=0.35)

    # Poly Haven CC0 woven wicker basket (x = -0.38)
    craft.import_polyhaven("wicker_basket_01.blend", "ASSET_wicker_basket_01", f"{name}_basket", (-0.38, 0.0, 0.0), 0.90, 0.2, r)

    # Folded towel stacks (x = 0.12)
    craft.make_folded_cloth(f"{name}_towels_1", 0.32, 0.24, 0.042, 3, (0.12, 0.0, 0.0), 0.03, towel_w, r)
    craft.make_folded_cloth(f"{name}_towels_2", 0.30, 0.22, 0.038, 2, (0.12, 0.0, 0.072), -0.05, towel_s, r)

    # Detergent bottles (x = 0.46)
    for i, (bx, h, mat) in enumerate([(0.44, 0.26, det_b), (0.56, 0.22, det_w)]):
        craft.make_lathe(f"{name}_det_{i}", [
            (0.0, 0.0), (0.048, 0.0), (0.052, h * 0.72), (0.020, h * 0.85), (0.022, h), (0.0, h)
        ], segments=24, mat=mat, parent=r, loc=(bx, 0.02, 0.0), subsurf=1)

    if mode in ("indian", "premium"):
        # Steam iron resting on counter/mat (x = 0.78)
        std.rbox(f"{name}_iron_sole", (0.11, 0.22, 0.014), (0.78, 0.0, 0.007), bev=0.005, mat=chrome, parent=r)
        craft.make_pillow_cushion(f"{name}_iron_body", 0.10, 0.19, 0.06, (0.78, 0.01, 0.042), (0.1, 0, 0), dark_p, r)
        std.torus(f"{name}_iron_handle", 0.055, 0.012, (0.78, 0.02, 0.095), rot=(0, math.pi / 2, 0), mat=wood if mode == "premium" else det_w, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.1, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.2, "premium"),
    ]
    stats = std.finish("pack_utility_laundry", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

