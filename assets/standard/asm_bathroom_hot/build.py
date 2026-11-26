r"""asm_bathroom_hot: Tier 5 B2 System Assembly (#120).
AVITOR hot-water side assembly: storage tank to rain shower and vanity basin.

3 Distinct Variants:
  1. STD_asm_bathroom_hot__single_bathroom_300l_loop (x = 0.0)
     - 300L AVITOR hot-water storage tank (`hw_tank`, Ø620 x 1640 mm, warm grey powder-coat jacket,
       dark domed caps, crimson band, combined T/P dial gauge, T&P relief valve) in utility alcove.
     - Connected via crimson-red insulated 60°C hot-water supply and cobalt-blue cold-water feed pipes
       through wall fire-stop sleeves with rubber grommets to a cutaway limestone luxury wet-room
       featuring a thermostatic ceiling rain shower (`shower_set`) and monolithic travertine vanity
       basin (`vanity_basin`).
  2. STD_asm_bathroom_hot__dual_ensuite_recirculation_manifold (x = 4.6)
     - 300L AVITOR hot-water tank with bronze inline domestic hot-water (DHW) recirculation pump,
       brass thermostatic mixing valve (TMV blending 60°C storage with cold bypass to safe 48°C delivery),
       check valves, pressure gauges, and dual 4-port brass branch headers feeding back-to-back Master
       and Guest bathrooms across a central cutaway plumbing chase wall.
  3. STD_asm_bathroom_hot__spa_hydro_jacuzzi_header (x = 9.8)
     - High-flow 500L AVITOR hot-water storage tank (`hw_tank`, Ø750 x 1740 mm) with high-capacity
       booster pump & 2" brass distribution manifold feeding a multi-station commercial spa shower wall
       (2x thermostatic rain shower columns) and heated hydrotherapy whirlpool jacuzzi (`jacuzzi`)
       high-flow fill manifold.

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/asm_bathroom_hot/build.py"
"""
import math
import os
import subprocess
import sys
import time

import bpy
import bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
STD_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(STD_DIR, "..", ".."))
sys.path.insert(0, os.path.join(STD_DIR, "_lib"))

import std  # noqa: E402
import std_indoor as ind  # noqa: E402

PI = math.pi
WORDMARK = os.path.join(REPO, "film", "brand", "avitor_wordmark-R_black.png")


# ---------------------------------------------------------------- Materials
def get_materials():
    S = std._srgb
    P = std._principled
    return dict(
        # AVITOR Tank & MEP Metals
        avitor_coat=std.M("powder_coat"),
        avitor_cap=std.M("powder_coat_dark"),
        tank_red_band=P("bh_tank_red_band", S("#B5121B"), rough=0.35, noise=0.04, bump=0.05),
        brass=std.M("brass"),
        bronze_pump=P("bh_bronze_pump", S("#8E683A"), rough=0.28, metal=1.0, noise=0.05),
        stainless=std.M("stainless"),
        chrome=std.M("chrome"),
        steel=std.M("steel_brushed"),
        galv=std.M("galvanized"),
        copper=std.M("copper"),
        black=std.M("black_plastic"),
        rubber=std.M("rubber"),

        # Saturated Hot / Cold / Recirc / Mixed Pipe Jackets
        hw_supply_red=P("bh_hw_supply_red", S("#C81E24"), rough=0.32, coat=0.25,
                        emis=S("#C81E24"), emis_s=0.22, noise=0.04),
        hw_recirc_orange=P("bh_hw_recirc_orange", S("#D95B16"), rough=0.34, coat=0.20,
                           emis=S("#D95B16"), emis_s=0.18, noise=0.04),
        cw_feed_blue=P("bh_cw_feed_blue", S("#0E54C8"), rough=0.32, coat=0.25,
                       emis=S("#0E54C8"), emis_s=0.22, noise=0.04),
        drain_pvc=std.M("upvc_grey"),

        # Architectural Bathroom & Spa Finishes
        tile_limestone=P("bh_tile_limestone", S("#DDD7CB"), rough=0.45, noise=0.08, bump=0.04),
        tile_terrazzo=P("bh_tile_terrazzo", S("#CBC6BC"), rough=0.35, coat=0.25, noise=0.08),
        tile_slate=P("bh_tile_slate", S("#383B3E"), rough=0.52, noise=0.08, bump=0.05),
        wall_cut_edge=P("bh_wall_cut_edge", S("#B8B2A6"), rough=0.75, noise=0.06),
        travertine=P("bh_travertine_stone", S("#D4C4AB"), rough=0.42, noise=0.07),
        teak_wood=P("bh_teak_deck", S("#7C4A26"), rough=0.45, noise=0.08),
        walnut_wood=P("bh_walnut_vanity", S("#422A1D"), rough=0.42, noise=0.06),
        ceramic_white=P("bh_ceramic_white", S("#F4F4F1"), rough=0.12, coat=0.8, noise=0.02),
        acrylic_white=P("bh_acrylic_white", S("#F6F7F9"), rough=0.06, coat=1.0, noise=0.01),
        water_cyan=P("bh_water_cyan", S("#2D9CB8"), rough=0.03, trans=0.85, ior=1.33, noise=0.0),
        glass_clear=P("bh_glass_clear", (0.96, 0.98, 0.97), rough=0.03, trans=0.88, alpha=0.42, ior=1.50, noise=0.0),
        mirror=P("bh_mirror", (0.98, 0.98, 0.98), rough=0.01, metal=1.0, noise=0.0),
        led_warm=P("bh_led_warm", (1.0, 0.92, 0.76), rough=0.2, emis=(1.0, 0.90, 0.72), emis_s=8.0, noise=0.0),
        gauge_face=P("bh_gauge_face", S("#F5F4EE"), rough=0.30, noise=0.0),
    )


# ---------------------------------------------------------------- Geometry Helpers
def cyl_axis(name, r, h, loc, mat, parent, axis="Z", verts=20, bev=0.0015):
    rot = {"Z": (0, 0, 0), "X": (0, PI / 2, 0), "Y": (PI / 2, 0, 0)}[axis]
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=2)


