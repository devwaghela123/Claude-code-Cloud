"""set_factory_support: Production Ready-Set #109 (Industrial Worker Welfare, Canteen & Washdown Facility ~150 m²)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- High-pressure washdown bay & stainless trench grating (assets/standard/wash_bay)
- Worker change & phenolic shower block (assets/standard/worker_showers, locker_bench)
- Staff canteen with commercial reach-in coolers & pot-wash sinks (assets/standard/canteen_fridge, sink_station, dining_set)
- AVITOR 5 TR heat pump + 500L hot-water recovery loop (assets/standard/avitor, hw_tank)
  feeding continuous shift-change hot showers, washdown hose reels, and canteen pot-wash sinks while cooling the staff canteen via 4-way ceiling cassettes (assets/standard/cassette_4way).

Variants:
0: hygienic_welfare_day (Non-slip epoxy aqua-grey floor, white tile walls, bright 5000K shift-change daylight)
1: heavy_industrial_washdown (Dark basalt anti-slip floor, charcoal phenolic partitions, warm 3500K evening shift lighting)
2: modern_biotech_campus (Terrazzo resin floor, birch & brushed stainless accents, crisp 4500K architectural lighting)

Cameras:
- Cam_Hero_Welfare_Overview (32mm wide perspective across staff canteen, locker room & washdown bay)
- Cam_Shower_Locker_Block (38mm view of phenolic shower cubicles & industrial locker benches)
- Cam_Washdown_Bay (40mm view of high-pressure retractable hose reel wall & stainless trench grating)
- Cam_Canteen_AVITOR_Loop (36mm view of AVITOR 5 TR + 500L hot water recovery plant & canteen)
- Cam_Cutaway_Xray (48mm elevated cutaway view showing continuous hot water recovery & chilled water cassette routing)
"""

import os
import sys
import math
import time
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix
import subprocess

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STANDARD_DIR = os.path.join(REPO_ROOT, "assets", "standard")
OUT_DIR = os.path.join(STANDARD_DIR, "set_factory_support")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.07, 0.08, 1.0)
        bg.inputs["Strength"].default_value = 0.6


def make_pbr_material(name, base_color, metallic=0.0, roughness=0.5, transmission=0.0, emission_color=(0, 0, 0, 1), emission_strength=0.0):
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
    """Load objects under root_empty_name from asset_name.blend into a hidden library collection centered at origin."""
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
        for ob in dst.objects:
            if ob and ob.name.startswith("STD_"):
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
    # Keep library collection unlinked from scene so only collection instances render

    for ob in descendants:
        lib_coll.objects.link(ob)

    for ob in dst.objects:
        if ob and ob not in descendants:
            bpy.data.objects.remove(ob, do_unlink=True)

    return lib_coll


def instance_collection(parent_coll, lib_coll, name, loc=(0, 0, 0), rot_z=0.0, scale=(1.0, 1.0, 1.0)):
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
            tan = (points[i + 1] - pt).normalized()
        else:
            tan = (pt - points[i - 1]).normalized()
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


