"""set_street_shopfront: Production Ready-Set (#113) — Indian Urban High-Street Exterior Scene (~25 m Street Frontage)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- Ground-floor retail shopfront row (assets/standard/shopfront)
- Mid-rise 4-floor apartment building above with balconies (assets/standard/apartment_block)
- Street lamps, benches & pedestrian bollards (assets/standard/street_kit)
- Parked urban hatchback cars along the curb (assets/standard/car_hatch)
- Street canopy trees & planters (assets/standard/tree_pack)
- Illuminated brand-slot fascia signage above shopfronts
- Rear/side service alley contrasting the clean single AVITOR 8 TR unit + 500L HW tank (assets/standard/avitor, hw_tank, equipment_pad)
  against a legacy wall of cluttered split outdoor condensers (assets/standard/split_outdoor) on the neighboring wing.

Variants:
0: sunlit_highstreet_morning (Warm Indian morning sun 5200K, terracotta pavement pavers, boutique glass retail row)
1: golden_hour_evening_shopping (2800K warm shopfront window glow + illuminated brand-slot fascia signage, blue-hour sky)
2: monsoon_overcast_noon (Wet-look low-roughness asphalt & granite curb, high-contrast diffused overcast sky, shutter/awning mix)

Cameras:
- Cam_Hero_HighStreet (32mm wide perspective along the 25m retail street frontage, parked hatchback & apartment block above)
- Cam_Shopfront_Fascia (40mm eye-level pedestrian framing of the boutique shopfront, brand-slot signage & street furniture)
- Cam_Service_Alley_AVITOR (38mm side service alley view highlighting the single clean AVITOR unit replacing split AC clutter)
- Cam_Street_Level_Car (45mm street-level framing past the parked hatchback & bollards toward retail entrance)
- Cam_Aerial_Overview (50mm elevated urban overview of the mid-rise mixed-use block, streetscape & MEP service yard)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_street_shopfront")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.32, 0.45, 0.68, 1.0)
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

def build_street_shopfront_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Street_Shopfront")
    sc.collection.children.link(root_coll)

    urban_coll = bpy.data.collections.new("Urban_Streetscape")
    buildings_coll = bpy.data.collections.new("Buildings_Shopfronts")
    mep_coll = bpy.data.collections.new("MEP_Service_Alley")
    lights_coll = bpy.data.collections.new("Lighting")
    root_coll.children.link(urban_coll)
    root_coll.children.link(buildings_coll)
    root_coll.children.link(mep_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Materials per Variant ------------------
    if variant_idx == 0:
        # 0: Sunlit High-Street Morning
        mat_asphalt = make_pbr_material("M_Road_Asphalt", (0.18, 0.18, 0.20, 1.0), roughness=0.78)
        mat_sidewalk = make_pbr_material("M_Sidewalk_Pavers", (0.68, 0.62, 0.55, 1.0), roughness=0.65)
        mat_curb = make_pbr_material("M_Curb_Granite", (0.52, 0.50, 0.48, 1.0), roughness=0.6)
        mat_alley_wall = make_pbr_material("M_Alley_Stucco", (0.82, 0.78, 0.72, 1.0), roughness=0.8)
        mat_sign_box = make_pbr_material("M_Fascia_Charcoal", (0.14, 0.15, 0.17, 1.0), metallic=0.6, roughness=0.35)
        mat_sign_glow = make_pbr_material("M_Fascia_BrandGlow", (1.0, 0.92, 0.75, 1.0), emission_color=(1.0, 0.88, 0.65, 1.0), emission_strength=8.0)
        sun_color = (1.0, 0.95, 0.86)
        sun_strength = 4.8
        sun_elev, sun_azim = 36.0, 135.0

        v_shop1 = "STD_shopfront__contemporary_boutique_facade"
        v_shop2 = "STD_shopfront__ground_floor_glass_retail_awning"
        v_apt = "STD_apartment_block__indian_midrise_4floor_balconies"
        v_street = "STD_street_kit__modern_led_streetlamp_bench_bollards"
        v_car1 = "STD_car_hatch__modern_compact_electric_hatch"
        v_car2 = "STD_car_hatch__subcompact_crossover"
        v_tree = "STD_tree_pack__tropical_gulmohar_plumeria_cluster"

    elif variant_idx == 1:
        # 1: Golden Hour Evening Shopping
        mat_asphalt = make_pbr_material("M_Road_Asphalt_Dusk", (0.14, 0.14, 0.16, 1.0), roughness=0.55)
        mat_sidewalk = make_pbr_material("M_Sidewalk_Basalt", (0.45, 0.44, 0.42, 1.0), roughness=0.5)
        mat_curb = make_pbr_material("M_Curb_DarkGranite", (0.35, 0.35, 0.36, 1.0), roughness=0.5)
        mat_alley_wall = make_pbr_material("M_Alley_WarmPlaster", (0.72, 0.68, 0.62, 1.0), roughness=0.75)
        mat_sign_box = make_pbr_material("M_Fascia_Bronze", (0.22, 0.18, 0.14, 1.0), metallic=0.75, roughness=0.3)
        mat_sign_glow = make_pbr_material("M_Fascia_BrandGlow_Warm", (1.0, 0.85, 0.55, 1.0), emission_color=(1.0, 0.80, 0.45, 1.0), emission_strength=18.0)
        sun_color = (1.0, 0.72, 0.48)
        sun_strength = 2.2
        sun_elev, sun_azim = 12.0, 220.0

        v_shop1 = "STD_shopfront__contemporary_boutique_facade"
        v_shop2 = "STD_shopfront__contemporary_boutique_facade"
        v_apt = "STD_apartment_block__gated_community_tower_podium"
        v_street = "STD_street_kit__urban_smart_pole_planter"
        v_car1 = "STD_car_hatch__subcompact_crossover"
        v_car2 = "STD_car_hatch__budget_city_hatchback"
        v_tree = "STD_tree_pack__royal_palm_avenue_pair"

    else:
        # 2: Monsoon Overcast Noon
        mat_asphalt = make_pbr_material("M_Road_WetAsphalt", (0.12, 0.12, 0.14, 1.0), roughness=0.18)
        mat_sidewalk = make_pbr_material("M_Sidewalk_WetStone", (0.52, 0.50, 0.48, 1.0), roughness=0.25)
        mat_curb = make_pbr_material("M_Curb_WetGranite", (0.40, 0.40, 0.42, 1.0), roughness=0.25)
        mat_alley_wall = make_pbr_material("M_Alley_Concrete", (0.68, 0.68, 0.66, 1.0), roughness=0.7)
        mat_sign_box = make_pbr_material("M_Fascia_Black", (0.10, 0.10, 0.12, 1.0), metallic=0.7, roughness=0.3)
        mat_sign_glow = make_pbr_material("M_Fascia_BrandGlow_Cool", (0.90, 0.96, 1.0, 1.0), emission_color=(0.88, 0.95, 1.0, 1.0), emission_strength=12.0)
        sun_color = (0.88, 0.92, 1.0)
        sun_strength = 3.5
        sun_elev, sun_azim = 58.0, 160.0

        v_shop1 = "STD_shopfront__ground_floor_glass_retail_awning"
        v_shop2 = "STD_shopfront__shutter_front_commercial_row"
        v_apt = "STD_apartment_block__suburban_stilt_plus_4"
        v_street = "STD_street_kit__classic_ornamental_lamp_castiron"
        v_car1 = "STD_car_hatch__budget_city_hatchback"
        v_car2 = "STD_car_hatch__modern_compact_electric_hatch"
        v_tree = "STD_tree_pack__tropical_gulmohar_plumeria_cluster"

    mat_lane_paint = make_pbr_material("M_Road_MarkingWhite", (0.90, 0.90, 0.88, 1.0), roughness=0.5)
    mat_chw_pipe = make_pbr_material("M_Pipe_CHW_InsulatedBlue", (0.08, 0.28, 0.78, 1.0), roughness=0.35)
    mat_hw_pipe = make_pbr_material("M_Pipe_HW_InsulatedRed", (0.80, 0.10, 0.10, 1.0), roughness=0.35)

    # ------------------ Urban Streetscape Envelope (26.0m Frontage x 18.0m Depth) ------------------
    # 1. Asphalt Roadway (Y from -10.0 to -2.5, X from -14.0 to +14.0, Z = 0.0)
    create_box_mesh("Roadway_Asphalt", urban_coll, (-14.0, -10.0, -0.20), (14.0, -2.5, 0.0), mat_asphalt)
    # Dashed road centerline markings at Y = -6.5
    for dx in range(-12, 13, 4):
        create_box_mesh(f"Road_Stripe_{dx}", urban_coll, (dx, -6.58, 0.002), (dx+2.0, -6.42, 0.008), mat_lane_paint)

    # 2. Raised Pedestrian Sidewalk & Granite Curb (Y from -2.5 to +1.5, Z = +0.15m)
    create_box_mesh("Sidewalk_Curb_Stone", urban_coll, (-14.0, -2.55, 0.0), (14.0, -2.35, 0.16), mat_curb)
    create_box_mesh("Sidewalk_Promenade", urban_coll, (-14.0, -2.35, -0.10), (14.0, 2.0, 0.15), mat_sidewalk)

    # 3. Building Plot & Side/Rear MEP Service Alley Floor (Y from +1.5 to +9.0, X from -14.0 to +14.0)
    create_box_mesh("Building_Plinth_Pad", urban_coll, (-14.0, 2.0, -0.10), (14.0, 9.5, 0.15), mat_sidewalk)
    # Side Service Alley Privacy Screen / Boundary Wall (East Alley at X = +6.5 to +12.5)
    create_box_mesh("Service_Alley_RearWall", urban_coll, (5.5, 8.2, 0.15), (13.0, 8.45, 3.2), mat_alley_wall)
    create_box_mesh("Service_Alley_EastWall", urban_coll, (12.8, 1.5, 0.15), (13.05, 8.45, 3.2), mat_alley_wall)

    # ------------------ Linked Standard Kit Components ------------------
    coll_shop1 = load_component_collection("shopfront", v_shop1, "Lib_Shopfront_A")
    coll_shop2 = load_component_collection("shopfront", v_shop2, "Lib_Shopfront_B")
    coll_apt = load_component_collection("apartment_block", v_apt, "Lib_ApartmentBlock")
    coll_street = load_component_collection("street_kit", v_street, "Lib_StreetKit")
    coll_car1 = load_component_collection("car_hatch", v_car1, "Lib_CarHatch_A")
    coll_car2 = load_component_collection("car_hatch", v_car2, "Lib_CarHatch_B")
    coll_tree = load_component_collection("tree_pack", v_tree, "Lib_TreePack")
    coll_avitor = load_component_collection("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8TR")
    coll_tank = load_component_collection("hw_tank", "STD_hw_tank__L500", "Lib_HWTank500")
    coll_pad = load_component_collection("equipment_pad", "STD_equipment_pad__yard_pad", "Lib_YardPad")
    coll_split = load_component_collection("split_outdoor", "STD_split_outdoor__1p5tr", "Lib_SplitOutdoor")

    # 1. Ground-Floor High-Street Retail Shopfront Row (Fronting Y = +2.2, spanning X = -9.0 to +5.5)
    instance_collection(buildings_coll, coll_shop1, "Inst_Shopfront_West", (-6.2, 2.2, 0.15), rot_z=0.0)
    instance_collection(buildings_coll, coll_shop2, "Inst_Shopfront_Center", (-0.5, 2.2, 0.15), rot_z=0.0)
    instance_collection(buildings_coll, coll_shop1, "Inst_Shopfront_East", (5.2, 2.2, 0.15), rot_z=0.0)

    # 2. Illuminated Brand-Slot Fascia Signage Band above Ground-Floor Shopfronts (Z: 3.45m to 4.15m)
    create_box_mesh("Brand_Fascia_SignBox", buildings_coll, (-9.2, 1.85, 3.45), (8.0, 2.15, 4.15), mat_sign_box)
    create_box_mesh("Brand_Fascia_LightSlot_1", buildings_coll, (-8.6, 1.82, 3.60), (-3.8, 1.86, 4.00), mat_sign_glow)
    create_box_mesh("Brand_Fascia_LightSlot_2", buildings_coll, (-2.9, 1.82, 3.60), (1.9, 1.86, 4.00), mat_sign_glow)
    create_box_mesh("Brand_Fascia_LightSlot_3", buildings_coll, (2.8, 1.82, 3.60), (7.5, 1.86, 4.00), mat_sign_glow)

    # 3. Mid-Rise Apartment Building Above Retail Podium (Y = +4.8, Z = +4.15m podium / full block)
    instance_collection(buildings_coll, coll_apt, "Inst_Apartment_Block_Main", (-0.6, 5.2, 0.15), rot_z=0.0)

    # 4. Street Lamps, Benches & Pedestrian Bollards along the 25m Sidewalk Promenade (Y = -1.8)
    for idx, sx in enumerate([-8.5, -2.5, 3.5, 9.0]):
        instance_collection(urban_coll, coll_street, f"Inst_StreetKit_{idx+1}", (sx, -1.8, 0.15), rot_z=0.0)

    # 5. Parked Urban Hatchbacks in Roadside Curb Lay-by (Y = -4.2)
    instance_collection(urban_coll, coll_car1, "Inst_Parked_Hatchback_1", (-4.8, -4.1, 0.0), rot_z=math.pi*0.5)
    instance_collection(urban_coll, coll_car2, "Inst_Parked_Hatchback_2", (2.6, -4.1, 0.0), rot_z=math.pi*0.5)

    # 6. Urban Street Trees & Planters (Flanking the promenade at X = -11.2 and +11.2)
    instance_collection(urban_coll, coll_tree, "Inst_StreetTrees_West", (-11.0, -1.2, 0.15), rot_z=0.0)
    instance_collection(urban_coll, coll_tree, "Inst_StreetTrees_East", (11.2, -1.2, 0.15), rot_z=math.pi*0.25)

    # ------------------ Rear/Side Service Alley: Clean AVITOR vs Legacy Split Clutter ------------------
    # Clean Single AVITOR 8 TR Unit + 500L Hot Water Tank on Equipment Pad in East Service Alley (X = 9.2, Y = 5.2)
    instance_collection(mep_coll, coll_pad, "Inst_Pad_AVITOR_Alley", (9.0, 5.2, 0.15), rot_z=0.0)
    instance_collection(mep_coll, coll_avitor, "Inst_AVITOR_8TR_SingleClean", (9.0, 5.2, 0.28), rot_z=-math.pi*0.5)

    instance_collection(mep_coll, coll_pad, "Inst_Pad_HWTank_Alley", (9.0, 6.8, 0.15), rot_z=0.0)
    instance_collection(mep_coll, coll_tank, "Inst_HWTank_500L_Alley", (9.0, 6.8, 0.28), rot_z=0.0)

    # Neat insulated Chilled-Water & Hot-Water Riser Pipes entering building service wall at X = 7.5
    chw_riser_pts = [
        Vector((9.0, 5.2, 1.35)),
        Vector((9.0, 5.2, 2.65)),
        Vector((6.8, 5.2, 2.65)),
        Vector((6.8, 5.2, 6.50))  # Feeds retail + apartment floors cleanly
    ]
    create_pipe("MEP_Alley_CHW_Riser", mep_coll, chw_riser_pts, radius=0.028, mat=mat_chw_pipe)

    hw_riser_pts = [
        Vector((9.0, 6.8, 1.75)),
        Vector((9.0, 6.8, 2.80)),
        Vector((6.8, 6.8, 2.80)),
        Vector((6.8, 6.8, 6.50))
    ]
    create_pipe("MEP_Alley_DHW_Riser", mep_coll, hw_riser_pts, radius=0.022, mat=mat_hw_pipe)

    # Legacy Comparison on Far West Service Wall (X = -10.5): 4x Wall-Hung Split Outdoor Units showing old clutter
    for s_idx, sz in enumerate([1.8, 3.0]):
        for sy_idx, sy in enumerate([3.8, 5.2]):
            instance_collection(
                mep_coll, coll_split,
                f"Inst_Legacy_SplitOutdoor_{s_idx}_{sy_idx}",
                (-9.8, sy, sz), rot_z=-math.pi*0.5
            )

    # ------------------ Street & Shopfront Practical Lighting + Sun ------------------
    for idx, lx in enumerate([-6.2, -0.5, 5.2, 9.2]):
        pl = bpy.data.lights.new(f"Shopfront_WarmGlow_{idx}", "POINT")
        pl.energy = 320.0
        pl.color = (1.0, 0.88, 0.70)
        pl.shadow_soft_size = 0.6
        pl_ob = bpy.data.objects.new(f"Shopfront_WarmGlow_{idx}", pl)
        pl_ob.location = (lx, 0.8, 2.9)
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

    # 1. Cam_Hero_HighStreet: 32mm wide perspective along the 25m retail street frontage & apartment block above
    c1 = create_cam("Cam_Hero_HighStreet", (-11.5, -8.5, 2.10), (0.5, 2.8, 3.20), focal_len=32.0)
    # 2. Cam_Shopfront_Fascia: 40mm pedestrian eye-level view of boutique shopfront, brand-slot signage & street furniture
    c2 = create_cam("Cam_Shopfront_Fascia", (-3.5, -5.8, 1.65), (-0.5, 2.2, 2.10), focal_len=40.0)
    # 3. Cam_Service_Alley_AVITOR: 38mm side service alley view showing the single clean AVITOR 8 TR unit & risers
    c3 = create_cam("Cam_Service_Alley_AVITOR", (11.8, -0.5, 1.75), (8.5, 5.5, 1.50), focal_len=38.0)
    # 4. Cam_Street_Level_Car: 45mm low street-level framing past parked hatchback & bollards toward retail entrance
    c4 = create_cam("Cam_Street_Level_Car", (6.8, -5.2, 1.35), (-2.5, -1.5, 1.60), focal_len=45.0)
    # 5. Cam_Aerial_Overview: 50mm elevated urban overview of the entire 25m mixed-use block & MEP alley
    c5 = create_cam("Cam_Aerial_Overview", (15.5, -14.5, 11.5), (0.5, 2.5, 2.8), focal_len=50.0)

    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_street_shopfront_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_HighStreet", "Cam_Shopfront_Fascia", "Cam_Service_Alley_AVITOR"]

    sc.render.resolution_x = 720
    sc.render.resolution_y = 720

    print("=== Rendering 3:1 Contact Sheet for set_street_shopfront ===")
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
    print("Building set_street_shopfront scene...")
    sc = build_street_shopfront_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_street_shopfront.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_street_shopfront.glb")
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

    spec_content = f"""# Asset Specification: `set_street_shopfront` (Indian Urban High-Street Exterior Set)

