"""Shared helpers for the AVITOR Standard Kit (assets/standard). bpy 5.2.2.

Conventions (README.md): metres, Z up, front (outlet / fan / face the viewer should see) faces -Y.
Floor units: origin at bottom centre. Ceiling units: origin at the ceiling plane centre, body hangs below (-Z) for the
flush face. Wall units: origin at the wall plane, body towards -Y.
Everything for one asset sits under one root empty "STD_<id>"; variants are separate roots ("STD_<id>__<variant>").

Usage inside an asset build.py:
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib")); import std
    std.reset(); m = std.M  # material library
    root = std.root("avitor_5tr")
    std.rbox("panel", (0.99, 0.02, 0.6), (0, -0.22, 0.9), mat=m("powder_coat"), parent=root)
    std.finish("avitor_5tr", [root], here=os.path.dirname(__file__))   # saves .blend, .glb, proof.jpg, prints tris
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"; sc.unit_settings.scale_length = 1.0
    return sc

def root(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new("STD_" + name, None)
    e.empty_display_type = "PLAIN_AXES"; e.location = loc
    bpy.context.scene.collection.objects.link(e)
    return e

def _link(ob, parent):
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob

def _mesh_obj(name, bm, mat, parent, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if mat is not None: me.materials.append(mat)
    return _link(ob, parent)

def bevel(ob, width=0.003, segments=3, angle=35):
    """Real-world edges: nothing razor sharp. Bevel + weighted normals (kept live; applied on export)."""
    m = ob.modifiers.new("bevel", "BEVEL"); m.width = width; m.segments = segments
    m.limit_method = "ANGLE"; m.angle_limit = math.radians(angle); m.harden_normals = True
    m.miter_outer = "MITER_ARC"
    w = ob.modifiers.new("wn", "WEIGHTED_NORMAL"); w.keep_sharp = True
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def rbox(name, size, loc, mat=None, parent=None, bev=0.003, seg=3, rot=(0, 0, 0)):
    """Box of `size` (x, y, z) centred at `loc`, bevelled."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    ob = _mesh_obj(name, bm, mat, parent)
    ob.location = loc; ob.rotation_euler = rot
    if bev: bevel(ob, bev, seg)
    return ob

def cyl(name, r, h, loc, mat=None, parent=None, rot=(0, 0, 0), verts=48, bev=0.002, seg=2, cap=True):
    """Cylinder along local Z, centred at loc."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=h)
    ob = _mesh_obj(name, bm, mat, parent)
    ob.location = loc; ob.rotation_euler = rot
    if bev: bevel(ob, bev, seg, angle=60)
    else:
        for p in ob.data.polygons: p.use_smooth = True
    return ob

def torus(name, R, r, loc, mat=None, parent=None, rot=(0, 0, 0), major=64, minor=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=major, minor_segments=minor,
                                     location=loc, rotation=rot)
    ob = bpy.context.active_object; ob.name = name
    if mat is not None: ob.data.materials.append(mat)
    for p in ob.data.polygons: p.use_smooth = True
    if parent is not None: ob.parent = parent
    return ob

def tube(name, pts, r, mat=None, parent=None, bend=0.0, res=12):
    """Pipe along points (straight runs, optional rounded bends of radius `bend`). Curve → mesh on export."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = r; cu.bevel_resolution = res // 4; cu.use_fill_caps = True; cu.resolution_u = 8
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    ob = bpy.data.objects.new(name, cu)
    if mat is not None: cu.materials.append(mat)
    _link(ob, parent)
    if bend > 0:
        bpy.context.view_layer.objects.active = ob
        # fillet the corners with a bevel on the converted mesh path: approximate by converting later
    return ob

def array_grid(ob, nx=1, ny=1, nz=1, dx=0.0, dy=0.0, dz=0.0):
    for n, d, ax in ((nx, dx, 0), (ny, dy, 1), (nz, dz, 2)):
        if n > 1:
            a = ob.modifiers.new("arr%d" % ax, "ARRAY"); a.count = n; a.use_relative_offset = False
            a.use_constant_offset = True; v = [0, 0, 0]; v[ax] = d; a.constant_offset_displace = v
    return ob

def text_plate(name, body, size, loc, mat, parent=None, rot=(math.pi / 2, 0, 0), extrude=0.0005, font=None):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if font and os.path.exists(font): cu.font = bpy.data.fonts.load(font)
    ob = bpy.data.objects.new(name, cu); cu.materials.append(mat)
    ob.location = loc; ob.rotation_euler = rot
    return _link(ob, parent)