def routed_pipe(name, pts, r, mat, parent, bend_r=0.07, res=12):
    return ind.pipe(name, pts, r, mat, parent, bend=bend_r, res=res)


def build_avitor_hw_tank(name, loc, litres, M, parent):
    """Builds a high-detail AVITOR hot-water storage tank (300L: Ø620x1640 or 500L: Ø750x1740) at loc."""
    grp = ind.group(name, parent)
    grp.location = loc

    is_500 = (litres == 500)
    R = 0.375 if is_500 else 0.310
    H_top = 1.740 if is_500 else 1.640
    z_leg = 0.100
    z_bot_rim = 0.160
    z_top_rim = H_top - 0.085
    z_mid = (z_bot_rim + z_top_rim) / 2
    h_cyl = z_top_rim - z_bot_rim

    # 1. Three steel legs + rubber levelling feet + reinforced concrete equipment pad
    std.rbox(name + "_equip_pad", (R * 2.35, R * 2.35, 0.060), (0, 0, 0.030), mat=M["wall_cut_edge"], parent=grp, bev=0.004)
    for k, ang_d in enumerate((60, 180, 300)):
        a = math.radians(ang_d)
        lx, ly = R * 0.65 * math.sin(a), -R * 0.65 * math.cos(a)
        std.rbox(f"{name}_leg_{k}", (0.042, 0.042, 0.110), (lx, ly, 0.115), mat=M["avitor_cap"], parent=grp, bev=0.003, rot=(0, 0, a))
        cyl_axis(f"{name}_foot_{k}", 0.028, 0.014, (lx, ly, 0.067), M["rubber"], grp, axis="Z", verts=16)

    # 2. Main Powder-Coated Cylindrical Jacket + Dark Domed Top & Bottom Caps
    cyl_axis(name + "_jacket", R, h_cyl, (0, 0, z_mid + 0.060), M["avitor_coat"], grp, axis="Z", verts=40, bev=0.002)
    cyl_axis(name + "_cap_top", R + 0.003, 0.115, (0, 0, z_top_rim + 0.060 + 0.035), M["avitor_cap"], grp, axis="Z", verts=40, bev=0.035)
    cyl_axis(name + "_cap_bot", R + 0.003, 0.095, (0, 0, z_bot_rim + 0.060 - 0.025), M["avitor_cap"], grp, axis="Z", verts=40, bev=0.028)
    # Rolled beads at cap seams
    std.torus(name + "_bead_top", R + 0.004, 0.004, (0, 0, z_top_rim + 0.035), mat=M["avitor_cap"], parent=grp, major=40, minor=8)
    std.torus(name + "_bead_bot", R + 0.004, 0.004, (0, 0, z_bot_rim + 0.085), mat=M["avitor_cap"], parent=grp, major=40, minor=8)

    # 3. Signature Crimson Hot-Water Band & Combined T/P Dial Gauge on Front (-Y)
    z_band = z_bot_rim + 0.060 + 0.72 * h_cyl
    cyl_axis(name + "_red_band", R + 0.002, 0.105, (0, 0, z_band), M["tank_red_band"], grp, axis="Z", verts=40, bev=0.002)
    if os.path.exists(WORDMARK):
        std.image_plane(name + "_wordmark", WORDMARK, 0.24, 0.058, (0, -R - 0.003, z_band + 0.13), parent=grp, rot=(PI / 2, 0, 0))

    # T/P Dial Gauge below band
    z_gauge = z_band - 0.16
    cyl_axis(name + "_gauge_stem", 0.010, 0.035, (0, -R - 0.015, z_gauge), M["brass"], grp, axis="Y", verts=14)
    cyl_axis(name + "_gauge_case", 0.048, 0.026, (0, -R - 0.035, z_gauge), M["stainless"], grp, axis="Y", verts=24, bev=0.003)
    cyl_axis(name + "_gauge_face", 0.042, 0.004, (0, -R - 0.048, z_gauge), M["gauge_face"], grp, axis="Y", verts=24, bev=0.0005)
    std.rbox(name + "_gauge_needle", (0.003, 0.002, 0.032), (-0.006, -R - 0.051, z_gauge + 0.006),
             mat=M["tank_red_band"], parent=grp, rot=(0, math.radians(-35), 0), bev=0.0004)

    # 4. Top Hot-Water Outlet Boss & Brass Union + Side T&P Relief Valve + Side Nozzles (+X side)
    z_top_port = H_top + 0.060
    cyl_axis(name + "_top_boss", 0.045, 0.025, (0, 0, z_top_port - 0.010), M["avitor_cap"], grp, axis="Z", verts=24, bev=0.003)
    cyl_axis(name + "_hw_out_nipple", 0.018, 0.080, (0, 0, z_top_port + 0.040), M["stainless"], grp, axis="Z", verts=20)
    cyl_axis(name + "_hw_out_union", 0.026, 0.028, (0, 0, z_top_port + 0.075), M["brass"], grp, axis="Z", verts=6, bev=0.002)

    # T&P relief valve on top dome (+X) with copper discharge line down side
    cyl_axis(name + "_tp_valve", 0.016, 0.075, (0.14, 0, z_top_port + 0.020), M["brass"], grp, axis="Z", verts=16, bev=0.002)
    routed_pipe(name + "_tp_discharge",
                [(0.14, 0, z_top_port + 0.030), (R + 0.045, 0, z_top_port + 0.030), (R + 0.045, 0, 0.250)],
                0.008, M["copper"], grp, bend_r=0.03)

    # Side nozzles along +X (Cold Water In at bottom z=0.34, Recirc Return at mid-upper z=1.08)
    z_cw_in = 0.340
    z_rec_in = 1.080
    for nz_nm, nz_z in (("cw_in", z_cw_in), ("recirc_in", z_rec_in)):
        cyl_axis(f"{name}_{nz_nm}_escutcheon", 0.036, 0.006, (R + 0.002, 0, nz_z), M["stainless"], grp, axis="X", verts=20)
        cyl_axis(f"{name}_{nz_nm}_nipple", 0.018, 0.080, (R + 0.040, 0, nz_z), M["stainless"], grp, axis="X", verts=18)
        cyl_axis(f"{name}_{nz_nm}_union", 0.025, 0.026, (R + 0.075, 0, nz_z), M["brass"], grp, axis="X", verts=6, bev=0.002)

    return grp, dict(
        hw_top=(loc[0], loc[1], z_top_port + 0.090),
        cw_in=(loc[0] + R + 0.090, loc[1], z_cw_in),
        recirc_in=(loc[0] + R + 0.090, loc[1], z_rec_in),
        radius=R,
    )


