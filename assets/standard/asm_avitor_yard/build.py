"""AVITOR Standard Kit: asm_avitor_yard (Tier 5 B2 System Assemblies, asset #116).
Drop-in pre-connected AVITOR exterior service yard system assemblies (combining AVITOR outdoor hydronic unit +
AVITOR hot water storage tank + concrete/steel equipment pad + architectural service door / screen +
full hydronic CHW/HW valve & piping manifold entering building wall sleeves).

Variants:
  1. standard_5tr_300l_yard: AVITOR 5 TR unit (990 x 460 x 1450 mm) + 300 L hot water tank (Ø620 x 1640 mm)
     on reinforced concrete equipment pad with waffle neoprene vibration pads, connected red (HW) and blue (CHW)
     insulated piping with brass isolation ball valves, dial pressure gauges, inline Y-strainer, weatherproof
     IP65 rotary electrical isolator switch, and louvred service door, entering building wall sleeves with
     firestop collars.
  2. compact_3tr_corner_nook: Compact AVITOR 3 TR unit (990 x 460 x 1100 mm) + 300 L hot water tank tucked
     into an L-shaped exterior masonry service yard corner with architectural dark-bronze acoustic louvred
     screen fence, hinged maintenance gate, and overhead galvanized Unistrut pipe bridge.
  3. heavy_8tr_500l_commercial_pad: High-capacity AVITOR 8 TR unit (1250 x 460 x 1820 mm) + 500 L hot water
     tank (Ø750 x 1740 mm) on hot-dip galvanized structural steel I-beam skid frame with twin cast-iron
     in-line circulation pumps, red diaphragm expansion vessel, butterfly valves, and flanged stainless
     manifold header entering plantroom wall.

Sources:
  - AVITOR 3 TR / 5 TR / 8 TR Outdoor Hydronic Unit Spec (`assets/standard/avitor/SPEC.md`).
  - AVITOR 300 L / 500 L Hot Water Storage Tank Spec (`assets/standard/hw_tank/SPEC.md`).
  - Mason Industries Vibration Isolation Plinth & Skid Standards (`assets/standard/equipment_pad/SPEC.md`).
  - BS EN 13030 / IAC Acoustics Louvred Service Doors & Acoustic Screens (`assets/standard/service_door/SPEC.md`).
  - ASHRAE HVAC Systems & Equipment Handbook (Hydronic Trim, Y-Strainers, Expansion Vessels, & Wall Sleeves).

Origin: (0, 0, 0) at ground/plinth bottom centre per variant. Front faces -Y. Metres, Z up.
Ports: PORT_chw_supply_1, PORT_chw_return_1, PORT_hw_supply_1, PORT_cold_in_1, PORT_drain_1, PORT_power_1.
Run: cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/asm_avitor_yard/build.py"
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

PI = math.pi
FONT = os.path.join(REPO, "film", "brand", "fonts", "Figtree-600.ttf")

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=16, bev=0.0015, seg=1, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, PI / 2, 0)
        elif axis == "Y":
            rot = (PI / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def port_empty(name, loc, direction, parent):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "SINGLE_ARROW"
    e.empty_display_size = 0.08
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent
    e.location = loc
    e.rotation_euler = (-Vector(direction)).to_track_quat("Z", "Y").to_euler()
    return e

def pipe_run(name, pts, r, mat, parent, bend=0.045, res=6):
    """Smooth filleted 3D pipe sweep using curve bevel (low triangle count, crisp long-radius elbows)."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        d1 = (b - a)
        d2 = (c - b)
        if d1.length < 1e-4 or d2.length < 1e-4:
            continue
        L1, L2 = d1.length, d2.length
        d1.normalize()
        d2.normalize()
        ang = d1.angle(d2) if (d1 - d2).length > 1e-5 else 0.0
        if ang < 1e-3:
            out.append(b)
            continue
        t = min(bend * math.tan(ang / 2), L1 * 0.46, L2 * 0.46)
        p0 = b - d1 * t
        p1 = b + d2 * t
        for k in range(res + 1):
            s = k / res
            out.append(p0 * (1 - s) ** 2 + b * 2 * s * (1 - s) + p1 * s * s)
    out.append(P[-1])
    return std.tube(name, [tuple(p) for p in out], r, mat=mat, parent=parent, res=8)

def ball_valve_and_gauge(name, loc, axis, is_hot, M, parent, with_gauge=True, with_strainer=False):
    """Builds a brass full-bore isolation ball valve with lever handle, optional dial pressure gauge, and Y-strainer."""
    x, y, z = loc
    # Brass valve body + hex unions
    cyl_axis(f"{name}_body", 0.025, 0.075, (x, y, z), M["brass"], parent, axis=axis, verts=16, bev=0.002)
    for sgn in (-1, 1):
        off = sgn * 0.042
        p_hex = (x + off, y, z) if axis == "X" else ((x, y + off, z) if axis == "Y" else (x, y, z + off))
        cyl_axis(f"{name}_hex_{sgn}", 0.029, 0.016, p_hex, M["brass"], parent, axis=axis, verts=6, bev=0.0015)
    # Valve stem + quarter-turn lever handle
    cyl_axis(f"{name}_stem", 0.007, 0.032, (x, y, z + 0.032), M["brass"], parent, axis="Z", verts=12)
    h_mat = M["valve_red"] if is_hot else M["valve_blue"]
    std.rbox(f"{name}_handle", (0.085, 0.016, 0.006), (x + 0.032, y, z + 0.048), mat=h_mat, parent=parent, bev=0.0015)

    if with_gauge:
        gx = x - 0.075 if axis == "X" else x
        gy = y - 0.075 if axis == "Y" else y
        gz = z
        cyl_axis(f"{name}_g_stem", 0.006, 0.035, (gx, gy, gz + 0.035), M["brass"], parent, axis="Z", verts=12)
        cyl_axis(f"{name}_g_case", 0.028, 0.018, (gx, gy - 0.006, gz + 0.068), M["stainless"], parent, axis="Y", verts=20, bev=0.002)
        cyl_axis(f"{name}_g_face", 0.023, 0.004, (gx, gy - 0.015, gz + 0.068), M["gauge_face"], parent, axis="Y", verts=20, bev=0.0005)
        std.rbox(f"{name}_g_needle", (0.002, 0.002, 0.018), (gx, gy - 0.017, gz + 0.072),
                 mat=M["valve_red"], parent=parent, rot=(0, math.radians(32), 0))

    if with_strainer:
        sx = x + 0.110 if axis == "X" else x
        sy = y + 0.110 if axis == "Y" else y
        sz = z
        cyl_axis(f"{name}_ystrainer_main", 0.027, 0.080, (sx, sy, sz), M["brass"], parent, axis=axis, verts=16, bev=0.002)
        cyl_axis(f"{name}_ystrainer_leg", 0.022, 0.065, (sx, sy, sz - 0.032), M["brass"], parent,
                 rot=(0, math.radians(42), 0) if axis == "X" else (math.radians(42), 0, 0), verts=14, bev=0.002)

