"""Tier 6 #98: flow_ribbons — Swept 3D Air & Coolant Flow Ribbons."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

COOL_BLUE = std._principled("FlowBlue", std._srgb("#2B8CBE"), metal=0.10, rough=0.24)
COOL_TEAL = std._principled("FlowTeal", std._srgb("#14B8A6"), metal=0.10, rough=0.24)
WARM_CORAL = std._principled("FlowCoral", std._srgb("#EA580C"), metal=0.10, rough=0.26)
GOLD = std._principled("FlowGold", std._srgb("#C99E48"), metal=0.88, rough=0.20)
BASE_LIGHT = std._principled("FlowBaseLight", std._srgb("#E2E8F0"), metal=0.0, rough=0.38)
BASE_DARK = std._principled("FlowBaseDark", std._srgb("#1E2229"), metal=0.1, rough=0.30)


def make_ribbon(name, pts, width, mat, parent):
    curve_data = bpy.data.curves.new(name + "_c", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.extrude = width
    curve_data.bevel_depth = 0.008
    curve_data.bevel_resolution = 3
    spline = curve_data.splines.new("NURBS")
    spline.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        spline.points[i].co = (x, y, z, 1.0)
    spline.use_endpoint_u = True
    spline.order_u = 4
    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def make_cone_head(name, r, h, loc, rot, mat, parent):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=0.0, depth=h, location=loc, rotation=rot)
    c = bpy.context.active_object
    c.name = name
    c.data.materials.append(mat)
    c.parent = parent
    return c


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    std.rbox("plinth", (1.20, 0.50, 0.04), loc=(0, 0, 0.02), bev=0.012, seg=3, mat=BASE_DARK if mode == "premium" else BASE_LIGHT, parent=root)

    pts_a = [(-0.46, -0.06, 0.14), (-0.18, 0.08, 0.36), (0.14, -0.08, 0.22), (0.44, 0.04, 0.44)]
    pts_b = [(-0.44, 0.08, 0.38), (-0.14, -0.08, 0.18), (0.18, 0.08, 0.38), (0.46, -0.04, 0.16)]

    if mode == "normal":
        make_ribbon("cool_stream", pts_a, 0.032, COOL_BLUE, root)
        make_cone_head("head_a", 0.045, 0.09, loc=(0.47, 0.04, 0.46), rot=(0, math.radians(65), 0), mat=COOL_BLUE, parent=root)
    elif mode == "warm":
        make_ribbon("warm_stream", pts_b, 0.030, WARM_CORAL, root)
        make_ribbon("cool_return", pts_a, 0.026, COOL_TEAL, root)
        make_cone_head("head_w", 0.040, 0.08, loc=(0.48, -0.04, 0.14), rot=(0, math.radians(110), 0), mat=WARM_CORAL, parent=root)
        make_cone_head("head_c", 0.040, 0.08, loc=(0.47, 0.04, 0.46), rot=(0, math.radians(65), 0), mat=COOL_TEAL, parent=root)
    else:
        make_ribbon("p_cool", pts_a, 0.032, COOL_TEAL, root)
        make_ribbon("p_gold", pts_b, 0.028, GOLD, root)
        make_cone_head("p_head_c", 0.042, 0.085, loc=(0.47, 0.04, 0.46), rot=(0, math.radians(65), 0), mat=COOL_TEAL, parent=root)
        make_cone_head("p_head_g", 0.042, 0.085, loc=(0.48, -0.04, 0.14), rot=(0, math.radians(110), 0), mat=GOLD, parent=root)
    return root


roots = [
    build_variant("flow_ribbons_normal_light", -2.0, "normal"),
    build_variant("flow_ribbons_warm_indian_lived_in", 0.0, "warm"),
    build_variant("flow_ribbons_premium_busy", 2.0, "premium"),
]

info = std.finish("flow_ribbons", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

