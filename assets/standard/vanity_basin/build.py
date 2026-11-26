"""AVITOR Standard Kit: vanity_basin (Tier 4 Salon / Spa / Gym pack, asset #42).
Commercial salon & spa restroom vanity with basin, mirror, and fixtures.

Variants:
  - monolithic_travertine: Integrated carved travertine stone trough basin with concealed ramp drain, wall-mounted
                           brushed bronze infrared sensor faucet, lower bronze towel rail, and backlit arched LED mirror.
  - dual_wash_terrazzo: White terrazzo countertop with twin undermount matte black ceramic sinks, matte black tall
                        deck-mount gooseneck faucets, fluted walnut twin vanity drawers, and twin round LED mirrors.
  - industrial_concrete: Cast dark charcoal concrete trough sink on blackened steel square-tube frame with lower
                         slatted towel shelf, two wall-mounted industrial brass cross-handle faucets, rolled towels,
                         and black steel-framed mirror with brass cage wall sconces.

Real dimensions:
  - Counter envelope: ~1200 x 520-550 x 850 mm.
  - Total height with mirror/lighting: ~1850-1920 mm.
  - Commercial ADA restroom guidelines / Salvatori / Antonio Lupi / Boffi / Agape standards.

Origin: (0, 0, 0) at floor level against wall (wall is at Y = 0, vanity projects into -Y, front faces -Y).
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
    # Variant 1: Monolithic Travertine
    m_travertine = std._principled("stone_travertine_veined", S("#D4C4AB"), rough=0.45, noise=0.08)
    m_bronze = std._principled("bronze_satin_faucet", S("#7A5D3E"), rough=0.25, metal=1.0, noise=0.03)
    m_sensor_dark = std._principled("sensor_window_dark", S("#080809"), rough=0.05, coat=1.0)
    m_led_halo = std._principled("led_mirror_glow", (1.0, 0.88, 0.68), rough=0.2, emis=(1.0, 0.88, 0.65), emis_s=14.0)

    # Variant 2: Dual Wash Terrazzo
    m_terrazzo = std._principled("terrazzo_white_composite", S("#ECE8E0"), rough=0.32, noise=0.06)
    m_ceramic_black = std._principled("ceramic_matte_black", S("#1C1D1E"), rough=0.35, noise=0.02)
    m_walnut_fluted = std._principled("walnut_fluted_timber", S("#3B261A"), rough=0.45, noise=0.06)
    m_matte_black = std._principled("faucet_matte_black", S("#1E1F21"), rough=0.38, noise=0.03)

    # Variant 3: Industrial Concrete
    m_concrete = std._principled("concrete_cast_dark", S("#4A4B4D"), rough=0.60, noise=0.10)
    m_steel_tube = std._principled("steel_blackened_tube", S("#1F2022"), rough=0.42, noise=0.04)
    m_brass_raw = std._principled("brass_industrial_raw", S("#B6914E"), rough=0.28, metal=1.0, noise=0.05)
    m_towel_waffle = std._principled("cotton_waffle_towel", S("#E6E4DF"), rough=0.85)

    # Common
    m_mirror = std._principled("mirror_surface", (0.98, 0.98, 0.98), rough=0.005, metal=1.0, noise=0.0)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_water = std._principled("water_clear", S("#8AB0C0"), rough=0.02, trans=0.90, ior=1.33)

    return dict(
        travertine=m_travertine,
        bronze=m_bronze,
        sensor_dark=m_sensor_dark,
        led_halo=m_led_halo,
        terrazzo=m_terrazzo,
        ceramic_black=m_ceramic_black,
        walnut_fluted=m_walnut_fluted,
        matte_black=m_matte_black,
        concrete=m_concrete,
        steel_tube=m_steel_tube,
        brass_raw=m_brass_raw,
        towel_waffle=m_towel_waffle,
        mirror=m_mirror,
        chrome=m_chrome,
        stainless=m_stainless,
        water=m_water,
    )

# ---------------------------------------------------------------- Variant 1: Monolithic Travertine
def build_monolithic_travertine(x_off, M):
    root = std.root("vanity_basin__monolithic_travertine", loc=(x_off, 0, 0))

    # 1. Carved Travertine Stone Apron Counter & Trough Basin (1200 x 520 x 180 mm, Z = 0.670 to 0.850 m)
    # Outer stone apron box
    std.rbox("travertine_apron_counter", (1.200, 0.520, 0.180), (0, -0.260, 0.760), mat=M["travertine"], parent=root, bev=0.012, seg=3)

    # Carved inner water trough cavity (960 x 360 x 100 mm deep, Z = 0.750 to 0.850 m)
    # Sloping ramp drain floor towards rear slot (Y = -0.100 m)
    rot_ramp = (math.radians(3.5), 0, 0)
    std.rbox("travertine_ramp_drain_floor", (0.960, 0.360, 0.020), (0, -0.250, 0.760), mat=M["travertine"], parent=root, rot=rot_ramp, bev=0.003)

    # Concealed linear drainage slot at rear of ramp
    std.rbox("linear_drain_slot", (0.940, 0.016, 0.020), (0, -0.100, 0.750), mat=M["bronze"], parent=root, bev=0.001)

    # 2. Minimalist Floating Under-Counter Towel Bar in Brushed Bronze
    # Mounted under apron at Z = 0.630 m (Ø16 mm tube x 1000 mm long, reaching to Y = -0.500 m)
    cyl_axis("towel_bar_front", 0.008, 1.000, (0, -0.500, 0.630), M["bronze"], root, axis="X", verts=16, bev=0.001)
    for bx in (-0.480, 0.480):
        cyl_axis(f"towel_bar_bracket_{bx}", 0.008, 0.180, (bx, -0.410, 0.630), M["bronze"], root, axis="Y", verts=16, bev=0.001)

    # Draped linen guest hand towel hanging over bar
    std.rbox("guest_hand_towel", (0.240, 0.025, 0.280), (0.250, -0.500, 0.520), mat=M["towel_waffle"], parent=root, bev=0.004)

    # 3. Wall-Mounted Brushed Bronze Electronic Infrared Sensor Faucet (Z = 1.060 m)
    # Wall escutcheon collar (Ø55 x 10 mm)
    cyl_axis("faucet_wall_escutcheon", 0.026, 0.012, (0, -0.006, 1.060), M["bronze"], root, axis="Y", verts=24, bev=0.002)
    # Curved sensor spout (reach 200 mm to Y = -0.200 m)
    cyl_axis("sensor_spout_stem", 0.014, 0.190, (0, -0.105, 1.060), M["bronze"], root, axis="Y", verts=20, bev=0.002)
    # Downward aerator nozzle (length 40 mm)
    cyl_axis("sensor_aerator_drop", 0.012, 0.040, (0, -0.200, 1.040), M["bronze"], root, axis="Z", verts=16, bev=0.002)
    # Optical infrared sensor window underneath spout
    std.rbox("sensor_ir_window", (0.016, 0.020, 0.005), (0, -0.140, 1.045), mat=M["sensor_dark"], parent=root)

    # 4. Backlit Arched LED Mirror (750 x 25 x 950 mm, Z = 0.950 to 1.900 m)
    # Arched mirror glass plate
    std.rbox("mirror_arched_glass", (0.750, 0.010, 0.950), (0, -0.015, 1.425), mat=M["mirror"], parent=root, bev=0.010)
    # Brushed bronze slim perimeter frame band
    std.rbox("mirror_bronze_frame", (0.760, 0.016, 0.960), (0, -0.012, 1.425), mat=M["bronze"], parent=root, bev=0.004)
    # Warm 2700K perimeter LED halo glow ribbon behind mirror against wall
    std.rbox("mirror_led_halo_strip", (0.770, 0.006, 0.970), (0, -0.004, 1.425), mat=M["led_halo"], parent=root)

    # Wall Drainage P-Trap connection under basin
    cyl_axis("ptrap_drop_tube", 0.018, 0.220, (0, -0.100, 0.640), M["bronze"], root, axis="Z", verts=16)
    cyl_axis("ptrap_wall_tube", 0.018, 0.100, (0, -0.050, 0.530), M["bronze"], root, axis="Y", verts=16)

    # Plumbing Ports
    p_water = bpy.data.objects.new("PORT_water_cold_1", None)
    p_water.empty_display_type = "PLAIN_AXES"
    p_water.location = (0.000, 0.000, 0.600)
    std._link(p_water, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0.000, 0.000, 0.530)
    std._link(p_drain, root)

    return root

# ---------------------------------------------------------------- Variant 2: Dual Wash Terrazzo
def build_dual_wash_terrazzo(x_off, M):
    root = std.root("vanity_basin__dual_wash_terrazzo", loc=(x_off, 0, 0))

    # 1. White Terrazzo Composite Countertop (1200 x 540 x 40 mm, Z = 0.820 to 0.860 m)
    std.rbox("terrazzo_countertop_slab", (1.200, 0.540, 0.040), (0, -0.270, 0.840), mat=M["terrazzo"], parent=root, bev=0.005)

    # 2. Twin Undermount Matte Black Ceramic Sinks (Centers at X = ±0.320 m)
    for si, sx in enumerate((-0.320, 0.320)):
        # Undermount basin bowl body (420 x 340 x 140 mm, Z = 0.700 to 0.840 m)
        std.rbox(f"undermount_basin_{si}", (0.420, 0.340, 0.140), (sx, -0.270, 0.770), mat=M["ceramic_black"], parent=root, bev=0.015, seg=3)
        # Matte black pop-up clicker drain flange (Ø65 x 8 mm at Z = 0.702 m)
        cyl_axis(f"clicker_drain_{si}", 0.032, 0.008, (sx, -0.270, 0.702), M["matte_black"], root, axis="Z", verts=20, bev=0.001)

        # 3. Tall Deck-Mounted Matte Black Gooseneck Faucet (at X = ±0.320 m, Y = -0.460 m)
        # Cylindrical deck body (Ø36 x 220 mm, Z = 0.860 to 1.080 m)
        cyl_axis(f"faucet_deck_body_{si}", 0.018, 0.220, (sx, -0.450, 0.970), M["matte_black"], root, axis="Z", verts=20, bev=0.002)
        # Side pin lever handle
        cyl_axis(f"faucet_pin_lever_{si}", 0.005, 0.060, (sx + 0.024, -0.450, 1.060), M["matte_black"], root, axis="X", verts=12)
        # Gooseneck swivel spout curved reach (length 160 mm to Y = -0.320 m)
        cyl_axis(f"faucet_spout_curve_{si}", 0.011, 0.140, (sx, -0.380, 1.090), M["matte_black"], root, axis="Y", verts=16, bev=0.002)
        cyl_axis(f"faucet_spout_drop_{si}", 0.011, 0.045, (sx, -0.320, 1.070), M["matte_black"], root, axis="Z", verts=16, bev=0.001)

    # 4. Fluted American Walnut Twin Vanity Drawers Below Counter
    # Cabinet casing: 1160 x 500 x 360 mm (Z = 0.440 to 0.800 m)
    std.rbox("vanity_cabinet_casing", (1.160, 0.500, 0.360), (0, -0.260, 0.620), mat=M["walnut_fluted"], parent=root, bev=0.006)
    # Fluted drawer fronts (Left & Right drawers)
    for di, dx in enumerate((-0.285, 0.285)):
        std.rbox(f"drawer_fluted_front_{di}", (0.550, 0.018, 0.340), (dx, -0.515, 0.620), mat=M["walnut_fluted"], parent=root, bev=0.004)
        # Minimalist recessed matte black edge lip handle
        std.rbox(f"drawer_lip_handle_{di}", (0.120, 0.016, 0.008), (dx, -0.525, 0.780), mat=M["matte_black"], parent=root, bev=0.001)

    # 5. Twin Circular Backlit LED Mirrors (Ø500 mm each, at X = ±0.320 m, Z = 1.420 m)
    for mi, mx in enumerate((-0.320, 0.320)):
        # Mirror glass disc
        cyl_axis(f"round_mirror_glass_{mi}", 0.250, 0.008, (mx, -0.016, 1.420), M["mirror"], root, axis="Y", verts=36, bev=0.002)
        # Matte black slim bezel rim
        std.torus(f"mirror_bezel_rim_{mi}", 0.252, 0.004, (mx, -0.014, 1.420), mat=M["matte_black"], parent=root, major=36, minor=8)
        # Backlit warm LED halo disc behind mirror
        cyl_axis(f"mirror_halo_disc_{mi}", 0.254, 0.004, (mx, -0.006, 1.420), M["led_halo"], root, axis="Y", verts=36)

    # Power & Plumbing Ports
    p_hot = bpy.data.objects.new("PORT_water_hot_1", None)
    p_hot.empty_display_type = "PLAIN_AXES"
    p_hot.location = (-0.150, 0.000, 0.550)
    std._link(p_hot, root)

    p_cold = bpy.data.objects.new("PORT_water_cold_1", None)
    p_cold.empty_display_type = "PLAIN_AXES"
    p_cold.location = (0.150, 0.000, 0.550)
    std._link(p_cold, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0.000, 0.000, 0.500)
    std._link(p_drain, root)

    return root

# ---------------------------------------------------------------- Variant 3: Industrial Concrete
def build_industrial_concrete(x_off, M):
    root = std.root("vanity_basin__industrial_concrete", loc=(x_off, 0, 0))

    # 1. Cast Dark Charcoal Micro-Concrete Trough Sink (1200 x 520 x 160 mm, Z = 0.690 to 0.850 m)
    std.rbox("concrete_trough_sink", (1.200, 0.520, 0.160), (0, -0.260, 0.770), mat=M["concrete"], parent=root, bev=0.010, seg=3)
    # Sloping inner trough basin deck
    rot_c_ramp = (math.radians(2.5), 0, 0)
    std.rbox("concrete_basin_sloped_deck", (1.060, 0.400, 0.020), (0, -0.250, 0.770), mat=M["concrete"], parent=root, rot=rot_c_ramp, bev=0.004)
    # Central stainless steel waste strainer drain
    cyl_axis("concrete_strainer_drain", 0.040, 0.008, (0, -0.160, 0.760), M["stainless"], root, axis="Z", verts=24, bev=0.001)

    # 2. Blackened Steel Square-Tube Framework Base (32 x 32 mm square tube)
    # 4 Corner legs: X = ±0.560 m, Y = -0.040 and -0.480 m, Z = 0.000 to 0.690 m
    for lx in (-0.560, 0.560):
        for ly in (-0.040, -0.480):
            std.rbox(f"steel_leg_{lx}_{ly}", (0.032, 0.032, 0.690), (lx, ly, 0.345), mat=M["steel_tube"], parent=root, bev=0.002)

    # Upper perimeter sub-frame rails at Z = 0.670 m
    for ux in (-0.560, 0.560):
        std.rbox(f"frame_upper_side_{ux}", (0.032, 0.440, 0.032), (ux, -0.260, 0.674), mat=M["steel_tube"], parent=root, bev=0.002)
    for uy in (-0.040, -0.480):
        std.rbox(f"frame_upper_cross_{uy}", (1.088, 0.032, 0.032), (0, uy, 0.674), mat=M["steel_tube"], parent=root, bev=0.002)

    # Lower Slatted Blackened Steel Towel & Amenities Shelf Tier at Z = 0.160 m
    # Longitudinal support rails
    for sx in (-0.560, 0.560):
        std.rbox(f"frame_lower_side_{sx}", (0.032, 0.440, 0.032), (sx, -0.260, 0.160), mat=M["steel_tube"], parent=root, bev=0.002)
    # 7 Blackened steel cross slats
    for si in range(7):
        sy = -0.440 + si * 0.060
        std.rbox(f"shelf_slat_{si}", (1.088, 0.024, 0.016), (0, sy, 0.160), mat=M["steel_tube"], parent=root, bev=0.001)

    # Staged rolled spa cotton towels on lower shelf
    cyl_axis("rolled_towel_L1", 0.038, 0.280, (-0.250, -0.260, 0.210), M["towel_waffle"], root, axis="X", verts=16, bev=0.004)
    cyl_axis("rolled_towel_L2", 0.038, 0.280, (-0.250, -0.340, 0.210), M["towel_waffle"], root, axis="X", verts=16, bev=0.004)
    cyl_axis("rolled_towel_L3", 0.038, 0.280, (-0.250, -0.300, 0.275), M["towel_waffle"], root, axis="X", verts=16, bev=0.004)

    # 3. Two Wall-Mounted Industrial Raw Brass Cross-Handle Faucets (at X = ±0.300 m, Z = 1.050 m)
    for fi, fx in enumerate((-0.300, 0.300)):
        # Wall escutcheon flange (Ø52 x 10 mm)
        cyl_axis(f"faucet_escutcheon_{fi}", 0.026, 0.010, (fx, -0.005, 1.050), M["brass_raw"], root, axis="Y", verts=20, bev=0.002)
        # Curved gooseneck spout reach (reach 190 mm to Y = -0.190 m)
        cyl_axis(f"faucet_tube_horiz_{fi}", 0.012, 0.180, (fx, -0.100, 1.050), M["brass_raw"], root, axis="Y", verts=16, bev=0.002)
        cyl_axis(f"faucet_tube_drop_{fi}", 0.012, 0.045, (fx, -0.190, 1.030), M["brass_raw"], root, axis="Z", verts=16, bev=0.001)

        # Industrial cross handles (Hot on left, Cold on right)
        for hx, dir_h in ((-0.065, "H"), (0.065, "C")):
            # Cross handle stem
            cyl_axis(f"cross_stem_{fi}_{dir_h}", 0.009, 0.035, (fx + hx, -0.018, 1.050), M["brass_raw"], root, axis="Y", verts=16)
            # Cross handle 4-point cross arms (60 mm span)
            cyl_axis(f"cross_bar1_{fi}_{dir_h}", 0.006, 0.060, (fx + hx, -0.040, 1.050), M["brass_raw"], root, axis="X", verts=12, bev=0.001)
            cyl_axis(f"cross_bar2_{fi}_{dir_h}", 0.006, 0.060, (fx + hx, -0.040, 1.050), M["brass_raw"], root, axis="Z", verts=12, bev=0.001)

    # 4. Rectangular Industrial Black Steel-Framed Mirror (1100 x 25 x 750 mm, Z = 1.020 to 1.770 m)
    std.rbox("industrial_mirror_frame", (1.100, 0.025, 0.750), (0, -0.015, 1.395), mat=M["steel_tube"], parent=root, bev=0.004)
    std.rbox("industrial_mirror_glass", (1.060, 0.008, 0.710), (0, -0.024, 1.395), mat=M["mirror"], parent=root, bev=0.001)
    # Exposed industrial corner hex bolts
    for hx in (-0.520, 0.520):
        for hz in (1.050, 1.740):
            cyl_axis(f"corner_bolt_{hx}_{hz}", 0.007, 0.006, (hx, -0.030, hz), M["brass_raw"], root, axis="Y", verts=6)

    # 5. Dual Overhead Industrial Tubular Brass Cage Wall Sconces (at X = ±0.350 m, Z = 1.840 m)
    for li, lx in enumerate((-0.350, 0.350)):
        # Wall mount round base plate
        cyl_axis(f"sconce_base_{li}", 0.040, 0.012, (lx, -0.006, 1.840), M["brass_raw"], root, axis="Y", verts=20, bev=0.002)
        # Sconce elbow arm extending out
        cyl_axis(f"sconce_arm_{li}", 0.010, 0.080, (lx, -0.050, 1.840), M["brass_raw"], root, axis="Y", verts=16)
        # Cylindrical cage & amber incandescent tube bulb
        cyl_axis(f"sconce_socket_{li}", 0.024, 0.030, (lx, -0.090, 1.840), M["brass_raw"], root, axis="Z", verts=16, bev=0.002)
        cyl_axis(f"sconce_bulb_{li}", 0.016, 0.120, (lx, -0.090, 1.765), M["led_halo"], root, axis="Z", verts=16, bev=0.004)

    # Exposed Industrial Chrome P-Trap beneath sink
    cyl_axis("industrial_ptrap_vert", 0.020, 0.220, (0, -0.160, 0.640), M["chrome"], root, axis="Z", verts=20)
    cyl_axis("industrial_ptrap_horiz", 0.020, 0.160, (0, -0.080, 0.530), M["chrome"], root, axis="Y", verts=20)

    # Plumbing & Power Ports
    p_water = bpy.data.objects.new("PORT_water_hot_1", None)
    p_water.empty_display_type = "PLAIN_AXES"
    p_water.location = (-0.150, 0.000, 0.600)
    std._link(p_water, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0.000, 0.000, 0.530)
    std._link(p_drain, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.350, 0.000, 1.840)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building vanity_basin (3 variants)...")
    r_travertine = build_monolithic_travertine(0.0, M)
    r_terrazzo   = build_dual_wash_terrazzo(1.4, M)
    r_concrete   = build_industrial_concrete(2.8, M)
    roots = [r_travertine, r_terrazzo, r_concrete]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total vanity_basin tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("vanity_basin", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.05)
    elapsed = time.time() - t0
    print(f"FINISHED vanity_basin: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
