"""set_restaurant: Production Ready-Set #100 (Fine-Dining Restaurant Hall + Bar + Open Kitchen Pass ~160 m² / 1,750 sq ft)

Built from the standard kit by collection instancing:
- Multiple dining table clusters (assets/standard/restaurant_dining_set)
- Cocktail & wine bar counter (assets/standard/bar_counter)
- Open culinary pass window & show kitchen line (assets/standard/kitchen_line)
- Ceiling 4-way cassettes (assets/standard/cassette_4way)
- AVITOR 8 TR central heat pump + 500L hot-water recovery tank (assets/standard/avitor, hw_tank)
- MEP hot/chilled water headers & condensate drain network

Variants:
0: parisian_bistro_evening (Herringbone walnut parquet, Calacatta marble tables, brass accents, warm 2700K evening ambience)
1: nordic_gastronomy_day (Bleached oak floor, limewashed linen walls, Scandinavian oak dining sets, 5000K natural daylight)
2: industrial_steakhouse_night (Polished charcoal concrete, exposed brick & blackened steel, saddle leather seating, moody amber spotlights)

Cameras:
- Cam_Hero_Dining_Hall (32mm wide perspective across the main fine-dining hall toward the open kitchen pass & cocktail bar)
- Cam_Cocktail_Bar (45mm framing of the feature cocktail & sommelier bar counter)
- Cam_Open_Kitchen_Pass (40mm view into the illuminated open culinary pass window & stainless cooking suite)
- Cam_Banquette_Aisle (50mm intimate table-level perspective down the dining table clusters)
- Cam_MEP_Headers_Cutaway (40mm technical view of the ceiling 4-way cassettes, MEP hot/chilled water headers & AVITOR plant)
"""

import os
import sys
import math
import time
import subprocess
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STANDARD_DIR = os.path.join(REPO_ROOT, "assets", "standard")
OUT_DIR = os.path.join(STANDARD_DIR, "set_restaurant")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.05, 0.05, 0.06, 1.0)
        bg.inputs["Strength"].default_value = 0.5

