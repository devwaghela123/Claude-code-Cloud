"""AVITOR Standard Kit: treatment_bed (Tier 4 Salon / Spa / Gym pack, asset #40).
Spa, facial, and massage motorized hydraulic treatment table and aesthetic couch.

Variants:
  - luxury_spa: Dark walnut wood veneer pedestal base with integrated warm ambient under-bed LED glow,
                heated plush memory foam mattress in cream water-resistant PU leather, motorized 3-section
                articulating top with double-welt seam piping, ergonomic articulated face cradle, side arm shelves,
                and docked handheld remote controller.
  - medical_aesthetic: Clean modern medical-aesthetic treatment couch with white epoxy steel frame, twin synchronized
                       telescopic lifting columns, 3-section examination top in anti-microbial slate cyan vinyl with
                       removable facial plug, sanitary examination paper roll dispenser, and dual rocker foot pedal control.
  - traditional_thai: Low solid golden teak wood platform massage table with heavy square legs, lower slatted wooden shelf,
                      firm natural unbleached raw linen mattress, cylindrical head bolster, knee wedge, Royal Thai ruby silk
                      runner with golden embroidery, rolled cotton towels, and herbal compress balls (Luk Pra Kob).

Real dimensions:
  - luxury_spa: ~2080 x 780 x 780 mm (table body 1860 mm + 220 mm face cradle).
  - medical_aesthetic: ~1940 x 720 x 760 mm (table length + paper roll holder).
  - traditional_thai: ~2020 x 880 x 540 mm (spacious low platform bed + head bolster).
  - Benchmarks: Gharieni MLW/MO1 series, Lemi 4 Medical Aesthetic, LEC Pro Salon, Oakworks Spa.

Origin: (0, 0, 0) at floor centre. Front faces -Y (lying / seated person faces -Y, foot end is -Y, head end is +Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=32, bev=0.002, seg=2, cap=True):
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
    # Variant 1: Luxury Spa
    m_walnut = std._principled("wood_walnut_spa", S("#382318"), rough=0.40, noise=0.08)
    m_pu_cream = std._principled("pu_leather_cream", S("#EDE7DC"), rough=0.42, noise=0.03)
    m_bronze_satin = std._principled("bronze_satin", S("#785B3C"), rough=0.25, metal=1.0, noise=0.04)
    m_led_warm = std._principled("led_ambient_underglow", (1.0, 0.82, 0.60), rough=0.2, emis=(1.0, 0.82, 0.58), emis_s=12.0)
    m_chassis_dark = std._principled("chassis_dark_graphite", S("#1C1D1E"), rough=0.45, noise=0.04)

    # Variant 2: Medical Aesthetic
    m_steel_white = std._principled("steel_white_medical", S("#F2F4F4"), rough=0.28, noise=0.02)
    m_vinyl_cyan = std._principled("vinyl_medical_cyan", S("#5A6F7E"), rough=0.35, noise=0.03)
    m_paper_roll = std._principled("paper_roll_crepe", S("#FBFBFA"), rough=0.85)
    m_rubber_grey = std._principled("rubber_pedal_tread", S("#18191B"), rough=0.75)

    # Variant 3: Traditional Thai
    m_teak = std._principled("teak_solid_thai", S("#804C29"), rough=0.48, noise=0.07)
    m_linen_thai = std._principled("linen_natural_thai", S("#D2C6B0"), rough=0.72, noise=0.05)
    m_silk_ruby = std._principled("silk_thai_runner", S("#7C1725"), rough=0.32, coat=0.30)
    m_silk_gold = std._principled("silk_gold_embroidery", S("#D4A84B"), rough=0.28, metal=0.75)
    m_cotton_towel = std._principled("cotton_towel_white", S("#F5F5F0"), rough=0.85)
    m_muslin_herbal = std._principled("muslin_herbal_compress", S("#E8E2D4"), rough=0.70)
    m_jute_string = std._principled("jute_tied_string", S("#9E835E"), rough=0.80)

    # Common metals & plastics
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_aluminum = std._principled("aluminum_satin", S("#B8BBBE"), rough=0.25, metal=0.9, noise=0.03)
    m_plastic_dark = std._principled("plastic_dark_remote", S("#18191A"), rough=0.45, noise=0.05)
    m_btn_blue = std._principled("btn_key_accent", S("#2D72D2"), rough=0.30)

    return dict(
        walnut=m_walnut,
        pu_cream=m_pu_cream,
        bronze_satin=m_bronze_satin,
        led_warm=m_led_warm,
        chassis_dark=m_chassis_dark,
        steel_white=m_steel_white,
        vinyl_cyan=m_vinyl_cyan,
        paper_roll=m_paper_roll,
        rubber_grey=m_rubber_grey,
        teak=m_teak,
        linen_thai=m_linen_thai,
        silk_ruby=m_silk_ruby,
        silk_gold=m_silk_gold,
        cotton_towel=m_cotton_towel,
        muslin_herbal=m_muslin_herbal,
        jute_string=m_jute_string,
        chrome=m_chrome,
        stainless=m_stainless,
        aluminum=m_aluminum,
        plastic_dark=m_plastic_dark,
        btn_blue=m_btn_blue,
    )

# ---------------------------------------------------------------- Variant 1: Luxury Spa
def build_luxury_spa(x_off, M):
    root = std.root("treatment_bed__luxury_spa", loc=(x_off, 0, 0))

    # 1. Recessed Kickplate Plinth with 2700K Ambient LED Underglow
    # Plinth base: 1300 x 520 x 48 mm (Z = 0.000 to 0.048 m)
    std.rbox("plinth_recessed_base", (0.520, 1.300, 0.048), (0, 0, 0.024), mat=M["chassis_dark"], parent=root, bev=0.003)
    # Recessed perimeter LED glow ribbon around underside
    std.rbox("ambient_led_glow_strip", (0.530, 1.310, 0.008), (0, 0, 0.015), mat=M["led_warm"], parent=root)

    # 2. Monolithic Pedestal Base Cabinet in Dark American Walnut Veneer
    # Cabinet body: 1360 x 560 x 360 mm (Z = 0.048 to 0.408 m)
    std.rbox("pedestal_walnut_cabinet", (0.560, 1.360, 0.360), (0, 0, 0.228), mat=M["walnut"], parent=root, bev=0.010)

    # Brushed Bronze Shadow Reveal Trim Groove at Z = 0.228 m
    std.rbox("pedestal_bronze_reveal_band", (0.564, 1.364, 0.012), (0, 0, 0.228), mat=M["bronze_satin"], parent=root, bev=0.002)

    # Flush side utility cabinet doors with recessed vertical finger reveal lines
    for dx in (-0.282, 0.282):
        for dy in (-0.300, 0.300):
            std.rbox(f"door_reveal_{dx}_{dy}", (0.004, 0.540, 0.320), (dx, dy, 0.228), mat=M["bronze_satin"], parent=root, bev=0.001)

    # 3. Dual Heavy-Duty Motorized Telescopic Lift Columns in Brushed Bronze
    # Front column (Y = -0.320) & Rear column (Y = +0.320), Z = 0.408 to 0.585 m
    for ci, cy in enumerate((-0.320, 0.320)):
        # Outer column sleeve
        std.rbox(f"lift_column_outer_{ci}", (0.160, 0.200, 0.177), (0, cy, 0.496), mat=M["bronze_satin"], parent=root, bev=0.004)
        # Inner guide piston
        std.rbox(f"lift_column_piston_{ci}", (0.130, 0.170, 0.040), (0, cy, 0.590), mat=M["aluminum"], parent=root, bev=0.002)

    # 4. Upper Articulating Sub-Frame Carriage
    # Bronze anodized structural carriage: 1780 x 700 x 35 mm (Z = 0.585 to 0.620 m)
    std.rbox("carriage_subframe_chassis", (0.700, 1.780, 0.035), (0, -0.050, 0.602), mat=M["bronze_satin"], parent=root, bev=0.004)

    # 5. Plush 3-Section Memory Foam Mattress in Cream PU Leather
    # Total bed length 1860 mm x width 780 mm x cushion thickness 135 mm

    # Section A: Articulating Backrest (Incline angle = 14° for relaxed lounge position)
    # Pivot point at Y = +0.180 m, extends to Y = +0.880 m (length 700 mm)
    # Center: Y = +0.520 m, Z = 0.705 m
    rot_back = (math.radians(14), 0, 0)
    std.rbox("mattress_backrest_cushion", (0.780, 0.700, 0.135), (0, 0.520, 0.705), mat=M["pu_cream"], parent=root, rot=rot_back, bev=0.022, seg=3)
    # Double-welt edge piping welt around backrest perimeter
    std.rbox("piping_backrest_welt", (0.786, 0.706, 0.012), (0, 0.520, 0.765), mat=M["pu_cream"], parent=root, rot=rot_back, bev=0.004)

    # Section B: Central Pelvic Seat Section (Horizontal at Z = 0.675 m, Y = -0.050 m, length 460 mm)
    std.rbox("mattress_pelvic_cushion", (0.780, 0.460, 0.135), (0, -0.050, 0.675), mat=M["pu_cream"], parent=root, bev=0.022, seg=3)
    std.rbox("piping_pelvic_welt", (0.786, 0.466, 0.012), (0, -0.050, 0.735), mat=M["pu_cream"], parent=root, bev=0.004)

    # Section C: Contoured Legrest Section (Length 700 mm, gentle ergonomic downward contour -4°)
    # Center: Y = -0.630 m, Z = 0.665 m
    rot_leg = (-math.radians(4), 0, 0)
    std.rbox("mattress_legrest_cushion", (0.780, 0.700, 0.135), (0, -0.630, 0.665), mat=M["pu_cream"], parent=root, rot=rot_leg, bev=0.022, seg=3)
    std.rbox("piping_legrest_welt", (0.786, 0.706, 0.012), (0, -0.630, 0.725), mat=M["pu_cream"], parent=root, rot=rot_leg, bev=0.004)

    # 6. Ergonomic Articulated Face Cradle & Headrest
    # Extends beyond head end (Y = +0.880 to +1.140 m)
    # Dual mounting slide rods (Ø16 mm x 220 mm) inserted into carriage receivers
    for rx in (-0.110, 0.110):
        cyl_axis(f"cradle_mount_rod_{rx}", 0.008, 0.220, (rx, 0.960, 0.670), M["bronze_satin"], root, axis="Y", verts=16, bev=0.001)

    # Articulated double-cam quick release tilt clamp block at Y = +1.030 m
    std.rbox("cradle_pivot_clamp_block", (0.280, 0.050, 0.040), (0, 1.030, 0.670), mat=M["bronze_satin"], parent=root, bev=0.003)
    cyl_axis("cradle_cam_lever_knob", 0.009, 0.050, (0.150, 1.030, 0.670), M["bronze_satin"], root, axis="X", verts=16)

    # U-Shaped Crescent Face Cradle Cushion (Plush PU cream foam with central breathing aperture)
    # Center around Y = +1.060 m, Z = 0.780 m, inclined at +14° to match backrest slope
    z_fc = 0.770
    std.rbox("face_cradle_left_pad", (0.075, 0.200, 0.070), (-0.080, 1.060, z_fc), mat=M["pu_cream"], parent=root, rot=rot_back, bev=0.018, seg=3)
    std.rbox("face_cradle_right_pad", (0.075, 0.200, 0.070), (0.080, 1.060, z_fc), mat=M["pu_cream"], parent=root, rot=rot_back, bev=0.018, seg=3)
    std.rbox("face_cradle_arch_pad", (0.160, 0.075, 0.070), (0.000, 1.135, z_fc + 0.020), mat=M["pu_cream"], parent=root, rot=rot_back, bev=0.018, seg=3)

    # 7. Side Floating Arm Shelves
    # Padded cream PU armrests on cantilever bronze arms (Y = +0.250 m, X = ±0.435 m)
    for sx, dir_x in ((-0.435, -1), (0.435, 1)):
        # Cantilever support arm
        std.rbox(f"arm_shelf_bracket_{dir_x}", (0.080, 0.035, 0.025), (sx - 0.040 * dir_x, 0.250, 0.620), mat=M["bronze_satin"], parent=root, bev=0.002)
        # Padded arm shelf cushion: 130 x 380 x 40 mm
        std.rbox(f"arm_shelf_cushion_{dir_x}", (0.130, 0.380, 0.040), (sx, 0.250, 0.640), mat=M["pu_cream"], parent=root, bev=0.012, seg=2)

    # 8. Docked Hand Remote Controller
    # Mounted on magnetic dock on pedestal side (-X)
    std.rbox("remote_magnetic_dock", (0.015, 0.060, 0.100), (-0.288, 0.000, 0.320), mat=M["chassis_dark"], parent=root, bev=0.002)
    std.rbox("remote_wand_body", (0.022, 0.052, 0.140), (-0.302, 0.000, 0.320), mat=M["plastic_dark"], parent=root, bev=0.004)
    # Control buttons on remote face
    for bi, bz in enumerate((-0.035, -0.010, 0.015, 0.040)):
        cyl_axis(f"remote_btn_{bi}", 0.007, 0.004, (-0.315, 0.000, 0.320 + bz), M["btn_blue"] if bi == 0 else M["aluminum"], root, axis="X", verts=12)

    # Coiled spiral cable drop to pedestal base
    for ci in range(10):
        std.torus(f"remote_coil_{ci}", 0.012, 0.002, (-0.298, 0.000, 0.220 - ci * 0.015), mat=M["chassis_dark"], parent=root, major=16, minor=6)

    # Power Port
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.240, 0.250, 0.030)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: Medical Aesthetic
def build_medical_aesthetic(x_off, M):
    root = std.root("treatment_bed__medical_aesthetic", loc=(x_off, 0, 0))

    # 1. Clinical Epoxy White Tubular Steel Chassis Base
    # Lower H-frame chassis: 1320 x 580 x 50 mm (Z = 0.020 to 0.070 m)
    # Longitudinal tubular rails
    for sx in (-0.260, 0.260):
        std.rbox(f"chassis_long_rail_{sx}", (0.050, 1.280, 0.040), (sx, 0, 0.045), mat=M["steel_white"], parent=root, bev=0.004)
        # Non-marking rubber leveling foot glides
        for fy in (-0.600, 0.600):
            cyl_axis(f"level_foot_{sx}_{fy}", 0.028, 0.016, (sx, fy, 0.012), M["rubber_grey"], root, axis="Z", verts=16, bev=0.002)

    # Cross structural ties
    for cy in (-0.360, 0.360):
        std.rbox(f"chassis_cross_tie_{cy}", (0.520, 0.050, 0.040), (0, cy, 0.045), mat=M["steel_white"], parent=root, bev=0.004)

    # 2. Dual Synchronized Telescopic Lifting Columns in Epoxy White & Stainless
    for ci, cy in enumerate((-0.300, 0.300)):
        # Lower rectangular telescopic column tube (120 x 90 mm)
        std.rbox(f"column_lower_box_{ci}", (0.120, 0.160, 0.280), (0, cy, 0.205), mat=M["steel_white"], parent=root, bev=0.004)
        # Upper inner stainless telescopic piston (100 x 70 mm)
        std.rbox(f"column_inner_piston_{ci}", (0.100, 0.130, 0.260), (0, cy, 0.445), mat=M["stainless"], parent=root, bev=0.003)
        # Stainless collar ring
        std.rbox(f"column_collar_{ci}", (0.126, 0.166, 0.015), (0, cy, 0.345), mat=M["stainless"], parent=root, bev=0.002)

    # Stainless cross-stabilizer diagonal rods
    cyl_axis("scissor_brace_1", 0.009, 0.650, (0, 0, 0.345), M["stainless"], root, rot=(math.radians(65), 0, 0), verts=16)
    cyl_axis("scissor_brace_2", 0.009, 0.650, (0, 0, 0.345), M["stainless"], root, rot=(-math.radians(65), 0, 0), verts=16)

    # 3. Upper Steel Carriage Bed Frame (1700 x 660 x 35 mm, Z = 0.575 to 0.610 m)
    std.rbox("medical_upper_carriage", (0.660, 1.700, 0.035), (0, -0.040, 0.592), mat=M["steel_white"], parent=root, bev=0.004)

    # 4. 3-Section Seamless Medical Vinyl Examination Mattress in Slate Cyan
    # Total bed length 1880 mm x width 720 mm x cushion thickness 105 mm

    # Section A: Cosmetic Examination Backrest (inclined at 24° for facial / aesthetic inspection)
    # Center: Y = +0.500 m, Z = 0.725 m, length 700 mm
    rot_med_back = (math.radians(24), 0, 0)
    std.rbox("medical_backrest_cushion", (0.720, 0.700, 0.105), (0, 0.500, 0.725), mat=M["vinyl_cyan"], parent=root, rot=rot_med_back, bev=0.018, seg=3)

    # Removable Oval Facial Breathing Hole Plug on Backrest (at Y = +0.700 m on slope)
    z_plug = 0.725 + 0.200 * math.sin(math.radians(24))
    y_plug = 0.500 + 0.200 * math.cos(math.radians(24))
    std.rbox("facial_aperture_plug", (0.140, 0.200, 0.020), (0, y_plug, z_plug + 0.045), mat=M["vinyl_cyan"], parent=root, rot=rot_med_back, bev=0.008, seg=2)

    # Section B: Middle Pelvic Seat Section (Horizontal at Z = 0.655 m, length 460 mm)
    std.rbox("medical_seat_cushion", (0.720, 0.460, 0.105), (0, -0.050, 0.655), mat=M["vinyl_cyan"], parent=root, bev=0.018, seg=3)

    # Section C: Legrest Section (Length 680 mm, slight decline -5°)
    rot_med_leg = (-math.radians(5), 0, 0)
    std.rbox("medical_leg_cushion", (0.720, 0.680, 0.105), (0, -0.620, 0.640), mat=M["vinyl_cyan"], parent=root, rot=rot_med_leg, bev=0.018, seg=3)

    # 5. Sanitary Examination Paper Roll Holder & Dispenser
    # Mounted at head end (+Y = 0.860 to 0.980 m)
    for bx in (-0.310, 0.310):
        # Stainless bracket extension
        std.rbox(f"paper_bracket_{bx}", (0.015, 0.120, 0.060), (bx, 0.880, 0.600), mat=M["stainless"], parent=root, bev=0.002)

    # Cross spindle rod (Ø18 mm x 640 mm)
    cyl_axis("paper_roll_spindle", 0.009, 0.640, (0, 0.920, 0.600), M["stainless"], root, axis="X", verts=16)

    # Sanitary White Crepe Paper Roll (Ø110 mm x 500 mm wide roll)
    cyl_axis("sanitary_paper_roll", 0.055, 0.500, (0, 0.920, 0.600), M["paper_roll"], root, axis="X", verts=24, bev=0.003)

    # Stainless paper tear-off guide bar
    std.rbox("paper_tear_bar", (0.540, 0.012, 0.020), (0, 0.865, 0.635), mat=M["stainless"], parent=root, bev=0.001)

    # 6. Aesthetician Push-Button Hand Controller (clipped to carriage rail)
    std.rbox("medical_hand_remote", (0.020, 0.050, 0.140), (-0.355, 0.100, 0.590), mat=M["steel_white"], parent=root, bev=0.003)
    for bi, bz in enumerate((-0.040, -0.015, 0.010, 0.035)):
        cyl_axis(f"med_remote_btn_{bi}", 0.006, 0.004, (-0.366, 0.100, 0.590 + bz), M["btn_blue"] if bi % 2 == 0 else M["plastic_dark"], root, axis="X", verts=12)

    # 7. Heavy-Duty Dual Rocker Foot Control Pedal Box (on floor at +X side)
    std.rbox("foot_pedal_box", (0.180, 0.240, 0.045), (0.420, 0.000, 0.025), mat=M["steel_white"], parent=root, bev=0.004)
    for pi, py in enumerate((-0.060, 0.060)):
        # Rocker pedal with textured non-slip rubber tread
        std.rbox(f"foot_rocker_pedal_{pi}", (0.140, 0.080, 0.018), (0.420, py, 0.052), mat=M["rubber_grey"], parent=root,
                 rot=(math.radians(8 * (1 if pi == 0 else -1)), 0, 0), bev=0.002)

    # Heavy black foot pedal umbilical cable running to base
    cyl_axis("pedal_cable_run", 0.006, 0.180, (0.330, 0.000, 0.010), M["chassis_dark"], root, axis="X", verts=12)

    # Power Port
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.000, 0.360, 0.035)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 3: Traditional Thai
def build_traditional_thai(x_off, M):
    root = std.root("treatment_bed__traditional_thai", loc=(x_off, 0, 0))

    # 1. Solid Golden Teak Wood Platform Base
    # Authentic low massage table: 2020 x 880 x 480 mm total height

    # 4 Solid Teak Corner Legs (85 x 85 mm x 340 mm high, Z = 0.000 to 0.340 m)
    for lx in (-0.390, 0.390):
        for ly in (-0.920, 0.920):
            std.rbox(f"teak_leg_{lx}_{ly}", (0.085, 0.085, 0.340), (lx, ly, 0.170), mat=M["teak"], parent=root, bev=0.005)

    # 4 Heavy Mortise-and-Tenon Apron Rails (110 mm high x 32 mm thick, Z = 0.230 to 0.340 m)
    # Longitudinal side aprons
    for ax in (-0.390, 0.390):
        std.rbox(f"apron_rail_long_{ax}", (0.032, 1.755, 0.110), (ax, 0, 0.285), mat=M["teak"], parent=root, bev=0.004)
    # Head & foot cross aprons
    for ay in (-0.920, 0.920):
        std.rbox(f"apron_rail_cross_{ay}", (0.695, 0.032, 0.110), (0, ay, 0.285), mat=M["teak"], parent=root, bev=0.004)

    # Lower Teak Slatted Storage Shelf Tier (Z = 0.115 m)
    # Side runner support rails
    for rx in (-0.370, 0.370):
        std.rbox(f"shelf_runner_{rx}", (0.030, 1.750, 0.025), (rx, 0, 0.105), mat=M["teak"], parent=root, bev=0.002)
    # 9 Solid teak slats spaced 180 mm apart along Y
    for si in range(9):
        sy = -0.720 + si * 0.180
        std.rbox(f"teak_slat_{si}", (0.710, 0.055, 0.018), (0, sy, 0.120), mat=M["teak"], parent=root, bev=0.002)

    # Solid Teak Platform Bedboard Deck (2000 x 860 x 24 mm, Z = 0.340 to 0.364 m)
    std.rbox("teak_platform_deck", (0.860, 2.000, 0.024), (0, 0, 0.352), mat=M["teak"], parent=root, bev=0.004)

    # 2. Firm Multi-Layer Kapok & Foam Mattress in Unbleached Natural Raw Linen
    # Mattress: 1940 x 820 x 115 mm (Z = 0.364 to 0.479 m)
    std.rbox("linen_mattress_cushion", (0.820, 1.940, 0.115), (0, 0, 0.422), mat=M["linen_thai"], parent=root, bev=0.020, seg=3)

    # 3. Authentic Traditional Thai Head & Leg Bolsters
    # Cylindrical Head Bolster (Ø150 mm x 740 mm long) lying at head end (Y = +0.740 m, Z = 0.540 m)
    cyl_axis("head_bolster_cylinder", 0.075, 0.740, (0, 0.740, 0.540), M["linen_thai"], root, axis="X", verts=24, bev=0.008)
    # Bolster fabric end pleat caps
    for bx in (-0.372, 0.372):
        cyl_axis(f"bolster_end_cap_{bx}", 0.072, 0.006, (bx, 0.740, 0.540), M["silk_ruby"], root, axis="X", verts=24, bev=0.001)

    # Contoured Knee & Leg Support Wedge Cushion (360 x 740 x 130 mm at Y = -0.280 m, Z = 0.525 m)
    std.rbox("leg_support_wedge", (0.740, 0.360, 0.110), (0, -0.280, 0.520), mat=M["linen_thai"], parent=root, bev=0.015, seg=2)

    # 4. Royal Thai Ruby Silk Runner Scarf with Gold Embroidered Borders
    # Draped across foot of bed (Y = -0.620 to -0.860 m, length 240 mm)
    # Top horizontal draped runner: 830 x 240 x 6 mm at Z = 0.481 m
    std.rbox("silk_runner_top", (0.830, 0.240, 0.006), (0, -0.740, 0.481), mat=M["silk_ruby"], parent=root, bev=0.001)

    # Side drop flaps hanging down over the bed edges
    for dx, dir_x in ((-0.418, -1), (0.418, 1)):
        std.rbox(f"silk_runner_drop_{dir_x}", (0.006, 0.240, 0.130), (dx, -0.740, 0.415), mat=M["silk_ruby"], parent=root, bev=0.001)

    # Gold embroidered edge piping borders along front and back of runner
    for gy in (-0.858, -0.622):
        std.rbox(f"silk_gold_trim_{gy}", (0.834, 0.008, 0.008), (0, gy, 0.482), mat=M["silk_gold"], parent=root, bev=0.001)

    # 5. Lower Shelf Spa Accessories: Rolled Towels & Herbal Compress Balls
    # 3 Rolled Plush White Cotton Spa Towels stacked on lower teak shelf (Ø80 x 260 mm at X = +0.200 m)
    cyl_axis("rolled_towel_1", 0.040, 0.260, (0.200, -0.300, 0.165), M["cotton_towel"], root, axis="Y", verts=16, bev=0.004)
    cyl_axis("rolled_towel_2", 0.040, 0.260, (0.280, -0.300, 0.165), M["cotton_towel"], root, axis="Y", verts=16, bev=0.004)
    cyl_axis("rolled_towel_3", 0.040, 0.260, (0.240, -0.300, 0.235), M["cotton_towel"], root, axis="Y", verts=16, bev=0.004)

    # Handcrafted Teak Tray for Herbal Compresses (Luk Pra Kob) at X = -0.180 m, Y = 0.200 m
    std.rbox("herbal_tray_base", (0.240, 0.320, 0.018), (-0.180, 0.200, 0.138), mat=M["teak"], parent=root, bev=0.002)
    for ty in (-0.040, 0.040):
        # Herbal compress ball: Muslin herb sphere (Ø80 mm) + tied handle neck
        h_loc = (-0.180, 0.200 + ty, 0.182)
        cyl_axis(f"herbal_ball_sphere_{ty}", 0.040, 0.075, h_loc, M["muslin_herbal"], root, axis="Z", verts=20, bev=0.006)
        # Tied handle neck cylinder rising up
        cyl_axis(f"herbal_handle_{ty}", 0.012, 0.055, (-0.180, 0.200 + ty, 0.235), M["muslin_herbal"], root, axis="Z", verts=12, bev=0.002)
        # Jute string tie ring
        std.torus(f"herbal_jute_ring_{ty}", 0.013, 0.0025, (-0.180, 0.200 + ty, 0.215), mat=M["jute_string"], parent=root, major=16, minor=6)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building treatment_bed (3 variants)...")
    r_luxury  = build_luxury_spa(0.0, M)
    r_medical = build_medical_aesthetic(1.1, M)
    r_thai    = build_traditional_thai(2.2, M)
    roots = [r_luxury, r_medical, r_thai]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total treatment_bed tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("treatment_bed", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.20)
    elapsed = time.time() - t0
    print(f"FINISHED treatment_bed: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
