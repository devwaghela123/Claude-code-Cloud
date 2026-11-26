"""AVITOR Standard Kit: locker_bench (Tier 4 Salon / Spa / Gym pack, asset #44).
Gym & spa locker room storage lockers and bench seating assembly.

Variants:
  - luxury_spa_wood: Rich warm cedar wood lockers with brass electronic keypad locks, brass robe hooks,
                     and front slatted teak bench seating with lower shoe storage.
  - modern_industrial: Perforated powder-coated black steel double-tier lockers (8 compartments) with white
                       number plates, chrome cam locks, and integrated natural oak bench on steel legs.
  - communal_island: Freestanding double-sided locker island with back-to-back lockers, perimeter shoe cubbies,
                     two-tone walnut and slate laminate, and overhead brass coat rail.

Real dimensions:
  - luxury_spa_wood: ~1800 x 800 x 1950 mm (bench + lockers).
  - modern_industrial: ~1800 x 780 x 1950 mm.
  - communal_island: ~1800 x 850 x 1800 mm.
  - Hollman / Prospec / Lyon Workspace commercial locker standards.

Origin: (0, 0, 0) at floor level against back wall (wall is at Y = 0, units project into -Y, front faces -Y).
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
    # Woods & Laminates
    m_cedar = std._principled("wood_cedar_spa", S("#8A5034"), rough=0.45, noise=0.08)
    m_teak = std._principled("wood_teak_slats", S("#744426"), rough=0.48, noise=0.06)
    m_oak_light = std._principled("wood_oak_natural", S("#C8A882"), rough=0.42, noise=0.06)
    m_walnut = std._principled("laminate_walnut_club", S("#3C281C"), rough=0.40, noise=0.05)
    m_slate_grey = std._principled("laminate_slate_grey", S("#36383B"), rough=0.38, noise=0.03)

    # Metals & Hardware
    m_steel_black = std._principled("steel_black_perforated", S("#1E2022"), rough=0.45, noise=0.04)
    m_brass_champagne = std._principled("brass_champagne_hardware", S("#C6A468"), rough=0.25, metal=1.0, noise=0.03)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_keypad_black = std._principled("keypad_matte_black", S("#141516"), rough=0.30)
    m_number_white = std._principled("number_plate_white", S("#F2F3F4"), rough=0.20)
    m_led_warm = std._principled("led_shoe_strip", (1.0, 0.85, 0.65), rough=0.2, emis=(1.0, 0.85, 0.65), emis_s=10.0)

    return dict(
        cedar=m_cedar,
        teak=m_teak,
        oak_light=m_oak_light,
        walnut=m_walnut,
        slate_grey=m_slate_grey,
        steel_black=m_steel_black,
        brass_champagne=m_brass_champagne,
        chrome=m_chrome,
        stainless=m_stainless,
        keypad_black=m_keypad_black,
        number_white=m_number_white,
        led_warm=m_led_warm,
    )

# ---------------------------------------------------------------- Variant 1: Luxury Spa Wood
def build_luxury_spa_wood(x_off, M):
    root = std.root("locker_bench__luxury_spa_wood", loc=(x_off, 0, 0))

    # 1. Locker Bank Cabinet Body in Rich Cedar (1800 x 480 x 1480 mm, Z = 0.470 to 1.950 m)
    std.rbox("locker_bank_outer_casing", (1.800, 0.480, 1.480), (0, -0.240, 1.210), mat=M["cedar"], parent=root, bev=0.008, seg=3)

    # 4 Locker Column Compartments (each 435 mm wide x 1440 mm high)
    for ci, cx in enumerate((-0.660, -0.220, 0.220, 0.660)):
        # Locker door panel (420 x 20 x 1440 mm at Y = -0.490 m)
        std.rbox(f"cedar_locker_door_{ci}", (0.420, 0.020, 1.440), (cx, -0.490, 1.210), mat=M["cedar"], parent=root, bev=0.004)

        # Brushed champagne brass electronic RFID / PIN keypad lock at Z = 1.250 m
        std.rbox(f"keypad_lock_body_{ci}", (0.055, 0.015, 0.120), (cx + 0.150, -0.505, 1.250), mat=M["brass_champagne"], parent=root, bev=0.002)
        std.rbox(f"keypad_pin_screen_{ci}", (0.038, 0.004, 0.070), (cx + 0.150, -0.514, 1.265), mat=M["keypad_black"], parent=root, bev=0.001)

        # Brass vertical pull handle (Ø12 x 180 mm at Z = 1.050 m)
        cyl_axis(f"brass_handle_{ci}", 0.006, 0.180, (cx + 0.150, -0.515, 1.050), M["brass_champagne"], root, axis="Z", verts=16, bev=0.001)

        # Robe / coat hook on door brow
        cyl_axis(f"brass_robe_hook_{ci}", 0.005, 0.040, (cx, -0.510, 1.780), M["brass_champagne"], root, axis="Y", verts=12)

    # 2. Slatted Teak Bench Seating Assembly (1800 x 360 x 450 mm, Z = 0.000 to 0.450 m, reaching to Y = -0.800 m)
    # Bench support base plinth with shoe storage recess (1800 x 360 x 410 mm)
    std.rbox("bench_base_plinth", (1.780, 0.340, 0.410), (0, -0.630, 0.205), mat=M["cedar"], parent=root, bev=0.005)

    # 4 Open shoe storage cubby cavities beneath bench (each 420 x 300 x 280 mm)
    for si, sx in enumerate((-0.660, -0.220, 0.220, 0.660)):
        # Recessed warm LED shoe cubby accent light
        std.rbox(f"shoe_led_strip_{si}", (0.360, 0.008, 0.006), (sx, -0.630, 0.360), mat=M["led_warm"], parent=root)

    # Slatted Solid Teak Bench Top (5 continuous slats along X, 65 x 30 x 1800 mm)
    for bi in range(5):
        by = -0.770 + bi * 0.070
        std.rbox(f"teak_bench_slat_{bi}", (1.800, 0.055, 0.030), (0, by, 0.435), mat=M["teak"], parent=root, bev=0.003)

    return root

# ---------------------------------------------------------------- Variant 2: Modern Industrial
def build_modern_industrial(x_off, M):
    root = std.root("locker_bench__modern_industrial", loc=(x_off, 0, 0))

    # 1. Perforated Black Steel Double-Tier Locker Framework (1800 x 480 x 1480 mm, Z = 0.470 to 1.950 m)
    std.rbox("industrial_locker_chassis", (1.800, 0.480, 1.480), (0, -0.240, 1.210), mat=M["steel_black"], parent=root, bev=0.006)

    # 8 Compartments: 4 columns x 2 tiers (Upper tier Z = 1.210 to 1.930 m, Lower tier Z = 0.490 to 1.210 m)
    for ci, cx in enumerate((-0.660, -0.220, 0.220, 0.660)):
        for ti, (tz, tier_label) in enumerate(((0.840, "lower"), (1.560, "upper"))):
            box_num = ci + 1 + (4 if ti == 1 else 0)

            # Perforated steel door (420 x 18 x 700 mm)
            std.rbox(f"steel_door_{tier_label}_{ci}", (0.420, 0.018, 0.700), (cx, -0.490, tz), mat=M["steel_black"], parent=root, bev=0.003)

            # Ventilation louvre slots on door face
            for vi in (-0.120, 0.0, 0.120):
                std.rbox(f"vent_slot_{box_num}_{vi}", (0.160, 0.004, 0.008), (cx, -0.501, tz + vi), mat=M["steel_black"], parent=root)

            # White enamel locker number badge plate (70 x 35 x 3 mm)
            std.rbox(f"number_badge_{box_num}", (0.070, 0.004, 0.035), (cx, -0.502, tz + 0.240), mat=M["number_white"], parent=root, bev=0.001)

            # Chrome cam key lock / padlock hasp (Ø30 x 15 mm)
            cyl_axis(f"cam_lock_{box_num}", 0.015, 0.018, (cx + 0.160, -0.504, tz), M["chrome"], root, axis="Y", verts=16, bev=0.001)

    # 2. Integrated Solid Natural Light Oak Bench (1800 x 340 x 42 mm at Z = 0.450 m, Y = -0.640 m)
    std.rbox("natural_oak_bench_top", (1.800, 0.340, 0.042), (0, -0.640, 0.440), mat=M["oak_light"], parent=root, bev=0.006, seg=3)

    # Black Steel Square-Tube Bench Legs (32 x 32 mm, Z = 0.000 to 0.420 m)
    for lx in (-0.840, -0.280, 0.280, 0.840):
        for ly in (-0.500, -0.780):
            std.rbox(f"bench_steel_leg_{lx}_{ly}", (0.032, 0.032, 0.420), (lx, ly, 0.210), mat=M["steel_black"], parent=root, bev=0.002)

    # Lower steel shoe shelf wire grid at Z = 0.120 m
    for gi in range(4):
        gy = -0.740 + gi * 0.070
        std.rbox(f"shoe_wire_rail_{gi}", (1.720, 0.012, 0.012), (0, gy, 0.120), mat=M["steel_black"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 3: Communal Island
def build_communal_island(x_off, M):
    root = std.root("locker_bench__communal_island", loc=(x_off, 0, 0))

    # 1. Double-Sided Central Locker Spine Cabinet (1800 x 600 x 1400 mm, Z = 0.400 to 1.800 m)
    std.rbox("island_spine_cabinet", (1.800, 0.600, 1.400), (0, 0, 1.100), mat=M["walnut"], parent=root, bev=0.008, seg=3)

    # Back-to-Back Doors (Front side -Y = -0.310 m, Rear side +Y = +0.310 m)
    for dy, dir_y in ((-0.310, "front"), (0.310, "rear")):
        for ci, cx in enumerate((-0.660, -0.220, 0.220, 0.660)):
            # Slate grey laminate door (420 x 18 x 1360 mm)
            std.rbox(f"island_door_{dir_y}_{ci}", (0.420, 0.018, 1.360), (cx, dy, 1.100), mat=M["slate_grey"], parent=root, bev=0.003)

            # Minimalist recessed finger pull groove
            std.rbox(f"island_finger_pull_{dir_y}_{ci}", (0.020, 0.006, 0.120), (cx + 0.160, dy - 0.010 * (-1 if dir_y == "front" else 1), 1.100), mat=M["walnut"], parent=root)

            # Digital rotary combination lock dial
            cyl_axis(f"island_combo_dial_{dir_y}_{ci}", 0.018, 0.012, (cx + 0.160, dy - 0.012 * (-1 if dir_y == "front" else 1), 1.250), M["brass_champagne"], root, axis="Y", verts=20, bev=0.001)

    # 2. Perimeter Lower Shoe Cubby & Bench Ledge (1880 x 860 x 400 mm, Z = 0.000 to 0.400 m)
    std.rbox("island_bench_plinth", (1.880, 0.860, 0.400), (0, 0, 0.200), mat=M["walnut"], parent=root, bev=0.006, seg=3)

    # Front & Rear Low Bench Ledges (width 130 mm at Y = ±0.370 m)
    for ly, dir_l in ((-0.370, "front"), (0.370, "rear")):
        std.rbox(f"bench_seat_strip_{dir_l}", (1.880, 0.120, 0.025), (0, ly, 0.410), mat=M["oak_light"], parent=root, bev=0.003)

    # 3. Overhead Brushed Brass Garment Hanging Rail (at Z = 1.880 m)
    cyl_axis("overhead_coat_rail", 0.014, 1.760, (0, 0, 1.880), M["brass_champagne"], root, axis="X", verts=20, bev=0.002)
    for rx in (-0.800, 0.800):
        cyl_axis(f"overhead_post_{rx}", 0.014, 0.120, (rx, 0, 1.820), M["brass_champagne"], root, axis="Z", verts=16)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building locker_bench (3 variants)...")
    r_luxury = build_luxury_spa_wood(0.0, M)
    r_indus  = build_modern_industrial(2.2, M)
    r_island = build_communal_island(4.4, M)
    roots = [r_luxury, r_indus, r_island]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total locker_bench tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("locker_bench", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.20)
    elapsed = time.time() - t0
    print(f"FINISHED locker_bench: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
