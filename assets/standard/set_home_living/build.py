"""set_home_living: Production Ready-Set for Film 01 (#102 Indian Premium 4BHK Open-Plan Living + Dining Hall ~65 m² / 700 sq ft)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- L-shaped sectional lounge (assets/standard/sofa_set)
- 8-seater dining table (assets/standard/dining_set)
- Floor-to-ceiling sliding balcony doors (assets/standard/window_unit)
- Concealed ceiling cassettes (assets/standard/cassette_4way, cassette_1way)
- Wall thermostat (assets/standard/controller_panel)
- Cutaway false ceiling (assets/standard/false_ceiling) showing chilled-water supply/return pipes with zero refrigerant in the living space

Variants:
0: contemporary_italian_marble_day (Statuario marble 1200x1200, fluted walnut media wall, warm chalk plaster, 5400K daylight)
1: warm_indian_teak_evening (Brushed Burma teak herringbone, sandstone travertine wall, brass inlay, 2700K evening cove & pendant ambiance)
2: minimalist_travertine_xray (Honed beige travertine floor, architectural cutaway ceiling & wall channel exposing blue/red insulated chilled-water loop)

Cameras:
- Cam_Hero_Living_Dining (32mm wide panoramic view across L-sectional lounge toward dining hall & balcony)
- Cam_Lounge_Perspective (45mm eye-level view of sectional sofa, coffee table, media wall & 4-way ceiling cassette)
- Cam_Dining_Balcony (50mm framing of 8-seater dining table, sliding glass balcony doors & 1-way cassette)
- Cam_Thermostat_Control (55mm focus on wall-mounted AVITOR smart controller panel with living backdrop)
- Cam_Cutaway_MEP_Ceiling (40mm elevated cutaway perspective revealing false ceiling plenum and zero-refrigerant chilled-water piping)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_home_living")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.06, 0.07, 1.0)
        bg.inputs["Strength"].default_value = 0.55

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

    # Normalize root offset so instancing places object at exact origin
    root_offset = target_root.location.copy()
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

def build_living_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Home_Living")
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
        # 0: contemporary_italian_marble_day
        mat_floor = make_pbr_material("M_Floor_StatuarioMarble", (0.88, 0.87, 0.85, 1.0), roughness=0.18)
        mat_wall = make_pbr_material("M_Wall_WarmChalk", (0.91, 0.89, 0.86, 1.0), roughness=0.82)
        mat_panel = make_pbr_material("M_Wood_FlutedWalnut", (0.32, 0.22, 0.14, 1.0), roughness=0.42)
        mat_glass = make_pbr_material("M_Glass_Balcony", (0.94, 0.98, 1.0, 1.0), roughness=0.04, transmission=0.92)
        mat_mullion = make_pbr_material("M_Alum_AnodizedBronze", (0.35, 0.28, 0.22, 1.0), metallic=0.75, roughness=0.32)
        mat_ceiling = make_pbr_material("M_Ceiling_Gypsum", (0.93, 0.93, 0.91, 1.0), roughness=0.88)
        mat_rug = make_pbr_material("M_Rug_HandloomWool", (0.72, 0.68, 0.62, 1.0), roughness=0.92)
        sun_color = (1.0, 0.96, 0.88)
        sun_strength = 4.5
        sun_elev, sun_azim = 40.0, 150.0
        cove_light_color = (1.0, 0.90, 0.76, 1.0)
        cove_strength = 180.0

        v_sofa = "STD_sofa_set__contemporary_l_sectional"
        v_dining = "STD_dining_set__calacatta_marble_oval"
        v_window = "STD_window_unit__sliding_2track"
        v_ctrl = "STD_controller_panel__white"
        v_ceiling = "STD_false_ceiling__gypsum"

    elif variant_idx == 1:
        # 1: warm_indian_teak_evening
        mat_floor = make_pbr_material("M_Floor_BurmaTeak", (0.48, 0.31, 0.18, 1.0), roughness=0.30)
        mat_wall = make_pbr_material("M_Wall_SandstoneLime", (0.78, 0.72, 0.64, 1.0), roughness=0.85)
        mat_panel = make_pbr_material("M_Wood_SmokedTeak", (0.24, 0.15, 0.09, 1.0), roughness=0.38)
        mat_glass = make_pbr_material("M_Glass_Tinted", (0.85, 0.90, 0.95, 1.0), roughness=0.06, transmission=0.88)
        mat_mullion = make_pbr_material("M_Brass_Antique", (0.72, 0.56, 0.28, 1.0), metallic=0.85, roughness=0.28)
        mat_ceiling = make_pbr_material("M_Ceiling_WarmCream", (0.86, 0.82, 0.76, 1.0), roughness=0.85)
        mat_rug = make_pbr_material("M_Rug_JaipurSilk", (0.58, 0.32, 0.24, 1.0), roughness=0.88)
        sun_color = (0.50, 0.62, 0.92)
        sun_strength = 0.75
        sun_elev, sun_azim = 10.0, 200.0
        cove_light_color = (1.0, 0.80, 0.55, 1.0)
        cove_strength = 360.0

        v_sofa = "STD_sofa_set__curved_boucle_lounge"
        v_dining = "STD_dining_set__solid_walnut_live_edge"
        v_window = "STD_window_unit__sliding_2track"
        v_ctrl = "STD_controller_panel__black"
        v_ceiling = "STD_false_ceiling__gypsum"

    else:
        # 2: minimalist_travertine_xray
        mat_floor = make_pbr_material("M_Floor_HonedTravertine", (0.80, 0.76, 0.68, 1.0), roughness=0.34)
        mat_wall = make_pbr_material("M_Wall_ArchitecturalConcrete", (0.82, 0.81, 0.79, 1.0), roughness=0.78)
        mat_panel = make_pbr_material("M_Wood_AshVeneer", (0.68, 0.56, 0.42, 1.0), roughness=0.45)
        mat_glass = make_pbr_material("M_Glass_Clear", (0.96, 0.98, 1.0, 1.0), roughness=0.04, transmission=0.94)
        mat_mullion = make_pbr_material("M_Steel_MatteBlack", (0.15, 0.15, 0.16, 1.0), metallic=0.8, roughness=0.4)
        mat_ceiling = make_pbr_material("M_Ceiling_CutawayXray", (0.90, 0.90, 0.88, 1.0), roughness=0.25, transmission=0.65)
        mat_rug = make_pbr_material("M_Rug_MinimalistJute", (0.68, 0.62, 0.50, 1.0), roughness=0.95)
        sun_color = (1.0, 0.98, 0.92)
        sun_strength = 5.0
        sun_elev, sun_azim = 55.0, 165.0
        cove_light_color = (1.0, 0.92, 0.80, 1.0)
        cove_strength = 240.0

        v_sofa = "STD_sofa_set__midcentury_three_seater"
        v_dining = "STD_dining_set__minimalist_glass_terrazzo"
        v_window = "STD_window_unit__sliding_2track"
        v_ctrl = "STD_controller_panel__black"
        v_ceiling = "STD_false_ceiling__open"

    # Shared MEP & Accent Materials
    mat_chw_supply = make_pbr_material("M_Pipe_CHW_Supply_Blue", (0.06, 0.32, 0.82, 1.0), roughness=0.35)
    mat_chw_return = make_pbr_material("M_Pipe_CHW_Return_Cyan", (0.12, 0.62, 0.78, 1.0), roughness=0.38)
    mat_hw_pipe = make_pbr_material("M_Pipe_HW_Crimson", (0.82, 0.10, 0.10, 1.0), roughness=0.35)
    mat_drain_pipe = make_pbr_material("M_Pipe_Condensate_Grey", (0.58, 0.60, 0.62, 1.0), roughness=0.45)
    mat_brass = make_pbr_material("M_Accent_BrushedBrass", (0.85, 0.68, 0.30, 1.0), metallic=0.9, roughness=0.25)
    mat_tv_screen = make_pbr_material("M_TV_OLED_Screen", (0.02, 0.02, 0.03, 1.0), metallic=0.1, roughness=0.08)
    mat_light_emit = make_pbr_material("M_LED_WarmStrip", (1.0, 0.95, 0.85, 1.0), emission_color=cove_light_color, emission_strength=14.0)
    mat_balcony_deck = make_pbr_material("M_Balcony_DeckWood", (0.45, 0.32, 0.20, 1.0), roughness=0.55)

    # ------------------ Architectural Envelope (~65 m²: 10.0m x 6.5m x 3.2m) ------------------
    # Main Living + Dining Hall: X from -5.0 to +5.0 (10m), Y from -3.25 to +3.25 (6.5m), Z from 0.0 to 3.2m
    create_box_mesh("Floor_Slab_Main", arch_coll, (-5.0, -3.25, -0.15), (5.0, 3.25, 0.0), mat_floor)
    # Balcony Deck outside South sliding doors: Y from -4.75 to -3.25
    create_box_mesh("Balcony_Deck_Slab", arch_coll, (-5.0, -4.75, -0.18), (5.0, -3.25, -0.02), mat_balcony_deck)
    create_box_mesh("Balcony_Glass_Railing", arch_coll, (-4.9, -4.70, -0.02), (4.9, -4.66, 1.05), mat_glass)
    create_box_mesh("Balcony_Top_Handrail", arch_coll, (-4.95, -4.72, 1.05), (4.95, -4.64, 1.10), mat_mullion)

    # Structural Ceiling Soffit (Z: 3.20 to 3.35)
    create_box_mesh("Structural_Soffit", arch_coll, (-5.0, -3.25, 3.20), (5.0, 3.25, 3.35), mat_ceiling)

    # North Wall (Main Feature & Dining Backdrop): Y = +3.25 to +3.45
    create_box_mesh("Wall_North", arch_coll, (-5.0, 3.25, 0.0), (5.0, 3.45, 3.20), mat_wall)
    # West Wall (TV Media & Feature Wall): X = -5.20 to -5.0
    create_box_mesh("Wall_West", arch_coll, (-5.20, -3.25, 0.0), (-5.0, 3.25, 3.20), mat_wall)
    # East Wall (Foyer Corridor & Kitchen Pass-through): X = +5.0 to +5.20
    create_box_mesh("Wall_East_NorthSeg", arch_coll, (5.0, 0.8, 0.0), (5.20, 3.25, 3.20), mat_wall)
    create_box_mesh("Wall_East_SouthSeg", arch_coll, (5.0, -3.25, 0.0), (5.20, -1.2, 3.20), mat_wall)
    create_box_mesh("Wall_East_PortalHeader", arch_coll, (5.0, -1.2, 2.40), (5.20, 0.8, 3.20), mat_wall)

    # South Wall (Floor-to-Ceiling Sliding Balcony Facade): Y = -3.25
    # Solid piers at corners and center mullion column
    create_box_mesh("Wall_South_PierWest", arch_coll, (-5.0, -3.40, 0.0), (-4.2, -3.25, 3.20), mat_wall)
    create_box_mesh("Wall_South_PierCenter", arch_coll, (-0.3, -3.40, 0.0), (0.3, -3.25, 3.20), mat_wall)
    create_box_mesh("Wall_South_PierEast", arch_coll, (4.2, -3.40, 0.0), (5.0, -3.25, 3.20), mat_wall)
    create_box_mesh("Wall_South_Header", arch_coll, (-4.2, -3.40, 2.65), (4.2, -3.25, 3.20), mat_wall)

    # Fluted Timber Media Console & Feature Wall on West Wall (X = -4.98 to -4.85)
    create_box_mesh("Media_Wall_Backpanel", arch_coll, (-4.98, -2.2, 0.30), (-4.92, 1.8, 2.65), mat_panel)
    for i in range(28):
        sy = -2.1 + i * (3.8 / 27.0)
        create_box_mesh(f"Media_Flute_{i}", arch_coll, (-4.92, sy-0.02, 0.30), (-4.88, sy+0.02, 2.65), mat_panel)
    # Floating Low Media Console Credenza
    create_box_mesh("Media_Console_Credenza", furniture_coll, (-4.88, -1.9, 0.25), (-4.38, 1.5, 0.55), mat_panel)
    create_box_mesh("Media_Console_MarbleTop", furniture_coll, (-4.89, -1.92, 0.55), (-4.36, 1.52, 0.58), mat_floor)
    # 77-inch OLED Wall-Mounted TV
    create_box_mesh("OLED_TV_77", furniture_coll, (-4.86, -1.05, 0.85), (-4.82, 0.65, 1.85), mat_tv_screen)

    # Dining Credenza & Brass Inlay Wall Feature on North Wall (X: 1.0 to 4.2, Y: 3.15)
    create_box_mesh("Dining_Feature_Panel", arch_coll, (0.8, 3.18, 0.0), (4.4, 3.25, 2.75), mat_panel)
    create_box_mesh("Dining_Brass_Inlay_1", arch_coll, (1.5, 3.17, 0.0), (1.53, 3.25, 2.75), mat_brass)
    create_box_mesh("Dining_Brass_Inlay_2", arch_coll, (3.7, 3.17, 0.0), (3.73, 3.25, 2.75), mat_brass)
    create_box_mesh("Dining_Sideboard_Buffet", furniture_coll, (1.2, 2.65, 0.0), (4.0, 3.17, 0.82), mat_panel)
    create_box_mesh("Dining_Sideboard_Top", furniture_coll, (1.18, 2.63, 0.82), (4.02, 3.18, 0.86), mat_floor)

    # Area Rug under Lounge Sectional
    create_box_mesh("Lounge_Area_Rug", furniture_coll, (-4.1, -2.3, 0.0), (-0.4, 1.9, 0.015), mat_rug)

    # ------------------ Cutaway False Ceiling & Perimeter Cove Lighting ------------------
    # Suspended gypsum ceiling at Z = 2.75m, with strategic cutaway zone along North-Center plenum
    # to proudly display the zero-refrigerant chilled-water supply/return piping & cassettes!
    create_box_mesh("False_Ceiling_SouthWing", arch_coll, (-4.7, -3.0, 2.72), (4.7, 0.5, 2.77), mat_ceiling)
    create_box_mesh("False_Ceiling_NorthEastWing", arch_coll, (1.2, 0.5, 2.72), (4.7, 2.9, 2.77), mat_ceiling)
    # Cutaway Rim Trim in Brushed Brass highlighting the MEP inspection opening (X: -4.7 to +1.2, Y: +0.5 to +2.9)
    create_box_mesh("Ceiling_Cutaway_Trim_S", arch_coll, (-4.7, 0.48, 2.71), (1.2, 0.52, 2.78), mat_brass)
    create_box_mesh("Ceiling_Cutaway_Trim_E", arch_coll, (1.18, 0.48, 2.71), (1.22, 2.9, 2.78), mat_brass)

    # Warm LED Cove Strips
    create_box_mesh("LED_Cove_South", lights_coll, (-4.6, -2.98, 2.76), (4.6, -2.94, 2.79), mat_light_emit)
    create_box_mesh("LED_Cove_North", lights_coll, (-4.6, 2.88, 2.76), (4.6, 2.92, 2.79), mat_light_emit)
    create_box_mesh("LED_Cove_Media", lights_coll, (-4.90, -2.1, 2.64), (-4.86, 1.7, 2.67), mat_light_emit)

    # Designer Chandelier over 8-Seater Dining Table (X = 2.4, Y = 0.0, Z = 2.15)
    create_box_mesh("Chandelier_Canopy", lights_coll, (2.25, -0.15, 2.70), (2.55, 0.15, 2.73), mat_brass)
    create_box_mesh("Chandelier_Linear_Bar", lights_coll, (1.5, -0.04, 2.05), (3.3, 0.04, 2.10), mat_brass)
    create_box_mesh("Chandelier_LED_Diffuser", lights_coll, (1.52, -0.03, 2.02), (3.28, 0.03, 2.05), mat_light_emit)

    # Interior Illumination Point Lights
    light_coords = [
        (-2.5, -1.0, 2.60, cove_strength),
        (-2.5, 1.5, 2.60, cove_strength * 0.9),
        (2.4, 0.0, 1.95, cove_strength * 1.25),
        (2.4, -2.0, 2.60, cove_strength * 0.85),
        (0.0, 1.8, 2.95, 160.0) # Plenum highlight light so pipes gleam clearly
    ]
    for idx, (lx, ly, lz, l_energy) in enumerate(light_coords):
        pl = bpy.data.lights.new(f"Living_Light_{idx}", "POINT")
        pl.energy = l_energy
        pl.color = cove_light_color[:3]
        pl.shadow_soft_size = 0.45
        pl_ob = bpy.data.objects.new(f"Living_Light_{idx}", pl)
        pl_ob.location = (lx, ly, lz)
        lights_coll.objects.link(pl_ob)

    # ------------------ Linked Standard Kit Components ------------------
    coll_sofa = load_component_collection("sofa_set", v_sofa, "Lib_SofaSet")
    coll_dining = load_component_collection("dining_set", v_dining, "Lib_DiningSet")
    coll_window = load_component_collection("window_unit", v_window, "Lib_WindowUnit")
    coll_cass4 = load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")
    coll_cass1 = load_component_collection("cassette_1way", "STD_cassette_1way", "Lib_Cassette1Way")
    coll_ctrl = load_component_collection("controller_panel", v_ctrl, "Lib_ControllerPanel")
    coll_fceil = load_component_collection("false_ceiling", v_ceiling, "Lib_FalseCeiling")

    # 1. L-Shaped Sectional Lounge in West Living Zone (facing West TV wall / Center)
    instance_collection(furniture_coll, coll_sofa, "Inst_Sofa_Sectional", (-2.1, -0.2, 0.02), rot=(0, 0, -math.pi*0.5))

    # 2. 8-Seater Dining Table in East Dining Zone
    instance_collection(furniture_coll, coll_dining, "Inst_Dining_Set_8Seater", (2.4, -0.1, 0.0), rot=(0, 0, math.pi*0.5))

    # 3. Floor-to-Ceiling Sliding Balcony Doors (South Facade Y = -3.32)
    instance_collection(arch_coll, coll_window, "Inst_Sliding_Balcony_West", (-2.25, -3.32, 0.0), rot=(0, 0, 0.0), scale=(1.55, 1.0, 1.25))
    instance_collection(arch_coll, coll_window, "Inst_Sliding_Balcony_East", (2.25, -3.32, 0.0), rot=(0, 0, 0.0), scale=(1.55, 1.0, 1.25))

    # 4. Cutaway False Ceiling Modules in Plenum (Z = 2.75m)
    instance_collection(arch_coll, coll_fceil, "Inst_False_Ceiling_Module_1", (-2.2, 1.6, 2.75), rot=(0, 0, 0.0))
    instance_collection(arch_coll, coll_fceil, "Inst_False_Ceiling_Module_2", (0.2, 1.6, 2.75), rot=(0, 0, 0.0))

    # 5. Concealed Ceiling Cassettes (4-way in Living Zone, 1-way in Dining Zone & Lounge Perimeter)
    instance_collection(mep_coll, coll_cass4, "Inst_Cassette_4Way_Living", (-2.2, 0.2, 2.74), rot=(0, 0, 0.0))
    instance_collection(mep_coll, coll_cass4, "Inst_Cassette_4Way_Dining", (2.4, 0.2, 2.74), rot=(0, 0, 0.0))
    instance_collection(mep_coll, coll_cass1, "Inst_Cassette_1Way_SouthBalcony", (-2.2, -2.4, 2.74), rot=(0, 0, 0.0))
    instance_collection(mep_coll, coll_cass1, "Inst_Cassette_1Way_NorthDining", (2.4, 2.2, 2.74), rot=(0, 0, math.pi))

    # 6. Wall Thermostat (AVITOR Smart Controller Panel on East Corridor Portal Pier at eye level Z = 1.45m)
    instance_collection(mep_coll, coll_ctrl, "Inst_Thermostat_Controller", (4.98, 1.15, 1.45), rot=(0, 0, -math.pi*0.5), scale=(1.5, 1.5, 1.5))

    # ------------------ Routed MEP Chilled-Water & Hot-Water Piping (Zero Refrigerant Inside!) ------------------
    # Chilled-Water Supply Header (Blue Ø32mm insulated) entering from East Utility Balcony through ceiling plenum (Z = 2.96m)
    chw_supply_main = [
        Vector((5.0, 1.8, 2.96)),    # Entry from Kitchen/Utility AVITOR hydro-box
        Vector((2.4, 1.8, 2.96)),    # Above Dining zone
        Vector((-2.2, 1.8, 2.96)),   # Through cutaway ceiling opening!
        Vector((-4.2, 1.8, 2.96))    # Continuing to Master Bedroom FCU
    ]
    create_pipe("MEP_CHW_Supply_Header", mep_coll, chw_supply_main, radius=0.022, mat=mat_chw_supply)

    # Supply Branches to 4-Way & 1-Way Cassettes
    chw_branch_living = [
        Vector((-2.2, 1.8, 2.96)),
        Vector((-2.2, 0.2, 2.96)),
        Vector((-2.2, 0.2, 2.82))
    ]
    create_pipe("MEP_CHW_Supply_Branch_Living4Way", mep_coll, chw_branch_living, radius=0.016, mat=mat_chw_supply)

    chw_branch_south1way = [
        Vector((-2.2, 0.2, 2.96)),
        Vector((-2.2, -2.4, 2.96)),
        Vector((-2.2, -2.4, 2.82))
    ]
    create_pipe("MEP_CHW_Supply_Branch_South1Way", mep_coll, chw_branch_south1way, radius=0.014, mat=mat_chw_supply)

    chw_branch_dining = [
        Vector((2.4, 1.8, 2.96)),
        Vector((2.4, 0.2, 2.96)),
        Vector((2.4, 0.2, 2.82))
    ]
    create_pipe("MEP_CHW_Supply_Branch_Dining4Way", mep_coll, chw_branch_dining, radius=0.016, mat=mat_chw_supply)

    chw_branch_north1way = [
        Vector((2.4, 1.8, 2.96)),
        Vector((2.4, 2.2, 2.96)),
        Vector((2.4, 2.2, 2.82))
    ]
    create_pipe("MEP_CHW_Supply_Branch_North1Way", mep_coll, chw_branch_north1way, radius=0.014, mat=mat_chw_supply)

    # Chilled-Water Return Header (Cyan-Blue Ø32mm insulated, parallel at Y = 1.95, Z = 2.96m)
    chw_return_main = [
        Vector((-4.2, 1.95, 2.96)),
        Vector((-2.2, 1.95, 2.96)),
        Vector((2.4, 1.95, 2.96)),
        Vector((5.0, 1.95, 2.96))
    ]
    create_pipe("MEP_CHW_Return_Header", mep_coll, chw_return_main, radius=0.022, mat=mat_chw_return)

    chw_ret_living = [
        Vector((-2.05, 0.2, 2.82)),
        Vector((-2.05, 0.2, 2.96)),
        Vector((-2.05, 1.95, 2.96))
    ]
    create_pipe("MEP_CHW_Return_Branch_Living", mep_coll, chw_ret_living, radius=0.016, mat=mat_chw_return)

    # Domestic 60°C Hot-Water Trunk Line (Crimson Ø25mm insulated) passing through ceiling plenum from Utility Tank to Bedrooms/Bathrooms
    hw_trunk = [
        Vector((5.0, 2.15, 3.04)),
        Vector((0.0, 2.15, 3.04)),
        Vector((-4.5, 2.15, 3.04))
    ]
    create_pipe("MEP_HW_60C_Trunk_Line", mep_coll, hw_trunk, radius=0.018, mat=mat_hw_pipe)

    # Sloped Condensate Drain Line (Grey PVC Ø25mm)
    drain_line = [
        Vector((-2.2, 0.2, 2.80)),
        Vector((-2.2, 2.30, 2.78)),
        Vector((2.4, 2.30, 2.74)),
        Vector((4.85, 2.30, 2.70)),
        Vector((4.85, 2.30, 0.10))
    ]
    create_pipe("MEP_Condensate_Drain_Line", mep_coll, drain_line, radius=0.014, mat=mat_drain_pipe)

    # ------------------ Exterior Sun & Sky ------------------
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

    # 1. Cam_Hero_Living_Dining: Wide 32mm panoramic framing from SW balcony entrance across sectional lounge & dining hall
    c1 = create_cam("Cam_Hero_Living_Dining", (-4.1, -2.8, 1.55), (1.2, 0.8, 1.25), focal_len=32.0)
    # 2. Cam_Lounge_Perspective: 42mm eye-level perspective of sectional sofa, walnut media wall & ceiling cassette
    c2 = create_cam("Cam_Lounge_Perspective", (1.2, -1.8, 1.45), (-3.2, 0.2, 1.20), focal_len=42.0)
    # 3. Cam_Dining_Balcony: 45mm framing of 8-seater oval marble dining set, chandelier & sliding glass balcony doors
    c3 = create_cam("Cam_Dining_Balcony", (-0.5, 2.5, 1.50), (2.4, -0.6, 1.15), focal_len=45.0)
    # 4. Cam_Thermostat_Control: 55mm close-medium shot of AVITOR wall controller panel with dining/living backdrop
    c4 = create_cam("Cam_Thermostat_Control", (3.2, 1.15, 1.45), (4.98, 1.15, 1.45), focal_len=55.0)
    # 5. Cam_Cutaway_MEP_Ceiling: 38mm elevated perspective looking into the cutaway false ceiling plenum & chilled-water pipes
    c5 = create_cam("Cam_Cutaway_MEP_Ceiling", (-4.2, -2.2, 2.35), (0.2, 1.8, 2.85), focal_len=38.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_home_living_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Living_Dining", "Cam_Lounge_Perspective", "Cam_Cutaway_MEP_Ceiling"]

    print("=== Rendering 3:1 Contact Sheet for set_home_living ===")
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
    print("Building set_home_living scene...")
    sc = build_living_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_home_living.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_home_living.glb")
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

    spec_content = f"""# Asset Specification: `set_home_living` (Indian Premium 4BHK Open-Plan Living + Dining Hall)

