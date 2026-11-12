"""AVITOR Standard Kit: car_hatch (Asset #91).
Modern exterior vehicles - Compact Hatchback Collection (3 Variants).

Variants:
  - modern_compact_electric_hatch: Aerodynamic 5-door EV hatchback (~4100 x 1780 x 1560 mm), closed aero nosecone with
                                   LED lightbar, flush door handles, aerowheel covers, panoramic glass roof.
  - budget_city_hatchback: Everyday urban subcompact hatchback (~3800 x 1680 x 1510 mm) with honeycomb radiator grille,
                           projector halogen headlamps, steel wheels with hubcaps, roof antenna whip.
  - subcompact_crossover: Rugged crossover hatchback (~4200 x 1800 x 1620 mm) with raised 190 mm clearance, matte black
                          wheel arch cladding, silver roof utility rails, dual-tone roof, front/rear silver skid plates.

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
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.002, seg=2, cap=True):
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
    # 1. Electric Hatch: Glacier Cyan / Teal Metallic
    m_paint_ev = std._principled("car_paint_glacier_teal", S("#287A8C"), rough=0.18, metal=0.75, coat=0.85, noise=0.02)
    # 2. Budget City Hatch: High-Gloss Chili Red
    m_paint_budget = std._principled("car_paint_chili_red", S("#BA1616"), rough=0.18, metal=0.40, coat=0.85, noise=0.02)
    # 3. Crossover: Desert Sand Gold Metallic
    m_paint_crossover = std._principled("car_paint_sand_gold", S("#B69F78"), rough=0.20, metal=0.80, coat=0.80, noise=0.03)
    # Piano Black (Roof, pillars, trim)
    m_paint_black = std._principled("car_gloss_black", S("#0C0D0E"), rough=0.10, coat=1.0, noise=0.01)

    # Plastics & Cladding
    m_cladding_matte = std._principled("car_cladding_dark", S("#212326"), rough=0.72, noise=0.10, bump=0.06)
    m_grille_mesh = std._principled("car_grille_mesh", S("#18191B"), rough=0.60, noise=0.08)

    # Metals & Trim
    m_chrome = std.M("chrome")
    m_silver_satin = std._principled("car_silver_satin", S("#B0B4B8"), rough=0.28, metal=0.85, noise=0.05)
    m_steel_dark = std.M("powder_coat_dark")
    m_brake_disc = std._principled("car_brake_disc", S("#8C9096"), rough=0.25, metal=0.95, noise=0.04)
    m_caliper_red = std._principled("car_caliper_red", S("#C81818"), rough=0.30)
    m_caliper_grey = std._principled("car_caliper_grey", S("#3A3C3E"), rough=0.35)

    # Glass
    m_glass_tint = std._principled("car_glass_tinted", (0.06, 0.08, 0.10), rough=0.02, trans=0.90, ior=1.52, noise=0.0)
    m_glass_pano = std._principled("car_glass_panoramic", (0.03, 0.04, 0.05), rough=0.02, trans=0.82, ior=1.52, noise=0.0)
    m_glass_clear = std._principled("car_glass_clear", (0.95, 0.98, 1.0), rough=0.01, trans=0.98, ior=1.54, noise=0.0)
    m_taillight_lens = std._principled("car_taillight_lens", (0.85, 0.05, 0.05), rough=0.04, trans=0.85, ior=1.52, emis=(0.8, 0.02, 0.02), emis_s=1.2)

    # Lights (Emissive)
    m_led_white = std._principled("car_led_white", (1.0, 1.0, 0.98), rough=0.1, emis=(1.0, 1.0, 0.98), emis_s=16.0)
    m_led_red = std._principled("car_led_red", (1.0, 0.05, 0.05), rough=0.1, emis=(1.0, 0.05, 0.05), emis_s=14.0)
    m_halogen_amber = std._principled("car_halogen_amber", (1.0, 0.55, 0.05), rough=0.1, emis=(1.0, 0.55, 0.05), emis_s=8.0)

    # Running Gear & Interior
    m_rubber_tire = std._principled("car_tire_rubber", S("#151617"), rough=0.68, noise=0.05)
    m_interior_dark = std._principled("car_interior_dark", S("#1A1B1D"), rough=0.65)
    m_plate_white = std._principled("car_license_plate", S("#EEEEEE"), rough=0.30)

    return dict(
        paint_ev=m_paint_ev,
        paint_budget=m_paint_budget,
        paint_crossover=m_paint_crossover,
        paint_black=m_paint_black,
        cladding=m_cladding_matte,
        grille=m_grille_mesh,
        chrome=m_chrome,
        silver_satin=m_silver_satin,
        steel_dark=m_steel_dark,
        brake_disc=m_brake_disc,
        caliper_red=m_caliper_red,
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
        plate_white=m_plate_white,
    )

# ---------------------------------------------------------------- wheel generator
def add_wheel(name, loc, r_outer, width, rim_radius, M, parent, style="alloy", spoke_count=5):
    """Assembles a high-fidelity car wheel at loc (X, Y, Z)."""
    is_right = loc[0] > 0
    face_dir = 1 if is_right else -1

    # 1. Tire
    cyl_axis(f"{name}_tire", r_outer, width, loc, mat=M["rubber_tire"], parent=parent, axis="X", verts=24, bev=0.022, seg=2)
    # Subtle inner tread band
    cyl_axis(f"{name}_tread", r_outer * 0.992, width * 0.75, loc, mat=M["rubber_tire"], parent=parent, axis="X", verts=24, bev=0.005)

    # 2. Rim Barrel & Lip
    rim_mat = M["silver_satin"] if style in ("alloy", "crossover") else (M["paint_black"] if style == "aero" else M["steel_dark"])
    cyl_axis(f"{name}_rim_barrel", rim_radius, width * 0.96, loc, mat=rim_mat, parent=parent, axis="X", verts=24, bev=0.004)

    # 3. Brake Disc & Caliper
    disc_x = loc[0] - face_dir * (width * 0.16)
    cyl_axis(f"{name}_brake_disc", rim_radius * 0.72, 0.015, (disc_x, loc[1], loc[2]), mat=M["brake_disc"], parent=parent, axis="X", verts=20, bev=0.002)
    caliper_mat = M["caliper_red"] if style in ("aero", "crossover") else M["caliper_grey"]
    caliper_loc = (disc_x, loc[1] - rim_radius * 0.45, loc[2] + rim_radius * 0.35)
    std.rbox(f"{name}_caliper", (0.040, 0.085, 0.060), caliper_loc, mat=caliper_mat, parent=parent, bev=0.004)

    # 4. Wheel Face
    face_x = loc[0] + face_dir * (width * 0.44)
    # Center Hub & Center Cap
    cyl_axis(f"{name}_hub", rim_radius * 0.30, 0.022, (face_x, loc[1], loc[2]), mat=rim_mat, parent=parent, axis="X", verts=18, bev=0.003)
    cyl_axis(f"{name}_cap", rim_radius * 0.14, 0.006, (face_x + face_dir * 0.012, loc[1], loc[2]), mat=M["paint_black"], parent=parent, axis="X", verts=14)

    # Lug nuts (5 lugs)
    for i in range(5):
        ang = i * (2 * math.pi / 5)
        ly = loc[1] + math.sin(ang) * (rim_radius * 0.21)
        lz = loc[2] + math.cos(ang) * (rim_radius * 0.21)
        cyl_axis(f"{name}_lug_{i}", 0.012, 0.010, (face_x + face_dir * 0.008, ly, lz), mat=M["chrome"], parent=parent, axis="X", verts=10)

    # Style-specific spokes
    if style == "aero":
        # Flat aerodynamic turbine cover with blade slots
        cyl_axis(f"{name}_aerodisc", rim_radius * 0.94, 0.010, (face_x, loc[1], loc[2]), mat=M["paint_black"], parent=parent, axis="X", verts=24)
        for i in range(5):
            ang = i * (2 * math.pi / 5)
            by = loc[1] + math.sin(ang) * (rim_radius * 0.58)
            bz = loc[2] + math.cos(ang) * (rim_radius * 0.58)
            std.rbox(f"{name}_aeroblade_{i}", (0.012, rim_radius * 0.32, 0.025), (face_x + face_dir * 0.006, by, bz),
                     mat=M["silver_satin"], parent=parent, rot=(ang, 0, 0), bev=0.002)
    elif style == "hubcap":
        # Steel wheel hubcap with 8 radial openings
        for i in range(8):
            ang = i * (2 * math.pi / 8)
            hy = loc[1] + math.sin(ang) * (rim_radius * 0.56)
            hz = loc[2] + math.cos(ang) * (rim_radius * 0.56)
            std.rbox(f"{name}_hubcap_spoke_{i}", (0.010, 0.030, rim_radius * 0.42), (face_x, hy, hz),
                     mat=M["silver_satin"], parent=parent, rot=(ang, 0, 0), bev=0.002)
    else:  # Alloy wheel (split 5-spoke)
        for i in range(spoke_count):
            ang = i * (2 * math.pi / spoke_count)
            sy = loc[1] + math.sin(ang) * (rim_radius * 0.55)
            sz = loc[2] + math.cos(ang) * (rim_radius * 0.55)
            std.rbox(f"{name}_spoke_{i}a", (0.014, 0.024, rim_radius * 0.50), (face_x, sy - 0.015, sz),
                     mat=M["silver_satin"], parent=parent, rot=(ang, 0, 0), bev=0.003)
            std.rbox(f"{name}_spoke_{i}b", (0.014, 0.024, rim_radius * 0.50), (face_x, sy + 0.015, sz),
                     mat=M["silver_satin"], parent=parent, rot=(ang, 0, 0), bev=0.003)

# ---------------------------------------------------------------- common car details
def add_license_plates(name, y_front, y_rear, z_front, z_rear, M, parent):
    """Standard Euro / International front and rear vehicle registration plates."""
    # Front Plate
    std.rbox(f"{name}_plate_holder_F", (0.540, 0.020, 0.130), (0, y_front, z_front), mat=M["steel_dark"], parent=parent, bev=0.002)
    std.rbox(f"{name}_plate_white_F", (0.520, 0.006, 0.110), (0, y_front - 0.008, z_front), mat=M["plate_white"], parent=parent)
    std.rbox(f"{name}_plate_text_F", (0.360, 0.004, 0.070), (0, y_front - 0.012, z_front), mat=M["steel_dark"], parent=parent)
    # Blue EU/region band on left of plate
    std.rbox(f"{name}_plate_band_F", (0.045, 0.005, 0.106), (-0.230, y_front - 0.009, z_front), mat=std.M("label_blue"), parent=parent)

    # Rear Plate
    std.rbox(f"{name}_plate_holder_R", (0.540, 0.020, 0.130), (0, y_rear, z_rear), mat=M["steel_dark"], parent=parent, bev=0.002)
    std.rbox(f"{name}_plate_white_R", (0.520, 0.006, 0.110), (0, y_rear + 0.008, z_rear), mat=M["plate_white"], parent=parent)
    std.rbox(f"{name}_plate_text_R", (0.360, 0.004, 0.070), (0, y_rear + 0.012, z_rear), mat=M["steel_dark"], parent=parent)
    std.rbox(f"{name}_plate_band_R", (0.045, 0.005, 0.106), (-0.230, y_rear + 0.009, z_rear), mat=std.M("label_blue"), parent=parent)

def add_side_mirrors(name, loc_y, loc_z, width, M, parent, cap_mat, has_led=True):
    """Aerodynamic side rearview mirrors with mirror glass and LED repeater strip."""
    for mx, mdir in ((-width * 0.52, "L"), (width * 0.52, "R")):
        is_right = mx > 0
        side = 1 if is_right else -1
        # Stalk / Base mount attached to door sail
        std.rbox(f"{name}_mirror_stalk_{mdir}", (0.080, 0.045, 0.035), (mx - side * 0.035, loc_y, loc_z),
                 mat=M["paint_black"], parent=parent, rot=(0, side * math.radians(15), 0), bev=0.003)
        # Mirror Housing Pod
        std.rbox(f"{name}_mirror_housing_{mdir}", (0.190, 0.110, 0.120), (mx, loc_y, loc_z + 0.020),
                 mat=cap_mat, parent=parent, rot=(0, side * math.radians(8), side * math.radians(-5)), bev=0.015, seg=3)
        # Mirror Glass (facing rearward into +Y)
        std.rbox(f"{name}_mirror_glass_{mdir}", (0.160, 0.006, 0.095), (mx, loc_y + 0.052, loc_z + 0.020),
                 mat=M["chrome"], parent=parent, bev=0.002)
        if has_led:
            # Slim LED turn signal repeater strip on forward face of housing
            std.rbox(f"{name}_mirror_led_{mdir}", (0.120, 0.006, 0.014), (mx, loc_y - 0.052, loc_z + 0.020),
                     mat=M["led_white"], parent=parent)

def add_interior_silhouette(name, center_y, center_z, width, length, M, parent):
    """Subtle darkened interior elements visible through tinted windows."""
    # Floor pan & lower tub
    std.rbox(f"{name}_interior_tub", (width * 0.82, length * 0.65, 0.350), (0, center_y, center_z - 0.150),
             mat=M["interior_dark"], parent=parent, bev=0.020)
    # Dashboard Cowl & Center Screen
    std.rbox(f"{name}_dash_cowl", (width * 0.78, 0.450, 0.220), (0, center_y - length * 0.28, center_z + 0.120),
             mat=M["interior_dark"], parent=parent, bev=0.015)
    std.rbox(f"{name}_center_screen", (0.240, 0.020, 0.120), (0, center_y - length * 0.24, center_z + 0.250),
             mat=M["paint_black"], parent=parent, rot=(math.radians(-20), 0, 0), bev=0.002)
    # Steering Wheel (Driver on Left)
    cyl_axis(f"{name}_steering_rim", 0.170, 0.022, (-width * 0.24, center_y - length * 0.20, center_z + 0.240),
             mat=M["interior_dark"], parent=parent, rot=(math.radians(-25), 0, 0), verts=20, bev=0.003)
    # Front Bucket Seats (Left & Right)
    for sx, sdir in ((-width * 0.24, "L"), (width * 0.24, "R")):
        # Seat Cushion
        std.rbox(f"{name}_seat_base_{sdir}", (0.460, 0.500, 0.160), (sx, center_y - 0.050, center_z + 0.020),
                 mat=M["interior_dark"], parent=parent, bev=0.015)
        # Seat Backrest
        std.rbox(f"{name}_seat_back_{sdir}", (0.440, 0.140, 0.550), (sx, center_y + 0.220, center_z + 0.320),
                 mat=M["interior_dark"], parent=parent, rot=(math.radians(12), 0, 0), bev=0.018)
        # Headrest
        std.rbox(f"{name}_headrest_{sdir}", (0.220, 0.100, 0.160), (sx, center_y + 0.290, center_z + 0.640),
                 mat=M["interior_dark"], parent=parent, bev=0.012)
    # Rear Bench Seat
    std.rbox(f"{name}_rear_bench_base", (width * 0.76, 0.480, 0.160), (0, center_y + length * 0.26, center_z + 0.040),
             mat=M["interior_dark"], parent=parent, bev=0.015)
    std.rbox(f"{name}_rear_bench_back", (width * 0.74, 0.140, 0.520), (0, center_y + length * 0.44, center_z + 0.330),
             mat=M["interior_dark"], parent=parent, rot=(math.radians(10), 0, 0), bev=0.018)

def add_wipers(name, cowl_y, cowl_z, width, M, parent):
    """Dual articulated windshield wiper arms resting on the lower cowl."""
    for wx, wdir in ((-width * 0.22, "L"), (width * 0.10, "R")):
        cyl_axis(f"{name}_wiper_pivot_{wdir}", 0.016, 0.025, (wx, cowl_y, cowl_z), mat=M["paint_black"], parent=parent, axis="Z", verts=12)
        std.rbox(f"{name}_wiper_arm_{wdir}", (0.012, 0.380, 0.014), (wx + 0.140, cowl_y - 0.120, cowl_z + 0.018),
                 mat=M["steel_dark"], parent=parent, rot=(math.radians(-28), 0, math.radians(65)), bev=0.002)
        std.rbox(f"{name}_wiper_blade_{wdir}", (0.008, 0.460, 0.018), (wx + 0.160, cowl_y - 0.150, cowl_z + 0.024),
                 mat=M["rubber_tire"], parent=parent, rot=(math.radians(-28), 0, math.radians(65)), bev=0.001)

# ---------------------------------------------------------------- Variant 1: Modern Compact Electric Hatch
def build_modern_compact_electric_hatch(x_off, M):
    """Aerodynamic 5-door EV hatchback (~4100 x 1780 x 1560 mm)."""
    root = std.root("car_hatch__modern_compact_electric_hatch", loc=(x_off, 0, 0))

    # Key Dimensions
    length = 4.100  # -2.050 to +2.050
    width = 1.780   # -0.890 to +0.890
    height = 1.560
    wb = 2.650      # front axle Y = -1.150, rear axle Y = +1.500
    r_wheel = 0.335
    w_wheel = 0.215
    track_w = 1.540

    # 1. Wheels (4x Aerodisc EV Alloy Wheels)
    add_wheel("wheel_FL", (-track_w * 0.5, -1.150, r_wheel), r_wheel, w_wheel, 0.230, M, root, style="aero")
    add_wheel("wheel_FR", (track_w * 0.5, -1.150, r_wheel), r_wheel, w_wheel, 0.230, M, root, style="aero")
    add_wheel("wheel_RL", (-track_w * 0.5, 1.500, r_wheel), r_wheel, w_wheel, 0.230, M, root, style="aero")
    add_wheel("wheel_RR", (track_w * 0.5, 1.500, r_wheel), r_wheel, w_wheel, 0.230, M, root, style="aero")

    # 2. Main Chassis & Lower Battery Belly Pan
    # Low aerodynamic flat belly pan
    std.rbox("ev_battery_belly_pan", (width * 0.88, length * 0.86, 0.140), (0, 0.150, 0.180),
             mat=M["steel_dark"], parent=root, bev=0.015)
    # Inner wheel well arch liners
    for wy, wdir_y in ((-1.150, "F"), (1.500, "R")):
        for wx, wdir_x in ((-track_w * 0.5, "L"), (track_w * 0.5, "R")):
            std.rbox(f"wheel_well_liner_{wdir_y}{wdir_x}", (0.240, 0.740, 0.380), (wx * 0.96, wy, r_wheel + 0.050),
                     mat=M["cladding"], parent=root, bev=0.020)

    # 3. Lower Body Shell & Side Rockers (Glacier Teal Paint)
    # Lower door rockers between wheels
    std.rbox("rocker_panel_center", (width * 0.96, 2.000, 0.220), (0, 0.175, 0.280),
             mat=M["paint_ev"], parent=root, bev=0.025, seg=3)
    # Lower aero side skirts in gloss black
    for sx, sdir in ((-width * 0.49, "L"), (width * 0.49, "R")):
        std.rbox(f"side_aero_skirt_{sdir}", (0.040, 1.950, 0.050), (sx, 0.175, 0.180),
                 mat=M["paint_black"], parent=root, bev=0.005)

    # Main Cabin Side Flanks & Shoulder Beltline
    std.rbox("cabin_flanks_main", (width * 0.98, 2.700, 0.440), (0, 0.150, 0.580),
             mat=M["paint_ev"], parent=root, bev=0.045, seg=3)

    # Flush Door Handles (2 on each side, front & rear doors)
    for hx, hdir in ((-width * 0.505, "L"), (width * 0.505, "R")):
        is_r = hx > 0
        side = 1 if is_r else -1
        # Front door flush handle
        std.rbox(f"flush_handle_F_{hdir}", (0.006, 0.160, 0.030), (hx, -0.250, 0.750), mat=M["paint_black"], parent=root, bev=0.002)
        # Rear door flush handle
        std.rbox(f"flush_handle_R_{hdir}", (0.006, 0.160, 0.030), (hx, 0.750, 0.780), mat=M["paint_black"], parent=root, bev=0.002)

    # Front Hood / Frunk Lid (Sleek aerodynamic forward rake)
    std.rbox("front_hood", (width * 0.88, 1.150, 0.180), (0, -1.350, 0.840),
             mat=M["paint_ev"], parent=root, rot=(math.radians(7), 0, 0), bev=0.035, seg=3)

    # Front Bumper Fascia & Closed Aero Nosecone
    std.rbox("front_bumper_fascia", (width * 0.94, 0.420, 0.420), (0, -1.860, 0.480),
             mat=M["paint_ev"], parent=root, bev=0.050, seg=3)
    # Closed aerodynamic nosecone panel (no open radiator)
    std.rbox("front_closed_nosecone", (width * 0.78, 0.030, 0.180), (0, -2.030, 0.580),
             mat=M["paint_black"], parent=root, bev=0.015)
    # Lower front air intake & splitter
    std.rbox("front_lower_intake", (width * 0.68, 0.040, 0.120), (0, -2.010, 0.300),
             mat=M["grille"], parent=root, bev=0.008)
    std.rbox("front_splitter_lip", (width * 0.88, 0.140, 0.035), (0, -1.980, 0.190),
             mat=M["paint_black"], parent=root, bev=0.005)

    # Front Full-Width LED Lightbar & Slim Matrix Headlights
    # Center lightbar
    std.rbox("front_led_lightbar", (width * 0.54, 0.015, 0.020), (0, -2.035, 0.690),
             mat=M["led_white"], parent=root)
    # Slim Headlight pods (Left & Right)
    for lx, ldir in ((-width * 0.38, "L"), (width * 0.38, "R")):
        is_r = lx > 0
        side = 1 if is_r else -1
        # Internal dark reflector housing
        std.rbox(f"headlight_housing_{ldir}", (0.240, 0.080, 0.065), (lx, -1.980, 0.690),
                 mat=M["steel_dark"], parent=root, rot=(0, 0, side * math.radians(-12)), bev=0.006)
        # LED projector lens elements
        cyl_axis(f"headlight_projector_{ldir}", 0.022, 0.025, (lx, -2.020, 0.690),
                 mat=M["led_white"], parent=root, axis="Y", verts=16)
        # Outer clear aerodynamic polycarbonate cover
        std.rbox(f"headlight_lens_{ldir}", (0.260, 0.010, 0.075), (lx, -2.030, 0.690),
                 mat=M["glass_clear"], parent=root, rot=(0, 0, side * math.radians(-12)), bev=0.003)

    # 4. Greenhouse & Panoramic Glass Roof
    # A-Pillars (sloping up from cowl)
    for px, pdir in ((-width * 0.40, "L"), (width * 0.40, "R")):
        is_r = px > 0
        side = 1 if is_r else -1
        std.rbox(f"a_pillar_{pdir}", (0.065, 0.850, 0.055), (px, -0.480, 1.200),
                 mat=M["paint_black"], parent=root, rot=(math.radians(38), side * math.radians(-8), 0), bev=0.008)
    # B-Pillars & C-Pillars (in Piano Black)
    for px, pdir in ((-width * 0.425, "L"), (width * 0.425, "R")):
        std.rbox(f"b_pillar_{pdir}", (0.050, 0.120, 0.480), (px, 0.280, 1.250), mat=M["paint_black"], parent=root, bev=0.006)
        std.rbox(f"c_pillar_{pdir}", (0.060, 0.350, 0.460), (px, 1.200, 1.260), mat=M["paint_black"], parent=root, rot=(math.radians(-25), 0, 0), bev=0.010)

    # Front Windshield (sloped aerodynamic glass)
    std.rbox("windshield_glass", (width * 0.74, 0.880, 0.012), (0, -0.480, 1.220),
             mat=M["glass_tint"], parent=root, rot=(math.radians(38), 0, 0), bev=0.004)

    # Panoramic Glass Roof (Spans entire cabin roof in dark tinted glass)
    std.rbox("panoramic_roof_glass", (width * 0.68, 1.550, 0.018), (0, 0.450, 1.530),
             mat=M["glass_pano"], parent=root, rot=(math.radians(-2), 0, 0), bev=0.006)
    # Roof Side Cant Rails (in Piano Black)
    for rx, rdir in ((-width * 0.38, "L"), (width * 0.38, "R")):
        std.rbox(f"roof_cant_rail_{rdir}", (0.070, 1.700, 0.045), (rx, 0.450, 1.520),
                 mat=M["paint_black"], parent=root, bev=0.006)

    # Side Door Windows (Flush tinted glass)
    for wx, wdir in ((-width * 0.445, "L"), (width * 0.445, "R")):
        is_r = wx > 0
        side = 1 if is_r else -1
        # Front side glass
        std.rbox(f"side_glass_F_{wdir}", (0.008, 0.750, 0.380), (wx, -0.120, 1.240),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(6), 0), bev=0.003)
        # Rear side glass & quarter window
        std.rbox(f"side_glass_R_{wdir}", (0.008, 0.820, 0.360), (wx, 0.680, 1.250),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(6), 0), bev=0.003)

    # Rear Hatch Window (Angled fastback hatch glass)
    std.rbox("rear_hatch_glass", (width * 0.72, 0.620, 0.012), (0, 1.520, 1.340),
             mat=M["glass_tint"], parent=root, rot=(math.radians(-42), 0, 0), bev=0.004)

    # Aerodynamic Floating Rear Roof Spoiler (with gloss black side fins)
    std.rbox("rear_roof_spoiler_wing", (width * 0.74, 0.280, 0.035), (0, 1.500, 1.545),
             mat=M["paint_black"], parent=root, rot=(math.radians(-4), 0, 0), bev=0.005)
    # Center high-mounted brake light (CHMSL)
    std.rbox("chmsl_brake_led", (0.320, 0.012, 0.016), (0, 1.620, 1.545), mat=M["led_red"], parent=root)

    # 5. Rear Tailgate, Bumper & Diffuser
    # Rear Tailgate lower stamped face
    std.rbox("tailgate_lower_panel", (width * 0.86, 0.320, 0.420), (0, 1.840, 0.880),
             mat=M["paint_ev"], parent=root, rot=(math.radians(-12), 0, 0), bev=0.035, seg=3)
    # Rear Full-Width LED Lightbar
    std.rbox("rear_led_lightbar", (width * 0.76, 0.016, 0.040), (0, 1.950, 0.940),
             mat=M["led_red"], parent=root, bev=0.002)
    # Outer Ruby Taillight pods (Left & Right)
    for tx, tdir in ((-width * 0.40, "L"), (width * 0.40, "R")):
        std.rbox(f"taillight_pod_{tdir}", (0.180, 0.035, 0.080), (tx, 1.940, 0.940),
                 mat=M["taillight_lens"], parent=root, bev=0.004)

    # Rear Bumper Cover
    std.rbox("rear_bumper_fascia", (width * 0.94, 0.380, 0.450), (0, 1.880, 0.500),
             mat=M["paint_ev"], parent=root, bev=0.045, seg=3)
    # Gloss Black Aero Diffuser (smooth underbody, NO exhaust cutouts!)
    std.rbox("rear_aero_diffuser", (width * 0.82, 0.320, 0.180), (0, 1.890, 0.260),
             mat=M["paint_black"], parent=root, bev=0.015)
    # Vertical aero fins on diffuser
    for fx in (-0.280, -0.090, 0.090, 0.280):
        std.rbox(f"diffuser_fin_{fx:.2f}", (0.018, 0.240, 0.065), (fx, 1.940, 0.220),
                 mat=M["paint_black"], parent=root, bev=0.002)

    # 6. Common Details: Plates, Mirrors, Interior, Wipers
    add_license_plates("ev_hatch", -2.040, 1.990, 0.380, 0.640, M, root)
    add_side_mirrors("ev_hatch", -0.420, 1.020, width, M, root, cap_mat=M["paint_black"], has_led=True)
    add_interior_silhouette("ev_hatch", 0.400, 0.720, width, length, M, root)
    add_wipers("ev_hatch", -0.880, 0.960, width, M, root)

    return root

# ---------------------------------------------------------------- Variant 2: Budget City Hatchback
def build_budget_city_hatchback(x_off, M):
    """Everyday urban subcompact hatchback (~3800 x 1680 x 1510 mm)."""
    root = std.root("car_hatch__budget_city_hatchback", loc=(x_off, 0, 0))

    length = 3.800  # -1.900 to +1.900
    width = 1.680   # -0.840 to +0.840
    height = 1.510
    wb = 2.450      # front axle Y = -1.050, rear axle Y = +1.400
    r_wheel = 0.295
    w_wheel = 0.185
    track_w = 1.470

    # 1. Wheels (4x Steel Wheels with Silver Hubcaps)
    add_wheel("wheel_FL", (-track_w * 0.5, -1.050, r_wheel), r_wheel, w_wheel, 0.190, M, root, style="hubcap")
    add_wheel("wheel_FR", (track_w * 0.5, -1.050, r_wheel), r_wheel, w_wheel, 0.190, M, root, style="hubcap")
    add_wheel("wheel_RL", (-track_w * 0.5, 1.400, r_wheel), r_wheel, w_wheel, 0.190, M, root, style="hubcap")
    add_wheel("wheel_RR", (track_w * 0.5, 1.400, r_wheel), r_wheel, w_wheel, 0.190, M, root, style="hubcap")

    # 2. Main Chassis & Lower Floor Pan
    std.rbox("city_floor_pan", (width * 0.88, length * 0.86, 0.140), (0, 0.150, 0.180),
             mat=M["steel_dark"], parent=root, bev=0.015)
    for wy, wdir_y in ((-1.050, "F"), (1.400, "R")):
        for wx, wdir_x in ((-track_w * 0.5, "L"), (track_w * 0.5, "R")):
            std.rbox(f"city_wheel_well_{wdir_y}{wdir_x}", (0.220, 0.680, 0.350), (wx * 0.95, wy, r_wheel + 0.050),
                     mat=M["cladding"], parent=root, bev=0.020)

    # 3. Lower Body Shell & Side Rockers (Chili Red Gloss Paint)
    std.rbox("city_rocker_center", (width * 0.96, 1.850, 0.220), (0, 0.175, 0.280),
             mat=M["paint_budget"], parent=root, bev=0.025, seg=3)
    std.rbox("city_cabin_flanks", (width * 0.98, 2.500, 0.440), (0, 0.150, 0.570),
             mat=M["paint_budget"], parent=root, bev=0.040, seg=3)

    # Traditional Contoured Pull Handles (Black Plastic)
    for hx, hdir in ((-width * 0.505, "L"), (width * 0.505, "R")):
        is_r = hx > 0
        side = 1 if is_r else -1
        # Front door handle
        std.rbox(f"pull_handle_F_{hdir}", (0.025, 0.150, 0.038), (hx, -0.200, 0.740), mat=M["paint_black"], parent=root, bev=0.005)
        # Rear door handle
        std.rbox(f"pull_handle_R_{hdir}", (0.025, 0.150, 0.038), (hx, 0.700, 0.770), mat=M["paint_black"], parent=root, bev=0.005)

    # Front Hood
    std.rbox("city_hood", (width * 0.88, 1.050, 0.180), (0, -1.250, 0.820),
             mat=M["paint_budget"], parent=root, rot=(math.radians(8), 0, 0), bev=0.035, seg=3)

    # Front Bumper & Radiator Honeycomb Grille
    std.rbox("city_front_bumper", (width * 0.94, 0.380, 0.420), (0, -1.720, 0.470),
             mat=M["paint_budget"], parent=root, bev=0.045, seg=3)
    # Hexagonal Honeycomb Radiator Grille with Chrome Bar
    std.rbox("city_radiator_grille", (width * 0.62, 0.030, 0.220), (0, -1.880, 0.600),
             mat=M["grille"], parent=root, bev=0.010)
    std.rbox("city_grille_chrome_bar", (width * 0.60, 0.015, 0.020), (0, -1.890, 0.620),
             mat=M["chrome"], parent=root, bev=0.002)
    cyl_axis("city_grille_badge", 0.038, 0.010, (0, -1.895, 0.620), mat=M["chrome"], parent=root, axis="Y", verts=16)

    # Lower Front Air Dam & Fog Light Bezels
    std.rbox("city_lower_airdam", (width * 0.52, 0.030, 0.100), (0, -1.860, 0.300), mat=M["grille"], parent=root, bev=0.005)
    for fx, fdir in ((-width * 0.36, "L"), (width * 0.36, "R")):
        std.rbox(f"fog_bezel_{fdir}", (0.110, 0.025, 0.090), (fx, -1.840, 0.310), mat=M["cladding"], parent=root, bev=0.004)
        cyl_axis(f"fog_lamp_{fdir}", 0.028, 0.012, (fx, -1.850, 0.310), mat=M["halogen_amber"], parent=root, axis="Y", verts=14)

    # Projector Halogen Headlamps with Amber Turn Indicators
    for lx, ldir in ((-width * 0.38, "L"), (width * 0.38, "R")):
        is_r = lx > 0
        side = 1 if is_r else -1
        # Housing
        std.rbox(f"headlight_box_{ldir}", (0.240, 0.090, 0.085), (lx, -1.820, 0.680),
                 mat=M["chrome"], parent=root, rot=(0, 0, side * math.radians(-14)), bev=0.006)
        # Halogen projector bulb
        cyl_axis(f"halogen_bulb_{ldir}", 0.032, 0.025, (lx, -1.850, 0.680),
                 mat=M["led_white"], parent=root, axis="Y", verts=16)
        # Amber turn signal reflector at corner
        std.rbox(f"amber_turn_{ldir}", (0.050, 0.020, 0.060), (lx + side * 0.095, -1.820, 0.680),
                 mat=M["halogen_amber"], parent=root)
        # Clear outer lens
        std.rbox(f"headlamp_cover_{ldir}", (0.260, 0.010, 0.095), (lx, -1.860, 0.680),
                 mat=M["glass_clear"], parent=root, rot=(0, 0, side * math.radians(-14)), bev=0.003)

    # 4. Greenhouse & Steel Roof with Antenna Whip
    # Pillars
    for px, pdir in ((-width * 0.39, "L"), (width * 0.39, "R")):
        is_r = px > 0
        side = 1 if is_r else -1
        std.rbox(f"city_a_pillar_{pdir}", (0.060, 0.820, 0.050), (px, -0.420, 1.180),
                 mat=M["paint_budget"], parent=root, rot=(math.radians(36), side * math.radians(-8), 0), bev=0.008)
        std.rbox(f"city_b_pillar_{pdir}", (0.045, 0.120, 0.460), (px, 0.250, 1.220), mat=M["paint_black"], parent=root, bev=0.005)
        std.rbox(f"city_c_pillar_{pdir}", (0.070, 0.320, 0.440), (px, 1.100, 1.240), mat=M["paint_budget"], parent=root, rot=(math.radians(-22), 0, 0), bev=0.010)

    # Front Windshield
    std.rbox("city_windshield", (width * 0.72, 0.840, 0.012), (0, -0.420, 1.200),
             mat=M["glass_tint"], parent=root, rot=(math.radians(36), 0, 0), bev=0.004)

    # Stamped Body-Color Steel Roof with Stiffener Swage Grooves
    std.rbox("city_steel_roof", (width * 0.70, 1.480, 0.035), (0, 0.420, 1.490),
             mat=M["paint_budget"], parent=root, rot=(math.radians(-1), 0, 0), bev=0.015, seg=3)
    # Stamped longitudinal swage ribs
    for rx in (-0.220, 0.220):
        std.rbox(f"roof_swage_rib_{rx:.2f}", (0.030, 1.200, 0.010), (rx, 0.420, 1.512),
                 mat=M["paint_budget"], parent=root, bev=0.002)

    # Roof Whip Antenna (Slanted back 45 degrees at rear center)
    cyl_axis("antenna_base", 0.022, 0.030, (0, 1.100, 1.510), mat=M["paint_black"], parent=root, axis="Z", verts=12)
    std.rbox("antenna_whip", (0.006, 0.380, 0.006), (0, 1.250, 1.630), mat=M["paint_black"], parent=root, rot=(math.radians(-42), 0, 0))

    # Side Windows
    for wx, wdir in ((-width * 0.435, "L"), (width * 0.435, "R")):
        is_r = wx > 0
        side = 1 if is_r else -1
        std.rbox(f"city_side_glass_F_{wdir}", (0.008, 0.700, 0.360), (wx, -0.100, 1.220),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(6), 0), bev=0.003)
        std.rbox(f"city_side_glass_R_{wdir}", (0.008, 0.740, 0.340), (wx, 0.620, 1.230),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(6), 0), bev=0.003)

    # Rear Hatch Window with Defroster Lines
    std.rbox("city_hatch_glass", (width * 0.70, 0.580, 0.012), (0, 1.400, 1.300),
             mat=M["glass_tint"], parent=root, rot=(math.radians(-40), 0, 0), bev=0.004)
    # Rear Window Wiper Blade & Arm
    cyl_axis("rear_wiper_pivot", 0.014, 0.020, (0.080, 1.480, 1.120), mat=M["paint_black"], parent=root, axis="Z", verts=10)
    std.rbox("rear_wiper_arm", (0.008, 0.280, 0.012), (-0.040, 1.440, 1.180), mat=M["steel_dark"], parent=root, rot=(math.radians(-40), 0, math.radians(45)))

    # 5. Rear Tailgate, Bumper & Tail Lamps
    std.rbox("city_tailgate_panel", (width * 0.84, 0.300, 0.400), (0, 1.680, 0.850),
             mat=M["paint_budget"], parent=root, rot=(math.radians(-10), 0, 0), bev=0.030, seg=3)
    # Vertical Multi-Segment Combination Taillights
    for tx, tdir in ((-width * 0.38, "L"), (width * 0.38, "R")):
        is_r = tx > 0
        side = 1 if is_r else -1
        # Housing
        std.rbox(f"city_taillight_{tdir}", (0.140, 0.040, 0.280), (tx, 1.760, 0.900),
                 mat=M["taillight_lens"], parent=root, bev=0.006)
        # White reversing light segment
        std.rbox(f"city_revlight_{tdir}", (0.120, 0.005, 0.070), (tx, 1.782, 0.880),
                 mat=M["glass_clear"], parent=root)

    # Rear Bumper
    std.rbox("city_rear_bumper", (width * 0.92, 0.360, 0.420), (0, 1.720, 0.480),
             mat=M["paint_budget"], parent=root, bev=0.040, seg=3)
    # Lower Red Fog Reflector in rear bumper
    std.rbox("city_rear_reflector", (0.240, 0.015, 0.045), (0, 1.870, 0.340), mat=M["taillight_lens"], parent=root, bev=0.002)
    # Downturned Polished Steel Exhaust Pipe Tip (Right side)
    cyl_axis("city_exhaust_tip", 0.030, 0.160, (0.420, 1.720, 0.200), mat=M["chrome"], parent=root, axis="Y", verts=16, bev=0.002)

    # 6. Common Details: Plates, Mirrors, Interior, Wipers
    add_license_plates("city_hatch", -1.890, 1.880, 0.360, 0.620, M, root)
    add_side_mirrors("city_hatch", -0.380, 0.980, width, M, root, cap_mat=M["paint_black"], has_led=False)
    add_interior_silhouette("city_hatch", 0.350, 0.680, width, length, M, root)
    add_wipers("city_hatch", -0.800, 0.920, width, M, root)

    return root

# ---------------------------------------------------------------- Variant 3: Subcompact Crossover
def build_subcompact_crossover(x_off, M):
    """Rugged crossover hatchback (~4200 x 1800 x 1620 mm) with raised 190 mm clearance."""
    root = std.root("car_hatch__subcompact_crossover", loc=(x_off, 0, 0))

    length = 4.200  # -2.100 to +2.100
    width = 1.800   # -0.900 to +0.900
    height = 1.620
    wb = 2.600      # front axle Y = -1.150, rear axle Y = +1.450
    ground_clr = 0.190
    r_wheel = 0.345
    w_wheel = 0.225
    track_w = 1.560

    # 1. Wheels (4x Rugged 17-Inch Diamond-Cut Dual-Spoke Alloys with Chunky Tread)
    add_wheel("wheel_FL", (-track_w * 0.5, -1.150, r_wheel), r_wheel, w_wheel, 0.220, M, root, style="crossover", spoke_count=5)
    add_wheel("wheel_FR", (track_w * 0.5, -1.150, r_wheel), r_wheel, w_wheel, 0.220, M, root, style="crossover", spoke_count=5)
    add_wheel("wheel_RL", (-track_w * 0.5, 1.450, r_wheel), r_wheel, w_wheel, 0.220, M, root, style="crossover", spoke_count=5)
    add_wheel("wheel_RR", (track_w * 0.5, 1.450, r_wheel), r_wheel, w_wheel, 0.220, M, root, style="crossover", spoke_count=5)

    # 2. Main Chassis & Raised Floor Pan
    std.rbox("xover_floor_pan", (width * 0.88, length * 0.86, 0.160), (0, 0.150, ground_clr + 0.080),
             mat=M["steel_dark"], parent=root, bev=0.015)

    # Matte Black Textured Wheel Arch Cladding Flares (Bold rugged SUV fenders)
    for wy, wdir_y in ((-1.150, "F"), (1.450, "R")):
        for wx, wdir_x in ((-track_w * 0.5, "L"), (track_w * 0.5, "R")):
            is_r = wx > 0
            side = 1 if is_r else -1
            # Arch flare molding
            std.rbox(f"arch_cladding_{wdir_y}{wdir_x}", (0.055, 0.820, 0.440), (wx + side * 0.100, wy, r_wheel + 0.060),
                     mat=M["cladding"], parent=root, bev=0.018, seg=3)
            # Inner liner
            std.rbox(f"arch_liner_{wdir_y}{wdir_x}", (0.220, 0.760, 0.400), (wx * 0.95, wy, r_wheel + 0.050),
                     mat=M["cladding"], parent=root, bev=0.015)

    # 3. Lower Body Shell & Rugged Rocker Cladding
    # Matte black lower rocker cladding connecting front & rear wheel arches
    for sx, sdir in ((-width * 0.485, "L"), (width * 0.485, "R")):
        std.rbox(f"rocker_cladding_{sdir}", (0.050, 1.900, 0.140), (sx, 0.150, ground_clr + 0.070),
                 mat=M["cladding"], parent=root, bev=0.012)
        # Silver satin rocker accent trim strip
        std.rbox(f"rocker_silver_insert_{sdir}", (0.015, 1.600, 0.025), (sx + (0.025 if sx > 0 else -0.025), 0.150, ground_clr + 0.070),
                 mat=M["silver_satin"], parent=root, bev=0.002)

    # Main Cabin Flanks (Desert Sand Gold Metallic Paint)
    std.rbox("xover_cabin_flanks", (width * 0.98, 2.750, 0.480), (0, 0.150, 0.640),
             mat=M["paint_crossover"], parent=root, bev=0.045, seg=3)

    # Door Handles (Dual-tone)
    for hx, hdir in ((-width * 0.505, "L"), (width * 0.505, "R")):
        std.rbox(f"xover_handle_F_{hdir}", (0.025, 0.160, 0.038), (hx, -0.220, 0.810), mat=M["paint_black"], parent=root, bev=0.005)
        std.rbox(f"xover_handle_R_{hdir}", (0.025, 0.160, 0.038), (hx, 0.720, 0.840), mat=M["paint_black"], parent=root, bev=0.005)

    # Front Hood with Sculpted Power Creases
    std.rbox("xover_hood", (width * 0.88, 1.200, 0.200), (0, -1.350, 0.900),
             mat=M["paint_crossover"], parent=root, rot=(math.radians(7), 0, 0), bev=0.035, seg=3)
    # Center power crease
    std.rbox("hood_power_crease", (width * 0.42, 1.050, 0.020), (0, -1.350, 0.995),
             mat=M["paint_crossover"], parent=root, rot=(math.radians(7), 0, 0), bev=0.005)

    # Front Bumper with Heavy Cladding & Silver Skid Plate
    std.rbox("xover_front_bumper", (width * 0.94, 0.420, 0.450), (0, -1.880, 0.520),
             mat=M["paint_crossover"], parent=root, bev=0.050, seg=3)
    # Lower bumper matte black rugged guard
    std.rbox("xover_bumper_guard", (width * 0.90, 0.300, 0.240), (0, -1.940, 0.320),
             mat=M["cladding"], parent=root, bev=0.025)
    # Satin Silver Front Skid Plate / Chin Guard
    std.rbox("front_skid_plate", (width * 0.56, 0.180, 0.120), (0, -2.000, 0.240),
             mat=M["silver_satin"], parent=root, bev=0.012)
    # Hexagonal Honeycomb Grille
    std.rbox("xover_grille", (width * 0.70, 0.030, 0.240), (0, -2.040, 0.620),
             mat=M["grille"], parent=root, bev=0.010)

    # Split-Level Lighting System:
    # 1. High-Mounted Slim DRL Eyebrow Strips
    for lx, ldir in ((-width * 0.38, "L"), (width * 0.38, "R")):
        is_r = lx > 0
        side = 1 if is_r else -1
        std.rbox(f"drl_eyebrow_{ldir}", (0.220, 0.015, 0.025), (lx, -2.030, 0.760),
                 mat=M["led_white"], parent=root, rot=(0, 0, side * math.radians(-10)), bev=0.002)
    # 2. Main Bumper-Mounted Projector Headlight Pods
    for lx, ldir in ((-width * 0.36, "L"), (width * 0.36, "R")):
        std.rbox(f"main_light_pod_{ldir}", (0.140, 0.060, 0.140), (lx, -1.980, 0.540),
                 mat=M["paint_black"], parent=root, bev=0.010)
        cyl_axis(f"projector_lens_{ldir}", 0.035, 0.020, (lx, -2.010, 0.540),
                 mat=M["led_white"], parent=root, axis="Y", verts=16)

    # 4. Greenhouse & Dual-Tone Obsidian Black Roof
    for px, pdir in ((-width * 0.40, "L"), (width * 0.40, "R")):
        is_r = px > 0
        side = 1 if is_r else -1
        std.rbox(f"xover_a_pillar_{pdir}", (0.065, 0.860, 0.055), (px, -0.460, 1.260),
                 mat=M["paint_black"], parent=root, rot=(math.radians(37), side * math.radians(-8), 0), bev=0.008)
        std.rbox(f"xover_b_pillar_{pdir}", (0.050, 0.120, 0.480), (px, 0.280, 1.300), mat=M["paint_black"], parent=root, bev=0.006)
        std.rbox(f"xover_c_pillar_{pdir}", (0.070, 0.350, 0.480), (px, 1.180, 1.320), mat=M["paint_black"], parent=root, rot=(math.radians(-24), 0, 0), bev=0.010)

    # Front Windshield
    std.rbox("xover_windshield", (width * 0.74, 0.880, 0.012), (0, -0.460, 1.280),
             mat=M["glass_tint"], parent=root, rot=(math.radians(37), 0, 0), bev=0.004)

    # Dual-Tone Obsidian Black Roof
    std.rbox("xover_black_roof", (width * 0.70, 1.620, 0.040), (0, 0.450, 1.585),
             mat=M["paint_black"], parent=root, rot=(math.radians(-2), 0, 0), bev=0.018, seg=3)

    # Silver Anodized Tubular Roof Utility Rails (Left & Right)
    for rx, rdir in ((-width * 0.35, "L"), (width * 0.35, "R")):
        # Front, center, rear stanchions
        for sy in (-0.250, 0.450, 1.150):
            std.rbox(f"rail_stanchion_{rdir}_{sy:.2f}", (0.035, 0.060, 0.060), (rx, sy, 1.615),
                     mat=M["paint_black"], parent=root, bev=0.004)
        # Main tubular rail bar
        cyl_axis(f"roof_rail_bar_{rdir}", 0.018, 1.600, (rx, 0.450, 1.645),
                 mat=M["silver_satin"], parent=root, axis="Y", verts=16, bev=0.003)

    # Side Windows
    for wx, wdir in ((-width * 0.445, "L"), (width * 0.445, "R")):
        is_r = wx > 0
        side = 1 if is_r else -1
        std.rbox(f"xover_side_glass_F_{wdir}", (0.008, 0.740, 0.380), (wx, -0.120, 1.300),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(6), 0), bev=0.003)
        std.rbox(f"xover_side_glass_R_{wdir}", (0.008, 0.800, 0.360), (wx, 0.680, 1.310),
                 mat=M["glass_tint"], parent=root, rot=(0, side * math.radians(6), 0), bev=0.003)

    # Rear Hatch Window & Big Sport Tailgate Spoiler
    std.rbox("xover_hatch_glass", (width * 0.72, 0.620, 0.012), (0, 1.500, 1.400),
             mat=M["glass_tint"], parent=root, rot=(math.radians(-42), 0, 0), bev=0.004)
    std.rbox("xover_tailgate_spoiler", (width * 0.76, 0.320, 0.045), (0, 1.480, 1.615),
             mat=M["paint_black"], parent=root, rot=(math.radians(-5), 0, 0), bev=0.008)
    std.rbox("xover_chmsl", (0.300, 0.012, 0.016), (0, 1.620, 1.615), mat=M["led_red"], parent=root)

    # 5. Rear Tailgate, Cladding, Bumper & Silver Skid Plate
    std.rbox("xover_tailgate_panel", (width * 0.86, 0.320, 0.420), (0, 1.820, 0.940),
             mat=M["paint_crossover"], parent=root, rot=(math.radians(-12), 0, 0), bev=0.035, seg=3)
    # Connected LED Taillight Strip with 3D C-Shape clusters
    for tx, tdir in ((-width * 0.38, "L"), (width * 0.38, "R")):
        is_r = tx > 0
        side = 1 if is_r else -1
        std.rbox(f"xover_taillight_{tdir}", (0.220, 0.040, 0.120), (tx, 1.940, 1.000),
                 mat=M["taillight_lens"], parent=root, rot=(0, 0, side * math.radians(8)), bev=0.006)
        std.rbox(f"xover_led_ribbon_{tdir}", (0.180, 0.005, 0.030), (tx, 1.962, 1.000),
                 mat=M["led_red"], parent=root)
    # Center connecting LED bar
    std.rbox("xover_tail_strip", (width * 0.48, 0.012, 0.018), (0, 1.950, 1.000), mat=M["led_red"], parent=root)

    # Rear Bumper with Rugged Cladding
    std.rbox("xover_rear_bumper", (width * 0.94, 0.400, 0.460), (0, 1.880, 0.560),
             mat=M["paint_crossover"], parent=root, bev=0.045, seg=3)
    std.rbox("xover_rear_cladding", (width * 0.90, 0.320, 0.280), (0, 1.920, 0.380),
             mat=M["cladding"], parent=root, bev=0.025)
    # Rear Silver Satin Skid Plate with Dual Faux Exhaust Diffuser Vents
    std.rbox("rear_skid_plate", (width * 0.58, 0.180, 0.140), (0, 1.960, 0.300),
             mat=M["silver_satin"], parent=root, bev=0.012)
    for ex in (-0.220, 0.220):
        std.rbox(f"faux_exhaust_recess_{ex:.2f}", (0.090, 0.020, 0.045), (ex, 2.040, 0.300),
                 mat=M["steel_dark"], parent=root, bev=0.003)

    # 6. Common Details: Plates, Mirrors, Interior, Wipers
    add_license_plates("xover_hatch", -2.060, 2.010, 0.420, 0.700, M, root)
    add_side_mirrors("xover_hatch", -0.420, 1.080, width, M, root, cap_mat=M["paint_crossover"], has_led=True)
    add_interior_silhouette("xover_hatch", 0.400, 0.760, width, length, M, root)
    add_wipers("xover_hatch", -0.860, 1.020, width, M, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building car_hatch (3 variants)...")
    r_ev = build_modern_compact_electric_hatch(0.0, M)
    r_budget = build_budget_city_hatchback(3.2, M)
    r_xover = build_subcompact_crossover(6.4, M)
    roots = [r_ev, r_budget, r_xover]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total car_hatch tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("car_hatch", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.20)
    elapsed = time.time() - t0
    print(f"FINISHED car_hatch: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
