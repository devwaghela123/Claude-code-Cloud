#!/usr/bin/env python3
"""
STD_rig_light_interior_evening — Interior evening lighting rig modules (#127, Tier 5 B3).
Practicals + warm 2700K downlights + exterior blue-hour window portal + calibration plinth.
"""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "_lib")))
import std

def make_mats():
    return {
        "wall": std._principled("MAT_eve_wall", (0.76, 0.74, 0.71), rough=0.82),
        "floor": std._principled("MAT_eve_floor", (0.34, 0.25, 0.18), rough=0.42),
        "dark_trim": std._principled("MAT_eve_trim", (0.12, 0.13, 0.15), rough=0.40, metal=0.65),
        "brass": std._principled("MAT_eve_brass", (0.78, 0.58, 0.24), rough=0.28, metal=0.88),
        "warm_2700": std._principled("MAT_eve_warm_2700k", (1.0, 0.72, 0.36), rough=0.2, emis=(1.0, 0.70, 0.32), emis_s=8.0),
        "amber_prac": std._principled("MAT_eve_amber_prac", (1.0, 0.62, 0.24), rough=0.25, emis=(1.0, 0.58, 0.20), emis_s=5.5),
        "blue_hour": std._principled("MAT_eve_blue_hour", (0.14, 0.30, 0.68), rough=0.15, emis=(0.16, 0.36, 0.85), emis_s=3.5),
        "chrome": std._principled("MAT_eve_chrome", (0.92, 0.93, 0.95), rough=0.05, metal=1.0),
        "clay": std._principled("MAT_eve_clay", (0.50, 0.50, 0.50), rough=0.65, metal=0.0),
        "gloss": std._principled("MAT_eve_gloss", (0.18, 0.18, 0.20), rough=0.12, metal=0.0, coat=0.8),
        "linen": std._principled("MAT_eve_linen", (0.86, 0.80, 0.70), rough=0.78),
    }

def build_bay_shell(root, prefix, M):
    std.rbox(f"{prefix}_floor", (2.60, 2.20, 0.06), (0, 0, 0.03), mat=M["floor"], parent=root, bev=0.004)
    std.rbox(f"{prefix}_back_wall", (2.60, 0.12, 2.60), (0, 1.04, 1.33), mat=M["wall"], parent=root, bev=0.004)
    std.rbox(f"{prefix}_ceil", (2.60, 2.20, 0.08), (0, 0, 2.63), mat=M["wall"], parent=root, bev=0.004)
    # Right wall with blue-hour window portal
    std.rbox(f"{prefix}_rw_bot", (0.12, 2.20, 0.85), (1.24, 0, 0.455), mat=M["wall"], parent=root, bev=0.003)
    std.rbox(f"{prefix}_rw_top", (0.12, 2.20, 0.45), (1.24, 0, 2.405), mat=M["wall"], parent=root, bev=0.003)
    std.rbox(f"{prefix}_rw_p1", (0.12, 0.40, 1.30), (1.24, -0.90, 1.53), mat=M["wall"], parent=root, bev=0.003)
    std.rbox(f"{prefix}_rw_p2", (0.12, 0.40, 1.30), (1.24, 0.90, 1.53), mat=M["wall"], parent=root, bev=0.003)
    std.rbox(f"{prefix}_blue_portal", (0.04, 1.38, 1.28), (1.26, 0, 1.53), mat=M["blue_hour"], parent=root, bev=0.002)
    # Calibration plinth + 3 spheres
    std.rbox(f"{prefix}_plinth", (0.90, 0.42, 0.72), (0, 0.35, 0.42), mat=M["dark_trim"], parent=root, bev=0.004)
    for idx, (sx, mkey) in enumerate([(-0.26, "chrome"), (0.0, "clay"), (0.26, "gloss")]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.085, location=(sx, 0.35, 0.865))
        sp = bpy.context.active_object
        sp.name = f"{prefix}_probe_{idx}"
        sp.data.materials.append(M[mkey])
        for p in sp.data.polygons:
            p.use_smooth = True
        sp.parent = root