# ---------------------------------------------------------------- Modular Sub-Asset Builders
def build_avitor_unit(parent, M, tr=5, loc=(0, 0, 0)):
    """Builds an authentic AVITOR 3 TR / 5 TR / 8 TR outdoor hydronic unit with exact SPEC dimensions & nozzles.
    Returns a dictionary of world-space nozzle port locations relative to `parent`.
    """
    specs = {
        3: dict(W=0.990, D=0.460, H=1.100, RG=0.190, FX=-0.095),
        5: dict(W=0.990, D=0.460, H=1.450, RG=0.236, FX=-0.115),
        8: dict(W=1.250, D=0.460, H=1.820, RG=0.300, FX=-0.135),
    }[tr]
    W, D, H, RG, FX = specs["W"], specs["D"], specs["H"], specs["RG"], specs["FX"]
    bx, by, bz = loc
    tag = f"avi_{tr}tr_{bx:.2f}"

    # 1. Galvanized Skid Rails & Neoprene Vibration Isolator Pads
    skid_h = 0.035
    for sy in (-D / 2 + 0.045, D / 2 - 0.045):
        for sx in (-W / 2 + 0.08, 0.0, W / 2 - 0.08):
            cyl_axis(f"{tag}_iso_{sy:.2f}_{sx:.2f}", 0.028, 0.012, (bx + sx, by + sy, bz + 0.006),
                     M["rubber"], parent, verts=16, bev=0.002)
        std.rbox(f"{tag}_skid_{sy:.2f}", (W - 0.02, 0.055, skid_h), (bx, by + sy, bz + 0.012 + skid_h / 2),
                 mat=M["galv"], parent=parent, bev=0.002)

    z_base = bz + 0.012 + skid_h
    h_cab = H - (0.012 + skid_h)
    z_mid = z_base + h_cab / 2.0

    # 2. Recessed Dark Plinth Pan + Main Powder-Coated Cabinet + Overhanging Lid
    std.rbox(f"{tag}_base_pan", (W - 0.016, D - 0.016, 0.036), (bx, by, z_base + 0.018),
             mat=M["dark"], parent=parent, bev=0.003)
    std.rbox(f"{tag}_cabinet", (W - 0.012, D - 0.012, h_cab - 0.066), (bx, by, z_base + 0.036 + (h_cab - 0.066) / 2),
             mat=M["coat"], parent=parent, bev=0.006)
    std.rbox(f"{tag}_lid", (W, D, 0.035), (bx, by, bz + H - 0.0175),
             mat=M["coat"], parent=parent, bev=0.008)

    # Horizontal seam at 0.45 H & vertical post lines
    z_seam = bz + 0.45 * H
    std.rbox(f"{tag}_seam", (W - 0.008, D - 0.008, 0.004), (bx, by, z_seam), mat=M["black"], parent=parent)

    # 3. Circular Slotted Fan Grille in Left Half of Front Face (FX shifted comfortably rightwards)
    fz = bz + 0.72 * H
    yf = by - D / 2 + 0.004
    cyl_axis(f"{tag}_fan_bezel", RG, 0.006, (bx + FX, yf, fz), M["grille"], parent, axis="Y", verts=40, bev=0.002)
    cyl_axis(f"{tag}_fan_cavity", RG - 0.016, 0.008, (bx + FX, yf + 0.003, fz), M["black"], parent, axis="Y", verts=40)
    n_rings = 5 if tr <= 5 else 6
    for rk in range(1, n_rings + 1):
        rr = 0.045 + rk * ((RG - 0.065) / n_rings)
        std.torus(f"{tag}_fan_ring_{rk}", rr, 0.0032, (bx + FX, yf - 0.002, fz),
                  mat=M["grille"], parent=parent, rot=(PI / 2, 0, 0), major=36, minor=6)
    cyl_axis(f"{tag}_fan_cap", 0.048, 0.007, (bx + FX, yf - 0.001, fz), M["grille"], parent, axis="Y", verts=24, bev=0.002)

    # 4. AVITOR Wordmark Plate (Top Right of Front Face) & Quarter-Turn Service Door Coin Latches
    std.rbox(f"{tag}_wordmark", (0.165, 0.003, 0.032), (bx + W / 2 - 0.165, yf - 0.001, bz + H - 0.115),
             mat=M["dark"], parent=parent, bev=0.001)
    for lx in (-0.25, 0.25):
        cyl_axis(f"{tag}_latch_{lx:.2f}", 0.014, 0.004, (bx + lx, yf - 0.001, z_seam - 0.065),
                 M["stainless"], parent, axis="Y", verts=16, bev=0.001)

    # 5. Rear Finned Condenser/Evaporator Air Coil & Wire Guard
    yb = by + D / 2 - 0.006
    std.rbox(f"{tag}_rear_coil", (W - 0.080, 0.036, bz + H - 0.050 - z_seam),
             (bx, yb - 0.022, (bz + H - 0.050 + z_seam) / 2), mat=M["fin"], parent=parent, bev=0.002)
    std.rbox(f"{tag}_rear_guard", (W - 0.060, 0.006, bz + H - 0.040 - z_seam),
             (bx, yb, (bz + H - 0.040 + z_seam) / 2), mat=M["coat"], parent=parent, bev=0.001)

    # 6. Left (-X) Side Hydronic Nozzles (CHW at 0.37 H, HW at 0.22 H)
    xl = bx - W / 2 + 0.006
    noz_defs = {
        "chw_return": (-0.135, 0.37 * H, M["pipe_blue"]),
        "chw_supply": (0.075, 0.37 * H, M["pipe_blue"]),
        "hw_return": (-0.055, 0.22 * H, M["pipe_red"]),
        "hw_supply": (0.075, 0.22 * H, M["pipe_red"]),
    }
    ports = {}
    for k_name, (ny_off, nz_off, band_mat) in noz_defs.items():
        ny = by + ny_off
        nz = bz + nz_off
        cyl_axis(f"{tag}_grommet_{k_name}", 0.028, 0.008, (xl, ny, nz), M["rubber"], parent, axis="X", verts=16, bev=0.001)
        cyl_axis(f"{tag}_stub_{k_name}", 0.018, 0.065, (xl - 0.032, ny, nz), M["galv"], parent, axis="X", verts=16, bev=0.001)
        cyl_axis(f"{tag}_band_{k_name}", 0.020, 0.018, (xl - 0.020, ny, nz), band_mat, parent, axis="X", verts=16, bev=0.001)
        cyl_axis(f"{tag}_union_{k_name}", 0.026, 0.022, (xl - 0.055, ny, nz), M["brass"], parent, axis="X", verts=6, bev=0.0015)
        ports[k_name] = Vector((xl - 0.068, ny, nz))

    ports["power"] = Vector((xl - 0.018, by + 0.120, z_seam + 0.120))
    ports["drain"] = Vector((bx + W / 2 - 0.080, yb - 0.040, z_base))
    return ports

