"""AVITOR Standard Kit: balcony_set (Film 01 Residential Support pack, asset #77).
Architectural Residential Balcony Furniture, Terrace Lounge Sets & Outdoor Relaxation Nooks.

Variants:
  - compact_bistro_acacia_set: Indian apartment balcony folding bistro set (~1400 x 900 x 840 mm) with slatted solid
                               acacia wood round table (Ø700 mm, H 740 mm), 2 folding slatted chairs with weather-resistant
                               cream seat cushions, and railing-mounted terracotta planter trough with botanical foliage.
  - outdoor_rattan_lounge_pair: Luxury covered terrace lounge set (~2100 x 950 x 780 mm) featuring 2 woven synthetic PE
                                rattan tub armchairs on powder-coated aluminium frames, plush olefin outdoor cushions,
                                and a round tempered glass-top coffee table.
  - hanging_swing_egg_chair_nook: Contemporary balcony relaxation nook (~1600 x 1200 x 1950 mm) featuring a freestanding
                                  curved steel C-frame hammock stand with suspended woven rattan egg chair, plush tufted
                                  cushion, round jute outdoor rug, and ceramic side stool.

Real dimensions:
  - compact_bistro_acacia_set: 1400 x 900 x 840 mm (table Ø700 x 740 mm, chairs 440 x 510 x 820 mm).
  - outdoor_rattan_lounge_pair: 2100 x 950 x 780 mm (tub chairs 740 x 740 x 780 mm, coffee table Ø600 x 440 mm).
  - hanging_swing_egg_chair_nook: 1600 x 1200 x 1950 mm (C-stand H 1950 mm, egg basket 880 x 720 x 1140 mm, rug Ø1200 mm).
  - Standards: EN 581-1 / EN 581-2 / EN 581-3 (Outdoor furniture — seating and tables for camping, domestic and contract use).

Origin: (0, 0, 0) at floor level at bottom centre of each set (front faces -Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def mats():
    S = std._srgb
    # Outdoor Woods & Wicker/Rattan
    m_acacia = std._principled("wood_acacia_oiled", S("#8E5633"), rough=0.40, coat=0.15, noise=0.07, bump=0.04)
    m_rattan_natural = std._principled("rattan_pe_natural_weave", S("#B69468"), rough=0.58, noise=0.12, bump=0.08)
    m_rattan_taupe = std._principled("rattan_pe_weathered_taupe", S("#7E7367"), rough=0.60, noise=0.12, bump=0.08)
    m_jute_rug = std._principled("fiber_jute_braided_rug", S("#BC9F74"), rough=0.82, sheen=0.5, noise=0.14, bump=0.10)

    # Outdoor Textiles & Olefin Cushions
    m_cushion_cream = std._principled("fabric_olefin_cream", S("#EBE6DC"), rough=0.72, sheen=0.6, noise=0.06, bump=0.03)
    m_cushion_sand = std._principled("fabric_sunbrella_sand", S("#D4CBB8"), rough=0.74, sheen=0.6, noise=0.06, bump=0.03)
    m_cushion_sage = std._principled("fabric_outdoor_sage_pillow", S("#7B8B77"), rough=0.72, sheen=0.5, noise=0.06)

    # Metals, Glass & Ceramics
    m_alu_anthracite = std._principled("metal_powder_anthracite", S("#26282B"), rough=0.38, metal=0.85, noise=0.04)
    m_chrome_chain = std._principled("steel_galvanized_chain", S("#C2C6CA"), rough=0.22, metal=1.0, noise=0.03)
    m_glass_tempered = std._principled("glass_outdoor_tempered", S("#D8E4E2"), rough=0.03, trans=0.88, ior=1.52, noise=0.0)
    m_terracotta = std._principled("clay_terracotta_planter", S("#BA6442"), rough=0.62, noise=0.08, bump=0.05)
    m_soil_dark = std._principled("soil_organic_potting", S("#2B211B"), rough=0.90, noise=0.12, bump=0.10)
    m_foliage_green = std._principled("plant_balcony_foliage", S("#3B5E38"), rough=0.50, sheen=0.3, noise=0.06)
    m_ceramic_glaze = std._principled("ceramic_stool_celadon", S("#8CA39B"), rough=0.18, coat=0.80, noise=0.03)

    return dict(
        acacia=m_acacia,
        rattan_natural=m_rattan_natural,
        rattan_taupe=m_rattan_taupe,
        jute_rug=m_jute_rug,
        cushion_cream=m_cushion_cream,
        cushion_sand=m_cushion_sand,
        cushion_sage=m_cushion_sage,
        alu_anthracite=m_alu_anthracite,
        chrome_chain=m_chrome_chain,
        glass_tempered=m_glass_tempered,
        terracotta=m_terracotta,
        soil_dark=m_soil_dark,
        foliage_green=m_foliage_green,
        ceramic_glaze=m_ceramic_glaze,
    )

# ---------------------------------------------------------------- Variant 1: Compact Bistro Acacia Set
def build_compact_bistro_acacia_set(x_off, M):
    """1400 x 900 x 840 mm Indian apartment balcony folding bistro set with Ø700 mm acacia table, 2 chairs & planter."""
    root = std.root("balcony_set__compact_bistro_acacia_set", loc=(x_off, 0, 0))

    # 1. Slatted Solid Acacia Wood Round Folding Table (Ø700 mm, H 740 mm at centre X = 0, Y = -0.040 m)
    ty = -0.040
    r_tab = 0.350
    h_tab = 0.740
    # Circular perimeter rim under-frame
    std.torus("bistro_table_rim", r_tab - 0.025, 0.014, (0, ty, h_tab - 0.024), mat=M["acacia"], parent=root, major=36, minor=10)
    # 9 Slatted solid acacia top planks trimmed to circular Ø700 mm chord length
    n_slats = 9
    pitch = (2 * r_tab - 0.030) / n_slats
    for si in range(n_slats):
        sy = (si - (n_slats - 1) / 2) * pitch
        chord = 2.0 * math.sqrt(max(0.01, r_tab * r_tab - sy * sy))
        std.rbox(f"table_slat_{si}", (chord, pitch * 0.80, 0.018), (0, ty + sy, h_tab - 0.009), mat=M["acacia"], parent=root, bev=0.003)

    # Folding X-frame acacia legs (2 pairs crossed along Y, connected by pivot dowels)
    leg_len = 0.785
    leg_ang = math.radians(22)
    for sx in (-0.210, 0.210):
        std.rbox(f"table_leg_a_{sx}", (0.024, 0.038, leg_len), (sx, ty, (h_tab - 0.020) / 2),
                 mat=M["acacia"], parent=root, bev=0.003, rot=(leg_ang, 0, 0))
        std.rbox(f"table_leg_b_{sx}", (0.024, 0.038, leg_len), (sx, ty, (h_tab - 0.020) / 2),
                 mat=M["acacia"], parent=root, bev=0.003, rot=(-leg_ang, 0, 0))
    for sz, sy_off in ((0.360, 0.0), (0.120, -0.180), (0.120, 0.180)):
        cyl_axis(f"table_stretcher_{sz}_{sy_off}", 0.011, 0.440, (0, ty + sy_off, sz), mat=M["acacia"], parent=root, axis="X", verts=14)

    # 2. Two Folding Slatted Acacia Chairs with Weather-Resistant Cream Seat Cushions (angled inward at X = ±0.480 m)
    for side, cx, yaw_deg in (("left", -0.480, 78), ("right", 0.480, -78)):
        c_empty = bpy.data.objects.new(f"bistro_chair_{side}", None)
        c_empty.location = (cx, -0.050, 0.0)
        c_empty.rotation_euler = (0, 0, math.radians(yaw_deg))
        bpy.context.scene.collection.objects.link(c_empty)
        c_empty.parent = root

        # Chair rear/front X-legs (seat W = 420 mm, D = 420 mm, seat H = 450 mm, total back H = 820 mm)
        for lx in (-0.195, 0.195):
            # Long stiles running from front foot (Y=-0.20, Z=0) up to top backrest (Y=+0.21, Z=0.82)
            std.rbox(f"ch_stile_back_{side}_{lx}", (0.022, 0.034, 0.870), (lx, 0.020, 0.415),
                     mat=M["acacia"], parent=c_empty, bev=0.003, rot=(math.radians(-24), 0, 0))
            # Crossing front/rear leg from rear foot (Y=+0.22, Z=0) to front seat rail (Y=-0.19, Z=0.45)
            std.rbox(f"ch_leg_cross_{side}_{lx}", (0.022, 0.034, 0.590), (lx, 0.015, 0.232),
                     mat=M["acacia"], parent=c_empty, bev=0.003, rot=(math.radians(42), 0, 0))
            # Seat side rails
            std.rbox(f"ch_seat_rail_{side}_{lx}", (0.022, 0.380, 0.028), (lx, 0.0, 0.435), mat=M["acacia"], parent=c_empty, bev=0.002)

        # 5 Slatted acacia seat slats
        for si in range(5):
            sy = -0.145 + si * 0.072
            std.rbox(f"ch_seat_slat_{side}_{si}", (0.390, 0.054, 0.014), (0, sy, 0.452), mat=M["acacia"], parent=c_empty, bev=0.002)

        # Weather-resistant cream seat pad cushion with tie straps (380 x 360 x 42 mm)
        std.rbox(f"ch_cushion_{side}", (0.380, 0.350, 0.042), (0, -0.010, 0.480), mat=M["cushion_cream"], parent=c_empty, bev=0.014, seg=3)

        # 4 Curved/angled acacia backrest slats (Z = 0.580 to 0.800 m)
        for bi in range(4):
            bz = 0.595 + bi * 0.065
            by = 0.110 + bi * 0.028
            std.rbox(f"ch_back_slat_{side}_{bi}", (0.415, 0.016, 0.052), (0, by, bz),
                     mat=M["acacia"], parent=c_empty, bev=0.003, rot=(math.radians(-18), 0, 0))

    # 3. Railing-Mounted Terracotta Planter Trough & Balcony Railing Section at Rear (Y = +0.310 m, Z = 0 to 0.840 m)
    # Minimalist anthracite balcony balustrade rail post & top bar (1400 mm span so full set bbox is 1400 x 900 x 840 mm)
    std.rbox("balcony_rail_top", (1.400, 0.040, 0.030), (0, 0.430, 0.780), mat=M["alu_anthracite"], parent=root, bev=0.003)
    std.rbox("balcony_rail_bot", (1.400, 0.040, 0.024), (0, 0.430, 0.012), mat=M["alu_anthracite"], parent=root, bev=0.002)
    for px in (-0.680, 0.0, 0.680):
        std.rbox(f"balcony_post_{px}", (0.030, 0.030, 0.760), (px, 0.430, 0.390), mat=M["alu_anthracite"], parent=root, bev=0.002)

    # Over-railing metal saddle brackets + Terracotta Planter Trough (680 x 210 x 190 mm at Z = 0.620 m)
    for bx in (-0.220, 0.220):
        std.rbox(f"planter_hook_{bx}", (0.024, 0.230, 0.210), (bx, 0.335, 0.690), mat=M["alu_anthracite"], parent=root, bev=0.002)
    std.rbox("terracotta_trough", (0.680, 0.210, 0.180), (0, 0.320, 0.660), mat=M["terracotta"], parent=root, bev=0.008, seg=3)
    std.rbox("terracotta_rim", (0.710, 0.230, 0.028), (0, 0.320, 0.745), mat=M["terracotta"], parent=root, bev=0.005, seg=2)
    std.rbox("planter_soil", (0.660, 0.185, 0.020), (0, 0.320, 0.740), mat=M["soil_dark"], parent=root, bev=0.003)
    # Lush balcony herbs / foliage clusters rising to Z = 0.840 m
    for fi, fx in enumerate((-0.230, -0.115, 0.0, 0.115, 0.230)):
        r_fol = 0.068 if fi % 2 == 0 else 0.060
        cyl_axis(f"foliage_cluster_{fi}", r_fol, 0.095, (fx, 0.320, 0.792),
                 mat=M["foliage_green"], parent=root, axis="Z", verts=16, bev=0.025, seg=3)

    return root

# ---------------------------------------------------------------- Variant 2: Outdoor Rattan Lounge Pair
def build_outdoor_rattan_lounge_pair(x_off, M):
    """2100 x 950 x 780 mm luxury terrace lounge set with 2 woven PE rattan tub armchairs, cushions & glass coffee table."""
    root = std.root("balcony_set__outdoor_rattan_lounge_pair", loc=(x_off, 0, 0))

    # 1. Two Woven Synthetic PE Rattan Tub Armchairs on Powder-Coated Aluminium Frames (at X = ±0.670 m)
    for side, cx, yaw_deg in (("left", -0.670, 14), ("right", 0.670, -14)):
        chair_e = bpy.data.objects.new(f"rattan_tub_chair_{side}", None)
        chair_e.location = (cx, 0.040, 0.0)
        chair_e.rotation_euler = (0, 0, math.radians(yaw_deg))
        bpy.context.scene.collection.objects.link(chair_e)
        chair_e.parent = root

        # Powder-coated anthracite aluminium sled / 4-leg base (Z = 0 to 0.240 m)
        for lx in (-0.280, 0.280):
            for ly, ang in ((-0.250, -8), (0.250, 8)):
                cyl_axis(f"tub_leg_{side}_{lx}_{ly}", 0.016, 0.250, (lx, ly, 0.125),
                         mat=M["alu_anthracite"], parent=chair_e, rot=(math.radians(ang), 0, 0), verts=16)
            std.rbox(f"tub_rail_{side}_{lx}", (0.026, 0.540, 0.026), (lx, 0, 0.240), mat=M["alu_anthracite"], parent=chair_e, bev=0.002)

        # Woven PE Rattan seat deck (720 x 700 x 80 mm at Z = 0.250 to 0.330 m)
        std.rbox(f"tub_seat_deck_{side}", (0.710, 0.680, 0.080), (0, 0, 0.290), mat=M["rattan_taupe"], parent=chair_e, bev=0.020, seg=3)

        # Curved U-Shaped Woven PE Rattan Tub Backrest & Armrest Shell (Z = 0.290 to 0.780 m)
        # Construct smooth organic U-shell via bmesh arch around rear & sides (opening towards -Y)
        bm_shell = bmesh.new()
        n_arc = 22
        r_in_x, r_in_y = 0.305, 0.280
        r_out_x, r_out_y = 0.365, 0.340
        ring_b_in, ring_b_out = [], []
        ring_t_in, ring_t_out = [], []
        for i in range(n_arc + 1):
            # Angle from -30 deg (front right arm) around +Y back to 210 deg (front left arm)
            th = math.radians(-25 + 230.0 * i / n_arc)
            cs, sn = math.cos(th), math.sin(th)
            # Profile height rises from 0.610 m at front armrest tips to 0.780 m at center back (th = 90 deg)
            arch_factor = max(0.0, sn)
            z_top = 0.610 + 0.170 * (arch_factor ** 1.4)
            ring_b_in.append(bm_shell.verts.new((r_in_x * cs, r_in_y * sn, 0.290)))
            ring_b_out.append(bm_shell.verts.new((r_out_x * cs, r_out_y * sn, 0.290)))
            ring_t_in.append(bm_shell.verts.new(((r_in_x + 0.020) * cs, (r_in_y + 0.020) * sn, z_top)))
            ring_t_out.append(bm_shell.verts.new(((r_out_x + 0.030) * cs, (r_out_y + 0.030) * sn, z_top)))

        for i in range(n_arc):
            bm_shell.faces.new([ring_b_out[i], ring_b_out[i + 1], ring_t_out[i + 1], ring_t_out[i]])
            bm_shell.faces.new([ring_b_in[i + 1], ring_b_in[i], ring_t_in[i], ring_t_in[i + 1]])
            bm_shell.faces.new([ring_t_out[i], ring_t_out[i + 1], ring_t_in[i + 1], ring_t_in[i]])
            bm_shell.faces.new([ring_b_in[i], ring_b_in[i + 1], ring_b_out[i + 1], ring_b_out[i]])
        # Cap front arm ends
        bm_shell.faces.new([ring_b_in[0], ring_b_out[0], ring_t_out[0], ring_t_in[0]])
        bm_shell.faces.new([ring_b_out[-1], ring_b_in[-1], ring_t_in[-1], ring_t_out[-1]])

        ob_shell = std._mesh_obj(f"tub_rattan_shell_{side}", bm_shell, M["rattan_taupe"], chair_e, smooth=True)
        std.bevel(ob_shell, 0.012, 2)

        # Plush Olefin Outdoor Seat Cushion (610 x 590 x 115 mm at Z = 0.330 to 0.445 m)
        std.rbox(f"tub_seat_cushion_{side}", (0.600, 0.580, 0.115), (0, -0.020, 0.388),
                 mat=M["cushion_sand"], parent=chair_e, bev=0.032, seg=4)
        # Plush Olefin Back Cushion + Sage Throw Pillow
        std.rbox(f"tub_back_cushion_{side}", (0.540, 0.160, 0.340), (0, 0.175, 0.575),
                 mat=M["cushion_sand"], parent=chair_e, bev=0.040, seg=4, rot=(math.radians(-14), 0, 0))
        std.rbox(f"tub_accent_pillow_{side}", (0.340, 0.110, 0.240), (0, 0.095, 0.525),
                 mat=M["cushion_sage"], parent=chair_e, bev=0.035, seg=3, rot=(math.radians(-20), 0, 0))

    # 2. Round Tempered Glass-Top Coffee Table (Ø620 mm, H 440 mm at centre X = 0, Y = -0.140 m)
    ct_y = -0.140
    # Woven rattan cylindrical drum pedestal & powder-coated base ring
    std.torus("coffee_base_ring", 0.270, 0.014, (0, ct_y, 0.014), mat=M["alu_anthracite"], parent=root, major=36, minor=10)
    cyl_axis("coffee_rattan_drum", 0.285, 0.390, (0, ct_y, 0.215), mat=M["rattan_taupe"], parent=root, axis="Z", verts=36, bev=0.010, seg=3)
    # Recessed tempered glass tabletop (Ø610 mm x 10 mm at Z = 0.435 m) with rattan perimeter rim
    std.torus("coffee_top_rim", 0.295, 0.018, (0, ct_y, 0.422), mat=M["rattan_taupe"], parent=root, major=36, minor=10)
    cyl_axis("coffee_glass_top", 0.285, 0.010, (0, ct_y, 0.432), mat=M["glass_tempered"], parent=root, axis="Z", verts=36, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 3: Hanging Swing Egg Chair Nook
def build_hanging_swing_egg_chair_nook(x_off, M):
    """1600 x 1200 x 1950 mm contemporary balcony nook with steel C-frame stand, suspended rattan egg chair, rug & stool."""
    root = std.root("balcony_set__hanging_swing_egg_chair_nook", loc=(x_off, 0, 0))

    # 1. Round Braided Jute Outdoor Rug on Floor (Ø1200 mm x 10 mm, centered at X = -0.100, Y = 0, Z = 0.005 m)
    cyl_axis("round_jute_rug", 0.600, 0.010, (-0.100, 0.0, 0.005), mat=M["jute_rug"], parent=root, axis="Z", verts=48, bev=0.004)

    # 2. Freestanding Curved Steel C-Frame Hammock Stand (H = 1950 mm, centred at X = -0.150 m)
    cx = -0.150
    # Circular heavy-gauge steel base ring (Ø1020 mm tube Ø42 mm resting on floor at Z = 0.025 m)
    std.torus("cstand_base_ring", 0.490, 0.021, (cx, 0.040, 0.025), mat=M["alu_anthracite"], parent=root, major=44, minor=12)
    # Rear cross-brace stabilizing feet
    std.rbox("cstand_rear_gusset", (0.260, 0.180, 0.032), (cx, 0.480, 0.026), mat=M["alu_anthracite"], parent=root, bev=0.004)

    # Curved C-Frame Cantilever Pole (rises from rear base Y=+0.51, Z=0.025 up to Z=1.930 m and arches forward to Y=-0.040 m)
    c_pts = []
    n_c = 20
    for i in range(n_c + 1):
        t = i / n_c
        # Smooth C-arch from rear foot (Z=0.025 m) up and over top hook point (Z=1.928 m)
        ang = math.radians(102.0 * t)
        py = 0.040 + 0.470 * math.cos(ang)
        pz = 0.025 + 1.903 * math.sin(ang)
        c_pts.append((cx, py, pz))
    std.tube("cstand_curved_pole", c_pts, 0.022, mat=M["alu_anthracite"], parent=root, res=16)

    # Heavy-Duty Galvanized Suspension Spring & Chain Assembly (Z = 1.690 to 1.910 m at X = cx, Y = -0.040 m)
    for ci, cz in enumerate((1.885, 1.835, 1.785, 1.735)):
        rot_c = (math.pi / 2, 0, 0) if ci % 2 == 0 else (0, math.pi / 2, 0)
        std.torus(f"susp_chain_link_{ci}", 0.028, 0.007, (cx, -0.040, cz), mat=M["chrome_chain"], parent=root, rot=rot_c, major=20, minor=8)

    # 3. Suspended Woven Rattan Egg Chair Basket (880 x 720 x 1140 mm, suspended from Z = 0.560 to 1.700 m)
    egg_cz = 1.130
    egg_cy = -0.040
    # Construct open-front ovoid egg basket shell + structural weave ribs
    # Outer arched rim frame around front opening of egg basket (tilted 10 deg back, semi-axes 0.430 m X, 0.560 m Z)
    rim_pts = []
    for i in range(33):
        th = 2.0 * math.pi * i / 32
        rx = 0.430 * math.cos(th)
        rz = 0.560 * math.sin(th)
        ry = -0.220 + 0.060 * (math.sin(th) ** 2)
        rim_pts.append((cx + rx, egg_cy + ry, egg_cz + rz))
    std.tube("egg_front_rim", rim_pts, 0.018, mat=M["rattan_natural"], parent=root, res=12)

    # Rear hemispherical / ovoid woven rattan shell cupping from the front rim back to Y = +0.340 m
    bm_egg = bmesh.new()
    n_u, n_v = 24, 14
    grid_v = []
    for iv in range(n_v + 1):
        v = iv / n_v  # 0 at front opening rim -> 1 at rear apex of egg basket
        phi = v * (math.pi / 2)
        row = []
        for iu in range(n_u):
            th = 2.0 * math.pi * iu / n_u
            rx = 0.430 * math.cos(phi) * math.cos(th)
            rz = 0.560 * math.cos(phi) * math.sin(th)
            ry = -0.220 + 0.060 * (math.sin(th) ** 2) * math.cos(phi) + 0.540 * math.sin(phi)
            row.append(bm_egg.verts.new((cx + rx, egg_cy + ry, egg_cz + rz)))
        grid_v.append(row)

    for iv in range(n_v):
        for iu in range(n_u):
            iu_next = (iu + 1) % n_u
            bm_egg.faces.new([grid_v[iv][iu], grid_v[iv][iu_next], grid_v[iv + 1][iu_next], grid_v[iv + 1][iu]])

    ob_egg = std._mesh_obj("egg_rattan_basket_shell", bm_egg, M["rattan_natural"], root, smooth=True)
    sol = ob_egg.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.018
    sol.offset = 0.0
    std.bevel(ob_egg, 0.004, 2)

    # Plush Tufted Cream Seat & Wrap-Around Nest Cushion + Headrest Pillow inside the Egg Basket
    std.rbox("egg_seat_cushion", (0.640, 0.520, 0.140), (cx, egg_cy + 0.040, 0.720),
             mat=M["cushion_cream"], parent=root, bev=0.055, seg=4)
    std.rbox("egg_back_cushion", (0.620, 0.160, 0.580), (cx, egg_cy + 0.210, 1.040),
             mat=M["cushion_cream"], parent=root, bev=0.060, seg=4, rot=(math.radians(-16), 0, 0))
    std.rbox("egg_head_pillow", (0.360, 0.110, 0.210), (cx, egg_cy + 0.160, 1.410),
             mat=M["cushion_sage"], parent=root, bev=0.040, seg=3, rot=(math.radians(-10), 0, 0))

    # 4. Glazed Celadon Ceramic Drum Side Stool (Ø340 mm, H 450 mm at X = +0.580 m, Y = -0.180 m)
    bm_st = bmesh.new()
    n_s = 28
    r_prof = [(0.0, 0.145), (0.110, 0.168), (0.225, 0.175), (0.340, 0.168), (0.450, 0.148)]
    s_rings = []
    for pz, pr in r_prof:
        ring = [bm_st.verts.new((0.580 + pr * math.cos(2 * math.pi * i / n_s),
                                 -0.180 + pr * math.sin(2 * math.pi * i / n_s), pz)) for i in range(n_s)]
        s_rings.append(ring)
    bm_st.faces.new(s_rings[0][::-1])
    bm_st.faces.new(s_rings[-1])
    for ri in range(len(s_rings) - 1):
        for i in range(n_s):
            inext = (i + 1) % n_s
            bm_st.faces.new([s_rings[ri][i], s_rings[ri][inext], s_rings[ri + 1][inext], s_rings[ri + 1][i]])
    ob_stool = std._mesh_obj("ceramic_drum_stool", bm_st, M["ceramic_glaze"], root, smooth=True)
    std.bevel(ob_stool, 0.008, 2)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building balcony_set (3 variants)...")
    r_bistro = build_compact_bistro_acacia_set(0.0, M)
    r_rattan = build_outdoor_rattan_lounge_pair(2.4, M)
    r_egg    = build_hanging_swing_egg_chair_nook(4.9, M)
    roots = [r_bistro, r_rattan, r_egg]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total balcony_set tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("balcony_set", roots, here=HERE,
                    proof_views=((-35, 16), (0, 10), (145, 16)),
                    res=720, samples=48, extra_dist=1.40)
    elapsed = time.time() - t0
    print(f"FINISHED balcony_set: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
