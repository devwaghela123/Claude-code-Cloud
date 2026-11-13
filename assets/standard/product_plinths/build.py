"""Tier 6 #99: product_plinths — Minimal Pedestals, Circular Turntables & Architectural Steps."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

PLASTER = std._principled("PlinthPlaster", std._srgb("#EAECEF"), metal=0.0, rough=0.45)
TRAVERTINE = std._principled("PlinthTrav", std._srgb("#D8CBB8"), metal=0.0, rough=0.42)
DARK_MARBLE = std._principled("PlinthObsidian", std._srgb("#1E2228"), metal=0.08, rough=0.22)
BRASS = std._principled("PlinthBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
CHROME = std._principled("PlinthChrome", std._srgb("#D0D7DE"), metal=0.92, rough=0.18)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    if mode == "normal":
        # Clean circular turntable + matte pedestal
        craft.make_lathe("turntable", [
            (0.00, 0.00), (0.48, 0.00), (0.48, 0.04), (0.42, 0.05),
            (0.42, 0.14), (0.44, 0.15), (0.44, 0.18), (0.00, 0.18),
        ], segments=48, mat=PLASTER, parent=root, loc=(0, 0, 0), subsurf=0)
        std.torus("trim_ring", 0.43, 0.008, loc=(0, 0, 0.145), mat=CHROME, parent=root)
    elif mode == "warm":
        # 2-tier travertine architectural step podium with chamfered arch backdrop
        std.rbox("step_1", (1.05, 0.72, 0.08), loc=(0, 0, 0.04), bev=0.015, seg=3, mat=TRAVERTINE, parent=root)
        std.rbox("step_2", (0.76, 0.52, 0.10), loc=(0, 0.04, 0.13), bev=0.015, seg=3, mat=TRAVERTINE, parent=root)
        std.cyl("round_disc", 0.24, 0.04, loc=(0, -0.02, 0.20), mat=BRASS, parent=root)
    else:
        # Luxury fluted dark marble hero plinth with brushed brass reveal & halo ring
        craft.make_lathe("hero_podium", [
            (0.00, 0.00), (0.50, 0.00), (0.50, 0.05), (0.45, 0.06),
            (0.45, 0.26), (0.47, 0.27), (0.47, 0.31), (0.00, 0.31),
        ], segments=48, mat=DARK_MARBLE, parent=root, loc=(0, 0, 0), subsurf=0)
        std.torus("brass_reveal_1", 0.46, 0.010, loc=(0, 0, 0.055), mat=BRASS, parent=root)
        std.torus("brass_reveal_2", 0.46, 0.010, loc=(0, 0, 0.265), mat=BRASS, parent=root)
    return root


roots = [
    build_variant("product_plinths_normal_light", -2.0, "normal"),
    build_variant("product_plinths_warm_indian_lived_in", 0.0, "warm"),
    build_variant("product_plinths_premium_busy", 2.0, "premium"),
]

info = std.finish("product_plinths", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

