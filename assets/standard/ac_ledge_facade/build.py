"""Tier 6 Part 1 #4: ac_ledge_facade — Concrete AC ledges, perforated metal louvre screens & dual-ODU enclosures."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_ledge(name, origin_x, style, w, slab_hex, screen_hex):
    r = std.root(f"ac_ledge_facade__{name}", loc=(origin_x, 0, 0))
    slab = std._principled(f"{name}_slab", std._srgb(slab_hex), rough=0.60)
    scr = std._principled(f"{name}_scr", std._srgb(screen_hex), metal=0.72, rough=0.30)
    dark = std._principled(f"{name}_dark", std._srgb("#1F2327"), metal=0.60, rough=0.40)

    d = 0.72
    std.rbox("ledge_slab", (w, d, 0.12), (0, 0, 0.06), bev=0.008, mat=slab, parent=r)
    for sx in (-w * 0.44, w * 0.44):
        std.rbox(f"drain_kerb_{sx:.2f}", (0.08, d, 0.08), (sx, 0, 0.16), bev=0.006, mat=slab, parent=r)

    if style == "open":
        # Minimalist concrete ledge + galvanized MS safety rail + vibration pads
        std.rbox("rail_f", (w - 0.06, 0.03, 0.03), (0, -d * 0.5 + 0.04, 0.48), bev=0.005, mat=scr, parent=r)
        for px in (-w * 0.46, 0.0, w * 0.46):
            std.rbox(f"post_{px:.2f}", (0.03, 0.03, 0.36), (px, -d * 0.5 + 0.04, 0.30), bev=0.004, mat=scr, parent=r)
        for vx in (-0.28, 0.28):
            std.rbox(f"vib_pad_{vx:.2f}", (0.12, 0.42, 0.04), (vx, 0, 0.14), bev=0.004, mat=dark, parent=r)
    else:
        # Powder-coated louvred screen enclosure (single or dual bay)
        sh = 0.92 if style == "single_screen" else 1.05
        std.rbox("frame_L", (0.045, 0.06, sh), (-w * 0.5 + 0.025, -d * 0.5 + 0.04, 0.12 + sh * 0.5), bev=0.005, mat=scr, parent=r)
        std.rbox("frame_R", (0.045, 0.06, sh), (w * 0.5 - 0.025, -d * 0.5 + 0.04, 0.12 + sh * 0.5), bev=0.005, mat=scr, parent=r)
        std.rbox("frame_T", (w, 0.06, 0.045), (0, -d * 0.5 + 0.04, 0.12 + sh), bev=0.005, mat=scr, parent=r)
        n_slats = 10 if style == "single_screen" else 12
        for i in range(n_slats):
            sz = 0.18 + i * ((sh - 0.10) / (n_slats - 1))
            std.rbox(f"slat_{i}", (w - 0.08, 0.05, 0.016), (0, -d * 0.5 + 0.04, sz), rot=(0.45, 0, 0), bev=0.003, mat=scr, parent=r)
        # Side return louvre cheeks
        for sx in (-w * 0.5 + 0.025, w * 0.5 - 0.025):
            std.rbox(f"side_panel_{sx:.2f}", (0.03, d - 0.08, sh), (sx, 0.02, 0.12 + sh * 0.5), bev=0.004, mat=scr, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_ledge("normal_light", -2.8, "open", 1.35, "#D9D6CE", "#4B5056"),
        build_ledge("warm_indian_lived_in", 0.0, "single_screen", 1.45, "#E0D8CA", "#6F4E37"),
        build_ledge("premium_busy", 3.2, "dual_screen", 2.40, "#3A3E42", "#26292D"),
    ]
    stats = std.finish("ac_ledge_facade", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

