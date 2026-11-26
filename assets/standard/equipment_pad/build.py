"""AVITOR Standard Kit: equipment_pad (Tier 3 building fabric, asset #23).
Vibration-isolated equipment plinths & structural dunnage for outdoor HVAC equipment.

Variants:
  1. roof_plinth: Cast-in-place reinforced concrete plinth (100mm thick) on rooftop membrane
     with Mason Industries SLF open spring vibration isolators (25mm deflection), neoprene acoustic cups,
     M12 anchor studs, and galvanized equipment mounting channels.
  2. yard_pad: Ground-level utility yard plinth with chamfered perimeter curbs, waffle neoprene isolation pads
     (50 durometer), drainage slope, surrounding pea gravel border, and brass earthing terminal.
  3. steel_dunnage: Elevated structural steel dunnage frame (W-beam section with hot-dip galvanized finish),
     cross-bracing, seismic-rated restrained spring mounts, column pedestal legs, and underside riser clearance.

Sources:
  - Mason Industries Vibration Isolation Catalog (SLF Open Spring Mounts & SLR Seismic Restrained Mounts).
  - Mason Industries Super W 50 Durometer Waffle Neoprene Pads.
  - ASHRAE HVAC Applications Handbook (Chapter 48: Sound and Vibration Control).
  - AISC Steel Construction Manual (W6x9 & HEA 100 Structural Dunnage Standards).

Origin: (0, 0, 0) at base centre. Front faces -Y.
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

def hex_bolt(name, r_core, h_core, af, h_head, loc, mat, parent, axis="Z"):
    """Hex bolt head and threaded stud."""
    r_head = (af / 2.0) / math.cos(math.pi / 6.0)
    cyl_axis(f"{name}_stud", r_core, h_core, loc, mat, parent, axis=axis, verts=16, bev=0.0005)
    z_head = loc[2] + h_core / 2.0 + h_head / 2.0
    return cyl_axis(f"{name}_head", r_head, h_head, (loc[0], loc[1], z_head), mat, parent, axis=axis, verts=6, bev=0.0008)

def helical_spring(name, r_coil, r_wire, pitch, n_coils, loc, mat, parent):
    """Generates an authentic 3D helical open spring along Z."""
    pts = []
    n_pts = int(n_coils * 24)
    h_total = n_coils * pitch
    for i in range(n_pts + 1):
        t = i / 24.0
        angle = t * 2.0 * math.pi
        z = (t / n_coils) * h_total - h_total / 2.0
        x = r_coil * math.cos(angle)
        y = r_coil * math.sin(angle)
        pts.append(Vector((loc[0] + x, loc[1] + y, loc[2] + z)))
    return std.tube(name, pts, r=r_wire, mat=mat, parent=parent)

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Concrete & Architectural Finishes
    m_concrete_plinth = std._principled("ep_concrete_plinth", S("#8C8A85"), rough=0.80, noise=0.14, bump=0.06)
    m_concrete_deck = std._principled("ep_concrete_deck", S("#75736E"), rough=0.85, noise=0.18, bump=0.08)
    m_membrane = std._principled("ep_roof_membrane", S("#28292B"), rough=0.72, noise=0.12, bump=0.06)
    m_gravel = std._principled("ep_pea_gravel", S("#98948E"), rough=0.90, noise=0.25, bump=0.22)
    m_timber_edge = std._principled("ep_timber_curb", S("#544336"), rough=0.65, noise=0.10, bump=0.05)

    # Metals & Structural
    m_galv = std.M("galvanized")
    m_steel = std.M("steel_brushed")
    m_steel_cast = std._principled("ep_steel_cast", S("#3B3D40"), rough=0.48, metal=0.75, noise=0.10)
    m_spring_yellow = std._principled("ep_spring_yellow", S("#F5B800"), rough=0.32, noise=0.04)
    m_seismic_red = std._principled("ep_seismic_red", S("#C62828"), rough=0.38, noise=0.04)
    m_stainless = std.M("stainless")
    m_chrome = std.M("chrome")
    m_brass = std.M("brass")

    # Isolation Rubbers
    m_neoprene_cup = std._principled("ep_neoprene_cup", S("#161718"), rough=0.70, noise=0.06)
    m_neoprene_waffle = std._principled("ep_neoprene_waffle", S("#1C1D1F"), rough=0.65, noise=0.08, bump=0.12)
    m_rubber = std.M("rubber")
    m_earth_wire = std._principled("ep_earth_wire", S("#4CAF50"), rough=0.35, noise=0.02)

    return dict(
        concrete_plinth=m_concrete_plinth,
        concrete_deck=m_concrete_deck,
        membrane=m_membrane,
        gravel=m_gravel,
        timber_edge=m_timber_edge,
        galv=m_galv,
        steel=m_steel,
        steel_cast=m_steel_cast,
        spring_yellow=m_spring_yellow,
        seismic_red=m_seismic_red,
        stainless=m_stainless,
        chrome=m_chrome,
        brass=m_brass,
        neoprene_cup=m_neoprene_cup,
        neoprene_waffle=m_neoprene_waffle,
        rubber=m_rubber,
        earth_wire=m_earth_wire,
    )

# ---------------------------------------------------------------- Variant 1: roof_plinth
def build_roof_plinth(cx, M):
    """Variant 1: cast-in-place reinforced concrete plinth (100mm thick) on rooftop membrane.
    Mason Industries SLF open spring vibration isolators (25mm deflection), neoprene acoustic cups,
    and M12 anchor studs.
    """
    root = std.root("equipment_pad__roof_plinth", loc=(cx, 0, 0))

    # 1. Rooftop Structural Concrete Deck Slab
    w_deck = 1.500
    d_deck = 0.900
    th_deck = 0.060
    std.rbox("roof_deck_slab", (w_deck, d_deck, th_deck), (0, 0, th_deck / 2.0),
             mat=M["concrete_deck"], parent=root, bev=0.003)

    # 2. Waterproof Bituminous Membrane Sheet (4mm APP with welded lap seams)
    z_mem = th_deck + 0.002
    std.rbox("roof_membrane_sheet", (w_deck - 0.010, d_deck - 0.010, 0.004),
             (0, 0, z_mem), mat=M["membrane"], parent=root, bev=0.001)
    # Heat-welded overlap seam line across membrane
    std.rbox("roof_membrane_seam", (w_deck - 0.010, 0.020, 0.002),
             (0, 0.200, z_mem + 0.002), mat=M["membrane"], parent=root, bev=0.0005)

    # 3. Cast-in-Place Reinforced Concrete Equipment Plinth (1250 x 680 x 100 mm thick)
    w_plinth = 1.250
    d_plinth = 0.680
    th_plinth = 0.100
    z_plinth_mid = th_deck + 0.004 + th_plinth / 2.0
    z_plinth_top = th_deck + 0.004 + th_plinth

    std.rbox("roof_concrete_plinth", (w_plinth, d_plinth, th_plinth),
             (0, 0, z_plinth_mid), mat=M["concrete_plinth"], parent=root, bev=0.006)

    # 4. 4 Mason Industries SLF Open Spring Vibration Isolators (25 mm nominal deflection)
    # Positions corresponding to equipment skid feet
    iso_x = 0.420
    iso_y = 0.200
    z_iso_base = z_plinth_top

    for ix in (-iso_x, iso_x):
        for iy in (-iso_y, iso_y):
            # Neoprene friction pad under baseplate
            std.rbox(f"slf_pad_{ix:.2f}_{iy:.2f}", (0.120, 0.080, 0.006),
                     (ix, iy, z_iso_base + 0.003), mat=M["rubber"], parent=root, bev=0.0005)
            # Ductile iron baseplate with anchor holes
            std.rbox(f"slf_baseplate_{ix:.2f}_{iy:.2f}", (0.120, 0.080, 0.012),
                     (ix, iy, z_iso_base + 0.012), mat=M["steel_cast"], parent=root, bev=0.001)
            # M12 galvanized expansion anchors into concrete
            for ax in (-0.045, 0.045):
                hex_bolt(f"slf_anchor_{ix:.2f}_{iy:.2f}_{ax:.2f}", 0.006, 0.020, 0.018, 0.008,
                         (ix + ax, iy, z_iso_base + 0.020), M["galv"], root, axis="Z")

            # Lower spring locating boss
            cyl_axis(f"slf_boss_bot_{ix:.2f}_{iy:.2f}", 0.028, 0.010,
                     (ix, iy, z_iso_base + 0.023), M["steel_cast"], root, axis="Z", verts=20, bev=0.001)

            # Heavy Helical Open Spring (yellow powder-coated high-tensile steel, Ø12 mm wire, 60 mm OD)
            z_spring_mid = z_iso_base + 0.075
            helical_spring(f"slf_spring_{ix:.2f}_{iy:.2f}", r_coil=0.025, r_wire=0.006,
                           pitch=0.018, n_coils=4.5, loc=(ix, iy, z_spring_mid), mat=M["spring_yellow"], parent=root)

            # Upper ductile iron load cup with neoprene acoustic isolation bushing
            z_top_cup = z_iso_base + 0.125
            cyl_axis(f"slf_neoprene_cup_{ix:.2f}_{iy:.2f}", 0.034, 0.014,
                     (ix, iy, z_top_cup), M["neoprene_cup"], root, axis="Z", verts=24, bev=0.001)
            cyl_axis(f"slf_load_cup_{ix:.2f}_{iy:.2f}", 0.038, 0.012,
                     (ix, iy, z_top_cup + 0.010), M["steel_cast"], root, axis="Z", verts=24, bev=0.001)

            # M12 central levelling adjustment stud + dual locknuts
            hex_bolt(f"slf_level_stud_{ix:.2f}_{iy:.2f}", 0.006, 0.040, 0.019, 0.009,
                     (ix, iy, z_top_cup + 0.026), M["stainless"], root, axis="Z")

    # 5. Galvanized Steel Equipment Mounting C-Channels across pairs of spring mounts
    # 2 parallel channels along Y at x = ±iso_x
    z_chan = z_iso_base + 0.145
    for cx_pos in (-iso_x, iso_x):
        std.rbox(f"mount_channel_{cx_pos:.2f}", (0.075, d_plinth - 0.080, 0.040),
                 (cx_pos, 0, z_chan), mat=M["galv"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: yard_pad
def build_yard_pad(cx, M):
    """Variant 2: ground-level utility yard plinth with chamfered perimeter curbs.
    Waffle neoprene isolation pads (50 durometer), drainage slope, surrounding gravel border,
    and brass earthing terminal.
    """
    root = std.root("equipment_pad__yard_pad", loc=(cx, 0, 0))

    # 1. Surrounding Pea-Gravel Drainage Trench (1650 x 1050 mm bed retained by treated timber curbs)
    w_trench = 1.650
    d_trench = 1.050
    h_gravel = 0.050

    # Pea-gravel fill bed
    std.rbox("yard_gravel_bed", (w_trench, d_trench, h_gravel), (0, 0, h_gravel / 2.0),
             mat=M["gravel"], parent=root, bev=0.002)

    # Perimeter treated timber border edging (100 x 50 mm timber sleepers)
    std.rbox("yard_timber_front", (w_trench + 0.100, 0.050, 0.080), (0, -d_trench / 2.0 - 0.025, 0.040),
             mat=M["timber_edge"], parent=root, bev=0.002)
    std.rbox("yard_timber_back", (w_trench + 0.100, 0.050, 0.080), (0, d_trench / 2.0 + 0.025, 0.040),
             mat=M["timber_edge"], parent=root, bev=0.002)
    std.rbox("yard_timber_l", (0.050, d_trench, 0.080), (-w_trench / 2.0 - 0.025, 0, 0.040),
             mat=M["timber_edge"], parent=root, bev=0.002)
    std.rbox("yard_timber_r", (0.050, d_trench, 0.080), (w_trench / 2.0 + 0.025, 0, 0.040),
             mat=M["timber_edge"], parent=root, bev=0.002)

    # 2. Monolithic Utility Yard Concrete Plinth (1350 x 750 x 150 mm H with chamfered perimeter curbs)
    w_plinth = 1.350
    d_plinth = 0.750
    h_plinth = 0.150
    z_plinth_mid = h_plinth / 2.0
    z_plinth_top = h_plinth

    std.rbox("yard_concrete_plinth", (w_plinth, d_plinth, h_plinth),
             (0, 0, z_plinth_mid), mat=M["concrete_plinth"], parent=root, bev=0.008)

    # Chamfered perimeter curb detail
    std.rbox("yard_curb_chamfer_f", (w_plinth - 0.020, 0.025, 0.025),
             (0, -d_plinth / 2.0 + 0.012, z_plinth_top - 0.008), mat=M["concrete_plinth"], parent=root,
             rot=(math.pi / 4.0, 0, 0), bev=0.001)

    # 3. 4 Heavy-Duty Waffle Neoprene Isolation Pads (Mason Industries Super W, 50 Durometer Shore A)
    # Dimensions: 100 x 100 x 20 mm thick with cross-ribbed waffle pattern
    iso_x = 0.420
    iso_y = 0.200
    z_pad = z_plinth_top + 0.010

    for ix in (-iso_x, iso_x):
        for iy in (-iso_y, iso_y):
            # Base waffle neoprene pad
            std.rbox(f"waffle_pad_{ix:.2f}_{iy:.2f}", (0.100, 0.100, 0.020),
                     (ix, iy, z_pad), mat=M["neoprene_waffle"], parent=root, bev=0.001)

            # Molded cross-ribbed waffle texture ribs (simulated with fine embossed grid)
            for rx in (-0.035, 0.000, 0.035):
                std.rbox(f"waffle_rib_x_{ix:.2f}_{iy:.2f}_{rx:.2f}", (0.006, 0.090, 0.002),
                         (ix + rx, iy, z_pad + 0.011), mat=M["rubber"], parent=root)
            for ry in (-0.035, 0.000, 0.035):
                std.rbox(f"waffle_rib_y_{ix:.2f}_{iy:.2f}_{ry:.2f}", (0.090, 0.006, 0.002),
                         (ix, iy + ry, z_pad + 0.011), mat=M["rubber"], parent=root)

            # Galvanized equipment foot load spreader plate (110 x 110 x 8 mm)
            std.rbox(f"waffle_spreader_{ix:.2f}_{iy:.2f}", (0.110, 0.110, 0.008),
                     (ix, iy, z_pad + 0.016), mat=M["galv"], parent=root, bev=0.001)

            # Stainless steel anchor stud + neoprene acoustic isolation collar & washer
            cyl_axis(f"waffle_washer_{ix:.2f}_{iy:.2f}", 0.016, 0.004,
                     (ix, iy, z_pad + 0.022), M["neoprene_cup"], root, axis="Z", verts=20)
            hex_bolt(f"waffle_stud_{ix:.2f}_{iy:.2f}", 0.005, 0.025, 0.017, 0.008,
                     (ix, iy, z_pad + 0.028), M["stainless"], root, axis="Z")

    # 4. Corner Grounding / Earthing System
    # Solid cast brass earthing terminal lug bolted to plinth corner
    gx = w_plinth / 2.0 - 0.060
    gy = -d_plinth / 2.0 + 0.060
    gz = z_plinth_top + 0.012

    std.rbox("earth_lug_base", (0.045, 0.030, 0.020), (gx, gy, gz), mat=M["brass"], parent=root, bev=0.001)
    cyl_axis("earth_lug_stud", 0.005, 0.016, (gx, gy, gz + 0.015), M["brass"], root, axis="Z", verts=12)

    # Green/yellow copper earthing lead running from lug down into gravel trench
    pts_earth = [
        Vector((gx, gy, gz + 0.015)),
        Vector((gx + 0.040, gy - 0.020, gz + 0.005)),
        Vector((gx + 0.080, gy - 0.060, 0.040)),
        Vector((gx + 0.120, gy - 0.080, 0.015)),
    ]
    std.tube("earth_bonding_wire", pts_earth, r=0.0035, mat=M["earth_wire"], parent=root)

    return root

# ---------------------------------------------------------------- Variant 3: steel_dunnage
def build_steel_dunnage(cx, M):
    """Variant 3: elevated structural steel dunnage frame (W-beam section with hot-dip galvanized finish),
    cross-bracing, seismic-rated restrained spring mounts, and riser clearance.
    """
    root = std.root("equipment_pad__steel_dunnage", loc=(cx, 0, 0))

    # Dunnage Frame Overall Envelope: 1400 mm W x 800 mm D x 450 mm clear elevation
    w_dun = 1.400
    d_dun = 0.800
    h_clear = 0.450  # 450 mm elevation above roof for membrane and MEP clearance

    # 1. 4 Concrete Rooftop Column Pedestal Pads (supporting dunnage legs)
    ped_s = 0.200
    ped_h = 0.080
    leg_x = w_dun / 2.0 - 0.100
    leg_y = d_dun / 2.0 - 0.080

    for lx in (-leg_x, leg_x):
        for ly in (-leg_y, leg_y):
            # Concrete pedestal pad
            std.rbox(f"dun_ped_{lx:.2f}_{ly:.2f}", (ped_s, ped_s, ped_h),
                     (lx, ly, ped_h / 2.0), mat=M["concrete_deck"], parent=root, bev=0.003)
            # Neoprene isolation pad under steel baseplate
            std.rbox(f"dun_ped_pad_{lx:.2f}_{ly:.2f}", (0.160, 0.160, 0.008),
                     (lx, ly, ped_h + 0.004), mat=M["rubber"], parent=root, bev=0.0005)
            # Heavy galvanized steel baseplate (160 x 160 x 12 mm)
            std.rbox(f"dun_baseplate_{lx:.2f}_{ly:.2f}", (0.160, 0.160, 0.012),
                     (lx, ly, ped_h + 0.014), mat=M["galv"], parent=root, bev=0.001)
            # 4 M16 anchor bolts per column
            for bx in (-0.055, 0.055):
                for by in (-0.055, 0.055):
                    hex_bolt(f"dun_bolt_{lx:.2f}_{ly:.2f}_{bx:.2f}_{by:.2f}", 0.008, 0.024, 0.024, 0.010,
                             (lx + bx, ly + by, ped_h + 0.025), M["galv"], root, axis="Z")

            # Column Pedestal Leg (SHS 80x80x5 mm steel tube, height from baseplate to beam soffit)
            h_col = h_clear - (ped_h + 0.020)
            z_col = ped_h + 0.020 + h_col / 2.0
            std.rbox(f"dun_column_{lx:.2f}_{ly:.2f}", (0.080, 0.080, h_col),
                     (lx, ly, z_col), mat=M["galv"], parent=root, bev=0.002)

    # 2. Main Longitudinal Structural Steel Beams (W6x9 / HEA 100 section: 100x100 mm)
    # 2 wide-flange beams running along X at y = ±leg_y
    w_beam_h = 0.100
    w_beam_w = 0.100
    w_beam_th = 0.008
    z_beam_mid = h_clear + w_beam_h / 2.0

    for by in (-leg_y, leg_y):
        # Top flange
        std.rbox(f"w_beam_top_{by:.2f}", (w_dun, w_beam_w, w_beam_th),
                 (0, by, z_beam_mid + w_beam_h / 2.0 - w_beam_th / 2.0), mat=M["galv"], parent=root, bev=0.001)
        # Bottom flange
        std.rbox(f"w_beam_bot_{by:.2f}", (w_dun, w_beam_w, w_beam_th),
                 (0, by, z_beam_mid - w_beam_h / 2.0 + w_beam_th / 2.0), mat=M["galv"], parent=root, bev=0.001)
        # Vertical web
        std.rbox(f"w_beam_web_{by:.2f}", (w_dun, 0.006, w_beam_h - 2 * w_beam_th),
                 (0, by, z_beam_mid), mat=M["galv"], parent=root, bev=0.0005)

    # 3. Transverse C-Channel Cross-Beams (PFC 100x50 mm) connecting main beams
    for bx in (-leg_x, 0.0, leg_x):
        std.rbox(f"dun_cross_beam_{bx:.2f}", (0.050, 2 * leg_y, 0.100),
                 (bx, 0, z_beam_mid), mat=M["galv"], parent=root, bev=0.001)
        # Heavy connection gusset angles & hex bolts
        for by in (-leg_y + 0.060, leg_y - 0.060):
            std.rbox(f"dun_gusset_{bx:.2f}_{by:.2f}", (0.055, 0.008, 0.080),
                     (bx, by, z_beam_mid), mat=M["galv"], parent=root, bev=0.0008)

    # 4. Diagonal Cross-Bracing (L40x40x4 mm structural angle iron) for seismic/wind stability
    # X-bracing in the central bay between columns
    std.rbox("diag_brace_1", (0.040, 2 * leg_y, 0.006),
             (0, 0, h_clear / 2.0 + 0.040), mat=M["galv"], parent=root, rot=(0, math.radians(22), 0), bev=0.0005)
    std.rbox("diag_brace_2", (0.040, 2 * leg_y, 0.006),
             (0, 0, h_clear / 2.0 + 0.040), mat=M["galv"], parent=root, rot=(0, math.radians(-22), 0), bev=0.0005)

    # 5. 4 Seismic-Rated Restrained Spring Mounts (Mason Industries SLR / Kinetics FHS class)
    # Heavy fabricated steel housing box with vertical restraint uplift limit stops
    iso_x = 0.420
    iso_y = 0.200
    z_mount_base = h_clear + w_beam_h

    for ix in (-iso_x, iso_x):
        for iy in (-iso_y, iso_y):
            # Seismic housing baseplate bolted to top flange of W-beam
            std.rbox(f"slr_baseplate_{ix:.2f}_{iy:.2f}", (0.130, 0.100, 0.012),
                     (ix, iy, z_mount_base + 0.006), mat=M["steel_cast"], parent=root, bev=0.001)

            # Vertical seismic restraint side housing walls (red powder-coated steel)
            for wx in (-0.055, 0.055):
                std.rbox(f"slr_wall_{ix:.2f}_{iy:.2f}_{wx:.2f}", (0.012, 0.090, 0.110),
                         (ix + wx, iy, z_mount_base + 0.065), mat=M["seismic_red"], parent=root, bev=0.001)

            # Top restraint stop bridge plate
            std.rbox(f"slr_bridge_{ix:.2f}_{iy:.2f}", (0.130, 0.090, 0.012),
                     (ix, iy, z_mount_base + 0.120), mat=M["seismic_red"], parent=root, bev=0.001)

            # Internal heavy spring + neoprene snubber cup visible through open front/rear
            helical_spring(f"slr_spring_{ix:.2f}_{iy:.2f}", r_coil=0.024, r_wire=0.006,
                           pitch=0.018, n_coils=3.5, loc=(ix, iy, z_mount_base + 0.065), mat=M["spring_yellow"], parent=root)

            # Top equipment load plate protruding above restraint bridge
            std.rbox(f"slr_load_plate_{ix:.2f}_{iy:.2f}", (0.090, 0.070, 0.012),
                     (ix, iy, z_mount_base + 0.130), mat=M["steel_cast"], parent=root, bev=0.001)

            # M14 heavy levelling stud + seismic snubber locknuts
            hex_bolt(f"slr_stud_{ix:.2f}_{iy:.2f}", 0.007, 0.035, 0.022, 0.010,
                     (ix, iy, z_mount_base + 0.145), M["stainless"], root, axis="Z")

    # 6. Underside Riser Pipe Clearance & Trapeze Support Channels (Unistrut P1000)
    # Trapeze channels suspended below dunnage beams for pipe runs
    z_trap = 0.280
    std.rbox("dunnage_trapeze_strut", (w_dun - 0.100, 0.041, 0.041), (0, 0, z_trap),
             mat=M["galv"], parent=root, bev=0.001)
    # M10 threaded drop rods suspending the trapeze from W-beams
    for tx in (-0.500, 0.500):
        cyl_axis(f"trap_rod_{tx:.2f}", 0.005, h_clear - z_trap, (tx, 0, (h_clear + z_trap) / 2.0),
                 M["stainless"], root, axis="Z", verts=12)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building equipment_pad (3 variants)...")
    r_roof    = build_roof_plinth(-1.80, M)
    r_yard    = build_yard_pad(0.00, M)
    r_dunnage = build_steel_dunnage(1.80, M)
    roots = [r_roof, r_yard, r_dunnage]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total equipment_pad tris across all 3 variants: {total_tris}")

    # Studio proof camera: 3/4 front, front elevation, 3/4 back showing springs/dunnage
    t0 = time.time()
    st = std.finish("equipment_pad", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.10)
    elapsed = time.time() - t0
    print(f"FINISHED equipment_pad: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
