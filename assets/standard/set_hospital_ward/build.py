"""set_hospital_ward: Production Ready-Set (#107) — Clinical Inpatient Hospital Ward + Nurse Station + Corridor (~160 m²)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- 4 patient bays with electric ICU / inpatient hospital beds (assets/standard/hospital_bed)
- Ceiling-track antimicrobial privacy curtains separating patient bays (assets/standard/ward_curtain)
- Central nurses' station in supervision corridor (assets/standard/nurse_station)
- Hygienic cleanroom AHU & ducted FCU / 4-way ceiling cassettes (assets/standard/ahu, fcu_ducted, cassette_4way)
- Clinical scrub & inpatient washroom block (assets/standard/washroom_row)
- AVITOR duplex heat-pump loop (2x assets/standard/avitor + 500L hw_tank) providing 100% water-based cooling
  (eliminating toxic/flammable R410A/R32 refrigerant leak hazards in patient rooms per ASHRAE 15 / EN 378)
  plus continuous 60 °C anti-Legionella sanitary hot water for clinical scrub sinks and patient showers.

Variants:
0: clinical_biophilic_day (Pale sage antibacterial vinyl floor, warm white walls, soft sky-blue curtains, 5000K daylight)
1: acute_icu_night_watch (Cool slate medical vinyl, dimmed 3200K night-watch corridor lighting, ICU bed configurations)
2: pediatric_warm_recovery (Warm beige vinyl floor, pastel teal accents, cheerful daylight, pediatric/general ward mix)

Cameras:
- Cam_Hero_Ward_Bays (32mm wide view across the 4 patient bed bays with antimicrobial privacy curtains)
- Cam_Nurse_Station_Corridor (35mm perspective along clinical corridor past central nurses' station into patient bays)
- Cam_Patient_Bay_Detail (45mm close framing of single ICU bed bay, medical headwall trunking & ceiling cassette)
- Cam_Plant_Duplex_MEP (38mm technical view of duplex AVITOR heat pumps, hygienic AHU & 60°C sanitary HW tank)
- Cam_Cutaway_Xray (55mm elevated cutaway perspective showing HEPA/FCU ceiling grid, chilled-water loop & sanitary HW ring)
"""

import os
import sys
import math
import time
import subprocess
import bpy
import bmesh
from mathutils import Vector

REPO_ROOT = "/Users/devwaghela/JIVO DESK/Claude-code-Cloud"
STANDARD_DIR = os.path.join(REPO_ROOT, "assets", "standard")
OUT_DIR = os.path.join(STANDARD_DIR, "set_hospital_ward")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.07, 0.09, 0.11, 1.0)
        bg.inputs["Strength"].default_value = 0.65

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

