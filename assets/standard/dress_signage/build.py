#!/usr/bin/env python3
"""
STD_dress_signage — Architectural wayfinding & sign boxes with brand slot (#144, Tier 5 B4).
3 variants:
  1. illuminated_blade_lightbox
  2. reception_directory_totem
  3. wall_plaque_and_safety_signs
"""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "_lib")))
import std

def make_mats():
    return {
        "frame_dark": std._principled("MAT_sign_frame", (0.14, 0.15, 0.17), rough=0.35, metal=0.78),
        "alu": std._principled("MAT_sign_alu", (0.78, 0.80, 0.83), rough=0.28, metal=0.88),
        "walnut": std._principled("MAT_sign_walnut", (0.26, 0.15, 0.09), rough=0.42),
        "brass": std._principled("MAT_sign_brass", (0.78, 0.58, 0.22), rough=0.25, metal=0.90),
        "acrylic_lit": std._principled("MAT_sign_acrylic_lit", (0.95, 0.96, 0.98), rough=0.15, emis=(0.95, 0.96, 1.0), emis_s=3.2),
        "brand_red": std._principled("MAT_sign_brand_red", (0.80, 0.12, 0.12), rough=0.26, emis=(0.75, 0.10, 0.10), emis_s=1.2),
        "safety_yellow": std._principled("MAT_sign_safety_yellow", (0.92, 0.72, 0.08), rough=0.32),
        "safety_blue": std._principled("MAT_sign_safety_blue", (0.10, 0.35, 0.76), rough=0.32),
    }

def build_blade_lightbox(x_off, M):
    root = std.root("dress_signage__illuminated_blade_lightbox", loc=(x_off, 0, 0))
    # Wall mounting bracket + projecting illuminated sign box
    std.rbox("v1_wall_plate", (0.015, 0.16, 0.46), (-0.42, 0, 1.50), mat=M["frame_dark"], parent=root, bev=0.002)
    std.rbox("v1_arm_top", (0.14, 0.04, 0.04), (-0.35, 0, 1.66), mat=M["frame_dark"], parent=root, bev=0.002)
    std.rbox("v1_arm_bot", (0.14, 0.04, 0.04), (-0.35, 0, 1.34), mat=M["frame_dark"], parent=root, bev=0.002)
    std.rbox("v1_box_frame", (0.64, 0.10, 0.44), (0.04, 0, 1.50), mat=M["frame_dark"], parent=root, bev=0.004)
    std.rbox("v1_face_front", (0.58, 0.008, 0.38), (0.04, -0.052, 1.50), mat=M["acrylic_lit"], parent=root, bev=0.001)
    std.rbox("v1_face_back", (0.58, 0.008, 0.38), (0.04, 0.052, 1.50), mat=M["acrylic_lit"], parent=root, bev=0.001)
    std.rbox("v1_brand_slot_f", (0.36, 0.006, 0.10), (0.04, -0.057, 1.53), mat=M["brand_red"], parent=root, bev=0.001)
    std.rbox("v1_brand_slot_b", (0.36, 0.006, 0.10), (0.04, 0.057, 1.53), mat=M["brand_red"], parent=root, bev=0.001)
    return root

def build_directory_totem(x_off, M):
    root = std.root("dress_signage__reception_directory_totem", loc=(x_off, 0, 0))
    std.rbox("v2_plinth", (0.76, 0.34, 0.06), (0, 0, 0.03), mat=M["frame_dark"], parent=root, bev=0.004)
    std.rbox("v2_body", (0.68, 0.14, 1.94), (0, 0, 1.03), mat=M["walnut"], parent=root, bev=0.005)
    std.rbox("v2_trim_l", (0.035, 0.15, 1.96), (-0.34, 0, 1.04), mat=M["alu"], parent=root, bev=0.002)
    std.rbox("v2_trim_r", (0.035, 0.15, 1.96), (0.34, 0, 1.04), mat=M["alu"], parent=root, bev=0.002)
    std.rbox("v2_brand_header", (0.54, 0.015, 0.22), (0, -0.075, 1.78), mat=M["acrylic_lit"], parent=root, bev=0.002)
    std.rbox("v2_brand_badge", (0.28, 0.012, 0.07), (0, -0.083, 1.78), mat=M["brand_red"], parent=root, bev=0.001)
    for i in range(6):
        z = 1.44 - i * 0.15
        std.rbox(f"v2_slat_{i}", (0.54, 0.014, 0.095), (0, -0.074, z), mat=M["alu"], parent=root, bev=0.002)
        std.rbox(f"v2_arrow_{i}", (0.05, 0.006, 0.045), (-0.21, -0.082, z), mat=M["brass"], parent=root, bev=0.001)
    return root

def build_wall_plaques(x_off, M):
    root = std.root("dress_signage__wall_plaque_and_safety_signs", loc=(x_off, 0, 0))
    # Backing board for display
    std.rbox("v3_board", (1.30, 0.05, 1.10), (0, 0.03, 1.15), mat=M["frame_dark"], parent=root, bev=0.004)
    # Brushed brass room plaque
    std.rbox("v3_plaque_base", (0.34, 0.014, 0.18), (-0.34, -0.002, 1.35), mat=M["brass"], parent=root, bev=0.002)
    std.rbox("v3_plaque_slot", (0.26, 0.008, 0.05), (-0.34, -0.010, 1.38), mat=M["frame_dark"], parent=root, bev=0.001)
    # Plant room safety warning signs
    std.rbox("v3_warn_plate", (0.28, 0.012, 0.34), (0.06, -0.002, 1.35), mat=M["safety_yellow"], parent=root, bev=0.002)
    std.rbox("v3_warn_bar", (0.24, 0.006, 0.07), (0.06, -0.009, 1.44), mat=M["frame_dark"], parent=root, bev=0.001)
    # Mandatory PPE / Hydronic notice plate
    std.rbox("v3_blue_plate", (0.28, 0.012, 0.34), (0.42, -0.002, 1.35), mat=M["safety_blue"], parent=root, bev=0.002)
    std.cyl("v3_blue_icon", 0.065, 0.008, (0.42, -0.009, 1.40), mat=M["acrylic_lit"], parent=root, rot=(math.pi * 0.5, 0, 0), verts=20)
    return root

def main():
    std.reset()
    M = make_mats()
    roots = [
        build_blade_lightbox(-1.8, M),
        build_directory_totem(0.0, M),
        build_wall_plaques(1.8, M),
    ]
    st = std.finish("dress_signage", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 14)), extra_dist=1.15)
    print(f"FINISHED dress_signage: {st}")

if __name__ == "__main__":
    main()

