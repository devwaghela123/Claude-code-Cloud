"""Tier 6 Part 2 #16: sofa_normal — 3-seater fabric sofa, L-sectional & 2-seater loveseat (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_sofa(name, origin_x, width, has_chaise, fabric_hex, accent_hex, brass_mat):
    r = std.root(f"sofa_normal__{name}", loc=(origin_x, 0, 0))
    fab = craft.make_woven_mat(f"{name}_fab", fabric_hex, rough=0.88)
    acc = craft.make_woven_mat(f"{name}_acc", accent_hex, rough=0.86)
    wood = craft.make_wood_mat(f"{name}_wood", "#7B5335", "#573720", rough=0.38)

    depth = 0.88
    leg_h = 0.16
    deck_z = leg_h + 0.08

    # Tapered legs with optional brass ferrules
    lx_list = [-width * 0.45, 0.0, width * 0.45] if width > 1.8 else [-width * 0.44, width * 0.44]
    for lx in lx_list:
        for ly in (-depth * 0.40, depth * 0.40):
            craft.make_tapered_leg(f"leg_{lx:.2f}_{ly:.2f}", 0.026, 0.016,
                                   (lx, ly, leg_h), (lx, ly, 0.0), wood, r, ferrule_mat=brass_mat)

    # Exposed wood plinth rail + upholstered deck
    std.rbox("plinth_trim", (width, depth - 0.04, 0.045), (0, 0, leg_h + 0.022), bev=0.012, mat=wood, parent=r)
    std.rbox("deck", (width - 0.02, depth - 0.06, 0.11), (0, 0, leg_h + 0.095), bev=0.030, mat=fab, parent=r)

    # Tailored sculpted armrests (deep bevel)
    arm_w = 0.15
    for sx in (-1, 1):
        ax = sx * (width * 0.5 - arm_w * 0.5)
        std.rbox(f"arm_{sx}", (arm_w, depth - 0.04, 0.40), (ax, 0, leg_h + 0.31), bev=0.045, seg=4, mat=fab, parent=r)

    # Tailored backrest frame
    inner_w = width - 2 * arm_w
    std.rbox("back_frame", (width - 0.02, 0.16, 0.52), (0, depth * 0.40, leg_h + 0.37), bev=0.040, seg=4, mat=fab, parent=r)

    # Seat & back cushions
    n_cush = 3 if width > 1.8 else 2
    cw = inner_w / n_cush - 0.014
    for i in range(n_cush):
        cx = -inner_w * 0.5 + (i + 0.5) * (inner_w / n_cush)
        is_chaise = has_chaise and i == n_cush - 1
        c_len = 1.48 if is_chaise else (depth - 0.18)
        cy = -0.36 if is_chaise else -0.04
        if is_chaise:
            std.rbox("chaise_plinth", (cw + 0.02, 0.72, 0.045), (cx, -0.74, leg_h + 0.022), bev=0.012, mat=wood, parent=r)
            std.rbox("chaise_deck", (cw + 0.01, 0.70, 0.11), (cx, -0.74, leg_h + 0.095), bev=0.030, mat=fab, parent=r)
            for clx in (cx - cw * 0.38, cx + cw * 0.38):
                craft.make_tapered_leg(f"cleg_{clx:.2f}", 0.026, 0.016,
                                       (clx, -1.03, leg_h), (clx, -1.03, 0.0), wood, r, ferrule_mat=brass_mat)
        std.rbox(f"seat_{i}", (cw, c_len, 0.13), (cx, cy, deck_z + 0.125), bev=0.040, seg=4, mat=fab, parent=r)
        std.rbox(f"back_cush_{i}", (cw - 0.01, 0.15, 0.38), (cx, depth * 0.25, deck_z + 0.34),
                 rot=(0.12, 0, 0), bev=0.045, seg=4, mat=fab, parent=r)

    # Plush sculpted throw pillows at corners
    craft.make_pillow_cushion("throw_L", 0.38, 0.14, 0.38, (-inner_w * 0.41, 0.10, deck_z + 0.33), (0.20, 0.12, 0.32), acc, r)
    craft.make_pillow_cushion("throw_R", 0.38, 0.14, 0.38, (inner_w * 0.41, 0.10, deck_z + 0.33), (0.20, -0.12, -0.32), acc, r)

    return r


def main():
    std.reset()
    brass = std._principled("sn_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    roots = [
        build_sofa("normal_light", -2.8, 2.08, False, "#9DA4A8", "#5E7282", None),
        build_sofa("warm_indian_lived_in", 0.0, 2.18, True, "#C9A679", "#A8553A", brass),
        build_sofa("premium_busy", 2.8, 1.62, False, "#4B5D52", "#D4B475", brass),
    ]
    stats = std.finish("sofa_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
