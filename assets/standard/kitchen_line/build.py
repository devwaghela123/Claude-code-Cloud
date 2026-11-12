"""AVITOR Standard Kit: kitchen_line (Commercial Kitchen pack, asset #50).
Commercial restaurant cooking range line and exhaust hood suite.

Variants:
  - french_suite_luxury: Custom heavy-gauge enamelled cast iron suite (Molteni style) with central solid simmer plate
                         (plaque coup de feu), 4 open brass burners, drop-in plancha, solid brass towel rail, and
                         architectural brass/midnight-blue enamel canopy hood.
  - commercial_stainless_line: Heavy-duty 304 stainless modular line (Vulcan/Garland style) with 6-burner gas range,
                               full-width shelf backsplash, 900 mm flattop griddle with grease trough, Ansul fire
                               suppression nozzles, and deep stainless box canopy hood with baffle filters.
  - asian_wok_induction_suite: Dual induction concave wok range + twin stock pot burners, high rear backsplash with
                               dual articulated swivel swing-spigots, rear wash-down drainage trough, and overhead
                               curved stainless extraction hood.

Real dimensions:
  - french_suite_luxury: ~2400 x 1000 x 2100 mm.
  - commercial_stainless_line: ~2600 x 950 x 2150 mm.
  - asian_wok_induction_suite: ~2500 x 1000 x 2100 mm.
  - Molteni / Bonnet / Vulcan / Garland / Hobart / Jade Range standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (chef stands at -Y facing cooktop).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.002, seg=2, cap=True):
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
    # Metals
    m_stainless = std._principled("stainless_commercial_304", S("#D0D4D8"), rough=0.18, metal=1.0, noise=0.02)
    m_steel_brushed = std._principled("steel_brushed", S("#B0B4B8"), rough=0.22, metal=0.95, noise=0.04)
    m_plancha_steel = std._principled("plancha_polished_steel", S("#C8CCCE"), rough=0.12, metal=0.98)
    m_cast_iron = std._principled("cast_iron_dark", S("#202123"), rough=0.65, metal=0.8, noise=0.08)
    m_brass = std._principled("brass_polished", S("#D5B152"), rough=0.18, metal=1.0, noise=0.02)
    m_chrome = std.M("chrome")
    
    # Enamel & Colors
    m_enamel_blue = std._principled("enamel_midnight_blue", S("#0F1A2C"), rough=0.08, coat=1.0)
    m_enamel_black = std._principled("enamel_piano_black", S("#0C0D0E"), rough=0.08, coat=1.0)
    m_ceramic_glass = std._principled("ceramic_glass_wok", S("#08090A"), rough=0.04, coat=1.0)
    m_rubber = std.M("rubber")
    
    # Functional / Emissive
    m_flame_blue = std._principled("flame_indicator_blue", S("#2080FF"), rough=0.3, emis=S("#0066FF"), emis_s=2.0)
    m_led_warm = std._principled("led_warm_strip", S("#FFF8E7"), rough=0.2, emis=S("#FFF0D0"), emis_s=3.0)
    m_led_green = std._principled("led_status_green", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=2.5)
    m_red_knob = std._principled("commercial_red_pointer", S("#C62828"), rough=0.35)

    return dict(
        stainless=m_stainless,
        steel_brushed=m_steel_brushed,
        plancha_steel=m_plancha_steel,
        cast_iron=m_cast_iron,
        brass=m_brass,
        chrome=m_chrome,
        enamel_blue=m_enamel_blue,
        enamel_black=m_enamel_black,
        ceramic_glass=m_ceramic_glass,
        rubber=m_rubber,
        flame_blue=m_flame_blue,
        led_warm=m_led_warm,
        led_green=m_led_green,
        red_knob=m_red_knob,
    )

# ---------------------------------------------------------------- Variant 1: french_suite_luxury
def build_french_suite(x_offset, M):
    root = std.root("kitchen_line__french_suite_luxury", loc=(x_offset, 0, 0))

    # Base chassis dimensions: 2.40 m wide, 1.00 m deep, 0.90 m counter height.
    # 1. Adjustable flanged brass/stainless feet (6 feet)
    for fx in (-1.05, 0.0, 1.05):
        for fy in (-0.42, 0.42):
            cyl_axis(f"foot_stem_{fx}_{fy}", 0.025, 0.100, (fx, fy, 0.050), M["brass"], root, verts=16, bev=0.002)
            cyl_axis(f"foot_flange_{fx}_{fy}", 0.050, 0.015, (fx, fy, 0.008), M["brass"], root, verts=20, bev=0.002)

    # 2. Lower base chassis plinth (stainless/enamel kickplate)
    std.rbox("base_plinth", (2.30, 0.90, 0.050), (0, 0, 0.125), mat=M["cast_iron"], parent=root, bev=0.003)

    # 3. Heavy enamelled range body (2.36 x 0.96 x 0.70 m, from Z = 0.15 to 0.85 m)
    std.rbox("enamel_body", (2.36, 0.96, 0.700), (0, 0, 0.500), mat=M["enamel_blue"], parent=root, bev=0.008)

    # Left and Right oven doors (enamelled with brass bevelled frame and heavy latches)
    for side, dx in (("left", -0.72), ("right", 0.72)):
        std.rbox(f"oven_door_{side}", (0.64, 0.025, 0.520), (dx, -0.490, 0.490), mat=M["enamel_blue"], parent=root, bev=0.006)
        std.rbox(f"oven_frame_{side}", (0.66, 0.010, 0.540), (dx, -0.482, 0.490), mat=M["brass"], parent=root, bev=0.003)
        # Heavy cast brass latch handle
        cyl_axis(f"oven_handle_bar_{side}", 0.012, 0.360, (dx, -0.535, 0.580), M["brass"], root, axis="X", verts=16)
        for hx in (dx - 0.16, dx + 0.16):
            cyl_axis(f"oven_handle_post_{side}_{hx}", 0.014, 0.040, (hx, -0.515, 0.580), M["brass"], root, axis="Y", verts=14)
        # Hinges
        for hz in (0.280, 0.680):
            cyl_axis(f"oven_hinge_{side}_{hz}", 0.010, 0.035, (dx - 0.30 if side == "left" else dx + 0.30, -0.500, hz), M["brass"], root, verts=12)

    # Center cabinet / warming drawer section
    std.rbox("center_drawer_top", (0.56, 0.025, 0.230), (0, -0.490, 0.620), mat=M["enamel_blue"], parent=root, bev=0.004)
    std.rbox("center_drawer_btm", (0.56, 0.025, 0.230), (0, -0.490, 0.350), mat=M["enamel_blue"], parent=root, bev=0.004)
    cyl_axis("center_handle_top", 0.010, 0.260, (0, -0.530, 0.620), M["brass"], root, axis="X", verts=14)
    cyl_axis("center_handle_btm", 0.010, 0.260, (0, -0.530, 0.350), M["brass"], root, axis="X", verts=14)
    for py in (-0.515,):
        for hx in (-0.11, 0.11):
            cyl_axis(f"center_post_top_{hx}", 0.012, 0.035, (hx, py, 0.620), M["brass"], root, axis="Y", verts=12)
            cyl_axis(f"center_post_btm_{hx}", 0.012, 0.035, (hx, py, 0.350), M["brass"], root, axis="Y", verts=12)

    # 4. Front Control Fascia Panel (Z = 0.820 to 0.890 m)
    std.rbox("fascia_panel", (2.38, 0.030, 0.080), (0, -0.490, 0.850), mat=M["brass"], parent=root, bev=0.002)
    # Control knobs: 8 solid brass knurled control dials
    for ki, kx in enumerate((-1.00, -0.75, -0.50, -0.25, 0.25, 0.50, 0.75, 1.00)):
        cyl_axis(f"knob_bezel_{ki}", 0.026, 0.008, (kx, -0.510, 0.850), M["cast_iron"], root, axis="Y", verts=20, bev=0.001)
        cyl_axis(f"knob_body_{ki}", 0.022, 0.022, (kx, -0.522, 0.850), M["brass"], root, axis="Y", verts=24, bev=0.002)
        cyl_axis(f"knob_tick_{ki}", 0.003, 0.012, (kx, -0.535, 0.862), M["enamel_black"], root, axis="Z", verts=8)

    # 5. Full-width Chef's Handrail / Crash Bar (Molteni signature)
    # Solid Ø28 mm brass rail spanning 2.44 m, mounted on 4 curved brass stanchions
    cyl_axis("handrail_tube", 0.014, 2.440, (0, -0.565, 0.850), M["brass"], root, axis="X", verts=24)
    for rx in (-1.15, -0.40, 0.40, 1.15):
        cyl_axis(f"handrail_post_{rx}", 0.016, 0.065, (rx, -0.530, 0.850), M["brass"], root, axis="Y", verts=16, bev=0.002)
        cyl_axis(f"handrail_finial_{rx}", 0.022, 0.010, (rx, -0.565, 0.850), M["brass"], root, axis="Y", verts=16)

    # 6. Countertop Surface & Marine Bullnose Edge
    # Main stainless/brass countertop slab (2.42 x 1.02 x 0.05 m at Z = 0.90 m)
    std.rbox("countertop_slab", (2.42, 1.02, 0.050), (0, 0, 0.915), mat=M["stainless"], parent=root, bev=0.005)
    # Perimeter solid brass bullnose edge trim
    std.rbox("bullnose_front", (2.43, 0.025, 0.055), (0, -0.515, 0.915), mat=M["brass"], parent=root, bev=0.004)
    std.rbox("bullnose_left", (0.025, 1.02, 0.055), (-1.215, 0, 0.915), mat=M["brass"], parent=root, bev=0.004)
    std.rbox("bullnose_right", (0.025, 1.02, 0.055), (1.215, 0, 0.915), mat=M["brass"], parent=root, bev=0.004)
    std.rbox("bullnose_back", (2.43, 0.025, 0.055), (0, 0.515, 0.915), mat=M["brass"], parent=root, bev=0.004)

    # 7. Cooktop Sections:
    # Zone A (Left): 4 Open Gas Burners with Cast Iron Star Pan Trivets (loc X = -0.75)
    std.rbox("burner_recess_left", (0.74, 0.84, 0.025), (-0.75, 0, 0.930), mat=M["enamel_black"], parent=root, bev=0.003)
    for bx in (-0.92, -0.58):
        for by in (-0.22, 0.22):
            # Burner well & brass flame spreader
            cyl_axis(f"burner_cup_{bx}_{by}", 0.070, 0.015, (bx, by, 0.945), M["cast_iron"], root, verts=24)
            cyl_axis(f"burner_brass_cap_{bx}_{by}", 0.055, 0.012, (bx, by, 0.955), M["brass"], root, verts=24, bev=0.002)
            cyl_axis(f"burner_inner_pilot_{bx}_{by}", 0.018, 0.018, (bx, by, 0.960), M["brass"], root, verts=16)
            # Heavy cast iron spider grate (4 fingers)
            std.rbox(f"grate_x_{bx}_{by}", (0.280, 0.026, 0.035), (bx, by, 0.965), mat=M["cast_iron"], parent=root, bev=0.002)
            std.rbox(f"grate_y_{bx}_{by}", (0.026, 0.280, 0.035), (bx, by, 0.965), mat=M["cast_iron"], parent=root, bev=0.002)
            cyl_axis(f"grate_ring_{bx}_{by}", 0.110, 0.015, (bx, by, 0.970), M["cast_iron"], root, verts=24)

    # Zone B (Center): Solid Simmer Plate (Plaque Coup de Feu / Bullseye Top) (loc X = 0.0)
    std.rbox("plaque_plate_base", (0.74, 0.84, 0.035), (0, 0, 0.940), mat=M["cast_iron"], parent=root, bev=0.004)
    # Concentric rings & central disc
    cyl_axis("plaque_outer_ring", 0.320, 0.025, (0, 0, 0.950), M["cast_iron"], root, verts=36, bev=0.002)
    cyl_axis("plaque_mid_ring", 0.220, 0.026, (0, 0, 0.952), M["cast_iron"], root, verts=32, bev=0.002)
    cyl_axis("plaque_center_disc", 0.110, 0.028, (0, 0, 0.955), M["steel_brushed"], root, verts=28, bev=0.002)
    # Lifting ring notch
    cyl_axis("plaque_keyhole", 0.015, 0.010, (0, 0, 0.968), M["enamel_black"], root, verts=14)

    # Zone C (Right): Solid Chrome Plancha Griddle (loc X = 0.75)
    std.rbox("plancha_rim", (0.74, 0.84, 0.040), (0.75, 0, 0.945), mat=M["stainless"], parent=root, bev=0.004)
    # Polished steel plancha griddle cooking plate (20 mm thick)
    std.rbox("plancha_plate", (0.68, 0.74, 0.025), (0.75, 0.025, 0.955), mat=M["plancha_steel"], parent=root, bev=0.002)
    # Forward grease channel & drain chute
    std.rbox("plancha_grease_trough", (0.68, 0.045, 0.020), (0.75, -0.370, 0.945), mat=M["stainless"], parent=root, bev=0.002)
    cyl_axis("plancha_drain_hole", 0.018, 0.015, (0.75, -0.370, 0.938), M["cast_iron"], root, verts=16)

    # 8. Architectural Canopy Hood (Z = 1.95 to 2.25 m)
    # Sloped canopy hood matching midnight blue enamel & brass trim
    # Hood lower rim: 2.46 x 1.10 x 0.06 m at Z = 1.95 m
    std.rbox("hood_brass_rim", (2.48, 1.12, 0.060), (0, 0, 1.950), mat=M["brass"], parent=root, bev=0.004)
    # Sloped canopy body tapering to 2.00 x 0.75 m at top (Z = 2.25 m)
    std.rbox("hood_enamel_canopy", (2.44, 1.08, 0.260), (0, 0, 2.100), mat=M["enamel_blue"], parent=root, bev=0.008)
    std.rbox("hood_top_trim", (2.02, 0.76, 0.040), (0, 0, 2.240), mat=M["brass"], parent=root, bev=0.003)
    # Brass hanging utensil rail under front hood rim
    cyl_axis("hood_utensil_rail", 0.010, 2.300, (0, -0.540, 1.910), M["brass"], root, axis="X", verts=20)
    for hx in (-1.00, -0.50, 0.0, 0.50, 1.00):
        cyl_axis(f"hood_rail_bracket_{hx}", 0.008, 0.040, (hx, -0.530, 1.930), M["brass"], root, axis="Z", verts=12)
        # S-hooks hanging from rail
        cyl_axis(f"s_hook_{hx}", 0.004, 0.050, (hx + 0.10, -0.540, 1.880), M["brass"], root, axis="Z", verts=10)

    # Underside baffle filters (6 stainless baffle grease filters angled at 45°)
    for bi, bx in enumerate((-0.95, -0.57, -0.19, 0.19, 0.57, 0.95)):
        std.rbox(f"baffle_filter_{bi}", (0.34, 0.65, 0.040), (bx, 0, 1.980), mat=M["stainless"], parent=root, bev=0.002, rot=(math.radians(20), 0, 0))
    # Warm LED task lighting recessed in hood
    std.rbox("hood_led_strip_front", (2.20, 0.035, 0.015), (0, -0.420, 1.940), mat=M["led_warm"], parent=root)
    std.rbox("hood_led_strip_back", (2.20, 0.035, 0.015), (0, 0.420, 1.940), mat=M["led_warm"], parent=root)

    # Top exhaust duct collars (dual Ø250 mm)
    cyl_axis("exhaust_duct_left", 0.130, 0.180, (-0.60, 0, 2.330), M["stainless"], root, verts=28, bev=0.003)
    cyl_axis("exhaust_duct_right", 0.130, 0.180, (0.60, 0, 2.330), M["stainless"], root, verts=28, bev=0.003)

    # Plumbing & Gas Ports
    p_gas = bpy.data.objects.new("PORT_gas_1", None)
    p_gas.empty_display_type = "PLAIN_AXES"
    p_gas.location = (-0.90, 0.50, 0.20)
    std._link(p_gas, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.90, 0.50, 0.20)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: commercial_stainless_line
def build_commercial_stainless_line(x_offset, M):
    root = std.root("kitchen_line__commercial_stainless_line", loc=(x_offset, 0, 0))

    # Dimensions: 2.60 m wide, 0.95 m deep, 2.15 m total height.
    # 1. Heavy adjustable stainless bullet feet (6 feet)
    for fx in (-1.18, 0.0, 1.18):
        for fy in (-0.38, 0.38):
            cyl_axis(f"ss_foot_stem_{fx}_{fy}", 0.024, 0.120, (fx, fy, 0.060), M["stainless"], root, verts=16, bev=0.002)
            cyl_axis(f"ss_foot_bullet_{fx}_{fy}", 0.032, 0.035, (fx, fy, 0.018), M["steel_brushed"], root, verts=18, bev=0.003)

    # 2. Left Module (1.20 m): 6-Burner Gas Range with Commercial Oven Base (center X = -0.70)
    std.rbox("range_body_left", (1.20, 0.90, 0.720), (-0.70, 0, 0.510), mat=M["stainless"], parent=root, bev=0.005)
    # Oven drop-down door
    std.rbox("oven_door_ss", (1.08, 0.030, 0.460), (-0.70, -0.460, 0.430), mat=M["stainless"], parent=root, bev=0.004)
    # Tubular stainless oven door handle
    cyl_axis("oven_handle_ss", 0.015, 0.880, (-0.70, -0.520, 0.600), M["stainless"], root, axis="X", verts=18)
    for hx in (-1.05, -0.35):
        cyl_axis(f"oven_handle_ss_post_{hx}", 0.016, 0.050, (hx, -0.490, 0.600), M["stainless"], root, axis="Y", verts=14)
    # Range front control valve strip
    std.rbox("range_fascia_ss", (1.18, 0.025, 0.110), (-0.70, -0.460, 0.790), mat=M["steel_brushed"], parent=root, bev=0.002)
    # 6 red pointer gas knobs
    for ki, kx in enumerate((-1.15, -0.97, -0.79, -0.61, -0.43, -0.25)):
        cyl_axis(f"gas_knob_bezel_{ki}", 0.024, 0.006, (kx, -0.475, 0.790), M["stainless"], root, axis="Y", verts=18)
        cyl_axis(f"gas_knob_body_{ki}", 0.020, 0.022, (kx, -0.485, 0.790), M["red_knob"], root, axis="Y", verts=20, bev=0.002)
    # Removable stainless crumb / drip tray handle
    std.rbox("crumb_tray_handle", (0.35, 0.020, 0.015), (-0.70, -0.465, 0.710), mat=M["stainless"], parent=root, bev=0.002)

    # Cooktop: 6 heavy cast iron burners in 3 heavy dual-grate sections
    for gi, gx in enumerate((-1.00, -0.70, -0.40)):
        std.rbox(f"spider_grate_frame_{gi}", (0.34, 0.78, 0.035), (gx, 0.02, 0.900), mat=M["cast_iron"], parent=root, bev=0.003)
        for gy in (-0.20, 0.22):
            cyl_axis(f"burner_ring_{gx}_{gy}", 0.075, 0.020, (gx, gy, 0.885), M["cast_iron"], root, verts=24)
            cyl_axis(f"burner_pilot_{gx}_{gy}", 0.012, 0.025, (gx, gy, 0.895), M["brass"], root, verts=14)
            # Spider ribs
            std.rbox(f"spider_rib_x_{gx}_{gy}", (0.30, 0.022, 0.030), (gx, gy, 0.905), mat=M["cast_iron"], parent=root, bev=0.002)
            std.rbox(f"spider_rib_y_{gx}_{gy}", (0.022, 0.30, 0.030), (gx, gy, 0.905), mat=M["cast_iron"], parent=root, bev=0.002)

    # 3. Right Module (1.40 m): 900 mm Flattop Griddle + Storage Base (center X = 0.60)
    std.rbox("griddle_body_right", (1.40, 0.90, 0.720), (0.60, 0, 0.510), mat=M["stainless"], parent=root, bev=0.005)
    # Undercounter open storage shelf
    std.rbox("open_shelf_btm", (1.30, 0.82, 0.025), (0.60, 0, 0.280), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("open_shelf_mid", (1.30, 0.82, 0.025), (0.60, 0, 0.520), mat=M["stainless"], parent=root, bev=0.002)
    # 900 mm Heavy Steel Griddle Plate (25 mm thick) (loc X = 0.40)
    std.rbox("griddle_top_plate", (0.90, 0.68, 0.030), (0.40, 0.05, 0.900), mat=M["plancha_steel"], parent=root, bev=0.002)
    # Side and rear high splash guards (120 mm tall)
    std.rbox("griddle_splash_back", (0.92, 0.020, 0.120), (0.40, 0.400, 0.950), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("griddle_splash_left", (0.020, 0.70, 0.120), (-0.05, 0.050, 0.950), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("griddle_splash_right", (0.020, 0.70, 0.120), (0.85, 0.050, 0.950), mat=M["stainless"], parent=root, bev=0.002)
    # Front grease gutter and drain hole
    std.rbox("griddle_trough", (0.90, 0.070, 0.025), (0.40, -0.325, 0.885), mat=M["stainless"], parent=root, bev=0.002)
    cyl_axis("griddle_drain_chute", 0.022, 0.020, (0.00, -0.325, 0.875), M["cast_iron"], root, verts=16)
    # Griddle pull-out grease drawer
    std.rbox("grease_drawer_front", (0.16, 0.020, 0.090), (0.00, -0.460, 0.780), mat=M["stainless"], parent=root, bev=0.002)
    cyl_axis("grease_drawer_knob", 0.014, 0.020, (0.00, -0.475, 0.780), M["steel_brushed"], root, axis="Y", verts=14)
    # 3 Griddle thermostatic controls
    for ki, kx in enumerate((0.25, 0.50, 0.75)):
        cyl_axis(f"griddle_dial_{ki}", 0.022, 0.020, (kx, -0.475, 0.790), M["steel_brushed"], root, axis="Y", verts=20, bev=0.002)
        cyl_axis(f"griddle_led_{ki}", 0.005, 0.006, (kx, -0.470, 0.820), M["led_green"], root, axis="Y", verts=10)
    # Right prep cutting board surface (450 mm width, loc X = 1.10)
    std.rbox("prep_surface_top", (0.45, 0.76, 0.025), (1.075, 0.02, 0.895), mat=M["stainless"], parent=root, bev=0.003)
    std.rbox("prep_cutting_board", (0.40, 0.65, 0.020), (1.075, 0.02, 0.915), mat=M["rubber"], parent=root, bev=0.003)

    # 4. Full-width Stainless High Backsplash & Overhead Tubular Shelf (Z = 0.90 to 1.65 m)
    # High stainless backsplash wall (2.60 m wide, 0.65 m tall)
    std.rbox("high_backsplash", (2.60, 0.035, 0.650), (0, 0.440, 1.225), mat=M["stainless"], parent=root, bev=0.003)
    # Heavy tubular plate-warming shelf at Z = 1.55 m
    std.rbox("high_shelf_frame", (2.56, 0.34, 0.030), (0, 0.280, 1.550), mat=M["stainless"], parent=root, bev=0.003)
    for ti in range(8):
        ty = 0.14 + ti * 0.038
        cyl_axis(f"shelf_tube_{ti}", 0.007, 2.520, (0, ty, 1.555), M["stainless"], root, axis="X", verts=14)
    # Cantilever support brackets
    for bx in (-1.20, -0.40, 0.40, 1.20):
        std.rbox(f"shelf_bracket_{bx}", (0.025, 0.32, 0.160), (bx, 0.290, 1.480), mat=M["stainless"], parent=root, bev=0.002)

    # 5. Type 1 Commercial Box Canopy Hood (2.65 x 1.15 x 0.55 m, from Z = 1.95 to 2.50 m)
    std.rbox("box_hood_shell", (2.65, 1.15, 0.550), (0, 0.05, 2.225), mat=M["stainless"], parent=root, bev=0.006)
    # Slanted stainless baffle filter bank (8 filters angled at 45°)
    for bi, bx in enumerate((-1.12, -0.80, -0.48, -0.16, 0.16, 0.48, 0.80, 1.12)):
        std.rbox(f"hood_baffle_{bi}", (0.28, 0.60, 0.035), (bx, 0.05, 2.060), mat=M["steel_brushed"], parent=root, bev=0.002, rot=(math.radians(25), 0, 0))
    # Grease drain gutter and collection cup
    std.rbox("hood_grease_trough", (2.55, 0.040, 0.030), (0, -0.480, 1.980), mat=M["stainless"], parent=root, bev=0.002)
    cyl_axis("grease_catch_cup", 0.035, 0.060, (1.20, -0.480, 1.940), M["stainless"], root, verts=18, bev=0.002)

    # Ansul R-102 Fire Suppression System:
    # Chrome distribution pipe manifold spanning hood front
    cyl_axis("ansul_pipe_main", 0.010, 2.400, (0, -0.380, 2.050), M["chrome"], root, axis="X", verts=16)
    # 5 Aimed brass fire extinguishing drop nozzles
    for ni, nx in enumerate((-1.00, -0.50, 0.0, 0.50, 1.00)):
        cyl_axis(f"ansul_drop_{ni}", 0.007, 0.070, (nx, -0.380, 2.000), M["chrome"], root, axis="Z", verts=12)
        cyl_axis(f"ansul_nozzle_{ni}", 0.012, 0.025, (nx, -0.380, 1.960), M["brass"], root, axis="Z", verts=16, bev=0.002)

    # Top rectangular exhaust spigots
    std.rbox("duct_collar_left", (0.50, 0.45, 0.150), (-0.65, 0.10, 2.560), mat=M["stainless"], parent=root, bev=0.004)
    std.rbox("duct_collar_right", (0.50, 0.45, 0.150), (0.65, 0.10, 2.560), mat=M["stainless"], parent=root, bev=0.004)

    # Plumbing & Gas Ports
    p_gas1 = bpy.data.objects.new("PORT_gas_1", None)
    p_gas1.empty_display_type = "PLAIN_AXES"
    p_gas1.location = (-1.00, 0.45, 0.25)
    std._link(p_gas1, root)

    p_gas2 = bpy.data.objects.new("PORT_gas_2", None)
    p_gas2.empty_display_type = "PLAIN_AXES"
    p_gas2.location = (0.50, 0.45, 0.25)
    std._link(p_gas2, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (1.10, 0.45, 0.25)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 3: asian_wok_induction_suite
def build_asian_wok_induction_suite(x_offset, M):
    root = std.root("kitchen_line__asian_wok_induction_suite", loc=(x_offset, 0, 0))

    # Dimensions: 2.50 m wide, 1.00 m deep, 2.10 m total height.
    # 1. Adjustable heavy stainless legs & undershelf (6 legs)
    for fx in (-1.12, 0.0, 1.12):
        for fy in (-0.40, 0.40):
            cyl_axis(f"wok_leg_{fx}_{fy}", 0.025, 0.180, (fx, fy, 0.090), M["stainless"], root, verts=16, bev=0.002)
            cyl_axis(f"wok_foot_{fx}_{fy}", 0.035, 0.020, (fx, fy, 0.010), M["stainless"], root, verts=18, bev=0.002)

    # Lower tubular pot storage rack
    std.rbox("pot_shelf_perimeter", (2.36, 0.86, 0.030), (0, 0, 0.220), mat=M["stainless"], parent=root, bev=0.003)
    for si in range(6):
        sy = -0.32 + si * 0.13
        cyl_axis(f"pot_shelf_rod_{si}", 0.008, 2.30, (0, sy, 0.225), M["stainless"], root, axis="X", verts=12)

    # 2. Seamless Stainless Cooktop Body (2.48 x 0.98 x 0.62 m, from Z = 0.25 to 0.87 m)
    std.rbox("wok_suite_body", (2.48, 0.98, 0.620), (0, 0, 0.560), mat=M["stainless"], parent=root, bev=0.006)
    # Louvered cooling intake grills for induction coils (left side undercounter)
    for li in range(5):
        lz = 0.42 + li * 0.045
        std.rbox(f"louver_left_{li}", (0.50, 0.010, 0.020), (-0.65, -0.495, lz), mat=M["steel_brushed"], parent=root, bev=0.001)

    # 3. Sloped Water-wash Deck Surface & Marine Gutter (Z = 0.87 to 0.90 m)
    std.rbox("wash_deck_surface", (2.46, 0.92, 0.030), (0, -0.01, 0.885), mat=M["stainless"], parent=root, bev=0.004)
    # Front marine bullnose raised edge (stops wash water from splashing chef)
    std.rbox("marine_edge_front", (2.48, 0.030, 0.050), (0, -0.485, 0.900), mat=M["stainless"], parent=root, bev=0.004)
    # Front knee-push water valve bar (chef presses with knee to trigger water flow)
    cyl_axis("knee_push_water_bar", 0.012, 1.200, (-0.65, -0.510, 0.680), M["stainless"], root, axis="X", verts=18)
    for kx in (-1.10, -0.20):
        cyl_axis(f"knee_push_hinge_{kx}", 0.015, 0.035, (kx, -0.500, 0.680), M["stainless"], root, axis="Y", verts=14)

    # Rear water-wash drainage trough with 3 removable strainer baskets
    std.rbox("rear_water_trough", (2.40, 0.100, 0.040), (0, 0.400, 0.875), mat=M["steel_brushed"], parent=root, bev=0.002)
    for bi, bx in enumerate((-0.80, 0.0, 0.80)):
        std.rbox(f"strainer_basket_{bi}", (0.24, 0.080, 0.025), (bx, 0.400, 0.885), mat=M["stainless"], parent=root, bev=0.002)
        cyl_axis(f"drain_outlet_{bi}", 0.018, 0.020, (bx, 0.400, 0.860), M["cast_iron"], root, verts=14)

    # 4. Cooktop Sections:
    # Zone A (Left 1.30 m): Twin Heavy Concave Induction Wok Bowls
    for wi, wx in enumerate((-0.92, -0.38)):
        # Stainless bevelled wok rim ring (Ø440 mm outer, Ø400 mm inner)
        cyl_axis(f"wok_rim_ring_{wi}", 0.220, 0.035, (wx, -0.05, 0.915), M["stainless"], root, verts=36, bev=0.004)
        # Concave vitroceramic induction glass wok bowl (depth 90 mm)
        cyl_axis(f"wok_bowl_outer_{wi}", 0.195, 0.060, (wx, -0.05, 0.890), M["ceramic_glass"], root, verts=32, bev=0.015)
        cyl_axis(f"wok_bottom_flat_{wi}", 0.100, 0.015, (wx, -0.05, 0.865), M["ceramic_glass"], root, verts=24)
        # Front digital rotary control dial and LED power display
        cyl_axis(f"wok_dial_{wi}", 0.026, 0.025, (wx, -0.495, 0.820), M["steel_brushed"], root, axis="Y", verts=22, bev=0.002)
        std.rbox(f"wok_led_display_{wi}", (0.065, 0.010, 0.030), (wx, -0.495, 0.860), mat=M["flame_blue"], parent=root, bev=0.002)

    # Zone B (Right 1.20 m): Twin Heavy-Duty Stock Pot / Cauldron Burners
    for pi, px in enumerate((0.35, 0.90)):
        # Low-profile cast iron pot ring trivet (Ø380 mm)
        cyl_axis(f"stockpot_trivet_outer_{pi}", 0.190, 0.040, (px, -0.05, 0.915), M["cast_iron"], root, verts=32, bev=0.003)
        # Concentric high-BTU burner rings
        cyl_axis(f"stockpot_burner_mid_{pi}", 0.120, 0.025, (px, -0.05, 0.895), M["cast_iron"], root, verts=24)
        cyl_axis(f"stockpot_burner_center_{pi}", 0.050, 0.030, (px, -0.05, 0.900), M["brass"], root, verts=18)
        # 6 radial heavy pot support fingers
        for fi in range(6):
            ang = fi * math.pi / 3
            frx = px + 0.11 * math.cos(ang)
            fry = -0.05 + 0.11 * math.sin(ang)
            std.rbox(f"pot_finger_{pi}_{fi}", (0.160, 0.025, 0.030), (frx, fry, 0.925), mat=M["cast_iron"], parent=root, bev=0.002, rot=(0, 0, ang))
        # Front gas valve control knob
        cyl_axis(f"stockpot_knob_{pi}", 0.024, 0.024, (px, -0.495, 0.820), M["red_knob"], root, axis="Y", verts=20, bev=0.002)

    # 5. High Rear Splash Wall & Swivel Swing-Spigot Wok Faucets (Z = 0.90 to 1.60 m)
    std.rbox("wok_backsplash_wall", (2.48, 0.030, 0.700), (0, 0.465, 1.250), mat=M["stainless"], parent=root, bev=0.003)
    # Dual articulated chrome Chinese wok swing faucets (one over left woks, one over stock pots)
    for fi, fx in enumerate((-0.65, 0.65)):
        # Wall mounting flange
        cyl_axis(f"faucet_flange_{fi}", 0.035, 0.015, (fx, 0.450, 1.250), M["chrome"], root, axis="Y", verts=18)
        # First swivel arm (length 250 mm)
        cyl_axis(f"faucet_arm1_{fi}", 0.010, 0.250, (fx - 0.08, 0.350, 1.250), M["chrome"], root, axis="Y", verts=14)
        cyl_axis(f"faucet_elbow_{fi}", 0.016, 0.035, (fx - 0.16, 0.230, 1.250), M["chrome"], root, axis="Z", verts=16)
        # Second articulated swivel spout extending forward
        cyl_axis(f"faucet_spout_{fi}", 0.009, 0.220, (fx - 0.10, 0.120, 1.230), M["chrome"], root, axis="Y", verts=14)
        cyl_axis(f"faucet_nozzle_{fi}", 0.012, 0.030, (fx - 0.04, 0.020, 1.200), M["chrome"], root, axis="Z", verts=14)
        # Rotary water on/off valve knob
        cyl_axis(f"faucet_handle_{fi}", 0.018, 0.040, (fx, 0.420, 1.300), M["chrome"], root, axis="Z", verts=16)

    # 6. Overhead Curved Aerodynamic Extraction Hood (2.52 x 1.10 x 0.55 m, from Z = 1.95 to 2.50 m)
    std.rbox("curved_hood_body", (2.52, 1.10, 0.500), (0, 0.05, 2.200), mat=M["stainless"], parent=root, bev=0.012)
    # Curved front aerodynamic sweep face
    std.rbox("hood_front_curve", (2.50, 0.080, 0.250), (0, -0.470, 2.050), mat=M["stainless"], parent=root, bev=0.010, rot=(math.radians(-30), 0, 0))
    # Water-wash curtain spray manifold along rear plenum inside hood
    cyl_axis("water_curtain_manifold", 0.012, 2.400, (0, 0.450, 2.050), M["stainless"], root, axis="X", verts=16)
    # High-efficiency centrifugal baffle filters
    for bi, bx in enumerate((-1.00, -0.60, -0.20, 0.20, 0.60, 1.00)):
        std.rbox(f"wok_hood_baffle_{bi}", (0.32, 0.58, 0.035), (bx, 0.08, 2.080), mat=M["steel_brushed"], parent=root, bev=0.002, rot=(math.radians(22), 0, 0))
    # Recessed waterproof LED task light
    std.rbox("wok_hood_light", (2.30, 0.040, 0.015), (0, -0.380, 1.980), mat=M["led_warm"], parent=root)
    # Top exhaust duct spigots
    cyl_axis("wok_duct_collar_1", 0.160, 0.160, (-0.60, 0.10, 2.520), M["stainless"], root, verts=28, bev=0.003)
    cyl_axis("wok_duct_collar_2", 0.160, 0.160, (0.60, 0.10, 2.520), M["stainless"], root, verts=28, bev=0.003)

    # Plumbing & Power Ports
    p_wtr = bpy.data.objects.new("PORT_water_cold_1", None)
    p_wtr.empty_display_type = "PLAIN_AXES"
    p_wtr.location = (-0.65, 0.48, 1.25)
    std._link(p_wtr, root)

    p_drn = bpy.data.objects.new("PORT_drain_1", None)
    p_drn.empty_display_type = "PLAIN_AXES"
    p_drn.location = (0.00, 0.40, 0.15)
    std._link(p_drn, root)

    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (-1.00, 0.45, 0.35)
    std._link(p_pwr, root)

    p_gas = bpy.data.objects.new("PORT_gas_1", None)
    p_gas.empty_display_type = "PLAIN_AXES"
    p_gas.location = (0.80, 0.45, 0.35)
    std._link(p_gas, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building kitchen_line (3 variants)...")
    r_french   = build_french_suite(0.0, M)
    r_ss       = build_commercial_stainless_line(3.2, M)
    r_asian    = build_asian_wok_induction_suite(6.4, M)
    roots = [r_french, r_ss, r_asian]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total kitchen_line tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("kitchen_line", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.45)
    elapsed = time.time() - t0
    print(f"FINISHED kitchen_line: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
