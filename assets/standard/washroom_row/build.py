"""AVITOR Standard Kit: washroom_row (Office & Facility Pack, asset #85).
Commercial restroom cubicle partitions, monolithic communal wash trough, and urinal battery.

Variants:
  - commercial_3cubicle_phenolic: 3-cubicle commercial restroom partition row in 13 mm solid phenolic compact laminate in slate grey
                                 with stainless steel pedestal feet, privacy rebate channels, aluminium headrail, gravity-rise hinges,
                                 occupancy indicator deadbolts, and coat hooks.
  - sensor_faucet_corian_trough: 3-station communal monolithic Corian wash trough basin with continuous concealed slot drain,
                                3 matte black infrared sensor faucets, 3 auto soap dispensers, and matching continuous backlit LED mirror.
  - wall_hung_urinal_bank: 3-station commercial vitreous china wall-hung urinal battery with concealed P-traps, infrared auto-flush
                           sensor plates in brushed stainless steel, and two 13 mm phenolic modesty divider screens.

Real dimensions:
  - commercial_3cubicle_phenolic: ~3000 x 1500 x 2050 mm.
  - sensor_faucet_corian_trough: ~2400 x 550 x 1950 mm (basin height 850 mm, mirror top 1950 mm).
  - wall_hung_urinal_bank: ~2200 x 400 x 1400 mm.
  - Bobrick / Bradley / Franke / Kohler Commercial Sanitary standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (wall is at +Y).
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
    # Laminates & Partitions
    m_phenolic_slate = std._principled("phenolic_compact_slate", S("#42474D"), rough=0.35, noise=0.02)
    m_phenolic_edge = std._principled("phenolic_core_black", S("#1A1B1C"), rough=0.55)

    # Ceramics & Solid Surfaces
    m_china_white = std._principled("vitreous_china_white", S("#F2F4F7"), rough=0.08, coat=1.0)
    m_corian_white = std._principled("corian_glacier_white", S("#ECEFF2"), rough=0.20, coat=0.6)

    # Metals & Hardware
    m_stainless = std._principled("stainless_sanitary_304", S("#D0D4D8"), rough=0.18, metal=1.0, noise=0.02)
    m_alu_headrail = std._principled("aluminium_anodized_headrail", S("#B5B9BD"), rough=0.25, metal=0.85)
    m_black_matte = std._principled("faucet_matte_black", S("#18191B"), rough=0.40)
    m_chrome = std.M("chrome")

    # Mirror & Illuminations
    m_mirror_glass = std._principled("mirror_reflection_glass", S("#F0F2F5"), rough=0.02, metal=1.0)
    m_led_backlit = std._principled("led_backlit_washroom", S("#FFF5E0"), rough=0.2, emis=S("#FFEAA7"), emis_s=3.5)

    # Indicator Latches
    m_indicator_red = std._principled("indicator_occupied_red", S("#D32F2F"), rough=0.25)
    m_indicator_green = std._principled("indicator_vacant_green", S("#2E7D32"), rough=0.25)
    m_sensor_ir = std._principled("ir_sensor_window", S("#0A0B0D"), rough=0.05, trans=0.5)

    return dict(
        phenolic_slate=m_phenolic_slate,
        phenolic_edge=m_phenolic_edge,
        china_white=m_china_white,
        corian_white=m_corian_white,
        stainless=m_stainless,
        alu_headrail=m_alu_headrail,
        black_matte=m_black_matte,
        chrome=m_chrome,
        mirror_glass=m_mirror_glass,
        led_backlit=m_led_backlit,
        indicator_red=m_indicator_red,
        indicator_green=m_indicator_green,
        sensor_ir=m_sensor_ir,
    )

# ---------------------------------------------------------------- Variant 1: commercial_3cubicle_phenolic
def build_commercial_3cubicle_phenolic(x_offset, M):
    root = std.root("washroom_row__commercial_3cubicle_phenolic", loc=(x_offset, 0, 0))

    # Real dimensions: 3 Cubicles spanning 3.00 m wide (each 1000 mm wide), 1.50 m deep, 2.05 m height.
    # Floor clearance: 150 mm on adjustable stainless steel pedestal feet.

    # 1. Continuous Anodized Aluminium Box Headrail Channel across top (Z = 2.00 to 2.05 m)
    std.rbox("headrail_main", (3.000, 0.050, 0.050), (0, -0.730, 2.025), mat=M["alu_headrail"], parent=root, bev=0.003)

    # 2. Four Vertical Pilaster Front Stanchions (at X = -1.50, -0.50, 0.50, 1.50)
    for pi, px in enumerate((-1.42, -0.42, 0.42, 1.42)):
        pw = 0.160
        # Pilaster panel (13 mm solid phenolic, Z = 0.15 to 2.00 m)
        std.rbox(f"pilaster_{pi}", (pw, 0.013, 1.850), (px, -0.730, 1.075), mat=M["phenolic_slate"], parent=root, bev=0.002)
        # Stainless steel adjustable round pedestal foot (raising 150 mm off floor)
        cyl_axis(f"pilaster_foot_stem_{pi}", 0.018, 0.150, (px, -0.730, 0.075), M["stainless"], root, verts=16, bev=0.002)
        cyl_axis(f"pilaster_foot_disc_{pi}", 0.045, 0.015, (px, -0.730, 0.008), M["stainless"], root, verts=18, bev=0.002)

    # 3. Intermediate Dividing Partition Walls (4 partitions at X = -1.50, -0.50, 0.50, 1.50 spanning Y = -0.73 to +0.75)
    for di, dx in enumerate((-1.50, -0.50, 0.50, 1.50)):
        # Partition panel (13 mm solid phenolic, 1.48 m deep x 1.80 m tall at Z = 0.15 to 1.95 m)
        std.rbox(f"divider_partition_{di}", (0.013, 1.480, 1.800), (dx, 0.010, 1.050), mat=M["phenolic_slate"], parent=root, bev=0.002)
        # Stainless steel floor pedestal foot for divider
        cyl_axis(f"divider_foot_stem_{di}", 0.016, 0.150, (dx, 0.0, 0.075), M["stainless"], root, verts=16, bev=0.002)
        cyl_axis(f"divider_foot_disc_{di}", 0.040, 0.015, (dx, 0.0, 0.008), M["stainless"], root, verts=18, bev=0.002)
        # Wall mounting U-channels against back wall (Y = +0.75 m)
        std.rbox(f"wall_channel_{di}", (0.025, 0.030, 1.800), (dx, 0.740, 1.050), mat=M["stainless"], parent=root)

    # 4. Three Inward-Swinging Cubicle Doors (centers at X = -0.92, 0.08, 1.08)
    for ci, cx in enumerate((-0.92, 0.08, 1.08)):
        prefix = f"cubicle_{ci}"
        # Cubicle door panel (760 x 13 x 1800 mm at Z = 0.15 to 1.95 m)
        std.rbox(f"{prefix}_door", (0.760, 0.013, 1.800), (cx, -0.730, 1.050), mat=M["phenolic_slate"], parent=root, bev=0.002)

        # Gravity-Rise Self-Closing Hinges (two stainless hinges on right side)
        for hz in (0.350, 1.750):
            cyl_axis(f"{prefix}_hinge_{hz}", 0.014, 0.070, (cx + 0.380, -0.740, hz), M["stainless"], root, axis="Z", verts=14, bev=0.002)

        # Occupancy Indicator Deadbolt Lock (Z = 0.95 m on left side)
        cyl_axis(f"{prefix}_indicator_dial", 0.028, 0.010, (cx - 0.320, -0.740, 0.950), M["stainless"], root, axis="Y", verts=18)
        # Red / Green occupancy indicator circle
        cyl_axis(f"{prefix}_indicator_col", 0.015, 0.004, (cx - 0.320, -0.745, 0.950), M["indicator_red"] if ci == 1 else M["indicator_green"], root, axis="Y", verts=16)
        # Stainless slide bolt lever on interior
        std.rbox(f"{prefix}_slide_bolt", (0.100, 0.020, 0.030), (cx - 0.300, -0.718, 0.950), mat=M["stainless"], parent=root, bev=0.002)

        # Heavy Stainless Coat Hook with Rubber Bumper Tip (interior door face at Z = 1.55 m)
        cyl_axis(f"{prefix}_coat_hook_shank", 0.008, 0.050, (cx, -0.710, 1.550), M["stainless"], root, axis="Y", verts=12)
        cyl_axis(f"{prefix}_hook_bumper", 0.014, 0.015, (cx, -0.685, 1.550), M["black_matte"], root, axis="Y", verts=14)

    return root

# ---------------------------------------------------------------- Variant 2: sensor_faucet_corian_trough
def build_sensor_faucet_corian_trough(x_offset, M):
    root = std.root("washroom_row__sensor_faucet_corian_trough", loc=(x_offset, 0, 0))

    # Real dimensions: 2.40 m wide, 0.55 m deep, 850 mm basin height (+ mirror = 1.95 m total).
    # Monolithic Glacier White Corian sloped wash trough basin with continuous slot drain,
    # 3 matte black sensor faucets, 3 auto soap dispensers, and matching continuous backlit LED mirror.

    # 1. Heavy Black Steel Cantilever Support Console Frame (under basin, Z = 0.35 to 0.78 m)
    std.rbox("support_console_back", (2.360, 0.040, 0.400), (0, 0.230, 0.580), mat=M["black_matte"], parent=root, bev=0.003)
    for bx in (-0.95, -0.32, 0.32, 0.95):
        std.rbox(f"console_bracket_{bx}", (0.040, 0.440, 0.350), (bx, 0.020, 0.580), mat=M["black_matte"], parent=root, bev=0.002)

    # 2. Monolithic Glacier White Corian Wash Trough Basin (2.40 x 0.55 x 0.12 m at Z = 0.85 m)
    # Trough perimeter rim & front apron (120 mm mitered drop edge)
    std.rbox("corian_front_apron", (2.400, 0.030, 0.120), (0, -0.260, 0.790), mat=M["corian_white"], parent=root, bev=0.003)
    std.rbox("corian_side_left", (0.030, 0.550, 0.120), (-1.185, 0, 0.790), mat=M["corian_white"], parent=root, bev=0.003)
    std.rbox("corian_side_right", (0.030, 0.550, 0.120), (1.185, 0, 0.790), mat=M["corian_white"], parent=root, bev=0.003)
    # Sloped internal trough drainage deck (sloping toward rear concealed slot drain)
    std.rbox("corian_sloped_deck", (2.340, 0.460, 0.025), (0, -0.020, 0.780), mat=M["corian_white"], parent=root, bev=0.002, rot=(math.radians(3), 0, 0))
    # Continuous concealed rear slot drain gutter
    std.rbox("slot_drain_channel", (2.340, 0.025, 0.040), (0, 0.210, 0.750), mat=M["stainless"], parent=root)

    # 3. Three Matte Black Optical Sensor Gooseneck Faucets (loc X = -0.75, 0.0, +0.75)
    for fi, fx in enumerate((-0.75, 0.0, 0.75)):
        # Faucet cylindrical base shank
        cyl_axis(f"sensor_faucet_base_{fi}", 0.022, 0.060, (fx, 0.220, 0.880), M["black_matte"], root, axis="Z", verts=16, bev=0.002)
        # Gooseneck riser
        cyl_axis(f"sensor_faucet_vert_{fi}", 0.012, 0.220, (fx, 0.220, 1.010), M["black_matte"], root, axis="Z", verts=16)
        # Forward arch
        cyl_axis(f"sensor_faucet_arch_{fi}", 0.012, 0.200, (fx, 0.130, 1.110), M["black_matte"], root, axis="Y", verts=16)
        cyl_axis(f"sensor_faucet_spout_{fi}", 0.014, 0.040, (fx, 0.030, 1.070), M["black_matte"], root, axis="Z", verts=14)
        # Infrared proximity sensor lens
        cyl_axis(f"sensor_eye_{fi}", 0.006, 0.004, (fx, 0.030, 1.050), M["sensor_ir"], root, axis="Z", verts=10)

    # 4. Three Automatic Hands-Free Deck-Mounted Soap Dispensers (loc X = -0.50, 0.25, 1.00)
    for si, sx in enumerate((-0.50, 0.25, 1.00)):
        cyl_axis(f"soap_shank_{si}", 0.018, 0.050, (sx, 0.220, 0.875), M["black_matte"], root, axis="Z", verts=16, bev=0.002)
        cyl_axis(f"soap_spout_arm_{si}", 0.008, 0.120, (sx, 0.160, 0.920), M["black_matte"], root, axis="Y", verts=12)
        cyl_axis(f"soap_nozzle_{si}", 0.008, 0.020, (sx, 0.100, 0.910), M["black_matte"], root, axis="Z", verts=10)

    # 5. Matching Continuous Backlit LED Mirror (2.40 x 0.90 m at Z = 1.25 to 2.15 m)
    # Frameless float mirror glass
    std.rbox("backlit_mirror_pane", (2.400, 0.012, 0.900), (0, 0.260, 1.700), mat=M["mirror_glass"], parent=root, bev=0.002)
    # Concealed perimeter warm LED ambient glow frame behind mirror
    std.rbox("mirror_led_halo", (2.420, 0.015, 0.920), (0, 0.272, 1.700), mat=M["led_backlit"], parent=root)

    return root

# ---------------------------------------------------------------- Variant 3: wall_hung_urinal_bank
def build_wall_hung_urinal_bank(x_offset, M):
    root = std.root("washroom_row__wall_hung_urinal_bank", loc=(x_offset, 0, 0))

    # Real dimensions: 3-Station Urinal Battery spanning 2.20 m wide, 400 mm deep, 1.40 m height.
    # Vitreous china wall-hung bowls, infrared auto-flush sensor plates, and phenolic modesty screens.

    # 1. Three Commercial Vitreous China Wall-Hung Urinal Bowls (loc X = -0.70, 0.0, +0.70)
    for ui, ux in enumerate((-0.70, 0.0, 0.70)):
        prefix = f"urinal_{ui}"
        # Sculpted vitreous china urinal body (400 mm W x 360 mm D x 650 mm H at Z = 0.45 to 1.10 m)
        std.rbox(f"{prefix}_bowl_outer", (0.380, 0.360, 0.650), (ux, -0.150, 0.775), mat=M["china_white"], parent=root, bev=0.020)
        # Deep contoured inner bowl cavity
        std.rbox(f"{prefix}_bowl_inner", (0.320, 0.300, 0.580), (ux, -0.150, 0.790), mat=M["china_white"], parent=root, bev=0.015)
        # Stainless beehive drain strainer at bottom
        cyl_axis(f"{prefix}_beehive_strainer", 0.038, 0.015, (ux, -0.180, 0.520), M["stainless"], root, axis="Z", verts=18, bev=0.002)

        # Upper Flush Spreader Nozzle (Z = 1.08 m)
        cyl_axis(f"{prefix}_flush_spreader", 0.016, 0.020, (ux, -0.040, 1.080), M["chrome"], root, axis="Y", verts=14)

        # Infrared Electronic Auto-Flush Sensor Plate in Brushed Stainless (Z = 1.25 m)
        std.rbox(f"{prefix}_sensor_plate", (0.130, 0.010, 0.160), (ux, 0.025, 1.250), mat=M["stainless"], parent=root, bev=0.002)
        # Dual-beam optical infrared sensor eye
        cyl_axis(f"{prefix}_sensor_window", 0.014, 0.004, (ux, 0.018, 1.250), M["sensor_ir"], root, axis="Y", verts=12)
        # Manual override flush button
        cyl_axis(f"{prefix}_override_btn", 0.012, 0.006, (ux, 0.018, 1.300), M["chrome"], root, axis="Y", verts=12)

        # Lower Stainless Bottle-Trap / Concealed Drain Shroud (Z = 0.20 to 0.45 m)
        cyl_axis(f"{prefix}_trap_shroud", 0.045, 0.220, (ux, -0.040, 0.330), M["stainless"], root, axis="Z", verts=18, bev=0.003)

    # 2. Two 13 mm Solid Phenolic Privacy Modesty Divider Screens (between urinals at X = -0.35, +0.35)
    for di, dx in enumerate((-0.35, 0.35)):
        # Suspended modesty screen panel (400 mm D x 850 mm H at Z = 0.45 to 1.30 m)
        std.rbox(f"modesty_screen_{di}", (0.013, 0.400, 0.850), (dx, -0.160, 0.875), mat=M["phenolic_slate"], parent=root, bev=0.003)
        # Heavy stainless steel wall-mounting bracket clamps
        for bz in (0.550, 1.200):
            std.rbox(f"modesty_bracket_{di}_{bz}", (0.040, 0.050, 0.040), (dx, 0.020, bz), mat=M["stainless"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building washroom_row (3 variants)...")
    r_cubicle = build_commercial_3cubicle_phenolic(0.0, M)
    r_trough  = build_sensor_faucet_corian_trough(3.6, M)
    r_urinal  = build_wall_hung_urinal_bank(6.8, M)
    roots = [r_cubicle, r_trough, r_urinal]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total washroom_row tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("washroom_row", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.40)
    elapsed = time.time() - t0
    print(f"FINISHED washroom_row: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
