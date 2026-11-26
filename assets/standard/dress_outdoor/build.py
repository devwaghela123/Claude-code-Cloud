"""AVITOR Standard Kit: dress_outdoor (Tier 5 B4 Dressing Pack, asset #142).
Curated Indian Urban & Service Yard Outdoor Dressing Groups (Parked Indian Electric Commuter Scooter & Bicycle,
Service Yard Municipal Waste Bins & Hose/Gully Cluster, Architectural Concrete & Corten Trough Planters).

Variants:
  - indian_electric_scooter_and_bicycle: 1850 x 1880 x 1220 mm generic unbranded modern Indian electric commuter scooter
                                         (Ather/Ola/Chetak EV silhouette with 12-inch alloy wheels, step-through floorboard,
                                         LED DRL apron headlamp, digital cockpit screen, stepped dual seat, grab rail,
                                         green-plate EV number plates, and center stand) parked alongside a 700C urban
                                         commuter bicycle locked to a hot-dip galvanized Sheffield bike rack hoop.
  - service_yard_utility_cluster: 1850 x 1100 x 1250 mm exterior compound wall service-yard dressing set featuring
                                  twin 240L EN 840 wheeled HDPE municipal waste segregation bins (Green Wet Waste &
                                  Blue Dry Recyclable Waste with hinged lids, handles, and solid rubber axle wheels),
                                  a wall-mounted powder-coated garden hose reel with 30 m braided green PVC hose &
                                  brass bib-cock tap on standpipe, and a heavy cast-iron rainwater gully trap grating
                                  set in a granite kerb frame.
  - architectural_concrete_planter_row: 2450 x 650 x 880 mm trio of heavy architectural perimeter trough planters
                                        (2x board-formed fair-faced architectural concrete troughs with tie-rod cone
                                        recesses and chamfered plinth shadow-gaps + 1x weathered Corten steel trough)
                                        dressed with clipped Indian boxwood/ficus hedge mounds, ornamental plume grasses,
                                        and white river pebble mulch.

Real dimensions:
  - indian_electric_scooter_and_bicycle: ~1850 x 1880 x 1220 mm (scooter 680 x 1860 x 1160 mm, wheelbase 1340 mm; bike 1740 x 1020 mm).
  - service_yard_utility_cluster: ~1850 x 1100 x 1250 mm (240L EN 840 bins: 580 x 730 x 1070 mm each; gully grate 450 x 450 mm).
  - architectural_concrete_planter_row: ~2450 x 650 x 880 mm (concrete troughs 850 x 450 x 520 mm; Corten trough 600 x 450 x 620 mm).
  - Standards: AIS-156 / CMVR (Indian L2 Electric Two-Wheeler), EN 840-1 (Mobile Waste Containers 240L), IS 1726 (Cast Iron Gully Gratings).

Origin: (0, 0, 0) at ground level centre of each variant group, front facing -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402
import std_indoor as ind  # noqa: E402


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
    return dict(
        ev_paint_teal=std._principled("paint_ev_scooter_slate_teal", S("#2A5C6A"), rough=0.16, metal=0.25, coat=0.85, noise=0.02),
        ev_trim_black=std._principled("plastic_automotive_trim", S("#1A1C1E"), rough=0.45, noise=0.06),
        ev_seat_leather=std._principled("leatherette_saddle_black", S("#161719"), rough=0.52, sheen=0.2, noise=0.08, bump=0.06),
        ev_plate_green=std._principled("plate_indian_ev_green", S("#0E7A3E"), rough=0.35, coat=0.3, noise=0.02),
        alloy_gunmetal=std._principled("alloy_wheel_gunmetal", S("#4A4E54"), rough=0.26, metal=0.90, noise=0.04),
        brake_disc=std.M("steel_brushed"),
        tire_rubber=std.M("rubber"),
        headlamp_led=std.M("led_white"),
        taillamp_red=std._principled("led_taillamp_red", S("#D41818"), rough=0.2, emis=S("#E82020"), emis_s=3.5, noise=0.0),
        amber_turn=std._principled("lens_indicator_amber", S("#E88A10"), rough=0.2, emis=S("#E88A10"), emis_s=1.5, noise=0.0),
        bike_frame_red=std._principled("paint_bicycle_terracotta", S("#B83B28"), rough=0.20, metal=0.3, coat=0.7, noise=0.02),
        saddle_tan=std._principled("leather_saddle_cognac", S("#7A4624"), rough=0.42, noise=0.06),
        galv_steel=std.M("galvanized"),
        chrome=std.M("chrome"),
        brass=std.M("brass"),
        bin_green=std._principled("hdpe_municipal_green", S("#1F6E38"), rough=0.36, noise=0.05),
        bin_blue=std._principled("hdpe_municipal_blue", S("#1456A0"), rough=0.36, noise=0.05),
        hose_green=std._principled("pvc_garden_hose_green", S("#287842"), rough=0.32, coat=0.2, noise=0.05),
        cast_iron=std._principled("cast_iron_asphalt_black", S("#222426"), rough=0.65, metal=0.80, noise=0.14, bump=0.12),
        concrete_board=std._principled("concrete_board_formed", S("#9E9C95"), rough=0.72, noise=0.16, bump=0.14),
        concrete_dark=std._principled("concrete_plinth_charcoal", S("#545658"), rough=0.68, noise=0.12, bump=0.10),
        corten_steel=std._principled("steel_corten_weathered", S("#8E4222"), rough=0.62, metal=0.35, noise=0.18, bump=0.12),
        soil_mulch=std._principled("soil_organic_dark", S("#32261E"), rough=0.88, noise=0.20, bump=0.25),
        pebble_white=std._principled("stone_river_pebble", S("#DCD8CE"), rough=0.58, noise=0.12, bump=0.10),
        foliage_boxwood=std._principled("foliage_indian_ficus_green", S("#3A5F2A"), rough=0.62, sheen=0.25, noise=0.15, bump=0.15),
        foliage_grass=std._principled("foliage_ornamental_sage", S("#56743E"), rough=0.58, sheen=0.3, noise=0.12),
        plume_cream=std._principled("foliage_pennisetum_plume", S("#D8CDB8"), rough=0.82, sheen=0.6, noise=0.18),
        label_white=std._principled("sticker_white_sign", S("#F2F1EC"), rough=0.45, noise=0.02),
    )


# ---------------------------------------------------------------- Variant 1: Indian Electric Scooter & Bicycle
def build_indian_electric_scooter_and_bicycle(x_off, M):
    """Generic unbranded modern Indian electric commuter scooter on center stand + commuter bicycle on Sheffield rack."""
    root = std.root("dress_outdoor__indian_electric_scooter_and_bicycle", loc=(x_off, 0, 0))

    # --- A. Modern Indian Electric Commuter Scooter (at X = -0.360 m, facing -Y, wheelbase 1300 mm)
    sc_g = ind.group("indian_electric_scooter", root)
    sc_g.location = (-0.360, 0.0, 0.0)

    # 1. Front & Rear 12-inch Alloy Wheels & Tubeless Tires (Tire OD = 440 mm -> R=0.165, r=0.055)
    # Front wheel at Y = -0.650 m, Z = 0.220 m; Rear wheel slightly raised on center stand at Y = +0.650 m, Z = 0.232 m
    for wname, wy, wz in (("front", -0.650, 0.220), ("rear", 0.650, 0.232)):
        std.torus(f"scooter_tire_{wname}", 0.165, 0.055, (0, wy, wz),
                  mat=M["tire_rubber"], parent=sc_g, rot=(0, math.pi / 2, 0), major=40, minor=16)
        cyl_axis(f"scooter_rim_{wname}", 0.122, 0.065, (0, wy, wz),
                 mat=M["alloy_gunmetal"], parent=sc_g, axis="X", verts=28, bev=0.004)
        cyl_axis(f"scooter_hub_{wname}", 0.048, 0.088, (0, wy, wz),
                 mat=M["alloy_gunmetal"], parent=sc_g, axis="X", verts=20, bev=0.003)
        # 5 Alloy wheel spokes
        for si in range(5):
            sa = 2 * math.pi * si / 5
            std.rbox(f"scooter_spoke_{wname}_{si}", (0.048, 0.018, 0.115),
                     (0, wy + math.sin(sa) * 0.075, wz + math.cos(sa) * 0.075),
                     mat=M["alloy_gunmetal"], parent=sc_g, rot=(sa, 0, 0), bev=0.002)
        # Ventilated disc brake rotor on left side (-X)
        cyl_axis(f"scooter_disc_{wname}", 0.095, 0.005, (-0.046, wy, wz),
                 mat=M["brake_disc"], parent=sc_g, axis="X", verts=28, bev=0.001)

    # Rear swingarm & hub motor housing + dual rear coil shock absorber
    std.rbox("scooter_swingarm_l", (0.032, 0.380, 0.068), (-0.085, 0.480, 0.235), mat=M["alloy_gunmetal"], parent=sc_g, bev=0.005)
    std.rbox("scooter_swingarm_r", (0.032, 0.380, 0.068), (0.085, 0.480, 0.235), mat=M["alloy_gunmetal"], parent=sc_g, bev=0.005)
    cyl_axis("scooter_rear_shock", 0.026, 0.250, (-0.095, 0.560, 0.355),
             mat=M["bike_frame_red"], parent=sc_g, rot=(math.radians(-18), 0, 0), verts=16, bev=0.002)

    # 2. Heavy-Duty Tubular Steel Center Stand (deployed at Y = +0.120 m, holding rear wheel 12 mm off ground)
    for sx in (-1, 1):
        ind.pipe(f"scooter_center_stand_{sx}",
                 [(sx * 0.095, 0.120, 0.210), (sx * 0.135, 0.090, 0.010), (sx * 0.135, 0.160, 0.010)],
                 0.011, M["ev_trim_black"], sc_g, bend=0.018, res=12)
    cyl_axis("scooter_stand_crossbar", 0.010, 0.240, (0, 0.105, 0.100), mat=M["ev_trim_black"], parent=sc_g, axis="X", verts=12)

    # 3. Flat Battery Floorboard Deck & Underbody Belly Pan (Y = -0.420 to +0.260 m, Z = 0.210 to 0.285 m)
    bm_fb = bmesh.new()
    fb_pts = ind.rrect_pts(0.390, 0.720, 0.090, seg=5, cx=0, cy=-0.080)
    ind.bm_prism(bm_fb, fb_pts, 0.205, 0.275)
    ob_fb = std._mesh_obj("scooter_battery_floorboard", bm_fb, M["ev_trim_black"], sc_g, smooth=True)
    std.bevel(ob_fb, 0.008, 2)
    # Anti-slip rubber floor mat strips on deck
    for sx in (-0.110, 0.0, 0.110):
        std.rbox(f"floorboard_grip_{sx:.2f}", (0.042, 0.460, 0.006), (sx, -0.080, 0.277), mat=M["tire_rubber"], parent=sc_g, bev=0.002)

    # 4. Sculpted Front Apron Shield, Telescopic Front Forks & Front Mudguard
    # Front mudguard over front wheel
    std.rbox("scooter_front_fender", (0.145, 0.280, 0.095), (0, -0.665, 0.395),
             mat=M["ev_paint_teal"], parent=sc_g, rot=(math.radians(16), 0, 0), bev=0.025, seg=3)
    # Telescopic front fork legs
    for sx in (-0.072, 0.072):
        cyl_axis(f"scooter_front_fork_{sx:.3f}", 0.018, 0.480, (sx, -0.595, 0.420),
                 mat=M["alloy_gunmetal"], parent=sc_g, rot=(math.radians(-21), 0, 0), verts=16)

    # Aerodynamic Front Apron Fairing & Inner Leg Shield (lofted from Z = 0.260 m up to Z = 0.920 m)
    bm_ap = bmesh.new()
    ap_rings = [
        (ind.rrect_pts(0.360, 0.160, 0.055, seg=5, cx=0, cy=-0.420), 0.260),
        (ind.rrect_pts(0.420, 0.210, 0.070, seg=5, cx=0, cy=-0.520), 0.480),
        (ind.rrect_pts(0.410, 0.200, 0.065, seg=5, cx=0, cy=-0.560), 0.700),
        (ind.rrect_pts(0.320, 0.150, 0.050, seg=5, cx=0, cy=-0.500), 0.890),
    ]
    ind.bm_loft(bm_ap, ap_rings)
    ob_ap = std._mesh_obj("scooter_front_apron", bm_ap, M["ev_paint_teal"], sc_g, smooth=True)
    std.bevel(ob_ap, 0.008, 2)
    # Flush Apron LED Headlamp Bar & DRL Bezel on Front Apron Face (Y = -0.655 m, Z = 0.620 m)
    std.rbox("scooter_headlamp_bezel", (0.260, 0.024, 0.075), (0, -0.655, 0.620),
             mat=M["ev_trim_black"], parent=sc_g, rot=(math.radians(-14), 0, 0), bev=0.008)
    std.rbox("scooter_headlamp_drl", (0.220, 0.012, 0.042), (0, -0.664, 0.620),
             mat=M["headlamp_led"], parent=sc_g, rot=(math.radians(-14), 0, 0), bev=0.004)
    # Front Green Indian EV High-Security Number Plate (200 x 35 mm below headlamp)
    std.rbox("scooter_front_ev_plate", (0.185, 0.008, 0.036), (0, -0.652, 0.505),
             mat=M["ev_plate_green"], parent=sc_g, rot=(math.radians(-14), 0, 0), bev=0.002)

    # 5. Handlebar Cowl, 7-inch Digital Touchscreen Dash, Rubber Grips, Brake Levers & Rear-View Mirrors
    hz_bar, hy_bar = 0.965, -0.455
    std.rbox("scooter_handlebar_cowl", (0.340, 0.165, 0.110), (0, hy_bar - 0.020, hz_bar),
             mat=M["ev_paint_teal"], parent=sc_g, rot=(math.radians(-18), 0, 0), bev=0.022, seg=3)
    # 7-inch Digital TFT Dashboard Screen facing rider (+Y / upward)
    std.rbox("scooter_tft_dash", (0.165, 0.095, 0.014), (0, hy_bar + 0.035, hz_bar + 0.038),
             mat=std.M("screen_off"), parent=sc_g, rot=(math.radians(38), 0, 0), bev=0.003)
    # Left & Right Handlebar Grips, Brake Levers & Mirrors
    for sx in (-1, 1):
        cyl_axis(f"scooter_grip_{sx}", 0.017, 0.125, (sx * 0.255, hy_bar + 0.010, hz_bar + 0.015),
                 mat=M["tire_rubber"], parent=sc_g, axis="X", verts=16, bev=0.003)
        std.rbox(f"scooter_brake_lever_{sx}", (0.105, 0.012, 0.014), (sx * 0.245, hy_bar - 0.035, hz_bar + 0.015),
                 mat=M["alloy_gunmetal"], parent=sc_g, rot=(0, 0, sx * math.radians(-10)), bev=0.002)
        # Mirror stalk & polygonal mirror housing
        ind.pipe(f"scooter_mirror_stalk_{sx}",
                 [(sx * 0.180, hy_bar, hz_bar + 0.045),
                  (sx * 0.265, hy_bar - 0.010, hz_bar + 0.165),
                  (sx * 0.305, hy_bar - 0.010, hz_bar + 0.185)],
                 0.006, M["ev_trim_black"], sc_g, bend=0.025, res=12)
        std.rbox(f"scooter_mirror_head_{sx}", (0.115, 0.024, 0.068),
                 (sx * 0.320, hy_bar - 0.010, hz_bar + 0.188),
                 mat=M["ev_trim_black"], parent=sc_g, rot=(0, 0, sx * math.radians(12)), bev=0.010)

    # 6. Rear Body Side Panels, Contoured Dual Saddle Seat, Cast Aluminium Grab Rail & Rear Tail Lamp / EV Plate
    bm_rr = bmesh.new()
    rr_rings = [
        (ind.rrect_pts(0.380, 0.620, 0.080, seg=5, cx=0, cy=0.280), 0.265),
        (ind.rrect_pts(0.430, 0.720, 0.100, seg=5, cx=0, cy=0.350), 0.480),
        (ind.rrect_pts(0.390, 0.680, 0.090, seg=5, cx=0, cy=0.360), 0.675),
    ]
    ind.bm_loft(bm_rr, rr_rings)
    ob_rr = std._mesh_obj("scooter_rear_body", bm_rr, M["ev_paint_teal"], sc_g, smooth=True)
    std.bevel(ob_rr, 0.010, 2)

    # Ergonomic Stepped Dual Saddle Seat (Y = -0.080 to +0.640 m, Z = 0.670 to 0.785 m)
    std.rbox("scooter_saddle_front", (0.330, 0.380, 0.088), (0, 0.110, 0.705),
             mat=M["ev_seat_leather"], parent=sc_g, rot=(math.radians(-4), 0, 0), bev=0.028, seg=3)
    std.rbox("scooter_saddle_pillion", (0.310, 0.350, 0.095), (0, 0.435, 0.735),
             mat=M["ev_seat_leather"], parent=sc_g, rot=(math.radians(-3), 0, 0), bev=0.028, seg=3)

    # Cast Aluminium Wrap-Around Pillion Grab Rail (around rear of seat at Y = +0.620 to +0.740 m, Z = 0.755 m)
    ind.pipe("scooter_grab_rail",
             [(-0.155, 0.520, 0.730), (-0.165, 0.715, 0.755), (0.0, 0.755, 0.765), (0.165, 0.715, 0.755), (0.155, 0.520, 0.730)],
             0.014, M["alloy_gunmetal"], sc_g, bend=0.055, res=16)

    # Rear LED Tail Lamp Bar, Turn Indicators, Rear Fender & Green EV Number Plate
    std.rbox("scooter_taillamp_bar", (0.240, 0.025, 0.042), (0, 0.710, 0.640), mat=M["taillamp_red"], parent=sc_g, bev=0.006)
    for sx in (-0.140, 0.140):
        std.rbox(f"scooter_rear_ind_{sx:.2f}", (0.045, 0.022, 0.024), (sx, 0.700, 0.640), mat=M["amber_turn"], parent=sc_g, bev=0.004)
    std.rbox("scooter_rear_fender_stalk", (0.150, 0.080, 0.220), (0, 0.735, 0.480),
             mat=M["ev_trim_black"], parent=sc_g, rot=(math.radians(-24), 0, 0), bev=0.006)
    std.rbox("scooter_rear_ev_plate", (0.200, 0.008, 0.100), (0, 0.775, 0.475),
             mat=M["ev_plate_green"], parent=sc_g, rot=(math.radians(-24), 0, 0), bev=0.002)

    # --- B. Galvanized Sheffield Bicycle Parking Stand + 700C Commuter City Bicycle (at X = +0.420 m)
    bk_g = ind.group("commuter_bicycle_and_rack", root)
    bk_g.location = (0.420, 0.0, 0.0)

    # 1. Galvanized Tubular Steel Sheffield Bike Rack Hoop (Ø50 mm tube, 750 mm span along Y, 820 mm high, at X = -0.140 m)
    rx_s = -0.140
    for sy in (-0.380, 0.380):
        cyl_axis(f"rack_flange_{sy:.2f}", 0.070, 0.012, (rx_s, sy, 0.006), mat=M["galv_steel"], parent=bk_g, verts=24, bev=0.002)
    ind.pipe("sheffield_bike_rack",
             [(rx_s, -0.380, 0.012), (rx_s, -0.380, 0.800), (rx_s, 0.380, 0.800), (rx_s, 0.380, 0.012)],
             0.025, M["galv_steel"], bk_g, bend=0.140, res=24)

    # Heavy-duty U-Lock securing bicycle frame to Sheffield rack
    ind.pipe("bike_u_lock_shackle",
             [(rx_s - 0.010, -0.120, 0.560), (0.045, -0.120, 0.560), (0.045, -0.020, 0.560), (rx_s - 0.010, -0.020, 0.560)],
             0.008, M["ev_trim_black"], bk_g, bend=0.025, res=16)
    cyl_axis("bike_u_lock_crossbar", 0.016, 0.145, (rx_s - 0.010, -0.070, 0.560),
             mat=M["amber_turn"], parent=bk_g, axis="Y", verts=16, bev=0.002)

    # 2. 700C Urban Commuter City Bicycle (centered at X = +0.020 m, Wheelbase = 1060 mm, Wheel R = 0.335 m)
    bx = 0.020
    r_wheel = 0.320
    z_hub = 0.338
    y_fw, y_rw = -0.530, 0.530

    for wname, wy in (("front", y_fw), ("rear", y_rw)):
        # Tire & alloy rim
        std.torus(f"bike_tire_{wname}", r_wheel, 0.018, (bx, wy, z_hub),
                  mat=M["tire_rubber"], parent=bk_g, rot=(0, math.pi / 2, 0), major=48, minor=12)
        std.torus(f"bike_rim_{wname}", r_wheel - 0.014, 0.009, (bx, wy, z_hub),
                  mat=M["chrome"], parent=bk_g, rot=(0, math.pi / 2, 0), major=48, minor=10)
        cyl_axis(f"bike_hub_{wname}", 0.018, 0.095, (bx, wy, z_hub),
                 mat=M["chrome"], parent=bk_g, axis="X", verts=16, bev=0.002)
        # 12 Criss-cross stainless spokes
        for si in range(12):
            sa = math.pi * si / 12
            cyl_axis(f"bike_spoke_{wname}_{si}", 0.0018, 2 * (r_wheel - 0.016),
                     (bx, wy, z_hub), mat=M["chrome"], parent=bk_g, rot=(sa, 0, 0), verts=8, bev=0)

    # Diamond Tubular Steel Frame (Head tube, Top tube, Down tube, Seat tube, Chainstays, Seatstays)
    p_ht_top = (bx, -0.390, 0.780)
    p_ht_bot = (bx, -0.425, 0.630)
    p_bb     = (bx, 0.080, 0.305)
    p_st_top = (bx, 0.215, 0.775)
    ind.pipe("bike_head_tube", [p_ht_bot, p_ht_top], 0.017, M["bike_frame_red"], bk_g, res=16)
    ind.pipe("bike_top_tube", [p_ht_top, p_st_top], 0.014, M["bike_frame_red"], bk_g, res=16)
    ind.pipe("bike_down_tube", [p_ht_bot, p_bb], 0.016, M["bike_frame_red"], bk_g, res=16)
    ind.pipe("bike_seat_tube", [p_bb, p_st_top], 0.015, M["bike_frame_red"], bk_g, res=16)

    # Front fork legs + Rear stays
    for sx in (-1, 1):
        ind.pipe(f"bike_fork_{sx}",
                 [p_ht_bot, (bx + sx * 0.048, -0.455, 0.560), (bx + sx * 0.048, y_fw, z_hub)],
                 0.011, M["bike_frame_red"], bk_g, bend=0.030, res=12)
        ind.pipe(f"bike_chainstay_{sx}",
                 [p_bb, (bx + sx * 0.052, y_rw, z_hub)], 0.010, M["bike_frame_red"], bk_g, res=12)
        ind.pipe(f"bike_seatstay_{sx}",
                 [p_st_top, (bx + sx * 0.052, y_rw, z_hub)], 0.009, M["bike_frame_red"], bk_g, res=12)

    # Crankset, Chainring, Pedals & Rear Pannier Carrier Rack
    cyl_axis("bike_chainring", 0.085, 0.006, (bx + 0.032, 0.080, 0.305), mat=M["chrome"], parent=bk_g, axis="X", verts=28, bev=0.001)
    for sx, cz_p in ((-1, -0.155), (1, 0.155)):
        std.rbox(f"bike_crank_arm_{sx}", (0.010, 0.022, 0.170), (bx + sx * 0.042, 0.080, 0.305 + cz_p / 2),
                 mat=M["chrome"], parent=bk_g, bev=0.002)
        std.rbox(f"bike_pedal_{sx}", (0.085, 0.065, 0.018), (bx + sx * 0.090, 0.080, 0.305 + cz_p),
                 mat=M["ev_trim_black"], parent=bk_g, bev=0.002)

    # Chrome Seatpost & Cognac Leather Saddle
    ind.pipe("bike_seatpost", [p_st_top, (bx, 0.240, 0.895)], 0.012, M["chrome"], bk_g, res=12)
    std.rbox("bike_leather_saddle", (0.155, 0.265, 0.052), (bx, 0.250, 0.915),
             mat=M["saddle_tan"], parent=bk_g, rot=(math.radians(-4), 0, 0), bev=0.018, seg=3)

    # Quill Stem, Swept-Back City Handlebar, Cognac Grips & Brass Bell
    ind.pipe("bike_quill_stem", [p_ht_top, (bx, -0.370, 0.925), (bx, -0.435, 0.945)],
             0.012, M["chrome"], bk_g, bend=0.025, res=12)
    ind.pipe("bike_city_handlebar",
             [(bx - 0.275, -0.365, 0.955), (bx - 0.140, -0.435, 0.945),
              (bx + 0.140, -0.435, 0.945), (bx + 0.275, -0.365, 0.955)],
             0.011, M["chrome"], bk_g, bend=0.045, res=16)
    for sx in (-1, 1):
        cyl_axis(f"bike_bar_grip_{sx}", 0.015, 0.110, (bx + sx * 0.240, -0.382, 0.952),
                 mat=M["saddle_tan"], parent=bk_g, rot=(0, math.radians(90), sx * math.radians(-26)), verts=16, bev=0.003)
    cyl_axis("bike_brass_bell", 0.022, 0.018, (bx - 0.130, -0.435, 0.968), mat=M["brass"], parent=bk_g, verts=20, bev=0.004)

    # Rear tubular steel pannier rack over rear wheel
    std.rbox("bike_pannier_deck", (0.135, 0.360, 0.012), (bx, 0.490, 0.715), mat=M["ev_trim_black"], parent=bk_g, bev=0.003)
    for sx in (-0.060, 0.060):
        ind.pipe(f"bike_pannier_strut_{sx:.2f}", [(bx + sx, 0.530, z_hub), (bx + sx, 0.560, 0.715)],
                 0.006, M["ev_trim_black"], bk_g, res=8)

    return root


# ---------------------------------------------------------------- Variant 2: Service Yard Utility Cluster
def build_service_yard_utility_cluster(x_off, M):
    """Twin 240L wheeled municipal waste bins (green/blue), wall garden hose reel + standpipe tap & cast-iron gully trap."""
    root = std.root("dress_outdoor__service_yard_utility_cluster", loc=(x_off, 0, 0))

    # --- A. Twin 240L EN 840 Wheeled HDPE Municipal Waste Segregation Bins (Green Wet Waste & Blue Dry Waste)
    #     Placed at X = -0.560 m and X = +0.080 m, Y = +0.060 m
    for bname, bx, bmat, yaw_deg in [
        ("waste_bin_green_wet", -0.560, M["bin_green"], 3.0),
        ("waste_bin_blue_dry",   0.080, M["bin_blue"], -4.0),
    ]:
        bg = ind.group(bname, root)
        bg.location = (bx, 0.060, 0.0)
        bg.rotation_euler = (0, 0, math.radians(yaw_deg))

        # Tapered 240L HDPE body (bottom 450 x 510 mm at Z=0.060, top rim 580 x 620 mm at Z=0.985 m)
        bm_b = bmesh.new()
        b_rings = [
            (ind.rrect_pts(0.450, 0.500, 0.045, seg=5, cx=0, cy=0.0), 0.065),
            (ind.rrect_pts(0.545, 0.590, 0.055, seg=5, cx=0, cy=-0.015), 0.940),
            (ind.rrect_pts(0.580, 0.630, 0.060, seg=5, cx=0, cy=-0.020), 0.965),
            (ind.rrect_pts(0.580, 0.630, 0.060, seg=5, cx=0, cy=-0.020), 0.990),
        ]
        ind.bm_loft(bm_b, b_rings)
        ob_b = std._mesh_obj(f"{bname}_body", bm_b, bmat, bg, smooth=True)
        std.bevel(ob_b, 0.005, 2)

        # Front DIN comb-lift receiver lip & vertical reinforcing ribs on front face
        std.rbox(f"{bname}_comb_lip", (0.520, 0.036, 0.042), (0, -0.340, 0.968), mat=bmat, parent=bg, bev=0.004)
        for rx in (-0.180, -0.060, 0.060, 0.180):
            std.rbox(f"{bname}_front_rib_{rx:.2f}", (0.014, 0.022, 0.065), (rx, -0.330, 0.945), mat=bmat, parent=bg, bev=0.002)

        # Hinged Domed HDPE Lid with twin grab handles & rear hinge barrel + push-bar handle
        std.rbox(f"{bname}_hinged_lid", (0.576, 0.640, 0.055),
                 (0, -0.010, 1.020), mat=bmat, parent=bg, rot=(math.radians(-2), 0, 0), bev=0.018, seg=3)
        for sx in (-0.175, 0.175):
            std.rbox(f"{bname}_lid_handle_{sx:.2f}", (0.095, 0.032, 0.022),
                     (sx, -0.295, 1.052), mat=bmat, parent=bg, bev=0.004)
        cyl_axis(f"{bname}_rear_pushbar", 0.016, 0.560, (0, 0.345, 0.995), mat=bmat, parent=bg, axis="X", verts=16, bev=0.003)

        # Solid Rubber Ø200 mm Wheels on Galvanized Rear Axle (Y = +0.235 m, Z = 0.100 m)
        cyl_axis(f"{bname}_axle", 0.011, 0.570, (0, 0.235, 0.100), mat=M["galv_steel"], parent=bg, axis="X", verts=16)
        for sx in (-1, 1):
            wx = sx * 0.265
            cyl_axis(f"{bname}_wheel_tire_{sx}", 0.100, 0.048, (wx, 0.235, 0.100),
                     mat=M["tire_rubber"], parent=bg, axis="X", verts=28, bev=0.006)
            cyl_axis(f"{bname}_wheel_rim_{sx}", 0.058, 0.052, (wx, 0.235, 0.100),
                     mat=M["ev_trim_black"], parent=bg, axis="X", verts=20, bev=0.002)

        # Swachh Bharat / Waste Segregation Pictogram Sticker on Front Face
        std.rbox(f"{bname}_seg_sticker", (0.210, 0.003, 0.260), (0, -0.312, 0.620), mat=M["label_white"], parent=bg, bev=0)
        std.rbox(f"{bname}_seg_header", (0.190, 0.004, 0.048), (0, -0.313, 0.710), mat=bmat, parent=bg, bev=0)

    # --- B. Wall-Mounted Garden Hose Reel + Galvanized Standpipe with Brass Bib-Cock Tap (at X = +0.640 m)
    hr_g = ind.group("wall_hose_and_standpipe", root)
    hr_g.location = (0.640, 0.120, 0.0)

    # Wall mounting bracket plate & tubular support arms (at Z = 0.750 m, back plane at Y = +0.220 m)
    std.rbox("hose_wall_plate", (0.220, 0.016, 0.340), (0, 0.220, 0.750), mat=M["concrete_dark"], parent=hr_g, bev=0.003)
    for sx in (-0.165, 0.165):
        ind.pipe(f"hose_bracket_arm_{sx:.3f}",
                 [(sx * 0.55, 0.215, 0.840), (sx, 0.0, 0.750), (sx * 0.55, 0.215, 0.660)],
                 0.012, M["concrete_dark"], hr_g, bend=0.030, res=12)

    # Revolving Hose Reel Drum & Coiled 30m Braided Green PVC Garden Hose
    cyl_axis("hose_reel_axle", 0.016, 0.360, (0, 0.0, 0.750), mat=M["galv_steel"], parent=hr_g, axis="X", verts=16)
    for sx in (-0.145, 0.145):
        cyl_axis(f"hose_reel_disc_{sx:.3f}", 0.210, 0.010, (sx, 0.0, 0.750),
                 mat=M["concrete_dark"], parent=hr_g, axis="X", verts=36, bev=0.002)
    for ci in range(8):
        cx_h = -0.118 + ci * 0.033
        for r_l in (0.105, 0.135, 0.165):
            std.torus(f"garden_hose_coil_{ci}_{r_l:.3f}", r_l, 0.014, (cx_h, 0.0, 0.750),
                      mat=M["hose_green"], parent=hr_g, rot=(0, math.pi / 2, 0), major=32, minor=10)
    # Winding crank handle on right side + Brass spray gun hanging on hook
    cyl_axis("hose_crank_handle", 0.014, 0.095, (0.210, -0.110, 0.750), mat=M["ev_trim_black"], parent=hr_g, axis="X", verts=16, bev=0.003)

    # Galvanized Water Standpipe Riser + Brass Bib-Cock Garden Tap + Leader Hose (at X = -0.220 m relative to hr_g)
    cyl_axis("water_standpipe_riser", 0.016, 0.860, (-0.230, 0.195, 0.430), mat=M["galv_steel"], parent=hr_g, axis="Z", verts=16)
    cyl_axis("standpipe_elbow", 0.021, 0.055, (-0.230, 0.175, 0.855), mat=M["galv_steel"], parent=hr_g, axis="Y", verts=16, bev=0.002)
    # Brass Bib-Cock Tap with T-handle
    cyl_axis("brass_bibcock_body", 0.016, 0.085, (-0.230, 0.125, 0.855), mat=M["brass"], parent=hr_g, axis="Y", verts=16, bev=0.002)
    cyl_axis("brass_bibcock_spout", 0.013, 0.055, (-0.230, 0.092, 0.830),
             mat=M["brass"], parent=hr_g, rot=(math.radians(25), 0, 0), verts=16, bev=0.002)
    cyl_axis("brass_bibcock_stem", 0.010, 0.042, (-0.230, 0.125, 0.880), mat=M["brass"], parent=hr_g, axis="Z", verts=12)
    cyl_axis("brass_bibcock_tee", 0.007, 0.075, (-0.230, 0.125, 0.902), mat=M["brass"], parent=hr_g, axis="X", verts=12, bev=0.002)
    # Flexible green leader hose curving from tap spout into reel axle
    ind.pipe("hose_leader_pipe",
             [(-0.230, 0.082, 0.805), (-0.230, 0.040, 0.660), (-0.175, 0.0, 0.750)],
             0.011, M["hose_green"], hr_g, bend=0.045, res=16)

    # --- C. Cast-Iron Rainwater Gully Trap Grating in Granite Sump Surround (on ground at X = +0.580 m, Y = -0.220 m)
    gt_g = ind.group("rainwater_gully_trap", root)
    gt_g.location = (0.580, -0.220, 0.0)
    # Raised granite kerb surround frame (520 x 520 x 45 mm with central 400 x 400 mm sump opening)
    outer_k = ind.rrect_pts(0.520, 0.520, 0.016, seg=2)
    inner_k = ind.rrect_pts(0.400, 0.400, 0.008, seg=2)
    ind.mesh("gully_granite_kerb", lambda bm: ind.bm_ring(bm, outer_k, inner_k, 0.0, 0.045),
             mat=M["concrete_board"], parent=gt_g, bev=0.003, seg=2)
    # Dark sump pit bottom plate
    std.rbox("gully_sump_floor", (0.410, 0.410, 0.008), (0, 0, 0.004), mat=M["ev_trim_black"], parent=gt_g, bev=0)
    # Heavy-duty IS 1726 Cast-Iron Hinged Slotted Gully Grating (396 x 396 x 28 mm at Z = 0.030 m)
    outer_ci = ind.rrect_pts(0.396, 0.396, 0.006, seg=2)
    inner_ci = ind.rrect_pts(0.340, 0.340, 0.004, seg=2)
    ind.mesh("gully_cast_iron_frame", lambda bm: ind.bm_ring(bm, outer_ci, inner_ci, 0.018, 0.042),
             mat=M["cast_iron"], parent=gt_g, bev=0.002, seg=2)
    std.rbox("gully_center_spine", (0.350, 0.026, 0.022), (0, 0, 0.030), mat=M["cast_iron"], parent=gt_g, bev=0.002)
    for gi in range(9):
        gx_bar = -0.144 + gi * 0.036
        std.rbox(f"gully_grate_bar_{gi}", (0.018, 0.350, 0.020), (gx_bar, 0, 0.030), mat=M["cast_iron"], parent=gt_g, bev=0.002)

    return root


# ---------------------------------------------------------------- Variant 3: Architectural Concrete Planter Row
def build_architectural_concrete_planter_row(x_off, M):
    """Trio of heavy architectural board-formed concrete and Corten steel trough planters for building perimeters."""
    root = std.root("dress_outdoor__architectural_concrete_planter_row", loc=(x_off, 0, 0))

    # Helper to build a board-formed concrete trough planter (860 x 460 x 520 mm)
    def _build_concrete_trough(name, cx, M):
        pg = ind.group(name, root)
        pg.location = (cx, 0, 0)
        w, d, h = 0.860, 0.460, 0.520
        plinth_h = 0.045
        wall_t = 0.055

        # Recessed dark concrete shadow-gap toe-kick plinth (780 x 380 x 45 mm)
        std.rbox(f"{name}_plinth", (w - 0.080, d - 0.080, plinth_h), (0, 0, plinth_h / 2),
                 mat=M["concrete_dark"], parent=pg, bev=0.003)
        # Main trough base floor slab
        std.rbox(f"{name}_floor", (w, d, 0.060), (0, 0, plinth_h + 0.030), mat=M["concrete_board"], parent=pg, bev=0.004)
        # Thick monolithic perimeter walls with bevelled top lip
        outer_p = ind.rrect_pts(w, d, 0.012, seg=3)
        inner_p = ind.rrect_pts(w - 2 * wall_t, d - 2 * wall_t, 0.008, seg=3)
        ind.mesh(f"{name}_walls", lambda bm: ind.bm_ring(bm, outer_p, inner_p, plinth_h + 0.020, h),
                 mat=M["concrete_board"], parent=pg, bev=0.004, seg=2)

        # Architectural horizontal V-groove formwork joint reveal lines & form-tie cone dimples on front/back
        for gz in (0.195, 0.355):
            for sy in (-1, 1):
                std.rbox(f"{name}_vgroove_{sy}_{gz:.2f}", (w + 0.003, 0.006, 0.006),
                         (0, sy * (d / 2), gz), mat=M["concrete_dark"], parent=pg, bev=0.001)
        for tx_cone in (-0.260, 0.260):
            for gz in (0.140, 0.420):
                for sy in (-1, 1):
                    cyl_axis(f"{name}_tie_cone_{tx_cone:.2f}_{gz:.2f}_{sy}", 0.014, 0.008,
                             (tx_cone, sy * (d / 2), gz), mat=M["concrete_dark"], parent=pg, axis="Y", verts=16, bev=0.001)

        # Organic soil bed + river pebble mulch layer at Z = h - 0.045 m
        z_soil = h - 0.045
        std.rbox(f"{name}_soil_bed", (w - 2 * wall_t - 0.004, d - 2 * wall_t - 0.004, 0.040),
                 (0, 0, z_soil - 0.015), mat=M["soil_mulch"], parent=pg, bev=0.004)
        # Sculpted river pebbles scattered across soil bed
        for pi, (px_p, py_p, pr) in enumerate([
            (-0.31, -0.11, 0.026), (-0.24, 0.10, 0.022), (-0.12, -0.12, 0.024),
            (0.02, 0.11, 0.025), (0.15, -0.10, 0.022), (0.28, 0.09, 0.026), (0.32, -0.08, 0.020),
        ]):
            std.rbox(f"{name}_pebble_{pi}", (pr * 1.6, pr * 1.3, pr * 0.75),
                     (px_p, py_p, z_soil + 0.008), mat=M["pebble_white"], parent=pg,
                     rot=(0, 0, pi * 0.7), bev=0.008, seg=3)

        # Clipped Architectural Ficus / Boxwood Hedge Mounds + Woody Stems (rising to Z = 0.840 m)
        for mi, (mx_m, my_m, mw, md, mh) in enumerate([
            (-0.220, -0.010, 0.340, 0.290, 0.290),
            (0.0,     0.015, 0.370, 0.310, 0.330),
            (0.220,  -0.010, 0.340, 0.290, 0.285),
        ]):
            cyl_axis(f"{name}_stem_{mi}", 0.016, 0.120, (mx_m, my_m, z_soil + 0.050),
                     mat=M["saddle_tan"], parent=pg, verts=12, bev=0)
            # Multi-lobed organic clipped canopy mound
            std.rbox(f"{name}_hedge_core_{mi}", (mw, md, mh),
                     (mx_m, my_m, z_soil + 0.055 + mh / 2),
                     mat=M["foliage_boxwood"], parent=pg, rot=(0, 0, (mi - 1) * 0.08), bev=0.095, seg=4)
            std.rbox(f"{name}_hedge_crown_{mi}", (mw * 0.78, md * 0.78, mh * 0.65),
                     (mx_m + 0.015 * (mi - 1), my_m - 0.010, z_soil + 0.115 + mh * 0.60),
                     mat=M["foliage_grass"], parent=pg, rot=(0.06, -0.05, mi * 0.3), bev=0.075, seg=3)
        return pg

    # 1. Left & Right Board-Formed Concrete Trough Planters (at X = -0.800 m and X = +0.800 m)
    _build_concrete_trough("concrete_trough_left", -0.800, M)
    _build_concrete_trough("concrete_trough_right", 0.800, M)

    # 2. Center Tall Weathered Corten Steel Accent Trough Planter (620 x 480 x 600 mm at X = 0.0)
    cg = ind.group("corten_trough_center", root)
    cg.location = (0.0, 0.0, 0.0)
    cw, cd, ch = 0.620, 0.480, 0.600
    c_plinth = 0.040
    c_wall = 0.038

    std.rbox("corten_plinth", (cw - 0.060, cd - 0.060, c_plinth), (0, 0, c_plinth / 2),
             mat=M["concrete_dark"], parent=cg, bev=0.002)
    std.rbox("corten_floor", (cw, cd, 0.040), (0, 0, c_plinth + 0.020), mat=M["corten_steel"], parent=cg, bev=0.003)
    outer_c = ind.rrect_pts(cw, cd, 0.006, seg=2)
    inner_c = ind.rrect_pts(cw - 2 * c_wall, cd - 2 * c_wall, 0.004, seg=2)
    ind.mesh("corten_walls", lambda bm: ind.bm_ring(bm, outer_c, inner_c, c_plinth + 0.015, ch),
             mat=M["corten_steel"], parent=cg, bev=0.0025, seg=2)
    # Folded heavy-gauge Corten top flange lip
    outer_lip = ind.rrect_pts(cw + 0.012, cd + 0.012, 0.006, seg=2)
    ind.mesh("corten_top_flange", lambda bm: ind.bm_ring(bm, outer_lip, inner_c, ch - 0.018, ch + 0.004),
             mat=M["corten_steel"], parent=cg, bev=0.002, seg=2)

    # White pebble mulch bed inside Corten trough at Z = 0.560 m
    z_csoil = ch - 0.038
    std.rbox("corten_pebble_bed", (cw - 2 * c_wall - 0.004, cd - 2 * c_wall - 0.004, 0.035),
             (0, 0, z_csoil - 0.012), mat=M["pebble_white"], parent=cg, bev=0.004)

    # Ornamental Fountain Grass (Pennisetum) Clumps & Cream Flower Plumes rising from Corten trough (to Z = 0.880 m)
    for ci, (cx_g, cy_g) in enumerate([(-0.155, -0.020), (0.0, 0.025), (0.155, -0.020)]):
        # Dense basal tussock mound
        std.rbox(f"grass_tussock_{ci}", (0.210, 0.195, 0.160),
                 (cx_g, cy_g, z_csoil + 0.070), mat=M["foliage_grass"], parent=cg, bev=0.065, seg=3)
        # 8 Arching grass blades & 3 feathery cream seed plumes per clump
        for bi in range(8):
            ba = 2 * math.pi * bi / 8 + ci * 0.4
            dx_b, dy_b = math.cos(ba), math.sin(ba)
            ind.pipe(f"grass_blade_{ci}_{bi}",
                     [(cx_g + dx_b * 0.02, cy_g + dy_b * 0.02, z_csoil + 0.04),
                      (cx_g + dx_b * 0.09, cy_g + dy_b * 0.09, z_csoil + 0.21),
                      (cx_g + dx_b * 0.16, cy_g + dy_b * 0.16, z_csoil + 0.25)],
                     0.005, M["foliage_grass"], cg, bend=0.050, res=8)
        for pi in range(3):
            pa = 2 * math.pi * pi / 3 + ci * 0.5
            px_d, py_d = math.cos(pa) * 0.065, math.sin(pa) * 0.065
            ind.pipe(f"plume_stalk_{ci}_{pi}",
                     [(cx_g, cy_g, z_csoil + 0.06), (cx_g + px_d, cy_g + py_d, z_csoil + 0.24)],
                     0.003, M["foliage_grass"], cg, res=8)
            cyl_axis(f"plume_head_{ci}_{pi}", 0.015, 0.095,
                     (cx_g + px_d * 1.25, cy_g + py_d * 1.25, z_csoil + 0.275),
                     mat=M["plume_cream"], parent=cg,
                     rot=(py_d * 2.5, -px_d * 2.5, 0), verts=14, bev=0.006)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building dress_outdoor (3 variants)...")
    r_scooter  = build_indian_electric_scooter_and_bicycle(-2.25, M)
    r_utility  = build_service_yard_utility_cluster(0.0, M)
    r_planters = build_architectural_concrete_planter_row(2.55, M)
    roots = [r_scooter, r_utility, r_planters]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total dress_outdoor tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("dress_outdoor", roots, here=HERE,
                    proof_views=((-34, 16), (0, 10), (145, 16)),
                    res=720, samples=48, extra_dist=1.18)
    elapsed = time.time() - t0
    print(f"FINISHED dress_outdoor: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
