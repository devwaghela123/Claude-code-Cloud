"""AVITOR Standard Kit — Tier 6 Part 3 Sample: vignette_living_coffee_table.

Styled coffee-table + side-table + living-corner vignette in 3 styles x 3 densities:
  0: STD_vignette_living_coffee_table__normal_light
  1: STD_vignette_living_coffee_table__warm_indian_lived_in
  2: STD_vignette_living_coffee_table__premium_busy

Craft focus: real lathe-revolved ceramics/glassware, hardcover books with board overhang
& spine grooves, cloth-draped throw with folds & tassels, contoured ergonomic remote,
tapered/fluted furniture, and curated Poly Haven scans. Every prop is a separate
scatter-ready object parented under its variant root.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std

PH_DIR = os.path.join(REPO_ROOT, "assets", "library", "polyhaven")


# ---------------------------------------------------------------------------
# Procedural & Organic Mesh Helpers (non-boxy craft)
# ---------------------------------------------------------------------------

def link_obj(ob, parent):
    if ob.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def make_lathe(name, profile_rz, segments=48, mat=None, parent=None, loc=(0, 0, 0), subsurf=1):
    """Revolve a 2D (radius, z) profile around Z to build real walled bowls, vases, and jars."""
    bm = bmesh.new()
    rings = []
    for r, z in profile_rz:
        ring = []
        if r <= 1e-5:
            v = bm.verts.new((0.0, 0.0, z))
            rings.append([v])
        else:
            for i in range(segments):
                a = 2.0 * math.pi * i / segments
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
            rings.append(ring)

    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        if len(r0) == 1 and len(r1) > 1:
            c = r0[0]
            for i in range(segments):
                bm.faces.new((c, r1[(i + 1) % segments], r1[i]))
        elif len(r1) == 1 and len(r0) > 1:
            c = r1[0]
            for i in range(segments):
                bm.faces.new((r0[i], r0[(i + 1) % segments], c))
        elif len(r0) > 1 and len(r1) > 1:
            for i in range(segments):
                ni = (i + 1) % segments
                bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if mat:
        me.materials.append(mat)
    if subsurf > 0:
        ss = ob.modifiers.new("subsurf", "SUBSURF")
        ss.levels = subsurf
        ss.render_levels = subsurf
    return link_obj(ob, parent)


def make_organic_slab(name, rx, ry, thickness, loc, mat=None, parent=None,
                      kidney=0.0, edge_bevel=0.014, segs=48):
    """Build a sculpted rounded-stadium or pebble-shaped tabletop with chamfered underside."""
    bm = bmesh.new()
    top_ring = []
    mid_ring = []
    bot_ring = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        # Superellipse + optional subtle organic kidney asymmetry
        p = 3.2 if kidney == 0.0 else 2.2
        r_mod = 1.0 + kidney * (0.14 * math.sin(2.0 * a + 0.5) - 0.08 * math.cos(a))
        sx = (abs(ca) ** (2.0 / p)) * (1 if ca >= 0 else -1) * rx * r_mod
        sy = (abs(sa) ** (2.0 / p)) * (1 if sa >= 0 else -1) * ry * r_mod
        top_ring.append(bm.verts.new((sx, sy, thickness)))
        mid_ring.append(bm.verts.new((sx * 1.005, sy * 1.005, thickness * 0.55)))
        bot_ring.append(bm.verts.new((sx * 0.96, sy * 0.96, 0.0)))

    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((top_ring[i], mid_ring[i], mid_ring[ni], top_ring[ni]))
        bm.faces.new((mid_ring[i], bot_ring[i], bot_ring[ni], mid_ring[ni]))
    bm.faces.new(top_ring)
    bm.faces.new(list(reversed(bot_ring)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if mat:
        me.materials.append(mat)
    std.bevel(ob, width=edge_bevel, segments=3, angle=30)
    return link_obj(ob, parent)


def make_tapered_leg(name, r_top, r_bot, h, top_pt, bot_pt, mat=None, parent=None, ferrule_mat=None):
    """Build a splayed, tapered wooden leg with optional brass ferrule tip."""
    d = Vector(bot_pt) - Vector(top_pt)
    length = d.length
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24,
                          radius1=r_bot, radius2=r_top, depth=length)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = (Vector(top_pt) + Vector(bot_pt)) * 0.5
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("-Z", "Y")
    if mat:
        me.materials.append(mat)
    std.bevel(ob, width=0.002, segments=2, angle=45)
    link_obj(ob, parent)

    if ferrule_mat:
        f_len = min(0.055, length * 0.18)
        f_top_pt = Vector(bot_pt) - d.normalized() * f_len
        bmf = bmesh.new()
        bmesh.ops.create_cone(bmf, cap_ends=True, cap_tris=False, segments=24,
                              radius1=r_bot * 1.03, radius2=r_bot * 1.16, depth=f_len)
        mef = bpy.data.meshes.new(name + "_ferrule")
        bmf.to_mesh(mef)
        bmf.free()
        for p in mef.polygons:
            p.use_smooth = True
        obf = bpy.data.objects.new(name + "_ferrule", mef)
        obf.location = (f_top_pt + Vector(bot_pt)) * 0.5
        obf.rotation_mode = "QUATERNION"
        obf.rotation_quaternion = d.to_track_quat("-Z", "Y")
        mef.materials.append(ferrule_mat)
        link_obj(obf, parent)
    return ob


def make_fluted_drum(name, r, h, flutes, loc, mat=None, parent=None):
    """Architectural fluted pedestal base (not a plain cylinder)."""
    bm = bmesh.new()
    segs = flutes * 4
    rings = []
    for z in (0.0, h * 0.04, h * 0.96, h):
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            scallop = 0.0045 * (1.0 - abs(math.sin(flutes * a * 0.5))) if (0.01 < z < h - 0.01) else 0.0
            rr = r - scallop
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k + 1][i], rings[k + 1][ni], rings[k][ni]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if mat:
        me.materials.append(mat)
    return link_obj(ob, parent)


# ---------------------------------------------------------------------------
# Detailed Props (scatter-ready individual objects)
# ---------------------------------------------------------------------------

def make_tray(name, r, h, loc, mat, handle_mat, parent):
    """Lathed serving tray with raised sloped rim, foot ring, and brass/carved handles."""
    prof = [
        (0.0, 0.002),
        (r * 0.84, 0.002),
        (r * 0.86, 0.0),       # foot ring
        (r * 0.90, 0.0),
        (r * 0.94, 0.006),
        (r, h),
        (r - 0.004, h + 0.002),
        (r - 0.008, h),
        (r * 0.91, 0.008),
        (r * 0.86, 0.006),
        (0.0, 0.006),
    ]
    tray = make_lathe(name, prof, segments=56, mat=mat, parent=parent, loc=loc, subsurf=1)
    # Two curved hoop handles on +/-X rim
    for side in (-1, 1):
        cu = bpy.data.curves.new(f"{name}_hdl_{side}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0032
        cu.bevel_resolution = 4
        sp = cu.splines.new("BEZIER")
        pts = [
            Vector((side * (r - 0.005), -0.040, h)),
            Vector((side * (r + 0.018), -0.028, h + 0.012)),
            Vector((side * (r + 0.018), 0.028, h + 0.012)),
            Vector((side * (r - 0.005), 0.040, h)),
        ]
        sp.bezier_points.add(len(pts) - 1)
        for idx, pt in enumerate(pts):
            bp = sp.bezier_points[idx]
            bp.co = pt
            bp.handle_left_type = "AUTO"
            bp.handle_right_type = "AUTO"
        hob = bpy.data.objects.new(f"{name}_hdl_{side}", cu)
        cu.materials.append(handle_mat)
        link_obj(hob, tray)
    return tray


def make_hardcover_book(name, w, d, t, loc, rot_z, cover_mat, page_mat, parent):
    """Real hardcover book: overhanging boards, curved spine, French-groove hinge, recessed pages."""
    root_b = bpy.data.objects.new(name, None)
    root_b.location = loc
    root_b.rotation_euler = (0, 0, rot_z)
    link_obj(root_b, parent)

    board_t = 0.0028
    overhang = 0.0035
    # Page block (recessed from top, bottom, and fore-edge)
    pw = w - overhang
    pd = d - 2 * overhang
    pt = t - 2 * board_t
    bm_p = bmesh.new()
    bmesh.ops.create_cube(bm_p, size=1.0)
    bmesh.ops.scale(bm_p, vec=(pw, pd, pt), verts=bm_p.verts)
    mep = bpy.data.meshes.new(name + "_pages")
    bm_p.to_mesh(mep)
    bm_p.free()
    obp = bpy.data.objects.new(name + "_pages", mep)
    obp.location = (overhang * 0.5, 0.0, t * 0.5)
    mep.materials.append(page_mat)
    std.bevel(obp, width=0.0008, segments=2)
    link_obj(obp, root_b)

    # Front & back boards + curved spine shell
    bm_c = bmesh.new()
    # Bottom board
    b1 = bmesh.ops.create_cube(bm_c, size=1.0)["verts"]
    bmesh.ops.scale(bm_c, vec=(w, d, board_t), verts=b1)
    bmesh.ops.translate(bm_c, vec=(0, 0, board_t * 0.5), verts=b1)
    # Top board
    b2 = bmesh.ops.create_cube(bm_c, size=1.0)["verts"]
    bmesh.ops.scale(bm_c, vec=(w, d, board_t), verts=b2)
    bmesh.ops.translate(bm_c, vec=(0, 0, t - board_t * 0.5), verts=b2)
    # Curved spine along -X edge
    spine_segs = 10
    spine_rings = []
    for i in range(spine_segs + 1):
        a = math.pi * (0.5 + i / spine_segs)  # pi/2 to 3pi/2
        sx = -w * 0.5 + 0.006 * math.cos(a)
        sz = t * 0.5 + (t * 0.5) * math.sin(a)
        v_lo = bm_c.verts.new((sx, -d * 0.5, sz))
        v_hi = bm_c.verts.new((sx, d * 0.5, sz))
        spine_rings.append((v_lo, v_hi))
    for i in range(spine_segs):
        bm_c.faces.new((spine_rings[i][0], spine_rings[i + 1][0],
                        spine_rings[i + 1][1], spine_rings[i][1]))
    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    mec = bpy.data.meshes.new(name + "_cover")
    bm_c.to_mesh(mec)
    bm_c.free()
    for p in mec.polygons:
        p.use_smooth = True
    obc = bpy.data.objects.new(name + "_cover", mec)
    mec.materials.append(cover_mat)
    solid = obc.modifiers.new("solid", "SOLIDIFY")
    solid.thickness = 0.0022
    solid.offset = 0.0
    std.bevel(obc, width=0.001, segments=2)
    link_obj(obc, root_b)
    return root_b


def make_ceramic_bowl(name, r, h, loc, mat, parent, pebbles_mat=None):
    """Hand-thrown stoneware bowl with foot ring, belly curve, and rolled lip."""
    prof = [
        (0.0, 0.005),
        (r * 0.42, 0.005),
        (r * 0.45, 0.0),
        (r * 0.48, 0.0),
        (r * 0.52, 0.012),
        (r * 0.78, h * 0.35),
        (r * 0.95, h * 0.72),
        (r, h * 0.96),
        (r - 0.004, h),
        (r - 0.009, h * 0.95),
        (r * 0.88, h * 0.68),
        (r * 0.70, h * 0.32),
        (r * 0.42, 0.016),
        (0.0, 0.013),
    ]
    bowl = make_lathe(name, prof, segments=48, mat=mat, parent=parent, loc=loc, subsurf=1)
    if pebbles_mat:
        for idx, (px, py, pz, rx, ry, rz) in enumerate([
            (-0.025, 0.015, 0.028, 0.026, 0.022, 0.015),
            (0.022, -0.018, 0.026, 0.023, 0.020, 0.014),
            (0.004, 0.022, 0.032, 0.020, 0.018, 0.013),
        ]):
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
            bmesh.ops.scale(bm, vec=(rx, ry, rz), verts=bm.verts)
            me = bpy.data.meshes.new(f"{name}_stone_{idx}")
            bm.to_mesh(me)
            bm.free()
            for p in me.polygons:
                p.use_smooth = True
            ob = bpy.data.objects.new(f"{name}_stone_{idx}", me)
            ob.location = (px, py, pz)
            me.materials.append(pebbles_mat)
            link_obj(ob, bowl)
    return bowl


def make_candle(name, r, h, loc, glass_mat, wax_mat, wick_mat, brass_mat, parent):
    """Thick-bottomed glass candle jar + concave melted wax + wick + warm flame + brass lid."""
    # Glass jar
    jar_prof = [
        (0.0, 0.0),
        (r * 0.92, 0.0),
        (r, 0.006),
        (r, h),
        (r - 0.003, h + 0.001),
        (r - 0.005, h),
        (r - 0.005, 0.012),
        (0.0, 0.012),
    ]
    jar = make_lathe(name, jar_prof, segments=40, mat=glass_mat, parent=parent, loc=loc, subsurf=1)

    # Melted wax pool (concave meniscus)
    wr = r - 0.0055
    wh = h * 0.74
    wax_prof = [
        (0.0, 0.0125),
        (wr, 0.0125),
        (wr, wh),
        (wr * 0.65, wh - 0.003),
        (wr * 0.25, wh - 0.005),
        (0.0, wh - 0.004),
    ]
    make_lathe(name + "_wax", wax_prof, segments=32, mat=wax_mat, parent=jar, loc=(0, 0, 0), subsurf=1)

    # Cotton wick
    std.cyl(name + "_wick", 0.0016, 0.012, (0, 0, wh + 0.002), mat=wick_mat, parent=jar, verts=12, bev=0)

    # Brass coaster/lid resting beside it
    lid_prof = [
        (0.0, 0.0),
        (r + 0.003, 0.0),
        (r + 0.004, 0.008),
        (r, 0.010),
        (0.0, 0.010),
    ]
    make_lathe(name + "_lid", lid_prof, segments=36, mat=brass_mat, parent=jar,
               loc=(r * 2.35, 0.015, 0.0), subsurf=1)
    return jar


def make_remote(name, loc, rot_z, body_mat, btn_mat, accent_mat, parent):
    """Ergonomic contoured remote control with recessed button pad, D-pad ring, and pill buttons."""
    L, W, H = 0.165, 0.042, 0.013
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(W, L, H), verts=bm.verts)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=2, use_grid_fill=True)
    # Taper bottom belly ergonomically
    for v in bm.verts:
        if v.co.z < 0:
            v.co.x *= 0.84
            v.co.y *= 0.96
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = (loc[0], loc[1], loc[2] + H * 0.5)
    ob.rotation_euler = (0, 0, rot_z)
    me.materials.append(body_mat)
    std.bevel(ob, width=0.0035, segments=3, angle=35)
    link_obj(ob, parent)

    # Circular D-pad ring + center OK button
    std.torus(name + "_dpad", 0.011, 0.0018, (0, 0.032, H * 0.5 + 0.0008), mat=btn_mat, parent=ob, major=32, minor=8)
    std.cyl(name + "_ok", 0.0055, 0.002, (0, 0.032, H * 0.5 + 0.001), mat=btn_mat, parent=ob, verts=24, bev=0.0006)
    # Power dot + volume/channel rocker pills
    std.cyl(name + "_pwr", 0.0032, 0.002, (-0.010, 0.062, H * 0.5 + 0.001), mat=accent_mat, parent=ob, verts=20, bev=0.0005)
    for bx, by in [(-0.010, -0.005), (0.010, -0.005), (0.0, -0.025), (-0.010, -0.042), (0.010, -0.042)]:
        std.rbox(f"{name}_b_{bx}_{by}", (0.010, 0.008, 0.002), (bx, by, H * 0.5 + 0.0008),
                 mat=btn_mat, parent=ob, bev=0.0007, seg=2)
    return ob


def make_draped_throw(name, w, d, overhang_z, loc, rot_z, mat, parent):
    """Organic cloth-folded throw blanket draping naturally over a table edge with fringe tassels."""
    nx, ny = 28, 28
    bm = bmesh.new()
    verts = [[None] * ny for _ in range(nx)]
    for ix in range(nx):
        u = ix / (nx - 1)  # 0..1 across width
        for iy in range(ny):
            v = iy / (ny - 1)  # 0..1 from table top -> draped edge
            x = (u - 0.5) * w
            # Folded double-layer drape along Y: first 62% on tabletop, last 38% curves over edge
            if v <= 0.62:
                y = (v - 0.31) * d
                z = 0.004 + 0.0045 * math.sin(u * 14.0 + v * 3.0) + 0.0025 * math.cos(u * 23.0)
            else:
                t_edge = (v - 0.62) / 0.38
                angle = t_edge * (math.pi * 0.48)
                y = 0.31 * d + 0.028 * math.sin(angle) + 0.015 * t_edge
                z = 0.004 - overhang_z * (1.0 - math.cos(angle)) - t_edge * (overhang_z * 0.45)
                # Vertical gravity folds along the hanging skirt
                y += 0.008 * math.sin(u * 18.0 + t_edge * 2.0) * t_edge
            verts[ix][iy] = bm.verts.new((x, y, z))

    for ix in range(nx - 1):
        for iy in range(ny - 1):
            bm.faces.new((verts[ix][iy], verts[ix + 1][iy], verts[ix + 1][iy + 1], verts[ix][iy + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = (0, 0, rot_z)
    me.materials.append(mat)
    solid = ob.modifiers.new("solid", "SOLIDIFY")
    solid.thickness = 0.0045
    solid.offset = 1.0
    ss = ob.modifiers.new("subsurf", "SUBSURF")
    ss.levels = 1
    ss.render_levels = 1
    link_obj(ob, parent)

    # Fringe tassels along the bottom hanging edge
    for k in range(11):
        u = (k + 0.5) / 11.0
        tx = (u - 0.5) * w
        ty = 0.31 * d + 0.043 + 0.006 * math.sin(u * 18.0 + 2.0)
        tz = 0.004 - overhang_z * 1.45 - 0.016
        std.cyl(f"{name}_tassel_{k}", 0.0022, 0.032, (tx, ty, tz), mat=mat, parent=ob, verts=8, bev=0)
    return ob


def import_polyhaven(blend_file, root_name, name, loc, scale, rot_z, parent):
    """Append a curated Poly Haven scan from assets/library/polyhaven/ under our variant root."""
    path = os.path.join(PH_DIR, blend_file)
    if not os.path.exists(path):
        return None
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    src_root = next((o for o in dst.objects if o and o.name == root_name), None)
    if not src_root:
        return None
    keep = set()
    stack = [src_root]
    while stack:
        o = stack.pop()
        keep.add(o)
        stack.extend(o.children)
    for o in dst.objects:
        if o and o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in keep:
        if o.name not in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.link(o)
    src_root.name = name
    src_root.parent = parent
    src_root.location = loc
    src_root.scale = (scale, scale, scale)
    src_root.rotation_euler = (0, 0, rot_z)
    return src_root


# ---------------------------------------------------------------------------
# Rich Materials (procedural grain, glaze, fabric weave, travertine, glass)
# ---------------------------------------------------------------------------

def make_wood_mat(name, col_a, col_b, rough=0.38):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.5, 14.0, 2.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Distortion"].default_value = 1.8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*std._srgb(col_a), 1.0)
    ramp.color_ramp.elements[1].color = (*std._srgb(col_b), 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    nt.links.new(tex.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_woven_mat(name, col_hex, rough=0.88):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*std._srgb(col_hex), 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.55
    tex = nt.nodes.new("ShaderNodeTexCoord")
    wave1 = nt.nodes.new("ShaderNodeTexWave")
    wave1.inputs["Scale"].default_value = 85.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    nt.links.new(tex.outputs["Object"], wave1.inputs["Vector"])
    nt.links.new(wave1.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_glass_mat(name, tint_hex="#EAF0EE"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*std._srgb(tint_hex), 1.0)
    bsdf.inputs["Roughness"].default_value = 0.06
    bsdf.inputs["IOR"].default_value = 1.50
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.88
    return mat


# ---------------------------------------------------------------------------
# Variant Builders
# ---------------------------------------------------------------------------

def build_variant(idx, x_offset):
    m = std.M
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    vname = f"vignette_living_coffee_table__{names[idx]}"
    root = std.root(vname, loc=(x_offset, 0.0, 0.0))

    # Shared & style-specific materials
    m_pages = std._principled("Pages", std._srgb("#EFE9DC"), rough=0.82, noise=0.04)
    m_wax = std._principled("CandleWax", std._srgb("#F7EBD2"), rough=0.42, noise=0.03)
    m_wick = std._principled("Wick", std._srgb("#221E1A"), rough=0.90)
    m_glass = make_glass_mat("CandleGlass")
    m_brass = m("brass")
    m_remote_body = std._principled("RemoteBody", std._srgb("#25272A"), metal=0.25, rough=0.38)
    m_remote_btn = std._principled("RemoteBtn", std._srgb("#3C4046"), rough=0.45)
    m_remote_pwr = std._principled("RemotePwr", std._srgb("#D6453A"), rough=0.35)
    m_pebble = std._principled("StonePebble", std._srgb("#7E7A72"), rough=0.68, noise=0.08)

    if idx == 0:
        # Normal / Light: Natural oak coffee table + compact side table
        m_wood = make_wood_mat("OakWood", "#B88C5E", "#9C7145", rough=0.42)
        m_tray = make_wood_mat("AshTray", "#D5B992", "#C0A074", rough=0.45)
        m_ceramic = std._principled("StonewareWhite", std._srgb("#EAE6DE"), rough=0.36, noise=0.05)
        m_bk1 = make_woven_mat("BookSlate", "#4A5A68", rough=0.78)
        m_bk2 = make_woven_mat("BookSand", "#C8B8A2", rough=0.80)

        th = 0.40
        make_organic_slab("coffee_table_top", 0.52, 0.32, 0.028, (0, 0, th - 0.028), m_wood, root, kidney=0.0)
        for sx in (-0.36, 0.36):
            for sy in (-0.19, 0.19):
                make_tapered_leg(f"coffee_leg_{sx}_{sy}", 0.020, 0.012, th - 0.025,
                                 (sx, sy, th - 0.025), (sx * 1.12, sy * 1.14, 0.0), m_wood, root)

        # Compact side table at +X, +Y
        st_x, st_y, st_h = 0.78, 0.14, 0.52
        make_organic_slab("side_table_top", 0.21, 0.21, 0.022, (st_x, st_y, st_h - 0.022), m_wood, root)
        for a_deg in (30, 150, 270):
            a = math.radians(a_deg)
            make_tapered_leg(f"side_leg_{a_deg}", 0.016, 0.010, st_h - 0.02,
                             (st_x + 0.12 * math.cos(a), st_y + 0.12 * math.sin(a), st_h - 0.02),
                             (st_x + 0.16 * math.cos(a), st_y + 0.16 * math.sin(a), 0.0), m_wood, root)

        # Props (light density)
        make_tray("tray", 0.145, 0.024, (-0.14, 0.03, th), m_tray, m_brass, root)
        make_ceramic_bowl("bowl", 0.075, 0.048, (-0.14, 0.03, th + 0.006), m_ceramic, root, m_pebble)
        make_hardcover_book("book_1", 0.22, 0.29, 0.028, (0.18, -0.04, th), 0.18, m_bk1, m_pages, root)
        make_hardcover_book("book_2", 0.19, 0.25, 0.022, (0.18, -0.04, th + 0.028), 0.24, m_bk2, m_pages, root)
        make_remote("remote", (0.04, -0.15, th), -0.35, m_remote_body, m_remote_btn, m_remote_pwr, root)
        import_polyhaven("ceramic_vase_02.blend", "ASSET_ceramic_vase_02", "side_vase",
                         (st_x - 0.02, st_y + 0.02, st_h), 0.85, 0.4, root)

    elif idx == 1:
        # Warm Indian / Lived-in: Teak + brass ferrules + terracotta/ochre + draped throw + potted plant
        m_teak = make_wood_mat("TeakWood", "#6B4226", "#4D2C16", rough=0.35)
        m_tray = make_wood_mat("MangoTray", "#8E5A34", "#6B3F21", rough=0.40)
        m_terra = std._principled("TerracottaGlaze", std._srgb("#B35C3E"), rough=0.42, noise=0.06)
        m_throw = make_woven_mat("ThrowCottonOchre", "#C88E4B", rough=0.92)
        m_bk1 = make_woven_mat("BookIndigo", "#2D4259", rough=0.78)
        m_bk2 = make_woven_mat("BookSaffron", "#B86B2B", rough=0.80)
        m_bk3 = make_woven_mat("BookCream", "#DFD6C5", rough=0.82)

        th = 0.41
        make_organic_slab("coffee_table_top", 0.56, 0.34, 0.032, (0, 0, th - 0.032), m_teak, root, kidney=0.15)
        for sx in (-0.38, 0.38):
            for sy in (-0.20, 0.20):
                make_tapered_leg(f"coffee_leg_{sx}_{sy}", 0.022, 0.013, th - 0.028,
                                 (sx, sy, th - 0.028), (sx * 1.12, sy * 1.14, 0.0),
                                 m_teak, root, ferrule_mat=m_brass)

        st_x, st_y, st_h = 0.82, 0.14, 0.54
        make_organic_slab("side_table_top", 0.22, 0.22, 0.026, (st_x, st_y, st_h - 0.026), m_teak, root)
        make_fluted_drum("side_pedestal", 0.11, st_h - 0.026, 18, (st_x, st_y, 0.0), m_teak, root)

        # Props (lived-in density)
        make_tray("tray", 0.165, 0.026, (-0.16, 0.02, th), m_tray, m_brass, root)
        make_ceramic_bowl("bowl", 0.082, 0.052, (-0.20, 0.05, th + 0.006), m_terra, root, m_pebble)
        make_candle("candle", 0.038, 0.085, (-0.08, -0.04, th + 0.006), m_glass, m_wax, m_wick, m_brass, root)
        make_hardcover_book("book_1", 0.23, 0.30, 0.028, (0.19, -0.02, th), -0.14, m_bk1, m_pages, root)
        make_hardcover_book("book_2", 0.20, 0.26, 0.024, (0.19, -0.02, th + 0.028), -0.06, m_bk2, m_pages, root)
        make_hardcover_book("book_3", 0.17, 0.23, 0.020, (0.18, -0.02, th + 0.052), 0.12, m_bk3, m_pages, root)
        make_remote("remote", (0.04, -0.17, th), 0.42, m_remote_body, m_remote_btn, m_remote_pwr, root)
        make_draped_throw("throw_blanket", 0.32, 0.42, 0.18, (-0.34, 0.12, th), 0.22, m_throw, root)
        import_polyhaven("potted_plant_04.blend", "ASSET_potted_plant_04", "side_plant",
                         (st_x, st_y, st_h), 0.72, 0.3, root)

    else:
        # Premium / Busy: Sculpted travertine + fluted walnut pedestals + cashmere throw + full styling
        m_trav = make_wood_mat("TravertineStone", "#DDD5C7", "#C6BCA9", rough=0.34)
        m_walnut = make_wood_mat("WalnutDark", "#462E20", "#2E1D13", rough=0.32)
        m_boucle = make_woven_mat("ThrowBoucleCream", "#E8E2D5", rough=0.94)
        m_celadon = std._principled("CeladonGlaze", std._srgb("#8EA396"), rough=0.22, noise=0.04)
        m_bk1 = make_woven_mat("BookCharcoal", "#2B2D30", rough=0.72)
        m_bk2 = make_woven_mat("BookLinen", "#D5CEC0", rough=0.80)
        m_bk3 = make_woven_mat("BookOlive", "#5B6450", rough=0.78)

        th = 0.38
        make_organic_slab("coffee_table_top", 0.60, 0.37, 0.036, (0, 0, th - 0.036), m_trav, root, kidney=0.35)
        make_fluted_drum("coffee_drum_left", 0.135, th - 0.036, 20, (-0.28, -0.02, 0.0), m_walnut, root)
        make_fluted_drum("coffee_drum_right", 0.125, th - 0.036, 20, (0.28, 0.03, 0.0), m_walnut, root)

        st_x, st_y, st_h = 0.86, 0.15, 0.54
        make_organic_slab("side_table_top", 0.23, 0.23, 0.030, (st_x, st_y, st_h - 0.030), m_trav, root)
        make_fluted_drum("side_pedestal", 0.115, st_h - 0.030, 20, (st_x, st_y, 0.0), m_walnut, root)

        # Props (busy density)
        make_tray("tray", 0.175, 0.026, (-0.18, 0.02, th), m_walnut, m_brass, root)
        make_ceramic_bowl("bowl", 0.088, 0.056, (-0.22, 0.05, th + 0.006), m_celadon, root, m_pebble)
        make_candle("candle", 0.040, 0.090, (-0.10, -0.04, th + 0.006), m_glass, m_wax, m_wick, m_brass, root)
        make_hardcover_book("book_1", 0.24, 0.31, 0.030, (0.20, -0.03, th), 0.10, m_bk1, m_pages, root)
        make_hardcover_book("book_2", 0.21, 0.27, 0.025, (0.20, -0.03, th + 0.030), 0.16, m_bk2, m_pages, root)
        make_hardcover_book("book_3", 0.18, 0.24, 0.022, (0.19, -0.02, th + 0.055), -0.08, m_bk3, m_pages, root)
        make_remote("remote", (0.04, -0.19, th), -0.22, m_remote_body, m_remote_btn, m_remote_pwr, root)
        make_draped_throw("throw_blanket", 0.34, 0.44, 0.19, (0.34, 0.14, th), -0.30, m_boucle, root)
        import_polyhaven("ceramic_vase_01.blend", "ASSET_ceramic_vase_01", "table_vase",
                         (0.02, 0.15, th), 0.80, 0.2, root)
        import_polyhaven("brass_vase_03.blend", "ASSET_brass_vase_03", "side_vase",
                         (st_x, st_y, st_h), 0.85, 0.3, root)
        import_polyhaven("potted_plant_01.blend", "ASSET_potted_plant_01", "floor_plant",
                         (st_x + 0.32, st_y - 0.14, 0.0), 0.62, -0.4, root)

    return root


def render_variant_proof(out_jpg, roots, samples=64, res=720):
    """Render 1 tight 3/4 hero shot per variant so craft details fill the frame."""
    import subprocess
    sc = bpy.context.scene
    lo_all, hi_all = std.bbox(roots)
    temp = std._studio(lo_all, hi_all)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    cam = bpy.data.objects.new("_cam_v", bpy.data.cameras.new("_cam_v"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 55
    temp += [cam] + [o for o in sc.objects if o.name.startswith(("_key", "_fill", "_rim"))]

    tiles = []
    base = os.path.splitext(out_jpg)[0]
    for i, r in enumerate(roots):
        lo, hi = std.bbox([r])
        ctr = (lo + hi) * 0.5
        rad = (hi - lo).length * 0.5
        dist = rad / math.tan(math.atan(18 / 55)) * 0.88
        a, e = math.radians(-28), math.radians(24)
        cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = f"{base}_v{i}.png"
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tiles.append(p)

    ins = sum([["-i", t] for t in tiles], [])
    res_ff = subprocess.run(["ffmpeg", "-v", "error", "-y", *ins,
                             "-filter_complex", f"hstack=inputs={len(tiles)}", "-q:v", "3", out_jpg])
    if res_ff.returncode == 0:
        for t in tiles:
            os.remove(t)
    for o in temp:
        if o and o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)


def main():
    std.reset()
    roots = [
        build_variant(0, -1.75),
        build_variant(1, 0.0),
        build_variant(2, 1.95),
    ]
    stats = std.finish(
        "vignette_living_coffee_table",
        roots,
        here=HERE,
        do_proof=False,
    )
    render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=64)
    print("DONE:", stats)


if __name__ == "__main__":
    main()

