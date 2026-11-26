"""Tier 6 Part 4 #76: home_cinema — Tiered Theater Seating, Acoustic Wall & Cinema Screen."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

DARK_FABRIC = std._principled("HCFab", std._srgb("#1E222A"), metal=0.0, rough=0.72)
WALNUT = std._principled("HCWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.38)
LEATHER_BLK = std._principled("HCBlk", std._srgb("#1A1C20"), metal=0.0, rough=0.36)
LEATHER_COG = std._principled("HCCog", std._srgb("#8C4B28"), metal=0.0, rough=0.40)
LEATHER_VEL = std._principled("HCVel", std._srgb("#5E1E28"), metal=0.0, rough=0.65)
SCREEN_WHT = std._principled("HCScreen", std._srgb("#EEF2F5"), metal=0.0, rough=0.45)
BRASS = std._principled("HCBrass", std._srgb("#C99E48"), metal=0.90, rough=0.22)


def make_recliner(name, loc, seat_mat, parent):
    grp = bpy.data.objects.new(name, None)
    grp.location = loc
    bpy.context.scene.collection.objects.link(grp)
    grp.parent = parent

    std.rbox(name + "_base", (0.72, 0.78, 0.24), loc=(0, 0, 0.12), bev=0.020, seg=3, mat=seat_mat, parent=grp)
    std.rbox(name + "_seat", (0.58, 0.58, 0.16), loc=(0, 0.05, 0.30), bev=0.040, seg=4, mat=seat_mat, parent=grp)
    std.rbox(name + "_back", (0.58, 0.16, 0.62), loc=(0, -0.28, 0.62), rot=(-0.22, 0, 0), bev=0.040, seg=4, mat=seat_mat, parent=grp)
    for sx in (-0.34, 0.34):
        std.rbox(f"{name}_arm_{sx}", (0.14, 0.72, 0.22), loc=(sx, 0.02, 0.42), bev=0.030, seg=3, mat=seat_mat, parent=grp)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    seat_m = LEATHER_VEL if mode == "premium" else (LEATHER_COG if mode == "warm" else LEATHER_BLK)

    # Acoustic rear & screen wall + wide projection screen (at +Y facing camera)
    std.rbox("screen_wall", (3.60, 0.12, 2.40), loc=(0, 1.65, 1.20), bev=0.012, seg=3, mat=DARK_FABRIC, parent=root)
    std.rbox("proj_frame", (2.86, 0.05, 1.48), loc=(0, 1.56, 1.32), bev=0.008, seg=2, mat=BRASS if mode == "premium" else WALNUT, parent=root)
    std.rbox("proj_screen", (2.76, 0.02, 1.38), loc=(0, 1.54, 1.32), bev=0.004, seg=2, mat=SCREEN_WHT, parent=root)

    # Tiered cinema floor risers
    std.rbox("riser_1", (3.40, 1.25, 0.22), loc=(0, -1.05, 0.11), bev=0.012, seg=2, mat=DARK_FABRIC, parent=root)
    for rx in (-0.82, 0.0, 0.82):
        make_recliner(f"rec_f_{rx}", (rx, 0.05, 0.0), seat_m, root)
        make_recliner(f"rec_r_{rx}", (rx, -1.05, 0.22), seat_m, root)
    return root


roots = [
    build_variant("home_cinema_normal_light", -5.2, "normal"),
    build_variant("home_cinema_warm_indian_lived_in", 0.0, "warm"),
    build_variant("home_cinema_premium_busy", 5.2, "premium"),
]

info = std.finish("home_cinema", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

