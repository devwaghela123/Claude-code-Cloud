"""AVITOR Standard Kit: shed_bay (Factory Pack, asset #64).
Industrial factory portal frame, truss girder, and sawtooth roof bay modules.

Variants:
  - standard_peb_tapered_portal: Pre-engineered building (PEB) portal frame bay (6.0 x 6.0 m module) with built-up
                                 tapered I-beam columns and rafters, heavy bolted haunch connections, cold-formed galvanized
                                 Z-purlins, insulated trapezoidal sandwich roof panels with polycarbonate skylight, and
                                 interior crane runway corbel brackets.
  - heavy_truss_lattice_girder: Heavy industrial structural steel bay with parallel chord Pratt roof truss built from
                                angle iron and square hollow section web members, laced twin-channel columns, roof bracing
                                rods with turnbuckles, and corrugated metal wall/roof sheeting.
  - sawtooth_northlight_bay: Traditional textile/precision manufacturing sawtooth northlight roof bay with vertical glazed
                             clerestory window wall, sloped insulated roof deck draining into deep galvanized box gutter
                             with rainwater hopper downpipes, and tubular steel pipe columns with bracket bracing.

Real dimensions:
  - Span: 6.00 m (X-axis).
  - Bay spacing / depth: 6.00 m (Y-axis).
  - Eave height: ~4.80 - 5.00 m, Ridge / peak height: ~6.00 - 6.50 m.
  - MBMA (Metal Building Manufacturers Association) / AISC / British Steel portal frame standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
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
    # Structural Steels & Coatings
    m_peb_blue = std._principled("structural_peb_blue", S("#203E5F"), rough=0.38, noise=0.04)
    m_red_oxide = std._principled("structural_red_oxide", S("#853229"), rough=0.55, noise=0.06)
    m_steel_dark = std._principled("structural_charcoal", S("#26292D"), rough=0.45, noise=0.04)
    m_galv_purlin = std._principled("galvanized_cold_formed", S("#A8ADB2"), rough=0.30, metal=0.85, noise=0.05)
    m_galv_box = std.M("galvanized")

    # Cladding & Panels
    m_sandwich_panel = std._principled("sandwich_panel_ral9002", S("#D2D5D8"), rough=0.35, noise=0.02)
    m_corrugated_grey = std._principled("corrugated_metal_grey", S("#7A8086"), rough=0.40, metal=0.8, noise=0.05)
    m_skylight_poly = std._principled("skylight_polycarbonate", S("#C8E8F8"), rough=0.15, trans=0.75, ior=1.52, alpha=0.80)
    m_wired_glass = std._principled("clerestory_wired_glass", S("#90AAB8"), rough=0.10, trans=0.82, ior=1.52, alpha=0.85)

    # Crane & Accents
    m_crane_yellow = std._principled("crane_safety_yellow", S("#F5B000"), rough=0.35)
    m_rail_steel = std._principled("crane_rail_hardened", S("#3C4044"), rough=0.20, metal=0.95)
    m_chrome_turnbuckle = std.M("chrome")
    m_brass = std.M("brass")

    return dict(
        peb_blue=m_peb_blue,
        red_oxide=m_red_oxide,
        steel_dark=m_steel_dark,
        galv_purlin=m_galv_purlin,
        galv_box=m_galv_box,
        sandwich_panel=m_sandwich_panel,
        corrugated_grey=m_corrugated_grey,
        skylight_poly=m_skylight_poly,
        wired_glass=m_wired_glass,
        crane_yellow=m_crane_yellow,
        rail_steel=m_rail_steel,
        chrome_turnbuckle=m_chrome_turnbuckle,
        brass=m_brass,
    )

# ---------------------------------------------------------------- Variant 1: standard_peb_tapered_portal
def build_peb_tapered_portal(x_offset, M):
    root = std.root("shed_bay__standard_peb_tapered_portal", loc=(x_offset, 0, 0))

    # Module dimensions: Span = 6.00 m (X = -3.00 to +3.00 m), Bay Depth = 6.00 m (Y = -3.00 to +3.00 m).
    # Eave height = 4.80 m, Ridge height = 6.00 m.
    # Two PEB portal frames at Y = -3.00 m and Y = +3.00 m.

    for fy in (-3.00, 3.00):
        prefix = f"frame_{'f' if fy < 0 else 'r'}"

        # 1. Baseplates with anchor bolts & triangular stiffener gussets (at X = -3.00 and X = +3.00)
        for col_x in (-3.00, 3.00):
            std.rbox(f"{prefix}_baseplate_{col_x}", (0.50, 0.40, 0.030), (col_x, fy, 0.015), mat=M["peb_blue"], parent=root, bev=0.003)
            # 4 heavy anchor bolts with hex nuts
            for bx in (col_x - 0.18, col_x + 0.18):
                for by in (fy - 0.12, fy + 0.12):
                    cyl_axis(f"{prefix}_bolt_{bx}_{by}", 0.016, 0.080, (bx, by, 0.040), M["galv_purlin"], root, verts=14)
            # Stiffener gusset plates
            std.rbox(f"{prefix}_gusset_l_{col_x}", (0.015, 0.32, 0.150), (col_x - 0.12, fy, 0.090), mat=M["peb_blue"], parent=root, bev=0.002)
            std.rbox(f"{prefix}_gusset_r_{col_x}", (0.015, 0.32, 0.150), (col_x + 0.12, fy, 0.090), mat=M["peb_blue"], parent=root, bev=0.002)

        # 2. Built-up Tapered I-Beam Columns (tapering from 350 mm at base to 700 mm at haunch at Z = 4.80 m)
        for side, col_x in (("left", -3.00), ("right", 3.00)):
            # Tapered column represented with flange and web
            web_cx = col_x + (0.16 if side == "left" else -0.16)
            std.rbox(f"{prefix}_col_web_{side}", (0.012, 0.22, 4.70), (web_cx, fy, 2.40), mat=M["peb_blue"], parent=root, bev=0.002)
            std.rbox(f"{prefix}_col_flange_outer_{side}", (0.24, 0.016, 4.75), (col_x, fy, 2.40), mat=M["peb_blue"], parent=root, bev=0.002)
            # Inner tapered flange
            inner_x = col_x + (0.35 if side == "left" else -0.35)
            std.rbox(f"{prefix}_col_flange_inner_{side}", (0.24, 0.016, 4.70), (inner_x, fy, 2.40), mat=M["peb_blue"], parent=root, bev=0.002)

            # Crane corbel bracket at Z = 3.40 m on interior face
            crane_corbel_x = col_x + (0.45 if side == "left" else -0.45)
            std.rbox(f"{prefix}_crane_corbel_{side}", (0.25, 0.22, 0.300), (crane_corbel_x, fy, 3.40), mat=M["peb_blue"], parent=root, bev=0.004)

        # 3. Bolted Haunch Connections (Z = 4.80 m)
        for side, col_x in (("left", -3.00), ("right", 3.00)):
            haunch_x = col_x + (0.35 if side == "left" else -0.35)
            std.rbox(f"{prefix}_haunch_plate_{side}", (0.30, 0.26, 0.400), (haunch_x, fy, 4.65), mat=M["peb_blue"], parent=root, bev=0.003)
            # Haunch flange stiffeners
            std.rbox(f"{prefix}_haunch_stiff_{side}", (0.25, 0.015, 0.350), (haunch_x, fy, 4.65), mat=M["peb_blue"], parent=root, bev=0.002)

        # 4. Tapered PEB Rafters (sloping from Z = 4.80 m at eave to Z = 6.00 m at ridge apex at X = 0)
        # Left rafter (sloping up from X = -3.0 to 0)
        ang_l = math.atan2(1.20, 3.00)
        std.rbox(f"{prefix}_rafter_web_l", (0.012, 0.20, 3.20), (-1.50, fy, 5.40), mat=M["peb_blue"], parent=root, bev=0.002, rot=(0, -ang_l, 0))
        std.rbox(f"{prefix}_rafter_flange_top_l", (0.20, 0.015, 3.25), (-1.50, fy, 5.50), mat=M["peb_blue"], parent=root, bev=0.002, rot=(0, -ang_l, 0))
        # Right rafter (sloping down from X = 0 to 3.0)
        ang_r = -ang_l
        std.rbox(f"{prefix}_rafter_web_r", (0.012, 0.20, 3.20), (1.50, fy, 5.40), mat=M["peb_blue"], parent=root, bev=0.002, rot=(0, -ang_r, 0))
        std.rbox(f"{prefix}_rafter_flange_top_r", (0.20, 0.015, 3.25), (1.50, fy, 5.50), mat=M["peb_blue"], parent=root, bev=0.002, rot=(0, -ang_r, 0))

        # Bolted apex ridge connection plate (X = 0, Z = 6.00 m)
        std.rbox(f"{prefix}_apex_plate", (0.35, 0.24, 0.350), (0, fy, 5.95), mat=M["peb_blue"], parent=root, bev=0.003)

    # 5. Longitudinal Structural Members Spanning the 6.0 m Bay (from Y = -3.0 to +3.0):
    # A) Crane Runway Rail Beam (HEB 260) with hardened crane rail (Z = 3.55 m)
    for side, cx in (("left", -2.55), ("right", 2.55)):
        std.rbox(f"crane_runway_beam_{side}", (0.22, 6.00, 0.260), (cx, 0, 3.55), mat=M["crane_yellow"], parent=root, bev=0.004)
        # Steel crane rail on top of runway beam
        std.rbox(f"crane_rail_{side}", (0.07, 6.00, 0.080), (cx, 0, 3.72), mat=M["rail_steel"], parent=root, bev=0.002)

    # B) Cold-Formed Galvanized Z-Purlins (Z200 profile) on roof rafters (5 purlin runs per roof slope)
    for pi in range(5):
        # Left slope purlins
        frac = (pi + 0.5) / 5.0
        px_l = -2.75 + frac * 2.60
        pz_l = 4.88 + frac * 1.05
        std.rbox(f"purlin_z_l_{pi}", (0.065, 6.00, 0.200), (px_l, 0, pz_l), mat=M["galv_purlin"], parent=root, bev=0.002, rot=(0, -ang_l, 0))
        # Right slope purlins
        px_r = 2.75 - frac * 2.60
        pz_r = 4.88 + frac * 1.05
        std.rbox(f"purlin_z_r_{pi}", (0.065, 6.00, 0.200), (px_r, 0, pz_r), mat=M["galv_purlin"], parent=root, bev=0.002, rot=(0, -ang_r, 0))

    # C) Wall Girts (C/Z sections along side walls at Z = 1.20, 2.40, 3.80 m)
    for side, gx in (("left", -3.02), ("right", 3.02)):
        for gi, gz in enumerate((1.20, 2.40, 3.80)):
            std.rbox(f"wall_girt_{side}_{gi}", (0.060, 6.00, 0.160), (gx, 0, gz), mat=M["galv_purlin"], parent=root, bev=0.002)

    # 6. Roof & Wall Cladding
    # Insulated sandwich roof panels (RAL 9002 off-white) on left slope
    std.rbox("roof_panel_left", (3.10, 6.00, 0.050), (-1.55, 0, 5.56), mat=M["sandwich_panel"], parent=root, bev=0.003, rot=(0, -ang_l, 0))
    # Right slope: Sandwich panels on outer sections, central translucent polycarbonate skylight strip
    std.rbox("roof_panel_right_lower", (1.20, 6.00, 0.050), (2.40, 0, 5.20), mat=M["sandwich_panel"], parent=root, bev=0.003, rot=(0, -ang_r, 0))
    # Central translucent polycarbonate skylight strip (1.2 m wide continuous strip)
    std.rbox("roof_skylight_strip", (1.20, 6.00, 0.025), (1.25, 0, 5.65), mat=M["skylight_poly"], parent=root, bev=0.002, rot=(0, -ang_r, 0))
    std.rbox("roof_panel_right_upper", (0.80, 6.00, 0.050), (0.35, 0, 5.95), mat=M["sandwich_panel"], parent=root, bev=0.003, rot=(0, -ang_r, 0))

    # Side wall cladding (partial bay reveal showing internal structural framing)
    std.rbox("wall_cladding_left", (0.040, 3.00, 4.60), (-3.05, 1.50, 2.30), mat=M["sandwich_panel"], parent=root, bev=0.003)

    # 7. Eave Gutter & Downpipe (X = -3.10, along eave)
    std.rbox("eave_gutter_box", (0.18, 6.02, 0.160), (-3.12, 0, 4.80), mat=M["galv_box"], parent=root, bev=0.003)
    cyl_axis("downpipe_tube", 0.045, 4.700, (-3.15, -2.80, 2.40), M["galv_box"], root, verts=16, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: heavy_truss_lattice_girder
def build_heavy_truss_lattice_girder(x_offset, M):
    root = std.root("shed_bay__heavy_truss_lattice_girder", loc=(x_offset, 0, 0))

    # Real dimensions: Span = 6.00 m, Bay Depth = 6.00 m. Eave = 4.80 m, Ridge = 6.30 m.
    # Laced twin-channel columns + Heavy Pratt Roof Truss with turnbuckle cross-bracing.

    for fy in (-3.00, 3.00):
        prefix = f"truss_{'f' if fy < 0 else 'r'}"

        # 1. Laced Twin-Channel Columns (at X = -3.00 and X = +3.00)
        for side, col_x in (("left", -3.00), ("right", 3.00)):
            # Baseplate
            std.rbox(f"{prefix}_baseplate_{side}", (0.55, 0.45, 0.035), (col_x, fy, 0.018), mat=M["red_oxide"], parent=root, bev=0.003)
            # Twin structural channels (UPN 240) spaced 350 mm apart
            for ch_i, cx in enumerate((col_x - 0.16, col_x + 0.16)):
                std.rbox(f"{prefix}_channel_{side}_{ch_i}", (0.080, 0.22, 4.75), (cx, fy, 2.40), mat=M["red_oxide"], parent=root, bev=0.002)
            # Diagonal steel lacing / batten bars bridging the twin channels
            for li in range(10):
                lz = 0.45 + li * 0.42
                rot_lace = math.radians(35 if li % 2 == 0 else -35)
                std.rbox(f"{prefix}_lacing_{side}_{li}", (0.340, 0.012, 0.050), (col_x, fy, lz), mat=M["red_oxide"], parent=root, bev=0.001, rot=(0, rot_lace, 0))

        # 2. Parallel-Chord Pratt Roof Truss (Z = 4.80 m to 6.30 m)
        # Bottom chord (horizontal tie beam spanning X = -3.00 to +3.00 at Z = 4.80 m)
        std.rbox(f"{prefix}_bottom_chord", (6.00, 0.12, 0.100), (0, fy, 4.80), mat=M["red_oxide"], parent=root, bev=0.002)

        # Top chords (sloping up to ridge at Z = 6.30 m, angle ~26.5°)
        ang_t = math.atan2(1.50, 3.00)
        std.rbox(f"{prefix}_top_chord_l", (3.38, 0.12, 0.100), (-1.50, fy, 5.55), mat=M["red_oxide"], parent=root, bev=0.002, rot=(0, -ang_t, 0))
        std.rbox(f"{prefix}_top_chord_r", (3.38, 0.12, 0.100), (1.50, fy, 5.55), mat=M["red_oxide"], parent=root, bev=0.002, rot=(0, ang_t, 0))

        # Truss Web Members (Vertical struts + diagonal tension bars creating Pratt truss bays)
        # Vertical struts at X = -2.0, -1.0, 0.0 (ridge post), +1.0, +2.0
        for vi, vx in enumerate((-2.00, -1.00, 0.00, 1.00, 2.00)):
            # Height of truss at vx
            vh = 1.50 * (1.0 - abs(vx) / 3.0)
            v_mid_z = 4.80 + vh / 2.0
            std.rbox(f"{prefix}_strut_vert_{vi}", (0.070, 0.070, vh), (vx, fy, v_mid_z), mat=M["red_oxide"], parent=root, bev=0.002)
            # Gusset plates at bottom and top joints
            std.rbox(f"{prefix}_gusset_btm_{vi}", (0.18, 0.015, 0.18), (vx, fy, 4.80), mat=M["red_oxide"], parent=root, bev=0.002)

        # Diagonal tension web bars
        for di, (x1, z1, x2, z2) in enumerate((
            (-3.0, 4.80, -2.0, 5.30),
            (-2.0, 4.80, -1.0, 5.80),
            (3.0, 4.80, 2.0, 5.30),
            (2.0, 4.80, 1.0, 5.80),
        )):
            dx = x2 - x1
            dz = z2 - z1
            len_d = math.hypot(dx, dz)
            mid_x = (x1 + x2) / 2.0
            mid_z = (z1 + z2) / 2.0
            rot_d = -math.atan2(dz, dx)
            std.rbox(f"{prefix}_diag_{di}", (len_d, 0.050, 0.050), (mid_x, fy, mid_z), mat=M["red_oxide"], parent=root, bev=0.002, rot=(0, rot_d, 0))

    # 3. Longitudinal Truss Tie Beams (at bottom chord level Z = 4.80 m and ridge Z = 6.30 m)
    for bx in (-3.00, 0.00, 3.00):
        bz = 6.30 if bx == 0.0 else 4.80
        std.rbox(f"long_truss_tie_{bx}", (0.100, 6.00, 0.100), (bx, 0, bz), mat=M["red_oxide"], parent=root, bev=0.002)

    # 4. Roof Horizontal X-Bracing Rods with Chrome Turnbuckles (in roof plane between Y = -3.0 and +3.0)
    # Crossed diagonal tension rods
    cyl_axis("roof_bracing_rod_1", 0.010, 6.70, (-1.50, 0, 5.55), M["galv_purlin"], root, rot=(math.radians(45), -ang_t, 0), verts=12)
    cyl_axis("roof_bracing_rod_2", 0.010, 6.70, (-1.50, 0, 5.55), M["galv_purlin"], root, rot=(math.radians(-45), -ang_t, 0), verts=12)
    # Center turnbuckles
    cyl_axis("turnbuckle_body_1", 0.024, 0.180, (-1.50, 0, 5.55), M["chrome_turnbuckle"], root, axis="Z", verts=16, bev=0.002)

    # 5. Roof Purlins & Corrugated Metal Roof Sheeting
    for pi in range(5):
        frac = (pi + 0.5) / 5.0
        px_l = -2.75 + frac * 2.60
        pz_l = 4.88 + frac * 1.35
        std.rbox(f"truss_purlin_l_{pi}", (0.070, 6.00, 0.140), (px_l, 0, pz_l), mat=M["galv_purlin"], parent=root, bev=0.002, rot=(0, -ang_t, 0))
        px_r = 2.75 - frac * 2.60
        pz_r = 4.88 + frac * 1.35
        std.rbox(f"truss_purlin_r_{pi}", (0.070, 6.00, 0.140), (px_r, 0, pz_r), mat=M["galv_purlin"], parent=root, bev=0.002, rot=(0, ang_t, 0))

    # Sinusoidal corrugated metal roof panels (oxidized industrial red / grey)
    std.rbox("corrugated_roof_l", (3.40, 6.00, 0.035), (-1.50, 0, 5.62), mat=M["corrugated_grey"], parent=root, bev=0.002, rot=(0, -ang_t, 0))
    std.rbox("corrugated_roof_r", (3.40, 6.00, 0.035), (1.50, 0, 5.62), mat=M["corrugated_grey"], parent=root, bev=0.002, rot=(0, ang_t, 0))

    # Corrugated side wall sheeting (partial exposure)
    std.rbox("corrugated_wall_l", (0.030, 3.20, 4.70), (-3.05, -1.40, 2.35), mat=M["corrugated_grey"], parent=root, bev=0.002)

    # Half-round galvanized eave gutter
    std.rbox("truss_eave_gutter", (0.16, 6.02, 0.140), (-3.12, 0, 4.80), mat=M["galv_box"], parent=root, bev=0.004)
    cyl_axis("truss_downpipe", 0.040, 4.700, (-3.15, 2.70, 2.38), M["galv_box"], root, verts=16)

    return root

# ---------------------------------------------------------------- Variant 3: sawtooth_northlight_bay
def build_sawtooth_northlight_bay(x_offset, M):
    root = std.root("shed_bay__sawtooth_northlight_bay", loc=(x_offset, 0, 0))

    # Real dimensions: Span = 6.00 m, Bay Depth = 6.00 m. Eave = 4.50 m, Sawtooth Peak = 6.20 m.
    # Asymmetric Sawtooth Roof: Steep North-facing glazed window wall (60°-75°) + Long 30° South-facing roof.
    # Tubular Circular Hollow Section (CHS) pipe columns.

    for fy in (-3.00, 3.00):
        prefix = f"saw_{'f' if fy < 0 else 'r'}"

        # 1. Circular Hollow Section (CHS Ø219 mm) Tubular Steel Columns (at X = -3.00 and X = +3.00)
        for side, col_x in (("left", -3.00), ("right", 3.00)):
            # Circular baseplate with 4 anchor bolts
            cyl_axis(f"{prefix}_baseplate_{side}", 0.240, 0.030, (col_x, fy, 0.015), M["steel_dark"], root, verts=24, bev=0.003)
            # Tubular column pipe (Ø219 mm x 4.50 m tall to Z = 4.50 m)
            cyl_axis(f"{prefix}_chs_column_{side}", 0.110, 4.450, (col_x, fy, 2.250), M["steel_dark"], root, verts=28, bev=0.003)
            # Welded top column cap plate
            std.rbox(f"{prefix}_top_cap_{side}", (0.35, 0.35, 0.025), (col_x, fy, 4.485), mat=M["steel_dark"], parent=root, bev=0.002)
            # Diagonal knee-brace tubular struts
            brace_dx = 0.55 if side == "left" else -0.55
            rot_b = math.radians(45 if side == "left" else -45)
            cyl_axis(f"{prefix}_knee_brace_{side}", 0.040, 0.850, (col_x + brace_dx, fy, 4.15), M["steel_dark"], root, rot=(0, rot_b, 0), verts=16)

        # 2. Main Horizontal Valley Girder (spanning X = -3.00 to +3.00 at Z = 4.50 m)
        std.rbox(f"{prefix}_valley_girder", (6.00, 0.20, 0.350), (0, fy, 4.675), mat=M["steel_dark"], parent=root, bev=0.004)

        # 3. Sawtooth Rafter Frame:
        # A) Steep North-facing clerestory frame (slopes from Z = 4.85 to 6.20 m at X = -0.50, facing North)
        std.rbox(f"{prefix}_clerestory_mullion_main", (0.12, 0.12, 1.65), (-0.50, fy, 5.50), mat=M["steel_dark"], parent=root, bev=0.002, rot=(0, math.radians(-15), 0))
        # B) Long South-facing rafter slope (from X = -3.00, Z = 4.85 to X = -0.50, Z = 6.20 m)
        ang_south = math.atan2(1.35, 2.50)
        std.rbox(f"{prefix}_saw_rafter_south", (2.85, 0.14, 0.220), (-1.75, fy, 5.52), mat=M["steel_dark"], parent=root, bev=0.003, rot=(0, -ang_south, 0))
        # C) Second sawtooth bay rafter (from X = -0.50, Z = 4.85 to X = 2.00, Z = 6.20 m)
        std.rbox(f"{prefix}_saw_rafter_2", (2.85, 0.14, 0.220), (0.75, fy, 5.52), mat=M["steel_dark"], parent=root, bev=0.003, rot=(0, -ang_south, 0))

    # 4. North-Facing Clerestory Glazing (Continuous vertical/steep industrial window wall spanning bay)
    for wi, wx in enumerate((-0.50, 2.00)):
        # Window mullions (vertical dividing bars spaced every 1.0 m)
        for mi in range(6):
            my = -2.50 + mi * 1.00
            std.rbox(f"clerestory_mullion_{wi}_{mi}", (0.050, 0.050, 1.45), (wx, my, 5.45), mat=M["steel_dark"], parent=root, bev=0.002, rot=(0, math.radians(-15), 0))
        # Wired industrial safety glass panels
        std.rbox(f"clerestory_glass_{wi}", (0.015, 5.95, 1.40), (wx, 0, 5.45), mat=M["wired_glass"], parent=root, bev=0.002, rot=(0, math.radians(-15), 0))

    # 5. Sloped Insulated Roof Decks
    std.rbox("saw_roof_deck_1", (2.85, 6.00, 0.050), (-1.75, 0, 5.65), mat=M["sandwich_panel"], parent=root, bev=0.002, rot=(0, -ang_south, 0))
    std.rbox("saw_roof_deck_2", (2.85, 6.00, 0.050), (0.75, 0, 5.65), mat=M["sandwich_panel"], parent=root, bev=0.002, rot=(0, -ang_south, 0))

    # 6. Deep Galvanized Valley Box Gutters (at X = -0.50 and X = 2.00)
    for gi, gx in enumerate((-0.50, 2.00)):
        # Deep rectangular valley gutter (400 x 300 mm)
        std.rbox(f"valley_gutter_box_{gi}", (0.35, 6.00, 0.240), (gx - 0.12, 0, 4.70), mat=M["galv_box"], parent=root, bev=0.003)
        # Rainwater hopper collector box at front end
        std.rbox(f"rain_hopper_{gi}", (0.38, 0.45, 0.350), (gx - 0.12, -3.00, 4.60), mat=M["galv_box"], parent=root, bev=0.004)
        # Vertical downpipe draining to ground
        cyl_axis(f"saw_downpipe_{gi}", 0.055, 4.400, (gx - 0.12, -3.00, 2.20), M["galv_box"], root, verts=18, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building shed_bay (3 variants)...")
    r_peb       = build_peb_tapered_portal(0.0, M)
    r_truss     = build_heavy_truss_lattice_girder(7.5, M)
    r_sawtooth  = build_sawtooth_northlight_bay(15.0, M)
    roots = [r_peb, r_truss, r_sawtooth]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total shed_bay tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("shed_bay", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.40)
    elapsed = time.time() - t0
    print(f"FINISHED shed_bay: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
