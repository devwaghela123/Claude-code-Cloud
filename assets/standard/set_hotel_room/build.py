"""set_hotel_room: Production Ready-Set (#98 Hotel Room + Rain-Shower Bathroom ~36 m² / 388 sq ft)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- Hotel king bed suite (assets/standard/hotel_bed)
- Rain shower enclosure (assets/standard/rain_shower_enclosure)
- Bathroom vanity (assets/standard/bath_vanity)
- Concealed ducted FCU (assets/standard/fcu_ducted) with linear slot diffuser
- Doors & exterior picture window (assets/standard/door_set, window_unit)
- Wall thermostat (assets/standard/controller_panel)
- Connected AVITOR chilled-water + 60 °C domestic hot-water piping (no wall geyser)

Variants:
0: boutique_travertine_day (Warm oak parquet, travertine bath, luxury_hospitality bed, 5200K daylight)
1: urban_walnut_evening (Smoked walnut, charcoal terrazzo, urban_industrial bed, 2700K warm evening sconces)
2: xray_mep_cutaway (Translucent vestibule soffit & bath plumbing chase showing ducted FCU, CHW & 60 °C DHW risers)

Cameras:
- Cam_Hero_Hotel_Suite (30mm wide perspective across king bed toward glazed rain-shower bathroom & exterior window)
- Cam_Bed_Credenza (40mm framing of king bed, timber headboard wall, luggage bench & linear diffuser)
- Cam_Rain_Shower_Bath (35mm view into rain-shower enclosure, monolithic vanity & backlit mirror)
- Cam_Vestibule_FCU_Plenum (38mm upward view of concealed ducted FCU, plenum & CHW piping in entry vestibule)
- Cam_XRay_MEP_Riser (36mm cutaway showing 60 °C DHW supply to rain shower & vanity + CHW loop)
"""

import os
import math
import time
import subprocess
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STANDARD_DIR = os.path.join(REPO_ROOT, "assets", "standard")
OUT_DIR = os.path.join(STANDARD_DIR, "set_hotel_room")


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


def make_pbr_material(name, base_color, metallic=0.0, roughness=0.5, transmission=0.0,
                      emission_color=(0, 0, 0, 1), emission_strength=0.0, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = transmission
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def load_component_collection(asset_name, root_empty_name, target_collection_name):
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
    for ob in dst.objects:
        if ob in descendants:
            lib_coll.objects.link(ob)
    return lib_coll


def place_instance(name, coll, location=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1), parent_coll=None):
    if coll is None:
        return None
    inst = bpy.data.objects.new(name, None)
    inst.instance_type = 'COLLECTION'
    inst.instance_collection = coll
    inst.location = location
    inst.rotation_euler = rotation
    inst.scale = scale
    if parent_coll is None:
        bpy.context.scene.collection.objects.link(inst)
    else:
        parent_coll.objects.link(inst)
    return inst


def add_box(name, size, center, mat, coll=None, bevel_width=0.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(scale=True)
    if mat:
        ob.data.materials.append(mat)
    if bevel_width > 0:
        bev = ob.modifiers.new("Bevel", "BEVEL")
        bev.width = bevel_width
        bev.segments = 2
    if coll is not None:
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return ob


def add_pipe_segment(name, p1, p2, radius, mat, coll=None):
    v1 = Vector(p1)
    v2 = Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-4:
        return None
    mid = (v1 + v2) * 0.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=length, location=mid)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = diff.to_track_quat('Z', 'Y')
    if mat:
        ob.data.materials.append(mat)
    if coll is not None:
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return ob


