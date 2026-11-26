"""Tier 6 Part 2 #27: office_chairs — Mesh task chair, executive high-back & visitor sled chair (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_chair(name, origin_x, style, fab_hex, metal_hex):
    r = std.root(f"office_chairs__{name}", loc=(origin_x, 0, 0))
    fab = craft.make_woven_mat(f"{name}_fab", fab_hex, rough=0.84)
    metal = std._principled(f"{name}_met", std._srgb(metal_hex), metal=0.88, rough=0.22)
    dark = std._principled(f"{name}_dark", std._srgb("#1E2023"), rough=0.40)

    if style == "visitor":
        # Chrome sled-base visitor chair
        for sx in (-0.23, 0.23):
            std.cyl(f"sled_bot_{sx}", 0.012, 0.48, (sx, 0.0, 0.012), rot=(math.pi / 2, 0, 0), mat=metal, parent=r)
            std.cyl(f"sled_leg_{sx}", 0.012, 0.44, (sx, -0.22, 0.23), mat=metal, parent=r)
            std.cyl(f"sled_arm_{sx}", 0.012, 0.22, (sx, -0.02, 0.55), mat=metal, parent=r)
            std.rbox(f"arm_pad_{sx}", (0.045, 0.26, 0.022), (sx, -0.02, 0.66), bev=0.008, mat=dark, parent=r)
        std.rbox("seat", (0.48, 0.46, 0.07), (0, 0, 0.45), bev=0.025, seg=4, mat=fab, parent=r)
        std.rbox("back", (0.46, 0.06, 0.42), (0, 0.22, 0.72), rot=(-0.10, 0, 0), bev=0.025, seg=4, mat=fab, parent=r)
        std.rbox("sled_spine", (0.045, 0.020, 0.34), (0, 0.23, 0.56), rot=(-0.10, 0, 0), bev=0.005, mat=metal, parent=r)
        std.cyl("sled_cross", 0.012, 0.46, (0, 0.0, 0.41), rot=(0, math.pi / 2, 0), mat=metal, parent=r)
    else:
        # 5-star caster base + gas lift
        for i in range(5):
            ang = i * (2 * math.pi / 5)
            craft.make_tapered_leg(f"star_{i}", 0.018, 0.012,
                                   (0, 0, 0.11), (0.28 * math.cos(ang), 0.28 * math.sin(ang), 0.05), metal, r)
            std.cyl(f"caster_{i}", 0.025, 0.024, (0.28 * math.cos(ang), 0.28 * math.sin(ang), 0.025),
                    rot=(math.pi / 2, 0, ang), mat=dark, parent=r)
        std.cyl("gas_lift", 0.022, 0.32, (0, 0, 0.26), mat=dark, parent=r)
        std.rbox("seat", (0.50, 0.48, 0.08), (0, 0, 0.45), bev=0.030, seg=4, mat=fab, parent=r)
        back_h = 0.56 if style == "task" else 0.72
        std.rbox("back", (0.46, 0.06, back_h), (0, 0.22, 0.48 + back_h * 0.5),
                 rot=(-0.10, 0, 0), bev=0.026, seg=4, mat=fab, parent=r)
        if style == "exec":
            std.rbox("headrest", (0.28, 0.055, 0.14), (0, 0.25, 1.24), rot=(0.1, 0, 0), bev=0.022, seg=3, mat=fab, parent=r)
        for sx in (-0.26, 0.26):
            std.rbox(f"arm_t_{sx}", (0.025, 0.035, 0.20), (sx, 0.0, 0.54), bev=0.006, mat=dark, parent=r)
            std.rbox(f"arm_p_{sx}", (0.055, 0.24, 0.025), (sx, -0.02, 0.65), bev=0.010, mat=dark, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_chair("normal_light", -1.5, "task", "#2B2E33", "#25282C"),
        build_chair("warm_indian_lived_in", 0.0, "exec", "#5D4536", "#D0D4D8"),
        build_chair("premium_busy", 1.5, "visitor", "#3E4D45", "#D6DADF"),
    ]
    stats = std.finish("office_chairs", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

