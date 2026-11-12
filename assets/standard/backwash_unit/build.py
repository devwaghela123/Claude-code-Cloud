"""AVITOR Standard Kit: backwash_unit (Tier 4 Salon / Spa / Gym pack, asset #34).
Professional salon backwash shampoo unit (reclining armchair + tilting wash basin + plumbing pedestal).

Variants:
  - professional: Deep matte black tilting ceramic basin, chrome single-lever mixer tap with flexible
                  pull-out spray hose, ergonomic silicone neck rest, black vinyl armchair, matte black pedestal.
  - scandinavian: Pure white gloss ceramic basin, brushed nickel fixtures, warm natural oak wood side panelling,
                  cream/ivory marine vinyl upholstery, white pedestal shroud.
  - motorized_spa: Full lay-down motorized reclining shampoo lounge with synchronized fold-out legrest in dark graphite
                   vinyl, piano-black gloss basin with integrated chromotherapy cyan LED ring, armrest control keypad.

Real dimensions:
  - Overall envelope: ~1250-1350 x 650 x 950 mm (L x W x H).
  - Takara Belmont Yume / Maletti / Gamma & Bross salon backwash standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (client sits facing -Y, head reclined back into basin at +Y).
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

def build_ceramic_basin(name, y_ctr, z_rim, w, d, h_bowl, mat_basin, mat_neck, parent=None, is_white=False):
    """Builds a sculpted ergonomic ceramic wash basin with front neck scoop and silicone cushion."""
    bm = bmesh.new()
    nx, ny = 14, 12
    grid = []
    for j in range(ny):
        v_row = []
        v_y = (j / (ny - 1) - 0.5) * d
        y_world = y_ctr + v_y
        for i in range(nx):
            v_x = (i / (nx - 1) - 0.5) * w
            z = z_rim
            # Front neck scoop dip (j <= 1, centered near x = 0)
            if j <= 1 and abs(v_x) < 0.12:
                dip = math.cos(abs(v_x) / 0.12 * math.pi / 2.0) * 0.08 * (1.0 - j * 0.4)
                z -= dip
            # Sunken bowl depression
            r_dist = math.sqrt((v_x / (w * 0.40))**2 + ((v_y + 0.04) / (d * 0.36))**2)
            if 0 < j < ny - 2 and 0 < i < nx - 1:
                if r_dist < 1.0:
                    depth = (1.0 - r_dist**1.8) * h_bowl
                    z -= depth
            v_row.append(bm.verts.new((v_x, y_world, z)))
        grid.append(v_row)

    for j in range(ny - 1):
        for i in range(nx - 1):
            bm.faces.new([grid[j][i], grid[j][i+1], grid[j+1][i+1], grid[j+1][i]])

    bm.normal_update()
    ob_basin = std._mesh_obj(name, bm, mat_basin, parent, smooth=True)

    # Solidify modifier for 16 mm thick ceramic casting
    mod_sol = ob_basin.modifiers.new("solid", "SOLIDIFY")
    mod_sol.thickness = 0.016
    mod_sol.offset = -1.0
    std.bevel(ob_basin, width=0.004, segments=2)

    # Silicone neck cushion resting over front scoop
    y_neck = y_ctr - d / 2.0 + 0.020
    z_neck = z_rim - 0.075
    neck_pad = std.rbox(f"{name}_neck_pad", (0.210, 0.045, 0.035), (0, y_neck, z_neck), mat=mat_neck, parent=parent, bev=0.006)

    # Drain strainer basket at bottom of bowl
    drain_y = y_ctr + 0.020
    drain_z = z_rim - h_bowl - 0.005
    cyl_axis(f"{name}_drain_flange", 0.045, 0.006, (0, drain_y, drain_z), std.M("stainless"), parent, axis="Z", verts=24, bev=0.001)
    cyl_axis(f"{name}_drain_plug", 0.020, 0.008, (0, drain_y, drain_z + 0.005), std.M("chrome"), parent, axis="Z", verts=16, bev=0.001)

    return ob_basin

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    m_ceramic_black_matte = std._principled("ceramic_black_matte", S("#18191B"), rough=0.34, coat=0.25, noise=0.03)
    m_ceramic_white_gloss = std._principled("ceramic_white_gloss", S("#F7F7F4"), rough=0.08, coat=1.0, noise=0.02)
    m_ceramic_black_gloss = std._principled("ceramic_black_gloss", S("#0B0C0E"), rough=0.05, coat=1.0)
    m_vinyl_black = std._principled("vinyl_black_salon", S("#151617"), rough=0.40, noise=0.06, bump=0.04)
    m_vinyl_cream = std._principled("vinyl_cream_scandi", S("#ECE7DB"), rough=0.36, noise=0.05, bump=0.03)
    m_vinyl_graphite = std._principled("vinyl_graphite_spa", S("#242629"), rough=0.38, noise=0.06, bump=0.04)
    m_natural_oak = std._principled("natural_oak_scandi", S("#9E7E56"), rough=0.45, noise=0.08, bump=0.05)
    m_silicone_black = std._principled("silicone_neck_black", S("#1C1D1F"), rough=0.68)
    m_silicone_grey = std._principled("silicone_neck_grey", S("#A4A6AC"), rough=0.65)
    m_led_chroma = std._principled("led_chromotherapy", (0.15, 0.85, 1.0), rough=0.3, emis=(0.15, 0.85, 1.0), emis_s=10.0)
    m_steel_black = std._principled("steel_black_matte", S("#1B1C1E"), rough=0.45, noise=0.05)
    m_white_pedestal = std._principled("pedestal_white_abs", S("#EDEDEA"), rough=0.32, noise=0.03)
    m_nickel = std._principled("nickel_brushed", S("#B2B4B6"), rough=0.26, metal=1.0, noise=0.06)
    m_dark_chrome = std._principled("dark_chrome_spa", S("#424448"), rough=0.12, metal=1.0, noise=0.04)
    m_rubber_black = std._principled("rubber_bellows_black", S("#121213"), rough=0.80, noise=0.08, bump=0.08)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_plastic_black = std.M("black_plastic")

    return dict(
        ceramic_black_matte=m_ceramic_black_matte,
        ceramic_white_gloss=m_ceramic_white_gloss,
        ceramic_black_gloss=m_ceramic_black_gloss,
        vinyl_black=m_vinyl_black,
        vinyl_cream=m_vinyl_cream,
        vinyl_graphite=m_vinyl_graphite,
        natural_oak=m_natural_oak,
        silicone_black=m_silicone_black,
        silicone_grey=m_silicone_grey,
        led_chroma=m_led_chroma,
        steel_black=m_steel_black,
        white_pedestal=m_white_pedestal,
        nickel=m_nickel,
        dark_chrome=m_dark_chrome,
        rubber_black=m_rubber_black,
        chrome=m_chrome,
        stainless=m_stainless,
        plastic_black=m_plastic_black,
    )

# ---------------------------------------------------------------- Variant 1: Professional
def build_professional(x_off, M):
    root = std.root("backwash_unit__professional", loc=(x_off, 0, 0))

    # 1. Structural Pedestal Chassis (Rear half, Y = 0.08 to 0.60 m)
    # Houses plumbing connections, drain trap, and basin tilt mechanism
    y_ped = 0.340
    std.rbox("pedestal_shroud", (0.500, 0.480, 0.720), (0, y_ped, 0.360), mat=M["steel_black"], parent=root, bev=0.008)

    # Rear plumbing maintenance access door facing +Y
    std.rbox("plumbing_access_door", (0.420, 0.008, 0.560), (0, y_ped + 0.244, 0.350), mat=M["steel_black"], parent=root, bev=0.002)
    # Stamped ventilation louvers on access door
    for lz in (0.240, 0.300, 0.360, 0.420):
        std.rbox(f"louver_{lz}", (0.280, 0.004, 0.015), (0, y_ped + 0.248, lz), mat=M["plastic_black"], parent=root, bev=0.001)
    # Access door thumb fasteners
    for fx in (-0.180, 0.180):
        cyl_axis(f"door_fastener_{fx}", 0.008, 0.006, (fx, y_ped + 0.250, 0.580), M["stainless"], root, axis="Y", verts=12)

    # 2. Basin Tilting Mechanism with Rubber Accordion Bellows
    # Pleated bellows boot connecting pedestal top (Z = 0.720 m) to basin underside (Z = 0.780 m)
    for b_idx, b_z in enumerate((0.730, 0.750, 0.770)):
        std.torus(f"tilt_bellows_{b_idx}", 0.120, 0.012, (0, y_ped, b_z), mat=M["rubber_black"], parent=root, major=32, minor=12)

    # 3. Deep Matte Black Tilting Ceramic Wash Basin
    # Width 540 mm, Depth 520 mm, Rim at Z = 0.950 m, Bowl depth 180 mm
    build_ceramic_basin("basin_black_matte", y_ped, 0.950, 0.540, 0.520, 0.180,
                        M["ceramic_black_matte"], M["silicone_black"], root)

    # 4. Chrome Mixer Tap & Pull-Out Shower Wand (Rear faucet deck at Y = y_ped + 0.180)
    faucet_y = y_ped + 0.180
    faucet_z = 0.950
    # Single-lever mixer tap body on right side (X = +0.130)
    cyl_axis("faucet_body", 0.022, 0.110, (0.130, faucet_y, faucet_z + 0.055), M["chrome"], root, axis="Z", verts=24, bev=0.002)
    # Spout neck extending towards basin bowl
    cyl_axis("faucet_spout", 0.010, 0.080, (0.130, faucet_y - 0.035, faucet_z + 0.095), M["chrome"], root, axis="Y", verts=16, bev=0.001)
    # Flat single-lever mixer handle
    std.rbox("faucet_lever", (0.018, 0.080, 0.008), (0.130, faucet_y - 0.010, faucet_z + 0.115), mat=M["chrome"], parent=root, bev=0.001)

    # Pull-out spray nozzle / shower wand on left side (X = -0.130)
    cyl_axis("shower_socket_cup", 0.024, 0.012, (-0.130, faucet_y, faucet_z + 0.006), M["chrome"], root, axis="Z", verts=20, bev=0.002)
    # Ergonomic spray wand
    cyl_axis("shower_wand_head", 0.018, 0.090, (-0.130, faucet_y, faucet_z + 0.050), M["chrome"], root, axis="Z", verts=20, bev=0.002)
    cyl_axis("shower_hose_stub", 0.008, 0.020, (-0.130, faucet_y, faucet_z - 0.010), M["plastic_black"], root, axis="Z", verts=12)

    # 5. Professional Black Vinyl Reclining Armchair (Front half, Y = -0.600 to 0.080 m)
    # Seat cushion at Z = 0.450 m (520 mm wide x 480 mm deep x 110 mm thick)
    y_seat = -0.260
    z_seat = 0.450
    std.rbox("armchair_seat_cushion", (0.520, 0.480, 0.110), (0, y_seat, z_seat), mat=M["vinyl_black"], parent=root, bev=0.008)

    # Ergonomic reclining backrest (inclined ~118 deg back towards the basin)
    # From Z = 0.500 to 0.860 m, Y = -0.080 to +0.090 m
    rot_back = (math.radians(-28), 0, 0) # 28 deg recline from vertical
    std.rbox("armchair_backrest", (0.500, 0.080, 0.420), (0, -0.010, 0.670), mat=M["vinyl_black"], parent=root, bev=0.008, rot=rot_back)

    # Armchair side support panels and padded arm bolsters
    for side_x, name_s in ((-0.290, "left"), (0.290, "right")):
        # Structural steel side panel
        std.rbox(f"side_panel_{name_s}", (0.020, 0.640, 0.540), (side_x, -0.160, 0.280), mat=M["steel_black"], parent=root, bev=0.004)
        # Padded black vinyl armrest cap (620 x 60 x 40 mm) at Z = 0.570 m
        std.rbox(f"armrest_pad_{name_s}", (0.060, 0.620, 0.040), (side_x, -0.160, 0.570), mat=M["vinyl_black"], parent=root, bev=0.006)

    # 6. Plumbing Departure Ports
    p_hw = bpy.data.objects.new("PORT_hw_supply_1", None)
    p_hw.empty_display_type = "PLAIN_AXES"
    p_hw.location = (0.080, y_ped + 0.150, 0.120)
    p_hw.rotation_euler = (0, 0, 0)
    std._link(p_hw, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0, y_ped + 0.020, 0.080)
    p_drain.rotation_euler = (math.pi, 0, 0) # pointing down -Z
    std._link(p_drain, root)

    return root

# ---------------------------------------------------------------- Variant 2: Scandinavian
def build_scandinavian(x_off, M):
    root = std.root("backwash_unit__scandinavian", loc=(x_off, 0, 0))

    y_ped = 0.340

    # 1. Scandinavian Internal Chassis & White Composite Pedestal
    std.rbox("pedestal_shroud_white", (0.480, 0.480, 0.720), (0, y_ped, 0.360), mat=M["white_pedestal"], parent=root, bev=0.008)

    # 2. Natural Oak Wood Side Panelling (Outer flanks of chair and pedestal)
    # Vertical grain warm oak panels spanning the full length (Y = -0.580 to +0.580 m)
    for side_x, name_s in ((-0.310, "left"), (0.310, "right")):
        # Full length natural oak side planking
        std.rbox(f"scandi_wood_side_{name_s}", (0.022, 1.160, 0.560), (side_x, 0.000, 0.290), mat=M["natural_oak"], parent=root, bev=0.004)
        # Solid natural oak shaped armrest cap (620 x 65 x 30 mm)
        std.rbox(f"scandi_wood_arm_{name_s}", (0.065, 0.620, 0.030), (side_x, -0.160, 0.585), mat=M["natural_oak"], parent=root, bev=0.004)

    # Bellows boot in white/light grey rubber
    for b_idx, b_z in enumerate((0.730, 0.750, 0.770)):
        std.torus(f"bellows_scandi_{b_idx}", 0.120, 0.012, (0, y_ped, b_z), mat=M["white_pedestal"], parent=root, major=32, minor=12)

    # 3. Pure White Gloss Ceramic Wash Basin
    build_ceramic_basin("basin_white_gloss", y_ped, 0.950, 0.540, 0.520, 0.180,
                        M["ceramic_white_gloss"], M["silicone_grey"], root, is_white=True)

    # 4. Brushed Nickel Plumbing Fixtures
    faucet_y = y_ped + 0.180
    faucet_z = 0.950
    # Brushed nickel single-lever mixer tap body
    cyl_axis("faucet_nickel_body", 0.022, 0.110, (0.130, faucet_y, faucet_z + 0.055), M["nickel"], root, axis="Z", verts=24, bev=0.002)
    cyl_axis("faucet_nickel_spout", 0.010, 0.080, (0.130, faucet_y - 0.035, faucet_z + 0.095), M["nickel"], root, axis="Y", verts=16, bev=0.001)
    std.rbox("faucet_nickel_lever", (0.018, 0.080, 0.008), (0.130, faucet_y - 0.010, faucet_z + 0.115), mat=M["nickel"], parent=root, bev=0.001)

    # Brushed nickel pull-out spray nozzle
    cyl_axis("shower_nickel_cup", 0.024, 0.012, (-0.130, faucet_y, faucet_z + 0.006), M["nickel"], root, axis="Z", verts=20, bev=0.002)
    cyl_axis("shower_nickel_wand", 0.018, 0.090, (-0.130, faucet_y, faucet_z + 0.050), M["nickel"], root, axis="Z", verts=20, bev=0.002)

    # 5. Scandinavian Cream Vinyl Armchair
    y_seat = -0.260
    z_seat = 0.450
    std.rbox("scandi_seat_cushion", (0.500, 0.480, 0.110), (0, y_seat, z_seat), mat=M["vinyl_cream"], parent=root, bev=0.010)

    # Reclined backrest in cream vinyl
    rot_back = (math.radians(-28), 0, 0)
    std.rbox("scandi_backrest", (0.480, 0.080, 0.420), (0, -0.010, 0.670), mat=M["vinyl_cream"], parent=root, bev=0.010, rot=rot_back)

    # Plumbing Departure Ports
    p_hw = bpy.data.objects.new("PORT_hw_supply_1", None)
    p_hw.empty_display_type = "PLAIN_AXES"
    p_hw.location = (0.080, y_ped + 0.150, 0.120)
    std._link(p_hw, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0, y_ped + 0.020, 0.080)
    p_drain.rotation_euler = (math.pi, 0, 0)
    std._link(p_drain, root)

    return root

# ---------------------------------------------------------------- Variant 3: Motorized Spa
def build_motorized_spa(x_off, M):
    root = std.root("backwash_unit__motorized_spa", loc=(x_off, 0, 0))

    y_ped = 0.360

    # 1. Structural Spa Enclosure (Rear Pedestal Column)
    std.rbox("pedestal_spa_shroud", (0.520, 0.500, 0.720), (0, y_ped, 0.360), mat=M["steel_black"], parent=root, bev=0.008)

    # Rubber bellows
    for b_idx, b_z in enumerate((0.730, 0.750, 0.770)):
        std.torus(f"bellows_spa_{b_idx}", 0.120, 0.012, (0, y_ped, b_z), mat=M["rubber_black"], parent=root, major=32, minor=12)

    # 2. Piano-Black Gloss Ceramic Basin with Chromotherapy LED Light Ring
    build_ceramic_basin("basin_piano_black", y_ped, 0.950, 0.550, 0.530, 0.190,
                        M["ceramic_black_gloss"], M["silicone_black"], root)

    # Integrated Chromotherapy Cyan LED Light Ring (Runs beneath interior rim)
    std.torus("chromotherapy_led_ring", 0.180, 0.006, (0, y_ped + 0.020, 0.930), mat=M["led_chroma"], parent=root, major=40, minor=10)

    # 3. Dark Chrome Luxury Plumbing Fixtures
    faucet_y = y_ped + 0.190
    faucet_z = 0.950
    cyl_axis("faucet_dark_body", 0.024, 0.115, (0.130, faucet_y, faucet_z + 0.058), M["dark_chrome"], root, axis="Z", verts=24, bev=0.002)
    cyl_axis("faucet_dark_spout", 0.011, 0.085, (0.130, faucet_y - 0.040, faucet_z + 0.100), M["dark_chrome"], root, axis="Y", verts=16, bev=0.001)
    std.rbox("faucet_dark_lever", (0.018, 0.080, 0.008), (0.130, faucet_y - 0.010, faucet_z + 0.120), mat=M["dark_chrome"], parent=root, bev=0.001)

    cyl_axis("shower_dark_cup", 0.024, 0.012, (-0.130, faucet_y, faucet_z + 0.006), M["dark_chrome"], root, axis="Z", verts=20, bev=0.002)
    cyl_axis("shower_dark_wand", 0.018, 0.095, (-0.130, faucet_y, faucet_z + 0.052), M["dark_chrome"], root, axis="Z", verts=20, bev=0.002)

    # 4. Full Lay-down Reclining Spa Lounge in Dark Graphite Vinyl
    # Multi-segment ergonomic cushions with channel stitching
    y_seat = -0.250
    z_seat = 0.450
    std.rbox("spa_seat_cushion", (0.520, 0.460, 0.110), (0, y_seat, z_seat), mat=M["vinyl_graphite"], parent=root, bev=0.010)

    # Deep reclined backrest (~125 deg angle for full relaxation)
    rot_back_spa = (math.radians(-35), 0, 0)
    std.rbox("spa_backrest", (0.500, 0.090, 0.440), (0, 0.000, 0.650), mat=M["vinyl_graphite"], parent=root, bev=0.010, rot=rot_back_spa)

    # Synchronized Motorized Fold-Out Legrest / Ottoman at Front (-Y)
    # Extends forward from under seat: 500 mm wide x 360 mm deep x 90 mm thick
    # Angled forward at 25 deg (Z = 0.340 m, Y = -0.620 m)
    rot_leg = (math.radians(25), 0, 0)
    std.rbox("spa_legrest_cushion", (0.500, 0.360, 0.090), (0, -0.620, 0.340), mat=M["vinyl_graphite"], parent=root, bev=0.010, rot=rot_leg)

    # Motorized scissor actuator struts underneath legrest
    for sx in (-0.180, 0.180):
        cyl_axis(f"actuator_strut_{sx}", 0.010, 0.320, (sx, -0.520, 0.220), M["steel_black"], root, rot=(math.radians(35), 0, 0), verts=16, bev=0.001)

    # Armrests with Integrated Stylist Control Keypad
    for side_x, name_s in ((-0.295, "left"), (0.295, "right")):
        std.rbox(f"spa_side_panel_{name_s}", (0.024, 0.700, 0.540), (side_x, -0.160, 0.280), mat=M["steel_black"], parent=root, bev=0.004)
        std.rbox(f"spa_arm_pad_{name_s}", (0.065, 0.680, 0.045), (side_x, -0.160, 0.575), mat=M["vinyl_graphite"], parent=root, bev=0.006)

    # Stylist-side control keypad on right armrest (facing +X / top)
    std.rbox("control_keypad_plate", (0.035, 0.120, 0.004), (0.295, 0.020, 0.600), mat=M["dark_chrome"], parent=root, bev=0.001)
    # 4 micro-pushbuttons (Auto, Return, Leg Up, Leg Down)
    for bi, by in enumerate((-0.035, -0.010, 0.015, 0.040)):
        cyl_axis(f"keypad_btn_{bi}", 0.006, 0.003, (0.295, 0.020 + by, 0.603), M["steel_black"], root, axis="Z", verts=12)
    # Pilot cyan status LED
    cyl_axis("keypad_led", 0.003, 0.002, (0.295, -0.030, 0.603), M["led_chroma"], root, axis="Z", verts=8)

    # Plumbing & Power Ports
    p_hw = bpy.data.objects.new("PORT_hw_supply_1", None)
    p_hw.empty_display_type = "PLAIN_AXES"
    p_hw.location = (0.080, y_ped + 0.150, 0.120)
    std._link(p_hw, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0, y_ped + 0.020, 0.080)
    p_drain.rotation_euler = (math.pi, 0, 0)
    std._link(p_drain, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0, y_ped + 0.200, 0.050)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building backwash_unit (3 variants)...")
    r_pro   = build_professional(0.0, M)
    r_scand = build_scandinavian(1.3, M)
    r_spa   = build_motorized_spa(2.6, M)
    roots = [r_pro, r_scand, r_spa]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total backwash_unit tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("backwash_unit", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.90)
    elapsed = time.time() - t0
    print(f"FINISHED backwash_unit: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
