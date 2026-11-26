"""Tier 6 Part 5 #90: clock_and_timer — Sculpted wall/desk clock & 24h programmable HVAC timer dial (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_clock(name, origin_x, rim_hex, face_hex, hand_hex, h_ang, m_ang):
    r = std.root(f"clock_and_timer__{name}", loc=(origin_x, 0, 0))
    rim_m = std._principled(f"{name}_rim", std._srgb(rim_hex), metal=0.82, rough=0.22)
    face_m = std._principled(f"{name}_face", std._srgb(face_hex), rough=0.35)
    hand_m = std._principled(f"{name}_hand", std._srgb(hand_hex), metal=0.5, rough=0.25)

    cz = 0.34
    std.rbox("stand", (0.28, 0.16, 0.04), (0, 0, 0.02), bev=0.008, mat=rim_m, parent=r)
    std.cyl("case", 0.28, 0.08, (0, 0, cz), rot=(math.pi / 2, 0, 0), mat=rim_m, parent=r)
    std.torus("bezel", 0.27, 0.020, (0, -0.040, cz), rot=(math.pi / 2, 0, 0), mat=rim_m, parent=r)
    std.cyl("dial", 0.255, 0.015, (0, -0.036, cz), rot=(math.pi / 2, 0, 0), mat=face_m, parent=r)

    for i in range(12):
        ang = i * (2 * math.pi / 12)
        tx = 0.205 * math.sin(ang)
        tz = cz + 0.205 * math.cos(ang)
        std.rbox(f"hr_{i}", (0.014 if i % 3 == 0 else 0.008, 0.01, 0.032), (tx, -0.044, tz), rot=(0, ang, 0), bev=0.002, mat=hand_m, parent=r)

    std.cyl("pin", 0.018, 0.020, (0, -0.046, cz), rot=(math.pi / 2, 0, 0), mat=hand_m, parent=r)
    std.rbox("hour_hand", (0.016, 0.008, 0.13), (0.045 * math.sin(h_ang), -0.048, cz + 0.045 * math.cos(h_ang)),
             rot=(0, h_ang, 0), bev=0.003, mat=hand_m, parent=r)
    std.rbox("min_hand", (0.011, 0.008, 0.19), (0.075 * math.sin(m_ang), -0.052, cz + 0.075 * math.cos(m_ang)),
             rot=(0, m_ang, 0), bev=0.002, mat=hand_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_clock("normal_light", -1.8, "#C6CCD0", "#F8F8F6", "#1E2023", -0.8, 0.9),
        build_clock("warm_indian_lived_in", 0.0, "#C9A154", "#FBF5E9", "#5C3A21", 1.1, -0.4),
        build_clock("premium_busy", 1.8, "#22252A", "#1C1F24", "#D4AF63", 2.2, 0.3),
    ]
    stats = std.finish("clock_and_timer", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

