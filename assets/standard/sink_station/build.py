"""AVITOR Standard Kit: sink_station (Commercial Kitchen pack, asset #52).
Commercial pot wash, food prep, and mobile soaking sink stations.

Variants:
  - triple_pot_wash: 3-compartment deep pot-washing sink (each bowl 600x600x380 mm) in 14-gauge 304 stainless steel
                     with double drainboards, lever-handle twist waste valves, and heavy-duty deck-mounted dual
                     pre-rinse spray valve with spring goose-neck and add-on pot filler faucet.
  - prep_wash_station: Double-bowl wash sink with integrated heavy-duty polyethylene NSF sliding cutting board ledge,
                       knife sanitizing dip well with overflow standpipe, commercial gooseneck faucet, and undershelf.
  - mobile_soak_tank: Deep mobile soaking vat on locking swivel casters with heated circulation valve connection,
                      perforated stainless lift-out basket with draining hooks, and low-level drain ball valve.

Real dimensions:
  - triple_pot_wash: ~2400 x 750 x 1850 mm (working height 900 mm, backsplash 1350 mm, pre-rinse 1850 mm).
  - prep_wash_station: ~2100 x 750 x 1250 mm (working height 900 mm, backsplash 1150 mm, faucet 1250 mm).
  - mobile_soak_tank: ~1200 x 700 x 950 mm.
  - Advance Tabco / Eagle Group / John Boos / T&S Brass standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (worker stands at -Y facing sink bowls).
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
    # Stainless & Metals
    m_stainless = std._principled("stainless_commercial_304", S("#D0D4D8"), rough=0.18, metal=1.0, noise=0.02)
    m_steel_brushed = std._principled("steel_brushed", S("#B4B8BC"), rough=0.24, metal=0.95, noise=0.03)
    m_chrome = std.M("chrome")
    m_brass = std.M("brass")
    m_copper = std.M("copper")

    # Synthetic Materials & Plastics
    m_hdpe_cutting = std._principled("hdpe_board_white", S("#E6E8EA"), rough=0.45, noise=0.04)
    m_caster_poly = std._principled("polyurethane_caster_red", S("#B71C1C"), rough=0.40)
    m_rubber_black = std._principled("rubber_grip_black", S("#151617"), rough=0.75, noise=0.08)
    m_valve_yellow = std._principled("ball_valve_yellow", S("#FBC02D"), rough=0.35)

    # Hot/Cold Indicators
    m_hot_red = std._principled("index_hot_red", S("#D32F2F"), rough=0.25)
    m_cold_blue = std._principled("index_cold_blue", S("#1976D2"), rough=0.25)

    return dict(
        stainless=m_stainless,
        steel_brushed=m_steel_brushed,
        chrome=m_chrome,
        brass=m_brass,
        copper=m_copper,
        hdpe_cutting=m_hdpe_cutting,
        caster_poly=m_caster_poly,
        rubber_black=m_rubber_black,
        valve_yellow=m_valve_yellow,
        hot_red=m_hot_red,
        cold_blue=m_cold_blue,
    )

# ---------------------------------------------------------------- Variant 1: triple_pot_wash
def build_triple_pot_wash(x_offset, M):
    root = std.root("sink_station__triple_pot_wash", loc=(x_offset, 0, 0))

    # Real dimensions: 2.40 m wide, 0.75 m deep, 0.90 m rim height, 1.35 m backsplash, 1.85 m pre-rinse.
    # 3 Deep Pot Washing Bowls (each 600 x 600 x 380 mm deep) + Left & Right Drainboards (300 mm each).

    # 1. 6 Heavy Stainless Tubular Legs (Ø42 mm) with Cross-Bracing
    for lx in (-1.10, 0.0, 1.10):
        for ly in (-0.30, 0.30):
            cyl_axis(f"pot_leg_{lx}_{ly}", 0.021, 0.850, (lx, ly, 0.425), M["stainless"], root, verts=16, bev=0.002)
            cyl_axis(f"pot_foot_{lx}_{ly}", 0.034, 0.035, (lx, ly, 0.018), M["steel_brushed"], root, verts=18, bev=0.002)
    # Side-to-side and front-to-back tubular cross bracing rails at Z = 0.22 m
    cyl_axis("cross_brace_front", 0.014, 2.200, (0, -0.30, 0.220), M["stainless"], root, axis="X", verts=14)
    cyl_axis("cross_brace_rear", 0.014, 2.200, (0, 0.30, 0.220), M["stainless"], root, axis="X", verts=14)
    for bx in (-1.10, 0.0, 1.10):
        cyl_axis(f"cross_brace_side_{bx}", 0.014, 0.600, (bx, 0, 0.220), M["stainless"], root, axis="Y", verts=14)

    # 2. Main Sink Body & Countertop Frame (2.40 x 0.75 x 0.06 m at Z = 0.88 m)
    std.rbox("sink_counter_slab", (2.40, 0.75, 0.050), (0, 0, 0.875), mat=M["stainless"], parent=root, bev=0.004)
    # Raised marine anti-drip rim on front and outer sides
    std.rbox("marine_rim_front", (2.42, 0.025, 0.035), (0, -0.370, 0.905), mat=M["stainless"], parent=root, bev=0.003)
    std.rbox("marine_rim_left", (0.025, 0.74, 0.035), (-1.200, 0, 0.905), mat=M["stainless"], parent=root, bev=0.003)
    std.rbox("marine_rim_right", (0.025, 0.74, 0.035), (1.200, 0, 0.905), mat=M["stainless"], parent=root, bev=0.003)

    # 3. Three Deep Pot-Washing Bowls (each 600 x 600 x 380 mm, centers at X = -0.60, 0.0, +0.60)
    for bi, (bx, label) in enumerate(((-0.60, "wash"), (0.0, "rinse"), (0.60, "sanitize"))):
        # Outer sink bowl enclosure
        std.rbox(f"pot_bowl_outer_{label}", (0.58, 0.58, 0.380), (bx, -0.02, 0.680), mat=M["steel_brushed"], parent=root, bev=0.015)
        # Inner bowl base recess / slope
        std.rbox(f"pot_bowl_inner_{label}", (0.54, 0.54, 0.360), (bx, -0.02, 0.690), mat=M["stainless"], parent=root, bev=0.012)
        # Stainless basket strainer at bottom
        cyl_axis(f"pot_strainer_{label}", 0.055, 0.010, (bx, -0.02, 0.505), M["chrome"], root, verts=20, bev=0.002)
        cyl_axis(f"pot_drain_pipe_{label}", 0.025, 0.150, (bx, -0.02, 0.420), M["chrome"], root, verts=16)
        # Lever-Handle Twist Waste Valve underneath bowl (allows operator to drain hot pot water without touching it)
        cyl_axis(f"twist_valve_body_{label}", 0.035, 0.080, (bx, -0.02, 0.350), M["brass"], root, verts=18)
        cyl_axis(f"twist_valve_handle_{label}", 0.009, 0.220, (bx, -0.18, 0.350), M["chrome"], root, axis="Y", verts=14)
        cyl_axis(f"twist_handle_knob_{label}", 0.016, 0.040, (bx, -0.28, 0.350), M["rubber_black"], root, axis="Y", verts=16)

    # 4. Left and Right Ribbed Drainboards (300 mm width each, pitched toward center)
    for di, (dx, rot_y) in enumerate(((-1.05, math.radians(-2)), (1.05, math.radians(2)))):
        std.rbox(f"drainboard_slab_{di}", (0.30, 0.64, 0.025), (dx, -0.02, 0.885), mat=M["steel_brushed"], parent=root, bev=0.002, rot=(0, rot_y, 0))
        # Embossed drainage ribs on drainboard surface
        for ri in range(4):
            ry = -0.20 + ri * 0.12
            std.rbox(f"drain_rib_{di}_{ri}", (0.24, 0.018, 0.006), (dx, ry, 0.900), mat=M["stainless"], parent=root, bev=0.001)

    # 5. Stainless Backsplash (2.40 m wide, 0.25 m tall, Z = 0.90 to 1.35 m with 45° return lip)
    std.rbox("backsplash_main", (2.40, 0.030, 0.450), (0, 0.360, 1.125), mat=M["stainless"], parent=root, bev=0.003)
    std.rbox("backsplash_top_lip", (2.40, 0.050, 0.020), (0, 0.350, 1.350), mat=M["stainless"], parent=root, bev=0.002)

    # 6. Commercial Pre-Rinse Spray Assembly & Pot Filler (Mounted on splash at center X = 0.0)
    # Splash-mounted 200 mm center mixing valve body
    cyl_axis("prerinse_mixer_base", 0.026, 0.240, (0, 0.330, 1.050), M["chrome"], root, axis="X", verts=18)
    for side, fx, col in (("hot", -0.10, M["hot_red"]), ("cold", 0.10, M["cold_blue"])):
        cyl_axis(f"faucet_escutcheon_{side}", 0.032, 0.020, (fx, 0.345, 1.050), M["chrome"], root, axis="Y", verts=16)
        cyl_axis(f"faucet_handle_{side}", 0.016, 0.060, (fx, 0.300, 1.050), M["chrome"], root, axis="Y", verts=14)
        cyl_axis(f"faucet_index_{side}", 0.008, 0.005, (fx, 0.265, 1.050), col, root, axis="Y", verts=10)

    # Add-on 300 mm Pot-Filler Swing Spout branching off mixer
    cyl_axis("pot_filler_diverter", 0.018, 0.060, (0, 0.300, 1.100), M["chrome"], root, axis="Z", verts=16)
    cyl_axis("pot_filler_spout", 0.010, 0.300, (0, 0.150, 1.120), M["chrome"], root, axis="Y", verts=14)
    cyl_axis("pot_filler_aerator", 0.014, 0.025, (0, 0.010, 1.100), M["chrome"], root, axis="Z", verts=14)

    # Pre-rinse chrome riser column (Ø22 mm, 700 mm tall to Z = 1.75 m)
    cyl_axis("pot_prerinse_riser", 0.011, 0.650, (0, 0.300, 1.425), M["chrome"], root, axis="Z", verts=16)
    cyl_axis("pot_wall_stabilizer", 0.008, 0.060, (0, 0.330, 1.450), M["chrome"], root, axis="Y", verts=12)

    # Heavy stainless steel spring gooseneck arch
    cyl_axis("pot_prerinse_spring", 0.024, 0.350, (0, 0.260, 1.820), M["chrome"], root, axis="Z", verts=20)
    # Flexible spray hose hanging down into bowl
    cyl_axis("pot_prerinse_hose", 0.009, 0.520, (0, 0.160, 1.520), M["steel_brushed"], root, axis="Z", verts=12)
    # High-pressure squeeze spray valve with rubber protective bumper
    cyl_axis("pot_spray_valve", 0.018, 0.140, (0, 0.160, 1.220), M["chrome"], root, axis="Z", verts=16, bev=0.002)
    std.rbox("pot_spray_bumper", (0.045, 0.045, 0.020), (0, 0.160, 1.160), mat=M["rubber_black"], parent=root, bev=0.004)
    std.rbox("pot_spray_trigger", (0.015, 0.040, 0.080), (0, 0.135, 1.220), mat=M["stainless"], parent=root, bev=0.002)

    # Utility Ports
    p_hot = bpy.data.objects.new("PORT_water_hot_1", None)
    p_hot.empty_display_type = "PLAIN_AXES"
    p_hot.location = (-0.10, 0.38, 1.05)
    std._link(p_hot, root)

    p_cold = bpy.data.objects.new("PORT_water_cold_1", None)
    p_cold.empty_display_type = "PLAIN_AXES"
    p_cold.location = (0.10, 0.38, 1.05)
    std._link(p_cold, root)

    for di, (bx, name) in enumerate(((-0.60, "drain_1"), (0.0, "drain_2"), (0.60, "drain_3"))):
        p_drn = bpy.data.objects.new(f"PORT_{name}", None)
        p_drn.empty_display_type = "PLAIN_AXES"
        p_drn.location = (bx, -0.02, 0.20)
        std._link(p_drn, root)

    return root

# ---------------------------------------------------------------- Variant 2: prep_wash_station
def build_prep_wash_station(x_offset, M):
    root = std.root("sink_station__prep_wash_station", loc=(x_offset, 0, 0))

    # Real dimensions: 2.10 m wide, 0.75 m deep, 0.90 m working height, 1.25 m to top of backsplash & faucet.
    # Double-bowl prep sink with integrated sliding HDPE cutting board ledge and knife sanitizing dip well.

    # 1. 4 Stainless Tubular Legs (Ø42 mm) & Full Undershelf Storage
    for lx in (-0.98, 0.98):
        for ly in (-0.30, 0.30):
            cyl_axis(f"prep_leg_{lx}_{ly}", 0.021, 0.850, (lx, ly, 0.425), M["stainless"], root, verts=16, bev=0.002)
            cyl_axis(f"prep_foot_{lx}_{ly}", 0.034, 0.035, (lx, ly, 0.018), M["steel_brushed"], root, verts=18, bev=0.002)

    # Heavy stainless full-width lower storage shelf (Z = 0.20 m)
    std.rbox("prep_undershelf", (2.02, 0.65, 0.030), (0, 0, 0.200), mat=M["stainless"], parent=root, bev=0.003)
    # Undershelf intermediate pan storage rails (holds sheet pans / colanders)
    for pi in range(4):
        py = -0.20 + pi * 0.13
        cyl_axis(f"undershelf_rail_{pi}", 0.007, 1.980, (0, py, 0.220), M["stainless"], root, axis="X", verts=12)

    # 2. Main Countertop Slab & Marine Bullnose Rim
    std.rbox("prep_counter_slab", (2.10, 0.75, 0.050), (0, 0, 0.875), mat=M["stainless"], parent=root, bev=0.004)
    std.rbox("prep_marine_rim_front", (2.12, 0.025, 0.035), (0, -0.370, 0.905), mat=M["stainless"], parent=root, bev=0.003)
    std.rbox("prep_marine_rim_left", (0.025, 0.74, 0.035), (-1.050, 0, 0.905), mat=M["stainless"], parent=root, bev=0.003)
    std.rbox("prep_marine_rim_right", (0.025, 0.74, 0.035), (1.050, 0, 0.905), mat=M["stainless"], parent=root, bev=0.003)

    # 3. Double Prep Bowls (Left: 500x500x300 mm at X = -0.55; Center: 500x500x300 mm at X = 0.0)
    for bi, (bx, name) in enumerate(((-0.55, "prep_wash"), (0.00, "prep_rinse"))):
        std.rbox(f"prep_bowl_outer_{name}", (0.50, 0.50, 0.300), (bx, -0.02, 0.720), mat=M["steel_brushed"], parent=root, bev=0.015)
        std.rbox(f"prep_bowl_inner_{name}", (0.46, 0.46, 0.280), (bx, -0.02, 0.730), mat=M["stainless"], parent=root, bev=0.012)
        cyl_axis(f"prep_strainer_{name}", 0.050, 0.010, (bx, -0.02, 0.585), M["chrome"], root, verts=18, bev=0.002)
        cyl_axis(f"prep_drain_pipe_{name}", 0.022, 0.160, (bx, -0.02, 0.500), M["chrome"], root, verts=16)

    # 4. Integrated Sliding HDPE Cutting Board System
    # Front and rear stainless slide track guide rails (Z = 0.905 m)
    std.rbox("slide_rail_front", (1.20, 0.020, 0.020), (-0.28, -0.285, 0.915), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("slide_rail_rear", (1.20, 0.020, 0.020), (-0.28, 0.245, 0.915), mat=M["stainless"], parent=root, bev=0.002)
    # Heavy-duty NSF High-Density Polyethylene (HDPE) sliding cutting board (500 x 540 x 25 mm)
    std.rbox("hdpe_sliding_board", (0.50, 0.54, 0.025), (-0.55, -0.02, 0.925), mat=M["hdpe_cutting"], parent=root, bev=0.004)
    # Perimeter juice groove on cutting board
    std.rbox("board_juice_groove_l", (0.012, 0.48, 0.005), (-0.77, -0.02, 0.938), mat=M["steel_brushed"], parent=root)
    std.rbox("board_juice_groove_r", (0.012, 0.48, 0.005), (-0.33, -0.02, 0.938), mat=M["steel_brushed"], parent=root)

    # 5. Right Drainboard Staging Deck (600 mm width, from X = 0.35 to 1.05)
    std.rbox("prep_drainboard_deck", (0.65, 0.64, 0.025), (0.68, -0.02, 0.885), mat=M["stainless"], parent=root, bev=0.002)

    # 6. Integrated Knife Sanitizing Dip Well (loc X = 0.82)
    # Stainless sanitizing well for chef knives with continuous overflow standpipe
    std.rbox("knife_well_rim", (0.18, 0.25, 0.030), (0.82, -0.02, 0.900), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("knife_well_basin", (0.15, 0.22, 0.240), (0.82, -0.02, 0.770), mat=M["steel_brushed"], parent=root, bev=0.008)
    # Perforated knife rack insert with slots for 6 chef knives
    std.rbox("knife_rack_insert", (0.13, 0.20, 0.015), (0.82, -0.02, 0.885), mat=M["stainless"], parent=root, bev=0.002)
    for ki in range(4):
        ky = -0.08 + ki * 0.05
        std.rbox(f"knife_slot_{ki}", (0.09, 0.008, 0.008), (0.82, ky, 0.890), mat=M["steel_brushed"], parent=root)
    # Continuous water overflow standpipe
    cyl_axis("knife_overflow_pipe", 0.010, 0.200, (0.87, 0.07, 0.790), M["chrome"], root, verts=14)

    # 7. Backsplash & Commercial Gooseneck Swing Faucet
    std.rbox("prep_backsplash", (2.10, 0.030, 0.350), (0, 0.360, 1.050), mat=M["stainless"], parent=root, bev=0.003)
    # Splash-mounted commercial 2-handle faucet with 300 mm gooseneck swing spout (at X = -0.275, between both bowls)
    cyl_axis("prep_faucet_body", 0.022, 0.200, (-0.275, 0.330, 1.000), M["chrome"], root, axis="X", verts=16)
    cyl_axis("prep_handle_hot", 0.016, 0.050, (-0.375, 0.300, 1.000), M["chrome"], root, axis="Y", verts=14)
    cyl_axis("prep_handle_cold", 0.016, 0.050, (-0.175, 0.300, 1.000), M["chrome"], root, axis="Y", verts=14)
    cyl_axis("prep_index_hot", 0.008, 0.005, (-0.375, 0.270, 1.000), M["hot_red"], root, axis="Y", verts=10)
    cyl_axis("prep_index_cold", 0.008, 0.005, (-0.175, 0.270, 1.000), M["cold_blue"], root, axis="Y", verts=10)
    # Gooseneck swing spout arch (reach 280 mm, height 300 mm)
    cyl_axis("prep_gooseneck_vert", 0.010, 0.220, (-0.275, 0.280, 1.120), M["chrome"], root, axis="Z", verts=16)
    cyl_axis("prep_gooseneck_arch", 0.010, 0.260, (-0.275, 0.150, 1.230), M["chrome"], root, axis="Y", verts=16)
    cyl_axis("prep_gooseneck_aerator", 0.013, 0.035, (-0.275, 0.020, 1.180), M["chrome"], root, axis="Z", verts=14)

    # Dedicated small knife well water spigot
    cyl_axis("knife_well_spigot", 0.006, 0.120, (0.82, 0.280, 0.980), M["chrome"], root, axis="Y", verts=12)
    cyl_axis("knife_well_nozzle", 0.008, 0.025, (0.82, 0.220, 0.960), M["chrome"], root, axis="Z", verts=10)

    # Utility Ports
    p_hot = bpy.data.objects.new("PORT_water_hot_1", None)
    p_hot.empty_display_type = "PLAIN_AXES"
    p_hot.location = (-0.375, 0.38, 1.00)
    std._link(p_hot, root)

    p_cold = bpy.data.objects.new("PORT_water_cold_1", None)
    p_cold.empty_display_type = "PLAIN_AXES"
    p_cold.location = (-0.175, 0.38, 1.00)
    std._link(p_cold, root)

    p_drn1 = bpy.data.objects.new("PORT_drain_1", None)
    p_drn1.empty_display_type = "PLAIN_AXES"
    p_drn1.location = (-0.55, -0.02, 0.25)
    std._link(p_drn1, root)

    p_drn2 = bpy.data.objects.new("PORT_drain_2", None)
    p_drn2.empty_display_type = "PLAIN_AXES"
    p_drn2.location = (0.00, -0.02, 0.25)
    std._link(p_drn2, root)

    p_drn_well = bpy.data.objects.new("PORT_drain_well", None)
    p_drn_well.empty_display_type = "PLAIN_AXES"
    p_drn_well.location = (0.87, 0.07, 0.40)
    std._link(p_drn_well, root)

    return root

# ---------------------------------------------------------------- Variant 3: mobile_soak_tank
def build_mobile_soak_tank(x_offset, M):
    root = std.root("sink_station__mobile_soak_tank", loc=(x_offset, 0, 0))

    # Real dimensions: 1.20 m wide, 0.70 m deep, 0.95 m total height.
    # Deep mobile soaking vat on locking swivel casters for carbonized pots, sheet pans, and hood filters.

    # 1. 4 Heavy-Duty Commercial 125 mm Swivel Casters with Locking Foot Brakes
    for cx in (-0.45, 0.45):
        for cy in (-0.25, 0.25):
            # Caster mounting plate & swivel yoke
            std.rbox(f"caster_plate_{cx}_{cy}", (0.10, 0.10, 0.008), (cx, cy, 0.145), mat=M["steel_brushed"], parent=root, bev=0.002)
            cyl_axis(f"caster_kingpin_{cx}_{cy}", 0.020, 0.035, (cx, cy, 0.125), M["steel_brushed"], root, verts=14)
            # Polyurethane non-marking red wheel (Ø125 mm x 38 mm)
            cyl_axis(f"caster_wheel_{cx}_{cy}", 0.062, 0.038, (cx, cy, 0.062), M["caster_poly"], root, axis="Y", verts=22, bev=0.004)
            # Wheel hub and axle nut
            cyl_axis(f"caster_axle_{cx}_{cy}", 0.014, 0.048, (cx, cy, 0.062), M["steel_brushed"], root, axis="Y", verts=12)
            # Foot locking brake pedal
            std.rbox(f"caster_brake_{cx}_{cy}", (0.025, 0.060, 0.030), (cx, cy - 0.045, 0.100), mat=M["steel_brushed"], parent=root, bev=0.002, rot=(math.radians(20), 0, 0))

    # 2. Insulated Double-Walled Stainless Vat Tank (1.10 x 0.65 x 0.68 m at Z = 0.52 m)
    std.rbox("soak_tank_chassis", (1.10, 0.65, 0.680), (0, 0, 0.520), mat=M["stainless"], parent=root, bev=0.008)
    # Heavy reinforced perimeter rim (bullnose edge for strength)
    std.rbox("soak_tank_rim", (1.14, 0.69, 0.040), (0, 0, 0.860), mat=M["stainless"], parent=root, bev=0.004)

    # 3. Ergonomic Tubular Push Handles at Both Ends
    for side, hx, rot_z in (("left", -0.58, math.pi), ("right", 0.58, 0)):
        # Standoff brackets
        for hy in (-0.18, 0.18):
            cyl_axis(f"push_post_{side}_{hy}", 0.014, 0.080, (hx, hy, 0.800), M["stainless"], root, axis="X", verts=14)
        # Full-width transverse push bar with black rubber grip
        cyl_axis(f"push_bar_{side}", 0.013, 0.400, (hx + (0.04 if side == "right" else -0.04), 0, 0.800), M["rubber_black"], root, axis="Y", verts=16)

    # 4. Hinged Split Insulated Stainless Lid (Z = 0.88 m)
    # Rear fixed lid section with stainless piano hinge
    std.rbox("lid_rear_fixed", (1.08, 0.22, 0.025), (0, 0.200, 0.880), mat=M["stainless"], parent=root, bev=0.003)
    cyl_axis("lid_piano_hinge", 0.006, 1.060, (0, 0.090, 0.890), M["chrome"], root, axis="X", verts=14)
    # Front lift-up folding lid with recessed flush lift handle
    std.rbox("lid_front_lift", (1.08, 0.40, 0.025), (0, -0.110, 0.880), mat=M["steel_brushed"], parent=root, bev=0.003)
    std.rbox("lid_recess_handle", (0.16, 0.040, 0.015), (0, -0.250, 0.885), mat=M["stainless"], parent=root, bev=0.002)

    # 5. Perforated Stainless Lift-Out Basket (Interior)
    # Heavy stainless perforated basket with side draining hooks
    std.rbox("soak_basket_body", (0.98, 0.52, 0.480), (0, 0, 0.580), mat=M["steel_brushed"], parent=root, bev=0.008)
    # Dual heavy tubular stainless lift handles
    for side, bx in (("l", -0.42), ("r", 0.42)):
        cyl_axis(f"basket_handle_bar_{side}", 0.010, 0.320, (bx, 0, 0.840), M["stainless"], root, axis="Y", verts=14)
        for by in (-0.14, 0.14):
            cyl_axis(f"basket_handle_post_{side}_{by}", 0.010, 0.050, (bx, by, 0.815), M["stainless"], root, axis="Z", verts=12)
    # Side hanging drainage hooks (rest on tank rim for hands-free basket draining)
    for hx in (-0.46, 0.46):
        std.rbox(f"basket_drain_hook_{hx}", (0.030, 0.040, 0.060), (hx, 0.280, 0.840), mat=M["stainless"], parent=root, bev=0.002)

    # 6. Heated Circulation Manifold & Low-Level Drain Ball Valve
    # Side stainless circulation pump enclosure (right side)
    std.rbox("circulation_pump_box", (0.060, 0.26, 0.220), (0.575, 0.0, 0.380), mat=M["stainless"], parent=root, bev=0.003)
    # Sanitary circulation feed and return triclover pipes
    cyl_axis("circ_pipe_feed", 0.016, 0.140, (0.48, 0.10, 0.420), M["stainless"], root, axis="Y", verts=14)
    cyl_axis("circ_pipe_return", 0.016, 0.140, (0.48, -0.10, 0.420), M["stainless"], root, axis="Y", verts=14)

    # Low-Level 1-1/2" Drain Ball Valve (front bottom center)
    cyl_axis("drain_valve_body", 0.028, 0.070, (0, -0.340, 0.240), M["brass"], root, axis="Y", verts=18, bev=0.002)
    cyl_axis("drain_valve_spout", 0.022, 0.040, (0, -0.375, 0.210), M["brass"], root, axis="Z", verts=16)
    # Bright yellow safety vinyl-coated lever handle (150 mm)
    std.rbox("drain_valve_lever", (0.014, 0.150, 0.020), (0, -0.380, 0.275), mat=M["valve_yellow"], parent=root, bev=0.003)

    # Utility Ports
    p_circ_feed = bpy.data.objects.new("PORT_circulation_feed_1", None)
    p_circ_feed.empty_display_type = "PLAIN_AXES"
    p_circ_feed.location = (0.58, 0.10, 0.42)
    std._link(p_circ_feed, root)

    p_circ_ret = bpy.data.objects.new("PORT_circulation_return_1", None)
    p_circ_ret.empty_display_type = "PLAIN_AXES"
    p_circ_ret.location = (0.58, -0.10, 0.42)
    std._link(p_circ_ret, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0.00, -0.38, 0.18)
    std._link(p_drain, root)

    p_fill = bpy.data.objects.new("PORT_water_hot_1", None)
    p_fill.empty_display_type = "PLAIN_AXES"
    p_fill.location = (0.00, 0.32, 0.88)
    std._link(p_fill, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building sink_station (3 variants)...")
    r_pot   = build_triple_pot_wash(0.0, M)
    r_prep  = build_prep_wash_station(2.8, M)
    r_soak  = build_mobile_soak_tank(5.2, M)
    roots = [r_pot, r_prep, r_soak]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total sink_station tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("sink_station", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED sink_station: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
