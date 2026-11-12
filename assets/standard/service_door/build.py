"""service_door: Louvred plant room / MEP service doors (Asset #31).
Conventions (README.md):
- Origin: (0, 0, 0) at finished floor level centre. Front faces -Y.
- Metres, Z up, real-world scale (±5 mm).
- 3 Variants (BS EN 13030, ISO 10140, BS 476, IS 4351):
    1. single_louvred: Single-leaf galvanized steel louvred door (900 x 2100 mm leaf, 1000 x 2150 mm frame),
       inverted-V weatherproof chevron louvre blades (58% free aerodynamic airflow area), internal
       fine stainless insect/bird wire mesh screen, mortise deadlock, and stainless lever handle.
    2. double_acoustic: Double-leaf acoustic louvred plantroom doorset (1800 x 2400 mm frame),
       deep perforated acoustic aerofoil blades (RW 26 dB sound reduction) packed with acoustic mineral wool,
       perimeter neoprene compression seals, active leaf lever handle and inactive leaf top & bottom flush shoot bolts.
    3. weathered_panel: Outdoor rooftop plantroom galvanized access panel (800 x 1200 x 60 mm panel),
       stamped horizontal weather louvres, sloped weather-drip head shed / z-flashing canopy hood,
       bold hazard warning plate ("CAUTION: ELECTRICAL / HVAC PLANT"), heavy padlock hasp & staple with padlock,
       and continuous heavy-duty stainless piano hinge.

Roots:
- STD_service_door__single_louvred
- STD_service_door__double_acoustic
- STD_service_door__weathered_panel

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python /Users/devwaghela/JIVO\ DESK/Claude-code-Cloud/assets/standard/service_door/build.py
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

def create_chevron_blade(name, length_x, blade_w, blade_h, loc, mat, parent=None, th=0.002):
    """Creates an inverted-V (chevron) weatherproof louvre blade profile extruded along X."""
    bm = bmesh.new()
    # Inverted-V profile in YZ plane: peak at top center, two sloping downward wings
    # p_top = (0, blade_h / 2), p_left = (-blade_w / 2, -blade_h / 2), p_right = (blade_w / 2, -blade_h / 2)
    w2 = blade_w / 2.0
    h2 = blade_h / 2.0

    # 4 vertices per cross-section (outer and inner surfaces)
    p_out = [(-w2, -h2), (0, h2), (w2, -h2)]
    p_in  = [(w2, -h2 + th), (0, h2 - th), (-w2, -h2 + th)]

    front_verts = [bm.verts.new((-length_x / 2.0, py, pz)) for py, pz in p_out + p_in]
    back_verts  = [bm.verts.new(( length_x / 2.0, py, pz)) for py, pz in p_out + p_in]

    f_front = bm.faces.new(front_verts)
    f_back  = bm.faces.new(list(reversed(back_verts)))

    n = len(front_verts)
    for i in range(n):
        v1 = front_verts[i]
        v2 = front_verts[(i + 1) % n]
        v3 = back_verts[(i + 1) % n]
        v4 = back_verts[i]
        bm.faces.new([v1, v2, v3, v4])

    bmesh.ops.triangulate(bm, faces=[f_front, f_back])
    bm.normal_update()

    ob = std._mesh_obj(name, bm, mat, parent)
    ob.location = loc
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Metals & finishes
    m_galv_industrial = std.M("galvanized")
    m_galv_weathered  = std._principled("galv_weathered_rooftop", S("#76797C"), rough=0.55, metal=0.75, noise=0.18, bump=0.08)
    m_steel_plant_grey= std._principled("steel_plant_grey", S("#4A4E52"), rough=0.45, noise=0.06, bump=0.04)
    m_stainless       = std.M("stainless")
    m_brass           = std.M("brass")

    # Functional components
    m_insect_mesh     = std._principled("insect_wire_mesh", S("#8C9094"), rough=0.40, metal=0.85, noise=0.25)
    m_acoustic_media  = std._principled("acoustic_mineral_wool", S("#323538"), rough=0.92, noise=0.15)
    m_neoprene_seal   = std._principled("neoprene_gasket_black", S("#151617"), rough=0.70, noise=0.03)

    # Signage & hardware
    m_hazard_yellow   = std._principled("hazard_plate_yellow", S("#F5B800"), rough=0.35, noise=0.02)
    m_hazard_black    = std._principled("hazard_text_black", S("#111213"), rough=0.40, noise=0.02)
    m_padlock_brass   = std._principled("padlock_heavy_brass", S("#C49A45"), rough=0.25, metal=0.95, noise=0.05)
    m_forged_hasp     = std._principled("forged_steel_hasp", S("#2E3033"), rough=0.42, metal=0.85, noise=0.08)

    return dict(
        galv_industrial=m_galv_industrial,
        galv_weathered=m_galv_weathered,
        steel_plant_grey=m_steel_plant_grey,
        stainless=m_stainless,
        brass=m_brass,
        insect_mesh=m_insect_mesh,
        acoustic_media=m_acoustic_media,
        neoprene_seal=m_neoprene_seal,
        hazard_yellow=m_hazard_yellow,
        hazard_black=m_hazard_black,
        padlock_brass=m_padlock_brass,
        forged_hasp=m_forged_hasp,
    )

# ---------------------------------------------------------------- Variant 1: Single-Leaf Louvred Steel Door (900 x 2100 mm)
def build_single_louvred(x_offset, M):
    root = std.root("service_door__single_louvred", loc=(x_offset, 0, 0))

    leaf_w = 0.900   # 900 mm door leaf
    leaf_h = 2.100   # 2100 mm door leaf
    leaf_th = 0.050  # 50 mm leaf profile
    frame_d = 0.100  # 100 mm hollow metal frame
    jamb_w = 0.050   # 50 mm frame face

    outer_w = leaf_w + 2 * jamb_w  # 1000 mm outer frame
    outer_h = leaf_h + jamb_w      # 2150 mm outer frame

    # 1. Hollow Metal Frame (Head, Left Jamb, Right Jamb)
    std.rbox("frame_head_1", (outer_w, frame_d, jamb_w), (0, 0, leaf_h + jamb_w / 2.0),
             mat=M["galv_industrial"], parent=root, bev=0.002)
    std.rbox("frame_jamb_l_1", (jamb_w, frame_d, leaf_h), (-outer_w / 2.0 + jamb_w / 2.0, 0, leaf_h / 2.0),
             mat=M["galv_industrial"], parent=root, bev=0.002)
    std.rbox("frame_jamb_r_1", (jamb_w, frame_d, leaf_h), ( outer_w / 2.0 - jamb_w / 2.0, 0, leaf_h / 2.0),
             mat=M["galv_industrial"], parent=root, bev=0.002)

    # 2. Door Leaf Perimeter Stiles and Rails (Hollow tubular steel frame)
    stile_w = 0.100  # 100 mm wide stiles & rails
    z_leaf_ctr = (leaf_h + 0.006) / 2.0
    y_leaf = -frame_d / 2.0 + leaf_th / 2.0 + 0.012

    # Bottom rail (kick rail)
    std.rbox("leaf_bottom_rail", (leaf_w - 0.006, leaf_th, 0.200),
             (0, y_leaf, 0.103), mat=M["galv_industrial"], parent=root, bev=0.002)
    # Top rail
    std.rbox("leaf_top_rail", (leaf_w - 0.006, leaf_th, stile_w),
             (0, y_leaf, leaf_h - stile_w / 2.0), mat=M["galv_industrial"], parent=root, bev=0.002)
    # Left stile (hinge stile)
    std.rbox("leaf_stile_l", (stile_w, leaf_th, leaf_h - 0.200 - stile_w),
             (-leaf_w / 2.0 + stile_w / 2.0, y_leaf, (0.200 + leaf_h - stile_w) / 2.0),
             mat=M["galv_industrial"], parent=root, bev=0.002)
    # Right stile (lock stile)
    std.rbox("leaf_stile_r", (stile_w, leaf_th, leaf_h - 0.200 - stile_w),
             ( leaf_w / 2.0 - stile_w / 2.0, y_leaf, (0.200 + leaf_h - stile_w) / 2.0),
             mat=M["galv_industrial"], parent=root, bev=0.002)

    # 3. Weatherproof Inverted-V Chevron Louvre Core (58% free airflow area)
    # Louvre aperture: width = leaf_w - 2 * stile_w = 700 mm
    # Height = from Z = 0.200 to Z = 2.000 m (1800 mm louvre bank)
    blade_len = leaf_w - 2 * stile_w  # 700 mm
    blade_w = 0.045  # 45 mm chevron width
    blade_h = 0.035  # 35 mm chevron height
    blade_pitch = 0.048  # 48 mm pitch delivering 58% aerodynamic free area
    n_blades = int((1.800 - 0.020) / blade_pitch)

    for bi in range(n_blades):
        bz = 0.210 + bi * blade_pitch
        create_chevron_blade(f"chevron_blade_{bi}", blade_len, blade_w, blade_h,
                             (0, y_leaf, bz), M["galv_industrial"], parent=root)

    # 4. Internal Stainless Steel Insect / Bird Screen
    # Fine wire mesh screen mounted on interior face (Y = y_leaf + leaf_th/2)
    std.rbox("insect_mesh_screen", (blade_len, 0.003, 1.800),
             (0, y_leaf + leaf_th / 2.0 + 0.002, 1.100), mat=M["insect_mesh"], parent=root)
    # Retaining perimeter angle frame
    std.rbox("mesh_retaining_frame", (blade_len + 0.020, 0.008, 1.820),
             (0, y_leaf + leaf_th / 2.0 + 0.006, 1.100), mat=M["galv_industrial"], parent=root, bev=0.001)

    # 5. Heavy-Duty Commercial Hardware
    # Stainless Steel Lever Handle on Rose at Z = 1.050 m on Right Stile
    x_lock = leaf_w / 2.0 - stile_w / 2.0
    z_lock = 1.050
    # Lever handles on front and back
    for side, y_h, y_dir in (("front", y_leaf - leaf_th / 2.0 - 0.004, -1),
                             ("back",  y_leaf + leaf_th / 2.0 + 0.004,  1)):
        cyl_axis(f"lever_rose_{side}", 0.026, 0.008, (x_lock, y_h, z_lock),
                 M["stainless"], root, axis="Y", verts=20, bev=0.001)
        cyl_axis(f"lever_collar_{side}", 0.011, 0.024, (x_lock, y_h + y_dir * 0.012, z_lock),
                 M["stainless"], root, axis="Y", verts=16, bev=0.001)
        cyl_axis(f"lever_grip_{side}", 0.009, 0.125, (x_lock - 0.060, y_h + y_dir * 0.024, z_lock),
                 M["stainless"], root, axis="X", verts=20, bev=0.002)

        # Euro Deadlock Cylinder at Z = 0.970 m
        cyl_axis(f"deadlock_cyl_{side}", 0.010, 0.010, (x_lock, y_h, z_lock - 0.080),
                 M["brass"], root, axis="Y", verts=16, bev=0.001)

    # 3x Heavy Stainless Steel Butt Hinges on Left Stile
    for hi, hz in enumerate((0.250, 1.150, 1.950)):
        cyl_axis(f"service_hinge_{hi}", 0.009, 0.102,
                 (-leaf_w / 2.0 + 0.003, y_leaf - leaf_th / 2.0 + 0.002, hz),
                 M["stainless"], root, axis="Z", verts=20, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 2: Double-Leaf Acoustic Louvred Doorset (1800 x 2400 mm)
def build_double_acoustic(x_offset, M):
    root = std.root("service_door__double_acoustic", loc=(x_offset, 0, 0))

    outer_w = 1.800  # 1800 mm double-door opening
    outer_h = 2.400  # 2400 mm plantroom height
    frame_d = 0.150  # 150 mm acoustic frame depth
    jamb_w = 0.060   # 60 mm frame face
    leaf_w = (outer_w - 2 * jamb_w - 0.006) / 2.0  # ~837 mm per leaf
    leaf_h = outer_h - jamb_w - 0.008              # 2332 mm leaf height
    leaf_th = 0.075                                # 75 mm acoustic leaf depth

    # 1. Structural Acoustic Frame
    std.rbox("ac_frame_head", (outer_w, frame_d, jamb_w), (0, 0, outer_h - jamb_w / 2.0),
             mat=M["steel_plant_grey"], parent=root, bev=0.003)
    std.rbox("ac_frame_jamb_l", (jamb_w, frame_d, outer_h - jamb_w), (-outer_w / 2.0 + jamb_w / 2.0, 0, (outer_h - jamb_w) / 2.0),
             mat=M["steel_plant_grey"], parent=root, bev=0.003)
    std.rbox("ac_frame_jamb_r", (jamb_w, frame_d, outer_h - jamb_w), ( outer_w / 2.0 - jamb_w / 2.0, 0, (outer_h - jamb_w) / 2.0),
             mat=M["steel_plant_grey"], parent=root, bev=0.003)

    # 2. Dual Perimeter Neoprene Compression Acoustic Gaskets
    std.rbox("ac_gasket_frame", (outer_w - 0.020, 0.012, outer_h - 0.010),
             (0, -frame_d / 2.0 + 0.015, outer_h / 2.0), mat=M["neoprene_seal"], parent=root)

    # 3. Two Acoustic Louvred Leaves (Left: Inactive, Right: Active)
    y_leaf = -frame_d / 2.0 + leaf_th / 2.0 + 0.020
    z_leaf_ctr = (leaf_h + 0.008) / 2.0
    stile_w = 0.090

    for leaf_name, x_leaf_ctr, is_active in (("leaf_inactive_l", -leaf_w / 2.0 - 0.002, False),
                                             ("leaf_active_r",    leaf_w / 2.0 + 0.002, True)):
        # Leaf Perimeter Frame
        std.rbox(f"{leaf_name}_bot", (leaf_w, leaf_th, 0.180),
                 (x_leaf_ctr, y_leaf, 0.008 + 0.090), mat=M["steel_plant_grey"], parent=root, bev=0.002)
        std.rbox(f"{leaf_name}_top", (leaf_w, leaf_th, stile_w),
                 (x_leaf_ctr, y_leaf, leaf_h - stile_w / 2.0), mat=M["steel_plant_grey"], parent=root, bev=0.002)
        std.rbox(f"{leaf_name}_stile_out", (stile_w, leaf_th, leaf_h - 0.180 - stile_w),
                 (x_leaf_ctr - math.copysign(leaf_w / 2.0 - stile_w / 2.0, x_leaf_ctr), y_leaf, (0.180 + leaf_h - stile_w) / 2.0),
                 mat=M["steel_plant_grey"], parent=root, bev=0.002)
        std.rbox(f"{leaf_name}_stile_mid", (stile_w, leaf_th, leaf_h - 0.180 - stile_w),
                 (x_leaf_ctr + math.copysign(leaf_w / 2.0 - stile_w / 2.0, x_leaf_ctr), y_leaf, (0.180 + leaf_h - stile_w) / 2.0),
                 mat=M["steel_plant_grey"], parent=root, bev=0.002)

        # Deep Acoustic Aerofoil Louvre Blades with Mineral Wool (RW 26 dB)
        ac_blade_w = leaf_w - 2 * stile_w
        ac_blade_h = 0.080
        ac_blade_d = 0.065
        ac_pitch   = 0.095
        n_ac_blades = int((2.000) / ac_pitch)

        for bi in range(n_ac_blades):
            bz = 0.200 + bi * ac_pitch
            # Aerofoil outer casing
            std.rbox(f"{leaf_name}_blade_{bi}", (ac_blade_w, ac_blade_d, ac_blade_h),
                     (x_leaf_ctr, y_leaf, bz), mat=M["steel_plant_grey"], parent=root, bev=0.002)
            # Internal acoustic mineral wool media core (visible through perforations)
            std.rbox(f"{leaf_name}_wool_{bi}", (ac_blade_w - 0.008, ac_blade_d - 0.010, ac_blade_h - 0.010),
                     (x_leaf_ctr, y_leaf, bz), mat=M["acoustic_media"], parent=root)

    # 4. Inactive Leaf Flush Shoot Bolts (Top & Bottom on Left Leaf Meeting Stile)
    # Top shoot bolt
    std.rbox("shoot_bolt_top", (0.024, 0.015, 0.160), (-0.025, y_leaf, leaf_h - 0.100),
             mat=M["brass"], parent=root, bev=0.001)
    cyl_axis("shoot_bolt_lever_t", 0.005, 0.025, (-0.025, y_leaf - leaf_th / 2.0 - 0.008, leaf_h - 0.100),
             M["brass"], root, axis="Y", verts=12)
    # Bottom shoot bolt
    std.rbox("shoot_bolt_bot", (0.024, 0.015, 0.160), (-0.025, y_leaf, 0.100),
             mat=M["brass"], parent=root, bev=0.001)
    cyl_axis("shoot_bolt_lever_b", 0.005, 0.025, (-0.025, y_leaf - leaf_th / 2.0 - 0.008, 0.100),
             M["brass"], root, axis="Y", verts=12)

    # 5. Active Leaf Hardware (Right Leaf)
    x_act_lock = 0.045
    z_act_lock = 1.050
    std.rbox("active_escutcheon", (0.035, 0.010, 0.180), (x_act_lock, y_leaf - leaf_th / 2.0 - 0.005, z_act_lock),
             mat=M["stainless"], parent=root, bev=0.002)
    cyl_axis("active_lever_spindle", 0.010, 0.024, (x_act_lock, y_leaf - leaf_th / 2.0 - 0.014, z_act_lock),
             M["stainless"], root, axis="Y", verts=16)
    cyl_axis("active_lever_bar", 0.009, 0.130, (x_act_lock + 0.065, y_leaf - leaf_th / 2.0 - 0.026, z_act_lock),
             M["stainless"], root, axis="X", verts=20, bev=0.002)

    # Heavy-Duty Ball-Bearing Pivot Hinges (4 hinges per leaf)
    for hz in (0.200, 0.850, 1.500, 2.150):
        # Left leaf hinge
        cyl_axis(f"ac_hinge_l_{hz:.2f}", 0.012, 0.120, (-outer_w / 2.0 + jamb_w - 0.002, y_leaf, hz),
                 M["stainless"], root, axis="Z", verts=20, bev=0.001)
        # Right leaf hinge
        cyl_axis(f"ac_hinge_r_{hz:.2f}", 0.012, 0.120, ( outer_w / 2.0 - jamb_w + 0.002, y_leaf, hz),
                 M["stainless"], root, axis="Z", verts=20, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 3: Weathered Rooftop Access Panel with Warning Plate
def build_weathered_panel(x_offset, M):
    root = std.root("service_door__weathered_panel", loc=(x_offset, 0, 0))

    panel_w = 0.800   # 800 mm panel width
    panel_h = 1.200   # 1200 mm panel height
    panel_th = 0.060  # 60 mm curb/door depth
    curb_th = 0.080
    z_base = 0.150    # mounted on 150 mm concrete roof curb upstand

    # 1. Structural Concrete Roof Curb Upstand (Z = 0.0 to 0.150 m)
    std.rbox("panel_roof_curb", (panel_w + 0.160, panel_th + 0.120, z_base),
             (0, 0, z_base / 2.0), mat=M["steel_plant_grey"], parent=root, bev=0.003)

    # 2. Galvanized Angle Perimeter Frame
    z_panel_ctr = z_base + panel_h / 2.0
    std.rbox("panel_angle_frame", (panel_w + 0.040, panel_th + 0.020, panel_h + 0.040),
             (0, 0, z_panel_ctr), mat=M["galv_weathered"], parent=root, bev=0.002)

    # 3. Weather-Drip Head Shed / Z-Flashing Canopy Hood on Frame Head
    # 100 mm sloped canopy shedding water forward (-Y)
    std.rbox("drip_shed_canopy", (panel_w + 0.120, 0.100, 0.020),
             (0, -0.040, z_base + panel_h + 0.030), mat=M["galv_weathered"], parent=root, bev=0.002)
    # Downward drip lip bend
    std.rbox("drip_shed_lip", (panel_w + 0.120, 0.004, 0.025),
             (0, -0.090, z_base + panel_h + 0.020), mat=M["galv_weathered"], parent=root, bev=0.001)

    # 4. Galvanized Steel Door Panel Face with Pressed Weather Louvres
    y_panel = -panel_th / 2.0 - 0.008
    std.rbox("access_panel_leaf", (panel_w, 0.020, panel_h),
             (0, y_panel, z_panel_ctr), mat=M["galv_weathered"], parent=root, bev=0.002)

    # 4 Rows of Pressed Horizontal Weather Louvres (Z = z_base + 0.200 to 0.500 m)
    for li in range(4):
        lz = z_base + 0.220 + li * 0.080
        # Pressed louvre hood bulge
        std.rbox(f"pressed_louvre_{li}", (0.500, 0.018, 0.035),
                 (0, y_panel - 0.010, lz), mat=M["galv_weathered"], parent=root, bev=0.001)
        # Dark shadow intake slot
        std.rbox(f"pressed_slot_{li}", (0.480, 0.004, 0.012),
                 (0, y_panel - 0.005, lz - 0.014), mat=M["hazard_black"], parent=root)

    # 5. Bold Hazard Warning Plate ("CAUTION: ELECTRICAL / HVAC PLANT")
    # Centered at Z = z_base + 0.850 m (400 x 180 mm plate)
    z_sign = z_base + 0.850
    std.rbox("hazard_plate_base", (0.420, 0.005, 0.200), (0, y_panel - 0.012, z_sign),
             mat=M["hazard_yellow"], parent=root, bev=0.002)
    # Black chevron hazard stripes border
    std.rbox("hazard_stripe_top", (0.400, 0.006, 0.020), (0, y_panel - 0.013, z_sign + 0.080),
             mat=M["hazard_black"], parent=root)
    std.rbox("hazard_stripe_bot", (0.400, 0.006, 0.020), (0, y_panel - 0.013, z_sign - 0.080),
             mat=M["hazard_black"], parent=root)
    # Caution text embossed header
    std.rbox("caution_text_box", (0.340, 0.007, 0.045), (0, y_panel - 0.014, z_sign + 0.035),
             mat=M["hazard_black"], parent=root, bev=0.001)
    # HVAC PLANT subtext lines
    std.rbox("hvac_text_line1", (0.280, 0.006, 0.015), (0, y_panel - 0.013, z_sign - 0.015),
             mat=M["hazard_black"], parent=root)
    std.rbox("hvac_text_line2", (0.240, 0.006, 0.012), (0, y_panel - 0.013, z_sign - 0.040),
             mat=M["hazard_black"], parent=root)
    # 4 Corner mounting rivets
    for rx in (-0.190, 0.190):
        for rz in (z_sign - 0.080, z_sign + 0.080):
            cyl_axis(f"sign_rivet_{rx:.2f}_{rz:.2f}", 0.004, 0.008, (rx, y_panel - 0.014, rz),
                     M["stainless"], root, axis="Y", verts=8)

    # 6. Heavy Forged Steel Padlock Hasp & Staple with Brass Padlock
    # Mounted on Right edge at Z = z_base + 0.600 m (strike side)
    x_hasp = panel_w / 2.0 - 0.070
    z_hasp = z_base + 0.600
    # Hasp hinged baseplate
    std.rbox("hasp_baseplate", (0.045, 0.008, 0.060), (x_hasp - 0.060, y_panel - 0.012, z_hasp),
             mat=M["forged_hasp"], parent=root, bev=0.001)
    # Case-hardened slotted hasp arm
    std.rbox("hasp_slotted_arm", (0.110, 0.008, 0.035), (x_hasp, y_panel - 0.018, z_hasp),
             mat=M["forged_hasp"], parent=root, bev=0.002)
    # Fixed staple loop projecting through hasp slot
    std.torus("staple_eye_loop", 0.014, 0.004, (x_hasp + 0.035, y_panel - 0.024, z_hasp),
              mat=M["forged_hasp"], parent=root, rot=(0, math.pi / 2, 0))

    # Heavy Brass Padlock hanging from staple
    # Solid brass body (50 x 20 x 42 mm)
    std.rbox("padlock_body", (0.050, 0.020, 0.042), (x_hasp + 0.035, y_panel - 0.040, z_hasp - 0.035),
             mat=M["padlock_brass"], parent=root, bev=0.002)
    # Hardened steel shackle loop
    std.torus("padlock_shackle", 0.016, 0.0045, (x_hasp + 0.035, y_panel - 0.040, z_hasp - 0.012),
              mat=M["stainless"], parent=root, rot=(math.pi / 2, 0, 0))

    # 7. Continuous Heavy-Duty Stainless Steel Piano Hinge along Left Edge
    cyl_axis("piano_hinge_pin", 0.006, panel_h, (-panel_w / 2.0 + 0.004, y_panel + 0.008, z_panel_ctr),
             M["stainless"], root, axis="Z", verts=16, bev=0.001)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building service_door (3 variants)...")
    # Position variants centered along X: -2.000 m, 0.000 m, +2.000 m
    r_single  = build_single_louvred(  -2.000, M)
    r_double  = build_double_acoustic(  0.000, M)
    r_weather = build_weathered_panel(  2.000, M)
    roots = [r_single, r_double, r_weather]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total service_door tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("service_door", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.15)
    elapsed = time.time() - t0
    print(f"FINISHED service_door: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
