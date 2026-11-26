"""AVITOR Standard Kit: restaurant_dining_set (Dining & Hospitality pack, asset #55).
Commercial restaurant dining table + 4 chairs.

Variants:
  - bistro_marble_brass: Round Ø1000 mm Calacatta gold marble top with cast brass bullnose rim, ornate 4-claw
                         cast-iron pedestal base, accompanied by 4 Parisian woven cane/rattan bentwood bistro chairs.
  - scandinavian_oak: Solid white oak rectangular dining table (1400 x 850 x 750 mm) with chamfered undercut profile
                      and sculpted trestle legs, accompanied by 4 Scandinavian oak and oatmeal bouclé dining chairs.
  - industrial_leather_steel: 1000 x 1000 mm reclaimed walnut plank top on blackened steel I-beam X-base pedestal,
                              accompanied by 4 distressed saddle-leather bucket chairs on matte black steel legs.

Real dimensions:
  - bistro_marble_brass: Table Ø1000 x 755 mm; Chairs 480 x 510 x 820 mm (seat H 450 mm).
  - scandinavian_oak: Table 1400 x 850 x 750 mm; Chairs 500 x 530 x 800 mm (seat H 450 mm).
  - industrial_leather_steel: Table 1000 x 1000 x 755 mm; Chairs 520 x 540 x 810 mm (seat H 450 mm).
  - Standards: BIFMA X5.5 (Desk & Table Products), BIFMA X5.1 / X5.4 (Commercial Seating), contract hospitality grade.

Origin: (0, 0, 0) at table floor centre. Front faces -Y.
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
    # Bistro
    m_marble_calacatta = std._principled("marble_calacatta_gold", S("#ECE8E0"), rough=0.10, coat=0.85, noise=0.08)
    m_brass_bistro = std._principled("brass_bistro_bullnose", S("#CCA452"), rough=0.22, metal=1.0, noise=0.04)
    m_cast_iron = std._principled("cast_iron_pedestal", S("#222325"), rough=0.65, noise=0.10, bump=0.08)
    m_beech_dark = std._principled("beech_bentwood_dark", S("#382318"), rough=0.40, noise=0.06)
    m_cane_rattan = std._principled("cane_rattan_woven", S("#C8A870"), rough=0.68, noise=0.12, bump=0.15)

    # Scandinavian
    m_white_oak = std._principled("wood_white_oak_solid", S("#C4A982"), rough=0.45, noise=0.08)
    m_boucle_oatmeal = std._principled("fabric_boucle_oatmeal", S("#DDD6C8"), rough=0.75, sheen=0.4, noise=0.10)

    # Industrial
    m_walnut_slab = std._principled("wood_walnut_reclaimed", S("#4E3424"), rough=0.38, noise=0.08)
    m_steel_black = std._principled("steel_blackened_ibeam", S("#1C1E20"), rough=0.48, metal=0.75, noise=0.06)
    m_leather_saddle = std._principled("leather_saddle_cognac", S("#8E4D26"), rough=0.42, noise=0.06, bump=0.05)
    m_brass_cap = std._principled("brass_hardware_accents", S("#C49E48"), rough=0.25, metal=1.0)

    return dict(
        marble_calacatta=m_marble_calacatta,
        brass_bistro=m_brass_bistro,
        cast_iron=m_cast_iron,
        beech_dark=m_beech_dark,
        cane_rattan=m_cane_rattan,
        white_oak=m_white_oak,
        boucle_oatmeal=m_boucle_oatmeal,
        walnut_slab=m_walnut_slab,
        steel_black=m_steel_black,
        leather_saddle=m_leather_saddle,
        brass_cap=m_brass_cap,
    )

# ---------------------------------------------------------------- Variant 1: Bistro Marble & Brass
def build_bistro_chair(name, loc, rot_z, M, parent):
    """Classic Parisian bentwood bistro chair with woven cane seat & back."""
    cp = bpy.data.objects.new(name, None)
    cp.empty_display_type = "PLAIN_AXES"; cp.location = loc; cp.rotation_euler = (0, 0, rot_z)
    std._link(cp, parent)

    # 4 Bentwood Legs (Seat H 450 mm, tapered beechwood Ø26 to Ø20 mm)
    for lx, ly in ((-0.180, -0.180), (0.180, -0.180), (-0.160, 0.160), (0.160, 0.160)):
        cyl_axis(f"{name}_leg_{lx}_{ly}", 0.013, 0.430, (lx, ly, 0.225), mat=M["beech_dark"], parent=cp, axis="Z", verts=16, bev=0.002)
        # Brass ferrule foot cap
        cyl_axis(f"{name}_ferrule_{lx}_{ly}", 0.014, 0.035, (lx, ly, 0.025), mat=M["brass_bistro"], parent=cp, axis="Z", verts=16)

    # Bentwood leg reinforcement hoop ring (Ø320 mm at Z = 0.180 m)
    std.torus(f"{name}_leg_hoop", 0.160, 0.010, (0, 0, 0.180), mat=M["beech_dark"], parent=cp, major=28, minor=8)

    # Bentwood Circular Seat Frame (Ø420 x 30 mm at Z = 0.440 m)
    std.torus(f"{name}_seat_rim", 0.200, 0.016, (0, 0, 0.440), mat=M["beech_dark"], parent=cp, major=32, minor=8)
    # Woven French Chevron Cane Rattan Seat Panel
    cyl_axis(f"{name}_cane_seat", 0.190, 0.012, (0, 0, 0.442), mat=M["cane_rattan"], parent=cp, axis="Z", verts=32)

    # Continuous Bentwood Backrest Hoop (Steamed beech loop rising to Z = 0.820 m)
    # 2 vertical rear uprights
    for ux in (-0.160, 0.160):
        cyl_axis(f"{name}_back_post_{ux}", 0.014, 0.380, (ux, 0.160, 0.630), mat=M["beech_dark"], parent=cp, axis="Z", verts=16)
    # Top curved crest rail
    std.rbox(f"{name}_crest_rail", (0.360, 0.028, 0.060), (0, 0.160, 0.810), mat=M["beech_dark"], parent=cp, bev=0.008)
    # Inner Woven Cane Backrest Oval Panel
    std.rbox(f"{name}_cane_back", (0.280, 0.012, 0.240), (0, 0.160, 0.660), mat=M["cane_rattan"], parent=cp, bev=0.006)

    return cp

def build_bistro_marble_brass(x_off, M):
    root = std.root("restaurant_dining_set__bistro_marble_brass", loc=(x_off, 0, 0))

    # 1. Cast Iron Ornate Pedestal Base (Z = 0.0 to 0.725 m)
    # 4-Claw Ornate Foot Base (Ø650 mm spread)
    for ci in range(4):
        cang = ci * (math.pi / 2.0)
        cx = 0.220 * math.cos(cang)
        cy = 0.220 * math.sin(cang)
        std.rbox(f"cast_claw_{ci}", (0.090, 0.240, 0.045), (cx, cy, 0.025), mat=M["cast_iron"], parent=root,
                 rot=(0, 0, cang + math.pi/2), bev=0.006)
        # Brass leveling glide at tip
        cyl_axis(f"claw_glide_{ci}", 0.018, 0.015, (0.320 * math.cos(cang), 0.320 * math.sin(cang), 0.012),
                 mat=M["brass_bistro"], parent=root, axis="Z", verts=12)

    # Cast Iron Base Collar Rings
    cyl_axis("pedestal_base_flange", 0.150, 0.040, (0, 0, 0.050), mat=M["cast_iron"], parent=root, axis="Z", verts=32, bev=0.008)
    std.torus("pedestal_torus_ring1", 0.120, 0.018, (0, 0, 0.080), mat=M["cast_iron"], parent=root, major=32, minor=8)

    # Fluted Central Column (Ø80 to Ø65 mm tapered column)
    cyl_axis("pedestal_central_column", 0.045, 0.540, (0, 0, 0.380), mat=M["cast_iron"], parent=root, axis="Z", verts=32, bev=0.004)
    # Upper Cast Iron Spider Mounting Bracket
    std.torus("pedestal_top_collar", 0.065, 0.014, (0, 0, 0.670), mat=M["cast_iron"], parent=root, major=24, minor=8)
    for si in range(4):
        sang = si * (math.pi / 2.0)
        std.rbox(f"spider_arm_{si}", (0.040, 0.220, 0.020), (0.120 * math.cos(sang), 0.120 * math.sin(sang), 0.710),
                 mat=M["cast_iron"], parent=root, rot=(0, 0, sang + math.pi/2), bev=0.003)

    # 2. Polished Calacatta Gold Marble Table Top (Ø1000 mm x 28 mm thick, Z = 0.725 to 0.755 m)
    cyl_axis("marble_table_top", 0.496, 0.028, (0, 0, 0.738), mat=M["marble_calacatta"], parent=root, axis="Z", verts=48, bev=0.003)
    # Heavy Cast Brass Bullnose Edge Band Rim (Ø1004 mm outer, height 32 mm)
    std.torus("brass_bullnose_rim", 0.500, 0.010, (0, 0, 0.738), mat=M["brass_bistro"], parent=root, major=48, minor=8)

    # 3. 4 Parisian Woven Cane Bentwood Bistro Chairs Arranged Around Table (Tucked radius R = 0.620 m)
    # Slightly rotated for natural authentic dining presentation
    chair_configs = [
        ("front", (0.020, -0.620, 0.0), math.radians(6)),
        ("rear",  (-0.020,  0.620, 0.0), math.radians(184)),
        ("left",  (-0.620, -0.010, 0.0), math.radians(-86)),
        ("right", ( 0.620,  0.010, 0.0), math.radians(94)),
    ]
    for cname, cloc, crot in chair_configs:
        build_bistro_chair(f"bistro_chair_{cname}", cloc, crot, M, root)

    return root

# ---------------------------------------------------------------- Variant 2: Scandinavian Oak
def build_scandinavian_chair(name, loc, rot_z, M, parent):
    """Sculptured white oak dining chair with tailored oatmeal bouclé upholstered seat."""
    cp = bpy.data.objects.new(name, None)
    cp.empty_display_type = "PLAIN_AXES"; cp.location = loc; cp.rotation_euler = (0, 0, rot_z)
    std._link(cp, parent)

    # 4 Sculpted Tapered Turned Oak Legs (Seat H 450 mm)
    for lx, ly in ((-0.210, -0.210), (0.210, -0.210), (-0.180, 0.180), (0.180, 0.180)):
        cyl_axis(f"{name}_leg_{lx}_{ly}", 0.016, 0.430, (lx, ly, 0.220), mat=M["white_oak"], parent=cp, axis="Z", verts=16, bev=0.002)

    # Oak Seat Apron Frame (460 x 460 x 40 mm)
    std.rbox(f"{name}_seat_apron", (0.440, 0.440, 0.040), (0, 0, 0.420), mat=M["white_oak"], parent=cp, bev=0.006)
    # Tailored Bouclé Upholstered Seat Cushion (460 x 460 x 50 mm, soft crowned comfort profile)
    std.rbox(f"{name}_boucle_cushion", (0.450, 0.450, 0.055), (0, 0, 0.465), mat=M["boucle_oatmeal"], parent=cp, bev=0.018, seg=3)

    # Sculpted Steam-Bent Oak Curved Backrest Uprights & Lumbar Crest
    for bx in (-0.180, 0.180):
        cyl_axis(f"{name}_back_post_{bx}", 0.016, 0.360, (bx, 0.190, 0.620), mat=M["white_oak"], parent=cp, axis="Z", verts=16)
    # Wide Ergonomic Sculpted Oak Backrest Rail (500 x 45 x 160 mm at Z = 0.740 m)
    std.rbox(f"{name}_curved_backrest", (0.480, 0.035, 0.140), (0, 0.200, 0.740), mat=M["white_oak"], parent=cp, bev=0.012)

    return cp

def build_scandinavian_oak(x_off, M):
    root = std.root("restaurant_dining_set__scandinavian_oak", loc=(x_off, 0, 0))

    # 1. Solid White Oak Dining Table (1400 x 850 x 750 mm)
    # Sculpted Trestle Leg Bases (Left & Right trestles at X = -0.480 m and X = 0.480 m)
    for tx in (-0.480, 0.480):
        # Floor Foot Sled Runner (650 x 70 x 45 mm)
        std.rbox(f"trestle_foot_{tx}", (0.065, 0.650, 0.045), (tx, 0, 0.025), mat=M["white_oak"], parent=root, bev=0.008)
        # Angled Vertical Upright Posts (Dual tapered pillars)
        for py in (-0.180, 0.180):
            cyl_axis(f"trestle_pillar_{tx}_{py}", 0.028, 0.640, (tx, py, 0.365), mat=M["white_oak"], parent=root, axis="Z", verts=16, bev=0.004)
        # Top Cross Support Cleat (680 x 70 x 45 mm)
        std.rbox(f"trestle_top_cleat_{tx}", (0.065, 0.680, 0.045), (tx, 0, 0.705), mat=M["white_oak"], parent=root, bev=0.008)

    # Central Stretcher Beam connecting dual trestles (Solid Oak beam with exposed mortise-and-tenon keys)
    std.rbox("trestle_center_stretcher", (0.960, 0.045, 0.070), (0, 0, 0.250), mat=M["white_oak"], parent=root, bev=0.006)
    for kx in (-0.520, 0.520):
        std.rbox(f"tenon_wedge_key_{kx}", (0.030, 0.015, 0.100), (kx, 0, 0.250), mat=M["white_oak"], parent=root, bev=0.002)

    # Solid White Oak Tabletop (1400 x 850 x 36 mm, with elegant chamfered edge undercut)
    std.rbox("oak_table_top", (1.400, 0.850, 0.036), (0, 0, 0.745), mat=M["white_oak"], parent=root, bev=0.010, seg=3)

    # 2. 4 Scandinavian Sculptured Oak & Bouclé Dining Chairs
    # Placed symmetrically along the long sides: 2 on front (-Y), 2 on rear (+Y)
    chair_configs = [
        ("front_left",  (-0.380, -0.580, 0.0), math.radians(4)),
        ("front_right", ( 0.380, -0.580, 0.0), math.radians(-3)),
        ("rear_left",   (-0.380,  0.580, 0.0), math.radians(182)),
        ("rear_right",  ( 0.380,  0.580, 0.0), math.radians(178)),
    ]
    for cname, cloc, crot in chair_configs:
        build_scandinavian_chair(f"scandi_chair_{cname}", cloc, crot, M, root)

    return root

# ---------------------------------------------------------------- Variant 3: Industrial Leather & Steel
def build_industrial_chair(name, loc, rot_z, M, parent):
    """Distressed saddle leather bucket chair on splayed matte black steel tube legs."""
    cp = bpy.data.objects.new(name, None)
    cp.empty_display_type = "PLAIN_AXES"; cp.location = loc; cp.rotation_euler = (0, 0, rot_z)
    std._link(cp, parent)

    # 4 Splayed Tubular Black Steel Legs (Ø20 mm steel tube, angled splay)
    for lx, ly in ((-0.210, -0.210), (0.210, -0.210), (-0.190, 0.190), (0.190, 0.190)):
        cyl_axis(f"{name}_leg_{lx}_{ly}", 0.011, 0.440, (lx, ly, 0.220), mat=M["steel_black"], parent=cp, axis="Z", verts=16, bev=0.002)
        # Brass foot glider
        cyl_axis(f"{name}_glide_{lx}_{ly}", 0.013, 0.015, (lx, ly, 0.010), mat=M["brass_cap"], parent=cp, axis="Z", verts=12)

    # Black Steel X-Cross Underframe Stretcher
    std.rbox(f"{name}_leg_x1", (0.380, 0.020, 0.015), (0, 0, 0.380), mat=M["steel_black"], parent=cp, rot=(0, 0, math.radians(45)))
    std.rbox(f"{name}_leg_x2", (0.380, 0.020, 0.015), (0, 0, 0.380), mat=M["steel_black"], parent=cp, rot=(0, 0, math.radians(-45)))

    # Molded Bucket Shell Base (480 x 480 x 50 mm, Z = 0.420 to 0.470 m)
    std.rbox(f"{name}_leather_seat", (0.480, 0.480, 0.065), (0, 0, 0.460), mat=M["leather_saddle"], parent=cp, bev=0.022, seg=3)
    # Contoured Bucket Backrest (480 x 60 x 350 mm rising to Z = 0.810 m)
    std.rbox(f"{name}_leather_back", (0.470, 0.060, 0.320), (0, 0.200, 0.650), mat=M["leather_saddle"], parent=cp, bev=0.024, seg=3)
    # Quilted Diamond Stitch Accent Lines (Front face of backrest)
    for si in (-0.120, 0.000, 0.120):
        std.rbox(f"{name}_stitch_{si}", (0.006, 0.004, 0.240), (si, 0.165, 0.650), mat=M["steel_black"], parent=cp)

    return cp

def build_industrial_leather_steel(x_off, M):
    root = std.root("restaurant_dining_set__industrial_leather_steel", loc=(x_off, 0, 0))

    # 1. Industrial Blackened Steel Pedestal Base
    # Heavy Cross Base Sled (750 x 750 mm footprint, 80 x 12 mm blackened steel plate)
    std.rbox("base_plate_cross1", (0.750, 0.100, 0.016), (0, 0, 0.010), mat=M["steel_black"], parent=root, bev=0.003)
    std.rbox("base_plate_cross2", (0.100, 0.750, 0.016), (0, 0, 0.010), mat=M["steel_black"], parent=root, bev=0.003)
    # 4 Heavy Industrial Leveler Bolts on Foot Tips
    for bx, by in ((-0.340, 0), (0.340, 0), (0, -0.340), (0, 0.340)):
        cyl_axis(f"base_leveler_{bx}_{by}", 0.022, 0.020, (bx, by, 0.020), mat=M["brass_cap"], parent=root, axis="Z", verts=16)

    # Blackened Steel I-Beam Column (160 x 160 mm standard industrial wide-flange I-beam, height 680 mm)
    # Central web
    std.rbox("ibeam_web", (0.016, 0.140, 0.680), (0, 0, 0.360), mat=M["steel_black"], parent=root, bev=0.002)
    # Flange plates
    std.rbox("ibeam_flange_left",  (0.160, 0.016, 0.680), (-0.080, 0, 0.360), mat=M["steel_black"], parent=root, bev=0.003)
    std.rbox("ibeam_flange_right", (0.160, 0.016, 0.680), ( 0.080, 0, 0.360), mat=M["steel_black"], parent=root, bev=0.003)
    # Industrial Exposed Structural Hex Bolts on Column Flanges
    for fz in (0.120, 0.360, 0.600):
        for fy in (-0.050, 0.050):
            cyl_axis(f"ibeam_bolt_l_{fz}_{fy}", 0.010, 0.024, (-0.090, fy, fz), mat=M["steel_black"], parent=root, axis="X", verts=6)
            cyl_axis(f"ibeam_bolt_r_{fz}_{fy}", 0.010, 0.024, ( 0.090, fy, fz), mat=M["steel_black"], parent=root, axis="X", verts=6)

    # Top Steel Mounting Plate
    std.rbox("top_mount_plate", (0.500, 0.500, 0.016), (0, 0, 0.710), mat=M["steel_black"], parent=root, bev=0.003)

    # 2. Reclaimed Plank American Walnut Live-Edge Top (1000 x 1000 x 45 mm, Z = 0.720 to 0.765 m)
    # 4 Individual Walnut Planks joined together (250 mm wide planks)
    for pi, px in enumerate((-0.375, -0.125, 0.125, 0.375)):
        std.rbox(f"walnut_plank_{pi}", (0.246, 1.000, 0.045), (px, 0, 0.742), mat=M["walnut_slab"], parent=root, bev=0.006, seg=3)
    # Under-table steel C-channel anti-warp batten bars
    for by in (-0.380, 0.380):
        std.rbox(f"anti_warp_batten_{by}", (0.900, 0.040, 0.030), (0, by, 0.705), mat=M["steel_black"], parent=root, bev=0.003)

    # 3. 4 Distressed Saddle-Leather Bucket Chairs (Tucked radius R = 0.650 m)
    chair_configs = [
        ("front", (0.010, -0.650, 0.0), math.radians(5)),
        ("rear",  (-0.010,  0.650, 0.0), math.radians(185)),
        ("left",  (-0.650, -0.010, 0.0), math.radians(-85)),
        ("right", ( 0.650,  0.010, 0.0), math.radians(95)),
    ]
    for cname, cloc, crot in chair_configs:
        build_industrial_chair(f"ind_chair_{cname}", cloc, crot, M, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building restaurant_dining_set (3 variants)...")
    r_bistro = build_bistro_marble_brass(0.0, M)
    r_scandi = build_scandinavian_oak(2.5, M)
    r_indust = build_industrial_leather_steel(5.0, M)
    roots = [r_bistro, r_scandi, r_indust]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total restaurant_dining_set tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("restaurant_dining_set", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.60)
    elapsed = time.time() - t0
    print(f"FINISHED restaurant_dining_set: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
