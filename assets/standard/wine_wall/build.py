"""Tier 6 Part 4 #75: wine_wall — Floor-to-Ceiling Walnut & Glass Wine Cellar Wall."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

WALNUT = std._principled("WWWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
DARK_FRAME = std._principled("WWDark", std._srgb("#1E2228"), metal=0.80, rough=0.26)
BRASS = std._principled("WWBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
GLASS = craft.make_glass_mat("WWGlass", "#E6F0EE")
BOTTLE_GRN = std._principled("WWBottle", std._srgb("#1A3D28"), metal=0.05, rough=0.14)


def make_bottle(name, loc, parent):
    b = craft.make_lathe(name, [
        (0.0, 0.0), (0.038, 0.0), (0.038, 0.17), (0.015, 0.22),
        (0.014, 0.29), (0.018, 0.30), (0.0, 0.30),
    ], 16, BOTTLE_GRN, parent, loc=loc, subsurf=0)
    b.rotation_euler = (math.pi / 2, 0, 0)
    return b


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    frame = BRASS if mode == "premium" else DARK_FRAME
    w = 2.4 if mode == "normal" else 3.0

    # Enclosure carcass + glass front doors
    std.rbox("back_panel", (w, 0.05, 2.50), loc=(0, 0.22, 1.25), bev=0.008, seg=2, mat=WALNUT, parent=root)
    for sx in (-w / 2, w / 2):
        std.rbox(f"side_{sx}", (0.05, 0.46, 2.50), loc=(sx, 0, 1.25), bev=0.008, seg=2, mat=frame, parent=root)
    std.rbox("top_cap", (w + 0.06, 0.48, 0.05), loc=(0, 0, 2.50), bev=0.008, seg=2, mat=frame, parent=root)
    std.rbox("bot_cap", (w + 0.06, 0.48, 0.06), loc=(0, 0, 0.03), bev=0.008, seg=2, mat=frame, parent=root)

    # Wine rack shelves + turned wine bottles
    for ri in range(5):
        rz = 0.42 + ri * 0.40
        std.rbox(f"rack_{ri}", (w - 0.10, 0.38, 0.025), loc=(0, 0.02, rz), bev=0.005, seg=2, mat=WALNUT, parent=root)
        n_b = 6 if mode == "normal" else 8
        for bi in range(n_b):
            bx = -w * 0.38 + (w * 0.76) * bi / (n_b - 1)
            make_bottle(f"btl_{ri}_{bi}", (bx, 0.14, rz + 0.055), root)

    # Front glass door panels + handles
    std.rbox("door_l", (w * 0.48, 0.015, 2.40), loc=(-w * 0.24, -0.22, 1.26), bev=0.002, seg=1, mat=GLASS, parent=root)
    std.rbox("door_r", (w * 0.48, 0.015, 2.40), loc=(w * 0.24, -0.22, 1.26), bev=0.002, seg=1, mat=GLASS, parent=root)
    std.cyl("pull_l", 0.012, 0.55, loc=(-0.05, -0.25, 1.22), mat=frame, parent=root)
    std.cyl("pull_r", 0.012, 0.55, loc=(0.05, -0.25, 1.22), mat=frame, parent=root)
    return root


roots = [
    build_variant("wine_wall_normal_light", -4.6, "normal"),
    build_variant("wine_wall_warm_indian_lived_in", 0.0, "warm"),
    build_variant("wine_wall_premium_busy", 4.6, "premium"),
]

info = std.finish("wine_wall", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

