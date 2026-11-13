#!/usr/bin/env python3
"""
STD_dress_plants — Curated Indian-plausible architectural plant pack (#143, Tier 5 B4).
3 variants:
  1. areca_palm_brass_planter
  2. snake_plant_ceramic_pot
  3. fiddle_leaf_terracotta_pot
"""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "_lib")))
import std

def make_mats():
    return {
        "brass": std._principled("MAT_plant_brass", (0.76, 0.56, 0.22), rough=0.28, metal=0.88),
        "ceramic": std._principled("MAT_plant_ceramic", (0.88, 0.87, 0.84), rough=0.22),
        "terracotta": std._principled("MAT_plant_terracotta", (0.64, 0.31, 0.19), rough=0.78),
        "soil": std._principled("MAT_plant_soil", (0.14, 0.10, 0.07), rough=0.95),
        "stem": std._principled("MAT_plant_stem", (0.20, 0.36, 0.14), rough=0.62),
        "leaf_bright": std._principled("MAT_plant_leaf_bright", (0.16, 0.42, 0.14), rough=0.45),
        "leaf_deep": std._principled("MAT_plant_leaf_deep", (0.10, 0.30, 0.11), rough=0.48),
        "leaf_varieg": std._principled("MAT_plant_leaf_varieg", (0.28, 0.48, 0.16), rough=0.42),
        "stand": std._principled("MAT_plant_stand", (0.14, 0.14, 0.16), rough=0.45, metal=0.75),
    }

def build_areca_palm(x_off, M):
    root = std.root("dress_plants__areca_palm_brass_planter", loc=(x_off, 0, 0))
    # Brass drum planter + stand
    std.cyl("v1_pot", 0.19, 0.38, (0, 0, 0.23), mat=M["brass"], parent=root, verts=24)
    std.cyl("v1_soil", 0.175, 0.03, (0, 0, 0.405), mat=M["soil"], parent=root, verts=20)
    for i in range(4):
        ang = i * math.pi * 0.5 + math.pi * 0.25
        std.rbox(f"v1_leg_{i}", (0.022, 0.022, 0.14), (0.17 * math.cos(ang), 0.17 * math.sin(ang), 0.07),
                 mat=M["stand"], parent=root, bev=0.002)
    # 7 arching canes with frond leaflets
    for c in range(7):
        ang = c * (2 * math.pi / 7.0) + 0.2
        r0 = 0.035 if c > 0 else 0.0
        tilt = 0.18 + 0.08 * (c % 3)
        h_cane = 0.72 + 0.14 * (c % 2)
        cx, cy = r0 * math.cos(ang), r0 * math.sin(ang)
        std.cyl(f"v1_cane_{c}", 0.011, h_cane,
                (cx + 0.08 * math.cos(ang), cy + 0.08 * math.sin(ang), 0.40 + h_cane * 0.45),
                mat=M["stem"], parent=root, rot=(tilt * math.sin(ang), -tilt * math.cos(ang), 0), verts=8)
        # Frond leaflets fanning outward
        for f in range(5):
            fang = ang + (f - 2) * 0.18
            fz = 0.85 + 0.09 * f
            fr = 0.18 + 0.06 * f
            std.rbox(f"v1_leaf_{c}_{f}", (0.28, 0.045, 0.004),
                     (cx + fr * math.cos(fang), cy + fr * math.sin(fang), fz),
                     mat=M["leaf_bright"] if f % 2 == 0 else M["leaf_deep"],
                     parent=root, rot=(0.0, 0.35 + 0.06 * f, fang), bev=0.001)
    return root

def build_snake_plant(x_off, M):
    root = std.root("dress_plants__snake_plant_ceramic_pot", loc=(x_off, 0, 0))
    std.cyl("v2_pot", 0.16, 0.34, (0, 0, 0.17), mat=M["ceramic"], parent=root, verts=24)
    std.cyl("v2_soil", 0.145, 0.025, (0, 0, 0.33), mat=M["soil"], parent=root, verts=20)
    # Upright sword leaves (Sansevieria)
    for i in range(11):
        ang = i * (2 * math.pi / 11.0)
        rad = 0.03 + 0.055 * (i % 3) * 0.5
        h = 0.42 + 0.18 * ((i * 3) % 4) / 3.0
        w = 0.052 + 0.012 * (i % 2)
        tilt = 0.06 + 0.06 * (i % 3)
        std.rbox(f"v2_blade_{i}", (0.007, w, h),
                 (rad * math.cos(ang), rad * math.sin(ang), 0.33 + h * 0.46),
                 mat=M["leaf_varieg"] if i % 2 == 0 else M["leaf_deep"],
                 parent=root, rot=(tilt * math.sin(ang), -tilt * math.cos(ang), ang), bev=0.002)
    return root

def build_fiddle_leaf(x_off, M):
    root = std.root("dress_plants__fiddle_leaf_terracotta_pot", loc=(x_off, 0, 0))
    std.cyl("v3_pot", 0.18, 0.36, (0, 0, 0.18), mat=M["terracotta"], parent=root, verts=24)
    std.cyl("v3_rim", 0.195, 0.045, (0, 0, 0.34), mat=M["terracotta"], parent=root, verts=24)
    std.cyl("v3_soil", 0.165, 0.025, (0, 0, 0.35), mat=M["soil"], parent=root, verts=20)
    # Main trunk + 2 forks
    std.cyl("v3_trunk", 0.022, 0.68, (0, 0, 0.68), mat=M["stem"], parent=root, verts=10)
    std.cyl("v3_branch_l", 0.014, 0.38, (-0.09, 0.02, 1.08), mat=M["stem"], parent=root, rot=(0.1, -0.45, 0), verts=8)
    std.cyl("v3_branch_r", 0.014, 0.36, (0.09, -0.02, 1.06), mat=M["stem"], parent=root, rot=(-0.1, 0.42, 0), verts=8)
    # Broad fiddle leaves
    for i in range(14):
        ang = i * (2 * math.pi / 7.0) + (0.3 if i >= 7 else 0.0)
        z = 0.88 + (i // 2) * 0.075
        rad = 0.14 + 0.04 * (i % 2)
        std.rbox(f"v3_leaf_{i}", (0.20, 0.13, 0.006),
                 (rad * math.cos(ang), rad * math.sin(ang), z),
                 mat=M["leaf_deep"] if i % 2 == 0 else M["leaf_bright"],
                 parent=root, rot=(0.0, 0.25, ang), bev=0.002)
    return root

def main():
    std.reset()
    M = make_mats()
    roots = [
        build_areca_palm(-1.4, M),
        build_snake_plant(0.0, M),
        build_fiddle_leaf(1.4, M),
    ]
    st = std.finish("dress_plants", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 14)), extra_dist=1.15)
    print(f"FINISHED dress_plants: {st}")

if __name__ == "__main__":
    main()

