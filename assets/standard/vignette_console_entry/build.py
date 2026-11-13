"""Tier 6 Part 3 #32: vignette_console_entry — console, mirror, keys bowl, lamp, vase, shoe bench."""
import math, os, sys
import bpy, bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_mirror(name, w, h, loc, frame_mat, glass_mat, parent, arched=False):
    root_m = bpy.data.objects.new(name, None)
    root_m.location = loc
    craft.link_obj(root_m, parent)
    if arched:
        # Arched pill mirror frame + glass
        pts = []
        segs = 20
        r = w * 0.5
        cy = h - r
        for i in range(segs + 1):
            a = math.pi * i / segs
            pts.append((r * math.cos(a), cy + r * math.sin(a)))
        pts.extend([(-r, 0.0), (r, 0.0)])
        bm = bmesh.new()
        verts = [bm.verts.new((x, 0.0, z)) for x, z in pts]
        bm.faces.new(verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name + "_glass")
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name + "_glass", me)
        me.materials.append(glass_mat)
        s = ob.modifiers.new("solid", "SOLIDIFY"); s.thickness = 0.008
        craft.link_obj(ob, root_m)
        # Brass/wood rim
        cu = bpy.data.curves.new(name + "_rim", "CURVE"); cu.dimensions = "3D"
        cu.bevel_depth = 0.012; cu.bevel_resolution = 4
        sp = cu.splines.new("POLY"); sp.use_cyclic_u = True
        sp.points.add(len(pts) - 1)
        for i, (x, z) in enumerate(pts):
            sp.points[i].co = (x, -0.004, z, 1)
        rob = bpy.data.objects.new(name + "_rim", cu)
        cu.materials.append(frame_mat)
        craft.link_obj(rob, root_m)
    else:
        std.rbox(name + "_frame", (w + 0.04, 0.025, h + 0.04), (0, 0, h * 0.5), mat=frame_mat, parent=root_m, bev=0.005)
        std.rbox(name + "_glass", (w, 0.012, h), (0, -0.008, h * 0.5), mat=glass_mat, parent=root_m, bev=0.001)
    return root_m


