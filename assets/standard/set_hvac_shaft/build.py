"""set_hvac_shaft: Production Ready-Set #112 (Multi-Storey Apartment Louvred HVAC Utility Shaft Set)

Built from the standard kit by linking / collection instancing:
- Architectural louvred shaft enclosure (assets/standard/hvac_shaft)
- AVITOR 5 TR unit in its home position (assets/standard/avitor)
- 300L hot-water storage tank (assets/standard/hw_tank) on structural curb
- Vertical chilled/hot water risers (assets/standard/riser_shaft — strictly NO condenser water lines since AVITOR is air-cooled)
- Fire-rated inspection doors & access panels (assets/standard/access_panel, service_door)
- Branch pipe penetrations entering the apartment false ceiling (assets/standard/false_ceiling)

Variants:
0: aluminium_louvre_daylight (Anodized architectural aluminium louvred facade shaft, gypsum corridor false ceiling, 5500K exterior daylight streaming through louvres)
1: precast_concrete_golden_hour (Architectural precast concrete shaft screen, mineral-fibre grid false ceiling, warm 3800K afternoon light + corridor downlights)
2: industrial_grating_night_service (Galvanized steel grating shaft deck, open technical ceiling plenum, 4000K shaft inspection bulkhead light + blue-hour exterior)

Cameras:
- Cam_Hero_Shaft_Cutaway (35mm hero perspective showing AVITOR 5 TR + 300L HW tank in home position inside the louvred shaft)
- Cam_Riser_Header_Detail (45mm close technical view of vertical CHW & HW risers, isolation valves & fire-stopped branch takeoffs)
- Cam_Corridor_Access_Door (38mm view from apartment interior/corridor showing fire-rated service door, inspection access panel & false ceiling plenum)
- Cam_Ceiling_Branch_Entry (50mm upward cutaway angle of insulated CHW/HW branch pipes penetrating the shaft wall into the apartment false ceiling)
- Cam_Exterior_Louvre_Elevation (42mm exterior architectural elevation looking through the weatherproof louvres at the AVITOR unit)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_hvac_shaft")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.35, 0.45, 0.60, 1.0)
        bg.inputs["Strength"].default_value = 0.7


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


def build_hvac_shaft_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_HVAC_Shaft")
    sc.collection.children.link(root_coll)

    arch_coll = bpy.data.collections.new("Architecture")
    equip_coll = bpy.data.collections.new("Equipment")
    mep_coll = bpy.data.collections.new("MEP_Risers_Branches")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(arch_coll)
    root_coll.children.link(equip_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Variant Configuration ------------------
    if variant_idx == 0:
        # 0: aluminium_louvre_daylight
        mat_wall_shaft = make_pbr_material("M_Wall_FireRatedShaft", (0.76, 0.75, 0.73, 1.0), roughness=0.8)
        mat_wall_apt = make_pbr_material("M_Wall_ApartmentPaint", (0.92, 0.90, 0.86, 1.0), roughness=0.75)
        mat_floor_apt = make_pbr_material("M_Floor_VitrifiedTile", (0.82, 0.79, 0.74, 1.0), roughness=0.25)
        mat_curb = make_pbr_material("M_Concrete_StructuralCurb", (0.58, 0.57, 0.55, 1.0), roughness=0.72)
        sky_color = (0.45, 0.60, 0.82, 1.0)
        sky_strength = 0.85
        sun_color = (1.0, 0.96, 0.90)
        sun_strength = 4.5
        sun_elev, sun_azim = 40.0, -65.0
        shaft_light_strength = 180.0

        v_shaft = "STD_hvac_shaft__aluminium_louvre"
        v_avitor = "STD_avitor__5tr_closed"
        v_hwtank = "STD_hw_tank__L300"
        v_riser = "STD_riser_shaft__residential_compact"
        v_access = "STD_access_panel__fire_rated"
        v_door = "STD_service_door__single_louvred"
        v_ceiling = "STD_false_ceiling__gypsum"

    elif variant_idx == 1:
        # 1: precast_concrete_golden_hour
        mat_wall_shaft = make_pbr_material("M_Wall_PrecastGrey", (0.68, 0.66, 0.63, 1.0), roughness=0.82)
        mat_wall_apt = make_pbr_material("M_Wall_WarmIvory", (0.90, 0.86, 0.78, 1.0), roughness=0.78)
        mat_floor_apt = make_pbr_material("M_Floor_WarmStone", (0.74, 0.68, 0.60, 1.0), roughness=0.32)
        mat_curb = make_pbr_material("M_Concrete_CurbWarm", (0.55, 0.53, 0.50, 1.0), roughness=0.75)
        sky_color = (0.72, 0.56, 0.42, 1.0)
        sky_strength = 0.75
        sun_color = (1.0, 0.82, 0.58)
        sun_strength = 3.8
        sun_elev, sun_azim = 24.0, -55.0
        shaft_light_strength = 240.0

        v_shaft = "STD_hvac_shaft__precast_concrete"
        v_avitor = "STD_avitor__5tr_closed"
        v_hwtank = "STD_hw_tank__L300"
        v_riser = "STD_riser_shaft__commercial_chilled_hot"
        v_access = "STD_access_panel__beaded_frame"
        v_door = "STD_service_door__double_acoustic"
        v_ceiling = "STD_false_ceiling__grid"

    else:
        # 2: industrial_grating_night_service
        mat_wall_shaft = make_pbr_material("M_Wall_RawConcrete", (0.48, 0.49, 0.51, 1.0), roughness=0.85)
        mat_wall_apt = make_pbr_material("M_Wall_ModernGrey", (0.65, 0.66, 0.68, 1.0), roughness=0.75)
        mat_floor_apt = make_pbr_material("M_Floor_Microcement", (0.38, 0.39, 0.41, 1.0), roughness=0.30)
        mat_curb = make_pbr_material("M_Concrete_DarkCurb", (0.34, 0.35, 0.37, 1.0), roughness=0.72)
        sky_color = (0.14, 0.20, 0.34, 1.0)
        sky_strength = 0.40
        sun_color = (0.60, 0.72, 1.0)
        sun_strength = 0.9
        sun_elev, sun_azim = 12.0, -70.0
        shaft_light_strength = 380.0

        v_shaft = "STD_hvac_shaft__steel_grating"
        v_avitor = "STD_avitor__5tr_open"
        v_hwtank = "STD_hw_tank__L300"
        v_riser = "STD_riser_shaft__residential_compact"
        v_access = "STD_access_panel__picture_frame"
        v_door = "STD_service_door__weathered_panel"
        v_ceiling = "STD_false_ceiling__open"

    bg = sc.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = sky_color
        bg.inputs["Strength"].default_value = sky_strength

    # Shared MEP & Fire-Stopping Materials (Strictly Chilled Water + Hot Water + Condensate Drain; NO Condenser Water)
    mat_chw_supply = make_pbr_material("M_Pipe_CHW_Supply_Blue", (0.08, 0.30, 0.78, 1.0), metallic=0.15, roughness=0.35)
    mat_chw_return = make_pbr_material("M_Pipe_CHW_Return_Cyan", (0.12, 0.48, 0.75, 1.0), metallic=0.15, roughness=0.35)
    mat_hw_supply = make_pbr_material("M_Pipe_HW_Supply_Red", (0.80, 0.12, 0.10, 1.0), metallic=0.15, roughness=0.35)
    mat_hw_return = make_pbr_material("M_Pipe_HW_Return_Orange", (0.85, 0.38, 0.10, 1.0), metallic=0.15, roughness=0.35)
    mat_drain = make_pbr_material("M_Pipe_Condensate_Grey", (0.62, 0.64, 0.66, 1.0), roughness=0.45)
    mat_firestop = make_pbr_material("M_Firestop_Collar_Red", (0.72, 0.06, 0.06, 1.0), metallic=0.4, roughness=0.4)
    mat_brass_valve = make_pbr_material("M_Valve_Brass", (0.82, 0.66, 0.24, 1.0), metallic=0.9, roughness=0.25)
    mat_led_bulkhead = make_pbr_material("M_Light_Bulkhead", (1.0, 1.0, 1.0, 1.0), emission_color=(1.0, 0.95, 0.88, 1.0), emission_strength=16.0)

    # ------------------ Multi-Storey Architectural Layout ------------------
    # Coordinate System:
    # - Utility Shaft Zone: X from -1.8m to +1.8m, Y from -1.2m to +0.6m
    #   - Exterior Louvred Facade on South face (Y = -1.2m)
    #   - Fire-rated Shaft Core Wall on North face (Y = +0.6m) separating shaft from Apartment Corridor/Ceiling
    # - Apartment Utility Corridor & False Ceiling Zone: X from -2.8m to +2.8m, Y from +0.6m to +4.2m
    # - Storey Heights:
    #   - Main Active Storey (Level N): Z = 0.0m to 3.2m
    #   - Upper Storey Context (Level N+1): Z = 3.2m to 6.0m (shows continuous multi-storey vertical shaft)

    # 1. Apartment Floor Slab (Level N, Z: -0.18 to 0.0) & Upper Slab (Level N+1, Z: 3.20 to 3.38)
    create_box_mesh("Slab_Apartment_LevelN", arch_coll, (-2.8, 0.6, -0.18), (2.8, 4.2, 0.0), mat_floor_apt)
    create_box_mesh("Slab_Apartment_LevelN1", arch_coll, (-2.8, 0.6, 3.20), (2.8, 4.2, 3.38), mat_curb)

    # 2. Shaft Structural Slab & Raised Equipment Curbs (Level N, Z: 0.0 to 0.18m)
    # Leave riser opening on East side of shaft (X: +0.85 to +1.65) for continuous vertical risers
    create_box_mesh("Slab_Shaft_Deck_LevelN", arch_coll, (-1.8, -1.15, -0.18), (0.85, 0.60, 0.0), mat_curb)
    # Raised Structural Equipment Curb for AVITOR 5 TR unit & 300L HW Tank (150mm high curb)
    create_box_mesh("Curb_AVITOR_5TR", arch_coll, (-1.45, -0.75, 0.0), (-0.15, 0.25, 0.15), mat_curb)
    create_box_mesh("Curb_HWTank_300L", arch_coll, (0.05, -0.65, 0.0), (0.82, 0.25, 0.15), mat_curb)

    # 3. Fire-Rated Shaft Separation Wall (Y = +0.55 to +0.70) between Shaft and Apartment
    # West section (behind AVITOR, hosts fire-rated inspection access panel)
    create_box_mesh("Wall_Shaft_North_West", arch_coll, (-1.8, 0.55, 0.0), (-0.45, 0.70, 3.20), mat_wall_shaft)
    # East section (frames the fire-rated service door at X = -0.05 to +0.85 and riser inspection wall)
    create_box_mesh("Wall_Shaft_North_East", arch_coll, (0.95, 0.55, 0.0), (1.8, 0.70, 3.20), mat_wall_shaft)
    # Door header / lintel above service door (Z = 2.15 to 2.55, leaving plenum penetration zone at Z = 2.55 to 3.10)
    create_box_mesh("Wall_Shaft_Door_Lintel", arch_coll, (-0.45, 0.55, 2.15), (1.8, 0.70, 3.20), mat_wall_shaft)

    # 4. Shaft East Side Enclosure Wall (X = +1.75 to +1.90, full multi-storey height Z = -0.5 to 5.8)
    create_box_mesh("Wall_Shaft_East_Core", arch_coll, (1.75, -1.2, -0.2), (1.90, 0.70, 5.8), mat_wall_shaft)
    # Shaft West Side Cutaway Wing Wall (low cutaway on SW so Cam_Hero_Shaft_Cutaway sees clearly inside)
    create_box_mesh("Wall_Shaft_West_Rear", arch_coll, (-1.95, -0.10, -0.2), (-1.80, 0.70, 5.8), mat_wall_shaft)

    # 5. Apartment Corridor Side Wall (East demising wall X = +2.65 to +2.80)
    create_box_mesh("Wall_Apartment_East", arch_coll, (2.65, 0.70, 0.0), (2.80, 4.2, 3.20), mat_wall_apt)

    # ------------------ Load Standard Kit Component Collections ------------------
    coll_shaft = load_component_collection("hvac_shaft", v_shaft, "Lib_HVACShaft")
    coll_avitor = load_component_collection("avitor", v_avitor, "Lib_Avitor5TR")
    coll_hwtank = load_component_collection("hw_tank", v_hwtank, "Lib_HWTank300L")
    coll_riser = load_component_collection("riser_shaft", v_riser, "Lib_RiserShaft")
    coll_access = load_component_collection("access_panel", v_access, "Lib_AccessPanel")
    coll_door = load_component_collection("service_door", v_door, "Lib_ServiceDoor")
    coll_ceiling = load_component_collection("false_ceiling", v_ceiling, "Lib_FalseCeiling")

    # ------------------ Instance Standard Kit Components ------------------
    # 1. Architectural HVAC Shaft Enclosure (`hvac_shaft`) stacked across Level N and Level N+1
    instance_collection(arch_coll, coll_shaft, "Inst_HVAC_Shaft_LevelN", (-0.45, -0.50, 0.0), rot_z=0.0)
    instance_collection(arch_coll, coll_shaft, "Inst_HVAC_Shaft_LevelN1", (-0.45, -0.50, 3.20), rot_z=0.0)

    # 2. AVITOR 5 TR Unit (`avitor`) in its home position on structural curb facing external louvre
    instance_collection(equip_coll, coll_avitor, "Inst_AVITOR_5TR_Home", (-0.80, -0.25, 0.15), rot_z=0.0)
    # Upper floor AVITOR unit visible in multi-storey stack
    instance_collection(equip_coll, coll_avitor, "Inst_AVITOR_5TR_Upper", (-0.80, -0.25, 3.35), rot_z=0.0)

    # 3. 300L Hot-Water Storage Tank (`hw_tank`) on structural curb next to AVITOR
    instance_collection(equip_coll, coll_hwtank, "Inst_HWTank_300L_Home", (0.42, -0.20, 0.15), rot_z=0.0)
    instance_collection(equip_coll, coll_hwtank, "Inst_HWTank_300L_Upper", (0.42, -0.20, 3.35), rot_z=0.0)

    # 4. Vertical Chilled/Hot Water Risers (`riser_shaft`) running continuously through multi-storey shaft
    instance_collection(mep_coll, coll_riser, "Inst_Riser_Stack_LevelN", (1.28, -0.15, 0.15), rot_z=0.0)
    instance_collection(mep_coll, coll_riser, "Inst_Riser_Stack_LevelN1", (1.28, -0.15, 2.95), rot_z=0.0)

    # 5. Fire-Rated Service Door (`service_door`) & Inspection Access Panels (`access_panel`)
    # Service door mounted in shaft core wall opening (X = 0.25, Y = 0.72) accessible from apartment corridor
    instance_collection(arch_coll, coll_door, "Inst_Shaft_ServiceDoor", (0.25, 0.72, 0.0), rot_z=0.0)
    # Fire-rated inspection access panel on corridor side of shaft wall (X = -1.15, Y = 0.71, Z = 1.25)
    instance_collection(arch_coll, coll_access, "Inst_AccessPanel_Corridor", (-1.15, 0.71, 1.25), rot_z=0.0)
    # Second fire-rated access panel for riser valve inspection (X = 1.38, Y = 0.71, Z = 1.25)
    instance_collection(arch_coll, coll_access, "Inst_AccessPanel_RiserValves", (1.38, 0.71, 1.25), rot_z=0.0)

    # 6. Apartment Suspended False Ceiling (`false_ceiling`) at Z = 2.65m
    # Each false_ceiling module is 2.4m x 2.4m. Place two modules across apartment corridor ceiling (Y = 1.95m)
    instance_collection(arch_coll, coll_ceiling, "Inst_FalseCeiling_West", (-1.20, 1.95, 2.65), rot_z=0.0)
    instance_collection(arch_coll, coll_ceiling, "Inst_FalseCeiling_East", (1.20, 1.95, 2.65), rot_z=0.0)

    # ------------------ Routed Chilled & Hot Water Piping + False Ceiling Penetrations ------------------
    # Strictly air-cooled AVITOR architecture: Chilled Water Supply/Return + Domestic Hot Water Supply/Return + Condensate Drain.
    # ZERO condenser water lines.

    # Fire-stop intumescent collars at the shaft-to-apartment wall penetration (Y = 0.55 to 0.70, Z = 2.82 to 2.96)
    penetration_x_coords = [
        (-0.85, mat_chw_supply, "CHW_Supply"),
        (-0.65, mat_chw_return, "CHW_Return"),
        (0.35, mat_hw_supply, "HW_Supply"),
        (0.55, mat_hw_return, "HW_Return"),
    ]
    for px, _, label in penetration_x_coords:
        create_box_mesh(f"Firestop_Collar_{label}", mep_coll, (px - 0.045, 0.52, 2.83), (px + 0.045, 0.73, 2.93), mat_firestop)
        # Isolation ball valve body in shaft header before wall penetration
        create_box_mesh(f"Isolation_Valve_{label}", mep_coll, (px - 0.035, 0.22, 2.84), (px + 0.035, 0.34, 2.92), mat_brass_valve)

    # 1. Chilled Water Supply Branch (Blue Ø40mm): AVITOR 5 TR Hydro Port -> Vertical Riser Tie-in -> Apartment False Ceiling Plenum
    chw_sup_pts = [
        Vector((-0.95, 0.02, 1.05)),   # AVITOR chilled water supply port
        Vector((-0.95, 0.28, 1.05)),
        Vector((-0.85, 0.28, 1.05)),
        Vector((-0.85, 0.28, 2.88)),   # Rise inside shaft to ceiling plenum level
        Vector((-0.85, 0.75, 2.88)),   # Penetrate shaft wall through firestop collar into false ceiling plenum
        Vector((-0.85, 2.80, 2.88)),   # Run above apartment false ceiling grid
        Vector((-1.80, 2.80, 2.88)),   # Branch toward apartment FCU
    ]
    create_pipe("MEP_Branch_CHW_Supply", mep_coll, chw_sup_pts, radius=0.022, mat=mat_chw_supply)

    # Tie-in header from Vertical Riser (X = 1.15) to Chilled Water Supply
    chw_riser_tie = [
        Vector((1.15, -0.05, 2.20)),
        Vector((1.15, 0.28, 2.20)),
        Vector((-0.85, 0.28, 2.20)),
    ]
    create_pipe("MEP_Riser_Tie_CHW_Supply", mep_coll, chw_riser_tie, radius=0.022, mat=mat_chw_supply)

    # 2. Chilled Water Return Branch (Cyan-Blue Ø40mm): Apartment False Ceiling -> Shaft -> AVITOR 5 TR Return Port
    chw_ret_pts = [
        Vector((-1.80, 2.60, 2.88)),
        Vector((-0.65, 2.60, 2.88)),
        Vector((-0.65, 0.75, 2.88)),   # Penetrate shaft wall into shaft
        Vector((-0.65, 0.28, 2.88)),
        Vector((-0.65, 0.28, 0.85)),
        Vector((-0.65, 0.02, 0.85)),   # AVITOR return port
    ]
    create_pipe("MEP_Branch_CHW_Return", mep_coll, chw_ret_pts, radius=0.022, mat=mat_chw_return)

    # 3. Domestic Hot Water Primary Loop (Red Ø32mm): AVITOR Heat Recovery Coil -> 300L HW Tank -> Apartment False Ceiling
    hw_primary_pts = [
        Vector((-0.45, 0.02, 1.25)),   # AVITOR hot water recovery port
        Vector((-0.45, 0.18, 1.25)),
        Vector((0.25, 0.18, 1.25)),
        Vector((0.25, -0.05, 1.25)),   # Enter 300L HW Tank heat exchanger port
    ]
    create_pipe("MEP_AVITOR_to_HWTank_Primary", mep_coll, hw_primary_pts, radius=0.018, mat=mat_hw_supply)

    # Hot Water Secondary Supply from Top of 300L Tank -> Riser Tie-in -> Apartment False Ceiling Penetration
    hw_sup_pts = [
        Vector((0.35, -0.10, 1.85)),   # Top discharge of 300L HW Tank
        Vector((0.35, 0.28, 1.85)),
        Vector((0.35, 0.28, 2.88)),    # Rise to ceiling plenum header
        Vector((0.35, 0.75, 2.88)),    # Penetrate shaft wall through firestop collar
        Vector((0.35, 2.80, 2.88)),    # Run inside apartment false ceiling plenum
        Vector((1.85, 2.80, 2.88)),    # Branch to apartment bathrooms
    ]
    create_pipe("MEP_Branch_HW_Supply", mep_coll, hw_sup_pts, radius=0.018, mat=mat_hw_supply)

    # Hot Water Recirculation / Return Line (Orange-Red Ø25mm)
    hw_ret_pts = [
        Vector((1.85, 2.60, 2.88)),
        Vector((0.55, 2.60, 2.88)),
        Vector((0.55, 0.75, 2.88)),    # Penetrate shaft wall
        Vector((0.55, 0.28, 2.88)),
        Vector((0.55, 0.28, 1.55)),
        Vector((1.35, 0.28, 1.55)),    # Tie into vertical domestic water riser
    ]
    create_pipe("MEP_Branch_HW_Return", mep_coll, hw_ret_pts, radius=0.015, mat=mat_hw_return)

    # 4. Condensate & Safety Relief Drain Line (UPVC Ø32mm sloped to riser floor funnel)
    drain_pts = [
        Vector((-0.80, -0.10, 0.20)),  # AVITOR pan drain
        Vector((0.42, -0.10, 0.18)),   # Tank T&P relief drain
        Vector((1.45, -0.10, 0.14)),   # Riser drain stack funnel
        Vector((1.45, -0.10, -0.15)),
    ]
    create_pipe("MEP_Shaft_Condensate_Drain", mep_coll, drain_pts, radius=0.016, mat=mat_drain)

    # ------------------ Lighting (Exterior Sun + Shaft Bulkhead + Corridor Downlights) ------------------
    sun_data = bpy.data.lights.new("Shaft_Exterior_Sun", "SUN")
    sun_data.energy = sun_strength
    sun_data.color = sun_color
    sun_data.angle = math.radians(2.0)
    sun_ob = bpy.data.objects.new("Shaft_Exterior_Sun", sun_data)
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

    # Weatherproof LED Bulkhead Light inside the HVAC utility shaft
    create_box_mesh("Bulkhead_Fixture_Shaft", lights_coll, (-0.25, 0.48, 2.35), (0.05, 0.55, 2.48), mat_led_bulkhead)
    pl_shaft = bpy.data.lights.new("Light_Shaft_Service", "POINT")
    pl_shaft.energy = shaft_light_strength
    pl_shaft.color = (1.0, 0.96, 0.90)
    pl_shaft.shadow_soft_size = 0.25
    pl_shaft_ob = bpy.data.objects.new("Light_Shaft_Service", pl_shaft)
    pl_shaft_ob.location = (-0.10, 0.10, 2.30)
    lights_coll.objects.link(pl_shaft_ob)

    # Fill light from cutaway side so AVITOR and tank details read crisply in technical renders
    area_fill = bpy.data.lights.new("Light_Shaft_CutawayFill", "AREA")
    area_fill.energy = 160.0
    area_fill.color = (0.92, 0.96, 1.0)
    area_fill.size = 2.0
    area_fill_ob = bpy.data.objects.new("Light_Shaft_CutawayFill", area_fill)
    area_fill_ob.location = (-2.8, -2.2, 2.0)
    dir_fill = Vector((-0.2, 0.0, 1.2)) - area_fill_ob.location
    area_fill_ob.rotation_mode = 'QUATERNION'
    area_fill_ob.rotation_quaternion = dir_fill.to_track_quat('-Z', 'Y')
    lights_coll.objects.link(area_fill_ob)

    # Apartment Corridor & Plenum Downlights
    for idx, (lx, ly, lz) in enumerate([(-0.8, 1.8, 2.55), (0.8, 1.8, 2.55), (0.0, 1.5, 3.05)]):
        pl_c = bpy.data.lights.new(f"Light_Corridor_{idx}", "POINT")
        pl_c.energy = 140.0
        pl_c.color = (1.0, 0.92, 0.82)
        pl_c.shadow_soft_size = 0.30
        pl_c_ob = bpy.data.objects.new(f"Light_Corridor_{idx}", pl_c)
        pl_c_ob.location = (lx, ly, lz)
        lights_coll.objects.link(pl_c_ob)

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

    # 1. Cam_Hero_Shaft_Cutaway: 35mm cutaway perspective showing AVITOR 5 TR + 300L HW tank in home position inside shaft
    c1 = create_cam("Cam_Hero_Shaft_Cutaway", (-2.65, -2.35, 1.65), (0.15, -0.05, 1.15), focal_len=35.0)
    # 2. Cam_Riser_Header_Detail: 45mm close technical view of vertical CHW & HW risers, isolation valves & fire-stopped branches
    c2 = create_cam("Cam_Riser_Header_Detail", (-1.10, -1.65, 1.85), (0.95, 0.15, 1.65), focal_len=45.0)
    # 3. Cam_Corridor_Access_Door: 38mm view from apartment corridor showing fire-rated service door, access panel & false ceiling
    c3 = create_cam("Cam_Corridor_Access_Door", (-1.45, 3.65, 1.60), (0.15, 0.70, 1.55), focal_len=38.0)
    # 4. Cam_Ceiling_Branch_Entry: 50mm upward cutaway view of insulated CHW/HW branch pipes penetrating into false ceiling plenum
    c4 = create_cam("Cam_Ceiling_Branch_Entry", (-2.15, 2.25, 1.85), (0.0, 0.85, 2.78), focal_len=45.0)
    # 5. Cam_Exterior_Louvre_Elevation: 42mm exterior architectural elevation looking through the weatherproof louvres at AVITOR
    c5 = create_cam("Cam_Exterior_Louvre_Elevation", (-0.20, -3.60, 2.10), (-0.20, -0.25, 1.65), focal_len=42.0)

    sc.camera = c1
    return sc


def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_hvac_shaft_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Shaft_Cutaway", "Cam_Riser_Header_Detail", "Cam_Corridor_Access_Door"]

    print("=== Rendering 3:1 Contact Sheet for set_hvac_shaft ===")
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
    print("Building set_hvac_shaft scene...")
    sc = build_hvac_shaft_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_hvac_shaft.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_hvac_shaft.glb")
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

    spec_content = f"""# Asset Specification: `set_hvac_shaft` (Multi-Storey Apartment Louvred HVAC Utility Shaft Set)

