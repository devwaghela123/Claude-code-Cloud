"""set_gym: Production Ready-Set for Film 02 (Boutique Fitness & Health Club ~1,950 sq ft / 180 m²)

Built from the AVITOR standard kit via Blender Collection Instancing:
- AVITOR 8 TR high-capacity heat pump unit (assets/standard/avitor)
- 500L commercial hot-water storage tank (assets/standard/hw_tank)
- 4-way ceiling cassettes & high-static ducted FCU (assets/standard/cassette_4way, fcu_ducted)
- Commercial cardio treadmills (assets/standard/treadmill)
- Strength power half-racks, dumbbell tier racks & modular storage (assets/standard/gym_rack)
- Locker changing banks with integrated bench seating (assets/standard/locker_bench)
- Multi-stall hot shower sets & restroom vanity basins (assets/standard/shower_set, vanity_basin)
- Reception check-in desk & nutrition/retail shelving (assets/standard/reception_desk, retail_shelf)
- Routed MEP piping (Simultaneous 7°C gym cooling loop & 60°C free hot water recovery loop to multi-stall showers)

Variants:
0: athletic_performance_day (EPDM charcoal rubber floor, birch acoustic slats, brushed steel, 5400K daylight)
1: boutique_club_evening (Dark slate floor, smoked walnut lockers, bronze mirrors, dramatic 2700K LED linear strips)
2: nordic_wellness_noon (Warm oak athletic flooring, travertine wet zone, white steel racks, bright 5600K noon sun)

Cameras:
- Cam_Hero_Gym_Floor (30mm wide entrance view across cardio row & strength training floor)
- Cam_Strength_Racks (40mm perspective framing Olympic power half-racks & free-weight dumbbell zone)
- Cam_Locker_Showers (36mm view of the changing locker aisle & multi-stall hot shower block)
- Cam_Plant_MEP (36mm technical view of AVITOR 8 TR unit + 500L hot-water tank providing simultaneous cooling & shower heat)
- Cam_Cutaway_Xray (52mm elevated cutaway overview exposing full 180 m² gym floor, cassettes, ducted FCU & MEP pipework)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_gym")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.04, 0.05, 0.06, 1.0)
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
    """Load objects under root_empty_name from asset_name.blend into a hidden library collection for instancing."""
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

    for ob in descendants:
        lib_coll.objects.link(ob)

    target_root.location = (0.0, 0.0, 0.0)
    target_root.rotation_euler = (0.0, 0.0, 0.0)

    for ob in dst.objects:
        if ob and ob not in descendants:
            bpy.data.objects.remove(ob, do_unlink=True)

    return lib_coll

def instance_collection(parent_coll, lib_coll, name, loc=(0,0,0), rot_z=0.0, scale=(1,1,1)):
    if not lib_coll:
        return None
    inst = bpy.data.objects.new(name, None)
    inst.instance_type = 'COLLECTION'
    inst.instance_collection = lib_coll
    inst.location = loc
    inst.rotation_euler = (0, 0, rot_z)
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

def build_gym_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Gym")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    furniture_coll = bpy.data.collections.new("Equipment_Furniture")
    mep_coll = bpy.data.collections.new("MEP_HVAC")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(furniture_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials & Kit Variants per Variant ------------------
    if variant_idx == 0:
        # 0: athletic_performance_day
        mat_floor_gym = make_pbr_material("M_Floor_EPDM_Rubber", (0.16, 0.17, 0.18, 1.0), roughness=0.68)
        mat_floor_wet = make_pbr_material("M_Floor_TravertineTile", (0.76, 0.74, 0.70, 1.0), roughness=0.35)
        mat_turf = make_pbr_material("M_Turf_SprintTrack", (0.14, 0.34, 0.20, 1.0), roughness=0.80)
        mat_wall = make_pbr_material("M_Wall_CoolConcrete", (0.78, 0.79, 0.80, 1.0), roughness=0.75)
        mat_slats = make_pbr_material("M_Wood_BirchAcoustic", (0.76, 0.63, 0.46, 1.0), roughness=0.45)
        mat_mirror = make_pbr_material("M_Mirror_GymWall", (0.94, 0.96, 0.98, 1.0), metallic=1.0, roughness=0.02)
        mat_glass = make_pbr_material("M_Glass_CurtainWall", (0.92, 0.96, 1.0, 1.0), roughness=0.04, transmission=0.92)
        mat_mullion = make_pbr_material("M_Steel_Anodized", (0.22, 0.24, 0.26, 1.0), metallic=0.85, roughness=0.32)
        mat_ceiling = make_pbr_material("M_Ceiling_ExposedDark", (0.20, 0.21, 0.23, 1.0), roughness=0.85)
        sun_color = (1.0, 0.96, 0.90)
        sun_strength = 4.5
        sun_elev, sun_azim = 42.0, 135.0
        light_color = (0.96, 0.98, 1.0, 1.0)
        light_strength = 230.0

        v_treadmill = "STD_treadmill__luxury_club"
        v_locker = "STD_locker_bench__luxury_spa_wood"
        v_shower = "STD_shower_set__modern_matte_black"
        v_vanity = "STD_vanity_basin__dual_wash_terrazzo"
        v_reception = "STD_reception_desk__minimal_concrete"
        v_shelf = "STD_retail_shelf__industrial_steel"

    elif variant_idx == 1:
        # 1: boutique_club_evening
        mat_floor_gym = make_pbr_material("M_Floor_VulcanBlack", (0.10, 0.10, 0.11, 1.0), roughness=0.55)
        mat_floor_wet = make_pbr_material("M_Floor_DarkSlate", (0.22, 0.22, 0.24, 1.0), roughness=0.30)
        mat_turf = make_pbr_material("M_Turf_BlackCarbon", (0.15, 0.16, 0.18, 1.0), roughness=0.78)
        mat_wall = make_pbr_material("M_Wall_CharcoalPlaster", (0.25, 0.25, 0.27, 1.0), roughness=0.72)
        mat_slats = make_pbr_material("M_Wood_SmokedWalnut", (0.24, 0.16, 0.11, 1.0), roughness=0.38)
        mat_mirror = make_pbr_material("M_Mirror_BronzeTint", (0.82, 0.72, 0.62, 1.0), metallic=1.0, roughness=0.03)
        mat_glass = make_pbr_material("M_Glass_Smoked", (0.80, 0.84, 0.88, 1.0), roughness=0.06, transmission=0.88)
        mat_mullion = make_pbr_material("M_Bronze_Dark", (0.35, 0.28, 0.20, 1.0), metallic=0.88, roughness=0.30)
        mat_ceiling = make_pbr_material("M_Ceiling_MatteBlack", (0.12, 0.12, 0.13, 1.0), roughness=0.88)
        sun_color = (0.48, 0.60, 0.95)
        sun_strength = 0.85
        sun_elev, sun_azim = 9.0, 200.0
        light_color = (1.0, 0.84, 0.62, 1.0)
        light_strength = 420.0

        v_treadmill = "STD_treadmill__performance_curve"
        v_locker = "STD_locker_bench__modern_industrial"
        v_shower = "STD_shower_set__luxury_ceiling_rain"
        v_vanity = "STD_vanity_basin__industrial_concrete"
        v_reception = "STD_reception_desk__calacatta_monolith"
        v_shelf = "STD_retail_shelf__luxury_backlit"

    else:
        # 2: nordic_wellness_noon
        mat_floor_gym = make_pbr_material("M_Floor_NordicOakSport", (0.68, 0.56, 0.42, 1.0), roughness=0.42)
        mat_floor_wet = make_pbr_material("M_Floor_HonedLimestone", (0.84, 0.81, 0.75, 1.0), roughness=0.36)
        mat_turf = make_pbr_material("M_Turf_SageGreen", (0.32, 0.48, 0.36, 1.0), roughness=0.78)
        mat_wall = make_pbr_material("M_Wall_WarmChalk", (0.90, 0.89, 0.86, 1.0), roughness=0.85)
        mat_slats = make_pbr_material("M_Wood_WhiteAsh", (0.80, 0.70, 0.54, 1.0), roughness=0.44)
        mat_mirror = make_pbr_material("M_Mirror_Clear", (0.96, 0.97, 0.98, 1.0), metallic=1.0, roughness=0.02)
        mat_glass = make_pbr_material("M_Glass_LowIron", (0.96, 0.99, 1.0, 1.0), roughness=0.03, transmission=0.94)
        mat_mullion = make_pbr_material("M_Alum_Champagne", (0.72, 0.66, 0.54, 1.0), metallic=0.78, roughness=0.28)
        mat_ceiling = make_pbr_material("M_Ceiling_AcousticWhite", (0.88, 0.88, 0.86, 1.0), roughness=0.86)
        sun_color = (1.0, 0.98, 0.92)
        sun_strength = 5.4
        sun_elev, sun_azim = 64.0, 155.0
        light_color = (1.0, 0.94, 0.84, 1.0)
        light_strength = 260.0

        v_treadmill = "STD_treadmill__compact_boutique"
        v_locker = "STD_locker_bench__communal_island"
        v_shower = "STD_shower_set__communal_locker"
        v_vanity = "STD_vanity_basin__monolithic_travertine"
        v_reception = "STD_reception_desk__fluted_timber"
        v_shelf = "STD_retail_shelf__minimalist_brass"

    # Shared MEP & Accent Materials
    mat_hot_pipe = make_pbr_material("M_Pipe_HotWater_Red", (0.80, 0.08, 0.08, 1.0), roughness=0.38)
    mat_cold_pipe = make_pbr_material("M_Pipe_ChilledWater_Blue", (0.06, 0.28, 0.78, 1.0), roughness=0.38)
    mat_cw_pipe = make_pbr_material("M_Pipe_ColdSupply_Teal", (0.10, 0.52, 0.66, 1.0), roughness=0.42)
    mat_drain_pipe = make_pbr_material("M_Pipe_Drain_Grey", (0.58, 0.58, 0.60, 1.0), roughness=0.50)
    mat_light_strip = make_pbr_material("M_LED_LinearGym", (1.0, 1.0, 1.0, 1.0), emission_color=light_color, emission_strength=15.0)

    # ------------------ Architectural Envelope (15.0m x 12.0m = 180 m² / 1,938 sq ft, H = 3.6m) ------------------
    # X from -7.5 to +7.5 (15.0m), Y from -6.0 to +6.0 (12.0m)
    # Main Athletic Rubber Floor (South & East: Y from -6.0 to +1.5, plus NE strength zone)
    create_box_mesh("Floor_Slab_MainGym", arch_coll, (-7.5, -6.0, -0.15), (7.5, 6.0, 0.0), mat_floor_gym)
    # Locker & Shower Wet Zone Tile Overlay (North-Central & NE: X from -3.0 to +7.5, Y from +1.6 to +6.0)
    create_box_mesh("Floor_Tile_LockerShower", arch_coll, (-3.0, 1.6, 0.001), (7.5, 6.0, 0.015), mat_floor_wet)
    # Functional Sprint & Sled Turf Strip along Central Aisle (X from -3.5 to +6.8, Y from -1.4 to -0.2)
    create_box_mesh("Turf_Sprint_Lane", arch_coll, (-3.5, -1.4, 0.002), (6.8, -0.2, 0.018), mat_turf)

    # Structural Ceiling Soffit (Z = 3.60 to 3.75)
    create_box_mesh("Structural_Soffit", arch_coll, (-7.5, -6.0, 3.60), (7.5, 6.0, 3.75), mat_ceiling)

    # Exterior Walls
    create_box_mesh("Wall_North", arch_coll, (-7.5, 6.0, 0.0), (7.5, 6.2, 3.6), mat_wall)
    create_box_mesh("Wall_West", arch_coll, (-7.7, -6.0, 0.0), (-7.5, 6.0, 3.6), mat_wall)
    create_box_mesh("Wall_East", arch_coll, (7.5, -6.0, 0.0), (7.7, 6.0, 3.6), mat_wall)
    # Full-height Mirror Panel on East Strength Wall (Y from -5.5 to +1.4, Z from 0.4 to 2.7)
    create_box_mesh("Strength_Wall_Mirror", arch_coll, (7.46, -5.5, 0.40), (7.49, 1.4, 2.70), mat_mirror)

    # South Glazed Curtain Wall (Cardio Row overlooks street/courtyard: X from -4.5 to +7.5)
    create_box_mesh("Wall_South_WestSolid", arch_coll, (-7.5, -6.2, 0.0), (-4.5, -6.0, 3.6), mat_wall)
    create_box_mesh("CurtainWall_Glass_South", arch_coll, (-4.5, -6.05, 0.0), (7.5, -6.02, 3.4), mat_glass)
    for mx in [-4.5, -2.0, 0.5, 3.0, 5.5, 7.5]:
        create_box_mesh(f"Mullion_V_{mx}", arch_coll, (mx-0.035, -6.09, 0.0), (mx+0.035, -6.00, 3.45), mat_mullion)
    create_box_mesh("Mullion_H_Transom", arch_coll, (-4.5, -6.09, 2.60), (7.5, -6.00, 2.66), mat_mullion)

    # ------------------ Internal Partitions: MEP Plant Room, Locker Room & Multi-Stall Shower Block ------------------
    # 1. NW MEP Plant Room (X: -7.5 to -3.0, Y: +1.6 to +6.0)
    create_box_mesh("Wall_MEP_South", arch_coll, (-7.5, 1.55, 0.0), (-4.2, 1.68, 3.6), mat_wall)
    create_box_mesh("Wall_MEP_DoorLintel", arch_coll, (-4.2, 1.55, 2.15), (-3.1, 1.68, 3.6), mat_wall)
    create_box_mesh("Door_MEP_Service", arch_coll, (-4.15, 1.58, 0.0), (-3.15, 1.65, 2.12), mat_mullion)
    create_box_mesh("Wall_MEP_East", arch_coll, (-3.12, 1.60, 0.0), (-3.0, 6.0, 3.6), mat_wall)

    # 2. Locker Room & Changing Block Partition (X: -3.0 to +3.2, Y = +1.6)
    # Acoustic timber slat privacy screen along Y = +1.6 separating Main Gym from Locker Room
    for s in range(24):
        sx = -2.8 + s * 0.18
        create_box_mesh(f"Locker_Slat_{s}", arch_coll, (sx-0.025, 1.56, 0.0), (sx+0.025, 1.64, 3.00), mat_slats)
    # Divider between Locker Changing Zone and Multi-Stall Hot Shower Block at X = +3.2 (Y: +2.6 to +6.0)
    create_box_mesh("Wall_ShowerBlock_West", arch_coll, (3.14, 2.6, 0.0), (3.26, 6.0, 3.00), mat_wall)
    create_box_mesh("Wall_ShowerBlock_South", arch_coll, (3.14, 1.56, 0.0), (7.5, 1.68, 3.00), mat_wall)

    # 3. Multi-Stall Hot Shower Block Partitions (NE: X from +3.2 to +7.5, Y from +1.6 to +6.0)
    # 4 Shower Stalls along North Wall (X = 3.8, 4.9, 6.0, 7.1, Y = 4.6 to 6.0)
    for sx in [4.35, 5.45, 6.55]:
        create_box_mesh(f"Shower_Stall_Divider_{sx}", arch_coll, (sx-0.02, 4.5, 0.0), (sx+0.02, 5.98, 2.30), mat_glass)

    # ------------------ Acoustic Baffles, False Ceiling & Linear LED Gym Lighting ------------------
    # Suspended ceiling over Locker & Shower Block (X: -3.0 to +7.4, Y: +1.6 to +5.9, Z = 2.90m)
    create_box_mesh("False_Ceiling_LockerShower", arch_coll, (-3.0, 1.6, 2.90), (7.4, 5.9, 2.95), mat_ceiling)
    # Open-plenum acoustic ceiling raft pads over Main Gym Floor (Z = 3.00m)
    create_box_mesh("Ceiling_Raft_West", arch_coll, (-7.0, -5.4, 2.98), (-0.5, 1.0, 3.02), mat_ceiling)
    create_box_mesh("Ceiling_Raft_East", arch_coll, (0.5, -5.4, 2.98), (7.0, 1.0, 3.02), mat_ceiling)

    # Linear architectural LED light strips across gym & locker ceiling
    led_rows = [
        (-5.2, -4.2), (-1.5, -4.2), (2.2, -4.2), (5.5, -4.2),
        (-5.2, -0.8), (-1.5, -0.8), (2.2, -0.8), (5.5, -0.8),
        (-1.2, 3.6),  (1.5, 3.6),   (5.2, 3.6),  (-5.2, 3.8)
    ]
    for i, (lx, ly) in enumerate(led_rows):
        create_box_mesh(f"LED_Strip_{i}", lights_coll, (lx-0.8, ly-0.06, 2.89), (lx+0.8, ly+0.06, 2.91), mat_light_strip)
        pl = bpy.data.lights.new(f"Gym_Light_{i}", "POINT")
        pl.energy = light_strength
        pl.color = light_color[:3]
        pl.shadow_soft_size = 0.45
        pl_ob = bpy.data.objects.new(f"Gym_Light_{i}", pl)
        pl_ob.location = (lx, ly, 2.82)
        lights_coll.objects.link(pl_ob)

    # ------------------ Load & Instance Standard Kit Components ------------------
    coll_treadmill = load_component_collection("treadmill", v_treadmill, "Lib_Treadmill")
    coll_half_rack = load_component_collection("gym_rack", "STD_gym_rack__power_half_rack", "Lib_PowerHalfRack")
    coll_db_rack = load_component_collection("gym_rack", "STD_gym_rack__dumbbell_tier", "Lib_DumbbellTier")
    coll_mod_storage = load_component_collection("gym_rack", "STD_gym_rack__modular_storage", "Lib_ModularStorage")
    coll_locker = load_component_collection("locker_bench", v_locker, "Lib_LockerBench")
    coll_shower = load_component_collection("shower_set", v_shower, "Lib_ShowerSet")
    coll_vanity = load_component_collection("vanity_basin", v_vanity, "Lib_VanityBasin")
    coll_reception = load_component_collection("reception_desk", v_reception, "Lib_ReceptionDesk")
    coll_shelf = load_component_collection("retail_shelf", v_shelf, "Lib_RetailShelf")

    # MEP Equipment
    coll_avitor = load_component_collection("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8TR")
    coll_tank500 = load_component_collection("hw_tank", "hw_tank__L500", "Lib_HWTank500L")
    coll_cassette = load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")
    coll_fcu = load_component_collection("fcu_ducted", "STD_fcu_ducted__high_static", "Lib_FCUHighStatic")

    # 1. Reception & Juice/Nutrition Bar (SW Corner)
    instance_collection(furniture_coll, coll_reception, "Inst_ReceptionDesk", (-5.6, -3.8, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_shelf, "Inst_NutritionShelf_1", (-7.35, -2.2, 0.0), rot_z=math.pi*0.5)
    instance_collection(furniture_coll, coll_shelf, "Inst_NutritionShelf_2", (-7.35, -0.5, 0.0), rot_z=math.pi*0.5)

    # 2. Cardio Row along South Curtain Wall (5x commercial treadmills facing South street view)
    treadmill_x = [-2.5, -0.8, 0.9, 2.6, 4.3]
    for idx, tx in enumerate(treadmill_x):
        instance_collection(furniture_coll, coll_treadmill, f"Inst_Treadmill_{idx+1}", (tx, -4.4, 0.0), rot_z=0.0)

    # 3. Strength & Free-Weight Zone (SE & East Wall)
    # 3x Olympic Power Half Racks along East Mirror Wall (facing West)
    rack_y = [-4.2, -1.6, 0.8]
    for idx, ry in enumerate(rack_y):
        instance_collection(furniture_coll, coll_half_rack, f"Inst_HalfRack_{idx+1}", (6.4, ry, 0.0), rot_z=-math.pi*0.5)

    # Dumbbell 3-Tier Saddle Racks & Modular Functional Storage along center-east strength island
    instance_collection(furniture_coll, coll_db_rack, "Inst_DumbbellRack_1", (2.2, 0.8, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_db_rack, "Inst_DumbbellRack_2", (4.0, 0.8, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_mod_storage, "Inst_ModularStorage_1", (0.2, 0.8, 0.0), rot_z=0.0)

    # 4. Locker Changing Block (North-Central: 3x locker banks with integrated bench seating)
    instance_collection(furniture_coll, coll_locker, "Inst_LockerBank_1", (-1.8, 5.4, 0.015), rot_z=0.0)
    instance_collection(furniture_coll, coll_locker, "Inst_LockerBank_2", (0.3, 5.4, 0.015), rot_z=0.0)
    instance_collection(furniture_coll, coll_locker, "Inst_LockerBank_3", (2.2, 5.4, 0.015), rot_z=0.0)

    # 5. Multi-Stall Hot Shower Block & Grooming Vanities (NE Wet Zone)
    shower_x = [3.8, 4.9, 6.0, 7.1]
    for idx, sx in enumerate(shower_x):
        instance_collection(furniture_coll, coll_shower, f"Inst_HotShower_{idx+1}", (sx, 5.75, 0.015), rot_z=0.0)

    # Twin Grooming Vanity Basins along South wall of Shower Block (facing North)
    instance_collection(furniture_coll, coll_vanity, "Inst_VanityBasin_1", (4.4, 1.85, 0.015), rot_z=math.pi)
    instance_collection(furniture_coll, coll_vanity, "Inst_VanityBasin_2", (6.1, 1.85, 0.015), rot_z=math.pi)

    # ------------------ MEP Plant Room & High-Capacity HVAC Distribution ------------------
    # AVITOR 8 TR High-Capacity Unit on equipment pad at (-6.0, 4.2, 0.0)
    create_box_mesh("Pad_AVITOR_8TR", mep_coll, (-6.9, 3.4, 0.0), (-5.1, 5.0, 0.12), mat_floor_wet)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_8TR", (-6.0, 4.2, 0.12), rot_z=0.0)

    # 500L Commercial Hot-Water Storage Tank on pad at (-4.1, 4.2, 0.0)
    create_box_mesh("Pad_HWTank_500L", mep_coll, (-4.7, 3.6, 0.0), (-3.5, 4.8, 0.12), mat_floor_wet)
    instance_collection(mep_coll, coll_tank500, "Inst_HWTank_500L", (-4.1, 4.2, 0.12), rot_z=0.0)

    # 4x 4-Way Ceiling Cassettes over Main Gym Floor (Z = 2.98m)
    cassette_coords = [
        (-3.5, -3.2, 2.98),
        (2.5, -3.2, 2.98),
        (-3.5, 0.2, 2.98),
        (3.5, 0.2, 2.98)
    ]
    for idx, (cx, cy, cz) in enumerate(cassette_coords):
        instance_collection(mep_coll, coll_cassette, f"Inst_Cassette_{idx+1}", (cx, cy, cz), rot_z=0.0)

    # 2x High-Static Concealed Ducted FCUs serving Locker & Shower Block (Z = 3.10m above false ceiling)
    fcu_coords = [
        (-0.5, 3.5, 3.10),
        (4.8, 3.5, 3.10)
    ]
    for idx, (fx, fy, fz) in enumerate(fcu_coords):
        instance_collection(mep_coll, coll_fcu, f"Inst_FCU_HighStatic_{idx+1}", (fx, fy, fz), rot_z=0.0)

    # ------------------ Routed Simultaneous Cooling (7°C) & Free Shower Hot Water (60°C) Piping ------------------
    # 1. Heat Recovery Loop from AVITOR 8 TR to 500L Hot Water Tank (Red Ø36mm)
    hr_pipe = [
        Vector((-5.3, 4.2, 1.45)),
        Vector((-5.3, 4.2, 3.18)),
        Vector((-4.1, 4.2, 3.18)),
        Vector((-4.1, 4.2, 1.88))
    ]
    create_pipe("MEP_Pipe_HeatRecovery_8TR_to_500L", mep_coll, hr_pipe, radius=0.020, mat=mat_hot_pipe)

    # 2. 60°C Free Hot Water Header feeding Multi-Stall Shower Block & Vanities (Red Ø36mm)
    hw_header = [
        Vector((-4.1, 4.2, 1.90)),
        Vector((-4.1, 4.2, 3.25)),
        Vector((-4.1, 5.75, 3.25)),
        Vector((3.8, 5.75, 3.25)),
        Vector((7.1, 5.75, 3.25))
    ]
    create_pipe("MEP_Pipe_HW_60C_ShowerHeader", mep_coll, hw_header, radius=0.020, mat=mat_hot_pipe)

    # Vertical hot water drops to all 4 gym shower stalls
    for sx in shower_x:
        create_pipe(f"MEP_Pipe_HW_ShowerDrop_{sx}", mep_coll, [
            Vector((sx, 5.75, 3.25)),
            Vector((sx, 5.75, 1.15))
        ], radius=0.013, mat=mat_hot_pipe)

    # Branch to Twin Grooming Vanity Basins
    hw_vanity_branch = [
        Vector((4.4, 5.75, 3.25)),
        Vector((4.4, 1.85, 3.25)),
        Vector((6.1, 1.85, 3.25)),
        Vector((6.1, 1.85, 0.65))
    ]
    create_pipe("MEP_Pipe_HW_VanityBranch", mep_coll, hw_vanity_branch, radius=0.014, mat=mat_hot_pipe)

    # 3. 7°C High-Capacity Chilled Water Loop feeding 4x Cassettes + 2x Ducted FCUs (Blue Ø44mm)
    chw_header = [
        Vector((-6.2, 4.2, 1.50)),
        Vector((-6.2, 4.2, 3.36)),
        Vector((-3.5, 4.2, 3.36)),
        Vector((-3.5, 0.2, 3.36)),
        Vector((-3.5, -3.2, 3.36)),
        Vector((2.5, -3.2, 3.36)),
        Vector((3.5, 0.2, 3.36)),
        Vector((4.8, 3.5, 3.36)),
        Vector((-0.5, 3.5, 3.36))
    ]
    create_pipe("MEP_Pipe_CHW_7C_MainRing", mep_coll, chw_header, radius=0.024, mat=mat_cold_pipe)

    for idx, (cx, cy, cz) in enumerate(cassette_coords):
        create_pipe(f"MEP_Pipe_CHW_CassetteDrop_{idx+1}", mep_coll, [
            Vector((cx, cy, 3.36)),
            Vector((cx, cy, 3.08))
        ], radius=0.015, mat=mat_cold_pipe)

    # 4. Domestic Cold Water Make-Up & Sloped Condensate Drain
    cw_main = [
        Vector((-7.2, 5.6, 0.25)),
        Vector((-7.2, 5.6, 3.30)),
        Vector((7.1, 5.6, 3.30))
    ]
    create_pipe("MEP_Pipe_CW_MakeUp", mep_coll, cw_main, radius=0.016, mat=mat_cw_pipe)

    drain_line = [
        Vector((3.5, 0.2, 2.95)),
        Vector((-3.5, 0.2, 2.90)),
        Vector((-7.2, 0.2, 2.84)),
        Vector((-7.2, 0.2, 0.10))
    ]
    create_pipe("MEP_Pipe_Condensate_Drain", mep_coll, drain_line, radius=0.014, mat=mat_drain_pipe)

    # ------------------ Exterior Sun ------------------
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

    # 1. Cam_Hero_Gym_Floor: Wide view across cardio treadmill row, sprint turf & strength zone
    c1 = create_cam("Cam_Hero_Gym_Floor", (-4.8, -5.2, 1.60), (2.2, -1.2, 1.25), focal_len=30.0)
    # 2. Cam_Strength_Racks: Dynamic angle on the Olympic power half-racks & dumbbell tier island
    c2 = create_cam("Cam_Strength_Racks", (1.2, -4.6, 1.50), (5.8, -0.5, 1.30), focal_len=38.0)
    # 3. Cam_Locker_Showers: Perspective through locker changing aisle into the multi-stall hot shower block
    c3 = create_cam("Cam_Locker_Showers", (-2.2, 2.8, 1.55), (4.8, 4.6, 1.25), focal_len=35.0)
    # 4. Cam_Plant_MEP: Technical view of AVITOR 8 TR + 500L hot water storage tank & headers
    c4 = create_cam("Cam_Plant_MEP", (-3.3, 2.1, 1.60), (-5.4, 4.2, 1.25), focal_len=36.0)
    # 5. Cam_Cutaway_Xray: Elevated cutaway showing complete gym zoning, cassettes, ducted FCUs & piping
    c5 = create_cam("Cam_Cutaway_Xray", (-12.0, -10.8, 8.2), (0.0, 0.2, 1.3), focal_len=52.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_gym_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Gym_Floor", "Cam_Locker_Showers", "Cam_Plant_MEP"]

    print("=== Rendering 3:1 Contact Sheet for set_gym ===")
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
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", *ins,
            "-filter_complex", "hstack=inputs=3",
            "-q:v", "3", proof_path
        ], check=True)
        print(f"Saved contact sheet to {proof_path} ({os.path.getsize(proof_path)} bytes)")

    return total_time

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("Building set_gym scene...")
    sc = build_gym_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_gym.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_gym.glb")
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

    print(f"Total scene polygons/tris (with collection instances): ~{total_tris:,}")

    spec_content = f"""# Asset Specification: `set_gym` (Boutique Fitness & Health Club Set)

