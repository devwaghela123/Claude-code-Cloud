"""AVITOR Standard Kit: gym_rack (Tier 4 Salon / Spa / Gym pack, asset #46).
Strength training half rack, dumbbell saddle rack, and modular fitness storage station.

Variants:
  - power_half_rack: Commercial 75x75 mm steel tube half rack with multi-grip pull-up bar, J-cups, safety spotter arms,
                     Olympic barbell with competition color bumper plates, and rear plate storage horns.
  - dumbbell_tier: 3-tier commercial heavy-duty angled dumbbell saddle rack with rubber hex dumbbells
                   (pairs from 5 kg to 30 kg) with knurled chrome handles and protective thermoplastic saddles.
  - modular_storage: Functional fitness modular storage rig holding cast iron kettlebells, textured slam balls,
                     high-density foam rollers, and hanging resistance bands.

Real dimensions:
  - power_half_rack: ~1350 x 1400 x 2250 mm (barbell width 2200 mm).
  - dumbbell_tier: ~1600 x 750 x 880 mm.
  - modular_storage: ~1500 x 650 x 1850 mm.
  - Rogue Fitness Monster Lite / Eleiko Prestera / Hammer Strength HD Elite standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (lifter faces +Y, barbell and dumbbell racks face -Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=32, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Heavy Steel Rigs
    m_steel_black = std._principled("steel_rack_powder_black", S("#1B1C1E"), rough=0.45, noise=0.04)
    m_steel_charcoal = std._principled("steel_rack_charcoal", S("#27292C"), rough=0.40, noise=0.03)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_aluminum = std._principled("aluminum_knurled", S("#B8BBBE"), rough=0.30, metal=0.9)

    # Plates & Rubbers
    m_rubber_black = std._principled("rubber_hex_bumper", S("#141415"), rough=0.70, noise=0.06)
    m_plate_red = std._principled("bumper_plate_red_25kg", S("#C8242A"), rough=0.60)
    m_plate_blue = std._principled("bumper_plate_blue_20kg", S("#1E56A0"), rough=0.60)
    m_plate_yellow = std._principled("bumper_plate_yellow_15kg", S("#D8A018"), rough=0.60)
    m_plate_green = std._principled("bumper_plate_green_10kg", S("#248A3D"), rough=0.60)

    # Accessories
    m_kettlebell_iron = std._principled("cast_iron_kettlebell", S("#1E1F21"), rough=0.55, noise=0.08)
    m_slamball_leather = std._principled("medicine_ball_leather", S("#161718"), rough=0.65, noise=0.08)
    m_foam_roller = std._principled("foam_roller_eva", S("#2C3E50"), rough=0.75, noise=0.10)
    m_band_red = std._principled("resistance_band_red", S("#D63031"), rough=0.40)
    m_band_black = std._principled("resistance_band_black", S("#2D3436"), rough=0.45)
    m_saddle_poly = std._principled("dumbbell_saddle_poly", S("#111213"), rough=0.50)

    return dict(
        steel_black=m_steel_black,
        steel_charcoal=m_steel_charcoal,
        chrome=m_chrome,
        stainless=m_stainless,
        aluminum=m_aluminum,
        rubber_black=m_rubber_black,
        plate_red=m_plate_red,
        plate_blue=m_plate_blue,
        plate_yellow=m_plate_yellow,
        plate_green=m_plate_green,
        kettlebell_iron=m_kettlebell_iron,
        slamball_leather=m_slamball_leather,
        foam_roller=m_foam_roller,
        band_red=m_band_red,
        band_black=m_band_black,
        saddle_poly=m_saddle_poly,
    )

# ---------------------------------------------------------------- Variant 1: Power Half Rack
def build_power_half_rack(x_off, M):
    root = std.root("gym_rack__power_half_rack", loc=(x_off, 0, 0))

    # 1. 75 x 75 mm Steel Tube Base Chassis (1350 x 1300 x 75 mm on floor, Z = 0.000 to 0.075 m)
    # Side ground tubes
    for bx in (-0.600, 0.600):
        std.rbox(f"ground_tube_side_{bx}", (0.075, 1.300, 0.075), (bx, 0.000, 0.038), mat=M["steel_black"], parent=root, bev=0.004)
        # Floor anchoring flange plates
        for fy in (-0.600, 0.600):
            std.rbox(f"anchor_plate_{bx}_{fy}", (0.130, 0.130, 0.010), (bx, fy, 0.005), mat=M["steel_black"], parent=root, bev=0.002)

    # Rear ground cross tube at Y = +0.550 m
    std.rbox("ground_cross_tube_rear", (1.125, 0.075, 0.075), (0, 0.550, 0.038), mat=M["steel_black"], parent=root, bev=0.004)

    # 2. Main Upright Columns (75 x 75 mm x 2250 mm high, 11-gauge steel)
    # Front uprights at Y = -0.150 m (holding J-cups & barbell)
    for ux in (-0.600, 0.600):
        std.rbox(f"front_upright_column_{ux}", (0.075, 0.075, 2.250), (ux, -0.150, 1.125), mat=M["steel_black"], parent=root, bev=0.004)

    # Rear upright columns at Y = +0.550 m (holding weight horns)
    for rx in (-0.600, 0.600):
        std.rbox(f"rear_upright_column_{rx}", (0.075, 0.075, 2.250), (rx, 0.550, 1.125), mat=M["steel_black"], parent=root, bev=0.004)

    # Upper overhead side connector tubes (Z = 2.210 m)
    for sx in (-0.600, 0.600):
        std.rbox(f"overhead_side_tube_{sx}", (0.075, 0.700, 0.075), (sx, 0.200, 2.212), mat=M["steel_black"], parent=root, bev=0.004)

    # 3. Multi-Grip Pull-Up Bar Assembly at Z = 2.210 m (between front uprights)
    # Main straight bar (Ø32 mm x 1125 mm)
    cyl_axis("pullup_straight_bar", 0.016, 1.125, (0, -0.150, 2.212), M["aluminum"], root, axis="X", verts=20, bev=0.002)
    # Dual wide angled multi-grip handles
    for px in (-0.320, 0.320):
        cyl_axis(f"pullup_wide_grip_{px}", 0.016, 0.220, (px, -0.220, 2.212), M["aluminum"], root, axis="Y", verts=16, bev=0.002)

    # 4. Heavy J-Cups & Safety Spotter Arms
    # Pair of heavy UHMW-lined J-Cups at Z = 1.050 m
    for jx in (-0.600, 0.600):
        # J-cup clasp collar
        std.rbox(f"jcup_clasp_{jx}", (0.085, 0.085, 0.120), (jx, -0.150, 1.050), mat=M["steel_black"], parent=root, bev=0.002)
        # J-hook cradle lip projecting to Y = -0.230 m
        std.rbox(f"jcup_lip_{jx}", (0.060, 0.080, 0.035), (jx, -0.210, 1.010), mat=M["rubber_black"], parent=root, bev=0.003)

    # Safety spotter arms (600 mm reach, Z = 0.700 m)
    for sx in (-0.600, 0.600):
        std.rbox(f"spotter_arm_{sx}", (0.060, 0.580, 0.060), (sx, -0.440, 0.700), mat=M["steel_black"], parent=root, bev=0.004)
        std.rbox(f"spotter_pad_{sx}", (0.055, 0.560, 0.015), (sx, -0.440, 0.738), mat=M["rubber_black"], parent=root, bev=0.002)

    # 5. Olympic Barbell (2200 mm length, resting on J-cups at Z = 1.035 m, Y = -0.220 m)
    # Main knurled shaft (Ø28 mm x 1310 mm between collars)
    cyl_axis("barbell_shaft", 0.014, 1.310, (0, -0.220, 1.035), M["chrome"], root, axis="X", verts=20, bev=0.001)
    # Rotating outer plate sleeves (Ø50 mm x 415 mm each side)
    for dir_side, sx in ((-1, -0.865), (1, 0.865)):
        # Inner collar stop ring (Ø75 x 30 mm)
        cyl_axis(f"bar_collar_{dir_side}", 0.038, 0.030, (dir_side * 0.665, -0.220, 1.035), M["chrome"], root, axis="X", verts=24, bev=0.002)
        # Sleeve cylinder
        cyl_axis(f"bar_sleeve_{dir_side}", 0.025, 0.400, (sx, -0.220, 1.035), M["chrome"], root, axis="X", verts=24, bev=0.002)

    # Bumper Plates loaded on Barbell: Red 25 kg (Ø450 x 50 mm) & Blue 20 kg (Ø450 x 40 mm)
    for dir_side in (-1, 1):
        # 25 kg Red Bumper Plate (inner)
        cyl_axis(f"bumper_25kg_{dir_side}", 0.225, 0.050, (dir_side * 0.730, -0.220, 1.035), M["plate_red"], root, axis="X", verts=36, bev=0.005)
        # 20 kg Blue Bumper Plate (outer)
        cyl_axis(f"bumper_20kg_{dir_side}", 0.225, 0.040, (dir_side * 0.785, -0.220, 1.035), M["plate_blue"], root, axis="X", verts=36, bev=0.005)

    # 6. Rear Upright Plate Storage Horns (Ø48 x 280 mm pins)
    for rx in (-0.600, 0.600):
        for hz, p_mat in ((0.600, "plate_green"), (1.100, "plate_yellow"), (1.600, "plate_blue")):
            cyl_axis(f"storage_horn_{rx}_{hz}", 0.024, 0.260, (rx + 0.160 * (1 if rx > 0 else -1), 0.550, hz), M["chrome"], root, axis="X", verts=16, bev=0.002)
            # Stored bumper plate on horn
            cyl_axis(f"stored_plate_{rx}_{hz}", 0.225, 0.040, (rx + 0.120 * (1 if rx > 0 else -1), 0.550, hz), M[p_mat], root, axis="X", verts=28, bev=0.004)

    return root

# ---------------------------------------------------------------- Variant 2: Dumbbell Tier Rack
def build_dumbbell_tier(x_off, M):
    root = std.root("gym_rack__dumbbell_tier", loc=(x_off, 0, 0))

    # 1. Heavy Commercial 3-Tier Rack Frame (1600 x 740 x 860 mm)
    # Side triangular A-frame stanchions (X = ±0.760 m)
    for sx, dir_x in ((-0.760, "L"), (0.760, "R")):
        # Base foot tube (length 740 mm at Z = 0.035 m)
        std.rbox(f"rack_foot_{dir_x}", (0.060, 0.740, 0.060), (sx, 0.000, 0.035), mat=M["steel_black"], parent=root, bev=0.003)
        # Upright angled mast (length 950 mm, angled backward)
        std.rbox(f"rack_upright_{dir_x}", (0.060, 0.060, 0.880), (sx, 0.050, 0.440), mat=M["steel_black"], parent=root,
                 rot=(-math.radians(15), 0, 0), bev=0.004)

    # 3 Forward-Angled Dumbbell Trays (Top Z = 0.820 m, Mid Z = 0.520 m, Low Z = 0.220 m)
    rot_tray = (math.radians(14), 0, 0)
    # Pairs of dumbbells per shelf: 5 kg, 10 kg, 15 kg, 20 kg, 25 kg, 30 kg
    tier_specs = [
        # (tier_idx, Z_shelf, Y_shelf, [dumbbell weights & radii in kg])
        (0, 0.220, -0.160, [(25, 0.110, -0.400), (30, 0.120, 0.400)]),
        (1, 0.520, -0.070, [(15, 0.095, -0.400), (20, 0.105, 0.400)]),
        (2, 0.820, 0.020,  [(5,  0.070, -0.400), (10, 0.085, 0.400)]),
    ]

    for ti, tz, ty, pairs in tier_specs:
        # Tray support shelf (1520 x 280 x 40 mm angle tray)
        std.rbox(f"tier_shelf_tray_{ti}", (1.520, 0.280, 0.040), (0, ty, tz), mat=M["steel_black"], parent=root, rot=rot_tray, bev=0.003)

        # Dumbbell pairs on this shelf
        for weight_kg, r_hex, cx in pairs:
            # Pair on left & right of cx center
            for dx in (-0.160, 0.160):
                db_x = cx + dx
                # Thermoplastic saddle cradle pad
                std.rbox(f"saddle_{ti}_{db_x}", (0.130, 0.240, 0.015), (db_x, ty, tz + 0.025), mat=M["saddle_poly"], parent=root, rot=rot_tray, bev=0.002)

                # Dumbbell: Knurled chrome handle + 2 rubber hex heads
                # Handle bar along Y: length 150 mm
                cyl_axis(f"db_handle_{ti}_{db_x}", 0.016, 0.140, (db_x, ty, tz + 0.065), M["chrome"], root, axis="Y", verts=16, bev=0.001)
                # Front & Back Hex Heads
                for dir_h, hy in ((-1, ty - 0.085), (1, ty + 0.085)):
                    cyl_axis(f"db_head_{ti}_{db_x}_{dir_h}", r_hex, 0.055, (db_x, hy, tz + 0.065), M["rubber_black"], root, axis="Y", verts=6, bev=0.004)

    return root

# ---------------------------------------------------------------- Variant 3: Modular Functional Rig
def build_modular_storage(x_off, M):
    root = std.root("gym_rack__modular_storage", loc=(x_off, 0, 0))

    # 1. Upright Framework Towers (1500 x 600 x 1850 mm, 60x60 mm steel tube)
    for ux in (-0.710, 0.710):
        # Base cross foot
        std.rbox(f"storage_foot_{ux}", (0.060, 0.600, 0.050), (ux, 0.000, 0.025), mat=M["steel_charcoal"], parent=root, bev=0.003)
        # Vertical column tube (length 1800 mm)
        std.rbox(f"storage_upright_{ux}", (0.060, 0.060, 1.800), (ux, 0.000, 0.925), mat=M["steel_charcoal"], parent=root, bev=0.003)

    # 2. Tier 1 (Top Shelf at Z = 1.350 m): Cast Iron Kettlebells
    std.rbox("shelf_tier_kettlebell", (1.360, 0.380, 0.035), (0, 0.000, 1.350), mat=M["steel_black"], parent=root, bev=0.003)
    # Staged kettlebells (4 units: 8 kg, 12 kg, 16 kg, 24 kg)
    for ki, (kx, kb_r, h_r) in enumerate(((-0.450, 0.070, 0.012), (-0.150, 0.080, 0.014), (0.150, 0.090, 0.015), (0.450, 0.105, 0.016))):
        # Iron body sphere
        cyl_axis(f"kb_body_{ki}", kb_r, kb_r * 1.8, (kx, 0.000, 1.365 + kb_r), M["kettlebell_iron"], root, axis="Z", verts=20, bev=0.010)
        # Overhead looped handle
        std.torus(f"kb_handle_{ki}", kb_r * 0.75, h_r, (kx, 0.000, 1.365 + kb_r * 2.2), mat=M["kettlebell_iron"], parent=root, major=20, minor=8)

    # 3. Tier 2 (Middle Shelf at Z = 0.850 m): Medicine / Slam Balls
    # Tubular double-rail ball cradle shelf
    for ry in (-0.100, 0.100):
        cyl_axis(f"ball_rail_tube_{ry}", 0.016, 1.360, (0, ry, 0.850), M["steel_black"], root, axis="X", verts=16)

    # 3 Heavy textured slam balls (Ø300 mm each at X = -0.400, 0.0, 0.400 m)
    for bi, bx in enumerate((-0.400, 0.0, 0.400)):
        cyl_axis(f"slam_ball_{bi}", 0.145, 0.280, (bx, 0.000, 0.985), M["slamball_leather"], root, axis="Z", verts=24, bev=0.040)

    # 4. Tier 3 (Lower Shelf at Z = 0.350 m): High-Density Textured Foam Rollers
    std.rbox("shelf_tier_foam", (1.360, 0.420, 0.035), (0, 0.000, 0.350), mat=M["steel_black"], parent=root, bev=0.003)
    # 2 Staged EVA foam rollers lying horizontally (Ø140 x 440 mm each)
    cyl_axis("foam_roller_1", 0.070, 0.440, (-0.280, 0.000, 0.440), M["foam_roller"], root, axis="Y", verts=24, bev=0.008)
    cyl_axis("foam_roller_2", 0.070, 0.440, (0.280, 0.000, 0.440), M["foam_roller"], root, axis="Y", verts=24, bev=0.008)

    # 5. Side Storage Hooks for Looped Resistance Bands (X = +0.750 m)
    for hi, hz in enumerate((1.100, 1.450)):
        cyl_axis(f"band_peg_{hi}", 0.008, 0.160, (0.780, 0.000, hz), M["chrome"], root, axis="X", verts=16)
        # Looped latex resistance band hanging down
        std.torus(f"hanging_band_{hi}", 0.035, 0.006, (0.830, 0.000, hz - 0.140), mat=M["band_red"] if hi == 0 else M["band_black"], parent=root, major=16, minor=6)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building gym_rack (3 variants)...")
    r_half    = build_power_half_rack(0.0, M)
    r_tier    = build_dumbbell_tier(2.2, M)
    r_modular = build_modular_storage(4.4, M)
    roots = [r_half, r_tier, r_modular]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total gym_rack tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("gym_rack", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.40)
    elapsed = time.time() - t0
    print(f"FINISHED gym_rack: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
