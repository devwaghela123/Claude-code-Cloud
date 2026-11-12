"""AVITOR Standard Kit: hood_dryer (Tier 4 Salon / Spa / Gym pack, asset #39).
Professional standing salon hair processor and ionic bonnet dryer.

Variants:
  - classic_bonnet: Transparent smoked acrylic visor hood, chrome telescopic mast, black five-star wheeled base,
                    analog dual dial timer and temperature controls, rear air intake louvers.
  - modern_infrared: Open-ring circular infrared hair processor / color accelerator with 5 radiating heating arms,
                     quartz glass heating elements with amber infrared glow, digital LED touch keypad, matte graphite finish.
  - wall_mounted: Heavy-duty articulated pantograph counterbalanced wall-mounting scissor arm with swivel hood
                  in matte white ABS, internal gas strut, and brow push-button control panel.

Real dimensions:
  - Standing units: ~680 x 680 x 1350-1750 mm (adjustable height on Ø650 mm base).
  - Wall-mounted: ~420 x 850-1600 x 600 mm reach.
  - Takara Belmont Rollerball / Wella Climazon / REM UK salon hood dryer standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (bonnet face and controls face -Y).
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
    m_hood_white = std._principled("hood_abs_white", S("#F2F2EF"), rough=0.25, noise=0.03)
    m_acrylic_smoked = std._principled("acrylic_smoked_visor", S("#28282B"), rough=0.04, trans=0.85, ior=1.49)
    m_graphite_matte = std._principled("graphite_matte_chassis", S("#27292B"), rough=0.40, noise=0.05)
    m_steel_white = std._principled("steel_white_epoxy", S("#EEEEEC"), rough=0.30, noise=0.02)
    m_plastic_dark = std._principled("plastic_dark_base", S("#161617"), rough=0.45, noise=0.05)
    m_rubber_wheel = std._principled("rubber_castor_tread", S("#111112"), rough=0.75)
    m_infrared_glow = std._principled("led_infrared_glow", (1.0, 0.55, 0.15), rough=0.2, emis=(1.0, 0.50, 0.10), emis_s=14.0)
    m_display_screen = std._principled("digital_display_screen", S("#08090A"), rough=0.08, coat=1.0)
    m_indicator_red = std._principled("pilot_lamp_red", S("#E61C24"), rough=0.2, emis=S("#FF1A20"), emis_s=8.0)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_aluminum = std._principled("aluminum_satin", S("#B6B9BC"), rough=0.28, metal=0.9, noise=0.05)

    return dict(
        hood_white=m_hood_white,
        acrylic_smoked=m_acrylic_smoked,
        graphite_matte=m_graphite_matte,
        steel_white=m_steel_white,
        plastic_dark=m_plastic_dark,
        rubber_wheel=m_rubber_wheel,
        infrared_glow=m_infrared_glow,
        display_screen=m_display_screen,
        indicator_red=m_indicator_red,
        chrome=m_chrome,
        stainless=m_stainless,
        aluminum=m_aluminum,
    )

def build_5star_base(root, M, base_r=0.320, mat_base=None, mat_wheel=None):
    """Builds an ergonomic 5-star caster mobile salon base."""
    # Central hub
    cyl_axis("base_central_hub", 0.050, 0.080, (0, 0, 0.070), mat_base, root, axis="Z", verts=24, bev=0.003)
    # 5 radiating arms
    for ai in range(5):
        theta = ai * (2.0 * math.pi / 5.0)
        ax = (base_r - 0.040) * math.cos(theta)
        ay = (base_r - 0.040) * math.sin(theta)
        # Tapered arm bar
        cyl_axis(f"base_arm_{ai}", 0.018, base_r - 0.040, (ax/2.0, ay/2.0, 0.065), mat_base, root,
                 rot=(math.radians(90), 0, -theta + math.pi/2.0), verts=16, bev=0.002)
        # Swivel castor socket & twin wheels
        cyl_axis(f"castor_stem_{ai}", 0.008, 0.035, (ax, ay, 0.045), M["stainless"], root, axis="Z", verts=12)
        cyl_axis(f"castor_wheel_{ai}", 0.025, 0.020, (ax, ay, 0.025), mat_wheel, root, axis="X", verts=16, bev=0.002)

# ---------------------------------------------------------------- Variant 1: Classic Bonnet
def build_classic_bonnet(x_off, M):
    root = std.root("hood_dryer__classic_bonnet", loc=(x_off, 0, 0))

    # 1. 5-Star Black Castor Base (Ø640 mm)
    build_5star_base(root, M, base_r=0.320, mat_base=M["plastic_dark"], mat_wheel=M["rubber_wheel"])

    # 2. Telescopic Chrome Mast Column (1350 to 1750 mm travel, set at 1550 mm)
    # Lower chrome column tube (Ø50 mm x 850 mm high, Z = 0.080 to 0.930 m)
    cyl_axis("column_lower_tube", 0.025, 0.850, (0, 0, 0.505), M["chrome"], root, axis="Z", verts=28, bev=0.002)

    # Fluted black height adjustment locking collar knob at Z = 0.930 m
    cyl_axis("height_clamp_collar", 0.034, 0.035, (0, 0, 0.930), M["plastic_dark"], root, axis="Z", verts=24, bev=0.002)
    cyl_axis("height_clamp_knob", 0.012, 0.045, (0.036, 0, 0.930), M["plastic_dark"], root, axis="X", verts=16, bev=0.002)

    # Upper inner telescopic chrome piston rod (Ø38 mm x 520 mm high, Z = 0.930 to 1.450 m)
    cyl_axis("column_upper_piston", 0.019, 0.520, (0, 0, 1.190), M["chrome"], root, axis="Z", verts=24, bev=0.001)

    # 3. Classic Bonnet Hood Dome (Z = 1.350 to 1.710 m, Y = -0.050 m)
    y_bonnet = -0.060
    z_bonnet = 1.530
    # Spherical / domed outer shell (Ø360 mm x 360 mm high) in white ABS
    cyl_axis("bonnet_dome_outer", 0.180, 0.320, (0, y_bonnet, z_bonnet), M["hood_white"], root, axis="Z", verts=36, bev=0.012)
    # Top air intake grille dome
    cyl_axis("bonnet_top_intake", 0.140, 0.040, (0, y_bonnet, z_bonnet + 0.170), M["plastic_dark"], root, axis="Z", verts=28, bev=0.003)

    # Front Visor Opening Cutout & Transparent Smoked Acrylic Visor
    # Curved smoked visor (Z = 1.400 to 1.580 m, facing -Y)
    cyl_axis("smoked_visor_lens", 0.184, 0.170, (0, y_bonnet - 0.010, z_bonnet - 0.060), M["acrylic_smoked"], root, axis="Z", verts=36, bev=0.004)
    # Chrome pivot friction hinge discs on sides
    for hx in (-0.186, 0.186):
        cyl_axis(f"visor_pivot_{hx}", 0.016, 0.008, (hx, y_bonnet, z_bonnet - 0.020), M["chrome"], root, axis="X", verts=16)

    # 4. Front Analog Rotary Control Console (Z = 1.620 m, Y = y_bonnet - 0.170 m)
    std.rbox("control_dial_panel", (0.180, 0.020, 0.060), (0, y_bonnet - 0.175, z_bonnet + 0.090), mat=M["plastic_dark"], parent=root, bev=0.002)
    # Timer dial (Left)
    cyl_axis("timer_dial", 0.016, 0.012, (-0.050, y_bonnet - 0.186, z_bonnet + 0.090), M["aluminum"], root, axis="Y", verts=16, bev=0.001)
    # Temperature dial (Right)
    cyl_axis("temp_dial", 0.016, 0.012, (0.050, y_bonnet - 0.186, z_bonnet + 0.090), M["aluminum"], root, axis="Y", verts=16, bev=0.001)
    # Red pilot power indicator lamp
    cyl_axis("pilot_power_lamp", 0.005, 0.004, (0, y_bonnet - 0.186, z_bonnet + 0.105), M["indicator_red"], root, axis="Y", verts=12)

    # Electrical power cord coil
    cyl_axis("power_cord_drop", 0.005, 0.400, (0.020, 0.020, 0.300), M["plastic_dark"], root, axis="Z", verts=12)

    return root

# ---------------------------------------------------------------- Variant 2: Modern Infrared
def build_modern_infrared(x_off, M):
    root = std.root("hood_dryer__modern_infrared", loc=(x_off, 0, 0))

    # 1. Die-Cast Aluminum Star Base in Matte Dark Graphite
    build_5star_base(root, M, base_r=0.330, mat_base=M["graphite_matte"], mat_wheel=M["rubber_wheel"])

    # 2. Sleek Telescopic Column in Matte Graphite
    cyl_axis("column_graphite_lower", 0.026, 0.880, (0, 0, 0.520), M["graphite_matte"], root, axis="Z", verts=28, bev=0.002)
    cyl_axis("column_graphite_collar", 0.032, 0.030, (0, 0, 0.960), M["graphite_matte"], root, axis="Z", verts=24, bev=0.002)
    cyl_axis("column_graphite_upper", 0.020, 0.540, (0, 0, 1.220), M["graphite_matte"], root, axis="Z", verts=24, bev=0.001)

    # 3. Open-Ring Circular Infrared Hair Processor Crown (Takara Belmont Rollerball class)
    # Ø440 mm circular ring crown at Z = 1.540 m, Y = -0.060 m
    y_ring = -0.060
    z_ring = 1.540
    r_ring = 0.220

    # Structural circular carbon-fiber / graphite halo ring
    std.torus("infrared_crown_ring", r_ring, 0.024, (0, y_ring, z_ring), mat=M["graphite_matte"], parent=root, major=48, minor=12)

    # 5 Radiating Curved Infrared Heating Arms / Elements
    # Wrapped radially around the client's head position
    for ai in range(5):
        theta = ai * (2.0 * math.pi / 5.0) - math.pi / 2.0 # start at front
        arm_x = r_ring * math.cos(theta)
        arm_y = y_ring + r_ring * math.sin(theta)
        # Articulated heat arm knuckle
        cyl_axis(f"heat_knuckle_{ai}", 0.018, 0.030, (arm_x, arm_y, z_ring), M["aluminum"], root, axis="Z", verts=16, bev=0.002)
        # Quartz glass infrared heater tube
        cyl_axis(f"quartz_heater_{ai}", 0.012, 0.160, (arm_x * 0.92, arm_y, z_ring - 0.070), M["infrared_glow"], root,
                 rot=(math.radians(20), 0, -theta + math.pi/2.0), verts=16, bev=0.002)
        # Protective parabolic reflector shield behind tube
        cyl_axis(f"heater_reflector_{ai}", 0.018, 0.170, (arm_x * 1.05, arm_y, z_ring - 0.070), M["graphite_matte"], root,
                 rot=(math.radians(20), 0, -theta + math.pi/2.0), verts=16, bev=0.002)

    # 4. Digital Touch Keypad & Display Console (Angled towards stylist at rear top)
    std.rbox("digital_console_wedge", (0.160, 0.100, 0.040), (0, y_ring + 0.220, z_ring + 0.060), mat=M["graphite_matte"], parent=root, bev=0.003, rot=(math.radians(-25), 0, 0))
    # Digital LED display window
    std.rbox("digital_led_window", (0.120, 0.050, 0.003), (0, y_ring + 0.220, z_ring + 0.076), mat=M["display_screen"], parent=root, rot=(math.radians(-25), 0, 0))
    # Program touch buttons
    for bi, bx in enumerate((-0.040, -0.015, 0.015, 0.040)):
        cyl_axis(f"touch_btn_{bi}", 0.006, 0.002, (bx, y_ring + 0.250, z_ring + 0.055), M["aluminum"], root, axis="Z", verts=12)

    return root

# ---------------------------------------------------------------- Variant 3: Wall Mounted
def build_wall_mounted(x_off, M):
    root = std.root("hood_dryer__wall_mounted", loc=(x_off, 0, 0))

    # 1. Structural Wall Mounting Bracket Plate (against Y = 0 at Z = 1.650 m)
    std.rbox("wall_mounting_plate", (0.140, 0.016, 0.260), (0, -0.008, 1.650), mat=M["steel_white"], parent=root, bev=0.002)
    # Heavy pivot hinge knuckles (allows 180° horizontal swing)
    for hz in (1.560, 1.740):
        cyl_axis(f"wall_pivot_hinge_{hz}", 0.016, 0.040, (0, -0.024, hz), M["steel_white"], root, axis="Z", verts=20, bev=0.002)

    # 2. Articulated Pantograph Scissor Extension Arm
    # Primary extension arm (length 650 mm, projecting forward towards -Y and down)
    y_joint_1 = -0.450
    z_joint_1 = 1.580
    cyl_axis("arm_primary_upper", 0.012, 0.500, (0.018, y_joint_1 / 2.0, (1.650 + z_joint_1) / 2.0), M["steel_white"], root,
             rot=(math.radians(78), 0, 0), verts=16, bev=0.002)
    cyl_axis("arm_primary_lower", 0.012, 0.500, (-0.018, y_joint_1 / 2.0, (1.650 + z_joint_1) / 2.0 - 0.040), M["steel_white"], root,
             rot=(math.radians(78), 0, 0), verts=16, bev=0.002)

    # Articulated middle elbow hinge with gas-strut counterbalance cylinder
    cyl_axis("elbow_hinge_barrel", 0.020, 0.060, (0, y_joint_1, z_joint_1), M["steel_white"], root, axis="X", verts=20, bev=0.002)
    cyl_axis("gas_strut_cylinder", 0.010, 0.220, (0, y_joint_1 * 0.7, z_joint_1 + 0.040), M["chrome"], root,
             rot=(math.radians(70), 0, 0), verts=16, bev=0.001)

    # Secondary extension arm (length 550 mm, extending to Y = -0.850 m, Z = 1.520 m)
    y_hood_anchor = -0.850
    z_hood_anchor = 1.520
    cyl_axis("arm_secondary_tube", 0.014, 0.440, (0, (y_joint_1 + y_hood_anchor) / 2.0, (z_joint_1 + z_hood_anchor) / 2.0), M["steel_white"], root,
             rot=(math.radians(82), 0, 0), verts=16, bev=0.002)

    # 3. Swivel Hood in Pristine Matte White ABS
    # Suspended from terminal ball joint at Y = -0.850 m
    cyl_axis("hood_ball_joint", 0.022, 0.030, (0, y_hood_anchor, z_hood_anchor - 0.015), M["chrome"], root, axis="Z", verts=20)

    # Spherical bonnet dome (Ø350 mm x 340 mm high, Z = 1.300 to 1.640 m)
    z_hood_ctr = z_hood_anchor - 0.160
    cyl_axis("wall_hood_dome", 0.175, 0.300, (0, y_hood_anchor, z_hood_ctr), M["hood_white"], root, axis="Z", verts=36, bev=0.010)

    # Brushed aluminum perimeter accent trim band
    std.torus("hood_accent_band", 0.176, 0.004, (0, y_hood_anchor, z_hood_ctr), mat=M["aluminum"], parent=root, major=36, minor=8)

    # Front smoked visor
    cyl_axis("wall_hood_visor", 0.178, 0.150, (0, y_hood_anchor - 0.010, z_hood_ctr - 0.050), M["acrylic_smoked"], root, axis="Z", verts=36, bev=0.004)

    # Integrated push-button control keypad on front hood brow
    std.rbox("brow_control_keypad", (0.120, 0.015, 0.040), (0, y_hood_anchor - 0.175, z_hood_ctr + 0.080), mat=M["steel_white"], parent=root, bev=0.002)
    for bi, bx in enumerate((-0.035, 0.0, 0.035)):
        cyl_axis(f"brow_btn_{bi}", 0.006, 0.004, (bx, y_hood_anchor - 0.182, z_hood_ctr + 0.080), M["plastic_dark"], root, axis="Y", verts=12)

    # Power feed departure port
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0, -0.010, 1.550)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building hood_dryer (3 variants)...")
    r_classic  = build_classic_bonnet(0.0, M)
    r_infrared = build_modern_infrared(1.0, M)
    r_wall     = build_wall_mounted(2.0, M)
    roots = [r_classic, r_infrared, r_wall]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total hood_dryer tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("hood_dryer", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.88)
    elapsed = time.time() - t0
    print(f"FINISHED hood_dryer: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
