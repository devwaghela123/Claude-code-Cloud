"""AVITOR Standard Kit: hvac_shaft (Tier 3 building fabric, asset #22).
Louvred HVAC service shaft / ledge for high-rise residential & commercial buildings.

CRITICAL CONSTRAINT:
  Must fit the AVITOR 5 TR unit (dimensions 990 x 460 x 1450 mm) in its home position
  with louvres facing the fan, a service door, and pipes rising inside!

Variants:
  1. precast_concrete: High-rise residential HVAC ledge with precast concrete sidewalls,
     cantilever floor slab, structural drop beam, aluminium storm louvres facing the AVITOR fan,
     fire-rated acoustic service door, and 4 MEP riser pipes (CHW supply, CHW return, drain, power).
  2. aluminium_louvre: Architectural full-height aerofoil louvre enclosure (55% free area)
     with insect mesh, structural steel subframe, integrated louvred access door, and AVITOR 5 TR unit installed.
  3. steel_grating: Industrial plant deck shaft with heavy-duty galvanized steel bar grating floor,
     steel channel curbs, perimeter handrail with kickplate, acoustic louvres, and rising MEP lines.

Sources:
  - AVITOR 5 TR Unit Dimensions: 990 x 460 x 1450 mm (Slide 10 Deck & SPEC.md).
  - High-Rise Residential AC Ledge Architectural Design Standards (CPWD / NBC India 2016).
  - Colt International Storm & Acoustic Louvre Systems (Universal Louvre 1UL).
  - Fisher & Ludlow Industrial Bar Grating Standards (19-W-4 Galvanized Steel Grating).

Origin: (0, 0, 0) at floor centre. Front facade at Y = -0.60 m facing -Y.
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
    # Concrete & Architectural Finishes
    m_concrete = std._principled("hs_concrete_precast", S("#85837F"), rough=0.82, noise=0.16, bump=0.08)
    m_concrete_dark = std._principled("hs_concrete_dark", S("#6B6966"), rough=0.85, noise=0.18, bump=0.10)
    m_membrane = std._principled("hs_waterproof_membrane", S("#2B2C2D"), rough=0.75, noise=0.10, bump=0.05)
    
    # Metals & Structural Steel
    m_galv = std.M("galvanized")
    m_steel = std.M("steel_brushed")
    m_steel_dark = std._principled("hs_steel_dark", S("#2E3033"), rough=0.38, metal=0.8, noise=0.06)
    m_aluminium = std.M("stainless")
    m_louvre_dark = std._principled("hs_louvre_bronze", S("#38393C"), rough=0.35, noise=0.04)
    m_chrome = std.M("chrome")
    m_brass = std.M("brass")
    m_rubber = std.M("rubber")
    m_black = std.M("black_plastic")

    # MEP & Machine materials
    m_avitor_body = std.M("powder_coat")
    m_avitor_grille = std._principled("hs_avitor_grille", S("#CFCCC4"), rough=0.38, noise=0.04)
    m_fin_coil = std.M("aluminium_fin")
    m_copper = std.M("copper")
    m_pipe_blue = std.M("jacket_blue")
    m_pipe_red = std.M("jacket_red")
    m_drain_grey = std.M("upvc_grey")
    m_firestop_red = std._principled("hs_firestop_collar", S("#B71C1C"), rough=0.45, noise=0.04)
    m_conduit_galv = std.M("galvanized")
    m_mesh = std._principled("hs_insect_mesh", S("#55585C"), rough=0.6, metal=0.8, noise=0.20, bump=0.15)
    m_led_light = std._principled("hs_service_led", (1, 1, 1), rough=0.2, emis=(1, 0.98, 0.92), emis_s=8.0)

    return dict(
        concrete=m_concrete,
        concrete_dark=m_concrete_dark,
        membrane=m_membrane,
        galv=m_galv,
        steel=m_steel,
        steel_dark=m_steel_dark,
        aluminium=m_aluminium,
        stainless=std.M("stainless"),
        louvre_dark=m_louvre_dark,
        chrome=m_chrome,
        brass=m_brass,
        rubber=m_rubber,
        black=m_black,
        avitor_body=m_avitor_body,
        avitor_grille=m_avitor_grille,
        fin_coil=m_fin_coil,
        copper=m_copper,
        pipe_blue=m_pipe_blue,
        pipe_red=m_pipe_red,
        drain_grey=m_drain_grey,
        firestop_red=m_firestop_red,
        conduit_galv=m_conduit_galv,
        mesh=m_mesh,
        led_light=m_led_light,
    )

# ---------------------------------------------------------------- AVITOR 5 TR Builder (Home Fit)
def build_avitor_5tr(parent, M, loc=(0.100, 0.050, 0.020)):
    """Builds genuine AVITOR 5 TR outdoor hydronic unit in its home position inside the shaft.
    Dimensions: 990 mm W x 460 mm D x 1450 mm H.
    """
    bx, by, bz = loc
    W_avi = 0.990
    D_avi = 0.460
    H_avi = 1.450

    # 1. Base Skid Rails (galvanized C-channels + neoprene pads)
    skid_h = 0.040
    for sy in (-D_avi / 2.0 + 0.040, D_avi / 2.0 - 0.040):
        # Neoprene pad under rail
        std.rbox(f"avi_skid_pad_{sy:.2f}", (W_avi + 0.020, 0.060, 0.010),
                 (bx, by + sy, bz + 0.005), mat=M["rubber"], parent=parent, bev=0.001)
        # Galvanized C-channel rail
        std.rbox(f"avi_skid_rail_{sy:.2f}", (W_avi + 0.020, 0.050, skid_h),
                 (bx, by + sy, bz + 0.010 + skid_h / 2.0), mat=M["galv"], parent=parent, bev=0.002)

    z_body = bz + 0.010 + skid_h
    z_mid = z_body + H_avi / 2.0

    # 2. Main Warm Grey Powder-Coated Cabinet (990 x 460 x 1450 mm)
    std.rbox("avi_cabinet_body", (W_avi, D_avi, H_avi),
             (bx, by, z_mid), mat=M["avitor_body"], parent=parent, bev=0.006)

    # 3. Horizontal Seam dividing fan bay and mechanical bay at 0.45 H
    z_seam = z_body + 0.45 * H_avi
    std.rbox("avi_seam_groove", (W_avi + 0.002, 0.003, 0.004),
             (bx, by - D_avi / 2.0, z_seam), mat=M["black"], parent=parent)

    # 4. Front Fan Aperture (Ø472 mm circle centered in left half at FX = -0.115 m relative to unit center)
    fan_fx = bx - 0.115
    fan_fz = z_body + 0.725 * H_avi
    fan_r = 0.236

    # Flush circular grille bezel
    cyl_axis("avi_fan_bezel", fan_r + 0.012, 0.004, (fan_fx, by - D_avi / 2.0 - 0.002, fan_fz),
             M["avitor_grille"], parent, axis="Y", verts=40, bev=0.001)
    # Inner dark fan cavity
    cyl_axis("avi_fan_cavity", fan_r, 0.010, (fan_fx, by - D_avi / 2.0 + 0.002, fan_fz),
             M["black"], parent, axis="Y", verts=40)
    # Concentric slotted grille rings
    for ring_r in (0.060, 0.110, 0.160, 0.210):
        std.torus(f"avi_grille_ring_{ring_r:.2f}", ring_r, 0.003,
                  (fan_fx, by - D_avi / 2.0 - 0.002, fan_fz), mat=M["avitor_grille"], parent=parent, rot=(math.pi / 2.0, 0, 0))

    # 5. AVITOR Wordmark (upper right corner of front face)
    std.rbox("avi_wordmark_plate", (0.160, 0.0015, 0.035),
             (bx + 0.280, by - D_avi / 2.0 - 0.001, z_body + 0.880 * H_avi), mat=M["avitor_grille"], parent=parent, bev=0.001)

    # 6. Lower Service Door Coin Latches
    for lx in (bx - 0.300, bx + 0.300):
        cyl_axis(f"avi_coin_latch_{lx:.2f}", 0.010, 0.002, (lx, by - D_avi / 2.0 - 0.001, z_body + 0.200 * H_avi),
                 M["chrome"], parent, axis="Y", verts=16, bev=0.0005)
        std.rbox(f"avi_coin_slot_{lx:.2f}", (0.012, 0.002, 0.002), (lx, by - D_avi / 2.0 - 0.002, z_body + 0.200 * H_avi),
                 mat=M["black"], parent=parent)

    # 7. Rear Heat Exchanger Coil (full-width finned coil with copper U-bends on back face)
    std.rbox("avi_rear_finned_coil", (W_avi - 0.040, 0.030, H_avi - 0.100),
             (bx, by + D_avi / 2.0 - 0.015, z_mid), mat=M["fin_coil"], parent=parent, bev=0.002)
    # Expanded mesh coil guard
    std.rbox("avi_coil_mesh_guard", (W_avi - 0.020, 0.002, H_avi - 0.080),
             (bx, by + D_avi / 2.0 + 0.001, z_mid), mat=M["mesh"], parent=parent, bev=0.0005)

    # 8. Side Nozzles on Left (-X) Panel & Branch Connections to Risers
    # Chilled Water Supply & Return (blue jackets)
    z_chw_s = z_body + 0.470
    z_chw_r = z_body + 0.470
    z_hw_s  = z_body + 0.279
    z_hw_r  = z_body + 0.279

    # Supply nozzle & brass union projecting left
    cyl_axis("avi_nozzle_chw_s", 0.022, 0.060, (bx - W_avi / 2.0 - 0.030, by - 0.080, z_chw_s),
             M["brass"], parent, axis="X", verts=16, bev=0.001)
    cyl_axis("avi_nozzle_chw_r", 0.022, 0.060, (bx - W_avi / 2.0 - 0.030, by + 0.080, z_chw_r),
             M["brass"], parent, axis="X", verts=16, bev=0.001)

    # Condensate drain nipple
    cyl_axis("avi_drain_nipple", 0.010, 0.040, (bx + W_avi / 2.0 - 0.080, by + D_avi / 2.0 - 0.060, z_body - 0.010),
             M["drain_grey"], parent, axis="Z", verts=12)

    return (bx, by, bz, W_avi, D_avi, H_avi)

# ---------------------------------------------------------------- MEP Risers Helper
def build_mep_risers(parent, M, riser_x=-0.580, h_total=2.600):
    """Builds 4 authentic MEP vertical riser pipes rising from floor to ceiling penetrations.
    1. Chilled Water Supply (2" / Ø60 mm insulated blue jacket)
    2. Chilled Water Return (2" / Ø60 mm insulated blue jacket)
    3. Condensate Drain (Ø40 mm UPVC grey)
    4. Electrical Power Conduit (Ø25 mm galvanized EMT with junction box)
    """
    z_mid = h_total / 2.0

    # 1. CHW Supply (blue jacket, y = -0.160)
    cyl_axis("riser_chw_supply", 0.030, h_total, (riser_x, -0.160, z_mid), M["pipe_blue"], parent, axis="Z", verts=24)
    # Firestop penetration collar at floor and ceiling
    cyl_axis("firestop_chw_s_bot", 0.045, 0.035, (riser_x, -0.160, 0.020), M["firestop_red"], parent, axis="Z", verts=24, bev=0.002)
    cyl_axis("firestop_chw_s_top", 0.045, 0.035, (riser_x, -0.160, h_total - 0.020), M["firestop_red"], parent, axis="Z", verts=24, bev=0.002)

    # 2. CHW Return (blue jacket, y = 0.000)
    cyl_axis("riser_chw_return", 0.030, h_total, (riser_x, 0.000, z_mid), M["pipe_blue"], parent, axis="Z", verts=24)
    cyl_axis("firestop_chw_r_bot", 0.045, 0.035, (riser_x, 0.000, 0.020), M["firestop_red"], parent, axis="Z", verts=24, bev=0.002)
    cyl_axis("firestop_chw_r_top", 0.045, 0.035, (riser_x, 0.000, h_total - 0.020), M["firestop_red"], parent, axis="Z", verts=24, bev=0.002)

    # 3. Condensate Drain (UPVC grey, y = 0.160)
    cyl_axis("riser_drain", 0.020, h_total, (riser_x, 0.160, z_mid), M["drain_grey"], parent, axis="Z", verts=20)
    cyl_axis("firestop_drain_bot", 0.035, 0.035, (riser_x, 0.160, 0.020), M["firestop_red"], parent, axis="Z", verts=20, bev=0.002)
    cyl_axis("firestop_drain_top", 0.035, 0.035, (riser_x, 0.160, h_total - 0.020), M["firestop_red"], parent, axis="Z", verts=20, bev=0.002)

    # 4. Electrical Power Conduit (EMT galvanized, y = 0.280)
    cyl_axis("riser_conduit", 0.013, h_total, (riser_x, 0.280, z_mid), M["conduit_galv"], parent, axis="Z", verts=16)
    # Industrial IP65 Disconnect / Junction Box on riser
    std.rbox("mep_disconnect_box", (0.080, 0.120, 0.150), (riser_x + 0.040, 0.280, 1.400),
             mat=M["steel_dark"], parent=parent, bev=0.002)
    cyl_axis("mep_rotary_switch", 0.018, 0.014, (riser_x + 0.085, 0.280, 1.400), M["firestop_red"], parent, axis="X", verts=16)

    # Unistrut P1000 Riser Stanchion & Clamps
    std.rbox("riser_strut_channel", (0.041, 0.041, h_total), (riser_x - 0.055, 0.060, z_mid),
             mat=M["galv"], parent=parent, bev=0.002)
    for cz in (0.600, 1.800):
        std.rbox(f"riser_clamp_bar_{cz:.2f}", (0.020, 0.500, 0.006), (riser_x - 0.020, 0.060, cz),
                 mat=M["galv"], parent=parent, bev=0.001)

    # Branch Pipes connecting AVITOR to Risers
    pts_s = [
        Vector((-0.395, -0.030, 0.540)),
        Vector((-0.500, -0.030, 0.540)),
        Vector((-0.500, -0.160, 0.540)),
        Vector((riser_x + 0.030, -0.160, 0.540)),
    ]
    std.tube("branch_chw_supply", pts_s, r=0.018, mat=M["pipe_blue"], parent=parent)

    pts_r = [
        Vector((-0.395, 0.130, 0.540)),
        Vector((-0.520, 0.130, 0.540)),
        Vector((-0.520, 0.000, 0.540)),
        Vector((riser_x + 0.030, 0.000, 0.540)),
    ]
    std.tube("branch_chw_return", pts_r, r=0.018, mat=M["pipe_blue"], parent=parent)

    # Condensate drain hose from AVITOR to Drain Riser
    pts_d = [
        Vector((0.510, 0.220, 0.060)),
        Vector((0.510, 0.320, 0.040)),
        Vector((-0.450, 0.320, 0.035)),
        Vector((riser_x, 0.160, 0.180)),
    ]
    std.tube("branch_drain_hose", pts_d, r=0.010, mat=M["drain_grey"], parent=parent)

# ---------------------------------------------------------------- Variant 1: precast_concrete
def build_precast_concrete(cx, M):
    """Variant 1: High-rise residential HVAC ledge.
    Precast concrete sidewalls, cantilever floor slab, structural drop beam,
    aluminium storm louvres facing the AVITOR fan, fire-rated acoustic service door, and 4 MEP riser pipes.
    """
    root = std.root("hvac_shaft__precast_concrete", loc=(cx, 0, 0))

    # Shaft Interior Envelope: 1.65 m W x 1.15 m D x 2.60 m H
    W_inner = 1.650
    D_inner = 1.150
    H_inner = 2.600
    th_wall = 0.150
    th_slab = 0.150

    # 1. Structural Precast Concrete Cantilever Floor Slab
    std.rbox("slab_floor", (W_inner + 2 * th_wall, D_inner + th_wall + 0.100, th_slab),
             (0, -0.050, -th_slab / 2.0), mat=M["concrete"], parent=root, bev=0.005)
    # Waterproof bituminous membrane on top of slab
    std.rbox("slab_waterproof_sheet", (W_inner + 2 * th_wall - 0.020, D_inner + th_wall + 0.080, 0.004),
             (0, -0.050, 0.002), mat=M["membrane"], parent=root, bev=0.001)

    # Perimeter upturn drip curb (100 mm H x 100 mm W) on exterior front edge
    std.rbox("perimeter_curb", (W_inner + 2 * th_wall, 0.100, 0.100),
             (0, -D_inner / 2.0 - 0.050, 0.050), mat=M["concrete"], parent=root, bev=0.003)

    # 2. Structural Drop Beam at ceiling soffit (200 mm W x 350 mm deep)
    std.rbox("structural_drop_beam", (W_inner + 2 * th_wall, 0.200, 0.350),
             (0, -D_inner / 2.0 + 0.050, H_inner - 0.175), mat=M["concrete"], parent=root, bev=0.005)
    # Ceiling slab soffit
    std.rbox("slab_ceiling", (W_inner + 2 * th_wall, D_inner + th_wall, th_slab),
             (0, 0, H_inner + th_slab / 2.0), mat=M["concrete"], parent=root, bev=0.005)

    # 3. Precast Concrete Sidewalls (Left shear wall & Right shear wall)
    std.rbox("sidewall_left", (th_wall, D_inner, H_inner),
             (-W_inner / 2.0 - th_wall / 2.0, 0, H_inner / 2.0), mat=M["concrete"], parent=root, bev=0.004)
    std.rbox("sidewall_right", (th_wall, D_inner, H_inner),
             (W_inner / 2.0 + th_wall / 2.0, 0, H_inner / 2.0), mat=M["concrete"], parent=root, bev=0.004)

    # 4. Rear Partition Wall with Fire-Rated Acoustic Service Door
    # Back interior wall at Y = +D_inner / 2.0
    y_back = D_inner / 2.0
    w_door = 0.750
    h_door = 2.050
    door_x = 0.350

    # Back wall segments (left of door, right of door, above door)
    # Left back wall segment
    w_back_l = (W_inner / 2.0 + door_x - w_door / 2.0)
    std.rbox("backwall_seg_left", (w_back_l, th_wall, H_inner),
             (-W_inner / 2.0 + w_back_l / 2.0, y_back + th_wall / 2.0, H_inner / 2.0), mat=M["concrete"], parent=root, bev=0.003)
    # Right back wall segment
    w_back_r = (W_inner / 2.0 - (door_x + w_door / 2.0))
    std.rbox("backwall_seg_right", (w_back_r, th_wall, H_inner),
             (W_inner / 2.0 - w_back_r / 2.0, y_back + th_wall / 2.0, H_inner / 2.0), mat=M["concrete"], parent=root, bev=0.003)
    # Above door lintel beam
    std.rbox("backwall_lintel", (w_door, th_wall, H_inner - h_door),
             (door_x, y_back + th_wall / 2.0, h_door + (H_inner - h_door) / 2.0), mat=M["concrete"], parent=root, bev=0.003)

    # Fire-Rated Acoustic Service Door Frame & Leaf (shown slightly ajar 15° for inspection)
    std.rbox("door_frame_head", (w_door + 0.050, th_wall + 0.010, 0.040),
             (door_x, y_back + th_wall / 2.0, h_door - 0.020), mat=M["steel_dark"], parent=root, bev=0.001)
    std.rbox("door_frame_jamb_l", (0.040, th_wall + 0.010, h_door),
             (door_x - w_door / 2.0 + 0.020, y_back + th_wall / 2.0, h_door / 2.0), mat=M["steel_dark"], parent=root, bev=0.001)
    std.rbox("door_frame_jamb_r", (0.040, th_wall + 0.010, h_door),
             (door_x + w_door / 2.0 - 0.020, y_back + th_wall / 2.0, h_door / 2.0), mat=M["steel_dark"], parent=root, bev=0.001)

    # Insulated Steel Door Leaf (swung open towards interior +Y by 20 degrees)
    rot_door = (0, 0, math.radians(-20))
    hinge_origin = Vector((door_x + w_door / 2.0 - 0.030, y_back + 0.020, 0))
    leaf_w = w_door - 0.050
    leaf_th = 0.045
    # Center of leaf relative to hinge
    leaf_rel = Matrix.Rotation(math.radians(-20), 3, "Z") @ Vector((-leaf_w / 2.0, leaf_th / 2.0, h_door / 2.0))
    std.rbox("service_door_leaf", (leaf_w, leaf_th, h_door - 0.040),
             hinge_origin + leaf_rel, mat=M["avitor_body"], parent=root, rot=rot_door, bev=0.002)

    # Stainless steel lever handle & escutcheon
    hnd_rel = Matrix.Rotation(math.radians(-20), 3, "Z") @ Vector((-leaf_w + 0.060, -0.015, 1.000))
    cyl_axis("door_lever_rose", 0.026, 0.008, hinge_origin + hnd_rel, M["stainless"], root, axis="Y", rot=rot_door, verts=16)
    cyl_axis("door_lever_handle", 0.010, 0.120, hinge_origin + hnd_rel + Vector((0, -0.030, 0)), M["stainless"], root, axis="X", rot=rot_door, verts=12)

    # 5. Exterior Aluminium Storm Louvres (Facing AVITOR Fan Discharge at Y = -D_inner / 2.0)
    y_louvre = -D_inner / 2.0 + 0.010
    h_louvre = H_inner - 0.450  # Louvred opening under drop beam
    w_louvre = W_inner

    # Louvre outer structural frame
    std.rbox("louvre_frame_head", (w_louvre, 0.080, 0.040), (0, y_louvre, h_louvre - 0.020), mat=M["louvre_dark"], parent=root, bev=0.001)
    std.rbox("louvre_frame_sill", (w_louvre, 0.080, 0.040), (0, y_louvre, 0.120), mat=M["louvre_dark"], parent=root, bev=0.001)
    std.rbox("louvre_frame_left", (0.040, 0.080, h_louvre - 0.120), (-w_louvre / 2.0 + 0.020, y_louvre, (h_louvre + 0.120) / 2.0),
             mat=M["louvre_dark"], parent=root, bev=0.001)
    std.rbox("louvre_frame_right", (0.040, 0.080, h_louvre - 0.120), (w_louvre / 2.0 - 0.020, y_louvre, (h_louvre + 0.120) / 2.0),
             mat=M["louvre_dark"], parent=root, bev=0.001)

    # Storm Louvre Blades (Z-profile / angled aerodynamic blades at 75 mm pitch)
    n_blades = int((h_louvre - 0.160) / 0.075)
    for k in range(n_blades):
        zb = 0.160 + k * 0.075
        # Slanted blade (45 degree drainage slope)
        std.rbox(f"storm_blade_{k}", (w_louvre - 0.060, 0.070, 0.003),
                 (0, y_louvre, zb), mat=M["louvre_dark"], parent=root, rot=(math.radians(35), 0, 0), bev=0.0005)

    # Stainless insect mesh screen behind louvres
    std.rbox("louvre_insect_mesh", (w_louvre - 0.060, 0.002, h_louvre - 0.160),
             (0, y_louvre + 0.045, (h_louvre + 0.140) / 2.0), mat=M["mesh"], parent=root, bev=0.0003)

    # 6. AVITOR 5 TR Unit in Home Position inside Ledge
    build_avitor_5tr(root, M, loc=(0.100, 0.040, 0.005))

    # 7. Rising MEP Hydronic & Electrical Pipes (4 pipes)
    build_mep_risers(root, M, riser_x=-0.620, h_total=H_inner)

    # 8. Architectural Floor Drain Hopper
    cyl_axis("floor_drain_rim", 0.055, 0.008, (-0.620, -0.380, 0.004), M["chrome"], root, axis="Z", verts=24, bev=0.001)
    cyl_axis("floor_drain_grate", 0.045, 0.004, (-0.620, -0.380, 0.006), M["black"], root, axis="Z", verts=24)

    # 9. MEP Port Empties for pipeline integration
    p_chw_s = bpy.data.objects.new("PORT_chw_supply_1", None)
    p_chw_s.location = (-0.620, -0.160, H_inner)
    p_chw_s.rotation_euler = (0, 0, 0)
    std._link(p_chw_s, root)

    p_chw_r = bpy.data.objects.new("PORT_chw_return_1", None)
    p_chw_r.location = (-0.620, 0.000, H_inner)
    p_chw_r.rotation_euler = (0, 0, 0)
    std._link(p_chw_r, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.location = (-0.620, 0.160, 0.000)
    p_drain.rotation_euler = (math.pi, 0, 0)
    std._link(p_drain, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.location = (-0.580, 0.280, H_inner)
    p_pwr.rotation_euler = (0, 0, 0)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: aluminium_louvre
def build_aluminium_louvre(cx, M):
    """Variant 2: Architectural full-height aerofoil louvre enclosure (55% free area).
    Insect mesh, structural steel/aluminium subframe, integrated louvred access door,
    and AVITOR 5 TR unit installed.
    """
    root = std.root("hvac_shaft__aluminium_louvre", loc=(cx, 0, 0))

    W_inner = 1.700
    D_inner = 1.200
    H_inner = 2.600
    post_s = 0.060  # 60x60 mm extruded aluminium structural posts

    # 1. Structural Concrete Base Curb & Roof Soffit
    std.rbox("alu_base_curb", (W_inner + 0.120, D_inner + 0.120, 0.100), (0, 0, 0.050), mat=M["concrete_dark"], parent=root, bev=0.004)
    std.rbox("alu_roof_cap", (W_inner + 0.160, D_inner + 0.160, 0.080), (0, 0, H_inner + 0.040), mat=M["steel_dark"], parent=root, bev=0.003)

    # 2. Structural Extruded Aluminium Posts (4 corner columns + 2 intermediate mullions)
    for px, py in (
        (-W_inner / 2.0, -D_inner / 2.0),
        (W_inner / 2.0, -D_inner / 2.0),
        (-W_inner / 2.0, D_inner / 2.0),
        (W_inner / 2.0, D_inner / 2.0),
        (0.200, -D_inner / 2.0),  # Intermediate facade mullion
        (-W_inner / 2.0, 0.000),   # Left side intermediate post
    ):
        std.rbox(f"alu_post_{px:.2f}_{py:.2f}", (post_s, post_s, H_inner - 0.100),
                 (px, py, 0.100 + (H_inner - 0.100) / 2.0), mat=M["steel_dark"], parent=root, bev=0.002)

    # Top & bottom perimeter ring rails
    for zr in (0.130, H_inner - 0.030):
        # Front & back rails
        std.rbox(f"alu_ring_front_{zr:.2f}", (W_inner, post_s, 0.040), (0, -D_inner / 2.0, zr), mat=M["steel_dark"], parent=root, bev=0.001)
        std.rbox(f"alu_ring_back_{zr:.2f}", (W_inner, post_s, 0.040), (0, D_inner / 2.0, zr), mat=M["steel_dark"], parent=root, bev=0.001)
        # Left & right rails
        std.rbox(f"alu_ring_l_{zr:.2f}", (post_s, D_inner, 0.040), (-W_inner / 2.0, 0, zr), mat=M["steel_dark"], parent=root, bev=0.001)
        std.rbox(f"alu_ring_r_{zr:.2f}", (post_s, D_inner, 0.040), (W_inner / 2.0, 0, zr), mat=M["steel_dark"], parent=root, bev=0.001)

    # 3. Full-Height Aerofoil Louvre Blades on Front Facade (facing AVITOR fan)
    # Extruded curved aerofoil profile, 90 mm chord, 55% free area
    n_aerofoil = int((H_inner - 0.220) / 0.085)
    for k in range(n_aerofoil):
        zb = 0.160 + k * 0.085
        # Front facade louvre blade
        std.rbox(f"aerofoil_blade_front_{k}", (W_inner - 0.040, 0.085, 0.004),
                 (0, -D_inner / 2.0, zb), mat=M["louvre_dark"], parent=root, rot=(math.radians(30), 0, 0), bev=0.0008)

    # Stainless insect mesh backing on front facade
    std.rbox("aerofoil_insect_mesh_front", (W_inner - 0.040, 0.002, H_inner - 0.220),
             (0, -D_inner / 2.0 + 0.040, H_inner / 2.0), mat=M["mesh"], parent=root, bev=0.0003)

    # 4. Integrated Louvred Access Door on Right Wall (+X)
    door_w = 0.800
    door_h = 2.100
    # Right wall door frame
    std.rbox("alu_door_frame_head", (post_s, door_w, 0.040), (W_inner / 2.0, 0, door_h), mat=M["steel_dark"], parent=root, bev=0.001)
    # Door leaf swung open by 30 degrees outward (+X)
    rot_door = (0, 0, math.radians(30))
    hinge_pt = Vector((W_inner / 2.0, -door_w / 2.0, 0))
    door_rel = Matrix.Rotation(math.radians(30), 3, "Z") @ Vector((0, door_w / 2.0, door_h / 2.0))
    std.rbox("alu_door_leaf_frame", (0.045, door_w - 0.020, door_h - 0.020),
             hinge_pt + door_rel, mat=M["louvre_dark"], parent=root, rot=rot_door, bev=0.002)

    # Stainless lever handle on door
    hnd_rel = Matrix.Rotation(math.radians(30), 3, "Z") @ Vector((0.025, door_w - 0.080, 1.000))
    cyl_axis("alu_door_handle_rose", 0.024, 0.010, hinge_pt + hnd_rel, M["stainless"], root, axis="X", rot=rot_door, verts=16)
    cyl_axis("alu_door_handle_lever", 0.010, 0.110, hinge_pt + hnd_rel + Vector((0.020, 0, 0)), M["stainless"], root, axis="Y", rot=rot_door, verts=12)

    # 5. Left Side Wall Louvres
    for k in range(n_aerofoil):
        zb = 0.160 + k * 0.085
        std.rbox(f"aerofoil_blade_left_{k}", (0.085, D_inner - 0.040, 0.004),
                 (-W_inner / 2.0, 0, zb), mat=M["louvre_dark"], parent=root, rot=(0, math.radians(30), 0), bev=0.0008)

    # 6. AVITOR 5 TR Unit Installed in Home Position
    build_avitor_5tr(root, M, loc=(0.080, 0.040, 0.100))

    # 7. Rising MEP Hydronic & Power Lines
    build_mep_risers(root, M, riser_x=-0.600, h_total=H_inner)

    # 8. Overhead Vapor-Tight IP65 Service Luminaire
    std.rbox("overhead_service_light", (0.600, 0.100, 0.060), (0, 0, H_inner - 0.060), mat=M["steel_dark"], parent=root, bev=0.002)
    std.rbox("overhead_light_diffuser", (0.580, 0.080, 0.020), (0, 0, H_inner - 0.085), mat=M["led_light"], parent=root, bev=0.001)

    # MEP Port Empties
    p_chw_s = bpy.data.objects.new("PORT_chw_supply_1", None)
    p_chw_s.location = (-0.600, -0.160, H_inner)
    std._link(p_chw_s, root)

    p_chw_r = bpy.data.objects.new("PORT_chw_return_1", None)
    p_chw_r.location = (-0.600, 0.000, H_inner)
    std._link(p_chw_r, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.location = (-0.600, 0.160, 0.000)
    std._link(p_drain, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.location = (-0.560, 0.280, H_inner)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 3: steel_grating
def build_steel_grating(cx, M):
    """Variant 3: Industrial plant deck shaft.
    Heavy-duty galvanized steel bar grating floor, steel channel curbs,
    perimeter handrail with kickplate, acoustic louvres, and rising MEP lines.
    """
    root = std.root("hvac_shaft__steel_grating", loc=(cx, 0, 0))

    W_inner = 1.700
    D_inner = 1.200
    H_inner = 2.600

    # 1. Structural Steel Channel Curbs (ISMC 150 mm perimeter steel channels)
    ch_h = 0.150
    ch_w = 0.065
    ch_th = 0.008

    # Front & back perimeter channels
    std.rbox("curb_chan_front", (W_inner + 2 * ch_w, ch_w, ch_h), (0, -D_inner / 2.0 - ch_w / 2.0, ch_h / 2.0),
             mat=M["galv"], parent=root, bev=0.002)
    std.rbox("curb_chan_back", (W_inner + 2 * ch_w, ch_w, ch_h), (0, D_inner / 2.0 + ch_w / 2.0, ch_h / 2.0),
             mat=M["galv"], parent=root, bev=0.002)
    # Left & right perimeter channels
    std.rbox("curb_chan_left", (ch_w, D_inner, ch_h), (-W_inner / 2.0 - ch_w / 2.0, 0, ch_h / 2.0),
             mat=M["galv"], parent=root, bev=0.002)
    std.rbox("curb_chan_right", (ch_w, D_inner, ch_h), (W_inner / 2.0 + ch_w / 2.0, 0, ch_h / 2.0),
             mat=M["galv"], parent=root, bev=0.002)

    # 2. Heavy-Duty Galvanized Steel Bar Grating Floor (32x5 mm bearing bars at 30 mm pitch)
    # Floor sits at z = 0.140 m flush inside channel rebate
    z_grate = 0.135
    # Longitudinal bearing bars (along Y)
    n_bars = int(W_inner / 0.035)
    for i in range(n_bars):
        bx = -W_inner / 2.0 + 0.020 + i * 0.035
        std.rbox(f"grate_bar_{i}", (0.005, D_inner - 0.010, 0.032), (bx, 0, z_grate),
                 mat=M["galv"], parent=root, bev=0.0005)

    # Transverse cross-rods (twisted square rods along X at 100 mm pitch)
    n_cross = int(D_inner / 0.100)
    for j in range(n_cross):
        by = -D_inner / 2.0 + 0.050 + j * 0.100
        std.rbox(f"cross_rod_{j}", (W_inner - 0.010, 0.006, 0.006), (0, by, z_grate + 0.014),
                 mat=M["galv"], parent=root, bev=0.0005)

    # 3. Industrial Safety Perimeter Handrail with Continuous Kickplate
    hr_top_z = 1.100
    hr_mid_z = 0.550
    stanchion_r = 0.021  # Ø42 mm tubular steel
    rail_r = 0.017       # Ø34 mm handrail pipe

    # 150 mm continuous steel kickplate / toe board around perimeter
    std.rbox("kickplate_front", (W_inner, 0.006, 0.150), (0, -D_inner / 2.0 + 0.015, ch_h + 0.075),
             mat=M["galv"], parent=root, bev=0.001)
    std.rbox("kickplate_left", (0.006, D_inner, 0.150), (-W_inner / 2.0 + 0.015, 0, ch_h + 0.075),
             mat=M["galv"], parent=root, bev=0.001)

    # Vertical handrail stanchions (tubular posts with baseplates)
    for sx, sy in (
        (-W_inner / 2.0 + 0.040, -D_inner / 2.0 + 0.040),
        (-W_inner / 2.0 + 0.040, D_inner / 2.0 - 0.040),
        (W_inner / 2.0 - 0.040, -D_inner / 2.0 + 0.040),
        (0.000, -D_inner / 2.0 + 0.040),
    ):
        cyl_axis(f"stanchion_{sx:.2f}_{sy:.2f}", stanchion_r, hr_top_z, (sx, sy, ch_h + hr_top_z / 2.0),
                 M["galv"], root, axis="Z", verts=16, bev=0.001)
        # 4-bolt base flange
        std.rbox(f"stanchion_base_{sx:.2f}_{sy:.2f}", (0.090, 0.090, 0.012), (sx, sy, ch_h + 0.006),
                 mat=M["galv"], parent=root, bev=0.001)

    # Top guard rail (at 1.10 m) & Mid rail (at 0.55 m) on front facade
    cyl_axis("handrail_top_front", rail_r, W_inner - 0.080, (0, -D_inner / 2.0 + 0.040, ch_h + hr_top_z),
             M["galv"], root, axis="X", verts=16, bev=0.001)
    cyl_axis("handrail_mid_front", rail_r, W_inner - 0.080, (0, -D_inner / 2.0 + 0.040, ch_h + hr_mid_z),
             M["galv"], root, axis="X", verts=16, bev=0.001)

    # Left handrail top & mid
    cyl_axis("handrail_top_left", rail_r, D_inner - 0.080, (-W_inner / 2.0 + 0.040, 0, ch_h + hr_top_z),
             M["galv"], root, axis="Y", verts=16, bev=0.001)
    cyl_axis("handrail_mid_left", rail_r, D_inner - 0.080, (-W_inner / 2.0 + 0.040, 0, ch_h + hr_mid_z),
             M["galv"], root, axis="Y", verts=16, bev=0.001)

    # 4. Heavy-Duty Acoustic Plantroom Louvres on Front Wall
    # Galvanized acoustic louvre box framing
    y_louvre = -D_inner / 2.0 - 0.020
    std.rbox("acoustic_louvre_head", (W_inner, 0.150, 0.050), (0, y_louvre, H_inner - 0.025), mat=M["galv"], parent=root, bev=0.002)
    for ak in range(12):
        zb = 1.300 + ak * 0.100
        # Thick sound-absorbing acoustic louvre blades (double-skinned with perforated underside)
        std.rbox(f"acoustic_blade_{ak}", (W_inner - 0.040, 0.140, 0.018), (0, y_louvre, zb),
                 mat=M["galv"], parent=root, rot=(math.radians(25), 0, 0), bev=0.001)

    # 5. AVITOR 5 TR Unit Installed in Home Position on Steel Dunnage Runners
    # Equipment mounting C-channel sleepers under skid
    std.rbox("avi_steel_sleeper_1", (1.100, 0.080, 0.060), (0.100, -0.180, z_grate + 0.045), mat=M["galv"], parent=root, bev=0.002)
    std.rbox("avi_steel_sleeper_2", (1.100, 0.080, 0.060), (0.100, 0.220, z_grate + 0.045), mat=M["galv"], parent=root, bev=0.002)
    build_avitor_5tr(root, M, loc=(0.100, 0.020, z_grate + 0.075))

    # 6. Rising MEP Lines with Industrial Clamps
    build_mep_risers(root, M, riser_x=-0.620, h_total=H_inner)

    # 7. Access Safety Swing Gate on Right (+X)
    gate_w = 0.700
    std.rbox("safety_gate_top", (0.015, gate_w, 0.035), (W_inner / 2.0 - 0.040, 0, ch_h + hr_top_z), mat=M["firestop_red"], parent=root, bev=0.001)
    std.rbox("safety_gate_mid", (0.015, gate_w, 0.035), (W_inner / 2.0 - 0.040, 0, ch_h + hr_mid_z), mat=M["firestop_red"], parent=root, bev=0.001)
    # Self-closing safety return spring
    cyl_axis("gate_spring_barrel", 0.016, 0.100, (W_inner / 2.0 - 0.040, -gate_w / 2.0, ch_h + hr_mid_z + 0.150),
             M["steel"], root, axis="Z", verts=16, bev=0.001)

    # MEP Port Empties
    p_chw_s = bpy.data.objects.new("PORT_chw_supply_1", None)
    p_chw_s.location = (-0.620, -0.160, H_inner)
    std._link(p_chw_s, root)

    p_chw_r = bpy.data.objects.new("PORT_chw_return_1", None)
    p_chw_r.location = (-0.620, 0.000, H_inner)
    std._link(p_chw_r, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.location = (-0.620, 0.160, 0.000)
    std._link(p_drain, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.location = (-0.580, 0.280, H_inner)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building hvac_shaft (3 variants with AVITOR 5 TR home fit)...")
    r_concrete = build_precast_concrete(-2.40, M)
    r_louvre   = build_aluminium_louvre(0.00, M)
    r_grating  = build_steel_grating(2.40, M)
    roots = [r_concrete, r_louvre, r_grating]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total hvac_shaft tris across all 3 variants: {total_tris}")

    # Studio proof camera: 3/4 front, front elevation, 3/4 back showing AVITOR home fit & MEP risers
    t0 = time.time()
    st = std.finish("hvac_shaft", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.12)
    elapsed = time.time() - t0
    print(f"FINISHED hvac_shaft: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
