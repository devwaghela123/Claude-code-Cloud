"""AVITOR Standard Kit: canteen_fridge (Factory & Canteen pack, asset #66).
Commercial display refrigerator & reach-in coolers.

Variants:
  - double_glass_door_reach_in: 1370 x 810 x 2030 mm commercial double glass door reach-in cooler in powder-coated
                                white with black trim, 8 wire shelves, vertical door LEDs, top illuminated canopy,
                                digital thermostat controller, and bottom condensing unit.
  - triple_door_supermarket_cooler: 1980 x 810 x 2060 mm high-capacity 3-door glass merchandiser in architectural
                                   matte black, 15 cantilever shelves with beverage stock, ECM fan grille.
  - undercounter_pass_through: 1500 x 750 x 850 mm low-profile satin stainless steel undercounter pass-through
                               refrigerator with dual solid stainless doors front and rear, 304 marine-edge worktop.

Real dimensions:
  - double_glass_door_reach_in: 1370 x 810 x 2030 mm.
  - triple_door_supermarket_cooler: 1980 x 810 x 2060 mm.
  - undercounter_pass_through: 1500 x 750 x 850 mm.
  - Standards: True Manufacturing GDM Series, Turbo Air TGM Series, Blue Star Commercial, NSF-7 certified.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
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
    m_white_powder = std._principled("fridge_white_powder", S("#EDEDEA"), rough=0.30, noise=0.04)
    m_black_powder = std._principled("fridge_black_powder", S("#1A1B1C"), rough=0.40, noise=0.04)
    m_trim_dark    = std._principled("fridge_trim_dark", S("#26282A"), rough=0.50, noise=0.04)
    m_stainless    = std._principled("fridge_stainless_304", S("#B8BBBE"), rough=0.22, metal=1.0, noise=0.04)
    m_chrome       = std.M("chrome")
    m_glass        = std._principled("glass_fridge_double_pane", (1, 1, 1), rough=0.02, trans=0.94, ior=1.52)
    m_shelf_white  = std._principled("wire_shelf_pvc_white", S("#E2E2DF"), rough=0.35, noise=0.02)
    m_shelf_black  = std._principled("wire_shelf_epoxy_black", S("#202122"), rough=0.35, noise=0.02)
    m_led_light    = std._principled("led_interior_cold_white", (0.95, 0.98, 1.0), rough=0.2, emis=(0.95, 0.98, 1.0), emis_s=14.0)
    m_canopy_lit   = std._principled("canopy_translucent_lit", (1.0, 0.98, 0.92), rough=0.3, emis=(1.0, 0.98, 0.92), emis_s=8.0)
    m_temp_blue    = std._principled("temp_readout_blue", S("#1060D0"), rough=0.2, emis=S("#1C80FF"), emis_s=10.0)
    m_grille_black = std._principled("grille_condenser_black", S("#141516"), rough=0.60)
    m_can_red      = std._principled("can_beverage_red", S("#C81820"), rough=0.25, metal=0.6)
    m_can_blue     = std._principled("can_beverage_blue", S("#1850B0"), rough=0.25, metal=0.6)
    m_can_gold     = std._principled("can_beverage_gold", S("#C89520"), rough=0.25, metal=0.7)
    m_can_silver   = std._principled("can_beverage_silver", S("#B0B5B8"), rough=0.25, metal=0.9)

    return dict(
        white_powder=m_white_powder,
        black_powder=m_black_powder,
        trim_dark=m_trim_dark,
        stainless=m_stainless,
        chrome=m_chrome,
        glass=m_glass,
        shelf_white=m_shelf_white,
        shelf_black=m_shelf_black,
        led_light=m_led_light,
        canopy_lit=m_canopy_lit,
        temp_blue=m_temp_blue,
        grille_black=m_grille_black,
        can_red=m_can_red,
        can_blue=m_can_blue,
        can_gold=m_can_gold,
        can_silver=m_can_silver,
    )

def add_shelf_beverage_row(name, loc, num, M, parent):
    """Row of assorted beverage cans on refrigerator shelf."""
    colors = [M["can_red"], M["can_blue"], M["can_gold"], M["can_silver"]]
    for ci in range(num):
        cx = loc[0] - (num - 1) * 0.035 + ci * 0.070
        mat = colors[ci % len(colors)]
        cyl_axis(f"{name}_can_{ci}", 0.032, 0.120, (cx, loc[1], loc[2] + 0.060), mat=mat, parent=parent, axis="Z", verts=16, bev=0.002)

# ---------------------------------------------------------------- Variant 1: Double Glass Door Reach-In
def build_double_glass_door(x_off, M):
    root = std.root("canteen_fridge__double_glass_door_reach_in", loc=(x_off, 0, 0))

    # Overall Dimensions: 1370 x 810 x 2030 mm (Z = 0.0 to 2.030 m)
    # 1. Swivel Casters / Leveling Feet (Z = 0.0 to 0.060 m)
    for cx, cy in ((-0.620, -0.340), (0.620, -0.340), (-0.620, 0.340), (0.620, 0.340)):
        cyl_axis(f"caster_wheel_{cx}_{cy}", 0.030, 0.024, (cx, cy, 0.030), mat=M["trim_dark"], parent=root, axis="X", verts=16)
        cyl_axis(f"caster_stem_{cx}_{cy}", 0.012, 0.030, (cx, cy, 0.045), mat=M["stainless"], parent=root, axis="Z", verts=12)

    # 2. Main Insulated Cabinet Body (1370 x 810 x 1970 mm, Z = 0.060 to 2.030 m)
    std.rbox("cabinet_outer_shell", (1.370, 0.810, 1.970), (0, 0, 1.045), mat=M["white_powder"], parent=root, bev=0.010, seg=3)
    # Inner Refrigerated Cavity (White enamel liner)
    std.rbox("cabinet_inner_cavity", (1.270, 0.650, 1.340), (0, 0.030, 1.150), mat=M["white_powder"], parent=root, bev=0.006)

    # 3. Bottom Condensing Unit Housing & Louvered Grille (Z = 0.060 to 0.440 m)
    std.rbox("condenser_grille_frame", (1.330, 0.020, 0.360), (0, -0.405, 0.240), mat=M["trim_dark"], parent=root, bev=0.004)
    # Horizontal ventilation louvre slats
    for li in range(6):
        lz = 0.100 + li * 0.050
        std.rbox(f"condenser_louvre_{li}", (1.270, 0.008, 0.025), (0, -0.418, lz), mat=M["grille_black"], parent=root, rot=(math.radians(20), 0, 0))

    # Digital Microcomputer Thermostat / Temperature Controller
    std.rbox("controller_bezel", (0.120, 0.010, 0.050), (0.500, -0.415, 0.360), mat=M["trim_dark"], parent=root, bev=0.002)
    std.rbox("controller_display_screen", (0.090, 0.004, 0.032), (0.500, -0.422, 0.360), mat=M["temp_blue"], parent=root)

    # 4. Top Illuminated Sign Canopy (Z = 1.820 to 2.030 m)
    std.rbox("canopy_housing_box", (1.350, 0.040, 0.200), (0, -0.395, 1.920), mat=M["trim_dark"], parent=root, bev=0.005)
    std.rbox("canopy_acrylic_face", (1.290, 0.008, 0.170), (0, -0.418, 1.920), mat=M["canopy_lit"], parent=root)

    # 5. Dual Double-Pane Tempered Glass Self-Closing Doors (Left & Right, Z = 0.450 to 1.810 m)
    for di, dx in enumerate((-0.325, 0.325)):
        # Black Anodized Aluminum Outer Door Frame (640 x 40 x 1350 mm)
        std.rbox(f"door_outer_frame_{di}", (0.640, 0.040, 1.350), (dx, -0.405, 1.130), mat=M["trim_dark"], parent=root, bev=0.005)
        # Double-Pane Insulated Tempered Glass Panel (560 x 16 x 1270 mm)
        std.rbox(f"door_glass_pane_{di}", (0.560, 0.016, 1.270), (dx, -0.405, 1.130), mat=M["glass"], parent=root)
        # Full-Length Recessed Extruded Door Handle (on outer edge)
        hx = dx + (0.280 if di == 0 else -0.280)
        std.rbox(f"door_recess_handle_{di}", (0.024, 0.025, 1.200), (hx, -0.420, 1.130), mat=M["black_powder"], parent=root, bev=0.003)
        # Self-closing heavy torsion hinge at top and bottom corner
        hpx = dx + (-0.300 if di == 0 else 0.300)
        for hz in (0.470, 1.790):
            cyl_axis(f"door_hinge_{di}_{hz}", 0.012, 0.035, (hpx, -0.405, hz), mat=M["stainless"], parent=root, axis="Z", verts=12)

    # 6. Internal Vertical Cold White LED Lighting Strips (Flanking the door mullions)
    for lx in (-0.610, 0.000, 0.610):
        std.rbox(f"interior_led_strip_{lx}", (0.018, 0.020, 1.280), (lx, -0.350, 1.140), mat=M["led_light"], parent=root)

    # 7. Interior Shelving System: 4 Heavy White PVC-Coated Wire Cantilever Shelves per side (8 Shelves)
    # Slotted stainless steel vertical pilasters
    for px in (-0.610, -0.040, 0.040, 0.610):
        for py in (-0.220, 0.280):
            std.rbox(f"shelf_pilaster_{px}_{py}", (0.012, 0.012, 1.260), (px, py, 1.140), mat=M["stainless"], parent=root)

    for si, sz in enumerate((0.620, 0.940, 1.260, 1.580)):
        # Left Shelf (580 x 540 x 20 mm)
        std.rbox(f"shelf_left_frame_{si}", (0.580, 0.540, 0.016), (-0.325, 0.040, sz), mat=M["shelf_white"], parent=root, bev=0.003)
        # Right Shelf
        std.rbox(f"shelf_right_frame_{si}", (0.580, 0.540, 0.016), (0.325, 0.040, sz), mat=M["shelf_white"], parent=root, bev=0.003)
        # Product Stocking: Beverage cans on shelves
        add_shelf_beverage_row(f"bev_stock_l_{si}", (-0.325, 0.040, sz), 6, M, root)
        add_shelf_beverage_row(f"bev_stock_r_{si}", ( 0.325, 0.040, sz), 6, M, root)

    return root

# ---------------------------------------------------------------- Variant 2: Triple Door Supermarket Cooler
def build_triple_door_cooler(x_off, M):
    root = std.root("canteen_fridge__triple_door_supermarket_cooler", loc=(x_off, 0, 0))

    # Overall Dimensions: 1980 x 810 x 2060 mm (Z = 0.0 to 2.060 m)
    # 1. Heavy Base Foundation & Feet
    for cx in (-0.900, -0.300, 0.300, 0.900):
        for cy in (-0.340, 0.340):
            cyl_axis(f"triple_foot_{cx}_{cy}", 0.035, 0.035, (cx, cy, 0.018), mat=M["trim_dark"], parent=root, axis="Z", verts=16)

    # 2. Sleek Architectural Matte Black Cabinet (1980 x 810 x 2020 mm, Z = 0.040 to 2.060 m)
    std.rbox("triple_outer_shell", (1.980, 0.810, 2.020), (0, 0, 1.050), mat=M["black_powder"], parent=root, bev=0.010, seg=3)
    # Inner Cavity (Black internal finish with white led illumination)
    std.rbox("triple_inner_cavity", (1.880, 0.650, 1.400), (0, 0.030, 1.160), mat=M["black_powder"], parent=root, bev=0.006)

    # 3. Bottom Condensing / ECM Fan Compartment (Z = 0.040 to 0.420 m)
    std.rbox("triple_grille_frame", (1.940, 0.020, 0.360), (0, -0.405, 0.230), mat=M["black_powder"], parent=root, bev=0.004)
    for li in range(6):
        lz = 0.090 + li * 0.050
        std.rbox(f"triple_louvre_{li}", (1.880, 0.008, 0.025), (0, -0.418, lz), mat=M["grille_black"], parent=root, rot=(math.radians(20), 0, 0))
    # Digital Status Display
    std.rbox("triple_controller_box", (0.140, 0.010, 0.050), (0.750, -0.415, 0.340), mat=M["black_powder"], parent=root, bev=0.002)
    std.rbox("triple_controller_screen", (0.110, 0.004, 0.032), (0.750, -0.422, 0.340), mat=M["temp_blue"], parent=root)

    # 4. Top Low-Profile Architectural Black Sign Canopy (Z = 1.860 to 2.060 m)
    std.rbox("triple_canopy_box", (1.950, 0.035, 0.190), (0, -0.395, 1.955), mat=M["black_powder"], parent=root, bev=0.004)
    std.rbox("triple_canopy_face", (1.890, 0.008, 0.150), (0, -0.416, 1.955), mat=M["canopy_lit"], parent=root)

    # 5. 3 Black Anodized Aluminum Framed Glass Doors (Left, Center, Right, Z = 0.430 to 1.850 m)
    for di, dx in enumerate((-0.630, 0.000, 0.630)):
        # Door outer frame (610 x 40 x 1410 mm)
        std.rbox(f"triple_door_frame_{di}", (0.610, 0.040, 1.410), (dx, -0.405, 1.140), mat=M["black_powder"], parent=root, bev=0.005)
        # Double pane tempered glass
        std.rbox(f"triple_door_glass_{di}", (0.530, 0.016, 1.330), (dx, -0.405, 1.140), mat=M["glass"], parent=root)
        # Full-height slim black handle
        hx = dx + 0.260
        std.rbox(f"triple_door_handle_{di}", (0.020, 0.024, 1.250), (hx, -0.420, 1.140), mat=M["black_powder"], parent=root, bev=0.003)

    # 6. Internal Vertical LED Strips on Door Mullions
    for lx in (-0.920, -0.315, 0.315, 0.920):
        std.rbox(f"triple_led_strip_{lx}", (0.016, 0.018, 1.340), (lx, -0.350, 1.140), mat=M["led_light"], parent=root)

    # 7. Interior Shelving: 5 Heavy Black Epoxy Wire Cantilever Shelves per section (15 Shelves Total)
    for si, sz in enumerate((0.550, 0.820, 1.090, 1.360, 1.630)):
        for di, dx in enumerate((-0.630, 0.000, 0.630)):
            std.rbox(f"triple_shelf_{di}_{si}", (0.580, 0.540, 0.016), (dx, 0.040, sz), mat=M["shelf_black"], parent=root, bev=0.003)
            add_shelf_beverage_row(f"triple_stock_{di}_{si}", (dx, 0.040, sz), 6, M, root)

    return root

# ---------------------------------------------------------------- Variant 3: Undercounter Pass-Through
def build_undercounter_pass_through(x_off, M):
    root = std.root("canteen_fridge__undercounter_pass_through", loc=(x_off, 0, 0))

    # Overall Dimensions: 1500 x 750 x 850 mm (Worktop H 850 mm, Z = 0.0 to 0.850 m)
    # Dual front & rear stainless doors (Pass-through between kitchen and service counter)

    # 1. 150 mm Heavy Commercial Stainless Tubular Legs with Adjustable Bullet Feet (Z = 0.0 to 0.150 m)
    for lx, ly in ((-0.680, -0.310), (0.680, -0.310), (-0.680, 0.310), (0.680, 0.310)):
        cyl_axis(f"ss_leg_tube_{lx}_{ly}", 0.022, 0.120, (lx, ly, 0.080), mat=M["stainless"], parent=root, axis="Z", verts=16, bev=0.002)
        cyl_axis(f"ss_bullet_foot_{lx}_{ly}", 0.018, 0.035, (lx, ly, 0.018), mat=M["chrome"], parent=root, axis="Z", verts=16)

    # 2. Main Commercial 304 Satin Stainless Steel Cabinet (1500 x 750 x 650 mm, Z = 0.150 to 0.800 m)
    std.rbox("undercounter_body", (1.500, 0.740, 0.650), (0, 0, 0.475), mat=M["stainless"], parent=root, bev=0.008, seg=3)

    # 3. Heavy-Duty 304 Satin Stainless Steel Countertop with Marine Edge (Z = 0.800 to 0.850 m)
    # Main flat slab (1500 x 750 x 40 mm)
    std.rbox("ss_worktop_slab", (1.500, 0.750, 0.040), (0, 0, 0.820), mat=M["stainless"], parent=root, bev=0.006, seg=3)
    # Raised Marine Anti-Drip Perimeter Edge Lip (Raised 10 mm rim on front and back edges)
    std.rbox("marine_edge_front", (1.500, 0.020, 0.012), (0, -0.365, 0.846), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("marine_edge_rear",  (1.500, 0.020, 0.012), (0,  0.365, 0.846), mat=M["stainless"], parent=root, bev=0.002)

    # 4. Dual Solid Stainless Steel Front Doors (Y = -0.370 m, Left & Right)
    for di, dx in enumerate((-0.350, 0.350)):
        # Solid insulated door panel
        std.rbox(f"front_ss_door_{di}", (0.640, 0.035, 0.580), (dx, -0.375, 0.475), mat=M["stainless"], parent=root, bev=0.005)
        # Recessed horizontal finger pull handle
        std.rbox(f"front_door_handle_{di}", (0.160, 0.015, 0.025), (dx, -0.395, 0.700), mat=M["trim_dark"], parent=root, bev=0.002)
        # Heavy-duty cam-lift stainless hinge knuckles
        hx = dx + (-0.300 if di == 0 else 0.300)
        for hz in (0.220, 0.730):
            cyl_axis(f"front_hinge_{di}_{hz}", 0.010, 0.035, (hx, -0.375, hz), mat=M["chrome"], parent=root, axis="Z", verts=12)

    # 5. Dual Solid Stainless Steel REAR Doors (Pass-Through Access: Y = +0.370 m)
    for di, dx in enumerate((-0.350, 0.350)):
        std.rbox(f"rear_ss_door_{di}", (0.640, 0.035, 0.580), (dx, 0.375, 0.475), mat=M["stainless"], parent=root, bev=0.005)
        std.rbox(f"rear_door_handle_{di}", (0.160, 0.015, 0.025), (dx, 0.395, 0.700), mat=M["trim_dark"], parent=root, bev=0.002)
        hx = dx + (-0.300 if di == 0 else 0.300)
        for hz in (0.220, 0.730):
            cyl_axis(f"rear_hinge_{di}_{hz}", 0.010, 0.035, (hx, 0.375, hz), mat=M["chrome"], parent=root, axis="Z", verts=12)

    # 6. Side Mechanical Ventilation Grille & Digital Controller (Right side, X = +0.755 m)
    std.rbox("side_grille_panel", (0.015, 0.500, 0.450), (0.752, 0, 0.475), mat=M["stainless"], parent=root, bev=0.003)
    for li in range(6):
        lz = 0.320 + li * 0.050
        std.rbox(f"side_grille_slot_{li}", (0.018, 0.420, 0.018), (0.755, 0, lz), mat=M["grille_black"], parent=root)

    # Digital Dixell / Carel Thermostat Controller (Front upper corner, X = -0.680 m)
    std.rbox("under_controller_bezel", (0.090, 0.010, 0.045), (-0.680, -0.375, 0.730), mat=M["trim_dark"], parent=root, bev=0.002)
    std.rbox("under_controller_screen", (0.070, 0.004, 0.030), (-0.680, -0.382, 0.730), mat=M["temp_blue"], parent=root)

    # Interior Cantilever Stainless Shelves (Adjustable)
    std.rbox("under_shelf_left",  (0.600, 0.560, 0.016), (-0.350, 0, 0.470), mat=M["stainless"], parent=root, bev=0.002)
    std.rbox("under_shelf_right", (0.600, 0.560, 0.016), ( 0.350, 0, 0.470), mat=M["stainless"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building canteen_fridge (3 variants)...")
    r_double = build_double_glass_door(0.0, M)
    r_triple = build_triple_door_cooler(2.0, M)
    r_under  = build_undercounter_pass_through(4.2, M)
    roots = [r_double, r_triple, r_under]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total canteen_fridge tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("canteen_fridge", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.60)
    elapsed = time.time() - t0
    print(f"FINISHED canteen_fridge: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
