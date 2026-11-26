"""Tier 6 Part 4 #82: reflecting_pool_zen_garden — Basalt Reflecting Pool, Stepping Pads, River Boulders & Zen Lantern."""
import os, sys, math
import bpy, bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

BASALT = std._principled("ZGBasalt", std._srgb("#22262C"), metal=0.04, rough=0.38)
TRAVERTINE = std._principled("ZGTrav", std._srgb("#D8CBB8"), metal=0.0, rough=0.42)
SAND = std._principled("ZGSand", std._srgb("#CBBFA8"), metal=0.0, rough=0.88)
RIVER_ROCK = std._principled("ZGRock", std._srgb("#4A4F55"), metal=0.02, rough=0.62)
BRONZE = std._principled("ZGBronze", std._srgb("#8C6D46"), metal=0.88, rough=0.28)
MOSS = std._principled("ZGMoss", std._srgb("#3C623B"), metal=0.0, rough=0.78)
WATER = craft.make_glass_mat("ZGWater", "#4C7D82")


def make_boulder(name, rad, scale_xyz, loc, mat, parent, seed=0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad)
    for i, v in enumerate(bm.verts):
        n = 1.0 + 0.18 * math.sin(v.co.x * 5.0 + seed) * math.cos(v.co.y * 4.5 - seed) + 0.10 * math.sin(v.co.z * 6.0 + i * 0.3)
        v.co.x *= scale_xyz[0] * n
        v.co.y *= scale_xyz[1] * n
        v.co.z *= scale_xyz[2] * n
    mesh = bpy.data.meshes.new(f"{name}_m")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = loc
    obj.data.materials.append(mat)
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = 1
    mod.render_levels = 1
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    rim_m = TRAVERTINE if mode == "normal" else BASALT

    # Outer coping rim + recessed water basin
    std.rbox("pool_base", (3.60, 2.40, 0.16), loc=(0, 0, 0.08), bev=0.02, mat=rim_m, parent=root)
    std.rbox("water_plane", (3.24, 2.04, 0.04), loc=(0, 0, 0.16), bev=0.005, mat=WATER, parent=root)

    # Zen gravel island + raked ripple rings
    std.rbox("zen_island", (1.25, 1.35, 0.08), loc=(-0.85, 0.10, 0.18), bev=0.03, mat=SAND, parent=root)
    for r in (0.34, 0.44, 0.54):
        std.torus(f"rake_{r:.2f}", r, 0.012, loc=(-0.85, 0.10, 0.22), mat=SAND, parent=root)

    # Organic river boulders + moss cushion
    make_boulder("rock_lg", 0.26, (1.2, 0.9, 0.72), (-0.90, 0.12, 0.34), RIVER_ROCK, root, seed=1.1)
    make_boulder("rock_md", 0.16, (1.1, 1.0, 0.68), (-0.64, -0.05, 0.28), RIVER_ROCK, root, seed=2.4)
    make_boulder("moss_pad", 0.18, (1.3, 1.1, 0.35), (-0.88, 0.24, 0.25), MOSS, root, seed=3.7)

    # Floating travertine stepping pads across the reflecting pool
    steps = [(-0.05, -0.45), (0.48, -0.15), (0.98, 0.22), (1.32, 0.58)]
    for si, (sx, sy) in enumerate(steps):
        std.rbox(f"step_{si}", (0.46, 0.34, 0.06), loc=(sx, sy, 0.18), bev=0.02, mat=TRAVERTINE, parent=root)

    # Lathe-turned bronze zen lantern / water bowl on far corner
    craft.make_lathe("zen_lantern", [
        (0.0, 0.0), (0.14, 0.0), (0.12, 0.06), (0.06, 0.12),
        (0.06, 0.32), (0.18, 0.36), (0.18, 0.48), (0.24, 0.52), (0.0, 0.58),
    ], 32, BRONZE, root, loc=(1.15, -0.62, 0.16))
    return root


roots = [
    build_variant("reflecting_pool_zen_garden_normal_light", -4.8, "normal"),
    build_variant("reflecting_pool_zen_garden_warm_indian_lived_in", 0.0, "warm"),
    build_variant("reflecting_pool_zen_garden_premium_busy", 4.8, "premium"),
]
info = std.finish("reflecting_pool_zen_garden", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

