"""AVITOR Standard Kit: styling_chair (Tier 4 Salon / Spa / Gym pack, asset #33).
Professional hydraulic salon styling chair with 150 mm height adjustment stroke.

Variants:
  - classic: Heavy round chrome disc hydraulic base, black diamond-quilted leather upholstery,
             chrome tubular armrests with leather top pads, classic chrome T-bar footrest.
  - modern: Low-profile matte black square base, tan/cognac ribbed leatherette upholstery with
            channel-stitched horizontal segments, integrated padded armrests, minimalist black U-footrest.
  - premium: Brushed champagne brass circular base, sculptural curved charcoal tub bucket seat
             with champagne contrast perimeter stitching, loose cushion, and cast brass footrest.

Real dimensions:
  - Overall envelope: ~650 x 650 x 850-1000 mm (W x D x H) (with footrest ~760-840 mm deep).
  - Hydraulic lift column: 150 mm stroke travel (seat height 450 to 600 mm).
  - Takara Belmont / Collins / Belvedere salon chair standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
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
    m_leather_black = std._principled("leather_black_diamond", S("#161617"), rough=0.42, noise=0.08, bump=0.05)
    m_leather_cognac = std._principled("leather_cognac_ribbed", S("#8C4E26"), rough=0.38, noise=0.06, bump=0.04)
    m_leather_charcoal = std._principled("leather_charcoal", S("#28292B"), rough=0.40, noise=0.07, bump=0.04)
    m_stitch_champagne = std._principled("stitch_champagne", S("#E6DAC0"), rough=0.35, noise=0.02)
    m_rubber_black = std._principled("rubber_tread_black", S("#121213"), rough=0.82, noise=0.06, bump=0.06)
    m_steel_black = std._principled("steel_black_matte", S("#1C1D1F"), rough=0.45, noise=0.05)
    m_brass = std._principled("brass_champagne", S("#C8A563"), rough=0.24, metal=1.0, noise=0.06)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_cast_dark = std._principled("cast_iron_bracket", S("#262729"), rough=0.55, metal=0.4)

    return dict(
        leather_black=m_leather_black,
        leather_cognac=m_leather_cognac,
        leather_charcoal=m_leather_charcoal,
        stitch_champagne=m_stitch_champagne,
        rubber_black=m_rubber_black,
        steel_black=m_steel_black,
        brass=m_brass,
        chrome=m_chrome,
        stainless=m_stainless,
        cast_dark=m_cast_dark,
    )

# ---------------------------------------------------------------- Variant 1: Classic
def build_classic(x_off, M):
    root = std.root("styling_chair__classic", loc=(x_off, 0, 0))

    # 1. Heavy Round Chrome Disc Hydraulic Base
    # Base disc Ø580 mm, Z = 0 to 0.028 m
    std.torus("base_rubber_ring", 0.285, 0.005, (0, 0, 0.005), mat=M["rubber_black"], parent=root, major=48, minor=12)
    cyl_axis("base_chrome_disc", 0.285, 0.016, (0, 0, 0.012), M["chrome"], root, axis="Z", verts=48, bev=0.003)
    cyl_axis("base_dome_center", 0.120, 0.016, (0, 0, 0.024), M["chrome"], root, axis="Z", verts=36, bev=0.004)

    # 2. Hydraulic Column (Outer shroud + inner piston)
    # 150 mm travel stroke (set at comfortable mid-point ~480 mm seat height)
    cyl_axis("hydraulic_outer_shroud", 0.042, 0.210, (0, 0, 0.135), M["chrome"], root, axis="Z", verts=32, bev=0.002)
    cyl_axis("hydraulic_collar_ring", 0.046, 0.015, (0, 0, 0.235), M["chrome"], root, axis="Z", verts=32, bev=0.002)
    cyl_axis("hydraulic_piston_rod", 0.026, 0.200, (0, 0, 0.335), M["chrome"], root, axis="Z", verts=32, bev=0.001)

    # Foot pump pedal lever
    # Chrome bar angled forward towards -Y and terminating in rubber tread pad
    cyl_axis("pedal_arm_1", 0.008, 0.080, (0.050, -0.040, 0.110), M["chrome"], root, axis="Y", verts=16, bev=0.001)
    # Angled down strut
    cyl_axis("pedal_arm_diag", 0.008, 0.200, (0.050, -0.150, 0.075), M["chrome"], root, rot=(math.radians(35), 0, 0), verts=16, bev=0.001)
    # Rubber foot tread pad
    std.rbox("pedal_rubber_pad", (0.110, 0.046, 0.014), (0.050, -0.240, 0.038), mat=M["rubber_black"], parent=root, bev=0.002)

    # 3. Under-seat Spider Mounting Bracket
    std.rbox("spider_hub", (0.140, 0.140, 0.020), (0, 0, 0.435), mat=M["cast_dark"], parent=root, bev=0.002)
    for sx, sy in [(-0.160, -0.160), (0.160, -0.160), (-0.160, 0.160), (0.160, 0.160)]:
        std.rbox(f"spider_arm_{sx}_{sy}", (0.035, 0.035, 0.015), (sx, sy, 0.440), mat=M["cast_dark"], parent=root, bev=0.002)
        cyl_axis(f"spider_bolt_{sx}_{sy}", 0.006, 0.008, (sx, sy, 0.448), M["stainless"], root, axis="Z", verts=6)

    # 4. Seat Cushion (Black Diamond-Quilted Leather)
    # 520 mm wide x 490 mm deep x 100 mm thick, Z from 0.450 to 0.550 m
    # Front at Y = -0.240 m, rear at Y = +0.250 m
    z_seat = 0.500
    y_seat = 0.005
    std.rbox("seat_cushion_core", (0.520, 0.490, 0.096), (0, y_seat, z_seat), mat=M["leather_black"], parent=root, bev=0.008)

    # Perimeter welt seam piping
    std.rbox("seat_welt_rim", (0.526, 0.496, 0.008), (0, y_seat, z_seat + 0.046), mat=M["leather_black"], parent=root, bev=0.003)

    # Diamond tuft buttons on seat cushion
    tuft_coords_seat = [
        (-0.140, -0.100), (0.0, -0.100), (0.140, -0.100),
        (-0.070,  0.020), (0.070,  0.020),
        (-0.140,  0.140), (0.0,  0.140), (0.140,  0.140),
    ]
    for i, (tx, ty) in enumerate(tuft_coords_seat):
        cyl_axis(f"tuft_seat_{i}", 0.008, 0.004, (tx, ty, z_seat + 0.048), M["chrome"], root, axis="Z", verts=12, bev=0.001)

    # 5. Backrest (Diamond-Quilted Leather)
    # 490 mm wide x 380 mm high x 75 mm thick, inclined at ~100 deg
    # From Z = 0.550 to 0.900 m, Y = 0.210 to 0.280 m
    z_back = 0.725
    y_back = 0.245
    rot_back = (math.radians(-10), 0, 0)
    std.rbox("backrest_cushion", (0.490, 0.075, 0.380), (0, y_back, z_back), mat=M["leather_black"], parent=root, bev=0.008, rot=rot_back)
    std.rbox("backrest_welt", (0.496, 0.079, 0.386), (0, y_back, z_back), mat=M["leather_black"], parent=root, bev=0.003, rot=rot_back)

    # Diamond tufts on backrest
    tuft_coords_back = [
        (-0.140, 0.650), (0.0, 0.650), (0.140, 0.650),
        (-0.070, 0.730), (0.070, 0.730),
        (-0.140, 0.810), (0.0, 0.810), (0.140, 0.810),
    ]
    for i, (tx, tz) in enumerate(tuft_coords_back):
        # Calculate Y along 10 deg incline
        ty = y_back - (tz - z_back) * math.sin(math.radians(10)) - 0.038
        cyl_axis(f"tuft_back_{i}", 0.008, 0.004, (tx, ty, tz), M["chrome"], root, axis="Y", verts=12, bev=0.001)

    # Chrome backrest support bracket spine
    for bx in (-0.160, 0.160):
        std.rbox(f"back_bracket_{bx}", (0.015, 0.030, 0.260), (bx, y_back + 0.035, 0.620), mat=M["chrome"], parent=root, bev=0.002, rot=rot_back)

    # 6. Classic Chrome Tubular Armrests with Leather Top Pads
    # Curved tubular steel frame (Ø28 mm) at X = +-0.290 m
    for side_x, name_s in ((-0.290, "left"), (0.290, "right")):
        # Vertical riser from under-seat
        cyl_axis(f"arm_riser_rear_{name_s}", 0.014, 0.200, (side_x, 0.160, 0.560), M["chrome"], root, axis="Z", verts=20, bev=0.002)
        cyl_axis(f"arm_riser_front_{name_s}", 0.014, 0.180, (side_x, -0.140, 0.550), M["chrome"], root, axis="Z", verts=20, bev=0.002)
        # Horizontal top chrome tube
        cyl_axis(f"arm_top_tube_{name_s}", 0.014, 0.320, (side_x, 0.010, 0.655), M["chrome"], root, axis="Y", verts=20, bev=0.002)
        # Upholstered leather top pad (260 x 55 x 26 mm)
        std.rbox(f"arm_pad_{name_s}", (0.055, 0.260, 0.026), (side_x, 0.010, 0.675), mat=M["leather_black"], parent=root, bev=0.004)

    # 7. Chrome T-Bar Footrest
    # Mounted to front underside of seat frame (Z = 0.440 m, Y = -0.220 m)
    # Diagonal struts extending down and forward to Y = -0.480 m, Z = 0.080 m
    for fx in (-0.100, 0.100):
        cyl_axis(f"footrest_strut_{fx}", 0.012, 0.460, (fx, -0.350, 0.260), M["chrome"], root, rot=(math.radians(38), 0, 0), verts=20, bev=0.002)
    # Transverse T-bar tube (320 mm wide x Ø25 mm)
    cyl_axis("footrest_t_bar", 0.013, 0.320, (0, -0.480, 0.080), M["chrome"], root, axis="X", verts=24, bev=0.002)
    # Ribbed black rubber foot treads on T-bar
    cyl_axis("footrest_rubber_l", 0.016, 0.110, (-0.085, -0.480, 0.080), M["rubber_black"], root, axis="X", verts=20, bev=0.001)
    cyl_axis("footrest_rubber_r", 0.016, 0.110, ( 0.085, -0.480, 0.080), M["rubber_black"], root, axis="X", verts=20, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 2: Modern
def build_modern(x_off, M):
    root = std.root("styling_chair__modern", loc=(x_off, 0, 0))

    # 1. Low-Profile Square Hydraulic Base
    # 520 x 520 mm square with rounded corners, 18 mm thick (Z = 0 to 0.018 m)
    std.rbox("base_square_disc", (0.520, 0.520, 0.016), (0, 0, 0.009), mat=M["steel_black"], parent=root, bev=0.004)
    # Perimeter rubber base gasket
    std.rbox("base_rubber_gasket", (0.524, 0.524, 0.004), (0, 0, 0.002), mat=M["rubber_black"], parent=root, bev=0.001)

    # 2. Hydraulic Column (Matte Black)
    cyl_axis("hydraulic_shroud_black", 0.040, 0.210, (0, 0, 0.125), M["steel_black"], root, axis="Z", verts=32, bev=0.002)
    cyl_axis("hydraulic_collar_black", 0.044, 0.015, (0, 0, 0.225), M["steel_black"], root, axis="Z", verts=32, bev=0.002)
    cyl_axis("hydraulic_piston_black", 0.026, 0.200, (0, 0, 0.325), M["steel_black"], root, axis="Z", verts=32, bev=0.001)

    # Modern pump pedal (Matte black flat bar + rubber pad)
    std.rbox("pedal_arm_modern", (0.024, 0.220, 0.012), (0.040, -0.140, 0.070), mat=M["steel_black"], parent=root, bev=0.002, rot=(math.radians(30), 0, 0))
    std.rbox("pedal_pad_modern", (0.100, 0.048, 0.014), (0.040, -0.235, 0.030), mat=M["rubber_black"], parent=root, bev=0.002)

    # Under-seat mounting cradle
    std.rbox("seat_cradle_black", (0.360, 0.360, 0.020), (0, 0, 0.425), mat=M["steel_black"], parent=root, bev=0.002)

    # 3. Seat Base & Horizontal Ribbed Cushion (Cognac Leatherette)
    # 520 mm wide x 480 mm deep x 90 mm thick, Z from 0.440 to 0.530 m
    z_seat = 0.485
    y_seat = 0.000
    std.rbox("seat_base_cushion", (0.510, 0.470, 0.080), (0, y_seat, z_seat), mat=M["leather_cognac"], parent=root, bev=0.006)

    # Channel-stitched horizontal ribs on seat (4 ribs)
    n_seat_ribs = 4
    dy_s = 0.440 / n_seat_ribs
    for i in range(n_seat_ribs):
        ry = -0.220 + dy_s * (i + 0.5)
        cyl_axis(f"seat_rib_{i}", 0.012, 0.490, (0, ry, z_seat + 0.038), M["leather_cognac"], root, axis="X", verts=16, bev=0.001)

    # 4. Modern Backrest with Horizontal Channel Ribs
    # 480 mm wide x 410 mm high x 70 mm thick, inclined at ~100 deg
    z_back = 0.730
    y_back = 0.235
    rot_back = (math.radians(-10), 0, 0)
    std.rbox("backrest_modern_core", (0.480, 0.070, 0.400), (0, y_back, z_back), mat=M["leather_cognac"], parent=root, bev=0.006, rot=rot_back)

    # 5 horizontal channel ribs across backrest
    n_back_ribs = 5
    dz_b = 0.370 / n_back_ribs
    for i in range(n_back_ribs):
        rz = 0.560 + dz_b * (i + 0.5)
        ry = y_back - (rz - z_back) * math.sin(math.radians(10)) - 0.034
        cyl_axis(f"back_rib_{i}", 0.010, 0.460, (0, ry, rz), M["leather_cognac"], root, axis="X", verts=16, bev=0.001)

    # Matte black backrest mounting uprights
    for bx in (-0.150, 0.150):
        std.rbox(f"back_support_{bx}", (0.020, 0.025, 0.280), (bx, y_back + 0.032, 0.630), mat=M["steel_black"], parent=root, bev=0.002, rot=rot_back)

    # 5. Integrated Padded Armrests (Cognac Leatherette)
    # Sleek tailored armrest bolsters flowing from back to front
    for side_x, name_s in ((-0.275, "left"), (0.275, "right")):
        # Matte black support blade
        std.rbox(f"arm_blade_{name_s}", (0.010, 0.320, 0.160), (side_x, 0.010, 0.560), mat=M["steel_black"], parent=root, bev=0.002)
        # Padded bolster (340 x 55 x 70 mm)
        std.rbox(f"arm_bolster_{name_s}", (0.055, 0.330, 0.070), (side_x, 0.010, 0.640), mat=M["leather_cognac"], parent=root, bev=0.006)
        # Tailored double-stitch trim bead
        cyl_axis(f"arm_stitch_top_{name_s}", 0.002, 0.330, (side_x + 0.024 * (-1 if side_x < 0 else 1), 0.010, 0.672), M["stitch_champagne"], root, axis="Y", verts=8)

    # 6. Modern Suspended U-Footrest (Matte Black Tubular Steel)
    # Front-mounted U-shaped frame (Ø25 mm tube)
    cyl_axis("footrest_u_front", 0.0125, 0.340, (0, -0.440, 0.090), M["steel_black"], root, axis="X", verts=24, bev=0.002)
    # Left and right side arms extending back to under-seat frame
    for side_x, name_s in ((-0.160, "l"), (0.160, "r")):
        cyl_axis(f"footrest_u_side_{name_s}", 0.0125, 0.300, (side_x, -0.300, 0.200), M["steel_black"], root, rot=(math.radians(40), 0, 0), verts=20, bev=0.002)
    # Central rubber foot grip plate
    std.rbox("footrest_step_pad", (0.260, 0.070, 0.014), (0, -0.440, 0.100), mat=M["rubber_black"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 3: Premium
def build_premium(x_off, M):
    root = std.root("styling_chair__premium", loc=(x_off, 0, 0))

    # 1. Brushed Champagne Brass Circular Base
    # Base disc Ø600 mm x 22 mm high (Z = 0 to 0.022 m)
    std.torus("base_brass_rim", 0.295, 0.005, (0, 0, 0.005), mat=M["rubber_black"], parent=root, major=48, minor=12)
    cyl_axis("base_brass_disc", 0.295, 0.018, (0, 0, 0.011), M["brass"], root, axis="Z", verts=48, bev=0.003)
    cyl_axis("base_brass_stepped", 0.140, 0.015, (0, 0, 0.022), M["brass"], root, axis="Z", verts=36, bev=0.003)

    # 2. Brushed Brass Hydraulic Column
    cyl_axis("hydraulic_shroud_brass", 0.042, 0.210, (0, 0, 0.130), M["brass"], root, axis="Z", verts=32, bev=0.002)
    cyl_axis("hydraulic_collar_brass", 0.046, 0.015, (0, 0, 0.230), M["brass"], root, axis="Z", verts=32, bev=0.002)
    cyl_axis("hydraulic_piston_brass", 0.026, 0.200, (0, 0, 0.330), M["brass"], root, axis="Z", verts=32, bev=0.001)

    # Cast brass pump pedal lever with engraved grip lines
    cyl_axis("pedal_arm_brass", 0.008, 0.200, (0.045, -0.150, 0.070), M["brass"], root, rot=(math.radians(32), 0, 0), verts=16, bev=0.001)
    std.rbox("pedal_tread_brass", (0.110, 0.046, 0.014), (0.045, -0.240, 0.035), mat=M["brass"], parent=root, bev=0.002)
    for px in (-0.030, 0.0, 0.030):
        cyl_axis(f"pedal_grip_{px}", 0.002, 0.036, (0.045 + px, -0.240, 0.042), M["rubber_black"], root, axis="Y", verts=8)

    # Under-seat brass/steel mounting flange
    std.rbox("underseat_flange_brass", (0.360, 0.360, 0.022), (0, 0, 0.430), mat=M["brass"], parent=root, bev=0.002)

    # 3. Sculptural Curved Charcoal Bucket Shell
    # Wrap-around barrel / tub bucket silhouette wrapping from left arm, around back, to right arm
    # Outer radius 0.315 m, inner radius 0.255 m, sweeping 230 degrees
    bm = bmesh.new()
    n_pts = 28
    r_outer = 0.315
    r_inner = 0.255
    theta_start = -math.radians(22)
    theta_end = math.pi + math.radians(22)
    d_theta = (theta_end - theta_start) / (n_pts - 1)

    verts_bot_out = []
    verts_top_out = []
    verts_bot_in = []
    verts_top_in = []

    for i in range(n_pts):
        th = theta_start + i * d_theta
        x_dir = math.cos(th)
        y_dir = 1.08 * math.sin(th) # slight oval
        t = abs(i - (n_pts - 1) / 2.0) / ((n_pts - 1) / 2.0)
        # Height: 0.420 m at backrest center (Z = 0.440 to 0.860 m), sloping to 0.210 m at arm fronts (Z = 0.650 m)
        z_h = 0.420 - 0.200 * (t ** 1.6)

        verts_bot_out.append(bm.verts.new((r_outer * x_dir, r_outer * y_dir, 0)))
        verts_top_out.append(bm.verts.new((r_outer * x_dir, r_outer * y_dir, z_h)))
        verts_bot_in.append(bm.verts.new((r_inner * x_dir, r_inner * y_dir, 0.020)))
        verts_top_in.append(bm.verts.new((r_inner * x_dir, r_inner * y_dir, z_h)))

    for i in range(n_pts - 1):
        # Outer wall
        bm.faces.new([verts_bot_out[i], verts_bot_out[i+1], verts_top_out[i+1], verts_top_out[i]])
        # Inner wall
        bm.faces.new([verts_bot_in[i+1], verts_bot_in[i], verts_top_in[i], verts_top_in[i+1]])
        # Top rim
        bm.faces.new([verts_top_out[i], verts_top_out[i+1], verts_top_in[i+1], verts_top_in[i]])
        # Bottom rim
        bm.faces.new([verts_bot_in[i], verts_bot_in[i+1], verts_bot_out[i+1], verts_bot_out[i]])

    # Front end caps of arms
    bm.faces.new([verts_bot_out[0], verts_top_out[0], verts_top_in[0], verts_bot_in[0]])
    bm.faces.new([verts_bot_in[-1], verts_top_in[-1], verts_top_out[-1], verts_bot_out[-1]])

    # Cache top rim coordinates for the welt stitching before freeing bmesh
    rim_coords = [Vector(v.co) + Vector((0, 0.060, 0.440)) for v in verts_top_out]

    bm.normal_update()
    bucket_ob = std._mesh_obj("bucket_shell_charcoal", bm, M["leather_charcoal"], root, smooth=True)
    bucket_ob.location = (0, 0.060, 0.440)
    std.bevel(bucket_ob, width=0.005, segments=3)

    # 4. Loose-Cushion Style Seat Pad (Charcoal Leather)
    # Contoured rounded cushion nestled inside the bucket shell
    # 490 mm wide x 460 mm deep x 100 mm thick, Z from 0.440 to 0.540 m
    std.rbox("loose_cushion_core", (0.490, 0.450, 0.095), (0, 0.030, 0.490), mat=M["leather_charcoal"], parent=root, bev=0.012)
    # Perimeter welt cord around cushion
    std.rbox("cushion_welt_cord", (0.496, 0.456, 0.008), (0, 0.030, 0.535), mat=M["stitch_champagne"], parent=root, bev=0.002)

    # 5. Champagne Contrast Perimeter Welt Ribbon Tracing the Bucket Rim
    # Adds the bespoke luxury highlight
    for i in range(len(rim_coords) - 1):
        v1 = rim_coords[i]
        v2 = rim_coords[i+1]
        diff = v2 - v1
        dist = diff.length
        if dist > 0.001:
            cyl_axis(f"rim_stitch_{i}", 0.003, dist, (v1 + v2)/2.0, M["stitch_champagne"], root,
                     rot=(diff.to_track_quat("Z", "Y").to_euler()), verts=8, bev=0.0005)

    # 6. Sculptural Brushed Brass Footrest
    # Cast brass platform with linear grip relief, cantilevered forward to Y = -0.460 m, Z = 0.080 m
    # Twin tapered brass support arms
    for fx in (-0.110, 0.110):
        cyl_axis(f"footrest_arm_prem_{fx}", 0.014, 0.440, (fx, -0.320, 0.250), M["brass"], root, rot=(math.radians(36), 0, 0), verts=20, bev=0.002)
    # Cast brass footplate (330 mm wide x 110 mm deep x 18 mm thick)
    std.rbox("footrest_plate_brass", (0.330, 0.110, 0.018), (0, -0.460, 0.080), mat=M["brass"], parent=root, bev=0.003)
    # Embossed linear non-slip relief bars
    for ry in (-0.030, 0.0, 0.030):
        std.rbox(f"footrest_rib_brass_{ry}", (0.280, 0.012, 0.004), (0, -0.460 + ry, 0.091), mat=M["rubber_black"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building styling_chair (3 variants)...")
    r_classic = build_classic(0.0, M)
    r_modern  = build_modern(1.1, M)
    r_prem    = build_premium(2.2, M)
    roots = [r_classic, r_modern, r_prem]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total styling_chair tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("styling_chair", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.88)
    elapsed = time.time() - t0
    print(f"FINISHED styling_chair: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
