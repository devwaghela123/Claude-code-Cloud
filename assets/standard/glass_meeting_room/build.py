"""Tier 6 Part 4 #61: glass_meeting_room — Frameless Acoustic Glass Partition, Door & Minimal Table."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

GLASS = craft.make_glass_mat("GMRGlass", "#E6F0EE")
FRAME_BLK = std._principled("GMRBlk", std._srgb("#1E2228"), metal=0.80, rough=0.25)
FRAME_BRASS = std._principled("GMRBrass", std._srgb("#C99E48"), metal=0.90, rough=0.22)
WALNUT = std._principled("GMRWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.35)
OAK = std._principled("GMROak", std._srgb("#A47B52"), metal=0.0, rough=0.38)
FROST = std._principled("GMRFrost", std._srgb("#DCE4E6"), metal=0.0, rough=0.65)
LEATHER = std._principled("GMRLthr", std._srgb("#282C34"), metal=0.0, rough=0.40)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    frame = FRAME_BRASS if mode == "premium" else FRAME_BLK
    wood = OAK if mode == "normal" else WALNUT
    w = 3.6 if mode == "normal" else 4.2
    h = 2.6

    # Floor & ceiling acoustic channels + vertical mullions
    std.rbox("floor_ch", (w, 0.06, 0.04), loc=(0, 0, 0.02), bev=0.004, seg=2, mat=frame, parent=root)
    std.rbox("ceil_ch", (w, 0.06, 0.05), loc=(0, 0, h - 0.025), bev=0.004, seg=2, mat=frame, parent=root)
    for mx in (-w * 0.5, -0.55, 0.55, w * 0.5):
        std.rbox(f"mullion_{mx:.2f}", (0.04, 0.055, h), loc=(mx, 0, h / 2), bev=0.004, seg=2, mat=frame, parent=root)

    # Glass bays (left, center door, right)
    side_w = (w - 1.10) * 0.5 - 0.04
    for side, sx in (("l", -0.55 - side_w / 2 - 0.02), ("r", 0.55 + side_w / 2 + 0.02)):
        std.rbox(f"glass_{side}", (side_w, 0.016, h - 0.09), loc=(sx, 0, h / 2), bev=0.002, seg=1, mat=GLASS, parent=root)
        std.rbox(f"frost_{side}", (side_w - 0.02, 0.018, 0.36), loc=(sx, 0, 1.15), bev=0.002, seg=1, mat=FROST, parent=root)

    # Center frameless glass door + tubular pull handle
    std.rbox("door_glass", (1.04, 0.016, h - 0.09), loc=(0, 0, h / 2), bev=0.002, seg=1, mat=GLASS, parent=root)
    std.cyl("door_pull_f", 0.014, 0.72, loc=(-0.38, -0.045, 1.15), mat=frame, parent=root)
    std.cyl("door_pull_b", 0.014, 0.72, loc=(-0.38, 0.045, 1.15), mat=frame, parent=root)

    # Interior meeting table + 4 chairs behind glass
    std.rbox("in_table", (1.80, 0.90, 0.045), loc=(0, 1.15, 0.74), bev=0.012, seg=3, mat=wood, parent=root)
    for lx in (-0.70, 0.70):
        for ly in (-0.32, 0.32):
            craft.make_tapered_leg(f"tl_{lx}_{ly}", 0.018, 0.024, (lx, 1.15 + ly, 0), (lx, 1.15 + ly, 0.72), frame, root)
    for cx in (-0.45, 0.45):
        for cy, rz in ((0.65, 0.0), (1.65, math.pi)):
            std.rbox(f"ch_s_{cx}_{cy}", (0.44, 0.42, 0.06), loc=(cx, cy, 0.45), bev=0.02, seg=3, mat=LEATHER, parent=root)
            std.rbox(f"ch_b_{cx}_{cy}", (0.42, 0.06, 0.40), loc=(cx, cy - (0.18 if rz == 0 else -0.18), 0.68), bev=0.02, seg=3, mat=LEATHER, parent=root)
    return root


roots = [
    build_variant("glass_meeting_room_normal_light", -5.8, "normal"),
    build_variant("glass_meeting_room_warm_indian_lived_in", 0.0, "warm"),
    build_variant("glass_meeting_room_premium_busy", 5.8, "premium"),
]

info = std.finish("glass_meeting_room", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

