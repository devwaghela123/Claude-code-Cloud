"""AVITOR Standard Kit: bath_vanity (Film 01 Residential Support pack, asset #73).
Architectural Residential Bathroom Vanities & Basins.

Variants:
  - floating_double_basin: 1800 x 520 x 480 mm wall-hung floating vanity in smoked eucalyptus wood with dual integrated
                           white Corian washbasins, wall-mounted matte black spout and knurled mixer handles, and full-width
                           LED halo backlit arched mirror.
  - monolithic_terrazzo_single: 1000 x 500 x 850 mm floor-standing custom terrazzo vanity block with integrated ramp basin,
                                brushed brass wall mixer, open lower timber slatted shelf, and circular backlit mirror.
  - powder_room_compact: 700 x 420 x 500 mm floating micro-cement vanity with fluted ceramic vessel sink, tall deck-mounted
                         gunmetal faucet, and vertical pill-shaped mirror.

Real dimensions:
  - floating_double_basin: 1800 x 520 x 1950 mm total (countertop H: 880 mm, mirror top: 1950 mm).
  - monolithic_terrazzo_single: 1000 x 500 x 1900 mm total (countertop H: 850 mm, mirror top: 1900 mm).
  - powder_room_compact: 700 x 420 x 1900 mm total (countertop H: 750 mm, vessel rim H: 880 mm, mirror top: 1900 mm).
  - Standards: ASME A112.19.2 (Ceramic Plumbing Fixtures), ADA / residential bathroom clearances, EN 14688.

Origin: (0, 0, 0) at floor level against back wall (wall at Y = 0, vanity extends into -Y, front faces -Y).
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
    # Materials for Floating Double Basin
    m_smoked_eucalyptus = std._principled("wood_smoked_eucalyptus", S("#2C221B"), rough=0.38, coat=0.3, noise=0.07)
    m_corian_white = std._principled("solid_surface_corian_white", S("#F2F1ED"), rough=0.22, coat=0.5, noise=0.03)
    m_matte_black = std._principled("faucet_matte_black", S("#191A1C"), rough=0.45, metal=0.85, noise=0.03)
    m_mirror_glass = std._principled("mirror_glass_reflective", S("#F0F3F5"), rough=0.01, metal=1.0, coat=1.0, noise=0.0)
    m_halo_led = std._principled("led_mirror_halo_warm", S("#FFE6C0"), rough=0.5, emis=S("#FFE6C0"), emis_s=10.0, noise=0.0)

    # Materials for Terrazzo Monolith
    m_terrazzo_warm = std._principled("terrazzo_aggregate_warm", S("#DDD6C8"), rough=0.32, coat=0.35, noise=0.10, bump=0.04)
    m_brass_faucet = std._principled("brass_faucet_brushed", S("#CCA452"), rough=0.22, metal=1.0, noise=0.03)
    m_oak_slat = std._principled("wood_oak_natural", S("#C8AE89"), rough=0.45, noise=0.06)
    m_towel_cotton = std._principled("fabric_towel_white", S("#F4F4F2"), rough=0.75, sheen=0.3, noise=0.08)

    # Materials for Powder Room Compact
    m_microcement = std._principled("microcement_bone_neutral", S("#DBD6CC"), rough=0.55, noise=0.08, bump=0.06)
    m_fluted_ceramic = std._principled("ceramic_vessel_fluted", S("#F0EEEA"), rough=0.15, coat=0.75, noise=0.04)
    m_gunmetal = std._principled("gunmetal_faucet_pvd", S("#32353A"), rough=0.24, metal=1.0, noise=0.03)

    return dict(
        smoked_eucalyptus=m_smoked_eucalyptus,
        corian_white=m_corian_white,
        matte_black=m_matte_black,
        mirror_glass=m_mirror_glass,
        halo_led=m_halo_led,
        terrazzo_warm=m_terrazzo_warm,
        brass_faucet=m_brass_faucet,
        oak_slat=m_oak_slat,
        towel_cotton=m_towel_cotton,
        microcement=m_microcement,
        fluted_ceramic=m_fluted_ceramic,
        gunmetal=m_gunmetal,
    )

# ---------------------------------------------------------------- Variant 1: Floating Double Basin
def build_floating_double_basin(x_off, M):
    """1800 x 520 x 480 mm wall-hung floating vanity with dual Corian basins and arched backlit mirror."""
    root = std.root("bath_vanity__floating_double_basin", loc=(x_off, 0, 0))

    # 1. Wall-Hung Timber Vanity Carcass (Floating Z = 0.400 to 0.860 m, Depth 500 mm, Y = 0 to -0.500 m)
    std.rbox("vanity_wood_carcass", (1.800, 0.500, 0.460), (0, -0.250, 0.630), mat=M["smoked_eucalyptus"], parent=root, bev=0.004)

    # 4 Soft-Close Drawer Fronts (2 upper, 2 lower) with 45° mitred finger pull
    for col, cx in enumerate((-0.455, 0.455)):
        for row, rz in enumerate((0.515, 0.745)):
            std.rbox(f"drawer_face_{col}_{row}", (0.880, 0.020, 0.215), (cx, -0.510, rz), mat=M["smoked_eucalyptus"], parent=root, bev=0.003)
            # Subtle dark reveal shadow line
            std.rbox(f"drawer_shadow_{col}_{row}", (0.880, 0.015, 0.008), (cx, -0.505, rz + 0.108), mat=M["matte_black"], parent=root)

    # 2. Seamless White Corian Top with Dual Integrated Basins (1800 x 520 x 20 mm, Z = 0.860 to 0.880 m)
    std.rbox("corian_countertop", (1.800, 0.520, 0.020), (0, -0.260, 0.870), mat=M["corian_white"], parent=root, bev=0.003)

    # Dual undermount basins (520 x 360 x 130 mm deep at X = -0.450 and +0.450 m)
    for bi, bx in enumerate((-0.450, 0.450)):
        # Basin cavity
        std.rbox(f"corian_basin_{bi}", (0.520, 0.360, 0.130), (bx, -0.270, 0.795), mat=M["corian_white"], parent=root, bev=0.020, seg=3)
        # Flush Corian linear slotted drain cover
        std.rbox(f"corian_drain_cover_{bi}", (0.160, 0.060, 0.008), (bx, -0.270, 0.734), mat=M["corian_white"], parent=root, bev=0.002)

        # 3. Wall-Mounted Matte Black Spout & Knurled Handles (Mounted on wall at Y = -0.010 m, Z = 1.040 m)
        # Horizontal spout (Ø22 mm, length 200 mm projecting forward)
        cyl_axis(f"spout_{bi}", 0.011, 0.200, (bx, -0.100, 1.040), mat=M["matte_black"], parent=root, axis="Y", verts=16, bev=0.002)
        cyl_axis(f"spout_escutcheon_{bi}", 0.032, 0.010, (bx, -0.005, 1.040), mat=M["matte_black"], parent=root, axis="Y", verts=20)
        # Dual knurled cylindrical mixer knobs (left hot, right cold)
        for hi, hx in enumerate((-0.100, 0.100)):
            cyl_axis(f"handle_{bi}_{hi}", 0.024, 0.045, (bx + hx, -0.025, 1.040), mat=M["matte_black"], parent=root, axis="Y", verts=24, bev=0.002)

    # 4. Full-Width Halo Backlit Arched Mirror (1700 x 950 x 30 mm, mounted at Z = 1.050 to 2.000 m)
    # LED halo backing glow plane
    std.rbox("mirror_led_halo", (1.720, 0.012, 0.960), (0, -0.010, 1.520), mat=M["halo_led"], parent=root, bev=0.025)
    # Beveled arched glass mirror plate
    std.rbox("arched_mirror_glass", (1.700, 0.010, 0.940), (0, -0.020, 1.520), mat=M["mirror_glass"], parent=root, bev=0.020, seg=3)
    # Matte black aluminum perimeter border frame
    std.rbox("mirror_frame_rim", (1.704, 0.014, 0.944), (0, -0.020, 1.520), mat=M["matte_black"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: Monolithic Terrazzo Single
def build_monolithic_terrazzo_single(x_off, M):
    """1000 x 500 x 850 mm floor-standing terrazzo vanity block with ramp basin and circular backlit mirror."""
    root = std.root("bath_vanity__monolithic_terrazzo_single", loc=(x_off, 0, 0))

    # 1. Floor-Standing Terrazzo Vanity Block (1000 x 500 x 850 mm, Z = 0 to 0.850 m)
    # Main upper vanity block (Z = 0.450 to 0.850 m)
    std.rbox("terrazzo_upper_body", (1.000, 0.500, 0.400), (0, -0.250, 0.650), mat=M["terrazzo_warm"], parent=root, bev=0.012, seg=3)

    # Integrated Ramp Basin (700 x 380 mm sloping down from front Z = 0.840 m to rear slot drain Z = 0.720 m)
    # Sloping ramp slab
    rot_ramp = (math.radians(14), 0, 0)
    std.rbox("basin_ramp_surface", (0.700, 0.360, 0.015), (0, -0.270, 0.780), mat=M["terrazzo_warm"], parent=root, bev=0.004, rot=rot_ramp)
    # Concealed linear slot drain cutout at rear
    std.rbox("basin_slot_drain", (0.700, 0.030, 0.040), (0, -0.110, 0.720), mat=M["matte_black"], parent=root)

    # Terrazzo side support legs / monolithic cheeks (Left & Right, Z = 0 to 0.450 m)
    for side, lx in (("left", -0.460), ("right", 0.460)):
        std.rbox(f"terrazzo_leg_{side}", (0.080, 0.500, 0.450), (lx, -0.250, 0.225), mat=M["terrazzo_warm"], parent=root, bev=0.008, seg=3)

    # 2. Open Lower Solid Oak Slatted Shelf (Z = 0.180 to 0.210 m)
    # 7 Natural Oak Slats running along X
    for si, sy in enumerate(range(7)):
        py = -0.440 + si * 0.063
        std.rbox(f"oak_slat_{si}", (0.840, 0.045, 0.020), (0, py, 0.190), mat=M["oak_slat"], parent=root, bev=0.003)

    # Folded Luxury White Spa Towels Stack on Shelf
    for ti in range(3):
        std.rbox(f"spa_towel_{ti}", (0.320, 0.360, 0.045), (0.180, -0.250, 0.225 + ti * 0.042), mat=M["towel_cotton"], parent=root, bev=0.012, seg=3)

    # 3. Brushed Brass Wall-Mounted Spout & Mixer
    cyl_axis("brass_spout", 0.012, 0.220, (0, -0.110, 1.020), mat=M["brass_faucet"], parent=root, axis="Y", verts=16, bev=0.002)
    cyl_axis("brass_spout_plate", 0.035, 0.010, (0, -0.005, 1.020), mat=M["brass_faucet"], parent=root, axis="Y", verts=20)
    # Single-lever joystick mixer
    cyl_axis("brass_joystick", 0.018, 0.065, (0.140, -0.035, 1.020), mat=M["brass_faucet"], parent=root, axis="Y", verts=20, bev=0.002)

    # 4. Circular Backlit Mirror (Ø800 mm, centered at Z = 1.480 m)
    # Backlit LED disc
    cyl_axis("round_mirror_led", 0.410, 0.015, (0, -0.010, 1.480), mat=M["halo_led"], parent=root, axis="Y", verts=36)
    # Front mirror glass disc
    cyl_axis("round_mirror_glass", 0.400, 0.008, (0, -0.022, 1.480), mat=M["mirror_glass"], parent=root, axis="Y", verts=40, bev=0.002)
    # Brushed brass slimline rim
    std.torus("round_mirror_rim", 0.400, 0.006, (0, -0.022, 1.480), mat=M["brass_faucet"], parent=root, rot=(math.pi/2, 0, 0), major=48, minor=12)

    return root

# ---------------------------------------------------------------- Variant 3: Powder Room Compact
def build_powder_room_compact(x_off, M):
    """700 x 420 x 500 mm floating micro-cement vanity with fluted ceramic vessel sink & pill mirror."""
    root = std.root("bath_vanity__powder_room_compact", loc=(x_off, 0, 0))

    # 1. Floating Micro-Cement Vanity Block (700 x 420 x 360 mm, Z = 0.420 to 0.780 m)
    std.rbox("microcement_floating_block", (0.700, 0.420, 0.360), (0, -0.210, 0.600), mat=M["microcement"], parent=root, bev=0.008, seg=3)

    # Lower open storage niche cutout in micro-cement (width 580 mm, height 180 mm, depth 360 mm)
    std.rbox("microcement_open_niche", (0.580, 0.360, 0.180), (0, -0.230, 0.530), mat=M["microcement"], parent=root, bev=0.004)
    # Rolled guest hand towel in niche
    cyl_axis("guest_towel", 0.045, 0.280, (-0.160, -0.230, 0.530), mat=M["towel_cotton"], parent=root, axis="X", verts=20, bev=0.010)

    # 2. Fluted Ceramic Vessel Sink (Ø360 mm, Height 140 mm, sitting on deck at Z = 0.780 to 0.920 m)
    # Vessel sink body (cone with rounded interior)
    bm_vessel = bmesh.new()
    bmesh.ops.create_cone(bm_vessel, cap_ends=True, cap_tris=False, segments=36, radius1=0.170, radius2=0.180, depth=0.140)
    ob_ves = std._mesh_obj("ceramic_vessel_sink", bm_vessel, M["fluted_ceramic"], root)
    ob_ves.location = (0, -0.220, 0.850)
    std.bevel(ob_ves, 0.005, 3)

    # 24 vertical exterior flutes on vessel perimeter
    for fi in range(24):
        th = 2 * math.pi * fi / 24
        vx = 0.176 * math.cos(th)
        vy = -0.220 + 0.176 * math.sin(th)
        cyl_axis(f"vessel_flute_{fi}", 0.004, 0.136, (vx, vy, 0.850), mat=M["fluted_ceramic"], parent=root, axis="Z", verts=8)

    # Chrome pop-up drain plug in vessel centre
    cyl_axis("vessel_drain_plug", 0.035, 0.005, (0, -0.220, 0.790), mat=M["gunmetal"], parent=root, axis="Z", verts=20)

    # 3. Tall Deck-Mounted Gunmetal Mixer Faucet (Mounted to the right of basin at X = 0.240 m, Y = -0.220 m)
    cyl_axis("gunmetal_faucet_body", 0.018, 0.310, (0.240, -0.220, 0.935), mat=M["gunmetal"], parent=root, axis="Z", verts=24, bev=0.002)
    # Curved horizontal spout reaching over vessel rim
    std.rbox("gunmetal_spout_arm", (0.160, 0.016, 0.016), (0.150, -0.220, 1.080), mat=M["gunmetal"], parent=root, bev=0.002)
    cyl_axis("gunmetal_lever", 0.006, 0.070, (0.240, -0.220, 1.095), mat=M["gunmetal"], parent=root, axis="Z", verts=12)

    # 4. Vertical Pill-Shaped / Stadium Backlit Mirror (500 x 950 x 25 mm, centered at Z = 1.480 m)
    # Stadium shape: rectangular center + semi-circular ends
    std.rbox("pill_mirror_center", (0.480, 0.010, 0.500), (0, -0.015, 1.480), mat=M["mirror_glass"], parent=root, bev=0.004)
    cyl_axis("pill_mirror_top",    0.240, 0.010, (0, -0.015, 1.730), mat=M["mirror_glass"], parent=root, axis="Y", verts=36, bev=0.002)
    cyl_axis("pill_mirror_bottom", 0.240, 0.010, (0, -0.015, 1.230), mat=M["mirror_glass"], parent=root, axis="Y", verts=36, bev=0.002)

    # Backlit warm LED glow halo behind mirror
    std.rbox("pill_led_halo", (0.500, 0.012, 0.520), (0, -0.008, 1.480), mat=M["halo_led"], parent=root)
    cyl_axis("pill_led_top",    0.250, 0.012, (0, -0.008, 1.730), mat=M["halo_led"], parent=root, axis="Y", verts=28)
    cyl_axis("pill_led_bottom", 0.250, 0.012, (0, -0.008, 1.230), mat=M["halo_led"], parent=root, axis="Y", verts=28)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building bath_vanity (3 variants)...")
    r_double = build_floating_double_basin(0.0, M)
    r_terrazzo = build_monolithic_terrazzo_single(2.6, M)
    r_powder = build_powder_room_compact(4.8, M)
    roots = [r_double, r_terrazzo, r_powder]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total bath_vanity tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("bath_vanity", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED bath_vanity: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
