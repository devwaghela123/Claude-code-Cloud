"""set_villa: Production Ready-Set (#114) — Luxury Modern Indian Villa Exterior + Landscaped Compound + Rear MEP Service Yard (~300 m² Plot)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- Architectural 2-storey luxury villa (assets/standard/villa)
- Paved driveway with parked car (assets/standard/car_hatch)
- Tropical compound landscaping — royal palms, Gulmohar clusters & potted monstera planters (assets/standard/tree_pack)
- Compound perimeter lighting & garden bollards (assets/standard/street_kit)
- Dedicated rear MEP service yard with AVITOR 5 TR unit (assets/standard/avitor) + 300L hot-water tank (assets/standard/hw_tank)
  mounted on a concrete equipment pad (assets/standard/equipment_pad) with insulated chilled-water & hot-water pipes
  entering the villa wall sleeves (replacing 6+ noisy wall-hung split AC outdoor units and individual bathroom geysers).

Variants:
0: contemporary_concrete_day (Board-formed architectural concrete villa, travertine driveway, 5200K morning sun)
1: minimalist_glass_twilight (Minimalist glass pavilion villa, warm 2700K interior & garden uplighting, twilight sky)
2: tropical_kerala_heritage_noon (Sloped Mangalore-tile roof Kerala villa, laterite stone compound wall, bright tropical noon)

Cameras:
- Cam_Hero_Villa_Driveway (32mm wide architectural hero shot from compound gate across driveway, parked car & tropical palms)
- Cam_Garden_Terrace (40mm view across the landscaped lawn & tropical planters toward the double-height living facade)
- Cam_Rear_MEP_Yard (38mm close technical view of the rear service yard: AVITOR 5 TR unit, 300L HW tank & insulated pipes entering wall sleeves)
- Cam_Side_Alley_PipeRun (45mm perspective along the side service setback showing clean hydronic header routing into villa riser)
- Cam_Aerial_Compound (50mm elevated bird's-eye overview of the 300 m² walled villa compound, landscaping & rear MEP yard)
"""

import os
import sys
import math
import time
import bpy
import bmesh
from mathutils import Vector

REPO_ROOT = "/Users/devwaghela/JIVO DESK/Claude-code-Cloud"
STANDARD_DIR = os.path.join(REPO_ROOT, "assets", "standard")
OUT_DIR = os.path.join(STANDARD_DIR, "set_villa")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.30, 0.44, 0.68, 1.0)
        bg.inputs["Strength"].default_value = 0.85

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

