"""set_home_kitchen: Production Ready-Set for Film 01 (#104 Modular Indian Kitchen + Utility Service Balcony ~28 m² / 300 sq ft)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- L-shaped + island modular kitchen counter (assets/standard/kitchen_counter)
- Tall appliance & pantry cabinetry
- Utility service balcony housing the AVITOR 5 TR unit (assets/standard/avitor) + 300L hot-water tank (assets/standard/hw_tank)
- 1-way ceiling cassette (assets/standard/cassette_1way) cooling the kitchen
- Sliding service balcony door (assets/standard/window_unit) & smart controller panel (assets/standard/controller_panel)
- Connected 60 °C hot-water piping directly to kitchen sink & house loop + chilled-water piping to cassette & house loop

Variants:
0: contemporary_quartz_sage_day (Calacatta quartz counter, matte sage & walnut modular cabinets, bright 5400K utility balcony daylight)
1: luxury_smoked_oak_evening (Nero Marquina dark stone island, smoked oak & brass cabinetry, warm 2700K under-cabinet & pendant lighting)
2: engineering_xray_utility_loop (Open-frame AVITOR 5TR unit & translucent plumbing chase revealing how waste heat from cooling generates free 60 °C hot water for the 300L tank & kitchen sink)

Cameras:
- Cam_Hero_Kitchen_Island (32mm wide angle across breakfast island & L-shaped modular counter toward utility balcony)
- Cam_Utility_Balcony_Plant (38mm technical view of AVITOR 5 TR unit + 300L hot-water tank on utility balcony)
- Cam_Cooking_Sink_Cassette (42mm eye-level framing of L-counter, sink mixer, overhead cabinets & 1-way ceiling cassette)
- Cam_Tall_Pantry_Appliances (45mm perspective of tall built-in oven/pantry bank & smart controller panel)
- Cam_Cutaway_MEP_HeatRecovery (40mm elevated cutaway showing AVITOR + 300L tank feeding 60 °C hot water to sink & chilled water to 1-way cassette)
"""

import os
import sys
import math
import time
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STANDARD_DIR = os.path.join(REPO_ROOT, "assets", "standard")
OUT_DIR = os.path.join(STANDARD_DIR, "set_home_kitchen")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.06, 0.07, 1.0)
        bg.inputs["Strength"].default_value = 0.55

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

    def get_descendants(o):
        res = [o]
        for c in o.children:
            res.extend(get_descendants(c))
        return res

    descendants = set(get_descendants(target_root))

    lib_coll = bpy.data.collections.new(target_collection_name)
    # Keep library collection unlinked from scene so only collection instances render

    target_root.location = Vector((0.0, 0.0, 0.0))

    for ob in descendants:
        lib_coll.objects.link(ob)

    for ob in dst.objects:
        if ob and ob not in descendants:
            bpy.data.objects.remove(ob, do_unlink=True)

    return lib_coll

