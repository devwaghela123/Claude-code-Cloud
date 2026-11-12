"""AVITOR Standard Kit: dining_set (Film 01 Residential Support pack, asset #71).
Architectural Residential 6-Person Dining Tables and Chairs.

Variants:
  - calacatta_marble_oval: 2400 x 1100 x 750 mm polished Calacatta marble oval dining table on dual fluted conical pedestals,
                           with 6 dining chairs in camel leather on slim steel legs.
  - solid_walnut_live_edge: 2600 x 1000 x 760 mm solid American walnut slab dining table on heavy blackened steel trapezoid legs,
                            with 6 curved wishbone-style wood dining chairs.
  - minimalist_glass_terrazzo: 2200 x 1000 x 750 mm 15 mm tempered clear glass tabletop on custom terrazzo monolith block base,
                               with 6 sculptural dining chairs in oatmeal fabric.

Real dimensions:
  - calacatta_marble_oval: Table 2400 x 1100 x 750 mm; Overall suite with chairs ~2750 x 1850 x 810 mm.
  - solid_walnut_live_edge: Table 2600 x 1000 x 760 mm; Overall suite with chairs ~2950 x 1800 x 780 mm.
  - minimalist_glass_terrazzo: Table 2200 x 1000 x 750 mm; Overall suite with chairs ~2600 x 1780 x 790 mm.
  - Standards: BIFMA X5.5 (Desk & Table Products), BIFMA X5.1 / X5.4 (Commercial & Residential Seating), ISO 7170.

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
    # Calacatta Marble & Camel Leather
    m_calacatta_marble = std._principled("marble_calacatta_honed", S("#EBE7DF"), rough=0.12, coat=0.85, noise=0.08)
    m_fluted_bronze = std._principled("bronze_pedestal_fluted", S("#382E25"), rough=0.45, metal=0.75, noise=0.05)
    m_leather_camel = std._principled("leather_camel_aniline", S("#A86E3C"), rough=0.42, coat=0.20, noise=0.06, bump=0.04)
    m_steel_slim_black = std._principled("steel_slim_black", S("#1C1E20"), rough=0.42, metal=0.85, noise=0.04)

    # Solid Walnut Live Edge & Wishbone Chairs
    m_walnut_slab = std._principled("wood_american_walnut_live", S("#422A1D"), rough=0.38, noise=0.08)
    m_steel_trapezoid = std._principled("steel_blackened_trapezoid", S("#18191B"), rough=0.52, metal=0.80, noise=0.05)
    m_wood_wishbone = std._principled("wood_wishbone_natural_oak", S("#BD9E77"), rough=0.44, noise=0.06)
    m_paper_cord = std._principled("cord_woven_paper_kraft", S("#D6C09C"), rough=0.75, noise=0.10, bump=0.12)

    # Glass & Terrazzo
    m_glass_tempered = std._principled("glass_tempered_ultra_clear", (0.95, 0.98, 0.96), rough=0.015, trans=0.96, ior=1.52, noise=0.0)
    m_terrazzo_monolith = std._principled("terrazzo_aggregate_cream", S("#D8D3C8"), rough=0.35, coat=0.4, noise=0.12, bump=0.04)
    m_brass_puck = std._principled("brass_hardware_puck", S("#CCA452"), rough=0.22, metal=1.0, noise=0.02)
    m_fabric_oatmeal = std._principled("fabric_sculptural_oatmeal", S("#DED7CA"), rough=0.76, sheen=0.4, noise=0.10)

    return dict(
        calacatta_marble=m_calacatta_marble,
        fluted_bronze=m_fluted_bronze,
        leather_camel=m_leather_camel,
        steel_slim_black=m_steel_slim_black,
        walnut_slab=m_walnut_slab,
        steel_trapezoid=m_steel_trapezoid,
        wood_wishbone=m_wood_wishbone,
        paper_cord=m_paper_cord,
        glass_tempered=m_glass_tempered,
        terrazzo_monolith=m_terrazzo_monolith,
        brass_puck=m_brass_puck,
        fabric_oatmeal=m_fabric_oatmeal,
    )

# ---------------------------------------------------------------- Variant 1: Calacatta Marble Oval
def build_camel_chair(name, loc, rot_z, M, parent):
    """Camel leather dining chair with slim blackened steel tubular legs."""
    cp = bpy.data.objects.new(name, None)
    cp.empty_display_type = "PLAIN_AXES"
    cp.location = loc
    cp.rotation_euler = (0, 0, rot_z)
    bpy.context.scene.collection.objects.link(cp)
    cp.parent = parent

    # Slim steel legs (splayed outwards slightly)
    for lx, ly, rx, ry in ((-0.19, -0.19, 0.08, -0.08), (0.19, -0.19, 0.08, 0.08),
                           (-0.19,  0.19, -0.08, -0.08), (0.19,  0.19, -0.08, 0.08)):
        cyl_axis(f"{name}_leg_{lx}_{ly}", 0.010, 0.440, (lx, ly, 0.220), mat=M["steel_slim_black"], parent=cp,
                 axis="Z", rot=(rx, ry, 0), verts=16, bev=0.001)

    # Padded camel leather seat cushion (460 x 440 x 55 mm at Z = 0.450 m)
    std.rbox(f"{name}_seat", (0.460, 0.440, 0.055), (0, 0.010, 0.450), mat=M["leather_camel"], parent=cp, bev=0.015, seg=3)
    # Curved ergonomic camel leather backrest (440 x 50 x 340 mm, angled back 6°)
    std.rbox(f"{name}_back", (0.440, 0.045, 0.340), (0, 0.200, 0.640), mat=M["leather_camel"], parent=cp, bev=0.018, seg=3,
             rot=(math.radians(-6), 0, 0))
    # Connecting rear steel support tubes
    for sx in (-0.14, 0.14):
        cyl_axis(f"{name}_back_supp_{sx}", 0.008, 0.260, (sx, 0.170, 0.520), mat=M["steel_slim_black"], parent=cp,
                 axis="Z", rot=(math.radians(-6), 0, 0), verts=12)

    return cp

def build_calacatta_marble_oval(x_off, M):
    """2400 x 1100 x 750 mm polished Calacatta marble oval table on dual conical fluted pedestals + 6 chairs."""
    root = std.root("dining_set__calacatta_marble_oval", loc=(x_off, 0, 0))

    # 1. Dual Fluted Conical Pedestals (at X = -0.600 and +0.600 m)
    for px in (-0.600, 0.600):
        # Conical Pedestal body (base radius 0.240m, neck radius 0.150m, height 0.715m)
        bm_cone = bmesh.new()
        bmesh.ops.create_cone(bm_cone, cap_ends=True, cap_tris=False, segments=36, radius1=0.240, radius2=0.150, depth=0.715)
        ob_cone = std._mesh_obj(f"pedestal_cone_{px}", bm_cone, M["fluted_bronze"], root)
        ob_cone.location = (px, 0, 0.3575)
        std.bevel(ob_cone, 0.004, 2)

        # Fluted rib details around perimeter (16 vertical bronze ribs)
        for fi in range(16):
            th = 2 * math.pi * fi / 16
            r_mid = (0.240 + 0.150) / 2
            cyl_axis(f"pedestal_flute_{px}_{fi}", 0.008, 0.700, (px + r_mid * math.cos(th), r_mid * math.sin(th), 0.3575),
                     mat=M["fluted_bronze"], parent=root, axis="Z", verts=12, bev=0.002)

        # Top steel mounting sub-plate
        cyl_axis(f"pedestal_plate_{px}", 0.180, 0.015, (px, 0, 0.715), mat=M["steel_slim_black"], parent=root, axis="Z", verts=24)

    # 2. Polished Calacatta Marble Oval Tabletop (2400 x 1100 x 30 mm, top at Z = 0.750 m)
    # Procedural oval mesh in bmesh
    bm_oval = bmesh.new()
    n_pts = 48
    pts_b = []
    pts_t = []
    for i in range(n_pts):
        th = 2 * math.pi * i / n_pts
        ox = 1.200 * math.cos(th)
        oy = 0.550 * math.sin(th)
        pts_b.append(bm_oval.verts.new((ox, oy, 0.720)))
        pts_t.append(bm_oval.verts.new((ox, oy, 0.750)))
    bm_oval.faces.new(pts_b[::-1])
    bm_oval.faces.new(pts_t)
    for i in range(n_pts):
        i_next = (i + 1) % n_pts
        bm_oval.faces.new([pts_b[i], pts_b[i_next], pts_t[i_next], pts_t[i]])
    ob_oval = std._mesh_obj("calacatta_marble_oval_top", bm_oval, M["calacatta_marble"], root, smooth=True)
    std.bevel(ob_oval, 0.006, 3)

    # 3. 6 Camel Leather Dining Chairs (2 front, 2 rear, 2 ends)
    chair_configs = [
        ("f1", (-0.550, -0.680, 0.0), math.radians(6)),
        ("f2", ( 0.550, -0.680, 0.0), math.radians(-4)),
        ("r1", (-0.550,  0.680, 0.0), math.radians(176)),
        ("r2", ( 0.550,  0.680, 0.0), math.radians(184)),
        ("e_left",  (-1.320, 0.000, 0.0), math.radians(-88)),
        ("e_right", ( 1.320, 0.000, 0.0), math.radians(92)),
    ]
    for cname, cloc, crot in chair_configs:
        build_camel_chair(f"chair_camel_{cname}", cloc, crot, M, root)

    return root

# ---------------------------------------------------------------- Variant 2: Solid Walnut Live Edge
def build_wishbone_chair(name, loc, rot_z, M, parent):
    """Hans Wegner inspired curved Wishbone dining chair with woven paper cord seat."""
    cp = bpy.data.objects.new(name, None)
    cp.empty_display_type = "PLAIN_AXES"
    cp.location = loc
    cp.rotation_euler = (0, 0, rot_z)
    bpy.context.scene.collection.objects.link(cp)
    cp.parent = parent

    # 4 Turned Round Oak Legs (front straight, rear angled back)
    # Front legs
    for fx in (-0.22, 0.22):
        cyl_axis(f"{name}_fleg_{fx}", 0.014, 0.450, (fx, -0.200, 0.225), mat=M["wood_wishbone"], parent=cp, axis="Z", verts=16, bev=0.002)
    # Rear legs (extending up to support armrest crest rail, H = 0.740 m)
    for rx in (-0.20, 0.20):
        cyl_axis(f"{name}_rleg_{rx}", 0.014, 0.740, (rx, 0.200, 0.370), mat=M["wood_wishbone"], parent=cp, axis="Z", verts=16, bev=0.002,
                 rot=(math.radians(-4), 0, 0))

    # Woven Paper Cord Seat Deck (480 x 440 x 40 mm at Z = 0.440 m)
    std.rbox(f"{name}_cord_seat", (0.470, 0.430, 0.040), (0, 0.000, 0.440), mat=M["paper_cord"], parent=cp, bev=0.012, seg=3)
    # Seat perimeter timber frame
    std.rbox(f"{name}_seat_frame", (0.490, 0.450, 0.024), (0, 0.000, 0.430), mat=M["wood_wishbone"], parent=cp, bev=0.004)

    # Curved Steam-Bent Wishbone Top Crest Rail (horseshoe curve)
    # Arc sweeping from left arm around to right arm at Z = 0.740 m
    bm_arc = bmesh.new()
    n_a = 16
    for i in range(n_a):
        t = i / (n_a - 1)
        th = math.radians(-10 + t * 200)
        ax = 0.240 * math.cos(th)
        ay = 0.120 + 0.180 * math.sin(th)
        # Small sphere/cube at arc point or continuous segment
        cyl_axis(f"{name}_arc_seg_{i}", 0.014, 0.035, (ax, ay, 0.740), mat=M["wood_wishbone"], parent=cp, axis="Z", verts=12)

    # Iconic "Y" / Wishbone Back Spine Splat
    std.rbox(f"{name}_y_spine", (0.040, 0.014, 0.280), (0, 0.240, 0.580), mat=M["wood_wishbone"], parent=cp, bev=0.003,
             rot=(math.radians(-6), 0, 0))

    return cp

def build_solid_walnut_live_edge(x_off, M):
    """2600 x 1000 x 760 mm solid American walnut live edge slab table on blackened steel trapezoid legs + 6 chairs."""
    root = std.root("dining_set__solid_walnut_live_edge", loc=(x_off, 0, 0))

    # 1. Heavy Blackened Steel Trapezoid Legs (Open sled frames at X = -0.800 and +0.800 m)
    for lx in (-0.800, 0.800):
        # Bottom sled base bar (width 800 mm, thickness 60 x 16 mm steel plate)
        std.rbox(f"trapezoid_bottom_{lx}", (0.060, 0.800, 0.016), (lx, 0, 0.010), mat=M["steel_trapezoid"], parent=root, bev=0.002)
        # Top mounting bar (width 600 mm, thickness 60 x 16 mm)
        std.rbox(f"trapezoid_top_{lx}", (0.060, 0.600, 0.016), (lx, 0, 0.702), mat=M["steel_trapezoid"], parent=root, bev=0.002)
        # Splayed side legs (angled inward from 800 mm bottom to 600 mm top, H = 0.690 m)
        rot_splay = math.radians(8.2)
        std.rbox(f"trapezoid_strut_f_{lx}", (0.060, 0.020, 0.700), (lx, -0.345, 0.355), mat=M["steel_trapezoid"], parent=root, bev=0.003,
                 rot=(-rot_splay, 0, 0))
        std.rbox(f"trapezoid_strut_r_{lx}", (0.060, 0.020, 0.700), (lx,  0.345, 0.355), mat=M["steel_trapezoid"], parent=root, bev=0.003,
                 rot=(rot_splay, 0, 0))

    # 2. Solid Walnut Live-Edge Tabletop (2600 x 1000 x 50 mm, Z = 0.710 to 0.760 m)
    # Central walnut bookmatched slab
    std.rbox("walnut_slab_center", (2.600, 0.840, 0.050), (0, 0, 0.735), mat=M["walnut_slab"], parent=root, bev=0.008, seg=3)
    # Organic live-edge organic undulating bevel flanks (front & back)
    std.rbox("walnut_live_edge_front", (2.600, 0.080, 0.046), (0, -0.440, 0.733), mat=M["walnut_slab"], parent=root, bev=0.018, seg=3)
    std.rbox("walnut_live_edge_rear",  (2.600, 0.080, 0.046), (0,  0.440, 0.733), mat=M["walnut_slab"], parent=root, bev=0.018, seg=3)

    # Decorative Bowtie / Butterfly Keys in Walnut (traditional live-edge stabilization keys)
    for kx in (-0.450, 0.450):
        std.rbox(f"butterfly_key_{kx}", (0.060, 0.035, 0.004), (kx, 0.050, 0.761), mat=M["wood_wishbone"], parent=root, bev=0.001)

    # 3. 6 Wishbone Wooden Dining Chairs (2 front, 2 rear, 2 ends)
    chair_configs = [
        ("f1", (-0.600, -0.660, 0.0), math.radians(5)),
        ("f2", ( 0.600, -0.660, 0.0), math.radians(-5)),
        ("r1", (-0.600,  0.660, 0.0), math.radians(175)),
        ("r2", ( 0.600,  0.660, 0.0), math.radians(185)),
        ("e_left",  (-1.420, 0.000, 0.0), math.radians(-90)),
        ("e_right", ( 1.420, 0.000, 0.0), math.radians(90)),
    ]
    for cname, cloc, crot in chair_configs:
        build_wishbone_chair(f"chair_wishbone_{cname}", cloc, crot, M, root)

    return root

# ---------------------------------------------------------------- Variant 3: Minimalist Glass & Terrazzo
def build_sculptural_chair(name, loc, rot_z, M, parent):
    """Sculptural oatmeal bouclé dining chair with continuous curved backrest."""
    cp = bpy.data.objects.new(name, None)
    cp.empty_display_type = "PLAIN_AXES"
    cp.location = loc
    cp.rotation_euler = (0, 0, rot_z)
    bpy.context.scene.collection.objects.link(cp)
    cp.parent = parent

    # 4 Chunky Rounded Upholstered / Timber Legs
    for lx, ly in ((-0.20, -0.19), (0.20, -0.19), (-0.19, 0.19), (0.19, 0.19)):
        cyl_axis(f"{name}_leg_{lx}_{ly}", 0.024, 0.440, (lx, ly, 0.220), mat=M["fabric_oatmeal"], parent=cp, axis="Z", verts=20, bev=0.004)

    # Plush Circular Oatmeal Cushion (Ø460 mm x 60 mm at Z = 0.450 m)
    cyl_axis(f"{name}_seat_cushion", 0.230, 0.060, (0, 0.010, 0.450), mat=M["fabric_oatmeal"], parent=cp, axis="Z", verts=28, bev=0.015, seg=3)

    # Continuous Curved Wrap-Around Backrest & Armrest
    std.rbox(f"{name}_curved_back", (0.480, 0.140, 0.320), (0, 0.180, 0.610), mat=M["fabric_oatmeal"], parent=cp, bev=0.035, seg=4,
             rot=(math.radians(-5), 0, 0))

    return cp

def build_minimalist_glass_terrazzo(x_off, M):
    """2200 x 1000 x 750 mm 15 mm tempered glass table on custom terrazzo monolith block base + 6 chairs."""
    root = std.root("dining_set__minimalist_glass_terrazzo", loc=(x_off, 0, 0))

    # 1. Custom Terrazzo Monolithic Base Blocks (Dual slabs at X = -0.550 and +0.550 m)
    # Terrazzo slabs (650 x 280 x 720 mm)
    for bx in (-0.550, 0.550):
        # Monolith block
        std.rbox(f"terrazzo_block_{bx}", (0.280, 0.650, 0.720), (bx, 0, 0.360), mat=M["terrazzo_monolith"], parent=root, bev=0.015, seg=3)
        # Recessed bronze plinth reveal at base
        std.rbox(f"terrazzo_plinth_{bx}", (0.260, 0.630, 0.025), (bx, 0, 0.0125), mat=M["fluted_bronze"], parent=root, bev=0.002)

        # Polished Brass Glass Mounting Pucks (4 pucks per block)
        for py in (-0.240, 0.240):
            cyl_axis(f"brass_puck_{bx}_{py}", 0.035, 0.015, (bx, py, 0.7275), mat=M["brass_puck"], parent=root, axis="Z", verts=20, bev=0.002)

    # 2. 15 mm Tempered Clear Glass Tabletop (2200 x 1000 x 15 mm, Z = 0.735 to 0.750 m)
    std.rbox("tempered_glass_top", (2.200, 1.000, 0.015), (0, 0, 0.7425), mat=M["glass_tempered"], parent=root, bev=0.004, seg=2)

    # 3. 6 Sculptural Oatmeal Bouclé Chairs (2 front, 2 rear, 2 ends)
    chair_configs = [
        ("f1", (-0.500, -0.660, 0.0), math.radians(4)),
        ("f2", ( 0.500, -0.660, 0.0), math.radians(-4)),
        ("r1", (-0.500,  0.660, 0.0), math.radians(176)),
        ("r2", ( 0.500,  0.660, 0.0), math.radians(184)),
        ("e_left",  (-1.240, 0.000, 0.0), math.radians(-88)),
        ("e_right", ( 1.240, 0.000, 0.0), math.radians(92)),
    ]
    for cname, cloc, crot in chair_configs:
        build_sculptural_chair(f"chair_sculptural_{cname}", cloc, crot, M, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building dining_set (3 variants)...")
    r_marble = build_calacatta_marble_oval(0.0, M)
    r_walnut = build_solid_walnut_live_edge(3.6, M)
    r_glass  = build_minimalist_glass_terrazzo(7.2, M)
    roots = [r_marble, r_walnut, r_glass]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total dining_set tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("dining_set", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED dining_set: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
