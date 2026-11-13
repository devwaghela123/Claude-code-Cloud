"""Tier 6 #51: pack_hotel_room — Luggage rack + suitcase, welcome tray, kettle, hanger & slippers (3 variants)."""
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
    r = std.root(f"pack_hotel_room__{name}", loc=(origin_x, 0, 0))

    walnut = craft.make_wood_mat("hr_walnut", "#7A5234", "#553620", rough=0.35)
    brass = std._principled("hr_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    chrome = std._principled("hr_chrome", std._srgb("#D8DCE0"), metal=0.92, rough=0.14)
    case_mat = std._principled("hr_case",
                               std._srgb("#3A4454" if mode == "normal" else ("#7C452B" if mode == "indian" else "#23252A")),
                               rough=0.36)
    leather = std._principled("hr_leather", std._srgb("#4B3222"), rough=0.45)
    ceramic = std._principled("hr_cer", std._srgb("#F2EFE8"), rough=0.22)
    slipper = craft.make_woven_mat("hr_slipper", "#EFECE4", rough=0.88)

    for sx in (-0.24, 0.24):
        std.cyl(f"{name}_rack_a_{sx}", 0.012, 0.58, (-0.38 + sx, 0.0, 0.25), rot=(0.55, 0, 0), mat=walnut, parent=r)
        std.cyl(f"{name}_rack_b_{sx}", 0.012, 0.58, (-0.38 + sx, 0.0, 0.25), rot=(-0.55, 0, 0), mat=walnut, parent=r)
    for sy in (-0.14, 0.0, 0.14):
        std.rbox(f"{name}_strap_{sy}", (0.48, 0.04, 0.008), (-0.38, sy, 0.48), bev=0.002, mat=leather, parent=r)

    std.rbox(f"{name}_suitcase", (0.50, 0.34, 0.20), (-0.38, 0.0, 0.59), bev=0.028, mat=case_mat, parent=r)
    std.rbox(f"{name}_suit_handle", (0.14, 0.025, 0.025), (-0.38, -0.18, 0.59), bev=0.008, mat=leather, parent=r)

    std.rbox(f"{name}_tray", (0.44, 0.30, 0.022), (0.28, 0.0, 0.011), bev=0.008, mat=walnut, parent=r)
    craft.make_lathe(f"{name}_kettle", [
        (0.0, 0.0), (0.068, 0.0), (0.072, 0.02), (0.062, 0.14), (0.055, 0.18), (0.0, 0.18)
    ], segments=28, mat=chrome if mode != "premium" else brass, parent=r, loc=(0.18, 0.02, 0.022), subsurf=1)
    for mx, my in [(0.34, -0.04), (0.42, 0.04)]:
        craft.make_ceramic_bowl(f"{name}_mug_{mx}", 0.036, 0.085, (mx, my, 0.022), ceramic, r)

    for i, sx in enumerate((0.68, 0.79)):
        craft.make_organic_slab(f"{name}_slipper_{i}", 0.048, 0.13, 0.022, (sx, -0.05, 0.011), slipper, r, edge_bevel=0.008)
        craft.make_pillow_cushion(f"{name}_slip_top_{i}", 0.09, 0.12, 0.035, (sx, -0.02, 0.026), (0, 0, 0), slipper, r)

    if mode in ("indian", "premium"):
        craft.make_organic_slab(f"{name}_folder", 0.11, 0.14, 0.014, (0.30, 0.05, 0.029), leather, r, edge_bevel=0.004)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.1, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.2, "premium"),
    ]
    stats = std.finish("pack_hotel_room", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
