"""Tier 6 Part 4 #77: lobby_lounge_concierge — Concierge Podium, Curved Velvet Sofa & Floor Lamp."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

MARBLE = std._principled("LLCMarble", std._srgb("#EAE5DC"), metal=0.0, rough=0.18)
WALNUT = std._principled("LLCWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
BRASS = std._principled("LLCBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
VELVET_TEAL = std._principled("LLCTeal", std._srgb("#1B5A5E"), metal=0.0, rough=0.68)
BOUCLE = std._principled("LLCBoucle", std._srgb("#EAE4D8"), metal=0.0, rough=0.75)
VELVET_AMBER = std._principled("LLCAmber", std._srgb("#A65B2A"), metal=0.0, rough=0.68)
SHADE = std._principled("LLCShade", std._srgb("#F5EDE0"), metal=0.0, rough=0.55)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    fab = VELVET_TEAL if mode == "premium" else (VELVET_AMBER if mode == "warm" else BOUCLE)

    # Concierge pedestal podium
    craft.make_lathe("concierge_podium", [
        (0.0, 0.0), (0.34, 0.0), (0.32, 0.04), (0.28, 0.98), (0.36, 1.02), (0.36, 1.06), (0.0, 1.06)
    ], 36, WALNUT, root, loc=(-1.25, -0.15, 0))
    std.torus("podium_rim", 0.35, 0.010, loc=(-1.25, -0.15, 1.04), mat=BRASS, parent=root)

    # Sculpted curved lounge sofa + brass cocktail table
    std.rbox("sofa_base", (2.00, 0.86, 0.14), loc=(0.35, 0.25, 0.15), bev=0.025, seg=4, mat=WALNUT, parent=root)
    std.rbox("sofa_seat", (1.92, 0.78, 0.18), loc=(0.35, 0.22, 0.30), bev=0.05, seg=4, mat=fab, parent=root)
    std.rbox("sofa_back", (1.96, 0.20, 0.44), loc=(0.35, 0.56, 0.56), bev=0.05, seg=4, mat=fab, parent=root)
    for lx in (-0.50, 1.20):
        std.cyl(f"sleg_{lx}", 0.02, 0.08, loc=(lx, 0.25, 0.04), mat=BRASS, parent=root)

    # Cocktail table
    craft.make_lathe("cockt_tbl", [(0, 0), (0.24, 0), (0.06, 0.22), (0.34, 0.40), (0.34, 0.43), (0, 0.43)], 32, MARBLE, root, loc=(0.35, -0.58, 0))

    # Tall brass floor lamp
    craft.make_lathe("flamp_b", [(0, 0), (0.16, 0), (0.14, 0.03), (0.02, 0.06), (0, 0.06)], 24, MARBLE, root, loc=(1.55, 0.35, 0))
    craft.make_tapered_leg("flamp_stem", 0.014, 0.012, (1.55, 0.35, 0.05), (1.55, 0.35, 1.55), BRASS, root)
    craft.make_lathe("flamp_shade", [(0.22, 0), (0.16, 0.28), (0.155, 0.28), (0.215, 0)], 28, SHADE, root, loc=(1.55, 0.35, 1.48))
    return root


roots = [
    build_variant("lobby_lounge_concierge_normal_light", -4.8, "normal"),
    build_variant("lobby_lounge_concierge_warm_indian_lived_in", 0.0, "warm"),
    build_variant("lobby_lounge_concierge_premium_busy", 4.8, "premium"),
]

info = std.finish("lobby_lounge_concierge", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