def build_factory_support_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Factory_Support")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    wash_coll = bpy.data.collections.new("Washdown_Shower_Zone")
    canteen_coll = bpy.data.collections.new("Canteen_Welfare_Zone")
    mep_coll = bpy.data.collections.new("MEP_HotWater_Recovery")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(wash_coll)
    root_coll.children.link(canteen_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials & Variants ------------------
    if variant_idx == 0:
        # 0: Hygienic Welfare Day
        mat_floor_wet = make_pbr_material("M_Floor_WetEpoxy_Aqua", (0.50, 0.62, 0.65, 1.0), roughness=0.25)
        mat_floor_canteen = make_pbr_material("M_Floor_CanteenTile_WarmGrey", (0.72, 0.71, 0.68, 1.0), roughness=0.32)
        mat_wall = make_pbr_material("M_Wall_HygienicTile_White", (0.90, 0.92, 0.93, 1.0), roughness=0.35)
        mat_partition = make_pbr_material("M_Partition_Phenolic_Teal", (0.22, 0.45, 0.50, 1.0), roughness=0.4)
        sun_color = (1.0, 0.96, 0.90)
        sun_strength = 3.8
        light_strength = 260.0

        v_wash_reel = "STD_wash_bay__retractable_hose_reel_wall"
        v_wash_trench = "STD_wash_bay__stainless_trench_grating_bay"
        v_showers = "STD_worker_showers__quad_cubicle_phenolic_row"
        v_locker = "STD_locker_bench__modern_industrial"
        v_fridge = "STD_canteen_fridge__double_glass_door_reach_in"
        v_sink = "STD_sink_station__triple_pot_wash"

    elif variant_idx == 1:
        # 1: Heavy Industrial Washdown
        mat_floor_wet = make_pbr_material("M_Floor_BasaltGrip", (0.26, 0.28, 0.30, 1.0), roughness=0.35)
        mat_floor_canteen = make_pbr_material("M_Floor_PolishedConcrete", (0.38, 0.38, 0.37, 1.0), roughness=0.30)
        mat_wall = make_pbr_material("M_Wall_IndustrialGrey", (0.58, 0.60, 0.62, 1.0), roughness=0.5)
        mat_partition = make_pbr_material("M_Partition_Phenolic_Anthracite", (0.18, 0.20, 0.22, 1.0), roughness=0.45)
        sun_color = (0.70, 0.80, 1.0)
        sun_strength = 1.4
        light_strength = 340.0

        v_wash_reel = "STD_wash_bay__retractable_hose_reel_wall"
        v_wash_trench = "STD_wash_bay__oil_water_separator_sump"
        v_showers = "STD_worker_showers__communal_stainless_shower_column"
        v_locker = "STD_locker_bench__communal_island"
        v_fridge = "STD_canteen_fridge__triple_door_supermarket_cooler"
        v_sink = "STD_sink_station__prep_wash_station"

    else:
        # 2: Modern Biotech Campus
        mat_floor_wet = make_pbr_material("M_Floor_TerrazzoResin_Mint", (0.70, 0.76, 0.74, 1.0), roughness=0.22)
        mat_floor_canteen = make_pbr_material("M_Floor_Terrazzo_Cream", (0.82, 0.80, 0.75, 1.0), roughness=0.25)
        mat_wall = make_pbr_material("M_Wall_CleanWhite", (0.94, 0.94, 0.92, 1.0), roughness=0.3)
        mat_partition = make_pbr_material("M_Partition_OakPhenolic", (0.65, 0.52, 0.38, 1.0), roughness=0.4)
        sun_color = (1.0, 0.98, 0.94)
        sun_strength = 4.2
        light_strength = 280.0

        v_wash_reel = "STD_wash_bay__retractable_hose_reel_wall"
        v_wash_trench = "STD_wash_bay__stainless_trench_grating_bay"
        v_showers = "STD_worker_showers__individual_privacy_pod"
        v_locker = "STD_locker_bench__luxury_spa_wood"
        v_fridge = "STD_canteen_fridge__double_glass_door_reach_in"
        v_sink = "STD_sink_station__triple_pot_wash"

    # Shared MEP & Trim Materials
    mat_pad = make_pbr_material("M_Concrete_Pad", (0.45, 0.46, 0.48, 1.0), roughness=0.7)
    mat_hot_pipe = make_pbr_material("M_Pipe_HW_Recovery_Red", (0.82, 0.10, 0.08, 1.0), roughness=0.35)
    mat_cold_pipe = make_pbr_material("M_Pipe_CW_Supply_Blue", (0.08, 0.32, 0.78, 1.0), roughness=0.35)
    mat_drain_pipe = make_pbr_material("M_Pipe_Drain_Grey", (0.55, 0.57, 0.58, 1.0), roughness=0.45)
    mat_ceiling = make_pbr_material("M_Ceiling_HygienicGrid", (0.90, 0.90, 0.90, 1.0), roughness=0.85)
    mat_glass = make_pbr_material("M_Glass_Window", (0.92, 0.96, 1.0, 1.0), roughness=0.05, transmission=0.90)
    mat_led_panel = make_pbr_material("M_Light_LED_Panel", (1.0, 1.0, 1.0, 1.0), emission_color=(0.98, 0.97, 0.94, 1.0), emission_strength=14.0)

    # ------------------ Architectural Envelope (~150 m²: 15.0 m x 10.0 m x 3.6 m) ------------------
    # X from -7.5 to +7.5 (15.0 m), Y from -5.0 to +5.0 (10.0 m), Z from 0.0 to 3.6 m
    # West Half (X: -7.5 to 0.0): High-Pressure Washdown Bay (SW) & Worker Locker/Shower Block (NW)
    create_box_mesh("Floor_WetZone_West", arch_coll, (-7.5, -5.0, -0.15), (0.0, 5.0, 0.0), mat_floor_wet)
    # East Half (X: 0.0 to +7.5): Staff Canteen (SE) & AVITOR Hot-Water Plant Utility Room (NE)
    create_box_mesh("Floor_Canteen_East", arch_coll, (0.0, -5.0, -0.15), (7.5, 5.0, 0.0), mat_floor_canteen)

    # Exterior Perimeter Walls (North Y=+5.0, West X=-7.5, East X=+7.5; South open/glazed for camera views)
    create_box_mesh("Wall_North", arch_coll, (-7.5, 5.0, 0.0), (7.5, 5.20, 3.6), mat_wall)
    create_box_mesh("Wall_West", arch_coll, (-7.70, -5.0, 0.0), (-7.5, 5.0, 3.6), mat_wall)
    create_box_mesh("Wall_East", arch_coll, (7.5, -5.0, 0.0), (7.70, 5.0, 3.6), mat_wall)

    # Canteen East Daylight Window (X = +7.5, Y from -4.2 to +1.2, Z from 0.9 to 2.8)
    create_box_mesh("Window_Canteen_East", arch_coll, (7.46, -4.2, 0.9), (7.50, 1.2, 2.8), mat_glass)

    # Internal Demising Partitions
    # 1. Center Wall dividing Wet Locker/Washdown (West) from Canteen/Plant (East) at X = 0.0 (with corridor opening Y: -1.8 to -0.4)
    create_box_mesh("Wall_Center_North", arch_coll, (-0.08, -0.4, 0.0), (0.08, 5.0, 3.6), mat_wall)
    create_box_mesh("Wall_Center_South", arch_coll, (-0.08, -5.0, 0.0), (0.08, -1.8, 2.4), mat_wall)

    # 2. Washdown Bay Baffle Wall at Y = -1.2, X from -7.5 to -2.2 (separating High-Pressure Wash Bay SW from Locker/Shower NW)
    create_box_mesh("Wall_WashBay_Partition", arch_coll, (-7.5, -1.28, 0.0), (-2.2, -1.12, 2.6), mat_partition)

    # 3. AVITOR Hot-Water Plant Utility Room Partition (NE Corner: X from 3.5 to 7.5, Y = 2.0)
    create_box_mesh("Wall_PlantRoom_South", arch_coll, (3.5, 1.92, 0.0), (5.2, 2.08, 3.6), mat_wall)

    # Suspended Acoustic Ceiling Grid strips (allowing clear cutaway view of overhead piping)
    create_box_mesh("Ceiling_Canopy_North", arch_coll, (-7.3, 1.5, 3.15), (7.3, 4.8, 3.20), mat_ceiling)
    create_box_mesh("Ceiling_Canopy_Canteen", arch_coll, (0.3, -4.5, 3.15), (7.3, 0.5, 3.20), mat_ceiling)

    # ------------------ Linked Standard Kit Components ------------------
    coll_wash_reel = load_component_collection("wash_bay", v_wash_reel, "Lib_WashReel")
    coll_wash_trench = load_component_collection("wash_bay", v_wash_trench, "Lib_WashTrench")
    coll_showers = load_component_collection("worker_showers", v_showers, "Lib_WorkerShowers")
    coll_locker = load_component_collection("locker_bench", v_locker, "Lib_LockerBench")
    coll_fridge = load_component_collection("canteen_fridge", v_fridge, "Lib_CanteenFridge")
    coll_sink = load_component_collection("sink_station", v_sink, "Lib_SinkStation")
    coll_dining = load_component_collection("dining_set", "STD_dining_set__4_seat", "Lib_DiningSet")
    coll_avitor = load_component_collection("avitor", "STD_avitor__5tr_closed", "Lib_Avitor5TR")
    coll_tank = load_component_collection("hw_tank", "STD_hw_tank__L500", "Lib_HWTank500L")
    coll_cassette = load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")
    coll_door = load_component_collection("service_door", "STD_service_door__single_louvred", "Lib_ServiceDoor")

    # 1. High-Pressure Washdown Bay (SW Zone: X from -7.4 to -1.5, Y from -4.8 to -1.3)
    # 2 retractable high-pressure hot-water hose reel stations along West & Partition walls + stainless floor trench grating
    instance_collection(wash_coll, coll_wash_reel, "Inst_WashReel_1", (-7.35, -3.2, 0.0), rot_z=math.pi * 0.5)
    instance_collection(wash_coll, coll_wash_reel, "Inst_WashReel_2", (-4.8, -1.35, 0.0), rot_z=0.0)
    instance_collection(wash_coll, coll_wash_trench, "Inst_WashTrench_1", (-5.0, -3.2, 0.0), rot_z=0.0)
    instance_collection(wash_coll, coll_wash_trench, "Inst_WashTrench_2", (-2.6, -3.2, 0.0), rot_z=0.0)

    # 2. Worker Change & Phenolic Shower Block (NW Zone: X from -7.4 to -0.2, Y from -0.8 to +4.8)
    # Quad phenolic shower cubicle row along North wall
    instance_collection(wash_coll, coll_showers, "Inst_WorkerShowers_Row1", (-5.2, 4.2, 0.0), rot_z=0.0)
    instance_collection(wash_coll, coll_showers, "Inst_WorkerShowers_Row2", (-1.8, 4.2, 0.0), rot_z=0.0)

    # Worker Locker Benches in Change Room
    locker_x_locs = [-6.0, -3.8, -1.6]
    for idx, lx in enumerate(locker_x_locs):
        instance_collection(wash_coll, coll_locker, f"Inst_LockerBench_{idx+1}", (lx, 1.2, 0.0), rot_z=0.0)

    # 3. Staff Canteen & Commercial Prep/Wash Line (SE & Center-East Zone: X from +0.2 to +7.4, Y from -4.8 to +1.8)
    # Commercial Reach-In Coolers & Triple Pot-Wash Sink Station along Center-East wall
    instance_collection(canteen_coll, coll_fridge, "Inst_CanteenFridge_1", (1.2, 4.4, 0.0), rot_z=0.0)
    instance_collection(canteen_coll, coll_fridge, "Inst_CanteenFridge_2", (2.7, 4.4, 0.0), rot_z=0.0)
    instance_collection(canteen_coll, coll_sink, "Inst_SinkStation_Main", (1.6, 1.8, 0.0), rot_z=0.0)

    # Staff Canteen Seating Tables
    dining_coords = [
        (2.0, -1.2), (5.2, -1.2),
        (2.0, -3.4), (5.2, -3.4)
    ]
    for idx, (dx, dy) in enumerate(dining_coords):
        instance_collection(canteen_coll, coll_dining, f"Inst_CanteenTable_{idx+1}", (dx, dy, 0.0), rot_z=0.0)

    # 4. AVITOR 5 TR + 500L Hot-Water Recovery Plant (NE Utility Room: X from 3.8 to 7.3, Y from 2.2 to 4.8)
    create_box_mesh("Pad_AVITOR_5TR", mep_coll, (5.4, 3.6, 0.0), (7.1, 4.8, 0.12), mat_pad)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_5TR", (6.25, 4.2, 0.12), rot_z=0.0)

    create_box_mesh("Pad_HWTank_500L", mep_coll, (3.8, 3.6, 0.0), (5.2, 4.8, 0.12), mat_pad)
    instance_collection(mep_coll, coll_tank, "Inst_HWTank_500L", (4.5, 4.2, 0.12), rot_z=0.0)

    instance_collection(arch_coll, coll_door, "Inst_Plant_ServiceDoor", (6.2, 2.0, 0.0), rot_z=0.0)

    # 4-Way Ceiling Cassettes cooling Canteen & Locker Room (Z = 3.12m)
    cassette_locs = [
        (2.2, -2.2, 3.12),
        (5.5, -2.2, 3.12),
        (-3.8, 1.8, 3.12)
    ]
    for idx, (cx, cy, cz) in enumerate(cassette_locs):
        instance_collection(mep_coll, coll_cassette, f"Inst_Cassette_{idx+1}", (cx, cy, cz), rot_z=0.0)

    # ------------------ Routed MEP Piping Network ------------------
    # 1. Continuous 60 °C Hot-Water Recovery Loop (Red Ø40mm):
    # AVITOR 5 TR -> 500L Tank -> Canteen Sink Station -> Phenolic Worker Showers -> High-Pressure Washdown Reels
    hw_main_pts = [
        Vector((6.25, 4.2, 1.55)),  # AVITOR 5 TR Heat Recovery Port
        Vector((6.25, 4.2, 3.32)),  # Rise to ceiling plenum
        Vector((4.50, 4.2, 3.32)),  # Over 500L Storage Tank
        Vector((1.60, 4.2, 3.32)),  # Across Canteen prep zone
        Vector((-1.8, 4.2, 3.32)),  # Shower Row 2
        Vector((-5.2, 4.2, 3.32)),  # Shower Row 1
        Vector((-7.1, 4.2, 3.32)),  # West Wall header
        Vector((-7.1, -3.2, 3.32))  # Run South to Washdown Bay Hose Reels
    ]
    create_pipe("MEP_Pipe_HW_MainHeader", mep_coll, hw_main_pts, radius=0.024, mat=mat_hot_pipe)

    # Drop into 500L Buffer Tank
    create_pipe("MEP_Pipe_HW_TankDrop", mep_coll, [
        Vector((4.50, 4.2, 3.32)),
        Vector((4.50, 4.2, 1.85))
    ], radius=0.022, mat=mat_hot_pipe)

    # Drop to Canteen Triple Pot-Wash Sink
    create_pipe("MEP_Pipe_HW_SinkDrop", mep_coll, [
        Vector((1.60, 4.2, 3.32)),
        Vector((1.60, 1.8, 3.32)),
        Vector((1.60, 1.8, 1.10))
    ], radius=0.016, mat=mat_hot_pipe)

    # Drops to Worker Shower Rows
    for sx in [-1.8, -5.2]:
        create_pipe(f"MEP_Pipe_HW_ShowerDrop_{sx}", mep_coll, [
            Vector((sx, 4.2, 3.32)),
            Vector((sx, 4.2, 2.05))
        ], radius=0.018, mat=mat_hot_pipe)

    # Drops to High-Pressure Washdown Hose Reels
    create_pipe("MEP_Pipe_HW_WashReel1_Drop", mep_coll, [
        Vector((-7.1, -3.2, 3.32)),
        Vector((-7.1, -3.2, 1.50))
    ], radius=0.018, mat=mat_hot_pipe)

    create_pipe("MEP_Pipe_HW_WashReel2_Branch", mep_coll, [
        Vector((-7.1, -1.35, 3.32)),
        Vector((-4.8, -1.35, 3.32)),
        Vector((-4.8, -1.35, 1.50))
    ], radius=0.018, mat=mat_hot_pipe)

    # 2. Chilled Water Supply Loop (Blue Ø40mm): AVITOR 5 TR -> Ceiling Cassettes in Canteen & Locker Room
    chw_pts = [
        Vector((6.0, 4.4, 1.45)),
        Vector((6.0, 4.4, 3.42)),
        Vector((5.5, 4.4, 3.42)),
        Vector((5.5, -2.2, 3.42)),  # Cassette 2
        Vector((2.2, -2.2, 3.42)),  # Cassette 1
        Vector((2.2, 1.8, 3.42)),
        Vector((-3.8, 1.8, 3.42))   # Cassette 3 (Locker Room)
    ]
    create_pipe("MEP_Pipe_CHW_Supply", mep_coll, chw_pts, radius=0.022, mat=mat_cold_pipe)

    # 3. Cold Water Makeup Header (Blue Ø32mm)
    cw_pts = [
        Vector((7.2, 4.6, 0.3)),
        Vector((7.2, 4.6, 3.25)),
        Vector((-6.8, 4.6, 3.25))
    ]
    create_pipe("MEP_Pipe_CW_Header", mep_coll, cw_pts, radius=0.018, mat=mat_cold_pipe)

    # ------------------ Lighting & Sun ------------------
    light_coords = [
        (-5.2, 2.2), (-2.0, 2.2), (-4.5, -3.0),
        (1.8, 2.8), (5.5, 3.5),
        (2.0, -1.5), (5.2, -1.5), (3.5, -3.8)
    ]
    for i, (lx, ly) in enumerate(light_coords):
        create_box_mesh(f"LED_Panel_{i}", lights_coll, (lx - 0.35, ly - 0.35, 3.13), (lx + 0.35, ly + 0.35, 3.16), mat_led_panel)
        pl = bpy.data.lights.new(f"Light_Area_{i}", "AREA")
        pl.energy = light_strength
        pl.color = (1.0, 0.96, 0.90)
        pl.size = 0.8
        pl_ob = bpy.data.objects.new(f"Light_Area_{i}", pl)
        pl_ob.location = (lx, ly, 3.08)
        lights_coll.objects.link(pl_ob)

    sun_data = bpy.data.lights.new("Support_Sun", "SUN")
    sun_data.energy = sun_strength
    sun_data.color = sun_color
    sun_data.angle = math.radians(2.5)
    sun_ob = bpy.data.objects.new("Support_Sun", sun_data)
    sun_ob.rotation_euler = (math.radians(45.0), math.radians(12.0), math.radians(125.0))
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

    # 1. Cam_Hero_Welfare_Overview: Wide 30mm view across canteen, shower/locker hall & washdown bay
    c1 = create_cam("Cam_Hero_Welfare_Overview", (6.8, -4.6, 2.1), (-1.5, 2.0, 1.3), focal_len=28.0)
    # 2. Cam_Shower_Locker_Block: 36mm framing of the quad phenolic shower rows and locker benches
    c2 = create_cam("Cam_Shower_Locker_Block", (-0.6, -0.5, 1.75), (-4.2, 3.2, 1.25), focal_len=35.0)
    # 3. Cam_Washdown_Bay: 38mm framing of the high-pressure retractable hose reel wall & stainless trench grating
    c3 = create_cam("Cam_Washdown_Bay", (-1.2, -4.5, 1.70), (-5.8, -2.5, 1.10), focal_len=36.0)
    # 4. Cam_Canteen_AVITOR_Loop: 35mm view of AVITOR 5 TR + 500L hot water recovery plant and canteen line
    c4 = create_cam("Cam_Canteen_AVITOR_Loop", (1.2, -0.8, 1.75), (4.8, 3.8, 1.35), focal_len=34.0)
    # 5. Cam_Cutaway_Xray: 45mm elevated cutaway showing the 150 m² facility and overhead hot water recovery loop
    c5 = create_cam("Cam_Cutaway_Xray", (0.0, -13.5, 9.5), (0.0, 0.5, 1.2), focal_len=45.0)

    sc.camera = c1
    return sc


def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_factory_support_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Welfare_Overview", "Cam_Shower_Locker_Block", "Cam_Canteen_AVITOR_Loop"]

    print("=== Rendering 3:1 Contact Sheet for set_factory_support ===")
    start_time = time.time()
    sc.render.resolution_x = 720
    sc.render.resolution_y = 720
    for idx, cname in enumerate(cam_names):
        cam_ob = bpy.data.objects.get(cname)
        if not cam_ob:
            continue
        sc.camera = cam_ob
        out_png = os.path.join(temp_dir, f"view_{idx}.png")
        sc.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        rendered_images.append(out_png)
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720

    total_time = time.time() - start_time
    print(f"Rendered {len(rendered_images)} views in {total_time:.2f} s ({total_time/len(rendered_images):.2f} s/view)")

    if len(rendered_images) == 3:
        proof_path = os.path.join(OUT_DIR, "proof.jpg")
        ins = sum([["-i", t] for t in rendered_images], [])
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", "hstack=inputs=3", "-q:v", "2", proof_path], check=True)
        print(f"Saved contact sheet to {proof_path} ({os.path.getsize(proof_path)} bytes)")

    return total_time


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("Building set_factory_support scene...")
    sc = build_factory_support_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_factory_support.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_factory_support.glb")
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

    spec_content = f"""# Asset Specification: `set_factory_support` (Industrial Worker Welfare, Canteen & Washdown Facility)

- **Asset ID:** `#109` (`set_factory_support`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Factory & Industrial Segment)
- **Floor Area:** ~150 m² (15.0 m x 10.0 m clear interior, 3.6 m slab-to-soffit height)
- **Output Files:**
  - `set_factory_support.blend` ({blend_size / (1024*1024):.2f} MB, compressed, limit < 25 MB)
  - `set_factory_support.glb` ({glb_size / (1024*1024):.2f} MB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX 48spp render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Polygon Count:** ~{total_tris:,} faces (instanced via Blender Collection Instances)

---

## Architectural Zoning & Equipment Schedule
1. **High-Pressure Washdown Bay (SW Quadrant, ~28 m²):**
   - 2x `wash_bay` (`STD_wash_bay__retractable_hose_reel_wall`) high-pressure hot-water washdown hose reel assemblies.
   - 2x `wash_bay` (`STD_wash_bay__stainless_trench_grating_bay`) floor-recessed stainless trench drainage grates.
   - Splash-proof phenolic partition wall separating washdown operations from the clean locker room.
2. **Worker Change & Phenolic Shower Block (NW Quadrant, ~47 m²):**
   - 2x `worker_showers` (`STD_worker_showers__quad_cubicle_phenolic_row`) providing 8 shift-change shower cubicles.
   - 3x `locker_bench` (`STD_locker_bench__modern_industrial`) double-sided worker locker and bench rows.
3. **Staff Canteen & Commercial Prep Line (SE & Center-East, ~55 m²):**
   - 2x `canteen_fridge` (`STD_canteen_fridge__double_glass_door_reach_in`) commercial reach-in beverage and meal coolers.
   - 1x `sink_station` (`STD_sink_station__triple_pot_wash`) stainless triple-bowl pot-wash sink station.
   - 4x `dining_set` 4-seat canteen tables with daylight glazing along the East facade.
4. **AVITOR 5 TR + 500L Hot-Water Recovery Plant (NE Utility Room, ~20 m²):**
   - 1x `avitor` (`STD_avitor__5tr_closed`) 5 TR heat pump unit on a concrete equipment pad.
   - 1x `hw_tank` (`STD_hw_tank__L500`) 500 L insulated hot-water recovery tank supplying continuous 60 °C hot water to the 8 worker showers, triple pot-wash sink, and high-pressure washdown hose reels.
   - 3x `cassette_4way` ceiling cassettes delivering recovered chilled water air-conditioning across the canteen and locker room.

---

## 3 Production Variants
1. `0: hygienic_welfare_day` — Non-slip aqua-grey epoxy wet floor, warm grey canteen tile, teal phenolic cubicles, 5000K shift-change daylight.
2. `1: heavy_industrial_washdown` — Dark basalt anti-slip floor, charcoal phenolic partitions, communal stainless shower columns, supermarket cooler.
3. `2: modern_biotech_campus` — Terrazzo resin flooring, individual privacy shower pods, birch spa lockers, 4500K architectural lighting.

---

## 5 Named Production Cameras
- `Cam_Hero_Welfare_Overview`: 28mm wide perspective across the staff canteen, locker room, and washdown bay.
- `Cam_Shower_Locker_Block`: 35mm view of the quad phenolic shower rows and industrial locker benches.
- `Cam_Washdown_Bay`: 36mm framing of the high-pressure retractable hose reel wall and stainless trench grating.
- `Cam_Canteen_AVITOR_Loop`: 34mm technical view of the AVITOR 5 TR + 500L hot water recovery loop and canteen prep line.
- `Cam_Cutaway_Xray`: 45mm elevated cutaway perspective showing the continuous hot-water header and chilled-water cassette loop.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_factory_support Build Completed in {time.time() - t0:.2f} s ===")


if __name__ == "__main__":
    main()
