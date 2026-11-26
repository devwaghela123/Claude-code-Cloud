"""Tier 6 Part 5 #84: arrows_3d — Swept curved airflow & directional 3D arrows (cool air, warm exhaust, circular flow)."""
import math
import os
import sys

import bpy
import bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def make_curved_arrow(name, pts, radius, mat, parent):
    curve_data = bpy.data.curves.new(name + "_curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 4
    curve_data.use_fill_caps = True
    spline = curve_data.splines.new("NURBS")
    spline.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        spline.points[i].co = (x, y, z, 1.0)
    spline.use_endpoint_u = True
    obj = bpy.data.objects.new(name, curve_data)
    craft.link_obj(obj, parent)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.active_object
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True

    # Arrowhead cone at end
    p_prev = pts[-2]
    p_end = pts[-1]
    dx, dy, dz = p_end[0] - p_prev[0], p_end[1] - p_prev[1], p_end[2] - p_prev[2]
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=radius * 2.4, depth=radius * 4.5, location=p_end)
    cone = bpy.context.active_object
    cone.name = name + "_head"
    from mathutils import Vector
    vec = Vector((dx, dy, dz)).normalized()
    cone.rotation_mode = "QUATERNION"
    cone.rotation_quaternion = vec.to_track_quat("Z", "Y")
    cone.data.materials.append(mat)
    for p in cone.data.polygons:
        p.use_smooth = True
    craft.link_obj(cone, parent)
    return obj


def build_arrows(name, origin_x, color_hex, metal=0.25):
    r = std.root(f"arrows_3d__{name}", loc=(origin_x, 0, 0))
    mat = std._principled(f"{name}_mat", std._srgb(color_hex), metal=metal, rough=0.22)
    base_m = std._principled(f"{name}_base", std._srgb("#D8DADC"), rough=0.45)

    std.rbox("plinth", (1.20, 0.45, 0.04), (0, 0, 0.02), bev=0.008, mat=base_m, parent=r)
    make_curved_arrow("arrow_1", [(-0.45, 0, 0.14), (-0.15, 0, 0.44), (0.20, 0, 0.50), (0.45, 0, 0.34)], 0.036, mat, r)
    make_curved_arrow("arrow_2", [(-0.45, -0.14, 0.12), (-0.10, -0.14, 0.28), (0.25, -0.14, 0.32), (0.45, -0.14, 0.20)], 0.026, mat, r)
    return r


def main():
    std.reset()
    roots = [
        build_arrows("normal_light", -2.2, "#2D8AD8", metal=0.10),
        build_arrows("warm_indian_lived_in", 0.0, "#E06A28", metal=0.20),
        build_arrows("premium_busy", 2.2, "#D4AF63", metal=0.85),
    ]
    stats = std.finish("arrows_3d", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