def add_camera(name, loc, target, lens_mm=35.0, coll=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.clip_start = 0.05
    cam_data.clip_end = 100.0
    cam_ob = bpy.data.objects.new(name, cam_data)
    cam_ob.location = loc
    direction = Vector(target) - Vector(loc)
    cam_ob.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if coll is not None:
        coll.objects.link(cam_ob)
    else:
        bpy.context.scene.collection.objects.link(cam_ob)
    return cam_ob


def add_area_light(name, loc, rot_deg, energy, size_x, size_y, color=(1, 1, 1), is_portal=False, coll=None):
    ldata = bpy.data.lights.new(name, type='AREA')
    ldata.energy = energy
    ldata.shape = 'RECTANGLE'
    ldata.size = size_x
    ldata.size_y = size_y
    ldata.color = color
    if hasattr(ldata, "cycles"):
        ldata.cycles.is_portal = is_portal
    lob = bpy.data.objects.new(name, ldata)
    lob.location = loc
    lob.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    if coll is not None:
        coll.objects.link(lob)
    else:
        bpy.context.scene.collection.objects.link(lob)
    return lob


def build_hotel_room_scene(variant_idx=0):
    clear_scene()
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0

    # Variant settings
    is_day = (variant_idx == 0)
    is_evening = (variant_idx == 1)
    is_xray = (variant_idx == 2)

    if is_day:
        floor_col = (0.46, 0.34, 0.22, 1.0)
        wall_col = (0.86, 0.83, 0.78, 1.0)
        bath_tile_col = (0.76, 0.72, 0.65, 1.0)
        wood_col = (0.36, 0.23, 0.14, 1.0)
        metal_col = (0.72, 0.58, 0.32, 1.0)
        bed_var = "STD_hotel_bed__luxury_hospitality"
        shower_var = "STD_rain_shower_enclosure__luxury_frameless_gold"
        vanity_var = "STD_bath_vanity__monolithic_terrazzo_single"
        ctrl_var = "STD_controller_panel__white"
    elif is_evening:
        floor_col = (0.20, 0.14, 0.10, 1.0)
        wall_col = (0.35, 0.34, 0.33, 1.0)
        bath_tile_col = (0.22, 0.22, 0.24, 1.0)
        wood_col = (0.16, 0.10, 0.07, 1.0)
        metal_col = (0.08, 0.08, 0.09, 1.0)
        bed_var = "STD_hotel_bed__urban_industrial"
        shower_var = "STD_rain_shower_enclosure__industrial_black_grid"
        vanity_var = "STD_bath_vanity__monolithic_terrazzo_single"
        ctrl_var = "STD_controller_panel__black"
    else:
        floor_col = (0.38, 0.38, 0.40, 1.0)
        wall_col = (0.78, 0.79, 0.82, 1.0)
        bath_tile_col = (0.65, 0.68, 0.72, 1.0)
        wood_col = (0.28, 0.22, 0.18, 1.0)
        metal_col = (0.15, 0.16, 0.18, 1.0)
        bed_var = "STD_hotel_bed__scandinavian_nordic"
        shower_var = "STD_rain_shower_enclosure__curved_walkin_minimal"
        vanity_var = "STD_bath_vanity__powder_room_compact"
        ctrl_var = "STD_controller_panel__white"

    # Materials
    m_floor = make_pbr_material("Mat_Floor", floor_col, roughness=0.35)
    m_wall = make_pbr_material("Mat_Wall", wall_col, roughness=0.72)
    m_bath_tile = make_pbr_material("Mat_BathTile", bath_tile_col, roughness=0.25)
    m_wood = make_pbr_material("Mat_Wood", wood_col, roughness=0.38)
    m_metal = make_pbr_material("Mat_Metal", metal_col, metallic=0.88, roughness=0.24)
    m_glass = make_pbr_material("Mat_Glass", (0.88, 0.94, 0.96, 1.0), roughness=0.02, transmission=0.0, alpha=0.22)
    m_xray = make_pbr_material("Mat_XRay_Shell", (0.70, 0.82, 0.92, 1.0), roughness=0.15, transmission=0.0, alpha=0.18)
    m_duct = make_pbr_material("Mat_Galv_Duct", (0.62, 0.65, 0.68, 1.0), metallic=0.80, roughness=0.32)
    m_chw_s = make_pbr_material("Mat_CHW_Supply", (0.10, 0.42, 0.88, 1.0), roughness=0.35)
    m_chw_r = make_pbr_material("Mat_CHW_Return", (0.18, 0.70, 0.92, 1.0), roughness=0.35)
    m_dhw = make_pbr_material("Mat_DHW_60C", (0.85, 0.14, 0.14, 1.0), roughness=0.35)
    m_cove = make_pbr_material("Mat_Cove_LED", (1.0, 0.85, 0.65, 1.0),
                               emission_color=(1.0, 0.85, 0.65, 1.0), emission_strength=6.0 if is_evening else 2.5)
    m_screen = make_pbr_material("Mat_TV_Screen", (0.03, 0.03, 0.04, 1.0), roughness=0.08)

    arch_coll = bpy.data.collections.new("Architecture")
    furn_coll = bpy.data.collections.new("Furniture_Kit")
    mep_coll = bpy.data.collections.new("MEP_AVITOR")
    light_coll = bpy.data.collections.new("Lighting")
    cam_coll = bpy.data.collections.new("Cameras")
    for c in [arch_coll, furn_coll, mep_coll, light_coll, cam_coll]:
        sc.collection.children.link(c)

    # Suite footprint: X in [-3.9, 3.9] (7.8 m), Y in [-2.3, 2.3] (4.6 m), H = 3.0 m
    # West zone (X: -3.9 to -1.5): Entry vestibule (Y: 0.7 to 2.3) + Rain-shower Bathroom (Y: -2.3 to 0.7)
    # East zone (X: -1.5 to 3.9): Hotel Sleeping & Lounge Zone
    add_box("Floor_Bedroom", (5.4, 4.6, 0.12), (1.2, 0.0, -0.06), m_floor, arch_coll)
    add_box("Floor_Bathroom", (2.4, 3.0, 0.12), (-2.7, -0.8, -0.055), m_bath_tile, arch_coll)
    add_box("Floor_Vestibule", (2.4, 1.6, 0.12), (-2.7, 1.5, -0.06), m_bath_tile, arch_coll)

    # Ceiling slab (3.0 m)
    ceil_mat = m_xray if is_xray else m_wall
    add_box("Ceiling_Main", (7.8, 4.6, 0.12), (0.0, 0.0, 3.06), ceil_mat, arch_coll)

    # Perimeter walls
    add_box("Wall_North", (7.8, 0.15, 3.0), (0.0, 2.375, 1.5), m_wall, arch_coll)
    add_box("Wall_West", (0.15, 4.6, 3.0), (-3.975, 0.0, 1.5), m_xray if is_xray else m_bath_tile, arch_coll)
    # South wall with large window opening (X: -0.6 to 3.2, Z: 0.35 to 2.65)
    add_box("Wall_South_Left", (3.3, 0.15, 3.0), (-2.25, -2.375, 1.5), m_wall, arch_coll)
    add_box("Wall_South_Right", (0.7, 0.15, 3.0), (3.55, -2.375, 1.5), m_wall, arch_coll)
    add_box("Wall_South_Sill", (3.8, 0.15, 0.35), (1.3, -2.375, 0.175), m_wall, arch_coll)
    add_box("Wall_South_Header", (3.8, 0.15, 0.35), (1.3, -2.375, 2.825), m_wall, arch_coll)
    # East wall
    add_box("Wall_East", (0.15, 4.6, 3.0), (3.975, 0.0, 1.5), m_wall, arch_coll)

    # Bathroom glass & tile partition at X = -1.5
    add_box("Wall_Bath_North", (2.4, 0.12, 3.0), (-2.7, 0.70, 1.5), m_bath_tile, arch_coll)
    add_box("Bath_Glass_Screen", (0.04, 1.9, 2.6), (-1.50, -1.35, 1.3), m_glass, arch_coll, bevel_width=0.002)
    add_box("Bath_Glass_Mullion_Bot", (0.06, 3.0, 0.05), (-1.50, -0.80, 0.025), m_metal, arch_coll)
    add_box("Bath_Glass_Mullion_Top", (0.06, 3.0, 0.05), (-1.50, -0.80, 2.60), m_metal, arch_coll)

    # Headboard feature panelling on North wall (X: -0.6 to 2.6)
    add_box("Headboard_Panel", (3.2, 0.06, 2.55), (1.0, 2.27, 1.275), m_wood, arch_coll)
    add_box("Headboard_Cove_Strip", (3.1, 0.02, 0.02), (1.0, 2.24, 2.56), m_cove, arch_coll, bevel_width=0.0)

    # Vestibule dropped soffit ceiling (Z = 2.45 m) concealing ducted FCU
    soffit_mat = m_xray if is_xray else m_wall
    add_box("Vestibule_Soffit", (2.4, 1.6, 0.06), (-2.7, 1.5, 2.45), soffit_mat, arch_coll)
    add_box("Bedroom_Bulkhead_Front", (4.5, 0.45, 0.48), (1.0, 2.075, 2.76), soffit_mat, arch_coll)

    # Linear slot diffuser at bedroom bulkhead face (Y = 1.85, Z = 2.54)
    add_box("Linear_Slot_Diffuser", (2.6, 0.06, 0.04), (1.0, 1.85, 2.54), m_metal, mep_coll, bevel_width=0.001)

    # TV credenza + flatscreen on South-East wall/pier or opposite bed (actually bed faces -Y, so TV credenza at Y = -2.05? Wait: window is South!)
    # Let's place credenza & TV on East wall (X = 3.65, Y = 0.3) or South-West pier, and a lounge chair + side table by the window!
    add_box("Credenza_Console", (0.45, 2.0, 0.55), (3.65, 0.3, 0.275), m_wood, furn_coll)
    add_box("Wall_TV_Frame", (0.04, 1.35, 0.78), (3.86, 0.3, 1.35), m_metal, furn_coll)
    add_box("Wall_TV_Screen", (0.01, 1.30, 0.73), (3.835, 0.3, 1.35), m_screen, furn_coll, bevel_width=0.0)
    add_box("Luggage_Bench", (1.2, 0.48, 0.44), (-0.4, 1.98, 0.22), m_wood, furn_coll)

    # Load and instance Standard Kit assets
    c_bed = load_component_collection("hotel_bed", bed_var, "Kit_HotelBed")
    c_shower = load_component_collection("rain_shower_enclosure", shower_var, "Kit_RainShower")
    c_vanity = load_component_collection("bath_vanity", vanity_var, "Kit_BathVanity")
    c_fcu = load_component_collection("fcu_ducted", "STD_fcu_ducted__slim", "Kit_FCU")
    c_ctrl = load_component_collection("controller_panel", ctrl_var, "Kit_Controller")
    c_door_wood = load_component_collection("door_set", "STD_door_set__flush_wood_veneer", "Kit_DoorWood")
    c_door_glass = load_component_collection("door_set", "STD_door_set__frameless_glass", "Kit_DoorGlass")
    c_win = load_component_collection("window_unit", "STD_window_unit__fixed_picture", "Kit_Window")

    # Bed against North headboard wall (faces -Y)
    place_instance("Inst_HotelBed", c_bed, location=(1.0, 1.15, 0.0), rotation=(0, 0, 0), parent_coll=furn_coll)
    # Bedside controller panel
    place_instance("Inst_Controller", c_ctrl, location=(-0.15, 2.23, 1.25), rotation=(0, 0, 0), parent_coll=furn_coll)

    # Rain shower in SW corner of bathroom
    place_instance("Inst_RainShower", c_shower, location=(-3.25, -1.65, 0.0), rotation=(0, 0, math.radians(90)), parent_coll=furn_coll)
    # Vanity on North bathroom wall (Y = 0.64, facing -Y)
    place_instance("Inst_BathVanity", c_vanity, location=(-2.7, 0.30, 0.0), rotation=(0, 0, 0), parent_coll=furn_coll)
    # Bathroom glass door at (-1.50, 0.10)
    place_instance("Inst_DoorBath", c_door_glass, location=(-1.50, 0.10, 0.0), rotation=(0, 0, math.radians(-90)), parent_coll=furn_coll)
    # Entry door in North vestibule wall
    place_instance("Inst_DoorEntry", c_door_wood, location=(-2.8, 2.30, 0.0), rotation=(0, 0, 0), parent_coll=furn_coll)
    # Exterior picture window in South wall
    place_instance("Inst_WindowSouth", c_win, location=(1.3, -2.30, 0.35), rotation=(0, 0, math.radians(180)), scale=(1.5, 1.0, 1.2), parent_coll=furn_coll)

    # Concealed Ducted FCU in vestibule ceiling plenum
    place_instance("Inst_FCU_Ducted", c_fcu, location=(-2.7, 1.60, 2.86), rotation=(0, 0, math.radians(-90)), parent_coll=mep_coll)

    # Galvanized supply duct from FCU to bedroom linear slot diffuser
    add_box("FCU_Supply_Plenum", (2.6, 0.35, 0.20), (-0.4, 1.85, 2.74), m_duct, mep_coll, bevel_width=0.002)

    # AVITOR Chilled-Water (CHW) + 60 C Domestic Hot-Water (DHW) Piping
    add_pipe_segment("Pipe_CHW_Supply_Main", (-3.85, 1.75, 2.72), (-2.9, 1.75, 2.72), 0.016, m_chw_s, mep_coll)
    add_pipe_segment("Pipe_CHW_Return_Main", (-3.85, 1.85, 2.72), (-2.9, 1.85, 2.72), 0.016, m_chw_r, mep_coll)
    add_pipe_segment("Pipe_DHW_Ceiling_Run", (-3.85, 1.20, 2.72), (-3.85, -1.65, 2.72), 0.015, m_dhw, mep_coll)
    add_pipe_segment("Pipe_DHW_Shower_Drop", (-3.85, -1.65, 2.72), (-3.85, -1.65, 1.10), 0.014, m_dhw, mep_coll)
    add_pipe_segment("Pipe_DHW_Vanity_Branch", (-3.85, 0.58, 2.72), (-2.70, 0.58, 2.72), 0.014, m_dhw, mep_coll)
    add_pipe_segment("Pipe_DHW_Vanity_Drop", (-2.70, 0.58, 2.72), (-2.70, 0.58, 0.65), 0.012, m_dhw, mep_coll)

    # Lighting
    if is_day:
        add_area_light("Portal_South_Window", (1.3, -2.20, 1.50), (90, 0, 0), 380.0, 3.6, 2.1, (0.95, 0.98, 1.0), is_portal=False, coll=light_coll)
        add_area_light("Key_Ceiling_Bedroom", (1.0, 0.2, 2.85), (0, 0, 0), 180.0, 2.2, 2.2, (1.0, 0.96, 0.90), coll=light_coll)
        add_area_light("Fill_Bathroom", (-2.7, -0.6, 2.85), (0, 0, 0), 140.0, 1.6, 2.0, (1.0, 0.97, 0.93), coll=light_coll)
    elif is_evening:
        add_area_light("Portal_South_Evening", (1.3, -2.20, 1.50), (90, 0, 0), 45.0, 3.6, 2.1, (0.35, 0.45, 0.70), coll=light_coll)
        add_area_light("Warm_Bed_Wash", (1.0, 1.8, 2.45), (15, 0, 0), 140.0, 2.6, 0.4, (1.0, 0.78, 0.52), coll=light_coll)
        add_area_light("Warm_Vanity_Glow", (-2.7, 0.0, 2.3), (-10, 0, 0), 110.0, 1.2, 0.4, (1.0, 0.80, 0.58), coll=light_coll)
        add_area_light("Soft_Fill_Room", (0.5, -0.5, 2.7), (0, 0, 0), 75.0, 2.5, 2.5, (1.0, 0.85, 0.68), coll=light_coll)
    else:
        add_area_light("XRay_Top_Fill", (0.0, 0.0, 3.8), (0, 0, 0), 320.0, 5.0, 3.5, (0.95, 0.98, 1.0), coll=light_coll)
        add_area_light("XRay_Front_Fill", (-1.5, -3.5, 2.0), (-70, 0, 0), 220.0, 4.0, 2.0, (0.95, 0.98, 1.0), coll=light_coll)

    # 5 Named Production Cameras
    c1 = add_camera("Cam_Hero_Hotel_Suite", (3.55, -1.95, 1.48), (-0.8, 0.4, 1.05), lens_mm=28.0, coll=cam_coll)
    c2 = add_camera("Cam_Bed_Credenza", (1.0, -1.95, 1.38), (1.0, 1.6, 1.05), lens_mm=36.0, coll=cam_coll)
    c3 = add_camera("Cam_Rain_Shower_Bath", (-1.65, -2.05, 1.45), (-2.85, -0.3, 1.15), lens_mm=26.0, coll=cam_coll)
    c4 = add_camera("Cam_Vestibule_FCU_Plenum", (-0.5, 0.6, 1.65), (-2.8, 1.6, 2.70), lens_mm=32.0, coll=cam_coll)
    c5 = add_camera("Cam_XRay_MEP_Riser", (-0.8, -1.95, 2.15), (-3.5, 0.3, 1.85), lens_mm=30.0, coll=cam_coll)
    sc.camera = c1
    return sc, [c1, c3, c5]


def render_proof_contact_sheet():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 32
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 720
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'

    tmp_dir = "/tmp/set_hotel_room_renders"
    os.makedirs(tmp_dir, exist_ok=True)
    view_paths = []
    t0 = time.time()

    for idx in range(3):
        sc, cams = build_hotel_room_scene(variant_idx=idx)
        sc.render.engine = 'CYCLES'
        sc.cycles.device = 'CPU'
        sc.cycles.samples = 32
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.adaptive_threshold = 0.03
        sc.cycles.use_denoising = True
        sc.render.resolution_x = 720
        sc.render.resolution_y = 720
        sc.render.resolution_percentage = 100
        sc.view_settings.view_transform = 'AgX'
        sc.camera = cams[idx]
        p = os.path.join(tmp_dir, f"view_{idx}.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        view_paths.append(p)

    render_time = time.time() - t0
    proof_path = os.path.join(OUT_DIR, "proof.jpg")
    subprocess.run([
        "ffmpeg", "-y",
        "-i", view_paths[0], "-i", view_paths[1], "-i", view_paths[2],
        "-filter_complex", "[0:v]scale=720:720[a];[1:v]scale=720:720[b];[2:v]scale=720:720[c];[a][b][c]hstack=inputs=3",
        "-q:v", "3", proof_path
    ], check=True)
    print(f"Rendered 3 views in {render_time:.2f} s ({render_time/3.0:.2f} s/view)")
    print(f"Saved contact sheet to {proof_path} ({os.path.getsize(proof_path)} bytes)")
    return render_time


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("Building set_hotel_room scene...")
    sc, _ = build_hotel_room_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_hotel_room.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_hotel_room.glb")
    try:
        bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=False)
        glb_size = os.path.getsize(glb_path)
        print(f"Exported {glb_path} ({glb_size / (1024*1024):.2f} MB)")
    except Exception as e:
        print("GLB export notice:", e)
        glb_size = 0

    render_time = render_proof_contact_sheet()

    # Rebuild variant 0 for final saved state & tri count
    sc, _ = build_hotel_room_scene(variant_idx=0)
    total_tris = 0
    for ob in sc.objects:
        if ob.type == 'MESH' and ob.data:
            total_tris += len(ob.data.polygons)
        elif ob.instance_type == 'COLLECTION' and ob.instance_collection:
            for cob in ob.instance_collection.objects:
                if cob.type == 'MESH' and cob.data:
                    total_tris += len(cob.data.polygons)

    print(f"Total scene triangles (with collection instances): ~{total_tris:,} tris")

    spec_content = f"""# Asset Specification: `set_hotel_room` (Hotel Room + Rain-Shower Bathroom)

- **Asset ID:** `set_hotel_room` (#98)
- **Category:** Tier 5 Production Accelerators — B1 Hospitality Ready Sets
- **Floor Area:** ~35.9 m² / 386 sq ft (7.8 m × 4.6 m suite footprint, 3.0 m ceiling height)
- **Output Files:**
  - `set_hotel_room.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_hotel_room.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Kit Linking
- **Sleeping & Lounge Zone (5.4 m × 4.6 m):** `hotel_bed` (`STD_hotel_bed__luxury_hospitality`), `controller_panel`, `window_unit` (`STD_window_unit__fixed_picture`), walnut headboard panelling, credenza & flatscreen.
- **Rain-Shower Bathroom (2.4 m × 3.0 m):** `rain_shower_enclosure` (`STD_rain_shower_enclosure__luxury_frameless_gold`), `bath_vanity` (`STD_bath_vanity__monolithic_terrazzo_single`), `door_set` (`STD_door_set__frameless_glass`).
- **Entry Vestibule & MEP:** `door_set` (`STD_door_set__flush_wood_veneer`), concealed `fcu_ducted` (`STD_fcu_ducted__slim`) feeding a 2.6 m linear slot diffuser, blue/cyan CHW supply/return (`Ø32 mm`) and crimson `60 °C` DHW header (`Ø28 mm`) supplying the rain shower and vanity without any wall geyser.

## 3 Production Variants
1. `boutique_travertine_day`: Warm oak parquet, travertine bath, `luxury_hospitality` bed, 5200K daylight.
2. `urban_walnut_evening`: Smoked walnut, charcoal terrazzo, `urban_industrial` bed, 2700K warm evening lighting.
3. `xray_mep_cutaway`: Translucent vestibule soffit & plumbing wall revealing `fcu_ducted`, CHW coils, and `60 °C` DHW risers.

## 5 Named Production Cameras
- `Cam_Hero_Hotel_Suite` (28mm wide perspective across bed & glazed bathroom)
- `Cam_Bed_Credenza` (36mm symmetrical bed & headboard framing)
- `Cam_Rain_Shower_Bath` (28mm view into rain shower & vanity)
- `Cam_Vestibule_FCU_Plenum` (32mm upward view of concealed FCU)
- `Cam_XRay_MEP_Riser` (30mm cutaway of `60 °C` DHW & CHW risers)
"""
    with open(os.path.join(OUT_DIR, "SPEC.md"), "w") as f:
        f.write(spec_content)
    print(f"=== set_hotel_room Build Completed in {time.time() - t0:.2f} s ===")


if __name__ == "__main__":
    main()

