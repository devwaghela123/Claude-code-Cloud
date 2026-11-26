"""Tier 6 Part 2 #21: tv_unit_normal — Low media console + wall/stand 55-65" TV & soundbar (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_variant(name, origin_x, width, tv_w, wood_a, wood_b, body_hex, brass_mat):
    r = std.root(f"tv_unit_normal__{name}", loc=(origin_x, 0, 0))
    wood = craft.make_wood_mat(f"{name}_wood", wood_a, wood_b, rough=0.36)
    body_m = std._principled(f"{name}_body", std._srgb(body_hex), rough=0.40)
    alu = std._principled(f"{name}_alu", std._srgb("#1E2023"), metal=0.82, rough=0.26)
    screen = std._principled(f"{name}_scr", std._srgb("#0B0D10"), rough=0.05)

    depth = 0.42
    leg_h = 0.16
    cab_h = 0.34
    top_z = leg_h + cab_h

    for lx in (-width * 0.44, 0.0, width * 0.44):
        for ly in (-depth * 0.36, depth * 0.36):
            craft.make_tapered_leg(f"leg_{lx:.2f}_{ly:.2f}", 0.022, 0.014,
                                   (lx, ly, leg_h), (lx, ly, 0.0), wood, r, ferrule_mat=brass_mat)

    std.rbox("carcass", (width, depth, cab_h), (0, 0, leg_h + cab_h * 0.5), bev=0.010, mat=wood, parent=r)
    # 3 front compartments: 2 doors + open center media shelf
    cw = (width - 0.06) / 3.0
    for sx in (-cw, cw):
        std.rbox(f"door_{sx:.2f}", (cw - 0.012, 0.020, cab_h - 0.04), (sx, -depth * 0.5 - 0.002, leg_h + cab_h * 0.5),
                 bev=0.004, mat=body_m, parent=r)
        std.cyl(f"pull_{sx:.2f}", 0.008, 0.08, (sx, -depth * 0.5 - 0.016, leg_h + cab_h * 0.5),
                rot=(0, math.pi / 2, 0), mat=brass_mat or alu, parent=r)
    std.rbox("open_bay", (cw - 0.012, depth - 0.04, cab_h - 0.06), (0, -0.01, leg_h + cab_h * 0.5),
             bev=0.004, mat=alu, parent=r)

    # Soundbar on top front
    std.rbox("soundbar", (min(0.95, tv_w * 0.72), 0.085, 0.058), (0, -0.08, top_z + 0.029), bev=0.012, mat=alu, parent=r)

    # Flat-screen TV on Y-stand
    tv_h = tv_w * 0.5625
    for sx in (-tv_w * 0.28, tv_w * 0.28):
        craft.make_tapered_leg(f"tv_foot_{sx:.2f}", 0.012, 0.010, (sx, 0.08, top_z + 0.14), (sx, -0.02, top_z), alu, r)
    std.rbox("tv_bezel", (tv_w, 0.028, tv_h), (0, 0.09, top_z + 0.10 + tv_h * 0.5), bev=0.006, mat=alu, parent=r)
    std.rbox("tv_screen", (tv_w - 0.03, 0.006, tv_h - 0.03), (0, 0.074, top_z + 0.10 + tv_h * 0.5), bev=0.001, mat=screen, parent=r)

    return r


def main():
    std.reset()
    brass = std._principled("tv_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    roots = [
        build_variant("normal_light", -2.5, 1.56, 1.22, "#A47A53", "#815A3A", "#EAE6DF", None),
        build_variant("warm_indian_lived_in", 0.0, 1.76, 1.38, "#7D5232", "#58371E", "#E0D3BF", brass),
        build_variant("premium_busy", 2.5, 1.96, 1.48, "#5D3D26", "#3E2616", "#2B2E32", brass),
    ]
    stats = std.finish("tv_unit_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

