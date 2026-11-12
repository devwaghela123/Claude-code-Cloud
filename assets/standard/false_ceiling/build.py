"""false_ceiling: standard building fabric ceiling modules (gypsum, grid, open).
Conventions (README.md):
- Origin: ceiling plane centre (z = 0 = underside of the finished ceiling / tile face).
- Body / plenum void above (+Z, up to structural concrete slab soffit at z = +0.450 m).
- 3 Variants (≥ 3 variants rule for Tier 3):
    1. gypsum: Seamless monolithic Gyproc plasterboard ceiling (12.5 mm) with perimeter
       shadowline reveal, MF5 furring hat channels at 450 mm centers, MF7 intermediate channels,
       MF8 suspension brackets, recessed magnetic track light + downlight, and an authentic 45-degree
       X-ray cutaway revealing the galvanized metal framing grid in the void.
    2. grid: Armstrong 600x600 mm exposed T-bar grid (Prelude 24 XL main runners with Peakform bulb,
       cross tees with staked clips, perimeter L-angle) with 595x595x15 mm tegular rebated mineral-fibre
       acoustic tiles (Dune/Cortega, 6 mm rebate drop), 600x600 mm backlit LED troffer panel,
       integrated 2-slot linear supply air diffuser with insulated plenum boot and Ø150 mm duct collar,
       open inspection tile and tilted service tile, and 9 tie-wire drops with 3-twist spiral pigtails.
    3. open: Industrial architectural open ceiling with exposed board-formed concrete slab soffit,
       Unistrut P1000 (41.3x41.3x2.5 mm) slotted trapeze channels, continuous M10 threaded drop rods
       with P1068 channel washers and dual hex locknuts, 15 vertical Scandinavian white oak acoustic
       baffles (150x25 mm) at 150 mm pitch across the 2.4 m bay suspended on aircraft cables with brass
       push-button clutch barrels, continuous suspended linear LED luminaire, overhead Ø200 mm spiral-wound
       galvanized HVAC duct with 4-ply lockseam ribs at z = +0.330 m, and galvanized EMT conduit with J-box.

Sources:
- Saint-Gobain Gyproc MF Ceiling System Technical Data Sheet (MF5 80x26 mm @ 450 mm pitch, MF7 45x15 mm, MF6A 27x20 mm, MF8 hangers).
- Armstrong World Industries Prelude 24 XL Exposed Tee System Catalog (T24 runner 24x38 mm with Peakform bulb, cross tee 24x28 mm).
- Unistrut General Engineering Catalog No. 18 (P1000 channel 41.3x41.3x2.5 mm, P1068 square washer, M10 hardware).

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python <this file>
"""
import sys, os, math, subprocess
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
LIB_DIR = os.path.join(HERE, "..", "_lib")
sys.path.insert(0, LIB_DIR)
import std
import std_indoor as ind

# ---------------------------------------------------------------- Materials
def mats():
    M = dict(
        # Base metals & standard materials
        galv=std.M("galvanized"),
        steel=std.M("steel_brushed"),
        stainless=std.M("stainless"),
        brass=std.M("brass"),
        chrome=std.M("chrome"),
        black=std.M("black_plastic"),
        rubber=std.M("rubber"),
        tbar_white=std.M("white_abs", rough=0.32),
        
        # Architectural & plasterboard materials
        concrete=std._principled("fc_concrete_soffit", std._srgb("#82807C"), rough=0.82, noise=0.18, bump=0.08),
        gypsum_face=std._principled("fc_gypsum_face", std._srgb("#F3F2ED"), rough=0.88, noise=0.04),
        gypsum_core=std._principled("fc_gypsum_core", std._srgb("#E2E0D8"), rough=0.92, noise=0.14, bump=0.05),
        paper_edge=std._principled("fc_paper_liner", std._srgb("#D2C9B8"), rough=0.85, noise=0.06),
        mineral_tile=std._principled("fc_mineral_tile", std._srgb("#EFEFE8"), rough=0.80, noise=0.16, bump=0.06),
        troffer_diffuser=std._principled("fc_troffer_diff", (1, 1, 1), rough=0.25, emis=(1, 0.98, 0.94), emis_s=3.8, noise=0.0),
        linear_led=std._principled("fc_linear_led", (1, 1, 1), rough=0.20, emis=(1, 0.96, 0.90), emis_s=5.0, noise=0.0),
        oak_baffle=std._principled("fc_oak_baffle", std._srgb("#BD9E78"), rough=0.48, noise=0.12, bump=0.04),
        track_light=std._principled("fc_track_led", (1, 1, 1), rough=0.2, emis=(1, 0.96, 0.90), emis_s=6.0, noise=0.0),
        screw_phosphate=std._principled("fc_screw_phosphate", std._srgb("#2B2C2D"), rough=0.6, metal=0.7, noise=0.05),
    )
    return M

