"""Tier 6 Part 1 #15: cars_and_road — Unbranded mid-market hatchback, sedan & compact SUV on road & kerb."""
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


def make_car_silhouette(name, pts_xz, width, mat, parent):
    """Extrude a smooth side-profile polygon along Y and bevel + subsurf so it reads as an organic car shell."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    verts_l = [bm.verts.new((x, -width * 0.5, z)) for (x, z) in pts_xz]
    verts_r = [bm.verts.new((x, width * 0.5, z)) for (x, z) in pts_xz]
    bm.faces.new(verts_l)
    bm.faces.new(list(reversed(verts_r)))
    n = len(pts_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([verts_l[i], verts_l[j], verts_r[j], verts_r[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    craft.link_obj(obj, parent)
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.08
    bev.segments = 4
    bev.limit_method = "NONE"
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def build_car_bay(name, origin_x, style, paint_hex):
    r = std.root(f"cars_and_road__{name}", loc=(origin_x, 0, 0))
    road_m = std._principled(f"{name}_road", std._srgb("#323539"), rough=0.72)
    kerb_m = std._principled(f"{name}_kerb", std._srgb("#C9C6BE"), rough=0.60)
    paint_m = std._principled(f"{name}_paint", std._srgb(paint_hex), metal=0.45, rough=0.18)
    glass_m = std._principled(f"{name}_gl", std._srgb("#18222B"), metal=0.15, rough=0.06)
    tyre_m = std._principled(f"{name}_tyre", std._srgb("#1A1C1E"), rough=0.78)
    alloy_m = std._principled(f"{name}_alloy", std._srgb("#C8CDD2"), metal=0.90, rough=0.18)
    head_m = std._principled(f"{name}_head", std._srgb("#F5F8FF"), rough=0.10)
    tail_m = std._principled(f"{name}_tail", std._srgb("#C42626"), rough=0.16)

    # Asphalt road + raised concrete kerb
    std.rbox("road", (4.80, 2.30, 0.08), (0, 0, 0.04), bev=0.006, mat=road_m, parent=r)
    std.rbox("kerb", (4.80, 0.22, 0.16), (0, 1.04, 0.08), bev=0.015, mat=kerb_m, parent=r)

    if style == "hatch":
        pts = [(-1.85, 0.24), (-1.92, 0.62), (-1.45, 0.92), (-1.15, 1.48), (0.35, 1.50),
               (0.95, 1.00), (1.78, 0.86), (1.92, 0.45), (1.82, 0.24)]
        wx = (-1.18, 1.18)
        w = 1.66
    elif style == "sedan":
        pts = [(-2.15, 0.24), (-2.22, 0.68), (-1.65, 0.94), (-1.05, 1.44), (0.35, 1.45),
               (0.95, 0.96), (2.05, 0.82), (2.18, 0.44), (2.08, 0.24)]
        wx = (-1.35, 1.35)
        w = 1.72
    else:
        pts = [(-2.08, 0.30), (-2.16, 0.80), (-1.75, 1.15), (-1.35, 1.66), (0.40, 1.66),
               (1.00, 1.16), (1.98, 1.02), (2.12, 0.52), (2.00, 0.30)]
        wx = (-1.30, 1.30)
        w = 1.78

    make_car_silhouette("body", pts, w, paint_m, r)
    # Cabin greenhouse glazing strip
    make_car_silhouette("cabin_glass", [(-1.25, 0.98), (-0.98, 1.40), (0.30, 1.42), (0.82, 0.98)],
                        w + 0.01, glass_m, r)

    # Wheels + alloy hubs
    for xw in wx:
        for yw in (-w * 0.47, w * 0.47):
            std.cyl(f"tyre_{xw:.2f}_{yw:.2f}", 0.31, 0.21, (xw, yw, 0.31 + 0.08),
                    rot=(math.pi / 2, 0, 0), mat=tyre_m, parent=r)
            std.cyl(f"alloy_{xw:.2f}_{yw:.2f}", 0.20, 0.225, (xw, yw, 0.31 + 0.08),
                    rot=(math.pi / 2, 0, 0), mat=alloy_m, parent=r)

    # Headlights & taillights
    fx = pts[-2][0] - 0.03
    rx = pts[1][0] + 0.03
    for ly in (-w * 0.34, w * 0.34):
        std.rbox(f"headlight_{ly:.2f}", (0.12, 0.24, 0.11), (fx, ly, 0.72), bev=0.02, mat=head_m, parent=r)
        std.rbox(f"taillight_{ly:.2f}", (0.10, 0.26, 0.11), (rx, ly, 0.78), bev=0.02, mat=tail_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_car_bay("normal_light", -5.4, "hatch", "#D7DCE0"),
        build_car_bay("warm_indian_lived_in", 0.0, "sedan", "#8D2B2B"),
        build_car_bay("premium_busy", 5.4, "suv", "#24303C"),
    ]
    stats = std.finish("cars_and_road", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

