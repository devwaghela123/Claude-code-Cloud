r"""AVITOR Standard Kit: riser_shaft (Tier 3 Asset #25).
Multi-story MEP service riser with cutaway visualization.

Conventions (README.md):
- Origin: (0, 0, 0) at lower floor level shaft centre.
- Front face faces -Y (architectural cutaway reveal showing penetrations, piping, and services).
- Total height ~2.650 m (two floor levels: lower floor at Z = 0, intermediate slab at Z = 1.250 m, top slab at Z = 2.500 m).
- Root empties:
  - STD_riser_shaft__commercial_chilled_hot
  - STD_riser_shaft__residential_compact
  - STD_riser_shaft__industrial_heavy

CRITICAL CONSTRAINTS:
- CARRIES:
  1. Chilled water (2 blue: supply + return) with insulation jacket
  2. Hot water (2 red: supply + return) with insulation jacket
  3. UPVC drainage stack
  4. Electrical containment (busway trunking / conduits / cable ladder)
  5. Floor penetration firestop collars (red intumescent wrap / steel collar)
- STRICTLY NO condenser water pipes (AVITOR is air-cooled).
- Define PORT_<kind>_<n> empties with local -Z along pipe departure direction.

Variants:
1. commercial_chilled_hot: 2 CHW (blue insulated Ø89 mm / DN80), 2 HW (red insulated Ø60 mm / DN50),
   branch tap-offs with brass ball valves, UPVC drain stack (Ø110 mm with sweep tee & cleanout),
   800A copper electrical busway trunking with tap-off box, 150 mm concrete floor slab with
   penetration opening, galvanized riser clamps, and Hilti-style red intumescent firestop collars.
2. residential_compact: 2 insulated hydronic pipes (blue CHW / red HW), soil & waste stack with
   P-trap connection, 4-conduit PVC electrical bundle in strut clamps, acoustic rockwool shaft wall lining.
3. industrial_heavy: Large bore flanged CHW/HW lines (DN100 / 4" Class 150 flanged spools),
   twin drainage stacks (Ø160 mm soil + Ø75 mm vent), vertical cable ladder with armored multicore
   power feeder cables in trefoil cleats, and heavy steel floor sleeves with firestop seals.

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/riser_shaft/build.py"
"""
import math
import os
import sys
import time
import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402


# ---------------------------------------------------------------- geometry helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.001, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)


def hex_nut(name, af, thick, loc, mat, parent, axis="Z"):
    """Hex nut or bolt head with across-flats dimension af."""
    r = (af / 2.0) / math.cos(math.pi / 6.0)
    return cyl_axis(name, r, thick, loc, mat, parent, axis=axis, verts=6, bev=thick * 0.15)


def make_port(name, loc, direction, parent):
    """Empty whose local -Z points along the pipe departure direction (README & mep.py convention)."""
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "ARROWS"
    e.empty_display_size = 0.05
    e.location = loc
    d = Vector(direction).normalized()
    e.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return std._link(e, parent)


# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    m_galv = std.M("galvanized")
    m_steel = std.M("steel_brushed")
    m_stainless = std.M("stainless")
    m_brass = std.M("brass")
    m_black = std.M("black_plastic")
    m_upvc = std.M("upvc_grey")
    m_jacket_blue = std.M("jacket_blue")
    m_jacket_red = std.M("jacket_red")
    m_rubber = std.M("rubber")

    # Custom riser architectural materials
    m_concrete = std._principled("riser_concrete", S("#828385"), rough=0.85, noise=0.16, bump=0.08)
    m_concrete_core = std._principled("riser_concrete_cut", S("#6D6E70"), rough=0.90, noise=0.20, bump=0.12)
    m_firestop_red = std._principled("riser_firestop_red", S("#BA1A1A"), rough=0.38, noise=0.04)
    m_intumescent = std._principled("riser_intumescent_wrap", S("#2B2927"), rough=0.80, noise=0.12, bump=0.15)
    m_busway_alu = std._principled("riser_busway_housing", S("#A3A8AD"), rough=0.35, metal=0.85, noise=0.05)
    m_acoustic_rockwool = std._principled("riser_acoustic_rockwool", S("#B5A67A"), rough=0.92, noise=0.25, bump=0.20)
    m_acoustic_perf = std._principled("riser_acoustic_facing", S("#9CA3AF"), rough=0.45, metal=0.7, noise=0.10)
    m_flange_primer = std._principled("riser_pipe_primer", S("#8B3A2B"), rough=0.55, noise=0.06)

    return dict(
        galv=m_galv,
        steel=m_steel,
        stainless=m_stainless,
        brass=m_brass,
        black=m_black,
        upvc=m_upvc,
        jacket_blue=m_jacket_blue,
        jacket_red=m_jacket_red,
        rubber=m_rubber,
        concrete=m_concrete,
        concrete_cut=m_concrete_core,
        firestop_red=m_firestop_red,
        intumescent=m_intumescent,
        busway_alu=m_busway_alu,
        rockwool=m_acoustic_rockwool,
        acoustic_perf=m_acoustic_perf,
        flange_primer=m_flange_primer,
        lever_blue=std._principled("riser_lever_blue", S("#0D47A1"), rough=0.35),
        lever_red=std._principled("riser_lever_red", S("#B71C1C"), rough=0.35),
    )


