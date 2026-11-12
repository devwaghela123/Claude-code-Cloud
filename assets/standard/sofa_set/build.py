"""AVITOR Standard Kit: sofa_set (Film 01 Residential Support pack, asset #69).
Architectural Residential Sofas & Lounge Seating.

Variants:
  - contemporary_l_sectional: 2900 x 1750 x 820 mm modern low-profile L-shape sectional sofa in textured oatmeal linen
                              with generous feather-fill cushions, wide armrests, and recessed blackened steel plinth.
  - midcentury_three_seater: 2250 x 920 x 840 mm tailored 3-seater sofa in olive green velvet with button-tufted backrest,
                             bolster arm pillows, and tapered turned walnut legs with brass ferrule tips.
  - curved_boucle_lounge: 2500 x 1150 x 780 mm organic kidney-shaped curved sofa in cream bouclé fabric with floating
                          monolithic base.

Real dimensions:
  - contemporary_l_sectional: 2900 x 1750 x 820 mm (seat H 430 mm).
  - midcentury_three_seater: 2250 x 920 x 840 mm (seat H 440 mm).
  - curved_boucle_lounge: 2500 x 1150 x 780 mm (seat H 420 mm).
  - Standards: BIFMA X5.4 (Lounge and Public Seating), EN 16139 (Non-domestic seating), architectural residential master suite.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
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
    # Contemporary L-Sectional
    m_linen_oatmeal = std._principled("fabric_linen_oatmeal", S("#DDD5C7"), rough=0.72, sheen=0.35, noise=0.08, bump=0.10)
    m_linen_charcoal = std._principled("fabric_linen_charcoal", S("#383A3D"), rough=0.75, sheen=0.25, noise=0.07, bump=0.08)
    m_steel_black = std._principled("steel_blackened_plinth", S("#1E2022"), rough=0.45, metal=0.85, noise=0.05)

    # Midcentury Three Seater
    m_velvet_olive = std._principled("velvet_olive_green", S("#3B4730"), rough=0.62, sheen=0.85, coat=0.25, noise=0.06)
    m_walnut_wood = std._principled("wood_walnut_turned", S("#4A3222"), rough=0.40, noise=0.06)
    m_brass_ferrule = std._principled("brass_ferrule_polished", S("#CCA452"), rough=0.22, metal=1.0, noise=0.03)

    # Curved Boucle Lounge
    m_boucle_cream = std._principled("fabric_boucle_cream", S("#E8E2D5"), rough=0.78, sheen=0.45, noise=0.12, bump=0.14)
    m_boucle_taupe = std._principled("fabric_boucle_taupe", S("#B5A896"), rough=0.76, sheen=0.40, noise=0.10, bump=0.12)
    m_plinth_bronze = std._principled("steel_recessed_bronze", S("#282420"), rough=0.55, metal=0.75, noise=0.05)

    return dict(
        linen_oatmeal=m_linen_oatmeal,
        linen_charcoal=m_linen_charcoal,
        steel_black=m_steel_black,
        velvet_olive=m_velvet_olive,
        walnut_wood=m_walnut_wood,
        brass_ferrule=m_brass_ferrule,
        boucle_cream=m_boucle_cream,
        boucle_taupe=m_boucle_taupe,
        plinth_bronze=m_plinth_bronze,
    )

# ---------------------------------------------------------------- Variant 1: Contemporary L-Sectional
def build_contemporary_l_sectional(x_off, M):
    """2900 x 1750 x 820 mm L-shaped sectional sofa with recessed plinth."""
    root = std.root("sofa_set__contemporary_l_sectional", loc=(x_off, 0, 0))

    # Base Plinth: Recessed blackened steel frame (Z = 0 to 0.045 m)
    # Main run plinth
    std.rbox("plinth_main", (1.920, 0.880, 0.045), (-0.460, 0.020, 0.0225), mat=M["steel_black"], parent=root, bev=0.003)
    # Chaise run plinth
    std.rbox("plinth_chaise", (0.900, 1.660, 0.045), (0.950, -0.370, 0.0225), mat=M["steel_black"], parent=root, bev=0.003)

    # Upholstered Base Deck (Z = 0.045 to 0.280 m)
    # Main seating base deck (width 1.950m, depth 0.950m)
    std.rbox("deck_main", (1.950, 0.950, 0.235), (-0.445, 0.025, 0.1625), mat=M["linen_oatmeal"], parent=root, bev=0.015, seg=3)
    # Chaise seating base deck (width 0.950m, depth 1.750m)
    std.rbox("deck_chaise", (0.950, 1.750, 0.235), (0.955, -0.375, 0.1625), mat=M["linen_oatmeal"], parent=root, bev=0.015, seg=3)

    # Low Armrest on left (X = -1.420 to -1.200, Y = -0.450 to +0.500, Z = 0.280 to 0.620 m)
    std.rbox("armrest_left", (0.220, 0.950, 0.340), (-1.310, 0.025, 0.450), mat=M["linen_oatmeal"], parent=root, bev=0.025, seg=4)

    # Backrest Shell Frame (Runs along entire back from X = -1.420 to +1.430, Y = +0.350 to +0.500, Z = 0.280 to 0.720 m)
    std.rbox("backrest_frame", (2.850, 0.170, 0.440), (0.005, 0.415, 0.500), mat=M["linen_oatmeal"], parent=root, bev=0.025, seg=4)

    # Plump Feather-Fill Seat Cushions (Z = 0.280 to 0.440 m)
    # Main sofa seat cushions (2 cushions side-by-side)
    c_w = 0.830
    for i, cx in enumerate((-0.785, 0.045)):
        c = std.rbox(f"seat_cushion_main_{i+1}", (c_w, 0.760, 0.160), (cx, -0.050, 0.360), mat=M["linen_oatmeal"], parent=root, bev=0.035, seg=4)
        # Subtle seam groove
        std.rbox(f"piping_main_{i+1}", (c_w + 0.004, 0.764, 0.010), (cx, -0.050, 0.360), mat=M["linen_oatmeal"], parent=root, bev=0.003)

    # Chaise Long Seat Cushion (width 0.930m, depth 1.550m)
    std.rbox("seat_cushion_chaise", (0.930, 1.550, 0.160), (0.955, -0.455, 0.360), mat=M["linen_oatmeal"], parent=root, bev=0.035, seg=4)
    std.rbox("piping_chaise", (0.934, 1.554, 0.010), (0.955, -0.455, 0.360), mat=M["linen_oatmeal"], parent=root, bev=0.003)

    # Plush Back Cushions (angled back 7 degrees, height 0.420m, width ~0.880m)
    rot_back = (math.radians(-7), 0, 0)
    for i, bx in enumerate((-0.785, 0.045, 0.955)):
        b_w = 0.840 if i < 2 else 0.880
        std.rbox(f"back_cushion_{i+1}", (b_w, 0.180, 0.420), (bx, 0.310, 0.610), mat=M["linen_oatmeal"], parent=root, bev=0.040, seg=4, rot=rot_back)

    # Designer Throw Pillows (candidly arranged, contrast charcoal linen)
    # Left accent pillow
    std.rbox("throw_pillow_1", (0.420, 0.120, 0.420), (-1.100, -0.050, 0.480), mat=M["linen_charcoal"], parent=root, bev=0.035, seg=4,
             rot=(math.radians(-12), math.radians(15), math.radians(20)))
    # Chaise accent pillow
    std.rbox("throw_pillow_2", (0.440, 0.120, 0.440), (0.750, -0.150, 0.480), mat=M["linen_charcoal"], parent=root, bev=0.035, seg=4,
             rot=(math.radians(-10), math.radians(-12), math.radians(-15)))

    return root

# ---------------------------------------------------------------- Variant 2: Midcentury Three-Seater
def build_midcentury_three_seater(x_off, M):
    """2250 x 920 x 840 mm tailored 3-seater sofa with tufted back and turned walnut legs."""
    root = std.root("sofa_set__midcentury_three_seater", loc=(x_off, 0, 0))

    # Tapered Turned Walnut Legs with Brass Ferrules (Z = 0 to 0.190 m)
    # Splayed outward at ~8 degrees
    leg_coords = [
        ("fl", -0.980, -0.340, math.radians(8), math.radians(-8)),
        ("fr",  0.980, -0.340, math.radians(8), math.radians(8)),
        ("rl", -0.980,  0.340, math.radians(-8), math.radians(-8)),
        ("rr",  0.980,  0.340, math.radians(-8), math.radians(8)),
        ("cm",  0.000,  0.000, 0, 0), # central reinforcement leg
    ]
    for tag, lx, ly, rx, ry in leg_coords:
        # Walnut leg upper body (cone: r1=0.024, r2=0.015, h=0.140)
        bm_leg = bmesh.new()
        bmesh.ops.create_cone(bm_leg, cap_ends=True, cap_tris=False, segments=24, radius1=0.016, radius2=0.024, depth=0.140)
        ob_l = std._mesh_obj(f"leg_walnut_{tag}", bm_leg, M["walnut_wood"], root)
        ob_l.location = (lx, ly, 0.115)
        ob_l.rotation_euler = (rx, ry, 0)
        std.bevel(ob_l, 0.002, 2)

        # Polished Brass Ferrule tip (bottom 45 mm: r1=0.013, r2=0.016, h=0.045)
        bm_fer = bmesh.new()
        bmesh.ops.create_cone(bm_fer, cap_ends=True, cap_tris=False, segments=24, radius1=0.013, radius2=0.016, depth=0.045)
        ob_f = std._mesh_obj(f"ferrule_{tag}", bm_fer, M["brass_ferrule"], root)
        ob_f.location = (lx, ly, 0.0225)
        ob_f.rotation_euler = (rx, ry, 0)
        std.bevel(ob_f, 0.0015, 2)

    # Upholstered Chassis / Base Apron (Z = 0.185 to 0.320 m)
    std.rbox("chassis_apron", (2.200, 0.880, 0.135), (0, 0, 0.2525), mat=M["velvet_olive"], parent=root, bev=0.015, seg=3)
    # Walnut reveal trim line around bottom of apron
    std.rbox("chassis_wood_trim", (2.190, 0.870, 0.018), (0, 0, 0.194), mat=M["walnut_wood"], parent=root, bev=0.003)

    # Tailored Slender Armrests (Left & Right, Z = 0.320 to 0.650 m, sloping gently forward)
    for side, ax in (("left", -1.060), ("right", 1.060)):
        # Arm outer shell
        std.rbox(f"armrest_{side}", (0.130, 0.880, 0.330), (ax, 0, 0.485), mat=M["velvet_olive"], parent=root, bev=0.025, seg=4)
        # Arm welt piping
        std.rbox(f"arm_piping_{side}", (0.134, 0.884, 0.010), (ax, 0, 0.645), mat=M["velvet_olive"], parent=root, bev=0.002)

    # Button-Tufted Backrest (Z = 0.320 to 0.840 m, thickness 0.160m)
    rot_back_mc = (math.radians(-5), 0, 0)
    std.rbox("backrest_main", (2.000, 0.180, 0.520), (0, 0.350, 0.580), mat=M["velvet_olive"], parent=root, bev=0.035, seg=4, rot=rot_back_mc)

    # Diamond/Grid Tufting Buttons (2 rows of 7 buttons with slight recess indentation)
    for row, bz in enumerate((0.520, 0.670)):
        for col, bx in enumerate(range(-3, 4)):
            cx = bx * 0.280 + (0.140 if row % 2 == 1 else 0.0)
            if abs(cx) <= 0.900:
                cyl_axis(f"button_{row}_{col}", 0.012, 0.012, (cx, 0.255 + (bz - 0.520)*0.08, bz),
                         mat=M["velvet_olive"], parent=root, axis="Y", verts=12, bev=0.002)

    # 3 Plush Tailored Seat Cushions (width 0.660m, depth 0.680m, height 0.135m, Z = 0.320 to 0.455m)
    for ci, cx in enumerate((-0.665, 0.0, 0.665)):
        std.rbox(f"mc_seat_cushion_{ci+1}", (0.650, 0.680, 0.135), (cx, -0.080, 0.3875), mat=M["velvet_olive"], parent=root, bev=0.030, seg=4)
        # Perimeter piping welt
        std.rbox(f"mc_seat_welt_{ci+1}", (0.654, 0.684, 0.010), (cx, -0.080, 0.3875), mat=M["velvet_olive"], parent=root, bev=0.002)

    # 2 Cylindrical Bolster Arm Pillows (Ø170 mm, length 560 mm)
    cyl_axis("bolster_left", 0.085, 0.560, (-0.910, -0.060, 0.510), mat=M["velvet_olive"], parent=root, axis="Y", verts=28, bev=0.020, seg=3)
    cyl_axis("bolster_right", 0.085, 0.560, (0.910, -0.060, 0.510), mat=M["velvet_olive"], parent=root, axis="Y", verts=28, bev=0.020, seg=3)

    return root

# ---------------------------------------------------------------- Variant 3: Curved Boucle Lounge
def build_curved_boucle_lounge(x_off, M):
    """2500 x 1150 x 780 mm organic kidney-shaped curved sofa in cream bouclé fabric."""
    root = std.root("sofa_set__curved_boucle_lounge", loc=(x_off, 0, 0))

    # Helper function to generate kidney polygon points
    # Kidney shape: smooth asymmetrical bean curve
    def get_kidney_curve(n_pts=48, scale_x=1.20, scale_y=0.54, offset_y=-0.05):
        pts = []
        for i in range(n_pts):
            th = 2 * math.pi * i / n_pts
            # Polar equation for smooth kidney / bean profile
            r = 1.0 + 0.28 * math.cos(th) - 0.22 * math.sin(th) + 0.15 * math.cos(2 * th) + 0.10 * math.sin(2 * th)
            x = r * math.cos(th) * scale_x
            y = (r * math.sin(th) + 0.25 * math.cos(th)**2) * scale_y + offset_y
            pts.append((x, y))
        return pts

    # 1. Recessed Monolithic Base Plinth (Z = 0 to 0.055 m, inset by 70 mm)
    bm_plinth = bmesh.new()
    plinth_pts = get_kidney_curve(36, scale_x=1.12, scale_y=0.48, offset_y=-0.05)
    verts_b = [bm_plinth.verts.new((x, y, 0.0)) for x, y in plinth_pts]
    verts_t = [bm_plinth.verts.new((x, y, 0.055)) for x, y in plinth_pts]
    # Faces
    bm_plinth.faces.new(verts_b[::-1]) # bottom cap
    bm_plinth.faces.new(verts_t)       # top cap
    for i in range(len(plinth_pts)):
        i_next = (i + 1) % len(plinth_pts)
        bm_plinth.faces.new([verts_b[i], verts_b[i_next], verts_t[i_next], verts_t[i]])
    ob_plinth = std._mesh_obj("kidney_base_plinth", bm_plinth, M["plinth_bronze"], root)
    std.bevel(ob_plinth, 0.003, 2)

    # 2. Main Upholstered Seat Hull (Z = 0.055 to 0.420 m)
    bm_seat = bmesh.new()
    seat_pts = get_kidney_curve(48, scale_x=1.22, scale_y=0.55, offset_y=-0.05)
    s_verts_b = [bm_seat.verts.new((x, y, 0.055)) for x, y in seat_pts]
    s_verts_t = [bm_seat.verts.new((x, y, 0.420)) for x, y in seat_pts]
    bm_seat.faces.new(s_verts_b[::-1])
    bm_seat.faces.new(s_verts_t)
    for i in range(len(seat_pts)):
        i_next = (i + 1) % len(seat_pts)
        bm_seat.faces.new([s_verts_b[i], s_verts_b[i_next], s_verts_t[i_next], s_verts_t[i]])
    ob_seat = std._mesh_obj("kidney_seat_hull", bm_seat, M["boucle_cream"], root, smooth=True)
    std.bevel(ob_seat, 0.035, 4)

    # 3. Soft Sculpted Top Cushion Layer (Z = 0.410 to 0.460 m)
    bm_cush = bmesh.new()
    cush_pts = get_kidney_curve(40, scale_x=1.17, scale_y=0.51, offset_y=-0.05)
    c_verts_b = [bm_cush.verts.new((x, y, 0.410)) for x, y in cush_pts]
    c_verts_t = [bm_cush.verts.new((x, y, 0.460)) for x, y in cush_pts]
    bm_cush.faces.new(c_verts_b[::-1])
    bm_cush.faces.new(c_verts_t)
    for i in range(len(cush_pts)):
        i_next = (i + 1) % len(cush_pts)
        bm_cush.faces.new([c_verts_b[i], c_verts_b[i_next], c_verts_t[i_next], c_verts_t[i]])
    ob_cush = std._mesh_obj("kidney_top_cushion", bm_cush, M["boucle_cream"], root, smooth=True)
    std.bevel(ob_cush, 0.025, 3)

    # 4. Organic Wrap-Around Curved Backrest (Sweeping along the rear arc of the kidney)
    # Using 18 profile slices lofted in bmesh
    bm_back = bmesh.new()
    n_slices = 22
    # The backrest arcs from angle theta = 15 deg to 205 deg
    slices = []
    for s in range(n_slices):
        t = s / (n_slices - 1)
        th = math.radians(18 + t * 190)
        # Base spine location
        r = 1.0 + 0.28 * math.cos(th) - 0.22 * math.sin(th) + 0.15 * math.cos(2 * th) + 0.10 * math.sin(2 * th)
        cx = r * math.cos(th) * 1.18
        cy = (r * math.sin(th) + 0.25 * math.cos(th)**2) * 0.54 - 0.05

        # Normal vector pointing outward/inward
        norm = Vector((-math.sin(th), math.cos(th), 0)).normalized()
        # End tapering factor (fade height and thickness at extremities)
        fade = math.sin(math.pi * t) ** 0.5
        top_h = 0.420 + 0.360 * (0.6 + 0.4 * fade)
        thick = 0.200 * (0.5 + 0.5 * fade)

        # 4 quad vertices for the cross-section
        p1 = Vector((cx, cy, 0.420)) - norm * (thick * 0.4)
        p2 = Vector((cx, cy, 0.420)) + norm * (thick * 0.6)
        p3 = Vector((cx, cy, top_h)) + norm * (thick * 0.4)
        p4 = Vector((cx, cy, top_h)) - norm * (thick * 0.4)
        v1 = bm_back.verts.new(p1)
        v2 = bm_back.verts.new(p2)
        v3 = bm_back.verts.new(p3)
        v4 = bm_back.verts.new(p4)
        slices.append((v1, v2, v3, v4))

    # Connect slices with quad faces
    # Front cap
    bm_back.faces.new([slices[0][0], slices[0][1], slices[0][2], slices[0][3]])
    # End cap
    bm_back.faces.new([slices[-1][3], slices[-1][2], slices[-1][1], slices[-1][0]])
    # Body quads
    for s in range(n_slices - 1):
        s0 = slices[s]
        s1 = slices[s+1]
        bm_back.faces.new([s0[0], s1[0], s1[1], s0[1]]) # bottom
        bm_back.faces.new([s0[1], s1[1], s1[2], s0[2]]) # outer side
        bm_back.faces.new([s0[2], s1[2], s1[3], s0[3]]) # top
        bm_back.faces.new([s0[3], s1[3], s1[0], s0[0]]) # inner side

    ob_back = std._mesh_obj("kidney_curved_backrest", bm_back, M["boucle_cream"], root, smooth=True)
    std.bevel(ob_back, 0.035, 4)

    # 5. Designer Sculptural Ball / Disc Accent Pillows
    # Disc pillow 1 in contrast taupe bouclé
    cyl_axis("sculptural_pillow_disc", 0.180, 0.120, (-0.450, 0.150, 0.520), mat=M["boucle_taupe"], parent=root,
             axis="Z", verts=28, bev=0.030, seg=4, rot=(math.radians(25), math.radians(-15), math.radians(45)))
    # Round sphere pillow 2 in cream bouclé
    bm_sphere = bmesh.new()
    bmesh.ops.create_icosphere(bm_sphere, subdivisions=3, radius=0.140)
    ob_sph = std._mesh_obj("sculptural_sphere_pillow", bm_sphere, M["boucle_cream"], root, smooth=True)
    ob_sph.location = (0.520, 0.100, 0.540)
    std.bevel(ob_sph, 0.005, 2)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building sofa_set (3 variants)...")
    r_sectional = build_contemporary_l_sectional(0.0, M)
    r_midcentury = build_midcentury_three_seater(3.5, M)
    r_curved = build_curved_boucle_lounge(7.0, M)
    roots = [r_sectional, r_midcentury, r_curved]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total sofa_set tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("sofa_set", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.60)
    elapsed = time.time() - t0
    print(f"FINISHED sofa_set: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
