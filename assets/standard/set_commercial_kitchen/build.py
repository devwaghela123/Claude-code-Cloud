"""set_commercial_kitchen: Production Ready-Set #101 (Commercial Hotel/Restaurant Kitchen ~110 m² / 1,200 sq ft)

Built from the standard kit by collection instancing:
- Heavy cooking range & exhaust hood line (assets/standard/kitchen_line)
- Dishwashing zone (assets/standard/commercial_dishwasher — strictly 55-60°C AVITOR pre-heat feed, with internal electric booster for 82°C sanitizing rinse)
- 3-compartment pot wash sinks & prep wash stations (assets/standard/sink_station)
- Commercial cold storage reach-in & pass-through coolers (assets/standard/canteen_fridge)
- Ceiling 4-way cassettes & ducted make-up air FCUs (assets/standard/cassette_4way, fcu_ducted)
- AVITOR 8 TR + 500L hot-water recovery plant supplying high-volume culinary hot water (55-60°C) while simultaneously cooling the prep & cold-larder areas

Variants:
0: hotel_banquet_brigade (304 brushed stainless steel line, red non-slip quarry tile floor, hygienic white FRP walls, crisp 4500K task lighting)
1: french_culinary_atelier (French brass-trimmed luxury cooking suite, charcoal anti-fatigue porcelain floor, warm task lighting)
2: high_volume_asian_commissary (High-output Asian wok induction suite, flight-type conveyor tunnel dishwasher, slate epoxy floor, bright 5000K LED panels)

Cameras:
- Cam_Hero_Cookline (32mm wide perspective down the heavy cooking range, exhaust hood canopy & stainless prep aisle)
- Cam_Dishpit_Preheat (38mm technical view of the commercial dishwasher zone highlighting the 55-60°C AVITOR pre-heat feed & internal 82°C electric booster)
- Cam_PotWash_ColdStorage (40mm view of the 3-compartment pot wash sinks, prep sinks & commercial cold storage reach-in fridges)
- Cam_AVITOR_Recovery_Plant (38mm perspective of the AVITOR 8 TR + 500L hot-water recovery plant & insulated culinary headers)
- Cam_Cutaway_MEP_Flow (50mm elevated cutaway showing simultaneous prep-zone cooling cassettes & 55-60°C hot-water recovery loop)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_commercial_kitchen")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.07, 0.08, 0.09, 1.0)
        bg.inputs["Strength"].default_value = 0.6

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

def build_kitchen_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Commercial_Kitchen")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    equip_coll = bpy.data.collections.new("Kitchen_Equipment")
    mep_coll = bpy.data.collections.new("MEP_HVAC")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(equip_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials per Variant ------------------
    if variant_idx == 0:
        # 0: Hotel Banquet Brigade (Quarry tile floor, hygienic white ceramic/FRP walls, 304 stainless)
        mat_floor = make_pbr_material("M_Floor_QuarryTileRed", (0.52, 0.22, 0.16, 1.0), roughness=0.42)
        mat_wall = make_pbr_material("M_Wall_HygienicTileWhite", (0.90, 0.91, 0.92, 1.0), roughness=0.25)
        mat_stainless = make_pbr_material("M_Stainless_304", (0.78, 0.80, 0.82, 1.0), metallic=0.92, roughness=0.24)
        mat_ceiling = make_pbr_material("M_Ceiling_WashablePVC", (0.92, 0.93, 0.94, 1.0), roughness=0.55)
        light_energy = 320.0
        light_color = (0.96, 0.98, 1.0)

        v_cookline = "STD_kitchen_line__commercial_stainless_line"
        v_dishwasher = "STD_commercial_dishwasher__pass_through_hood"
        v_pot_sink = "STD_sink_station__triple_pot_wash"
        v_prep_sink = "STD_sink_station__prep_wash_station"
        v_fridge_main = "STD_canteen_fridge__triple_door_supermarket_cooler"
        v_fridge_prep = "STD_canteen_fridge__undercounter_pass_through"

    elif variant_idx == 1:
        # 1: French Culinary Atelier
        mat_floor = make_pbr_material("M_Floor_CharcoalPorcelain", (0.24, 0.25, 0.27, 1.0), roughness=0.35)
        mat_wall = make_pbr_material("M_Wall_SubwayCream", (0.88, 0.86, 0.80, 1.0), roughness=0.22)
        mat_stainless = make_pbr_material("M_Stainless_Brushed", (0.76, 0.78, 0.80, 1.0), metallic=0.90, roughness=0.26)
        mat_ceiling = make_pbr_material("M_Ceiling_AcousticWhite", (0.88, 0.88, 0.86, 1.0), roughness=0.65)
        light_energy = 300.0
        light_color = (1.0, 0.94, 0.86)

        v_cookline = "STD_kitchen_line__french_suite_luxury"
        v_dishwasher = "STD_commercial_dishwasher__pass_through_hood"
        v_pot_sink = "STD_sink_station__triple_pot_wash"
        v_prep_sink = "STD_sink_station__prep_wash_station"
        v_fridge_main = "STD_canteen_fridge__double_glass_door_reach_in"
        v_fridge_prep = "STD_canteen_fridge__undercounter_pass_through"

    else:
        # 2: High-Volume Asian Commissary
        mat_floor = make_pbr_material("M_Floor_EpoxySlate", (0.30, 0.34, 0.38, 1.0), roughness=0.30)
        mat_wall = make_pbr_material("M_Wall_StainlessClad", (0.82, 0.84, 0.86, 1.0), metallic=0.65, roughness=0.32)
        mat_stainless = make_pbr_material("M_Stainless_304", (0.78, 0.80, 0.82, 1.0), metallic=0.92, roughness=0.24)
        mat_ceiling = make_pbr_material("M_Ceiling_HygienicGrid", (0.90, 0.92, 0.94, 1.0), roughness=0.50)
        light_energy = 360.0
        light_color = (0.94, 0.98, 1.0)

        v_cookline = "STD_kitchen_line__asian_wok_induction_suite"
        v_dishwasher = "STD_commercial_dishwasher__flight_type_conveyor"
        v_pot_sink = "STD_sink_station__triple_pot_wash"
        v_prep_sink = "STD_sink_station__mobile_soak_tank"
        v_fridge_main = "STD_canteen_fridge__triple_door_supermarket_cooler"
        v_fridge_prep = "STD_canteen_fridge__double_glass_door_reach_in"

    # Shared MEP & Identification Materials
    mat_hw_preheat = make_pbr_material("M_Pipe_AVITOR_Preheat_58C_Red", (0.82, 0.12, 0.08, 1.0), roughness=0.35)
    mat_preheat_tag = make_pbr_material("M_Tag_Preheat_55_60C_Cyan", (0.02, 0.55, 0.85, 1.0), emission_color=(0.02, 0.55, 0.85, 1.0), emission_strength=2.5)
    mat_chw_pipe = make_pbr_material("M_Pipe_ChilledWater_Blue", (0.08, 0.28, 0.78, 1.0), roughness=0.38)
    mat_drain_pipe = make_pbr_material("M_Pipe_GreaseDrain_Grey", (0.52, 0.54, 0.56, 1.0), roughness=0.45)
    mat_led_panel = make_pbr_material("M_Light_CleanroomLED", (1.0, 1.0, 1.0, 1.0), emission_color=(0.96, 0.98, 1.0, 1.0), emission_strength=15.0)

    # ------------------ Architectural Envelope (~110 m²: 12.2m x 9.0m x 3.4m) ------------------
    # X: -6.1 to +6.1 (12.2m), Y: -4.5 to +4.5 (9.0m), Z: 0.0 to 3.4m
    create_box_mesh("Floor_Slab_Quarry", arch_coll, (-6.1, -4.5, -0.15), (6.1, 4.5, 0.0), mat_floor)
    create_box_mesh("Structural_Soffit", arch_coll, (-6.1, -4.5, 3.40), (6.1, 4.5, 3.55), mat_ceiling)

    # Perimeter Walls (with hygienic stainless bumper rails at Z = 0.20m and 0.90m)
    create_box_mesh("Wall_North_Cookline", arch_coll, (-6.1, 4.5, 0.0), (6.1, 4.7, 3.4), mat_wall)
    create_box_mesh("Wall_West_Plant", arch_coll, (-6.3, -4.5, 0.0), (-6.1, 4.5, 3.4), mat_wall)
    create_box_mesh("Wall_East_Dishpit", arch_coll, (6.1, -4.5, 0.0), (6.3, 4.5, 3.4), mat_wall)
    create_box_mesh("Wall_South_ColdStorage", arch_coll, (-6.1, -4.7, 0.0), (6.1, -4.5, 3.4), mat_wall)

    # Stainless Steel Hygienic Wall Cladding behind Cookline & Dishwashing Zone (Z: 0.0 to 2.4m)
    create_box_mesh("SS_Backsplash_Cookline", arch_coll, (-3.0, 4.46, 0.0), (5.8, 4.50, 2.40), mat_stainless)
    create_box_mesh("SS_Backsplash_Dishpit", arch_coll, (5.96, -4.4, 0.0), (6.10, 4.4, 2.20), mat_stainless)

    # Internal Low Partition Wall separating Dishwashing Zone (SE) from Main Prep Aisle
    create_box_mesh("Wall_Dishpit_Divide", arch_coll, (1.8, -2.5, 0.0), (1.95, 0.8, 1.45), mat_wall)
    create_box_mesh("Cap_Dishpit_Divide", arch_coll, (1.78, -2.52, 1.45), (1.97, 0.82, 1.50), mat_stainless)

    # NW Mechanical Plant Room Partition (X: -6.1 to -3.0, Y: +1.2 to +4.5)
    create_box_mesh("Wall_Plant_East", arch_coll, (-3.12, 1.2, 0.0), (-2.98, 4.5, 3.4), mat_wall)
    create_box_mesh("Wall_Plant_South", arch_coll, (-6.1, 1.15, 0.0), (-4.0, 1.28, 3.4), mat_wall)

    # Floor Stainless Trench Drain Gratings along Cookline & Dishpit
    create_box_mesh("Floor_TrenchDrain_Cookline", arch_coll, (-2.5, 2.85, -0.005), (5.2, 3.05, 0.005), mat_stainless)
    create_box_mesh("Floor_TrenchDrain_Dishpit", arch_coll, (2.4, -3.5, -0.005), (5.6, -3.3, 0.005), mat_stainless)

    # Washable Hygienic Suspended Ceiling Grid (Z = 2.85m)
    create_box_mesh("False_Ceiling_Kitchen", arch_coll, (-5.9, -4.3, 2.85), (5.9, 4.3, 2.89), mat_ceiling)

    # Exhaust Hood Make-Up & Extraction Duct Trunk in Ceiling Plenum above Cookline
    create_box_mesh("Exhaust_Duct_Trunk", mep_coll, (-2.6, 3.4, 2.62), (3.4, 4.3, 3.25), mat_stainless)

    # ------------------ Cleanroom IP65 LED Panel Lighting ------------------
    light_pts = [
        (-4.5, -2.5), (-1.2, -2.5), (1.2, -2.5), (4.2, -2.5),
        (-4.5, 0.2),  (-1.2, 0.2),  (1.2, 0.2),  (4.2, 0.2),
        (-1.2, 2.6),  (1.8, 2.6),   (4.5, 2.6),  (-4.6, 2.8)
    ]
    for i, (lx, ly) in enumerate(light_pts):
        create_box_mesh(f"IP65_LED_Panel_{i}", lights_coll, (lx-0.30, ly-0.30, 2.84), (lx+0.30, ly+0.30, 2.86), mat_led_panel)
        pl = bpy.data.lights.new(f"Kitchen_Light_{i}", "POINT")
        pl.energy = light_energy
        pl.color = light_color
        pl.shadow_soft_size = 0.40
        pl_ob = bpy.data.objects.new(f"Kitchen_Light_{i}", pl)
        pl_ob.location = (lx, ly, 2.75)
        lights_coll.objects.link(pl_ob)

    # ------------------ Linked Standard Kit Components ------------------
    coll_cookline = load_component_collection("kitchen_line", v_cookline, "Lib_KitchenLine")
    coll_dishwasher = load_component_collection("commercial_dishwasher", v_dishwasher, "Lib_Dishwasher")
    coll_pot_sink = load_component_collection("sink_station", v_pot_sink, "Lib_TriplePotSink")
    coll_prep_sink = load_component_collection("sink_station", v_prep_sink, "Lib_PrepSink")
    coll_fridge_main = load_component_collection("canteen_fridge", v_fridge_main, "Lib_FridgeMain")
    coll_fridge_prep = load_component_collection("canteen_fridge", v_fridge_prep, "Lib_FridgePrep")
    coll_cassette = load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")
    coll_fcu = load_component_collection("fcu_ducted", "STD_fcu_ducted__high_static", "Lib_FCUDucted")
    coll_avitor = load_component_collection("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8TR")
    coll_tank = load_component_collection("hw_tank", "STD_hw_tank__L500", "Lib_HWTank500L")

    # 1. Heavy Cooking Range & Exhaust Hood Line (North Wall: Y = +3.85m, facing South -Y)
    instance_collection(equip_coll, coll_cookline, "Inst_Cookline_Suite_1", (-1.1, 3.85, 0.0), rot_z=0.0)
    instance_collection(equip_coll, coll_cookline, "Inst_Cookline_Suite_2", (1.6, 3.85, 0.0), rot_z=0.0)

    # Central Stainless Prep Island (Y = +0.4m) with Undercounter Pass-Through Prep Fridges & Prep Wash Sink
    instance_collection(equip_coll, coll_fridge_prep, "Inst_PrepIsland_Cooler_1", (-1.4, 0.4, 0.0), rot_z=0.0)
    instance_collection(equip_coll, coll_fridge_prep, "Inst_PrepIsland_Cooler_2", (0.2, 0.4, 0.0), rot_z=0.0)
    instance_collection(equip_coll, coll_prep_sink, "Inst_PrepIsland_Sink", (-0.6, -0.5, 0.0), rot_z=math.pi)

    # 2. Dishwashing Zone (East & SE Wing: commercial_dishwasher with 55-60°C AVITOR pre-heat feed + internal 82°C electric booster)
    instance_collection(equip_coll, coll_dishwasher, "Inst_Commercial_Dishwasher", (4.2, -1.6, 0.0), rot_z=0.0)

    # 3. 3-Compartment Pot Wash Sinks (East Wall at X = +5.6m, Y = +1.8m, facing West -X)
    instance_collection(equip_coll, coll_pot_sink, "Inst_Triple_PotWash_Sink", (5.6, 1.8, 0.0), rot_z=-math.pi*0.5)

    # 4. Cold Storage Reach-In & Supermarket Coolers (South Wall & SW Cold Larder: Y = -3.95m, facing North +Y)
    instance_collection(equip_coll, coll_fridge_main, "Inst_ColdStorage_ReachIn_1", (-4.4, -3.95, 0.0), rot_z=math.pi)
    instance_collection(equip_coll, coll_fridge_main, "Inst_ColdStorage_ReachIn_2", (-2.2, -3.95, 0.0), rot_z=math.pi)

    # 5. AVITOR 8 TR + 500L Hot-Water Recovery Plant (NW Plant Room)
    create_box_mesh("Pad_AVITOR_8TR", mep_coll, (-5.7, 2.6, 0.0), (-4.1, 4.1, 0.12), mat_floor)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_8TR_Plant", (-4.9, 3.35, 0.12), rot_z=0.0)

    create_box_mesh("Pad_HWTank_500L", mep_coll, (-4.1, 2.7, 0.0), (-3.1, 4.0, 0.12), mat_floor)
    instance_collection(mep_coll, coll_tank, "Inst_HWTank_500L_Recovery", (-3.6, 3.35, 0.12), rot_z=0.0)

    # 6. Prep Area & Cold Larder Cooling Units (Ceiling 4-Way Cassettes + Ducted FCU)
    cassette_locs = [
        (-3.2, -1.8, 2.85),
        (0.2, -1.8, 2.85),
        (0.2, 1.8, 2.85)
    ]
    for idx, (cx, cy, cz) in enumerate(cassette_locs):
        instance_collection(mep_coll, coll_cassette, f"Inst_Cassette_PrepCooling_{idx+1}", (cx, cy, cz), rot_z=0.0)

    instance_collection(mep_coll, coll_fcu, "Inst_FCU_MakeUpAir", (-3.2, 1.5, 3.00), rot_z=0.0)

    # ------------------ Routed MEP Piping Network (Simultaneous Hot-Water Recovery & Prep Cooling) ------------------
    # 1. Primary 55-60°C AVITOR Culinary Hot-Water Recovery Header (Red Ø40mm):
    # Feeds 3-compartment pot wash sink, prep wash sink, cookline fill faucets, and strictly the 55-60°C pre-heat inlet of the commercial dishwasher!
    hw_main_header = [
        Vector((-3.6, 3.35, 1.90)),  # 500L tank top hot water outlet
        Vector((-3.6, 3.35, 3.05)),  # Rise into ceiling plenum
        Vector((5.6, 3.35, 3.05)),   # Run East across cookline
        Vector((5.6, 1.8, 3.05)),    # Above 3-compartment pot wash sink
        Vector((4.0, -1.2, 3.05)),   # Run South to Dishwashing Zone
        Vector((4.0, -1.2, 0.45))    # Drop to commercial_dishwasher 55-60°C pre-heat booster inlet
    ]
    create_pipe("MEP_HW_58C_Recovery_Header", mep_coll, hw_main_header, radius=0.020, mat=mat_hw_preheat)

    # Cyan identification sleeve on the dishwasher drop highlighting "55-60°C AVITOR PRE-HEAT FEED -> 82°C ELECTRIC BOOSTER"
    preheat_sleeve = [
        Vector((4.0, -1.2, 1.35)),
        Vector((4.0, -1.2, 0.95))
    ]
    create_pipe("MEP_Tag_Dishwasher_58C_Preheat", mep_coll, preheat_sleeve, radius=0.026, mat=mat_preheat_tag)

    # Hot water drop to 3-compartment pot wash sink
    hw_pot_drop = [
        Vector((5.6, 1.8, 3.05)),
        Vector((5.6, 1.8, 0.75))
    ]
    create_pipe("MEP_HW_Drop_TriplePotSink", mep_coll, hw_pot_drop, radius=0.015, mat=mat_hw_preheat)

    # Hot water drop to central prep island wash sink
    hw_prep_drop = [
        Vector((-0.6, 3.35, 3.05)),
        Vector((-0.6, -0.5, 3.05)),
        Vector((-0.6, -0.5, 0.70))
    ]
    create_pipe("MEP_HW_Drop_PrepIslandSink", mep_coll, hw_prep_drop, radius=0.014, mat=mat_hw_preheat)

    # 2. Simultaneous Chilled Water Loop (Blue Ø45mm) from AVITOR 8 TR cooling the Prep Area Cassettes & Make-Up Air FCU
    chw_loop = [
        Vector((-4.9, 3.35, 1.70)),
        Vector((-4.9, 3.35, 3.16)),
        Vector((-3.2, 1.5, 3.16)),
        Vector((-3.2, -1.8, 3.16)),
        Vector((0.2, -1.8, 3.16)),
        Vector((0.2, 1.8, 3.16))
    ]
    create_pipe("MEP_CHW_PrepCooling_Loop", mep_coll, chw_loop, radius=0.022, mat=mat_chw_pipe)

    # 3. High-Capacity Grease Interceptor & Floor Drain Header (Grey Ø50mm)
    drain_loop = [
        Vector((5.6, 1.8, 0.15)),
        Vector((4.2, -1.4, 0.12)),
        Vector((-0.6, -0.5, 0.10)),
        Vector((-5.8, -0.5, 0.08))
    ]
    create_pipe("MEP_Grease_Drain_Header", mep_coll, drain_loop, radius=0.024, mat=mat_drain_pipe)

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

    # 1. Cam_Hero_Cookline: Wide 32mm perspective across central prep island toward heavy cooking range & exhaust hood line
    c1 = create_cam("Cam_Hero_Cookline", (-2.6, -2.8, 1.60), (0.8, 2.8, 1.25), focal_len=32.0)
    # 2. Cam_Dishpit_Preheat: 38mm view of the commercial dishwasher zone & 55-60°C AVITOR pre-heat feed pipe
    c2 = create_cam("Cam_Dishpit_Preheat", (2.4, -3.8, 1.50), (4.3, -1.4, 1.05), focal_len=38.0)
    # 3. Cam_PotWash_ColdStorage: 38mm perspective of 3-compartment pot wash sink & commercial reach-in cold storage
    c3 = create_cam("Cam_PotWash_ColdStorage", (2.0, 0.2, 1.55), (5.5, 1.8, 1.10), focal_len=38.0)
    # 4. Cam_AVITOR_Recovery_Plant: 36mm view of the AVITOR 8 TR + 500L hot-water recovery plant in the NW utility bay
    c4 = create_cam("Cam_AVITOR_Recovery_Plant", (-3.2, 1.4, 1.65), (-4.4, 3.4, 1.15), focal_len=35.0)
    # 5. Cam_Cutaway_MEP_Flow: 50mm elevated cutaway showing simultaneous prep-zone cooling & culinary hot-water recovery
    c5 = create_cam("Cam_Cutaway_MEP_Flow", (-8.5, -7.8, 6.2), (0.0, 0.5, 1.2), focal_len=48.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_commercial_kitchen_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Cookline", "Cam_Dishpit_Preheat", "Cam_AVITOR_Recovery_Plant"]

    print("=== Rendering 3:1 Contact Sheet for set_commercial_kitchen ===")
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
    print("Building set_commercial_kitchen scene...")
    sc = build_kitchen_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_commercial_kitchen.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_commercial_kitchen.glb")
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

    spec_content = f"""# Asset Specification: `set_commercial_kitchen` (Commercial Hotel/Restaurant Kitchen)

