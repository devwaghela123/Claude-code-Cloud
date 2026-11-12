"""AVITOR Standard Kit: bar_counter (Dining & Hospitality pack, asset #56).
Commercial bar front counter + corner return + commercial stainless steel underbar workstation.

Variants:
  - luxury_speakeasy: Fluted dark mahogany front bar with Verde Alpi green marble bar top, polished brass bullnose
                      edge & tubular footrail, warm 2700K LED grazing cove, and commercial stainless underbar cocktail station.
  - modern_monolithic: Venetian white terrazzo monolith front counter with seamless waterfall corner return,
                       inset foot channel, linear halo LED strip, and brushed stainless worktop with glass rinsers.
  - industrial_zinc: Hand-hammered weathered French zinc bar top with rolled rim and perimeter rivets, horizontal
                     reclaimed barnwood planks banded with blackened steel straps, and modular stainless bar station.

Real dimensions:
  - luxury_speakeasy: 3200 x 1350 x 1120 mm (bar top H 1120 mm, worktop H 900 mm, footrail H 180 mm).
  - modern_monolithic: 3100 x 1300 x 1120 mm.
  - industrial_zinc: 3250 x 1400 x 1120 mm.
  - Standards: Perlick Commercial Bar Systems, Glastender Underbar, Krowne Architectural Bars, BIFMA / ADA.

Origin: (0, 0, 0) at front counter floor centre. Front faces -Y (guests and footrail face -Y, bartender at +Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=32, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def mats():
    S = std._srgb
    # Speakeasy
    m_verde_alpi = std._principled("marble_verde_alpi", S("#113224"), rough=0.10, coat=0.90, noise=0.08)
    m_mahogany = std._principled("wood_mahogany_fluted", S("#321810"), rough=0.38, noise=0.06)
    m_brass_mirror = std._principled("brass_polished_mirror", S("#D4B056"), rough=0.12, metal=1.0, noise=0.02)
    m_led_warm = std._principled("led_cove_warm_2700k", (1.0, 0.88, 0.65), rough=0.2, emis=(1.0, 0.85, 0.58), emis_s=12.0)

    # Modern
    m_terrazzo = std._principled("terrazzo_venetian_white", S("#ECEAE4"), rough=0.14, coat=0.80, noise=0.10)
    m_led_neutral = std._principled("led_cove_neutral_3500k", (0.95, 0.95, 1.0), rough=0.2, emis=(0.95, 0.95, 1.0), emis_s=10.0)

    # Industrial
    m_zinc = std._principled("zinc_weathered_rolled", S("#767B80"), rough=0.32, metal=0.88, noise=0.10, bump=0.08)
    m_reclaimed_pine = std._principled("wood_reclaimed_barnwood", S("#5C4B3A"), rough=0.65, noise=0.12, bump=0.12)
    m_steel_strap = std._principled("steel_blackened_strap", S("#1B1C1E"), rough=0.45, metal=0.80, noise=0.05)

    # Stainless Underbar & Bar Tools
    m_stainless = std.M("stainless")
    m_steel_brushed = std.M("steel_brushed")
    m_chrome = std.M("chrome")
    m_perforated = std._principled("stainless_perforated_grid", S("#A8ACB0"), rough=0.25, metal=1.0, noise=0.08)
    m_bottle_amber = std._principled("glass_liquor_amber", S("#C87220"), rough=0.04, trans=0.85, ior=1.52)
    m_bottle_clear = std._principled("glass_liquor_clear", S("#E8F0F4"), rough=0.02, trans=0.92, ior=1.50)
    m_dark_base = std._principled("plinth_kick_dark", S("#141516"), rough=0.6)

    return dict(
        verde_alpi=m_verde_alpi,
        mahogany=m_mahogany,
        brass_mirror=m_brass_mirror,
        led_warm=m_led_warm,
        terrazzo=m_terrazzo,
        led_neutral=m_led_neutral,
        zinc=m_zinc,
        reclaimed_pine=m_reclaimed_pine,
        steel_strap=m_steel_strap,
        stainless=m_stainless,
        steel_brushed=m_steel_brushed,
        chrome=m_chrome,
        perforated=m_perforated,
        bottle_amber=m_bottle_amber,
        bottle_clear=m_bottle_clear,
        dark_base=m_dark_base,
    )

def add_speed_rail_bottles(name, loc, num, M, parent):
    """Row of assorted liquor bottles sitting in stainless speed rail."""
    for bi in range(num):
        bx = loc[0] - (num - 1) * 0.045 + bi * 0.090
        bmat = M["bottle_amber"] if bi % 2 == 0 else M["bottle_clear"]
        # Bottle body
        cyl_axis(f"{name}_bottle_{bi}", 0.038, 0.220, (bx, loc[1], loc[2] + 0.110), mat=bmat, parent=parent, axis="Z", verts=16, bev=0.004)
        # Bottle neck & pour spout
        cyl_axis(f"{name}_neck_{bi}", 0.014, 0.080, (bx, loc[1], loc[2] + 0.260), mat=bmat, parent=parent, axis="Z", verts=12)
        cyl_axis(f"{name}_spout_{bi}", 0.005, 0.035, (bx, loc[1], loc[2] + 0.315), mat=M["chrome"], parent=parent, axis="Z", verts=8)

# ---------------------------------------------------------------- Variant 1: Luxury Speakeasy
def build_luxury_speakeasy(x_off, M):
    root = std.root("bar_counter__luxury_speakeasy", loc=(x_off, 0, 0))

    # Bar Dimensions: Main run 3000 mm along X (X = -1.500 to 1.500 m).
    # Corner Return on Left (-X): 1200 mm run along +Y (Y = -0.300 to 0.900 m).
    # Die wall thickness: 120 mm. Front face at Y = -0.300 m. Overhang reaches Y = -0.520 m.

    # 1. Dark Recessed Plinth Kick Base (Z = 0.0 to 0.100 m)
    std.rbox("plinth_main", (3.000, 0.120, 0.100), (0, -0.240, 0.050), mat=M["dark_base"], parent=root)
    std.rbox("plinth_return", (0.120, 1.140, 0.100), (-1.440, 0.390, 0.050), mat=M["dark_base"], parent=root)

    # 2. Fluted Dark American Mahogany Front Die Wall (Z = 0.100 to 1.060 m)
    # Main front die panel
    std.rbox("die_wall_core_main", (2.960, 0.080, 0.960), (0.020, -0.260, 0.580), mat=M["mahogany"], parent=root, bev=0.004)
    # Return die panel
    std.rbox("die_wall_core_return", (0.080, 1.100, 0.960), (-1.460, 0.370, 0.580), mat=M["mahogany"], parent=root, bev=0.004)
    # Tambour / Fluted vertical wood relief slats on front face (Y = -0.305 m)
    for si in range(32):
        sx = -1.380 + si * 0.090
        std.rbox(f"mahogany_slat_{si}", (0.045, 0.015, 0.940), (sx, -0.305, 0.580), mat=M["mahogany"], parent=root, bev=0.004)
    # Fluted slats on outer left return face (X = -1.505 m)
    for ri in range(12):
        ry = -0.180 + ri * 0.090
        std.rbox(f"mahogany_slat_ret_{ri}", (0.015, 0.045, 0.940), (-1.505, ry, 0.580), mat=M["mahogany"], parent=root, bev=0.004)

    # Solid Mahogany Lower Molding & Upper Rail
    std.rbox("mahogany_base_rail", (3.040, 0.040, 0.060), (0.020, -0.315, 0.130), mat=M["mahogany"], parent=root, bev=0.006)
    std.rbox("mahogany_top_rail",  (3.040, 0.040, 0.060), (0.020, -0.315, 1.030), mat=M["mahogany"], parent=root, bev=0.006)

    # 3. Concealed LED Cove Lighting Grazing Down Fluted Mahogany (Z = 1.060 m, under bar top)
    std.rbox("led_cove_strip_main", (2.960, 0.015, 0.015), (0.020, -0.330, 1.055), mat=M["led_warm"], parent=root)
    std.rbox("led_cove_strip_ret",  (0.015, 1.120, 0.015), (-1.530, 0.370, 1.055), mat=M["led_warm"], parent=root)

    # 4. Polished Verde Alpi Green Italian Marble Bar Top (Z = 1.060 to 1.120 m, thickness 60 mm with bullnose)
    # Main Bar Slab (3160 x 580 x 50 mm, overhangs 220 mm to Y = -0.520 m)
    std.rbox("marble_top_main", (3.120, 0.560, 0.050), (0.040, -0.240, 1.085), mat=M["verde_alpi"], parent=root, bev=0.006, seg=3)
    # Left Corner Return Slab (560 x 1200 x 50 mm)
    std.rbox("marble_top_return", (0.560, 1.120, 0.050), (-1.240, 0.380, 1.085), mat=M["verde_alpi"], parent=root, bev=0.006, seg=3)
    # Polished Brass Bullnose Edge Trim Band (runs full perimeter of guest overhang)
    std.rbox("brass_edge_trim_front", (3.140, 0.018, 0.055), (0.040, -0.525, 1.085), mat=M["brass_mirror"], parent=root, bev=0.004)
    std.rbox("brass_edge_trim_left",  (0.018, 1.480, 0.055), (-1.525, 0.210, 1.085), mat=M["brass_mirror"], parent=root, bev=0.004)

    # 5. Heavy Polished Brass Tubular Footrail (Ø50 mm, Z = 0.180 m, mounted 180 mm out from die wall)
    # Main front footrail pipe
    cyl_axis("brass_footrail_pipe", 0.025, 2.800, (0.050, -0.460, 0.180), mat=M["brass_mirror"], parent=root, axis="X", verts=24)
    # Left return footrail pipe
    cyl_axis("brass_footrail_ret",  0.025, 1.050, (-1.640, 0.380, 0.180), mat=M["brass_mirror"], parent=root, axis="Y", verts=24)
    # Footrail 90° elbow connection
    cyl_axis("brass_footrail_elbow", 0.027, 0.050, (-1.350, -0.460, 0.180), mat=M["brass_mirror"], parent=root, axis="Z", verts=20)
    # 5 Cast Brass Scrolled Stanchion Mounting Brackets (Wall/Floor mount)
    for bx in (-0.950, -0.300, 0.350, 1.000):
        # Vertical floor post
        cyl_axis(f"footrail_floor_bracket_{bx}", 0.015, 0.180, (bx, -0.460, 0.090), mat=M["brass_mirror"], parent=root, axis="Z", verts=16)
        # Horizontal wall tie
        cyl_axis(f"footrail_wall_tie_{bx}", 0.012, 0.160, (bx, -0.380, 0.180), mat=M["brass_mirror"], parent=root, axis="Y", verts=12)

    # 6. Commercial 304 Stainless Steel Underbar Workstation (Behind die wall: Y = 0.040 to 0.600 m, Z = 0.0 to 0.900 m)
    # Underbar Modular Stainless Cabinet Body (2400 x 560 x 860 mm)
    std.rbox("underbar_cabinet", (2.360, 0.540, 0.860), (0.350, 0.310, 0.450), mat=M["stainless"], parent=root, bev=0.005, seg=3)
    # Stainless Steel Backsplash (Height 100 mm at Y = 0.040 m, against die wall)
    std.rbox("underbar_backsplash", (2.360, 0.020, 0.100), (0.350, 0.050, 0.930), mat=M["stainless"], parent=root, bev=0.002)

    # Cocktail Ice Well / Bin (Insulated central chest with sliding dual stainless lids)
    std.rbox("ice_bin_recess", (0.750, 0.440, 0.320), (0.000, 0.310, 0.720), mat=M["steel_brushed"], parent=root, bev=0.004)
    std.rbox("ice_bin_sliding_lid_l", (0.370, 0.430, 0.015), (-0.180, 0.310, 0.885), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("ice_bin_sliding_lid_r", (0.370, 0.430, 0.015), ( 0.180, 0.310, 0.890), mat=M["stainless"], parent=root, bev=0.002)

    # Sunken Perforated Drip Drain Tray (for cocktail shaker prep)
    std.rbox("cocktail_drip_tray", (0.550, 0.220, 0.025), (0.750, 0.240, 0.875), mat=M["perforated"], parent=root, bev=0.002)
    # Star Glass Rinser
    cyl_axis("glass_rinser_star", 0.065, 0.010, (1.150, 0.240, 0.885), mat=M["chrome"], parent=root, axis="Z", verts=16)

    # Double-Tier Front Bottle Speed Rail (Mounted on bartender side at Y = 0.590 m, Z = 0.580 to 0.820 m)
    std.rbox("speed_rail_shelf_1", (1.200, 0.140, 0.160), (0.300, 0.650, 0.740), mat=M["stainless"], parent=root, bev=0.004)
    std.rbox("speed_rail_shelf_2", (1.200, 0.140, 0.160), (0.300, 0.650, 0.540), mat=M["stainless"], parent=root, bev=0.004)
    # Assorted Liquor Bottles in Speed Rail
    add_speed_rail_bottles("speed_bottles_upper", (0.300, 0.650, 0.740), 10, M, root)

    # Underbar Prep Sink with Gooseneck Swivel Faucet (X = 1.300 m)
    std.rbox("underbar_sink_basin", (0.320, 0.360, 0.240), (1.300, 0.360, 0.750), mat=M["steel_brushed"], parent=root, bev=0.004)
    # Chrome Gooseneck Faucet
    cyl_axis("sink_faucet_body", 0.015, 0.180, (1.300, 0.140, 0.970), mat=M["chrome"], parent=root, axis="Z", verts=16)
    std.torus("sink_faucet_gooseneck", 0.060, 0.012, (1.300, 0.200, 1.050), mat=M["chrome"], parent=root, rot=(0, math.pi/2, 0), major=20, minor=8)

    # Ports
    p_drn = bpy.data.objects.new("PORT_ice_bin_drain", None)
    p_drn.empty_display_type = "PLAIN_AXES"; p_drn.location = (0.000, 0.310, 0.540)
    std._link(p_drn, root)

    p_water = bpy.data.objects.new("PORT_water_supply", None)
    p_water.empty_display_type = "PLAIN_AXES"; p_water.location = (1.300, 0.140, 0.400)
    std._link(p_water, root)

    return root

# ---------------------------------------------------------------- Variant 2: Modern Monolithic
def build_modern_monolithic(x_off, M):
    root = std.root("bar_counter__modern_monolithic", loc=(x_off, 0, 0))

    # Seamless White Venetian Terrazzo Monolith Bar Counter
    # 1. Inset Black Plinth Base Channel (Z = 0.0 to 0.120 m, recessed 100 mm for toe space)
    std.rbox("mono_kick_channel", (2.900, 0.140, 0.100), (0, -0.220, 0.050), mat=M["dark_base"], parent=root)
    std.rbox("mono_kick_ret",     (0.140, 1.060, 0.100), (-1.380, 0.360, 0.050), mat=M["dark_base"], parent=root)

    # 2. Monolithic Terrazzo Front Die Wall & Waterfall End (Z = 0.100 to 1.060 m)
    std.rbox("terrazzo_front_monolith", (2.860, 0.120, 0.960), (0.040, -0.280, 0.580), mat=M["terrazzo"], parent=root, bev=0.008, seg=3)
    # Right-End Seamless Waterfall Return Leg (X = 1.480 m)
    std.rbox("terrazzo_waterfall_end", (0.120, 0.600, 1.080), (1.480, -0.040, 0.540), mat=M["terrazzo"], parent=root, bev=0.008, seg=3)
    # Left Return Wall
    std.rbox("terrazzo_return_wall",   (0.120, 1.120, 0.960), (-1.400, 0.360, 0.580), mat=M["terrazzo"], parent=root, bev=0.008, seg=3)

    # 3. Terrazzo Monolith Bar Top with Sharp Chamfer (Z = 1.060 to 1.120 m, 60 mm thick)
    std.rbox("terrazzo_bar_top_main", (3.040, 0.580, 0.060), (0.020, -0.250, 1.090), mat=M["terrazzo"], parent=root, bev=0.006, seg=3)
    std.rbox("terrazzo_bar_top_ret",  (0.580, 1.120, 0.060), (-1.210, 0.360, 1.090), mat=M["terrazzo"], parent=root, bev=0.006, seg=3)

    # Integrated Modern Linear Halo LED Cove (Neutral 3500K glowing along underside of guest counter)
    std.rbox("mono_led_halo_main", (2.900, 0.016, 0.016), (0.020, -0.420, 1.055), mat=M["led_neutral"], parent=root)
    std.rbox("mono_led_halo_ret",  (0.016, 1.100, 0.016), (-1.480, 0.360, 1.055), mat=M["led_neutral"], parent=root)

    # 4. Inset Brushed Stainless Steel Foot Channel Liner (Architectural shadow footrail)
    std.rbox("foot_channel_trim_front", (2.860, 0.012, 0.050), (0.040, -0.345, 0.160), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("foot_channel_trim_ret",   (0.012, 1.060, 0.050), (-1.465, 0.360, 0.160), mat=M["stainless"], parent=root, bev=0.002)

    # 5. High-Efficiency Commercial Stainless Underbar Cocktail Workstation
    # Seamless Brushed Stainless Countertop & Base (Worktop H 900 mm)
    std.rbox("mono_underbar_body", (2.300, 0.540, 0.860), (0.280, 0.300, 0.450), mat=M["stainless"], parent=root, bev=0.006, seg=3)
    # Dual Recessed Star Glass Rinsers
    cyl_axis("mono_rinser_1", 0.065, 0.010, (-0.250, 0.220, 0.885), mat=M["chrome"], parent=root, axis="Z", verts=16)
    cyl_axis("mono_rinser_2", 0.065, 0.010, ( 0.650, 0.220, 0.885), mat=M["chrome"], parent=root, axis="Z", verts=16)
    # Full-Length Sunken Stainless Drip Drainage Well with Perforated Grate
    std.rbox("mono_drain_well", (1.200, 0.200, 0.030), (0.200, 0.220, 0.875), mat=M["perforated"], parent=root, bev=0.002)
    # Condiment / Garnish 5-Holder Stainless Chilled Rail
    std.rbox("garnish_rail_frame", (0.500, 0.150, 0.080), (-0.600, 0.220, 0.900), mat=M["stainless"], parent=root, bev=0.003)
    for gi in range(5):
        std.rbox(f"garnish_cup_{gi}", (0.085, 0.120, 0.065), (-0.770 + gi * 0.095, 0.220, 0.900), mat=M["steel_brushed"], parent=root, bev=0.002)

    # Sliding Insulated Ice Bin (X = 0.200 m, Y = 0.420 m)
    std.rbox("mono_ice_bin_lid", (0.680, 0.260, 0.016), (0.200, 0.430, 0.885), mat=M["stainless"], parent=root, bev=0.002)

    # Speed Rail with Liquor Bottles
    std.rbox("mono_speed_rail", (1.400, 0.130, 0.160), (0.200, 0.640, 0.740), mat=M["stainless"], parent=root, bev=0.004)
    add_speed_rail_bottles("mono_bottles", (0.200, 0.640, 0.740), 12, M, root)

    # Commercial Dual Sink with Swivel Faucet
    std.rbox("mono_sink_basin1", (0.280, 0.320, 0.220), (1.050, 0.320, 0.750), mat=M["steel_brushed"], parent=root, bev=0.004)
    std.rbox("mono_sink_basin2", (0.280, 0.320, 0.220), (1.350, 0.320, 0.750), mat=M["steel_brushed"], parent=root, bev=0.004)
    cyl_axis("mono_sink_faucet", 0.014, 0.200, (1.200, 0.120, 0.980), mat=M["chrome"], parent=root, axis="Z", verts=16)

    # Ports
    p_drn = bpy.data.objects.new("PORT_rinser_drain", None)
    p_drn.empty_display_type = "PLAIN_AXES"; p_drn.location = (0.200, 0.220, 0.600)
    std._link(p_drn, root)

    return root

# ---------------------------------------------------------------- Variant 3: Industrial Zinc & Barnwood
def build_industrial_zinc(x_off, M):
    root = std.root("bar_counter__industrial_zinc", loc=(x_off, 0, 0))

    # Artisanal Craft Cocktail / Distillery Bar
    # 1. Heavy Blackened Industrial Steel Base Frame (Z = 0.0 to 0.100 m)
    std.rbox("ind_base_frame", (3.060, 0.120, 0.100), (0.030, -0.240, 0.050), mat=M["steel_strap"], parent=root, bev=0.003)
    std.rbox("ind_base_ret",   (0.120, 1.160, 0.100), (-1.440, 0.400, 0.050), mat=M["steel_strap"], parent=root, bev=0.003)

    # 2. Horizontal Reclaimed Barnwood Plank Die Wall (Z = 0.100 to 1.060 m)
    # 7 Wide horizontal rustic pine planks (135 mm wide each)
    for pi in range(7):
        pz = 0.165 + pi * 0.130
        std.rbox(f"pine_plank_main_{pi}", (3.020, 0.035, 0.125), (0.030, -0.280, pz), mat=M["reclaimed_pine"], parent=root, bev=0.005, seg=3)
        std.rbox(f"pine_plank_ret_{pi}",  (0.035, 1.120, 0.125), (-1.480, 0.380, pz), mat=M["reclaimed_pine"], parent=root, bev=0.005, seg=3)

    # Heavy Blackened Steel Cladding Tie Straps with Exposed Dome Rivets
    for bi in range(5):
        bx = -1.250 + bi * 0.620
        std.rbox(f"steel_tie_strap_{bi}", (0.045, 0.012, 0.940), (bx, -0.300, 0.580), mat=M["steel_strap"], parent=root, bev=0.002)
        # Exposed Dome Rivets on Straps
        for ri in range(5):
            rz = 0.200 + ri * 0.180
            cyl_axis(f"strap_rivet_{bi}_{ri}", 0.008, 0.010, (bx, -0.308, rz), mat=M["steel_strap"], parent=root, axis="Y", verts=12)

    # 3. Hand-Hammered Weathered French Zinc Bar Top with Rolled Edge & Perimeter Rivets
    # Main Zinc Bar Slab (3220 x 580 x 50 mm, Z = 1.060 to 1.120 m)
    std.rbox("zinc_bar_top_main", (3.200, 0.580, 0.050), (0.040, -0.240, 1.085), mat=M["zinc"], parent=root, bev=0.008, seg=3)
    # Left Return Slab (580 x 1220 x 50 mm)
    std.rbox("zinc_bar_top_ret",  (0.580, 1.160, 0.050), (-1.240, 0.390, 1.085), mat=M["zinc"], parent=root, bev=0.008, seg=3)
    # Rolled Zinc Bullnose Lip
    std.torus("zinc_rolled_lip_front", 0.018, 0.008, (0.040, -0.532, 1.085), mat=M["zinc"], parent=root, major=48, minor=8)
    # Authentic French Zinc Perimeter Rivet Line along outer edge
    for rvi in range(30):
        rvx = -1.350 + rvi * 0.095
        cyl_axis(f"zinc_rivet_{rvi}", 0.006, 0.006, (rvx, -0.518, 1.112), mat=M["zinc"], parent=root, axis="Z", verts=12)

    # 4. Heavy Industrial Blackened Pipe Footrail (Ø50 mm pipe, Z = 0.180 m)
    cyl_axis("ind_pipe_footrail", 0.025, 2.800, (0.050, -0.460, 0.180), mat=M["steel_strap"], parent=root, axis="X", verts=20)
    cyl_axis("ind_pipe_ret",      0.025, 1.050, (-1.640, 0.380, 0.180), mat=M["steel_strap"], parent=root, axis="Y", verts=20)
    # Heavy 4-Hole Industrial Floor Flanges
    for bx in (-0.900, -0.250, 0.400, 1.050):
        cyl_axis(f"ind_flange_floor_{bx}", 0.045, 0.012, (bx, -0.460, 0.006), mat=M["steel_strap"], parent=root, axis="Z", verts=16)
        cyl_axis(f"ind_post_{bx}", 0.022, 0.180, (bx, -0.460, 0.090), mat=M["steel_strap"], parent=root, axis="Z", verts=16)
        cyl_axis(f"ind_wall_tie_{bx}", 0.018, 0.160, (bx, -0.380, 0.180), mat=M["steel_strap"], parent=root, axis="Y", verts=16)

    # 5. Heavy Modular Stainless Steel Cocktail Station (Behind die wall: Y = 0.040 to 0.600 m)
    std.rbox("ind_underbar_body", (2.400, 0.540, 0.860), (0.350, 0.310, 0.450), mat=M["stainless"], parent=root, bev=0.006, seg=3)

    # Cocktail Ice Chest with Integrated Cold Plate Coils
    std.rbox("ind_ice_chest", (0.800, 0.450, 0.340), (0.000, 0.310, 0.710), mat=M["steel_brushed"], parent=root, bev=0.004)
    std.rbox("ind_ice_lid",   (0.780, 0.430, 0.015), (0.000, 0.310, 0.885), mat=M["stainless"], parent=root, bev=0.002)

    # Double-Tier Speed Rail
    std.rbox("ind_speed_rail", (1.300, 0.140, 0.180), (0.350, 0.650, 0.730), mat=M["stainless"], parent=root, bev=0.004)
    add_speed_rail_bottles("ind_bottles", (0.350, 0.650, 0.730), 11, M, root)

    # Cocktail Prep Sink & Faucet
    std.rbox("ind_prep_sink", (0.350, 0.350, 0.240), (1.250, 0.350, 0.750), mat=M["steel_brushed"], parent=root, bev=0.004)
    cyl_axis("ind_faucet_vert", 0.014, 0.180, (1.250, 0.140, 0.970), mat=M["chrome"], parent=root, axis="Z", verts=16)

    # Ports
    p_drn = bpy.data.objects.new("PORT_bar_waste_drain", None)
    p_drn.empty_display_type = "PLAIN_AXES"; p_drn.location = (0.000, 0.310, 0.500)
    std._link(p_drn, root)

    p_water = bpy.data.objects.new("PORT_water_feed", None)
    p_water.empty_display_type = "PLAIN_AXES"; p_water.location = (1.250, 0.140, 0.450)
    std._link(p_water, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building bar_counter (3 variants)...")
    r_speak = build_luxury_speakeasy(0.0, M)
    r_mono  = build_modern_monolithic(3.8, M)
    r_ind   = build_industrial_zinc(7.6, M)
    roots = [r_speak, r_mono, r_ind]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total bar_counter tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("bar_counter", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED bar_counter: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
