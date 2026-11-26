"""Shot 5 (`[property]`, 1:56-2:14): Contemporary 2-Storey Luxury Mumbai Bungalow + Heated Infinity Pool at Blue Hour.
Script beat: "A chilled bedroom, a living room with warm floors, a hot shower upstairs, a cool kitchen with
hot water at the tap, a warm pool outside — all at the same time."
- Architectural 2-storey cantilevered modern tropical bungalow (lime stucco, Burma-teak soffits, bronze
  floor-to-ceiling glazing with warm 2700K interior rooms glowing softly inside).
- Illuminated turquoise heated courtyard pool with real IOR 1.333 displaced ripple water surface, underwater
  pool lights, and soft backlit warm evening steam rising into the cool Mumbai dusk air!
- Real Poly Haven tropical trees, shrubs, and potted greenery (ZERO puff-ball trees!).
- Exact 1:1 `STD_avitor__5tr_closed` neatly sited in the architectural side utility alcove on the right.

Run:
  blender -b --python render_bungalow_pool.py -- --mode check
  blender -b --python render_bungalow_pool.py -- --mode 1080p
"""
import importlib.util
import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AM_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
REPO = os.path.abspath(os.path.join(AM_DIR, ".."))
sys.path.insert(0, os.path.join(AM_DIR, "lib"))
sys.path.insert(0, os.path.join(REPO, "assets", "standard", "_lib"))

