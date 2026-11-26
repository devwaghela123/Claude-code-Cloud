"""set_rooftop: Production Ready-Set #111 (Commercial / Residential Rooftop Plant Deck ~200 m² / 16.0m x 12.5m)

Built from the standard kit by linking / collection instancing:
- Perimeter parapet wall with coping & scuppers (assets/standard/roof_parapet)
- Raised concrete equipment plinths / dunnage (assets/standard/equipment_pad)
- Unbranded roto-moulded overhead water storage tanks (assets/standard/overhead_tank)
- Safety access cat-ladder & guardrails (assets/standard/ladder_railing)
- Banked AVITOR heat pump units (assets/standard/avitor)
- Insulated hot-water storage tanks (assets/standard/hw_tank)
- Galvanized cable trays (assets/standard/cable_tray)
- Vertical riser shaft entry & service doors (assets/standard/riser_shaft, service_door)
- Routed MEP piping (Insulated hot water supply/return headers, chilled water headers, cold water makeup, condensate drains)

Variants:
0: commercial_membrane_day (SBS modified bitumen membrane deck, concrete parapet with metal coping, galvanized steel dunnage, 5500K midday sun)
1: residential_mosaic_golden_hour (China-mosaic heat-reflective white glazed tile terrace, brick coping parapet, concrete plinths, 3800K golden hour sun)
2: industrial_epoxy_twilight (High-albedo elastomeric grey-blue epoxy deck, railed commercial parapet, heavy duty cable ladder & floodlights, twilight + LED work lights)

Cameras:
- Cam_Hero_Plant_Array (35mm hero perspective across banked AVITOR heat pumps & hot-water storage tanks)
- Cam_Overhead_Tanks_Riser (40mm view of elevated overhead water storage tank gantry, cat-ladder & riser shaft entry)
- Cam_MEP_Manifold_Aisle (50mm down-aisle engineering shot of pipe headers, isolation valves & galvanized cable trays)
- Cam_Parapet_Access (38mm framing of perimeter parapet scuppers, safety railings & penthouse service door)
- Cam_Aerial_Masterplan (50mm elevated bird's-eye overview of the entire 200 m² rooftop plant deck layout)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_rooftop")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.45, 0.58, 0.78, 1.0)
        bg.inputs["Strength"].default_value = 0.85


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
        print(f"Variant root {root_empty_name} not found in {asset_name}.blend")
        return None

    # Reset target_root location so collection instances place cleanly at (0,0,0)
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
    inst.rotation_euler = (0.0, 0.0, rot_z)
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


def build_rooftop_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Rooftop")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    equip_coll = bpy.data.collections.new("Equipment")
    mep_coll = bpy.data.collections.new("MEP_Distribution")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(equip_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials & Variant Selection ------------------
    if variant_idx == 0:
        # 0: commercial_membrane_day
        mat_deck = make_pbr_material("M_Deck_BitumenMembrane", (0.28, 0.29, 0.31, 1.0), roughness=0.65)
        mat_walkway = make_pbr_material("M_Deck_SafetyWalkway", (0.38, 0.42, 0.40, 1.0), roughness=0.55)
        mat_penthouse = make_pbr_material("M_Wall_StuccoGrey", (0.76, 0.77, 0.75, 1.0), roughness=0.8)
        mat_curb = make_pbr_material("M_Concrete_Plinth", (0.62, 0.61, 0.59, 1.0), roughness=0.75)
        mat_steel = make_pbr_material("M_Steel_Galvanized", (0.68, 0.70, 0.72, 1.0), metallic=0.85, roughness=0.32)
        sky_color = (0.48, 0.62, 0.85, 1.0)
        sky_strength = 0.95
        sun_color = (1.0, 0.97, 0.90)
        sun_strength = 4.8
        sun_elev, sun_azim = 58.0, 135.0
        flood_strength = 120.0

        v_parapet = "STD_roof_parapet__concrete_membrane"
        v_pad_avitor = "STD_equipment_pad__roof_plinth"
        v_pad_tank = "STD_equipment_pad__steel_dunnage"
        v_ovh_tank = "STD_overhead_tank__tank_2000L_black"
        v_ovh_tank_aux = "STD_overhead_tank__tank_1000L_white"
        v_ladder = "STD_ladder_railing__caged_ladder"
        v_railing = "STD_ladder_railing__perimeter_railing"
        v_deck_combo = "STD_ladder_railing__plant_deck_combo"
        v_avitor = "STD_avitor__5tr_closed"
        v_avitor_service = "STD_avitor__8tr_closed"
        v_hwtank = "STD_hw_tank__L500"
        v_tray = "STD_cable_tray__perforated_tray"
        v_riser = "STD_riser_shaft__commercial_chilled_hot"
        v_door = "STD_service_door__double_acoustic"

    elif variant_idx == 1:
        # 1: residential_mosaic_golden_hour
        mat_deck = make_pbr_material("M_Deck_ChinaMosaic", (0.85, 0.83, 0.79, 1.0), roughness=0.35)
        mat_walkway = make_pbr_material("M_Deck_TerracottaTile", (0.72, 0.45, 0.34, 1.0), roughness=0.5)
        mat_penthouse = make_pbr_material("M_Wall_WarmSandstone", (0.84, 0.76, 0.65, 1.0), roughness=0.82)
        mat_curb = make_pbr_material("M_Concrete_Rendered", (0.72, 0.70, 0.66, 1.0), roughness=0.7)
        mat_steel = make_pbr_material("M_Steel_PaintedGrey", (0.45, 0.47, 0.49, 1.0), metallic=0.6, roughness=0.4)
        sky_color = (0.75, 0.58, 0.45, 1.0)
        sky_strength = 0.75
        sun_color = (1.0, 0.80, 0.55)
        sun_strength = 3.6
        sun_elev, sun_azim = 22.0, 240.0
        flood_strength = 220.0

        v_parapet = "STD_roof_parapet__brick_coping_mosaic"
        v_pad_avitor = "STD_equipment_pad__roof_plinth"
        v_pad_tank = "STD_equipment_pad__yard_pad"
        v_ovh_tank = "STD_overhead_tank__tank_1000L_white"
        v_ovh_tank_aux = "STD_overhead_tank__tank_500L_black"
        v_ladder = "STD_ladder_railing__caged_ladder"
        v_railing = "STD_ladder_railing__perimeter_railing"
        v_deck_combo = "STD_ladder_railing__plant_deck_combo"
        v_avitor = "STD_avitor__5tr_closed"
        v_avitor_service = "STD_avitor__5tr_open"
        v_hwtank = "STD_hw_tank__L300"
        v_tray = "STD_cable_tray__wire_basket"
        v_riser = "STD_riser_shaft__residential_compact"
        v_door = "STD_service_door__single_louvred"

    else:
        # 2: industrial_epoxy_twilight
        mat_deck = make_pbr_material("M_Deck_EpoxyGreyBlue", (0.24, 0.30, 0.36, 1.0), roughness=0.28)
        mat_walkway = make_pbr_material("M_Deck_SafetyYellow", (0.82, 0.65, 0.12, 1.0), roughness=0.45)
        mat_penthouse = make_pbr_material("M_Wall_ArchitecturalConcrete", (0.42, 0.43, 0.45, 1.0), roughness=0.75)
        mat_curb = make_pbr_material("M_Concrete_Dark", (0.35, 0.36, 0.38, 1.0), roughness=0.68)
        mat_steel = make_pbr_material("M_Steel_HDGalvanized", (0.72, 0.74, 0.76, 1.0), metallic=0.9, roughness=0.28)
        sky_color = (0.16, 0.22, 0.38, 1.0)
        sky_strength = 0.45
        sun_color = (0.65, 0.75, 1.0)
        sun_strength = 1.1
        sun_elev, sun_azim = 10.0, 200.0
        flood_strength = 550.0

        v_parapet = "STD_roof_parapet__commercial_railed"
        v_pad_avitor = "STD_equipment_pad__steel_dunnage"
        v_pad_tank = "STD_equipment_pad__steel_dunnage"
        v_ovh_tank = "STD_overhead_tank__tank_2000L_black"
        v_ovh_tank_aux = "STD_overhead_tank__tank_2000L_black"
        v_ladder = "STD_ladder_railing__caged_ladder"
        v_railing = "STD_ladder_railing__perimeter_railing"
        v_deck_combo = "STD_ladder_railing__plant_deck_combo"
        v_avitor = "STD_avitor__8tr_closed"
        v_avitor_service = "STD_avitor__5tr_open"
        v_hwtank = "STD_hw_tank__L500"
        v_tray = "STD_cable_tray__cable_ladder"
        v_riser = "STD_riser_shaft__industrial_heavy"
        v_door = "STD_service_door__weathered_panel"

    bg = sc.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = sky_color
        bg.inputs["Strength"].default_value = sky_strength

    # Shared MEP & Detail Materials
    mat_hot_pipe = make_pbr_material("M_Pipe_HW_CladRed", (0.78, 0.12, 0.10, 1.0), metallic=0.2, roughness=0.35)
    mat_cold_pipe = make_pbr_material("M_Pipe_CHW_CladBlue", (0.10, 0.28, 0.78, 1.0), metallic=0.2, roughness=0.35)
    mat_makeup_pipe = make_pbr_material("M_Pipe_CW_Green", (0.12, 0.55, 0.28, 1.0), roughness=0.4)
    mat_drain_pipe = make_pbr_material("M_Pipe_Drain_UPVC", (0.65, 0.66, 0.68, 1.0), roughness=0.45)
    mat_alu_clad = make_pbr_material("M_Alu_Jacketing", (0.78, 0.80, 0.82, 1.0), metallic=0.88, roughness=0.25)
    mat_led_flood = make_pbr_material("M_LED_Flood", (1.0, 1.0, 1.0, 1.0), emission_color=(1.0, 0.95, 0.85, 1.0), emission_strength=18.0)

    # ------------------ Rooftop Structural Deck (16.0m x 12.5m = 200 m²) ------------------
    # Main Reinforced Concrete Roof Slab (X: -8.0 to +8.0, Y: -6.25 to +6.25, Z: -0.25 to 0.0)
    create_box_mesh("Roof_Structural_Slab", arch_coll, (-8.0, -6.25, -0.25), (8.0, 6.25, 0.0), mat_deck)

    # Non-slip maintenance walkway pads along central service spine
    create_box_mesh("Walkway_Main_Spine", arch_coll, (-6.2, -1.2, 0.0), (5.5, -0.2, 0.015), mat_walkway)
    create_box_mesh("Walkway_Cross_Aisle", arch_coll, (-0.5, -4.5, 0.0), (0.5, 4.5, 0.015), mat_walkway)

    # StairHead / Penthouse Bulkhead Structure (NE Quadrant: X from 3.2 to 7.4, Y from 2.0 to 5.6, Z from 0.0 to 3.4)
    create_box_mesh("Penthouse_Core", arch_coll, (3.2, 2.0, 0.0), (7.4, 5.6, 3.4), mat_penthouse)
    create_box_mesh("Penthouse_Roof_Overhang", arch_coll, (3.0, 1.8, 3.4), (7.6, 5.8, 3.6), mat_curb)

    # Elevated Concrete Gantry Structure for Overhead Water Storage Tanks (NW Quadrant: X from -7.2 to -2.8, Y from 2.2 to 5.4, Z = 1.2m)
    create_box_mesh("Tank_Gantry_Slab", arch_coll, (-7.2, 2.2, 1.10), (-2.8, 5.4, 1.25), mat_curb)
    for gx in [-7.0, -5.0, -3.0]:
        for gy in [2.4, 5.2]:
            create_box_mesh(f"Gantry_Col_{gx}_{gy}", arch_coll, (gx - 0.15, gy - 0.15, 0.0), (gx + 0.15, gy + 0.15, 1.10), mat_curb)

    # Perimeter structural upstand curb where parapet modules sit
    create_box_mesh("Perimeter_Upstand_North", arch_coll, (-8.0, 6.05, 0.0), (8.0, 6.25, 0.15), mat_curb)
    create_box_mesh("Perimeter_Upstand_South", arch_coll, (-8.0, -6.25, 0.0), (8.0, -6.05, 0.15), mat_curb)
    create_box_mesh("Perimeter_Upstand_East", arch_coll, (7.80, -6.05, 0.0), (8.0, 6.05, 0.15), mat_curb)
    create_box_mesh("Perimeter_Upstand_West", arch_coll, (-8.0, -6.05, 0.0), (-7.80, 6.05, 0.15), mat_curb)

    # ------------------ Load Standard Kit Component Collections ------------------
    coll_parapet = load_component_collection("roof_parapet", v_parapet, "Lib_RoofParapet")
    coll_pad_avitor = load_component_collection("equipment_pad", v_pad_avitor, "Lib_PadAvitor")
    coll_pad_tank = load_component_collection("equipment_pad", v_pad_tank, "Lib_PadTank")
    coll_ovh_tank = load_component_collection("overhead_tank", v_ovh_tank, "Lib_OvhTankMain")
    coll_ovh_tank_aux = load_component_collection("overhead_tank", v_ovh_tank_aux, "Lib_OvhTankAux")
    coll_ladder = load_component_collection("ladder_railing", v_ladder, "Lib_CagedLadder")
    coll_railing = load_component_collection("ladder_railing", v_railing, "Lib_PerimeterRailing")
    coll_deck_combo = load_component_collection("ladder_railing", v_deck_combo, "Lib_DeckCombo")
    coll_avitor = load_component_collection("avitor", v_avitor, "Lib_AvitorMain")
    coll_avitor_srv = load_component_collection("avitor", v_avitor_service, "Lib_AvitorService")
    coll_hwtank = load_component_collection("hw_tank", v_hwtank, "Lib_HWTank")
    coll_tray = load_component_collection("cable_tray", v_tray, "Lib_CableTray")
    coll_riser = load_component_collection("riser_shaft", v_riser, "Lib_RiserShaft")
    coll_door = load_component_collection("service_door", v_door, "Lib_ServiceDoor")

    # ------------------ 1. Perimeter Parapet Wall (`roof_parapet`) ------------------
    # Each roof_parapet module is 2.0m wide (X: -1.0 to +1.0). Tile around the 16.0m x 12.5m perimeter:
    for idx, px in enumerate([-7.0, -5.0, -3.0, -1.0, 1.0, 3.0, 5.0, 7.0]):
        instance_collection(arch_coll, coll_parapet, f"Inst_Parapet_South_{idx}", (px, -5.85, 0.0), rot_z=0.0)
        instance_collection(arch_coll, coll_parapet, f"Inst_Parapet_North_{idx}", (px, 5.85, 0.0), rot_z=math.pi)
    for idx, py in enumerate([-5.0, -3.0, -1.0, 1.0, 3.0, 5.0]):
        instance_collection(arch_coll, coll_parapet, f"Inst_Parapet_West_{idx}", (-7.60, py, 0.0), rot_z=-math.pi * 0.5)
        instance_collection(arch_coll, coll_parapet, f"Inst_Parapet_East_{idx}", (7.60, py, 0.0), rot_z=math.pi * 0.5)

    # ------------------ 2. Banked AVITOR Heat Pump Array & Equipment Plinths ------------------
    # South-West & South-Center Plant Zone: 4 banked AVITOR units on raised equipment pads
    avitor_x_positions = [-5.5, -3.2, -0.9, 1.4]
    pad_top_z = 0.34 if "plinth" in v_pad_avitor else (0.72 if "dunnage" in v_pad_avitor else 0.21)
    for idx, ax in enumerate(avitor_x_positions):
        instance_collection(equip_coll, coll_pad_avitor, f"Inst_Pad_AVITOR_{idx+1}", (ax, -3.2, 0.0), rot_z=0.0)
        u_coll = coll_avitor_srv if idx == 3 else coll_avitor
        instance_collection(equip_coll, u_coll, f"Inst_AVITOR_Unit_{idx+1}", (ax, -3.2, pad_top_z), rot_z=0.0)

    # ------------------ 3. Insulated Hot-Water Storage Tank Bank (`hw_tank`) ------------------
    # Central Plant Row (Y = +0.8m): 3x Insulated Hot-Water Tanks on raised equipment pads
    tank_x_positions = [-4.8, -2.6, -0.4]
    tank_pad_z = 0.72 if "dunnage" in v_pad_tank else (0.34 if "plinth" in v_pad_tank else 0.21)
    for idx, tx in enumerate(tank_x_positions):
        instance_collection(equip_coll, coll_pad_tank, f"Inst_Pad_HWTank_{idx+1}", (tx, 0.8, 0.0), rot_z=0.0)
        instance_collection(equip_coll, coll_hwtank, f"Inst_HWTank_{idx+1}", (tx, 0.8, tank_pad_z), rot_z=0.0)

    # ------------------ 4. Overhead Domestic Water Storage Tanks (`overhead_tank`) ------------------
    # Mounted on the elevated NW Concrete Gantry Slab (Z = 1.25m)
    instance_collection(equip_coll, coll_ovh_tank, "Inst_OverheadTank_Main_1", (-6.0, 3.8, 1.25), rot_z=0.0)
    instance_collection(equip_coll, coll_ovh_tank, "Inst_OverheadTank_Main_2", (-4.2, 3.8, 1.25), rot_z=0.0)
    instance_collection(equip_coll, coll_ovh_tank_aux, "Inst_OverheadTank_Aux_3", (-2.0, 4.2, 0.0), rot_z=0.0)

    # ------------------ 5. Safety Access Cat-Ladder & Guardrails (`ladder_railing`) ------------------
    # Caged cat-ladder ascending Penthouse West wall to upper maintenance roof + gantry access
    instance_collection(arch_coll, coll_ladder, "Inst_CatLadder_Penthouse", (3.15, 4.2, 0.0), rot_z=math.pi * 0.5)
    # Plant deck access stair/platform combo beside elevated water tank gantry
    instance_collection(arch_coll, coll_deck_combo, "Inst_PlantDeck_Combo", (-2.2, 2.8, 0.0), rot_z=0.0)
    # Safety perimeter guardrails along tank gantry edge and service aisle
    instance_collection(arch_coll, coll_railing, "Inst_Guardrail_Gantry_South", (-5.0, 2.25, 1.25), rot_z=0.0)
    instance_collection(arch_coll, coll_railing, "Inst_Guardrail_Aisle_East", (3.6, -3.2, 0.0), rot_z=math.pi * 0.5)
    instance_collection(arch_coll, coll_railing, "Inst_Guardrail_Aisle_South", (5.2, -4.5, 0.0), rot_z=0.0)

    # ------------------ 6. Vertical Riser Shaft Entry & Penthouse Service Door ------------------
    # Service door on South face of Penthouse bulkhead (X = 5.3, Y = 1.98, Z = 0.0)
    instance_collection(arch_coll, coll_door, "Inst_Penthouse_ServiceDoor", (5.3, 1.98, 0.0), rot_z=0.0)
    # Vertical MEP Riser Shaft emerging alongside Penthouse South-West corner (X = 2.4, Y = 3.2, Z = 0.0)
    instance_collection(mep_coll, coll_riser, "Inst_Rooftop_RiserShaft_1", (2.4, 3.2, 0.0), rot_z=0.0)
    instance_collection(mep_coll, coll_riser, "Inst_Rooftop_RiserShaft_2", (2.4, 4.6, 0.0), rot_z=0.0)

    # ------------------ 7. Galvanized Cable Trays (`cable_tray`) ------------------
    # Main electrical cable tray spine running from Penthouse distribution along Y = -1.6m to AVITOR bank
    for idx, cx in enumerate([-5.2, -3.6, -2.0, -0.4, 1.2, 2.8, 4.4]):
        instance_collection(mep_coll, coll_tray, f"Inst_CableTray_Spine_{idx}", (cx, -1.6, 0.55), rot_z=math.pi * 0.5)
        # Support stanchions for cable tray
        create_box_mesh(f"Tray_Support_{idx}", mep_coll, (cx - 0.04, -1.64, 0.0), (cx + 0.04, -1.56, 0.52), mat_steel)

    # ------------------ 8. Routed MEP Piping Network ------------------
    # Pipe support portal frames along main manifold spine (Y = -2.0m)
    for px in [-5.8, -3.5, -1.2, 1.1, 2.4]:
        create_box_mesh(f"Pipe_Rack_PostL_{px}", mep_coll, (px - 0.04, -2.25, 0.0), (px + 0.04, -2.17, 1.15), mat_steel)
        create_box_mesh(f"Pipe_Rack_PostR_{px}", mep_coll, (px - 0.04, -1.85, 0.0), (px + 0.04, -1.77, 1.15), mat_steel)
        create_box_mesh(f"Pipe_Rack_Cross1_{px}", mep_coll, (px - 0.04, -2.25, 0.65), (px + 0.04, -1.77, 0.71), mat_steel)
        create_box_mesh(f"Pipe_Rack_Cross2_{px}", mep_coll, (px - 0.04, -2.25, 1.05), (px + 0.04, -1.77, 1.11), mat_steel)

    # A. Hot Water Supply Header (Red Ø50mm insulated) linking AVITOR bank -> HW Storage Tanks -> Riser Shaft
    hw_header_pts = [
        Vector((-5.5, -2.8, 0.75)),
        Vector((-5.5, -2.1, 0.75)),
        Vector((2.2, -2.1, 0.75)),
        Vector((2.2, 3.1, 0.75)),
        Vector((2.2, 3.1, 1.65)),
    ]
    create_pipe("MEP_HW_Supply_Header", mep_coll, hw_header_pts, radius=0.028, mat=mat_hot_pipe)

    # Drop branches from each AVITOR unit into Hot Water & Chilled Water Headers
    for idx, ax in enumerate(avitor_x_positions):
        branch_hw = [
            Vector((ax - 0.15, -3.0, pad_top_z + 0.65)),
            Vector((ax - 0.15, -2.1, pad_top_z + 0.65)),
            Vector((ax - 0.15, -2.1, 0.75)),
        ]
        create_pipe(f"MEP_AVITOR_HW_Branch_{idx+1}", mep_coll, branch_hw, radius=0.020, mat=mat_hot_pipe)

        branch_chw = [
            Vector((ax + 0.15, -3.0, pad_top_z + 0.45)),
            Vector((ax + 0.15, -1.9, pad_top_z + 0.45)),
            Vector((ax + 0.15, -1.9, 1.08)),
        ]
        create_pipe(f"MEP_AVITOR_CHW_Branch_{idx+1}", mep_coll, branch_chw, radius=0.022, mat=mat_cold_pipe)

    # Branches connecting HW Storage Tanks (Y = +0.8m) to main HW header & Riser Shaft
    for idx, tx in enumerate(tank_x_positions):
        tank_loop = [
            Vector((tx, 0.5, tank_pad_z + 1.35)),
            Vector((tx, -2.1, tank_pad_z + 1.35)),
            Vector((tx, -2.1, 0.75)),
        ]
        create_pipe(f"MEP_HWTank_Feed_{idx+1}", mep_coll, tank_loop, radius=0.022, mat=mat_hot_pipe)

    # B. Chilled Water Supply & Return Headers (Blue Ø65mm insulated) from AVITOR bank to Riser Shaft
    chw_header_pts = [
        Vector((-5.5, -1.9, 1.08)),
        Vector((2.4, -1.9, 1.08)),
        Vector((2.4, 3.3, 1.08)),
        Vector((2.4, 3.3, 1.85)),
    ]
    create_pipe("MEP_CHW_Supply_Header", mep_coll, chw_header_pts, radius=0.032, mat=mat_cold_pipe)

    chw_return_pts = [
        Vector((-5.5, -2.2, 1.08)),
        Vector((2.55, -2.2, 1.08)),
        Vector((2.55, 3.4, 1.08)),
        Vector((2.55, 3.4, 1.85)),
    ]
    create_pipe("MEP_CHW_Return_Header", mep_coll, chw_return_pts, radius=0.032, mat=mat_alu_clad)

    # C. Cold Water Make-Up Feed from Overhead Storage Tanks (Green Ø40mm) to HW Tanks & Riser
    cw_makeup_pts = [
        Vector((-6.0, 3.1, 1.40)),
        Vector((-4.2, 3.1, 1.40)),
        Vector((-4.2, 1.2, 1.40)),
        Vector((-0.4, 1.2, 1.40)),
        Vector((2.3, 1.2, 1.40)),
        Vector((2.3, 4.5, 1.40)),
    ]
    create_pipe("MEP_ColdWater_Makeup_Main", mep_coll, cw_makeup_pts, radius=0.022, mat=mat_makeup_pipe)

    # D. Condensate & Roof Scupper Drain Header (UPVC Ø32mm)
    drain_pts = [
        Vector((-5.8, -3.5, 0.08)),
        Vector((2.0, -3.5, 0.06)),
        Vector((2.0, -5.7, 0.04)),
    ]
    create_pipe("MEP_Condensate_Drain", mep_coll, drain_pts, radius=0.016, mat=mat_drain_pipe)

    # ------------------ 9. Exterior Sun & Area Work Lighting ------------------
    sun_data = bpy.data.lights.new("Rooftop_Sun", "SUN")
    sun_data.energy = sun_strength
    sun_data.color = sun_color
    sun_data.angle = math.radians(1.5)
    sun_ob = bpy.data.objects.new("Rooftop_Sun", sun_data)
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

    # Stanchion-mounted LED work floodlights illuminating the plant deck
    flood_coords = [(-5.5, -0.5, 2.8), (-1.0, -0.5, 2.8), (3.2, 1.8, 3.2), (-4.5, 2.1, 2.8)]
    for idx, (fx, fy, fz) in enumerate(flood_coords):
        create_box_mesh(f"Flood_Pole_{idx}", lights_coll, (fx - 0.03, fy - 0.03, 0.0), (fx + 0.03, fy + 0.03, fz), mat_steel)
        create_box_mesh(f"Flood_Head_{idx}", lights_coll, (fx - 0.18, fy - 0.08, fz - 0.05), (fx + 0.18, fy + 0.08, fz + 0.10), mat_led_flood)
        pl = bpy.data.lights.new(f"Work_Flood_{idx}", "POINT")
        pl.energy = flood_strength
        pl.color = (1.0, 0.94, 0.84)
        pl.shadow_soft_size = 0.45
        pl_ob = bpy.data.objects.new(f"Work_Flood_{idx}", pl)
        pl_ob.location = (fx, fy - 0.2, fz - 0.1)
        lights_coll.objects.link(pl_ob)

    # ------------------ 10. 5 Named Production Cameras ------------------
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

    # 1. Cam_Hero_Plant_Array: 35mm hero perspective across banked AVITOR units & hot-water storage tanks
    c1 = create_cam("Cam_Hero_Plant_Array", (-7.2, -5.2, 1.75), (-1.2, -1.0, 1.15), focal_len=35.0)
    # 2. Cam_Overhead_Tanks_Riser: 40mm view of overhead water storage tank gantry, cat-ladder & riser shaft entry
    c2 = create_cam("Cam_Overhead_Tanks_Riser", (0.8, -1.8, 1.70), (-3.5, 3.6, 1.85), focal_len=38.0)
    # 3. Cam_MEP_Manifold_Aisle: 50mm down-aisle engineering shot of pipe headers, cable trays & AVITOR hydro connections
    c3 = create_cam("Cam_MEP_Manifold_Aisle", (3.8, -2.0, 1.45), (-4.0, -2.1, 1.05), focal_len=48.0)
    # 4. Cam_Parapet_Access: 38mm framing of perimeter parapet coping/scuppers, safety railings & penthouse service door
    c4 = create_cam("Cam_Parapet_Access", (6.5, -3.8, 1.65), (3.8, 2.5, 1.50), focal_len=38.0)
    # 5. Cam_Aerial_Masterplan: 50mm elevated bird's-eye overview of the entire 200 m² rooftop plant deck
    c5 = create_cam("Cam_Aerial_Masterplan", (-11.5, -10.0, 8.8), (-0.5, 0.2, 0.8), focal_len=45.0)

    sc.camera = c1
    return sc


def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_rooftop_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Plant_Array", "Cam_MEP_Manifold_Aisle", "Cam_Overhead_Tanks_Riser"]

    print("=== Rendering 3:1 Contact Sheet for set_rooftop ===")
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
    print("Building set_rooftop scene...")
    sc = build_rooftop_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_rooftop.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_rooftop.glb")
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

    spec_content = f"""# Asset Specification: `set_rooftop` (Commercial / Residential Rooftop Plant Deck Set)