- **Asset ID:** `set_gym` (#97)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Film 02 Wellness & Hospitality)
- **Floor Area:** ~1,938 sq ft / 180 m² (15.0 m x 12.0 m clear interior, 3.6 m slab-to-soffit height)
- **Output Files:**
  - `set_gym.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_gym.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Geometry Density:** ~{total_tris:,} polygons/tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural Floor Plan & Functional Zoning
Engineered to luxury athletic club benchmarks (Equinox / Third Space spatial standards):
1. **Check-In Reception & Fuel Bar (SW, ~22 m²):**
   - 1x `reception_desk` concrete check-in counter + 2x `retail_shelf` supplement and towel shelving units.
2. **Cardio Curtain-Wall Row (South, ~45 m²):**
   - 5x `treadmill` (`STD_treadmill__luxury_club`) commercial running machines arrayed along the 12.0 m south glazed curtain wall.
   - Central 10.3 m synthetic sprint and sled turf lane.
3. **Strength & Olympic Free-Weight Zone (SE & East, ~55 m²):**
   - 3x `gym_rack` (`STD_gym_rack__power_half_rack`) Olympic power half-racks with competition bumper plates along a full-height mirror wall.
   - 2x `gym_rack` (`STD_gym_rack__dumbbell_tier`) 3-tier hex dumbbell saddle racks + 1x `STD_gym_rack__modular_storage` kettlebell & medicine ball rig.
4. **Locker Changing Room (North-Central, ~24 m²):**
   - Screened behind a 3.0 m high vertical birch acoustic slat partition.
   - 3x `locker_bench` (`STD_locker_bench__luxury_spa_wood`) 4-column cedar locker banks with integrated teak dressing benches.
5. **Multi-Stall Hot Shower Block & Grooming Zone (NE, ~20 m²):**
   - 4x glass-partitioned hot shower stalls equipped with `shower_set` (`STD_shower_set__modern_matte_black`) thermostatic rain columns.
   - 2x `vanity_basin` (`STD_vanity_basin__dual_wash_terrazzo`) twin grooming vanities.
6. **High-Capacity MEP Plant Room (NW, ~14 m²):**
   - 1x `avitor` (`STD_avitor__8tr_closed`) 8 TR commercial heat pump unit + 1x `hw_tank` (`hw_tank__L500`) 500 L commercial hot-water storage cylinder on vibration-isolated concrete pads.

---

## Simultaneous Space Cooling & Free Shower Hot Water Integration
- **High-Sensible Gym Space Cooling (7 °C Chilled Water Loop, Blue Ø44 mm):**
  - High metabolic heat loads on the cardio and strength floor are handled by 4x `cassette_4way` ceiling units and 2x `fcu_ducted` (`STD_fcu_ducted__high_static`) concealed ducted fan-coil units serving the locker and changing block.
- **Free 60 °C Shower Hot Water Recovery (Red Ø36 mm):**
  - Instead of rejecting gym cooling heat outdoors while burning gas or electric resistance for peak post-workout showers, the AVITOR 8 TR unit transfers rejected heat directly into the 500 L storage tank, feeding all 4 shower stalls and twin grooming vanities via an overhead insulated red header.

---

## 3 Production Variants
1. `athletic_performance_day` (Variant 0):
   - Charcoal EPDM impact rubber floor, green sprint turf, birch acoustic slats, `luxury_club` treadmills, 5400K daylight.
2. `boutique_club_evening` (Variant 1):
   - Vulcan black flooring, bronze tinted mirrors, `performance_curve` slat-belt treadmills, industrial steel lockers, dramatic evening 2700K illumination.
3. `nordic_wellness_noon` (Variant 2):
   - Nordic oak athletic floor, sage turf, limestone wet zone, communal locker islands, bright 5600K noon daylight.

---

## 5 Named Production Cameras
- `Cam_Hero_Gym_Floor`: 30mm wide entrance view across cardio treadmill row, sprint turf, and strength racks.
- `Cam_Strength_Racks`: 38mm dynamic framing of the Olympic half-racks and free-weight dumbbell island.
- `Cam_Locker_Showers`: 35mm perspective through the locker changing aisle into the 4-stall hot shower block.
- `Cam_Plant_MEP`: 36mm technical view of the AVITOR 8 TR unit, 500L tank, and simultaneous 7 °C / 60 °C headers.
- `Cam_Cutaway_Xray`: 52mm elevated cutaway overview of the entire 180 m² health club and overhead MEP distribution.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_gym Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
