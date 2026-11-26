"""Tier 6 #54: pack_balcony_terrace — Woven bistro chair, side table, terracotta pots & lantern (3 variants)."""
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
    r = std.root(f"pack_balcony_terrace__{name}", loc=(origin_x, 0, 0))

    rattan = craft.make_woven_mat("bt_rattan", "#B88C5A" if mode != "premium" else "#5D4B3B", rough=0.82)
    iron = std._principled("bt_iron", std._srgb("#27292C"), metal=0.82, rough=0.38)
    cushion_m = craft.make_woven_mat("bt_cush", "#EFEAE0" if mode == "normal" else "#C96E4B", rough=0.88)
    brass = std._principled("bt_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    glass = craft.make_glass_mat("bt_glass", "#F2F4F0")
    ceramic = std._principled("bt_cer", std._srgb("#F0ECE4"), rough=0.25)

    # Woven outdoor lounge chair (x = -0.35)
    for lx, ly in [(-0.52, -0.18), (-0.18, -0.18), (-0.50, 0.18), (-0.20, 0.18)]:
        craft.make_tapered_leg(f"{name}_cleg_{lx}_{ly}", 0.015, 0.011, (lx, ly, 0.37), (lx, ly, 0.0), iron, r)
    for sx in (-0.49, -0.21):
        craft.make_tapered_leg(f"{name}_stile_{sx}", 0.012, 0.014, (sx, 0.23, 0.66), (sx, 0.18, 0.37), iron, r)
    craft.make_organic_slab(f"{name}_seat_base", 0.25, 0.25, 0.04, (-0.35, 0.0, 0.37), rattan, r, edge_bevel=0.012)
    craft.make_pillow_cushion(f"{name}_seat_cush", 0.44, 0.44, 0.08, (-0.35, 0.0, 0.42), (0, 0, 0), cushion_m, r)
    craft.make_pillow_cushion(f"{name}_back_rest", 0.44, 0.08, 0.34, (-0.35, 0.22, 0.60), (-0.16, 0, 0), rattan, r)

    # Round bistro side table (x = 0.28)
    craft.make_organic_slab(f"{name}_tbl_top", 0.24, 0.24, 0.025, (0.28, 0.0, 0.52), rattan, r, edge_bevel=0.008)
    craft.make_tapered_leg(f"{name}_tbl_stem", 0.02, 0.016, (0.28, 0.0, 0.50), (0.28, 0.0, 0.02), iron, r)
    craft.make_organic_slab(f"{name}_tbl_foot", 0.16, 0.16, 0.02, (0.28, 0.0, 0.01), iron, r, edge_bevel=0.006)

    # Coffee cup + glass lantern on table
    craft.make_ceramic_bowl(f"{name}_cup", 0.038, 0.065, (0.20, -0.06, 0.533), ceramic, r)
    std.rbox(f"{name}_lantern_base", (0.12, 0.12, 0.02), (0.34, 0.05, 0.543), bev=0.004, mat=brass if mode != "normal" else iron, parent=r)
    std.rbox(f"{name}_lantern_glass", (0.10, 0.10, 0.16), (0.34, 0.05, 0.633), bev=0.004, mat=glass, parent=r)
    std.rbox(f"{name}_lantern_cap", (0.12, 0.12, 0.02), (0.34, 0.05, 0.723), bev=0.004, mat=brass if mode != "normal" else iron, parent=r)

    if mode in ("indian", "premium"):
        # Poly Haven terracotta potted plant beside chair
        craft.import_polyhaven("potted_plant_02.blend", "ASSET_potted_plant_02", f"{name}_terrace_plant", (0.72, 0.06, 0.0), 0.80, 0.3, r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.1, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.2, "premium"),
    ]
    stats = std.finish("pack_balcony_terrace", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

