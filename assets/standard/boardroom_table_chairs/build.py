"""Tier 6 Part 4 #56: boardroom_table_chairs — Sculpted boat-shaped boardroom table + executive leather chairs."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

WALNUT = std._principled("BrdWalnut", std._srgb("#4A301F"), metal=0.0, rough=0.32)
MARBLE = std._principled("BrdMarble", std._srgb("#EAE6DF"), metal=0.0, rough=0.20)
OBSIDIAN = std._principled("BrdObsidian", std._srgb("#1B1E23"), metal=0.05, rough=0.22)
BRASS = std._principled("BrdBrass", std._srgb("#C99E48"), metal=0.90, rough=0.20)
CHROME = std._principled("BrdChrome", std._srgb("#D1D5DB"), metal=0.92, rough=0.16)
LEATHER_TAN = std._principled("BrdTan", std._srgb("#8C5230"), metal=0.0, rough=0.42)
LEATHER_BLK = std._principled("BrdBlk", std._srgb("#1E2024"), metal=0.0, rough=0.38)
LEATHER_CRM = std._principled("BrdCrm", std._srgb("#DDD4C6"), metal=0.0, rough=0.45)


def make_boat_top(name, length, width, thick, mat, parent, loc=(0, 0, 0.75)):
    mesh = bpy.data.meshes.new(name + "_m")
    segs = 32
    pts = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        # Superellipse boat profile (fuller ends, gentle curve)
        sx = (abs(ca) ** 0.72) * (1 if ca >= 0 else -1) * (length * 0.5)
        sy = (abs(sa) ** 0.78) * (1 if sa >= 0 else -1) * (width * 0.5)
        pts.append((sx, sy))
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
    bev.width = 0.015
    bev.segments = 3
    return obj


def make_exec_chair(name, loc, rot_z, leather_mat, metal_mat, parent):
    grp = bpy.data.objects.new(name, None)
    grp.location = loc
    grp.rotation_euler = (0, 0, rot_z)
    bpy.context.scene.collection.objects.link(grp)
    grp.parent = parent

    # 5-star sculpted base
    std.cyl(name + "_stem", 0.025, 0.36, loc=(0, 0, 0.24), mat=metal_mat, parent=grp)
    for i in range(5):
        a = 2 * math.pi * i / 5
        craft.make_tapered_leg(
            f"{name}_foot_{i}", 0.014, 0.020,
            (math.cos(a) * 0.28, math.sin(a) * 0.28, 0.03),
            (0, 0, 0.11), metal_mat, grp,
        )
        std.cyl(f"{name}_caster_{i}", 0.022, 0.024, loc=(math.cos(a) * 0.28, math.sin(a) * 0.28, 0.015), mat=LEATHER_BLK, parent=grp)

    # Sculpted contoured seat & reclining ribbed backrest
    std.rbox(name + "_seat", (0.50, 0.48, 0.09), loc=(0, 0, 0.46), bev=0.030, seg=4, mat=leather_mat, parent=grp)
    std.rbox(name + "_back", (0.48, 0.09, 0.62), loc=(0, 0.21, 0.78), rot=(0.12, 0, 0), bev=0.032, seg=4, mat=leather_mat, parent=grp)
    # Loop armrests
    for sx in (-0.26, 0.26):
        std.rbox(f"{name}_arm_{sx}", (0.04, 0.34, 0.04), loc=(sx, 0.03, 0.65), bev=0.014, seg=3, mat=leather_mat, parent=grp)
        craft.make_tapered_leg(f"{name}_armp_{sx}", 0.012, 0.014, (sx, 0.14, 0.47), (sx, 0.14, 0.64), metal_mat, grp)


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    if mode == "normal":
        top_mat, ped_mat, chair_mat, met_mat = WALNUT, CHROME, LEATHER_BLK, CHROME
        n_side = 4
    elif mode == "warm":
        top_mat, ped_mat, chair_mat, met_mat = WALNUT, BRASS, LEATHER_TAN, BRASS
        n_side = 4
    else:
        top_mat, ped_mat, chair_mat, met_mat = MARBLE, BRASS, LEATHER_CRM, BRASS
        n_side = 5

    tbl_len = 3.8 if n_side == 4 else 4.4
    make_boat_top("table_top", tbl_len, 1.35, 0.055, top_mat, root, loc=(0, 0, 0.75))

    # Twin sculpted lathe pedestals
    for px in (-tbl_len * 0.26, tbl_len * 0.26):
        craft.make_lathe(f"ped_{px}", [
            (0.0, 0.0), (0.38, 0.0), (0.36, 0.04), (0.20, 0.12),
            (0.16, 0.42), (0.22, 0.68), (0.30, 0.72), (0.0, 0.72),
        ], segments=36, mat=ped_mat, parent=root, loc=(px, 0, 0), subsurf=0)

    # Flush brass/chrome cable grommets + speakerphone puck
    for gx in (-0.85, 0.85):
        std.rbox(f"grommet_{gx}", (0.22, 0.12, 0.012), loc=(gx, 0, 0.778), bev=0.004, seg=2, mat=met_mat, parent=root)
    std.cyl("conf_phone", 0.13, 0.032, loc=(0, 0, 0.794), mat=OBSIDIAN, parent=root)

    # Side chairs
    span = tbl_len * 0.68
    for i in range(n_side):
        cx = -span / 2 + span * i / (n_side - 1)
        make_exec_chair(f"ch_n_{i}", (cx, 0.86, 0), 0.0, chair_mat, met_mat, root)
        make_exec_chair(f"ch_s_{i}", (cx, -0.86, 0), math.pi, chair_mat, met_mat, root)
    # Head chairs
    make_exec_chair("ch_w", (-tbl_len * 0.5 - 0.34, 0, 0), math.pi / 2, chair_mat, met_mat, root)
    make_exec_chair("ch_e", (tbl_len * 0.5 + 0.34, 0, 0), -math.pi / 2, chair_mat, met_mat, root)
    return root


roots = [
    build_variant("boardroom_table_chairs_normal_light", -6.5, "normal"),
    build_variant("boardroom_table_chairs_warm_indian_lived_in", 0.0, "warm"),
    build_variant("boardroom_table_chairs_premium_busy", 6.5, "premium"),
]

info = std.finish("boardroom_table_chairs", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

