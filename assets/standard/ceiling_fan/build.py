"""Tier 6 Part 2 #24: ceiling_fan — Sculpted 3-blade & 4-blade BLDC ceiling fans with downrod & canopy (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_fan(name, origin_x, n_blades, span_r, body_hex, blade_hex, accent_mat, has_led):
    r = std.root(f"ceiling_fan__{name}", loc=(origin_x, 0, 0))
    body_m = std._principled(f"{name}_body", std._srgb(body_hex), metal=0.45, rough=0.28)
    blade_m = craft.make_wood_mat(f"{name}_blade", blade_hex, "#4A2E1B", rough=0.35) if blade_hex.startswith("#6") or blade_hex.startswith("#8") else std._principled(f"{name}_blade", std._srgb(blade_hex), rough=0.32)
    led_m = std._principled(f"{name}_led", std._srgb("#FFF7E8"), rough=0.15)

    # Note: ceiling fan hangs down from z=0.45 or sits upright from z=0.02..0.42; pivot at z=0.0 (floor/mount plane)
    # Using z=0.38 as canopy top -> motor at z=0.14 -> blades at z=0.14 so it is well-grounded and visible in proof
    craft.make_lathe("canopy", [
        (0.0, 0.0), (0.068, 0.0), (0.062, 0.03), (0.018, 0.055), (0.0, 0.055)
    ], segments=28, mat=body_m, parent=r, loc=(0, 0, 0.36), subsurf=1)
    std.cyl("downrod", 0.013, 0.22, (0, 0, 0.25), mat=accent_mat or body_m, parent=r)

    # Aerodynamic lathe motor housing
    craft.make_lathe("motor_housing", [
        (0.0, 0.0), (0.085, 0.005), (0.115, 0.035), (0.115, 0.065), (0.082, 0.090), (0.0, 0.095)
    ], segments=32, mat=body_m, parent=r, loc=(0, 0, 0.06), subsurf=1)

    if has_led:
        craft.make_lathe("led_dome", [
            (0.0, 0.0), (0.078, 0.006), (0.065, 0.024), (0.0, 0.028)
        ], segments=28, mat=led_m, parent=r, loc=(0, 0, 0.035), subsurf=1)

    # Swept aerodynamic blades
    for i in range(n_blades):
        ang = i * (2 * math.pi / n_blades)
        bg = bpy.data.objects.new(f"blade_grp_{i}", None)
        bg.location = (0, 0, 0.11)
        bg.rotation_euler = (0, 0, ang)
        craft.link_obj(bg, r)
        # Blade shank + swept airfoil blade
        std.rbox(f"shank_{i}", (0.12, 0.032, 0.012), (0.12, 0, 0.0), bev=0.004, mat=accent_mat or body_m, parent=bg)
        craft.make_organic_slab(f"blade_{i}", (span_r - 0.14) * 0.5, 0.068, 0.008,
                                (0.14 + (span_r - 0.14) * 0.5, 0, 0.0), blade_m, bg, kidney=0.12, edge_bevel=0.003, segs=32)

    return r


def main():
    std.reset()
    brass = std._principled("cf_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    roots = [
        build_fan("normal_light", -1.65, 3, 0.60, "#F0EFEA", "#F4F3EE", None, False),
        build_fan("warm_indian_lived_in", 0.0, 3, 0.62, "#5A3B26", "#7E5334", brass, True),
        build_fan("premium_busy", 1.65, 4, 0.65, "#232528", "#654128", brass, True),
    ]
    stats = std.finish("ceiling_fan", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

