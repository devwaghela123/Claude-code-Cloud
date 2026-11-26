"""AVITOR Standard Kit: conveyor (Tier 4 / Film 04: Factory Pack, asset #61).
Industrial modular belt conveyors, gravity roller beds, and modular plastic link chain conveyors.

Variants:
  - motorized_belt_conveyor: 4.0 m modular slider-bed belt conveyor with galvanized formed steel side channels, black
                             textured PVC grip belt, shaft-mounted SEW Eurodrive gearmotor with torque arm, full-length
                             emergency pull-cord switch, and telescoping H-frame support legs with leveling pads.
  - gravity_roller_bed: 3.0 m unpowered gravity roller conveyor with precision zinc-plated steel rollers (Ø50 mm at 75 mm
                        centers) with spring-retained hex shafts, sloped 3-degree gradient tubular stands, and end stop.
  - modular_plastic_chain: 3.5 m modular plastic link chain conveyor (Intralox / FlexLink style) with blue acetal
                           interlocking flush-grid belt, open sanitary 304 stainless frame, adjustable UHMWPE side guide
                           rails with quick-clamp handles, and washdown stainless steel inverter motor.

Real dimensions:
  - motorized_belt_conveyor: ~4000 x 850 x 950 mm (top of belt height 850 mm, usable belt width 600 mm).
  - gravity_roller_bed: ~3000 x 780 x 980 mm (sloped from 920 mm to 760 mm).
  - modular_plastic_chain: ~3500 x 820 x 1020 mm.
  - CEMA (Conveyor Equipment Manufacturers Association) / DIN 22101 / Dorner / Hytrol / Intralox standards.

Origin: (0, 0, 0) at floor level. Conveyor axis along X, front faces -Y.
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
    # Belts & Rollers
    m_belt_pvc = std._principled("conveyor_belt_pvc_black", S("#1A1C1E"), rough=0.55, noise=0.05)
    m_belt_acetal = std._principled("modular_belt_acetal_blue", S("#1565C0"), rough=0.35, noise=0.02)
    m_roller_zinc = std._principled("steel_roller_zinc_plated", S("#BFC4C8"), rough=0.22, metal=0.95)

    # Structural Frames
    m_frame_galv = std._principled("steel_galv_channel", S("#A8ADB2"), rough=0.38, metal=0.9, noise=0.04)
    m_ss_sanitary = std._principled("stainless_sanitary_open_frame", S("#D4D8DC"), rough=0.20, metal=1.0, noise=0.02)
    m_frame_green = std._principled("conveyor_frame_green", S("#2E6A42"), rough=0.38, noise=0.03)

    # Motors & Electrics
    m_motor_blue = std._principled("conveyor_gearmotor_blue", S("#194F86"), rough=0.32, noise=0.03)
    m_motor_ss = std._principled("motor_washdown_stainless", S("#DCE0E4"), rough=0.18, metal=1.0)
    m_pull_cord = std._principled("estop_pullcord_red", S("#D01818"), rough=0.30)
    m_uhmwpe = std._principled("uhmwpe_guide_rail_white", S("#ECEFF1"), rough=0.30)
    m_clamp_black = std._principled("plastic_clamp_knob_black", S("#1A1A1A"), rough=0.40)

    # Parcels / Cargo
    m_carton_kraft = std._principled("conveyor_carton_kraft", S("#A88358"), rough=0.65, noise=0.05)
    m_tote_blue = std._principled("plastic_tote_container_blue", S("#0D47A1"), rough=0.30)

    return dict(
        belt_pvc=m_belt_pvc,
        belt_acetal=m_belt_acetal,
        roller_zinc=m_roller_zinc,
        frame_galv=m_frame_galv,
        ss_sanitary=m_ss_sanitary,
        frame_green=m_frame_green,
        motor_blue=m_motor_blue,
        motor_ss=m_motor_ss,
        pull_cord=m_pull_cord,
        uhmwpe=m_uhmwpe,
        clamp_black=m_clamp_black,
        carton_kraft=m_carton_kraft,
        tote_blue=m_tote_blue,
    )

# ---------------------------------------------------------------- Variant 1: Motorized Slider-Bed Belt Conveyor (4.0 m)
def build_motorized_belt_conveyor(x_off, M):
    root = std.root("conveyor__motorized_belt_conveyor", loc=(x_off, 0, 0))

    # 1. Heavy Formed Steel Side Channel Frames (Length 4000 mm, Depth 160 mm, Width 750 mm, Z = 0.730 to 0.890 m)
    # Front and rear side channels (4000 x 40 x 160 mm)
    for cy, cdir in ((-0.355, "front"), (0.355, "back")):
        std.rbox(f"side_channel_{cdir}", (4.000, 0.040, 0.160), (0, cy, 0.810), mat=M["frame_galv"], parent=root, bev=0.003)

    # Slider bed steel pan plate supporting top belt run (3960 x 670 x 6 mm at Z = 0.840 m)
    std.rbox("slider_bed_plate", (3.960, 0.670, 0.006), (0, 0, 0.840), mat=M["frame_galv"], parent=root, bev=0.001)

    # 2. Continuous Black Textured PVC Conveyor Belt (Width 600 mm)
    # Top carrying run (length 3920 mm, width 600 mm, thickness 4 mm at Z = 0.845 m)
    std.rbox("conveyor_belt_top_run", (3.920, 0.600, 0.004), (0, 0, 0.845), mat=M["belt_pvc"], parent=root, bev=0.001)
    # Bottom return run (Z = 0.750 m)
    std.rbox("conveyor_belt_return_run", (3.920, 0.600, 0.004), (0, 0, 0.750), mat=M["belt_pvc"], parent=root, bev=0.001)

    # Head drive pulley at X = +1.960 m (Ø120 x 640 mm)
    cyl_axis("head_drive_pulley", 0.060, 0.640, (1.960, 0, 0.797), M["frame_galv"], root, axis="Y", verts=28, bev=0.003)
    # Tail return pulley at X = -1.960 m with take-up screw tensioners
    cyl_axis("tail_idler_pulley", 0.060, 0.640, (-1.960, 0, 0.797), M["frame_galv"], root, axis="Y", verts=28, bev=0.003)
    for ty in (-0.355, 0.355):
        std.rbox(f"tensioner_bearing_block_{ty}", (0.120, 0.050, 0.080), (-1.960, ty, 0.797), mat=M["frame_galv"], parent=root, bev=0.002)
        cyl_axis(f"tensioner_adjust_screw_{ty}", 0.010, 0.160, (-2.040, ty, 0.797), M["frame_galv"], root, axis="X", verts=12)

    # Return snubber rollers along the underside (at X = -0.800 and +0.800 m, Z = 0.720 m)
    for rx in (-0.800, 0.800):
        cyl_axis(f"return_snubber_roller_{rx}", 0.025, 0.640, (rx, 0, 0.720), M["frame_galv"], root, axis="Y", verts=16)

    # 3. Shaft-Mounted SEW Eurodrive Helical Gearmotor at head end (X = +1.960 m, rear side Y = 0.480 m)
    # Right-angle cast gearbox housing in machine blue enamel (240 x 200 x 220 mm)
    std.rbox("gearmotor_housing", (0.240, 0.200, 0.220), (1.960, 0.480, 0.797), mat=M["motor_blue"], parent=root, bev=0.008, seg=2)
    # Electric motor cylinder (Ø160 x 260 mm extending into +Y)
    cyl_axis("gearmotor_motor_body", 0.080, 0.260, (1.960, 0.680, 0.797), M["motor_blue"], root, axis="Y", verts=24, bev=0.004)
    # Terminal electrical connection box
    std.rbox("gearmotor_terminal_box", (0.090, 0.080, 0.070), (1.960, 0.680, 0.900), mat=M["motor_blue"], parent=root, bev=0.002)
    # Heavy torque arm reaction bracket anchored to side channel
    std.rbox("gearmotor_torque_arm", (0.040, 0.180, 0.012), (1.960, 0.400, 0.660), mat=M["frame_galv"], parent=root, bev=0.002)

    # 4. Emergency Pull-Cord E-Stop System (along full front side channel at Y = -0.380 m, Z = 0.870 m)
    cyl_axis("estop_pullcord_cable", 0.003, 3.960, (0, -0.380, 0.870), M["pull_cord"], root, axis="X", verts=8)
    # Tension spring and switch box at ends
    for ex in (-1.950, 1.950):
        std.rbox(f"pullcord_switch_box_{ex}", (0.080, 0.060, 0.100), (ex, -0.380, 0.870), mat=M["pull_cord"], parent=root, bev=0.003)
        cyl_axis(f"pullcord_eyebolt_{ex}", 0.008, 0.030, (ex, -0.360, 0.870), M["frame_galv"], root, axis="Y", verts=12)

    # 5. Telescoping H-Frame Support Legs (3 sets at X = -1.600, 0.0, +1.600 m)
    for lx in (-1.600, 0.0, 1.600):
        # Left and right leg tubes (50x50 mm square tube, Z = 0.040 to 0.730 m)
        for ly, ldir in ((-0.335, "F"), (0.335, "B")):
            std.rbox(f"leg_tube_{lx}_{ldir}", (0.050, 0.050, 0.690), (lx, ly, 0.385), mat=M["frame_galv"], parent=root, bev=0.002)
            # Threaded leveling machine footpad (Ø90 x 30 mm at Z = 0.015 m)
            cyl_axis(f"leg_footpad_{lx}_{ldir}", 0.045, 0.030, (lx, ly, 0.015), M["frame_galv"], root, axis="Z", verts=20, bev=0.003)
        # Horizontal cross-brace tie tube (at Z = 0.300 m)
        std.rbox(f"leg_cross_tie_{lx}", (0.040, 0.620, 0.040), (lx, 0, 0.300), mat=M["frame_galv"], parent=root, bev=0.002)

    # 6. Conveyed Cargo: Stamped Kraft Shipping Cartons riding on belt
    for cx, cy, c_ang, cw, cd, ch in (
        (-0.900, -0.050, 4, 0.400, 0.300, 0.280),
        (0.200, 0.040, -2, 0.480, 0.350, 0.320),
        (1.200, -0.020, 1, 0.350, 0.280, 0.250),
    ):
        std.rbox(f"cargo_carton_{cx}", (cw, cd, ch), (cx, cy, 0.847 + ch/2.0), mat=M["carton_kraft"], parent=root,
                 rot=(0, 0, math.radians(c_ang)), bev=0.006)

    return root

# ---------------------------------------------------------------- Variant 2: Unpowered Gravity Roller Bed (3.0 m)
def build_gravity_roller_bed(x_off, M):
    root = std.root("conveyor__gravity_roller_bed", loc=(x_off, 0, 0))

    # 3.0 m Length (X = -1.500 to +1.500 m), Width 680 mm
    # Sloped at 3 degrees: Infeed at X = -1.500 m is Z = 0.920 m; Discharge at X = +1.500 m is Z = 0.760 m
    # Slope angle = math.atan2(0.760 - 0.920, 3.000) = -3.05 degrees around Y
    slope_ang = math.atan2(0.760 - 0.920, 3.000)

    # 1. Structural Channel Side Frames (Length 3000 x 35 x 110 mm in industrial green)
    for fy, fdir in ((-0.320, "front"), (0.320, "back")):
        std.rbox(f"roller_side_frame_{fdir}", (3.000, 0.035, 0.110), (0, fy, 0.840), mat=M["frame_green"], parent=root,
                 rot=(0, -slope_ang, 0), bev=0.003)

    # 2. Precision Zinc-Plated Steel Rollers (Ø50 mm at 75 mm pitch along length, ~38 rollers)
    # Roller width = 580 mm (Y = -0.290 to +0.290 m)
    for ri in range(-18, 19):
        rx = ri * 0.075
        rz = 0.840 - rx * math.tan(slope_ang)
        # Zinc roller tube (Ø50 x 580 mm)
        cyl_axis(f"gravity_roller_{ri}", 0.025, 0.580, (rx, 0, rz), M["roller_zinc"], root, axis="Y", verts=20, bev=0.002)
        # Spring-retained hex shaft ends poking through frame holes
        for sy in (-0.315, 0.315):
            cyl_axis(f"hex_shaft_{ri}_{sy}", 0.006, 0.020, (rx, sy, rz), M["frame_galv"], root, axis="Y", verts=12)

    # 3. Discharge End Package Stop Plate (at X = +1.490 m, Z = 0.760 to 0.880 m)
    std.rbox("discharge_end_stop", (0.015, 0.620, 0.120), (1.490, 0, 0.820), mat=M["frame_green"], parent=root,
             rot=(0, -slope_ang, 0), bev=0.002)

    # 4. Support Stands (Tripod tubular stands at X = -1.200 m and +1.200 m)
    for sx, sz_target in ((-1.200, 0.900), (1.200, 0.780)):
        # Central vertical telescopic post (Ø45 mm)
        cyl_axis(f"stand_post_{sx}", 0.022, sz_target - 0.080, (sx, 0, (sz_target - 0.080)/2.0), M["frame_green"], root, axis="Z", verts=20)
        # Top cross mounting bracket bar
        std.rbox(f"stand_top_bar_{sx}", (0.050, 0.640, 0.040), (sx, 0, sz_target - 0.060), mat=M["frame_green"], parent=root, bev=0.002)
        # 3 Tripod spreader legs resting on floor pads
        for ai in range(3):
            ang = ai * (2.0 * math.pi / 3.0)
            lx = sx + 0.350 * math.cos(ang)
            ly = 0.350 * math.sin(ang)
            cyl_axis(f"stand_foot_{sx}_{ai}", 0.035, 0.018, (lx, ly, 0.009), M["frame_galv"], root, axis="Z", verts=16)
            # Strut from center to foot
            cyl_axis(f"stand_strut_{sx}_{ai}", 0.014, 0.420, ((sx + lx)/2.0, ly/2.0, 0.120), M["frame_green"], root,
                     rot=(math.pi/2, 0, -ang + math.pi/2), verts=12)

    # 5. Conveyed Cargo: Blue Industrial Plastic Euro Tote Container rolling down
    std.rbox("tote_container_1", (0.500, 0.380, 0.280), (0.400, 0, 0.820 + 0.140), mat=M["tote_blue"], parent=root,
             rot=(0, -slope_ang, 0), bev=0.008, seg=2)

    return root

# ---------------------------------------------------------------- Variant 3: Modular Plastic Link Chain Conveyor (3.5 m)
def build_modular_plastic_chain(x_off, M):
    root = std.root("conveyor__modular_plastic_chain", loc=(x_off, 0, 0))

    # 3.5 m Length (X = -1.750 to +1.750 m), Usable Belt Width 600 mm, Top of belt Z = 0.850 m
    # 1. Open Sanitary 304 Stainless Steel Side Frame Structure (Ra < 0.8 um)
    # Laser-cut open stainless side frames with washdown drain slots
    for fy, fdir in ((-0.340, "front"), (0.340, "back")):
        std.rbox(f"chain_side_frame_{fdir}", (3.500, 0.012, 0.140), (0, fy, 0.810), mat=M["ss_sanitary"], parent=root, bev=0.002)

    # Stainless cross-tubes (Ø38 mm tubular ties connecting side frames at 5 locations)
    for cx in (-1.500, -0.750, 0.0, 0.750, 1.500):
        cyl_axis(f"sanitary_cross_tube_{cx}", 0.019, 0.660, (cx, 0, 0.780), M["ss_sanitary"], root, axis="Y", verts=20)

    # 2. Interlocking Blue Acetal Modular Plastic Flush-Grid Chain Belt (Width 600 mm)
    # Carrying surface (length 3440 mm, width 600 mm, thickness 12 mm at Z = 0.850 m)
    std.rbox("modular_chain_belt_top", (3.440, 0.600, 0.012), (0, 0, 0.850), mat=M["belt_acetal"], parent=root, bev=0.002)
    # Underside catenary return loops
    std.rbox("modular_chain_return", (3.440, 0.600, 0.012), (0, 0, 0.710), mat=M["belt_acetal"], parent=root, bev=0.002)

    # Head and tail drive sprockets (multi-tooth acetal sprocket wheels on square stainless shaft)
    for sx, sname in ((1.720, "drive"), (-1.720, "idler")):
        cyl_axis(f"sprocket_shaft_{sname}", 0.020, 0.660, (sx, 0, 0.780), M["ss_sanitary"], root, axis="Y", verts=16)
        for py in (-0.220, -0.110, 0.0, 0.110, 0.220):
            cyl_axis(f"sprocket_disc_{sname}_{py}", 0.065, 0.025, (sx, py, 0.780), M["belt_acetal"], root, axis="Y", verts=24, bev=0.002)

    # 3. Direct-Drive Washdown Stainless Inverter Motor (IP69K at X = +1.720 m, Y = 0.440 m, Z = 0.780 m)
    cyl_axis("washdown_motor_body", 0.075, 0.240, (1.720, 0.460, 0.780), M["motor_ss"], root, axis="Y", verts=24, bev=0.003)
    std.rbox("washdown_terminal_box", (0.080, 0.080, 0.070), (1.720, 0.460, 0.880), mat=M["motor_ss"], parent=root, bev=0.002)

    # 4. Adjustable UHMWPE Side Guide Rails with Quick-Clamp Handles (Z = 0.920 m)
    # Continuous white low-friction UHMWPE guide rail bars along both sides (length 3500 x 20 x 40 mm)
    for gy, gdir in ((-0.310, "F"), (0.310, "B")):
        std.rbox(f"uhmwpe_guide_bar_{gdir}", (3.500, 0.020, 0.040), (0, gy, 0.920), mat=M["uhmwpe"], parent=root, bev=0.002)

    # 6 Guide rail standoff brackets with black quick-clamp hand knobs
    for bx in (-1.400, 0.0, 1.400):
        for by, bdir in ((-0.330, "F"), (0.330, "B")):
            # Stainless standoff rod
            cyl_axis(f"guide_rod_{bx}_{bdir}", 0.008, 0.160, (bx, by, 0.880), M["ss_sanitary"], root, axis="Z", verts=14)
            # Black plastic quick-adjust clamp knob
            cyl_axis(f"guide_knob_{bx}_{bdir}", 0.016, 0.025, (bx, by + (0.020 if by > 0 else -0.020), 0.920), M["clamp_black"], root, axis="Y", verts=16, bev=0.002)

    # 5. Stainless Sanitary Tubular H-Legs (at X = -1.300 and +1.300 m)
    for lx in (-1.300, 1.300):
        for ly, ldir in ((-0.310, "F"), (0.310, "B")):
            cyl_axis(f"ss_leg_tube_{lx}_{ldir}", 0.022, 0.740, (lx, ly, 0.400), M["ss_sanitary"], root, axis="Z", verts=20)
            # Hygienic sealed round leveling foot
            cyl_axis(f"ss_foot_{lx}_{ldir}", 0.045, 0.030, (lx, ly, 0.015), M["ss_sanitary"], root, axis="Z", verts=24, bev=0.003)
        # Sanitary horizontal cross tube
        cyl_axis(f"ss_cross_tube_{lx}", 0.019, 0.620, (lx, 0, 0.320), M["ss_sanitary"], root, axis="Y", verts=20)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building conveyor (3 variants)...")
    r_belt = build_motorized_belt_conveyor(0.0, M)
    r_roller = build_gravity_roller_bed(4.8, M)
    r_chain = build_modular_plastic_chain(9.6, M)
    roots = [r_belt, r_roller, r_chain]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total conveyor tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("conveyor", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED conveyor: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
