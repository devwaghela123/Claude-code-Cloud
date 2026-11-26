"""AVITOR Standard Kit: commercial_dishwasher (Commercial Kitchen pack, asset #51).
Commercial pass-through, flight conveyor, and undercounter dishwashing systems.

System Integration Note:
  "pre-heat only, never sanitising rinse" - The AVITOR commercial heat pump supplies 55-60°C water
  directly into the dishwasher's booster/pre-heat inlet. The high-temperature 82°C sanitizing final
  rinse is powered by an auxiliary electric booster. An insulated hot water feed pipe with identification
  labeling is provided on all variants.

Variants:
  - pass_through_hood: Pass-through hood-type dishwasher (Hobart AM15 / Winterhalter style) with pull-down
                       hood handle, entry scrap sink table with overhead spring pre-rinse spray arm, exit clean
                       dish sorting table, and rear 55-60°C pre-heat connection.
  - flight_type_conveyor: Continuous rack/flight conveyor tunnel washer (Hobart FT1000 / Meiko M-iQ style)
                          with dual wash/rinse chambers, insulated inspection doors, digital wash telemetry
                          touch console, steam condenser hood, and pre-heat booster manifold.
  - undercounter_bar: Compact commercial under-counter glass & dish washer (Meiko UPster / Hobart style)
                      for bar or bistro service with brushed stainless pull-down door, digital status display,
                      and twin chemical detergent/rinse-aid dosing tubes with canisters.

Real dimensions:
  - pass_through_hood: ~2100 x 780 x 1850 mm (overall station with tabling and pre-rinse unit).
  - flight_type_conveyor: ~2450 x 820 x 1650 mm.
  - undercounter_bar: ~950 x 620 x 850 mm (unit with adjacent chemical canisters).
  - Hobart / Winterhalter / Meiko / Jackson DishStar standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (operator stands at -Y facing equipment).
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
    # Stainless & Metals
    m_stainless = std._principled("stainless_commercial_304", S("#D0D4D8"), rough=0.18, metal=1.0, noise=0.02)
    m_steel_brushed = std._principled("steel_brushed", S("#B4B8BC"), rough=0.24, metal=0.95, noise=0.03)
    m_chrome = std.M("chrome")
    m_brass = std.M("brass")
    m_copper = std.M("copper")

    # Insulation & Piping
    m_insul_black = std._principled("pipe_insulation_black", S("#18191B"), rough=0.65, noise=0.08)
    m_label_preheat = std._principled("label_preheat_feed_55C", S("#0288D1"), rough=0.30, emis=S("#0288D1"), emis_s=1.2)
    m_pvc_curtain = std._principled("pvc_splash_curtain", S("#5B8CA8"), rough=0.25, trans=0.75, ior=1.49, alpha=0.85)

    # Plastics & Synthetics
    m_dish_rack_blue = std._principled("dish_rack_polypropylene", S("#1976D2"), rough=0.45)
    m_hdpe_white = std._principled("hdpe_canister_white", S("#E0E3E6"), rough=0.35, trans=0.25)
    m_detergent_red = std._principled("chemical_detergent_red", S("#D32F2F"), rough=0.30)
    m_rinse_blue = std._principled("chemical_rinse_blue", S("#0288D1"), rough=0.30)
    m_tube_clear = std._principled("pvc_tubing_clear", S("#CFD8DC"), rough=0.20, trans=0.80, alpha=0.7)

    # Displays & Controls
    m_screen_bg = std._principled("digital_screen_glass", S("#0A0C0E"), rough=0.08, coat=1.0)
    m_led_telemetry = std._principled("led_telemetry_cyan", S("#00E5FF"), rough=0.2, emis=S("#00E5FF"), emis_s=3.0)
    m_led_green = std._principled("led_status_green", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=3.0)
    m_led_amber = std._principled("led_status_amber", S("#FFB300"), rough=0.2, emis=S("#FFB300"), emis_s=2.5)
    m_rubber = std.M("rubber")

    return dict(
        stainless=m_stainless,
        steel_brushed=m_steel_brushed,
        chrome=m_chrome,
        brass=m_brass,
        copper=m_copper,
        insul_black=m_insul_black,
        label_preheat=m_label_preheat,
        pvc_curtain=m_pvc_curtain,
        dish_rack_blue=m_dish_rack_blue,
        hdpe_white=m_hdpe_white,
        detergent_red=m_detergent_red,
        rinse_blue=m_rinse_blue,
        tube_clear=m_tube_clear,
        screen_bg=m_screen_bg,
        led_telemetry=m_led_telemetry,
        led_green=m_led_green,
        led_amber=m_led_amber,
        rubber=m_rubber,
    )

# ---------------------------------------------------------------- Variant 1: pass_through_hood
def build_pass_through_hood(x_offset, M):
    root = std.root("commercial_dishwasher__pass_through_hood", loc=(x_offset, 0, 0))

    # Overall Station: Center hood dishwasher (650 x 750 mm), Left scrap table (720 x 720 mm),
    # Right exit table (720 x 720 mm). Total width: 2.10 m.

    # 1. Center Pass-Through Dishwasher Machine (loc X = 0.0)
    # 4 Heavy stainless adjustable tubular legs
    for lx in (-0.28, 0.28):
        for ly in (-0.32, 0.32):
            cyl_axis(f"center_leg_{lx}_{ly}", 0.025, 0.400, (lx, ly, 0.200), M["stainless"], root, verts=16, bev=0.002)
            cyl_axis(f"center_foot_{lx}_{ly}", 0.035, 0.025, (lx, ly, 0.012), M["steel_brushed"], root, verts=18, bev=0.002)

    # Lower machine cabinet base housing wash pump and booster heater (0.64 x 0.72 x 0.45 m at Z = 0.42 m)
    std.rbox("lower_cabinet_base", (0.64, 0.72, 0.450), (0, 0, 0.425), mat=M["stainless"], parent=root, bev=0.004)
    # Removable front maintenance service panel
    std.rbox("service_panel_front", (0.58, 0.020, 0.380), (0, -0.365, 0.425), mat=M["steel_brushed"], parent=root, bev=0.002)
    # Drain valve lever handle
    cyl_axis("drain_lever", 0.008, 0.080, (0.22, -0.380, 0.250), M["chrome"], root, axis="Y", verts=12)

    # Wash Tank Frame & Rack Glide Chamber (Z = 0.65 to 0.90 m)
    std.rbox("wash_tank_basin", (0.65, 0.74, 0.250), (0, 0, 0.775), mat=M["stainless"], parent=root, bev=0.004)
    # Internal dish rack guide tracks (holds 500x500 mm commercial rack)
    std.rbox("rack_glide_left", (0.025, 0.60, 0.030), (-0.28, 0, 0.890), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("rack_glide_right", (0.025, 0.60, 0.030), (0.28, 0, 0.890), mat=M["stainless"], parent=root, bev=0.002)

    # Top Lift Hood (Double-skin insulated stainless steel, Z = 0.90 to 1.50 m)
    std.rbox("lift_hood_body", (0.65, 0.74, 0.580), (0, 0, 1.190), mat=M["stainless"], parent=root, bev=0.006)
    # Hood lifting handle: Full wrap-around tubular handle spanning front and both sides
    cyl_axis("hood_handle_front", 0.012, 0.700, (0, -0.420, 1.050), M["stainless"], root, axis="X", verts=16)
    cyl_axis("hood_handle_left", 0.012, 0.700, (-0.355, -0.070, 1.050), M["stainless"], root, axis="Y", verts=16)
    cyl_axis("hood_handle_right", 0.012, 0.700, (0.355, -0.070, 1.050), M["stainless"], root, axis="Y", verts=16)
    # Rear counterbalancing spring cylinders
    cyl_axis("counter_spring_l", 0.022, 0.450, (-0.25, 0.390, 1.250), M["steel_brushed"], root, verts=16)
    cyl_axis("counter_spring_r", 0.022, 0.450, (0.25, 0.390, 1.250), M["steel_brushed"], root, verts=16)

    # Top Digital Touch Screen & Temperature Telemetry (Z = 1.48 m)
    std.rbox("control_fascia_hood", (0.45, 0.030, 0.090), (0, -0.375, 1.480), mat=M["screen_bg"], parent=root, bev=0.002)
    # LED readouts: Wash 65°C / Rinse 82°C
    std.rbox("led_temp_wash", (0.09, 0.005, 0.035), (-0.12, -0.392, 1.480), mat=M["led_telemetry"], parent=root)
    std.rbox("led_temp_rinse", (0.09, 0.005, 0.035), (0.02, -0.392, 1.480), mat=M["led_telemetry"], parent=root)
    cyl_axis("led_status_cycle", 0.010, 0.006, (0.16, -0.392, 1.480), M["led_green"], root, axis="Y", verts=14)

    # Standard commercial polypropylene dish rack seated on rails inside
    std.rbox("dish_rack_frame", (0.50, 0.50, 0.100), (0, 0, 0.950), mat=M["dish_rack_blue"], parent=root, bev=0.004)
    # Dish rack plate pegs
    for pxi in range(5):
        for pyi in range(5):
            px = -0.18 + pxi * 0.09
            py = -0.18 + pyi * 0.09
            cyl_axis(f"rack_peg_{pxi}_{pyi}", 0.005, 0.080, (px, py, 0.980), M["dish_rack_blue"], root, verts=8)

    # 2. Left Entry Scrap Table & Overhead Pre-Rinse Unit (loc X = -0.72)
    # 4 Stainless table legs & undershelf
    for tx in (-1.02, -0.42):
        for ty in (-0.32, 0.32):
            cyl_axis(f"scrap_leg_{tx}_{ty}", 0.020, 0.850, (tx, ty, 0.425), M["stainless"], root, verts=14)
            cyl_axis(f"scrap_foot_{tx}_{ty}", 0.030, 0.020, (tx, ty, 0.010), M["steel_brushed"], root, verts=14)
    # Undershelf for dirty dish racks
    std.rbox("scrap_undershelf", (0.68, 0.68, 0.025), (-0.72, 0, 0.180), mat=M["stainless"], parent=root, bev=0.002)
    # Scrap sorting tabletop with raised splash rims
    std.rbox("scrap_tabletop", (0.72, 0.74, 0.040), (-0.72, 0, 0.880), mat=M["stainless"], parent=root, bev=0.003)
    std.rbox("scrap_backsplash", (0.72, 0.030, 0.250), (-0.72, 0.360, 1.025), mat=M["stainless"], parent=root, bev=0.002)
    # Deep scrap sink well (450 x 450 x 280 mm)
    std.rbox("scrap_sink_bowl", (0.45, 0.45, 0.280), (-0.72, 0, 0.720), mat=M["steel_brushed"], parent=root, bev=0.010)
    # Perforated stainless scrap basket inside sink
    std.rbox("scrap_basket", (0.42, 0.42, 0.120), (-0.72, 0, 0.760), mat=M["stainless"], parent=root, bev=0.004)

    # Overhead Pre-Rinse Spray Arm Unit (deck mounted on backsplash at X = -0.72)
    cyl_axis("prerinse_deck_mount", 0.025, 0.040, (-0.72, 0.330, 0.920), M["chrome"], root, axis="Z", verts=16)
    cyl_axis("prerinse_mixer_body", 0.022, 0.180, (-0.72, 0.330, 0.980), M["chrome"], root, axis="X", verts=16)
    cyl_axis("prerinse_handle_hot", 0.018, 0.045, (-0.82, 0.330, 0.980), M["chrome"], root, axis="X", verts=14)
    cyl_axis("prerinse_handle_cold", 0.018, 0.045, (-0.62, 0.330, 0.980), M["chrome"], root, axis="X", verts=14)
    # Tall vertical chrome riser column (Ø22 mm, 650 mm tall to Z = 1.63 m)
    cyl_axis("prerinse_riser", 0.011, 0.650, (-0.72, 0.330, 1.305), M["chrome"], root, axis="Z", verts=16)
    cyl_axis("prerinse_wall_bracket", 0.008, 0.120, (-0.72, 0.360, 1.450), M["chrome"], root, axis="Y", verts=12)
    # Heavy spring goose-neck overhead arch
    cyl_axis("prerinse_spring", 0.024, 0.320, (-0.72, 0.280, 1.740), M["chrome"], root, axis="Z", verts=20)
    # Flexible spray hose hanging down with squeeze spray valve
    cyl_axis("prerinse_drop_hose", 0.009, 0.480, (-0.72, 0.180, 1.450), M["steel_brushed"], root, axis="Z", verts=12)
    cyl_axis("prerinse_spray_valve", 0.018, 0.140, (-0.72, 0.180, 1.180), M["chrome"], root, axis="Z", verts=16, bev=0.002)
    std.rbox("prerinse_trigger", (0.015, 0.040, 0.080), (-0.72, 0.155, 1.180), mat=M["rubber"], parent=root, bev=0.002)

    # 3. Right Exit Clean Dish Sorting Table (loc X = 0.72)
    for tx in (0.42, 1.02):
        for ty in (-0.32, 0.32):
            cyl_axis(f"exit_leg_{tx}_{ty}", 0.020, 0.850, (tx, ty, 0.425), M["stainless"], root, verts=14)
            cyl_axis(f"exit_foot_{tx}_{ty}", 0.030, 0.020, (tx, ty, 0.010), M["steel_brushed"], root, verts=14)
    # Exit table surface with tubular rack glide tracks
    std.rbox("exit_tabletop", (0.72, 0.74, 0.040), (0.72, 0, 0.880), mat=M["stainless"], parent=root, bev=0.003)
    std.rbox("exit_backsplash", (0.72, 0.030, 0.250), (0.72, 0.360, 1.025), mat=M["stainless"], parent=root, bev=0.002)
    # End rack stop bracket to prevent racks from sliding off
    std.rbox("exit_end_stop", (0.025, 0.65, 0.060), (1.07, 0, 0.920), mat=M["stainless"], parent=root, bev=0.002)
    # Clean rack on exit table
    std.rbox("clean_dish_rack", (0.50, 0.50, 0.100), (0.72, 0, 0.950), mat=M["dish_rack_blue"], parent=root, bev=0.004)

    # 4. CRITICAL: AVITOR 55-60°C Pre-Heat Booster Connection & Feed Pipe
    # Rear booster cylinder under machine (electric 82°C sanitizing final rinse booster)
    cyl_axis("booster_tank", 0.110, 0.320, (0.15, 0.280, 0.420), M["steel_brushed"], root, axis="Z", verts=20, bev=0.003)
    # Insulated Hot Water Feed Pipe from AVITOR Heat Pump (55-60°C pre-heat feed)
    cyl_axis("preheat_pipe_inlet", 0.022, 0.400, (-0.20, 0.380, 0.400), M["insul_black"], root, axis="Z", verts=16)
    cyl_axis("preheat_pipe_elbow", 0.022, 0.200, (-0.20, 0.300, 0.580), M["insul_black"], root, axis="Y", verts=16)
    # Prominent Blue AVITOR Pre-Heat Identification Collar Label
    cyl_axis("preheat_label_collar", 0.026, 0.080, (-0.20, 0.380, 0.340), M["label_preheat"], root, axis="Z", verts=18)

    # Utility Ports
    p_preheat = bpy.data.objects.new("PORT_water_preheat_55C", None)
    p_preheat.empty_display_type = "PLAIN_AXES"
    p_preheat.location = (-0.20, 0.40, 0.22)
    std._link(p_preheat, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0.00, 0.20, 0.12)
    std._link(p_drain, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.28, 0.35, 0.35)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: flight_type_conveyor
def build_flight_type_conveyor(x_offset, M):
    root = std.root("commercial_dishwasher__flight_type_conveyor", loc=(x_offset, 0, 0))

    # Real dimensions: 2.45 m wide, 0.82 m deep, 1.65 m total height.
    # Continuous tunnel washer with Pre-Wash, Wash, and Sanitizing Final Rinse zones.

    # 1. Heavy tubular stainless legs with flanged feet (6 legs)
    for lx in (-1.10, 0.0, 1.10):
        for ly in (-0.35, 0.35):
            cyl_axis(f"tunnel_leg_{lx}_{ly}", 0.026, 0.420, (lx, ly, 0.210), M["stainless"], root, verts=16, bev=0.002)
            cyl_axis(f"tunnel_foot_{lx}_{ly}", 0.045, 0.020, (lx, ly, 0.010), M["steel_brushed"], root, verts=18, bev=0.002)

    # 2. Lower Enclosed Tank Base (2.42 x 0.78 x 0.48 m at Z = 0.45 m)
    # Holds dual wash tanks, pump motors, and booster heating systems
    std.rbox("tunnel_lower_base", (2.42, 0.78, 0.480), (0, 0, 0.450), mat=M["stainless"], parent=root, bev=0.006)
    # Maintenance access doors on front lower base
    for di, dx in enumerate((-0.75, 0.0, 0.75)):
        std.rbox(f"base_access_door_{di}", (0.64, 0.020, 0.400), (dx, -0.395, 0.450), mat=M["steel_brushed"], parent=root, bev=0.003)
        cyl_axis(f"base_door_latch_{di}", 0.014, 0.018, (dx + 0.24, -0.408, 0.450), M["chrome"], root, axis="Y", verts=14)

    # 3. Main Dishwashing Tunnel Chamber (Z = 0.69 to 1.45 m)
    std.rbox("tunnel_main_body", (2.45, 0.80, 0.760), (0, 0, 1.070), mat=M["stainless"], parent=root, bev=0.008)

    # Continuous internal conveyor rack track spanning full width
    std.rbox("conveyor_track_bed", (2.44, 0.58, 0.040), (0, 0, 0.760), mat=M["steel_brushed"], parent=root, bev=0.002)
    # Conveyor drive fingers / flight pegs
    for cxi in range(16):
        cx = -1.15 + cxi * 0.15
        for cyi in (-0.18, 0.18):
            cyl_axis(f"conveyor_peg_{cxi}_{cyi}", 0.006, 0.035, (cx, cyi, 0.795), M["stainless"], root, verts=10)

    # Front double-walled insulated inspection & clean-out doors (2 large swing/lift doors)
    for side, dx in (("wash_door", -0.55), ("rinse_door", 0.55)):
        std.rbox(f"inspection_door_{side}", (0.95, 0.030, 0.580), (dx, -0.410, 1.070), mat=M["stainless"], parent=root, bev=0.005)
        # Heavy ergonomic tubular door handle
        cyl_axis(f"insp_handle_{side}", 0.014, 0.750, (dx, -0.455, 1.250), M["stainless"], root, axis="X", verts=18)
        for hx in (dx - 0.32, dx + 0.32):
            cyl_axis(f"insp_post_{side}_{hx}", 0.015, 0.040, (hx, -0.435, 1.250), M["stainless"], root, axis="Y", verts=14)
        # Double inspection window (heat-resistant tempered viewing glass)
        std.rbox(f"insp_window_{side}", (0.35, 0.015, 0.220), (dx, -0.415, 1.020), mat=M["screen_bg"], parent=root, bev=0.002)

    # Tunnel Entry and Exit Openings with Flexible PVC Splash Curtains
    for side, dx in (("entry", -1.21), ("exit", 1.21)):
        # Tunnel portal opening rim
        std.rbox(f"portal_rim_{side}", (0.040, 0.62, 0.520), (dx, 0, 1.030), mat=M["steel_brushed"], parent=root, bev=0.003)
        # Slitted translucent blue PVC splash curtain strips (prevents water spray from escaping)
        for ci in range(5):
            cy = -0.22 + ci * 0.11
            std.rbox(f"curtain_strip_{side}_{ci}", (0.006, 0.100, 0.420), (dx, cy, 0.980), mat=M["pvc_curtain"], parent=root, bev=0.001)

    # 4. Top Steam Extraction Canopy & Heat Recovery Vapor Condenser (Z = 1.45 to 1.75 m)
    std.rbox("steam_canopy_hood", (2.42, 0.72, 0.200), (0, 0, 1.550), mat=M["stainless"], parent=root, bev=0.005)
    # Dual exhaust steam spigots (Ø200 mm)
    cyl_axis("steam_exhaust_1", 0.100, 0.120, (-0.80, 0, 1.710), M["stainless"], root, verts=24, bev=0.002)
    cyl_axis("steam_exhaust_2", 0.100, 0.120, (0.80, 0, 1.710), M["stainless"], root, verts=24, bev=0.002)

    # 5. Modern Digital Wash Telemetry Console (Z = 1.45 m, center front)
    # Angled telemetry housing
    std.rbox("telemetry_housing", (0.65, 0.080, 0.180), (0, -0.430, 1.440), mat=M["steel_brushed"], parent=root, bev=0.003, rot=(math.radians(-15), 0, 0))
    # Full HD glass capacitive display screen
    std.rbox("telemetry_screen", (0.58, 0.015, 0.140), (0, -0.472, 1.440), mat=M["screen_bg"], parent=root, bev=0.002, rot=(math.radians(-15), 0, 0))
    # Digital telemetry readouts: Wash 65°C, Rinse 84°C, AVITOR Pre-Heat 58°C
    std.rbox("telemetry_readout_1", (0.14, 0.005, 0.040), (-0.18, -0.485, 1.460), mat=M["led_telemetry"], parent=root, rot=(math.radians(-15), 0, 0))
    std.rbox("telemetry_readout_2", (0.14, 0.005, 0.040), (0.00, -0.485, 1.460), mat=M["led_telemetry"], parent=root, rot=(math.radians(-15), 0, 0))
    std.rbox("telemetry_readout_3", (0.14, 0.005, 0.040), (0.18, -0.485, 1.460), mat=M["label_preheat"], parent=root, rot=(math.radians(-15), 0, 0))
    cyl_axis("telemetry_status_lamp", 0.012, 0.006, (-0.22, -0.480, 1.400), M["led_green"], root, rot=(math.radians(-15), 0, 0), verts=14)

    # 6. CRITICAL: Pre-Heat Booster Manifold with AVITOR 55-60°C Hot Water Feed Lines
    # Electric sanitizing final booster tank (for 84°C final rinse)
    cyl_axis("electric_final_booster", 0.130, 0.450, (0.80, 0.280, 0.440), M["steel_brushed"], root, axis="Z", verts=22, bev=0.003)
    # Pre-Heat distribution manifold pipe (insulated black elastomeric foam)
    cyl_axis("preheat_manifold_main", 0.025, 1.600, (0.10, 0.380, 0.380), M["insul_black"], root, axis="X", verts=18)
    # Feeder riser pipe
    cyl_axis("preheat_riser_pipe", 0.025, 0.300, (-0.60, 0.380, 0.250), M["insul_black"], root, axis="Z", verts=16)
    # Prominent AVITOR 55-60°C Pre-Heat Identification Label Collar
    cyl_axis("preheat_label_band", 0.030, 0.140, (-0.60, 0.380, 0.240), M["label_preheat"], root, axis="Z", verts=20)

    # Side chemical dosing pumps (detergent & rinse-aid automatic peristaltic pumps)
    std.rbox("dosing_pump_box", (0.22, 0.12, 0.260), (-1.22, -0.10, 0.550), mat=M["stainless"], parent=root, bev=0.002)
    cyl_axis("dosing_pump_head_1", 0.030, 0.030, (-1.22, -0.165, 0.620), M["chrome"], root, axis="Y", verts=16)
    cyl_axis("dosing_pump_head_2", 0.030, 0.030, (-1.22, -0.165, 0.480), M["chrome"], root, axis="Y", verts=16)

    # Dish racks entering and exiting conveyor
    std.rbox("conveyor_rack_entry", (0.50, 0.50, 0.100), (-0.85, 0, 0.830), mat=M["dish_rack_blue"], parent=root, bev=0.004)
    std.rbox("conveyor_rack_exit", (0.50, 0.50, 0.100), (0.85, 0, 0.830), mat=M["dish_rack_blue"], parent=root, bev=0.004)

    # Utility Ports
    p_preheat = bpy.data.objects.new("PORT_water_preheat_55C", None)
    p_preheat.empty_display_type = "PLAIN_AXES"
    p_preheat.location = (-0.60, 0.40, 0.15)
    std._link(p_preheat, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0.00, 0.30, 0.15)
    std._link(p_drain, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.95, 0.35, 0.30)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 3: undercounter_bar
def build_undercounter_bar(x_offset, M):
    root = std.root("commercial_dishwasher__undercounter_bar", loc=(x_offset, 0, 0))

    # Dimensions: 600 mm W x 620 mm D x 850 mm H (standard commercial undercounter height).
    # Plus adjacent chemical canister station (300 mm width). Total envelope ~950 x 620 x 850 mm.

    # 1. Adjustable stainless steel leveling feet (4 feet)
    for lx in (-0.26, 0.26):
        for ly in (-0.26, 0.26):
            cyl_axis(f"bar_leg_{lx}_{ly}", 0.020, 0.080, (lx, ly, 0.040), M["stainless"], root, verts=14, bev=0.002)
            cyl_axis(f"bar_foot_{lx}_{ly}", 0.030, 0.015, (lx, ly, 0.008), M["steel_brushed"], root, verts=16, bev=0.002)

    # 2. Heavy 304 Brushed Stainless Cabinet (0.60 x 0.60 x 0.82 m, Z = 0.05 to 0.85 m)
    std.rbox("undercounter_chassis", (0.60, 0.60, 0.800), (0, 0, 0.450), mat=M["stainless"], parent=root, bev=0.005)

    # Counterbalanced double-walled insulated pull-down door (Z = 0.10 to 0.72 m)
    std.rbox("pulldown_door", (0.58, 0.030, 0.610), (0, -0.300, 0.415), mat=M["steel_brushed"], parent=root, bev=0.004)
    # Recessed full-width flush stainless door handle
    std.rbox("door_handle_recess", (0.50, 0.025, 0.040), (0, -0.310, 0.680), mat=M["stainless"], parent=root, bev=0.003)
    cyl_axis("door_handle_grip", 0.008, 0.460, (0, -0.315, 0.680), M["steel_brushed"], root, axis="X", verts=14)
    # Door heavy bottom pivot hinges
    for hx in (-0.28, 0.28):
        cyl_axis(f"door_pivot_{hx}", 0.012, 0.035, (hx, -0.300, 0.120), M["stainless"], root, axis="X", verts=12)

    # 3. Top Digital Glass Touch Display Fascia (Z = 0.75 to 0.84 m)
    std.rbox("bar_display_panel", (0.58, 0.025, 0.080), (0, -0.300, 0.790), mat=M["screen_bg"], parent=root, bev=0.002)
    # Large multi-color status ring indicator (Green = ready)
    cyl_axis("bar_status_ring", 0.025, 0.006, (0, -0.314, 0.790), M["led_green"], root, axis="Y", verts=22)
    cyl_axis("bar_status_center", 0.016, 0.008, (0, -0.315, 0.790), M["screen_bg"], root, axis="Y", verts=18)
    # Temperature telemetry readouts (Wash 60°C / Rinse 82°C)
    std.rbox("bar_temp_wash", (0.07, 0.005, 0.022), (-0.16, -0.314, 0.790), mat=M["led_telemetry"], parent=root)
    std.rbox("bar_temp_rinse", (0.07, 0.005, 0.022), (0.16, -0.314, 0.790), mat=M["led_telemetry"], parent=root)

    # 4. Internal Components (Wash Arms & Glass Rack)
    # Glass rack inside
    std.rbox("bar_glass_rack", (0.48, 0.48, 0.080), (0, 0, 0.380), mat=M["dish_rack_blue"], parent=root, bev=0.003)
    # Upper and lower rotating stainless wash/rinse arms
    for az, name in ((0.180, "lower_arm"), (0.650, "upper_arm")):
        cyl_axis(f"wash_arm_hub_{name}", 0.030, 0.025, (0, 0, az), M["stainless"], root, verts=18)
        std.rbox(f"wash_arm_blade_{name}", (0.42, 0.035, 0.015), (0, 0, az), mat=M["stainless"], parent=root, bev=0.002)
        # Anti-clog spray nozzles along blade
        for ni, nx in enumerate((-0.18, -0.09, 0.09, 0.18)):
            cyl_axis(f"arm_nozzle_{name}_{ni}", 0.005, 0.010, (nx, 0, az + (0.010 if "lower" in name else -0.010)), M["brass"], root, verts=10)

    # 5. Twin Chemical Detergent & Rinse-Aid Dosing Station (loc X = 0.42)
    # Detergent Canister (Red, 5-litre HDPE commercial canister)
    std.rbox("canister_detergent", (0.14, 0.18, 0.280), (0.40, -0.12, 0.140), mat=M["hdpe_white"], parent=root, bev=0.008)
    cyl_axis("canister_cap_det", 0.024, 0.020, (0.40, -0.12, 0.290), M["detergent_red"], root, verts=18)
    # Rinse-Aid Canister (Blue, 5-litre HDPE commercial canister)
    std.rbox("canister_rinse", (0.14, 0.18, 0.280), (0.40, 0.12, 0.140), mat=M["hdpe_white"], parent=root, bev=0.008)
    cyl_axis("canister_cap_rinse", 0.024, 0.020, (0.40, 0.12, 0.290), M["rinse_blue"], root, verts=18)

    # Flexible clear chemical suction tubes routing into the dishwasher side
    for ci, (cy, col) in enumerate(((-0.12, M["detergent_red"]), (0.12, M["rinse_blue"]))):
        cyl_axis(f"suction_tube_vert_{ci}", 0.006, 0.350, (0.40, cy, 0.320), M["tube_clear"], root, axis="Z", verts=12)
        cyl_axis(f"suction_tube_horiz_{ci}", 0.006, 0.120, (0.34, cy, 0.500), M["tube_clear"], root, axis="X", verts=12)
        cyl_axis(f"tube_entry_grommet_{ci}", 0.012, 0.010, (0.295, cy, 0.500), M["rubber"], root, axis="X", verts=14)

    # 6. CRITICAL: AVITOR 55-60°C Pre-Heat Inlet Pipe (Rear)
    # Insulated hot water inlet pipe at rear
    cyl_axis("bar_preheat_pipe", 0.020, 0.350, (-0.15, 0.310, 0.350), M["insul_black"], root, axis="Z", verts=16)
    cyl_axis("bar_preheat_elbow", 0.020, 0.100, (-0.15, 0.260, 0.520), M["insul_black"], root, axis="Y", verts=14)
    # Blue AVITOR 55-60°C identification label collar
    cyl_axis("bar_preheat_label", 0.024, 0.080, (-0.15, 0.310, 0.280), M["label_preheat"], root, axis="Z", verts=18)

    # Internal auxiliary electric sanitizing booster cylinder (Z = 0.25 m)
    cyl_axis("bar_electric_booster", 0.090, 0.260, (0.12, 0.15, 0.250), M["steel_brushed"], root, axis="Z", verts=18, bev=0.002)

    # Utility Ports
    p_preheat = bpy.data.objects.new("PORT_water_preheat_55C", None)
    p_preheat.empty_display_type = "PLAIN_AXES"
    p_preheat.location = (-0.15, 0.32, 0.20)
    std._link(p_preheat, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0.05, 0.25, 0.08)
    std._link(p_drain, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (-0.22, 0.28, 0.25)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building commercial_dishwasher (3 variants)...")
    r_hood      = build_pass_through_hood(0.0, M)
    r_conveyor  = build_flight_type_conveyor(2.8, M)
    r_bar       = build_undercounter_bar(5.2, M)
    roots = [r_hood, r_conveyor, r_bar]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total commercial_dishwasher tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("commercial_dishwasher", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.30)
    elapsed = time.time() - t0
    print(f"FINISHED commercial_dishwasher: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