import bpy
import bmesh
from mathutils import Vector
import new_method as nm
import std


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_pool_water_mat():
    """Physical refractive IOR 1.333 animated-feel gentle rippled pool water with crisp specular reflections."""
    m = bpy.data.materials.new("Pool_Water_IOR133")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.76, 0.94, 0.96, 1.0)
    b.inputs["Roughness"].default_value = 0.025
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Transmission Weight"].default_value = 0.96
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.015

    tc = N.new("ShaderNodeTexCoord")
    nz1 = N.new("ShaderNodeTexNoise")
    nz1.inputs["Scale"].default_value = 2.6
    nz1.inputs["Detail"].default_value = 5.0
    nz1.inputs["Roughness"].default_value = 0.45
    L.new(tc.outputs["Object"], nz1.inputs["Vector"])

    nz2 = N.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 8.5
    nz2.inputs["Detail"].default_value = 3.0
    L.new(tc.outputs["Object"], nz2.inputs["Vector"])

    add = N.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 0.35
    L.new(nz2.outputs["Fac"], add.inputs[0])
    L.new(nz1.outputs["Fac"], add.inputs[2])

    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.085
    bp.inputs["Distance"].default_value = 0.012
    L.new(add.outputs["Value"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def build_pool_steam(coll, center_xyz, size_xyz):
    """Restrained low-lying heated-pool evening mist hovering over the warm water in cool dusk air."""
    sx, sy, sz = size_xyz
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((sx, sy, sz)), verts=bm.verts)
    me = bpy.data.meshes.new("Pool_Steam_Vol")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Pool_Steam_Vol", me)
    ob.location = center_xyz
    coll.objects.link(ob)

    m = bpy.data.materials.new("Pool_Steam_Mat")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    vol = N.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.48
    vol.inputs["Emission Strength"].default_value = 0.0

    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # Soft vertical fade (strongest near water Z=0.05..0.35, vanishes smoothly by Z=1.0)
    z_ramp = N.new("ShaderNodeValToRGB")
    z_ramp.color_ramp.interpolation = "EASE"
    ze = z_ramp.color_ramp.elements
    ze[0].position = 0.0; ze[0].color = (0.0, 0.0, 0.0, 1.0)
    ze[1].position = 1.0; ze[1].color = (0.0, 0.0, 0.0, 1.0)
    ze.new(0.14).color = (0.95, 0.95, 0.95, 1.0)
    ze.new(0.55).color = (0.28, 0.28, 0.28, 1.0)
    L.new(sep.outputs["Z"], z_ramp.inputs["Fac"])

    # Soft horizontal edge fade so zero box boundary ever shows
    x_fade = N.new("ShaderNodeValToRGB"); x_fade.color_ramp.interpolation = "EASE"
    xe = x_fade.color_ramp.elements
    xe[0].position = 0.0; xe[0].color = (0.0, 0.0, 0.0, 1.0)
    xe[1].position = 1.0; xe[1].color = (0.0, 0.0, 0.0, 1.0)
    xe.new(0.18).color = (1.0, 1.0, 1.0, 1.0); xe.new(0.82).color = (1.0, 1.0, 1.0, 1.0)
    L.new(sep.outputs["X"], x_fade.inputs["Fac"])

    y_fade = N.new("ShaderNodeValToRGB"); y_fade.color_ramp.interpolation = "EASE"
    ye = y_fade.color_ramp.elements
    ye[0].position = 0.0; ye[0].color = (0.0, 0.0, 0.0, 1.0)
    ye[1].position = 1.0; ye[1].color = (0.0, 0.0, 0.0, 1.0)
    ye.new(0.18).color = (1.0, 1.0, 1.0, 1.0); ye.new(0.82).color = (1.0, 1.0, 1.0, 1.0)
    L.new(sep.outputs["Y"], y_fade.inputs["Fac"])

    # Billowing wisps
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.4, 2.8)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.55
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.60
    nz.inputs["Distortion"].default_value = 0.9
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])

    n_ramp = N.new("ShaderNodeValToRGB")
    ne = n_ramp.color_ramp.elements
    ne[0].position = 0.44; ne[0].color = (0.0, 0.0, 0.0, 1.0)
    ne[1].position = 0.78; ne[1].color = (1.0, 1.0, 1.0, 1.0)
    L.new(nz.outputs["Fac"], n_ramp.inputs["Fac"])

    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    L.new(z_ramp.outputs["Color"], m1.inputs[0]); L.new(x_fade.outputs["Color"], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    L.new(m1.outputs["Value"], m2.inputs[0]); L.new(y_fade.outputs["Color"], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"
    L.new(m2.outputs["Value"], m3.inputs[0]); L.new(n_ramp.outputs["Color"], m3.inputs[1])
    m4 = N.new("ShaderNodeMath"); m4.operation = "MULTIPLY"; m4.inputs[1].default_value = 0.42
    L.new(m3.outputs["Value"], m4.inputs[0])

    L.new(m4.outputs["Value"], vol.inputs["Density"])
    L.new(vol.outputs["Volume"], out.inputs["Volume"])
    me.materials.append(m)
    return ob


def add_room_glow_box(coll, name, size, loc, temp_k=2750.0, power=240.0):
    """Interior architectural room light casting warm inviting glow through glass & onto teak soffits."""
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = size[0]
    ld.size_y = size[1]
    ld.energy = power
    ld.spread = math.radians(115)
    ld.use_nodes = True
    bb = ld.node_tree.nodes.new("ShaderNodeBlackbody")
    bb.inputs["Temperature"].default_value = temp_k
    ld.node_tree.links.new(bb.outputs["Color"], ld.node_tree.nodes["Emission"].inputs["Color"])
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = (0.0, 0.0, 0.0)
    ob.visible_camera = False
    coll.objects.link(ob)
    return ob


def build_scene(mode="final", dry_run=False):
    sc = nm.reset_scene()
    res, spp, adapt = nm.mode_settings(mode, spp_check=10, spp_draft=24, spp_final=48, spp_1080p=80)
    nm.setup_cycles(sc, res=res, samples=spp, adaptive=adapt,
                    volume_bounces=0, diffuse_bounces=5, glossy_bounces=4, trans_bounces=8,
                    use_guiding=True, exposure=0.25, look="AgX - Medium High Contrast")
    nm.setup_compositor(sc, bloom_thresh=1.25, bloom_mix=-0.85, bloom_size=7, dispersion=0.0010, vignette=0.14)

    nm.patch_std_for_blender42(std)
    coll = sc.collection

    # --- Architectural Materials ---
    mat_stucco = nm.make_pbr_mat(
        "Villa_LimeStucco", tex_id="beige_wall_001", uv_scale=(0.35, 0.35),
        base_tint=(0.94, 0.90, 0.85), val_mult=0.96, sat_mult=0.58,
        rough_to=(0.62, 0.88), normal_strength=0.32, macro_var=0.07, ao_dark=0.22,
    )
    mat_concrete = nm.make_pbr_mat(
        "Villa_BoardConcrete", tex_id="plaster_grey_04", uv_scale=(0.45, 0.45),
        base_tint=(0.42, 0.41, 0.39), val_mult=0.78, sat_mult=0.25,
        rough_to=(0.48, 0.78), normal_strength=0.35, macro_var=0.08, ao_dark=0.24,
    )
    mat_teak = nm.make_pbr_mat(
        "Villa_BurmaTeak", tex_id="oak_veneer_01", uv_scale=(0.55, 0.40),
        base_tint=(0.68, 0.38, 0.21), val_mult=0.84, sat_mult=1.18,
        rough_to=(0.28, 0.48), normal_strength=0.32, macro_var=0.06, ao_dark=0.20,
    )
    mat_deck = nm.make_pbr_mat(
        "Villa_BasaltDeck", tex_id="concrete_pavers_02", uv_scale=(0.42, 0.42),
        base_tint=(0.34, 0.34, 0.36), val_mult=0.72, sat_mult=0.22,
        rough_to=(0.36, 0.68), normal_strength=0.36, macro_var=0.08, ao_dark=0.22,
    )
    mat_pool_tile = nm.make_pbr_mat(
        "Villa_PoolTile", tex_id="terrazzo_tiles", uv_scale=(0.9, 0.9),
        base_tint=(0.14, 0.68, 0.82), val_mult=1.25, sat_mult=1.35,
        rough_to=(0.20, 0.38), normal_strength=0.18, ao_dark=0.14,
    )
    mat_lawn = nm.make_pbr_mat(
        "Villa_GardenSoil", tex_id="concrete_pavers_02", uv_scale=(0.5, 0.5),
        base_tint=(0.14, 0.21, 0.11), val_mult=0.55, sat_mult=0.85,
        rough_to=(0.75, 0.95), normal_strength=0.45, ao_dark=0.25,
    )
    mat_int_wall = nm.make_pbr_mat(
        "Villa_IntPlaster", tex_id="beige_wall_001", uv_scale=(0.45, 0.45),
        base_tint=(0.96, 0.90, 0.80), val_mult=0.95, sat_mult=0.55,
        rough_to=(0.55, 0.80), normal_strength=0.20, ao_dark=0.16,
    )
    mat_bronze = nm.make_metal_mat("Villa_Bronze", "#1D1B19", rough=0.30, metallic=0.88, bump_str=0.015)
    mat_glass = nm.make_arch_glass("Villa_Glass", tint=(0.92, 0.96, 0.97), rough=0.012)
    mat_water = make_pool_water_mat()

    # --- Site Ground, Basalt Pool Deck & Recessed Heated Infinity Pool ---
    nm.make_box("Site_Garden_Ground", (40.0, 32.0, 0.20), (0.0, 2.0, -0.18), mat=mat_lawn, bevel_w=0.0, coll=coll)
    # Pool surround deck around recessed basin (pool occupies X: -3.6..2.4, Y: -4.2..-1.2)
    nm.make_box("Deck_Back", (14.5, 4.4, 0.16), (0.2, 1.0, -0.08), mat=mat_deck, bevel_w=0.006, coll=coll)
    nm.make_box("Deck_Front", (14.5, 2.4, 0.16), (0.2, -5.4, -0.08), mat=mat_deck, bevel_w=0.006, coll=coll)
    nm.make_box("Deck_Left", (4.0, 3.0, 0.16), (-5.6, -2.7, -0.08), mat=mat_deck, bevel_w=0.006, coll=coll)
    nm.make_box("Deck_Right", (5.2, 3.0, 0.16), (5.0, -2.7, -0.08), mat=mat_deck, bevel_w=0.006, coll=coll)

    # Pool basin walls + floor (recessed 1.25 m deep)
    px0, px1, py0, py1 = -3.6, 2.4, -4.2, -1.2
    pcx, pcy = (px0 + px1) / 2, (py0 + py1) / 2
    pw, pd = px1 - px0, py1 - py0
    nm.make_box("Pool_Floor", (pw + 0.2, pd + 0.2, 0.14), (pcx, pcy, -1.25), mat=mat_pool_tile, bevel_w=0.0, coll=coll)
    nm.make_box("Pool_Wall_N", (pw + 0.2, 0.14, 1.25), (pcx, py1 + 0.07, -0.625), mat=mat_pool_tile, bevel_w=0.004, coll=coll)
    nm.make_box("Pool_Wall_S", (pw + 0.2, 0.14, 1.25), (pcx, py0 - 0.07, -0.625), mat=mat_pool_tile, bevel_w=0.004, coll=coll)
    nm.make_box("Pool_Wall_W", (0.14, pd, 1.25), (px0 - 0.07, pcy, -0.625), mat=mat_pool_tile, bevel_w=0.004, coll=coll)
    nm.make_box("Pool_Wall_E", (0.14, pd, 1.25), (px1 + 0.07, pcy, -0.625), mat=mat_pool_tile, bevel_w=0.004, coll=coll)

    # Crisp honed-basalt pool coping rim
    nm.make_box("Pool_Coping_N", (pw + 0.44, 0.22, 0.035), (pcx, py1 + 0.11, 0.017), mat=mat_concrete, bevel_w=0.005, coll=coll)
    nm.make_box("Pool_Coping_S", (pw + 0.44, 0.22, 0.035), (pcx, py0 - 0.11, 0.017), mat=mat_concrete, bevel_w=0.005, coll=coll)
    nm.make_box("Pool_Coping_W", (0.22, pd, 0.035), (px0 - 0.11, pcy, 0.017), mat=mat_concrete, bevel_w=0.005, coll=coll)
    nm.make_box("Pool_Coping_E", (0.22, pd, 0.035), (px1 + 0.11, pcy, 0.017), mat=mat_concrete, bevel_w=0.005, coll=coll)

    # Rippled water sheet at Z = -0.055
    bm_w = bmesh.new()
    bmesh.ops.create_grid(bm_w, x_segments=48, y_segments=24, size=0.5)
    bmesh.ops.scale(bm_w, vec=Vector((pw - 0.02, pd - 0.02, 1.0)), verts=bm_w.verts)
    for v in bm_w.verts:
        v.co.z = 0.006 * math.sin(v.co.x * 2.4 + v.co.y * 1.9) + 0.004 * math.cos(v.co.x * 4.1 - v.co.y * 3.3)
    me_w = bpy.data.meshes.new("Pool_Water_Surface")
    bm_w.to_mesh(me_w); bm_w.free()
    for p in me_w.polygons: p.use_smooth = True
    me_w.materials.append(mat_water)
    ob_w = bpy.data.objects.new("Pool_Water_Surface", me_w)
    ob_w.location = (pcx, pcy, -0.055)
    coll.objects.link(ob_w)

    # Underwater turquoise LED pool lamps illuminating the pool floor + casting gentle cyan glow up into warm pool steam!
    for ix, lx in enumerate((-2.4, -0.6, 1.2)):
        pl = bpy.data.lights.new(f"Pool_LED_{ix}", type="AREA")
        pl.shape = "DISK"; pl.size = 0.55; pl.energy = 380.0
        pl.color = (0.18, 0.90, 1.0)
        po = bpy.data.objects.new(f"Pool_LED_{ix}", pl)
        po.location = (lx, py1 - 0.18, -0.52)
        po.rotation_euler = (math.radians(-42), 0, 0)
        po.visible_camera = False
        coll.objects.link(po)
    # Upward subtle heated-water luminescence catching the warm rising steam above the pool!
    up_l = bpy.data.lights.new("Pool_Steam_UpGlow", type="AREA")
    up_l.shape = "RECTANGLE"; up_l.size = pw - 0.8; up_l.size_y = pd - 0.8; up_l.energy = 85.0
    up_l.color = (0.38, 0.92, 0.98)
    up_o = bpy.data.objects.new("Pool_Steam_UpGlow", up_l)
    up_o.location = (pcx, pcy, -0.02); up_o.rotation_euler = (math.radians(180), 0, 0)
    up_o.visible_camera = False; up_o.visible_glossy = False
    coll.objects.link(up_o)

    # Soft rising warm evening steam over heated pool
    build_pool_steam(coll, (pcx, pcy, 0.42), (pw - 0.2, pd - 0.2, 0.92))

    # --- 2-Storey Luxury Mumbai Bungalow Architecture ---
    # Ground Floor Living & Kitchen Pavilion (Y = 0.8..5.8, X = -5.6..4.4, Z = 0..3.45)
    nm.make_box("GF_BackWall", (10.2, 0.30, 3.45), (-0.6, 5.4, 1.725), mat=mat_int_wall, bevel_w=0.006, coll=coll)
    nm.make_box("GF_LeftWall", (0.32, 4.9, 3.45), (-5.55, 3.1, 1.725), mat=mat_stucco, bevel_w=0.008, coll=coll)
    nm.make_box("GF_RightWall", (0.32, 4.9, 3.45), (4.25, 3.1, 1.725), mat=mat_stucco, bevel_w=0.008, coll=coll)
    nm.make_box("GF_CenterPier", (0.55, 0.42, 3.45), (-0.85, 0.88, 1.725), mat=mat_concrete, bevel_w=0.008, coll=coll)
    nm.make_box("GF_InteriorFloor", (9.8, 4.7, 0.10), (-0.65, 3.15, 0.05), mat=mat_int_wall, bevel_w=0.0, coll=coll)

    # Real Luxury Furnishings visible through ground-floor glass (Poly Haven sofa + coffee table + marble island!)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "sofa_03", "sofa_03.blend"),
                          coll, "GF_RealSofa", loc=(-3.1, 3.1, 0.10), rot_z_deg=0.0, scale=1.15, ground_z=0.10)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "modern_coffee_table_01", "modern_coffee_table_01.blend"),
                          coll, "GF_CoffeeTable", loc=(-3.1, 1.95, 0.10), rot_z_deg=0.0, scale=1.05, ground_z=0.10)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "potted_plant_02", "potted_plant_02.blend"),
                          coll, "GF_IntPlant", loc=(-1.65, 2.35, 0.10), rot_z_deg=20.0, scale=1.25, ground_z=0.10)
    nm.make_box("GF_KitchenIsland", (2.4, 0.95, 0.90), (1.8, 2.8, 0.55), mat=mat_concrete, bevel_w=0.006, coll=coll)
    nm.make_box("GF_KitchenPendant", (1.6, 0.04, 0.04), (1.8, 2.8, 2.25), mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.make_box("GF_DiningWallTeak", (3.6, 0.08, 3.2), (1.8, 5.15, 1.70), mat=mat_teak, bevel_w=0.004, coll=coll)

    # Ground floor bronze glass sliders (Left living + Right kitchen bays)
    for tag, x0, x1 in (("GF_Win_L", -5.35, -1.15), ("GF_Win_R", -0.55, 4.05)):
        cx = (x0 + x1) / 2; w = x1 - x0
        nm.make_box(f"{tag}_Glass", (w, 0.016, 3.18), (cx, 0.90, 1.65), mat=mat_glass, bevel_w=0.0, coll=coll)
        nm.make_box(f"{tag}_Top", (w + 0.08, 0.10, 0.06), (cx, 0.90, 3.26), mat=mat_bronze, bevel_w=0.003, coll=coll)
        nm.make_box(f"{tag}_Bot", (w + 0.08, 0.10, 0.06), (cx, 0.90, 0.06), mat=mat_bronze, bevel_w=0.003, coll=coll)
        for k in range(4):
            mx = x0 + k * (w / 3.0)
            nm.make_box(f"{tag}_Mul_{k}", (0.048, 0.085, 3.22), (mx, 0.90, 1.66), mat=mat_bronze, bevel_w=0.003, coll=coll)

    # Cantilevered First-Floor Slab + Burma-Teak Soffit Overhang (deep luxury tropical overhang!)
    nm.make_box("MidSlab_Edge", (11.6, 6.2, 0.34), (-0.4, 2.45, 3.48), mat=mat_concrete, bevel_w=0.008, coll=coll)
    nm.make_box("MidSlab_TeakSoffit", (11.1, 2.0, 0.04), (-0.4, 0.35, 3.30), mat=mat_teak, bevel_w=0.004, coll=coll)

    # Upper Floor Master Suite & Cantilevered Terrace (Z = 3.65..6.85)
    nm.make_box("FF_BackWall", (9.6, 0.30, 3.15), (-0.8, 5.4, 5.22), mat=mat_int_wall, bevel_w=0.006, coll=coll)
    nm.make_box("FF_LeftBox", (0.34, 5.4, 3.20), (-5.65, 2.8, 5.25), mat=mat_stucco, bevel_w=0.008, coll=coll)
    nm.make_box("FF_RightBox", (2.6, 4.6, 3.20), (3.45, 3.2, 5.25), mat=mat_stucco, bevel_w=0.008, coll=coll)
    # Teak vertical louver privacy screen on upper right facade
    for i in range(11):
        nm.make_box(f"FF_Louver_{i}", (0.045, 0.14, 2.95), (2.35 + i * 0.19, 0.85, 5.20),
                    rot=(0, 0, math.radians(18)), mat=mat_teak, bevel_w=0.003, coll=coll)

    # Upper floor master bedroom & bath glazing
    nm.make_box("FF_Glass", (7.6, 0.016, 2.98), (-1.75, 1.25, 5.18), mat=mat_glass, bevel_w=0.0, coll=coll)
    for k in range(5):
        nm.make_box(f"FF_Mul_{k}", (0.05, 0.09, 3.02), (-5.50 + k * 1.88, 1.25, 5.18), mat=mat_bronze, bevel_w=0.003, coll=coll)
    # Frameless glass terrace balustrade
    nm.make_box("FF_Balustrade", (7.8, 0.018, 1.05), (-1.65, -0.52, 4.18), mat=mat_glass, bevel_w=0.0, coll=coll)
    nm.make_box("FF_Handrail", (7.85, 0.045, 0.032), (-1.65, -0.52, 4.71), mat=mat_bronze, bevel_w=0.003, coll=coll)

    # Upper Roof Cantilever Slab + Teak Soffit
    nm.make_box("Roof_Slab", (12.0, 6.6, 0.36), (-0.4, 2.35, 6.90), mat=mat_concrete, bevel_w=0.008, coll=coll)
    nm.make_box("Roof_TeakSoffit", (11.5, 2.4, 0.04), (-0.4, 0.25, 6.71), mat=mat_teak, bevel_w=0.004, coll=coll)

    # Dedicated Enclosed AVITOR Court on Right (Dev, 26 Nov: walls, coping, teak louvre screen + open gate!)
    nm.make_box("Util_Court_Floor", (2.6, 2.8, 0.04), (5.55, 1.35, 0.02), mat=mat_deck, bevel_w=0.004, coll=coll)
    nm.make_box("Util_Plinth", (1.35, 0.80, 0.08), (5.30, 1.45, 0.08), mat=mat_concrete, bevel_w=0.006, coll=coll)
    nm.make_box("Util_BackWall", (2.6, 0.24, 2.35), (5.55, 2.65, 1.175), mat=mat_stucco, bevel_w=0.008, coll=coll)
    nm.make_box("Util_SideWall_E", (0.24, 2.8, 2.35), (6.75, 1.35, 1.175), mat=mat_stucco, bevel_w=0.008, coll=coll)
    nm.make_box("Util_Coping_N", (2.7, 0.30, 0.05), (5.55, 2.65, 2.375), mat=mat_concrete, bevel_w=0.004, coll=coll)
    nm.make_box("Util_Coping_E", (0.30, 2.9, 0.05), (6.75, 1.35, 2.375), mat=mat_concrete, bevel_w=0.004, coll=coll)
    # Teak louver screen framing the front of the AVITOR court (leaving open gate sightline to AVITOR!)
    nm.make_box("Util_ScreenHead", (2.4, 0.08, 0.08), (5.55, 0.05, 2.30), mat=mat_bronze, bevel_w=0.003, coll=coll)
    for k in range(6):
        nm.make_box(f"Util_Louver_{k}", (0.04, 0.09, 2.22), (6.05 + k * 0.12, 0.05, 1.13),
                    rot=(0, 0, math.radians(22)), mat=mat_teak, bevel_w=0.003, coll=coll)
    av_mod = load_module("avitor_build", os.path.join(REPO, "assets/standard/avitor/build.py"))
    av_mats = av_mod.mats()
    av_root, _ = av_mod.build_unit(5, "closed", 0.0, av_mats)
    av_root.location = (5.30, 1.45, 0.12)
    av_root.rotation_euler = (0.0, 0.0, math.radians(-8.0))

    # Compound garden perimeter wall far back/sides
    nm.make_box("Comp_Wall_R", (0.24, 14.0, 2.15), (7.6, -0.2, 1.075), mat=mat_stucco, bevel_w=0.008, coll=coll)
    nm.make_box("Comp_Wall_L", (0.24, 14.0, 2.15), (-7.8, -0.2, 1.075), mat=mat_stucco, bevel_w=0.008, coll=coll)

    # --- Warm Architectural Interior & Soffit Lighting (Blue-Hour Warm/Cool Contrast!) ---
    add_room_glow_box(coll, "Int_Living_Glow", (3.2, 2.8), (-3.1, 2.9, 3.15), temp_k=2700.0, power=580.0)
    add_room_glow_box(coll, "Int_Kitchen_Glow", (3.2, 2.8), (1.8, 2.9, 3.15), temp_k=2850.0, power=520.0)
    add_room_glow_box(coll, "Int_Master_Glow", (3.8, 2.6), (-2.6, 3.1, 6.45), temp_k=2700.0, power=540.0)
    add_room_glow_box(coll, "Int_Bath_Glow", (2.4, 2.4), (0.8, 3.2, 6.45), temp_k=2850.0, power=360.0)

    # Warm soffit IES downlights along both overhangs + over AVITOR utility court
    for i, lx in enumerate((-4.6, -2.2, 0.4, 2.8)):
        nm.add_recessed_downlight(f"GF_Soffit_DL_{i}", (lx, 0.15, 3.28), "downlight_55deg.ies", power=95.0, temp_k=2800, coll=coll)
        nm.add_recessed_downlight(f"FF_Soffit_DL_{i}", (lx, 0.15, 6.69), "downlight_55deg.ies", power=85.0, temp_k=2800, coll=coll)
    nm.add_recessed_downlight("Util_AVITOR_DL", (5.25, 1.20, 3.28), "downlight_55deg.ies", power=135.0, temp_k=3000, coll=coll)

    # --- Lush Real Poly Haven Tropical Landscaping ---
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "tree_small_02", "tree_small_02.blend"),
                          coll, "Villa_Tree_L", loc=(-6.5, -0.5, 0.0), rot_z_deg=25.0, scale=2.3, ground_z=-0.08)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "tree_small_02", "tree_small_02.blend"),
                          coll, "Villa_Tree_R", loc=(6.8, 2.6, 0.0), rot_z_deg=130.0, scale=2.1, ground_z=-0.08)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "shrub_01", "shrub_01.blend"),
                          coll, "Villa_Shrub_L1", loc=(-5.2, -3.2, 0.0), rot_z_deg=15.0, scale=1.9, ground_z=-0.02)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "shrub_02", "shrub_02.blend"),
                          coll, "Villa_Shrub_R1", loc=(5.8, -1.8, 0.0), rot_z_deg=90.0, scale=1.8, ground_z=-0.02)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "shrub_01", "shrub_01.blend"),
                          coll, "Villa_Shrub_R2", loc=(6.5, -3.8, 0.0), rot_z_deg=195.0, scale=1.6, ground_z=-0.02)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "potted_plant_01", "potted_plant_01.blend"),
                          coll, "Deck_Pot_L", loc=(-4.35, -0.65, 0.0), rot_z_deg=35.0, scale=1.45, ground_z=0.0)

    # --- World Sky: Deep Cobalt-Indigo Blue-Hour Mumbai Dusk ---
    hdri = os.path.join(REPO, "assets/library/polyhaven/hdri/evening_road_01_puresky_2k.hdr")
    nm.setup_hdri_world(sc, hdri, strength=0.68, rot_z_deg=215.0, tint=(0.64, 0.80, 1.18))

    # --- Wide Architectural Twilight Camera (24 mm showing FULL glowing steaming pool + entire 2-storey villa + AVITOR!) ---
    cam_d = bpy.data.cameras.new("Cam_BungalowPool")
    cam = bpy.data.objects.new("Cam_BungalowPool", cam_d)
    coll.objects.link(cam)
    sc.camera = cam
    cam.location = (-4.25, -12.4, 1.92)
    nm.aim_camera(cam, target=(0.35, 0.4, 2.25), lens_mm=24.0, fstop=5.0, focus_dist=12.8, shift_y=0.05)

    out_path = os.path.join(nm.RENDER_OUT, f"bungalow_pool_{mode}.png")
    sc.render.filepath = out_path
    if dry_run:
        print(f"DRY-RUN OK: bungalow_pool_{mode} -> {out_path}")
        return
    bpy.ops.render.render(write_still=True)
    nm.audit_frame(out_path, f"bungalow_pool_{mode}")
    print(f"RENDERED: {out_path}")


if __name__ == "__main__":
    m, dr = nm.parse_cli_args("final")
    build_scene(m, dry_run=dr)
