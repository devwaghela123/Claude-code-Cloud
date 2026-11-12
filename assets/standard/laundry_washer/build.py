"""AVITOR Standard Kit: laundry_washer (Commercial Laundry pack, asset #53).
Commercial front-load laundry washer-extractor.

Variants:
  - freestanding_rigid_mount: Heavy commercial washer on raised concrete inertia base, stainless steel drum door
                              with heavy clamp latch, top detergent hopper, hot/cold supply valves, AVITOR 55-60°C feed.
  - high_spin_soft_mount: Modern high-spin soft-mount washer with internal suspension dampening springs, digital
                          touchscreen controller, front service panel, high-extraction G-force rating.
  - stacked_commercial_pair: Commercial stacked washer over matching high-capacity dryer unit with twin glass doors,
                             dual digital payment/control terminals, and dryer exhaust ducting.

Real dimensions:
  - freestanding_rigid_mount: 920 x 1050 x 1560 mm (including concrete inertia base).
  - high_spin_soft_mount: 880 x 1000 x 1480 mm.
  - stacked_commercial_pair: 820 x 980 x 2060 mm.
  - Standards: Alliance Laundry Systems (Speed Queen / UniMac UW-series), Milnor 30022, Electrolux Professional Line 6000.

Origin: (0, 0, 0) at floor centre. Front faces -Y (door and controls face -Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=32, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def mats():
    S = std._srgb
    m_stainless = std.M("stainless")
    m_steel_brushed = std.M("steel_brushed")
    m_chrome = std.M("chrome")
    m_galv = std.M("galvanized")
    m_dark_chassis = std._principled("washer_dark_chassis", S("#1E2022"), rough=0.45, noise=0.05)
    m_concrete = std._principled("concrete_base_plinth", S("#7A7E82"), rough=0.85, noise=0.15, bump=0.18)
    m_glass = std.M("glass")
    m_gasket = std._principled("rubber_door_gasket", S("#111213"), rough=0.75, noise=0.04)
    m_white_enamel = std.M("white_gloss")
    m_screen_glass = std.M("screen_off")
    m_touch_ui = std._principled("touchscreen_ui_wash", S("#0A1420"), rough=0.1, emis=S("#1C6EB4"), emis_s=5.0)
    m_led_green = std._principled("led_indicator_green", S("#107020"), rough=0.2, emis=(0.1, 1.0, 0.2), emis_s=8.0)
    m_led_red = std._principled("led_indicator_red", S("#701010"), rough=0.2, emis=(1.0, 0.1, 0.1), emis_s=8.0)
    m_led_blue = std.M("led_blue")
    m_brass = std.M("brass")
    m_valve_red = std._principled("valve_avitor_hot", S("#C0281E"), rough=0.35, noise=0.04)
    m_valve_blue = std._principled("valve_cold_water", S("#1A58A0"), rough=0.35, noise=0.04)
    m_spring_steel = std._principled("spring_steel_black", S("#25282B"), rough=0.3, metal=0.85)

    return dict(
        stainless=m_stainless,
        steel_brushed=m_steel_brushed,
        chrome=m_chrome,
        galv=m_galv,
        dark_chassis=m_dark_chassis,
        concrete=m_concrete,
        glass=m_glass,
        gasket=m_gasket,
        white_enamel=m_white_enamel,
        screen_glass=m_screen_glass,
        touch_ui=m_touch_ui,
        led_green=m_led_green,
        led_red=m_led_red,
        led_blue=m_led_blue,
        brass=m_brass,
        valve_red=m_valve_red,
        valve_blue=m_valve_blue,
        spring_steel=m_spring_steel,
    )

# ---------------------------------------------------------------- Variant 1: Freestanding Rigid Mount
def build_freestanding_rigid(x_off, M):
    root = std.root("laundry_washer__freestanding_rigid_mount", loc=(x_off, 0, 0))

    # 1. Poured Concrete Inertia Foundation Block (940 x 1060 x 120 mm)
    std.rbox("inertia_concrete_block", (0.940, 1.060, 0.120), (0, 0, 0.060), mat=M["concrete"], parent=root, bev=0.010, seg=3)
    # 4 Anchor Corner Steel Angle Brackets & Hold-Down Studs
    for cx, cy in ((-0.430, -0.480), (0.430, -0.480), (-0.430, 0.480), (0.430, 0.480)):
        std.rbox(f"anchor_bracket_{cx}_{cy}", (0.070, 0.070, 0.050), (cx, cy, 0.145), mat=M["galv"], parent=root, bev=0.003)
        cyl_axis(f"anchor_stud_{cx}_{cy}", 0.012, 0.070, (cx, cy, 0.160), mat=M["galv"], parent=root, axis="Z", verts=16)
        cyl_axis(f"anchor_hex_nut_{cx}_{cy}", 0.020, 0.022, (cx, cy, 0.180), mat=M["galv"], parent=root, axis="Z", verts=6)

    # 2. Heavy Heavy-Gauge Stainless Steel 304 Outer Cabinet (900 x 1020 x 1440 mm, Z = 0.120 to 1.560 m)
    # Main outer wrapper cabinet
    std.rbox("rigid_cabinet_body", (0.900, 1.020, 1.440), (0, 0, 0.840), mat=M["stainless"], parent=root, bev=0.008, seg=3)
    # Side panel structural stiffener bead reveals (pressed recesses)
    for sx in (-0.452, 0.452):
        std.rbox(f"side_stiffener_groove_{sx}", (0.006, 0.820, 0.700), (sx, 0.020, 0.800), mat=M["steel_brushed"], parent=root, bev=0.002)

    # 3. Front Fascia & Ergonomic Angled Top Header (Z = 1.340 to 1.560 m, front Y = -0.510)
    std.rbox("top_hopper_panel", (0.890, 0.320, 0.060), (0, -0.350, 1.570), mat=M["stainless"], parent=root, bev=0.004)
    # 4 Detergent / Chemical Dispenser Hopper Flaps (top flush)
    for hx in (-0.300, -0.100, 0.100, 0.300):
        std.rbox(f"hopper_lid_{hx}", (0.160, 0.220, 0.015), (hx, -0.350, 1.605), mat=M["steel_brushed"], parent=root, bev=0.003)
        # Small hopper finger grip
        std.rbox(f"hopper_grip_{hx}", (0.060, 0.025, 0.012), (hx, -0.430, 1.615), mat=M["dark_chassis"], parent=root, bev=0.002)

    # 4. Control Panel Fascia (front Y = -0.515, Z = 1.380 to 1.530 m)
    std.rbox("control_fascia_plate", (0.860, 0.018, 0.160), (0, -0.515, 1.440), mat=M["dark_chassis"], parent=root, bev=0.003)
    # Industrial Heavy Rotary Cycle Knob
    cyl_axis("cycle_rotary_dial", 0.045, 0.030, (-0.280, -0.530, 1.440), mat=M["chrome"], parent=root, axis="Y", verts=24)
    cyl_axis("cycle_rotary_flange", 0.055, 0.008, (-0.280, -0.520, 1.440), mat=M["dark_chassis"], parent=root, axis="Y", verts=24)
    # Time / Status LED 7-Segment Readout Window
    std.rbox("cycle_timer_display", (0.180, 0.010, 0.080), (-0.020, -0.525, 1.440), mat=M["screen_glass"], parent=root, bev=0.002)
    std.rbox("cycle_timer_active", (0.150, 0.002, 0.050), (-0.020, -0.530, 1.440), mat=M["touch_ui"], parent=root)
    # Status Pilot Lights: Wash, Rinse, Spin, AVITOR Hot Water Active
    for pi, (px, pmat) in enumerate([
        (0.160, M["led_green"]),
        (0.200, M["led_blue"]),
        (0.240, M["led_blue"]),
        (0.280, M["led_red"]),  # AVITOR High Temp wash active
    ]):
        cyl_axis(f"pilot_light_{pi}", 0.010, 0.012, (px, -0.525, 1.455), mat=pmat, parent=root, axis="Y", verts=16)
    # Emergency Mushroom Stop Button
    cyl_axis("e_stop_yellow_shroud", 0.032, 0.012, (0.360, -0.525, 1.435), mat=M["brass"], parent=root, axis="Y", verts=24)
    cyl_axis("e_stop_red_mushroom", 0.025, 0.025, (0.360, -0.535, 1.435), mat=M["led_red"], parent=root, axis="Y", verts=24)

    # 5. Heavy Commercial Cast Door & Drum Chamber (Centre at Y = -0.510, Z = 0.850 m)
    # Outer Door Ring Frame (Cast 316 Stainless Steel, Ø580 mm)
    cyl_axis("door_cast_outer_ring", 0.290, 0.035, (0, -0.515, 0.850), mat=M["chrome"], parent=root, axis="Y", verts=48, bev=0.006)
    cyl_axis("door_rubber_gasket", 0.260, 0.025, (0, -0.505, 0.850), mat=M["gasket"], parent=root, axis="Y", verts=48)
    # Domed Borosilicate Inspection Glass (Heavy Tempered Bowl)
    cyl_axis("door_glass_outer", 0.230, 0.020, (0, -0.520, 0.850), mat=M["glass"], parent=root, axis="Y", verts=36)
    cyl_axis("door_glass_recess", 0.210, 0.040, (0, -0.480, 0.850), mat=M["glass"], parent=root, axis="Y", verts=36)
    # Heavy Cast Door Hinge & Latch Mechanism
    # Heavy Dual Hinge on Left (+X = -0.320 m)
    std.rbox("door_hinge_mount", (0.050, 0.040, 0.240), (-0.315, -0.515, 0.850), mat=M["stainless"], parent=root, bev=0.004)
    cyl_axis("door_hinge_pin_upper", 0.010, 0.060, (-0.315, -0.525, 0.930), mat=M["chrome"], parent=root, axis="Z", verts=16)
    cyl_axis("door_hinge_pin_lower", 0.010, 0.060, (-0.315, -0.525, 0.770), mat=M["chrome"], parent=root, axis="Z", verts=16)
    # Heavy Cam-Action Clamp Latch on Right (+X = 0.310 m)
    std.rbox("door_latch_bracket", (0.040, 0.035, 0.120), (0.300, -0.515, 0.850), mat=M["stainless"], parent=root, bev=0.004)
    std.rbox("door_clamp_handle", (0.024, 0.060, 0.180), (0.325, -0.540, 0.850), mat=M["chrome"], parent=root, bev=0.004)
    cyl_axis("door_handle_pivot", 0.012, 0.045, (0.310, -0.540, 0.850), mat=M["chrome"], parent=root, axis="Z", verts=16)

    # 6. Interior Stainless Steel Perforated Wash Drum Basket
    cyl_axis("drum_perforated_basket", 0.270, 0.420, (0, -0.280, 0.850), mat=M["steel_brushed"], parent=root, axis="Y", verts=36, cap=False)
    # 3 Perforated Wash Lifter Ribs inside Drum
    for ri in range(3):
        rang = ri * (2.0 * math.pi / 3.0)
        rx = 0.200 * math.cos(rang)
        rz = 0.850 + 0.200 * math.sin(rang)
        std.rbox(f"drum_lifter_rib_{ri}", (0.045, 0.380, 0.050), (rx, -0.280, rz), mat=M["stainless"], parent=root,
                 rot=(rang, 0, 0), bev=0.004)

    # 7. Lower Front Service Panel with Removable Fasteners (Z = 0.140 to 0.460 m)
    std.rbox("lower_service_panel", (0.840, 0.015, 0.320), (0, -0.512, 0.300), mat=M["steel_brushed"], parent=root, bev=0.003)
    for fx in (-0.380, 0.380):
        for fz in (0.180, 0.420):
            cyl_axis(f"service_panel_fastener_{fx}_{fz}", 0.010, 0.010, (fx, -0.520, fz), mat=M["chrome"], parent=root, axis="Y", verts=12)

    # 8. Rear Utility Manifold & AVITOR Heat Pump Feed Integration
    # Rear backplate (Y = +0.510 m)
    std.rbox("rear_utility_plate", (0.800, 0.015, 0.400), (0, 0.512, 1.200), mat=M["dark_chassis"], parent=root, bev=0.003)
    # AVITOR Hot Water Supply Valve (55-60°C Direct Wash Feed - Red Valve & Insulated Connection)
    cyl_axis("avitor_hw_flange", 0.035, 0.020, (-0.220, 0.525, 1.300), mat=M["brass"], parent=root, axis="Y", verts=20)
    cyl_axis("avitor_hw_pipe", 0.022, 0.070, (-0.220, 0.560, 1.300), mat=M["valve_red"], parent=root, axis="Y", verts=20)
    std.rbox("avitor_feed_label_plate", (0.120, 0.005, 0.040), (-0.220, 0.522, 1.350), mat=M["valve_red"], parent=root)
    # Cold Water Supply Valve (Blue)
    cyl_axis("cold_water_flange", 0.035, 0.020, (0.000, 0.525, 1.300), mat=M["brass"], parent=root, axis="Y", verts=20)
    cyl_axis("cold_water_pipe", 0.022, 0.070, (0.000, 0.560, 1.300), mat=M["valve_blue"], parent=root, axis="Y", verts=20)
    # Liquid Chemical Dosing Ports (3 Small Polyethylene Tubes)
    for di, dx in enumerate((0.150, 0.200, 0.250)):
        cyl_axis(f"chem_dosing_inlet_{di}", 0.008, 0.050, (dx, 0.540, 1.300), mat=M["galv"], parent=root, axis="Y", verts=12)
    # Bottom Gravity Dump Drain Valve (Large Ø75 mm cast drain pipe)
    cyl_axis("gravity_dump_pipe", 0.045, 0.120, (0.180, 0.460, 0.220), mat=M["dark_chassis"], parent=root, axis="Y", verts=24)
    cyl_axis("gravity_dump_elbow", 0.045, 0.100, (0.180, 0.520, 0.180), mat=M["dark_chassis"], parent=root, axis="Z", verts=24)

    # Empty Connection Ports
    p_hw = bpy.data.objects.new("PORT_avitor_hot_water_inlet", None)
    p_hw.empty_display_type = "PLAIN_AXES"; p_hw.location = (-0.220, 0.595, 1.300)
    std._link(p_hw, root)

    p_cw = bpy.data.objects.new("PORT_cold_water_inlet", None)
    p_cw.empty_display_type = "PLAIN_AXES"; p_cw.location = (0.000, 0.595, 1.300)
    std._link(p_cw, root)

    p_drn = bpy.data.objects.new("PORT_waste_drain", None)
    p_drn.empty_display_type = "PLAIN_AXES"; p_drn.location = (0.180, 0.520, 0.120)
    std._link(p_drn, root)

    return root

# ---------------------------------------------------------------- Variant 2: High Spin Soft Mount
def build_high_spin_soft(x_off, M):
    root = std.root("laundry_washer__high_spin_soft_mount", loc=(x_off, 0, 0))

    # 1. Heavy Anti-Vibration Neoprene Isolation Feet (Floor level Z = 0.0 to 0.040 m)
    for fx, fy in ((-0.380, -0.420), (0.380, -0.420), (-0.380, 0.420), (0.380, 0.420)):
        cyl_axis(f"soft_mount_foot_{fx}_{fy}", 0.045, 0.035, (fx, fy, 0.020), mat=M["gasket"], parent=root, axis="Z", verts=20)
        cyl_axis(f"soft_mount_bolt_{fx}_{fy}", 0.014, 0.030, (fx, fy, 0.045), mat=M["chrome"], parent=root, axis="Z", verts=12)

    # 2. Sleek Contemporary Soft-Mount Outer Cabinet (880 x 1000 x 1440 mm, Z = 0.040 to 1.480 m)
    # Main brushed stainless body
    std.rbox("soft_cabinet_body", (0.880, 1.000, 1.420), (0, 0, 0.750), mat=M["stainless"], parent=root, bev=0.012, seg=3)
    # Lower recessed front plinth toe-kick (Z = 0.040 to 0.140 m)
    std.rbox("soft_plinth_kick", (0.870, 0.100, 0.100), (0, -0.470, 0.090), mat=M["dark_chassis"], parent=root, bev=0.004)

    # Internal suspension dampening details: Heavy helical suspension coil springs (visible in upper chassis side)
    # 2 Upper Heavy Suspension Springs on Side Chassis Brackets
    for sx in (-0.425, 0.425):
        std.rbox(f"suspension_bracket_{sx}", (0.020, 0.080, 0.080), (sx, 0.100, 1.250), mat=M["galv"], parent=root, bev=0.003)
        # Helical spring coils
        for sp_i in range(5):
            std.torus(f"spring_coil_{sx}_{sp_i}", 0.024, 0.005, (sx, 0.100, 1.180 - sp_i * 0.018), mat=M["spring_steel"], parent=root)
        cyl_axis(f"damper_shaft_{sx}", 0.010, 0.140, (sx, 0.100, 1.140), mat=M["chrome"], parent=root, axis="Z", verts=16)

    # 3. Modern Touchscreen Digital Control Console (Angled Ergonomic Top Fascia, Z = 1.300 to 1.480 m)
    std.rbox("soft_console_panel", (0.860, 0.025, 0.160), (0, -0.505, 1.380), mat=M["dark_chassis"], parent=root, bev=0.005)
    # 7-inch High-Resolution Color Touchscreen Interface
    std.rbox("touchscreen_bezel", (0.260, 0.010, 0.120), (-0.120, -0.518, 1.380), mat=M["screen_glass"], parent=root, bev=0.002)
    std.rbox("touchscreen_active_ui", (0.240, 0.002, 0.100), (-0.120, -0.523, 1.380), mat=M["touch_ui"], parent=root)
    # AVITOR Eco-Sanitize 60°C Cycle Badge & Quick Buttons
    std.rbox("avitor_smart_badge", (0.140, 0.008, 0.035), (0.160, -0.518, 1.420), mat=M["valve_red"], parent=root, bev=0.002)
    # Dual Capacitive Soft Buttons (Start/Pause, Stop)
    cyl_axis("btn_start", 0.016, 0.008, (0.120, -0.518, 1.350), mat=M["led_green"], parent=root, axis="Y", verts=20)
    cyl_axis("btn_stop", 0.016, 0.008, (0.180, -0.518, 1.350), mat=M["led_red"], parent=root, axis="Y", verts=20)
    # USB Diagnostic Service Port with Rubber Cap
    std.rbox("usb_service_port", (0.024, 0.006, 0.016), (0.320, -0.516, 1.350), mat=M["gasket"], parent=root)

    # 4. Large Oversized High-Spin Door (Ø620 mm Aperture, Z = 0.780 m, Y = -0.500)
    cyl_axis("soft_door_outer_bezel", 0.310, 0.035, (0, -0.510, 0.780), mat=M["dark_chassis"], parent=root, axis="Y", verts=48, bev=0.006)
    cyl_axis("soft_door_inner_bezel", 0.280, 0.020, (0, -0.522, 0.780), mat=M["chrome"], parent=root, axis="Y", verts=48, bev=0.004)
    cyl_axis("soft_door_glass", 0.240, 0.025, (0, -0.515, 0.780), mat=M["glass"], parent=root, axis="Y", verts=36)
    cyl_axis("soft_pneumatic_seal", 0.260, 0.012, (0, -0.495, 0.780), mat=M["gasket"], parent=root, axis="Y", verts=48)
    # Integrated Ergonomic Flush Door Pull Handle (at right side of door)
    std.rbox("soft_door_handle_recess", (0.040, 0.025, 0.160), (0.275, -0.525, 0.780), mat=M["dark_chassis"], parent=root, bev=0.004)
    std.rbox("soft_door_pull_lever", (0.018, 0.018, 0.130), (0.285, -0.530, 0.780), mat=M["chrome"], parent=root, bev=0.003)
    # Hidden Concealed Heavy Internal Hinge (Left side)
    std.rbox("soft_concealed_hinge", (0.035, 0.030, 0.200), (-0.290, -0.505, 0.780), mat=M["stainless"], parent=root, bev=0.003)

    # 5. Stainless Inner Drum (High-G 400G Extraction Cylinder)
    cyl_axis("soft_inner_drum", 0.285, 0.440, (0, -0.270, 0.780), mat=M["steel_brushed"], parent=root, axis="Y", verts=36, cap=False)
    for ri in range(3):
        rang = ri * (2.0 * math.pi / 3.0) + math.pi / 6.0
        rx = 0.210 * math.cos(rang)
        rz = 0.780 + 0.210 * math.sin(rang)
        std.rbox(f"soft_lifter_{ri}", (0.042, 0.400, 0.048), (rx, -0.270, rz), mat=M["stainless"], parent=root,
                 rot=(rang, 0, 0), bev=0.004)

    # 6. Lower Maintenance Inspection & Filter Access Panel (Z = 0.180 to 0.420 m)
    std.rbox("soft_inspect_panel", (0.820, 0.012, 0.240), (0, -0.506, 0.300), mat=M["stainless"], parent=root, bev=0.004)
    # Coin-turn cam latch fasteners
    for lx in (-0.320, 0.320):
        cyl_axis(f"cam_latch_{lx}", 0.012, 0.010, (lx, -0.514, 0.300), mat=M["chrome"], parent=root, axis="Y", verts=16)

    # 7. Rear Utilities & AVITOR Heat Pump Feed
    std.rbox("soft_rear_panel", (0.820, 0.012, 0.450), (0, 0.502, 1.150), mat=M["dark_chassis"], parent=root, bev=0.004)
    # AVITOR High-Flow Hot Water Inlet Port (55-60°C Feed)
    cyl_axis("soft_avitor_flange", 0.038, 0.022, (-0.200, 0.515, 1.250), mat=M["brass"], parent=root, axis="Y", verts=20)
    cyl_axis("soft_avitor_pipe", 0.024, 0.080, (-0.200, 0.550, 1.250), mat=M["valve_red"], parent=root, axis="Y", verts=20)
    std.rbox("soft_avitor_tag", (0.100, 0.004, 0.035), (-0.200, 0.512, 1.300), mat=M["valve_red"], parent=root)
    # Cold Water Inlet Port
    cyl_axis("soft_cold_flange", 0.038, 0.022, (0.020, 0.515, 1.250), mat=M["brass"], parent=root, axis="Y", verts=20)
    cyl_axis("soft_cold_pipe", 0.024, 0.080, (0.020, 0.550, 1.250), mat=M["valve_blue"], parent=root, axis="Y", verts=20)
    # High-Volume Drain Outlet (Electric Dump Valve Housing)
    std.rbox("soft_drain_valve_box", (0.120, 0.120, 0.120), (0.180, 0.440, 0.220), mat=M["dark_chassis"], parent=root, bev=0.004)
    cyl_axis("soft_drain_outlet", 0.048, 0.100, (0.180, 0.520, 0.220), mat=M["dark_chassis"], parent=root, axis="Y", verts=24)

    # Ports
    p_hw = bpy.data.objects.new("PORT_avitor_hot_water_inlet", None)
    p_hw.empty_display_type = "PLAIN_AXES"; p_hw.location = (-0.200, 0.590, 1.250)
    std._link(p_hw, root)

    p_cw = bpy.data.objects.new("PORT_cold_water_inlet", None)
    p_cw.empty_display_type = "PLAIN_AXES"; p_cw.location = (0.020, 0.590, 1.250)
    std._link(p_cw, root)

    p_drn = bpy.data.objects.new("PORT_waste_drain", None)
    p_drn.empty_display_type = "PLAIN_AXES"; p_drn.location = (0.180, 0.570, 0.220)
    std._link(p_drn, root)

    return root

# ---------------------------------------------------------------- Variant 3: Stacked Commercial Pair
def build_stacked_pair(x_off, M):
    root = std.root("laundry_washer__stacked_commercial_pair", loc=(x_off, 0, 0))

    # Footprint: 820 x 980 x 2060 mm
    # 1. Base Level Leveling Feet (Z = 0.0 to 0.035 m)
    for fx, fy in ((-0.350, -0.400), (0.350, -0.400), (-0.350, 0.400), (0.350, 0.400)):
        cyl_axis(f"stack_foot_{fx}_{fy}", 0.040, 0.030, (fx, fy, 0.015), mat=M["gasket"], parent=root, axis="Z", verts=16)

    # 2. Lower Unit: Commercial Washer-Extractor (820 x 980 x 980 mm, Z = 0.035 to 1.015 m)
    std.rbox("stack_washer_cabinet", (0.820, 0.980, 0.980), (0, 0, 0.525), mat=M["stainless"], parent=root, bev=0.008, seg=3)
    # Lower Washer Door (Ø520 mm, Z = 0.540 m, Y = -0.490)
    cyl_axis("washer_door_bezel", 0.260, 0.030, (0, -0.495, 0.540), mat=M["dark_chassis"], parent=root, axis="Y", verts=44, bev=0.005)
    cyl_axis("washer_door_chrome", 0.235, 0.015, (0, -0.505, 0.540), mat=M["chrome"], parent=root, axis="Y", verts=44, bev=0.003)
    cyl_axis("washer_door_glass", 0.200, 0.020, (0, -0.500, 0.540), mat=M["glass"], parent=root, axis="Y", verts=36)
    std.rbox("washer_door_handle", (0.020, 0.030, 0.120), (0.240, -0.515, 0.540), mat=M["chrome"], parent=root, bev=0.003)
    # Washer Drum visible inside
    cyl_axis("washer_inner_basket", 0.230, 0.380, (0, -0.280, 0.540), mat=M["steel_brushed"], parent=root, axis="Y", verts=32, cap=False)

    # 3. Central Dual Control & Payment Console (Z = 1.015 to 1.185 m)
    std.rbox("stack_middle_console", (0.810, 0.025, 0.170), (0, -0.495, 1.100), mat=M["dark_chassis"], parent=root, bev=0.004)
    # Left: Washer Control Display + Start
    std.rbox("console_washer_screen", (0.150, 0.008, 0.070), (-0.240, -0.508, 1.100), mat=M["screen_glass"], parent=root)
    std.rbox("console_washer_ui", (0.130, 0.002, 0.050), (-0.240, -0.513, 1.100), mat=M["touch_ui"], parent=root)
    cyl_axis("console_washer_btn", 0.014, 0.008, (-0.110, -0.508, 1.100), mat=M["led_green"], parent=root, axis="Y", verts=16)

    # Center: Integrated Contactless Card Reader / Payment Terminal (Tap-to-Pay / Chip Slot)
    std.rbox("payment_terminal_box", (0.120, 0.015, 0.130), (0, -0.510, 1.100), mat=M["dark_chassis"], parent=root, bev=0.003)
    std.rbox("card_reader_screen", (0.090, 0.005, 0.045), (0, -0.518, 1.130), mat=M["screen_glass"], parent=root)
    std.rbox("card_tap_icon", (0.040, 0.002, 0.025), (0, -0.521, 1.130), mat=M["led_blue"], parent=root)
    # EMV Chip Insert Slot
    std.rbox("card_chip_slot", (0.060, 0.004, 0.006), (0, -0.518, 1.060), mat=M["chrome"], parent=root)

    # Right: Dryer Control Display + Start
    std.rbox("console_dryer_screen", (0.150, 0.008, 0.070), (0.240, -0.508, 1.100), mat=M["screen_glass"], parent=root)
    std.rbox("console_dryer_ui", (0.130, 0.002, 0.050), (0.240, -0.513, 1.100), mat=M["touch_ui"], parent=root)
    cyl_axis("console_dryer_btn", 0.014, 0.008, (0.110, -0.508, 1.100), mat=M["led_green"], parent=root, axis="Y", verts=16)

    # 4. Upper Unit: Commercial High-Capacity Dryer (820 x 980 x 875 mm, Z = 1.185 to 2.060 m)
    std.rbox("stack_dryer_cabinet", (0.820, 0.980, 0.875), (0, 0, 1.622), mat=M["stainless"], parent=root, bev=0.008, seg=3)
    # Upper Dryer Door (Ø540 mm, Z = 1.620 m, Y = -0.490)
    cyl_axis("dryer_door_bezel", 0.270, 0.030, (0, -0.495, 1.620), mat=M["dark_chassis"], parent=root, axis="Y", verts=44, bev=0.005)
    cyl_axis("dryer_door_chrome", 0.245, 0.015, (0, -0.505, 1.620), mat=M["chrome"], parent=root, axis="Y", verts=44, bev=0.003)
    cyl_axis("dryer_door_glass", 0.210, 0.020, (0, -0.500, 1.620), mat=M["glass"], parent=root, axis="Y", verts=36)
    std.rbox("dryer_door_handle", (0.020, 0.030, 0.120), (0.250, -0.515, 1.620), mat=M["chrome"], parent=root, bev=0.003)
    # Dryer Drum Interior (Galvanized Steel Tumbler)
    cyl_axis("dryer_galv_tumbler", 0.250, 0.420, (0, -0.260, 1.620), mat=M["galv"], parent=root, axis="Y", verts=32, cap=False)
    # Pull-Out Lint Filter Screen Drawer (at lower front of dryer, Z = 1.250 m)
    std.rbox("lint_filter_drawer", (0.420, 0.015, 0.060), (0, -0.495, 1.250), mat=M["steel_brushed"], parent=root, bev=0.003)
    std.rbox("lint_filter_pull", (0.080, 0.020, 0.015), (0, -0.508, 1.250), mat=M["dark_chassis"], parent=root, bev=0.002)

    # 5. Top Dryer Exhaust Vent Duct Collar (Ø150 mm on top deck, Z = 2.060 m)
    cyl_axis("dryer_exhaust_collar", 0.075, 0.080, (0, 0.240, 2.100), mat=M["galv"], parent=root, axis="Z", verts=24, bev=0.002)

    # 6. Rear Utilities & AVITOR Heat Pump Feed
    # Lower Washer Water Inlets
    cyl_axis("stack_avitor_hw", 0.024, 0.070, (-0.180, 0.525, 0.850), mat=M["valve_red"], parent=root, axis="Y", verts=16)
    std.rbox("stack_avitor_tag", (0.090, 0.004, 0.030), (-0.180, 0.495, 0.900), mat=M["valve_red"], parent=root)
    cyl_axis("stack_cold_water", 0.024, 0.070, (0.000, 0.525, 0.850), mat=M["valve_blue"], parent=root, axis="Y", verts=16)
    # Lower Washer Drain
    cyl_axis("stack_washer_drain", 0.040, 0.080, (0.160, 0.525, 0.200), mat=M["dark_chassis"], parent=root, axis="Y", verts=20)
    # Power Conduits
    std.rbox("power_junction_box", (0.100, 0.040, 0.120), (0.280, 0.510, 1.100), mat=M["galv"], parent=root, bev=0.003)

    # Ports
    p_hw = bpy.data.objects.new("PORT_avitor_hot_water_inlet", None)
    p_hw.empty_display_type = "PLAIN_AXES"; p_hw.location = (-0.180, 0.560, 0.850)
    std._link(p_hw, root)

    p_cw = bpy.data.objects.new("PORT_cold_water_inlet", None)
    p_cw.empty_display_type = "PLAIN_AXES"; p_cw.location = (0.000, 0.560, 0.850)
    std._link(p_cw, root)

    p_drn = bpy.data.objects.new("PORT_waste_drain", None)
    p_drn.empty_display_type = "PLAIN_AXES"; p_drn.location = (0.160, 0.565, 0.200)
    std._link(p_drn, root)

    p_vent = bpy.data.objects.new("PORT_dryer_exhaust", None)
    p_vent.empty_display_type = "PLAIN_AXES"; p_vent.location = (0, 0.240, 2.140)
    std._link(p_vent, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building laundry_washer (3 variants)...")
    r_rigid   = build_freestanding_rigid(0.0, M)
    r_soft    = build_high_spin_soft(1.5, M)
    r_stacked = build_stacked_pair(3.0, M)
    roots = [r_rigid, r_soft, r_stacked]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total laundry_washer tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("laundry_washer", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.55)
    elapsed = time.time() - t0
    print(f"FINISHED laundry_washer: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
