"""AVITOR Standard Kit: asm_regular_geyser_wall (Tier 5 B2 System Assemblies, asset #123).
Conventional wall-mounted 25L electric storage geyser with exposed cold/hot braided hoses,
angle stop valves, and 16A power spur — used for comparison shots against AVITOR.

Variants:
0: tiled_bathroom_25l (Vertical 25L geyser on light ceramic tile wall + 16A socket + flex hoses)
1: slate_utility_25l (Vertical 25L geyser on dark slate wall + exposed cold/hot copper drops)
2: horizontal_loft_25l (Horizontal 25L geyser mounted near ceiling bulkhead + exposed drops)
"""

import os
import math
import time
import subprocess
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STANDARD_DIR = os.path.join(REPO_ROOT, "assets", "standard")
OUT_DIR = os.path.join(STANDARD_DIR, "asm_regular_geyser_wall")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.10, 0.11, 0.12, 1.0)
        bg.inputs["Strength"].default_value = 0.7


def make_pbr_material(name, base_color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def load_component_collection(asset_name, root_empty_name, target_collection_name):
    blend_path = os.path.join(STANDARD_DIR, asset_name, f"{asset_name}.blend")
    with bpy.data.libraries.load(blend_path, link=False) as (src, dst):
        dst.objects = src.objects
    target_root = next((ob for ob in dst.objects if ob and ob.name == root_empty_name), None)
    if not target_root:
        return None
    desc = set()
    stack = [target_root]
    while stack:
        o = stack.pop()
        desc.add(o)
        stack.extend(o.children)
    lib_coll = bpy.data.collections.new(target_collection_name)
    for ob in dst.objects:
        if ob in desc:
            lib_coll.objects.link(ob)
    return lib_coll


def place_instance(name, coll, location=(0, 0, 0), rotation=(0, 0, 0), parent_coll=None):
    if coll is None:
        return None
    inst = bpy.data.objects.new(name, None)
    inst.instance_type = 'COLLECTION'
    inst.instance_collection = coll
    inst.location = location
    inst.rotation_euler = rotation
    (parent_coll or bpy.context.scene.collection).objects.link(inst)
    return inst


def add_box(name, size, center, mat, coll=None, bevel_width=0.003):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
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


def add_pipe(name, p1, p2, r, mat, coll=None):
    v1, v2 = Vector(p1), Vector(p2)
    d = v2 - v1
    if d.length < 1e-4:
        return None
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=d.length, location=(v1 + v2) * 0.5)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    if mat:
        ob.data.materials.append(mat)
    if coll is not None:
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return ob


