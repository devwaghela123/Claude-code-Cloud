"""AVITOR Standard Kit: floor_heating (Film 01 Residential Support pack, asset #78).
Architectural Cutaway Floor Sections Showing Hydronic Radiant Underfloor Heating/Cooling Powered by AVITOR.

Variants:
  - serpentine_pex_screed_cutaway: Stepped multi-layer cutaway (~1600 x 1600 x 220 mm) showing structural concrete slab
                                   base, silver foil-faced EPS castellated insulation dimple board, continuous red/orange
                                   cross-linked PEX-a heating pipe (Ø16 mm at 150 mm spacing) in serpentine loop,
                                   cementitious thermal screed layer, and engineered oak parquet top flooring.
  - counterflow_spiral_tile_manifold: Counterflow (bifilar/snail) spiral PEX pipe layout (~1600 x 1600 x 650 mm with
                                      manifold cabinet, slab cutaway 220 mm) clipped into castellated tacker board with
                                      an exposed wall-mounted stainless steel 6-port hydronic manifold cabinet (supply/
                                      return flowmeters, thermostatic actuators, air bleed valves, ball isolation valves)
                                      and large-format porcelain tile cutaway.
  - dry_system_aluminium_diffuser_plates: Low-profile dry retrofit radiant floor cutaway (~1600 x 1600 x 180 mm)
                                          featuring grooved high-density XPS insulation panels, pre-formed omega
                                          aluminium heat spreader plates, embedded PEX tubing, and floating laminate
                                          plank cutaway.

Real dimensions:
  - serpentine_pex_screed_cutaway: 1600 x 1600 x 220 mm (concrete 100 mm, EPS dimple board 45 mm, screed 55 mm, oak parquet 20 mm).
  - counterflow_spiral_tile_manifold: 1600 x 1600 x 650 mm (floor cutaway 220 mm + recessed wall manifold cabinet up to Z 650 mm).
  - dry_system_aluminium_diffuser_plates: 1600 x 1600 x 180 mm (subfloor 110 mm, grooved XPS 40 mm + 0.8 mm alu omega plates, underlay + laminate 30 mm).
  - Standards: EN 1264-1..5 (Water-based surface embedded heating and cooling systems), ISO 11855, Uponor / Rehau / Viega Fonterra.

Origin: (0, 0, 0) at bottom centre of the 1600 x 1600 mm floor cutaway slab (front cutaway faces -Y and +X).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=20, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def smooth_pipe(name, pts, r, mat, parent, corner_r=0.060, corner_segs=6):
    """Creates a smooth continuous hydronic PEX-a pipe with filleted 90/180-degree bends."""
    filleted = [Vector(pts[0])]
    for i in range(1, len(pts) - 1):
        p_prev = Vector(pts[i - 1])
        p_curr = Vector(pts[i])
        p_next = Vector(pts[i + 1])
        v1 = p_curr - p_prev
        v2 = p_next - p_curr
        l1, l2 = v1.length, v2.length
        if l1 > 1e-4 and l2 > 1e-4:
            cr = min(corner_r, l1 * 0.45, l2 * 0.45)
            d1 = v1.normalized()
            d2 = v2.normalized()
            p_start = p_curr - d1 * cr
            p_end = p_curr + d2 * cr
            for s in range(corner_segs + 1):
                t = s / corner_segs
                # Quadratic Bezier arc through corner
                pt = (1 - t) ** 2 * p_start + 2 * (1 - t) * t * p_curr + (t ** 2) * p_end
                filleted.append(pt)
        else:
            filleted.append(p_curr)
    filleted.append(Vector(pts[-1]))

    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(filleted) - 1)
    for idx, p in enumerate(filleted):
        sp.points[idx].co = (p.x, p.y, p.z, 1.0)
    ob = bpy.data.objects.new(name, cu)
    cu.materials.append(mat)
    return std._link(ob, parent)

def mats():
    S = std._srgb
    # Structural Concrete, Screed & Mortar
    m_concrete_slab = std._principled("concrete_structural_slab", S("#8E9194"), rough=0.78, noise=0.14, bump=0.12)
    m_screed_thermal = std._principled("screed_cement_anhydrite", S("#B8B4AC"), rough=0.68, noise=0.10, bump=0.08)
    m_tile_adhesive = std._principled("mortar_tile_adhesive", S("#9E9D99"), rough=0.75, noise=0.10, bump=0.06)

    # Insulation Boards & Foils
    m_foil_silver = std._principled("insul_foil_castellated", S("#D0D5DA"), rough=0.26, metal=0.88, noise=0.05)
    m_tacker_black = std._principled("insul_eps_tacker_grid", S("#232528"), rough=0.45, coat=0.2, noise=0.05)
    m_xps_blue = std._principled("insul_xps_high_density", S("#5B9BD5"), rough=0.55, noise=0.08, bump=0.04)
    m_perimeter_strip = std._principled("foam_perimeter_expansion", S("#3A78B8"), rough=0.65, noise=0.06)

    # Hydronic PEX-a Pipes & Diffusers
    m_pex_red = std._principled("pex_a_pipe_supply_red", S("#D43828"), rough=0.24, coat=0.45, noise=0.03)
    m_pex_blue = std._principled("pex_a_pipe_return_blue", S("#2668B8"), rough=0.24, coat=0.45, noise=0.03)
    m_alu_omega = std._principled("alu_omega_diffuser_plate", S("#CFD4D9"), rough=0.24, metal=1.0, noise=0.04)

    # Top Finished Floor Coverings
    m_oak_parquet = std._principled("wood_oak_engineered_parquet", S("#C29B6C"), rough=0.36, coat=0.25, noise=0.06, bump=0.03)
    m_porcelain_tile = std._principled("tile_porcelain_large_format", S("#E2DFD9"), rough=0.18, coat=0.65, noise=0.04)
    m_laminate_walnut = std._principled("wood_laminate_floating", S("#7E5A3E"), rough=0.38, coat=0.20, noise=0.06)

    # Manifold Cabinet & Valves
    m_cabinet_white = std._principled("cabinet_manifold_powder", S("#EAEAE6"), rough=0.32, noise=0.03)
    m_stainless_manifold = std._principled("steel_manifold_bar", S("#C9CED2"), rough=0.20, metal=1.0, noise=0.03)
    m_brass_valve = std._principled("brass_hydronic_fitting", S("#C8A352"), rough=0.25, metal=1.0, noise=0.03)
    m_actuator_white = std._principled("actuator_thermostatic_white", S("#F2F2EE"), rough=0.25, noise=0.02)

    return dict(
        concrete_slab=m_concrete_slab,
        screed_thermal=m_screed_thermal,
        tile_adhesive=m_tile_adhesive,
        foil_silver=m_foil_silver,
        tacker_black=m_tacker_black,
        xps_blue=m_xps_blue,
        perimeter_strip=m_perimeter_strip,
        pex_red=m_pex_red,
        pex_blue=m_pex_blue,
        alu_omega=m_alu_omega,
        oak_parquet=m_oak_parquet,
        porcelain_tile=m_porcelain_tile,
        laminate_walnut=m_laminate_walnut,
        cabinet_white=m_cabinet_white,
        stainless_manifold=m_stainless_manifold,
        brass_valve=m_brass_valve,
        actuator_white=m_actuator_white,
    )

# ---------------------------------------------------------------- Variant 1: Serpentine PEX Screed Cutaway
def build_serpentine_pex_screed_cutaway(x_off, M):
    """1600 x 1600 x 220 mm stepped cutaway: concrete slab, silver castellated dimple board, serpentine PEX-a, screed & oak parquet."""
    root = std.root("floor_heating__serpentine_pex_screed_cutaway", loc=(x_off, 0, 0))

    # Layer 1: Structural Concrete Base Slab (1600 x 1600 x 100 mm, Z = 0.000 to 0.100 m)
    std.rbox("concrete_base_slab", (1.600, 1.600, 0.100), (0, 0, 0.050), mat=M["concrete_slab"], parent=root, bev=0.003)

    # Perimeter blue PE expansion foam strip along rear (+Y) and left (-X) edges (Z = 0.100 to 0.220 m)
    std.rbox("perimeter_strip_back", (1.600, 0.012, 0.120), (0, 0.794, 0.160), mat=M["perimeter_strip"], parent=root, bev=0.001)
    std.rbox("perimeter_strip_left", (0.012, 1.588, 0.120), (-0.794, 0.006, 0.160), mat=M["perimeter_strip"], parent=root, bev=0.001)

    # Layer 2: Silver Foil-Faced EPS Castellated Insulation Dimple Board (stepped back from front-right corner: 1500 x 1500 mm)
    # Base board (Z = 0.100 to 0.125 m) covering X in [-0.788, +0.712], Y in [-0.712, +0.788]
    ins_w = 1.500
    ins_cx, ins_cy = -0.038, 0.038
    std.rbox("eps_foil_board", (ins_w, ins_w, 0.025), (ins_cx, ins_cy, 0.1125), mat=M["foil_silver"], parent=root, bev=0.002)

    # Castellated Dimple Boss Grid (18 x 18 castellated bosses at 75 mm pitch using Array modifier, Z = 0.125 to 0.147 m)
    n_boss = 19
    pitch_b = 0.075
    first_bx = ins_cx - (n_boss - 1) * pitch_b / 2
    first_by = ins_cy - (n_boss - 1) * pitch_b / 2
    boss_ob = std.rbox("castellated_dimple_bosses", (0.044, 0.044, 0.022), (first_bx, first_by, 0.136),
                       mat=M["foil_silver"], parent=root, bev=0.005, seg=2)
    std.array_grid(boss_ob, nx=n_boss, ny=n_boss, dx=pitch_b, dy=pitch_b)

    # Layer 3: Continuous Red/Orange Cross-Linked PEX-a Heating Pipe (Ø16 mm at 150 mm spacing) in Serpentine Loop
    # Runs between the castellated dimple bosses at Z = 0.135 m across the exposed & mid cutaway zone
    z_pipe = 0.135
    x_left = -0.710
    x_right = 0.640
    y_runs = [-0.635 + i * 0.150 for i in range(9)]  # 9 serpentine passes at 150 mm spacing
    serp_pts = [(-0.750, -0.750, z_pipe), (x_left, y_runs[0], z_pipe)]
    for i, yr in enumerate(y_runs):
        if i % 2 == 0:
            serp_pts.append((x_right, yr, z_pipe))
            if i + 1 < len(y_runs):
                serp_pts.append((x_right, y_runs[i + 1], z_pipe))
        else:
            serp_pts.append((x_left, yr, z_pipe))
            if i + 1 < len(y_runs):
                serp_pts.append((x_left, y_runs[i + 1], z_pipe))
    # Return tail along left edge
    serp_pts.append((-0.750, y_runs[-1], z_pipe))
    serp_pts.append((-0.750, -0.750, z_pipe))
    smooth_pipe("serpentine_pex_pipe", serp_pts, 0.009, M["pex_red"], root, corner_r=0.065, corner_segs=6)

    # Layer 4: Stepped Cementitious Thermal Screed Layer (Z = 0.125 to 0.198 m, covering rear-left 1020 x 1020 mm)
    sc_w = 1.020
    sc_cx, sc_cy = -0.788 + sc_w / 2, 0.788 - sc_w / 2
    std.rbox("cement_thermal_screed", (sc_w, sc_w, 0.073), (sc_cx, sc_cy, 0.1615), mat=M["screed_thermal"], parent=root, bev=0.003)

    # Layer 5: Engineered European Oak Parquet Top Flooring Cutaway (Z = 0.198 to 0.220 m, covering rear-left 720 x 720 mm)
    # Build 6 engineered oak parquet plank strips (each 120 mm wide x 720 mm long x 22 mm thick) for realistic plank joints
    n_planks = 6
    plank_w = 0.120
    plank_l = 0.720
    first_px = -0.788 + plank_w / 2
    py_center = 0.788 - plank_l / 2
    plank_ob = std.rbox("oak_parquet_planks", (plank_w - 0.002, plank_l, 0.022),
                        (first_px, py_center, 0.209), mat=M["oak_parquet"], parent=root, bev=0.002, seg=2)
    std.array_grid(plank_ob, nx=n_planks, dx=plank_w)

    return root

# ---------------------------------------------------------------- Variant 2: Counterflow Spiral Tile & Manifold
def build_counterflow_spiral_tile_manifold(x_off, M):
    """1600 x 1600 x 650 mm counterflow (snail) spiral PEX on tacker board + 6-port hydronic manifold cabinet & porcelain tile."""
    root = std.root("floor_heating__counterflow_spiral_tile_manifold", loc=(x_off, 0, 0))

    # 1. Structural Concrete Base Slab (1600 x 1600 x 100 mm, Z = 0 to 0.100 m)
    std.rbox("cf_concrete_slab", (1.600, 1.600, 0.100), (0, 0, 0.050), mat=M["concrete_slab"], parent=root, bev=0.003)

    # 2. EPS Tacker Insulation Board with Printed Grid Foil (1480 x 1480 x 35 mm, Z = 0.100 to 0.135 m)
    std.rbox("eps_tacker_board", (1.480, 1.480, 0.035), (-0.050, 0.050, 0.1175), mat=M["tacker_black"], parent=root, bev=0.002)

    # 3. Counterflow (Bifilar / Snail) Spiral PEX-a Pipe Layout (Red Supply spiraling inward + Blue Return spiraling outward)
    z_p = 0.144
    # Supply spiral (Red PEX-a): enters from manifold at X = -0.180, Y = 0.720 and spirals clockwise inward to center
    supply_pts = [
        (-0.180, 0.740, 0.280),
        (-0.180, 0.740, z_p),
        (-0.650, 0.650, z_p),
        (-0.650, -0.550, z_p),
        ( 0.550, -0.550, z_p),
        ( 0.550,  0.520, z_p),
        (-0.380,  0.520, z_p),
        (-0.380, -0.280, z_p),
        ( 0.280, -0.280, z_p),
        ( 0.280,  0.240, z_p),
        (-0.100,  0.240, z_p),
        (-0.100,  0.000, z_p),
        ( 0.020,  0.000, z_p),
    ]
    smooth_pipe("counterflow_supply_pex", supply_pts, 0.009, M["pex_red"], root, corner_r=0.055, corner_segs=5)

    # Parallel Counterflow Return spiral (Blue PEX-a) nested at 130 mm offset beside supply pipe
    return_pts = [
        ( 0.020,  0.000, z_p),
        ( 0.140,  0.000, z_p),
        ( 0.140,  0.110, z_p),
        (-0.240,  0.110, z_p),
        (-0.240, -0.410, z_p),
        ( 0.410, -0.410, z_p),
        ( 0.410,  0.380, z_p),
        (-0.510,  0.380, z_p),
        (-0.510, -0.660, z_p),
        ( 0.660, -0.660, z_p),
        ( 0.660,  0.650, z_p),
        ( 0.180,  0.650, z_p),
        ( 0.180,  0.740, z_p),
        ( 0.180,  0.740, 0.280),
    ]
    smooth_pipe("counterflow_return_pex", return_pts, 0.009, M["pex_blue"], root, corner_r=0.055, corner_segs=5)

    # 4. Stepped Screed + Large-Format Porcelain Tile Cutaway (Z = 0.135 to 0.220 m at rear-left quadrant)
    std.rbox("cf_screed_layer", (0.980, 0.980, 0.063), (-0.300, 0.280, 0.1665), mat=M["screed_thermal"], parent=root, bev=0.003)
    # 4 Large-Format 360 x 360 x 16 mm Rectified Porcelain Tiles + mortar bed on top of screed (Z = 0.198 to 0.220 m)
    std.rbox("cf_tile_mortar", (0.740, 0.740, 0.006), (-0.420, 0.400, 0.201), mat=M["tile_adhesive"], parent=root, bev=0.001)
    for tx in (-0.600, -0.240):
        for ty in (0.220, 0.580):
            std.rbox(f"porcelain_tile_{tx}_{ty}", (0.354, 0.354, 0.016), (tx, ty, 0.212), mat=M["porcelain_tile"], parent=root, bev=0.002)

    # 5. Exposed Wall-Mounted Stainless Steel 6-Port Hydronic Manifold Cabinet at Rear Edge (Y = +0.730 m, Z = 0.200 to 0.650 m)
    cab_w, cab_d, cab_h = 0.720, 0.130, 0.450
    cab_y = 0.735
    cab_z = 0.200 + cab_h / 2  # Top at Z = 0.650 m
    # White powder-coated recessed wall cabinet housing (open front facing -Y)
    std.rbox("manifold_cab_back", (cab_w, 0.016, cab_h), (0, cab_y + cab_d / 2 - 0.008, cab_z), mat=M["cabinet_white"], parent=root, bev=0.002)
    std.rbox("manifold_cab_top",  (cab_w, cab_d, 0.018), (0, cab_y, 0.650 - 0.009), mat=M["cabinet_white"], parent=root, bev=0.002)
    std.rbox("manifold_cab_bot",  (cab_w, cab_d, 0.018), (0, cab_y, 0.200 + 0.009), mat=M["cabinet_white"], parent=root, bev=0.002)
    for sx in (-cab_w / 2 + 0.009, cab_w / 2 - 0.009):
        std.rbox(f"manifold_cab_side_{sx}", (0.018, cab_d, cab_h - 0.036), (sx, cab_y, cab_z), mat=M["cabinet_white"], parent=root, bev=0.002)

    # Upper Supply & Lower Return Brushed Stainless Steel Manifold Collector Bars (L = 520 mm at Z = 0.510 m and Z = 0.350 m)
    std.rbox("manifold_supply_bar", (0.500, 0.038, 0.038), (0.020, cab_y - 0.010, 0.510), mat=M["stainless_manifold"], parent=root, bev=0.003)
    std.rbox("manifold_return_bar", (0.500, 0.038, 0.038), (0.020, cab_y - 0.010, 0.350), mat=M["stainless_manifold"], parent=root, bev=0.003)

    # Red Supply & Blue Return Ball Isolation Valves on left end (X = -0.260 m) + Right Air Bleed & Drain Valves (X = +0.295 m)
    cyl_axis("ball_valve_supply", 0.022, 0.055, (-0.260, cab_y - 0.010, 0.510), mat=M["brass_valve"], parent=root, axis="X", verts=16)
    std.rbox("valve_handle_red", (0.016, 0.070, 0.018), (-0.265, cab_y - 0.045, 0.510), mat=M["pex_red"], parent=root, bev=0.002)
    cyl_axis("ball_valve_return", 0.022, 0.055, (-0.260, cab_y - 0.010, 0.350), mat=M["brass_valve"], parent=root, axis="X", verts=16)
    std.rbox("valve_handle_blue", (0.016, 0.070, 0.018), (-0.265, cab_y - 0.045, 0.350), mat=M["pex_blue"], parent=root, bev=0.002)
    # Automatic air bleed vent on right end
    cyl_axis("air_bleed_supply", 0.016, 0.050, (0.295, cab_y - 0.010, 0.545), mat=M["brass_valve"], parent=root, axis="Z", verts=14)
    cyl_axis("air_bleed_return", 0.016, 0.050, (0.295, cab_y - 0.010, 0.385), mat=M["brass_valve"], parent=root, axis="Z", verts=14)

    # 6 Hydronic Loop Ports: Top Red Sight-Glass Flowmeters, Bottom White Thermostatic Actuators & PEX Drop Risers
    for pi in range(6):
        px = -0.175 + pi * 0.075
        # Sight-glass flowmeter on top of supply bar
        cyl_axis(f"flowmeter_{pi}", 0.011, 0.048, (px, cab_y - 0.010, 0.552), mat=M["pex_red"], parent=root, axis="Z", verts=14)
        # White electro-thermal actuator head on top of return bar
        cyl_axis(f"actuator_{pi}", 0.016, 0.052, (px, cab_y - 0.010, 0.395), mat=M["actuator_white"], parent=root, axis="Z", verts=16)
        # Brass Eurocone compression fittings + vertical PEX supply/return risers down into slab
        cyl_axis(f"eurocone_sup_{pi}", 0.012, 0.024, (px, cab_y - 0.010, 0.480), mat=M["brass_valve"], parent=root, axis="Z", verts=12)
        cyl_axis(f"eurocone_ret_{pi}", 0.012, 0.024, (px + 0.024, cab_y - 0.010, 0.320), mat=M["brass_valve"], parent=root, axis="Z", verts=12)
        cyl_axis(f"riser_sup_{pi}", 0.008, 0.330, (px, cab_y - 0.010, 0.310), mat=M["pex_red"], parent=root, axis="Z", verts=12)
        cyl_axis(f"riser_ret_{pi}", 0.008, 0.180, (px + 0.024, cab_y - 0.010, 0.230), mat=M["pex_blue"], parent=root, axis="Z", verts=12)

    return root

# ---------------------------------------------------------------- Variant 3: Dry System Aluminium Diffuser Plates
def build_dry_system_aluminium_diffuser_plates(x_off, M):
    """1600 x 1600 x 180 mm low-profile dry retrofit radiant floor cutaway with grooved XPS, omega alu plates & laminate."""
    root = std.root("floor_heating__dry_system_aluminium_diffuser_plates", loc=(x_off, 0, 0))

    # Layer 1: Structural Subfloor Deck Slab (1600 x 1600 x 110 mm, Z = 0.000 to 0.110 m)
    std.rbox("dry_subfloor_slab", (1.600, 1.600, 0.110), (0, 0, 0.055), mat=M["concrete_slab"], parent=root, bev=0.003)

    # Layer 2: Grooved High-Density XPS Insulation Panels (1480 x 1480 x 38 mm, Z = 0.110 to 0.148 m)
    # Build 9 parallel XPS rib strips running along Y so the routed pipe channels are physically visible
    xps_w = 1.480
    xps_cx, xps_cy = -0.050, 0.050
    std.rbox("xps_base_sheet", (xps_w, xps_w, 0.020), (xps_cx, xps_cy, 0.120), mat=M["xps_blue"], parent=root, bev=0.002)

    n_channels = 8
    pitch_ch = 0.160
    rib_w = pitch_ch - 0.024
    for ri in range(n_channels + 1):
        rx = xps_cx - n_channels * pitch_ch / 2 + ri * pitch_ch
        w_curr = rib_w if 0 < ri < n_channels else rib_w * 0.65
        std.rbox(f"xps_routed_rib_{ri}", (w_curr, xps_w - 0.180, 0.018), (rx, xps_cy, 0.139), mat=M["xps_blue"], parent=root, bev=0.002)

    # Layer 3: Pre-Formed Omega Aluminium Heat Spreader Diffuser Plates (8 parallel plates with central omega groove)
    for ci in range(n_channels):
        cx = xps_cx - (n_channels - 1) * pitch_ch / 2 + ci * pitch_ch
        # Flat aluminium heat spreader wings (136 mm wide x 1180 mm long x 3 mm visual thickness at Z = 0.1495 m)
        std.rbox(f"alu_diffuser_plate_{ci}", (0.136, 1.180, 0.003), (cx, xps_cy, 0.1495), mat=M["alu_omega"], parent=root, bev=0.001)
        # Central Omega Cradle Channel recessed down into XPS groove
        std.rbox(f"alu_omega_cradle_{ci}", (0.022, 1.180, 0.016), (cx, xps_cy, 0.141), mat=M["alu_omega"], parent=root, bev=0.002)

    # Layer 4: Embedded Serpentine PEX-a Heating Tubing (Ø16 mm pressed into the Omega Aluminium Diffuser Channels)
    z_dry_pipe = 0.144
    y_front_turn = xps_cy - 0.620
    y_back_turn = xps_cy + 0.620
    dry_pts = [(xps_cx - (n_channels - 1) * pitch_ch / 2, y_front_turn - 0.080, z_dry_pipe)]
    for ci in range(n_channels):
        cx = xps_cx - (n_channels - 1) * pitch_ch / 2 + ci * pitch_ch
        if ci % 2 == 0:
            dry_pts.append((cx, y_front_turn, z_dry_pipe))
            dry_pts.append((cx, y_back_turn, z_dry_pipe))
        else:
            dry_pts.append((cx, y_back_turn, z_dry_pipe))
            dry_pts.append((cx, y_front_turn, z_dry_pipe))
    smooth_pipe("dry_omega_pex_pipe", dry_pts, 0.0085, M["pex_red"], root, corner_r=0.070, corner_segs=6)

    # Layer 5: Acoustic Vapour Barrier Underlay + Floating Laminate Plank Cutaway (Z = 0.151 to 0.180 m at rear-left)
    std.rbox("dry_pe_underlay", (0.920, 0.920, 0.007), (-0.330, 0.330, 0.1545), mat=M["foil_silver"], parent=root, bev=0.001)
    # 6 Floating Laminate Planks (each 140 mm wide x 840 mm long x 22 mm thick at Z = 0.158 to 0.180 m)
    n_lam = 6
    lam_w = 0.140
    lam_l = 0.840
    first_lx = -0.780 + lam_w / 2
    ly_center = 0.780 - lam_l / 2
    lam_ob = std.rbox("floating_laminate_planks", (lam_w - 0.002, lam_l, 0.022),
                      (first_lx, ly_center, 0.169), mat=M["laminate_walnut"], parent=root, bev=0.002, seg=2)
    std.array_grid(lam_ob, nx=n_lam, dx=lam_w)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building floor_heating (3 variants)...")
    r_serp = build_serpentine_pex_screed_cutaway(0.0, M)
    r_cf   = build_counterflow_spiral_tile_manifold(2.1, M)
    r_dry  = build_dry_system_aluminium_diffuser_plates(4.2, M)
    roots = [r_serp, r_cf, r_dry]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total floor_heating tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("floor_heating", roots, here=HERE,
                    proof_views=((-35, 28), (0, 24), (145, 28)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED floor_heating: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
