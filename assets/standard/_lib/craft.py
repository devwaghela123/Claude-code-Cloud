"""Shared high-craft non-boxy geometry, material, and proof helpers for Tier 6 assets."""

import math
import os
import subprocess
import bpy
import bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PH_DIR = os.path.join(REPO_ROOT, "assets", "library", "polyhaven")

import std


def link_obj(ob, parent):
    if ob.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def make_lathe(name, profile_rz, segments=40, mat=None, parent=None, loc=(0, 0, 0), subsurf=1):
    """Revolve a 2D (radius, z) profile around Z for real walled bowls, vases, cups, bottles, shades."""
    bm = bmesh.new()
    rings = []
    for r, z in profile_rz:
        ring = []
        if r <= 1e-5:
            ring.append(bm.verts.new((0.0, 0.0, z)))
            rings.append(ring)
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
                      kidney=0.0, edge_bevel=0.012, segs=44):
    """Sculpted superellipse/pebble tabletop or plinth with chamfered underside."""
    bm = bmesh.new()
    top_ring, mid_ring, bot_ring = [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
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


def make_tapered_leg(name, r_top, r_bot, top_pt, bot_pt, mat=None, parent=None, ferrule_mat=None):
    d = Vector(bot_pt) - Vector(top_pt)
    length = d.length
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20,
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
        bmesh.ops.create_cone(bmf, cap_ends=True, cap_tris=False, segments=20,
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


def make_hardcover_book(name, w, d, t, loc, rot_z, cover_mat, page_mat, parent, upright=False):
    """Real hardcover book (flat or upright) with board overhang & curved spine.
    Flat: w along X (spine at -X), d along Y, t along Z.
    Upright: w = depth (spine at -Y facing front), d = height (along Z), t = thickness (along X).
    """
    root_b = bpy.data.objects.new(name, None)
    root_b.location = loc
    root_b.rotation_euler = (math.pi * 0.5, 0.0, math.pi * 0.5 + rot_z) if upright else (0, 0, rot_z)
    link_obj(root_b, parent)

    board_t, overhang = 0.0026, 0.0032
    bm_p = bmesh.new()
    bmesh.ops.create_cube(bm_p, size=1.0)
    bmesh.ops.scale(bm_p, vec=(w - overhang, d - 2 * overhang, t - 2 * board_t), verts=bm_p.verts)
    mep = bpy.data.meshes.new(name + "_pages")
    bm_p.to_mesh(mep)
    bm_p.free()
    obp = bpy.data.objects.new(name + "_pages", mep)
    obp.location = (overhang * 0.5, 0.0, t * 0.5)
    mep.materials.append(page_mat)
    std.bevel(obp, width=0.0007, segments=2)
    link_obj(obp, root_b)

    bm_c = bmesh.new()
    b1 = bmesh.ops.create_cube(bm_c, size=1.0)["verts"]
    bmesh.ops.scale(bm_c, vec=(w, d, board_t), verts=b1)
    bmesh.ops.translate(bm_c, vec=(0, 0, board_t * 0.5), verts=b1)
    b2 = bmesh.ops.create_cube(bm_c, size=1.0)["verts"]
    bmesh.ops.scale(bm_c, vec=(w, d, board_t), verts=b2)
    bmesh.ops.translate(bm_c, vec=(0, 0, t - board_t * 0.5), verts=b2)
    spine_segs = 8
    spine_rings = []
    for i in range(spine_segs + 1):
        a = math.pi * (0.5 + i / spine_segs)
        sx = -w * 0.5 + 0.005 * math.cos(a)
        sz = t * 0.5 + (t * 0.5) * math.sin(a)
        spine_rings.append((bm_c.verts.new((sx, -d * 0.5, sz)), bm_c.verts.new((sx, d * 0.5, sz))))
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
    solid.thickness = 0.0020
    solid.offset = 0.0
    std.bevel(obc, width=0.0008, segments=2)
    link_obj(obc, root_b)
    return root_b


def make_pillow_cushion(name, w, d, h, loc, rot_xyz, mat, parent):
    """Organic pinched-seam pillow/cushion using subsurf + cosine puff profile."""
    bm = bmesh.new()
    nx, ny = 12, 12
    top_v = [[None] * ny for _ in range(nx)]
    bot_v = [[None] * ny for _ in range(nx)]
    for ix in range(nx):
        u = ix / (nx - 1)
        for iy in range(ny):
            v = iy / (ny - 1)
            x = (u - 0.5) * w
            y = (v - 0.5) * d
            puff = math.sin(u * math.pi) * math.sin(v * math.pi)
            dz = 0.5 * h * (0.12 + 0.88 * (puff ** 0.65))
            top_v[ix][iy] = bm.verts.new((x, y, dz))
            bot_v[ix][iy] = bm.verts.new((x, y, -dz * 0.7))
    for ix in range(nx - 1):
        for iy in range(ny - 1):
            bm.faces.new((top_v[ix][iy], top_v[ix + 1][iy], top_v[ix + 1][iy + 1], top_v[ix][iy + 1]))
            bm.faces.new((bot_v[ix][iy], bot_v[ix][iy + 1], bot_v[ix + 1][iy + 1], bot_v[ix + 1][iy]))
    for ix in range(nx - 1):
        bm.faces.new((bot_v[ix][0], bot_v[ix + 1][0], top_v[ix + 1][0], top_v[ix][0]))
        bm.faces.new((top_v[ix][ny - 1], top_v[ix + 1][ny - 1], bot_v[ix + 1][ny - 1], bot_v[ix][ny - 1]))
    for iy in range(ny - 1):
        bm.faces.new((top_v[0][iy], top_v[0][iy + 1], bot_v[0][iy + 1], bot_v[0][iy]))
        bm.faces.new((bot_v[nx - 1][iy], bot_v[nx - 1][iy + 1], top_v[nx - 1][iy + 1], top_v[nx - 1][iy]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot_xyz
    if mat:
        me.materials.append(mat)
    ss = ob.modifiers.new("subsurf", "SUBSURF")
    ss.levels = 2
    ss.render_levels = 2
    return link_obj(ob, parent)


def make_folded_cloth(name, w, d, h, layers, loc, rot_z, mat, parent):
    """Stacked folded towel/linen with rounded fold edge (no sharp brick corners)."""
    root_f = bpy.data.objects.new(name, None)
    root_f.location = loc
    root_f.rotation_euler = (0, 0, rot_z)
    link_obj(root_f, parent)
    lh = h / layers
    for k in range(layers):
        off_x = (k % 2 - 0.5) * 0.006
        off_y = ((k * 3) % 2 - 0.5) * 0.005
        make_pillow_cushion(f"{name}_L{k}", w * (1.0 - k * 0.03), d * (1.0 - k * 0.02), lh * 1.15,
                            (off_x, off_y, (k + 0.5) * lh * 0.92), (0, 0, (k - 1) * 0.04), mat, root_f)
    return root_f


def make_ceramic_bowl(name, r, h, loc, mat, parent, items_mat=None):
    prof = [
        (0.0, 0.005), (r * 0.42, 0.005), (r * 0.45, 0.0), (r * 0.48, 0.0),
        (r * 0.52, 0.012), (r * 0.78, h * 0.35), (r * 0.95, h * 0.72),
        (r, h * 0.96), (r - 0.004, h), (r - 0.009, h * 0.95),
        (r * 0.88, h * 0.68), (r * 0.70, h * 0.32), (r * 0.42, 0.016), (0.0, 0.013),
    ]
    bowl = make_lathe(name, prof, segments=40, mat=mat, parent=parent, loc=loc, subsurf=1)
    if items_mat:
        for idx, (px, py, pz, sr) in enumerate([
            (-r * 0.25, r * 0.15, h * 0.45, r * 0.26),
            (r * 0.22, -r * 0.18, h * 0.42, r * 0.24),
            (0.0, r * 0.24, h * 0.50, r * 0.22),
        ]):
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=sr)
            me = bpy.data.meshes.new(f"{name}_item_{idx}")
            bm.to_mesh(me)
            bm.free()
            for p in me.polygons:
                p.use_smooth = True
            ob = bpy.data.objects.new(f"{name}_item_{idx}", me)
            ob.location = (px, py, pz)
            me.materials.append(items_mat)
            link_obj(ob, bowl)
    return bowl


def make_lamp(name, h, shade_r_bot, shade_r_top, shade_h, loc, base_mat, brass_mat, shade_mat, parent):
    """Turned ceramic/metal table lamp with linen drum/empire shade & finial."""
    base_h = h - shade_h * 0.75
    prof = [
        (0.0, 0.0), (shade_r_bot * 0.42, 0.0), (shade_r_bot * 0.42, 0.015),
        (shade_r_bot * 0.34, 0.03), (shade_r_bot * 0.48, base_h * 0.35),
        (shade_r_bot * 0.44, base_h * 0.68), (shade_r_bot * 0.18, base_h * 0.92),
        (shade_r_bot * 0.12, base_h), (0.0, base_h),
    ]
    lamp = make_lathe(name, prof, segments=36, mat=base_mat, parent=parent, loc=loc, subsurf=1)
    std.cyl(name + "_neck", 0.012, shade_h * 0.65, (0, 0, base_h + shade_h * 0.25),
            mat=brass_mat, parent=lamp, verts=16, bev=0)
    shade_prof = [
        (shade_r_bot, base_h + 0.01),
        (shade_r_top, base_h + shade_h),
        (shade_r_top - 0.004, base_h + shade_h),
        (shade_r_bot - 0.004, base_h + 0.01),
    ]
    make_lathe(name + "_shade", shade_prof, segments=40, mat=shade_mat, parent=lamp, loc=(0, 0, 0), subsurf=0)
    return lamp


def import_polyhaven(blend_file, root_name, name, loc, scale, rot_z, parent):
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
        bsdf.inputs["Sheen Weight"].default_value = 0.5
    tex = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 80.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    nt.links.new(tex.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_glass_mat(name, tint_hex="#EAF0EE"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*std._srgb(tint_hex), 1.0)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["IOR"].default_value = 1.50
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.88
    return mat


def render_variant_proof(out_jpg, roots, samples=48, res=720, az=-26, el=20, zoom=0.92):
    """Render 1 tight hero shot per variant into a 3-panel horizontal proof.jpg."""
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
    a, e = math.radians(az), math.radians(el)
    for i, r in enumerate(roots):
        lo, hi = std.bbox([r])
        ctr = (lo + hi) * 0.5
        rad = max((hi - lo).length * 0.5, 0.15)
        dist = rad / math.tan(math.atan(18 / 55)) * zoom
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

