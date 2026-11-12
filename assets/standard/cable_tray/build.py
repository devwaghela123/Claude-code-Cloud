r"""AVITOR Standard Kit: cable_tray (Tier 3 Asset #24).
Containment: Perforated tray, heavy industrial cable ladder, and wire mesh basket.

Conventions (README.md):
- Origin: (0, 0, 0) at base centre of tray run. Run extends along Y (-0.800 to +0.800 m).
- Front face faces -Y (open cross-section, cables, and structural profile visible).
- Suspension drop rods extend up (+Z) to ceiling slab anchors at Z = +0.450 m.
- Root empties:
  - STD_cable_tray__perforated_tray
  - STD_cable_tray__cable_ladder
  - STD_cable_tray__wire_basket

Variants:
1. perforated_tray: Perforated galvanized sheet steel cable tray (300 x 50 mm, 1.5 mm gauge)
   with safety returned flanges, staggered ventilation slots, external fishplate couplers
   with M6 carriage bolts, Unistrut P1000 trapeze hangers on M10 drop rods, and 4-core power cable.
2. cable_ladder: Heavy industrial cable ladder (450 x 100 mm) with C-channel side rails,
   slotted tubular rungs at 250 mm pitch, 8-hole splice connector plates with M10 coach bolts,
   heavy hold-down brackets on Unistrut trapeze, and 3x 300 mm² armored power cables in trefoil cleats.
3. wire_basket: Stainless steel AISI 304 wire mesh basket tray (200 x 55 mm) with 50 x 100 mm grid,
   Ø4.5 mm wire with T-weld top safety edges, quick-snap splice couplers, central rod suspension
   hangers, and dual blue Cat6A UTP data cable bundles with Velcro wraps.

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/cable_tray/build.py"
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


def threaded_rod(name, r, length, loc, mat, parent, axis="Z"):
    """Threaded suspension rod with micro-grooves / clean finish."""
    return cyl_axis(name, r, length, loc, mat, parent, axis=axis, verts=16, bev=0.001)


# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    m_galv = std.M("galvanized")
    m_steel = std.M("steel_brushed")
    m_stainless = std.M("stainless")
    m_black_plastic = std.M("black_plastic")

    # Custom realistic materials
    m_cable_xlpe = std._principled("tray_cable_xlpe", S("#1A1B1D"), rough=0.45, noise=0.04)
    m_cable_blue = std._principled("tray_cat6_blue", S("#1D4ED8"), rough=0.35, noise=0.03)
    m_cable_purple = std._principled("tray_cat6_purple", S("#6D28D9"), rough=0.35, noise=0.03)
    m_earth_stripe = std._principled("tray_earth_yellow", S("#D97706"), rough=0.40)
    m_cleat_alu = std._principled("tray_cleat_alu", S("#9CA3AF"), rough=0.38, metal=0.75, noise=0.06)
    m_velcro = std._principled("tray_velcro_strap", S("#27272A"), rough=0.85, bump=0.15)
    m_concrete_ceiling = std._principled("tray_concrete_slab", S("#71717A"), rough=0.88, noise=0.15, bump=0.08)

    return dict(
        galv=m_galv,
        steel=m_steel,
        stainless=m_stainless,
        black=m_black_plastic,
        cable_xlpe=m_cable_xlpe,
        cable_blue=m_cable_blue,
        cable_purple=m_cable_purple,
        earth=m_earth_stripe,
        cleat_alu=m_cleat_alu,
        velcro=m_velcro,
        concrete=m_concrete_ceiling,
        red=std.M("label_red"),
        blue=std.M("label_blue"),
    )


# ---------------------------------------------------------------- Variant 1: Perforated Sheet Steel Tray
def build_perforated_tray(x_off, M):
    root = std.root("cable_tray__perforated_tray", loc=(x_off, 0, 0))

    width = 0.300
    height = 0.050
    gauge = 0.0015
    length = 1.600
    hw = width / 2.0

    # 1. Sheet Tray Sections (Two 800 mm sections joined at Y = 0)
    for si, (y_start, y_end) in enumerate(((-length / 2, 0.0), (0.0, length / 2))):
        sec_l = y_end - y_start
        y_c = (y_start + y_end) / 2.0

        # Bottom floor plate
        std.rbox(f"tray_floor_{si}", (width, sec_l - 0.002, gauge), (0, y_c, gauge / 2.0), mat=M["galv"], parent=root, bev=0.0005)

        # Side walls with returned top flanges (rolled edge for safety)
        for side_sign in (-1, 1):
            x_wall = side_sign * (hw - gauge / 2.0)
            # Vertical side wall
            std.rbox(f"tray_wall_{si}_{side_sign}", (gauge, sec_l - 0.002, height), (x_wall, y_c, height / 2.0), mat=M["galv"], parent=root, bev=0.0005)
            # Outward/inward return safety lip (rolled top rim: Ø3.5 mm)
            cyl_axis(f"tray_lip_{si}_{side_sign}", 0.0025, sec_l - 0.002, (side_sign * (hw - 0.0025), y_c, height), M["galv"], root, axis="Y", verts=12)

        # Stamped ventilation slots in floor (perforations)
        # Staggered 3-wide slot pattern every 50 mm along length
        y_steps = int(sec_l / 0.050)
        for yi in range(1, y_steps):
            ys = y_start + yi * 0.050
            # Alternating 2 or 3 slots across width
            if yi % 2 == 0:
                xs_list = (-0.080, 0.0, 0.080)
            else:
                xs_list = (-0.040, 0.040)
            for xi, xs in enumerate(xs_list):
                # Slot indentation / embossed depression
                std.rbox(f"slot_{si}_{yi}_{xi}", (0.016, 0.030, 0.0006), (xs, ys, gauge + 0.0003), mat=M["steel"], parent=root, bev=0.0002)

    # 2. Fishplate Couplers (Splice Connectors at Y = 0.0)
    # External side fishplates (length 180 mm, height 40 mm, gauge 2 mm)
    for side_sign in (-1, 1):
        x_fp = side_sign * (hw + 0.0015)
        std.rbox(f"fishplate_side_{side_sign}", (0.002, 0.180, 0.040), (x_fp, 0.0, height / 2.0), mat=M["galv"], parent=root, bev=0.001)
        # M6 coach bolts (4 bolts per fishplate)
        for bx in (-0.060, -0.020, 0.020, 0.060):
            # Bolt domed head on inside, hex nut on outside
            cyl_axis(f"bolt_head_{side_sign}_{bx}", 0.006, 0.003, (side_sign * (hw - 0.002), bx, height / 2.0), M["steel"], root, axis="X", verts=16, bev=0.001)
            hex_nut(f"bolt_nut_{side_sign}_{bx}", 0.010, 0.005, (side_sign * (hw + 0.005), bx, height / 2.0), M["steel"], root, axis="X")

    # Bottom splice reinforcement plate across the joint
    std.rbox("fishplate_floor", (width - 0.020, 0.160, 0.002), (0, 0.0, -0.0015), mat=M["galv"], parent=root, bev=0.001)
    for fx in (-0.090, 0.0, 0.090):
        for fy in (-0.050, 0.050):
            hex_nut(f"floor_nut_{fx}_{fy}", 0.010, 0.004, (fx, fy, -0.005), M["steel"], root, axis="Z")

    # 3. Trapeze Hanger Supports at Y = -0.400 m and Y = +0.400 m
    # Suspended from ceiling slab at Z = +0.450 m
    for hi, hy in enumerate((-0.400, 0.400)):
        # Unistrut P1000 channel (41.3 x 41.3 mm, width 420 mm)
        channel_w = width + 0.120
        # Main strut channel box under the tray
        std.rbox(f"strut_channel_{hi}", (channel_w, 0.0413, 0.0413), (0, hy, -0.0206 - gauge), mat=M["galv"], parent=root, bev=0.002)
        # Inward return lips / continuous slot groove on top face of strut
        std.rbox(f"strut_slot_{hi}", (channel_w - 0.010, 0.022, 0.004), (0, hy, -0.002), mat=M["steel"], parent=root)

        # Hold-down Z-clamps securing tray flanges to Unistrut
        for side_sign in (-1, 1):
            zx = side_sign * hw
            std.rbox(f"z_clamp_{hi}_{side_sign}", (0.024, 0.035, 0.015), (zx, hy, 0.006), mat=M["steel"], parent=root, bev=0.001)
            hex_nut(f"z_clamp_bolt_{hi}_{side_sign}", 0.013, 0.006, (side_sign * (hw + 0.015), hy, 0.012), M["steel"], root, axis="Z")

        # Two M10 threaded suspension drop rods rising up to Z = +0.450 m
        rod_x_span = width + 0.060
        for side_sign in (-1, 1):
            rx = side_sign * (rod_x_span / 2.0)
            # Threaded drop rod (Ø10 mm, length 470 mm from strut bottom to ceiling anchor)
            rod_len = 0.450 - (-0.0413 - gauge)
            rod_z_mid = (-0.0413 - gauge + 0.450) / 2.0
            threaded_rod(f"drop_rod_{hi}_{side_sign}", 0.005, rod_len, (rx, hy, rod_z_mid), M["steel"], root, axis="Z")

            # Square channel washer (P1068, 40 x 40 x 5 mm) under strut
            std.rbox(f"square_washer_{hi}_{side_sign}", (0.040, 0.040, 0.005), (rx, hy, -0.043 - gauge), mat=M["galv"], parent=root, bev=0.001)
            # Dual lock nuts below strut
            hex_nut(f"rod_nut_lower1_{hi}_{side_sign}", 0.017, 0.008, (rx, hy, -0.050), M["steel"], root, axis="Z")
            hex_nut(f"rod_nut_lower2_{hi}_{side_sign}", 0.017, 0.008, (rx, hy, -0.058), M["steel"], root, axis="Z")
            # Nut above strut
            hex_nut(f"rod_nut_upper_{hi}_{side_sign}", 0.017, 0.008, (rx, hy, 0.006), M["steel"], root, axis="Z")

            # Ceiling mounting angle bracket (Unistrut P1026 90° fitting) at Z = +0.450 m
            std.rbox(f"ceiling_bracket_{hi}_{side_sign}", (0.040, 0.040, 0.006), (rx, hy, 0.450), mat=M["galv"], parent=root, bev=0.001)
            hex_nut(f"ceiling_nut_{hi}_{side_sign}", 0.017, 0.008, (rx, hy, 0.442), M["steel"], root, axis="Z")
            # Concrete expansion anchor head into ceiling slab
            cyl_axis(f"concrete_anchor_{hi}_{side_sign}", 0.008, 0.012, (rx, hy, 0.456), M["steel"], root, axis="Z", verts=16)

    # 4. Multi-Cable Bundle laying neatly inside the tray
    # Main 4-core XLPE 35 mm² low-voltage power cable (Ø26 mm, black sheath)
    cyl_axis("cable_power_main", 0.013, length, (-0.050, 0.0, 0.014), M["cable_xlpe"], root, axis="Y", verts=24)
    # Secondary 4-core 16 mm² power cable (Ø18 mm)
    cyl_axis("cable_power_sub", 0.009, length, (0.000, 0.0, 0.010), M["cable_xlpe"], root, axis="Y", verts=20)
    # 2 Control cables (Ø12 mm grey/black)
    cyl_axis("cable_control_1", 0.006, length, (0.040, 0.0, 0.007), M["cable_xlpe"], root, axis="Y", verts=16)
    cyl_axis("cable_control_2", 0.006, length, (0.060, 0.0, 0.007), M["cable_xlpe"], root, axis="Y", verts=16)

    # Nylon Cable Ties bundling cables every 300 mm
    for ty in (-0.600, -0.300, 0.000, 0.300, 0.600):
        # Tie band ring
        std.torus(f"cable_tie_band_{ty}", 0.038, 0.002, (0.005, ty, 0.012), mat=M["black"], parent=root, major=24, minor=8)
        # Buckle head
        std.rbox(f"tie_buckle_{ty}", (0.006, 0.008, 0.006), (0.040, ty, 0.024), mat=M["black"], parent=root, bev=0.001)

    return root


# ---------------------------------------------------------------- Variant 2: Heavy Industrial Cable Ladder
def build_cable_ladder(x_off, M):
    root = std.root("cable_tray__cable_ladder", loc=(x_off, 0, 0))

    width = 0.450
    height = 0.100
    length = 1.600
    hw = width / 2.0
    flange_w = 0.025
    web_thick = 0.0025

    # 1. Heavy C-Channel Side Rails (Left and Right)
    # Two 800 mm sections joined at Y = 0 with external splice plates
    for si, (y_start, y_end) in enumerate(((-length / 2, 0.0), (0.0, length / 2))):
        sec_l = y_end - y_start
        y_c = (y_start + y_end) / 2.0

        for side_sign in (-1, 1):
            x_web = side_sign * (hw - web_thick / 2.0)
            # Vertical web (100 mm H x 2.5 mm thick)
            std.rbox(f"ladder_web_{si}_{side_sign}", (web_thick, sec_l - 0.002, height), (x_web, y_c, height / 2.0), mat=M["galv"], parent=root, bev=0.001)

            # Top and bottom inward return flanges (25 mm wide)
            for z_f, z_lbl in ((0.0015, "bot"), (height - 0.0015, "top")):
                x_flange = side_sign * (hw - flange_w / 2.0)
                std.rbox(f"ladder_flange_{si}_{side_sign}_{z_lbl}", (flange_w, sec_l - 0.002, 0.003), (x_flange, y_c, z_f), mat=M["galv"], parent=root, bev=0.0005)
                # Inward stiffening safety lip (6 mm drop/rise)
                lip_x = side_sign * (hw - flange_w)
                lip_z = z_f + (0.004 if z_lbl == "bot" else -0.004)
                std.rbox(f"ladder_lip_{si}_{side_sign}_{z_lbl}", (0.003, sec_l - 0.002, 0.006), (lip_x, y_c, lip_z), mat=M["galv"], parent=root, bev=0.0005)

    # 2. Tubular/Channel Rungs welded at 250 mm pitch
    # Rung dimensions: 30 mm W (Y) x 20 mm H (Z), tubular with cable-tie slots
    rung_ys = (-0.750, -0.500, -0.250, 0.0, 0.250, 0.500, 0.750)
    for ri, ry in enumerate(rung_ys):
        # Welded cross rung at Z = 0.025 m (leaving 75 mm depth above rung for cables)
        rung_len = width - 2 * web_thick
        std.rbox(f"rung_{ri}", (rung_len, 0.030, 0.020), (0, ry, 0.025), mat=M["galv"], parent=root, bev=0.002)
        # Slotted cable-tie perforations along rung
        for rxi in (-0.140, -0.070, 0.0, 0.070, 0.140):
            std.rbox(f"rung_slot_{ri}_{rxi}", (0.030, 0.010, 0.004), (rxi, ry, 0.036), mat=M["steel"], parent=root)

    # 3. External 8-Hole Splice Connector Plates at Y = 0.0
    for side_sign in (-1, 1):
        x_sp = side_sign * (hw + 0.002)
        # Heavy 8-hole splice plate: 200 mm L x 75 mm H x 3.5 mm thick
        std.rbox(f"ladder_splice_{side_sign}", (0.0035, 0.200, 0.075), (x_sp, 0.0, height / 2.0), mat=M["galv"], parent=root, bev=0.001)
        # 8 x M10 cup-head coach bolts (2 rows of 4 bolts)
        for bx in (-0.070, -0.025, 0.025, 0.070):
            for bz in (height / 2.0 - 0.022, height / 2.0 + 0.022):
                # Domed bolt head
                cyl_axis(f"ladder_bolt_{side_sign}_{bx}_{bz}", 0.008, 0.004, (side_sign * (hw - 0.003), bx, bz), M["steel"], root, axis="X", verts=16, bev=0.001)
                # Flanged nut on outside
                hex_nut(f"ladder_nut_{side_sign}_{bx}_{bz}", 0.017, 0.007, (side_sign * (hw + 0.008), bx, bz), M["steel"], root, axis="X")

    # 4. Heavy Trapeze Strut Supports & Clamps at Y = -0.400 and Y = +0.400 m
    for hi, hy in enumerate((-0.400, 0.400)):
        strut_w = width + 0.150
        # Heavy Unistrut P1000 channel (41.3 x 41.3 mm)
        std.rbox(f"ladder_strut_{hi}", (strut_w, 0.0413, 0.0413), (0, hy, -0.021), mat=M["galv"], parent=root, bev=0.002)

        # Heavy hold-down clamps bolting ladder rail to strut channel
        for side_sign in (-1, 1):
            cx = side_sign * hw
            # Cast clamp bracket hooked over bottom rail flange
            std.rbox(f"ladder_clamp_body_{hi}_{side_sign}", (0.035, 0.040, 0.025), (cx, hy, 0.010), mat=M["galv"], parent=root, bev=0.002)
            hex_nut(f"ladder_clamp_bolt_{hi}_{side_sign}", 0.017, 0.008, (side_sign * (hw + 0.025), hy, 0.018), M["steel"], root, axis="Z")

        # Two M12 threaded drop rods (Ø12 mm) rising to Z = +0.450 m
        rod_x_span = width + 0.080
        for side_sign in (-1, 1):
            rx = side_sign * (rod_x_span / 2.0)
            rod_len = 0.450 - (-0.042)
            threaded_rod(f"ladder_drop_rod_{hi}_{side_sign}", 0.006, rod_len, (rx, hy, 0.204), M["steel"], root, axis="Z")
            # Square washers & nuts
            std.rbox(f"ladder_washer_{hi}_{side_sign}", (0.045, 0.045, 0.006), (rx, hy, -0.044), mat=M["galv"], parent=root, bev=0.001)
            hex_nut(f"ladder_nut_bot_{hi}_{side_sign}", 0.019, 0.009, (rx, hy, -0.052), M["steel"], root, axis="Z")
            hex_nut(f"ladder_nut_top_{hi}_{side_sign}", 0.019, 0.009, (rx, hy, 0.006), M["steel"], root, axis="Z")
            # Ceiling bracket at Z = +0.450 m
            std.rbox(f"ladder_ceil_bracket_{hi}_{side_sign}", (0.045, 0.045, 0.006), (rx, hy, 0.450), mat=M["galv"], parent=root, bev=0.001)
            hex_nut(f"ladder_ceil_nut_{hi}_{side_sign}", 0.019, 0.009, (rx, hy, 0.442), M["steel"], root, axis="Z")
            cyl_axis(f"ladder_anchor_{hi}_{side_sign}", 0.009, 0.015, (rx, hy, 0.458), M["steel"], root, axis="Z", verts=16)

    # 5. Heavy Armored Multicore Power Cables in Trefoil Formation
    # 3x 300 mm² single-core copper armored cables (Ø38 mm)
    r_cable = 0.019
    z_rung_top = 0.035
    # Two bottom cables side-by-side
    cyl_axis("cable_trefoil_L", r_cable, length, (-r_cable - 0.002, 0.0, z_rung_top + r_cable), M["cable_xlpe"], root, axis="Y", verts=24)
    cyl_axis("cable_trefoil_R", r_cable, length, (r_cable + 0.002, 0.0, z_rung_top + r_cable), M["cable_xlpe"], root, axis="Y", verts=24)
    # One top cable nested in valley between bottom two
    z_top_cable = z_rung_top + r_cable + (r_cable * 2.0 * math.sin(math.radians(60)))
    cyl_axis("cable_trefoil_T", r_cable, length, (0.0, 0.0, z_top_cable), M["cable_xlpe"], root, axis="Y", verts=24)

    # Trefoil Cable Cleats (Ellis Patents / CMP aluminum cleats) at Y = -0.500, 0.0, +0.500 m
    for ci, cy in enumerate((-0.500, 0.0, 0.500)):
        # Lower cleat base saddle on rung
        std.rbox(f"cleat_base_{ci}", (0.110, 0.035, 0.012), (0, cy, z_rung_top + 0.006), mat=M["cleat_alu"], parent=root, bev=0.002)
        # Upper clamp strap
        std.rbox(f"cleat_top_{ci}", (0.110, 0.030, 0.010), (0, cy, z_top_cable + r_cable + 0.005), mat=M["cleat_alu"], parent=root, bev=0.002)
        # Side clamp bolts (M10 threaded studs with nuts)
        for cs in (-0.045, 0.045):
            cyl_axis(f"cleat_stud_{ci}_{cs}", 0.005, 0.080, (cs, cy, z_rung_top + 0.040), M["steel"], root, axis="Z", verts=12)
            hex_nut(f"cleat_nut_{ci}_{cs}", 0.017, 0.008, (cs, cy, z_top_cable + r_cable + 0.012), M["steel"], root, axis="Z")

    # Protective Earth Conductor (70 mm² copper cable, green/yellow, Ø15 mm) along right rail
    cyl_axis("cable_earth", 0.0075, length, (hw - 0.050, 0.0, z_rung_top + 0.008), M["earth"], root, axis="Y", verts=20)

    return root


# ---------------------------------------------------------------- Variant 3: Stainless Steel Wire Basket Tray
def build_wire_basket(x_off, M):
    root = std.root("cable_tray__wire_basket", loc=(x_off, 0, 0))

    width = 0.200
    height = 0.055
    length = 1.600
    hw = width / 2.0
    r_wire = 0.00225  # Ø4.5 mm stainless steel wire

    # 1. Longitudinal Wires (running along Y from -0.800 to +0.800 m)
    # Floor wires: 4 wires along the basket base
    floor_xs = (-0.075, -0.025, 0.025, 0.075)
    for wi, wx in enumerate(floor_xs):
        cyl_axis(f"wire_floor_{wi}", r_wire, length, (wx, 0.0, r_wire), M["stainless"], root, axis="Y", verts=12)

    # Side wires: 3 wires on each side (bottom corner, mid wall, top rim)
    for side_sign in (-1, 1):
        wx = side_sign * (hw - r_wire)
        # Bottom corner wire
        cyl_axis(f"wire_bot_{side_sign}", r_wire, length, (wx, 0.0, r_wire), M["stainless"], root, axis="Y", verts=12)
        # Mid side wire
        cyl_axis(f"wire_mid_{side_sign}", r_wire, length, (wx, 0.0, height / 2.0), M["stainless"], root, axis="Y", verts=12)
        # Top safety rim wire with rounded T-weld ends
        cyl_axis(f"wire_top_{side_sign}", r_wire, length, (wx, 0.0, height), M["stainless"], root, axis="Y", verts=12)
        # Rounded end caps for top safety rim
        for ey in (-length / 2, length / 2):
            cyl_axis(f"wire_end_{side_sign}_{ey}", r_wire * 1.3, 0.004, (wx, ey, height), M["stainless"], root, axis="Y", verts=12, bev=0.001)

    # 2. Transverse U-Shaped Rib Wires every 100 mm along Y
    y_steps = int(length / 0.100)
    for ui in range(y_steps + 1):
        uy = -length / 2 + ui * 0.100
        # Bottom transverse wire segment (spanning -hw to +hw)
        cyl_axis(f"uwire_bot_{ui}", r_wire, width, (0, uy, 0.0), M["stainless"], root, axis="X", verts=12)
        # Vertical side wire legs
        for side_sign in (-1, 1):
            cyl_axis(f"uwire_leg_{ui}_{side_sign}", r_wire, height, (side_sign * hw, uy, height / 2.0), M["stainless"], root, axis="Z", verts=12)
            # Spot weld junction bead at corners
            cyl_axis(f"weld_bead_{ui}_{side_sign}", r_wire * 1.4, 0.004, (side_sign * hw, uy, 0.0), M["stainless"], root, axis="Z", verts=8)

    # 3. Quick-Snap Splice Couplers (Cablofil Faslock / EDRN style at Y = 0.0)
    # Stamped stainless interlocking clips joining the two halves
    for side_sign in (-1, 1):
        sx = side_sign * hw
        # Side wire splice clip
        std.rbox(f"basket_clip_{side_sign}", (0.008, 0.040, 0.030), (sx, 0.0, height / 2.0), mat=M["stainless"], parent=root, bev=0.001)
        # Bent clamping tab
        std.rbox(f"clip_tab_{side_sign}", (0.004, 0.020, 0.010), (side_sign * (hw - 0.004), 0.0, height / 2.0), mat=M["steel"], parent=root, bev=0.0005)

    # Bottom wire splice clip
    std.rbox("basket_clip_bot", (0.080, 0.040, 0.006), (0, 0.0, 0.0), mat=M["stainless"], parent=root, bev=0.001)

    # 4. Central Suspension Hanger System at Y = -0.400 and Y = +0.400 m
    for hi, hy in enumerate((-0.400, 0.400)):
        # Heavy central suspension cross-bracket under the basket
        std.rbox(f"central_bracket_{hi}", (width + 0.030, 0.035, 0.008), (0, hy, -0.006), mat=M["stainless"], parent=root, bev=0.001)
        # Side retaining hooks wrapping around outer side wires
        for side_sign in (-1, 1):
            std.rbox(f"hook_lip_{hi}_{side_sign}", (0.006, 0.035, 0.025), (side_sign * (hw + 0.012), hy, 0.006), mat=M["stainless"], parent=root, bev=0.001)

        # Single Central M10 Threaded Drop Rod rising to Z = +0.450 m
        rod_len = 0.450 - (-0.010)
        threaded_rod(f"central_drop_rod_{hi}", 0.005, rod_len, (0, hy, 0.220), M["steel"], root, axis="Z")
        # Dual hex locknuts below and above bracket
        hex_nut(f"central_nut_bot_{hi}", 0.017, 0.008, (0, hy, -0.016), M["steel"], root, axis="Z")
        hex_nut(f"central_nut_top_{hi}", 0.017, 0.008, (0, hy, 0.004), M["steel"], root, axis="Z")

        # Ceiling suspension flange plate at Z = +0.450 m
        std.rbox(f"central_ceil_plate_{hi}", (0.050, 0.050, 0.006), (0, hy, 0.450), mat=M["stainless"], parent=root, bev=0.001)
        hex_nut(f"central_ceil_nut_{hi}", 0.017, 0.008, (0, hy, 0.442), M["steel"], root, axis="Z")
        cyl_axis(f"central_anchor_{hi}", 0.008, 0.014, (0, hy, 0.457), M["steel"], root, axis="Z", verts=16)

    # 5. Dual Structured Cabling Looms (Cat6A UTP Blue & Purple) with Velcro Wraps
    # Bundle 1: Blue Cat6A loom (12 cables tightly bundled, outer Ø28 mm) at X = -0.040 m
    cyl_axis("cat6_bundle_blue", 0.014, length, (-0.040, 0.0, 0.018), M["cable_blue"], root, axis="Y", verts=24)
    # Bundle 2: Purple Cat6A loom (12 cables, outer Ø28 mm) at X = +0.040 m
    cyl_axis("cat6_bundle_purple", 0.014, length, (0.040, 0.0, 0.018), M["cable_purple"], root, axis="Y", verts=24)

    # Black Velcro Cable Straps (hook & loop wraps) every 250 mm
    for vi, vy in enumerate((-0.500, -0.250, 0.0, 0.250, 0.500)):
        for bx in (-0.040, 0.040):
            std.torus(f"velcro_strap_{vi}_{bx}", 0.015, 0.002, (bx, vy, 0.018), mat=M["velcro"], parent=root, major=20, minor=8)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building cable_tray (3 variants)...")
    r_perf = build_perforated_tray(0.0, M)
    r_ladder = build_cable_ladder(0.850, M)
    r_basket = build_wire_basket(1.700, M)
    roots = [r_perf, r_ladder, r_basket]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total cable_tray tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("cable_tray", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.95)
    elapsed = time.time() - t0
    print(f"FINISHED cable_tray: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
