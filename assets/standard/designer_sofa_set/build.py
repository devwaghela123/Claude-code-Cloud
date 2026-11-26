"""Tier 6 Part 4 #69: designer_sofa_set — Deep Boucle/Velvet Sectional Sofa + Travertine Coffee Table."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

BOUCLE = std._principled("DSSBoucle", std._srgb("#EAE4D8"), metal=0.0, rough=0.78)
VELVET_EM = std._principled("DSSEmerald", std._srgb("#1E5648"), metal=0.0, rough=0.68)
LINEN_CAMEL = std._principled("DSSCamel", std._srgb("#B8895A"), metal=0.0, rough=0.72)
WALNUT = std._principled("DSSWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
TRAVERTINE = std._principled("DSSTrav", std._srgb("#D8CBB8"), metal=0.0, rough=0.35)
BRASS = std._principled("DSSBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
RUG = std._principled("DSSRug", std._srgb("#D5CFC4"), metal=0.0, rough=0.88)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    fab = VELVET_EM if mode == "premium" else (LINEN_CAMEL if mode == "warm" else BOUCLE)

    # Woven area rug
    std.rbox("rug", (3.60, 2.60, 0.018), loc=(0, -0.15, 0.009), bev=0.006, seg=2, mat=RUG, parent=root)

    # Walnut plinth + deep sculpted sectional cushions + chaise lounge wing
    std.rbox("plinth", (2.90, 0.96, 0.14), loc=(0, 0.55, 0.12), bev=0.015, seg=3, mat=WALNUT, parent=root)
    std.rbox("chaise_plinth", (1.02, 1.78, 0.14), loc=(-0.94, 0.14, 0.12), bev=0.015, seg=3, mat=WALNUT, parent=root)
    for lx in (-1.35, -0.45, 0.45, 1.35):
        std.cyl(f"leg_{lx}", 0.022, 0.06, loc=(lx, 0.55, 0.03), mat=BRASS, parent=root)

    # Deep beveled seat cushions
    std.rbox("seat_l", (0.94, 1.70, 0.22), loc=(-0.94, 0.14, 0.30), bev=0.06, seg=4, mat=fab, parent=root)
    std.rbox("seat_m", (0.92, 0.90, 0.22), loc=(0.0, 0.54, 0.30), bev=0.06, seg=4, mat=fab, parent=root)
    std.rbox("seat_r", (0.92, 0.90, 0.22), loc=(0.94, 0.54, 0.30), bev=0.06, seg=4, mat=fab, parent=root)

    # Sculpted wrap-around backrest & arms
    std.rbox("back_rail", (2.88, 0.24, 0.48), loc=(0, 0.92, 0.52), bev=0.06, seg=4, mat=fab, parent=root)
    std.rbox("arm_l", (0.22, 0.96, 0.38), loc=(-1.36, 0.55, 0.46), bev=0.05, seg=4, mat=fab, parent=root)
    std.rbox("arm_r", (0.22, 0.96, 0.38), loc=(1.36, 0.55, 0.46), bev=0.05, seg=4, mat=fab, parent=root)

    # Lathe-turned travertine drum coffee table
    craft.make_lathe("coffee_table", [
        (0.0, 0.0), (0.38, 0.0), (0.36, 0.14), (0.44, 0.28),
        (0.46, 0.34), (0.0, 0.34),
    ], 44, TRAVERTINE, root, loc=(0.35, -0.58, 0.018))
    return root


roots = [
    build_variant("designer_sofa_set_normal_light", -5.2, "normal"),
    build_variant("designer_sofa_set_warm_indian_lived_in", 0.0, "warm"),
    build_variant("designer_sofa_set_premium_busy", 5.2, "premium"),
]

info = std.finish("designer_sofa_set", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

