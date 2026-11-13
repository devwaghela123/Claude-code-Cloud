"""Tier 6 #53: pack_kids_and_study — Globe, pencil cup, stacked textbooks, desk lamp & backpack (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_variant(name, origin_x, mode):
    r = std.root(f"pack_kids_and_study__{name}", loc=(origin_x, 0, 0))

    wood = craft.make_wood_mat("ks_wood", "#8E6542", "#6A472B", rough=0.35)
    brass = std._principled("ks_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    ocean = std._principled("ks_ocean", std._srgb("#3C6E91"), rough=0.32)
    cover_r = craft.make_woven_mat("ks_red", "#B64D42", rough=0.82)
    cover_b = craft.make_woven_mat("ks_blue", "#3F5D7D", rough=0.82)
    cover_y = craft.make_woven_mat("ks_ochre", "#C9963B", rough=0.82)
    pages = std._principled("ks_pages", std._srgb("#F4F0E6"), rough=0.85)
    backpack_m = craft.make_woven_mat("ks_pack", "#4D644B" if mode != "premium" else "#2F3D4E", rough=0.85)
    cer = std._principled("ks_cer", std._srgb("#EAE5DC"), rough=0.28)
    lamp_shade = std._principled("ks_shade", std._srgb("#5E7C6B" if mode == "indian" else "#E6E2D8"), rough=0.42)

    # Desktop globe on brass/wood stand
    craft.make_lathe(f"{name}_globe_base", [
        (0.0, 0.0), (0.075, 0.0), (0.07, 0.015), (0.015, 0.025), (0.014, 0.08), (0.0, 0.08)
    ], segments=28, mat=wood, parent=r, loc=(-0.38, 0.06, 0.0), subsurf=1)
    std.torus(f"{name}_globe_arc", 0.115, 0.007, (-0.38, 0.06, 0.19), rot=(math.pi / 2, 0.35, 0), mat=brass, parent=r)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.098, location=(-0.38, 0.06, 0.19))
    sp = bpy.context.active_object
    sp.name = f"{name}_globe_sphere"
    sp.data.materials.append(ocean)
    for p in sp.data.polygons:
        p.use_smooth = True
    sp.parent = r

    # Stacked hardcover textbooks
    craft.make_hardcover_book(f"{name}_book_1", 0.24, 0.18, 0.032, (-0.06, -0.02, 0.0), 0.04, cover_b, pages, r)
    craft.make_hardcover_book(f"{name}_book_2", 0.22, 0.17, 0.028, (-0.05, -0.02, 0.032), -0.08, cover_r, pages, r)
    craft.make_hardcover_book(f"{name}_book_3", 0.20, 0.15, 0.022, (-0.06, -0.01, 0.060), 0.12, cover_y, pages, r)

    # Ceramic pencil cup + pencils
    craft.make_ceramic_bowl(f"{name}_cup", 0.042, 0.10, (0.20, 0.05, 0.0), cer, r)
    for i, (px, py, rot, mat) in enumerate([
        (0.19, 0.05, (0.12, -0.08, 0), cover_y),
        (0.21, 0.06, (-0.10, 0.12, 0), cover_r),
        (0.20, 0.04, (0.05, 0.10, 0), brass),
    ]):
        std.cyl(f"{name}_pen_{i}", 0.004, 0.15, (px, py, 0.085), rot=rot, mat=mat, parent=r)

    # Articulated study lamp
    craft.make_lamp(f"{name}_lamp", 0.36, 0.085, 0.05, 0.10, (0.44, 0.08, 0.0), wood, brass, lamp_shade, r)

    if mode in ("indian", "premium"):
        # Sculpted backpack resting flat beside books
        std.rbox(f"{name}_pack_body", (0.24, 0.13, 0.30), (0.72, 0.0, 0.15), rot=(0.06, 0, -0.2), bev=0.045, seg=4, mat=backpack_m, parent=r)
        std.rbox(f"{name}_pack_pocket", (0.19, 0.05, 0.14), (0.70, -0.07, 0.085), rot=(0.06, 0, -0.2), bev=0.02, seg=3, mat=cover_y, parent=r)
        std.torus(f"{name}_pack_loop", 0.032, 0.007, (0.72, 0.01, 0.305), rot=(math.pi / 2, 0, -0.2), mat=cover_y, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.1, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.2, "premium"),
    ]
    stats = std.finish("pack_kids_and_study", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