# ---------------------------------------------------------------- Structural Shaft Cutaway Frame
def build_shaft_structure(parent, M, shaft_w=1.100, shaft_d=0.700, opening_w=0.850, opening_d=0.480, variant_type="smooth"):
    """Multi-story concrete shaft with architectural cutaway on front and right side."""
    z_floor = 0.000
    z_mid = 1.250
    z_ceil = 2.500
    slab_th = 0.150

    # Back solid masonry shaft wall (at Y = +shaft_d / 2 = +0.350 m)
    std.rbox("shaft_back_wall", (shaft_w, 0.080, z_ceil + slab_th), (0, shaft_d / 2.0 + 0.040, (z_ceil + slab_th) / 2.0), mat=M["concrete"], parent=parent, bev=0.003)

    # Left solid masonry shaft wall (at X = -shaft_w / 2 = -0.550 m)
    std.rbox("shaft_left_wall", (0.080, shaft_d, z_ceil + slab_th), (-shaft_w / 2.0 - 0.040, 0, (z_ceil + slab_th) / 2.0), mat=M["concrete"], parent=parent, bev=0.003)

    # 1. Lower Ground Slab (Z = -0.150 to 0.000 m) with penetration opening
    std.rbox("slab_lower_back", (shaft_w + 0.100, (shaft_d - opening_d) / 2.0, slab_th), (0, (shaft_d + opening_d) / 4.0, -slab_th / 2.0), mat=M["concrete"], parent=parent, bev=0.002)
    std.rbox("slab_lower_left", ((shaft_w - opening_w) / 2.0, opening_d, slab_th), (-(shaft_w + opening_w) / 4.0, 0, -slab_th / 2.0), mat=M["concrete"], parent=parent, bev=0.002)

    # 2. Intermediate Floor Slab (Z = 1.250 to 1.400 m) with penetration opening
    z_mid_c = z_mid + slab_th / 2.0
    # Back portion of slab
    std.rbox("slab_mid_back", (shaft_w + 0.100, (shaft_d - opening_d) / 2.0, slab_th), (0, (shaft_d + opening_d) / 4.0, z_mid_c), mat=M["concrete"], parent=parent, bev=0.002)
    # Left portion of slab
    std.rbox("slab_mid_left", ((shaft_w - opening_w) / 2.0, opening_d, slab_th), (-(shaft_w + opening_w) / 4.0, 0, z_mid_c), mat=M["concrete"], parent=parent, bev=0.002)
    # Cutaway section reveal faces on slab opening (exposed core concrete)
    std.rbox("slab_cut_front", (opening_w, 0.010, slab_th), (0, -opening_d / 2.0, z_mid_c), mat=M["concrete_cut"], parent=parent)
    std.rbox("slab_cut_right", (0.010, opening_d, slab_th), (opening_w / 2.0, 0, z_mid_c), mat=M["concrete_cut"], parent=parent)

    # 3. Top Ceiling Slab (Z = 2.500 to 2.650 m) with penetration opening
    z_ceil_c = z_ceil + slab_th / 2.0
    std.rbox("slab_top_back", (shaft_w + 0.100, (shaft_d - opening_d) / 2.0, slab_th), (0, (shaft_d + opening_d) / 4.0, z_ceil_c), mat=M["concrete"], parent=parent, bev=0.002)
    std.rbox("slab_top_left", ((shaft_w - opening_w) / 2.0, opening_d, slab_th), (-(shaft_w + opening_w) / 4.0, 0, z_ceil_c), mat=M["concrete"], parent=parent, bev=0.002)

    # Steel structural support Unistrut channel bearers anchored across opening at slab level
    for uy in (-opening_d / 2.0 + 0.050, opening_d / 2.0 - 0.050):
        std.rbox(f"bearer_channel_{uy:.2f}", (opening_w + 0.080, 0.0413, 0.0413), (0, uy, z_mid + slab_th + 0.021), mat=M["galv"], parent=parent, bev=0.002)

    # If acoustic variant: add acoustic rockwool lining and perforated facing to back and side walls
    if variant_type == "acoustic":
        # Back wall rockwool layer
        std.rbox("acoustic_batt_back", (shaft_w - 0.020, 0.040, z_ceil - 0.050), (0, shaft_d / 2.0 - 0.020, z_ceil / 2.0), mat=M["rockwool"], parent=parent, bev=0.005)
        std.rbox("acoustic_perf_back", (shaft_w - 0.020, 0.002, z_ceil - 0.050), (0, shaft_d / 2.0 - 0.041, z_ceil / 2.0), mat=M["acoustic_perf"], parent=parent)
        # Left wall rockwool layer
        std.rbox("acoustic_batt_left", (0.040, shaft_d - 0.040, z_ceil - 0.050), (-shaft_w / 2.0 + 0.020, 0, z_ceil / 2.0), mat=M["rockwool"], parent=parent, bev=0.005)
        std.rbox("acoustic_perf_left", (0.002, shaft_d - 0.040, z_ceil - 0.050), (-shaft_w / 2.0 + 0.041, 0, z_ceil / 2.0), mat=M["acoustic_perf"], parent=parent)


