"""Tier 6 Part 5 #83: numerals_3d — Extruded & beveled 3D architectural numerals & HVAC capacity figures (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def add_3d_text(name, text, loc, size, extrude, bev, mat, parent):
    bpy.ops.object.text_add(location=loc, rotation=(math.pi / 2, 0, 0))
    txt = bpy.context.active_object
    txt.data.body = text
    txt.data.size = size
    txt.data.align_x = "CENTER"
    txt.data.align_y = "BOTTOM"
    txt.data.extrude = extrude
    txt.data.bevel_depth = bev
    txt.data.bevel_resolution = 3
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    craft.link_obj(obj, parent)
    return obj


def build_numerals(name, origin_x, label_text, face_hex, plinth_hex, metal=0.6):
    r = std.root(f"numerals_3d__{name}", loc=(origin_x, 0, 0))
    face_m = std._principled(f"{name}_face", std._srgb(face_hex), metal=metal, rough=0.22)
    plinth_m = std._principled(f"{name}_plinth", std._srgb(plinth_hex), rough=0.40)

    std.rbox("plinth", (1.25, 0.34, 0.06), (0, 0, 0.03), bev=0.010, seg=3, mat=plinth_m, parent=r)
    add_3d_text("num_text", label_text, (0, 0, 0.06), 0.44, 0.045, 0.008, face_m, r)
    return r


def main():
    std.reset()
    roots = [
        build_numerals("normal_light", -2.2, "3 - 20", "#1F4E79", "#E6E4DF", metal=0.20),
        build_numerals("warm_indian_lived_in", 0.0, "42%", "#C97A2B", "#EFE8DC", metal=0.55),
        build_numerals("premium_busy", 2.2, "12.5 TR", "#D4B064", "#23262A", metal=0.88),
    ]
    stats = std.finish("numerals_3d", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