def build_hospital_ward_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Hospital_Ward")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    clinical_coll = bpy.data.collections.new("Clinical_Equipment")
    mep_coll = bpy.data.collections.new("MEP_Cleanroom_HVAC")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(clinical_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials per Variant ------------------
    if variant_idx == 0:
        # 0: Clinical Biophilic Day
        mat_floor_ward = make_pbr_material("M_Floor_VinylSage", (0.72, 0.78, 0.75, 1.0), roughness=0.32)
        mat_floor_corr = make_pbr_material("M_Floor_VinylGrey", (0.82, 0.84, 0.83, 1.0), roughness=0.30)
        mat_wall = make_pbr_material("M_Wall_HygienicWhite", (0.93, 0.94, 0.93, 1.0), roughness=0.65)
        mat_headwall = make_pbr_material("M_Headwall_TealBand", (0.52, 0.68, 0.72, 1.0), roughness=0.45)
        mat_mullion = make_pbr_material("M_Alum_SilverAnodized", (0.78, 0.80, 0.82, 1.0), metallic=0.75, roughness=0.3)
        mat_glass = make_pbr_material("M_Glass_Observation", (0.92, 0.97, 0.99, 1.0), roughness=0.03, transmission=0.92)
        mat_ceiling = make_pbr_material("M_Ceiling_CleanroomTile", (0.95, 0.96, 0.96, 1.0), roughness=0.8)
        sun_color = (1.0, 0.97, 0.92)
        sun_strength = 4.2
        sun_elev, sun_azim = 42.0, 150.0
        panel_strength = 230.0

        v_bed = "electric_icu_multisection"
        v_curtain = "ceiling_track_antimicrobial"
        v_nurse = "curved_modular_reception"
        v_ahu = "STD_ahu__indoor_hygienic_cleanroom_ahu"
        v_fcu = "STD_fcu_ducted__high_static"
        v_washroom = "STD_washroom_row__commercial_3cubicle_phenolic"
        v_scrub = "STD_washroom_row__sensor_faucet_corian_trough"

    elif variant_idx == 1:
        # 1: Acute ICU Night Watch
        mat_floor_ward = make_pbr_material("M_Floor_VinylSlate", (0.42, 0.46, 0.50, 1.0), roughness=0.28)
        mat_floor_corr = make_pbr_material("M_Floor_VinylDark", (0.35, 0.38, 0.42, 1.0), roughness=0.28)
        mat_wall = make_pbr_material("M_Wall_CoolGrey", (0.75, 0.78, 0.82, 1.0), roughness=0.65)
        mat_headwall = make_pbr_material("M_Headwall_DeepBlue", (0.25, 0.38, 0.52, 1.0), roughness=0.4)
        mat_mullion = make_pbr_material("M_Steel_Brushed", (0.65, 0.68, 0.70, 1.0), metallic=0.85, roughness=0.35)
        mat_glass = make_pbr_material("M_Glass_ClearICU", (0.90, 0.95, 0.98, 1.0), roughness=0.04, transmission=0.90)
        mat_ceiling = make_pbr_material("M_Ceiling_Cleanroom", (0.85, 0.87, 0.89, 1.0), roughness=0.8)
        sun_color = (0.45, 0.58, 0.90)
        sun_strength = 0.6
        sun_elev, sun_azim = 6.0, 210.0
        panel_strength = 160.0

        v_bed = "electric_icu_multisection"
        v_curtain = "u_shaped_privacy_cubicle"
        v_nurse = "linear_service_counter"
        v_ahu = "STD_ahu__indoor_hygienic_cleanroom_ahu"
        v_fcu = "STD_fcu_ducted__slim"
        v_washroom = "STD_washroom_row__commercial_3cubicle_phenolic"
        v_scrub = "STD_washroom_row__sensor_faucet_corian_trough"

    else:
        # 2: Pediatric / General Recovery Noon
        mat_floor_ward = make_pbr_material("M_Floor_VinylWarmBeige", (0.84, 0.80, 0.72, 1.0), roughness=0.35)
        mat_floor_corr = make_pbr_material("M_Floor_VinylCream", (0.88, 0.85, 0.78, 1.0), roughness=0.32)
        mat_wall = make_pbr_material("M_Wall_WarmChalk", (0.95, 0.94, 0.91, 1.0), roughness=0.7)
        mat_headwall = make_pbr_material("M_Headwall_SoftMint", (0.62, 0.78, 0.72, 1.0), roughness=0.45)
        mat_mullion = make_pbr_material("M_Alum_WhitePowder", (0.90, 0.90, 0.90, 1.0), metallic=0.3, roughness=0.35)
        mat_glass = make_pbr_material("M_Glass_Clear", (0.95, 0.98, 1.0, 1.0), roughness=0.03, transmission=0.93)
        mat_ceiling = make_pbr_material("M_Ceiling_White", (0.96, 0.96, 0.95, 1.0), roughness=0.85)
        sun_color = (1.0, 0.98, 0.94)
        sun_strength = 5.2
        sun_elev, sun_azim = 62.0, 165.0
        panel_strength = 260.0

        v_bed = "manual_general_ward"
        v_curtain = "mobile_folding_screen"
        v_nurse = "curved_modular_reception"
        v_ahu = "STD_ahu__compact_ceiling_suspended_ahu"
        v_fcu = "STD_fcu_ducted__high_static"
        v_washroom = "STD_washroom_row__commercial_3cubicle_phenolic"
        v_scrub = "STD_washroom_row__sensor_faucet_corian_trough"

    # MEP & Medical Gas Materials
    mat_chw_supply = make_pbr_material("M_Pipe_CHW_Supply_Blue", (0.06, 0.28, 0.80, 1.0), roughness=0.35)
    mat_chw_return = make_pbr_material("M_Pipe_CHW_Return_Cyan", (0.10, 0.58, 0.75, 1.0), roughness=0.35)
    mat_hw_sanitary = make_pbr_material("M_Pipe_Sanitary60C_Red", (0.82, 0.10, 0.10, 1.0), roughness=0.35)
    mat_med_oxygen = make_pbr_material("M_Pipe_MedGas_Copper", (0.85, 0.55, 0.30, 1.0), metallic=0.85, roughness=0.25)
    mat_duct_galv = make_pbr_material("M_Duct_HygienicSteel", (0.76, 0.78, 0.80, 1.0), metallic=0.7, roughness=0.35)
    mat_light_clean = make_pbr_material("M_LED_Cleanroom_4500K", (1.0, 1.0, 1.0, 1.0), emission_color=(0.96, 0.99, 1.0, 1.0), emission_strength=14.0)

    # ------------------ Architectural Envelope (16.0m x 10.0m = 160.0 m²) ------------------
    # Ward Floor Slab (X: -8.0 to +8.0, Y: -5.0 to +5.0)
    create_box_mesh("Floor_Slab_Ward", arch_coll, (-8.0, -5.0, -0.15), (8.0, 5.0, 0.0), mat_floor_ward)
    # South Supervision Corridor & Nurse Station Floor Inlay (Y: -5.0 to -1.2)
    create_box_mesh("Floor_Corridor_Inlay", arch_coll, (-7.95, -4.95, 0.001), (7.95, -1.2, 0.008), mat_floor_corr)
    # Structural Ceiling Soffit at Z = 3.60m
    create_box_mesh("Structural_Soffit", arch_coll, (-8.0, -5.0, 3.60), (8.0, 5.0, 3.75), mat_ceiling)

    # Perimeter Walls
    # North Wall (Patient Headwall Side): Y = +5.0 to +5.2
    create_box_mesh("Wall_North_PatientHeadwall", arch_coll, (-8.0, 5.0, 0.0), (8.0, 5.2, 3.6), mat_wall)
    # East Wall (Daylight Windows at end of Ward & Corridor): X = +8.0 to +8.2
    create_box_mesh("Wall_East_Sill", arch_coll, (8.0, -5.0, 0.0), (8.2, 5.0, 0.95), mat_wall)
    create_box_mesh("Wall_East_Header", arch_coll, (8.0, -5.0, 2.80), (8.2, 5.0, 3.60), mat_wall)
    create_box_mesh("Window_East_Glass", arch_coll, (8.02, -4.8, 0.95), (8.06, 4.8, 2.80), mat_glass)
    # South Wall (Corridor Daylight Ribbon Windows): Y = -5.2 to -5.0
    create_box_mesh("Wall_South_Sill", arch_coll, (-8.0, -5.2, 0.0), (8.0, -5.0, 1.05), mat_wall)
    create_box_mesh("Wall_South_Header", arch_coll, (-8.0, -5.2, 2.75), (8.0, -5.0, 3.60), mat_wall)
    create_box_mesh("Window_South_Glass", arch_coll, (-4.0, -5.06, 1.05), (7.8, -5.02, 2.75), mat_glass)
    create_box_mesh("Wall_South_SolidWest", arch_coll, (-8.0, -5.2, 1.05), (-4.0, -5.0, 2.75), mat_wall)
    # West Wall (MEP & Scrub Core): X = -8.2 to -8.0
    create_box_mesh("Wall_West_Core", arch_coll, (-8.2, -5.0, 0.0), (-8.0, 5.0, 3.6), mat_wall)

    # ------------------ Internal Clinical Partitions ------------------
    # 1. Medical Gas & Power Headwall Trunking Band along North Wall (X: -3.2 to +7.8, Z: 1.15 to 1.55)
    create_box_mesh("Medical_Headwall_Band", arch_coll, (-3.2, 4.88, 1.05), (7.8, 5.0, 1.65), mat_headwall)
    create_box_mesh("Medical_Gas_Rail", arch_coll, (-3.2, 4.85, 1.32), (7.8, 4.88, 1.38), mat_mullion)

    # 2. Half-Glazed Observation Partition between 4-Bed Ward and Nurse Corridor (Y = -1.2, X from -3.2 to +6.2)
    create_box_mesh("Ward_Corridor_DwarfWall", arch_coll, (-3.2, -1.26, 0.0), (4.8, -1.14, 1.05), mat_wall)
    create_box_mesh("Ward_Corridor_ObsGlass", arch_coll, (-3.2, -1.22, 1.05), (4.8, -1.18, 2.75), mat_glass)
    create_box_mesh("Ward_Corridor_Header", arch_coll, (-3.2, -1.26, 2.75), (8.0, -1.14, 3.60), mat_wall)
    for mx in [-3.2, -1.2, 0.8, 2.8, 4.8]:
        create_box_mesh(f"Obs_Mullion_{mx}", arch_coll, (mx-0.03, -1.27, 0.0), (mx+0.03, -1.13, 2.85), mat_mullion)

    # 3. West Clinical Scrub, Washroom & Duplex MEP Plant Room (X: -8.0 to -3.2)
    # NW MEP Plant Room: X from -8.0 to -3.2, Y from +0.8 to +5.0
    # SW Clinical Scrub & Washroom: X from -8.0 to -3.2, Y from -5.0 to +0.8
    create_box_mesh("Wall_MEP_East", arch_coll, (-3.28, -1.2, 0.0), (-3.15, 5.0, 3.6), mat_wall)
    create_box_mesh("Wall_MEP_Scrub_Divider", arch_coll, (-8.0, 0.75, 0.0), (-3.2, 0.88, 3.6), mat_wall)

    # Cleanroom Suspended Ceiling Plane at Z = 2.90m (leaving MEP plant room open for inspection)
    create_box_mesh("Cleanroom_Ceiling_Ward", arch_coll, (-3.15, -4.9, 2.90), (7.9, 4.9, 2.94), mat_ceiling)

    # ------------------ Linked Standard Kit Components ------------------
    coll_bed = load_component_collection("hospital_bed", v_bed, "Lib_HospitalBed")
    coll_curtain = load_component_collection("ward_curtain", v_curtain, "Lib_WardCurtain")
    coll_nurse = load_component_collection("nurse_station", v_nurse, "Lib_NurseStation")
    coll_ahu = load_component_collection("ahu", v_ahu, "Lib_CleanroomAHU")
    coll_fcu = load_component_collection("fcu_ducted", v_fcu, "Lib_FCUDucted")
    coll_cassette = load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")
    coll_washroom = load_component_collection("washroom_row", v_washroom, "Lib_WashroomRow")
    coll_scrub = load_component_collection("washroom_row", v_scrub, "Lib_ScrubTrough")
    coll_avitor = load_component_collection("avitor", "STD_avitor__5tr_closed", "Lib_Avitor5TR")
    coll_tank = load_component_collection("hw_tank", "STD_hw_tank__L500", "Lib_HWTank500")
    coll_pad = load_component_collection("equipment_pad", "STD_equipment_pad__roof_plinth", "Lib_EquipPad")

    # 1. 4 Patient Bed Bays along North Headwall (Y = 3.3, spaced every 2.6m at X = -1.6, +1.0, +3.6, +6.2)
    bed_x_coords = [-1.6, 1.0, 3.6, 6.2]
    for idx, bx in enumerate(bed_x_coords):
        instance_collection(clinical_coll, coll_bed, f"Inst_HospitalBed_Bay_{idx+1}", (bx, 3.4, 0.0), rot_z=0.0)

    # 2. 3 Antimicrobial Privacy Curtains between the 4 Patient Bays (X = -0.3, +2.3, +4.9)
    curtain_x_coords = [-0.3, 2.3, 4.9]
    for idx, cx in enumerate(curtain_x_coords):
        instance_collection(clinical_coll, coll_curtain, f"Inst_WardCurtain_{idx+1}", (cx, 3.2, 0.0), rot_z=math.pi*0.5)

    # 3. Central Nurses' Station in South Supervision Corridor (X = 1.8, Y = -3.2)
    instance_collection(clinical_coll, coll_nurse, "Inst_NurseStation_Main", (1.8, -3.2, 0.01), rot_z=math.pi)

    # 4. Clinical Scrub Sinks & Inpatient Washroom Block (SW Zone: X = -5.6, Y = -4.2 to 0.2)
    instance_collection(clinical_coll, coll_scrub, "Inst_Surgical_Scrub_Trough", (-4.2, -0.2, 0.0), rot_z=0.0)
    instance_collection(clinical_coll, coll_washroom, "Inst_Washroom_Cubicles", (-6.2, -4.1, 0.0), rot_z=math.pi)

    # ------------------ MEP Plant & Duplex AVITOR Water-Based Loop ------------------
    # Duplex AVITOR 5 TR Heat Pump Units (N+1 Clinical Redundancy) in NW Plant Room
    instance_collection(mep_coll, coll_pad, "Inst_Pad_AVITOR_1", (-6.8, 3.8, 0.0), rot_z=0.0)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_Duplex_A", (-6.8, 3.8, 0.12), rot_z=0.0)

    instance_collection(mep_coll, coll_pad, "Inst_Pad_AVITOR_2", (-5.2, 3.8, 0.0), rot_z=0.0)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_Duplex_B", (-5.2, 3.8, 0.12), rot_z=0.0)

    # 500L Anti-Legionella 60 °C Sanitary Hot Water Storage Tank
    instance_collection(mep_coll, coll_pad, "Inst_Pad_HWTank_500L", (-4.0, 3.8, 0.0), rot_z=0.0)
    instance_collection(mep_coll, coll_tank, "Inst_HWTank_500L", (-4.0, 3.8, 0.12), rot_z=0.0)

    # Hygienic Cleanroom AHU in Plant Room (X = -6.0, Y = 1.8)
    instance_collection(mep_coll, coll_ahu, "Inst_Hygienic_Cleanroom_AHU", (-6.0, 1.8, 0.0), rot_z=0.0)

    # 2x Ceiling-Concealed Ducted FCUs above Corridor + 4x 4-Way Cassettes above Patient Ward & Corridor
    instance_collection(mep_coll, coll_fcu, "Inst_FCU_Ducted_West", (-1.0, -2.5, 3.15), rot_z=0.0)
    instance_collection(mep_coll, coll_fcu, "Inst_FCU_Ducted_East", (4.5, -2.5, 3.15), rot_z=0.0)

    cassette_locs = [
        (-0.3, 1.8, 2.90),  # Ward West bays
        (4.9, 1.8, 2.90),   # Ward East bays
        (-0.5, -3.0, 2.90), # Nurse station West
        (4.5, -3.0, 2.90)   # Nurse station East
    ]
    for idx, (cx, cy, cz) in enumerate(cassette_locs):
        instance_collection(mep_coll, coll_cassette, f"Inst_Cassette4Way_{idx+1}", (cx, cy, cz), rot_z=0.0)

    # Hygienic Galvanized Supply Air Duct from Cleanroom AHU across Ward Plenum (Z = 3.30m)
    create_box_mesh("Hygienic_Supply_Duct_Main", mep_coll, (-6.0, 1.55, 3.22), (6.2, 2.05, 3.46), mat_duct_galv)

    # 1. Duplex Chilled-Water Supply Header (Blue Ø50mm, 100% Water-Based, Zero Toxic Refrigerant in Patient Ward)
    chw_supply_pts = [
        Vector((-6.8, 3.8, 1.25)),
        Vector((-6.8, 3.8, 3.15)),
        Vector((-5.2, 3.8, 3.15)), # Joins Duplex B header
        Vector((-0.3, 3.8, 3.15)),
        Vector((-0.3, 1.8, 3.15)), # Cassette 1
        Vector((4.9, 1.8, 3.15)),  # Cassette 2
        Vector((4.9, -2.8, 3.15)), # Corridor FCU & Cassette 4
        Vector((-0.8, -2.8, 3.15)) # Corridor FCU & Cassette 3
    ]
    create_pipe("MEP_CHW_Supply_Loop", mep_coll, chw_supply_pts, radius=0.025, mat=mat_chw_supply)

    # 2. Duplex Chilled-Water Return Header (Cyan Ø50mm)
    chw_return_pts = [
        Vector((-0.8, -2.8, 3.06)),
        Vector((4.9, -2.8, 3.06)),
        Vector((4.9, 1.8, 3.06)),
        Vector((-0.3, 1.8, 3.06)),
        Vector((-0.3, 3.6, 3.06)),
        Vector((-6.0, 3.6, 3.06)),
        Vector((-6.0, 1.8, 3.06)), # Feeds Cleanroom AHU cooling coil
        Vector((-6.0, 1.8, 1.20))
    ]
    create_pipe("MEP_CHW_Return_Loop", mep_coll, chw_return_pts, radius=0.025, mat=mat_chw_return)

    # 3. 60 °C Anti-Legionella Sanitary Hot Water Ring Main (Red Ø32mm) feeding Scrub Sinks & Washrooms
    hw_sanitary_pts = [
        Vector((-4.0, 3.8, 1.65)),
        Vector((-4.0, 3.8, 3.24)),
        Vector((-4.0, -0.2, 3.24)),
        Vector((-4.0, -4.1, 3.24)),
        Vector((-6.2, -4.1, 3.24)),
        Vector((-6.2, -4.1, 0.85))
    ]
    create_pipe("MEP_Sanitary60C_HotWater_Ring", mep_coll, hw_sanitary_pts, radius=0.018, mat=mat_hw_sanitary)

    # 4. Medical Oxygen / Vacuum Copper Pipeline (Copper Ø22mm) feeding Patient Headwall Trunking
    med_gas_pts = [
        Vector((-3.5, 4.92, 3.02)),
        Vector((-3.5, 4.92, 1.35)),
        Vector((7.5, 4.92, 1.35))
    ]
    create_pipe("MEP_MedicalGas_Headwall_Line", mep_coll, med_gas_pts, radius=0.012, mat=mat_med_oxygen)

    # ------------------ Cleanroom Sealed LED Lighting & Sunlight ------------------
    light_positions = [
        (-1.6, 2.5), (1.0, 2.5), (3.6, 2.5), (6.2, 2.5),
        (-1.6, 0.2), (1.0, 0.2), (3.6, 0.2), (6.2, 0.2),
        (-1.5, -3.0), (1.8, -3.0), (5.0, -3.0),
        (-5.5, 2.8), (-5.5, -2.0)
    ]
    for i, (lx, ly) in enumerate(light_positions):
        create_box_mesh(f"Cleanroom_LED_{i}", lights_coll, (lx-0.28, ly-0.55, 2.89), (lx+0.28, ly+0.55, 2.905), mat_light_clean)
        pl = bpy.data.lights.new(f"Ward_Light_{i}", "POINT")
        pl.energy = panel_strength
        pl.color = (0.96, 0.99, 1.0)
        pl.shadow_soft_size = 0.45
        pl_ob = bpy.data.objects.new(f"Ward_Light_{i}", pl)
        pl_ob.location = (lx, ly, 2.78)
        lights_coll.objects.link(pl_ob)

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

    # 1. Cam_Hero_Ward_Bays: 32mm wide view across the 4 inpatient bed bays and privacy curtains
    c1 = create_cam("Cam_Hero_Ward_Bays", (-2.6, -0.6, 1.62), (3.2, 3.0, 1.15), focal_len=32.0)
    # 2. Cam_Nurse_Station_Corridor: 35mm view along clinical corridor past central nurse station toward ward observation glass
    c2 = create_cam("Cam_Nurse_Station_Corridor", (-2.8, -3.8, 1.58), (2.8, -1.8, 1.20), focal_len=35.0)
    # 3. Cam_Patient_Bay_Detail: 45mm close framing of single ICU bed bay, medical gas headwall & ceiling cassette
    c3 = create_cam("Cam_Patient_Bay_Detail", (1.2, 0.2, 1.52), (1.0, 3.6, 1.15), focal_len=45.0)
    # 4. Cam_Plant_Duplex_MEP: 38mm technical view of duplex AVITOR 5 TR units, cleanroom AHU & 500L sanitary HW tank
    c4 = create_cam("Cam_Plant_Duplex_MEP", (-3.5, 1.3, 1.58), (-5.8, 3.5, 1.20), focal_len=38.0)
    # 5. Cam_Cutaway_Xray: 55mm elevated cutaway perspective showing AHU ducting, chilled-water loop & 4-bed ward layout
    c5 = create_cam("Cam_Cutaway_Xray", (-13.0, -11.5, 8.5), (0.0, 0.2, 1.2), focal_len=55.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_hospital_ward_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Ward_Bays", "Cam_Nurse_Station_Corridor", "Cam_Plant_Duplex_MEP"]

    sc.render.resolution_x = 720
    sc.render.resolution_y = 720

    print("=== Rendering 3:1 Contact Sheet for set_hospital_ward ===")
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

    return total_time

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("Building set_hospital_ward scene...")
    sc = build_hospital_ward_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_hospital_ward.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_hospital_ward.glb")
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

    spec_content = f"""# Asset Specification: `set_hospital_ward` (Clinical Inpatient Hospital Ward Set)

- **Asset ID:** `set_hospital_ward` (#107)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Healthcare & Clinical Ward)
- **Floor Area:** ~1,720 sq ft / 160.0 m² (16.0 m x 10.0 m clinical floor plate, 3.6 m slab-to-soffit height, 2.90 m sealed cleanroom ceiling)
- **Output Files:**
  - `set_hospital_ward.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_hospital_ward.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances)

---

## Clinical Layout & Healthcare Ergonomics
1. **4-Bed Inpatient / Step-Down ICU Ward (North-East Zone, ~70 m²):**
   - 4x multi-section electric hospital beds (`hospital_bed__electric_icu_multisection`) aligned against an integrated medical gas and power headwall trunking system (oxygen, medical air, vacuum, emergency power).
   - 3x ceiling-suspended antimicrobial privacy curtain partitions (`ward_curtain__ceiling_track_antimicrobial`) separating individual patient bays with 2.6 m clinical clearance per bed.
2. **Central Nurses' Station & Observation Corridor (South-East Zone, ~42 m²):**
   - Half-glazed observation partition allowing continuous direct line-of-sight from the central curved nurses' station (`nurse_station__curved_modular_reception`) to all 4 patient beds.
   - Daylight ribbon windows along the South corridor wall.
3. **Surgical Scrub & Patient Washroom Zone (SW Core, ~24 m²):**
   - Sensor-operated Corian clinical scrub trough (`washroom_row__sensor_faucet_corian_trough`) at the ward entry + accessible phenolic washroom stalls (`washroom_row__commercial_3cubicle_phenolic`).
4. **Duplex MEP & Hygienic Cleanroom Plant Room (NW Core, ~24 m²):**
   - Houses duplex AVITOR 5 TR units (2x `avitor__5tr_closed` for N+1 critical healthcare redundancy), a 500 L anti-Legionella hot-water storage cylinder (`hw_tank__L500`), and an indoor hygienic cleanroom AHU (`ahu__indoor_hygienic_cleanroom_ahu`).

---

## AVITOR Healthcare HVAC & Sanitary Hot-Water Advantage
- **Zero Toxic/Flammable Refrigerant in Patient Rooms:** Conventional VRF systems pipe high-pressure R410A or mildly flammable A2L R32 refrigerant directly into patient rooms where immobile patients cannot self-evacuate during a leak (strictly restricted under ASHRAE 15 / EN 378). AVITOR circulates **100% pure chilled water** (blue/cyan Ø50 mm loop) to the hygienic AHU cooling coil, 2x high-static ducted FCUs (`fcu_ducted__high_static`), and 4x 4-way ceiling cassettes (`cassette_4way`).
- **Continuous 60 °C Anti-Legionella Sanitary Hot Water:** Heat rejected from ward dehumidification and cooling is recovered into the 500 L storage tank (`hw_tank__L500`), maintaining a pasteurized ≥60 °C sanitary hot-water ring main (red Ø32 mm) feeding clinical scrub sinks and patient showers.

---

## 3 Production Variants
1. `clinical_biophilic_day` (Variant 0):
   - Pale sage antibacterial homogeneous vinyl flooring, teal headwall band, curved nurses' station, 5000K natural daylight.
2. `acute_icu_night_watch` (Variant 1):
   - Slate grey medical vinyl, deep blue headwall, U-shaped cubicle curtains, linear nurses' counter, dimmed night-watch illumination.
3. `pediatric_warm_recovery` (Variant 2):
   - Warm beige vinyl flooring, soft mint headwall band, general ward beds, mobile folding privacy screens, bright noon sunlight.

---

## 5 Named Production Cameras
- `Cam_Hero_Ward_Bays`: 32mm wide view across the 4 inpatient bed bays and antimicrobial privacy curtains.
- `Cam_Nurse_Station_Corridor`: 35mm perspective along the clinical corridor past the central nurses' station toward the ward observation glass.
- `Cam_Patient_Bay_Detail`: 45mm close framing of a single ICU bed bay, medical gas headwall, and overhead 4-way cassette.
- `Cam_Plant_Duplex_MEP`: 38mm technical view of the duplex AVITOR 5 TR units, hygienic cleanroom AHU, and 500L 60 °C sanitary hot water tank.
- `Cam_Cutaway_Xray`: 55mm elevated cutaway perspective showing the HEPA/FCU ceiling grid, chilled-water loop, and 60 °C sanitary hot water ring.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_hospital_ward Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
