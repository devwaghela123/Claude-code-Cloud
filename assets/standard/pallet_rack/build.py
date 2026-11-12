"""AVITOR Standard Kit: pallet_rack (Tier 4 / Film 04: Factory Pack, asset #59).
Heavy-duty industrial warehouse pallet racking systems, selective bays, drive-in racking, and cantilever storage.

Variants:
  - standard_heavy_duty: Standard selective warehouse pallet rack bay (2700 x 1100 x 4800 mm) with teardrop blue upright
                         frames, 3 safety orange step beam levels, wire mesh decks, stored loaded wooden pallets with
                         shrink-wrapped cargo cartons, and floor yellow column impact protectors.
  - drive_in_rack: High-density forklift drive-in / drive-through racking bay with heavy structural channel uprights,
                   continuous galvanized pallet support guide rails, top overhead tie beams, rear cross-bracing, and
                   heavy yellow floor guide tracks for forklift wheels.
  - cantilever_rack: Heavy industrial wide-flange I-beam cantilever racking system for long pipe and bar stock storage,
                     with heavy base channels, 4 levels of tapered cantilever arms with end stop pins, diagonal tension
                     rod cross-bracing, and bundled steel pipes.

Real dimensions:
  - standard_heavy_duty: 2700 x 1100 x 4800 mm.
  - drive_in_rack: 2700 x 1200 x 4800 mm.
  - cantilever_rack: 2600 x 1200 x 4800 mm.
  - RMI (Rack Manufacturers Institute) MH16.1 / FEM 10.2.02 / Dexion / Interlake Mecalux / Ridg-U-Rak standards.

Origin: (0, 0, 0) at floor level. Front faces -Y.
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
    # Safety Paint Metals
    m_safety_blue = std._principled("steel_safety_blue", S("#184E88"), rough=0.35, noise=0.03)
    m_safety_orange = std._principled("steel_safety_orange", S("#E85A04"), rough=0.35, noise=0.03)
    m_safety_yellow = std._principled("steel_safety_yellow", S("#F2B200"), rough=0.35, noise=0.03)
    m_galv_steel = std._principled("steel_galvanized", S("#B0B6BC"), rough=0.40, metal=0.9, noise=0.06)
    m_structural_steel = std._principled("steel_structural_dark", S("#42464C"), rough=0.45, metal=0.85, noise=0.04)

    # Pallets & Stored Goods
    m_pallet_pine = std._principled("wood_pallet_pine", S("#C8AB82"), rough=0.60, noise=0.08)
    m_kraft_box = std._principled("cardboard_kraft_box", S("#A88358"), rough=0.65, noise=0.05)
    m_shrinkwrap = std._principled("plastic_shrinkwrap", (0.90, 0.92, 0.94), rough=0.15, trans=0.72, coat=0.8)
    m_steel_pipes = std._principled("steel_pipes_bundle", S("#4E5256"), rough=0.25, metal=1.0, noise=0.02)
    m_hardware_bolt = std._principled("steel_hardware_bolt", S("#909498"), rough=0.25, metal=1.0)

    return dict(
        safety_blue=m_safety_blue,
        safety_orange=m_safety_orange,
        safety_yellow=m_safety_yellow,
        galv_steel=m_galv_steel,
        structural_steel=m_structural_steel,
        pallet_pine=m_pallet_pine,
        kraft_box=m_kraft_box,
        shrinkwrap=m_shrinkwrap,
        steel_pipes=m_steel_pipes,
        hardware_bolt=m_hardware_bolt,
    )

def build_wood_pallet(name, loc, M, parent=None):
    """Standard Euro / GMA wooden pallet (1200 x 800 x 144 mm)."""
    p_root = bpy.data.objects.new(name, None)
    p_root.location = loc
    std._link(p_root, parent)

    # 3 Bottom skid runners (1200 x 100 x 22 mm along X)
    for ry in (-0.350, 0.0, 0.350):
        std.rbox(f"{name}_bot_runner_{ry}", (1.200, 0.100, 0.022), (0, ry, 0.011), mat=M["pallet_pine"], parent=p_root, bev=0.002)

    # 9 Spacer blocks (100 x 100 x 78 mm)
    for bx in (-0.550, 0.0, 0.550):
        for by in (-0.350, 0.0, 0.350):
            std.rbox(f"{name}_block_{bx}_{by}", (0.100, 0.100, 0.078), (bx, by, 0.061), mat=M["pallet_pine"], parent=p_root, bev=0.002)

    # 3 Stringer cross-boards (100 x 800 x 22 mm along Y)
    for sx in (-0.550, 0.0, 0.550):
        std.rbox(f"{name}_stringer_{sx}", (0.100, 0.800, 0.022), (sx, 0, 0.111), mat=M["pallet_pine"], parent=p_root, bev=0.002)

    # 5 Top deck boards (1200 x 120 x 22 mm along X)
    for ty in (-0.340, -0.170, 0.0, 0.170, 0.340):
        std.rbox(f"{name}_deck_{ty}", (1.200, 0.120, 0.022), (0, ty, 0.133), mat=M["pallet_pine"], parent=p_root, bev=0.002)

    # Cargo block of stacked shrink-wrapped cartons (1100 x 740 x 800 mm)
    std.rbox(f"{name}_cargo_core", (1.100, 0.740, 0.800), (0, 0, 0.544), mat=M["kraft_box"], parent=p_root, bev=0.010, seg=2)
    std.rbox(f"{name}_shrinkwrap_layer", (1.110, 0.750, 0.805), (0, 0, 0.544), mat=M["shrinkwrap"], parent=p_root, bev=0.012, seg=2)

    return p_root

# ---------------------------------------------------------------- Variant 1: Standard Heavy-Duty Selective Pallet Rack
def build_standard_heavy_duty(x_off, M):
    root = std.root("pallet_rack__standard_heavy_duty", loc=(x_off, 0, 0))

    # 1. 2 Upright Truss Frames (Left at X = -1.300 m, Right at X = +1.300 m)
    # Height = 4800 mm, Depth = 1100 mm (Y = -0.050 to -1.050 m)
    for ux, uname in ((-1.300, "L"), (1.300, "R")):
        # Front and rear roll-formed steel upright column posts (90 x 70 mm box profile)
        for uy, p_name in ((-0.050, "back"), (-1.050, "front")):
            std.rbox(f"upright_post_{uname}_{p_name}", (0.090, 0.070, 4.800), (ux, uy, 2.400), mat=M["safety_blue"], parent=root, bev=0.003)
            # Heavy baseplate (160 x 140 x 12 mm) with anchor bolts
            std.rbox(f"baseplate_{uname}_{p_name}", (0.160, 0.140, 0.012), (ux, uy, 0.006), mat=M["safety_blue"], parent=root, bev=0.002)
            for bx in (-0.050, 0.050):
                cyl_axis(f"anchor_bolt_{uname}_{p_name}_{bx}", 0.009, 0.035, (ux + bx, uy, 0.020), M["hardware_bolt"], root, axis="Z", verts=12)

        # Horizontal & Diagonal Truss Bracing between front and rear posts (40 x 30 mm channels)
        # Horizontal strut bars at bottom, mid, and top
        for hz in (0.150, 2.400, 4.700):
            std.rbox(f"truss_horiz_{uname}_{hz}", (0.030, 0.930, 0.040), (ux, -0.550, hz), mat=M["galv_steel"], parent=root, bev=0.002)

        # Diagonal zigzag truss lacing bars
        diag_z_steps = [0.150, 1.250, 2.400, 3.550, 4.700]
        for di in range(len(diag_z_steps) - 1):
            z1 = diag_z_steps[di]
            z2 = diag_z_steps[di + 1]
            z_mid = (z1 + z2) * 0.5
            y_mid = -0.550
            dz = z2 - z1
            dy = 0.930 if (di % 2 == 0) else -0.930
            diag_len = math.sqrt(dz*dz + dy*dy)
            diag_ang = math.atan2(dz, dy)
            cyl_axis(f"truss_diag_{uname}_{di}", 0.018, diag_len, (ux, y_mid, z_mid), M["galv_steel"], root,
                     rot=(diag_ang - math.pi/2, 0, 0), verts=14, bev=0.002)

    # 2. 3 Beam Levels (Z = 0.500 m, Z = 1.900 m, Z = 3.300 m)
    # Heavy roll-formed box step beams (120 x 50 mm profile, length 2510 mm, safety orange)
    beam_levels = [0.500, 1.900, 3.300]
    for bi, bz in enumerate(beam_levels):
        # Front beam (Y = -1.050 m)
        std.rbox(f"step_beam_front_{bi}", (2.510, 0.050, 0.120), (0, -1.050, bz), mat=M["safety_orange"], parent=root, bev=0.003)
        # Back beam (Y = -0.050 m)
        std.rbox(f"step_beam_back_{bi}", (2.510, 0.050, 0.120), (0, -0.050, bz), mat=M["safety_orange"], parent=root, bev=0.003)

        # Heavy beam end connector brackets with locking safety pins (at X = ±1.250 m)
        for cx in (-1.250, 1.250):
            std.rbox(f"beam_connector_F_{bi}_{cx}", (0.012, 0.070, 0.220), (cx, -1.050, bz), mat=M["safety_orange"], parent=root, bev=0.002)
            std.rbox(f"beam_connector_B_{bi}_{cx}", (0.012, 0.070, 0.220), (cx, -0.050, bz), mat=M["safety_orange"], parent=root, bev=0.002)
            cyl_axis(f"safety_pin_F_{bi}_{cx}", 0.006, 0.040, (cx, -1.080, bz + 0.050), M["safety_yellow"], root, axis="Y", verts=12)

        # Wire Mesh Decking Panels (Waterfall style wire mesh decks with 3 support channels)
        # Deck panel spanning between front and back beams: 2480 x 1000 x 30 mm at Z = bz + 0.040 m
        std.rbox(f"wire_mesh_deck_{bi}", (2.480, 0.980, 0.008), (0, -0.550, bz + 0.056), mat=M["galv_steel"], parent=root, bev=0.001)
        # Flared support hat channels underneath wire mesh (3 per bay)
        for hx in (-0.800, 0.0, 0.800):
            std.rbox(f"deck_channel_{bi}_{hx}", (0.050, 0.980, 0.035), (hx, -0.550, bz + 0.035), mat=M["galv_steel"], parent=root, bev=0.001)

        # Loaded Pallets on Beams (2 pallets per level: Left at X = -0.650 m, Right at X = +0.650 m)
        build_wood_pallet(f"pallet_{bi}_L", (-0.650, -0.550, bz + 0.060), M, parent=root)
        build_wood_pallet(f"pallet_{bi}_R", (0.650, -0.550, bz + 0.060), M, parent=root)

    # 3. High-Visibility Yellow Floor Column Impact Protectors (on front uprights at Z = 0.0 to 0.400 m)
    for px in (-1.300, 1.300):
        std.rbox(f"column_guard_{px}", (0.160, 0.140, 0.400), (px, -1.090, 0.200), mat=M["safety_yellow"], parent=root, bev=0.012, seg=2)
        # Black hazard stripes decal bar
        std.rbox(f"guard_hazard_stripe_{px}", (0.162, 0.004, 0.060), (px, -1.162, 0.250), mat=M["structural_steel"], parent=root)

    return root

# ---------------------------------------------------------------- Variant 2: Drive-In High-Density Pallet Rack
def build_drive_in_rack(x_off, M):
    root = std.root("pallet_rack__drive_in_rack", loc=(x_off, 0, 0))

    # 1. 4 Heavy Structural Channel Upright Posts (Left X = -1.250 m, Right X = +1.250 m, Y = -0.100 and -1.100 m)
    # Height = 4800 mm, Open central tunnel clearance width = 2300 mm
    for ux, uname in ((-1.250, "L"), (1.250, "R")):
        for uy, p_name in ((-0.100, "back"), (-1.100, "front")):
            std.rbox(f"drivein_post_{uname}_{p_name}", (0.100, 0.080, 4.800), (ux, uy, 2.400), mat=M["safety_blue"], parent=root, bev=0.003)
            std.rbox(f"drivein_base_{uname}_{p_name}", (0.180, 0.160, 0.014), (ux, uy, 0.007), mat=M["safety_blue"], parent=root, bev=0.002)

        # Side bracing between front and rear posts
        for sz in (0.300, 1.800, 3.300, 4.700):
            std.rbox(f"drivein_side_strut_{uname}_{sz}", (0.035, 0.920, 0.050), (ux, -0.600, sz), mat=M["galv_steel"], parent=root, bev=0.002)

    # 2. Continuous Galvanized Pallet Support Guide Rails (running front-to-back at 3 levels)
    # Cantilevered shelf angles (120 x 80 x 6 mm angle profile, length 1100 mm) along Left & Right sides
    # Levels at Z = 1.200, 2.400, 3.600 m
    for rz in (1.200, 2.400, 3.600):
        # Left continuous rail (X = -1.050 m)
        std.rbox(f"support_rail_L_{rz}", (0.080, 1.100, 0.080), (-1.080, -0.600, rz), mat=M["galv_steel"], parent=root, bev=0.003)
        # Right continuous rail (X = +1.050 m)
        std.rbox(f"support_rail_R_{rz}", (0.080, 1.100, 0.080), (1.080, -0.600, rz), mat=M["galv_steel"], parent=root, bev=0.003)
        # Cantilever support arms connecting uprights to rails
        for ax in (-1.170, 1.170):
            for ay in (-0.100, -1.100):
                std.rbox(f"rail_arm_{ax}_{ay}_{rz}", (0.100, 0.060, 0.080), (ax, ay, rz), mat=M["safety_orange"], parent=root, bev=0.002)

        # Pallet loaded on the rail level
        build_wood_pallet(f"drivein_pallet_{rz}", (0, -0.600, rz + 0.040), M, parent=root)

    # 3. Top Overhead Heavy Structural Tie Beams & Rear X-Bracing (Leaving entire center bay open for forklift drive-in!)
    # Top front tie beam (Z = 4.750 m, Y = -1.100 m)
    std.rbox("top_tie_beam_front", (2.600, 0.080, 0.120), (0, -1.100, 4.750), mat=M["safety_orange"], parent=root, bev=0.003)
    # Top rear tie beam (Z = 4.750 m, Y = -0.100 m)
    std.rbox("top_tie_beam_rear", (2.600, 0.080, 0.120), (0, -0.100, 4.750), mat=M["safety_orange"], parent=root, bev=0.003)

    # Rear X-bracing steel tension rods (at Y = -0.060 m, Z = 2.400 to 4.750 m)
    cyl_axis("rear_x_brace_1", 0.014, 3.400, (0, -0.060, 3.550), M["galv_steel"], root, rot=(0, math.radians(48), 0), verts=14)
    cyl_axis("rear_x_brace_2", 0.014, 3.400, (0, -0.060, 3.550), M["galv_steel"], root, rot=(0, math.radians(-48), 0), verts=14)

    # 4. Floor Wheel Guide Tracks (Heavy Yellow Floor Angle Rails to guide forklift tires and prevent impact)
    # Left & right floor guide channels: 100 x 100 x 8 mm angle, length 1100 mm at X = ±0.950 m, Z = 0.050 m
    for gx in (-0.950, 0.950):
        std.rbox(f"floor_guide_rail_{gx}", (0.080, 1.100, 0.080), (gx, -0.600, 0.040), mat=M["safety_yellow"], parent=root, bev=0.004)
        # Entry flared lead-in chamfer shoe at front (Y = -1.150 m)
        std.rbox(f"guide_lead_in_{gx}", (0.120, 0.120, 0.080), (gx, -1.180, 0.040), mat=M["safety_yellow"], parent=root, bev=0.006)

    return root

# ---------------------------------------------------------------- Variant 3: Heavy Cantilever Storage Rack
def build_cantilever_rack(x_off, M):
    root = std.root("pallet_rack__cantilever_rack", loc=(x_off, 0, 0))

    # 1. 2 Heavy Structural Wide-Flange I-Beam Columns (at X = -0.750 m and +0.750 m)
    # Height = 4800 mm, W10 profile: 250 x 200 mm I-beam at Y = -0.150 m
    for cx in (-0.750, 0.750):
        # Column central web plate (thickness 14 mm)
        std.rbox(f"canti_col_web_{cx}", (0.014, 0.220, 4.800), (cx, -0.150, 2.400), mat=M["safety_blue"], parent=root, bev=0.002)
        # Column front & back flanges (200 x 16 mm plates)
        std.rbox(f"canti_col_flange_F_{cx}", (0.200, 0.016, 4.800), (cx, -0.260, 2.400), mat=M["safety_blue"], parent=root, bev=0.002)
        std.rbox(f"canti_col_flange_B_{cx}", (0.200, 0.016, 4.800), (cx, -0.040, 2.400), mat=M["safety_blue"], parent=root, bev=0.002)

        # Heavy Structural Base Channel (1200 mm long, extending forward into -Y from -0.050 to -1.150 m, height 200 mm)
        std.rbox(f"canti_base_beam_{cx}", (0.200, 1.150, 0.200), (cx, -0.625, 0.100), mat=M["safety_blue"], parent=root, bev=0.004)
        # Base anchor bolt plates
        std.rbox(f"canti_base_plate_F_{cx}", (0.260, 0.180, 0.016), (cx, -1.150, 0.008), mat=M["safety_blue"], parent=root, bev=0.002)
        std.rbox(f"canti_base_plate_B_{cx}", (0.260, 0.180, 0.016), (cx, -0.050, 0.008), mat=M["safety_blue"], parent=root, bev=0.002)

    # 2. 4 Levels of Heavy Tapered Cantilever Arms (length 880 mm, projecting forward into -Y)
    # Bolted to front column flanges at Z = 1.100, 2.100, 3.100, 4.100 m
    # Tapered arm: 140 mm deep at column, 80 mm deep at tip, with vertical end stop pin
    for ai, az in enumerate([1.100, 2.100, 3.100, 4.100]):
        for cx in (-0.750, 0.750):
            # Heavy mounting collar plate bolted to column
            std.rbox(f"arm_mount_plate_{cx}_{ai}", (0.220, 0.040, 0.240), (cx, -0.280, az), mat=M["safety_orange"], parent=root, bev=0.002)
            # Cantilever arm beam (thickness 70 mm, length 840 mm, center at Y = -0.720 m)
            std.rbox(f"canti_arm_{cx}_{ai}", (0.070, 0.840, 0.110), (cx, -0.720, az), mat=M["safety_orange"], parent=root, bev=0.003)
            # Removable vertical steel end stop pin (Ø24 x 160 mm at tip, Y = -1.120 m)
            cyl_axis(f"arm_end_pin_{cx}_{ai}", 0.014, 0.160, (cx, -1.120, az + 0.070), M["hardware_bolt"], root, axis="Z", verts=16)

        # Stored Cargo on Cantilever Arms: Bundles of Structural Steel Pipes & Round Bars
        if ai in (0, 2):
            # Hexagonal bundle of steel pipes spanning across both arms (length 2400 mm along X)
            for py in (-0.550, -0.750, -0.950):
                for pz_off in (0.050, 0.110):
                    cyl_axis(f"pipe_cargo_{ai}_{py}_{pz_off}", 0.035, 2.400, (0, py, az + pz_off), M["steel_pipes"], root, axis="X", verts=20)
        else:
            # Bundle of industrial dimensional timber lumber / framing beams
            std.rbox(f"lumber_bundle_{ai}", (2.350, 0.600, 0.220), (0, -0.720, az + 0.115), mat=M["pallet_pine"], parent=root, bev=0.005)

    # 3. Structural X-Bracing and Horizontal Tie Struts between the two columns
    # Horizontal tie beams at Z = 1.100, 2.600, 4.400 m
    for hz in (1.100, 2.600, 4.400):
        std.rbox(f"canti_tie_beam_{hz}", (1.450, 0.050, 0.080), (0, -0.040, hz), mat=M["structural_steel"], parent=root, bev=0.002)

    # Diagonal tension cross-bracing rods with center turnbuckle
    # Lower X-brace (Z = 1.100 to 2.600 m)
    cyl_axis("canti_diag_1", 0.012, 2.100, (0, -0.030, 1.850), M["galv_steel"], root, rot=(0, math.radians(45), 0), verts=14)
    cyl_axis("canti_diag_2", 0.012, 2.100, (0, -0.030, 1.850), M["galv_steel"], root, rot=(0, math.radians(-45), 0), verts=14)
    cyl_axis("canti_turnbuckle_1", 0.024, 0.120, (0, -0.030, 1.850), M["galv_steel"], root, axis="X", verts=16, bev=0.002)

    # Upper X-brace (Z = 2.600 to 4.400 m)
    cyl_axis("canti_diag_3", 0.012, 2.300, (0, -0.030, 3.500), M["galv_steel"], root, rot=(0, math.radians(48), 0), verts=14)
    cyl_axis("canti_diag_4", 0.012, 2.300, (0, -0.030, 3.500), M["galv_steel"], root, rot=(0, math.radians(-48), 0), verts=14)
    cyl_axis("canti_turnbuckle_2", 0.024, 0.120, (0, -0.030, 3.500), M["galv_steel"], root, axis="X", verts=16, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building pallet_rack (3 variants)...")
    r_standard = build_standard_heavy_duty(0.0, M)
    r_drivein = build_drive_in_rack(3.5, M)
    r_canti = build_cantilever_rack(7.0, M)
    roots = [r_standard, r_drivein, r_canti]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total pallet_rack tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("pallet_rack", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED pallet_rack: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
