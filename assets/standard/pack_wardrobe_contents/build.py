"""Tier 6 Part 3 #39: pack_wardrobe_contents — hanging clothes, folded stacks, bags, shoes."""
import math, os, sys
import bpy, bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_hanging_garment(name, shoulder_w, length, loc, cloth_mat, hook_mat, parent):
    root_g = bpy.data.objects.new(name, None); root_g.location = loc; craft.link_obj(root_g, parent)
    # Hanger hook + wooden bar
    std.cyl(name + "_hook", 0.003, 0.045, (0, 0, -0.02), mat=hook_mat, parent=root_g, verts=10, bev=0)
    # Sculpted hanging shirt/jacket drape (organic flared silhouette with pleats)
    bm = bmesh.new()
    nx, nz = 12, 10
    verts = [[None] * nz for _ in range(nx)]
    for ix in range(nx):
        u = ix / (nx - 1)
        a = 2.0 * math.pi * u
        for iz in range(nz):
            v = iz / (nz - 1)
            rx = shoulder_w * (0.45 + 0.12 * v)
            ry = 0.032 * (0.65 + 0.6 * v) + 0.008 * math.sin(a * 5.0) * v
            x = rx * math.cos(a)
            y = ry * math.sin(a)
            z = -0.055 - v * length
            verts[ix][iz] = bm.verts.new((x, y, z))
    for ix in range(nx):
        nix = (ix + 1) % nx
        for iz in range(nz - 1):
            bm.faces.new((verts[ix][iz], verts[nix][iz], verts[nix][iz + 1], verts[ix][iz + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_cloth"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name + "_cloth", me); me.materials.append(cloth_mat)
    ss = ob.modifiers.new("subsurf", "SUBSURF"); ss.levels = 1; ss.render_levels = 1
    craft.link_obj(ob, root_g)
    return root_g


def make_shoe(name, loc, rot_z, upper_mat, sole_mat, parent):
    root_s = bpy.data.objects.new(name, None); root_s.location = loc; root_s.rotation_euler = (0, 0, rot_z); craft.link_obj(root_s, parent)
    craft.make_organic_slab(name + "_sole", 0.045, 0.125, 0.014, (0, 0, 0), sole_mat, root_s, edge_bevel=0.004)
    craft.make_pillow_cushion(name + "_upper", 0.082, 0.22, 0.055, (0, 0.01, 0.032), (0.08, 0, 0), upper_mat, root_s)
    return root_s


def make_handbag(name, loc, rot_z, leather_mat, brass_mat, parent):
    root_h = bpy.data.objects.new(name, None); root_h.location = loc; root_h.rotation_euler = (0, 0, rot_z); craft.link_obj(root_h, parent)
    craft.make_organic_slab(name + "_body", 0.14, 0.06, 0.20, (0, 0, 0), leather_mat, root_h, edge_bevel=0.016)
    cu = bpy.data.curves.new(name + "_hdl", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.006; cu.bevel_resolution = 4
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
    for i, pt in enumerate([(-0.07, 0, 0.19), (0.0, 0, 0.29), (0.07, 0, 0.19)]):
        sp.bezier_points[i].co = pt; sp.bezier_points[i].handle_left_type = "AUTO"; sp.bezier_points[i].handle_right_type = "AUTO"
    hob = bpy.data.objects.new(name + "_hdl", cu); cu.materials.append(leather_mat); craft.link_obj(hob, root_h)
    std.cyl(name + "_clasp", 0.010, 0.016, (0, -0.062, 0.14), mat=brass_mat, parent=root_h, rot=(math.pi * 0.5, 0, 0), verts=16, bev=0.002)
    return root_h


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_wardrobe_contents__{names[idx]}", loc=(x_offset, 0, 0))
    m_brass = std.M("brass")
    m_steel = std.M("stainless")
    m_wood = craft.make_wood_mat("WardOak", "#BC9062", "#9D7348", rough=0.40)
    m_sole = std._principled("ShoeSole", (0.85, 0.83, 0.78), rough=0.65)
    m_leather = std._principled("LeatherTan", std._srgb("#6E3E22"), rough=0.35)
    m_leather_blk = std._principled("LeatherBlk", (0.09, 0.09, 0.10), rough=0.32)
    cloths = [
        craft.make_woven_mat("ClothWhite", "#ECEAE3"),
        craft.make_woven_mat("ClothNavy", "#2B3C52"),
        craft.make_woven_mat("ClothSage", "#6B7B69"),
        craft.make_woven_mat("ClothTerracotta", "#A8563E"),
        craft.make_woven_mat("ClothBeige", "#CFC3B0"),
    ]

    # Hanging rod + garments
    rod_z = 1.48
    w = 0.86 if idx == 0 else (1.02 if idx == 1 else 1.16)
    std.cyl("hanging_rod", 0.014, w, (0, 0, rod_z), mat=m_brass if idx == 2 else m_steel,
            parent=root, rot=(0, math.pi * 0.5, 0), verts=20, bev=0.002)
    n_hang = 5 + idx * 2
    for i in range(n_hang):
        hx = -w * 0.38 + i * (w * 0.76 / max(n_hang - 1, 1))
        make_hanging_garment(f"garment_{i}", 0.21, 0.56 + (i % 3) * 0.08, (hx, 0, rod_z),
                             cloths[i % len(cloths)], m_brass if idx == 2 else m_steel, root)

    # Lower shelf + folded stacks + handbags + shoes on floor
    craft.make_organic_slab("shelf_board", w * 0.5, 0.24, 0.022, (0, 0, 0.42), m_wood, root, edge_bevel=0.004)
    for k in range(2 + idx):
        fx = -w * 0.30 + k * 0.28
        craft.make_folded_cloth(f"folded_stack_{k}", 0.24, 0.28, 0.14 + (k % 2) * 0.05, 3 + (k % 2),
                                (fx, 0, 0.442), 0.04 * (k - 1), cloths[(k + 1) % len(cloths)], root)
    if idx >= 1:
        make_handbag("handbag_1", (w * 0.32, 0.02, 0.442), -0.2, m_leather, m_brass, root)
    if idx == 2:
        make_handbag("handbag_2", (w * 0.14, 0.02, 0.442), 0.15, m_leather_blk, m_brass, root)

    # Shoes at floor level
    for p in range(2 + idx):
        px = -w * 0.32 + p * 0.26
        make_shoe(f"shoe_L_{p}", (px - 0.045, -0.02, 0.0), 0.05, m_leather if p % 2 == 0 else m_leather_blk, m_sole, root)
        make_shoe(f"shoe_R_{p}", (px + 0.045, 0.01, 0.0), -0.03, m_leather if p % 2 == 0 else m_leather_blk, m_sole, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.7), build_variant(1, 0.0), build_variant(2, 1.8)]
    stats = std.finish("pack_wardrobe_contents", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92, az=-15, el=12)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

