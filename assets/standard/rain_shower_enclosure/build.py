"""AVITOR Standard Kit: rain_shower_enclosure (Tier 4 / Film 03: Hotel & Restaurant pack, asset #49).
Luxury commercial hotel walk-in and enclosed frameless/framed rain shower enclosure assemblies.

Variants:
  - luxury_frameless_gold: 10 mm tempered ultra-clear low-iron glass walls, heavy-duty brushed brass pivot hinges,
                           brushed brass square header stabilization bar, 1000 mm brushed brass linear trench drain,
                           recessed Calacatta marble toiletries niche with warm 3000K LED glow reveal, and exposed
                           brushed brass thermostatic shower system with Ø300 mm ultra-slim round rainhead and handheld wand.
  - industrial_black_grid: Crittall-style matte black powder-coated aluminum framing and architectural multi-pane
                           mullion grid glass screen with top-hung industrial roller sliding door, matte black linear
                           drain, dark slate backer, matte black square rainhead and thermostatic mixer, and wire basket shelf.
  - curved_walkin_minimal: Contemporary curbless walk-in frameless curved 10 mm glass screen with 90-degree smooth radius
                           splash return panel, polished chrome floor U-channel, 45-degree chrome stabilizer tie-bar,
                           flush travertine tile-insert slot drain, and flush ceiling-mounted Ø250 mm chrome rainhead.

Real dimensions:
  - Enclosure footprint: ~1200 mm (width) x 1000 mm (depth) x 2150 mm (overall height).
  - Glass height: 2050 mm.
  - Hospitality industry luxury standard (Four Seasons / Ritz-Carlton / Aman suites, Dornbracht / Kohler / Hansgrohe specs).

Origin: (0, 0, 0) at floor level against back wall (wall at Y = 0, enclosure extends into -Y, user faces +Y / front faces -Y).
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
    # Architectural Stone / Tile backdrops & bases
    m_calacatta = std._principled("marble_calacatta_shower", S("#F5F4F0"), rough=0.18, coat=0.65, noise=0.05)
    m_slate_dark = std._principled("slate_stone_shower", S("#282A2E"), rough=0.55, noise=0.08)
    m_travertine = std._principled("travertine_honed_shower", S("#D7CCA8"), rough=0.45, noise=0.06)

    # Glass types (10 mm tempered architectural shower glazing)
    m_glass_clear = std._principled("glass_clear_shower_10mm", (0.95, 0.98, 0.98), rough=0.012, trans=0.92, ior=1.52, noise=0.0)
    m_glass_crittall = std._principled("glass_crittall_10mm", (0.93, 0.96, 0.96), rough=0.015, trans=0.90, ior=1.52, noise=0.0)

    # Metals & Hardware
    m_brass = std._principled("brass_satin_gold_hardware", S("#D1AF5B"), rough=0.22, metal=1.0, noise=0.03)
    m_matte_black = std._principled("aluminum_matte_black_crittall", S("#191A1C"), rough=0.38, noise=0.03)
    m_chrome = std.M("chrome")
    m_stainless = std._principled("stainless_shower_drain", S("#D4D8DC"), rough=0.18, metal=1.0, noise=0.03)

    # Lighting & Details
    m_led_warm = std._principled("led_niche_warm_glow", (1.0, 0.88, 0.68), rough=0.2, emis=(1.0, 0.88, 0.68), emis_s=14.0)
    m_amber_glass = std._principled("amber_glass_bottle", S("#96511B"), rough=0.08, trans=0.82, ior=1.54)
    m_black_bottle = std._principled("black_cosmetic_bottle", S("#121314"), rough=0.25)
    m_silicone = std._principled("silicone_spray_nozzles", S("#808488"), rough=0.50)
    m_hose_metallic = std._principled("shower_hose_spiral", S("#B0B4B8"), rough=0.28, metal=0.8)

    return dict(
        calacatta=m_calacatta,
        slate_dark=m_slate_dark,
        travertine=m_travertine,
        glass_clear=m_glass_clear,
        glass_crittall=m_glass_crittall,
        brass=m_brass,
        matte_black=m_matte_black,
        chrome=m_chrome,
        stainless=m_stainless,
        led_warm=m_led_warm,
        amber_glass=m_amber_glass,
        black_bottle=m_black_bottle,
        silicone=m_silicone,
        hose_metallic=m_hose_metallic,
    )

# ---------------------------------------------------------------- Variant 1: Luxury Frameless Gold
def build_luxury_frameless_gold(x_off, M):
    root = std.root("rain_shower_enclosure__luxury_frameless_gold", loc=(x_off, 0, 0))

    # 1. Architectural Substrates: Back Wall (Calacatta) and Low-Profile Base Tray
    # Back wall slab: 1200 x 40 x 2150 mm (Y = -0.020 m, Z = 0 to 2.150 m)
    std.rbox("back_wall_calacatta", (1.200, 0.040, 2.150), (0, -0.020, 1.075), mat=M["calacatta"], parent=root, bev=0.005, seg=3)
    # Left wet return wall slab: 40 x 1000 x 2150 mm (X = -0.580 m, Y = 0 to -1.000 m)
    std.rbox("left_wall_calacatta", (0.040, 1.000, 2.150), (-0.580, -0.500, 1.075), mat=M["calacatta"], parent=root, bev=0.005, seg=3)
    # Low-profile curbless marble shower floor base: 1200 x 1000 x 30 mm (Z = 0.015 m)
    std.rbox("floor_tray_base", (1.200, 1.000, 0.030), (0, -0.500, 0.015), mat=M["calacatta"], parent=root, bev=0.004, seg=2)

    # 2. Brushed Brass Linear Trench Drain (1000 x 80 x 15 mm at Y = -0.160 m, flush with floor)
    std.rbox("linear_drain_trough", (1.000, 0.080, 0.010), (0, -0.160, 0.026), mat=M["brass"], parent=root, bev=0.002)
    # Precision laser-cut linear grate slots
    for sx in range(-8, 9):
        std.rbox(f"drain_slot_{sx}", (0.040, 0.010, 0.004), (sx * 0.055, -0.160, 0.031), mat=M["brass"], parent=root)

    # 3. Recessed Shampoo Niche with Warm 3000K LED Glow Reveal (at X = 0.180 m, Z = 1.300 m)
    # Outer frame flange in brushed brass: 540 x 320 x 80 mm recessed
    std.rbox("niche_backer", (0.500, 0.030, 0.300), (0.180, -0.015, 1.300), mat=M["calacatta"], parent=root, bev=0.002)
    # Brushed brass perimeter casing trim
    std.rbox("niche_trim_top", (0.540, 0.040, 0.010), (0.180, -0.025, 1.455), mat=M["brass"], parent=root, bev=0.001)
    std.rbox("niche_trim_bottom", (0.540, 0.040, 0.010), (0.180, -0.025, 1.145), mat=M["brass"], parent=root, bev=0.001)
    std.rbox("niche_trim_L", (0.010, 0.040, 0.320), (-0.085, -0.025, 1.300), mat=M["brass"], parent=root, bev=0.001)
    std.rbox("niche_trim_R", (0.010, 0.040, 0.320), (0.445, -0.025, 1.300), mat=M["brass"], parent=root, bev=0.001)
    # Concealed warm LED glow strip under top trim
    std.rbox("niche_led_strip", (0.480, 0.010, 0.006), (0.180, -0.020, 1.448), mat=M["led_warm"], parent=root)

    # Luxury Amber Glass Toiletries Bottles resting in niche
    for bx, b_name in ((0.060, "shampoo"), (0.180, "conditioner"), (0.300, "bodywash")):
        # Amber bottle body
        cyl_axis(f"bottle_body_{b_name}", 0.028, 0.120, (bx, -0.025, 1.210), M["amber_glass"], root, axis="Z", verts=20, bev=0.004)
        # Brass dispenser pump neck & spout
        cyl_axis(f"bottle_neck_{b_name}", 0.010, 0.025, (bx, -0.025, 1.280), M["brass"], root, axis="Z", verts=16)
        cyl_axis(f"bottle_spout_{b_name}", 0.004, 0.035, (bx, -0.035, 1.295), M["brass"], root, axis="Y", verts=12)

    # 4. Frameless 10 mm Tempered Glass Enclosure
    # Right Side Fixed Glass Return Panel: 10 mm thick x 960 mm deep x 2050 mm high (X = 0.585 m, Y = -0.040 to -1.000 m)
    std.rbox("glass_panel_right_fixed", (0.010, 0.960, 2.050), (0.585, -0.520, 1.055), mat=M["glass_clear"], parent=root, bev=0.002)

    # Brushed Brass Wall Clamps & Floor Clamps for fixed right glass
    for cy in (-0.150, -0.550, -0.900):
        # Floor clamp
        std.rbox(f"floor_clamp_{cy}", (0.026, 0.045, 0.025), (0.585, cy, 0.042), mat=M["brass"], parent=root, bev=0.002)
    for cz in (0.350, 1.200, 1.900):
        # Back wall clamp
        std.rbox(f"wall_clamp_{cz}", (0.026, 0.045, 0.040), (0.585, -0.045, cz), mat=M["brass"], parent=root, bev=0.002)

    # Front Return Fixed Glass Nib (X = 0.585 to 0.400 m, Y = -0.995 m, height 2050 mm)
    std.rbox("glass_panel_front_nib", (0.185, 0.010, 2.050), (0.492, -0.995, 1.055), mat=M["glass_clear"], parent=root, bev=0.002)
    # Corner 90-degree brass clamp
    std.rbox("corner_glass_clamp_top", (0.035, 0.035, 0.040), (0.585, -0.995, 1.950), mat=M["brass"], parent=root, bev=0.002)

    # Front Pivot Glass Door (Width 680 mm x 10 mm x 2040 mm, X = -0.280 to +0.400 m, Y = -0.995 m)
    std.rbox("glass_door_pivot", (0.680, 0.010, 2.040), (0.060, -0.995, 1.050), mat=M["glass_clear"], parent=root, bev=0.002)

    # Heavy-duty Brushed Brass Top & Bottom Pivot Hinges at X = 0.380 m
    for pz, p_name in ((0.040, "bottom"), (2.060, "top")):
        std.rbox(f"pivot_hinge_{p_name}", (0.050, 0.035, 0.045), (0.380, -0.995, pz), mat=M["brass"], parent=root, bev=0.003)

    # Modern Minimalist Brushed Brass Door Handle (450 mm vertical cylinder with standoff posts at X = -0.220 m)
    cyl_axis("door_handle_vertical_rod", 0.011, 0.450, (-0.220, -1.025, 1.050), M["brass"], root, axis="Z", verts=20, bev=0.002)
    for hy in (0.900, 1.200):
        cyl_axis(f"door_handle_post_{hy}", 0.008, 0.025, (-0.220, -1.008, hy), M["brass"], root, axis="Y", verts=16)

    # Overhead Brushed Brass Square Stabilization Header Bar (20 x 20 mm tube at Z = 2.080 m across front & side)
    std.rbox("header_stabilizer_front", (1.160, 0.020, 0.020), (0.000, -0.995, 2.080), mat=M["brass"], parent=root, bev=0.002)
    std.rbox("header_stabilizer_side", (0.020, 0.980, 0.020), (0.585, -0.500, 2.080), mat=M["brass"], parent=root, bev=0.002)

    # 5. Exposed Luxury Brushed Brass Thermostatic Rain Shower System (at X = -0.220 m, Y = -0.040 m)
    # Dual-knob thermostatic mixer trim plate (Z = 1.050 m)
    std.rbox("thermo_valve_plate", (0.120, 0.010, 0.260), (-0.220, -0.045, 1.050), mat=M["brass"], parent=root, bev=0.002)
    cyl_axis("thermo_knob_top", 0.022, 0.035, (-0.220, -0.065, 1.120), M["brass"], root, axis="Y", verts=24, bev=0.002)
    cyl_axis("thermo_knob_bottom", 0.022, 0.035, (-0.220, -0.065, 0.980), M["brass"], root, axis="Y", verts=24, bev=0.002)

    # Vertical brass riser pipe rising to Z = 2.140 m
    cyl_axis("shower_riser_pipe", 0.012, 1.050, (-0.220, -0.075, 1.600), M["brass"], root, axis="Z", verts=20)
    # Horizontal overhead shower arm (420 mm reach forward into -Y)
    cyl_axis("shower_overhead_arm", 0.012, 0.420, (-0.220, -0.285, 2.140), M["brass"], root, axis="Y", verts=20)

    # Ultra-slim Ø300 mm brushed brass rain showerhead
    cyl_axis("rainhead_disc", 0.150, 0.008, (-0.220, -0.495, 2.120), M["brass"], root, axis="Z", verts=36, bev=0.001)
    # Swivel ball joint collar
    cyl_axis("rainhead_swivel_ball", 0.016, 0.020, (-0.220, -0.495, 2.132), M["brass"], root, axis="Z", verts=20)
    # Matrix of silicone spray nozzles on underside
    for rx in (-0.090, 0.0, 0.090):
        for ry in (-0.090, 0.0, 0.090):
            cyl_axis(f"nozzle_{rx}_{ry}", 0.0025, 0.004, (-0.220 + rx, -0.495 + ry, 2.114), M["silicone"], root, axis="Z", verts=8)

    # Handheld wand docked on wall slider bracket
    cyl_axis("handheld_wand_bracket", 0.018, 0.040, (-0.360, -0.060, 1.100), M["brass"], root, axis="Y", verts=16)
    cyl_axis("handheld_wand_body", 0.012, 0.200, (-0.360, -0.080, 1.140), M["brass"], root, axis="Z", verts=20, bev=0.002)
    # Spiral flexible hose hanging from valve to wand
    cyl_axis("handheld_hose_drape", 0.007, 0.550, (-0.290, -0.075, 0.850), M["hose_metallic"], root, axis="Z", verts=16)

    # Ports
    for pname, px in (("PORT_water_cold", -0.260), ("PORT_water_hot", -0.180)):
        p = bpy.data.objects.new(pname, None)
        p.empty_display_type = "PLAIN_AXES"
        p.location = (px, 0.0, 1.050)
        std._link(p, root)

    p_drn = bpy.data.objects.new("PORT_drain", None)
    p_drn.empty_display_type = "PLAIN_AXES"
    p_drn.location = (0, -0.160, 0.0)
    std._link(p_drn, root)

    return root

# ---------------------------------------------------------------- Variant 2: Industrial Black Grid
def build_industrial_black_grid(x_off, M):
    root = std.root("rain_shower_enclosure__industrial_black_grid", loc=(x_off, 0, 0))

    # 1. Architectural Substrates: Charcoal Dark Slate Wall & Floor Tray
    std.rbox("back_wall_slate", (1.200, 0.040, 2.150), (0, -0.020, 1.075), mat=M["slate_dark"], parent=root, bev=0.005, seg=3)
    std.rbox("left_wall_slate", (0.040, 1.000, 2.150), (-0.580, -0.500, 1.075), mat=M["slate_dark"], parent=root, bev=0.005, seg=3)
    std.rbox("floor_tray_slate", (1.200, 1.000, 0.030), (0, -0.500, 0.015), mat=M["slate_dark"], parent=root, bev=0.004, seg=2)

    # Matte black linear trench drain (1000 x 80 x 15 mm)
    std.rbox("linear_drain_black", (1.000, 0.080, 0.010), (0, -0.160, 0.026), mat=M["matte_black"], parent=root, bev=0.002)
    for sx in range(-7, 8):
        std.rbox(f"drain_slot_blk_{sx}", (0.045, 0.012, 0.004), (sx * 0.065, -0.160, 0.031), mat=M["matte_black"], parent=root)

    # 2. Right Fixed Crittall-Style Multi-Pane Grid Screen (1000 x 2050 mm at X = 0.585 m)
    # Clear glass pane sheet (10 mm thick)
    std.rbox("grid_glass_fixed_right", (0.010, 0.960, 2.050), (0.585, -0.520, 1.055), mat=M["glass_crittall"], parent=root, bev=0.002)

    # Matte black aluminum perimeter framing (25 x 25 mm profile)
    std.rbox("grid_frame_R_top", (0.025, 0.960, 0.025), (0.585, -0.520, 2.068), mat=M["matte_black"], parent=root, bev=0.001)
    std.rbox("grid_frame_R_bot", (0.025, 0.960, 0.025), (0.585, -0.520, 0.042), mat=M["matte_black"], parent=root, bev=0.001)
    std.rbox("grid_frame_R_back", (0.025, 0.025, 2.050), (0.585, -0.052, 1.055), mat=M["matte_black"], parent=root, bev=0.001)
    std.rbox("grid_frame_R_front", (0.025, 0.025, 2.050), (0.585, -0.988, 1.055), mat=M["matte_black"], parent=root, bev=0.001)

    # 3 Horizontal dividing mullions across the fixed side screen
    for my in (0.550, 1.050, 1.550):
        std.rbox(f"grid_mullion_R_{my}", (0.020, 0.940, 0.018), (0.585, -0.520, my), mat=M["matte_black"], parent=root, bev=0.001)

    # 3. Top Overhead Industrial Roller Rail System across front (at Z = 2.110 m, Y = -0.995 m)
    # Heavy tubular matte black steel rail (Ø32 mm, length 1180 mm)
    cyl_axis("top_roller_rail", 0.016, 1.180, (0.000, -0.995, 2.110), M["matte_black"], root, axis="X", verts=24, bev=0.002)
    # Wall/side rail mounting end flanges
    for fx in (-0.570, 0.570):
        std.rbox(f"rail_mount_flange_{fx}", (0.020, 0.050, 0.060), (fx, -0.995, 2.110), mat=M["matte_black"], parent=root, bev=0.002)

    # 4. Sliding Industrial Crittall Grid Glass Door (Width 640 mm x 2030 mm, X = -0.260 to +0.380 m)
    # Positioned slightly proud at Y = -0.965 m to clear fixed panels
    std.rbox("sliding_door_glass", (0.640, 0.010, 2.010), (0.060, -0.965, 1.035), mat=M["glass_crittall"], parent=root, bev=0.002)
    # Door outer aluminum perimeter frame (24 x 24 mm)
    std.rbox("sliding_door_frame_top", (0.640, 0.024, 0.024), (0.060, -0.965, 2.030), mat=M["matte_black"], parent=root, bev=0.001)
    std.rbox("sliding_door_frame_bot", (0.640, 0.024, 0.024), (0.060, -0.965, 0.042), mat=M["matte_black"], parent=root, bev=0.001)
    std.rbox("sliding_door_frame_L", (0.024, 0.024, 2.010), (-0.248, -0.965, 1.035), mat=M["matte_black"], parent=root, bev=0.001)
    std.rbox("sliding_door_frame_R", (0.024, 0.024, 2.010), (0.368, -0.965, 1.035), mat=M["matte_black"], parent=root, bev=0.001)

    # 3 Horizontal dividing grid mullions on door
    for dy in (0.550, 1.050, 1.550):
        std.rbox(f"door_mullion_H_{dy}", (0.610, 0.018, 0.016), (0.060, -0.965, dy), mat=M["matte_black"], parent=root, bev=0.001)
    # 1 Vertical dividing grid mullion on door
    std.rbox("door_mullion_V", (0.016, 0.018, 1.980), (0.060, -0.965, 1.035), mat=M["matte_black"], parent=root, bev=0.001)

    # Twin Top Exposed Industrial Roller Wheel Assemblies (Ø70 mm wheels riding on rail)
    for wx in (-0.140, 0.260):
        # Wheel disc (Z = 2.110 m, rolling on top rail)
        cyl_axis(f"roller_wheel_{wx}", 0.035, 0.014, (wx, -0.965, 2.110), M["matte_black"], root, axis="Y", verts=28, bev=0.002)
        # Hanger bracket strap connecting wheel hub to top door frame
        std.rbox(f"roller_hanger_strap_{wx}", (0.032, 0.010, 0.090), (wx, -0.950, 2.065), mat=M["matte_black"], parent=root, bev=0.002)
        # Axle bolt cap
        cyl_axis(f"roller_axle_bolt_{wx}", 0.008, 0.022, (wx, -0.965, 2.110), M["stainless"], root, axis="Y", verts=16)

    # Industrial Matte Black Square Ladder Door Pull Handle (600 mm tall)
    std.rbox("industrial_door_handle_rod", (0.018, 0.018, 0.600), (-0.210, -0.995, 1.050), mat=M["matte_black"], parent=root, bev=0.002)
    for hy in (0.800, 1.300):
        std.rbox(f"handle_standoff_{hy}", (0.018, 0.025, 0.018), (-0.210, -0.978, hy), mat=M["matte_black"], parent=root, bev=0.001)

    # 5. Matte Black Square Rain Shower System
    # Square thermostatic valve plate: 140 x 140 x 10 mm at Z = 1.050 m
    std.rbox("square_valve_plate", (0.140, 0.010, 0.140), (-0.200, -0.045, 1.050), mat=M["matte_black"], parent=root, bev=0.002)
    cyl_axis("square_valve_knob", 0.025, 0.030, (-0.200, -0.062, 1.050), M["matte_black"], root, axis="Y", verts=24, bev=0.002)

    # Slim square shower column (30 x 15 mm) extending up to Z = 2.150 m
    std.rbox("square_shower_column", (0.030, 0.015, 1.080), (-0.200, -0.060, 1.610), mat=M["matte_black"], parent=root, bev=0.002)
    std.rbox("square_overhead_arm", (0.030, 0.420, 0.015), (-0.200, -0.270, 2.142), mat=M["matte_black"], parent=root, bev=0.002)

    # Overhead 250 x 250 x 8 mm square ultra-slim rainhead
    std.rbox("square_rainhead_plate", (0.250, 0.250, 0.008), (-0.200, -0.480, 2.135), mat=M["matte_black"], parent=root, bev=0.002)
    for rx in (-0.080, 0.0, 0.080):
        for ry in (-0.080, 0.0, 0.080):
            cyl_axis(f"nozzle_blk_{rx}_{ry}", 0.0025, 0.004, (-0.200 + rx, -0.480 + ry, 2.128), M["silicone"], root, axis="Z", verts=8)

    # Industrial Wire Basket Shampoo Shelf (at X = 0.200 m, Z = 1.250 m)
    std.rbox("wire_shelf_base", (0.320, 0.120, 0.006), (0.200, -0.100, 1.240), mat=M["matte_black"], parent=root, bev=0.001)
    std.rbox("wire_shelf_rail_F", (0.320, 0.006, 0.050), (0.200, -0.157, 1.265), mat=M["matte_black"], parent=root, bev=0.001)
    for bx, bname in ((0.140, "b1"), (0.250, "b2")):
        cyl_axis(f"black_toiletry_{bname}", 0.026, 0.130, (bx, -0.100, 1.305), M["black_bottle"], root, axis="Z", verts=20, bev=0.003)

    return root

# ---------------------------------------------------------------- Variant 3: Curved Walk-In Minimal
def build_curved_walkin_minimal(x_off, M):
    root = std.root("rain_shower_enclosure__curved_walkin_minimal", loc=(x_off, 0, 0))

    # 1. Architectural Substrates: Warm Honed Travertine Wall & Curbless Wet-Floor
    std.rbox("back_wall_travertine", (1.200, 0.040, 2.150), (0, -0.020, 1.075), mat=M["travertine"], parent=root, bev=0.005, seg=3)
    std.rbox("left_wall_travertine", (0.040, 1.000, 2.150), (-0.580, -0.500, 1.075), mat=M["travertine"], parent=root, bev=0.005, seg=3)
    std.rbox("floor_tray_travertine", (1.200, 1.000, 0.030), (0, -0.500, 0.015), mat=M["travertine"], parent=root, bev=0.004, seg=2)

    # Flush Tile-Insert Linear Slot Drain (almost invisible architectural detail at Y = -0.140 m)
    std.rbox("tile_drain_slot_outer", (1.000, 0.060, 0.008), (0, -0.140, 0.026), mat=M["chrome"], parent=root, bev=0.001)
    std.rbox("tile_drain_insert_stone", (0.980, 0.048, 0.006), (0, -0.140, 0.028), mat=M["travertine"], parent=root, bev=0.001)

    # 2. Minimalist Curved Frameless 10 mm Glass Walk-In Screen
    # Profile: Straight along right side (from Y = -0.100 to -0.650 m at X = 0.580 m),
    # smoothly curving 90 degrees (radius 300 mm) towards the front return splash panel (reaching X = 0.120 m, Y = -0.950 m)
    # Walk-in opening left completely open on the left side (from X = -0.580 to 0.120 m, 700 mm clear opening!).
    r_curve = 0.300
    thick = 0.010
    h_glass = 2.050
    steps = 14
    cx, cy = 0.280, -0.650

    inner_pts = []
    outer_pts = []

    # Straight side run
    for y in (-0.080, -0.650):
        outer_pts.append((0.580, y))
        inner_pts.append((0.580 - thick, y))

    # Arc curve
    for i in range(1, steps):
        ang = (math.pi / 2.0) * (i / steps)
        dx = math.cos(ang)
        dy = -math.sin(ang)
        outer_pts.append((cx + r_curve * dx, cy + r_curve * dy))
        inner_pts.append((cx + (r_curve - thick) * dx, cy + (r_curve - thick) * dy))

    # Straight front return run
    for x in (0.280, 0.120):
        outer_pts.append((x, -0.950))
        inner_pts.append((x, -0.950 + thick))

    # Build bmesh for solid curved glass
    bm = bmesh.new()
    v_bot_out = [bm.verts.new((*p, 0.030)) for p in outer_pts]
    v_bot_in  = [bm.verts.new((*p, 0.030)) for p in inner_pts]
    v_top_out = [bm.verts.new((*p, 0.030 + h_glass)) for p in outer_pts]
    v_top_in  = [bm.verts.new((*p, 0.030 + h_glass)) for p in inner_pts]

    num_pts = len(outer_pts)
    for i in range(num_pts - 1):
        bm.faces.new((v_bot_out[i], v_bot_out[i+1], v_top_out[i+1], v_top_out[i]))
        bm.faces.new((v_bot_in[i+1], v_bot_in[i], v_top_in[i], v_top_in[i+1]))
        bm.faces.new((v_top_out[i], v_top_out[i+1], v_top_in[i+1], v_top_in[i]))
        bm.faces.new((v_bot_out[i+1], v_bot_out[i], v_bot_in[i], v_bot_in[i+1]))

    # End caps
    bm.faces.new((v_bot_in[0], v_bot_out[0], v_top_out[0], v_top_in[0]))
    bm.faces.new((v_bot_out[-1], v_bot_in[-1], v_top_in[-1], v_top_out[-1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    g_mesh = bpy.data.meshes.new("curved_glass_mesh")
    bm.to_mesh(g_mesh)
    bm.free()

    g_obj = bpy.data.objects.new("curved_walkin_glass_panel", g_mesh)
    g_obj.data.materials.append(M["glass_clear"])
    std._link(g_obj, root)

    # Slim Polished Chrome Floor U-Channel (16 x 16 mm profile tracking the glass base)
    bm_u = bmesh.new()
    u_w = 0.016
    u_h = 0.016
    u_bot_out = [bm_u.verts.new((p[0] + 0.003, p[1] - 0.003, 0.025)) for p in outer_pts]
    u_bot_in  = [bm_u.verts.new((p[0] - 0.003, p[1] + 0.003, 0.025)) for p in inner_pts]
    u_top_out = [bm_u.verts.new((p[0] + 0.003, p[1] - 0.003, 0.025 + u_h)) for p in outer_pts]
    u_top_in  = [bm_u.verts.new((p[0] - 0.003, p[1] + 0.003, 0.025 + u_h)) for p in inner_pts]

    for i in range(num_pts - 1):
        bm_u.faces.new((u_bot_out[i], u_bot_out[i+1], u_top_out[i+1], u_top_out[i]))
        bm_u.faces.new((u_bot_in[i+1], u_bot_in[i], u_top_in[i], u_top_in[i+1]))
        bm_u.faces.new((u_top_out[i], u_top_out[i+1], u_top_in[i+1], u_top_in[i]))
        bm_u.faces.new((u_bot_out[i+1], u_bot_out[i], u_bot_in[i], u_bot_in[i+1]))

    bm_u.faces.new((u_bot_in[0], u_bot_out[0], u_top_out[0], u_top_in[0]))
    bm_u.faces.new((u_bot_out[-1], u_bot_in[-1], u_top_in[-1], u_top_out[-1]))

    bmesh.ops.recalc_face_normals(bm_u, faces=bm_u.faces)
    u_mesh = bpy.data.meshes.new("chrome_uchannel_mesh")
    bm_u.to_mesh(u_mesh)
    bm_u.free()

    u_obj = bpy.data.objects.new("chrome_floor_uchannel", u_mesh)
    u_obj.data.materials.append(M["chrome"])
    std._link(u_obj, root)

    # Polished Chrome 45-degree Diagonal Wall Stabilizer Bar (Ø20 mm tube at Z = 2.050 m)
    # Anchors the curved corner to the back wall
    cyl_axis("chrome_stabilizer_tie_rod", 0.010, 0.580, (0.420, -0.420, 2.050), M["chrome"], root,
             rot=(0, math.pi / 2, math.radians(-50)), verts=20, bev=0.002)
    # Glass clamp collar on tie rod
    std.rbox("stabilizer_glass_clamp", (0.035, 0.035, 0.035), (0.540, -0.680, 2.050), mat=M["chrome"], parent=root, bev=0.002)

    # 3. Contemporary Minimalist Polished Chrome Shower Fixture
    # Flush ceiling-mounted chrome drop arm with Ø250 mm slim rainhead (centered at X = -0.150 m, Y = -0.500 m)
    cyl_axis("ceiling_drop_pipe", 0.012, 0.180, (-0.150, -0.500, 2.150), M["chrome"], root, axis="Z", verts=20)
    cyl_axis("ceiling_flange", 0.035, 0.008, (-0.150, -0.500, 2.235), M["chrome"], root, axis="Z", verts=24, bev=0.001)
    cyl_axis("rainhead_chrome_disc", 0.125, 0.007, (-0.150, -0.500, 2.060), M["chrome"], root, axis="Z", verts=36, bev=0.001)

    # Underside silicone nozzles
    for rx in (-0.070, 0.0, 0.070):
        for ry in (-0.070, 0.0, 0.070):
            cyl_axis(f"nozzle_ch_{rx}_{ry}", 0.0025, 0.004, (-0.150 + rx, -0.500 + ry, 2.055), M["silicone"], root, axis="Z", verts=8)

    # Wall-mounted minimalist round single-lever mixer escutcheon (Ø140 mm at Z = 1.050 m)
    cyl_axis("mixer_round_plate", 0.070, 0.008, (-0.150, -0.044, 1.050), M["chrome"], root, axis="Y", verts=32, bev=0.002)
    cyl_axis("mixer_single_lever", 0.014, 0.090, (-0.150, -0.065, 1.050), M["chrome"], root, axis="Z", verts=20, bev=0.002)

    # Minimalist floating tempered glass & chrome shampoo shelf (400 x 120 x 8 mm at Z = 1.250 m)
    std.rbox("glass_floating_shelf", (0.400, 0.120, 0.008), (0.220, -0.090, 1.250), mat=M["glass_clear"], parent=root, bev=0.001)
    for sx in (0.060, 0.380):
        std.rbox(f"shelf_chrome_bracket_{sx}", (0.020, 0.050, 0.030), (sx, -0.055, 1.250), mat=M["chrome"], parent=root, bev=0.002)
    cyl_axis("travertine_pump_bottle", 0.025, 0.110, (0.220, -0.090, 1.305), M["amber_glass"], root, axis="Z", verts=20, bev=0.003)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building rain_shower_enclosure (3 variants)...")
    r_gold = build_luxury_frameless_gold(0.0, M)
    r_grid = build_industrial_black_grid(1.8, M)
    r_walkin = build_curved_walkin_minimal(3.6, M)
    roots = [r_gold, r_grid, r_walkin]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total rain_shower_enclosure tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("rain_shower_enclosure", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.25)
    elapsed = time.time() - t0
    print(f"FINISHED rain_shower_enclosure: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
