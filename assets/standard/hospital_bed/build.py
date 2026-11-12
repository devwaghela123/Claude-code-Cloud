"""AVITOR Standard Kit: hospital_bed (Tier 4 / Healthcare Pack, asset #79).
Multi-segment electric ICU profiling beds, manual crank general ward beds, and pediatric crib beds.

Variants:
  - electric_icu_multisection: Advanced 4-section electric ICU profiling bed with articulating mattress deck
                               (Trendelenburg & cardiac chair positioning), split 4-piece collapsible antimicrobial
                               safety side rails with membrane control buttons, handheld digital pendant, dual telescopic
                               actuator columns, central braking castors with pedal bar, corner bumper rollers, dual CPR
                               quick-release levers, molded ABS head/footboards, and corner telescopic stainless IV pole.
  - manual_general_ward: Sturdy crank-operated hospital recovery bed with chrome fold-away twin screw hand cranks,
                         epoxy powder-coated tubular steel frame, stainless steel head/footboard arches with warm oak
                         laminate inserts, full-length folding collapsible chrome side rails, 125 mm diagonal-locking
                         swivel castors, drainage catheter bag hooks, and hygienic waterproof vinyl mattress.
  - pediatric_crib_bed: Hospital pediatric crib / recovery cot with full-height vertical safety drop-sides (55 mm bar
                        spacing child entrapment safety compliance), twin spring-loaded childproof latches, epoxy-coated
                        tubular frame in medical clean white with pastel teal accents, transparent acrylic view panels at
                        head/foot, 100 mm hospital castors with toe brakes, and waterproof pediatric mattress.

Real dimensions:
  - electric_icu_multisection: ~2180 x 1020 x 500-1850 mm (deck height 500 mm, IV pole height 1850 mm).
  - manual_general_ward: ~2120 x 980 x 600-1050 mm.
  - pediatric_crib_bed: ~1500 x 850 x 1350 mm.
  - IEC 60601-2-52 / EN 60601-1 / Hill-Rom / Stryker / Paramount Bed standards.

Origin: (0, 0, 0) at floor level under bed center. Front (foot of bed) faces -Y, head of bed at +Y.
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
    # Medical Plastics & Coatings
    m_abs_white = std._principled("medical_abs_white", S("#F4F6F7"), rough=0.25, noise=0.01)
    m_chassis_grey = std._principled("medical_chassis_grey", S("#ECEFF1"), rough=0.35, noise=0.02)
    m_pediatric_teal = std._principled("pediatric_teal_accent", S("#00897B"), rough=0.30, noise=0.02)
    m_hospital_blue = std._principled("hospital_accent_blue", S("#0277BD"), rough=0.28, noise=0.01)

    # Metals
    m_ss_satin = std._principled("stainless_steel_satin", S("#CBD0D4"), rough=0.22, metal=1.0, noise=0.02)
    m_chrome = std._principled("chrome_plated_bright", S("#E6EAED"), rough=0.08, metal=1.0)
    m_steel_dark = std._principled("steel_chassis_dark", S("#455A64"), rough=0.38, metal=0.7)

    # Mattresses & Textiles
    m_mattress_blue = std._principled("mattress_medical_blue", S("#1E3F66"), rough=0.48, noise=0.03)
    m_mattress_mint = std._principled("mattress_pediatric_mint", S("#80CBC4"), rough=0.42, noise=0.02)

    # Laminates & Transparents
    m_laminate_oak = std._principled("laminate_hospital_oak", S("#C49A62"), rough=0.38, noise=0.05)
    m_acrylic_clear = std._principled("acrylic_view_panel", (0.94, 0.96, 0.96), rough=0.06, trans=0.92, ior=1.49)

    # Functional Indicators
    m_cpr_red = std._principled("cpr_lever_red", S("#D32F2F"), rough=0.30)
    m_brake_green = std._principled("brake_pedal_green", S("#2E7D32"), rough=0.35)
    m_rubber_castor = std._principled("rubber_castor_grey", S("#37474F"), rough=0.55)
    m_screen_lcd = std._principled("pendant_lcd_screen", S("#0D47A1"), rough=0.20, emis=S("#1976D2"), emis_s=1.5)
    m_button_pad = std._principled("membrane_keypad", S("#546E7A"), rough=0.35)

    return {
        "abs_white": m_abs_white,
        "chassis_grey": m_chassis_grey,
        "teal": m_pediatric_teal,
        "hospital_blue": m_hospital_blue,
        "ss_satin": m_ss_satin,
        "chrome": m_chrome,
        "steel_dark": m_steel_dark,
        "mattress_blue": m_mattress_blue,
        "mattress_mint": m_mattress_mint,
        "laminate_oak": m_laminate_oak,
        "acrylic_clear": m_acrylic_clear,
        "cpr_red": m_cpr_red,
        "brake_green": m_brake_green,
        "rubber_castor": m_rubber_castor,
        "screen_lcd": m_screen_lcd,
        "button_pad": m_button_pad,
    }

# ---------------------------------------------------------------- Variant 1: electric_icu_multisection
def build_electric_icu_multisection(x_offset, M):
    """Multi-segment electric ICU profiling bed with split collapsible rails and IV pole."""
    root = bpy.data.objects.new("electric_icu_multisection", None)
    bpy.context.scene.collection.objects.link(root)
    root.location.x = x_offset

    # 1. Base Carriage Chassis (1800 x 860 x 140 mm, Z = 0.080 to 0.220 m)
    std.rbox("icu_base_shroud", (0.860, 1.800, 0.120), (0, 0, 0.150), mat=M["abs_white"], parent=root, bev=0.015)
    std.rbox("icu_chassis_keel", (0.340, 1.680, 0.060), (0, 0, 0.090), mat=M["steel_dark"], parent=root, bev=0.005)

    # 2. Four Dual-Wheel 150mm Antistatic Hospital Castors with Central Brake Pedals
    castor_pts = [
        (-0.360, -0.780), (0.360, -0.780),
        (-0.360, 0.780), (0.360, 0.780)
    ]
    for ci, (cx, cy) in enumerate(castor_pts):
        # Swivel fork collar
        cyl_axis(f"castor_collar_{ci}", 0.040, 0.060, (cx, cy, 0.120), M["ss_satin"], root, axis="Z", verts=16)
        # Dual wheels (Ø150 mm = r 0.075 m, width 0.024 m each, spaced 0.030 m)
        for w_side, wx in [(-1, cx - 0.022), (1, cx + 0.022)]:
            cyl_axis(f"wheel_{ci}_{w_side}", 0.075, 0.024, (wx, cy, 0.075), M["rubber_castor"], root, axis="X", verts=22, bev=0.003)
            cyl_axis(f"wheel_hub_{ci}_{w_side}", 0.038, 0.026, (wx, cy, 0.075), M["abs_white"], root, axis="X", verts=16)

    # Central braking pedal bars (at foot end and side)
    cyl_axis("brake_pedal_bar_foot", 0.012, 0.600, (0, -0.870, 0.075), M["brake_green"], root, axis="X", verts=14)
    std.rbox("brake_pedal_foot_pad", (0.100, 0.040, 0.015), (0, -0.880, 0.080), mat=M["brake_green"], parent=root, bev=0.002)

    # 3. Corner Protective Rubber Bumpers (Ø120 mm horizontal rollers at 4 corners)
    bumper_pts = [(-0.470, -0.980), (0.470, -0.980), (-0.470, 0.980), (0.470, 0.980)]
    for bi, (bx, by) in enumerate(bumper_pts):
        cyl_axis(f"corner_bumper_{bi}", 0.060, 0.040, (bx, by, 0.230), M["rubber_castor"], root, axis="Z", verts=20, bev=0.005)
        cyl_axis(f"corner_bumper_pin_{bi}", 0.012, 0.055, (bx, by, 0.230), M["ss_satin"], root, axis="Z", verts=12)

    # 4. Dual Telescopic Heavy-Duty Linear Actuator Lifting Columns
    for col_i, col_y in enumerate([-0.420, 0.420]):
        # Outer lower stage
        std.rbox(f"actuator_col_lower_{col_i}", (0.160, 0.160, 0.240), (0, col_y, 0.310), mat=M["ss_satin"], parent=root, bev=0.005)
        # Inner upper stage
        std.rbox(f"actuator_col_upper_{col_i}", (0.130, 0.130, 0.220), (0, col_y, 0.440), mat=M["chrome"], parent=root, bev=0.004)

    # 5. Articulated Mattress Deck (4 Profiling Sections in Cardiac Chair / Fowler Position)
    # Intermediate sub-frame connecting actuator columns
    std.rbox("subframe_longeron_l", (0.040, 1.840, 0.050), (-0.420, 0, 0.500), mat=M["steel_dark"], parent=root, bev=0.003)
    std.rbox("subframe_longeron_r", (0.040, 1.840, 0.050), (0.420, 0, 0.500), mat=M["steel_dark"], parent=root, bev=0.003)

    # Section A: Seat Section (Fixed, horizontal, Y = -0.120 to +0.100 m)
    std.rbox("deck_seat_plate", (0.900, 0.220, 0.025), (0, -0.010, 0.525), mat=M["abs_white"], parent=root, bev=0.004)
    std.rbox("cushion_seat", (0.880, 0.210, 0.140), (0, -0.010, 0.605), mat=M["mattress_blue"], parent=root, bev=0.012)

    # Section B: Backrest Section (Articulated, elevated +32° angle, pivots at Y = +0.100 m)
    # Headrest extends from Y = 0.100 to approx Y = 0.820 m
    # Center of backrest ~ (0, 0.420, 0.690) with rotation +32 deg around X
    ang_back = math.radians(30)
    bm_back = std.rbox("deck_backrest_plate", (0.900, 0.740, 0.025), (0, 0.420, 0.690), mat=M["abs_white"], parent=root, bev=0.005)
    bm_back.rotation_euler = (-ang_back, 0, 0)

    bm_cush_back = std.rbox("cushion_backrest", (0.880, 0.720, 0.140), (0, 0.450, 0.750), mat=M["mattress_blue"], parent=root, bev=0.015)
    bm_cush_back.rotation_euler = (-ang_back, 0, 0)

    # CPR Quick-Release Red Levers (on both sides under backrest pivot)
    for cpr_side, cpr_x in [(-1, -0.470), (1, 0.470)]:
        std.rbox(f"cpr_lever_mount_{cpr_side}", (0.020, 0.080, 0.040), (cpr_x, 0.180, 0.520), mat=M["steel_dark"], parent=root, bev=0.002)
        cyl_axis(f"cpr_handle_{cpr_side}", 0.012, 0.090, (cpr_x + cpr_side * 0.025, 0.180, 0.510), M["cpr_red"], root, axis="Y", verts=14, bev=0.002)

    # Section C: Thigh Section (Elevated +18° angle, pivots at Y = -0.120 m to Y = -0.500 m)
    ang_thigh = math.radians(-18)
    bm_thigh = std.rbox("deck_thigh_plate", (0.900, 0.400, 0.025), (0, -0.310, 0.580), mat=M["abs_white"], parent=root, bev=0.004)
    bm_thigh.rotation_euler = (-ang_thigh, 0, 0)

    bm_cush_thigh = std.rbox("cushion_thigh", (0.880, 0.380, 0.140), (0, -0.310, 0.650), mat=M["mattress_blue"], parent=root, bev=0.014)
    bm_cush_thigh.rotation_euler = (-ang_thigh, 0, 0)

    # Section D: Calf / Foot Section (Angled down -10°, from Y = -0.500 m to Y = -0.980 m)
    ang_calf = math.radians(10)
    bm_calf = std.rbox("deck_calf_plate", (0.900, 0.480, 0.025), (0, -0.730, 0.605), mat=M["abs_white"], parent=root, bev=0.004)
    bm_calf.rotation_euler = (-ang_calf, 0, 0)

    bm_cush_calf = std.rbox("cushion_calf", (0.880, 0.460, 0.140), (0, -0.730, 0.680), mat=M["mattress_blue"], parent=root, bev=0.014)
    bm_cush_calf.rotation_euler = (-ang_calf, 0, 0)

    # 6. Split Collapsible 4-Piece Antimicrobial Safety Side Rails
    # Head-end side rails (mounted to inclined backrest, left and right)
    for hr_side, hr_x in [(-1, -0.490), (1, 0.490)]:
        rail_h = std.rbox(f"siderail_head_{hr_side}", (0.035, 0.550, 0.300), (hr_x, 0.450, 0.920), mat=M["abs_white"], parent=root, bev=0.012)
        rail_h.rotation_euler = (-ang_back, 0, 0)
        # Integrated membrane nurse touch control panel on exterior face
        std.rbox(f"membrane_panel_head_{hr_side}", (0.004, 0.220, 0.090), (hr_x + hr_side * 0.018, 0.460, 0.920), mat=M["button_pad"], parent=root, bev=0.002)

    # Foot-end side rails (mounted to frame, left and right)
    for fr_side, fr_x in [(-1, -0.490), (1, 0.490)]:
        std.rbox(f"siderail_foot_{fr_side}", (0.035, 0.580, 0.280), (fr_x, -0.520, 0.820), mat=M["abs_white"], parent=root, bev=0.012)
        # Release handle latch
        std.rbox(f"rail_latch_foot_{fr_side}", (0.012, 0.090, 0.035), (fr_x + fr_side * 0.018, -0.520, 0.720), mat=M["hospital_blue"], parent=root, bev=0.002)

    # 7. Removable Molded Polypropylene Headboard and Footboard
    # Headboard (at Y = +1.020 m, 980 x 50 x 520 mm, with curved push handle cutout)
    std.rbox("headboard_panel", (0.980, 0.050, 0.500), (0, 1.020, 0.850), mat=M["abs_white"], parent=root, bev=0.018)
    std.rbox("headboard_handle_slot", (0.340, 0.060, 0.055), (0, 1.020, 1.040), mat=M["chassis_grey"], parent=root, bev=0.010)
    std.rbox("headboard_accent_trim", (0.960, 0.054, 0.040), (0, 1.020, 0.880), mat=M["hospital_blue"], parent=root, bev=0.004)

    # Footboard (at Y = -1.020 m, 980 x 50 x 440 mm, with nurse clinical touchscreen / info panel)
    std.rbox("footboard_panel", (0.980, 0.050, 0.440), (0, -1.020, 0.820), mat=M["abs_white"], parent=root, bev=0.018)
    std.rbox("footboard_handle_slot", (0.340, 0.060, 0.055), (0, -1.020, 0.980), mat=M["chassis_grey"], parent=root, bev=0.010)
    std.rbox("footboard_nurse_console", (0.280, 0.015, 0.160), (0, -1.048, 0.820), mat=M["screen_lcd"], parent=root, bev=0.004)

    # 8. Handheld Digital Pendant Controller with Flexible Cord (hanging on right rail)
    std.rbox("pendant_handset", (0.030, 0.080, 0.160), (0.520, 0.200, 0.840), mat=M["abs_white"], parent=root, bev=0.006)
    std.rbox("pendant_display", (0.004, 0.060, 0.050), (0.536, 0.200, 0.880), mat=M["screen_lcd"], parent=root, bev=0.002)
    std.rbox("pendant_keypad", (0.004, 0.060, 0.065), (0.536, 0.200, 0.810), mat=M["button_pad"], parent=root, bev=0.002)

    # 9. Corner Telescopic Stainless IV Pole with 4 Ram's Horn Hooks (at Head Left Corner)
    cyl_axis("iv_socket_clamp", 0.024, 0.090, (-0.460, 0.980, 0.550), M["ss_satin"], root, axis="Z", verts=16)
    cyl_axis("iv_pole_lower", 0.014, 0.800, (-0.460, 0.980, 0.950), M["ss_satin"], root, axis="Z", verts=16)
    cyl_axis("iv_pole_clamp_collar", 0.020, 0.035, (-0.460, 0.980, 1.350), M["hospital_blue"], root, axis="Z", verts=16)
    cyl_axis("iv_pole_upper", 0.010, 0.520, (-0.460, 0.980, 1.610), M["chrome"], root, axis="Z", verts=14)

    # 4 Chrome Ram's Horn IV bag hooks at top (Z = 1.850 m)
    for hi, rot_h in enumerate([0, math.pi / 2, math.pi, 3 * math.pi / 2]):
        hk_dx = 0.090 * math.cos(rot_h)
        hk_dy = 0.090 * math.sin(rot_h)
        cyl_axis(f"iv_hook_arm_{hi}", 0.004, 0.090, (-0.460 + hk_dx / 2, 0.980 + hk_dy / 2, 1.840), M["chrome"], root, rot=(0, math.pi / 2, rot_h), verts=10)
        cyl_axis(f"iv_hook_tip_{hi}", 0.004, 0.035, (-0.460 + hk_dx, 0.980 + hk_dy, 1.855), M["chrome"], root, axis="Z", verts=10)

    return root

# ---------------------------------------------------------------- Variant 2: manual_general_ward
def build_manual_general_ward(x_offset, M):
    """Crank-operated general ward hospital bed with stainless arch ends and folding side rails."""
    root = bpy.data.objects.new("manual_general_ward", None)
    bpy.context.scene.collection.objects.link(root)
    root.location.x = x_offset

    # 1. Main Tubular Chassis (2080 x 940 x 50 mm, Z = 0.520 m)
    # Longitudinal square tubes (40x40 mm)
    std.rbox("ward_chassis_rail_l", (0.040, 2.060, 0.040), (-0.440, 0, 0.520), mat=M["chassis_grey"], parent=root, bev=0.003)
    std.rbox("ward_chassis_rail_r", (0.040, 2.060, 0.040), (0.440, 0, 0.520), mat=M["chassis_grey"], parent=root, bev=0.003)
    # Crossbars
    for ci, cy in enumerate([-0.980, -0.350, 0.350, 0.980]):
        std.rbox(f"ward_chassis_cross_{ci}", (0.840, 0.040, 0.040), (0, cy, 0.520), mat=M["chassis_grey"], parent=root, bev=0.003)

    # 2. Four Legs and 125mm Diagonal-Locking Castors
    leg_pts = [(-0.430, -0.960), (0.430, -0.960), (-0.430, 0.960), (0.430, 0.960)]
    for li, (lx, ly) in enumerate(leg_pts):
        # Tubular steel leg (40x40 mm) from Z = 0.120 to 0.500 m
        std.rbox(f"ward_leg_{li}", (0.040, 0.040, 0.380), (lx, ly, 0.310), mat=M["chassis_grey"], parent=root, bev=0.003)
        # Swivel castor assembly (125 mm wheel = r 0.0625 m)
        cyl_axis(f"ward_castor_swivel_{li}", 0.030, 0.050, (lx, ly, 0.100), M["ss_satin"], root, axis="Z", verts=16)
        cyl_axis(f"ward_castor_wheel_{li}", 0.0625, 0.032, (lx, ly, 0.0625), M["rubber_castor"], root, axis="X", verts=22, bev=0.003)
        # Brake pedal tab on castor
        std.rbox(f"ward_castor_brake_{li}", (0.025, 0.060, 0.012), (lx, ly - 0.045, 0.070), mat=M["steel_dark"], parent=root, bev=0.002)

    # Lower longitudinal stretcher cross-bracing
    std.rbox("ward_brace_long_l", (0.030, 1.880, 0.030), (-0.430, 0, 0.220), mat=M["chassis_grey"], parent=root, bev=0.002)
    std.rbox("ward_brace_long_r", (0.030, 1.880, 0.030), (0.430, 0, 0.220), mat=M["chassis_grey"], parent=root, bev=0.002)

    # 3. Slatted Perforated Steel Mattress Deck
    std.rbox("ward_deck_platform", (0.880, 1.980, 0.015), (0, 0, 0.545), mat=M["chassis_grey"], parent=root, bev=0.002)
    # Mattress (1960 x 880 x 140 mm, Z = 0.550 to 0.690 m)
    std.rbox("ward_mattress_core", (0.880, 1.960, 0.140), (0, 0, 0.620), mat=M["mattress_blue"], parent=root, bev=0.018)
    # Bound edge welt seam along top perimeter
    std.rbox("ward_mattress_welt", (0.890, 1.970, 0.012), (0, 0, 0.686), mat=M["mattress_blue"], parent=root, bev=0.003)

    # 4. Stainless Steel Tubular Arch Headboard and Footboard with Warm Oak Laminate Panels
    # Headboard Arch (at Y = +1.030 m, width 960 mm, height to 1.050 m)
    cyl_axis("head_arch_post_l", 0.020, 0.680, (-0.460, 1.030, 0.710), M["ss_satin"], root, axis="Z", verts=18)
    cyl_axis("head_arch_post_r", 0.020, 0.680, (0.460, 1.030, 0.710), M["ss_satin"], root, axis="Z", verts=18)
    cyl_axis("head_arch_cross_top", 0.020, 0.920, (0, 1.030, 1.040), M["ss_satin"], root, axis="X", verts=18)
    cyl_axis("head_arch_cross_mid", 0.016, 0.920, (0, 1.030, 0.580), M["ss_satin"], root, axis="X", verts=16)
    # Woodgrain laminate insert panel (880 x 16 x 420 mm)
    std.rbox("head_laminate_panel", (0.880, 0.016, 0.420), (0, 1.030, 0.810), mat=M["laminate_oak"], parent=root, bev=0.005)

    # Footboard Arch (at Y = -1.030 m, width 960 mm, height to 0.950 m)
    cyl_axis("foot_arch_post_l", 0.020, 0.580, (-0.460, -1.030, 0.660), M["ss_satin"], root, axis="Z", verts=18)
    cyl_axis("foot_arch_post_r", 0.020, 0.580, (0.460, -1.030, 0.660), M["ss_satin"], root, axis="Z", verts=18)
    cyl_axis("foot_arch_cross_top", 0.020, 0.920, (0, -1.030, 0.940), M["ss_satin"], root, axis="X", verts=18)
    cyl_axis("foot_arch_cross_mid", 0.016, 0.920, (0, -1.030, 0.580), M["ss_satin"], root, axis="X", verts=16)
    # Woodgrain laminate insert panel (880 x 16 x 320 mm)
    std.rbox("foot_laminate_panel", (0.880, 0.016, 0.320), (0, -1.030, 0.760), mat=M["laminate_oak"], parent=root, bev=0.005)

    # 5. Twin Chrome Manual Hand Cranks at Footboard
    for crank_i, crank_x in enumerate([-0.220, 0.220]):
        # Gearbox casing under deck
        std.rbox(f"crank_gearbox_{crank_i}", (0.080, 0.120, 0.060), (crank_x, -0.980, 0.480), mat=M["steel_dark"], parent=root, bev=0.003)
        # Screw rod shaft projecting forward
        cyl_axis(f"crank_shaft_{crank_i}", 0.008, 0.110, (crank_x, -1.070, 0.480), M["chrome"], root, axis="Y", verts=14)
        # Crank arm (perpendicular)
        cyl_axis(f"crank_arm_{crank_i}", 0.007, 0.100, (crank_x, -1.125, 0.430), M["chrome"], root, axis="Z", verts=12)
        # Swivel revolving handle grip
        cyl_axis(f"crank_grip_{crank_i}", 0.012, 0.080, (crank_x, -1.165, 0.380), M["rubber_castor"], root, axis="Y", verts=14)

    # 6. Full-Length Folding Collapsible Chrome Side Rails (Left and Right)
    for sr_side, sr_x in [(-1, -0.470), (1, 0.470)]:
        # 3 horizontal chrome tubes per side (length 1.500 m)
        for tube_i, tube_z in enumerate([0.720, 0.810, 0.900]):
            cyl_axis(f"ward_siderail_tube_{sr_side}_{tube_i}", 0.010, 1.500, (sr_x, 0.080, tube_z), M["chrome"], root, axis="Y", verts=14)
        # Vertical pivot vertical bars connecting tubes
        for vi, vy in enumerate([-0.620, -0.150, 0.320, 0.780]):
            cyl_axis(f"ward_siderail_strut_{sr_side}_{vi}", 0.008, 0.220, (sr_x, vy, 0.810), M["chrome"], root, axis="Z", verts=12)
        # Mounting brackets and release latch
        std.rbox(f"ward_siderail_mount_a_{sr_side}", (0.035, 0.050, 0.060), (sr_x, -0.620, 0.540), mat=M["chassis_grey"], parent=root, bev=0.002)
        std.rbox(f"ward_siderail_mount_b_{sr_side}", (0.035, 0.050, 0.060), (sr_x, 0.780, 0.540), mat=M["chassis_grey"], parent=root, bev=0.002)
        # Spring-loaded release pin knob
        cyl_axis(f"ward_siderail_pin_{sr_side}", 0.010, 0.025, (sr_x + sr_side * 0.020, 0.780, 0.540), M["cpr_red"], root, axis="X", verts=12)

    # 7. Drainage Bag / Catheter Bag Hooks on Lower Chassis Rails
    for hk_side, hk_x in [(-1, -0.450), (1, 0.450)]:
        for hk_i, hk_y in enumerate([-0.300, 0.100]):
            cyl_axis(f"catheter_hook_post_{hk_side}_{hk_i}", 0.004, 0.040, (hk_x, hk_y, 0.480), M["ss_satin"], root, axis="Z", verts=10)
            cyl_axis(f"catheter_hook_lip_{hk_side}_{hk_i}", 0.004, 0.030, (hk_x + hk_side * 0.015, hk_y, 0.460), M["ss_satin"], root, axis="X", verts=10)

    return root

# ---------------------------------------------------------------- Variant 3: pediatric_crib_bed
def build_pediatric_crib_bed(x_offset, M):
    """Pediatric hospital crib with safety drop-sides and acrylic viewing panels."""
    root = bpy.data.objects.new("pediatric_crib_bed", None)
    bpy.context.scene.collection.objects.link(root)
    root.location.x = x_offset

    # 1. Four Corner Tubular Posts (Ø35 mm, height 1.350 m, from Z = 0.080 to 1.350 m)
    post_pts = [(-0.410, -0.730), (0.410, -0.730), (-0.410, 0.730), (0.410, 0.730)]
    for pi, (px, py) in enumerate(post_pts):
        cyl_axis(f"crib_post_{pi}", 0.018, 1.250, (px, py, 0.720), M["abs_white"], root, axis="Z", verts=20, bev=0.003)
        # Top protective dome bumper cap
        cyl_axis(f"crib_post_cap_{pi}", 0.022, 0.025, (px, py, 1.355), M["teal"], root, axis="Z", verts=18, bev=0.005)

    # 2. Four Hospital Castors with Individual Toe Brakes (Ø100 mm = r 0.050 m)
    for ci, (cx, cy) in enumerate(post_pts):
        cyl_axis(f"crib_castor_fork_{ci}", 0.025, 0.050, (cx, cy, 0.090), M["ss_satin"], root, axis="Z", verts=14)
        cyl_axis(f"crib_castor_wheel_{ci}", 0.050, 0.025, (cx, cy, 0.050), M["rubber_castor"], root, axis="X", verts=20, bev=0.002)
        std.rbox(f"crib_castor_brake_{ci}", (0.015, 0.045, 0.010), (cx, cy - 0.035, 0.055), mat=M["teal"], parent=root, bev=0.002)

    # 3. Lower Structural Chassis & Tray Shelf (Z = 0.260 m)
    std.rbox("crib_shelf_frame", (0.800, 1.440, 0.030), (0, 0, 0.260), mat=M["abs_white"], parent=root, bev=0.003)
    std.rbox("crib_shelf_tray", (0.740, 1.360, 0.015), (0, 0, 0.275), mat=M["teal"], parent=root, bev=0.003)

    # 4. Mattress Deck Platform (Z = 0.580 m)
    std.rbox("crib_deck_frame", (0.810, 1.450, 0.035), (0, 0, 0.580), mat=M["abs_white"], parent=root, bev=0.003)
    # Pediatric Anti-Suffocation Waterproof Mattress (1380 x 740 x 120 mm)
    std.rbox("crib_mattress", (0.740, 1.380, 0.120), (0, 0, 0.650), mat=M["mattress_mint"], parent=root, bev=0.014)

    # 5. Head and Foot Panels with Transparent Shatterproof Acrylic Viewing Windows
    for end_i, (end_y, end_name) in enumerate([(0.730, "head"), (-0.730, "foot")]):
        # Top and bottom horizontal crossbars
        cyl_axis(f"crib_{end_name}_rail_top", 0.016, 0.780, (0, end_y, 1.320), M["teal"], root, axis="X", verts=18)
        cyl_axis(f"crib_{end_name}_rail_mid", 0.014, 0.780, (0, end_y, 0.620), M["abs_white"], root, axis="X", verts=16)
        # Transparent Acrylic View Panel (720 x 8 x 660 mm, Z = 0.640 to 1.300 m)
        std.rbox(f"crib_{end_name}_acrylic_window", (0.720, 0.008, 0.660), (0, end_y, 0.970), mat=M["acrylic_clear"], parent=root, bev=0.002)

    # 6. Full-Height Vertical Bar Safety Drop-Sides (Left and Right)
    # Safety regulation: bar spacing < 60 mm (55 mm on-center)
    for ds_side, ds_x in [(-1, -0.405), (1, 0.405)]:
        # Vertical guide slider rods on corner posts
        for gri, gry in enumerate([-0.710, 0.710]):
            cyl_axis(f"crib_slider_rod_{ds_side}_{gri}", 0.006, 0.720, (ds_x, gry, 0.980), M["chrome"], root, axis="Z", verts=10)
        # Top rail and bottom rail of the drop-side
        cyl_axis(f"crib_dropside_top_{ds_side}", 0.014, 1.400, (ds_x, 0, 1.300), M["abs_white"], root, axis="Y", verts=16)
        cyl_axis(f"crib_dropside_bot_{ds_side}", 0.012, 1.400, (ds_x, 0, 0.660), M["abs_white"], root, axis="Y", verts=14)
        # Vertical safety bars (21 bars spaced ~62 mm apart, Ø10 mm)
        num_bars = 21
        span_y = 1.300
        step_y = span_y / (num_bars - 1)
        for bi in range(num_bars):
            by = -span_y / 2 + bi * step_y
            cyl_axis(f"crib_bar_{ds_side}_{bi}", 0.005, 0.620, (ds_x, by, 0.980), M["abs_white"], root, axis="Z", verts=10)

        # Dual spring-loaded childproof release latches at top corners
        for li, ly in enumerate([-0.680, 0.680]):
            std.rbox(f"crib_latch_block_{ds_side}_{li}", (0.025, 0.040, 0.040), (ds_x, ly, 1.300), mat=M["teal"], parent=root, bev=0.002)
            cyl_axis(f"crib_latch_pin_{ds_side}_{li}", 0.008, 0.025, (ds_x + ds_side * 0.018, ly, 1.300), M["chrome"], root, axis="X", verts=12)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building hospital_bed (3 variants)...")
    r_icu = build_electric_icu_multisection(0.0, M)
    r_ward = build_manual_general_ward(2.8, M)
    r_pediatric = build_pediatric_crib_bed(5.4, M)
    roots = [r_icu, r_ward, r_pediatric]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total hospital_bed tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("hospital_bed", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED hospital_bed: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
