"""Tier 6 Part 3 #33: vignette_bookshelf — books in mixed sizes, boxes, frames, objects, small plants."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def build_shelf_unit(name, w, d, h, shelves_z, wood_mat, frame_mat, parent):
    root_s = bpy.data.objects.new(name, None)
    craft.link_obj(root_s, parent)
    # Tapered upright stiles + organic chamfered shelves
    for sx in (-w * 0.5 + 0.015, w * 0.5 - 0.015):
        for sy in (-d * 0.5 + 0.015, d * 0.5 - 0.015):
            std.cyl(f"{name}_stile_{sx}_{sy}", 0.014, h, (sx, sy, h * 0.5), mat=frame_mat, parent=root_s, verts=16, bev=0.002)
    for k, sz in enumerate(shelves_z):
        craft.make_organic_slab(f"{name}_shelf_{k}", w * 0.5, d * 0.5, 0.022, (0, 0, sz - 0.022), wood_mat, root_s, edge_bevel=0.005)
    return root_s


def populate_books_row(prefix, x_start, y, z, count, colors, page_mat, parent):
    x = x_start
    for i in range(count):
        t = 0.022 + (i % 3) * 0.007
        bh = 0.22 + ((i * 7) % 5) * 0.018
        bd = 0.16 + ((i * 3) % 3) * 0.015
        craft.make_hardcover_book(f"{prefix}_b{i}", bd, bh, t, (x + t * 0.5, y, z + bh * 0.5),
                                  0.0, colors[i % len(colors)], page_mat, parent, upright=True)
        x += t + 0.002


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"vignette_bookshelf__{names[idx]}", loc=(x_offset, 0, 0))
    m_pages = std._principled("Pages", std._srgb("#EFE9DC"), rough=0.82)
    m_brass = std.M("brass")
    bk_cols = [
        craft.make_woven_mat("Bk1", "#35495E"),
        craft.make_woven_mat("Bk2", "#C9B9A3"),
        craft.make_woven_mat("Bk3", "#A65239"),
        craft.make_woven_mat("Bk4", "#556352"),
        craft.make_woven_mat("Bk5", "#2B2D30"),
    ]

    if idx == 0:
        m_wood = craft.make_wood_mat("ShelfOak", "#C29668", "#A3794E", rough=0.40)
        m_metal = std._principled("ShelfSteel", (0.15, 0.16, 0.18), metal=0.85, rough=0.35)
        sz = [0.12, 0.52, 0.92, 1.32, 1.68]
        build_shelf_unit("shelf", 0.90, 0.32, 1.72, sz, m_wood, m_metal, root)
        populate_books_row("r1", -0.36, 0.0, sz[1], 7, bk_cols, m_pages, root)
        populate_books_row("r2", 0.06, 0.0, sz[2], 6, bk_cols[2:], m_pages, root)
        craft.make_ceramic_bowl("decor_bowl", 0.075, 0.055, (0.20, 0.0, sz[1]), bk_cols[1], root)
        craft.import_polyhaven("ceramic_vase_02.blend", "ASSET_ceramic_vase_02", "vase_top", (-0.20, 0.0, sz[3]), 0.72, 0.2, root)
        craft.import_polyhaven("potted_plant_04.blend", "ASSET_potted_plant_04", "shelf_plant", (0.22, 0.0, sz[3]), 0.58, 0.4, root)

    elif idx == 1:
        m_teak = craft.make_wood_mat("ShelfTeak", "#6D4325", "#4D2C16", rough=0.35)
        sz = [0.10, 0.48, 0.86, 1.24, 1.62, 1.92]
        build_shelf_unit("shelf", 1.05, 0.34, 1.95, sz, m_teak, m_teak, root)
        populate_books_row("r1", -0.44, 0.0, sz[1], 10, bk_cols, m_pages, root)
        populate_books_row("r2", -0.10, 0.0, sz[2], 9, bk_cols[1:], m_pages, root)
        populate_books_row("r3", -0.42, 0.0, sz[3], 8, bk_cols[2:], m_pages, root)
        # Flat stacked books + storage basket + picture frame + brass vase
        craft.make_hardcover_book("flat_1", 0.22, 0.28, 0.028, (0.24, 0.0, sz[1]), 0.1, bk_cols[0], m_pages, root)
        craft.make_hardcover_book("flat_2", 0.19, 0.24, 0.022, (0.24, 0.0, sz[1] + 0.028), -0.05, bk_cols[2], m_pages, root)
        craft.import_polyhaven("wicker_basket_01.blend", "ASSET_wicker_basket_01", "basket_bot", (-0.24, 0.0, sz[0]), 0.52, 0.2, root)
        craft.import_polyhaven("standing_picture_frame_01.blend", "ASSET_standing_picture_frame_01", "frame_1", (-0.30, 0.02, sz[2]), 0.85, 0.15, root)
        craft.import_polyhaven("brass_vase_03.blend", "ASSET_brass_vase_03", "brass_v", (0.26, 0.0, sz[3]), 0.85, 0.0, root)
        craft.import_polyhaven("fern_02.blend", "ASSET_fern_02", "fern_top", (0.0, 0.0, sz[4]), 0.45, 0.5, root)

    else:
        m_walnut = craft.make_wood_mat("ShelfWalnut", "#462E20", "#2C1B12", rough=0.30)
        sz = [0.10, 0.48, 0.86, 1.24, 1.62, 1.98]
        build_shelf_unit("shelf", 1.15, 0.35, 2.02, sz, m_walnut, m_brass, root)
        populate_books_row("r1", -0.48, 0.0, sz[1], 11, bk_cols, m_pages, root)
        populate_books_row("r2", 0.05, 0.0, sz[1], 9, bk_cols[2:], m_pages, root)
        populate_books_row("r3", -0.46, 0.0, sz[2], 10, bk_cols[1:], m_pages, root)
        populate_books_row("r4", -0.15, 0.0, sz[3], 9, bk_cols[3:], m_pages, root)
        populate_books_row("r5", -0.44, 0.0, sz[4], 7, bk_cols, m_pages, root)
        craft.make_ceramic_bowl("sculpt_bowl", 0.095, 0.062, (0.32, 0.0, sz[2]), bk_cols[1], root)
        craft.import_polyhaven("ceramic_vase_01.blend", "ASSET_ceramic_vase_01", "vase_a", (-0.34, 0.0, sz[3]), 0.72, 0.1, root)
        craft.import_polyhaven("standing_picture_frame_01.blend", "ASSET_standing_picture_frame_01", "frame_2", (0.32, 0.02, sz[3]), 0.90, -0.2, root)
        craft.import_polyhaven("brass_vase_03.blend", "ASSET_brass_vase_03", "vase_b", (0.28, 0.0, sz[4]), 0.92, 0.4, root)
        craft.import_polyhaven("potted_plant_02.blend", "ASSET_potted_plant_02", "plant_top", (0.0, 0.0, sz[4]), 0.55, -0.3, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.8), build_variant(1, 0.0), build_variant(2, 1.9)]
    stats = std.finish("vignette_bookshelf", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

