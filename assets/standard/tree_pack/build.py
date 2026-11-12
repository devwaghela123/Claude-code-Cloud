"""AVITOR Standard Kit: tree_pack (Tier 4 Exterior & Landscape, asset #93).
Architectural Indian tropical trees, avenue royal palms, and curated courtyard/patio specimen planters.

Variants:
  1. tropical_gulmohar_plumeria_cluster: Iconic Indian tropical landscape cluster featuring a flowering
     Royal Poinciana / Gulmohar tree (Delonix regia, ~4.5 m H) with buttressed trunk, spreading umbrella
     branches, bipinnate fern-like foliage clouds, and vibrant scarlet-orange blossom clusters, paired with
     a sculpted Plumeria / Frangipani tree (Plumeria alba, ~2.2 m H) with fleshy dichotomous branches and
     white/yellow-centered flower clusters in a raised chiseled dressed laterite/granite stone planter bed
     with dark mulched soil, groundcover ferns, and recessed brass landscape uplights.
  2. royal_palm_avenue_pair: Pair of architectural Roystonea regia (Cuban / Indian Royal Palms, ~6.5 m H
     & ~5.9 m H) with smooth subtly-ringed grey columnar trunks (slight central bulge), prominent glossy
     emerald-green crownshafts, and 14 arching pinnate fronds per palm with compound leaflet geometry,
     set in a double granite cobblestone plaza plinth with circular cast-iron slotted tree grates and
     flush brass LED uplights.
  3. potted_ficus_monstera_set: Curated trio of architectural entrance / patio specimen planters:
     - Large handcrafted heavy terracotta amphora planter (Ø680 x 620 mm) with multi-stem Ficus lyrata
       (Fiddle-leaf fig, ~2.35 m H) featuring sculpted violin-shaped glossy leaves with prominent pale veins.
     - Tall fluted matte charcoal ceramic cylinder planter (Ø480 x 580 mm) with braided-stem Schefflera
       arboricola (Umbrella tree, ~1.95 m H) and whorled palmately compound leaflets.
     - Wide ribbed warm sandstone planter bowl (Ø560 x 440 mm) with Monstera deliciosa (Swiss cheese plant,
       ~1.65 m H) featuring fenestrated heart-shaped leaves, aerial roots, and cedar moss pole.

Sources:
  - Krishen, Pradip (2006). Trees of Delhi: A Field Guide (Delonix regia, Roystonea regia, Plumeria alba).
  - CPWD Horticulture & Landscape Design Manual (Avenue Palm Spacing, Tree Grate & Planter Curb Standards).
  - WSatu / ACO Cast Iron Tree Grates (Ø1200 mm Two-Piece Slotted Ductile Iron Tree Grate Spec).
  - Architectural Pottery & Planter Standards (Terracotta, Fluted Ceramic, & Dressed Stone Curbs).

Origin: (0, 0, 0) at floor/ground centre per variant. Front faces -Y. Metres, Z up.
Run: cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/tree_pack/build.py"
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

PI = math.pi

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=20, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, PI / 2, 0)
        elif axis == "Y":
            rot = (PI / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def sweep_tapered(name, pts, radii, mat, parent, nseg=12, cap_start=True, cap_end=True):
    """Sweeps a tapered circular profile along 3D point list `pts` with per-point radius `radii`."""
    n = len(pts)
    P = [Vector(p) for p in pts]
    T = []
    for i in range(n):
        if i == 0:
            t = P[1] - P[0]
        elif i == n - 1:
            t = P[-1] - P[-2]
        else:
            t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
        T.append(t.normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = T[0].cross(up).normalized()
    bm = bmesh.new()
    rings = []
    for i in range(n):
        if i > 0:
            ax = T[i - 1].cross(T[i])
            if ax.length > 1e-7:
                N = Quaternion(ax.normalized(), T[i - 1].angle(T[i])) @ N
        N = (N - T[i] * N.dot(T[i])).normalized()
        Bv = T[i].cross(N)
        r = radii[i]
        ring = [
            bm.verts.new(P[i] + (N * math.cos(2 * PI * k / nseg) + Bv * math.sin(2 * PI * k / nseg)) * r)
            for k in range(nseg)
        ]
        rings.append(ring)
    for i in range(n - 1):
        for k in range(nseg):
            q = (k + 1) % nseg
            bm.faces.new((rings[i][k], rings[i][q], rings[i + 1][q], rings[i + 1][k]))
    if cap_start and radii[0] > 1e-4:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end and radii[-1] > 1e-4:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return std._mesh_obj(name, bm, mat, parent, smooth=True)

def make_foliage_dome_mesh(name, rx, ry, rz, mat, seed=0):
    """Creates a sculpted organic foliage cloud/canopy cluster mesh with faceted botanical leaf-clump displacement."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for idx, v in enumerate(bm.verts):
        x, y, z = v.co.x, v.co.y, v.co.z
        # Flatten underside slightly like real umbrella tree foliage pads
        if z < 0:
            z *= 0.55
        # Deterministic botanical clumping ripple
        rip = 1.0 + 0.14 * math.sin(4.7 * x + seed) * math.cos(5.1 * y - seed) + 0.08 * math.sin(7.3 * z + 2 * seed)
        v.co = Vector((x * rx * rip, y * ry * rip, z * rz * rip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    return me

def make_palm_frond_mesh(name, length, width, arch_drop, n_leaflets, mat_rachis, mat_leaf):
    """Builds a single realistic arching pinnate Royal Palm frond mesh (rachis spine + V-folded leaflets)."""
    bm = bmesh.new()
    # Material slot 0 = rachis, slot 1 = leaflet
    n_spine = 14
    spine_pts = []
    spine_dirs = []
    for i in range(n_spine + 1):
        u = i / n_spine
        # Arching parabolic curve with slight upward rise then graceful droop
        y = u * length
        z = 0.38 * length * math.sin(u * PI * 0.62) - arch_drop * (u ** 2.1)
        spine_pts.append(Vector((0, y, z)))
    for i in range(n_spine + 1):
        if i == 0:
            t = spine_pts[1] - spine_pts[0]
        elif i == n_spine:
            t = spine_pts[-1] - spine_pts[-2]
        else:
            t = spine_pts[i + 1] - spine_pts[i - 1]
        spine_dirs.append(t.normalized())

    # Rachis stem (hexagonal cross-section tapering toward tip)
    rings = []
    for i in range(n_spine + 1):
        u = i / n_spine
        r = 0.022 * (1.0 - 0.82 * u)
        P = spine_pts[i]
        T = spine_dirs[i]
        up = Vector((0, 0, 1))
        nx = T.cross(up).normalized()
        nz = nx.cross(T).normalized()
        ring = []
        for k in range(6):
            ang = 2 * PI * k / 6
            v = bm.verts.new(P + (nx * math.cos(ang) + nz * math.sin(ang)) * r)
            ring.append(v)
        rings.append(ring)
    for i in range(n_spine):
        for k in range(6):
            q = (k + 1) % 6
            f = bm.faces.new((rings[i][k], rings[i][q], rings[i + 1][q], rings[i + 1][k]))
            f.material_index = 0

    # Pinnate leaflets along both sides of the rachis (plumose / 2-rank arrangement)
    for k in range(2, n_leaflets):
        u = k / n_leaflets
        # Interpolate spine position
        sf = u * n_spine
        i0 = min(n_spine - 1, int(sf))
        frac = sf - i0
        P = spine_pts[i0].lerp(spine_pts[i0 + 1], frac)
        T = spine_dirs[i0].lerp(spine_dirs[i0 + 1], frac).normalized()
        nx = T.cross(Vector((0, 0, 1))).normalized()
        nz = nx.cross(T).normalized()

        # Leaflet length envelope (shorter at base and tip, fullest in middle)
        env = math.sin(u * PI) ** 0.65
        l_len = (width * 0.55) * env
        if l_len < 0.05:
            continue
        l_wid = 0.024 * (0.7 + 0.3 * env)
        swept = T * (l_len * 0.38)  # leaflets angle forward toward frond tip

        for side in (-1, 1):
            # Alternate slight V-elevation (Royal palms have plumose multi-plane leaflets)
            elev = 0.18 if (k % 2 == 0) else -0.05
            dir_out = (nx * side * 0.88 + nz * elev).normalized()
            p0 = P + nx * (side * 0.006)
            p_mid = p0 + dir_out * (l_len * 0.52) + swept * 0.45 + Vector((0, 0, 0.015))
            p_tip = p0 + dir_out * l_len + swept - Vector((0, 0, 0.055 * l_len))

            v_b1 = bm.verts.new(p0 - T * (l_wid * 0.45))
            v_b2 = bm.verts.new(p0 + T * (l_wid * 0.45))
            v_m1 = bm.verts.new(p_mid - T * (l_wid * 0.55) + nz * 0.006)
            v_m2 = bm.verts.new(p_mid + T * (l_wid * 0.55) - nz * 0.004)
            v_tip = bm.verts.new(p_tip)

            f1 = bm.faces.new((v_b1, v_b2, v_m2, v_m1))
            f2 = bm.faces.new((v_m1, v_m2, v_tip))
            f1.material_index = 1
            f2.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat_rachis)
    me.materials.append(mat_leaf)
    return me

def make_fiddle_leaf_mesh(name, length, width, mat):
    """Sculpted Ficus lyrata (Fiddle-leaf fig) violin/lyre-shaped leaf with wavy margin and midrib."""
    bm = bmesh.new()
    # Create a 2D profiled leaf grid with violin waist pinch
    ny = 7
    pts_profile = [
        (0.00, 0.08),
        (0.18, 0.58),
        (0.38, 0.72),
        (0.52, 0.52),  # Characteristic fiddle waist constriction
        (0.72, 0.96),
        (0.88, 1.00),
        (0.96, 0.65),
        (1.00, 0.05),
    ]
    rows = []
    for idx, (u, w_fac) in enumerate(pts_profile):
        y = u * length
        w = (width * 0.5) * w_fac
        # Slight upward arch along midrib and wavy edge undulation
        z_mid = 0.025 * length * math.sin(u * PI) - 0.015 * length * (u ** 2)
        z_edge = z_mid + 0.012 * width + 0.006 * math.sin(u * 4 * PI)
        vL = bm.verts.new((-w, y, z_edge))
        vC = bm.verts.new((0.0, y, z_mid))
        vR = bm.verts.new((w, y, z_edge))
        rows.append((vL, vC, vR))
    for i in range(len(rows) - 1):
        aL, aC, aR = rows[i]
        bL, bC, bR = rows[i + 1]
        bm.faces.new((aL, aC, bC, bL))
        bm.faces.new((aC, aR, bR, bC))
    # Short petiole stem at base
    vp0 = bm.verts.new((-0.003, -0.035, -0.008))
    vp1 = bm.verts.new((0.003, -0.035, -0.008))
    bm.faces.new((vp0, vp1, rows[0][2], rows[0][0]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0018)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return me

def make_monstera_leaf_mesh(name, length, width, mat):
    """Sculpted Monstera deliciosa heart-shaped leaf with deep lateral fenestrations (splits)."""
    bm = bmesh.new()
    # Central midrib strip + 4 fenestrated lateral lobes per side
    lobe_specs = [
        (0.12, 0.26, 0.72),
        (0.30, 0.48, 0.96),
        (0.52, 0.70, 1.00),
        (0.74, 0.90, 0.78),
    ]
    # Midrib central spine quads
    n_sp = 6
    mid_verts = []
    for i in range(n_sp + 1):
        u = i / n_sp
        y = u * length
        z = 0.02 * length * math.sin(u * PI) - 0.03 * length * (u ** 2)
        mw = 0.012 * (1.0 - 0.5 * u)
        vL = bm.verts.new((-mw, y, z))
        vR = bm.verts.new((mw, y, z))
        mid_verts.append((vL, vR, y, z))
    for i in range(n_sp):
        bm.faces.new((mid_verts[i][0], mid_verts[i][1], mid_verts[i + 1][1], mid_verts[i + 1][0]))

    # Lateral fenestrated lobes
    for u0, u1, w_scale in lobe_specs:
        y0 = u0 * length
        y1 = u1 * length
        ym = 0.5 * (y0 + y1)
        z0 = 0.02 * length * math.sin(u0 * PI) - 0.03 * length * (u0 ** 2)
        z1 = 0.02 * length * math.sin(u1 * PI) - 0.03 * length * (u1 ** 2)
        w_out = (width * 0.5) * w_scale
        for side in (-1, 1):
            x_in = side * 0.010
            x_mid = side * (w_out * 0.65)
            x_tip = side * w_out
            vb0 = bm.verts.new((x_in, y0, z0))
            vb1 = bm.verts.new((x_in, y1, z1))
            vm0 = bm.verts.new((x_mid, y0 + 0.015, z0 + 0.008))
            vm1 = bm.verts.new((x_mid, y1 + 0.025, z1 + 0.008))
            vt = bm.verts.new((x_tip, ym + 0.035, 0.5 * (z0 + z1) - 0.012))
            if side == 1:
                bm.faces.new((vb0, vm0, vm1, vb1))
                bm.faces.new((vm0, vt, vm1))
            else:
                bm.faces.new((vb1, vm1, vm0, vb0))
                bm.faces.new((vm1, vt, vm0))

    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0016)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return me

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    return dict(
        # Barks & stems
        bark_gulmohar=std._principled("tp_bark_gulmohar", S("#5A4D41"), rough=0.84, noise=0.18, bump=0.18),
        bark_plumeria=std._principled("tp_bark_plumeria", S("#746D63"), rough=0.72, noise=0.12, bump=0.10),
        bark_palm=std._principled("tp_bark_royal_palm", S("#8E8B84"), rough=0.70, noise=0.15, bump=0.14),
        crownshaft=std._principled("tp_palm_crownshaft", S("#3B6E2C"), rough=0.32, coat=0.25, noise=0.06),
        bark_ficus=std._principled("tp_bark_ficus", S("#635346"), rough=0.76, noise=0.12, bump=0.10),

        # Foliage greens & tropical blossoms
        leaf_gulmohar=std._principled("tp_leaf_gulmohar", S("#3B6E28"), rough=0.48, sheen=0.15, noise=0.12, bump=0.08),
        blossom_scarlet=std._principled("tp_blossom_scarlet", S("#D9381E"), rough=0.42, sheen=0.20, noise=0.10, bump=0.08),
        blossom_gold=std._principled("tp_blossom_gold", S("#F28500"), rough=0.40, sheen=0.15, noise=0.08),
        leaf_plumeria=std._principled("tp_leaf_plumeria", S("#2A5C24"), rough=0.34, coat=0.20, noise=0.06),
        flower_plumeria=std._principled("tp_flower_plumeria", S("#FAF6E8"), rough=0.35, sheen=0.25, noise=0.04),
        flower_center=std._principled("tp_flower_center", S("#F5B800"), rough=0.40, noise=0.04),
        palm_rachis=std._principled("tp_palm_rachis", S("#4A7729"), rough=0.42, noise=0.08),
        palm_leaflet=std._principled("tp_palm_leaflet", S("#2F6321"), rough=0.36, coat=0.18, noise=0.08),
        leaf_ficus=std._principled("tp_leaf_ficus", S("#234F1E"), rough=0.28, coat=0.35, noise=0.05),
        leaf_schefflera=std._principled("tp_leaf_schefflera", S("#366B2B"), rough=0.32, coat=0.25, noise=0.06),
        leaf_monstera=std._principled("tp_leaf_monstera", S("#1F4B1C"), rough=0.30, coat=0.30, noise=0.05),
        fern_undergrowth=std._principled("tp_fern_undergrowth", S("#467A30"), rough=0.50, noise=0.10),

        # Stone, planters, grates, soil & hardware
        stone_laterite=std._principled("tp_stone_laterite", S("#8C5843"), rough=0.86, noise=0.20, bump=0.16),
        stone_coping=std._principled("tp_stone_coping", S("#A89F91"), rough=0.68, noise=0.12, bump=0.08),
        granite_plaza=std._principled("tp_granite_plaza", S("#7D7B76"), rough=0.72, noise=0.16, bump=0.10),
        granite_curb=std._principled("tp_granite_curb", S("#5E5D59"), rough=0.65, noise=0.12, bump=0.08),
        cast_iron=std._principled("tp_cast_iron_grate", S("#2A2C2E"), rough=0.52, metal=0.82, noise=0.10, bump=0.08),
        terracotta=std._principled("tp_terracotta", S("#B85D3B"), rough=0.68, noise=0.12, bump=0.08),
        ceramic_charcoal=std._principled("tp_ceramic_charcoal", S("#2D3033"), rough=0.38, coat=0.15, noise=0.05),
        ceramic_sand=std._principled("tp_ceramic_sand", S("#C8B9A6"), rough=0.58, noise=0.10, bump=0.06),
        soil_mulch=std._principled("tp_soil_mulch", S("#2E231C"), rough=0.92, noise=0.22, bump=0.20),
        pebbles_white=std._principled("tp_pebbles_white", S("#D8D3C8"), rough=0.75, noise=0.18, bump=0.15),
        coir_pole=std._principled("tp_coir_pole", S("#6E4E32"), rough=0.88, noise=0.20, bump=0.18),
        brass=std.M("brass"),
        led_warm=std._principled("tp_led_warm", (1, 0.95, 0.82), rough=0.2, emis=(1, 0.92, 0.72), emis_s=5.0, noise=0.0),
    )

# ---------------------------------------------------------------- Variant 1: tropical_gulmohar_plumeria_cluster
def build_tropical_cluster(cx, M):
    """Variant 1: Iconic Indian tropical landscape cluster (~4.5 m H Gulmohar + ~2.2 m H Plumeria)
    in a raised stone planter bed with coping, mulch, ferns, and brass uplights.
    """
    root = std.root("tree_pack__tropical_gulmohar_plumeria_cluster", loc=(cx, 0, 0))

    # 1. Raised Dressed Stone Planter Bed (2.80 m W x 1.85 m D x 0.48 m H)
    w_bed, d_bed, h_bed = 2.80, 1.85, 0.45
    wall_t = 0.18
    # Base plinth skirt
    std.rbox("planter_base_skirt", (w_bed + 0.06, d_bed + 0.06, 0.08), (0, 0, 0.04),
             mat=M["granite_curb"], parent=root, bev=0.004)
    # Four stone masonry walls
    std.rbox("planter_wall_front", (w_bed, wall_t, h_bed - 0.06), (0, -d_bed / 2 + wall_t / 2, 0.04 + (h_bed - 0.06) / 2),
             mat=M["stone_laterite"], parent=root, bev=0.006)
    std.rbox("planter_wall_back", (w_bed, wall_t, h_bed - 0.06), (0, d_bed / 2 - wall_t / 2, 0.04 + (h_bed - 0.06) / 2),
             mat=M["stone_laterite"], parent=root, bev=0.006)
    std.rbox("planter_wall_left", (wall_t, d_bed - 2 * wall_t, h_bed - 0.06), (-w_bed / 2 + wall_t / 2, 0, 0.04 + (h_bed - 0.06) / 2),
             mat=M["stone_laterite"], parent=root, bev=0.006)
    std.rbox("planter_wall_right", (wall_t, d_bed - 2 * wall_t, h_bed - 0.06), (w_bed / 2 - wall_t / 2, 0, 0.04 + (h_bed - 0.06) / 2),
             mat=M["stone_laterite"], parent=root, bev=0.006)

    # Overhanging bullnose sandstone coping slabs on top of planter walls
    cope_w = 0.24
    cope_h = 0.055
    z_cope = h_bed + cope_h / 2 - 0.02
    std.rbox("planter_coping_front", (w_bed + 0.08, cope_w, cope_h), (0, -d_bed / 2 + wall_t / 2, z_cope),
             mat=M["stone_coping"], parent=root, bev=0.008)
    std.rbox("planter_coping_back", (w_bed + 0.08, cope_w, cope_h), (0, d_bed / 2 - wall_t / 2, z_cope),
             mat=M["stone_coping"], parent=root, bev=0.008)
    std.rbox("planter_coping_left", (cope_w, d_bed - 2 * cope_w + 0.08, cope_h), (-w_bed / 2 + wall_t / 2, 0, z_cope),
             mat=M["stone_coping"], parent=root, bev=0.008)
    std.rbox("planter_coping_right", (cope_w, d_bed - 2 * cope_w + 0.08, cope_h), (w_bed / 2 - wall_t / 2, 0, z_cope),
             mat=M["stone_coping"], parent=root, bev=0.008)

    # Mulched Soil Bed inside planter
    z_soil = 0.38
    std.rbox("planter_soil_bed", (w_bed - 2 * wall_t + 0.02, d_bed - 2 * wall_t + 0.02, z_soil),
             (0, 0, z_soil / 2), mat=M["soil_mulch"], parent=root, bev=0.005)

    # 2. Royal Poinciana / Gulmohar Tree (Delonix regia, ~4.50 m total height)
    # Positioned slightly left-rear (-0.42, 0.12)
    gx, gy = -0.42, 0.12
    # Main trunk rising from soil with buttress flares and leaning gracefully
    trunk_pts = [
        (gx, gy, z_soil - 0.05),
        (gx - 0.02, gy - 0.01, 0.95),
        (gx - 0.06, gy + 0.03, 1.55),
        (gx - 0.03, gy + 0.02, 2.15),
    ]
    trunk_r = [0.22, 0.16, 0.135, 0.11]
    sweep_tapered("gulmohar_trunk", trunk_pts, trunk_r, M["bark_gulmohar"], root, nseg=14)

    # Surface root buttresses flaring into soil
    for k in range(5):
        ang = 2 * PI * k / 5 + 0.2
        dx, dy = math.cos(ang), math.sin(ang)
        r_pts = [
            (gx + dx * 0.12, gy + dy * 0.12, 0.72),
            (gx + dx * 0.24, gy + dy * 0.24, 0.46),
            (gx + dx * 0.42, gy + dy * 0.42, z_soil - 0.02),
        ]
        sweep_tapered(f"gulmohar_buttress_{k}", r_pts, [0.065, 0.055, 0.025], M["bark_gulmohar"], root, nseg=8)

    # Spreading Umbrella Primary & Secondary Branches
    branch_defs = [
        # (end_x, end_y, end_z, mid_x, mid_y, mid_z, r0, r1)
        (-1.45, -0.48, 3.35, -0.82, -0.20, 2.75, 0.085, 0.032),
        (-1.25, 0.68, 3.55, -0.75, 0.38, 2.85, 0.082, 0.030),
        (-0.15, -0.78, 3.65, -0.10, -0.35, 2.95, 0.080, 0.028),
        (0.55, 0.55, 3.75, 0.18, 0.28, 3.00, 0.085, 0.032),
        (0.72, -0.25, 3.45, 0.25, -0.10, 2.82, 0.075, 0.028),
        (-0.35, 0.12, 4.05, -0.25, 0.08, 3.20, 0.078, 0.026),
    ]
    canopy_nodes = []
    for idx, (ex, ey, ez, mx, my, mz, r0, r1) in enumerate(branch_defs):
        b_pts = [
            (gx - 0.03, gy + 0.02, 2.08),
            (mx, my, mz),
            (ex, ey, ez),
        ]
        sweep_tapered(f"gulmohar_branch_{idx}", b_pts, [r0, 0.55 * (r0 + r1), r1], M["bark_gulmohar"], root, nseg=10)
        canopy_nodes.append((ex, ey, ez))
        # Forked sub-branches
        for sub_i, s_ang in enumerate((-0.45, 0.45)):
            sx = ex + 0.45 * math.cos(idx * 1.1 + s_ang)
            sy = ey + 0.45 * math.sin(idx * 1.1 + s_ang)
            sz = ez + 0.22
            sweep_tapered(f"gulmohar_subbranch_{idx}_{sub_i}", [(ex, ey, ez), (sx, sy, sz)], [r1, 0.015],
                          M["bark_gulmohar"], root, nseg=8)
            canopy_nodes.append((sx, sy, sz))

    # Umbrella Foliage Pads & Scarlet-Orange Royal Poinciana Blossom Clusters
    me_fol = make_foliage_dome_mesh("gulmohar_fol_pad", 0.58, 0.52, 0.26, M["leaf_gulmohar"], seed=1)
    me_scarlet = make_foliage_dome_mesh("gulmohar_scarlet_pad", 0.46, 0.42, 0.22, M["blossom_scarlet"], seed=3)
    me_gold = make_foliage_dome_mesh("gulmohar_gold_pad", 0.34, 0.32, 0.18, M["blossom_gold"], seed=5)

    for idx, (nx, ny, nz) in enumerate(canopy_nodes):
        # Green bipinnate foliage cloud
        ob_f = bpy.data.objects.new(f"gulmohar_foliage_{idx}", me_fol)
        ob_f.location = (nx, ny, nz + 0.06)
        ob_f.rotation_euler = (0.08 * math.sin(idx), 0.08 * math.cos(idx), idx * 0.7)
        s = 0.85 + 0.25 * ((idx % 3) / 2.0)
        ob_f.scale = (s, s, s)
        std._link(ob_f, root)

        # Vibrant scarlet-red flower dome crowning the foliage pad
        ob_b = bpy.data.objects.new(f"gulmohar_blossom_{idx}", me_scarlet)
        ob_b.location = (nx + 0.06 * math.cos(idx), ny + 0.06 * math.sin(idx), nz + 0.22)
        ob_b.rotation_euler = (0, 0, idx * 1.3)
        ob_b.scale = (s * 0.95, s * 0.95, s * 0.92)
        std._link(ob_b, root)

        # Secondary golden-orange flame highlight cluster on alternating nodes
        if idx % 2 == 0:
            ob_g = bpy.data.objects.new(f"gulmohar_gold_highlight_{idx}", me_gold)
            ob_g.location = (nx - 0.12 * math.sin(idx), ny + 0.12 * math.cos(idx), nz + 0.30)
            ob_g.rotation_euler = (0, 0, idx * 2.1)
            std._link(ob_g, root)

    # Crown apex canopy pad reaching ~4.50 m H
    ob_apex = bpy.data.objects.new("gulmohar_apex_canopy", me_fol)
    ob_apex.location = (-0.30, 0.05, 4.18)
    ob_apex.scale = (1.25, 1.15, 1.05)
    std._link(ob_apex, root)
    ob_apex_fl = bpy.data.objects.new("gulmohar_apex_blossom", me_scarlet)
    ob_apex_fl.location = (-0.28, 0.04, 4.35)
    ob_apex_fl.scale = (1.20, 1.10, 0.95)
    std._link(ob_apex_fl, root)

    # 3. Sculpted Plumeria / Frangipani Tree (Plumeria alba, ~2.20 m H) on right side of planter bed
    px, py = 0.68, -0.10
    p_trunk = [
        (px, py, z_soil - 0.04),
        (px + 0.04, py - 0.03, 0.82),
        (px + 0.08, py - 0.05, 1.22),
    ]
    sweep_tapered("plumeria_trunk", p_trunk, [0.095, 0.072, 0.058], M["bark_plumeria"], root, nseg=12)

    # Fleshy dichotomous swollen branch forks characteristic of Frangipani
    p_forks = [
        (px + 0.42, py - 0.32, 1.78, px + 0.24, py - 0.18, 1.48),
        (px + 0.38, py + 0.28, 1.88, px + 0.22, py + 0.12, 1.52),
        (px - 0.12, py - 0.35, 1.72, px - 0.02, py - 0.20, 1.45),
        (px + 0.05, py + 0.32, 1.95, px + 0.06, py + 0.14, 1.58),
        (px + 0.18, py - 0.02, 2.08, px + 0.12, py - 0.03, 1.68),
    ]
    me_pleaf = make_fiddle_leaf_mesh("plumeria_leaf_mesh", 0.32, 0.11, M["leaf_plumeria"])
    for f_idx, (fx, fy, fz, mx, my, mz) in enumerate(p_forks):
        sweep_tapered(f"plumeria_branch_{f_idx}", [(px + 0.08, py - 0.05, 1.20), (mx, my, mz), (fx, fy, fz)],
                      [0.048, 0.036, 0.026], M["bark_plumeria"], root, nseg=10)
        # Terminal rosette of glossy lance-shaped Plumeria leaves (8 leaves per branch tip)
        for lk in range(8):
            lang = 2 * PI * lk / 8 + f_idx * 0.4
            tilt = math.radians(32 + 12 * (lk % 2))
            ob_pl = bpy.data.objects.new(f"plumeria_leaf_{f_idx}_{lk}", me_pleaf)
            ob_pl.location = (fx, fy, fz)
            ob_pl.rotation_euler = Euler((tilt, 0, lang), "XYZ")
            std._link(ob_pl, root)
        # White & golden-centered Plumeria cymose flower cluster at branch tip
        for fl_k in range(5):
            fl_a = 2 * PI * fl_k / 5
            fl_pos = (fx + 0.045 * math.cos(fl_a), fy + 0.045 * math.sin(fl_a), fz + 0.055)
            cyl_axis(f"plumeria_fl_corolla_{f_idx}_{fl_k}", 0.028, 0.008, fl_pos, M["flower_plumeria"], root, verts=10, bev=0.002)
            cyl_axis(f"plumeria_fl_eye_{f_idx}_{fl_k}", 0.010, 0.010, (fl_pos[0], fl_pos[1], fl_pos[2] + 0.002),
                     M["flower_center"], root, verts=8, bev=0.001)

    # 4. Groundcover Tropical Ferns & Architectural Brass Uplights in Planter Bed
    me_fern = make_foliage_dome_mesh("fern_clump_mesh", 0.28, 0.26, 0.18, M["fern_undergrowth"], seed=9)
    for fk, (fx, fy) in enumerate(((-0.85, -0.25), (-0.10, -0.30), (0.25, 0.28), (-0.75, 0.35), (0.85, 0.25))):
        ob_fn = bpy.data.objects.new(f"groundcover_fern_{fk}", me_fern)
        ob_fn.location = (fx, fy, z_soil + 0.08)
        ob_fn.rotation_euler = (0, 0, fk * 1.1)
        std._link(ob_fn, root)

    # Two adjustable brass spike landscape uplights illuminating trunks
    for uk, (ux, uy, yaw) in enumerate(((-0.15, -0.38, 0.35), (0.48, -0.42, -0.25))):
        cyl_axis(f"uplight_body_{uk}", 0.036, 0.085, (ux, uy, z_soil + 0.055), M["brass"], root,
                 rot=(math.radians(-28), 0, yaw), verts=16, bev=0.002)
        cyl_axis(f"uplight_lens_{uk}", 0.030, 0.006, (ux - 0.015 * math.sin(yaw), uy + 0.015 * math.cos(yaw), z_soil + 0.095),
                 M["led_warm"], root, rot=(math.radians(-28), 0, yaw), verts=16, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 2: royal_palm_avenue_pair
def build_royal_palm_pair(cx, M):
    """Variant 2: Pair of architectural Roystonea regia (Royal Palms, ~6.5 m H & ~5.9 m H)
    with smooth grey ringed trunks, prominent emerald crownshafts, and arching pinnate fronds
    in circular cast-iron tree grates set within a granite plaza plinth.
    """
    root = std.root("tree_pack__royal_palm_avenue_pair", loc=(cx, 0, 0))

    # 1. Granite Plaza Paving Slab & Curb Base (3.40 m W x 1.75 m D x 0.14 m H)
    w_plaza, d_plaza, h_plaza = 3.40, 1.75, 0.14
    std.rbox("plaza_granite_base", (w_plaza, d_plaza, h_plaza), (0, 0, h_plaza / 2),
             mat=M["granite_plaza"], parent=root, bev=0.006)
    std.rbox("plaza_perimeter_curb", (w_plaza + 0.04, d_plaza + 0.04, 0.04), (0, 0, h_plaza - 0.015),
             mat=M["granite_curb"], parent=root, bev=0.004)

    # Shared frond mesh for Royal Palms (high botanical detail, instanced across both palms)
    me_frond_upper = make_palm_frond_mesh("royal_palm_frond_upper", 1.85, 0.72, 0.35, 22, M["palm_rachis"], M["palm_leaflet"])
    me_frond_lower = make_palm_frond_mesh("royal_palm_frond_lower", 1.95, 0.76, 0.68, 22, M["palm_rachis"], M["palm_leaflet"])

    # Build 2 Royal Palms at x = -0.95 m (6.50 m tall) and x = +0.95 m (5.95 m tall)
    palm_specs = [
        ("L", -0.95, 0.0, 6.50, 0.235),
        ("R", 0.95, 0.0, 5.95, 0.215),
    ]
    for tag, px, py, h_total, r_base in palm_specs:
        # 2. Circular Cast-Iron Slotted Tree Grate (Ø1240 mm) & Granite Surround Ring
        z_top = h_plaza + 0.005
        # Recessed soil pit disc
        cyl_axis(f"palm_soil_pit_{tag}", 0.58, 0.02, (px, py, z_top - 0.006), M["soil_mulch"], root, verts=32, bev=0.001)
        # Outer granite collar ring
        std.torus(f"palm_granite_collar_{tag}", 0.64, 0.035, (px, py, z_top), mat=M["granite_curb"], parent=root, major=36, minor=8)
        # Cast-iron tree grate concentric rings
        for gr_r in (0.28, 0.38, 0.48, 0.57):
            std.torus(f"tree_grate_ring_{tag}_{gr_r:.2f}", gr_r, 0.012, (px, py, z_top + 0.004),
                      mat=M["cast_iron"], parent=root, major=32, minor=6)
        # Radial grate ribs (12 ribs)
        for rk in range(12):
            ra = 2 * PI * rk / 12
            rm = 0.425
            std.rbox(f"tree_grate_rib_{tag}_{rk}", (0.31, 0.018, 0.016),
                     (px + rm * math.cos(ra), py + rm * math.sin(ra), z_top + 0.004),
                     mat=M["cast_iron"], parent=root, rot=(0, 0, ra), bev=0.002)

        # Two recessed flush brass LED uplights per tree grate
        for uk, ua in enumerate((-0.8, 2.3)):
            ux = px + 0.43 * math.cos(ua)
            uy = py + 0.43 * math.sin(ua)
            cyl_axis(f"palm_uplight_bezel_{tag}_{uk}", 0.042, 0.012, (ux, uy, z_top + 0.008), M["brass"], root, verts=16, bev=0.002)
            cyl_axis(f"palm_uplight_lens_{tag}_{uk}", 0.030, 0.006, (ux, uy, z_top + 0.012), M["led_warm"], root, verts=16, bev=0.001)

        # 3. Roystonea regia Columnar Grey Trunk (with characteristic subtle mid-height swelling & leaf-scar rings)
        z_trunk_top = h_total - 2.15
        z_crown_top = h_total - 0.95
        n_t = 16
        t_pts = []
        t_rad = []
        for i in range(n_t + 1):
            u = i / n_t
            z = z_top + u * (z_trunk_top - z_top)
            # Roystonea regia profile: flared base, slight fusiform bulge at u ~ 0.48, narrowing below crownshaft
            flare = 0.045 * ((1.0 - u) ** 4)
            bulge = 0.024 * math.sin(u * PI) ** 1.4
            r = r_base * (0.68 + 0.12 * (1.0 - u)) + flare + bulge
            # Subtle organic sway
            dx = 0.035 * math.sin(u * PI) * (1 if tag == "L" else -1)
            t_pts.append((px + dx, py, z))
            t_rad.append(r)
        sweep_tapered(f"royal_palm_trunk_{tag}", t_pts, t_rad, M["bark_palm"], root, nseg=20)

        # Subtle horizontal leaf-scar rings along trunk
        for rk in range(1, 14):
            u = rk / 14.5
            idx_f = int(u * n_t)
            r_ring = t_rad[idx_f] + 0.002
            p_ring = t_pts[idx_f]
            std.torus(f"palm_scar_ring_{tag}_{rk}", r_ring, 0.0035, p_ring, mat=M["bark_palm"], parent=root, major=24, minor=6)

        # 4. Prominent Smooth Glossy Green Crownshaft (1.20 m tall tubular leaf base sheath)
        cs_pts = []
        cs_rad = []
        r_cs_base = t_rad[-1] * 1.04
        for i in range(9):
            u = i / 8
            z = z_trunk_top + u * (z_crown_top - z_trunk_top)
            r = r_cs_base * (1.0 + 0.06 * math.sin(u * PI) - 0.14 * u)
            cs_pts.append((px, py, z))
            cs_rad.append(r)
        sweep_tapered(f"royal_palm_crownshaft_{tag}", cs_pts, cs_rad, M["crownshaft"], root, nseg=20)

        # Emerging central spear leaf spike at apex
        cyl_axis(f"palm_spear_leaf_{tag}", 0.022, 0.85, (px, py, z_crown_top + 0.40), M["palm_rachis"], root, verts=10, bev=0.002)

        # 5. Crown of 14 Arching Pinnate Fronds (2 tiers: 7 lower drooping fronds + 7 upper ascending fronds)
        for fk in range(7):
            az = 2 * PI * fk / 7 + (0.25 if tag == "R" else 0.0)
            ob_fl = bpy.data.objects.new(f"palm_frond_low_{tag}_{fk}", me_frond_lower)
            ob_fl.location = (px, py, z_crown_top - 0.06)
            ob_fl.rotation_euler = Euler((math.radians(14), 0, az), "XYZ")
            std._link(ob_fl, root)

        for fk in range(7):
            az = 2 * PI * (fk + 0.5) / 7 + (0.25 if tag == "R" else 0.0)
            ob_fu = bpy.data.objects.new(f"palm_frond_high_{tag}_{fk}", me_frond_upper)
            ob_fu.location = (px, py, z_crown_top + 0.02)
            ob_fu.rotation_euler = Euler((math.radians(36), 0, az), "XYZ")
            std._link(ob_fu, root)

    return root

# ---------------------------------------------------------------- Variant 3: potted_ficus_monstera_set
def build_potted_specimen_set(cx, M):
    """Variant 3: Curated trio of architectural patio/entrance planter specimens (~1.65 - 2.35 m H):
    1. Heavy terracotta planter + Ficus lyrata (Fiddle-leaf fig, ~2.35 m H)
    2. Fluted charcoal ceramic cylinder pot + Schefflera arboricola (Umbrella tree, ~1.95 m H)
    3. Ribbed sandstone planter bowl + Monstera deliciosa (Swiss cheese plant, ~1.65 m H)
    """
    root = std.root("tree_pack__potted_ficus_monstera_set", loc=(cx, 0, 0))

    # Shared leaf meshes
    me_fiddle = make_fiddle_leaf_mesh("ficus_lyrata_leaf", 0.34, 0.21, M["leaf_ficus"])
    me_scheff = make_fiddle_leaf_mesh("schefflera_leaflet", 0.14, 0.055, M["leaf_schefflera"])
    me_monstera = make_monstera_leaf_mesh("monstera_deliciosa_leaf", 0.42, 0.34, M["leaf_monstera"])

    # ------------------------------------------------ Specimen A: Ficus lyrata in Terracotta Planter (Left, x = -0.82 m)
    fx, fy = -0.82, 0.0
    # Terracotta Saucer + Heavy Rolled-Rim Amphora Planter (Ø680 x 620 mm H)
    cyl_axis("terracotta_saucer", 0.36, 0.045, (fx, fy, 0.0225), M["terracotta"], root, verts=32, bev=0.004)
    tc_pts = [(fx, fy, 0.03), (fx, fy, 0.18), (fx, fy, 0.42), (fx, fy, 0.58), (fx, fy, 0.62)]
    tc_rad = [0.24, 0.29, 0.33, 0.32, 0.345]
    sweep_tapered("terracotta_planter_body", tc_pts, tc_rad, M["terracotta"], root, nseg=32)
    std.torus("terracotta_rolled_rim", 0.335, 0.024, (fx, fy, 0.615), mat=M["terracotta"], parent=root, major=36, minor=10)
    std.torus("terracotta_belly_band", 0.328, 0.008, (fx, fy, 0.44), mat=M["terracotta"], parent=root, major=36, minor=8)
    cyl_axis("terracotta_soil", 0.31, 0.02, (fx, fy, 0.58), M["soil_mulch"], root, verts=28, bev=0.002)
    cyl_axis("terracotta_pebble_mulch", 0.29, 0.012, (fx, fy, 0.592), M["pebbles_white"], root, verts=28, bev=0.002)

    # Multi-stem Ficus lyrata trunk & branches rising to 2.35 m H
    ficus_stems = [
        ([ (fx, fy, 0.58), (fx - 0.04, fy - 0.02, 1.15), (fx - 0.12, fy - 0.06, 1.68), (fx - 0.18, fy - 0.08, 2.12) ], [0.038, 0.028, 0.020, 0.012]),
        ([ (fx + 0.02, fy + 0.02, 0.58), (fx + 0.08, fy + 0.05, 1.25), (fx + 0.16, fy + 0.10, 1.78), (fx + 0.20, fy + 0.12, 2.22) ], [0.035, 0.026, 0.018, 0.011]),
        ([ (fx - 0.01, fy + 0.03, 0.95), (fx + 0.02, fy - 0.14, 1.52), (fx + 0.04, fy - 0.22, 1.96) ], [0.024, 0.018, 0.010]),
        ([ (fx - 0.06, fy - 0.02, 1.35), (fx - 0.26, fy + 0.14, 1.85) ], [0.020, 0.010]),
    ]
    for s_idx, (s_pts, s_rad) in enumerate(ficus_stems):
        sweep_tapered(f"ficus_stem_{s_idx}", s_pts, s_rad, M["bark_ficus"], root, nseg=10)
        # Attach large glossy fiddle leaves along upper two-thirds of each branch
        for p_idx in range(1, len(s_pts)):
            bx, by, bz = s_pts[p_idx]
            n_leaves_node = 4 if p_idx < len(s_pts) - 1 else 6
            for lk in range(n_leaves_node):
                az = 2 * PI * lk / n_leaves_node + s_idx * 0.8 + p_idx * 0.5
                pitch = math.radians(22 + 18 * (lk % 2))
                ob_fl = bpy.data.objects.new(f"ficus_leaf_{s_idx}_{p_idx}_{lk}", me_fiddle)
                ob_fl.location = (bx, by, bz - 0.05 * (lk % 2))
                ob_fl.rotation_euler = Euler((pitch, 0, az), "XYZ")
                sc = 0.85 + 0.20 * ((lk + p_idx) % 2)
                ob_fl.scale = (sc, sc, sc)
                std._link(ob_fl, root)

    # ------------------------------------------------ Specimen B: Schefflera arboricola in Fluted Ceramic Pot (Center, x = 0.0 m)
    sx, sy = 0.0, 0.08
    # Tall Fluted Matte Charcoal Ceramic Cylinder Planter (Ø480 x 580 mm H)
    cyl_axis("ceramic_pot_core", 0.232, 0.58, (sx, sy, 0.29), M["ceramic_charcoal"], root, verts=32, bev=0.006)
    std.torus("ceramic_pot_rim", 0.232, 0.014, (sx, sy, 0.578), mat=M["ceramic_charcoal"], parent=root, major=36, minor=8)
    # 24 vertical architectural flutes around cylinder exterior
    for fk in range(24):
        fa = 2 * PI * fk / 24
        cyl_axis(f"ceramic_flute_{fk}", 0.016, 0.54,
                 (sx + 0.234 * math.cos(fa), sy + 0.234 * math.sin(fa), 0.29),
                 M["ceramic_charcoal"], root, verts=10, bev=0.002)
    cyl_axis("ceramic_pot_soil", 0.215, 0.02, (sx, sy, 0.555), M["soil_mulch"], root, verts=24, bev=0.002)

    # Braided 3-stem Schefflera trunk rising to 1.95 m H
    for b_idx in range(3):
        b_pts = []
        b_rad = []
        for i in range(10):
            u = i / 9
            z = 0.55 + u * 1.15
            ang = u * 2.2 * PI + 2 * PI * b_idx / 3
            r_braid = 0.028 * (1.0 - 0.4 * u)
            b_pts.append((sx + r_braid * math.cos(ang), sy + r_braid * math.sin(ang), z))
            b_rad.append(0.018 * (1.0 - 0.45 * u))
        sweep_tapered(f"schefflera_braid_stem_{b_idx}", b_pts, b_rad, M["bark_plumeria"], root, nseg=8)

    # Whorled Umbrella Leaf Rosettes (palmately compound umbrellas around crown 1.15 - 1.95 m)
    whorl_centers = [
        (sx - 0.18, sy - 0.14, 1.32), (sx + 0.20, sy - 0.10, 1.38), (sx, sy + 0.22, 1.44),
        (sx - 0.22, sy + 0.12, 1.56), (sx + 0.16, sy + 0.16, 1.64), (sx - 0.08, sy - 0.18, 1.72),
        (sx + 0.12, sy - 0.04, 1.80), (sx - 0.06, sy + 0.08, 1.86), (sx, sy, 1.92),
    ]
    for w_idx, (wx, wy, wz) in enumerate(whorl_centers):
        # Petiole stalk from main stem to whorl center
        sweep_tapered(f"schefflera_petiole_{w_idx}", [(sx, sy, wz - 0.14), (wx, wy, wz)], [0.006, 0.004], M["palm_rachis"], root, nseg=6)
        # 7 leaflets radiating like umbrella spokes
        for lk in range(7):
            la = 2 * PI * lk / 7 + w_idx * 0.3
            ob_sl = bpy.data.objects.new(f"schefflera_leaflet_{w_idx}_{lk}", me_scheff)
            ob_sl.location = (wx, wy, wz)
            ob_sl.rotation_euler = Euler((math.radians(16), 0, la), "XYZ")
            std._link(ob_sl, root)

    # ------------------------------------------------ Specimen C: Monstera deliciosa in Ribbed Bowl (Right, x = +0.78 m)
    mx, my = 0.78, -0.04
    # Wide Ribbed Warm Sandstone Planter Bowl (Ø560 x 440 mm H)
    mb_pts = [(mx, my, 0.0), (mx, my, 0.12), (mx, my, 0.28), (mx, my, 0.44)]
    mb_rad = [0.19, 0.25, 0.28, 0.265]
    sweep_tapered("monstera_bowl_body", mb_pts, mb_rad, M["ceramic_sand"], root, nseg=32)
    for rk in range(6):
        zr = 0.08 + rk * 0.06
        r_rib = 0.21 + 0.07 * math.sin((zr / 0.44) * PI * 0.75)
        std.torus(f"monstera_bowl_rib_{rk}", r_rib, 0.006, (mx, my, zr), mat=M["ceramic_sand"], parent=root, major=32, minor=6)
    cyl_axis("monstera_bowl_soil", 0.245, 0.02, (mx, my, 0.415), M["soil_mulch"], root, verts=24, bev=0.002)

    # Coir / Moss Totem Support Pole (Ø65 mm x 1.15 m tall)
    cyl_axis("monstera_coir_pole", 0.032, 1.15, (mx, my + 0.03, 0.98), M["coir_pole"], root, verts=16, bev=0.004)

    # Monstera Petiole Stems & Fenestrated Heart-Shaped Leaves radiating to 1.65 m H
    monstera_petioles = [
        (mx - 0.28, my - 0.26, 0.88, -0.65, 38),
        (mx + 0.30, my - 0.22, 0.94, 0.60, 35),
        (mx - 0.32, my + 0.14, 1.05, -1.35, 32),
        (mx + 0.32, my + 0.18, 1.12, 1.25, 30),
        (mx - 0.16, my - 0.30, 1.22, -0.25, 28),
        (mx + 0.18, my - 0.26, 1.30, 0.35, 26),
        (mx - 0.22, my + 0.04, 1.40, -0.85, 24),
        (mx + 0.20, my + 0.06, 1.48, 0.75, 22),
        (mx - 0.04, my - 0.16, 1.58, -0.05, 18),
        (mx + 0.06, my + 0.12, 1.62, 2.40, 20),
    ]
    for m_idx, (lx, ly, lz, az, pitch_deg) in enumerate(monstera_petioles):
        p_pts = [
            (mx, my + 0.02, 0.42 + 0.06 * m_idx),
            (0.5 * (mx + lx), 0.5 * (my + ly), lz - 0.12),
            (lx, ly, lz),
        ]
        sweep_tapered(f"monstera_petiole_{m_idx}", p_pts, [0.012, 0.009, 0.006], M["palm_rachis"], root, nseg=8)
        ob_ml = bpy.data.objects.new(f"monstera_leaf_{m_idx}", me_monstera)
        ob_ml.location = (lx, ly, lz)
        ob_ml.rotation_euler = Euler((math.radians(pitch_deg), 0, az), "XYZ")
        sc = 0.82 + 0.22 * ((m_idx % 3) / 2.0)
        ob_ml.scale = (sc, sc, sc)
        std._link(ob_ml, root)

    # Hanging Aerial Roots curving into soil
    for ak, ax_off in enumerate((-0.08, 0.09, -0.03)):
        a_pts = [
            (mx + ax_off, my + 0.02, 0.95 + 0.12 * ak),
            (mx + ax_off * 1.8, my - 0.06, 0.68),
            (mx + ax_off * 2.1, my - 0.08, 0.41),
        ]
        sweep_tapered(f"monstera_aerial_root_{ak}", a_pts, [0.006, 0.005, 0.004], M["bark_ficus"], root, nseg=6)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building tree_pack (3 variants)...")
    r_tropical = build_tropical_cluster(-4.20, M)
    r_palms    = build_royal_palm_pair(0.00, M)
    r_potted   = build_potted_specimen_set(4.00, M)
    roots = [r_tropical, r_palms, r_potted]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total tree_pack tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("tree_pack", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.08)
    elapsed = time.time() - t0
    print(f"FINISHED tree_pack: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