# ---------------------------------------------------------------- Firestop Collar & Riser Clamp Builder
def build_penetration_assembly(name, loc_xy, r_pipe, z_slab_top, M, parent, has_firestop=True, has_clamp=True):
    """Galvanized floor sleeve, red intumescent firestop collar, and heavy galvanized riser clamp."""
    x, y = loc_xy
    z_mid = z_slab_top - 0.075

    # 1. Galvanized floor sleeve upstand (protrudes 50 mm above slab level for water ingress prevention)
    sleeve_r = r_pipe + 0.012
    sleeve_h = 0.220
    cyl_axis(f"{name}_sleeve", sleeve_r, sleeve_h, (x, y, z_mid), M["galv"], parent, axis="Z", verts=24, bev=0.001)

    # 2. Red Intumescent Firestop Collar (Hilti CFS-C P class around pipe at slab top & bottom)
    if has_firestop:
        for fz, f_lbl in ((z_slab_top + 0.035, "top"), (z_slab_top - 0.150 - 0.035, "bot")):
            collar_r = r_pipe + 0.022
            collar_h = 0.065
            # Bright red outer steel collar casing
            cyl_axis(f"{name}_firestop_collar_{f_lbl}", collar_r, collar_h, (x, y, fz), M["firestop_red"], parent, axis="Z", verts=24, bev=0.002)
            # Inner black intumescent graphite wrap
            cyl_axis(f"{name}_intumescent_wrap_{f_lbl}", r_pipe + 0.008, collar_h + 0.004, (x, y, fz), M["intumescent"], parent, axis="Z", verts=24)
            # Steel collar fastening latch and mounting lugs
            std.rbox(f"{name}_collar_latch_{f_lbl}", (0.012, collar_r * 2.2, 0.020), (x, y, fz), mat=M["steel"], parent=parent, bev=0.001)
            hex_nut(f"{name}_latch_bolt_{f_lbl}", 0.010, 0.006, (x + collar_r + 0.006, y, fz), M["steel"], parent, axis="X")

    # 3. Heavy Galvanized Riser Clamp (Two-piece split clamp bearing on floor/strut)
    if has_clamp:
        clamp_z = z_slab_top + 0.080
        clamp_span = r_pipe * 2.0 + 0.080
        # Two heavy curved clamp halves
        std.rbox(f"{name}_riser_clamp_ear_1", (clamp_span, 0.030, 0.012), (x, y - r_pipe - 0.010, clamp_z), mat=M["galv"], parent=parent, bev=0.002)
        std.rbox(f"{name}_riser_clamp_ear_2", (clamp_span, 0.030, 0.012), (x, y + r_pipe + 0.010, clamp_z), mat=M["galv"], parent=parent, bev=0.002)
        # Clamping bolts on extended ears
        for ear_x in (-clamp_span / 2.0 + 0.015, clamp_span / 2.0 - 0.015):
            hex_nut(f"{name}_clamp_bolt_{ear_x:.2f}", 0.014, 0.038, (x + ear_x, y, clamp_z), M["steel"], parent, axis="Y")


