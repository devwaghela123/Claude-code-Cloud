"""AVITOR Standard Kit: asm_regular_split_facade (Tier 5 B2 System Assemblies, asset #122).
Building facade covered in conventional split AC outdoor units, wall brackets,
and exposed refrigerant linesets — used for side-by-side comparison shots against AVITOR.

Variants:
0: apartment_balcony_grid (6x split_outdoor units mounted in a 3x2 facade grid)
1: commercial_shop_facade (4x split_outdoor units + shop parapet fascia & trunking)
2: narrow_alley_cluster (5x staggered split_outdoor units + tangled copper linesets)
"""

import os
import math
import time
import subprocess
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STANDARD_DIR = os.path.join(REPO_ROOT, "assets", "standard")
OUT_DIR = os.path.join(STANDARD_DIR, "asm_regular_split_facade")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.35, 0.45, 0.58, 1.0)
        bg.inputs["Strength"].default_value = 0.8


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


def add_box(name, size, center, mat, coll=None, bevel_width=0.004):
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
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=d.length, location=(v1 + v2) * 0.5)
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


def add_camera(name, loc, target, lens_mm=34.0, coll=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_ob = bpy.data.objects.new(name, cam_data)
    cam_ob.location = loc
    cam_ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    (coll or bpy.context.scene.collection).objects.link(cam_ob)
    return cam_ob


def build_split_facade(variant_idx=0):
    clear_scene()
    sc = bpy.context.scene

    wall_cols = [
        (0.76, 0.72, 0.66, 1.0),
        (0.62, 0.64, 0.66, 1.0),
        (0.58, 0.55, 0.50, 1.0),
    ]
    m_wall = make_pbr_material("Mat_Facade_Plaster", wall_cols[variant_idx], roughness=0.78)
    m_slab = make_pbr_material("Mat_Facade_Slab", (0.45, 0.46, 0.48, 1.0), roughness=0.75)
    m_win = make_pbr_material("Mat_Facade_Window", (0.08, 0.12, 0.16, 1.0), metallic=0.2, roughness=0.10)
    m_insul = make_pbr_material("Mat_Black_Lineset", (0.06, 0.06, 0.07, 1.0), roughness=0.65)
    m_pvc = make_pbr_material("Mat_Trunking_PVC", (0.85, 0.84, 0.80, 1.0), roughness=0.45)

    arch = bpy.data.collections.new("Facade")
    units = bpy.data.collections.new("Split_Units")
    lines = bpy.data.collections.new("Exposed_Linesets")
    cams = bpy.data.collections.new("Cameras")
    for c in [arch, units, lines, cams]:
        sc.collection.children.link(c)

    # Facade wall (6.4 m wide x 6.6 m tall, front faces -Y at Y = 0)
    add_box("Facade_Wall", (6.4, 0.25, 6.6), (0, 0.125, 3.3), m_wall, arch)
    add_box("Ground_Apron", (7.0, 3.0, 0.10), (0, -1.4, -0.05), m_slab, arch)
    # Recessed dark window bays
    for wx in (-2.0, 2.0):
        for wz in (1.6, 4.6):
            add_box(f"Window_{wx}_{wz}", (1.3, 0.04, 1.4), (wx, -0.01, wz), m_win, arch)
    # Floor slab band
    add_box("Floor_Band_L2", (6.5, 0.34, 0.22), (0, 0.08, 3.15), m_slab, arch)

    c_split = load_component_collection("split_outdoor", "STD_split_outdoor__1p5tr", "Kit_SplitOutdoor")

    if variant_idx == 0:
        coords = [(-0.7, 0.9), (0.7, 0.9), (-0.7, 2.1), (0.7, 2.1), (-0.7, 3.8), (0.7, 3.8)]
    elif variant_idx == 1:
        coords = [(-2.1, 3.5), (-0.7, 3.5), (0.7, 3.5), (2.1, 3.5)]
        add_box("Shop_Sign_Frieze", (6.4, 0.12, 0.55), (0, -0.06, 2.75), m_slab, arch)
    else:
        coords = [(-0.9, 1.1), (0.5, 1.5), (-0.4, 2.7), (0.9, 3.6), (-0.7, 4.5)]

    for idx, (ux, uz) in enumerate(coords):
        place_instance(f"Inst_Split_{idx}", c_split, location=(ux, -0.22, uz), rotation=(0, 0, 0), parent_coll=units)
        # Exposed black insulated copper linesets & PVC trunking
        add_pipe(f"Lineset_Vert_{idx}", (ux + 0.42, -0.10, uz + 0.18), (ux + 0.42, -0.10, uz + 0.95), 0.014, m_insul, lines)
        add_pipe(f"Lineset_Horiz_{idx}", (ux + 0.42, -0.10, uz + 0.95), (ux + 0.42, 0.0, uz + 0.95), 0.014, m_insul, lines)
        add_box(f"Wall_Trunking_{idx}", (0.07, 0.04, 0.85), (ux + 0.42, -0.02, uz + 0.52), m_pvc, lines, bevel_width=0.002)

    # Sun + sky fill
    ld = bpy.data.lights.new("Sun_Ext", type='SUN')
    ld.energy = 3.6
    lob = bpy.data.objects.new("Sun_Ext", ld)
    lob.rotation_euler = (math.radians(48), math.radians(-22), math.radians(30))
    sc.collection.objects.link(lob)

    c1 = add_camera("Cam_Facade_Grid", (3.8, -5.8, 2.6), (0.0, 0.0, 2.6), lens_mm=34.0, coll=cams)
    c2 = add_camera("Cam_Commercial_Row", (-3.6, -5.2, 2.4), (0.0, 0.0, 3.0), lens_mm=34.0, coll=cams)
    c3 = add_camera("Cam_Alley_Clutter", (2.6, -4.6, 1.9), (0.0, 0.0, 2.8), lens_mm=32.0, coll=cams)
    sc.camera = c1
    return sc, [c1, c2, c3]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    sc, _ = build_split_facade(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "asm_regular_split_facade.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, "asm_regular_split_facade.glb"), export_format='GLB', use_selection=False)

    tmp_dir = "/tmp/asm_regular_split_facade_renders"
    os.makedirs(tmp_dir, exist_ok=True)
    views = []
    rt0 = time.time()
    for i in range(3):
        sc, cams = build_split_facade(i)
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
    spec = f"""# Asset Specification: `asm_regular_split_facade` (#122)

- **Category:** Tier 5 B2 System Assemblies (Comparison)
- **Output Files:** `asm_regular_split_facade.blend`, `asm_regular_split_facade.glb`, `proof.jpg`, `SPEC.md`
- **Render Performance:** {rt:.2f} s total ({rt/3:.1f} s/view)
- **Variants:**
  1. `apartment_balcony_grid`: 6x `split_outdoor` units in a 3x2 facade grid with exposed linesets & trunking.
  2. `commercial_shop_facade`: 4x `split_outdoor` units mounted above commercial shopfront frieze.
  3. `narrow_alley_cluster`: 5x staggered `split_outdoor` units with overlapping lineset runs.
"""
    with open(os.path.join(OUT_DIR, "SPEC.md"), "w") as f:
        f.write(spec)
    print(f"=== asm_regular_split_facade Completed in {time.time()-t0:.2f} s ===")


if __name__ == "__main__":
    main()

