"""Tier 6 Part 3 #37: pack_fridge_and_pantry — open-fridge contents, pantry shelves, containers."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_bottle(name, r, h, loc, mat, cap_mat, parent):
    prof = [
        (0.0, 0.0), (r * 0.9, 0.0), (r, 0.01), (r, h * 0.62),
        (r * 0.45, h * 0.80), (r * 0.36, h * 0.95), (r * 0.38, h), (0.0, h),
    ]
    b = craft.make_lathe(name, prof, segments=24, mat=mat, parent=parent, loc=loc, subsurf=1)
    std.cyl(name + "_cap", r * 0.40, 0.018, (0, 0, h + 0.008), mat=cap_mat, parent=b, verts=20, bev=0.002)
    return b


def make_canister(name, r, h, loc, body_mat, lid_mat, parent):
    prof = [(0.0, 0.0), (r * 0.92, 0.0), (r, 0.01), (r, h * 0.92), (r * 0.92, h), (0.0, h)]
    c = craft.make_lathe(name, prof, segments=28, mat=body_mat, parent=parent, loc=loc, subsurf=1)
    std.cyl(name + "_lid", r * 1.02, 0.018, (0, 0, h + 0.006), mat=lid_mat, parent=c, verts=28, bev=0.003)
    return c


def make_produce_crate(name, w, d, h, loc, wood_mat, fruit_mat, parent):
    root_c = bpy.data.objects.new(name, None); root_c.location = loc; craft.link_obj(root_c, parent)
    craft.make_organic_slab(name + "_base", w * 0.5, d * 0.5, 0.014, (0, 0, 0), wood_mat, root_c, edge_bevel=0.003)
    for sx in (-w * 0.46, w * 0.46):
        std.rbox(f"{name}_s_{sx}", (0.012, d * 0.92, h), (sx, 0, h * 0.5 + 0.01), mat=wood_mat, parent=root_c, bev=0.002)
    for sy in (-d * 0.46, d * 0.46):
        std.rbox(f"{name}_e_{sy}", (w * 0.92, 0.012, h), (0, sy, h * 0.5 + 0.01), mat=wood_mat, parent=root_c, bev=0.002)
    for ix in (-0.05, 0.0, 0.05):
        for iy in (-0.04, 0.04):
            std.cyl(f"{name}_f_{ix}_{iy}", 0.028, 0.045, (ix, iy, 0.036), mat=fruit_mat, parent=root_c, verts=16, bev=0.014)
    return root_c


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_fridge_and_pantry__{names[idx]}", loc=(x_offset, 0, 0))
    m_glass = craft.make_glass_mat("PantryGlass")
    m_amber = craft.make_glass_mat("AmberBottle", "#C88C46")
    m_milk = std._principled("MilkBottle", std._srgb("#F4F2EC"), rough=0.25)
    m_steel = std.M("stainless")
    m_brass = std.M("brass")
    m_wood = craft.make_wood_mat("PantryOak", "#BD9162", "#9D7348", rough=0.42)
    m_apple = std._principled("AppleRed", std._srgb("#B83B2E"), rough=0.35)
    m_lime = std._principled("LimeGreen", std._srgb("#5D8E3E"), rough=0.45)

    # 3-tier pantry shelf rack
    w, d = 0.78 if idx == 0 else (0.90 if idx == 1 else 1.02), 0.34
    zs = [0.06, 0.44, 0.82, 1.20]
    for sx in (-w * 0.46, w * 0.46):
        for sy in (-d * 0.42, d * 0.42):
            std.cyl(f"post_{sx}_{sy}", 0.012, 1.24, (sx, sy, 0.62), mat=m_steel, parent=root, verts=16, bev=0.002)
    for k, z in enumerate(zs):
        craft.make_organic_slab(f"shelf_{k}", w * 0.5, d * 0.5, 0.020, (0, 0, z - 0.020), m_wood, root, edge_bevel=0.004)

    # Shelf 1: produce crates + wicker basket
    make_produce_crate("crate_1", 0.28, 0.24, 0.08, (-w * 0.24, 0, zs[0]), m_wood, m_apple, root)
    if idx >= 1:
        make_produce_crate("crate_2", 0.26, 0.24, 0.08, (w * 0.22, 0, zs[0]), m_wood, m_lime, root)

    # Shelf 2: dry-goods glass canisters
    n_can = 3 + idx
    for i in range(n_can):
        cx = -w * 0.35 + i * (w * 0.70 / max(n_can - 1, 1))
        make_canister(f"canister_{i}", 0.052, 0.14 + (i % 3) * 0.035, (cx, 0, zs[1]),
                      m_glass, m_brass if idx == 2 else m_wood, root)

    # Shelf 3: milk/juice/oil bottles & ceramic bowls
    for i in range(3 + idx):
        bx = -w * 0.34 + i * 0.12
        make_bottle(f"bottle_{i}", 0.038, 0.22 + (i % 2) * 0.04, (bx, 0.03, zs[2]),
                    m_amber if i % 2 else m_milk, m_brass if idx == 2 else m_steel, root)
    craft.make_ceramic_bowl("pantry_bowl", 0.095, 0.055, (w * 0.28, -0.02, zs[2]), m_milk, root, m_apple)

    # Top shelf: tall jars + Poly Haven basket
    for i in range(2 + idx):
        make_canister(f"top_jar_{i}", 0.058, 0.18, (-w * 0.28 + i * 0.15, 0, zs[3]), m_glass, m_wood, root)
    if idx >= 1:
        craft.import_polyhaven("wicker_basket_01.blend", "ASSET_wicker_basket_01", "top_basket", (w * 0.26, 0, zs[3]), 0.45, 0.1, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.6), build_variant(1, 0.0), build_variant(2, 1.7)]
    stats = std.finish("pack_fridge_and_pantry", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

