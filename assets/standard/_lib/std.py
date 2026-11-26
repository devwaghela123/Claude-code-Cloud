"""Shared helpers for the AVITOR Standard Kit (assets/standard). bpy 5.2.2 (also compatible with 4.2 LTS).

Conventions (README.md): metres, Z up, front (outlet / fan / face the viewer should see) faces -Y.
Floor units: origin at bottom centre. Ceiling units: origin at the ceiling plane centre, body hangs below (-Z) for the
flush face. Wall units: origin at the wall plane, body towards -Y.
Everything for one asset sits under one root empty "STD_<id>"; variants are separate roots ("STD_<id>__<variant>").

Canonical material & geometry API (merged New Method standard, 2026-11-26):
- Every box (`rbox`, `uv_box`) carries real metric cube-projected UVs by default (so tangent normal maps & 2K PBR work).
- `pbr_mat()` builds calibrated PBR shaders (prefers 2K PNG/EXR maps, auto-calibrates dark 1K diffuse maps against
  physical linear albedo [0.03..0.80], stretches roughness via MapRange, adds dual-scale anti-tiling & 2-sample crevice AO).
- `arch_glass()` passes 100% of sun/sky shadow & diffuse rays while preserving crisp camera/glossy reflections.
- `metal_mat()` builds micro-varied architectural metals.
- `load_polyhaven_blend()` appends clean CC0 Poly Haven models (strips Sphere_stash / LOD1-3 / GeometryNodes, auto-grounds).
- `proof()` renders ONE variant per proof sheet under a real CC0 HDRI + a 1:1 material close-up crop tile.
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
IES_DIR = os.path.join(HERE, "ies")
PH_LIB = os.path.join(REPO, "assets", "library", "polyhaven")
ACG_LIB = os.path.join(REPO, "assets", "library", "ambientcg")
_CACHE_TEX = os.path.join(os.environ.get("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache"), "ph", "tex")
_IMG_LUMA_CACHE = {}


# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    return sc


def root(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new("STD_" + name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.location = loc
    bpy.context.scene.collection.objects.link(e)
    return e


def _link(ob, parent, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def _mesh_obj(name, bm, mat, parent, smooth=False, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        me.materials.append(mat)
    return _link(ob, parent, coll=coll)


def apply_metric_box_uvs(bm, uv_scale=1.0):
    """Write real metric cube-projected UVs onto a bmesh (1.0 UV unit = 1.0 m at uv_scale=1.0)."""
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            v = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv_layer].uv = (v.x * uv_scale, v.y * uv_scale)
            elif ax >= ay:
                lp[uv_layer].uv = (v.y * uv_scale, v.z * uv_scale)
            else:
                lp[uv_layer].uv = (v.x * uv_scale, v.z * uv_scale)


def bevel(ob, width=0.003, segments=3, angle=35):
    """Real-world edges: nothing razor sharp. Bevel + weighted normals (kept live; applied on export)."""
    m = ob.modifiers.new("bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    m.harden_normals = True
    m.miter_outer = "MITER_ARC"
    w = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    w.keep_sharp = True
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def rbox(name, size, loc, mat=None, parent=None, bev=0.003, seg=3, rot=(0, 0, 0), uv_scale=1.0, coll=None):
    """Box of `size` (x, y, z) centred at `loc`, with real metric UVs and bevelled edges."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    apply_metric_box_uvs(bm, uv_scale=uv_scale)
    ob = _mesh_obj(name, bm, mat, parent, coll=coll)
    ob.location = loc
    ob.rotation_euler = rot
    if bev:
        bevel(ob, bev, seg)
    return ob


