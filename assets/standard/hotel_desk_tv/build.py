"""AVITOR Standard Kit: hotel_desk_tv (Tier 4 / Film 03: Hotel & Restaurant pack, asset #48).
Executive hospitality work desk, chair, and wall-mounted smart TV entertainment unit.

Variants:
  - executive_walnut: Architectural dark walnut media wall panel with vertical warm LED reveals, 55" hotel smart TV,
                      floating walnut executive desk with leather blotter, cognac leather swivel chair on brass base,
                      and brass task lamp.
  - nordic_minimal: Natural light ash wood work desk on trestle legs, curved plywood and cream bouclé armchair,
                    floating low media credenza shelf, wall-mounted 50" OLED TV, and ceramic task lamp.
  - modern_monolith: Monolithic charcoal micro-cement desk with waterfall edge, 65" hotel TV on matte black steel
                     panel, modern cantilevered black leather sled-base armchair, and integrated wire management.

Real dimensions:
  - Desk & TV unit envelope: ~1800-2000 x 600-1100 x 1850 mm (including chair pull-out).
  - Desk height: 750 mm (standard ergonomic commercial work desk).
  - TV sizes: 50" to 65" commercial hospitality smart TVs.
  - Four Seasons / Marriott Executive Suite hospitality design guidelines.

Origin: (0, 0, 0) at floor level against back wall (wall is at Y = 0, desk/chair project into -Y, front faces -Y).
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
    # Woods & Panels
    m_walnut = std._principled("wood_walnut_exec", S("#3B261A"), rough=0.40, noise=0.06)
    m_ash_wood = std._principled("wood_ash_natural", S("#D0B795"), rough=0.45, noise=0.06)
    m_cement_dark = std._principled("cement_charcoal_desk", S("#323438"), rough=0.55, noise=0.08)

    # Leather & Upholstery
    m_leather_cognac = std._principled("leather_cognac_chair", S("#85431E"), rough=0.42, noise=0.04)
    m_leather_black = std._principled("leather_black_chair", S("#18191B"), rough=0.40, noise=0.04)
    m_boucle_cream = std._principled("fabric_boucle_cream", S("#DED7C8"), rough=0.75, noise=0.08)
    m_leather_blotter = std._principled("leather_desk_blotter", S("#1D1E20"), rough=0.48)

    # Metals & Lighting
    m_brass = std._principled("brass_satin_hardware", S("#C8A665"), rough=0.25, metal=1.0, noise=0.03)
    m_steel_black = std._principled("steel_black_chassis", S("#1A1B1D"), rough=0.42, noise=0.04)
    m_chrome = std.M("chrome")
    m_tv_glass = std._principled("tv_glass_screen", S("#070809"), rough=0.04, coat=1.0)
    m_tv_ui = std._principled("tv_active_hotel_ui", (0.12, 0.48, 0.90), rough=0.1, emis=(0.12, 0.48, 0.90), emis_s=12.0)
    m_led_warm = std._principled("led_warm_halo", (1.0, 0.86, 0.65), rough=0.2, emis=(1.0, 0.86, 0.65), emis_s=12.0)

    return dict(
        walnut=m_walnut,
        ash_wood=m_ash_wood,
        cement_dark=m_cement_dark,
        leather_cognac=m_leather_cognac,
        leather_black=m_leather_black,
        boucle_cream=m_boucle_cream,
        leather_blotter=m_leather_blotter,
        brass=m_brass,
        steel_black=m_steel_black,
        chrome=m_chrome,
        tv_glass=m_tv_glass,
        tv_ui=m_tv_ui,
        led_warm=m_led_warm,
    )

# ---------------------------------------------------------------- Variant 1: Executive Walnut
def build_executive_walnut(x_off, M):
    root = std.root("hotel_desk_tv__executive_walnut", loc=(x_off, 0, 0))

    # 1. Architectural Dark Walnut Media Back Wall Panel (1800 x 40 x 1850 mm, Z = 0.000 to 1.850 m)
    std.rbox("walnut_media_wall_panel", (1.800, 0.040, 1.850), (0, -0.020, 0.925), mat=M["walnut"], parent=root, bev=0.006, seg=3)

    # Vertical warm LED cove reveals along left and right side edges
    for lx in (-0.880, 0.880):
        std.rbox(f"media_led_strip_{lx}", (0.015, 0.006, 1.800), (lx, -0.042, 0.925), mat=M["led_warm"], parent=root)

    # 2. 55" Hospitality 4K Smart TV mounted on wall panel (Z = 1.150 to 1.800 m)
    # Screen bezel: 1240 x 25 x 720 mm (55" diagonal is ~1400 mm)
    std.rbox("tv_55in_bezel", (1.240, 0.025, 0.720), (0, -0.052, 1.480), mat=M["tv_glass"], parent=root, bev=0.003)
    # Active hotel welcome interface display
    std.rbox("tv_55in_display_screen", (1.210, 0.004, 0.690), (0, -0.066, 1.480), mat=M["tv_ui"], parent=root, bev=0.001)

    # 3. Floating Executive Desk Console (1800 x 520 x 130 mm at Z = 0.750 m, reaching to Y = -0.560 m)
    std.rbox("floating_desk_casing", (1.800, 0.520, 0.130), (0, -0.300, 0.685), mat=M["walnut"], parent=root, bev=0.008, seg=3)

    # Inset black leather desk blotter pad (750 x 420 x 4 mm)
    std.rbox("desk_leather_blotter", (0.750, 0.420, 0.004), (0, -0.320, 0.752), mat=M["leather_blotter"], parent=root, bev=0.002)

    # Flush brushed brass cable grommet ring at rear of desk (Ø60 mm)
    cyl_axis("desk_cable_grommet", 0.030, 0.006, (0.350, -0.120, 0.752), M["brass"], root, axis="Z", verts=24, bev=0.001)

    # Minimalist Brushed Brass Desk Task Lamp (at X = -0.550 m, Z = 0.750 m)
    cyl_axis("task_lamp_base", 0.080, 0.012, (-0.550, -0.220, 0.756), M["brass"], root, axis="Z", verts=24)
    cyl_axis("task_lamp_stem", 0.007, 0.380, (-0.550, -0.220, 0.940), M["brass"], root, axis="Z", verts=16)
    cyl_axis("task_lamp_horizontal_arm", 0.007, 0.280, (-0.460, -0.220, 1.130), M["brass"], root, axis="X", verts=16)
    cyl_axis("task_lamp_shade", 0.035, 0.120, (-0.350, -0.220, 1.110), M["brass"], root, axis="Z", verts=20, bev=0.003)

    # 4. Ergonomic Executive Swivel Chair in Cognac Leather (at Y = -0.850 m)
    # Heavy 5-star brushed brass caster base (Ø640 mm at Z = 0.000 to 0.100 m)
    cyl_axis("chair_hub", 0.045, 0.080, (0, -0.850, 0.080), M["brass"], root, axis="Z", verts=24, bev=0.003)
    for ai in range(5):
        ang = ai * (2.0 * math.pi / 5.0)
        ax = 0.280 * math.cos(ang)
        ay = -0.850 + 0.280 * math.sin(ang)
        cyl_axis(f"chair_arm_{ai}", 0.015, 0.280, (ax/2.0, (-0.850 + ay)/2.0, 0.080), M["brass"], root,
                 rot=(math.pi/2, 0, -ang + math.pi/2), verts=16)
        cyl_axis(f"chair_wheel_{ai}", 0.025, 0.020, (ax, ay, 0.025), M["steel_black"], root, axis="X", verts=16)

    # Hydraulic lift column
    cyl_axis("chair_lift_piston", 0.024, 0.340, (0, -0.850, 0.280), M["brass"], root, axis="Z", verts=20)

    # Contoured cognac leather bucket seat cushion (520 x 480 x 80 mm at Z = 0.450 m)
    std.rbox("chair_seat_cushion", (0.520, 0.480, 0.080), (0, -0.850, 0.470), mat=M["leather_cognac"], parent=root, bev=0.025, seg=3)
    # Mid-back curved backrest (500 x 60 x 480 mm at Z = 0.520 to 0.960 m)
    std.rbox("chair_backrest_cushion", (0.500, 0.060, 0.460), (0, -1.060, 0.710), mat=M["leather_cognac"], parent=root, bev=0.025, seg=3)
    # Curved brass armrest loops
    for ax, dir_a in ((-0.280, "L"), (0.280, "R")):
        cyl_axis(f"chair_armrest_loop_{dir_a}", 0.010, 0.320, (ax, -0.920, 0.600), M["brass"], root, axis="Y", verts=16, bev=0.002)

    # Ports
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.200, -0.030, 0.600)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: Nordic Minimal
def build_nordic_minimal(x_off, M):
    root = std.root("hotel_desk_tv__nordic_minimal", loc=(x_off, 0, 0))

    # 1. Natural Light Ash Wood Desk on Angled Trestle Legs (1500 x 540 x 750 mm)
    std.rbox("ash_desk_top_slab", (1.500, 0.540, 0.036), (0, -0.320, 0.732), mat=M["ash_wood"], parent=root, bev=0.006, seg=3)

    # Angled solid ash trestle legs (Left & Right, X = ±0.640 m)
    for tx in (-0.640, 0.640):
        for ty, ang_y in ((-0.140, 8), (-0.500, -8)):
            cyl_axis(f"ash_leg_{tx}_{ty}", 0.018, 0.720, (tx, ty, 0.360), M["ash_wood"], root,
                     rot=(math.radians(ang_y), 0, 0), verts=16, bev=0.002)

    # 2. Wall-Mounted 50" OLED Hotel Smart TV (at Z = 1.150 to 1.780 m)
    std.rbox("tv_50in_bezel", (1.140, 0.022, 0.660), (0, -0.030, 1.480), mat=M["tv_glass"], parent=root, bev=0.003)
    std.rbox("tv_50in_screen", (1.110, 0.004, 0.630), (0, -0.042, 1.480), mat=M["tv_ui"], parent=root, bev=0.001)

    # 3. Nordic Curved Plywood & Cream Bouclé Desk Chair (at Y = -0.820 m)
    # Molded ash plywood shell seat
    std.rbox("nordic_chair_shell", (0.500, 0.460, 0.025), (0, -0.820, 0.440), mat=M["ash_wood"], parent=root, bev=0.015, seg=2)
    # Padded cream bouclé cushion pad
    std.rbox("nordic_chair_cushion", (0.460, 0.420, 0.050), (0, -0.820, 0.470), mat=M["boucle_cream"], parent=root, bev=0.020, seg=3)
    # Curved ash backrest
    std.rbox("nordic_chair_backrest", (0.480, 0.030, 0.360), (0, -1.020, 0.680), mat=M["boucle_cream"], parent=root, bev=0.020, seg=3)
    # 4 Tapered ash chair legs
    for clx in (-0.200, 0.200):
        for cly in (-0.680, -0.960):
            cyl_axis(f"chair_leg_{clx}_{cly}", 0.014, 0.440, (clx, cly, 0.220), M["ash_wood"], root, axis="Z", verts=16, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 3: Modern Monolith
def build_modern_monolith(x_off, M):
    root = std.root("hotel_desk_tv__modern_monolith", loc=(x_off, 0, 0))

    # 1. Monolithic Charcoal Micro-Cement Desk with Waterfall Edge (1600 x 550 x 760 mm)
    # Top slab (thickness 60 mm at Z = 0.730 m)
    std.rbox("cement_desk_top", (1.600, 0.550, 0.060), (0, -0.320, 0.730), mat=M["cement_dark"], parent=root, bev=0.010, seg=3)
    # Left & Right monolithic waterfall support walls
    for wx in (-0.770, 0.770):
        std.rbox(f"cement_waterfall_leg_{wx}", (0.060, 0.550, 0.700), (wx, -0.320, 0.350), mat=M["cement_dark"], parent=root, bev=0.008, seg=3)

    # 2. Large-Format 65" Hotel TV mounted on Black Steel Backer Panel (Z = 1.100 to 1.950 m)
    # Black steel backer plate (1550 x 20 x 950 mm at Y = -0.015 m)
    std.rbox("steel_backer_plate", (1.550, 0.020, 0.950), (0, -0.015, 1.500), mat=M["steel_black"], parent=root, bev=0.003)
    # 65" TV screen (1450 x 25 x 830 mm)
    std.rbox("tv_65in_bezel", (1.450, 0.025, 0.830), (0, -0.040, 1.500), mat=M["tv_glass"], parent=root, bev=0.003)
    std.rbox("tv_65in_screen", (1.420, 0.004, 0.800), (0, -0.054, 1.500), mat=M["tv_ui"], parent=root, bev=0.001)

    # 3. Modern Cantilevered Black Leather Sled-Base Armchair (at Y = -0.840 m)
    # Continuous tubular chrome sled base (Ø22 mm tube)
    cyl_axis("sled_base_bottom_L", 0.011, 0.520, (-0.260, -0.840, 0.011), M["chrome"], root, axis="Y", verts=16)
    cyl_axis("sled_base_bottom_R", 0.011, 0.520, (0.260, -0.840, 0.011), M["chrome"], root, axis="Y", verts=16)
    cyl_axis("sled_upright_L", 0.011, 0.450, (-0.260, -0.600, 0.235), M["chrome"], root, axis="Z", verts=16)
    cyl_axis("sled_upright_R", 0.011, 0.450, (0.260, -0.600, 0.235), M["chrome"], root, axis="Z", verts=16)

    # Black leather ribbed seat and back cushion
    std.rbox("sled_chair_seat", (0.500, 0.480, 0.065), (0, -0.840, 0.460), mat=M["leather_black"], parent=root, bev=0.020, seg=3)
    std.rbox("sled_chair_back", (0.500, 0.060, 0.440), (0, -1.050, 0.700), mat=M["leather_black"], parent=root, bev=0.020, seg=3)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building hotel_desk_tv (3 variants)...")
    r_walnut = build_executive_walnut(0.0, M)
    r_nordic = build_nordic_minimal(2.2, M)
    r_cement = build_modern_monolith(4.4, M)
    roots = [r_walnut, r_nordic, r_cement]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total hotel_desk_tv tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("hotel_desk_tv", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.25)
    elapsed = time.time() - t0
    print(f"FINISHED hotel_desk_tv: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
