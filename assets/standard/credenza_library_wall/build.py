"""Tier 6 Part 4 #58: credenza_library_wall — Floor-to-ceiling walnut & brass shelving wall + credenza."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

WALNUT = std._principled("LibWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
OAK = std._principled("LibOak", std._srgb("#9C764E"), metal=0.0, rough=0.38)
BRASS = std._principled("LibBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
DARK_METAL = std._principled("LibDarkM", std._srgb("#22262C"), metal=0.75, rough=0.28)
MARBLE = std._principled("LibMarble", std._srgb("#EAE5DC"), metal=0.0, rough=0.20)
CERAMIC = std._principled("LibCeram", std._srgb("#D6CBB8"), metal=0.0, rough=0.35)
TERRACOTTA = std._principled("LibTerra", std._srgb("#B35A38"), metal=0.0, rough=0.45)
BOOK_A = std._principled("BookA", std._srgb("#2B4C6F"), metal=0.0, rough=0.55)
BOOK_B = std._principled("BookB", std._srgb("#8B3A3A"), metal=0.0, rough=0.55)
BOOK_C = std._principled("BookC", std._srgb("#C5B496"), metal=0.0, rough=0.55)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    wood = OAK if mode == "normal" else WALNUT
    frame = DARK_METAL if mode == "normal" else BRASS
    w = 2.6 if mode == "normal" else 3.2

    # Lower credenza cabinet
    std.rbox("cred_body", (w, 0.48, 0.68), loc=(0, 0, 0.42), bev=0.012, seg=3, mat=wood, parent=root)
    std.rbox("cred_top", (w + 0.04, 0.50, 0.03), loc=(0, 0, 0.775), bev=0.008, seg=2, mat=MARBLE, parent=root)
    for lx in (-w * 0.44, -w * 0.14, w * 0.14, w * 0.44):
        for ly in (-0.18, 0.18):
            std.cyl(f"leg_{lx:.2f}_{ly:.2f}", 0.016, 0.08, loc=(lx, ly, 0.04), mat=frame, parent=root)

    # Upper open shelving frame + 4 shelves
    n_cols = 4 if mode == "normal" else 5
    for i in range(n_cols):
        px = -w * 0.46 + (w * 0.92) * i / (n_cols - 1)
        std.rbox(f"post_f_{i}", (0.025, 0.025, 1.62), loc=(px, -0.14, 1.60), bev=0.004, seg=2, mat=frame, parent=root)
        std.rbox(f"post_b_{i}", (0.025, 0.025, 1.62), loc=(px, 0.18, 1.60), bev=0.004, seg=2, mat=frame, parent=root)

    shelf_zs = [1.14, 1.54, 1.94, 2.34]
    for si, sz in enumerate(shelf_zs):
        std.rbox(f"shelf_{si}", (w * 0.96, 0.36, 0.028), loc=(0, 0.02, sz), bev=0.006, seg=2, mat=wood, parent=root)

    # Books & lathe ceramic vases on shelves
    book_mats = [BOOK_A, BOOK_B, BOOK_C]
    for si, sz in enumerate(shelf_zs[:3]):
        bx0 = -w * 0.34 + (si % 2) * 0.45
        for bi in range(5):
            bh = 0.22 + (bi % 3) * 0.03
            std.rbox(f"bk_{si}_{bi}", (0.032, 0.18, bh), loc=(bx0 + bi * 0.038, 0.0, sz + 0.014 + bh / 2), bev=0.004, seg=2, mat=book_mats[(bi + si) % 3], parent=root)
        # Sculpted vase
        vx = w * 0.26 - (si % 2) * 0.36
        craft.make_lathe(f"vase_{si}", [
            (0.0, 0.0), (0.055, 0.0), (0.075, 0.09), (0.045, 0.20), (0.055, 0.24), (0.038, 0.24), (0.0, 0.22)
        ], 28, TERRACOTTA if si % 2 else CERAMIC, root, loc=(vx, 0.0, sz + 0.014))
    return root


roots = [
    build_variant("credenza_library_wall_normal_light", -4.5, "normal"),
    build_variant("credenza_library_wall_warm_indian_lived_in", 0.0, "warm"),
    build_variant("credenza_library_wall_premium_busy", 4.5, "premium"),
]

info = std.finish("credenza_library_wall", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

