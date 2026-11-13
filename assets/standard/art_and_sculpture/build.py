"""Tier 6 Part 4 #62: art_and_sculpture — Gallery Pedestal, Abstract Bronze/Stone Sculpture & Framed Art."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

PLINTH = std._principled("ArtPlinth", std._srgb("#EAE6DF"), metal=0.0, rough=0.32)
DARK_PLINTH = std._principled("ArtDarkPl", std._srgb("#1E2126"), metal=0.05, rough=0.26)
BRONZE = std._principled("ArtBronze", std._srgb("#8C6239"), metal=0.90, rough=0.24)
BRASS = std._principled("ArtBrass", std._srgb("#C99E48"), metal=0.92, rough=0.20)
TRAVERTINE = std._principled("ArtTrav", std._srgb("#D6C7B2"), metal=0.0, rough=0.40)
CANVAS = std._principled("ArtCanvas", std._srgb("#F4EFE6"), metal=0.0, rough=0.65)
ACCENT_TEAL = std._principled("ArtTeal", std._srgb("#1F6E75"), metal=0.0, rough=0.45)
ACCENT_TERRA = std._principled("ArtTerra", std._srgb("#B85A3A"), metal=0.0, rough=0.50)


def make_twisted_ribbon_sculpture(name, mat, parent, loc=(0, 0, 1.05)):
    curve_data = bpy.data.curves.new(name + "_c", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.036
    curve_data.bevel_resolution = 6
    spline = curve_data.splines.new("NURBS")
    pts = []
    for i in range(16):
        t = 2.0 * math.pi * i / 15.0
        x = 0.18 * math.sin(t) + 0.07 * math.cos(2 * t)
        y = 0.14 * math.cos(t)
        z = 0.28 + 0.24 * math.sin(2 * t)
        pts.append((x, y, z))
    spline.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        spline.points[i].co = (x, y, z, 1.0)
    spline.use_cyclic_u = True
    obj = bpy.data.objects.new(name, curve_data)
    obj.location = loc
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    ped_mat = DARK_PLINTH if mode == "premium" else PLINTH
    sculp_mat = BRASS if mode == "premium" else (BRONZE if mode == "warm" else TRAVERTINE)

    # Gallery pedestal
    std.rbox("pedestal", (0.54, 0.54, 1.02), loc=(-0.48, 0, 0.51), bev=0.012, seg=3, mat=ped_mat, parent=root)
    std.rbox("sculp_base", (0.34, 0.34, 0.04), loc=(-0.48, 0, 1.04), bev=0.008, seg=2, mat=DARK_PLINTH, parent=root)
    make_twisted_ribbon_sculpture("ribbon_sculp", sculp_mat, root, loc=(-0.48, 0, 1.06))

    # Large framed relief wall artwork beside pedestal
    std.rbox("art_frame", (1.10, 0.055, 1.40), loc=(0.55, 0.12, 1.45), bev=0.008, seg=3, mat=BRASS if mode != "normal" else DARK_PLINTH, parent=root)
    std.rbox("art_canvas", (1.02, 0.025, 1.32), loc=(0.55, 0.10, 1.45), bev=0.004, seg=2, mat=CANVAS, parent=root)
    # Sculpted relief discs/arches on canvas
    std.cyl("relief_disc", 0.24, 0.025, loc=(0.45, 0.085, 1.60), rot=(math.pi / 2, 0, 0), mat=ACCENT_TERRA if mode == "warm" else ACCENT_TEAL, parent=root)
    std.torus("relief_ring", 0.18, 0.016, loc=(0.66, 0.082, 1.28), rot=(math.pi / 2, 0, 0), mat=sculp_mat, parent=root)
    return root


roots = [
    build_variant("art_and_sculpture_normal_light", -3.8, "normal"),
    build_variant("art_and_sculpture_warm_indian_lived_in", 0.0, "warm"),
    build_variant("art_and_sculpture_premium_busy", 3.8, "premium"),
]

info = std.finish("art_and_sculpture", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

