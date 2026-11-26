"""Tier 6 Part 4 #80: designer_lighting — Sculptural Chandelier, Arched Floor Lamp & Table Lamp Trio."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

BRASS = std._principled("DLBrass", std._srgb("#C99E48"), metal=0.92, rough=0.22)
BRONZE = std._principled("DLBronze", std._srgb("#4A3A2C"), metal=0.88, rough=0.28)
BLACK_MTL = std._principled("DLBlk", std._srgb("#1C1F24"), metal=0.80, rough=0.32)
TRAVERTINE = std._principled("DLTrav", std._srgb("#D8CBB8"), metal=0.0, rough=0.38)
MARBLE_BLK = std._principled("DLMarbBlk", std._srgb("#1E2228"), metal=0.05, rough=0.24)


def make_emissive(name, hex_col, strength=3.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    r, g, b = std._srgb(hex_col)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Emission Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


GLOW_COOL = make_emissive("DLGlowCool", "#FFF6E8", 3.2)
GLOW_WARM = make_emissive("DLGlowWarm", "#FFE1B0", 3.6)
GLOW_AMBER = make_emissive("DLGlowAmb", "#FFD08A", 4.0)


def swept_curve(name, pts, radius, mat, parent, res=24):
    cd = bpy.data.curves.new(f"{name}_c", type="CURVE")
    cd.dimensions = "3D"
    cd.resolution_u = res
    cd.bevel_depth = radius
    cd.bevel_resolution = 5
    sp = cd.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    sp.use_endpoint_u = True
    obj = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(mat)
    return obj


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    metal_m = BRONZE if mode == "warm" else (BLACK_MTL if mode == "premium" else BRASS)
    stone_m = MARBLE_BLK if mode == "premium" else TRAVERTINE
    glow_m = GLOW_AMBER if mode == "warm" else (GLOW_WARM if mode == "premium" else GLOW_COOL)

    # 1. Arched sculptural floor lamp (left)
    craft.make_lathe("fl_base", [
        (0.0, 0.0), (0.22, 0.0), (0.22, 0.05), (0.18, 0.07), (0.04, 0.08), (0.0, 0.08),
    ], 36, stone_m, root, loc=(-0.75, 0.0, 0.0))
    std.cyl("fl_collar", 0.032, 0.06, loc=(-0.75, 0.0, 0.08), mat=metal_m, parent=root)
    swept_curve("fl_arch", [
        (-0.75, 0.0, 0.12), (-0.75, 0.0, 1.35), (-0.52, 0.0, 2.02),
        (-0.12, 0.0, 2.18), (0.12, 0.0, 1.98),
    ], 0.015, metal_m, root)
    craft.make_lathe("fl_shade", [
        (0.025, 0.0), (0.04, 0.05), (0.18, 0.04), (0.21, -0.10),
        (0.19, -0.11), (0.15, 0.02), (0.02, 0.02),
    ], 36, metal_m, root, loc=(0.12, 0.0, 1.95))
    craft.make_lathe("fl_diffuser", [
        (0.0, -0.09), (0.16, -0.09), (0.14, 0.0), (0.0, 0.0),
    ], 28, glow_m, root, loc=(0.12, 0.0, 1.95))

    # 2. Tiered halo ring pendant chandelier (center)
    std.cyl("pend_canopy", 0.12, 0.04, loc=(0.0, 0.0, 2.52), mat=metal_m, parent=root)
    std.cyl("pend_stem", 0.012, 0.55, loc=(0.0, 0.0, 2.25), mat=metal_m, parent=root)
    rings = [(0.52, 1.88), (0.36, 1.68), (0.22, 1.50)]
    for idx, (rad, zc) in enumerate(rings):
        tilt = 0.08 * (1 if idx % 2 == 0 else -1)
        std.torus(f"ring_mtl_{idx}", rad, 0.016, loc=(0.0, 0.0, zc), rot=(tilt, 0.0, 0.0), mat=metal_m, parent=root)
        std.torus(f"ring_glow_{idx}", rad - 0.014, 0.011, loc=(0.0, 0.0, zc - 0.008), rot=(tilt, 0.0, 0.0), mat=glow_m, parent=root)
        for si in range(3):
            ang = si * (2 * math.pi / 3.0) + idx * 0.5
            px, py = rad * math.cos(ang), rad * math.sin(ang)
            swept_curve(f"susp_{idx}_{si}", [(0.0, 0.0, 2.50), (px * 0.5, py * 0.5, 2.15), (px, py, zc)], 0.004, metal_m, root, res=12)

    # 3. Sculpted alabaster & brass table lamp on travertine plinth (right)
    craft.make_lathe("plinth_ped", [
        (0.0, 0.0), (0.26, 0.0), (0.26, 0.04), (0.18, 0.08),
        (0.16, 0.72), (0.24, 0.76), (0.24, 0.80), (0.0, 0.80),
    ], 36, stone_m, root, loc=(0.82, 0.0, 0.0))
    craft.make_lathe("tl_base", [
        (0.0, 0.0), (0.10, 0.0), (0.12, 0.14), (0.06, 0.28), (0.04, 0.34), (0.0, 0.34),
    ], 32, metal_m, root, loc=(0.82, 0.0, 0.80))
    craft.make_lathe("tl_dome", [
        (0.0, 0.0), (0.18, 0.0), (0.19, 0.10), (0.13, 0.20), (0.0, 0.22),
    ], 36, glow_m, root, loc=(0.82, 0.0, 1.06))
    std.torus("tl_finial", 0.03, 0.008, loc=(0.82, 0.0, 1.28), mat=metal_m, parent=root)
    return root


roots = [
    build_variant("designer_lighting_normal_light", -4.2, "normal"),
    build_variant("designer_lighting_warm_indian_lived_in", 0.0, "warm"),
    build_variant("designer_lighting_premium_busy", 4.2, "premium"),
]
info = std.finish("designer_lighting", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

