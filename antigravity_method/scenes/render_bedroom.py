"""Shot 6 (`[property]`, 1:58): Calm Luxury Mumbai Master Bedroom + Whisper-Subtle Cool Linear Airflow.
Script beat: "A chilled bedroom..."
Fixes every flaw of Keynote v2 `raw_bedroom.jpg`:
- Fully enclosed 4-wall architectural room (zero open voids, clean matte plaster ceiling + 25mm shadow gap).
- Wall-mounted fluted Burma-teak headboard panel spanning cleanly across the back wall + floating walnut
  nightstands with real warm glowing 2700K brushed-brass bedside pendants (no hovering/clipped furniture!).
- Sculpted low Italian linen/bouclé platform bed with Subsurf L2 mattress, layered pillows & draped throw.
- Floor-to-ceiling sheer balcony drapery catching cool blue-hour Mumbai dusk sky + tropical trees outside.
- Sleek recessed ceiling linear-slot diffuser emitting whisper-subtle Coandă cool-air mist (no arrows!).

Run:
  blender -b --python render_bedroom.py -- --mode check
  blender -b --python render_bedroom.py -- --mode 1080p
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
from mathutils import Vector
import new_method as nm


def make_subsurf_cushion(name, size, loc, rot, mat, coll, subsurf=2, pinch=0.04):
    sx, sy, sz = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=3, use_grid_fill=True)
    for v in bm.verts:
        nx, ny, nz = v.co.x * 2.0, v.co.y * 2.0, v.co.z * 2.0
        # Gentle organic pillow/duvet crown
        r2 = min(1.0, (nx * nx + ny * ny) * 0.5)
        puff = 1.0 + 0.24 * (1.0 - r2) - pinch * abs(nx * ny)
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz * puff
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x * 0.8, lp.vert.co.y * 0.8)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc; ob.rotation_euler = rot
    me.materials.append(mat)
    coll.objects.link(ob)
    s = ob.modifiers.new("sub", "SUBSURF")
    s.levels = subsurf; s.render_levels = subsurf
    return ob


def build_pendant_lamp(coll, name, ceil_loc, drop_len, mat_brass, temp_k=2650.0, power=28.0):
    """Sculpted architectural blown-opal glass bedside pendant hanging cleanly from ceiling."""
    cx, cy, cz = ceil_loc
    # Canopy + slim cord
    nm.make_box(f"{name}_Canopy", (0.07, 0.07, 0.018), (cx, cy, cz - 0.009), mat=mat_brass, bevel_w=0.004, coll=coll)
    bm_c = bmesh.new()
    bmesh.ops.create_cone(bm_c, cap_ends=True, segments=16, radius1=0.003, radius2=0.003, depth=drop_len)
    me_c = bpy.data.meshes.new(f"{name}_Cord"); bm_c.to_mesh(me_c); bm_c.free()
    me_c.materials.append(mat_brass)
    o_c = bpy.data.objects.new(f"{name}_Cord", me_c)
    o_c.location = (cx, cy, cz - drop_len / 2)
    coll.objects.link(o_c)

    # Frosted warm glowing opal sphere
    globe_z = cz - drop_len - 0.085
    bm_g = bmesh.new()
    bmesh.ops.create_uvsphere(bm_g, u_segments=32, v_segments=20, radius=0.085)
    me_g = bpy.data.meshes.new(f"{name}_Globe"); bm_g.to_mesh(me_g); bm_g.free()
    for p in me_g.polygons: p.use_smooth = True
    gmat = bpy.data.materials.get("Bed_Opal_Glow")
    if gmat is None:
        gmat = bpy.data.materials.new("Bed_Opal_Glow")
        gmat.use_nodes = True
        b = gmat.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (1.0, 0.90, 0.74, 1.0)
        b.inputs["Roughness"].default_value = 0.25
        b.inputs["Emission Color"].default_value = (1.0, 0.78, 0.48, 1.0)
        b.inputs["Emission Strength"].default_value = 4.2
    me_g.materials.append(gmat)
    o_g = bpy.data.objects.new(f"{name}_Globe", me_g)
    o_g.location = (cx, cy, globe_z)
    coll.objects.link(o_g)

    # Brass collar atop sphere
    nm.make_box(f"{name}_Cap", (0.042, 0.042, 0.036), (cx, cy, globe_z + 0.09), mat=mat_brass, bevel_w=0.006, coll=coll)

    # Warm practical point light inside/below opal globe
    ld = bpy.data.lights.new(f"{name}_Light", type="POINT")
    ld.energy = power
    ld.shadow_soft_size = 0.10
    ld.use_nodes = True
    bb = ld.node_tree.nodes.new("ShaderNodeBlackbody"); bb.inputs["Temperature"].default_value = temp_k
    ld.node_tree.links.new(bb.outputs["Color"], ld.node_tree.nodes["Emission"].inputs["Color"])
    lo = bpy.data.objects.new(f"{name}_Light", ld)
    lo.location = (cx, cy, globe_z - 0.01)
    coll.objects.link(lo)


def build_sheer_curtain(coll, name, x_pos, y0, y1, z0, z1, mat_sheer):
    """Organic softly pleated floor-to-ceiling sheer balcony curtain."""
    bm = bmesh.new()
    ny, nz = 64, 14
    rows = []
    for j in range(nz + 1):
        v = j / nz
        z = z0 + v * (z1 - z0)
        row = []
        for i in range(ny + 1):
            u = i / ny
            y = y0 + u * (y1 - y0)
            pleat = 0.055 * math.sin(u * math.pi * 18.0) + 0.015 * math.sin(u * math.pi * 6.0 + v * 1.5)
            row.append(bm.verts.new((x_pos + pleat, y, z)))
        rows.append(row)
    for j in range(nz):
        for i in range(ny):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat_sheer)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def build_linear_cool_airflow(coll, slot_center, length_x=1.8):
    """Whisper-subtle Coandă cool-air laminar veil gliding gracefully from recessed ceiling linear slot."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((length_x + 0.5, 2.35, 0.72)), verts=bm.verts)
    me = bpy.data.meshes.new("Bed_CoolAir_Vol")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Bed_CoolAir_Vol", me)
    ob.location = (slot_center[0], slot_center[1] - 1.05, slot_center[2] - 0.38)
    coll.objects.link(ob)

    m = bpy.data.materials.new("Bed_CoolAir_Mat")
    m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    vol = N.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.76, 0.90, 1.0, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.62
    vol.inputs["Emission Color"].default_value = (0.36, 0.72, 1.0, 1.0)
    vol.inputs["Emission Strength"].default_value = 0.008

    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # Strongest near back-top linear slot (Y~0.92, Z~0.88), sweeping forward & gently drooping
    y_ramp = N.new("ShaderNodeValToRGB"); y_ramp.color_ramp.interpolation = "EASE"
    ye = y_ramp.color_ramp.elements
    ye[0].position = 0.0; ye[0].color = (0.0, 0.0, 0.0, 1.0)
    ye[1].position = 1.0; ye[1].color = (0.0, 0.0, 0.0, 1.0)
    ye.new(0.28).color = (0.28, 0.28, 0.28, 1.0)
    ye.new(0.84).color = (1.0, 1.0, 1.0, 1.0)
    L.new(sep.outputs["Y"], y_ramp.inputs["Fac"])

    z_ramp = N.new("ShaderNodeValToRGB"); z_ramp.color_ramp.interpolation = "EASE"
    ze = z_ramp.color_ramp.elements
    ze[0].position = 0.0; ze[0].color = (0.0, 0.0, 0.0, 1.0)
    ze[1].position = 1.0; ze[1].color = (0.0, 0.0, 0.0, 1.0)
    ze.new(0.55).color = (0.35, 0.35, 0.35, 1.0)
    ze.new(0.86).color = (1.0, 1.0, 1.0, 1.0)
    L.new(sep.outputs["Z"], z_ramp.inputs["Fac"])

    x_ramp = N.new("ShaderNodeValToRGB"); x_ramp.color_ramp.interpolation = "EASE"
    xe = x_ramp.color_ramp.elements
    xe[0].position = 0.0; xe[0].color = (0.0, 0.0, 0.0, 1.0)
    xe[1].position = 1.0; xe[1].color = (0.0, 0.0, 0.0, 1.0)
    xe.new(0.16).color = (1.0, 1.0, 1.0, 1.0); xe.new(0.84).color = (1.0, 1.0, 1.0, 1.0)
    L.new(sep.outputs["X"], x_ramp.inputs["Fac"])

    # Laminar stretched flow wisps along Y
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.6, 0.55, 3.8)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Distortion"].default_value = 0.75
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])

    nr = N.new("ShaderNodeValToRGB")
    ne = nr.color_ramp.elements
    ne[0].position = 0.42; ne[0].color = (0.0, 0.0, 0.0, 1.0)
    ne[1].position = 0.76; ne[1].color = (1.0, 1.0, 1.0, 1.0)
    L.new(nz.outputs["Fac"], nr.inputs["Fac"])

    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    L.new(y_ramp.outputs["Color"], m1.inputs[0]); L.new(z_ramp.outputs["Color"], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    L.new(m1.outputs["Value"], m2.inputs[0]); L.new(x_ramp.outputs["Color"], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"
    L.new(m2.outputs["Value"], m3.inputs[0]); L.new(nr.outputs["Color"], m3.inputs[1])
    m4 = N.new("ShaderNodeMath"); m4.operation = "MULTIPLY"; m4.inputs[1].default_value = 0.24
    L.new(m3.outputs["Value"], m4.inputs[0])

    L.new(m4.outputs["Value"], vol.inputs["Density"])
    L.new(vol.outputs["Volume"], out.inputs["Volume"])
    me.materials.append(m)
    return ob


def build_scene(mode="final", dry_run=False):
    sc = nm.reset_scene()
    res, spp, adapt = nm.mode_settings(mode, spp_check=10, spp_draft=24, spp_final=48, spp_1080p=80)
    nm.setup_cycles(sc, res=res, samples=spp, adaptive=adapt,
                    volume_bounces=0, diffuse_bounces=5, glossy_bounces=4, trans_bounces=8,
                    use_guiding=True, exposure=0.52, look="AgX - Medium High Contrast")
    nm.setup_compositor(sc, bloom_thresh=1.30, bloom_mix=-0.86, bloom_size=7, dispersion=0.0010, vignette=0.14)
    coll = sc.collection

    # --- Calibrated 2K PBR Materials ---
    mat_plaster = nm.make_pbr_mat(
        "Bed_LimePlaster", tex_id="beige_wall_001", uv_scale=(0.45, 0.45),
        base_tint=(0.91, 0.87, 0.82), val_mult=0.92, sat_mult=0.52,
        rough_to=(0.64, 0.88), normal_strength=0.28, macro_var=0.06, ao_dark=0.18,
    )
    mat_ceiling = nm.make_pbr_mat(
        "Bed_Ceiling", tex_id="plaster_grey_04", uv_scale=(0.45, 0.45),
        base_tint=(0.94, 0.92, 0.89), val_mult=0.96, sat_mult=0.18,
        rough_to=(0.76, 0.92), normal_strength=0.12, macro_var=0.03, ao_dark=0.14,
    )
    mat_wood_floor = nm.make_pbr_mat(
        "Bed_WalnutFloor", tex_id="oak_veneer_01", uv_scale=(0.55, 0.55),
        base_tint=(0.62, 0.40, 0.25), val_mult=0.78, sat_mult=0.95,
        rough_to=(0.24, 0.44), normal_strength=0.28, macro_var=0.07, ao_dark=0.20,
    )
    mat_fluted_teak = nm.make_pbr_mat(
        "Bed_FlutedTeak", tex_id="fine_grained_wood", uv_scale=(0.75, 0.65),
        base_tint=(0.58, 0.34, 0.19), val_mult=0.76, sat_mult=1.10,
        rough_to=(0.30, 0.48), normal_strength=0.30, macro_var=0.06, ao_dark=0.22,
    )
    mat_linen_sheet = nm.make_pbr_mat(
        "Bed_CrispLinen", tex_id="rough_linen", uv_scale=(2.2, 2.2),
        base_tint=(0.94, 0.91, 0.87), val_mult=0.96, sat_mult=0.35,
        rough_to=(0.72, 0.92), normal_strength=0.24, sheen=0.45, sheen_rough=0.55, ao_dark=0.18,
    )
    mat_boucle_bed = nm.make_pbr_mat(
        "Bed_BoucleFrame", tex_id="wool_boucle", uv_scale=(2.6, 2.6),
        base_tint=(0.82, 0.77, 0.71), val_mult=0.88, sat_mult=0.45,
        rough_to=(0.78, 0.96), normal_strength=0.32, sheen=0.55, sheen_rough=0.6, ao_dark=0.22,
    )
    mat_throw_clay = nm.make_pbr_mat(
        "Bed_ThrowClay", tex_id="wool_boucle", uv_scale=(2.8, 2.8),
        base_tint=(0.48, 0.32, 0.25), val_mult=0.75, sat_mult=0.82,
        rough_to=(0.78, 0.96), normal_strength=0.30, sheen=0.50, ao_dark=0.22,
    )
    mat_rug = nm.make_pbr_mat(
        "Bed_WoolRug", tex_id="wool_boucle", uv_scale=(1.4, 1.4),
        base_tint=(0.76, 0.72, 0.67), val_mult=0.82, sat_mult=0.38,
        rough_to=(0.82, 0.98), normal_strength=0.35, sheen=0.35, ao_dark=0.24,
    )
    mat_brass = nm.make_metal_mat("Bed_BrushedBrass", "#C8A66E", rough=0.26, metallic=0.95, bump_str=0.02)
    mat_bronze = nm.make_metal_mat("Bed_Bronze", "#1D1B1A", rough=0.30, metallic=0.88, bump_str=0.015)
    mat_glass = nm.make_arch_glass("Bed_BalconyGlass")

    # Sheer translucent linen curtain shader
    mat_sheer = bpy.data.materials.new("Bed_SheerLinen")
    mat_sheer.use_nodes = True
    nt = mat_sheer.node_tree; N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.94, 0.92, 0.89, 1.0)
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Sheen Weight"].default_value = 0.40
    tr = N.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = (0.92, 0.94, 0.98, 1.0)
    tp = N.new("ShaderNodeBsdfTransparent")
    tp.inputs["Color"].default_value = (0.95, 0.96, 0.99, 1.0)
    m1 = N.new("ShaderNodeMixShader"); m1.inputs["Fac"].default_value = 0.42
    L.new(b.outputs["BSDF"], m1.inputs[1]); L.new(tr.outputs["BSDF"], m1.inputs[2])
    m2 = N.new("ShaderNodeMixShader"); m2.inputs["Fac"].default_value = 0.34
    L.new(m1.outputs["Shader"], m2.inputs[1]); L.new(tp.outputs["BSDF"], m2.inputs[2])
    L.new(m2.outputs["Shader"], N["Material Output"].inputs["Surface"])

    # --- 4-Wall Enclosed Master Bedroom Shell (X: -2.6..2.6, Y: -2.4..2.4, Z: 0..2.95) ---
    zc = 2.95
    nm.make_box("Bed_Floor", (5.4, 5.0, 0.12), (0.0, 0.0, -0.06), mat=mat_wood_floor, bevel_w=0.0, coll=coll)
    nm.make_box("Bed_Ceiling", (5.24, 4.84, 0.12), (0.0, 0.0, zc + 0.06), mat=mat_ceiling, bevel_w=0.003, coll=coll)
    nm.make_box("Bed_Plenum", (5.6, 5.2, 0.12), (0.0, 0.0, zc + 0.18), mat=mat_bronze, bevel_w=0.0, coll=coll)
    nm.make_box("Wall_Back_Headboard", (5.4, 0.20, 3.15), (0.0, 2.48, 1.575), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Wall_Right", (0.20, 5.0, 3.15), (2.68, 0.0, 1.575), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Wall_BehindCam", (5.4, 0.20, 3.15), (0.0, -2.55, 1.575), mat=mat_plaster, bevel_w=0.004, coll=coll)

    # Left (-X) Floor-to-Ceiling Balcony Slider Opening + Portal + Sheer Curtains
    nm.make_box("Wall_Left_TopHeader", (0.22, 5.0, 0.30), (-2.65, 0.0, 2.85), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Wall_Left_BackPier", (0.22, 0.85, 3.0), (-2.65, 2.05, 1.50), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Wall_Left_FrontPier", (0.22, 0.85, 3.0), (-2.65, -2.05, 1.50), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Balcony_Glass", (0.014, 3.28, 2.70), (-2.64, 0.0, 1.35), mat=mat_glass, bevel_w=0.0, coll=coll)
    nm.make_box("Balcony_Mullion_C", (0.06, 0.045, 2.72), (-2.64, 0.0, 1.36), mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.make_box("Balcony_FloorExt", (2.4, 6.2, 0.14), (-3.85, 0.0, -0.07), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Balcony_Parapet", (0.14, 6.2, 0.48), (-4.95, 0.0, 0.24), mat=mat_plaster, bevel_w=0.006, coll=coll)
    nm.make_box("Balcony_Rail", (0.04, 6.2, 0.035), (-4.95, 0.0, 1.05), mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.add_window_portal("Bed_Win_Portal", (-2.60, 0.0, 1.36), (3.15, 2.60), (0.0, math.radians(-90), 0.0), coll=coll)
    # Soft sheer curtain gathered on back side of slider + edge on front side
    build_sheer_curtain(coll, "Sheer_Back", -2.44, 0.65, 1.90, 0.02, 2.90, mat_sheer)
    build_sheer_curtain(coll, "Sheer_Front", -2.44, -1.85, -1.15, 0.02, 2.90, mat_sheer)

    # --- Wall-Mounted Architectural Fluted Burma-Teak Headboard Feature Wall (flush to Y = 2.38!) ---
    nm.make_box("Headboard_Backing", (3.65, 0.035, 2.55), (0.0, 2.362, 1.275), mat=mat_bronze, bevel_w=0.002, coll=coll)
    for i in range(46):
        sx = -1.78 + i * 0.079
        nm.make_box(f"HB_Slat_{i}", (0.048, 0.032, 2.52), (sx, 2.334, 1.26), mat=mat_fluted_teak, bevel_w=0.004, coll=coll)
    # Soft warm indirect LED halo behind top edge of headboard feature panel
    hb_ld = bpy.data.lights.new("HB_Cove_LED", type="AREA")
    hb_ld.shape = "RECTANGLE"; hb_ld.size = 3.55; hb_ld.size_y = 0.04; hb_ld.energy = 32.0
    hb_ld.use_nodes = True
    bb = hb_ld.node_tree.nodes.new("ShaderNodeBlackbody"); bb.inputs["Temperature"].default_value = 2650.0
    hb_ld.node_tree.links.new(bb.outputs["Color"], hb_ld.node_tree.nodes["Emission"].inputs["Color"])
    hb_ob = bpy.data.objects.new("HB_Cove_LED", hb_ld)
    hb_ob.location = (0.0, 2.34, 2.57); hb_ob.rotation_euler = (math.radians(170), 0, 0)
    hb_ob.visible_camera = False
    coll.objects.link(hb_ob)

    # --- Sculpted Luxury Platform Bed (grounded cleanly on plush wool rug!) ---
    nm.make_box("Bed_Wool_Rug", (3.45, 2.85, 0.018), (0.0, 0.55, 0.009), mat=mat_rug, bevel_w=0.006, coll=coll)
    # Upholstered bouclé platform frame + soft headboard bolster
    nm.make_box("Bed_Frame", (2.12, 2.24, 0.28), (0.0, 1.20, 0.16), mat=mat_boucle_bed, bevel_w=0.025, coll=coll)
    make_subsurf_cushion("Bed_Head_Cushion_L", (0.94, 0.14, 0.52), (-0.49, 2.24, 0.68), (math.radians(-6), 0, 0), mat_boucle_bed, coll)
    make_subsurf_cushion("Bed_Head_Cushion_R", (0.94, 0.14, 0.52), (0.49, 2.24, 0.68), (math.radians(-6), 0, 0), mat_boucle_bed, coll)
    # Crisp mattress + plump duvet + tailored terracotta-clay folded runner (sits flush on duvet, zero overhang!)
    make_subsurf_cushion("Bed_Mattress", (1.92, 2.04, 0.24), (0.0, 1.22, 0.42), (0, 0, 0), mat_linen_sheet, coll)
    make_subsurf_cushion("Bed_Duvet", (1.96, 1.72, 0.16), (0.0, 1.04, 0.53), (0, 0, 0), mat_linen_sheet, coll, pinch=0.015)
    make_subsurf_cushion("Bed_Throw", (1.92, 0.58, 0.06), (0.0, 0.56, 0.605), (0, 0, 0), mat_throw_clay, coll, pinch=0.015)
    # Layered sleeping + lumbar pillows
    make_subsurf_cushion("Pillow_Back_L", (0.72, 0.20, 0.40), (-0.48, 2.02, 0.70), (math.radians(-18), 0, math.radians(4)), mat_linen_sheet, coll)
    make_subsurf_cushion("Pillow_Back_R", (0.72, 0.20, 0.40), (0.48, 2.02, 0.70), (math.radians(-18), 0, math.radians(-4)), mat_linen_sheet, coll)
    make_subsurf_cushion("Pillow_Accent_L", (0.50, 0.16, 0.30), (-0.42, 1.84, 0.66), (math.radians(-24), 0, math.radians(8)), mat_throw_clay, coll)
    make_subsurf_cushion("Pillow_Accent_R", (0.50, 0.16, 0.30), (0.42, 1.84, 0.66), (math.radians(-24), 0, math.radians(-8)), mat_throw_clay, coll)

    # --- Floating Walnut Nightstands + Glowing Brushed-Brass Opal Pendants ---
    for side, sx in (("L", -1.42), ("R", 1.42)):
        nm.make_box(f"Nightstand_{side}", (0.56, 0.42, 0.18), (sx, 2.12, 0.42), mat=mat_fluted_teak, bevel_w=0.008, coll=coll)
        nm.make_box(f"Nightstand_Pull_{side}", (0.14, 0.015, 0.012), (sx, 1.905, 0.42), mat=mat_brass, bevel_w=0.002, coll=coll)
        build_pendant_lamp(coll, f"Bed_Pendant_{side}", (sx, 2.04, zc), drop_len=1.78, mat_brass=mat_brass, power=28.0)

    # Sculptural accent armchair & ceramic vase on right wall
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "modern_arm_chair_01", "modern_arm_chair_01.blend"),
                          coll, "Bed_LoungeChair", loc=(1.78, -0.35, 0.0), rot_z_deg=-138.0, scale=1.0, ground_z=0.0)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "ceramic_vase_02", "ceramic_vase_02.blend"),
                          coll, "Bed_Vase", loc=(1.44, 2.06, 0.51), rot_z_deg=20.0, scale=0.85, ground_z=0.51)

    # --- Sleek Recessed Ceiling Linear-Slot Diffuser + Whisper-Subtle Coandă Cool Airflow ---
    slot_y = 2.08
    nm.make_box("Diffuser_Frame", (1.92, 0.10, 0.016), (0.0, slot_y, zc - 0.004), mat=mat_bronze, bevel_w=0.002, coll=coll)
    nm.make_box("Diffuser_Slot", (1.84, 0.055, 0.022), (0.0, slot_y, zc + 0.004), mat=mat_bronze, bevel_w=0.0, coll=coll)
    build_linear_cool_airflow(coll, (0.0, slot_y, zc - 0.01), length_x=1.84)

    # --- Physical Recessed IES Ceiling Downlights + Tropical Dusk Outside ---
    nm.add_recessed_downlight("Bed_DL_Center", (0.0, 0.65, zc), "downlight_55deg.ies", power=72.0, temp_k=2850, coll=coll)
    nm.add_recessed_downlight("Bed_DL_Chair", (1.65, -0.25, zc), "downlight_36deg.ies", power=85.0, temp_k=2800, coll=coll)

    nm.append_blend_asset(os.path.join(nm.PH_MOD, "tree_small_02", "tree_small_02.blend"),
                          coll, "Balcony_Tree", loc=(-5.2, 0.2, 0.0), rot_z_deg=40.0, scale=1.85, ground_z=-0.10)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "shrub_01", "shrub_01.blend"),
                          coll, "Balcony_Shrub", loc=(-4.35, -0.35, 0.0), rot_z_deg=25.0, scale=1.35, ground_z=0.0)

    hdri = os.path.join(REPO, "assets/library/polyhaven/hdri/evening_road_01_puresky_2k.hdr")
    nm.setup_hdri_world(sc, hdri, strength=0.82, rot_z_deg=118.0, tint=(0.70, 0.86, 1.18))

    # --- Architectural Camera (24 mm level interior perspective showing bed, headboard, pendants, balcony & cool slot!) ---
    cam_d = bpy.data.cameras.new("Cam_Bedroom")
    cam = bpy.data.objects.new("Cam_Bedroom", cam_d)
    coll.objects.link(cam)
    sc.camera = cam
    cam.location = (1.58, -1.92, 1.24)
    nm.aim_camera(cam, target=(-0.25, 1.25, 1.22), lens_mm=24.0, fstop=4.0, focus_dist=3.55, shift_y=0.04)

    out_path = os.path.join(nm.RENDER_OUT, f"bedroom_{mode}.png")
    sc.render.filepath = out_path
    if dry_run:
        print(f"DRY-RUN OK: bedroom_{mode} -> {out_path}")
        return
    bpy.ops.render.render(write_still=True)
    nm.audit_frame(out_path, f"bedroom_{mode}")
    print(f"RENDERED: {out_path}")


if __name__ == "__main__":
    m, dr = nm.parse_cli_args("final")
    build_scene(m, dry_run=dr)
