"""Tier 6 Part 4 #60: media_wall_display — Fluted Timber Wall, Floating Stone Console & 85-inch Display."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

WALNUT = std._principled("MWWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
OAK = std._principled("MWOak", std._srgb("#A47B52"), metal=0.0, rough=0.38)
MARBLE = std._principled("MWMarble", std._srgb("#EAE5DC"), metal=0.0, rough=0.18)
DARK_STONE = std._principled("MWDarkStone", std._srgb("#1E2126"), metal=0.05, rough=0.22)
SCREEN = std._principled("MWScreen", std._srgb("#0B0F17"), metal=0.10, rough=0.08)
BRASS = std._principled("MWBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    wood = OAK if mode == "normal" else WALNUT
    stone = MARBLE if mode != "premium" else DARK_STONE
    w = 3.2 if mode == "normal" else 3.8

    # Fluted timber backing slats
    n_slats = 28 if mode == "normal" else 34
    for i in range(n_slats):
        sx = -w * 0.48 + (w * 0.96) * i / (n_slats - 1)
        std.rbox(f"slat_{i}", (0.045, 0.045, 2.50), loc=(sx, 0.06, 1.25), bev=0.008, seg=2, mat=wood, parent=root)

    # Center marble/stone feature panel
    std.rbox("center_panel", (2.10, 0.05, 1.55), loc=(0, 0.02, 1.48), bev=0.010, seg=3, mat=stone, parent=root)

    # Ultra-thin 85-inch OLED display
    std.rbox("tv_bezel", (1.92, 0.028, 1.08), loc=(0, -0.025, 1.48), bev=0.006, seg=2, mat=BRASS if mode == "premium" else DARK_STONE, parent=root)
    std.rbox("tv_screen", (1.88, 0.012, 1.04), loc=(0, -0.036, 1.48), bev=0.002, seg=1, mat=SCREEN, parent=root)

    # Floating chamfered credenza console + soundbar
    std.rbox("console", (w * 0.86, 0.44, 0.34), loc=(0, -0.18, 0.42), bev=0.015, seg=3, mat=wood, parent=root)
    std.rbox("console_top", (w * 0.86 + 0.02, 0.46, 0.025), loc=(0, -0.18, 0.60), bev=0.008, seg=2, mat=stone, parent=root)
    std.rbox("soundbar", (1.15, 0.09, 0.07), loc=(0, -0.10, 0.65), bev=0.012, seg=3, mat=DARK_STONE, parent=root)
    return root


roots = [
    build_variant("media_wall_display_normal_light", -5.2, "normal"),
    build_variant("media_wall_display_warm_indian_lived_in", 0.0, "warm"),
    build_variant("media_wall_display_premium_busy", 5.2, "premium"),
]

info = std.finish("media_wall_display", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

