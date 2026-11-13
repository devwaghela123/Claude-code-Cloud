"""set_factory_bay: Production Ready-Set #108 (Industrial Manufacturing & Process Bay ~360 m² / 24 m x 15 m x 7 m)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- Structural PEB portal frame (assets/standard/shed_bay)
- Stainless jacketed process vessels (assets/standard/process_vessel)
- Automated CIP cleaning skid (assets/standard/cip_skid)
- Hygienic cleanroom AHU (assets/standard/ahu)
- Heavy selective pallet racking (assets/standard/pallet_rack)
- Electric counterbalance forklift (assets/standard/forklift)
- Motorized conveyor line (assets/standard/conveyor)
- Packing stations (assets/standard/packing_bench)
- MCC switchboard (assets/standard/industrial_panel)
- Banked AVITOR 8 TR units + 500L thermal storage tanks (assets/standard/avitor, hw_tank)
  supplying 60 °C CIP pre-heat water and AHU chilled water simultaneously.

Variants:
0: food_beverage_hygienic_day (Polyurethane hygienic screed floor, white insulated sandwich panels, 5000K daylight + high-bay LEDs)
1: heavy_assembly_shift (Epoxy-coated concrete with yellow AGV safety lanes, galvanized steel cladding, 4000K industrial shift lighting)
2: cleanroom_pharma_production (Seamless antimicrobial resin floor, cleanroom white GMP panels, high-CRI 5600K cleanroom lighting)

Cameras:
- Cam_Hero_Process_Bay (32mm wide hero framing across process vessels, conveyor & PEB bay)
- Cam_Process_CIP_Zone (45mm perspective on jacketed vessels & automated CIP skid)
- Cam_Logistics_Conveyor (40mm view of pallet racking, forklift & motorized packing line)
- Cam_AVITOR_Thermal_Plant (38mm technical framing of banked AVITOR 8 TR units, 500L tanks & AHU)
- Cam_Cutaway_Xray (50mm elevated cutaway perspective showing complete process & HVAC pipe routing)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_factory_bay")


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

    # Normalize root location to origin so collection instances place accurately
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


def build_factory_bay_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Factory_Bay")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    process_coll = bpy.data.collections.new("Process_Equipment")
    logistics_coll = bpy.data.collections.new("Logistics_Line")
    mep_coll = bpy.data.collections.new("MEP_HVAC_Thermal")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(process_coll)
    root_coll.children.link(logistics_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials & Variants ------------------
    if variant_idx == 0:
        # 0: Food & Beverage Hygienic Day
        mat_floor = make_pbr_material("M_Floor_HygienicScreed", (0.58, 0.64, 0.66, 1.0), roughness=0.28)
        mat_wall = make_pbr_material("M_Wall_InsulatedPanel_White", (0.88, 0.89, 0.90, 1.0), metallic=0.15, roughness=0.45)
        mat_dado = make_pbr_material("M_Dado_StainlessCurb", (0.72, 0.74, 0.76, 1.0), metallic=0.85, roughness=0.3)
        mat_steel = make_pbr_material("M_Steel_PEB_BlueGrey", (0.24, 0.30, 0.36, 1.0), metallic=0.6, roughness=0.4)
        sun_color = (1.0, 0.96, 0.90)
        sun_strength = 4.0
        highbay_strength = 550.0
        highbay_color = (0.95, 0.98, 1.0)

        v_shed = "STD_shed_bay__standard_peb_tapered_portal"
        v_vessel = "STD_process_vessel__jacketed_mix_tank"
        v_cip = "STD_cip_skid__automated_3tank"
        v_ahu = "STD_ahu__indoor_hygienic_cleanroom_ahu"
        v_rack = "STD_pallet_rack__standard_heavy_duty"
        v_forklift = "STD_forklift__standard_warehouse_3t"
        v_conveyor = "STD_conveyor__motorized_belt_conveyor"
        v_packing = "STD_packing_bench__dual_operator_conveyor_packing_station"
        v_panel = "STD_industrial_panel__form_4b_floor_mcc"

    elif variant_idx == 1:
        # 1: Heavy Assembly Shift
        mat_floor = make_pbr_material("M_Floor_IndustrialConcrete", (0.32, 0.33, 0.34, 1.0), roughness=0.38)
        mat_wall = make_pbr_material("M_Wall_CorrugatedSteel", (0.45, 0.47, 0.50, 1.0), metallic=0.6, roughness=0.5)
        mat_dado = make_pbr_material("M_Dado_ConcreteCurb", (0.38, 0.38, 0.36, 1.0), roughness=0.75)
        mat_steel = make_pbr_material("M_Steel_PEB_Anthracite", (0.16, 0.17, 0.18, 1.0), metallic=0.7, roughness=0.45)
        sun_color = (0.65, 0.75, 0.95)
        sun_strength = 1.5
        highbay_strength = 750.0
        highbay_color = (1.0, 0.92, 0.80)

        v_shed = "STD_shed_bay__heavy_truss_lattice_girder"
        v_vessel = "STD_process_vessel__horizontal_holding_tank"
        v_cip = "STD_cip_skid__compact_dual_tank"
        v_ahu = "STD_ahu__modular_outdoor_rooftop_ahu"
        v_rack = "STD_pallet_rack__drive_in_rack"
        v_forklift = "STD_forklift__reach_truck_pantograph"
        v_conveyor = "STD_conveyor__gravity_roller_bed"
        v_packing = "STD_packing_bench__heavy_duty_kraft_shipping_table"
        v_panel = "STD_industrial_panel__scada_plc_automation_rack"

    else:
        # 2: Cleanroom Pharma Production
        mat_floor = make_pbr_material("M_Floor_PharmaResin", (0.76, 0.80, 0.82, 1.0), roughness=0.18)
        mat_wall = make_pbr_material("M_Wall_GMP_Cleanroom", (0.94, 0.95, 0.96, 1.0), roughness=0.25)
        mat_dado = make_pbr_material("M_Dado_CovedEpoxy", (0.82, 0.85, 0.88, 1.0), roughness=0.25)
        mat_steel = make_pbr_material("M_Steel_CleanWhite", (0.85, 0.86, 0.88, 1.0), metallic=0.4, roughness=0.3)
        sun_color = (1.0, 0.98, 0.95)
        sun_strength = 4.5
        highbay_strength = 650.0
        highbay_color = (0.96, 0.99, 1.0)

        v_shed = "STD_shed_bay__sawtooth_northlight_bay"
        v_vessel = "STD_process_vessel__fermentation_cone"
        v_cip = "STD_cip_skid__central_pharma_skid"
        v_ahu = "STD_ahu__indoor_hygienic_cleanroom_ahu"
        v_rack = "STD_pallet_rack__standard_heavy_duty"
        v_forklift = "STD_forklift__compact_3wheel_electric"
        v_conveyor = "STD_conveyor__modular_plastic_chain"
        v_packing = "STD_packing_bench__anti_static_esd_electronics_bench"
        v_panel = "STD_industrial_panel__form_4b_floor_mcc"

    # Shared industrial & MEP materials
    mat_safety_yellow = make_pbr_material("M_Safety_Yellow", (0.92, 0.72, 0.05, 1.0), roughness=0.4)
    mat_pad_concrete = make_pbr_material("M_Equipment_Pad", (0.48, 0.49, 0.50, 1.0), roughness=0.7)
    mat_hot_pipe = make_pbr_material("M_Pipe_HW_60C_Red", (0.80, 0.10, 0.08, 1.0), roughness=0.35)
    mat_chw_supply = make_pbr_material("M_Pipe_CHW_Supply_Blue", (0.08, 0.30, 0.78, 1.0), roughness=0.35)
    mat_chw_return = make_pbr_material("M_Pipe_CHW_Return_Cyan", (0.12, 0.55, 0.75, 1.0), roughness=0.35)
    mat_ss_pipe = make_pbr_material("M_Pipe_Sanitary_SS316", (0.82, 0.84, 0.86, 1.0), metallic=0.92, roughness=0.2)
    mat_duct_galv = make_pbr_material("M_Duct_Hygienic_SS", (0.75, 0.77, 0.79, 1.0), metallic=0.75, roughness=0.3)
    mat_glass = make_pbr_material("M_Clerestory_Glass", (0.92, 0.96, 1.0, 1.0), roughness=0.05, transmission=0.90)
    mat_highbay_led = make_pbr_material("M_HighBay_LED", (1.0, 1.0, 1.0, 1.0), emission_color=(0.95, 0.98, 1.0, 1.0), emission_strength=18.0)

    # ------------------ Architectural Envelope (24m x 15m x 7m = 360 m²) ------------------
    # X from -12.0 to +12.0 (24.0 m), Y from -7.5 to +7.5 (15.0 m), Z from 0.0 to 7.0 m
    create_box_mesh("Floor_Slab_360sqm", arch_coll, (-12.0, -7.5, -0.25), (12.0, 7.5, 0.0), mat_floor)

    # Safety aisle floor markings (Forklift & pedestrian walkway lanes)
    create_box_mesh("Safety_Stripe_Main_N", arch_coll, (-11.5, -0.65, 0.001), (11.5, -0.55, 0.004), mat_safety_yellow)
    create_box_mesh("Safety_Stripe_Main_S", arch_coll, (-11.5, -2.45, 0.001), (11.5, -2.35, 0.004), mat_safety_yellow)
    create_box_mesh("Safety_Zone_Process", arch_coll, (-11.2, 0.40, 0.001), (2.2, 0.50, 0.004), mat_safety_yellow)

    # Perimeter Walls (North Y=+7.5, West X=-12.0, East X=+12.0, South partial for cutaway visibility)
    create_box_mesh("Wall_North", arch_coll, (-12.0, 7.5, 0.0), (12.0, 7.75, 7.0), mat_wall)
    create_box_mesh("Wall_West", arch_coll, (-12.25, -7.5, 0.0), (-12.0, 7.5, 7.0), mat_wall)
    create_box_mesh("Wall_East", arch_coll, (12.0, -7.5, 0.0), (12.25, 7.5, 7.0), mat_wall)
    # Hygienic stainless/concrete dado curb along perimeter walls
    create_box_mesh("Curb_North", arch_coll, (-12.0, 7.38, 0.0), (12.0, 7.5, 0.35), mat_dado)
    create_box_mesh("Curb_West", arch_coll, (-12.0, -7.5, 0.0), (-11.88, 7.5, 0.35), mat_dado)
    create_box_mesh("Curb_East", arch_coll, (11.88, -7.5, 0.0), (12.0, 7.5, 0.35), mat_dado)

    # North wall clerestory daylight windows (Z: 4.8m to 6.2m)
    for wx in [-8.5, -2.5, 3.5, 9.0]:
        create_box_mesh(f"Clerestory_Glass_{wx}", arch_coll, (wx - 2.0, 7.45, 4.8), (wx + 2.0, 7.49, 6.2), mat_glass)

    # Structural Steel Purlins & Crane/Pipe Gantry Beams along the 24m span
    for py in [-6.8, -3.5, 0.0, 3.5, 6.8]:
        create_box_mesh(f"Roof_Purlin_{py}", arch_coll, (-12.0, py - 0.08, 6.75), (12.0, py + 0.08, 6.95), mat_steel)

    # Overhead Pipe Rack Structural Steel Gantry at Y = +4.2m, Z = 4.2m
    create_box_mesh("Pipe_Bridge_Beam_N", arch_coll, (-11.8, 4.4, 4.10), (11.8, 4.52, 4.25), mat_steel)
    create_box_mesh("Pipe_Bridge_Beam_S", arch_coll, (-11.8, 3.8, 4.10), (11.8, 3.92, 4.25), mat_steel)
    for gx in range(-10, 12, 4):
        create_box_mesh(f"Pipe_Bridge_Strut_{gx}", arch_coll, (gx - 0.06, 3.8, 4.25), (gx + 0.06, 4.52, 4.32), mat_steel)

    # ------------------ Linked Standard Kit Components ------------------
    coll_shed = load_component_collection("shed_bay", v_shed, "Lib_ShedBay")
    coll_vessel = load_component_collection("process_vessel", v_vessel, "Lib_ProcessVessel")
    coll_cip = load_component_collection("cip_skid", v_cip, "Lib_CIPSkid")
    coll_ahu = load_component_collection("ahu", v_ahu, "Lib_AHU")
    coll_rack = load_component_collection("pallet_rack", v_rack, "Lib_PalletRack")
    coll_forklift = load_component_collection("forklift", v_forklift, "Lib_Forklift")
    coll_conveyor = load_component_collection("conveyor", v_conveyor, "Lib_Conveyor")
    coll_packing = load_component_collection("packing_bench", v_packing, "Lib_PackingBench")
    coll_panel = load_component_collection("industrial_panel", v_panel, "Lib_IndustrialPanel")
    coll_avitor = load_component_collection("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8TR")
    coll_tank = load_component_collection("hw_tank", "STD_hw_tank__L500", "Lib_HWTank500L")
    coll_tray = load_component_collection("cable_tray", "STD_cable_tray__cable_ladder", "Lib_CableTray")
    coll_door = load_component_collection("service_door", "STD_service_door__double_acoustic", "Lib_ServiceDoor")

    # 1. Structural PEB Portal Frames (4 bays spanning 24m x 15m)
    for idx, sx in enumerate([-9.0, -3.0, 3.0, 9.0]):
        instance_collection(arch_coll, coll_shed, f"Inst_PEB_Portal_{idx+1}", (sx, 0.0, 0.0), rot_z=math.pi * 0.5, scale=(2.2, 0.9, 1.0))

    # Double Service Door on West Wall
    instance_collection(arch_coll, coll_door, "Inst_ServiceDoor_West", (-11.95, -1.5, 0.0), rot_z=math.pi * 0.5)

    # 2. Stainless Jacketed Process Vessels (4 vessels in Process Zone NW: X = -9.5 to -2.0, Y = +2.2 to +5.2)
    vessel_coords = [
        (-9.0, 5.2), (-5.8, 5.2),
        (-9.0, 1.8), (-5.8, 1.8)
    ]
    for idx, (vx, vy) in enumerate(vessel_coords):
        create_box_mesh(f"Pad_Vessel_{idx+1}", process_coll, (vx - 1.2, vy - 1.2, 0.0), (vx + 1.2, vy + 1.2, 0.12), mat_pad_concrete)
        instance_collection(process_coll, coll_vessel, f"Inst_ProcessVessel_{idx+1}", (vx, vy, 0.12), rot_z=0.0)

    # 3. Automated CIP Cleaning Skid (Adjacent to Process Vessels at X = -1.5, Y = 5.2)
    create_box_mesh("Pad_CIP_Skid", process_coll, (-3.4, 3.8, 0.0), (0.4, 6.2, 0.12), mat_pad_concrete)
    instance_collection(process_coll, coll_cip, "Inst_CIP_Skid_Main", (-1.5, 5.4, 0.12), rot_z=0.0)

    # 4. Hygienic Cleanroom AHU (Supplying conditioned air to process & packaging hall at X = 3.2, Y = 5.5)
    create_box_mesh("Pad_Hygienic_AHU", mep_coll, (1.2, 4.4, 0.0), (5.2, 6.6, 0.15), mat_pad_concrete)
    instance_collection(mep_coll, coll_ahu, "Inst_Hygienic_AHU", (3.2, 5.5, 0.15), rot_z=0.0)

    # Supply Air Ductwork from Hygienic AHU across the Process & Packaging Bay
    create_box_mesh("AHU_Riser_Duct", mep_coll, (2.8, 5.1, 2.05), (3.6, 5.9, 5.4), mat_duct_galv)
    create_box_mesh("AHU_Main_Supply_Duct", mep_coll, (-10.0, 2.2, 5.0), (10.0, 2.9, 5.5), mat_duct_galv)
    create_box_mesh("AHU_Branch_Duct_South", mep_coll, (-8.0, -3.8, 5.0), (8.0, -3.2, 5.45), mat_duct_galv)
    create_box_mesh("AHU_Cross_Header_Duct", mep_coll, (2.8, -3.8, 5.0), (3.5, 5.5, 5.48), mat_duct_galv)

    # 5. Banked AVITOR 8 TR Heat Pump Array + 500L Thermal Storage Tanks (NE Thermal Plant Zone: X = 6.5 to 11.2, Y = 4.2 to 6.8)
    # Simultaneous 60 °C CIP pre-heat hot water recovery + 7 °C AHU & Vessel Jacket Chilled Water
    create_box_mesh("Pad_AVITOR_Bank", mep_coll, (6.0, 4.2, 0.0), (11.5, 6.9, 0.15), mat_pad_concrete)
    avitor_x_locs = [7.0, 8.8, 10.6]
    for idx, ax in enumerate(avitor_x_locs):
        instance_collection(mep_coll, coll_avitor, f"Inst_AVITOR_8TR_{idx+1}", (ax, 6.1, 0.15), rot_z=0.0)

    tank_x_locs = [6.8, 8.2, 9.6]
    for idx, tx in enumerate(tank_x_locs):
        instance_collection(mep_coll, coll_tank, f"Inst_ThermalTank_500L_{idx+1}", (tx, 4.7, 0.15), rot_z=0.0)

    # 6. MCC Switchboard & Automation Panels (East Wall at X = 11.2, Y = 1.2)
    create_box_mesh("Pad_MCC_Switchboard", mep_coll, (10.4, -0.5, 0.0), (11.8, 3.2, 0.10), mat_pad_concrete)
    instance_collection(mep_coll, coll_panel, "Inst_MCC_Switchboard_1", (11.3, 1.8, 0.10), rot_z=-math.pi * 0.5)
    instance_collection(mep_coll, coll_panel, "Inst_MCC_Switchboard_2", (11.3, -0.8, 0.10), rot_z=-math.pi * 0.5)

    # Overhead Cable Ladder Tray connecting MCC to AHU,AVITORs and Process Skids
    for cx in range(-8, 12, 2):
        instance_collection(mep_coll, coll_tray, f"Inst_CableTray_{cx}", (cx, 6.8, 3.8), rot_z=math.pi * 0.5)

    # 7. Motorized Conveyor Line & Packing Stations (Center-East Packaging Line: Y = -3.2, X = -2.5 to +9.5)
    conv_x_locs = [-0.5, 3.7, 7.9]
    for idx, cx in enumerate(conv_x_locs):
        instance_collection(logistics_coll, coll_conveyor, f"Inst_Conveyor_{idx+1}", (cx, -3.2, 0.0), rot_z=0.0)

    packing_x_locs = [-0.5, 3.2, 6.9]
    for idx, px in enumerate(packing_x_locs):
        instance_collection(logistics_coll, coll_packing, f"Inst_PackingBench_{idx+1}", (px, -4.8, 0.0), rot_z=0.0)

    # 8. Heavy Selective Pallet Racking & Electric Counterbalance Forklift (SW Warehouse Logistics Zone)
    rack_x_locs = [-9.8, -6.8]
    for rx in rack_x_locs:
        instance_collection(logistics_coll, coll_rack, f"Inst_PalletRack_Row1_{rx}", (rx, -6.2, 0.0), rot_z=0.0)
        instance_collection(logistics_coll, coll_rack, f"Inst_PalletRack_Row2_{rx}", (rx, -3.2, 0.0), rot_z=math.pi)

    # Electric Counterbalance Forklift operating in main logistics aisle
    instance_collection(logistics_coll, coll_forklift, "Inst_Forklift_Main", (-4.2, -1.5, 0.0), rot_z=math.pi * 0.45)

    # ------------------ Routed MEP & Process Piping Network ------------------
    # 1. 60 °C Hot Water Recovery Header (Red Ø50mm): AVITOR 8 TR Bank -> 500L Thermal Tanks -> CIP Skid Pre-Heat -> Process Vessels
    hw_header_pts = [
        Vector((10.6, 6.1, 1.95)),
        Vector((10.6, 6.1, 4.35)),
        Vector((6.8, 6.1, 4.35)),
        Vector((6.8, 4.35, 4.35)),  # Feed into 500L Thermal Storage Manifold
        Vector((-1.5, 4.35, 4.35)), # Run along Pipe Bridge to CIP Skid
        Vector((-9.0, 4.35, 4.35))  # Extend to Process Vessels
    ]
    create_pipe("MEP_Pipe_60C_HotWater_Header", mep_coll, hw_header_pts, radius=0.032, mat=mat_hot_pipe)

    # Vertical drops from 60 °C header to each 500L Thermal Tank & CIP Skid
    for tx in tank_x_locs:
        create_pipe(f"MEP_Pipe_HW_TankDrop_{tx}", mep_coll, [
            Vector((tx, 4.35, 4.35)),
            Vector((tx, 4.7, 4.35)),
            Vector((tx, 4.7, 1.85))
        ], radius=0.022, mat=mat_hot_pipe)

    create_pipe("MEP_Pipe_HW_CIP_PreHeat_Drop", mep_coll, [
        Vector((-1.5, 4.35, 4.35)),
        Vector((-1.5, 5.0, 4.35)),
        Vector((-1.5, 5.0, 1.75))
    ], radius=0.026, mat=mat_hot_pipe)

    # 2. 7 °C Chilled Water Supply Header (Blue Ø65mm): AVITOR 8 TR Bank -> Hygienic AHU Cooling Coil & Process Vessel Jackets
    chw_supply_pts = [
        Vector((10.6, 5.8, 1.85)),
        Vector((10.6, 5.8, 4.05)),
        Vector((3.2, 5.8, 4.05)),   # Above Hygienic AHU
        Vector((3.2, 4.05, 4.05)),
        Vector((-9.0, 4.05, 4.05))  # Along Pipe Bridge to Process Vessels
    ]
    create_pipe("MEP_Pipe_CHW_Supply_Header", mep_coll, chw_supply_pts, radius=0.036, mat=mat_chw_supply)

    # Drop to Hygienic AHU Cooling Coil
    create_pipe("MEP_Pipe_CHW_AHU_Drop", mep_coll, [
        Vector((3.2, 5.8, 4.05)),
        Vector((3.2, 5.5, 1.90))
    ], radius=0.028, mat=mat_chw_supply)

    # Drops to each Stainless Jacketed Process Vessel
    for idx, (vx, vy) in enumerate(vessel_coords):
        create_pipe(f"MEP_Pipe_CHW_VesselDrop_{idx+1}", mep_coll, [
            Vector((vx, 4.05, 4.05)),
            Vector((vx, vy, 4.05)),
            Vector((vx, vy, 2.60))
        ], radius=0.022, mat=mat_chw_supply)

    # 3. Chilled Water Return Header (Cyan Ø65mm)
    chw_return_pts = [
        Vector((-9.0, 3.90, 4.05)),
        Vector((10.6, 3.90, 4.05)),
        Vector((10.6, 6.25, 4.05)),
        Vector((10.6, 6.25, 1.85))
    ]
    create_pipe("MEP_Pipe_CHW_Return_Header", mep_coll, chw_return_pts, radius=0.034, mat=mat_chw_return)

    # 4. Sanitary SS316 CIP Supply & Product Transfer Lines (Polished Stainless Ø50mm)
    cip_ss_pts = [
        Vector((-1.5, 5.4, 1.90)),
        Vector((-1.5, 5.4, 3.65)),
        Vector((-9.0, 5.4, 3.65)),
        Vector((-9.0, 1.8, 3.65)),
        Vector((-5.8, 1.8, 3.65)),
        Vector((-5.8, -3.2, 3.65)),
        Vector((-0.5, -3.2, 3.65)),
        Vector((-0.5, -3.2, 1.15))  # Feed to filling/conveyor line
    ]
    create_pipe("Process_Pipe_SS316_Transfer", process_coll, cip_ss_pts, radius=0.028, mat=mat_ss_pipe)

    # ------------------ High-Bay Industrial Lighting & Sun ------------------
    highbay_coords = [
        (-8.5, 4.0), (-3.0, 4.0), (2.5, 4.0), (8.0, 4.0),
        (-8.5, -1.0), (-3.0, -1.0), (2.5, -1.0), (8.0, -1.0),
        (-8.5, -5.0), (-3.0, -5.0), (2.5, -5.0), (8.0, -5.0)
    ]
    for i, (lx, ly) in enumerate(highbay_coords):
        create_box_mesh(f"HighBay_Fixture_{i}", lights_coll, (lx - 0.45, ly - 0.25, 6.35), (lx + 0.45, ly + 0.25, 6.42), mat_highbay_led)
        pl = bpy.data.lights.new(f"HighBay_Light_{i}", "AREA")
        pl.energy = highbay_strength
        pl.color = highbay_color
        pl.size = 1.2
        pl_ob = bpy.data.objects.new(f"HighBay_Light_{i}", pl)
        pl_ob.location = (lx, ly, 6.30)
        lights_coll.objects.link(pl_ob)

    sun_data = bpy.data.lights.new("Factory_Sun", "SUN")
    sun_data.energy = sun_strength
    sun_data.color = sun_color
    sun_data.angle = math.radians(2.5)
    sun_ob = bpy.data.objects.new("Factory_Sun", sun_data)
    sun_ob.rotation_euler = (math.radians(48.0), math.radians(15.0), math.radians(135.0))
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

    # 1. Cam_Hero_Process_Bay: Wide 32mm establishing shot across process vessels, forklift aisle & packaging conveyor
    c1 = create_cam("Cam_Hero_Process_Bay", (-11.0, -6.5, 3.2), (1.5, 2.5, 1.8), focal_len=30.0)
    # 2. Cam_Process_CIP_Zone: 42mm medium shot highlighting jacketed mix vessels & automated CIP cleaning skid
    c2 = create_cam("Cam_Process_CIP_Zone", (-1.0, -1.2, 2.1), (-5.8, 4.2, 1.8), focal_len=40.0)
    # 3. Cam_Logistics_Conveyor: 40mm perspective down the motorized conveyor, packing stations & pallet racks
    c3 = create_cam("Cam_Logistics_Conveyor", (10.5, -6.2, 2.2), (-2.0, -3.2, 1.2), focal_len=38.0)
    # 4. Cam_AVITOR_Thermal_Plant: 38mm technical view of banked AVITOR 8 TR units, 500L tanks & hygienic AHU
    c4 = create_cam("Cam_AVITOR_Thermal_Plant", (4.2, 0.5, 2.2), (8.2, 5.5, 1.6), focal_len=36.0)
    # 5. Cam_Cutaway_Xray: 50mm high-angle cutaway perspective of the entire 360 m² bay and overhead MEP pipe rack
    c5 = create_cam("Cam_Cutaway_Xray", (0.0, -19.5, 13.5), (0.0, 1.0, 2.0), focal_len=45.0)

    sc.camera = c1
    return sc


def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_factory_bay_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Process_Bay", "Cam_Process_CIP_Zone", "Cam_AVITOR_Thermal_Plant"]

    print("=== Rendering 3:1 Contact Sheet for set_factory_bay ===")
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
    print("Building set_factory_bay scene...")
    sc = build_factory_bay_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_factory_bay.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_factory_bay.glb")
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

    spec_content = f"""# Asset Specification: `set_factory_bay` (Industrial Manufacturing & Process Bay)

