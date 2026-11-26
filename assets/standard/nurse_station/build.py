"""AVITOR Standard Kit: nurse_station (Tier 4 / Healthcare Pack, asset #81).
Modular curved healthcare reception counters, multi-bay linear nurse service desks, and mobile WOW clinical carts.

Variants:
  - curved_modular_reception: Ergonomic curved healthcare transaction counter with seamless Corian solid surface upper
                              shelf (1100 mm H), lower staff desktop (750 mm H) with wire grommets, fluted acoustic modesty
                              facade with recessed plinth base and indirect warm LED kick glow, dual articulated monitor arms
                              with medical LCD displays, under-desk locking mobile pedestal drawers, and cable raceways.
  - linear_service_counter: 3-bay modular linear nurse workstation counter with high-pressure laminate, ADA-accessible
                            lowered transaction section (850 mm H), locking medication drawer pedestals with stainless D-handles,
                            angled patient chart binder rack cubbies, integrated emergency nurse-call master annunciator console,
                            and under-counter task lighting strip.
  - compact_mobile_workstation: Clinical WOW (Workstation On Wheels) mobile cart with cast aluminum 4-star base, 125 mm sealed
                                antistatic medical castors, pneumatic height-adjustment telescopic aluminum column, molded
                                antimicrobial HDPE work surface with integrated push handles, pull-out negative-tilt keyboard
                                tray, electronic keyless keypad medication drawer, barcode scanner holster, and 24" medical AIO PC.

Real dimensions:
  - curved_modular_reception: ~3600 x 2400 x 1150 mm.
  - linear_service_counter: ~3200 x 950 x 1100 mm.
  - compact_mobile_workstation: ~700 x 650 x 1050-1350 mm.
  - ADA Transaction Guidelines / FGI Healthcare Guidelines / Herman Miller Healthcare / Steelcase Health standards.

Origin: (0, 0, 0) at floor level. Front faces -Y (patient approach), rear faces +Y (nurse staff work area).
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
    # Countertop & Architectural Surfaces
    m_corian_white = std._principled("corian_glacier_white", S("#F8F9FA"), rough=0.18, coat=0.35, noise=0.01)
    m_laminate_grey = std._principled("laminate_hospital_grey", S("#ECEFF1"), rough=0.32, noise=0.02)
    m_laminate_walnut = std._principled("laminate_warm_walnut", S("#5D4037"), rough=0.38, noise=0.04)
    m_modesty_felt = std._principled("acoustic_felt_charcoal", S("#37474F"), rough=0.85, noise=0.08)

    # Chassis & Metals
    m_steel_white = std._principled("steel_powder_white", S("#F0F2F4"), rough=0.28, noise=0.01)
    m_steel_dark = std._principled("steel_powder_anthracite", S("#263238"), rough=0.35, noise=0.02)
    m_aluminum_anod = std._principled("aluminum_brushed", S("#CFD8DC"), rough=0.22, metal=1.0)
    m_chrome = std._principled("chrome_hardware", S("#E6EAED"), rough=0.08, metal=1.0)

    # Plastics, Glass & Ergonomics
    m_hdpe_white = std._principled("hdpe_antimicrobial_white", S("#FAFAFA"), rough=0.25)
    m_rubber_castor = std._principled("rubber_castor_grey", S("#37474F"), rough=0.55)
    m_glass_smok = std._principled("glass_transaction_screen", (0.90, 0.94, 0.94), rough=0.08, trans=0.82, ior=1.52)

    # Electronics & Displays
    m_screen_chart = std._principled("monitor_screen_emissive", S("#1565C0"), rough=0.15, emis=S("#1976D2"), emis_s=1.2)
    m_screen_bezel = std._principled("monitor_bezel_white", S("#E0E0E0"), rough=0.30)
    m_led_kick = std._principled("led_kick_strip_warm", S("#FFF8E1"), rough=0.20, emis=S("#FFE082"), emis_s=2.5)
    m_annunciator_led_red = std._principled("led_annunciator_emergency", S("#D32F2F"), rough=0.20, emis=S("#F44336"), emis_s=3.0)
    m_annunciator_led_grn = std._principled("led_annunciator_normal", S("#2E7D32"), rough=0.20, emis=S("#4CAF50"), emis_s=2.0)

    return {
        "corian_white": m_corian_white,
        "laminate_grey": m_laminate_grey,
        "laminate_walnut": m_laminate_walnut,
        "modesty_felt": m_modesty_felt,
        "steel_white": m_steel_white,
        "steel_dark": m_steel_dark,
        "aluminum_anod": m_aluminum_anod,
        "chrome": m_chrome,
        "hdpe_white": m_hdpe_white,
        "rubber_castor": m_rubber_castor,
        "glass_smok": m_glass_smok,
        "screen_chart": m_screen_chart,
        "screen_bezel": m_screen_bezel,
        "led_kick": m_led_kick,
        "led_red": m_annunciator_led_red,
        "led_grn": m_annunciator_led_grn,
    }

# ---------------------------------------------------------------- Variant 1: curved_modular_reception
def build_curved_modular_reception(x_offset, M):
    """Ergonomic curved healthcare transaction desk with Corian top, acoustic modesty facade, and dual LCD arms."""
    root = bpy.data.objects.new("curved_modular_reception", None)
    bpy.context.scene.collection.objects.link(root)
    root.location.x = x_offset

    # Geometry: Arc with Center at (0, 1.400 m).
    # Radius of exterior transaction facade ~ 2.400 m.
    # Arc angle from -40 deg to +40 deg (~80 deg span).
    # Upper Corian transaction shelf: R = 2.400 m, depth 0.320 m, height Z = 1.100 m.
    # Lower staff desk work surface: R = 2.150 m, depth 0.750 m, height Z = 0.750 m.
    # Recessed plinth base: R = 2.340 m, height Z = 0 to 0.100 m.

    r_outer = 2.400
    r_desk = 2.100
    r_inner = 1.450
    center_y = 1.400

    span_deg = 80.0
    half_rad = math.radians(span_deg / 2.0)
    n_segs = 16

    # 1. Base Recessed Plinth Kick with LED strip
    for i in range(n_segs):
        ang_0 = -half_rad + (2 * half_rad) * (i / n_segs)
        ang_1 = -half_rad + (2 * half_rad) * ((i + 1) / n_segs)
        ang_mid = (ang_0 + ang_1) / 2.0
        # Facade point on -Y side of center_y
        mx = (r_outer - 0.060) * math.sin(ang_mid)
        my = center_y - (r_outer - 0.060) * math.cos(ang_mid)
        seg_w = 2.0 * (r_outer - 0.060) * math.sin((ang_1 - ang_0) / 2.0) * 1.04

        # Recessed plinth box
        bm_p = std.rbox(f"plinth_seg_{i}", (seg_w, 0.100, 0.090), (mx, my, 0.045), mat=M["steel_dark"], parent=root, bev=0.002)
        bm_p.rotation_euler.z = -ang_mid

        # LED cove kick illumination strip
        bm_led = std.rbox(f"led_strip_{i}", (seg_w * 0.98, 0.015, 0.012), (mx * 1.01, my * 1.01, 0.095), mat=M["led_kick"], parent=root, bev=0.001)
        bm_led.rotation_euler.z = -ang_mid

    # 2. Main Curved Modesty Facade (Height Z = 0.100 to 1.080 m)
    # Acoustic charcoal felt panel with ribbed aesthetic
    for i in range(n_segs):
        ang_0 = -half_rad + (2 * half_rad) * (i / n_segs)
        ang_1 = -half_rad + (2 * half_rad) * ((i + 1) / n_segs)
        ang_mid = (ang_0 + ang_1) / 2.0
        mx = r_outer * math.sin(ang_mid)
        my = center_y - r_outer * math.cos(ang_mid)
        seg_w = 2.0 * r_outer * math.sin((ang_1 - ang_0) / 2.0) * 1.04

        bm_fac = std.rbox(f"facade_seg_{i}", (seg_w, 0.040, 0.980), (mx, my, 0.590), mat=M["modesty_felt"], parent=root, bev=0.003)
        bm_fac.rotation_euler.z = -ang_mid

        # Vertical architectural timber fluted accent slat
        bm_slat = std.rbox(f"facade_slat_{i}", (0.018, 0.020, 0.960), (mx * 1.008, my * 1.008, 0.590), mat=M["laminate_walnut"], parent=root, bev=0.002)
        bm_slat.rotation_euler.z = -ang_mid

    # 3. Seamless Upper Transaction Countertop in Corian Glacier White (Z = 1.080 to 1.115 m)
    for i in range(n_segs):
        ang_0 = -half_rad + (2 * half_rad) * (i / n_segs)
        ang_1 = -half_rad + (2 * half_rad) * ((i + 1) / n_segs)
        ang_mid = (ang_0 + ang_1) / 2.0
        mx = (r_outer - 0.080) * math.sin(ang_mid)
        my = center_y - (r_outer - 0.080) * math.cos(ang_mid)
        seg_w = 2.0 * (r_outer - 0.080) * math.sin((ang_1 - ang_0) / 2.0) * 1.04

        bm_top = std.rbox(f"corian_cap_seg_{i}", (seg_w, 0.320, 0.035), (mx, my, 1.097), mat=M["corian_white"], parent=root, bev=0.006)
        bm_top.rotation_euler.z = -ang_mid

    # 4. Lower Staff Desk Work Surface in Hospital White Laminate (Z = 0.720 to 0.750 m, depth 720 mm)
    for i in range(n_segs):
        ang_0 = -half_rad + (2 * half_rad) * (i / n_segs)
        ang_1 = -half_rad + (2 * half_rad) * ((i + 1) / n_segs)
        ang_mid = (ang_0 + ang_1) / 2.0
        mx = (r_outer - 0.520) * math.sin(ang_mid)
        my = center_y - (r_outer - 0.520) * math.cos(ang_mid)
        seg_w = 2.0 * (r_outer - 0.520) * math.sin((ang_1 - ang_0) / 2.0) * 1.04

        bm_desk = std.rbox(f"desk_surf_seg_{i}", (seg_w, 0.680, 0.030), (mx, my, 0.735), mat=M["laminate_grey"], parent=root, bev=0.003)
        bm_desk.rotation_euler.z = -ang_mid

    # 5. Wire Pass-Through Metal Grommets (Ø80 mm at desk surface)
    for gi, g_ang in enumerate([-math.radians(20), math.radians(20)]):
        gx = (r_outer - 0.280) * math.sin(g_ang)
        gy = center_y - (r_outer - 0.280) * math.cos(g_ang)
        cyl_axis(f"grommet_{gi}", 0.040, 0.008, (gx, gy, 0.752), M["aluminum_anod"], root, axis="Z", verts=18, bev=0.001)

    # 6. Two Under-Desk Locking Mobile Pedestal Drawer Units (Left and Right staff stations)
    for pi, p_ang in enumerate([-math.radians(22), math.radians(22)]):
        px = (r_outer - 0.620) * math.sin(p_ang)
        py = center_y - (r_outer - 0.620) * math.cos(p_ang)
        # Pedestal body (420 x 540 x 620 mm, Z = 0.060 to 0.680 m)
        ped = std.rbox(f"pedestal_body_{pi}", (0.420, 0.540, 0.620), (px, py, 0.370), mat=M["steel_white"], parent=root, bev=0.005)
        ped.rotation_euler.z = -p_ang
        # 3 Drawers with brushed aluminum handles
        for di, dz in enumerate([0.200, 0.400, 0.580]):
            std.rbox(f"pedestal_drawer_{pi}_{di}", (0.390, 0.015, 0.160), (px, py + 0.275, dz), mat=M["laminate_walnut"], parent=root, bev=0.003)
            cyl_axis(f"pedestal_handle_{pi}_{di}", 0.006, 0.180, (px, py + 0.290, dz), M["aluminum_anod"], root, axis="X", verts=12)

    # 7. Dual Articulated Gas-Spring Heavy-Duty Monitor Arms with Medical 27" LCD Displays
    for mi, m_ang in enumerate([-math.radians(16), math.radians(16)]):
        mx = (r_outer - 0.250) * math.sin(m_ang)
        my = center_y - (r_outer - 0.250) * math.cos(m_ang)
        # Desktop clamp base
        cyl_axis(f"arm_clamp_{mi}", 0.050, 0.040, (mx, my, 0.770), M["aluminum_anod"], root, axis="Z", verts=16)
        cyl_axis(f"arm_mast_{mi}", 0.018, 0.320, (mx, my, 0.930), M["aluminum_anod"], root, axis="Z", verts=14)
        # Articulated swivel forearm
        std.rbox(f"arm_link_{mi}", (0.035, 0.220, 0.035), (mx, my + 0.100, 1.050), mat=M["aluminum_anod"], parent=root, bev=0.002)
        # 27" Widescreen LCD Display (620 x 25 x 370 mm)
        mon = std.rbox(f"monitor_body_{mi}", (0.620, 0.025, 0.370), (mx, my + 0.200, 1.060), mat=M["screen_bezel"], parent=root, bev=0.004)
        mon.rotation_euler.z = -m_ang + math.pi  # Facing towards staff (+Y)
        std.rbox(f"monitor_screen_{mi}", (0.590, 0.004, 0.340), (mx, my + 0.186, 1.060), mat=M["screen_chart"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: linear_service_counter
def build_linear_service_counter(x_offset, M):
    """3-bay modular linear nurse counter with ADA accessible lowered section and annunciator console."""
    root = bpy.data.objects.new("linear_service_counter", None)
    bpy.context.scene.collection.objects.link(root)
    root.location.x = x_offset

    # Layout: Total width 3200 mm, depth 900 mm.
    # Front patient transaction side at Y = -0.450 m, staff side at Y = +0.450 m.
    # Bay 1 (Left, X = -1.600 to -0.500 m, W = 1100 mm): High standing transaction counter (1100 mm H).
    # Bay 2 (Center, X = -0.500 to +0.500 m, W = 1000 mm): ADA Lowered wheelchair accessible counter (850 mm H).
    # Bay 3 (Right, X = +0.500 to +1.600 m, W = 1100 mm): High standing counter with chart rack & nurse-call console (1100 mm H).

    # 1. Structural Modesty Plinth and Chassis Base
    std.rbox("linear_plinth_base", (3.160, 0.820, 0.080), (0, 0, 0.040), mat=M["steel_dark"], parent=root, bev=0.004)
    # Lower desk surface for staff (continuous across all 3 bays at Z = 0.720 to 0.750 m, depth 580 mm)
    std.rbox("linear_staff_desktop", (3.180, 0.580, 0.030), (0, 0.140, 0.735), mat=M["laminate_grey"], parent=root, bev=0.003)

    # 2. Bay 1 (Left): High Transaction Module (1100 x 320 x 1100 mm)
    # Front modesty panel
    std.rbox("bay1_front_panel", (1.080, 0.025, 1.000), (-1.050, -0.420, 0.580), mat=M["laminate_walnut"], parent=root, bev=0.003)
    # Transaction top shelf (Corian white)
    std.rbox("bay1_trans_shelf", (1.100, 0.320, 0.035), (-1.050, -0.280, 1.097), mat=M["corian_white"], parent=root, bev=0.005)
    # End gable left
    std.rbox("gable_end_left", (0.030, 0.880, 1.100), (-1.590, 0.010, 0.550), mat=M["laminate_walnut"], parent=root, bev=0.004)

    # 3. Bay 2 (Center): ADA Lowered Wheelchair Transaction Section (1000 x 320 x 850 mm)
    # Front modesty panel (recessed for wheelchair foot clearance)
    std.rbox("bay2_front_panel", (0.980, 0.025, 0.750), (0, -0.280, 0.455), mat=M["laminate_grey"], parent=root, bev=0.003)
    # Transaction counter at 850 mm ADA height with Corian surface
    std.rbox("bay2_ada_shelf", (1.000, 0.320, 0.035), (0, -0.280, 0.847), mat=M["corian_white"], parent=root, bev=0.005)
    # ADA Braille & wheelchair symbol plate on front face
    std.rbox("bay2_ada_symbol_plate", (0.120, 0.005, 0.120), (0, -0.295, 0.720), mat=M["aluminum_anod"], parent=root, bev=0.002)

    # 4. Bay 3 (Right): High Transaction Module (1100 x 320 x 1100 mm)
    # Front modesty panel
    std.rbox("bay3_front_panel", (1.080, 0.025, 1.000), (1.050, -0.420, 0.580), mat=M["laminate_walnut"], parent=root, bev=0.003)
    # Transaction top shelf
    std.rbox("bay3_trans_shelf", (1.100, 0.320, 0.035), (1.050, -0.280, 1.097), mat=M["corian_white"], parent=root, bev=0.005)
    # End gable right
    std.rbox("gable_end_right", (0.030, 0.880, 1.100), (1.590, 0.010, 0.550), mat=M["laminate_walnut"], parent=root, bev=0.004)

    # 5. Angled Patient Chart Binder Rack Cubbies (at Right High Bay, X = 0.700 to 1.300 m)
    # 4 angled dividers holding medical ring binders
    std.rbox("chart_rack_base", (0.640, 0.280, 0.020), (1.000, -0.280, 1.125), mat=M["steel_white"], parent=root, bev=0.002)
    for bi in range(5):
        bx = 0.720 + bi * 0.140
        std.rbox(f"chart_divider_{bi}", (0.006, 0.260, 0.240), (bx, -0.280, 1.245), mat=M["aluminum_anod"], parent=root, bev=0.002)
    # 4 Medical Ring Binders in cubbies
    for bi in range(4):
        bx = 0.790 + bi * 0.140
        std.rbox(f"chart_binder_{bi}", (0.070, 0.240, 0.220), (bx, -0.280, 1.235), mat=M["modesty_felt"], parent=root, bev=0.003)

    # 6. Integrated Emergency Nurse-Call Master Annunciator Console (at X = -0.900 m)
    # Slanted electronic console housing (340 x 220 x 80 mm)
    bm_ann = std.rbox("annunciator_housing", (0.340, 0.220, 0.070), (-0.900, -0.280, 1.150), mat=M["steel_dark"], parent=root, bev=0.004)
    bm_ann.rotation_euler.x = math.radians(15)
    # Zone indicator LEDs
    for row in range(3):
        for col in range(6):
            lx = -1.020 + col * 0.048
            ly = -0.320 + row * 0.045
            led_mat = M["led_red"] if (row == 0 and col == 2) else M["led_grn"]
            cyl_axis(f"ann_led_{row}_{col}", 0.006, 0.008, (lx, ly, 1.180), led_mat, root, axis="Z", verts=10)

    # 7. Locking Pedestal Drawers (Under left and right staff bays)
    for p_side, px in [(-1, -1.050), (1, 1.050)]:
        std.rbox(f"linear_pedestal_{p_side}", (0.420, 0.520, 0.620), (px, 0.140, 0.380), mat=M["steel_white"], parent=root, bev=0.004)
        for di, dz in enumerate([0.220, 0.420, 0.600]):
            std.rbox(f"lin_drawer_{p_side}_{di}", (0.390, 0.015, 0.160), (px, 0.405, dz), mat=M["laminate_grey"], parent=root, bev=0.002)
            cyl_axis(f"lin_handle_{p_side}_{di}", 0.006, 0.160, (px, 0.420, dz), M["aluminum_anod"], root, axis="X", verts=12)

    return root

# ---------------------------------------------------------------- Variant 3: compact_mobile_workstation
def build_compact_mobile_workstation(x_offset, M):
    """Clinical WOW (Workstation On Wheels) mobile cart with height adjustment and medical AIO PC."""
    root = bpy.data.objects.new("compact_mobile_workstation", None)
    bpy.context.scene.collection.objects.link(root)
    root.location.x = x_offset

    # Dimensions: 700 x 650 x 1050-1350 mm.
    # 1. Heavy Cast Aluminum 4-Star Base Chassis with Low Clearance (580 x 580 mm)
    star_angles = [math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4]
    cyl_axis("cart_base_hub", 0.090, 0.060, (0, 0, 0.080), M["aluminum_anod"], root, axis="Z", verts=20, bev=0.004)

    for si, sang in enumerate(star_angles):
        sx = 0.280 * math.cos(sang)
        sy = 0.280 * math.sin(sang)
        # Tapered cast aluminum outrigger leg
        bm_leg = std.rbox(f"cart_leg_{si}", (0.050, 0.260, 0.035), (sx / 2.0, sy / 2.0, 0.075), mat=M["aluminum_anod"], parent=root, bev=0.003)
        bm_leg.rotation_euler.z = sang - math.pi / 2
        # 125mm sealed medical precision antistatic castor
        cyl_axis(f"cart_castor_fork_{si}", 0.025, 0.040, (sx, sy, 0.080), M["steel_white"], root, axis="Z", verts=14)
        cyl_axis(f"cart_castor_wheel_{si}", 0.050, 0.026, (sx, sy, 0.050), M["rubber_castor"], root, axis="X", verts=20, bev=0.002)
        # Front directional brake tabs on front castors
        if sy < 0:
            std.rbox(f"cart_brake_{si}", (0.015, 0.035, 0.008), (sx, sy - 0.030, 0.055), mat=M["chrome"], parent=root, bev=0.001)

    # 2. Telescopic Pneumatic Lifting Column (Extruded Oval / Rectangular Aluminum)
    # Lower stationary column (120 x 80 x 550 mm, Z = 0.110 to 0.660 m)
    std.rbox("cart_column_lower", (0.120, 0.090, 0.550), (0, 0, 0.385), mat=M["steel_white"], parent=root, bev=0.010)
    # Upper telescopic lifting stage (100 x 70 x 450 mm, Z = 0.550 to 0.920 m)
    std.rbox("cart_column_upper", (0.100, 0.070, 0.420), (0, 0, 0.760), mat=M["aluminum_anod"], parent=root, bev=0.008)

    # Foot pedal for pneumatic height adjustment at base
    std.rbox("height_pedal", (0.080, 0.110, 0.018), (0, -0.160, 0.085), mat=M["steel_dark"], parent=root, bev=0.002)

    # 3. Lockable Electronic Keyless Keypad Medication Drawer (Under desktop, Z = 0.780 to 0.910 m)
    std.rbox("med_drawer_housing", (0.440, 0.380, 0.130), (0, 0, 0.845), mat=M["steel_white"], parent=root, bev=0.006)
    std.rbox("med_drawer_front", (0.410, 0.015, 0.100), (0, -0.192, 0.845), mat=M["steel_white"], parent=root, bev=0.003)
    # Keyless electronic PIN keypad
    std.rbox("med_keypad", (0.080, 0.006, 0.055), (0.120, -0.201, 0.845), mat=M["steel_dark"], parent=root, bev=0.002)

    # 4. Formed Antimicrobial HDPE Work Surface with Integrated Push Handles (Z = 0.920 to 0.950 m)
    std.rbox("cart_work_surface", (0.580, 0.480, 0.030), (0, 0, 0.935), mat=M["hdpe_white"], parent=root, bev=0.014)
    # Integrated front push handle bar (Ø22 mm contoured tube)
    cyl_axis("cart_front_handle", 0.011, 0.440, (0, -0.260, 0.935), M["aluminum_anod"], root, axis="X", verts=16, bev=0.002)
    std.rbox("cart_handle_post_l", (0.020, 0.050, 0.020), (-0.210, -0.245, 0.935), mat=M["steel_white"], parent=root, bev=0.002)
    std.rbox("cart_handle_post_r", (0.020, 0.050, 0.020), (0.210, -0.245, 0.935), mat=M["steel_white"], parent=root, bev=0.002)

    # 5. Ergonomic Negative-Tilt Pull-Out Keyboard Tray with Wrist Rest (Z = 0.860 m, pulled forward)
    std.rbox("keyboard_tray", (0.520, 0.240, 0.015), (0, -0.320, 0.860), mat=M["hdpe_white"], parent=root, bev=0.004)
    # Antimicrobial gel wrist rest
    std.rbox("wrist_rest", (0.420, 0.045, 0.014), (0, -0.420, 0.874), mat=M["rubber_castor"], parent=root, bev=0.004)
    # Low-profile medical keyboard & mouse pad
    std.rbox("medical_keyboard", (0.360, 0.130, 0.008), (-0.050, -0.310, 0.871), mat=M["steel_white"], parent=root, bev=0.002)

    # 6. Cordless 2D Medical Barcode Scanner & Holster
    # Holster bracket on right side of work surface
    std.rbox("scanner_holster", (0.060, 0.070, 0.090), (0.310, -0.050, 0.960), mat=M["steel_white"], parent=root, bev=0.004)
    # Barcode scanner gun resting in holster
    cyl_axis("scanner_handle", 0.015, 0.120, (0.310, -0.050, 1.010), M["steel_dark"], root, axis="Z", verts=12, bev=0.003)
    std.rbox("scanner_head", (0.045, 0.080, 0.040), (0.310, -0.070, 1.070), mat=M["hdpe_white"], parent=root, bev=0.003)

    # 7. 24" Medical All-in-One Touchscreen PC on VESA Tilt/Swivel Mount (Z = 1.020 to 1.340 m)
    # VESA articulated tilt bracket
    std.rbox("vesa_mount_bracket", (0.120, 0.080, 0.120), (0, 0.060, 1.080), mat=M["aluminum_anod"], parent=root, bev=0.003)
    # 24" Medical AIO PC Body (550 x 38 x 360 mm)
    bm_aio = std.rbox("medical_aio_pc", (0.550, 0.038, 0.360), (0, 0.080, 1.200), mat=M["screen_bezel"], parent=root, bev=0.006)
    bm_aio.rotation_euler.x = math.radians(-10)  # Slight ergonomic upward tilt
    # Active clinical touchscreen display
    bm_scr = std.rbox("aio_touchscreen", (0.520, 0.004, 0.320), (0, 0.060, 1.200), mat=M["screen_chart"], parent=root, bev=0.002)
    bm_scr.rotation_euler.x = math.radians(-10)
    # Top integrated webcam & status LED bar
    cyl_axis("aio_camera_lens", 0.004, 0.005, (0, 0.060, 1.370), M["steel_dark"], root, axis="Y", verts=10)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building nurse_station (3 variants)...")
    r_curved = build_curved_modular_reception(0.0, M)
    r_linear = build_linear_service_counter(4.5, M)
    r_mobile = build_compact_mobile_workstation(8.2, M)
    roots = [r_curved, r_linear, r_mobile]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total nurse_station tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("nurse_station", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED nurse_station: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
