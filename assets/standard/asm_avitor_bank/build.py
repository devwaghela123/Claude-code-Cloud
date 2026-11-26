#!/usr/bin/env python3
"""
STD_asm_avitor_bank — Modular Multi-Unit Rooftop AVITOR Array for Hotels, Hospitals & Factories (#118).

Drop-in pre-connected AVITOR rooftop bank assembly combining multiple AVITOR
Outdoor Units, insulated hot water thermal storage buffer vessels, structural
skids, duplex flanged inline pumps, reverse-return hydronic headers, overhead
pipe gantries, walkway grating, and master PLC plant controller.

3 variants:
  1. duplex_10tr_hotel_array    — 2x AVITOR 5 TR units side-by-side on shared
     hot-dip galvanized structural channel skid with common 1000L insulated
     hot water buffer vessel and reverse-return hydronic header.
  2. triplex_15tr_hospital_skid — 3x AVITOR 5 TR units arranged in linear bank
     with duty/standby twin inline flanged pumps, butterfly isolation valves,
     and stainless steel insulated manifold on Unistrut pipe supports.
  3. quad_32tr_industrial_plant — 4x AVITOR 8 TR units arranged back-to-back
     with central maintenance walkway grating, overhead pipe gantry bridge,
     dual 1000L thermal storage tanks, and master PLC control cabinet.

Run:
    /Users/devwaghela/bpyenv/bin/python assets/standard/asm_avitor_bank/build.py
"""
import os, sys, math
import bpy
from mathutils import Vector

sys.path.insert(0, "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/_lib")
import std
import contextlib

_ROOTS = []
_CUR_ROOT = None

@contextlib.contextmanager
def _variant_ctx(_asset_id, vname):
    global _CUR_ROOT
    r = std.root(vname, loc=(len(_ROOTS) * 8.0, 0.0, 0.0))
    _ROOTS.append(r)
    _CUR_ROOT = r
    try:
        yield r
    finally:
        _CUR_ROOT = None

std.variant = _variant_ctx
std.mat = lambda name, base, rough=0.5, metal=0.0: std._principled(name, base, rough=rough, metal=metal)
std.mat_emissive = lambda name, base, strength=1.0: std._principled(name, base, emis=base, emis_s=strength)
std.link = lambda o: setattr(o, "parent", _CUR_ROOT) if _CUR_ROOT else None
std.box = lambda name, size, loc, mat=None, bev=0.003, seg=1, rot=(0, 0, 0): std.rbox(name, size, loc, mat=mat, parent=_CUR_ROOT, bev=bev, seg=seg, rot=rot)
_orig_tube = std.tube
std.tube = lambda name, pts, r, mat=None, res=6, bevel=0.0: _orig_tube(name, pts, r, mat=mat, parent=_CUR_ROOT, bend=bevel, res=res)
std.finish_and_Render = lambda out_dir, asset_id, cam_dist_mult=1.95: std.finish(asset_id, _ROOTS, out_dir)


