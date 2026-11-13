"""Tier 6 Part 3 #34: vignette_bedside — bedside table + lamp, books, glass, phone charger, alarm clock."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_water_glass(name, loc, glass_mat, parent):
    prof = [
        (0.0, 0.0), (0.030, 0.0), (0.032, 0.008), (0.037, 0.105),
        (0.035, 0.107), (0.034, 0.105), (0.029, 0.012), (0.0, 0.012),
    ]
    return craft.make_lathe(name, prof, segments=32, mat=glass_mat, parent=parent, loc=loc, subsurf=1)


def make_alarm_clock(name, loc, rot_z, body_mat, face_mat, brass_mat, parent):
    root_c = bpy.data.objects.new(name, None)
    root_c.location = loc
    root_c.rotation_euler = (0, 0, rot_z)
    craft.link_obj(root_c, parent)
    # Turned round retro-modern clock body on small brass feet
    std.cyl(name + "_body", 0.044, 0.034, (0, 0, 0.048), mat=body_mat, parent=root_c, rot=(math.pi * 0.5, 0, 0), verts=36, bev=0.004)
    std.cyl(name + "_face", 0.037, 0.004, (0, -0.018, 0.048), mat=face_mat, parent=root_c, rot=(math.pi * 0.5, 0, 0), verts=36, bev=0.001)
    for fx in (-0.024, 0.024):
        std.cyl(f"{name}_foot_{fx}", 0.004, 0.012, (fx, 0, 0.006), mat=brass_mat, parent=root_c, verts=12, bev=0.001)
    return root_c


def make_charger_pad(name, loc, rot_z, pad_mat, phone_mat, screen_mat, parent):
    root_p = bpy.data.objects.new(name, None)
    root_p.location = loc
    root_p.rotation_euler = (0, 0, rot_z)
    craft.link_obj(root_p, parent)
    std.cyl(name + "_pad", 0.044, 0.008, (0, 0, 0.004), mat=pad_mat, parent=root_p, verts=32, bev=0.002)
    std.rbox(name + "_phone", (0.072, 0.148, 0.008), (0, 0, 0.012), mat=phone_mat, parent=root_p, bev=0.003)
    std.rbox(name + "_screen", (0.066, 0.140, 0.001), (0, 0, 0.016), mat=screen_mat, parent=root_p, bev=0.0005)
    return root_p


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"vignette_bedside__{names[idx]}", loc=(x_offset, 0, 0))
    m_brass = std.M("brass")
    m_glass = craft.make_glass_mat("WaterGlass")
    m_pages = std._principled("Pages", std._srgb("#EFE9DC"), rough=0.82)
    m_shade = craft.make_woven_mat("BedShade", "#F5EFE6", rough=0.85)
    m_phone = std._principled("PhoneBody", (0.14, 0.15, 0.17), metal=0.7, rough=0.25)
    m_screen = std._principled("PhoneScreen", (0.02, 0.02, 0.03), rough=0.05)

    if idx == 0:
        m_wood = craft.make_wood_mat("BedOak", "#BF9364", "#A0764A", rough=0.40)
        m_lamp_b = std._principled("LampCream", std._srgb("#E5DFD3"), rough=0.35)
        m_bk1 = craft.make_woven_mat("BkBlue", "#42586E")
        th = 0.54
        craft.make_organic_slab("nightstand_top", 0.24, 0.21, 0.026, (0, 0, th - 0.026), m_wood, root)
        craft.make_organic_slab("nightstand_drawer", 0.22, 0.19, 0.14, (0, 0, th - 0.17), m_wood, root)
        for sx in (-0.18, 0.18):
            for sy in (-0.14, 0.14):
                craft.make_tapered_leg(f"ns_leg_{sx}_{sy}", 0.016, 0.010, (sx, sy, th - 0.16), (sx * 1.1, sy * 1.1, 0), m_wood, root)
        craft.make_lamp("bed_lamp", 0.38, 0.11, 0.08, 0.15, (-0.10, 0.06, th), m_lamp_b, m_brass, m_shade, root)
        craft.make_hardcover_book("book_1", 0.16, 0.23, 0.024, (0.11, -0.02, th), 0.18, m_bk1, m_pages, root)
        make_water_glass("water_glass", (-0.02, -0.10, th), m_glass, root)

    elif idx == 1:
        m_teak = craft.make_wood_mat("BedTeak", "#6E4427", "#4D2C16", rough=0.35)
        m_lamp_b = std._principled("LampTerra", std._srgb("#B35C3E"), rough=0.42)
        m_bk1 = craft.make_woven_mat("BkIndigo", "#2D4259")
        m_bk2 = craft.make_woven_mat("BkOchre", "#B86B2B")
        m_clk = std._principled("ClockSage", std._srgb("#6C7D6E"), rough=0.35)
        m_face = std._principled("ClockFace", std._srgb("#F5F0E6"), rough=0.50)
        th = 0.56
        craft.make_organic_slab("nightstand_top", 0.26, 0.22, 0.028, (0, 0, th - 0.028), m_teak, root)
        craft.make_organic_slab("nightstand_body", 0.24, 0.20, 0.18, (0, 0, th - 0.21), m_teak, root)
        for sx in (-0.19, 0.19):
            for sy in (-0.15, 0.15):
                craft.make_tapered_leg(f"ns_leg_{sx}_{sy}", 0.017, 0.011, (sx, sy, th - 0.20), (sx * 1.08, sy * 1.08, 0), m_teak, root, m_brass)
        craft.make_lamp("bed_lamp", 0.42, 0.12, 0.085, 0.16, (-0.11, 0.07, th), m_lamp_b, m_brass, m_shade, root)
        craft.make_hardcover_book("book_1", 0.16, 0.23, 0.024, (0.12, 0.02, th), -0.12, m_bk1, m_pages, root)
        craft.make_hardcover_book("book_2", 0.15, 0.21, 0.020, (0.12, 0.02, th + 0.024), -0.04, m_bk2, m_pages, root)
        make_water_glass("water_glass", (-0.12, -0.10, th), m_glass, root)
        make_alarm_clock("alarm_clock", (0.04, 0.09, th), 0.20, m_clk, m_face, m_brass, root)
        make_charger_pad("charger", (0.08, -0.11, th), -0.25, m_teak, m_phone, m_screen, root)

    else:
        m_walnut = craft.make_wood_mat("BedWalnut", "#462E20", "#2C1B12", rough=0.30)
        m_trav = craft.make_wood_mat("BedTrav", "#DDD5C7", "#C6BCA9", rough=0.32)
        m_lamp_b = std._principled("LampBrass", (0.78, 0.60, 0.26), metal=0.90, rough=0.22)
        m_bk1 = craft.make_woven_mat("BkChar", "#2B2D30")
        m_bk2 = craft.make_woven_mat("BkLinen", "#D8D0C2")
        m_clk = std._principled("ClockMatte", (0.16, 0.17, 0.18), rough=0.35)
        m_face = std._principled("ClockFace2", std._srgb("#F7F4EE"), rough=0.45)
        th = 0.56
        craft.make_organic_slab("nightstand_top", 0.28, 0.23, 0.032, (0, 0, th - 0.032), m_trav, root)
        std.cyl("nightstand_drum", 0.20, th - 0.032, (0, 0, (th - 0.032) * 0.5), mat=m_walnut, parent=root, verts=36, bev=0.004)
        craft.make_lamp("bed_lamp", 0.44, 0.13, 0.095, 0.17, (-0.12, 0.07, th), m_lamp_b, m_brass, m_shade, root)
        craft.make_hardcover_book("book_1", 0.17, 0.24, 0.025, (0.13, 0.03, th), 0.14, m_bk1, m_pages, root)
        craft.make_hardcover_book("book_2", 0.15, 0.22, 0.020, (0.13, 0.03, th + 0.025), 0.22, m_bk2, m_pages, root)
        make_water_glass("water_glass", (-0.14, -0.11, th), m_glass, root)
        make_alarm_clock("alarm_clock", (0.04, 0.11, th), 0.10, m_clk, m_face, m_brass, root)
        make_charger_pad("charger", (0.08, -0.11, th), 0.30, m_walnut, m_phone, m_screen, root)
        craft.import_polyhaven("ceramic_vase_01.blend", "ASSET_ceramic_vase_01", "bed_vase", (0.16, 0.13, th), 0.55, 0.2, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.2), build_variant(1, 0.0), build_variant(2, 1.2)]
    stats = std.finish("vignette_bedside", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

