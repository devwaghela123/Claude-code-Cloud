"""Tier 6 Part 4 #64: marble_feature_wall — Bookmatched Marble Slab Wall with Brass Reveals & Console."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

CALACATTA = std._principled("MFWCalacatta", std._srgb("#EFECE6"), metal=0.0, rough=0.16)
TRAVERTINE = std._principled("MFWTrav", std._srgb("#D8CBB8"), metal=0.0, rough=0.30)
NERO_MARQUINA = std._principled("MFWNero", std._srgb("#1B1E22"), metal=0.06, rough=0.18)
BRASS = std._principled("MFWBrass", std._srgb("#C99E48"), metal=0.92, rough=0.18)
WALNUT = std._principled("MFWWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    slab_mat = NERO_MARQUINA if mode == "premium" else (TRAVERTINE if mode == "warm" else CALACATTA)
    w, h = 3.6, 2.8

    # 3 bookmatched vertical marble slabs separated by recessed brass reveal channels
    slab_w = (w - 0.08) / 3.0
    for i in range(3):
        sx = -w / 2 + slab_w / 2 + i * (slab_w + 0.04)
        std.rbox(f"slab_{i}", (slab_w, 0.08, h), loc=(sx, 0, h / 2), bev=0.010, seg=3, mat=slab_mat, parent=root)
    for rx in (-w / 6, w / 6):
        std.rbox(f"brass_v_{rx:.2f}", (0.025, 0.05, h - 0.04), loc=(rx, 0.01, h / 2), bev=0.003, seg=2, mat=BRASS, parent=root)
    std.rbox("brass_h", (w - 0.04, 0.06, 0.025), loc=(0, -0.015, 0.92), bev=0.003, seg=2, mat=BRASS, parent=root)

    # Floating cantilevered marble & walnut console bench
    std.rbox("bench_top", (2.20, 0.46, 0.06), loc=(0, -0.25, 0.45), bev=0.012, seg=3, mat=slab_mat, parent=root)
    std.rbox("bench_drawer", (2.05, 0.40, 0.16), loc=(0, -0.23, 0.34), bev=0.010, seg=3, mat=WALNUT, parent=root)
    return root


roots = [
    build_variant("marble_feature_wall_normal_light", -5.2, "normal"),
    build_variant("marble_feature_wall_warm_indian_lived_in", 0.0, "warm"),
    build_variant("marble_feature_wall_premium_busy", 5.2, "premium"),
]

info = std.finish("marble_feature_wall", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

