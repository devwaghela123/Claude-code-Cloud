"""AVITOR Standard Kit: manicure_table (Tier 4 Salon / Spa / Gym pack, asset #36).
Professional nail technician workstation with integrated downdraft dust extraction.

Variants:
  - professional_vented: Flush stainless dust extraction vent grille, padded black vinyl client wrist rest,
                         3-drawer side storage pedestal with aluminum pulls, tempered glass worktop overlay, chrome loop leg.
  - nordic_wood: Solid light ash wood frame with turned cylindrical legs, Calacatta quartz worktop,
                 brushed brass circular dust vent, 2-tier rear nail polish bottle display riser, brass LED task lamp.
  - double_station: 2-person commercial salon nail bar (2000 x 500 x 780 mm) with dual downdraft ventilation grilles,
                    dual wrist rests, fluted smoked oak pedestals, and central lockable drawer stack.

Real dimensions:
  - Single station: ~1100 x 480 x 780 mm (W x D x H).
  - Double station: ~2000 x 500 x 780 mm (W x D x H).
  - REM UK / Whale Spa / Alfalfa Nail Supply commercial manicure table standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (client sits at -Y facing nail technician at +Y).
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
    m_white_gloss = std._principled("white_gloss_laminate", S("#F2F2EF"), rough=0.15, coat=0.8, noise=0.02)
    m_glass_tempered = std._principled("glass_tempered_top", (0.95, 0.98, 0.98), rough=0.02, trans=0.92, ior=1.52, noise=0.0)
    m_calacatta = std._principled("calacatta_quartz_top", S("#F4F3F0"), rough=0.10, coat=0.8, noise=0.03)
    m_ash_wood = std._principled("light_ash_timber", S("#C2A27A"), rough=0.45, noise=0.08, bump=0.04)
    m_fluted_oak = std._principled("fluted_smoked_oak", S("#5D4632"), rough=0.42, noise=0.08, bump=0.04)
    m_top_black = std._principled("top_matte_black", S("#1E1F21"), rough=0.35, noise=0.04)
    m_vinyl_black = std._principled("wristrest_black_vinyl", S("#161617"), rough=0.45, noise=0.04)
    m_leather_cognac = std._principled("wristrest_cognac", S("#8C4E28"), rough=0.40, noise=0.05)
    m_steel_black = std._principled("steel_black_matte", S("#1B1C1E"), rough=0.45, noise=0.05)
    m_brass = std._principled("brass_champagne", S("#C8A563"), rough=0.22, metal=1.0, noise=0.06)
    m_bronze = std._principled("bronze_accent", S("#A88152"), rough=0.26, metal=1.0, noise=0.06)
    m_led_daylight = std._principled("led_task_daylight", (1.0, 1.0, 1.0), rough=0.2, emis=(1.0, 0.98, 0.95), emis_s=14.0)
    m_polish_red = std._principled("polish_red_lacquer", S("#B2182B"), rough=0.10, coat=1.0)
    m_polish_pink = std._principled("polish_nude_pink", S("#E8B0B0"), rough=0.10, coat=1.0)
    m_polish_gold = std._principled("polish_gold_shimmer", S("#D4AF37"), rough=0.20, metal=0.7)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_plastic_black = std.M("black_plastic")

    return dict(
        white_gloss=m_white_gloss,
        glass_tempered=m_glass_tempered,
        calacatta=m_calacatta,
        ash_wood=m_ash_wood,
        fluted_oak=m_fluted_oak,
        top_black=m_top_black,
        vinyl_black=m_vinyl_black,
        leather_cognac=m_leather_cognac,
        steel_black=m_steel_black,
        brass=m_brass,
        bronze=m_bronze,
        led_daylight=m_led_daylight,
        polish_red=m_polish_red,
        polish_pink=m_polish_pink,
        polish_gold=m_polish_gold,
        chrome=m_chrome,
        stainless=m_stainless,
        plastic_black=m_plastic_black,
    )

# ---------------------------------------------------------------- Variant 1: Professional Vented
def build_professional_vented(x_off, M):
    root = std.root("manicure_table__professional_vented", loc=(x_off, 0, 0))

    # 1. Table Top & Tempered Glass Overlay
    # 1100 mm wide x 480 mm deep x 780 mm high
    z_top = 0.760
    # Core substrate top (1100 x 480 x 28 mm)
    std.rbox("table_core_top", (1.100, 0.480, 0.028), (0, 0, z_top), mat=M["white_gloss"], parent=root, bev=0.003)

    # Tempered glass protector top overlay (1090 x 470 x 6 mm) at Z = 0.778 m
    std.rbox("tempered_glass_top", (1.090, 0.470, 0.006), (0, 0, z_top + 0.017), mat=M["glass_tempered"], parent=root, bev=0.001)

    # 2. Flush Stainless Dust Extraction Vent Grille (Center of worktop)
    # 240 x 180 mm perforated stainless plate flush with worktop
    std.rbox("dust_vent_grille_plate", (0.240, 0.180, 0.003), (0, 0.020, z_top + 0.021), mat=M["stainless"], parent=root, bev=0.001)
    # Perforation matrix lines
    for vy in (-0.050, -0.025, 0.0, 0.025, 0.050):
        std.rbox(f"vent_slot_{vy}", (0.190, 0.008, 0.002), (0, 0.020 + vy, z_top + 0.022), mat=M["steel_black"], parent=root)

    # Underside vacuum suction plenum box & motor shroud
    std.rbox("vacuum_plenum_box", (0.280, 0.220, 0.120), (0, 0.020, z_top - 0.075), mat=M["steel_black"], parent=root, bev=0.002)

    # 3. Padded Client Wrist Rest (Client side at Y = -0.140 m)
    # 360 x 90 x 42 mm contoured cushion in acetone-resistant black vinyl
    std.rbox("wrist_rest_cushion", (0.360, 0.090, 0.040), (0, -0.140, z_top + 0.040), mat=M["vinyl_black"], parent=root, bev=0.010)

    # 4. Right Side 3-Drawer Pedestal (X = 0.360 m)
    # 340 mm wide x 460 mm deep x 720 mm high (Z = 0.020 to 0.740 m)
    px = 0.360
    std.rbox("pedestal_carcase", (0.340, 0.460, 0.720), (px, 0, 0.380), mat=M["white_gloss"], parent=root, bev=0.004)

    # 3 drawer fronts facing -Y with horizontal extruded aluminum handles
    for di, dz in enumerate((0.160, 0.380, 0.600)):
        std.rbox(f"drawer_face_{di}", (0.320, 0.016, 0.200), (px, -0.236, dz), mat=M["white_gloss"], parent=root, bev=0.002)
        # Sleek aluminum bar pull handle (160 x 14 x 10 mm)
        std.rbox(f"drawer_pull_{di}", (0.160, 0.012, 0.012), (px, -0.252, dz + 0.060), mat=M["stainless"], parent=root, bev=0.001)

    # 5. Left Side Chrome Tubular Loop Leg Frame (X = -0.460 m)
    # U-shaped chrome tubular leg frame (Ø32 mm tube)
    lx = -0.460
    cyl_axis("leg_front", 0.016, 0.740, (lx, -0.210, 0.370), M["chrome"], root, axis="Z", verts=20, bev=0.002)
    cyl_axis("leg_back",  0.016, 0.740, (lx,  0.210, 0.370), M["chrome"], root, axis="Z", verts=20, bev=0.002)
    # Floor horizontal stretcher
    cyl_axis("leg_bottom_tube", 0.016, 0.420, (lx, 0, 0.016), M["chrome"], root, axis="Y", verts=20, bev=0.002)
    # Adjustable floor glides
    for ly in (-0.210, 0.210):
        cyl_axis(f"floor_glide_{ly}", 0.018, 0.010, (lx, ly, 0.005), M["steel_black"], root, axis="Z", verts=16)

    # 6. Recessed Pop-up Power Grommet (Left of center at X = -0.180, Y = 0.160)
    cyl_axis("power_grommet_ring", 0.035, 0.004, (-0.180, 0.160, z_top + 0.021), M["stainless"], root, axis="Z", verts=24)
    cyl_axis("power_grommet_socket", 0.025, 0.002, (-0.180, 0.160, z_top + 0.023), M["plastic_black"], root, axis="Z", verts=16)

    return root

# ---------------------------------------------------------------- Variant 2: Nordic Wood
def build_nordic_wood(x_off, M):
    root = std.root("manicure_table__nordic_wood", loc=(x_off, 0, 0))

    # 1. Calacatta Quartz Worktop
    # 1150 mm wide x 480 mm deep x 25 mm thick at Z = 0.760 m
    z_top = 0.760
    std.rbox("calacatta_worktop", (1.150, 0.480, 0.025), (0, 0, z_top), mat=M["calacatta"], parent=root, bev=0.004)

    # 2. Solid Light Ash Timber Framework
    # 4 turned cylindrical legs (Ø42 mm x 745 mm high)
    leg_coords = [
        (-0.520, -0.200), (0.520, -0.200),
        (-0.520,  0.200), (0.520,  0.200),
    ]
    for li, (lx, ly) in enumerate(leg_coords):
        cyl_axis(f"ash_leg_{li}", 0.021, 0.745, (lx, ly, 0.372), M["ash_wood"], root, axis="Z", verts=24, bev=0.002)

    # Ash wood apron rails beneath worktop
    std.rbox("apron_front", (1.000, 0.025, 0.060), (0, -0.200, z_top - 0.042), mat=M["ash_wood"], parent=root, bev=0.002)
    std.rbox("apron_back",  (1.000, 0.025, 0.060), (0,  0.200, z_top - 0.042), mat=M["ash_wood"], parent=root, bev=0.002)
    std.rbox("apron_left",  (0.025, 0.380, 0.060), (-0.520, 0, z_top - 0.042), mat=M["ash_wood"], parent=root, bev=0.002)
    std.rbox("apron_right", (0.025, 0.380, 0.060), ( 0.520, 0, z_top - 0.042), mat=M["ash_wood"], parent=root, bev=0.002)

    # 3. Integrated Brass Circular Dust Vent (Center of worktop)
    cyl_axis("brass_dust_vent_rim", 0.090, 0.003, (0, 0.020, z_top + 0.014), M["brass"], root, axis="Z", verts=32, bev=0.001)
    std.torus("brass_vent_ring_inner", 0.060, 0.003, (0, 0.020, z_top + 0.015), mat=M["steel_black"], parent=root, major=24, minor=8)

    # 4. Cognac Leather Client Wrist Rest
    std.rbox("wrist_rest_cognac", (0.360, 0.090, 0.038), (0, -0.140, z_top + 0.032), mat=M["leather_cognac"], parent=root, bev=0.010)

    # 5. Rear 2-Tier Nail Polish Display Riser (Along rear technician edge, Y = 0.180 to 0.230 m)
    # Tier 1 shelf (Z = 0.810 m)
    std.rbox("polish_tier_1", (0.700, 0.050, 0.018), (0, 0.180, z_top + 0.022), mat=M["ash_wood"], parent=root, bev=0.002)
    # Tier 2 shelf (Z = 0.850 m)
    std.rbox("polish_tier_2", (0.700, 0.050, 0.018), (0, 0.215, z_top + 0.062), mat=M["ash_wood"], parent=root, bev=0.002)

    # Rows of colorful nail polish bottles on display shelves
    mats_polish = [M["polish_red"], M["polish_pink"], M["polish_gold"]]
    for pi, px in enumerate((-0.280, -0.200, -0.120, -0.040, 0.040, 0.120, 0.200, 0.280)):
        m_curr = mats_polish[pi % len(mats_polish)]
        # Bottle glass base (Tier 1)
        cyl_axis(f"polish_b1_{pi}", 0.014, 0.032, (px, 0.180, z_top + 0.048), m_curr, root, axis="Z", verts=16, bev=0.001)
        cyl_axis(f"polish_cap1_{pi}", 0.006, 0.020, (px, 0.180, z_top + 0.074), M["brass"], root, axis="Z", verts=12)

    # 6. Architectural Brushed Brass Task Lamp
    # Base anchored at left rear corner (X = -0.420, Y = 0.180)
    lx, ly = -0.420, 0.180
    cyl_axis("lamp_base", 0.050, 0.010, (lx, ly, z_top + 0.018), M["brass"], root, axis="Z", verts=24, bev=0.002)
    # Vertical stem
    cyl_axis("lamp_stem", 0.008, 0.360, (lx, ly, z_top + 0.200), M["brass"], root, axis="Z", verts=16, bev=0.001)
    # Arched gooseneck arm curving towards center workspace
    cyl_axis("lamp_arm_horiz", 0.008, 0.260, (lx + 0.130, ly - 0.080, z_top + 0.380), M["brass"], root, axis="X", verts=16, bev=0.001)
    # Cylindrical LED light head (Z = 1.140 m)
    cyl_axis("lamp_head_fixture", 0.020, 0.140, (lx + 0.260, ly - 0.080, z_top + 0.380), M["brass"], root, axis="Y", verts=20, bev=0.002)
    # Emissive LED daylight face
    cyl_axis("lamp_led_lens", 0.016, 0.004, (lx + 0.260, ly - 0.080, z_top + 0.368), M["led_daylight"], root, axis="Z", verts=20)

    return root

# ---------------------------------------------------------------- Variant 3: Double Station
def build_double_station(x_off, M):
    root = std.root("manicure_table__double_station", loc=(x_off, 0, 0))

    # 1. 2-Person Commercial Salon Worktop
    # 2000 mm wide x 500 mm deep x 28 mm thick at Z = 0.760 m
    z_top = 0.760
    std.rbox("double_worktop", (2.000, 0.500, 0.028), (0, 0, z_top), mat=M["top_black"], parent=root, bev=0.004)

    # 2. Three Fluted Smoked Oak Support Pedestals
    # Left pedestal (X = -0.840), Center pedestal (X = 0.000), Right pedestal (X = +0.840)
    for px, name_p in ((-0.840, "left"), (0.000, "center"), (0.840, "right")):
        # Pedestal core box (280 x 440 x 740 mm)
        std.rbox(f"pedestal_box_{name_p}", (0.280, 0.440, 0.740), (px, 0, 0.370), mat=M["fluted_oak"], parent=root, bev=0.004)

        # Fluted half-round oak slats along front facade of each pedestal
        n_flutes = 10
        dx_flute = 0.260 / (n_flutes - 1)
        for fi in range(n_flutes):
            fx = px - 0.130 + fi * dx_flute
            cyl_axis(f"flute_{name_p}_{fi}", 0.008, 0.740, (fx, -0.224, 0.370), M["fluted_oak"], root, axis="Z", verts=12, bev=0.001)

    # Center pedestal features 3 lockable shared drawers facing technician (+Y)
    for di, dz in enumerate((0.180, 0.380, 0.580)):
        std.rbox(f"shared_drawer_{di}", (0.250, 0.015, 0.160), (0, 0.225, dz), mat=M["fluted_oak"], parent=root, bev=0.002)
        std.rbox(f"shared_pull_{di}", (0.120, 0.010, 0.010), (0, 0.235, dz + 0.040), mat=M["bronze"], parent=root, bev=0.001)

    # 3. Dual Workstations (Station 1: X = -0.500, Station 2: X = +0.500)
    for st_x, name_st in ((-0.500, "st1"), (0.500, "st2")):
        # Flush stainless dust extraction vent grille
        std.rbox(f"dust_grille_{name_st}", (0.240, 0.180, 0.003), (st_x, 0.020, z_top + 0.016), mat=M["stainless"], parent=root, bev=0.001)
        for vy in (-0.050, -0.025, 0.0, 0.025, 0.050):
            std.rbox(f"vent_line_{name_st}_{vy}", (0.190, 0.008, 0.002), (st_x, 0.020 + vy, z_top + 0.017), mat=M["steel_black"], parent=root)

        # Contoured black vinyl client wrist rest
        std.rbox(f"wrist_rest_{name_st}", (0.360, 0.090, 0.038), (st_x, -0.140, z_top + 0.034), mat=M["vinyl_black"], parent=root, bev=0.010)

        # Recessed pop-up dual power socket module (Y = 0.160 m)
        cyl_axis(f"pwr_grommet_{name_st}", 0.032, 0.004, (st_x, 0.160, z_top + 0.016), M["bronze"], root, axis="Z", verts=20)

    # Brushed Bronze Footrest Rails between pedestals
    # Left foot rail (X = -0.420) and Right foot rail (X = +0.420)
    for rx in (-0.420, 0.420):
        cyl_axis(f"foot_rail_{rx}", 0.014, 0.540, (rx, 0, 0.120), M["bronze"], root, axis="X", verts=20, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building manicure_table (3 variants)...")
    r_pro    = build_professional_vented(0.0, M)
    r_nordic = build_nordic_wood(1.4, M)
    r_double = build_double_station(3.2, M)
    roots = [r_pro, r_nordic, r_double]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total manicure_table tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("manicure_table", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.88)
    elapsed = time.time() - t0
    print(f"FINISHED manicure_table: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