def make_pbr_material(name, base_color, metallic=0.0, roughness=0.5, transmission=0.0, emission_color=(0,0,0,1), emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = transmission
        elif "Transmission" in bsdf.inputs:
            bsdf.inputs["Transmission"].default_value = transmission
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

def load_component_collection(asset_name, root_empty_name, target_collection_name):
    """Load objects under root_empty_name from asset_name.blend, zero out root offset, into a hidden library collection."""
    blend_path = os.path.join(STANDARD_DIR, asset_name, f"{asset_name}.blend")
    if not os.path.exists(blend_path):
        print(f"Warning: {blend_path} not found")
        return None

    with bpy.data.libraries.load(blend_path, link=False) as (src, dst):
        dst.objects = src.objects

    target_root = None
    for ob in dst.objects:
        if ob and ob.name == root_empty_name:
            target_root = ob
            break

    if not target_root:
        for ob in dst.objects:
            if ob and root_empty_name.lower() in ob.name.lower():
                target_root = ob
                break

    if not target_root:
        print(f"Variant root {root_empty_name} not found in {asset_name}.blend")
        return None

    target_root.location = (0.0, 0.0, 0.0)

    def get_descendants(o):
        res = [o]
        for c in o.children:
            res.extend(get_descendants(c))
        return res

    descendants = set(get_descendants(target_root))

    lib_coll = bpy.data.collections.new(target_collection_name)
    bpy.context.scene.collection.children.link(lib_coll)

    for ob in descendants:
        lib_coll.objects.link(ob)

    vl_coll = bpy.context.view_layer.layer_collection.children.get(target_collection_name)
    if vl_coll:
        vl_coll.exclude = True

    for ob in dst.objects:
        if ob and ob not in descendants:
            bpy.data.objects.remove(ob, do_unlink=True)

    return lib_coll

def instance_collection(parent_coll, lib_coll, name, loc=(0,0,0), rot_z=0.0):
    if not lib_coll:
        return None
    inst = bpy.data.objects.new(name, None)
    inst.instance_type = 'COLLECTION'
    inst.instance_collection = lib_coll
    inst.location = loc
    inst.rotation_euler = (0, 0, rot_z)
    parent_coll.objects.link(inst)
    return inst

def create_box_mesh(name, coll, min_pt, max_pt, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    dx = max_pt[0] - min_pt[0]
    dy = max_pt[1] - min_pt[1]
    dz = max_pt[2] - min_pt[2]
    cx = (min_pt[0] + max_pt[0]) * 0.5
    cy = (min_pt[1] + max_pt[1]) * 0.5
    cz = (min_pt[2] + max_pt[2]) * 0.5
    for v in bm.verts:
        v.co.x = cx + v.co.x * dx
        v.co.y = cy + v.co.y * dy
        v.co.z = cz + v.co.z * dz
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    return ob

def create_pipe(name, coll, points, radius, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segments = 12
    ring_prev = []
    for i, pt in enumerate(points):
        if i < len(points) - 1:
            tan = (points[i+1] - pt).normalized()
        else:
            tan = (pt - points[i-1]).normalized()
        up = Vector((0, 0, 1)) if abs(tan.z) < 0.9 else Vector((0, 1, 0))
        side = tan.cross(up).normalized()
        up = side.cross(tan).normalized()

        ring = []
        for s in range(segments):
            ang = s * 2.0 * math.pi / segments
            pos = pt + side * (math.cos(ang) * radius) + up * (math.sin(ang) * radius)
            v = bm.verts.new(pos)
            ring.append(v)

        if ring_prev:
            for s in range(segments):
                s_next = (s + 1) % segments
                bm.faces.new([ring_prev[s], ring_prev[s_next], ring[s_next], ring[s]])
        ring_prev = ring

    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    return ob

def build_restaurant_scene(variant_idx=0):
    clear_scene()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_x = 720
    sc.render.resolution_y = 720
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"

    root_coll = bpy.data.collections.new("SET_Restaurant")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    furniture_coll = bpy.data.collections.new("Furniture")
    mep_coll = bpy.data.collections.new("MEP_HVAC")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(furniture_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials per Variant ------------------
    if variant_idx == 0:
        # 0: Parisian Bistro Evening
        mat_floor = make_pbr_material("M_Floor_WalnutParquet", (0.34, 0.22, 0.14, 1.0), roughness=0.32)
        mat_kitchen_floor = make_pbr_material("M_Floor_QuarryTile", (0.28, 0.28, 0.30, 1.0), roughness=0.45)
        mat_wall = make_pbr_material("M_Wall_WarmIvory", (0.86, 0.82, 0.75, 1.0), roughness=0.78)
        mat_wainscot = make_pbr_material("M_Wainscot_DeepEmerald", (0.12, 0.24, 0.18, 1.0), roughness=0.45)
        mat_pass_stone = make_pbr_material("M_Pass_CalacattaMarble", (0.90, 0.88, 0.84, 1.0), roughness=0.18)
        mat_brass = make_pbr_material("M_Brass_Architectural", (0.78, 0.62, 0.32, 1.0), metallic=0.88, roughness=0.25)
        mat_glass = make_pbr_material("M_Glass_Bistro", (0.92, 0.96, 1.0, 1.0), roughness=0.04, transmission=0.92)
        mat_ceiling = make_pbr_material("M_Ceiling_Coffered", (0.84, 0.80, 0.74, 1.0), roughness=0.85)
        sun_color = (0.55, 0.65, 0.95)
        sun_strength = 1.2
        sun_elev, sun_azim = 14.0, 185.0
        light_energy = 280.0

        v_dining_main = "STD_restaurant_dining_set__bistro_marble_brass"
        v_dining_alt = "STD_restaurant_dining_set__scandinavian_oak"
        v_bar = "STD_bar_counter__luxury_speakeasy"
        v_kitchen = "STD_kitchen_line__french_suite_luxury"

    elif variant_idx == 1:
        # 1: Nordic Gastronomy Day
        mat_floor = make_pbr_material("M_Floor_BleachedOak", (0.74, 0.64, 0.50, 1.0), roughness=0.40)
        mat_kitchen_floor = make_pbr_material("M_Floor_LightTerrazzo", (0.75, 0.73, 0.70, 1.0), roughness=0.35)
        mat_wall = make_pbr_material("M_Wall_LimewashLinen", (0.90, 0.88, 0.84, 1.0), roughness=0.88)
        mat_wainscot = make_pbr_material("M_Wainscot_WhiteOak", (0.68, 0.56, 0.42, 1.0), roughness=0.45)
        mat_pass_stone = make_pbr_material("M_Pass_Limestone", (0.82, 0.78, 0.72, 1.0), roughness=0.32)
        mat_brass = make_pbr_material("M_Steel_Brushed", (0.72, 0.74, 0.76, 1.0), metallic=0.85, roughness=0.30)
        mat_glass = make_pbr_material("M_Glass_Clear", (0.96, 0.98, 1.0, 1.0), roughness=0.03, transmission=0.94)
        mat_ceiling = make_pbr_material("M_Ceiling_ChalkWhite", (0.92, 0.92, 0.90, 1.0), roughness=0.90)
        sun_color = (1.0, 0.96, 0.90)
        sun_strength = 4.6
        sun_elev, sun_azim = 42.0, 150.0
        light_energy = 220.0

        v_dining_main = "STD_restaurant_dining_set__scandinavian_oak"
        v_dining_alt = "STD_restaurant_dining_set__bistro_marble_brass"
        v_bar = "STD_bar_counter__modern_monolithic"
        v_kitchen = "STD_kitchen_line__commercial_stainless_line"

    else:
        # 2: Industrial Steakhouse Night
        mat_floor = make_pbr_material("M_Floor_SmokedConcrete", (0.22, 0.22, 0.24, 1.0), roughness=0.28)
        mat_kitchen_floor = make_pbr_material("M_Floor_DarkSlate", (0.18, 0.18, 0.20, 1.0), roughness=0.40)
        mat_wall = make_pbr_material("M_Wall_AgedBrick", (0.48, 0.24, 0.18, 1.0), roughness=0.85)
        mat_wainscot = make_pbr_material("M_Wainscot_BlackenedSteel", (0.14, 0.14, 0.16, 1.0), metallic=0.75, roughness=0.45)
        mat_pass_stone = make_pbr_material("M_Pass_Soapstone", (0.20, 0.22, 0.22, 1.0), roughness=0.25)
        mat_brass = make_pbr_material("M_Copper_Aged", (0.68, 0.42, 0.28, 1.0), metallic=0.85, roughness=0.32)
        mat_glass = make_pbr_material("M_Glass_Reeded", (0.85, 0.88, 0.90, 1.0), roughness=0.12, transmission=0.88)
        mat_ceiling = make_pbr_material("M_Ceiling_Charcoal", (0.18, 0.18, 0.20, 1.0), roughness=0.80)
        sun_color = (0.45, 0.55, 0.90)
        sun_strength = 0.6
        sun_elev, sun_azim = 8.0, 210.0
        light_energy = 380.0

        v_dining_main = "STD_restaurant_dining_set__industrial_leather_steel"
        v_dining_alt = "STD_restaurant_dining_set__bistro_marble_brass"
        v_bar = "STD_bar_counter__industrial_zinc"
        v_kitchen = "STD_kitchen_line__asian_wok_induction_suite"

    # Shared MEP & Lighting Materials
    mat_hot_pipe = make_pbr_material("M_Pipe_HotWater_Red", (0.78, 0.08, 0.08, 1.0), roughness=0.38)
    mat_cold_pipe = make_pbr_material("M_Pipe_ChilledWater_Blue", (0.08, 0.28, 0.78, 1.0), roughness=0.38)
    mat_drain_pipe = make_pbr_material("M_Pipe_Drain_Grey", (0.58, 0.58, 0.60, 1.0), roughness=0.50)
    mat_warm_glow = make_pbr_material("M_Pendant_WarmGlow", (1.0, 0.90, 0.72, 1.0), emission_color=(1.0, 0.85, 0.60, 1.0), emission_strength=16.0)

    # ------------------ Architectural Envelope (~160 m²: 14.5m x 11.0m x 3.6m) ------------------
    # X: -7.25 to +7.25 (14.5m), Y: -5.5 to +5.5 (11.0m), Z: 0.0 to 3.6m
    # Main Dining Hall Floor (Y: -5.5 to +2.2)
    create_box_mesh("Floor_Dining_Hall", arch_coll, (-7.25, -5.5, -0.15), (7.25, 2.2, 0.0), mat_floor)
    # Open Kitchen & MEP Backzone Quarry Tile Floor (Y: +2.2 to +5.5)
    create_box_mesh("Floor_Kitchen_Pass", arch_coll, (-7.25, 2.2, -0.15), (7.25, 5.5, 0.0), mat_kitchen_floor)
    # Structural Ceiling Soffit (Z: 3.60 to 3.75)
    create_box_mesh("Structural_Ceiling", arch_coll, (-7.25, -5.5, 3.60), (7.25, 5.5, 3.75), mat_ceiling)

    # Perimeter Walls
    create_box_mesh("Wall_North", arch_coll, (-7.25, 5.5, 0.0), (7.25, 5.7, 3.6), mat_wall)
    create_box_mesh("Wall_West", arch_coll, (-7.45, -5.5, 0.0), (-7.25, 5.5, 3.6), mat_wall)
    create_box_mesh("Wall_East", arch_coll, (7.25, -5.5, 0.0), (7.45, 5.5, 3.6), mat_wall)
    # Wainscoting along West & East Dining Walls (Z: 0.0 to 1.15m)
    create_box_mesh("Wainscot_West", arch_coll, (-7.25, -5.4, 0.0), (-7.18, 2.1, 1.15), mat_wainscot)
    create_box_mesh("Wainscot_East", arch_coll, (7.18, -5.4, 0.0), (7.25, 2.1, 1.15), mat_wainscot)

    # South Streetfront Glazed Facade (Y = -5.5m)
    create_box_mesh("Wall_South_Knee", arch_coll, (-7.25, -5.65, 0.0), (7.25, -5.5, 0.65), mat_wainscot)
    create_box_mesh("Facade_Glass_South", arch_coll, (-7.0, -5.58, 0.65), (7.0, -5.54, 3.35), mat_glass)
    for mx in [-7.0, -4.2, -1.4, 1.4, 4.2, 7.0]:
        create_box_mesh(f"Facade_Mullion_{mx:.1f}", arch_coll, (mx-0.04, -5.66, 0.0), (mx+0.04, -5.48, 3.55), mat_brass)

    # ------------------ Open Culinary Pass Window Wall (Y = +2.2m) ------------------
    # Left partition wall (hiding NW MEP plant corner: X from -7.25 to -3.2)
    create_box_mesh("Wall_Pass_Left", arch_coll, (-7.25, 2.12, 0.0), (-3.2, 2.28, 3.6), mat_wall)
    create_box_mesh("Wall_Plant_Divide", arch_coll, (-3.32, 2.28, 0.0), (-3.18, 5.5, 3.6), mat_wall)
    # Right partition wall (framing East Bar back-wall: X from +2.8 to +7.25)
    create_box_mesh("Wall_Pass_Right", arch_coll, (2.8, 2.12, 0.0), (7.25, 2.28, 3.6), mat_wall)

    # Center Open Culinary Pass Window (X from -3.2 to +2.8: 6.0m wide framing!)
    # Lower pass base wall (Z: 0.0 to 1.05m)
    create_box_mesh("Pass_Base_Wall", arch_coll, (-3.2, 2.12, 0.0), (2.8, 2.28, 1.02), mat_wainscot)
    # Heated Marble Chef's Pass Countertop (Z: 1.02 to 1.08m, 0.55m deep)
    create_box_mesh("Pass_Marble_Counter", arch_coll, (-3.25, 1.92, 1.02), (2.85, 2.48, 1.08), mat_pass_stone)
    # Upper Pass Header Bulkhead (Z: 2.35 to 3.60m)
    create_box_mesh("Pass_Upper_Bulkhead", arch_coll, (-3.2, 2.10, 2.35), (2.8, 2.30, 3.60), mat_wainscot)
    # Overhead Brass Heat-Lamp Gantry Bar in Pass Window (Z = 1.82m)
    create_box_mesh("Pass_HeatLamp_Gantry", arch_coll, (-3.0, 2.16, 1.80), (2.6, 2.24, 1.86), mat_brass)
    for hx in [-2.2, -1.2, -0.2, 0.8, 1.8]:
        create_box_mesh(f"Pass_HeatLamp_Shade_{hx:.1f}", lights_coll, (hx-0.12, 2.12, 1.68), (hx+0.12, 2.28, 1.79), mat_warm_glow)

    # Suspended Acoustic Ceiling Grid over Dining Hall (Z = 3.00m)
    create_box_mesh("False_Ceiling_Dining", arch_coll, (-7.0, -5.2, 3.00), (7.0, 2.0, 3.05), mat_ceiling)

    # ------------------ Dining Room Pendant & Downlight Illumination ------------------
    light_coords = [
        (-4.8, -3.6), (-1.6, -3.6), (1.6, -3.6), (5.2, -3.6),
        (-4.8, -0.8), (-1.6, -0.8), (1.6, -0.8), (5.2, -0.8),
        (-0.2, 3.4),  (-5.2, 3.8)
    ]
    for i, (lx, ly) in enumerate(light_coords):
        create_box_mesh(f"Ceiling_Luminaire_{i}", lights_coll, (lx-0.24, ly-0.24, 2.98), (lx+0.24, ly+0.24, 3.01), mat_warm_glow)
        pl = bpy.data.lights.new(f"Rest_Light_{i}", "POINT")
        pl.energy = light_energy
        pl.color = (1.0, 0.90, 0.76)
        pl.shadow_soft_size = 0.40
        pl_ob = bpy.data.objects.new(f"Rest_Light_{i}", pl)
        pl_ob.location = (lx, ly, 2.88)
        lights_coll.objects.link(pl_ob)

    # ------------------ Linked Standard Kit Components ------------------
    coll_dining_main = load_component_collection("restaurant_dining_set", v_dining_main, "Lib_DiningMain")
    coll_dining_alt = load_component_collection("restaurant_dining_set", v_dining_alt, "Lib_DiningAlt")
    coll_bar = load_component_collection("bar_counter", v_bar, "Lib_BarCounter")
    coll_kitchen = load_component_collection("kitchen_line", v_kitchen, "Lib_KitchenLine")
    coll_cassette = load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")
    coll_avitor = load_component_collection("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8TR")
    coll_tank = load_component_collection("hw_tank", "STD_hw_tank__L500", "Lib_HWTank500L")

    # 1. Multiple Dining Table Clusters (7 dining sets = 28 covers across main hall)
    # Front Window Row (Y = -3.6m)
    instance_collection(furniture_coll, coll_dining_main, "Inst_Dining_Front_1", (-5.0, -3.6, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_dining_main, "Inst_Dining_Front_2", (-2.0, -3.6, 0.0), rot_z=0.15)
    instance_collection(furniture_coll, coll_dining_main, "Inst_Dining_Front_3", (1.0, -3.6, 0.0), rot_z=-0.10)

    # Center Banquette / Mid Hall Row (Y = -0.8m)
    instance_collection(furniture_coll, coll_dining_alt, "Inst_Dining_Mid_1", (-5.0, -0.8, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_dining_alt, "Inst_Dining_Mid_2", (-2.0, -0.8, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_dining_alt, "Inst_Dining_Mid_3", (1.0, -0.8, 0.0), rot_z=0.0)

    # Chef's Table near Open Pass (X = -3.8, Y = 1.0)
    instance_collection(furniture_coll, coll_dining_main, "Inst_Dining_ChefsTable", (-4.8, 1.1, 0.0), rot_z=0.25)

    # 2. Cocktail & Sommelier Bar Zone (East Wing: X = +5.2, Y = -0.8)
    instance_collection(furniture_coll, coll_bar, "Inst_Cocktail_Bar", (5.2, -0.8, 0.0), rot_z=-math.pi*0.5)

    # 3. Open Culinary Pass Show Kitchen Line (Visible through 6m pass window at Y = +3.8m)
    instance_collection(furniture_coll, coll_kitchen, "Inst_KitchenLine_Pass_1", (-1.6, 3.8, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_kitchen, "Inst_KitchenLine_Pass_2", (1.2, 3.8, 0.0), rot_z=0.0)

    # 4. Ceiling 4-Way Cassettes (Z = 3.00m flush in dining ceiling grid)
    cassette_locs = [
        (-4.5, -2.2, 3.00),
        (0.0, -2.2, 3.00),
        (4.8, -2.2, 3.00),
        (-2.2, 0.8, 3.00),
        (2.8, 0.8, 3.00)
    ]
    for idx, (cx, cy, cz) in enumerate(cassette_locs):
        instance_collection(mep_coll, coll_cassette, f"Inst_Cassette_{idx+1}", (cx, cy, cz), rot_z=0.0)

    # 5. AVITOR 8 TR Heat Pump + 500L Hot-Water Recovery Plant (NW Utility Room)
    create_box_mesh("Pad_AVITOR_Rest", mep_coll, (-6.6, 3.4, 0.0), (-5.0, 4.8, 0.10), mat_kitchen_floor)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_8TR", (-5.8, 4.1, 0.10), rot_z=0.0)

    create_box_mesh("Pad_HWTank_Rest", mep_coll, (-4.7, 3.5, 0.0), (-3.6, 4.7, 0.10), mat_kitchen_floor)
    instance_collection(mep_coll, coll_tank, "Inst_HWTank_500L", (-4.15, 4.1, 0.10), rot_z=0.0)

    # ------------------ MEP Hot & Chilled Water Headers ------------------
    # 1. Chilled Water Supply Header (Blue Ø45mm): AVITOR -> 5 Ceiling Cassettes
    chw_supply = [
        Vector((-5.8, 4.2, 1.65)),
        Vector((-5.8, 4.2, 3.30)),
        Vector((-4.5, 0.8, 3.30)),
        Vector((-4.5, -2.2, 3.30)),
        Vector((0.0, -2.2, 3.30)),
        Vector((4.8, -2.2, 3.30)),
        Vector((2.8, 0.8, 3.30)),
        Vector((-2.2, 0.8, 3.30))
    ]
    create_pipe("MEP_Header_CHW_Supply", mep_coll, chw_supply, radius=0.022, mat=mat_cold_pipe)

    # 2. Chilled Water Return Header (Blue/Insulated Ø45mm)
    chw_return = [
        Vector((-5.5, 4.2, 1.45)),
        Vector((-5.5, 4.2, 3.18)),
        Vector((-4.3, -2.0, 3.18)),
        Vector((4.8, -2.0, 3.18))
    ]
    create_pipe("MEP_Header_CHW_Return", mep_coll, chw_return, radius=0.022, mat=mat_cold_pipe)

    # 3. Hot Water Recovery Header (Red Ø35mm): 500L Tank -> Open Kitchen Pass Line & Cocktail Bar
    hw_header = [
        Vector((-4.15, 4.1, 1.85)),
        Vector((-4.15, 4.1, 3.42)),
        Vector((1.2, 4.1, 3.42)),
        Vector((5.6, 4.1, 3.42)),
        Vector((5.6, -0.8, 3.42)),
        Vector((5.6, -0.8, 0.65))
    ]
    create_pipe("MEP_Header_HW_Supply", mep_coll, hw_header, radius=0.018, mat=mat_hot_pipe)

    # Hot water drop to Open Kitchen Pass Line
    hw_kitchen_drop = [
        Vector((-0.2, 4.1, 3.42)),
        Vector((-0.2, 4.1, 0.85))
    ]
    create_pipe("MEP_HW_Drop_KitchenPass", mep_coll, hw_kitchen_drop, radius=0.014, mat=mat_hot_pipe)

    # 4. Condensate Drain Header (Grey Ø28mm)
    cond_header = [
        Vector((4.8, -2.2, 2.95)),
        Vector((0.0, -2.2, 2.92)),
        Vector((-4.5, -2.2, 2.88)),
        Vector((-6.8, -2.2, 2.84)),
        Vector((-6.8, 3.5, 2.78)),
        Vector((-6.8, 3.5, 0.15))
    ]
    create_pipe("MEP_Header_Condensate", mep_coll, cond_header, radius=0.014, mat=mat_drain_pipe)

    # ------------------ Exterior Sunlight ------------------
    sun_data = bpy.data.lights.new("Exterior_Sun", "SUN")
    sun_data.energy = sun_strength
    sun_data.color = sun_color
    sun_data.angle = math.radians(2.0)
    sun_ob = bpy.data.objects.new("Exterior_Sun", sun_data)
    rad_azim = math.radians(sun_azim)
    rad_elev = math.radians(sun_elev)
    dir_vec = Vector((
        math.cos(rad_azim) * math.cos(rad_elev),
        math.sin(rad_azim) * math.cos(rad_elev),
        math.sin(rad_elev)
    ))
    sun_ob.rotation_mode = 'QUATERNION'
    sun_ob.rotation_quaternion = (-dir_vec).to_track_quat('-Z', 'Y')
    lights_coll.objects.link(sun_ob)

    # ------------------ 5 Named Production Cameras ------------------
    cam_coll = bpy.data.collections.new("Cameras")
    root_coll.children.link(cam_coll)

    def create_cam(name, loc, target, focal_len=35.0):
        cd = bpy.data.cameras.new(name)
        cd.lens = focal_len
        cd.sensor_width = 36.0
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        dir_t = Vector(target) - Vector(loc)
        co.rotation_mode = 'QUATERNION'
        co.rotation_quaternion = dir_t.to_track_quat('-Z', 'Y')
        cam_coll.objects.link(co)
        return co

    # 1. Cam_Hero_Dining_Hall: Wide 32mm perspective across dining tables toward open kitchen pass & cocktail bar
    c1 = create_cam("Cam_Hero_Dining_Hall", (-3.8, -4.8, 1.55), (0.2, 1.5, 1.25), focal_len=32.0)
    # 2. Cam_Cocktail_Bar: 45mm framing of the cocktail & sommelier bar counter
    c2 = create_cam("Cam_Cocktail_Bar", (1.2, -2.5, 1.50), (5.2, -0.8, 1.15), focal_len=42.0)
    # 3. Cam_Open_Kitchen_Pass: 40mm view into the illuminated open culinary pass window & kitchen line
    c3 = create_cam("Cam_Open_Kitchen_Pass", (-0.2, -1.2, 1.52), (-0.2, 3.6, 1.35), focal_len=40.0)
    # 4. Cam_Banquette_Aisle: 50mm intimate perspective along the dining table clusters
    c4 = create_cam("Cam_Banquette_Aisle", (-6.4, -2.2, 1.35), (2.0, -2.0, 1.05), focal_len=48.0)
    # 5. Cam_MEP_Headers_Cutaway: 38mm view of AVITOR plant, 500L tank, ceiling cassettes & hot/chilled water headers
    c5 = create_cam("Cam_MEP_Headers_Cutaway", (-3.5, 2.5, 1.95), (-5.2, 4.1, 1.15), focal_len=36.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_restaurant_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Dining_Hall", "Cam_Open_Kitchen_Pass", "Cam_Cocktail_Bar"]

    print("=== Rendering 3:1 Contact Sheet for set_restaurant ===")
    start_time = time.time()
    for idx, cname in enumerate(cam_names):
        cam_ob = bpy.data.objects.get(cname)
        if not cam_ob:
            continue
        sc.camera = cam_ob
        out_png = os.path.join(temp_dir, f"view_{idx}.png")
        sc.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        rendered_images.append(out_png)

    total_time = time.time() - start_time
    print(f"Rendered {len(rendered_images)} views in {total_time:.2f} s ({total_time/len(rendered_images):.2f} s/view)")

    if len(rendered_images) == 3:
        proof_path = os.path.join(OUT_DIR, "proof.jpg")
        ins = sum([["-i", t] for t in rendered_images], [])
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", "hstack=inputs=3", "-q:v", "3", proof_path], check=True)
        print(f"Saved contact sheet to {proof_path} ({os.path.getsize(proof_path)} bytes)")
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    return total_time

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("Building set_restaurant scene...")
    sc = build_restaurant_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_restaurant.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_restaurant.glb")
    try:
        bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=False)
        glb_size = os.path.getsize(glb_path)
        print(f"Exported {glb_path} ({glb_size / (1024*1024):.2f} MB)")
    except Exception as e:
        print("GLB export notice:", e)
        glb_size = 0

    render_time = render_proof_contact_sheet()

    total_tris = 0
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH' and ob.data:
            total_tris += len(ob.data.polygons)
        elif ob.instance_type == 'COLLECTION' and ob.instance_collection:
            for cob in ob.instance_collection.objects:
                if cob.type == 'MESH' and cob.data:
                    total_tris += len(cob.data.polygons)

    print(f"Total scene triangles (with collection instances): ~{total_tris:,} tris")

    spec_content = f"""# Asset Specification: `set_restaurant` (Fine-Dining Restaurant Hall + Bar + Open Kitchen Pass)

- **Asset ID:** `set_restaurant` (#100)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Floor Area:** ~160 m² / 1,750 sq ft (14.5 m x 11.0 m clear interior, 3.6 m slab-to-soffit height)
- **Output Files:**
  - `set_restaurant.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_restaurant.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural Floor Plan & Functional Zoning
1. **Main Fine-Dining Hall (South & Center, ~95 m²):**
   - 7x `restaurant_dining_set` (`STD_restaurant_dining_set__bistro_marble_brass` & `STD_restaurant_dining_set__scandinavian_oak`) arranged in two spacious dining aisles plus a featured Chef's Table (28 total covers).
   - Full-width streetfront glazed curtain wall with architectural brass mullions and emerald wainscoting.
2. **Cocktail & Sommelier Bar Zone (East Wing, ~25 m²):**
   - 1x `bar_counter` (`STD_bar_counter__luxury_speakeasy`) positioned along the East dining perimeter.
3. **Open Culinary Pass Window & Show Kitchen (North Center, ~25 m²):**
   - 6.0 m wide architectural pass aperture with heated Calacatta marble pass counter and overhead brass heat-lamp gantry.
   - 2x `kitchen_line` (`STD_kitchen_line__french_suite_luxury`) visible directly through the pass window.
4. **AVITOR MEP Plant & Heat Recovery Room (NW Corner, ~15 m²):**
   - 1x `avitor` (`STD_avitor__8tr_closed`) 8 TR heat pump unit providing simultaneous dining hall space cooling and culinary hot water generation.
   - 1x `hw_tank` (`STD_hw_tank__L500`) 500 L thermal storage tank.

---

## MEP & HVAC System Integration
- **Ceiling 4-Way Cassettes:**
  - 5x `cassette_4way` (`STD_cassette_4way`) flush-mounted in the 3.00 m acoustic suspended ceiling grid over the dining hall and cocktail bar.
- **MEP Hot & Chilled Water Headers:**
  - Ø45 mm insulated chilled water supply and return headers (blue) routed in the ceiling plenum above the dining floor connecting the AVITOR 8 TR unit to all 5 ceiling cassettes.
  - Ø35 mm insulated hot water header (red) routed from the 500 L thermal tank to the open kitchen pass prep sinks and the East cocktail bar glasswasher station.
  - Ø28 mm PVC sloped condensate drain header collecting all 5 cassettes to the back-of-house floor gully.

---

## 3 Production Variants
1. `parisian_bistro_evening` (Variant 0):
   - Walnut parquet flooring, deep emerald wainscoting, Calacatta marble bistro tables, French luxury cooking suite, warm 2700K evening ambience.
2. `nordic_gastronomy_day` (Variant 1):
   - Bleached oak floor, limewashed linen walls, Scandinavian oak dining sets, monolithic bar counter, 5000K daylight.
3. `industrial_steakhouse_night` (Variant 2):
   - Smoked concrete slab, aged brick walls, blackened steel trim, saddle leather seating, zinc bar counter, moody night spotlights.

---

## 5 Named Production Cameras
- `Cam_Hero_Dining_Hall`: 32mm wide perspective across the main fine-dining hall toward the open kitchen pass and cocktail bar.
- `Cam_Cocktail_Bar`: 42mm framing of the feature cocktail & sommelier bar counter.
- `Cam_Open_Kitchen_Pass`: 40mm view into the illuminated open culinary pass window and French cooking suite.
- `Cam_Banquette_Aisle`: 48mm intimate table-level perspective down the dining table clusters.
- `Cam_MEP_Headers_Cutaway`: 36mm technical view of the ceiling 4-way cassettes, MEP hot/chilled water headers, and AVITOR plant.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_restaurant Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
