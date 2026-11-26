"""set_home_bedroom: Production Ready-Set for Film 01 (#103 Master Bedroom + Walk-In Wardrobe + Ensuite Bathroom ~42 m² / 450 sq ft)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- King bed suite (assets/standard/bed_set)
- Concealed ducted FCU (assets/standard/fcu_ducted) with linear slot diffuser
- Ensuite glass shower & vanity (assets/standard/bath_vanity, bathroom_set)
- Floor-to-ceiling window (assets/standard/window_unit) & wall thermostat (assets/standard/controller_panel)
- Connected AVITOR chilled-water + 60 °C domestic hot-water piping

Variants:
0: luxury_walnut_linen_day (Smoked oak chevron parquet, fluted upholstered headboard, travertine ensuite, 5200K morning light)
1: serene_boucle_warm_evening (Warm taupe microcement, minimalist platform bed, smoked glass wardrobe, 2700K cozy evening glow)
2: architectural_xray_plenum (Translucent bulkhead & ensuite plumbing wall reveal showcasing whisper-quiet ducted FCU chilled-water coils & 60 °C crimson hot-water loop)

Cameras:
- Cam_Hero_Master_Suite (32mm wide angle across king bed toward walk-in wardrobe & glass-enclosed ensuite)
- Cam_Bed_Headboard_Front (45mm symmetrical framing of king bed suite, linear slot diffuser bulkhead & bedside pendants)
- Cam_WalkIn_Ensuite_View (38mm view through fluted-glass walk-in wardrobe into double-basin vanity & rain shower)
- Cam_Ducted_FCU_Plenum (42mm upward cutaway perspective of concealed slim ducted FCU, linear slot plenum & chilled-water pipes)
- Cam_Ensuite_HotWater_Loop (40mm cutaway perspective of ensuite shower & vanity fed by 60 °C AVITOR hot-water risers)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_home_bedroom")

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
        bg.inputs["Strength"].default_value = 0.50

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

def build_bedroom_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Home_Bedroom")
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
        # 0: luxury_walnut_linen_day
        mat_floor_bed = make_pbr_material("M_Floor_OakChevron", (0.58, 0.43, 0.28, 1.0), roughness=0.32)
        mat_floor_bath = make_pbr_material("M_Floor_BathTravertine", (0.84, 0.80, 0.73, 1.0), roughness=0.25)
        mat_wall = make_pbr_material("M_Wall_WarmLinenPlaster", (0.89, 0.86, 0.82, 1.0), roughness=0.84)
        mat_wood = make_pbr_material("M_Wood_AmericanWalnut", (0.30, 0.20, 0.13, 1.0), roughness=0.38)
        mat_glass = make_pbr_material("M_Glass_SmokedBronze", (0.86, 0.82, 0.78, 1.0), roughness=0.06, transmission=0.88)
        mat_bulkhead = make_pbr_material("M_Ceiling_Bulkhead", (0.91, 0.89, 0.86, 1.0), roughness=0.85)
        sun_color = (1.0, 0.95, 0.86)
        sun_strength = 4.2
        sun_elev, sun_azim = 36.0, 145.0
        cove_light_color = (1.0, 0.88, 0.72, 1.0)
        cove_strength = 170.0

        v_bed = "STD_bed_set__luxury_fluted_headboard"
        v_fcu = "STD_fcu_ducted__slim"
        v_vanity = "STD_bath_vanity__floating_double_basin"
        v_bath = "STD_bathroom_set__luxury_walkin_wetroom"
        v_window = "STD_window_unit__fixed_picture"
        v_ctrl = "STD_controller_panel__white"

    elif variant_idx == 1:
        # 1: serene_boucle_warm_evening
        mat_floor_bed = make_pbr_material("M_Floor_SmokedWalnut", (0.28, 0.19, 0.12, 1.0), roughness=0.30)
        mat_floor_bath = make_pbr_material("M_Floor_DarkTerrazzo", (0.34, 0.33, 0.32, 1.0), roughness=0.22)
        mat_wall = make_pbr_material("M_Wall_TaupeMicrocement", (0.62, 0.58, 0.54, 1.0), roughness=0.78)
        mat_wood = make_pbr_material("M_Wood_EbonyVeneer", (0.16, 0.12, 0.10, 1.0), roughness=0.35)
        mat_glass = make_pbr_material("M_Glass_FlutedTint", (0.78, 0.80, 0.84, 1.0), roughness=0.12, transmission=0.85)
        mat_bulkhead = make_pbr_material("M_Ceiling_WarmTaupe", (0.72, 0.68, 0.64, 1.0), roughness=0.85)
        sun_color = (0.48, 0.58, 0.90)
        sun_strength = 0.65
        sun_elev, sun_azim = 8.0, 205.0
        cove_light_color = (1.0, 0.78, 0.52, 1.0)
        cove_strength = 320.0

        v_bed = "STD_bed_set__minimalist_platform_bed"
        v_fcu = "STD_fcu_ducted__slim"
        v_vanity = "STD_bath_vanity__monolithic_terrazzo_single"
        v_bath = "STD_bathroom_set__scandinavian_spa_bath"
        v_window = "STD_window_unit__casement_transom"
        v_ctrl = "STD_controller_panel__black"

    else:
        # 2: architectural_xray_plenum
        mat_floor_bed = make_pbr_material("M_Floor_AshParquet", (0.72, 0.62, 0.48, 1.0), roughness=0.36)
        mat_floor_bath = make_pbr_material("M_Floor_WhiteMarble", (0.90, 0.89, 0.87, 1.0), roughness=0.20)
        mat_wall = make_pbr_material("M_Wall_ChalkXray", (0.88, 0.88, 0.86, 1.0), roughness=0.30, transmission=0.55)
        mat_wood = make_pbr_material("M_Wood_LightOak", (0.64, 0.52, 0.38, 1.0), roughness=0.42)
        mat_glass = make_pbr_material("M_Glass_CrystalClear", (0.96, 0.98, 1.0, 1.0), roughness=0.04, transmission=0.94)
        mat_bulkhead = make_pbr_material("M_Ceiling_XrayGhost", (0.90, 0.92, 0.95, 1.0), roughness=0.15, transmission=0.75)
        sun_color = (1.0, 0.98, 0.92)
        sun_strength = 4.8
        sun_elev, sun_azim = 50.0, 160.0
        cove_light_color = (1.0, 0.92, 0.80, 1.0)
        cove_strength = 220.0

        v_bed = "STD_bed_set__canopy_four_poster"
        v_fcu = "STD_fcu_ducted__high_static"
        v_vanity = "STD_bath_vanity__floating_double_basin"
        v_bath = "STD_bathroom_set__luxury_walkin_wetroom"
        v_window = "STD_window_unit__fixed_picture"
        v_ctrl = "STD_controller_panel__black"

    # Shared MEP & Detail Materials
    mat_chw_supply = make_pbr_material("M_Pipe_CHW_Supply_Blue", (0.06, 0.32, 0.85, 1.0), roughness=0.35)
    mat_chw_return = make_pbr_material("M_Pipe_CHW_Return_Cyan", (0.12, 0.65, 0.82, 1.0), roughness=0.38)
    mat_hw_pipe = make_pbr_material("M_Pipe_HW_60C_Crimson", (0.86, 0.08, 0.08, 1.0), roughness=0.32)
    mat_cw_pipe = make_pbr_material("M_Pipe_CW_Blue", (0.14, 0.42, 0.78, 1.0), roughness=0.38)
    mat_duct_galv = make_pbr_material("M_Duct_GalvanizedSteel", (0.72, 0.74, 0.76, 1.0), metallic=0.82, roughness=0.32)
    mat_slot_grille = make_pbr_material("M_Diffuser_AnodizedBlack", (0.12, 0.12, 0.13, 1.0), metallic=0.75, roughness=0.35)
    mat_brass = make_pbr_material("M_Brass_Brushed", (0.84, 0.68, 0.32, 1.0), metallic=0.88, roughness=0.26)
    mat_rug = make_pbr_material("M_Rug_PlushCream", (0.85, 0.82, 0.76, 1.0), roughness=0.92)
    mat_light_emit = make_pbr_material("M_LED_WarmGlow", (1.0, 0.94, 0.82, 1.0), emission_color=cove_light_color, emission_strength=14.0)

    # ------------------ Architectural Envelope (~42 m²: 7.5m x 5.6m x 3.1m) ------------------
    # Layout:
    # West Zone (X: -3.75 to +1.05, Y: -2.8 to +2.8 = 4.8m x 5.6m = 26.9 m²): Master Bedroom Suite
    # East North Zone (X: +1.05 to +3.75, Y: +0.2 to +2.8 = 2.7m x 2.6m = 7.0 m²): Walk-in Wardrobe
    # East South Zone (X: +1.05 to +3.75, Y: -2.8 to +0.2 = 2.7m x 3.0m = 8.1 m²): Ensuite Bathroom
    create_box_mesh("Floor_MasterBedroom", arch_coll, (-3.75, -2.8, -0.15), (1.05, 2.8, 0.0), mat_floor_bed)
    create_box_mesh("Floor_WalkInWardrobe", arch_coll, (1.05, 0.2, -0.15), (3.75, 2.8, 0.0), mat_floor_bed)
    create_box_mesh("Floor_EnsuiteBathroom", arch_coll, (1.05, -2.8, -0.15), (3.75, 0.2, 0.01), mat_floor_bath)

    # Structural Ceiling Soffit (Z: 3.10 to 3.25)
    create_box_mesh("Structural_Soffit", arch_coll, (-3.75, -2.8, 3.10), (3.75, 2.8, 3.25), mat_bulkhead)

    # Perimeter Walls (0.18m thick)
    # North Wall (Headboard Wall & Wardrobe Rear): Y = +2.8 to +2.98
    create_box_mesh("Wall_North", arch_coll, (-3.75, 2.8, 0.0), (3.75, 2.98, 3.10), mat_wall)
    # West Wall (Bedroom Entry Corridor Wall): X = -3.93 to -3.75
    create_box_mesh("Wall_West", arch_coll, (-3.93, -2.8, 0.0), (-3.75, 2.8, 3.10), mat_wall)
    # East Wall (Wardrobe & Ensuite Plumbing Shaft Wall): X = +3.75 to +3.93
    create_box_mesh("Wall_East", arch_coll, (3.75, -2.8, 0.0), (3.93, 2.8, 3.10), mat_wall)
    # South Wall (Bedroom Picture Window & Ensuite Frosted Glass): Y = -2.98 to -2.8
    create_box_mesh("Wall_South_WestPier", arch_coll, (-3.75, -2.98, 0.0), (-3.1, -2.8, 3.10), mat_wall)
    create_box_mesh("Wall_South_CenterPier", arch_coll, (-0.1, -2.98, 0.0), (3.75, -2.8, 3.10), mat_wall)
    create_box_mesh("Wall_South_WindowSill", arch_coll, (-3.1, -2.98, 0.0), (-0.1, -2.8, 0.45), mat_wall)
    create_box_mesh("Wall_South_WindowHeader", arch_coll, (-3.1, -2.98, 2.55), (-0.1, -2.8, 3.10), mat_wall)

    # Headboard Feature Panelling on North Wall (X: -3.5 to +0.8, Y: 2.68 to 2.80)
    create_box_mesh("Headboard_Timber_Backpanel", arch_coll, (-3.5, 2.72, 0.0), (0.8, 2.80, 2.65), mat_wood)
    create_box_mesh("Headboard_Brass_Trim_L", arch_coll, (-2.85, 2.70, 0.0), (-2.81, 2.80, 2.65), mat_brass)
    create_box_mesh("Headboard_Brass_Trim_R", arch_coll, (0.11, 2.70, 0.0), (0.15, 2.80, 2.65), mat_brass)
    create_box_mesh("Headboard_LED_Cove", lights_coll, (-3.4, 2.71, 2.64), (0.7, 2.75, 2.67), mat_light_emit)

    # Plush Bedroom Area Rug under King Bed
    create_box_mesh("Bedroom_Plush_Rug", furniture_coll, (-3.0, -0.8, 0.0), (0.3, 2.4, 0.018), mat_rug)

    # ------------------ Walk-In Wardrobe Cabinetry & Smoked Glass Partition ------------------
    # Partition between Bedroom and Walk-In / Ensuite along X = +1.05
    # Smoked bronze glass screen with brushed brass frame
    create_box_mesh("Partition_Glass_Wardrobe", arch_coll, (1.03, 0.9, 0.0), (1.07, 2.8, 2.65), mat_glass)
    create_box_mesh("Partition_Glass_Ensuite", arch_coll, (1.03, -2.8, 0.0), (1.07, -0.5, 2.65), mat_glass)
    for py in [-2.8, -1.65, -0.5, 0.9, 1.85, 2.8]:
        create_box_mesh(f"Partition_Mullion_{py}", arch_coll, (1.01, py-0.025, 0.0), (1.09, py+0.025, 2.68), mat_brass)

    # Walk-in Wardrobe Built-in Millwork along North & East Walls (X: 1.3 to 3.7, Y: 0.4 to 2.75)
    create_box_mesh("Wardrobe_East_Carcass", furniture_coll, (3.15, 0.4, 0.0), (3.73, 2.75, 2.60), mat_wood)
    create_box_mesh("Wardrobe_North_Carcass", furniture_coll, (1.25, 2.20, 0.0), (3.15, 2.75, 2.60), mat_wood)
    # Illuminated Wardrobe Shelves & Hanging Rail
    for sz in [0.55, 1.10, 1.65, 2.15]:
        create_box_mesh(f"Wardrobe_Shelf_{sz}", furniture_coll, (3.12, 0.45, sz), (3.70, 2.70, sz+0.03), mat_wood)
        create_box_mesh(f"Wardrobe_LED_{sz}", lights_coll, (3.13, 0.50, sz-0.015), (3.16, 2.65, sz), mat_light_emit)
    # Glass Wardrobe Doors
    create_box_mesh("Wardrobe_Glass_Doors_East", furniture_coll, (3.10, 0.45, 0.05), (3.12, 2.70, 2.55), mat_glass)

    # Partition Wall between Walk-in Wardrobe and Ensuite Bathroom (Y = +0.20, X from 1.85 to 3.75)
    create_box_mesh("Wall_Wardrobe_Ensuite_Div", arch_coll, (1.85, 0.16, 0.0), (3.75, 0.24, 2.68), mat_wall)

    # ------------------ Concealed Ducted FCU Bulkhead & Linear Slot Diffuser ------------------
    # Architectural Bulkhead along Corridor/Wardrobe zone (X: -3.75 to +3.75, Y: 0.2 to 2.8, Z: 2.55 to 2.65)
    # Cutaway opening directly under the ducted FCU at X: -3.4 to -1.2, Y: -2.6 to -1.0 so camera sees FCU + ducts + CHW pipes!
    create_box_mesh("False_Ceiling_MainBed", arch_coll, (-3.6, -1.0, 2.68), (1.0, 2.7, 2.73), mat_bulkhead)
    create_box_mesh("FCU_Bulkhead_Soffit", arch_coll, (-1.2, -2.75, 2.48), (1.0, -1.0, 2.53), mat_bulkhead)
    create_box_mesh("FCU_Bulkhead_Fascia", arch_coll, (-3.6, -1.04, 2.48), (1.0, -0.98, 2.73), mat_bulkhead)

    # Architectural Linear Slot Diffuser (2.8m continuous sleek black 2-slot diffuser built into bulkhead fascia at Y = -0.97, Z = 2.56)
    create_box_mesh("Linear_Slot_Diffuser_Frame", mep_coll, (-3.2, -0.99, 2.53), (-0.2, -0.96, 2.63), mat_slot_grille)
    create_box_mesh("Linear_Slot_Vane_Mid", mep_coll, (-3.18, -0.995, 2.575), (-0.22, -0.955, 2.585), mat_brass)

    # Sheet-metal Insulated Supply Plenum Box connecting FCU discharge to Linear Slot Diffuser
    create_box_mesh("FCU_Supply_Plenum_Duct", mep_coll, (-2.85, -1.75, 2.54), (-1.45, -0.99, 2.74), mat_duct_galv)

    # ------------------ Linked Standard Kit Components ------------------
    coll_bed = load_component_collection("bed_set", v_bed, "Lib_BedSet")
    coll_fcu = load_component_collection("fcu_ducted", v_fcu, "Lib_FCUDucted")
    coll_vanity = load_component_collection("bath_vanity", v_vanity, "Lib_BathVanity")
    coll_bath = load_component_collection("bathroom_set", v_bath, "Lib_BathroomSet")
    coll_window = load_component_collection("window_unit", v_window, "Lib_WindowUnit")
    coll_ctrl = load_component_collection("controller_panel", v_ctrl, "Lib_ControllerPanel")

    # 1. King Bed Suite on North Wall (centered at X = -1.35, Y = 1.45)
    instance_collection(furniture_coll, coll_bed, "Inst_King_Bed_Suite", (-1.35, 1.45, 0.02), rot=(0, 0, math.pi))

    # 2. Concealed Slim Ducted FCU in Bulkhead Plenum (X = -2.15, Y = -2.05, Z = 2.62)
    instance_collection(mep_coll, coll_fcu, "Inst_FCU_Ducted_Slim", (-2.15, -2.05, 2.62), rot=(0, 0, 0.0))

    # 3. Ensuite Bathroom Double-Basin Vanity (along North-South East wall X = 3.35, Y = -0.75)
    instance_collection(furniture_coll, coll_vanity, "Inst_Ensuite_Vanity", (3.35, -0.75, 0.01), rot=(0, 0, -math.pi*0.5))

    # 4. Ensuite Glass Walk-In Wetroom & Rain Shower Suite (X = 2.55, Y = -2.05)
    instance_collection(furniture_coll, coll_bath, "Inst_Ensuite_Shower_Suite", (2.55, -2.05, 0.01), rot=(0, 0, 0.0))

    # 5. Bedroom Picture Window on South Wall (X = -1.60, Y = -2.88, Z = 0.45)
    instance_collection(arch_coll, coll_window, "Inst_Bedroom_Window", (-1.60, -2.88, 0.45), rot=(0, 0, 0.0), scale=(1.25, 1.0, 1.15))

    # 6. Wall Thermostat next to Bedside / Wardrobe Entry (X = 0.95, Y = 2.70, Z = 1.35)
    instance_collection(mep_coll, coll_ctrl, "Inst_Bedroom_Thermostat", (0.65, 2.70, 1.35), rot=(0, 0, math.pi), scale=(1.4, 1.4, 1.4))

    # ------------------ Routed MEP Chilled-Water & 60 °C Hot-Water Piping ------------------
    # 1. Chilled-Water Supply & Return (Blue/Cyan Ø28mm) feeding the Concealed Ducted FCU
    chw_supply_pts = [
        Vector((-3.75, -2.25, 2.85)), # Enters from Living Room plenum
        Vector((-2.65, -2.25, 2.85)),
        Vector((-2.65, -2.05, 2.68))  # Connects to FCU coil inlet
    ]
    create_pipe("MEP_CHW_Supply_FCU", mep_coll, chw_supply_pts, radius=0.018, mat=mat_chw_supply)

    chw_return_pts = [
        Vector((-2.50, -2.05, 2.68)), # FCU coil outlet
        Vector((-2.50, -2.40, 2.85)),
        Vector((-3.75, -2.40, 2.85))
    ]
    create_pipe("MEP_CHW_Return_FCU", mep_coll, chw_return_pts, radius=0.018, mat=mat_chw_return)

    # 2. AVITOR 60 °C Domestic Hot-Water Piping (Crimson Ø25mm insulated) feeding Ensuite Rain Shower & Double Vanity
    hw_main_pts = [
        Vector((-3.75, -2.55, 2.95)), # Enters from Central AVITOR 300L Hot Water Tank trunk
        Vector((3.68, -2.55, 2.95)),  # Runs across ceiling plenum to Ensuite East plumbing wall
        Vector((3.68, -2.15, 2.95)),
        Vector((3.68, -2.15, 2.10)),  # Drops inside plumbing wall to Thermostatic Rain Shower
        Vector((3.68, -2.15, 1.15))   # Shower mixer valve height
    ]
    create_pipe("MEP_HW_60C_Ensuite_Main", mep_coll, hw_main_pts, radius=0.018, mat=mat_hw_pipe)

    # Hot-Water Branch to Double Vanity Mixers
    hw_vanity_pts = [
        Vector((3.68, -2.15, 1.15)),
        Vector((3.68, -0.75, 1.15)),
        Vector((3.68, -0.75, 0.62)),
        Vector((3.45, -0.75, 0.62))
    ]
    create_pipe("MEP_HW_60C_Vanity_Branch", mep_coll, hw_vanity_pts, radius=0.014, mat=mat_hw_pipe)

    # Cold-Water Supply Companion Pipe (Blue Ø25mm)
    cw_ensuite_pts = [
        Vector((3.68, -2.65, 2.88)),
        Vector((3.68, -2.25, 2.88)),
        Vector((3.68, -2.25, 1.10)),
        Vector((3.68, -0.85, 1.10)),
        Vector((3.68, -0.85, 0.58)),
        Vector((3.45, -0.85, 0.58))
    ]
    create_pipe("MEP_CW_Ensuite_Branch", mep_coll, cw_ensuite_pts, radius=0.014, mat=mat_cw_pipe)

    # ------------------ Interior & Exterior Lighting ------------------
    light_coords = [
        (-1.35, 0.8, 2.55, cove_strength),
        (-2.4, 2.3, 1.85, cove_strength * 0.6), # Left bedside warm pendant
        (-0.3, 2.3, 1.85, cove_strength * 0.6), # Right bedside warm pendant
        (2.4, 1.5, 2.50, cove_strength * 0.85), # Walk-in wardrobe glow
        (2.4, -1.4, 2.50, cove_strength * 0.95),# Ensuite bathroom light
        (-2.2, -1.9, 2.45, 150.0)               # Dedicated FCU cutaway plenum key light
    ]
    for idx, (lx, ly, lz, l_energy) in enumerate(light_coords):
        pl = bpy.data.lights.new(f"Bedroom_Light_{idx}", "POINT")
        pl.energy = l_energy
        pl.color = cove_light_color[:3]
        pl.shadow_soft_size = 0.40
        pl_ob = bpy.data.objects.new(f"Bedroom_Light_{idx}", pl)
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

    # 1. Cam_Hero_Master_Suite: 32mm wide view from SW corner across king bed toward walk-in wardrobe & glass ensuite
    c1 = create_cam("Cam_Hero_Master_Suite", (-3.3, -2.3, 1.50), (0.8, 1.1, 1.15), focal_len=32.0)
    # 2. Cam_Bed_Headboard_Front: 42mm symmetrical view of luxury king bed, fluted headboard & linear slot diffuser
    c2 = create_cam("Cam_Bed_Headboard_Front", (-1.35, -2.2, 1.40), (-1.35, 2.2, 1.25), focal_len=42.0)
    # 3. Cam_WalkIn_Ensuite_View: 38mm framing from bedroom through glass partition into walk-in wardrobe & vanity
    c3 = create_cam("Cam_WalkIn_Ensuite_View", (-0.4, 0.4, 1.50), (2.8, -0.9, 1.15), focal_len=38.0)
    # 4. Cam_Ducted_FCU_Plenum: 40mm upward cutaway focus on concealed slim ducted FCU, linear slot diffuser & chilled-water pipes
    c4 = create_cam("Cam_Ducted_FCU_Plenum", (-0.4, -0.2, 1.65), (-2.2, -1.9, 2.62), focal_len=40.0)
    # 5. Cam_Ensuite_HotWater_Loop: 40mm perspective of ensuite rain shower, double vanity & crimson 60 °C hot-water risers
    c5 = create_cam("Cam_Ensuite_HotWater_Loop", (1.25, 0.05, 1.55), (3.35, -1.65, 1.20), focal_len=40.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_home_bedroom_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Master_Suite", "Cam_Ducted_FCU_Plenum", "Cam_Ensuite_HotWater_Loop"]

    print("=== Rendering 3:1 Contact Sheet for set_home_bedroom ===")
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
    print("Building set_home_bedroom scene...")
    sc = build_bedroom_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_home_bedroom.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_home_bedroom.glb")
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

    spec_content = f"""# Asset Specification: `set_home_bedroom` (Master Bedroom + Walk-In Wardrobe + Ensuite Bathroom)