- **Asset ID:** `set_home_living` (#102)
- **Category:** Tier 5 Production Accelerators — B1 Residential Ready Sets (Film 01)
- **Floor Area:** ~65 m² / 700 sq ft (10.0 m x 6.5 m clear interior + 1.5 m wide sit-out balcony, 3.2 m slab-to-soffit height)
- **Output Files:**
  - `set_home_living.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_home_living.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Functional Zoning
Designed for Film 01's Residential Hero narrative showcasing how an Indian luxury 4BHK apartment achieves whisper-quiet central cooling with zero refrigerant inside the living space:
1. **Formal Living & Media Lounge (West Wing, ~36 m²):**
   - `sofa_set` (`STD_sofa_set__contemporary_l_sectional`) anchored on a handloom wool area rug.
   - Full-height fluted walnut acoustic feature wall with floating marble-top credenza and 77" OLED display.
   - Direct southern daylight through floor-to-ceiling `window_unit` (`STD_window_unit__sliding_2track`) opening onto a timber-decked balcony with frameless glass railing.
2. **8-Seater Dining Hall (East Wing, ~29 m²):**
   - `dining_set` (`STD_dining_set__calacatta_marble_oval`) positioned beneath a brushed-brass linear LED suspension chandelier.
   - Built-in walnut sideboard buffet with vertical brushed-brass wall inlays.
   - Portal pass-through to the modular kitchen (`set_home_kitchen`) where the AVITOR smart `controller_panel` is mounted at 1.45 m eye level.
3. **Cutaway False Ceiling Plenum (Z = 2.75 m to 3.20 m):**
   - Incorporates `false_ceiling` modules (`STD_false_ceiling__gypsum` / `STD_false_ceiling__open`) framed with a brass inspection cutaway trim along the North-Center ceiling bay.
   - Exposes the insulated blue/cyan chilled-water supply and return headers (`Ø32 mm`) and crimson `60 °C` domestic hot-water trunk line (`Ø25 mm`) feeding the apartment.

---

## MEP & HVAC System Integration
- **Zero Refrigerant in Living Space:**
  - 2x `cassette_4way` units (Living center & Dining center) + 2x `cassette_1way` perimeter curtain units (South balcony glazing & North dining wall).
  - Fed exclusively by insulated chilled-water supply (`M_Pipe_CHW_Supply_Blue`) and return (`M_Pipe_CHW_Return_Cyan`) loops from the outdoor AVITOR 5 TR unit on the utility balcony.
  - Gravity-sloped PVC condensate drain header (`Ø25 mm`) routed to the East service shaft.
- **Smart Zone Control:**
  - Wall-mounted `controller_panel` (`STD_controller_panel__white` / `black`) on the East corridor pier regulating water-loop zone valves and domestic hot-water temperature.

---

## 3 Production Variants
1. `contemporary_italian_marble_day`:
   - Polished Statuario 1200x1200 mm marble floor, warm chalk walls, fluted American walnut media wall, 5400K natural balcony sunlight.
2. `warm_indian_teak_evening`:
   - Brushed Burma teak floor, sandstone limewash walls, curved bouclé lounge, live-edge walnut dining table, 2700K warm evening cove & chandelier ambiance.
3. `minimalist_travertine_xray`:
   - Honed beige travertine floor, architectural concrete walls, translucent cutaway ceiling (`STD_false_ceiling__open`) highlighting the full chilled-water and hot-water MEP pipe network.

---

## 5 Named Production Cameras
- `Cam_Hero_Living_Dining`: 32mm wide panoramic view across L-sectional lounge toward dining hall & balcony.
- `Cam_Lounge_Perspective`: 42mm eye-level view of sectional sofa, media wall & 4-way ceiling cassette.
- `Cam_Dining_Balcony`: 45mm framing of 8-seater dining table, sliding glass balcony doors & 1-way cassette.
- `Cam_Thermostat_Control`: 55mm focus on wall-mounted AVITOR smart controller panel with living backdrop.
- `Cam_Cutaway_MEP_Ceiling`: 38mm elevated cutaway perspective revealing false ceiling plenum and zero-refrigerant chilled-water piping.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_home_living Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