def build_villa_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Villa")
    sc.collection.children.link(root_coll)

    compound_coll = bpy.data.collections.new("Compound_Architecture")
    landscape_coll = bpy.data.collections.new("Landscaping_Vehicles")
    mep_coll = bpy.data.collections.new("MEP_Service_Yard")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(compound_coll)
    root_coll.children.link(landscape_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials per Variant ------------------
    if variant_idx == 0:
        # 0: Contemporary Concrete Day
        mat_lawn = make_pbr_material("M_Lawn_TropicalGrass", (0.22, 0.42, 0.16, 1.0), roughness=0.88)
        mat_driveway = make_pbr_material("M_Driveway_Travertine", (0.76, 0.72, 0.64, 1.0), roughness=0.55)
        mat_wall_compound = make_pbr_material("M_CompoundWall_WarmPlaster", (0.88, 0.85, 0.80, 1.0), roughness=0.75)
        mat_gate_metal = make_pbr_material("M_Gate_BronzeSlats", (0.24, 0.20, 0.16, 1.0), metallic=0.8, roughness=0.35)
        mat_service_paver = make_pbr_material("M_ServiceYard_Concrete", (0.58, 0.58, 0.56, 1.0), roughness=0.7)
        sun_color = (1.0, 0.96, 0.88)
        sun_strength = 4.8
        sun_elev, sun_azim = 38.0, 130.0

        v_villa = "STD_villa__contemporary_concrete_villa"
        v_car = "STD_car_hatch__modern_compact_electric_hatch"
        v_palm = "STD_tree_pack__royal_palm_avenue_pair"
        v_cluster = "STD_tree_pack__tropical_gulmohar_plumeria_cluster"
        v_planters = "STD_tree_pack__potted_ficus_monstera_set"
        v_street = "STD_street_kit__modern_led_streetlamp_bench_bollards"

    elif variant_idx == 1:
        # 1: Minimalist Glass Pavilion Twilight
        mat_lawn = make_pbr_material("M_Lawn_EveningGrass", (0.15, 0.30, 0.12, 1.0), roughness=0.85)
        mat_driveway = make_pbr_material("M_Driveway_BasaltStone", (0.34, 0.35, 0.37, 1.0), roughness=0.4)
        mat_wall_compound = make_pbr_material("M_CompoundWall_ArchitecturalGrey", (0.55, 0.56, 0.58, 1.0), roughness=0.7)
        mat_gate_metal = make_pbr_material("M_Gate_BlackSteel", (0.12, 0.12, 0.14, 1.0), metallic=0.85, roughness=0.3)
        mat_service_paver = make_pbr_material("M_ServiceYard_Slate", (0.42, 0.43, 0.45, 1.0), roughness=0.6)
        sun_color = (0.75, 0.65, 0.95)
        sun_strength = 1.4
        sun_elev, sun_azim = 10.0, 215.0

        v_villa = "STD_villa__minimalist_glass_pavilion"
        v_car = "STD_car_hatch__subcompact_crossover"
        v_palm = "STD_tree_pack__royal_palm_avenue_pair"
        v_cluster = "STD_tree_pack__tropical_gulmohar_plumeria_cluster"
        v_planters = "STD_tree_pack__potted_ficus_monstera_set"
        v_street = "STD_street_kit__urban_smart_pole_planter"

    else:
        # 2: Tropical Kerala Heritage Noon
        mat_lawn = make_pbr_material("M_Lawn_LushGreen", (0.20, 0.46, 0.15, 1.0), roughness=0.9)
        mat_driveway = make_pbr_material("M_Driveway_LateriteCobble", (0.64, 0.44, 0.34, 1.0), roughness=0.75)
        mat_wall_compound = make_pbr_material("M_CompoundWall_CreamLime", (0.92, 0.88, 0.78, 1.0), roughness=0.85)
        mat_gate_metal = make_pbr_material("M_Gate_TeakTimber", (0.38, 0.24, 0.14, 1.0), metallic=0.1, roughness=0.45)
        mat_service_paver = make_pbr_material("M_ServiceYard_KotaStone", (0.48, 0.52, 0.48, 1.0), roughness=0.65)
        sun_color = (1.0, 0.98, 0.92)
        sun_strength = 5.4
        sun_elev, sun_azim = 64.0, 160.0

        v_villa = "STD_villa__traditional_sloped_roof_kerala"
        v_car = "STD_car_hatch__budget_city_hatchback"
        v_palm = "STD_tree_pack__royal_palm_avenue_pair"
        v_cluster = "STD_tree_pack__tropical_gulmohar_plumeria_cluster"
        v_planters = "STD_tree_pack__potted_ficus_monstera_set"
        v_street = "STD_street_kit__classic_ornamental_lamp_castiron"

    # MEP & Sleeve Materials
    mat_chw_supply = make_pbr_material("M_Pipe_CHW_Supply_Blue", (0.08, 0.28, 0.80, 1.0), roughness=0.35)
    mat_chw_return = make_pbr_material("M_Pipe_CHW_Return_Cyan", (0.12, 0.58, 0.76, 1.0), roughness=0.35)
    mat_hw_pipe = make_pbr_material("M_Pipe_HW_Supply_Red", (0.82, 0.10, 0.10, 1.0), roughness=0.35)
    mat_sleeve_collar = make_pbr_material("M_WallSleeve_Stainless", (0.75, 0.77, 0.80, 1.0), metallic=0.85, roughness=0.25)

    # ------------------ Villa Compound Plot (~300 m²: 18.0m W x 17.0m D = 306 m²) ------------------
    # 1. Landscaped Compound Lawn Base (X: -9.0 to +9.0, Y: -8.5 to +8.5, Z = 0.0)
    create_box_mesh("Compound_Lawn_Base", compound_coll, (-9.0, -8.5, -0.15), (9.0, 8.5, 0.0), mat_lawn)

    # 2. Paved Driveway & Arrival Forecourt (East Side: X from +2.2 to +7.8, Y from -8.5 to +1.5)
    create_box_mesh("Driveway_Paved_Apron", compound_coll, (2.2, -8.5, 0.001), (7.8, 1.5, 0.03), mat_driveway)
    # Pedestrian stepping-stone garden walkway to villa porch (X from -1.8 to +1.8, Y from -8.2 to -3.2)
    for step_y in [-7.6, -6.6, -5.6, -4.6, -3.6]:
        create_box_mesh(f"Stepping_Stone_{step_y}", compound_coll, (-1.4, step_y-0.35, 0.002), (0.8, step_y+0.35, 0.035), mat_driveway)

    # 3. Dedicated Rear MEP Service Yard Apron (North/Rear Zone: X from -6.5 to +6.5, Y from +4.5 to +8.2)
    create_box_mesh("Rear_MEP_Service_Yard_Slab", compound_coll, (-6.5, 4.5, 0.001), (6.5, 8.2, 0.04), mat_service_paver)
    # Acoustic & visual slatted screen separating garden from Rear MEP Service Yard (X: -6.5 to -2.5, Y = +4.6)
    create_box_mesh("MEP_Yard_ScreenWall", compound_coll, (-6.5, 4.55, 0.04), (-3.2, 4.70, 1.85), mat_gate_metal)

    # 4. Compound Perimeter Boundary Walls (Height 1.85m along North, East, West & gated South front)
    create_box_mesh("Compound_Wall_North", compound_coll, (-9.0, 8.3, 0.0), (9.0, 8.55, 1.85), mat_wall_compound)
    create_box_mesh("Compound_Wall_West", compound_coll, (-9.0, -8.5, 0.0), (-8.75, 8.5, 1.85), mat_wall_compound)
    create_box_mesh("Compound_Wall_East", compound_coll, (8.75, -8.5, 0.0), (9.0, 8.5, 1.85), mat_wall_compound)
    create_box_mesh("Compound_Wall_South_WestWing", compound_coll, (-9.0, -8.55, 0.0), (1.8, -8.3, 1.65), mat_wall_compound)
    # Architectural Sliding Gate along South Driveway Entrance (X from +1.8 to +8.0)
    create_box_mesh("Compound_Gate_Pillar_L", compound_coll, (1.6, -8.6, 0.0), (2.0, -8.2, 2.05), mat_wall_compound)
    create_box_mesh("Compound_Gate_Pillar_R", compound_coll, (7.8, -8.6, 0.0), (8.2, -8.2, 2.05), mat_wall_compound)
    create_box_mesh("Compound_Sliding_Gate_Open", compound_coll, (-1.8, -8.22, 0.05), (2.2, -8.12, 1.55), mat_gate_metal)

    # ------------------ Linked Standard Kit Components ------------------
    coll_villa = load_component_collection("villa", v_villa, "Lib_Villa")
    coll_car = load_component_collection("car_hatch", v_car, "Lib_CarHatch")
    coll_palm = load_component_collection("tree_pack", v_palm, "Lib_RoyalPalmPair")
    coll_cluster = load_component_collection("tree_pack", v_cluster, "Lib_TropicalCluster")
    coll_planters = load_component_collection("tree_pack", v_planters, "Lib_PottedPlanters")
    coll_street = load_component_collection("street_kit", v_street, "Lib_CompoundLights")
    coll_avitor = load_component_collection("avitor", "STD_avitor__5tr_closed", "Lib_Avitor5TR")
    coll_tank = load_component_collection("hw_tank", "STD_hw_tank__L300", "Lib_HWTank300")
    coll_pad = load_component_collection("equipment_pad", "STD_equipment_pad__yard_pad", "Lib_EquipmentPad")

    # 1. Architectural 2-Storey Villa centered in Compound (X = -0.8, Y = 0.2)
    instance_collection(compound_coll, coll_villa, "Inst_Villa_Main", (-0.8, 0.2, 0.02), rot_z=0.0)

    # 2. Parked Car on East Driveway (X = 5.0, Y = -4.2)
    instance_collection(landscape_coll, coll_car, "Inst_Driveway_Car", (5.0, -4.2, 0.03), rot_z=0.0)

    # 3. Tropical Compound Landscaping (Royal Palms, Gulmohar Cluster & Verandah Monstera Planters)
    instance_collection(landscape_coll, coll_palm, "Inst_RoyalPalms_FrontWest", (-6.2, -5.5, 0.0), rot_z=0.3)
    instance_collection(landscape_coll, coll_cluster, "Inst_Gulmohar_RearEast", (6.5, 3.2, 0.0), rot_z=-0.4)
    instance_collection(landscape_coll, coll_planters, "Inst_Verandah_Planters_1", (-3.8, -3.5, 0.03), rot_z=0.0)
    instance_collection(landscape_coll, coll_planters, "Inst_Verandah_Planters_2", (2.0, -3.5, 0.03), rot_z=math.pi*0.5)

    # 4. Compound Pathway Lighting & Garden Bollards
    instance_collection(landscape_coll, coll_street, "Inst_Garden_LightBollards", (1.6, -5.5, 0.03), rot_z=math.pi*0.5)

    # ------------------ Rear MEP Service Yard: AVITOR 5 TR + 300L HW Tank + Wall Sleeves ------------------
    # Concrete Equipment Pads at Rear Service Yard (Y = 6.4)
    instance_collection(mep_coll, coll_pad, "Inst_EquipmentPad_AVITOR", (-1.5, 6.4, 0.04), rot_z=0.0)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_5TR_Villa", (-1.5, 6.4, 0.16), rot_z=0.0)

    instance_collection(mep_coll, coll_pad, "Inst_EquipmentPad_HWTank", (0.6, 6.4, 0.04), rot_z=0.0)
    instance_collection(mep_coll, coll_tank, "Inst_HWTank_300L_Villa", (0.6, 6.4, 0.16), rot_z=0.0)

    # Stainless Steel Weatherproof Wall Penetration Sleeves on Rear Villa Wall (Y = 4.15, Z = 0.65m & 0.85m)
    for sx, sz, sname in [
        (-1.5, 0.65, "Sleeve_CHW_Supply"),
        (-1.1, 0.65, "Sleeve_CHW_Return"),
        (0.6,  0.85, "Sleeve_DHW_60C")
    ]:
        create_box_mesh(sname, mep_coll, (sx-0.06, 3.85, sz-0.06), (sx+0.06, 4.25, sz+0.06), mat_sleeve_collar)

    # 1. Insulated Chilled-Water Supply Pipe (Blue Ø40mm) from AVITOR into Villa Wall Sleeve
    chw_supply_pts = [
        Vector((-1.5, 6.1, 0.95)),  # AVITOR hydro port
        Vector((-1.5, 6.1, 0.65)),
        Vector((-1.5, 3.9, 0.65)),  # Enters weatherproof villa wall sleeve
        Vector((-1.5, 2.5, 0.65)),  # Internal riser shaft
        Vector((-1.5, 2.5, 3.20))   # Feeds ground & 1st floor FCU manifold
    ]
    create_pipe("MEP_Villa_CHW_Supply", mep_coll, chw_supply_pts, radius=0.022, mat=mat_chw_supply)

    # 2. Insulated Chilled-Water Return Pipe (Cyan Ø40mm) from Villa Wall Sleeve back to AVITOR
    chw_return_pts = [
        Vector((-1.1, 2.5, 3.20)),
        Vector((-1.1, 2.5, 0.65)),
        Vector((-1.1, 3.9, 0.65)),  # Exits villa wall sleeve
        Vector((-1.1, 6.1, 0.65)),
        Vector((-1.1, 6.1, 0.95))
    ]
    create_pipe("MEP_Villa_CHW_Return", mep_coll, chw_return_pts, radius=0.022, mat=mat_chw_return)

    # 3. Insulated 60 °C Domestic Hot Water Supply Pipe (Red Ø32mm) from 300L Tank into Villa Wall Sleeve
    hw_supply_pts = [
        Vector((0.6, 6.1, 1.35)),   # 300L Tank hot water outlet
        Vector((0.6, 6.1, 0.85)),
        Vector((0.6, 3.9, 0.85)),   # Enters villa wall sleeve
        Vector((0.6, 2.5, 0.85)),
        Vector((0.6, 2.5, 3.40))    # Feeds all 4 villa bathrooms & kitchen
    ]
    create_pipe("MEP_Villa_DHW_Supply", mep_coll, hw_supply_pts, radius=0.018, mat=mat_hw_pipe)

    # ------------------ Architectural Warm Interior & Garden Uplights + Sun ------------------
    warm_light_coords = [
        (-0.8, -2.5, 2.6),  # Front porch glow
        (-0.8, 0.0, 5.2),   # Upper floor lounge glow
        (-0.4, 5.8, 2.2),   # Rear MEP service yard inspection light
        (4.5, -5.5, 1.8)    # Driveway bollard fill
    ]
    for idx, (lx, ly, lz) in enumerate(warm_light_coords):
        pl = bpy.data.lights.new(f"Villa_WarmLight_{idx}", "POINT")
        pl.energy = 260.0
        pl.color = (1.0, 0.88, 0.70)
        pl.shadow_soft_size = 0.5
        pl_ob = bpy.data.objects.new(f"Villa_WarmLight_{idx}", pl)
        pl_ob.location = (lx, ly, lz)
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

    # 1. Cam_Hero_Villa_Driveway: 32mm wide architectural hero shot from compound gate across driveway & villa
    c1 = create_cam("Cam_Hero_Villa_Driveway", (6.8, -11.2, 2.10), (-0.5, 0.2, 2.80), focal_len=32.0)
    # 2. Cam_Garden_Terrace: 40mm view across the landscaped lawn & royal palms toward villa living facade
    c2 = create_cam("Cam_Garden_Terrace", (-6.8, -7.8, 1.65), (-0.5, -0.5, 2.60), focal_len=40.0)
    # 3. Cam_Rear_MEP_Yard: 38mm close technical framing of AVITOR 5 TR unit, 300L tank & pipes entering villa wall sleeves
    c3 = create_cam("Cam_Rear_MEP_Yard", (3.2, 8.0, 1.55), (-0.8, 5.2, 0.95), focal_len=38.0)
    # 4. Cam_Side_Alley_PipeRun: 45mm perspective along rear/side service yard highlighting equipment pads & wall penetrations
    c4 = create_cam("Cam_Side_Alley_PipeRun", (-4.8, 7.6, 1.45), (0.2, 5.2, 0.90), focal_len=45.0)
    # 5. Cam_Aerial_Compound: 50mm elevated bird's-eye overview of the 300 m² walled compound & rear MEP service yard
    c5 = create_cam("Cam_Aerial_Compound", (13.5, -13.5, 11.0), (-0.2, 0.5, 2.2), focal_len=50.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_villa_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Villa_Driveway", "Cam_Garden_Terrace", "Cam_Rear_MEP_Yard"]

    print("=== Rendering 3:1 Contact Sheet for set_villa ===")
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
    print("Building set_villa scene...")
    sc = build_villa_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_villa.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_villa.glb")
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

    spec_content = f"""# Asset Specification: `set_villa` (Luxury Modern Indian Villa & Rear MEP Yard Set)

- **Asset ID:** `set_villa` (#114)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Luxury Residential Villa & MEP Compound)
- **Plot Area:** ~3,290 sq ft / 306.0 m² walled compound (18.0 m x 17.0 m plot)
- **Output Files:**
  - `set_villa.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_villa.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances)

---

## Architectural Compound & Landscaping Layout
1. **2-Storey Luxury Modern Indian Villa (`villa`):**
   - Centered architectural residence (`STD_villa__contemporary_concrete_villa`) featuring cantilevered upper balconies, floor-to-ceiling glazing, and clean unblemished exterior elevations free of split AC condensers.
2. **Driveway & Arrival Forecourt (`car_hatch`, `street_kit`):**
   - Travertine-paved driveway apron on the East side accessed through an open architectural bronze-slat sliding gate, with a parked electric hatchback (`STD_car_hatch__modern_compact_electric_hatch`) and pathway lighting (`STD_street_kit__modern_led_streetlamp_bench_bollards`).
3. **Tropical Compound Landscaping (`tree_pack`):**
   - Front West lawn anchored by a pair of Royal Palms (`STD_tree_pack__royal_palm_avenue_pair`), rear East garden shaded by a Gulmohar/Plumeria cluster (`STD_tree_pack__tropical_gulmohar_plumeria_cluster`), and verandah terraces dressed with potted Ficus/Monstera sets (`STD_tree_pack__potted_ficus_monstera_set`).
4. **Dedicated Rear MEP Service Yard (`avitor`, `hw_tank`, `equipment_pad`):**
   - Screened service apron along the North rear setback housing 1x `avitor` 5 TR heat pump (`STD_avitor__5tr_closed`) and 1x 300 L pressurized hot-water storage cylinder (`STD_hw_tank__L300`) mounted on vibration-isolated concrete equipment pads (`STD_equipment_pad__yard_pad`).
   - Insulated chilled-water supply/return lines (Ø40 mm blue/cyan) and 60 °C domestic hot-water line (Ø32 mm red) pass cleanly through stainless-steel weatherproof wall sleeves (`Sleeve_CHW_Supply`, `Sleeve_CHW_Return`, `Sleeve_DHW_60C`) into the villa's internal MEP riser shaft.

---

## 3 Production Variants
1. `contemporary_concrete_day` (Variant 0):
   - Board-formed architectural concrete villa, travertine driveway pavers, warm plaster compound walls, 5200K morning sun.
2. `minimalist_glass_twilight` (Variant 1):
   - Minimalist glass pavilion villa (`STD_villa__minimalist_glass_pavilion`), dark basalt driveway, warm 2700K interior and garden twilight illumination.
3. `tropical_kerala_heritage_noon` (Variant 2):
   - Traditional sloped-roof Kerala villa (`STD_villa__traditional_sloped_roof_kerala`), laterite cobblestone driveway, lush noon sunlight.

---

## 5 Named Production Cameras
- `Cam_Hero_Villa_Driveway`: 32mm wide architectural hero shot from the compound gate across the driveway, parked car, and tropical palms.
- `Cam_Garden_Terrace`: 40mm view across the landscaped lawn and verandah planters toward the double-height living facade.
- `Cam_Rear_MEP_Yard`: 38mm close technical framing of the rear service yard showing the AVITOR 5 TR unit, 300L hot-water tank, and insulated pipes entering the villa wall sleeves.
- `Cam_Side_Alley_PipeRun`: 45mm perspective along the rear service setback highlighting the equipment pads and wall penetrations.
- `Cam_Aerial_Compound`: 50mm elevated bird's-eye overview of the 300 m² walled compound, landscaping, and rear MEP yard.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_villa Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
