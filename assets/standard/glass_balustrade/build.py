"""Tier 6 Part 4 #66: glass_balustrade — Frameless Glass Balustrade with Spigot Clamps & Cap Rail."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

GLASS = craft.make_glass_mat("BalGlass", "#E4F0EE")
STEEL = std._principled("BalSteel", std._srgb("#CBD5E1"), metal=0.92, rough=0.18)
DARK_METAL = std._principled("BalDark", std._srgb("#1F2329"), metal=0.85, rough=0.24)
BRASS = std._principled("BalBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
STONE = std._principled("BalStone", std._srgb("#D8D3CA"), metal=0.0, rough=0.38)
WALNUT = std._principled("BalWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    met = BRASS if mode == "premium" else (DARK_METAL if mode == "warm" else STEEL)
    rail_m = WALNUT if mode == "warm" else met
    w = 3.2

    # Coping plinth
    std.rbox("coping", (w + 0.20, 0.36, 0.10), loc=(0, 0, 0.05), bev=0.010, seg=3, mat=STONE, parent=root)

    # 3 frameless glass panels + 6 floor spigots + continuous top cap rail
    pw = (w - 0.06) / 3.0
    for i in range(3):
        px = -w / 2 + pw / 2 + i * (pw + 0.03)
        std.rbox(f"panel_{i}", (pw, 0.018, 1.02), loc=(px, 0, 0.65), bev=0.002, seg=1, mat=GLASS, parent=root)
        for sx in (px - pw * 0.32, px + pw * 0.32):
            std.rbox(f"spigot_{i}_{sx:.2f}", (0.045, 0.055, 0.16), loc=(sx, 0, 0.18), bev=0.006, seg=2, mat=met, parent=root)
            std.cyl(f"cap_{i}_{sx:.2f}", 0.034, 0.014, loc=(sx, 0, 0.107), mat=met, parent=root)

    # Continuous top handrail
    std.rbox("top_rail", (w + 0.06, 0.055, 0.045), loc=(0, 0, 1.18), bev=0.012, seg=3, mat=rail_m, parent=root)
    return root


roots = [
    build_variant("glass_balustrade_normal_light", -4.6, "normal"),
    build_variant("glass_balustrade_warm_indian_lived_in", 0.0, "warm"),
    build_variant("glass_balustrade_premium_busy", 4.6, "premium"),
]

info = std.finish("glass_balustrade", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