def image_plane(name, img_path, w, h, loc, parent=None, rot=(math.pi / 2, 0, 0), emission=0.0):
    """Decal / label from a PNG (alpha respected)."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(w, h, 1), verts=bm.verts)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
    mat = bpy.data.materials.new(name + "_mat"); nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img_path)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emission:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emission
    b.inputs["Roughness"].default_value = 0.45
    ob = _mesh_obj(name, bm, mat, parent); ob.location = loc; ob.rotation_euler = rot
    return ob

# ---------------------------------------------------------------- materials
def _principled(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, trans=0.0, ior=1.45, emis=None, emis_s=0.0,
                noise=0.08, bump=0.0, sheen=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name)
    if mat: return mat
    mat = bpy.data.materials.new(name); nt = mat.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough; b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Alpha"].default_value = alpha
    if emis is not None:
        b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = emis_s
    if noise > 0:  # micro roughness variation: real surfaces are never uniform
        tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180
        nz.inputs["Detail"].default_value = 6
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = max(0, rough - noise)
        mr.inputs["To Max"].default_value = min(1, rough + noise)
        L.new(nz.outputs["Fac"], mr.inputs["Value"]); L.new(mr.outputs["Result"], b.inputs["Roughness"])
        if bump > 0:
            bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.001
            L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return mat

def _srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

LIB = {
    # AVITOR cabinet: warm light-grey powder coat as in the CAD renders (fine orange-peel texture)
    "powder_coat":      dict(base=_srgb("#D6D3CB"), rough=0.42, noise=0.06, bump=0.08),
    "powder_coat_dark": dict(base=_srgb("#3A3C3F"), rough=0.45, noise=0.06, bump=0.08),
    "white_abs":        dict(base=_srgb("#EEEEEA"), rough=0.32, noise=0.04),      # indoor units, geysers
    "white_gloss":      dict(base=_srgb("#F2F2EF"), rough=0.18, coat=0.3, noise=0.03),
    "black_plastic":    dict(base=_srgb("#151617"), rough=0.45, noise=0.06),
    "grey_plastic":     dict(base=_srgb("#8A8D90"), rough=0.4, noise=0.05),
    "fan_blade":        dict(base=_srgb("#1C1D1F"), rough=0.35, noise=0.04),
    "galvanized":       dict(base=_srgb("#A9ADB0"), rough=0.38, metal=1.0, noise=0.12, bump=0.05),
    "steel_brushed":    dict(base=_srgb("#B8BBBE"), rough=0.3, metal=1.0, noise=0.08),
    "stainless":        dict(base=_srgb("#C9CCCF"), rough=0.22, metal=1.0, noise=0.05),
    "aluminium_fin":    dict(base=_srgb("#C3C7CB"), rough=0.28, metal=1.0, noise=0.1),
    "copper":           dict(base=_srgb("#C77B4E"), rough=0.3, metal=1.0, noise=0.1),
    "brass":            dict(base=_srgb("#C9A55A"), rough=0.3, metal=1.0, noise=0.08),
    "chrome":           dict(base=_srgb("#E6E8EA"), rough=0.06, metal=1.0, noise=0.02),
    "rubber":           dict(base=_srgb("#121212"), rough=0.8, noise=0.05),
    "insulation_black": dict(base=_srgb("#1A1A1A"), rough=0.85, noise=0.08, bump=0.25),   # nitrile rubber foam
    "jacket_blue":      dict(base=_srgb("#1F5FAF"), rough=0.4, noise=0.05),               # chilled-water pipe cladding
    "jacket_red":       dict(base=_srgb("#C0322B"), rough=0.4, noise=0.05),               # hot-water pipe cladding
    "upvc_grey":        dict(base=_srgb("#9DA2A6"), rough=0.35, noise=0.04),
    "upvc_white":       dict(base=_srgb("#E8E8E4"), rough=0.3, noise=0.04),
    "cpvc_cream":       dict(base=_srgb("#E9DDBF"), rough=0.35, noise=0.04),
    "glass":            dict(base=(1, 1, 1), rough=0.02, trans=1.0, ior=1.5, noise=0.0),
    "screen_off":       dict(base=_srgb("#050607"), rough=0.08, coat=1.0, noise=0.0),
    "led_white":        dict(base=(1, 1, 1), rough=0.5, emis=(1, 0.97, 0.92), emis_s=6.0, noise=0.0),
    "led_blue":         dict(base=_srgb("#3C8CFF"), rough=0.5, emis=_srgb("#3C8CFF"), emis_s=4.0, noise=0.0),
    "label_red":        dict(base=_srgb("#C8102E"), rough=0.4, noise=0.02),
    "label_blue":       dict(base=_srgb("#0057B8"), rough=0.4, noise=0.02),
}

def M(key, **over):
    """Standard material by key (one shared material per key per file)."""
    d = dict(LIB[key]); d.update(over)
    return _principled("std_" + key + ("_" + "_".join(f"{k}{v}" for k, v in over.items()) if over else ""), **d)

# ---------------------------------------------------------------- stats / export / proof
def _descendants(r):
    out = []
    for o in bpy.context.scene.objects:
        p = o
        while p is not None:
            if p is r: out.append(o); break
            p = p.parent
    return out

def tri_count(roots):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); n = 0
    for r in roots:
        for o in _descendants(r):
            if o.type in {"MESH", "CURVE", "FONT"}:
                ev = o.evaluated_get(dg)
                try:
                    me = ev.to_mesh(); me.calc_loop_triangles(); n += len(me.loop_triangles); ev.to_mesh_clear()
                except RuntimeError:
                    pass
    return n

def bbox(roots):
    """World bounds of the evaluated geometry (curves and text included)."""
    import numpy as np
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for r in roots:
        for o in _descendants(r):
            if o.type in {"MESH", "CURVE", "FONT"}:
                ev = o.evaluated_get(dg)
                try: me = ev.to_mesh()
                except RuntimeError: continue
                n = len(me.vertices)
                if n:
                    a = np.zeros(n * 3); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
                    Mw = np.array(o.matrix_world); pts.append(a @ Mw[:3, :3].T + Mw[:3, 3])
                ev.to_mesh_clear()
    P = np.vstack(pts); return Vector(P.min(0)), Vector(P.max(0))

def export_glb(path, roots):
    bpy.ops.object.select_all(action="DESELECT")
    for r in roots:
        for o in _descendants(r): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_materials="EXPORT", export_image_format="AUTO")

def _studio(lo, hi):
    """Neutral product-photo studio: curved sweep, key softbox, fill, rim, gradient world. Same for every asset."""
    sc = bpy.context.scene
    size = max((hi - lo).length, 0.3); cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2; z0 = lo.z
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=40, size=0.5)
    for v in bm.verts:
        t = v.co.y + 0.5; y = (t - 0.5) * size * 30; v.co.x *= size * 30
        z = 0.0  # flat floor (a sweep wall would block back views)
        v.co.y = y + cy; v.co.z = z0 + z
    me = bpy.data.meshes.new("sweep"); bm.to_mesh(me); bm.free()
    sw = bpy.data.objects.new("_studio_sweep", me); sc.collection.objects.link(sw)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(_principled("_studio_floor", _srgb("#8E9296"), rough=0.6, noise=0.0))
    def area(name, loc, size_, energy, color=(1, 1, 1)):
        l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size = size_; l.size_y = size_ * 0.6
        l.energy = energy; l.color = color; o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
        o.location = loc; d = Vector((cx, cy, (lo.z + hi.z) / 2)) - Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
        return o
    s = size
    area("_key", (cx - 1.6 * s, cy - 2.0 * s, z0 + 2.2 * s), 1.6 * s, 260 * s * s, (1, 0.97, 0.93))
    area("_fill", (cx + 2.2 * s, cy - 1.2 * s, z0 + 1.0 * s), 2.0 * s, 70 * s * s, (0.93, 0.96, 1))
    area("_rim", (cx + 0.8 * s, cy + 2.2 * s, z0 + 2.4 * s), 1.0 * s, 220 * s * s)
    w = bpy.data.worlds.new("_studio_world"); sc.world = w; bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*_srgb("#C9CCCF"), 1); bg.inputs["Strength"].default_value = 0.25
    return [sw]

def proof(out_jpg, roots, views=((-35, 12), (0, 6), (145, 14)), res=720, samples=48, extra_dist=1.0):
    """Studio contact sheet: 3/4 front, front, 3/4 back. Cycles CPU, denoised. Removes the studio afterwards."""
    sc = bpy.context.scene; lo, hi = bbox(roots)
    temp = _studio(lo, hi)
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.render.resolution_x = res; sc.render.resolution_y = res
    try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 70; temp += [cam] + [o for o in sc.objects if o.name.startswith(("_key", "_fill", "_rim"))]
    ctr = (lo + hi) / 2; rad = (hi - lo).length / 2
    dist = rad / math.tan(math.atan(18 / 70)) * 1.15 * extra_dist
    tiles = []
    base = os.path.splitext(out_jpg)[0]
    for i, (az, el) in enumerate(views):
        a, e = math.radians(az), math.radians(el)
        cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = f"{base}_v{i}.png"; sc.render.filepath = p; bpy.ops.render.render(write_still=True); tiles.append(p)
    import subprocess  # bpy's venv has no PIL: stitch with ffmpeg (always installed here)
    ins = sum([["-i", t] for t in tiles], [])
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f"hstack=inputs={len(tiles)}", "-q:v", "3", out_jpg])
    if r.returncode == 0: [os.remove(t) for t in tiles]
    for o in temp:
        if o and o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)

def check_pivots(roots, tol=0.05):
    """Pivot rule (12 Nov): every variant root must sit inside its own footprint (xy), with no parent. A root left at
    the origin while its parts were built at an x-offset made sets place furniture up to 7.3 m off and spin it about
    the wrong point (backwash units merged into walls, chairs facing away). Fails the build."""
    bad = []
    for r in roots:
        lo, hi = bbox([r]); t = r.matrix_world.translation
        if r.parent is not None: bad.append(f"{r.name}: root has a parent")
        if not (lo.x - tol <= t.x <= hi.x + tol and lo.y - tol <= t.y <= hi.y + tol):
            bad.append(f"{r.name}: root at ({t.x:.2f}, {t.y:.2f}) outside footprint x {lo.x:.2f}..{hi.x:.2f}, y {lo.y:.2f}..{hi.y:.2f}")
    if bad:
        raise SystemExit("PIVOT CHECK FAILED (move the root under the object, lay variants out by moving roots):\n  " + "\n  ".join(bad))
    print(f"PIVOT CHECK: {len(roots)} root(s) OK")

def finish(asset_id, roots, here, proof_views=None, glb=True, blend=True, do_proof=True, **kw):
    """Save <id>.blend + <id>.glb, render proof.jpg, print and return stats."""
    check_pivots(roots)
    lo, hi = bbox(roots); dims = hi - lo; tris = tri_count(roots)
    print(f"STD {asset_id}: dims {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} m, tris {tris}")
    if glb: export_glb(os.path.join(here, asset_id + ".glb"), roots)
    if blend:
        bpy.ops.file.pack_all() if bpy.data.images else None
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(here, asset_id + ".blend"), compress=True)
    if do_proof: proof(os.path.join(here, "proof.jpg"), roots, **({"views": proof_views} if proof_views else {}), **kw)
    return dict(dims=tuple(round(d, 4) for d in dims), tris=tris)


# ---------------------------------------------------------------- the ONE way sets and films load standard assets
# (12 Nov) Library objects in an excluded collection are never evaluated: their matrix_world reads identity. A loader
# that trusted it shifted instances up to 7.3 m and pivoted them about the wrong point (furniture reversed, the wash
# bay merged into a wall). Every set and film uses load_variant / place / world_of; never a hand-rolled loader.
def world_of(o):
    """True world matrix from the parent chain (never o.matrix_world on unevaluated library objects)."""
    M = o.matrix_basis.copy()
    while o.parent is not None:
        M = o.parent.matrix_basis @ o.matrix_parent_inverse @ M; o = o.parent
    return M

def load_variant(blend_path, root_name, coll_name, scene=None):
    """Append one variant (its root and descendants) into a library collection excluded from the view layer, pivoted
    on the root's real placement (matrix_basis). Returns the collection, ready for place()."""
    scene = scene or bpy.context.scene
    with bpy.data.libraries.load(blend_path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    root_ob = next((o for o in dst.objects if o and o.name == root_name), None)
    if root_ob is None:
        raise KeyError(f"{root_name} not in {blend_path}")
    keep = set(); stack = [root_ob]
    while stack:
        o = stack.pop(); keep.add(o); stack.extend(o.children)
    coll = bpy.data.collections.new(coll_name); scene.collection.children.link(coll)
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection is coll: lc.exclude = True
    for o in keep: coll.objects.link(o)
    for o in dst.objects:
        if o and o not in keep: bpy.data.objects.remove(o, do_unlink=True)
    coll.instance_offset = root_ob.matrix_basis.translation.copy()
    return coll

def place(coll, name, loc, rot_z=0.0, parent_coll=None):
    """Instance a loaded variant. Its front (-Y) turns with rot_z: point it at what it serves."""
    inst = bpy.data.objects.new(name, None); inst.instance_type = "COLLECTION"; inst.instance_collection = coll
    inst.location = loc; inst.rotation_euler = (0, 0, rot_z)
    (parent_coll or bpy.context.scene.collection).objects.link(inst)
    return inst
