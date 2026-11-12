"""AVITOR Standard Kit: bathroom_set (Film 01 Residential Support pack, asset #74).
Architectural Residential Bathroom Suites, Wet Rooms & Sanitary Ware.

Variants:
  - luxury_walkin_wetroom: 3000 x 1800 x 2400 mm complete wet room with 10 mm frameless fluted glass walk-in shower partition,
                           ceiling-flush 400 mm rain shower head + hand shower, wall-hung rimless WC with concealed Geberit in-wall
                           cistern and brushed champagne gold dual-flush actuator plate, and tile-insert linear floor drain.
  - scandinavian_spa_bath: 2800 x 1600 x 2400 mm with freestanding matte white stone composite soaking tub with floor-mounted
                           tub filler, walk-in shower with black grid frame, and wall-hung toilet.
  - compact_apartment_suite: 2400 x 1500 x 2400 mm efficient high-rise ensuite layout with sliding glass shower enclosure,
                             chrome thermostatic mixer column, back-to-wall toilet suite, and chrome towel ladder.

Real dimensions:
  - luxury_walkin_wetroom: 3000 x 1800 x 2400 mm.
  - scandinavian_spa_bath: 2800 x 1600 x 2400 mm (tub 1700 x 800 x 580 mm).
  - compact_apartment_suite: 2400 x 1500 x 2400 mm (shower 1000 x 1000 mm, ladder 500 x 1200 mm).
  - Standards: EN 997 (WC pans & suites), ASME A112.19.2 (Ceramic Plumbing Fixtures), EN 14428 (Shower enclosures), BS 6465.

Origin: (0, 0, 0) at floor level against back wall (wall at Y = 0, bathroom extends into -Y, front faces -Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=32, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def mats():
    S = std._srgb
    # Tiling & Structural Walls
    m_tile_limestone = std._principled("tile_limestone_honed", S("#DDD7CB"), rough=0.45, noise=0.08, bump=0.04)
    m_tile_terrazzo = std._principled("tile_terrazzo_spa", S("#BEB9AF"), rough=0.38, coat=0.3, noise=0.10)
    m_tile_carrara = std._principled("marble_carrara_tile", S("#ECECE8"), rough=0.15, coat=0.8, noise=0.06)
    m_wall_plaster = std._principled("wall_plaster_warm", S("#ECEBE6"), rough=0.65, noise=0.05)

    # Glass Partitions
    m_glass_fluted = std._principled("glass_reeded_fluted", (0.95, 0.98, 0.96), rough=0.08, trans=0.92, ior=1.52, noise=0.0)
    m_glass_clear = std._principled("glass_clear_frameless", (0.98, 0.98, 0.98), rough=0.015, trans=0.96, ior=1.52, noise=0.0)

    # Ceramics & Composites
    m_ceramic_white = std._principled("ceramic_sanitary_gloss_white", S("#F4F4F1"), rough=0.12, coat=0.8, noise=0.02)
    m_stone_matte_white = std._principled("composite_stone_matte_white", S("#EEEEEC"), rough=0.25, coat=0.35, noise=0.03)

    # Metals & Trim
    m_brass_champagne = std._principled("brass_champagne_brushed", S("#C9A658"), rough=0.22, metal=1.0, noise=0.03)
    m_steel_black = std._principled("steel_black_sanitary", S("#1C1E20"), rough=0.42, metal=0.85, noise=0.03)
    m_chrome = std._principled("chrome_polished_sanitary", S("#E6E8EA"), rough=0.05, metal=1.0, noise=0.02)
    m_stainless = std._principled("steel_stainless_drain", S("#C9CCCF"), rough=0.24, metal=1.0, noise=0.04)

    return dict(
        tile_limestone=m_tile_limestone,
        tile_terrazzo=m_tile_terrazzo,
        tile_carrara=m_tile_carrara,
        wall_plaster=m_wall_plaster,
        glass_fluted=m_glass_fluted,
        glass_clear=m_glass_clear,
        ceramic_white=m_ceramic_white,
        stone_matte_white=m_stone_matte_white,
        brass_champagne=m_brass_champagne,
        steel_black=m_steel_black,
        chrome=m_chrome,
        stainless=m_stainless,
    )

# ---------------------------------------------------------------- Variant 1: Luxury Walk-In Wetroom
def build_luxury_walkin_wetroom(x_off, M):
    """3000 x 1800 x 2400 mm complete wet room with fluted glass, rain shower, wall-hung WC & linear drain."""
    root = std.root("bathroom_set__luxury_walkin_wetroom", loc=(x_off, 0, 0))

    # 1. Architectural Floor & Back Wall
    # Honed limestone floor slab (3000 x 1800 x 40 mm)
    std.rbox("wetroom_floor", (3.000, 1.800, 0.040), (0, -0.900, 0.020), mat=M["tile_limestone"], parent=root, bev=0.003)
    # Back wall slab (3000 x 80 x 2400 mm)
    std.rbox("wetroom_back_wall", (3.000, 0.080, 2.400), (0, -0.040, 1.200), mat=M["tile_limestone"], parent=root, bev=0.003)
    # Left wet zone side wall (80 x 1800 x 2400 mm)
    std.rbox("wetroom_side_wall_l", (0.080, 1.800, 2.400), (-1.460, -0.900, 1.200), mat=M["tile_limestone"], parent=root, bev=0.003)

    # Tile-Insert Stainless Steel Linear Floor Drain (1000 x 80 x 25 mm, set along left wall at Y = -0.900 m)
    std.rbox("linear_floor_drain", (0.080, 1.000, 0.015), (-1.350, -0.900, 0.045), mat=M["stainless"], parent=root, bev=0.002)

    # 2. 10 mm Frameless Fluted Reeded Glass Walk-In Shower Partition (1200 x 10 x 2100 mm at X = -0.300 m)
    std.rbox("fluted_glass_screen", (0.012, 1.200, 2.100), (-0.300, -0.900, 1.090), mat=M["glass_fluted"], parent=root, bev=0.002)
    # Brushed Champagne Gold floor channel profile
    std.rbox("glass_floor_channel", (0.024, 1.200, 0.024), (-0.300, -0.900, 0.052), mat=M["brass_champagne"], parent=root, bev=0.002)
    # Wall/Ceiling stabilizing brace rod (Ø16 mm brass tube at Z = 2.120 m)
    cyl_axis("glass_brace_rod", 0.008, 0.900, (-0.850, -0.900, 2.120), mat=M["brass_champagne"], parent=root, axis="X", verts=16)

    # 3. Ceiling-Flush Rain Shower & Thermostatic Mixer Station (Shower Zone at X = -0.900 m)
    # Ceiling-flush 400 x 400 mm square rain shower plate (Z = 2.380 m)
    std.rbox("rain_shower_plate", (0.400, 0.400, 0.015), (-0.900, -0.900, 2.390), mat=M["brass_champagne"], parent=root, bev=0.003)
    # Micro silicone spray nozzle grid
    for nxi in (-0.12, 0.0, 0.12):
        for nyi in (-0.12, 0.0, 0.12):
            cyl_axis(f"rain_nozzle_{nxi}_{nyi}", 0.004, 0.006, (-0.900 + nxi, -0.900 + nyi, 2.380), mat=M["brass_champagne"], parent=root, axis="Z", verts=8)

    # Wall-mounted thermostatic shower mixer trim plate (Z = 1.050 m on back wall)
    std.rbox("shower_mixer_plate", (0.160, 0.012, 0.320), (-0.900, -0.086, 1.050), mat=M["brass_champagne"], parent=root, bev=0.002)
    cyl_axis("mixer_knob_temp", 0.022, 0.035, (-0.900, -0.100, 1.130), mat=M["brass_champagne"], parent=root, axis="Y", verts=20, bev=0.002)
    cyl_axis("mixer_knob_vol",  0.022, 0.035, (-0.900, -0.100, 0.970), mat=M["brass_champagne"], parent=root, axis="Y", verts=20, bev=0.002)

    # Slender Hand Shower Wand & Hose
    cyl_axis("hand_shower_wand", 0.012, 0.220, (-0.680, -0.120, 1.080), mat=M["brass_champagne"], parent=root, axis="Z", verts=16, bev=0.003)
    cyl_axis("hand_shower_bracket", 0.018, 0.050, (-0.680, -0.095, 1.040), mat=M["brass_champagne"], parent=root, axis="Y", verts=16)

    # 4. Concealed In-Wall Cistern & Wall-Hung Rimless WC Suite (Toilet Zone at X = +0.800 m)
    # In-wall cistern bump-out ledge (width 900 mm, depth 160 mm, height 1180 mm)
    std.rbox("cistern_wall_ledge", (0.900, 0.160, 1.180), (0.800, -0.160, 0.590), mat=M["tile_limestone"], parent=root, bev=0.003)
    # Recessed shelf ledge cap in brushed brass
    std.rbox("cistern_shelf_cap", (0.900, 0.165, 0.015), (0.800, -0.160, 1.185), mat=M["brass_champagne"], parent=root, bev=0.002)

    # Geberit Sigma-Style Dual-Flush Actuator Plate in Brushed Champagne Gold (246 x 164 mm at Z = 0.950 m)
    std.rbox("flush_actuator_plate", (0.246, 0.010, 0.164), (0.800, -0.245, 0.950), mat=M["brass_champagne"], parent=root, bev=0.002)
    # Dual flush buttons (round buttons)
    cyl_axis("flush_btn_half", 0.028, 0.008, (0.760, -0.252, 0.950), mat=M["brass_champagne"], parent=root, axis="Y", verts=20)
    cyl_axis("flush_btn_full", 0.036, 0.008, (0.840, -0.252, 0.950), mat=M["brass_champagne"], parent=root, axis="Y", verts=20)

    # Wall-Hung Rimless Ceramic WC Bowl (360 x 540 x 360 mm, cantilevered at Z = 0.420 m rim height)
    # Outer bowl hull
    bm_wc = bmesh.new()
    bmesh.ops.create_cone(bm_wc, cap_ends=True, cap_tris=False, segments=28, radius1=0.180, radius2=0.180, depth=0.350)
    ob_wc = std._mesh_obj("wall_hung_wc_bowl", bm_wc, M["ceramic_white"], root)
    ob_wc.location = (0.800, -0.510, 0.285)
    std.bevel(ob_wc, 0.020, 3)
    # Soft-close ultra-thin toilet seat & lid
    std.rbox("wc_seat_lid", (0.360, 0.480, 0.025), (0.800, -0.500, 0.420), mat=M["ceramic_white"], parent=root, bev=0.008, seg=3)

    return root

# ---------------------------------------------------------------- Variant 2: Scandinavian Spa Bath
def build_scandinavian_spa_bath(x_off, M):
    """2800 x 1600 x 2400 mm spa bath with freestanding soaking tub, floor-mounted filler, & grid shower."""
    root = std.root("bathroom_set__scandinavian_spa_bath", loc=(x_off, 0, 0))

    # 1. Architectural Floor & Back Wall
    std.rbox("spa_floor", (2.800, 1.600, 0.040), (0, -0.800, 0.020), mat=M["tile_terrazzo"], parent=root, bev=0.003)
    std.rbox("spa_back_wall", (2.800, 0.080, 2.400), (0, -0.040, 1.200), mat=M["tile_terrazzo"], parent=root, bev=0.003)

    # 2. Freestanding Matte White Stone Composite Soaking Tub (1700 x 800 x 580 mm, at X = -0.500 m)
    # Outer tub organic oval hull
    bm_tub = bmesh.new()
    n_pts = 40
    tb_b = []
    tb_t = []
    for i in range(n_pts):
        th = 2 * math.pi * i / n_pts
        # Oval dimensions: length 1700 mm (X), width 800 mm (Y)
        bx = 0.720 * math.cos(th)
        by = 0.340 * math.sin(th)
        tx = 0.850 * math.cos(th)
        ty = 0.400 * math.sin(th)
        tb_b.append(bm_tub.verts.new((bx, by, 0.040)))
        tb_t.append(bm_tub.verts.new((tx, ty, 0.580)))
    bm_tub.faces.new(tb_b[::-1])
    bm_tub.faces.new(tb_t)
    for i in range(n_pts):
        i_next = (i + 1) % n_pts
        bm_tub.faces.new([tb_b[i], tb_b[i_next], tb_t[i_next], tb_t[i]])
    ob_tub = std._mesh_obj("freestanding_soaking_tub", bm_tub, M["stone_matte_white"], root, smooth=True)
    ob_tub.location = (-0.500, -0.850, 0.0)
    std.bevel(ob_tub, 0.018, 3)

    # Chrome / White pop-up tub drain
    cyl_axis("tub_drain_plug", 0.038, 0.006, (-0.500, -0.850, 0.060), mat=M["chrome"], parent=root, axis="Z", verts=20)

    # Floor-Mounted Freestanding Matte Black Tub Filler Column
    cyl_axis("tub_filler_column", 0.022, 0.880, (-0.500, -0.320, 0.440), mat=M["steel_black"], parent=root, axis="Z", verts=20, bev=0.002)
    # Gooseneck spout arching over tub rim
    std.rbox("tub_filler_spout", (0.020, 0.220, 0.020), (-0.500, -0.420, 0.900), mat=M["steel_black"], parent=root, bev=0.003)
    cyl_axis("tub_filler_wand", 0.010, 0.200, (-0.440, -0.320, 0.780), mat=M["steel_black"], parent=root, axis="Z", verts=14)

    # 3. Walk-In Shower with Black Crittall-Style Grid Frame Screen (at X = +0.650 m)
    # Clear glass pane (950 x 8 x 2050 mm)
    std.rbox("grid_glass_pane", (0.008, 0.950, 2.050), (0.650, -0.750, 1.065), mat=M["glass_clear"], parent=root)
    # Outer black perimeter frame
    std.rbox("grid_frame_rim", (0.024, 0.960, 2.060), (0.650, -0.750, 1.065), mat=M["steel_black"], parent=root, bev=0.002)
    # 2 Horizontal and 1 Vertical black grid mullions
    for gz in (0.750, 1.400):
        std.rbox(f"grid_mullion_h_{gz}", (0.018, 0.950, 0.016), (0.650, -0.750, gz), mat=M["steel_black"], parent=root, bev=0.001)
    std.rbox("grid_mullion_v", (0.018, 0.016, 2.050), (0.650, -0.750, 1.065), mat=M["steel_black"], parent=root, bev=0.001)

    # Overhead round matte black shower head (Ø240 mm on wall arm at Z = 2.150 m)
    cyl_axis("black_shower_head", 0.120, 0.018, (1.050, -0.650, 2.150), mat=M["steel_black"], parent=root, axis="Z", verts=28, bev=0.002)
    cyl_axis("black_shower_arm", 0.010, 0.450, (1.050, -0.300, 2.220), mat=M["steel_black"], parent=root, axis="Y", verts=16)

    return root

# ---------------------------------------------------------------- Variant 3: Compact Apartment Suite
def build_compact_apartment_suite(x_off, M):
    """2400 x 1500 x 2400 mm ensuite with sliding glass shower, chrome column, back-to-wall WC, & towel ladder."""
    root = std.root("bathroom_set__compact_apartment_suite", loc=(x_off, 0, 0))

    # 1. Architectural Floor & Back Wall
    std.rbox("compact_floor", (2.400, 1.500, 0.040), (0, -0.750, 0.020), mat=M["tile_carrara"], parent=root, bev=0.003)
    std.rbox("compact_back_wall", (2.400, 0.080, 2.400), (0, -0.040, 1.200), mat=M["tile_carrara"], parent=root, bev=0.003)

    # 2. Corner Sliding Glass Shower Enclosure (1000 x 1000 x 2000 mm at X = -0.700 m)
    # Low-profile white acrylic shower tray (1000 x 1000 x 45 mm)
    std.rbox("acrylic_shower_tray", (1.000, 1.000, 0.045), (-0.700, -0.540, 0.0425), mat=M["ceramic_white"], parent=root, bev=0.004)
    # Chrome sliding door frame & glass panels
    std.rbox("shower_glass_front", (1.000, 0.008, 1.950), (-0.700, -1.040, 1.040), mat=M["glass_clear"], parent=root)
    std.rbox("shower_glass_side",  (0.008, 1.000, 1.950), (-0.200, -0.540, 1.040), mat=M["glass_clear"], parent=root)
    # Polished chrome corner profiles
    std.rbox("shower_chrome_corner", (0.030, 0.030, 1.960), (-0.200, -1.040, 1.040), mat=M["chrome"], parent=root, bev=0.002)

    # Chrome Thermostatic Mixer Shower Column (on back wall inside shower at X = -0.700 m)
    cyl_axis("chrome_shower_rail", 0.012, 1.100, (-0.700, -0.075, 1.650), mat=M["chrome"], parent=root, axis="Z", verts=16)
    cyl_axis("chrome_shower_head", 0.110, 0.016, (-0.700, -0.280, 2.180), mat=M["chrome"], parent=root, axis="Z", verts=24, bev=0.002)
    # Thermostatic mixer bar (horizontal cylinder at Z = 1.050 m)
    cyl_axis("chrome_mixer_bar", 0.020, 0.280, (-0.700, -0.075, 1.050), mat=M["chrome"], parent=root, axis="X", verts=16)

    # 3. Back-to-Wall Toilet Suite (at X = +0.350 m)
    # Ceramic close-coupled cistern (380 x 180 x 420 mm at Z = 0.400 to 0.820 m)
    std.rbox("btw_cistern_tank", (0.380, 0.180, 0.420), (0.350, -0.130, 0.610), mat=M["ceramic_white"], parent=root, bev=0.015, seg=3)
    # Dual chrome top flush buttons
    cyl_axis("btw_top_flush_btn", 0.026, 0.008, (0.350, -0.130, 0.824), mat=M["chrome"], parent=root, axis="Z", verts=20)
    # Toilet pan / bowl (380 x 520 x 400 mm)
    std.rbox("btw_toilet_pan", (0.380, 0.520, 0.400), (0.350, -0.420, 0.200), mat=M["ceramic_white"], parent=root, bev=0.025, seg=3)

    # 4. Heated Chrome Towel Ladder (Mounted on right wall at X = +1.050 m, Z = 0.600 to 1.800 m)
    # Dual vertical chrome riser tubes (H = 1200 mm)
    for ly in (-0.300, -0.750):
        cyl_axis(f"ladder_riser_{ly}", 0.014, 1.200, (1.050, ly, 1.200), mat=M["chrome"], parent=root, axis="Z", verts=16)
    # 8 Horizontal heating rungs
    for ri in range(8):
        rz = 0.680 + ri * 0.150
        cyl_axis(f"ladder_rung_{ri}", 0.010, 0.450, (1.050, -0.525, rz), mat=M["chrome"], parent=root, axis="Y", verts=14)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building bathroom_set (3 variants)...")
    r_wetroom = build_luxury_walkin_wetroom(0.0, M)
    r_spa     = build_scandinavian_spa_bath(3.5, M)
    r_compact = build_compact_apartment_suite(6.8, M)
    roots = [r_wetroom, r_spa, r_compact]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total bathroom_set tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("bathroom_set", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED bathroom_set: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
