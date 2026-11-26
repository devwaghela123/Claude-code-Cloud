"""set_hotel_lobby: Production Ready-Set #99 (Grand Hotel Arrival Lobby + Concierge Reception + Lounge ~220 m² / 2,400 sq ft)

Built from the standard kit by collection instancing:
- AVITOR 8 TR central heat pump unit (assets/standard/avitor)
- 500L hot-water storage tank (assets/standard/hw_tank)
- 4-way ceiling cassettes & ducted FCUs (assets/standard/cassette_4way, fcu_ducted)
- Reception desks (assets/standard/reception_desk)
- Plush lounge seating clusters (assets/standard/sofa_set)
- Feature lobby bar counter (assets/standard/bar_counter)
- Double-height glazed curtain wall (5.6m height) with architectural bronze mullions & grand chandelier pendants
- Routed MEP piping (Chilled water loop to FCUs & cassettes, domestic hot water loop to lobby bar & restrooms, condensate drains)

Variants:
0: grand_marble_day (Calacatta gold marble slab floor, fluted warm oak columns, champagne bronze curtain wall, 5200K daylight)
1: metropolitan_noir_evening (Honed Nero Marquina stone, smoked walnut, brushed brass, warm 2700K chandelier & cove lighting)
2: resort_travertine_sunset (Silver travertine, bleached teakwood, architectural bronze, warm 3800K golden-hour sunlight)

Cameras:
- Cam_Hero_Arrival (28mm grand entrance perspective across double-height atrium toward concierge reception & lounge)
- Cam_Concierge_Reception (45mm eye-level framing of twin concierge reception monoliths & feature backdrop wall)
- Cam_Lounge_Atrium (35mm view across plush sofa lounge seating clusters & double-height curtain wall)
- Cam_Lobby_Bar (45mm perspective of the feature cocktail & espresso lobby bar counter)
- Cam_Plant_Cutaway (50mm elevated cutaway showing AVITOR 8 TR central plant, ducted FCUs, ceiling cassettes & MEP headers)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_hotel_lobby")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.06, 0.08, 1.0)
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
    """Load objects under root_empty_name from asset_name.blend, zero out root offset, into a hidden library collection."""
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

    # Critical: zero out root location so collection instance aligns with local (0,0,0)
    target_root.location = (0.0, 0.0, 0.0)

    def get_descendants(o):
        res = [o]
        for c in o.children:
            res.extend(get_descendants(c))
        return res

    descendants = set(get_descendants(target_root))

    lib_coll = bpy.data.collections.new(target_collection_name)
    bpy.context.scene.collection.children.link(lib_coll)

    for ob in descendants:
        lib_coll.objects.link(ob)

    # Exclude library source collection in active view_layer so only its instances render!
    vl_coll = bpy.context.view_layer.layer_collection.children.get(target_collection_name)
    if vl_coll:
        vl_coll.exclude = True

    for ob in dst.objects:
        if ob and ob not in descendants:
            bpy.data.objects.remove(ob, do_unlink=True)

    return lib_coll

def instance_collection(parent_coll, lib_coll, name, loc=(0,0,0), rot_z=0.0):
    if not lib_coll:
        return None
    inst = bpy.data.objects.new(name, None)
    inst.instance_type = 'COLLECTION'
    inst.instance_collection = lib_coll
    inst.location = loc
    inst.rotation_euler = (0, 0, rot_z)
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

def create_cylinder_mesh(name, coll, center, radius, height, mat, segments=24):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=radius, radius2=radius, depth=height)
    for v in bm.verts:
        v.co.x += center[0]
        v.co.y += center[1]
        v.co.z += center[2] + height * 0.5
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

def build_lobby_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Hotel_Lobby")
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
        # 0: Grand Marble Day (220 m² luxury arrival atrium)
        mat_floor = make_pbr_material("M_Floor_CalacattaMarble", (0.88, 0.86, 0.82, 1.0), roughness=0.18)
        mat_carpet = make_pbr_material("M_Rug_WarmTaupe", (0.62, 0.56, 0.48, 1.0), roughness=0.85)
        mat_wall = make_pbr_material("M_Wall_VenetianPlaster", (0.90, 0.88, 0.84, 1.0), roughness=0.65)
        mat_feature_wall = make_pbr_material("M_Feature_FlutedWalnut", (0.38, 0.26, 0.16, 1.0), roughness=0.40)
        mat_mullion = make_pbr_material("M_Alum_ChampagneBronze", (0.68, 0.58, 0.42, 1.0), metallic=0.82, roughness=0.28)
        mat_glass = make_pbr_material("M_Glass_CurtainWall", (0.92, 0.96, 1.0, 1.0), roughness=0.04, transmission=0.92)
        mat_ceiling = make_pbr_material("M_Ceiling_GypsumWhite", (0.92, 0.92, 0.90, 1.0), roughness=0.85)
        sun_color = (1.0, 0.96, 0.88)
        sun_strength = 4.5
        sun_elev, sun_azim = 38.0, 145.0
        light_energy = 320.0

        v_reception = "STD_reception_desk__calacatta_monolith"
        v_sofa_main = "STD_sofa_set__contemporary_l_sectional"
        v_sofa_accent = "STD_sofa_set__curved_boucle_lounge"
        v_bar = "STD_bar_counter__luxury_speakeasy"
        v_fcu = "STD_fcu_ducted__high_static"

    elif variant_idx == 1:
        # 1: Metropolitan Noir Evening
        mat_floor = make_pbr_material("M_Floor_NeroMarquina", (0.16, 0.16, 0.18, 1.0), roughness=0.20)
        mat_carpet = make_pbr_material("M_Rug_CharcoalVelvet", (0.24, 0.25, 0.28, 1.0), roughness=0.80)
        mat_wall = make_pbr_material("M_Wall_SmokedStone", (0.28, 0.28, 0.30, 1.0), roughness=0.70)
        mat_feature_wall = make_pbr_material("M_Feature_SmokedEbony", (0.14, 0.11, 0.09, 1.0), roughness=0.35)
        mat_mullion = make_pbr_material("M_Brass_Brushed", (0.78, 0.62, 0.32, 1.0), metallic=0.88, roughness=0.25)
        mat_glass = make_pbr_material("M_Glass_Tinted", (0.80, 0.85, 0.92, 1.0), roughness=0.06, transmission=0.88)
        mat_ceiling = make_pbr_material("M_Ceiling_DarkAcoustic", (0.20, 0.20, 0.22, 1.0), roughness=0.85)
        sun_color = (0.50, 0.62, 0.95)
        sun_strength = 0.9
        sun_elev, sun_azim = 10.0, 200.0
        light_energy = 520.0

        v_reception = "STD_reception_desk__minimal_concrete"
        v_sofa_main = "STD_sofa_set__midcentury_three_seater"
        v_sofa_accent = "STD_sofa_set__contemporary_l_sectional"
        v_bar = "STD_bar_counter__modern_monolithic"
        v_fcu = "STD_fcu_ducted__high_static"

    else:
        # 2: Resort Travertine Sunset
        mat_floor = make_pbr_material("M_Floor_SilverTravertine", (0.78, 0.74, 0.66, 1.0), roughness=0.32)
        mat_carpet = make_pbr_material("M_Rug_LinenWeave", (0.74, 0.68, 0.58, 1.0), roughness=0.90)
        mat_wall = make_pbr_material("M_Wall_LimestoneRender", (0.84, 0.78, 0.70, 1.0), roughness=0.82)
        mat_feature_wall = make_pbr_material("M_Feature_BleachedTeak", (0.62, 0.48, 0.34, 1.0), roughness=0.45)
        mat_mullion = make_pbr_material("M_Bronze_Architectural", (0.45, 0.36, 0.26, 1.0), metallic=0.75, roughness=0.35)
        mat_glass = make_pbr_material("M_Glass_UltraClear", (0.96, 0.98, 0.98, 1.0), roughness=0.03, transmission=0.94)
        mat_ceiling = make_pbr_material("M_Ceiling_WarmCream", (0.88, 0.84, 0.78, 1.0), roughness=0.85)
        sun_color = (1.0, 0.84, 0.65)
        sun_strength = 5.0
        sun_elev, sun_azim = 22.0, 175.0
        light_energy = 380.0

        v_reception = "STD_reception_desk__fluted_timber"
        v_sofa_main = "STD_sofa_set__curved_boucle_lounge"
        v_sofa_accent = "STD_sofa_set__midcentury_three_seater"
        v_bar = "STD_bar_counter__industrial_zinc"
        v_fcu = "STD_fcu_ducted__slim"

    # Shared MEP & Accent Materials
    mat_hot_pipe = make_pbr_material("M_Pipe_HotWater_Red", (0.78, 0.08, 0.08, 1.0), roughness=0.38)
    mat_cold_pipe = make_pbr_material("M_Pipe_ChilledWater_Blue", (0.08, 0.28, 0.78, 1.0), roughness=0.38)
    mat_drain_pipe = make_pbr_material("M_Pipe_Drain_Grey", (0.58, 0.58, 0.60, 1.0), roughness=0.5)
    mat_brass_glow = make_pbr_material("M_Chandelier_Glow", (1.0, 0.92, 0.75, 1.0), emission_color=(1.0, 0.88, 0.68, 1.0), emission_strength=18.0)

    # ------------------ Architectural Envelope (~220 m²: 16.0m x 13.75m x 5.6m Double-Height Atrium) ------------------
    # X: -8.0 to +8.0 (16.0m), Y: -6.8 to +6.95 (13.75m), Z: 0.0 to 5.6m
    create_box_mesh("Floor_Slab_Marble", arch_coll, (-8.0, -6.8, -0.20), (8.0, 6.95, 0.0), mat_floor)
    create_box_mesh("Roof_Slab_Soffit", arch_coll, (-8.0, -6.8, 5.60), (8.0, 6.95, 5.80), mat_ceiling)

    # Perimeter Walls
    # North Wall (Back of Concierge & MEP Plant Room): Y = +6.95 to +7.20
    create_box_mesh("Wall_North_Main", arch_coll, (-8.0, 6.95, 0.0), (8.0, 7.20, 5.60), mat_wall)
    # West Wall (Left - Lounge Wing): X = -8.25 to -8.0
    create_box_mesh("Wall_West_Main", arch_coll, (-8.25, -6.8, 0.0), (-8.0, 6.95, 5.60), mat_wall)
    # East Wall (Right - Lobby Bar Wing): X = +8.0 to +8.25
    create_box_mesh("Wall_East_Main", arch_coll, (8.0, -6.8, 0.0), (8.25, 6.95, 5.60), mat_wall)

    # South Double-Height Glazed Curtain Wall (Y = -6.80m, Height = 5.40m)
    create_box_mesh("CurtainWall_Glass", arch_coll, (-7.8, -6.82, 0.0), (7.8, -6.78, 5.40), mat_glass)
    # Vertical structural mullions every 2.6m
    for mx in [-7.8, -5.2, -2.6, 0.0, 2.6, 5.2, 7.8]:
        create_box_mesh(f"CW_Mullion_V_{mx:.1f}", arch_coll, (mx-0.05, -6.90, 0.0), (mx+0.05, -6.70, 5.55), mat_mullion)
    # Horizontal transoms at Z = 0.05, 2.80, 4.20, 5.40m
    for tz in [0.05, 2.80, 4.20, 5.45]:
        create_box_mesh(f"CW_Transom_H_{tz:.2f}", arch_coll, (-7.8, -6.88, tz-0.04), (7.8, -6.72, tz+0.04), mat_mullion)
    # Entrance Porte-Cochère Revolving / Double Vestibule Frame at X = -1.3 to +1.3
    create_box_mesh("Entrance_Canopy", arch_coll, (-2.2, -7.8, 2.75), (2.2, -6.65, 2.95), mat_mullion)

    # Grand Architectural Columns along Atrium (4 cylindrical fluted columns)
    col_coords = [(-4.2, -1.8), (4.2, -1.8), (-4.2, 2.6), (4.2, 2.6)]
    for idx, (cx, cy) in enumerate(col_coords):
        create_cylinder_mesh(f"Atrium_Column_{idx+1}", arch_coll, (cx, cy, 0.0), radius=0.32, height=5.60, mat=mat_feature_wall)
        create_cylinder_mesh(f"Column_Collar_Base_{idx+1}", arch_coll, (cx, cy, 0.0), radius=0.36, height=0.12, mat=mat_mullion)

    # Mezzanine Bulkhead / Dropped Ceiling over North Concierge & East Bar Zone (Z = 3.40m)
    # Covers Y from +2.4 to +6.95m (Concierge + Back-of-house MEP) and East Bar (X: +3.8 to +8.0, Y: -4.5 to +2.4)
    create_box_mesh("Ceiling_Bulkhead_North", arch_coll, (-7.9, 2.4, 3.40), (7.9, 6.95, 3.65), mat_ceiling)
    create_box_mesh("Ceiling_Bulkhead_EastBar", arch_coll, (3.8, -4.5, 3.40), (7.9, 2.4, 3.65), mat_ceiling)
    # Decorative bronze fascia trim along bulkhead edge
    create_box_mesh("Bulkhead_Fascia_North", arch_coll, (-7.9, 2.36, 3.38), (3.8, 2.44, 3.68), mat_mullion)
    create_box_mesh("Bulkhead_Fascia_East", arch_coll, (3.76, -4.5, 3.38), (3.84, 2.44, 3.68), mat_mullion)

    # Feature Fluted Backdrop Wall behind Concierge Reception (X: -3.2 to +3.8, Y: 5.2 to 5.4, Z: 0 to 3.40)
    create_box_mesh("Concierge_Backdrop_Wall", arch_coll, (-3.2, 5.20, 0.0), (3.8, 5.40, 3.40), mat_feature_wall)
    # Vertical bronze inlay strips on feature wall
    for bx in [-2.8, -1.8, -0.8, 0.2, 1.2, 2.2, 3.2]:
        create_box_mesh(f"Backdrop_Brass_Inlay_{bx:.1f}", arch_coll, (bx-0.015, 5.18, 0.0), (bx+0.015, 5.21, 3.40), mat_mullion)

    # Back-of-House MEP Plant Room Partition (NW Corner: X from -8.0 to -3.2, Y from +3.2 to +6.95)
    create_box_mesh("Wall_Plant_South", arch_coll, (-8.0, 3.20, 0.0), (-4.2, 3.35, 3.40), mat_wall)
    create_box_mesh("Wall_Plant_East", arch_coll, (-3.35, 3.20, 0.0), (-3.20, 6.95, 3.40), mat_wall)

    # Recessed Area Rugs for Lounge Clusters
    create_box_mesh("Rug_Lounge_West", arch_coll, (-7.2, -5.0, 0.002), (-1.2, 1.4, 0.018), mat_carpet)
    create_box_mesh("Rug_Lounge_Center", arch_coll, (-2.0, -4.5, 0.002), (2.8, -0.8, 0.018), mat_carpet)

    # ------------------ Grand Atrium Chandeliers & Architectural Lighting ------------------
    chand_centers = [(-2.2, -2.5, 4.4), (1.8, -2.5, 4.4)]
    for c_idx, (chx, chy, chz) in enumerate(chand_centers):
        create_cylinder_mesh(f"Chandelier_Ring_Outer_{c_idx}", lights_coll, (chx, chy, chz), radius=1.15, height=0.08, mat=mat_brass_glow, segments=32)
        create_cylinder_mesh(f"Chandelier_Ring_Inner_{c_idx}", lights_coll, (chx, chy, chz-0.35), radius=0.70, height=0.06, mat=mat_brass_glow, segments=24)

    light_pts = [
        (-4.5, -3.5, 4.8), (0.0, -3.5, 4.8), (4.8, -2.5, 3.2),
        (-4.5, 0.5, 4.8),  (0.0, 1.5, 4.8),  (5.5, 0.8, 3.2),
        (-1.2, 3.8, 3.2),  (1.8, 3.8, 3.2),  (-5.8, 5.0, 3.1)
    ]
    for i, (lx, ly, lz) in enumerate(light_pts):
        create_box_mesh(f"Downlight_Fixture_{i}", lights_coll, (lx-0.22, ly-0.22, lz-0.01), (lx+0.22, ly+0.22, lz+0.01), mat_brass_glow)
        pl = bpy.data.lights.new(f"Lobby_Light_{i}", "POINT")
        pl.energy = light_energy
        pl.color = (1.0, 0.91, 0.78)
        pl.shadow_soft_size = 0.45
        pl_ob = bpy.data.objects.new(f"Lobby_Light_{i}", pl)
        pl_ob.location = (lx, ly, lz - 0.10)
        lights_coll.objects.link(pl_ob)

    # ------------------ Linked Standard Kit Components ------------------
    coll_reception = load_component_collection("reception_desk", v_reception, "Lib_ReceptionDesk")
    coll_sofa_main = load_component_collection("sofa_set", v_sofa_main, "Lib_SofaMain")
    coll_sofa_accent = load_component_collection("sofa_set", v_sofa_accent, "Lib_SofaAccent")
    coll_bar = load_component_collection("bar_counter", v_bar, "Lib_BarCounter")
    coll_cassette = load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")
    coll_fcu = load_component_collection("fcu_ducted", v_fcu, "Lib_FCUDucted")
    coll_avitor = load_component_collection("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8TR")
    coll_tank = load_component_collection("hw_tank", "STD_hw_tank__L500", "Lib_HWTank500L")

    # 1. Concierge & Check-In Reception Zone (North Center, in front of fluted backdrop wall at Y = +3.8m)
    instance_collection(furniture_coll, coll_reception, "Inst_Reception_CheckIn", (-1.1, 3.8, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_reception, "Inst_Reception_Concierge", (1.6, 3.8, 0.0), rot_z=0.0)

    # 2. Plush Lounge Seating Clusters (West & Central Atrium)
    instance_collection(furniture_coll, coll_sofa_main, "Inst_Sofa_WestCluster_1", (-5.2, -3.2, 0.02), rot_z=0.0)
    instance_collection(furniture_coll, coll_sofa_accent, "Inst_Sofa_WestCluster_2", (-5.2, -0.4, 0.02), rot_z=math.pi)
    instance_collection(furniture_coll, coll_sofa_main, "Inst_Sofa_CenterCluster_1", (0.2, -3.0, 0.02), rot_z=0.0)
    instance_collection(furniture_coll, coll_sofa_accent, "Inst_Sofa_CenterCluster_2", (-2.2, 0.6, 0.02), rot_z=-math.pi*0.5)

    # 3. Feature Lobby Bar Counter (East Wing under dropped ceiling bulkhead)
    instance_collection(furniture_coll, coll_bar, "Inst_Lobby_BarCounter", (5.8, -1.2, 0.0), rot_z=-math.pi*0.5)

    # 4. Concealed Ceiling Cassettes & Ducted FCUs
    cassette_locs = [
        (-1.2, 3.6, 3.40),
        (1.8, 3.6, 3.40),
        (5.5, -2.5, 3.40),
        (5.5, 0.8, 3.40)
    ]
    for idx, (cx, cy, cz) in enumerate(cassette_locs):
        instance_collection(mep_coll, coll_cassette, f"Inst_Cassette_{idx+1}", (cx, cy, cz), rot_z=0.0)

    # Concealed High-Static Ducted FCUs in Mezzanine Plenum above Atrium (Z = 3.85m)
    fcu_locs = [
        (-4.5, 2.8, 3.85),
        (0.2, 2.8, 3.85),
        (4.2, 2.8, 3.85)
    ]
    for idx, (fx, fy, fz) in enumerate(fcu_locs):
        instance_collection(mep_coll, coll_fcu, f"Inst_FCU_Ducted_{idx+1}", (fx, fy, fz), rot_z=0.0)

    # 5. Linked AVITOR 8 TR Central Plant & 500L Hot Water Tank in NW Plant Room
    create_box_mesh("Pad_AVITOR_8TR", mep_coll, (-7.2, 4.4, 0.0), (-5.4, 5.8, 0.12), mat_floor)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_8TR", (-6.3, 5.1, 0.12), rot_z=0.0)

    create_box_mesh("Pad_HWTank_500L", mep_coll, (-5.1, 4.5, 0.0), (-3.9, 5.7, 0.12), mat_floor)
    instance_collection(mep_coll, coll_tank, "Inst_HWTank_500L", (-4.5, 5.1, 0.12), rot_z=0.0)

    # ------------------ Routed MEP Piping Network ------------------
    # Chilled Water Supply Header (Blue Ø50mm): AVITOR 8 TR -> Ducted FCUs & 4-Way Cassettes
    chw_main = [
        Vector((-6.3, 5.3, 1.65)),
        Vector((-6.3, 5.3, 4.15)),
        Vector((-4.5, 2.8, 4.15)),
        Vector((0.2, 2.8, 4.15)),
        Vector((5.5, 2.8, 4.15)),
        Vector((5.5, -2.5, 4.15))
    ]
    create_pipe("MEP_CHW_Supply_Header", mep_coll, chw_main, radius=0.024, mat=mat_cold_pipe)

    # Chilled Water Return Header (Red/Insulated Ø50mm)
    chw_ret = [
        Vector((-6.0, 5.3, 1.45)),
        Vector((-6.0, 5.3, 4.02)),
        Vector((-4.5, 3.0, 4.02)),
        Vector((0.2, 3.0, 4.02)),
        Vector((5.7, 3.0, 4.02)),
        Vector((5.7, -2.5, 4.02))
    ]
    create_pipe("MEP_CHW_Return_Header", mep_coll, chw_ret, radius=0.024, mat=mat_hot_pipe)

    # Domestic Hot Water Loop (Red Ø32mm) from 500L Tank to Lobby Bar & Restrooms
    dhw_loop = [
        Vector((-4.5, 5.1, 1.85)),
        Vector((-4.5, 5.1, 3.75)),
        Vector((6.2, 5.1, 3.75)),
        Vector((6.2, -1.2, 3.75)),
        Vector((6.2, -1.2, 0.65))
    ]
    create_pipe("MEP_DHW_Bar_Loop", mep_coll, dhw_loop, radius=0.018, mat=mat_hot_pipe)

    # Condensate Drain Header (Grey Ø32mm)
    cond_drain = [
        Vector((5.5, -2.5, 3.35)),
        Vector((5.5, 3.6, 3.32)),
        Vector((-1.2, 3.6, 3.28)),
        Vector((-6.8, 3.6, 3.22)),
        Vector((-6.8, 3.6, 0.15))
    ]
    create_pipe("MEP_Condensate_Drain", mep_coll, cond_drain, radius=0.015, mat=mat_drain_pipe)

    # ------------------ Exterior Sunlight ------------------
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

    # 1. Cam_Hero_Arrival: Wide 28mm perspective from South arrival doors looking across atrium toward concierge & lounge
    c1 = create_cam("Cam_Hero_Arrival", (-0.8, -6.2, 1.65), (0.2, 1.5, 1.45), focal_len=28.0)
    # 2. Cam_Concierge_Reception: 45mm framing of the twin concierge reception monoliths & fluted backdrop wall
    c2 = create_cam("Cam_Concierge_Reception", (0.2, -0.5, 1.55), (0.2, 4.2, 1.25), focal_len=42.0)
    # 3. Cam_Lounge_Atrium: 35mm perspective across plush sofa seating clusters & double-height glazed curtain wall
    c3 = create_cam("Cam_Lounge_Atrium", (2.5, 1.2, 1.50), (-4.5, -2.5, 1.15), focal_len=35.0)
    # 4. Cam_Lobby_Bar: 45mm view of the feature lobby cocktail & espresso bar counter in the East wing
    c4 = create_cam("Cam_Lobby_Bar", (1.5, -1.8, 1.55), (5.8, -1.2, 1.15), focal_len=42.0)
    # 5. Cam_Plant_Cutaway: 50mm elevated cutaway showing AVITOR 8 TR central plant, 500L tank, FCUs & piping
    c5 = create_cam("Cam_Plant_Cutaway", (-3.6, 3.4, 2.15), (-5.6, 5.1, 1.15), focal_len=36.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_hotel_lobby_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Arrival", "Cam_Lounge_Atrium", "Cam_Plant_Cutaway"]

    print("=== Rendering 3:1 Contact Sheet for set_hotel_lobby ===")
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
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    return total_time

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    print("Building set_hotel_lobby scene...")
    sc = build_lobby_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_hotel_lobby.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_hotel_lobby.glb")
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

    spec_content = f"""# Asset Specification: `set_hotel_lobby` (Grand Hotel Arrival Lobby + Concierge + Lounge)

