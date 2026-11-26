"""Tier 6 #93: charts_3d — 3D Bar, Donut/Pie & Rising Curve Charts."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

BASE_MAT = std._principled("ChartBase", std._srgb("#ECEEF1"), metal=0.0, rough=0.38)
DARK_BASE = std._principled("ChartDarkBase", std._srgb("#1E2229"), metal=0.1, rough=0.32)
BLUE = std._principled("ChartBlue", std._srgb("#2B6CB0"), metal=0.05, rough=0.28)
TEAL = std._principled("ChartTeal", std._srgb("#1F9D8B"), metal=0.05, rough=0.28)
AMBER = std._principled("ChartAmber", std._srgb("#DD6B20"), metal=0.05, rough=0.30)
GOLD = std._principled("ChartGold", std._srgb("#C99E48"), metal=0.85, rough=0.22)
SLATE = std._principled("ChartSlate", std._srgb("#4A5568"), metal=0.15, rough=0.35)


def make_wedge(name, r_in, r_out, height, a0, a1, mat, parent, loc=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name + "_m")
    segs = max(8, int((a1 - a0) / (2 * math.pi) * 48))
    verts = []
    faces = []
    for i in range(segs + 1):
        a = a0 + (a1 - a0) * i / segs
        ca, sa = math.cos(a), math.sin(a)
        verts.extend([
            (r_in * ca, r_in * sa, 0.0),
            (r_out * ca, r_out * sa, 0.0),
            (r_out * ca, r_out * sa, height),
            (r_in * ca, r_in * sa, height),
        ])
    for i in range(segs):
        b = i * 4
        n = (i + 1) * 4
        faces.append((b + 0, b + 1, n + 1, n + 0))
        faces.append((b + 2, b + 3, n + 3, n + 2))
        faces.append((b + 1, b + 2, n + 2, n + 1))
        faces.append((b + 3, b + 0, n + 0, n + 3))
    faces.append((0, 3, 2, 1))
    e = segs * 4
    faces.append((e + 0, e + 1, e + 2, e + 3))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def make_curve_ribbon(name, pts, radius, mat, parent):
    curve_data = bpy.data.curves.new(name + "_c", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new("NURBS")
    spline.points.add(len(pts) - 1)
    for idx, (x, y, z) in enumerate(pts):
        spline.points[idx].co = (x, y, z, 1.0)
    spline.use_endpoint_u = True
    spline.order_u = min(4, len(pts))
    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    base_mat = DARK_BASE if mode == "premium" else BASE_MAT
    std.rbox("plinth", (1.25, 0.65, 0.05), loc=(0, 0, 0.025), bev=0.012, seg=3, mat=base_mat, parent=root)

    if mode == "normal":
        # 5 rounded ascending bars + smooth trend curve above
        heights = [0.18, 0.28, 0.36, 0.48, 0.62]
        mats = [SLATE, SLATE, BLUE, BLUE, TEAL]
        pts = []
        for i, h in enumerate(heights):
            px = -0.40 + i * 0.20
            std.rbox(f"bar_{i}", (0.12, 0.16, h), loc=(px, 0.04, 0.05 + h / 2), bev=0.015, seg=3, mat=mats[i], parent=root)
            pts.append((px, -0.10, 0.08 + h + 0.06))
        make_curve_ribbon("trend_line", pts, 0.016, AMBER, root)
        for i, (px, py, pz) in enumerate(pts):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.026, location=(px, py, pz))
            dot = bpy.context.active_object
            dot.name = f"dot_{i}"
            dot.data.materials.append(AMBER)
            dot.parent = root
    elif mode == "warm":
        # Exploded 3-slice 3D donut chart
        slices = [
            (0.0, 2.5, 0.11, TEAL, (0.0, 0.0)),
            (2.55, 4.4, 0.13, AMBER, (-0.025, 0.015)),
            (4.45, 6.22, 0.10, BLUE, (0.02, -0.02)),
        ]
        for idx, (a0, a1, h, m, (dx, dy)) in enumerate(slices):
            make_wedge(f"donut_{idx}", 0.13, 0.28, h, a0, a1, m, root, loc=(dx, dy, 0.05))
    else:
        # Dual-series bar + rising brushed-gold curve
        heights_a = [0.22, 0.34, 0.44, 0.58]
        heights_b = [0.16, 0.26, 0.38, 0.50]
        pts = []
        for i in range(4):
            px = -0.36 + i * 0.24
            std.rbox(f"bar_a_{i}", (0.08, 0.12, heights_a[i]), loc=(px - 0.045, 0.06, 0.05 + heights_a[i] / 2), bev=0.012, seg=3, mat=TEAL, parent=root)
            std.rbox(f"bar_b_{i}", (0.08, 0.12, heights_b[i]), loc=(px + 0.045, 0.06, 0.05 + heights_b[i] / 2), bev=0.012, seg=3, mat=SLATE, parent=root)
            pts.append((px, -0.10, 0.10 + heights_a[i] + 0.06))
        make_curve_ribbon("gold_curve", pts, 0.018, GOLD, root)
        for i, (px, py, pz) in enumerate(pts):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028, location=(px, py, pz))
            dot = bpy.context.active_object
            dot.name = f"gold_dot_{i}"
            dot.data.materials.append(GOLD)
            dot.parent = root
    return root


roots = [
    build_variant("charts_3d_normal_light", -2.0, "normal"),
    build_variant("charts_3d_warm_indian_lived_in", 0.0, "warm"),
    build_variant("charts_3d_premium_busy", 2.0, "premium"),
]

info = std.finish("charts_3d", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

