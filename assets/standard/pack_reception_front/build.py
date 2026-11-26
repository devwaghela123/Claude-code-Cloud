"""Tier 6 Part 3 #46: pack_reception_front — brochures, visitor book, flowers, bell, tablet."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_service_bell(name, loc, brass_mat, blk_mat, parent):
    root_b = bpy.data.objects.new(name, None); root_b.location = loc; craft.link_obj(root_b, parent)
    std.cyl(name + "_base", 0.044, 0.012, (0, 0, 0.006), mat=blk_mat, parent=root_b, verts=28, bev=0.002)
    craft.make_lathe(name + "_dome", [(0.040, 0.012), (0.036, 0.032), (0.022, 0.046), (0.0, 0.050)],
                     segments=28, mat=brass_mat, parent=root_b, loc=(0, 0, 0), subsurf=1)
    std.cyl(name + "_pin", 0.006, 0.010, (0, 0, 0.054), mat=brass_mat, parent=root_b, verts=16, bev=0.002)
    return root_b


def make_tablet_stand(name, loc, rot_z, alu_mat, screen_mat, parent):
    root_t = bpy.data.objects.new(name, None); root_t.location = loc; root_t.rotation_euler = (0, 0, rot_z); craft.link_obj(root_t, parent)
    craft.make_organic_slab(name + "_foot", 0.07, 0.06, 0.008, (0, 0, 0), alu_mat, root_t, edge_bevel=0.002)
    std.rbox(name + "_arm", (0.03, 0.012, 0.14), (0, 0.02, 0.07), mat=alu_mat, parent=root_t, rot=(0.3, 0, 0), bev=0.002)
    std.rbox(name + "_tab", (0.24, 0.010, 0.17), (0, -0.01, 0.15), mat=alu_mat, parent=root_t, rot=(-0.45, 0, 0), bev=0.003)
    std.rbox(name + "_scr", (0.22, 0.003, 0.15), (0, -0.015, 0.15), mat=screen_mat, parent=root_t, rot=(-0.45, 0, 0), bev=0.001)
    return root_t


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_reception_front__{names[idx]}", loc=(x_offset, 0, 0))
    m_brass = std.M("brass")
    m_alu = std._principled("RecAlu", (0.76, 0.78, 0.80), metal=0.9, rough=0.22)
    m_blk = std._principled("RecBlk", (0.08, 0.08, 0.09), rough=0.40)
    m_scr = std._principled("RecScr", (0.04, 0.06, 0.09), rough=0.06)
    m_pages = std._principled("Pages", std._srgb("#EFE9DC"), rough=0.82)
    m_book = craft.make_woven_mat("VisitorBook", "#2D4259" if idx < 2 else "#3A2B24")
    m_stone = craft.make_wood_mat("RecPlinth", "#E5E0D6", "#CEC7BA", rough=0.24)

    ch = 0.03
    craft.make_organic_slab("counter_pad", 0.56, 0.24, ch, (0, 0, 0), m_stone, root, edge_bevel=0.005)
    craft.make_hardcover_book("visitor_book", 0.22, 0.29, 0.022, (-0.18, -0.02, ch), 0.06, m_book, m_pages, root)
    make_service_bell("service_bell", (0.06, -0.06, ch), m_brass, m_blk, root)
    make_tablet_stand("checkin_tablet", (0.26, 0.02, ch), -0.25, m_alu, m_scr, root)
    if idx >= 1:
        craft.import_polyhaven("ceramic_vase_02.blend", "ASSET_ceramic_vase_02", "reception_vase", (-0.42, 0.06, ch), 0.72, 0.2, root)
    if idx == 2:
        craft.import_polyhaven("brass_vase_03.blend", "ASSET_brass_vase_03", "reception_brass", (0.44, 0.06, ch), 0.85, 0.0, root)
    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.6), build_variant(1, 0.0), build_variant(2, 1.7)]
    stats = std.finish("pack_reception_front", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

