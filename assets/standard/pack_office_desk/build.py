"""Tier 6 Part 3 #44: pack_office_desk — monitors, laptops, keyboards, files, mugs, notebooks, desk plants."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_monitor(name, loc, alu_mat, screen_mat, parent):
    root_m = bpy.data.objects.new(name, None); root_m.location = loc; craft.link_obj(root_m, parent)
    craft.make_organic_slab(name + "_foot", 0.11, 0.08, 0.008, (0, 0, 0), alu_mat, root_m, edge_bevel=0.002)
    std.rbox(name + "_neck", (0.042, 0.016, 0.24), (0, 0.04, 0.13), mat=alu_mat, parent=root_m, bev=0.003)
    std.rbox(name + "_panel", (0.58, 0.016, 0.34), (0, 0.01, 0.31), mat=alu_mat, parent=root_m, bev=0.004)
    std.rbox(name + "_screen", (0.56, 0.004, 0.32), (0, 0.001, 0.31), mat=screen_mat, parent=root_m, bev=0.001)
    return root_m


def make_laptop(name, loc, rot_z, alu_mat, screen_mat, key_mat, parent):
    root_l = bpy.data.objects.new(name, None); root_l.location = loc; root_l.rotation_euler = (0, 0, rot_z); craft.link_obj(root_l, parent)
    craft.make_organic_slab(name + "_base", 0.16, 0.11, 0.010, (0, 0, 0), alu_mat, root_l, edge_bevel=0.002)
    std.rbox(name + "_kb", (0.26, 0.11, 0.002), (0, 0.01, 0.010), mat=key_mat, parent=root_l, bev=0.0005)
    lid = bpy.data.objects.new(name + "_lid", None); lid.location = (0, 0.105, 0.010); lid.rotation_euler = (math.radians(-18), 0, 0); craft.link_obj(lid, root_l)
    std.rbox(name + "_shell", (0.31, 0.006, 0.21), (0, 0, 0.105), mat=alu_mat, parent=lid, bev=0.002)
    std.rbox(name + "_disp", (0.295, 0.002, 0.195), (0, -0.003, 0.105), mat=screen_mat, parent=lid, bev=0.0005)
    return root_l


def make_mug(name, loc, mat, coffee_mat, parent):
    prof = [(0, 0), (0.036, 0), (0.040, 0.01), (0.041, 0.095), (0.037, 0.097), (0.035, 0.094), (0.033, 0.01), (0, 0.01)]
    m = craft.make_lathe(name, prof, segments=28, mat=mat, parent=parent, loc=loc, subsurf=1)
    std.cyl(name + "_coffee", 0.034, 0.004, (0, 0, 0.078), mat=coffee_mat, parent=m, verts=24, bev=0)
    cu = bpy.data.curves.new(name + "_hdl", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.005; cu.bevel_resolution = 4
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
    for i, pt in enumerate([(0.038, 0, 0.075), (0.068, 0, 0.052), (0.038, 0, 0.025)]):
        sp.bezier_points[i].co = pt; sp.bezier_points[i].handle_left_type = "AUTO"; sp.bezier_points[i].handle_right_type = "AUTO"
    hob = bpy.data.objects.new(name + "_hdl", cu); cu.materials.append(mat); craft.link_obj(hob, m)
    return m


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_office_desk__{names[idx]}", loc=(x_offset, 0, 0))
    m_alu = std._principled("AluAnod", (0.76, 0.78, 0.80), metal=0.90, rough=0.24)
    m_screen = std._principled("ScreenDark", (0.03, 0.04, 0.05), rough=0.06)
    m_key = std._principled("KeyDark", (0.12, 0.13, 0.14), rough=0.45)
    m_mug = std._principled("MugCeramic", std._srgb("#EAE6DE"), rough=0.25)
    m_coffee = std._principled("CoffeeDark", (0.09, 0.05, 0.03), rough=0.12)
    m_pages = std._principled("Pages", std._srgb("#EFE9DC"), rough=0.82)
    m_nb = craft.make_woven_mat("Notebook", "#2D4259")
    m_desk = craft.make_wood_mat("DeskMat", "#383B40", "#2C2E32", rough=0.78)

    craft.make_organic_slab("desk_mat", 0.36, 0.18, 0.004, (0, -0.06, 0.0), m_desk, root, edge_bevel=0.002)
    make_monitor("monitor", (0, 0.12, 0.004), m_alu, m_screen, root)
    std.rbox("keyboard", (0.28, 0.11, 0.010), (-0.04, -0.05, 0.009), mat=m_alu, parent=root, bev=0.003)
    craft.make_organic_slab("mouse", 0.030, 0.052, 0.022, (0.16, -0.05, 0.004), m_alu, root, edge_bevel=0.008)
    make_mug("coffee_mug", (0.30, -0.08, 0.004), m_mug, m_coffee, root)
    craft.make_hardcover_book("notebook", 0.15, 0.21, 0.016, (-0.32, -0.08, 0.004), 0.12, m_nb, m_pages, root)

    if idx >= 1:
        make_laptop("laptop", (-0.42, 0.04, 0.004), 0.35, m_alu, m_screen, m_key, root)
        craft.import_polyhaven("potted_plant_04.blend", "ASSET_potted_plant_04", "desk_plant", (0.42, 0.10, 0.004), 0.48, 0.2, root)
    if idx == 2:
        make_monitor("monitor_2", (0.60, 0.10, 0.004), m_alu, m_screen, root)
        craft.make_hardcover_book("file_1", 0.22, 0.30, 0.026, (0.48, -0.06, 0.004), -0.08, m_desk, m_pages, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.6), build_variant(1, 0.0), build_variant(2, 1.8)]
    stats = std.finish("pack_office_desk", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92, az=-22, el=26)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

