"""Tier 6 Part 3 #40: pack_soft_furnishings — cushions, throws, rugs, bedspreads in palettes."""
import math, os, sys
import bpy, bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_woven_rug(name, w, d, loc, mat, parent):
    craft.make_organic_slab(name, w * 0.5, d * 0.5, 0.012, loc, mat, parent, edge_bevel=0.006)
    return parent


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_soft_furnishings__{names[idx]}", loc=(x_offset, 0, 0))

    palettes = [
        ("#D5CFC5", "#8B98A3", "#E8E3D9", "#5F6B75"),
        ("#C9BA9E", "#B65F40", "#D29B53", "#4E5B4B"),
        ("#DCD6CB", "#33373C", "#A89B87", "#646E5A"),
    ]
    c_rug, c_p1, c_p2, c_p3 = palettes[idx]
    m_rug = craft.make_woven_mat(f"Rug_{idx}", c_rug, rough=0.96)
    m_p1 = craft.make_woven_mat(f"Cush1_{idx}", c_p1, rough=0.90)
    m_p2 = craft.make_woven_mat(f"Cush2_{idx}", c_p2, rough=0.92)
    m_p3 = craft.make_woven_mat(f"Cush3_{idx}", c_p3, rough=0.88)

    make_woven_rug("area_rug", 1.35, 0.95, (0, 0, 0.0), m_rug, root)
    # Scatter-ready cushions (angled/leaning naturally, not flat boxes)
    craft.make_pillow_cushion("cushion_sq_1", 0.44, 0.44, 0.14, (-0.34, 0.14, 0.18), (0.95, 0.05, 0.25), m_p1, root)
    craft.make_pillow_cushion("cushion_sq_2", 0.42, 0.42, 0.13, (-0.16, 0.02, 0.17), (1.02, -0.04, 0.12), m_p2, root)
    if idx >= 1:
        craft.make_pillow_cushion("cushion_lumbar", 0.52, 0.30, 0.12, (0.04, -0.06, 0.14), (1.15, 0.02, -0.18), m_p3, root)
    if idx == 2:
        craft.make_pillow_cushion("cushion_bolster", 0.48, 0.22, 0.16, (0.36, 0.18, 0.09), (0.0, 0.0, 0.35), m_p1, root)

    # Folded bedspread / throw stack
    craft.make_folded_cloth("bedspread_stack", 0.54, 0.42, 0.12 + idx * 0.03, 2 + idx, (0.32, -0.12, 0.012), -0.15, m_p2, root)
    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.9), build_variant(1, 0.0), build_variant(2, 1.9)]
    stats = std.finish("pack_soft_furnishings", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

