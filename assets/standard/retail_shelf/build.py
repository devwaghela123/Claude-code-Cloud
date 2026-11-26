"""AVITOR Standard Kit: retail_shelf (Tier 4 Salon / Spa / Gym pack, asset #38).
Commercial salon and spa retail product display shelving unit with integrated LED lighting.

Variants:
  - minimalist_brass: Brushed champagne brass tubular frame with 5 floating white micro-textured shelves,
                      recessed under-shelf 3000K warm LED light strips, lower storage credenza with push-to-open doors.
  - industrial_steel: Heavy matte black steel angle-iron framework with exposed hex bolts, 5 reclaimed dark oak
                      timber shelves with front retaining lip rails, and perforated blackened steel back panel.
  - luxury_backlit: Full-height fluted smoked glass backing, integrated warm 2700K perimeter halo back-glow,
                    polished mirror nickel framework, 5 tempered glass floating shelves, lower nickel plinth.

Real dimensions:
  - Overall envelope: ~1200 x 380 x 2100 mm (W x D x H).
  - Gamma & Bross / Takara Belmont / REM UK commercial salon retail shelving standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (shelves and displayed retail bottles face -Y).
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
    m_brass = std._principled("brass_champagne_retail", S("#C8A563"), rough=0.22, metal=1.0, noise=0.06)
    m_white_shelf = std._principled("white_micro_shelf", S("#F3F3F0"), rough=0.35, noise=0.03)
    m_steel_black = std._principled("steel_black_industrial", S("#1C1D1F"), rough=0.45, noise=0.06)
    m_reclaimed_oak = std._principled("reclaimed_dark_oak", S("#423223"), rough=0.55, noise=0.10, bump=0.06)
    m_perf_steel = std._principled("perf_steel_mesh", S("#28292B"), rough=0.40, metal=0.75, noise=0.08)
    m_nickel = std._principled("nickel_polished", S("#D0D3D6"), rough=0.10, metal=1.0, noise=0.02)
    m_glass_fluted = std._principled("glass_fluted_smoked", (0.85, 0.88, 0.90), rough=0.12, trans=0.88, ior=1.52, noise=0.08, bump=0.04)
    m_glass_shelf = std._principled("glass_shelf_clear", (0.95, 0.98, 0.98), rough=0.02, trans=0.92, ior=1.52)
    m_led_shelf = std._principled("led_shelf_warm", (1.0, 0.95, 0.88), rough=0.3, emis=(1.0, 0.94, 0.84), emis_s=12.0)
    m_led_halo = std._principled("led_halo_backlit", (1.0, 0.93, 0.82), rough=0.4, emis=(1.0, 0.92, 0.80), emis_s=14.0)
    # Retail cosmetic bottle materials
    m_amber_glass = std._principled("bottle_amber_glass", S("#B5651D"), rough=0.08, trans=0.85, ior=1.54)
    m_frosted_white = std._principled("bottle_frosted_white", S("#EAEAEA"), rough=0.25, trans=0.75, ior=1.49)
    m_matte_black_bottle = std._principled("bottle_matte_black", S("#161617"), rough=0.40)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_plastic_dark = std.M("black_plastic")

    return dict(
        brass=m_brass,
        white_shelf=m_white_shelf,
        steel_black=m_steel_black,
        reclaimed_oak=m_reclaimed_oak,
        perf_steel=m_perf_steel,
        nickel=m_nickel,
        glass_fluted=m_glass_fluted,
        glass_shelf=m_glass_shelf,
        led_shelf=m_led_shelf,
        led_halo=m_led_halo,
        amber_glass=m_amber_glass,
        frosted_white=m_frosted_white,
        matte_black_bottle=m_matte_black_bottle,
        chrome=m_chrome,
        stainless=m_stainless,
        plastic_dark=m_plastic_dark,
    )

def add_retail_bottles(root, M, y_pos, z_shelf, name_prefix):
    """Adds a stylish assortment of salon retail bottles along the shelf."""
    b_types = [
        (M["amber_glass"], M["brass"], 0.022, 0.080),       # Amber bottle + brass pump
        (M["frosted_white"], M["chrome"], 0.018, 0.065),     # Frosted white dropper
        (M["matte_black_bottle"], M["stainless"], 0.024, 0.090), # Matte black cylinder bottle
    ]
    # Place 3 groups of bottles across shelf
    for group_i, gx in enumerate((-0.320, 0.000, 0.320)):
        for bi, (m_body, m_cap, r_bot, h_bot) in enumerate(b_types):
            bx = gx - 0.060 + bi * 0.060
            cyl_axis(f"{name_prefix}_bot_{group_i}_{bi}", r_bot, h_bot, (bx, y_pos, z_shelf + h_bot / 2.0), m_body, root, axis="Z", verts=16, bev=0.001)
            # Pump collar / cap
            cyl_axis(f"{name_prefix}_cap_{group_i}_{bi}", r_bot * 0.45, 0.020, (bx, y_pos, z_shelf + h_bot + 0.010), m_cap, root, axis="Z", verts=12)

# ---------------------------------------------------------------- Variant 1: Minimalist Brass
def build_minimalist_brass(x_off, M):
    root = std.root("retail_shelf__minimalist_brass", loc=(x_off, 0, 0))

    # 1. Brushed Champagne Brass Tubular Framework
    # 1200 mm wide x 380 mm deep x 2100 mm tall
    w_outer = 1.200
    d_outer = 0.380
    h_outer = 2.100

    # 4 vertical tubular brass posts (Ø28 mm) at 4 outer corners
    posts_coords = [
        (-w_outer/2 + 0.020, -d_outer/2 + 0.020),
        ( w_outer/2 - 0.020, -d_outer/2 + 0.020),
        (-w_outer/2 + 0.020,  d_outer/2 - 0.020),
        ( w_outer/2 - 0.020,  d_outer/2 - 0.020),
    ]
    for pi, (px, py) in enumerate(posts_coords):
        cyl_axis(f"brass_post_{pi}", 0.014, h_outer - 0.020, (px, py, h_outer/2.0), M["brass"], root, axis="Z", verts=24, bev=0.002)
        # Floor leveler footpad
        cyl_axis(f"brass_leveler_{pi}", 0.020, 0.015, (px, py, 0.008), M["brass"], root, axis="Z", verts=16, bev=0.001)

    # Top & bottom horizontal tie rails
    for zr in (0.470, h_outer - 0.015):
        std.rbox(f"tie_front_{zr}", (w_outer - 0.040, 0.025, 0.025), (0, -d_outer/2 + 0.020, zr), mat=M["brass"], parent=root, bev=0.002)
        std.rbox(f"tie_back_{zr}",  (w_outer - 0.040, 0.025, 0.025), (0,  d_outer/2 - 0.020, zr), mat=M["brass"], parent=root, bev=0.002)
        std.rbox(f"tie_left_{zr}",  (0.025, d_outer - 0.040, 0.025), (-w_outer/2 + 0.020, 0, zr), mat=M["brass"], parent=root, bev=0.002)
        std.rbox(f"tie_right_{zr}", (0.025, d_outer - 0.040, 0.025), ( w_outer/2 - 0.020, 0, zr), mat=M["brass"], parent=root, bev=0.002)

    # 2. Lower Storage Credenza Cabinet (Z = 0.040 to 0.460 m)
    # 1150 x 360 x 420 mm closed storage with 2 flush push-to-open doors
    std.rbox("credenza_carcase", (1.140, 0.350, 0.410), (0, 0, 0.250), mat=M["white_shelf"], parent=root, bev=0.004)
    # Left and right door fronts
    for di, dx in enumerate((-0.280, 0.280)):
        std.rbox(f"credenza_door_{di}", (0.550, 0.015, 0.390), (dx, -0.178, 0.250), mat=M["white_shelf"], parent=root, bev=0.002)
        # Recessed shadow reveal finger gap
        std.rbox(f"door_reveal_{di}", (0.004, 0.018, 0.390), (0, -0.178, 0.250), mat=M["brass"], parent=root)

    # 3. Four Floating White Micro-Textured Shelves with Integrated Under-Shelf LED Strips
    shelf_heights = [0.850, 1.200, 1.550, 1.900]
    for si, sz in enumerate(shelf_heights):
        # White shelf slab (1140 x 340 x 28 mm)
        std.rbox(f"white_shelf_{si}", (1.140, 0.340, 0.028), (0, 0, sz), mat=M["white_shelf"], parent=root, bev=0.003)
        # Recessed under-shelf warm LED lighting channel (along front underside)
        std.rbox(f"shelf_led_{si}", (1.100, 0.010, 0.006), (0, -0.155, sz - 0.017), mat=M["led_shelf"], parent=root)
        # Brass side support lugs
        for sx in (-0.570, 0.570):
            std.rbox(f"shelf_lug_{si}_{sx}", (0.020, 0.040, 0.015), (sx, 0, sz), mat=M["brass"], parent=root, bev=0.001)

        # Place retail bottles on intermediate shelves
        if si < 3:
            add_retail_bottles(root, M, 0.000, sz + 0.014, f"brass_shelf_{si}")

    # Power supply departure port
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.500, 0.150, 0.080)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Variant 2: Industrial Steel
def build_industrial_steel(x_off, M):
    root = std.root("retail_shelf__industrial_steel", loc=(x_off, 0, 0))

    w_outer = 1.200
    d_outer = 0.380
    h_outer = 2.100

    # 1. Matte Black Steel Angle-Iron Framework
    # 4 corner angle-iron uprights (35 x 35 x 4 mm)
    for pi, (px, py) in enumerate([(-w_outer/2 + 0.018, -d_outer/2 + 0.018),
                                  ( w_outer/2 - 0.018, -d_outer/2 + 0.018),
                                  (-w_outer/2 + 0.018,  d_outer/2 - 0.018),
                                  ( w_outer/2 - 0.018,  d_outer/2 - 0.018)]):
        std.rbox(f"angle_upright_{pi}", (0.035, 0.035, h_outer), (px, py, h_outer/2.0), mat=M["steel_black"], parent=root, bev=0.002)
        # Exposed industrial hex bolts along uprights
        for bz in (0.150, 0.550, 0.950, 1.350, 1.750, 2.050):
            cyl_axis(f"bolt_{pi}_{bz}", 0.006, 0.006, (px, py - 0.018 * (1 if py < 0 else -1), bz), M["stainless"], root, axis="Y", verts=8)

    # 2. Perforated Blackened Steel Back Panel (Rear mesh backing, Y = d_outer/2 - 0.010 m)
    std.rbox("perf_steel_back_panel", (1.140, 0.006, 1.950), (0, d_outer/2 - 0.015, 1.050), mat=M["perf_steel"], parent=root, bev=0.001)

    # 3. Five Solid Reclaimed Dark Oak Timber Shelves with Steel Retaining Lip
    shelf_heights = [0.150, 0.550, 0.950, 1.350, 1.750]
    for si, sz in enumerate(shelf_heights):
        # Solid timber shelf (1140 x 350 x 32 mm)
        std.rbox(f"oak_shelf_{si}", (1.140, 0.350, 0.032), (0, 0, sz), mat=M["reclaimed_oak"], parent=root, bev=0.004)
        # Front steel retaining lip rail (prevents product fall)
        cyl_axis(f"lip_rail_{si}", 0.006, 1.120, (0, -d_outer/2 + 0.025, sz + 0.035), M["steel_black"], root, axis="X", verts=16, bev=0.001)

        # Populate with retail bottles
        add_retail_bottles(root, M, 0.000, sz + 0.016, f"indu_shelf_{si}")

    # Top cross tie angle
    std.rbox("top_cross_angle", (w_outer - 0.030, 0.035, 0.035), (0, -d_outer/2 + 0.018, h_outer - 0.018), mat=M["steel_black"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 3: Luxury Backlit
def build_luxury_backlit(x_off, M):
    root = std.root("retail_shelf__luxury_backlit", loc=(x_off, 0, 0))

    w_outer = 1.200
    d_outer = 0.380
    h_outer = 2.100

    # 1. Polished Mirror Nickel Framework
    # Outer frame: 25 x 25 mm polished nickel box profile
    for pi, (px, py) in enumerate([(-w_outer/2 + 0.015, -d_outer/2 + 0.015),
                                  ( w_outer/2 - 0.015, -d_outer/2 + 0.015),
                                  (-w_outer/2 + 0.015,  d_outer/2 - 0.015),
                                  ( w_outer/2 - 0.015,  d_outer/2 - 0.015)]):
        std.rbox(f"nickel_post_{pi}", (0.025, 0.025, h_outer), (px, py, h_outer/2.0), mat=M["nickel"], parent=root, bev=0.002)

    # Polished nickel floor plinth base (Z = 0.000 to 0.040 m)
    std.rbox("nickel_base_plinth", (w_outer, d_outer, 0.040), (0, 0, 0.020), mat=M["nickel"], parent=root, bev=0.003)

    # 2. Full-Height Fluted Smoked Glass Backing Panel
    # 1150 mm wide x 12 mm thick x 2020 mm tall (Z = 0.050 to 2.070 m, Y = d_outer/2 - 0.020 m)
    std.rbox("fluted_glass_backing", (1.150, 0.012, 2.020), (0, d_outer/2 - 0.025, 1.060), mat=M["glass_fluted"], parent=root, bev=0.002)

    # 3. Continuous Warm 2700K Perimeter Halo Glow Channel
    # Traces the rear perimeter of the glass backing to create a dramatic luminous halo
    # Left & right halo strips
    std.rbox("halo_led_left",  (0.010, 0.008, 1.980), (-w_outer/2 + 0.035, d_outer/2 - 0.015, 1.060), mat=M["led_halo"], parent=root)
    std.rbox("halo_led_right", (0.010, 0.008, 1.980), ( w_outer/2 - 0.035, d_outer/2 - 0.015, 1.060), mat=M["led_halo"], parent=root)
    # Top & bottom halo strips
    std.rbox("halo_led_top",    (1.100, 0.008, 0.010), (0, d_outer/2 - 0.015, 2.050), mat=M["led_halo"], parent=root)
    std.rbox("halo_led_bottom", (1.100, 0.008, 0.010), (0, d_outer/2 - 0.015, 0.070), mat=M["led_halo"], parent=root)

    # 4. Five Floating Tempered Glass Shelves
    shelf_heights = [0.350, 0.750, 1.150, 1.550, 1.950]
    for si, sz in enumerate(shelf_heights):
        # 10 mm tempered glass shelf (1140 x 340 x 10 mm)
        std.rbox(f"glass_shelf_{si}", (1.140, 0.340, 0.010), (0, 0, sz), mat=M["glass_shelf"], parent=root, bev=0.001)
        # Polished nickel clamping brackets
        for sx in (-0.570, 0.570):
            std.rbox(f"nickel_bracket_{si}_{sx}", (0.024, 0.080, 0.018), (sx, 0, sz), mat=M["nickel"], parent=root, bev=0.001)

        # Populate with retail bottles
        add_retail_bottles(root, M, 0.000, sz + 0.005, f"lux_shelf_{si}")

    # Power port
    p_pwr = bpy.data.objects.new("PORT_power_1", None)
    p_pwr.empty_display_type = "PLAIN_AXES"
    p_pwr.location = (0.500, 0.150, 0.080)
    std._link(p_pwr, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building retail_shelf (3 variants)...")
    r_brass = build_minimalist_brass(0.0, M)
    r_steel = build_industrial_steel(1.4, M)
    r_lux   = build_luxury_backlit(2.8, M)
    roots = [r_brass, r_steel, r_lux]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total retail_shelf tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("retail_shelf", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.88)
    elapsed = time.time() - t0
    print(f"FINISHED retail_shelf: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
