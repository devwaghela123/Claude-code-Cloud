"""Tier 6 Part 5 #89: typographic_currency — Sculpted 3D Indian Rupee (₹) symbol & savings block (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_rupee(name, origin_x, sym_hex, plinth_hex, metal, label_suffix):
    r = std.root(f"typographic_currency__{name}", loc=(origin_x, 0, 0))
    sym_m = std._principled(f"{name}_sym", std._srgb(sym_hex), metal=metal, rough=0.20)
    plinth_m = std._principled(f"{name}_pl", std._srgb(plinth_hex), rough=0.40)

    std.rbox("plinth", (0.95, 0.34, 0.05), (0, 0, 0.025), bev=0.010, seg=3, mat=plinth_m, parent=r)

    # Geometric sculpted ₹ glyph (top bar, mid bar, curved bowl, diagonal leg) with distinct depths to avoid coplanar Z-fighting
    std.rbox("rupee_top", (0.30, 0.064, 0.055), (-0.18, 0, 0.62), bev=0.012, seg=3, mat=sym_m, parent=r)
    std.rbox("rupee_mid", (0.28, 0.064, 0.050), (-0.18, 0, 0.50), bev=0.012, seg=3, mat=sym_m, parent=r)
    std.rbox("rupee_bow", (0.16, 0.056, 0.22), (-0.09, 0, 0.50), bev=0.025, seg=4, mat=sym_m, parent=r)
    std.rbox("rupee_leg", (0.065, 0.060, 0.36), (-0.15, 0, 0.23), rot=(0, -0.58, 0), bev=0.012, seg=3, mat=sym_m, parent=r)

    if label_suffix:
        bpy.ops.object.text_add(location=(0.24, 0, 0.045), rotation=(math.pi / 2, 0, 0))
        txt = bpy.context.active_object
        txt.data.body = label_suffix
        txt.data.size = 0.34
        txt.data.align_x = "CENTER"
        txt.data.align_y = "BOTTOM"
        txt.data.extrude = 0.032
        txt.data.bevel_depth = 0.006
        bpy.ops.object.convert(target="MESH")
        obj = bpy.context.active_object
        obj.name = "val_text"
        obj.data.materials.append(sym_m)
        craft.link_obj(obj, r)

    return r


def main():
    std.reset()
    roots = [
        build_rupee("normal_light", -2.0, "#1E6F50", "#E8E6E0", 0.20, "18K"),
        build_rupee("warm_indian_lived_in", 0.0, "#D97724", "#EFE6D8", 0.45, "45%"),
        build_rupee("premium_busy", 2.0, "#D4AF63", "#23262B", 0.90, "1.2L"),
    ]
    stats = std.finish("typographic_currency", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