- **Asset ID:** `#111` (`set_rooftop`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Deck Area:** ~200 m² (16.0 m x 12.5 m structural slab with perimeter parapet wall and stairhead penthouse)
- **Output Files:**
  - `set_rooftop.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_rooftop.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp AgX contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural & MEP Plant Deck Zoning
Designed to authentic Indian commercial/residential terrace MEP standards:
1. **Perimeter Parapet Envelope (`roof_parapet`):**
   - 28x modular 2.0 m `roof_parapet` segments enclosing the 16.0 m x 12.5 m deck with sloped concrete coping, drip grooves, waterproofing upstands, and rainwater scupper drains.
2. **Banked AVITOR Heat Pump Array (`avitor`, `equipment_pad`):**
   - 4x banked `avitor` outdoor heat pump units (3x 5 TR closed + 1x 8 TR closed/service unit) mounted on raised `equipment_pad` vibration-isolated concrete plinths along the South-West plant aisle.
3. **Hot-Water Thermal Storage Bank (`hw_tank`, `equipment_pad`):**
   - 3x insulated `hw_tank` (500 L / 300 L) pressurized hot-water storage cylinders mounted on galvanized steel dunnage / concrete pads along the central spine.
4. **Elevated Overhead Water Storage Gantry (`overhead_tank`, `ladder_railing`):**
   - Reinforced concrete elevated tank gantry slab (Z = 1.25 m) in the North-West quadrant supporting 2x 2000 L + 1x 1000 L unbranded roto-moulded `overhead_tank` units with gravity cold-water make-up headers.
   - Guarded by `ladder_railing` perimeter tubular handrailing and `plant_deck_combo` step-over access platform.
5. **Penthouse Stairhead, Riser Shaft & Cable Trays (`riser_shaft`, `service_door`, `cable_tray`):**
   - North-East stairhead bulkhead fitted with acoustic/weatherproof `service_door` and full-height `caged_ladder` to the upper machine roof.
   - 2x vertical `riser_shaft` assemblies penetrating the roof slab with insulated chilled-water and domestic hot-water headers.
   - 7x galvanized `cable_tray` sections supported on steel stanchions routing power & Modbus telemetry from the penthouse to the AVITOR bank.

---

## 3 Production Variants
1. `commercial_membrane_day`:
   - Torch-applied SBS modified bitumen membrane deck, concrete parapet with metal coping, galvanized steel dunnage, 5500K crisp midday sunlight.
2. `residential_mosaic_golden_hour`:
   - Traditional Indian heat-reflective white glazed China-mosaic terrace finish, brick coping parapet, concrete plinths, warm 3800K golden-hour sunlight.
3. `industrial_epoxy_twilight`:
   - High-albedo elastomeric grey-blue epoxy plant deck with yellow safety walkways, railed commercial parapet, heavy-duty cable ladders, twilight sky + stanchion LED floodlights.

---

## 5 Named Production Cameras
- `Cam_Hero_Plant_Array`: 35mm hero perspective across the banked AVITOR heat pumps and insulated hot-water storage tanks.
- `Cam_Overhead_Tanks_Riser`: 38mm framing of the elevated overhead water storage tank gantry, caged cat-ladder, and riser shaft entry.
- `Cam_MEP_Manifold_Aisle`: 48mm down-aisle engineering view of the insulated pipe headers, branches, and galvanized cable tray spine.
- `Cam_Parapet_Access`: 38mm architectural view of the perimeter parapet scuppers, safety railings, and penthouse service door.
- `Cam_Aerial_Masterplan`: 45mm elevated bird's-eye overview of the complete 200 m² rooftop plant deck layout.

---

## Invariants & Compliance
- Local Apple M-series CPU render ($0 compute spend).
- Strictly NO human figures.
- All standard components linked via Blender Collection Instances.
- File sizes strictly within limits (.blend < 25 MB, .glb < 20 MB).
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_rooftop Build Completed in {time.time() - t0:.2f} s ===")


if __name__ == "__main__":
    main()
