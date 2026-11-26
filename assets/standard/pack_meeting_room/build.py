"""Tier 6 Part 3 #45: pack_meeting_room — screen, conference phone, water bottles, notepads, whiteboard."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_conf_phone(name, loc, body_mat, parent):
    root_p = bpy.data.objects.new(name, None); root_p.location = loc; craft.link_obj(root_p, parent)
    craft.make_organic_slab(name + "_star", 0.14, 0.14, 0.032, (0, 0, 0), body_mat, root_p, edge_bevel=0.012, segs=36)
    std.cyl(name + "_mic", 0.042, 0.012, (0, 0, 0.034), mat=body_mat, parent=root_p, verts=24, bev=0.002)
    return root_p


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_meeting_room__{names[idx]}", loc=(x_offset, 0, 0))
    m_alu = std._principled("ConfAlu", (0.18, 0.19, 0.21), metal=0.80, rough=0.28)
    m_screen = std._principled("ConfScreen", (0.03, 0.04, 0.05), rough=0.06)
    m_glass = craft.make_glass_mat("WaterBottle")
    m_steel = std.M("stainless")
    m_pages = std._principled("PadPages", std._srgb("#F4F1EA"), rough=0.82)
    m_pad = craft.make_woven_mat("PadCover", "#35495E")
    m_board = std._principled("Whiteboard", (0.94, 0.94, 0.93), rough=0.14)

    # Conference display + spider phone + notepads + water bottles
    std.rbox("tv_bezel", (1.28, 0.035, 0.74), (0, 0.58, 1.32), mat=m_alu, parent=root, bev=0.006)
    std.rbox("tv_screen", (1.24, 0.006, 0.70), (0, 0.56, 1.32), mat=m_screen, parent=root, bev=0.001)
    make_conf_phone("conf_phone", (0, 0, 0.75), m_alu, root)

    n_seats = 4 if idx == 0 else 6
    for k in range(n_seats):
        sx = -0.45 + (k % 3) * 0.45 if n_seats == 6 else (-0.28 + (k % 2) * 0.56)
        sy = -0.24 if k < n_seats // 2 else 0.24
        craft.make_hardcover_book(f"notepad_{k}", 0.16, 0.22, 0.012, (sx, sy, 0.75), 0.05 * (k - 1), m_pad, m_pages, root)
        craft.make_lathe(f"bottle_{k}", [(0, 0), (0.030, 0), (0.033, 0.15), (0.018, 0.20), (0.018, 0.22), (0, 0.22)],
                         segments=24, mat=m_glass, parent=root, loc=(sx + 0.13, sy, 0.75), subsurf=1)

    if idx >= 1:
        std.rbox("whiteboard_frame", (1.20, 0.025, 0.80), (-1.35, 0.58, 1.32), mat=m_steel, parent=root, bev=0.004)
        std.rbox("whiteboard_face", (1.16, 0.008, 0.76), (-1.35, 0.566, 1.32), mat=m_board, parent=root, bev=0.001)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -3.2), build_variant(1, 0.0), build_variant(2, 3.4)]
    stats = std.finish("pack_meeting_room", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

