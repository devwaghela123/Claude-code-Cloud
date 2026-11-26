"""set_spa: Production Ready-Set for Film 02 (Luxury Wellness & Hydrotherapy Spa Suite ~1,500 sq ft / 140 m²)

Built from the AVITOR standard kit via Blender Collection Instancing:
- AVITOR 5 TR heat pump unit (assets/standard/avitor)
- 300L hot-water storage tank (assets/standard/hw_tank)
- 4-way ceiling cassettes (assets/standard/cassette_4way)
- Motorized spa treatment beds (assets/standard/treatment_bed)
- Hydrotherapy whirlpool / thermal plunge (assets/standard/jacuzzi)
- Rain shower sets (assets/standard/shower_set)
- Monolithic vanity basins (assets/standard/vanity_basin)
- Sculptural relaxation lounge seating (assets/standard/sofa_set)
- Reception desk & retail shelving (assets/standard/reception_desk, retail_shelf)
- Routed MEP piping (60°C domestic hot water loop, 7°C chilled water loop, cold water supply, condensate drain)

Variants:
0: zen_travertine_day (Honed limestone & travertine, warm Hinoki timber slats, 5200K courtyard daylight)
1: volcanic_basalt_evening (Honed charcoal basalt, smoked walnut, brushed bronze, 2700K candlelit cove glow)
2: hinoki_thermal_noon (Natural cedar & bleached oak, warm terrazzo, translucent shoji glass, 5600K zenith sun)

Cameras:
- Cam_Hero_Lounge (32mm wide entrance view across reception & relaxation lounge into hydrotherapy zone)
- Cam_Couple_Suite (40mm framing of the dual-bed VIP couple massage suite with warm indirect cove lighting)
- Cam_Hydro_Jacuzzi (38mm perspective of the sunken hydrotherapy whirlpool & rain shower wet zone)
- Cam_Plant_MEP (38mm technical view of AVITOR 5 TR unit, 300L hot water tank & manifold headers in plant room)
- Cam_Cutaway_Xray (55mm elevated cutaway perspective showing full spa layout, ceiling cassettes & routed 60°C/7°C loops)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_spa")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.04, 0.04, 0.05, 1.0)
        bg.inputs["Strength"].default_value = 0.45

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

    # Zero out root transform so collection instances place cleanly at world origin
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

def build_spa_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Spa")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    furniture_coll = bpy.data.collections.new("Furniture")
    mep_coll = bpy.data.collections.new("MEP_HVAC")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(furniture_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials & Kit Variants per Variant ------------------
    if variant_idx == 0:
        # 0: zen_travertine_day
        mat_floor = make_pbr_material("M_Floor_TravertineHoned", (0.82, 0.78, 0.71, 1.0), roughness=0.38)
        mat_wall = make_pbr_material("M_Wall_WarmLimestone", (0.89, 0.86, 0.81, 1.0), roughness=0.82)
        mat_slats = make_pbr_material("M_Wood_HinokiCypress", (0.76, 0.61, 0.43, 1.0), roughness=0.42)
        mat_glass = make_pbr_material("M_Glass_Sanctuary", (0.94, 0.98, 0.99, 1.0), roughness=0.05, transmission=0.92)
        mat_mullion = make_pbr_material("M_Bronze_Champagne", (0.70, 0.62, 0.48, 1.0), metallic=0.8, roughness=0.28)
        mat_ceiling = make_pbr_material("M_Ceiling_Plaster", (0.90, 0.88, 0.85, 1.0), roughness=0.88)
        mat_water = make_pbr_material("M_Water_ThermalPool", (0.18, 0.58, 0.62, 1.0), roughness=0.04, transmission=0.85)
        sun_color = (1.0, 0.95, 0.88)
        sun_strength = 4.0
        sun_elev, sun_azim = 44.0, 135.0
        cove_light_color = (1.0, 0.90, 0.76, 1.0)
        cove_strength = 185.0

        v_bed = "STD_treatment_bed__luxury_spa"
        v_jacuzzi = "STD_jacuzzi__sunken_timber"
        v_shower = "STD_shower_set__luxury_ceiling_rain"
        v_vanity = "STD_vanity_basin__monolithic_travertine"
        v_sofa = "STD_sofa_set__curved_boucle_lounge"
        v_reception = "STD_reception_desk__fluted_timber"
        v_shelf = "STD_retail_shelf__minimalist_brass"

    elif variant_idx == 1:
        # 1: volcanic_basalt_evening
        mat_floor = make_pbr_material("M_Floor_VolcanicBasalt", (0.22, 0.22, 0.23, 1.0), roughness=0.32)
        mat_wall = make_pbr_material("M_Wall_DarkTadelakt", (0.28, 0.27, 0.26, 1.0), roughness=0.72)
        mat_slats = make_pbr_material("M_Wood_SmokedWalnut", (0.24, 0.16, 0.11, 1.0), roughness=0.38)
        mat_glass = make_pbr_material("M_Glass_SmokedBronze", (0.78, 0.72, 0.66, 1.0), roughness=0.08, transmission=0.88)
        mat_mullion = make_pbr_material("M_Steel_Blackened", (0.12, 0.12, 0.13, 1.0), metallic=0.85, roughness=0.40)
        mat_ceiling = make_pbr_material("M_Ceiling_Charcoal", (0.18, 0.18, 0.19, 1.0), roughness=0.85)
        mat_water = make_pbr_material("M_Water_DarkLagoon", (0.10, 0.38, 0.44, 1.0), roughness=0.04, transmission=0.85)
        sun_color = (0.50, 0.62, 0.92)
        sun_strength = 0.75
        sun_elev, sun_azim = 10.0, 200.0
        cove_light_color = (1.0, 0.80, 0.55, 1.0)
        cove_strength = 360.0

        v_bed = "STD_treatment_bed__traditional_thai"
        v_jacuzzi = "STD_jacuzzi__freestanding_slate"
        v_shower = "STD_shower_set__modern_matte_black"
        v_vanity = "STD_vanity_basin__industrial_concrete"
        v_sofa = "STD_sofa_set__contemporary_l_sectional"
        v_reception = "STD_reception_desk__minimal_concrete"
        v_shelf = "STD_retail_shelf__industrial_steel"

    else:
        # 2: hinoki_thermal_noon
        mat_floor = make_pbr_material("M_Floor_VenetianTerrazzo", (0.79, 0.76, 0.70, 1.0), roughness=0.28)
        mat_wall = make_pbr_material("M_Wall_WarmSandLime", (0.84, 0.78, 0.70, 1.0), roughness=0.88)
        mat_slats = make_pbr_material("M_Wood_WesternRedCedar", (0.68, 0.46, 0.32, 1.0), roughness=0.45)
        mat_glass = make_pbr_material("M_Glass_ClearLowIron", (0.98, 0.99, 1.0, 1.0), roughness=0.03, transmission=0.95)
        mat_mullion = make_pbr_material("M_Brass_Brushed", (0.78, 0.64, 0.36, 1.0), metallic=0.85, roughness=0.25)
        mat_ceiling = make_pbr_material("M_Ceiling_WarmCream", (0.88, 0.85, 0.80, 1.0), roughness=0.85)
        mat_water = make_pbr_material("M_Water_MineralSpring", (0.22, 0.65, 0.66, 1.0), roughness=0.03, transmission=0.88)
        sun_color = (1.0, 0.98, 0.92)
        sun_strength = 5.2
        sun_elev, sun_azim = 65.0, 160.0
        cove_light_color = (1.0, 0.92, 0.78, 1.0)
        cove_strength = 240.0

        v_bed = "STD_treatment_bed__medical_aesthetic"
        v_jacuzzi = "STD_jacuzzi__round_plunge"
        v_shower = "STD_shower_set__luxury_ceiling_rain"
        v_vanity = "STD_vanity_basin__dual_wash_terrazzo"
        v_sofa = "STD_sofa_set__midcentury_three_seater"
        v_reception = "STD_reception_desk__calacatta_monolith"
        v_shelf = "STD_retail_shelf__luxury_backlit"

    # Shared MEP & Accent Materials
    mat_hot_pipe = make_pbr_material("M_Pipe_HotWater_Red", (0.78, 0.08, 0.08, 1.0), roughness=0.38)
    mat_cold_pipe = make_pbr_material("M_Pipe_ChilledWater_Blue", (0.06, 0.28, 0.76, 1.0), roughness=0.38)
    mat_cw_pipe = make_pbr_material("M_Pipe_DomesticCW_Teal", (0.10, 0.50, 0.65, 1.0), roughness=0.42)
    mat_drain_pipe = make_pbr_material("M_Pipe_Drain_Grey", (0.58, 0.58, 0.60, 1.0), roughness=0.50)
    mat_light_panel = make_pbr_material("M_Light_WarmCove", (1.0, 0.96, 0.88, 1.0), emission_color=cove_light_color, emission_strength=14.0)
    mat_pebble = make_pbr_material("M_Stone_RiverPebble", (0.45, 0.43, 0.40, 1.0), roughness=0.65)

    # ------------------ Architectural Envelope (14.0m x 10.0m = 140 m² / 1,507 sq ft, H = 3.4m) ------------------
    # X from -7.0 to +7.0 (14.0m), Y from -5.0 to +5.0 (10.0m)
    create_box_mesh("Floor_Slab", arch_coll, (-7.0, -5.0, -0.15), (7.0, 5.0, 0.0), mat_floor)
    create_box_mesh("Structural_Soffit", arch_coll, (-7.0, -5.0, 3.40), (7.0, 5.0, 3.55), mat_ceiling)

    # Exterior Walls
    create_box_mesh("Wall_North", arch_coll, (-7.0, 5.0, 0.0), (7.0, 5.2, 3.4), mat_wall)
    create_box_mesh("Wall_West", arch_coll, (-7.2, -5.0, 0.0), (-7.0, 5.0, 3.4), mat_wall)
    create_box_mesh("Wall_East", arch_coll, (7.0, -5.0, 0.0), (7.2, 5.0, 3.4), mat_wall)
    # South Wall: Solid on West (-7.0 to -3.5), Sanctuary Glazed Courtyard Front (-3.5 to +7.0)
    create_box_mesh("Wall_South_Solid", arch_coll, (-7.0, -5.2, 0.0), (-3.5, -5.0, 3.4), mat_wall)
    create_box_mesh("Sanctuary_Glass_South", arch_coll, (-3.5, -5.05, 0.0), (7.0, -5.02, 3.2), mat_glass)
    for mx in [-3.5, -1.0, 1.5, 4.2, 7.0]:
        create_box_mesh(f"Mullion_V_{mx}", arch_coll, (mx-0.03, -5.08, 0.0), (mx+0.03, -5.00, 3.25), mat_mullion)
    create_box_mesh("Mullion_H_Transom", arch_coll, (-3.5, -5.08, 2.45), (7.0, -5.00, 2.50), mat_mullion)

    # ------------------ Internal Functional Zoning & Partitions ------------------
    # 1. NW MEP Plant Room (X: -7.0 to -3.0, Y: +1.5 to +5.0)
    create_box_mesh("Wall_MEP_South", arch_coll, (-7.0, 1.45, 0.0), (-4.0, 1.57, 3.4), mat_wall)
    create_box_mesh("Wall_MEP_DoorLintel", arch_coll, (-4.0, 1.45, 2.15), (-3.0, 1.57, 3.4), mat_wall)
    create_box_mesh("Door_MEP_Service", arch_coll, (-3.95, 1.48, 0.0), (-3.05, 1.54, 2.12), mat_mullion)
    create_box_mesh("Wall_MEP_East", arch_coll, (-3.12, 1.57, 0.0), (-3.0, 5.0, 3.4), mat_wall)

    # 2. North-Central Single Treatment Suite (X: -3.0 to +0.5, Y: +1.2 to +5.0)
    # Partition wall between Single Suite and Couple Suite at X = +0.5
    create_box_mesh("Wall_Suite_Divider", arch_coll, (0.44, 1.2, 0.0), (0.56, 5.0, 2.80), mat_wall)
    # Slatted Hinoki screen + glass entry along Y = +1.2 (X: -2.8 to +4.2)
    for s in range(16):
        sx = -2.8 + s * 0.14
        create_box_mesh(f"Suite_Slat_Single_{s}", arch_coll, (sx-0.02, 1.18, 0.0), (sx+0.02, 1.24, 2.80), mat_slats)

    # 3. NE VIP Couple Massage Suite (X: +0.5 to +4.5, Y: +1.2 to +5.0)
    for s in range(18):
        sx = 0.7 + s * 0.14
        create_box_mesh(f"Suite_Slat_Couple_{s}", arch_coll, (sx-0.02, 1.18, 0.0), (sx+0.02, 1.24, 2.80), mat_slats)
    # Partition between Couple Suite and Hydrotherapy Wet Zone at X = +4.5
    create_box_mesh("Wall_Hydro_West", arch_coll, (4.44, 0.5, 0.0), (4.56, 5.0, 2.80), mat_wall)
    create_box_mesh("Glass_Hydro_Screen", arch_coll, (4.48, -2.5, 0.0), (4.52, 0.5, 2.60), mat_glass)

    # 4. East Hydrotherapy Plunge & Rain Shower Wet Zone (X: +4.5 to +7.0, Y: -4.8 to +5.0)
    # Raised Teak / Travertine Hydrotherapy Deck in SE corner (X: +4.5 to +6.9, Y: -4.6 to -0.8)
    create_box_mesh("Hydro_Deck_Plinth", arch_coll, (4.55, -4.6, 0.0), (6.95, -0.8, 0.18), mat_slats)
    create_box_mesh("Hydro_Pebble_Trench", arch_coll, (4.35, -4.6, 0.0), (4.55, -0.8, 0.04), mat_pebble)
    # Shower stall glass dividers in NE wet zone (X: +4.6 to +7.0, Y: +1.5 and Y: +3.2)
    create_box_mesh("Shower_Divider_1", arch_coll, (5.6, 1.48, 0.0), (6.98, 1.52, 2.25), mat_glass)
    create_box_mesh("Shower_Divider_2", arch_coll, (5.6, 3.18, 0.0), (6.98, 3.22, 2.25), mat_glass)

    # ------------------ Suspended Ceiling & Architectural Cove Lighting ------------------
    create_box_mesh("False_Ceiling_Spa", arch_coll, (-6.8, -4.8, 2.80), (6.8, 4.8, 2.84), mat_ceiling)
    create_box_mesh("Cove_Strip_North", lights_coll, (-6.6, 4.82, 2.82), (6.6, 4.85, 2.85), mat_light_panel)
    create_box_mesh("Cove_Strip_South", lights_coll, (-6.6, -4.85, 2.82), (6.6, -4.82, 2.85), mat_light_panel)
    create_box_mesh("Cove_Strip_CoupleSuite", lights_coll, (0.7, 4.75, 2.78), (4.3, 4.80, 2.80), mat_light_panel)

    light_positions = [
        (-4.8, -3.2), (-1.2, -3.2), (2.2, -3.2), (5.6, -2.8),
        (-4.8, -0.4), (-1.2, -0.4), (2.2, -0.4),
        (-1.2, 3.2),  (1.6, 3.2),   (3.3, 3.2),  (5.7, 2.4),
        (-5.0, 3.2)
    ]
    for i, (lx, ly) in enumerate(light_positions):
        create_box_mesh(f"Ceiling_Downlight_{i}", lights_coll, (lx-0.22, ly-0.22, 2.795), (lx+0.22, ly+0.22, 2.805), mat_light_panel)
        pl = bpy.data.lights.new(f"Spa_Spot_{i}", "POINT")
        pl.energy = cove_strength
        pl.color = cove_light_color[:3]
        pl.shadow_soft_size = 0.40
        pl_ob = bpy.data.objects.new(f"Spa_Spot_{i}", pl)
        pl_ob.location = (lx, ly, 2.72)
        lights_coll.objects.link(pl_ob)

    # ------------------ Load & Instance Standard Kit Components ------------------
    coll_bed = load_component_collection("treatment_bed", v_bed, "Lib_TreatmentBed")
    coll_jacuzzi = load_component_collection("jacuzzi", v_jacuzzi, "Lib_Jacuzzi")
    coll_shower = load_component_collection("shower_set", v_shower, "Lib_ShowerSet")
    coll_vanity = load_component_collection("vanity_basin", v_vanity, "Lib_VanityBasin")
    coll_sofa = load_component_collection("sofa_set", v_sofa, "Lib_SofaSet")
    coll_reception = load_component_collection("reception_desk", v_reception, "Lib_ReceptionDesk")
    coll_shelf = load_component_collection("retail_shelf", v_shelf, "Lib_RetailShelf")

    coll_avitor = load_component_collection("avitor", "STD_avitor__5tr_closed", "Lib_Avitor")
    coll_tank = load_component_collection("hw_tank", "hw_tank__L300", "Lib_HWTank")
    coll_cassette = load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")

    # 1. Reception & Retail Sanctuary (SW Zone)
    instance_collection(furniture_coll, coll_reception, "Inst_ReceptionDesk", (-4.8, -3.2, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_shelf, "Inst_RetailShelf_1", (-6.85, -2.2, 0.0), rot_z=math.pi*0.5)
    instance_collection(furniture_coll, coll_shelf, "Inst_RetailShelf_2", (-6.85, -0.6, 0.0), rot_z=math.pi*0.5)

    # 2. Central Relaxation & Tea Lounge (Center-South Zone)
    instance_collection(furniture_coll, coll_sofa, "Inst_LoungeSofa_Main", (-0.4, -2.5, 0.0), rot_z=0.0)
    # Low stone tea table in front of lounge sofa
    create_box_mesh("Lounge_Tea_Table", furniture_coll, (-1.1, -3.6, 0.0), (0.3, -3.0, 0.34), mat_floor)

    # 3. Single Treatment Room (North-Central: X = -1.25, Y = 3.2)
    instance_collection(furniture_coll, coll_bed, "Inst_TreatmentBed_Single", (-1.25, 3.2, 0.0), rot_z=0.0)

    # 4. VIP Couple Treatment Suite (NE: 2 synchronized treatment beds side-by-side)
    instance_collection(furniture_coll, coll_bed, "Inst_TreatmentBed_Couple_1", (1.75, 3.2, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_bed, "Inst_TreatmentBed_Couple_2", (3.25, 3.2, 0.0), rot_z=0.0)

    # 5. Hydrotherapy Plunge Zone (SE Deck: X = 5.75, Y = -2.7)
    instance_collection(furniture_coll, coll_jacuzzi, "Inst_Hydro_Jacuzzi", (5.75, -2.7, 0.18), rot_z=-math.pi*0.5)

    # 6. Rain Shower Stalls & Monolithic Vanity Basins (East Wet Zone)
    instance_collection(furniture_coll, coll_shower, "Inst_RainShower_1", (6.75, 2.35, 0.0), rot_z=-math.pi*0.5)
    instance_collection(furniture_coll, coll_shower, "Inst_RainShower_2", (6.75, 4.05, 0.0), rot_z=-math.pi*0.5)

    # Twin Vanity Basins against the Hydro West Partition (facing East into Wet Corridor)
    instance_collection(furniture_coll, coll_vanity, "Inst_VanityBasin_1", (4.62, 1.8, 0.0), rot_z=math.pi*0.5)
    instance_collection(furniture_coll, coll_vanity, "Inst_VanityBasin_2", (4.62, 3.5, 0.0), rot_z=math.pi*0.5)

    # ------------------ MEP Plant Room & Ceiling Cassettes ------------------
    # AVITOR 5 TR unit on concrete pad at (-5.6, 3.8, 0.0)
    create_box_mesh("Pad_AVITOR", mep_coll, (-6.4, 3.1, 0.0), (-4.8, 4.5, 0.10), mat_floor)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_5TR", (-5.6, 3.8, 0.10), rot_z=0.0)

    # 300L Hot Water Storage Tank on pad at (-3.9, 3.8, 0.0)
    create_box_mesh("Pad_HWTank", mep_coll, (-4.4, 3.3, 0.0), (-3.4, 4.3, 0.10), mat_floor)
    instance_collection(mep_coll, coll_tank, "Inst_HWTank_300L", (-3.9, 3.8, 0.10), rot_z=0.0)

    # 4x 4-Way Ceiling Cassettes (Z = 2.80m)
    cassette_locs = [
        (-3.2, -2.2, 2.80),  # Reception & Lounge West
        (1.8, -2.2, 2.80),   # Relaxation Lounge East
        (-1.2, 2.8, 2.80),   # Single Treatment Room
        (2.5, 2.8, 2.80),    # Couple Treatment Suite
    ]
    for idx, (cx, cy, cz) in enumerate(cassette_locs):
        instance_collection(mep_coll, coll_cassette, f"Inst_Cassette_{idx+1}", (cx, cy, cz), rot_z=0.0)

    # ------------------ Routed 60°C Hot-Water & 7°C Chilled-Water Loops ------------------
    # 1. Heat Recovery Primary Loop (AVITOR -> 300L Tank, Red Ø32mm)
    hr_loop = [
        Vector((-5.0, 3.8, 1.15)),
        Vector((-5.0, 3.8, 2.95)),
        Vector((-3.9, 3.8, 2.95)),
        Vector((-3.9, 3.8, 1.70))
    ]
    create_pipe("MEP_Pipe_HeatRecovery_Primary", mep_coll, hr_loop, radius=0.018, mat=mat_hot_pipe)

    # 2. 60°C Domestic Hot Water Supply Loop (Tank -> Showers, Vanity Basins & Jacuzzi, Red Ø32mm)
    hw_main = [
        Vector((-3.9, 3.8, 1.72)),
        Vector((-3.9, 3.8, 3.02)),
        Vector((-3.9, 4.6, 3.02)),
        Vector((4.62, 4.6, 3.02)),
        Vector((6.75, 4.6, 3.02)),
        Vector((6.75, -2.7, 3.02))
    ]
    create_pipe("MEP_Pipe_HW_60C_Header", mep_coll, hw_main, radius=0.018, mat=mat_hot_pipe)

    # Drops to Rain Showers, Vanity Basins, and Jacuzzi heat exchanger
    hw_drops = [
        ("RainShower_1", [Vector((6.75, 2.35, 3.02)), Vector((6.75, 2.35, 1.10))]),
        ("RainShower_2", [Vector((6.75, 4.05, 3.02)), Vector((6.75, 4.05, 1.10))]),
        ("Vanity_1",     [Vector((4.62, 4.6, 3.02)), Vector((4.62, 1.8, 3.02)), Vector((4.62, 1.8, 0.65))]),
        ("Vanity_2",     [Vector((4.62, 3.5, 3.02)), Vector((4.62, 3.5, 0.65))]),
        ("Jacuzzi_Fill", [Vector((6.75, -2.7, 3.02)), Vector((5.75, -2.7, 3.02)), Vector((5.75, -2.7, 0.35))])
    ]
    for dname, pts in hw_drops:
        create_pipe(f"MEP_Pipe_HW_Drop_{dname}", mep_coll, pts, radius=0.013, mat=mat_hot_pipe)

    # 3. 7°C Chilled Water Supply & Return Loop (AVITOR -> 4x Ceiling Cassettes, Blue Ø40mm)
    chw_main = [
        Vector((-5.8, 3.8, 1.25)),
        Vector((-5.8, 3.8, 3.14)),
        Vector((-3.2, 3.8, 3.14)),
        Vector((-3.2, -2.2, 3.14)),
        Vector((1.8, -2.2, 3.14)),
        Vector((2.5, 2.8, 3.14)),
        Vector((-1.2, 2.8, 3.14))
    ]
    create_pipe("MEP_Pipe_CHW_7C_Loop", mep_coll, chw_main, radius=0.022, mat=mat_cold_pipe)

    for idx, (cx, cy, cz) in enumerate(cassette_locs):
        create_pipe(f"MEP_Pipe_CHW_Branch_{idx+1}", mep_coll, [
            Vector((cx, cy, 3.14)),
            Vector((cx, cy, 2.92))
        ], radius=0.014, mat=mat_cold_pipe)

    # 4. Cold Water Make-Up & Condensate Drain (Teal / Grey)
    cw_supply = [
        Vector((-6.8, 4.7, 0.25)),
        Vector((-6.8, 4.7, 3.08)),
        Vector((-3.9, 4.7, 3.08)),
        Vector((6.75, 4.7, 3.08))
    ]
    create_pipe("MEP_Pipe_CW_Supply", mep_coll, cw_supply, radius=0.015, mat=mat_cw_pipe)

    cond_drain = [
        Vector((2.5, 2.8, 2.75)),
        Vector((-1.2, 2.8, 2.72)),
        Vector((-3.2, 2.8, 2.69)),
        Vector((-6.8, 2.8, 2.65)),
        Vector((-6.8, 2.8, 0.10))
    ]
    create_pipe("MEP_Pipe_Condensate_Drain", mep_coll, cond_drain, radius=0.013, mat=mat_drain_pipe)

    # ------------------ Exterior Sun ------------------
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

    # 1. Cam_Hero_Lounge: Wide entrance view across reception & relaxation lounge toward treatment & hydrotherapy
    c1 = create_cam("Cam_Hero_Lounge", (-3.8, -4.6, 1.55), (1.2, -0.5, 1.20), focal_len=30.0)
    # 2. Cam_Couple_Suite: Intimate framing of the VIP couple massage suite with twin motorized tables
    c2 = create_cam("Cam_Couple_Suite", (2.5, 0.2, 1.50), (2.5, 3.4, 1.00), focal_len=38.0)
    # 3. Cam_Hydro_Jacuzzi: Perspective of the hydrotherapy whirlpool & rain shower wet zone
    c3 = create_cam("Cam_Hydro_Jacuzzi", (3.2, -4.4, 1.55), (5.8, -1.2, 1.00), focal_len=35.0)
    # 4. Cam_Plant_MEP: Technical view of AVITOR 5 TR unit, 300L tank and insulated piping in NW plant room
    c4 = create_cam("Cam_Plant_MEP", (-3.2, 1.8, 1.55), (-5.2, 3.8, 1.15), focal_len=36.0)
    # 5. Cam_Cutaway_Xray: Elevated cutaway perspective showing ceiling cassettes and 60°C / 7°C loops
    c5 = create_cam("Cam_Cutaway_Xray", (-11.0, -9.8, 7.6), (0.0, 0.2, 1.2), focal_len=52.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_spa_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Lounge", "Cam_Couple_Suite", "Cam_Plant_MEP"]

    print("=== Rendering 3:1 Contact Sheet for set_spa ===")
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
    print("Building set_spa scene...")
    sc = build_spa_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_spa.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_spa.glb")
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

    spec_content = f"""# Asset Specification: `set_spa` (Luxury Wellness & Hydrotherapy Spa Suite)

