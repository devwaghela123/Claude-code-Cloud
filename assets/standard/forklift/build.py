"""AVITOR Standard Kit: forklift (Tier 4 / Film 04: Factory Pack, asset #60).
Industrial material handling electric and counterbalanced warehouse forklifts and reach trucks.

Variants:
  - standard_warehouse_3t: 3-ton electric 4-wheel counterbalanced forklift (Toyota Traigo / Linde style) with duplex mast,
                           adjustable forged steel forks, ROPS overhead safety cage with tinted Lexan rain roof, suspension
                           operator seat, steering console with digital LCD dash, cast iron counterweight with recessed rear
                           LED taillights, solid rubber tires, and flashing safety strobe beacon.
  - compact_3wheel_electric: Compact 1.5-ton 3-wheel electric warehouse truck for narrow aisles with dual front electric
                             drive, rear dual-wheel steer caster pod in rotating turntable, triplex free-lift mast,
                             hydraulic side-shift fork carriage, fingertip mini-lever armrest, and rear blue floor spotlight.
  - reach_truck_pantograph: Heavy stand-up pantograph reach truck (Crown RR / Raymond style) with forward outrigger base legs,
                            tandem polyurethane load wheels, extending scissor pantograph reach carriage, high-visibility roof
                            grid, cushioned stand-on compartment with dead-man floor pedal, and multi-function control joystick.

Real dimensions:
  - standard_warehouse_3t: ~3450 x 1220 x 2240 mm (length with forks 3450 mm, chassis width 1220 mm, mast lowered 2200 mm).
  - compact_3wheel_electric: ~3150 x 1080 x 2180 mm.
  - reach_truck_pantograph: ~2750 x 1150 x 2350 mm.
  - ISO 5053 / ANSI/ITSDF B56.1 / Toyota Material Handling / Linde Material Handling / Crown Equipment standards.

Origin: (0, 0, 0) at floor level. Front faces -Y (forks project into -Y).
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

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Industrial Enamel Paint
    m_paint_orange = std._principled("forklift_paint_orange", S("#E65300"), rough=0.28, noise=0.03)
    m_paint_yellow = std._principled("forklift_paint_yellow", S("#F2B400"), rough=0.28, noise=0.03)
    m_paint_red = std._principled("forklift_paint_red", S("#CC1818"), rough=0.28, noise=0.03)
    m_paint_dark = std._principled("forklift_chassis_dark", S("#25272A"), rough=0.48, noise=0.05)

    # Cast Iron & Structural Steel
    m_counterweight = std._principled("counterweight_cast_iron", S("#1E2023"), rough=0.55, noise=0.06)
    m_mast_steel = std._principled("mast_channel_steel", S("#2C2E33"), rough=0.35, metal=0.92, noise=0.03)
    m_fork_steel = std._principled("fork_steel_forged", S("#383B3F"), rough=0.42, metal=0.88, noise=0.04)
    m_chrome = std.M("chrome")

    # Tires & Seating
    m_tire_rubber = std._principled("rubber_tire_solid", S("#161718"), rough=0.65, noise=0.05)
    m_poly_wheel = std._principled("polyurethane_wheel_amber", S("#C87D25"), rough=0.35)
    m_seat_vinyl = std._principled("seat_vinyl_black", S("#1E1F21"), rough=0.50)

    # Lighting & Displays
    m_lexan_roof = std._principled("lexan_safety_roof", (0.90, 0.94, 0.94), rough=0.04, trans=0.88, ior=1.58, noise=0.0)
    m_strobe_amber = std._principled("strobe_amber_active", (1.0, 0.7, 0.05), rough=0.1, emis=(1.0, 0.7, 0.05), emis_s=18.0)
    m_blue_spot = std._principled("blue_safety_spotlight", (0.05, 0.45, 1.0), rough=0.1, emis=(0.05, 0.45, 1.0), emis_s=20.0)
    m_worklight_led = std._principled("worklight_led_bright", (1.0, 1.0, 0.95), rough=0.1, emis=(1.0, 1.0, 0.95), emis_s=16.0)
    m_taillight_red = std._principled("taillight_red_led", (1.0, 0.08, 0.08), rough=0.1, emis=(1.0, 0.08, 0.08), emis_s=12.0)
    m_dash_lcd = std._principled("dash_display_active", (0.05, 0.75, 0.4), rough=0.1, emis=(0.05, 0.75, 0.4), emis_s=8.0)

    return dict(
        paint_orange=m_paint_orange,
        paint_yellow=m_paint_yellow,
        paint_red=m_paint_red,
        paint_dark=m_paint_dark,
        counterweight=m_counterweight,
        mast_steel=m_mast_steel,
        fork_steel=m_fork_steel,
        chrome=m_chrome,
        tire_rubber=m_tire_rubber,
        poly_wheel=m_poly_wheel,
        seat_vinyl=m_seat_vinyl,
        lexan_roof=m_lexan_roof,
        strobe_amber=m_strobe_amber,
        blue_spot=m_blue_spot,
        worklight_led=m_worklight_led,
        taillight_red=m_taillight_red,
        dash_lcd=m_dash_lcd,
    )

# ---------------------------------------------------------------- Variant 1: Standard 3-Ton Electric 4-Wheel Forklift
def build_standard_warehouse_3t(x_off, M):
    root = std.root("forklift__standard_warehouse_3t", loc=(x_off, 0, 0))

    # 1. Main Chassis Body & Heavy Rounded Counterweight (Envelope ~2300 x 1200 x 950 mm, Z = 0.150 to 1.100 m)
    # Lower chassis belly pan & battery compartment: 1140 x 1750 x 550 mm (center Y = 0.150 m)
    std.rbox("chassis_lower_body", (1.140, 1.750, 0.550), (0, 0.150, 0.450), mat=M["paint_dark"], parent=root, bev=0.025, seg=3)
    # Upper painted cowl / hood (safety orange): 1100 x 1150 x 300 mm (Y = 0.350 m, Z = 0.725 to 1.025 m)
    std.rbox("chassis_orange_hood", (1.100, 1.150, 0.300), (0, 0.350, 0.875), mat=M["paint_orange"], parent=root, bev=0.035, seg=3)

    # Heavy rounded cast iron counterweight at rear (Y = 0.950 to 1.250 m, Z = 0.200 to 1.000 m)
    std.rbox("counterweight_block", (1.140, 0.380, 0.750), (0, 1.100, 0.575), mat=M["counterweight"], parent=root, bev=0.060, seg=3)
    # Center tow pin hole / hitch cavity
    cyl_axis("counterweight_tow_hitch", 0.040, 0.200, (0, 1.280, 0.400), M["paint_dark"], root, axis="Z", verts=20, bev=0.003)
    cyl_axis("tow_pin_pin", 0.016, 0.220, (0, 1.280, 0.400), M["fork_steel"], root, axis="Z", verts=16)

    # Recessed Rear LED Tail & Reverse Light Clusters
    for lx, dir_l in ((-0.450, "L"), (0.450, "R")):
        std.rbox(f"taillight_housing_{dir_l}", (0.160, 0.025, 0.080), (lx, 1.275, 0.850), mat=M["paint_dark"], parent=root, bev=0.004)
        std.rbox(f"taillight_red_led_{dir_l}", (0.100, 0.006, 0.060), (lx - 0.020, 1.285, 0.850), mat=M["taillight_red"], parent=root)
        std.rbox(f"reverselight_white_{dir_l}", (0.040, 0.006, 0.060), (lx + 0.050, 1.285, 0.850), mat=M["worklight_led"], parent=root)

    # 2. Wheels & Solid Rubber Cushion Tires
    # Front Drive Axle (Y = -0.500 m, Z = 0.265 m, tire Ø530 x 180 mm)
    for wx, wdir in ((-0.550, "L"), (0.550, "R")):
        # Solid rubber tire
        cyl_axis(f"front_tire_{wdir}", 0.265, 0.180, (wx, -0.500, 0.265), M["tire_rubber"], root, axis="X", verts=32, bev=0.020, seg=3)
        # Heavy steel wheel rim with lug nuts
        cyl_axis(f"front_rim_{wdir}", 0.160, 0.182, (wx, -0.500, 0.265), M["mast_steel"], root, axis="X", verts=28, bev=0.005)
        cyl_axis(f"front_hub_cap_{wdir}", 0.070, 0.040, (wx + (0.100 if wx > 0 else -0.100), -0.500, 0.265), M["paint_dark"], root, axis="X", verts=24)

    # Rear Steer Axle (Y = 0.850 m, Z = 0.205 m, tire Ø410 x 150 mm)
    for wx, wdir in ((-0.480, "L"), (0.480, "R")):
        cyl_axis(f"rear_tire_{wdir}", 0.205, 0.150, (wx, 0.850, 0.205), M["tire_rubber"], root, axis="X", verts=32, bev=0.018, seg=3)
        cyl_axis(f"rear_rim_{wdir}", 0.130, 0.152, (wx, 0.850, 0.205), M["mast_steel"], root, axis="X", verts=28, bev=0.004)

    # 3. Duplex Mast Assembly (Lowered Height 2200 mm, Y = -0.820 m)
    # Outer mast I-beam vertical channels (Left & Right at X = ±0.420 m)
    for mx, mdir in ((-0.420, "L"), (0.420, "R")):
        std.rbox(f"mast_outer_channel_{mdir}", (0.070, 0.120, 2.200), (mx, -0.820, 1.100), mat=M["mast_steel"], parent=root, bev=0.004)
        # Inner sliding mast channels
        std.rbox(f"mast_inner_channel_{mdir}", (0.055, 0.100, 2.150), (mx * 0.90, -0.820, 1.100), mat=M["mast_steel"], parent=root, bev=0.003)

    # Cross-tie tie bars connecting left and right mast channels
    for mz in (0.350, 1.250, 2.180):
        std.rbox(f"mast_crosstie_{mz}", (0.840, 0.030, 0.080), (0, -0.820, mz), mat=M["mast_steel"], parent=root, bev=0.003)

    # Twin Main Hydraulic Lift Cylinders (behind mast channels at X = ±0.320 m)
    for cx in (-0.320, 0.320):
        # Cylinder barrel (Ø70 mm x 1200 mm)
        cyl_axis(f"lift_cyl_barrel_{cx}", 0.035, 1.200, (cx, -0.730, 0.750), M["paint_dark"], root, axis="Z", verts=24, bev=0.003)
        # Chrome piston rod
        cyl_axis(f"lift_cyl_rod_{cx}", 0.022, 0.900, (cx, -0.730, 1.700), M["chrome"], root, axis="Z", verts=20)
        # Lift chain pulleys at top of rods
        cyl_axis(f"chain_pulley_{cx}", 0.065, 0.030, (cx, -0.730, 2.150), M["mast_steel"], root, axis="Y", verts=24, bev=0.003)

    # Fork Carriage Plate (1000 x 50 x 480 mm at Z = 0.200 to 0.680 m, Y = -0.890 m)
    std.rbox("fork_carriage_plate", (1.000, 0.050, 0.480), (0, -0.890, 0.440), mat=M["fork_steel"], parent=root, bev=0.004)
    # Load backrest extension safety grid (1000 x 30 x 600 mm at Z = 0.680 to 1.280 m)
    std.rbox("load_backrest_frame_T", (1.000, 0.030, 0.040), (0, -0.890, 1.260), mat=M["paint_dark"], parent=root, bev=0.002)
    std.rbox("load_backrest_frame_L", (0.040, 0.030, 0.600), (-0.480, -0.890, 0.960), mat=M["paint_dark"], parent=root, bev=0.002)
    std.rbox("load_backrest_frame_R", (0.040, 0.030, 0.600), (0.480, -0.890, 0.960), mat=M["paint_dark"], parent=root, bev=0.002)
    # Vertical grid bars
    for bx in (-0.320, -0.160, 0.0, 0.160, 0.320):
        cyl_axis(f"backrest_bar_{bx}", 0.008, 0.580, (bx, -0.890, 0.960), M["paint_dark"], root, axis="Z", verts=12)

    # 4. Pair of Forged Steel Forks (1150 mm long, 100 x 45 mm profile, Z = 0.045 m, projecting into -Y)
    for fx, fdir in ((-0.280, "L"), (0.280, "R")):
        # Horizontal fork blade (length 1150 mm, Y = -0.915 to -2.065 m)
        std.rbox(f"fork_blade_{fdir}", (0.100, 1.150, 0.045), (fx, -1.490, 0.025), mat=M["fork_steel"], parent=root, bev=0.004)
        # Tapered fork tip
        std.rbox(f"fork_tip_{fdir}", (0.096, 0.080, 0.015), (fx, -2.085, 0.010), mat=M["fork_steel"], parent=root, bev=0.002)
        # Vertical fork shank (height 550 mm against carriage)
        std.rbox(f"fork_shank_{fdir}", (0.100, 0.050, 0.550), (fx, -0.920, 0.300), mat=M["fork_steel"], parent=root, bev=0.004)
        # Top mounting hook clamp onto carriage rail
        std.rbox(f"fork_hook_{fdir}", (0.110, 0.080, 0.050), (fx, -0.900, 0.580), mat=M["fork_steel"], parent=root, bev=0.003)

    # 5. ROPS Overhead Safety Guard (4 heavy tubular steel pillars, Z = 0.700 to 2.240 m)
    # Front pillars at X = ±0.520 m, Y = -0.350 m
    for px, pdir in ((-0.520, "FL"), (0.520, "FR")):
        cyl_axis(f"rops_pillar_{pdir}", 0.025, 1.350, (px, -0.350, 1.550), M["paint_dark"], root, axis="Z", verts=20, bev=0.003)
    # Rear pillars at X = ±0.520 m, Y = 0.650 m
    for px, pdir in ((-0.520, "RL"), (0.520, "RR")):
        cyl_axis(f"rops_pillar_{pdir}", 0.025, 1.350, (px, 0.650, 1.550), M["paint_dark"], root, axis="Z", verts=20, bev=0.003)

    # Overhead canopy roof frame (1120 x 1080 x 60 mm at Z = 2.210 m)
    std.rbox("rops_canopy_frame", (1.120, 1.080, 0.050), (0, 0.150, 2.210), mat=M["paint_dark"], parent=root, bev=0.008, seg=2)
    # Transverse safety roof grid bars
    for ry in (-0.250, -0.050, 0.150, 0.350, 0.550):
        std.rbox(f"roof_bar_{ry}", (1.040, 0.035, 0.025), (0, ry, 2.210), mat=M["paint_dark"], parent=root, bev=0.002)
    # Clear Lexan protective rain roof sheet over canopy
    std.rbox("rops_lexan_skylight", (1.060, 1.020, 0.008), (0, 0.150, 2.240), mat=M["lexan_roof"], parent=root, bev=0.001)

    # Amber Flashing Safety Strobe Beacon on rear roof corner
    cyl_axis("strobe_pole", 0.010, 0.080, (0.460, 0.600, 2.270), M["paint_dark"], root, axis="Z", verts=12)
    cyl_axis("strobe_dome", 0.040, 0.080, (0.460, 0.600, 2.340), M["strobe_amber"], root, axis="Z", verts=24, bev=0.004)

    # Front Twin High-Output LED Worklights mounted on front ROPS pillars (Z = 2.100 m)
    for lx, ldir in ((-0.480, "L"), (0.480, "R")):
        std.rbox(f"worklight_housing_{ldir}", (0.070, 0.050, 0.070), (lx, -0.380, 2.100), mat=M["paint_dark"], parent=root, bev=0.003)
        std.rbox(f"worklight_lens_{ldir}", (0.060, 0.004, 0.060), (lx, -0.407, 2.100), mat=M["worklight_led"], parent=root)

    # 6. Operator Compartment, Suspension Seat & Steering Console
    # Grammer-style suspension seat with contoured vinyl cushion & backrest (at Y = 0.200 m, Z = 0.850 to 1.450 m)
    std.rbox("operator_seat_base", (0.480, 0.460, 0.080), (0, 0.200, 0.900), mat=M["seat_vinyl"], parent=root, bev=0.025, seg=3)
    std.rbox("operator_seat_back", (0.460, 0.070, 0.460), (0, 0.430, 1.160), mat=M["seat_vinyl"], parent=root, bev=0.025, seg=3)
    # Armrests and seatbelt buckle
    std.rbox("seat_armrest_L", (0.060, 0.280, 0.050), (-0.270, 0.220, 1.100), mat=M["seat_vinyl"], parent=root, bev=0.010)
    std.rbox("seat_armrest_R", (0.060, 0.280, 0.050), (0.270, 0.220, 1.100), mat=M["seat_vinyl"], parent=root, bev=0.010)

    # Front Steering Console Cowl (at Y = -0.250 m, Z = 0.850 to 1.250 m)
    std.rbox("steering_cowl", (0.580, 0.220, 0.350), (0, -0.250, 1.025), mat=M["paint_dark"], parent=root, bev=0.015, seg=2)
    # Digital LCD dashboard cluster display
    std.rbox("dash_cluster_bezel", (0.160, 0.010, 0.100), (0, -0.300, 1.160), mat=M["paint_dark"], parent=root, bev=0.002)
    std.rbox("dash_lcd_screen", (0.140, 0.004, 0.080), (0, -0.306, 1.160), mat=M["dash_lcd"], parent=root)

    # Steering Column & Wheel with Spinner Knob (tilted at 25 degrees)
    cyl_axis("steering_column", 0.018, 0.260, (-0.120, -0.180, 1.160), M["paint_dark"], root,
             rot=(math.radians(25), 0, 0), verts=16)
    cyl_axis("steering_wheel_rim", 0.140, 0.018, (-0.120, -0.125, 1.270), M["tire_rubber"], root,
             rot=(math.radians(25), 0, 0), verts=28, bev=0.004)
    # Spinner knob on steering wheel
    cyl_axis("steering_spinner_knob", 0.018, 0.040, (-0.220, -0.090, 1.300), M["paint_dark"], root, axis="Z", verts=16, bev=0.003)

    # Triple Hydraulic Control Levers (Lift, Tilt, Sideshift) on console right
    for li, lx in enumerate((0.150, 0.200, 0.250)):
        cyl_axis(f"control_lever_stem_{li}", 0.006, 0.160, (lx, -0.220, 1.180), M["chrome"], root,
                 rot=(math.radians(15), 0, 0), verts=12)
        cyl_axis(f"control_lever_knob_{li}", 0.014, 0.030, (lx, -0.200, 1.250), M["paint_dark"], root, axis="Z", verts=16, bev=0.004)

    return root

# ---------------------------------------------------------------- Variant 2: Compact 3-Wheel Electric Warehouse Truck
def build_compact_3wheel_electric(x_off, M):
    root = std.root("forklift__compact_3wheel_electric", loc=(x_off, 0, 0))

    # 1. Compact Narrow Chassis (Safety Yellow: 1050 x 1550 x 850 mm, Z = 0.120 to 0.950 m)
    std.rbox("compact_chassis_belly", (1.050, 1.550, 0.500), (0, 0.100, 0.420), mat=M["paint_dark"], parent=root, bev=0.025, seg=3)
    std.rbox("compact_yellow_cowl", (1.020, 1.050, 0.320), (0, 0.280, 0.810), mat=M["paint_yellow"], parent=root, bev=0.030, seg=3)

    # Compact rounded rear counterweight with battery extraction side door
    std.rbox("compact_counterweight", (1.050, 0.340, 0.680), (0, 0.920, 0.520), mat=M["counterweight"], parent=root, bev=0.050, seg=3)

    # 2. 3-Wheel Drive Configuration
    # Dual front drive wheels (Y = -0.450 m, Z = 0.240 m, Ø480 x 160 mm)
    for wx, wdir in ((-0.480, "L"), (0.480, "R")):
        cyl_axis(f"c3w_front_tire_{wdir}", 0.240, 0.160, (wx, -0.450, 0.240), M["tire_rubber"], root, axis="X", verts=32, bev=0.018, seg=3)
        cyl_axis(f"c3w_front_rim_{wdir}", 0.150, 0.162, (wx, -0.450, 0.240), M["mast_steel"], root, axis="X", verts=24, bev=0.004)

    # Center Rear Dual-Wheel Steer Pod in Rotating Turntable (X = 0, Y = 0.750 m, Z = 0.180 m, twin Ø350 x 110 mm wheels)
    cyl_axis("rear_steer_turntable", 0.160, 0.080, (0, 0.750, 0.320), M["paint_dark"], root, axis="Z", verts=24, bev=0.004)
    cyl_axis("rear_steer_tire_L", 0.175, 0.100, (-0.080, 0.750, 0.175), M["tire_rubber"], root, axis="X", verts=28, bev=0.012)
    cyl_axis("rear_steer_tire_R", 0.175, 0.100, (0.080, 0.750, 0.175), M["tire_rubber"], root, axis="X", verts=28, bev=0.012)

    # 3. Triplex Free-Lift Mast (Z = 0.120 to 2.150 m at Y = -0.740 m)
    for mx, mdir in ((-0.380, "L"), (0.380, "R")):
        std.rbox(f"triplex_outer_mast_{mdir}", (0.065, 0.110, 2.150), (mx, -0.740, 1.075), mat=M["mast_steel"], parent=root, bev=0.003)
        std.rbox(f"triplex_inner_mast_{mdir}", (0.050, 0.090, 2.100), (mx * 0.88, -0.740, 1.075), mat=M["mast_steel"], parent=root, bev=0.002)

    # Center Full Free-Lift Piston Cylinder (Z = 0.250 to 1.850 m)
    cyl_axis("center_freelift_cyl", 0.045, 1.600, (0, -0.720, 1.050), M["paint_dark"], root, axis="Z", verts=24, bev=0.003)
    cyl_axis("center_freelift_rod", 0.028, 1.100, (0, -0.720, 1.650), M["chrome"], root, axis="Z", verts=20)

    # Integrated Hydraulic Side-Shift Carriage & Forged Forks (length 1070 mm)
    std.rbox("sideshift_carriage", (0.920, 0.050, 0.440), (0, -0.800, 0.420), mat=M["fork_steel"], parent=root, bev=0.003)
    # Hydraulic sideshift cylinder mounted on carriage
    cyl_axis("sideshift_cyl", 0.020, 0.600, (0, -0.780, 0.580), M["paint_dark"], root, axis="X", verts=16)

    for fx, fdir in ((-0.250, "L"), (0.250, "R")):
        std.rbox(f"c3w_fork_blade_{fdir}", (0.100, 1.070, 0.042), (fx, -1.350, 0.021), mat=M["fork_steel"], parent=root, bev=0.004)
        std.rbox(f"c3w_fork_shank_{fdir}", (0.100, 0.045, 0.520), (fx, -0.830, 0.280), mat=M["fork_steel"], parent=root, bev=0.003)

    # 4. ROPS Overhead Safety Cage with Curved Posts (Z = 0.700 to 2.180 m)
    for px, pdir in ((-0.480, "L"), (0.480, "R")):
        cyl_axis(f"c3w_rops_post_F_{pdir}", 0.022, 1.300, (px, -0.280, 1.500), M["paint_dark"], root, axis="Z", verts=16)
        cyl_axis(f"c3w_rops_post_R_{pdir}", 0.022, 1.300, (px, 0.550, 1.500), M["paint_dark"], root, axis="Z", verts=16)
    std.rbox("c3w_canopy_top", (1.020, 0.980, 0.040), (0, 0.120, 2.160), mat=M["paint_dark"], parent=root, bev=0.006)

    # Rear Blue Safety Spotlight (projects blue spot on floor behind forklift)
    cyl_axis("blue_spotlight_housing", 0.035, 0.060, (0, 0.550, 2.100), M["paint_dark"], root,
             rot=(math.radians(-35), 0, 0), verts=20, bev=0.003)
    cyl_axis("blue_spotlight_lens", 0.030, 0.006, (0, 0.580, 2.080), M["blue_spot"], root,
             rot=(math.radians(-35), 0, 0), verts=20)

    # 5. Operator Seat & Fingertip Mini-Lever Armrest
    std.rbox("c3w_seat", (0.450, 0.440, 0.070), (0, 0.160, 0.850), mat=M["seat_vinyl"], parent=root, bev=0.020, seg=2)
    std.rbox("c3w_seatback", (0.440, 0.060, 0.420), (0, 0.380, 1.080), mat=M["seat_vinyl"], parent=root, bev=0.020, seg=2)
    # Right armrest with 4 miniature fingertip hydraulic levers
    std.rbox("fingertip_armrest", (0.100, 0.320, 0.060), (0.280, 0.180, 1.020), mat=M["paint_dark"], parent=root, bev=0.008)
    for fi, fy in enumerate((0.100, 0.150, 0.200, 0.250)):
        cyl_axis(f"fingertip_paddle_{fi}", 0.008, 0.035, (0.300, fy, 1.065), M["paint_yellow"], root, axis="Z", verts=12)

    return root

# ---------------------------------------------------------------- Variant 3: Stand-Up Pantograph Reach Truck
def build_reach_truck_pantograph(x_off, M):
    root = std.root("forklift__reach_truck_pantograph", loc=(x_off, 0, 0))

    # 1. Stand-Up Narrow Chassis (Linde / Crown style in red & dark steel: 1150 x 1400 x 1150 mm)
    std.rbox("reach_chassis_body", (1.150, 1.350, 1.050), (0, 0.300, 0.650), mat=M["paint_red"], parent=root, bev=0.035, seg=3)

    # Stand-on operator compartment cutout (open from rear at +Y)
    std.rbox("standon_backrest_pad", (0.420, 0.050, 0.550), (-0.150, 0.150, 1.100), mat=M["seat_vinyl"], parent=root, bev=0.020, seg=2)
    # Dead-man safety rubber floor pedal
    std.rbox("deadman_floor_pedal", (0.300, 0.320, 0.020), (-0.150, 0.500, 0.160), mat=M["tire_rubber"], parent=root, bev=0.002)

    # 2. Forward Outrigger Base Legs (Length 1350 mm, projecting forward into -Y along left and right)
    # Outrigger channels at X = ±0.520 m, Y = -0.300 to -1.550 m
    for ox, odir in ((-0.520, "L"), (0.520, "R")):
        std.rbox(f"outrigger_beam_{odir}", (0.110, 1.350, 0.240), (ox, -0.925, 0.150), mat=M["paint_red"], parent=root, bev=0.006)
        # Tandem heavy polyurethane load wheels at the front tip (Ø210 x 90 mm)
        cyl_axis(f"poly_wheel_1_{odir}", 0.105, 0.080, (ox, -1.450, 0.105), M["poly_wheel"], root, axis="X", verts=24, bev=0.005)
        cyl_axis(f"poly_wheel_2_{odir}", 0.105, 0.080, (ox, -1.250, 0.105), M["poly_wheel"], root, axis="X", verts=24, bev=0.005)

    # Rear central drive wheel & dual swivel caster wheels
    cyl_axis("reach_drive_wheel", 0.150, 0.120, (-0.250, 0.700, 0.150), M["poly_wheel"], root, axis="X", verts=24)
    cyl_axis("reach_caster_wheel", 0.080, 0.060, (0.350, 0.750, 0.080), M["poly_wheel"], root, axis="X", verts=20)

    # 3. High-Reach Mast (Z = 0.150 to 2.300 m at Y = -0.300 m)
    for mx, mdir in ((-0.400, "L"), (0.400, "R")):
        std.rbox(f"reach_mast_channel_{mdir}", (0.070, 0.120, 2.300), (mx, -0.300, 1.150), mat=M["mast_steel"], parent=root, bev=0.004)

    # 4. Scissor Pantograph Reach Mechanism (Extends fork carriage forward between outriggers)
    # Articulating scissor link arms connecting mast to fork carriage
    # Pantograph extended forward to Y = -0.750 m
    for sx, sdir in ((-0.300, "L"), (0.300, "R")):
        # Scissor links
        cyl_axis(f"pantograph_link_1_{sdir}", 0.015, 0.450, (sx, -0.520, 0.550), M["mast_steel"], root,
                 rot=(math.radians(35), 0, 0), verts=14)
        cyl_axis(f"pantograph_link_2_{sdir}", 0.015, 0.450, (sx, -0.520, 0.550), M["mast_steel"], root,
                 rot=(math.radians(-35), 0, 0), verts=14)

    # Fork Carriage Plate & Forged Forks (at Y = -0.750 m, forks extending to -1.900 m)
    std.rbox("reach_carriage_plate", (0.840, 0.045, 0.450), (0, -0.750, 0.550), mat=M["fork_steel"], parent=root, bev=0.003)
    for fx, fdir in ((-0.250, "L"), (0.250, "R")):
        std.rbox(f"reach_fork_blade_{fdir}", (0.100, 1.150, 0.045), (fx, -1.330, 0.025), mat=M["fork_steel"], parent=root, bev=0.004)
        std.rbox(f"reach_fork_shank_{fdir}", (0.100, 0.045, 0.580), (fx, -0.775, 0.315), mat=M["fork_steel"], parent=root, bev=0.003)

    # 5. High-Visibility Angled ROPS Roof Safety Grid (Z = 2.250 to 2.350 m)
    # Heavy tubular pillars
    cyl_axis("reach_rops_pillar_FL", 0.025, 1.250, (-0.480, -0.220, 1.650), M["paint_dark"], root, axis="Z", verts=16)
    cyl_axis("reach_rops_pillar_FR", 0.025, 1.250, (0.480, -0.220, 1.650), M["paint_dark"], root, axis="Z", verts=16)
    cyl_axis("reach_rops_pillar_RR", 0.025, 1.250, (0.480, 0.850, 1.650), M["paint_dark"], root, axis="Z", verts=16)
    # Angled safety grid over head (angled at 45 degrees so operator looking up has zero blind spots)
    std.rbox("reach_roof_frame", (1.040, 1.150, 0.045), (0, 0.315, 2.300), mat=M["paint_dark"], parent=root, bev=0.006)
    for gy in (-0.150, 0.050, 0.250, 0.450, 0.650):
        std.rbox(f"reach_roof_slat_{gy}", (0.960, 0.015, 0.040), (0, gy, 2.300), mat=M["paint_dark"], parent=root, bev=0.002)

    # 6. Multi-Function Control Joystick Handle for stand-up operator
    std.rbox("reach_control_pod", (0.240, 0.240, 0.350), (0.200, 0.200, 1.100), mat=M["paint_dark"], parent=root, bev=0.010)
    # Articulated ergonomic joystick
    cyl_axis("reach_joystick_stem", 0.010, 0.120, (0.200, 0.200, 1.320), M["chrome"], root, axis="Z", verts=14)
    std.rbox("reach_joystick_head", (0.050, 0.080, 0.045), (0.200, 0.200, 1.390), mat=M["paint_dark"], parent=root, bev=0.005)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building forklift (3 variants)...")
    r_standard = build_standard_warehouse_3t(0.0, M)
    r_compact = build_compact_3wheel_electric(3.5, M)
    r_reach = build_reach_truck_pantograph(7.0, M)
    roots = [r_standard, r_compact, r_reach]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total forklift tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("forklift", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.30)
    elapsed = time.time() - t0
    print(f"FINISHED forklift: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
