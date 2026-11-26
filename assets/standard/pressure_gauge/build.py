"""Tier 6 Part 5 #87: pressure_gauge — Brass/stainless HVAC refrigerant pressure gauge with dial, needle & stem."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_gauge(name, origin_x, bezel_hex, dial_hex, needle_ang):
    r = std.root(f"pressure_gauge__{name}", loc=(origin_x, 0, 0))
    bez_m = std._principled(f"{name}_bez", std._srgb(bezel_hex), metal=0.90, rough=0.20)
    dial_m = std._principled(f"{name}_dial", std._srgb(dial_hex), rough=0.32)
    need_m = std._principled(f"{name}_need", std._srgb("#C92A2A"), rough=0.25)
    tick_m = std._principled(f"{name}_tick", std._srgb("#1E2023"), rough=0.35)
    glass_m = craft.make_glass_mat(f"{name}_gl", "#EEF6F8")

    # Threaded bottom brass stem + hex nut + cylindrical gauge casing + bezel + dial + needle
    std.cyl("stem", 0.032, 0.18, (0, 0, 0.09), mat=bez_m, parent=r)
    std.cyl("hex_nut", 0.055, 0.05, (0, 0, 0.16), verts=6, mat=bez_m, parent=r)

    cz = 0.44
    std.cyl("casing", 0.24, 0.11, (0, 0, cz), rot=(math.pi / 2, 0, 0), mat=bez_m, parent=r)
    std.torus("bezel_rim", 0.23, 0.022, (0, -0.055, cz), rot=(math.pi / 2, 0, 0), mat=bez_m, parent=r)
    std.cyl("dial_face", 0.215, 0.015, (0, -0.042, cz), rot=(math.pi / 2, 0, 0), mat=dial_m, parent=r)
    std.cyl("lens", 0.215, 0.008, (0, -0.062, cz), rot=(math.pi / 2, 0, 0), mat=glass_m, parent=r)

    # Radial ticks + center cap + angled pointer needle
    for i in range(11):
        ang = -2.1 + i * (4.2 / 10)
        tx = 0.165 * math.sin(ang)
        tz = cz + 0.165 * math.cos(ang)
        std.rbox(f"tick_{i}", (0.010, 0.008, 0.032), (tx, -0.052, tz), rot=(0, ang, 0), bev=0.002, mat=tick_m, parent=r)

    std.cyl("hub", 0.022, 0.020, (0, -0.052, cz), rot=(math.pi / 2, 0, 0), mat=bez_m, parent=r)
    nx = 0.075 * math.sin(needle_ang)
    nz = cz + 0.075 * math.cos(needle_ang)
    std.rbox("needle", (0.012, 0.008, 0.17), (nx, -0.054, nz), rot=(0, needle_ang, 0), bev=0.002, mat=need_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_gauge("normal_light", -1.8, "#C6CCD0", "#F5F6F7", -0.8),
        build_gauge("warm_indian_lived_in", 0.0, "#C9A154", "#FBF7EE", 0.4),
        build_gauge("premium_busy", 1.8, "#26292E", "#1E2226", 1.3),
    ]
    stats = std.finish("pressure_gauge", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

