"""AVITOR Standard Kit: pedicure_chair (Tier 4 Salon / Spa / Gym pack, asset #35).
Professional pedicure spa chair with integrated foot soaking basin and client armchair.

Variants:
  - luxury_whirlpool: Pipeless magnetic whirlpool foot basin with LED chromotherapy, pull-out spray hose,
                      multi-function leather massage recliner with swivel manicure trays, remote pocket.
  - minimalist_plinth: Raised terrazzo plinth base, deep freestanding hammered copper soaking bowl with
                       floor-mounted brass gooseneck mixer tap, natural oatmeal linen upholstered lounge chair.
  - modern_bench: Scandinavian light ash timber frame base with twin recessed porcelain foot basins,
                  matte black architectural fixtures, plush warm grey bouclé cushions, slatted backrest.

Real dimensions:
  - Overall envelope: ~1350 x 750 x 1400 mm (L x W x H).
  - Continuum Pedicure / Living Earth Crafts / Whale Spa commercial standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (client sits facing -Y with feet in front basin).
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
    m_acrylic_white = std._principled("acrylic_white_gloss", S("#F5F5F2"), rough=0.08, coat=1.0, noise=0.02)
    m_terrazzo = std._principled("terrazzo_honed_white", S("#E2DFD8"), rough=0.28, noise=0.12, bump=0.04)
    m_copper = std._principled("copper_hammered", S("#C87245"), rough=0.28, metal=1.0, noise=0.16, bump=0.08)
    m_brass = std._principled("brass_brushed_spa", S("#C6A25D"), rough=0.25, metal=1.0, noise=0.06)
    m_leather_cognac = std._principled("leather_massage_cognac", S("#8A4E2A"), rough=0.38, noise=0.06, bump=0.04)
    m_linen_oatmeal = std._principled("linen_oatmeal_spa", S("#D6CEC2"), rough=0.75, noise=0.08, bump=0.05)
    m_ash_timber = std._principled("ash_timber_scandi", S("#B89872"), rough=0.45, noise=0.08, bump=0.04)
    m_boucle_grey = std._principled("boucle_warm_grey", S("#ABA7A4"), rough=0.80, noise=0.10, bump=0.06)
    m_led_chroma = std._principled("led_chroma_aquatic", (0.1, 0.75, 1.0), rough=0.3, emis=(0.1, 0.75, 1.0), emis_s=10.0)
    m_steel_black = std._principled("steel_black_matte", S("#1B1C1E"), rough=0.45, noise=0.05)
    m_porcelain_white = std._principled("porcelain_white_matte", S("#EDEDEA"), rough=0.20, coat=0.4)
    m_rubber_black = std._principled("rubber_pedal_black", S("#141415"), rough=0.80)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_plastic_dark = std.M("black_plastic")

    return dict(
        acrylic_white=m_acrylic_white,
        terrazzo=m_terrazzo,
        copper=m_copper,
        brass=m_brass,
        leather_cognac=m_leather_cognac,
        linen_oatmeal=m_linen_oatmeal,
        ash_timber=m_ash_timber,
        boucle_grey=m_boucle_grey,
        led_chroma=m_led_chroma,
        steel_black=m_steel_black,
        porcelain_white=m_porcelain_white,
        rubber_black=m_rubber_black,
        chrome=m_chrome,
        stainless=m_stainless,
        plastic_dark=m_plastic_dark,
    )

# ---------------------------------------------------------------- Variant 1: Luxury Whirlpool
def build_luxury_whirlpool(x_off, M):
    root = std.root("pedicure_chair__luxury_whirlpool", loc=(x_off, 0, 0))

    # 1. Main Acrylic Tub Base Chassis
    # Overall base: 1.340 m long x 0.720 m wide x 0.420 m high
    # Front foot basin zone (Y = -0.660 to -0.060 m), Rear chair zone (Y = -0.060 to +0.660 m)
    std.rbox("tub_base_chassis", (0.720, 1.320, 0.400), (0, 0.000, 0.200), mat=M["acrylic_white"], parent=root, bev=0.015)

    # Base toe-kick recess at floor level (Z = 0.000 to 0.050 m)
    std.rbox("toe_kick_recess", (0.690, 1.280, 0.050), (0, 0.000, 0.025), mat=M["steel_black"], parent=root, bev=0.003)

    # 2. Pipeless Foot Basin (Front Half, Y = -0.380 m, Z = 0.400 m rim)
    # Sunken foot basin cavity (500 x 420 x 240 mm deep)
    # Basin rim trim
    std.torus("basin_rim_curve", 0.220, 0.018, (0, -0.360, 0.400), mat=M["acrylic_white"], parent=root, major=36, minor=12)
    # Basin interior cavity floor
    cyl_axis("basin_cavity_floor", 0.220, 0.020, (0, -0.360, 0.180), M["acrylic_white"], root, axis="Z", verts=32, bev=0.002)

    # Submerged LED Chromotherapy Multi-color Mood Light
    cyl_axis("chromotherapy_submerged_led", 0.035, 0.006, (0, -0.360, 0.192), M["led_chroma"], root, axis="Z", verts=20)

    # Pipeless Magnetic Whirlpool Jet Impellers (Left and Right interior walls)
    for jx, j_rot in ((-0.200, math.radians(90)), (0.200, math.radians(-90))):
        cyl_axis(f"whirlpool_jet_{jx}", 0.028, 0.015, (jx, -0.360, 0.260), M["chrome"], root, axis="X", verts=20, bev=0.002)
        cyl_axis(f"jet_impeller_center_{jx}", 0.012, 0.018, (jx, -0.360, 0.260), M["stainless"], root, axis="X", verts=12)

    # Drain strainer and pop-up plug
    cyl_axis("basin_drain_flange", 0.040, 0.005, (0, -0.250, 0.192), M["chrome"], root, axis="Z", verts=24, bev=0.001)
    cyl_axis("basin_drain_stopper", 0.020, 0.008, (0, -0.250, 0.196), M["stainless"], root, axis="Z", verts=16)

    # 3. Adjustable Center Footrest
    # Rises between client's feet: Chrome column + padded rubber/vinyl footpad
    cyl_axis("footrest_chrome_stem", 0.016, 0.160, (0, -0.520, 0.380), M["chrome"], root, axis="Z", verts=20, bev=0.002)
    std.rbox("footrest_cushion_pad", (0.260, 0.120, 0.040), (0, -0.520, 0.460), mat=M["rubber_black"], parent=root, bev=0.006)

    # 4. Chrome Plumbing Fixtures (Front rim deck at Y = -0.620 m)
    # Pull-out spray nozzle and mixer tap
    cyl_axis("pedi_faucet_body", 0.020, 0.080, (0.220, -0.580, 0.440), M["chrome"], root, axis="Z", verts=20, bev=0.002)
    std.rbox("pedi_faucet_lever", (0.016, 0.060, 0.008), (0.220, -0.590, 0.480), mat=M["chrome"], parent=root, bev=0.001)

    cyl_axis("pedi_spray_socket", 0.022, 0.010, (-0.220, -0.580, 0.405), M["chrome"], root, axis="Z", verts=20, bev=0.002)
    cyl_axis("pedi_spray_wand", 0.016, 0.070, (-0.220, -0.580, 0.435), M["chrome"], root, axis="Z", verts=20, bev=0.002)

    # Technician Touch Control Keypad (Right deck)
    std.rbox("tech_control_panel", (0.060, 0.110, 0.004), (0.280, -0.400, 0.402), mat=M["plastic_dark"], parent=root, bev=0.001)
    for k_i, k_y in enumerate((-0.430, -0.400, -0.370)):
        cyl_axis(f"tech_btn_{k_i}", 0.006, 0.002, (0.280, k_y, 0.405), M["stainless"], root, axis="Z", verts=12)

    # 5. Full-Body Shiatsu Massage Armchair (Rear half, Y = 0.000 to +0.650 m)
    # Seat height at Z = 0.520 m
    y_seat_ctr = 0.220
    std.rbox("massage_seat_base", (0.580, 0.520, 0.140), (0, y_seat_ctr, 0.470), mat=M["leather_cognac"], parent=root, bev=0.012)

    # Ergonomic High Backrest (rises to Z = 1.380 m, inclined ~105 deg)
    rot_back = (math.radians(-14), 0, 0)
    std.rbox("massage_backrest", (0.540, 0.120, 0.720), (0, 0.450, 0.920), mat=M["leather_cognac"], parent=root, bev=0.014, rot=rot_back)

    # Contoured headrest cushion
    std.rbox("headrest_cushion", (0.320, 0.080, 0.180), (0, 0.530, 1.280), mat=M["leather_cognac"], parent=root, bev=0.008, rot=rot_back)

    # Multi-segment horizontal lumbar roll cushions
    for r_i, r_z in enumerate((0.680, 0.820, 0.960, 1.100)):
        r_y = 0.450 - (r_z - 0.920) * math.sin(math.radians(14)) - 0.060
        cyl_axis(f"massage_segment_{r_i}", 0.014, 0.480, (0, r_y, r_z), M["leather_cognac"], root, axis="X", verts=16, bev=0.002)

    # 6. Swivel Manicure Trays & Armrests
    # Left and right armrests with fold-out wooden manicure trays
    for side_x, name_s in ((-0.350, "left"), (0.350, "right")):
        # Fixed upholstered armrest bolster
        std.rbox(f"arm_bolster_{name_s}", (0.090, 0.460, 0.140), (side_x, y_seat_ctr, 0.620), mat=M["leather_cognac"], parent=root, bev=0.008)
        # Swivel manicure tray (300 x 140 x 18 mm)
        tray_x = side_x + 0.060 * (1 if side_x > 0 else -1)
        std.rbox(f"manicure_tray_{name_s}", (0.140, 0.300, 0.018), (tray_x, y_seat_ctr - 0.040, 0.700), mat=M["ash_timber"], parent=root, bev=0.002)
        # Built-in cup holder in tray
        cyl_axis(f"cup_holder_{name_s}", 0.035, 0.012, (tray_x, y_seat_ctr + 0.060, 0.702), M["stainless"], root, axis="Z", verts=20, bev=0.001)

    # Plumbing & Power Ports
    p_hw = bpy.data.objects.new("PORT_hw_supply_1", None)
    p_hw.empty_display_type = "PLAIN_AXES"
    p_hw.location = (0.120, 0.550, 0.150)
    std._link(p_hw, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0, 0.550, 0.080)
    p_drain.rotation_euler = (math.pi, 0, 0)
    std._link(p_drain, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (-0.120, 0.550, 0.100)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: Minimalist Plinth
def build_minimalist_plinth(x_off, M):
    root = std.root("pedicure_chair__minimalist_plinth", loc=(x_off, 0, 0))

    # 1. Raised Architectural Terrazzo Plinth Base Platform
    # 1.340 m long x 0.760 m wide x 0.220 m high
    std.rbox("terrazzo_plinth_platform", (0.760, 1.340, 0.220), (0, 0.000, 0.110), mat=M["terrazzo"], parent=root, bev=0.008)

    # 2. Deep Freestanding Hammered Copper Soaking Bowl
    # Diameter Ø480 mm x 220 mm high at Z = 0.220 to 0.440 m, centered at Y = -0.360 m
    y_bowl = -0.360
    z_bowl_base = 0.220
    # Hammered copper outer bowl
    cyl_axis("copper_soaking_bowl", 0.240, 0.210, (0, y_bowl, z_bowl_base + 0.105), M["copper"], root, axis="Z", verts=40, bev=0.004)
    # Rolled copper rim bead
    std.torus("copper_bowl_rim", 0.240, 0.012, (0, y_bowl, z_bowl_base + 0.210), mat=M["copper"], parent=root, major=40, minor=12)

    # Teak wood slatted foot bridge board resting across rear of bowl
    std.rbox("teak_foot_board", (0.380, 0.120, 0.020), (0, y_bowl + 0.120, z_bowl_base + 0.218), mat=M["ash_timber"], parent=root, bev=0.002)

    # Copper bowl drain flange
    cyl_axis("copper_drain_flange", 0.040, 0.006, (0, y_bowl, z_bowl_base + 0.010), M["brass"], root, axis="Z", verts=24, bev=0.001)

    # 3. Floor-Mounted Freestanding Brushed Brass Gooseneck Mixer Tap
    # Elegant tall gooseneck spout anchored into the terrazzo plinth at X = 0.280 m, Y = -0.360 m
    fx, fy = 0.280, -0.360
    cyl_axis("brass_mixer_standpipe", 0.018, 0.460, (fx, fy, 0.220 + 0.230), M["brass"], root, axis="Z", verts=24, bev=0.002)
    # Arched gooseneck spout curving over towards the bowl
    std.torus("brass_gooseneck_curve", 0.070, 0.014, (fx - 0.060, fy, 0.220 + 0.460), mat=M["brass"], parent=root, major=24, minor=12, rot=(0, math.radians(90), 0))
    # Vintage cross-handles
    std.rbox("brass_cross_handle_h", (0.050, 0.012, 0.012), (fx + 0.025, fy, 0.520), mat=M["brass"], parent=root, bev=0.001)
    std.rbox("brass_cross_handle_c", (0.050, 0.012, 0.012), (fx - 0.025, fy, 0.520), mat=M["brass"], parent=root, bev=0.001)

    # 4. Oatmeal Linen Upholstered Day-Spa Lounge Chair (Rear half, Y = 0.000 to +0.650 m)
    # Seat sits resting on the plinth platform at Z = 0.220 m
    y_chair = 0.240
    # Plump seat cushion (620 x 540 x 160 mm)
    std.rbox("linen_seat_cushion", (0.620, 0.540, 0.160), (0, y_chair, 0.220 + 0.080), mat=M["linen_oatmeal"], parent=root, bev=0.015)

    # Relaxed recline backrest (rises to Z = 1.080 m)
    rot_back = (math.radians(-16), 0, 0)
    std.rbox("linen_backrest", (0.580, 0.140, 0.680), (0, 0.480, 0.720), mat=M["linen_oatmeal"], parent=root, bev=0.015, rot=rot_back)

    # Loose lumbar roll pillow
    cyl_axis("lumbar_pillow", 0.075, 0.480, (0, 0.400, 0.450), M["linen_oatmeal"], root, axis="X", verts=24, bev=0.008)

    # Wide flat timber armrest ledges on both sides
    for side_x, name_s in ((-0.350, "left"), (0.350, "right")):
        std.rbox(f"timber_armrest_{name_s}", (0.090, 0.520, 0.028), (side_x, y_chair, 0.520), mat=M["ash_timber"], parent=root, bev=0.003)
        # Supporting timber uprights
        std.rbox(f"timber_post_f_{name_s}", (0.040, 0.040, 0.280), (side_x, y_chair - 0.220, 0.360), mat=M["ash_timber"], parent=root, bev=0.002)
        std.rbox(f"timber_post_r_{name_s}", (0.040, 0.040, 0.280), (side_x, y_chair + 0.220, 0.360), mat=M["ash_timber"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 3: Modern Bench
def build_modern_bench(x_off, M):
    root = std.root("pedicure_chair__modern_bench", loc=(x_off, 0, 0))

    # 1. Scandinavian Light Ash Timber Frame Platform
    # 1.350 m long x 0.780 m wide x 0.240 m high
    std.rbox("ash_bench_platform", (0.760, 1.340, 0.060), (0, 0.000, 0.210), mat=M["ash_timber"], parent=root, bev=0.004)

    # 6 cylindrical timber legs (Ø50 mm x 180 mm high)
    leg_coords = [
        (-0.330, -0.610), (0.330, -0.610),
        (-0.330,  0.000), (0.330,  0.000),
        (-0.330,  0.610), (0.330,  0.610),
    ]
    for li, (lx, ly) in enumerate(leg_coords):
        cyl_axis(f"bench_leg_{li}", 0.025, 0.180, (lx, ly, 0.090), M["ash_timber"], root, axis="Z", verts=20, bev=0.002)

    # 2. Twin Recessed Matte White Porcelain Foot Basins (Front half, Y = -0.380 m)
    # Left foot basin (X = -0.160) and Right foot basin (X = +0.160)
    for bx, name_b in ((-0.160, "left"), (0.160, "right")):
        # Porcelain basin tub (260 x 360 x 180 mm deep)
        std.rbox(f"porcelain_basin_{name_b}", (0.260, 0.360, 0.170), (bx, -0.380, 0.160), mat=M["porcelain_white"], parent=root, bev=0.008)
        # Matte black pop-up drain
        cyl_axis(f"drain_black_{name_b}", 0.035, 0.006, (bx, -0.380, 0.080), M["steel_black"], root, axis="Z", verts=20, bev=0.001)

    # Center divider bar with natural oak finish
    std.rbox("basin_divider_strip", (0.040, 0.400, 0.024), (0, -0.380, 0.252), mat=M["ash_timber"], parent=root, bev=0.002)

    # Matte black architectural gooseneck mixer tap (Between basins at rear)
    cyl_axis("black_faucet_body", 0.016, 0.280, (0, -0.180, 0.380), M["steel_black"], root, axis="Z", verts=20, bev=0.002)
    std.rbox("black_faucet_spout", (0.012, 0.120, 0.012), (0, -0.240, 0.510), mat=M["steel_black"], parent=root, bev=0.001)
    std.rbox("black_faucet_handle", (0.010, 0.060, 0.010), (0, -0.150, 0.480), mat=M["steel_black"], parent=root, bev=0.001)

    # 3. Scandinavian Seating: Warm Grey Bouclé Cushions & Slatted Backrest
    y_seat = 0.260
    # Generous seat cushion (620 x 540 x 140 mm) at Z = 0.310 m
    std.rbox("boucle_seat_cushion", (0.620, 0.540, 0.140), (0, y_seat, 0.310), mat=M["boucle_grey"], parent=root, bev=0.012)

    # Slatted Ash Timber Backrest Frame (rises to Z = 1.100 m)
    rot_back = (math.radians(-15), 0, 0)
    # 7 vertical timber slats across the backrest
    for si in range(7):
        sx = -0.270 + si * 0.090
        std.rbox(f"ash_back_slat_{si}", (0.035, 0.020, 0.650), (sx, 0.540, 0.720), mat=M["ash_timber"], parent=root, bev=0.002, rot=rot_back)

    # Bouclé backrest cushion resting against slats
    std.rbox("boucle_back_pad", (0.580, 0.090, 0.520), (0, 0.480, 0.680), mat=M["boucle_grey"], parent=root, bev=0.012, rot=rot_back)

    # Cylindrical neck bolster pillow
    cyl_axis("neck_bolster_scandi", 0.060, 0.480, (0, 0.550, 0.960), M["boucle_grey"], root, axis="X", verts=24, bev=0.006)

    # Side storage cubby for rolled salon towels
    std.rbox("towel_cubby_box", (0.080, 0.380, 0.140), (0.340, y_seat, 0.240), mat=M["ash_timber"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building pedicure_chair (3 variants)...")
    r_lux    = build_luxury_whirlpool(0.0, M)
    r_plinth = build_minimalist_plinth(1.4, M)
    r_bench  = build_modern_bench(2.8, M)
    roots = [r_lux, r_plinth, r_bench]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total pedicure_chair tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("pedicure_chair", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.88)
    elapsed = time.time() - t0
    print(f"FINISHED pedicure_chair: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
