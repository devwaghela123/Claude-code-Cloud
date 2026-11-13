"""Tier 6 #50: pack_spa_room — Massage table, bolsters, essential oil bottles, stones & candles (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_variant(name, origin_x, mode):
    r = std.root(f"pack_spa_room__{name}", loc=(origin_x, 0, 0))

    teak = craft.make_wood_mat("spa_teak", "#8B603C", "#654126", rough=0.38)
    linen = craft.make_woven_mat("spa_linen",
                                 "#EFEAE0" if mode == "normal" else ("#E5D9C5" if mode == "indian" else "#DEDAD2"),
                                 rough=0.90)
    sage = craft.make_woven_mat("spa_sage", "#7C8E74", rough=0.88)
    stone = std._principled("spa_stone", std._srgb("#3A3D42"), rough=0.52)
    brass = std._principled("spa_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    amber = craft.make_glass_mat("spa_amber", "#B86E2B")
    candle_wax = std._principled("spa_wax", std._srgb("#F5EFE2"), rough=0.40)

    std.rbox(f"{name}_frame", (0.78, 1.82, 0.08), (0, 0, 0.54), bev=0.018, mat=teak, parent=r)
    for lx in (-0.33, 0.33):
        for ly in (-0.82, 0.82):
            craft.make_tapered_leg(f"{name}_leg_{lx}_{ly}", 0.032, 0.020, (lx, ly, 0.50), (lx, ly, 0.0), teak, r, ferrule_mat=brass)

    craft.make_pillow_cushion(f"{name}_mattress", 0.76, 1.80, 0.14, (0, 0, 0.64), (0, 0, 0), linen, r)
    std.cyl(f"{name}_bolster", 0.075, 0.58, (0, -0.68, 0.77), rot=(0, math.pi / 2, 0), mat=sage if mode != "normal" else linen, parent=r)
    craft.make_folded_cloth(f"{name}_runner", 0.68, 0.45, 0.025, 2, (0, -0.25, 0.72), 0.0, sage, r)

    craft.make_organic_slab(f"{name}_side_top", 0.18, 0.18, 0.025, (0.62, 0.25, 0.56), teak, r, edge_bevel=0.008)
    craft.make_tapered_leg(f"{name}_side_post", 0.022, 0.018, (0.62, 0.25, 0.54), (0.62, 0.25, 0.02), teak, r)
    craft.make_organic_slab(f"{name}_side_base", 0.14, 0.14, 0.02, (0.62, 0.25, 0.01), teak, r, edge_bevel=0.006)

    for i, (ox, oy, h) in enumerate([(0.56, 0.30, 0.09), (0.63, 0.32, 0.075)]):
        craft.make_lathe(f"{name}_oil_{i}", [
            (0.0, 0.0), (0.016, 0.0), (0.017, h * 0.65), (0.008, h * 0.8), (0.008, h), (0.0, h)
        ], segments=20, mat=amber, parent=r, loc=(ox, oy, 0.573), subsurf=1)

    for j, (sr, sh, sz) in enumerate([(0.042, 0.022, 0.584), (0.032, 0.018, 0.604), (0.022, 0.014, 0.620)]):
        craft.make_organic_slab(f"{name}_stone_{j}", sr, sr * 0.82, sh, (0.66, 0.19, sz), stone, r, edge_bevel=0.008)

    if mode in ("indian", "premium"):
        std.cyl(f"{name}_candle", 0.032, 0.09, (0.56, 0.19, 0.618), mat=candle_wax, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.1, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.2, "premium"),
    ]
    stats = std.finish("pack_spa_room", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