def build_variant_1(x_off, M):
    root = std.root("rig_light_interior_evening__warm_downlights_blue_hour", loc=(x_off, 0, 0))
    build_bay_shell(root, "v1", M)
    # 4 recessed warm 2700K downlight cans
    for ix, dx in enumerate([-0.60, 0.60]):
        for iy, dy in enumerate([-0.40, 0.40]):
            std.cyl(f"v1_can_{ix}_{iy}", 0.065, 0.04, (dx, dy, 2.58), mat=M["dark_trim"], parent=root, verts=20)
            std.cyl(f"v1_lens_{ix}_{iy}", 0.048, 0.015, (dx, dy, 2.575), mat=M["warm_2700"], parent=root, verts=20)
    # Warm cove strip on back wall
    std.rbox("v1_cove_baffle", (2.30, 0.12, 0.08), (0, 0.92, 2.48), mat=M["wall"], parent=root, bev=0.002)
    std.rbox("v1_cove_led", (2.22, 0.03, 0.025), (0, 0.95, 2.53), mat=M["warm_2700"], parent=root, bev=0.001)
    return root

def build_variant_2(x_off, M):
    root = std.root("rig_light_interior_evening__practical_pendants_evening", loc=(x_off, 0, 0))
    build_bay_shell(root, "v2", M)
    # Twin brass practical pendants over calibration plinth
    for idx, px in enumerate([-0.38, 0.38]):
        std.cyl(f"v2_canopy_{idx}", 0.055, 0.025, (px, 0.35, 2.58), mat=M["brass"], parent=root, verts=18)
        std.cyl(f"v2_cord_{idx}", 0.005, 0.90, (px, 0.35, 2.13), mat=M["dark_trim"], parent=root, verts=8)
        std.cyl(f"v2_shade_{idx}", 0.14, 0.18, (px, 0.35, 1.62), mat=M["brass"], parent=root, verts=24)
        std.cyl(f"v2_bulb_{idx}", 0.045, 0.06, (px, 0.35, 1.54), mat=M["amber_prac"], parent=root, verts=16)
    # Wall sconces on back wall
    for idx, sx in enumerate([-0.88, 0.88]):
        std.rbox(f"v2_sconce_base_{idx}", (0.08, 0.04, 0.18), (sx, 0.96, 1.70), mat=M["brass"], parent=root, bev=0.002)
        std.cyl(f"v2_sconce_shade_{idx}", 0.075, 0.16, (sx, 0.90, 1.76), mat=M["linen"], parent=root, verts=18)
        std.cyl(f"v2_sconce_glow_{idx}", 0.04, 0.08, (sx, 0.90, 1.75), mat=M["amber_prac"], parent=root, verts=12)
    return root

def build_variant_3(x_off, M):
    root = std.root("rig_light_interior_evening__hospitality_lounge_amber", loc=(x_off, 0, 0))
    build_bay_shell(root, "v3", M)
    # Floor lamp practical on left
    std.cyl("v3_flamp_base", 0.16, 0.03, (-0.85, 0.45, 0.075), mat=M["dark_trim"], parent=root, verts=24)
    std.cyl("v3_flamp_pole", 0.015, 1.48, (-0.85, 0.45, 0.82), mat=M["brass"], parent=root, verts=12)
    std.cyl("v3_flamp_shade", 0.19, 0.28, (-0.85, 0.45, 1.64), mat=M["linen"], parent=root, verts=24)
    std.cyl("v3_flamp_core", 0.06, 0.12, (-0.85, 0.45, 1.62), mat=M["amber_prac"], parent=root, verts=14)
    # Recessed gimbal spots + warm wall-wash valance
    for idx, sx in enumerate([-0.45, 0.0, 0.45]):
        std.cyl(f"v3_gimbal_{idx}", 0.055, 0.035, (sx, 0.35, 2.58), mat=M["dark_trim"], parent=root, verts=18)
        std.cyl(f"v3_gimbal_glow_{idx}", 0.038, 0.015, (sx, 0.35, 2.57), mat=M["warm_2700"], parent=root, verts=16)
    return root

def main():
    std.reset()
    M = make_mats()
    roots = [
        build_variant_1(-3.4, M),
        build_variant_2(0.0, M),
        build_variant_3(3.4, M),
    ]
    st = std.finish("rig_light_interior_evening", roots, here=HERE,
                    proof_views=((-35, 16), (0, 8), (145, 16)), extra_dist=1.15)
    print(f"FINISHED rig_light_interior_evening: {st}")

if __name__ == "__main__":
    main()