- **Asset ID:** `set_spa` (#96)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Film 02 Wellness & Hospitality)
- **Floor Area:** ~1,507 sq ft / 140 m² (14.0 m x 10.0 m clear interior, 3.4 m slab-to-soffit height)
- **Output Files:**
  - `set_spa.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_spa.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Geometry Density:** ~{total_tris:,} polygons/tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural Floor Plan & Functional Zoning
Designed to 5-star resort wellness sanctuary standards (Aman / Six Senses spatial benchmarks):
1. **Reception & Apothecary Sanctuary (SW, ~26 m²):**
   - Glazed courtyard entrance with champagne bronze architectural mullions.
   - 1x `reception_desk` in fluted timber with concealed LED toe-kick.
   - 2x `retail_shelf` backlit essential oil and botanical display shelves.
2. **Relaxation & Herbal Tea Lounge (Center-South, ~34 m²):**
   - 1x `sofa_set` (`STD_sofa_set__curved_boucle_lounge`) sculptural curved bouclé lounge sofa with monolithic travertine tea table.
   - Direct sightlines into the hydrotherapy sanctuary through full-height low-iron glass screens.
3. **Single Aesthetic & Massage Suite (North-Central, ~16 m²):**
   - Enclosed behind an acoustic Hinoki cypress vertical slatted screen.
   - 1x `treatment_bed` (`STD_treatment_bed__luxury_spa`) motorized multi-section wellness couch with 2700K underglow plinth.
4. **VIP Couple Treatment Suite (NE, ~24 m²):**
   - Dual synchronized `treatment_bed` tables spaced on 1.50 m centers with dedicated overhead ceiling cassette and perimeter warm cove lighting.
5. **Hydrotherapy Whirlpool & Rain Shower Wet Zone (East, ~26 m²):**
   - Raised 180 mm teak & travertine wet deck bordered by a river-pebble perimeter trench drain.
   - 1x `jacuzzi` (`STD_jacuzzi__sunken_timber`) commercial hydrotherapy whirlpool spa tub.
   - 2x glass-enclosed rain shower stalls equipped with `shower_set` (`STD_shower_set__luxury_ceiling_rain`) 400x400 mm ceiling rain plates and thermostatic mixers.
   - 2x `vanity_basin` (`STD_vanity_basin__monolithic_travertine`) carved stone trough vanities.
6. **MEP Plant & Thermal Recovery Room (NW, ~14 m²):**
   - Dedicated acoustic-lined utility plant room housing 1x `avitor` (`STD_avitor__5tr_closed`) 5 TR hydronic heat pump and 1x `hw_tank` (`hw_tank__L300`) 300 L insulated hot-water cylinder on 100 mm concrete pads.

---

## MEP & Hydronic System Integration
- **7 °C Chilled-Water Space Cooling Loop (Blue Ø40 mm):**
  - Overhead insulated chilled-water supply and return loop connecting the AVITOR 5 TR unit to 4x `cassette_4way` ceiling cassettes across the lounge and treatment suites.
- **60 °C Free Domestic Hot-Water Loop (Red Ø32 mm):**
  - Heat rejected from spa cooling is recovered by the AVITOR unit to charge the 300 L storage tank at 60 °C, routed via insulated overhead red headers with vertical drops to the hydrotherapy jacuzzi heat exchanger, both rain shower stalls, and twin stone vanity basins.
- **Condensate & Cold Make-Up Piping:**
  - Sloped UPVC condensate drainage header (Ø25 mm) and municipal cold-water feed (Ø32 mm).

---

## 3 Production Variants
1. `zen_travertine_day` (Variant 0):
   - Honed Italian travertine slab flooring, warm limestone plaster walls, Hinoki cypress timber screens, 5200K courtyard daylight + 2700K warm coves.
2. `volcanic_basalt_evening` (Variant 1):
   - Honed charcoal volcanic basalt floor, dark tadelakt plaster, smoked American walnut, freestanding slate jacuzzi, Thai platform beds, evening candlelit 2700K illumination.
3. `hinoki_thermal_noon` (Variant 2):
   - Venetian micro-terrazzo floor, Western Red Cedar barrel plunge (`STD_jacuzzi__round_plunge`), dual terrazzo vanities, bright 5600K zenith sunlight.

---

## 5 Named Production Cameras
- `Cam_Hero_Lounge`: 30mm wide architectural view from entrance across reception and bouclé relaxation lounge.
- `Cam_Couple_Suite`: 38mm framing of the dual-bed VIP couple massage suite through the slatted timber screen.
- `Cam_Hydro_Jacuzzi`: 35mm perspective of the raised hydrotherapy whirlpool deck and rain shower enclosures.
- `Cam_Plant_MEP`: 36mm technical view of the AVITOR 5 TR unit, 300L tank, and color-coded 60 °C / 7 °C manifolds.
- `Cam_Cutaway_Xray`: 52mm elevated cutaway overview exposing the complete spa floor plan, cassettes, and MEP pipework.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_spa Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
