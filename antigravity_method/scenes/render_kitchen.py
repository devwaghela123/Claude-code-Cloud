"""Shot 7 (`[property]`, 2:05): Architectural Luxury Mumbai Kitchen + Real Refractive Hot Water at the Tap.
Script beat: "A cool kitchen with hot water at the tap..."
- 4-wall enclosed architectural kitchen (matte lime plaster, honed Pietra Grey marble waterfall island
  & backsplash, fluted warm Burma-teak lower cabinetry, recessed 25mm ceiling shadow gap).
- Warm 2800K under-cabinet LED task strip + brass linear island pendant + recessed IES downlights,
  contrasted against cool blue-hour balcony window daylight on the left.
- Sculpted brushed-brass gooseneck kitchen faucet pouring a REAL refractive IOR 1.333 hot-water stream
  into a matte charcoal undermount sink with backlit rising warm steam wisps!

Run:
  blender -b --python render_kitchen.py -- --mode check
  blender -b --python render_kitchen.py -- --mode 1080p
"""
import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AM_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
REPO = os.path.abspath(os.path.join(AM_DIR, ".."))
sys.path.insert(0, os.path.join(AM_DIR, "lib"))

import bpy
import bmesh
from mathutils import Vector, Quaternion
import new_method as nm


def sweep_tube(name, pts, radius, mat, coll, segs=24):
    bm = bmesh.new()
    n = len(pts)
    T = []
    for i in range(n):
        if i == 0: t = pts[1] - pts[0]
        elif i == n - 1: t = pts[-1] - pts[-2]
        else: t = (pts[i + 1] - pts[i]).normalized() + (pts[i] - pts[i - 1]).normalized()
        T.append(t.normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = T[0].cross(up).normalized()
    rings = []
    for i in range(n):
        if i > 0:
            ax = T[i - 1].cross(T[i])
            if ax.length > 1e-7:
                N = Quaternion(ax.normalized(), T[i - 1].angle(T[i])) @ N
        N = (N - T[i] * N.dot(T[i])).normalized()
        B = T[i].cross(N)
        rings.append([bm.verts.new(pts[i] + (N * math.cos(2 * math.pi * k / segs) + B * math.sin(2 * math.pi * k / segs)) * radius)
                      for k in range(segs)])
    for i in range(n - 1):
        for k in range(segs):
            q = (k + 1) % segs
            bm.faces.new((rings[i][k], rings[i][q], rings[i + 1][q], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def build_gooseneck_faucet_and_hot_water(coll, base_loc, mat_brass, mat_water):
    """Sculpted brushed-brass gooseneck kitchen faucet + refractive IOR 1.333 hot-water stream + rising steam."""
    bx, by, bz = base_loc
    # Base escutcheon + side lever handle
    nm.make_box("Tap_Base", (0.056, 0.056, 0.018), (bx, by, bz + 0.009), mat=mat_brass, bevel_w=0.008, coll=coll)
    nm.make_box("Tap_Lever", (0.085, 0.016, 0.016), (bx + 0.055, by, bz + 0.068), mat=mat_brass, bevel_w=0.004, coll=coll)

    # Smooth gooseneck arch pointing forward (-Y) over sink basin
    pts = []
    for k in range(10):
        pts.append(Vector((bx, by, bz + 0.01 + k * 0.026)))
    arch_r = 0.095
    arch_cz = bz + 0.255
    arch_cy = by - arch_r
    for k in range(1, 21):
        a = math.pi * k / 20.0
        pts.append(Vector((bx, arch_cy + arch_r * math.cos(a), arch_cz + arch_r * math.sin(a))))
    tip_y = arch_cy - arch_r
    pts.append(Vector((bx, tip_y, arch_cz - 0.032)))
    sweep_tube("Tap_Gooseneck", pts, 0.0125, mat_brass, coll, segs=28)

    # Real refractive IOR 1.333 flowing hot-water stream (gently necked & rippled as real tap flow!)
    stream_top = arch_cz - 0.030
    stream_bot = bz - 0.165
    bm_s = bmesh.new()
    segs = 24
    nz = 36
    rings = []
    for j in range(nz + 1):
        t = j / nz
        z = stream_top + t * (stream_bot - stream_top)
        # Natural gravity acceleration taper + organic laminar ripples
        r = 0.0078 * (1.0 - 0.30 * (t ** 0.7)) * (1.0 + 0.08 * math.sin(t * 28.0))
        y_off = -0.008 * t
        rings.append([bm_s.verts.new((bx + r * math.cos(2 * math.pi * i / segs),
                                      tip_y + y_off + r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for j in range(nz):
        for i in range(segs):
            q = (i + 1) % segs
            bm_s.faces.new((rings[j][i], rings[j][q], rings[j + 1][q], rings[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
    me_s = bpy.data.meshes.new("Tap_HotWater_Stream"); bm_s.to_mesh(me_s); bm_s.free()
    for p in me_s.polygons: p.use_smooth = True
    me_s.materials.append(mat_water)
    ob_s = bpy.data.objects.new("Tap_HotWater_Stream", me_s)
    coll.objects.link(ob_s)

    # Small glistening hot water pool & splash ring in sink bottom
    bm_p = bmesh.new()
    bmesh.ops.create_circle(bm_p, cap_ends=True, segments=32, radius=0.14)
    me_p = bpy.data.meshes.new("Sink_WaterPool"); bm_p.to_mesh(me_p); bm_p.free()
    me_p.materials.append(mat_water)
    ob_p = bpy.data.objects.new("Sink_WaterPool", me_p)
    ob_p.location = (bx, tip_y - 0.01, bz - 0.158)
    coll.objects.link(ob_p)

    # Backlit warm rising hot-water steam volume right above the sink basin!
    bm_v = bmesh.new()
    bmesh.ops.create_cube(bm_v, size=1.0)
    bmesh.ops.scale(bm_v, vec=Vector((0.58, 0.48, 0.72)), verts=bm_v.verts)
    me_v = bpy.data.meshes.new("Tap_Steam_Vol"); bm_v.to_mesh(me_v); bm_v.free()
    ob_v = bpy.data.objects.new("Tap_Steam_Vol", me_v)
    ob_v.location = (bx, tip_y - 0.02, bz + 0.24)
    coll.objects.link(ob_v)

    mv = bpy.data.materials.new("Tap_Steam_Mat")
    mv.use_nodes = True
    nt = mv.node_tree; N, L = nt.nodes, nt.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    vol = N.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (1.0, 0.96, 0.92, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.52

    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # Radial horizontal softness from center (0.5, 0.5)
    sx = N.new("ShaderNodeMath"); sx.operation = "SUBTRACT"; sx.inputs[1].default_value = 0.5
    L.new(sep.outputs["X"], sx.inputs[0])
    sy = N.new("ShaderNodeMath"); sy.operation = "SUBTRACT"; sy.inputs[1].default_value = 0.5
    L.new(sep.outputs["Y"], sy.inputs[0])
    sx2 = N.new("ShaderNodeMath"); sx2.operation = "MULTIPLY"; L.new(sx.outputs["Value"], sx2.inputs[0]); L.new(sx.outputs["Value"], sx2.inputs[1])
    sy2 = N.new("ShaderNodeMath"); sy2.operation = "MULTIPLY"; L.new(sy.outputs["Value"], sy2.inputs[0]); L.new(sy.outputs["Value"], sy2.inputs[1])
    r2 = N.new("ShaderNodeMath"); r2.operation = "ADD"; L.new(sx2.outputs["Value"], r2.inputs[0]); L.new(sy2.outputs["Value"], r2.inputs[1])

    r_fade = N.new("ShaderNodeValToRGB"); r_fade.color_ramp.interpolation = "EASE"
    re = r_fade.color_ramp.elements
    re[0].position = 0.0; re[0].color = (1.0, 1.0, 1.0, 1.0)
    re[1].position = 0.20; re[1].color = (0.0, 0.0, 0.0, 1.0)
    L.new(r2.outputs["Value"], r_fade.inputs["Fac"])

    z_fade = N.new("ShaderNodeValToRGB"); z_fade.color_ramp.interpolation = "EASE"
    ze = z_fade.color_ramp.elements
    ze[0].position = 0.0; ze[0].color = (0.0, 0.0, 0.0, 1.0)
    ze[1].position = 1.0; ze[1].color = (0.0, 0.0, 0.0, 1.0)
    ze.new(0.22).color = (1.0, 1.0, 1.0, 1.0)
    ze.new(0.68).color = (0.35, 0.35, 0.35, 1.0)
    L.new(sep.outputs["Z"], z_fade.inputs["Fac"])

    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3.4, 3.4, 1.8)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 5.0; nz.inputs["Distortion"].default_value = 1.2
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nr = N.new("ShaderNodeValToRGB")
    ne = nr.color_ramp.elements
    ne[0].position = 0.42; ne[0].color = (0.0, 0.0, 0.0, 1.0)
    ne[1].position = 0.74; ne[1].color = (1.0, 1.0, 1.0, 1.0)
    L.new(nz.outputs["Fac"], nr.inputs["Fac"])

    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    L.new(r_fade.outputs["Color"], m1.inputs[0]); L.new(z_fade.outputs["Color"], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    L.new(m1.outputs["Value"], m2.inputs[0]); L.new(nr.outputs["Color"], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = 1.65
    L.new(m2.outputs["Value"], m3.inputs[0])

    L.new(m3.outputs["Value"], vol.inputs["Density"])
    L.new(vol.outputs["Volume"], out.inputs["Volume"])
    me_v.materials.append(mv)


def build_scene(mode="final", dry_run=False):
    sc = nm.reset_scene()
    res, spp, adapt = nm.mode_settings(mode, spp_check=10, spp_draft=24, spp_final=48, spp_1080p=80)
    nm.setup_cycles(sc, res=res, samples=spp, adaptive=adapt,
                    volume_bounces=0, diffuse_bounces=5, glossy_bounces=4, trans_bounces=8,
                    use_guiding=True, exposure=0.58, look="AgX - Medium High Contrast")
    nm.setup_compositor(sc, bloom_thresh=1.25, bloom_mix=-0.85, bloom_size=7, dispersion=0.0010, vignette=0.14)
    coll = sc.collection

    # --- Architectural Kitchen Materials ---
    mat_plaster = nm.make_pbr_mat(
        "Kit_Plaster", tex_id="beige_wall_001", uv_scale=(0.45, 0.45),
        base_tint=(0.90, 0.87, 0.82), val_mult=0.92, sat_mult=0.45,
        rough_to=(0.62, 0.88), normal_strength=0.28, macro_var=0.06, ao_dark=0.18,
    )
    mat_ceiling = nm.make_pbr_mat(
        "Kit_Ceiling", tex_id="plaster_grey_04", uv_scale=(0.45, 0.45),
        base_tint=(0.94, 0.92, 0.89), val_mult=0.95, sat_mult=0.16,
        rough_to=(0.76, 0.92), normal_strength=0.12, ao_dark=0.14,
    )
    mat_floor = nm.make_pbr_mat(
        "Kit_TerrazzoFloor", tex_id="terrazzo_tiles", uv_scale=(0.65, 0.65),
        base_tint=(0.82, 0.79, 0.75), val_mult=0.88, sat_mult=0.42,
        rough_to=(0.24, 0.44), normal_strength=0.22, macro_var=0.05, ao_dark=0.20,
    )
    mat_pietra = nm.make_pbr_mat(
        "Kit_PietraMarble", tex_id="marble_01", uv_scale=(0.55, 0.55),
        base_tint=(0.18, 0.185, 0.195), val_mult=0.58, sat_mult=0.22,
        rough_to=(0.14, 0.30), normal_strength=0.16, macro_var=0.06, coat=0.25, coat_rough=0.14, ao_dark=0.22,
    )
    mat_walnut = nm.make_pbr_mat(
        "Kit_Walnut", tex_id="fine_grained_wood", uv_scale=(0.75, 0.55),
        base_tint=(0.52, 0.31, 0.18), val_mult=0.76, sat_mult=1.08,
        rough_to=(0.28, 0.46), normal_strength=0.28, macro_var=0.06, ao_dark=0.22,
    )
    mat_brass = nm.make_metal_mat("Kit_BrushedBrass", "#CBA972", rough=0.22, metallic=0.96, bump_str=0.015)
    mat_bronze = nm.make_metal_mat("Kit_DarkBronze", "#1A1918", rough=0.30, metallic=0.88, bump_str=0.015)
    mat_sink = nm.make_metal_mat("Kit_MatteSink", "#1E2022", rough=0.42, metallic=0.65, bump_str=0.02)
    mat_glass = nm.make_arch_glass("Kit_WinGlass")

    # Crystal refractive hot water IOR 1.333
    mat_water = bpy.data.materials.new("Kit_HotWater_IOR133")
    mat_water.use_nodes = True
    bw = mat_water.node_tree.nodes["Principled BSDF"]
    bw.inputs["Base Color"].default_value = (0.96, 0.99, 1.0, 1.0)
    bw.inputs["Roughness"].default_value = 0.015
    bw.inputs["IOR"].default_value = 1.333
    bw.inputs["Transmission Weight"].default_value = 0.98
    bw.inputs["Coat Weight"].default_value = 0.35

    # --- 4-Wall Enclosed Luxury Kitchen Shell (X: -2.6..2.6, Y: -2.2..2.2, Z: 0..2.92) ---
    zc = 2.92
    nm.make_box("Kit_Floor", (5.4, 4.6, 0.12), (0.0, 0.0, -0.06), mat=mat_floor, bevel_w=0.0, coll=coll)
    nm.make_box("Kit_Ceiling", (5.24, 4.44, 0.12), (0.0, 0.0, zc + 0.06), mat=mat_ceiling, bevel_w=0.003, coll=coll)
    nm.make_box("Kit_Plenum", (5.6, 4.8, 0.12), (0.0, 0.0, zc + 0.18), mat=mat_bronze, bevel_w=0.0, coll=coll)
    nm.make_box("Kit_Wall_Back", (5.4, 0.22, 3.10), (0.0, 2.28, 1.55), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Kit_Wall_Right", (0.22, 4.6, 3.10), (2.68, 0.0, 1.55), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Kit_Wall_Front", (5.4, 0.22, 3.10), (0.0, -2.35, 1.55), mat=mat_plaster, bevel_w=0.004, coll=coll)

    # Left (-X) Cool Dusk Architectural Window + Portal
    nm.make_box("Kit_Win_Bot", (0.22, 4.6, 0.95), (-2.65, 0.0, 0.475), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Kit_Win_Top", (0.22, 4.6, 0.36), (-2.65, 0.0, 2.82), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Kit_Win_P1", (0.22, 0.90, 3.0), (-2.65, 1.85, 1.50), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Kit_Win_P2", (0.22, 0.90, 3.0), (-2.65, -1.85, 1.50), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Kit_Win_Glass", (0.014, 2.80, 1.72), (-2.64, 0.0, 1.80), mat=mat_glass, bevel_w=0.0, coll=coll)
    nm.make_box("Kit_Win_Mul", (0.055, 0.045, 1.72), (-2.64, 0.0, 1.80), mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.add_window_portal("Kit_Win_Portal", (-2.60, 0.0, 1.80), (2.70, 1.65), (0.0, math.radians(-90), 0.0), coll=coll)

    # --- Back Kitchen Cabinetry Run + Veined Pietra Grey Backsplash + Under-Cabinet Warm LEDs ---
    nm.make_box("Back_BaseCab", (3.85, 0.64, 0.86), (0.35, 1.85, 0.43), mat=mat_walnut, bevel_w=0.005, coll=coll)
    nm.make_box("Back_Counter", (3.88, 0.68, 0.042), (0.35, 1.84, 0.881), mat=mat_pietra, bevel_w=0.004, coll=coll)
    nm.make_box("Back_Splash", (3.88, 0.025, 0.72), (0.35, 2.155, 1.26), mat=mat_pietra, bevel_w=0.002, coll=coll)
    nm.make_box("Back_UpperCab", (3.85, 0.40, 0.88), (0.35, 1.97, 2.04), mat=mat_walnut, bevel_w=0.005, coll=coll)
    # Recessed brass drawer reveals on back cabinets
    for k in range(5):
        cx = -1.18 + k * 0.76
        nm.make_box(f"Back_Gap_{k}", (0.008, 0.02, 0.82), (cx, 1.525, 0.43), mat=mat_bronze, bevel_w=0.0, coll=coll)
        nm.make_box(f"Upper_Gap_{k}", (0.008, 0.02, 0.84), (cx, 1.765, 2.04), mat=mat_bronze, bevel_w=0.0, coll=coll)

    # Warm 2800K under-cabinet LED strip lighting backsplash marble!
    uc_ld = bpy.data.lights.new("UnderCab_LED", type="AREA")
    uc_ld.shape = "RECTANGLE"; uc_ld.size = 3.60; uc_ld.size_y = 0.035; uc_ld.energy = 68.0
    uc_ld.spread = math.radians(105)
    uc_ld.use_nodes = True
    bb = uc_ld.node_tree.nodes.new("ShaderNodeBlackbody"); bb.inputs["Temperature"].default_value = 2800.0
    uc_ld.node_tree.links.new(bb.outputs["Color"], uc_ld.node_tree.nodes["Emission"].inputs["Color"])
    uc_ob = bpy.data.objects.new("UnderCab_LED", uc_ld)
    uc_ob.location = (0.35, 1.98, 1.58); uc_ob.rotation_euler = (0.0, 0.0, 0.0)
    uc_ob.visible_camera = False
    coll.objects.link(uc_ob)

    # --- Hero Pietra Grey Waterfall Kitchen Island with Recessed Undermount Sink & Running Hot Tap! ---
    ix, iy = 0.15, 0.08
    iw, id_, ih = 2.45, 0.96, 0.90
    # Fluted warm walnut island body (stops cleanly at Z = 0.68 BELOW the Z = 0.72 undermount sink basin!)
    nm.make_box("Island_ToeKick", (iw - 0.12, id_ - 0.14, 0.08), (ix, iy, 0.04), mat=mat_bronze, bevel_w=0.002, coll=coll)
    nm.make_box("Island_Core", (iw - 0.08, id_ - 0.06, 0.60), (ix, iy, 0.38), mat=mat_walnut, bevel_w=0.004, coll=coll)
    # Front/back apron skins covering the upper 18 cm outside the sink cavity cleanly
    nm.make_box("Island_Apron_F", (iw - 0.08, 0.06, 0.20), (ix, iy - id_ / 2 + 0.06, 0.78), mat=mat_walnut, bevel_w=0.003, coll=coll)
    nm.make_box("Island_Apron_B", (iw - 0.08, 0.06, 0.20), (ix, iy + id_ / 2 - 0.06, 0.78), mat=mat_walnut, bevel_w=0.003, coll=coll)
    # Fluted vertical walnut slats along front (-Y) face of island
    for k in range(34):
        fx = (ix - iw / 2 + 0.08) + k * 0.069
        nm.make_box(f"Island_Flute_{k}", (0.042, 0.022, ih - 0.12), (fx, iy - id_ / 2 + 0.025, 0.08 + (ih - 0.12) / 2),
                    mat=mat_walnut, bevel_w=0.004, coll=coll)

    # Waterfall Pietra Grey marble slab with real cutout around undermount sink (sink at X=-0.42..0.18, Y=-0.16..0.28)
    sx0, sx1, sy0, sy1 = -0.44, 0.18, -0.16, 0.28
    top_z = ih
    # Left, right, back, front countertop sections around sink opening
    nm.make_box("Top_L", (sx0 - (ix - iw / 2), id_, 0.045), ((ix - iw / 2 + sx0) / 2, iy, top_z - 0.0225), mat=mat_pietra, bevel_w=0.003, coll=coll)
    nm.make_box("Top_R", ((ix + iw / 2) - sx1, id_, 0.045), ((sx1 + ix + iw / 2) / 2, iy, top_z - 0.0225), mat=mat_pietra, bevel_w=0.003, coll=coll)
    nm.make_box("Top_Back", (sx1 - sx0, (iy + id_ / 2) - sy1, 0.045), ((sx0 + sx1) / 2, (sy1 + iy + id_ / 2) / 2, top_z - 0.0225), mat=mat_pietra, bevel_w=0.003, coll=coll)
    nm.make_box("Top_Front", (sx1 - sx0, sy0 - (iy - id_ / 2), 0.045), ((sx0 + sx1) / 2, (iy - id_ / 2 + sy0) / 2, top_z - 0.0225), mat=mat_pietra, bevel_w=0.003, coll=coll)
    # Waterfall marble end panels
    nm.make_box("Island_WF_L", (0.045, id_, ih), (ix - iw / 2 + 0.0225, iy, ih / 2), mat=mat_pietra, bevel_w=0.004, coll=coll)
    nm.make_box("Island_WF_R", (0.045, id_, ih), (ix + iw / 2 - 0.0225, iy, ih / 2), mat=mat_pietra, bevel_w=0.004, coll=coll)

    # Undermount matte charcoal sink basin (cleanly open with brass drain strainer!)
    scx, scy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    sw, sd = sx1 - sx0, sy1 - sy0
    nm.make_box("Sink_Bot", (sw + 0.02, sd + 0.02, 0.02), (scx, scy, top_z - 0.18), mat=mat_sink, bevel_w=0.003, coll=coll)
    nm.make_box("Sink_Wall_N", (sw, 0.015, 0.18), (scx, sy1, top_z - 0.09), mat=mat_sink, bevel_w=0.002, coll=coll)
    nm.make_box("Sink_Wall_S", (sw, 0.015, 0.18), (scx, sy0, top_z - 0.09), mat=mat_sink, bevel_w=0.002, coll=coll)
    nm.make_box("Sink_Wall_W", (0.015, sd, 0.18), (sx0, scy, top_z - 0.09), mat=mat_sink, bevel_w=0.002, coll=coll)
    nm.make_box("Sink_Wall_E", (0.015, sd, 0.18), (sx1, scy, top_z - 0.09), mat=mat_sink, bevel_w=0.002, coll=coll)
    nm.make_box("Sink_DrainRing", (0.072, 0.072, 0.006), (scx, scy + 0.05, top_z - 0.168), mat=mat_brass, bevel_w=0.002, coll=coll)

    # Brushed-Brass Gooseneck Faucet + Real Refractive Hot Water Stream + Warm Backlit Steam!
    build_gooseneck_faucet_and_hot_water(coll, (scx, sy1 + 0.065, top_z), mat_brass, mat_water)

    # Sculpted Architectural Linear Brass Pendant Floating Over Island
    nm.make_box("Pendant_Bar", (1.65, 0.036, 0.042), (ix, iy, 1.98), mat=mat_brass, bevel_w=0.004, coll=coll)
    for px in (ix - 0.58, ix + 0.58):
        nm.make_box(f"Pendant_Rod_{px}", (0.008, 0.008, zc - 1.98), (px, iy, (zc + 1.98) / 2), mat=mat_brass, bevel_w=0.0, coll=coll)
    p_glow = bpy.data.materials.new("Kit_Pendant_Glow")
    p_glow.use_nodes = True
    pb = p_glow.node_tree.nodes["Principled BSDF"]
    pb.inputs["Emission Color"].default_value = (1.0, 0.80, 0.52, 1.0); pb.inputs["Emission Strength"].default_value = 14.0
    nm.make_box("Pendant_Diffuser", (1.58, 0.022, 0.008), (ix, iy, 1.956), mat=p_glow, bevel_w=0.0, coll=coll)

    # Dedicated warm directional pendant light (backlights the pouring water stream & rising steam!)
    p_ld = bpy.data.lights.new("Island_Pendant_Light", type="AREA")
    p_ld.shape = "RECTANGLE"; p_ld.size = 1.55; p_ld.size_y = 0.08; p_ld.energy = 115.0
    p_ld.spread = math.radians(78)
    p_ld.use_nodes = True
    pbb = p_ld.node_tree.nodes.new("ShaderNodeBlackbody"); pbb.inputs["Temperature"].default_value = 2850.0
    p_ld.node_tree.links.new(pbb.outputs["Color"], p_ld.node_tree.nodes["Emission"].inputs["Color"])
    p_ob = bpy.data.objects.new("Island_Pendant_Light", p_ld)
    p_ob.location = (ix, iy, 1.92); p_ob.rotation_euler = (0.0, 0.0, 0.0)
    p_ob.visible_camera = False
    coll.objects.link(p_ob)

    # Focused warm backlight spot grazing the rising steam wisps above the sink!
    nm.add_recessed_downlight("Kit_DL_SteamBack", (scx + 0.12, sy1 + 0.25, zc), "downlight_36deg.ies", power=280.0, temp_k=2900, coll=coll)
    nm.add_recessed_downlight("Kit_DL_Island_R", (0.95, 0.08, zc), "downlight_55deg.ies", power=95.0, temp_k=2850, coll=coll)
    nm.add_recessed_downlight("Kit_DL_Back", (0.35, 1.35, zc), "downlight_55deg.ies", power=85.0, temp_k=2850, coll=coll)

    # Tasteful Styling Props on Island & Countertop
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "ceramic_vase_02", "ceramic_vase_02.blend"),
                          coll, "Kit_CeramicVessel", loc=(0.82, 0.16, top_z), rot_z_deg=25.0, scale=0.88, ground_z=top_z)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "brass_vase_03", "brass_vase_03.blend"),
                          coll, "Kit_BrassVessel", loc=(1.12, 1.78, 0.902), rot_z_deg=-20.0, scale=0.95, ground_z=0.902)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "potted_plant_04", "potted_plant_04.blend"),
                          coll, "Kit_HerbPot", loc=(-0.92, 0.12, top_z), rot_z_deg=45.0, scale=0.68, ground_z=top_z)

    # Lush tropical garden foliage visible through the cool dusk kitchen window (positioned so leafy canopy shows!)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "tree_small_02", "tree_small_02.blend"),
                          coll, "Kit_OutTree", loc=(-5.8, 1.9, 0.0), rot_z_deg=65.0, scale=1.75, ground_z=-0.55)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "shrub_02", "shrub_02.blend"),
                          coll, "Kit_OutShrub", loc=(-4.2, 0.5, 0.65), rot_z_deg=30.0, scale=1.55, ground_z=0.65)

    hdri = os.path.join(REPO, "assets/library/polyhaven/hdri/evening_road_01_puresky_2k.hdr")
    nm.setup_hdri_world(sc, hdri, strength=0.88, rot_z_deg=118.0, tint=(0.72, 0.86, 1.15))

    # --- 32 mm Hero Kitchen Camera (framing brass gooseneck faucet, crystal hot stream, backlit steam, marble island & dusk window!) ---
    cam_d = bpy.data.cameras.new("Cam_Kitchen")
    cam = bpy.data.objects.new("Cam_Kitchen", cam_d)
    coll.objects.link(cam)
    sc.camera = cam
    cam.location = (1.32, -1.32, 1.38)
    nm.aim_camera(cam, target=(-0.18, 0.25, 1.04), lens_mm=30.0, fstop=3.5, focus_dist=2.18, shift_y=0.02)

    out_path = os.path.join(nm.RENDER_OUT, f"kitchen_{mode}.png")
    sc.render.filepath = out_path
    if dry_run:
        print(f"DRY-RUN OK: kitchen_{mode} -> {out_path}")
        return
    bpy.ops.render.render(write_still=True)
    nm.audit_frame(out_path, f"kitchen_{mode}")
    print(f"RENDERED: {out_path}")


if __name__ == "__main__":
    m, dr = nm.parse_cli_args("final")
    build_scene(m, dry_run=dr)
