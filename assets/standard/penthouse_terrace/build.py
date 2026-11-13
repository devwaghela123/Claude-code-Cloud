"""Tier 6 Part 4 #67: penthouse_terrace — Teak Deck, Louvered Pergola, Lounge Seating & Fire Table."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

TEAK = std._principled("PTTeak", std._srgb("#8C5A32"), metal=0.0, rough=0.45)
STONE = std._principled("PTStone", std._srgb("#D8D2C8"), metal=0.0, rough=0.40)
CHARCOAL = std._principled("PTChar", std._srgb("#22262C"), metal=0.75, rough=0.28)
BRASS = std._principled("PTBrass", std._srgb("#C99E48"), metal=0.88, rough=0.22)
LINEN = std._principled("PTLinen", std._srgb("#EAE3D6"), metal=0.0, rough=0.75)
TERRA = std._principled("PTTerra", std._srgb("#B35A38"), metal=0.0, rough=0.65)
EMBER = std._principled("PTEmber", std._srgb("#E05A1B"), metal=0.0, rough=0.30)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    frame = BRASS if mode == "premium" else CHARCOAL
    cush = TERRA if mode == "warm" else LINEN

    # Raised teak terrace deck
    std.rbox("deck_base", (3.60, 2.80, 0.12), loc=(0, 0, 0.06), bev=0.015, seg=3, mat=TEAK, parent=root)

    # Pergola 4 corner posts + roof beams + angled louvers
    for px in (-1.65, 1.65):
        for py in (-1.25, 1.25):
            std.rbox(f"post_{px}_{py}", (0.10, 0.10, 2.45), loc=(px, py, 1.34), bev=0.010, seg=2, mat=frame, parent=root)
    for py in (-1.25, 1.25):
        std.rbox(f"beam_x_{py}", (3.46, 0.10, 0.12), loc=(0, py, 2.52), bev=0.008, seg=2, mat=frame, parent=root)
    for px in (-1.65, 1.65):
        std.rbox(f"beam_y_{px}", (0.10, 2.66, 0.12), loc=(px, 0, 2.52), bev=0.008, seg=2, mat=frame, parent=root)
    for i in range(11):
        lx = -1.40 + 2.80 * i / 10
        std.rbox(f"louver_{i}", (0.04, 2.42, 0.09), loc=(lx, 0, 2.54), rot=(0, 0.35, 0), bev=0.004, seg=2, mat=TEAK, parent=root)

    # Outdoor L-sofa + sculpted cushions
    std.rbox("sofa_base_a", (2.10, 0.82, 0.24), loc=(-0.20, 0.65, 0.24), bev=0.015, seg=3, mat=TEAK, parent=root)
    std.rbox("sofa_cush_a", (2.02, 0.76, 0.14), loc=(-0.20, 0.62, 0.42), bev=0.035, seg=4, mat=cush, parent=root)
    std.rbox("sofa_back_a", (2.02, 0.14, 0.38), loc=(-0.20, 0.96, 0.60), bev=0.035, seg=4, mat=cush, parent=root)

    # Circular stone fire-pit coffee table
    craft.make_lathe("fire_table", [
        (0.0, 0.0), (0.36, 0.0), (0.38, 0.05), (0.28, 0.20),
        (0.46, 0.34), (0.46, 0.38), (0.22, 0.38), (0.20, 0.32), (0.0, 0.32),
    ], 36, STONE, root, loc=(0.0, -0.35, 0.12))
    std.cyl("fire_bed", 0.19, 0.03, loc=(0, -0.35, 0.46), mat=EMBER, parent=root)
    return root


roots = [
    build_variant("penthouse_terrace_normal_light", -5.2, "normal"),
    build_variant("penthouse_terrace_warm_indian_lived_in", 0.0, "warm"),
    build_variant("penthouse_terrace_premium_busy", 5.2, "premium"),
]

info = std.finish("penthouse_terrace", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

