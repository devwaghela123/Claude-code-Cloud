"""Tier 6 Part 3 #38: pack_bathroom — towels, toiletries, soap dispenser, plants, bath mat, robe."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_dispenser(name, r, h, loc, body_mat, pump_mat, parent):
    prof = [(0.0, 0.0), (r * 0.9, 0.0), (r, 0.01), (r, h * 0.72), (r * 0.42, h * 0.85), (r * 0.42, h), (0.0, h)]
    d = craft.make_lathe(name, prof, segments=28, mat=body_mat, parent=parent, loc=loc, subsurf=1)
    std.cyl(name + "_stem", 0.006, 0.025, (0, 0, h + 0.012), mat=pump_mat, parent=d, verts=12, bev=0.001)
    std.rbox(name + "_spout", (0.014, 0.042, 0.008), (0, -0.016, h + 0.024), mat=pump_mat, parent=d, bev=0.003)
    return d


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_bathroom__{names[idx]}", loc=(x_offset, 0, 0))
    m_brass = std.M("brass")
    m_steel = std.M("stainless")
    m_amber = craft.make_glass_mat("AmberSoap", "#8C5A2B")
    m_stone = craft.make_wood_mat("BathMarble", "#E6E2DA", "#CFC9BE", rough=0.22)
    m_towel_w = craft.make_woven_mat("TowelWhite", "#F0EDE6", rough=0.94)
    m_towel_t = craft.make_woven_mat("TowelTerra", "#B86E52", rough=0.94)
    m_towel_s = craft.make_woven_mat("TowelSage", "#7C8C7B", rough=0.94)
    m_mat = craft.make_woven_mat("BathMat", "#D8D2C7", rough=0.96)

    # Vanity tray / plinth + folded towels + bath mat + dispensers + tumbler + plant
    craft.make_organic_slab("vanity_plinth", 0.48, 0.24, 0.028, (0, 0, 0.42), m_stone, root, edge_bevel=0.006)
    craft.make_pillow_cushion("bath_mat", 0.68, 0.42, 0.018, (0, -0.18, 0.009), (0, 0, 0), m_mat, root)

    t_mat = m_towel_w if idx == 0 else (m_towel_t if idx == 1 else m_towel_s)
    craft.make_folded_cloth("towel_stack", 0.30, 0.22, 0.11 + idx * 0.03, 2 + idx, (-0.18, 0.02, 0.448), 0.06, t_mat, root)
    # Rolled spa towels
    if idx >= 1:
        for k in range(2):
            std.cyl(f"rolled_towel_{k}", 0.042, 0.22, (-0.18 + k * 0.09, -0.08, 0.49),
                    mat=m_towel_w, parent=root, rot=(math.pi * 0.5, 0, 0.15), verts=24, bev=0.012)

    pump = m_brass if idx >= 1 else m_steel
    make_dispenser("soap_dispenser", 0.036, 0.13, (0.14, 0.04, 0.448), m_amber if idx >= 1 else m_towel_w, pump, root)
    make_dispenser("lotion_dispenser", 0.032, 0.11, (0.24, 0.06, 0.448), m_amber if idx == 2 else m_stone, pump, root)
    craft.make_ceramic_bowl("soap_dish", 0.062, 0.024, (0.04, -0.06, 0.448), m_stone, root)
    # Tumbler
    craft.make_lathe("tumbler", [(0, 0), (0.032, 0), (0.036, 0.095), (0.033, 0.097), (0.028, 0.01), (0, 0.01)],
                     segments=28, mat=m_stone, parent=root, loc=(0.34, -0.04, 0.448), subsurf=1)
    if idx >= 1:
        craft.import_polyhaven("potted_plant_04.blend", "ASSET_potted_plant_04", "bath_plant", (0.36, 0.09, 0.448), 0.50, 0.2, root)
    if idx == 2:
        craft.import_polyhaven("wicker_basket_01.blend", "ASSET_wicker_basket_01", "laundry_basket", (0.58, 0.05, 0.0), 0.65, 0.2, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.6), build_variant(1, 0.0), build_variant(2, 1.8)]
    stats = std.finish("pack_bathroom", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

