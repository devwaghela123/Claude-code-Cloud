"""AVITOR Standard Kit: hotel_bed (Tier 4 / Film 03: Hotel & Restaurant pack, asset #47).
Luxury king bed with extended architectural headboard and integrated nightstands.

Variants:
  - luxury_hospitality: Full-width fluted walnut wall panel with warm vertical LED reveals, central channel-tufted
                        champagne bouclé headboard, floating nightstands with brass reading sconces, crisp layered bedding,
                        folded duvet, and velvet bed runner.
  - scandinavian_nordic: Natural white oak floating platform frame, seamless woven linen headboard cushion with leather
                         hanging straps, round floating nightstand shelves with brass globe lamps, and unbleached linen duvet.
  - urban_industrial: Blackened steel frame with rustic reclaimed timber headboard, padded saddle leather headrest cushions,
                      cantilevered perforated steel nightstands, and industrial cage filament sconces.

Real dimensions:
  - luxury_hospitality: ~2900 x 2180 x 1250 mm.
  - scandinavian_nordic: ~2800 x 2150 x 1150 mm.
  - urban_industrial: ~2850 x 2180 x 1200 mm.
  - Four Seasons / Marriott Luxury Collection / Aman Resorts King Suite standards.

Origin: (0, 0, 0) at floor level against back wall (wall is at Y = 0, bed projects into -Y, front faces -Y).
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
    m_walnut_fluted = std._principled("wood_walnut_hotel", S("#3A2619"), rough=0.42, noise=0.06)
    m_oak_nordic = std._principled("wood_oak_nordic", S("#C6A784"), rough=0.45, noise=0.06)
    m_reclaimed_wood = std._principled("wood_reclaimed_timber", S("#4A3B2C"), rough=0.60, noise=0.09)

    # Fabrics & Bedding
    m_cotton_white = std._principled("cotton_hotel_percale", S("#F5F6F8"), rough=0.70, noise=0.03)
    m_boucle_champagne = std._principled("fabric_boucle_champagne", S("#D9CEBA"), rough=0.75, noise=0.08)
    m_linen_nordic = std._principled("linen_natural_woven", S("#C8BFAD"), rough=0.78, noise=0.06)
    m_velvet_runner = std._principled("velvet_runner_olive", S("#4E583E"), rough=0.35, sheen=0.9, noise=0.04)
    m_leather_saddle = std._principled("leather_saddle_tan", S("#884B22"), rough=0.45, noise=0.05)

    # Metals & Lighting
    m_brass = std._principled("brass_sconce_gold", S("#C8A665"), rough=0.22, metal=1.0, noise=0.03)
    m_steel_black = std._principled("steel_blackened_chassis", S("#1A1B1D"), rough=0.45, noise=0.04)
    m_led_warm = std._principled("led_warm_cove", (1.0, 0.86, 0.65), rough=0.2, emis=(1.0, 0.86, 0.65), emis_s=12.0)
    m_lamp_shade = std._principled("lamp_shade_opal_glass", S("#F8F9FA"), rough=0.15, trans=0.65, emis=(1.0, 0.90, 0.75), emis_s=4.0)

    return dict(
        walnut=m_walnut_fluted,
        oak_nordic=m_oak_nordic,
        reclaimed_wood=m_reclaimed_wood,
        cotton_white=m_cotton_white,
        boucle=m_boucle_champagne,
        linen_nordic=m_linen_nordic,
        velvet_runner=m_velvet_runner,
        leather_saddle=m_leather_saddle,
        brass=m_brass,
        steel_black=m_steel_black,
        led_warm=m_led_warm,
        lamp_shade=m_lamp_shade,
    )

# ---------------------------------------------------------------- Variant 1: Luxury Hospitality
def build_luxury_hospitality(x_off, M):
    root = std.root("hotel_bed__luxury_hospitality", loc=(x_off, 0, 0))

    # 1. Full-Width Architectural Fluted Walnut Backboard Wall Panel (2900 x 50 x 1250 mm, Z = 0.000 to 1.250 m)
    std.rbox("fluted_walnut_headboard_wall", (2.900, 0.050, 1.250), (0, -0.025, 0.625), mat=M["walnut"], parent=root, bev=0.006, seg=3)

    # Vertical Warm LED Cove Reveals on Left & Right Flanks (X = ±0.980 m)
    for lx in (-0.980, 0.980):
        std.rbox(f"headboard_led_strip_{lx}", (0.015, 0.006, 1.200), (lx, -0.052, 0.625), mat=M["led_warm"], parent=root)

    # 2. Central Channel-Tufted Bouclé Headboard Cushion (1940 x 70 x 850 mm, Z = 0.400 to 1.250 m)
    std.rbox("boucle_headboard_cushion", (1.940, 0.070, 0.850), (0, -0.085, 0.825), mat=M["boucle"], parent=root, bev=0.025, seg=4)
    # 5 Vertical Channel Tufting Seams
    for ti in (-0.600, -0.300, 0.000, 0.300, 0.600):
        std.rbox(f"tuft_seam_{ti}", (0.008, 0.010, 0.840), (ti, -0.120, 0.825), mat=M["walnut"], parent=root, bev=0.002)

    # 3. King Size Mattress & Box Spring Platform (1940 x 2040 mm, Z = 0.000 to 0.640 m)
    # Floating recessed plinth base (Z = 0.000 to 0.160 m)
    std.rbox("bed_floating_plinth", (1.800, 1.900, 0.160), (0, -1.080, 0.080), mat=M["walnut"], parent=root, bev=0.008)

    # Box spring foundation platform (1940 x 2040 x 220 mm at Z = 0.160 to 0.380 m)
    std.rbox("box_spring_platform", (1.940, 2.040, 0.220), (0, -1.100, 0.270), mat=M["walnut"], parent=root, bev=0.015, seg=3)

    # King Mattress & Crisp White Hotel Duvet Bedding (1900 x 2000 x 260 mm at Z = 0.380 to 0.640 m)
    std.rbox("king_mattress_duvet", (1.900, 2.000, 0.260), (0, -1.100, 0.510), mat=M["cotton_white"], parent=root, bev=0.035, seg=4)

    # Folded Duvet Cover Hospital Turn-Down Fold at Head End (Y = -0.400 to -0.650 m)
    std.rbox("duvet_turndown_fold", (1.880, 0.250, 0.040), (0, -0.525, 0.655), mat=M["cotton_white"], parent=root, bev=0.015, seg=2)

    # Olive Velvet Bed Runner Scarf across foot of bed (Y = -1.750 to -2.050 m)
    std.rbox("velvet_bed_runner", (1.920, 0.300, 0.012), (0, -1.900, 0.645), mat=M["velvet_runner"], parent=root, bev=0.003)

    # 4. Layered Luxury Hotel Pillows at Head End
    # Rear Euro Shams (2 wide pillows: 750 x 220 x 400 mm inclined against headboard at Z = 0.640 to 1.000 m)
    for px, dir_p in ((-0.480, "L"), (0.480, "R")):
        rot_pil = (-math.radians(18), 0, 0)
        std.rbox(f"euro_sham_{dir_p}", (0.750, 0.180, 0.380), (px, -0.280, 0.780), mat=M["cotton_white"], parent=root, rot=rot_pil, bev=0.025, seg=3)
        # Front sleeping pillows
        std.rbox(f"front_pillow_{dir_p}", (0.700, 0.220, 0.180), (px, -0.460, 0.690), mat=M["cotton_white"], parent=root, bev=0.025, seg=3)

    # 5. Floating Walnut Nightstands (Left and Right, X = ±1.200 m, Z = 0.440 to 0.600 m)
    for nx, dir_n in ((-1.200, "L"), (1.200, "R")):
        # Floating drawer box: 480 x 360 x 160 mm
        std.rbox(f"nightstand_drawer_{dir_n}", (0.480, 0.360, 0.160), (nx, -0.200, 0.520), mat=M["walnut"], parent=root, bev=0.006)

        # Brushed Brass Gooseneck Reading Wall Sconce at Z = 0.900 m
        cyl_axis(f"sconce_base_{dir_n}", 0.035, 0.012, (nx, -0.052, 0.900), M["brass"], root, axis="Y", verts=20)
        cyl_axis(f"sconce_stem_{dir_n}", 0.008, 0.120, (nx, -0.100, 0.900), M["brass"], root, axis="Y", verts=16)
        cyl_axis(f"sconce_head_{dir_n}", 0.024, 0.070, (nx, -0.140, 0.880), M["brass"], root,
                 rot=(math.radians(35), 0, 0), verts=20, bev=0.003)

    # Power Port
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.000, -0.050, 0.100)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: Scandinavian Nordic
def build_scandinavian_nordic(x_off, M):
    root = std.root("hotel_bed__scandinavian_nordic", loc=(x_off, 0, 0))

    # 1. Natural Light White Oak Low Bed Platform Frame (2800 x 2150 x 320 mm)
    # Perimeter floating oak deck frame
    std.rbox("nordic_oak_platform", (2.050, 2.140, 0.140), (0, -1.070, 0.220), mat=M["oak_nordic"], parent=root, bev=0.008, seg=3)
    # Recessed plinth support
    std.rbox("nordic_plinth_base", (1.800, 1.900, 0.150), (0, -1.070, 0.075), mat=M["oak_nordic"], parent=root, bev=0.004)

    # 2. Natural Woven Linen Headboard with Saddle Leather Hanging Straps
    # Oak hanging dowel rod (Ø32 mm x 2100 mm at Z = 1.050 m, Y = -0.060 m)
    cyl_axis("nordic_headboard_dowel", 0.016, 2.100, (0, -0.060, 1.050), M["oak_nordic"], root, axis="X", verts=24, bev=0.002)

    # Suspended woven linen headboard bolster cushion (1900 x 90 x 580 mm, Z = 0.420 to 1.000 m)
    std.rbox("nordic_linen_headboard", (1.900, 0.090, 0.580), (0, -0.080, 0.710), mat=M["linen_nordic"], parent=root, bev=0.030, seg=4)

    # Saddle leather hanging straps (4 straps suspended from dowel)
    for sx in (-0.750, -0.250, 0.250, 0.750):
        std.rbox(f"leather_strap_{sx}", (0.040, 0.010, 0.180), (sx, -0.065, 1.010), mat=M["leather_saddle"], parent=root, bev=0.002)

    # 3. Mattress & Natural Organic Unbleached Linen Bedding
    std.rbox("nordic_mattress_duvet", (1.900, 2.000, 0.280), (0, -1.100, 0.430), mat=M["linen_nordic"], parent=root, bev=0.035, seg=4)

    # Nordic pillows (2 wide sleeping pillows + 2 geometric decorative accent cushions)
    for px, dir_p in ((-0.480, "L"), (0.480, "R")):
        std.rbox(f"nordic_pillow_{dir_p}", (0.750, 0.240, 0.180), (px, -0.380, 0.620), mat=M["linen_nordic"], parent=root, bev=0.025, seg=3)

    # 4. Floating Round White Oak Nightstand Shelves (X = ±1.200 m, Z = 0.360 m)
    for nx, dir_n in ((-1.200, "L"), (1.200, "R")):
        # Circular floating shelf (Ø420 x 28 mm at Y = -0.240 m)
        cyl_axis(f"round_nightstand_shelf_{dir_n}", 0.210, 0.028, (nx, -0.240, 0.360), M["oak_nordic"], root, axis="Z", verts=36, bev=0.003)

        # Minimalist Brass Table Lamp with Opal Glass Globe
        cyl_axis(f"globe_lamp_base_{dir_n}", 0.050, 0.012, (nx, -0.240, 0.380), M["brass"], root, axis="Z", verts=24)
        cyl_axis(f"globe_lamp_stem_{dir_n}", 0.006, 0.180, (nx, -0.240, 0.470), M["brass"], root, axis="Z", verts=16)
        cyl_axis(f"globe_lamp_sphere_{dir_n}", 0.075, 0.140, (nx, -0.240, 0.620), M["lamp_shade"], root, axis="Z", verts=24, bev=0.035)

    return root

# ---------------------------------------------------------------- Variant 3: Urban Industrial
def build_urban_industrial(x_off, M):
    root = std.root("hotel_bed__urban_industrial", loc=(x_off, 0, 0))

    # 1. Blackened Steel Tubular Framework & Reclaimed Wood Plank Headboard (2850 x 2180 x 1200 mm)
    # Headboard framework frame (2850 x 40 x 1200 mm at Y = -0.020 m)
    for hx in (-1.400, 1.400):
        std.rbox(f"steel_headboard_post_{hx}", (0.040, 0.040, 1.200), (hx, -0.020, 0.600), mat=M["steel_black"], parent=root, bev=0.002)
    std.rbox("steel_headboard_top_rail", (2.840, 0.040, 0.040), (0, -0.020, 1.180), mat=M["steel_black"], parent=root, bev=0.002)

    # Reclaimed rustic timber horizontal wall cladding planks across headboard (Z = 0.350 to 1.160 m)
    for pi in range(5):
        pz = 0.430 + pi * 0.160
        std.rbox(f"reclaimed_plank_{pi}", (2.800, 0.025, 0.145), (0, -0.025, pz), mat=M["reclaimed_wood"], parent=root, bev=0.003)

    # 2. Padded Saddle Leather Headrest Bolsters (Left & Right, X = ±0.480 m, Z = 0.720 m)
    for bx, dir_b in ((-0.480, "L"), (0.480, "R")):
        std.rbox(f"leather_bolster_{dir_b}", (0.820, 0.080, 0.360), (bx, -0.070, 0.720), mat=M["leather_saddle"], parent=root, bev=0.025, seg=3)

    # 3. Industrial Steel Bed Carriage Frame with Corner Riveted Castings
    std.rbox("industrial_bed_frame", (1.980, 2.080, 0.120), (0, -1.080, 0.220), mat=M["steel_black"], parent=root, bev=0.006)
    # 4 Heavy Steel Corner Legs (Z = 0.000 to 0.220 m)
    for lx in (-0.950, 0.950):
        for ly in (-0.080, -2.080):
            std.rbox(f"industrial_leg_{lx}_{ly}", (0.050, 0.050, 0.220), (lx, ly, 0.110), mat=M["steel_black"], parent=root, bev=0.002)

    # Mattress & White Percale Bedding (Z = 0.280 to 0.580 m)
    std.rbox("industrial_mattress", (1.900, 2.000, 0.280), (0, -1.100, 0.460), mat=M["cotton_white"], parent=root, bev=0.035, seg=4)

    # Pillows
    for px, dir_p in ((-0.480, "L"), (0.480, "R")):
        std.rbox(f"industrial_pillow_{dir_p}", (0.720, 0.220, 0.180), (px, -0.420, 0.650), mat=M["cotton_white"], parent=root, bev=0.025, seg=3)

    # 4. Cantilevered Perforated Steel Nightstands (X = ±1.220 m, Z = 0.480 m)
    for nx, dir_n in ((-1.220, "L"), (1.220, "R")):
        # Perforated steel nightstand tray: 450 x 340 x 30 mm
        std.rbox(f"nightstand_steel_tray_{dir_n}", (0.450, 0.340, 0.030), (nx, -0.220, 0.480), mat=M["steel_black"], parent=root, bev=0.003)

        # Industrial Cage Wall Sconces at Z = 0.920 m
        cyl_axis(f"industrial_sconce_base_{dir_n}", 0.035, 0.012, (nx, -0.045, 0.920), M["steel_black"], root, axis="Y", verts=16)
        cyl_axis(f"industrial_sconce_arm_{dir_n}", 0.008, 0.100, (nx, -0.090, 0.920), M["steel_black"], root, axis="Y", verts=12)
        cyl_axis(f"edison_bulb_{dir_n}", 0.018, 0.080, (nx, -0.140, 0.880), M["led_warm"], root, axis="Z", verts=16, bev=0.003)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building hotel_bed (3 variants)...")
    r_luxury = build_luxury_hospitality(0.0, M)
    r_nordic = build_scandinavian_nordic(3.4, M)
    r_urban  = build_urban_industrial(6.8, M)
    roots = [r_luxury, r_nordic, r_urban]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total hotel_bed tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("hotel_bed", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED hotel_bed: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
