"""Tier 6 Part 4 #70: marble_dining_set — Sculpted Oval Marble Dining Table + Curved Chairs."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

CALACATTA = std._principled("MDSCalacatta", std._srgb("#EFECE6"), metal=0.0, rough=0.16)
TRAVERTINE = std._principled("MDSTrav", std._srgb("#D8CBB8"), metal=0.0, rough=0.30)
NERO = std._principled("MDSNero", std._srgb("#1E2126"), metal=0.06, rough=0.18)
WALNUT = std._principled("MDSWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.34)
BRASS = std._principled("MDSBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
BOUCLE = std._principled("MDSBoucle", std._srgb("#EAE4D8"), metal=0.0, rough=0.75)
VELVET = std._principled("MDSVelvet", std._srgb("#8C4A32"), metal=0.0, rough=0.68)


def make_oval_top(name, rx, ry, thick, mat, parent, loc=(0, 0, 0.75)):
    mesh = bpy.data.meshes.new(name + "_m")
    segs = 40
    pts = [(rx * math.cos(2 * math.pi * i / segs), ry * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    verts = [(x, y, -thick / 2) for (x, y) in pts] + [(x, y, thick / 2) for (x, y) in pts]
    n = len(pts)
    faces = [list(reversed(range(n))), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.018
    bev.segments = 4
    return obj


def make_dining_chair(name, loc, rot_z, fab_mat, leg_mat, parent):
    grp = bpy.data.objects.new(name, None)
    grp.location = loc
    grp.rotation_euler = (0, 0, rot_z)
    bpy.context.scene.collection.objects.link(grp)
    grp.parent = parent

    std.rbox(name + "_seat", (0.48, 0.46, 0.08), loc=(0, 0, 0.46), bev=0.030, seg=4, mat=fab_mat, parent=grp)
    std.rbox(name + "_back", (0.48, 0.08, 0.36), loc=(0, 0.20, 0.68), rot=(0.14, 0, 0), bev=0.032, seg=4, mat=fab_mat, parent=grp)
    for lx in (-0.20, 0.20):
        for ly in (-0.18, 0.18):
            craft.make_tapered_leg(f"{name}_l_{lx}_{ly}", 0.012, 0.018, (lx, ly, 0), (lx * 0.92, ly * 0.92, 0.43), leg_mat, grp)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    stone = NERO if mode == "premium" else (TRAVERTINE if mode == "warm" else CALACATTA)
    fab = VELVET if mode == "warm" else BOUCLE
    leg_m = BRASS if mode == "premium" else WALNUT

    make_oval_top("dining_top", 1.25, 0.62, 0.05, stone, root, loc=(0, 0, 0.75))
    for px in (-0.52, 0.52):
        craft.make_lathe(f"ped_{px}", [
            (0.0, 0.0), (0.28, 0.0), (0.22, 0.12), (0.16, 0.40), (0.22, 0.68), (0.26, 0.725), (0.0, 0.725)
        ], 36, stone, root, loc=(px, 0, 0))

    # 6 curved dining chairs
    for i, cx in enumerate((-0.65, 0.0, 0.65)):
        make_dining_chair(f"ch_n_{i}", (cx, 0.76, 0), 0.0, fab, leg_m, root)
        make_dining_chair(f"ch_s_{i}", (cx, -0.76, 0), math.pi, fab, leg_m, root)
    return root


roots = [
    build_variant("marble_dining_set_normal_light", -4.6, "normal"),
    build_variant("marble_dining_set_warm_indian_lived_in", 0.0, "warm"),
    build_variant("marble_dining_set_premium_busy", 4.6, "premium"),
]

info = std.finish("marble_dining_set", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

