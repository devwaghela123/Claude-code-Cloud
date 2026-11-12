"""AVITOR Standard Kit: ahu (Factory Pack, asset #63).
Commercial and industrial Air Handling Units (AHU) meeting Eurovent / AHRI 430 standards.

Variants:
  - modular_outdoor_rooftop_ahu: 3800 x 1800 x 2100 mm double-skin weather-resistant rooftop AHU with RAL 7035
                                 pentapost aluminium frame, sloped rain hood, fresh air louvres, compression door handles,
                                 inspection sight glasses, direct-drive plug fan with VFD, and chilled water coil with
                                 motorized Belimo 3-way modulating valve.
  - indoor_hygienic_cleanroom_ahu: 3400 x 1600 x 1950 mm sanitary cleanroom pharmaceutical AHU with polished stainless
                                   coved interior, dual-stage filtration (MERV 13 bag filter + HEPA terminal frame with
                                   Dwyer Magnehelic DP gauges), sloped stainless drain pan, and UV-C germicidal lamp bank.
  - compact_ceiling_suspended_ahu: 2400 x 1200 x 650 mm low-profile ceiling-hung horizontal AHU with bottom hinged filter
                                   access doors, dual forward-curved DIDW centrifugal blowers, DX cooling coil connections,
                                   supply air plenum box with canvas flexible duct connector, and threaded suspension brackets.

Real dimensions:
  - modular_outdoor_rooftop_ahu: ~3800 x 1800 x 2100 mm (base chassis).
  - indoor_hygienic_cleanroom_ahu: ~3400 x 1600 x 1950 mm.
  - compact_ceiling_suspended_ahu: ~2400 x 1200 x 650 mm.
  - Daikin / Carrier WeatherMaker / FläktGroup / Trox / Systemair standards.

Origin: (0, 0, 0) at floor centre. Front (access door side) faces -Y.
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
    # Casings & Metals
    m_ral7035 = std._principled("casing_ral7035", S("#C8CCCE"), rough=0.38, noise=0.03)
    m_frame_alu = std._principled("pentapost_aluminium", S("#A8ACB0"), rough=0.25, metal=0.9, noise=0.04)
    m_base_channel = std._principled("structural_channel_steel", S("#282C30"), rough=0.55, metal=0.7)
    m_stainless_clean = std._principled("stainless_cleanroom_316", S("#D5D8DC"), rough=0.14, metal=1.0, noise=0.02)
    m_galvanized = std.M("galvanized")
    m_chrome = std.M("chrome")
    m_copper = std.M("copper")
    m_brass = std.M("brass")

    # Actuators & Components
    m_belimo_orange = std._principled("belimo_actuator_orange", S("#E65100"), rough=0.30)
    m_insul_black = std._principled("armaflex_insulation_black", S("#1A1B1C"), rough=0.65, noise=0.06)
    m_canvas_grey = std._principled("canvas_flexible_collar", S("#4A4E52"), rough=0.85, noise=0.08)
    m_hepa_blue = std._principled("hepa_filter_frame_blue", S("#0D47A1"), rough=0.40)
    m_filter_media = std._principled("filter_media_white", S("#E0E2E5"), rough=0.70)
    m_uvc_lamp = std._principled("uvc_germicidal_lamp", S("#7C4DFF"), rough=0.2, emis=S("#651FFF"), emis_s=3.5)

    # Displays, Gauges & Glass
    m_sight_glass = std._principled("inspection_sight_glass", S("#80B0D0"), rough=0.05, trans=0.85, ior=1.50)
    m_gauge_dial = std._principled("magnehelic_gauge_dial", S("#FFFFFF"), rough=0.30)
    m_gauge_bezel = std._principled("magnehelic_bezel_chrome", S("#E0E0E0"), rough=0.10, metal=1.0)
    m_vfd_screen = std._principled("vfd_display_matrix", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=2.5)
    m_rubber_black = std.M("rubber")

    return dict(
        ral7035=m_ral7035,
        frame_alu=m_frame_alu,
        base_channel=m_base_channel,
        stainless_clean=m_stainless_clean,
        galvanized=m_galvanized,
        chrome=m_chrome,
        copper=m_copper,
        brass=m_brass,
        belimo_orange=m_belimo_orange,
        insul_black=m_insul_black,
        canvas_grey=m_canvas_grey,
        hepa_blue=m_hepa_blue,
        filter_media=m_filter_media,
        uvc_lamp=m_uvc_lamp,
        sight_glass=m_sight_glass,
        gauge_dial=m_gauge_dial,
        gauge_bezel=m_gauge_bezel,
        vfd_screen=m_vfd_screen,
        rubber_black=m_rubber_black,
    )

# ---------------------------------------------------------------- Variant 1: modular_outdoor_rooftop_ahu
def build_outdoor_rooftop_ahu(x_offset, M):
    root = std.root("ahu__modular_outdoor_rooftop_ahu", loc=(x_offset, 0, 0))

    # Real dimensions: 3.80 m wide, 1.80 m deep, 2.10 m body height (+ base channel & rain hood = 2.35 m total).
    # 4 Modular Sections: Fresh Air/Mixing, Filter/Coil, Fan/Motor, Supply Discharge Plenum.

    # 1. Structural Steel Base Channel Frame (UNP 140 / 140 mm channel) with Lifting Lugs
    std.rbox("base_skid_frame", (3.82, 1.82, 0.140), (0, 0, 0.070), mat=M["base_channel"], parent=root, bev=0.006)
    # Heavy crane lifting lugs at 4 corners
    for lx in (-1.85, 1.85):
        for ly in (-0.85, 0.85):
            std.rbox(f"lifting_lug_{lx}_{ly}", (0.040, 0.120, 0.100), (lx, ly, 0.120), mat=M["base_channel"], parent=root, bev=0.004)
            cyl_axis(f"lifting_hole_{lx}_{ly}", 0.022, 0.045, (lx, ly, 0.120), M["base_channel"], root, axis="X", verts=16)

    # 2. Pentapost Aluminium Extrusion Framework (50 mm thermal break profiles)
    # Main outer casing box (3.80 x 1.80 x 1.95 m at Z = 1.115 m)
    std.rbox("ahu_casing_main", (3.80, 1.80, 1.950), (0, 0, 1.115), mat=M["ral7035"], parent=root, bev=0.008)
    # Pentapost corner extrusions and intermediate section pillars
    for px in (-1.90, -0.95, 0.0, 0.95, 1.90):
        std.rbox(f"pentapost_vert_f_{px}", (0.060, 0.060, 1.960), (px, -0.900, 1.115), mat=M["frame_alu"], parent=root, bev=0.003)
        std.rbox(f"pentapost_vert_b_{px}", (0.060, 0.060, 1.960), (px, 0.900, 1.115), mat=M["frame_alu"], parent=root, bev=0.003)

    # 3. Weatherproof Standing-Seam Sloped Rain Hood (Z = 2.09 to 2.25 m)
    # Sloped roof canopy overhanging AHU by 100 mm on all sides
    std.rbox("rain_hood_sloped", (4.02, 2.02, 0.080), (0, 0, 2.130), mat=M["ral7035"], parent=root, bev=0.006, rot=(math.radians(2), 0, 0))
    # Standing seams running across the roof panels
    for sx in range(9):
        rx = -1.80 + sx * 0.45
        std.rbox(f"standing_seam_{sx}", (0.020, 2.00, 0.035), (rx, 0, 2.180), mat=M["frame_alu"], parent=root, bev=0.002)

    # 4. Section 1 (Far Left, X = -1.42 m): Fresh Air Intake Louvres with Bird Screen
    # Outdoor weatherproof aluminium louvre blades angled at 45°
    std.rbox("intake_louvre_frame", (0.80, 0.050, 1.600), (-1.42, -0.910, 1.120), mat=M["frame_alu"], parent=root, bev=0.004)
    for li in range(14):
        lz = 0.40 + li * 0.110
        std.rbox(f"louvre_blade_{li}", (0.76, 0.080, 0.015), (-1.42, -0.920, lz), mat=M["frame_alu"], parent=root, bev=0.002, rot=(math.radians(-45), 0, 0))
    # Galvanized wire mesh bird screen behind louvres
    std.rbox("bird_screen_mesh", (0.78, 0.008, 1.560), (-1.42, -0.875, 1.120), mat=M["galvanized"], parent=root)

    # 5. Access Doors (Front Side, Y = -0.90 m) for Filter, Fan, and Coil Sections
    for di, (dx, label) in enumerate(((-0.475, "coil_door"), (0.475, "fan_door"), (1.425, "discharge_door"))):
        # Double-skin insulated door panel with rubber perimeter compression gasket
        std.rbox(f"access_door_{label}", (0.86, 0.040, 1.800), (dx, -0.910, 1.115), mat=M["ral7035"], parent=root, bev=0.005)
        # Heavy-duty black nylon / stainless compression quarter-turn latch handles
        for hz in (0.600, 1.600):
            std.rbox(f"door_handle_base_{label}_{hz}", (0.035, 0.030, 0.090), (dx + 0.38, -0.935, hz), mat=M["rubber_black"], parent=root, bev=0.002)
            cyl_axis(f"door_handle_lever_{label}_{hz}", 0.010, 0.140, (dx + 0.38, -0.955, hz), M["chrome"], root, axis="Z", verts=14)
        # Circular double-glazed inspection sight glass window (Ø220 mm)
        cyl_axis(f"sight_glass_bezel_{label}", 0.120, 0.020, (dx, -0.930, 1.350), M["frame_alu"], root, axis="Y", verts=24, bev=0.002)
        cyl_axis(f"sight_glass_pane_{label}", 0.100, 0.012, (dx, -0.932, 1.350), M["sight_glass"], root, axis="Y", verts=22)

    # 6. Direct-Drive Backward-Curved Plug Fan with VFD Inverter Motor (Fan Section X = 0.475 m)
    # Direct-drive fan impeller wheel inside casing (visible through sight glass)
    cyl_axis("plug_fan_wheel", 0.380, 0.280, (0.475, 0, 1.115), M["galvanized"], root, axis="Y", verts=32, bev=0.004)
    cyl_axis("fan_motor_body", 0.160, 0.380, (0.475, 0.420, 1.115), M["base_channel"], root, axis="Y", verts=24, bev=0.003)
    # External VFD Inverter controller mounted on front casing (X = 0.475, Z = 0.70 m)
    std.rbox("vfd_inverter_cabinet", (0.24, 0.120, 0.320), (0.475, -0.960, 0.700), mat=M["base_channel"], parent=root, bev=0.003)
    std.rbox("vfd_display", (0.10, 0.008, 0.060), (0.475, -1.025, 0.760), mat=M["vfd_screen"], parent=root)

    # 7. Chilled Water Coil Header & Motorized Belimo Modulating Valve (X = -0.475 m, Rear/Side)
    # Insulated chilled water supply and return pipe drops (DN65)
    cyl_axis("chw_supply_drop", 0.040, 0.950, (-0.475, 0.980, 1.250), M["insul_black"], root, axis="Z", verts=18)
    cyl_axis("chw_return_drop", 0.040, 0.950, (-0.300, 0.980, 1.250), M["insul_black"], root, axis="Z", verts=18)
    # Belimo 3-way motorized modulating valve assembly (actuator in safety orange)
    cyl_axis("belimo_valve_body", 0.055, 0.160, (-0.300, 0.980, 1.550), M["base_channel"], root, axis="X", verts=18)
    std.rbox("belimo_actuator_box", (0.120, 0.140, 0.180), (-0.300, 1.080, 1.620), mat=M["belimo_orange"], parent=root, bev=0.004)
    cyl_axis("belimo_manual_override", 0.018, 0.025, (-0.300, 1.160, 1.620), M["rubber_black"], root, axis="Y", verts=14)

    # 8. Supply Air Discharge Duct Collar (Far Right, X = 1.90 m)
    std.rbox("discharge_duct_collar", (0.120, 1.200, 1.200), (1.92, 0, 1.115), mat=M["frame_alu"], parent=root, bev=0.004)
    # Canvas flexible duct vibration isolation collar
    std.rbox("canvas_flex_collar", (0.100, 1.160, 1.160), (2.02, 0, 1.115), mat=M["canvas_grey"], parent=root, bev=0.002)

    # Utility & Hydronic Ports
    p_chw_in = bpy.data.objects.new("PORT_water_chilled_in", None)
    p_chw_in.empty_display_type = "PLAIN_AXES"
    p_chw_in.location = (-0.475, 0.980, 0.750)
    std._link(p_chw_in, root)

    p_chw_out = bpy.data.objects.new("PORT_water_chilled_out", None)
    p_chw_out.empty_display_type = "PLAIN_AXES"
    p_chw_out.location = (-0.300, 0.980, 0.750)
    std._link(p_chw_out, root)

    p_drn = bpy.data.objects.new("PORT_drain_condensate", None)
    p_drn.empty_display_type = "PLAIN_AXES"
    p_drn.location = (-0.475, -0.920, 0.180)
    std._link(p_drn, root)

    p_pwr = bpy.data.objects.new("PORT_power_3ph", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.475, -0.960, 0.450)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: indoor_hygienic_cleanroom_ahu
def build_cleanroom_ahu(x_offset, M):
    root = std.root("ahu__indoor_hygienic_cleanroom_ahu", loc=(x_offset, 0, 0))

    # Real dimensions: 3.40 m wide, 1.60 m deep, 1.95 m total height (EN 1886 / DIN 1946 compliant).
    # Hygienic cleanroom design: polished 316 stainless interior, smooth exterior, Magnehelic gauges, UV-C lamps.

    # 1. Stainless Steel Sanitary Tubular Legs with Flanged Plinth (6 legs)
    for lx in (-1.55, 0.0, 1.55):
        for ly in (-0.70, 0.70):
            cyl_axis(f"clean_leg_{lx}_{ly}", 0.035, 0.180, (lx, ly, 0.090), M["stainless_clean"], root, verts=18, bev=0.002)
            cyl_axis(f"clean_foot_{lx}_{ly}", 0.055, 0.020, (lx, ly, 0.010), M["stainless_clean"], root, verts=20, bev=0.002)

    # 2. Seamless Double-Skin Stainless Cleanroom Casing (3.40 x 1.60 x 1.75 m at Z = 1.055 m)
    std.rbox("cleanroom_casing_main", (3.40, 1.60, 1.750), (0, 0, 1.055), mat=M["stainless_clean"], parent=root, bev=0.008)
    # Flush sanitary perimeter panel joints (smooth non-retentive surface)
    for px in (-0.85, 0.0, 0.85):
        std.rbox(f"flush_panel_seam_{px}", (0.015, 1.610, 1.760), (px, 0, 1.055), mat=M["frame_alu"], parent=root)

    # 3. Sanitary Flush Inspection Doors with Recessed Quarter-Turn Latches
    for di, (dx, label) in enumerate(((-1.15, "prefilter"), (-0.30, "coil_uvc"), (0.55, "fan"), (1.30, "hepa"))):
        std.rbox(f"clean_door_{label}", (0.75, 0.030, 1.600), (dx, -0.810, 1.055), mat=M["stainless_clean"], parent=root, bev=0.004)
        # Recessed flush stainless twist latches
        for hz in (0.550, 1.550):
            cyl_axis(f"flush_latch_{label}_{hz}", 0.022, 0.010, (dx + 0.32, -0.825, hz), M["chrome"], root, axis="Y", verts=18)
            std.rbox(f"flush_lever_{label}_{hz}", (0.008, 0.014, 0.060), (dx + 0.32, -0.832, hz), mat=M["stainless_clean"], parent=root, bev=0.001)

    # 4. Dwyer Magnehelic Differential Pressure Gauges (Mounted on exterior front fascia)
    # Monitors Pre-Filter, Secondary Bag Filter, and Terminal HEPA Filter bank
    for gi, (gx, label) in enumerate(((-1.15, "mag_pre"), (-0.30, "mag_bag"), (1.30, "mag_hepa"))):
        # Round chrome gauge bezel (Ø114 mm)
        cyl_axis(f"gauge_bezel_{gi}", 0.057, 0.025, (gx, -0.825, 1.650), M["gauge_bezel"], root, axis="Y", verts=24, bev=0.002)
        # White gauge dial with pointer needle
        cyl_axis(f"gauge_face_{gi}", 0.050, 0.005, (gx, -0.836, 1.650), M["gauge_dial"], root, axis="Y", verts=22)
        std.rbox(f"gauge_needle_{gi}", (0.003, 0.005, 0.035), (gx, -0.839, 1.655), mat=M["rubber_black"], parent=root)
        # High and low copper/vinyl pressure sensing tubes leading into casing
        cyl_axis(f"sensing_tube_hi_{gi}", 0.004, 0.120, (gx - 0.025, -0.810, 1.580), M["copper"], root, axis="Z", verts=10)
        cyl_axis(f"sensing_tube_lo_{gi}", 0.004, 0.120, (gx + 0.025, -0.810, 1.580), M["copper"], root, axis="Z", verts=10)

    # 5. Dual-Stage Filtration Internal Modules:
    # A) MERV 13 Bag Filter Frame (X = -1.15 m, visible internal rack)
    std.rbox("bag_filter_frame", (0.080, 1.480, 1.580), (-1.15, 0, 1.055), mat=M["frame_alu"], parent=root, bev=0.002)
    for bi in range(6):
        by = -0.55 + bi * 0.220
        std.rbox(f"filter_bag_{bi}", (0.350, 0.180, 1.520), (-0.95, by, 1.055), mat=M["filter_media"], parent=root, bev=0.010)

    # B) Terminal HEPA Filter Holding Frame (X = 1.30 m)
    std.rbox("hepa_holding_frame", (0.120, 1.480, 1.580), (1.30, 0, 1.055), mat=M["hepa_blue"], parent=root, bev=0.003)
    # Pleated mini-pleat HEPA filter cell
    std.rbox("hepa_filter_pack", (0.090, 1.420, 1.520), (1.30, 0, 1.055), mat=M["filter_media"], parent=root, bev=0.002)

    # 6. UV-C Germicidal Disinfection Lamp Bank (X = -0.30 m, coil discharge zone)
    # Stainless lamp fixture rack with 4 vertical UV-C quartz lamps emitting 254 nm germicidal blue
    std.rbox("uvc_rack_top", (0.040, 1.400, 0.040), (-0.30, 0, 1.700), mat=M["stainless_clean"], parent=root)
    std.rbox("uvc_rack_btm", (0.040, 1.400, 0.040), (-0.30, 0, 0.400), mat=M["stainless_clean"], parent=root)
    for ui in range(4):
        uy = -0.45 + ui * 0.300
        cyl_axis(f"uvc_lamp_tube_{ui}", 0.014, 1.250, (-0.30, uy, 1.050), M["uvc_lamp"], root, axis="Z", verts=16)

    # 7. Deep Multi-Directional Sloped Stainless Condensate Drain Pan (Z = 0.22 m)
    std.rbox("sloped_drain_pan", (1.200, 1.500, 0.060), (-0.30, 0, 0.220), mat=M["stainless_clean"], parent=root, bev=0.004)
    cyl_axis("clean_condensate_drain", 0.024, 0.160, (-0.30, -0.780, 0.180), M["stainless_clean"], root, axis="Y", verts=16)

    # 8. Cleanroom Supply & Return Air Flanges
    std.rbox("clean_intake_flange", (0.080, 1.200, 1.200), (-1.72, 0, 1.055), mat=M["stainless_clean"], parent=root, bev=0.003)
    std.rbox("clean_discharge_flange", (0.080, 1.200, 1.200), (1.72, 0, 1.055), mat=M["stainless_clean"], parent=root, bev=0.003)

    # Utility Ports
    p_drn = bpy.data.objects.new("PORT_drain_condensate", None)
    p_drn.empty_display_type = "PLAIN_AXES"
    p_drn.location = (-0.30, -0.85, 0.18)
    std._link(p_drn, root)

    p_pwr = bpy.data.objects.new("PORT_power_cleanroom", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.55, -0.82, 0.35)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 3: compact_ceiling_suspended_ahu
def build_ceiling_suspended_ahu(x_offset, M):
    root = std.root("ahu__compact_ceiling_suspended_ahu", loc=(x_offset, 0, 0))

    # Real dimensions: 2.40 m wide, 1.20 m deep, 0.65 m low-profile height.
    # Ceiling suspended: threaded suspension rods with anti-vibration spring/rubber hangers.

    # 1. 4 Threaded Ceiling Suspension Rods with Vibration Isolators
    for rx in (-1.15, 1.15):
        for ry in (-0.55, 0.55):
            # M12 threaded suspension rod rising towards ceiling (Z = 0.65 to 1.35 m)
            cyl_axis(f"suspension_rod_{rx}_{ry}", 0.008, 0.700, (rx, ry, 1.000), M["galvanized"], root, axis="Z", verts=12)
            # Neoprene / rubber anti-vibration hanger isolator bracket
            std.rbox(f"vib_isolator_{rx}_{ry}", (0.070, 0.070, 0.080), (rx, ry, 0.660), mat=M["rubber_black"], parent=root, bev=0.002)
            cyl_axis(f"isolator_washer_{rx}_{ry}", 0.024, 0.010, (rx, ry, 0.705), M["galvanized"], root, axis="Z", verts=14)

    # 2. Low-Profile Galvanized / Powder-Coated Casing (2.40 x 1.20 x 0.65 m at Z = 0.325 m)
    std.rbox("compact_casing_main", (2.40, 1.20, 0.650), (0, 0, 0.325), mat=M["ral7035"], parent=root, bev=0.005)
    # Bottom-hinged quick-release filter access door panels (drop down for maintenance)
    std.rbox("bottom_filter_door_l", (1.05, 1.12, 0.025), (-0.55, 0, 0.010), mat=M["frame_alu"], parent=root, bev=0.002)
    std.rbox("bottom_filter_door_r", (1.05, 1.12, 0.025), (0.55, 0, 0.010), mat=M["frame_alu"], parent=root, bev=0.002)
    # Quick-release cam latches on bottom doors
    for qx in (-0.95, -0.15, 0.15, 0.95):
        cyl_axis(f"bottom_latch_{qx}", 0.016, 0.012, (qx, -0.520, 0.000), M["chrome"], root, axis="Z", verts=14)

    # 3. Dual Forward-Curved DIDW Centrifugal Blowers (inside casing, visible at supply discharge)
    for fi, fx in enumerate((-0.35, 0.35)):
        # Double-Inlet Double-Width scroll housing
        std.rbox(f"didw_scroll_{fi}", (0.360, 0.420, 0.480), (fx, -0.10, 0.325), mat=M["galvanized"], parent=root, bev=0.008)
        cyl_axis(f"didw_shaft_{fi}", 0.014, 0.440, (fx, -0.10, 0.325), M["chrome"], root, axis="Y", verts=14)
        # Direct-drive external rotor motor mounted between fans
        cyl_axis("compact_fan_motor", 0.090, 0.220, (0.0, -0.10, 0.325), M["base_channel"], root, axis="X", verts=18)

    # 4. Direct Expansion (DX) Refrigerant Cooling Coil Connections (side wall, X = -1.20 m)
    # Copper liquid line (3/8") and suction line (7/8") with brass service valves
    cyl_axis("dx_suction_line", 0.016, 0.220, (-1.22, 0.180, 0.420), M["insul_black"], root, axis="X", verts=14)
    cyl_axis("dx_liquid_line", 0.010, 0.220, (-1.22, 0.180, 0.250), M["copper"], root, axis="X", verts=14)
    cyl_axis("dx_service_valve_suction", 0.020, 0.045, (-1.30, 0.180, 0.420), M["brass"], root, axis="Z", verts=14)
    cyl_axis("dx_service_valve_liquid", 0.015, 0.040, (-1.30, 0.180, 0.250), M["brass"], root, axis="Z", verts=14)

    # Condensate drain spigot with integrated P-trap
    cyl_axis("compact_drain_spigot", 0.018, 0.120, (-1.22, -0.350, 0.100), M["galvanized"], root, axis="X", verts=14)

    # 5. Supply Air Discharge Plenum Box with Canvas Flexible Duct Collar (Front, Y = -0.60 m)
    std.rbox("supply_plenum_box", (1.800, 0.120, 0.450), (0, -0.650, 0.325), mat=M["frame_alu"], parent=root, bev=0.003)
    # Heavy grey canvas flexible duct connector
    std.rbox("supply_canvas_flex", (1.760, 0.100, 0.420), (0, -0.740, 0.325), mat=M["canvas_grey"], parent=root, bev=0.002)

    # 6. Return Air Intake Spigot (Rear, Y = +0.60 m)
    std.rbox("return_air_flange", (2.100, 0.080, 0.480), (0, 0.630, 0.325), mat=M["frame_alu"], parent=root, bev=0.003)

    # Utility Ports
    p_dx_in = bpy.data.objects.new("PORT_dx_liquid_in", None)
    p_dx_in.empty_display_type = "PLAIN_AXES"
    p_dx_in.location = (-1.25, 0.180, 0.250)
    std._link(p_dx_in, root)

    p_dx_out = bpy.data.objects.new("PORT_dx_suction_out", None)
    p_dx_out.empty_display_type = "PLAIN_AXES"
    p_dx_out.location = (-1.25, 0.180, 0.420)
    std._link(p_dx_out, root)

    p_drn = bpy.data.objects.new("PORT_drain_condensate", None)
    p_drn.empty_display_type = "PLAIN_AXES"
    p_drn.location = (-1.25, -0.350, 0.100)
    std._link(p_drn, root)

    p_pwr = bpy.data.objects.new("PORT_power_1ph", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (1.20, 0.0, 0.325)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building ahu (3 variants)...")
    r_rooftop  = build_outdoor_rooftop_ahu(0.0, M)
    r_clean    = build_cleanroom_ahu(4.4, M)
    r_ceiling  = build_ceiling_suspended_ahu(8.0, M)
    roots = [r_rooftop, r_clean, r_ceiling]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total ahu tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("ahu", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.45)
    elapsed = time.time() - t0
    print(f"FINISHED ahu: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
