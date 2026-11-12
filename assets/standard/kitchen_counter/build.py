"""AVITOR Standard Kit: kitchen_counter (Film 01 Residential Support pack, asset #72).
Architectural Residential Kitchen Worktops, Prep Counters & Islands.

Variants:
  - indian_l_modular_counter: 3200 x 2400 x 900 mm L-shaped modular kitchen counter with 20 mm engineered quartz worktop
                              (waterfall end), undermount stainless double sink, commercial pull-out spray gooseneck faucet
                              in brushed nickel, 4-burner flush glass induction cooktop, and handleless acrylic laminate drawers.
  - galley_prep_counter: 3000 x 650 x 900 mm straight prep run with warm grey Dekton ultra-compact countertop, integrated black
                         granite composite sink, matte black faucet, and fluted oak lower cabinets with integrated LED kickplate lighting.
  - island_breakfast_counter: 2600 x 1100 x 920 mm central kitchen island with Calacatta Gold marble countertop with 300 mm
                              breakfast bar overhang, flush cooktop, under-counter wine fridge slot, and two minimalist counter stools.

Real dimensions:
  - indian_l_modular_counter: 3200 x 2400 x 900 mm (worktop H 900 mm, toe kick 100 mm).
  - galley_prep_counter: 3000 x 650 x 900 mm (worktop H 900 mm).
  - island_breakfast_counter: 2600 x 1100 x 920 mm (stools 420 x 420 x 650 mm seat).
  - Standards: IS 5608 (Modular kitchen standards), EN 1116 (Kitchen furniture dimensions), NKBA Kitchen Planning Guidelines.

Origin: (0, 0, 0) at floor level against back corner / rear wall. Front faces -Y.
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
    # Countertop & Solid Surfaces
    m_quartz_white = std._principled("quartz_engineered_calacatta", S("#EFECE6"), rough=0.10, coat=0.85, noise=0.06)
    m_dekton_warmgrey = std._principled("dekton_ultracompact_grey", S("#76736F"), rough=0.35, coat=0.2, noise=0.08)
    m_calacatta_gold = std._principled("marble_calacatta_gold", S("#EFEBE2"), rough=0.10, coat=0.90, noise=0.06)

    # Cabinetry Finishes
    m_acrylic_charcoal = std._principled("laminate_acrylic_charcoal", S("#27292C"), rough=0.25, coat=0.4, noise=0.04)
    m_fluted_oak = std._principled("wood_fluted_european_oak", S("#C4A982"), rough=0.45, noise=0.08)
    m_lacquer_white = std._principled("lacquer_matte_chalk_white", S("#E8E7E3"), rough=0.30, noise=0.04)
    m_plinth_black = std._principled("plinth_recessed_kickplate", S("#161718"), rough=0.60, noise=0.05)

    # Sinks & Fixtures
    m_stainless = std._principled("steel_stainless_brushed", S("#C9CCCF"), rough=0.22, metal=1.0, noise=0.05)
    m_faucet_nickel = std._principled("nickel_brushed_faucet", S("#B6B0A5"), rough=0.20, metal=1.0, noise=0.03)
    m_faucet_black = std._principled("steel_matte_black_faucet", S("#1C1E20"), rough=0.42, metal=0.85, noise=0.03)
    m_granite_composite = std._principled("composite_black_granite_sink", S("#232426"), rough=0.55, noise=0.10, bump=0.05)

    # Appliances & Glass
    m_glass_induction = std._principled("glass_ceran_induction", S("#121314"), rough=0.04, coat=1.0, noise=0.0)
    m_glass_wine_fridge = std._principled("glass_wine_fridge_door", S("#25282B"), rough=0.06, trans=0.85, ior=1.52, noise=0.0)
    m_burner_marking = std._principled("induction_burner_ring", S("#555A60"), rough=0.3, emis=S("#555A60"), emis_s=1.2, noise=0.0)
    m_led_strip = std._principled("led_warm_kickplate", S("#FFE2AA"), rough=0.5, emis=S("#FFE2AA"), emis_s=6.0, noise=0.0)

    # Bar stool materials
    m_leather_saddle = std._principled("leather_stool_saddle", S("#844F2D"), rough=0.42, coat=0.25, noise=0.05)

    return dict(
        quartz_white=m_quartz_white,
        dekton_warmgrey=m_dekton_warmgrey,
        calacatta_gold=m_calacatta_gold,
        acrylic_charcoal=m_acrylic_charcoal,
        fluted_oak=m_fluted_oak,
        lacquer_white=m_lacquer_white,
        plinth_black=m_plinth_black,
        stainless=m_stainless,
        faucet_nickel=m_faucet_nickel,
        faucet_black=m_faucet_black,
        granite_composite=m_granite_composite,
        glass_induction=m_glass_induction,
        glass_wine_fridge=m_glass_wine_fridge,
        burner_marking=m_burner_marking,
        led_strip=m_led_strip,
        leather_saddle=m_leather_saddle,
    )

# ---------------------------------------------------------------- Variant 1: Indian L-Modular Counter
def build_indian_l_modular_counter(x_off, M):
    """3200 x 2400 x 900 mm L-shaped modular kitchen counter with waterfall quartz worktop."""
    root = std.root("kitchen_counter__indian_l_modular_counter", loc=(x_off, 0, 0))

    # Corner configuration:
    # Main run: along X from X = -1.600 to +1.600 m (Length 3200 mm, Depth 650 mm, Y from 0 to -0.650 m).
    # Return run: along Y from Y = -0.650 to -2.400 m (Length 1750 mm return, Depth 650 mm, at right edge X = +0.950 to +1.600 m).
    # Total footprint: 3200 mm wide x 2400 mm deep x 900 mm high.

    # 1. Recessed Toe Kick / Plinth (Height 100 mm, recessed 60 mm)
    # Main run plinth
    std.rbox("plinth_l_main", (3.120, 0.580, 0.100), (0.000, -0.300, 0.050), mat=M["plinth_black"], parent=root, bev=0.002)
    # Return run plinth
    std.rbox("plinth_l_return", (0.580, 1.700, 0.100), (1.280, -1.500, 0.050), mat=M["plinth_black"], parent=root, bev=0.002)

    # 2. Lower Modular Cabinet Base Units (Z = 0.100 to 0.880 m)
    # Main run cabinet carcass (X: -1.580 to +0.950 m, depth 620 mm, height 780 mm)
    std.rbox("cabinets_main_carcass", (2.530, 0.620, 0.780), (-0.315, -0.320, 0.490), mat=M["acrylic_charcoal"], parent=root, bev=0.003)
    # Modular handleless drawer faces on main run (4 columns of 2 deep drawers)
    c_w = 0.600
    for col, cx in enumerate((-1.250, -0.630, -0.010, 0.610)):
        for row, rz in enumerate((0.290, 0.680)):
            std.rbox(f"drawer_face_main_{col}_{row}", (c_w - 0.010, 0.020, 0.370), (cx, -0.640, rz), mat=M["acrylic_charcoal"], parent=root, bev=0.003)
            # Recessed J-pull aluminum finger rail channel
            std.rbox(f"jpull_rail_{col}_{row}", (c_w - 0.010, 0.025, 0.020), (cx, -0.635, rz + 0.180), mat=M["stainless"], parent=root, bev=0.001)

    # Return run cabinet carcass (X: +0.960 to +1.580 m, Y: -0.650 to -2.360 m)
    std.rbox("cabinets_return_carcass", (0.620, 1.710, 0.780), (1.270, -1.505, 0.490), mat=M["acrylic_charcoal"], parent=root, bev=0.003)
    # Return run drawer faces
    for row_ret, ry in enumerate((-1.000, -1.600, -2.150)):
        std.rbox(f"drawer_face_ret_{row_ret}", (0.020, 0.530, 0.760), (0.950, ry, 0.490), mat=M["acrylic_charcoal"], parent=root, bev=0.003)
        std.rbox(f"jpull_ret_{row_ret}", (0.025, 0.530, 0.020), (0.955, ry, 0.865), mat=M["stainless"], parent=root, bev=0.001)

    # 3. 20 mm Engineered Quartz Countertop with Waterfall Edge (Z = 0.880 to 0.900 m)
    # Main horizontal slab
    std.rbox("quartz_top_main", (2.550, 0.650, 0.020), (-0.325, -0.325, 0.890), mat=M["quartz_white"], parent=root, bev=0.003)
    # Return horizontal slab
    std.rbox("quartz_top_return", (0.650, 2.400, 0.020), (1.275, -1.200, 0.890), mat=M["quartz_white"], parent=root, bev=0.003)
    # Waterfall vertical end slab (on the exposed left end at X = -1.600 m, from Z = 0 to 0.900 m)
    std.rbox("quartz_waterfall_left", (0.020, 0.650, 0.900), (-1.600, -0.325, 0.450), mat=M["quartz_white"], parent=root, bev=0.003)

    # 4. Undermount Double Stainless Steel Sink (at X = -0.500 m, Y = -0.325 m)
    # Left bowl (380 x 420 x 200 mm depth)
    std.rbox("sink_bowl_left", (0.380, 0.420, 0.180), (-0.720, -0.325, 0.790), mat=M["stainless"], parent=root, bev=0.015, seg=3)
    # Right bowl (380 x 420 x 200 mm depth)
    std.rbox("sink_bowl_right", (0.380, 0.420, 0.180), (-0.300, -0.325, 0.790), mat=M["stainless"], parent=root, bev=0.015, seg=3)
    # Drain strainers
    cyl_axis("sink_drain_l", 0.045, 0.010, (-0.720, -0.325, 0.702), mat=M["stainless"], parent=root, axis="Z", verts=20)
    cyl_axis("sink_drain_r", 0.045, 0.010, (-0.300, -0.325, 0.702), mat=M["stainless"], parent=root, axis="Z", verts=20)

    # Commercial Pull-Out Spray Gooseneck Faucet (Brushed Nickel)
    # Faucet base pillar
    cyl_axis("faucet_base", 0.024, 0.120, (-0.510, -0.100, 0.960), mat=M["faucet_nickel"], parent=root, axis="Z", verts=20, bev=0.002)
    # Curved gooseneck spout tube
    std.rbox("faucet_spout_vert", (0.020, 0.020, 0.280), (-0.510, -0.100, 1.100), mat=M["faucet_nickel"], parent=root, bev=0.004)
    std.rbox("faucet_spout_top",  (0.020, 0.180, 0.020), (-0.510, -0.190, 1.240), mat=M["faucet_nickel"], parent=root, bev=0.004)
    cyl_axis("faucet_spray_head", 0.016, 0.060, (-0.510, -0.270, 1.180), mat=M["faucet_nickel"], parent=root, axis="Z", verts=16, bev=0.002)
    # Single-lever mixer handle
    cyl_axis("faucet_handle", 0.008, 0.080, (-0.460, -0.100, 0.980), mat=M["faucet_nickel"], parent=root, axis="X", verts=12)

    # 5. 4-Burner Flush Glass Induction Cooktop (at X = 0.450 m, Y = -0.325 m, size 800 x 520 mm)
    std.rbox("induction_glass_plate", (0.800, 0.520, 0.006), (0.450, -0.325, 0.903), mat=M["glass_induction"], parent=root, bev=0.002)
    # 4 Induction burner rings
    burner_coords = [(-0.18, -0.12, 0.090), (-0.18, 0.12, 0.075), (0.18, -0.12, 0.105), (0.18, 0.12, 0.075)]
    for bi, (bx, by, br) in enumerate(burner_coords):
        cyl_axis(f"burner_ring_{bi}", br, 0.002, (0.450 + bx, -0.325 + by, 0.906), mat=M["burner_marking"], parent=root, axis="Z", verts=28)
    # Touch control panel zone
    std.rbox("cooktop_touch_ui", (0.240, 0.050, 0.002), (0.450, -0.540, 0.906), mat=M["burner_marking"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 2: Galley Prep Counter
def build_galley_prep_counter(x_off, M):
    """3000 x 650 x 900 mm straight prep run with warm grey Dekton top and fluted oak lower cabinets."""
    root = std.root("kitchen_counter__galley_prep_counter", loc=(x_off, 0, 0))

    # 1. Recessed LED-Illuminated Kickplate Plinth (Height 100 mm, recessed 60 mm)
    std.rbox("galley_plinth", (2.960, 0.570, 0.100), (0, -0.300, 0.050), mat=M["plinth_black"], parent=root, bev=0.002)
    # Integrated warm LED kickplate strip
    std.rbox("galley_led_strip", (2.940, 0.010, 0.012), (0, -0.575, 0.090), mat=M["led_strip"], parent=root)

    # 2. Fluted European Oak Lower Cabinets (Z = 0.100 to 0.880 m, depth 620 mm)
    std.rbox("galley_cabinet_carcass", (2.980, 0.620, 0.780), (0, -0.325, 0.490), mat=M["fluted_oak"], parent=root, bev=0.003)
    # 5 Front Door / Drawer Panels with vertical fluting
    panel_w = 0.590
    for pi in range(5):
        px = -1.180 + pi * panel_w
        # Base door slab
        std.rbox(f"galley_door_{pi}", (panel_w - 0.008, 0.020, 0.770), (px, -0.640, 0.490), mat=M["fluted_oak"], parent=root, bev=0.002)
        # Vertical acoustic micro-flutes on door face (8 flutes per door)
        for fi in range(8):
            fx = px - (panel_w / 2) + 0.040 + fi * 0.070
            std.rbox(f"flute_{pi}_{fi}", (0.040, 0.008, 0.760), (fx, -0.652, 0.490), mat=M["fluted_oak"], parent=root, bev=0.002)
        # Recessed blackened finger-pull reveal at top
        std.rbox(f"galley_pull_reveal_{pi}", (panel_w - 0.008, 0.025, 0.020), (px, -0.635, 0.865), mat=M["plinth_black"], parent=root, bev=0.001)

    # 3. 20 mm Warm Grey Dekton Ultra-Compact Countertop (3000 x 650 x 20 mm, Z = 0.880 to 0.900 m)
    std.rbox("dekton_worktop", (3.000, 0.650, 0.020), (0, -0.325, 0.890), mat=M["dekton_warmgrey"], parent=root, bev=0.003)

    # 4. Integrated Black Composite Granite Sink (720 x 440 x 220 mm at X = 0.400 m)
    std.rbox("granite_sink_basin", (0.720, 0.440, 0.200), (0.400, -0.325, 0.780), mat=M["granite_composite"], parent=root, bev=0.015, seg=3)
    cyl_axis("granite_sink_drain", 0.050, 0.010, (0.400, -0.325, 0.682), mat=M["stainless"], parent=root, axis="Z", verts=20)

    # Modern Minimalist Matte Black Single-Lever Mixer
    cyl_axis("black_faucet_base", 0.022, 0.140, (0.400, -0.090, 0.970), mat=M["faucet_black"], parent=root, axis="Z", verts=20, bev=0.002)
    std.rbox("black_faucet_neck", (0.018, 0.018, 0.250), (0.400, -0.090, 1.095), mat=M["faucet_black"], parent=root, bev=0.003)
    std.rbox("black_faucet_arm",  (0.018, 0.160, 0.018), (0.400, -0.170, 1.220), mat=M["faucet_black"], parent=root, bev=0.003)
    cyl_axis("black_faucet_aerator", 0.014, 0.040, (0.400, -0.240, 1.180), mat=M["faucet_black"], parent=root, axis="Z", verts=16)
    cyl_axis("black_faucet_lever", 0.007, 0.075, (0.445, -0.090, 0.990), mat=M["faucet_black"], parent=root, axis="X", verts=12)

    return root

# ---------------------------------------------------------------- Variant 3: Island Breakfast Counter
def build_island_breakfast_counter(x_off, M):
    """2600 x 1100 x 920 mm central kitchen island with Calacatta Gold marble top and 2 stools."""
    root = std.root("kitchen_counter__island_breakfast_counter", loc=(x_off, 0, 0))

    # Island layout:
    # Cabinet base: 2500 x 780 mm (Z = 0 to 0.880 m), leaving 300 mm breakfast bar seating overhang on front (-Y side).
    # Countertop: 2600 x 1100 x 40 mm (Z = 0.880 to 0.920 m).

    # 1. Recessed Island Plinth (Height 100 mm)
    std.rbox("island_plinth", (2.420, 0.720, 0.100), (0, 0.110, 0.050), mat=M["plinth_black"], parent=root, bev=0.002)

    # 2. Working Side & End Cabinetry (Chalk White Lacquer, Z = 0.100 to 0.880 m)
    std.rbox("island_base_carcass", (2.500, 0.780, 0.780), (0, 0.110, 0.490), mat=M["lacquer_white"], parent=root, bev=0.003)

    # Integrated Under-Counter Wine Refrigerator Slot (at X = -0.750 m, front facing +Y)
    # Stainless door frame
    std.rbox("wine_fridge_frame", (0.590, 0.030, 0.760), (-0.750, 0.505, 0.490), mat=M["stainless"], parent=root, bev=0.004)
    # Double glazed tinted glass door
    std.rbox("wine_fridge_glass", (0.500, 0.015, 0.680), (-0.750, 0.505, 0.490), mat=M["glass_wine_fridge"], parent=root)
    # Stainless slim bar handle
    cyl_axis("wine_fridge_handle", 0.008, 0.450, (-0.490, 0.535, 0.490), mat=M["stainless"], parent=root, axis="Z", verts=12)
    # Interior wooden beech wine racks visible through glass
    for wi in range(4):
        std.rbox(f"wine_rack_{wi}", (0.480, 0.450, 0.018), (-0.750, 0.260, 0.240 + wi * 0.140), mat=M["fluted_oak"], parent=root, bev=0.002)

    # Storage drawers on remainder of island
    for col, cx in enumerate((0.000, 0.700)):
        for row, rz in enumerate((0.280, 0.660)):
            std.rbox(f"island_drawer_{col}_{row}", (0.640, 0.020, 0.350), (cx, 0.505, rz), mat=M["lacquer_white"], parent=root, bev=0.003)
            std.rbox(f"island_pull_{col}_{row}", (0.120, 0.015, 0.012), (cx, 0.520, rz + 0.120), mat=M["stainless"], parent=root, bev=0.001)

    # Seating knee-well modesty panel facing -Y (Z = 0.100 to 0.880 m at Y = -0.280 m)
    std.rbox("kneewell_panel", (2.500, 0.020, 0.780), (0, -0.280, 0.490), mat=M["lacquer_white"], parent=root, bev=0.002)

    # 3. 40 mm Calacatta Gold Marble Island Countertop (2600 x 1100 x 40 mm, Z = 0.880 to 0.920 m)
    std.rbox("calacatta_island_top", (2.600, 1.100, 0.040), (0, 0.000, 0.900), mat=M["calacatta_gold"], parent=root, bev=0.006, seg=3)

    # 4. Flush Ceramic Induction Hob on Island (Size 780 x 400 mm at X = 0.450 m, Y = 0.200 m)
    std.rbox("island_hob_glass", (0.780, 0.400, 0.006), (0.450, 0.200, 0.923), mat=M["glass_induction"], parent=root, bev=0.002)
    for bi, bx in enumerate((-0.240, 0.000, 0.240)):
        cyl_axis(f"island_burner_{bi}", 0.085, 0.002, (0.450 + bx, 0.200, 0.926), mat=M["burner_marking"], parent=root, axis="Z", verts=28)

    # 5. 2 Minimalist Architectural Counter Stools (Tucked under the 300 mm overhang)
    for si, sx in enumerate((-0.450, 0.450)):
        sp = bpy.data.objects.new(f"counter_stool_{si+1}", None)
        sp.empty_display_type = "PLAIN_AXES"
        sp.location = (sx, -0.720, 0.0)
        bpy.context.scene.collection.objects.link(sp)
        sp.parent = root

        # Matte black steel sled frame (380 x 380 mm footprint, height 640 mm)
        for lx, ly in ((-0.17, -0.17), (0.17, -0.17), (-0.17, 0.17), (0.17, 0.17)):
            cyl_axis(f"stool_leg_{si}_{lx}_{ly}", 0.008, 0.630, (lx, ly, 0.315), mat=M["faucet_black"], parent=sp, axis="Z", verts=16, bev=0.001)
        # Footrest stretcher ring (at Z = 0.220 m)
        std.rbox(f"stool_footrest_{si}", (0.340, 0.340, 0.012), (0, 0, 0.220), mat=M["faucet_black"], parent=sp, bev=0.002)
        # Padded saddle leather seat cushion (380 x 360 x 50 mm at Z = 0.650 m)
        std.rbox(f"stool_seat_{si}", (0.380, 0.360, 0.050), (0, 0, 0.650), mat=M["leather_saddle"], parent=sp, bev=0.015, seg=3)
        # Low minimalist lumbar lip (Z = 0.680 to 0.740 m)
        std.rbox(f"stool_lip_{si}", (0.340, 0.024, 0.080), (0, 0.170, 0.700), mat=M["leather_saddle"], parent=sp, bev=0.008)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building kitchen_counter (3 variants)...")
    r_lmod = build_indian_l_modular_counter(0.0, M)
    r_galley = build_galley_prep_counter(3.8, M)
    r_island = build_island_breakfast_counter(7.4, M)
    roots = [r_lmod, r_galley, r_island]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total kitchen_counter tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("kitchen_counter", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED kitchen_counter: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
