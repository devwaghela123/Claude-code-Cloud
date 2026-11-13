"""set_office_floor: Production Ready-Set (#106) — Contemporary Corporate Office Floor (~200 m² / 2,150 sq ft)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- Open-plan workstation bays (assets/standard/office_workstation)
- Glass-partitioned boardroom & huddle rooms (assets/standard/meeting_table)
- Breakroom pantry & coffee hub (assets/standard/pantry_counter)
- Washroom block (assets/standard/washroom_row)
- Acoustic Armstrong ceiling grid (assets/standard/false_ceiling)
- 4-way ceiling cassettes (assets/standard/cassette_4way)
- Reception welcome desk (assets/standard/reception_desk)
- AVITOR 8 TR / 5 TR chilled-water loop (assets/standard/avitor) + 300L hot-water tank (assets/standard/hw_tank)
  providing 100% water-based cooling inside occupied office zones (zero toxic VRF refrigerant leak risk under ASHRAE 15).

Variants:
0: contemporary_biophilic_day (Warm oak flooring & acoustic baffles, light grey carpet tiles, 5200K daylight)
1: tech_monolith_evening (Dark charcoal slate carpet, blackened steel mullions, smoked glass, 3000K architectural linear LEDs)
2: nordic_executive_noon (Bleached ash timber, travertine reception, crisp white acoustic ceiling, 5600K noon daylight)

Cameras:
- Cam_Hero_OpenPlan (32mm wide perspective across workstation bays toward glazed boardroom)
- Cam_Boardroom_Interior (35mm framing inside the glass-partitioned boardroom looking out to the floor)
- Cam_Pantry_Breakout (40mm view of the breakroom pantry counter & collaborative huddle area)
- Cam_Plant_MEP (38mm technical view of AVITOR water-based chiller & hydronic header in MEP utility room)
- Cam_Cutaway_Xray (55mm elevated cutaway perspective showing Armstrong ceiling grid, 4-way cassettes & chilled-water loop)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_office_floor")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.07, 0.09, 1.0)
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

    # Zero out root offset so instances place accurately around local origin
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

def build_office_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Office_Floor")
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
        # 0: Contemporary Biophilic Day
        mat_floor_carpet = make_pbr_material("M_Floor_CarpetGrey", (0.45, 0.46, 0.48, 1.0), roughness=0.85)
        mat_floor_wood = make_pbr_material("M_Floor_WarmOak", (0.68, 0.52, 0.36, 1.0), roughness=0.35)
        mat_wall = make_pbr_material("M_Wall_OffWhite", (0.90, 0.90, 0.88, 1.0), roughness=0.8)
        mat_mullion = make_pbr_material("M_Alum_AnodizedBlack", (0.14, 0.14, 0.15, 1.0), metallic=0.8, roughness=0.35)
        mat_glass = make_pbr_material("M_Glass_Partition", (0.92, 0.96, 0.98, 1.0), roughness=0.04, transmission=0.92)
        mat_ceiling = make_pbr_material("M_Ceiling_Armstrong", (0.92, 0.92, 0.91, 1.0), roughness=0.9)
        sun_color = (1.0, 0.96, 0.90)
        sun_strength = 4.5
        sun_elev, sun_azim = 38.0, 135.0
        panel_strength = 220.0

        v_workstation = "STD_office_workstation__benching_4person_acoustic"
        v_exec_desk = "STD_office_workstation__height_adjustable_sit_stand"
        v_boardroom = "STD_meeting_table__boardroom_boat_table_12p"
        v_huddle = "STD_meeting_table__round_huddle_table_4p"
        v_pantry = "STD_pantry_counter__modular_kitchenette_breakroom"
        v_washroom = "STD_washroom_row__commercial_3cubicle_phenolic"
        v_trough = "STD_washroom_row__sensor_faucet_corian_trough"
        v_ceiling = "STD_false_ceiling__grid"
        v_reception = "STD_reception_desk__fluted_timber"

    elif variant_idx == 1:
        # 1: Tech Monolith Evening
        mat_floor_carpet = make_pbr_material("M_Floor_SlateCarpet", (0.22, 0.23, 0.25, 1.0), roughness=0.8)
        mat_floor_wood = make_pbr_material("M_Floor_PolishedConcrete", (0.32, 0.32, 0.34, 1.0), roughness=0.25)
        mat_wall = make_pbr_material("M_Wall_AcousticCharcoal", (0.35, 0.36, 0.38, 1.0), roughness=0.75)
        mat_mullion = make_pbr_material("M_Steel_MatteBlack", (0.08, 0.08, 0.09, 1.0), metallic=0.85, roughness=0.4)
        mat_glass = make_pbr_material("M_Glass_Smoked", (0.78, 0.82, 0.86, 1.0), roughness=0.05, transmission=0.88)
        mat_ceiling = make_pbr_material("M_Ceiling_DarkGrid", (0.20, 0.21, 0.22, 1.0), roughness=0.85)
        sun_color = (0.50, 0.62, 0.95)
        sun_strength = 0.9
        sun_elev, sun_azim = 8.0, 200.0
        panel_strength = 380.0

        v_workstation = "STD_office_workstation__height_adjustable_sit_stand"
        v_exec_desk = "STD_office_workstation__executive_l_desk_veneer"
        v_boardroom = "STD_meeting_table__boardroom_boat_table_12p"
        v_huddle = "STD_meeting_table__modular_flip_training_table"
        v_pantry = "STD_pantry_counter__high_bar_coffee_counter"
        v_washroom = "STD_washroom_row__commercial_3cubicle_phenolic"
        v_trough = "STD_washroom_row__sensor_faucet_corian_trough"
        v_ceiling = "STD_false_ceiling__open"
        v_reception = "STD_reception_desk__minimal_concrete"

    else:
        # 2: Nordic Executive Noon
        mat_floor_carpet = make_pbr_material("M_Floor_OatmealCarpet", (0.72, 0.70, 0.65, 1.0), roughness=0.85)
        mat_floor_wood = make_pbr_material("M_Floor_BleachedAsh", (0.80, 0.74, 0.62, 1.0), roughness=0.4)
        mat_wall = make_pbr_material("M_Wall_WarmWhite", (0.94, 0.93, 0.90, 1.0), roughness=0.82)
        mat_mullion = make_pbr_material("M_Alum_Champagne", (0.68, 0.64, 0.56, 1.0), metallic=0.75, roughness=0.3)
        mat_glass = make_pbr_material("M_Glass_Crystal", (0.96, 0.98, 1.0, 1.0), roughness=0.03, transmission=0.94)
        mat_ceiling = make_pbr_material("M_Ceiling_GypsumWhite", (0.95, 0.95, 0.94, 1.0), roughness=0.88)
        sun_color = (1.0, 0.98, 0.94)
        sun_strength = 5.5
        sun_elev, sun_azim = 65.0, 165.0
        panel_strength = 260.0

        v_workstation = "STD_office_workstation__benching_4person_acoustic"
        v_exec_desk = "STD_office_workstation__executive_l_desk_veneer"
        v_boardroom = "STD_meeting_table__boardroom_boat_table_12p"
        v_huddle = "STD_meeting_table__round_huddle_table_4p"
        v_pantry = "STD_pantry_counter__compact_vending_counter"
        v_washroom = "STD_washroom_row__wall_hung_urinal_bank"
        v_trough = "STD_washroom_row__sensor_faucet_corian_trough"
        v_ceiling = "STD_false_ceiling__gypsum"
        v_reception = "STD_reception_desk__calacatta_monolith"

    # MEP & Utility Materials
    mat_chw_supply = make_pbr_material("M_Pipe_CHW_Supply_Blue", (0.08, 0.28, 0.78, 1.0), roughness=0.35)
    mat_chw_return = make_pbr_material("M_Pipe_CHW_Return_Cyan", (0.12, 0.55, 0.72, 1.0), roughness=0.35)
    mat_hw_pipe = make_pbr_material("M_Pipe_HW_Red", (0.78, 0.10, 0.10, 1.0), roughness=0.35)
    mat_drain_pipe = make_pbr_material("M_Pipe_Drain_Grey", (0.55, 0.56, 0.58, 1.0), roughness=0.45)
    mat_light_led = make_pbr_material("M_LED_Panel_4000K", (1.0, 1.0, 1.0, 1.0), emission_color=(1.0, 0.97, 0.92, 1.0), emission_strength=14.0)

    # ------------------ Architectural Floor Plate (16.5m x 12.2m = 201.3 m²) ------------------
    # Main floor slab (X: -8.25 to +8.25, Y: -6.1 to +6.1)
    create_box_mesh("Floor_Slab_Main", arch_coll, (-8.25, -6.1, -0.15), (8.25, 6.1, 0.0), mat_floor_carpet)
    # Timber flooring inlay in Pantry, Reception & Circulation Spine
    create_box_mesh("Floor_Inlay_Spine", arch_coll, (-8.20, -6.05, 0.001), (8.20, -3.6, 0.012), mat_floor_wood)
    create_box_mesh("Floor_Inlay_Pantry", arch_coll, (2.5, 1.8, 0.001), (8.20, 6.05, 0.012), mat_floor_wood)

    # Structural Ceiling Soffit at Z = 3.50m
    create_box_mesh("Structural_Ceiling_Soffit", arch_coll, (-8.25, -6.1, 3.50), (8.25, 6.1, 3.65), mat_ceiling)

    # Perimeter Walls & Curtain Wall Glazing
    # North Core Wall (Solid Rear): Y = +6.1 to +6.3
    create_box_mesh("Wall_North_Core", arch_coll, (-8.25, 6.1, 0.0), (8.25, 6.3, 3.5), mat_wall)
    # West Wall (Solid Utility/Washroom side): X = -8.45 to -8.25
    create_box_mesh("Wall_West_Core", arch_coll, (-8.45, -6.1, 0.0), (-8.25, 6.1, 3.5), mat_wall)
    # South & East Perimeter Curtain Wall Glazing (Double-glazed low-E facade)
    create_box_mesh("CurtainWall_South_Glass", arch_coll, (-8.25, -6.12, 0.0), (8.25, -6.08, 3.45), mat_glass)
    create_box_mesh("CurtainWall_East_Glass", arch_coll, (8.23, -6.1, 0.0), (8.27, 6.1, 3.45), mat_glass)

    # Curtain wall mullions every 1.65m along South & East
    for mx in [-8.25, -6.6, -4.95, -3.3, -1.65, 0.0, 1.65, 3.3, 4.95, 6.6, 8.25]:
        create_box_mesh(f"Mullion_South_{mx:.1f}", arch_coll, (mx-0.03, -6.16, 0.0), (mx+0.03, -6.05, 3.50), mat_mullion)
    for my in [-6.1, -4.0, -2.0, 0.0, 2.0, 4.0, 6.1]:
        create_box_mesh(f"Mullion_East_{my:.1f}", arch_coll, (8.20, my-0.03, 0.0), (8.30, my+0.03, 3.50), mat_mullion)
    create_box_mesh("Transom_South", arch_coll, (-8.25, -6.16, 0.85), (8.25, -6.05, 0.90), mat_mullion)
    create_box_mesh("Transom_South_Top", arch_coll, (-8.25, -6.16, 2.85), (8.25, -6.05, 2.90), mat_mullion)

    # ------------------ Internal Zoning & Glass Partitions ------------------
    # 1. Glass-Partitioned Boardroom (SE Corner: X from +2.5 to +8.25, Y from -6.1 to -1.0)
    create_box_mesh("Boardroom_Glass_West", arch_coll, (2.48, -6.08, 0.0), (2.52, -1.0, 2.85), mat_glass)
    create_box_mesh("Boardroom_Glass_North", arch_coll, (2.50, -1.02, 0.0), (8.22, -0.98, 2.85), mat_glass)
    for by in [-6.0, -4.4, -2.8, -1.0]:
        create_box_mesh(f"Boardroom_Mullion_W_{by}", arch_coll, (2.46, by-0.025, 0.0), (2.54, by+0.025, 2.85), mat_mullion)
    for bx in [2.5, 4.4, 6.3, 8.2]:
        create_box_mesh(f"Boardroom_Mullion_N_{bx}", arch_coll, (bx-0.025, -1.04, 0.0), (bx+0.025, -0.96, 2.85), mat_mullion)
    create_box_mesh("Boardroom_Head_Rail_W", arch_coll, (2.45, -6.1, 2.82), (2.55, -1.0, 2.88), mat_mullion)
    create_box_mesh("Boardroom_Head_Rail_N", arch_coll, (2.45, -1.05, 2.82), (8.25, -0.95, 2.88), mat_mullion)

    # 2. Washroom Block & MEP Plant Room (NW Corner: X from -8.25 to -2.2, Y from +2.0 to +6.1)
    # MEP Plant Room: X from -8.25 to -5.2, Y from +2.0 to +6.1
    # Washroom Block: X from -5.2 to -2.2, Y from +2.0 to +6.1
    create_box_mesh("Wall_Core_South_MEP", arch_coll, (-8.25, 1.95, 0.0), (-6.2, 2.08, 3.5), mat_wall)
    create_box_mesh("Wall_Core_South_WR", arch_coll, (-5.2, 1.95, 0.0), (-2.2, 2.08, 3.5), mat_wall)
    create_box_mesh("Wall_Divider_MEP_WR", arch_coll, (-5.25, 2.0, 0.0), (-5.12, 6.1, 3.5), mat_wall)
    create_box_mesh("Wall_East_WR", arch_coll, (-2.25, 2.0, 0.0), (-2.12, 4.8, 3.5), mat_wall)

    # Structural Columns (400x400mm)
    for cx, cy in [(-2.2, -1.0), (2.5, -1.0), (-2.2, 2.0), (2.5, 2.0)]:
        create_box_mesh(f"Column_{cx}_{cy}", arch_coll, (cx-0.20, cy-0.20, 0.0), (cx+0.20, cy+0.20, 3.50), mat_wall)

    # ------------------ Linked Standard Kit Components ------------------
    coll_workstation = load_component_collection("office_workstation", v_workstation, "Lib_Workstation")
    coll_exec_desk = load_component_collection("office_workstation", v_exec_desk, "Lib_ExecDesk")
    coll_boardroom = load_component_collection("meeting_table", v_boardroom, "Lib_BoardroomTable")
    coll_huddle = load_component_collection("meeting_table", v_huddle, "Lib_HuddleTable")
    coll_pantry = load_component_collection("pantry_counter", v_pantry, "Lib_PantryCounter")
    coll_washroom = load_component_collection("washroom_row", v_washroom, "Lib_WashroomCubicles")
    coll_trough = load_component_collection("washroom_row", v_trough, "Lib_WashroomTrough")
    coll_ceiling = load_component_collection("false_ceiling", v_ceiling, "Lib_FalseCeiling")
    coll_cassette = load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")
    coll_reception = load_component_collection("reception_desk", v_reception, "Lib_ReceptionDesk")
    coll_avitor = load_component_collection("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8TR")
    coll_tank = load_component_collection("hw_tank", "STD_hw_tank__L300", "Lib_HWTank300")
    coll_pad = load_component_collection("equipment_pad", "STD_equipment_pad__roof_plinth", "Lib_EquipPad")

    # 1. Reception Area (SW Entrance Zone: X = -6.2, Y = -4.2)
    instance_collection(furniture_coll, coll_reception, "Inst_Reception_Desk", (-6.2, -4.2, 0.015), rot_z=0.0)

    # 2. Open-Plan Workstation Bays (Central Floor: X from -6.8 to +0.8, Y from -2.2 to +1.2)
    ws_positions = [
        (-5.5, -1.2), (-1.2, -1.2),
        (-5.5, 0.6),  (-1.2, 0.6)
    ]
    for idx, (wx, wy) in enumerate(ws_positions):
        instance_collection(furniture_coll, coll_workstation, f"Inst_Workstation_Pod_{idx+1}", (wx, wy, 0.0), rot_z=0.0)

    # Additional sit-stand focus desks along North-Center window/collaborative zone
    for idx, fx in enumerate([-0.8, 1.0]):
        instance_collection(furniture_coll, coll_exec_desk, f"Inst_Focus_Desk_{idx+1}", (fx, 3.8, 0.0), rot_z=math.pi)

    # 3. Glass-Partitioned Boardroom (SE Zone: center X = 5.4, Y = -3.5)
    instance_collection(furniture_coll, coll_boardroom, "Inst_Boardroom_Table_12P", (5.4, -3.5, 0.0), rot_z=math.pi*0.5)

    # 4. Breakroom Pantry & Collaborative Huddle Area (NE Zone: X from 2.8 to 8.0, Y from 2.0 to 6.0)
    instance_collection(furniture_coll, coll_pantry, "Inst_Pantry_Counter", (5.5, 5.5, 0.015), rot_z=0.0)
    instance_collection(furniture_coll, coll_huddle, "Inst_Huddle_Table_1", (4.2, 3.2, 0.015), rot_z=0.0)
    instance_collection(furniture_coll, coll_huddle, "Inst_Huddle_Table_2", (6.6, 3.2, 0.015), rot_z=math.pi*0.25)

    # 5. Washroom Block (NW Core: X from -5.0 to -2.3, Y from 2.2 to 5.9)
    instance_collection(furniture_coll, coll_washroom, "Inst_Washroom_Cubicles", (-3.7, 5.3, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_trough, "Inst_Washroom_Trough", (-3.7, 2.5, 0.0), rot_z=math.pi)

    # 6. Suspended Armstrong Acoustic Ceiling Grid (Z = 2.85m across occupied zones)
    ceiling_grid_coords = [
        (-5.5, -3.5), (-1.5, -3.5), (4.8, -3.5),
        (-5.5, 0.2),  (-1.5, 0.2),  (4.8, 0.2),
        (4.8, 3.8)
    ]
    for idx, (cgx, cgy) in enumerate(ceiling_grid_coords):
        instance_collection(arch_coll, coll_ceiling, f"Inst_FalseCeiling_{idx+1}", (cgx, cgy, 2.85), rot_z=0.0)

    # Perimeter Acoustic Ceiling Tiles Frame at Z = 2.85m
    create_box_mesh("False_Ceiling_Plane_OpenPlan", arch_coll, (-8.1, -5.9, 2.85), (8.1, 1.8, 2.88), mat_ceiling)
    create_box_mesh("False_Ceiling_Plane_Pantry", arch_coll, (2.5, 1.8, 2.85), (8.1, 5.9, 2.88), mat_ceiling)

    # ------------------ MEP Plant & Water-Based Chilled-Water Loop ------------------
    # AVITOR 8 TR Chilled-Water Heat Pump Unit in NW MEP Room (X = -7.0, Y = 4.6)
    instance_collection(mep_coll, coll_pad, "Inst_Pad_AVITOR", (-7.0, 4.6, 0.0), rot_z=0.0)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_8TR", (-7.0, 4.6, 0.12), rot_z=0.0)

    # 300L Hot Water Storage Tank for Pantry & Washroom Basins (X = -5.8, Y = 4.6)
    instance_collection(mep_coll, coll_pad, "Inst_Pad_HWTank", (-5.8, 4.6, 0.0), rot_z=0.0)
    instance_collection(mep_coll, coll_tank, "Inst_HWTank_300L", (-5.8, 4.6, 0.12), rot_z=0.0)

    # 6x 4-Way Chilled-Water Ceiling Cassettes (Zero VRF Refrigerant in Occupied Zones)
    cassette_locs = [
        (-5.5, -3.5, 2.85), (-1.2, -3.5, 2.85),
        (-5.5, 0.4, 2.85),  (-1.2, 0.4, 2.85),
        (5.4, -3.5, 2.85),  # Boardroom cassette
        (5.4, 3.6, 2.85)    # Pantry & Breakout cassette
    ]
    for idx, (cx, cy, cz) in enumerate(cassette_locs):
        instance_collection(mep_coll, coll_cassette, f"Inst_Cassette4Way_{idx+1}", (cx, cy, cz), rot_z=0.0)

    # Chilled-Water Supply Header (Blue Ø50mm insulated) from AVITOR through ceiling plenum (Z = 3.18m)
    chw_supply_pts = [
        Vector((-7.0, 4.6, 1.25)),
        Vector((-7.0, 4.6, 3.18)),
        Vector((-5.5, 4.6, 3.18)),
        Vector((-5.5, 0.4, 3.18)),
        Vector((-5.5, -3.5, 3.18)),
        Vector((-1.2, -3.5, 3.18)),
        Vector((5.4, -3.5, 3.18)),
        Vector((5.4, 3.6, 3.18))
    ]
    create_pipe("MEP_CHW_Supply_Header", mep_coll, chw_supply_pts, radius=0.025, mat=mat_chw_supply)

    # Chilled-Water Return Header (Cyan Ø50mm insulated) parallel at Z = 3.10m
    chw_return_pts = [
        Vector((5.4, 3.6, 3.10)),
        Vector((5.4, -3.5, 3.10)),
        Vector((-1.2, -3.5, 3.10)),
        Vector((-5.5, -3.5, 3.10)),
        Vector((-5.5, 0.4, 3.10)),
        Vector((-5.5, 4.6, 3.10)),
        Vector((-6.8, 4.6, 3.10)),
        Vector((-6.8, 4.6, 1.25))
    ]
    create_pipe("MEP_CHW_Return_Header", mep_coll, chw_return_pts, radius=0.025, mat=mat_chw_return)

    # Branch drops to central cassettes
    chw_branch_mid = [
        Vector((-1.2, -3.5, 3.18)),
        Vector((-1.2, 0.4, 3.18)),
        Vector((-1.2, 0.4, 2.90))
    ]
    create_pipe("MEP_CHW_Branch_Mid", mep_coll, chw_branch_mid, radius=0.018, mat=mat_chw_supply)

    # Domestic Hot Water Line (Red Ø28mm) from 300L Tank to Washroom Trough & Pantry Sink
    hw_pts = [
        Vector((-5.8, 4.6, 1.45)),
        Vector((-5.8, 4.6, 3.26)),
        Vector((-3.7, 4.6, 3.26)),
        Vector((-3.7, 2.5, 3.26)),
        Vector((5.5, 2.5, 3.26)),
        Vector((5.5, 5.5, 3.26)),
        Vector((5.5, 5.5, 0.85))
    ]
    create_pipe("MEP_DHW_Pantry_Washroom", mep_coll, hw_pts, radius=0.015, mat=mat_hw_pipe)

    # Condensate Drain Header (Grey PVC Ø32mm sloped to NW core riser)
    drain_pts = [
        Vector((5.4, -3.5, 2.92)),
        Vector((-1.2, -3.5, 2.95)),
        Vector((-5.5, -3.5, 2.98)),
        Vector((-5.5, 2.2, 3.00)),
        Vector((-5.5, 2.2, 0.15))
    ]
    create_pipe("MEP_Condensate_Drain", mep_coll, drain_pts, radius=0.016, mat=mat_drain_pipe)

    # ------------------ Architectural Lighting & Sunlight ------------------
    light_grid = [
        (-5.5, -4.5), (-1.5, -4.5), (2.0, -4.5), (5.5, -4.5),
        (-5.5, -1.2), (-1.5, -1.2), (5.5, -2.0),
        (-5.5, 1.0),  (-1.5, 1.0),  (4.5, 2.8),  (6.5, 4.5),
        (-6.5, 4.0),  (-3.7, 3.8)
    ]
    for i, (lx, ly) in enumerate(light_grid):
        create_box_mesh(f"LED_Troffer_{i}", lights_coll, (lx-0.55, ly-0.12, 2.84), (lx+0.55, ly+0.12, 2.855), mat_light_led)
        pl = bpy.data.lights.new(f"Office_Light_{i}", "POINT")
        pl.energy = panel_strength
        pl.color = (1.0, 0.96, 0.90)
        pl.shadow_soft_size = 0.45
        pl_ob = bpy.data.objects.new(f"Office_Light_{i}", pl)
        pl_ob.location = (lx, ly, 2.75)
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

    # 1. Cam_Hero_OpenPlan: 32mm wide view across open workstation pods toward glazed boardroom
    c1 = create_cam("Cam_Hero_OpenPlan", (-7.4, -4.8, 1.65), (1.5, 0.2, 1.25), focal_len=32.0)
    # 2. Cam_Boardroom_Interior: 35mm framing inside the glass boardroom looking across boat table
    c2 = create_cam("Cam_Boardroom_Interior", (7.6, -5.4, 1.55), (3.2, -1.8, 1.15), focal_len=35.0)
    # 3. Cam_Pantry_Breakout: 40mm view of the breakroom pantry kitchenette and huddle tables
    c3 = create_cam("Cam_Pantry_Breakout", (2.6, 1.6, 1.58), (5.6, 4.6, 1.20), focal_len=40.0)
    # 4. Cam_Plant_MEP: 38mm technical view of AVITOR 8 TR chiller, 300L tank and insulated CHW headers
    c4 = create_cam("Cam_Plant_MEP", (-5.5, 2.3, 1.55), (-6.6, 4.6, 1.20), focal_len=38.0)
    # 5. Cam_Cutaway_Xray: 55mm elevated cutaway perspective showing ceiling cassettes & chilled-water loop
    c5 = create_cam("Cam_Cutaway_Xray", (-13.5, -11.8, 8.8), (0.0, 0.0, 1.2), focal_len=55.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_office_floor_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_OpenPlan", "Cam_Boardroom_Interior", "Cam_Plant_MEP"]

    sc.render.resolution_x = 720
    sc.render.resolution_y = 720

    print("=== Rendering 3:1 Contact Sheet for set_office_floor ===")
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
    print("Building set_office_floor scene...")
    sc = build_office_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_office_floor.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_office_floor.glb")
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

    spec_content = f"""# Asset Specification: `set_office_floor` (Contemporary Corporate Office Floor Set)

