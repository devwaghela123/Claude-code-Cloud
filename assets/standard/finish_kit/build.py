"""Tier 6 Part 1 #13: finish_kit — Floor slabs (vitrified/Kota/granite/laminate), wall dado/paint & POP cove ceiling."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_finish(name, origin_x, floor_hex, wall_hex, dado_hex, ceil_hex):
    r = std.root(f"finish_kit__{name}", loc=(origin_x, 0, 0))
    flr_m = std._principled(f"{name}_flr", std._srgb(floor_hex), rough=0.18)
    wall_m = std._principled(f"{name}_wall", std._srgb(wall_hex), rough=0.55)
    dado_m = std._principled(f"{name}_dado", std._srgb(dado_hex), rough=0.25)
    ceil_m = std._principled(f"{name}_ceil", std._srgb(ceil_hex), rough=0.45)
    cove_m = std._principled(f"{name}_cove", std._srgb("#FFF4DF"), rough=0.20)

    w, d, h = 2.00, 1.50, 2.40
    # 2x2 tiled floor bay
    tw, td = w * 0.5 - 0.008, d * 0.5 - 0.008
    for ix in (-0.5, 0.5):
        for iy in (-0.5, 0.5):
            std.rbox(f"tile_{ix}_{iy}", (tw, td, 0.05), (ix * w * 0.5, iy * d * 0.5, 0.025), bev=0.003, mat=flr_m, parent=r)

    # Wall + skirting + lower dado cladding
    std.rbox("wall", (w, 0.10, h), (0, d * 0.5 - 0.05, 0.05 + h * 0.5), bev=0.004, mat=wall_m, parent=r)
    std.rbox("dado", (w, 0.025, 0.90), (0, d * 0.5 - 0.11, 0.05 + 0.45), bev=0.004, mat=dado_m, parent=r)
    std.rbox("skirting", (w, 0.032, 0.10), (0, d * 0.5 - 0.12, 0.10), bev=0.003, mat=flr_m, parent=r)

    # POP false ceiling tray + warm cove strip
    std.rbox("ceil_main", (w, 0.90, 0.08), (0, 0.25, h + 0.04), bev=0.005, mat=ceil_m, parent=r)
    std.rbox("ceil_cove", (w - 0.24, 0.65, 0.06), (0, 0.20, h - 0.03), bev=0.005, mat=ceil_m, parent=r)
    std.rbox("cove_glow", (w - 0.28, 0.03, 0.02), (0, -0.14, h - 0.01), bev=0.002, mat=cove_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_finish("normal_light", -3.0, "#DCDAD2", "#F2EFE9", "#CFCBC2", "#F7F6F2"),
        build_finish("warm_indian_lived_in", 0.0, "#8E8D83", "#EFE6D5", "#B58D64", "#F4EFE6"),
        build_finish("premium_busy", 3.0, "#2A2D30", "#3B3F45", "#6E4A2E", "#E8E4DC"),
    ]
    stats = std.finish("finish_kit", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

