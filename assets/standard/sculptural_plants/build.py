"""Tier 6 Part 4 #79: sculptural_plants — Tall Architectural Plants in Fluted Stone & Brass Pots."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

TRAVERTINE = std._principled("SPTrav", std._srgb("#D8CBB8"), metal=0.0, rough=0.38)
OBSIDIAN = std._principled("SPObs", std._srgb("#1E2228"), metal=0.10, rough=0.28)
BRASS = std._principled("SPBrass", std._srgb("#C99E48"), metal=0.90, rough=0.22)
SOIL = std._principled("SPSoil", std._srgb("#3B2B20"), metal=0.0, rough=0.90)
TRUNK = std._principled("SPTrunk", std._srgb("#5E4330"), metal=0.0, rough=0.65)
LEAF_A = std._principled("SPLeafA", std._srgb("#2D5A3C"), metal=0.0, rough=0.45)
LEAF_B = std._principled("SPLeafB", std._srgb("#4A6B48"), metal=0.0, rough=0.48)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    pot_m = OBSIDIAN if mode == "premium" else TRAVERTINE
    leaf_m = LEAF_B if mode == "warm" else LEAF_A

    # Lathe-turned architectural planter pot + brass collar
    craft.make_lathe("pot", [
        (0.0, 0.0), (0.20, 0.0), (0.28, 0.25), (0.29, 0.48),
        (0.26, 0.56), (0.23, 0.56), (0.21, 0.48), (0.0, 0.48),
    ], 36, pot_m, root, loc=(0, 0, 0))
    std.torus("pot_collar", 0.285, 0.010, loc=(0, 0, 0.46), mat=BRASS, parent=root)
    std.cyl("soil", 0.22, 0.04, loc=(0, 0, 0.48), mat=SOIL, parent=root)

    # Swept organic branching trunks + sculpted canopy clusters
    branches = [
        [(0, 0, 0.48), (0.04, 0.02, 0.92), (-0.06, -0.04, 1.38), (0.02, 0.04, 1.72)],
        [(0, 0, 0.65), (-0.12, 0.08, 1.15), (-0.24, 0.14, 1.48)],
        [(0, 0, 0.80), (0.14, -0.08, 1.24), (0.26, -0.14, 1.56)],
    ]
    for bi, pts in enumerate(branches):
        curve_data = bpy.data.curves.new(f"br_{bi}_c", type="CURVE")
        curve_data.dimensions = "3D"
        curve_data.bevel_depth = 0.022 if bi == 0 else 0.015
        curve_data.bevel_resolution = 4
        spline = curve_data.splines.new("NURBS")
        spline.points.add(len(pts) - 1)
        for i, (x, y, z) in enumerate(pts):
            spline.points[i].co = (x, y, z, 1.0)
        spline.use_endpoint_u = True
        spline.order_u = min(4, len(pts))
        bo = bpy.data.objects.new(f"branch_{bi}", curve_data)
        bo.data.materials.append(TRUNK)
        bpy.context.scene.collection.objects.link(bo)
        bo.parent = root

        # Canopy leaf clusters around tip
        tx, ty, tz = pts[-1]
        for li in range(5):
            a = 2 * math.pi * li / 5 + bi
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(tx + math.cos(a) * 0.12, ty + math.sin(a) * 0.12, tz + (li % 2) * 0.08))
            lf = bpy.context.active_object
            lf.name = f"canopy_{bi}_{li}"
            lf.scale = (1.15, 0.95, 0.65)
            lf.data.materials.append(leaf_m)
            lf.parent = root
    return root


roots = [
    build_variant("sculptural_plants_normal_light", -2.8, "normal"),
    build_variant("sculptural_plants_warm_indian_lived_in", 0.0, "warm"),
    build_variant("sculptural_plants_premium_busy", 2.8, "premium"),
]

info = std.finish("sculptural_plants", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