def instance_collection(parent_coll, lib_coll, name, loc=(0,0,0), rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
    if not lib_coll:
        return None
    inst = bpy.data.objects.new(name, None)
    inst.instance_type = 'COLLECTION'
    inst.instance_collection = lib_coll
    inst.location = loc
    inst.rotation_euler = rot
    inst.scale = scale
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

def build_kitchen_scene(variant_idx=0):
    clear_scene()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"

    root_coll = bpy.data.collections.new("SET_Home_Kitchen")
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
        # 0: contemporary_quartz_sage_day
        mat_floor = make_pbr_material("M_Floor_PorcelainTerrazzo", (0.85, 0.83, 0.79, 1.0), roughness=0.22)
        mat_balcony_floor = make_pbr_material("M_Floor_UtilityGranite", (0.55, 0.54, 0.52, 1.0), roughness=0.45)
        mat_wall = make_pbr_material("M_Wall_WarmAlabaster", (0.92, 0.90, 0.87, 1.0), roughness=0.80)
        mat_backsplash = make_pbr_material("M_Tile_CalacattaSlab", (0.94, 0.93, 0.91, 1.0), roughness=0.14)
        mat_cab_tall = make_pbr_material("M_Cab_MatteSage", (0.48, 0.56, 0.50, 1.0), roughness=0.42)
        mat_cab_wood = make_pbr_material("M_Cab_NaturalWalnut", (0.38, 0.25, 0.16, 1.0), roughness=0.38)
        mat_ceiling = make_pbr_material("M_Ceiling_Gypsum", (0.93, 0.93, 0.91, 1.0), roughness=0.88)
        sun_color = (1.0, 0.96, 0.88)
        sun_strength = 4.6
        sun_elev, sun_azim = 38.0, 75.0 # Morning sun streaming in from East utility balcony
        cove_light_color = (1.0, 0.92, 0.78, 1.0)
        cove_strength = 180.0

        v_avitor = "STD_avitor__5tr_closed"
        v_tank = "STD_hw_tank__L300"
        v_ctrl = "STD_controller_panel__white"

    elif variant_idx == 1:
        # 1: luxury_smoked_oak_evening
        mat_floor = make_pbr_material("M_Floor_SmokedSlate", (0.30, 0.30, 0.31, 1.0), roughness=0.25)
        mat_balcony_floor = make_pbr_material("M_Floor_BasaltTile", (0.24, 0.24, 0.25, 1.0), roughness=0.50)
        mat_wall = make_pbr_material("M_Wall_WarmGreige", (0.68, 0.65, 0.60, 1.0), roughness=0.78)
        mat_backsplash = make_pbr_material("M_Tile_NeroMarquina", (0.14, 0.14, 0.15, 1.0), roughness=0.16)
        mat_cab_tall = make_pbr_material("M_Cab_CharcoalMatte", (0.20, 0.21, 0.22, 1.0), roughness=0.38)
        mat_cab_wood = make_pbr_material("M_Cab_SmokedOak", (0.26, 0.17, 0.11, 1.0), roughness=0.35)
        mat_ceiling = make_pbr_material("M_Ceiling_WarmCream", (0.85, 0.82, 0.78, 1.0), roughness=0.85)
        sun_color = (0.48, 0.60, 0.92)
        sun_strength = 0.75
        sun_elev, sun_azim = 10.0, 110.0
        cove_light_color = (1.0, 0.80, 0.54, 1.0)
        cove_strength = 330.0

        v_avitor = "STD_avitor__5tr_closed"
        v_tank = "STD_hw_tank__L300"
        v_ctrl = "STD_controller_panel__black"

    else:
        # 2: engineering_xray_utility_loop
        mat_floor = make_pbr_material("M_Floor_LightTravertine", (0.86, 0.83, 0.78, 1.0), roughness=0.28)
        mat_balcony_floor = make_pbr_material("M_Floor_TechConcrete", (0.65, 0.65, 0.64, 1.0), roughness=0.40)
        mat_wall = make_pbr_material("M_Wall_XrayTranslucent", (0.90, 0.91, 0.92, 1.0), roughness=0.25, transmission=0.60)
        mat_backsplash = make_pbr_material("M_Tile_XrayGlass", (0.88, 0.94, 0.98, 1.0), roughness=0.10, transmission=0.70)
        mat_cab_tall = make_pbr_material("M_Cab_LightAsh", (0.74, 0.64, 0.50, 1.0), roughness=0.42)
        mat_cab_wood = make_pbr_material("M_Cab_BleachedOak", (0.68, 0.56, 0.42, 1.0), roughness=0.40)
        mat_ceiling = make_pbr_material("M_Ceiling_XrayPlenum", (0.92, 0.94, 0.96, 1.0), roughness=0.20, transmission=0.72)
        sun_color = (1.0, 0.98, 0.92)
        sun_strength = 5.0
        sun_elev, sun_azim = 48.0, 85.0
        cove_light_color = (1.0, 0.92, 0.80, 1.0)
        cove_strength = 230.0

        v_avitor = "STD_avitor__5tr_open" # Open housing showing internal compressor & hydro-heat-recovery!
        v_tank = "STD_hw_tank__L300"
        v_ctrl = "STD_controller_panel__black"

    # Shared Materials
    mat_chw_supply = make_pbr_material("M_Pipe_CHW_Supply_Blue", (0.06, 0.32, 0.85, 1.0), roughness=0.35)
    mat_chw_return = make_pbr_material("M_Pipe_CHW_Return_Cyan", (0.12, 0.65, 0.82, 1.0), roughness=0.38)
    mat_hw_pipe = make_pbr_material("M_Pipe_HW_60C_Crimson", (0.86, 0.08, 0.08, 1.0), roughness=0.32)
    mat_cw_pipe = make_pbr_material("M_Pipe_CW_Mains_Blue", (0.15, 0.45, 0.78, 1.0), roughness=0.38)
    mat_stainless = make_pbr_material("M_Appliance_BrushedSS", (0.76, 0.78, 0.80, 1.0), metallic=0.90, roughness=0.24)
    mat_oven_glass = make_pbr_material("M_Appliance_BlackGlass", (0.04, 0.04, 0.05, 1.0), metallic=0.1, roughness=0.06)
    mat_glass_clear = make_pbr_material("M_Glass_Clear", (0.94, 0.98, 1.0, 1.0), roughness=0.04, transmission=0.92)
    mat_louver = make_pbr_material("M_Balcony_AlumLouver", (0.28, 0.29, 0.30, 1.0), metallic=0.80, roughness=0.35)
    mat_brass = make_pbr_material("M_Hardware_Brass", (0.85, 0.68, 0.30, 1.0), metallic=0.88, roughness=0.25)
    mat_light_emit = make_pbr_material("M_LED_Strip", (1.0, 0.94, 0.82, 1.0), emission_color=cove_light_color, emission_strength=15.0)

    # ------------------ Architectural Envelope (~28 m²: 6.4m x 4.4m x 3.1m) ------------------
    # Layout:
    # Main Modular Kitchen (West & Center: X from -3.2 to +1.4, Y from -2.2 to +2.2 = 4.6m x 4.4m = 20.2 m²)
    # Utility Service Balcony (East: X from +1.4 to +3.2, Y from -2.2 to +2.2 = 1.8m x 4.4m = 7.9 m²)
    create_box_mesh("Floor_ModularKitchen", arch_coll, (-3.2, -2.2, -0.15), (1.4, 2.2, 0.0), mat_floor)
    create_box_mesh("Floor_UtilityBalcony", arch_coll, (1.4, -2.2, -0.18), (3.2, 2.2, -0.02), mat_balcony_floor)
    create_box_mesh("Structural_Soffit", arch_coll, (-3.2, -2.2, 3.10), (3.2, 2.2, 3.25), mat_ceiling)

    # Perimeter Walls
    # North Wall (Main L-Counter & Backsplash Wall): Y = +2.2 to +2.38
    create_box_mesh("Wall_North", arch_coll, (-3.2, 2.2, 0.0), (3.2, 2.38, 3.10), mat_wall)
    # West Wall (L-Counter Return & Sink Wall): X = -3.38 to -3.2
    create_box_mesh("Wall_West", arch_coll, (-3.38, -2.2, 0.0), (-3.2, 2.2, 3.10), mat_wall)
    # South Wall (Tall Appliance & Pantry Bank + Dining Pass-through Portal): Y = -2.38 to -2.2
    create_box_mesh("Wall_South_Main", arch_coll, (-2.0, -2.38, 0.0), (3.2, -2.2, 3.10), mat_wall)
    create_box_mesh("Wall_South_PortalHeader", arch_coll, (-3.2, -2.38, 2.40), (-2.0, -2.2, 3.10), mat_wall)

    # Partition Wall between Kitchen and Utility Service Balcony at X = +1.40
    # Features wide sliding glass door opening (Y from -1.4 to +1.0) so AVITOR & 300L tank are clearly visible from kitchen!
    create_box_mesh("Wall_Utility_NorthPier", arch_coll, (1.32, 1.0, 0.0), (1.46, 2.2, 3.10), mat_wall)
    create_box_mesh("Wall_Utility_SouthPier", arch_coll, (1.32, -2.2, 0.0), (1.46, -1.4, 3.10), mat_wall)
    create_box_mesh("Wall_Utility_DoorHeader", arch_coll, (1.32, -1.4, 2.45), (1.46, 1.0, 3.10), mat_wall)

    # Utility Service Balcony Exterior Parapet & Architectural Weather Louvers (X = +3.15)
    create_box_mesh("Utility_Parapet_Wall", arch_coll, (3.12, -2.2, -0.02), (3.24, 2.2, 1.05), mat_wall)
    create_box_mesh("Utility_Parapet_Coping", arch_coll, (3.10, -2.2, 1.05), (3.26, 2.2, 1.10), mat_louver)
    for lz in [1.30, 1.55, 1.80, 2.05, 2.30, 2.55, 2.80]:
        create_box_mesh(f"Utility_Louver_{lz}", arch_coll, (3.14, -2.1, lz), (3.22, 2.1, lz+0.06), mat_louver)

    # ------------------ Backsplash, Overhead Cabinets & Tall Appliance Pantry Bank ------------------
    # Calacatta Quartz Full-Height Backsplash on North & West L-Counter Walls (Z: 0.85 to 1.48)
    create_box_mesh("Backsplash_North", arch_coll, (-3.19, 2.16, 0.85), (1.25, 2.20, 1.48), mat_backsplash)
    create_box_mesh("Backsplash_West", arch_coll, (-3.20, -1.1, 0.85), (-3.16, 2.16, 1.48), mat_backsplash)

    # Overhead Modular Wall Cabinets along North Wall (X: -2.5 to +1.2, Y: 1.82 to 2.19, Z: 1.48 to 2.35)
    create_box_mesh("Overhead_Cabinet_North", furniture_coll, (-2.5, 1.82, 1.48), (1.2, 2.19, 2.35), mat_cab_wood)
    create_box_mesh("UnderCabinet_LED_Strip", lights_coll, (-2.45, 1.90, 1.465), (1.15, 1.95, 1.48), mat_light_emit)

    # Tall Appliance & Pantry Cabinetry along South Wall (X: -1.85 to +1.25, Y: -2.19 to -1.52, Z: 0.0 to 2.40)
    # 1. Tall Pull-Out Larder Pantry (X: -1.85 to -1.15)
    create_box_mesh("Tall_Pantry_Unit", furniture_coll, (-1.85, -2.19, 0.0), (-1.15, -1.55, 2.40), mat_cab_tall)
    # 2. Tall Built-In Oven & Microwave Tower (X: -1.14 to -0.45)
    create_box_mesh("Tall_Oven_Tower", furniture_coll, (-1.14, -2.19, 0.0), (-0.45, -1.55, 2.40), mat_cab_tall)
    create_box_mesh("BuiltIn_Oven_Face", furniture_coll, (-1.10, -1.56, 0.75), (-0.49, -1.53, 1.32), mat_oven_glass)
    create_box_mesh("BuiltIn_Micro_Face", furniture_coll, (-1.10, -1.56, 1.38), (-0.49, -1.53, 1.78), mat_oven_glass)
    create_box_mesh("Oven_Handle_SS", furniture_coll, (-1.02, -1.51, 1.26), (-0.57, -1.49, 1.28), mat_stainless)
    # 3. Built-In French-Door Refrigerator Enclosure (X: -0.44 to +0.55)
    create_box_mesh("Tall_Fridge_Enclosure", furniture_coll, (-0.44, -2.19, 0.0), (0.55, -1.52, 2.40), mat_cab_tall)
    create_box_mesh("Fridge_Door_Left", furniture_coll, (-0.40, -1.53, 0.08), (0.04, -1.48, 2.05), mat_stainless)
    create_box_mesh("Fridge_Door_Right", furniture_coll, (0.06, -1.53, 0.08), (0.50, -1.48, 2.05), mat_stainless)
    # 4. Tall Broom & Utility Storage Cabinet (X: +0.56 to +1.25)
    create_box_mesh("Tall_Utility_Pantry", furniture_coll, (0.56, -2.19, 0.0), (1.25, -1.55, 2.40), mat_cab_tall)

    # Cutaway False Ceiling in Kitchen (Z = 2.72m) with open MEP strip along North/East so pipes & 1-way cassette are visible
    create_box_mesh("Kitchen_False_Ceiling", arch_coll, (-3.0, -2.0, 2.72), (1.2, 1.3, 2.77), mat_ceiling)
    create_box_mesh("Kitchen_Ceiling_Trim", arch_coll, (-3.0, 1.28, 2.71), (1.2, 1.32, 2.78), mat_brass)

    # Island Pendant Light over Breakfast Counter
    create_box_mesh("Island_Pendant_Bar", lights_coll, (-1.4, -0.15, 2.05), (0.2, -0.09, 2.10), mat_brass)
    create_box_mesh("Island_Pendant_Glow", lights_coll, (-1.38, -0.14, 2.02), (0.18, -0.10, 2.05), mat_light_emit)

    # ------------------ Linked Standard Kit Components ------------------
    coll_l_counter = load_component_collection("kitchen_counter", "STD_kitchen_counter__indian_l_modular_counter", "Lib_KitchenLCounter")
    coll_island = load_component_collection("kitchen_counter", "STD_kitchen_counter__island_breakfast_counter", "Lib_KitchenIsland")
    coll_avitor = load_component_collection("avitor", v_avitor, "Lib_Avitor5TR")
    coll_tank = load_component_collection("hw_tank", v_tank, "Lib_HWTank300L")
    coll_cass1 = load_component_collection("cassette_1way", "STD_cassette_1way", "Lib_Cassette1Way")
    coll_window = load_component_collection("window_unit", "STD_window_unit__sliding_2track", "Lib_UtilityDoor")
    coll_ctrl = load_component_collection("controller_panel", v_ctrl, "Lib_ControllerPanel")

    # 1. Indian L-Shaped Modular Kitchen Counter tucked into NW corner (X = -1.25, Y = 0.95)
    instance_collection(furniture_coll, coll_l_counter, "Inst_Kitchen_L_Counter", (-1.15, 0.85, 0.0), rot=(0, 0, 0.0))

    # 2. Central Island Breakfast Counter (X = -0.55, Y = -0.25)
    instance_collection(furniture_coll, coll_island, "Inst_Kitchen_Island_Counter", (-0.55, -0.25, 0.0), rot=(0, 0, 0.0))

    # 3. 1-Way Ceiling Cassette mounted in Kitchen False Ceiling (X = -0.60, Y = 0.85, Z = 2.72) throwing cool air over workspace
    instance_collection(mep_coll, coll_cass1, "Inst_Kitchen_Cassette_1Way", (-0.60, 0.85, 2.72), rot=(0, 0, math.pi))

    # 4. Sliding Glass Service Door to Utility Balcony (X = 1.39, Y = -0.20, Z = 0.0)
    instance_collection(arch_coll, coll_window, "Inst_Utility_Sliding_Door", (1.39, -0.20, 0.0), rot=(0, 0, math.pi*0.5), scale=(1.05, 1.0, 1.15))

    # 5. AVITOR 5 TR Heat Pump / Chiller Unit on Utility Service Balcony (X = 2.35, Y = -1.15, Z = 0.08)
    create_box_mesh("Pad_AVITOR_5TR", mep_coll, (1.85, -1.75, -0.02), (2.85, -0.55, 0.08), mat_balcony_floor)
    instance_collection(mep_coll, coll_avitor, "Inst_Utility_AVITOR_5TR", (2.35, -1.15, 0.08), rot=(0, 0, -math.pi*0.5))

    # 6. 300L Domestic Hot-Water Storage Tank on Utility Service Balcony (X = 2.35, Y = 1.25, Z = 0.08)
    create_box_mesh("Pad_HWTank_300L", mep_coll, (1.90, 0.80, -0.02), (2.80, 1.70, 0.08), mat_balcony_floor)
    instance_collection(mep_coll, coll_tank, "Inst_Utility_HWTank_300L", (2.35, 1.25, 0.08), rot=(0, 0, -math.pi*0.5))

    # 7. AVITOR Smart Controller Panel next to Tall Pantry / Portal (X = 1.28, Y = 1.45, Z = 1.42)
    instance_collection(mep_coll, coll_ctrl, "Inst_Kitchen_Controller", (1.31, 1.45, 1.42), rot=(0, 0, -math.pi*0.5), scale=(1.4, 1.4, 1.4))

    # ------------------ Routed MEP Piping: AVITOR -> 300L Tank -> 60 °C Kitchen Sink + Chilled-Water Loop ------------------
    # 1. Heat-Recovery Hot Water Charging Loop (Crimson Ø32mm): AVITOR Desuperheater/Condenser -> 300L Tank
    hr_charge_pts = [
        Vector((2.35, -0.65, 0.95)), # AVITOR heat recovery outlet
        Vector((2.75, -0.65, 0.95)),
        Vector((2.75, 1.25, 0.95)),
        Vector((2.45, 1.25, 1.15))   # 300L Tank heat-exchanger inlet
    ]
    create_pipe("MEP_HR_Charge_Avitor_To_Tank", mep_coll, hr_charge_pts, radius=0.020, mat=mat_hw_pipe)

    # 2. 60 °C Domestic Hot-Water Supply Header (Crimson Ø25mm):
    # Rises from 300L Tank top -> ceiling plenum -> drops directly to Kitchen Sink mixer AND continues to house bathrooms!
    hw_kitchen_pts = [
        Vector((2.35, 1.25, 1.65)),  # Top hot water outlet of 300L tank
        Vector((2.35, 1.25, 2.92)),  # Rise to ceiling plenum
        Vector((2.35, 1.95, 2.92)),
        Vector((-2.95, 1.95, 2.92)), # Run westward across open kitchen ceiling plenum
        Vector((-2.95, 0.45, 2.92)), # Above West L-counter sink bay
        Vector((-2.95, 0.45, 0.65))  # Drop directly to Kitchen Sink 60 °C hot water mixer tap!
    ]
    create_pipe("MEP_HW_60C_Tank_To_KitchenSink", mep_coll, hw_kitchen_pts, radius=0.018, mat=mat_hw_pipe)

    # Continuation branch of 60 °C Hot-Water Trunk to House Bathrooms (#103 Ensuite & #105 Bathroom)
    hw_house_trunk = [
        Vector((-2.95, 1.95, 2.92)),
        Vector((-3.35, 1.95, 2.92))
    ]
    create_pipe("MEP_HW_60C_House_Trunk", mep_coll, hw_house_trunk, radius=0.018, mat=mat_hw_pipe)

    # 3. Chilled-Water Supply & Return Loop (Blue/Cyan Ø32mm):
    # From AVITOR 5 TR unit -> rises to ceiling plenum -> feeds Kitchen 1-Way Cassette -> continues to Living/Bedroom!
    chw_supply_pts = [
        Vector((2.20, -0.70, 1.10)), # AVITOR chilled water supply port
        Vector((2.20, -0.70, 2.84)), # Rise to utility balcony soffit
        Vector((2.20, 1.65, 2.84)),
        Vector((-0.60, 1.65, 2.84)), # Enter kitchen ceiling plenum
        Vector((-3.35, 1.65, 2.84))  # Continue to Living Room (#102) & Bedroom (#103)
    ]
    create_pipe("MEP_CHW_Supply_Main", mep_coll, chw_supply_pts, radius=0.022, mat=mat_chw_supply)

    # Branch to Kitchen 1-Way Ceiling Cassette
    chw_cass_branch = [
        Vector((-0.60, 1.65, 2.84)),
        Vector((-0.60, 0.85, 2.84)),
        Vector((-0.60, 0.85, 2.75))
    ]
    create_pipe("MEP_CHW_Branch_KitchenCassette", mep_coll, chw_cass_branch, radius=0.015, mat=mat_chw_supply)

    # Chilled-Water Return Line (Cyan Ø32mm)
    chw_return_pts = [
        Vector((-3.35, 1.78, 2.84)),
        Vector((-0.45, 1.78, 2.84)),
        Vector((2.05, 1.78, 2.84)),
        Vector((2.05, -0.85, 2.84)),
        Vector((2.05, -0.85, 1.10))
    ]
    create_pipe("MEP_CHW_Return_Main", mep_coll, chw_return_pts, radius=0.022, mat=mat_chw_return)

    # Cold-Water Mains Feed to 300L Tank & Kitchen Sink (Blue Ø25mm)
    cw_feed_pts = [
        Vector((2.95, 1.60, 0.25)),
        Vector((2.50, 1.60, 0.25)),
        Vector((2.50, 1.60, 2.78)),
        Vector((-3.05, 1.60, 2.78)),
        Vector((-3.05, 0.35, 2.78)),
        Vector((-3.05, 0.35, 0.65))
    ]
    create_pipe("MEP_CW_Feed_Line", mep_coll, cw_feed_pts, radius=0.015, mat=mat_cw_pipe)

    # ------------------ Interior & Balcony Lighting ------------------
    light_coords = [
        (-0.55, -0.15, 1.95, cove_strength * 1.15), # Over Kitchen Island
        (-1.60, 0.85, 2.55, cove_strength * 0.95),  # Kitchen Prep Zone
        (-0.40, -1.10, 2.55, cove_strength * 0.85), # Tall Pantry & Appliance Zone
        (2.35, 0.0, 2.65, 220.0),                   # Utility Balcony Plant Key Light
        (-0.80, 1.75, 2.90, 150.0)                  # Plenum Pipe Highlight Light
    ]
    for idx, (lx, ly, lz, l_energy) in enumerate(light_coords):
        pl = bpy.data.lights.new(f"Kitchen_Light_{idx}", "POINT")
        pl.energy = l_energy
        pl.color = cove_light_color[:3]
        pl.shadow_soft_size = 0.40
        pl_ob = bpy.data.objects.new(f"Kitchen_Light_{idx}", pl)
        pl_ob.location = (lx, ly, lz)
        lights_coll.objects.link(pl_ob)

    sun_data = bpy.data.lights.new("Exterior_Sun", "SUN")
    sun_data.energy = sun_strength
    sun_data.color = sun_color
    sun_data.angle = math.radians(2.2)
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

    # 1. Cam_Hero_Kitchen_Island: 32mm wide angle from SW dining portal across island & L-counter toward utility balcony
    c1 = create_cam("Cam_Hero_Kitchen_Island", (-2.65, -1.85, 1.55), (0.65, 0.75, 1.20), focal_len=32.0)
    # 2. Cam_Utility_Balcony_Plant: 36mm framing of AVITOR 5 TR unit + 300L hot-water tank & insulated headers on utility balcony
    c2 = create_cam("Cam_Utility_Balcony_Plant", (0.55, -0.35, 1.50), (2.35, 0.15, 1.10), focal_len=36.0)
    # 3. Cam_Cooking_Sink_Cassette: 40mm view of L-shaped modular counter, sink mixer, overhead cabinets & 1-way cassette
    c3 = create_cam("Cam_Cooking_Sink_Cassette", (0.85, -1.05, 1.50), (-1.85, 1.15, 1.35), focal_len=40.0)
    # 4. Cam_Tall_Pantry_Appliances: 42mm view of tall built-in oven/fridge pantry bank & island counter
    c4 = create_cam("Cam_Tall_Pantry_Appliances", (-1.95, 1.55, 1.48), (-0.15, -1.65, 1.15), focal_len=42.0)
    # 5. Cam_Cutaway_MEP_HeatRecovery: 38mm elevated perspective showing 300L tank + AVITOR piping feeding kitchen sink & cassette
    c5 = create_cam("Cam_Cutaway_MEP_HeatRecovery", (-2.45, -1.55, 2.25), (1.45, 1.25, 1.85), focal_len=38.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_home_kitchen_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Kitchen_Island", "Cam_Utility_Balcony_Plant", "Cam_Cooking_Sink_Cassette"]

    print("=== Rendering 3:1 Contact Sheet for set_home_kitchen ===")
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
        import subprocess
        proof_path = os.path.join(OUT_DIR, "proof.jpg")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y",
            "-i", rendered_images[0], "-i", rendered_images[1], "-i", rendered_images[2],
            "-filter_complex", "[0:v]scale=720:720[a];[1:v]scale=720:720[b];[2:v]scale=720:720[c];[a][b][c]hstack=inputs=3",
            "-q:v", "3", proof_path
        ], check=True)
        print(f"Saved contact sheet to {proof_path} ({os.path.getsize(proof_path)} bytes)")

    return total_time

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("Building set_home_kitchen scene...")
    sc = build_kitchen_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_home_kitchen.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_home_kitchen.glb")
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

    spec_content = f"""# Asset Specification: `set_home_kitchen` (Modular Indian Kitchen + Utility Service Balcony)

- **Asset ID:** `set_home_kitchen` (#104)
- **Category:** Tier 5 Production Accelerators — B1 Residential Ready Sets (Film 01)
- **Floor Area:** ~28 m² / 300 sq ft (4.6 m x 4.4 m modular kitchen + 1.8 m x 4.4 m utility service balcony, 3.1 m slab-to-soffit height)
- **Output Files:**
  - `set_home_kitchen.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_home_kitchen.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Functional Zoning
Demonstrates a core residential breakthrough of the AVITOR platform: **air-conditioning the Indian kitchen** via a 1-way ceiling cassette while recovering rejected heat on the utility balcony to deliver `60 °C` grease-cutting hot water to the kitchen sink and entire apartment:
1. **Main Modular Kitchen & Breakfast Island (West/Center, ~20.2 m²):**
   - `kitchen_counter` (`STD_kitchen_counter__indian_l_modular_counter`) along the North and West walls with full-height Calacatta quartz backsplash, overhead walnut wall cabinets, and under-cabinet LED task lighting.
   - `kitchen_counter` (`STD_kitchen_counter__island_breakfast_counter`) in the center under a brushed-brass linear suspension pendant.
   - Full-height **Tall Appliance & Pantry Bank** along the South wall comprising a pull-out larder unit, built-in oven & microwave tower, flush stainless French-door refrigerator enclosure, and utility pantry.
2. **Utility Service Balcony (East Wing, ~7.9 m²):**
   - Separated from the kitchen by a `window_unit` (`STD_window_unit__sliding_2track`) glass service door for acoustic isolation and effortless visual inspection.
   - Ventilated exterior parapet with architectural weather louvers (`Utility_Louver_*`).
   - Houses the single outdoor `avitor` 5 TR unit (`STD_avitor__5tr_closed` / `5tr_open`) and the `hw_tank` 300L pressurized hot-water storage cylinder (`STD_hw_tank__L300`) on raised granite equipment pads.

---

## MEP & HVAC System Integration
- **Active Kitchen Cooling (1-Way Cassette):**
  - 1x `cassette_1way` (`STD_cassette_1way`) flush-mounted in the kitchen false ceiling (`Z = 2.72 m`), directing a cool laminar air curtain across the cooking and prep zone without disturbing hob flames.
  - Connected directly to the insulated blue/cyan chilled-water supply and return headers (`Ø32 mm`) from the AVITOR 5 TR unit.
- **60 °C Heat-Recovery Hot Water to Kitchen Sink & House Loop:**
  - Insulated crimson charging loop (`MEP_HR_Charge_Avitor_To_Tank`) transfers recovered heat from the AVITOR 5 TR unit into the `300L` storage tank.
  - Insulated crimson `60 °C` supply line (`MEP_HW_60C_Tank_To_KitchenSink`, `Ø25 mm`) runs through the ceiling plenum, dropping directly to the kitchen sink mixer tap for instant grease removal while continuing westward (`MEP_HW_60C_House_Trunk`) to feed all residential bathrooms.

---

## 3 Production Variants
1. `contemporary_quartz_sage_day`:
   - Porcelain terrazzo floor, Calacatta quartz backsplash, matte sage tall pantry & natural walnut overhead cabinets, bright 5400K morning sunlight through utility louvers.
2. `luxury_smoked_oak_evening`:
   - Smoked slate floor, Nero Marquina dark marble backsplash, charcoal & smoked oak cabinetry, warm 2700K evening island pendant and under-cabinet glow.
3. `engineering_xray_utility_loop`:
   - Translucent x-ray ceiling plenum & backsplash paired with open-chassis `STD_avitor__5tr_open` to showcase the internal compressor, heat-recovery hydro-loop, 300L tank, and sink/cassette pipe routing.

---

## 5 Named Production Cameras
- `Cam_Hero_Kitchen_Island`: 32mm wide angle across breakfast island & L-shaped modular counter toward utility balcony.
- `Cam_Utility_Balcony_Plant`: 36mm technical view of AVITOR 5 TR unit + 300L hot-water tank on utility balcony.
- `Cam_Cooking_Sink_Cassette`: 40mm eye-level framing of L-counter, sink mixer, overhead cabinets & 1-way ceiling cassette.
- `Cam_Tall_Pantry_Appliances`: 42mm perspective of tall built-in oven/pantry bank & island counter.
- `Cam_Cutaway_MEP_HeatRecovery`: 38mm elevated cutaway showing AVITOR + 300L tank feeding 60 °C hot water to sink & chilled water to 1-way cassette.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_home_kitchen Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
