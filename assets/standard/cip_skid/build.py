"""AVITOR Standard Kit: cip_skid (Tier 4 / Film 04: Factory Pack, asset #58).
Industrial Clean-In-Place (CIP) automated skid systems for food, beverage, dairy, and pharmaceutical plants.

Variants:
  - automated_3tank: 3-tank commercial automated CIP skid (Caustic, Acid, Fresh Water) on heavy 304 stainless box-tube
                     frame with dual centrifugal pumps, plate heat exchanger, pneumatic butterfly valve manifold,
                     flowmeter, conductivity sensor, and NEMA 4X touch HMI panel with status beacon stack.
  - compact_dual_tank: Compact 2-tank mobile CIP skid (Alkaline wash + Final rinse) on heavy swivel caster chassis,
                       single shrouded centrifugal pump, electric immersion heater flange, and compact touch control console.
  - central_pharma_skid: High-purity biopharmaceutical CIP system (ASME BPE compliant) with dual electropolished 316L
                         insulated tanks, sanitary pneumatic diaphragm valve cluster, orbital-welded piping, double-seal
                         hygienic pumps, double-tube-sheet sanitary heat exchanger, and cleanroom flush control cabinet.

Real dimensions:
  - automated_3tank: ~3200 x 1400 x 2200 mm.
  - compact_dual_tank: ~2300 x 1250 x 2050 mm.
  - central_pharma_skid: ~3100 x 1400 x 2250 mm.
  - Alfa Laval / SPX Flow / Tetra Pak / Central Ohio Fabrication (COF) CIP Skid standards.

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

def dished_head(name, r, h, loc, mat=None, parent=None, inverted=False, rot=None, seg_u=32, seg_v=14):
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

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Stainless Steel variants
    m_ss_satin = std._principled("stainless_304_skid", S("#D2D6DA"), rough=0.22, metal=1.0, noise=0.03)
    m_ss_mirror = std._principled("stainless_316L_pharma", S("#E8ECF0"), rough=0.06, metal=1.0, noise=0.01)
    m_ss_clad = std._principled("stainless_tank_insulation", S("#DCE0E4"), rough=0.18, metal=0.98, noise=0.02)

    # Machine Components & Actuators
    m_pump_blue = std._principled("pump_motor_blue", S("#16528E"), rough=0.32, noise=0.04)
    m_actuator_silver = std._principled("valve_actuator_silver", S("#BFC4C8"), rough=0.24, metal=0.9)
    m_actuator_pharma = std._principled("valve_actuator_pharma_white", S("#E8EBEF"), rough=0.25)
    m_cast_dark = std._principled("cast_machine_frame", S("#282A2E"), rough=0.55, metal=0.8, noise=0.06)

    # Sensors, HMI & Lights
    m_hmi_screen = std._principled("hmi_touchscreen_active", (0.08, 0.45, 0.85), rough=0.1, emis=(0.08, 0.45, 0.85), emis_s=10.0)
    m_hmi_bezel = std._principled("hmi_bezel_dark", S("#1C1E20"), rough=0.35)
    m_light_green = std._principled("beacon_green", (0.1, 1.0, 0.2), rough=0.1, emis=(0.1, 1.0, 0.2), emis_s=18.0)
    m_light_amber = std._principled("beacon_amber", (1.0, 0.7, 0.05), rough=0.1, emis=(1.0, 0.7, 0.05), emis_s=18.0)
    m_light_red = std._principled("beacon_red", (1.0, 0.1, 0.1), rough=0.1, emis=(1.0, 0.1, 0.1), emis_s=18.0)
    m_estop = std._principled("estop_mushroom_red", S("#CC1414"), rough=0.3)
    m_flow_disp = std._principled("flowmeter_display", (0.05, 0.8, 0.5), rough=0.1, emis=(0.05, 0.8, 0.5), emis_s=8.0)

    return dict(
        ss_satin=m_ss_satin,
        ss_mirror=m_ss_mirror,
        ss_clad=m_ss_clad,
        pump_blue=m_pump_blue,
        actuator_silver=m_actuator_silver,
        actuator_pharma=m_actuator_pharma,
        cast_dark=m_cast_dark,
        hmi_screen=m_hmi_screen,
        hmi_bezel=m_hmi_bezel,
        light_green=m_light_green,
        light_amber=m_light_amber,
        light_red=m_light_red,
        estop=m_estop,
        flow_disp=m_flow_disp,
    )

# ---------------------------------------------------------------- Variant 1: Automated 3-Tank CIP Skid
def build_automated_3tank(x_off, M):
    root = std.root("cip_skid__automated_3tank", loc=(x_off, 0, 0))

    # 1. Structural Stainless Skid Base Frame: 3200 x 1350 x 100 mm (Z = 0.050 to 0.150 m)
    # 80x80 mm 304 stainless box tube perimeter members
    # Front & back longitudinal rails
    std.rbox("skid_rail_front", (3.200, 0.080, 0.080), (0, -1.280, 0.090), mat=M["ss_satin"], parent=root, bev=0.003)
    std.rbox("skid_rail_back", (3.200, 0.080, 0.080), (0, -0.040, 0.090), mat=M["ss_satin"], parent=root, bev=0.003)
    # Cross members (5 cross ribs across skid)
    for cx in (-1.560, -0.780, 0.0, 0.780, 1.560):
        std.rbox(f"skid_cross_{cx}", (0.080, 1.160, 0.080), (cx, -0.660, 0.090), mat=M["ss_satin"], parent=root, bev=0.003)
    # 6 Heavy vibration-damping leveling machine feet (Ø110 x 50 mm at Z = 0.025 m)
    for fx in (-1.500, 0.0, 1.500):
        for fy in (-1.250, -0.070):
            cyl_axis(f"skid_foot_{fx}_{fy}", 0.055, 0.050, (fx, fy, 0.025), M["ss_satin"], root, axis="Z", verts=20, bev=0.004)

    # 2. 3 Vertical Insulated Stainless Tanks (Caustic, Acid, Fresh Water)
    # Positioned along rear of skid (Y = -0.420 m) at X = -0.900 m (Caustic), 0.000 m (Acid), +0.900 m (Rinse)
    # Tank dimensions: Ø740 mm (R = 0.370 m), shell height 1400 mm, total height ~1850 mm
    tank_names = [(-0.900, "caustic", "CAUSTIC WASH"), (0.000, "acid", "ACID WASH"), (0.900, "rinse", "FRESH RINSE")]
    for tx, tname, tlabel in tank_names:
        # Tank support legs (4 legs per tank)
        for ai in range(4):
            ang = ai * (math.pi / 2.0) + (math.pi / 4.0)
            lx = tx + 0.320 * math.cos(ang)
            ly = -0.420 + 0.320 * math.sin(ang)
            cyl_axis(f"tank_{tname}_leg_{ai}", 0.025, 0.320, (lx, ly, 0.280), M["ss_satin"], root, axis="Z", verts=16, bev=0.002)

        # Inverted bottom dished head (Z = 0.440 to 0.320 m)
        dished_head(f"tank_{tname}_head_bot", 0.370, 0.120, (tx, -0.420, 0.440), M["ss_clad"], root, inverted=True, seg_u=32, seg_v=12)
        # Main insulated stainless shell (height 1300 mm, Z = 0.440 to 1.740 m)
        cyl_axis(f"tank_{tname}_shell", 0.370, 1.300, (tx, -0.420, 1.090), M["ss_clad"], root, axis="Z", verts=36, bev=0.004)
        # Top dished head (Z = 1.740 to 1.860 m)
        dished_head(f"tank_{tname}_head_top", 0.370, 0.120, (tx, -0.420, 1.740), M["ss_clad"], root, inverted=False, seg_u=32, seg_v=12)

        # Top inspection manway (Ø300 mm with clamp)
        cyl_axis(f"tank_{tname}_manway", 0.150, 0.050, (tx, -0.420, 1.870), M["ss_satin"], root, axis="Z", verts=24, bev=0.002)
        # Top air breather / vent filter
        cyl_axis(f"tank_{tname}_vent", 0.035, 0.140, (tx + 0.200, -0.420, 1.880), M["ss_mirror"], root, axis="Z", verts=16, bev=0.002)
        # Bottom drain pipe
        cyl_axis(f"tank_{tname}_drain", 0.025, 0.150, (tx, -0.420, 0.240), M["ss_mirror"], root, axis="Z", verts=16)

    # 3. Dual Centrifugal Pumps (Supply Pump & Return/Scavenge Pump)
    # Located in front equipment zone (Y = -1.020 m) at X = -0.750 m and X = -0.150 m
    for px, pname in ((-0.750, "supply_pump"), (-0.150, "return_pump")):
        # Pump base pedestal
        std.rbox(f"{pname}_pedestal", (0.240, 0.420, 0.060), (px, -1.020, 0.160), mat=M["ss_satin"], parent=root, bev=0.002)
        # Stainless centrifugal volute casing (Ø240 x 90 mm)
        cyl_axis(f"{pname}_volute", 0.120, 0.090, (px, -1.120, 0.290), M["ss_mirror"], root, axis="Y", verts=28, bev=0.003)
        # Suction nozzle (front facing -Y) and discharge nozzle (pointing up +Z)
        cyl_axis(f"{pname}_suction", 0.032, 0.080, (px, -1.180, 0.290), M["ss_mirror"], root, axis="Y", verts=20)
        cyl_axis(f"{pname}_discharge", 0.028, 0.120, (px, -1.120, 0.380), M["ss_mirror"], root, axis="Z", verts=20)
        # Electric motor drive (industrial blue enamel: Ø160 x 280 mm)
        cyl_axis(f"{pname}_motor", 0.080, 0.280, (px, -0.920, 0.290), M["pump_blue"], root, axis="Y", verts=24, bev=0.004)
        # Terminal box
        std.rbox(f"{pname}_terminal", (0.070, 0.080, 0.060), (px, -0.920, 0.390), mat=M["pump_blue"], parent=root, bev=0.002)

    # 4. Plate Heat Exchanger (PHE): Alfa Laval style multi-plate pasteurization/heating unit
    # Located at X = 0.550 m, Y = -1.020 m (size ~350 x 500 x 850 mm, Z = 0.150 to 1.000 m)
    # Heavy front fixed frame plate in dark machine finish
    std.rbox("phe_fixed_plate", (0.035, 0.320, 0.750), (0.420, -1.020, 0.530), mat=M["cast_dark"], parent=root, bev=0.004)
    # Rear movable pressure plate
    std.rbox("phe_pressure_plate", (0.035, 0.320, 0.750), (0.680, -1.020, 0.530), mat=M["cast_dark"], parent=root, bev=0.004)
    # Corrugated stainless plate pack clamped between plates (225 mm thick)
    std.rbox("phe_plate_pack", (0.225, 0.300, 0.720), (0.550, -1.020, 0.530), mat=M["ss_satin"], parent=root, bev=0.002)
    # Top & bottom guide bars
    cyl_axis("phe_top_guide_bar", 0.015, 0.400, (0.550, -1.020, 0.920), M["ss_satin"], root, axis="X", verts=16)
    cyl_axis("phe_bot_guide_bar", 0.015, 0.400, (0.550, -1.020, 0.160), M["ss_satin"], root, axis="X", verts=16)
    # Clamping tie bolts with brass nuts
    for bz in (0.320, 0.740):
        cyl_axis(f"phe_tie_bolt_{bz}", 0.009, 0.380, (0.550, -0.880, bz), M["ss_satin"], root, axis="X", verts=12)
        cyl_axis(f"phe_tie_bolt_F_{bz}", 0.009, 0.380, (0.550, -1.160, bz), M["ss_satin"], root, axis="X", verts=12)

    # 5. Pneumatic Butterfly Valve Manifold & Sanitary Piping Matrix
    # Horizontal supply and return headers running along X at Z = 0.550 m and Z = 0.750 m (length 2400 mm)
    cyl_axis("manifold_pipe_lower", 0.025, 2.400, (0.000, -0.750, 0.550), M["ss_mirror"], root, axis="X", verts=24)
    cyl_axis("manifold_pipe_upper", 0.025, 2.400, (0.000, -0.750, 0.750), M["ss_mirror"], root, axis="X", verts=24)

    # 6 Pneumatic Valve Actuators along the manifold (stainless cylindrical actuator heads with indicator domes)
    for vi, vx in enumerate((-1.050, -0.650, -0.250, 0.150, 0.550, 0.950)):
        # Valve tee body
        cyl_axis(f"valve_body_{vi}", 0.038, 0.080, (vx, -0.750, 0.650), M["ss_mirror"], root, axis="Z", verts=20)
        # Actuator cylindrical head (Ø70 x 130 mm at Z = 0.780 m)
        cyl_axis(f"valve_actuator_{vi}", 0.035, 0.130, (vx, -0.750, 0.780), M["actuator_silver"], root, axis="Z", verts=24, bev=0.002)
        # Top yellow/red position indicator dome
        cyl_axis(f"valve_indicator_{vi}", 0.015, 0.020, (vx, -0.750, 0.855), M["light_amber"], root, axis="Z", verts=16)

    # In-Line Electromagnetic Flowmeter (Endress+Hauser Promag style at X = -0.450 m, Z = 0.550 m)
    cyl_axis("flowmeter_flange_L", 0.045, 0.015, (-0.510, -0.750, 0.550), M["ss_mirror"], root, axis="X", verts=20)
    cyl_axis("flowmeter_flange_R", 0.045, 0.015, (-0.390, -0.750, 0.550), M["ss_mirror"], root, axis="X", verts=20)
    std.rbox("flowmeter_transmitter_head", (0.090, 0.090, 0.120), (-0.450, -0.750, 0.650), mat=M["pump_blue"], parent=root, bev=0.004)
    # Digital LCD display window
    std.rbox("flowmeter_lcd", (0.004, 0.060, 0.040), (-0.450, -0.796, 0.650), mat=M["flow_disp"], parent=root)

    # 6. Main Electrical & Automation Control Cabinet (NEMA 4X / IP66 Stainless Enclosure)
    # Mounted at right front corner: X = 1.300 m, Y = -1.050 m, Z = 0.700 to 1.850 m (size: 450 x 300 x 850 mm)
    # Support stanchion columns from skid frame
    cyl_axis("hmi_stanchion_L", 0.025, 0.600, (1.180, -1.050, 0.400), M["ss_satin"], root, axis="Z", verts=16)
    cyl_axis("hmi_stanchion_R", 0.025, 0.600, (1.420, -1.050, 0.400), M["ss_satin"], root, axis="Z", verts=16)

    # 304 Stainless enclosure body
    std.rbox("hmi_cabinet_body", (0.450, 0.300, 0.850), (1.300, -1.050, 1.125), mat=M["ss_satin"], parent=root, bev=0.006, seg=2)
    # 12" Industrial Touchscreen HMI panel on front face (Y = -1.202 m, Z = 1.250 m)
    std.rbox("hmi_bezel", (0.320, 0.010, 0.240), (1.300, -1.205, 1.250), mat=M["hmi_bezel"], parent=root, bev=0.003)
    std.rbox("hmi_display_screen", (0.290, 0.004, 0.210), (1.300, -1.212, 1.250), mat=M["hmi_screen"], parent=root)

    # Red twist-release Emergency Stop mushroom button
    cyl_axis("estop_collar", 0.020, 0.010, (1.180, -1.205, 0.920), M["hmi_bezel"], root, axis="Y", verts=16)
    cyl_axis("estop_mushroom", 0.022, 0.018, (1.180, -1.215, 0.920), M["estop"], root, axis="Y", verts=20, bev=0.002)

    # 3-Color Industrial Beacon Signal Light Tower on top of cabinet (Z = 1.550 to 1.950 m)
    cyl_axis("beacon_pole", 0.012, 0.160, (1.420, -1.050, 1.630), M["ss_satin"], root, axis="Z", verts=16)
    cyl_axis("beacon_seg_green", 0.024, 0.050, (1.420, -1.050, 1.735), M["light_green"], root, axis="Z", verts=20)
    cyl_axis("beacon_seg_amber", 0.024, 0.050, (1.420, -1.050, 1.790), M["light_amber"], root, axis="Z", verts=20)
    cyl_axis("beacon_seg_red", 0.024, 0.050, (1.420, -1.050, 1.845), M["light_red"], root, axis="Z", verts=20)

    # Ports
    p_cip_out = bpy.data.objects.new("PORT_cip_supply_header", None)
    p_cip_out.empty_display_type = "PLAIN_AXES"
    p_cip_out.location = (-1.250, -0.750, 0.750)
    std._link(p_cip_out, root)

    p_cip_ret = bpy.data.objects.new("PORT_cip_return_header", None)
    p_cip_ret.empty_display_type = "PLAIN_AXES"
    p_cip_ret.location = (-1.250, -0.750, 0.550)
    std._link(p_cip_ret, root)

    return root

# ---------------------------------------------------------------- Variant 2: Compact Dual-Tank CIP Skid
def build_compact_dual_tank(x_off, M):
    root = std.root("cip_skid__compact_dual_tank", loc=(x_off, 0, 0))

    # 1. Compact Mobile Skid Frame: 2300 x 1200 x 90 mm on Swivel Caster Wheels
    std.rbox("mobile_skid_rail_F", (2.300, 0.070, 0.070), (0, -1.140, 0.130), mat=M["ss_satin"], parent=root, bev=0.003)
    std.rbox("mobile_skid_rail_B", (2.300, 0.070, 0.070), (0, -0.060, 0.130), mat=M["ss_satin"], parent=root, bev=0.003)
    for cx in (-1.100, 0.0, 1.100):
        std.rbox(f"mobile_cross_{cx}", (0.070, 1.010, 0.070), (cx, -0.600, 0.130), mat=M["ss_satin"], parent=root, bev=0.003)

    # 4 Heavy Polyurethane Swivel Casters with Foot Brakes (Ø125 x 45 mm wheels at Z = 0.060 m)
    for wx in (-1.050, 1.050):
        for wy in (-1.100, -0.100):
            cyl_axis(f"caster_fork_{wx}_{wy}", 0.035, 0.050, (wx, wy, 0.080), M["ss_satin"], root, axis="Z", verts=16)
            cyl_axis(f"caster_wheel_{wx}_{wy}", 0.060, 0.040, (wx, wy, 0.060), M["cast_dark"], root, axis="X", verts=20, bev=0.004)

    # 2. 2 Insulated Stainless Tanks (Alkaline Wash & Final Rinse) at X = -0.550 m and +0.550 m
    # Tank dimensions: Ø750 mm (R = 0.375 m), shell height 1350 mm
    for tx, tname in ((-0.550, "alkaline"), (0.550, "rinse")):
        # 4 legs per tank
        for ai in range(4):
            ang = ai * (math.pi / 2.0) + (math.pi / 4.0)
            lx = tx + 0.320 * math.cos(ang)
            ly = -0.420 + 0.320 * math.sin(ang)
            cyl_axis(f"dual_leg_{tname}_{ai}", 0.024, 0.300, (lx, ly, 0.300), M["ss_satin"], root, axis="Z", verts=16)

        dished_head(f"dual_{tname}_bot", 0.375, 0.120, (tx, -0.420, 0.450), M["ss_clad"], root, inverted=True, seg_u=32, seg_v=12)
        cyl_axis(f"dual_{tname}_shell", 0.375, 1.250, (tx, -0.420, 1.075), M["ss_clad"], root, axis="Z", verts=36, bev=0.004)
        dished_head(f"dual_{tname}_top", 0.375, 0.120, (tx, -0.420, 1.700), M["ss_clad"], root, inverted=False, seg_u=32, seg_v=12)
        cyl_axis(f"dual_{tname}_manway", 0.140, 0.050, (tx, -0.420, 1.830), M["ss_satin"], root, axis="Z", verts=24, bev=0.002)

    # Electric Immersion Heater Flange on alkaline wash tank (at X = -0.550 m, Y = -0.795 m, Z = 0.650 m)
    cyl_axis("immersion_heater_flange", 0.080, 0.025, (-0.550, -0.810, 0.650), M["ss_satin"], root, axis="Y", verts=24, bev=0.002)
    std.rbox("heater_terminal_housing", (0.140, 0.100, 0.140), (-0.550, -0.870, 0.650), mat=M["ss_satin"], parent=root, bev=0.004)

    # 3. Single High-Pressure Stainless Shrouded Wash Pump (at X = -0.500 m, Y = -1.020 m)
    std.rbox("shrouded_pump_cover", (0.340, 0.500, 0.280), (-0.500, -1.020, 0.300), mat=M["ss_satin"], parent=root, bev=0.015, seg=2)
    cyl_axis("pump_shroud_suction", 0.030, 0.080, (-0.500, -1.180, 0.300), M["ss_mirror"], root, axis="Y", verts=20)
    cyl_axis("pump_shroud_discharge", 0.025, 0.140, (-0.500, -1.020, 0.480), M["ss_mirror"], root, axis="Z", verts=20)

    # 4. Compact Stainless HMI Touch Console (at X = 0.750 m, Y = -1.020 m, Z = 0.700 to 1.550 m)
    cyl_axis("console_pedestal_pipe", 0.035, 0.700, (0.750, -1.020, 0.500), M["ss_satin"], root, axis="Z", verts=20)
    std.rbox("console_head_enclosure", (0.360, 0.240, 0.450), (0.750, -1.020, 1.150), mat=M["ss_satin"], parent=root, bev=0.006, seg=2)
    std.rbox("console_touch_screen", (0.240, 0.004, 0.180), (0.750, -1.142, 1.150), mat=M["hmi_screen"], parent=root)
    # Signal light dome on console
    cyl_axis("console_beacon", 0.022, 0.050, (0.750, -1.020, 1.400), M["light_green"], root, axis="Z", verts=20)

    # Connecting sanitary crossover pipes & valves
    cyl_axis("crossover_pipe_1", 0.022, 1.300, (0.000, -0.760, 0.580), M["ss_mirror"], root, axis="X", verts=20)
    for vx in (-0.300, 0.300):
        cyl_axis(f"compact_actuator_{vx}", 0.032, 0.120, (vx, -0.760, 0.700), M["actuator_silver"], root, axis="Z", verts=20)

    return root

# ---------------------------------------------------------------- Variant 3: Central Pharma High-Purity Skid
def build_central_pharma_skid(x_off, M):
    root = std.root("cip_skid__central_pharma_skid", loc=(x_off, 0, 0))

    # 1. High-Purity Sanitary Mirror-Finish Skid Base Frame: 3100 x 1400 x 100 mm (Z = 0.050 to 0.150 m)
    std.rbox("pharma_rail_F", (3.100, 0.080, 0.080), (0, -1.300, 0.090), mat=M["ss_mirror"], parent=root, bev=0.004)
    std.rbox("pharma_rail_B", (3.100, 0.080, 0.080), (0, -0.050, 0.090), mat=M["ss_mirror"], parent=root, bev=0.004)
    for cx in (-1.500, -0.750, 0.0, 0.750, 1.500):
        std.rbox(f"pharma_cross_{cx}", (0.080, 1.170, 0.080), (cx, -0.675, 0.090), mat=M["ss_mirror"], parent=root, bev=0.004)
    # Hygienic sealed round leveling feet
    for fx in (-1.450, 0.0, 1.450):
        for fy in (-1.260, -0.090):
            cyl_axis(f"pharma_foot_{fx}_{fy}", 0.055, 0.050, (fx, fy, 0.025), M["ss_mirror"], root, axis="Z", verts=24, bev=0.004)

    # 2. Dual Mirror-Electropolished 316L Insulated Tanks (WFI Tank & Final Clean Tank)
    # Positioned at X = -0.750 m (WFI) and +0.350 m (Final Clean) at Y = -0.450 m
    # Tank dimensions: Ø720 mm (R = 0.360 m), shell height 1380 mm, electropolished Ra < 0.4 um mirror finish
    for tx, tname in ((-0.750, "wfi_tank"), (0.350, "final_clean_tank")):
        # 4 sealed tubular legs
        for ai in range(4):
            ang = ai * (math.pi / 2.0) + (math.pi / 4.0)
            lx = tx + 0.300 * math.cos(ang)
            ly = -0.450 + 0.300 * math.sin(ang)
            cyl_axis(f"pharma_leg_{tname}_{ai}", 0.025, 0.340, (lx, ly, 0.290), M["ss_mirror"], root, axis="Z", verts=20)

        dished_head(f"pharma_{tname}_bot", 0.360, 0.120, (tx, -0.450, 0.460), M["ss_mirror"], root, inverted=True, seg_u=36, seg_v=14)
        cyl_axis(f"pharma_{tname}_shell", 0.360, 1.300, (tx, -0.450, 1.110), M["ss_mirror"], root, axis="Z", verts=40, bev=0.004)
        dished_head(f"pharma_{tname}_top", 0.360, 0.120, (tx, -0.450, 1.760), M["ss_mirror"], root, inverted=False, seg_u=36, seg_v=14)

        # Mirror electropolished sanitary clamp manway
        cyl_axis(f"pharma_{tname}_manway", 0.140, 0.050, (tx, -0.450, 1.890), M["ss_mirror"], root, axis="Z", verts=28, bev=0.002)
        # Sanitary 0.22 um hydrophobic vent filter housing
        cyl_axis(f"pharma_{tname}_sterile_filter", 0.045, 0.220, (tx + 0.180, -0.450, 1.950), M["ss_mirror"], root, axis="Z", verts=20, bev=0.002)

    # 3. ASME BPE Sanitary Diaphragm Valve Cluster & Orbital-Welded 316L Piping
    # Twin parallel orbital-welded header lines at Z = 0.520 m and Z = 0.720 m
    cyl_axis("pharma_header_1", 0.022, 2.200, (-0.200, -0.800, 0.520), M["ss_mirror"], root, axis="X", verts=24)
    cyl_axis("pharma_header_2", 0.022, 2.200, (-0.200, -0.800, 0.720), M["ss_mirror"], root, axis="X", verts=24)

    # 6 Sanitary Gemü-style Pneumatic Diaphragm Valves (white/stainless cleanroom actuator heads)
    for vi, vx in enumerate((-1.050, -0.700, -0.350, 0.000, 0.350, 0.700)):
        # Zero-deadleg diaphragm valve T-block
        std.rbox(f"diaphragm_block_{vi}", (0.055, 0.055, 0.055), (vx, -0.800, 0.620), mat=M["ss_mirror"], parent=root, bev=0.002)
        # Cleanroom white epoxy / electropolished dome actuator
        cyl_axis(f"diaphragm_actuator_{vi}", 0.038, 0.110, (vx, -0.800, 0.730), M["actuator_pharma"], root, axis="Z", verts=24, bev=0.004)
        cyl_axis(f"diaphragm_cap_{vi}", 0.016, 0.025, (vx, -0.800, 0.800), M["ss_mirror"], root, axis="Z", verts=16)

    # 4. Double Tube Sheet (DTS) Sanitary Shell-and-Tube Heat Exchanger
    # Highly polished cylindrical shell (Ø180 mm x 950 mm length) at X = -0.200 m, Y = -1.100 m, Z = 0.450 m
    cyl_axis("dts_exchanger_shell", 0.090, 0.950, (-0.200, -1.100, 0.450), M["ss_mirror"], root, axis="X", verts=28, bev=0.003)
    # End bonnets with sanitary tri-clamp connections
    for bx, bdir in ((-0.690, "L"), (0.290, "R")):
        dished_head(f"dts_bonnet_{bdir}", 0.090, 0.050, (bx, -1.100, 0.450), M["ss_mirror"], root,
                    inverted=(bdir=="L"), rot=(0, math.pi/2, 0), seg_u=24, seg_v=10)

    # 5. Dual Pharmaceutical Hygienic Centrifugal Pumps with Seal Quench Barrier Pots
    for px, pname in ((-1.050, "pharma_pump_1"), (0.750, "pharma_pump_2")):
        # Electropolished volute
        cyl_axis(f"{pname}_volute", 0.115, 0.080, (px, -1.100, 0.280), M["ss_mirror"], root, axis="Y", verts=28, bev=0.003)
        # Stainless shrouded motor casing (cleanroom washdown duty)
        cyl_axis(f"{pname}_motor_shroud", 0.085, 0.260, (px, -0.930, 0.280), M["ss_mirror"], root, axis="Y", verts=24, bev=0.003)
        # Seal flush barrier fluid pot (clear sight reservoir for double mechanical seal)
        cyl_axis(f"{pname}_quench_pot", 0.030, 0.120, (px + 0.110, -0.930, 0.450), M["ss_mirror"], root, axis="Z", verts=16, bev=0.002)

    # 6. Flush Cleanroom Stainless Control Enclosure with 21 CFR Part 11 Audit Trail HMI
    # Located at X = 1.250 m, Y = -1.050 m, Z = 0.700 to 1.850 m
    std.rbox("pharma_hmi_cabinet", (0.440, 0.280, 0.850), (1.250, -1.050, 1.125), mat=M["ss_mirror"], parent=root, bev=0.006, seg=2)
    std.rbox("pharma_touch_screen", (0.300, 0.004, 0.220), (1.250, -1.192, 1.260), mat=M["hmi_screen"], parent=root)
    # Circular paperless audit chart recorder display
    cyl_axis("pharma_chart_recorder", 0.065, 0.006, (1.250, -1.192, 0.980), M["flow_disp"], root, axis="Y", verts=24)
    # Flush status indicator light strip
    std.rbox("pharma_status_strip", (0.240, 0.006, 0.012), (1.250, -1.192, 1.440), mat=M["light_green"], parent=root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building cip_skid (3 variants)...")
    r_auto = build_automated_3tank(0.0, M)
    r_compact = build_compact_dual_tank(3.8, M)
    r_pharma = build_central_pharma_skid(7.6, M)
    roots = [r_auto, r_compact, r_pharma]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total cip_skid tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("cip_skid", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.25)
    elapsed = time.time() - t0
    print(f"FINISHED cip_skid: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