def add_wall_sleeve(name, loc, axis, r_pipe, M, parent):
    """Galvanized wall penetration sleeve with black EPDM rubber grommet collar on both wall faces."""
    cyl_axis(name + "_sleeve", r_pipe + 0.012, 0.130, loc, M["galv"], parent, axis=axis, verts=20, bev=0.001)
    for s in (-1, 1):
        off = s * 0.062
        g_loc = (loc[0] + (off if axis == "X" else 0),
                 loc[1] + (off if axis == "Y" else 0),
                 loc[2] + (off if axis == "Z" else 0))
        cyl_axis(f"{name}_grommet_{s}", r_pipe + 0.018, 0.010, g_loc, M["rubber"], parent, axis=axis, verts=20, bev=0.002)


def add_shutoff_valve(name, loc, axis, is_hot, M, parent):
    """Inline brass ball valve with red/blue lever handle."""
    x, y, z = loc
    cyl_axis(name + "_body", 0.022, 0.065, loc, M["brass"], parent, axis=axis, verts=14, bev=0.002)
    cyl_axis(name + "_stem", 0.008, 0.028, (x, y, z + 0.022), M["brass"], parent, axis="Z", verts=10)
    h_mat = M["hw_supply_red"] if is_hot else M["cw_feed_blue"]
    h_sz = (0.075, 0.016, 0.007) if axis == "X" else ((0.016, 0.075, 0.007) if axis == "Y" else (0.016, 0.007, 0.075))
    std.rbox(name + "_handle", h_sz, (x, y - 0.018 if axis == "Z" else y, z + 0.036), mat=h_mat, parent=parent, bev=0.002)


def build_rain_shower_station(name, loc, M, parent, finish_mat=None):
    """Builds a thermostatic rain shower station (wall mixer plate, riser/ceiling rain head, handheld wand, body jets)."""
    grp = ind.group(name, parent)
    grp.location = loc
    f_mat = finish_mat or M["brass"]

    # Wall-mounted thermostatic mixer plate at z = 1.08 m (on back wall y = 0, facing -Y)
    std.rbox(name + "_mixer_plate", (0.145, 0.012, 0.280), (0, -0.006, 1.080), mat=f_mat, parent=grp, bev=0.002)
    cyl_axis(name + "_knob_diverter", 0.022, 0.034, (0, -0.024, 1.150), f_mat, grp, axis="Y", verts=18, bev=0.002)
    cyl_axis(name + "_knob_temp", 0.022, 0.034, (0, -0.024, 1.010), f_mat, grp, axis="Y", verts=18, bev=0.002)

    # Overhead rain shower arm & 380x380 mm square rain head at z = 2.08 m
    routed_pipe(name + "_shower_arm", [(0, 0.0, 2.080), (0, -0.420, 2.080), (0, -0.420, 2.020)],
                0.013, f_mat, grp, bend_r=0.04)
    std.rbox(name + "_rain_head", (0.380, 0.380, 0.012), (0, -0.420, 2.012), mat=f_mat, parent=grp, bev=0.003)

    # Handheld spray wand & bracket on +X side of mixer
    std.rbox(name + "_wand_bracket", (0.035, 0.045, 0.032), (0.150, -0.025, 1.080), mat=f_mat, parent=grp, bev=0.002)
    std.rbox(name + "_hand_wand", (0.028, 0.018, 0.210), (0.150, -0.042, 1.170), mat=f_mat, parent=grp, bev=0.002)
    # 3 Flush hydrotherapy body jets at x = -0.14 m
    for jz in (1.120, 1.320, 1.520):
        std.rbox(f"{name}_body_jet_{jz}", (0.075, 0.008, 0.075), (-0.140, -0.004, jz), mat=f_mat, parent=grp, bev=0.002)

    # Linear stainless floor drain channel at y = -0.42 m
    std.rbox(name + "_linear_drain", (0.680, 0.070, 0.008), (0, -0.420, 0.044), mat=M["stainless"], parent=grp, bev=0.002)
    return grp


def build_vanity_station(name, loc, M, parent, counter_mat=None, trim_mat=None):
    """Builds a luxury vanity basin with stone trough counter, wall/deck mixer faucet, P-trap, and backlit LED mirror."""
    grp = ind.group(name, parent)
    grp.location = loc
    c_mat = counter_mat or M["travertine"]
    t_mat = trim_mat or M["brass"]

    # Floating stone vanity apron counter (1.05 x 0.50 x 0.18 m at z = 0.76 m)
    std.rbox(name + "_counter_slab", (1.050, 0.500, 0.180), (0, -0.250, 0.760), mat=c_mat, parent=grp, bev=0.008, seg=2)
    # Recessed ceramic/stone basin bowl insert
    std.rbox(name + "_basin_well", (0.620, 0.320, 0.030), (0, -0.250, 0.840), mat=M["ceramic_white"], parent=grp, bev=0.006)
    # Under-counter towel rail
    cyl_axis(name + "_towel_rail", 0.008, 0.880, (0, -0.480, 0.620), t_mat, grp, axis="X", verts=14)

    # Wall-mounted mixer spout & single lever control at z = 1.02 m
    cyl_axis(name + "_spout_escutcheon", 0.026, 0.010, (0, -0.005, 1.020), t_mat, grp, axis="Y", verts=18)
    routed_pipe(name + "_spout", [(0, 0.0, 1.020), (0, -0.210, 1.020), (0, -0.210, 0.985)], 0.012, t_mat, grp, bend_r=0.03)
    cyl_axis(name + "_mixer_lever", 0.020, 0.040, (0.110, -0.020, 1.020), t_mat, grp, axis="Y", verts=16)

    # Exposed bottle P-trap & angle stop valves under counter (z = 0.52 to 0.67 m)
    cyl_axis(name + "_ptrap_body", 0.026, 0.140, (0, -0.220, 0.600), t_mat, grp, axis="Z", verts=16, bev=0.002)
    cyl_axis(name + "_ptrap_wall_arm", 0.018, 0.220, (0, -0.110, 0.550), t_mat, grp, axis="Y", verts=14)
    # Hot (-X) and Cold (+X) angle stop valves at z = 0.560 m
    for sx, is_h in ((-0.100, True), (0.100, False)):
        cyl_axis(f"{name}_angle_stop_{sx}", 0.014, 0.055, (sx, -0.025, 0.560), M["chrome"], grp, axis="Y", verts=14)
        # Braided flexible supply riser up to underside of mixer
        routed_pipe(f"{name}_flex_riser_{sx}", [(sx, -0.045, 0.560), (sx, -0.080, 0.680)], 0.006, M["stainless"], grp, bend_r=0.03)

    # Backlit Arched / Rectangular LED Mirror (0.76 x 0.88 m at z = 1.48 m)
    std.rbox(name + "_mirror_halo", (0.780, 0.006, 0.900), (0, -0.005, 1.480), mat=M["led_warm"], parent=grp)
    std.rbox(name + "_mirror_frame", (0.760, 0.016, 0.880), (0, -0.012, 1.480), mat=t_mat, parent=grp, bev=0.004)
    std.rbox(name + "_mirror_glass", (0.730, 0.008, 0.850), (0, -0.018, 1.480), mat=M["mirror"], parent=grp, bev=0.002)
    return grp