def make_shoe_bench(name, w, d, h, loc, wood_mat, cushion_mat, parent):
    root_b = bpy.data.objects.new(name, None)
    root_b.location = loc
    craft.link_obj(root_b, parent)
    craft.make_organic_slab(name + "_frame", w * 0.5, d * 0.5, 0.028, (0, 0, h - 0.065), wood_mat, root_b, edge_bevel=0.008)
    craft.make_pillow_cushion(name + "_cushion", w * 0.94, d * 0.90, 0.055, (0, 0, h - 0.015), (0, 0, 0), cushion_mat, root_b)
    for sx in (-w * 0.40, w * 0.40):
        for sy in (-d * 0.34, d * 0.34):
            craft.make_tapered_leg(f"{name}_leg_{sx}_{sy}", 0.018, 0.011,
                                   (sx, sy, h - 0.06), (sx * 1.08, sy * 1.10, 0.0), wood_mat, root_b)
    return root_b


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"vignette_console_entry__{names[idx]}", loc=(x_offset, 0, 0))
    m_brass = std.M("brass")
    m_mirror_glass = std._principled("MirrorGlass", (0.85, 0.88, 0.90), metal=0.98, rough=0.03)
    m_shade = craft.make_woven_mat("LinenShade", "#F3EDE2", rough=0.85)

    if idx == 0:
        m_wood = craft.make_wood_mat("EntryOak", "#BD9162", "#9D7348", rough=0.40)
        m_bowl = std._principled("EntryBowl", std._srgb("#EAE6DC"), rough=0.35)
        m_key = std._principled("KeyMetal", (0.72, 0.74, 0.76), metal=0.9, rough=0.25)
        ch = 0.78
        craft.make_organic_slab("console_top", 0.55, 0.18, 0.028, (0, 0, ch - 0.028), m_wood, root)
        for sx in (-0.42, 0.42):
            for sy in (-0.11, 0.11):
                craft.make_tapered_leg(f"con_leg_{sx}_{sy}", 0.019, 0.011, (sx, sy, ch - 0.025), (sx * 1.08, sy * 1.12, 0), m_wood, root)
        make_mirror("wall_mirror", 0.52, 0.72, (0, 0.14, ch + 0.12), m_wood, m_mirror_glass, root, arched=True)
        craft.make_ceramic_bowl("keys_bowl", 0.085, 0.038, (-0.22, -0.02, ch), m_bowl, root, m_key)
        craft.import_polyhaven("ceramic_vase_03.blend", "ASSET_ceramic_vase_03", "console_vase", (0.24, 0.01, ch), 0.75, 0.2, root)

    elif idx == 1:
        m_teak = craft.make_wood_mat("EntryTeak", "#6D4325", "#4D2C16", rough=0.35)
        m_cush = craft.make_woven_mat("BenchJute", "#C7A77C", rough=0.90)
        m_bowl = std._principled("BrassBowl", (0.78, 0.60, 0.26), metal=0.88, rough=0.24)
        m_lamp_b = std._principled("LampTerra", std._srgb("#B45D3F"), rough=0.45)
        ch = 0.80
        craft.make_organic_slab("console_top", 0.62, 0.19, 0.032, (0, 0, ch - 0.032), m_teak, root)
        craft.make_organic_slab("console_shelf", 0.54, 0.15, 0.018, (0, 0, 0.22), m_teak, root)
        for sx in (-0.48, 0.48):
            for sy in (-0.12, 0.12):
                craft.make_tapered_leg(f"con_leg_{sx}_{sy}", 0.020, 0.012, (sx, sy, ch - 0.028), (sx * 1.06, sy * 1.08, 0), m_teak, root, m_brass)
        make_mirror("wall_mirror", 0.56, 0.78, (-0.04, 0.15, ch + 0.10), m_brass, m_mirror_glass, root, arched=True)
        craft.make_ceramic_bowl("keys_bowl", 0.095, 0.042, (-0.02, -0.02, ch), m_bowl, root)
        craft.make_lamp("console_lamp", 0.44, 0.13, 0.09, 0.17, (-0.38, 0.02, ch), m_lamp_b, m_brass, m_shade, root)
        craft.import_polyhaven("wicker_basket_01.blend", "ASSET_wicker_basket_01", "entry_basket", (-0.28, 0.0, 0.238), 0.45, 0.3, root)
        make_shoe_bench("shoe_bench", 0.75, 0.32, 0.42, (1.08, -0.05, 0.0), m_teak, m_cush, root)
        craft.import_polyhaven("potted_plant_04.blend", "ASSET_potted_plant_04", "entry_plant", (0.36, 0.0, ch), 0.65, 0.1, root)

    else:
        m_walnut = craft.make_wood_mat("EntryWalnut", "#442B1E", "#2C1B12", rough=0.30)
        m_marble = craft.make_wood_mat("EntryMarble", "#E6E2DA", "#CFC9BE", rough=0.22)
        m_cush = craft.make_woven_mat("BenchBoucle", "#E6DFD3", rough=0.92)
        m_lamp_b = std._principled("LampAlabaster", std._srgb("#E8E1D4"), rough=0.28)
        ch = 0.82
        craft.make_organic_slab("console_top", 0.68, 0.21, 0.036, (0, 0, ch - 0.036), m_marble, root, kidney=0.12)
        for sx in (-0.36, 0.36):
            craft.make_tapered_leg(f"ped_l_{sx}", 0.085, 0.070, (sx, 0, ch - 0.036), (sx, 0, 0), m_walnut, root)
        make_mirror("wall_mirror", 0.62, 0.84, (0, 0.16, ch + 0.10), m_brass, m_mirror_glass, root, arched=True)
        craft.make_ceramic_bowl("keys_bowl", 0.10, 0.044, (-0.05, -0.02, ch), m_marble, root)
        craft.make_lamp("console_lamp", 0.48, 0.14, 0.10, 0.18, (-0.42, 0.01, ch), m_lamp_b, m_brass, m_shade, root)
        craft.import_polyhaven("brass_vase_03.blend", "ASSET_brass_vase_03", "console_vase", (0.36, 0.02, ch), 1.0, 0.4, root)
        craft.import_polyhaven("standing_picture_frame_01.blend", "ASSET_standing_picture_frame_01", "entry_frame", (0.16, 0.04, ch), 0.9, -0.25, root)
        make_shoe_bench("shoe_bench", 0.82, 0.34, 0.44, (0.85, -0.06, 0.0), m_walnut, m_cush, root)
        craft.import_polyhaven("potted_plant_01.blend", "ASSET_potted_plant_01", "floor_plant", (-0.82, -0.05, 0.0), 0.62, 0.5, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -2.4), build_variant(1, 0.0), build_variant(2, 2.6)]
    stats = std.finish("vignette_console_entry", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.95)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

