"""Tier 6 Part 2 #22: modular_kitchen_normal — Straight, L-shape & parallel modular kitchen with sink, hob & chimney (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_variant(name, origin_x, length, has_l, lower_hex, upper_hex, stone_hex, brass_mat):
    r = std.root(f"modular_kitchen_normal__{name}", loc=(origin_x, 0, 0))
    lower_m = std._principled(f"{name}_low", std._srgb(lower_hex), rough=0.38)
    upper_m = std._principled(f"{name}_upp", std._srgb(upper_hex), rough=0.36)
    stone = std._principled(f"{name}_stone", std._srgb(stone_hex), rough=0.22)
    steel = std._principled(f"{name}_steel", std._srgb("#CFD3D7"), metal=0.92, rough=0.16)
    glass = std._principled(f"{name}_glass", std._srgb("#14171A"), rough=0.08)

    depth = 0.62
    base_h = 0.82
    top_t = 0.035

    # Kickplate + base cabinets + stone counter
    std.rbox("kick", (length - 0.04, depth - 0.08, 0.10), (0, 0.02, 0.05), bev=0.004, mat=glass, parent=r)
    std.rbox("base_cab", (length, depth - 0.02, base_h - 0.10), (0, 0.01, 0.10 + (base_h - 0.10) * 0.5), bev=0.006, mat=lower_m, parent=r)
    std.rbox("counter", (length + 0.02, depth + 0.02, top_t), (0, 0, base_h + top_t * 0.5), bev=0.008, mat=stone, parent=r)

    n_bays = max(3, int(round(length / 0.60)))
    bw = (length - 0.04) / n_bays
    for i in range(n_bays):
        bx = -length * 0.5 + 0.02 + (i + 0.5) * bw
        std.rbox(f"door_{i}", (bw - 0.01, 0.018, base_h - 0.14), (bx, -depth * 0.5 + 0.005, 0.10 + (base_h - 0.10) * 0.5),
                 bev=0.004, mat=lower_m, parent=r)
        std.cyl(f"pull_{i}", 0.006, 0.14, (bx, -depth * 0.5 - 0.012, base_h - 0.09),
                rot=(0, math.pi / 2, 0), mat=brass_mat or steel, parent=r)

    if has_l:
        # L-return peninsula on right
        std.rbox("l_base", (0.62, 1.10, base_h - 0.10), (length * 0.5 - 0.31, -0.55 - depth * 0.5 + 0.01, 0.10 + (base_h - 0.10) * 0.5),
                 bev=0.006, mat=lower_m, parent=r)
        std.rbox("l_counter", (0.64, 1.12, top_t), (length * 0.5 - 0.31, -0.55 - depth * 0.5, base_h + top_t * 0.5),
                 bev=0.008, mat=stone, parent=r)

    # Sink + gooseneck faucet (left)
    sx = -length * 0.25
    std.rbox("sink_basin", (0.52, 0.42, 0.012), (sx, -0.02, base_h + top_t + 0.002), bev=0.004, mat=steel, parent=r)
    std.cyl("faucet_post", 0.014, 0.22, (sx, 0.22, base_h + top_t + 0.11), mat=brass_mat or steel, parent=r)
    std.torus("faucet_arc", 0.08, 0.010, (sx, 0.14, base_h + top_t + 0.22), rot=(0, math.pi / 2, 0), mat=brass_mat or steel, parent=r)

    # 3-burner glass hob (right)
    hx = length * 0.20 if not has_l else 0.0
    std.rbox("hob_glass", (0.64, 0.46, 0.014), (hx, -0.02, base_h + top_t + 0.007), bev=0.005, mat=glass, parent=r)
    for bx_off, by_off, br in [(-0.18, -0.08, 0.075), (0.0, 0.08, 0.09), (0.18, -0.08, 0.065)]:
        std.torus(f"burner_{bx_off}", br, 0.008, (hx + bx_off, -0.02 + by_off, base_h + top_t + 0.02), mat=steel, parent=r)

    # Wall chimney hood above hob
    std.rbox("hood_canopy", (0.72, 0.48, 0.07), (hx, 0.06, 1.56), bev=0.012, mat=steel, parent=r)
    std.rbox("hood_duct", (0.26, 0.24, 0.65), (hx, 0.18, 1.92), bev=0.006, mat=steel, parent=r)

    # Upper cabinets flanking hood (clear of hood_canopy at hx - 0.36)
    u_left = -length * 0.5 + 0.02
    u_right = hx - 0.40
    uw = max(0.50, u_right - u_left)
    ux = (u_left + u_right) * 0.5
    std.rbox("upper_left", (uw, 0.34, 0.68), (ux, 0.13, 1.76), bev=0.006, mat=upper_m, parent=r)
    n_ub = max(2, int(round(uw / 0.45)))
    ubw = (uw - 0.02) / n_ub
    for i in range(n_ub):
        ubx = u_left + 0.01 + (i + 0.5) * ubw
        std.rbox(f"udoor_{i}", (ubw - 0.008, 0.016, 0.65), (ubx, 0.13 - 0.175, 1.76), bev=0.004, mat=upper_m, parent=r)
        std.cyl(f"upull_{i}", 0.005, 0.11, (ubx, 0.13 - 0.19, 1.49), rot=(0, math.pi / 2, 0), mat=brass_mat or steel, parent=r)

    return r


def main():
    std.reset()
    brass = std._principled("mk_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    roots = [
        build_variant("normal_light", -3.6, 2.40, False, "#7E8C8D", "#F0EDE6", "#ECEAE4", None),
        build_variant("warm_indian_lived_in", 0.0, 2.60, True, "#7D5232", "#EFE6D8", "#2B2D2F", brass),
        build_variant("premium_busy", 3.8, 2.80, True, "#2F3D39", "#E8E4DC", "#F4F2ED", brass),
    ]
    stats = std.finish("modular_kitchen_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