# ---------------------------------------------------------------- Variant 1: Commercial Chilled & Hot Water Riser
def build_commercial_riser(x_off, M):
    root = std.root("riser_shaft__commercial_chilled_hot", loc=(x_off, 0, 0))

    # Shaft structure
    build_shaft_structure(root, M, shaft_w=1.200, shaft_d=0.750, opening_w=0.920, opening_d=0.500, variant_type="smooth")

    z_bot = -0.100
    z_top = 2.650
    h_pipe = z_top - z_bot
    z_pipe_mid = (z_bot + z_top) / 2.0
    z_slab_mid = 1.400  # top of intermediate slab

    # Layout coordinates (X, Y) for vertical stacks
    # Chilled Water Supply & Return (blue jacket)
    chw_s_pos = (-0.300, 0.120)
    chw_r_pos = (-0.160, 0.120)
    r_chw = 0.050  # DN80 (3" pipe) + 25 mm nitrile insulation = OD 100 mm (radius 50 mm)

    # Hot Water Supply & Return (red jacket)
    hw_s_pos = (-0.020, 0.120)
    hw_r_pos = (0.100, 0.120)
    r_hw = 0.038   # DN50 (2" pipe) + 20 mm nitrile insulation = OD 76 mm (radius 38 mm)

    # UPVC Drainage Stack
    drain_pos = (0.240, 0.080)
    r_drain = 0.055  # Ø110 mm UPVC SWR stack (radius 55 mm)

    # Copper Electrical Busway Trunking
    busway_pos = (-0.220, -0.140)

    # 1. Chilled Water Pipes (2 Blue Insulated Pipes)
    for p_name, p_loc in (("chw_supply", chw_s_pos), ("chw_return", chw_r_pos)):
        # Vertical insulated pipe run
        cyl_axis(f"pipe_{p_name}", r_chw, h_pipe, (p_loc[0], p_loc[1], z_pipe_mid), M["jacket_blue"], root, axis="Z", verts=24)
        # ID bands (coloured identification tape every 1.2 m)
        for band_z in (0.400, 1.000, 1.800, 2.300):
            cyl_axis(f"band_{p_name}_{band_z}", r_chw + 0.001, 0.060, (p_loc[0], p_loc[1], band_z), M["jacket_blue"], root, axis="Z", verts=24)

        # Floor penetration assembly at intermediate slab
        build_penetration_assembly(p_name, p_loc, r_chw, z_slab_mid, M, root)

        # Branch takeoff at floor level (Z = 0.750 m) with brass ball valve
        # Branch pipe heading towards floor (-Y direction)
        cyl_axis(f"branch_{p_name}", 0.025, 0.180, (p_loc[0], p_loc[1] - 0.090, 0.750), M["jacket_blue"], root, axis="Y", verts=16)
        # Brass ball valve body
        cyl_axis(f"valve_body_{p_name}", 0.028, 0.070, (p_loc[0], p_loc[1] - 0.180, 0.750), M["brass"], root, axis="Y", verts=20, bev=0.002)
        # Valve blue lever handle
        std.rbox(f"valve_lever_{p_name}", (0.016, 0.120, 0.008), (p_loc[0], p_loc[1] - 0.180, 0.785), mat=M["lever_blue"], parent=root, bev=0.001)

    # 2. Hot Water Pipes (2 Red Insulated Pipes)
    for p_name, p_loc in (("hw_supply", hw_s_pos), ("hw_return", hw_r_pos)):
        cyl_axis(f"pipe_{p_name}", r_hw, h_pipe, (p_loc[0], p_loc[1], z_pipe_mid), M["jacket_red"], root, axis="Z", verts=24)
        for band_z in (0.400, 1.000, 1.800, 2.300):
            cyl_axis(f"band_{p_name}_{band_z}", r_hw + 0.001, 0.060, (p_loc[0], p_loc[1], band_z), M["jacket_red"], root, axis="Z", verts=24)

        build_penetration_assembly(p_name, p_loc, r_hw, z_slab_mid, M, root)

        # Branch takeoff at Z = 0.880 m with brass ball valve
        cyl_axis(f"branch_{p_name}", 0.020, 0.180, (p_loc[0], p_loc[1] - 0.090, 0.880), M["jacket_red"], root, axis="Y", verts=16)
        cyl_axis(f"valve_body_{p_name}", 0.024, 0.060, (p_loc[0], p_loc[1] - 0.180, 0.880), M["brass"], root, axis="Y", verts=20, bev=0.002)
        std.rbox(f"valve_lever_{p_name}", (0.014, 0.110, 0.008), (p_loc[0], p_loc[1] - 0.180, 0.910), mat=M["lever_red"], parent=root, bev=0.001)

    # 3. UPVC Drainage Stack (Ø110 mm)
    cyl_axis("pipe_drain", r_drain, h_pipe, (drain_pos[0], drain_pos[1], z_pipe_mid), M["upvc"], root, axis="Z", verts=28)
    build_penetration_assembly("drain_stack", drain_pos, r_drain, z_slab_mid, M, root)

    # Sanitary sweep branch tee junction at Z = 0.650 m
    cyl_axis("drain_tee_socket", r_drain + 0.006, 0.160, (drain_pos[0], drain_pos[1], 0.650), M["upvc"], root, axis="Z", verts=28, bev=0.002)
    # Horizontal branch pipe towards floor with 1:100 fall
    cyl_axis("drain_branch", r_drain * 0.75, 0.200, (drain_pos[0], drain_pos[1] - 0.100, 0.650), M["upvc"], root, axis="Y", verts=20)
    # Access cleanout / rodding door
    cyl_axis("drain_cleanout_boss", 0.040, 0.030, (drain_pos[0] + 0.050, drain_pos[1], 0.650), M["upvc"], root, axis="X", verts=20)
    hex_nut("drain_cleanout_plug", 0.045, 0.012, (drain_pos[0] + 0.065, drain_pos[1], 0.650), M["upvc"], root, axis="X")

    # 4. Copper Electrical Busway Trunking (800A sandwich busbar trunking: 140 x 180 mm)
    bus_w, bus_d = 0.140, 0.180
    std.rbox("busway_trunking", (bus_w, bus_d, h_pipe), (busway_pos[0], busway_pos[1], z_pipe_mid), mat=M["busway_alu"], parent=root, bev=0.004)
    # Bolted joint pack at intermediate floor slab penetration
    std.rbox("busway_joint_pack", (bus_w + 0.024, bus_d + 0.024, 0.220), (busway_pos[0], busway_pos[1], z_slab_mid - 0.040), mat=M["steel"], parent=root, bev=0.003)
    for jbx in (-bus_w / 2.0 - 0.008, bus_w / 2.0 + 0.008):
        for jby in (-bus_d / 2.0 + 0.030, 0.0, bus_d / 2.0 - 0.030):
            hex_nut(f"busway_joint_bolt_{jbx:.2f}_{jby:.2f}", 0.014, 0.008, (busway_pos[0] + jbx, busway_pos[1] + jby, z_slab_mid - 0.040), M["steel"], root, axis="Z")

    # Firestop collar barrier wrap around busway at slab
    std.rbox("busway_firestop_barrier", (bus_w + 0.040, bus_d + 0.040, 0.080), (busway_pos[0], busway_pos[1], z_slab_mid + 0.040), mat=M["firestop_red"], parent=root, bev=0.002)

    # 63A Plug-in Tap-off Box mounted on busway at Z = 0.850 m
    std.rbox("busway_tapoff_box", (0.160, 0.120, 0.240), (busway_pos[0] + 0.140, busway_pos[1], 0.850), mat=M["busway_alu"], parent=root, bev=0.004)
    # Rotary isolator handle on tap-off box
    cyl_axis("tapoff_handle_hub", 0.025, 0.015, (busway_pos[0] + 0.225, busway_pos[1], 0.850), M["black"], root, axis="X", verts=20)
    std.rbox("tapoff_handle_lever", (0.012, 0.080, 0.018), (busway_pos[0] + 0.235, busway_pos[1], 0.850), mat=M["lever_red"], parent=root, bev=0.001)

    # 5. Define MEP Ports for All Pipe Ends (matching local -Z to pipe departure direction!)
    # Top pipe departure ports (+Z direction, Vector(0, 0, 1))
    make_port("PORT_chw_supply_1", (chw_s_pos[0], chw_s_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_chw_return_1", (chw_r_pos[0], chw_r_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_hw_supply_1", (hw_s_pos[0], hw_s_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_hw_return_1", (hw_r_pos[0], hw_r_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_drain_1", (drain_pos[0], drain_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_power_1", (busway_pos[0], busway_pos[1], z_top), (0, 0, 1), root)

    # Bottom pipe departure ports (-Z direction, Vector(0, 0, -1))
    make_port("PORT_chw_supply_0", (chw_s_pos[0], chw_s_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_chw_return_0", (chw_r_pos[0], chw_r_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_hw_supply_0", (hw_s_pos[0], hw_s_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_hw_return_0", (hw_r_pos[0], hw_r_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_drain_0", (drain_pos[0], drain_pos[1], z_bot), (0, 0, -1), root)

    # Horizontal branch tap-off ports (-Y direction, Vector(0, -1, 0))
    make_port("PORT_chw_supply_branch_1", (chw_s_pos[0], chw_s_pos[1] - 0.220, 0.750), (0, -1, 0), root)
    make_port("PORT_hw_supply_branch_1", (hw_s_pos[0], hw_s_pos[1] - 0.220, 0.880), (0, -1, 0), root)
    make_port("PORT_drain_branch_1", (drain_pos[0], drain_pos[1] - 0.210, 0.650), (0, -1, -0.01), root)

    return root


# ---------------------------------------------------------------- Variant 2: Residential Compact Hydronic & Drainage Riser
def build_residential_riser(x_off, M):
    root = std.root("riser_shaft__residential_compact", loc=(x_off, 0, 0))

    # Shaft structure with acoustic rockwool insulation lining
    build_shaft_structure(root, M, shaft_w=1.100, shaft_d=0.700, opening_w=0.820, opening_d=0.460, variant_type="acoustic")

    z_bot = -0.100
    z_top = 2.650
    h_pipe = z_top - z_bot
    z_pipe_mid = (z_bot + z_top) / 2.0
    z_slab_mid = 1.400

    # Layout coordinates
    chw_pos = (-0.260, 0.100)
    hw_pos = (-0.120, 0.100)
    drain_pos = (0.160, 0.080)
    conduit_x = -0.220
    conduit_y = -0.140

    r_chw = 0.038  # DN40 (1.5" pipe) + 20 mm insulation = OD 76 mm
    r_hw = 0.032   # DN32 (1.25" pipe) + 15 mm insulation = OD 64 mm
    r_drain = 0.055

    # 1. Compact Hydronic Pipes (Blue CHW and Red HW)
    # Blue CHW
    cyl_axis("pipe_chw", r_chw, h_pipe, (chw_pos[0], chw_pos[1], z_pipe_mid), M["jacket_blue"], root, axis="Z", verts=24)
    build_penetration_assembly("res_chw", chw_pos, r_chw, z_slab_mid, M, root)
    # Red HW
    cyl_axis("pipe_hw", r_hw, h_pipe, (hw_pos[0], hw_pos[1], z_pipe_mid), M["jacket_red"], root, axis="Z", verts=24)
    build_penetration_assembly("res_hw", hw_pos, r_hw, z_slab_mid, M, root)

    # 2. Soil & Waste Stack (Ø110 mm UPVC) with P-trap connection
    cyl_axis("pipe_drain", r_drain, h_pipe, (drain_pos[0], drain_pos[1], z_pipe_mid), M["upvc"], root, axis="Z", verts=28)
    build_penetration_assembly("res_drain", drain_pos, r_drain, z_slab_mid, M, root)

    # 45° wye branch takeoff and sanitary P-trap assembly for bathroom
    cyl_axis("drain_wye_hub", r_drain + 0.005, 0.180, (drain_pos[0], drain_pos[1], 0.700), M["upvc"], root, axis="Z", verts=28, bev=0.002)
    # P-trap water seal loop
    std.torus("ptrap_water_seal", 0.050, 0.025, (drain_pos[0], drain_pos[1] - 0.120, 0.650), mat=M["upvc"], parent=root, major=24, minor=12)
    cyl_axis("ptrap_inlet", 0.025, 0.100, (drain_pos[0], drain_pos[1] - 0.170, 0.700), M["upvc"], root, axis="Z", verts=20)

    # 3. Electrical Conduit Bundle (4x Ø32 mm PVC conduits in strut clamps)
    for ci, cx in enumerate((-0.045, -0.015, 0.015, 0.045)):
        cyl_axis(f"elec_conduit_{ci}", 0.016, h_pipe, (conduit_x + cx, conduit_y, z_pipe_mid), M["upvc"], root, axis="Z", verts=16)

    # Strut channel & conduit saddles
    std.rbox("conduit_strut_channel", (0.160, 0.0413, 0.0413), (conduit_x, conduit_y, 0.800), mat=M["galv"], parent=root, bev=0.002)
    std.rbox("conduit_firestop_barrier", (0.180, 0.080, 0.065), (conduit_x, conduit_y, z_slab_mid + 0.035), mat=M["firestop_red"], parent=root, bev=0.002)

    # MEP Ports
    make_port("PORT_chw_supply_1", (chw_pos[0], chw_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_chw_supply_0", (chw_pos[0], chw_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_hw_supply_1", (hw_pos[0], hw_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_hw_supply_0", (hw_pos[0], hw_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_drain_1", (drain_pos[0], drain_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_drain_0", (drain_pos[0], drain_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_power_1", (conduit_x, conduit_y, z_top), (0, 0, 1), root)
    make_port("PORT_drain_branch_1", (drain_pos[0], drain_pos[1] - 0.170, 0.750), (0, 0, 1), root)

    return root


# ---------------------------------------------------------------- Variant 3: Industrial Heavy Flanged Riser
def build_industrial_riser(x_off, M):
    root = std.root("riser_shaft__industrial_heavy", loc=(x_off, 0, 0))

    # Shaft structure
    build_shaft_structure(root, M, shaft_w=1.300, shaft_d=0.800, opening_w=1.000, opening_d=0.550, variant_type="smooth")

    z_bot = -0.100
    z_top = 2.650
    h_pipe = z_top - z_bot
    z_pipe_mid = (z_bot + z_top) / 2.0
    z_slab_mid = 1.400

    # Layout coordinates
    chw_pos = (-0.320, 0.140)
    hw_pos = (-0.120, 0.140)
    soil_pos = (0.120, 0.120)
    vent_pos = (0.280, 0.120)
    ladder_pos = (-0.150, -0.160)

    r_chw = 0.065  # DN100 (4" pipe) + 30 mm insulation = OD 130 mm (radius 65 mm)
    r_hw = 0.052   # DN80 (3" pipe) + 25 mm insulation = OD 104 mm (radius 52 mm)
    r_soil = 0.080  # Ø160 mm heavy industrial soil stack
    r_vent = 0.038  # Ø75 mm secondary vent stack

    # 1. Large Bore Flanged Hydronic Pipes (Class 150 Flanges)
    for p_name, p_loc, pr_pipe, p_mat in (("chw_heavy", chw_pos, r_chw, M["jacket_blue"]), ("hw_heavy", hw_pos, r_hw, M["jacket_red"])):
        # Main pipe runs in two spools with flanged joint at Z = 0.800 m
        cyl_axis(f"pipe_{p_name}", pr_pipe, h_pipe, (p_loc[0], p_loc[1], z_pipe_mid), p_mat, root, axis="Z", verts=28)
        # Class 150 weld neck flanges at spool connection
        flange_r = pr_pipe + 0.035
        cyl_axis(f"flange_top_{p_name}", flange_r, 0.018, (p_loc[0], p_loc[1], 0.810), M["steel"], root, axis="Z", verts=24)
        cyl_axis(f"flange_bot_{p_name}", flange_r, 0.018, (p_loc[0], p_loc[1], 0.790), M["steel"], root, axis="Z", verts=24)
        # Flange bolt circle (8 bolts)
        for bi in range(8):
            ang = bi * (2 * math.pi / 8)
            bx = p_loc[0] + (flange_r - 0.012) * math.cos(ang)
            by = p_loc[1] + (flange_r - 0.012) * math.sin(ang)
            hex_nut(f"flange_bolt_{p_name}_{bi}", 0.014, 0.030, (bx, by, 0.800), M["steel"], root, axis="Z")

        # Heavy steel floor penetration sleeve with poured firestop seal
        build_penetration_assembly(p_name, p_loc, pr_pipe, z_slab_mid, M, root)

    # 2. Twin Drainage Stacks (Ø160 mm Soil + Ø75 mm Vent Stack with cross-relief pipe)
    # Soil stack (Ø160 mm)
    cyl_axis("pipe_soil_heavy", r_soil, h_pipe, (soil_pos[0], soil_pos[1], z_pipe_mid), M["upvc"], root, axis="Z", verts=28)
    build_penetration_assembly("soil_heavy", soil_pos, r_soil, z_slab_mid, M, root)
    # Vent stack (Ø75 mm)
    cyl_axis("pipe_vent_heavy", r_vent, h_pipe, (vent_pos[0], vent_pos[1], z_pipe_mid), M["upvc"], root, axis="Z", verts=20)
    build_penetration_assembly("vent_heavy", vent_pos, r_vent, z_slab_mid, M, root)

    # Cross-vent relief connection between soil and vent stack at Z = 1.000 m
    cross_w = vent_pos[0] - soil_pos[0]
    cross_x_mid = (soil_pos[0] + vent_pos[0]) / 2.0
    cyl_axis("cross_vent_pipe", 0.025, cross_w, (cross_x_mid, soil_pos[1], 1.000), M["upvc"], root, axis="X", verts=16)

    # 3. Galvanized Vertical Cable Ladder with Armored Multicore Power Cables
    ladder_w = 0.300
    # Vertical side rails
    for side_sign in (-1, 1):
        lx = ladder_pos[0] + side_sign * (ladder_w / 2.0)
        std.rbox(f"ladder_vert_rail_{side_sign}", (0.003, 0.050, h_pipe), (lx, ladder_pos[1], z_pipe_mid), mat=M["galv"], parent=root, bev=0.001)

    # Ladder rungs every 250 mm
    r_steps = int(h_pipe / 0.250)
    for ri in range(r_steps):
        rz = z_bot + ri * 0.250 + 0.125
        std.rbox(f"ladder_vert_rung_{ri}", (ladder_w, 0.025, 0.015), (ladder_pos[0], ladder_pos[1], rz), mat=M["galv"], parent=root, bev=0.001)

    # 3x Armored Multicore Power Cables (Ø36 mm) in trefoil cleats
    r_acable = 0.018
    cyl_axis("armored_cable_1", r_acable, h_pipe, (ladder_pos[0] - 0.040, ladder_pos[1] + 0.010, z_pipe_mid), M["black"], root, axis="Z", verts=20)
    cyl_axis("armored_cable_2", r_acable, h_pipe, (ladder_pos[0] + 0.040, ladder_pos[1] + 0.010, z_pipe_mid), M["black"], root, axis="Z", verts=20)
    cyl_axis("armored_cable_3", r_acable, h_pipe, (ladder_pos[0], ladder_pos[1] + 0.042, z_pipe_mid), M["black"], root, axis="Z", verts=20)

    # Heavy cast aluminum trefoil cleats clamping cables to rungs
    for ci in (0.400, 1.000, 1.800):
        std.rbox(f"vert_cleat_{ci}", (0.120, 0.040, 0.025), (ladder_pos[0], ladder_pos[1] + 0.025, ci), mat=M["steel"], parent=root, bev=0.002)

    # Heavy steel floor sleeve for cable ladder penetration
    std.rbox("ladder_floor_sleeve", (ladder_w + 0.060, 0.120, 0.200), (ladder_pos[0], ladder_pos[1] + 0.020, z_slab_mid - 0.050), mat=M["steel"], parent=root, bev=0.002)
    std.rbox("ladder_firestop_seal", (ladder_w + 0.050, 0.110, 0.050), (ladder_pos[0], ladder_pos[1] + 0.020, z_slab_mid + 0.040), mat=M["firestop_red"], parent=root, bev=0.001)

    # MEP Ports
    make_port("PORT_chw_supply_1", (chw_pos[0], chw_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_chw_supply_0", (chw_pos[0], chw_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_hw_supply_1", (hw_pos[0], hw_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_hw_supply_0", (hw_pos[0], hw_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_drain_1", (soil_pos[0], soil_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_drain_0", (soil_pos[0], soil_pos[1], z_bot), (0, 0, -1), root)
    make_port("PORT_drain_vent_1", (vent_pos[0], vent_pos[1], z_top), (0, 0, 1), root)
    make_port("PORT_power_1", (ladder_pos[0], ladder_pos[1], z_top), (0, 0, 1), root)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building riser_shaft (3 variants)...")
    r_comm = build_commercial_riser(0.0, M)
    r_res  = build_residential_riser(1.500, M)
    r_ind  = build_industrial_riser(3.000, M)
    roots = [r_comm, r_res, r_ind]

    # Verify strictly NO condenser water pipes exist anywhere in objects
    for o in bpy.context.scene.objects:
        nm = o.name.lower()
        if "condenser" in nm or "cws" in nm or "cwr" in nm:
            raise ValueError(f"STRICTLY NO condenser water allowed! Found: {o.name}")

    # Validate MEP ports compliance
    mep_ports = [o for o in bpy.context.scene.objects if o.name.startswith("PORT_")]
    print(f"Total MEP ports detected: {len(mep_ports)}")
    for p in mep_ports:
        # Check that empty has track quat to local -Z
        local_neg_z = p.matrix_world.to_3x3() @ Vector((0, 0, -1))
        print(f"  Port {p.name}: world loc {p.location}, local -Z = ({local_neg_z.x:.3f}, {local_neg_z.y:.3f}, {local_neg_z.z:.3f})")

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total riser_shaft tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("riser_shaft", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.85)
    elapsed = time.time() - t0
    print(f"FINISHED riser_shaft: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
