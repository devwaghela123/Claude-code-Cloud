"""Tier 6 Part 1 #12: compound_and_landscape — Compound boundary wall, MS sliding gate, stone coping, planter & bollard."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_compound(name, origin_x, wall_hex, metal_hex, pave_hex):
    r = std.root(f"compound_and_landscape__{name}", loc=(origin_x, 0, 0))
    wall_m = std._principled(f"{name}_wall", std._srgb(wall_hex), rough=0.65)
    metal_m = std._principled(f"{name}_met", std._srgb(metal_hex), metal=0.82, rough=0.28)
    pave_m = std._principled(f"{name}_pave", std._srgb(pave_hex), rough=0.55)
    soil_m = std._principled(f"{name}_soil", std._srgb("#3B2B1E"), rough=0.92)
    leaf_m = std._principled(f"{name}_leaf", std._srgb("#3C6E42"), rough=0.55)

    # Interlocking paver base + boundary wall + stone coping + piers
    std.rbox("paving", (3.00, 1.35, 0.06), (0, 0, 0.03), bev=0.005, mat=pave_m, parent=r)
    std.rbox("wall_L", (1.20, 0.22, 1.50), (-0.85, 0.30, 0.06 + 0.75), bev=0.006, mat=wall_m, parent=r)
    std.rbox("coping_L", (1.24, 0.28, 0.05), (-0.85, 0.30, 1.58), bev=0.006, mat=pave_m, parent=r)
    for px in (-0.20, 1.30):
        std.rbox(f"pier_{px:.2f}", (0.32, 0.32, 1.78), (px, 0.30, 0.06 + 0.89), bev=0.008, mat=wall_m, parent=r)
        std.rbox(f"pier_cap_{px:.2f}", (0.38, 0.38, 0.06), (px, 0.30, 1.87), bev=0.008, mat=pave_m, parent=r)

    # MS/timber compound gate
    std.rbox("gate_frame", (1.24, 0.05, 1.48), (0.55, 0.30, 0.06 + 0.76), bev=0.005, mat=metal_m, parent=r)
    for i in range(7):
        gx = 0.02 + i * 0.175
        std.rbox(f"gate_bar_{i}", (0.03, 0.025, 1.36), (gx, 0.30, 0.82), bev=0.004, mat=metal_m, parent=r)

    # Built-in masonry planter box with sculpted foliage mounds
    std.rbox("planter_box", (1.05, 0.42, 0.45), (-0.85, -0.15, 0.06 + 0.225), bev=0.008, mat=wall_m, parent=r)
    std.rbox("soil", (0.95, 0.32, 0.05), (-0.85, -0.15, 0.48), bev=0.004, mat=soil_m, parent=r)
    for bx in (-1.12, -0.85, -0.58):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.16, location=(bx, -0.15, 0.62))
        s = bpy.context.active_object
        s.name = f"shrub_{bx:.2f}"
        s.scale = (1.0, 0.9, 0.85)
        s.data.materials.append(leaf_m)
        bpy.ops.object.shade_smooth()
        craft.link_obj(s, r)

    # Landscape bollard light
    std.cyl("bollard", 0.055, 0.65, (1.30, -0.25, 0.06 + 0.325), mat=metal_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_compound("normal_light", -3.6, "#E2DFD7", "#2B2E33", "#9F9C96"),
        build_compound("warm_indian_lived_in", 0.0, "#DFD0BE", "#6A472D", "#A89078"),
        build_compound("premium_busy", 3.6, "#3C4045", "#1E2023", "#505458"),
    ]
    stats = std.finish("compound_and_landscape", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