- **Asset ID:** `set_street_shopfront` (#113)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Mixed-Use Urban High-Street Exterior)
- **Street Frontage & Footprint:** ~28.0 m x 19.5 m urban plot (~25 m active retail frontage)
- **Output Files:**
  - `set_street_shopfront.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_street_shopfront.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances)

---

## Urban Streetscape & Mixed-Use Architecture
1. **Ground-Floor Retail Shopfront Row (`shopfront`):**
   - 3 contiguous retail modules (`STD_shopfront__contemporary_boutique_facade` & `STD_shopfront__ground_floor_glass_retail_awning`) spanning the ground-level commercial podium.
   - Continuous illuminated brand-slot fascia signage band (`Brand_Fascia_SignBox` + 3 backlit LED brand slots) at Z = 3.45–4.15 m for customizable client/retail branding.
2. **Mid-Rise Apartment Building Above (`apartment_block`):**
   - 4-storey Indian urban residential/mixed-use upper structure (`STD_apartment_block__indian_midrise_4floor_balconies`) rising above the retail podium with recessed balconies.
3. **Pedestrian Promenade, Street Furniture & Parked Cars (`street_kit`, `car_hatch`, `tree_pack`):**
   - Raised granite-curbed pedestrian sidewalk with 4x street furniture modules (`STD_street_kit__modern_led_streetlamp_bench_bollards`).
   - 2x parked urban hatchbacks (`STD_car_hatch__modern_compact_electric_hatch` & `STD_car_hatch__subcompact_crossover`) along the asphalt roadway.
   - Flanking tropical Gulmohar/Plumeria street tree clusters (`STD_tree_pack__tropical_gulmohar_plumeria_cluster`).
4. **Side/Rear MEP Service Alley (Single Clean AVITOR vs Split AC Clutter):**
   - East service alley features a single consolidated `avitor` 8 TR unit + `hw_tank` 500 L cylinder on concrete `equipment_pad__yard_pad` with neat insulated chilled-water and hot-water risers serving both retail and upper apartments.
   - West side wall includes 4x wall-hung legacy `split_outdoor__1p5tr` condenser units for direct visual comparison of facade de-cluttering.

---

## 3 Production Variants
1. `sunlit_highstreet_morning` (Variant 0):
   - 5200K morning sunlight, terracotta sidewalk pavers, contemporary boutique glass shopfronts, modern LED streetlamps.
2. `golden_hour_evening_shopping` (Variant 1):
   - Warm 2800K golden-hour sun + glowing illuminated brand-slot fascia signage, basalt pavers, urban smart poles.
3. `monsoon_overcast_noon` (Variant 2):
   - Wet-look low-roughness asphalt and granite curbs, shutter/awning retail frontage mix, cast-iron ornamental streetlamps.

---

## 5 Named Production Cameras
- `Cam_Hero_HighStreet`: 32mm wide perspective along the 25m retail street frontage, parked hatchbacks, and apartment building above.
- `Cam_Shopfront_Fascia`: 40mm pedestrian eye-level framing of the boutique shopfront, illuminated brand-slot fascia, and street furniture.
- `Cam_Service_Alley_AVITOR`: 38mm side service alley view highlighting the single clean AVITOR 8 TR unit and insulated vertical risers.
- `Cam_Street_Level_Car`: 45mm low street-level framing past the parked hatchback and bollards toward the retail entrance.
- `Cam_Aerial_Overview`: 50mm elevated urban overview of the mixed-use block, streetscape, and MEP service alley.
"""
    spec_path = os.path.join(OUT_DIR, "SPEC.md")
    with open(spec_path, "w") as f:
        f.write(spec_content)
    print(f"Wrote {spec_path}")
    print(f"=== set_street_shopfront Build Completed in {time.time() - t0:.2f} s ===")

if __name__ == "__main__":
    main()
