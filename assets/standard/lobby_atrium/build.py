"""Tier 6 Part 4 #63: lobby_atrium — Grand Curved Marble & Fluted Walnut Reception Desk + Planter."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

MARBLE = std._principled("LbyMarble", std._srgb("#EAE5DC"), metal=0.0, rough=0.18)
DARK_MARBLE = std._principled("LbyDarkM", std._srgb("#1F2329"), metal=0.06, rough=0.20)
WALNUT = std._principled("LbyWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
BRASS = std._principled("LbyBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
TRAVERTINE = std._principled("LbyTrav", std._srgb("#D9CCB8"), metal=0.0, rough=0.38)
LEAF = std._principled("LbyLeaf", std._srgb("#2E5E3E"), metal=0.0, rough=0.45)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    stone = DARK_MARBLE if mode == "premium" else (TRAVERTINE if mode == "warm" else MARBLE)
    w = 3.4 if mode == "normal" else 4.0

    # Curved/chamfered reception monolith desk
    std.rbox("desk_plinth", (w, 0.88, 0.10), loc=(0, 0, 0.05), bev=0.015, seg=3, mat=BRASS, parent=root)
    std.rbox("desk_body", (w - 0.06, 0.82, 0.92), loc=(0, 0, 0.56), bev=0.04, seg=4, mat=stone, parent=root)
    std.rbox("desk_counter", (w + 0.08, 0.94, 0.05), loc=(0, 0, 1.045), bev=0.015, seg=3, mat=stone, parent=root)
    # Fluted walnut front apron + brass inlay reveal
    n_ribs = 22
    for i in range(n_ribs):
        rx = -w * 0.42 + (w * 0.84) * i / (n_ribs - 1)
        std.rbox(f"rib_{i}", (0.045, 0.03, 0.72), loc=(rx, -0.415, 0.54), bev=0.008, seg=2, mat=WALNUT, parent=root)
    std.rbox("brass_inlay", (w * 0.88, 0.02, 0.02), loc=(0, -0.42, 0.92), bev=0.004, seg=2, mat=BRASS, parent=root)

    # Architectural backdrop wall
    std.rbox("back_wall", (w + 0.8, 0.12, 2.80), loc=(0, 1.25, 1.40), bev=0.015, seg=3, mat=WALNUT if mode != "normal" else stone, parent=root)
    std.rbox("back_inlay", (w * 0.72, 0.04, 1.80), loc=(0, 1.18, 1.55), bev=0.010, seg=3, mat=stone if mode != "normal" else DARK_MARBLE, parent=root)

    # Sculptural stone planter with foliage beside desk
    px = w * 0.5 + 0.58
    craft.make_lathe("planter", [(0, 0), (0.26, 0), (0.34, 0.35), (0.31, 0.62), (0.27, 0.62), (0.25, 0.55), (0, 0.55)], 32, stone, root, loc=(px, -0.1, 0))
    for i in range(7):
        a = 2 * math.pi * i / 7
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(px + math.cos(a) * 0.12, -0.1 + math.sin(a) * 0.12, 0.78 + (i % 3) * 0.12))
        s = bpy.context.active_object
        s.name = f"foliage_{i}"
        s.scale = (1.0, 1.0, 1.4)
        s.data.materials.append(LEAF)
        s.parent = root
    return root


roots = [
    build_variant("lobby_atrium_normal_light", -6.2, "normal"),
    build_variant("lobby_atrium_warm_indian_lived_in", 0.0, "warm"),
    build_variant("lobby_atrium_premium_busy", 6.2, "premium"),
]

info = std.finish("lobby_atrium", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

