"""Tier 6 Part 4 #59: lounge_chairs_pair — Sculpted Mid-Century Lounge Chairs + Side Table."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

WALNUT = std._principled("LCWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
LEATHER_COG = std._principled("LCCognac", std._srgb("#9B552B"), metal=0.0, rough=0.40)
BOUCLE = std._principled("LCBoucle", std._srgb("#EAE4D8"), metal=0.0, rough=0.72)
VELVET_TEAL = std._principled("LCVelvet", std._srgb("#1B5A5E"), metal=0.0, rough=0.68)
BRASS = std._principled("LCBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
CHROME = std._principled("LCChrome", std._srgb("#D1D5DB"), metal=0.92, rough=0.16)
MARBLE = std._principled("LCMarble", std._srgb("#E8E3DA"), metal=0.0, rough=0.20)


def make_lounge_chair(name, loc, rot_z, shell_mat, cush_mat, metal_mat, parent):
    grp = bpy.data.objects.new(name, None)
    grp.location = loc
    grp.rotation_euler = (0, 0, rot_z)
    bpy.context.scene.collection.objects.link(grp)
    grp.parent = parent

    # Swivel 4-star base
    std.cyl(name + "_stem", 0.028, 0.24, loc=(0, 0, 0.18), mat=metal_mat, parent=grp)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        craft.make_tapered_leg(f"{name}_foot_{i}", 0.015, 0.022, (math.cos(a) * 0.34, math.sin(a) * 0.34, 0.02), (0, 0, 0.11), metal_mat, grp)

    # Molded walnut shell + plush deep-beveled cushions
    std.rbox(name + "_shell_b", (0.76, 0.68, 0.06), loc=(0, 0, 0.32), rot=(-0.14, 0, 0), bev=0.024, seg=4, mat=shell_mat, parent=grp)
    std.rbox(name + "_shell_back", (0.74, 0.06, 0.56), loc=(0, 0.30, 0.60), rot=(0.24, 0, 0), bev=0.024, seg=4, mat=shell_mat, parent=grp)
    std.rbox(name + "_cush_seat", (0.68, 0.60, 0.13), loc=(0, -0.02, 0.40), rot=(-0.12, 0, 0), bev=0.045, seg=4, mat=cush_mat, parent=grp)
    std.rbox(name + "_cush_back", (0.66, 0.13, 0.48), loc=(0, 0.23, 0.62), rot=(0.24, 0, 0), bev=0.045, seg=4, mat=cush_mat, parent=grp)
    for sx in (-0.36, 0.36):
        std.rbox(f"{name}_arm_{sx}", (0.10, 0.44, 0.08), loc=(sx, 0.04, 0.55), bev=0.030, seg=4, mat=cush_mat, parent=grp)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    if mode == "normal":
        cush, met = BOUCLE, CHROME
    elif mode == "warm":
        cush, met = LEATHER_COG, BRASS
    else:
        cush, met = VELVET_TEAL, BRASS

    make_lounge_chair("chair_l", (-0.68, 0.0, 0), math.radians(-18), WALNUT, cush, met, root)
    make_lounge_chair("chair_r", (0.68, 0.0, 0), math.radians(18), WALNUT, cush, met, root)

    # Lathe-turned marble & brass cocktail side table between them
    craft.make_lathe("side_table", [
        (0.0, 0.0), (0.20, 0.0), (0.19, 0.03), (0.04, 0.06),
        (0.035, 0.46), (0.26, 0.48), (0.26, 0.51), (0.0, 0.51),
    ], 40, MARBLE, root, loc=(0, -0.10, 0))
    std.torus("table_rim", 0.26, 0.008, loc=(0, -0.10, 0.495), mat=met, parent=root)
    return root


roots = [
    build_variant("lounge_chairs_pair_normal_light", -3.8, "normal"),
    build_variant("lounge_chairs_pair_warm_indian_lived_in", 0.0, "warm"),
    build_variant("lounge_chairs_pair_premium_busy", 3.8, "premium"),
]

info = std.finish("lounge_chairs_pair", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

