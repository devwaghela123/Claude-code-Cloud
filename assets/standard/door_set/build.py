"""door_set: Interior & exterior architectural door + frame (Asset #30).
Conventions (README.md):
- Origin: (0, 0, 0) at finished floor level centre. Front faces -Y (pull side towards -Y).
- Metres, Z up, real-world scale (±5 mm).
- 3 Variants (BS 476, ANSI / BHMA A156, IS 2202, IS 3614):
    1. flush_wood_veneer: Interior luxury flush door (900 x 2100 mm leaf), American walnut
       wood veneer with solid core, hardwood rebate frame with architrave casing (1000 x 2150 mm),
       brushed stainless steel lever handle on round rose, mortise lock plate, and magnetic door stop.
    2. frameless_glass: Commercial frameless 12 mm tempered clear glass storefront door (1000 x 2400 mm),
       top & bottom satin stainless steel patch fittings, concealed hydraulic floor spring door closer
       with flush floor plate, 600 mm vertical tubular pull handle, and corner patch deadlock.
    3. fire_rated_steel: 2-hour fire-rated insulated double-skin galvanized steel door (1000 x 2100 mm leaf),
       mineral wool insulation core, intumescent smoke perimeter seal in pressed steel channel frame,
       full-width panic exit crash push-bar, overhead automatic hydraulic door closer arm, and fire vision panel.

Roots:
- STD_door_set__flush_wood_veneer
- STD_door_set__frameless_glass
- STD_door_set__fire_rated_steel

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python /Users/devwaghela/JIVO\ DESK/Claude-code-Cloud/assets/standard/door_set/build.py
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
    # Timber & Veneers
    m_walnut_veneer   = std._principled("wood_walnut_veneer", S("#3C261A"), rough=0.38, noise=0.08, bump=0.04)
    m_hardwood_frame  = std._principled("wood_hardwood_frame", S("#321E14"), rough=0.42, noise=0.06)

    # Glass
    m_glass_tempered  = std._principled("glass_tempered_clear", (0.96, 0.98, 0.97), rough=0.010, trans=1.0, ior=1.52, noise=0.0)
    m_glass_ceramic   = std._principled("glass_fire_ceramic", (0.92, 0.90, 0.85), rough=0.020, trans=0.92, ior=1.54, noise=0.0)

    # Steel & Metals
    m_steel_fire_grey = std._principled("steel_fire_grey", S("#52565A"), rough=0.48, noise=0.05, bump=0.03)
    m_steel_closer    = std._principled("steel_closer_silver", S("#A8ADB2"), rough=0.30, metal=0.8, noise=0.04)
    m_panic_red       = std._principled("panic_bar_red", S("#BA1B1B"), rough=0.35, noise=0.02)
    m_intumescent     = std._principled("intumescent_seal_graphite", S("#1F2022"), rough=0.85, noise=0.10)
    m_mineral_wool    = std._principled("mineral_wool_core", S("#A89E78"), rough=0.92, noise=0.20, bump=0.15)
    m_rubber_black    = std._principled("rubber_bumper_black", S("#141517"), rough=0.75, noise=0.04)
    m_stainless       = std.M("stainless")
    m_brass           = std.M("brass")

    return dict(
        walnut_veneer=m_walnut_veneer,
        hardwood_frame=m_hardwood_frame,
        glass_tempered=m_glass_tempered,
        glass_ceramic=m_glass_ceramic,
        steel_fire_grey=m_steel_fire_grey,
        steel_closer=m_steel_closer,
        panic_red=m_panic_red,
        intumescent=m_intumescent,
        mineral_wool=m_mineral_wool,
        rubber_black=m_rubber_black,
        stainless=m_stainless,
        brass=m_brass,
    )

# ---------------------------------------------------------------- Variant 1: Luxury Flush Wood Veneer Door (900 x 2100 mm)
def build_flush_wood_veneer(x_offset, M):
    root = std.root("door_set__flush_wood_veneer", loc=(x_offset, 0, 0))

    leaf_w = 0.900   # 900 mm door leaf width
    leaf_h = 2.100   # 2100 mm door leaf height
    leaf_th = 0.044  # 44 mm thick solid core flush leaf
    frame_d = 0.120  # 120 mm frame jamb depth (masonry rebate)
    jamb_w = 0.050   # 50 mm jamb face width
    arch_w = 0.070   # 70 mm architrave casing width
    arch_th = 0.018  # 18 mm architrave thickness

    outer_w = leaf_w + 2 * jamb_w  # 1000 mm outer frame
    outer_h = leaf_h + jamb_w      # 2150 mm outer frame

    # 1. Hardwood Rebate Door Frame (Head, Left Jamb, Right Jamb)
    # Head (Z = leaf_h to outer_h)
    std.rbox("wood_frame_head", (outer_w, frame_d, jamb_w),
             (0, 0, leaf_h + jamb_w / 2.0), mat=M["hardwood_frame"], parent=root, bev=0.002)
    # Left Jamb (Hinge side at X = -outer_w/2 to -leaf_w/2)
    std.rbox("wood_frame_jamb_l", (jamb_w, frame_d, leaf_h),
             (-outer_w / 2.0 + jamb_w / 2.0, 0, leaf_h / 2.0), mat=M["hardwood_frame"], parent=root, bev=0.002)
    # Right Jamb (Strike side at X = leaf_w/2 to outer_w/2)
    std.rbox("wood_frame_jamb_r", (jamb_w, frame_d, leaf_h),
             ( outer_w / 2.0 - jamb_w / 2.0, 0, leaf_h / 2.0), mat=M["hardwood_frame"], parent=root, bev=0.002)

    # 2. Architrave Casing Trim (Front and Back faces)
    for y_face, y_arch in (("front", -frame_d / 2.0 - arch_th / 2.0),
                           ("back",   frame_d / 2.0 + arch_th / 2.0)):
        # Top architrave
        std.rbox(f"arch_head_{y_face}", (outer_w + 2 * arch_w, arch_th, arch_w),
                 (0, y_arch, outer_h + arch_w / 2.0), mat=M["hardwood_frame"], parent=root, bev=0.002)
        # Left architrave
        std.rbox(f"arch_jamb_l_{y_face}", (arch_w, arch_th, outer_h),
                 (-outer_w / 2.0 - arch_w / 2.0, y_arch, outer_h / 2.0), mat=M["hardwood_frame"], parent=root, bev=0.002)
        # Right architrave
        std.rbox(f"arch_jamb_r_{y_face}", (arch_w, arch_th, outer_h),
                 ( outer_w / 2.0 + arch_w / 2.0, y_arch, outer_h / 2.0), mat=M["hardwood_frame"], parent=root, bev=0.002)

    # 3. Solid Core Door Leaf with American Walnut Veneer
    # Positioned slightly ajar / closed flush in rebate (Z = 0.005 to 2.100 m, 5 mm floor clearance)
    z_leaf_ctr = (leaf_h + 0.005) / 2.0
    y_leaf = -frame_d / 2.0 + leaf_th / 2.0 + 0.015  # inside rebate
    std.rbox("door_leaf_walnut", (leaf_w - 0.006, leaf_th, leaf_h - 0.005),
             (0, y_leaf, z_leaf_ctr), mat=M["walnut_veneer"], parent=root, bev=0.002)

    # Hardwood edge lipping (perimeter 6 mm lipping on all edges)
    std.rbox("door_lipping_top", (leaf_w, leaf_th + 0.001, 0.006),
             (0, y_leaf, leaf_h - 0.003), mat=M["hardwood_frame"], parent=root, bev=0.001)

    # 4. Architectural Stainless Steel Lever Handle on Round Rose
    # Handle elevation at Z = 1.050 m on strike side (X = leaf_w/2 - 0.070 m = +0.380 m)
    x_handle = leaf_w / 2.0 - 0.070
    z_handle = 1.050

    # Front & Back Rose Escutcheons (Ø52 x 8 mm round rose)
    for side, y_rose, y_dir in (("front", y_leaf - leaf_th / 2.0 - 0.004, -1),
                                ("back",  y_leaf + leaf_th / 2.0 + 0.004,  1)):
        cyl_axis(f"lever_rose_{side}", 0.026, 0.008, (x_handle, y_rose, z_handle),
                 M["stainless"], root, axis="Y", verts=24, bev=0.001)
        # Lever spindle collar
        cyl_axis(f"lever_collar_{side}", 0.011, 0.024, (x_handle, y_rose + y_dir * 0.012, z_handle),
                 M["stainless"], root, axis="Y", verts=16, bev=0.001)
        # Horizontal lever bar (130 mm long cylinder with rounded tip)
        cyl_axis(f"lever_grip_{side}", 0.009, 0.130, (x_handle - 0.065, y_rose + y_dir * 0.024, z_handle),
                 M["stainless"], root, axis="X", verts=20, bev=0.002)

        # Euro-Profile Key Cylinder Escutcheon (Ø52 mm at Z = 0.970 m)
        cyl_axis(f"key_escutcheon_{side}", 0.026, 0.008, (x_handle, y_rose, z_handle - 0.080),
                 M["stainless"], root, axis="Y", verts=24, bev=0.001)
        # Keyhole slot cutout
        std.rbox(f"keyhole_slot_{side}", (0.006, 0.010, 0.020),
                 (x_handle, y_rose, z_handle - 0.080), mat=M["hardwood_frame"], parent=root)

    # Mortise Lock Forend Strike Plate on Right Jamb
    std.rbox("mortise_forend_plate", (0.003, 0.025, 0.235),
             (leaf_w / 2.0 - 0.002, y_leaf, z_handle - 0.040), mat=M["stainless"], parent=root, bev=0.001)

    # 5. Stainless Steel Ball-Bearing Butt Hinges (3 hinges on Left Jamb)
    # Hinges at Z = 0.250 m, 1.150 m, 1.950 m
    for hi, hz in enumerate((0.250, 1.150, 1.950)):
        # Hinge knuckle barrel (Ø14 x 102 mm)
        cyl_axis(f"hinge_knuckle_{hi}", 0.007, 0.102,
                 (-leaf_w / 2.0 + 0.002, y_leaf - leaf_th / 2.0 + 0.002, hz),
                 M["stainless"], root, axis="Z", verts=20, bev=0.001)
        # Hinge leaf plates
        std.rbox(f"hinge_plate_door_{hi}", (0.030, 0.003, 0.100),
                 (-leaf_w / 2.0 + 0.017, y_leaf, hz), mat=M["stainless"], parent=root, bev=0.001)

    # 6. Architectural Magnetic Door Stop (Floor / Wall mounted)
    # Cylindrical stainless steel stop mounted at floor near strike corner (X = 0.420 m, Y = -0.300 m)
    std.rbox("door_stop_base", (0.045, 0.045, 0.006), (0.420, -0.300, 0.003), mat=M["stainless"], parent=root, bev=0.001)
    cyl_axis("door_stop_pillar", 0.015, 0.045, (0.420, -0.300, 0.025), M["stainless"], root, axis="Z", verts=20, bev=0.002)
    cyl_axis("door_stop_rubber_bumper", 0.012, 0.010, (0.420, -0.285, 0.035), M["rubber_black"], root, axis="Y", verts=16)
    # Magnetic puck receiver on door leaf underside
    cyl_axis("door_mag_puck", 0.014, 0.006, (0.420, y_leaf - leaf_th / 2.0 - 0.003, 0.035),
             M["stainless"], root, axis="Y", verts=16)

    return root

# ---------------------------------------------------------------- Variant 2: Commercial Frameless Tempered Glass Storefront Door
def build_frameless_glass(x_offset, M):
    root = std.root("door_set__frameless_glass", loc=(x_offset, 0, 0))

    leaf_w = 1.000   # 1000 mm glass door width
    leaf_h = 2.400   # 2400 mm full height commercial door
    leaf_th = 0.012  # 12 mm monolithic tempered glass
    z_glass_ctr = leaf_h / 2.0
    x_pivot = -leaf_w / 2.0 + 0.065  # pivot axis 65 mm from hinge edge

    # 1. 12 mm Monolithic Clear Tempered Glass Door Leaf
    std.rbox("glass_door_leaf", (leaf_w - 0.010, leaf_th, leaf_h - 0.020),
             (0, 0, z_glass_ctr), mat=M["glass_tempered"], parent=root, bev=0.0015)

    # 2. Satin Stainless Steel Patch Fittings
    patch_w = 0.162  # 162 mm patch length
    patch_th = 0.032 # 32 mm patch thickness
    patch_h = 0.051  # 51 mm patch height

    # Bottom Patch Fitting (with floor spring pivot socket)
    std.rbox("bottom_patch_fitting", (patch_w, patch_th, patch_h),
             (x_pivot + patch_w / 2.0 - 0.065, 0, 0.010 + patch_h / 2.0),
             mat=M["stainless"], parent=root, bev=0.002)
    # Top Patch Fitting (with top transom pivot bushing)
    std.rbox("top_patch_fitting", (patch_w, patch_th, patch_h),
             (x_pivot + patch_w / 2.0 - 0.065, 0, leaf_h - 0.010 - patch_h / 2.0),
             mat=M["stainless"], parent=root, bev=0.002)

    # Top Pivot Transom Bracket (anchoring to ceiling / structural transom at Z = leaf_h)
    std.rbox("top_transom_bracket", (0.080, 0.080, 0.025), (x_pivot, 0, leaf_h + 0.005),
             mat=M["stainless"], parent=root, bev=0.002)
    cyl_axis("top_pivot_pin", 0.008, 0.025, (x_pivot, 0, leaf_h - 0.005), M["stainless"], root, axis="Z", verts=16)

    # 3. Concealed Hydraulic Floor Spring Door Closer (Dorma BTS80 style)
    # Flush stainless steel cover plate at floor (280 x 110 x 2 mm)
    std.rbox("floor_spring_cover_plate", (0.280, 0.110, 0.003),
             (x_pivot + 0.060, 0, 0.0015), mat=M["stainless"], parent=root, bev=0.001)
    # Rotating spindle pivot
    cyl_axis("floor_spring_spindle", 0.014, 0.016, (x_pivot, 0, 0.008), M["stainless"], root, axis="Z", verts=20)

    # 4. 600 mm Vertical Tubular Stainless Steel Pull Handle (Back-to-Back)
    # Mounted at X = leaf_w/2 - 0.080 m = +0.420 m, Z centered at 1.050 m
    x_pull = leaf_w / 2.0 - 0.080
    z_pull = 1.050
    pull_len = 0.600
    r_pull = 0.016  # Ø32 mm tube

    for side, y_pull in (("front", -leaf_th / 2.0 - 0.045),
                         ("back",   leaf_th / 2.0 + 0.045)):
        # Main vertical cylindrical grab bar
        cyl_axis(f"pull_handle_tube_{side}", r_pull, pull_len, (x_pull, y_pull, z_pull),
                 M["stainless"], root, axis="Z", verts=24, bev=0.002)
        # End radiused return caps
        for ez in (z_pull - pull_len / 2.0, z_pull + pull_len / 2.0):
            cyl_axis(f"pull_cap_{side}_{ez:.2f}", r_pull + 0.001, 0.006, (x_pull, y_pull, ez),
                     M["stainless"], root, axis="Z", verts=24)
        # 2 Standoff mounting posts (Ø25 mm) connecting through glass holes
        for sz in (z_pull - 0.200, z_pull + 0.200):
            cyl_axis(f"pull_standoff_{side}_{sz:.2f}", 0.0125, 0.045, (x_pull, y_pull / 2.0, sz),
                     M["stainless"], root, axis="Y", verts=20, bev=0.001)
            # Silicone protective glass washer ring
            cyl_axis(f"pull_washer_{side}_{sz:.2f}", 0.016, 0.003, (x_pull, y_pull * 0.15, sz),
                     M["rubber_black"], root, axis="Y", verts=20)

    # 5. Low-Profile Corner Patch Deadlock (Bottom right corner)
    x_lock = leaf_w / 2.0 - patch_w / 2.0 + 0.010
    std.rbox("bottom_corner_patch_lock", (patch_w, patch_th, patch_h),
             (x_lock, 0, 0.010 + patch_h / 2.0), mat=M["stainless"], parent=root, bev=0.002)
    # Euro cylinder keyway
    cyl_axis("patch_lock_cylinder", 0.009, patch_th + 0.008, (x_lock, 0, 0.010 + patch_h / 2.0),
             M["brass"], root, axis="Y", verts=16, bev=0.001)
    # Floor dust-proof strike socket
    cyl_axis("floor_dust_socket", 0.012, 0.004, (x_lock, 0, 0.002), M["brass"], root, axis="Z", verts=20)

    return root

# ---------------------------------------------------------------- Variant 3: 2-Hour Fire-Rated Insulated Steel Door (1000 x 2100 mm)
def build_fire_rated_steel(x_offset, M):
    root = std.root("door_set__fire_rated_steel", loc=(x_offset, 0, 0))

    leaf_w = 1.000   # 1000 mm door leaf
    leaf_h = 2.100   # 2100 mm door leaf
    leaf_th = 0.050  # 50 mm double-skin insulated door leaf
    frame_d = 0.150  # 150 mm pressed steel channel frame depth
    jamb_w = 0.060   # 60 mm frame face width

    outer_w = leaf_w + 2 * jamb_w  # 1120 mm outer frame
    outer_h = leaf_h + jamb_w      # 2160 mm outer frame

    # 1. Pressed Galvanized Steel Wrap-Around Frame (1.6 mm sheet with 15 mm rebate)
    # Head
    std.rbox("steel_frame_head", (outer_w, frame_d, jamb_w),
             (0, 0, leaf_h + jamb_w / 2.0), mat=M["steel_fire_grey"], parent=root, bev=0.002)
    # Left Jamb
    std.rbox("steel_frame_jamb_l", (jamb_w, frame_d, leaf_h),
             (-outer_w / 2.0 + jamb_w / 2.0, 0, leaf_h / 2.0), mat=M["steel_fire_grey"], parent=root, bev=0.002)
    # Right Jamb
    std.rbox("steel_frame_jamb_r", (jamb_w, frame_d, leaf_h),
             ( outer_w / 2.0 - jamb_w / 2.0, 0, leaf_h / 2.0), mat=M["steel_fire_grey"], parent=root, bev=0.002)

    # 2. Intumescent Fire & Acoustic Smoke Seal Strip in Frame Rebate
    # 15 x 4 mm continuous intumescent graphite seal
    z_seal_ctr = leaf_h / 2.0
    y_seal = -frame_d / 2.0 + 0.015
    std.rbox("intumescent_seal_head", (leaf_w, 0.015, 0.004), (0, y_seal, leaf_h - 0.002),
             mat=M["intumescent"], parent=root)
    std.rbox("intumescent_seal_jamb_l", (0.004, 0.015, leaf_h), (-leaf_w / 2.0 + 0.002, y_seal, z_seal_ctr),
             mat=M["intumescent"], parent=root)
    std.rbox("intumescent_seal_jamb_r", (0.004, 0.015, leaf_h), ( leaf_w / 2.0 - 0.002, y_seal, z_seal_ctr),
             mat=M["intumescent"], parent=root)

    # 3. Double-Skin Galvanized Steel Door Leaf with Mineral Wool Infill
    # Outer steel skin
    z_leaf_ctr = (leaf_h + 0.006) / 2.0
    y_leaf = -frame_d / 2.0 + leaf_th / 2.0 + 0.018
    std.rbox("steel_door_skin", (leaf_w - 0.006, leaf_th, leaf_h - 0.006),
             (0, y_leaf, z_leaf_ctr), mat=M["steel_fire_grey"], parent=root, bev=0.002)
    # High-density mineral wool core (100 kg/m³)
    std.rbox("mineral_wool_insulation", (leaf_w - 0.020, leaf_th - 0.004, leaf_h - 0.020),
             (0, y_leaf, z_leaf_ctr), mat=M["mineral_wool"], parent=root)

    # 4. Fire-Rated Ceramic Glass Vision Panel (200 x 600 mm)
    # Centered at X = 0.150 m, Z = 1.450 m
    x_vis = 0.150
    z_vis = 1.450
    vis_w = 0.200
    vis_h = 0.600
    # Ceramic fire glass pane (25 mm thick insulated multi-laminate fire glass)
    std.rbox("vision_ceramic_glass", (vis_w, 0.025, vis_h), (x_vis, y_leaf, z_vis),
             mat=M["glass_ceramic"], parent=root)
    # Steel screw-on glazing cassette frame (Front and Back)
    for side, y_cass in (("front", y_leaf - leaf_th / 2.0 - 0.003),
                         ("back",  y_leaf + leaf_th / 2.0 + 0.003)):
        std.rbox(f"vision_cassette_{side}", (vis_w + 0.040, 0.006, vis_h + 0.040),
                 (x_vis, y_cass, z_vis), mat=M["steel_fire_grey"], parent=root, bev=0.002)
        # Vision frame countersunk security screws
        for sx in (-vis_w / 2.0 - 0.012, vis_w / 2.0 + 0.012):
            for sz in (-vis_h / 2.0 + 0.050, 0, vis_h / 2.0 - 0.050):
                cyl_axis(f"vis_screw_{side}_{sx:.2f}_{sz:.2f}", 0.003, 0.008,
                         (x_vis + sx, y_cass, z_vis + sz), M["stainless"], root, axis="Y", verts=8)

    # 5. Full-Width Commercial Panic Exit Crash Push-Bar (ANSI Grade 1)
    # Spanning across door at Z = 1.000 m on push side (Y = y_leaf - leaf_th/2 = front)
    z_panic = 1.000
    y_panic = y_leaf - leaf_th / 2.0 - 0.035
    panic_w = 0.820
    # Touch crossbar in high-visibility safety red
    std.rbox("panic_touch_bar", (panic_w, 0.024, 0.060), (0, y_panic, z_panic),
             mat=M["panic_red"], parent=root, bev=0.002)
    # End chassis mechanism boxes (Left hinge end and Right active latch end)
    std.rbox("panic_chassis_l", (0.080, 0.065, 0.120), (-panic_w / 2.0 + 0.040, y_panic + 0.015, z_panic),
             mat=M["steel_fire_grey"], parent=root, bev=0.002)
    std.rbox("panic_chassis_r", (0.090, 0.065, 0.140), ( panic_w / 2.0 - 0.045, y_panic + 0.015, z_panic),
             mat=M["steel_fire_grey"], parent=root, bev=0.002)
    # Stainless rim latch bolt projecting into strike
    std.rbox("panic_latch_bolt", (0.018, 0.025, 0.030), (leaf_w / 2.0 - 0.005, y_leaf, z_panic),
             mat=M["stainless"], parent=root, bev=0.001)

    # 6. Overhead Automatic Hydraulic Door Closer (Surface mount on leaf top)
    # Cast aluminium body at Z = leaf_h - 0.080 m (Z = 2.020 m) on push face
    z_closer = leaf_h - 0.080
    y_closer = y_leaf + leaf_th / 2.0 + 0.030
    std.rbox("closer_cast_body", (0.240, 0.055, 0.055), (-0.150, y_closer, z_closer),
             mat=M["steel_closer"], parent=root, bev=0.003)
    # Regulation valve adjustment screws
    cyl_axis("closer_valve_1", 0.004, 0.006, (-0.050, y_closer + 0.028, z_closer + 0.010), M["brass"], root, axis="Y", verts=8)
    cyl_axis("closer_valve_2", 0.004, 0.006, (-0.050, y_closer + 0.028, z_closer - 0.010), M["brass"], root, axis="Y", verts=8)
    # Articulated Scissor Arm connecting to frame soffit
    cyl_axis("closer_pivot_hub", 0.016, 0.025, (-0.230, y_closer, z_closer + 0.035), M["steel_closer"], root, axis="Z", verts=20)
    std.rbox("closer_primary_arm", (0.250, 0.010, 0.020), (-0.110, y_closer - 0.025, z_closer + 0.045),
             mat=M["steel_closer"], parent=root, bev=0.001)
    std.rbox("closer_scissor_link", (0.220, 0.010, 0.016), (-0.050, y_closer - 0.060, z_closer + 0.065),
             mat=M["steel_closer"], parent=root, bev=0.001)
    # Soffit anchor bracket on steel frame head
    std.rbox("closer_soffit_bracket", (0.080, 0.045, 0.010), (0.040, 0, leaf_h + 0.005),
             mat=M["steel_closer"], parent=root, bev=0.001)

    # 7. Heavy-Duty Stainless Steel Template Fire Butt Hinges (3 hinges)
    for hi, hz in enumerate((0.250, 1.150, 1.950)):
        cyl_axis(f"fire_hinge_barrel_{hi}", 0.009, 0.102,
                 (-leaf_w / 2.0 + 0.002, y_leaf + leaf_th / 2.0 - 0.002, hz),
                 M["stainless"], root, axis="Z", verts=20, bev=0.001)
        std.rbox(f"fire_hinge_leaf_{hi}", (0.032, 0.003, 0.102),
                 (-leaf_w / 2.0 + 0.018, y_leaf + leaf_th / 2.0 - 0.002, hz),
                 mat=M["stainless"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building door_set (3 variants)...")
    # Position variants centered along X: -2.200 m, 0.000 m, +2.200 m
    r_wood   = build_flush_wood_veneer(-2.200, M)
    r_glass  = build_frameless_glass(   0.000, M)
    r_fire   = build_fire_rated_steel(  2.200, M)
    roots = [r_wood, r_glass, r_fire]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total door_set tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("door_set", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.15)
    elapsed = time.time() - t0
    print(f"FINISHED door_set: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
