"""Tier 6 Part 5 #85: callout_pins — Lathe-spun 3D map/diagram callout pins & target rings (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_pins(name, origin_x, pin_hex, ring_hex, n_pins):
    r = std.root(f"callout_pins__{name}", loc=(origin_x, 0, 0))
    pin_m = std._principled(f"{name}_pin", std._srgb(pin_hex), metal=0.25, rough=0.18)
    ring_m = std._principled(f"{name}_ring", std._srgb(ring_hex), metal=0.75, rough=0.20)
    base_m = std._principled(f"{name}_base", std._srgb("#E2E0DA"), rough=0.45)

    std.rbox("pad", (1.20, 0.55, 0.04), (0, 0, 0.02), bev=0.008, mat=base_m, parent=r)

    profile = [(0.002, 0.0), (0.015, 0.18), (0.055, 0.28), (0.088, 0.36), (0.082, 0.44), (0.040, 0.49), (0.001, 0.50)]
    xs = [0.0] if n_pins == 1 else ([-0.28, 0.28] if n_pins == 2 else [-0.36, 0.0, 0.36])
    for i, px in enumerate(xs):
        craft.make_lathe(f"pin_{i}", profile, 36, pin_m, r, loc=(px, 0, 0.06))
        std.torus(f"ring_{i}", 0.12, 0.010, (px, 0, 0.05), mat=ring_m, parent=r)
        std.cyl(f"center_dot_{i}", 0.045, 0.02, (px, 0, 0.36), rot=(math.pi / 2, 0, 0), mat=ring_m, parent=r)
    return r


def main():
    std.reset()
    roots = [
        build_pins("normal_light", -2.2, "#1F6FEB", "#FFFFFF", 1),
        build_pins("warm_indian_lived_in", 0.0, "#D95D24", "#FFF5E6", 2),
        build_pins("premium_busy", 2.2, "#1E2226", "#D4AF63", 3),
    ]
    stats = std.finish("callout_pins", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
