"""ladder_railing: Rooftop & plantroom access cat ladder and perimeter safety guard railing (Asset #28).
Conventions (README.md):
- Origin: (0, 0, 0) at floor / roof deck level centre. Front faces -Y.
- Metres, Z up, real-world scale (±5 mm).
- 3 Variants (OSHA 1910.28 / 1910.29, BS 4211, IS 3696):
    1. caged_ladder: Galvanized steel vertical cat ladder (450 mm width, 300 mm rung pitch),
       safety cage starting at 2.2 m above floor with 5 hoops and vertical strap bars,
       flared top walk-through stanchions (600 mm egress width, 1.1 m above roof), and self-closing
       spring safety gate with swing stop.
    2. perimeter_railing: Modular two-rail galvanized steel guard railing (1.1 m high, 2.4 m modular bay),
       Ø48.3 mm top handrail, Ø33.7 mm mid-rail, 150 mm continuous toe-board / kickplate,
       base fixing flanges with gussets and chemical anchor studs, and Kee Klamp style slip-on fittings.
    3. plant_deck_combo: Integrated equipment access platform (1200 x 1200 mm deck at 900 mm elevation)
       with heavy-duty serrated safety grating, 4-column SHS support frame, wrap-around perimeter railing
       with kickplate, and short 4-rung access ladder with walk-through handrails.

Roots:
- STD_ladder_railing__caged_ladder
- STD_ladder_railing__perimeter_railing
- STD_ladder_railing__plant_deck_combo

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python /Users/devwaghela/JIVO\ DESK/Claude-code-Cloud/assets/standard/ladder_railing/build.py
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

def create_hoop_arc(name, r_outer, width_rad, height_z, loc, mat, parent=None, th=0.006, segs=28):
    """Creates a curved flat-bar hoop arc for the safety cage (spanning ~240° around climber)."""
    bm = bmesh.new()
    # Hoop arc from -30° to 210° (240° coverage)
    ang_start = math.radians(-30)
    ang_end = math.radians(210)
    r_in = r_outer - th

    verts_bottom = []
    verts_top = []

    for i in range(segs + 1):
        t = i / float(segs)
        ang = ang_start + t * (ang_end - ang_start)
        cos_a = math.cos(ang)
        sin_a = math.sin(ang)
        # Inner and outer curve at bottom (z = -height_z/2)
        v_out_b = bm.verts.new((r_outer * cos_a, -r_outer * sin_a, -height_z / 2.0))
        v_in_b  = bm.verts.new((r_in    * cos_a, -r_in    * sin_a, -height_z / 2.0))
        # Inner and outer curve at top (z = +height_z/2)
        v_out_t = bm.verts.new((r_outer * cos_a, -r_outer * sin_a,  height_z / 2.0))
        v_in_t  = bm.verts.new((r_in    * cos_a, -r_in    * sin_a,  height_z / 2.0))

        if i > 0:
            # Connectquads
            v_prev_out_b = verts_bottom[2 * (i - 1)]
            v_prev_in_b  = verts_bottom[2 * (i - 1) + 1]
            v_prev_out_t = verts_top[2 * (i - 1)]
            v_prev_in_t  = verts_top[2 * (i - 1) + 1]

            # Bottom face
            bm.faces.new([v_prev_out_b, v_out_b, v_in_b, v_prev_in_b])
            # Top face
            bm.faces.new([v_prev_out_t, v_prev_in_t, v_in_t, v_out_t])
            # Outer face
            bm.faces.new([v_prev_out_b, v_prev_out_t, v_out_t, v_out_b])
            # Inner face
            bm.faces.new([v_prev_in_b, v_in_b, v_in_t, v_prev_in_t])

        verts_bottom.extend([v_out_b, v_in_b])
        verts_top.extend([v_out_t, v_in_t])

    # End cap faces
    bm.faces.new([verts_bottom[0], verts_top[0], verts_top[1], verts_bottom[1]])
    bm.faces.new([verts_bottom[-2], verts_bottom[-1], verts_top[-1], verts_top[-2]])

    bm.normal_update()
    ob = std._mesh_obj(name, bm, mat, parent)
    ob.location = loc
    std.bevel(ob, width=0.0015, segments=2)
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    m_galvanized   = std.M("galvanized")
    m_steel_dark   = std._principled("steel_structural_dark", S("#424548"), rough=0.45, metal=0.9, noise=0.08)
    m_stainless    = std.M("stainless")
    m_safety_yellow= std._principled("safety_gate_yellow", S("#F2B800"), rough=0.35, noise=0.03)
    m_rubber_black = std._principled("rubber_bumper_black", S("#141517"), rough=0.75, noise=0.04)
    m_grating      = std._principled("grip_strut_galv", S("#9FA3A6"), rough=0.38, metal=0.95, noise=0.15, bump=0.08)
    m_concrete_pad = std._principled("deck_slab_concrete", S("#8A8C89"), rough=0.82, noise=0.14)

    return dict(
        galvanized=m_galvanized,
        steel_dark=m_steel_dark,
        stainless=m_stainless,
        safety_yellow=m_safety_yellow,
        rubber_black=m_rubber_black,
        grating=m_grating,
        concrete_pad=m_concrete_pad,
    )

# ---------------------------------------------------------------- Variant 1: OSHA Caged Cat Ladder with Walk-through & Gate
def build_caged_ladder(x_offset, M):
    root = std.root("ladder_railing__caged_ladder", loc=(x_offset, 0, 0))

    ladder_w = 0.450  # 450 mm inside clear width between stringers
    stringer_th = 0.010  # 10 mm thick flat bar
    stringer_d  = 0.065  # 65 mm deep flat bar
    roof_z = 3.000       # landing deck level at 3.0 m
    total_z = 4.100      # walkthrough handrails rise 1.1 m above landing to 4.1 m

    # 1. Vertical Ladder Stringers (Z = 0.0 to 3.0 m)
    # Left & Right stringers
    for side, sx in (("left", -ladder_w / 2.0 - stringer_th / 2.0),
                     ("right", ladder_w / 2.0 + stringer_th / 2.0)):
        # Main vertical stringer
        std.rbox(f"stringer_{side}", (stringer_th, stringer_d, roof_z),
                 (sx, 0.000, roof_z / 2.0), mat=M["galvanized"], parent=root, bev=0.002)

        # Base anchor foot brackets onto floor (Z = 0)
        std.rbox(f"foot_bracket_{side}", (0.060, 0.120, 0.008),
                 (sx, 0.000, 0.004), mat=M["galvanized"], parent=root, bev=0.002)
        cyl_axis(f"foot_bolt_{side}", 0.008, 0.014, (sx, 0.040, 0.008), M["stainless"], root, axis="Z", verts=6)

    # 2. Serrated Slip-Resistant Round Rungs (Ø25 mm at 300 mm pitch)
    # 10 rungs from Z = 0.300 m to Z = 3.000 m
    n_rungs = 10
    for ri in range(n_rungs):
        rz = 0.300 + ri * 0.300
        # Round rung bar spanning between stringers
        cyl_axis(f"rung_bar_{ri}", 0.0125, ladder_w + stringer_th, (0.000, 0.000, rz),
                 M["galvanized"], root, axis="X", verts=24, bev=0.0015)
        # End weld washers
        for wx in (-ladder_w / 2.0 - 0.005, ladder_w / 2.0 + 0.005):
            cyl_axis(f"rung_weld_{ri}_{wx:.2f}", 0.016, 0.004, (wx, 0.000, rz),
                     M["galvanized"], root, axis="X", verts=16)

    # 3. Wall Standoff Brackets (anchoring to structural wall at Y = +0.200 m)
    # 4 bracket pairs at Z = 0.600, 1.400, 2.200, 3.000 m
    for bi, bz in enumerate((0.600, 1.400, 2.200, 3.000)):
        for side, sx in (("left", -ladder_w / 2.0 - stringer_th / 2.0),
                         ("right", ladder_w / 2.0 + stringer_th / 2.0)):
            # Standoff angle bar (200 mm long projecting into +Y)
            std.rbox(f"standoff_arm_{bi}_{side}", (stringer_th, 0.200, 0.050),
                     (sx, 0.100, bz), mat=M["galvanized"], parent=root, bev=0.002)
            # Wall mounting flange plate (120 x 120 x 8 mm)
            std.rbox(f"wall_flange_{bi}_{side}", (0.120, 0.008, 0.120),
                     (sx, 0.200, bz), mat=M["galvanized"], parent=root, bev=0.002)
            # Wall anchor bolts
            cyl_axis(f"wall_anchor_top_{bi}_{side}", 0.007, 0.012, (sx, 0.194, bz + 0.040), M["stainless"], root, axis="Y", verts=6)
            cyl_axis(f"wall_anchor_bot_{bi}_{side}", 0.007, 0.012, (sx, 0.194, bz - 0.040), M["stainless"], root, axis="Y", verts=6)

    # 4. OSHA / BS 4211 Safety Cage
    # Starts at Z = 2.200 m above floor.
    # Hoops are semi-circular, radius 0.325 m (Ø650 mm clear inside), formed from 50 x 6 mm flat bar.
    # 5 hoops at Z = 2.200, 2.650, 3.100, 3.550, 4.000 m
    r_cage = 0.325
    cage_hoops_z = (2.200, 2.650, 3.100, 3.550, 4.000)

    # Bottom bell-mouth flared entry hoop at Z = 2.200 m (flared out to r = 0.380 m)
    create_hoop_arc("cage_hoop_flared_entry", 0.380, width_rad=0.050, height_z=0.050,
                    loc=(0.000, -0.040, 2.200), mat=M["galvanized"], parent=root, th=0.006)

    # Standard cage hoops at subsequent elevations
    for hi, hz in enumerate(cage_hoops_z[1:]):
        create_hoop_arc(f"cage_hoop_{hi}", r_cage, width_rad=0.050, height_z=0.050,
                        loc=(0.000, 0.000, hz), mat=M["galvanized"], parent=root, th=0.006)

    # 5 Vertical Flat-Bar Cage Straps (30 x 5 mm) connecting the hoops from Z = 2.2 to 4.0 m
    # Spaced around the arc at -30°, +30°, +90°, +150°, +210°
    strap_angles = (-30, 30, 90, 150, 210)
    h_cage_straps = 1.850
    z_cage_straps_ctr = (2.200 + 4.050) / 2.0
    for si, s_deg in enumerate(strap_angles):
        s_rad = math.radians(s_deg)
        sx = r_cage * math.cos(s_rad)
        sy = -r_cage * math.sin(s_rad)
        std.rbox(f"cage_strap_{si}", (0.030, 0.006, h_cage_straps),
                 (sx, sy, z_cage_straps_ctr), mat=M["galvanized"], parent=root, bev=0.001)

    # 5. Flared Top Walk-Through Stanchions (Z = 3.000 m to 4.100 m)
    # Ladder stringers widen from 450 mm to 600 mm width (X = ±0.300 m)
    walk_w = 0.600
    for side, sx in (("left", -walk_w / 2.0), ("right", walk_w / 2.0)):
        # Vertical upright handrail column
        std.rbox(f"walkthrough_post_{side}", (stringer_th, stringer_d, 1.100),
                 (sx, 0.000, roof_z + 0.550), mat=M["galvanized"], parent=root, bev=0.002)
        # Rounded top grab curve bending forward (-Y) by 300 mm
        std.rbox(f"walkthrough_top_arm_{side}", (stringer_th, 0.300, stringer_d),
                 (sx, -0.150, total_z - stringer_d / 2.0), mat=M["galvanized"], parent=root, bev=0.002)
        # Downward return post anchored to roof deck
        std.rbox(f"walkthrough_return_post_{side}", (stringer_th, stringer_d, 1.100),
                 (sx, -0.300, roof_z + 0.550), mat=M["galvanized"], parent=root, bev=0.002)
        # Roof landing base flange
        std.rbox(f"roof_flange_{side}", (0.120, 0.120, 0.010),
                 (sx, -0.300, roof_z + 0.005), mat=M["galvanized"], parent=root, bev=0.002)
        cyl_axis(f"roof_anchor_{side}", 0.008, 0.014, (sx, -0.300, roof_z + 0.016), M["stainless"], root, axis="Z", verts=6)

    # Diagonal flare transitional bar from 450 mm to 600 mm at Z = 3.000 m
    for side, (x1, x2) in (("left", (-ladder_w / 2.0, -walk_w / 2.0)),
                           ("right", (ladder_w / 2.0, walk_w / 2.0))):
        std.rbox(f"flare_trans_bar_{side}", (abs(x2 - x1) + 0.020, stringer_d, stringer_th),
                 ((x1 + x2) / 2.0, 0.000, roof_z), mat=M["galvanized"], parent=root, bev=0.002)

    # 6. Self-Closing Safety Gate (OSHA 1910.28 compliant)
    # Installed at walkthrough egress (Z = roof_z + 0.550 m, spanning between ±0.280 m)
    # Heavy spring hinge on left post, gate swinging into landing
    gate_w = walk_w - 0.060
    z_gate = roof_z + 0.550
    # Spring hinge barrel
    cyl_axis("gate_spring_hinge", 0.020, 0.160, (-walk_w / 2.0 + 0.025, -0.300, z_gate),
             M["galvanized"], root, axis="Z", verts=20, bev=0.002)
    # Safety gate top & bottom tubular rails in safety yellow
    cyl_axis("gate_top_tube", 0.016, gate_w, (0.000, -0.300, z_gate + 0.200),
             M["safety_yellow"], root, axis="X", verts=20, bev=0.0015)
    cyl_axis("gate_bot_tube", 0.016, gate_w, (0.000, -0.300, z_gate - 0.200),
             M["safety_yellow"], root, axis="X", verts=20, bev=0.0015)
    # Vertical vertical tie struts
    cyl_axis("gate_vertical_tie", 0.014, 0.400, (0.000, -0.300, z_gate),
             M["safety_yellow"], root, axis="Z", verts=16, bev=0.0015)
    # Gate swing stop striker plate and rubber bumper on right post
    std.rbox("gate_strike_plate", (0.030, 0.040, 0.080), (walk_w / 2.0 - 0.025, -0.300, z_gate),
             mat=M["galvanized"], parent=root, bev=0.002)
    std.rbox("gate_rubber_bumper", (0.020, 0.025, 0.040), (walk_w / 2.0 - 0.040, -0.300, z_gate),
             mat=M["rubber_black"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: Modular Perimeter Guard Railing
def build_perimeter_railing(x_offset, M):
    root = std.root("ladder_railing__perimeter_railing", loc=(x_offset, 0, 0))

    L = 2.400  # 2.4 m modular run
    H = 1.100  # 1.1 m high guard railing (OSHA / NBC compliant)
    r_post = 0.024  # Ø48.3 mm (1.5" NB schedule 40 pipe)
    r_mid  = 0.017  # Ø33.7 mm (1" NB pipe)
    n_posts = 3
    post_pitch = 1.200  # posts at X = -1.200, 0.000, +1.200 m

    # 1. Concrete Roof Deck Base Slab (context under railing)
    std.rbox("roof_slab_strip", (L + 0.300, 0.500, 0.100), (0.000, 0.000, -0.050),
             mat=M["concrete_pad"], parent=root, bev=0.003)

    # 2. Vertical Stanchion Posts (3 uprights)
    for pi in range(n_posts):
        px = -1.200 + pi * post_pitch
        # Upright pipe column from Z = 0 to 1.100 m
        cyl_axis(f"perim_post_{pi}", r_post, H - r_post, (px, 0.000, (H - r_post) / 2.0),
                 M["galvanized"], root, axis="Z", verts=24, bev=0.002)

        # Welded Base Fixing Flange Plate (150 x 150 x 10 mm)
        std.rbox(f"perim_base_plate_{pi}", (0.150, 0.150, 0.010), (px, 0.000, 0.005),
                 mat=M["galvanized"], parent=root, bev=0.002)

        # Triangular Gusset Stiffeners (45° gussets welded to post and plate)
        for gx in (-0.040, 0.040):
            std.rbox(f"gusset_x_{pi}_{gx}", (0.006, 0.060, 0.050), (px + gx, 0.000, 0.035),
                     mat=M["galvanized"], parent=root, bev=0.001)

        # 4x M12 Stainless Chemical Anchor Studs with Hex Nuts
        for ax, ay in ((-0.050, -0.050), (-0.050, 0.050), (0.050, -0.050), (0.050, 0.050)):
            cyl_axis(f"anchor_nut_{pi}_{ax}_{ay}", 0.010, 0.012, (px + ax, ay, 0.016),
                     M["stainless"], root, axis="Z", verts=6)
            cyl_axis(f"anchor_stud_{pi}_{ax}_{ay}", 0.006, 0.010, (px + ax, ay, 0.026),
                     M["stainless"], root, axis="Z", verts=12)

        # Kee Klamp style modular slip-on Tee Fitting at Mid-Rail (Z = 0.550 m)
        cyl_axis(f"kee_tee_sleeve_{pi}", r_post + 0.008, 0.075, (px, 0.000, 0.550),
                 M["galvanized"], root, axis="Z", verts=20, bev=0.002)
        cyl_axis(f"kee_tee_barrel_{pi}", r_mid + 0.006, 0.080, (px, 0.000, 0.550),
                 M["galvanized"], root, axis="X", verts=20, bev=0.002)

        # Top Rail Elbow / Cross Connector
        cyl_axis(f"kee_top_sleeve_{pi}", r_post + 0.008, 0.060, (px, 0.000, H - 0.020),
                 M["galvanized"], root, axis="Z", verts=20, bev=0.002)

    # 3. Continuous Top Handrail (Ø48.3 mm pipe at Z = 1.100 m)
    cyl_axis("perim_top_handrail", r_post, L, (0.000, 0.000, H), M["galvanized"], root, axis="X", verts=24, bev=0.002)
    # End caps
    for ex in (-L / 2.0, L / 2.0):
        cyl_axis(f"top_rail_cap_{ex}", r_post + 0.002, 0.008, (ex, 0.000, H), M["galvanized"], root, axis="X", verts=24)

    # 4. Continuous Mid-Rail (Ø33.7 mm pipe at Z = 0.550 m)
    cyl_axis("perim_mid_rail", r_mid, L, (0.000, 0.000, 0.550), M["galvanized"], root, axis="X", verts=20, bev=0.002)

    # 5. Continuous 150 mm Toe-Board / Kickplate (OSHA compliant, prevents tool falls)
    # 150 mm high x 3 mm thick sheet steel from Z = 0.010 m to 0.160 m
    # Positioned slightly offset to Y = -0.025 m (inner edge)
    std.rbox("kickplate_sheet", (L, 0.004, 0.150), (0.000, -0.025, 0.085),
             mat=M["galvanized"], parent=root, bev=0.001)

    # Kickplate clamp brackets attaching to each upright post
    for pi in range(n_posts):
        px = -1.200 + pi * post_pitch
        std.rbox(f"kickplate_clamp_{pi}", (0.040, 0.040, 0.080), (px, -0.015, 0.085),
                 mat=M["galvanized"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 3: Integrated Plant Deck & Access Ladder
def build_plant_deck_combo(x_offset, M):
    root = std.root("ladder_railing__plant_deck_combo", loc=(x_offset, 0, 0))

    deck_w = 1.200  # 1200 x 1200 mm square landing platform
    deck_d = 1.200
    deck_z = 0.900  # platform elevated at 900 mm
    rail_h = 1.100  # 1100 mm railing on deck = 2.000 m total elevation

    # 1. Structural Columns (4x SHS 60x60x4 mm square steel tubes)
    col_size = 0.060
    col_x = deck_w / 2.0 - col_size / 2.0
    col_y = deck_d / 2.0 - col_size / 2.0

    for cx in (-col_x, col_x):
        for cy in (-col_y, col_y):
            # Square tubular leg
            std.rbox(f"deck_column_{cx:.2f}_{cy:.2f}", (col_size, col_size, deck_z - 0.050),
                     (cx, cy, (deck_z - 0.050) / 2.0), mat=M["steel_dark"], parent=root, bev=0.002)
            # Base plate (140x140x8 mm)
            std.rbox(f"deck_col_base_{cx:.2f}_{cy:.2f}", (0.140, 0.140, 0.008),
                     (cx, cy, 0.004), mat=M["galvanized"], parent=root, bev=0.002)
            # Anchor bolt
            cyl_axis(f"deck_anchor_{cx:.2f}_{cy:.2f}", 0.008, 0.014, (cx, cy, 0.012),
                     M["stainless"], root, axis="Z", verts=6)

    # 2. Structural Perimeter Frame (PFC 100x50 mm Channel)
    frame_th = 0.050
    frame_h  = 0.100
    z_frame  = deck_z - frame_h / 2.0
    # Front, Back, Left, Right channel beams
    std.rbox("deck_beam_left",  (frame_th, deck_d, frame_h), (-deck_w / 2.0 + frame_th / 2.0, 0.000, z_frame),
             mat=M["steel_dark"], parent=root, bev=0.002)
    std.rbox("deck_beam_right", (frame_th, deck_d, frame_h), ( deck_w / 2.0 - frame_th / 2.0, 0.000, z_frame),
             mat=M["steel_dark"], parent=root, bev=0.002)
    std.rbox("deck_beam_back",  (deck_w, frame_th, frame_h), (0.000,  deck_d / 2.0 - frame_th / 2.0, z_frame),
             mat=M["steel_dark"], parent=root, bev=0.002)
    std.rbox("deck_beam_front", (deck_w, frame_th, frame_h), (0.000, -deck_d / 2.0 + frame_th / 2.0, z_frame),
             mat=M["steel_dark"], parent=root, bev=0.002)

    # 3. Heavy-Duty Serrated Safety Grating Deck (30 mm thick Grip-Strut tread)
    std.rbox("deck_grating_panel", (deck_w - 0.040, deck_d - 0.040, 0.030),
             (0.000, 0.000, deck_z - 0.015), mat=M["grating"], parent=root, bev=0.002)
    # Grating bearer cross ribs
    for ri in range(5):
        rx = -0.400 + ri * 0.200
        std.rbox(f"grating_rib_{ri}", (0.008, deck_d - 0.060, 0.025),
                 (rx, 0.000, deck_z - 0.025), mat=M["galvanized"], parent=root)

    # 4. Wrap-Around Perimeter Guard Railing (1.1 m high on Left, Back, and Right sides)
    r_post = 0.022
    r_mid  = 0.016
    z_top_rail = deck_z + rail_h
    z_mid_rail = deck_z + rail_h / 2.0

    # 4 Corner Upright Posts rising from deck to 1.1 m height
    for px, py in ((-col_x, -col_y), (-col_x, col_y), (col_x, col_y), (col_x, -col_y)):
        cyl_axis(f"deck_rail_post_{px:.2f}_{py:.2f}", r_post, rail_h,
                 (px, py, deck_z + rail_h / 2.0), M["galvanized"], root, axis="Z", verts=20, bev=0.002)

    # Top Rails: Left, Back, Right (Front is open for cat ladder egress)
    cyl_axis("deck_top_left",  r_post, deck_d, (-col_x, 0.000, z_top_rail), M["galvanized"], root, axis="Y", verts=20, bev=0.002)
    cyl_axis("deck_top_right", r_post, deck_d, ( col_x, 0.000, z_top_rail), M["galvanized"], root, axis="Y", verts=20, bev=0.002)
    cyl_axis("deck_top_back",  r_post, deck_w, (0.000,  col_y, z_top_rail), M["galvanized"], root, axis="X", verts=20, bev=0.002)

    # Mid Rails: Left, Back, Right
    cyl_axis("deck_mid_left",  r_mid, deck_d, (-col_x, 0.000, z_mid_rail), M["galvanized"], root, axis="Y", verts=16, bev=0.002)
    cyl_axis("deck_mid_right", r_mid, deck_d, ( col_x, 0.000, z_mid_rail), M["galvanized"], root, axis="Y", verts=16, bev=0.002)
    cyl_axis("deck_mid_back",  r_mid, deck_w, (0.000,  col_y, z_mid_rail), M["galvanized"], root, axis="X", verts=16, bev=0.002)

    # 150 mm Toe-Board / Kickplates along Left, Back, and Right edges
    std.rbox("deck_kick_left",  (0.004, deck_d, 0.150), (-deck_w / 2.0 + 0.015, 0.000, deck_z + 0.075),
             mat=M["galvanized"], parent=root, bev=0.001)
    std.rbox("deck_kick_right", (0.004, deck_d, 0.150), ( deck_w / 2.0 - 0.015, 0.000, deck_z + 0.075),
             mat=M["galvanized"], parent=root, bev=0.001)
    std.rbox("deck_kick_back",  (deck_w, 0.004, 0.150), (0.000, deck_d / 2.0 - 0.015, deck_z + 0.075),
             mat=M["galvanized"], parent=root, bev=0.001)

    # 5. Short 4-Rung Access Ladder on Open Front Face (Y = -deck_d / 2.0)
    # Ladder 450 mm wide, rises from Z = 0 to 0.900 m, with handrails extending 1.0 m above deck
    lad_w = 0.450
    y_lad = -deck_d / 2.0 - 0.060
    for side, lx in (("left", -lad_w / 2.0), ("right", lad_w / 2.0)):
        # Main stringer from Z = 0 to deck_z + 1.000 m (1.900 m total height for safe walk-on grab)
        cyl_axis(f"short_lad_stringer_{side}", 0.018, deck_z + 1.000,
                 (lx, y_lad, (deck_z + 1.000) / 2.0), M["galvanized"], root, axis="Z", verts=20, bev=0.002)
        # Base anchor foot
        std.rbox(f"short_lad_foot_{side}", (0.070, 0.070, 0.008), (lx, y_lad, 0.004),
                 mat=M["galvanized"], parent=root, bev=0.002)
        # Connection standoff bracket to platform frame at deck level
        std.rbox(f"short_lad_bracket_{side}", (0.020, 0.080, 0.050), (lx, y_lad + 0.040, deck_z),
                 mat=M["galvanized"], parent=root, bev=0.002)

    # 4 Rungs at 225 mm vertical pitch (Z = 0.225, 0.450, 0.675, 0.900 m)
    for ri in range(4):
        rz = 0.225 + ri * 0.225
        cyl_axis(f"short_rung_{ri}", 0.012, lad_w, (0.000, y_lad, rz),
                 M["galvanized"], root, axis="X", verts=20, bev=0.0015)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building ladder_railing (3 variants)...")
    # Position variants centered along X: -2.400 m, 0.000 m, +2.400 m
    r_ladder  = build_caged_ladder(     -2.400, M)
    r_perim   = build_perimeter_railing( 0.000, M)
    r_deck    = build_plant_deck_combo(  2.400, M)
    roots = [r_ladder, r_perim, r_deck]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total ladder_railing tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("ladder_railing", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.20)
    elapsed = time.time() - t0
    print(f"FINISHED ladder_railing: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