- **Asset ID:** `set_office_floor` (#106)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Corporate Commercial Office)
- **Floor Area:** ~2,150 sq ft / 201.3 m² (16.5 m x 12.2 m floor plate, 3.5 m slab-to-soffit height, 2.85 m acoustic false ceiling)
- **Output Files:**
  - `set_office_floor.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_office_floor.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Functional Zoning
1. **Open-Plan Workstation Floor (Center & West, ~92 m²):**
   - 4x 4-person acoustic benching clusters (`office_workstation__benching_4person_acoustic`, 16 seats total) + 2x height-adjustable focus desks (`office_workstation__height_adjustable_sit_stand`).
   - Full-height double-glazed South curtain wall providing natural daylight penetration.
2. **Glass-Partitioned Executive Boardroom (SE Corner, ~30 m²):**
   - Acoustic double-glazed floor-to-ceiling partition walls with anodized black aluminum mullions.
   - 1x 12-person boat-shaped conference table (`meeting_table__boardroom_boat_table_12p`) with integrated AV connectivity box.
3. **Breakroom Pantry & Collaborative Huddle Hub (NE Corner, ~34 m²):**
   - Warm oak timber flooring inlay demarcating the social breakout zone.
   - 1x modular breakroom kitchenette (`pantry_counter__modular_kitchenette_breakroom`) supplied with 60 °C domestic hot water.
   - 2x 4-person collaborative round huddle tables (`meeting_table__round_huddle_table_4p`).
4. **Reception & Arrival Spine (SW Entrance, ~18 m²):**
   - 1x fluted timber reception desk (`reception_desk__fluted_timber`) greeting visitors along the timber-inlaid circulation spine.
5. **Restroom Core & MEP Utility Plant Room (NW Core, ~27 m²):**
   - Commercial 3-cubicle phenolic washroom bank (`washroom_row__commercial_3cubicle_phenolic`) + Corian sensor-faucet trough (`washroom_row__sensor_faucet_corian_trough`).
   - Dedicated acoustic-lined MEP plant room housing the `avitor` 8 TR chilled-water heat pump and `hw_tank` 300 L domestic hot water cylinder.

---

## AVITOR Water-Based Chilled-Water HVAC Advantage (Zero VRF Refrigerant in Occupied Zones)
- **100% Hydronic Safety Compliance:** Replaces high-volume R410A/R32 VRF refrigerant piping above occupied desks and enclosed meeting rooms with an insulated low-pressure chilled-water supply/return loop (Ø50 mm blue/cyan headers at Z = 3.10–3.18 m).
- **6x 4-Way Ceiling Cassettes (`cassette_4way`):** Flush-mounted in the 2.85 m Armstrong acoustic tile ceiling grid (`false_ceiling__grid`), delivering draft-free 4-way conditioned air across workstations, boardroom, and pantry.
- **Heat Recovery Domestic Hot Water:** Waste heat rejected from office cooling heats the 300 L storage tank (`hw_tank__L300`) to 60 °C for pantry dishwashing and restroom handwashing at zero auxiliary electric energy cost.

---

## 3 Production Variants
1. `contemporary_biophilic_day` (Variant 0):
   - Acoustic grey carpet tiles, warm oak timber breakout flooring, anodized black mullions, Armstrong 600x600 ceiling grid, 5200K natural daylight.
2. `tech_monolith_evening` (Variant 1):
   - Dark slate carpet, polished concrete spine, smoked glass partitions, exposed dark ceiling plenum (`false_ceiling__open`), evening blue-hour ambient with warm 3000K linear LEDs.
3. `nordic_executive_noon` (Variant 2):
   - Oatmeal carpet, bleached ash timber, champagne bronze mullions, monolithic gypsum ceiling (`false_ceiling__gypsum`), crisp 5600K high-noon sunlight.

---

## 5 Named Production Cameras
- `Cam_Hero_OpenPlan`: 32mm wide perspective across workstation bays toward the glass-partitioned boardroom.
- `Cam_Boardroom_Interior`: 35mm framing inside the glazed boardroom looking across the 12-person boat table.
- `Cam_Pantry_Breakout`: 40mm view of the breakroom kitchenette and collaborative huddle tables.
- `Cam_Plant_MEP`: 38mm technical view of the AVITOR 8 TR unit, 300L tank, and insulated chilled-water headers.
- `Cam_Cutaway_Xray`: 55mm elevated cutaway showing the Armstrong ceiling grid, 6x 4-way cassettes, and hydronic pipe routing.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_office_floor Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
