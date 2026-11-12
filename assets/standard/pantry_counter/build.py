"""AVITOR Standard Kit: pantry_counter (Office & Facility Pack, asset #84).
Commercial office breakroom kitchenette, barista coffee bar, and beverage credenza.

Variants:
  - modular_kitchenette_breakroom: Office breakroom pantry counter with white quartz countertop, undermount stainless sink
                                   with gooseneck sensor faucet, charcoal upper shaker cabinets with under-cabinet LED strip,
                                   lower cabinets with waste pull-outs, and microwave niche with stainless commercial microwave.
  - high_bar_coffee_counter: Standing barista counter with terrazzo composite top and solid brass edge trim, dark fluted oak
                             tambour cladding, dual bean-to-cup espresso machines with cup warmers and drip trays, and 3 solid oak bar stools.
  - compact_vending_counter: Low-profile beverage credenza in natural birch plywood with exposed ply edges, laminate prep surface,
                             dual-tap sparkling/boiling water font dispenser with under-counter chiller/boiler, and condiment carousel.

Real dimensions:
  - modular_kitchenette_breakroom: ~2400 x 650 x 2150 mm.
  - high_bar_coffee_counter: ~2200 x 1100 x 1050 mm (with bar stools).
  - compact_vending_counter: ~1600 x 600 x 900 mm (to font top: 1240 mm).
  - Commercial Office Interior Standards (BIFMA / Herman Miller Living Office).

Origin: (0, 0, 0) at floor centre against wall (wall is at +Y, front faces -Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.002, seg=2, cap=True):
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
    # Countertop Stones & Composites
    m_quartz_white = std._principled("quartz_engineered_white", S("#E8EBEF"), rough=0.15, coat=1.0)
    m_terrazzo = std._principled("terrazzo_composite_grey", S("#D0D3D6"), rough=0.20, coat=0.8, noise=0.06)
    m_laminate_top = std._principled("laminate_worktop_grey", S("#787E84"), rough=0.35)

    # Woods & Veneers
    m_charcoal_cab = std._principled("shaker_cabinet_charcoal", S("#282B2F"), rough=0.45)
    m_fluted_oak = std._principled("oak_tambour_dark", S("#2A2420"), rough=0.42, noise=0.05)
    m_oak_natural = std._principled("oak_solid_natural", S("#C8AE8D"), rough=0.38, noise=0.04)
    m_birch_ply = std._principled("birch_plywood_natural", S("#DED3BD"), rough=0.40, noise=0.03)

    # Metals & Hardware
    m_stainless = std._principled("stainless_brushed_pantry", S("#D0D4D8"), rough=0.18, metal=1.0, noise=0.02)
    m_brass = std._principled("brass_polished_trim", S("#D5B152"), rough=0.20, metal=1.0)
    m_chrome = std.M("chrome")
    m_black_matte = std._principled("hardware_matte_black", S("#18191B"), rough=0.40)

    # Glass, Emissive & Synthetics
    m_led_warm = std._principled("led_undercabinet_warm", S("#FFF8E7"), rough=0.2, emis=S("#FFE8BA"), emis_s=3.0)
    m_led_screen = std._principled("espresso_display_screen", S("#0288D1"), rough=0.1, emis=S("#00B0FF"), emis_s=2.0)
    m_glass_dark = std._principled("microwave_door_glass", S("#08090A"), rough=0.05, trans=0.60, ior=1.52)
    m_coffee_bean = std._principled("coffee_bean_brown", S("#321E14"), rough=0.60)

    return dict(
        quartz_white=m_quartz_white,
        terrazzo=m_terrazzo,
        laminate_top=m_laminate_top,
        charcoal_cab=m_charcoal_cab,
        fluted_oak=m_fluted_oak,
        oak_natural=m_oak_natural,
        birch_ply=m_birch_ply,
        stainless=m_stainless,
        brass=m_brass,
        chrome=m_chrome,
        black_matte=m_black_matte,
        led_warm=m_led_warm,
        led_screen=m_led_screen,
        glass_dark=m_glass_dark,
        coffee_bean=m_coffee_bean,
    )

# ---------------------------------------------------------------- Variant 1: modular_kitchenette_breakroom
def build_kitchenette_breakroom(x_offset, M):
    root = std.root("pantry_counter__modular_kitchenette_breakroom", loc=(x_offset, 0, 0))

    # Real dimensions: 2.40 m wide, 0.65 m deep, 2.15 m total height.
    # Base cabinets: 900 mm counter height. Upper cabinets: Z = 1.50 to 2.15 m.

    # 1. Base Kickplate Plinth (100 mm height, matte black)
    std.rbox("base_plinth", (2.38, 0.580, 0.100), (0, 0.020, 0.050), mat=M["black_matte"], parent=root, bev=0.002)

    # 2. Lower Shaker Cabinets (Z = 0.10 to 0.88 m)
    # 4 Modules (each 600 mm wide): Waste pull-out, Sink base, Drawer stack, Storage cabinet
    for ci, (cx, label) in enumerate(((-0.90, "waste_pullout"), (-0.30, "sink_cabinet"), (0.30, "drawer_stack"), (0.90, "storage_cab"))):
        std.rbox(f"lower_cab_carcass_{ci}", (0.58, 0.580, 0.770), (cx, 0.010, 0.485), mat=M["charcoal_cab"], parent=root, bev=0.003)
        # Shaker door panel with recessed inner field
        std.rbox(f"lower_door_frame_{ci}", (0.57, 0.020, 0.750), (cx, -0.290, 0.485), mat=M["charcoal_cab"], parent=root, bev=0.003)
        std.rbox(f"lower_door_panel_{ci}", (0.47, 0.010, 0.650), (cx, -0.285, 0.485), mat=M["charcoal_cab"], parent=root)
        # Modern matte black bar pull handle
        cyl_axis(f"lower_handle_{ci}", 0.006, 0.180, (cx + (0.22 if ci != 2 else 0), -0.310, 0.750 if ci != 2 else 0.800), M["black_matte"], root, axis="Z" if ci != 2 else "X", verts=12)

    # 3. White Engineered Quartz Countertop (20 mm slab with 40 mm mitered apron)
    std.rbox("quartz_countertop", (2.400, 0.640, 0.040), (0, 0, 0.890), mat=M["quartz_white"], parent=root, bev=0.003)
    # Quartz backsplash riser (100 mm tall)
    std.rbox("quartz_backsplash", (2.400, 0.025, 0.100), (0, 0.305, 0.960), mat=M["quartz_white"], parent=root, bev=0.002)

    # 4. Undermount Stainless Sink & Commercial Gooseneck Sensor Faucet (loc X = -0.30)
    std.rbox("undermount_sink_basin", (0.500, 0.420, 0.220), (-0.30, 0.020, 0.770), mat=M["stainless"], parent=root, bev=0.015)
    cyl_axis("sink_strainer", 0.045, 0.010, (-0.30, 0.020, 0.665), M["chrome"], root, verts=18)
    # Modern matte black gooseneck sensor faucet
    cyl_axis("faucet_base_shank", 0.022, 0.080, (-0.30, 0.240, 0.940), M["black_matte"], root, axis="Z", verts=16, bev=0.002)
    cyl_axis("faucet_gooseneck_vert", 0.012, 0.240, (-0.30, 0.240, 1.080), M["black_matte"], root, axis="Z", verts=16)
    cyl_axis("faucet_gooseneck_arch", 0.012, 0.220, (-0.30, 0.140, 1.200), M["black_matte"], root, axis="Y", verts=16)
    cyl_axis("faucet_nozzle_spray", 0.014, 0.040, (-0.30, 0.040, 1.160), M["black_matte"], root, axis="Z", verts=14)
    # Infrared optical proximity sensor window
    std.rbox("faucet_sensor_window", (0.015, 0.004, 0.012), (-0.30, 0.216, 0.980), mat=M["glass_dark"], parent=root)

    # 5. Upper Charcoal Shaker Cabinets with Microwave Niche (Z = 1.50 to 2.15 m)
    std.rbox("upper_cabinet_carcass", (2.400, 0.380, 0.650), (0, 0.125, 1.825), mat=M["charcoal_cab"], parent=root, bev=0.004)
    # Left, Center-Right Shaker doors
    for di, dx in enumerate((-0.90, -0.30, 0.90)):
        std.rbox(f"upper_door_frame_{di}", (0.57, 0.020, 0.630), (dx, -0.075, 1.825), mat=M["charcoal_cab"], parent=root, bev=0.003)
        std.rbox(f"upper_door_panel_{di}", (0.47, 0.010, 0.530), (dx, -0.070, 1.825), mat=M["charcoal_cab"], parent=root)
        cyl_axis(f"upper_handle_{di}", 0.006, 0.150, (dx + 0.22, -0.095, 1.580), M["black_matte"], root, axis="Z", verts=12)

    # Built-in Microwave Niche & Commercial Stainless Microwave (loc X = 0.30, Z = 1.68 m)
    std.rbox("microwave_body", (0.520, 0.360, 0.320), (0.30, 0.100, 1.680), mat=M["stainless"], parent=root, bev=0.004)
    std.rbox("microwave_door_glass", (0.380, 0.015, 0.280), (0.24, -0.085, 1.680), mat=M["glass_dark"], parent=root, bev=0.002)
    std.rbox("microwave_touchpad", (0.100, 0.015, 0.280), (0.50, -0.085, 1.680), mat=M["black_matte"], parent=root, bev=0.002)
    std.rbox("microwave_led_clock", (0.060, 0.005, 0.025), (0.50, -0.095, 1.780), mat=M["led_screen"], parent=root)

    # 6. Continuous Under-Cabinet Warm LED Task Lighting Strip (Z = 1.49 m)
    std.rbox("under_cabinet_led_strip", (2.360, 0.025, 0.012), (0, 0.080, 1.494), mat=M["led_warm"], parent=root)

    return root

# ---------------------------------------------------------------- Variant 2: high_bar_coffee_counter
def build_high_bar_coffee_counter(x_offset, M):
    root = std.root("pantry_counter__high_bar_coffee_counter", loc=(x_offset, 0, 0))

    # Real dimensions: 2.20 m wide, 0.70 m deep, 1.05 m bar height.
    # Terrazzo composite slab with brass perimeter edge, dark fluted oak tambour base,
    # dual bean-to-cup espresso machines, and 3 solid oak bar stools.

    # 1. Fluted Dark Oak Tambour Base Plinth (2.12 x 0.64 x 0.99 m at Z = 0.50 m)
    std.rbox("tambour_base_core", (2.120, 0.640, 0.990), (0, 0, 0.500), mat=M["charcoal_cab"], parent=root, bev=0.015)
    # Vertical half-round fluted oak ribs around front and sides (spaced every 35 mm)
    for ri in range(58):
        rx = -1.02 + ri * 0.036
        cyl_axis(f"fluted_rib_front_{ri}", 0.012, 0.980, (rx, -0.325, 0.500), M["fluted_oak"], root, axis="Z", verts=12)
    # Side fluted ribs
    for side, sx in (("left", -1.06), ("right", 1.06)):
        for si in range(16):
            sy = -0.28 + si * 0.036
            cyl_axis(f"fluted_rib_{side}_{si}", 0.012, 0.980, (sx, sy, 0.500), M["fluted_oak"], root, axis="Z", verts=12)

    # Recessed shadow-gap brass toe-kick plinth at floor
    std.rbox("brass_plinth_reveal", (2.140, 0.660, 0.025), (0, 0, 0.012), mat=M["brass"], parent=root, bev=0.002)

    # 2. Terrazzo Composite High-Bar Countertop (2.20 x 0.70 x 0.05 m at Z = 1.025 m)
    std.rbox("terrazzo_countertop", (2.200, 0.700, 0.045), (0, 0, 1.025), mat=M["terrazzo"], parent=root, bev=0.004)
    # Solid polished brass perimeter nose trim
    std.rbox("brass_nose_trim", (2.208, 0.708, 0.050), (0, 0, 1.025), mat=M["brass"], parent=root, bev=0.003)

    # 3. Dual Commercial Bean-to-Cup Espresso Machines (loc X = -0.55, +0.55)
    for mi, mx in enumerate((-0.55, 0.55)):
        prefix = f"espresso_{mi}"
        # Stainless steel espresso machine housing (Eversys / La Marzocco style)
        std.rbox(f"{prefix}_body", (0.440, 0.480, 0.520), (mx, 0.050, 1.310), mat=M["stainless"], parent=root, bev=0.006)
        # Front 10" color touchscreen interface
        std.rbox(f"{prefix}_touchscreen", (0.240, 0.010, 0.160), (mx, -0.192, 1.380), mat=M["led_screen"], parent=root)
        # Twin transparent bean hoppers on top (roasted coffee beans visible)
        for hi, hx in enumerate((mx - 0.12, mx + 0.12)):
            cyl_axis(f"{prefix}_hopper_{hi}", 0.075, 0.160, (hx, 0.120, 1.650), M["glass_dark"], root, axis="Z", verts=20, bev=0.003)
            cyl_axis(f"{prefix}_hopper_beans_{hi}", 0.070, 0.120, (hx, 0.120, 1.630), M["coffee_bean"], root, axis="Z", verts=16)
            cyl_axis(f"{prefix}_hopper_lid_{hi}", 0.078, 0.015, (hx, 0.120, 1.735), M["black_matte"], root, axis="Z", verts=20)
        # Stainless dual coffee dispense spout
        cyl_axis(f"{prefix}_dispense_spout", 0.025, 0.060, (mx, -0.150, 1.180), M["chrome"], root, axis="Z", verts=16)
        # Articulated steam wand with heat-resistant rubber grip
        cyl_axis(f"{prefix}_steam_wand", 0.007, 0.220, (mx + 0.18, -0.120, 1.160), M["chrome"], root, axis="Z", verts=12, rot=(math.radians(15), 0, 0))
        # Recessed stainless drip tray with slotted drain grate
        std.rbox(f"{prefix}_drip_tray", (0.420, 0.180, 0.025), (mx, -0.140, 1.055), mat=M["stainless"], parent=root, bev=0.002)

    # 4. Central Stainless Cup Warmer Stacking Tray (loc X = 0.0)
    std.rbox("cup_warmer_tray", (0.340, 0.400, 0.030), (0, 0.050, 1.065), mat=M["stainless"], parent=root, bev=0.002)
    for cxi in range(3):
        for cyi in range(3):
            cx = -0.10 + cxi * 0.10
            cy = -0.08 + cyi * 0.12
            cyl_axis(f"espresso_cup_{cxi}_{cyi}", 0.038, 0.065, (cx, cy, 1.110), M["quartz_white"], root, axis="Z", verts=16, bev=0.002)

    # 5. Three Solid Oak Backless Bar Stools on Brass Footrings
    for bi, bx in enumerate((-0.70, 0.0, 0.70)):
        s_root = bpy.data.objects.new(f"stool_root_{bi}", None)
        s_root.empty_display_type = "PLAIN_AXES"
        s_root.location = (bx, -0.650, 0)
        std._link(s_root, root)

        # Contoured solid oak circular saddle seat (Ø360 mm x 40 mm)
        cyl_axis(f"stool_seat_{bi}", 0.180, 0.040, (0, 0, 0.730), M["oak_natural"], s_root, axis="Z", verts=24, bev=0.006)
        # 4 Splayed solid oak legs
        for li, (lx, ly, rx, ry) in enumerate((
            (-0.14, -0.14, math.radians(-6), math.radians(-6)),
            (0.14, -0.14, math.radians(-6), math.radians(6)),
            (-0.14, 0.14, math.radians(6), math.radians(-6)),
            (0.14, 0.14, math.radians(6), math.radians(6)),
        )):
            cyl_axis(f"stool_leg_{bi}_{li}", 0.015, 0.710, (lx, ly, 0.360), M["oak_natural"], s_root, rot=(rx, ry, 0), verts=14, bev=0.002)
        # Circular solid brass footrest ring (Z = 0.28 m)
        std.torus(f"stool_footring_{bi}", 0.180, 0.010, (0, 0, 0.280), mat=M["brass"], parent=s_root)

    return root

# ---------------------------------------------------------------- Variant 3: compact_vending_counter
def build_compact_vending_counter(x_offset, M):
    root = std.root("pantry_counter__compact_vending_counter", loc=(x_offset, 0, 0))

    # Real dimensions: 1.60 m wide, 0.60 m deep, 0.90 m credenza height (+ water font 340 mm = 1.24 m total).
    # Natural birch plywood credenza with exposed multi-ply edges, laminate prep top,
    # dual-tap sparkling/boiling HydroTap font dispenser, and condiment carousel.

    # 1. Birch Plywood Credenza Carcass with Exposed Edge Lines (1.60 x 0.60 x 0.88 m)
    std.rbox("plywood_carcass", (1.600, 0.600, 0.780), (0, 0, 0.490), mat=M["birch_ply"], parent=root, bev=0.004)
    # Recessed plinth base (100 mm height)
    std.rbox("ply_base_plinth", (1.560, 0.540, 0.100), (0, 0, 0.050), mat=M["black_matte"], parent=root, bev=0.002)

    # 3 Front Sliding/Hinged Birch Plywood Doors with Finger-Pull Holes
    for di, dx in enumerate((-0.52, 0.0, 0.52)):
        std.rbox(f"ply_door_{di}", (0.500, 0.020, 0.740), (dx, -0.300, 0.490), mat=M["birch_ply"], parent=root, bev=0.003)
        # Minimalist round CNC finger pull hole
        cyl_axis(f"finger_pull_{di}", 0.018, 0.025, (dx + 0.18, -0.300, 0.750), M["black_matte"], root, axis="Y", verts=16)

    # 2. Durable High-Pressure Laminate Prep Worktop (1.60 x 0.60 x 0.03 m at Z = 0.895 m)
    std.rbox("laminate_worktop", (1.600, 0.600, 0.030), (0, 0, 0.895), mat=M["laminate_top"], parent=root, bev=0.002)

    # 3. Dual-Tap Sparkling / Boiling Water Font Dispenser (Zip HydroTap style at X = -0.35)
    # Countertop font column with swan-neck dual lever spout
    cyl_axis("hydrotap_column", 0.026, 0.280, (-0.35, 0, 1.050), M["chrome"], root, axis="Z", verts=20, bev=0.002)
    cyl_axis("hydrotap_swan_neck", 0.014, 0.220, (-0.35, -0.080, 1.180), M["chrome"], root, axis="Y", verts=16)
    cyl_axis("hydrotap_aerator", 0.016, 0.035, (-0.35, -0.180, 1.140), M["chrome"], root, axis="Z", verts=14)
    # Dual touch control levers (Red boiling, Blue sparkling)
    cyl_axis("lever_boiling_red", 0.006, 0.040, (-0.375, -0.020, 1.200), M["led_screen"], root, axis="Z", verts=12)
    cyl_axis("lever_chilled_blue", 0.006, 0.040, (-0.325, -0.020, 1.200), M["led_screen"], root, axis="Z", verts=12)
    # Recessed font drip tray flush in countertop
    std.rbox("hydrotap_font_tray", (0.240, 0.180, 0.015), (-0.35, -0.160, 0.912), mat=M["stainless"], parent=root, bev=0.002)

    # Under-counter chiller/boiler tank module (inside cabinet, visible at plumbing port)
    std.rbox("hydrotap_chiller_unit", (0.350, 0.420, 0.450), (-0.35, 0.020, 0.380), mat=M["stainless"], parent=root, bev=0.004)

    # 4. Condiment Carousel & Tea Caddy Drawer Station (loc X = 0.38)
    # Rotating lazy-susan condiment organizer carousel (acrylic & bamboo)
    cyl_axis("condiment_turn_disc", 0.160, 0.015, (0.38, 0, 0.920), M["birch_ply"], root, axis="Z", verts=24)
    # Canisters for sugar, stirrers, sweeteners, and tea pods
    for ci in range(4):
        ang = ci * math.pi / 2
        cx = 0.38 + 0.09 * math.cos(ang)
        cy = 0.09 * math.sin(ang)
        cyl_axis(f"condiment_jar_{ci}", 0.030, 0.100, (cx, cy, 0.970), M["stainless"], root, axis="Z", verts=16, bev=0.002)

    # Upper stacked napkin dispenser
    std.rbox("napkin_dispenser", (0.140, 0.140, 0.160), (0.65, 0.120, 0.990), mat=M["stainless"], parent=root, bev=0.003)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building pantry_counter (3 variants)...")
    r_kitchenette = build_kitchenette_breakroom(0.0, M)
    r_coffee      = build_high_bar_coffee_counter(3.0, M)
    r_vending     = build_compact_vending_counter(5.6, M)
    roots = [r_kitchenette, r_coffee, r_vending]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total pantry_counter tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("pantry_counter", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED pantry_counter: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
