"""Tier 6 Part 3 #36: pack_kitchen_counter — kettle, toaster, jars, spice rack, fruit bowl, chopping board, utensils, dish rack."""
import math, os, sys
import bpy, bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_kettle(name, loc, body_mat, handle_mat, steel_mat, parent):
    prof = [
        (0.0, 0.0), (0.072, 0.0), (0.075, 0.02), (0.078, 0.04),
        (0.068, 0.15), (0.058, 0.19), (0.060, 0.205), (0.0, 0.21),
    ]
    k = craft.make_lathe(name, prof, segments=32, mat=body_mat, parent=parent, loc=loc, subsurf=1)
    # Curved handle
    cu = bpy.data.curves.new(name + "_hdl", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.009; cu.bevel_resolution = 4
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(3)
    for i, pt in enumerate([(0.058, 0, 0.17), (0.105, 0, 0.16), (0.108, 0, 0.07), (0.074, 0, 0.045)]):
        sp.bezier_points[i].co = pt; sp.bezier_points[i].handle_left_type = "AUTO"; sp.bezier_points[i].handle_right_type = "AUTO"
    hob = bpy.data.objects.new(name + "_hdl", cu); cu.materials.append(handle_mat); craft.link_obj(hob, k)
    std.cyl(name + "_base", 0.078, 0.016, (0, 0, 0.008), mat=steel_mat, parent=k, verts=32, bev=0.002)
    return k


def make_toaster(name, loc, body_mat, steel_mat, parent):
    root_t = bpy.data.objects.new(name, None); root_t.location = loc; craft.link_obj(root_t, parent)
    craft.make_organic_slab(name + "_body", 0.13, 0.085, 0.175, (0, 0, 0), body_mat, root_t, edge_bevel=0.015)
    for sy in (-0.026, 0.026):
        std.rbox(f"{name}_slot_{sy}", (0.15, 0.022, 0.006), (0, sy, 0.175), mat=steel_mat, parent=root_t, bev=0.001)
    std.cyl(name + "_dial", 0.014, 0.012, (0.132, 0.0, 0.055), mat=steel_mat, parent=root_t, rot=(0, math.pi * 0.5, 0), verts=24, bev=0.002)
    return root_t


def make_jar(name, r, h, loc, glass_mat, lid_mat, fill_mat, parent):
    prof = [(0.0, 0.0), (r * 0.9, 0.0), (r, 0.01), (r, h * 0.85), (r * 0.88, h * 0.92), (r * 0.88, h), (r * 0.82, h), (r * 0.82, 0.008), (0.0, 0.008)]
    j = craft.make_lathe(name, prof, segments=28, mat=glass_mat, parent=parent, loc=loc, subsurf=1)
    std.cyl(name + "_lid", r * 0.92, 0.020, (0, 0, h + 0.005), mat=lid_mat, parent=j, verts=28, bev=0.003)
    std.cyl(name + "_fill", r * 0.80, h * 0.62, (0, 0, h * 0.34), mat=fill_mat, parent=j, verts=24, bev=0.002)
    return j


def make_utensil_crock(name, loc, crock_mat, wood_mat, steel_mat, parent):
    prof = [(0.0, 0.0), (0.056, 0.0), (0.060, 0.155), (0.055, 0.158), (0.052, 0.155), (0.050, 0.010), (0.0, 0.010)]
    c = craft.make_lathe(name, prof, segments=28, mat=crock_mat, parent=parent, loc=loc, subsurf=1)
    for k, (ax, ay) in enumerate([(0.12, 0.05), (-0.15, 0.08), (0.06, -0.14), (-0.08, -0.10)]):
        std.cyl(f"{name}_u_{k}", 0.006, 0.24, (ax * 0.12, ay * 0.12, 0.15), mat=(wood_mat if k % 2 == 0 else steel_mat),
                parent=c, rot=(ax, ay, 0), verts=12, bev=0.002)
    return c


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_kitchen_counter__{names[idx]}", loc=(x_offset, 0, 0))
    m_glass = craft.make_glass_mat("JarGlass")
    m_steel = std.M("stainless")
    m_brass = std.M("brass")
    m_oak = craft.make_wood_mat("ChopOak", "#C49768", "#A3784C", rough=0.40)
    m_tea = std._principled("TeaFill", std._srgb("#5B3A24"), rough=0.80)
    m_dal = std._principled("DalFill", std._srgb("#D19A3E"), rough=0.78)
    m_fruit = std._principled("OrangeFruit", std._srgb("#D96B27"), rough=0.45)

    if idx == 0:
        m_counter = craft.make_wood_mat("CounterGranite", "#D8D6D0", "#C0BEB8", rough=0.25)
        m_kettle = std._principled("KettleWhite", std._srgb("#EAE8E2"), rough=0.22)
        m_blk = std._principled("HandleBlk", (0.08, 0.08, 0.09), rough=0.45)
        ch = 0.04
        craft.make_organic_slab("counter_plinth", 0.65, 0.30, ch, (0, 0, 0), m_counter, root, edge_bevel=0.004)
        make_kettle("kettle", (-0.42, 0.05, ch), m_kettle, m_blk, m_steel, root)
        make_jar("jar_1", 0.048, 0.14, (-0.18, 0.08, ch), m_glass, m_oak, m_tea, root)
        make_jar("jar_2", 0.048, 0.12, (-0.06, 0.08, ch), m_glass, m_oak, m_dal, root)
        craft.make_organic_slab("chopping_board", 0.17, 0.12, 0.020, (0.18, -0.04, ch), m_oak, root, edge_bevel=0.005)
        craft.make_ceramic_bowl("fruit_bowl", 0.11, 0.062, (0.44, 0.02, ch), m_kettle, root, m_fruit)

    elif idx == 1:
        m_counter = craft.make_wood_mat("CounterBlkGranite", "#2C2E30", "#1E2022", rough=0.20)
        m_kettle = std._principled("KettleSteel", (0.76, 0.78, 0.80), metal=0.92, rough=0.18)
        m_crock = std._principled("CrockTerra", std._srgb("#B35C3E"), rough=0.42)
        m_blk = std._principled("HandleBlk2", (0.08, 0.08, 0.09), rough=0.45)
        ch = 0.04
        craft.make_organic_slab("counter_plinth", 0.76, 0.32, ch, (0, 0, 0), m_counter, root, edge_bevel=0.004)
        make_kettle("kettle", (-0.54, 0.06, ch), m_kettle, m_blk, m_steel, root)
        make_toaster("toaster", (-0.28, 0.05, ch), m_kettle, m_blk, root)
        for k, (jx, jy, jh, fm) in enumerate([(-0.04, 0.10, 0.15, m_tea), (0.07, 0.10, 0.13, m_dal), (0.18, 0.10, 0.11, m_tea)]):
            make_jar(f"spice_jar_{k}", 0.044, jh, (jx, jy, ch), m_glass, m_oak, fm, root)
        make_utensil_crock("utensil_crock", (0.34, 0.08, ch), m_crock, m_oak, m_steel, root)
        craft.make_organic_slab("chopping_board", 0.18, 0.13, 0.022, (0.10, -0.10, ch), m_oak, root, edge_bevel=0.005)
        craft.make_ceramic_bowl("fruit_bowl", 0.12, 0.068, (0.54, -0.02, ch), m_crock, root, m_fruit)

    else:
        m_counter = craft.make_wood_mat("CounterMarble", "#E8E4DC", "#D0CAC0", rough=0.20)
        m_kettle = std._principled("KettleSage", std._srgb("#5F6E5D"), rough=0.24)
        m_crock = std._principled("CrockMarble", std._srgb("#E2DDD3"), rough=0.28)
        m_blk = std._principled("HandleBlk3", (0.08, 0.08, 0.09), rough=0.45)
        ch = 0.04
        craft.make_organic_slab("counter_plinth", 0.85, 0.34, ch, (0, 0, 0), m_counter, root, edge_bevel=0.004)
        make_kettle("kettle", (-0.62, 0.06, ch), m_kettle, m_blk, m_brass, root)
        make_toaster("toaster", (-0.34, 0.05, ch), m_kettle, m_brass, root)
        for k, (jx, jy, jh, fm) in enumerate([(-0.08, 0.11, 0.16, m_tea), (0.03, 0.11, 0.14, m_dal), (0.14, 0.11, 0.12, m_tea), (0.24, 0.11, 0.10, m_dal)]):
            make_jar(f"spice_jar_{k}", 0.044, jh, (jx, jy, ch), m_glass, m_brass, fm, root)
        make_utensil_crock("utensil_crock", (0.40, 0.08, ch), m_crock, m_oak, m_brass, root)
        craft.make_organic_slab("chopping_board", 0.20, 0.14, 0.024, (0.06, -0.11, ch), m_oak, root, edge_bevel=0.006)
        craft.make_ceramic_bowl("fruit_bowl", 0.13, 0.072, (0.62, -0.02, ch), m_crock, root, m_fruit)
        craft.import_polyhaven("potted_plant_04.blend", "ASSET_potted_plant_04", "herb_pot", (-0.65, -0.12, ch), 0.45, 0.2, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.9), build_variant(1, 0.0), build_variant(2, 2.0)]
    stats = std.finish("pack_kitchen_counter", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