- **Asset ID:** `set_hotel_lobby` (#99)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Floor Area:** ~220 m² / 2,400 sq ft (16.0 m x 13.75 m footprint, 5.6 m double-height glazed arrival atrium with 3.4 m mezzanine bulkheads)
- **Output Files:**
  - `set_hotel_lobby.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_hotel_lobby.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural Floor Plan & Functional Zoning
1. **Double-Height Glazed Arrival Atrium (South & Center, ~110 m²):**
   - 15.6 m wide x 5.4 m high structural glass curtain wall with champagne bronze mullions, transoms, and entrance porte-cochère canopy.
   - Four monumental fluted timber-clad structural columns framing the central circulation axis and twin ring chandeliers.
2. **Concierge & Check-In Reception Zone (North Center, ~40 m²):**
   - 2x `reception_desk` (`STD_reception_desk__calacatta_monolith`) positioned before a full-height fluted walnut & brass inlay feature wall.
3. **Plush Lounge Seating Clusters (West & Central Atrium, ~55 m²):**
   - 4x `sofa_set` (`STD_sofa_set__contemporary_l_sectional` & `STD_sofa_set__curved_boucle_lounge`) arranged on recessed woven wool area rugs.
4. **Feature Lobby Bar & Espresso Lounge (East Wing, ~35 m²):**
   - 1x `bar_counter` (`STD_bar_counter__luxury_speakeasy`) tucked beneath the 3.4 m architectural mezzanine soffit.
5. **Central AVITOR MEP Plant Room (NW Back-of-House, ~20 m²):**
   - 1x `avitor` (`STD_avitor__8tr_closed`) 8 TR central heat pump unit on vibration-isolated concrete pad.
   - 1x `hw_tank` (`STD_hw_tank__L500`) 500 L thermal storage tank supplying domestic hot water to the lobby bar and public washrooms.

---

## MEP & HVAC System Integration
- **Concealed High-Static Ducted FCUs & 4-Way Cassettes:**
  - 3x `fcu_ducted` (`STD_fcu_ducted__high_static`) mounted in the high-level mezzanine plenum (Z = 3.85 m) conditioning the double-height atrium volume via linear slot diffusers.
  - 4x `cassette_4way` (`STD_cassette_4way`) flush-mounted in the 3.40 m dropped ceiling over the concierge desk and lobby bar.
- **Hydronic Chilled & Hot Water Loops:**
  - Insulated Ø50 mm chilled water supply (blue) and return (red) headers linking the AVITOR 8 TR hydro-module to all 3 ducted FCUs and 4 ceiling cassettes.
  - Ø32 mm insulated domestic hot water loop routed from the 500 L storage tank across the north ceiling plenum to the East lobby bar sink and espresso station.
  - Gravity-sloped Ø32 mm PVC condensate drain header collecting all indoor coil pans to the NW mechanical floor drain.

---

## 3 Production Variants
1. `grand_marble_day` (Variant 0):
   - Honed Calacatta marble slab floor, fluted walnut columns, champagne bronze curtain wall, 5200K morning sunlight.
2. `metropolitan_noir_evening` (Variant 1):
   - Polished Nero Marquina black stone, smoked ebony millwork, brushed brass accents, dramatic 2700K chandelier evening illumination.
3. `resort_travertine_sunset` (Variant 2):
   - Silver travertine stonework, bleached teakwood, architectural bronze, warm 3800K golden-hour sunset glow.

---

## 5 Named Production Cameras
- `Cam_Hero_Arrival`: 28mm wide-angle grand entrance perspective across the double-height atrium toward concierge reception.
- `Cam_Concierge_Reception`: 42mm eye-level framing of the twin concierge reception monoliths and fluted feature wall.
- `Cam_Lounge_Atrium`: 35mm view across the plush sofa seating clusters and double-height glazed curtain wall.
- `Cam_Lobby_Bar`: 42mm perspective of the feature cocktail & espresso lobby bar counter.
- `Cam_Plant_Cutaway`: 36mm technical view of the AVITOR 8 TR unit, 500L tank, and hydronic headers in the plant room.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_hotel_lobby Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
