"""Tier 6 Part 5 #91: calendar_page — Sculpted spiral-bound desk/wall calendar with 3D month & date (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def add_3d_text(name, text, loc, size, mat, parent):
    bpy.ops.object.text_add(location=loc, rotation=(math.pi / 2 - 0.18, 0, 0))
    txt = bpy.context.active_object
    txt.data.body = text
    txt.data.size = size
    txt.data.align_x = "CENTER"
    txt.data.align_y = "CENTER"
    txt.data.extrude = 0.008
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    craft.link_obj(obj, parent)
    return obj


def build_calendar(name, origin_x, head_hex, page_hex, num_str, mon_str):
    r = std.root(f"calendar_page__{name}", loc=(origin_x, 0, 0))
    head_m = std._principled(f"{name}_hd", std._srgb(head_hex), rough=0.32)
    page_m = std._principled(f"{name}_pg", std._srgb(page_hex), rough=0.50)
    ring_m = std._principled(f"{name}_rg", std._srgb("#C4C9CE"), metal=0.90, rough=0.20)
    txt_m = std._principled(f"{name}_tx", std._srgb("#1E2226"), rough=0.35)
    w_txt = std._principled(f"{name}_wtx", std._srgb("#FFFFFF"), rough=0.30)

    # A-frame desk calendar easel + tilted page stack + spiral rings
    std.rbox("easel_back", (0.50, 0.03, 0.56), (0, 0.09, 0.28), rot=(0.22, 0, 0), bev=0.006, mat=head_m, parent=r)
    std.rbox("page_stack", (0.50, 0.04, 0.56), (0, -0.02, 0.28), rot=(-0.18, 0, 0), bev=0.008, mat=page_m, parent=r)
    std.rbox("header_band", (0.505, 0.045, 0.14), (0, -0.055, 0.48), rot=(-0.18, 0, 0), bev=0.006, mat=head_m, parent=r)

    for rx in (-0.18, -0.09, 0.0, 0.09, 0.18):
        std.torus(f"spiral_{rx:.2f}", 0.024, 0.005, (rx, -0.06, 0.565), rot=(0, math.pi / 2, 0), mat=ring_m, parent=r)

    add_3d_text("month_lbl", mon_str, (0, -0.082, 0.48), 0.085, w_txt, r)
    add_3d_text("day_num", num_str, (0, -0.046, 0.26), 0.24, txt_m, r)

    return r


def main():
    std.reset()
    roots = [
        build_calendar("normal_light", -1.8, "#1F6FEB", "#F8F7F4", "15", "MAY"),
        build_calendar("warm_indian_lived_in", 0.0, "#C94A29", "#FAF5EB", "04", "JUN"),
        build_calendar("premium_busy", 1.8, "#23272B", "#F2EFE8", "365", "DAYS"),
    ]
    stats = std.finish("calendar_page", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

