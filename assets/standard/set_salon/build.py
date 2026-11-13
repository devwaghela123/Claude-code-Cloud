"""set_salon: Production Ready-Set for Film 02 (Full-Service Salon & Spa ~1,650 sq ft / 154 m²)

Built from the standard kit by linking / collection instancing per TIER5_BRIEF.md:
- AVITOR 5 TR heat pump unit (assets/standard/avitor)
- 300L hot-water storage tank (assets/standard/hw_tank)
- 4-way ceiling cassettes (assets/standard/cassette_4way)
- Styling stations & chairs (assets/standard/styling_station, styling_chair)
- Backwash shampoo units (assets/standard/backwash_unit)
- Pedicure chairs & manicure table (assets/standard/pedicure_chair, manicure_table)
- Reception desk & retail shelving (assets/standard/reception_desk, retail_shelf)
- Hood dryers (assets/standard/hood_dryer)
- Routed MEP piping (Hot water loop, chilled water loop, condensate drain)

Variants:
0: scandinavian_minimalist_day (Travertine 800x800, ash timber slats, chalk white walls, 5200K daylight)
1: industrial_luxury_evening (Polished charcoal concrete, smoked walnut, blackened steel, 2700K evening track lighting)
2: mediterranean_terrazzo_noon (Venetian micro-terrazzo, terracotta limewash, bleached oak, warm noon sunlight)

Cameras:
- Cam_Hero_Reception (35mm wide entrance view)
- Cam_Eye_Styling_Floor (50mm perspective down styling aisle)
- Cam_Wash_Zone (50mm intimate framing of backwash shampoo area)
- Cam_Plant_MEP (40mm view of AVITOR 5 TR unit & 300L tank in utility room)
- Cam_Cutaway_Xray (55mm cutaway perspective showing ceiling cassettes & pipe routing)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_salon")

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.42, 0.55, 0.78, 1.0)   # daylight sky (yard + shopfront views)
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

def load_component_collection(asset_name, root_empty_name, target_collection_name, blend_path=None):
    """Load objects under root_empty_name from asset_name.blend into a hidden library collection for instancing."""
    blend_path = blend_path or os.path.join(STANDARD_DIR, asset_name, f"{asset_name}.blend")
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
        # Fallback: check case-insensitive or partial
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
    bpy.context.scene.collection.children.link(lib_coll)
    # FIX (12 Nov): collection.hide_render also hides every INSTANCE of the collection, which left the set empty.
    # Exclude the library collection from the view layer instead (instances still render), and offset the instance
    # origin to the asset root so variants built at an x-offset in their source file land where they're placed.
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection is lib_coll:
            lc.exclude = True
    # FIX (12 Nov, v2): pivot on the variant root's real position. Freshly loaded objects are not evaluated, so
    # root.matrix_world reads (0,0,0); variant files lay roots out side by side (sofa root at x = 7.0, backwash at
    # 1.3), which put instances metres from where they were placed and rotated them about the wrong point.
    # Roots are unparented, so matrix_basis is their true placement.
    lib_coll.instance_offset = target_root.matrix_basis.translation.copy()

    for ob in descendants:
        lib_coll.objects.link(ob)

    # Clean up non-descendants loaded from library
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

def _fillet(points, r=0.15, n=6):
    """Real bends: replace each corner with an arc (bend radius r)."""
    pts = [Vector(p) for p in points]
    if len(pts) < 3: return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        d1 = (b - a); d2 = (c - b)
        l1, l2 = d1.length, d2.length
        if l1 < 1e-6 or l2 < 1e-6: continue
        d1.normalize(); d2.normalize()
        if abs(d1.dot(d2)) > 0.999: out.append(b); continue
        rr = min(r, l1 * 0.45, l2 * 0.45)
        p0, p2 = b - d1 * rr, b + d2 * rr
        for k in range(n + 1):  # quadratic Bezier through the corner
            t = k / n
            out.append(p0 * (1 - t) ** 2 + b * 2 * (1 - t) * t + p2 * t * t)
    out.append(pts[-1])
    return out

def create_pipe(name, coll, points, radius, mat):
    points = _fillet(points, r=max(0.10, radius * 5))
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segments = 12
    ring_prev = []
    for i, pt in enumerate(points):
        # Tangent vector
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

def xray_mode(on=True):
    """Cut the false ceiling away so the pipes above it read (use with Cam_Cutaway_Xray)."""
    for ob in bpy.context.scene.objects:
        if ob.name.startswith(("False_Ceiling", "Ceiling_Light_")):
            ob.hide_render = on

def build_salon_scene(variant_idx=0):
    clear_scene()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 32
    sc.cycles.max_bounces = 4
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_x = 720
    sc.render.resolution_y = 720
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"

    root_coll = bpy.data.collections.new("SET_Salon")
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
        # 0: Scandinavian Minimalist Day
        mat_floor = make_pbr_material("M_Floor_Terrazzo_Warm", (0.40, 0.36, 0.31, 1.0), roughness=0.32)
        mat_wall = make_pbr_material("M_Wall_Greige", (0.34, 0.30, 0.26, 1.0), roughness=0.85)
        mat_slats = make_pbr_material("M_Wood_Walnut", (0.17, 0.10, 0.06, 1.0), roughness=0.45)
        mat_glass = make_pbr_material("M_Glass_Shopfront", (0.95, 0.98, 1.0, 1.0), roughness=0.05, transmission=0.92)
        mat_mullion = make_pbr_material("M_Alum_Champagne", (0.72, 0.68, 0.60, 1.0), metallic=0.7, roughness=0.3)
        mat_ceiling = make_pbr_material("M_Ceiling_Acoustic", (0.50, 0.49, 0.47, 1.0), roughness=0.9)
        sun_color = (1.0, 0.95, 0.88)
        sun_strength = 4.2
        sun_elev, sun_azim = 42.0, 140.0
        cove_light_color = (1.0, 0.92, 0.80, 1.0)
        cove_strength = 200.0

        v_station = "STD_styling_station__minimalist"
        v_chair = "STD_styling_chair__modern"
        v_backwash = "STD_backwash_unit__scandinavian"
        v_pedicure = "STD_pedicure_chair__minimalist_plinth"
        v_manicure = "STD_manicure_table__nordic_wood"
        v_reception = "STD_reception_desk__fluted_timber"
        v_shelf = "STD_retail_shelf__minimalist_brass"
        v_dryer = "STD_hood_dryer__modern_infrared"

    elif variant_idx == 1:
        # 1: Industrial Luxury Evening
        mat_floor = make_pbr_material("M_Floor_PolishedConcrete", (0.28, 0.28, 0.28, 1.0), roughness=0.25)
        mat_wall = make_pbr_material("M_Wall_Microcement", (0.35, 0.35, 0.34, 1.0), roughness=0.75)
        mat_slats = make_pbr_material("M_Wood_SmokedWalnut", (0.22, 0.16, 0.12, 1.0), roughness=0.4)
        mat_glass = make_pbr_material("M_Glass_Fluted", (0.85, 0.88, 0.9, 1.0), roughness=0.15, transmission=0.88)
        mat_mullion = make_pbr_material("M_Steel_Blackened", (0.12, 0.12, 0.12, 1.0), metallic=0.8, roughness=0.45)
        mat_ceiling = make_pbr_material("M_Ceiling_Charcoal", (0.20, 0.20, 0.21, 1.0), roughness=0.8)
        sun_color = (0.55, 0.65, 0.95) # Blue hour ambient
        sun_strength = 0.8
        sun_elev, sun_azim = 8.0, 195.0
        cove_light_color = (1.0, 0.82, 0.60, 1.0) # Warm 2700K practicals
        cove_strength = 450.0

        v_station = "STD_styling_station__industrial"
        v_chair = "STD_styling_chair__classic"
        v_backwash = "STD_backwash_unit__professional"
        v_pedicure = "STD_pedicure_chair__modern_bench"
        v_manicure = "STD_manicure_table__professional_vented"
        v_reception = "STD_reception_desk__minimal_concrete"
        v_shelf = "STD_retail_shelf__industrial_steel"
        v_dryer = "STD_hood_dryer__wall_mounted"

    else:
        # 2: Mediterranean Terrazzo Noon
        mat_floor = make_pbr_material("M_Floor_Terrazzo", (0.78, 0.74, 0.68, 1.0), roughness=0.3)
        mat_wall = make_pbr_material("M_Wall_TerracottaLime", (0.76, 0.52, 0.42, 1.0), roughness=0.9)
        mat_slats = make_pbr_material("M_Wood_BleachedOak", (0.68, 0.58, 0.44, 1.0), roughness=0.5)
        mat_glass = make_pbr_material("M_Glass_Clear", (0.98, 0.98, 0.98, 1.0), roughness=0.04, transmission=0.95)
        mat_mullion = make_pbr_material("M_Bronze_Architectural", (0.52, 0.44, 0.32, 1.0), metallic=0.6, roughness=0.35)
        mat_ceiling = make_pbr_material("M_Ceiling_Cream", (0.85, 0.82, 0.78, 1.0), roughness=0.88)
        sun_color = (1.0, 0.98, 0.92)
        sun_strength = 5.5
        sun_elev, sun_azim = 68.0, 160.0
        cove_light_color = (1.0, 0.90, 0.75, 1.0)
        cove_strength = 280.0

        v_station = "STD_styling_station__modern_luxury"
        v_chair = "STD_styling_chair__premium"
        v_backwash = "STD_backwash_unit__motorized_spa"
        v_pedicure = "STD_pedicure_chair__luxury_whirlpool"
        v_manicure = "STD_manicure_table__double_station"
        v_reception = "STD_reception_desk__calacatta_monolith"
        v_shelf = "STD_retail_shelf__luxury_backlit"
        v_dryer = "STD_hood_dryer__classic_bonnet"

    # Shared MEP Materials
    mat_hot_pipe = make_pbr_material("M_Pipe_HotWater_Red", (0.85, 0.04, 0.03, 1.0), roughness=0.35)
    mat_cold_pipe = make_pbr_material("M_Pipe_ColdWater_Blue", (0.03, 0.20, 1.0, 1.0), roughness=0.35)   # saturated, reads on a phone
    mat_drain_pipe = make_pbr_material("M_Pipe_Drain_Grey", (0.60, 0.60, 0.62, 1.0), roughness=0.5)
    mat_metal_brass = make_pbr_material("M_Metal_Brass", (0.85, 0.70, 0.30, 1.0), metallic=0.9, roughness=0.25)
    mat_light_panel = make_pbr_material("M_Light_LED_Panel", (1.0, 1.0, 1.0, 1.0), emission_color=(1.0, 0.96, 0.90, 1.0), emission_strength=3.0)

    # ------------------ Architectural Envelope (14m x 11m x 3.4m) ------------------
    # Floor slab (Z: -0.15 to 0.0)
    create_box_mesh("Floor_Slab", arch_coll, (-7.0, -5.5, -0.15), (7.0, 5.5, 0.0), mat_floor)
    # Concrete structural ceiling soffit (Z: 3.40 to 3.55)
    create_box_mesh("Structural_Soffit", arch_coll, (-7.0, -5.5, 3.40), (7.0, 5.5, 3.55), mat_ceiling)

    # Exterior Walls (Thickness 0.20m)
    # North Wall (Rear): Y = +5.5 to +5.7
    create_box_mesh("Wall_North", arch_coll, (-7.0, 5.5, 0.0), (7.0, 5.7, 3.4), mat_wall)
    # West Wall (Left): X = -7.2 to -7.0
    create_box_mesh("Wall_West", arch_coll, (-7.2, -5.5, 0.0), (-7.0, 5.5, 3.4), mat_wall)
    # East Wall (Right): X = +7.0 to +7.2
    create_box_mesh("Wall_East", arch_coll, (7.0, -5.5, 0.0), (7.2, 5.5, 3.4), mat_wall)
    # South Wall (Front Shopfront Entrance): X: -7.0 to -4.0 solid; X: -4.0 to +7.0 full glazed
    create_box_mesh("Wall_South_Solid", arch_coll, (-7.0, -5.7, 0.0), (-4.0, -5.5, 3.4), mat_wall)
    # Shopfront Glass & Mullions
    create_box_mesh("Shopfront_Glass", arch_coll, (-4.0, -5.55, 0.0), (7.0, -5.53, 3.2), mat_glass)
    # Horizontal & vertical mullions
    for mx in [-4.0, -1.5, 1.0, 3.5, 7.0]:
        create_box_mesh(f"Mullion_V_{mx}", arch_coll, (mx-0.03, -5.58, 0.0), (mx+0.03, -5.50, 3.25), mat_mullion)
    create_box_mesh("Mullion_H_Transom", arch_coll, (-4.0, -5.58, 2.4), (7.0, -5.50, 2.46), mat_mullion)
    create_box_mesh("Mullion_H_Sill", arch_coll, (-4.0, -5.58, 0.0), (7.0, -5.50, 0.06), mat_mullion)
    create_box_mesh("Mullion_H_Head", arch_coll, (-4.0, -5.58, 3.20), (7.0, -5.50, 3.26), mat_mullion)

    # ------------------ Internal Partition Walls ------------------
    # MEP Utility Room (NW corner: X from -7.0 to -2.5, Y from +1.5 to +5.5)
    create_box_mesh("Wall_MEP_South", arch_coll, (-7.0, 1.5, 0.0), (-3.5, 1.62, 3.4), mat_wall)
    # Service door opening X: -3.5 to -2.5, with door frame
    create_box_mesh("Wall_MEP_DoorLintel", arch_coll, (-3.5, 1.5, 2.15), (-2.5, 1.62, 3.4), mat_wall)
    create_box_mesh("Door_MEP_Service", arch_coll, (-3.45, 1.52, 0.0), (-2.55, 1.60, 2.12), mat_mullion)
    create_box_mesh("Wall_MEP_East", arch_coll, (-2.62, 1.62, 0.0), (-2.5, 5.5, 3.4), mat_wall)

    # Hair Wash Zone Privacy Louvred Wall (NE: Y = +1.5, X from +2.0 to +7.0)
    # Timber slat vertical acoustic screen
    num_slats = 26
    for s in range(num_slats):
        sx = 2.0 + s * (5.0 / (num_slats - 1))
        create_box_mesh(f"Acoustic_Slat_{s}", arch_coll, (sx-0.02, 1.48, 0.0), (sx+0.02, 1.54, 2.80), mat_slats)
    create_box_mesh("Slat_Base_Rail", arch_coll, (1.95, 1.46, 0.0), (7.05, 1.56, 0.05), mat_mullion)
    create_box_mesh("Slat_Top_Rail", arch_coll, (1.95, 1.46, 2.78), (7.05, 1.56, 2.83), mat_mullion)

    # Nail & Pedicure Spa Raised Timber Plinth (150mm H)
    create_box_mesh("Plinth_Pedicure", arch_coll, (-2.3, 3.0, 0.0), (1.6, 5.3, 0.15), mat_slats)

    # ------------------ False Ceiling & Lighting ------------------
    # Suspended false ceiling grid at Z = 2.80m with perimeter gap of 0.15m for cove light
    create_box_mesh("False_Ceiling_Main", arch_coll, (-6.8, -5.3, 2.80), (6.8, 5.3, 2.84), mat_ceiling)
    # Perimeter cove LED strip
    create_box_mesh("Cove_Light_North", lights_coll, (-6.7, 5.35, 2.83), (6.7, 5.37, 2.85), mat_light_panel)
    create_box_mesh("Cove_Light_South", lights_coll, (-6.7, -5.37, 2.83), (6.7, -5.35, 2.85), mat_light_panel)

    mat_light_panel.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.2   # coves: practicals, low

    # ------------------ Linked Standard Kit Components ------------------
    # Load required library collections
    coll_station = load_component_collection("styling_station", v_station, "Lib_StylingStation")
    coll_chair = load_component_collection("styling_chair", v_chair, "Lib_StylingChair")
    coll_island = load_component_collection("styling_station", "STD_styling_station__industrial", "Lib_StylingIsland")
    coll_backwash = load_component_collection("backwash_unit", v_backwash, "Lib_BackwashUnit")
    coll_pedicure = load_component_collection("pedicure_chair", v_pedicure, "Lib_PedicureChair")
    coll_manicure = load_component_collection("manicure_table", v_manicure, "Lib_ManicureTable")
    coll_reception = load_component_collection("reception_desk", v_reception, "Lib_ReceptionDesk")
    coll_shelf = load_component_collection("retail_shelf", v_shelf, "Lib_RetailShelf")
    coll_dryer = load_component_collection("hood_dryer", v_dryer, "Lib_HoodDryer")

    # MEP equipment collections

    # Instance Reception Zone
    instance_collection(furniture_coll, coll_reception, "Inst_ReceptionDesk", (-4.6, -3.8, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_shelf, "Inst_RetailShelf_1", (-6.78, -2.5, 0.0), rot_z=math.pi*0.5)
    instance_collection(furniture_coll, coll_shelf, "Inst_RetailShelf_2", (-6.78, -1.0, 0.0), rot_z=math.pi*0.5)

    # Instance Styling Floor (6 stations + 6 chairs)
    # East perimeter wall (3 stations facing West, rot_z = math.pi)
    east_y_locs = [-3.8, -1.4, 1.0]
    for idx, ey in enumerate(east_y_locs):
        instance_collection(furniture_coll, coll_station, f"Inst_Station_East_{idx+1}", (6.9, ey, 0.0), rot_z=-math.pi*0.5)
        instance_collection(furniture_coll, coll_chair, f"Inst_Chair_East_{idx+1}", (5.9, ey, 0.0), rot_z=math.pi*0.5)

    # Central Island (3 stations facing East, rot_z = 0)
    island_y_locs = [-3.8, -1.4, 1.0]
    for idx, iy in enumerate(island_y_locs):
        # v2.1 (13 Nov): the island is DOUBLE-SIDED (industrial variant: twin mirrors, finished both sides) with a chair on
        # each side. The minimalist variant is wall-only (origin at its back plane, blank back): TECHNICALS section 3.
        instance_collection(furniture_coll, coll_island, f"Inst_Station_Island_{idx+1}", (1.8, iy, 0.0), rot_z=math.pi*0.5)
        instance_collection(furniture_coll, coll_chair, f"Inst_Chair_Island_{idx+1}", (2.8, iy, 0.0), rot_z=-math.pi*0.5)
        instance_collection(furniture_coll, coll_chair, f"Inst_Chair_IslandW_{idx+1}", (0.8, iy, 0.0), rot_z=math.pi*0.5)

    # Instance Hair Wash Zone (3 backwash units facing South)
    backwash_x_locs = [3.0, 4.8, 6.6]
    for idx, bx in enumerate(backwash_x_locs):
        instance_collection(furniture_coll, coll_backwash, f"Inst_Backwash_{idx+1}", (bx, 4.8, 0.0), rot_z=0.0)

    # Hood Dryers in Wash Zone
    # dryers sit in the colour corner by the west island chairs, out of the door and wash sightlines
    instance_collection(furniture_coll, coll_dryer, "Inst_HoodDryer_1", (-0.55, -4.75, 0.0), rot_z=0.0)
    instance_collection(furniture_coll, coll_dryer, "Inst_HoodDryer_2", (0.35, -4.75, 0.0), rot_z=0.0)

    # Instance Nail & Pedicure Spa
    instance_collection(furniture_coll, coll_pedicure, "Inst_Pedicure_1", (-1.2, 4.4, 0.15), rot_z=0.0)
    instance_collection(furniture_coll, coll_pedicure, "Inst_Pedicure_2", (0.5, 4.4, 0.15), rot_z=0.0)
    instance_collection(furniture_coll, coll_manicure, "Inst_ManicureTable", (-0.3, 2.2, 0.0), rot_z=0.0)

    # ------------------ v2 (12 Nov): 2 x 8 TR AVITORs, plant tank, 9 cassettes, pipes, rule-5b light, fill
    import importlib.util
    spec = importlib.util.spec_from_file_location("salon_v2", os.path.join(OUT_DIR, "salon_v2.py"))
    V2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(V2)
    B = sys.modules[__name__]
    mats = dict(yard=make_pbr_material("M_Yard_Concrete", (0.42, 0.41, 0.39, 1.0), roughness=0.9), wall=mat_wall,
                green=make_pbr_material("M_Tile_DeepGreen", (0.03, 0.16, 0.10, 1.0), roughness=0.25),
                steel=make_pbr_material("M_Steel_Support", (0.30, 0.30, 0.31, 1.0), metallic=0.8, roughness=0.45),
                terracotta=make_pbr_material("M_Plaster_Terracotta", (0.42, 0.16, 0.08, 1.0), roughness=0.85),
                blue=mat_cold_pipe, red=mat_hot_pipe, drain=mat_drain_pipe,
                trim=make_pbr_material("M_Downlight_Trim", (0.05, 0.05, 0.05, 1.0), metallic=0.6, roughness=0.35),
                glow=make_pbr_material("M_Downlight_Lens", (1, 1, 1, 1), emission_color=(1.0, 0.80, 0.60, 1.0), emission_strength=25.0))
    V2.build_mep(B, mep_coll, arch_coll, mats)
    kicker = V2.rig_light_interior_day(sc, lights_coll, arch_coll, mats,
                                       os.path.join(STANDARD_DIR, "..", "library", "polyhaven", "hdri", "kloofendal_48d_partly_cloudy_puresky_2k.hdr"))
    V2.fill(B, sc, furniture_coll, lights_coll)
    sc.view_settings.look = "AgX - High Contrast"
    sc.view_settings.use_curve_mapping = True               # the film's one grade: a slight black point, real blacks
    sc.view_settings.curve_mapping.black_level = (0.010, 0.010, 0.010)
    sc.view_settings.curve_mapping.update()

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

    # eye level 1.45-1.6 m, 35 mm (rule 3); nothing between the lens and the subject
    c1 = create_cam("Cam_Hero_Reception", (-0.4, -4.95, 1.55), (-5.2, -1.9, 1.05), focal_len=35.0)
    c2 = create_cam("Cam_Eye_Styling_Floor", (3.6, -4.7, 1.50), (6.2, 0.4, 1.10), focal_len=35.0)
    c3 = create_cam("Cam_Wash_Zone", (2.25, 1.75, 1.45), (5.0, 5.0, 0.80), focal_len=35.0)
    c4 = create_cam("Cam_Plant_MEP", (2.6, 10.55, 1.65), (-3.6, 7.0, 0.95), focal_len=35.0)
    c5 = create_cam("Cam_Cutaway_Xray", (-6.5, -5.2, 1.65), (2.0, 1.5, 2.95), focal_len=35.0)
    # one frame per camera (markers bind them) so a batch renderer can do all five; frame 5 = x-ray
    for f, c in enumerate((c1, c2, c3, c4, c5), 1):
        m = sc.timeline_markers.new(c.name, frame=f); m.camera = c
    sc.frame_start, sc.frame_end = 1, 5
    for ob in sc.objects:
        if ob.name.startswith(("False_Ceiling", "Ceiling_Light_")):
            for f, h in ((1, False), (4, False), (5, True)):
                ob.hide_render = h; ob.keyframe_insert("hide_render", frame=f)
    for f, e in ((1, 0.0), (4, 0.0), (5, 420.0)):          # pipe kicker only in the x-ray (light-linked to the pipes)
        kicker.data.energy = e; kicker.data.keyframe_insert("energy", frame=f)
    kicker.light_linking.receiver_collection = mep_coll
    for ob in sc.objects:                                   # x-ray: the pendant hides, room light drops to 50%
        if ob.name.startswith(("Inst_Pendant", "Pendant_")):
            for f, h in ((1, False), (4, False), (5, True)):
                ob.hide_render = h; ob.keyframe_insert("hide_render", frame=f)
        if ob.type == "LIGHT" and ob.name.startswith(("Downlight_", "Film_Fill")):
            e = ob.data.energy
            for f, k in ((1, 1.0), (4, 1.0), (5, 0.5)):
                ob.data.energy = e * k; ob.data.keyframe_insert("energy", frame=f)
            ob.data.energy = e
    for f, ev in ((1, 0.25), (2, -0.15), (3, -0.5), (4, -1.45), (5, -0.45)):   # exposure per camera, as a DP would set it
        sc.view_settings.exposure = ev; sc.view_settings.keyframe_insert("exposure", frame=f)
    sc.frame_set(1)
    # Set default camera
    sc.camera = c1
    return sc

def render_proof_contact_sheet():
    sc = bpy.context.scene
    sc.render.resolution_x = 960
    sc.render.resolution_y = 540
    temp_dir = "/tmp/set_salon_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Reception", "Cam_Eye_Styling_Floor", "Cam_Wash_Zone", "Cam_Plant_MEP", "Cam_Cutaway_Xray"]

    print("=== Rendering 3:1 Contact Sheet for set_salon ===")
    start_time = time.time()
    for idx, cname in enumerate(cam_names):
        cam_ob = bpy.data.objects.get(cname)
        if not cam_ob:
            continue
        sc.frame_set(idx + 1)   # markers + keyframes set camera, x-ray and the pipe kicker
        sc.camera = cam_ob
        out_png = os.path.join(temp_dir, f"view_{idx}.png")
        sc.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        rendered_images.append(out_png)

    total_time = time.time() - start_time
    print(f"Rendered {len(rendered_images)} views in {total_time:.2f} s ({total_time/len(rendered_images):.2f} s/view)")

    # Composite into 2160x720 3:1 contact sheet via ffmpeg
    xray_mode(False)
    if len(rendered_images) == 5:   # 3 + 2 grid: reception · styling floor · wash / AVITOR yard · ceiling x-ray
        proof_path = os.path.join(OUT_DIR, "proof.jpg")
        ins = sum([["-i", t] for t in rendered_images], [])
        fc = ("[0][1][2]hstack=inputs=3[top];[3][4]hstack=inputs=2,scale=2880:-1[bot0];"
              "[bot0]pad=2880:ih:(ow-iw)/2:0:white[bot];[top][bot]vstack=inputs=2")
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-q:v", "3", proof_path], check=True)
        print(f"Saved contact sheet to {proof_path} ({os.path.getsize(proof_path)} bytes)")

    return total_time

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    sc = build_salon_scene(variant_idx=0)
    import importlib.util
    spec = importlib.util.spec_from_file_location("salon_v2", os.path.join(OUT_DIR, "salon_v2.py"))
    V2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(V2)
    issues = V2.layout_check(sc) + V2.semantic_check(sc)
    if issues and os.environ.get("ALLOW_ISSUES") != "1":
        raise SystemExit("layout check failed: fix the set before rendering")
    if os.environ.get("SET_RES"):            # e.g. "1280x720" for proofs / film frames
        sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ["SET_RES"].split("x"))
        sc.render.resolution_percentage = 100
    bpy.ops.file.pack_all()
    out = os.environ.get("SET_BLEND", os.path.join(OUT_DIR, "set_salon.blend"))
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print(f"Saved {out} ({os.path.getsize(out) / 1e6:.1f} MB)")
    if os.environ.get("RENDER") == "local":
        render_proof_contact_sheet()

if __name__ == "__main__":
    main()

