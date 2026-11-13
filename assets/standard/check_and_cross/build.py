"""Tier 6 #94: check_and_cross — 3D Checkmark, Cross, Warning & Info Badges."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

BASE_MAT = std._principled("BadgeBase", std._srgb("#F1F3F5"), metal=0.0, rough=0.35)
DARK_BASE = std._principled("BadgeDark", std._srgb("#1E2229"), metal=0.1, rough=0.30)
GREEN = std._principled("CheckGreen", std._srgb("#229A5A"), metal=0.05, rough=0.25)
RED = std._principled("CrossRed", std._srgb("#D63939"), metal=0.05, rough=0.25)
AMBER = std._principled("WarnAmber", std._srgb("#E08E1B"), metal=0.08, rough=0.25)
BLUE = std._principled("InfoBlue", std._srgb("#2B6CB0"), metal=0.08, rough=0.25)
WHITE = std._principled("IconWhite", std._srgb("#F8FAFC"), metal=0.0, rough=0.28)
GOLD = std._principled("RimGold", std._srgb("#C99E48"), metal=0.88, rough=0.22)


def make_swept_stroke(name, pts, r, mat, parent):
    curve_data = bpy.data.curves.new(name + "_c", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = r
    curve_data.bevel_resolution = 4
    curve_data.use_fill_caps = True
    spline = curve_data.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        spline.points[i].co = (x, y, z, 1.0)
    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    base_mat = DARK_BASE if mode == "premium" else BASE_MAT
    std.rbox("plinth", (1.20, 0.45, 0.04), loc=(0, 0, 0.02), bev=0.012, seg=3, mat=base_mat, parent=root)

    if mode == "normal":
        # Green check disc + Red cross disc
        std.cyl("check_disc", 0.20, 0.06, loc=(-0.28, 0.0, 0.28), rot=(math.pi / 2, 0, 0), mat=GREEN, parent=root)
        make_swept_stroke("check_mark", [(-0.37, -0.04, 0.28), (-0.30, -0.04, 0.21), (-0.18, -0.04, 0.35)], 0.026, WHITE, root)

        std.cyl("cross_disc", 0.20, 0.06, loc=(0.28, 0.0, 0.28), rot=(math.pi / 2, 0, 0), mat=RED, parent=root)
        make_swept_stroke("cross_a", [(0.19, -0.04, 0.19), (0.37, -0.04, 0.37)], 0.025, WHITE, root)
        make_swept_stroke("cross_b", [(0.19, -0.04, 0.37), (0.37, -0.04, 0.19)], 0.025, WHITE, root)
    elif mode == "warm":
        # Rounded warning triangle + info badge
        std.cyl("warn_tri", 0.22, 0.06, seg=3, loc=(-0.28, 0.0, 0.25), rot=(math.pi / 2, 0, 0), mat=AMBER, parent=root)
        make_swept_stroke("warn_bar", [(-0.28, -0.04, 0.33), (-0.28, -0.04, 0.23)], 0.020, WHITE, root)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(-0.28, -0.04, 0.17))
        d1 = bpy.context.active_object
        d1.name = "warn_dot"
        d1.data.materials.append(WHITE)
        d1.parent = root

        std.cyl("info_disc", 0.20, 0.06, loc=(0.28, 0.0, 0.28), rot=(math.pi / 2, 0, 0), mat=BLUE, parent=root)
        make_swept_stroke("info_stem", [(0.28, -0.04, 0.31), (0.28, -0.04, 0.20)], 0.022, WHITE, root)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.024, location=(0.28, -0.04, 0.37))
        d2 = bpy.context.active_object
        d2.name = "info_dot"
        d2.data.materials.append(WHITE)
        d2.parent = root
    else:
        # Premium gold-rimmed check, warning, info trio
        std.cyl("p_check", 0.17, 0.05, loc=(-0.38, 0.0, 0.26), rot=(math.pi / 2, 0, 0), mat=GREEN, parent=root)
        std.torus("p_check_rim", 0.17, 0.014, loc=(-0.38, 0.0, 0.26), rot=(math.pi / 2, 0, 0), mat=GOLD, parent=root)
        make_swept_stroke("p_check_stroke", [(-0.45, -0.035, 0.26), (-0.39, -0.035, 0.20), (-0.30, -0.035, 0.32)], 0.022, WHITE, root)

        std.cyl("p_warn", 0.18, 0.05, seg=3, loc=(0.0, 0.0, 0.24), rot=(math.pi / 2, 0, 0), mat=AMBER, parent=root)
        make_swept_stroke("p_warn_bar", [(0.0, -0.035, 0.31), (0.0, -0.035, 0.22)], 0.018, WHITE, root)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.020, location=(0.0, -0.035, 0.165))
        wd = bpy.context.active_object
        wd.name = "p_warn_dot"
        wd.data.materials.append(WHITE)
        wd.parent = root

        std.cyl("p_cross", 0.17, 0.05, loc=(0.38, 0.0, 0.26), rot=(math.pi / 2, 0, 0), mat=RED, parent=root)
        std.torus("p_cross_rim", 0.17, 0.014, loc=(0.38, 0.0, 0.26), rot=(math.pi / 2, 0, 0), mat=GOLD, parent=root)
        make_swept_stroke("p_cross_a", [(0.31, -0.035, 0.19), (0.45, -0.035, 0.33)], 0.020, WHITE, root)
        make_swept_stroke("p_cross_b", [(0.31, -0.035, 0.33), (0.45, -0.035, 0.19)], 0.020, WHITE, root)
    return root


roots = [
    build_variant("check_and_cross_normal_light", -2.0, "normal"),
    build_variant("check_and_cross_warm_indian_lived_in", 0.0, "warm"),
    build_variant("check_and_cross_premium_busy", 2.0, "premium"),
]

info = std.finish("check_and_cross", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

