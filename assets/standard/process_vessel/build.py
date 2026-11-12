"""AVITOR Standard Kit: process_vessel (Tier 4 / Film 04: Factory Pack, asset #57).
Commercial industrial stainless steel process vessels, mixing tanks, fermentation unitanks, and storage tanks.

Variants:
  - jacketed_mix_tank: 1800 mm dia x 3400 mm vertical jacketed mixing vessel with top-mounted industrial helical
                       gear motor, dimple cooling/heating jacket, ASME torispherical heads, top manway with sight glass,
                       CIP spray ball, level transmitter, and 4 heavy tubular stainless legs with load-cell footpads.
  - fermentation_cone: 1600 mm dia x 3500 mm commercial conical fermentation unitank with 60-degree steep cone bottom,
                       dual-zone dimple cooling jackets, bottom dump valve, rotating racking arm, side shadowless oval
                       manway, PRV bunghing assembly, CIP arm with pressure gauge, and cross-braced legs.
  - horizontal_holding_tank: 1600 mm dia x 2700 mm horizontal cylindrical beverage/dairy storage tank on dual heavy
                             stainless saddle supports, end dished heads with front oval inswing manway, top CIP wash
                             header with dual spray drops, sterile air breather filter, and side ladder with top rail.

Real dimensions:
  - jacketed_mix_tank: ~1950 x 1950 x 3400 mm (1800 mm vessel dia).
  - fermentation_cone: ~1750 x 1750 x 3500 mm (1600 mm vessel dia).
  - horizontal_holding_tank: ~2700 x 1750 x 2150 mm (1600 mm vessel dia).
  - ASME Section VIII Div 1 / 3-A Sanitary Standards / EHEDG / Paul Mueller / Feldmeier / Specific Mechanical standards.

Origin: (0, 0, 0) at floor level. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=32, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def dished_head(name, r, h, loc, mat=None, parent=None, inverted=False, rot=None, seg_u=32, seg_v=16):
    """Creates an ASME torispherical / ellipsoidal dished head."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg_u, v_segments=seg_v, radius=r)
    del_verts = [v for v in bm.verts if v.co.z < -1e-4]
    bmesh.ops.delete(bm, geom=del_verts, context="VERTS")
    for v in bm.verts:
        v.co.z = (v.co.z / r) * h
        if inverted:
            v.co.z = -v.co.z
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    if rot is not None:
        obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    std._link(obj, parent)
    return obj

