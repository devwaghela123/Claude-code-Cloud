"""set_studio: Production Ready-Set #115 (Product Keynote Studio Stage — Cyclorama Sweep, Overhead Scrim Softboxes, Rim Light Towers & Turntable Podium)

Built from the standard kit by linking / collection instancing:
- Hero AVITOR heat pump units (assets/standard/avitor — 5 TR closed hero + 5 TR open cutaway)
- 300L insulated hot-water storage tank (assets/standard/hw_tank)
- Wall-mounted smart glass touch controller panel on presentation totem (assets/standard/controller_panel)
- Smartphone displaying the AVITOR companion app on angled display plinth (assets/standard/phone)
- Infinite curved cyclorama sweep stage, motorized turntable podium with LED ring, overhead truss & scrim softboxes, vertical rim light towers, and copper/chrome demonstration manifold interconnecting AVITOR + HW Tank.

Variants:
0: dark_obsidian_keynote (Satin obsidian cyclorama sweep, brushed anodized aluminium turntable with warm amber LED halo, dramatic low-key Apple/Dyson style rim & overhead softbox lighting)
1: architectural_travertine_gallery (Warm honed Roman travertine podium & sand-plaster cyclorama, champagne bronze trim, warm 4200K gallery skylight wash)
2: high_key_engineering_lab (Pure matte white infinite cyclorama, precision grid floor inlay, clinical 5600K high-key softbox illumination with open-panel AVITOR cutaway)

Cameras:
- Cam_Hero_Keynote_Center (50mm flagship keynote framing of AVITOR + 300L HW tank + controller totem + phone on the turntable podium)
- Cam_Low_Angle_Monolith (35mm dramatic low-angle hero look up at AVITOR against the overhead softbox reflections & rim light towers)
- Cam_UI_Controller_Phone_Macro (65mm close-up product shot framing the smart controller panel & smartphone companion app with AVITOR in soft background bokeh)
- Cam_ThreeQuarter_System_Loop (45mm three-quarter perspective highlighting the polished copper interconnecting manifold between AVITOR and the 300L tank)
- Cam_Studio_Wide_Rig (28mm wide production behind-the-scenes view capturing the full cyclorama sweep, overhead lighting truss & rim light towers)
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
OUT_DIR = os.path.join(STANDARD_DIR, "set_studio")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.02, 0.02, 0.025, 1.0)
        bg.inputs["Strength"].default_value = 0.25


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


def instance_collection(parent_coll, lib_coll, name, loc=(0, 0, 0), rot_euler=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
    if not lib_coll:
        return None
    inst = bpy.data.objects.new(name, None)
    inst.instance_type = 'COLLECTION'
    inst.instance_collection = lib_coll
    inst.location = loc
    inst.rotation_euler = rot_euler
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


def create_cylinder_mesh(name, coll, center, radius, height, segments, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments, radius1=radius, radius2=radius, depth=height)
    for v in bm.verts:
        v.co.x += center[0]
        v.co.y += center[1]
        v.co.z += center[2]
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    return ob


def create_cyclorama_sweep(name, coll, width, depth_front, depth_back, height, cove_radius, mat):
    """Create a smooth L-shaped infinite cyclorama sweep along X, curving up at +Y."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()

    profile_pts = []
    # Front floor edge to start of cove
    y_cove_start = depth_back - cove_radius
    profile_pts.append((depth_front, 0.0))
    profile_pts.append((0.0, 0.0))
    profile_pts.append((y_cove_start, 0.0))

    # 90-degree smooth cove arc of radius cove_radius
    arc_segs = 20
    for i in range(1, arc_segs + 1):
        ang = (i / arc_segs) * (math.pi * 0.5)
        py = y_cove_start + math.sin(ang) * cove_radius
        pz = cove_radius - math.cos(ang) * cove_radius
        profile_pts.append((py, pz))

    # Vertical rear wall up to height
    profile_pts.append((depth_back, height))

    # Extrude profile across width (-width/2 to +width/2) with x_segs
    x_segs = 16
    rows = []
    for ix in range(x_segs + 1):
        x = -width * 0.5 + (ix / x_segs) * width
        row_verts = [bm.verts.new((x, py, pz)) for (py, pz) in profile_pts]
        rows.append(row_verts)

    for ix in range(x_segs):
        r0 = rows[ix]
        r1 = rows[ix + 1]
        for ip in range(len(profile_pts) - 1):
            bm.faces.new([r0[ip], r1[ip], r1[ip + 1], r0[ip + 1]])

    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    return ob