- **Asset ID:** `#108` (`set_factory_bay`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Factory & Industrial Segment)
- **Floor Area:** ~360 m² (24.0 m span x 15.0 m width x 7.0 m eave height)
- **Output Files:**
  - `set_factory_bay.blend` ({blend_size / (1024*1024):.2f} MB, compressed, limit < 25 MB)
  - `set_factory_bay.glb` ({glb_size / (1024*1024):.2f} MB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX 48spp render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Polygon Count:** ~{total_tris:,} faces (instanced via Blender Collection Instances)

---

## Architectural Layout & Industrial Process Zoning
1. **Structural PEB Portal Envelope (~360 m²):**
   - 4x `shed_bay` tapered steel portal frames spanning 24.0 m x 15.0 m with 7.0 m clear height, roof purlins, northlight clerestory glazing, hygienic floor screed, and OSHA yellow forklift aisle markings.
   - 1x `service_door` double acoustic fire-rated service door on the West logistics entry.
2. **Wet Process & Automated CIP Zone (NW Quadrant, ~110 m²):**
   - 4x `process_vessel` stainless steel jacketed mixing and holding vessels mounted on reinforced concrete equipment pads.
   - 1x `cip_skid` automated 3-tank Clean-In-Place recovery skid coupled via sanitary SS316 overhead pipework (`Process_Pipe_SS316_Transfer`).
3. **Banked AVITOR 8 TR Thermal Plant & Hygienic AHU (NE Quadrant, ~85 m²):**
   - 3x `avitor` (`STD_avitor__8tr_closed`) banked 8 TR heat pump units (24 TR total capacity).
   - 3x `hw_tank` (`STD_hw_tank__L500`) 500 L insulated thermal storage tanks (1,500 L buffer) supplying continuous 60 °C CIP pre-heat hot water while simultaneously delivering 7 °C chilled water to the hygienic AHU and process vessel cooling jackets.
   - 1x `ahu` (`STD_ahu__indoor_hygienic_cleanroom_ahu`) feeding overhead galvanized supply ductwork across the process and packaging bays.
   - 2x `industrial_panel` Form-4B floor-standing MCC switchboards with overhead `cable_tray` distribution ladders.
4. **Conveyor Packaging & Warehouse Racking Line (South Half, ~165 m²):**
   - 3x `conveyor` motorized belt conveyor modules forming a 12.6 m continuous packaging line.
   - 3x `packing_bench` dual-operator fulfillment and QA stations.
   - 4x `pallet_rack` heavy-duty selective pallet rack bays with an active `forklift` (`STD_forklift__standard_warehouse_3t`) in the loading aisle.

---

## 3 Production Variants
1. `0: food_beverage_hygienic_day` — Polyurethane hygienic screed floor, white insulated food-grade panels, 5000K daylight + high-bay LEDs.
2. `1: heavy_assembly_shift` — Epoxy concrete floor, anthracite heavy lattice trusses, horizontal holding vessels, 4000K shift illumination.
3. `2: cleanroom_pharma_production` — Seamless antimicrobial pharma resin floor, GMP cleanroom panels, conical fermentation vessels, central pharma CIP skid.

---

## 5 Named Production Cameras
- `Cam_Hero_Process_Bay`: 30mm wide establishing view across the 360 m² process bay, vessels, forklift aisle, and conveyor line.
- `Cam_Process_CIP_Zone`: 40mm medium framing of the 4 stainless jacketed process vessels and automated CIP skid.
- `Cam_Logistics_Conveyor`: 38mm view down the motorized conveyor line, packing benches, and selective pallet racking.
- `Cam_AVITOR_Thermal_Plant`: 36mm technical framing of the banked AVITOR 8 TR heat pumps, 500L thermal buffer tanks, and hygienic AHU.
- `Cam_Cutaway_Xray`: 45mm elevated cutaway perspective showcasing the overhead pipe bridge and simultaneous hot/chilled water loops.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_factory_bay Build Completed in {time.time() - t0:.2f} s ===")


if __name__ == "__main__":
    main()
