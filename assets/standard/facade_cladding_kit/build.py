"""Tier 6 Part 1 #5: facade_cladding_kit — Plaster + paint, ACP cassette, granite stone, fluted tile & brick cladding panels."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_cladding(name, origin_x, style, base_hex, acc_hex):
    r = std.root(f"facade_cladding_kit__{name}", loc=(origin_x, 0, 0))
    base_m = std._principled(f"{name}_base", std._srgb(base_hex), rough=0.65 if style == "plaster" else 0.35,
                             metal=0.75 if style == "acp" else 0.0)
    acc_m = std._principled(f"{name}_acc", std._srgb(acc_hex), rough=0.45, metal=0.2 if style == "acp" else 0.0)

    w, d, h = 2.00, 0.14, 2.40
    # Backing wall substrate
    std.rbox("substrate", (w, d * 0.6, h), (0, 0.02, h * 0.5), bev=0.004, mat=acc_m, parent=r)

    if style == "plaster":
        # Plaster + reveal grooves + stone plinth band
        std.rbox("plinth", (w + 0.02, d, 0.45), (0, 0, 0.225), bev=0.006, mat=acc_m, parent=r)
        for i in range(4):
            bz = 0.48 + i * 0.48
            std.rbox(f"band_{i}", (w, d * 0.85, 0.455), (0, 0, bz + 0.2275), bev=0.005, mat=base_m, parent=r)
    elif style == "brick":
        # Wire-cut terracotta brick facade courses + coping
        n_rows = 12
        n_cols = 6
        bh = (h - 0.10) / n_rows
        bw = (w - 0.06) / n_cols
        for row in range(n_rows):
            bz = 0.05 + (row + 0.5) * bh
            if row % 2 == 0:
                for col in range(n_cols):
                    bx = -w * 0.5 + 0.03 + (col + 0.5) * bw
                    std.rbox(f"brick_{row}_{col}", (bw - 0.012, 0.045, bh - 0.012), (bx, -0.04, bz), bev=0.004, mat=base_m, parent=r)
            else:
                hb = bw * 0.5 - 0.012
                std.rbox(f"brick_{row}_L", (hb, 0.045, bh - 0.012), (-w * 0.5 + 0.03 + hb * 0.5, -0.04, bz), bev=0.004, mat=base_m, parent=r)
                for col in range(n_cols - 1):
                    bx = -w * 0.5 + 0.03 + (col + 1.0) * bw
                    std.rbox(f"brick_{row}_{col}", (bw - 0.012, 0.045, bh - 0.012), (bx, -0.04, bz), bev=0.004, mat=base_m, parent=r)
                std.rbox(f"brick_{row}_R", (hb, 0.045, bh - 0.012), (w * 0.5 - 0.03 - hb * 0.5, -0.04, bz), bev=0.004, mat=base_m, parent=r)
        std.rbox("coping", (w + 0.04, d + 0.02, 0.06), (0, 0, h - 0.03), bev=0.006, mat=acc_m, parent=r)
    else:
        # ACP + stone fluted commercial cassette grid (3x3)
        pw = (w - 0.08) / 3.0
        ph = (h - 0.08) / 3.0
        for row in range(3):
            for col in range(3):
                px = -w * 0.5 + 0.04 + (col + 0.5) * pw
                pz = 0.04 + (row + 0.5) * ph
                m = acc_m if (row == 1 and col == 1) else base_m
                std.rbox(f"cassette_{row}_{col}", (pw - 0.018, 0.04, ph - 0.018), (px, -0.04, pz), bev=0.006, mat=m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_cladding("normal_light", -2.8, "plaster", "#EAE6DC", "#8F8B82"),
        build_cladding("warm_indian_lived_in", 0.0, "brick", "#A95B3E", "#C8C0B4"),
        build_cladding("premium_busy", 2.8, "acp", "#2E3338", "#8A6240"),
    ]
    stats = std.finish("facade_cladding_kit", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