# ---------------------------------------------------------------- Variant 1: Single Bathroom 300L Loop
def build_single_bathroom_300l_loop(x_off, M):
    """300L AVITOR tank connected via crimson 60°C HW supply and blue CW feed through wall sleeves to shower & vanity."""
    root = std.root("asm_bathroom_hot__single_bathroom_300l_loop", loc=(x_off, 0, 0))

    # 1. Architectural Floor Slab & Cutaway Plumbing Wall + Partition Sleeve Wall
    # Total footprint: 3.80 m wide x 2.00 m deep
    std.rbox("v1_floor_slab", (3.800, 2.000, 0.040), (0, -0.650, 0.020), mat=M["tile_limestone"], parent=root, bev=0.003)
    # Back plumbing wall at y = +0.180 m (cutaway step on right so wall chase piping is 100% visible)
    std.rbox("v1_back_wall_bathroom", (2.550, 0.090, 2.300), (0.600, 0.180, 1.150), mat=M["tile_limestone"], parent=root, bev=0.003)
    std.rbox("v1_back_wall_alcove", (1.250, 0.090, 2.300), (-1.275, 0.280, 1.150), mat=M["wall_cut_edge"], parent=root, bev=0.003)

    # Partition Wall between Utility Alcove (left, x < -0.65) and Wet-Room Bathroom (right, x > -0.65)
    # Cutaway at front so pipes passing through the wall sleeves are crystal clear!
    std.rbox("v1_partition_wall", (0.110, 0.950, 2.300), (-0.650, -0.220, 1.150), mat=M["tile_limestone"], parent=root, bev=0.003)
    std.rbox("v1_partition_cut_edge", (0.112, 0.015, 2.300), (-0.650, -0.695, 1.150), mat=M["wall_cut_edge"], parent=root, bev=0.001)

    # Frameless glass wet-room shower screen separating shower (x = +0.15) and vanity (x = +1.25)
    std.rbox("v1_shower_glass", (0.012, 1.150, 2.050), (0.620, -0.450, 1.065), mat=M["glass_clear"], parent=root, bev=0.002)
    std.rbox("v1_glass_channel", (0.024, 1.150, 0.024), (0.620, -0.450, 0.052), mat=M["brass"], parent=root, bev=0.002)

    # 2. 300L AVITOR Hot-Water Storage Tank at (-1.30, -0.25, 0.0)
    _, tank_ports = build_avitor_hw_tank("avitor_tank_300l", (-1.300, -0.250, 0.0), 300, M, root)

    # 3. Thermostatic Ceiling/Wall Rain Shower (`shower_set`) at (+0.10, +0.135, 0.0)
    build_rain_shower_station("wetroom_rain_shower", (0.100, 0.135, 0.0), M, root, finish_mat=M["brass"])

    # 4. Monolithic Travertine Vanity Basin (`vanity_basin`) at (+1.25, +0.135, 0.0)
    build_vanity_station("wetroom_vanity_basin", (1.250, 0.135, 0.0), M, root, counter_mat=M["travertine"], trim_mat=M["brass"])

    # 5. Routed Crimson-Red 60°C Hot-Water Supply & Cobalt-Blue Cold-Water Feed Pipes through Wall Sleeves
    # Wall sleeves through partition wall at x = -0.650 m:
    #   Hot Water Sleeve at (x = -0.650, y = 0.040, z = 1.920)
    #   Cold Water Sleeve at (x = -0.650, y = 0.085, z = 0.380)
    add_wall_sleeve("sleeve_hw_supply", (-0.650, 0.040, 1.920), "X", 0.024, M, root)
    add_wall_sleeve("sleeve_cw_feed", (-0.650, 0.085, 0.380), "X", 0.024, M, root)

    # Crimson-Red 60°C Hot-Water Main Supply from Tank Top Port -> High-Level Header -> Through Wall Sleeve -> Shower & Vanity Drops
    p_hw_top = tank_ports["hw_top"]
    hw_main_pts = [
        p_hw_top,
        (p_hw_top[0], p_hw_top[1], 1.920),
        (p_hw_top[0], 0.040, 1.920),
        (1.150, 0.040, 1.920),
    ]
    routed_pipe("hw_60c_main_header", hw_main_pts, 0.024, M["hw_supply_red"], root, bend_r=0.08)
    add_shutoff_valve("valve_hw_isolation", (-0.950, 0.040, 1.920), "X", True, M, root)

    # Hot-water drop to Thermostatic Shower Mixer (x = +0.030, z = 1.080) and riser to Rain Head (z = 2.080)
    routed_pipe("hw_branch_shower",
                [(0.030, 0.040, 1.920), (0.030, 0.040, 1.080), (0.030, 0.125, 1.080)],
                0.018, M["hw_supply_red"], root, bend_r=0.05)
    # Hot-water drop to Vanity Basin Hot Angle Stop (x = +1.150, z = 0.560)
    routed_pipe("hw_branch_vanity",
                [(1.150, 0.040, 1.920), (1.150, 0.040, 0.560), (1.150, 0.110, 0.560)],
                0.018, M["hw_supply_red"], root, bend_r=0.05)

    # Cobalt-Blue Cold-Water Mains Feed -> Tee to Tank Cold Inlet (bottom) + Through Wall Sleeve -> Shower & Vanity Cold Ports
    p_cw_in = tank_ports["cw_in"]
    routed_pipe("cw_mains_to_tank",
                [(-1.750, 0.085, 0.380), (p_cw_in[0], 0.085, 0.380), (p_cw_in[0], p_cw_in[1], p_cw_in[2])],
                0.024, M["cw_feed_blue"], root, bend_r=0.07)
    routed_pipe("cw_header_to_bathroom",
                [(p_cw_in[0], 0.085, 0.380), (1.350, 0.085, 0.380)],
                0.022, M["cw_feed_blue"], root, bend_r=0.07)
    add_shutoff_valve("valve_cw_isolation", (-0.950, 0.085, 0.380), "X", False, M, root)

    # Cold-water riser to Shower Mixer (x = +0.170, z = 1.080)
    routed_pipe("cw_branch_shower",
                [(0.170, 0.085, 0.380), (0.170, 0.085, 1.080), (0.170, 0.125, 1.080)],
                0.018, M["cw_feed_blue"], root, bend_r=0.05)
    # Cold-water riser to Vanity Basin Cold Angle Stop (x = +1.350, z = 0.560)
    routed_pipe("cw_branch_vanity",
                [(1.350, 0.085, 0.380), (1.350, 0.085, 0.560), (1.350, 0.110, 0.560)],
                0.018, M["cw_feed_blue"], root, bend_r=0.05)

    # Pipe wall-mount saddle clips along the exposed cutaway chase
    for cx in (-0.35, 0.45, 0.90):
        std.rbox(f"pipe_clip_hw_{cx}", (0.028, 0.065, 0.055), (cx, 0.090, 1.920), mat=M["galv"], parent=root, bev=0.001)
        std.rbox(f"pipe_clip_cw_{cx}", (0.028, 0.065, 0.055), (cx, 0.110, 0.380), mat=M["galv"], parent=root, bev=0.001)

    return root