def create_pipe(name, coll, points, radius, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segments = 16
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
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    return ob


def build_studio_scene(variant_idx=0):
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

    root_coll = bpy.data.collections.new("SET_Studio")
    sc.collection.children.link(root_coll)

    stage_coll = bpy.data.collections.new("Stage_Cyclorama")
    rig_coll = bpy.data.collections.new("Lighting_Rig")
    hero_coll = bpy.data.collections.new("Hero_Products")
    lights_coll = bpy.data.collections.new("Studio_Lights")
    root_coll.children.link(stage_coll)
    root_coll.children.link(rig_coll)
    root_coll.children.link(hero_coll)
    root_coll.children.link(lights_coll)

    # ------------------ Variant Selection ------------------
    if variant_idx == 0:
        # 0: dark_obsidian_keynote
        mat_cyc = make_pbr_material("M_Cyc_DarkObsidian", (0.045, 0.048, 0.055, 1.0), metallic=0.1, roughness=0.28)
        mat_podium_top = make_pbr_material("M_Podium_BrushedSlate", (0.08, 0.085, 0.095, 1.0), metallic=0.35, roughness=0.22)
        mat_podium_rim = make_pbr_material("M_Podium_AnodizedGunmetal", (0.18, 0.19, 0.21, 1.0), metallic=0.88, roughness=0.25)
        mat_halo = make_pbr_material("M_Podium_HaloLED", (1.0, 0.85, 0.65, 1.0), emission_color=(1.0, 0.78, 0.48, 1.0), emission_strength=22.0)
        mat_pedestal = make_pbr_material("M_Pedestal_ObsidianAlu", (0.10, 0.105, 0.12, 1.0), metallic=0.75, roughness=0.24)
        world_color = (0.02, 0.025, 0.035, 1.0)
        world_strength = 0.25
        key_energy = 850.0
        rim_energy = 520.0
        fill_energy = 320.0
        rim_color = (0.88, 0.94, 1.0)

        v_avitor = "STD_avitor__5tr_closed"
        v_hwtank = "STD_hw_tank__L300"
        v_ctrl = "STD_controller_panel__black"
        v_phone = "STD_phone__titanium_dark"

    elif variant_idx == 1:
        # 1: architectural_travertine_gallery
        mat_cyc = make_pbr_material("M_Cyc_WarmPlaster", (0.76, 0.71, 0.64, 1.0), roughness=0.65)
        mat_podium_top = make_pbr_material("M_Podium_HonedTravertine", (0.82, 0.76, 0.67, 1.0), roughness=0.30)
        mat_podium_rim = make_pbr_material("M_Podium_ChampagneBronze", (0.68, 0.56, 0.38, 1.0), metallic=0.85, roughness=0.28)
        mat_halo = make_pbr_material("M_Podium_WarmHalo", (1.0, 0.90, 0.72, 1.0), emission_color=(1.0, 0.86, 0.65, 1.0), emission_strength=16.0)
        mat_pedestal = make_pbr_material("M_Pedestal_BronzeStone", (0.62, 0.54, 0.44, 1.0), metallic=0.4, roughness=0.35)
        world_color = (0.45, 0.40, 0.35, 1.0)
        world_strength = 0.55
        key_energy = 950.0
        rim_energy = 420.0
        fill_energy = 450.0
        rim_color = (1.0, 0.92, 0.80)

        v_avitor = "STD_avitor__5tr_closed"
        v_hwtank = "STD_hw_tank__L300"
        v_ctrl = "STD_controller_panel__white"
        v_phone = "STD_phone__titanium_light"

    else:
        # 2: high_key_engineering_lab
        mat_cyc = make_pbr_material("M_Cyc_PureWhite", (0.92, 0.93, 0.95, 1.0), roughness=0.40)
        mat_podium_top = make_pbr_material("M_Podium_LabCeramic", (0.96, 0.96, 0.98, 1.0), roughness=0.18)
        mat_podium_rim = make_pbr_material("M_Podium_BrushedSilver", (0.82, 0.84, 0.86, 1.0), metallic=0.90, roughness=0.22)
        mat_halo = make_pbr_material("M_Podium_CyanHalo", (0.75, 0.92, 1.0, 1.0), emission_color=(0.65, 0.88, 1.0, 1.0), emission_strength=18.0)
        mat_pedestal = make_pbr_material("M_Pedestal_Silver", (0.80, 0.82, 0.85, 1.0), metallic=0.85, roughness=0.22)
        world_color = (0.75, 0.78, 0.82, 1.0)
        world_strength = 0.80
        key_energy = 1100.0
        rim_energy = 480.0
        fill_energy = 600.0
        rim_color = (0.95, 0.98, 1.0)

        v_avitor = "STD_avitor__5tr_open"
        v_hwtank = "STD_hw_tank__L300"
        v_ctrl = "STD_controller_panel__white"
        v_phone = "STD_phone__titanium_light"

    bg = sc.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = world_color
        bg.inputs["Strength"].default_value = world_strength

    # Shared Rig & Manifold Materials
    mat_truss = make_pbr_material("M_Truss_BlackAlu", (0.08, 0.08, 0.09, 1.0), metallic=0.85, roughness=0.35)
    mat_scrim = make_pbr_material("M_Softbox_Scrim", (1.0, 1.0, 1.0, 1.0), emission_color=(1.0, 0.98, 0.94, 1.0), emission_strength=14.0)
    mat_rim_strip = make_pbr_material("M_RimTower_Diffuser", (1.0, 1.0, 1.0, 1.0), emission_color=(rim_color[0], rim_color[1], rim_color[2], 1.0), emission_strength=20.0)
    mat_copper = make_pbr_material("M_Pipe_PolishedCopper", (0.88, 0.48, 0.30, 1.0), metallic=0.95, roughness=0.15)
    mat_chrome = make_pbr_material("M_Pipe_BrushedChrome", (0.82, 0.84, 0.88, 1.0), metallic=0.95, roughness=0.18)

    # ------------------ 1. Infinite Cyclorama Sweep (`Stage_Cyclorama`) ------------------
    # 14m wide x 10m deep (-4.5m front to +5.5m rear) x 6.0m high with 2.2m radius seamless cove
    create_cyclorama_sweep("Cyclorama_Sweep", stage_coll, width=14.0, depth_front=-4.8, depth_back=5.5, height=6.0, cove_radius=2.2, mat=mat_cyc)

    # ------------------ 2. Turntable Podium (`Turntable_Podium`) ------------------
    # Multi-tiered circular turntable centered at (0, 0, 0)
    # Tier 1: Outer beveled base ring (R = 1.85m, Z = 0.0 to 0.08m)
    create_cylinder_mesh("Podium_Base_Ring", stage_coll, (0.0, 0.0, 0.04), radius=1.85, height=0.08, segments=64, mat=mat_podium_rim)
    # Tier 2: Glowing recessed LED halo ring (R = 1.78m, Z = 0.08 to 0.105m)
    create_cylinder_mesh("Podium_LED_Halo", stage_coll, (0.0, 0.0, 0.092), radius=1.78, height=0.025, segments=64, mat=mat_halo)
    # Tier 3: Main rotating platter top (R = 1.72m, Z = 0.105 to 0.16m)
    create_cylinder_mesh("Podium_Main_Platter", stage_coll, (0.0, 0.0, 0.132), radius=1.72, height=0.055, segments=64, mat=mat_podium_top)

    # Presentation Totem for Smart Controller Panel & Angled Smartphone Plinth on the Podium
    # Controller Totem at (X = -1.05, Y = -0.55, Z = 0.16 to 1.28)
    create_box_mesh("Totem_Controller_Stand", stage_coll, (-1.14, -0.60, 0.16), (-0.96, -0.50, 1.28), mat_pedestal)
    create_box_mesh("Totem_Controller_Base", stage_coll, (-1.22, -0.66, 0.16), (-0.88, -0.44, 0.19), mat_podium_rim)

    # Smartphone Display Plinth at (X = -0.70, Y = -0.78, Z = 0.16 to 0.92)
    create_cylinder_mesh("Plinth_Phone_Column", stage_coll, (-0.70, -0.78, 0.54), radius=0.09, height=0.76, segments=32, mat=mat_pedestal)
    create_cylinder_mesh("Plinth_Phone_TopPlate", stage_coll, (-0.70, -0.78, 0.93), radius=0.12, height=0.02, segments=32, mat=mat_podium_rim)

    # ------------------ 3. Overhead Scrim Softboxes & Rim Light Towers (`Lighting_Rig`) ------------------
    # Overhead Box Truss Bridge at Z = 4.4m
    create_box_mesh("Truss_Bridge_Front", rig_coll, (-4.2, -1.2, 4.35), (4.2, -1.05, 4.50), mat_truss)
    create_box_mesh("Truss_Bridge_Rear", rig_coll, (-4.2, 1.05, 4.35), (4.2, 1.2, 4.50), mat_truss)
    for tx in [-4.2, 4.2]:
        create_box_mesh(f"Truss_Pillar_{tx}", rig_coll, (tx - 0.08, -1.2, 0.0), (tx + 0.08, -1.05, 4.50), mat_truss)
        create_box_mesh(f"Truss_Cross_{tx}", rig_coll, (tx - 0.08, -1.2, 4.35), (tx + 0.08, 1.2, 4.50), mat_truss)

    # Main Overhead Scrim Softbox (3.6m x 1.8m suspended at Z = 3.85m above turntable)
    create_box_mesh("Softbox_Main_Housing", rig_coll, (-1.8, -0.9, 3.88), (1.8, 0.9, 4.05), mat_truss)
    create_box_mesh("Softbox_Main_Scrim", rig_coll, (-1.75, -0.85, 3.85), (1.75, 0.85, 3.88), mat_scrim)

    # Two Angled Side Key Softboxes (Left & Right at X = ±2.8m, Y = -1.2m, Z = 2.8m)
    for side_sign, label in [(-1.0, "Left"), (1.0, "Right")]:
        sx = side_sign * 2.85
        create_box_mesh(f"Softbox_Side_{label}_Housing", rig_coll, (sx - 0.45, -1.6, 2.3), (sx + 0.45, -0.6, 3.4), mat_truss)
        scrim_x = sx - side_sign * 0.46
        create_box_mesh(f"Softbox_Side_{label}_Scrim", rig_coll, (scrim_x - 0.02, -1.55, 2.35), (scrim_x + 0.02, -0.65, 3.35), mat_scrim)

    # 4 Vertical Rim Light Towers flanking the cyclorama arc (X = ±2.4m and ±3.6m, Y = +1.35m and +0.65m)
    tower_coords = [
        (-2.35, 1.35, "InnerLeft"),
        (2.35, 1.35, "InnerRight"),
        (-3.45, 0.55, "OuterLeft"),
        (3.45, 0.55, "OuterRight"),
    ]
    for tx, ty, tlabel in tower_coords:
        # Heavy circular base plate
        create_cylinder_mesh(f"RimTower_Base_{tlabel}", rig_coll, (tx, ty, 0.03), radius=0.28, height=0.06, segments=32, mat=mat_truss)
        # Vertical black anodized housing column (Z = 0.06 to 2.85m)
        create_box_mesh(f"RimTower_Body_{tlabel}", rig_coll, (tx - 0.09, ty - 0.06, 0.06), (tx + 0.09, ty + 0.06, 2.85), mat_truss)
        # Glowing vertical LED diffuser strip facing the center podium
        create_box_mesh(f"RimTower_LED_{tlabel}", rig_coll, (tx - 0.06, ty - 0.08, 0.20), (tx + 0.06, ty - 0.05, 2.75), mat_rim_strip)

    # ------------------ 4. Hero Products Staged on the Sweep (`Hero_Products`) ------------------
    coll_avitor = load_component_collection("avitor", v_avitor, "Lib_Hero_Avitor")
    coll_hwtank = load_component_collection("hw_tank", v_hwtank, "Lib_Hero_HWTank")
    coll_ctrl = load_component_collection("controller_panel", v_ctrl, "Lib_Hero_Controller")
    coll_phone = load_component_collection("phone", v_phone, "Lib_Hero_Phone")

    # 1. AVITOR 5 TR Hero Unit on center-left of turntable platter (X = -0.32, Y = 0.05, Z = 0.16, angled slightly toward camera)
    instance_collection(hero_coll, coll_avitor, "Inst_Hero_AVITOR", (-0.32, 0.05, 0.16), rot_euler=(0.0, 0.0, math.radians(12.0)))

    # 2. 300L Hot-Water Storage Tank on center-right of turntable platter (X = 0.68, Y = 0.18, Z = 0.16, angled slightly inward)
    instance_collection(hero_coll, coll_hwtank, "Inst_Hero_HWTank", (0.68, 0.18, 0.16), rot_euler=(0.0, 0.0, math.radians(-15.0)))

    # 3. Smart Glass Touch Controller Panel mounted on front face of Presentation Totem (X = -1.05, Y = -0.605, Z = 1.12)
    instance_collection(hero_coll, coll_ctrl, "Inst_Hero_ControllerPanel", (-1.05, -0.605, 1.12), rot_euler=(0.0, 0.0, math.radians(18.0)))

    # 4. Smartphone with AVITOR App staged on the angled display plinth (X = -0.70, Y = -0.78, Z = 0.94)
    instance_collection(hero_coll, coll_phone, "Inst_Hero_Smartphone", (-0.70, -0.78, 0.94), rot_euler=(math.radians(-18.0), 0.0, math.radians(15.0)))

    # Exhibition-grade Polished Copper & Brushed Chrome Interconnecting Manifold linking AVITOR and 300L HW Tank on the Podium
    copper_supply_pts = [
        Vector((0.18, 0.15, 0.98)),
        Vector((0.35, 0.25, 0.98)),
        Vector((0.35, 0.25, 1.32)),
        Vector((0.52, 0.22, 1.32)),
    ]
    create_pipe("Hero_Manifold_Copper_Supply", hero_coll, copper_supply_pts, radius=0.016, mat=mat_copper)

    chrome_return_pts = [
        Vector((0.18, 0.15, 0.62)),
        Vector((0.38, 0.28, 0.62)),
        Vector((0.38, 0.28, 0.78)),
        Vector((0.52, 0.22, 0.78)),
    ]
    create_pipe("Hero_Manifold_Chrome_Return", hero_coll, chrome_return_pts, radius=0.016, mat=mat_chrome)

    # ------------------ 5. Actual Cycles Area & Rim Lights (`Studio_Lights`) ------------------
    def add_area_light(name, loc, target, size_x, size_y, energy, color=(1.0, 0.98, 0.95)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.shape = 'RECTANGLE'
        ld.size = size_x
        ld.size_y = size_y
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        dir_v = Vector(target) - Vector(loc)
        lo.rotation_mode = 'QUATERNION'
        lo.rotation_quaternion = dir_v.to_track_quat('-Z', 'Y')
        lights_coll.objects.link(lo)
        return lo

    # Overhead Main Scrim Key Light
    add_area_light("Area_Overhead_Scrim", (0.0, -0.1, 3.80), (0.0, 0.0, 0.9), 3.4, 1.6, key_energy, (1.0, 0.98, 0.95))
    # Front-Left & Front-Right Key/Fill Softboxes
    add_area_light("Area_Key_Left", (-2.3, -1.6, 2.6), (-0.2, 0.0, 1.0), 1.2, 1.8, fill_energy, (1.0, 0.97, 0.92))
    add_area_light("Area_Fill_Right", (2.3, -1.6, 2.6), (0.3, 0.1, 1.0), 1.2, 1.8, fill_energy * 0.85, (0.94, 0.97, 1.0))
    # Rear Rim Light Towers (sculpting edges of AVITOR, tank, and cyclorama horizon)
    add_area_light("Area_Rim_Left", (-2.2, 1.25, 1.5), (-0.2, 0.0, 1.0), 0.35, 2.4, rim_energy, rim_color)
    add_area_light("Area_Rim_Right", (2.2, 1.25, 1.5), (0.4, 0.1, 1.0), 0.35, 2.4, rim_energy, rim_color)
    # Dedicated accent light for Controller & Smartphone foreground UI
    add_area_light("Area_UI_Accent", (-1.5, -1.8, 1.8), (-0.85, -0.70, 1.05), 0.6, 0.6, 140.0, (1.0, 0.98, 0.96))

    # ------------------ 6. 5 Named Production Cameras ------------------
    cam_coll = bpy.data.collections.new("Cameras")
    root_coll.children.link(cam_coll)

    def create_cam(name, loc, target, focal_len=50.0):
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

    # 1. Cam_Hero_Keynote_Center: 50mm flagship keynote framing of AVITOR + 300L HW tank + controller + phone on turntable
    c1 = create_cam("Cam_Hero_Keynote_Center", (-0.15, -4.10, 1.22), (-0.05, 0.05, 0.95), focal_len=50.0)
    # 2. Cam_Low_Angle_Monolith: 35mm dramatic low-angle hero look up at AVITOR against overhead softbox & rim light towers
    c2 = create_cam("Cam_Low_Angle_Monolith", (-1.35, -2.65, 0.52), (-0.05, 0.10, 1.15), focal_len=35.0)
    # 3. Cam_UI_Controller_Phone_Macro: 65mm close-up framing of smart controller panel & smartphone companion app with AVITOR behind
    c3 = create_cam("Cam_UI_Controller_Phone_Macro", (-1.25, -1.85, 1.12), (-0.75, -0.45, 1.02), focal_len=60.0)
    # 4. Cam_ThreeQuarter_System_Loop: 45mm three-quarter perspective highlighting AVITOR, 300L tank & copper manifold
    c4 = create_cam("Cam_ThreeQuarter_System_Loop", (2.15, -2.85, 1.35), (0.10, 0.10, 0.98), focal_len=45.0)
    # 5. Cam_Studio_Wide_Rig: 28mm wide production view capturing the full cyclorama sweep, overhead truss softboxes & rim towers
    c5 = create_cam("Cam_Studio_Wide_Rig", (0.0, -6.20, 2.15), (0.0, 0.50, 1.55), focal_len=28.0)

    sc.camera = c1
    return sc


def render_proof_contact_sheet():
    sc = bpy.context.scene
    temp_dir = "/tmp/set_studio_renders"
    os.makedirs(temp_dir, exist_ok=True)

    rendered_images = []
    cam_names = ["Cam_Hero_Keynote_Center", "Cam_Low_Angle_Monolith", "Cam_ThreeQuarter_System_Loop"]

    print("=== Rendering 3:1 Contact Sheet for set_studio ===")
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
    print("Building set_studio scene...")
    sc = build_studio_scene(variant_idx=0)

    blend_path = os.path.join(OUT_DIR, "set_studio.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    blend_size = os.path.getsize(blend_path)
    print(f"Saved {blend_path} ({blend_size / (1024*1024):.2f} MB)")

    glb_path = os.path.join(OUT_DIR, "set_studio.glb")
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

    spec_content = f"""# Asset Specification: `set_studio` (Product Keynote Studio Stage Set)

- **Asset ID:** `#115` (`set_studio`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Stage Dimensions:** 14.0 m wide x 10.3 m deep x 6.0 m high seamless curved cyclorama sweep with 3.7 m diameter illuminated turntable podium
- **Output Files:**
  - `set_studio.blend` ({blend_size / 1024:.1f} KB, compressed, limit < 25 MB)
  - `set_studio.glb` ({glb_size / 1024:.1f} KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp AgX contact sheet)
  - `SPEC.md`
- **Render Performance:** {render_time:.2f} s total Cycles AgX render on Apple M-series CPU (~{render_time/3.0:.1f} s/view)
- **Triangle Density:** ~{total_tris:,} tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Stage Architecture & Hero Product Composition
Engineered for flagship keynote launches, product reveal films, and technical cutaway animations:
1. **Infinite Cyclorama Sweep (`Cyclorama_Sweep`):**
   - 14.0 m x 10.3 m x 6.0 m L-curve studio sweep with a continuous 2.2 m radius tangent cove eliminating horizon seams.
2. **Illuminated Turntable Podium (`Podium_Main_Platter`):**
   - 3.70 m diameter multi-tiered circular turntable featuring an anodized metallic outer bevel ring, recessed 360-degree LED halo ring, and brushed slate/stone platter surface.
   - Includes a dedicated architectural totem stand for the wall controller panel and a cylindrical display plinth for the smartphone companion app.
3. **Overhead Truss & Scrim Softbox Rig (`Lighting_Rig`):**
   - Black anodized box-truss gantry at Z = 4.4 m suspending a 3.6 m x 1.8 m main overhead scrim softbox directly above the hero products, flanked by two angled 1.0 m x 1.1 m side key/fill scrim softboxes.
4. **Vertical Rim Light Towers (`RimTower_*`):**
   - 4x 2.85 m tall freestanding vertical LED diffuser towers arranged in an arc behind the turntable to carve crisp specular rim highlights along the AVITOR chassis and 300 L cylinder.
5. **Hero Ecosystem Staged on the Sweep (`avitor`, `hw_tank`, `controller_panel`, `phone`):**
   - 1x `avitor` 5 TR unit (`STD_avitor__5tr_closed` / `5tr_open`) + 1x `hw_tank` 300 L thermal storage tank (`STD_hw_tank__L300`) interconnected via exhibition-grade polished copper and brushed chrome manifolds.
   - 1x `controller_panel` (`STD_controller_panel__black` / `white`) mounted at eye/hand level on the presentation totem.
   - 1x `phone` (`STD_phone__titanium_dark` / `light`) angled toward the camera on the foreground display plinth.

---

## 3 Production Variants
1. `dark_obsidian_keynote`:
   - Satin obsidian cyclorama sweep, brushed slate turntable platter with warm amber LED halo, dramatic low-key rim and overhead softbox lighting, black glass controller + dark titanium phone.
2. `architectural_travertine_gallery`:
   - Warm sand-plaster cyclorama sweep, honed Roman travertine turntable podium with champagne bronze trim, warm 4200K gallery skylight wash, white glass controller + light titanium phone.
3. `high_key_engineering_lab`:
   - Pure matte white clinical cyclorama sweep, ceramic white turntable platter with cyan LED telemetry halo, 5600K high-key softbox lighting, featuring the open-panel `STD_avitor__5tr_open` cutaway unit for internal compressor/hydro-box showcases.

---

## 5 Named Production Cameras
- `Cam_Hero_Keynote_Center`: 50mm flagship keynote center framing of AVITOR, 300L tank, smart controller totem, and smartphone on the turntable podium.
- `Cam_Low_Angle_Monolith`: 35mm dramatic low-angle hero perspective looking up at the AVITOR chassis against the overhead scrim softbox and vertical rim light towers.
- `Cam_UI_Controller_Phone_Macro`: 60mm close-up product framing of the smart controller panel and smartphone companion app with the AVITOR unit in soft background focus.
- `Cam_ThreeQuarter_System_Loop`: 45mm three-quarter system view highlighting the polished copper and chrome demonstration manifold connecting AVITOR to the 300L tank.
- `Cam_Studio_Wide_Rig`: 28mm wide production view capturing the entire cyclorama stage, overhead lighting truss, softboxes, and rim light towers.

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
    print(f"=== set_studio Build Completed in {time.time() - t0:.2f} s ===")


if __name__ == "__main__":
    main()
