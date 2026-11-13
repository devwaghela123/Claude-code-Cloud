"""Tier 6 Part 2 #18: dining_normal — 4-seater, 6-seater & round 4-seater dining table + chairs (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_chair(name, loc, rot_z, wood_mat, seat_mat, parent):
    g = bpy.data.objects.new(name, None)
    g.location = loc
    g.rotation_euler = (0, 0, rot_z)
    craft.link_obj(g, parent)

    for lx, ly in [(-0.18, -0.17), (0.18, -0.17), (-0.17, 0.18), (0.17, 0.18)]:
        craft.make_tapered_leg(f"{name}_leg_{lx}_{ly}", 0.018, 0.012, (lx, ly, 0.44), (lx, ly, 0.0), wood_mat, g)
    std.rbox(f"{name}_apron", (0.40, 0.38, 0.028), (0, 0, 0.435), bev=0.008, mat=wood_mat, parent=g)
    std.rbox(f"{name}_seat", (0.42, 0.40, 0.048), (0, 0, 0.462), bev=0.016, seg=3, mat=seat_mat, parent=g)
    # Tapered back stiles + curved wooden backrest rail
    for sx in (-0.17, 0.17):
        craft.make_tapered_leg(f"{name}_stile_{sx}", 0.014, 0.017, (sx, 0.21, 0.83), (sx, 0.18, 0.44), wood_mat, g)
    std.rbox(f"{name}_back", (0.40, 0.030, 0.15), (0, 0.21, 0.76), rot=(-0.08, 0, 0), bev=0.012, seg=3, mat=wood_mat, parent=g)
    return g


def build_variant(name, origin_x, shape, wood_hex_a, wood_hex_b, seat_hex, brass_mat):
    r = std.root(f"dining_normal__{name}", loc=(origin_x, 0, 0))
    wood = craft.make_wood_mat(f"{name}_wood", wood_hex_a, wood_hex_b, rough=0.35)
    seat = craft.make_woven_mat(f"{name}_seat", seat_hex, rough=0.86)

    if shape == "round":
        craft.make_organic_slab("table_top", 0.58, 0.58, 0.035, (0, 0, 0.74), wood, r, edge_bevel=0.012, segs=48)
        for a in (0, 90, 180, 270):
            rad = math.radians(a + 45)
            craft.make_tapered_leg(f"tleg_{a}", 0.026, 0.016,
                                   (0.32 * math.cos(rad), 0.32 * math.sin(rad), 0.73),
                                   (0.42 * math.cos(rad), 0.42 * math.sin(rad), 0.0), wood, r, ferrule_mat=brass_mat)
        for a in (0, 90, 180, 270):
            rad = math.radians(a)
            build_chair(f"chair_{a}", (0.76 * math.cos(rad), 0.76 * math.sin(rad), 0.0), rad - math.pi / 2, wood, seat, r)
    else:
        tw = 1.38 if shape == "rect4" else 1.78
        td = 0.88
        std.rbox("table_top", (tw, td, 0.036), (0, 0, 0.74), bev=0.014, mat=wood, parent=r)
        for lx in (-tw * 0.42, tw * 0.42):
            for ly in (-td * 0.40, td * 0.40):
                craft.make_tapered_leg(f"tleg_{lx:.2f}_{ly:.2f}", 0.028, 0.017,
                                       (lx, ly, 0.725), (lx * 1.04, ly * 1.04, 0.0), wood, r, ferrule_mat=brass_mat)
        xs = [-0.34, 0.34] if shape == "rect4" else [-0.54, 0.0, 0.54]
        for i, cx in enumerate(xs):
            build_chair(f"chair_f_{i}", (cx, -0.62, 0.0), math.pi, wood, seat, r)
            build_chair(f"chair_b_{i}", (cx, 0.62, 0.0), 0.0, wood, seat, r)
    return r


def main():
    std.reset()
    brass = std._principled("dn_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    roots = [
        build_variant("normal_light", -3.2, "rect4", "#A47A53", "#815A3A", "#8C969E", None),
        build_variant("warm_indian_lived_in", 0.0, "rect6", "#7D5232", "#58371E", "#B66F4D", brass),
        build_variant("premium_busy", 3.2, "round", "#63412A", "#442A19", "#5C7164", brass),
    ]
    stats = std.finish("dining_normal", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

