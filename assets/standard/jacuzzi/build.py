"""AVITOR Standard Kit: jacuzzi (Tier 4 Salon / Spa / Gym pack, asset #43).
Commercial spa hydrotherapy whirlpool hot tub & thermal plunge.

Variants:
  - sunken_timber: In-ground sunken square acrylic whirlpool tub with perimeter nautical oiled teak wood decking,
                   24 multi-directional chrome hydrotherapy jets, 4 EVA foam headrest pillows, wide waterfall weir,
                   and illuminated underwater chromotherapy LEDs.
  - freestanding_slate: Freestanding cabinet hot tub wrapped in dark grey composite slate panelling, pearl white
                        acrylic ergonomic multi-level seating with lounger, 32 chrome jets, and rear folded-back
                        marine-grade insulated thermal cover with aluminum lifter arms.
  - round_plunge: Ø1800 x 1000 mm circular Japanese-style cedar soaking tub and thermal cold plunge with 3 brushed
                  stainless steel tension banding hoops, interior perimeter submerged bench, and external cedar 2-step ladder.

Real dimensions:
  - sunken_timber: 2100 x 2100 x 450 mm (deck surround) / 920 mm total depth.
  - freestanding_slate: 2120 x 2120 x 920 mm (cabinet envelope).
  - round_plunge: Ø1800 x 1000 mm (plus 560 mm front 2-step ladder).
  - Jacuzzi J-400 / Sundance Spas / Hot Spring Highlife / Japanese Cedar Ofuro standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (lounger / primary seats and access steps face -Y).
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
    # Shell & Surfaces
    m_acrylic_white = std._principled("acrylic_white_gloss", S("#F6F7F9"), rough=0.05, coat=1.0)
    m_acrylic_pearl = std._principled("acrylic_pearl_spa", S("#EDEFF2"), rough=0.06, coat=1.0, noise=0.02)
    m_water_cyan = std._principled("water_whirlpool_cyan", S("#2D9CB8"), rough=0.02, trans=0.88, ior=1.333)
    m_water_plunge = std._principled("water_plunge_crystal", S("#4288A2"), rough=0.02, trans=0.90, ior=1.333)

    # Woods & Cladding
    m_teak_deck = std._principled("teak_deck_marine", S("#7C4A26"), rough=0.45, noise=0.08)
    m_cedar_plunge = std._principled("cedar_wood_plunge", S("#925536"), rough=0.50, noise=0.07)
    m_slate_cabinet = std._principled("slate_composite_cabinet", S("#2A2C2F"), rough=0.55, noise=0.05)
    m_cover_vinyl = std._principled("vinyl_cover_charcoal", S("#222426"), rough=0.65, noise=0.04)

    # Foams & Plastics
    m_pillow_grey = std._principled("pillow_eva_grey", S("#323438"), rough=0.50)
    m_chassis_dark = std._principled("chassis_dark_pan", S("#161718"), rough=0.60)
    m_keypad_glass = std._principled("keypad_glass_screen", S("#090A0B"), rough=0.04, coat=1.0)

    # Lighting & Jets
    m_led_chroma = std._principled("led_chromotherapy_cyan", (0.15, 0.85, 1.0), rough=0.2, emis=(0.10, 0.85, 1.0), emis_s=12.0)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_aluminum = std._principled("aluminum_anodized", S("#B4B7BA"), rough=0.25, metal=0.9)

    return dict(
        acrylic_white=m_acrylic_white,
        acrylic_pearl=m_acrylic_pearl,
        water_cyan=m_water_cyan,
        water_plunge=m_water_plunge,
        teak_deck=m_teak_deck,
        cedar_plunge=m_cedar_plunge,
        slate_cabinet=m_slate_cabinet,
        cover_vinyl=m_cover_vinyl,
        pillow_grey=m_pillow_grey,
        chassis_dark=m_chassis_dark,
        keypad_glass=m_keypad_glass,
        led_chroma=m_led_chroma,
        chrome=m_chrome,
        stainless=m_stainless,
        aluminum=m_aluminum,
    )

# ---------------------------------------------------------------- Variant 1: Sunken Timber
def build_sunken_timber(x_off, M):
    root = std.root("jacuzzi__sunken_timber", loc=(x_off, 0, 0))

    # 1. Raised Nautical Teak Platform Decking Surround (2100 x 2100 x 420 mm, Z = 0.0 to 0.420 m)
    # Surrounding timber plinth apron
    std.rbox("teak_deck_platform", (2.100, 2.100, 0.420), (0, 0, 0.210), mat=M["teak_deck"], parent=root, bev=0.008, seg=3)

    # Individual teak decking plank lines along Y (planks 120 mm wide)
    for pi in range(16):
        px = -0.975 + pi * 0.130
        std.rbox(f"deck_plank_groove_{pi}", (0.004, 2.096, 0.003), (px, 0, 0.420), mat=M["chassis_dark"], parent=root)

    # 2. Recessed Acrylic Whirlpool Tub Body (Inner 1680 x 1680 x 400 mm, Z = 0.020 to 0.420 m)
    # Acrylic top rim flange (1740 x 1740 x 16 mm at Z = 0.428 m)
    std.rbox("acrylic_top_flange", (1.740, 1.740, 0.016), (0, 0, 0.428), mat=M["acrylic_white"], parent=root, bev=0.014, seg=3)

    # Tub inner basin shell walls and floor (1660 x 1660 x 380 mm)
    std.rbox("tub_inner_shell", (1.660, 1.660, 0.380), (0, 0, 0.230), mat=M["acrylic_white"], parent=root, bev=0.035, seg=3)

    # Submerged Seating Ledge (width 260 mm at Z = 0.180 m around interior perimeter)
    for sx, dir_x in ((-0.650, "L"), (0.650, "R")):
        std.rbox(f"submerged_seat_side_{dir_x}", (0.280, 1.400, 0.160), (sx, 0, 0.120), mat=M["acrylic_white"], parent=root, bev=0.015, seg=2)
    for sy, dir_y in ((-0.650, "F"), (0.650, "B")):
        std.rbox(f"submerged_seat_cross_{dir_y}", (1.400, 0.280, 0.160), (0, sy, 0.120), mat=M["acrylic_white"], parent=root, bev=0.015, seg=2)

    # 3. Refractive Whirlpool Water Volume (1620 x 1620 x 340 mm, surface at Z = 0.385 m)
    std.rbox("whirlpool_water_mass", (1.620, 1.620, 0.340), (0, 0, 0.210), mat=M["water_cyan"], parent=root, bev=0.005)

    # 4. 24 Chrome Hydrotherapy Massage Jets (Clusters on tub walls)
    # 6 Jets on each of the 4 interior wall faces
    for side_name, ang in (("North", 0), ("East", math.pi/2), ("South", math.pi), ("West", -math.pi/2)):
        cos_a = math.cos(ang)
        sin_a = math.sin(ang)
        for jx in (-0.450, -0.200, 0.200, 0.450):
            for jz in (0.240, 0.310):
                # Rotate local offset to wall face
                wx = jx * cos_a - 0.790 * sin_a
                wy = jx * sin_a + 0.790 * cos_a
                cyl_axis(f"jet_{side_name}_{jx}_{jz}", 0.022, 0.012, (wx, wy, jz), M["chrome"], root,
                         rot=(math.pi/2, 0, -ang), verts=16, bev=0.002)

    # 5. Illuminated Underwater Chromotherapy LEDs (4 corner fixtures at Z = 0.150 m)
    for lx in (-0.600, 0.600):
        for ly in (-0.600, 0.600):
            cyl_axis(f"chroma_led_{lx}_{ly}", 0.035, 0.010, (lx, ly, 0.150), M["led_chroma"], root, axis="Z", verts=20)

    # 6. Ergonomic Corner Headrest EVA Cushions (4 soft pillows at Z = 0.435 m)
    for px in (-0.600, 0.600):
        for py in (-0.600, 0.600):
            std.rbox(f"corner_pillow_{px}_{py}", (0.280, 0.160, 0.055), (px, py, 0.450), mat=M["pillow_grey"], parent=root, bev=0.020, seg=3)

    # 7. Waterfall Weir Cascade Spout & Digital Touch Keypad on Rear Rim (+Y = 0.920 m)
    # Chrome waterfall cascade weir (220 x 80 x 25 mm)
    std.rbox("waterfall_weir_spout", (0.220, 0.080, 0.025), (0, 0.880, 0.435), mat=M["chrome"], parent=root, bev=0.003)
    # Digital touchscreen glass keypad console (160 x 80 mm)
    std.rbox("touchscreen_keypad_panel", (0.160, 0.080, 0.008), (0.450, 0.880, 0.428), mat=M["keypad_glass"], parent=root, bev=0.002)

    # Bottom main drain & suction grates (Z = 0.045 m)
    for dx in (-0.120, 0.120):
        cyl_axis(f"bottom_drain_suction_{dx}", 0.045, 0.010, (dx, 0, 0.045), M["chrome"], root, axis="Z", verts=20, bev=0.002)

    # Ports
    p_sup = bpy.data.objects.new("PORT_water_supply_1", None)
    p_sup.empty_display_type = "PLAIN_AXES"
    p_sup.location = (0.000, 0.950, 0.100)
    std._link(p_sup, root)

    p_drn = bpy.data.objects.new("PORT_drain_1", None)
    p_drn.empty_display_type = "PLAIN_AXES"
    p_drn.location = (0.000, 0.000, 0.000)
    std._link(p_drn, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.950, 0.950, 0.050)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: Freestanding Slate
def build_freestanding_slate(x_off, M):
    root = std.root("jacuzzi__freestanding_slate", loc=(x_off, 0, 0))

    # 1. Base Pan Chassis (2080 x 2080 x 50 mm, Z = 0.000 to 0.050 m)
    std.rbox("cabinet_base_pan", (2.080, 2.080, 0.050), (0, 0, 0.025), mat=M["chassis_dark"], parent=root, bev=0.020, seg=2)

    # 2. Exterior Cabinet in Architectural Slate Composite Cladding (2100 x 2100 x 860 mm, Z = 0.050 to 0.910 m)
    std.rbox("slate_composite_cabinet_body", (2.100, 2.100, 0.860), (0, 0, 0.480), mat=M["slate_cabinet"], parent=root, bev=0.060, seg=4)

    # Horizontal slate cladding groove reveal bands
    for gz in (0.240, 0.480, 0.720):
        std.rbox(f"slate_reveal_groove_{gz}", (2.108, 2.108, 0.010), (0, 0, gz), mat=M["chassis_dark"], parent=root, bev=0.002)

    # 3. Molded Pearl White Acrylic Spa Shell (2120 x 2120 x 920 mm, top rim at Z = 0.920 m)
    std.rbox("pearl_acrylic_top_rim", (2.120, 2.120, 0.035), (0, 0, 0.902), mat=M["acrylic_pearl"], parent=root, bev=0.040, seg=4)

    # Multi-level inner tub basin shell (1780 x 1780 x 800 mm, Z = 0.120 to 0.920 m)
    std.rbox("pearl_acrylic_inner_shell", (1.780, 1.780, 0.780), (0, 0, 0.510), mat=M["acrylic_pearl"], parent=root, bev=0.050, seg=4)

    # Ergonomic Reclining Full-Body Lounger Seat (on -X side from Y = -0.700 to +0.700 m)
    # Contoured reclining lounger platform at Z = 0.420 m
    std.rbox("lounger_seat_cushion", (0.520, 1.400, 0.280), (-0.560, 0.000, 0.380), mat=M["acrylic_pearl"], parent=root, bev=0.035, seg=3)
    # Raised calf contour roll
    cyl_axis("lounger_calf_roll", 0.040, 0.480, (-0.560, -0.150, 0.540), M["acrylic_pearl"], root, axis="X", verts=20, bev=0.005)

    # 3 Deep Bucket Seats at other quadrants (X = +0.550 m, Y = -0.550, 0.0, +0.550 m)
    for bi, by in enumerate((-0.550, 0.0, 0.550)):
        std.rbox(f"bucket_seat_{bi}", (0.500, 0.460, 0.360), (0.550, by, 0.320), mat=M["acrylic_pearl"], parent=root, bev=0.025, seg=2)

    # Water Mass in Pearl Tub (surface at Z = 0.860 m)
    std.rbox("freestanding_water_mass", (1.720, 1.720, 0.680), (0, 0, 0.500), mat=M["water_cyan"], parent=root, bev=0.010)

    # 4. Array of 32 Chrome Hydrotherapy Massage Jets
    # Lounger spinal & leg jets (8 jets on lounger bed)
    for li, ly in enumerate((-0.500, -0.300, 0.000, 0.200, 0.350, 0.500)):
        for lx in (-0.600, -0.520):
            cyl_axis(f"lounger_jet_{lx}_{ly}", 0.020, 0.010, (lx, ly, 0.530), M["chrome"], root, axis="Z", verts=16, bev=0.002)

    # Wall jets around bucket seats (16 jets along walls at Z = 0.580 and 0.720 m)
    for side_x in (0.840,):
        for jy in (-0.600, -0.300, 0.0, 0.300, 0.600):
            for jz in (0.580, 0.720):
                cyl_axis(f"bucket_jet_{jy}_{jz}", 0.020, 0.010, (side_x, jy, jz), M["chrome"], root, axis="X", verts=16, bev=0.002)

    # 5. 4 Integrated Contoured Headrest Cushions (EVA Foam at Z = 0.930 m)
    for hi, (hx, hy) in enumerate(((-0.560, 0.760), (0.550, 0.760), (0.550, -0.760), (0.000, -0.820))):
        std.rbox(f"headrest_pillow_{hi}", (0.280, 0.150, 0.065), (hx, hy, 0.940), mat=M["pillow_grey"], parent=root, bev=0.018, seg=3)

    # 6. Marine-Grade Vinyl Thermal Spa Cover Folded Back (on +Y rear rim)
    # Folded cover halves resting along rear rim (+Y = 0.850 to 1.150 m, Z = 0.920 to 1.140 m)
    std.rbox("thermal_cover_bottom_fold", (2.140, 0.520, 0.100), (0, 1.050, 0.970), mat=M["cover_vinyl"], parent=root, bev=0.020, seg=3)
    std.rbox("thermal_cover_top_fold", (2.140, 0.500, 0.095), (0, 1.050, 1.070), mat=M["cover_vinyl"], parent=root, bev=0.020, seg=3)

    # Aluminum Cover Lifter Pivot Bar Arms on left & right sides
    for ax in (-1.080, 1.080):
        cyl_axis(f"cover_lifter_pivot_{ax}", 0.014, 0.500, (ax, 0.850, 0.700), M["aluminum"], root, axis="Z", verts=16)
        cyl_axis(f"cover_lifter_arm_{ax}", 0.014, 0.350, (ax, 0.980, 0.950), M["aluminum"], root, rot=(math.radians(45), 0, 0), verts=16)

    # 7. Digital Balboa / Jacuzzi Touchscreen Control Panel at front rim (-Y = -0.980 m)
    std.rbox("balboa_touch_keypad", (0.180, 0.090, 0.010), (0.350, -0.980, 0.925), mat=M["keypad_glass"], parent=root, bev=0.002)

    # Ports
    p_sup = bpy.data.objects.new("PORT_water_supply_1", None)
    p_sup.empty_display_type = "PLAIN_AXES"
    p_sup.location = (0.000, 1.000, 0.100)
    std._link(p_sup, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (1.000, 0.000, 0.080)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 3: Round Plunge
def build_round_plunge(x_off, M):
    root = std.root("jacuzzi__round_plunge", loc=(x_off, 0, 0))

    # 1. Circular Western Red Cedar Barrel Soaking Tub (Ø1800 x 1000 mm high, Z = 0.0 to 1.000 m)
    # Solid bottom cedar floor plate (Ø1720 x 50 mm at Z = 0.050 to 0.100 m)
    cyl_axis("cedar_tub_floor_plate", 0.860, 0.050, (0, 0, 0.075), M["cedar_plunge"], root, axis="Z", verts=36, bev=0.004)

    # Outer cylindrical staves barrel wall (Ø1800 mm outer, height 1000 mm)
    cyl_axis("cedar_barrel_outer_wall", 0.900, 0.960, (0, 0, 0.520), M["cedar_plunge"], root, axis="Z", verts=48, bev=0.015, cap=False)

    # Comfort-beveled top rim rail (Ø1820 mm outer, Ø1700 mm inner, thickness 40 mm at Z = 1.000 m)
    std.torus("cedar_comfort_rim_rail", 0.880, 0.024, (0, 0, 1.000), mat=M["cedar_plunge"], parent=root, major=48, minor=12)

    # 2. 3 Heavy Brushed Stainless Steel Tension Banding Hoops (Width 36 mm, thickness 5 mm)
    # Located at Z = 0.180, 0.520, 0.860 m
    for hi, hz in enumerate((0.180, 0.520, 0.860)):
        std.torus(f"stainless_tension_band_{hi}", 0.904, 0.006, (0, 0, hz), mat=M["stainless"], parent=root, major=48, minor=8)
        # Heavy mechanical tension bolt clamp lug box at front-left
        std.rbox(f"tension_clamp_lug_{hi}", (0.040, 0.050, 0.055), (-0.640, -0.640, hz), mat=M["stainless"], parent=root,
                 rot=(0, 0, math.radians(45)), bev=0.002)
        # Clamp hex bolts
        cyl_axis(f"tension_bolt1_{hi}", 0.006, 0.060, (-0.655, -0.625, hz), M["chrome"], root, axis="X", verts=12)
        cyl_axis(f"tension_bolt2_{hi}", 0.006, 0.060, (-0.625, -0.655, hz), M["chrome"], root, axis="X", verts=12)

    # 3. Interior Submerged Perimeter Bench Seating (Z = 0.380 m, width 220 mm)
    # Ring of cedar bench seating inside tub
    std.torus("submerged_cedar_bench_ring", 0.740, 0.090, (0, 0, 0.380), mat=M["cedar_plunge"], parent=root, major=36, minor=12)
    # Vertical bench support posts
    for bi in range(6):
        bang = bi * (2.0 * math.pi / 6.0)
        bx = 0.740 * math.cos(bang)
        by = 0.740 * math.sin(bang)
        cyl_axis(f"bench_leg_post_{bi}", 0.025, 0.280, (bx, by, 0.240), M["cedar_plunge"], root, axis="Z", verts=16, bev=0.002)

    # 4. Crystal Clear Deep Plunge Water Mass (Ø1720 mm, surface at Z = 0.900 m)
    cyl_axis("cold_plunge_water_mass", 0.855, 0.800, (0, 0, 0.500), M["water_plunge"], root, axis="Z", verts=36, bev=0.004)

    # Stainless interior water overflow suction grate (at Z = 0.880 m on inner wall)
    std.rbox("overflow_grate_box", (0.080, 0.016, 0.120), (0, 0.840, 0.880), mat=M["stainless"], parent=root, bev=0.002)

    # 5. External 2-Step Western Red Cedar Access Ladder (Mounted at front -Y)
    # Step unit envelope: 700 mm wide x 540 mm deep x 540 mm high (Y = -0.900 to -1.440 m)
    # Side stringers (2 timber side carriages)
    for sx in (-0.320, 0.320):
        std.rbox(f"ladder_stringer_{sx}", (0.040, 0.520, 0.520), (sx, -1.160, 0.260), mat=M["cedar_plunge"], parent=root, bev=0.005)

    # Step 1 Tread Board (700 x 260 x 36 mm at Z = 0.270 m, Y = -1.300 m)
    std.rbox("ladder_step_1_tread", (0.700, 0.260, 0.036), (0, -1.300, 0.270), mat=M["cedar_plunge"], parent=root, bev=0.004)
    # Step 2 Top Tread Board (700 x 260 x 36 mm at Z = 0.540 m, Y = -1.040 m)
    std.rbox("ladder_step_2_tread", (0.700, 0.260, 0.036), (0, -1.040, 0.540), mat=M["cedar_plunge"], parent=root, bev=0.004)

    # Drainage & Supply Ports
    p_drn = bpy.data.objects.new("PORT_drain_1", None)
    p_drn.empty_display_type = "PLAIN_AXES"
    p_drn.location = (0.000, 0.000, 0.000)
    std._link(p_drn, root)

    p_sup = bpy.data.objects.new("PORT_water_supply_1", None)
    p_sup.empty_display_type = "PLAIN_AXES"
    p_sup.location = (0.000, 0.900, 0.150)
    std._link(p_sup, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building jacuzzi (3 variants)...")
    r_sunken = build_sunken_timber(0.0, M)
    r_slate  = build_freestanding_slate(2.7, M)
    r_plunge = build_round_plunge(5.4, M)
    roots = [r_sunken, r_slate, r_plunge]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total jacuzzi tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("jacuzzi", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.60)
    elapsed = time.time() - t0
    print(f"FINISHED jacuzzi: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