def build_hw_tank_unit(parent, M, litres=300, loc=(0, 0, 0)):
    """Builds an authentic AVITOR 300 L (Ø620 x 1640 mm) or 500 L (Ø750 x 1740 mm) hot water storage tank.
    Returns dictionary of world-space nozzle coordinates relative to `parent`.
    """
    spec = {
        300: dict(R=0.310, H=1.640, leg=0.100),
        500: dict(R=0.375, H=1.740, leg=0.100),
    }[litres]
    R, H, leg = spec["R"], spec["H"], spec["leg"]
    tx, ty, tz = loc
    tag = f"tank_{litres}l_{tx:.2f}"

    # 1. Three Structural Steel Legs with Rubber Isolator Pads
    for k, a_deg in enumerate((60, 180, 300)):
        a = math.radians(a_deg)
        rl = R * 0.65
        lx, ly = tx + rl * math.sin(a), ty - rl * math.cos(a)
        cyl_axis(f"{tag}_foot_{k}", 0.028, 0.012, (lx, ly, tz + 0.006), M["rubber"], parent, verts=16, bev=0.002)
        std.rbox(f"{tag}_leg_{k}", (0.042, 0.042, leg + 0.04), (lx, ly, tz + 0.012 + (leg + 0.04) / 2),
                 mat=M["dark"], parent=parent, bev=0.003, rot=(0, 0, a))

    # 2. Insulated Cylindrical Jacket + Dark Graphite Domed Caps + Rolled Beads
    h_cyl = H - leg - 0.140
    z_cyl_bot = tz + leg + 0.060
    z_cyl_top = z_cyl_bot + h_cyl
    cyl_axis(f"{tag}_jacket", R, h_cyl, (tx, ty, z_cyl_bot + h_cyl / 2), M["coat"], parent, verts=28, bev=0.003)
    cyl_axis(f"{tag}_cap_top", R + 0.003, 0.095, (tx, ty, z_cyl_top + 0.035), M["dark"], parent, verts=28, bev=0.032, seg=3)
    cyl_axis(f"{tag}_cap_bot", R + 0.003, 0.080, (tx, ty, z_cyl_bot - 0.025), M["dark"], parent, verts=28, bev=0.026, seg=3)
    std.torus(f"{tag}_bead_top", R + 0.003, 0.004, (tx, ty, z_cyl_top - 0.012), mat=M["dark"], parent=parent, major=28, minor=6)
    std.torus(f"{tag}_bead_bot", R + 0.003, 0.004, (tx, ty, z_cyl_bot + 0.012), mat=M["dark"], parent=parent, major=28, minor=6)

    # 3. Bold Red Hot-Water Band & Combined T/P Dial Gauge on Front (-Y)
    z_band = z_cyl_bot + 0.72 * h_cyl
    cyl_axis(f"{tag}_red_band", R + 0.002, 0.105, (tx, ty, z_band), M["tank_red"], parent, verts=28, bev=0.002)
    std.rbox(f"{tag}_wordmark", (0.22, 0.003, 0.038), (tx, ty - R - 0.002, z_band + 0.14), mat=M["dark"], parent=parent, bev=0.001)

    zg = z_band - 0.18
    cyl_axis(f"{tag}_gauge_case", 0.048, 0.026, (tx, ty - R - 0.022, zg), M["stainless"], parent, axis="Y", verts=24, bev=0.003)
    cyl_axis(f"{tag}_gauge_face", 0.041, 0.004, (tx, ty - R - 0.035, zg), M["gauge_face"], parent, axis="Y", verts=24, bev=0.0005)
    std.rbox(f"{tag}_gauge_needle", (0.002, 0.002, 0.032), (tx, ty - R - 0.038, zg + 0.006),
             mat=M["valve_red"], parent=parent, rot=(0, math.radians(-28), 0))

    # 4. Top Hot Water Supply Outlet Boss & Side Return / Cold-In Nozzles (facing +X towards AVITOR)
    z_top_boss = tz + H
    cyl_axis(f"{tag}_top_boss", 0.045, 0.020, (tx, ty, z_top_boss - 0.005), M["dark"], parent, verts=24, bev=0.003)
    cyl_axis(f"{tag}_top_nipple", 0.018, 0.075, (tx, ty, z_top_boss + 0.035), M["stainless"], parent, verts=16, bev=0.001)
    cyl_axis(f"{tag}_top_union", 0.026, 0.024, (tx, ty, z_top_boss + 0.065), M["brass"], parent, verts=6, bev=0.0015)

    # T&P safety relief valve & copper blow-down pipe on rear-left
    cyl_axis(f"{tag}_tp_valve", 0.018, 0.065, (tx - 0.14, ty, z_top_boss + 0.025), M["brass"], parent, verts=16, bev=0.002)
    pipe_run(f"{tag}_tp_blowdown", [(tx - 0.14, ty, z_top_boss + 0.040), (tx - R - 0.040, ty, z_top_boss + 0.040),
                                    (tx - R - 0.040, ty, tz + 0.220)], 0.008, M["copper"], parent, bend=0.025)

    # Side nozzles pointing toward +X (so they connect cleanly to AVITOR on the right or header)
    z_hw_ret = z_cyl_bot + 0.60 * h_cyl
    z_hw_sup_in = z_cyl_bot + 0.36 * h_cyl
    z_cold_in = z_cyl_bot + 0.14 * h_cyl
    for n_nm, nz, b_mat in (("hw_supply_in", z_hw_sup_in, M["pipe_red"]),
                            ("hw_return_out", z_hw_ret, M["pipe_red"]),
                            ("cold_in", z_cold_in, M["pipe_blue"])):
        cyl_axis(f"{tag}_noz_{n_nm}", 0.018, 0.070, (tx + R + 0.030, ty, nz), M["stainless"], parent, axis="X", verts=16, bev=0.001)
        cyl_axis(f"{tag}_union_{n_nm}", 0.026, 0.022, (tx + R + 0.055, ty, nz), M["brass"], parent, axis="X", verts=6, bev=0.0015)
        cyl_axis(f"{tag}_band_{n_nm}", 0.020, 0.016, (tx + R + 0.018, ty, nz), b_mat, parent, axis="X", verts=16, bev=0.001)

    return dict(
        top_out=Vector((tx, ty, z_top_boss + 0.080)),
        hw_supply_in=Vector((tx + R + 0.068, ty, z_hw_sup_in)),
        hw_return_out=Vector((tx + R + 0.068, ty, z_hw_ret)),
        cold_in=Vector((tx + R + 0.068, ty, z_cold_in)),
    )

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    return dict(
        coat=std.M("powder_coat"),
        dark=std.M("powder_coat_dark"),
        grille=std._principled("ay_avitor_grille", S("#CFCCC4"), rough=0.38, noise=0.05),
        fin=std.M("aluminium_fin"),
        galv=std.M("galvanized"),
        stainless=std.M("stainless"),
        brass=std.M("brass"),
        copper=std.M("copper"),
        rubber=std.M("rubber"),
        black=std.M("black_plastic"),
        pipe_blue=std.M("jacket_blue"),
        pipe_red=std.M("jacket_red"),
        drain_grey=std.M("upvc_grey"),
        tank_red=std._principled("ay_tank_red", S("#B5121B"), rough=0.36, noise=0.05),
        valve_red=std._principled("ay_valve_red", S("#C62828"), rough=0.34, noise=0.04),
        valve_blue=std._principled("ay_valve_blue", S("#1565C0"), rough=0.34, noise=0.04),
        gauge_face=std._principled("ay_gauge_face", S("#F5F4EF"), rough=0.30, noise=0.02),
        concrete_pad=std._principled("ay_concrete_pad", S("#8A8882"), rough=0.80, noise=0.15, bump=0.07),
        wall_plaster=std._principled("ay_wall_plaster", S("#DEDAD0"), rough=0.72, noise=0.10, bump=0.05),
        wall_masonry=std._principled("ay_wall_masonry", S("#787570"), rough=0.82, noise=0.16, bump=0.09),
        gravel=std._principled("ay_pea_gravel", S("#9A958E"), rough=0.88, noise=0.22, bump=0.18),
        louvre_bronze=std._principled("ay_louvre_bronze", S("#363330"), rough=0.36, metal=0.65, noise=0.05),
        pump_cast=std._principled("ay_pump_cast", S("#2E3B46"), rough=0.42, metal=0.50, noise=0.08),
        vessel_red=std._principled("ay_expansion_red", S("#B71C1C"), rough=0.32, coat=0.25, noise=0.04),
        isolator_yellow=std._principled("ay_isolator_yellow", S("#F5B800"), rough=0.35, noise=0.03),
    )

