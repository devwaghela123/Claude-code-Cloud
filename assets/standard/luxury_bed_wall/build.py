"""Tier 6 Part 4 #72: luxury_bed_wall — King Upholstered Bed, Fluted Timber Wall & Lamps."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

WALNUT = std._principled("LBWWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
OAK = std._principled("LBWOak", std._srgb("#A47B52"), metal=0.0, rough=0.38)
LINEN = std._principled("LBWLinen", std._srgb("#EAE4D8"), metal=0.0, rough=0.78)
VELVET_SLATE = std._principled("LBWSlate", std._srgb("#333B44"), metal=0.0, rough=0.68)
TAUPE = std._principled("LBWTaupe", std._srgb("#9C8B7A"), metal=0.0, rough=0.72)
BRASS = std._principled("LBWBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
WARM_SHADE = std._principled("LBWShade", std._srgb("#F5ECD8"), metal=0.0, rough=0.60)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    wood = OAK if mode == "normal" else WALNUT
    bed_fab = VELVET_SLATE if mode == "premium" else (TAUPE if mode == "warm" else LINEN)

    # Full-width fluted timber + brass headboard feature wall
    for i in range(28):
        sx = -1.75 + 3.50 * i / 27
        std.rbox(f"slat_{i}", (0.045, 0.045, 2.50), loc=(sx, 1.15, 1.25), bev=0.008, seg=2, mat=wood, parent=root)
    std.rbox("headboard_pad", (2.25, 0.12, 1.12), loc=(0, 1.06, 0.84), bev=0.035, seg=4, mat=bed_fab, parent=root)

    # King platform bed + thick mattress + layered duvet & pillows
    std.rbox("bed_frame", (2.06, 2.22, 0.24), loc=(0, -0.05, 0.16), bev=0.020, seg=3, mat=wood, parent=root)
    std.rbox("mattress", (1.92, 2.08, 0.26), loc=(0, -0.04, 0.40), bev=0.040, seg=4, mat=LINEN, parent=root)
    std.rbox("duvet", (1.96, 1.48, 0.08), loc=(0, -0.35, 0.54), bev=0.035, seg=4, mat=bed_fab, parent=root)
    for px in (-0.48, 0.48):
        std.rbox(f"pillow_{px}", (0.76, 0.44, 0.15), loc=(px, 0.72, 0.60), rot=(-0.22, 0, 0), bev=0.045, seg=4, mat=LINEN, parent=root)

    # Floating nightstands + lathe bedside lamps
    for nx in (-1.38, 1.38):
        std.rbox(f"ns_{nx}", (0.56, 0.44, 0.22), loc=(nx, 0.86, 0.42), bev=0.012, seg=3, mat=wood, parent=root)
        craft.make_lathe(f"lamp_b_{nx}", [(0, 0), (0.08, 0), (0.05, 0.08), (0.03, 0.24), (0, 0.24)], 24, BRASS, root, loc=(nx, 0.86, 0.53))
        craft.make_lathe(f"lamp_s_{nx}", [(0.14, 0), (0.10, 0.18), (0.095, 0.18), (0.135, 0)], 24, WARM_SHADE, root, loc=(nx, 0.86, 0.72))
    return root


roots = [
    build_variant("luxury_bed_wall_normal_light", -5.2, "normal"),
    build_variant("luxury_bed_wall_warm_indian_lived_in", 0.0, "warm"),
    build_variant("luxury_bed_wall_premium_busy", 5.2, "premium"),
]

info = std.finish("luxury_bed_wall", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