# ---------------------------------------------------------------- Geometry Helpers
def cyl_axis(name, r, h, loc, mat, parent, axis="Z", verts=16, bev=None):
    """Cylinder along specified axis using bmesh.ops.create_cone (bpy 5.2.2 C-API compatible)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=h)
    if axis == "X":
        bmesh.ops.rotate(bm, cent=(0,0,0), matrix=Matrix.Rotation(math.pi/2, 4, "Y"), verts=bm.verts)
    elif axis == "Y":
        bmesh.ops.rotate(bm, cent=(0,0,0), matrix=Matrix.Rotation(-math.pi/2, 4, "X"), verts=bm.verts)
    ob = std._mesh_obj(name, bm, mat, parent, smooth=(verts >= 12))
    ob.location = loc
    if bev: std.bevel(ob, bev, segments=2)
    return ob

def hex_nut(name, af, thick, loc, mat, parent, axis="Z"):
    """Hex nut / bolt head with across-flats af."""
    r = (af / 2.0) / math.cos(math.pi / 6.0)
    return cyl_axis(name, r, thick, loc, mat, parent, axis=axis, verts=6, bev=thick * 0.15)

def build_concrete_slab(parent, M, x_size=2.40, y_size=2.40, z_soffit=0.450, slab_thick=0.040, variant="smooth"):
    """Structural concrete slab soffit at z = z_soffit."""
    z_centre = z_soffit + slab_thick / 2.0
    slab = std.rbox("structural_slab", (x_size, y_size, slab_thick), (0, 0, z_centre), mat=M["concrete"], parent=parent, bev=0.003)
    
    # If open variant: add authentic formwork joint lines and tie-rod plugs
    if variant == "open":
        # Formwork joint V-groove
        std.rbox("formwork_joint", (x_size, 0.004, 0.003), (0, 0, z_soffit + 0.0015), mat=M["concrete"], parent=parent, bev=0.0005)
        # 4 tie-rod conical recess plugs
        for tx in (-0.75, 0.75):
            for ty in (-0.75, 0.75):
                cyl_axis("tie_rod_plug", 0.016, 0.004, (tx, ty, z_soffit + 0.002), M["concrete"], parent, axis="Z", verts=16, bev=0.001)
                cyl_axis("tie_rod_hole", 0.006, 0.006, (tx, ty, z_soffit + 0.003), M["black"], parent, axis="Z", verts=12)
    return slab

# ---------------------------------------------------------------- Variant 1: Gypsum
def build_gypsum(x_offset, M):
    """Seamless Gyproc monolithic plasterboard ceiling with X-ray framing reveal."""
    root = std.root("false_ceiling__gypsum", loc=(x_offset, 0, 0))
    
    # 1. Structural Concrete Soffit at z = +0.450 m
    build_concrete_slab(root, M, 2.40, 2.40, z_soffit=0.450, slab_thick=0.040, variant="smooth")
    
    # 2. Perimeter Channel (Gypframe MF6A: 27x20x27 mm) along walls with 15 mm shadowline reveal
    perim_w = 2.40
    for px, py, sz in (
        (0, -1.19, (2.40, 0.020, 0.027)),
        (0,  1.19, (2.40, 0.020, 0.027)),
        (-1.19, 0, (0.020, 2.36, 0.027)),
        ( 1.19, 0, (0.020, 2.36, 0.027)),
    ):
        std.rbox("mf6_perimeter_channel", sz, (px, py, 0.014), mat=M["galv"], parent=root, bev=0.0008, seg=1)
    
    # Stepped shadowline reveal bead along outer edge (z = -0.015 to 0.0)
    for px, py, sz in (
        (0, -1.185, (2.37, 0.015, 0.015)),
        (0,  1.185, (2.37, 0.015, 0.015)),
        (-1.185, 0, (0.015, 2.34, 0.015)),
        ( 1.185, 0, (0.015, 2.34, 0.015)),
    ):
        std.rbox("shadowline_bead", sz, (px, py, -0.0075), mat=M["black"], parent=root, bev=0.0005, seg=1)

    # 3. Intermediate Primary Support Channels (Gypframe MF7: 45x15x0.9 mm cold-rolled steel)
    # Running along Y direction at x = -0.60 m and x = +0.60 m (1,200 mm pitch), level z = 0.055 m
    for ix in (-0.60, 0.60):
        # Channel web & flanges
        std.rbox("mf7_intermediate_web", (0.0012, 2.36, 0.045), (ix, 0, 0.055), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        std.rbox("mf7_flange_top", (0.015, 2.36, 0.0012), (ix + 0.007, 0, 0.055 + 0.022), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        std.rbox("mf7_flange_bot", (0.015, 2.36, 0.0012), (ix + 0.007, 0, 0.055 - 0.022), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        
        # Stamped circular hanger holes along web every 300 mm
        for hy in (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9):
            cyl_axis("mf7_hole", 0.006, 0.002, (ix, hy, 0.055), M["black"], root, axis="X", verts=12)

    # 4. Gypframe MF8 Suspension Brackets / Cleats from Soffit to Intermediate Channels
    # 4 drop points: ix in (-0.60, 0.60), iy in (-0.60, 0.60)
    for sx in (-0.60, 0.60):
        for sy in (-0.60, 0.60):
            # Soffit angle cleat (40x40x3 mm)
            std.rbox("soffit_cleat", (0.040, 0.040, 0.003), (sx + 0.012, sy, 0.4485), mat=M["galv"], parent=root, bev=0.0008, seg=1)
            hex_nut("cleat_anchor_bolt", 0.014, 0.008, (sx + 0.012, sy, 0.443), M["galv"], root, axis="Z")
            
            # 25x25x0.8 mm galvanized suspension angle drop from z = 0.055 to 0.448
            h_drop = 0.448 - 0.055
            z_mid = (0.448 + 0.055) / 2.0
            std.rbox("suspension_angle_leg1", (0.025, 0.001, h_drop), (sx + 0.0125, sy, z_mid), mat=M["galv"], parent=root, bev=0.0005, seg=1)
            std.rbox("suspension_angle_leg2", (0.001, 0.025, h_drop), (sx, sy + 0.0125, z_mid), mat=M["galv"], parent=root, bev=0.0005, seg=1)
            
            # Bolted connecting bracket to MF7 intermediate channel
            std.rbox("connecting_bracket", (0.028, 0.028, 0.002), (sx - 0.005, sy, 0.055), mat=M["galv"], parent=root, bev=0.0005, seg=1)
            hex_nut("bracket_bolt", 0.009, 0.005, (sx - 0.007, sy, 0.055), M["galv"], root, axis="X")

    # 5. Secondary Furring Ceiling Hat Sections (Gypframe MF5: 80x26 mm profile, 450 mm pitch)
    # Running along X direction at 450 mm centers across 2.4 m bay: y = -0.90, -0.45, 0.00, +0.45, +0.90 m
    # Positioned at z = 0.013 m (directly above the 12.5 mm plasterboard)
    furring_ys = (-0.90, -0.45, 0.0, 0.45, 0.90)
    for fy in furring_ys:
        # Central hat top (50 mm width, 26 mm height)
        std.rbox("mf5_hat_top", (2.36, 0.050, 0.0012), (0, fy, 0.026), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        # Web walls
        std.rbox("mf5_web_1", (2.36, 0.0012, 0.025), (0, fy - 0.024, 0.0135), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        std.rbox("mf5_web_2", (2.36, 0.0012, 0.025), (0, fy + 0.024, 0.0135), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        # Mounting flanges (15 mm each side, where drywall screws penetrate)
        std.rbox("mf5_flange_1", (2.36, 0.015, 0.0012), (0, fy - 0.032, 0.001), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        std.rbox("mf5_flange_2", (2.36, 0.015, 0.0012), (0, fy + 0.032, 0.001), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        
        # MF9 Connecting clips clamping MF5 to MF7 where they cross (ix = -0.60, 0.60)
        for ix in (-0.60, 0.60):
            std.rbox("mf9_wire_clip", (0.030, 0.030, 0.040), (ix, fy, 0.038), mat=M["galv"], parent=root, bev=0.001, seg=1)

    # 6. Plasterboard Lining (12.5 mm Gyproc board at z = -0.0125 to 0.0)
    # The X-ray cutaway: Back half and front-left are solid plasterboard.
    # Front-right quadrant (x > 0.05 and y < 0.10) is open, exposing the framing!
    
    # Board 1: Back half (y from 0.05 to 1.17, full width x in [-1.17, 1.17])
    std.rbox("gypsum_board_back", (2.34, 1.12, 0.0125), (0, 0.61, -0.00625), mat=M["gypsum_face"], parent=root, bev=0.001, seg=2)
    # Board 2: Front-left quadrant (x from -1.17 to 0.0, y from -1.17 to 0.05)
    std.rbox("gypsum_board_front_left", (1.17, 1.22, 0.0125), (-0.585, -0.56, -0.00625), mat=M["gypsum_face"], parent=root, bev=0.001, seg=2)
    
    # Exposed X-ray Cut Cross-Section Edge (authentic 12.5 mm gypsum core + paper liners)
    # Edge along Y = 0.05 (x in [0.0, 1.17])
    std.rbox("gypsum_core_cut_x", (1.17, 0.003, 0.011), (0.585, 0.051, -0.00625), mat=M["gypsum_core"], parent=root, bev=0.0005, seg=1)
    std.rbox("paper_top_x", (1.17, 0.003, 0.0008), (0.585, 0.051, -0.0006), mat=M["paper_edge"], parent=root)
    std.rbox("paper_bot_x", (1.17, 0.003, 0.0008), (0.585, 0.051, -0.0120), mat=M["paper_edge"], parent=root)
    
    # Edge along X = 0.0 (y in [-1.17, 0.05])
    std.rbox("gypsum_core_cut_y", (0.003, 1.22, 0.011), (0.0015, -0.56, -0.00625), mat=M["gypsum_core"], parent=root, bev=0.0005, seg=1)
    std.rbox("paper_top_y", (0.0008, 1.22, 0.0008), (0.0015, -0.56, -0.0006), mat=M["paper_edge"], parent=root)
    std.rbox("paper_bot_y", (0.0008, 1.22, 0.0008), (0.0015, -0.56, -0.0120), mat=M["paper_edge"], parent=root)

    # 7. Bugle-head drywall screws countersunk along the 450 mm furring lines in solid plasterboard
    for fy in (0.45, 0.90):
        for sx in (-1.0, -0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
            cyl_axis("drywall_screw", 0.004, 0.001, (sx, fy, -0.0125), M["screw_phosphate"], root, axis="Z", verts=8)
    for fy in (-0.90, -0.45, 0.0):
        for sx in (-1.0, -0.8, -0.6, -0.4, -0.2):
            cyl_axis("drywall_screw_left", 0.004, 0.001, (sx, fy, -0.0125), M["screw_phosphate"], root, axis="Z", verts=8)

    # 8. Integrated Architectural Lighting Fixtures on Finished Ceiling
    # Magnetic track light profile (recessed black channel, 0.80 m long at x = -0.50, y in [0.2, 1.0])
    std.rbox("track_channel_recess", (0.035, 0.80, 0.035), (-0.50, 0.60, 0.005), mat=M["black"], parent=root, bev=0.001, seg=1)
    # Track busbar interior
    std.rbox("track_busbar_inner", (0.025, 0.78, 0.010), (-0.50, 0.60, 0.015), mat=M["black"], parent=root)
    # 2 miniature cylinder LED track spotlights hanging from track
    for ty in (0.45, 0.75):
        cyl_axis("track_spot_arm", 0.004, 0.020, (-0.50, ty, -0.015), M["black"], root, axis="Z", verts=12)
        cyl_axis("track_spot_head", 0.016, 0.050, (-0.50, ty, -0.035), M["black"], root, axis="Y", verts=16, bev=0.001)
        cyl_axis("track_spot_lens", 0.013, 0.002, (-0.50, ty - 0.026, -0.035), M["track_light"], root, axis="Y", verts=16)

    # Architectural Circular Trimless Downlight (Ø80 mm opening at x = -0.60, y = -0.50)
    cyl_axis("downlight_housing", 0.045, 0.060, (-0.60, -0.50, 0.020), M["galv"], root, axis="Z", verts=24)
    cyl_axis("downlight_bezel", 0.042, 0.003, (-0.60, -0.50, -0.0125), M["gypsum_face"], root, axis="Z", verts=24, bev=0.0005)
    cyl_axis("downlight_baffle", 0.034, 0.025, (-0.60, -0.50, 0.000), M["black"], root, axis="Z", verts=24)
    cyl_axis("downlight_led", 0.022, 0.002, (-0.60, -0.50, 0.012), M["track_light"], root, axis="Z", verts=24)

    return root

# ---------------------------------------------------------------- Variant 2: Grid
def build_grid(x_offset, M):
    """Armstrong 600x600 mm exposed T-bar grid ceiling with tegular acoustic tiles, troffer, linear diffuser, and open void."""
    root = std.root("false_ceiling__grid", loc=(x_offset, 0, 0))
    
    # 1. Structural Concrete Soffit at z = +0.450 m
    build_concrete_slab(root, M, 2.40, 2.40, z_soffit=0.450, slab_thick=0.040, variant="smooth")
    
    # 2. Perimeter Wall L-Angle Trim (24x24x0.6 mm) around boundary
    for px, py, sz in (
        (0, -1.188, (2.40, 0.024, 0.001)),
        (0,  1.188, (2.40, 0.024, 0.001)),
        (-1.188, 0, (0.024, 2.35, 0.001)),
        ( 1.188, 0, (0.024, 2.35, 0.001)),
    ):
        std.rbox("wall_angle_horiz", sz, (px, py, 0.0005), mat=M["tbar_white"], parent=root, bev=0.0005, seg=1)
    for px, py, sz in (
        (0, -1.199, (2.40, 0.001, 0.024)),
        (0,  1.199, (2.40, 0.001, 0.024)),
        (-1.199, 0, (0.001, 2.39, 0.024)),
        ( 1.199, 0, (0.001, 2.39, 0.024)),
    ):
        std.rbox("wall_angle_vert", sz, (px, py, 0.012), mat=M["tbar_white"], parent=root, bev=0.0005, seg=1)

    # 3. Armstrong Prelude 24 XL Main Runners (24 mm face, 38 mm height with Peakform bulb, at x = -0.60, 0.0, 0.60 m)
    for rx in (-0.60, 0.0, 0.60):
        # White pre-painted exposed bottom flange (24 mm width, 1.2 mm thick) at z = 0.0006
        std.rbox("t24_runner_flange", (0.024, 2.38, 0.0012), (rx, 0, 0.0006), mat=M["tbar_white"], parent=root, bev=0.0004, seg=1)
        # Vertical galvanized web (38 mm height)
        std.rbox("t24_runner_web", (0.0015, 2.38, 0.038), (rx, 0, 0.019), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        # Peakform top bulb
        cyl_axis("t24_runner_bulb", 0.0035, 2.38, (rx, 0, 0.038), M["galv"], root, axis="Y", verts=8)
        
        # Stamped hanger holes along the runner bulb at 150 mm intervals
        for hy in (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9):
            cyl_axis("runner_hanger_hole", 0.003, 0.004, (rx, hy, 0.030), M["black"], root, axis="X", verts=8)

    # 4. Armstrong Prelude 24 XL Cross Tees (24 mm face, 28 mm height, at y = -0.60, 0.0, 0.60 m)
    for ty in (-0.60, 0.0, 0.60):
        # Exposed white flange
        std.rbox("t24_tee_flange", (2.38, 0.024, 0.0012), (0, ty, 0.0006), mat=M["tbar_white"], parent=root, bev=0.0004, seg=1)
        # Vertical web (28 mm)
        std.rbox("t24_tee_web", (2.38, 0.0015, 0.028), (0, ty, 0.014), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        # Staked stainless override connector clips at runner intersections
        for rx in (-0.60, 0.0, 0.60):
            std.rbox("tee_staked_clip", (0.028, 0.006, 0.025), (rx, ty, 0.014), mat=M["steel"], parent=root, bev=0.0005, seg=1)

    # 5. Galvanized 12-Gauge (2.0 mm) Tie-Wire Suspension Drops
    # 9 suspension drops from soffit to main runners: rx in (-0.60, 0.0, 0.60), ry in (-0.60, 0.0, 0.60)
    for wx in (-0.60, 0.0, 0.60):
        for wy in (-0.60, 0.0, 0.60):
            # Eyelet screw in concrete soffit
            cyl_axis("soffit_eyebolt_shank", 0.003, 0.020, (wx, wy, 0.440), M["galv"], root, axis="Z", verts=8)
            cyl_axis("soffit_eyebolt_ring", 0.007, 0.004, (wx, wy, 0.430), M["galv"], root, axis="Y", verts=12)
            
            # 2.0 mm galvanized tie wire from z = 0.038 to 0.430
            h_wire = 0.430 - 0.038
            cyl_axis("hanger_tie_wire", 0.001, h_wire, (wx, wy, (0.430 + 0.038) / 2.0), M["steel"], root, axis="Z", verts=8)
            
            # Authentic 3-twist spiral pigtail wraps at top and bottom
            cyl_axis("wire_pigtail_top", 0.003, 0.018, (wx, wy, 0.420), M["steel"], root, axis="Z", verts=8)
            cyl_axis("wire_pigtail_bot", 0.003, 0.018, (wx, wy, 0.048), M["steel"], root, axis="Z", verts=8)

    # 6. Modular Mineral Fibre Acoustic Tiles (595x595x15 mm, Tegular Rebated Edge, 6 mm drop)
    # In a 4x4 bay (grid centres at -0.9, -0.3, +0.3, +0.9)
    # Special cells:
    #   (0.9, -0.9)  -> Open inspection void (tile completely removed)
    #   (0.3, -0.9)  -> Tilted / displaced service tile
    #   (0.3, -0.3)  -> 600x600 Backlit LED Troffer panel
    #   (-0.3, 0.3)  -> Integrated 2-Slot Linear Supply Air Diffuser with Plenum Boot & Collar
    grid_coords = (-0.9, -0.3, 0.3, 0.9)
    for gx in grid_coords:
        for gy in grid_coords:
            # Check special positions
            if abs(gx - 0.9) < 0.05 and abs(gy - (-0.9)) < 0.05:
                # Open inspection void: tile completely removed to expose plenum framing
                continue
            
            elif abs(gx - 0.3) < 0.05 and abs(gy - (-0.9)) < 0.05:
                # Tilted service tile resting diagonally across T-grid
                tilt_rot = (math.radians(14), math.radians(-10), math.radians(8))
                std.rbox("service_tile_tilted", (0.585, 0.585, 0.015), (gx + 0.04, gy + 0.02, 0.045),
                         mat=M["mineral_tile"], parent=root, bev=0.0015, seg=2, rot=tilt_rot)
                continue
                
            elif abs(gx - 0.3) < 0.05 and abs(gy - (-0.3)) < 0.05:
                # Modular 600x600 LED Troffer Panel
                # White aluminium perimeter border frame
                std.rbox("troffer_frame", (0.590, 0.590, 0.012), (gx, gy, 0.006), mat=M["tbar_white"], parent=root, bev=0.001, seg=2)
                # Recessed frosted glowing diffuser lens
                std.rbox("troffer_lens", (0.550, 0.550, 0.002), (gx, gy, 0.001), mat=M["troffer_diffuser"], parent=root)
                # Driver backbox in void
                std.rbox("troffer_backbox", (0.240, 0.160, 0.035), (gx, gy, 0.030), mat=M["galv"], parent=root, bev=0.001, seg=1)
                continue

            elif abs(gx - (-0.3)) < 0.05 and abs(gy - 0.3) < 0.05:
                # Integrated 2-Slot Linear Supply Air Diffuser (595x150 mm) + Plenum Boot + Collar
                # Centered along X in this cell with acoustic tile filler panels on both sides
                # Flanking tile filler panels:
                # -Y filler panel:
                std.rbox("diffuser_tile_filler_top_1", (0.592, 0.220, 0.009), (gx, gy - 0.186, 0.0105), mat=M["mineral_tile"], parent=root, bev=0.001, seg=1)
                std.rbox("diffuser_tile_filler_bot_1", (0.575, 0.215, 0.006), (gx, gy - 0.186, 0.003), mat=M["mineral_tile"], parent=root, bev=0.0012, seg=2)
                # +Y filler panel:
                std.rbox("diffuser_tile_filler_top_2", (0.592, 0.220, 0.009), (gx, gy + 0.186, 0.0105), mat=M["mineral_tile"], parent=root, bev=0.001, seg=1)
                std.rbox("diffuser_tile_filler_bot_2", (0.575, 0.215, 0.006), (gx, gy + 0.186, 0.003), mat=M["mineral_tile"], parent=root, bev=0.0012, seg=2)
                
                # Diffuser perimeter white frame (595 x 150 x 12 mm)
                std.rbox("diffuser_frame", (0.595, 0.150, 0.012), (gx, gy, 0.006), mat=M["tbar_white"], parent=root, bev=0.0008, seg=1)
                # Inner slot recessed base
                std.rbox("diffuser_slot_bed", (0.550, 0.116, 0.010), (gx, gy, 0.006), mat=M["black"], parent=root)
                # Central white aerodynamic divider blade
                std.rbox("diffuser_center_blade", (0.550, 0.014, 0.012), (gx, gy, 0.006), mat=M["tbar_white"], parent=root, bev=0.0004, seg=1)
                # Internal black pattern controller blades in slots
                std.rbox("diffuser_pattern_blade_1", (0.540, 0.008, 0.008), (gx, gy - 0.028, 0.008), mat=M["black"], parent=root)
                std.rbox("diffuser_pattern_blade_2", (0.540, 0.008, 0.008), (gx, gy + 0.028, 0.008), mat=M["black"], parent=root)
                
                # Insulated Galvanized Sheet Metal Plenum Boot Box (580 x 180 x 180 mm) in void
                std.rbox("diffuser_plenum_boot", (0.580, 0.180, 0.180), (gx, gy, 0.102), mat=M["galv"], parent=root, bev=0.002, seg=1)
                # Insulation mounting flange along base
                std.rbox("diffuser_boot_flange", (0.590, 0.190, 0.006), (gx, gy, 0.015), mat=M["black"], parent=root, bev=0.0005, seg=1)
                
                # Circular Spigot Duct Collar (Ø150 mm / 6" diameter, length 45 mm) protruding along +Y
                cyl_axis("diffuser_duct_collar", 0.075, 0.045, (gx, gy + 0.090 + 0.0225, 0.102), M["galv"], root, axis="Y", verts=24)
                # Retention bead ring on collar
                cyl_axis("diffuser_collar_bead", 0.078, 0.006, (gx, gy + 0.090 + 0.032, 0.102), M["galv"], root, axis="Y", verts=24)
                continue
                
            # Standard Tegular Acoustic Tile:
            # Upper body resting on T-grid flange (595x595x9 mm, z in [0.006, 0.015])
            std.rbox("tile_upper_body", (0.592, 0.592, 0.009), (gx, gy, 0.0105), mat=M["mineral_tile"], parent=root, bev=0.001, seg=1)
            # Lower drop face extending 6 mm below grid flange (575x575x6 mm, z in [0.000, 0.006])
            std.rbox("tile_lower_face", (0.575, 0.575, 0.006), (gx, gy, 0.003), mat=M["mineral_tile"], parent=root, bev=0.0012, seg=2)

    return root

# ---------------------------------------------------------------- Variant 3: Open
def build_open(x_offset, M):
    """Industrial architectural open ceiling with exposed concrete soffit, Unistrut grid, 15 oak baffles, linear LED & spiral duct."""
    root = std.root("false_ceiling__open", loc=(x_offset, 0, 0))
    
    # 1. Exposed Board-Formed Concrete Slab Soffit at z = +0.450 m
    build_concrete_slab(root, M, 2.40, 2.40, z_soffit=0.450, slab_thick=0.040, variant="open")
    
    # 2. Unistrut P1000 Trapeze Channels (41.3x41.3x2.5 mm slotted galvanized steel)
    # Running along X direction at y = -0.60 m and y = +0.60 m at z = 0.350 m (1,200 mm pitch)
    for uy in (-0.60, 0.60):
        # Channel back spine (top)
        std.rbox("unistrut_spine", (2.36, 0.0413, 0.0025), (0, uy, 0.350 + 0.0194), mat=M["galv"], parent=root, bev=0.0006, seg=1)
        # Side walls
        std.rbox("unistrut_wall_1", (2.36, 0.0025, 0.038), (0, uy - 0.0194, 0.350), mat=M["galv"], parent=root, bev=0.0006, seg=1)
        std.rbox("unistrut_wall_2", (2.36, 0.0025, 0.038), (0, uy + 0.0194, 0.350), mat=M["galv"], parent=root, bev=0.0006, seg=1)
        # Inward curled lips at bottom (7.5 mm width each side)
        std.rbox("unistrut_lip_1", (2.36, 0.0075, 0.0025), (0, uy - 0.015, 0.350 - 0.0194), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        std.rbox("unistrut_lip_2", (2.36, 0.0075, 0.0025), (0, uy + 0.015, 0.350 - 0.0194), mat=M["galv"], parent=root, bev=0.0005, seg=1)
        
        # Slotted spine holes (14x28 mm slots every 50 mm)
        for sx in (-1.0, -0.7, -0.4, -0.1, 0.2, 0.5, 0.8):
            std.rbox("unistrut_slot", (0.028, 0.014, 0.004), (sx, uy, 0.350 + 0.0194), mat=M["black"], parent=root)

    # 3. Continuous M10 Threaded Suspension Rod Drops with P1068 Square Washers & Dual Hex Locknuts
    # 4 drop points: rx in (-0.75, 0.75), ry in (-0.60, 0.60)
    for rx in (-0.75, 0.75):
        for ry in (-0.60, 0.60):
            # Ceiling anchor baseplate (60x60x4 mm) on concrete slab
            std.rbox("ceiling_anchor_plate", (0.060, 0.060, 0.004), (rx, ry, 0.448), mat=M["galv"], parent=root, bev=0.0008, seg=1)
            hex_nut("anchor_hex_bolt", 0.016, 0.008, (rx, ry, 0.442), M["galv"], root, axis="Z")
            
            # Continuous M10 threaded rod from z = 0.330 to 0.448 (length ~0.118 m)
            cyl_axis("m10_threaded_rod", 0.005, 0.118, (rx, ry, (0.448 + 0.330) / 2.0), M["galv"], root, axis="Z", verts=12)
            
            # P1068 square channel washer (40x40x4.5 mm) inside Unistrut
            std.rbox("p1068_square_washer", (0.040, 0.040, 0.0045), (rx, ry, 0.350 + 0.022), mat=M["galv"], parent=root, bev=0.0008, seg=1)
            # Hex locknuts above washer and below channel
            hex_nut("unistrut_nut_top", 0.017, 0.008, (rx, ry, 0.350 + 0.028), M["galv"], root, axis="Z")
            hex_nut("unistrut_nut_bot", 0.017, 0.008, (rx, ry, 0.350 - 0.024), M["galv"], root, axis="Z")

    # 4. Suspended Architectural Scandinavian White Oak Acoustic Baffles
    # 15 vertical linear fins (150 mm height x 25 mm thick x 2,360 mm length) at 150 mm on-center pitch
    # Finished bottom edge flush at z = 0.0, top at z = 0.150 m
    # Centres: y = -1.05, -0.90, -0.75, -0.60, -0.45, -0.30, -0.15, 0.00, +0.15, +0.30, +0.45, +0.60, +0.75, +0.90, +1.05 m
    baffle_ys = [-1.05 + i * 0.150 for i in range(15)]
    for by in baffle_ys:
        # Solid oak wood acoustic baffle
        std.rbox("oak_baffle_fin", (2.36, 0.025, 0.150), (0, by, 0.075), mat=M["oak_baffle"], parent=root, bev=0.002, seg=2)
        
        # 2 suspension cable drops per baffle at x = -0.60 m and x = +0.60 m
        # Dropping from suspension level (z = 0.350 m) to top of baffle (z = 0.150 m)
        for cx in (-0.60, 0.60):
            h_cable = 0.350 - 0.150
            # 1.5 mm stainless steel 7x7 aircraft wire
            cyl_axis("aircraft_cable", 0.0008, h_cable, (cx, by, 0.150 + h_cable / 2.0), M["stainless"], root, axis="Z", verts=8)
            
            # Satin brass adjustable push-button cable clutch barrel on top edge of baffle
            cyl_axis("cable_clutch_barrel", 0.004, 0.018, (cx, by, 0.150 + 0.009), M["brass"], root, axis="Z", verts=12, bev=0.0005)
            # Strut cable attachment clip / anchor
            std.rbox("strut_cable_clip", (0.015, 0.015, 0.010), (cx, by, 0.350 - 0.005), mat=M["galv"], parent=root, bev=0.0005, seg=1)

    # 5. Continuous Suspended Architectural Linear LED Luminaire
    # Sits along X at y = +0.075 m (mid-height datum between adjacent baffles at y=0.00 and y=+0.15)
    # Extruded aluminium body (50x75x2360 mm), bottom opal diffuser lens, twin aircraft cable drops
    std.rbox("linear_led_housing", (2.36, 0.050, 0.075), (0, 0.075, 0.075), mat=M["tbar_white"], parent=root, bev=0.001, seg=2)
    std.rbox("linear_led_lens", (2.34, 0.042, 0.003), (0, 0.075, 0.039), mat=M["linear_led"], parent=root)
    # Endcaps
    std.rbox("linear_led_endcap_1", (0.003, 0.052, 0.077), (-1.18, 0.075, 0.075), mat=M["black"], parent=root)
    std.rbox("linear_led_endcap_2", (0.003, 0.052, 0.077), ( 1.18, 0.075, 0.075), mat=M["black"], parent=root)
    # Suspension cables for linear LED (from z = 0.1125 to 0.350 m at x = -0.60, 0.60)
    for lx in (-0.60, 0.60):
        h_led_cable = 0.350 - 0.1125
        cyl_axis("linear_led_cable", 0.0008, h_led_cable, (lx, 0.075, 0.1125 + h_led_cable / 2.0), M["stainless"], root, axis="Z", verts=8)
        cyl_axis("linear_led_clutch", 0.004, 0.014, (lx, 0.075, 0.1125 + 0.007), M["chrome"], root, axis="Z", verts=12)
    # Coiled white power feed cord rising to junction box
    cyl_axis("linear_led_cord", 0.003, 0.2375, (-0.85, 0.075, 0.1125 + 0.2375 / 2.0), M["tbar_white"], root, axis="Z", verts=10)

    # 6. Overhead Ø200 mm Spiral-Wound Galvanized HVAC Duct with Lockseam Ribs at z = +0.330 m
    # Runs parallel to X at y = -0.25 m (top of duct at z = 0.430 m, clearing concrete soffit by 20 mm;
    # bottom at z = 0.230 m, clearing baffles below by 80 mm)
    cyl_axis("spiral_duct_body", 0.100, 2.36, (0, -0.25, 0.330), M["galv"], root, axis="X", verts=32)
    
    # 5 continuous 4-ply lockseam spiral ribs (pitch ~400 mm)
    for rx in (-0.80, -0.40, 0.0, 0.40, 0.80):
        cyl_axis("spiral_lockseam_rib", 0.103, 0.006, (rx, -0.25, 0.330), M["steel"], root, axis="X", verts=32, bev=0.001)
    # Sleeve coupling collar in center
    cyl_axis("duct_coupling_sleeve", 0.102, 0.060, (0.0, -0.25, 0.330), M["galv"], root, axis="X", verts=32, bev=0.001)
    
    # Galvanized split-ring duct hanger bands (25x1.5 mm strap) with M8 drop rods to slab
    for hx in (-0.60, 0.60):
        cyl_axis("duct_hanger_strap", 0.104, 0.025, (hx, -0.25, 0.330), M["galv"], root, axis="X", verts=32, bev=0.001)
        std.rbox("duct_hanger_tab", (0.025, 0.040, 0.010), (hx, -0.25, 0.435), mat=M["galv"], parent=root, bev=0.001, seg=1)
        cyl_axis("duct_hanger_rod", 0.004, 0.015, (hx, -0.25, 0.4425), M["galv"], root, axis="Z", verts=10)

    # 7. Exposed MEP Services: Galvanized Electrical EMT Conduit & Junction Box
    # 25 mm conduit running along Y at x = -0.85 m, supported at Unistrut level (z = 0.350 m)
    cyl_axis("emt_conduit_25mm", 0.0125, 2.36, (-0.85, 0, 0.350), M["galv"], root, axis="Y", verts=16, bev=0.001)
    
    # Stamped steel two-hole saddle conduit clamps securing conduit to Unistrut
    for uy in (-0.60, 0.60):
        std.rbox("conduit_saddle_clamp", (0.035, 0.020, 0.028), (-0.85, uy, 0.350), mat=M["galv"], parent=root, bev=0.001, seg=1)
        hex_nut("clamp_bolt_1", 0.008, 0.005, (-0.85 - 0.015, uy, 0.350), M["galv"], root, axis="Z")
        hex_nut("clamp_bolt_2", 0.008, 0.005, (-0.85 + 0.015, uy, 0.350), M["galv"], root, axis="Z")
        
    # Octagonal galvanized conduit junction box (100x100x50 mm) at (-0.85, 0.0, 0.350)
    std.rbox("octagonal_jbox_body", (0.100, 0.100, 0.050), (-0.85, 0.0, 0.350), mat=M["galv"], parent=root, bev=0.003, seg=2)
    std.rbox("jbox_cover_plate", (0.102, 0.102, 0.002), (-0.85, 0.0, 0.324), mat=M["galv"], parent=root, bev=0.0008, seg=1)
    for bx in (-0.040, 0.040):
        for by in (-0.040, 0.040):
            cyl_axis("jbox_cover_screw", 0.003, 0.001, (-0.85 + bx, 0.0 + by, 0.323), M["steel"], root, axis="Z", verts=8)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()
    
    print("Building false_ceiling (3 variants)...")
    r_gyp = build_gypsum(0.0, M)
    r_grid = build_grid(3.2, M)
    r_open = build_open(6.4, M)
    roots = [r_gyp, r_grid, r_open]
    
    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")
    
    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total false_ceiling tris across all 3 variants: {total_tris}")
    
    # Export .blend and clean .glb deliverable
    st = std.finish("false_ceiling", roots, here=HERE, do_proof=False)
    
    # ------------------------------------------------------------ Strategy A: Per-Variant Hero Row Proof
    # Render a 3:1 (2160x720) contact sheet where each panel focuses on a single variant:
    #   Panel 0: Gypsum Hero (-35°, -20°) showcasing X-ray reveal, downlight, track spot, and shadowline
    #   Panel 1: Grid Hero (0°, -26°) showcasing Prelude T24 grid, tegular tiles, troffer, linear diffuser, and open void
    #   Panel 2: Open Hero (-35°, -18°) showcasing concrete soffit, Unistrut P1000 trapeze, 150mm baffles, linear LED, and spiral duct
    res = int(os.environ.get("PROOF_RES", 720))
    samples = 48 if res >= 720 else 24
    proof_path = os.path.join(HERE, "proof.jpg")
    base = os.path.splitext(proof_path)[0]
    
    print(f"Rendering Strategy A hero proof to {proof_path} (res={res}, samples={samples})...")
    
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
        (r_gyp,  (-35, -20), 0.95, "gypsum_hero"),
        (r_grid, (0, -26),   0.95, "grid_hero"),
        (r_open, (-35, -18), 0.95, "open_hero"),
    ]

    tiles = []

    def ceiling_studio(lo, hi):
        objs = std._studio(lo, hi)
        s = max((hi - lo).length, 0.3)
        cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
        cz = (lo.z + hi.z) / 2
        objs[0].hide_render = True  # Hide floor sweep for under-ceiling camera angles
        def area(name, loc, size_, energy, color):
            l = bpy.data.lights.new(name, "AREA")
            l.shape = "RECTANGLE"
            l.size = size_
            l.size_y = size_ * 0.6
            l.energy = energy
            l.color = color
            o = bpy.data.objects.new(name, l)
            sc.collection.objects.link(o)
            o.location = loc
            d = Vector((cx, cy, cz)) - Vector(loc)
            o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            o.visible_camera = False
            return o
        area("_key_under",  (cx - 1.5 * s, cy - 1.9 * s, lo.z - 1.7 * s), 1.6 * s, 240 * s * s, (1, 0.97, 0.93))
        area("_fill_under", (cx + 2.0 * s, cy - 0.6 * s, lo.z - 0.8 * s), 2.0 * s, 70 * s * s,  (0.93, 0.96, 1))
        area("_rim_under",  (cx + 0.6 * s, cy + 2.2 * s, lo.z - 1.2 * s), 1.0 * s, 120 * s * s, (1, 1, 1))
        return objs

    for i, (rt, (az, el), extra_dist, label) in enumerate(shots):
        # Isolate the variant: hide all other scene objects from render
        descendants = set(std._descendants(rt))
        hide = [o for o in sc.objects if o not in descendants]
        for o in hide:
            o.hide_render = True
        
        lo, hi = std.bbox([rt])
        ceiling_studio(lo, hi)
        
        cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        cam.data.lens = 70
        
        ctr = (lo + hi) / 2
        rad = (hi - lo).length / 2
        dist = rad / math.tan(math.atan(18 / 70)) * 1.15 * extra_dist
        a, e = math.radians(az), math.radians(el)
        cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        
        tile_p = f"{base}_t{i}_{label}.png"
        sc.render.filepath = tile_p
        bpy.ops.render.render(write_still=True)
        tiles.append(tile_p)
        
        # Clean up temporary camera and lights
        for name in list(bpy.data.objects.keys()):
            if name.startswith(("_cam", "_key", "_fill", "_rim", "_studio")):
                ob = bpy.data.objects.get(name)
                if ob:
                    bpy.data.objects.remove(ob, do_unlink=True)
                    
        # Restore render visibility
        for o in hide:
            o.hide_render = False

    # Stitch the 3 panels horizontally with ffmpeg
    ffmpeg_bin = "/opt/homebrew/bin/ffmpeg"
    ins = sum([["-i", t] for t in tiles], [])
    cmd = [ffmpeg_bin, "-v", "error", "-y", *ins, "-filter_complex", f"hstack=inputs={len(tiles)}", "-q:v", "3", proof_path]
    subprocess.run(cmd, check=True)
    
    # Remove temporary tile image files
    for t in tiles:
        if os.path.exists(t):
            os.remove(t)
            
    print(f"FINISHED false_ceiling Strategy A proof: {proof_path}")
    print("FINISHED false_ceiling:", st)

if __name__ == "__main__":
    main()
