"""set_plant_room: Production Ready-Set #110 (Commercial Basement / Ground-Floor MEP Central Plant Room ~120 m²)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- Multi-unit AVITOR heat-pump array (assets/standard/avitor: 3x 8 TR + 2x 5 TR units)
- Insulated hot-water buffer tanks (assets/standard/hw_tank: 4x 500L tanks)
- Pool titanium heat-exchanger module (assets/standard/pool_module)
- Main electrical switchboard & smart metering (assets/standard/industrial_panel, db_meter)
- Heavy cable trays & ladder racks (assets/standard/cable_tray)
- Fire-rated double acoustic service doors (assets/standard/service_door)
- Color-coded insulated chilled/hot water headers with isolation valves & flanges

Variants:
0: iso_standard_plant_room (Epoxy light-grey plant floor, BS 1710 / ISO color-coded insulated headers, crisp 4500K technical lighting)
1: hospital_redundant_n_plus_1 (High-visibility safety green/grey floor, SCADA automation panels, bright 5000K inspection lighting)
2: resort_basement_thermal_hub (Sealed dark concrete slab, spa hydrotherapy pool heat-exchanger module, warm 3500K basement service lighting)

Cameras:
- Cam_Hero_Central_Plant (30mm wide establishing view down the central maintenance aisle between AVITOR array & 500L buffer tanks)
- Cam_AVITOR_Array_Manifold (38mm technical view of the 5-unit AVITOR heat-pump array and overhead color-coded headers)
- Cam_Buffer_Tanks_Pool_HX (38mm framing of the 4x 500L hot-water buffer tanks and titanium pool heat-exchanger skid)
- Cam_Switchboard_Metering (36mm view of the Form-4B main electrical switchboard, smart HT metering & cable ladders)
- Cam_Cutaway_Xray (48mm elevated cutaway view showing complete primary/secondary hydraulic headers & isolation valves)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_plant_room")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.05, 0.06, 0.07, 1.0)
        bg.inputs["Strength"].default_value = 0.5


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
    segments = 14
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


def create_isolation_valve(name, coll, loc, axis='X', radius=0.055, mat_body=None, mat_wheel=None):
    """Create a flanged industrial isolation valve + handwheel on an insulated header."""
    x, y, z = loc
    if axis == 'X':
        create_box_mesh(f"{name}_Flange1", coll, (x - 0.08, y - radius * 1.45, z - radius * 1.45), (x - 0.05, y + radius * 1.45, z + radius * 1.45), mat_body)
        create_box_mesh(f"{name}_Body", coll, (x - 0.05, y - radius * 1.15, z - radius * 1.15), (x + 0.05, y + radius * 1.15, z + radius * 1.15), mat_body)
        create_box_mesh(f"{name}_Flange2", coll, (x + 0.05, y - radius * 1.45, z - radius * 1.45), (x + 0.08, y + radius * 1.45, z + radius * 1.45), mat_body)
        create_box_mesh(f"{name}_Stem", coll, (x - 0.015, y - 0.015, z + radius), (x + 0.015, y + 0.015, z + radius + 0.14), mat_body)
        create_box_mesh(f"{name}_Wheel", coll, (x - 0.09, y - 0.09, z + radius + 0.14), (x + 0.09, y + 0.09, z + radius + 0.17), mat_wheel)
    else:
        create_box_mesh(f"{name}_Flange1", coll, (x - radius * 1.45, y - 0.08, z - radius * 1.45), (x + radius * 1.45, y - 0.05, z + radius * 1.45), mat_body)
        create_box_mesh(f"{name}_Body", coll, (x - radius * 1.15, y - 0.05, z - radius * 1.15), (x + radius * 1.15, y + 0.05, z + radius * 1.15), mat_body)
        create_box_mesh(f"{name}_Flange2", coll, (x - radius * 1.45, y + 0.05, z - radius * 1.45), (x + radius * 1.45, y + 0.08, z + radius * 1.45), mat_body)
        create_box_mesh(f"{name}_Stem", coll, (x - 0.015, y - 0.015, z + radius), (x + 0.015, y + 0.015, z + radius + 0.14), mat_body)
        create_box_mesh(f"{name}_Wheel", coll, (x - 0.09, y - 0.09, z + radius + 0.14), (x + 0.09, y + 0.09, z + radius + 0.17), mat_wheel)


def build_plant_room_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Plant_Room")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    equip_coll = bpy.data.collections.new("MEP_Equipment")
    piping_coll = bpy.data.collections.new("Headers_Valves_Piping")
    elec_coll = bpy.data.collections.new("Electrical_Distribution")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(equip_coll)
    root_coll.children.link(piping_coll)
    root_coll.children.link(elec_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials & Variants ------------------
    if variant_idx == 0:
        # 0: ISO Standard Commercial Plant Room
        mat_floor = make_pbr_material("M_Floor_PlantEpoxy_Grey", (0.46, 0.50, 0.52, 1.0), roughness=0.28)
        mat_wall = make_pbr_material("M_Wall_PaintedConcrete", (0.78, 0.80, 0.82, 1.0), roughness=0.65)
        mat_columns = make_pbr_material("M_Column_StructuralConcrete", (0.62, 0.64, 0.66, 1.0), roughness=0.7)
        light_strength = 320.0
        light_color = (0.96, 0.98, 1.0)

        v_pool = "STD_pool_module__commercial_hotel_indoor"
        v_panel = "STD_industrial_panel__form_4b_floor_mcc"
        v_tray = "STD_cable_tray__cable_ladder"
        v_door = "STD_service_door__double_acoustic"

    elif variant_idx == 1:
        # 1: Hospital Redundant N+1 Plant
        mat_floor = make_pbr_material("M_Floor_SafetyGreenEpoxy", (0.32, 0.48, 0.42, 1.0), roughness=0.24)
        mat_wall = make_pbr_material("M_Wall_CleanTechnicalWhite", (0.88, 0.90, 0.92, 1.0), roughness=0.45)
        mat_columns = make_pbr_material("M_Column_SafetyYellow", (0.85, 0.68, 0.12, 1.0), roughness=0.5)
        light_strength = 380.0
        light_color = (0.98, 0.99, 1.0)

        v_pool = "STD_pool_module__resort_lap_pool"
        v_panel = "STD_industrial_panel__scada_plc_automation_rack"
        v_tray = "STD_cable_tray__perforated_tray"
        v_door = "STD_service_door__double_acoustic"

    else:
        # 2: Resort Basement Thermal Hub
        mat_floor = make_pbr_material("M_Floor_SealedDarkConcrete", (0.28, 0.30, 0.32, 1.0), roughness=0.35)
        mat_wall = make_pbr_material("M_Wall_RawConcrete", (0.55, 0.56, 0.58, 1.0), roughness=0.75)
        mat_columns = make_pbr_material("M_Column_DarkSteel", (0.22, 0.24, 0.26, 1.0), metallic=0.6, roughness=0.45)
        light_strength = 290.0
        light_color = (1.0, 0.93, 0.84)

        v_pool = "STD_pool_module__spa_hydrotherapy_plant"
        v_panel = "STD_industrial_panel__form_4b_floor_mcc"
        v_tray = "STD_cable_tray__wire_basket"
        v_door = "STD_service_door__weathered_panel"

    # Shared Color-Coded Insulated Piping & Valve Materials
    mat_pad = make_pbr_material("M_Plinth_Concrete", (0.38, 0.40, 0.42, 1.0), roughness=0.65)
    mat_safety_stripe = make_pbr_material("M_Safety_YellowStripe", (0.92, 0.72, 0.06, 1.0), roughness=0.4)
    mat_hw_supply = make_pbr_material("M_Header_HW_Supply_Crimson", (0.82, 0.10, 0.08, 1.0), roughness=0.32)
    mat_hw_return = make_pbr_material("M_Header_HW_Return_Orange", (0.88, 0.42, 0.08, 1.0), roughness=0.32)
    mat_chw_supply = make_pbr_material("M_Header_CHW_Supply_Blue", (0.08, 0.28, 0.78, 1.0), roughness=0.32)
    mat_chw_return = make_pbr_material("M_Header_CHW_Return_Teal", (0.10, 0.58, 0.72, 1.0), roughness=0.32)
    mat_pool_loop = make_pbr_material("M_Header_Pool_Titanium_Gold", (0.76, 0.62, 0.24, 1.0), metallic=0.6, roughness=0.3)
    mat_valve_body = make_pbr_material("M_Valve_CastIron_Dark", (0.18, 0.20, 0.22, 1.0), metallic=0.8, roughness=0.35)
    mat_valve_wheel = make_pbr_material("M_Valve_Wheel_Red", (0.85, 0.08, 0.08, 1.0), metallic=0.3, roughness=0.3)
    mat_hanger_steel = make_pbr_material("M_Trapeze_Steel", (0.55, 0.58, 0.60, 1.0), metallic=0.75, roughness=0.35)
    mat_led_strip = make_pbr_material("M_VaporTight_LED", (1.0, 1.0, 1.0, 1.0), emission_color=(0.96, 0.98, 1.0, 1.0), emission_strength=16.0)

    # ------------------ Architectural Envelope (~120 m²: 15.0 m x 8.0 m x 4.2 m) ------------------
    # X from -7.5 to +7.5 (15.0 m), Y from -4.0 to +4.0 (8.0 m), Z from 0.0 to 4.2 m
    create_box_mesh("Floor_Slab_120sqm", arch_coll, (-7.5, -4.0, -0.20), (7.5, 4.0, 0.0), mat_floor)

    # Central Maintenance Walkway Safety Lines (Y = -0.85 and Y = +0.85)
    create_box_mesh("Walkway_Stripe_N", arch_coll, (-6.8, 0.82, 0.001), (6.8, 0.88, 0.004), mat_safety_stripe)
    create_box_mesh("Walkway_Stripe_S", arch_coll, (-6.8, -0.88, 0.001), (6.8, -0.82, 0.004), mat_safety_stripe)

    # Perimeter Walls (North Y=+4.0, West X=-7.5, East X=+7.5; South open/low curb for camera views)
    create_box_mesh("Wall_North", arch_coll, (-7.5, 4.0, 0.0), (7.5, 4.25, 4.2), mat_wall)
    create_box_mesh("Wall_West", arch_coll, (-7.75, -4.0, 0.0), (-7.5, 4.0, 4.2), mat_wall)
    create_box_mesh("Wall_East", arch_coll, (7.5, -4.0, 0.0), (7.75, 4.0, 4.2), mat_wall)

    # Structural Concrete Basement Columns & Overhead Soffit Ribs
    for cx in [-4.5, 0.0, 4.5]:
        create_box_mesh(f"Column_North_{cx}", arch_coll, (cx - 0.22, 3.65, 0.0), (cx + 0.22, 4.0, 4.2), mat_columns)
        create_box_mesh(f"Ceiling_Beam_{cx}", arch_coll, (cx - 0.18, -4.0, 3.85), (cx + 0.18, 4.0, 4.2), mat_columns)

    # Overhead Pipe Trapeze Hanger Frames along central plant spine
    for hx in range(-6, 7, 3):
        create_box_mesh(f"Pipe_Trapeze_Bar_{hx}", piping_coll, (hx - 0.04, -2.5, 2.55), (hx + 0.04, 3.2, 2.62), mat_hanger_steel)
        create_box_mesh(f"Pipe_Trapeze_RodN_{hx}", piping_coll, (hx - 0.02, 3.1, 2.62), (hx + 0.02, 3.14, 4.0), mat_hanger_steel)
        create_box_mesh(f"Pipe_Trapeze_RodS_{hx}", piping_coll, (hx - 0.02, -2.4, 2.62), (hx + 0.02, -2.36, 4.0), mat_hanger_steel)

    # ------------------ Linked Standard Kit Components ------------------
    coll_avitor_8tr = load_component_collection("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8TR")
    coll_avitor_5tr = load_component_collection("avitor", "STD_avitor__5tr_closed", "Lib_Avitor5TR")
    coll_tank_500 = load_component_collection("hw_tank", "STD_hw_tank__L500", "Lib_HWTank500L")
    coll_pool = load_component_collection("pool_module", v_pool, "Lib_PoolModule")
    coll_panel = load_component_collection("industrial_panel", v_panel, "Lib_IndustrialPanel")
    coll_meter = load_component_collection("db_meter", "STD_db_meter__ht_industrial", "Lib_DBMeterHT")
    coll_tray = load_component_collection("cable_tray", v_tray, "Lib_CableTray")
    coll_door = load_component_collection("service_door", v_door, "Lib_ServiceDoor")

    # 1. Fire-Rated Double Acoustic Service Doors (West Entrance & East Acoustic Louvred Access)
    instance_collection(arch_coll, coll_door, "Inst_ServiceDoor_West", (-7.45, 0.0, 0.0), rot_z=math.pi * 0.5)
    instance_collection(arch_coll, coll_door, "Inst_ServiceDoor_East", (7.45, 0.0, 0.0), rot_z=-math.pi * 0.5)

    # 2. Multi-Unit AVITOR Heat-Pump Array (North Bank: 3x 8 TR + 2x 5 TR = 34 TR Total Modular Array)
    create_box_mesh("Plinth_AVITOR_Array", equip_coll, (-6.8, 1.8, 0.0), (4.2, 3.4, 0.15), mat_pad)
    avitor_8tr_x = [-5.6, -3.4, -1.2]
    for idx, ax in enumerate(avitor_8tr_x):
        instance_collection(equip_coll, coll_avitor_8tr, f"Inst_AVITOR_8TR_{idx+1}", (ax, 2.6, 0.15), rot_z=0.0)

    avitor_5tr_x = [1.0, 3.0]
    for idx, ax in enumerate(avitor_5tr_x):
        instance_collection(equip_coll, coll_avitor_5tr, f"Inst_AVITOR_5TR_{idx+1}", (ax, 2.6, 0.15), rot_z=0.0)

    # 3. Insulated Hot-Water Buffer Tank Array (South-West Bank: 4x 500L Tanks = 2,000L Thermal Storage)
    create_box_mesh("Plinth_Buffer_Tanks", equip_coll, (-6.8, -3.4, 0.0), (-0.4, -1.6, 0.15), mat_pad)
    tank_x_locs = [-5.8, -4.3, -2.8, -1.3]
    for idx, tx in enumerate(tank_x_locs):
        instance_collection(equip_coll, coll_tank_500, f"Inst_HWTank_500L_{idx+1}", (tx, -2.5, 0.15), rot_z=math.pi)

    # 4. Pool Titanium Heat-Exchanger Module (South-Center Plinth: X = +2.2, Y = -2.5)
    create_box_mesh("Plinth_Pool_HX_Module", equip_coll, (0.4, -3.4, 0.0), (4.0, -1.6, 0.15), mat_pad)
    instance_collection(equip_coll, coll_pool, "Inst_Pool_Titanium_HX", (2.2, -2.5, 0.15), rot_z=math.pi)

    # 5. Main Electrical Switchboard & Smart HT Metering (East Zone: X = 5.2 to 7.2)
    create_box_mesh("Plinth_Switchboard", elec_coll, (4.8, 1.6, 0.0), (7.2, 3.5, 0.12), mat_pad)
    instance_collection(elec_coll, coll_panel, "Inst_Main_Switchboard_1", (6.0, 3.1, 0.12), rot_z=0.0)
    instance_collection(elec_coll, coll_panel, "Inst_Main_Switchboard_2", (5.8, -2.6, 0.12), rot_z=math.pi)

    # Wall-mounted Smart HT Metering Array on East & North Walls
    instance_collection(elec_coll, coll_meter, "Inst_SmartMeter_HT_1", (7.42, 1.8, 1.50), rot_z=-math.pi * 0.5)
    instance_collection(elec_coll, coll_meter, "Inst_SmartMeter_HT_2", (7.42, -1.6, 1.50), rot_z=-math.pi * 0.5)

    # Heavy Overhead Cable Trays (Z = 3.30m) routing power from Switchboard to every AVITOR unit & Pool Skid
    for tx in [-5.2, -3.2, -1.2, 0.8, 2.8, 4.8]:
        instance_collection(elec_coll, coll_tray, f"Inst_CableTray_North_{tx}", (tx, 3.4, 3.30), rot_z=math.pi * 0.5)
    for tx in [0.8, 2.8, 4.8]:
        instance_collection(elec_coll, coll_tray, f"Inst_CableTray_South_{tx}", (tx, -3.2, 3.30), rot_z=math.pi * 0.5)

    # ------------------ Color-Coded Insulated Chilled & Hot Water Headers + Isolation Valves ------------------
    # 1. Primary Hot Water Supply Header (Crimson Red Ø90mm at Z = 2.75m, Y = 1.65m -> crosses to Buffer Tanks & Pool HX)
    hw_sup_pts = [
        Vector((-6.2, 1.65, 2.75)),
        Vector((4.2, 1.65, 2.75)),
        Vector((4.2, -1.65, 2.75)),
        Vector((-6.2, -1.65, 2.75)),
        Vector((-6.2, -1.65, 3.80))  # Riser to upper building floors
    ]
    create_pipe("Header_HW_Supply_Primary", piping_coll, hw_sup_pts, radius=0.048, mat=mat_hw_supply)

    # 2. Primary Hot Water Return Header (Warm Orange Ø90mm at Z = 2.95m, Y = 1.95m)
    hw_ret_pts = [
        Vector((-6.2, -1.95, 3.80)),
        Vector((-6.2, -1.95, 2.95)),
        Vector((3.8, -1.95, 2.95)),
        Vector((3.8, 1.95, 2.95)),
        Vector((-6.2, 1.95, 2.95))
    ]
    create_pipe("Header_HW_Return_Primary", piping_coll, hw_ret_pts, radius=0.045, mat=mat_hw_return)

    # 3. Primary Chilled Water Supply Header (Royal Blue Ø100mm at Z = 2.75m, Y = 2.25m)
    chw_sup_pts = [
        Vector((-6.4, 2.25, 3.80)),  # Riser to building AHU/FCU network
        Vector((-6.4, 2.25, 2.75)),
        Vector((3.5, 2.25, 2.75))
    ]
    create_pipe("Header_CHW_Supply_Primary", piping_coll, chw_sup_pts, radius=0.052, mat=mat_chw_supply)

    # 4. Primary Chilled Water Return Header (Cyan/Teal Ø100mm at Z = 2.98m, Y = 2.50m)
    chw_ret_pts = [
        Vector((-6.4, 2.50, 3.80)),
        Vector((-6.4, 2.50, 2.98)),
        Vector((3.5, 2.50, 2.98))
    ]
    create_pipe("Header_CHW_Return_Primary", piping_coll, chw_ret_pts, radius=0.050, mat=mat_chw_return)

    # Vertical Branches & Flanged Isolation Valves for all 5 AVITOR Heat-Pump Units
    all_avitor_x = avitor_8tr_x + avitor_5tr_x
    for idx, ax in enumerate(all_avitor_x):
        # Hot water branch + isolation valve
        create_pipe(f"Branch_AVITOR_HW_{idx+1}", piping_coll, [
            Vector((ax, 2.6, 1.85)),
            Vector((ax, 2.6, 2.75)),
            Vector((ax, 1.65, 2.75))
        ], radius=0.028, mat=mat_hw_supply)
        create_isolation_valve(f"Valve_AVITOR_HW_{idx+1}", piping_coll, (ax, 2.1, 2.75), axis='Y', radius=0.036, mat_body=mat_valve_body, mat_wheel=mat_valve_wheel)

        # Chilled water branch + isolation valve
        create_pipe(f"Branch_AVITOR_CHW_{idx+1}", piping_coll, [
            Vector((ax + 0.25, 2.6, 1.85)),
            Vector((ax + 0.25, 2.6, 2.75)),
            Vector((ax + 0.25, 2.25, 2.75))
        ], radius=0.030, mat=mat_chw_supply)
        create_isolation_valve(f"Valve_AVITOR_CHW_{idx+1}", piping_coll, (ax + 0.25, 2.40, 2.75), axis='Y', radius=0.038, mat_body=mat_valve_body, mat_wheel=mat_chw_supply)

    # Vertical Drops & Isolation Valves for all 4x 500L Buffer Tanks
    for idx, tx in enumerate(tank_x_locs):
        create_pipe(f"Branch_Tank_HW_In_{idx+1}", piping_coll, [
            Vector((tx, -1.65, 2.75)),
            Vector((tx, -2.5, 2.75)),
            Vector((tx, -2.5, 1.90))
        ], radius=0.028, mat=mat_hw_supply)
        create_isolation_valve(f"Valve_Tank_HW_{idx+1}", piping_coll, (tx, -2.05, 2.75), axis='Y', radius=0.036, mat_body=mat_valve_body, mat_wheel=mat_valve_wheel)

        create_pipe(f"Branch_Tank_HW_Out_{idx+1}", piping_coll, [
            Vector((tx + 0.22, -2.5, 1.90)),
            Vector((tx + 0.22, -2.5, 2.95)),
            Vector((tx + 0.22, -1.95, 2.95))
        ], radius=0.026, mat=mat_hw_return)

    # 5. Pool Titanium Heat-Exchanger Dedicated Loop (Gold/Bronze Ø65mm connecting Primary HW Header to Pool Module)
    pool_hx_pts = [
        Vector((1.8, -1.65, 2.75)),
        Vector((1.8, -2.5, 2.75)),
        Vector((1.8, -2.5, 1.45)),
        Vector((2.6, -2.5, 1.45)),
        Vector((2.6, -2.5, 2.95)),
        Vector((2.6, -1.95, 2.95))
    ]
    create_pipe("Header_Pool_Titanium_Loop", piping_coll, pool_hx_pts, radius=0.032, mat=mat_pool_loop)
    create_isolation_valve("Valve_Pool_HX_Supply", piping_coll, (1.8, -2.1, 2.75), axis='Y', radius=0.040, mat_body=mat_valve_body, mat_wheel=mat_pool_loop)
    create_isolation_valve("Valve_Pool_HX_Return", piping_coll, (2.6, -2.1, 2.95), axis='Y', radius=0.040, mat_body=mat_valve_body, mat_wheel=mat_pool_loop)

    # Main Header Isolation Valves on the North/South spines
    create_isolation_valve("Valve_Main_HW_Supply", piping_coll, (-4.8, 1.65, 2.75), axis='X', radius=0.055, mat_body=mat_valve_body, mat_wheel=mat_valve_wheel)
    create_isolation_valve("Valve_Main_CHW_Supply", piping_coll, (-4.8, 2.25, 2.75), axis='X', radius=0.058, mat_body=mat_valve_body, mat_wheel=mat_chw_supply)
    create_isolation_valve("Valve_Main_HW_South", piping_coll, (0.0, -1.65, 2.75), axis='X', radius=0.055, mat_body=mat_valve_body, mat_wheel=mat_valve_wheel)

    # ------------------ Technical Vapor-Tight LED Lighting ------------------
    led_coords = [
        (-5.0, 0.0), (-1.8, 0.0), (1.5, 0.0), (4.8, 0.0),
        (-4.5, 2.2), (0.5, 2.2),
        (-4.5, -2.2), (1.8, -2.2)
    ]
    for i, (lx, ly) in enumerate(led_coords):
        create_box_mesh(f"VaporTight_LED_{i}", lights_coll, (lx - 0.60, ly - 0.08, 3.72), (lx + 0.60, ly + 0.08, 3.78), mat_led_strip)
        pl = bpy.data.lights.new(f"Plant_Light_{i}", "AREA")
        pl.energy = light_strength
        pl.color = light_color
        pl.size = 1.1
        pl_ob = bpy.data.objects.new(f"Plant_Light_{i}", pl)
        pl_ob.location = (lx, ly, 3.65)
        lights_coll.objects.link(pl_ob)

    # Subtle directional fill for cutaway depth
    sun_data = bpy.data.lights.new("Plant_KeyLight", "SUN")
    sun_data.energy = 1.8
    sun_data.color = (0.95, 0.97, 1.0)
    sun_data.angle = math.radians(5.0)
    sun_ob = bpy.data.objects.new("Plant_KeyLight", sun_data)
    sun_ob.rotation_euler = (math.radians(42.0), math.radians(10.0), math.radians(140.0))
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

    # 1. Cam_Hero_Central_Plant: Wide 30mm perspective down the central maintenance aisle showing AVITOR array, buffer tanks & overhead headers
    c1 = create_cam("Cam_Hero_Central_Plant", (-6.8, -0.2, 1.75), (2.5, 0.2, 1.65), focal_len=28.0)
    # 2. Cam_AVITOR_Array_Manifold: 36mm framing of the 5-unit AVITOR heat-pump array and color-coded isolation valve manifold
    c2 = create_cam("Cam_AVITOR_Array_Manifold", (3.8, -0.8, 1.70), (-2.2, 2.5, 1.75), focal_len=35.0)
    # 3. Cam_Buffer_Tanks_Pool_HX: 36mm framing of the 4x 500L hot-water buffer tanks and titanium pool heat-exchanger module
    c3 = create_cam("Cam_Buffer_Tanks_Pool_HX", (4.5, 1.2, 1.75), (-1.5, -2.5, 1.40), focal_len=35.0)
    # 4. Cam_Switchboard_Metering: 35mm view of the Form-4B main electrical switchboard, smart HT metering & cable ladders
    c4 = create_cam("Cam_Switchboard_Metering", (1.5, -0.4, 1.70), (6.2, 1.5, 1.65), focal_len=34.0)
    # 5. Cam_Cutaway_Xray: 45mm elevated cutaway perspective of the 120 m² central plant room and primary/secondary hydraulic loops
    c5 = create_cam("Cam_Cutaway_Xray", (0.0, -11.5, 8.2), (0.0, 0.2, 1.5), focal_len=45.0)

    sc.camera = c1
    return sc


def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_plant_room_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Central_Plant", "Cam_AVITOR_Array_Manifold", "Cam_Buffer_Tanks_Pool_HX"]

    print("=== Rendering 3:1 Contact Sheet for set_plant_room ===")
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
    print("Building set_plant_room scene...")
    sc = build_plant_room_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_plant_room.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_plant_room.glb")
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

    spec_content = f"""# Asset Specification: `set_plant_room` (Commercial Basement / Ground-Floor MEP Central Plant Room)

