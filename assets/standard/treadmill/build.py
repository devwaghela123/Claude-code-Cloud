"""AVITOR Standard Kit: treadmill (Tier 4 Salon / Spa / Gym pack, asset #45).
Commercial gym cardio treadmill.

Variants:
  - performance_curve: Non-motorized curved slat-belt treadmill with heavy cast side chassis, concave running deck
                       with vulcanized rubber interlocking slats, tubular bullhorn push-rails, and digital telemetry console.
  - luxury_club: High-end commercial motorized running machine with 22" HD touchscreen display, side safety handrails,
                 brushed aluminum foot rails, front motor hood cowling, and magnetic emergency stop cord.
  - compact_boutique: Minimalist matte graphite studio treadmill with low-profile deck, integrated heart rate sensors,
                      and flush horizontal digital LED matrix display bridge.

Real dimensions:
  - performance_curve: ~2100 x 900 x 1520 mm.
  - luxury_club: ~2150 x 930 x 1580 mm.
  - compact_boutique: ~1980 x 840 x 1380 mm.
  - Woodway Curve / Technogym Artis Run / Life Fitness Elevation Series standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (runner faces -Y towards console, running belt extends to +Y).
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
    # Chassis & Metals
    m_chassis_black = std._principled("chassis_matte_black", S("#18191B"), rough=0.42, noise=0.05)
    m_graphite = std._principled("chassis_matte_graphite", S("#25272A"), rough=0.38, noise=0.04)
    m_aluminum_rail = std._principled("aluminum_extruded_rail", S("#BFC2C6"), rough=0.28, metal=0.9, noise=0.04)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")

    # Belt & Rubbers
    m_rubber_slats = std._principled("rubber_tread_slats", S("#121213"), rough=0.75, noise=0.08)
    m_rubber_belt = std._principled("running_belt_textured", S("#1A1B1C"), rough=0.65, noise=0.06)
    m_rubber_grip = std._principled("handrail_rubber_grip", S("#0F1011"), rough=0.70)

    # Electronics & Displays
    m_screen_glass = std._principled("touchscreen_22in_glass", S("#08090A"), rough=0.04, coat=1.0)
    m_screen_active = std._principled("screen_active_ui", (0.10, 0.45, 0.90), rough=0.1, emis=(0.10, 0.45, 0.90), emis_s=12.0)
    m_led_matrix = std._principled("led_matrix_display", (1.0, 0.35, 0.05), rough=0.2, emis=(1.0, 0.35, 0.05), emis_s=10.0)
    m_estop_red = std._principled("safety_estop_red", S("#E61D24"), rough=0.25, emis=(0.8, 0.05, 0.05), emis_s=3.0)

    return dict(
        chassis_black=m_chassis_black,
        graphite=m_graphite,
        aluminum_rail=m_aluminum_rail,
        chrome=m_chrome,
        stainless=m_stainless,
        rubber_slats=m_rubber_slats,
        rubber_belt=m_rubber_belt,
        rubber_grip=m_rubber_grip,
        screen_glass=m_screen_glass,
        screen_active=m_screen_active,
        led_matrix=m_led_matrix,
        estop_red=m_estop_red,
    )

# ---------------------------------------------------------------- Variant 1: Performance Curve
def build_performance_curve(x_off, M):
    root = std.root("treadmill__performance_curve", loc=(x_off, 0, 0))

    # 1. Cast Curved Side Chassis Rails (Left & Right side frames, length 2050 mm, X = ±0.420 m)
    for sx, dir_x in ((-0.420, "L"), (0.420, "R")):
        # Heavy curved side girder beam
        std.rbox(f"curved_side_girder_{dir_x}", (0.070, 2.050, 0.220), (sx, 0.000, 0.220), mat=M["chassis_black"], parent=root, bev=0.015, seg=3)
        # Aluminum step-off side landing treads
        std.rbox(f"side_landing_tread_{dir_x}", (0.080, 1.800, 0.015), (sx, 0.000, 0.335), mat=M["aluminum_rail"], parent=root, bev=0.002)

    # 4 Heavy Rubber Machine Leveling Feet (Z = 0.000 to 0.040 m)
    for fx in (-0.420, 0.420):
        for fy in (-0.950, 0.950):
            cyl_axis(f"level_foot_{fx}_{fy}", 0.040, 0.035, (fx, fy, 0.018), M["rubber_grip"], root, axis="Z", verts=20, bev=0.003)

    # 2. Concave Curved Slat-Belt Running Deck (Woodway Curve geometry)
    # Belt width 480 mm, running from Y = -0.850 to +0.850 m
    # Concave dip: lower at middle (Z = 0.220 m), rising to Z = 0.380 m at front (-Y) and rear (+Y)
    for si in range(24):
        t = si / 23.0  # 0 to 1
        sy = -0.850 + t * 1.700
        # Parabolic curve formula: Z = Z_min + c * (sy)^2
        sz = 0.220 + 0.180 * (sy / 0.850) ** 2
        # Slope angle: dZ/dY = 2 * 0.180 * sy / 0.850^2
        slope_rad = -math.atan(2.0 * 0.180 * sy / (0.850 ** 2))
        std.rbox(f"tread_slat_{si}", (0.480, 0.055, 0.022), (0, sy, sz), mat=M["rubber_slats"], parent=root,
                 rot=(slope_rad, 0, 0), bev=0.003)

    # Front & Rear Heavy Idler / Drive Rollers (Ø120 mm)
    cyl_axis("front_curve_roller", 0.060, 0.490, (0, -0.880, 0.360), M["chassis_black"], root, axis="X", verts=24)
    cyl_axis("rear_curve_roller", 0.060, 0.490, (0, 0.880, 0.360), M["chassis_black"], root, axis="X", verts=24)

    # 3. Tubular Bullhorn Handrails & Uprights (Z = 0.320 to 1.500 m)
    for ux in (-0.420, 0.420):
        # Angled forward upright stanchion tube (Ø42 mm)
        cyl_axis(f"rail_upright_{ux}", 0.021, 1.150, (ux, -0.650, 0.850), M["chassis_black"], root,
                 rot=(math.radians(20), 0, 0), verts=20, bev=0.002)
        # Upper horizontal safety side handrail (length 950 mm at Z = 1.250 m)
        cyl_axis(f"side_handrail_{ux}", 0.018, 0.950, (ux, -0.250, 1.260), M["rubber_grip"], root, axis="Y", verts=20, bev=0.002)

    # Forward Bullhorn Crossbar & Multi-Grip Push Handles (at Y = -0.880 m, Z = 1.380 m)
    cyl_axis("bullhorn_crossbar", 0.020, 0.840, (0, -0.850, 1.380), M["chassis_black"], root, axis="X", verts=20)
    # Dual angled vertical climbing horn grips (X = ±0.220 m)
    for hx in (-0.220, 0.220):
        cyl_axis(f"bullhorn_grip_{hx}", 0.016, 0.240, (hx, -0.920, 1.480), M["rubber_grip"], root,
                 rot=(-math.radians(25), 0, 0), verts=16, bev=0.002)

    # 4. Digital Telemetry Console Display (Speed, Pace, Watts, Distance, Time)
    std.rbox("telemetry_console_head", (0.240, 0.160, 0.040), (0, -0.870, 1.480), mat=M["chassis_black"], parent=root,
             rot=(math.radians(35), 0, 0), bev=0.004)
    std.rbox("telemetry_lcd_screen", (0.200, 0.120, 0.006), (0, -0.882, 1.490), mat=M["led_matrix"], parent=root,
             rot=(math.radians(35), 0, 0), bev=0.001)

    # Rear Transport Lift Handle & Wheels
    cyl_axis("rear_transport_handle", 0.014, 0.360, (0, 1.020, 0.160), M["aluminum_rail"], root, axis="X", verts=16)

    return root

# ---------------------------------------------------------------- Variant 2: Luxury Club
def build_luxury_club(x_off, M):
    root = std.root("treadmill__luxury_club", loc=(x_off, 0, 0))

    # 1. Commercial Heavy-Duty Motorized Chassis (2150 x 920 x 280 mm deck base)
    std.rbox("motorized_deck_chassis", (0.920, 2.100, 0.180), (0, 0.000, 0.140), mat=M["chassis_black"], parent=root, bev=0.015, seg=3)

    # Extruded Aluminum Side Landing Foot Rails (X = ±0.390 m, length 1900 mm)
    for sx, dir_x in ((-0.390, "L"), (0.390, "R")):
        std.rbox(f"club_foot_rail_{dir_x}", (0.110, 1.900, 0.022), (sx, 0.080, 0.235), mat=M["aluminum_rail"], parent=root, bev=0.003)

    # Multi-Ply Diamond Weave Running Belt (width 540 mm x length 1620 mm, Z = 0.230 m)
    std.rbox("commercial_running_belt", (0.540, 1.620, 0.015), (0, 0.120, 0.228), mat=M["rubber_belt"], parent=root, bev=0.003)

    # Front Motor Hood Cowling (Aero-sculpted ABS cover: 860 x 420 x 260 mm at Y = -0.820 m, Z = 0.180 to 0.440 m)
    std.rbox("front_motor_cowling", (0.860, 0.420, 0.240), (0, -0.820, 0.310), mat=M["graphite"], parent=root, bev=0.035, seg=3)
    # Hood ventilation intake louvres
    for vi in (-0.050, 0.0, 0.050):
        std.rbox(f"motor_vent_slot_{vi}", (0.420, 0.012, 0.008), (0, -0.990, 0.320 + vi), mat=M["chassis_black"], parent=root)

    # 2. Sweeping Upright Support Pillars (Architectural brushed aluminum & graphite)
    for ux in (-0.410, 0.410):
        # Angled aerodynamic vertical mast (length 1180 mm rising to Z = 1.350 m at Y = -0.720 m)
        std.rbox(f"club_upright_mast_{ux}", (0.065, 0.110, 1.150), (ux, -0.560, 0.820), mat=M["graphite"], parent=root,
                 rot=(math.radians(16), 0, 0), bev=0.008, seg=3)
        # Continuous side handrail bar (length 800 mm at Z = 1.180 m)
        cyl_axis(f"club_side_handrail_{ux}", 0.018, 0.800, (ux, -0.240, 1.180), M["rubber_grip"], root, axis="Y", verts=20, bev=0.002)

    # 3. Massive 22" HD Interactive Live Touchscreen Entertainment Console
    # Console cross bridge bridge housing (840 x 180 x 100 mm at Y = -0.760 m, Z = 1.380 m)
    std.rbox("console_cross_bridge", (0.840, 0.180, 0.100), (0, -0.760, 1.380), mat=M["graphite"], parent=root, bev=0.010)

    # 22-Inch High-Definition Touchscreen Display Monitor (angled at 28° towards runner)
    rot_screen = (math.radians(28), 0, 0)
    std.rbox("screen_22in_bezel", (0.540, 0.025, 0.340), (0, -0.780, 1.580), mat=M["screen_glass"], parent=root, rot=rot_screen, bev=0.004)
    std.rbox("screen_22in_display_ui", (0.510, 0.005, 0.310), (0, -0.795, 1.580), mat=M["screen_active"], parent=root, rot=rot_screen, bev=0.001)

    # Ergonomic Central Grab Bar with Stainless Heart Rate Pulse Contact Grips
    cyl_axis("heart_rate_bar", 0.016, 0.420, (0, -0.660, 1.220), M["rubber_grip"], root, axis="X", verts=16)
    for px in (-0.120, 0.120):
        cyl_axis(f"pulse_sensor_plate_{px}", 0.017, 0.080, (px, -0.660, 1.220), M["stainless"], root, axis="X", verts=16)

    # Magnetic Emergency Stop Tether Clip & Safety Lanyard
    std.rbox("estop_safety_button", (0.040, 0.035, 0.025), (0, -0.720, 1.320), mat=M["estop_red"], parent=root, bev=0.002)

    # Integrated Dual Water Bottle & Phone Accessory Caddies
    for cx in (-0.320, 0.320):
        cyl_axis(f"bottle_caddy_{cx}", 0.045, 0.090, (cx, -0.740, 1.380), M["chassis_black"], root, axis="Z", verts=20, bev=0.003)

    # Power Port
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.000, -0.980, 0.080)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 3: Compact Boutique
def build_compact_boutique(x_off, M):
    root = std.root("treadmill__compact_boutique", loc=(x_off, 0, 0))

    # 1. Ultra-Low Profile Studio Running Deck (1960 x 820 x 150 mm, Z = 0.000 to 0.150 m)
    std.rbox("boutique_deck_chassis", (0.820, 1.960, 0.140), (0, 0.000, 0.110), mat=M["graphite"], parent=root, bev=0.015, seg=3)

    # Slim Diamond-Textured Running Belt (width 480 mm x length 1520 mm)
    std.rbox("boutique_running_belt", (0.480, 1.520, 0.012), (0, 0.080, 0.185), mat=M["rubber_belt"], parent=root, bev=0.002)

    # Left & Right slim matte black foot side rails
    for sx, dir_x in ((-0.340, "L"), (0.340, "R")):
        std.rbox(f"boutique_side_rail_{dir_x}", (0.080, 1.760, 0.015), (sx, 0.040, 0.188), mat=M["chassis_black"], parent=root, bev=0.002)

    # 2. Minimalist Monolithic Upright Towers (X = ±0.370 m, rising vertically to Z = 1.250 m)
    for ux in (-0.370, 0.370):
        # Vertical oval-profile strut
        cyl_axis(f"boutique_mast_{ux}", 0.028, 1.050, (ux, -0.580, 0.700), M["graphite"], root,
                 rot=(math.radians(10), 0, 0), verts=24, bev=0.004)
        # Short forward safety handgrip
        cyl_axis(f"boutique_grip_{ux}", 0.016, 0.350, (ux, -0.420, 1.180), M["rubber_grip"], root, axis="Y", verts=16, bev=0.002)

    # 3. Horizontal Digital LED Matrix Console Bridge (740 x 140 x 60 mm at Z = 1.260 m)
    std.rbox("boutique_console_bar", (0.740, 0.140, 0.060), (0, -0.680, 1.260), mat=M["graphite"], parent=root, bev=0.006)

    # Flush Integrated Digital Amber LED Matrix Display Strip (450 x 40 mm)
    std.rbox("boutique_led_matrix_strip", (0.450, 0.080, 0.006), (0, -0.680, 1.292), mat=M["led_matrix"], parent=root, bev=0.001)

    # Central capacitive touch controls and red emergency stop disc
    cyl_axis("boutique_estop_disc", 0.020, 0.006, (0, -0.620, 1.292), M["estop_red"], root, axis="Z", verts=20)

    # Power Port
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.000, -0.920, 0.060)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building treadmill (3 variants)...")
    r_curve    = build_performance_curve(0.0, M)
    r_club     = build_luxury_club(2.2, M)
    r_boutique = build_compact_boutique(4.4, M)
    roots = [r_curve, r_club, r_boutique]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total treadmill tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("treadmill", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED treadmill: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