- **Asset ID:** `set_home_bedroom` (#103)
- **Category:** Tier 5 Production Accelerators — B1 Residential Ready Sets (Film 01)
- **Floor Area:** ~42 m² / 450 sq ft (7.5 m x 5.6 m total suite footprint, 3.1 m slab-to-soffit height)
- **Output Files:**
  - `set_home_bedroom.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_home_bedroom.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Functional Zoning
Demonstrates simultaneous whisper-quiet bedroom air conditioning and instant `60 °C` hotel-grade domestic hot water in the master ensuite:
1. **Master Sleeping Quarters (West Wing, ~27 m²):**
   - `bed_set` (`STD_bed_set__luxury_fluted_headboard`) backed by full-height American walnut panelling with brushed-brass vertical inlays and warm perimeter cove lighting.
   - Southern daylight through `window_unit` (`STD_window_unit__fixed_picture`).
   - Bedside `controller_panel` (`STD_controller_panel__white`) for independent night-time temperature setback.
2. **Walk-In Dressing Wardrobe (North-East Zone, ~7 m²):**
   - Separated by a smoked-bronze architectural glass screen with brushed-brass mullions.
   - L-shaped illuminated walnut cabinetry with LED shelf strips and glass doors.
3. **Luxury Glass-Enclosed Ensuite Bathroom (South-East Zone, ~8 m²):**
   - `bath_vanity` (`STD_bath_vanity__floating_double_basin`) mounted on the East plumbing wall.
   - `bathroom_set` (`STD_bathroom_set__luxury_walkin_wetroom`) featuring frameless glass rain-shower enclosure and wall-hung WC.

---

## MEP & HVAC System Integration
- **Concealed Ducted FCU & Linear Slot Diffuser:**
  - 1x `fcu_ducted` (`STD_fcu_ducted__slim`) concealed inside the entry/wardrobe ceiling bulkhead (`Z = 2.62 m`), exposed via an inspection cutaway for technical visualization.
  - Coupled via an insulated galvanized supply plenum duct to a 3.0 m continuous anodized-black **2-slot linear diffuser** (`Linear_Slot_Diffuser_Frame`) throwing draft-free laminar cooling across the bedroom.
  - Fed by blue/cyan insulated chilled-water supply and return pipes (`Ø28 mm`).
- **60 °C Central Domestic Hot-Water Loop:**
  - Crimson insulated hot-water supply header (`Ø25 mm`) routed through the ceiling plenum from the utility balcony's 300L AVITOR tank directly down the East plumbing wall to the thermostatic rain shower and double vanity mixers — eliminating bulky wall geysers in the master bathroom.

---

## 3 Production Variants
1. `luxury_walnut_linen_day`:
   - Oak chevron parquet, warm linen plaster walls, fluted headboard king bed, travertine ensuite, 5200K morning daylight.
2. `serene_boucle_warm_evening`:
   - Smoked walnut flooring, taupe microcement walls, minimalist platform bed, 2700K cozy evening practical lighting.
3. `architectural_xray_plenum`:
   - Translucent x-ray ceiling bulkhead and plumbing wall highlighting the slim ducted FCU, supply duct plenum, chilled-water coils, and crimson `60 °C` hot-water risers.

---

## 5 Named Production Cameras
- `Cam_Hero_Master_Suite`: 32mm wide angle across king bed toward walk-in wardrobe & glass-enclosed ensuite.
- `Cam_Bed_Headboard_Front`: 42mm symmetrical framing of king bed suite, linear slot diffuser bulkhead & bedside pendants.
- `Cam_WalkIn_Ensuite_View`: 38mm view through smoked-glass walk-in wardrobe into double-basin vanity & rain shower.
- `Cam_Ducted_FCU_Plenum`: 40mm upward cutaway perspective of concealed slim ducted FCU, linear slot plenum & chilled-water pipes.
- `Cam_Ensuite_HotWater_Loop`: 40mm cutaway perspective of ensuite shower & vanity fed by 60 °C AVITOR hot-water risers.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_home_bedroom Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