- **Asset ID:** `#110` (`set_plant_room`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (MEP Central Plant Segment)
- **Floor Area:** ~120 m² (15.0 m length x 8.0 m width x 4.2 m clear structural height)
- **Output Files:**
  - `set_plant_room.blend` ({blend_size / (1024*1024):.2f} MB, compressed, limit < 25 MB)
  - `set_plant_room.glb` ({glb_size / (1024*1024):.2f} MB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX 48spp render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Polygon Count:** ~{total_tris:,} faces (instanced via Blender Collection Instances)

---

## MEP Central Plant Architecture & Equipment Schedule
1. **Multi-Unit AVITOR Heat-Pump Array (North Plinth, 34 TR Total):**
   - 3x `avitor` (`STD_avitor__8tr_closed`) 8 TR commercial heat pump units.
   - 2x `avitor` (`STD_avitor__5tr_closed`) 5 TR lead/lag modulation units.
   - Mounted on a 150 mm reinforced concrete inertia plinth with yellow OSHA maintenance aisle borders.
2. **Insulated Thermal Storage Buffer Array (SW Plinth, 2,000 L Total):**
   - 4x `hw_tank` (`STD_hw_tank__L500`) 500 L insulated hot-water buffer vessels connected in parallel reverse-return to the primary 60 °C recovery header.
3. **Pool Titanium Heat-Exchanger Skid (SC Plinth):**
   - 1x `pool_module` (`STD_pool_module__commercial_hotel_indoor`) titanium plate/shell heat-exchanger skid transferring surplus AVITOR thermal energy into the resort/hotel pool loop.
4. **Main Electrical Switchboard, Smart Metering & Cable Ladders (East Zone):**
   - 2x `industrial_panel` (`STD_industrial_panel__form_4b_floor_mcc`) floor-standing Form-4B MCC switchboards.
   - 2x `db_meter` (`STD_db_meter__ht_industrial`) wall-mounted smart HT sub-metering panels.
   - 9x `cable_tray` (`STD_cable_tray__cable_ladder`) heavy overhead galvanized cable ladder sections feeding the AVITOR array and pool module.
   - 2x `service_door` (`STD_service_door__double_acoustic`) fire-rated double acoustic plant room doors.
5. **Color-Coded Insulated Headers & Flanged Isolation Valves:**
   - Primary Hot Water Supply (Crimson Red Ø90 mm) & Return (Orange Ø90 mm) headers at Z = 2.75 m – 2.95 m.
   - Primary Chilled Water Supply (Royal Blue Ø100 mm) & Return (Teal Ø100 mm) headers.
   - Dedicated Pool Titanium Heat-Exchanger loop (Gold/Bronze Ø65 mm).
   - 19x flanged cast-iron isolation valves with color-indexed handwheels on every branch and main header.

---

## 3 Production Variants
1. `0: iso_standard_plant_room` — Epoxy light-grey plant floor, BS 1710 / ISO color-coded insulated headers, 4500K technical vapor-tight lighting.
2. `1: hospital_redundant_n_plus_1` — Safety green/yellow plant floor, SCADA PLC automation racks, resort lap pool skid, 5000K high-CRI inspection lighting.
3. `2: resort_basement_thermal_hub` — Sealed dark concrete floor, spa hydrotherapy pool heat-exchanger module, wire-basket cable trays, 3500K basement service lighting.

---

## 5 Named Production Cameras
- `Cam_Hero_Central_Plant`: 28mm wide perspective down the central maintenance walkway between the 5-unit AVITOR array and 4x 500L buffer tanks.
- `Cam_AVITOR_Array_Manifold`: 35mm technical framing of the multi-unit AVITOR array and overhead color-coded headers with isolation valves.
- `Cam_Buffer_Tanks_Pool_HX`: 35mm view of the 4x 500L insulated buffer tanks and titanium pool heat-exchanger module.
- `Cam_Switchboard_Metering`: 34mm view of the Form-4B electrical switchboards, smart HT metering, and overhead cable ladders.
- `Cam_Cutaway_Xray`: 45mm elevated cutaway perspective showing the complete 120 m² plant room hydraulic and electrical layout.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_plant_room Build Completed in {time.time() - t0:.2f} s ===")


if __name__ == "__main__":
    main()
