"""Tier 6 Part 3 #42: pack_lamps — floor, table and desk lamps (normal + premium)."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_floor_lamp(name, h, loc, base_mat, brass_mat, shade_mat, parent, arched=False):
    root_l = bpy.data.objects.new(name, None); root_l.location = loc; craft.link_obj(root_l, parent)
    std.cyl(name + "_base", 0.16, 0.024, (0, 0, 0.012), mat=base_mat, parent=root_l, verts=36, bev=0.004)
    if arched:
        cu = bpy.data.curves.new(name + "_arc", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.011; cu.bevel_resolution = 4
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(3)
        for i, pt in enumerate([(0, 0, 0.02), (0, 0.08, h * 0.58), (0, -0.18, h * 0.98), (0, -0.48, h * 0.84)]):
            sp.bezier_points[i].co = pt; sp.bezier_points[i].handle_left_type = "AUTO"; sp.bezier_points[i].handle_right_type = "AUTO"
        aob = bpy.data.objects.new(name + "_arc", cu); cu.materials.append(brass_mat); craft.link_obj(aob, root_l)
        craft.make_lathe(name + "_shade", [(0.16, 0), (0.11, 0.20), (0.105, 0.20), (0.155, 0)],
                         segments=36, mat=shade_mat, parent=root_l, loc=(0, -0.48, h * 0.84 - 0.19), subsurf=0)
    else:
        std.cyl(name + "_stem", 0.012, h - 0.25, (0, 0, (h - 0.25) * 0.5 + 0.02), mat=brass_mat, parent=root_l, verts=16, bev=0.001)
        craft.make_lathe(name + "_shade", [(0.21, 0), (0.16, 0.28), (0.155, 0.28), (0.205, 0)],
                         segments=40, mat=shade_mat, parent=root_l, loc=(0, 0, h - 0.30), subsurf=0)
    return root_l


def make_desk_lamp(name, loc, metal_mat, brass_mat, parent):
    root_d = bpy.data.objects.new(name, None); root_d.location = loc; craft.link_obj(root_d, parent)
    std.cyl(name + "_base", 0.085, 0.018, (0, 0, 0.009), mat=metal_mat, parent=root_d, verts=32, bev=0.003)
    std.cyl(name + "_arm1", 0.008, 0.24, (0, 0.03, 0.13), mat=brass_mat, parent=root_d, rot=(0.25, 0, 0), verts=14, bev=0.001)
    std.cyl(name + "_arm2", 0.007, 0.22, (0, -0.02, 0.31), mat=brass_mat, parent=root_d, rot=(-0.65, 0, 0), verts=14, bev=0.001)
    craft.make_lathe(name + "_hood", [(0.075, 0), (0.042, 0.09), (0.0, 0.10), (0.038, 0.085), (0.070, 0)],
                     segments=28, mat=metal_mat, parent=root_d, loc=(0, -0.10, 0.34), subsurf=1)
    return root_d


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_lamps__{names[idx]}", loc=(x_offset, 0, 0))
    m_brass = std.M("brass")
    m_steel = std.M("stainless")
    m_shade = craft.make_woven_mat("LampLinen", "#F3EDE2", rough=0.85)
    m_stone = craft.make_wood_mat("LampMarble", "#E5E0D6", "#CEC7BA", rough=0.22)
    m_terra = std._principled("LampTerra", std._srgb("#B35C3E"), rough=0.40)
    m_olive = std._principled("LampOlive", std._srgb("#4B5748"), rough=0.30)
    m_blk = std._principled("LampBlack", (0.12, 0.12, 0.13), metal=0.6, rough=0.30)

    make_floor_lamp("floor_lamp", 1.56 if idx < 2 else 1.72, (-0.36, 0.0, 0.0),
                    m_blk if idx == 0 else m_stone, m_brass if idx >= 1 else m_steel, m_shade, root, arched=(idx == 2))
    craft.make_lamp("table_lamp", 0.44, 0.13, 0.09, 0.17, (0.06, 0.0, 0.0),
                    m_shade if idx == 0 else (m_terra if idx == 1 else m_brass), m_brass, m_shade, root)
    make_desk_lamp("desk_lamp", (0.42, 0.0, 0.0), m_blk if idx == 0 else m_olive, m_brass if idx >= 1 else m_steel, root)
    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.7), build_variant(1, 0.0), build_variant(2, 1.8)]
    stats = std.finish("pack_lamps", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

