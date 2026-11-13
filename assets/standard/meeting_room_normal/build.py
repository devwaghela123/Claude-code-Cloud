"""Tier 6 Part 2 #28: meeting_room_normal — Oval/boat-shaped conference tables + swivel chairs (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def make_conf_chair(name, loc, rot_z, fab_mat, metal_mat, parent):
    g = bpy.data.objects.new(name, None)
    g.location = loc
    g.rotation_euler = (0, 0, rot_z)
    craft.link_obj(g, parent)
    for i in range(4):
        ang = i * (math.pi / 2) + math.pi / 4
        craft.make_tapered_leg(f"{name}_foot_{i}", 0.015, 0.010, (0, 0, 0.08),
                               (0.24 * math.cos(ang), 0.24 * math.sin(ang), 0.0), metal_mat, g)
    std.cyl(f"{name}_stem", 0.018, 0.34, (0, 0, 0.25), mat=metal_mat, parent=g)
    std.rbox(f"{name}_seat", (0.46, 0.44, 0.065), (0, 0, 0.44), bev=0.024, seg=3, mat=fab_mat, parent=g)
    std.rbox(f"{name}_back", (0.44, 0.055, 0.38), (0, 0.20, 0.66), rot=(-0.10, 0, 0), bev=0.022, seg=3, mat=fab_mat, parent=g)
    return g


def build_variant(name, origin_x, length, n_side, top_a, top_b, chair_hex, metal_hex):
    r = std.root(f"meeting_room_normal__{name}", loc=(origin_x, 0, 0))
    top_m = craft.make_wood_mat(f"{name}_top", top_a, top_b, rough=0.34)
    fab = craft.make_woven_mat(f"{name}_fab", chair_hex, rough=0.85)
    metal = std._principled(f"{name}_met", std._srgb(metal_hex), metal=0.88, rough=0.20)

    # Boat-shaped / rounded oval conference tabletop
    craft.make_organic_slab("table_top", length * 0.5, 0.56, 0.036, (0, 0, 0.74), top_m, r, edge_bevel=0.012, segs=48)
    for px in (-length * 0.28, length * 0.28):
        craft.make_lathe(f"pedestal_{px:.2f}", [
            (0.0, 0.0), (0.24, 0.0), (0.22, 0.025), (0.075, 0.08), (0.075, 0.72), (0.0, 0.72)
        ], segments=28, mat=metal, parent=r, loc=(px, 0, 0), subsurf=1)

    for i in range(n_side):
        cx = -length * 0.32 + i * (length * 0.64 / max(1, n_side - 1)) if n_side > 1 else 0.0
        make_conf_chair(f"ch_f_{i}", (cx, -0.68, 0), math.pi, fab, metal, r)
        make_conf_chair(f"ch_b_{i}", (cx, 0.68, 0), 0.0, fab, metal, r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -3.8, 2.10, 3, "#A47A53", "#815A3A", "#46515C", "#2B2E33"),
        build_variant("warm_indian_lived_in", 0.0, 2.50, 3, "#7D5232", "#58371E", "#7B513D", "#C8CCD0"),
        build_variant("premium_busy", 4.0, 2.80, 4, "#5A3B24", "#3D2514", "#3B4A41", "#C9A154"),
    ]
    stats = std.finish("meeting_room_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