def uv_box(name, size, loc, rot=(0, 0, 0), mat=None, bevel_w=0.004, bevel_seg=3,
           uv_scale=1.0, coll=None, parent=None, smooth=False):
    """Architectural box helper (alias of rbox with explicit bevel_w/coll keywords)."""
    ob = rbox(name, size, loc, mat=mat, parent=parent, bev=bevel_w, seg=bevel_seg,
              rot=rot, uv_scale=uv_scale, coll=coll)
    if smooth and not bevel_w:
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def cyl(name, r, h, loc, mat=None, parent=None, rot=(0, 0, 0), verts=48, bev=0.002, seg=2, cap=True, coll=None):
    """Cylinder along local Z, centred at loc, with metric UVs."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=h)
    apply_metric_box_uvs(bm, uv_scale=1.0)
    ob = _mesh_obj(name, bm, mat, parent, coll=coll)
    ob.location = loc
    ob.rotation_euler = rot
    if bev:
        bevel(ob, bev, seg, angle=60)
    else:
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def torus(name, R, r, loc, mat=None, parent=None, rot=(0, 0, 0), major=64, minor=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=major, minor_segments=minor,
                                     location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name
    if mat is not None:
        ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent is not None:
        ob.parent = parent
    return ob


def tube(name, pts, r, mat=None, parent=None, bend=0.0, res=12):
    """Pipe along points (non-MEP decorative tubes only; HVAC/water pipes MUST use film/lib/mep.py)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = res // 4
    cu.use_fill_caps = True
    cu.resolution_u = 8
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    ob = bpy.data.objects.new(name, cu)
    if mat is not None:
        cu.materials.append(mat)
    _link(ob, parent)
    return ob


def array_grid(ob, nx=1, ny=1, nz=1, dx=0.0, dy=0.0, dz=0.0):
    for n, d, ax in ((nx, dx, 0), (ny, dy, 1), (nz, dz, 2)):
        if n > 1:
            a = ob.modifiers.new("arr%d" % ax, "ARRAY")
            a.count = n
            a.use_relative_offset = False
            a.use_constant_offset = True
            v = [0, 0, 0]
            v[ax] = d
            a.constant_offset_displace = v
    return ob


