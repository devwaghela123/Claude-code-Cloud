"""Tier 6 Part 4 #68: infinity_pool_edge — Stone Coping, Infinity Weir, Water & Teak Loungers."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

STONE = std._principled("IPStone", std._srgb("#DFD9CE"), metal=0.0, rough=0.36)
DARK_STONE = std._principled("IPDarkS", std._srgb("#282D34"), metal=0.05, rough=0.32)
WATER = std._principled("IPWater", std._srgb("#1CA3B8"), metal=0.05, rough=0.06)
TEAK = std._principled("IPTeak", std._srgb("#8C5A32"), metal=0.0, rough=0.45)
CUSHION = std._principled("IPCush", std._srgb("#F2EDE4"), metal=0.0, rough=0.72)
CUSH_TEAL = std._principled("IPCushT", std._srgb("#1F6E75"), metal=0.0, rough=0.68)


def make_lounger(name, loc, cush_mat, parent):
    grp = bpy.data.objects.new(name, None)
    grp.location = loc
    bpy.context.scene.collection.objects.link(grp)
    grp.parent = parent

    std.rbox(name + "_frame", (0.72, 1.95, 0.08), loc=(0, 0, 0.24), bev=0.012, seg=3, mat=TEAK, parent=grp)
    for lx in (-0.30, 0.30):
        for ly in (-0.82, 0.82):
            craft.make_tapered_leg(f"{name}_l_{lx}_{ly}", 0.018, 0.024, (lx, ly, 0), (lx, ly, 0.22), TEAK, grp)
    std.rbox(name + "_mat", (0.68, 1.28, 0.08), loc=(0, -0.30, 0.32), bev=0.025, seg=4, mat=cush_mat, parent=grp)
    std.rbox(name + "_back", (0.68, 0.64, 0.08), loc=(0, 0.62, 0.46), rot=(0.45, 0, 0), bev=0.025, seg=4, mat=cush_mat, parent=grp)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    coping = DARK_STONE if mode == "premium" else STONE
    cush = CUSH_TEAL if mode == "premium" else CUSHION

    # Infinity pool basin + coping deck + front overflow weir
    std.rbox("pool_deck", (3.60, 1.40, 0.36), loc=(0, 0.90, 0.18), bev=0.015, seg=3, mat=coping, parent=root)
    std.rbox("pool_basin", (3.60, 1.40, 0.22), loc=(0, -0.50, 0.11), bev=0.010, seg=2, mat=coping, parent=root)
    std.rbox("weir_wall", (3.60, 0.12, 0.34), loc=(0, -1.16, 0.17), bev=0.010, seg=2, mat=coping, parent=root)
    std.rbox("water_surf", (3.44, 1.32, 0.08), loc=(0, -0.48, 0.28), bev=0.005, seg=2, mat=WATER, parent=root)

    # Pair of teak loungers on pool deck
    make_lounger("lounger_l", (-0.75, 0.88, 0.36), cush, root)
    make_lounger("lounger_r", (0.75, 0.88, 0.36), cush, root)
    return root


roots = [
    build_variant("infinity_pool_edge_normal_light", -5.2, "normal"),
    build_variant("infinity_pool_edge_warm_indian_lived_in", 0.0, "warm"),
    build_variant("infinity_pool_edge_premium_busy", 5.2, "premium"),
]

info = std.finish("infinity_pool_edge", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