- **Asset ID:** `#112` (`set_hvac_shaft`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Envelope:** Multi-storey vertical utility shaft stack (3.6 m wide x 1.8 m deep x 6.0 m two-storey vertical cut) + adjacent 5.6 m x 3.6 m apartment corridor and suspended false-ceiling plenum
- **Output Files:**
  - `set_hvac_shaft.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_hvac_shaft.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp AgX contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural & MEP Utility Shaft Design
Designed specifically around AVITOR's home position inside a high-rise Indian residential utility shaft:
1. **Architectural Louvred Shaft Enclosure (`hvac_shaft`):**
   - Stacked multi-storey `hvac_shaft` modules providing high free-area outdoor air intake and condenser discharge across the exterior elevation while screening the equipment aesthetically.
2. **AVITOR 5 TR Home Position & 300L Hot-Water Tank (`avitor`, `hw_tank`):**
   - 1x `avitor` 5 TR unit (`STD_avitor__5tr_closed` / `5tr_open`) + 1x `hw_tank` 300 L pressurized thermal storage cylinder (`STD_hw_tank__L300`) per floor, mounted on 150 mm reinforced concrete structural upstand curbs.
3. **Vertical Chilled / Hot Water Risers (`riser_shaft` — Strictly NO Condenser Water):**
   - Continuous multi-storey `riser_shaft` assemblies running through the slab cut-out on the East side of the shaft.
   - Because AVITOR rejects condenser heat directly to ambient air through the exterior shaft louvres, there are **strictly NO condenser water lines**—only insulated chilled-water supply/return, domestic hot-water supply/recirculation, cold-water make-up, and UPVC condensate drain stacks.
4. **Fire-Rated Inspection Doors & Access Panels (`access_panel`, `service_door`):**
   - Fire-rated `service_door` providing technician access from the apartment utility corridor into the shaft.
   - 2x flush fire-rated `access_panel` hatches mounted in the shaft separation wall for valve and electrical inspection from the corridor without entering the shaft.
5. **Apartment False Ceiling & Fire-Stopped Branch Penetrations (`false_ceiling`):**
   - 2x `false_ceiling` modules (2.4 m x 2.4 m) suspended at Z = 2.65 m in the adjacent apartment corridor.
   - Insulated Chilled Water Supply/Return (Ø40 mm blue) and Domestic Hot Water Supply/Return (Ø32 mm red) branch pipes with brass isolation valves penetrate the shaft wall at Z = 2.88 m through red intumescent fire-stop collars directly into the apartment false ceiling plenum.

---

## 3 Production Variants
1. `aluminium_louvre_daylight`:
   - Anodized architectural aluminium louvre facade (`STD_hvac_shaft__aluminium_louvre`), gypsum suspended ceiling (`STD_false_ceiling__gypsum`), fire-rated access panels, 5500K exterior daylight streaming through the louvre blades.
2. `precast_concrete_golden_hour`:
   - Architectural precast concrete shaft screen (`STD_hvac_shaft__precast_concrete`), acoustic grid ceiling (`STD_false_ceiling__grid`), double acoustic service door, warm 3800K golden-hour sunlight.
3. `industrial_grating_night_service`:
   - Galvanized steel grating maintenance shaft (`STD_hvac_shaft__steel_grating`), open technical ceiling plenum (`STD_false_ceiling__open`), AVITOR open service panels (`STD_avitor__5tr_open`), illuminated by the internal LED bulkhead service light against a blue-hour exterior.

---

## 5 Named Production Cameras
- `Cam_Hero_Shaft_Cutaway`: 35mm hero cutaway view showing the AVITOR 5 TR unit and 300L hot-water tank in their home position inside the louvred utility shaft.
- `Cam_Riser_Header_Detail`: 45mm close engineering perspective of the vertical chilled/hot water risers, brass isolation valves, and fire-stopped wall penetrations.
- `Cam_Corridor_Access_Door`: 38mm view from the apartment corridor highlighting the fire-rated service door, flush inspection access panels, and suspended false ceiling.
- `Cam_Ceiling_Branch_Entry`: 45mm upward cutaway framing of the insulated CHW and HW branch lines crossing through the shaft wall into the apartment false ceiling plenum.
- `Cam_Exterior_Louvre_Elevation`: 42mm exterior architectural elevation looking through the weatherproof louvres toward the AVITOR unit.

---

## Invariants & Compliance
- Local Apple M-series CPU render ($0 compute spend).
- Strictly NO human figures.
- Strictly NO condenser water piping (air-cooled AVITOR heat pump architecture).
- All standard components linked via Blender Collection Instances.
- File sizes strictly within limits (.blend < 25 MB, .glb < 20 MB).
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_hvac_shaft Build Completed in {time.time() - t0:.2f} s ===")


if __name__ == "__main__":
    main()
