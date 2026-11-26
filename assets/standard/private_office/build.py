"""Tier 6 Part 4 #57: private_office — Executive Walnut L-Desk, Sculpted Chair, Credenza & Brass Lamp."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

WALNUT = std._principled("POWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
OAK = std._principled("POOak", std._srgb("#A47B52"), metal=0.0, rough=0.38)
OBSIDIAN = std._principled("POObsid", std._srgb("#1B1E23"), metal=0.08, rough=0.25)
BRASS = std._principled("POBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
LEATHER_TAN = std._principled("POTan", std._srgb("#8C5230"), metal=0.0, rough=0.42)
LEATHER_BLK = std._principled("POBlk", std._srgb("#22252A"), metal=0.0, rough=0.40)
STONE = std._principled("POStone", std._srgb("#DED8CE"), metal=0.0, rough=0.24)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    wood = OAK if mode == "normal" else WALNUT
    trim = OBSIDIAN if mode == "normal" else BRASS
    lthr = LEATHER_BLK if mode == "normal" else LEATHER_TAN

    # Main executive desk with chamfered waterfall slab + return wing
    std.rbox("desk_top", (2.10, 0.90, 0.06), loc=(0, 0, 0.74), bev=0.015, seg=3, mat=wood, parent=root)
    std.rbox("desk_panel", (1.96, 0.04, 0.56), loc=(0, -0.34, 0.43), bev=0.01, seg=2, mat=trim, parent=root)
    std.rbox("side_pedestal", (0.56, 0.82, 0.71), loc=(-0.74, 0, 0.355), bev=0.012, seg=3, mat=wood, parent=root)
    std.rbox("return_wing", (1.40, 0.62, 0.05), loc=(0.74, 0.76, 0.70), bev=0.012, seg=3, mat=wood, parent=root)
    std.rbox("return_cab", (0.52, 0.56, 0.675), loc=(1.15, 0.76, 0.3375), bev=0.012, seg=3, mat=wood, parent=root)
    for gx in (-0.74,):
        for gz in (0.20, 0.44, 0.62):
            std.rbox(f"pull_{gz}", (0.18, 0.02, 0.015), loc=(gx, -0.42, gz), bev=0.004, seg=2, mat=trim, parent=root)

    # Executive high-back chair
    std.cyl("ch_stem", 0.026, 0.36, loc=(0, 0.62, 0.24), mat=trim, parent=root)
    for i in range(5):
        a = 2 * math.pi * i / 5
        craft.make_tapered_leg(f"ch_f_{i}", 0.014, 0.020, (math.cos(a) * 0.28, 0.62 + math.sin(a) * 0.28, 0.03), (0, 0.62, 0.11), trim, root)
    std.rbox("ch_seat", (0.52, 0.50, 0.09), loc=(0, 0.62, 0.46), bev=0.030, seg=4, mat=lthr, parent=root)
    std.rbox("ch_back", (0.50, 0.09, 0.68), loc=(0, 0.84, 0.80), rot=(0.12, 0, 0), bev=0.032, seg=4, mat=lthr, parent=root)

    # Brass task lamp + leather desk blotter + laptop
    craft.make_lathe("lamp_base", [(0, 0), (0.09, 0), (0.08, 0.025), (0.02, 0.04), (0, 0.04)], 28, trim, root, loc=(-0.62, 0.18, 0.77))
    craft.make_tapered_leg("lamp_arm1", 0.008, 0.008, (-0.62, 0.18, 0.81), (-0.54, 0.12, 1.12), trim, root)
    craft.make_tapered_leg("lamp_arm2", 0.008, 0.008, (-0.54, 0.12, 1.12), (-0.40, 0.08, 1.06), trim, root)
    craft.make_lathe("lamp_shade", [(0.02, 0.06), (0.09, 0), (0.085, 0), (0.015, 0.06)], 28, trim, root, loc=(-0.40, 0.08, 1.02))

    std.rbox("blotter", (0.76, 0.42, 0.008), loc=(0, 0.06, 0.774), bev=0.003, seg=2, mat=lthr, parent=root)
    std.rbox("laptop_base", (0.34, 0.24, 0.012), loc=(0, 0.06, 0.784), bev=0.004, seg=2, mat=OBSIDIAN, parent=root)
    std.rbox("laptop_lid", (0.34, 0.008, 0.22), loc=(0, -0.05, 0.89), rot=(-0.22, 0, 0), bev=0.003, seg=2, mat=OBSIDIAN, parent=root)

    # Guest chairs for warm / premium
    if mode in ("warm", "premium"):
        for gx in (-0.48, 0.48):
            std.rbox(f"g_seat_{gx}", (0.48, 0.46, 0.08), loc=(gx, -0.92, 0.44), bev=0.025, seg=3, mat=lthr, parent=root)
            std.rbox(f"g_back_{gx}", (0.46, 0.07, 0.42), loc=(gx, -1.12, 0.67), rot=(-0.10, 0, 0), bev=0.025, seg=3, mat=lthr, parent=root)
            for lx in (-0.20, 0.20):
                for ly in (-0.18, 0.18):
                    craft.make_tapered_leg(f"g_leg_{gx}_{lx}_{ly}", 0.012, 0.016, (gx + lx, -0.92 + ly, 0), (gx + lx, -0.92 + ly, 0.42), trim, root)

    # Rear credenza in premium
    if mode == "premium":
        std.rbox("cred_body", (2.00, 0.48, 0.76), loc=(0, 1.48, 0.38), bev=0.012, seg=3, mat=wood, parent=root)
        std.rbox("cred_top", (2.04, 0.50, 0.03), loc=(0, 1.48, 0.775), bev=0.008, seg=2, mat=STONE, parent=root)
    return root


roots = [
    build_variant("private_office_normal_light", -4.5, "normal"),
    build_variant("private_office_warm_indian_lived_in", 0.0, "warm"),
    build_variant("private_office_premium_busy", 4.5, "premium"),
]

info = std.finish("private_office", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