# ---------------------------------------------------------------- Variant 1: standard_5tr_300l_yard
def build_standard_5tr_yard(cx, M):
    """Variant 1: AVITOR 5 TR unit + 300 L hot water tank on reinforced concrete equipment pad with
    neoprene vibration pads, connected red/blue insulated piping with isolation ball valves, pressure gauges,
    inline Y-strainer, weatherproof electrical isolator switch, and service door entering building wall sleeves.
    """
    root = std.root("asm_avitor_yard__standard_5tr_300l_yard", loc=(cx, 0, 0))

    # 1. Pea-Gravel Yard Surround & Reinforced Concrete Equipment Pad (2.80 m W x 1.35 m D x 0.16 m H)
    std.rbox("yard_gravel_border", (3.10, 1.55, 0.05), (0, -0.05, 0.025), mat=M["gravel"], parent=root, bev=0.003)
    w_pad, d_pad, h_pad = 2.80, 1.25, 0.16
    std.rbox("yard_concrete_plinth", (w_pad, d_pad, h_pad), (0, -0.08, h_pad / 2),
             mat=M["concrete_pad"], parent=root, bev=0.008)

    # Rear Building Plantroom Exterior Wall Backdrop (at y = +0.52 m, thickness 0.18 m, height 2.35 m)
    y_wall = 0.52
    h_wall = 2.35
    std.rbox("building_rear_wall", (3.00, 0.18, h_wall), (0, y_wall + 0.09, h_wall / 2),
             mat=M["wall_plaster"], parent=root, bev=0.005)
    std.rbox("building_wall_plinth_skirt", (3.02, 0.20, 0.24), (0, y_wall + 0.09, 0.12),
             mat=M["wall_masonry"], parent=root, bev=0.004)

    # 2. Integrated Louvred Steel Service Door on Right Side of Rear Wall (x = +1.02 m)
    dx_door = 1.02
    std.rbox("service_door_frame", (0.78, 0.21, 2.08), (dx_door, y_wall + 0.09, 1.04),
             mat=M["dark"], parent=root, bev=0.003)
    std.rbox("service_door_leaf", (0.70, 0.05, 2.00), (dx_door, y_wall - 0.005, 1.02),
             mat=M["galv"], parent=root, bev=0.002)
    for lk in range(22):
        zl = 0.28 + lk * 0.072
        std.rbox(f"service_door_louvre_{lk}", (0.56, 0.025, 0.028), (dx_door, y_wall - 0.022, zl),
                 mat=M["galv"], parent=root, rot=(math.radians(32), 0, 0), bev=0.001)
    cyl_axis("service_door_handle", 0.010, 0.11, (dx_door - 0.26, y_wall - 0.045, 1.02),
             M["stainless"], root, axis="X", verts=12)

    # 3. Waffle Neoprene Vibration Isolation Pads on Concrete Plinth
    z_pad_top = h_pad
    for wx in (-0.32, 0.42):
        for wy in (-0.28, 0.12):
            std.rbox(f"waffle_pad_{wx:.2f}_{wy:.2f}", (0.11, 0.11, 0.020), (wx, wy, z_pad_top + 0.010),
                     mat=M["rubber"], parent=root, bev=0.002)

    # 4. Place AVITOR 5 TR Unit (center-right at x = +0.05 m) & 300 L Hot Water Tank (left at x = -0.96 m)
    z_equip = z_pad_top + 0.020
    avi_ports = build_avitor_unit(root, M, tr=5, loc=(0.05, -0.08, z_equip))
    tank_ports = build_hw_tank_unit(root, M, litres=300, loc=(-0.96, -0.08, z_pad_top))

    # 5. Pre-Connected Insulated Hydronic Piping (HW Loop between AVITOR & Tank + CHW/HW Entering Building Wall Sleeves)
    # A. Hot Water Supply from AVITOR (hw_supply) -> Isolation Valve + Gauge -> Tank (hw_supply_in)
    p_hw_s0 = avi_ports["hw_supply"]
    p_hw_s1 = tank_ports["hw_supply_in"]
    xm_hws = 0.5 * (p_hw_s0.x + p_hw_s1.x)
    pipe_run("pipe_hw_avi_to_tank_sup", [
        p_hw_s0,
        (xm_hws, p_hw_s0.y, p_hw_s0.z),
        (xm_hws, p_hw_s1.y, p_hw_s1.z),
        p_hw_s1,
    ], 0.022, M["pipe_red"], root, bend=0.045)
    ball_valve_and_gauge("val_hw_sup", (p_hw_s0.x - 0.12, p_hw_s0.y, p_hw_s0.z), "X", True, M, root, with_gauge=True)

    # B. Hot Water Return from Tank (hw_return_out) -> Y-Strainer + Valve -> AVITOR (hw_return)
    p_hw_r0 = tank_ports["hw_return_out"]
    p_hw_r1 = avi_ports["hw_return"]
    xm_hwr = 0.5 * (p_hw_r0.x + p_hw_r1.x) - 0.06
    pipe_run("pipe_hw_tank_to_avi_ret", [
        p_hw_r0,
        (xm_hwr, p_hw_r0.y, p_hw_r0.z),
        (xm_hwr, p_hw_r1.y, p_hw_r1.z),
        p_hw_r1,
    ], 0.022, M["pipe_red"], root, bend=0.045)
    ball_valve_and_gauge("val_hw_ret", (p_hw_r0.x + 0.11, p_hw_r0.y, p_hw_r0.z), "X", True, M, root,
                         with_gauge=False, with_strainer=True)

    # C. Hot Water Building Supply from Tank Top Boss -> High-Level Insulated Run into Building Wall Sleeve
    p_top = tank_ports["top_out"]
    z_top_run = p_top.z + 0.11
    pipe_run("pipe_hw_building_supply", [
        p_top,
        (p_top.x, p_top.y, z_top_run),
        (p_top.x, y_wall, z_top_run),
    ], 0.024, M["pipe_red"], root, bend=0.05)
    cyl_axis("sleeve_hw_building_sup", 0.042, 0.040, (p_top.x, y_wall - 0.005, z_top_run),
             M["valve_red"], root, axis="Y", verts=20, bev=0.002)

    # D. Cold Water Makeup Feed from Building Wall Sleeve -> Tank Cold Inlet
    p_cold = tank_ports["cold_in"]
    pipe_run("pipe_cold_makeup", [
        (p_cold.x + 0.08, y_wall, p_cold.z),
        (p_cold.x + 0.08, p_cold.y, p_cold.z),
        p_cold,
    ], 0.020, M["pipe_blue"], root, bend=0.04)
    cyl_axis("sleeve_cold_makeup", 0.038, 0.040, (p_cold.x + 0.08, y_wall - 0.005, p_cold.z),
             M["valve_red"], root, axis="Y", verts=20, bev=0.002)

    # E. Chilled Water Supply & Return from AVITOR -> Valve + Gauge + Y-Strainer -> Rear Building Wall Sleeves
    p_chws = avi_ports["chw_supply"]
    p_chwr = avi_ports["chw_return"]
    x_chw_turn = -0.52
    pipe_run("pipe_chw_supply_wall", [
        p_chws,
        (x_chw_turn, p_chws.y, p_chws.z),
        (x_chw_turn, p_chws.y, p_chws.z + 0.28),
        (x_chw_turn, y_wall, p_chws.z + 0.28),
    ], 0.026, M["pipe_blue"], root, bend=0.05)
    ball_valve_and_gauge("val_chw_sup", (x_chw_turn, 0.16, p_chws.z + 0.28), "Y", False, M, root, with_gauge=True)
    cyl_axis("sleeve_chw_sup", 0.044, 0.040, (x_chw_turn, y_wall - 0.005, p_chws.z + 0.28),
             M["valve_red"], root, axis="Y", verts=20, bev=0.002)

    x_chwr_turn = -0.38
    pipe_run("pipe_chw_return_wall", [
        p_chwr,
        (x_chwr_turn, p_chwr.y, p_chwr.z),
        (x_chwr_turn, p_chwr.y, p_chwr.z + 0.42),
        (x_chwr_turn, y_wall, p_chwr.z + 0.42),
    ], 0.026, M["pipe_blue"], root, bend=0.05)
    ball_valve_and_gauge("val_chw_ret", (x_chwr_turn, 0.16, p_chwr.z + 0.42), "Y", False, M, root,
                         with_gauge=True, with_strainer=True)
    cyl_axis("sleeve_chw_ret", 0.044, 0.040, (x_chwr_turn, y_wall - 0.005, p_chwr.z + 0.42),
             M["valve_red"], root, axis="Y", verts=20, bev=0.002)

    # 6. Weatherproof IP65 Electrical Rotary Isolator Switch on Rear Wall & Liquid-Tight Conduit to AVITOR
    ix, iz = 0.48, 1.38
    std.rbox("elec_isolator_box", (0.14, 0.095, 0.19), (ix, y_wall - 0.045, iz),
             mat=M["isolator_yellow"], parent=root, bev=0.004)
    cyl_axis("elec_rotary_knob", 0.026, 0.022, (ix, y_wall - 0.10, iz), M["valve_red"], root, axis="Y", verts=16, bev=0.002)
    p_pwr = avi_ports["power"]
    pipe_run("elec_conduit_feed", [
        (ix, y_wall - 0.045, iz - 0.095),
        (ix, y_wall - 0.045, p_pwr.z),
        (p_pwr.x, y_wall - 0.045, p_pwr.z),
        p_pwr,
    ], 0.012, M["galv"], root, bend=0.035)

    # Standardized Port Empties at building wall sleeve departures
    port_empty("PORT_chw_supply_1", (x_chw_turn, y_wall, p_chws.z + 0.28), (0, 1, 0), root)
    port_empty("PORT_chw_return_1", (x_chwr_turn, y_wall, p_chwr.z + 0.42), (0, 1, 0), root)
    port_empty("PORT_hw_supply_1", (p_top.x, y_wall, z_top_run), (0, 1, 0), root)
    port_empty("PORT_cold_in_1", (p_cold.x + 0.08, y_wall, p_cold.z), (0, 1, 0), root)
    port_empty("PORT_power_1", (ix, y_wall, iz), (0, 1, 0), root)

    return root