def add_camera(name, loc, target, lens_mm=38.0, coll=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_ob = bpy.data.objects.new(name, cam_data)
    cam_ob.location = loc
    cam_ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    (coll or bpy.context.scene.collection).objects.link(cam_ob)
    return cam_ob


def build_geyser_wall(variant_idx=0):
    clear_scene()
    sc = bpy.context.scene

    wall_cols = [
        (0.84, 0.82, 0.78, 1.0),
        (0.24, 0.26, 0.28, 1.0),
        (0.76, 0.77, 0.79, 1.0),
    ]
    m_wall = make_pbr_material("Mat_GeyserWall", wall_cols[variant_idx], roughness=0.35)
    m_floor = make_pbr_material("Mat_GeyserFloor", (0.52, 0.52, 0.50, 1.0), roughness=0.45)
    m_chrome = make_pbr_material("Mat_FlexChrome", (0.82, 0.84, 0.86, 1.0), metallic=0.92, roughness=0.16)
    m_cold = make_pbr_material("Mat_ColdPipe", (0.12, 0.45, 0.88, 1.0), roughness=0.35)
    m_hot = make_pbr_material("Mat_HotPipe", (0.86, 0.16, 0.14, 1.0), roughness=0.35)
    m_cord = make_pbr_material("Mat_PowerCord", (0.06, 0.06, 0.06, 1.0), roughness=0.60)

    arch = bpy.data.collections.new("Wall")
    kit = bpy.data.collections.new("Kit_Geyser")
    plumb = bpy.data.collections.new("Plumbing_Power")
    cams = bpy.data.collections.new("Cameras")
    for c in [arch, kit, plumb, cams]:
        sc.collection.children.link(c)

    add_box("Backdrop_Wall", (2.4, 0.15, 2.7), (0, 0.075, 1.35), m_wall, arch)
    add_box("Floor_Pad", (2.4, 1.4, 0.08), (0, -0.6, -0.04), m_floor, arch)

    geyser_var = "STD_geyser__horizontal_25L" if variant_idx == 2 else "STD_geyser__vertical_25L"
    c_geyser = load_component_collection("geyser", geyser_var, "Kit_GeyserObj")
    c_sock = load_component_collection("power_socket", "STD_power_socket__16A", "Kit_Socket16A")

    gz = 2.15 if variant_idx == 2 else 1.85
    gx = -0.65 if variant_idx == 2 else 0.0
    place_instance("Inst_Geyser", c_geyser, location=(gx, -0.02, gz), rotation=(0, 0, 0), parent_coll=kit)
    place_instance("Inst_Power16A", c_sock, location=(0.45, -0.01, gz - 0.10), rotation=(0, 0, 0), parent_coll=kit)

    # Exposed cold/hot braided flex hoses + angle valves + vertical supply drops + power cord
    nipple_x = 0.04 if variant_idx == 2 else 0.05
    nipple_y = -0.23
    nipple_z = gz - (0.21 if variant_idx == 2 else 0.28)
    add_pipe("Cold_Flex", (-nipple_x, nipple_y, nipple_z), (-0.12, -0.03, gz - 0.42), 0.008, m_chrome, plumb)
    add_pipe("Hot_Flex", (nipple_x, nipple_y, nipple_z), (0.12, -0.03, gz - 0.42), 0.008, m_chrome, plumb)
    add_pipe("Cold_Drop", (-0.12, -0.03, gz - 0.42), (-0.12, -0.03, 0.25), 0.011, m_cold, plumb)
    add_pipe("Hot_Drop", (0.12, -0.03, gz - 0.42), (0.12, -0.03, 0.25), 0.011, m_hot, plumb)
    cord_x = 0.28 if variant_idx == 2 else 0.14
    add_pipe("Power_Cord", (cord_x, -0.10, gz - 0.10), (0.42, -0.03, gz - 0.10), 0.005, m_cord, plumb)

    # Lighting
    for lx, ly, lz, en in [(-1.4, -2.0, 2.2, 180.0), (1.4, -1.8, 2.2, 150.0)]:
        ld = bpy.data.lights.new(f"Light_{lx}", type='AREA')
        ld.energy = en
        ld.size = 1.6
        lob = bpy.data.objects.new(f"Light_{lx}", ld)
        lob.location = (lx, ly, lz)
        lob.rotation_euler = (Vector((0, -0.1, 1.6)) - Vector((lx, ly, lz))).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(lob)

    c1 = add_camera("Cam_Tiled_25L", (0.95, -2.15, 1.55), (0.05, -0.05, 1.55), lens_mm=36.0, coll=cams)
    c2 = add_camera("Cam_Slate_25L", (-0.95, -2.15, 1.55), (0.05, -0.05, 1.55), lens_mm=36.0, coll=cams)
    c3 = add_camera("Cam_Horiz_25L", (0.85, -2.25, 1.75), (0.05, -0.05, 1.85), lens_mm=36.0, coll=cams)
    sc.camera = c1
    return sc, [c1, c2, c3]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    sc, _ = build_geyser_wall(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "asm_regular_geyser_wall.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, "asm_regular_geyser_wall.glb"), export_format='GLB', use_selection=False)

    tmp_dir = "/tmp/asm_regular_geyser_wall_renders"
    os.makedirs(tmp_dir, exist_ok=True)
    views = []
    rt0 = time.time()
    for i in range(3):
        sc, cams = build_geyser_wall(i)
        sc.render.engine = 'CYCLES'
        sc.cycles.device = 'CPU'
        sc.cycles.samples = 32
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.use_denoising = True
        sc.render.resolution_x = 720
        sc.render.resolution_y = 720
        sc.view_settings.view_transform = 'AgX'
        sc.camera = cams[i]
        p = os.path.join(tmp_dir, f"view_{i}.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        views.append(p)
    rt = time.time() - rt0
    subprocess.run([
        "ffmpeg", "-y", "-i", views[0], "-i", views[1], "-i", views[2],
        "-filter_complex", "[0:v]scale=720:720[a];[1:v]scale=720:720[b];[2:v]scale=720:720[c];[a][b][c]hstack=inputs=3",
        "-q:v", "3", os.path.join(OUT_DIR, "proof.jpg")
    ], check=True)
    spec = f"""# Asset Specification: `asm_regular_geyser_wall` (#123)

- **Category:** Tier 5 B2 System Assemblies (Comparison)
- **Output Files:** `asm_regular_geyser_wall.blend`, `asm_regular_geyser_wall.glb`, `proof.jpg`, `SPEC.md`
- **Render Performance:** {rt:.2f} s total ({rt/3:.1f} s/view)
- **Variants:**
  1. `tiled_bathroom_25l`: Vertical 25L geyser + 16A power spur + braided flex hoses on tiled wall.
  2. `slate_utility_25l`: Vertical 25L geyser on dark slate wall with exposed cold/hot drops.
  3. `horizontal_loft_25l`: Horizontal 25L geyser mounted near ceiling bulkhead with exposed drops.
"""
    with open(os.path.join(OUT_DIR, "SPEC.md"), "w") as f:
        f.write(spec)
    print(f"=== asm_regular_geyser_wall Completed in {time.time()-t0:.2f} s ===")


if __name__ == "__main__":
    main()

