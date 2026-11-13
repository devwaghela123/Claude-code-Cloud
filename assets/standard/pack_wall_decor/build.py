"""Tier 6 Part 3 #41: pack_wall_decor — frames, art, mirrors, clocks, shelves, gallery walls."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_art_frame(name, w, h, loc, frame_mat, matboard_mat, art_mat, parent):
    root_f = bpy.data.objects.new(name, None); root_f.location = loc; craft.link_obj(root_f, parent)
    std.rbox(name + "_frame", (w + 0.04, 0.028, h + 0.04), (0, 0, 0), mat=frame_mat, parent=root_f, bev=0.004)
    std.rbox(name + "_mat", (w, 0.012, h), (0, -0.010, 0), mat=matboard_mat, parent=root_f, bev=0.001)
    std.rbox(name + "_art", (w * 0.76, 0.004, h * 0.78), (0, -0.016, 0), mat=art_mat, parent=root_f, bev=0.001)
    return root_f


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_wall_decor__{names[idx]}", loc=(x_offset, 0, 0))
    m_brass = std.M("brass")
    m_oak = craft.make_wood_mat("FrameOak", "#BC9062", "#9D7348", rough=0.40)
    m_walnut = craft.make_wood_mat("FrameWalnut", "#462E20", "#2C1B12", rough=0.32)
    m_matboard = std._principled("Matboard", std._srgb("#F2EFE8"), rough=0.80)
    m_art1 = std._principled("ArtTerra", std._srgb("#B35C3E"), rough=0.72)
    m_art2 = std._principled("ArtSage", std._srgb("#5F6E5D"), rough=0.72)
    m_art3 = std._principled("ArtIndigo", std._srgb("#2F4359"), rough=0.72)
    m_art4 = std._principled("ArtOchre", std._srgb("#C98E42"), rough=0.72)

    f_mat = m_oak if idx == 0 else (m_walnut if idx == 1 else m_brass)
    # Gallery wall arrangement + floating picture ledge
    make_art_frame("frame_main", 0.44, 0.58, (-0.28, 0.0, 1.38), f_mat, m_matboard, m_art1, root)
    make_art_frame("frame_top_r", 0.34, 0.42, (0.20, 0.0, 1.50), f_mat, m_matboard, m_art2, root)
    if idx >= 1:
        make_art_frame("frame_bot_r", 0.34, 0.28, (0.20, 0.0, 1.08), f_mat, m_matboard, m_art3, root)
        craft.import_polyhaven("wall_clock.blend", "ASSET_wall_clock", "wall_clock", (0.62, -0.02, 1.42), 0.85, 0.0, root)
    if idx == 2:
        make_art_frame("frame_side_l", 0.30, 0.40, (-0.72, 0.0, 1.38), f_mat, m_matboard, m_art4, root)
        craft.make_organic_slab("picture_ledge", 0.52, 0.07, 0.022, (0.0, -0.07, 0.82), m_walnut, root, edge_bevel=0.004)
        craft.import_polyhaven("ceramic_vase_02.blend", "ASSET_ceramic_vase_02", "ledge_vase", (-0.25, -0.07, 0.842), 0.58, 0.2, root)
        craft.import_polyhaven("potted_plant_04.blend", "ASSET_potted_plant_04", "ledge_plant", (0.28, -0.07, 0.842), 0.45, 0.1, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.8), build_variant(1, 0.0), build_variant(2, 1.9)]
    stats = std.finish("pack_wall_decor", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92, az=0, el=8)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

