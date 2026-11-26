"""Tier 6 Part 4 #74: stone_vanity_brass — Floating Marble Vanity, Vessel Basins & Arched Mirror."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

CALACATTA = std._principled("SVBCalacatta", std._srgb("#EFECE6"), metal=0.0, rough=0.16)
TRAVERTINE = std._principled("SVBTrav", std._srgb("#D8CBB8"), metal=0.0, rough=0.32)
NERO = std._principled("SVBNero", std._srgb("#1E2126"), metal=0.06, rough=0.18)
WALNUT = std._principled("SVBWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
BRASS = std._principled("SVBBrass", std._srgb("#C99E48"), metal=0.92, rough=0.18)
MIRROR = std._principled("SVBMirror", std._srgb("#DCE4EC"), metal=0.98, rough=0.04)
PORCELAIN = std._principled("SVBPorc", std._srgb("#F8FAFC"), metal=0.0, rough=0.15)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    stone = NERO if mode == "premium" else (TRAVERTINE if mode == "warm" else CALACATTA)

    # Floating fluted walnut vanity + marble slab
    std.rbox("vanity_cab", (1.80, 0.52, 0.42), loc=(0, 0, 0.54), bev=0.012, seg=3, mat=WALNUT, parent=root)
    std.rbox("vanity_top", (1.84, 0.54, 0.045), loc=(0, 0, 0.775), bev=0.010, seg=3, mat=stone, parent=root)

    # Twin lathe-turned vessel basins + wall-mount brass spouts
    for bx in (-0.48, 0.48):
        craft.make_lathe(f"basin_{bx}", [
            (0.0, 0.0), (0.14, 0.0), (0.20, 0.06), (0.21, 0.13),
            (0.19, 0.135), (0.17, 0.06), (0.10, 0.025), (0.0, 0.025)
        ], 36, PORCELAIN, root, loc=(bx, -0.02, 0.80))
        craft.make_tapered_leg(f"spout_{bx}", 0.012, 0.010, (bx, 0.24, 1.02), (bx, 0.06, 0.99), BRASS, root)
        std.cyl(f"esc_{bx}", 0.032, 0.014, loc=(bx, 0.24, 1.02), rot=(math.pi / 2, 0, 0), mat=BRASS, parent=root)

        # Brass-framed circular/pill mirror above each basin
        std.cyl(f"mir_frame_{bx}", 0.36, 0.025, loc=(bx, 0.24, 1.56), rot=(math.pi / 2, 0, 0), mat=BRASS, parent=root)
        std.cyl(f"mir_glass_{bx}", 0.34, 0.028, loc=(bx, 0.236, 1.56), rot=(math.pi / 2, 0, 0), mat=MIRROR, parent=root)
    return root


roots = [
    build_variant("stone_vanity_brass_normal_light", -3.8, "normal"),
    build_variant("stone_vanity_brass_warm_indian_lived_in", 0.0, "warm"),
    build_variant("stone_vanity_brass_premium_busy", 3.8, "premium"),
]

info = std.finish("stone_vanity_brass", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

