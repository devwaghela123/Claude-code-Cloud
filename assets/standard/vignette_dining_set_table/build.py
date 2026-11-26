"""Tier 6 Part 3 #35: vignette_dining_set_table — plates, glasses, runner, centrepiece, napkins."""
import math, os, sys
import bpy, bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_plate(name, r, loc, mat, parent):
    prof = [
        (0.0, 0.004), (r * 0.62, 0.004), (r * 0.66, 0.0), (r * 0.70, 0.0),
        (r * 0.85, 0.012), (r, 0.020), (r - 0.003, 0.022), (r * 0.82, 0.015), (0.0, 0.008),
    ]
    return craft.make_lathe(name, prof, segments=36, mat=mat, parent=parent, loc=loc, subsurf=1)


def make_wine_glass(name, loc, mat, parent):
    prof = [
        (0.0, 0.0), (0.034, 0.0), (0.034, 0.003), (0.005, 0.008),
        (0.004, 0.085), (0.014, 0.095), (0.036, 0.130), (0.033, 0.175),
        (0.031, 0.175), (0.034, 0.130), (0.012, 0.098), (0.0, 0.095),
    ]
    return craft.make_lathe(name, prof, segments=28, mat=mat, parent=parent, loc=loc, subsurf=1)


def make_table_runner(name, w, l, loc, mat, parent):
    bm = bmesh.new()
    nx, ny = 20, 8
    verts = [[None] * ny for _ in range(nx)]
    for ix in range(nx):
        u = ix / (nx - 1)
        for iy in range(ny):
            v = iy / (ny - 1)
            x = (u - 0.5) * l
            y = (v - 0.5) * w
            z = 0.002 + 0.0015 * math.sin(u * 12.0 + v * 4.0)
            verts[ix][iy] = bm.verts.new((x, y, z))
    for ix in range(nx - 1):
        for iy in range(ny - 1):
            bm.faces.new((verts[ix][iy], verts[ix + 1][iy], verts[ix + 1][iy + 1], verts[ix][iy + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); ob.location = loc
    me.materials.append(mat)
    s = ob.modifiers.new("solid", "SOLIDIFY"); s.thickness = 0.0025; s.offset = 1.0
    return craft.link_obj(ob, parent)


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"vignette_dining_set_table__{names[idx]}", loc=(x_offset, 0, 0))
    m_glass = craft.make_glass_mat("DiningGlass")
    m_plate = std._principled("Porcelain", std._srgb("#F2EFE9"), rough=0.18)
    m_brass = std.M("brass")

    th = 0.75
    if idx == 0:
        m_wood = craft.make_wood_mat("DinOak", "#BD9162", "#9D7348", rough=0.40)
        m_runner = craft.make_woven_mat("RunnerGrey", "#C7C3BA")
        m_napkin = craft.make_woven_mat("NapkinWhite", "#EAE6DE")
        craft.make_organic_slab("table_top", 0.75, 0.44, 0.032, (0, 0, th - 0.032), m_wood, root)
        for sx in (-0.56, 0.56):
            for sy in (-0.28, 0.28):
                craft.make_tapered_leg(f"leg_{sx}_{sy}", 0.026, 0.016, (sx, sy, th - 0.028), (sx * 1.06, sy * 1.08, 0), m_wood, root)
        make_table_runner("runner", 0.30, 1.32, (0, 0, th), m_runner, root)
        for sx in (-0.34, 0.34):
            for sy in (-0.24, 0.24):
                make_plate(f"plate_{sx}_{sy}", 0.125, (sx, sy, th), m_plate, root)
                make_wine_glass(f"glass_{sx}_{sy}", (sx + 0.14, sy + (0.06 if sy > 0 else -0.06), th), m_glass, root)
                craft.make_folded_cloth(f"napkin_{sx}_{sy}", 0.10, 0.16, 0.014, 2, (sx - 0.14, sy, th), 0.05, m_napkin, root)
        craft.import_polyhaven("ceramic_vase_02.blend", "ASSET_ceramic_vase_02", "centre_vase", (0, 0, th + 0.003), 0.78, 0.2, root)

    elif idx == 1:
        m_teak = craft.make_wood_mat("DinTeak", "#6D4325", "#4D2C16", rough=0.35)
        m_runner = craft.make_woven_mat("RunnerTerracotta", "#B86446")
        m_napkin = craft.make_woven_mat("NapkinOchre", "#D2A76A")
        m_stoneware = std._principled("StonewareWarm", std._srgb("#DFD5C5"), rough=0.30)
        craft.make_organic_slab("table_top", 0.85, 0.46, 0.036, (0, 0, th - 0.036), m_teak, root)
        for sx in (-0.64, 0.64):
            for sy in (-0.30, 0.30):
                craft.make_tapered_leg(f"leg_{sx}_{sy}", 0.028, 0.017, (sx, sy, th - 0.032), (sx * 1.05, sy * 1.06, 0), m_teak, root, m_brass)
        make_table_runner("runner", 0.32, 1.52, (0, 0, th), m_runner, root)
        for sx in (-0.42, 0.0, 0.42):
            for sy in (-0.26, 0.26):
                make_plate(f"plate_{sx}_{sy}", 0.130, (sx, sy, th), m_stoneware, root)
                make_plate(f"side_plate_{sx}_{sy}", 0.088, (sx, sy, th + 0.016), m_plate, root)
                make_wine_glass(f"glass_{sx}_{sy}", (sx + 0.14, sy + (0.06 if sy > 0 else -0.06), th), m_glass, root)
                craft.make_folded_cloth(f"napkin_{sx}_{sy}", 0.10, 0.17, 0.016, 2, (sx, sy, th + 0.032), 0.08, m_napkin, root)
        craft.make_ceramic_bowl("centre_bowl", 0.11, 0.065, (-0.12, 0, th + 0.003), m_stoneware, root)
        craft.import_polyhaven("brass_vase_03.blend", "ASSET_brass_vase_03", "centre_vase", (0.14, 0, th + 0.003), 0.90, 0.4, root)

    else:
        m_marble = craft.make_wood_mat("DinMarble", "#E5E0D6", "#CEC7BA", rough=0.22)
        m_walnut = craft.make_wood_mat("DinWalnut", "#442B1E", "#2C1B12", rough=0.30)
        m_runner = craft.make_woven_mat("RunnerLinen", "#DDD5C6")
        m_napkin = craft.make_woven_mat("NapkinOlive", "#636E59")
        craft.make_organic_slab("table_top", 0.92, 0.48, 0.038, (0, 0, th - 0.038), m_marble, root)
        for sx in (-0.48, 0.48):
            craft.make_tapered_leg(f"ped_{sx}", 0.12, 0.10, (sx, 0, th - 0.038), (sx, 0, 0), m_walnut, root)
        make_table_runner("runner", 0.34, 1.66, (0, 0, th), m_runner, root)
        for sx in (-0.48, 0.0, 0.48):
            for sy in (-0.27, 0.27):
                make_plate(f"charger_{sx}_{sy}", 0.145, (sx, sy, th), m_brass, root)
                make_plate(f"plate_{sx}_{sy}", 0.122, (sx, sy, th + 0.012), m_plate, root)
                make_wine_glass(f"glass_{sx}_{sy}", (sx + 0.15, sy + (0.06 if sy > 0 else -0.06), th), m_glass, root)
                craft.make_folded_cloth(f"napkin_{sx}_{sy}", 0.11, 0.18, 0.018, 2, (sx, sy, th + 0.028), -0.06, m_napkin, root)
        craft.import_polyhaven("ceramic_vase_01.blend", "ASSET_ceramic_vase_01", "centre_vase", (0, 0, th + 0.003), 0.85, 0.3, root)
        craft.make_ceramic_bowl("centre_bowl", 0.10, 0.055, (-0.24, 0, th + 0.003), m_plate, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -2.5), build_variant(1, 0.0), build_variant(2, 2.7)]
    stats = std.finish("vignette_dining_set_table", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

