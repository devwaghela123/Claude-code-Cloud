"""Tier 6 #100: logo_plaque — Branded 3D Wall Plaque & Desk Nameplate."""
import os, sys, math
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

BRUSHED_ALU = std._principled("PlaqueAlu", std._srgb("#CBD5E1"), metal=0.90, rough=0.24)
WALNUT = std._principled("PlaqueWalnut", std._srgb("#5C3A21"), metal=0.0, rough=0.38)
OBSIDIAN = std._principled("PlaqueObsidian", std._srgb("#181B20"), metal=0.15, rough=0.22)
BRASS = std._principled("PlaqueBrass", std._srgb("#C99E48"), metal=0.92, rough=0.20)
BLUE_BRAND = std._principled("PlaqueBlue", std._srgb("#0072CE"), metal=0.20, rough=0.25)
WHITE = std._principled("PlaqueWhite", std._srgb("#F8FAFC"), metal=0.05, rough=0.25)


def add_3d_text(name, text, size, depth, loc, rot, mat, parent):
    bpy.ops.object.text_add(location=loc, rotation=rot)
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
    if mode == "normal":
        # Brushed aluminum wall-mount architectural plaque with 4 corner standoffs
        std.rbox("plaque_body", (0.96, 0.04, 0.42), loc=(0, 0, 0.25), bev=0.010, seg=3, mat=BRUSHED_ALU, parent=root)
        for sx in (-0.42, 0.42):
            for sz in (0.09, 0.41):
                std.cyl(f"pin_{sx}_{sz}", 0.016, 0.055, loc=(sx, -0.015, sz), rot=(math.pi / 2, 0, 0), mat=BLUE_BRAND, parent=root)
        add_3d_text("brand_txt", "DAIKIN", 0.14, 0.012, (0, -0.024, 0.27), (math.pi / 2, 0, 0), BLUE_BRAND, root)
        add_3d_text("sub_txt", "VRV SYSTEMS", 0.055, 0.008, (0, -0.024, 0.15), (math.pi / 2, 0, 0), OBSIDIAN, root)
    elif mode == "warm":
        # Angled walnut desk nameplate with brass trim & raised lettering
        std.rbox("desk_base", (0.92, 0.22, 0.04), loc=(0, 0, 0.02), bev=0.010, seg=3, mat=WALNUT, parent=root)
        std.rbox("angled_face", (0.86, 0.04, 0.24), loc=(0, -0.02, 0.15), rot=(-0.28, 0, 0), bev=0.008, seg=3, mat=WALNUT, parent=root)
        std.rbox("brass_bar", (0.86, 0.012, 0.02), loc=(0, -0.042, 0.06), rot=(-0.28, 0, 0), bev=0.003, seg=2, mat=BRASS, parent=root)
        add_3d_text("warm_txt", "DAIKIN", 0.11, 0.010, (0, -0.044, 0.17), (math.pi / 2 - 0.28, 0, 0), BRASS, root)
    else:
        # Premium obsidian monolith plaque with brushed brass frame & emblem
        std.rbox("p_base", (1.05, 0.30, 0.05), loc=(0, 0, 0.025), bev=0.012, seg=3, mat=OBSIDIAN, parent=root)
        std.rbox("p_frame", (0.98, 0.055, 0.44), loc=(0, 0, 0.27), bev=0.012, seg=3, mat=BRASS, parent=root)
        std.rbox("p_face", (0.92, 0.060, 0.38), loc=(0, -0.002, 0.27), bev=0.010, seg=3, mat=OBSIDIAN, parent=root)
        add_3d_text("p_brand", "DAIKIN", 0.135, 0.014, (0, -0.036, 0.30), (math.pi / 2, 0, 0), BRASS, root)
        add_3d_text("p_tag", "PREMIUM CLIMATE", 0.048, 0.008, (0, -0.036, 0.17), (math.pi / 2, 0, 0), WHITE, root)
    return root


roots = [
    build_variant("logo_plaque_normal_light", -2.0, "normal"),
    build_variant("logo_plaque_warm_indian_lived_in", 0.0, "warm"),
    build_variant("logo_plaque_premium_busy", 2.0, "premium"),
]

info = std.finish("logo_plaque", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