# ---------------------------------------------------------------- Variant 2: compact_3tr_corner_nook
def build_compact_3tr_nook(cx, M):
    """Variant 2: Compact AVITOR 3 TR unit + 300 L tank tucked into an L-shaped exterior masonry
    service yard corner with acoustic louvred screen fence and galvanized pipe bridge.
    """
    root = std.root("asm_avitor_yard__compact_3tr_corner_nook", loc=(cx, 0, 0))

    # 1. Concrete Corner Pad & L-Shaped Exterior Masonry Corner Walls (Rear Wall at +Y, Left Wall at -X)
    w_nook, d_nook, h_pad = 2.35, 1.45, 0.14
    std.rbox("nook_concrete_pad", (w_nook, d_nook, h_pad), (0, 0, h_pad / 2),
             mat=M["concrete_pad"], parent=root, bev=0.006)

    h_wall = 2.25
    th_w = 0.16
    # Rear masonry wall (+Y = +0.64 m)
    y_back = d_nook / 2 - th_w / 2
    std.rbox("nook_wall_rear", (w_nook, th_w, h_wall), (0, y_back, h_pad + h_wall / 2),
             mat=M["wall_masonry"], parent=root, bev=0.005)
    # Left L-corner return masonry wall (-X = -1.095 m)
    x_left = -w_nook / 2 + th_w / 2
    std.rbox("nook_wall_left", (th_w, d_nook - th_w, h_wall), (x_left, -th_w / 2, h_pad + h_wall / 2),
             mat=M["wall_masonry"], parent=root, bev=0.005)
    # Concrete wall coping caps
    std.rbox("nook_coping_rear", (w_nook + 0.04, th_w + 0.04, 0.045), (0, y_back, h_pad + h_wall + 0.02),
             mat=M["concrete_pad"], parent=root, bev=0.004)
    std.rbox("nook_coping_left", (th_w + 0.04, d_nook - th_w + 0.04, 0.045), (x_left, -th_w / 2, h_pad + h_wall + 0.02),
             mat=M["concrete_pad"], parent=root, bev=0.004)

    # 2. Architectural Acoustic Louvred Screen Fence on Right (+X) and Front-Left Perimeter
    # Right side screen fence (+X = +1.12 m) + Front partial acoustic screen with open view of 3 TR unit
    h_fence = 1.85
    for px, py in ((-1.02, -0.66), (-0.22, -0.66), (1.10, -0.66), (1.10, 0.52)):
        std.rbox(f"nook_fence_post_{px:.2f}_{py:.2f}", (0.055, 0.055, h_fence),
                 (px, py, h_pad + h_fence / 2), mat=M["louvre_bronze"], parent=root, bev=0.002)
    # Right side acoustic louvre blades
    for lk in range(18):
        zl = h_pad + 0.16 + lk * 0.090
        std.rbox(f"nook_louvre_right_{lk}", (0.065, 1.14, 0.018), (1.10, -0.07, zl),
                 mat=M["louvre_bronze"], parent=root, rot=(0, math.radians(28), 0), bev=0.001)
        # Front-left screen panel in front of tank (with hinged gate gap on right for 3 TR fan airflow)
        std.rbox(f"nook_louvre_front_{lk}", (0.76, 0.065, 0.018), (-0.62, -0.66, zl),
                 mat=M["louvre_bronze"], parent=root, rot=(math.radians(28), 0, 0), bev=0.001)

    # 3. AVITOR 3 TR Unit (Right at x = +0.42 m) & 300 L Tank (Tucked into Left Corner at x = -0.56 m)
    avi_ports = build_avitor_unit(root, M, tr=3, loc=(0.42, -0.05, h_pad))
    tank_ports = build_hw_tank_unit(root, M, litres=300, loc=(-0.56, 0.06, h_pad))

    # 4. Galvanized Structural Unistrut Overhead Pipe Bridge spanning across the Nook (z = 1.52 m)
    z_bridge = h_pad + 1.48
    std.rbox("nook_pipe_bridge_beam", (1.65, 0.045, 0.045), (-0.12, 0.26, z_bridge),
             mat=M["galv"], parent=root, bev=0.002)
    for sx in (-0.88, 0.58):
        std.rbox(f"nook_bridge_post_{sx:.2f}", (0.045, 0.045, z_bridge - h_pad),
                 (sx, 0.26, h_pad + (z_bridge - h_pad) / 2), mat=M["galv"], parent=root, bev=0.002)
        # Wall bracket tie to rear masonry wall
        std.rbox(f"nook_bridge_wall_tie_{sx:.2f}", (0.045, y_back - 0.26, 0.045),
                 (sx, 0.5 * (y_back + 0.26), z_bridge), mat=M["galv"], parent=root, bev=0.002)

    # 5. Hydronic Piping Routed via the Galvanized Pipe Bridge into Rear Masonry Wall Sleeves
    p_chws = avi_ports["chw_supply"]
    p_chwr = avi_ports["chw_return"]
    pipe_run("nook_chw_sup", [
        p_chws,
        (-0.15, p_chws.y, p_chws.z),
        (-0.15, 0.22, z_bridge + 0.045),
        (-0.15, y_back - th_w / 2, z_bridge + 0.045),
    ], 0.024, M["pipe_blue"], root, bend=0.045)
    ball_valve_and_gauge("nook_val_chws", (-0.15, 0.02, p_chws.z), "Z", False, M, root, with_gauge=False)

    pipe_run("nook_chw_ret", [
        p_chwr,
        (-0.02, p_chwr.y, p_chwr.z),
        (-0.02, 0.30, z_bridge + 0.045),
        (-0.02, y_back - th_w / 2, z_bridge + 0.045),
    ], 0.024, M["pipe_blue"], root, bend=0.045)

    p_hws0 = avi_ports["hw_supply"]
    p_hws1 = tank_ports["hw_supply_in"]
    pipe_run("nook_hw_sup", [
        p_hws0,
        (-0.12, p_hws0.y, p_hws0.z),
        (-0.12, p_hws1.y, p_hws1.z),
        p_hws1,
    ], 0.020, M["pipe_red"], root, bend=0.04)

    p_hwr0 = tank_ports["hw_return_out"]
    p_hwr1 = avi_ports["hw_return"]
    pipe_run("nook_hw_ret", [
        p_hwr0,
        (-0.06, p_hwr0.y, p_hwr0.z),
        (-0.06, p_hwr1.y, p_hwr1.z),
        p_hwr1,
    ], 0.020, M["pipe_red"], root, bend=0.04)

    p_top = tank_ports["top_out"]
    pipe_run("nook_hw_building_out", [
        p_top,
        (p_top.x, p_top.y, p_top.z + 0.09),
        (p_top.x, y_back - th_w / 2, p_top.z + 0.09),
    ], 0.022, M["pipe_red"], root, bend=0.045)

    return root