# ---------------------------------------------------------------- Variant 2: Dual Ensuite Recirculation Manifold
def build_dual_ensuite_recirculation_manifold(x_off, M):
    """300L tank with bronze DHW recirculation pump, TMV mixing valve, and dual branch headers feeding back-to-back Master & Guest bathrooms."""
    root = std.root("asm_bathroom_hot__dual_ensuite_recirculation_manifold", loc=(x_off, 0, 0))

    # 1. Floor Slab & Central Cutaway Plumbing Chase Wall separating Master & Guest Ensuites
    std.rbox("v2_floor_slab", (4.200, 2.100, 0.040), (0, -0.650, 0.020), mat=M["tile_terrazzo"], parent=root, bev=0.003)
    # Back chase wall (partial cutaway so the entire manifold, TMV, and recirc pump stand proud in full view)
    std.rbox("v2_chase_backdrop", (4.200, 0.080, 2.300), (0, 0.250, 1.150), mat=M["tile_terrazzo"], parent=root, bev=0.003)
    # Cross partition dividing Master Suite (center, x in [-0.75, +0.75]) and Guest Suite (right, x in [+0.75, +2.05])
    std.rbox("v2_ensuite_divider", (0.090, 1.350, 2.200), (0.720, -0.450, 1.100), mat=M["tile_terrazzo"], parent=root, bev=0.003)
    add_wall_sleeve("v2_divider_sleeve_hw", (0.720, 0.040, 1.750), "X", 0.024, M, root)
    add_wall_sleeve("v2_divider_sleeve_rec", (0.720, 0.040, 1.480), "X", 0.020, M, root)
    add_wall_sleeve("v2_divider_sleeve_cw", (0.720, 0.090, 0.360), "X", 0.022, M, root)

    # 2. 300L AVITOR Hot-Water Tank at (-1.45, -0.25, 0.0)
    _, tank_ports = build_avitor_hw_tank("v2_avitor_tank_300l", (-1.450, -0.250, 0.0), 300, M, root)

    # 3. Thermostatic Mixing Valve (TMV) + Bronze DHW Recirculation Pump + Dual Branch Headers (Mounted on Chase Board x = -0.75 to -0.20)
    # Galvanized steel manifold mounting backplate
    std.rbox("manifold_mounting_board", (0.720, 0.018, 0.920), (-0.520, 0.195, 1.500), mat=M["galv"], parent=root, bev=0.002)

    # Brass Thermostatic Mixing Valve (TMV: 3-port cross body blending 60°C Hot from tank + Cold bypass -> 48°C Mixed Supply Header)
    tmv_loc = (-0.750, 0.040, 1.750)
    cyl_axis("tmv_valve_body", 0.034, 0.110, tmv_loc, M["brass"], root, axis="X", verts=20, bev=0.003)
    cyl_axis("tmv_cold_inlet_branch", 0.024, 0.085, (tmv_loc[0], tmv_loc[1], tmv_loc[2] - 0.055), M["brass"], root, axis="Z", verts=18)
    cyl_axis("tmv_thermo_cap_blue", 0.028, 0.038, (tmv_loc[0], tmv_loc[1] - 0.035, tmv_loc[2]), M["cw_feed_blue"], root, axis="Y", verts=18, bev=0.003)

    # Dual Brass Distribution Manifolds:
    #   Upper Header: 4-port 1.5" Brass Hot Supply Manifold at (-0.340, 0.040, 1.750) with red ball valves & temperature gauges
    #   Lower Header: 4-port 1.25" Brass Recirculation / Balancing Manifold at (-0.340, 0.040, 1.480)
    std.rbox("manifold_hw_supply_bar", (0.440, 0.048, 0.048), (-0.340, 0.040, 1.750), mat=M["brass"], parent=root, bev=0.003)
    std.rbox("manifold_hw_recirc_bar", (0.440, 0.042, 0.042), (-0.340, 0.040, 1.480), mat=M["brass"], parent=root, bev=0.003)
    for pi, px in enumerate((-0.48, -0.39, -0.30, -0.21)):
        cyl_axis(f"manifold_port_top_{pi}", 0.014, 0.045, (px, 0.040, 1.700), M["brass"], root, axis="Z", verts=12)
        std.rbox(f"manifold_butterfly_red_{pi}", (0.036, 0.012, 0.014), (px, 0.012, 1.700), mat=M["hw_supply_red"], parent=root, bev=0.002)
        cyl_axis(f"manifold_port_bot_{pi}", 0.012, 0.045, (px, 0.040, 1.435), M["brass"], root, axis="Z", verts=12)
        std.rbox(f"manifold_butterfly_org_{pi}", (0.034, 0.012, 0.014), (px, 0.012, 1.435), mat=M["hw_recirc_orange"], parent=root, bev=0.002)

    # Bronze Inline Domestic Hot-Water Recirculation Pump (Grundfos UP / Wilo Star class) at (-0.750, 0.040, 1.220)
    pump_loc = (-0.750, 0.040, 1.220)
    # Bronze volute scroll housing + union nuts
    cyl_axis("recirc_pump_volute", 0.046, 0.070, pump_loc, M["bronze_pump"], root, axis="Y", verts=24, bev=0.004)
    cyl_axis("recirc_pump_union_top", 0.028, 0.025, (pump_loc[0], pump_loc[1], pump_loc[2] + 0.068), M["brass"], root, axis="Z", verts=6)
    cyl_axis("recirc_pump_union_bot", 0.028, 0.025, (pump_loc[0], pump_loc[1], pump_loc[2] - 0.068), M["brass"], root, axis="Z", verts=6)
    # Motor stator housing projecting towards -Y with terminal box on top
    cyl_axis("recirc_pump_motor", 0.042, 0.095, (pump_loc[0], pump_loc[1] - 0.075, pump_loc[2]), M["tank_red_band"], root, axis="Y", verts=24, bev=0.004)
    std.rbox("recirc_pump_terminal_box", (0.055, 0.065, 0.032), (pump_loc[0], pump_loc[1] - 0.080, pump_loc[2] + 0.052),
             mat=M["black"], parent=root, bev=0.002)
    # Brass swing check valve below pump
    cyl_axis("recirc_check_valve", 0.024, 0.055, (pump_loc[0], pump_loc[1], 1.080), M["brass"], root, axis="X", verts=16, bev=0.002)

    # 4. Master Bathroom Fixtures (x in [-0.15, +0.60]) & Guest Bathroom Fixtures (x in [+0.85, +1.95])
    build_rain_shower_station("master_rain_shower", (-0.050, 0.200, 0.0), M, root, finish_mat=M["brass"])
    build_vanity_station("master_vanity", (0.420, 0.200, 0.0), M, root, counter_mat=M["travertine"], trim_mat=M["brass"])

    build_rain_shower_station("guest_rain_shower", (1.050, 0.200, 0.0), M, root, finish_mat=M["black"])
    build_vanity_station("guest_vanity", (1.620, 0.200, 0.0), M, root, counter_mat=M["tile_limestone"], trim_mat=M["black"])

    # 5. Routed Supply, Recirculation Return & Cold Feed Loops
    p_hw_top = tank_ports["hw_top"]
    p_cw_in = tank_ports["cw_in"]
    p_rec_in = tank_ports["recirc_in"]

    # Tank 60°C Hot Outlet -> TMV Hot Port -> Supply Manifold -> Master & Guest Suites
    routed_pipe("v2_hw_tank_to_tmv",
                [p_hw_top, (p_hw_top[0], p_hw_top[1], 1.900), (p_hw_top[0], 0.040, 1.900),
                 (-0.920, 0.040, 1.900), (-0.920, 0.040, 1.750), (-0.120, 0.040, 1.750), (1.550, 0.040, 1.750)],
                0.024, M["hw_supply_red"], root, bend_r=0.07)

    # Recirculation Return Loop (Orange-Red Ø32 mm) returning from far end Guest bathroom -> Recirc Manifold -> Bronze Pump -> Tank Recirc Port
    routed_pipe("v2_hw_recirc_loop",
                [(1.550, 0.040, 1.750), (1.650, 0.040, 1.750), (1.650, 0.040, 1.480),
                 (-0.750, 0.040, 1.480), (-0.750, 0.040, 1.080), (p_rec_in[0], 0.040, 1.080), p_rec_in],
                0.019, M["hw_recirc_orange"], root, bend_r=0.06)

    # Cold Water Feed -> Tank Cold Port + TMV Cold Blending Port + Master & Guest Fixtures
    routed_pipe("v2_cw_main_header",
                [(-1.900, 0.090, 0.360), (p_cw_in[0], 0.090, 0.360), (1.720, 0.090, 0.360)],
                0.022, M["cw_feed_blue"], root, bend_r=0.06)
    routed_pipe("v2_cw_tank_branch",
                [(p_cw_in[0], 0.090, 0.360), p_cw_in],
                0.020, M["cw_feed_blue"], root, bend_r=0.04)
    routed_pipe("v2_cw_tmv_blend_riser",
                [(-0.750, 0.090, 0.360), (-0.750, 0.090, 1.660), (-0.750, 0.040, 1.660), (-0.750, 0.040, 1.710)],
                0.016, M["cw_feed_blue"], root, bend_r=0.05)

    # Drops to Master & Guest Showers and Vanities
    for fx_s in (-0.090, 1.010):
        routed_pipe(f"v2_hw_shower_{fx_s}", [(fx_s, 0.040, 1.750), (fx_s, 0.040, 1.080), (fx_s, 0.180, 1.080)],
                    0.016, M["hw_supply_red"], root, bend_r=0.04)
        routed_pipe(f"v2_cw_shower_{fx_s}", [(fx_s + 0.08, 0.090, 0.360), (fx_s + 0.08, 0.090, 1.080), (fx_s + 0.08, 0.180, 1.080)],
                    0.016, M["cw_feed_blue"], root, bend_r=0.04)
    for fx_v in (0.340, 1.540):
        routed_pipe(f"v2_hw_vanity_{fx_v}", [(fx_v, 0.040, 1.750), (fx_v, 0.040, 0.560), (fx_v, 0.180, 0.560)],
                    0.015, M["hw_supply_red"], root, bend_r=0.04)
        routed_pipe(f"v2_cw_vanity_{fx_v}", [(fx_v + 0.16, 0.090, 0.360), (fx_v + 0.16, 0.090, 0.560), (fx_v + 0.16, 0.180, 0.560)],
                    0.015, M["cw_feed_blue"], root, bend_r=0.04)

    return root


