"""AVITOR Standard Kit: car_sedan (Asset #92).
Modern exterior vehicles - Passenger Sedan Collection (3 Variants).

Variants:
  - executive_luxury_sedan: Full-size premium luxury sedan (~4950 x 1880 x 1460 mm) with long wheelbase,
                            chrome waterfall matrix grille, multi-beam LED matrix headlights, multi-spoke
                            turbine alloy wheels, dual integrated exhaust tips.
  - modern_family_sedan: Contemporary midsize fastback sedan (~4700 x 1820 x 1450 mm) with aerodynamic
                         fastback silhouette, full-width rear LED taillight strip, shark fin antenna,
                         dual-tone machined alloy wheels.
  - midsize_compact_sedan: Classic 3-box notchback sedan (~4500 x 1750 x 1480 mm) with clean trunk
                           proportions, chrome beltline trim, clean headlamp clusters, body-color mirrors
                           with turn signals.

Conventions:
  - Metres, Z up, front faces -Y.
  - Origin: (0, 0, 0) at ground contact level.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=16, bev=0.002, seg=1, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Car Paints
    # 1. Executive Luxury Sedan: Deep Obsidian Sapphire / Midnight Metallic
    m_paint_luxury = std._principled("car_paint_obsidian_sapphire", S("#141E2B"), rough=0.14, metal=0.88, coat=0.95, noise=0.01)
    # 2. Modern Family Fastback Sedan: Liquid Titanium Silver Pearl
    m_paint_family = std._principled("car_paint_titanium_silver",   S("#8C949E"), rough=0.18, metal=0.85, coat=0.90, noise=0.02)
    # 3. Midsize Compact Sedan: Royal Burgundy / Deep Crimson Metallic
    m_paint_compact = std._principled("car_paint_royal_burgundy",   S("#681822"), rough=0.18, metal=0.72, coat=0.88, noise=0.02)
    # Piano Black (Roof, pillars, aero trim)
    m_paint_black = std._principled("car_gloss_black",              S("#0C0D0E"), rough=0.10, coat=1.0, noise=0.01)

    # Plastics & Grille
    m_cladding_matte = std._principled("car_underbody_dark", S("#1F2124"), rough=0.70, noise=0.08, bump=0.05)
    m_grille_mesh    = std._principled("car_grille_dark",    S("#16181A"), rough=0.55, noise=0.06)

    # Metals & Trim
    m_chrome       = std.M("chrome")
    m_silver_satin = std._principled("car_alloy_machined", S("#C0C5CA"), rough=0.22, metal=0.90, noise=0.03)
    m_steel_dark   = std.M("powder_coat_dark")
    m_brake_disc   = std._principled("car_brake_disc",     S("#8C9096"), rough=0.25, metal=0.95, noise=0.04)
    m_caliper_gold = std._principled("car_caliper_bronze", S("#A87E38"), rough=0.28, metal=0.65)
    m_caliper_grey = std._principled("car_caliper_grey",   S("#3A3C3E"), rough=0.35)

    # Glass
    m_glass_tint  = std._principled("car_glass_tinted",    (0.06, 0.08, 0.10), rough=0.02, trans=0.90, ior=1.52, noise=0.0)
    m_glass_pano  = std._principled("car_glass_panoramic", (0.03, 0.04, 0.05), rough=0.02, trans=0.82, ior=1.52, noise=0.0)
    m_glass_clear = std._principled("car_glass_clear",     (0.95, 0.98, 1.0),  rough=0.01, trans=0.98, ior=1.54, noise=0.0)
    m_taillight_lens = std._principled("car_taillight_lens", (0.85, 0.05, 0.05), rough=0.04, trans=0.85, ior=1.52, emis=(0.8, 0.02, 0.02), emis_s=1.2)

    # Lights (Emissive)
    m_led_white     = std._principled("car_led_white",     (1.0, 1.0, 0.98),  rough=0.1, emis=(1.0, 1.0, 0.98),  emis_s=16.0)
    m_led_red       = std._principled("car_led_red",       (1.0, 0.05, 0.05), rough=0.1, emis=(1.0, 0.05, 0.05), emis_s=14.0)
    m_halogen_amber = std._principled("car_halogen_amber", (1.0, 0.55, 0.05), rough=0.1, emis=(1.0, 0.55, 0.05), emis_s=9.0)

    # Running Gear & Interior
    m_rubber_tire   = std._principled("car_tire_rubber",   S("#151617"), rough=0.68, noise=0.05)
    m_interior_dark = std._principled("car_interior_dark", S("#1A1B1D"), rough=0.62)
    m_interior_tan  = std._principled("car_leather_cognac",S("#6E4226"), rough=0.45, noise=0.04)
    m_plate_white   = std._principled("car_license_plate", S("#EEEEEE"), rough=0.30)

    return dict(
        paint_luxury=m_paint_luxury,
        paint_family=m_paint_family,
        paint_compact=m_paint_compact,
        paint_black=m_paint_black,
        cladding=m_cladding_matte,
        grille=m_grille_mesh,
        chrome=m_chrome,
        silver_satin=m_silver_satin,
        steel_dark=m_steel_dark,
        brake_disc=m_brake_disc,
        caliper_gold=m_caliper_gold,
        caliper_grey=m_caliper_grey,
        glass_tint=m_glass_tint,
        glass_pano=m_glass_pano,
        glass_clear=m_glass_clear,
        taillight_lens=m_taillight_lens,
        led_white=m_led_white,
        led_red=m_led_red,
        halogen_amber=m_halogen_amber,
        rubber_tire=m_rubber_tire,
        interior_dark=m_interior_dark,
        interior_tan=m_interior_tan,
        plate_white=m_plate_white,
    )

# ---------------------------------------------------------------- wheel generator
def add_wheel(name, loc, r_outer, width, rim_radius, M, parent, style="turbine"):
    """Assembles a high-fidelity sedan wheel at loc (X, Y, Z)."""
    is_right = loc[0] > 0
    face_dir = 1 if is_right else -1

    # 1. Tire & Tread
    cyl_axis(f"{name}_tire", r_outer, width, loc, mat=M["rubber_tire"], parent=parent, axis="X", verts=20, bev=0.020, seg=2)
    cyl_axis(f"{name}_tread", r_outer * 0.992, width * 0.78, loc, mat=M["rubber_tire"], parent=parent, axis="X", verts=20, bev=0.0)

    # 2. Rim Barrel
    rim_mat = M["chrome"] if style == "turbine" else (M["paint_black"] if style == "dualtone" else M["silver_satin"])
    cyl_axis(f"{name}_rim_barrel", rim_radius, width * 0.96, loc, mat=rim_mat, parent=parent, axis="X", verts=18, bev=0.003, seg=1)

    # 3. Brake Disc & Caliper
    disc_x = loc[0] - face_dir * (width * 0.16)
    cyl_axis(f"{name}_brake_disc", rim_radius * 0.74, 0.018, (disc_x, loc[1], loc[2]), mat=M["brake_disc"], parent=parent, axis="X", verts=16, bev=0.0)
    caliper_mat = M["caliper_gold"] if style == "turbine" else M["caliper_grey"]
    caliper_loc = (disc_x, loc[1] - rim_radius * 0.45, loc[2] + rim_radius * 0.35)
    std.rbox(f"{name}_caliper", (0.045, 0.095, 0.065), caliper_loc, mat=caliper_mat, parent=parent, bev=0.003, seg=1)

    # 4. Wheel Hub & Center Cap
    face_x = loc[0] + face_dir * (width * 0.44)
    cyl_axis(f"{name}_hub", rim_radius * 0.28, 0.022, (face_x, loc[1], loc[2]), mat=M["silver_satin"], parent=parent, axis="X", verts=14, bev=0.002, seg=1)
    cyl_axis(f"{name}_cap", rim_radius * 0.14, 0.006, (face_x + face_dir * 0.012, loc[1], loc[2]), mat=M["chrome"], parent=parent, axis="X", verts=12, bev=0.0)

    # 5 Lug Nuts
    for i in range(5):
        ang = i * (2 * math.pi / 5)
        ly = loc[1] + math.sin(ang) * (rim_radius * 0.20)
        lz = loc[2] + math.cos(ang) * (rim_radius * 0.20)
        cyl_axis(f"{name}_lug_{i}", 0.011, 0.010, (face_x + face_dir * 0.008, ly, lz), mat=M["chrome"], parent=parent, axis="X", verts=8, bev=0.0)

    # Style-specific spokes
    if style == "turbine":
        # 8-spoke luxury multi-spoke turbine alloy wheel
        for i in range(8):
            ang = i * (2 * math.pi / 8)
            sy = loc[1] + math.sin(ang) * (rim_radius * 0.56)
            sz = loc[2] + math.cos(ang) * (rim_radius * 0.56)
            std.rbox(f"{name}_turbine_spoke_{i}", (0.014, 0.024, rim_radius * 0.54), (face_x, sy, sz),
                     mat=M["silver_satin"], parent=parent, rot=(ang + 0.18, 0, 0), bev=0.002, seg=1)
    elif style == "dualtone":
        # Dual-tone machined V-spoke 5x2 alloy wheel
        for i in range(5):
            ang = i * (2 * math.pi / 5)
            sy = loc[1] + math.sin(ang) * (rim_radius * 0.55)
            sz = loc[2] + math.cos(ang) * (rim_radius * 0.55)
            std.rbox(f"{name}_vspoke_{i}a", (0.015, 0.024, rim_radius * 0.52), (face_x + face_dir * 0.003, sy - 0.016, sz),
                     mat=M["silver_satin"], parent=parent, rot=(ang - 0.12, 0, 0), bev=0.002, seg=1)
            std.rbox(f"{name}_vspoke_{i}b", (0.015, 0.024, rim_radius * 0.52), (face_x + face_dir * 0.003, sy + 0.016, sz),
                     mat=M["silver_satin"], parent=parent, rot=(ang + 0.12, 0, 0), bev=0.002, seg=1)
    else:  # Classic 6-spoke compact alloy
        for i in range(6):
            ang = i * (2 * math.pi / 6)
            sy = loc[1] + math.sin(ang) * (rim_radius * 0.55)
            sz = loc[2] + math.cos(ang) * (rim_radius * 0.55)
            std.rbox(f"{name}_classic_spoke_{i}", (0.014, 0.028, rim_radius * 0.52), (face_x, sy, sz),
                     mat=M["silver_satin"], parent=parent, rot=(ang, 0, 0), bev=0.002, seg=1)

# ---------------------------------------------------------------- common car details
def add_license_plates(name, y_front, y_rear, z_front, z_rear, M, parent):
    """Standard front and rear registration plates."""
    # Front Plate
    std.rbox(f"{name}_plate_holder_F", (0.540, 0.020, 0.130), (0, y_front, z_front), mat=M["steel_dark"], parent=parent, bev=0.002)
    std.rbox(f"{name}_plate_white_F",  (0.520, 0.006, 0.110), (0, y_front - 0.008, z_front), mat=M["plate_white"], parent=parent)
    std.rbox(f"{name}_plate_text_F",   (0.360, 0.004, 0.070), (0, y_front - 0.012, z_front), mat=M["steel_dark"], parent=parent)
    std.rbox(f"{name}_plate_band_F",   (0.045, 0.005, 0.106), (-0.230, y_front - 0.009, z_front), mat=std.M("label_blue"), parent=parent)

    # Rear Plate
    std.rbox(f"{name}_plate_holder_R", (0.540, 0.020, 0.130), (0, y_rear, z_rear), mat=M["steel_dark"], parent=parent, bev=0.002)
    std.rbox(f"{name}_plate_white_R",  (0.520, 0.006, 0.110), (0, y_rear + 0.008, z_rear), mat=M["plate_white"], parent=parent)
    std.rbox(f"{name}_plate_text_R",   (0.360, 0.004, 0.070), (0, y_rear + 0.012, z_rear), mat=M["steel_dark"], parent=parent)
    std.rbox(f"{name}_plate_band_R",   (0.045, 0.005, 0.106), (-0.230, y_rear + 0.009, z_rear), mat=std.M("label_blue"), parent=parent)

def add_side_mirrors(name, loc_y, loc_z, width, M, parent, cap_mat, led_mat=None):
    """Aerodynamic side rearview mirrors with mirror glass and turn signal strip."""
    if led_mat is None:
        led_mat = M["led_white"]
    for mx, mdir in ((-width * 0.515, "L"), (width * 0.515, "R")):
        side = 1 if mx > 0 else -1
        std.rbox(f"{name}_mirror_stalk_{mdir}", (0.080, 0.045, 0.035), (mx - side * 0.035, loc_y, loc_z),
                 mat=M["paint_black"], parent=parent, rot=(0, side * math.radians(14), 0), bev=0.003)
        std.rbox(f"{name}_mirror_housing_{mdir}", (0.195, 0.115, 0.115), (mx, loc_y, loc_z + 0.020),
                 mat=cap_mat, parent=parent, rot=(0, side * math.radians(7), side * math.radians(-5)), bev=0.016, seg=3)
        std.rbox(f"{name}_mirror_glass_{mdir}", (0.165, 0.006, 0.092), (mx, loc_y + 0.054, loc_z + 0.020),
                 mat=M["chrome"], parent=parent, bev=0.002)
        std.rbox(f"{name}_mirror_led_{mdir}", (0.130, 0.006, 0.014), (mx, loc_y - 0.055, loc_z + 0.020),
                 mat=led_mat, parent=parent)

def add_interior_silhouette(name, center_y, center_z, width, length, M, parent, seat_mat=None):
    """Subtle interior cabin elements visible through tinted sedan glazing."""
    if seat_mat is None:
        seat_mat = M["interior_dark"]
    std.rbox(f"{name}_interior_tub", (width * 0.82, length * 0.58, 0.340), (0, center_y, center_z - 0.140),
             mat=M["interior_dark"], parent=parent, bev=0.020)
    std.rbox(f"{name}_dash_cowl", (width * 0.78, 0.480, 0.220), (0, center_y - length * 0.24, center_z + 0.110),
             mat=M["interior_dark"], parent=parent, bev=0.015)
    std.rbox(f"{name}_center_screen", (0.280, 0.020, 0.120), (0, center_y - length * 0.20, center_z + 0.240),
             mat=M["paint_black"], parent=parent, rot=(math.radians(-18), 0, 0), bev=0.002)
    cyl_axis(f"{name}_steering_rim", 0.170, 0.022, (-width * 0.24, center_y - length * 0.17, center_z + 0.230),
             mat=M["interior_dark"], parent=parent, rot=(math.radians(-24), 0, 0), verts=20, bev=0.003)
    # Front Seats
    for sx, sdir in ((-width * 0.24, "L"), (width * 0.24, "R")):
        std.rbox(f"{name}_seat_base_{sdir}", (0.480, 0.520, 0.160), (sx, center_y - 0.060, center_z + 0.020),
                 mat=seat_mat, parent=parent, bev=0.015)
        std.rbox(f"{name}_seat_back_{sdir}", (0.460, 0.140, 0.540), (sx, center_y + 0.200, center_z + 0.310),
                 mat=seat_mat, parent=parent, rot=(math.radians(12), 0, 0), bev=0.018)
        std.rbox(f"{name}_headrest_{sdir}", (0.220, 0.100, 0.160), (sx, center_y + 0.270, center_z + 0.620),
                 mat=seat_mat, parent=parent, bev=0.012)
    # Rear Lounge Bench
    std.rbox(f"{name}_rear_bench_base", (width * 0.76, 0.500, 0.160), (0, center_y + length * 0.20, center_z + 0.030),
             mat=seat_mat, parent=parent, bev=0.015)
    std.rbox(f"{name}_rear_bench_back", (width * 0.74, 0.140, 0.500), (0, center_y + length * 0.34, center_z + 0.310),
             mat=seat_mat, parent=parent, rot=(math.radians(12), 0, 0), bev=0.018)

def add_wipers(name, cowl_y, cowl_z, width, M, parent):
    """Dual articulated windshield wiper arms resting on the lower cowl."""
    for wx, wdir in ((-width * 0.22, "L"), (width * 0.10, "R")):
        cyl_axis(f"{name}_wiper_pivot_{wdir}", 0.016, 0.025, (wx, cowl_y, cowl_z), mat=M["paint_black"], parent=parent, axis="Z", verts=12)
        std.rbox(f"{name}_wiper_arm_{wdir}", (0.012, 0.400, 0.014), (wx + 0.150, cowl_y - 0.120, cowl_z + 0.018),
                 mat=M["steel_dark"], parent=parent, rot=(math.radians(-26), 0, math.radians(65)), bev=0.002)
        std.rbox(f"{name}_wiper_blade_{wdir}", (0.008, 0.480, 0.018), (wx + 0.170, cowl_y - 0.150, cowl_z + 0.024),
                 mat=M["rubber_tire"], parent=parent, rot=(math.radians(-26), 0, math.radians(65)), bev=0.001)

# ---------------------------------------------------------------- Variant 1: Executive Luxury Sedan
def build_executive_luxury_sedan(x_off, M):
    """Full-size premium luxury sedan (~4950 x 1880 x 1460 mm) with long wheelbase, chrome waterfall matrix grille,
       multi-beam LED matrix headlights, multi-spoke turbine alloy wheels, dual integrated exhaust tips."""
    root = std.root("car_sedan__executive_luxury_sedan", loc=(x_off, 0, 0))

    length  = 4.950  # -2.475 to +2.475 m
    width   = 1.880  # -0.940 to +0.940 m
    height  = 1.460
    wb      = 2.980  # front axle Y = -1.490, rear axle Y = +1.490
    r_wheel = 0.350
    w_wheel = 0.245
    track_w = 1.630

    # 1. 4x Multi-Spoke Turbine Alloy Wheels (19-inch luxury wheels)
    for wy, wdir_y in ((-1.490, "F"), (1.490, "R")):
        add_wheel(f"lux_wheel_{wdir_y}L", (-track_w * 0.5, wy, r_wheel), r_wheel, w_wheel, 0.245, M, root, style="turbine")
        add_wheel(f"lux_wheel_{wdir_y}R", ( track_w * 0.5, wy, r_wheel), r_wheel, w_wheel, 0.245, M, root, style="turbine")

    # 2. Chassis Belly Pan & Wheel Wells
    std.rbox("lux_floor_pan", (width * 0.88, length * 0.88, 0.140), (0, 0.000, 0.180),
             mat=M["steel_dark"], parent=root, bev=0.015)
    for wy, wdir_y in ((-1.490, "F"), (1.490, "R")):
        for wx, wdir_x in ((-track_w * 0.5, "L"), (track_w * 0.5, "R")):
            std.rbox(f"lux_wheel_well_{wdir_y}{wdir_x}", (0.260, 0.780, 0.400), (wx * 0.96, wy, r_wheel + 0.050),
                     mat=M["cladding"], parent=root, bev=0.020)

    # 3. Lower Body Shell, Long-Wheelbase Flanks & Chrome Rocker Trim
    std.rbox("lux_rocker_center", (width * 0.96, 2.300, 0.220), (0, 0.000, 0.270),
             mat=M["paint_luxury"], parent=root, bev=0.025, seg=3)
    # Full-length lower chrome rocker blade strip
    for sx, sdir in ((-width * 0.495, "L"), (width * 0.495, "R")):
        std.rbox(f"lux_chrome_rocker_{sdir}", (0.018, 2.250, 0.024), (sx, 0.000, 0.200),
                 mat=M["chrome"], parent=root, bev=0.003)

    # Main Sculpted Sedan Beltline & Shoulder Flanks
    std.rbox("lux_body_flanks", (width * 0.98, 3.600, 0.440), (0, 0.050, 0.580),
             mat=M["paint_luxury"], parent=root, bev=0.045, seg=3)

    # Chrome-Capped Luxury Door Handles (4 doors) & Front Fender Chrome Vent Gill
    for hx, hdir in ((-width * 0.502, "L"), (width * 0.502, "R")):
        std.rbox(f"lux_handle_F_{hdir}", (0.020, 0.180, 0.032), (hx, -0.320, 0.760), mat=M["chrome"], parent=root, bev=0.004)
        std.rbox(f"lux_handle_R_{hdir}", (0.020, 0.180, 0.032), (hx,  0.650, 0.780), mat=M["chrome"], parent=root, bev=0.004)
        std.rbox(f"lux_fender_gill_{hdir}", (0.015, 0.220, 0.045), (hx * 0.99, -1.020, 0.680), mat=M["chrome"], parent=root, bev=0.002)

    # Long Prestigious Front Hood / Bonnet (Y = -2.350 to -0.820 m)
    std.rbox("lux_long_hood", (width * 0.89, 1.520, 0.180), (0, -1.560, 0.810),
             mat=M["paint_luxury"], parent=root, rot=(math.radians(5), 0, 0), bev=0.035, seg=3)
    # Subtle Hood Ornament Crest / Finial Line
    std.rbox("lux_hood_center_spine", (0.024, 1.300, 0.012), (0, -1.560, 0.900),
             mat=M["chrome"], parent=root, rot=(math.radians(5), 0, 0), bev=0.002)

    # 4. Front Fascia, Chrome Waterfall Matrix Grille & Multi-Beam LED Matrix Headlights
    std.rbox("lux_front_bumper", (width * 0.95, 0.440, 0.440), (0, -2.255, 0.460),
             mat=M["paint_luxury"], parent=root, bev=0.050, seg=3)
    # Chrome Waterfall Matrix Grille Surround
    std.rbox("lux_grille_chrome_frame", (width * 0.58, 0.045, 0.300), (0, -2.445, 0.600),
             mat=M["chrome"], parent=root, bev=0.015, seg=3)
    std.rbox("lux_grille_dark_backing", (width * 0.54, 0.035, 0.265), (0, -2.452, 0.600),
             mat=M["grille"], parent=root, bev=0.010)
    # 11 Vertical Chrome Waterfall Matrix Bars
    for gi in range(11):
        gx = -0.450 + gi * 0.090
        std.rbox(f"lux_waterfall_slat_{gi}", (0.012, 0.018, 0.255), (gx, -2.466, 0.600),
                 mat=M["chrome"], parent=root, bev=0.002)
    # Lower Front Bumper Chrome Wing Air Intakes & Radar Sensor Module
    std.rbox("lux_lower_intake_grille", (width * 0.78, 0.035, 0.110), (0, -2.440, 0.280),
             mat=M["grille"], parent=root, bev=0.008)
    std.rbox("lux_adas_radar_plate", (0.200, 0.015, 0.095), (0, -2.455, 0.280),
             mat=M["paint_black"], parent=root, bev=0.002)
    std.rbox("lux_front_chrome_splitter", (width * 0.86, 0.060, 0.022), (0, -2.445, 0.215),
             mat=M["chrome"], parent=root, bev=0.004)

    # Multi-Beam LED Matrix Headlights (Left & Right, 3 crystalline projector cubes per side + DRL hockey-stick bar)
    for lx, ldir in ((-width * 0.38, "L"), (width * 0.38, "R")):
        side = 1 if lx > 0 else -1
        std.rbox(f"lux_headlight_housing_{ldir}", (0.290, 0.110, 0.105), (lx, -2.370, 0.680),
                 mat=M["steel_dark"], parent=root, rot=(0, 0, side * math.radians(-12)), bev=0.008)
        # 3 Multi-Beam Matrix LED Crystal Projectors
        for bi, bx_off in enumerate((-0.080, 0.000, 0.080)):
            std.rbox(f"lux_matrix_beam_{ldir}_{bi}", (0.048, 0.030, 0.042),
                     (lx + bx_off, -2.415 - abs(bx_off) * 0.12, 0.675),
                     mat=M["led_white"], parent=root, bev=0.003)
        # Upper DRL Light Signature Strip
        std.rbox(f"lux_drl_eyebrow_{ldir}", (0.270, 0.015, 0.016), (lx, -2.420, 0.722),
                 mat=M["led_white"], parent=root, rot=(0, 0, side * math.radians(-12)))
        # Clear Polycarbonate Outer Lens
        std.rbox(f"lux_headlight_lens_{ldir}", (0.300, 0.012, 0.110), (lx, -2.425, 0.680),
                 mat=M["glass_clear"], parent=root, rot=(0, 0, side * math.radians(-12)), bev=0.004)

    # 5. Executive Greenhouse, Panoramic Roof & Chrome Window Surround
    for px, pdir in ((-width * 0.40, "L"), (width * 0.40, "R")):
        side = 1 if px > 0 else -1
        std.rbox(f"lux_a_pillar_{pdir}", (0.065, 0.920, 0.055), (px, -0.580, 1.160),
                 mat=M["paint_luxury"], parent=root, rot=(math.radians(34), side * math.radians(-8), 0), bev=0.008)
        std.rbox(f"lux_b_pillar_{pdir}", (0.055, 0.140, 0.440), (px, 0.180, 1.180), mat=M["paint_black"], parent=root, bev=0.005)
        std.rbox(f"lux_c_pillar_{pdir}", (0.075, 0.680, 0.420), (px, 1.250, 1.160),
                 mat=M["paint_luxury"], parent=root, rot=(math.radians(-30), side * math.radians(-6), 0), bev=0.012)

    # Front & Rear Windshields
    std.rbox("lux_windshield_front", (width * 0.75, 0.940, 0.012), (0, -0.580, 1.180),
             mat=M["glass_tint"], parent=root, rot=(math.radians(34), 0, 0), bev=0.004)
    std.rbox("lux_backlight_rear", (width * 0.72, 0.820, 0.012), (0, 1.380, 1.180),
             mat=M["glass_tint"], parent=root, rot=(math.radians(-30), 0, 0), bev=0.004)

    # Panoramic Tinted Glass Roof & Roof Cant Rails
    std.rbox("lux_panoramic_roof", (width * 0.70, 1.650, 0.025), (0, 0.380, 1.445),
             mat=M["glass_pano"], parent=root, bev=0.008)
    for rx, rdir in ((-width * 0.38, "L"), (width * 0.38, "R")):
        std.rbox(f"lux_roof_rail_{rdir}", (0.068, 1.720, 0.042), (rx, 0.380, 1.438),
                 mat=M["paint_luxury"], parent=root, bev=0.008)

    # Side Acoustic Laminated Tinted Glass & Full Chrome Daylight Opening (DLO) Surround
    for wx, wdir in ((-width * 0.435, "L"), (width * 0.435, "R")):
        side = 1 if wx > 0 else -1
        std.rbox(f"lux_side_glass_F_{wdir}", (0.008, 0.820, 0.350), (wx, -0.220, 1.170),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(7), 0), bev=0.003)
        std.rbox(f"lux_side_glass_R_{wdir}", (0.008, 0.960, 0.350), (wx,  0.680, 1.170),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(7), 0), bev=0.003)
        # Chrome Beltline & Upper Window Arch Moulding
        std.rbox(f"lux_dlo_chrome_lower_{wdir}", (0.016, 1.920, 0.018), (wx + side * 0.025, 0.250, 0.985),
                 mat=M["chrome"], parent=root, bev=0.003)
        std.rbox(f"lux_dlo_chrome_upper_{wdir}", (0.016, 1.750, 0.016), (wx - side * 0.020, 0.320, 1.395),
                 mat=M["chrome"], parent=root, bev=0.003)

    # 6. Rear Trunk Decklid, Taillights, Chrome Garnish & Dual Integrated Exhaust Tips
    std.rbox("lux_trunk_decklid", (width * 0.86, 0.780, 0.180), (0, 2.020, 0.870),
             mat=M["paint_luxury"], parent=root, rot=(math.radians(-3), 0, 0), bev=0.035, seg=3)
    std.rbox("lux_trunk_vertical_face", (width * 0.86, 0.240, 0.360), (0, 2.340, 0.760),
             mat=M["paint_luxury"], parent=root, bev=0.030, seg=3)
    # Horizontal Chrome Trunk Garnish Bar connecting Taillights
    std.rbox("lux_trunk_chrome_bar", (width * 0.76, 0.018, 0.024), (0, 2.462, 0.830),
             mat=M["chrome"], parent=root, bev=0.003)

    # Wide Split LED Taillight Clusters
    for tx, tdir in ((-width * 0.36, "L"), (width * 0.36, "R")):
        std.rbox(f"lux_taillight_cluster_{tdir}", (0.320, 0.045, 0.105), (tx, 2.445, 0.810),
                 mat=M["taillight_lens"], parent=root, bev=0.006)
        std.rbox(f"lux_taillight_led_strip_{tdir}", (0.280, 0.008, 0.024), (tx, 2.468, 0.805),
                 mat=M["led_red"], parent=root)

    # Rear Bumper & Dual Integrated Trapezoidal Chrome Exhaust Tips
    std.rbox("lux_rear_bumper", (width * 0.94, 0.420, 0.440), (0, 2.265, 0.460),
             mat=M["paint_luxury"], parent=root, bev=0.045, seg=3)
    std.rbox("lux_rear_valance", (width * 0.84, 0.220, 0.160), (0, 2.365, 0.260),
             mat=M["paint_black"], parent=root, bev=0.015)
    std.rbox("lux_rear_chrome_diffuser_trim", (width * 0.82, 0.025, 0.020), (0, 2.470, 0.320),
             mat=M["chrome"], parent=root, bev=0.003)
    # Dual Integrated Trapezoidal Chrome Exhaust Tips (Left & Right)
    for ex, edir in ((-width * 0.33, "L"), (width * 0.33, "R")):
        std.rbox(f"lux_exhaust_tip_outer_{edir}", (0.190, 0.060, 0.070), (ex, 2.455, 0.255),
                 mat=M["chrome"], parent=root, bev=0.008, seg=3)
        std.rbox(f"lux_exhaust_tip_inner_{edir}", (0.160, 0.030, 0.045), (ex, 2.472, 0.255),
                 mat=M["steel_dark"], parent=root, bev=0.004)

    # 7. Plates, Mirrors, Cognac Leather Interior & Wipers
    add_license_plates("lux_sedan", -2.465, 2.465, 0.410, 0.690, M, root)
    add_side_mirrors("lux_sedan", -0.520, 0.980, width, M, root, cap_mat=M["paint_luxury"])
    add_interior_silhouette("lux_sedan", 0.220, 0.680, width, length, M, root, seat_mat=M["interior_tan"])
    add_wipers("lux_sedan", -0.960, 0.920, width, M, root)

    return root

# ---------------------------------------------------------------- Variant 2: Modern Family Sedan (Fastback)
def build_modern_family_sedan(x_off, M):
    """Contemporary midsize fastback sedan (~4700 x 1820 x 1450 mm) with aerodynamic fastback silhouette,
       full-width rear LED taillight strip, shark fin antenna, dual-tone machined alloy wheels."""
    root = std.root("car_sedan__modern_family_sedan", loc=(x_off, 0, 0))

    length  = 4.700  # -2.350 to +2.350 m
    width   = 1.820  # -0.910 to +0.910 m
    height  = 1.450
    wb      = 2.820  # front axle Y = -1.410, rear axle Y = +1.410
    r_wheel = 0.335
    w_wheel = 0.225
    track_w = 1.580

    # 1. 4x Dual-Tone Machined Alloy Wheels (18-inch sporty V-spoke wheels)
    for wy, wdir_y in ((-1.410, "F"), (1.410, "R")):
        add_wheel(f"fam_wheel_{wdir_y}L", (-track_w * 0.5, wy, r_wheel), r_wheel, w_wheel, 0.230, M, root, style="dualtone")
        add_wheel(f"fam_wheel_{wdir_y}R", ( track_w * 0.5, wy, r_wheel), r_wheel, w_wheel, 0.230, M, root, style="dualtone")

    # 2. Chassis Belly Pan & Wheel Wells
    std.rbox("fam_floor_pan", (width * 0.88, length * 0.88, 0.140), (0, 0.000, 0.175),
             mat=M["steel_dark"], parent=root, bev=0.015)
    for wy, wdir_y in ((-1.410, "F"), (1.410, "R")):
        for wx, wdir_x in ((-track_w * 0.5, "L"), (track_w * 0.5, "R")):
            std.rbox(f"fam_wheel_well_{wdir_y}{wdir_x}", (0.240, 0.740, 0.380), (wx * 0.96, wy, r_wheel + 0.050),
                     mat=M["cladding"], parent=root, bev=0.020)

    # 3. Lower Body Shell & Sculpted Fastback Flanks (Liquid Titanium Silver Paint)
    std.rbox("fam_rocker_center", (width * 0.96, 2.150, 0.210), (0, 0.000, 0.265),
             mat=M["paint_family"], parent=root, bev=0.025, seg=3)
    for sx, sdir in ((-width * 0.495, "L"), (width * 0.495, "R")):
        std.rbox(f"fam_black_skirt_{sdir}", (0.025, 2.100, 0.035), (sx, 0.000, 0.185),
                 mat=M["paint_black"], parent=root, bev=0.004)

    std.rbox("fam_body_flanks", (width * 0.98, 3.400, 0.430), (0, 0.050, 0.570),
             mat=M["paint_family"], parent=root, bev=0.042, seg=3)

    # Body-Color Door Handles
    for hx, hdir in ((-width * 0.502, "L"), (width * 0.502, "R")):
        std.rbox(f"fam_handle_F_{hdir}", (0.022, 0.170, 0.034), (hx, -0.280, 0.750), mat=M["paint_family"], parent=root, bev=0.004)
        std.rbox(f"fam_handle_R_{hdir}", (0.022, 0.170, 0.034), (hx,  0.620, 0.770), mat=M["paint_family"], parent=root, bev=0.004)

    # Aerodynamic Front Hood
    std.rbox("fam_hood", (width * 0.88, 1.380, 0.170), (0, -1.480, 0.790),
             mat=M["paint_family"], parent=root, rot=(math.radians(6.5), 0, 0), bev=0.035, seg=3)

    # 4. Front Fascia, Parametric Sport Grille & Angular LED Headlights
    std.rbox("fam_front_bumper", (width * 0.94, 0.420, 0.420), (0, -2.140, 0.450),
             mat=M["paint_family"], parent=root, bev=0.045, seg=3)
    # Wide Parametric Gloss-Black Grille & Lower Air Dam
    std.rbox("fam_parametric_grille", (width * 0.66, 0.035, 0.230), (0, -2.325, 0.550),
             mat=M["paint_black"], parent=root, bev=0.012)
    std.rbox("fam_lower_airdam", (width * 0.76, 0.035, 0.110), (0, -2.320, 0.270),
             mat=M["grille"], parent=root, bev=0.008)
    # Side Air Curtain Intakes
    for ax, adir in ((-width * 0.41, "L"), (width * 0.41, "R")):
        std.rbox(f"fam_air_curtain_{adir}", (0.085, 0.040, 0.180), (ax, -2.290, 0.420),
                 mat=M["paint_black"], parent=root, bev=0.005)

    # Sharp Boomerang LED Headlights & Horizontal Light Strip
    std.rbox("fam_front_led_accent", (width * 0.50, 0.014, 0.016), (0, -2.338, 0.675),
             mat=M["led_white"], parent=root)
    for lx, ldir in ((-width * 0.37, "L"), (width * 0.37, "R")):
        side = 1 if lx > 0 else -1
        std.rbox(f"fam_headlight_pod_{ldir}", (0.270, 0.095, 0.085), (lx, -2.275, 0.665),
                 mat=M["paint_black"], parent=root, rot=(0, 0, side * math.radians(-14)), bev=0.006)
        cyl_axis(f"fam_led_projector_{ldir}", 0.026, 0.025, (lx, -2.310, 0.665),
                 mat=M["led_white"], parent=root, axis="Y", verts=16)
        std.rbox(f"fam_headlight_lens_{ldir}", (0.280, 0.010, 0.090), (lx, -2.320, 0.665),
                 mat=M["glass_clear"], parent=root, rot=(0, 0, side * math.radians(-14)), bev=0.003)

    # 5. Sweeping Fastback Greenhouse, Shark Fin Antenna & Long Sloping Rear Glass
    for px, pdir in ((-width * 0.40, "L"), (width * 0.40, "R")):
        side = 1 if px > 0 else -1
        std.rbox(f"fam_a_pillar_{pdir}", (0.062, 0.900, 0.052), (px, -0.540, 1.150),
                 mat=M["paint_family"], parent=root, rot=(math.radians(35), side * math.radians(-8), 0), bev=0.008)
        std.rbox(f"fam_b_pillar_{pdir}", (0.050, 0.130, 0.430), (px, 0.160, 1.170), mat=M["paint_black"], parent=root, bev=0.005)
        # Fastback sweeping C-pillar reaching almost to tail edge!
        std.rbox(f"fam_fastback_c_pillar_{pdir}", (0.068, 1.050, 0.380), (px, 1.380, 1.140),
                 mat=M["paint_family"], parent=root, rot=(math.radians(-21), side * math.radians(-6), 0), bev=0.012)

    # Front Windshield
    std.rbox("fam_windshield", (width * 0.74, 0.920, 0.012), (0, -0.540, 1.170),
             mat=M["glass_tint"], parent=root, rot=(math.radians(35), 0, 0), bev=0.004)
    # Fastback Roof Arch
    std.rbox("fam_roof_panel", (width * 0.70, 1.480, 0.032), (0, 0.280, 1.434),
             mat=M["paint_family"], parent=root, rot=(math.radians(-1.5), 0, 0), bev=0.014, seg=3)

    # Aerodynamic Shark Fin Roof Antenna (at rear of roof Z = 1.430 to 1.495 m)
    std.rbox("fam_shark_fin_base", (0.055, 0.165, 0.025), (0, 0.880, 1.435),
             mat=M["paint_black"], parent=root, bev=0.006)
    std.rbox("fam_shark_fin_blade", (0.024, 0.140, 0.065), (0, 0.895, 1.460),
             mat=M["paint_black"], parent=root, rot=(math.radians(-18), 0, 0), bev=0.005)

    # Long Sweeping Fastback Rear Window (21° shallow coupe slope into short deck)
    std.rbox("fam_fastback_rear_glass", (width * 0.71, 1.080, 0.012), (0, 1.420, 1.190),
             mat=M["glass_tint"], parent=root, rot=(math.radians(-21), 0, 0), bev=0.004)

    # Side Windows (6-light fastback window profile)
    for wx, wdir in ((-width * 0.435, "L"), (width * 0.435, "R")):
        side = 1 if wx > 0 else -1
        std.rbox(f"fam_side_glass_F_{wdir}", (0.008, 0.780, 0.340), (wx, -0.200, 1.160),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(7), 0), bev=0.003)
        std.rbox(f"fam_side_glass_R_{wdir}", (0.008, 0.920, 0.330), (wx,  0.660, 1.155),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(7), 0), bev=0.003)

    # 6. Short Fastback Decklid with Ducktail Lip & Full-Width Rear LED Taillight Strip
    std.rbox("fam_fastback_decklid", (width * 0.85, 0.520, 0.180), (0, 2.040, 0.880),
             mat=M["paint_family"], parent=root, rot=(math.radians(-6), 0, 0), bev=0.030, seg=3)
    # Integrated Gloss-Black Aerodynamic Ducktail Spoiler Lip
    std.rbox("fam_ducktail_spoiler", (width * 0.82, 0.095, 0.028), (0, 2.295, 0.955),
             mat=M["paint_black"], parent=root, rot=(math.radians(12), 0, 0), bev=0.005)
    std.rbox("fam_tail_vertical_panel", (width * 0.86, 0.220, 0.360), (0, 2.230, 0.760),
             mat=M["paint_family"], parent=root, bev=0.028, seg=3)

    # Full-Width Rear LED Taillight Strip & Outer Blade Clusters
    std.rbox("fam_fullwidth_led_strip", (width * 0.82, 0.022, 0.036), (0, 2.338, 0.835),
             mat=M["led_red"], parent=root, bev=0.003)
    for tx, tdir in ((-width * 0.36, "L"), (width * 0.36, "R")):
        std.rbox(f"fam_taillight_blade_{tdir}", (0.260, 0.045, 0.095), (tx, 2.322, 0.825),
                 mat=M["taillight_lens"], parent=root, bev=0.006)

    # Rear Bumper & Sport Diffuser Valance
    std.rbox("fam_rear_bumper", (width * 0.94, 0.400, 0.430), (0, 2.150, 0.450),
             mat=M["paint_family"], parent=root, bev=0.045, seg=3)
    std.rbox("fam_rear_diffuser", (width * 0.82, 0.240, 0.160), (0, 2.230, 0.250),
             mat=M["paint_black"], parent=root, bev=0.015)
    for fx in (-0.260, -0.085, 0.085, 0.260):
        std.rbox(f"fam_diffuser_fin_{fx:.2f}", (0.016, 0.180, 0.060), (fx, 2.310, 0.220),
                 mat=M["paint_black"], parent=root, bev=0.002)

    # 7. Plates, Mirrors, Interior & Wipers
    add_license_plates("fam_sedan", -2.340, 2.340, 0.390, 0.660, M, root)
    add_side_mirrors("fam_sedan", -0.480, 0.970, width, M, root, cap_mat=M["paint_black"])
    add_interior_silhouette("fam_sedan", 0.200, 0.660, width, length, M, root)
    add_wipers("fam_sedan", -0.920, 0.900, width, M, root)

    return root

# ---------------------------------------------------------------- Variant 3: Midsize Compact Sedan (3-Box Notchback)
def build_midsize_compact_sedan(x_off, M):
    """Classic 3-box notchback sedan (~4500 x 1750 x 1480 mm) with clean trunk proportions,
       chrome beltline trim, clean headlamp clusters, body-color mirrors with turn signals."""
    root = std.root("car_sedan__midsize_compact_sedan", loc=(x_off, 0, 0))

    length  = 4.500  # -2.250 to +2.250 m
    width   = 1.750  # -0.875 to +0.875 m
    height  = 1.480
    wb      = 2.680  # front axle Y = -1.340, rear axle Y = +1.340
    r_wheel = 0.315
    w_wheel = 0.205
    track_w = 1.520

    # 1. 4x Classic 7-Spoke Silver Alloy Wheels (16-inch passenger sedan wheels)
    for wy, wdir_y in ((-1.340, "F"), (1.340, "R")):
        add_wheel(f"cmp_wheel_{wdir_y}L", (-track_w * 0.5, wy, r_wheel), r_wheel, w_wheel, 0.205, M, root, style="classic")
        add_wheel(f"cmp_wheel_{wdir_y}R", ( track_w * 0.5, wy, r_wheel), r_wheel, w_wheel, 0.205, M, root, style="classic")

    # 2. Chassis Belly Pan & Wheel Wells
    std.rbox("cmp_floor_pan", (width * 0.88, length * 0.86, 0.140), (0, 0.000, 0.175),
             mat=M["steel_dark"], parent=root, bev=0.015)
    for wy, wdir_y in ((-1.340, "F"), (1.340, "R")):
        for wx, wdir_x in ((-track_w * 0.5, "L"), (track_w * 0.5, "R")):
            std.rbox(f"cmp_wheel_well_{wdir_y}{wdir_x}", (0.230, 0.700, 0.360), (wx * 0.95, wy, r_wheel + 0.050),
                     mat=M["cladding"], parent=root, bev=0.020)

    # 3. 3-Box Body Shell & Clean Beltline (Royal Burgundy Metallic Paint)
    std.rbox("cmp_rocker_center", (width * 0.96, 2.020, 0.210), (0, 0.000, 0.265),
             mat=M["paint_compact"], parent=root, bev=0.025, seg=3)
    std.rbox("cmp_body_flanks", (width * 0.98, 3.200, 0.440), (0, 0.020, 0.580),
             mat=M["paint_compact"], parent=root, bev=0.040, seg=3)

    # Body-Color Contoured Pull Door Handles
    for hx, hdir in ((-width * 0.502, "L"), (width * 0.502, "R")):
        std.rbox(f"cmp_handle_F_{hdir}", (0.022, 0.160, 0.034), (hx, -0.260, 0.760), mat=M["paint_compact"], parent=root, bev=0.004)
        std.rbox(f"cmp_handle_R_{hdir}", (0.022, 0.160, 0.034), (hx,  0.580, 0.780), mat=M["paint_compact"], parent=root, bev=0.004)

    # Box 1: Clean Front Hood & Horizontal-Slat Radiator Grille
    std.rbox("cmp_hood", (width * 0.88, 1.240, 0.175), (0, -1.420, 0.810),
             mat=M["paint_compact"], parent=root, rot=(math.radians(7), 0, 0), bev=0.035, seg=3)
    std.rbox("cmp_front_bumper", (width * 0.94, 0.400, 0.420), (0, -2.040, 0.455),
             mat=M["paint_compact"], parent=root, bev=0.045, seg=3)
    # Clean Horizontal-Slat Chrome-Surround Grille
    std.rbox("cmp_grille_surround", (width * 0.56, 0.035, 0.220), (0, -2.225, 0.585),
             mat=M["chrome"], parent=root, bev=0.012)
    std.rbox("cmp_grille_insert", (width * 0.52, 0.030, 0.190), (0, -2.230, 0.585),
             mat=M["grille"], parent=root, bev=0.008)
    for si in range(3):
        sz = 0.535 + si * 0.050
        std.rbox(f"cmp_grille_chrome_slat_{si}", (width * 0.50, 0.015, 0.014), (0, -2.240, sz),
                 mat=M["chrome"], parent=root, bev=0.002)
    cyl_axis("cmp_front_emblem", 0.038, 0.012, (0, -2.245, 0.585), mat=M["chrome"], parent=root, axis="Y", verts=16)

    # Lower Bumper Air Dam & Round Fog Lamps
    std.rbox("cmp_lower_airdam", (width * 0.54, 0.030, 0.095), (0, -2.215, 0.280), mat=M["grille"], parent=root, bev=0.006)
    for fx, fdir in ((-width * 0.36, "L"), (width * 0.36, "R")):
        std.rbox(f"cmp_fog_housing_{fdir}", (0.120, 0.025, 0.085), (fx, -2.195, 0.290), mat=M["cladding"], parent=root, bev=0.004)
        cyl_axis(f"cmp_fog_lamp_{fdir}", 0.028, 0.014, (fx, -2.205, 0.290), mat=M["led_white"], parent=root, axis="Y", verts=14)

    # Clean Multi-Reflector Headlamp Clusters
    for lx, ldir in ((-width * 0.37, "L"), (width * 0.37, "R")):
        side = 1 if lx > 0 else -1
        std.rbox(f"cmp_headlamp_housing_{ldir}", (0.250, 0.095, 0.095), (lx, -2.165, 0.670),
                 mat=M["chrome"], parent=root, rot=(0, 0, side * math.radians(-13)), bev=0.006)
        cyl_axis(f"cmp_main_beam_{ldir}", 0.032, 0.025, (lx - side * 0.030, -2.195, 0.670),
                 mat=M["led_white"], parent=root, axis="Y", verts=16)
        std.rbox(f"cmp_turn_indicator_{ldir}", (0.055, 0.020, 0.065), (lx + side * 0.085, -2.165, 0.670),
                 mat=M["halogen_amber"], parent=root, bev=0.002)
        std.rbox(f"cmp_headlamp_lens_{ldir}", (0.265, 0.010, 0.100), (lx, -2.205, 0.670),
                 mat=M["glass_clear"], parent=root, rot=(0, 0, side * math.radians(-13)), bev=0.004)

    # 4. Box 2: Upright 3-Box Cabin Greenhouse & Chrome Beltline Trim
    for px, pdir in ((-width * 0.395, "L"), (width * 0.395, "R")):
        side = 1 if px > 0 else -1
        std.rbox(f"cmp_a_pillar_{pdir}", (0.060, 0.860, 0.052), (px, -0.520, 1.175),
                 mat=M["paint_compact"], parent=root, rot=(math.radians(36), side * math.radians(-8), 0), bev=0.008)
        std.rbox(f"cmp_b_pillar_{pdir}", (0.050, 0.125, 0.450), (px, 0.120, 1.195), mat=M["paint_black"], parent=root, bev=0.005)
        # Distinct 3-box Notchback C-pillar angle (38° steeper angle leaving a clear horizontal trunk deck!)
        std.rbox(f"cmp_c_pillar_{pdir}", (0.068, 0.580, 0.430), (px, 1.020, 1.185),
                 mat=M["paint_compact"], parent=root, rot=(math.radians(-38), side * math.radians(-6), 0), bev=0.010)

    # Front Windshield & Upright Notchback Rear Window
    std.rbox("cmp_windshield", (width * 0.74, 0.880, 0.012), (0, -0.520, 1.195),
             mat=M["glass_tint"], parent=root, rot=(math.radians(36), 0, 0), bev=0.004)
    std.rbox("cmp_rear_window", (width * 0.71, 0.680, 0.012), (0, 1.080, 1.200),
             mat=M["glass_tint"], parent=root, rot=(math.radians(-38), 0, 0), bev=0.004)

    # Body-Color Stamped Steel Roof (Z = 1.465 m)
    std.rbox("cmp_steel_roof", (width * 0.70, 1.380, 0.034), (0, 0.220, 1.463),
             mat=M["paint_compact"], parent=root, bev=0.014, seg=3)

    # Side Door Windows & Signature Chrome Beltline Trim Strip
    for wx, wdir in ((-width * 0.435, "L"), (width * 0.435, "R")):
        side = 1 if wx > 0 else -1
        std.rbox(f"cmp_side_glass_F_{wdir}", (0.008, 0.740, 0.360), (wx, -0.220, 1.185),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(6.5), 0), bev=0.003)
        std.rbox(f"cmp_side_glass_R_{wdir}", (0.008, 0.780, 0.355), (wx,  0.540, 1.185),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(6.5), 0), bev=0.003)
        # Signature Chrome Beltline Moulding along base of side windows
        std.rbox(f"cmp_chrome_beltline_{wdir}", (0.018, 1.720, 0.022), (wx + side * 0.025, 0.160, 0.995),
                 mat=M["chrome"], parent=root, bev=0.003)

    # 5. Box 3: Clean Horizontal Notchback Trunk Deck & Split Rear Combination Lamps
    std.rbox("cmp_notchback_trunk_lid", (width * 0.85, 0.820, 0.190), (0, 1.780, 0.895),
             mat=M["paint_compact"], parent=root, rot=(math.radians(-2), 0, 0), bev=0.032, seg=3)
    std.rbox("cmp_trunk_rear_face", (width * 0.85, 0.220, 0.380), (0, 2.130, 0.780),
             mat=M["paint_compact"], parent=root, bev=0.028, seg=3)
    std.rbox("cmp_trunk_chrome_garnish", (0.580, 0.015, 0.024), (0, 2.242, 0.860),
             mat=M["chrome"], parent=root, bev=0.003)

    # Clean Split Combination Taillight Clusters (Ruby red + clear reverse strip)
    for tx, tdir in ((-width * 0.35, "L"), (width * 0.35, "R")):
        std.rbox(f"cmp_taillight_housing_{tdir}", (0.260, 0.042, 0.120), (tx, 2.225, 0.835),
                 mat=M["taillight_lens"], parent=root, bev=0.006)
        std.rbox(f"cmp_reverse_light_{tdir}", (0.180, 0.006, 0.032), (tx, 2.246, 0.815),
                 mat=M["glass_clear"], parent=root)

    # Rear Bumper, Reflectors & Single Chrome Exhaust Pipe
    std.rbox("cmp_rear_bumper", (width * 0.94, 0.380, 0.420), (0, 2.055, 0.455),
             mat=M["paint_compact"], parent=root, bev=0.042, seg=3)
    std.rbox("cmp_rear_lower_apron", (width * 0.82, 0.180, 0.110), (0, 2.150, 0.245),
             mat=M["cladding"], parent=root, bev=0.012)
    for rx_ref in (-width * 0.36, width * 0.36):
        std.rbox(f"cmp_rear_reflector_{rx_ref:.2f}", (0.140, 0.012, 0.028), (rx_ref, 2.242, 0.310),
                 mat=M["taillight_lens"], parent=root, bev=0.002)
    cyl_axis("cmp_exhaust_pipe", 0.034, 0.160, (0.460, 2.180, 0.210),
             mat=M["chrome"], parent=root, axis="Y", verts=16, bev=0.003)

    # 6. Plates, Body-Color Mirrors with Amber Turn Signals, Interior & Wipers
    add_license_plates("cmp_sedan", -2.240, 2.240, 0.385, 0.680, M, root)
    add_side_mirrors("cmp_sedan", -0.460, 0.990, width, M, root, cap_mat=M["paint_compact"], led_mat=M["halogen_amber"])
    add_interior_silhouette("cmp_sedan", 0.150, 0.670, width, length, M, root)
    add_wipers("cmp_sedan", -0.880, 0.920, width, M, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building car_sedan (3 variants)...")
    r_luxury  = build_executive_luxury_sedan(0.0, M)
    r_family  = build_modern_family_sedan(3.4, M)
    r_compact = build_midsize_compact_sedan(6.8, M)
    roots = [r_luxury, r_family, r_compact]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total car_sedan tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("car_sedan", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.25)
    elapsed = time.time() - t0
    print(f"FINISHED car_sedan: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
