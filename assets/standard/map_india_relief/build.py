"""Tier 6 Part 5 #92: map_india_relief — Sculpted 3D relief map of India on plinth with city pin markers."""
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


# Clean simplified India polygon (x = East-West, y = North-South, centered)
INDIA_PTS = [
    (-0.08, 0.56), (0.04, 0.54), (0.08, 0.42), (0.18, 0.34), (0.28, 0.28),
    (0.42, 0.30), (0.50, 0.34), (0.54, 0.22), (0.46, 0.12), (0.38, 0.16),
    (0.34, 0.08), (0.24, 0.02), (0.14, -0.10), (0.06, -0.24), (0.02, -0.44),
    (-0.04, -0.52), (-0.10, -0.42), (-0.16, -0.22), (-0.22, -0.02),
    (-0.24, 0.10), (-0.36, 0.14), (-0.38, 0.24), (-0.28, 0.34), (-0.18, 0.44),
]


def make_relief_slab(name, pts, height, loc_z, mat, parent):
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, loc_z)) for (x, y) in pts]
    top = [bm.verts.new((x, y, loc_z + height)) for (x, y) in pts]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    craft.link_obj(obj, parent)
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.008
    bev.segments = 2
    return obj


def build_map(name, origin_x, base_hex, map_hex, pin_hex):
    r = std.root(f"map_india_relief__{name}", loc=(origin_x, 0, 0))
    base_m = std._principled(f"{name}_base", std._srgb(base_hex), rough=0.38)
    map_m = std._principled(f"{name}_map", std._srgb(map_hex), metal=0.25, rough=0.28)
    pin_m = std._principled(f"{name}_pin", std._srgb(pin_hex), metal=0.75, rough=0.20)

    std.rbox("plinth", (1.25, 1.35, 0.06), (0, 0, 0.03), bev=0.012, seg=3, mat=base_m, parent=r)
    make_relief_slab("india_body", INDIA_PTS, 0.05, 0.06, map_m, r)

    # Key city marker pins (Delhi, Mumbai, Bengaluru, Chennai, Kolkata)
    pin_prof = [(0.002, 0.0), (0.008, 0.06), (0.028, 0.11), (0.026, 0.14), (0.001, 0.15)]
    for cname, (cx, cy) in [("del", (-0.06, 0.28)), ("bom", (-0.20, 0.02)), ("blr", (-0.06, -0.26)),
                             ("maa", (0.04, -0.24)), ("ccu", (0.28, 0.12))]:
        craft.make_lathe(f"pin_{cname}", pin_prof, 24, pin_m, r, loc=(cx, cy, 0.11))

    return r


def main():
    std.reset()
    roots = [
        build_map("normal_light", -2.2, "#E4E6E8", "#3578B5", "#E05A2B"),
        build_map("warm_indian_lived_in", 0.0, "#EFE6D6", "#C87A3B", "#1F6FEB"),
        build_map("premium_busy", 2.2, "#22252A", "#D4AF63", "#FFFFFF"),
    ]
    stats = std.finish("map_india_relief", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

