"""AVITOR Standard Kit: styling_station (Tier 4 Salon / Spa / Gym pack, asset #32).
Professional salon styling station (mirror + counter console + lighting + tool holsters).

Variants:
  - minimalist: Wall-mounted LED backlit arched mirror, floating black oak console shelf with concealed drawer,
                integrated brass hairdryer & iron holster rings, wall-mounted steel tubular footrest.
  - industrial: Freestanding double-sided station with heavy powder-coated steel tubular box frame,
                twin mirrors (front & rear) with perimeter rivets, central lockable reclaimed timber drawers,
                laser-cut steel side tool wings, and twin non-slip tubular footrests.
  - modern_luxury: Monolithic full-length bronze-framed rectangular mirror with continuous warm 2700K halo rim lighting,
                   cantilevered Calacatta marble shelf, architectural fluted oak pedestal base, and brushed bronze hardware.

Real dimensions:
  - Overall envelope: ~900 x 350 x 1950 mm (W x D x H).
  - Takara Belmont / Gamma & Bross / REM UK salon styling station standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", verts=32, bev=0.002, seg=2, cap=True):
    rot = (0, 0, 0)
    if axis == "X":
        rot = (0, math.pi / 2, 0)
    elif axis == "Y":
        rot = (math.pi / 2, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def create_arch_slab(name, width, h_base, h_arch, depth, mat, parent=None, n_seg=32, bev=0.003):
    """Creates a vertical arched slab with rectangular base and semi-circular arch top."""
    bm = bmesh.new()
    w, d = width, depth
    r = w / 2.0

    front_verts = []
    front_verts.append(bm.verts.new((-w/2, -d/2, 0)))
    front_verts.append(bm.verts.new((w/2, -d/2, 0)))
    front_verts.append(bm.verts.new((w/2, -d/2, h_base)))

    for i in range(1, n_seg):
        theta = math.pi * (n_seg - i) / n_seg
        x = r * math.cos(theta)
        z = h_base + r * math.sin(theta)
        front_verts.append(bm.verts.new((x, -d/2, z)))

    front_verts.append(bm.verts.new((-w/2, -d/2, h_base)))

    back_verts = [bm.verts.new((v.co.x, d/2, v.co.z)) for v in front_verts]

    f_front = bm.faces.new(front_verts)
    f_back = bm.faces.new(list(reversed(back_verts)))

    n = len(front_verts)
    for i in range(n):
        v1 = front_verts[i]
        v2 = front_verts[(i + 1) % n]
        v3 = back_verts[(i + 1) % n]
        v4 = back_verts[i]
        bm.faces.new([v1, v2, v3, v4])

    bmesh.ops.triangulate(bm, faces=[f_front, f_back])
    bm.normal_update()

    ob = std._mesh_obj(name, bm, mat, parent)
    if bev > 0:
        std.bevel(ob, width=bev, segments=3)
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    m_black_oak = std._principled("black_oak", S("#181819"), rough=0.45, noise=0.08, bump=0.05)
    m_reclaimed_timber = std._principled("reclaimed_timber", S("#524032"), rough=0.55, noise=0.10, bump=0.06)
    m_fluted_oak = std._principled("fluted_oak", S("#6D5036"), rough=0.40, noise=0.07, bump=0.04)
    m_calacatta_marble = std._principled("calacatta_marble", S("#F3F3F0"), rough=0.10, coat=0.8, noise=0.03)
    m_mirror = std._principled("mirror_surface", (0.98, 0.98, 0.98), rough=0.005, metal=1.0, noise=0.0)
    m_mirror_bronze = std._principled("mirror_bronze", S("#C8A682"), rough=0.010, metal=1.0, noise=0.0)
    m_steel_black = std._principled("steel_black_matte", S("#1E1F21"), rough=0.42, noise=0.05)
    m_steel_industrial = std._principled("steel_industrial_dark", S("#2B2C2E"), rough=0.38, metal=0.75, noise=0.08)
    m_brass = std._principled("brass_champagne", S("#C8A563"), rough=0.22, metal=1.0, noise=0.06)
    m_bronze = std._principled("bronze_brushed", S("#A88152"), rough=0.26, metal=1.0, noise=0.06)
    m_led_halo = std._principled("led_halo_warm", (1.0, 0.95, 0.88), rough=0.4, emis=(1.0, 0.94, 0.84), emis_s=12.0)
    m_led_backlight = std._principled("led_backlight_diffuse", (1.0, 0.96, 0.90), rough=0.5, emis=(1.0, 0.95, 0.88), emis_s=6.0)
    m_silicone = std._principled("silicone_black", S("#1F2022"), rough=0.65, noise=0.02)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_plastic_black = std.M("black_plastic")

    return dict(
        black_oak=m_black_oak,
        reclaimed_timber=m_reclaimed_timber,
        fluted_oak=m_fluted_oak,
        calacatta_marble=m_calacatta_marble,
        mirror=m_mirror,
        mirror_bronze=m_mirror_bronze,
        steel_black=m_steel_black,
        steel_industrial=m_steel_industrial,
        brass=m_brass,
        bronze=m_bronze,
        led_halo=m_led_halo,
        led_backlight=m_led_backlight,
        silicone=m_silicone,
        chrome=m_chrome,
        stainless=m_stainless,
        plastic_black=m_plastic_black,
    )

# ---------------------------------------------------------------- Variant 1: Minimalist
def build_minimalist(x_off, M):
    root = std.root("styling_station__minimalist", loc=(x_off, 0, 0))

    # 1. Wall cleat / mounting plate (against Y = 0)
    std.rbox("wall_cleat", (0.800, 0.015, 0.080), (0, -0.008, 1.400), mat=M["steel_black"], parent=root, bev=0.002)

    # 2. LED Backlight Halo Diffuser Plate
    # Arched diffuser slightly larger than mirror to cast soft wall glow
    w_halo = 0.850
    h_base_halo = 0.640
    h_arch_halo = w_halo / 2.0
    halo = create_arch_slab("led_halo_diffuser", w_halo, h_base_halo, h_arch_halo, 0.012, M["led_backlight"], root, n_seg=32, bev=0.002)
    halo.location = (0, -0.014, 0.880)

    # 3. Arched Mirror Frame & Bezel
    w_m = 0.820
    h_base_m = 0.630
    h_arch_m = w_m / 2.0
    frame = create_arch_slab("mirror_frame_arched", w_m, h_base_m, h_arch_m, 0.022, M["steel_black"], root, n_seg=32, bev=0.003)
    frame.location = (0, -0.026, 0.880)

    # Front reflective mirror plate
    mirror_plate = create_arch_slab("mirror_glass", w_m - 0.020, h_base_m - 0.010, (w_m - 0.020)/2.0, 0.004, M["mirror"], root, n_seg=32, bev=0.001)
    mirror_plate.location = (0, -0.038, 0.890)

    # 4. Floating Black Oak Shelf Console
    # 880 mm wide x 320 mm deep x 60 mm thick, Z from 0.760 to 0.820 m
    # Counter front at Y = -0.320 m
    y_shelf_ctr = -0.160
    z_shelf_ctr = 0.790
    std.rbox("console_shelf", (0.880, 0.320, 0.060), (0, y_shelf_ctr, z_shelf_ctr), mat=M["black_oak"], parent=root, bev=0.005)

    # Under-shelf slim concealed storage drawer
    std.rbox("drawer_face", (0.540, 0.004, 0.046), (0, -0.322, z_shelf_ctr), mat=M["black_oak"], parent=root, bev=0.001)
    # Subtle finger-pull notch on drawer underside
    std.rbox("drawer_pull_notch", (0.120, 0.012, 0.006), (0, -0.316, z_shelf_ctr - 0.024), mat=M["steel_black"], parent=root, bev=0.001)

    # 5. Integrated Tool Holsters (Right side of shelf)
    # Hairdryer holster ring (Ø86 mm outer, Ø72 mm inner)
    hx, hy, hz = 0.320, -0.160, 0.820
    std.torus("hairdryer_ring", 0.042, 0.005, (hx, hy, hz + 0.003), mat=M["brass"], parent=root)
    # Suspended silicone cylinder / nozzle cup underneath
    cyl_axis("hairdryer_sleeve", 0.038, 0.120, (hx, hy, hz - 0.060), M["silicone"], root, axis="Z", verts=24, bev=0.002)
    std.torus("hairdryer_sleeve_rim", 0.038, 0.003, (hx, hy, hz - 0.120), mat=M["brass"], parent=root)

    # Secondary iron / tong holster (Ø44 mm outer, Ø34 mm inner)
    hx2, hy2, hz2 = 0.320, -0.250, 0.820
    std.torus("iron_ring", 0.022, 0.004, (hx2, hy2, hz2 + 0.003), mat=M["brass"], parent=root)
    cyl_axis("iron_sleeve", 0.020, 0.140, (hx2, hy2, hz2 - 0.070), M["silicone"], root, axis="Z", verts=20, bev=0.002)

    # 6. Integrated Electrical Power Outlet (Side apron)
    std.rbox("outlet_plate", (0.004, 0.080, 0.045), (0.442, -0.160, z_shelf_ctr), mat=M["steel_black"], parent=root, bev=0.001)
    cyl_axis("outlet_socket_1", 0.008, 0.002, (0.444, -0.180, z_shelf_ctr), M["plastic_black"], root, axis="X", verts=12)
    cyl_axis("outlet_socket_2", 0.008, 0.002, (0.444, -0.140, z_shelf_ctr), M["plastic_black"], root, axis="X", verts=12)

    # 7. Wall-Mounted Tubular Steel Footrest
    # Ø28 mm tube at Z = 0.180 m, extending to Y = -0.220 m
    cyl_axis("footrest_bar", 0.014, 0.700, (0, -0.220, 0.180), M["steel_black"], root, axis="X", verts=24, bev=0.002)
    # Two cantilever support standoffs
    for sx in (-0.280, 0.280):
        cyl_axis(f"footrest_standoff_{sx}", 0.012, 0.210, (sx, -0.105, 0.180), M["steel_black"], root, axis="Y", verts=16, bev=0.002)
        cyl_axis(f"footrest_wall_flange_{sx}", 0.030, 0.008, (sx, -0.004, 0.180), M["steel_black"], root, axis="Y", verts=20, bev=0.002)

    # Power supply drop / feed empty
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.400, -0.020, 0.100)
    p_pwr.rotation_euler = (0, 0, 0)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: Industrial
def build_industrial(x_off, M):
    root = std.root("styling_station__industrial", loc=(x_off, 0, 0))

    # 1. Structural Steel Box-Tube Framework (Freestanding double-sided)
    # 4 vertical box-section uprights (35 x 35 mm): X = +-0.420, Y = +-0.150, Z = 0.030 to 1.950 m
    w_frame = 0.840
    d_frame = 0.300
    h_top = 1.950
    z_base = 0.030

    upright_locs = [
        (-w_frame/2, -d_frame/2),
        ( w_frame/2, -d_frame/2),
        (-w_frame/2,  d_frame/2),
        ( w_frame/2,  d_frame/2),
    ]

    for i, (ux, uy) in enumerate(upright_locs):
        std.rbox(f"upright_{i}", (0.035, 0.035, h_top - z_base), (ux, uy, (h_top + z_base)/2.0), mat=M["steel_industrial"], parent=root, bev=0.002)
        # Heavy industrial levelling feet
        cyl_axis(f"foot_pad_{i}", 0.032, 0.015, (ux, uy, 0.008), M["steel_industrial"], root, axis="Z", verts=20, bev=0.002)
        cyl_axis(f"foot_stud_{i}", 0.009, 0.020, (ux, uy, 0.022), M["stainless"], root, axis="Z", verts=12)

    # Horizontal tie cross-rails
    # Top frame rails
    std.rbox("top_rail_front", (w_frame, 0.035, 0.035), (0, -d_frame/2, h_top - 0.018), mat=M["steel_industrial"], parent=root, bev=0.002)
    std.rbox("top_rail_back",  (w_frame, 0.035, 0.035), (0,  d_frame/2, h_top - 0.018), mat=M["steel_industrial"], parent=root, bev=0.002)
    std.rbox("top_rail_left",  (0.035, d_frame - 0.035, 0.035), (-w_frame/2, 0, h_top - 0.018), mat=M["steel_industrial"], parent=root, bev=0.002)
    std.rbox("top_rail_right", (0.035, d_frame - 0.035, 0.035), ( w_frame/2, 0, h_top - 0.018), mat=M["steel_industrial"], parent=root, bev=0.002)

    # Counter support rails at Z = 0.740 and Z = 0.880
    for zr in (0.740, 0.880):
        std.rbox(f"mid_rail_front_{zr}", (w_frame, 0.035, 0.035), (0, -d_frame/2, zr), mat=M["steel_industrial"], parent=root, bev=0.002)
        std.rbox(f"mid_rail_back_{zr}",  (w_frame, 0.035, 0.035), (0,  d_frame/2, zr), mat=M["steel_industrial"], parent=root, bev=0.002)
        std.rbox(f"mid_rail_left_{zr}",  (0.035, d_frame - 0.035, 0.035), (-w_frame/2, 0, zr), mat=M["steel_industrial"], parent=root, bev=0.002)
        std.rbox(f"mid_rail_right_{zr}", (0.035, d_frame - 0.035, 0.035), ( w_frame/2, 0, zr), mat=M["steel_industrial"], parent=root, bev=0.002)

    # Base tie stretchers at Z = 0.060
    std.rbox("base_rail_left",  (0.035, d_frame - 0.035, 0.030), (-w_frame/2, 0, 0.060), mat=M["steel_industrial"], parent=root, bev=0.002)
    std.rbox("base_rail_right", (0.035, d_frame - 0.035, 0.030), ( w_frame/2, 0, 0.060), mat=M["steel_industrial"], parent=root, bev=0.002)

    # Corner gussets with simulated fasteners
    for gx in (-w_frame/2 + 0.035, w_frame/2 - 0.035):
        for gy in (-d_frame/2, d_frame/2):
            std.rbox(f"gusset_top_{gx}_{gy}", (0.040, 0.006, 0.040), (gx, gy, h_top - 0.045), mat=M["steel_industrial"], parent=root, bev=0.001)

    # 2. Twin Mirrors (Double-Sided: Front facing -Y, Rear facing +Y)
    w_mir = 0.760
    h_mir = 1.010
    z_mir = 0.900 + h_mir / 2.0

    # Front mirror assembly
    std.rbox("mirror_frame_front", (w_mir, 0.018, h_mir), (0, -0.025, z_mir), mat=M["steel_industrial"], parent=root, bev=0.002)
    std.rbox("mirror_glass_front", (w_mir - 0.030, 0.004, h_mir - 0.030), (0, -0.035, z_mir), mat=M["mirror"], parent=root, bev=0.001)

    # Rear mirror assembly
    std.rbox("mirror_frame_back", (w_mir, 0.018, h_mir), (0, 0.025, z_mir), mat=M["steel_industrial"], parent=root, bev=0.002)
    std.rbox("mirror_glass_back", (w_mir - 0.030, 0.004, h_mir - 0.030), (0, 0.035, z_mir), mat=M["mirror"], parent=root, bev=0.001)

    # Rivets / hex bolts along frame edges
    for rx in (-w_mir/2 + 0.015, w_mir/2 - 0.015):
        for rz in (z_mir - h_mir/2 + 0.050, z_mir, z_mir + h_mir/2 - 0.050):
            cyl_axis(f"rivet_f_{rx}_{rz}", 0.005, 0.004, (rx, -0.036, rz), M["stainless"], root, axis="Y", verts=8)
            cyl_axis(f"rivet_b_{rx}_{rz}", 0.005, 0.004, (rx,  0.036, rz), M["stainless"], root, axis="Y", verts=8)

    # 3. Central Reclaimed Timber Drawer Cabinet
    # Suspended between Z = 0.740 and 0.880 (140 mm high x 780 mm wide x 290 mm deep)
    std.rbox("cabinet_carcase", (0.780, 0.280, 0.136), (0, 0, 0.810), mat=M["reclaimed_timber"], parent=root, bev=0.003)

    # Front drawer (-Y)
    std.rbox("drawer_front_f", (0.750, 0.016, 0.120), (0, -0.145, 0.810), mat=M["reclaimed_timber"], parent=root, bev=0.002)
    # Heavy knurled black iron bar handle (180 mm wide)
    cyl_axis("handle_bar_f", 0.007, 0.180, (0, -0.170, 0.810), M["steel_black"], root, axis="X", verts=16, bev=0.001)
    cyl_axis("handle_post_fl", 0.006, 0.020, (-0.080, -0.158, 0.810), M["steel_black"], root, axis="Y", verts=12)
    cyl_axis("handle_post_fr", 0.006, 0.020, ( 0.080, -0.158, 0.810), M["steel_black"], root, axis="Y", verts=12)
    # Vintage brass lock cylinder
    cyl_axis("lock_cyl_f", 0.008, 0.006, (0.300, -0.155, 0.840), M["brass"], root, axis="Y", verts=16, bev=0.001)

    # Rear drawer (+Y)
    std.rbox("drawer_front_b", (0.750, 0.016, 0.120), (0, 0.145, 0.810), mat=M["reclaimed_timber"], parent=root, bev=0.002)
    cyl_axis("handle_bar_b", 0.007, 0.180, (0, 0.170, 0.810), M["steel_black"], root, axis="X", verts=16, bev=0.001)
    cyl_axis("handle_post_bl", 0.006, 0.020, (-0.080, 0.158, 0.810), M["steel_black"], root, axis="Y", verts=12)
    cyl_axis("handle_post_br", 0.006, 0.020, ( 0.080, 0.158, 0.810), M["steel_black"], root, axis="Y", verts=12)
    cyl_axis("lock_cyl_b", 0.008, 0.006, (-0.300, 0.155, 0.840), M["brass"], root, axis="Y", verts=16, bev=0.001)

    # 4. Laser-Cut Steel Side Accessory Wings & Tool Holsters
    for side_x, name_s in ((-w_frame/2 - 0.025, "left"), (w_frame/2 + 0.025, "right")):
        # Side mounting bracket
        std.rbox(f"side_wing_{name_s}", (0.006, 0.240, 0.100), (side_x, 0, 0.810), mat=M["steel_industrial"], parent=root, bev=0.001)
        # Hairdryer holster ring
        std.torus(f"dryer_ring_{name_s}", 0.042, 0.005, (side_x, -0.060, 0.810), mat=M["steel_industrial"], parent=root)
        cyl_axis(f"dryer_cup_{name_s}", 0.038, 0.100, (side_x, -0.060, 0.750), M["silicone"], root, axis="Z", verts=20, bev=0.002)
        # Shear / curling iron ring
        std.torus(f"shear_ring_{name_s}", 0.024, 0.004, (side_x, 0.060, 0.810), mat=M["steel_industrial"], parent=root)
        cyl_axis(f"shear_cup_{name_s}", 0.020, 0.120, (side_x, 0.060, 0.740), M["silicone"], root, axis="Z", verts=16, bev=0.002)

    # 5. Twin Footrests (Front and Rear)
    # Front footrest: Ø32 mm tube at Y = -0.280 m, Z = 0.160 m
    cyl_axis("footrest_tube_f", 0.016, 0.720, (0, -0.280, 0.160), M["steel_industrial"], root, axis="X", verts=24, bev=0.002)
    # Knurled non-slip center sleeve
    cyl_axis("footrest_knurl_f", 0.018, 0.440, (0, -0.280, 0.160), M["steel_black"], root, axis="X", verts=24, bev=0.001)
    # Standoff brackets to base frame
    for bx in (-0.320, 0.320):
        std.rbox(f"footrest_arm_f_{bx}", (0.015, 0.140, 0.035), (bx, -0.210, 0.160), mat=M["steel_industrial"], parent=root, bev=0.002)

    # Rear footrest: Ø32 mm tube at Y = +0.280 m, Z = 0.160 m
    cyl_axis("footrest_tube_b", 0.016, 0.720, (0, 0.280, 0.160), M["steel_industrial"], root, axis="X", verts=24, bev=0.002)
    cyl_axis("footrest_knurl_b", 0.018, 0.440, (0, 0.280, 0.160), M["steel_black"], root, axis="X", verts=24, bev=0.001)
    for bx in (-0.320, 0.320):
        std.rbox(f"footrest_arm_b_{bx}", (0.015, 0.140, 0.035), (bx, 0.210, 0.160), mat=M["steel_industrial"], parent=root, bev=0.002)

    # Electrical junction box & conduit sleeve
    std.rbox("jbox_industrial", (0.090, 0.060, 0.120), (w_frame/2 - 0.055, 0, 0.240), mat=M["steel_industrial"], parent=root, bev=0.002)
    cyl_axis("conduit_pipe", 0.010, 0.480, (w_frame/2 - 0.055, 0, 0.500), M["stainless"], root, axis="Z", verts=12)

    return root

# ---------------------------------------------------------------- Variant 3: Modern Luxury
def build_modern_luxury(x_off, M):
    root = std.root("styling_station__modern_luxury", loc=(x_off, 0, 0))

    # 1. Full-Length Rectangular Bronze Mirror
    # 860 mm wide x 1920 mm tall (Z = 0.030 to 1.950 m), front at Y = -0.025 m
    w_mir = 0.860
    h_mir = 1.920
    z_mir = 0.030 + h_mir / 2.0

    # Backing chassis
    std.rbox("chassis_back", (w_mir, 0.020, h_mir), (0, -0.010, z_mir), mat=M["steel_black"], parent=root, bev=0.002)

    # Brushed champagne bronze outer frame bezel
    std.rbox("bronze_frame_outer", (w_mir, 0.030, h_mir), (0, -0.025, z_mir), mat=M["bronze"], parent=root, bev=0.003)

    # Bronze tinted mirror surface inset
    std.rbox("mirror_bronze_glass", (w_mir - 0.040, 0.004, h_mir - 0.040), (0, -0.039, z_mir), mat=M["mirror_bronze"], parent=root, bev=0.001)

    # Warm Halo Perimeter Rim Lighting
    # Continuous diffused warm 2700K LED channel wrapping the perimeter
    # We construct top, bottom, left, right edge light strips
    t_strip = 0.010
    w_strip = 0.012
    # Left & right strips
    std.rbox("led_rim_left",  (w_strip, 0.006, h_mir - 0.050), (-w_mir/2 + 0.022, -0.040, z_mir), mat=M["led_halo"], parent=root)
    std.rbox("led_rim_right", (w_strip, 0.006, h_mir - 0.050), ( w_mir/2 - 0.022, -0.040, z_mir), mat=M["led_halo"], parent=root)
    # Top & bottom strips
    std.rbox("led_rim_top",    (w_mir - 0.060, 0.006, w_strip), (0, -0.040, 0.030 + h_mir - 0.025), mat=M["led_halo"], parent=root)
    std.rbox("led_rim_bottom", (w_mir - 0.060, 0.006, w_strip), (0, -0.040, 0.030 + 0.025), mat=M["led_halo"], parent=root)

    # 2. Cantilevered Calacatta Marble Counter Console
    # 880 mm wide x 330 mm deep x 30 mm thick, Z from 0.780 to 0.810 m (Y from -0.330 to 0.000)
    y_marble = -0.165
    z_marble = 0.795
    std.rbox("calacatta_marble_shelf", (0.880, 0.330, 0.030), (0, y_marble, z_marble), mat=M["calacatta_marble"], parent=root, bev=0.004)

    # Under-marble bronze support apron trim
    std.rbox("marble_apron_bronze", (0.860, 0.310, 0.012), (0, y_marble, z_marble - 0.021), mat=M["bronze"], parent=root, bev=0.002)

    # 3. Architectural Fluted Timber Pedestal Base
    # Sits below marble shelf from Z = 0.040 to 0.760 m
    # Pedestal body: 0.600 m wide x 0.220 m deep
    w_ped = 0.600
    d_ped = 0.220
    h_ped = 0.720
    z_ped_ctr = 0.040 + h_ped / 2.0
    y_ped_ctr = -0.120

    # Pedestal core box
    std.rbox("pedestal_core", (w_ped - 0.040, d_ped - 0.020, h_ped), (0, y_ped_ctr, z_ped_ctr), mat=M["fluted_oak"], parent=root, bev=0.002)

    # Vertical Fluted / Tambour Ribs (Half-round timber slats)
    # Slats arrayed along the front face (Y = y_ped_ctr - d_ped/2) and curved corners
    n_slats = 24
    dx_slat = (w_ped - 0.040) / (n_slats - 1)
    r_slat = 0.010
    y_front_slats = y_ped_ctr - d_ped/2.0 + r_slat

    for i in range(n_slats):
        sx = -w_ped/2.0 + 0.020 + i * dx_slat
        cyl_axis(f"flute_front_{i}", r_slat, h_ped, (sx, y_front_slats, z_ped_ctr), M["fluted_oak"], root, axis="Z", verts=16, bev=0.001)

    # Side return fluting
    for i_side, sy in enumerate((-0.070, -0.120, -0.170)):
        cyl_axis(f"flute_left_{i_side}",  r_slat, h_ped, (-w_ped/2.0 + 0.020, sy, z_ped_ctr), M["fluted_oak"], root, axis="Z", verts=16, bev=0.001)
        cyl_axis(f"flute_right_{i_side}", r_slat, h_ped, ( w_ped/2.0 - 0.020, sy, z_ped_ctr), M["fluted_oak"], root, axis="Z", verts=16, bev=0.001)

    # Brushed Brass Plinth Base (Z = 0.000 to 0.040 m)
    std.rbox("plinth_brass", (w_ped + 0.020, d_ped + 0.020, 0.040), (0, y_ped_ctr, 0.020), mat=M["brass"], parent=root, bev=0.003)

    # 4. Flush-Recessed Luxury Hardware
    # Champagne bronze hairdryer holster ring flush with marble top
    hx_lux, hy_lux, hz_lux = 0.320, -0.165, z_marble + 0.015
    std.torus("holster_bronze_ring", 0.042, 0.004, (hx_lux, hy_lux, hz_lux), mat=M["bronze"], parent=root)
    cyl_axis("holster_liner", 0.038, 0.110, (hx_lux, hy_lux, hz_lux - 0.060), M["silicone"], root, axis="Z", verts=24, bev=0.002)

    # Recessed dual brass switch/power outlet
    std.rbox("luxury_socket_plate", (0.004, 0.070, 0.035), (0.441, -0.165, z_marble - 0.025), mat=M["brass"], parent=root, bev=0.001)
    cyl_axis("lux_socket_1", 0.006, 0.002, (0.443, -0.180, z_marble - 0.025), M["plastic_black"], root, axis="X", verts=12)
    cyl_axis("lux_socket_2", 0.006, 0.002, (0.443, -0.150, z_marble - 0.025), M["plastic_black"], root, axis="X", verts=12)

    # 5. Floating Architectural Bronze Footrest
    # Refined rounded profile at Z = 0.180 m, projecting to Y = -0.220 m
    cyl_axis("footrest_bronze_bar", 0.015, 0.680, (0, -0.220, 0.180), M["bronze"], root, axis="X", verts=24, bev=0.002)
    # Standoff brackets anchored to pedestal
    for bx in (-0.220, 0.220):
        std.rbox(f"footrest_standoff_lux_{bx}", (0.020, 0.100, 0.025), (bx, -0.165, 0.180), mat=M["bronze"], parent=root, bev=0.002)

    # Power supply departure port
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0, -0.020, 0.050)
    p_pwr.rotation_euler = (0, 0, 0)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building styling_station (3 variants)...")
    r_mini = build_minimalist(0.0, M)
    r_indu = build_industrial(1.4, M)
    r_lux  = build_modern_luxury(2.8, M)
    roots = [r_mini, r_indu, r_lux]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total styling_station tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("styling_station", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=0.88)
    elapsed = time.time() - t0
    print(f"FINISHED styling_station: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