def text_plate(name, body, size, loc, mat, parent=None, rot=(math.pi / 2, 0, 0), extrude=0.0005, font=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    if font and os.path.exists(font):
        cu.font = bpy.data.fonts.load(font)
    ob = bpy.data.objects.new(name, cu)
    cu.materials.append(mat)
    ob.location = loc
    ob.rotation_euler = rot
    return _link(ob, parent)


def image_plane(name, img_path, w, h, loc, parent=None, rot=(math.pi / 2, 0, 0), emission=0.0):
    """Decal / label from a PNG (alpha respected). Production AVITOR decals MUST come from assets/standard/avitor/tex/."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=(w, h, 1), verts=bm.verts)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
    mat = bpy.data.materials.new(name + "_mat")
    mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(img_path, check_existing=True)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emission:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    b.inputs["Roughness"].default_value = 0.42
    ob = _mesh_obj(name, bm, mat, parent)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


# ---------------------------------------------------------------- colour & image helpers
def _srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


hex_to_lin = _srgb


def srgb_to_lin(rgb):
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)


def _clamp_dielectric_albedo(rgb, lo=0.03, hi=0.80):
    """Rule 5c: physically plausible dielectric base colour stays inside linear [0.03..0.80]."""
    return tuple(max(lo, min(hi, float(c))) for c in rgb)


def load_img(path, colorspace="sRGB"):
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img


def _measure_img_linear_luma(path):
    """Measure average linear luminance of an sRGB diffuse texture once (used to prevent albedo collapse)."""
    if path in _IMG_LUMA_CACHE:
        return _IMG_LUMA_CACHE[path]
    import numpy as np
    im = load_img(path, "sRGB")
    w, h = im.size
    if w == 0 or h == 0:
        return 0.5
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    rgb = px.reshape(h, w, 4)[::max(1, h // 64), ::max(1, w // 64), :3]
    # bpy image.pixels are stored in linear space when colorspace is sRGB; verify safely via mean
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    # Note: bpy.data.images.pixels returns scene-referred sRGB float for PNG/JPG before color management
    mean_luma = float(np.mean(0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]))
    _IMG_LUMA_CACHE[path] = mean_luma
    return mean_luma


def find_tex_map(tex_id, channel, folder=None):
    """Locate highest-resolution CC0 texture map (prefers 2K PNG/EXR over repo 1K JPG)."""
    ch_l = channel.lower()
    alias_1k = {"diffuse": "diff", "diff": "diff", "rough": "rough", "nor_gl": "nor", "nor": "nor"}
    alias_2k = {"diffuse": "diffuse", "diff": "diffuse", "rough": "rough", "nor_gl": "nor_gl", "nor": "nor_gl"}
    c2 = alias_2k.get(ch_l, ch_l)
    c1 = alias_1k.get(ch_l, ch_l)

    # 1. Check 2K folders first (repo tex_2k or local work cache)
    for base_root in (os.path.join(PH_LIB, "tex_2k"), _CACHE_TEX):
        base = os.path.join(base_root, tex_id)
        for ext in ("png", "exr", "jpg"):
            p = os.path.join(base, f"{tex_id}_{c2}_2k.{ext}")
            if os.path.exists(p):
                return p
    # 2. Check explicit folder or repo 1K CC0 libraries
    folders = [folder] if folder else [os.path.join(PH_LIB, "tex"), os.path.join(ACG_LIB, "tex")]
    for fd in folders:
        if not fd:
            continue
        for suf in (f"{c2}_2k", f"{c1}_2k", f"{c1}_1k", f"{c2}_1k"):
            for ext in ("png", "jpg", "exr"):
                p = os.path.join(fd, f"{tex_id}_{suf}.{ext}")
                if os.path.exists(p):
                    return p
    return None


# ---------------------------------------------------------------- materials (THE ONE SYSTEM)
def _principled(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, trans=0.0, ior=1.45, emis=None, emis_s=0.0,
                noise=0.08, bump=0.0, sheen=0.0, alpha=1.0, unclamped=False):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    if not unclamped and metal < 0.5 and trans < 0.5 and emis_s == 0.0:
        base = _clamp_dielectric_albedo(base)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Alpha"].default_value = alpha
    if emis is not None:
        b.inputs["Emission Color"].default_value = (*emis, 1)
        b.inputs["Emission Strength"].default_value = emis_s
    if noise > 0:
        tc = N.new("ShaderNodeTexCoord")
        nz = N.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 180
        nz.inputs["Detail"].default_value = 6
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0, rough - noise)
        mr.inputs["To Max"].default_value = min(1, rough + noise)
        L.new(nz.outputs["Fac"], mr.inputs["Value"])
        L.new(mr.outputs["Result"], b.inputs["Roughness"])
        if bump > 0:
            bp = N.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            bp.inputs["Distance"].default_value = 0.001
            L.new(nz.outputs["Fac"], bp.inputs["Height"])
            L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return mat


def pbr_mat(name, tex_id=None, folder=None, diff_path=None, rough_path=None, norm_path=None,
            uv_scale=(1.0, 1.0), base_tint=(1.0, 1.0, 1.0), target_albedo=None,
            val_mult=1.0, sat_mult=1.0, hue=0.5,
            rough_from=(0.15, 0.85), rough_to=(0.30, 0.65),
            normal_strength=0.40, macro_var=0.06, macro_scale=0.35,
            ao_dist=0.35, ao_dark=0.14, coat=0.0, coat_rough=0.15,
            sheen=0.0, sheen_rough=0.5, metallic=0.0, use_box=False):
    """Canonical calibrated PBR architectural material (replaces dark-tint 1K shaders).
    - Prefers 2K PNG/EXR maps; falls back to repo 1K JPGs.
    - When `target_albedo` (linear 0.03..0.80) is given, automatically normalizes dark diffuse maps
      (e.g. white_plaster_02 at linear 0.24) so tinting never collapses walls into a brown bunker.
    - Uses real metric UVs by default (BOX optional), stretched roughness MapRange, dual-scale macro
      anti-tiling, and 2-sample local crevice AO.
    """
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    if tex_id:
        diff_path = diff_path or find_tex_map(tex_id, "diffuse", folder=folder)
        rough_path = rough_path or find_tex_map(tex_id, "rough", folder=folder)
        norm_path = norm_path or find_tex_map(tex_id, "nor_gl", folder=folder)

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = coat_rough
    bsdf.inputs["Sheen Weight"].default_value = sheen
    bsdf.inputs["Sheen Roughness"].default_value = sheen_rough

    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    if isinstance(uv_scale, (int, float)):
        uv_scale = (uv_scale, uv_scale)
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], uv_scale[0])
    L.new(tc.outputs["Object" if use_box else "UV"], mp.inputs["Vector"])

    # Macro low-frequency variation (breaks repetition on walls/floors)
    macro_nz = N.new("ShaderNodeTexNoise")
    macro_nz.inputs["Scale"].default_value = macro_scale
    macro_nz.inputs["Detail"].default_value = 3.5
    macro_nz.inputs["Roughness"].default_value = 0.55
    L.new(tc.outputs["Object"], macro_nz.inputs["Vector"])

    # --- Base Color (auto-calibrated against albedo collapse!) ---
    eff_val = val_mult
    if diff_path and os.path.exists(diff_path):
        if target_albedo is not None:
            src_luma = _measure_img_linear_luma(diff_path)
            # Lift dark maps safely in linear space while keeping highlight ceiling <= 0.80
            eff_val = val_mult * min(2.4, max(0.35, float(target_albedo) / max(src_luma, 0.08)))
        td = N.new("ShaderNodeTexImage")
        td.image = load_img(diff_path, "sRGB")
        if use_box:
            td.projection = "BOX"
            td.projection_blend = 0.25
        L.new(mp.outputs["Vector"], td.inputs["Vector"])

        hsv = N.new("ShaderNodeHueSaturation")
        hsv.inputs["Hue"].default_value = hue
        hsv.inputs["Saturation"].default_value = sat_mult
        hsv.inputs["Value"].default_value = eff_val
        L.new(td.outputs["Color"], hsv.inputs["Color"])
        col_out = hsv.outputs["Color"]

        if base_tint != (1.0, 1.0, 1.0):
            mt = N.new("ShaderNodeMix")
            mt.data_type = "RGBA"
            mt.blend_type = "MULTIPLY"
            mt.inputs["Factor"].default_value = 1.0
            mt.inputs["B"].default_value = (*base_tint, 1.0)
            L.new(col_out, mt.inputs["A"])
            col_out = mt.outputs["Result"]
    else:
        rgb = N.new("ShaderNodeRGB")
        c = _clamp_dielectric_albedo(tuple(v * eff_val for v in base_tint)) if metallic < 0.5 else tuple(v * eff_val for v in base_tint)
        rgb.outputs[0].default_value = (*c, 1.0)
        col_out = rgb.outputs[0]

    if macro_var > 0.001:
        mr_m = N.new("ShaderNodeMapRange")
        mr_m.inputs["From Min"].default_value = 0.25
        mr_m.inputs["From Max"].default_value = 0.75
        mr_m.inputs["To Min"].default_value = 1.0 - macro_var
        mr_m.inputs["To Max"].default_value = 1.0 + macro_var
        L.new(macro_nz.outputs["Fac"], mr_m.inputs["Value"])
        mix_m = N.new("ShaderNodeMix")
        mix_m.data_type = "RGBA"
        mix_m.blend_type = "MULTIPLY"
        mix_m.inputs["Factor"].default_value = 1.0
        L.new(col_out, mix_m.inputs["A"])
        L.new(mr_m.outputs["Result"], mix_m.inputs["B"])
        col_out = mix_m.outputs["Result"]

    if ao_dark > 0.001:
        ao = N.new("ShaderNodeAmbientOcclusion")
        ao.samples = 2
        ao.only_local = True
        ao.inputs["Distance"].default_value = ao_dist
        L.new(col_out, ao.inputs["Color"])
        ao_map = N.new("ShaderNodeMapRange")
        ao_map.inputs["From Min"].default_value = 0.0
        ao_map.inputs["From Max"].default_value = 1.0
        ao_map.inputs["To Min"].default_value = 1.0 - ao_dark
        ao_map.inputs["To Max"].default_value = 1.0
        L.new(ao.outputs["AO"], ao_map.inputs["Value"])
        mix_ao = N.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 1.0
        L.new(col_out, mix_ao.inputs["A"])
        L.new(ao_map.outputs["Result"], mix_ao.inputs["B"])
        col_out = mix_ao.outputs["Result"]

    L.new(col_out, bsdf.inputs["Base Color"])

    # --- Roughness (stretched micro-contrast + macro modulation) ---
    if rough_path and os.path.exists(rough_path):
        tr = N.new("ShaderNodeTexImage")
        tr.image = load_img(rough_path, "Non-Color")
        if use_box:
            tr.projection = "BOX"
            tr.projection_blend = 0.25
        L.new(mp.outputs["Vector"], tr.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = rough_from[0]
        mr.inputs["From Max"].default_value = rough_from[1]
        mr.inputs["To Min"].default_value = rough_to[0]
        mr.inputs["To Max"].default_value = rough_to[1]
        L.new(tr.outputs["Color"], mr.inputs["Value"])

        mr_add = N.new("ShaderNodeMapRange")
        mr_add.inputs["From Min"].default_value = 0.25
        mr_add.inputs["From Max"].default_value = 0.75
        mr_add.inputs["To Min"].default_value = -0.05
        mr_add.inputs["To Max"].default_value = 0.05
        L.new(macro_nz.outputs["Fac"], mr_add.inputs["Value"])
        add_r = N.new("ShaderNodeMath")
        add_r.operation = "ADD"
        add_r.use_clamp = True
        L.new(mr.outputs["Result"], add_r.inputs[0])
        L.new(mr_add.outputs["Result"], add_r.inputs[1])
        L.new(add_r.outputs["Value"], bsdf.inputs["Roughness"])
    else:
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.25
        mr.inputs["From Max"].default_value = 0.75
        mr.inputs["To Min"].default_value = rough_to[0]
        mr.inputs["To Max"].default_value = rough_to[1]
        L.new(macro_nz.outputs["Fac"], mr.inputs["Value"])
        L.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # --- Tangent Normal Map ---
    if norm_path and os.path.exists(norm_path) and normal_strength > 0.001:
        tn = N.new("ShaderNodeTexImage")
        tn.image = load_img(norm_path, "Non-Color")
        if use_box:
            tn.projection = "BOX"
            tn.projection_blend = 0.25
        L.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nm = N.new("ShaderNodeNormalMap")
        nm.space = "TANGENT"
        nm.inputs["Strength"].default_value = normal_strength
        L.new(tn.outputs["Color"], nm.inputs["Color"])
        L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def arch_glass(name="arch_glass", tint=(0.96, 0.985, 0.975), rough=0.015, ior=1.52):
    """Canonical architectural glass: reflects room/sky cleanly while passing 100% of sun/sky shadow & diffuse rays."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    out = N["Material Output"]
    bsdf = N["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Transmission Weight"].default_value = 1.0

    lp = N.new("ShaderNodeLightPath")
    mx_ray = N.new("ShaderNodeMath")
    mx_ray.operation = "MAXIMUM"
    L.new(lp.outputs["Is Shadow Ray"], mx_ray.inputs[0])
    L.new(lp.outputs["Is Diffuse Ray"], mx_ray.inputs[1])

    tr = N.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (tint[0], tint[1], tint[2], 1.0)

    mix = N.new("ShaderNodeMixShader")
    L.new(mx_ray.outputs["Value"], mix.inputs["Fac"])
    L.new(bsdf.outputs["BSDF"], mix.inputs[1])
    L.new(tr.outputs["BSDF"], mix.inputs[2])
    L.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def metal_mat(name, color_hex, rough=0.25, noise_scale=120.0, bump_str=0.04, metallic=1.0):
    """Canonical architectural metal with fine micro-roughness & micro-bump."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*_srgb(color_hex), 1.0)
    b.inputs["Metallic"].default_value = metallic
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = noise_scale
    nz.inputs["Detail"].default_value = 6.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.02, rough - 0.06)
    mr.inputs["To Max"].default_value = min(0.95, rough + 0.06)
    L.new(nz.outputs["Fac"], mr.inputs["Value"])
    L.new(mr.outputs["Result"], b.inputs["Roughness"])
    if bump_str > 0:
        bp = N.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = 0.001
        L.new(nz.outputs["Fac"], bp.inputs["Height"])
        L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return mat


LIB = {
    # AVITOR cabinet: warm light-grey powder coat as in CAD renders (linear ~0.66, inside 0.03..0.80)
    "powder_coat":      dict(base=_srgb("#D6D3CB"), rough=0.42, noise=0.06, bump=0.08),
    "powder_coat_dark": dict(base=_srgb("#3A3C3F"), rough=0.45, noise=0.06, bump=0.08),
    "white_abs":        dict(base=_srgb("#E3E2DD"), rough=0.32, noise=0.04),
    "white_gloss":      dict(base=_srgb("#E6E5E0"), rough=0.18, coat=0.3, noise=0.03),
    "black_plastic":    dict(base=_srgb("#1E1F21"), rough=0.45, noise=0.06),
    "grey_plastic":     dict(base=_srgb("#8A8D90"), rough=0.4, noise=0.05),
    "fan_blade":        dict(base=_srgb("#1C1D1F"), rough=0.35, noise=0.04),
    "galvanized":       dict(base=_srgb("#A9ADB0"), rough=0.38, metal=1.0, noise=0.12, bump=0.05),
    "steel_brushed":    dict(base=_srgb("#B8BBBE"), rough=0.3, metal=1.0, noise=0.08),
    "stainless":        dict(base=_srgb("#C9CCCF"), rough=0.22, metal=1.0, noise=0.05),
    "aluminium_fin":    dict(base=_srgb("#C3C7CB"), rough=0.28, metal=1.0, noise=0.1),
    "copper":           dict(base=_srgb("#C77B4E"), rough=0.3, metal=1.0, noise=0.1),
    "brass":            dict(base=_srgb("#C9A55A"), rough=0.3, metal=1.0, noise=0.08),
    "chrome":           dict(base=_srgb("#E6E8EA"), rough=0.06, metal=1.0, noise=0.02),
    "rubber":           dict(base=_srgb("#1F1F1F"), rough=0.8, noise=0.05),
    "insulation_black": dict(base=_srgb("#222222"), rough=0.85, noise=0.08, bump=0.25),
    "jacket_blue":      dict(base=_srgb("#1F5FAF"), rough=0.4, noise=0.05),
    "jacket_red":       dict(base=_srgb("#C0322B"), rough=0.4, noise=0.05),
    "upvc_grey":        dict(base=_srgb("#9DA2A6"), rough=0.35, noise=0.04),
    "upvc_white":       dict(base=_srgb("#E2E2DE"), rough=0.3, noise=0.04),
    "cpvc_cream":       dict(base=_srgb("#E4D8BA"), rough=0.35, noise=0.04),
    "glass":            dict(base=(1, 1, 1), rough=0.02, trans=1.0, ior=1.5, noise=0.0, unclamped=True),
    "screen_off":       dict(base=_srgb("#18191B"), rough=0.08, coat=1.0, noise=0.0),
    "led_white":        dict(base=(1, 1, 1), rough=0.5, emis=(1, 0.97, 0.92), emis_s=6.0, noise=0.0, unclamped=True),
    "led_blue":         dict(base=_srgb("#3C8CFF"), rough=0.5, emis=_srgb("#3C8CFF"), emis_s=4.0, noise=0.0, unclamped=True),
    "label_red":        dict(base=_srgb("#C8102E"), rough=0.4, noise=0.02),
    "label_blue":       dict(base=_srgb("#0057B8"), rough=0.4, noise=0.02),
}


def M(key, **over):
    """Standard material by key (one shared material per key per file)."""
    if key == "glass" and not over:
        return arch_glass("std_glass")
    d = dict(LIB[key])
    d.update(over)
    return _principled("std_" + key + ("_" + "_".join(f"{k}{v}" for k, v in over.items()) if over else ""), **d)


# ---------------------------------------------------------------- stats / export / proof
def _descendants(r):
    out = []
    for o in bpy.context.scene.objects:
        p = o
        while p is not None:
            if p is r:
                out.append(o)
                break
            p = p.parent
    return out


def tri_count(roots):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    n = 0
    for r in roots:
        for o in _descendants(r):
            if o.type in {"MESH", "CURVE", "FONT"}:
                ev = o.evaluated_get(dg)
                try:
                    me = ev.to_mesh()
                    me.calc_loop_triangles()
                    n += len(me.loop_triangles)
                    ev.to_mesh_clear()
                except RuntimeError:
                    pass
    return n


def bbox(roots):
    """World bounds of the evaluated geometry (curves and text included)."""
    import numpy as np
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for r in roots:
        for o in _descendants(r):
            if o.type in {"MESH", "CURVE", "FONT"}:
                ev = o.evaluated_get(dg)
                try:
                    me = ev.to_mesh()
                except RuntimeError:
                    continue
                n = len(me.vertices)
                if n:
                    a = np.zeros(n * 3)
                    me.vertices.foreach_get("co", a)
                    a = a.reshape(-1, 3)
                    Mw = np.array(o.matrix_world)
                    pts.append(a @ Mw[:3, :3].T + Mw[:3, 3])
                ev.to_mesh_clear()
    P = np.vstack(pts)
    return Vector(P.min(0)), Vector(P.max(0))


def export_glb(path, roots):
    bpy.ops.object.select_all(action="DESELECT")
    for r in roots:
        for o in _descendants(r):
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_materials="EXPORT", export_image_format="AUTO")


def _studio(lo, hi):
    """Real HDRI + soft key/rim lookdev studio for asset proofs (never flat grey ambient)."""
    sc = bpy.context.scene
    size = max((hi - lo).length, 0.3)
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    z0 = lo.z
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=40, size=0.5)
    for v in bm.verts:
        t = v.co.y + 0.5
        v.co.x *= size * 30
        v.co.y = (t - 0.5) * size * 30 + cy
        v.co.z = z0
    me = bpy.data.meshes.new("sweep")
    bm.to_mesh(me)
    bm.free()
    sw = bpy.data.objects.new("_studio_sweep", me)
    sc.collection.objects.link(sw)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(_principled("_studio_floor", _srgb("#3C3F44"), rough=0.38, noise=0.05))

    def area(name, loc, size_, energy, color=(1, 1, 1)):
        l = bpy.data.lights.new(name, "AREA")
        l.shape = "RECTANGLE"
        l.size = size_
        l.size_y = size_ * 0.65
        l.energy = energy
        l.color = color
        l.spread = math.radians(75)
        o = bpy.data.objects.new(name, l)
        sc.collection.objects.link(o)
        o.location = loc
        d = Vector((cx, cy, (lo.z + hi.z) / 2)) - Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False
        return o

    s = size
    area("_key", (cx - 1.6 * s, cy - 2.0 * s, z0 + 2.2 * s), 1.6 * s, 210 * s * s, (1, 0.97, 0.93))
    area("_rim", (cx + 1.0 * s, cy + 2.0 * s, z0 + 2.2 * s), 1.0 * s, 180 * s * s, (0.85, 0.92, 1.0))

    w = bpy.data.worlds.new("_studio_world")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    hdri = os.path.join(PH_LIB, "hdri", "evening_road_01_puresky_2k.hdr")
    if os.path.exists(hdri):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = load_img(hdri, "Linear Rec.709")
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.55
    else:
        bg.inputs["Color"].default_value = (*_srgb("#32363D"), 1)
        bg.inputs["Strength"].default_value = 0.35
    return [sw]


def proof(out_jpg, roots, views=((-35, 12), (0, 6)), res=720, samples=48, extra_dist=1.0, include_crop=True):
    """New-Method asset proof: renders ONE variant per frame under a real CC0 HDRI + a 1:1 material close-up crop.
    Eliminates tiny 3-variant-per-tile proofs that hid plastic materials and missing textures."""
    import subprocess
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    if hasattr(sc.cycles, "use_light_tree"):
        sc.cycles.use_light_tree = True
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    base, ext = os.path.splitext(out_jpg)
    # Render one variant cleanly per proof file (when >1 roots, isolate each root)
    all_desc = {r: _descendants(r) for r in roots}
    for idx, r in enumerate(roots):
        for other, objs in all_desc.items():
            for o in objs:
                o.hide_render = (other is not r)
        lo, hi = bbox([r])
        temp = _studio(lo, hi)
        cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        cam.data.lens = 70
        temp += [cam] + [o for o in sc.objects if o.name.startswith(("_key", "_fill", "_rim"))]
        ctr = (lo + hi) / 2
        rad = max((hi - lo).length / 2, 0.15)
        dist = rad / math.tan(math.atan(18 / 70)) * 1.15 * extra_dist

        tiles = []
        vlist = list(views)
        for i, (az, el) in enumerate(vlist):
            a, e = math.radians(az), math.radians(el)
            cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
            cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
            p = f"{base}_{idx}_v{i}.png"
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            tiles.append(p)
        if include_crop:
            # 1:1 close-up material crop at 0.42x distance to expose surface micro-texture, bevels & UVs
            a, e = math.radians(-22), math.radians(8)
            cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * (dist * 0.42)
            cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
            p = f"{base}_{idx}_crop.png"
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            tiles.append(p)

        dest = out_jpg if len(roots) == 1 else f"{base}_{r.name.split('__')[-1]}{ext}"
        ins = sum([["-i", t] for t in tiles], [])
        res_ff = subprocess.run(["ffmpeg", "-v", "error", "-y", *ins,
                                 "-filter_complex", f"hstack=inputs={len(tiles)}", "-q:v", "3", dest])
        if res_ff.returncode == 0:
            for t in tiles:
                os.remove(t)
        for o in temp:
            if o and o.name in bpy.data.objects:
                bpy.data.objects.remove(o, do_unlink=True)
    # Restore visibility
    for objs in all_desc.values():
        for o in objs:
            o.hide_render = False


def check_pivots(roots, tol=0.05):
    """Pivot rule (12 Nov): every variant root must sit inside its own footprint (xy), with no parent."""
    bad = []
    for r in roots:
        lo, hi = bbox([r])
        t = r.matrix_world.translation
        if r.parent is not None:
            bad.append(f"{r.name}: root has a parent")
        if not (lo.x - tol <= t.x <= hi.x + tol and lo.y - tol <= t.y <= hi.y + tol):
            bad.append(f"{r.name}: root at ({t.x:.2f}, {t.y:.2f}) outside footprint x {lo.x:.2f}..{hi.x:.2f}, y {lo.y:.2f}..{hi.y:.2f}")
    if bad:
        raise SystemExit("PIVOT CHECK FAILED (move the root under the object, lay variants out by moving roots):\n  " + "\n  ".join(bad))
    print(f"PIVOT CHECK: {len(roots)} root(s) OK")


def finish(asset_id, roots, here, proof_views=None, glb=True, blend=True, do_proof=True, **kw):
    """Save <id>.blend + <id>.glb, render per-variant HDRI proof + 1:1 crop, print and return stats."""
    check_pivots(roots)
    lo, hi = bbox(roots)
    dims = hi - lo
    tris = tri_count(roots)
    print(f"STD {asset_id}: dims {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} m, tris {tris}")
    if glb:
        export_glb(os.path.join(here, asset_id + ".glb"), roots)
    if blend:
        if bpy.data.images:
            bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(here, asset_id + ".blend"), compress=True)
    if do_proof:
        proof(os.path.join(here, "proof.jpg"), roots, **({"views": proof_views} if proof_views else {}), **kw)
    return dict(dims=tuple(round(d, 4) for d in dims), tris=tris)


# ---------------------------------------------------------------- the ONE way sets and films load standard assets
def world_of(o):
    """True world matrix from the parent chain (never o.matrix_world on unevaluated library objects)."""
    M_ = o.matrix_basis.copy()
    while o.parent is not None:
        M_ = o.parent.matrix_basis @ o.matrix_parent_inverse @ M_
        o = o.parent
    return M_


def load_variant(blend_path, root_name, coll_name, scene=None):
    """Append one variant (its root and descendants) into a library collection excluded from the view layer, pivoted
    on the root's real placement (matrix_basis). Returns the collection, ready for place()."""
    scene = scene or bpy.context.scene
    with bpy.data.libraries.load(blend_path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    root_ob = next((o for o in dst.objects if o and o.name == root_name), None)
    if root_ob is None:
        raise KeyError(f"{root_name} not in {blend_path}")
    keep = set()
    stack = [root_ob]
    while stack:
        o = stack.pop()
        keep.add(o)
        stack.extend(o.children)
    coll = bpy.data.collections.new(coll_name)
    scene.collection.children.link(coll)
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection is coll:
            lc.exclude = True
    for o in keep:
        coll.objects.link(o)
    for o in dst.objects:
        if o and o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    coll.instance_offset = root_ob.matrix_basis.translation.copy()
    return coll


def place(coll, name, loc, rot_z=0.0, parent_coll=None):
    """Instance a loaded variant. Its front (-Y) turns with rot_z: point it at what it serves."""
    inst = bpy.data.objects.new(name, None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = coll
    inst.location = loc
    inst.rotation_euler = (0, 0, rot_z)
    (parent_coll or bpy.context.scene.collection).objects.link(inst)
    return inst


def load_polyhaven_blend(blend_path, coll, prefix, loc=(0, 0, 0), rot_z_deg=0.0,
                         scale=1.0, ground_z=None, override_mat=None):
    """Append clean hero mesh objects from a CC0 Poly Haven .blend (strips Sphere_stash, LOD1-3, GeometryNodes)
    and optionally auto-grounds to `ground_z`."""
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        keep = []
        for n in data_from.objects:
            nl = n.lower()
            if "stash" in nl or "_lod1" in nl or "_lod2" in nl or "_lod3" in nl or "geometry_nodes" in nl:
                continue
            keep.append(n)
        data_to.objects = keep

    rt = bpy.data.objects.new(prefix, None)
    coll.objects.link(rt)
    meshes = []
    appended = [o for o in data_to.objects if o is not None and o.type in ("MESH", "EMPTY")]
    appended_set = set(appended)
    for o in appended:
        if o.name in bpy.data.objects:
            o.name = f"{prefix}_{o.name}"
        coll.objects.link(o)
        if o.parent is None or o.parent not in appended_set:
            o.parent = rt
        if o.type == "MESH":
            meshes.append(o)
            if override_mat is not None:
                o.data.materials.clear()
                o.data.materials.append(override_mat)

    rt.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    rt.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    rt.location = loc
    bpy.context.view_layer.update()

    if ground_z is not None and meshes:
        min_z = 1e9
        for o in meshes:
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                if wc.z < min_z:
                    min_z = wc.z
        rt.location.z += (ground_z - min_z)
        bpy.context.view_layer.update()
    return rt, meshes
