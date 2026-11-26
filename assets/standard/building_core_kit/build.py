"""Tier 6 Part 1 #7: building_core_kit — Lift door assembly, call-button jamb & stair flight with balusters & handrail."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_core(name, origin_x, wall_hex, lift_hex, rail_hex, has_stair):
    r = std.root(f"building_core_kit__{name}", loc=(origin_x, 0, 0))
    wall_m = std._principled(f"{name}_wall", std._srgb(wall_hex), rough=0.45)
    lift_m = std._principled(f"{name}_lift", std._srgb(lift_hex), metal=0.88, rough=0.22)
    rail_m = std._principled(f"{name}_rail", std._srgb(rail_hex), metal=0.82, rough=0.28)
    step_m = std._principled(f"{name}_step", std._srgb("#6C6E70"), rough=0.55)
    glow_m = std._principled(f"{name}_glow", std._srgb("#FFB547"), rough=0.20)

    # Lift lobby wall + jambs + twin SS doors
    std.rbox("lobby_wall", (1.65, 0.16, 2.50), (-0.55 if has_stair else 0.0, 0.10, 1.25), bev=0.006, mat=wall_m, parent=r)
    lx = -0.55 if has_stair else 0.0
    for jx in (lx - 0.50, lx + 0.50):
        std.rbox(f"jamb_{jx:.2f}", (0.08, 0.20, 2.15), (jx, 0.08, 1.075), bev=0.006, mat=lift_m, parent=r)
    std.rbox("lintel", (1.08, 0.20, 0.09), (lx, 0.08, 2.15), bev=0.006, mat=lift_m, parent=r)
    std.rbox("door_L", (0.45, 0.04, 2.08), (lx - 0.23, 0.03, 1.04), bev=0.004, mat=lift_m, parent=r)
    std.rbox("door_R", (0.45, 0.04, 2.08), (lx + 0.23, 0.03, 1.04), bev=0.004, mat=lift_m, parent=r)
    # Call panel + floor indicator
    std.rbox("call_panel", (0.09, 0.02, 0.24), (lx + 0.62, 0.01, 1.12), bev=0.004, mat=lift_m, parent=r)
    std.rbox("indicator", (0.18, 0.02, 0.08), (lx, 0.01, 2.28), bev=0.004, mat=glow_m, parent=r)

    if has_stair:
        # 8-step stair flight rising front-to-back + waist slab + balusters & exact-span handrail
        sx = 0.85
        n_steps = 8
        riser = 0.17
        tread = 0.26
        y0 = -0.95
        for i in range(n_steps):
            sz = (i + 0.5) * riser
            sy = y0 + i * tread
            std.rbox(f"step_{i}", (1.05, tread + 0.02, riser), (sx, sy, sz), bev=0.005, mat=step_m, parent=r)
            if i % 2 == 0 or i == n_steps - 1:
                std.cyl(f"bal_{i}", 0.010, 0.88, (sx - 0.48, sy, (i + 1) * riser + 0.44), mat=rail_m, parent=r)
        p_bot = (sx - 0.48, y0 - 0.05, riser + 0.88 - 0.03)
        p_top = (sx - 0.48, y0 + (n_steps - 1) * tread + 0.05, n_steps * riser + 0.88)
        craft.make_tapered_leg("handrail", 0.018, 0.018, p_bot, p_top, rail_m, r)

    return r


def main():
    std.reset()
    roots = [
        build_core("normal_light", -3.8, "#E6E3DC", "#C8CCD0", "#2B2E33", True),
        build_core("warm_indian_lived_in", 0.0, "#DDD3C4", "#C9A154", "#3B2D24", True),
        build_core("premium_busy", 3.6, "#2D3136", "#D2AF64", "#1F2226", True),
    ]
    stats = std.finish("building_core_kit", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

