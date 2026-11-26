"""AVITOR Standard Kit: industrial_panel (Factory Pack, asset #65).
Industrial Motor Control Center (MCC), SCADA/PLC automation rack, and NEMA 4X distribution board.

Variants:
  - form_4b_floor_mcc: 2400 x 600 x 2100 mm floor-standing Motor Control Center (MCC) in RAL 7032 textured beige,
                       3-tier compartmentalized modular cubicles with rotary red/yellow padlocked door-interlocked isolator
                       handles, digital multifunction power meters with green LED displays, start/stop pushbuttons, pilot
                       run/trip lights, top busbar chamber, and bottom cable gland plate.
  - scada_plc_automation_rack: 1800 x 600 x 2000 mm dual-door automation cabinet (Rittal VX25 style in RAL 7035) with 15"
                               industrial touchscreen HMI, 3-color stacked LED beacon tower, ventilation louvers with filter fans,
                               and interior visible layout with DIN-rail Siemens S7-1500 PLC racks, 24V DC power supplies,
                               terminal blocks, and slotted cable ducting.
  - wall_mount_distribution_board: 1000 x 250 x 1200 mm heavy industrial wall-mounted NEMA 4X / IP66 stainless distribution panel
                                   with external wall-mounting brackets, 3-point lockable turn-handle door, MCCB main breaker,
                                   row of MCBs behind transparent smoked polycarbonate hinged cover, and engraved circuit directory.

Real dimensions:
  - form_4b_floor_mcc: ~2400 x 600 x 2100 mm.
  - scada_plc_automation_rack: ~1800 x 600 x 2250 mm (with beacon tower).
  - wall_mount_distribution_board: ~1000 x 250 x 1200 mm.
  - IEC 61439-2 Form 4b / Rittal VX25 / Siemens Sivacon / Schneider Okken / Eldon NEMA 4X standards.

Origin: (0, 0, 0) at floor centre. Front (operator door side) faces -Y.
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
    # Enclosure Coatings & Metals
    m_ral7032 = std._principled("mcc_powder_ral7032", S("#B4B8B0"), rough=0.38, noise=0.03)
    m_ral7035 = std._principled("automation_ral7035", S("#C8CCCE"), rough=0.35, noise=0.02)
    m_stainless = std._principled("stainless_nema4x_316", S("#D5D8DC"), rough=0.15, metal=1.0, noise=0.02)
    m_plinth_black = std._principled("plinth_matte_black", S("#1E2022"), rough=0.50)
    m_galvanized = std.M("galvanized")
    m_chrome = std.M("chrome")
    m_copper_bus = std.M("copper")

    # Switchgear Controls & Isolators
    m_isolator_red = std._principled("isolator_handle_red", S("#D32F2F"), rough=0.30)
    m_isolator_yellow = std._principled("isolator_escutcheon_yellow", S("#FBC02D"), rough=0.30)
    m_pb_green = std._principled("pushbutton_start_green", S("#2E7D32"), rough=0.30)
    m_pb_red = std._principled("pushbutton_stop_red", S("#C62828"), rough=0.30)

    # Pilot Lights & Displays
    m_led_meter = std._principled("digital_meter_led", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=3.0)
    m_pilot_green = std._principled("pilot_lamp_run_green", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=2.5)
    m_pilot_red = std._principled("pilot_lamp_trip_red", S("#FF1744"), rough=0.2, emis=S("#FF1744"), emis_s=2.5)
    m_pilot_amber = std._principled("pilot_lamp_fault_amber", S("#FF9100"), rough=0.2, emis=S("#FF9100"), emis_s=2.5)

    # Beacon Tower Signals
    m_beacon_red = std._principled("beacon_signal_red", S("#FF1744"), rough=0.2, emis=S("#FF1744"), emis_s=3.0)
    m_beacon_amber = std._principled("beacon_signal_amber", S("#FF9100"), rough=0.2, emis=S("#FF9100"), emis_s=3.0)
    m_beacon_green = std._principled("beacon_signal_green", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=3.0)

    # Automation & Internal Hardware
    m_hmi_screen = std._principled("hmi_touchscreen_glass", S("#0A0D10"), rough=0.06, coat=1.0)
    m_hmi_ui = std._principled("hmi_ui_scada", S("#0288D1"), rough=0.2, emis=S("#0288D1"), emis_s=1.5)
    m_plc_dark = std._principled("plc_s7_dark_grey", S("#25282D"), rough=0.40)
    m_plc_accent = std._principled("plc_siemens_petrol", S("#00646E"), rough=0.35)
    m_cable_duct = std._principled("slotted_cable_duct_grey", S("#4A525A"), rough=0.55)
    m_polycarb_smoke = std._principled("polycarbonate_smoked", S("#222528"), rough=0.15, trans=0.75, ior=1.54, alpha=0.80)
    m_hazard_label = std._principled("hazard_warning_yellow", S("#FBC02D"), rough=0.30)
    m_directory_white = std._principled("phenolic_directory_white", S("#FAFAFA"), rough=0.35)

    return dict(
        ral7032=m_ral7032,
        ral7035=m_ral7035,
        stainless=m_stainless,
        plinth_black=m_plinth_black,
        galvanized=m_galvanized,
        chrome=m_chrome,
        copper_bus=m_copper_bus,
        isolator_red=m_isolator_red,
        isolator_yellow=m_isolator_yellow,
        pb_green=m_pb_green,
        pb_red=m_pb_red,
        led_meter=m_led_meter,
        pilot_green=m_pilot_green,
        pilot_red=m_pilot_red,
        pilot_amber=m_pilot_amber,
        beacon_red=m_beacon_red,
        beacon_amber=m_beacon_amber,
        beacon_green=m_beacon_green,
        hmi_screen=m_hmi_screen,
        hmi_ui=m_hmi_ui,
        plc_dark=m_plc_dark,
        plc_accent=m_plc_accent,
        cable_duct=m_cable_duct,
        polycarb_smoke=m_polycarb_smoke,
        hazard_label=m_hazard_label,
        directory_white=m_directory_white,
    )

# ---------------------------------------------------------------- Variant 1: form_4b_floor_mcc
def build_form_4b_floor_mcc(x_offset, M):
    root = std.root("industrial_panel__form_4b_floor_mcc", loc=(x_offset, 0, 0))

    # Real dimensions: 2.40 m wide, 0.60 m deep, 2.10 m height (IEC 61439-2 Form 4b Motor Control Center).
    # 4 Vertical Columns (each 600 mm wide: X = -0.90, -0.30, 0.30, 0.90).
    # Column 1 (Far Left): Incomer & Main ACB (Air Circuit Breaker).
    # Columns 2, 3, 4: 3-tier compartmentalized motor starter feeder cubicles.

    # 1. Heavy Base Plinth (100 mm height, RAL 9005 black steel)
    std.rbox("mcc_base_plinth", (2.40, 0.60, 0.100), (0, 0, 0.050), mat=M["plinth_black"], parent=root, bev=0.003)

    # 2. Main MCC Switchboard Enclosure (2.40 x 0.60 x 1.95 m at Z = 1.075 m)
    std.rbox("mcc_main_casing", (2.40, 0.60, 1.950), (0, 0, 1.075), mat=M["ral7032"], parent=root, bev=0.006)

    # 3. Top Horizontal Busbar Chamber (Z = 1.85 to 2.10 m, Form 4b internal segregation)
    std.rbox("top_busbar_fascia", (2.38, 0.025, 0.220), (0, -0.302, 1.960), mat=M["ral7032"], parent=root, bev=0.003)
    # Triangular Danger 415V Warning Hazard Labels on busbar chamber
    for lx in (-0.80, 0.0, 0.80):
        std.rbox(f"danger_label_{lx}", (0.120, 0.008, 0.100), (lx, -0.316, 1.960), mat=M["hazard_label"], parent=root, bev=0.001)

    # 4. Column 1 (Incomer Column, X = -0.90 m): Heavy Main Incomer Air Circuit Breaker (ACB)
    std.rbox("incomer_door", (0.56, 0.025, 0.950), (-0.90, -0.302, 0.975), mat=M["ral7032"], parent=root, bev=0.004)
    # Heavy ACB racking mechanism handle & mechanical trip window
    std.rbox("acb_escutcheon", (0.34, 0.040, 0.450), (-0.90, -0.320, 0.975), mat=M["plinth_black"], parent=root, bev=0.003)
    cyl_axis("acb_operating_handle", 0.022, 0.160, (-0.90, -0.355, 0.975), M["chrome"], root, axis="Z", verts=16)
    # Incomer Multifunction Power Meter (Schneider PM8000 / Siemens PAC3200 style)
    std.rbox("incomer_meter_bezel", (0.14, 0.020, 0.140), (-0.90, -0.315, 1.650), mat=M["plinth_black"], parent=root, bev=0.002)
    std.rbox("incomer_meter_screen", (0.10, 0.005, 0.080), (-0.90, -0.326, 1.650), mat=M["led_meter"], parent=root)
    # 3-Phase Voltage & Current pilot indicator lights (Red, Yellow, Blue)
    for pi, (px, col) in enumerate(((-0.76, M["pilot_red"]), (-0.90, M["isolator_yellow"]), (-1.04, M["pilot_green"]))):
        cyl_axis(f"phase_pilot_{pi}", 0.012, 0.015, (px, -0.315, 1.520), col, root, axis="Y", verts=14)

    # 5. Columns 2, 3, 4: 3-Tier Compartmentalized Motor Starter Cubicles
    # 3 columns x 3 tiers = 9 individual Form 4b segregated motor starter compartments
    for ci, cx in enumerate((-0.30, 0.30, 0.90)):
        for ti, cz in enumerate((0.350, 0.850, 1.350)):
            prefix = f"cubicle_{ci}_{ti}"
            # Compartment door with internal hinge and seal gasket
            std.rbox(f"{prefix}_door", (0.56, 0.025, 0.460), (cx, -0.302, cz), mat=M["ral7032"], parent=root, bev=0.003)

            # Rotary Door-Interlocked Padlockable Isolator Handle (Red handle on yellow escutcheon)
            cyl_axis(f"{prefix}_isolator_escutcheon", 0.040, 0.012, (cx - 0.18, -0.316, cz + 0.120), M["isolator_yellow"], root, axis="Y", verts=20)
            std.rbox(f"{prefix}_isolator_handle", (0.016, 0.035, 0.090), (cx - 0.18, -0.332, cz + 0.120), mat=M["isolator_red"], parent=root, bev=0.002)

            # Digital Power / Motor Protection Relay (microprocessor motor controller display)
            std.rbox(f"{prefix}_relay_display", (0.110, 0.010, 0.070), (cx + 0.06, -0.312, cz + 0.120), mat=M["led_meter"], parent=root, bev=0.002)

            # Control Pushbuttons: Green Start, Red Stop
            cyl_axis(f"{prefix}_pb_start", 0.014, 0.018, (cx - 0.18, -0.318, cz - 0.080), M["pb_green"], root, axis="Y", verts=16, bev=0.002)
            cyl_axis(f"{prefix}_pb_stop", 0.014, 0.018, (cx - 0.08, -0.318, cz - 0.080), M["pb_red"], root, axis="Y", verts=16, bev=0.002)

            # Pilot Indicator Lights: Green (Run), Red (Trip), Amber (Fault)
            cyl_axis(f"{prefix}_pilot_run", 0.010, 0.014, (cx + 0.04, -0.316, cz - 0.080), M["pilot_green"], root, axis="Y", verts=12)
            cyl_axis(f"{prefix}_pilot_trip", 0.010, 0.014, (cx + 0.12, -0.316, cz - 0.080), M["pilot_red"], root, axis="Y", verts=12)
            cyl_axis(f"{prefix}_pilot_fault", 0.010, 0.014, (cx + 0.20, -0.316, cz - 0.080), M["pilot_amber"], root, axis="Y", verts=12)

    # 6. Bottom Cable Marshalling & Gland Chamber (Z = 0.10 to 0.20 m)
    std.rbox("bottom_gland_fascia", (2.38, 0.025, 0.090), (0, -0.302, 0.150), mat=M["ral7032"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: scada_plc_automation_rack
def build_scada_plc_automation_rack(x_offset, M):
    root = std.root("industrial_panel__scada_plc_automation_rack", loc=(x_offset, 0, 0))

    # Real dimensions: 1.80 m wide, 0.60 m deep, 2.00 m body height (+ 250 mm beacon tower = 2.25 m total).
    # Dual-door Rittal VX25 industrial automation cabinet in RAL 7035 light grey.

    # 1. 100 mm Welded Steel Base Plinth
    std.rbox("plc_base_plinth", (1.80, 0.60, 0.100), (0, 0, 0.050), mat=M["plinth_black"], parent=root, bev=0.003)

    # 2. Main Automation Enclosure Body (1.80 x 0.60 x 1.90 m at Z = 1.050 m)
    std.rbox("plc_casing_main", (1.80, 0.60, 1.900), (0, 0, 1.050), mat=M["ral7035"], parent=root, bev=0.006)

    # 3. Dual Front Enclosure Doors (Left Door: HMI & controls, Right Door: partially open/glazed reveal)
    # Left Door (0.88 x 0.03 x 1.86 m at X = -0.44 m)
    std.rbox("plc_door_left", (0.88, 0.030, 1.860), (-0.44, -0.302, 1.040), mat=M["ral7035"], parent=root, bev=0.004)
    # Right Door (0.88 x 0.03 x 1.86 m at X = +0.44 m) with viewing window to show PLC hardware
    std.rbox("plc_door_right_frame", (0.88, 0.030, 1.860), (0.44, -0.302, 1.040), mat=M["ral7035"], parent=root, bev=0.004)
    std.rbox("plc_door_window", (0.72, 0.015, 1.450), (0.44, -0.305, 1.080), mat=M["polycarb_smoke"], parent=root, bev=0.002)

    # Heavy-duty comfort swing handles with key lock
    for dx in (-0.05, 0.05):
        std.rbox(f"swing_handle_base_{dx}", (0.040, 0.030, 0.220), (dx, -0.320, 1.000), mat=M["plinth_black"], parent=root, bev=0.002)
        cyl_axis(f"swing_lever_{dx}", 0.012, 0.150, (dx, -0.338, 0.980), M["chrome"], root, axis="Z", verts=14)

    # 4. 15" Industrial Color Touchscreen HMI (Widescreen 16:9, on Left Door at eye level Z = 1.55 m)
    std.rbox("hmi_frame_bezel", (0.420, 0.025, 0.270), (-0.44, -0.320, 1.550), mat=M["plinth_black"], parent=root, bev=0.004)
    std.rbox("hmi_touch_glass", (0.380, 0.008, 0.230), (-0.44, -0.334, 1.550), mat=M["hmi_screen"], parent=root, bev=0.002)
    # HMI SCADA graphics display screen
    std.rbox("hmi_ui_display", (0.350, 0.005, 0.200), (-0.44, -0.338, 1.550), mat=M["hmi_ui"], parent=root)

    # Emergency Stop Pushbutton (Mushroom head with yellow guard ring)
    cyl_axis("estop_guard_ring", 0.035, 0.015, (-0.44, -0.325, 1.250), M["isolator_yellow"], root, axis="Y", verts=20)
    cyl_axis("estop_mushroom", 0.025, 0.030, (-0.44, -0.340, 1.250), M["pb_red"], root, axis="Y", verts=22, bev=0.003)

    # Keyed Selector Switches (Auto / Manual / Remote)
    for si, sx in enumerate((-0.62, -0.26)):
        cyl_axis(f"sel_switch_body_{si}", 0.016, 0.015, (sx, -0.320, 1.250), M["plinth_black"], root, axis="Y", verts=16)
        std.rbox(f"sel_switch_knob_{si}", (0.010, 0.020, 0.025), (sx, -0.330, 1.250), mat=M["chrome"], parent=root)

    # 5. Top 3-Color Stacked LED Beacon Signal Tower (Z = 2.00 to 2.30 m)
    # Mounting stem on cabinet roof
    cyl_axis("beacon_stem", 0.015, 0.120, (0.70, 0, 2.060), M["plinth_black"], root, axis="Z", verts=16)
    # 3 Stacked Signal Lights: Red (top), Amber (mid), Green (btm)
    for bi, (bz, col) in enumerate(((2.140, M["beacon_green"]), (2.200, M["beacon_amber"]), (2.260, M["beacon_red"]))):
        cyl_axis(f"beacon_tier_{bi}", 0.032, 0.055, (0.70, 0, bz), col, root, axis="Z", verts=20, bev=0.002)
    cyl_axis("beacon_cap", 0.033, 0.015, (0.70, 0, 2.295), M["plinth_black"], root, axis="Z", verts=20)

    # 6. Ventilation Louvers & Filter Fans (bottom intake, top exhaust)
    for side, dx in (("left", -0.44), ("right", 0.44)):
        std.rbox(f"louver_intake_{side}", (0.30, 0.020, 0.220), (dx, -0.315, 0.350), mat=M["ral7035"], parent=root, bev=0.002)
        std.rbox(f"louver_exhaust_{side}", (0.30, 0.020, 0.220), (dx, -0.315, 1.880), mat=M["ral7035"], parent=root, bev=0.002)

    # 7. Internal Hardware (visible through window on right bay):
    # A) DIN-Rail Mounted Siemens S7-1500 PLC Rack (Z = 1.40 m)
    # Heavy zinc-plated steel DIN rail
    std.rbox("plc_din_rail", (0.750, 0.010, 0.035), (0.44, -0.10, 1.400), mat=M["galvanized"], parent=root)
    # S7-1500 CPU 1516 module
    std.rbox("plc_cpu_module", (0.120, 0.120, 0.160), (0.22, -0.16, 1.400), mat=M["plc_dark"], parent=root, bev=0.003)
    std.rbox("plc_cpu_screen", (0.050, 0.005, 0.050), (0.22, -0.222, 1.420), mat=M["hmi_ui"], parent=root)
    # Digital & Analog I/O modules (8 slices)
    for mi in range(6):
        mx = 0.32 + mi * 0.045
        std.rbox(f"plc_io_module_{mi}", (0.040, 0.110, 0.150), (mx, -0.155, 1.400), mat=M["plc_accent"], parent=root, bev=0.002)

    # B) Siemens SITOP 24V DC 20A Industrial Power Supply (Z = 1.10 m)
    std.rbox("sitop_psu_body", (0.150, 0.140, 0.140), (0.25, -0.16, 1.100), mat=M["plc_dark"], parent=root, bev=0.003)
    cyl_axis("psu_status_led", 0.006, 0.005, (0.25, -0.232, 1.130), M["pilot_green"], root, axis="Y", verts=10)

    # C) Slotted Grey/Blue PVC Cable Wiring Ducting
    for dz in (1.550, 1.250, 0.950):
        std.rbox(f"cable_duct_horiz_{dz}", (0.750, 0.080, 0.060), (0.44, -0.10, dz), mat=M["cable_duct"], parent=root, bev=0.002)
    # Terminal blocks along bottom DIN rail
    std.rbox("terminal_block_strip", (0.700, 0.040, 0.050), (0.44, -0.10, 0.800), mat=M["directory_white"], parent=root)

    return root

# ---------------------------------------------------------------- Variant 3: wall_mount_distribution_board
def build_wall_mount_distribution_board(x_offset, M):
    root = std.root("industrial_panel__wall_mount_distribution_board", loc=(x_offset, 0, 0))

    # Real dimensions: 1.00 m wide, 0.25 m deep, 1.20 m height (Z = 0.60 to 1.80 m, mounted on wall).
    # Heavy industrial NEMA 4X / IP66 stainless distribution panel with MCCB & MCB rows.

    # 1. 4 Heavy External Stainless Wall-Mounting Brackets
    for bx in (-0.52, 0.52):
        for bz in (0.70, 1.70):
            std.rbox(f"wall_bracket_{bx}_{bz}", (0.060, 0.040, 0.080), (bx, 0.120, bz), mat=M["stainless"], parent=root, bev=0.002)
            cyl_axis(f"wall_anchor_{bx}_{bz}", 0.012, 0.050, (bx, 0.135, bz), M["galvanized"], root, axis="Y", verts=14)

    # 2. Main 316 Brushed Stainless Enclosure Body (1.00 x 0.25 x 1.20 m at Z = 1.20 m)
    std.rbox("nema4x_casing_main", (1.00, 0.250, 1.200), (0, 0, 1.200), mat=M["stainless"], parent=root, bev=0.006)

    # 3. Seamless Gasketed Stainless Door with 3-Point Latching System
    std.rbox("nema4x_door_leaf", (0.98, 0.025, 1.180), (0, -0.130, 1.200), mat=M["stainless"], parent=root, bev=0.004)
    # Ergonomic 3-point lockable turn-handle with keylock
    std.rbox("turn_handle_escutcheon", (0.040, 0.020, 0.140), (0.42, -0.145, 1.200), mat=M["plinth_black"], parent=root, bev=0.002)
    cyl_axis("turn_handle_lever", 0.010, 0.110, (0.42, -0.160, 1.180), M["chrome"], root, axis="Z", verts=14)

    # Heavy-duty external continuous stainless piano hinge on left side
    cyl_axis("stainless_piano_hinge", 0.008, 1.150, (-0.490, -0.125, 1.200), M["stainless"], root, axis="Z", verts=14)

    # 4. Internal Escutcheon Dead-Front Cover & Circuit Components:
    # A) Main MCCB (Moulded Case Circuit Breaker, 250A 4-Pole) at upper left
    std.rbox("mccb_body", (0.180, 0.090, 0.220), (-0.28, -0.060, 1.550), mat=M["plc_dark"], parent=root, bev=0.003)
    std.rbox("mccb_toggle_lever", (0.020, 0.035, 0.060), (-0.28, -0.110, 1.550), mat=M["pb_red"], parent=root, bev=0.002)

    # B) Two Rows of Miniature Circuit Breakers (MCBs) behind Smoked Polycarbonate Cover
    for ri, rz in enumerate((1.250, 0.950)):
        # DIN rail
        std.rbox(f"mcb_din_rail_{ri}", (0.800, 0.010, 0.035), (0.05, -0.040, rz), mat=M["galvanized"], parent=root)
        # Hinged smoked polycarbonate protective cover flap
        std.rbox(f"mcb_polycarb_cover_{ri}", (0.820, 0.015, 0.160), (0.05, -0.095, rz), mat=M["polycarb_smoke"], parent=root, bev=0.002)
        # 12 MCB modules per row
        for mi in range(12):
            mx = -0.32 + mi * 0.062
            std.rbox(f"mcb_module_{ri}_{mi}", (0.055, 0.070, 0.110), (mx, -0.055, rz), mat=M["directory_white"], parent=root, bev=0.002)
            std.rbox(f"mcb_toggle_{ri}_{mi}", (0.012, 0.020, 0.025), (mx, -0.092, rz), mat=M["plinth_black"], parent=root)

    # C) Laser-Engraved Phenolic Circuit Directory Label Sheet (inside door)
    std.rbox("circuit_directory_sheet", (0.350, 0.005, 0.450), (0.20, -0.115, 1.450), mat=M["directory_white"], parent=root)

    # Bottom brass cable glands for industrial armored SWA cables
    for gi in range(5):
        gx = -0.32 + gi * 0.16
        cyl_axis(f"cable_gland_{gi}", 0.018, 0.045, (gx, 0.0, 0.580), M["chrome"], root, axis="Z", verts=16, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building industrial_panel (3 variants)...")
    r_mcc        = build_form_4b_floor_mcc(0.0, M)
    r_automation = build_scada_plc_automation_rack(2.8, M)
    r_distrib    = build_wall_mount_distribution_board(4.8, M)
    roots = [r_mcc, r_automation, r_distrib]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total industrial_panel tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("industrial_panel", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED industrial_panel: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
