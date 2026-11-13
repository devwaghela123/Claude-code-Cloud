"""Tier 6 Part 5 #88: energy_meter_display — Digital smart kWh/kW sub-meter display with 3D readout & LED bar."""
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
    bpy.ops.object.text_add(location=loc, rotation=(math.pi / 2, 0, 0))
    txt = bpy.context.active_object
    txt.data.body = text
    txt.data.size = size
    txt.data.align_x = "CENTER"
    txt.data.align_y = "CENTER"
    txt.data.extrude = 0.006
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    craft.link_obj(obj, parent)
    return obj


def build_meter(name, origin_x, body_hex, screen_hex, readout, bars_on):
    r = std.root(f"energy_meter_display__{name}", loc=(origin_x, 0, 0))
    body_m = std._principled(f"{name}_body", std._srgb(body_hex), metal=0.25, rough=0.35)
    scr_m = std._principled(f"{name}_scr", std._srgb(screen_hex), rough=0.14)
    txt_m = std._principled(f"{name}_txt", std._srgb("#6CFF9E"), rough=0.20)
    bar_off = std._principled(f"{name}_boff", std._srgb("#2A3238"), rough=0.40)
    term_m = std._principled(f"{name}_term", std._srgb("#C89E4C"), metal=0.88, rough=0.22)

    std.rbox("housing", (0.46, 0.14, 0.62), (0, 0, 0.31), bev=0.015, seg=3, mat=body_m, parent=r)
    std.rbox("bezel", (0.38, 0.02, 0.24), (0, -0.072, 0.39), bev=0.008, mat=body_m, parent=r)
    std.rbox("screen", (0.34, 0.012, 0.20), (0, -0.080, 0.39), bev=0.004, mat=scr_m, parent=r)
    add_3d_text("readout", readout, (0, -0.088, 0.42), 0.068, txt_m, r)

    for i in range(6):
        m = txt_m if i < bars_on else bar_off
        std.rbox(f"led_bar_{i}", (0.042, 0.01, 0.024), (-0.125 + i * 0.050, -0.086, 0.32), bev=0.002, mat=m, parent=r)

    # Bottom brass terminal lugs
    for tx in (-0.12, -0.04, 0.04, 0.12):
        std.cyl(f"lug_{tx:.2f}", 0.016, 0.06, (tx, -0.02, 0.03), mat=term_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_meter("normal_light", -1.6, "#E2E4E6", "#102820", "14.8 kWh", 3),
        build_meter("warm_indian_lived_in", 0.0, "#D8D2C5", "#102820", "3.2 kW", 4),
        build_meter("premium_busy", 1.6, "#24282D", "#0B1D17", "42% SAVED", 6),
    ]
    stats = std.finish("energy_meter_display", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

