"""AVITOR Standard Kit: bed_set (Film 01 Residential Support pack, asset #70).
Architectural Residential Master & Guest Suite Beds.

Variants:
  - luxury_fluted_headboard: 2100 x 2250 x 1350 mm Indian king bed with floor-to-ceiling vertical fluted velvet
                             upholstered headboard wings, integrated floating walnut nightstands with brushed brass wall sconces,
                             plush mattress with duvet and layered accent cushions.
  - minimalist_platform_bed: 1950 x 2200 x 950 mm solid Japanese white oak low platform bed with extended tatami-style
                             perimeter ledge, floating cantilevered bedside shelves, and crisp white folded linen bedding.
  - canopy_four_poster: 2050 x 2250 x 2150 mm contemporary slender black metal four-poster canopy frame with padded leather
                        headboard cushion hanging from leather straps and minimalist pedestal nightstands.

Real dimensions:
  - luxury_fluted_headboard: 2800 x 2250 x 1350 mm (includes integrated wing nightstands, bed body 2100 mm).
  - minimalist_platform_bed: 2450 x 2200 x 950 mm (includes floating shelves, platform base 1950 mm).
  - canopy_four_poster: 2050 x 2250 x 2150 mm (nightstands Ø350 x 500 mm).
  - Standards: ISO 19833 (Furniture - Beds), BIFMA residential standards, IS 6185 (Indian mattress & bedstead sizing).

Origin: (0, 0, 0) at floor level against back wall (wall at Y = 0, bed extends into -Y, front faces -Y).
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
    # Materials for Luxury Fluted Headboard
    m_velvet_champagne = std._principled("velvet_champagne_fluted", S("#D4C7AB"), rough=0.62, sheen=0.85, coat=0.20, noise=0.06)
    m_walnut_nightstand = std._principled("wood_walnut_architectural", S("#3C2619"), rough=0.40, noise=0.06)
    m_brass_sconce = std._principled("brass_sconce_brushed", S("#CCA452"), rough=0.24, metal=1.0, noise=0.03)
    m_led_warm = std._principled("led_sconce_warm", S("#FFE2B0"), rough=0.5, emis=S("#FFE2B0"), emis_s=8.0, noise=0.0)

    # Materials for Japanese Platform Bed
    m_white_oak = std._principled("wood_japanese_white_oak", S("#C8B18C"), rough=0.44, noise=0.07)
    m_linen_white = std._principled("linen_bedding_pure_white", S("#F5F5F3"), rough=0.72, noise=0.04)
    m_linen_warmgrey = std._principled("linen_bedding_warm_grey", S("#ABA59A"), rough=0.74, noise=0.06)

    # Materials for Canopy Bed
    m_steel_canopy = std._principled("steel_canopy_matte_black", S("#1E1F21"), rough=0.45, metal=0.85, noise=0.04)
    m_leather_cognac = std._principled("leather_headboard_cognac", S("#94522B"), rough=0.42, coat=0.25, noise=0.05, bump=0.04)
    m_glass_smoked = std._principled("glass_smoked_grey", S("#3A3C3E"), rough=0.05, trans=0.88, ior=1.52, noise=0.0)
    m_fabric_slate = std._principled("fabric_duvet_slate", S("#545B66"), rough=0.70, noise=0.06)

    # Common Mattress / Sheet base
    m_mattress_white = std._principled("fabric_mattress_quilted", S("#EDEDEB"), rough=0.65, noise=0.05)

    return dict(
        velvet_champagne=m_velvet_champagne,
        walnut_nightstand=m_walnut_nightstand,
        brass_sconce=m_brass_sconce,
        led_warm=m_led_warm,
        white_oak=m_white_oak,
        linen_white=m_linen_white,
        linen_warmgrey=m_linen_warmgrey,
        steel_canopy=m_steel_canopy,
        leather_cognac=m_leather_cognac,
        glass_smoked=m_glass_smoked,
        fabric_slate=m_fabric_slate,
        mattress_white=m_mattress_white,
    )

# ---------------------------------------------------------------- Variant 1: Luxury Fluted Headboard
def build_luxury_fluted_headboard(x_off, M):
    """2100 x 2250 x 1350 mm Indian king bed with fluted velvet headboard and floating nightstands."""
    root = std.root("bed_set__luxury_fluted_headboard", loc=(x_off, 0, 0))

    # 1. Full Architectural Fluted Velvet Headboard (Width 2100 mm, Height 1350 mm, Depth 90 mm at Y = -0.045 m)
    # Headboard backing frame
    std.rbox("headboard_backboard", (2.100, 0.050, 1.350), (0, -0.025, 0.675), mat=M["walnut_nightstand"], parent=root, bev=0.003)
    # Vertical fluted ribs (28 fluted rounded slats across 2060 mm width)
    flute_count = 28
    flute_w = 0.070
    start_x = -1.030 + flute_w / 2
    for fi in range(flute_count):
        fx = start_x + fi * 0.074
        if abs(fx) <= 1.020:
            std.rbox(f"headboard_flute_{fi+1}", (0.066, 0.045, 1.330), (fx, -0.070, 0.675), mat=M["velvet_champagne"], parent=root, bev=0.020, seg=3)

    # Brass side border reveals
    for bx in (-1.045, 1.045):
        std.rbox(f"headboard_brass_trim_{bx}", (0.012, 0.075, 1.350), (bx, -0.040, 0.675), mat=M["brass_sconce"], parent=root, bev=0.002)

    # 2. Upholstered Bedstead Base Rails (Mattress size 1820 x 1980 mm, Base size 1900 x 2060 x 300 mm)
    # Plinth base recessed
    std.rbox("bed_plinth_recessed", (1.800, 1.960, 0.080), (0, -1.140, 0.040), mat=M["walnut_nightstand"], parent=root, bev=0.003)
    # Upholstered bed rails (Left, Right, Footboard)
    std.rbox("bed_rail_left",  (0.060, 2.050, 0.240), (-0.940, -1.135, 0.200), mat=M["velvet_champagne"], parent=root, bev=0.015, seg=3)
    std.rbox("bed_rail_right", (0.060, 2.050, 0.240), ( 0.940, -1.135, 0.200), mat=M["velvet_champagne"], parent=root, bev=0.015, seg=3)
    std.rbox("bed_rail_foot",  (1.940, 0.060, 0.240), ( 0.000, -2.160, 0.200), mat=M["velvet_champagne"], parent=root, bev=0.015, seg=3)

    # 3. King Plush Quilted Mattress (1820 x 2000 x 260 mm, Z = 0.220 to 0.480 m)
    std.rbox("mattress_core", (1.820, 2.000, 0.260), (0, -1.110, 0.350), mat=M["mattress_white"], parent=root, bev=0.035, seg=4)
    std.rbox("mattress_quilt_trim", (1.826, 2.006, 0.012), (0, -1.110, 0.350), mat=M["mattress_white"], parent=root, bev=0.003)

    # 4. Plush Layered Duvet & Bed Cover (Draped over lower 1400 mm of bed)
    std.rbox("duvet_body", (1.840, 1.450, 0.070), (0, -1.410, 0.515), mat=M["velvet_champagne"], parent=root, bev=0.025, seg=3)
    # Folded duvet cuff at top
    std.rbox("duvet_folded_cuff", (1.840, 0.240, 0.090), (0, -0.660, 0.525), mat=M["linen_white"], parent=root, bev=0.020, seg=3)
    # Layered accent bed runner at foot
    std.rbox("bed_runner", (1.850, 0.400, 0.020), (0, -1.900, 0.560), mat=M["walnut_nightstand"], parent=root, bev=0.005)

    # 5. Layered Sleeping Pillows & Accent Cushions
    # 2 Propped King Pillows against headboard
    rot_pil = (math.radians(-20), 0, 0)
    for px in (-0.500, 0.500):
        std.rbox(f"king_pillow_{px}", (0.750, 0.450, 0.160), (px, -0.320, 0.580), mat=M["linen_white"], parent=root, bev=0.035, seg=4, rot=rot_pil)
    # 2 Decorative Accent Velvet Cushions
    rot_cush = (math.radians(-15), 0, 0)
    for cx in (-0.420, 0.420):
        std.rbox(f"accent_cushion_{cx}", (0.480, 0.140, 0.360), (cx, -0.480, 0.550), mat=M["velvet_champagne"], parent=root, bev=0.030, seg=3, rot=rot_cush)

    # 6. Integrated Floating Walnut Nightstands (Left & Right)
    for side, nx in (("left", -1.300), ("right", 1.300)):
        # Floating drawer box (450 x 360 x 140 mm, cantilevered at Z = 0.380 m)
        std.rbox(f"nightstand_box_{side}", (0.450, 0.360, 0.140), (nx, -0.220, 0.380), mat=M["walnut_nightstand"], parent=root, bev=0.005)
        # Recessed drawer face with brass finger-pull
        std.rbox(f"drawer_face_{side}", (0.430, 0.016, 0.120), (nx, -0.402, 0.380), mat=M["walnut_nightstand"], parent=root, bev=0.002)
        std.rbox(f"drawer_pull_{side}", (0.080, 0.012, 0.010), (nx, -0.412, 0.380), mat=M["brass_sconce"], parent=root, bev=0.002)

        # Brushed Brass Designer Wall Sconce (Mounted on headboard wing at Z = 0.950 m)
        cyl_axis(f"sconce_mount_{side}", 0.040, 0.012, (nx, -0.055, 0.950), mat=M["brass_sconce"], parent=root, axis="Y", verts=16)
        cyl_axis(f"sconce_rod_{side}", 0.008, 0.280, (nx, -0.120, 0.950), mat=M["brass_sconce"], parent=root, axis="Z", verts=16)
        # Cylindrical brass / glass diffuser with warm emission
        cyl_axis(f"sconce_diffuser_{side}", 0.030, 0.160, (nx, -0.120, 0.950), mat=M["led_warm"], parent=root, axis="Z", verts=20, bev=0.005)

    return root

# ---------------------------------------------------------------- Variant 2: Minimalist Platform Bed
def build_minimalist_platform_bed(x_off, M):
    """1950 x 2200 x 950 mm solid Japanese white oak low platform bed with extended tatami ledge."""
    root = std.root("bed_set__minimalist_platform_bed", loc=(x_off, 0, 0))

    # 1. Solid Japanese White Oak Low Platform Bedstead (Z = 0 to 0.240 m)
    # Plinth base recessed shadow gap
    std.rbox("oak_plinth_base", (1.780, 2.050, 0.080), (0, -1.130, 0.040), mat=M["white_oak"], parent=root, bev=0.003)

    # Wide Tatami-Style Perimeter Ledge Frame (Platform size 1950 x 2200 x 160 mm, Z = 0.080 to 0.240 m)
    # Head, Foot, Left, Right solid thick timbers
    std.rbox("platform_rail_head",  (1.950, 0.140, 0.160), (0, -0.070, 0.160), mat=M["white_oak"], parent=root, bev=0.008, seg=3)
    std.rbox("platform_rail_foot",  (1.950, 0.140, 0.160), (0, -2.130, 0.160), mat=M["white_oak"], parent=root, bev=0.008, seg=3)
    std.rbox("platform_rail_left",  (0.140, 1.920, 0.160), (-0.905, -1.100, 0.160), mat=M["white_oak"], parent=root, bev=0.008, seg=3)
    std.rbox("platform_rail_right", (0.140, 1.920, 0.160), ( 0.905, -1.100, 0.160), mat=M["white_oak"], parent=root, bev=0.008, seg=3)
    # Slat base deck
    std.rbox("slat_deck", (1.670, 1.920, 0.030), (0, -1.100, 0.140), mat=M["white_oak"], parent=root)

    # 2. Minimalist Solid Oak Headboard (Width 1950 mm, Height 710 mm above rail -> total H 950 mm)
    rot_hb = (math.radians(-4), 0, 0)
    std.rbox("oak_headboard_panel", (1.950, 0.045, 0.710), (0, -0.022, 0.595), mat=M["white_oak"], parent=root, bev=0.008, seg=3, rot=rot_hb)
    # Subtle horizontal shadow reveal groove across headboard
    std.rbox("headboard_reveal_groove", (1.954, 0.048, 0.008), (0, -0.022, 0.650), mat=M["white_oak"], parent=root, bev=0.002, rot=rot_hb)

    # 3. Floating Cantilever Bedside Shelves (Left & Right, cantilevered off platform side rails)
    for side, sx in (("left", -1.150), ("right", 1.150)):
        # Cantilevered shelf slab (380 x 280 x 35 mm at Z = 0.220 m)
        std.rbox(f"floating_shelf_{side}", (0.380, 0.280, 0.035), (sx, -0.280, 0.220), mat=M["white_oak"], parent=root, bev=0.004)
        # Minimalist ceramic bedside carafe / decor
        cyl_axis(f"shelf_decor_{side}", 0.035, 0.120, (sx, -0.280, 0.297), mat=M["linen_white"], parent=root, axis="Z", verts=20, bev=0.004)

    # 4. Low-Profile Mattress (1670 x 1920 x 200 mm, Z = 0.155 to 0.355 m)
    std.rbox("platform_mattress", (1.670, 1.920, 0.200), (0, -1.100, 0.255), mat=M["linen_white"], parent=root, bev=0.025, seg=3)

    # 5. Crisp Folded Japanese Linen Bedding & Quilt
    # Fitted sheet & Duvet folded neatly
    std.rbox("platform_duvet", (1.680, 1.350, 0.060), (0, -1.380, 0.385), mat=M["linen_white"], parent=root, bev=0.020, seg=3)
    # Folded linen coverlet in warm grey
    std.rbox("folded_coverlet", (1.680, 0.450, 0.030), (0, -1.825, 0.430), mat=M["linen_warmgrey"], parent=root, bev=0.008)

    # 6. Zen Low Pillows (Flat profile, crisp white linen)
    for px in (-0.440, 0.440):
        std.rbox(f"zen_pillow_{px}", (0.680, 0.420, 0.110), (px, -0.320, 0.410), mat=M["linen_white"], parent=root, bev=0.025, seg=3)

    return root

# ---------------------------------------------------------------- Variant 3: Canopy Four-Poster Bed
def build_canopy_four_poster(x_off, M):
    """2050 x 2250 x 2150 mm contemporary slender black metal four-poster canopy frame with hanging leather cushion."""
    root = std.root("bed_set__canopy_four_poster", loc=(x_off, 0, 0))

    # 1. Slender Contemporary Black Metal Canopy Frame (35 x 35 mm hollow square profile, Height 2150 mm)
    p_size = 0.036
    c_w = 2.050
    c_d = 2.200
    c_h = 2.150

    # 4 Vertical Corner Posts
    post_locs = [
        ("fl", -c_w/2 + p_size/2, -c_d + p_size/2),
        ("fr",  c_w/2 - p_size/2, -c_d + p_size/2),
        ("rl", -c_w/2 + p_size/2, -p_size/2),
        ("rr",  c_w/2 - p_size/2, -p_size/2),
    ]
    for tag, px, py in post_locs:
        std.rbox(f"canopy_post_{tag}", (p_size, p_size, c_h), (px, py, c_h/2), mat=M["steel_canopy"], parent=root, bev=0.002)

    # Top Perimeter Canopy Tie Beams (at Z = 2.132 m)
    top_z = c_h - p_size/2
    # Front & Back top beams
    std.rbox("canopy_beam_front", (c_w - 2*p_size, p_size, p_size), (0, -c_d + p_size/2, top_z), mat=M["steel_canopy"], parent=root, bev=0.002)
    std.rbox("canopy_beam_back",  (c_w - 2*p_size, p_size, p_size), (0, -p_size/2, top_z), mat=M["steel_canopy"], parent=root, bev=0.002)
    # Left & Right top beams
    std.rbox("canopy_beam_left",  (p_size, c_d - 2*p_size, p_size), (-c_w/2 + p_size/2, -c_d/2, top_z), mat=M["steel_canopy"], parent=root, bev=0.002)
    std.rbox("canopy_beam_right", (p_size, c_d - 2*p_size, p_size), ( c_w/2 - p_size/2, -c_d/2, top_z), mat=M["steel_canopy"], parent=root, bev=0.002)

    # Rear Mid Cross-Rail for Hanging Leather Cushion (at Z = 1.050 m)
    std.rbox("canopy_head_rail", (c_w - 2*p_size, 0.025, 0.025), (0, -p_size/2, 1.050), mat=M["steel_canopy"], parent=root, bev=0.002)

    # 2. Padded Saddle Leather Headboard Cushion Hanging from Leather Straps
    # Main leather cushion (1600 x 100 x 520 mm, centered at Z = 0.720 m)
    std.rbox("leather_head_cushion", (1.600, 0.100, 0.520), (0, -0.065, 0.720), mat=M["leather_cognac"], parent=root, bev=0.030, seg=4)
    # 3 Stitched Saddle-Leather Hanging Straps wrapping over rail
    for sx in (-0.600, 0.000, 0.600):
        std.rbox(f"strap_{sx}", (0.045, 0.035, 0.280), (sx, -0.045, 0.960), mat=M["leather_cognac"], parent=root, bev=0.002)
        # Solid brass buckle detail
        std.rbox(f"buckle_{sx}", (0.052, 0.040, 0.016), (sx, -0.045, 0.920), mat=M["brass_sconce"], parent=root, bev=0.002)

    # 3. Steel Bed Platform Frame (Z = 0.280 m)
    # Perimeter lower rails
    std.rbox("lower_rail_left",  (p_size, c_d - 2*p_size, 0.080), (-c_w/2 + p_size/2, -c_d/2, 0.280), mat=M["steel_canopy"], parent=root, bev=0.002)
    std.rbox("lower_rail_right", (p_size, c_d - 2*p_size, 0.080), ( c_w/2 - p_size/2, -c_d/2, 0.280), mat=M["steel_canopy"], parent=root, bev=0.002)
    std.rbox("lower_rail_front", (c_w - 2*p_size, p_size, 0.080), (0, -c_d + p_size/2, 0.280), mat=M["steel_canopy"], parent=root, bev=0.002)

    # 4. Mattress & Modern Bedding (1820 x 2000 x 260 mm, Z = 0.280 to 0.540 m)
    std.rbox("canopy_mattress", (1.820, 2.000, 0.260), (0, -1.100, 0.410), mat=M["mattress_white"], parent=root, bev=0.030, seg=3)
    # Slate grey tailored duvet (Z = 0.540 to 0.600 m)
    std.rbox("canopy_duvet", (1.830, 1.480, 0.060), (0, -1.360, 0.570), mat=M["fabric_slate"], parent=root, bev=0.020, seg=3)
    std.rbox("canopy_duvet_cuff", (1.830, 0.250, 0.075), (0, -0.600, 0.575), mat=M["linen_white"], parent=root, bev=0.015, seg=3)

    # Pillows
    for px in (-0.480, 0.480):
        std.rbox(f"canopy_pillow_{px}", (0.720, 0.440, 0.140), (px, -0.300, 0.580), mat=M["linen_white"], parent=root, bev=0.030, seg=3,
                 rot=(math.radians(-15), 0, 0))

    # 5. Minimalist Cylindrical Pedestal Nightstands (Left & Right)
    for side, px in (("left", -1.320), ("right", 1.320)):
        # Pedestal base column (Ø320 mm x 480 mm high)
        cyl_axis(f"pedestal_base_{side}", 0.160, 0.480, (px, -0.320, 0.240), mat=M["steel_canopy"], parent=root, axis="Z", verts=28, bev=0.004)
        # Smoked tempered glass top disk (Ø340 mm x 12 mm thick)
        cyl_axis(f"pedestal_top_{side}", 0.170, 0.012, (px, -0.320, 0.486), mat=M["glass_smoked"], parent=root, axis="Z", verts=28, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building bed_set (3 variants)...")
    r_luxury = build_luxury_fluted_headboard(0.0, M)
    r_platform = build_minimalist_platform_bed(3.2, M)
    r_canopy = build_canopy_four_poster(6.4, M)
    roots = [r_luxury, r_platform, r_canopy]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total bed_set tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("bed_set", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED bed_set: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
