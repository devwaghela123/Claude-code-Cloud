r"""AVITOR Standard Kit: overhead_tank (Tier 3 Asset #27).
Rooftop roto-moulded plastic water storage tank.

Conventions (README.md):
- Origin: (0, 0, 0) at ground/roof level beneath plinth centre.
- Front faces -Y (float valve, gate valve, level indicator, and inspection lid visible).
- Root empties:
  - STD_overhead_tank__tank_500L_black
  - STD_overhead_tank__tank_1000L_white
  - STD_overhead_tank__tank_2000L_black

CRITICAL CONSTRAINTS:
- STRICTLY UNBRANDED (no maker names, brands, or logos).
- Real features required:
  1. Brass float valve (ballcock assembly on inlet with threaded brass bulkhead & float ball)
  2. Overflow pipe (UPVC overflow pipe with downturn elbow & insect mesh bellmouth)
  3. Gate valve (heavy brass isolation gate valve with cast red handwheel on service outlet)
  4. Drain connection (bottom washout drain cock / ball valve for sediment flushing)
  5. Threaded inspection lid (moulded screw lid with grip ribs & breather cowl)
  6. Lifting lugs (moulded top integral hoisting lugs with through-holes)
  7. Hoop reinforcement ribs (stepped circumferential corrugated ribs along tank body)
- Define PORT_<kind>_<n> empties with local -Z along pipe departure direction.

Variants:
1. tank_500L_black: 500 L vertical cylindrical UV-stabilized black multi-layer polyethylene tank
   (Ø820 x 1050 mm) on 120 mm brick/concrete plinth with brass float valve, 1" outlet gate valve,
   1" overflow elbow, and 3/4" washout drain.
2. tank_1000L_white: 1000 L vertical cylindrical food-grade white/cream polyethylene tank
   (Ø1050 x 1320 mm) with transparent level indicator sight glass tube with red float ball,
   brass float valve, 1.25" outlet gate valve, overflow, and bottom drain.
3. tank_2000L_black: 2000 L large commercial/apartment tank (Ø1350 x 1650 mm) with twin outlet
   ports (dual 1.5" gate valves), 1.5" overflow with bellmouth, reinforced base ring, and drain.

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/overhead_tank/build.py"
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
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=32, bev=0.001, seg=2, cap=True):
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
    m_brass = std.M("brass")
    m_steel = std.M("steel_brushed")
    m_copper = std.M("copper")
    m_upvc_white = std.M("upvc_white")
    m_rubber = std.M("rubber")

    # High-quality roto-moulded polyethylene materials (STRICTLY UNBRANDED)
    m_pe_black = std._principled("tank_pe_black", S("#191A1C"), rough=0.44, noise=0.06, bump=0.04)
    m_pe_white = std._principled("tank_pe_white", S("#EBEBE5"), rough=0.38, noise=0.05, bump=0.03)
    m_valve_red = std._principled("tank_handwheel_red", S("#C02020"), rough=0.35, noise=0.02)
    m_sight_glass = std._principled("tank_sight_glass", (1, 1, 1), rough=0.04, trans=0.92, ior=1.50)
    m_float_red = std._principled("tank_float_red", S("#E11D48"), rough=0.25)
    m_plinth_conc = std._principled("tank_plinth_conc", S("#85878A"), rough=0.88, noise=0.18, bump=0.08)
    m_plinth_brick = std._principled("tank_plinth_brick", S("#964B35"), rough=0.85, noise=0.20, bump=0.10)

    return dict(
        pe_black=m_pe_black,
        pe_white=m_pe_white,
        brass=m_brass,
        steel=m_steel,
        copper=m_copper,
        upvc=m_upvc_white,
        rubber=m_rubber,
        valve_red=m_valve_red,
        sight_glass=m_sight_glass,
        float_red=m_float_red,
        plinth_conc=m_plinth_conc,
        plinth_brick=m_plinth_brick,
    )


# ---------------------------------------------------------------- Tank Component Builders
def build_plinth(name, dia, plinth_h, mat, parent):
    """Raised masonry/concrete plinth supporting the tank."""
    plinth_dia = dia + 0.120
    # Octagonal/cylindrical plinth base
    cyl_axis(f"{name}_plinth_base", plinth_dia / 2.0, plinth_h, (0, 0, plinth_h / 2.0), mat, parent, axis="Z", verts=32, bev=0.015)
    # Cement screed top chamfer
    cyl_axis(f"{name}_plinth_screed", (plinth_dia - 0.020) / 2.0, 0.015, (0, 0, plinth_h - 0.0075), mat, parent, axis="Z", verts=32, bev=0.004)


def build_tank_body(name, dia, height, z_base, num_ribs, pe_mat, parent):
    """Roto-moulded cylindrical barrel with dome top and circumferential hoop reinforcement ribs."""
    r_tank = dia / 2.0
    h_cylinder = height * 0.82
    h_dome = height * 0.18
    z_cyl_mid = z_base + h_cylinder / 2.0

    # 1. Main cylindrical body barrel
    cyl_axis(f"{name}_barrel", r_tank, h_cylinder, (0, 0, z_cyl_mid), pe_mat, parent, axis="Z", verts=48, bev=0.015)

    # 2. Circumferential Hoop Reinforcement Ribs (corrugated stiffening rings)
    # Evenly spaced along the barrel height
    rib_spacing = h_cylinder / (num_ribs + 1)
    for ri in range(1, num_ribs + 1):
        z_rib = z_base + ri * rib_spacing
        # Protruding rounded rib ring: major radius = r_tank + 0.008, minor radius = 0.012
        std.torus(f"{name}_hoop_rib_{ri}", r_tank + 0.006, 0.012, (0, 0, z_rib), mat=pe_mat, parent=parent, major=48, minor=12)

    # 3. Top Domed Shoulder
    z_dome_base = z_base + h_cylinder
    # Stepped shoulder rings forming smooth dome transition
    for di, (dr_ratio, dz_rel) in enumerate(((0.95, 0.04), (0.85, 0.09), (0.70, 0.14))):
        cyl_axis(f"{name}_dome_step_{di}", r_tank * dr_ratio, 0.035, (0, 0, z_dome_base + dz_rel), pe_mat, parent, axis="Z", verts=48, bev=0.012)

    # Flat top landing disc for lid & fittings
    z_top_deck = z_dome_base + h_dome
    deck_r = r_tank * 0.55
    cyl_axis(f"{name}_top_deck", deck_r, 0.025, (0, 0, z_top_deck - 0.012), pe_mat, parent, axis="Z", verts=48, bev=0.006)

    # 4. Integral Top Lifting Lugs (hoisting ears with through-holes)
    num_lugs = 4 if dia > 1.200 else 2
    lug_r_pos = r_tank * 0.78
    for li in range(num_lugs):
        ang = li * (2 * math.pi / num_lugs) + math.pi / 4.0
        lx = lug_r_pos * math.cos(ang)
        ly = lug_r_pos * math.sin(ang)
        # Moulded solid ear
        std.rbox(f"{name}_lifting_lug_{li}", (0.028, 0.065, 0.055), (lx, ly, z_dome_base + 0.080), mat=pe_mat, parent=parent, bev=0.006)
        # Through-hole for crane shackle / rope
        cyl_axis(f"{name}_lug_hole_{li}", 0.012, 0.032, (lx, ly, z_dome_base + 0.088), None, parent, axis="X", verts=16)

    return z_top_deck, z_dome_base


def build_inspection_lid(name, lid_dia, z_top, pe_mat, parent):
    """Threaded screw-top inspection lid with radial grip ribs and central breather vent cowl."""
    r_lid = lid_dia / 2.0
    # Raised threaded neck
    cyl_axis(f"{name}_neck", r_lid * 0.94, 0.045, (0, 0, z_top + 0.020), pe_mat, parent, axis="Z", verts=40, bev=0.002)

    # Main screw-on lid cap
    cyl_axis(f"{name}_lid_cap", r_lid, 0.030, (0, 0, z_top + 0.045), pe_mat, parent, axis="Z", verts=40, bev=0.004)

    # Radial grip ribs on lid perimeter (for hand tightening)
    for gi in range(8):
        gang = gi * (math.pi / 4.0)
        gx = (r_lid - 0.015) * math.cos(gang)
        gy = (r_lid - 0.015) * math.sin(gang)
        std.rbox(f"{name}_lid_grip_{gi}", (0.014, 0.030, 0.012), (gx, gy, z_top + 0.062), mat=pe_mat, parent=parent, rot=(0, 0, gang), bev=0.002)

    # Central raised breather cowl / air vent
    cyl_axis(f"{name}_vent_neck", 0.032, 0.030, (0, 0, z_top + 0.070), pe_mat, parent, axis="Z", verts=24, bev=0.002)
    # Mushroom vent hood
    cyl_axis(f"{name}_vent_hood", 0.055, 0.015, (0, 0, z_top + 0.088), pe_mat, parent, axis="Z", verts=24, bev=0.003)


def build_float_valve(name, loc_xyz, dir_vec, pipe_size_in, M, parent):
    """Brass float valve (ballcock): bulkhead connection, pivot arm, and hollow float ball."""
    x, y, z = loc_xyz
    dx, dy, _ = dir_vec
    r_pipe = pipe_size_in * 0.0254 / 2.0

    # 1. Brass Bulkhead Tank Fitting with Hex Locknut & Rubber Washer
    cyl_axis(f"{name}_bulkhead_body", r_pipe * 1.5, 0.060, (x, y, z), M["brass"], parent, axis="Y", verts=24, bev=0.002)
    hex_nut(f"{name}_bulkhead_nut", r_pipe * 3.2, 0.014, (x, y + 0.020 * dy, z), M["brass"], parent, axis="Y")
    cyl_axis(f"{name}_bulkhead_washer", r_pipe * 1.7, 0.005, (x, y + 0.010 * dy, z), M["rubber"], parent, axis="Y", verts=24)

    # External inlet connection stub extending outward (-Y)
    cyl_axis(f"{name}_inlet_stub", r_pipe, 0.080, (x, y - 0.040 * dy, z), M["brass"], parent, axis="Y", verts=20, bev=0.001)

    # 2. Internal Float Mechanism (inside the tank)
    # Brass valve body & pivot joint
    cyl_axis(f"{name}_valve_pivot_body", 0.022, 0.045, (x, y + 0.045 * dy, z), M["brass"], parent, axis="X", verts=16, bev=0.002)
    # Brass float lever arm (extending downward at 35° angle)
    arm_len = 0.180
    rot_arm = (math.radians(35), 0, 0)
    cyl_axis(f"{name}_float_arm", 0.004, arm_len, (x, y + 0.120 * dy, z - 0.050), M["brass"], parent, rot=rot_arm, verts=12)

    # Hollow Copper / Plastic Float Ball (Ø120 mm)
    cyl_axis(f"{name}_float_ball", 0.060, 0.110, (x, y + 0.200 * dy, z - 0.100), M["copper"], parent, axis="Z", verts=28, bev=0.020)

    # Port empty on external pipe end
    port_loc = (x, y - 0.080 * dy, z)
    return make_port("PORT_water_cold_in_1", port_loc, dir_vec, parent)


def build_gate_valve(name, loc_xyz, dir_vec, pipe_size_in, M, parent, port_name="PORT_water_cold_out_1"):
    """Heavy commercial brass gate valve with red cast handwheel on service outlet."""
    x, y, z = loc_xyz
    dx, dy, _ = dir_vec
    r_pipe = pipe_size_in * 0.0254 / 2.0

    # 1. Brass Tank Bulkhead Outlet Fitting
    cyl_axis(f"{name}_bulkhead", r_pipe * 1.5, 0.060, (x, y, z), M["brass"], parent, axis="Y", verts=24, bev=0.002)
    hex_nut(f"{name}_bulkhead_nut", r_pipe * 3.2, 0.014, (x, y - 0.015 * dy, z), M["brass"], parent, axis="Y")

    # 2. Brass Gate Valve Body (flanged hexagonal ends)
    v_cen = (x, y - 0.090 * dy, z)
    cyl_axis(f"{name}_valve_body", r_pipe * 1.6, 0.075, v_cen, M["brass"], parent, axis="Y", verts=24, bev=0.003)
    for sgn in (-1, 1):
        hex_nut(f"{name}_hex_end_{sgn}", r_pipe * 3.4, 0.012, (v_cen[0], v_cen[1] + sgn * 0.035, v_cen[2]), M["brass"], parent, axis="Y")

    # Upright valve bonnet & stem
    cyl_axis(f"{name}_bonnet", 0.018, 0.045, (v_cen[0], v_cen[1], v_cen[2] + 0.035), M["brass"], parent, axis="Z", verts=20, bev=0.002)
    cyl_axis(f"{name}_stem", 0.007, 0.050, (v_cen[0], v_cen[1], v_cen[2] + 0.065), M["steel"], parent, axis="Z", verts=12)

    # Cast Iron Red Handwheel (Ø90 mm)
    wheel_z = v_cen[2] + 0.090
    std.torus(f"{name}_handwheel_rim", 0.045, 0.006, (v_cen[0], v_cen[1], wheel_z), mat=M["valve_red"], parent=parent, major=28, minor=10)
    # 4 radial handwheel spokes
    for si in range(4):
        sang = si * (math.pi / 2.0)
        cyl_axis(f"{name}_spoke_{si}", 0.004, 0.080, (v_cen[0], v_cen[1], wheel_z), M["valve_red"], parent, axis="X", rot=(0, 0, sang), verts=10)
    # Central brass retaining nut
    hex_nut(f"{name}_wheel_nut", 0.014, 0.008, (v_cen[0], v_cen[1], wheel_z + 0.006), M["brass"], parent, axis="Z")

    # Outlet Pipe Nipple extending beyond gate valve
    p_end = (v_cen[0], v_cen[1] - 0.080 * dy, v_cen[2])
    cyl_axis(f"{name}_outlet_stub", r_pipe, 0.080, (v_cen[0], v_cen[1] - 0.040 * dy, v_cen[2]), M["brass"], parent, axis="Y", verts=20, bev=0.001)

    return make_port(port_name, p_end, dir_vec, parent)


def build_overflow_pipe(name, loc_xyz, pipe_dia, M, parent, port_name="PORT_overflow_1"):
    """UPVC overflow pipe with downturn 90° elbow and insect screen bellmouth."""
    x, y, z = loc_xyz
    r_pipe = pipe_dia / 2.0

    # Bulkhead adapter
    cyl_axis(f"{name}_overflow_adapt", r_pipe * 1.4, 0.040, (x, y, z), M["upvc"], parent, axis="Y", verts=24, bev=0.002)
    # Horizontal stub extending out 100 mm (-Y)
    cyl_axis(f"{name}_horiz_stub", r_pipe, 0.100, (x, y - 0.050, z), M["upvc"], parent, axis="Y", verts=20)

    # 90° Downturn Elbow
    std.torus(f"{name}_elbow", 0.035, r_pipe, (x, y - 0.100 + 0.035, z - 0.035), mat=M["upvc"], parent=parent, rot=(0, math.pi / 2, 0), major=20, minor=12)

    # Vertical discharge pipe drop (length 200 mm)
    z_drop_end = z - 0.220
    cyl_axis(f"{name}_vert_drop", r_pipe, 0.180, (x, y - 0.135, z - 0.125), M["upvc"], parent, axis="Z", verts=20)

    # Bellmouth outlet flare with stainless wire insect screen mesh
    cyl_axis(f"{name}_bellmouth", r_pipe * 1.35, 0.020, (x, y - 0.135, z_drop_end + 0.010), M["upvc"], parent, axis="Z", verts=24, bev=0.002)
    cyl_axis(f"{name}_insect_mesh", r_pipe * 1.25, 0.002, (x, y - 0.135, z_drop_end), M["steel"], parent, axis="Z", verts=24)

    return make_port(port_name, (x, y - 0.135, z_drop_end), (0, 0, -1), parent)


def build_drain_washout(name, loc_xyz, M, parent):
    """Bottom sediment drain connection with brass washout ball valve."""
    x, y, z = loc_xyz
    # Threaded bottom bulkhead fitting
    cyl_axis(f"{name}_drain_flange", 0.028, 0.025, (x, y, z), M["brass"], parent, axis="Z", verts=24, bev=0.002)
    # Short drop nipple
    cyl_axis(f"{name}_drain_nipple", 0.016, 0.040, (x, y, z - 0.030), M["brass"], parent, axis="Z", verts=20)
    # Brass washout valve body
    cyl_axis(f"{name}_drain_valve", 0.024, 0.045, (x, y, z - 0.060), M["brass"], parent, axis="Z", verts=20, bev=0.002)
    # Quarter-turn tee handle
    std.rbox(f"{name}_drain_handle", (0.010, 0.055, 0.012), (x, y, z - 0.060), mat=M["valve_red"], parent=parent, bev=0.001)

    return make_port("PORT_drain_1", (x, y, z - 0.085), (0, 0, -1), parent)


def build_level_indicator(name, loc_xyz, h_gauge, M, parent):
    """Transparent sight glass tube with red indicator float ball and brass isolation cocks."""
    x, y, z_mid = loc_xyz
    z_bot = z_mid - h_gauge / 2.0
    z_top = z_mid + h_gauge / 2.0

    # Top & bottom brass gauge cocks into tank wall
    for gz, g_lbl in ((z_top, "top"), (z_bot, "bot")):
        cyl_axis(f"{name}_gauge_boss_{g_lbl}", 0.018, 0.050, (x, y, gz), M["brass"], parent, axis="Y", verts=20, bev=0.002)
        cyl_axis(f"{name}_gauge_stem_{g_lbl}", 0.010, 0.030, (x, y - 0.030, gz), M["brass"], parent, axis="Z", verts=16)
        # Miniature brass valve lever
        std.rbox(f"{name}_gauge_lever_{g_lbl}", (0.006, 0.024, 0.008), (x, y - 0.030, gz + (0.016 if g_lbl == "top" else -0.016)), mat=M["brass"], parent=parent, bev=0.001)

    # Clear Glass Sight Tube (Ø20 mm outer, Ø14 mm inner)
    y_tube = y - 0.030
    cyl_axis(f"{name}_glass_tube", 0.010, h_gauge - 0.020, (x, y_tube, z_mid), M["sight_glass"], parent, axis="Z", verts=24)

    # Red Float Bobber inside tube (floating at ~75% water capacity level)
    z_float = z_bot + h_gauge * 0.72
    cyl_axis(f"{name}_float_bobber", 0.007, 0.020, (x, y_tube, z_float), M["float_red"], parent, axis="Z", verts=16, bev=0.002)


# ---------------------------------------------------------------- Variant 1: 500 L Black Tank
def build_tank_500L_black(x_off, M):
    root = std.root("overhead_tank__tank_500L_black", loc=(x_off, 0, 0))

    dia = 0.820
    height = 1.050
    plinth_h = 0.120
    r_tank = dia / 2.0

    # 1. Brick / Concrete Plinth
    build_plinth("tank_500", dia, plinth_h, M["plinth_conc"], root)

    # 2. 500 L Tank Body with 4 Hoop Ribs
    z_top_deck, z_dome = build_tank_body("tank_500", dia, height, plinth_h, num_ribs=4, pe_mat=M["pe_black"], parent=root)

    # 3. Threaded Inspection Lid (Ø380 mm)
    build_inspection_lid("tank_500", 0.380, z_top_deck, M["pe_black"], root)

    # 4. Brass Float Valve Inlet (3/4" BSP at Z = plinth + 0.940 m)
    build_float_valve("tank_500", (0, -r_tank, plinth_h + 0.940), (0, -1, 0), 0.75, M, root)

    # 5. Service Outlet with Brass Gate Valve (1" BSP at Z = plinth + 0.100 m)
    build_gate_valve("tank_500", (0, -r_tank, plinth_h + 0.100), (0, -1, 0), 1.0, M, root)

    # 6. Overflow Pipe (1" UPVC with elbow at Z = plinth + 0.880 m, on side X = -r_tank)
    build_overflow_pipe("tank_500", (-r_tank, 0, plinth_h + 0.880), 0.032, M, root)

    # 7. Washout Drain Cock (3/4" BSP at bottom)
    build_drain_washout("tank_500", (r_tank * 0.70, 0, plinth_h), M, root)

    return root


# ---------------------------------------------------------------- Variant 2: 1000 L Food-Grade White Tank with Sight Tube
def build_tank_1000L_white(x_off, M):
    root = std.root("overhead_tank__tank_1000L_white", loc=(x_off, 0, 0))

    dia = 1.050
    height = 1.320
    plinth_h = 0.120
    r_tank = dia / 2.0

    # 1. Raised Concrete Plinth
    build_plinth("tank_1000", dia, plinth_h, M["plinth_conc"], root)

    # 2. 1000 L White Tank Body with 5 Hoop Ribs
    z_top_deck, z_dome = build_tank_body("tank_1000", dia, height, plinth_h, num_ribs=5, pe_mat=M["pe_white"], parent=root)

    # 3. Threaded Inspection Lid (Ø450 mm)
    build_inspection_lid("tank_1000", 0.450, z_top_deck, M["pe_white"], root)

    # 4. Brass Float Valve Inlet (1" BSP at Z = plinth + 1.180 m)
    build_float_valve("tank_1000", (0, -r_tank, plinth_h + 1.180), (0, -1, 0), 1.0, M, root)

    # 5. Service Outlet with Brass Gate Valve (1.25" BSP at Z = plinth + 0.110 m)
    build_gate_valve("tank_1000", (0, -r_tank, plinth_h + 0.110), (0, -1, 0), 1.25, M, root)

    # 6. Overflow Pipe (1.25" UPVC at Z = plinth + 1.120 m on left side)
    build_overflow_pipe("tank_1000", (-r_tank, 0, plinth_h + 1.120), 0.040, M, root)

    # 7. Bottom Washout Drain Connection (1" BSP)
    build_drain_washout("tank_1000", (r_tank * 0.75, 0, plinth_h), M, root)

    # 8. Transparent Level Indicator Tube with Red Float Ball (on front-right quadrant)
    gauge_ang = math.radians(-35)
    gx = r_tank * math.sin(gauge_ang)
    gy = -r_tank * math.cos(gauge_ang)
    h_gauge = height * 0.72
    z_gauge_mid = plinth_h + height * 0.48
    build_level_indicator("tank_1000", (gx, gy, z_gauge_mid), h_gauge, M, root)

    return root


# ---------------------------------------------------------------- Variant 3: 2000 L Commercial Black Tank with Twin Outlets
def build_tank_2000L_black(x_off, M):
    root = std.root("overhead_tank__tank_2000L_black", loc=(x_off, 0, 0))

    dia = 1.350
    height = 1.650
    plinth_h = 0.150
    r_tank = dia / 2.0

    # 1. Heavy Reinforced Concrete Plinth
    build_plinth("tank_2000", dia, plinth_h, M["plinth_conc"], root)

    # 2. 2000 L Black Tank Body with 6 Deep Hoop Ribs & Reinforced Base Ring
    # Stepped reinforcement base skirt ring
    cyl_axis("tank_2000_base_skirt", r_tank + 0.020, 0.080, (0, 0, plinth_h + 0.040), M["pe_black"], root, axis="Z", verts=48, bev=0.008)

    z_top_deck, z_dome = build_tank_body("tank_2000", dia, height, plinth_h, num_ribs=6, pe_mat=M["pe_black"], parent=root)

    # 3. Threaded Heavy Inspection Lid (Ø500 mm) with Baffled Air Vent
    build_inspection_lid("tank_2000", 0.500, z_top_deck, M["pe_black"], root)

    # 4. Brass Float Valve Inlet (1.25" BSP at Z = plinth + 1.480 m)
    build_float_valve("tank_2000", (0, -r_tank, plinth_h + 1.480), (0, -1, 0), 1.25, M, root)

    # 5. Twin Service Outlets with Brass Gate Valves (Dual 1.5" BSP for twin riser service)
    # Outlet 1 (Left branch at -Y, X = -0.250 m)
    build_gate_valve("tank_2000_out1", (-0.250, -r_tank * 0.94, plinth_h + 0.130), (0, -1, 0), 1.5, M, root, port_name="PORT_water_cold_out_1")
    # Outlet 2 (Right branch at -Y, X = +0.250 m)
    build_gate_valve("tank_2000_out2", (0.250, -r_tank * 0.94, plinth_h + 0.130), (0, -1, 0), 1.5, M, root, port_name="PORT_water_cold_out_2")

    # 6. Large Bore Overflow Pipe with Flared Bellmouth (1.5" UPVC at Z = plinth + 1.420 m on left side)
    build_overflow_pipe("tank_2000", (-r_tank, 0, plinth_h + 1.420), 0.050, M, root)

    # 7. Washout Sediment Drain Connection (1" BSP)
    build_drain_washout("tank_2000", (r_tank * 0.80, 0, plinth_h), M, root)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building overhead_tank (3 variants)...")
    r_500  = build_tank_500L_black(0.0, M)
    r_1000 = build_tank_1000L_white(1.400, M)
    r_2000 = build_tank_2000L_black(3.000, M)
    roots = [r_500, r_1000, r_2000]

    # Verify STRICTLY UNBRANDED: no brand / maker text or decals anywhere
    for o in bpy.context.scene.objects:
        nm = o.name.lower()
        for banned in ("sintex", "vectus", "ashirvad", "supreme", "plasto", "penguin", "logo", "brand"):
            if banned in nm:
                raise ValueError(f"CRITICAL CONSTRAINT VIOLATION: Brand found in {o.name}!")

    # Validate MEP ports compliance
    mep_ports = [o for o in bpy.context.scene.objects if o.name.startswith("PORT_")]
    print(f"Total MEP ports detected: {len(mep_ports)}")
    for p in mep_ports:
        local_neg_z = p.matrix_world.to_3x3() @ Vector((0, 0, -1))
        print(f"  Port {p.name}: world loc {p.location}, local -Z = ({local_neg_z.x:.3f}, {local_neg_z.y:.3f}, {local_neg_z.z:.3f})")

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total overhead_tank tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("overhead_tank", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.88)
    elapsed = time.time() - t0
    print(f"FINISHED overhead_tank: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
