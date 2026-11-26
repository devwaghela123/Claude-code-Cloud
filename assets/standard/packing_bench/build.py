"""AVITOR Standard Kit: packing_bench (Factory & Industrial pack, asset #68).
Ergonomic industrial packaging workstations & shipping packing tables.

Variants:
  - anti_static_esd_electronics_bench: 1800 x 900 x 1950 mm ESD-safe electronics packaging station on steel C-leg frame,
                                       grey static-dissipative laminate top, dual utility shelves with carton dividers,
                                       louver panel with 6 parts bins, overhead LED luminaire, 8-outlet power channel.
  - heavy_duty_kraft_shipping_table: 2000 x 950 x 2000 mm warehouse packaging table with 40 mm oiled butcher-block
                                     maple top, lower cardboard carton shelf, dual roll dispensers (bubble wrap & kraft paper
                                     with rotary slide cutter), and angled thermal label printer shelf.
  - dual_operator_conveyor_packing_station: 2400 x 1000 x 1900 mm dual-sided packaging station integrated over a center
                                            gravity roller conveyor bed, dual tilting work shelves, overhead tool balancer,
                                            barcode scanner gun, and flush digital shipping scale with LCD readout.

Real dimensions:
  - anti_static_esd_electronics_bench: 1800 x 900 x 1950 mm.
  - heavy_duty_kraft_shipping_table: 2000 x 950 x 2000 mm.
  - dual_operator_conveyor_packing_station: 2400 x 1000 x 1900 mm.
  - Standards: Lista Workstations, Sovella Ergonomic Benches, Global Industrial Packaging Tables.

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
    m_steel_blue   = std._principled("steel_powder_blue", S("#1E4B7A"), rough=0.40, noise=0.04)
    m_steel_grey   = std._principled("steel_powder_grey", S("#3C4044"), rough=0.42, noise=0.04)
    m_esd_laminate = std._principled("laminate_esd_grey", S("#9CA0A4"), rough=0.48, noise=0.05)
    m_maple_wood   = std._principled("maple_butcher_block", S("#C89E68"), rough=0.42, noise=0.08)
    m_kraft_paper  = std._principled("kraft_paper_roll", S("#9E7648"), rough=0.75, noise=0.12)
    m_bubble_wrap  = std._principled("bubble_wrap_trans", S("#E6ECEF"), rough=0.25, trans=0.70, ior=1.49)
    m_galv_roller  = std._principled("roller_galvanized_steel", S("#A8ACB0"), rough=0.30, metal=1.0)
    m_chrome       = std.M("chrome")
    m_bin_blue     = std._principled("parts_bin_poly_blue", S("#1658A4"), rough=0.35)
    m_bin_red      = std._principled("parts_bin_poly_red", S("#BA2020"), rough=0.35)
    m_bin_yellow   = std._principled("parts_bin_poly_yellow", S("#D8A212"), rough=0.35)
    m_led_light    = std._principled("led_task_luminaire", (0.95, 0.98, 1.0), rough=0.2, emis=(0.95, 0.98, 1.0), emis_s=14.0)
    m_scale_lcd    = std._principled("scale_lcd_screen", S("#061A28"), rough=0.1, emis=S("#1C80FF"), emis_s=10.0)
    m_scanner_gun  = std._principled("scanner_gun_rubber", S("#161718"), rough=0.55)
    m_carton_box   = std._principled("cardboard_corrugated_box", S("#A47E50"), rough=0.70, noise=0.10)
    m_printer_body = std._principled("label_printer_dark", S("#202224"), rough=0.35)

    return dict(
        steel_blue=m_steel_blue,
        steel_grey=m_steel_grey,
        esd_laminate=m_esd_laminate,
        maple_wood=m_maple_wood,
        kraft_paper=m_kraft_paper,
        bubble_wrap=m_bubble_wrap,
        galv_roller=m_galv_roller,
        chrome=m_chrome,
        bin_blue=m_bin_blue,
        bin_red=m_bin_red,
        bin_yellow=m_bin_yellow,
        led_light=m_led_light,
        scale_lcd=m_scale_lcd,
        scanner_gun=m_scanner_gun,
        carton_box=m_carton_box,
        printer_body=m_printer_body,
    )

# ---------------------------------------------------------------- Variant 1: Anti-Static ESD Electronics Bench
def build_esd_bench(x_off, M):
    root = std.root("packing_bench__anti_static_esd_electronics_bench", loc=(x_off, 0, 0))

    # Overall Dimensions: 1800 x 900 x 1950 mm (Work surface H: 850 mm, Z = 0.0 to 1.950 m)
    # 1. Welded Heavy Steel C-Leg Frame (Blue powder-coated, 50x50 mm box tube)
    for lx in (-0.820, 0.820):
        # Bottom sled foot (50 x 850 x 50 mm)
        std.rbox(f"esd_foot_{lx}", (0.050, 0.850, 0.050), (lx, 0.000, 0.025), mat=M["steel_blue"], parent=root, bev=0.003)
        # Vertical rear upright leg (50 x 50 x 800 mm)
        std.rbox(f"esd_leg_post_{lx}", (0.050, 0.050, 0.800), (lx, 0.380, 0.425), mat=M["steel_blue"], parent=root, bev=0.003)
        # Top cantilever support arm (50 x 850 x 50 mm under table)
        std.rbox(f"esd_top_arm_{lx}", (0.050, 0.850, 0.050), (lx, 0.000, 0.825), mat=M["steel_blue"], parent=root, bev=0.003)
        # Leveling glides on foot ends
        for fy in (-0.380, 0.380):
            cyl_axis(f"esd_glide_{lx}_{fy}", 0.020, 0.015, (lx, fy, 0.008), mat=M["chrome"], parent=root, axis="Z", verts=16)

    # Frame cross tie beam
    std.rbox("esd_frame_tie_beam", (1.640, 0.050, 0.050), (0, 0.380, 0.400), mat=M["steel_blue"], parent=root, bev=0.003)

    # 2. Static-Dissipative Laminate Worktop (1800 x 900 x 38 mm, Z = 0.850 m)
    std.rbox("esd_worktop", (1.800, 0.900, 0.038), (0, 0.000, 0.869), mat=M["esd_laminate"], parent=root, bev=0.006, seg=3)
    # Dual ESD Grounding Wrist-Strap Banana Jack Blocks (Mounted under front edge)
    for jx in (-0.600, 0.600):
        std.rbox(f"esd_jack_box_{jx}", (0.060, 0.040, 0.025), (jx, -0.430, 0.835), mat=M["steel_grey"], parent=root, bev=0.002)
        cyl_axis(f"esd_banana_port_{jx}", 0.006, 0.010, (jx, -0.452, 0.835), mat=M["chrome"], parent=root, axis="Y", verts=12)

    # 3. Overhead Vertical Cantilever Uprights (Rising from rear to Z = 1.950 m)
    for ux in (-0.750, 0.750):
        std.rbox(f"overhead_upright_{ux}", (0.040, 0.060, 1.050), (ux, 0.410, 1.425), mat=M["steel_blue"], parent=root, bev=0.003)

    # 4. 8-Outlet Grounded Electrical Power Channel (Mounted across uprights at Z = 1.050 m)
    std.rbox("esd_power_channel", (1.500, 0.045, 0.060), (0, 0.410, 1.050), mat=M["steel_grey"], parent=root, bev=0.003)
    # Outlets
    for oi in range(6):
        ox = -0.500 + oi * 0.200
        std.rbox(f"power_outlet_{oi}", (0.045, 0.005, 0.035), (ox, 0.385, 1.050), mat=M["steel_blue"], parent=root)

    # 5. Rear Louvered Steel Parts Panel (1500 x 400 mm at Z = 1.250 m)
    std.rbox("louvered_panel_back", (1.500, 0.015, 0.340), (0, 0.410, 1.250), mat=M["steel_grey"], parent=root, bev=0.003)
    # 6 Hanging Polypropylene Parts Storage Bins (2 blue, 2 red, 2 yellow)
    bin_colors = [M["bin_blue"], M["bin_blue"], M["bin_red"], M["bin_red"], M["bin_yellow"], M["bin_yellow"]]
    for bi in range(6):
        bx = -0.625 + bi * 0.250
        std.rbox(f"parts_bin_body_{bi}", (0.180, 0.160, 0.110), (bx, 0.320, 1.250), mat=bin_colors[bi], parent=root, bev=0.005)

    # 6. Dual Steel Overhead Utility Shelves with Carton Dividers (Z = 1.550 m and Z = 1.800 m)
    for si, sz in enumerate((1.550, 1.800)):
        # Shelf deck (1600 x 360 x 25 mm)
        std.rbox(f"utility_shelf_{si}", (1.600, 0.360, 0.025), (0, 0.350, sz), mat=M["steel_grey"], parent=root, bev=0.003)
        # Steel Wire Vertical Carton Dividers (4 dividers per shelf)
        for di in range(4):
            dx = -0.600 + di * 0.400
            std.rbox(f"shelf_divider_{si}_{di}", (0.008, 0.340, 0.180), (dx, 0.350, sz + 0.100), mat=M["chrome"], parent=root, bev=0.002)

    # 7. Overhead Cantilever Task Luminaire (Z = 1.950 m, forward projection Y = 0.050 m)
    # Forward cantilever hanger arms
    for hx in (-0.750, 0.750):
        std.rbox(f"luminaire_arm_{hx}", (0.030, 0.400, 0.030), (hx, 0.210, 1.940), mat=M["steel_blue"], parent=root, bev=0.002)
    # Light fixture body (1500 x 180 x 50 mm)
    std.rbox("luminaire_housing", (1.500, 0.180, 0.045), (0, 0.050, 1.940), mat=M["steel_grey"], parent=root, bev=0.004)
    std.rbox("luminaire_diffuser", (1.460, 0.150, 0.008), (0, 0.050, 1.915), mat=M["led_light"], parent=root)

    return root

# ---------------------------------------------------------------- Variant 2: Heavy-Duty Kraft Shipping Table
def build_kraft_shipping_table(x_off, M):
    root = std.root("packing_bench__heavy_duty_kraft_shipping_table", loc=(x_off, 0, 0))

    # Overall Dimensions: 2000 x 950 x 2000 mm (Worktop H 850 mm)
    # 1. Heavy 40 mm Hard Maple Butcher-Block Tabletop (2000 x 950 x 40 mm, Z = 0.810 to 0.850 m)
    std.rbox("maple_worktop_slab", (2.000, 0.950, 0.040), (0, 0, 0.830), mat=M["maple_wood"], parent=root, bev=0.008, seg=3)

    # 2. Heavy Welded Tubular Steel H-Leg Frame (Grey powder-coat, 60x60 mm tube)
    for lx in (-0.900, 0.900):
        for ly in (-0.400, 0.400):
            cyl_axis(f"table_leg_{lx}_{ly}", 0.030, 0.800, (lx, ly, 0.400), mat=M["steel_grey"], parent=root, axis="Z", verts=20, bev=0.003)
            cyl_axis(f"table_leveler_{lx}_{ly}", 0.024, 0.020, (lx, ly, 0.010), mat=M["chrome"], parent=root, axis="Z", verts=16)
        # Side H-crossbar
        std.rbox(f"leg_side_cross_{lx}", (0.050, 0.800, 0.050), (lx, 0, 0.200), mat=M["steel_grey"], parent=root, bev=0.003)

    # 3. Lower Full-Width Heavy Steel Shelf for Flat Cardboard Cartons (Z = 0.200 m)
    std.rbox("lower_carton_shelf", (1.800, 0.800, 0.030), (0, 0, 0.215), mat=M["steel_grey"], parent=root, bev=0.004)
    # Stacks of flat corrugated cardboard shipping boxes
    for bi, bx in enumerate((-0.550, 0.000, 0.550)):
        std.rbox(f"carton_stack_{bi}", (0.450, 0.650, 0.160), (bx, 0, 0.310), mat=M["carton_box"], parent=root, bev=0.005)

    # 4. Under-Table Kraft Packaging Paper Roll Dispenser & Rotary Slide Cutter (Z = 0.550 m)
    # Steel mandrel rod
    cyl_axis("kraft_mandrel_rod", 0.014, 1.100, (0, 0.250, 0.550), mat=M["chrome"], parent=root, axis="X", verts=16)
    # 750 mm wide Kraft Packing Paper Roll (Ø240 mm cylinder)
    cyl_axis("kraft_paper_roll", 0.120, 0.750, (0, 0.250, 0.550), mat=M["kraft_paper"], parent=root, axis="X", verts=32, bev=0.015)
    # Under-table rotary slide cutter guide bar
    std.rbox("kraft_cutter_bar", (0.850, 0.030, 0.040), (0, -0.380, 0.780), mat=M["chrome"], parent=root, bev=0.002)

    # 5. Overhead Vertical Frame Uprights (Z = 0.850 to 2.000 m)
    for ux in (-0.850, 0.850):
        std.rbox(f"kraft_upright_{ux}", (0.050, 0.050, 1.150), (ux, 0.420, 1.425), mat=M["steel_grey"], parent=root, bev=0.003)

    # 6. Upper Bubble Wrap Roll Dispenser Mandrel (Z = 1.350 m, Ø320 mm bubble roll)
    cyl_axis("bubble_mandrel_rod", 0.016, 1.600, (0, 0.350, 1.350), mat=M["chrome"], parent=root, axis="X", verts=16)
    cyl_axis("bubble_wrap_roll", 0.160, 1.200, (0, 0.350, 1.350), mat=M["bubble_wrap"], parent=root, axis="X", verts=36, bev=0.020)

    # 7. Angled Upper Document / Thermal Shipping Label Printer Shelf (Z = 1.750 m)
    std.rbox("printer_shelf_deck", (1.700, 0.380, 0.025), (0, 0.320, 1.750), mat=M["steel_grey"], parent=root,
             rot=(math.radians(10), 0, 0), bev=0.003)
    # Zebra Thermal Barcode Shipping Label Printer
    std.rbox("zebra_printer_box", (0.240, 0.300, 0.180), (-0.450, 0.300, 1.880), mat=M["printer_body"], parent=root, bev=0.005)
    std.rbox("zebra_label_slot",  (0.120, 0.010, 0.015), (-0.450, 0.145, 1.860), mat=M["kraft_paper"], parent=root)
    # Document storage tray / clipboard rack
    std.rbox("document_tray", (0.350, 0.280, 0.100), (0.400, 0.300, 1.830), mat=M["steel_grey"], parent=root, bev=0.003)

    return root

# ---------------------------------------------------------------- Variant 3: Dual Operator Conveyor Packing Station
def build_dual_conveyor_station(x_off, M):
    root = std.root("packing_bench__dual_operator_conveyor_packing_station", loc=(x_off, 0, 0))

    # Overall Dimensions: 2400 x 1000 x 1900 mm (Bed H 820 mm)
    # 1. Central Gravity Roller Conveyor Bed (2400 x 500 mm, Z = 0.820 m)
    # Heavy side C-channels
    std.rbox("conveyor_channel_front", (2.400, 0.040, 0.100), (0, -0.230, 0.770), mat=M["steel_blue"], parent=root, bev=0.003)
    std.rbox("conveyor_channel_rear",  (2.400, 0.040, 0.100), (0,  0.230, 0.770), mat=M["steel_blue"], parent=root, bev=0.003)
    # 24 Galvanized Steel Conveyor Rollers (Ø50 mm on 100 mm pitch)
    for ri in range(24):
        rx = -1.150 + ri * 0.100
        cyl_axis(f"conveyor_roller_{ri}", 0.025, 0.420, (rx, 0, 0.820), mat=M["galv_roller"], parent=root, axis="Y", verts=16, bev=0.001)

    # Conveyor Support Legs (4 heavy square tube pairs)
    for lx in (-1.050, 0.000, 1.050):
        for ly in (-0.230, 0.230):
            cyl_axis(f"conveyor_leg_{lx}_{ly}", 0.025, 0.720, (lx, ly, 0.360), mat=M["steel_blue"], parent=root, axis="Z", verts=16, bev=0.002)

    # 2. Dual Operator Worktables flanking the conveyor (Front operator at Y = -0.380 m, Rear operator at Y = +0.380 m)
    # Front operator packing wing (1800 x 280 x 30 mm)
    std.rbox("operator_front_wing", (1.800, 0.260, 0.030), (0, -0.380, 0.820), mat=M["esd_laminate"], parent=root, bev=0.004)
    # Rear operator packing wing (1800 x 280 x 30 mm)
    std.rbox("operator_rear_wing",  (1.800, 0.260, 0.030), (0,  0.380, 0.820), mat=M["esd_laminate"], parent=root, bev=0.004)

    # 3. Flush-Mounted Digital Shipping Scale Cutout (in front operator table, X = -0.450 m)
    std.rbox("shipping_scale_platter", (0.360, 0.240, 0.015), (-0.450, -0.380, 0.835), mat=M["chrome"], parent=root, bev=0.002)
    # Scale LCD Weight Display Terminal (mounted on flexible gooseneck stalk)
    cyl_axis("scale_stalk", 0.008, 0.180, (-0.680, -0.450, 0.910), mat=M["chrome"], parent=root, axis="Z", verts=12)
    std.rbox("scale_display_box", (0.120, 0.040, 0.080), (-0.680, -0.450, 1.000), mat=M["printer_body"], parent=root, bev=0.003)
    std.rbox("scale_display_screen", (0.090, 0.004, 0.045), (-0.680, -0.472, 1.000), mat=M["scale_lcd"], parent=root)

    # 4. Barcode Handheld Scanner Gun & Holster (X = 0.450 m)
    std.rbox("scanner_holster", (0.080, 0.080, 0.120), (0.450, -0.480, 0.860), mat=M["steel_blue"], parent=root, bev=0.003)
    std.rbox("scanner_gun_body", (0.050, 0.140, 0.160), (0.450, -0.480, 0.940), mat=M["scanner_gun"], parent=root, bev=0.005)

    # 5. Overhead Portal Bridge Arch for Tool Balancer (Z = 0.820 to 1.900 m)
    for ax in (-1.100, 1.100):
        std.rbox(f"portal_post_{ax}", (0.050, 0.050, 1.080), (ax, 0, 1.360), mat=M["steel_blue"], parent=root, bev=0.003)
    # Overhead bridge rail (2400 x 50 x 50 mm at Z = 1.900 m)
    std.rbox("portal_bridge_rail", (2.400, 0.050, 0.050), (0, 0, 1.900), mat=M["steel_blue"], parent=root, bev=0.003)

    # Pneumatic Tool Balancer & Retractable Hose (Spring drop at center)
    cyl_axis("balancer_canister", 0.055, 0.120, (0, 0, 1.780), mat=M["bin_yellow"], parent=root, axis="Z", verts=20, bev=0.004)
    cyl_axis("balancer_cable", 0.004, 0.350, (0, 0, 1.545), mat=M["chrome"], parent=root, axis="Z", verts=8)
    std.rbox("pneumatic_taping_gun", (0.060, 0.160, 0.140), (0, 0, 1.340), mat=M["printer_body"], parent=root, bev=0.004)

    # Active corrugated carton on conveyor bed
    std.rbox("conveyor_carton_active", (0.400, 0.340, 0.280), (0.350, 0, 0.985), mat=M["carton_box"], parent=root, bev=0.006)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building packing_bench (3 variants)...")
    r_esd     = build_esd_bench(0.0, M)
    r_kraft   = build_kraft_shipping_table(2.4, M)
    r_convey  = build_dual_conveyor_station(5.0, M)
    roots = [r_esd, r_kraft, r_convey]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total packing_bench tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("packing_bench", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.60)
    elapsed = time.time() - t0
    print(f"FINISHED packing_bench: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