# ---------------------------------------------------------------- Variant 3: heavy_8tr_500l_commercial_pad
def build_heavy_8tr_commercial(cx, M):
    """Variant 3: High-capacity AVITOR 8 TR unit (1250 x 460 x 1820 mm) + 500 L hot water tank (Ø750 x 1740 mm)
    on steel I-beam skid frame with twin circulation pumps, expansion vessel, and flanged manifold header
    entering plant wall.
    """
    root = std.root("asm_avitor_yard__heavy_8tr_500l_commercial_pad", loc=(cx, 0, 0))

    # 1. Heavy Structural Steel I-Beam / Wide-Flange Skid Frame (3.20 m W x 1.35 m D x 0.22 m H)
    w_skid, d_skid = 3.20, 1.35
    h_ped = 0.08
    h_beam = 0.14
    z_skid_top = h_ped + h_beam

    # 6 Concrete Pedestal Pads with Seismic Restrained Mounts
    for px in (-1.40, 0.0, 1.40):
        for py in (-0.52, 0.42):
            std.rbox(f"comm_ped_{px:.2f}_{py:.2f}", (0.22, 0.22, h_ped), (px, py, h_ped / 2),
                     mat=M["concrete_pad"], parent=root, bev=0.004)
            std.rbox(f"comm_seismic_mount_{px:.2f}_{py:.2f}", (0.14, 0.14, 0.024), (px, py, h_ped + 0.012),
                     mat=M["valve_red"], parent=root, bev=0.002)

    # Longitudinal Wide-Flange I-Beams (along X at y = -0.52 and y = +0.42)
    z_bm = h_ped + h_beam / 2
    for by in (-0.52, 0.42):
        std.rbox(f"comm_ibeam_top_{by:.2f}", (w_skid, 0.12, 0.012), (0, by, h_ped + h_beam - 0.006),
                 mat=M["galv"], parent=root, bev=0.0015)
        std.rbox(f"comm_ibeam_bot_{by:.2f}", (w_skid, 0.12, 0.012), (0, by, h_ped + 0.006),
                 mat=M["galv"], parent=root, bev=0.0015)
        std.rbox(f"comm_ibeam_web_{by:.2f}", (w_skid, 0.010, h_beam - 0.024), (0, by, z_bm),
                 mat=M["galv"], parent=root, bev=0.001)

    # Transverse Cross-Channels supporting AVITOR 8 TR, Pumps, Expansion Vessel & 500 L Tank
    for tx in (-1.45, -0.82, -0.22, 0.35, 0.92, 1.45):
        std.rbox(f"comm_cross_beam_{tx:.2f}", (0.08, 0.94, h_beam - 0.01), (tx, -0.05, z_bm),
                 mat=M["galv"], parent=root, bev=0.002)

    # Rear Plantroom Wall Segment with Flanged Pipe Penetration Plate (at y = +0.62 m)
    y_plant = 0.62
    std.rbox("comm_plant_wall", (3.20, 0.18, 2.45), (0, y_plant + 0.09, 1.225),
             mat=M["wall_masonry"], parent=root, bev=0.005)
    std.rbox("comm_penetration_esc_plate", (1.25, 0.016, 0.65), (-0.05, y_plant - 0.005, 1.32),
             mat=M["galv"], parent=root, bev=0.003)

    # 2. AVITOR 8 TR Unit (Right at x = +0.85 m) & 500 L Hot Water Tank (Left at x = -1.08 m)
    avi_ports = build_avitor_unit(root, M, tr=8, loc=(0.85, -0.08, z_skid_top))
    tank_ports = build_hw_tank_unit(root, M, litres=500, loc=(-1.08, -0.08, z_skid_top))

    # 3. Twin Duty/Standby Flanged Cast-Iron Circulation Pumps (in central bay x = -0.25 and +0.02)
    for pk, px_p in enumerate((-0.28, -0.02)):
        py_p = -0.18
        # Pump mounting plinth block on skid
        std.rbox(f"comm_pump_base_{pk}", (0.18, 0.22, 0.08), (px_p, py_p, z_skid_top + 0.04),
                 mat=M["dark"], parent=root, bev=0.003)
        zp_vol = z_skid_top + 0.16
        # Cast iron volute + vertical motor + cooling fins + terminal box
        cyl_axis(f"comm_pump_volute_{pk}", 0.068, 0.12, (px_p, py_p, zp_vol), M["pump_cast"], root, verts=24, bev=0.004)
        cyl_axis(f"comm_pump_motor_{pk}", 0.058, 0.24, (px_p, py_p, zp_vol + 0.18), M["pump_cast"], root, verts=24, bev=0.004)
        cyl_axis(f"comm_pump_cowl_{pk}", 0.062, 0.04, (px_p, py_p, zp_vol + 0.31), M["dark"], root, verts=24, bev=0.003)
        # Suction & discharge risers into overhead manifold
        pipe_run(f"comm_pump_riser_{pk}", [(px_p, py_p, zp_vol), (px_p, 0.28, zp_vol), (px_p, 0.28, 1.18)],
                 0.024, M["stainless"], root, bend=0.04)

    # 4. Red Diaphragm Hydronic Expansion Vessel (Ø380 x 680 mm H) on Tripod Stand (at x = -0.46, y = +0.20)
    ex, ey = -0.48, 0.18
    cyl_axis("comm_exp_vessel_body", 0.185, 0.64, (ex, ey, z_skid_top + 0.44), M["vessel_red"], root, verts=32, bev=0.08, seg=4)
    std.torus("comm_exp_vessel_weld_seam", 0.186, 0.006, (ex, ey, z_skid_top + 0.44),
              mat=M["vessel_red"], parent=root, major=32, minor=8)
    for lk in range(3):
        la = 2 * PI * lk / 3
        std.rbox(f"comm_exp_leg_{lk}", (0.025, 0.025, 0.22),
                 (ex + 0.14 * math.cos(la), ey + 0.14 * math.sin(la), z_skid_top + 0.11),
                 mat=M["dark"], parent=root, bev=0.002)

    # 5. Flanged Stainless Steel Manifold Header (CHW & HW Headers) Entering Rear Plant Wall
    # Horizontal stainless steel DN80 headers at z = 1.18 m and z = 1.46 m across central bay
    for hk, (zh, h_mat, b_mat) in enumerate(((1.18, M["pipe_blue"], M["valve_blue"]),
                                             (1.46, M["pipe_red"], M["valve_red"]))):
        cyl_axis(f"comm_manifold_header_{hk}", 0.044, 0.92, (-0.12, 0.28, zh), M["stainless"], root, axis="X", verts=24, bev=0.003)
        # Flanged branch take-off into plantroom wall with wafer butterfly valve
        for bx_f in (-0.36, 0.12):
            pipe_run(f"comm_header_wall_branch_{hk}_{bx_f:.2f}",
                     [(bx_f, 0.28, zh), (bx_f, y_plant, zh)], 0.034, h_mat, root, bend=0.04)
            # Bolted PN16 flanges + butterfly valve lever
            cyl_axis(f"comm_flange_a_{hk}_{bx_f:.2f}", 0.062, 0.018, (bx_f, 0.42, zh), M["galv"], root, axis="Y", verts=20, bev=0.002)
            cyl_axis(f"comm_flange_b_{hk}_{bx_f:.2f}", 0.062, 0.018, (bx_f, 0.46, zh), M["galv"], root, axis="Y", verts=20, bev=0.002)
            std.rbox(f"comm_bfly_handle_{hk}_{bx_f:.2f}", (0.14, 0.018, 0.012),
                     (bx_f + 0.06, 0.44, zh + 0.065), mat=b_mat, parent=root, bev=0.002)

    # Connect AVITOR 8 TR CHW & HW nozzles to the Manifold Headers & 500 L Tank
    p_chws = avi_ports["chw_supply"]
    p_chwr = avi_ports["chw_return"]
    pipe_run("comm_avi_to_chw_hdr", [
        p_chws, (0.08, p_chws.y, p_chws.z), (0.08, 0.28, 1.18),
    ], 0.028, M["pipe_blue"], root, bend=0.05)
    pipe_run("comm_avi_to_chwr_hdr", [
        p_chwr, (-0.15, p_chwr.y, p_chwr.z), (-0.15, -0.18, p_chwr.z),
    ], 0.028, M["pipe_blue"], root, bend=0.05)

    p_hws = avi_ports["hw_supply"]
    p_hwr = avi_ports["hw_return"]
    pipe_run("comm_avi_to_hw_tank", [
        p_hws, (-0.10, p_hws.y, p_hws.z), (-0.10, tank_ports["hw_supply_in"].y, tank_ports["hw_supply_in"].z),
        tank_ports["hw_supply_in"],
    ], 0.025, M["pipe_red"], root, bend=0.05)
    pipe_run("comm_tank_to_avi_ret", [
        tank_ports["hw_return_out"], (-0.22, tank_ports["hw_return_out"].y, tank_ports["hw_return_out"].z),
        (-0.22, p_hwr.y, p_hwr.z), p_hwr,
    ], 0.025, M["pipe_red"], root, bend=0.05)
    pipe_run("comm_tank_top_to_hdr", [
        tank_ports["top_out"], (tank_ports["top_out"].x, tank_ports["top_out"].y, 2.02),
        (-0.48, 0.28, 2.02), (-0.48, 0.28, 1.46),
    ], 0.028, M["pipe_red"], root, bend=0.05)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building asm_avitor_yard (3 variants)...")
    r_std   = build_standard_5tr_yard(-3.60, M)
    r_nook  = build_compact_3tr_nook(0.00, M)
    r_heavy = build_heavy_8tr_commercial(3.60, M)
    roots = [r_std, r_nook, r_heavy]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total asm_avitor_yard tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("asm_avitor_yard", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.08)
    elapsed = time.time() - t0
    print(f"FINISHED asm_avitor_yard: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
