"""Tier 6 Part 4 #73: freestanding_bathtub — Sculpted Egg Soaking Tub + Brass Filler & Caddy."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

STONE_WHT = std._principled("TubWhite", std._srgb("#F2EFE9"), metal=0.0, rough=0.22)
STONE_DARK = std._principled("TubDark", std._srgb("#23272D"), metal=0.05, rough=0.24)
TRAVERTINE = std._principled("TubTrav", std._srgb("#D8CBB8"), metal=0.0, rough=0.34)
BRASS = std._principled("TubBrass", std._srgb("#C99E48"), metal=0.92, rough=0.18)
CHROME = std._principled("TubChrome", std._srgb("#D0D7DE"), metal=0.92, rough=0.16)
TEAK = std._principled("TubTeak", std._srgb("#7A4B2A"), metal=0.0, rough=0.40)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    tub_m = STONE_DARK if mode == "premium" else (TRAVERTINE if mode == "warm" else STONE_WHT)
    met_m = Chrome = CHROME if mode == "normal" else BRASS

    # Sculpted oval egg-profile soaking tub via lathe stretched along X
    tub = craft.make_lathe("tub_shell", [
        (0.0, 0.0), (0.36, 0.0), (0.42, 0.14), (0.46, 0.42),
        (0.47, 0.56), (0.44, 0.58), (0.41, 0.56), (0.39, 0.36),
        (0.32, 0.10), (0.0, 0.08),
    ], segments=48, mat=tub_m, parent=root, loc=(0, 0, 0), subsurf=1)
    tub.scale = (1.85, 1.0, 1.0)

    # Floor-mounted freestanding brass/chrome tub filler
    craft.make_lathe("filler_base", [(0, 0), (0.08, 0), (0.06, 0.04), (0.025, 0.06), (0, 0.06)], 28, met_m, root, loc=(-0.78, 0.46, 0))
    craft.make_tapered_leg("filler_post", 0.020, 0.018, (-0.78, 0.46, 0.04), (-0.78, 0.46, 0.88), met_m, root)
    craft.make_tapered_leg("filler_spout", 0.015, 0.012, (-0.78, 0.46, 0.86), (-0.64, 0.24, 0.78), met_m, root)

    # Teak bath caddy bridge + sculpted soap dispenser
    std.rbox("bath_caddy", (0.24, 0.94, 0.025), loc=(0.12, 0, 0.59), bev=0.008, seg=2, mat=TEAK, parent=root)
    craft.make_lathe("soap_bottle", [(0, 0), (0.035, 0), (0.038, 0.08), (0.015, 0.11), (0, 0.11)], 20, met_m, root, loc=(0.12, 0.15, 0.60))
    return root


roots = [
    build_variant("freestanding_bathtub_normal_light", -3.8, "normal"),
    build_variant("freestanding_bathtub_warm_indian_lived_in", 0.0, "warm"),
    build_variant("freestanding_bathtub_premium_busy", 3.8, "premium"),
]

info = std.finish("freestanding_bathtub", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

