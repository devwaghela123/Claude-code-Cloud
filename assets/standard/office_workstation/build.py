"""AVITOR Standard Kit: office_workstation (Office & Commercial Pack, asset #82).
Commercial office benching systems, executive veneer L-desk suites, and dual-motor electric sit-stand workstations.

Variants:
  - benching_4person_acoustic: 4-person cluster bench workstation (~2800 x 1600 x 1100 mm) with steel O-leg
                               powder-coated frame, central pinnable recycled PET acoustic privacy divider screen,
                               dual-sided flip-top cable troughs, 4 ergonomic mesh task chairs, and 4 dual-monitor desk mounts.
  - executive_l_desk_veneer: L-shaped executive desk suite (~2200 x 1900 x 750 mm) in warm American walnut veneer
                             with chamfered edge, architectural modesty panel, return credenza with drawers, stitched
                             saddle-leather desk pad, brushed brass grommet, ultrawide curved monitor, and high-back leather executive chair.
  - height_adjustable_sit_stand: Dual-motor electric sit-stand desk (~1600 x 800 x 650-1250 mm, posed at 980 mm active height)
                                 with natural white oak top, programmable digital memory controller with LED readout, under-desk
                                 steel cable tray, suspended CPU tower holder with workstation PC, monitor arm, and active balance stool.

Real dimensions:
  - benching_4person_acoustic: ~2800 x 1600 x 1150 mm.
  - executive_l_desk_veneer: ~2200 x 1900 x 1120 mm (desk 750 mm H, chair top 1120 mm H).
  - height_adjustable_sit_stand: ~1600 x 950 x 1420 mm (desk at 980 mm sit-stand height).
  - BIFMA X5.5 / Herman Miller Layout Studio / Steelcase Ology & Migration / Vitra standards.

Origin: (0, 0, 0) at floor centre per variant. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=20, bev=0.002, seg=2, cap=True):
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
    # Timber & Laminates
    m_melamine_white = std._principled("melamine_arctic_white", S("#F3F4F6"), rough=0.28, noise=0.02)
    m_oak_edge = std._principled("natural_white_oak", S("#C8A97E"), rough=0.38, noise=0.05)
    m_walnut_veneer = std._principled("american_walnut_veneer", S("#4A3222"), rough=0.32, coat=0.25, noise=0.06)
    m_walnut_dark = std._principled("walnut_chamfer_grain", S("#362216"), rough=0.36, noise=0.05)

    # Metals & Frames
    m_steel_anthracite = std._principled("steel_powder_anthracite", S("#26292E"), rough=0.35, metal=0.2, noise=0.03)
    m_steel_white = std._principled("steel_powder_white", S("#ECEEF0"), rough=0.30, noise=0.02)
    m_alu_polished = std._principled("aluminium_polished", S("#D4D8DC"), rough=0.14, metal=1.0)
    m_brass_brushed = std._principled("brushed_brass_hardware", S("#C5A059"), rough=0.24, metal=1.0, noise=0.03)
    m_chrome = std.M("chrome")

    # Acoustics, Upholstery & Leather
    m_pet_felt_sage = std._principled("pet_acoustic_felt_grey", S("#6C7A80"), rough=0.85, sheen=0.3, noise=0.08)
    m_mesh_back = std._principled("ergo_mesh_charcoal", S("#1E2024"), rough=0.65, alpha=0.92, noise=0.08)
    m_fabric_seat = std._principled("seat_fabric_slate", S("#2E343B"), rough=0.75, sheen=0.25, noise=0.05)
    m_leather_cognac = std._principled("executive_leather_cognac", S("#6E3B23"), rough=0.32, coat=0.15, noise=0.04)
    m_leather_black = std._principled("saddle_leather_pad_black", S("#16171A"), rough=0.35, coat=0.1, noise=0.03)
    m_stool_fabric = std._principled("balance_stool_terracotta", S("#B85D43"), rough=0.70, sheen=0.3, noise=0.05)

    # Electronics & Displays
    m_bezel_black = std._principled("monitor_bezel_matte", S("#141517"), rough=0.40)
    m_screen_on = std._principled("lcd_screen_workspace", S("#10253F"), rough=0.12, coat=0.8, emis=S("#1E4E79"), emis_s=0.85)
    m_led_readout = std._principled("oled_height_readout", S("#00E5FF"), rough=0.2, emis=S("#00E5FF"), emis_s=3.0)
    m_rubber_black = std._principled("castor_rubber_black", S("#18191B"), rough=0.65)

    return dict(
        melamine_white=m_melamine_white,
        oak_edge=m_oak_edge,
        walnut_veneer=m_walnut_veneer,
        walnut_dark=m_walnut_dark,
        steel_anthracite=m_steel_anthracite,
        steel_white=m_steel_white,
        alu_polished=m_alu_polished,
        brass_brushed=m_brass_brushed,
        chrome=m_chrome,
        pet_felt=m_pet_felt_sage,
        mesh_back=m_mesh_back,
        fabric_seat=m_fabric_seat,
        leather_cognac=m_leather_cognac,
        leather_black=m_leather_black,
        stool_fabric=m_stool_fabric,
        bezel_black=m_bezel_black,
        screen_on=m_screen_on,
        led_readout=m_led_readout,
        rubber_black=m_rubber_black,
    )

# ---------------------------------------------------------------- Reusable Sub-Assemblies
def build_ergo_task_chair(prefix, loc, yaw, M, parent):
    """Builds an ergonomic 5-star mesh task chair centered at loc (floor level) rotated by yaw."""
    ch = bpy.data.objects.new(prefix, None)
    bpy.context.scene.collection.objects.link(ch)
    ch.parent = parent
    ch.location = loc
    ch.rotation_euler = (0, 0, yaw)

    # 5-star glass-filled nylon base (radius 310 mm)
    cyl_axis(f"{prefix}_hub", 0.032, 0.070, (0, 0, 0.075), M["steel_anthracite"], ch, verts=12)
    for i in range(5):
        ang = i * (2 * math.pi / 5)
        lx = 0.155 * math.sin(ang)
        ly = 0.155 * math.cos(ang)
        leg = std.rbox(f"{prefix}_leg_{i}", (0.028, 0.300, 0.022), (lx, ly, 0.062), mat=M["steel_anthracite"], parent=ch, bev=0.003, seg=2)
        leg.rotation_euler = (0, 0, -ang)
        cx = 0.295 * math.sin(ang)
        cy = 0.295 * math.cos(ang)
        cyl_axis(f"{prefix}_castor_{i}", 0.025, 0.022, (cx, cy, 0.025), M["rubber_black"], ch, axis="X", verts=12, bev=0.002)

    # Pneumatic gas lift cylinder
    cyl_axis(f"{prefix}_gaslift", 0.020, 0.360, (0, 0, 0.260), M["chrome"], ch, verts=14, bev=0.001)
    # Under-seat synchro-tilt mechanism housing
    std.rbox(f"{prefix}_mech", (0.180, 0.220, 0.045), (0, -0.010, 0.435), mat=M["steel_anthracite"], parent=ch, bev=0.004, seg=2)

    # Contoured waterfall foam seat cushion (480 x 460 x 55 mm at Z = 0.475 m)
    std.rbox(f"{prefix}_seat", (0.480, 0.460, 0.055), (0, -0.020, 0.475), mat=M["fabric_seat"], parent=ch, bev=0.015, seg=2)

    # 3D adjustable T-armrests
    for s_idx, sx in enumerate((-0.265, 0.265)):
        std.rbox(f"{prefix}_arm_stem_{s_idx}", (0.025, 0.045, 0.210), (sx, -0.020, 0.565), mat=M["steel_anthracite"], parent=ch, bev=0.003, seg=2)
        std.rbox(f"{prefix}_arm_pad_{s_idx}", (0.075, 0.240, 0.022), (sx, -0.030, 0.675), mat=M["rubber_black"], parent=ch, bev=0.005, seg=2)

    # Spine bar & breathable mesh backrest frame (Z = 0.520 to 0.980 m)
    std.rbox(f"{prefix}_spine", (0.055, 0.030, 0.320), (0, 0.215, 0.580), mat=M["steel_anthracite"], parent=ch, bev=0.004, seg=2, rot=(math.radians(-8), 0, 0))
    std.rbox(f"{prefix}_back_frame", (0.450, 0.025, 0.500), (0, 0.225, 0.770), mat=M["steel_anthracite"], parent=ch, bev=0.010, seg=2, rot=(math.radians(-6), 0, 0))
    std.rbox(f"{prefix}_back_mesh", (0.400, 0.012, 0.450), (0, 0.220, 0.770), mat=M["mesh_back"], parent=ch, bev=0.003, seg=2, rot=(math.radians(-6), 0, 0))
    # Adjustable lumbar support band
    std.rbox(f"{prefix}_lumbar", (0.410, 0.028, 0.065), (0, 0.225, 0.650), mat=M["steel_anthracite"], parent=ch, bev=0.005, seg=2)
    return ch

def build_dual_monitor_arm(prefix, loc, yaw, M, parent):
    """Builds a desk-clamped dual 24-inch monitor arm with keyboard & mouse."""
    ma = bpy.data.objects.new(prefix, None)
    bpy.context.scene.collection.objects.link(ma)
    ma.parent = parent
    ma.location = loc
    ma.rotation_euler = (0, 0, yaw)

    # C-clamp post on desk edge (loc is at desk top Z = 0.750 m)
    cyl_axis(f"{prefix}_post", 0.018, 0.360, (0, 0, 0.180), M["steel_anthracite"], ma, verts=14, bev=0.002)
    cyl_axis(f"{prefix}_collar", 0.028, 0.035, (0, 0, 0.018), M["alu_polished"], ma, verts=14, bev=0.002)

    # Dual articulated arms + 24" slim-bezel monitors (540 x 22 x 325 mm)
    for s_idx, sx in enumerate((-0.275, 0.275)):
        ang_in = math.radians(8) * (1 if sx < 0 else -1)
        std.rbox(f"{prefix}_arm_{s_idx}", (0.260, 0.028, 0.028), (sx * 0.5, -0.040, 0.280), mat=M["steel_anthracite"], parent=ma, bev=0.003, seg=2)
        mon = std.rbox(f"{prefix}_mon_{s_idx}", (0.535, 0.020, 0.320), (sx, -0.085, 0.285), mat=M["bezel_black"], parent=ma, bev=0.003, seg=2, rot=(0, 0, ang_in))
        scr = std.rbox(f"{prefix}_scr_{s_idx}", (0.515, 0.004, 0.298), (sx, -0.095, 0.285), mat=M["screen_on"], parent=ma, bev=0.001, seg=1, rot=(0, 0, ang_in))

    # Low-profile wireless keyboard & mouse on desktop
    std.rbox(f"{prefix}_kbd", (0.310, 0.115, 0.010), (-0.040, -0.340, 0.005), mat=M["alu_polished"], parent=ma, bev=0.002, seg=2)
    std.rbox(f"{prefix}_mouse", (0.060, 0.105, 0.028), (0.200, -0.340, 0.014), mat=M["bezel_black"], parent=ma, bev=0.006, seg=2)
    return ma

# ---------------------------------------------------------------- Variant 1: benching_4person_acoustic
def build_benching_4person_acoustic(x_offset, M):
    root = std.root("office_workstation__benching_4person_acoustic", loc=(x_offset, 0, 0))

    # Real dimensions: 2800 mm W (two 1400 mm bays) x 1600 mm D (two 750 mm deep tops + 100 mm central tech gap) x 1150 mm H.
    # 1. Three Steel Closed-Loop O-Leg Portal Frames at X = -1.350, 0.000 (recessed shared leg), +1.350 m
    for li, lx in enumerate((-1.360, 0.0, 1.360)):
        leg_depth = 1.540 if li != 1 else 1.200
        leg_w = 0.060
        leg_t = 0.030
        # Left & right vertical uprights of O-leg (Z = 0.020 to 0.720 m)
        std.rbox(f"oleg_vert_f_{li}", (leg_w, leg_t, 0.700), (lx, -leg_depth / 2, 0.370), mat=M["steel_anthracite"], parent=root, bev=0.003, seg=2)
        std.rbox(f"oleg_vert_b_{li}", (leg_w, leg_t, 0.700), (lx, leg_depth / 2, 0.370), mat=M["steel_anthracite"], parent=root, bev=0.003, seg=2)
        # Bottom & top horizontal tie bars of O-leg
        std.rbox(f"oleg_bot_{li}", (leg_w, leg_depth, leg_t), (lx, 0, 0.035), mat=M["steel_anthracite"], parent=root, bev=0.003, seg=2)
        std.rbox(f"oleg_top_{li}", (leg_w, leg_depth, leg_t), (lx, 0, 0.705), mat=M["steel_anthracite"], parent=root, bev=0.003, seg=2)
        # Adjustable levelling glides
        for gy in (-leg_depth / 2 + 0.04, leg_depth / 2 - 0.04):
            cyl_axis(f"oleg_glide_{li}_{gy:.2f}", 0.022, 0.020, (lx, gy, 0.010), M["chrome"], root, verts=12)

    # 2. Longitudinal Twin Under-Desk Structural Steel Beams & Central Dual-Sided Cable Trough
    for by in (-0.420, 0.420):
        std.rbox(f"long_beam_{by:.2f}", (2.720, 0.040, 0.050), (0, by, 0.695), mat=M["steel_anthracite"], parent=root, bev=0.002, seg=2)
    # Folded galvanized/powder-coated steel dual-sided cable tray along spine (Z = 0.580 to 0.690 m)
    std.rbox("cable_trough_bottom", (2.680, 0.220, 0.015), (0, 0, 0.590), mat=M["steel_anthracite"], parent=root, bev=0.002, seg=2)
    std.rbox("cable_trough_wall_f", (2.680, 0.012, 0.095), (0, -0.105, 0.640), mat=M["steel_anthracite"], parent=root, bev=0.002, seg=2)
    std.rbox("cable_trough_wall_b", (2.680, 0.012, 0.095), (0, 0.105, 0.640), mat=M["steel_anthracite"], parent=root, bev=0.002, seg=2)
    # Articulated umbilical vertical cable spine from floor to trough
    for zi in range(12):
        cyl_axis(f"cable_spine_seg_{zi}", 0.032, 0.038, (-0.150, 0, 0.050 + zi * 0.046), M["steel_anthracite"], root, verts=12, bev=0.002)

    # 3. Four Individual Worksurfaces (1395 x 755 x 25 mm at Z = 0.737 m) with Flip-Top Cable Access Hatches
    for bx_i, bx in enumerate((-0.700, 0.700)):
        for by_i, by in enumerate((-0.420, 0.420)):
            w_idx = f"{bx_i}_{by_i}"
            # Main Arctic White Melamine Worktop with oak edge trim visual
            std.rbox(f"bench_top_{w_idx}", (1.394, 0.755, 0.025), (bx, by, 0.7375), mat=M["melamine_white"], parent=root, bev=0.003, seg=2)
            # Brushed aluminium flip-top power/data access hatch near spine
            hy = -0.095 if by < 0 else 0.095
            std.rbox(f"power_hatch_{w_idx}", (0.320, 0.110, 0.006), (bx, hy, 0.751), mat=M["alu_polished"], parent=root, bev=0.002, seg=2)

    # 4. Central Pinnable Recycled PET Acoustic Privacy Divider Screen (2780 x 28 x 480 mm, Z = 0.670 to 1.150 m)
    std.rbox("acoustic_pet_screen", (2.780, 0.028, 0.480), (0, 0, 0.910), mat=M["pet_felt"], parent=root, bev=0.008, seg=2)
    # Transverse mid-bay PET acoustic divider fin at X = 0
    std.rbox("acoustic_cross_fin", (0.024, 0.950, 0.420), (0, 0, 0.910), mat=M["pet_felt"], parent=root, bev=0.006, seg=2)
    # Screen clamp brackets
    for cx in (-1.150, 0.0, 1.150):
        std.rbox(f"screen_clamp_{cx:.2f}", (0.045, 0.060, 0.075), (cx, 0, 0.745), mat=M["steel_anthracite"], parent=root, bev=0.003, seg=2)

    # 5. Four Dual-Monitor Arms & Four Ergonomic Task Chairs
    for bx_i, bx in enumerate((-0.700, 0.700)):
        # Front 2 stations (facing +Y, seated at Y = -0.92 m)
        build_dual_monitor_arm(f"bench_mon_f_{bx_i}", (bx, -0.140, 0.750), 0.0, M, root)
        build_ergo_task_chair(f"bench_chair_f_{bx_i}", (bx, -0.920, 0.0), math.pi, M, root)
        # Back 2 stations (facing -Y, seated at Y = +0.92 m)
        build_dual_monitor_arm(f"bench_mon_b_{bx_i}", (bx, 0.140, 0.750), math.pi, M, root)
        build_ergo_task_chair(f"bench_chair_b_{bx_i}", (bx, 0.920, 0.0), 0.0, M, root)

    return root

# ---------------------------------------------------------------- Variant 2: executive_l_desk_veneer
def build_executive_l_desk_veneer(x_offset, M):
    root = std.root("office_workstation__executive_l_desk_veneer", loc=(x_offset, 0, 0))

    # Real dimensions: ~2200 mm W x 1900 mm D x 750 mm desk height.
    # Main executive desk at front (-Y side, X = -1.10 to +1.10 m, Y = -0.65 to +0.30 m)
    # Return credenza along right side (+X side, X = +0.52 to +1.10 m, Y = -0.55 to +1.25 m)

    # 1. Main Executive Desk Top in American Walnut Veneer with 45-degree Chamfered Knife Edge (2200 x 950 x 38 mm at Z = 0.750 m)
    std.rbox("exec_main_top_upper", (2.200, 0.950, 0.022), (0, -0.175, 0.739), mat=M["walnut_veneer"], parent=root, bev=0.003, seg=2)
    std.rbox("exec_main_top_sub", (2.170, 0.920, 0.018), (0, -0.175, 0.719), mat=M["walnut_dark"], parent=root, bev=0.004, seg=2)

    # Left architectural slab gable leg (55 mm thick walnut slab + brushed brass floor sabot)
    std.rbox("exec_left_gable", (0.055, 0.900, 0.690), (-1.045, -0.175, 0.365), mat=M["walnut_veneer"], parent=root, bev=0.004, seg=2)
    std.rbox("exec_left_sabot", (0.062, 0.906, 0.025), (-1.045, -0.175, 0.0125), mat=M["brass_brushed"], parent=root, bev=0.002, seg=2)

    # Full-width Floating Architectural Modesty Panel on visitor (-Y) face with recessed brass reveal strip
    std.rbox("exec_modesty_panel", (2.020, 0.028, 0.520), (-0.010, -0.520, 0.430), mat=M["walnut_veneer"], parent=root, bev=0.003, seg=2)
    std.rbox("exec_brass_reveal", (2.022, 0.032, 0.018), (-0.010, -0.520, 0.700), mat=M["brass_brushed"], parent=root, bev=0.001, seg=2)

    # 2. Return Credenza Side Cabinet (580 mm W x 1800 mm D x 660 mm H at X = +0.800 m, Y = -0.55 to +1.25 m)
    std.rbox("credenza_plinth", (0.540, 1.760, 0.050), (0.800, 0.350, 0.025), mat=M["steel_anthracite"], parent=root, bev=0.002, seg=2)
    std.rbox("credenza_carcass", (0.580, 1.800, 0.585), (0.800, 0.350, 0.3425), mat=M["walnut_veneer"], parent=root, bev=0.004, seg=2)
    std.rbox("credenza_top", (0.600, 1.820, 0.025), (0.800, 0.350, 0.6475), mat=M["walnut_veneer"], parent=root, bev=0.003, seg=2)
    # Brushed brass bridge riser linking main top to credenza top
    std.rbox("credenza_riser", (0.420, 0.550, 0.050), (0.800, -0.175, 0.685), mat=M["brass_brushed"], parent=root, bev=0.003, seg=2)

    # Credenza drawers & cabinet doors facing inward (-X toward executive seated area)
    for dy_i, dy in enumerate((0.280, 0.720, 1.080)):
        if dy_i == 0:
            # 3-drawer stack
            for dz_i, dz in enumerate((0.160, 0.340, 0.520)):
                std.rbox(f"cred_drawer_{dz_i}", (0.018, 0.420, 0.165), (0.502, dy, dz), mat=M["walnut_dark"], parent=root, bev=0.002, seg=2)
                std.rbox(f"cred_pull_{dz_i}", (0.016, 0.160, 0.012), (0.486, dy, dz + 0.050), mat=M["brass_brushed"], parent=root, bev=0.002, seg=2)
        else:
            # Hinged credenza storage doors
            std.rbox(f"cred_door_{dy_i}", (0.018, 0.390, 0.530), (0.502, dy, 0.342), mat=M["walnut_dark"], parent=root, bev=0.002, seg=2)
            std.rbox(f"cred_door_pull_{dy_i}", (0.016, 0.012, 0.160), (0.486, dy - 0.140, 0.460), mat=M["brass_brushed"], parent=root, bev=0.002, seg=2)

    # 3. Stitched Saddle-Leather Desk Pad, Brushed Brass Grommet & Ultrawide Curved Monitor
    std.rbox("leather_desk_pad", (0.900, 0.480, 0.006), (-0.150, -0.020, 0.753), mat=M["leather_black"], parent=root, bev=0.002, seg=2)
    # Brushed brass rectangular cable grommet tray
    std.rbox("brass_grommet", (0.280, 0.095, 0.006), (-0.150, -0.450, 0.753), mat=M["brass_brushed"], parent=root, bev=0.002, seg=2)
    # Executive 34-inch Ultrawide Monitor on Brushed Brass Stand (facing +Y toward executive)
    cyl_axis("exec_mon_base", 0.115, 0.008, (-0.150, -0.420, 0.754), M["brass_brushed"], root, verts=20, bev=0.002)
    cyl_axis("exec_mon_neck", 0.018, 0.280, (-0.150, -0.440, 0.890), M["brass_brushed"], root, verts=14, bev=0.002)
    std.rbox("exec_mon_body", (0.815, 0.024, 0.360), (-0.150, -0.390, 1.045), mat=M["bezel_black"], parent=root, bev=0.004, seg=2)
    std.rbox("exec_mon_scr", (0.795, 0.004, 0.340), (-0.150, -0.378, 1.045), mat=M["screen_on"], parent=root, bev=0.001, seg=1)
    # Wireless brass/black keyboard & mouse
    std.rbox("exec_kbd", (0.320, 0.115, 0.010), (-0.210, -0.080, 0.761), mat=M["bezel_black"], parent=root, bev=0.002, seg=2)
    std.rbox("exec_mouse", (0.062, 0.108, 0.028), (0.060, -0.080, 0.768), mat=M["bezel_black"], parent=root, bev=0.006, seg=2)

    # 4. High-Back Cognac Leather Executive Chair (positioned behind desk at X = -0.150, Y = +0.580 m, facing -Y)
    ch = bpy.data.objects.new("exec_leather_chair", None)
    bpy.context.scene.collection.objects.link(ch)
    ch.parent = root
    ch.location = (-0.150, 0.580, 0.0)

    # Polished aluminium 5-star base
    cyl_axis("exec_ch_hub", 0.036, 0.070, (0, 0, 0.075), M["alu_polished"], ch, verts=14)
    for i in range(5):
        ang = i * (2 * math.pi / 5)
        lx, ly = 0.170 * math.sin(ang), 0.170 * math.cos(ang)
        leg = std.rbox(f"exec_ch_leg_{i}", (0.032, 0.330, 0.026), (lx, ly, 0.065), mat=M["alu_polished"], parent=ch, bev=0.004, seg=2)
        leg.rotation_euler = (0, 0, -ang)
        cx, cy = 0.320 * math.sin(ang), 0.320 * math.cos(ang)
        cyl_axis(f"exec_ch_castor_{i}", 0.028, 0.024, (cx, cy, 0.028), M["rubber_black"], ch, axis="X", verts=12, bev=0.002)

    cyl_axis("exec_ch_lift", 0.022, 0.350, (0, 0, 0.255), M["chrome"], ch, verts=14)
    # Plush leather seat & high-back ribbed cushions
    std.rbox("exec_ch_seat", (0.540, 0.510, 0.085), (0, -0.020, 0.485), mat=M["leather_cognac"], parent=ch, bev=0.022, seg=3)
    std.rbox("exec_ch_back_shell", (0.520, 0.035, 0.680), (0, 0.235, 0.820), mat=M["walnut_veneer"], parent=ch, bev=0.012, seg=2, rot=(math.radians(-8), 0, 0))
    for ri, rz in enumerate((0.580, 0.720, 0.860, 1.020)):
        ry = 0.205 + (rz - 0.580) * math.sin(math.radians(8))
        std.rbox(f"exec_ch_pad_{ri}", (0.490, 0.065, 0.130), (0, ry, rz), mat=M["leather_cognac"], parent=ch, bev=0.020, seg=3, rot=(math.radians(-8), 0, 0))
    # Closed-loop polished aluminium armrests with leather top caps
    for s_idx, sx in enumerate((-0.285, 0.285)):
        std.rbox(f"exec_ch_arm_v_{s_idx}", (0.026, 0.340, 0.200), (sx, 0.020, 0.590), mat=M["alu_polished"], parent=ch, bev=0.006, seg=2)
        std.rbox(f"exec_ch_arm_pad_{s_idx}", (0.055, 0.280, 0.024), (sx, 0.010, 0.695), mat=M["leather_cognac"], parent=ch, bev=0.006, seg=2)

    return root

# ---------------------------------------------------------------- Variant 3: height_adjustable_sit_stand
def build_height_adjustable_sit_stand(x_offset, M):
    root = std.root("office_workstation__height_adjustable_sit_stand", loc=(x_offset, 0, 0))

    # Real dimensions: 1600 mm W x 800 mm D x 650-1250 mm H (posed at active sit-stand height Z = 0.980 m).
    desk_z = 0.980

    # 1. Dual-Motor 3-Stage Telescopic T-Leg Columns & Bevelled Steel Feet (at X = -0.650, +0.650 m)
    for li, lx in enumerate((-0.650, 0.650)):
        # Heavy steel foot runner (720 mm long along Y)
        std.rbox(f"sitstand_foot_{li}", (0.075, 0.720, 0.028), (lx, 0, 0.020), mat=M["steel_white"], parent=root, bev=0.005, seg=2)
        for fy in (-0.310, 0.310):
            cyl_axis(f"sitstand_glide_{li}_{fy:.2f}", 0.024, 0.012, (lx, fy, 0.006), M["rubber_black"], root, verts=12)
        # 3-Stage rectangular telescopic lifting column: outer (Z = 0.034..0.420), mid (Z = 0.380..0.720), inner (Z = 0.680..0.950)
        std.rbox(f"col_stage1_{li}", (0.065, 0.095, 0.390), (lx, 0, 0.229), mat=M["steel_white"], parent=root, bev=0.004, seg=2)
        std.rbox(f"col_stage2_{li}", (0.055, 0.082, 0.360), (lx, 0, 0.550), mat=M["steel_white"], parent=root, bev=0.003, seg=2)
        std.rbox(f"col_stage3_{li}", (0.045, 0.070, 0.300), (lx, 0, 0.800), mat=M["steel_white"], parent=root, bev=0.003, seg=2)
        # Top motor housing box & cantilever support bracket
        std.rbox(f"motor_box_{li}", (0.095, 0.160, 0.055), (lx, 0, desk_z - 0.055), mat=M["steel_anthracite"], parent=root, bev=0.004, seg=2)
        std.rbox(f"top_cantilever_{li}", (0.060, 0.580, 0.030), (lx, 0, desk_z - 0.042), mat=M["steel_white"], parent=root, bev=0.003, seg=2)

    # Expandable central crossbar rails & motor control box under desktop
    std.rbox("sitstand_crossbar_f", (1.240, 0.030, 0.040), (0, -0.065, desk_z - 0.048), mat=M["steel_white"], parent=root, bev=0.002, seg=2)
    std.rbox("sitstand_crossbar_b", (1.240, 0.030, 0.040), (0, 0.065, desk_z - 0.048), mat=M["steel_white"], parent=root, bev=0.002, seg=2)
    std.rbox("motor_controller_box", (0.260, 0.105, 0.038), (0, 0, desk_z - 0.048), mat=M["bezel_black"], parent=root, bev=0.003, seg=2)

    # 2. Natural White Oak Butcher-Block Desktop (1600 x 800 x 28 mm at Z = 0.980 m) with Rear Cable Scallop
    std.rbox("sitstand_oak_top", (1.600, 0.800, 0.028), (0, 0, desk_z - 0.014), mat=M["oak_edge"], parent=root, bev=0.004, seg=2)

    # 3. Programmable Digital Memory Paddle Controller with Cyan OLED Height Readout (front right user edge, +Y side)
    std.rbox("memory_paddle_body", (0.145, 0.065, 0.018), (0.580, 0.390, desk_z - 0.035), mat=M["bezel_black"], parent=root, bev=0.003, seg=2, rot=(math.radians(12), 0, 0))
    std.rbox("memory_oled_screen", (0.038, 0.004, 0.012), (0.545, 0.422, desk_z - 0.035), mat=M["led_readout"], parent=root, bev=0.001, seg=1)
    for bi in range(4):
        std.rbox(f"mem_btn_{bi}", (0.014, 0.006, 0.008), (0.575 + bi * 0.018, 0.422, desk_z - 0.035), mat=M["alu_polished"], parent=root, bev=0.001, seg=1)

    # 4. Under-Desk Powder-Coated Cable Management Tray & Suspended Swivel CPU Holder with Mid-Tower PC
    std.rbox("sitstand_cable_tray", (1.100, 0.140, 0.085), (-0.080, -0.260, desk_z - 0.085), mat=M["steel_white"], parent=root, bev=0.003, seg=2)
    # Suspended CPU bracket + workstation tower under left side (X = -0.460 m)
    std.rbox("cpu_mount_rail", (0.080, 0.420, 0.025), (-0.460, 0.020, desk_z - 0.040), mat=M["steel_anthracite"], parent=root, bev=0.002, seg=2)
    std.rbox("cpu_strap_v", (0.022, 0.035, 0.460), (-0.345, 0.020, desk_z - 0.270), mat=M["steel_anthracite"], parent=root, bev=0.002, seg=2)
    std.rbox("cpu_bottom_cradle", (0.230, 0.400, 0.020), (-0.460, 0.020, desk_z - 0.495), mat=M["steel_anthracite"], parent=root, bev=0.003, seg=2)
    std.rbox("workstation_pc_tower", (0.205, 0.430, 0.430), (-0.460, 0.020, desk_z - 0.270), mat=M["bezel_black"], parent=root, bev=0.005, seg=2)
    cyl_axis("pc_power_led", 0.006, 0.004, (-0.460, 0.236, desk_z - 0.110), M["led_readout"], root, axis="Y", verts=10)

    # 5. Articulated Single Gas-Spring Monitor Arm with 27" 4K Display (facing user at +Y)
    cyl_axis("ss_arm_base", 0.042, 0.035, (0, -0.350, desk_z + 0.017), M["steel_white"], root, verts=16)
    std.rbox("ss_arm_lower", (0.034, 0.240, 0.034), (-0.080, -0.260, desk_z + 0.140), mat=M["steel_white"], parent=root, bev=0.004, seg=2, rot=(math.radians(32), 0, math.radians(-25)))
    std.rbox("ss_arm_upper", (0.030, 0.220, 0.030), (-0.040, -0.180, desk_z + 0.260), mat=M["steel_white"], parent=root, bev=0.004, seg=2, rot=(math.radians(-15), 0, math.radians(25)))
    std.rbox("ss_monitor_body", (0.615, 0.022, 0.365), (0, -0.120, desk_z + 0.270), mat=M["bezel_black"], parent=root, bev=0.004, seg=2)
    std.rbox("ss_monitor_scr", (0.595, 0.004, 0.345), (0, -0.108, desk_z + 0.270), mat=M["screen_on"], parent=root, bev=0.001, seg=1)
    std.rbox("ss_kbd", (0.310, 0.115, 0.010), (-0.040, 0.180, desk_z + 0.005), mat=M["alu_polished"], parent=root, bev=0.002, seg=2)
    std.rbox("ss_mouse", (0.060, 0.105, 0.028), (0.200, 0.180, desk_z + 0.014), mat=M["bezel_black"], parent=root, bev=0.006, seg=2)

    # 6. Ergonomic Active Perching Balance Stool (at X = +0.050, Y = +0.580 m, tilted 6 deg forward)
    stool = bpy.data.objects.new("active_balance_stool", None)
    bpy.context.scene.collection.objects.link(stool)
    stool.parent = root
    stool.location = (0.050, 0.580, 0.0)
    stool.rotation_euler = (math.radians(-6), 0, 0)

    # Weighted dome rocker base (Ø380 mm)
    cyl_axis("stool_dome_base", 0.190, 0.045, (0, 0, 0.025), M["rubber_black"], stool, verts=24, bev=0.015, seg=3)
    cyl_axis("stool_stem_outer", 0.032, 0.380, (0, 0, 0.230), M["steel_white"], stool, verts=16, bev=0.002)
    cyl_axis("stool_stem_inner", 0.022, 0.280, (0, 0, 0.510), M["chrome"], stool, verts=16, bev=0.001)
    # Contoured triangular/round upholstered saddle perch pad with release ring (at Z = 0.660 m)
    cyl_axis("stool_release_collar", 0.120, 0.018, (0, 0, 0.625), M["steel_anthracite"], stool, verts=20, bev=0.004)
    cyl_axis("stool_seat_cushion", 0.185, 0.065, (0, 0, 0.665), M["stool_fabric"], stool, verts=24, bev=0.022, seg=3)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building office_workstation (3 variants)...")
    r_bench    = build_benching_4person_acoustic(0.0, M)
    r_exec     = build_executive_l_desk_veneer(3.8, M)
    r_sitstand = build_height_adjustable_sit_stand(6.8, M)
    roots = [r_bench, r_exec, r_sitstand]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total office_workstation tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("office_workstation", roots, here=HERE,
                    proof_views=((-35, 16), (0, 10), (145, 18)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED office_workstation: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