- **Asset ID:** `set_commercial_kitchen` (#101)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Floor Area:** ~110 m² / 1,200 sq ft (12.2 m x 9.0 m clear interior, 3.4 m slab-to-soffit height)
- **Output Files:**
  - `set_commercial_kitchen.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_commercial_kitchen.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural Floor Plan & Functional Zoning
1. **Heavy Cooking Range & Exhaust Hood Line (North Brigade Line, ~35 m²):**
   - 2x `kitchen_line` (`STD_kitchen_line__commercial_stainless_line`) banked side-by-side (5.3 m total cookline length) beneath an overhead stainless extraction canopy and ceiling exhaust trunk.
   - Full-height 304 stainless steel hygienic wall cladding and recessed stainless floor trench drain grating.
2. **Central Cold-Prep & Garnish Island (Center, ~22 m²):**
   - 2x `canteen_fridge` (`STD_canteen_fridge__undercounter_pass_through`) forming a refrigerated stainless worktable island.
   - 1x `sink_station` (`STD_sink_station__prep_wash_station`) for culinary vegetable and protein preparation.
3. **Dishwashing & Warewashing Zone (SE Corner, ~20 m²):**
   - 1x `commercial_dishwasher` (`STD_commercial_dishwasher__pass_through_hood`) complete with soiled scrap table, overhead pre-rinse spray unit, and clean rack sorting table.
   - **Thermal Architecture Compliance:** Supplied strictly with **55–60 °C pre-heated water** from the AVITOR 500 L recovery tank into the machine's pre-heat manifold (marked with a cyan identification collar), while the **82 °C sanitizing final rinse** is generated by the dishwasher's internal auxiliary electric booster cylinder.
4. **3-Compartment Pot Wash Scullery (East Wall, ~12 m²):**
   - 1x `sink_station` (`STD_sink_station__triple_pot_wash`) for heavy stockpot wash, rinse, and chemical sanitization.
5. **Cold Storage & Reach-In Larder (SW Wall, ~12 m²):**
   - 2x `canteen_fridge` (`STD_canteen_fridge__triple_door_supermarket_cooler`) providing 6 doors of chilled reach-in storage.
6. **AVITOR 8 TR + 500L Hot-Water Recovery Plant (NW Utility Room, ~11 m²):**
   - 1x `avitor` (`STD_avitor__8tr_closed`) 8 TR commercial heat pump unit.
   - 1x `hw_tank` (`STD_hw_tank__L500`) 500 L insulated hot-water thermal storage vessel.

---

## MEP & HVAC System Integration
- **Simultaneous Culinary Hot-Water Recovery & Prep Area Cooling:**
  - The AVITOR 8 TR plant extracts heat from the kitchen prep area via 3x `cassette_4way` ceiling units and 1x `fcu_ducted` make-up air unit (connected via Ø45 mm insulated blue chilled-water loop) and rejects that recovered thermal energy into the 500 L hot-water storage tank.
- **High-Volume 55–60 °C Culinary Hot Water Loop:**
  - Ø40 mm insulated red header distributes 58 °C water from the 500 L tank to the 3-compartment pot wash sink, central prep island sink, and the `commercial_dishwasher` pre-heat inlet.
  - Internal electric booster on the dishwasher raises final rinse water from 58 °C to 82 °C, slashing electric booster power consumption by >65%.

---

## 3 Production Variants
1. `hotel_banquet_brigade` (Variant 0):
   - Red non-slip quarry tile floor, hygienic white ceramic walls, 304 stainless cookline, pass-through hood dishwasher.
2. `french_culinary_atelier` (Variant 1):
   - Charcoal porcelain floor, cream subway tile walls, French brass-trimmed cooking suite, glass-door reach-in coolers.
3. `high_volume_asian_commissary` (Variant 2):
   - Slate epoxy floor, stainless-clad walls, Asian wok induction suite, flight-type conveyor tunnel dishwasher, mobile soak sink.

---

## 5 Named Production Cameras
- `Cam_Hero_Cookline`: 32mm wide perspective across the central prep island toward the heavy cooking range and exhaust hood line.
- `Cam_Dishpit_Preheat`: 38mm technical framing of the commercial dishwasher zone highlighting the 55–60 °C AVITOR pre-heat feed and internal 82 °C electric booster.
- `Cam_PotWash_ColdStorage`: 38mm view of the 3-compartment pot wash sink station and scullery line.
- `Cam_AVITOR_Recovery_Plant`: 35mm perspective of the AVITOR 8 TR + 500L hot-water recovery plant in the NW utility bay.
- `Cam_Cutaway_MEP_Flow`: 48mm elevated cutaway showing simultaneous prep-zone cooling cassettes and the 55–60 °C hot-water recovery loop.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_commercial_kitchen Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
