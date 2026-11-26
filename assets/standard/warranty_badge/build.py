"""Tier 6 #95: warranty_badge — 3-year warranty on the outdoor unit shield/seal."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

TEAL = std._principled("WarrTeal", std._srgb("#0D5C63"), metal=0.15, rough=0.28)
BLUE = std._principled("WarrBlue", std._srgb("#1E4E8C"), metal=0.15, rough=0.28)
GOLD = std._principled("WarrGold", std._srgb("#C99E48"), metal=0.90, rough=0.20)
DARK = std._principled("WarrDark", std._srgb("#1B1F26"), metal=0.20, rough=0.28)
WHITE = std._principled("WarrWhite", std._srgb("#F8FAFC"), metal=0.05, rough=0.28)
SLATE = std._principled("WarrSlate", std._srgb("#E2E8F0"), metal=0.05, rough=0.36)


def make_shield(name, w, h, d, mat, parent, loc=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name + "_m")
    # 7-point symmetric shield silhouette
    pts = [
        (-w * 0.5, -h * 0.5),
        (-w * 0.5, h * 0.10),
        (-w * 0.34, h * 0.36),
        (0.0, h * 0.52),
        (w * 0.34, h * 0.36),
        (w * 0.5, h * 0.10),
        (w * 0.5, -h * 0.5),
    ]
    # Flip Y so point is at bottom
    pts = [(px, -py) for (px, py) in pts]
    n = len(pts)
    verts = [(px, -d / 2, py) for (px, py) in pts] + [(px, d / 2, py) for (px, py) in pts]
    faces = [list(range(n)), list(reversed(range(n, 2 * n)))]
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
    bev.width = 0.012
    bev.segments = 3
    return obj


def add_3d_text(name, text, size, depth, loc, mat, parent):
    bpy.ops.object.text_add(location=loc, rotation=(math.pi / 2, 0, 0))
    t = bpy.context.active_object
    t.name = name
    t.data.body = text
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    t.data.size = size
    t.data.extrude = depth
    t.data.bevel_depth = 0.002
    t.data.bevel_resolution = 2
    t.data.materials.append(mat)
    bpy.ops.object.convert(target="MESH")
    t = bpy.context.active_object
    t.parent = parent
    return t


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    base_mat = DARK if mode == "premium" else SLATE
    body_mat = DARK if mode == "premium" else (TEAL if mode == "warm" else BLUE)
    rim_mat = GOLD if mode in ("warm", "premium") else WHITE

    std.rbox("plinth", (0.95, 0.36, 0.04), loc=(0, 0, 0.02), bev=0.012, seg=3, mat=base_mat, parent=root)
    make_shield("shield_back", 0.56, 0.64, 0.06, rim_mat, root, loc=(0, 0.01, 0.38))
    make_shield("shield_face", 0.50, 0.58, 0.065, body_mat, root, loc=(0, 0.00, 0.38))

    # Ribbon banner at bottom of shield
    std.rbox("ribbon", (0.72, 0.055, 0.11), loc=(0, -0.025, 0.14), bev=0.01, seg=2, mat=rim_mat, parent=root)
    add_3d_text("txt_3yr", "3-YEAR", 0.105, 0.014, (0, -0.038, 0.48), GOLD if mode == "premium" else WHITE, root)
    add_3d_text("txt_war", "WARRANTY", 0.062, 0.012, (0, -0.038, 0.36), WHITE, root)
    add_3d_text("txt_sub", "OUTDOOR UNIT", 0.048, 0.010, (0, -0.056, 0.14), DARK, root)
    return root


roots = [
    build_variant("warranty_badge_normal_light", -2.0, "normal"),
    build_variant("warranty_badge_warm_indian_lived_in", 0.0, "warm"),
    build_variant("warranty_badge_premium_busy", 2.0, "premium"),
]

info = std.finish("warranty_badge", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

