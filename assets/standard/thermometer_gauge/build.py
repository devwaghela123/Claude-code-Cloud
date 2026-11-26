"""Tier 6 Part 5 #86: thermometer_gauge — Sculpted 3D glass & metal thermometer with mercury column & tick scale."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_thermo(name, origin_x, body_hex, merc_hex, fill_frac):
    r = std.root(f"thermometer_gauge__{name}", loc=(origin_x, 0, 0))
    body_m = std._principled(f"{name}_body", std._srgb(body_hex), metal=0.65, rough=0.26)
    merc_m = std._principled(f"{name}_merc", std._srgb(merc_hex), rough=0.14)
    glass_m = craft.make_glass_mat(f"{name}_gl", "#E6F4FA")
    tick_m = std._principled(f"{name}_tick", std._srgb("#22252A"), rough=0.35)

    # Backplate + stand + bulb + glass tube + mercury column
    std.rbox("stand", (0.36, 0.24, 0.04), (0, 0, 0.02), bev=0.008, mat=body_m, parent=r)
    std.rbox("plate", (0.28, 0.04, 0.96), (0, 0.02, 0.50), bev=0.018, seg=3, mat=body_m, parent=r)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=0.085, location=(0, -0.02, 0.16))
    bulb = bpy.context.active_object
    bulb.name = "bulb"
    bulb.data.materials.append(merc_m)
    bpy.ops.object.shade_smooth()
    craft.link_obj(bulb, r)

    std.cyl("tube_glass", 0.036, 0.72, (0, -0.02, 0.56), mat=glass_m, parent=r)
    mh = 0.66 * fill_frac
    std.cyl("mercury", 0.020, mh, (0, -0.02, 0.20 + mh * 0.5), mat=merc_m, parent=r)

    for i in range(9):
        tz = 0.26 + i * 0.075
        w = 0.055 if i % 2 == 0 else 0.032
        std.rbox(f"tick_{i}", (w, 0.015, 0.008), (0.075, -0.004, tz), bev=0.002, mat=tick_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_thermo("normal_light", -1.8, "#E4E6E8", "#2E86DE", 0.45),
        build_thermo("warm_indian_lived_in", 0.0, "#EFE5D4", "#D94826", 0.85),
        build_thermo("premium_busy", 1.8, "#25292E", "#D4AF63", 0.68),
    ]
    stats = std.finish("thermometer_gauge", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

