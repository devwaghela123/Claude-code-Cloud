"""Tier 6 #49: pack_salon_station — Salon chair, mirror frame, dryer & product bottles (3 variants)."""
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
    r = std.root(f"pack_salon_station__{name}", loc=(origin_x, 0, 0))

    leather = std._principled("sal_leather",
                              std._srgb("#2B2D30" if mode == "normal" else ("#7A462B" if mode == "indian" else "#1E2024")),
                              rough=0.45)
    chrome = std._principled("sal_chrome", std._srgb("#D8DCE0"), metal=0.92, rough=0.14)
    brass = std._principled("sal_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    metal = brass if mode == "premium" else chrome
    mirror_glass = std._principled("sal_mirror", std._srgb("#E8EEF2"), metal=0.96, rough=0.04)
    wood = craft.make_wood_mat("sal_wood", "#8E6542", "#6A472B", rough=0.34)
    white_cer = std._principled("sal_wcer", std._srgb("#F2F0EA"), rough=0.25)
    amber = craft.make_glass_mat("sal_amber", "#B86E2B")

    craft.make_lathe(f"{name}_chair_base", [
        (0.0, 0.0), (0.28, 0.0), (0.27, 0.02), (0.04, 0.05), (0.032, 0.42), (0.0, 0.42)
    ], segments=32, mat=metal, parent=r, loc=(-0.28, -0.20, 0.0), subsurf=1)
    craft.make_pillow_cushion(f"{name}_seat", 0.48, 0.46, 0.11, (-0.28, -0.20, 0.47), (0, 0, 0), leather, r)
    craft.make_pillow_cushion(f"{name}_back", 0.46, 0.10, 0.36, (-0.28, -0.40, 0.68), (0.12, 0, 0), leather, r)
    for sx in (-0.25, 0.25):
        std.rbox(f"{name}_arm_{sx}", (0.045, 0.34, 0.032), (-0.28 + sx, -0.20, 0.64), bev=0.012, mat=metal, parent=r)
        std.cyl(f"{name}_arm_post_{sx}", 0.014, 0.16, (-0.28 + sx, -0.20, 0.55), mat=metal, parent=r)
    std.cyl(f"{name}_foot_bar", 0.012, 0.36, (-0.28, 0.12, 0.18), rot=(0, math.pi / 2, 0), mat=metal, parent=r)

    std.rbox(f"{name}_console", (0.76, 0.30, 0.045), (0.25, 0.28, 0.78), bev=0.012, mat=wood, parent=r)
    std.rbox(f"{name}_mirror_frame", (0.58, 0.025, 0.94), (0.25, 0.40, 1.38), bev=0.012, mat=metal, parent=r)
    std.rbox(f"{name}_mirror", (0.54, 0.012, 0.90), (0.25, 0.388, 1.38), bev=0.01, mat=mirror_glass, parent=r)

    std.cyl(f"{name}_dryer_barrel", 0.035, 0.16, (0.02, 0.25, 0.84), rot=(0, math.pi / 2, 0.3), mat=leather, parent=r)
    std.cyl(f"{name}_dryer_grip", 0.02, 0.11, (0.06, 0.25, 0.80), rot=(0.2, 0, 0), mat=metal, parent=r)

    for i, (bx, h) in enumerate([(0.32, 0.16), (0.40, 0.13), (0.48, 0.18)]):
        craft.make_lathe(f"{name}_btl_{i}", [
            (0.0, 0.0), (0.026, 0.0), (0.028, h * 0.72), (0.012, h * 0.85), (0.012, h), (0.0, h)
        ], segments=24, mat=amber if i != 1 else white_cer, parent=r, loc=(bx, 0.28, 0.802), subsurf=1)

    if mode in ("indian", "premium"):
        craft.make_folded_cloth(f"{name}_towels", 0.22, 0.16, 0.04, 3, (0.68, 0.26, 0.802), 0.1, white_cer, r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.1, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.2, "premium"),
    ]
    stats = std.finish("pack_salon_station", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
