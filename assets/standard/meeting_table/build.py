"""AVITOR Standard Kit: meeting_table (Office & Facility Pack, asset #83).
Commercial meeting, conference, and training tables.

Variants:
  - boardroom_boat_table_12p: 12-person executive boat-shaped boardroom table in American walnut with reverse chamfer,
                              brushed aluminium flip-up power/data boxes, faceted pedestals with cable risers, and
                              12 cantilever ribbed leather conference chairs.
  - round_huddle_table_4p: 4-person collaborative round huddle table (Ø1200 mm) in Scandinavian white oak with bevelled edge,
                           central black tulip trumpet base, central Qi wireless charger, and 4 curved tub chairs on oak legs.
  - modular_flip_training_table: Set of 3 nesting flip-top training conference tables with ganging clips, dry-erase laminate tops
                                 with urethane bumper edges, quick-release flip levers, locking castors, and perforated modesty panels.

Real dimensions:
  - boardroom_boat_table_12p: ~4600 x 2000 x 880 mm (table 4200 x 1400 x 750 mm with 12 chairs).
  - round_huddle_table_4p: ~1900 x 1900 x 800 mm (table Ø1200 x 750 mm with 4 tub chairs).
  - modular_flip_training_table: ~4700 x 800 x 740 mm (three 1500 x 600 mm modular tables).
  - Herman Miller / Steelcase / Vitra / Knoll standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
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
    # Woods
    m_walnut = std._principled("walnut_american_rich", S("#422A1D"), rough=0.35, noise=0.04)
    m_oak_scandi = std._principled("oak_scandi_blonde", S("#D0B89C"), rough=0.38, noise=0.04)
    m_oak_dark = std._principled("oak_stained_black", S("#1C1D1E"), rough=0.45, noise=0.03)

    # Metals & Hardwares
    m_alu_brushed = std._principled("aluminium_brushed_table", S("#C0C3C7"), rough=0.22, metal=0.9, noise=0.03)
    m_chrome = std.M("chrome")
    m_matte_black = std._principled("metal_architectural_black", S("#18191B"), rough=0.40)
    m_steel_frame = std._principled("steel_chassis_dark", S("#282A2D"), rough=0.45)

    # Leather & Upholstery
    m_leather_black = std._principled("leather_ribbed_black", S("#151617"), rough=0.42, noise=0.06)
    m_polyprop_shell = std._principled("polyprop_tub_shell", S("#E8EAEC"), rough=0.35)

    # Laminates & Plastics
    m_dry_erase_white = std._principled("laminate_dry_erase_white", S("#F5F7FA"), rough=0.12)
    m_urethane_edge = std._principled("urethane_bumper_black", S("#1A1A1A"), rough=0.55)
    m_castor_grey = std._principled("castor_urethane_grey", S("#505458"), rough=0.40)
    m_qi_charger = std._principled("qi_charger_glass", S("#0D0E10"), rough=0.08, coat=1.0)
    m_led_qi_ring = std._principled("qi_led_indicator", S("#00E5FF"), rough=0.2, emis=S("#00E5FF"), emis_s=2.5)

    return dict(
        walnut=m_walnut,
        oak_scandi=m_oak_scandi,
        oak_dark=m_oak_dark,
        alu_brushed=m_alu_brushed,
        chrome=m_chrome,
        matte_black=m_matte_black,
        steel_frame=m_steel_frame,
        leather_black=m_leather_black,
        polyprop_shell=m_polyprop_shell,
        dry_erase_white=m_dry_erase_white,
        urethane_edge=m_urethane_edge,
        castor_grey=m_castor_grey,
        qi_charger=m_qi_charger,
        led_qi_ring=m_led_qi_ring,
    )

# ---------------------------------------------------------------- Variant 1: boardroom_boat_table_12p
def build_boardroom_boat_table(x_offset, M):
    root = std.root("meeting_table__boardroom_boat_table_12p", loc=(x_offset, 0, 0))

    # Real dimensions: Table 4.20 m long x 1.40 m wide (center) tapering to 1.10 m (ends), 750 mm height.
    # 1. Main Boat-Shaped Tabletop (built in 3 segmented walnut slabs with reverse chamfer)
    # Center section (2.00 x 1.40 m)
    std.rbox("tabletop_center", (2.00, 1.40, 0.040), (0, 0, 0.730), mat=M["walnut"], parent=root, bev=0.005)
    # Left boat end section (1.10 x 1.25 m at X = -1.55 m, tapering to 1.10 m)
    std.rbox("tabletop_left", (1.10, 1.25, 0.040), (-1.55, 0, 0.730), mat=M["walnut"], parent=root, bev=0.005)
    # Right boat end section (1.10 x 1.25 m at X = +1.55 m)
    std.rbox("tabletop_right", (1.10, 1.25, 0.040), (1.55, 0, 0.730), mat=M["walnut"], parent=root, bev=0.005)
    # Knife-edge reverse chamfer perimeter under-apron
    std.rbox("tabletop_apron", (4.16, 1.20, 0.025), (0, 0, 0.700), mat=M["matte_black"], parent=root, bev=0.004)

    # 2. Three Brushed Aluminium Flip-Up Power & Data Modules along Centerline
    for pi, px in enumerate((-1.20, 0.0, 1.20)):
        # Brushed alu bezel frame (300 x 140 mm)
        std.rbox(f"power_box_bezel_{pi}", (0.300, 0.140, 0.006), (px, 0, 0.753), mat=M["alu_brushed"], parent=root, bev=0.002)
        # Flip-up hinged lid with brush bristle grommet slit
        std.rbox(f"power_box_lid_{pi}", (0.260, 0.100, 0.004), (px, 0, 0.755), mat=M["alu_brushed"], parent=root, bev=0.001)

    # 3. Two Faceted Architectural Pedestal Bases with Cable Risers (loc X = -1.10, +1.10)
    for bi, bx in enumerate((-1.10, 1.10)):
        # Faceted pedestal column (matte architectural black steel)
        std.rbox(f"pedestal_base_{bi}", (0.550, 0.450, 0.680), (bx, 0, 0.350), mat=M["matte_black"], parent=root, bev=0.008)
        # Brushed aluminium accent plinth ring at floor
        std.rbox(f"pedestal_plinth_{bi}", (0.580, 0.480, 0.025), (bx, 0, 0.012), mat=M["alu_brushed"], parent=root, bev=0.002)
        # Vertical cable riser channel cover on inner face
        std.rbox(f"cable_riser_{bi}", (0.080, 0.020, 0.640), (bx + (0.28 if bi == 0 else -0.28), 0, 0.350), mat=M["alu_brushed"], parent=root, bev=0.002)

    # 4. Under-Table Structural Steel Beam Spanning Pedestals
    std.rbox("under_support_beam", (3.20, 0.120, 0.060), (0, 0, 0.670), mat=M["steel_frame"], parent=root, bev=0.002)

    # 5. Twelve Cantilever Conference Chairs (Eames Soft Pad style)
    # Chair builder helper
    def add_chair(name, loc, rot_z):
        c_root = bpy.data.objects.new(f"chair_{name}", None)
        c_root.empty_display_type = "PLAIN_AXES"
        c_root.location = loc
        c_root.rotation_euler = (0, 0, rot_z)
        std._link(c_root, root)

        # Chrome cantilever sled base (continuous tubular loop)
        # Floor runners
        cyl_axis(f"{name}_sled_l", 0.012, 0.520, (-0.24, 0, 0.012), M["chrome"], c_root, axis="Y", verts=12)
        cyl_axis(f"{name}_sled_r", 0.012, 0.520, (0.24, 0, 0.012), M["chrome"], c_root, axis="Y", verts=12)
        # Front vertical riser columns
        cyl_axis(f"{name}_riser_l", 0.012, 0.440, (-0.24, -0.24, 0.230), M["chrome"], c_root, axis="Z", verts=12)
        cyl_axis(f"{name}_riser_r", 0.012, 0.440, (0.24, -0.24, 0.230), M["chrome"], c_root, axis="Z", verts=12)
        # Seat support bars extending back
        cyl_axis(f"{name}_bar_l", 0.012, 0.460, (-0.24, 0, 0.450), M["chrome"], c_root, axis="Y", verts=12)
        cyl_axis(f"{name}_bar_r", 0.012, 0.460, (0.24, 0, 0.450), M["chrome"], c_root, axis="Y", verts=12)

        # Seat cushion (ribbed horizontal stitched black leather)
        std.rbox(f"{name}_seat_cushion", (0.520, 0.480, 0.060), (0, 0.02, 0.460), mat=M["leather_black"], parent=c_root, bev=0.006)
        # Backrest cushion
        std.rbox(f"{name}_back_cushion", (0.500, 0.050, 0.440), (0, 0.24, 0.680), mat=M["leather_black"], parent=c_root, bev=0.006, rot=(math.radians(-8), 0, 0))
        # Chrome armrests with leather arm pads
        for side, ax in (("l", -0.28), ("r", 0.28)):
            cyl_axis(f"{name}_arm_post_{side}", 0.010, 0.220, (ax, 0.02, 0.560), M["chrome"], c_root, axis="Z", verts=10)
            std.rbox(f"{name}_arm_pad_{side}", (0.045, 0.260, 0.018), (ax, 0.04, 0.670), mat=M["leather_black"], parent=c_root, bev=0.003)

    # 5 Chairs along front (-Y, facing +Y)
    for ci, cx in enumerate((-1.60, -0.80, 0.0, 0.80, 1.60)):
        add_chair(f"front_{ci}", (cx, -0.85, 0.0), 0.0)

    # 5 Chairs along rear (+Y, facing -Y)
    for ci, cx in enumerate((-1.60, -0.80, 0.0, 0.80, 1.60)):
        add_chair(f"rear_{ci}", (cx, 0.85, 0.0), math.pi)

    # 1 Chair at Head Left (-X, facing +X)
    add_chair("head_left", (-2.25, 0.0, 0.0), -math.pi / 2)
    # 1 Chair at Head Right (+X, facing -X)
    add_chair("head_right", (2.25, 0.0, 0.0), math.pi / 2)

    return root

# ---------------------------------------------------------------- Variant 2: round_huddle_table_4p
def build_round_huddle_table(x_offset, M):
    root = std.root("meeting_table__round_huddle_table_4p", loc=(x_offset, 0, 0))

    # Real dimensions: Ø1200 mm tabletop, 750 mm height, with 4 tub chairs.
    # 1. Circular Scandinavian White Oak Tabletop (Ø1200 mm x 30 mm thick)
    cyl_axis("round_tabletop", 0.600, 0.030, (0, 0, 0.735), M["oak_scandi"], root, axis="Z", verts=36, bev=0.004)
    # Reverse bevel under-apron ring
    cyl_axis("round_under_apron", 0.560, 0.020, (0, 0, 0.710), M["matte_black"], root, axis="Z", verts=32, bev=0.002)

    # 2. Central Flush Qi Inductive Wireless Phone Charger (Ø100 mm)
    cyl_axis("qi_charger_glass", 0.050, 0.004, (0, 0, 0.752), M["qi_charger"], root, axis="Z", verts=24)
    # Cyan LED glowing indicator ring around Qi pad
    cyl_axis("qi_led_ring", 0.054, 0.002, (0, 0, 0.751), M["led_qi_ring"], root, axis="Z", verts=24)

    # 3. Central Black Tulip Trumpet Base (Saarinen style)
    # Bottom circular flanged disc (Ø600 mm)
    cyl_axis("tulip_base_disc", 0.300, 0.018, (0, 0, 0.009), M["matte_black"], root, axis="Z", verts=32, bev=0.003)
    # Trumpet flare neck
    cyl_axis("tulip_lower_cone", 0.180, 0.120, (0, 0, 0.070), M["matte_black"], root, axis="Z", verts=28, bev=0.010)
    # Central cylindrical column (Ø90 mm)
    cyl_axis("tulip_column", 0.045, 0.540, (0, 0, 0.380), M["matte_black"], root, axis="Z", verts=24)
    # Top mounting collar plate
    cyl_axis("tulip_top_collar", 0.160, 0.015, (0, 0, 0.680), M["matte_black"], root, axis="Z", verts=24)

    # 4. Four Curved Scandinavian Tub Chairs on Splayed Solid Oak Legs (Hay AAC style)
    def add_tub_chair(name, dist, angle_rad):
        c_x = dist * math.cos(angle_rad)
        c_y = dist * math.sin(angle_rad)
        c_rot = angle_rad + math.pi  # Facing towards table center

        c_root = bpy.data.objects.new(f"tub_chair_{name}", None)
        c_root.empty_display_type = "PLAIN_AXES"
        c_root.location = (c_x, c_y, 0.0)
        c_root.rotation_euler = (0, 0, c_rot)
        std._link(c_root, root)

        # 4 Splayed solid white oak legs
        for li, (lx, ly, rx, ry) in enumerate((
            (-0.18, -0.18, math.radians(-10), math.radians(-10)),
            (0.18, -0.18, math.radians(-10), math.radians(10)),
            (-0.18, 0.18, math.radians(10), math.radians(-10)),
            (0.18, 0.18, math.radians(10), math.radians(10)),
        )):
            cyl_axis(f"{name}_leg_{li}", 0.016, 0.440, (lx, ly, 0.220), M["oak_scandi"], c_root, rot=(rx, ry, 0), verts=14, bev=0.002)

        # Central steel leg connector plate
        std.rbox(f"{name}_leg_spider", (0.240, 0.240, 0.015), (0, 0, 0.435), mat=M["matte_black"], parent=c_root)

        # Molded organic polypropylene tub shell seat
        std.rbox(f"{name}_shell_seat", (0.500, 0.480, 0.060), (0, 0, 0.465), mat=M["polyprop_shell"], parent=c_root, bev=0.015)
        # Curved enveloping backrest & arms
        std.rbox(f"{name}_shell_back", (0.480, 0.060, 0.360), (0, 0.22, 0.620), mat=M["polyprop_shell"], parent=c_root, bev=0.012, rot=(math.radians(-6), 0, 0))
        std.rbox(f"{name}_shell_arm_l", (0.050, 0.320, 0.240), (-0.23, 0.06, 0.560), mat=M["polyprop_shell"], parent=c_root, bev=0.010)
        std.rbox(f"{name}_shell_arm_r", (0.050, 0.320, 0.240), (0.23, 0.06, 0.560), mat=M["polyprop_shell"], parent=c_root, bev=0.010)

    # 4 Chairs at 90° intervals around table
    for ti, ang in enumerate((0.0, math.pi / 2, math.pi, 3 * math.pi / 2)):
        add_tub_chair(f"chair_{ti}", 0.85, ang)

    return root

# ---------------------------------------------------------------- Variant 3: modular_flip_training_table
def build_modular_flip_training_table(x_offset, M):
    root = std.root("meeting_table__modular_flip_training_table", loc=(x_offset, 0, 0))

    # Real dimensions: 3 Nesting Flip-Top Tables (each 1500 x 600 x 740 mm).
    # Arranged side-by-side with quick-connect ganging clips.
    # Table 1: Left (X = -1.55 m, in use / flat).
    # Table 2: Center (X = 0.00 m, in use / flat).
    # Table 3: Right (X = +1.55 m, flipped upright at 80° angle to demonstrate nesting functionality).

    for ti, (tx, is_flipped) in enumerate(((-1.55, False), (0.0, False), (1.55, True))):
        prefix = f"flip_table_{ti}"
        t_root = bpy.data.objects.new(f"t_root_{ti}", None)
        t_root.empty_display_type = "PLAIN_AXES"
        t_root.location = (tx, 0, 0)
        std._link(t_root, root)

        # 1. Dual Tubular Steel T-Leg Assemblies (at X = ±0.60 m from table center)
        for side, lx in (("left", -0.60), ("right", 0.60)):
            # Die-cast aluminium foot bar with urethane dual-wheel locking castors
            std.rbox(f"{prefix}_foot_bar_{side}", (0.060, 0.560, 0.040), (lx, 0, 0.065), mat=M["matte_black"], parent=t_root, bev=0.003)
            # Two dual-wheel locking swivel castors per foot bar
            for cy in (-0.24, 0.24):
                cyl_axis(f"{prefix}_castor_stem_{side}_{cy}", 0.010, 0.025, (lx, cy, 0.045), M["chrome"], t_root, axis="Z", verts=12)
                cyl_axis(f"{prefix}_castor_wheel_{side}_{cy}", 0.025, 0.035, (lx, cy, 0.025), M["castor_grey"], t_root, axis="X", verts=16, bev=0.002)

            # Vertical tubular leg column (Ø40 mm)
            cyl_axis(f"{prefix}_leg_post_{side}", 0.020, 0.620, (lx, 0, 0.380), M["matte_black"], t_root, axis="Z", verts=18, bev=0.002)

            # Heavy cast aluminium flip-pivot hinge bracket on top of leg column
            std.rbox(f"{prefix}_pivot_hinge_{side}", (0.070, 0.080, 0.060), (lx, 0, 0.700), mat=M["alu_brushed"], parent=t_root, bev=0.002)

        # 2. Transverse Connecting Beam & Perforated Modesty Panel
        cyl_axis(f"{prefix}_cross_beam", 0.018, 1.200, (0, 0, 0.680), M["matte_black"], t_root, axis="X", verts=14)
        # Perforated sheet steel modesty panel (1.20 x 0.25 m)
        std.rbox(f"{prefix}_modesty_panel", (1.200, 0.004, 0.240), (0, 0.120, 0.540), mat=M["matte_black"], parent=t_root, bev=0.001)

        # 3. Quick-Release Flip Levers underneath table edge
        for hx in (-0.50, 0.50):
            std.rbox(f"{prefix}_flip_lever_{hx}", (0.040, 0.080, 0.020), (hx, -0.240, 0.690), mat=M["matte_black"], parent=t_root, bev=0.002)

        # 4. Tabletop: 1500 x 600 x 28 mm Dry-Erase White Laminate with Urethane Bumper Edge
        flip_angle = math.radians(78) if is_flipped else 0.0
        # If flipped, rotate around hinge pivot at Z = 0.710 m
        rot_top = (flip_angle, 0, 0)
        top_y = 0.26 * math.sin(flip_angle) if is_flipped else 0.0
        top_z = 0.725 + 0.26 * (1.0 - math.cos(flip_angle)) if is_flipped else 0.725

        # Tabletop slab
        std.rbox(f"{prefix}_top_slab", (1.500, 0.600, 0.028), (0, top_y, top_z), mat=M["dry_erase_white"], parent=t_root, bev=0.002, rot=rot_top)
        # Black cast urethane impact bumper bullnose edge
        std.rbox(f"{prefix}_urethane_edge", (1.508, 0.608, 0.032), (0, top_y, top_z), mat=M["urethane_edge"], parent=t_root, bev=0.004, rot=rot_top)

        # 5. Stainless Steel Quick-Connect Ganging Clamps (connecting adjacent tables)
        if ti < 2:
            std.rbox(f"ganging_clamp_{ti}", (0.080, 0.035, 0.025), (tx + 0.775, -0.260, 0.710), mat=M["chrome"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building meeting_table (3 variants)...")
    r_boat     = build_boardroom_boat_table(0.0, M)
    r_round    = build_round_huddle_table(4.0, M)
    r_modular  = build_modular_flip_training_table(8.0, M)
    roots = [r_boat, r_round, r_modular]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total meeting_table tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("meeting_table", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.45)
    elapsed = time.time() - t0
    print(f"FINISHED meeting_table: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