def cone_mesh(name, r_top, r_bot, h, loc, mat=None, parent=None, segs=32):
    """Creates a conical vessel bottom with smooth shading."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    if mat:
        obj.data.materials.append(mat)
    std._link(obj, parent)
    return obj

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Stainless Steel variants
    m_ss_satin = std._principled("stainless_304_satin", S("#D2D6DA"), rough=0.22, metal=1.0, noise=0.03)
    m_ss_mirror = std._principled("stainless_316L_mirror", S("#E6EAEF"), rough=0.08, metal=1.0, noise=0.01)
    m_ss_dimple = std._principled("stainless_dimple_jacket", S("#C8CCD0"), rough=0.28, metal=1.0, noise=0.06, bump=0.03)

    # Machine & Motor Finishes
    m_motor_blue = std._principled("motor_enamel_industrial_blue", S("#1C4D78"), rough=0.35, noise=0.04)
    m_cast_dark = std._principled("cast_iron_machine_dark", S("#242629"), rough=0.55, metal=0.75, noise=0.06)
    m_brass = std._principled("brass_sanitary_fittings", S("#D0AA55"), rough=0.22, metal=1.0, noise=0.03)
    m_chrome = std.M("chrome")

    # Sight Glass & Seals
    m_glass = std._principled("glass_sight_trans", (0.95, 0.98, 0.98), rough=0.02, trans=0.92, ior=1.52, noise=0.0)
    m_epdm = std._principled("rubber_epdm_gasket", S("#18191B"), rough=0.65)
    m_dial_white = std._principled("gauge_face_dial_white", S("#F2F4F6"), rough=0.18)

    return dict(
        ss_satin=m_ss_satin,
        ss_mirror=m_ss_mirror,
        ss_dimple=m_ss_dimple,
        motor_blue=m_motor_blue,
        cast_dark=m_cast_dark,
        brass=m_brass,
        chrome=m_chrome,
        glass=m_glass,
        epdm=m_epdm,
        dial_white=m_dial_white,
    )

# ---------------------------------------------------------------- Variant 1: Jacketed Mix Tank
def build_jacketed_mix_tank(x_off, M):
    root = std.root("process_vessel__jacketed_mix_tank", loc=(x_off, 0, 0))

    # 1. Main Cylindrical Shell: Ø1800 mm (R = 0.900 m), height 1500 mm (Z = 0.700 to 2.200 m)
    cyl_axis("vessel_shell_main", 0.900, 1.500, (0, 0, 1.450), M["ss_satin"], root, axis="Z", verts=48, bev=0.005)

    # Lower ASME Dished Head: R = 0.900 m, depth 0.280 m (inverted, curving down from Z = 0.700 to 0.420 m)
    dished_head("vessel_head_bottom", 0.900, 0.280, (0, 0, 0.700), M["ss_satin"], root, inverted=True, seg_u=48, seg_v=18)

    # Top ASME Dished Head: R = 0.900 m, height 0.280 m (Z = 2.200 to 2.480 m)
    dished_head("vessel_head_top", 0.900, 0.280, (0, 0, 2.200), M["ss_satin"], root, inverted=False, seg_u=48, seg_v=18)

    # 2. Dimple Cooling / Heating Jacket Outer Shell: Ø1880 mm (R = 0.940 m), height 1000 mm (Z = 0.800 to 1.800 m)
    cyl_axis("dimple_jacket_outer", 0.940, 1.000, (0, 0, 1.300), M["ss_dimple"], root, axis="Z", verts=48, bev=0.004)
    # Jacket weld closure rings at top and bottom
    for jz in (0.800, 1.800):
        cyl_axis(f"jacket_closure_ring_{jz}", 0.942, 0.020, (0, 0, jz), M["ss_satin"], root, axis="Z", verts=48, bev=0.002)

    # Glycol / Steam Jacket Inlet & Outlet Flanges (on side at X = 0.940 m, Z = 0.950 and 1.650 m)
    for nz, nname in ((0.950, "jacket_inlet"), (1.650, "jacket_outlet")):
        cyl_axis(f"{nname}_neck", 0.035, 0.120, (0.980, 0, nz), M["ss_satin"], root, axis="X", verts=20)
        cyl_axis(f"{nname}_flange", 0.065, 0.018, (1.040, 0, nz), M["ss_satin"], root, axis="X", verts=24, bev=0.002)

    # 3. 4 Tubular Stainless Support Legs (Ø100 mm tube) with Load-Cell Footpads
    leg_r = 0.760
    for ai in range(4):
        ang = ai * (math.pi / 2.0) + (math.pi / 4.0)
        lx = leg_r * math.cos(ang)
        ly = leg_r * math.sin(ang)
        # Leg pipe from Z = 0.040 to 1.100 m
        cyl_axis(f"support_leg_{ai}", 0.050, 1.060, (lx, ly, 0.570), M["ss_satin"], root, axis="Z", verts=24, bev=0.003)
        # Gusset reinforcement mounting plate
        std.rbox(f"leg_gusset_{ai}", (0.012, 0.120, 0.280), (lx * 0.95, ly * 0.95, 0.950), mat=M["ss_satin"], parent=root, bev=0.002)
        # Adjustable round footpad with spherical swivel base
        cyl_axis(f"leg_footpad_{ai}", 0.090, 0.025, (lx, ly, 0.015), M["ss_satin"], root, axis="Z", verts=24, bev=0.003)
        # Threaded leveling stud
        cyl_axis(f"leg_stud_{ai}", 0.022, 0.070, (lx, ly, 0.055), M["ss_satin"], root, axis="Z", verts=16)

    # 4. Top-Mounted Agitator Motor & Drive (Z = 2.480 to 3.250 m)
    # Heavy central mounting flange collar on top dome
    cyl_axis("agitator_base_flange", 0.220, 0.045, (0, 0, 2.490), M["ss_satin"], root, axis="Z", verts=36, bev=0.004)
    # Mechanical seal pedestal housing
    cyl_axis("agitator_seal_housing", 0.140, 0.180, (0, 0, 2.590), M["ss_satin"], root, axis="Z", verts=32, bev=0.004)

    # Industrial Helical Bevel Gearbox (Blue machine enamel casing: 320 x 280 x 260 mm at Z = 2.800 m)
    std.rbox("gearbox_housing", (0.320, 0.280, 0.260), (0, 0, 2.800), mat=M["motor_blue"], parent=root, bev=0.012, seg=3)
    # Electric Motor Cylinder (Ø200 mm x 340 mm height at Z = 3.100 m)
    cyl_axis("electric_motor_body", 0.100, 0.340, (0, 0, 3.100), M["motor_blue"], root, axis="Z", verts=28, bev=0.004)
    # Motor top cooling fan cowl & lifting eyebolt
    cyl_axis("motor_fan_cowl", 0.102, 0.060, (0, 0, 3.290), M["cast_dark"], root, axis="Z", verts=28, bev=0.002)
    cyl_axis("motor_eyebolt_ring", 0.022, 0.010, (0, 0, 3.340), M["ss_satin"], root, axis="Y", verts=16)
    # Terminal electrical junction box
    std.rbox("motor_terminal_box", (0.100, 0.120, 0.090), (0.130, 0, 3.080), mat=M["motor_blue"], parent=root, bev=0.003)

    # 5. Top Dome Sanitary Fittings
    # Ø450 mm Sanitary Round Manway (at X = -0.420 m, Y = -0.380 m, Z = 2.420 m)
    cyl_axis("manway_neck", 0.225, 0.090, (-0.420, -0.380, 2.440), M["ss_satin"], root, axis="Z", verts=36, bev=0.003)
    cyl_axis("manway_cover_flange", 0.250, 0.020, (-0.420, -0.380, 2.490), M["ss_satin"], root, axis="Z", verts=36, bev=0.003)
    # Center tempered sight glass port in manway
    cyl_axis("manway_sight_glass_frame", 0.090, 0.015, (-0.420, -0.380, 2.502), M["ss_mirror"], root, axis="Z", verts=28, bev=0.002)
    cyl_axis("manway_sight_glass_disc", 0.075, 0.008, (-0.420, -0.380, 2.504), M["glass"], root, axis="Z", verts=28)
    # Heavy-duty swing bolts around manway rim
    for mi in range(4):
        m_ang = mi * (math.pi / 2.0) + (math.pi / 4.0)
        mx = -0.420 + 0.240 * math.cos(m_ang)
        my = -0.380 + 0.240 * math.sin(m_ang)
        cyl_axis(f"manway_swingbolt_{mi}", 0.012, 0.040, (mx, my, 2.500), M["brass"], root, axis="Z", verts=16)

    # Top CIP Spray Ball Inlet Port & Elbow (at X = 0.420 m, Y = 0.350 m, Z = 2.420 m)
    cyl_axis("cip_inlet_pipe", 0.025, 0.120, (0.420, 0.350, 2.460), M["ss_mirror"], root, axis="Z", verts=20)
    cyl_axis("cip_tri_clamp", 0.038, 0.016, (0.420, 0.350, 2.525), M["ss_mirror"], root, axis="Z", verts=24, bev=0.002)

    # Top Pressure Relief / Breather Nozzle (at X = 0.450 m, Y = -0.350 m, Z = 2.400 m)
    cyl_axis("prv_nozzle_neck", 0.030, 0.100, (0.450, -0.350, 2.450), M["ss_satin"], root, axis="Z", verts=20)
    cyl_axis("prv_dome_hood", 0.060, 0.050, (0.450, -0.350, 2.520), M["ss_satin"], root, axis="Z", verts=24, bev=0.003)

    # 6. Front Side Fittings (Facing -Y)
    # Sanitary Sample Valve & Thermowell Dial Gauge (at Y = -0.905 m, X = -0.300 m, Z = 1.350 m)
    cyl_axis("temp_gauge_stem", 0.012, 0.080, (-0.300, -0.940, 1.350), M["ss_satin"], root, axis="Y", verts=16)
    cyl_axis("temp_gauge_bezel", 0.055, 0.020, (-0.300, -0.985, 1.350), M["ss_mirror"], root, axis="Y", verts=28, bev=0.002)
    cyl_axis("temp_gauge_face", 0.048, 0.004, (-0.300, -0.992, 1.350), M["dial_white"], root, axis="Y", verts=28)

    # Vertical Tubular Sight Glass Level Column (at X = 0.350 m, Y = -0.905 m, Z = 0.900 to 1.800 m)
    cyl_axis("level_tube_glass", 0.016, 0.900, (0.350, -0.950, 1.350), M["glass"], root, axis="Z", verts=20)
    # Stainless guard tie-rods protecting sight tube
    for gx in (0.320, 0.380):
        cyl_axis(f"level_guard_rod_{gx}", 0.005, 0.960, (gx, -0.970, 1.350), M["ss_satin"], root, axis="Z", verts=12)
    # Upper & lower isolation valves
    for vz, vname in ((0.900, "lower"), (1.800, "upper")):
        cyl_axis(f"level_valve_body_{vname}", 0.022, 0.060, (0.350, -0.930, vz), M["ss_mirror"], root, axis="Y", verts=16)
        cyl_axis(f"level_valve_handle_{vname}", 0.008, 0.060, (0.350, -0.970, vz), M["brass"], root, axis="Z", verts=12)

    # 7. Bottom Sanitary Outlet Flush Valve (at Z = 0.400 m, Y = 0, X = 0)
    cyl_axis("bottom_drain_pipe", 0.038, 0.120, (0, 0, 0.380), M["ss_mirror"], root, axis="Z", verts=24)
    cyl_axis("bottom_valve_body", 0.065, 0.080, (0, 0, 0.320), M["ss_mirror"], root, axis="Z", verts=28, bev=0.004)
    # 90-degree drain outlet elbow facing -Y
    cyl_axis("bottom_drain_elbow", 0.038, 0.140, (0, -0.070, 0.320), M["ss_mirror"], root, axis="Y", verts=24)

    # Ports
    p_in = bpy.data.objects.new("PORT_inlet_cip", None)
    p_in.empty_display_type = "PLAIN_AXES"
    p_in.location = (0.420, 0.350, 2.550)
    std._link(p_in, root)

    p_out = bpy.data.objects.new("PORT_outlet_product", None)
    p_out.empty_display_type = "PLAIN_AXES"
    p_out.location = (0, -0.140, 0.320)
    std._link(p_out, root)

    return root

# ---------------------------------------------------------------- Variant 2: Fermentation Cone
def build_fermentation_cone(x_off, M):
    root = std.root("process_vessel__fermentation_cone", loc=(x_off, 0, 0))

    # 1. Main Cylindrical Shell: Ø1600 mm (R = 0.800 m), height 1300 mm (Z = 1.650 to 2.950 m)
    cyl_axis("fermenter_shell", 0.800, 1.300, (0, 0, 2.300), M["ss_satin"], root, axis="Z", verts=48, bev=0.004)

    # Top ASME Dished Head: R = 0.800 m, height 0.260 m (Z = 2.950 to 3.210 m)
    dished_head("fermenter_head_top", 0.800, 0.260, (0, 0, 2.950), M["ss_satin"], root, inverted=False, seg_u=48, seg_v=18)

    # 60-Degree Steep Conical Bottom: R_top = 0.800 m (Z = 1.650 m) down to R_bot = 0.080 m (Z = 0.550 m, cone height = 1.100 m)
    cone_mesh("fermenter_cone_bottom", 0.800, 0.080, 1.100, (0, 0, 1.100), mat=M["ss_satin"], parent=root, segs=48)

    # 2. Dual-Zone Dimple Cooling Jackets (Cylinder cooling jacket + Cone cooling jacket)
    cyl_axis("jacket_cylinder_zone", 0.835, 0.800, (0, 0, 2.300), M["ss_dimple"], root, axis="Z", verts=48, bev=0.003)
    # Glycol connections on rear (+Y)
    for gz in (1.950, 2.650):
        cyl_axis(f"glycol_port_{gz}", 0.025, 0.100, (0, 0.840, gz), M["ss_satin"], root, axis="Y", verts=20)

    # 3. 4 Heavy Support Legs (Ø110 mm) with Cross-Bracing Ring
    leg_r = 0.720
    for ai in range(4):
        ang = ai * (math.pi / 2.0)
        lx = leg_r * math.cos(ang)
        ly = leg_r * math.sin(ang)
        # Vertical leg pipe from Z = 0.040 to 1.800 m
        cyl_axis(f"ferm_leg_{ai}", 0.055, 1.760, (lx, ly, 0.920), M["ss_satin"], root, axis="Z", verts=24, bev=0.003)
        # Heavy mounting bracket on tank cylinder
        std.rbox(f"ferm_leg_bracket_{ai}", (0.120, 0.120, 0.250), (lx * 0.96, ly * 0.96, 1.750), mat=M["ss_satin"], parent=root, bev=0.003)
        # Leveling footpad
        cyl_axis(f"ferm_footpad_{ai}", 0.095, 0.025, (lx, ly, 0.015), M["ss_satin"], root, axis="Z", verts=24, bev=0.003)

    # Tubular cross-bracing ring connecting all 4 legs at Z = 0.450 m
    # Ring of 4 tubular chords
    for bi in range(4):
        ang1 = bi * (math.pi / 2.0)
        ang2 = ((bi + 1) % 4) * (math.pi / 2.0)
        p1 = Vector((leg_r * math.cos(ang1), leg_r * math.sin(ang1), 0.450))
        p2 = Vector((leg_r * math.cos(ang2), leg_r * math.sin(ang2), 0.450))
        mid = (p1 + p2) * 0.5
        chord_len = (p2 - p1).length
        # Rot angle
        chord_ang = math.atan2(p2.y - p1.y, p2.x - p1.x)
        cyl_axis(f"ferm_cross_brace_{bi}", 0.022, chord_len, mid, M["ss_satin"], root,
                 rot=(math.pi/2, 0, -chord_ang + math.pi/2), verts=16, bev=0.002)

    # 4. Front Shadowless Side Oval Manway (at Y = -0.805 m, Z = 2.100 m)
    std.rbox("ferm_manway_collar", (0.440, 0.080, 0.340), (0, -0.820, 2.100), mat=M["ss_satin"], parent=root, bev=0.020, seg=2)
    std.rbox("ferm_manway_door", (0.410, 0.025, 0.310), (0, -0.860, 2.100), mat=M["ss_mirror"], parent=root, bev=0.015, seg=2)
    # Heavy hinge bracket and tightening handwheel
    std.rbox("ferm_manway_hinge", (0.040, 0.060, 0.240), (-0.230, -0.850, 2.100), mat=M["ss_satin"], parent=root, bev=0.002)
    cyl_axis("ferm_manway_handwheel", 0.060, 0.030, (0.160, -0.885, 2.100), M["brass"], root, axis="Y", verts=24, bev=0.003)

    # 5. Bottom Dump Valve & Rotating Racking Arm
    # Bottom cone tip dump pipe (Ø76 mm) at Z = 0.550 to 0.350 m
    cyl_axis("bottom_dump_pipe", 0.038, 0.200, (0, 0, 0.450), M["ss_mirror"], root, axis="Z", verts=24)
    # Sanitary butterfly valve on dump port
    cyl_axis("bottom_dump_valve", 0.060, 0.060, (0, 0, 0.350), M["ss_mirror"], root, axis="Z", verts=24, bev=0.002)
    std.rbox("bottom_valve_handle", (0.015, 0.140, 0.020), (0, -0.070, 0.350), mat=M["motor_blue"], parent=root, bev=0.002)

    # Rotating racking arm port on cone side (at Y = -0.350 m, X = -0.350 m, Z = 0.950 m)
    cyl_axis("racking_arm_port", 0.025, 0.120, (-0.250, -0.250, 0.950), M["ss_mirror"], root,
             rot=(math.radians(35), math.radians(-35), 0), verts=20)
    cyl_axis("racking_butterfly_valve", 0.045, 0.050, (-0.300, -0.300, 0.910), M["ss_mirror"], root, axis="Z", verts=20, bev=0.002)
    std.rbox("racking_valve_handle", (0.012, 0.110, 0.016), (-0.300, -0.360, 0.910), mat=M["motor_blue"], parent=root, bev=0.002)

    # 6. Top Dome Features: Dry Hop Port, PRV & Side CIP Blow-Off Header Arm
    # Dry hop port at top center (Ø200 mm tri-clamp neck with blind cap & wing-nut clamp)
    cyl_axis("dryhop_neck", 0.100, 0.080, (0, 0, 3.230), M["ss_mirror"], root, axis="Z", verts=32, bev=0.002)
    cyl_axis("dryhop_cap", 0.115, 0.020, (0, 0, 3.280), M["ss_mirror"], root, axis="Z", verts=32, bev=0.002)
    cyl_axis("dryhop_clamp", 0.122, 0.022, (0, 0, 3.270), M["ss_satin"], root, axis="Z", verts=32, bev=0.002)

    # Vacuum & Pressure Relief Valve (PRV) on top dome (at X = -0.350 m, Z = 3.120 m)
    cyl_axis("prv_riser", 0.025, 0.100, (-0.350, 0, 3.160), M["ss_mirror"], root, axis="Z", verts=20)
    cyl_axis("prv_weight_housing", 0.055, 0.120, (-0.350, 0, 3.270), M["ss_satin"], root, axis="Z", verts=24, bev=0.003)

    # External CIP arm: rises from top dome, runs horizontally to X = 0.880 m, drops all the way down to Z = 1.350 m!
    cyl_axis("cip_top_riser", 0.022, 0.150, (0.350, 0, 3.180), M["ss_mirror"], root, axis="Z", verts=20)
    cyl_axis("cip_overhead_pipe", 0.022, 0.540, (0.620, 0, 3.250), M["ss_mirror"], root, axis="X", verts=20)
    # Long vertical drop arm pipe on side (at X = 0.890 m, Y = 0, Z = 1.350 to 3.250 m)
    cyl_axis("cip_drop_pipe", 0.022, 1.900, (0.890, 0, 2.300), M["ss_mirror"], root, axis="Z", verts=20)
    # Standoff brackets securing CIP pipe to vessel wall
    for bz in (1.800, 2.800):
        std.rbox(f"cip_standoff_{bz}", (0.090, 0.020, 0.025), (0.845, 0, bz), mat=M["ss_satin"], parent=root, bev=0.002)
    # Pressure Gauge & Gas Blow-Off Valve at lower end of CIP arm (Z = 1.350 m)
    cyl_axis("ferm_cip_valve", 0.040, 0.060, (0.890, 0, 1.350), M["ss_mirror"], root, axis="Z", verts=20, bev=0.002)
    cyl_axis("ferm_pressure_gauge", 0.045, 0.020, (0.890, -0.060, 1.450), M["ss_mirror"], root, axis="Y", verts=24, bev=0.002)
    cyl_axis("ferm_gauge_dial", 0.040, 0.004, (0.890, -0.072, 1.450), M["dial_white"], root, axis="Y", verts=24)

    return root

# ---------------------------------------------------------------- Variant 3: Horizontal Holding Tank
def build_horizontal_holding_tank(x_off, M):
    root = std.root("process_vessel__horizontal_holding_tank", loc=(x_off, 0, 0))

    # Center axis of horizontal vessel: along X from X = -0.900 to +0.900 m, Y = 0, Z = 1.150 m
    # 1. Main Horizontal Cylindrical Shell: Ø1600 mm (R = 0.800 m), length 1800 mm (X = -0.900 to +0.900 m)
    cyl_axis("horiz_vessel_shell", 0.800, 1.800, (0, 0, 1.150), M["ss_satin"], root, axis="X", verts=48, bev=0.004)

    # Left & Right ASME Dished Heads (R = 0.800 m, depth 0.260 m)
    # Left Head (X = -0.900 to -1.160 m)
    dished_head("horiz_head_left", 0.800, 0.260, (-0.900, 0, 1.150), M["ss_satin"], root,
                inverted=True, rot=(0, math.pi / 2, 0), seg_u=48, seg_v=18)
    # Right Head (X = +0.900 to +1.160 m)
    dished_head("horiz_head_right", 0.800, 0.260, (0.900, 0, 1.150), M["ss_satin"], root,
                inverted=False, rot=(0, math.pi / 2, 0), seg_u=48, seg_v=18)

    # 2. Dual Formed Heavy Stainless Steel Saddle Supports (at X = -0.600 m and +0.600 m)
    for sx in (-0.600, 0.600):
        # Base floor mounting plate (1100 x 300 x 18 mm at Z = 0.009 m)
        std.rbox(f"saddle_base_plate_{sx}", (0.300, 1.100, 0.018), (sx, 0, 0.009), mat=M["ss_satin"], parent=root, bev=0.003)
        # Vertical twin web support plates (thickness 14 mm)
        std.rbox(f"saddle_web_L_{sx}", (0.014, 0.900, 0.550), (sx - 0.080, 0, 0.300), mat=M["ss_satin"], parent=root, bev=0.002)
        std.rbox(f"saddle_web_R_{sx}", (0.014, 0.900, 0.550), (sx + 0.080, 0, 0.300), mat=M["ss_satin"], parent=root, bev=0.002)
        # Curved cradle flange arc plate hugging bottom of tank
        cyl_axis(f"saddle_cradle_flange_{sx}", 0.825, 0.220, (sx, 0, 1.150), M["ss_satin"], root, axis="X", verts=40, bev=0.003)

    # 3. Front Head Oval Inswing Sanitary Manway (on left head at X = -1.140 m, Y = 0, Z = 1.150 m)
    std.rbox("horiz_manway_frame", (0.060, 0.440, 0.340), (-1.130, 0, 1.150), mat=M["ss_satin"], parent=root, bev=0.015, seg=2)
    std.rbox("horiz_manway_door", (0.020, 0.400, 0.300), (-1.155, 0, 1.150), mat=M["ss_mirror"], parent=root, bev=0.012, seg=2)
    # Heavy cross-arm tightening dog bar and brass handwheel
    std.rbox("manway_dog_crossbar", (0.025, 0.480, 0.040), (-1.175, 0, 1.150), mat=M["cast_dark"], parent=root, bev=0.002)
    cyl_axis("manway_center_screw", 0.045, 0.040, (-1.205, 0, 1.150), M["brass"], root, axis="X", verts=24, bev=0.002)

    # 4. Front & Bottom Sanitary Outlets & Dial Gauges
    # Front bottom drain outlet at Z = 0.320 m
    cyl_axis("horiz_bottom_sump", 0.070, 0.120, (-0.600, 0, 0.360), M["ss_mirror"], root, axis="Z", verts=24)
    cyl_axis("horiz_drain_pipe", 0.038, 0.320, (-0.600, -0.160, 0.320), M["ss_mirror"], root, axis="Y", verts=24)
    cyl_axis("horiz_drain_valve", 0.055, 0.060, (-0.600, -0.320, 0.320), M["ss_mirror"], root, axis="Y", verts=24, bev=0.002)
    std.rbox("horiz_drain_handle", (0.015, 0.020, 0.120), (-0.600, -0.320, 0.390), mat=M["motor_blue"], parent=root, bev=0.002)

    # Dial thermometer on front face of shell (at X = -0.200 m, Y = -0.805 m, Z = 1.150 m)
    cyl_axis("horiz_temp_gauge", 0.050, 0.020, (-0.200, -0.835, 1.150), M["ss_mirror"], root, axis="Y", verts=28, bev=0.002)
    cyl_axis("horiz_gauge_dial", 0.044, 0.004, (-0.200, -0.847, 1.150), M["dial_white"], root, axis="Y", verts=28)

    # 5. Top CIP Wash Header & Sterile Air Filter (at Z = 1.950 to 2.220 m)
    # Long horizontal CIP manifold pipe running along top (length 1400 mm)
    cyl_axis("top_cip_header_pipe", 0.025, 1.400, (0, 0, 2.050), M["ss_mirror"], root, axis="X", verts=24)
    # 2 Vertical drop nozzles penetrating top shell with tri-clamp connections
    for cx in (-0.450, 0.450):
        cyl_axis(f"top_cip_drop_{cx}", 0.022, 0.120, (cx, 0, 1.990), M["ss_mirror"], root, axis="Z", verts=20)
        cyl_axis(f"top_cip_clamp_{cx}", 0.035, 0.015, (cx, 0, 2.015), M["ss_mirror"], root, axis="Z", verts=20, bev=0.002)

    # Sterile Air Breather Filter Housing (cylindrical stainless canister at X = 0.0, Y = 0.250 m, Z = 2.120 m)
    cyl_axis("sterile_filter_riser", 0.025, 0.080, (0, 0.250, 2.000), M["ss_mirror"], root, axis="Z", verts=20)
    cyl_axis("sterile_filter_canister", 0.075, 0.220, (0, 0.250, 2.120), M["ss_mirror"], root, axis="Z", verts=28, bev=0.003)

    # 6. Stainless Steel Side Ladder & Top Inspection Railing (at rear +Y side, Y = 0.880 m)
    # 2 Vertical ladder stringers (X = 0.600 and 0.950 m, Z = 0.0 to 1.950 m)
    for lx in (0.600, 0.950):
        cyl_axis(f"ladder_stringer_{lx}", 0.016, 1.950, (lx, 0.880, 0.975), M["ss_satin"], root, axis="Z", verts=16, bev=0.002)
        # Wall standoff brackets
        for bz in (0.600, 1.400):
            cyl_axis(f"ladder_standoff_{lx}_{bz}", 0.012, 0.120, (lx, 0.820, bz), M["ss_satin"], root, axis="Y", verts=12)

    # 6 Ladder rungs (Z = 0.300 to 1.800 m)
    for rz in range(300, 1850, 250):
        z_m = rz / 1000.0
        cyl_axis(f"ladder_rung_{rz}", 0.012, 0.350, (0.775, 0.880, z_m), M["ss_satin"], root, axis="X", verts=14)

    # Top walkway grab rail along top right (Z = 1.950 to 2.350 m)
    cyl_axis("top_handrail_post_L", 0.016, 0.400, (0.600, 0.880, 2.150), M["ss_satin"], root, axis="Z", verts=16)
    cyl_axis("top_handrail_post_R", 0.016, 0.400, (0.950, 0.880, 2.150), M["ss_satin"], root, axis="Z", verts=16)
    cyl_axis("top_handrail_top_bar", 0.016, 0.350, (0.775, 0.880, 2.350), M["ss_satin"], root, axis="X", verts=16)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building process_vessel (3 variants)...")
    r_jacket = build_jacketed_mix_tank(0.0, M)
    r_ferm = build_fermentation_cone(2.8, M)
    r_horiz = build_horizontal_holding_tank(5.6, M)
    roots = [r_jacket, r_ferm, r_horiz]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total process_vessel tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("process_vessel", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.25)
    elapsed = time.time() - t0
    print(f"FINISHED process_vessel: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