# ═════════════════════════════════════════════════════════════════════════════
# SHARED HELPERS (triangle-budgeted for 9x AVITOR units + 3x 1000L tanks)
# ═════════════════════════════════════════════════════════════════════════════
def cyl_axis(name, r, length, center, mat, axis='Z', verts=12, bev=0.002, seg=1):
    """Create a cylinder oriented along 'X', 'Y', or 'Z' centered at `center`."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=length, location=center)
    o = bpy.context.active_object
    o.name = name
    if axis == 'X':
        o.rotation_euler = (0.0, math.pi * 0.5, 0.0)
    elif axis == 'Y':
        o.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    for p in o.data.polygons:
        p.use_smooth = True
    if bev > 0:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width = min(bev, r * 0.25, length * 0.25)
        b.segments = seg
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(35)
    if mat is not None:
        o.data.materials.append(mat)
    std.link(o)
    return o


def pipe_run(name, pts, r, mat, res=6):
    """Routed insulated/copper/steel pipe run along 3D polyline points."""
    return std.tube(name, pts, r=r, res=res, bevel=0.006, mat=mat)


def build_butterfly_valve(prefix, pos, pipe_axis, mat_body, mat_disc, mat_handle, r_pipe=0.042):
    """Wafer-style flanged butterfly isolation valve with lever handle and gear operator."""
    x, y, z = pos
    # Valve wafer body + twin flanges
    cyl_axis(f"{prefix}_bfv_body", r_pipe * 1.65, 0.055, (x, y, z), mat_body, axis=pipe_axis, verts=12, bev=0.002)
    if pipe_axis == 'X':
        cyl_axis(f"{prefix}_bfv_fl1", r_pipe * 1.80, 0.016, (x - 0.036, y, z), mat_disc, axis='X', verts=12, bev=0.002)
        cyl_axis(f"{prefix}_bfv_fl2", r_pipe * 1.80, 0.016, (x + 0.036, y, z), mat_disc, axis='X', verts=12, bev=0.002)
    else:
        cyl_axis(f"{prefix}_bfv_fl1", r_pipe * 1.80, 0.016, (x, y - 0.036, z), mat_disc, axis='Y', verts=12, bev=0.002)
        cyl_axis(f"{prefix}_bfv_fl2", r_pipe * 1.80, 0.016, (x, y + 0.036, z), mat_disc, axis='Y', verts=12, bev=0.002)
    # Stem neck + lever handle
    cyl_axis(f"{prefix}_bfv_stem", 0.014, 0.075, (x, y, z + r_pipe * 1.65 + 0.035), mat_body, axis='Z', verts=10, bev=0.001)
    cyl_axis(f"{prefix}_bfv_plate", 0.032, 0.008, (x, y, z + r_pipe * 1.65 + 0.072), mat_disc, axis='Z', verts=12, bev=0.001)
    std.box(f"{prefix}_bfv_lever", (0.140, 0.020, 0.012), (x + 0.055, y, z + r_pipe * 1.65 + 0.082), mat_handle, bev=0.002, seg=1)


def build_pressure_gauge(prefix, pos, face_axis, mat_brass, mat_dial, mat_accent):
    """Industrial 100mm dial pressure gauge on brass stem."""
    x, y, z = pos
    cyl_axis(f"{prefix}_pg_stem", 0.008, 0.045, (x, y, z + 0.022), mat_brass, axis='Z', verts=8, bev=0.001)
    cyl_axis(f"{prefix}_pg_case", 0.042, 0.024, (x, y, z + 0.068), mat_brass, axis=face_axis, verts=14, bev=0.002)
    if face_axis == 'Y':
        cyl_axis(f"{prefix}_pg_face", 0.036, 0.004, (x, y - 0.012, z + 0.068), mat_dial, axis='Y', verts=14, bev=0.001)
        std.box(f"{prefix}_pg_needle", (0.003, 0.003, 0.024), (x, y - 0.015, z + 0.074), mat_accent, bev=0.0005, seg=1)
    else:
        cyl_axis(f"{prefix}_pg_face", 0.036, 0.004, (x - 0.012, y, z + 0.068), mat_dial, axis='X', verts=14, bev=0.001)
        std.box(f"{prefix}_pg_needle", (0.003, 0.003, 0.024), (x - 0.015, y, z + 0.074), mat_accent, bev=0.0005, seg=1)


def build_inline_pump(prefix, pos, mats, capacity_kw=4.0):
    """Flanged vertical inline centrifugal circulation pump with IE4 finned motor."""
    cx, cy, cz = pos
    # Pump volute casing (in-line along X pipe axis)
    cyl_axis(f"{prefix}_volute", 0.115, 0.130, (cx, cy, cz), mats['pump_blue'], axis='Z', verts=14, bev=0.004)
    # Suction & discharge flanged nozzles along X
    cyl_axis(f"{prefix}_suct", 0.048, 0.240, (cx, cy, cz), mats['pump_blue'], axis='X', verts=12, bev=0.003)
    cyl_axis(f"{prefix}_fl_in", 0.088, 0.018, (cx - 0.120, cy, cz), mats['galv'], axis='X', verts=12, bev=0.002)
    cyl_axis(f"{prefix}_fl_out", 0.088, 0.018, (cx + 0.120, cy, cz), mats['galv'], axis='X', verts=12, bev=0.002)
    # Lantern bracket
    cyl_axis(f"{prefix}_lantern", 0.078, 0.090, (cx, cy, cz + 0.110), mats['cast_iron'], axis='Z', verts=12, bev=0.003)
    # Electric motor body + cooling fins + fan cowl
    m_h = 0.260 if capacity_kw >= 4.0 else 0.220
    cyl_axis(f"{prefix}_motor", 0.098, m_h, (cx, cy, cz + 0.155 + m_h * 0.5), mats['pump_blue'], axis='Z', verts=14, bev=0.004)
    for i in range(6):
        ang = i * math.pi / 3.0
        fx = cx + 0.098 * math.cos(ang)
        fy = cy + 0.098 * math.sin(ang)
        std.box(f"{prefix}_fin_{i}", (0.010, 0.018, m_h * 0.78), (fx, fy, cz + 0.155 + m_h * 0.45), mats['pump_blue'],
                rot=(0, 0, ang), bev=0.001, seg=1)
    cyl_axis(f"{prefix}_cowl", 0.102, 0.055, (cx, cy, cz + 0.155 + m_h + 0.025), mats['dark_steel'], axis='Z', verts=14, bev=0.005)
    # Terminal box on front (-Y) of motor
    std.box(f"{prefix}_tbox", (0.085, 0.065, 0.085), (cx, cy - 0.115, cz + 0.155 + m_h * 0.55), mats['pump_blue'], bev=0.003, seg=1)


# ═════════════════════════════════════════════════════════════════════════════
# CORE SUB-ASSEMBLIES (AVITOR Unit + 1000L Buffer Vessel)
# ═════════════════════════════════════════════════════════════════════════════
def build_avitor_unit(prefix, cap, origin, mats, rot_z=0.0):
    """
    Build an authentic AVITOR Outdoor Unit at `origin` = (cx, cy, z_base).
    Supports `rot_z = 0.0` (front facing -Y) or `rot_z = math.pi` (front facing +Y
    for back-to-back plant banks).
    Returns dict of world-space nozzle coordinates and dimensions.
    """
    cx, cy, z0 = origin
    if cap == "5TR":
        W, D, H, RG, FX = 0.990, 0.460, 1.450, 0.236, -0.115
    else:  # 8TR
        W, D, H, RG, FX = 1.250, 0.460, 1.820, 0.300, -0.135

    base_h = 0.055
    lid_h = 0.032
    body_z0 = z0 + base_h
    body_z1 = z0 + H - lid_h
    body_h = body_z1 - body_z0
    body_cz = (body_z0 + body_z1) * 0.5

    s = 1.0 if abs(rot_z) < 0.1 else -1.0  # +1 for front=-Y, -1 for front=+Y (180 deg)

    def wx(lx):
        return cx + s * lx

    def wy(ly):
        return cy + s * ly

    # 1. Anti-vibration neoprene pads + galvanized mounting feet
    for ix, sx in enumerate((-W * 0.40, W * 0.40)):
        for iy, sy in enumerate((-D * 0.38, D * 0.38)):
            std.box(f"{prefix}_vib_{ix}_{iy}", (0.095, 0.095, 0.018),
                    (wx(sx), wy(sy), z0 + 0.009), mats['neoprene'], bev=0.002, seg=1)

    # 2. Structural base channel pan
    std.box(f"{prefix}_base_pan", (W + 0.006, D + 0.006, base_h - 0.016),
            (cx, cy, z0 + 0.016 + (base_h - 0.016) * 0.5), mats['base_dark'], bev=0.003, seg=1)

    # 3. Main sheet-metal cabinet body + 4 corner posts + sloped top lid
    std.box(f"{prefix}_cabinet", (W, D, body_h), (cx, cy, body_cz), mats['body'], bev=0.005, seg=1)
    post_w = 0.040
    for ix, sx in enumerate((-1, 1)):
        for iy, sy in enumerate((-1, 1)):
            std.box(f"{prefix}_post_{ix}_{iy}", (post_w, post_w, body_h + 0.002),
                    (wx(sx * (W * 0.5 - post_w * 0.5 + 0.001)),
                     wy(sy * (D * 0.5 - post_w * 0.5 + 0.001)), body_cz),
                    mats['frame'], bev=0.003, seg=1)

    std.box(f"{prefix}_top_cap", (W + 0.012, D + 0.012, lid_h),
            (cx, cy, z0 + H - lid_h * 0.5), mats['frame'], bev=0.004, seg=1)

    # 4. Horizontal split-panel reveal seam at 45% height on front face
    seam_z = z0 + H * 0.45
    y_front = wy(-D * 0.5 - 0.002)
    std.box(f"{prefix}_h_seam", (W - 0.03, 0.006, 0.005), (cx, y_front, seam_z), mats['frame'], bev=0.001, seg=1)

    # 5. Upper-left Circular Slotted Fan Grille + Internal Sickle Fan + Teardrop Hub
    fz = z0 + H * 0.70
    fx = wx(FX)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=RG, minor_radius=0.014,
        major_segments=22, minor_segments=6,
        location=(fx, wy(-D * 0.5 - 0.005), fz),
        rotation=(math.pi * 0.5, 0.0, 0.0)
    )
    shroud = bpy.context.active_object
    shroud.name = f"{prefix}_fan_shroud"
    for p in shroud.data.polygons:
        p.use_smooth = True
    shroud.data.materials.append(mats['frame'])
    std.link(shroud)

    cyl_axis(f"{prefix}_fan_cavity", RG - 0.008, 0.014, (fx, wy(-D * 0.5 + 0.002), fz), mats['cavity'], axis='Y', verts=18, bev=0.001)
    cyl_axis(f"{prefix}_fan_hub", RG * 0.24, 0.026, (fx, wy(-D * 0.5 - 0.002), fz), mats['fan_blade'], axis='Y', verts=12, bev=0.002)

    for b in range(5):
        ang = b * (2.0 * math.pi / 5.0) + 0.3
        bx = fx + math.cos(ang) * (RG * 0.52)
        bz = fz + math.sin(ang) * (RG * 0.52)
        std.box(f"{prefix}_blade_{b}", (RG * 0.48, 0.008, RG * 0.22),
                (bx, wy(-D * 0.5 + 0.001), bz), mats['fan_blade'],
                rot=(s * math.radians(22), ang, 0.0), bev=0.001, seg=1)

    # Concentric guard rings + 4 radial struts
    for ir, rr in enumerate((RG * 0.45, RG * 0.75)):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rr, minor_radius=0.003,
            major_segments=18, minor_segments=4,
            location=(fx, wy(-D * 0.5 - 0.010), fz),
            rotation=(math.pi * 0.5, 0.0, 0.0)
        )
        rg_obj = bpy.context.active_object
        rg_obj.name = f"{prefix}_guard_ring_{ir}"
        rg_obj.data.materials.append(mats['frame'])
        std.link(rg_obj)

    for st in range(2):
        ang = st * math.pi * 0.5 + math.pi * 0.25
        std.box(f"{prefix}_strut_{st}", (RG * 1.92, 0.004, 0.006),
                (fx, wy(-D * 0.5 - 0.011), fz), mats['frame'],
                rot=(0.0, ang, 0.0), bev=0.001, seg=1)

    # 6. Right-side service panel + AVITOR badge + status LED
    rx = wx(W * 0.24)
    rz = z0 + H * 0.72
    std.box(f"{prefix}_badge_backing", (0.190, 0.006, 0.056), (rx, wy(-D * 0.5 - 0.003), rz), mats['frame'], bev=0.001, seg=1)
    std.box(f"{prefix}_badge_plate", (0.178, 0.008, 0.044), (rx, wy(-D * 0.5 - 0.006), rz), mats['badge_red'], bev=0.001, seg=1)
    std.box(f"{prefix}_badge_stripe", (0.145, 0.009, 0.010), (rx, wy(-D * 0.5 - 0.009), rz), mats['white_enamel'], bev=0.0005, seg=1)
    cyl_axis(f"{prefix}_led_status", 0.007, 0.006, (rx, wy(-D * 0.5 - 0.006), rz - 0.058), mats['led_green'], axis='Y', verts=8, bev=0.001)

    # 7. Rear Condenser Coil Fin Pack + Coil Guard Grille
    coil_w = W - 0.14
    coil_h = body_h - 0.12
    std.box(f"{prefix}_coil_pack", (coil_w, 0.022, coil_h), (cx, wy(D * 0.5 - 0.006), body_cz), mats['coil_dark'], bev=0.002, seg=1)
    for g in range(5):
        gz = body_z0 + 0.12 + g * (coil_h - 0.12) / 4.0
        std.box(f"{prefix}_coil_bar_{g}", (coil_w, 0.004, 0.005), (cx, wy(D * 0.5 + 0.003), gz), mats['frame'], bev=0.001, seg=1)

    # 8. Side Hydronic Nozzles on -X (or +X if rotated 180)
    x_port = wx(-W * 0.5)
    z_chw = z0 + H * 0.37
    z_hw = z0 + H * 0.22
    y_sup = wy(-0.085)
    y_ret = wy(0.085)

    std.box(f"{prefix}_port_esc", (0.012, 0.280, 0.340), (x_port, cy, (z_chw + z_hw) * 0.5), mats['frame'], bev=0.002, seg=1)

    for tag, zp, col_mat in (("chw", z_chw, mats['blue_insul']), ("hw", z_hw, mats['red_insul'])):
        for side, yp in (("s", y_sup), ("r", y_ret)):
            cyl_axis(f"{prefix}_{tag}_{side}_stub", 0.020, 0.050, (x_port - s * 0.025, yp, zp), mats['brass'], axis='X', verts=10, bev=0.001)
            cyl_axis(f"{prefix}_{tag}_{side}_col", 0.026, 0.014, (x_port - s * 0.012, yp, zp), col_mat, axis='X', verts=10, bev=0.001)

    return {
        'W': W, 'D': D, 'H': H,
        'cx': cx, 'cy': cy, 'z0': z0, 's': s,
        'x_port': x_port - s * 0.045,
        'y_sup': y_sup,
        'y_ret': y_ret,
        'z_chw': z_chw,
        'z_hw': z_hw,
    }


def build_buffer_vessel_1000l(prefix, origin, mats):
    """
    Build a 1000L commercial vertical insulated hot water thermal storage buffer
    vessel (Ø950 mm x 2050 mm H) with 3-leg ring-beam support stand, flanged
    side nozzles, sacrificial anode cap, pressure gauge, and immersion heater housing.
    """
    cx, cy, z0 = origin
    R = 0.475
    H = 2.050
    leg_h = 0.140
    cyl_h = H - leg_h - 0.090
    cyl_cz = z0 + leg_h + cyl_h * 0.5

    # Ring base + 3 structural channel legs
    for i in range(3):
        ang = i * (2.0 * math.pi / 3.0) + math.pi / 6.0
        lx = cx + (R - 0.065) * math.cos(ang)
        ly = cy + (R - 0.065) * math.sin(ang)
        std.box(f"{prefix}_leg_{i}", (0.075, 0.075, leg_h), (lx, ly, z0 + leg_h * 0.5), mats['frame'],
                rot=(0, 0, ang), bev=0.003, seg=1)
        std.box(f"{prefix}_foot_{i}", (0.130, 0.130, 0.014), (lx, ly, z0 + 0.007), mats['galv'],
                rot=(0, 0, ang), bev=0.002, seg=1)

    # Bottom skirt + main insulated jacket + top dome crown
    cyl_axis(f"{prefix}_skirt", R * 0.94, 0.045, (cx, cy, z0 + leg_h - 0.010), mats['frame'], axis='Z', verts=20, bev=0.003)
    cyl_axis(f"{prefix}_jacket", R, cyl_h, (cx, cy, cyl_cz), mats['tank_jacket'], axis='Z', verts=22, bev=0.006)
    cyl_axis(f"{prefix}_top_dome", R * 0.96, 0.075, (cx, cy, z0 + H - 0.045), mats['tank_jacket'], axis='Z', verts=20, bev=0.018)

    # 3 Stainless steel circumferential retention bands
    for ib, fz in enumerate((0.20, 0.52, 0.84)):
        bz = z0 + leg_h + cyl_h * fz
        bpy.ops.mesh.primitive_torus_add(
            major_radius=R + 0.003, minor_radius=0.006,
            major_segments=22, minor_segments=4,
            location=(cx, cy, bz)
        )
        seam = bpy.context.active_object
        seam.name = f"{prefix}_band_{ib}"
        seam.data.materials.append(mats['frame'])
        std.link(seam)

    # Top sacrificial anode flange + hot air vent valve
    cyl_axis(f"{prefix}_anode_flange", 0.085, 0.024, (cx, cy, z0 + H + 0.005), mats['frame'], axis='Z', verts=12, bev=0.003)
    cyl_axis(f"{prefix}_air_vent", 0.022, 0.065, (cx + 0.16, cy, z0 + H + 0.025), mats['brass'], axis='Z', verts=10, bev=0.002)

    # Front (-Y) thermometer dial + AVITOR THERMAL STORAGE badge + immersion terminal cover
    tz = z0 + leg_h + cyl_h * 0.74
    cyl_axis(f"{prefix}_therm_case", 0.045, 0.022, (cx, cy - R - 0.010, tz), mats['frame'], axis='Y', verts=14, bev=0.002)
    cyl_axis(f"{prefix}_therm_face", 0.037, 0.004, (cx, cy - R - 0.021, tz), mats['gauge_dial'], axis='Y', verts=14, bev=0.001)
    std.box(f"{prefix}_badge", (0.210, 0.008, 0.052), (cx, cy - R - 0.004, tz - 0.150), mats['badge_red'], bev=0.001, seg=1)

    iz = z0 + leg_h + cyl_h * 0.30
    cyl_axis(f"{prefix}_imm_boss", 0.068, 0.055, (cx, cy - R - 0.022, iz), mats['frame'], axis='Y', verts=12, bev=0.003)
    cyl_axis(f"{prefix}_imm_cap", 0.062, 0.035, (cx, cy - R - 0.055, iz), mats['badge_red'], axis='Y', verts=12, bev=0.003)

    # Side flanged nozzles on -X (facing towards AVITOR header)
    z_hw_sup = z0 + leg_h + cyl_h * 0.80
    z_hw_ret = z0 + leg_h + cyl_h * 0.24
    x_noz = cx - R - 0.035

    for tag, zn, cmat in (("hw_sup", z_hw_sup, mats['red_insul']), ("hw_ret", z_hw_ret, mats['blue_insul'])):
        cyl_axis(f"{prefix}_{tag}_noz", 0.038, 0.080, (cx - R - 0.025, cy, zn), mats['galv'], axis='X', verts=12, bev=0.002)
        cyl_axis(f"{prefix}_{tag}_fl", 0.072, 0.016, (cx - R - 0.062, cy, zn), mats['galv'], axis='X', verts=12, bev=0.002)
        cyl_axis(f"{prefix}_{tag}_ring", 0.046, 0.016, (cx - R - 0.012, cy, zn), cmat, axis='X', verts=12, bev=0.002)

    return {
        'R': R, 'H': H, 'cx': cx, 'cy': cy, 'z0': z0,
        'x_noz': cx - R - 0.065,
        'z_hw_sup': z_hw_sup,
        'z_hw_ret': z_hw_ret,
    }


def build_channel_skid(prefix, w, d, h, cx, cy, z0, mats, cross_count=5):
    """Hot-dip galvanized structural C-channel base skid with lifting lugs and vibration mounts."""
    rail_w = 0.075
    # Front and rear longitudinal C-channels
    for side, sy in (("front", -d * 0.5 + rail_w * 0.5), ("rear", d * 0.5 - rail_w * 0.5)):
        std.box(f"{prefix}_rail_{side}", (w, rail_w, h), (cx, cy + sy, z0 + h * 0.5), mats['galv'], bev=0.003, seg=1)
    # Cross-members
    for i in range(cross_count):
        px = cx - w * 0.5 + rail_w * 0.5 + i * (w - rail_w) / max(1, cross_count - 1)
        std.box(f"{prefix}_cross_{i}", (rail_w, d - rail_w * 2.0, h - 0.006), (px, cy, z0 + h * 0.5), mats['galv'], bev=0.003, seg=1)
    # 4 heavy lifting lugs with crane shackle holes at skid corners
    for ix, sx in enumerate((-w * 0.5 + 0.08, w * 0.5 - 0.08)):
        for iy, sy in enumerate((-d * 0.5 - 0.025, d * 0.5 + 0.025)):
            std.box(f"{prefix}_lug_{ix}_{iy}", (0.090, 0.050, 0.070), (cx + sx, cy + sy, z0 + h * 0.5), mats['safety_yellow'], bev=0.003, seg=1)
            cyl_axis(f"{prefix}_lughole_{ix}_{iy}", 0.016, 0.056, (cx + sx, cy + sy, z0 + h * 0.5 + 0.010), mats['cavity'], axis='Y', verts=10, bev=0.001)


# ═════════════════════════════════════════════════════════════════════════════
# VARIANT 1: duplex_10tr_hotel_array
# ═════════════════════════════════════════════════════════════════════════════
def build_duplex_10tr_hotel_array(mats):
    """
    Variant 1: 2x AVITOR 5 TR units side-by-side on shared hot-dip galvanized
    structural channel skid with common 1000L insulated hot water buffer vessel
    and reverse-return hydronic header.
    """
    p = "v1"
    skid_w, skid_d, skid_h = 3.800, 1.350, 0.140

    # 1. Concrete rooftop curb pads + Galvanized structural channel skid
    for i in range(4):
        px = -1.55 + i * 1.033
        std.box(f"{p}_curb_{i}", (0.280, skid_d + 0.120, 0.060), (px, 0.0, 0.030), mats['concrete'], bev=0.004, seg=1)

    z_skid = 0.060
    build_channel_skid(f"{p}_skid", skid_w, skid_d, skid_h, 0.0, 0.0, z_skid, mats, cross_count=6)
    z_equip = z_skid + skid_h  # 0.200 m

    # 2. 2x AVITOR 5 TR units side-by-side on left & center of skid
    av1 = build_avitor_unit(f"{p}_av1", "5TR", (-1.180, -0.100, z_equip), mats, rot_z=0.0)
    av2 = build_avitor_unit(f"{p}_av2", "5TR", (0.100, -0.100, z_equip), mats, rot_z=0.0)

    # 3. Common 1000L insulated hot water buffer vessel on right side of skid
    tk = build_buffer_vessel_1000l(f"{p}_tk1000", (1.280, -0.020, z_equip), mats)

    # 4. Rear Unistrut pipe rack supporting Reverse-Return Hydronic Header
    y_rack_s = 0.340
    y_rack_r = 0.480
    for ix, sx in enumerate((-1.68, -0.54, 0.65)):
        for sy in (0.280, 0.540):
            std.box(f"{p}_strut_v_{ix}_{int(sy*100)}", (0.042, 0.042, 1.050),
                    (sx, sy, z_equip + 0.525), mats['galv'], bev=0.002, seg=1)
        for hz in (z_equip + 0.340, z_equip + 0.560, z_equip + 0.880):
            std.box(f"{p}_strut_h_{ix}_{int(hz*100)}", (0.042, 0.320, 0.042),
                    (sx, 0.410, hz), mats['galv'], bev=0.002, seg=1)

    # 5. Reverse-Return Hydronic Header Mains (CHW Supply/Return + HW Supply/Return)
    z_hdr_chw_s = z_equip + 0.590
    z_hdr_chw_r = z_equip + 0.590
    z_hdr_hw_s  = z_equip + 0.370
    z_hdr_hw_r  = z_equip + 0.370

    x_hdr_left = -1.820
    x_hdr_right = 0.720

    # Main insulated header barrels
    cyl_axis(f"{p}_hdr_chw_s", 0.042, x_hdr_right - x_hdr_left, ((x_hdr_left + x_hdr_right) * 0.5, y_rack_s, z_hdr_chw_s), mats['blue_insul'], axis='X', verts=14, bev=0.003)
    cyl_axis(f"{p}_hdr_chw_r", 0.042, x_hdr_right - x_hdr_left, ((x_hdr_left + x_hdr_right) * 0.5, y_rack_r, z_hdr_chw_r), mats['blue_insul'], axis='X', verts=14, bev=0.003)
    cyl_axis(f"{p}_hdr_hw_s",  0.038, x_hdr_right - x_hdr_left, ((x_hdr_left + x_hdr_right) * 0.5, y_rack_s, z_hdr_hw_s),  mats['red_insul'],  axis='X', verts=14, bev=0.003)
    cyl_axis(f"{p}_hdr_hw_r",  0.038, x_hdr_right - x_hdr_left, ((x_hdr_left + x_hdr_right) * 0.5, y_rack_r, z_hdr_hw_r),  mats['red_insul'],  axis='X', verts=14, bev=0.003)

    # Flanged building takeoff terminations on left (-X) end of header
    for tag, yy, zz in (("chws", y_rack_s, z_hdr_chw_s), ("chwr", y_rack_r, z_hdr_chw_r),
                        ("hws", y_rack_s, z_hdr_hw_s), ("hwr", y_rack_r, z_hdr_hw_r)):
        cyl_axis(f"{p}_fl_{tag}", 0.078, 0.018, (x_hdr_left, yy, zz), mats['galv'], axis='X', verts=12, bev=0.002)
        build_butterfly_valve(f"{p}_main_{tag}", (x_hdr_left + 0.140, yy, zz), 'X', mats['cast_iron'], mats['galv'], mats['safety_yellow'], r_pipe=0.040)

    # Branch connections from AV1 and AV2 into headers + isolation butterfly valves
    for idx, av in enumerate((av1, av2)):
        xp = av['x_port']
        xb = xp - 0.085
        # CHW Supply branch
        pipe_run(f"{p}_b_chws_{idx}", [
            (xp, av['y_sup'], av['z_chw']),
            (xb, av['y_sup'], av['z_chw']),
            (xb, y_rack_s, av['z_chw']),
            (xb, y_rack_s, z_hdr_chw_s),
        ], 0.022, mats['blue_insul'])
        # CHW Return branch
        pipe_run(f"{p}_b_chwr_{idx}", [
            (xp, av['y_ret'], av['z_chw']),
            (xb - 0.045, av['y_ret'], av['z_chw']),
            (xb - 0.045, y_rack_r, av['z_chw']),
            (xb - 0.045, y_rack_r, z_hdr_chw_r),
        ], 0.022, mats['blue_insul'])
        # HW Supply branch
        pipe_run(f"{p}_b_hws_{idx}", [
            (xp, av['y_sup'], av['z_hw']),
            (xb, av['y_sup'], av['z_hw']),
            (xb, y_rack_s, z_hdr_hw_s),
        ], 0.020, mats['red_insul'])
        # HW Return branch
        pipe_run(f"{p}_b_hwr_{idx}", [
            (xp, av['y_ret'], av['z_hw']),
            (xb - 0.045, av['y_ret'], av['z_hw']),
            (xb - 0.045, y_rack_r, z_hdr_hw_r),
        ], 0.020, mats['red_insul'])

        build_butterfly_valve(f"{p}_bv_chw_{idx}", (xb, 0.140, av['z_chw']), 'Y', mats['cast_iron'], mats['galv'], mats['blue_insul'], r_pipe=0.024)
        build_butterfly_valve(f"{p}_bv_hw_{idx}", (xb, 0.140, av['z_hw']), 'Y', mats['cast_iron'], mats['galv'], mats['badge_red'], r_pipe=0.022)

    # Connect HW Header to 1000L Buffer Vessel via charging pump & riser loops
    build_inline_pump(f"{p}_hw_pump", (0.520, y_rack_s, z_hdr_hw_s), mats, capacity_kw=2.2)

    pipe_run(f"{p}_tk_hws_loop", [
        (x_hdr_right, y_rack_s, z_hdr_hw_s),
        (0.750, y_rack_s, z_hdr_hw_s),
        (0.750, y_rack_s, tk['z_hw_sup']),
        (0.750, tk['cy'], tk['z_hw_sup']),
        (tk['x_noz'], tk['cy'], tk['z_hw_sup']),
    ], 0.032, mats['red_insul'])

    pipe_run(f"{p}_tk_hwr_loop", [
        (x_hdr_right, y_rack_r, z_hdr_hw_r),
        (0.700, y_rack_r, z_hdr_hw_r),
        (0.700, tk['cy'], tk['z_hw_ret']),
        (tk['x_noz'], tk['cy'], tk['z_hw_ret']),
    ], 0.032, mats['blue_insul'])

    # Pressure gauges on headers + Local Duplex Control Box on left skid post
    build_pressure_gauge(f"{p}_pg_chw", (-0.350, y_rack_s, z_hdr_chw_s + 0.035), 'Y', mats['brass'], mats['gauge_dial'], mats['badge_red'])
    build_pressure_gauge(f"{p}_pg_hw", (0.320, y_rack_s, z_hdr_hw_s + 0.035), 'Y', mats['brass'], mats['gauge_dial'], mats['badge_red'])

    std.box(f"{p}_ctrl_post", (0.050, 0.050, 1.350), (-1.780, -0.480, z_equip + 0.675), mats['galv'], bev=0.002, seg=1)
    std.box(f"{p}_ctrl_panel", (0.280, 0.180, 0.380), (-1.780, -0.560, z_equip + 1.120), mats['body'], bev=0.004, seg=1)
    std.box(f"{p}_ctrl_hmi", (0.140, 0.010, 0.095), (-1.780, -0.652, z_equip + 1.180), mats['plc_screen'], bev=0.002, seg=1)
    std.box(f"{p}_ctrl_iso", (0.045, 0.035, 0.045), (-1.700, -0.652, z_equip + 1.020), mats['safety_yellow'], bev=0.002, seg=1)


# ═════════════════════════════════════════════════════════════════════════════
# VARIANT 2: triplex_15tr_hospital_skid
# ═════════════════════════════════════════════════════════════════════════════
def build_triplex_15tr_hospital_skid(mats):
    """
    Variant 2: 3x AVITOR 5 TR units arranged in linear bank with duty/standby
    twin inline flanged pumps, butterfly isolation valves, and stainless steel
    insulated manifold on Unistrut pipe supports.
    """
    p = "v2"
    skid_w, skid_d, skid_h = 4.650, 1.500, 0.150

    # 1. Structural steel I-beam skid frame in safety dark grey + yellow lugs
    for i in range(5):
        px = -1.95 + i * 0.975
        std.box(f"{p}_curb_{i}", (0.300, skid_d + 0.120, 0.060), (px, 0.0, 0.030), mats['concrete'], bev=0.004, seg=1)

    z_skid = 0.060
    build_channel_skid(f"{p}_skid", skid_w, skid_d, skid_h, 0.0, 0.0, z_skid, mats, cross_count=7)
    z_equip = z_skid + skid_h  # 0.210 m

    # 2. 3x AVITOR 5 TR units in linear bank on left/center of skid
    av_xs = (-1.650, -0.450, 0.750)
    avs = []
    for i, ax in enumerate(av_xs):
        av = build_avitor_unit(f"{p}_av{i+1}", "5TR", (ax, -0.180, z_equip), mats, rot_z=0.0)
        avs.append(av)

    # 3. Duty / Standby Twin Inline Flanged Circulation Pump Station on right end of skid
    std.box(f"{p}_pump_plinth", (0.820, 1.050, 0.080), (1.760, -0.040, z_equip + 0.040), mats['base_dark'], bev=0.004, seg=1)
    z_pbase = z_equip + 0.080

    # Duty Pump (Front) + Standby Pump (Rear) + Suction/Discharge Header Bridge
    y_duty = -0.300
    y_stby = 0.220
    z_pump_cl = z_pbase + 0.280

    for tag, yp in (("duty", y_duty), ("stby", y_stby)):
        std.box(f"{p}_ped_{tag}", (0.220, 0.220, 0.165), (1.760, yp, z_pbase + 0.082), mats['cast_iron'], bev=0.003, seg=1)
        build_inline_pump(f"{p}_pump_{tag}", (1.760, yp, z_pump_cl), mats, capacity_kw=5.5)
        build_butterfly_valve(f"{p}_bfv_in_{tag}", (1.520, yp, z_pump_cl), 'X', mats['cast_iron'], mats['galv'], mats['safety_yellow'], r_pipe=0.044)
        build_butterfly_valve(f"{p}_bfv_out_{tag}", (2.000, yp, z_pump_cl), 'X', mats['cast_iron'], mats['galv'], mats['safety_yellow'], r_pipe=0.044)

    # Suction & Discharge cross-manifolds linking Duty/Standby pumps
    cyl_axis(f"{p}_suct_bridge", 0.048, 0.740, (1.400, -0.040, z_pump_cl), mats['ss_manifold'], axis='Y', verts=14, bev=0.003)
    cyl_axis(f"{p}_disc_bridge", 0.048, 0.740, (2.120, -0.040, z_pump_cl), mats['ss_manifold'], axis='Y', verts=14, bev=0.003)
    for yp in (y_duty, y_stby):
        cyl_axis(f"{p}_suct_spool_{int(yp*100)}", 0.042, 0.240, (1.520, yp, z_pump_cl), mats['ss_manifold'], axis='X', verts=12, bev=0.002)
        cyl_axis(f"{p}_disc_spool_{int(yp*100)}", 0.042, 0.240, (2.000, yp, z_pump_cl), mats['ss_manifold'], axis='X', verts=12, bev=0.002)

    # Hospital electrical pump changeover VFD control panel on right-rear
    std.box(f"{p}_vfd_post1", (0.045, 0.045, 1.480), (1.550, 0.580, z_equip + 0.740), mats['galv'], bev=0.002, seg=1)
    std.box(f"{p}_vfd_post2", (0.045, 0.045, 1.480), (2.050, 0.580, z_equip + 0.740), mats['galv'], bev=0.002, seg=1)
    std.box(f"{p}_vfd_cab", (0.620, 0.220, 0.760), (1.800, 0.460, z_equip + 1.120), mats['body'], bev=0.005, seg=1)
    std.box(f"{p}_vfd_scr1", (0.140, 0.010, 0.095), (1.660, 0.348, z_equip + 1.240), mats['plc_screen'], bev=0.002, seg=1)
    std.box(f"{p}_vfd_scr2", (0.140, 0.010, 0.095), (1.940, 0.348, z_equip + 1.240), mats['plc_screen'], bev=0.002, seg=1)
    std.box(f"{p}_vfd_badge", (0.240, 0.010, 0.042), (1.800, 0.348, z_equip + 1.390), mats['badge_red'], bev=0.001, seg=1)

    # 4. Rear Unistrut Pipe Rack + Stainless-Steel Jacketed Insulated Manifolds
    y_man_s = 0.320
    y_man_r = 0.500
    for ix, sx in enumerate((-2.150, -1.050, 0.150, 1.350)):
        for sy in (0.240, 0.580):
            std.box(f"{p}_uni_v_{ix}_{int(sy*100)}", (0.045, 0.045, 1.100), (sx, sy, z_equip + 0.550), mats['galv'], bev=0.002, seg=1)
        for hz in (z_equip + 0.340, z_equip + 0.620, z_equip + 0.960):
            std.box(f"{p}_uni_h_{ix}_{int(hz*100)}", (0.045, 0.380, 0.045), (sx, 0.410, hz), mats['galv'], bev=0.002, seg=1)

    z_man_chw = z_equip + 0.665
    z_man_hw  = z_equip + 0.385
    x_man_left = -2.250
    x_man_right = 1.400
    man_len = x_man_right - x_man_left
    man_cx = (x_man_left + x_man_right) * 0.5

    # 4 Stainless-steel clad insulated header barrels with colour ID bands
    for tag, yy, zz, cmat in (
        ("chws", y_man_s, z_man_chw, mats['blue_insul']),
        ("chwr", y_man_r, z_man_chw, mats['blue_insul']),
        ("hws",  y_man_s, z_man_hw,  mats['red_insul']),
        ("hwr",  y_man_r, z_man_hw,  mats['red_insul']),
    ):
        cyl_axis(f"{p}_man_{tag}", 0.048, man_len, (man_cx, yy, zz), mats['ss_manifold'], axis='X', verts=14, bev=0.003)
        cyl_axis(f"{p}_fl_end_{tag}", 0.086, 0.018, (x_man_left, yy, zz), mats['galv'], axis='X', verts=12, bev=0.002)
        for ib in range(4):
            bx = x_man_left + 0.35 + ib * 0.95
            cyl_axis(f"{p}_band_{tag}_{ib}", 0.051, 0.035, (bx, yy, zz), cmat, axis='X', verts=12, bev=0.001)

    # Connect Suction Bridge to CHW Return manifold
    pipe_run(f"{p}_pump_tie", [
        (1.400, y_man_r, z_man_chw),
        (1.400, y_man_r, z_pump_cl),
        (1.400, 0.300, z_pump_cl),
    ], 0.044, mats['ss_manifold'])

    # Branch connections for each of the 3 AVITOR units + Butterfly isolation valves
    for idx, av in enumerate(avs):
        xp = av['x_port']
        xb = xp - 0.085
        pipe_run(f"{p}_b_chws_{idx}", [
            (xp, av['y_sup'], av['z_chw']),
            (xb, av['y_sup'], av['z_chw']),
            (xb, y_man_s, av['z_chw']),
            (xb, y_man_s, z_man_chw),
        ], 0.022, mats['blue_insul'])
        pipe_run(f"{p}_b_chwr_{idx}", [
            (xp, av['y_ret'], av['z_chw']),
            (xb - 0.045, av['y_ret'], av['z_chw']),
            (xb - 0.045, y_man_r, av['z_chw']),
            (xb - 0.045, y_man_r, z_man_chw),
        ], 0.022, mats['blue_insul'])
        pipe_run(f"{p}_b_hws_{idx}", [
            (xp, av['y_sup'], av['z_hw']),
            (xb, av['y_sup'], av['z_hw']),
            (xb, y_man_s, z_man_hw),
        ], 0.020, mats['red_insul'])
        pipe_run(f"{p}_b_hwr_{idx}", [
            (xp, av['y_ret'], av['z_hw']),
            (xb - 0.045, av['y_ret'], av['z_hw']),
            (xb - 0.045, y_man_r, z_man_hw),
        ], 0.020, mats['red_insul'])

        build_butterfly_valve(f"{p}_bv_chw_{idx}", (xb, 0.100, av['z_chw']), 'Y', mats['cast_iron'], mats['galv'], mats['blue_insul'], r_pipe=0.024)
        build_butterfly_valve(f"{p}_bv_hw_{idx}", (xb, 0.100, av['z_hw']), 'Y', mats['cast_iron'], mats['galv'], mats['badge_red'], r_pipe=0.022)
        build_pressure_gauge(f"{p}_pg_{idx}", (xb, y_man_s, z_man_chw + 0.042), 'Y', mats['brass'], mats['gauge_dial'], mats['badge_red'])


# ═════════════════════════════════════════════════════════════════════════════
# VARIANT 3: quad_32tr_industrial_plant
# ═════════════════════════════════════════════════════════════════════════════
def build_quad_32tr_industrial_plant(mats):
    """
    Variant 3: 4x AVITOR 8 TR units arranged back-to-back with central
    maintenance walkway grating, overhead pipe gantry bridge, dual 1000L
    thermal storage tanks, and master PLC control cabinet.
    """
    p = "v3"
    skid_w, skid_d, skid_h = 4.950, 2.750, 0.160

    # 1. Heavy Industrial Plant Perimeter Skid Base
    for i in range(5):
        px = -2.10 + i * 1.05
        std.box(f"{p}_curb_{i}", (0.320, skid_d + 0.120, 0.060), (px, 0.0, 0.030), mats['concrete'], bev=0.004, seg=1)

    z_skid = 0.060
    build_channel_skid(f"{p}_skid", skid_w, skid_d, skid_h, 0.0, 0.0, z_skid, mats, cross_count=7)
    z_equip = z_skid + skid_h  # 0.220 m

    # 2. 4x AVITOR 8 TR Units in Back-to-Back Configuration
    # Front row (y = -0.82, facing -Y) & Rear row (y = +0.82, rotated 180 deg facing +Y)
    av_fl = build_avitor_unit(f"{p}_av_fl", "8TR", (-1.520, -0.820, z_equip), mats, rot_z=0.0)
    av_fr = build_avitor_unit(f"{p}_av_fr", "8TR", (0.080,  -0.820, z_equip), mats, rot_z=0.0)
    av_rl = build_avitor_unit(f"{p}_av_rl", "8TR", (-1.520,  0.820, z_equip), mats, rot_z=math.pi)
    av_rr = build_avitor_unit(f"{p}_av_rr", "8TR", (0.080,   0.820, z_equip), mats, rot_z=math.pi)

    # 3. Central Raised Maintenance Walkway Grating + Safety Yellow Handrail & Access Steps
    walk_w = 3.250
    walk_d = 0.920
    z_walk = z_equip + 0.140
    # Walkway structural stringers
    for sy in (-walk_d * 0.46, walk_d * 0.46):
        std.box(f"{p}_walk_str_{int(sy*100)}", (walk_w, 0.050, 0.140), (-0.720, sy, z_equip + 0.070), mats['galv'], bev=0.003, seg=1)
    # Grating deck panels + anti-slip ribs + yellow toe-kick boards
    std.box(f"{p}_walk_deck", (walk_w, walk_d - 0.04, 0.032), (-0.720, 0.0, z_walk), mats['grating'], bev=0.002, seg=1)
    for ir in range(14):
        rx = -2.220 + ir * 0.230
        std.box(f"{p}_walk_rib_{ir}", (0.018, walk_d - 0.06, 0.008), (rx, 0.0, z_walk + 0.018), mats['galv'], bev=0.001, seg=1)
    for sy in (-walk_d * 0.48, walk_d * 0.48):
        std.box(f"{p}_toekick_{int(sy*100)}", (walk_w, 0.012, 0.095), (-0.720, sy, z_walk + 0.055), mats['safety_yellow'], bev=0.002, seg=1)

    # Safety yellow tubular handrails at left (-X) entry with 2-step access stair
    std.box(f"{p}_step_1", (0.260, 0.680, 0.035), (-2.460, 0.0, z_equip + 0.065), mats['grating'], bev=0.002, seg=1)
    for sy in (-0.360, 0.360):
        pipe_run(f"{p}_rail_{int(sy*100)}", [
            (-2.340, sy, z_walk),
            (-2.340, sy, z_walk + 0.980),
            (-1.950, sy, z_walk + 0.980),
            (-1.950, sy, z_walk),
        ], 0.020, mats['safety_yellow'])

    # 4. Overhead Structural Pipe Gantry Bridge Spanning Central Walkway
    z_gantry_top = z_equip + 2.260
    z_gantry_low = z_equip + 2.020
    gantry_xs = (-2.260, -0.720, 0.820)
    for ix, gx in enumerate(gantry_xs):
        for sy in (-0.480, 0.480):
            std.box(f"{p}_gantry_col_{ix}_{int(sy*100)}", (0.068, 0.068, 2.260),
                    (gx, sy, z_equip + 1.130), mats['gantry_steel'], bev=0.003, seg=1)
        # Upper & lower cross portal beams
        std.box(f"{p}_gantry_beam_hi_{ix}", (0.075, 1.100, 0.075), (gx, 0.0, z_gantry_top), mats['gantry_steel'], bev=0.003, seg=1)
        std.box(f"{p}_gantry_beam_lo_{ix}", (0.075, 1.100, 0.075), (gx, 0.0, z_gantry_low), mats['gantry_steel'], bev=0.003, seg=1)
        # Diagonal knee braces
        for sy in (-1, 1):
            std.box(f"{p}_gantry_brace_{ix}_{sy}", (0.040, 0.280, 0.040),
                    (gx, sy * 0.340, z_gantry_low - 0.100), mats['safety_yellow'],
                    rot=(sy * math.radians(40), 0, 0), bev=0.002, seg=1)

    # Longitudinal gantry tie rails
    for sy in (-0.480, 0.480):
        std.box(f"{p}_gantry_tie_{int(sy*100)}", (3.200, 0.060, 0.060), (-0.720, sy, z_gantry_top), mats['gantry_steel'], bev=0.003, seg=1)

    # 5. Overhead Main Hydronic Headers (DN100 CHW Supply/Return on upper tier, HW Supply/Return on lower tier)
    x_hdr_l = -2.420
    x_hdr_r = 1.180
    hdr_len = x_hdr_r - x_hdr_l
    hdr_cx = (x_hdr_l + x_hdr_r) * 0.5

    z_oh_chw = z_gantry_top + 0.095
    z_oh_hw  = z_gantry_low + 0.095

    cyl_axis(f"{p}_oh_chws", 0.056, hdr_len, (hdr_cx, -0.220, z_oh_chw), mats['blue_insul'], axis='X', verts=14, bev=0.003)
    cyl_axis(f"{p}_oh_chwr", 0.056, hdr_len, (hdr_cx,  0.220, z_oh_chw), mats['blue_insul'], axis='X', verts=14, bev=0.003)
    cyl_axis(f"{p}_oh_hws",  0.048, hdr_len, (hdr_cx, -0.140, z_oh_hw),  mats['red_insul'],  axis='X', verts=14, bev=0.003)
    cyl_axis(f"{p}_oh_hwr",  0.048, hdr_len, (hdr_cx,  0.140, z_oh_hw),  mats['red_insul'],  axis='X', verts=14, bev=0.003)

    # Flanged plant tie-in nozzles & isolation butterfly valves on left (-X) end of overhead gantry
    for tag, yy, zz, r_p in (
        ("chws", -0.220, z_oh_chw, 0.056),
        ("chwr",  0.220, z_oh_chw, 0.056),
        ("hws",  -0.140, z_oh_hw,  0.048),
        ("hwr",   0.140, z_oh_hw,  0.048),
    ):
        cyl_axis(f"{p}_fl_{tag}", r_p * 1.75, 0.020, (x_hdr_l, yy, zz), mats['galv'], axis='X', verts=12, bev=0.002)
        build_butterfly_valve(f"{p}_oh_bfv_{tag}", (x_hdr_l + 0.160, yy, zz), 'X', mats['cast_iron'], mats['galv'], mats['safety_yellow'], r_pipe=r_p)

    # Vertical Drop Risers from Overhead Gantry to all 4 AVITOR 8TR units
    for idx, av in enumerate((av_fl, av_fr, av_rl, av_rr)):
        s = av['s']  # +1 for front row, -1 for rear row
        xp = av['x_port']
        xb = xp - s * 0.095
        y_chws_t = -0.220 if s > 0 else 0.220
        y_hws_t  = -0.140 if s > 0 else 0.140

        pipe_run(f"{p}_drop_chw_{idx}", [
            (xp, av['y_sup'], av['z_chw']),
            (xb, av['y_sup'], av['z_chw']),
            (xb, y_chws_t, av['z_chw']),
            (xb, y_chws_t, z_oh_chw),
        ], 0.026, mats['blue_insul'])

        pipe_run(f"{p}_drop_hw_{idx}", [
            (xp, av['y_sup'], av['z_hw']),
            (xb - s * 0.050, av['y_sup'], av['z_hw']),
            (xb - s * 0.050, y_hws_t, av['z_hw']),
            (xb - s * 0.050, y_hws_t, z_oh_hw),
        ], 0.024, mats['red_insul'])

        build_butterfly_valve(f"{p}_drop_bfv_{idx}", (xb, y_chws_t, z_equip + 1.550), 'Z', mats['cast_iron'], mats['galv'], mats['blue_insul'], r_pipe=0.026)

    # 6. Dual 1000L Thermal Storage Tanks on Right (+X) End of Skid
    tk_front = build_buffer_vessel_1000l(f"{p}_tk_f", (1.680, -0.680, z_equip), mats)
    tk_rear  = build_buffer_vessel_1000l(f"{p}_tk_r", (1.680,  0.680, z_equip), mats)

    # Overhead hot water header tie-in to dual 1000L thermal storage vessels
    pipe_run(f"{p}_tk_f_sup", [
        (x_hdr_r, -0.140, z_oh_hw),
        (1.060, -0.140, z_oh_hw),
        (1.060, tk_front['cy'], tk_front['z_hw_sup']),
        (tk_front['x_noz'], tk_front['cy'], tk_front['z_hw_sup']),
    ], 0.036, mats['red_insul'])

    pipe_run(f"{p}_tk_r_sup", [
        (1.060, -0.140, z_oh_hw),
        (1.060,  0.140, z_oh_hw),
        (1.060, tk_rear['cy'], tk_rear['z_hw_sup']),
        (tk_rear['x_noz'], tk_rear['cy'], tk_rear['z_hw_sup']),
    ], 0.036, mats['red_insul'])

    pipe_run(f"{p}_tk_ret_common", [
        (tk_front['x_noz'], tk_front['cy'], tk_front['z_hw_ret']),
        (1.020, tk_front['cy'], tk_front['z_hw_ret']),
        (1.020, tk_rear['cy'], tk_rear['z_hw_ret']),
        (tk_rear['x_noz'], tk_rear['cy'], tk_rear['z_hw_ret']),
    ], 0.036, mats['blue_insul'])

    # 7. Master PLC Control Cabinet with Twin Doors, Touchscreen HMI & Beacon Tower
    plc_x, plc_y = 2.080, 0.0
    plc_w, plc_d, plc_h = 0.520, 0.860, 1.850
    # Plinth + cabinet body (facing +X / -Y diagonal visibility)
    std.box(f"{p}_plc_plinth", (plc_w + 0.02, plc_d + 0.02, 0.100), (plc_x, plc_y, z_equip + 0.050), mats['base_dark'], bev=0.004, seg=1)
    std.box(f"{p}_plc_body", (plc_w, plc_d, plc_h - 0.100), (plc_x, plc_y, z_equip + 0.100 + (plc_h - 0.100) * 0.5), mats['body'], bev=0.006, seg=1)
    std.box(f"{p}_plc_hood", (plc_w + 0.06, plc_d + 0.06, 0.035), (plc_x, plc_y, z_equip + plc_h + 0.015), mats['frame'], bev=0.004, seg=1)

    # Front (-Y) & Right (+X) HMI display, swing handles, ventilation louvres, and beacon stack
    std.box(f"{p}_plc_hmi_bezel", (0.280, 0.014, 0.200), (plc_x, plc_y - plc_d * 0.5 - 0.006, z_equip + 1.380), mats['frame'], bev=0.003, seg=1)
    std.box(f"{p}_plc_hmi_scr", (0.250, 0.016, 0.170), (plc_x, plc_y - plc_d * 0.5 - 0.008, z_equip + 1.380), mats['plc_screen'], bev=0.002, seg=1)
    std.box(f"{p}_plc_badge", (0.220, 0.010, 0.045), (plc_x, plc_y - plc_d * 0.5 - 0.006, z_equip + 1.620), mats['badge_red'], bev=0.001, seg=1)
    std.box(f"{p}_plc_estop", (0.048, 0.030, 0.048), (plc_x - 0.140, plc_y - plc_d * 0.5 - 0.012, z_equip + 1.120), mats['safety_yellow'], bev=0.003, seg=1)
    cyl_axis(f"{p}_plc_estop_btn", 0.018, 0.025, (plc_x - 0.140, plc_y - plc_d * 0.5 - 0.028, z_equip + 1.120), mats['badge_red'], axis='Y', verts=10, bev=0.002)

    # Side (+X) double doors seam + swing handles + filter louvres
    std.box(f"{p}_plc_seam", (0.008, 0.006, plc_h - 0.220), (plc_x + plc_w * 0.5 + 0.003, plc_y, z_equip + 0.980), mats['frame'], bev=0.001, seg=1)
    for sy in (-0.06, 0.06):
        std.box(f"{p}_plc_handle_{int(sy*100)}", (0.018, 0.024, 0.140), (plc_x + plc_w * 0.5 + 0.010, plc_y + sy, z_equip + 1.050), mats['base_dark'], bev=0.002, seg=1)
    for sy in (-0.24, 0.24):
        std.box(f"{p}_plc_louvre_{int(sy*100)}", (0.012, 0.220, 0.220), (plc_x + plc_w * 0.5 + 0.005, plc_y + sy, z_equip + 0.450), mats['frame'], bev=0.002, seg=1)

    # 3-tier industrial LED status beacon stack on top of PLC cabinet
    bx, by, bz = plc_x - 0.150, plc_y - 0.300, z_equip + plc_h + 0.032
    cyl_axis(f"{p}_beacon_pole", 0.012, 0.120, (bx, by, bz + 0.060), mats['galv'], axis='Z', verts=10, bev=0.001)
    cyl_axis(f"{p}_beacon_g", 0.028, 0.045, (bx, by, bz + 0.140), mats['led_green'], axis='Z', verts=12, bev=0.002)
    cyl_axis(f"{p}_beacon_y", 0.028, 0.045, (bx, by, bz + 0.185), mats['safety_yellow'], axis='Z', verts=12, bev=0.002)
    cyl_axis(f"{p}_beacon_r", 0.028, 0.045, (bx, by, bz + 0.230), mats['badge_red'], axis='Z', verts=12, bev=0.002)


# ═════════════════════════════════════════════════════════════════════════════
# MAIN ENTRYPOINT
# ═════════════════════════════════════════════════════════════════════════════
def main():
    std.reset()

    mats = {
        # AVITOR & Tank Enamels
        'body': std.mat("MAT_avitor_body", (0.87, 0.86, 0.83), rough=0.36, metal=0.18),
        'frame': std.mat("MAT_avitor_frame", (0.28, 0.30, 0.33), rough=0.40, metal=0.68),
        'base_dark': std.mat("MAT_avitor_base", (0.12, 0.13, 0.15), rough=0.48, metal=0.75),
        'cavity': std.mat("MAT_avitor_cavity", (0.03, 0.03, 0.04), rough=0.85, metal=0.10),
        'fan_blade': std.mat("MAT_avitor_fan", (0.10, 0.11, 0.13), rough=0.35, metal=0.30),
        'coil_dark': std.mat("MAT_avitor_coil", (0.18, 0.22, 0.26), rough=0.42, metal=0.78),
        'badge_red': std.mat("MAT_avitor_red", (0.76, 0.12, 0.12), rough=0.28, metal=0.12),
        'white_enamel': std.mat("MAT_white_enamel", (0.95, 0.95, 0.96), rough=0.22, metal=0.05),
        'tank_jacket': std.mat("MAT_tank_jacket", (0.82, 0.84, 0.86), rough=0.30, metal=0.42),

        # Structural Skids, Grating, Gantry & Plant Hardware
        'concrete': std.mat("MAT_concrete_curb", (0.60, 0.59, 0.56), rough=0.86, metal=0.0),
        'galv': std.mat("MAT_galv_steel", (0.68, 0.71, 0.74), rough=0.34, metal=0.86),
        'ss_manifold': std.mat("MAT_ss_manifold", (0.80, 0.82, 0.85), rough=0.22, metal=0.92),
        'gantry_steel': std.mat("MAT_gantry_steel", (0.22, 0.26, 0.30), rough=0.42, metal=0.78),
        'grating': std.mat("MAT_walkway_grating", (0.48, 0.51, 0.54), rough=0.45, metal=0.82),
        'safety_yellow': std.mat("MAT_safety_yellow", (0.92, 0.70, 0.06), rough=0.32, metal=0.15),
        'pump_blue': std.mat("MAT_pump_blue", (0.08, 0.30, 0.58), rough=0.30, metal=0.45),
        'cast_iron': std.mat("MAT_cast_iron", (0.16, 0.18, 0.20), rough=0.52, metal=0.80),
        'dark_steel': std.mat("MAT_dark_steel", (0.15, 0.16, 0.18), rough=0.45, metal=0.80),
        'neoprene': std.mat("MAT_neoprene", (0.06, 0.06, 0.07), rough=0.82, metal=0.02),
        'brass': std.mat("MAT_brass_fitting", (0.78, 0.58, 0.20), rough=0.26, metal=0.90),
        'red_insul': std.mat("MAT_red_insul", (0.78, 0.15, 0.14), rough=0.42, metal=0.08),
        'blue_insul': std.mat("MAT_blue_insul", (0.12, 0.34, 0.74), rough=0.42, metal=0.08),
        'gauge_dial': std.mat("MAT_gauge_dial", (0.95, 0.95, 0.93), rough=0.20, metal=0.02),
        'led_green': std.mat_emissive("MAT_led_green", (0.15, 0.92, 0.32), strength=3.0),
        'plc_screen': std.mat_emissive("MAT_plc_screen", (0.14, 0.62, 0.92), strength=2.2),
    }

    with std.variant("asm_avitor_bank", "duplex_10tr_hotel_array"):
        build_duplex_10tr_hotel_array(mats)

    with std.variant("asm_avitor_bank", "triplex_15tr_hospital_skid"):
        build_triplex_15tr_hospital_skid(mats)

    with std.variant("asm_avitor_bank", "quad_32tr_industrial_plant"):
        build_quad_32tr_industrial_plant(mats)

    out_dir = os.path.dirname(os.path.abspath(__file__))
    std.finish_and_Render(out_dir, "asm_avitor_bank", cam_dist_mult=1.95)


if __name__ == "__main__":
    main()
