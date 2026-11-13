r"""asm_regular_vrf: Tier 5 B2 System Assembly (#121).
Conventional VRF comparison assembly (roof unit + copper refrigerant risers + refnet branch kits to indoor units — used to contrast against AVITOR's water-based safety).

3 Distinct Variants:
  1. STD_asm_regular_vrf__rooftop_vrf_refnet_tree (x = 0.0)
     - Top-discharge VRF outdoor unit (`vrf_outdoor` single-fan 930x765x1690 mm) mounted on a galvanized roof
       curb above a cutaway concrete roof slab with parapet wall.
     - Feeds long twin brazed copper refrigerant risers (`copper_lineset` high-pressure gas & liquid lines in black
       nitrile foam with exposed copper sections) penetrating a roof riser shaft into the ceiling void below.
     - Multiple Y-branch copper refnet joints inside the ceiling void feeding 4 recessed 4-way indoor cassettes
       arranged across the room below.
  2. STD_asm_regular_vrf__multi_module_vrf_manifold (x = 6.2)
     - Twin banked VRF outdoor modules (`vrf_outdoor` twin-fan 1240 mm + single-fan 930 mm) mounted side-by-side
       on structural steel I-beam dunnage rails.
     - Inter-module copper oil-equalization balance line, twin high-pressure suction/discharge gas & liquid
       manifold combiner Y-joints, vertical riser bundle, and ceiling multi-port branch selector / distribution
       boxes feeding indoor units.
  3. STD_asm_regular_vrf__leaky_brazed_joint_cutaway (x = 12.2)
     - Diagnostic close-up cutaway assembly highlighting complex multi-port brazed copper refnet header joints
       and flare connections suspended above a finished gypsum ceiling over a residential/hotel bed zone.
     - Features split-back black elastomeric insulation seams with peeling PVC tape, heat-oxidized purple/brown
       torch-brazed copper sockets, silver-solder fillets, white flux corrosion residue, stained brass flare nuts,
       micro-fissure green/yellow oil-mist leak staining on the ceiling board below, and a ceiling-mounted
       R-410A / R-32 refrigerant gas leak detector flashing red alarm.

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/asm_regular_vrf/build.py"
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
sys.path.insert(0, os.path.join(STD_DIR, "_lib"))

import std  # noqa: E402
import std_indoor as ind  # noqa: E402

PI = math.pi


# ---------------------------------------------------------------- Materials
def get_materials():
    S = std._srgb
    P = std._principled
    return dict(
        # VRF Outdoor Cabinet & Metals (Regular-way unbranded cool grey palette)
        vrf_cab=P("vrf_cabinet_cool", S("#DCDFE1"), rough=0.40, noise=0.06, bump=0.06),
        vrf_base=P("vrf_base_grey", S("#4E5357"), rough=0.48, noise=0.06),
        vrf_wire=P("vrf_wire_dark", S("#2E3236"), rough=0.38, metal=0.4, noise=0.04),
        vrf_core=P("vrf_coil_core", S("#1A1C1E"), rough=0.70, noise=0.04),
        vrf_fin=P("vrf_fin_alu", S("#BCC2C6"), rough=0.38, metal=0.65, noise=0.10),
        steel_beam=P("vrf_steel_dunnage", S("#484D52"), rough=0.45, metal=0.85, noise=0.08),
        galv=std.M("galvanized"),
        steel=std.M("steel_brushed"),
        brass=std.M("brass"),
        black=std.M("black_plastic"),
        white_abs=std.M("white_abs", rough=0.28),

        # Copper Refrigerant Lines, Brazing, Oxidation & Leak Indicators
        copper=P("vrf_copper_bright", S("#CC7748"), rough=0.26, metal=1.0, noise=0.06),
        copper_oxidized=P("vrf_copper_heat_tint", S("#6E3B2B"), rough=0.46, metal=0.92, noise=0.15, bump=0.06),
        braze_silver=P("vrf_braze_fillet", S("#D8C89E"), rough=0.32, metal=1.0, noise=0.08),
        flux_corrosion=P("vrf_flux_verde", S("#6B9E78"), rough=0.72, noise=0.16, bump=0.12),
        oil_stain=P("vrf_oil_leak_stain", S("#9E8B34"), rough=0.18, coat=0.85, noise=0.12),
        insul_black=std.M("insulation_black"),
        tape_vinyl=P("vrf_pvc_tape", S("#222426"), rough=0.35, coat=0.20, noise=0.04),
        warn_yellow=P("vrf_warn_yellow", S("#F0BE28"), rough=0.38, noise=0.02),
        alarm_red_led=P("vrf_alarm_led_red", S("#FF1E24"), rough=0.20, emis=S("#FF1E24"), emis_s=8.0, noise=0.0),
        leak_gas_haze=P("vrf_refrigerant_mist", S("#D8F0D2"), rough=0.15, trans=0.82, alpha=0.28,
                        emis=S("#98E088"), emis_s=0.45, noise=0.0),

        # Building Roof & Ceiling Elements
        concrete_roof=P("vrf_concrete_roof", S("#84827D"), rough=0.82, noise=0.14, bump=0.08),
        gypsum_ceiling=P("vrf_gypsum_ceiling", S("#F0EFEA"), rough=0.80, noise=0.04),
        gypsum_ghost=P("vrf_gypsum_ghost", S("#E2E8EE"), rough=0.20, trans=0.72, alpha=0.35, ior=1.45, noise=0.0),
        gypsum_stained=P("vrf_gypsum_stained", S("#C8BA8A"), rough=0.75, noise=0.18, bump=0.08),
        cut_edge=P("vrf_cut_edge", S("#C9A878"), rough=0.75, noise=0.05),
    )


# ---------------------------------------------------------------- Geometry Helpers
def cyl_axis(name, r, h, loc, mat, parent, axis="Z", verts=18, bev=0.001):
    rot = {"Z": (0, 0, 0), "X": (0, PI / 2, 0), "Y": (PI / 2, 0, 0)}[axis]
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=2)


def routed_pipe(name, pts, r, mat, parent, bend_r=0.08, res=12):
    return ind.pipe(name, pts, r, mat, parent, bend=bend_r, res=res)


def build_vrf_outdoor_unit(name, loc, is_twin, M, parent):
    """Builds a top-discharge VRF outdoor unit (single fan 930x765x1690 or twin fan 1240x765x1690) at loc."""
    grp = ind.group(name, parent)
    grp.location = loc

    W = 1.240 if is_twin else 0.930
    D, H = 0.765, 1.690
    hw, hd = W / 2, D / 2

    # 1. Base Frame with Forklift Slots
    std.rbox(name + "_base_frame", (W, D, 0.090), (0, 0, 0.045), mat=M["vrf_base"], parent=grp, bev=0.004)
    for sx in (-1, 1):
        std.rbox(f"{name}_fork_slot_{sx}", (0.20, 0.015, 0.040), (sx * hw * 0.52, -hd + 0.005, 0.045),
                 mat=M["vrf_core"], parent=grp, bev=0.002)

    # 2. Dark Internal Core + 4 Corner Posts + Rear/Side Aluminium Finned Coil Sections
    std.rbox(name + "_core", (W - 0.08, D - 0.08, 1.54), (0, 0, 0.86), mat=M["vrf_core"], parent=grp, bev=0.002)
    std.rbox(name + "_coil_back", (W - 0.10, 0.035, 1.24), (0, hd - 0.022, 0.76), mat=M["vrf_fin"], parent=grp, bev=0.002)
    std.rbox(name + "_coil_left", (0.035, D - 0.10, 1.24), (-hw + 0.022, 0, 0.76), mat=M["vrf_fin"], parent=grp, bev=0.002)
    std.rbox(name + "_coil_right", (0.035, D - 0.10, 1.24), (hw - 0.022, 0, 0.76), mat=M["vrf_fin"], parent=grp, bev=0.002)

    for sx in (-1, 1):
        for sy in (-1, 1):
            std.rbox(f"{name}_post_{sx}_{sy}", (0.050, 0.050, 1.58), (sx * (hw - 0.025), sy * (hd - 0.025), 0.88),
                     mat=M["vrf_cab"], parent=grp, bev=0.005, seg=2)

    # Upper Fan-Chamber Band & Front Service Panels
    std.rbox(name + "_top_band", (W + 0.004, D + 0.004, 0.28), (0, 0, 1.53), mat=M["vrf_cab"], parent=grp, bev=0.004)
    std.rbox(name + "_front_lower_panel", (W - 0.10, 0.018, 0.86), (0, -hd + 0.009, 0.53), mat=M["vrf_cab"], parent=grp, bev=0.003)
    std.rbox(name + "_front_upper_panel", (W - 0.10, 0.018, 0.42), (0, -hd + 0.009, 1.18), mat=M["vrf_cab"], parent=grp, bev=0.003)
    # Yellow High-Voltage Warning Triangle & Service Window on Front Panel
    std.rbox(name + "_warn_label", (0.055, 0.003, 0.055), (-hw + 0.16, -hd - 0.001, 0.75), mat=M["warn_yellow"], parent=grp, bev=0.001)
    std.rbox(name + "_service_win", (0.070, 0.004, 0.045), (hw - 0.18, -hd - 0.001, 0.82), mat=M["black"], parent=grp, bev=0.001)

    # 3. Top Discharge Bellmouth(s), Axial Fan Hub(s), & Concentric Wire Guard Dome(s)
    fan_xs = [-W / 4, W / 4] if is_twin else [0.0]
    fan_r = 0.255 if is_twin else 0.305
    for fi, fx in enumerate(fan_xs):
        cyl_axis(f"{name}_bellmouth_{fi}", fan_r + 0.022, 0.045, (fx, 0, 1.675), M["black"], grp, axis="Z", verts=28, bev=0.003)
        cyl_axis(f"{name}_fan_hub_{fi}", 0.075, 0.040, (fx, 0, 1.640), M["black"], grp, axis="Z", verts=20, bev=0.005)
        for bi in range(4):
            ba = bi * PI / 2 + 0.35
            bx, by = fx + (fan_r * 0.55) * math.cos(ba), (fan_r * 0.55) * math.sin(ba)
            std.rbox(f"{name}_blade_{fi}_{bi}", (fan_r * 0.75, 0.13, 0.006), (bx, by, 1.645),
                     mat=M["black"], parent=grp, rot=(math.radians(22), 0, ba), bev=0.001)
        # Concentric wire rings
        for ri, rr in enumerate((0.09, 0.16, 0.23, fan_r + 0.01)):
            std.torus(f"{name}_guard_ring_{fi}_{ri}", rr, 0.0025, (fx, 0, 1.698), mat=M["vrf_wire"], parent=grp, major=28, minor=6)

    # 4. Lower Front-Right Refrigerant Pipe Service Valve Recess & Brass Gas/Liquid Valves
    ox = hw - 0.18
    std.rbox(name + "_pipe_recess", (0.24, 0.06, 0.18), (ox, -hd + 0.025, 0.19), mat=M["galv"], parent=grp, bev=0.002)
    # Gas valve (larger, right) & Liquid valve (smaller, left)
    cyl_axis(name + "_gas_valve", 0.022, 0.065, (ox + 0.045, -hd - 0.015, 0.19), M["brass"], grp, axis="Y", verts=14, bev=0.002)
    cyl_axis(name + "_liq_valve", 0.015, 0.055, (ox - 0.045, -hd - 0.015, 0.19), M["brass"], grp, axis="Y", verts=14, bev=0.002)

    return grp, dict(
        gas_port=(loc[0] + ox + 0.045, loc[1] - hd - 0.045, loc[2] + 0.190),
        liq_port=(loc[0] + ox - 0.045, loc[1] - hd - 0.045, loc[2] + 0.190),
        oil_port=(loc[0] + ox, loc[1] - hd - 0.045, loc[2] + 0.145),
    )


def build_refnet_y_joint(name, loc, axis_dir, M, parent, exposed=True):
    """Builds a brazed copper Y-branch refnet joint (high-pressure VRF refrigerant splitter) with brazed fillets."""
    grp = ind.group(name, parent)
    grp.location = loc
    mat_c = M["copper_oxidized"] if exposed else M["insul_black"]

    # Main inlet barrel + Y-splitter body + 2 outlet legs
    cyl_axis(name + "_inlet", 0.018, 0.075, (-0.055, 0, 0), mat_c, grp, axis="X", verts=16, bev=0.001)
    std.rbox(name + "_y_body", (0.065, 0.095, 0.038), (0.0, 0, 0), mat=mat_c, parent=grp, bev=0.010, seg=2)
    for sy in (-0.032, 0.032):
        cyl_axis(f"{name}_out_{sy}", 0.014, 0.075, (0.055, sy, 0), mat_c, grp, axis="X", verts=16, bev=0.001)
        # Silver-brazed fillet rings & heat oxidation collars
        std.torus(f"{name}_braze_out_{sy}", 0.015, 0.0022, (0.088, sy, 0), mat=M["braze_silver"], parent=grp,
                  rot=(0, PI / 2, 0), major=16, minor=6)
    std.torus(name + "_braze_in", 0.019, 0.0025, (-0.088, 0, 0), mat=M["braze_silver"], parent=grp,
              rot=(0, PI / 2, 0), major=16, minor=6)
    if axis_dir == "Y":
        grp.rotation_euler = (0, 0, PI / 2)
    return grp


def build_indoor_cassette_lite(name, loc, M, parent):
    """Compact/4-way indoor VRF cassette suspended in ceiling void for VRF tree assembly."""
    grp = ind.group(name, parent)
    grp.location = loc
    std.rbox(name + "_panel", (0.720, 0.720, 0.045), (0, 0, -0.0225), mat=M["white_abs"], parent=grp, bev=0.006, seg=2)
    std.rbox(name + "_grille", (0.460, 0.460, 0.008), (0, 0, -0.042), mat=M["black"], parent=grp, bev=0.001)
    for tag, sx, sy in (("N", 0, 0.28), ("S", 0, -0.28), ("E", 0.28, 0), ("W", -0.28, 0)):
        sz = (0.46, 0.06, 0.008) if sy != 0 else (0.06, 0.46, 0.008)
        std.rbox(f"{name}_slot_{tag}", sz, (sx, sy, -0.042), mat=M["black"], parent=grp, bev=0.001)
    ind.mesh(name + "_body", lambda bm: ind.bm_prism(bm, ind.octagon_pts(0.640, 0.640, 0.055), 0.002, 0.250),
             M["galv"], grp, bev=0.003, seg=1)
    # Brass flare nuts on +X side (refrigerant gas & liquid connections inside occupied space!)
    cyl_axis(name + "_flare_gas", 0.015, 0.045, (0.340, 0.04, 0.140), M["brass"], grp, axis="X", verts=6, bev=0.001)
    cyl_axis(name + "_flare_liq", 0.011, 0.045, (0.340, -0.04, 0.140), M["brass"], grp, axis="X", verts=6, bev=0.001)
    return grp


# ---------------------------------------------------------------- Variant 1: Rooftop VRF Refnet Tree
def build_rooftop_vrf_refnet_tree(x_off, M):
    """Top-discharge VRF outdoor unit on roof curb feeding long twin brazed copper lines, Y-branch refnet joints, and 4 indoor cassettes."""
    root = std.root("asm_regular_vrf__rooftop_vrf_refnet_tree", loc=(x_off, 0, 0))

    # Vertical 2-level cutaway structure:
    #   Lower level (z = 0.0): Ghosted ceiling grid plane with 4 indoor VRF cassettes
    #   Upper level (z = 1.15 m): Cutaway concrete roof slab & parapet with VRF outdoor unit on galvanized roof curb
    Z_ROOF = 1.150

    # 1. Cutaway Roof Slab (on left/rear) & Galvanized Equipment Curb + VRF Outdoor Unit
    std.rbox("v1_roof_slab", (2.100, 1.850, 0.090), (-1.150, 0.150, Z_ROOF), mat=M["concrete_roof"], parent=root, bev=0.004)
    std.rbox("v1_roof_parapet", (2.100, 0.140, 0.420), (-1.150, 1.000, Z_ROOF + 0.250), mat=M["concrete_roof"], parent=root, bev=0.004)
    std.rbox("v1_roof_curb", (1.060, 0.880, 0.180), (-1.200, 0.200, Z_ROOF + 0.135), mat=M["galv"], parent=root, bev=0.003)

    _, vrf_ports = build_vrf_outdoor_unit("v1_vrf_outdoor", (-1.200, 0.200, Z_ROOF + 0.225), is_twin=False, M=M, parent=root)

    # 2. Ghosted Ceiling Plane at z = 0.0 + 4 Recessed Indoor Cassettes at x in (0.35, 1.75), y in (-0.65, +0.65)
    std.rbox("v1_ceiling_ghost", (3.100, 2.200, 0.012), (0.850, 0.0, -0.006), mat=M["gypsum_ghost"], parent=root, bev=0.001)
    std.rbox("v1_ceiling_cut_border", (3.100, 0.010, 0.015), (0.850, -1.100, -0.006), mat=M["cut_edge"], parent=root, bev=0.001)

    cas_coords = [
        (0.35, -0.65),
        (1.65, -0.65),
        (0.35, 0.65),
        (1.65, 0.65),
    ]
    for idx, (cx, cy) in enumerate(cas_coords):
        build_indoor_cassette_lite(f"v1_indoor_cassette_{idx+1}", (cx, cy, 0.0), M, root)

    # 3. Long Twin Brazed Copper Refrigerant Risers (Suction Gas Ø28 mm + High-Pressure Liquid Ø16 mm) + Y-Branch Refnet Tree
    p_gas = vrf_ports["gas_port"]
    p_liq = vrf_ports["liq_port"]

    # Main vertical drop through roof gooseneck penetration down to ceiling void header at z = 0.340 m
    z_void = 0.340
    # Gas Line (Copper + Black Insulation segments showing bare brazed copper at every refnet joint)
    routed_pipe("v1_main_gas_riser_insul",
                [p_gas, (p_gas[0], -0.450, p_gas[2]), (-0.320, -0.450, p_gas[2]),
                 (-0.320, -0.450, z_void), (-0.320, 0.035, z_void), (1.950, 0.035, z_void)],
                0.022, M["insul_black"], root, bend_r=0.09)
    # Liquid Line (Exposed bright copper alongside gas line so viewer immediately reads "copper refrigerant piping")
    routed_pipe("v1_main_liq_riser_copper",
                [p_liq, (p_liq[0], -0.520, p_liq[2]), (-0.400, -0.520, p_liq[2]),
                 (-0.400, -0.520, z_void - 0.055), (-0.400, -0.035, z_void - 0.055), (1.950, -0.035, z_void - 0.055)],
                0.015, M["copper"], root, bend_r=0.09)

    # 3 Pairs of Copper Y-Branch Refnet Joints along the ceiling spine (at x = -0.05, +0.65, +1.35)
    for r_idx, rx in enumerate((-0.05, 0.72, 1.35)):
        build_refnet_y_joint(f"v1_refnet_gas_{r_idx+1}", (rx, 0.035, z_void), "X", M, root, exposed=True)
        build_refnet_y_joint(f"v1_refnet_liq_{r_idx+1}", (rx, -0.035, z_void - 0.055), "X", M, root, exposed=True)

    # Branch copper lines from Refnet tree to each of the 4 indoor cassettes (entering +X flare connections)
    for idx, (cx, cy) in enumerate(cas_coords):
        px_f = cx + 0.360
        bx_drop = cx + 0.560
        routed_pipe(f"v1_branch_gas_{idx+1}",
                    [(bx_drop, 0.035, z_void), (bx_drop, cy + 0.04, z_void),
                     (bx_drop, cy + 0.04, 0.140), (px_f, cy + 0.04, 0.140)],
                    0.014, M["copper"], root, bend_r=0.06)
        routed_pipe(f"v1_branch_liq_{idx+1}",
                    [(bx_drop + 0.07, -0.035, z_void - 0.055), (bx_drop + 0.07, cy - 0.04, z_void - 0.055),
                     (bx_drop + 0.07, cy - 0.04, 0.140), (px_f, cy - 0.04, 0.140)],
                    0.010, M["copper"], root, bend_r=0.06)

    return root


# ---------------------------------------------------------------- Variant 2: Multi-Module VRF Manifold
def build_multi_module_vrf_manifold(x_off, M):
    """Twin banked VRF outdoor modules with oil-equalization line, high-pressure gas/liquid risers, and ceiling distribution boxes."""
    root = std.root("asm_regular_vrf__multi_module_vrf_manifold", loc=(x_off, 0, 0))
    Z_ROOF = 1.150

    # 1. Concrete Roof Deck & Structural Steel I-Beam Dunnage Rails supporting Twin Banked VRF Modules
    std.rbox("v2_roof_deck", (2.800, 1.800, 0.090), (-0.750, 0.150, Z_ROOF), mat=M["concrete_roof"], parent=root, bev=0.004)
    for dy in (-0.150, 0.500):
        std.rbox(f"v2_steel_dunnage_beam_{dy}", (2.600, 0.100, 0.140), (-0.750, dy, Z_ROOF + 0.115),
                 mat=M["steel_beam"], parent=root, bev=0.003)

    # Module A: Twin-Fan VRF (1240 mm W) at x = -1.35 m; Module B: Single-Fan VRF (930 mm W) at x = -0.10 m
    _, p_mod_a = build_vrf_outdoor_unit("v2_vrf_module_A_twin", (-1.350, 0.180, Z_ROOF + 0.185), is_twin=True, M=M, parent=root)
    _, p_mod_b = build_vrf_outdoor_unit("v2_vrf_module_B_single", (-0.100, 0.180, Z_ROOF + 0.185), is_twin=False, M=M, parent=root)

    # 2. Inter-Module Oil-Equalization Balance Line + Twin Module Gas/Liquid Header Combiner Kit
    # Oil-equalization balance pipe connecting crankcase oil ports of Module A and Module B
    routed_pipe("v2_oil_equalization_line",
                [p_mod_a["oil_port"],
                 (p_mod_a["oil_port"][0], -0.360, p_mod_a["oil_port"][2]),
                 (p_mod_b["oil_port"][0], -0.360, p_mod_b["oil_port"][2]),
                 p_mod_b["oil_port"]],
                0.012, M["copper_oxidized"], root, bend_r=0.05)

    # High-pressure Suction/Discharge Gas Header Combiner & Liquid Header Combiner in front of banked units
    z_hdr_gas = p_mod_a["gas_port"][2]
    z_hdr_liq = z_hdr_gas - 0.065
    routed_pipe("v2_bank_gas_header",
                [p_mod_a["gas_port"], (p_mod_a["gas_port"][0], -0.460, z_hdr_gas),
                 (0.850, -0.460, z_hdr_gas), (0.850, -0.460, 0.420), (0.850, 0.0, 0.420)],
                0.025, M["insul_black"], root, bend_r=0.09)
    routed_pipe("v2_bank_gas_tie_B",
                [p_mod_b["gas_port"], (p_mod_b["gas_port"][0], -0.460, z_hdr_gas)],
                0.020, M["copper"], root, bend_r=0.05)
    build_refnet_y_joint("v2_module_combiner_gas", (p_mod_b["gas_port"][0], -0.460, z_hdr_gas), "X", M, root, exposed=True)

    routed_pipe("v2_bank_liq_header",
                [p_mod_a["liq_port"], (p_mod_a["liq_port"][0], -0.530, z_hdr_liq),
                 (0.940, -0.530, z_hdr_liq), (0.940, -0.530, 0.350), (0.940, 0.0, 0.350)],
                0.017, M["copper"], root, bend_r=0.09)
    routed_pipe("v2_bank_liq_tie_B",
                [p_mod_b["liq_port"], (p_mod_b["liq_port"][0], -0.530, z_hdr_liq)],
                0.014, M["copper"], root, bend_r=0.05)
    build_refnet_y_joint("v2_module_combiner_liq", (p_mod_b["liq_port"][0], -0.530, z_hdr_liq), "X", M, root, exposed=True)

    # 3. Ceiling Void Multi-Port Branch Selector (BS / HR) Distribution Boxes & Indoor Cassettes (x = +0.60 to +2.20 m)
    std.rbox("v2_ceiling_ghost", (1.950, 2.000, 0.012), (1.350, 0.0, -0.006), mat=M["gypsum_ghost"], parent=root, bev=0.001)

    # 2 Galvanized Multi-Port VRF Branch Selector (BS) Boxes suspended at z = 0.380 m
    for b_idx, by in enumerate((-0.420, 0.420)):
        std.rbox(f"v2_branch_selector_box_{b_idx}", (0.480, 0.360, 0.180), (1.050, by, 0.380), mat=M["galv"], parent=root, bev=0.003)
        std.rbox(f"v2_bs_control_panel_{b_idx}", (0.140, 0.035, 0.140), (1.050, by - 0.195, 0.380), mat=M["vrf_base"], parent=root, bev=0.002)
        # 4 Copper outlet stubs with brass flare nuts leaving +X side of each BS box
        for p_i, py_off in enumerate((-0.12, -0.04, 0.04, 0.12)):
            cyl_axis(f"v2_bs_stub_{b_idx}_{p_i}", 0.010, 0.090, (1.330, by + py_off, 0.380), M["copper"], root, axis="X", verts=12)
            cyl_axis(f"v2_bs_flare_{b_idx}_{p_i}", 0.014, 0.025, (1.380, by + py_off, 0.380), M["brass"], root, axis="X", verts=6)

    # 2 Indoor Cassettes fed from the BS boxes
    for idx, cy in enumerate((-0.520, 0.520)):
        build_indoor_cassette_lite(f"v2_indoor_cassette_{idx+1}", (1.850, cy, 0.0), M, root)
        routed_pipe(f"v2_bs_to_cas_gas_{idx+1}",
                    [(1.390, cy + 0.06, 0.380), (2.280, cy + 0.06, 0.380),
                     (2.280, cy + 0.04, 0.140), (2.200, cy + 0.04, 0.140)],
                    0.013, M["copper"], root, bend_r=0.05)
        routed_pipe(f"v2_bs_to_cas_liq_{idx+1}",
                    [(1.390, cy - 0.06, 0.380), (2.340, cy - 0.06, 0.380),
                     (2.340, cy - 0.04, 0.140), (2.200, cy - 0.04, 0.140)],
                    0.010, M["copper"], root, bend_r=0.05)

    return root


# ---------------------------------------------------------------- Variant 3: Leaky Brazed Joint Cutaway
def build_leaky_brazed_joint_cutaway(x_off, M):
    """Diagnostic close-up cutaway assembly highlighting complex multi-port brazed copper header joints above a finished ceiling with flare nuts and insulation seams."""
    root = std.root("asm_regular_vrf__leaky_brazed_joint_cutaway", loc=(x_off, 0, 0))

    # 1. Cutaway Finished Gypsum Ceiling Slab (2.80 x 2.00 m at z = 0.0) + Structural Soffit at z = +0.750 m
    std.rbox("v3_structural_soffit", (2.800, 1.100, 0.050), (0, 0.450, 0.775), mat=M["concrete_roof"], parent=root, bev=0.003)
    # Ceiling board with central cutaway inspection opening + yellowish-brown compressor oil leak stain ring below!
    std.rbox("v3_ceiling_board_L", (0.850, 1.900, 0.015), (-0.975, 0, -0.0075), mat=M["gypsum_ceiling"], parent=root, bev=0.002)
    std.rbox("v3_ceiling_board_R", (0.850, 1.900, 0.015), (0.975, 0, -0.0075), mat=M["gypsum_ceiling"], parent=root, bev=0.002)
    std.rbox("v3_ceiling_board_center", (1.100, 1.200, 0.015), (0, 0.350, -0.0075), mat=M["gypsum_ceiling"], parent=root, bev=0.002)
    # Oil-stained damaged gypsum patch directly under the leaking brazed joint & flare nut
    cyl_axis("v3_ceiling_oil_stain_patch", 0.320, 0.017, (0.0, 0.120, -0.0075), M["gypsum_stained"], root, axis="Z", verts=28, bev=0.002)
    cyl_axis("v3_ceiling_oil_drip_puddle", 0.140, 0.019, (0.040, 0.080, -0.0075), M["oil_stain"], root, axis="Z", verts=24, bev=0.002)

    # Cutaway orange section border around the front inspection opening
    std.rbox("v3_cut_edge_L", (0.010, 0.700, 0.018), (-0.550, -0.600, -0.0075), mat=M["cut_edge"], parent=root)
    std.rbox("v3_cut_edge_R", (0.010, 0.700, 0.018), (0.550, -0.600, -0.0075), mat=M["cut_edge"], parent=root)
    std.rbox("v3_cut_edge_B", (1.100, 0.010, 0.018), (0.0, -0.250, -0.0075), mat=M["cut_edge"], parent=root)

    # Ceiling-mounted Refrigerant Gas Leak Sensor (flashing red alarm LED) on underside/edge of ceiling
    std.rbox("v3_leak_detector_body", (0.140, 0.140, 0.038), (-0.420, -0.450, 0.020), mat=M["white_abs"], parent=root, bev=0.004)
    cyl_axis("v3_leak_alarm_beacon", 0.024, 0.018, (-0.420, -0.450, 0.045), M["alarm_red_led"], root, axis="Z", verts=18, bev=0.003)

    # 2. Diagnostic Close-Up Multi-Port Brazed Copper Header & Refnet Manifold Tree in Ceiling Void (z = 0.22 to 0.52 m)
    # Suspended on 2 Galvanized Unistrut P1000 trapeze hangers
    for tx in (-0.850, 0.850):
        std.rbox(f"v3_unistrut_{tx}", (0.045, 0.850, 0.045), (tx, 0.0, 0.240), mat=M["galv"], parent=root, bev=0.002)
        for ty in (-0.360, 0.360):
            cyl_axis(f"v3_rod_{tx}_{ty}", 0.006, 0.520, (tx, ty, 0.500), M["steel"], root, axis="Z", verts=10, bev=0)

    # Main 4-Port Copper Suction Gas Header & 4-Port Liquid Header (Large scale for diagnostic close-up clarity)
    # Suction Gas Header at y = -0.080 m, z = 0.360 m; Liquid Header at y = +0.160 m, z = 0.310 m
    for kind, yh, zh, r_p, r_ins in (("gas", -0.080, 0.360, 0.026, 0.044), ("liq", 0.160, 0.310, 0.018, 0.034)):
        # Left & Right Black Nitrile Foam Insulation sleeves (cut back in the middle [-0.55 .. +0.55] with peeling tape seams!)
        cyl_axis(f"v3_insul_L_{kind}", r_ins, 0.720, (-0.920, yh, zh), M["insul_black"], root, axis="X", verts=24, bev=0.003)
        cyl_axis(f"v3_insul_R_{kind}", r_ins, 0.720, (0.920, yh, zh), M["insul_black"], root, axis="X", verts=24, bev=0.003)
        # Vinyl tape bands at the cut-back insulation ends
        for tx_t in (-0.580, 0.580):
            cyl_axis(f"v3_tape_band_{kind}_{tx_t}", r_ins + 0.003, 0.045, (tx_t, yh, zh), M["tape_vinyl"], root, axis="X", verts=24)

        # Exposed Bright Copper Main Tube spanning the cutaway zone (-0.60 to +0.60 m)
        cyl_axis(f"v3_bare_copper_main_{kind}", r_p, 1.200, (0.0, yh, zh), M["copper"], root, axis="X", verts=24)

        # Torch Heat-Oxidized Copper Refnet Header Manifold Body & 3 Brazed Branch Sockets at x = -0.32, 0.0, +0.32 m
        for bx in (-0.320, 0.000, 0.320):
            # Heat-tinted purple-brown copper swage socket
            cyl_axis(f"v3_heat_tint_{kind}_{bx}", r_p + 0.004, 0.130, (bx, yh, zh), M["copper_oxidized"], root, axis="X", verts=24, bev=0.002)
            # Brazed T/Y branch saddle & branch tube running towards -Y (gas) or +Y (liq)
            dir_y = -1 if kind == "gas" else 1
            cyl_axis(f"v3_branch_tee_{kind}_{bx}", r_p * 0.85, 0.220, (bx, yh + dir_y * 0.110, zh),
                     M["copper_oxidized"], root, axis="Y", verts=20, bev=0.002)
            # Silver-brazed fillet rings + green/white flux corrosion crust around the joints
            for sx_f in (-0.062, 0.062):
                std.torus(f"v3_braze_ring_{kind}_{bx}_{sx_f}", r_p + 0.004, 0.0035, (bx + sx_f, yh, zh),
                          mat=M["braze_silver"], parent=root, rot=(0, PI / 2, 0), major=20, minor=6)
            std.torus(f"v3_flux_crust_{kind}_{bx}", r_p * 0.88, 0.0045, (bx, yh + dir_y * 0.055, zh),
                      mat=M["flux_corrosion"], parent=root, rot=(PI / 2, 0, 0), major=20, minor=6)

            # Brass Flare Nut Union Connections on the branch ends (where vibration cracks & leaks happen!)
            y_flare = yh + dir_y * 0.235
            cyl_axis(f"v3_flare_hex_{kind}_{bx}", r_p * 1.35, 0.048, (bx, y_flare, zh),
                     M["brass"], root, axis="Y", verts=6, bev=0.002)
            cyl_axis(f"v3_flare_thread_{kind}_{bx}", r_p * 0.95, 0.035, (bx, y_flare + dir_y * 0.035, zh),
                     M["brass"], root, axis="Y", verts=16, bev=0.001)
            # Continuation branch copper tube & split-seam black foam insulation with gaps
            cyl_axis(f"v3_branch_cont_cu_{kind}_{bx}", r_p * 0.78, 0.340, (bx, y_flare + dir_y * 0.200, zh),
                     M["copper"], root, axis="Y", verts=18)
            cyl_axis(f"v3_branch_cont_ins_{kind}_{bx}", r_ins * 0.82, 0.240, (bx, y_flare + dir_y * 0.250, zh),
                     M["insul_black"], root, axis="Y", verts=20, bev=0.002)

    # 3. Active Refrigerant + Compressor Oil Leak Plume / Droplets at the Center Brazed Joint (x = 0.0, y = -0.08, z = 0.36)
    # Glossy golden-amber oil film & hanging droplets on the bottom of the center gas flare nut & brazed tee
    for dz_drop, r_drop in ((0.310, 0.014), (0.260, 0.010), (0.190, 0.008), (0.110, 0.009)):
        cyl_axis(f"v3_oil_droplet_{dz_drop}", r_drop, r_drop * 2.2, (0.0, -0.190, dz_drop),
                 M["oil_stain"], root, axis="Z", verts=14, bev=r_drop * 0.4)
    # Translucent green-tinted refrigerant vapor cloud escaping the cracked brazed joint
    cyl_axis("v3_refrigerant_leak_plume", 0.160, 0.260, (0.0, -0.160, 0.220),
             M["leak_gas_haze"], root, axis="Z", verts=20, bev=0.040)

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
        (roots[0], (-28, 18), 0.86, "v1_rooftop_refnet_tree"),
        (roots[1], (-26, 18), 0.86, "v2_multi_module_manifold"),
        (roots[2], (-28, 24), 0.82, "v3_leaky_brazed_cutaway"),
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

    print("Building asm_regular_vrf (3 variants)...")
    r1 = build_rooftop_vrf_refnet_tree(0.0, M)
    r2 = build_multi_module_vrf_manifold(6.2, M)
    r3 = build_leaky_brazed_joint_cutaway(12.2, M)
    roots = [r1, r2, r3]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x:.3f} x {d.y:.3f} x {d.z:.3f} m, tris {std.tri_count([r])}")

    total_tris = std.tri_count(roots)
    print(f"Total asm_regular_vrf tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    res = int(os.environ.get("PROOF_RES", 720))
    samples = 48 if res >= 720 else 24

    st = std.finish("asm_regular_vrf", roots, here=HERE, glb=True, blend=True, do_proof=False)
    t_render0 = time.time()
    render_proof(roots, os.path.join(HERE, "proof.jpg"), res=res, samples=samples)
    t_render = time.time() - t_render0
    print(f"FINISHED asm_regular_vrf: {st} | render time: {t_render:.2f}s | total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