# ---------------------------------------------------------------- Variant 3: Spa Hydro Jacuzzi Header (500L)
def build_spa_hydro_jacuzzi_header(x_off, M):
    """High-flow 500L AVITOR tank feeding a multi-station spa shower wall and heated hydrotherapy jacuzzi fill manifold."""
    root = std.root("asm_bathroom_hot__spa_hydro_jacuzzi_header", loc=(x_off, 0, 0))

    # 1. Architectural Spa Floor & Dark Slate Feature Backdrop Wall
    std.rbox("v3_spa_floor", (4.500, 2.300, 0.040), (0, -0.750, 0.020), mat=M["tile_slate"], parent=root, bev=0.003)
    std.rbox("v3_spa_backdrop_wall", (4.500, 0.090, 2.350), (0, 0.280, 1.175), mat=M["tile_slate"], parent=root, bev=0.003)

    # 2. High-Flow 500L AVITOR Hot-Water Storage Tank (`hw_tank`, Ø750 x 1740 mm) at (-1.55, -0.25, 0.0)
    _, tank_ports = build_avitor_hw_tank("v3_avitor_tank_500l", (-1.550, -0.250, 0.0), 500, M, root)

    # 3. High-Capacity Spa Booster Pump & 2" Brass Hydro Distribution Header at x = -0.75 m
    std.rbox("v3_header_bracket", (0.550, 0.020, 0.450), (-0.650, 0.220, 1.850), mat=M["galv"], parent=root, bev=0.002)
    cyl_axis("v3_brass_header_drum", 0.038, 0.520, (-0.650, 0.050, 1.920), M["brass"], root, axis="X", verts=20, bev=0.003)
    # 3 Pressure gauges on the 2" header drum
    for gx in (-0.80, -0.65, -0.50):
        cyl_axis(f"v3_hdr_gauge_{gx}", 0.026, 0.018, (gx, 0.010, 1.970), M["stainless"], root, axis="Y", verts=18, bev=0.002)

    # 4. Multi-Station Commercial Spa Shower Wall (2x Thermostatic Rain Shower Stations at x = -0.35 m and x = +0.25 m)
    build_rain_shower_station("spa_shower_station_1", (-0.350, 0.235, 0.0), M, root, finish_mat=M["brass"])
    build_rain_shower_station("spa_shower_station_2", (0.250, 0.235, 0.0), M, root, finish_mat=M["brass"])
    # Glass privacy divider fin between the two spa showers
    std.rbox("spa_shower_divider_glass", (0.012, 0.850, 2.050), (-0.050, -0.220, 1.065), mat=M["glass_clear"], parent=root, bev=0.002)

    # 5. Heated Hydrotherapy Whirlpool Jacuzzi (`jacuzzi` sunken teak deck surround, 1.65 x 1.65 x 0.52 m) at (+1.32, -0.65, 0.0)
    jac_grp = ind.group("spa_hydro_jacuzzi", root)
    jac_grp.location = (1.320, -0.650, 0.0)
    # Nautical oiled teak deck platform (1.68 x 1.68 x 0.46 m)
    std.rbox("jac_teak_deck", (1.680, 1.680, 0.460), (0, 0, 0.250), mat=M["teak_wood"], parent=jac_grp, bev=0.008, seg=2)
    # 2-Step teak access steps on -Y front
    std.rbox("jac_step_1", (0.920, 0.260, 0.220), (0, -0.970, 0.130), mat=M["teak_wood"], parent=jac_grp, bev=0.005)
    # Acrylic whirlpool shell & cyan water mass
    std.rbox("jac_acrylic_rim", (1.420, 1.420, 0.024), (0, 0, 0.485), mat=M["acrylic_white"], parent=jac_grp, bev=0.012, seg=3)
    std.rbox("jac_inner_basin", (1.320, 1.320, 0.380), (0, 0, 0.280), mat=M["acrylic_white"], parent=jac_grp, bev=0.025, seg=3)
    std.rbox("jac_water_volume", (1.280, 1.280, 0.320), (0, 0, 0.290), mat=M["water_cyan"], parent=jac_grp, bev=0.005)
    # 12 Chrome hydrotherapy massage jets around inner tub walls + 4 corner pillows + chrome waterfall fill weir
    for jx in (-0.42, -0.14, 0.14, 0.42):
        cyl_axis(f"jac_jet_N_{jx}", 0.022, 0.012, (jx, 0.64, 0.340), M["chrome"], jac_grp, axis="Y", verts=14)
        cyl_axis(f"jac_jet_S_{jx}", 0.022, 0.012, (jx, -0.64, 0.340), M["chrome"], jac_grp, axis="Y", verts=14)
    for px in (-0.48, 0.48):
        for py in (-0.48, 0.48):
            std.rbox(f"jac_pillow_{px}_{py}", (0.240, 0.140, 0.050), (px, py, 0.505), mat=M["tile_slate"], parent=jac_grp, bev=0.015)
    # High-flow Chrome Waterfall Fill Weir & 4-Port Brass Jacuzzi Fill Manifold on rear deck (+Y = +0.72 m)
    std.rbox("jac_waterfall_weir", (0.260, 0.090, 0.035), (0, 0.680, 0.505), mat=M["chrome"], parent=jac_grp, bev=0.003)
    cyl_axis("jac_fill_manifold_bar", 0.028, 0.480, (0, 0.780, 0.620), M["brass"], jac_grp, axis="X", verts=18, bev=0.002)
    for mx in (-0.18, -0.06, 0.06, 0.18):
        cyl_axis(f"jac_manifold_drop_{mx}", 0.014, 0.160, (mx, 0.780, 0.540), M["brass"], jac_grp, axis="Z", verts=14)
        add_shutoff_valve(f"jac_manifold_valve_{mx}", (mx, 0.780, 0.620), "Z", True, M, jac_grp)

    # 6. High-Flow Crimson Hot-Water & Cobalt Cold-Water Piping Network
    p_hw_top = tank_ports["hw_top"]
    p_cw_in = tank_ports["cw_in"]

    # High-flow 50 mm (r=0.028) Crimson Hot-Water Header from 500L Tank -> 2" Brass Drum -> Spa Showers -> Jacuzzi Fill Manifold
    routed_pipe("v3_hw_highflow_header",
                [p_hw_top, (p_hw_top[0], p_hw_top[1], 1.920), (p_hw_top[0], 0.050, 1.920), (1.320, 0.050, 1.920),
                 (1.320, 0.050, 0.620), (1.320, 0.130, 0.620)],
                0.028, M["hw_supply_red"], root, bend_r=0.09)
    add_shutoff_valve("v3_main_hw_valve", (-1.050, 0.050, 1.920), "X", True, M, root)

    # Drops to the 2 Spa Rain Showers
    for sx in (-0.390, 0.210):
        routed_pipe(f"v3_hw_spa_shower_{sx}",
                    [(sx, 0.050, 1.920), (sx, 0.050, 1.080), (sx, 0.215, 1.080)],
                    0.018, M["hw_supply_red"], root, bend_r=0.05)

    # Cold-Water Mains Feed -> 500L Tank + Spa Showers + Jacuzzi Cold Tempering Line
    routed_pipe("v3_cw_highflow_header",
                [(-2.050, 0.110, 0.360), (p_cw_in[0], 0.110, 0.360), (1.500, 0.110, 0.360),
                 (1.500, 0.110, 0.620), (1.500, 0.130, 0.620)],
                0.025, M["cw_feed_blue"], root, bend_r=0.08)
    routed_pipe("v3_cw_tank_branch",
                [(p_cw_in[0], 0.110, 0.360), p_cw_in],
                0.022, M["cw_feed_blue"], root, bend_r=0.05)
    for sx in (-0.310, 0.290):
        routed_pipe(f"v3_cw_spa_shower_{sx}",
                    [(sx, 0.110, 0.360), (sx, 0.110, 1.080), (sx, 0.215, 1.080)],
                    0.018, M["cw_feed_blue"], root, bend_r=0.05)

    return root


