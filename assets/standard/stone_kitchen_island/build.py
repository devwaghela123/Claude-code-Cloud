"""Tier 6 Part 4 #71: stone_kitchen_island — Waterfall Marble Island, Brass Faucet & 3 Stools."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

CALACATTA = std._principled("SKICalacatta", std._srgb("#EFECE6"), metal=0.0, rough=0.16)
NERO = std._principled("SKINero", std._srgb("#1E2126"), metal=0.06, rough=0.18)
WALNUT = std._principled("SKIWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
OAK = std._principled("SKIOak", std._srgb("#A47B52"), metal=0.0, rough=0.38)
BRASS = std._principled("SKIBrass", std._srgb("#C99E48"), metal=0.92, rough=0.18)
STEEL = std._principled("SKISteel", std._srgb("#2C3038"), metal=0.85, rough=0.25)
LEATHER = std._principled("SKILthr", std._srgb("#8C5230"), metal=0.0, rough=0.42)
BOUCLE = std._principled("SKIBoucle", std._srgb("#EAE4D8"), metal=0.0, rough=0.72)


def make_stool(name, loc, seat_mat, leg_mat, parent):
    grp = bpy.data.objects.new(name, None)
    grp.location = loc
    bpy.context.scene.collection.objects.link(grp)
    grp.parent = parent

    std.rbox(name + "_seat", (0.40, 0.38, 0.07), loc=(0, 0, 0.68), bev=0.028, seg=4, mat=seat_mat, parent=grp)
    std.rbox(name + "_back", (0.38, 0.06, 0.22), loc=(0, -0.16, 0.81), rot=(-0.12, 0, 0), bev=0.022, seg=3, mat=seat_mat, parent=grp)
    for lx in (-0.16, 0.16):
        for ly in (-0.15, 0.15):
            craft.make_tapered_leg(f"{name}_l_{lx}_{ly}", 0.010, 0.014, (lx * 1.15, ly * 1.15, 0), (lx, ly, 0.65), leg_mat, grp)
    std.rbox(name + "_footrest", (0.34, 0.02, 0.02), loc=(0, 0.16, 0.24), bev=0.005, seg=2, mat=leg_mat, parent=grp)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    stone = NERO if mode == "premium" else CALACATTA
    wood = OAK if mode == "normal" else WALNUT
    met = BRASS if mode != "normal" else STEEL
    stool_seat = BOUCLE if mode == "normal" else LEATHER

    # Waterfall stone counter + recessed fluted timber base
    std.rbox("island_base", (2.60, 0.86, 0.86), loc=(0, 0.10, 0.43), bev=0.012, seg=3, mat=wood, parent=root)
    std.rbox("counter_top", (2.96, 1.18, 0.06), loc=(0, 0, 0.89), bev=0.012, seg=3, mat=stone, parent=root)
    for sx in (-1.45, 1.45):
        std.rbox(f"waterfall_{sx}", (0.06, 1.18, 0.89), loc=(sx, 0, 0.445), bev=0.010, seg=3, mat=stone, parent=root)

    # Recessed sink + gooseneck brass faucet
    std.rbox("sink_rim", (0.68, 0.44, 0.02), loc=(-0.55, 0.16, 0.92), bev=0.006, seg=2, mat=met, parent=root)
    craft.make_tapered_leg("faucet_post", 0.016, 0.014, (-0.55, 0.34, 0.92), (-0.55, 0.34, 1.24), met, root)
    craft.make_tapered_leg("faucet_neck", 0.012, 0.010, (-0.55, 0.34, 1.24), (-0.55, 0.18, 1.20), met, root)

    # 3 bar stools along overhang
    for i, sx in enumerate((-0.82, 0.0, 0.82)):
        make_stool(f"stool_{i}", (sx, -0.58, 0), stool_seat, met, root)
    return root


roots = [
    build_variant("stone_kitchen_island_normal_light", -4.6, "normal"),
    build_variant("stone_kitchen_island_warm_indian_lived_in", 0.0, "warm"),
    build_variant("stone_kitchen_island_premium_busy", 4.6, "premium"),
]

info = std.finish("stone_kitchen_island", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

