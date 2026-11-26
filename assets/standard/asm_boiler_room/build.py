"""AVITOR Standard Kit: asm_boiler_room (Tier 5 B2 System Assembly, asset #124).
Conventional commercial hot-water boiler room assembly (boiler + flue chimney + fuel line + circulation pumps).

Variants:
  - diesel_fired_boiler_skid: Commercial hot-water shell boiler with forced-draft diesel burner, day-service fuel oil tank,
                              twin vertical inline flange pumps, insulated steam/HW header with pressure relief valve,
                              and stainless double-wall exhaust flue stack.
  - gas_fired_duplex_boiler_plant: Twin gas-fired commercial boilers with yellow gas train manifold, gas pressure regulator,
                                   solenoid shut-off valve, expansion tank, and breeching flue header.
  - aging_industrial_boiler_bay: Heavy plant room boiler setup with chemical dosing pot, blowdown vessel,
                                 water softener resin tanks, and soot-marked exhaust hood.

Real dimensions:
  - diesel_fired_boiler_skid: ~2800 x 2100 x 2650 mm.
  - gas_fired_duplex_boiler_plant: ~3400 x 2200 x 2700 mm.
  - aging_industrial_boiler_bay: ~3200 x 2200 x 2750 mm.
  - ASME Section IV / EN 303 / Viessmann Vitoplex / Thermax Commercial Hot Water Plant standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONT_CANDIDATES = [
    os.path.join(REPO, "print", "stickers_v2", "fonts", "Inter-700.ttf"),
    os.path.join(REPO, "film", "brand", "fonts", "Figtree-600.ttf"),
    "/System/Library/Fonts/SFNS.ttf",
]
FONT = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=16, bev=0.002, seg=1, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def text_curve(name, text, size, loc, mat, parent, rot=(math.pi / 2, 0, 0), align_x="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    if FONT:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x = align_x
    cu.align_y = "CENTER"
    cu.extrude = 0.0002
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    return dict(
        # Plant Room Surfaces
        concrete_plinth=std._principled("plant_concrete_plinth", S("#7B8084"), rough=0.72, noise=0.08, bump=0.12),
        bund_yellow=std._principled("hazard_bund_yellow", S("#E5A900"), rough=0.45, noise=0.05),
        skid_steel=std._principled("skid_channel_dark", S("#2C2E32"), rough=0.45, metal=0.75, noise=0.05),

        # Boiler Vessels & Burners
        boiler_blue=std._principled("boiler_shell_blue", S("#0D4E96"), rough=0.34, noise=0.05, bump=0.04),
        boiler_aged=std._principled("boiler_shell_aged_teal", S("#2B545E"), rough=0.52, noise=0.12, bump=0.08),
        cast_dark=std._principled("cast_iron_smokebox", S("#222426"), rough=0.48, metal=0.6, noise=0.06),
        burner_red=std._principled("burner_housing_red", S("#C81922"), rough=0.30, noise=0.04),
        burner_alu=std._principled("burner_blower_alu", S("#9DA2A8"), rough=0.32, metal=0.88, noise=0.05),

        # Fuel, Gas, Piping & Vessels
        gas_yellow=std._principled("gas_train_yellow", S("#F2B800"), rough=0.34, noise=0.04),
        diesel_tank_green=std._principled("diesel_tank_olive", S("#304D3A"), rough=0.42, metal=0.4, noise=0.06),
        expansion_red=std._principled("expansion_vessel_red", S("#B82025"), rough=0.32, noise=0.04),
        softener_blue=std._principled("frp_softener_blue", S("#1964B8"), rough=0.25, coat=0.5, noise=0.03),
        brine_pe=std._principled("brine_drum_hdpe", S("#D8DCE0"), rough=0.40, noise=0.04),
        chem_yellow=std._principled("chemical_pot_amber", S("#D98218"), rough=0.36, noise=0.05),
        pump_green=std._principled("pump_motor_green", S("#1B6B45"), rough=0.35, metal=0.4, noise=0.04),

        # Flue, Soot & Weathering
        flue_ss=std._principled("flue_double_wall_ss", S("#CED3D8"), rough=0.22, metal=1.0, noise=0.05),
        soot_black=std._principled("soot_exhaust_grime", S("#161718"), rough=0.82, noise=0.15, bump=0.15),
        rust_iron=std._principled("aged_blowdown_rust", S("#5E3A28"), rough=0.65, metal=0.5, noise=0.14),

        # Controls, Gauges & Standard Metals
        panel_grey=std._principled("ctrl_enclosure_grey", S("#CFD3D6"), rough=0.36),
        alarm_red=std._principled("lamp_alarm_red", S("#FF1E00"), rough=0.2, emis=S("#FF2E00"), emis_s=15.0),
        run_green=std._principled("lamp_run_green", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=15.0),
        sight_glass=std._principled("level_sight_glass", S("#C5DCD0"), rough=0.08, trans=0.75, ior=1.48),
        pipe_red=std.M("jacket_red"),
        pipe_blue=std.M("jacket_blue"),
        insul_black=std.M("insulation_black"),
        brass=std.M("brass"),
        chrome=std.M("chrome"),
        stainless=std.M("stainless"),
        galvanized=std.M("galvanized"),
        black=std.M("black_plastic"),
    )

# ---------------------------------------------------------------- Reusable Sub-Assemblies
def build_shell_boiler_unit(parent, prefix, cx, cy, z0, variant_mode, M):
    """Builds a commercial horizontal shell boiler (Ø740 x 1300 mm) on steel channel skid with burner and rear flue stub."""
    R = 0.370
    L = 1.300
    z_ax = z0 + 0.540

    # Steel I-beam skid rails
    for sx in (cx - 0.320, cx + 0.320):
        std.rbox(f"{prefix}_skid_{sx:.2f}", (0.075, L + 0.080, 0.090), (sx, cy, z0 + 0.045), mat=M["skid_steel"], parent=parent, bev=0.002)
    for sy in (cy - 0.480, cy + 0.480):
        std.rbox(f"{prefix}_saddle_{sy:.2f}", (0.580, 0.080, 0.160), (cx, sy, z0 + 0.140), mat=M["skid_steel"], parent=parent, bev=0.002)

    # Cylindrical insulated pressure vessel shell
    shell_mat = M["boiler_aged"] if variant_mode == "aged" else M["boiler_blue"]
    cyl_axis(f"{prefix}_vessel", R, L - 0.060, (cx, cy, z_ax), shell_mat, parent, axis="Y", verts=36, bev=0.006)
    for ey in (cy - L / 2 + 0.030, cy + L / 2 - 0.030):
        std.torus(f"{prefix}_end_ring_{ey:.2f}", R, 0.018, (cx, ey, z_ax), mat=M["cast_dark"], parent=parent, rot=(math.pi / 2, 0, 0), major=36, minor=10)
    # Stainless jacket tension bands
    for by in (cy - 0.360, cy, cy + 0.360):
        std.torus(f"{prefix}_band_{by:.2f}", R + 0.004, 0.004, (cx, by, z_ax), mat=M["stainless"], parent=parent, rot=(math.pi / 2, 0, 0), major=36, minor=6)

    # Front smokebox hinged door & dog bolts
    door_y = cy - L / 2
    cyl_axis(f"{prefix}_smokebox_door", R - 0.015, 0.045, (cx, door_y - 0.015, z_ax), M["cast_dark"], parent, axis="Y", verts=32, bev=0.006)
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6
        cyl_axis(f"{prefix}_dogbolt_{k}", 0.014, 0.035, (cx + (R - 0.040) * math.cos(a), door_y - 0.040, z_ax + (R - 0.040) * math.sin(a)), M["stainless"], parent, axis="Y", verts=6)

    # Forced-Draft Burner Assembly on Front Door
    by_b = door_y - 0.160
    cyl_axis(f"{prefix}_blast_tube", 0.090, 0.160, (cx, door_y - 0.070, z_ax), M["stainless"], parent, axis="Y", verts=24)
    b_mat = M["burner_alu"] if variant_mode == "gas" else M["burner_red"]
    std.rbox(f"{prefix}_burner_housing", (0.250, 0.280, 0.260), (cx, by_b, z_ax - 0.030), mat=b_mat, parent=parent, bev=0.008)
    cyl_axis(f"{prefix}_blower_scroll", 0.110, 0.080, (cx - 0.130, by_b + 0.020, z_ax + 0.020), M["burner_alu"], parent, axis="X", verts=24, bev=0.004)
    std.rbox(f"{prefix}_burner_ctrl", (0.160, 0.140, 0.085), (cx, by_b, z_ax + 0.135), mat=M["burner_red"], parent=parent, bev=0.004)
    cyl_axis(f"{prefix}_lockout_lamp", 0.012, 0.008, (cx, by_b - 0.142, z_ax + 0.135), M["alarm_red"], parent, axis="Y", verts=14)

    # Top Hot-Water Departure Nozzle, ASME Safety Relief Valve & Pressure Gauge
    top_z = z_ax + R
    cyl_axis(f"{prefix}_hw_nozzle", 0.042, 0.140, (cx, cy - 0.180, top_z + 0.060), M["pipe_red"], parent, axis="Z", verts=20)
    cyl_axis(f"{prefix}_hw_flange", 0.080, 0.020, (cx, cy - 0.180, top_z + 0.130), M["cast_dark"], parent, axis="Z", verts=20)
    cyl_axis(f"{prefix}_srv_valve", 0.030, 0.110, (cx - 0.140, cy + 0.120, top_z + 0.055), M["brass"], parent, axis="Z", verts=20, bev=0.003)
    cyl_axis(f"{prefix}_gauge_dial", 0.044, 0.022, (cx + 0.140, cy - 0.350, top_z + 0.070), M["stainless"], parent, axis="Y", verts=24)

    # Side Control Cabinet with Digital Temp Readout
    px = cx + R + 0.045
    std.rbox(f"{prefix}_ctrl_panel", (0.085, 0.320, 0.250), (px, cy - 0.100, z_ax + 0.080), mat=M["panel_grey"], parent=parent, bev=0.003)
    cyl_axis(f"{prefix}_run_led", 0.009, 0.006, (px + 0.044, cy - 0.160, z_ax + 0.150), M["run_green"], parent, axis="X", verts=14)
    cyl_axis(f"{prefix}_alm_led", 0.009, 0.006, (px + 0.044, cy - 0.120, z_ax + 0.150), M["alarm_red"], parent, axis="X", verts=14)

    return (cx, cy - 0.180, top_z + 0.140), (cx, cy + L / 2 - 0.160, top_z)  # (hw_out_pos, flue_base_pos)

def build_inline_pump_pair(parent, prefix, px, py, z0, M):
    """Builds a twin vertical inline flanged circulation pump skid with isolation butterfly valves and gauges."""
    std.rbox(f"{prefix}_plinth", (0.720, 0.520, 0.100), (px, py, z0 + 0.050), mat=M["concrete_plinth"], parent=parent, bev=0.003)
    for i, dx in enumerate((-0.180, 0.180)):
        x = px + dx
        # Cast iron pump volute casing
        cyl_axis(f"{prefix}_volute_{i}", 0.095, 0.140, (x, py, z0 + 0.220), M["cast_dark"], parent, axis="Z", verts=24, bev=0.004)
        # Suction & discharge flanges along Y
        for dy in (-0.120, 0.120):
            cyl_axis(f"{prefix}_flange_{i}_{dy:.2f}", 0.068, 0.020, (x, py + dy, z0 + 0.220), M["cast_dark"], parent, axis="Y", verts=20)
        # Lantern bracket & TEFC electric motor on top
        cyl_axis(f"{prefix}_lantern_{i}", 0.055, 0.110, (x, py, z0 + 0.340), M["cast_dark"], parent, axis="Z", verts=20)
        cyl_axis(f"{prefix}_motor_{i}", 0.088, 0.260, (x, py, z0 + 0.520), M["pump_green"], parent, axis="Z", verts=24, bev=0.006)
        cyl_axis(f"{prefix}_cowl_{i}", 0.092, 0.060, (x, py, z0 + 0.660), M["cast_dark"], parent, axis="Z", verts=24, bev=0.008)
        # Vertical suction/discharge risers connecting to overhead header
        cyl_axis(f"{prefix}_riser_{i}", 0.036, 1.350, (x, py + 0.180, z0 + 0.900), M["pipe_red"], parent, axis="Z", verts=18)
        # Handwheel isolation gate valve on riser
        std.torus(f"{prefix}_vwheel_{i}", 0.065, 0.008, (x, py + 0.100, z0 + 0.850), mat=M["burner_red"], parent=parent, rot=(math.pi / 2, 0, 0), major=20, minor=6)

# ---------------------------------------------------------------- Variant 1: diesel_fired_boiler_skid
def build_diesel_fired_boiler_skid(x_offset, M):
    root = std.root("asm_boiler_room__diesel_fired_boiler_skid", loc=(x_offset, 0, 0))

    # Plant room concrete housekeeping pad (2.75 x 2.00 x 0.10 m)
    std.rbox("v1_concrete_pad", (2.750, 2.000, 0.100), (0, 0, 0.050), mat=M["concrete_plinth"], parent=root, bev=0.004)
    std.rbox("v1_hazard_curb", (2.770, 2.020, 0.030), (0, 0, 0.015), mat=M["bund_yellow"], parent=root, bev=0.002)

    # 1. Commercial Diesel-Fired Shell Boiler at left-center (X = -0.35, Y = 0.05)
    hw_pos, flue_pos = build_shell_boiler_unit(root, "v1_boiler", -0.350, 0.050, 0.100, "diesel", M)

    # 2. Bunded Day-Service Diesel Fuel Oil Tank on Steel Stand at left (X = -1.08, Y = 0.10)
    tx, ty = -1.080, 0.100
    # Secondary containment drip bund tray
    std.rbox("v1_oil_bund_tray", (0.520, 0.920, 0.220), (tx, ty, 0.210), mat=M["diesel_tank_green"], parent=root, bev=0.003)
    # 4 structural angle legs supporting day tank
    for lx in (tx - 0.200, tx + 0.200):
        for ly in (ty - 0.360, ty + 0.360):
            std.rbox(f"v1_tank_leg_{lx:.2f}_{ly:.2f}", (0.045, 0.045, 0.650), (lx, ly, 0.425), mat=M["skid_steel"], parent=root)
    # Cylindrical 500L Diesel Day-Service Tank (Ø480 x 860 mm)
    cyl_axis("v1_diesel_day_tank", 0.240, 0.860, (tx, ty, 0.980), M["diesel_tank_green"], root, axis="Y", verts=32, bev=0.010)
    # Sight glass level tube & fill cap on top
    cyl_axis("v1_tank_fill_cap", 0.038, 0.060, (tx, ty - 0.250, 1.250), M["brass"], root, axis="Z", verts=18)
    cyl_axis("v1_tank_vent_pipe", 0.018, 0.380, (tx, ty + 0.250, 1.400), M["galvanized"], root, axis="Z", verts=16)
    cyl_axis("v1_sight_tube", 0.010, 0.380, (tx, ty - 0.445, 0.980), M["sight_glass"], root, axis="Z", verts=14)
    text_curve("v1_txt_diesel", "DIESEL DAY TANK • 500L", 0.022, (tx, ty - 0.440, 1.060), M["bund_yellow"], root)

    # Braided fuel supply & return lines + inline Duplex Fuel Filter between tank and diesel burner
    cyl_axis("v1_fuel_filter_bowl", 0.032, 0.085, (-0.760, -0.580, 0.480), M["sight_glass"], root, axis="Z", verts=20)
    cyl_axis("v1_fuel_filter_head", 0.036, 0.030, (-0.760, -0.580, 0.535), M["brass"], root, axis="Z", verts=20)
    std.tube("v1_fuel_supply_line", [(tx, ty - 0.380, 0.740), (-0.760, -0.580, 0.535), (-0.350, -0.760, 0.580)], 0.010, mat=M["brass"], parent=root, res=12)
    std.tube("v1_fuel_return_line", [(-0.350, -0.760, 0.540), (-0.720, -0.520, 0.460), (tx, ty - 0.320, 0.740)], 0.009, mat=M["brass"], parent=root, res=12)

    # 3. Twin Vertical Inline Circulation Pumps on Right (X = 0.75, Y = 0.05)
    build_inline_pump_pair(root, "v1_pumps", 0.750, 0.050, 0.100, M)

    # 4. Insulated Steam / Hot-Water Distribution Header Manifold Overhead (Z = 1.68 m)
    cyl_axis("v1_hw_main_header", 0.068, 1.550, (0.220, 0.230, 1.680), M["pipe_red"], root, axis="X", verts=24, bev=0.003)
    # Riser from boiler departure nozzle to main header
    std.tube("v1_boiler_to_hdr", [hw_pos, (hw_pos[0], hw_pos[1], 1.680), (-0.450, 0.230, 1.680)], 0.045, mat=M["pipe_red"], parent=root, res=12)
    # Pressure relief valve & air separator on header
    cyl_axis("v1_hdr_prv", 0.028, 0.110, (0.050, 0.230, 1.790), M["brass"], root, axis="Z", verts=18)

    # 5. Stainless Double-Wall Exhaust Flue Stack (Ø260 mm rising to Z = 2.62 m with barometric draft damper)
    fx, fy, fz = flue_pos
    cyl_axis("v1_flue_stack", 0.130, 1.620, (fx, fy, fz + 0.810), M["flue_ss"], root, axis="Z", verts=32, bev=0.004)
    for z_clamp in (fz + 0.350, fz + 0.850, fz + 1.350):
        std.torus(f"v1_flue_clamp_{z_clamp:.2f}", 0.136, 0.008, (fx, fy, z_clamp), mat=M["stainless"], parent=root, major=32, minor=6)
    # Barometric damper tee branch
    cyl_axis("v1_flue_damper_tee", 0.095, 0.160, (fx, fy + 0.110, fz + 0.550), M["flue_ss"], root, axis="Y", verts=24)
    cyl_axis("v1_flue_cap_cone", 0.175, 0.065, (fx, fy, fz + 1.650), M["flue_ss"], root, axis="Z", verts=28, bev=0.004)

    return root

# ---------------------------------------------------------------- Variant 2: gas_fired_duplex_boiler_plant
def build_gas_fired_duplex_boiler_plant(x_offset, M):
    root = std.root("asm_boiler_room__gas_fired_duplex_boiler_plant", loc=(x_offset, 0, 0))

    # Concrete plant plinth (3.30 x 2.10 x 0.10 m)
    std.rbox("v2_concrete_pad", (3.300, 2.100, 0.100), (0, 0, 0.050), mat=M["concrete_plinth"], parent=root, bev=0.004)

    # 1. Twin Gas-Fired Commercial Shell Boilers in Parallel (X = -0.82 and X = +0.28)
    hw1, fl1 = build_shell_boiler_unit(root, "v2_boiler_1", -0.820, 0.080, 0.100, "gas", M)
    hw2, fl2 = build_shell_boiler_unit(root, "v2_boiler_2", 0.280, 0.080, 0.100, "gas", M)

    # 2. Yellow Natural Gas Train Manifold, Pressure Regulator & Solenoid Shut-off Valves across Front (Y = -0.78 m)
    gy, gz = -0.780, 0.560
    cyl_axis("v2_gas_header_main", 0.032, 1.850, (-0.250, gy, gz), M["gas_yellow"], root, axis="X", verts=20)
    # Gas pressure regulator dome, gas meter & main yellow quarter-turn ball valve on right end of gas header
    cyl_axis("v2_gas_reg_dome", 0.075, 0.065, (0.580, gy, gz + 0.065), M["burner_alu"], root, axis="Z", verts=24, bev=0.004)
    std.rbox("v2_gas_main_solenoid", (0.120, 0.100, 0.160), (0.420, gy, gz + 0.020), mat=M["burner_red"], parent=root, bev=0.003)
    # Drop branches into each gas burner with individual double-block solenoid valves
    for bi, bx in enumerate((-0.820, 0.280)):
        std.rbox(f"v2_gas_train_block_{bi}", (0.110, 0.095, 0.140), (bx + 0.160, gy + 0.080, gz), mat=M["cast_dark"], parent=root, bev=0.003)
        std.tube(f"v2_gas_branch_{bi}", [(bx + 0.160, gy, gz), (bx + 0.160, gy + 0.140, gz), (bx, gy + 0.140, gz)], 0.022, mat=M["gas_yellow"], parent=root, res=10)

    # 3. Red Diaphragm Expansion Vessel (Ø520 x 980 mm) & Circulation Pump Skid on Right (X = 1.22)
    cyl_axis("v2_expansion_vessel", 0.260, 0.920, (1.220, 0.450, 0.620), M["expansion_red"], root, axis="Z", verts=32, bev=0.015)
    std.torus("v2_exp_weld_belt", 0.262, 0.008, (1.220, 0.450, 0.620), mat=M["cast_dark"], parent=root, major=32, minor=6)
    for leg_a in (0, 2.09, 4.18):
        cyl_axis(f"v2_exp_leg_{leg_a:.1f}", 0.018, 0.220, (1.220 + 0.180 * math.cos(leg_a), 0.450 + 0.180 * math.sin(leg_a), 0.180), M["skid_steel"], root, axis="Z", verts=12)

    build_inline_pump_pair(root, "v2_pumps", 1.180, -0.320, 0.100, M)

    # 4. Common Insulated Hot-Water Supply Header & Rear Stainless Breeching Flue Collector
    cyl_axis("v2_common_hw_header", 0.072, 2.450, (0.150, -0.100, 1.680), M["pipe_red"], root, axis="X", verts=24)
    for bi, hwp in enumerate((hw1, hw2)):
        cyl_axis(f"v2_hw_riser_{bi}", 0.042, 0.560, (hwp[0], hwp[1], 1.400), M["pipe_red"], root, axis="Z", verts=20)
        std.torus(f"v2_hw_iso_wheel_{bi}", 0.080, 0.010, (hwp[0], hwp[1] - 0.090, 1.380), mat=M["burner_red"], parent=root, rot=(math.pi / 2, 0, 0), major=24, minor=6)

    # Stainless breeching flue header combining both boilers into a single Ø320 mm chimney stack
    fy, fz = fl1[1], fl1[2]
    for bi, flp in enumerate((fl1, fl2)):
        cyl_axis(f"v2_flue_riser_{bi}", 0.125, 0.620, (flp[0], fy, fz + 0.310), M["flue_ss"], root, axis="Z", verts=28)
    cyl_axis("v2_flue_breeching_duct", 0.145, 1.550, (-0.270, fy, fz + 0.620), M["flue_ss"], root, axis="X", verts=28, bev=0.004)
    cyl_axis("v2_flue_main_stack", 0.160, 1.050, (-0.270, fy, fz + 1.120), M["flue_ss"], root, axis="Z", verts=32, bev=0.004)

    return root

# ---------------------------------------------------------------- Variant 3: aging_industrial_boiler_bay
def build_aging_industrial_boiler_bay(x_offset, M):
    root = std.root("asm_boiler_room__aging_industrial_boiler_bay", loc=(x_offset, 0, 0))

    # Heavy industrial plant floor slab (3.15 x 2.10 x 0.10 m)
    std.rbox("v3_concrete_pad", (3.150, 2.100, 0.100), (0, 0, 0.050), mat=M["concrete_plinth"], parent=root, bev=0.004)

    # 1. Aged Heavy Industrial Boiler at Center-Left (X = -0.32, Y = 0.05)
    hw_pos, flue_pos = build_shell_boiler_unit(root, "v3_aged_boiler", -0.320, 0.050, 0.100, "aged", M)

    # 2. Soot-Marked Galvanized Exhaust Hood Canopy & Grimy Flue Stack Above Boiler
    fx, fy, fz = flue_pos
    std.rbox("v3_exhaust_hood_canopy", (1.050, 0.950, 0.240), (-0.320, 0.250, 2.120), mat=M["galvanized"], parent=root, bev=0.005)
    std.rbox("v3_soot_skirt_collar", (1.060, 0.960, 0.065), (-0.320, 0.250, 1.980), mat=M["soot_black"], parent=root, bev=0.003)
    cyl_axis("v3_soot_flue_lower", 0.135, 0.960, (fx, fy, fz + 0.480), M["soot_black"], root, axis="Z", verts=28)
    cyl_axis("v3_soot_flue_upper", 0.155, 0.520, (-0.320, 0.250, 2.480), M["soot_black"], root, axis="Z", verts=28)

    # 3. Blowdown Vessel & Chemical Dosing Pot on Left (X = -1.18)
    # Heavy vertical blowdown flash vessel with rust-patina cast iron shell (Ø380 x 1150 mm)
    cyl_axis("v3_blowdown_vessel", 0.190, 1.100, (-1.180, 0.350, 0.720), M["rust_iron"], root, axis="Z", verts=28, bev=0.012)
    cyl_axis("v3_blowdown_vent", 0.028, 1.250, (-1.180, 0.350, 1.850), M["galvanized"], root, axis="Z", verts=16)
    # Amber chemical dosing pot on steel tripod stand (X = -1.15, Y = -0.38)
    cyl_axis("v3_chem_dosing_pot", 0.135, 0.520, (-1.150, -0.380, 0.580), M["chem_yellow"], root, axis="Z", verts=24, bev=0.006)
    cyl_axis("v3_chem_funnel", 0.055, 0.110, (-1.150, -0.380, 0.900), M["brass"], root, axis="Z", verts=18)
    std.tube("v3_blowdown_pipe", [(-0.320, 0.650, 0.320), (-1.180, 0.650, 0.320), (-1.180, 0.350, 0.450)], 0.022, mat=M["rust_iron"], parent=root, res=10)

    # 4. Duplex FRP Water Softener Resin Tanks & HDPE Salt Brine Drum on Right (X = 0.75 to 1.25)
    for si, sx in enumerate((0.620, 0.980)):
        cyl_axis(f"v3_resin_tank_{si}", 0.155, 1.320, (sx, 0.280, 0.760), M["softener_blue"], root, axis="Z", verts=28, bev=0.015)
        cyl_axis(f"v3_fleck_valve_{si}", 0.075, 0.140, (sx, 0.280, 1.490), M["cast_dark"], root, axis="Z", verts=20, bev=0.004)
    # Interconnecting PVC bypass manifold between resin tanks
    cyl_axis("v3_softener_manifold", 0.022, 0.520, (0.800, 0.140, 1.480), M["galvanized"], root, axis="X", verts=16)

    # White HDPE Cylindrical Salt Brine Tank in front of softeners (X = 0.95, Y = -0.38)
    cyl_axis("v3_brine_drum", 0.240, 0.820, (0.950, -0.380, 0.510), M["brine_pe"], root, axis="Z", verts=28, bev=0.008)
    cyl_axis("v3_brine_lid", 0.250, 0.030, (0.950, -0.380, 0.930), M["cast_dark"], root, axis="Z", verts=28, bev=0.004)
    text_curve("v3_txt_brine", "SALT BRINE", 0.022, (0.950, -0.625, 0.620), M["cast_dark"], root)

    # Overhead insulated HW header pipe
    cyl_axis("v3_hw_header", 0.065, 1.650, (-0.100, -0.130, 1.680), M["pipe_red"], root, axis="X", verts=22)
    cyl_axis("v3_hw_riser", 0.042, 0.540, (hw_pos[0], hw_pos[1], 1.420), M["pipe_red"], root, axis="Z", verts=18)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building asm_boiler_room (3 variants)...")
    r_v1 = build_diesel_fired_boiler_skid(0.0, M)
    r_v2 = build_gas_fired_duplex_boiler_plant(3.6, M)
    r_v3 = build_aging_industrial_boiler_bay(7.4, M)
    roots = [r_v1, r_v2, r_v3]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total asm_boiler_room tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("asm_boiler_room", roots, here=HERE,
                    proof_views=((-35, 16), (0, 8), (145, 18)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED asm_boiler_room: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
