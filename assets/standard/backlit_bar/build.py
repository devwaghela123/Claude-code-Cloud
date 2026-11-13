"""Tier 6 Part 4 #78: backlit_bar — Marble & Brass Bar Counter, Illuminated Bottle Shelf & Stools."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

MARBLE = std._principled("BarMarble", std._srgb("#EFECE6"), metal=0.0, rough=0.16)
NERO = std._principled("BarNero", std._srgb("#1B1E23"), metal=0.06, rough=0.18)
WALNUT = std._principled("BarWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
BRASS = std._principled("BarBrass", std._srgb("#C99E48"), metal=0.92, rough=0.18)
LEATHER = std._principled("BarLthr", std._srgb("#7D4526"), metal=0.0, rough=0.40)
BOTTLE_AMBER = std._principled("BarBtlA", std._srgb("#8B4513"), metal=0.05, rough=0.12)
BOTTLE_GRN = std._principled("BarBtlG", std._srgb("#1E4D2B"), metal=0.05, rough=0.12)
BACKLIT = std._principled("BarGlow", std._srgb("#F5D89A"), metal=0.0, rough=0.25)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    stone = NERO if mode == "premium" else MARBLE

    # Front fluted bar counter + marble overhang
    std.rbox("bar_body", (2.60, 0.68, 1.02), loc=(0, -0.45, 0.51), bev=0.015, seg=3, mat=WALNUT, parent=root)
    std.rbox("bar_top", (2.72, 0.84, 0.055), loc=(0, -0.48, 1.045), bev=0.012, seg=3, mat=stone, parent=root)
    std.rbox("foot_rail", (2.56, 0.028, 0.028), loc=(0, -0.84, 0.18), bev=0.008, seg=2, mat=BRASS, parent=root)

    # Backlit bottle display wall
    std.rbox("back_case", (2.60, 0.36, 2.35), loc=(0, 0.85, 1.175), bev=0.012, seg=3, mat=WALNUT, parent=root)
    std.rbox("glow_panel", (2.36, 0.02, 1.25), loc=(0, 0.68, 1.55), bev=0.004, seg=2, mat=BACKLIT, parent=root)
    for si, sz in enumerate((1.05, 1.45, 1.85)):
        std.rbox(f"bshelf_{si}", (2.36, 0.28, 0.025), loc=(0, 0.78, sz), bev=0.004, seg=2, mat=BRASS, parent=root)
        for bi in range(6):
            bx = -0.95 + 1.90 * bi / 5
            craft.make_lathe(f"btl_{si}_{bi}", [
                (0, 0), (0.036, 0), (0.036, 0.16), (0.014, 0.21), (0.014, 0.28), (0, 0.28)
            ], 14, BOTTLE_AMBER if (bi + si) % 2 else BOTTLE_GRN, root, loc=(bx, 0.76, sz + 0.012), subsurf=0)

    # 3 sculpted bar stools
    for i, sx in enumerate((-0.80, 0.0, 0.80)):
        std.cyl(f"st_base_{i}", 0.18, 0.025, loc=(sx, -1.08, 0.0125), mat=BRASS, parent=root)
        std.cyl(f"st_stem_{i}", 0.024, 0.70, loc=(sx, -1.08, 0.36), mat=BRASS, parent=root)
        std.rbox(f"st_seat_{i}", (0.40, 0.38, 0.07), loc=(sx, -1.08, 0.74), bev=0.028, seg=4, mat=LEATHER, parent=root)
    return root


roots = [
    build_variant("backlit_bar_normal_light", -4.6, "normal"),
    build_variant("backlit_bar_warm_indian_lived_in", 0.0, "warm"),
    build_variant("backlit_bar_premium_busy", 4.6, "premium"),
]

info = std.finish("backlit_bar", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

