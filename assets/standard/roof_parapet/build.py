"""roof_parapet: Building envelope rooftop parapet, coping & terrace waterproofing edge (Asset #26).
Conventions (README.md):
- Origin: (0, 0, 0) at finished terrace deck level, front faces -Y (terrace view faces -Y towards parapet interior, or +Y is outward exterior).
- Metres, Z up, real-world scale (±5 mm).
- 3 Variants:
    1. brick_coping_mosaic: 1.1 m high Indian brick parapet wall (230 mm brickwork + plaster = 260 mm),
       precast concrete coping stone with 10 mm drip throating groove, white china mosaic terrace flooring
       with 45° waterproofing mortar cove / fillet, bituminous membrane flashing tucked into raglet chase,
       and cast iron scupper drain hopper with terrace strainer.
    2. concrete_membrane: 1.1 m high cast reinforced concrete parapet wall (150 mm thick), liquid-applied
       elastomeric PU waterproof coating, extruded aluminium counter-flashing termination bar,
       geotextile protection layer, and twin Ø75 mm overflow weep spouts.
    3. commercial_railed: Low concrete upstand curb (500 mm high) topped with 600 mm galvanized two-rail
       parapet guard railing (total barrier height 1.1 m), torch-on APP bitumen membrane with mineral granules,
       and horizontal rainwater box spout.

Roots:
- STD_roof_parapet__brick_coping_mosaic
- STD_roof_parapet__concrete_membrane
- STD_roof_parapet__commercial_railed

Run:
    cd /tmp && /Users/devwaghela/bpyenv/bin/python /Users/devwaghela/JIVO\ DESK/Claude-code-Cloud/assets/standard/roof_parapet/build.py
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", verts=24, bev=0.002, seg=2, cap=True):
    rot = (0, 0, 0)
    if axis == "X":
        rot = (0, math.pi / 2, 0)
    elif axis == "Y":
        rot = (math.pi / 2, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def create_prism_x(name, p1, p2, p3, x_len, loc, mat, parent=None, bev=0.002):
    """Triangular prism extruded along X axis."""
    bm = bmesh.new()
    v1_f = bm.verts.new((-x_len / 2.0, p1[0], p1[1]))
    v2_f = bm.verts.new((-x_len / 2.0, p2[0], p2[1]))
    v3_f = bm.verts.new((-x_len / 2.0, p3[0], p3[1]))
    v1_b = bm.verts.new(( x_len / 2.0, p1[0], p1[1]))
    v2_b = bm.verts.new(( x_len / 2.0, p2[0], p2[1]))
    v3_b = bm.verts.new(( x_len / 2.0, p3[0], p3[1]))
    bm.faces.new([v1_f, v2_f, v3_f])
    bm.faces.new([v3_b, v2_b, v1_b])
    bm.faces.new([v1_f, v1_b, v2_b, v2_f])
    bm.faces.new([v2_f, v2_b, v3_b, v3_f])
    bm.faces.new([v3_f, v3_b, v1_b, v1_f])
    bm.normal_update()
    ob = std._mesh_obj(name, bm, mat, parent)
    ob.location = loc
    if bev:
        std.bevel(ob, width=bev, segments=2)
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    m_cement_plaster = std._principled("cement_plaster_warm", S("#A69F95"), rough=0.88, noise=0.14, bump=0.06)
    m_brick_core     = std._principled("brick_terracotta", S("#984E34"), rough=0.92, noise=0.16, bump=0.08)
    m_precast_coping = std._principled("precast_coping_stone", S("#9C9993"), rough=0.82, noise=0.12, bump=0.05)
    m_china_mosaic   = std._principled("china_mosaic_white", S("#F2F2EE"), rough=0.18, coat=0.5, noise=0.05, bump=0.03)
    m_mosaic_mortar  = std._principled("mosaic_mortar_grey", S("#787570"), rough=0.90, noise=0.12)
    m_bitumen_flash  = std._principled("bitumen_flashing", S("#1E1E20"), rough=0.72, noise=0.15, bump=0.08)
    m_cast_iron      = std._principled("cast_iron_hopper", S("#28292B"), rough=0.52, metal=0.85, noise=0.10, bump=0.06)
    m_concrete_rcc   = std._principled("concrete_rcc_grey", S("#888986"), rough=0.82, noise=0.15, bump=0.06)
    m_pu_membrane    = std._principled("pu_membrane_grey", S("#6E7378"), rough=0.45, coat=0.25, noise=0.04)
    m_alum_flashing  = std._principled("alum_flashing_strip", S("#B5B9BC"), rough=0.28, metal=0.9, noise=0.05)
    m_geotextile     = std._principled("geotextile_drainage", S("#4E5154"), rough=0.95, noise=0.20, bump=0.08)
    m_pvc_weep       = std._principled("pvc_weep_pipe", S("#7D8286"), rough=0.38, noise=0.04)
    m_app_bitumen    = std._principled("app_bitumen_slate", S("#2B2D2F"), rough=0.82, noise=0.20, bump=0.12)
    m_steel_curb     = std._principled("curb_concrete", S("#828481"), rough=0.80, noise=0.12, bump=0.05)
    m_galvanized     = std.M("galvanized")
    m_stainless      = std.M("stainless")
    m_sealant        = std._principled("pu_sealant_black", S("#151617"), rough=0.60, noise=0.04)

    return dict(
        cement_plaster=m_cement_plaster,
        brick_core=m_brick_core,
        precast_coping=m_precast_coping,
        china_mosaic=m_china_mosaic,
        mosaic_mortar=m_mosaic_mortar,
        bitumen_flash=m_bitumen_flash,
        cast_iron=m_cast_iron,
        concrete_rcc=m_concrete_rcc,
        pu_membrane=m_pu_membrane,
        alum_flashing=m_alum_flashing,
        geotextile=m_geotextile,
        pvc_weep=m_pvc_weep,
        app_bitumen=m_app_bitumen,
        steel_curb=m_steel_curb,
        galvanized=m_galvanized,
        stainless=m_stainless,
        sealant=m_sealant,
    )

# ---------------------------------------------------------------- Variant 1: Indian Brick Parapet with Coping & China Mosaic
def build_brick_coping_mosaic(x_offset, M):
    root = std.root("roof_parapet__brick_coping_mosaic", loc=(x_offset, 0, 0))
    L = 2.000  # length along X
    wall_th = 0.260  # 230mm brick + 15mm plaster each side
    wall_h = 1.100  # parapet height
    deck_depth = 0.800  # terrace slab extends towards -Y

    # 1. Structural Concrete Roof Slab
    # Z from -0.150 to 0.000 m, Y from -deck_depth to wall_th
    std.rbox("structural_slab_1", (L, deck_depth + wall_th, 0.150),
             (0, (-deck_depth + wall_th) / 2.0, -0.075), mat=M["concrete_rcc"], parent=root, bev=0.003)

    # 2. Indian Brickwork Core (230 mm thick, 9" brick)
    std.rbox("brick_wall_core", (L, 0.230, wall_h - 0.020),
             (0, wall_th / 2.0, (wall_h - 0.020) / 2.0), mat=M["brick_core"], parent=root, bev=0.002)

    # 3. Cement Plaster (15 mm exterior and interior)
    # Inner face (terrace side, Y = 0 to 0.015 m)
    std.rbox("plaster_inner_face", (L, 0.015, wall_h),
             (0, 0.0075, wall_h / 2.0), mat=M["cement_plaster"], parent=root, bev=0.002)
    # Outer face (building exterior, Y = wall_th - 0.015 to wall_th)
    std.rbox("plaster_outer_face", (L, 0.015, wall_h),
             (0, wall_th - 0.0075, wall_h / 2.0), mat=M["cement_plaster"], parent=root, bev=0.002)

    # 4. White China Mosaic Terrace Flooring (25 mm bed)
    # Y from -deck_depth to 0.000, Z from 0.000 to 0.025 m
    std.rbox("china_mosaic_flooring", (L, deck_depth, 0.025),
             (0, -deck_depth / 2.0, 0.0125), mat=M["china_mosaic"], parent=root, bev=0.001)

    # 5. 45° Waterproofing Cove / Mortar Fillet (Watertight junction)
    # Triangular fillet along the wall-floor corner: 75 mm along Y, 75 mm along Z
    p1 = (0.000, 0.025)
    p2 = (-0.075, 0.025)
    p3 = (0.000, 0.100)
    create_prism_x("waterproofing_cove_45deg", p1, p2, p3, L, (0, 0, 0), M["china_mosaic"], parent=root, bev=0.002)

    # 6. Bituminous Membrane Flashing tucked into Raglet Chase
    # Raglet chase at Z = 0.220 m (20x20 mm groove cut into plaster)
    std.rbox("raglet_sealant_bead", (L, 0.018, 0.018), (0, 0.005, 0.220), mat=M["sealant"], parent=root, bev=0.001)
    # Bitumen membrane layer extending down from raglet chase to Z = 0.100 m
    std.rbox("bitumen_flashing_skirt", (L, 0.004, 0.120), (0, -0.002, 0.160), mat=M["bitumen_flash"], parent=root, bev=0.001)

    # 7. Precast Concrete Coping Stone with Drip Throating Groove
    # Dimensions: 300 mm wide (20 mm overhang on both faces), 75 mm thick, cambered top
    coping_w = 0.300
    coping_th = 0.075
    z_coping = wall_h + coping_th / 2.0
    y_coping_ctr = wall_th / 2.0
    std.rbox("coping_stone_slab", (L, coping_w, coping_th), (0, y_coping_ctr, z_coping), mat=M["precast_coping"], parent=root, bev=0.004)

    # Coping joints every 1.0 m (V-grooves filled with sealant)
    for jx in (-0.500, 0.500):
        std.rbox(f"coping_joint_{jx}", (0.008, coping_w + 0.004, coping_th + 0.004),
                 (jx, y_coping_ctr, z_coping), mat=M["mosaic_mortar"], parent=root, bev=0.001)

    # Underside Drip Throating Grooves (10x10 mm grooves on inner and outer overhangs)
    # Inner overhang underside: Y ≈ -0.010 m, Z = wall_h + 0.005 m
    std.rbox("drip_groove_inner", (L - 0.020, 0.010, 0.008), (0, -0.010, wall_h + 0.004), mat=M["mosaic_mortar"], parent=root)
    # Outer overhang underside: Y ≈ wall_th + 0.010 m
    std.rbox("drip_groove_outer", (L - 0.020, 0.010, 0.008), (0, wall_th + 0.010, wall_h + 0.004), mat=M["mosaic_mortar"], parent=root)

    # 8. Cast Iron Scupper Drain Hopper
    # Located at X = 0.400 m, draining through wall from terrace deck to outside
    x_scupper = 0.400
    # Through-wall scupper sleeve chute (150x100 mm opening)
    std.rbox("scupper_chute", (0.160, wall_th + 0.040, 0.110),
             (x_scupper, wall_th / 2.0, 0.065), mat=M["cast_iron"], parent=root, bev=0.002)
    # Chute opening interior cutout
    std.rbox("scupper_opening_void", (0.130, wall_th + 0.060, 0.080),
             (x_scupper, wall_th / 2.0, 0.065), mat=M["mosaic_mortar"], parent=root)

    # Terrace side strainer grate (angled cast-iron slotted domed grate)
    std.rbox("scupper_strainer_frame", (0.180, 0.015, 0.130),
             (x_scupper, -0.010, 0.075), mat=M["cast_iron"], parent=root, bev=0.002)
    for si in range(5):
        cyl_axis(f"strainer_bar_{si}", 0.004, 0.100, (x_scupper - 0.050 + si * 0.025, -0.012, 0.075),
                 M["cast_iron"], root, axis="Z", verts=12)

    # Exterior Hopper Collector Box (220 x 160 x 260 mm) on outer wall face
    y_hopper = wall_th + 0.080
    z_hopper = 0.040
    std.rbox("hopper_box_body", (0.240, 0.160, 0.260),
             (x_scupper, y_hopper, z_hopper), mat=M["cast_iron"], parent=root, bev=0.004)
    # Decorative flared hopper top rim
    std.rbox("hopper_top_rim", (0.260, 0.180, 0.030),
             (x_scupper, y_hopper, z_hopper + 0.130), mat=M["cast_iron"], parent=root, bev=0.003)
    # Downward rainwater pipe spigot socket (Ø110 mm)
    cyl_axis("hopper_outlet_socket", 0.055, 0.090, (x_scupper, y_hopper, z_hopper - 0.160),
             M["cast_iron"], root, axis="Z", verts=24, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: Cast RCC Parapet with Liquid PU Membrane
def build_concrete_membrane(x_offset, M):
    root = std.root("roof_parapet__concrete_membrane", loc=(x_offset, 0, 0))
    L = 2.000
    wall_th = 0.150  # 150 mm thick cast RCC parapet
    wall_h = 1.100
    deck_depth = 0.800

    # 1. Structural Concrete Roof Slab
    std.rbox("slab_rcc_2", (L, deck_depth + wall_th, 0.150),
             (0, (-deck_depth + wall_th) / 2.0, -0.075), mat=M["concrete_rcc"], parent=root, bev=0.003)

    # 2. Monolithic Cast Reinforced Concrete Parapet Wall
    std.rbox("rcc_parapet_wall", (L, wall_th, wall_h),
             (0, wall_th / 2.0, wall_h / 2.0), mat=M["concrete_rcc"], parent=root, bev=0.004)

    # Chamfered top edge on concrete parapet
    create_prism_x("coping_chamfer_inner", (0.000, wall_h), (0.020, wall_h), (0.000, wall_h - 0.020),
                   L, (0, 0, 0), M["concrete_rcc"], parent=root, bev=0.001)

    # 3. Geotextile Protection & Drainage Layer on Deck
    # Z = 0.000 to 0.010 m
    std.rbox("geotextile_drainage_mat", (L, deck_depth - 0.020, 0.010),
             (0, -deck_depth / 2.0 - 0.010, 0.005), mat=M["geotextile"], parent=root, bev=0.001)

    # 4. Liquid-Applied Elastomeric Polyurethane (PU) Waterproof Coating
    # Continuous deck membrane layer + wall upstand up to Z = 0.300 m
    std.rbox("pu_deck_coating", (L, deck_depth, 0.004),
             (0, -deck_depth / 2.0, 0.012), mat=M["pu_membrane"], parent=root, bev=0.0005)
    std.rbox("pu_wall_upstand", (L, 0.004, 0.300),
             (0, -0.002, 0.150), mat=M["pu_membrane"], parent=root, bev=0.0005)

    # 5. Extruded Aluminium Counter-Flashing Termination Bar
    # 35 x 4 mm aluminium flat bar at Z = 0.300 m along the wall face
    z_term = 0.300
    std.rbox("alum_term_bar", (L, 0.006, 0.035), (0, -0.003, z_term), mat=M["alum_flashing"], parent=root, bev=0.001)
    # Continuous PU sealant bead along top lip
    std.rbox("term_sealant_bead", (L, 0.008, 0.010), (0, -0.002, z_term + 0.020), mat=M["sealant"], parent=root, bev=0.001)

    # Stainless steel expansion anchor screws with neoprene washers at 200 mm centers
    n_screws = int(L / 0.200)
    for si in range(n_screws):
        sx = -L / 2.0 + 0.100 + si * 0.200
        cyl_axis(f"term_screw_hex_{si}", 0.005, 0.006, (sx, -0.007, z_term), M["stainless"], root, axis="Y", verts=6)
        cyl_axis(f"term_washer_{si}", 0.008, 0.002, (sx, -0.006, z_term), M["sealant"], root, axis="Y", verts=12)

    # 6. Twin Ø75 mm Overflow Weep Spouts
    # Placed at Z = 0.080 m to discharge ponding water if primary drains block
    for i_weep, wx in enumerate((-0.450, 0.450)):
        # PVC / Stainless through-wall pipe sleeve extending 120 mm outward past wall
        cyl_axis(f"overflow_pipe_{i_weep}", 0.038, wall_th + 0.160,
                 (wx, wall_th / 2.0 + 0.060, 0.080), M["pvc_weep"], root, axis="Y", verts=24, bev=0.002)
        # Internal void bore
        cyl_axis(f"overflow_bore_{i_weep}", 0.033, wall_th + 0.180,
                 (wx, wall_th / 2.0 + 0.060, 0.080), M["sealant"], root, axis="Y", verts=20)
        # Outer drip-lip ring
        std.torus(f"overflow_drip_ring_{i_weep}", 0.040, 0.004, (wx, wall_th + 0.130, 0.080),
                  mat=M["stainless"], parent=root, rot=(math.pi / 2, 0, 0))

    return root

# ---------------------------------------------------------------- Variant 3: Commercial Upstand with Parapet Railing
def build_commercial_railed(x_offset, M):
    root = std.root("roof_parapet__commercial_railed", loc=(x_offset, 0, 0))
    L = 2.000
    curb_th = 0.200
    curb_h = 0.500  # 500 mm concrete curb
    rail_h = 0.600  # 600 mm railing on top = 1.100 m total barrier height
    deck_depth = 0.800

    # 1. Structural Concrete Roof Slab
    std.rbox("slab_rcc_3", (L, deck_depth + curb_th, 0.150),
             (0, (-deck_depth + curb_th) / 2.0, -0.075), mat=M["concrete_rcc"], parent=root, bev=0.003)

    # 2. Reinforced Concrete Parapet Upstand Curb (500 mm high)
    std.rbox("concrete_upstand_curb", (L, curb_th, curb_h),
             (0, curb_th / 2.0, curb_h / 2.0), mat=M["steel_curb"], parent=root, bev=0.004)

    # 3. Torch-on APP Modified Bitumen Membrane with Mineral Granules
    # Covering deck and rising up the full curb face
    std.rbox("app_deck_membrane", (L, deck_depth, 0.005),
             (0, -deck_depth / 2.0, 0.0025), mat=M["app_bitumen"], parent=root, bev=0.0005)
    std.rbox("app_curb_upstand", (L, 0.005, curb_h - 0.050),
             (0, -0.0025, (curb_h - 0.050) / 2.0), mat=M["app_bitumen"], parent=root, bev=0.0005)
    # 45° Cant strip at base corner (50x50 mm)
    p1 = (0.000, 0.000)
    p2 = (-0.050, 0.000)
    p3 = (0.000, 0.050)
    create_prism_x("app_cant_strip", p1, p2, p3, L, (0, 0, 0), M["app_bitumen"], parent=root, bev=0.002)

    # Curb top flashing termination strip
    std.rbox("curb_term_bar", (L, 0.006, 0.035), (0, -0.003, curb_h - 0.040), mat=M["alum_flashing"], parent=root, bev=0.001)

    # 4. Galvanized Steel Two-Rail Guard Railing (600 mm on top of 500 mm curb = 1.100 m)
    # 3 vertical stanchions at X = -0.750, 0.000, +0.750 m
    # Upright posts: Ø48.3 mm (1.5" NB schedule 40 pipe)
    r_post = 0.024
    r_mid = 0.017  # Ø33.7 mm (1" NB pipe)
    y_post = curb_th / 2.0
    z_base = curb_h

    # Stanchion posts and base fixing plates
    for i_post, px in enumerate((-0.750, 0.000, 0.750)):
        # Upright pipe column from Z = curb_h to curb_h + rail_h
        cyl_axis(f"rail_post_{i_post}", r_post, rail_h,
                 (px, y_post, z_base + rail_h / 2.0), M["galvanized"], root, axis="Z", verts=24, bev=0.002)

        # Welded base mounting flange plate (140 x 140 x 10 mm)
        std.rbox(f"post_base_flange_{i_post}", (0.140, 0.140, 0.010),
                 (px, y_post, z_base + 0.005), mat=M["galvanized"], parent=root, bev=0.002)

        # 4x M12 Stainless Chemical Anchor Bolts with hex nuts
        for ax, ay in ((-0.045, -0.045), (-0.045, 0.045), (0.045, -0.045), (0.045, 0.045)):
            cyl_axis(f"anchor_nut_{i_post}_{ax}_{ay}", 0.010, 0.012,
                     (px + ax, y_post + ay, z_base + 0.016), M["stainless"], root, axis="Z", verts=6)
            cyl_axis(f"anchor_stud_{i_post}_{ax}_{ay}", 0.006, 0.010,
                     (px + ax, y_post + ay, z_base + 0.026), M["stainless"], root, axis="Z", verts=12)

    # Continuous Top Handrail: Ø48.3 mm pipe at Z = curb_h + rail_h (1.100 m)
    cyl_axis("top_handrail", r_post, L, (0, y_post, z_base + rail_h), M["galvanized"], root, axis="X", verts=24, bev=0.002)
    # End decorative caps
    for ex in (-L / 2.0, L / 2.0):
        cyl_axis(f"top_rail_cap_{ex}", r_post + 0.002, 0.008, (ex, y_post, z_base + rail_h), M["galvanized"], root, axis="X", verts=24)

    # Mid-Rail: Ø33.7 mm pipe at Z = curb_h + 0.300 m (0.800 m total elevation)
    cyl_axis("mid_guard_rail", r_mid, L, (0, y_post, z_base + 0.300), M["galvanized"], root, axis="X", verts=20, bev=0.002)

    # 5. Horizontal Rainwater Drainage Box Spout / Scupper Chute
    # Galvanized steel through-wall rectangular chute (150 x 80 mm) at X = -0.350 m, Z = 0.040 m
    std.rbox("box_spout_chute", (0.160, curb_th + 0.180, 0.090),
             (-0.350, curb_th / 2.0 + 0.070, 0.045), mat=M["galvanized"], parent=root, bev=0.002)
    std.rbox("box_spout_bore", (0.140, curb_th + 0.200, 0.070),
             (-0.350, curb_th / 2.0 + 0.070, 0.045), mat=M["mosaic_mortar"], parent=root)
    # Flanged intake plate on roof side
    std.rbox("box_spout_intake_flange", (0.200, 0.008, 0.130),
             (-0.350, -0.004, 0.045), mat=M["galvanized"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building roof_parapet (3 variants)...")
    # Position variants centered along X: -2.6 m, 0.0 m, +2.6 m
    r_brick   = build_brick_coping_mosaic(-2.600, M)
    r_concr   = build_concrete_membrane(   0.000, M)
    r_railed  = build_commercial_railed(   2.600, M)
    roots = [r_brick, r_concr, r_railed]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total roof_parapet tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("roof_parapet", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.15)
    elapsed = time.time() - t0
    print(f"FINISHED roof_parapet: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
