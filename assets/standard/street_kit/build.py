"""AVITOR Standard Kit: street_kit (Exterior Architecture & Street pack, asset #90).
Urban streetscape furniture, street lighting, bollards, benches, and smart city modules.

Variants:
  - modern_led_streetlamp_bench_bollards: Contemporary urban streetscape set featuring a 6.0 m tapered hexagonal steel
                                          LED street lamp pole with directional roadway luminaire, 3 stainless steel
                                          cast-in illuminated LED bollards (Ø150 x 900 mm), and an ergonomic cast-ductile
                                          iron and FSC teak slat street bench (1800 mm).
  - classic_ornamental_lamp_castiron: Heritage city street furniture kit with an ornamental 4.5 m fluted Victorian
                                      cast-iron lamp post with twin 4-sided heritage glass lantern heads and copper
                                      finials, matching decorative cast-iron park bench with scrollwork armrests,
                                      and 3 fluted cast-iron bell-top mooring bollards.
  - urban_smart_pole_planter: Modern smart city street module featuring an 8.0 m multi-functional integrated smart pole
                              (cellular 5G radome shroud, Wi-Fi AP, PTZ camera housing, environmental sensor pod,
                              emergency call box, EV charging port), accompanied by precast concrete street tree
                              planter boxes (1200 x 1200 x 600 mm) with integrated bench seating.

Real dimensions:
  - modern_led_streetlamp_bench_bollards: 4400 x 2200 x 6000 mm (Lamp H: 6000 mm, Bench W: 1800 mm, Bollard H: 900 mm).
  - classic_ornamental_lamp_castiron: 4200 x 2000 x 4500 mm (Lamp H: 4500 mm, Bench W: 1800 mm, Bollard H: 950 mm).
  - urban_smart_pole_planter: 4600 x 2400 x 8000 mm (Smart Pole H: 8000 mm, Planter Box: 1200 x 1200 x 600 mm).
  - Standards: EN 40 Street Lighting Columns, IS 1944 Code of Practice for Lighting of Public Thoroughfares,
               URBAN-I Smart City Infrastructure Guidelines.

Origin: (0, 0, 0) at street pavement level centre. Front faces -Y (towards roadway/pedestrian walkway).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.002, seg=2, cap=True):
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
    m_steel_galv      = std._principled("steel_powder_anthracite",   S("#26292E"), rough=0.35, metal=0.85, noise=0.04)
    m_stainless_br    = std._principled("stainless_brushed_316",     S("#C4C9CE"), rough=0.24, metal=0.92, noise=0.03)
    m_cast_iron_blk   = std._principled("cast_iron_heritage_black",  S("#181A1C"), rough=0.48, metal=0.80, noise=0.08, bump=0.06)
    m_copper_patina   = std._principled("copper_finial_aged",        S("#9A5B3E"), rough=0.32, metal=0.88, noise=0.05)
    m_brass_gold      = std._principled("brass_ornamental_trim",     S("#C89D46"), rough=0.25, metal=0.92)
    m_teak_fsc        = std._principled("wood_fsc_teak_slat",        S("#8A542E"), rough=0.45, noise=0.08)
    m_mahogany_bench  = std._principled("wood_heritage_mahogany",    S("#5C2C18"), rough=0.42, noise=0.07)
    m_concrete_pre    = std._principled("concrete_precast_architect",S("#909498"), rough=0.72, noise=0.12, bump=0.10)
    m_paver_base      = std._principled("granite_street_paver",      S("#5E6266"), rough=0.68, noise=0.14, bump=0.08)
    m_radome_white    = std._principled("radome_rf_fiberglass",      S("#EAECEF"), rough=0.22, coat=0.50)
    m_glass_lantern   = std._principled("glass_lantern_clear",       (0.96, 0.98, 1.0), rough=0.03, trans=0.92, ior=1.52)
    m_led_roadway     = std._principled("led_luminaire_cool",        (0.95, 0.98, 1.0), rough=0.1, emis=(0.95, 0.98, 1.0), emis_s=18.0)
    m_led_warm        = std._principled("led_heritage_amber",        (1.0, 0.78, 0.42), rough=0.1, emis=(1.0, 0.78, 0.42), emis_s=15.0)
    m_led_cyan        = std._principled("led_smart_status_cyan",     (0.15, 0.85, 1.0), rough=0.1, emis=(0.15, 0.85, 1.0), emis_s=12.0)
    m_sos_blue        = std._principled("sos_emergency_blue",        S("#1452B8"), rough=0.30, coat=0.60)
    m_foliage_shrub   = std._principled("foliage_boxwood_green",     S("#2E5A28"), rough=0.65, noise=0.18, bump=0.12)
    m_soil_mulch      = std._principled("soil_organic_mulch",        S("#36261B"), rough=0.88, noise=0.20)

    return dict(
        steel_galv=m_steel_galv,
        stainless=m_stainless_br,
        cast_iron=m_cast_iron_blk,
        copper=m_copper_patina,
        brass=m_brass_gold,
        teak=m_teak_fsc,
        mahogany=m_mahogany_bench,
        concrete=m_concrete_pre,
        paver=m_paver_base,
        radome=m_radome_white,
        glass=m_glass_lantern,
        led_cool=m_led_roadway,
        led_warm=m_led_warm,
        led_cyan=m_led_cyan,
        sos_blue=m_sos_blue,
        foliage=m_foliage_shrub,
        soil=m_soil_mulch,
    )

# ---------------------------------------------------------------- Variant 1: Modern LED Streetlamp, Bench & Bollards
def build_modern_led_streetlamp_set(x_off, M):
    """6.0 m tapered hexagonal steel LED streetlamp, 1800 mm teak & ductile iron bench, 3x Ø150x900 mm stainless LED bollards."""
    root = std.root("street_kit__modern_led_streetlamp_bench_bollards", loc=(x_off, 0, 0))

    # 1. Street Sidewalk Granite Paver Plinth (4.4 x 2.2 x 0.08 m)
    std.rbox("sidewalk_paver_plinth", (4.400, 2.200, 0.080), (0, 0, 0.040), mat=M["paver"], parent=root, bev=0.008)
    # Roadside Curbstone Edge along front (-Y)
    std.rbox("granite_curb_edge", (4.400, 0.180, 0.140), (0, -1.010, 0.070), mat=M["concrete"], parent=root, bev=0.010)

    # 2. 6.0 m Tapered Hexagonal Steel LED Street Lamp Pole (Placed at X = -1.500, Y = 0.350)
    px, py = -1.500, 0.350
    # Heavy Base Flange Plate & 4 Gusset Ribs + Anchor Bolts
    cyl_axis("lamp_base_flange", 0.220, 0.030, (px, py, 0.095), mat=M["steel_galv"], parent=root, verts=6, bev=0.003)
    for bi in range(4):
        ang = bi * (math.pi / 2) + math.pi / 4
        bx = px + math.cos(ang) * 0.165
        by = py + math.sin(ang) * 0.165
        cyl_axis(f"anchor_bolt_{bi}", 0.014, 0.045, (bx, by, 0.115), mat=M["stainless"], parent=root, verts=8)
        std.rbox(f"base_gusset_{bi}", (0.016, 0.085, 0.180), (px + math.cos(ang) * 0.115, py + math.sin(ang) * 0.115, 0.190),
                 mat=M["steel_galv"], parent=root, rot=(0, 0, ang + math.pi / 2), bev=0.002)

    # Lower Pole Section with Flush Inspection Hatch Door (Z = 0.08 to 2.20 m, hexagonal verts=6)
    cyl_axis("lamp_pole_lower_hex", 0.105, 2.120, (px, py, 1.140), mat=M["steel_galv"], parent=root, verts=6, bev=0.004)
    std.rbox("pole_service_hatch", (0.110, 0.012, 0.450), (px, py - 0.092, 0.850), mat=M["steel_galv"], parent=root, bev=0.003)
    cyl_axis("hatch_cam_lock", 0.012, 0.008, (px + 0.035, py - 0.098, 0.980), mat=M["stainless"], parent=root, axis="Y", verts=10)

    # Mid & Upper Tapered Hexagonal Pole Sections (Z = 2.20 to 4.20 m, 4.20 to 5.85 m)
    cyl_axis("lamp_pole_mid_hex", 0.085, 2.000, (px, py, 3.200), mat=M["steel_galv"], parent=root, verts=6, bev=0.003)
    cyl_axis("lamp_pole_upper_hex", 0.068, 1.650, (px, py, 5.025), mat=M["steel_galv"], parent=root, verts=6, bev=0.003)

    # Outreach Cantilever Bracket Arm (Sweeping forward toward -Y roadway at 12° upward tilt, reaching Z = 6.00 m)
    std.rbox("lamp_outreach_arm", (0.090, 1.350, 0.075), (px, py - 0.620, 5.860),
             mat=M["steel_galv"], parent=root, rot=(math.radians(-8), 0, 0), bev=0.008)
    # Directional Cobra-Head Die-Cast Aluminum LED Roadway Luminaire (at Y = py - 1.450, Z = 5.960)
    std.rbox("led_luminaire_housing", (0.340, 0.720, 0.085), (px, py - 1.480, 5.955),
             mat=M["steel_galv"], parent=root, rot=(math.radians(-4), 0, 0), bev=0.015, seg=3)
    # Top Heat-Sink Cooling Fins on Luminaire
    for fi in range(7):
        fx = px - 0.120 + fi * 0.040
        std.rbox(f"luminaire_heatsink_fin_{fi}", (0.008, 0.480, 0.024), (fx, py - 1.460, 6.002),
                 mat=M["steel_galv"], parent=root, rot=(math.radians(-4), 0, 0), bev=0.001)
    # Photocell Dusk-to-Dawn NEMA Twist-Lock Sensor on Top of Luminaire
    cyl_axis("nema_photocell_sensor", 0.038, 0.048, (px, py - 1.220, 6.005), mat=M["cast_iron"], parent=root, verts=16, bev=0.004)
    # Downward Multi-Array LED Optical Lens Panel & Tempered Glass Cover
    std.rbox("led_array_emitter", (0.280, 0.560, 0.012), (px, py - 1.520, 5.910),
             mat=M["led_cool"], parent=root, rot=(math.radians(-4), 0, 0), bev=0.002)
    std.rbox("luminaire_glass_lens", (0.300, 0.600, 0.006), (px, py - 1.520, 5.902),
             mat=M["glass"], parent=root, rot=(math.radians(-4), 0, 0))

    # Secondary Lower Pedestrian Pathway LED Luminaire at Z = 3.80 m (Facing +Y sidewalk)
    std.rbox("pedestrian_arm_bracket", (0.065, 0.480, 0.050), (px, py + 0.260, 3.820),
             mat=M["steel_galv"], parent=root, rot=(math.radians(6), 0, 0), bev=0.005)
    std.rbox("pedestrian_led_head", (0.220, 0.380, 0.055), (px, py + 0.540, 3.850),
             mat=M["steel_galv"], parent=root, bev=0.010)
    std.rbox("pedestrian_led_lens", (0.180, 0.300, 0.010), (px, py + 0.540, 3.820),
             mat=M["led_cool"], parent=root)

    # 3. Ergonomic Cast-Ductile Iron & FSC Teak Slat Street Bench (1800 x 650 x 820 mm, placed at X = 0.650, Y = 0.300)
    bx_c, by_c = 0.650, 0.300
    # 3 Cast-Ductile Iron Bench Frame Standards (Left, Center, Right)
    for si, sx in enumerate((bx_c - 0.820, bx_c, bx_c + 0.820)):
        # Ground mounting foot bar
        std.rbox(f"bench_foot_{si}", (0.065, 0.580, 0.025), (sx, by_c, 0.092), mat=M["steel_galv"], parent=root, bev=0.004)
        # Front leg strut & Rear leg strut
        std.rbox(f"bench_leg_front_{si}", (0.048, 0.065, 0.360), (sx, by_c - 0.230, 0.270),
                 mat=M["steel_galv"], parent=root, rot=(math.radians(-8), 0, 0), bev=0.005)
        std.rbox(f"bench_leg_rear_{si}", (0.048, 0.065, 0.780), (sx, by_c + 0.220, 0.470),
                 mat=M["steel_galv"], parent=root, rot=(math.radians(14), 0, 0), bev=0.005)
        # Seat support cradle beam
        std.rbox(f"bench_seat_cradle_{si}", (0.048, 0.520, 0.045), (sx, by_c - 0.020, 0.435),
                 mat=M["steel_galv"], parent=root, rot=(math.radians(-4), 0, 0), bev=0.004)
        # Ergonomic curved armrest loop
        std.rbox(f"bench_armrest_top_{si}", (0.052, 0.460, 0.032), (sx, by_c - 0.020, 0.640),
                 mat=M["steel_galv"], parent=root, bev=0.006)
        std.rbox(f"bench_armrest_post_{si}", (0.045, 0.048, 0.200), (sx, by_c - 0.220, 0.540),
                 mat=M["steel_galv"], parent=root, bev=0.004)

    # 6 Contoured FSC Teak Seat Slats (1800 mm long)
    for ti in range(6):
        sy = by_c - 0.240 + ti * 0.082
        sz = 0.455 - ti * 0.004
        std.rbox(f"teak_seat_slat_{ti}", (1.800, 0.068, 0.028), (bx_c, sy, sz),
                 mat=M["teak"], parent=root, rot=(math.radians(-4), 0, 0), bev=0.005)
    # 5 Contoured FSC Teak Backrest Slats
    for ti in range(5):
        sy = by_c + 0.195 + ti * 0.020
        sz = 0.540 + ti * 0.076
        std.rbox(f"teak_back_slat_{ti}", (1.800, 0.028, 0.066), (bx_c, sy, sz),
                 mat=M["teak"], parent=root, rot=(math.radians(14), 0, 0), bev=0.005)

    # 4. 3x Stainless Steel Cast-In Illuminated LED Bollards (Ø150 x 900 mm along Curb Line Y = -0.680)
    for bi, bol_x in enumerate((-1.650, 0.000, 1.650)):
        by_b = -0.680
        # Base escutcheon collar ring at Z = 0.080
        cyl_axis(f"bollard_base_ring_{bi}", 0.105, 0.024, (bol_x, by_b, 0.092), mat=M["stainless"], parent=root, verts=24, bev=0.003)
        # Main Lower Brushed 316 Stainless Steel Cylinder (Ø150 mm, r=0.075, H=0.720 m)
        cyl_axis(f"bollard_shaft_ss_{bi}", 0.075, 0.720, (bol_x, by_b, 0.450), mat=M["stainless"], parent=root, verts=24, bev=0.002)
        # Recessed Optical LED Ring Diffuser Window & Internal Louvered Cone (Z = 0.810 to 0.910 m)
        cyl_axis(f"bollard_led_core_{bi}", 0.052, 0.095, (bol_x, by_b, 0.855), mat=M["led_cool"], parent=root, verts=20)
        cyl_axis(f"bollard_lens_tube_{bi}", 0.073, 0.100, (bol_x, by_b, 0.855), mat=M["glass"], parent=root, verts=24)
        # 3 Vertical Stainless Protection Struts around LED head
        for si in range(3):
            sang = si * (2 * math.pi / 3)
            std.rbox(f"bollard_strut_{bi}_{si}", (0.012, 0.014, 0.105),
                     (bol_x + math.cos(sang) * 0.070, by_b + math.sin(sang) * 0.070, 0.855),
                     mat=M["stainless"], parent=root, rot=(0, 0, sang))
        # Flat Milled Stainless Steel Top Cap (Z = 0.905 to 0.980 m -> 900 mm above 0.080 m plinth)
        cyl_axis(f"bollard_top_cap_{bi}", 0.076, 0.075, (bol_x, by_b, 0.942), mat=M["stainless"], parent=root, verts=24, bev=0.006, seg=3)

    return root

# ---------------------------------------------------------------- Variant 2: Classic Ornamental Cast-Iron Kit
def build_classic_ornamental_castiron(x_off, M):
    """4.5 m fluted Victorian cast-iron twin-lantern post, decorative scrollwork bench, 3 fluted bell-top bollards."""
    root = std.root("street_kit__classic_ornamental_lamp_castiron", loc=(x_off, 0, 0))

    # 1. Heritage Cobblestone / Granite Plinth (4.2 x 2.0 x 0.08 m)
    std.rbox("heritage_plinth_base", (4.200, 2.000, 0.080), (0, 0, 0.040), mat=M["paver"], parent=root, bev=0.008)
    std.rbox("heritage_curb_stone", (4.200, 0.180, 0.140), (0, -0.910, 0.070), mat=M["concrete"], parent=root, bev=0.010)

    # 2. 4.5 m Fluted Victorian Cast-Iron Lamp Post with Twin Lantern Heads (Placed at X = -1.400, Y = 0.300)
    px, py = -1.400, 0.300
    # Octagonal Stepped Pedestal Base (Z = 0.080 to 0.950 m)
    cyl_axis("victorian_plinth_step1", 0.240, 0.140, (px, py, 0.150), mat=M["cast_iron"], parent=root, verts=8, bev=0.008)
    cyl_axis("victorian_plinth_step2", 0.195, 0.520, (px, py, 0.480), mat=M["cast_iron"], parent=root, verts=8, bev=0.006)
    cyl_axis("victorian_plinth_crown", 0.215, 0.080, (px, py, 0.780), mat=M["cast_iron"], parent=root, verts=16, bev=0.012)
    cyl_axis("victorian_torus_neck",   0.155, 0.140, (px, py, 0.890), mat=M["cast_iron"], parent=root, verts=16, bev=0.010)
    # Brass decorative crest plates on pedestal faces
    for ci in range(4):
        cang = ci * (math.pi / 2)
        std.rbox(f"pedestal_brass_crest_{ci}", (0.090, 0.012, 0.260),
                 (px + math.sin(cang) * 0.182, py + math.cos(cang) * 0.182, 0.480),
                 mat=M["brass"], parent=root, rot=(0, 0, -cang), bev=0.003)

    # Fluted Cast-Iron Column Shaft (Z = 0.960 to 3.450 m)
    cyl_axis("victorian_fluted_shaft", 0.088, 2.500, (px, py, 2.210), mat=M["cast_iron"], parent=root, verts=16, bev=0.003)
    # 8 Vertical Fluting Ribs around Column Shaft
    for fi in range(8):
        fang = fi * (math.pi / 4)
        cyl_axis(f"shaft_flute_rib_{fi}", 0.014, 2.420,
                 (px + math.cos(fang) * 0.086, py + math.sin(fang) * 0.086, 2.210),
                 mat=M["cast_iron"], parent=root, verts=8)

    # Ornamental Ladder Rest Crossbar & Corinthian Capital Collar (Z = 3.300 to 3.550 m)
    cyl_axis("ladder_rest_bar", 0.016, 0.620, (px, py, 3.280), mat=M["cast_iron"], parent=root, axis="Y", verts=12, bev=0.003)
    for ly in (-0.310, 0.310):
        cyl_axis(f"ladder_rest_finial_{ly:.2f}", 0.028, 0.035, (px, py + ly, 3.280), mat=M["brass"], parent=root, axis="Y", verts=12)
    cyl_axis("corinthian_capital_bell", 0.135, 0.220, (px, py, 3.480), mat=M["cast_iron"], parent=root, verts=16, bev=0.012)

    # Twin Scrollwork Cast-Iron Sconce Arms Extending Left & Right (X = px - 0.520 and px + 0.520)
    std.rbox("twin_arm_crossbeam", (1.080, 0.055, 0.065), (px, py, 3.620), mat=M["cast_iron"], parent=root, bev=0.008)
    # Central Spire Finial in Aged Copper
    cyl_axis("center_spire_base", 0.075, 0.160, (px, py, 3.730), mat=M["cast_iron"], parent=root, verts=16, bev=0.008)
    cyl_axis("center_copper_finial", 0.032, 0.260, (px, py, 3.940), mat=M["copper"], parent=root, verts=12, bev=0.005)

    # Decorative Scroll Rings under Left & Right Arms
    for side_i, sx_dir in enumerate((-1, 1)):
        arm_x = px + sx_dir * 0.520
        # Scrollwork C-ring under arm
        cyl_axis(f"scroll_ring_under_{side_i}", 0.160, 0.035, (px + sx_dir * 0.280, py, 3.440),
                 mat=M["cast_iron"], parent=root, axis="Y", verts=18, bev=0.004)
        cyl_axis(f"scroll_ring_inner_{side_i}", 0.095, 0.040, (px + sx_dir * 0.280, py, 3.440),
                 mat=M["brass"], parent=root, axis="Y", verts=16, bev=0.003)

        # 4-Sided Heritage Glass Lantern Head (Z = 3.650 to 4.500 m)
        cyl_axis(f"lantern_pedestal_cup_{side_i}", 0.085, 0.090, (arm_x, py, 3.690), mat=M["cast_iron"], parent=root, verts=4, rot=(0, 0, math.pi / 4), bev=0.005)
        # Lower Cage Frame Plate
        std.rbox(f"lantern_lower_frame_{side_i}", (0.240, 0.240, 0.025), (arm_x, py, 3.745), mat=M["cast_iron"], parent=root, bev=0.003)
        # 4 Corner Cage Upright Mullions (Tapered outward slightly)
        for cx_s in (-0.115, 0.115):
            for cy_s in (-0.115, 0.115):
                std.rbox(f"lantern_corner_post_{side_i}_{cx_s}_{cy_s}", (0.018, 0.018, 0.420),
                         (arm_x + cx_s, py + cy_s, 3.960), mat=M["cast_iron"], parent=root, bev=0.002)
        # 4-Sided Clear Glass Lantern Panes & Warm Glowing Heritage Mantle Bulb
        std.rbox(f"lantern_glass_cage_{side_i}", (0.215, 0.215, 0.400), (arm_x, py, 3.960), mat=M["glass"], parent=root, bev=0.004)
        cyl_axis(f"lantern_warm_mantle_{side_i}", 0.042, 0.140, (arm_x, py, 3.940), mat=M["led_warm"], parent=root, verts=16, bev=0.010)
        cyl_axis(f"lantern_brass_burner_{side_i}", 0.028, 0.080, (arm_x, py, 3.820), mat=M["brass"], parent=root, verts=12)
        # Upper Copper Canopy Hood & Acorn Finial (Reaching Z = 4.500 m)
        std.rbox(f"lantern_upper_cornice_{side_i}", (0.310, 0.310, 0.035), (arm_x, py, 4.180), mat=M["cast_iron"], parent=root, bev=0.005)
        std.rbox(f"lantern_copper_hood_{side_i}", (0.250, 0.250, 0.140), (arm_x, py, 4.265), mat=M["copper"], parent=root, bev=0.020, seg=3)
        cyl_axis(f"lantern_ventilator_neck_{side_i}", 0.055, 0.065, (arm_x, py, 4.365), mat=M["copper"], parent=root, verts=12, bev=0.005)
        cyl_axis(f"lantern_acorn_finial_{side_i}", 0.028, 0.105, (arm_x, py, 4.448), mat=M["brass"], parent=root, verts=12, bev=0.008)

    # 3. Decorative Victorian Cast-Iron & Mahogany Park Bench with Scrollwork Armrests (X = 0.650, Y = 0.250)
    bx_c, by_c = 0.650, 0.250
    for si, sx in enumerate((bx_c - 0.840, bx_c, bx_c + 0.840)):
        # Cabriole front & rear cast-iron legs with lion-paw feet
        std.rbox(f"vic_leg_front_{si}", (0.055, 0.080, 0.380), (sx, by_c - 0.240, 0.270),
                 mat=M["cast_iron"], parent=root, rot=(math.radians(-6), 0, 0), bev=0.008)
        std.rbox(f"vic_leg_rear_{si}", (0.055, 0.080, 0.800), (sx, by_c + 0.230, 0.480),
                 mat=M["cast_iron"], parent=root, rot=(math.radians(15), 0, 0), bev=0.008)
        std.rbox(f"vic_seat_bearer_{si}", (0.050, 0.540, 0.045), (sx, by_c - 0.010, 0.440),
                 mat=M["cast_iron"], parent=root, bev=0.005)
        # Ornate Scrollwork Armrest Loop & Rosette Medallion
        std.rbox(f"vic_armrest_scroll_{si}", (0.058, 0.480, 0.036), (sx, by_c - 0.020, 0.650),
                 mat=M["cast_iron"], parent=root, rot=(math.radians(-3), 0, 0), bev=0.008)
        cyl_axis(f"vic_scroll_medallion_{si}", 0.095, 0.032, (sx, by_c - 0.120, 0.550),
                 mat=M["cast_iron"], parent=root, axis="X", verts=16, bev=0.004)
        cyl_axis(f"vic_brass_rosette_{si}", 0.038, 0.038, (sx, by_c - 0.120, 0.550),
                 mat=M["brass"], parent=root, axis="X", verts=12, bev=0.003)

    # 8 Contoured Heritage Mahogany Timber Slats + Brass Center Plaque
    for ti in range(5):
        sy = by_c - 0.230 + ti * 0.092
        std.rbox(f"vic_mahogany_seat_{ti}", (1.800, 0.074, 0.030), (bx_c, sy, 0.465 - ti * 0.003),
                 mat=M["mahogany"], parent=root, bev=0.006)
    for ti in range(4):
        sy = by_c + 0.195 + ti * 0.024
        sz = 0.560 + ti * 0.088
        std.rbox(f"vic_mahogany_back_{ti}", (1.800, 0.030, 0.074), (bx_c, sy, sz),
                 mat=M["mahogany"], parent=root, rot=(math.radians(15), 0, 0), bev=0.006)
    # Top Crest Rail with Brass Dedicatory Plaque
    std.rbox("vic_top_crest_rail", (1.820, 0.042, 0.055), (bx_c, by_c + 0.295, 0.915),
             mat=M["cast_iron"], parent=root, bev=0.008)
    std.rbox("vic_brass_plaque", (0.280, 0.010, 0.038), (bx_c, by_c + 0.272, 0.915),
             mat=M["brass"], parent=root, bev=0.002)

    # 4. 3x Fluted Cast-Iron Bell-Top Mooring Bollards (H = 950 mm along Curb Line Y = -0.620)
    for bi, bol_x in enumerate((-1.550, 0.000, 1.550)):
        by_b = -0.620
        # Stepped Octagonal Plinth Foot
        cyl_axis(f"cast_bollard_plinth_{bi}", 0.135, 0.120, (bol_x, by_b, 0.140), mat=M["cast_iron"], parent=root, verts=8, bev=0.006)
        cyl_axis(f"cast_bollard_torus_{bi}",  0.115, 0.060, (bol_x, by_b, 0.230), mat=M["cast_iron"], parent=root, verts=16, bev=0.008)
        # Fluted Tapered Column Shaft
        cyl_axis(f"cast_bollard_shaft_{bi}",  0.088, 0.520, (bol_x, by_b, 0.520), mat=M["cast_iron"], parent=root, verts=12, bev=0.004)
        # Ornamental Necking Mouldings & Brass Band
        cyl_axis(f"cast_bollard_neck_{bi}",   0.102, 0.050, (bol_x, by_b, 0.805), mat=M["brass"], parent=root, verts=16, bev=0.006)
        # Domed Bell-Top Crown & Finial Knob (Reaching Z = 1.030 m -> 950 mm above plinth)
        cyl_axis(f"cast_bollard_bell_{bi}",   0.096, 0.140, (bol_x, by_b, 0.900), mat=M["cast_iron"], parent=root, verts=16, bev=0.025, seg=4)
        cyl_axis(f"cast_bollard_finial_{bi}", 0.038, 0.065, (bol_x, by_b, 0.998), mat=M["brass"], parent=root, verts=12, bev=0.008)

    return root

# ---------------------------------------------------------------- Variant 3: Urban Smart Pole & Precast Planter Module
def build_urban_smart_pole_planter(x_off, M):
    """8.0 m integrated smart city pole (5G radome, Wi-Fi AP, PTZ camera, env sensors, SOS box, EV charger) + 2x 1200x1200x600 precast planters with bench seating."""
    root = std.root("street_kit__urban_smart_pole_planter", loc=(x_off, 0, 0))

    # 1. Smart Plaza Paver Platform (4.6 x 2.4 x 0.08 m)
    std.rbox("smart_plaza_platform", (4.600, 2.400, 0.080), (0, 0, 0.040), mat=M["paver"], parent=root, bev=0.008)
    std.rbox("smart_curb_edge", (4.600, 0.180, 0.140), (0, -1.110, 0.070), mat=M["concrete"], parent=root, bev=0.010)

    # 2. 8.0 m Multi-Functional Integrated Smart Pole (Placed at Center X = 0.0, Y = 0.250)
    px, py = 0.000, 0.250
    # Heavy Base Pedestal Cabinet (Z = 0.080 to 2.200 m, Ø280 mm column housing power, fiber & EV electronics)
    cyl_axis("smart_base_flange", 0.260, 0.035, (px, py, 0.098), mat=M["steel_galv"], parent=root, verts=24, bev=0.004)
    cyl_axis("smart_lower_cabinet_col", 0.145, 2.100, (px, py, 1.150), mat=M["steel_galv"], parent=root, verts=24, bev=0.004)

    # Integrated Level-2 EV Charging Port Socket & Status Ring on Front (-Y, Z = 1.050 m)
    std.rbox("ev_charger_bezel", (0.160, 0.045, 0.280), (px, py - 0.142, 1.050), mat=M["cast_iron"], parent=root, bev=0.008)
    cyl_axis("ev_type2_socket_port", 0.042, 0.025, (px, py - 0.162, 1.020), mat=M["stainless"], parent=root, axis="Y", verts=16, bev=0.003)
    cyl_axis("ev_led_status_ring",   0.052, 0.015, (px, py - 0.158, 1.020), mat=M["led_cyan"], parent=root, axis="Y", verts=20)
    std.rbox("ev_rfid_reader_pad",   (0.085, 0.008, 0.055), (px, py - 0.164, 1.135), mat=M["led_cyan"], parent=root, bev=0.002)

    # Integrated Emergency SOS Call Box & Intercom Panel on Side (+X, Z = 1.380 m)
    std.rbox("sos_call_box_housing", (0.045, 0.170, 0.340), (px + 0.142, py, 1.380), mat=M["sos_blue"], parent=root, bev=0.008)
    cyl_axis("sos_push_button", 0.024, 0.016, (px + 0.165, py, 1.320), mat=M["led_warm"], parent=root, axis="X", verts=16)
    std.rbox("sos_intercom_grille", (0.008, 0.100, 0.090), (px + 0.164, py, 1.440), mat=M["stainless"], parent=root, bev=0.002)

    # Mid Column Shaft & Digital Wayfinding / Air-Quality LED Display Banner (Z = 2.200 to 5.400 m)
    cyl_axis("smart_mid_shaft", 0.115, 3.200, (px, py, 3.800), mat=M["steel_galv"], parent=root, verts=24, bev=0.003)
    # Digital Smart City Info Totem Screen mounted on shaft (Z = 2.500 to 3.700 m)
    std.rbox("smart_digital_totem_frame", (0.420, 0.075, 1.200), (px, py - 0.130, 3.100), mat=M["cast_iron"], parent=root, bev=0.010)
    std.rbox("smart_digital_totem_screen", (0.370, 0.010, 1.100), (px, py - 0.166, 3.100), mat=M["led_cyan"], parent=root, bev=0.002)

    # Environmental Sensor Pod & Louvered Stevenson Screen Radiation Shield (at Z = 4.350 m, -X side)
    std.rbox("env_sensor_arm", (0.280, 0.040, 0.040), (px - 0.180, py, 4.350), mat=M["stainless"], parent=root, bev=0.003)
    for li in range(5):
        cyl_axis(f"env_stevenson_plate_{li}", 0.085, 0.018, (px - 0.320, py, 4.300 + li * 0.032),
                 mat=M["radome"], parent=root, verts=18, bev=0.003)
    # Ultrasonic Anemometer Wind Sensor on Top of Env Pod
    cyl_axis("env_anemometer_head", 0.055, 0.080, (px - 0.320, py, 4.490), mat=M["stainless"], parent=root, verts=16, bev=0.003)

    # Wi-Fi 6E / Mesh Access Point Enclosure + 3 Omni Dipole Antennas (at Z = 4.750 m, +X side)
    std.rbox("wifi_ap_enclosure", (0.070, 0.240, 0.280), (px + 0.145, py, 4.750), mat=M["radome"], parent=root, bev=0.012)
    for ai, ay in enumerate((-0.075, 0.000, 0.075)):
        cyl_axis(f"wifi_dipole_antenna_{ai}", 0.009, 0.180, (px + 0.160, py + ay, 4.970), mat=M["radome"], parent=root, verts=10)

    # 360° PTZ Security Camera Dome Pod on Outreach Bracket (at Z = 5.150 m, facing -Y roadway)
    std.rbox("ptz_camera_arm", (0.060, 0.420, 0.055), (px, py - 0.280, 5.220), mat=M["steel_galv"], parent=root, bev=0.005)
    cyl_axis("ptz_camera_housing", 0.095, 0.130, (px, py - 0.460, 5.140), mat=M["radome"], parent=root, verts=20, bev=0.006)
    cyl_axis("ptz_optical_dome", 0.082, 0.095, (px, py - 0.460, 5.055), mat=M["glass"], parent=root, verts=20, bev=0.025, seg=4)

    # Upper Column & Dual Architectural LED Street Luminaires (Z = 5.400 to 6.800 m)
    cyl_axis("smart_upper_shaft", 0.095, 1.400, (px, py, 6.100), mat=M["steel_galv"], parent=root, verts=24, bev=0.003)
    # Main Roadway LED Wing Luminaire (-Y) & Sidewalk LED Wing (+Y) at Z = 6.450 m
    std.rbox("smart_roadway_arm", (0.140, 1.250, 0.060), (px, py - 0.620, 6.480),
             mat=M["steel_galv"], parent=root, rot=(math.radians(-6), 0, 0), bev=0.010)
    std.rbox("smart_roadway_led_wing", (0.360, 0.680, 0.055), (px, py - 1.280, 6.540),
             mat=M["steel_galv"], parent=root, bev=0.012)
    std.rbox("smart_roadway_emitter", (0.300, 0.560, 0.012), (px, py - 1.280, 6.510),
             mat=M["led_cool"], parent=root)

    std.rbox("smart_sidewalk_arm", (0.120, 0.680, 0.050), (px, py + 0.360, 5.850),
             mat=M["steel_galv"], parent=root, rot=(math.radians(5), 0, 0), bev=0.008)
    std.rbox("smart_sidewalk_emitter", (0.240, 0.420, 0.012), (px, py + 0.520, 5.830),
             mat=M["led_cool"], parent=root)

    # Top Cellular 5G Small-Cell Cylindrical Radome Shroud (Z = 6.800 to 7.920 m) + Lightning Finial to 8.000 m
    cyl_axis("radome_transition_collar", 0.125, 0.090, (px, py, 6.840), mat=M["stainless"], parent=root, verts=24, bev=0.005)
    cyl_axis("cellular_5g_radome_shroud", 0.130, 1.020, (px, py, 7.390), mat=M["radome"], parent=root, verts=24, bev=0.008)
    # 3 RF Sector Separation Bands on 5G Radome
    for ri, rz in enumerate((7.050, 7.390, 7.730)):
        cyl_axis(f"radome_rf_band_{ri}", 0.134, 0.024, (px, py, rz), mat=M["stainless"], parent=root, verts=24)
    # Top GPS Dome & Lightning Rod Tip reaching exactly Z = 8.000 m
    cyl_axis("radome_top_cap", 0.125, 0.060, (px, py, 7.930), mat=M["radome"], parent=root, verts=24, bev=0.015)
    cyl_axis("gps_timing_puck", 0.045, 0.040, (px, py, 7.980), mat=M["led_cyan"], parent=root, verts=16, bev=0.005)

    # 3. Twin Precast Concrete Street Tree Planter Boxes (1200 x 1200 x 600 mm) with Integrated Bench Seating
    # Placed symmetrically on Left (X = -1.450) and Right (X = +1.450) of Smart Pole, linked by a 1700 mm cantilevered Teak Bench!
    for pi_idx, pl_x in enumerate((-1.450, 1.450)):
        pl_y = 0.250
        # Precast architectural concrete planter walls (1200 x 1200 x 600 mm above 0.080 plinth -> Z = 0.080 to 0.680 m)
        std.rbox(f"planter_concrete_box_{pi_idx}", (1.200, 1.200, 0.600), (pl_x, pl_y, 0.380),
                 mat=M["concrete"], parent=root, bev=0.015, seg=3)
        # Recessed architectural shadow reveal groove around planter mid-height
        std.rbox(f"planter_shadow_groove_{pi_idx}", (1.210, 1.210, 0.035), (pl_x, pl_y, 0.380),
                 mat=M["steel_galv"], parent=root, bev=0.002)
        # Top Rim Coping Frame & Inner Soil Mulch Bed
        std.rbox(f"planter_soil_bed_{pi_idx}", (1.020, 1.020, 0.060), (pl_x, pl_y, 0.660),
                 mat=M["soil"], parent=root, bev=0.008)
        # Manicured Urban Boxwood Shrub & Multi-Stem Ornamental Street Tree Sapling
        std.rbox(f"planter_boxwood_hedge_{pi_idx}", (0.880, 0.880, 0.340), (pl_x, pl_y, 0.840),
                 mat=M["foliage"], parent=root, bev=0.120, seg=4)
        cyl_axis(f"planter_tree_trunk_{pi_idx}", 0.042, 0.850, (pl_x, pl_y, 1.150),
                 mat=M["mahogany"], parent=root, verts=12, bev=0.004)
        std.rbox(f"planter_tree_canopy_{pi_idx}", (0.920, 0.920, 0.580), (pl_x, pl_y, 1.680),
                 mat=M["foliage"], parent=root, bev=0.220, seg=4)

        # Wrap-Around Integrated FSC Teak Seating Ledge on Front (-Y) and Outer Side of each Planter (H = 460 mm -> Z = 0.540 m)
        std.rbox(f"planter_front_seat_ledge_{pi_idx}", (1.260, 0.340, 0.048), (pl_x, pl_y - 0.740, 0.520),
                 mat=M["teak"], parent=root, bev=0.008)
        # Cantilever steel support brackets under front seat ledge
        for bx_off in (-0.420, 0.420):
            std.rbox(f"planter_seat_bracket_{pi_idx}_{bx_off:.2f}", (0.045, 0.300, 0.080),
                     (pl_x + bx_off, pl_y - 0.720, 0.465), mat=M["steel_galv"], parent=root, bev=0.004)
        # Warm Recessed Under-Bench LED Strip under planter seat
        std.rbox(f"planter_under_led_{pi_idx}", (1.100, 0.020, 0.016), (pl_x, pl_y - 0.620, 0.485),
                 mat=M["led_warm"], parent=root)

    # Central Spanning Integrated Teak Bench Deck connecting the two Planter Boxes in front of the Smart Pole (Y = -0.490, Z = 0.520 m)
    std.rbox("central_bridge_bench_frame", (1.720, 0.460, 0.055), (0, -0.490, 0.480),
             mat=M["steel_galv"], parent=root, bev=0.006)
    for si in range(5):
        sy = -0.660 + si * 0.085
        std.rbox(f"central_bridge_teak_slat_{si}", (1.700, 0.070, 0.032), (0, sy, 0.522),
                 mat=M["teak"], parent=root, bev=0.005)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building street_kit (3 variants)...")
    r_modern  = build_modern_led_streetlamp_set(0.0, M)
    r_classic = build_classic_ornamental_castiron(6.2, M)
    r_smart   = build_urban_smart_pole_planter(12.4, M)
    roots = [r_modern, r_classic, r_smart]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total street_kit tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("street_kit", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.55)
    elapsed = time.time() - t0
    print(f"FINISHED street_kit: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
