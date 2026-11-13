r"""asm_ceiling_xray: Tier 5 B2 System Assembly (#119).
False ceiling + cassettes + routed blue/red hydronic runs, ghost-ready ("show the pipes" module).

3 Distinct Variants:
  1. STD_asm_ceiling_xray__gypsum_cutaway_4way_cassettes (x = 0.0)
     - Semi-transparent / cutaway Gyproc gypsum ceiling grid (6.0 x 4.5 m) with perimeter shadowline reveal,
       galvanized MF5 furring hat channels & MF7 primary channels.
     - 2 recessed 4-way ceiling cassettes (`cassette_4way`, 950x950 panel / 840x840 body).
     - Saturated cobalt-blue chilled water supply (CHW S) & crimson-red return (CHW R) pipe runs on threaded
       rod Unistrut trapeze hangers, brass balancing ball valves, flexible stainless braided hoses, and
       sloped uPVC condensate drain header (1:100 fall).
  2. STD_asm_ceiling_xray__armstrong_grid_compact_cassettes (x = 8.0)
     - 600x600 mm Armstrong Prelude T-bar acoustic grid (4.8 x 4.8 m) with lifted/ghosted mineral-fibre tiles
       revealing the ceiling plenum void.
     - 4 recessed compact 4-way cassettes (`cassette_compact`, 620x620 panel / 575x575 body) in a 2x2 bay.
     - Reverse-return insulated hydronic loop (equal path length supply & return headers) with brass balancing
       valves and galvanized Unistrut P1000 trapeze supports.
  3. STD_asm_ceiling_xray__concealed_ducted_fcu_plenum (x = 15.5)
     - Cutaway hotel corridor & suite soffit bulkhead (5.6 x 4.2 m) revealing 2 concealed ducted fan-coil
       units (`fcu_ducted`, 900x620x200 slim chassis).
     - Insulated sheet-metal supply air plenum boots, 1000 mm 2-slot linear ceiling diffusers, return air
       plenum filter boxes, and chilled water supply/return + condensate header connections.

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/asm_ceiling_xray/build.py"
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
sys.path.insert(0, os.path.join(STD_DIR, "pipe_kit"))

import std  # noqa: E402
import std_indoor as ind  # noqa: E402

PI = math.pi


# ---------------------------------------------------------------- Materials
def get_materials():
    S = std._srgb
    P = std._principled
    M = dict(
        galv=std.M("galvanized"),
        steel=std.M("steel_brushed"),
        stainless=std.M("stainless"),
        brass=std.M("brass"),
        chrome=std.M("chrome"),
        copper=std.M("copper"),
        black=std.M("black_plastic"),
        rubber=std.M("rubber"),
        white_abs=std.M("white_abs", rough=0.28),
        upvc_white=std.M("upvc_white"),
        upvc_grey=std.M("upvc_grey"),
        insul_black=std.M("insulation_black"),

        # Saturated X-Ray Hydronic Pipe Jackets (Ghost-ready hero visibility)
        chw_supply_blue=P("xray_chw_supply_blue", S("#0E54C8"), rough=0.32, coat=0.25,
                          emis=S("#0E54C8"), emis_s=0.35, noise=0.04),
        chw_return_red=P("xray_chw_return_red", S("#C81E24"), rough=0.32, coat=0.25,
                         emis=S("#C81E24"), emis_s=0.35, noise=0.04),
        cond_drain_pvc=P("xray_cond_drain_pvc", S("#D8DDE0"), rough=0.30, noise=0.03),

        # Architectural Slab & Ceiling Materials
        concrete_slab=P("xray_concrete_soffit", S("#7D7B77"), rough=0.82, noise=0.14, bump=0.06),
        gypsum_opaque=P("xray_gypsum_board", S("#F2F1EC"), rough=0.84, noise=0.04),
        gypsum_ghost=P("xray_gypsum_ghost", S("#E6ECF2"), rough=0.18, trans=0.72, alpha=0.38, ior=1.45, noise=0.0),
        gypsum_cut_edge=P("xray_gypsum_cut_edge", S("#D8B888"), rough=0.75, noise=0.05),
        tbar_white=P("xray_tbar_white", S("#F0F0EC"), rough=0.30, noise=0.02),
        acoustic_tile=P("xray_acoustic_tile", S("#EBEAE2"), rough=0.80, noise=0.12, bump=0.05),
        acoustic_ghost=P("xray_acoustic_ghost", S("#DCE6F0"), rough=0.22, trans=0.70, alpha=0.35, ior=1.42, noise=0.0),
        duct_wrap=P("xray_duct_wrap", S("#32373D"), rough=0.70, noise=0.10, bump=0.08),
        led_troffer=P("xray_led_troffer", (1, 1, 1), rough=0.20, emis=(1.0, 0.97, 0.92), emis_s=4.5, noise=0.0),
        valve_handle_blue=P("xray_valve_blue", S("#0055B8"), rough=0.30, noise=0.02),
        valve_handle_red=P("xray_valve_red", S("#C8102E"), rough=0.30, noise=0.02),
    )
    return M


# ---------------------------------------------------------------- Geometry Helpers
def cyl_axis(name, r, h, loc, mat, parent, axis="Z", verts=18, bev=0.001):
    rot = {"Z": (0, 0, 0), "X": (0, PI / 2, 0), "Y": (PI / 2, 0, 0)}[axis]
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=2)


def routed_pipe(name, pts, r, mat, parent, bend_r=0.10, res=14):
    """Smooth filleted pipe run converted to a clean mesh object with end collars."""
    return ind.pipe(name, pts, r, mat, parent, bend=bend_r, res=res)


def add_balancing_valve(name, loc, axis, is_supply, M, parent):
    """Brass balancing / isolation ball valve with lever handle and pressure test ports."""
    x, y, z = loc
    cyl_axis(name + "_body", 0.024, 0.075, (x, y, z), M["brass"], parent, axis=axis, verts=16, bev=0.002)
    cyl_axis(name + "_union_a", 0.028, 0.018,
             (x - (0.042 if axis == "X" else 0), y - (0.042 if axis == "Y" else 0), z),
             M["brass"], parent, axis=axis, verts=6, bev=0.0015)
    cyl_axis(name + "_union_b", 0.028, 0.018,
             (x + (0.042 if axis == "X" else 0), y + (0.042 if axis == "Y" else 0), z),
             M["brass"], parent, axis=axis, verts=6, bev=0.0015)
    # Valve stem & insulated lever handle
    cyl_axis(name + "_stem", 0.009, 0.032, (x, y, z + 0.028), M["brass"], parent, axis="Z", verts=12, bev=0.001)
    h_mat = M["valve_handle_blue"] if is_supply else M["valve_handle_red"]
    h_size = (0.085, 0.018, 0.008) if axis == "X" else (0.018, 0.085, 0.008)
    h_loc = (x + (0.032 if axis == "X" else 0), y + (0.032 if axis == "Y" else 0), z + 0.046)
    std.rbox(name + "_lever", h_size, h_loc, mat=h_mat, parent=parent, bev=0.002, seg=2)
    # Binder test point plugs
    cyl_axis(name + "_pt_port", 0.005, 0.022, (x, y - 0.022, z + 0.015), M["brass"], parent, axis="Y", verts=8, bev=0.0005)


def add_unistrut_trapeze(name, x, y, z_pipe, z_soffit, span, axis, M, parent):
    """Galvanized Unistrut P1000 channel trapeze hanger with twin M10 threaded rods and pipe saddle clamps."""
    z_bar = z_pipe - 0.048
    if axis == "Y":
        # Channel spans along Y (pipes run along X)
        std.rbox(name + "_strut", (0.041, span, 0.041), (x, y, z_bar), mat=M["galv"], parent=parent, bev=0.0015, seg=1)
        for s in (-1, 1):
            ry = y + s * (span / 2 - 0.045)
            rod_h = z_soffit - z_bar
            cyl_axis(f"{name}_rod_{s}", 0.005, rod_h, (x, ry, z_bar + rod_h / 2), M["steel"], parent, axis="Z", verts=10, bev=0)
            std.rbox(f"{name}_plate_{s}", (0.060, 0.060, 0.005), (x, ry, z_soffit - 0.0025), mat=M["galv"], parent=parent, bev=0.001)
            cyl_axis(f"{name}_nut_{s}", 0.010, 0.008, (x, ry, z_bar - 0.024), M["galv"], parent, axis="Z", verts=6, bev=0.001)
    else:
        # Channel spans along X (pipes run along Y)
        std.rbox(name + "_strut", (span, 0.041, 0.041), (x, y, z_bar), mat=M["galv"], parent=parent, bev=0.0015, seg=1)
        for s in (-1, 1):
            rx = x + s * (span / 2 - 0.045)
            rod_h = z_soffit - z_bar
            cyl_axis(f"{name}_rod_{s}", 0.005, rod_h, (rx, y, z_bar + rod_h / 2), M["steel"], parent, axis="Z", verts=10, bev=0)
            std.rbox(f"{name}_plate_{s}", (0.060, 0.060, 0.005), (rx, y, z_soffit - 0.0025), mat=M["galv"], parent=parent, bev=0.001)
            cyl_axis(f"{name}_nut_{s}", 0.010, 0.008, (rx, y, z_bar - 0.024), M["galv"], parent, axis="Z", verts=6, bev=0.001)


def build_cassette_unit(name, loc, is_compact, M, parent):
    """Builds a standard 4-way (950 panel) or compact 4-way (620 panel) cassette at loc (z=0 ceiling plane).
    Optimized for multi-unit assembly budgets while preserving full external and cutaway silhouette fidelity."""
    grp = ind.group(name, parent)
    grp.location = loc

    pw = 0.620 if is_compact else 0.950
    ph = 0.046 if is_compact else 0.050
    bw = 0.575 if is_compact else 0.840
    bh = 0.260 if is_compact else 0.288
    gw = 0.380 if is_compact else 0.600
    slot_len = 0.384 if is_compact else 0.620
    slot_w = 0.064 if is_compact else 0.094
    slot_dist = 0.238 if is_compact else 0.373
    rod_h = 0.360

    # 1. Decoration Panel at z = -ph to 0.0 (chamfered/bevelled white ABS frame)
    std.rbox(name + "_panel", (pw, pw, ph), (0, 0, -ph / 2), mat=M["white_abs"], parent=grp, bev=0.008, seg=2)
    # 4 Directional Outlet Slots & Open Motorised Louvre Blades (at ±slot_dist on X and Y)
    for tag, sx, sy, rot_z in (("N", 0, 1, 0), ("S", 0, -1, PI), ("E", 1, 0, -PI / 2), ("W", -1, 0, PI / 2)):
        ox, oy = sx * slot_dist, sy * slot_dist
        sz_slot = (slot_len, slot_w, 0.012) if sy != 0 else (slot_w, slot_len, 0.012)
        std.rbox(f"{name}_slot_{tag}", sz_slot, (ox, oy, -ph + 0.005), mat=M["black"], parent=grp, bev=0.001, seg=1)
        sz_louv = (slot_len - 0.016, slot_w * 0.68, 0.004) if sy != 0 else (slot_w * 0.68, slot_len - 0.016, 0.004)
        rot_l = (math.radians(-28 * sy), math.radians(28 * sx), 0)
        std.rbox(f"{name}_louvre_{tag}", sz_louv, (ox, oy, -ph - 0.003), mat=M["white_abs"], parent=grp, bev=0.001, seg=1, rot=rot_l)

    # Centre Return Air Grille Frame + Louvred Intake Bars + Dark Filter Plenum
    std.rbox(name + "_grille_ recess", (gw, gw, 0.010), (0, 0, -ph + 0.004), mat=M["black"], parent=grp, bev=0.001, seg=1)
    std.rbox(name + "_grille_border", (gw - 0.008, gw - 0.008, 0.006), (0, 0, -ph + 0.002), mat=M["white_abs"], parent=grp, bev=0.001, seg=1)
    n_bars = 12 if is_compact else 16
    bar_sp = (gw - 0.040) / n_bars
    y0_bar = -((n_bars - 1) * bar_sp) / 2
    bar_ob = std.rbox(name + "_grille_bars", (gw - 0.036, 0.006, 0.005), (0, y0_bar, -ph + 0.001),
                      mat=M["white_abs"], parent=grp, bev=0.0005, seg=1)
    std.array_grid(bar_ob, ny=n_bars, dy=bar_sp)
    # Corner LED display window (-X, -Y corner)
    c_off = pw / 2 - 0.065
    std.rbox(name + "_display", (0.048, 0.018, 0.003), (-c_off, -c_off, -ph - 0.001),
             mat=M["black"], parent=grp, bev=0.0005, seg=1, rot=(0, 0, math.radians(-45)))

    # 2. Octagonal Galvanized Sheet-Metal Casing Above Ceiling (z = 0.002 to bh)
    k_cham = 0.050 if is_compact else 0.075
    ind.mesh(name + "_body", lambda bm: ind.bm_prism(bm, ind.octagon_pts(bw, bw, k_cham), 0.002, bh),
             M["galv"], grp, bev=0.003, seg=1)
    # Top ribbed cover plate & internal turbo fan / coil silhouette for X-ray views
    std.rbox(name + "_top_rib", (bw * 0.72, bw * 0.72, 0.006), (0, 0, bh + 0.003), mat=M["galv"], parent=grp, bev=0.001, seg=1)
    # Electrical box on -Y side
    std.rbox(name + "_elec_box", (0.18, 0.05, 0.11), (-bw * 0.18, -bw / 2 - 0.025, bh * 0.55), mat=M["galv"], parent=grp, bev=0.002, seg=1)

    # 3. 4 Corner Suspension Brackets & M10 Threaded Hanger Rods to Slab
    d_rod = bw / 2 - k_cham * 0.35
    for idx_r, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        rx, ry = sx * d_rod, sy * d_rod
        std.rbox(f"{name}_brkt_{idx_r}", (0.045, 0.045, 0.004), (rx, ry, bh * 0.72), mat=M["steel"], parent=grp, bev=0.0008, seg=1)
        cyl_axis(f"{name}_rod_{idx_r}", 0.005, rod_h, (rx, ry, bh * 0.72 + rod_h / 2 - 0.02), M["steel"], grp, axis="Z", verts=8, bev=0)
        cyl_axis(f"{name}_nut_{idx_r}", 0.009, 0.008, (rx, ry, bh * 0.72 + 0.008), M["steel"], grp, axis="Z", verts=6, bev=0.0008)

    # 4. Brass CHW Supply & Return Unions + Raised Condensate Drain Socket on +X Side
    xs = bw / 2
    cy_sup = -0.030 if is_compact else 0.060
    cy_ret = 0.060 if is_compact else 0.160
    cz_wat = 0.140 if is_compact else 0.160
    cy_drn = 0.150 if is_compact else 0.260
    cz_drn = 0.200 if is_compact else 0.225

    for k_nm, yy in (("sup", cy_sup), ("ret", cy_ret)):
        cyl_axis(f"{name}_{k_nm}_grommet", 0.022, 0.006, (xs + 0.003, yy, cz_wat), M["rubber"], grp, axis="X", verts=12, bev=0.0005)
        cyl_axis(f"{name}_{k_nm}_hex", 0.018, 0.024, (xs + 0.018, yy, cz_wat), M["brass"], grp, axis="X", verts=6, bev=0.001)
        cyl_axis(f"{name}_{k_nm}_thread", 0.013, 0.026, (xs + 0.040, yy, cz_wat), M["brass"], grp, axis="X", verts=12, bev=0.0005)

    cyl_axis(name + "_drain_socket", 0.014, 0.050, (xs + 0.025, cy_drn, cz_drn), M["upvc_white"], grp, axis="X", verts=12, bev=0.001)
    return grp


# ---------------------------------------------------------------- Variant 1: Gypsum Cutaway + 2x 4-Way Cassettes
def build_gypsum_cutaway_4way(x_off, M):
    """6.0 x 4.5 m cutaway + ghosted gypsum ceiling grid with 2 recessed 4-way cassettes and CHW S/R runs."""
    root = std.root("asm_ceiling_xray__gypsum_cutaway_4way_cassettes", loc=(x_off, 0, 0))
    W, D, Z_SOFFIT = 6.00, 4.50, 0.620

    # 1. Structural Concrete Slab Soffit at z = +0.620 m (cut back on front-right to let top-down & under views shine)
    std.rbox("structural_soffit_slab", (W, D * 0.55, 0.045), (0, D * 0.225, Z_SOFFIT + 0.0225),
             mat=M["concrete_slab"], parent=root, bev=0.003)

    # 2. Gyproc MF Galvanized Ceiling Framing Grid (visible across the entire 6.0 x 4.5 m bay)
    # Perimeter MF6A channels
    std.rbox("mf6_perim_N", (W, 0.025, 0.028), (0, D / 2 - 0.0125, 0.014), mat=M["galv"], parent=root, bev=0.001)
    std.rbox("mf6_perim_S", (W, 0.025, 0.028), (0, -D / 2 + 0.0125, 0.014), mat=M["galv"], parent=root, bev=0.001)
    std.rbox("mf6_perim_W", (0.025, D, 0.028), (-W / 2 + 0.0125, 0, 0.014), mat=M["galv"], parent=root, bev=0.001)
    std.rbox("mf6_perim_E", (0.025, D, 0.028), (W / 2 - 0.0125, 0, 0.014), mat=M["galv"], parent=root, bev=0.001)

    # Primary MF7 channels along Y at 1.2 m centres
    for px in (-2.4, -1.2, 0.0, 1.2, 2.4):
        std.rbox(f"mf7_primary_{px}", (0.018, D - 0.04, 0.045), (px, 0, 0.052), mat=M["galv"], parent=root, bev=0.001, seg=1)
        for py in (-1.5, 0.0, 1.5):
            h_ang = Z_SOFFIT - 0.052
            std.rbox(f"mf8_hanger_{px}_{py}", (0.025, 0.003, h_ang), (px + 0.01, py, 0.052 + h_ang / 2),
                     mat=M["galv"], parent=root, bev=0.0005, seg=1)

    # Secondary MF5 furring hat channels along X at 600 mm centres (framing around cassette openings)
    for fy in (-1.8, -1.2, -0.6, 0.6, 1.2, 1.8):
        std.rbox(f"mf5_furring_{fy}", (W - 0.04, 0.050, 0.026), (0, fy, 0.015), mat=M["galv"], parent=root, bev=0.001, seg=1)

    # 3. Cutaway + Ghosted Gypsum Ceiling Boards (z = -0.0125 to 0.0)
    # Back strip (y from +0.60 to +2.25): Opaque finished plasterboard
    std.rbox("gypsum_board_rear_opaque", (W - 0.02, 1.64, 0.0125), (0, 1.42, -0.00625),
             mat=M["gypsum_opaque"], parent=root, bev=0.0015, seg=2)
    # Left end strip (x from -2.99 to -2.10, y from -2.25 to +0.60): Opaque finished plasterboard
    std.rbox("gypsum_board_left_opaque", (0.88, 2.84, 0.0125), (-2.55, -0.82, -0.00625),
             mat=M["gypsum_opaque"], parent=root, bev=0.0015, seg=2)
    # Cutaway cross-section orange/kraft highlight edge along the cutaway boundary
    std.rbox("gypsum_cut_edge_horiz", (5.10, 0.008, 0.013), (0.44, 0.60, -0.00625),
             mat=M["gypsum_cut_edge"], parent=root, bev=0.0005)
    std.rbox("gypsum_cut_edge_vert", (0.008, 2.84, 0.013), (-2.11, -0.82, -0.00625),
             mat=M["gypsum_cut_edge"], parent=root, bev=0.0005)

    # Ghosted semi-transparent gypsum plane over front zone (framed around the two cassettes at x = -1.35 and +1.35)
    std.rbox("gypsum_ghost_center_bridge", (1.70, 2.80, 0.010), (0.0, -0.82, -0.005),
             mat=M["gypsum_ghost"], parent=root, bev=0.001)
    std.rbox("gypsum_ghost_right_wing", (1.10, 2.80, 0.010), (2.40, -0.82, -0.005),
             mat=M["gypsum_ghost"], parent=root, bev=0.001)

    # Recessed architectural downlights in the opaque rear zone
    for lx in (-2.0, -0.7, 0.7, 2.0):
        cyl_axis(f"downlight_can_{lx}", 0.045, 0.065, (lx, 1.40, 0.025), M["galv"], root, axis="Z", verts=16)
        cyl_axis(f"downlight_lens_{lx}", 0.038, 0.004, (lx, 1.40, -0.0125), M["led_troffer"], root, axis="Z", verts=16)

    # 4. Two Recessed 4-Way Cassettes at x = -1.35 m and x = +1.35 m, y = -0.20 m
    cas_positions = [(-1.35, -0.20, 0.0), (1.35, -0.20, 0.0)]
    for idx, pos in enumerate(cas_positions):
        build_cassette_unit(f"cassette_4way_{idx+1}", pos, is_compact=False, M=M, parent=root)

    # 5. Routed Saturated Cobalt-Blue CHW Supply & Crimson-Red CHW Return Main Headers + Branch Drops
    # Main header runs along X at y = +0.85 m (Supply) and y = +1.05 m (Return), elevation z = +0.380 m
    z_hdr = 0.380
    y_sup_hdr = 0.850
    y_ret_hdr = 1.030

    # Main CHW Supply Header (Cobalt Blue, Ø84 mm insulated OD -> r = 0.042 m)
    routed_pipe("chw_supply_main_header", [(-2.95, y_sup_hdr, z_hdr), (2.20, y_sup_hdr, z_hdr)],
                0.042, M["chw_supply_blue"], root, bend_r=0.15)
    # Main CHW Return Header (Crimson Red, Ø84 mm insulated OD -> r = 0.042 m)
    routed_pipe("chw_return_main_header", [(-2.95, y_ret_hdr, z_hdr), (2.20, y_ret_hdr, z_hdr)],
                0.042, M["chw_return_red"], root, bend_r=0.15)

    # Branch takeoffs for each 4-Way Cassette:
    # Cassette ports on +X side of body (body half = 0.420, port at cx + 0.474):
    #   conn_supply = (cy + 0.06, 0.160), conn_return = (cy + 0.16, 0.160), conn_drain = (cy + 0.26, 0.225)
    for idx, (cx, cy, _) in enumerate(cas_positions):
        px_port = cx + 0.474
        py_sup = cy + 0.060
        py_ret = cy + 0.160
        py_drn = cy + 0.260
        bx_run = cx + 0.780

        # Supply branch (from header y_sup_hdr at z_hdr -> south along bx_run -> drop to z=0.160 -> into port)
        sup_pts = [
            (bx_run, y_sup_hdr, z_hdr),
            (bx_run, py_sup, z_hdr),
            (bx_run, py_sup, 0.160),
            (px_port, py_sup, 0.160),
        ]
        routed_pipe(f"chw_supply_branch_{idx+1}", sup_pts, 0.032, M["chw_supply_blue"], root, bend_r=0.09)
        add_balancing_valve(f"valve_chw_sup_{idx+1}", (bx_run, (y_sup_hdr + py_sup) / 2, z_hdr), "Y", True, M, root)

        # Return branch (from header y_ret_hdr at z_hdr -> south along bx_run + 0.16 -> drop to z=0.160 -> into port)
        bx_ret = bx_run + 0.160
        ret_pts = [
            (bx_ret, y_ret_hdr, z_hdr),
            (bx_ret, py_ret, z_hdr),
            (bx_ret, py_ret, 0.160),
            (px_port, py_ret, 0.160),
        ]
        routed_pipe(f"chw_return_branch_{idx+1}", ret_pts, 0.032, M["chw_return_red"], root, bend_r=0.09)
        add_balancing_valve(f"valve_chw_ret_{idx+1}", (bx_ret, (y_ret_hdr + py_ret) / 2 + 0.10, z_hdr), "Y", False, M, root)

        # Stainless braided flex hose collars at cassette entry
        cyl_axis(f"flex_collar_sup_{idx+1}", 0.022, 0.12, (px_port + 0.07, py_sup, 0.160), M["stainless"], root, axis="X")
        cyl_axis(f"flex_collar_ret_{idx+1}", 0.022, 0.12, (px_port + 0.07, py_ret, 0.160), M["stainless"], root, axis="X")

        # Condensate drain branch (pump-lifted from z=0.225 up to z=0.310, then sloped down into main drain header at y=0.65)
        drn_pts = [
            (px_port, py_drn, 0.225),
            (px_port + 0.14, py_drn, 0.225),
            (px_port + 0.14, py_drn, 0.295),
            (px_port + 0.14, 0.650, 0.285 - idx * 0.020),
        ]
        routed_pipe(f"cond_drain_branch_{idx+1}", drn_pts, 0.016, M["cond_drain_pvc"], root, bend_r=0.05)

    # Sloped uPVC Condensate Drain Header (1:100 slope from x = +2.10 down to x = -2.95 at y = 0.650 m)
    routed_pipe("cond_drain_main_header", [(2.15, 0.650, 0.290), (-2.95, 0.650, 0.240)],
                0.020, M["cond_drain_pvc"], root, bend_r=0.06)

    # 6. Threaded Rod Trapeze Hangers supporting the Main Headers
    for tx in (-2.5, -1.3, -0.1, 1.1, 2.0):
        add_unistrut_trapeze(f"trapeze_hdr_{tx}", tx, (y_sup_hdr + y_ret_hdr) / 2, z_hdr, Z_SOFFIT, 0.48, "Y", M, root)

    # Ports at assembly boundary (-X entry)
    ind.port("PORT_chw_supply_in", (-2.95, y_sup_hdr, z_hdr), (-1, 0, 0), root)
    ind.port("PORT_chw_return_out", (-2.95, y_ret_hdr, z_hdr), (-1, 0, 0), root)
    ind.port("PORT_drain_out", (-2.95, 0.650, 0.240), (-1, 0, 0), root)

    return root


# ---------------------------------------------------------------- Variant 2: Armstrong Grid + 4x Compact Cassettes
def build_armstrong_grid_compact(x_off, M):
    """4.8 x 4.8 m 600x600 mm Armstrong T-bar grid with lifted/ghosted tiles, 4 compact cassettes & reverse-return loop."""
    root = std.root("asm_ceiling_xray__armstrong_grid_compact_cassettes", loc=(x_off, 0, 0))
    W, D, Z_SOFFIT = 4.80, 4.80, 0.600

    # 1. Partial Concrete Slab Soffit at z = +0.600 m
    std.rbox("grid_concrete_soffit", (W, D * 0.45, 0.045), (0, D * 0.275, Z_SOFFIT + 0.0225),
             mat=M["concrete_slab"], parent=root, bev=0.003)

    # 2. Armstrong Prelude 24 XL 600x600 mm Exposed T-Bar Grid (8 x 8 bays across 4.8 x 4.8 m)
    # Main runners along Y every 0.60 m
    for i in range(9):
        gx = -2.40 + i * 0.60
        std.rbox(f"t24_main_flange_{i}", (0.024, D, 0.002), (gx, 0, 0.001), mat=M["tbar_white"], parent=root, bev=0.0004, seg=1)
        std.rbox(f"t24_main_web_{i}", (0.002, D, 0.038), (gx, 0, 0.019), mat=M["galv"], parent=root, bev=0.0004, seg=1)
    # Cross tees along X every 0.60 m
    for j in range(9):
        gy = -2.40 + j * 0.60
        std.rbox(f"t24_cross_flange_{j}", (W, 0.024, 0.002), (0, gy, 0.001), mat=M["tbar_white"], parent=root, bev=0.0004, seg=1)
        std.rbox(f"t24_cross_web_{j}", (W, 0.002, 0.028), (0, gy, 0.014), mat=M["galv"], parent=root, bev=0.0004, seg=1)

    # 3. Four Compact 4-Way Cassettes (620x620 panel fits 600x600 grid cell centres)
    # Placed at cell centres: (±0.90, ±0.90)
    compact_coords = [
        (-0.90, -0.90),
        (0.90, -0.90),
        (-0.90, 0.90),
        (0.90, 0.90),
    ]
    for idx, (cx, cy) in enumerate(compact_coords):
        build_cassette_unit(f"cassette_compact_{idx+1}", (cx, cy, 0.0), is_compact=True, M=M, parent=root)

    # 4. Acoustic Tiles: Mix of Opaque Perimeter Tiles, Ghosted X-Ray Tiles, Lifted/Exploded Tiles, and LED Troffers
    cell_centers = [-2.1, -1.5, -0.9, -0.3, 0.3, 0.9, 1.5, 2.1]
    for cx in cell_centers:
        for cy in cell_centers:
            # Skip cells occupied by the 4 compact cassettes
            if any(abs(cx - kx) < 0.1 and abs(cy - ky) < 0.1 for kx, ky in compact_coords):
                continue
            # LED Troffers at (-0.3, -0.9), (0.3, 0.9), (-1.5, 0.3), (1.5, -0.3)
            if (round(cx, 1), round(cy, 1)) in [(-0.3, -0.9), (0.3, 0.9), (-1.5, 0.3), (1.5, -0.3)]:
                std.rbox(f"troffer_frame_{cx}_{cy}", (0.585, 0.585, 0.014), (cx, cy, 0.007), mat=M["tbar_white"], parent=root, bev=0.001)
                std.rbox(f"troffer_lens_{cx}_{cy}", (0.540, 0.540, 0.003), (cx, cy, 0.001), mat=M["led_troffer"], parent=root)
                continue
            # Lifted / Floating inspection tiles near the front-centre pipe loop (exploded view effect)
            if (round(cx, 1), round(cy, 1)) in [(-0.3, -1.5), (0.3, -1.5), (0.3, -0.3)]:
                tilt = (math.radians(10), math.radians(-8), math.radians(5))
                std.rbox(f"tile_lifted_{cx}_{cy}", (0.580, 0.580, 0.015), (cx + 0.03, cy, 0.085),
                         mat=M["acoustic_tile"], parent=root, bev=0.0015, rot=tilt)
                continue
            # Central X-ray zone: Ghosted semi-transparent tiles or open void to reveal reverse-return loop
            if -1.6 < cx < 1.6 and -1.6 < cy < 1.2:
                if (round(cx * 10) + round(cy * 10)) % 12 == 0:
                    std.rbox(f"tile_ghost_{cx}_{cy}", (0.582, 0.582, 0.012), (cx, cy, 0.008),
                             mat=M["acoustic_ghost"], parent=root, bev=0.001)
                # Otherwise leave open for crisp pipe visibility
                continue
            # Outer perimeter cells: solid mineral-fibre tegular tiles
            std.rbox(f"tile_solid_{cx}_{cy}", (0.584, 0.584, 0.015), (cx, cy, 0.008),
                     mat=M["acoustic_tile"], parent=root, bev=0.0015, seg=1)

    # 5. Reverse-Return Insulated Hydronic Loop & Galvanized Unistrut P1000 Supports
    # Reverse-return principle:
    #   Supply enters at (-2.35, -0.15, 0.36), feeds West row (-0.90) then East row (+0.90)
    #   Return collects from West row first, travels to East row, and exits via return main at (+2.35 -> -2.35, +0.15, 0.36)
    z_loop = 0.360
    # Main Supply Spine (Cobalt Blue)
    routed_pipe("rr_chw_supply_spine",
                [(-2.35, -0.18, z_loop), (1.65, -0.18, z_loop)],
                0.038, M["chw_supply_blue"], root, bend_r=0.12)
    # Main Reverse-Return Spine (Crimson Red - loops around East end to equalize hydraulic path length)
    routed_pipe("rr_chw_return_spine",
                [(-0.20, 0.02, z_loop), (1.85, 0.02, z_loop), (1.85, 0.22, z_loop), (-2.35, 0.22, z_loop)],
                0.038, M["chw_return_red"], root, bend_r=0.12)

    # Connect each of the 4 compact cassettes to the Reverse-Return Spine
    # Compact cassette ports on +X side: body half = 0.2875, port x = cx + 0.34, conn_supply=(-0.03, 0.14), conn_return=(0.06, 0.14)
    for idx, (cx, cy) in enumerate(compact_coords):
        px_p = cx + 0.340
        py_s = cy - 0.030
        py_r = cy + 0.060
        bx_s = cx + 0.580
        bx_r = cx + 0.720

        routed_pipe(f"rr_sup_drop_{idx+1}",
                    [(bx_s, -0.18, z_loop), (bx_s, py_s, z_loop), (bx_s, py_s, 0.140), (px_p, py_s, 0.140)],
                    0.028, M["chw_supply_blue"], root, bend_r=0.08)
        routed_pipe(f"rr_ret_drop_{idx+1}",
                    [(bx_r, 0.02, z_loop), (bx_r, py_r, z_loop), (bx_r, py_r, 0.140), (px_p, py_r, 0.140)],
                    0.028, M["chw_return_red"], root, bend_r=0.08)
        add_balancing_valve(f"rr_valve_s_{idx+1}", (bx_s, (py_s - 0.18) / 2, z_loop), "Y", True, M, root)
        add_balancing_valve(f"rr_valve_r_{idx+1}", (bx_r, (py_r + 0.02) / 2, z_loop), "Y", False, M, root)

        # Condensate drain connection to central drain header at y = -0.35 m
        py_d = cy + 0.150
        routed_pipe(f"rr_drain_drop_{idx+1}",
                    [(px_p, py_d, 0.200), (px_p + 0.12, py_d, 0.250), (px_p + 0.12, -0.35, 0.240)],
                    0.015, M["cond_drain_pvc"], root, bend_r=0.05)

    # Central Condensate Drain Header
    routed_pipe("rr_drain_header", [(1.75, -0.35, 0.250), (-2.35, -0.35, 0.210)],
                0.018, M["cond_drain_pvc"], root, bend_r=0.06)

    # Unistrut P1000 Trapeze Supports along the central spine and branch headers
    for ux in (-2.0, -1.0, 0.0, 1.0, 1.75):
        add_unistrut_trapeze(f"rr_unistrut_main_{ux}", ux, 0.02, z_loop, Z_SOFFIT, 0.62, "Y", M, root)
    for cx, _ in ((-0.90, 0), (0.90, 0)):
        for uy in (-0.55, 0.55):
            add_unistrut_trapeze(f"rr_unistrut_br_{cx}_{uy}", cx + 0.65, uy, z_loop, Z_SOFFIT, 0.36, "X", M, root)

    return root


# ---------------------------------------------------------------- Variant 3: Concealed Ducted FCU Plenum
def build_concealed_ducted_fcu_plenum(x_off, M):
    """5.6 x 4.2 m cutaway hotel corridor soffit revealing 2 concealed ducted FCUs, plenum boots, linear diffusers & CHW headers."""
    root = std.root("asm_ceiling_xray__concealed_ducted_fcu_plenum", loc=(x_off, 0, 0))
    W, D, Z_SOFFIT = 5.60, 4.20, 0.620

    # 1. Structural Concrete Slab Soffit & Corridor Partition Bulkhead Wall
    std.rbox("fcu_concrete_soffit", (W, D * 0.50, 0.045), (0, D * 0.25, Z_SOFFIT + 0.0225),
             mat=M["concrete_slab"], parent=root, bev=0.003)

    # Hotel Corridor dropped bulkhead step & vertical fascia at y = -0.35 m (z = 0.0 to 0.26 m)
    # Left half is opaque finished gypsum bulkhead; right half is ghosted/cutaway to reveal the linear diffuser plenum boots!
    std.rbox("corridor_soffit_opaque_L", (2.20, 1.60, 0.015), (-1.70, 0.55, -0.0075),
             mat=M["gypsum_opaque"], parent=root, bev=0.0015)
    std.rbox("corridor_bulkhead_step_L", (2.20, 0.015, 0.220), (-1.70, -0.25, 0.100),
             mat=M["gypsum_opaque"], parent=root, bev=0.0015)
    # Cutaway orange section line on bulkhead
    std.rbox("corridor_cut_edge", (0.008, 1.60, 0.016), (-0.60, 0.55, -0.0075),
             mat=M["gypsum_cut_edge"], parent=root, bev=0.0005)
    # Ghosted soffit plane on right side
    std.rbox("corridor_soffit_ghost_R", (3.38, 1.60, 0.012), (1.10, 0.55, -0.006),
             mat=M["gypsum_ghost"], parent=root, bev=0.001)

    # 2. Two Concealed Ducted Fan-Coil Units (`fcu_ducted` slim 900x620x200 chassis + 2-slot 1000mm linear diffusers)
    # Placed at x = -1.30 m and x = +1.30 m
    fcu_xs = (-1.30, 1.30)
    for idx, fx in enumerate(fcu_xs):
        grp = ind.group(f"fcu_ducted_station_{idx+1}", root)
        grp.location = (fx, 0, 0)

        # Build 1000 mm 2-Slot Linear Ceiling Diffuser at y = -0.55 m, flush at z = 0.0
        L_diff, W_diff, H_plen = 1.050, 0.130, 0.175
        y_diff = -0.550
        std.rbox(f"diffuser_frame_{idx}", (L_diff, W_diff, 0.006), (0, y_diff, -0.003),
                 mat=M["tbar_white"], parent=grp, bev=0.001)
        std.rbox(f"diffuser_center_bar_{idx}", (L_diff - 0.04, 0.014, 0.018), (0, y_diff, 0.006),
                 mat=M["tbar_white"], parent=grp, bev=0.0008)
        for sy in (-0.028, 0.028):
            std.rbox(f"diffuser_slot_well_{idx}_{sy}", (L_diff - 0.04, 0.026, 0.014), (0, y_diff + sy, 0.008),
                     mat=M["black"], parent=grp)

        # Insulated sheet-metal supply air plenum boot above the linear diffuser
        std.rbox(f"plenum_boot_box_{idx}", (L_diff - 0.04, W_diff + 0.05, H_plen), (0, y_diff, H_plen / 2),
                 mat=M["galv"], parent=grp, bev=0.002)
        # Twin Ø160 mm supply spigots & acoustic insulated transition ducts from FCU discharge (y = 0.25) to plenum boot (y = -0.46)
        for sx in (-0.26, 0.26):
            cyl_axis(f"supply_spigot_{idx}_{sx}", 0.075, 0.06, (sx, y_diff + 0.11, 0.115), M["galv"], grp, axis="Y", verts=20)
            cyl_axis(f"insulated_supply_duct_{idx}_{sx}", 0.088, 0.68, (sx, -0.10, 0.145), M["duct_wrap"], grp, axis="Y", verts=24, bev=0.003)
            # Galvanized draw-band clamps at both ends of acoustic duct
            for cy_clamp in (-0.42, 0.22):
                cyl_axis(f"duct_clamp_{idx}_{sx}_{cy_clamp}", 0.091, 0.018, (sx, cy_clamp, 0.145), M["steel"], grp, axis="Y", verts=24)

        # Concealed Ducted FCU Chassis (920 W x 620 D x 210 H mm at y = 0.56 m, z_bottom = 0.050 m)
        BW, BD, BH = 0.920, 0.620, 0.210
        yc_fcu = 0.560
        zc_fcu = 0.050 + BH / 2
        std.rbox(f"fcu_galv_casing_{idx}", (BW, BD, BH), (0, yc_fcu, zc_fcu), mat=M["galv"], parent=grp, bev=0.003)
        # Top X-ray inspection cutaway on FCU #2 showing dual centrifugal Sirocco blowers and copper-fin cooling coil
        std.rbox(f"fcu_coil_block_{idx}", (BW - 0.12, 0.070, BH - 0.04), (0, yc_fcu - 0.16, zc_fcu + 0.01),
                 mat=M["steel"], parent=grp, bev=0.001)
        for bx_fan in (-0.22, 0.22):
            cyl_axis(f"fcu_blower_{idx}_{bx_fan}", 0.072, 0.18, (bx_fan, yc_fcu + 0.08, zc_fcu + 0.01),
                     M["black"], grp, axis="X", verts=20)
        # Rear return air plenum & pleated filter rack (+Y = 0.91 m)
        std.rbox(f"fcu_return_filter_{idx}", (BW - 0.08, 0.06, BH - 0.04), (0, yc_fcu + BD / 2 + 0.03, zc_fcu),
                 mat=M["acoustic_tile"], parent=grp, bev=0.0015)
        # Insulated condensate drain pan under coil
        std.rbox(f"fcu_drain_pan_{idx}", (BW + 0.06, 0.24, 0.030), (0.02, yc_fcu - 0.16, 0.035),
                 mat=M["black"], parent=grp, bev=0.002)
        # Electrical terminal box on -X side
        std.rbox(f"fcu_elec_box_{idx}", (0.055, 0.16, 0.12), (-BW / 2 - 0.0275, yc_fcu, zc_fcu),
                 mat=M["galv"], parent=grp, bev=0.0015)

        # 4 Corner M10 threaded suspension rods to slab
        for rx in (-BW / 2 - 0.02, BW / 2 + 0.02):
            for ry in (yc_fcu - 0.22, yc_fcu + 0.22):
                h_rod = Z_SOFFIT - 0.04
                cyl_axis(f"fcu_rod_{idx}_{rx}_{ry}", 0.005, h_rod, (rx, ry, 0.04 + h_rod / 2), M["steel"], grp, axis="Z", verts=10, bev=0)
                std.rbox(f"fcu_bracket_{idx}_{rx}_{ry}", (0.04, 0.04, 0.004), (rx, ry, zc_fcu - 0.02), mat=M["steel"], parent=grp, bev=0.001)

        # Brass CHW Supply & Return unions on +X side of FCU (x = +0.460)
        px_conn = BW / 2
        cyl_axis(f"fcu_chw_sup_union_{idx}", 0.018, 0.055, (px_conn + 0.028, yc_fcu - 0.18, 0.110), M["brass"], grp, axis="X", verts=6)
        cyl_axis(f"fcu_chw_ret_union_{idx}", 0.018, 0.055, (px_conn + 0.028, yc_fcu - 0.12, 0.190), M["brass"], grp, axis="X", verts=6)

        # Connect FCU to Corridor Chilled Water Headers running at y = +1.25 m (Supply) and y = +1.42 m (Return), z = 0.400 m
        wx_conn = fx + px_conn + 0.055
        bx_pipe = fx + 0.720
        routed_pipe(f"fcu_sup_branch_{idx+1}",
                    [(bx_pipe, 1.25, 0.400), (bx_pipe, yc_fcu - 0.18, 0.400),
                     (bx_pipe, yc_fcu - 0.18, 0.110), (wx_conn, yc_fcu - 0.18, 0.110)],
                    0.030, M["chw_supply_blue"], root, bend_r=0.08)
        routed_pipe(f"fcu_ret_branch_{idx+1}",
                    [(bx_pipe + 0.14, 1.42, 0.400), (bx_pipe + 0.14, yc_fcu - 0.12, 0.400),
                     (bx_pipe + 0.14, yc_fcu - 0.12, 0.190), (wx_conn, yc_fcu - 0.12, 0.190)],
                    0.030, M["chw_return_red"], root, bend_r=0.08)
        add_balancing_valve(f"fcu_valve_s_{idx+1}", (bx_pipe, 0.85, 0.400), "Y", True, M, root)
        add_balancing_valve(f"fcu_valve_r_{idx+1}", (bx_pipe + 0.14, 0.92, 0.400), "Y", False, M, root)

        # Condensate drain line from FCU pan to corridor drain header at y = +1.10 m
        routed_pipe(f"fcu_drain_branch_{idx+1}",
                    [(wx_conn, yc_fcu - 0.24, 0.035), (bx_pipe + 0.25, yc_fcu - 0.24, 0.035),
                     (bx_pipe + 0.25, 1.10, 0.220)],
                    0.015, M["cond_drain_pvc"], root, bend_r=0.05)

    # 3. Corridor Main Chilled Water Headers & Condensate Header along X (x = -2.75 to +2.45 m)
    routed_pipe("corridor_chw_supply_header", [(-2.75, 1.25, 0.400), (2.45, 1.25, 0.400)],
                0.042, M["chw_supply_blue"], root, bend_r=0.14)
    routed_pipe("corridor_chw_return_header", [(-2.75, 1.42, 0.400), (2.45, 1.42, 0.400)],
                0.042, M["chw_return_red"], root, bend_r=0.14)
    routed_pipe("corridor_drain_header", [(2.40, 1.10, 0.230), (-2.75, 1.10, 0.180)],
                0.020, M["cond_drain_pvc"], root, bend_r=0.06)

    for tx in (-2.3, -1.0, 0.2, 1.4, 2.3):
        add_unistrut_trapeze(f"corridor_trapeze_{tx}", tx, 1.335, 0.400, Z_SOFFIT, 0.46, "Y", M, root)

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
        (roots[0], (-32, 24), 0.86, "v1_gypsum_4way"),
        (roots[1], (-28, 28), 0.86, "v2_grid_compact"),
        (roots[2], (-32, 22), 0.86, "v3_fcu_plenum"),
    ]
    tiles = []
    base = os.path.splitext(out_jpg)[0]

    for i, (rt, (az, el), extra_dist, label) in enumerate(shots):
        desc = set(std._descendants(rt))
        hide = [o for o in sc.objects if o not in desc]
        for o in hide:
            o.hide_render = True

        lo, hi = std.bbox([rt])
        objs = std._studio(lo, hi)
        objs[0].hide_render = True  # Hide floor sweep so both under-ceiling and cutaway angles are unobstructed

        # Add under-ceiling fill light so cassette decoration panels & linear grilles read clearly
        s = max((hi - lo).length, 0.5)
        cx, cy, cz = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2
        l_under = bpy.data.lights.new("_under_fill", "AREA")
        l_under.shape = "RECTANGLE"
        l_under.size = 1.8 * s
        l_under.size_y = 1.2 * s
        l_under.energy = 160 * s * s
        l_under.color = (0.96, 0.98, 1.0)
        o_under = bpy.data.objects.new("_under_fill", l_under)
        sc.collection.objects.link(o_under)
        o_under.location = (cx - 0.8 * s, cy - 1.5 * s, lo.z - 1.2 * s)
        o_under.rotation_euler = (Vector((cx, cy, cz)) - o_under.location).to_track_quat("-Z", "Y").to_euler()
        o_under.visible_camera = False

        cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        cam.data.lens = 65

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

        for name in list(bpy.data.objects.keys()):
            if name.startswith(("_cam", "_key", "_fill", "_rim", "_studio", "_under")):
                ob = bpy.data.objects.get(name)
                if ob:
                    bpy.data.objects.remove(ob, do_unlink=True)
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

    print("Building asm_ceiling_xray (3 variants)...")
    r1 = build_gypsum_cutaway_4way(0.0, M)
    r2 = build_armstrong_grid_compact(8.0, M)
    r3 = build_concealed_ducted_fcu_plenum(15.5, M)
    roots = [r1, r2, r3]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x:.3f} x {d.y:.3f} x {d.z:.3f} m, tris {std.tri_count([r])}")

    total_tris = std.tri_count(roots)
    print(f"Total asm_ceiling_xray tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    res = int(os.environ.get("PROOF_RES", 720))
    samples = 48 if res >= 720 else 24

    st = std.finish("asm_ceiling_xray", roots, here=HERE, glb=True, blend=True, do_proof=False)
    t_render0 = time.time()
    render_proof(roots, os.path.join(HERE, "proof.jpg"), res=res, samples=samples)
    t_render = time.time() - t_render0
    print(f"FINISHED asm_ceiling_xray: {st} | render time: {t_render:.2f}s | total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
