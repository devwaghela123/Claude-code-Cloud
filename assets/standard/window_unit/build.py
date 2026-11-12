"""window_unit: Architectural window unit with frame (Asset #29).
Conventions (README.md):
- Origin: (0, 0, 0) at bottom centre of window sill. Front faces -Y.
- Metres, Z up, real-world scale (±5 mm).
- 3 Variants (AAMA / WDMA / CSA 101, BS 6375, IS 1081):
    1. sliding_2track: 2-track 2-panel powder-coated aluminium sliding window (1200 x 1200 mm),
       interlocking meeting stiles with brush pile seals, bottom track with nylon rollers,
       drainage weep holes with hooded baffle caps, and 6 mm toughened safety glass.
    2. casement_transom: Architectural casement window (900 x 1500 mm), thermally broken
       aluminium frame, side-hung operable sash with multi-point espagnolette locking handle,
       top awning transom vent, and 24 mm Double Glazed Unit (DGU) with tinted reflective coating.
    3. fixed_picture: Commercial floor-to-ceiling fixed picture window (1800 x 2400 mm),
       heavy structural aluminium mullion (150 x 50 mm), polyamide thermal break barrier,
       EPDM structural wedge gaskets, and 13.52 mm solar-control laminated glass.

Roots:
- STD_window_unit__sliding_2track
- STD_window_unit__casement_transom
- STD_window_unit__fixed_picture

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python /Users/devwaghela/JIVO\ DESK/Claude-code-Cloud/assets/standard/window_unit/build.py
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", verts=24, bev=0.002, seg=2, cap=True):
    rot = (0, 0, 0)
    if axis == "X":
        rot = (0, math.pi / 2, 0)
    elif axis == "Y":
        rot = (math.pi / 2, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Aluminium finishes
    m_powder_anthracite = std._principled("powder_coat_anthracite", S("#323538"), rough=0.45, noise=0.06, bump=0.04)
    m_powder_black      = std._principled("powder_coat_matte_black", S("#1C1D1E"), rough=0.48, noise=0.05)
    m_alum_comm_bronze  = std._principled("alum_comm_bronze", S("#3B342E"), rough=0.38, metal=0.7, noise=0.06)
    m_alum_mill         = std._principled("alum_track_mill", S("#B0B4B7"), rough=0.32, metal=0.85, noise=0.04)

    # Glazing
    m_glass_toughened   = std._principled("glass_toughened_clear", (0.95, 0.98, 0.96), rough=0.015, trans=1.0, ior=1.52, noise=0.0)
    m_glass_dgu_tint    = std._principled("glass_dgu_tinted", S("#547078"), rough=0.015, trans=0.88, ior=1.54, noise=0.0)
    m_glass_laminated   = std._principled("glass_laminated_solar", S("#425862"), rough=0.010, trans=0.85, ior=1.53, noise=0.0)

    # Weatherseals & plastics
    m_epdm_black        = std._principled("epdm_gasket_black", S("#18191B"), rough=0.68, noise=0.03)
    m_wool_pile         = std._principled("wool_pile_grey", S("#4A4C4E"), rough=0.90, noise=0.15)
    m_nylon_white       = std._principled("nylon_roller_white", S("#EEEEEC"), rough=0.35, noise=0.02)
    m_polyamide_tb      = std._principled("polyamide_thermal_break", S("#1F2022"), rough=0.75, noise=0.05)
    m_weep_cap          = std._principled("plastic_weep_cap", S("#282A2C"), rough=0.40, noise=0.02)

    # Hardware & Metals
    m_stainless         = std.M("stainless")
    m_bronze_hardware   = std._principled("bronze_architectural", S("#856846"), rough=0.25, metal=0.95, noise=0.04)

    return dict(
        powder_anthracite=m_powder_anthracite,
        powder_black=m_powder_black,
        alum_comm_bronze=m_alum_comm_bronze,
        alum_mill=m_alum_mill,
        glass_toughened=m_glass_toughened,
        glass_dgu_tint=m_glass_dgu_tint,
        glass_laminated=m_glass_laminated,
        epdm_black=m_epdm_black,
        wool_pile=m_wool_pile,
        nylon_white=m_nylon_white,
        polyamide_tb=m_polyamide_tb,
        weep_cap=m_weep_cap,
        stainless=m_stainless,
        bronze_hardware=m_bronze_hardware,
    )

# ---------------------------------------------------------------- Variant 1: 2-Track 2-Panel Sliding Window (1200 x 1200 mm)
def build_sliding_2track(x_offset, M):
    root = std.root("window_unit__sliding_2track", loc=(x_offset, 0, 0))

    W = 1.200  # 1200 mm width
    H = 1.200  # 1200 mm height
    D = 0.080  # 80 mm outer frame depth (2-track)
    F = 0.040  # 40 mm outer frame face width

    # 1. Outer Frame (Sill, Head, Left Jamb, Right Jamb)
    # Sill (Z = 0.000 to F)
    std.rbox("frame_sill", (W, D, F), (0, 0, F / 2.0), mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Head (Z = H - F to H)
    std.rbox("frame_head", (W, D, F), (0, 0, H - F / 2.0), mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Left Jamb (X = -W/2 to -W/2 + F)
    std.rbox("frame_jamb_left", (F, D, H - 2 * F), (-W / 2.0 + F / 2.0, 0, H / 2.0),
             mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Right Jamb (X = W/2 - F to W/2)
    std.rbox("frame_jamb_right", (F, D, H - 2 * F), (W / 2.0 - F / 2.0, 0, H / 2.0),
             mat=M["powder_anthracite"], parent=root, bev=0.002)

    # 2. Dual Sliding Rails on Sill (Stainless / Extruded aluminium tracks)
    y_track_outer = -D / 4.0  # outer track (Y = -0.020 m)
    y_track_inner =  D / 4.0  # inner track (Y = +0.020 m)
    for ti, ty in enumerate((y_track_outer, y_track_inner)):
        # Raised guide rail rib
        cyl_axis(f"sill_rail_rib_{ti}", 0.003, W - 2 * F, (0, ty, F + 0.003),
                 M["alum_mill"], root, axis="X", verts=16, bev=0.0005)

    # 3. Two Sliding Sash Panels (Overlapping in center)
    sash_w = (W - 2 * F + 0.060) / 2.0  # 610 mm wide (60 mm interlock overlap)
    sash_h = H - 2 * F - 0.012          # 1108 mm high
    sash_d = 0.032                      # 32 mm sash profile depth
    sash_f = 0.045                      # 45 mm sash frame face
    z_sash_ctr = H / 2.0

    # Panel A: Left Outer Sash (runs on y_track_outer)
    x_sash_a = -W / 4.0 + 0.015
    # Sash perimeter frame
    # Bottom rail
    std.rbox("sash_a_bottom", (sash_w, sash_d, sash_f), (x_sash_a, y_track_outer, F + 0.006 + sash_f / 2.0),
             mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Top rail
    std.rbox("sash_a_top", (sash_w, sash_d, sash_f), (x_sash_a, y_track_outer, H - F - 0.006 - sash_f / 2.0),
             mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Outer side stile
    std.rbox("sash_a_stile_outer", (sash_f, sash_d, sash_h - 2 * sash_f),
             (x_sash_a - sash_w / 2.0 + sash_f / 2.0, y_track_outer, z_sash_ctr),
             mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Interlocking meeting stile (central)
    std.rbox("sash_a_stile_interlock", (sash_f, sash_d, sash_h - 2 * sash_f),
             (x_sash_a + sash_w / 2.0 - sash_f / 2.0, y_track_outer, z_sash_ctr),
             mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Interlock hook fin
    std.rbox("sash_a_hook_fin", (0.008, 0.012, sash_h),
             (x_sash_a + sash_w / 2.0 - 0.004, y_track_outer + 0.016, z_sash_ctr),
             mat=M["powder_anthracite"], parent=root, bev=0.001)

    # Glass pane A: 6 mm toughened glass
    std.rbox("glass_pane_a", (sash_w - 2 * sash_f + 0.016, 0.006, sash_h - 2 * sash_f + 0.016),
             (x_sash_a, y_track_outer, z_sash_ctr), mat=M["glass_toughened"], parent=root)
    # EPDM perimeter glazing gasket beads
    std.rbox("gasket_a_bead", (sash_w - 2 * sash_f, 0.010, sash_h - 2 * sash_f),
             (x_sash_a, y_track_outer, z_sash_ctr), mat=M["epdm_black"], parent=root, bev=0.001)

    # Panel B: Right Inner Sash (runs on y_track_inner)
    x_sash_b = W / 4.0 - 0.015
    # Bottom rail
    std.rbox("sash_b_bottom", (sash_w, sash_d, sash_f), (x_sash_b, y_track_inner, F + 0.006 + sash_f / 2.0),
             mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Top rail
    std.rbox("sash_b_top", (sash_w, sash_d, sash_f), (x_sash_b, y_track_inner, H - F - 0.006 - sash_f / 2.0),
             mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Outer side stile
    std.rbox("sash_b_stile_outer", (sash_f, sash_d, sash_h - 2 * sash_f),
             (x_sash_b + sash_w / 2.0 - sash_f / 2.0, y_track_inner, z_sash_ctr),
             mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Interlocking meeting stile (central)
    std.rbox("sash_b_stile_interlock", (sash_f, sash_d, sash_h - 2 * sash_f),
             (x_sash_b - sash_w / 2.0 + sash_f / 2.0, y_track_inner, z_sash_ctr),
             mat=M["powder_anthracite"], parent=root, bev=0.002)
    # Interlock hook fin
    std.rbox("sash_b_hook_fin", (0.008, 0.012, sash_h),
             (x_sash_b - sash_w / 2.0 + 0.004, y_track_inner - 0.016, z_sash_ctr),
             mat=M["powder_anthracite"], parent=root, bev=0.001)

    # Glass pane B: 6 mm toughened glass
    std.rbox("glass_pane_b", (sash_w - 2 * sash_f + 0.016, 0.006, sash_h - 2 * sash_f + 0.016),
             (x_sash_b, y_track_inner, z_sash_ctr), mat=M["glass_toughened"], parent=root)
    # EPDM perimeter glazing gasket beads
    std.rbox("gasket_b_bead", (sash_w - 2 * sash_f, 0.010, sash_h - 2 * sash_f),
             (x_sash_b, y_track_inner, z_sash_ctr), mat=M["epdm_black"], parent=root, bev=0.001)

    # 4. Hardware: Sliding Crescent Sash Lock on Meeting Stile
    std.rbox("crescent_lock_body", (0.024, 0.035, 0.090),
             (x_sash_b - sash_w / 2.0 + 0.018, y_track_inner + sash_d / 2.0 + 0.012, z_sash_ctr),
             mat=M["stainless"], parent=root, bev=0.002)
    cyl_axis("crescent_lock_cam", 0.012, 0.025,
             (x_sash_b - sash_w / 2.0 + 0.018, y_track_inner + sash_d / 2.0 + 0.016, z_sash_ctr),
             M["stainless"], root, axis="Z", verts=16, bev=0.001)

    # 5. Concealed Nylon Rollers on Bottom Rails
    for rx in (-sash_w / 2.0 + 0.080, sash_w / 2.0 - 0.080):
        cyl_axis(f"roller_a_{rx:.2f}", 0.014, 0.010, (x_sash_a + rx, y_track_outer, F + 0.010),
                 M["nylon_white"], root, axis="Y", verts=16)
        cyl_axis(f"roller_b_{rx:.2f}", 0.014, 0.010, (x_sash_b + rx, y_track_inner, F + 0.010),
                 M["nylon_white"], root, axis="Y", verts=16)

    # 6. Exterior Drainage Weep Holes with Hooded Baffle Caps
    # 2 weep slots on exterior sill face (Y = -D/2 = -0.040 m, Z = 0.015 m)
    for wx in (-0.350, 0.350):
        # Weep slot hole
        std.rbox(f"weep_slot_{wx:.2f}", (0.030, 0.004, 0.008), (wx, -D / 2.0 - 0.002, 0.015),
                 mat=M["epdm_black"], parent=root)
        # Hooded plastic baffle cap
        std.rbox(f"weep_baffle_hood_{wx:.2f}", (0.036, 0.008, 0.014), (wx, -D / 2.0 - 0.006, 0.018),
                 mat=M["weep_cap"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 2: Casement Window with Transom & DGU (900 x 1500 mm)
def build_casement_transom(x_offset, M):
    root = std.root("window_unit__casement_transom", loc=(x_offset, 0, 0))

    W = 0.900  # 900 mm width
    H = 1.500  # 1500 mm height
    D = 0.065  # 65 mm frame depth
    F = 0.045  # 45 mm frame face
    z_transom = 1.100  # transom bar at 1100 mm height

    # 1. Outer Frame (Sill, Head, Jambs)
    std.rbox("casement_sill", (W, D, F), (0, 0, F / 2.0), mat=M["powder_black"], parent=root, bev=0.002)
    std.rbox("casement_head", (W, D, F), (0, 0, H - F / 2.0), mat=M["powder_black"], parent=root, bev=0.002)
    std.rbox("casement_jamb_l", (F, D, H - 2 * F), (-W / 2.0 + F / 2.0, 0, H / 2.0),
             mat=M["powder_black"], parent=root, bev=0.002)
    std.rbox("casement_jamb_r", (F, D, H - 2 * F), ( W / 2.0 - F / 2.0, 0, H / 2.0),
             mat=M["powder_black"], parent=root, bev=0.002)

    # 2. Horizontal Transom Mullion Bar (at Z = 1.100 m)
    std.rbox("transom_bar", (W - 2 * F, D, F), (0, 0, z_transom), mat=M["powder_black"], parent=root, bev=0.002)
    # Polyamide thermal break strip in transom
    std.rbox("transom_tb_strip", (W - 2 * F, 0.015, F - 0.010), (0, 0, z_transom), mat=M["polyamide_tb"], parent=root)

    # 3. Lower Side-Hung Operable Casement Sash (Bay Z = F to z_transom - F/2)
    case_w = W - 2 * F - 0.012  # 798 mm wide
    case_h = z_transom - F / 2.0 - F - 0.012  # 1010 mm high
    case_d = 0.045
    case_f = 0.055
    z_case_ctr = (F + z_transom - F / 2.0) / 2.0

    # Casement sash rails and stiles
    std.rbox("case_sash_bot", (case_w, case_d, case_f), (0, 0, F + 0.006 + case_f / 2.0),
             mat=M["powder_black"], parent=root, bev=0.002)
    std.rbox("case_sash_top", (case_w, case_d, case_f), (0, 0, z_transom - F / 2.0 - 0.006 - case_f / 2.0),
             mat=M["powder_black"], parent=root, bev=0.002)
    std.rbox("case_sash_left", (case_f, case_d, case_h - 2 * case_f), (-case_w / 2.0 + case_f / 2.0, 0, z_case_ctr),
             mat=M["powder_black"], parent=root, bev=0.002)
    std.rbox("case_sash_right", (case_f, case_d, case_h - 2 * case_f), ( case_w / 2.0 - case_f / 2.0, 0, z_case_ctr),
             mat=M["powder_black"], parent=root, bev=0.002)

    # 24 mm Double Glazed Unit (DGU) with tinted reflective glass
    # 6 mm outer pane + 12 mm argon spacer + 6 mm inner pane
    std.rbox("dgu_glass_casement", (case_w - 2 * case_f + 0.016, 0.024, case_h - 2 * case_f + 0.016),
             (0, 0, z_case_ctr), mat=M["glass_dgu_tint"], parent=root)
    # Warm-edge black perimeter spacer bar inside DGU
    std.rbox("dgu_spacer_casement", (case_w - 2 * case_f + 0.010, 0.012, case_h - 2 * case_f + 0.010),
             (0, 0, z_case_ctr), mat=M["epdm_black"], parent=root, bev=0.001)

    # Dual EPDM Compression Gaskets around Casement
    std.rbox("case_gasket_outer", (case_w + 0.006, case_d + 0.004, case_h + 0.006),
             (0, 0, z_case_ctr), mat=M["epdm_black"], parent=root, bev=0.001)

    # 4. Multi-Point Espagnolette Locking Handle on Right Stile
    x_handle = case_w / 2.0 - 0.020
    std.rbox("espad_escutcheon", (0.026, 0.012, 0.140), (x_handle, D / 2.0 + 0.006, z_case_ctr),
             mat=M["bronze_hardware"], parent=root, bev=0.002)
    # Architectural ergonomic cranked lever handle
    cyl_axis("espad_lever_spindle", 0.009, 0.028, (x_handle, D / 2.0 + 0.020, z_case_ctr),
             M["bronze_hardware"], root, axis="Y", verts=16, bev=0.001)
    std.rbox("espad_lever_grip", (0.016, 0.016, 0.120), (x_handle, D / 2.0 + 0.034, z_case_ctr - 0.050),
             mat=M["bronze_hardware"], parent=root, bev=0.002)

    # Concealed Stainless Friction Stay Hinges (4-bar hinge mechanism on Left Jamb)
    for hz in (F + 0.060, z_transom - F / 2.0 - 0.060):
        std.rbox(f"friction_stay_bar_{hz:.2f}", (0.012, 0.040, 0.010),
                 (-W / 2.0 + F + 0.006, 0, hz), mat=M["stainless"], parent=root, bev=0.001)

    # 5. Upper Top-Hung Awning Transom Vent (Bay Z = z_transom + F/2 to H - F)
    awn_w = W - 2 * F - 0.012  # 798 mm wide
    awn_h = H - F - (z_transom + F / 2.0) - 0.012  # 310 mm high
    z_awn_ctr = (z_transom + F / 2.0 + H - F) / 2.0

    # Awning sash frame
    std.rbox("awn_sash_bot", (awn_w, case_d, case_f), (0, 0, z_transom + F / 2.0 + 0.006 + case_f / 2.0),
             mat=M["powder_black"], parent=root, bev=0.002)
    std.rbox("awn_sash_top", (awn_w, case_d, case_f), (0, 0, H - F - 0.006 - case_f / 2.0),
             mat=M["powder_black"], parent=root, bev=0.002)
    std.rbox("awn_sash_l", (case_f, case_d, awn_h - 2 * case_f), (-awn_w / 2.0 + case_f / 2.0, 0, z_awn_ctr),
             mat=M["powder_black"], parent=root, bev=0.002)
    std.rbox("awn_sash_r", (case_f, case_d, awn_h - 2 * case_f), ( awn_w / 2.0 - case_f / 2.0, 0, z_awn_ctr),
             mat=M["powder_black"], parent=root, bev=0.002)

    # 24 mm DGU for awning transom
    std.rbox("dgu_glass_awning", (awn_w - 2 * case_f + 0.016, 0.024, awn_h - 2 * case_f + 0.016),
             (0, 0, z_awn_ctr), mat=M["glass_dgu_tint"], parent=root)
    # Awning bottom cam handle
    std.rbox("awning_latch_cam", (0.020, 0.015, 0.060), (0, D / 2.0 + 0.008, z_transom + F / 2.0 + 0.040),
             mat=M["bronze_hardware"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 3: Commercial Fixed Picture Window (1800 x 2400 mm)
def build_fixed_picture(x_offset, M):
    root = std.root("window_unit__fixed_picture", loc=(x_offset, 0, 0))

    W = 1.800  # 1800 mm width
    H = 2.400  # 2400 mm height
    D = 0.150  # 150 mm structural curtain wall mullion depth
    F = 0.050  # 50 mm sightline face width

    # 1. Outer Heavy Perimeter Framing (Sill, Head, Left Jamb, Right Jamb)
    std.rbox("comm_sill", (W, D, F), (0, 0, F / 2.0), mat=M["alum_comm_bronze"], parent=root, bev=0.003)
    std.rbox("comm_head", (W, D, F), (0, 0, H - F / 2.0), mat=M["alum_comm_bronze"], parent=root, bev=0.003)
    std.rbox("comm_jamb_l", (F, D, H - 2 * F), (-W / 2.0 + F / 2.0, 0, H / 2.0),
             mat=M["alum_comm_bronze"], parent=root, bev=0.003)
    std.rbox("comm_jamb_r", (F, D, H - 2 * F), ( W / 2.0 - F / 2.0, 0, H / 2.0),
             mat=M["alum_comm_bronze"], parent=root, bev=0.003)

    # 2. Central Heavy Vertical Structural Mullion (150 x 50 mm)
    std.rbox("comm_mullion_ctr", (F, D, H - 2 * F), (0, 0, H / 2.0),
             mat=M["alum_comm_bronze"], parent=root, bev=0.003)

    # 3. Polyamide Thermal Break Struts (14.8 mm continuous insulating barrier)
    # Center mullion thermal break
    std.rbox("mullion_tb_strut", (F - 0.010, 0.015, H - 2 * F), (0, 0, H / 2.0), mat=M["polyamide_tb"], parent=root)
    # Perimeter thermal breaks
    std.rbox("sill_tb_strut", (W - 2 * F, 0.015, F - 0.010), (0, 0, F / 2.0), mat=M["polyamide_tb"], parent=root)
    std.rbox("head_tb_strut", (W - 2 * F, 0.015, F - 0.010), (0, 0, H - F / 2.0), mat=M["polyamide_tb"], parent=root)

    # 4. Two Large Architectural Picture Glass Panes (840 x 2300 mm daylight opening each)
    lite_w = (W - 3 * F) / 2.0  # 825 mm daylight width (+ 20 mm glass pocket overlap = 845 mm)
    lite_h = H - 2 * F + 0.020  # 2320 mm glass height
    lite_th = 0.0135            # 13.52 mm laminated safety glass
    z_glass_ctr = H / 2.0

    for li, lx in enumerate((-(W / 4.0 - F / 4.0), (W / 4.0 - F / 4.0))):
        # 13.52 mm Solar-Control Laminated Glass
        std.rbox(f"picture_glass_{li}", (lite_w + 0.020, lite_th, lite_h),
                 (lx, 0, z_glass_ctr), mat=M["glass_laminated"], parent=root)
        # Structural EPDM exterior and interior wedge gaskets
        std.rbox(f"epdm_wedge_ext_{li}", (lite_w, 0.012, lite_h - 0.020),
                 (lx, -lite_th / 2.0 - 0.006, z_glass_ctr), mat=M["epdm_black"], parent=root, bev=0.001)
        std.rbox(f"epdm_wedge_int_{li}", (lite_w, 0.012, lite_h - 0.020),
                 (lx,  lite_th / 2.0 + 0.006, z_glass_ctr), mat=M["epdm_black"], parent=root, bev=0.001)

    # 5. Exterior Pressure Plates and Snap-on Face Caps
    # Central vertical snap-on cap (50 x 15 mm)
    std.rbox("snap_cap_ctr_vert", (F, 0.015, H), (0, -D / 2.0 - 0.0075, H / 2.0),
             mat=M["alum_comm_bronze"], parent=root, bev=0.001)
    # Perimeter snap-on caps
    std.rbox("snap_cap_sill", (W, 0.015, F), (0, -D / 2.0 - 0.0075, F / 2.0),
             mat=M["alum_comm_bronze"], parent=root, bev=0.001)
    std.rbox("snap_cap_head", (W, 0.015, F), (0, -D / 2.0 - 0.0075, H - F / 2.0),
             mat=M["alum_comm_bronze"], parent=root, bev=0.001)
    std.rbox("snap_cap_jamb_l", (F, 0.015, H - 2 * F), (-W / 2.0 + F / 2.0, -D / 2.0 - 0.0075, H / 2.0),
             mat=M["alum_comm_bronze"], parent=root, bev=0.001)
    std.rbox("snap_cap_jamb_r", (F, 0.015, H - 2 * F), ( W / 2.0 - F / 2.0, -D / 2.0 - 0.0075, H / 2.0),
             mat=M["alum_comm_bronze"], parent=root, bev=0.001)

    # 6. Sub-Sill Flashing Channel with Drainage Drip Lip
    std.rbox("sub_sill_flashing", (W + 0.040, D + 0.040, 0.010),
             (0, -0.015, -0.005), mat=M["alum_comm_bronze"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building window_unit (3 variants)...")
    # Position variants centered along X: -2.200 m, 0.000 m, +2.200 m
    r_sliding   = build_sliding_2track(  -2.200, M)
    r_casement  = build_casement_transom( 0.000, M)
    r_picture   = build_fixed_picture(    2.200, M)
    roots = [r_sliding, r_casement, r_picture]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total window_unit tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("window_unit", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.15)
    elapsed = time.time() - t0
    print(f"FINISHED window_unit: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