# ---------------------------------------------------------------- Proof Render (3:1 2160x720 Cycles 48spp)
def render_proof(roots, out_jpg, res=720, samples=48):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    shots = [
        (roots[0], (-26, 16), 0.88, "v1_single_bathroom_300l"),
        (roots[1], (-22, 16), 0.88, "v2_dual_ensuite_recirc"),
        (roots[2], (-26, 18), 0.88, "v3_spa_jacuzzi_500l"),
    ]
    tiles = []
    base = os.path.splitext(out_jpg)[0]

    for i, (rt, (az, el), extra_dist, label) in enumerate(shots):
        desc = set(std._descendants(rt))
        hide = [o for o in sc.objects if o not in desc]
        for o in hide:
            o.hide_render = True

        lo, hi = std.bbox([rt])
        temp = std._studio(lo, hi)

        cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        cam.data.lens = 65
        temp += [cam] + [o for o in sc.objects if o.name.startswith(("_key", "_fill", "_rim"))]

        ctr = (lo + hi) / 2
        rad = (hi - lo).length / 2
        dist = rad / math.tan(math.atan(18 / 65)) * 1.12 * extra_dist
        a, e = math.radians(az), math.radians(el)
        cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()

        tile_p = f"{base}_t{i}_{label}.png"
        sc.render.filepath = tile_p
        bpy.ops.render.render(write_still=True)
        tiles.append(tile_p)

        for o in temp:
            if o and o.name in bpy.data.objects:
                bpy.data.objects.remove(o, do_unlink=True)
        for o in hide:
            o.hide_render = False

    ffmpeg_bin = "/opt/homebrew/bin/ffmpeg" if os.path.exists("/opt/homebrew/bin/ffmpeg") else "ffmpeg"
    ins = sum([["-i", t] for t in tiles], [])
    subprocess.run([ffmpeg_bin, "-v", "error", "-y", *ins, "-filter_complex",
                    f"hstack=inputs={len(tiles)}", "-q:v", "3", out_jpg], check=True)
    for t in tiles:
        if os.path.exists(t):
            os.remove(t)


def main():
    t0 = time.time()
    std.reset()
    M = get_materials()

    print("Building asm_bathroom_hot (3 variants)...")
    r1 = build_single_bathroom_300l_loop(0.0, M)
    r2 = build_dual_ensuite_recirculation_manifold(4.8, M)
    r3 = build_spa_hydro_jacuzzi_header(10.0, M)
    roots = [r1, r2, r3]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x:.3f} x {d.y:.3f} x {d.z:.3f} m, tris {std.tri_count([r])}")

    total_tris = std.tri_count(roots)
    print(f"Total asm_bathroom_hot tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    res = int(os.environ.get("PROOF_RES", 720))
    samples = 48 if res >= 720 else 24

    st = std.finish("asm_bathroom_hot", roots, here=HERE, glb=True, blend=True, do_proof=False)
    t_render0 = time.time()
    render_proof(roots, os.path.join(HERE, "proof.jpg"), res=res, samples=samples)
    t_render = time.time() - t_render0
    print(f"FINISHED asm_bathroom_hot: {st} | render time: {t_render:.2f}s | total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
