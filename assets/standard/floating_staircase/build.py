"""Tier 6 Part 4 #65: floating_staircase — Cantilevered Oak/Walnut Treads, Glass Balustrade & Brass Handrail."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

OAK = std._principled("StairOak", std._srgb("#A47B52"), metal=0.0, rough=0.38)
WALNUT = std._principled("StairWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
PLASTER = std._principled("StairWall", std._srgb("#E8E4DC"), metal=0.0, rough=0.55)
DARK_WALL = std._principled("StairDarkW", std._srgb("#22262C"), metal=0.05, rough=0.45)
BRASS = std._principled("StairBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
STEEL = std._principled("StairSteel", std._srgb("#2C3038"), metal=0.85, rough=0.25)
GLASS = craft.make_glass_mat("StairGlass", "#E6F0EE")


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    wood = OAK if mode == "normal" else WALNUT
    wall_m = DARK_WALL if mode == "premium" else PLASTER
    rail_m = BRASS if mode != "normal" else STEEL

    n_steps = 10
    rise = 0.18
    run = 0.28
    total_y = n_steps * run
    total_z = n_steps * rise

    # Structural stringer wall on left side
    std.rbox("stringer_wall", (0.22, total_y + 0.50, total_z + 0.60), loc=(-0.65, total_y / 2 - 0.15, (total_z + 0.60) / 2), bev=0.012, seg=3, mat=wall_m, parent=root)

    # Cantilevered thick treads
    for i in range(n_steps):
        ty = i * run
        tz = (i + 1) * rise
        std.rbox(f"tread_{i}", (1.10, 0.30, 0.065), loc=(0.0, ty, tz - 0.0325), bev=0.010, seg=3, mat=wood, parent=root)
        # Concealed steel bracket collar at wall
        std.rbox(f"collar_{i}", (0.04, 0.28, 0.08), loc=(-0.53, ty, tz - 0.0325), bev=0.004, seg=2, mat=rail_m, parent=root)

    # Frameless glass balustrade on open right side (ramped panel via quad mesh)
    mesh = bpy.data.meshes.new("balustrade_m")
    gx = 0.56
    y0, y1 = -0.10, total_y - 0.10
    z0, z1 = 0.18, total_z
    h_g = 0.96
    verts = [
        (gx - 0.008, y0, z0), (gx - 0.008, y1, z1), (gx - 0.008, y1, z1 + h_g), (gx - 0.008, y0, z0 + h_g),
        (gx + 0.008, y0, z0), (gx + 0.008, y1, z1), (gx + 0.008, y1, z1 + h_g), (gx + 0.008, y0, z0 + h_g),
    ]
    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    gobj = bpy.data.objects.new("glass_balustrade", mesh)
    gobj.data.materials.append(GLASS)
    bpy.context.scene.collection.objects.link(gobj)
    gobj.parent = root

    # Exact-span cylindrical handrail using craft.make_tapered_leg
    craft.make_tapered_leg("handrail", 0.022, 0.022, (gx, y0, z0 + h_g + 0.02), (gx, y1, z1 + h_g + 0.02), rail_m, root)
    return root


roots = [
    build_variant("floating_staircase_normal_light", -4.5, "normal"),
    build_variant("floating_staircase_warm_indian_lived_in", 0.0, "warm"),
    build_variant("floating_staircase_premium_busy", 4.5, "premium"),
]

info = std.finish("floating_staircase", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

