"""Tier 6 #52: pack_restaurant_table — Tableware, oil/vinegar cruets, napkin dispenser, candle & menu stand (3 variants)."""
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
    r = std.root(f"pack_restaurant_table__{name}", loc=(origin_x, 0, 0))

    ceramic = std._principled("rt_cer", std._srgb("#F4F1EA"), rough=0.22)
    brass = std._principled("rt_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    steel = std._principled("rt_steel", std._srgb("#D6DADE"), metal=0.92, rough=0.18)
    wood = craft.make_wood_mat("rt_wood", "#8E6542", "#6A472B", rough=0.35)
    amber = craft.make_glass_mat("rt_amber", "#A5672A")
    green_g = craft.make_glass_mat("rt_green", "#4E7852")
    linen = craft.make_woven_mat("rt_linen", "#EDE7DC" if mode == "normal" else "#C26D4A", rough=0.88)
    wax = std._principled("rt_wax", std._srgb("#F5EFE2"), rough=0.40)

    # Dinner plates + bowls (left & right settings)
    for sx in (-0.36, 0.36):
        craft.make_lathe(f"{name}_plate_{sx}", [
            (0.0, 0.0), (0.09, 0.0), (0.13, 0.018), (0.135, 0.022), (0.128, 0.022), (0.085, 0.006), (0.0, 0.006)
        ], segments=32, mat=ceramic, parent=r, loc=(sx, -0.04, 0.0), subsurf=1)
        if mode != "normal":
            craft.make_ceramic_bowl(f"{name}_bowl_{sx}", 0.068, 0.055, (sx, -0.04, 0.006), ceramic, r)
        craft.make_folded_cloth(f"{name}_napkin_{sx}", 0.09, 0.17, 0.012, 2, (sx + 0.16, -0.04, 0.0), 0.04, linen, r)
        # Water goblet
        craft.make_lathe(f"{name}_glass_{sx}", [
            (0.0, 0.0), (0.032, 0.0), (0.005, 0.01), (0.005, 0.06), (0.036, 0.10), (0.034, 0.15), (0.031, 0.15), (0.032, 0.10), (0.0, 0.07)
        ], segments=24, mat=amber if mode == "indian" else green_g, parent=r, loc=(sx - 0.11, 0.12, 0.0), subsurf=1)

    # Center condiment tray + cruets + salt/pepper
    std.rbox(f"{name}_cond_tray", (0.24, 0.14, 0.016), (0.0, 0.08, 0.008), bev=0.005, mat=wood, parent=r)
    for cx, cmat in [(-0.06, green_g), (0.01, amber)]:
        craft.make_lathe(f"{name}_cruet_{cx}", [
            (0.0, 0.0), (0.024, 0.0), (0.026, 0.11), (0.010, 0.15), (0.010, 0.18), (0.0, 0.18)
        ], segments=24, mat=cmat, parent=r, loc=(cx, 0.09, 0.016), subsurf=1)
    craft.make_lathe(f"{name}_shaker", [
        (0.0, 0.0), (0.018, 0.0), (0.020, 0.065), (0.015, 0.075), (0.0, 0.075)
    ], segments=20, mat=brass if mode != "normal" else steel, parent=r, loc=(0.07, 0.06, 0.016), subsurf=1)

    if mode in ("indian", "premium"):
        # Table menu tent + tea-light candle holder
        std.rbox(f"{name}_menu_base", (0.12, 0.04, 0.016), (0.0, -0.14, 0.008), bev=0.004, mat=wood, parent=r)
        std.rbox(f"{name}_menu_card", (0.10, 0.008, 0.16), (0.0, -0.14, 0.09), rot=(0.1, 0, 0), bev=0.002, mat=ceramic, parent=r)
        craft.make_lathe(f"{name}_candle_holder", [
            (0.0, 0.0), (0.032, 0.0), (0.036, 0.055), (0.032, 0.055), (0.028, 0.008), (0.0, 0.008)
        ], segments=24, mat=brass, parent=r, loc=(0.14, 0.02, 0.0), subsurf=1)
        std.cyl(f"{name}_candle_wax", 0.022, 0.035, (0.14, 0.02, 0.026), mat=wax, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.1, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.2, "premium"),
    ]
    stats = std.finish("pack_restaurant_table", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

