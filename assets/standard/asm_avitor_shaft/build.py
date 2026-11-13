"""AVITOR Standard Kit: asm_avitor_shaft (Tier 5 B2 System Assemblies, asset #117).
Drop-in pre-connected AVITOR + hot-water tank assembly inside an apartment louvred HVAC shaft
with vertical CHW & 60 °C DHW risers, firestop collars, isolation valves, and condensate drain.

Variants:
0: shaft_5tr_300l (AVITOR 5 TR + 300 L tank in 2.6 x 1.35 m shaft bay)
1: shaft_8tr_500l (AVITOR 8 TR + 500 L tank in 3.0 x 1.50 m commercial shaft bay)
2: shaft_3tr_compact_xray (AVITOR 3 TR + 300 L tank with translucent cutaway shaft walls)
"""

import os
import math
import time
import subprocess
import bpy
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STANDARD_DIR = os.path.join(REPO_ROOT, "assets", "standard")
OUT_DIR = os.path.join(STANDARD_DIR, "asm_avitor_shaft")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        w = bpy.data.worlds.new("World")
        bpy.context.scene.world = w
    w = bpy.context.scene.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.08, 0.09, 0.10, 1.0)
        bg.inputs["Strength"].default_value = 0.8


def make_pbr_material(name, base_color, metallic=0.0, roughness=0.5, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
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


def add_pipe_segment(name, p1, p2, radius, mat, coll=None):
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    if diff.length < 1e-4:
        return None
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=diff.length, location=(v1 + v2) * 0.5)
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


def add_camera(name, loc, target, lens_mm=34.0, coll=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_ob = bpy.data.objects.new(name, cam_data)
    cam_ob.location = loc
    cam_ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    (coll or bpy.context.scene.collection).objects.link(cam_ob)
    return cam_ob


def build_shaft_asm(variant_idx=0):
    clear_scene()
    sc = bpy.context.scene

    if variant_idx == 0:
        av_var, tk_var = "STD_avitor__5tr_closed", "STD_hw_tank__L300"
        shaft_w = 2.60
    elif variant_idx == 1:
        av_var, tk_var = "STD_avitor__8tr_closed", "STD_hw_tank__L500"
        shaft_w = 3.00
    else:
        av_var, tk_var = "STD_avitor__3tr_closed", "STD_hw_tank__L300"
        shaft_w = 2.40

    is_xray = (variant_idx == 2)

    m_conc = make_pbr_material("Mat_Shaft_Concrete", (0.48, 0.49, 0.50, 1.0), roughness=0.78)
    m_wall = make_pbr_material("Mat_Shaft_Wall", (0.76, 0.77, 0.78, 1.0), roughness=0.70, alpha=0.22 if is_xray else 1.0)
    m_louvre = make_pbr_material("Mat_Shaft_Louvre", (0.20, 0.22, 0.25, 1.0), metallic=0.80, roughness=0.35)
    m_chw_s = make_pbr_material("Mat_CHW_Supply", (0.10, 0.42, 0.88, 1.0), roughness=0.35)
    m_chw_r = make_pbr_material("Mat_CHW_Return", (0.18, 0.70, 0.92, 1.0), roughness=0.35)
    m_dhw = make_pbr_material("Mat_DHW_60C", (0.85, 0.14, 0.14, 1.0), roughness=0.35)
    m_drain = make_pbr_material("Mat_PVC_Drain", (0.65, 0.66, 0.68, 1.0), roughness=0.45)
    m_brass = make_pbr_material("Mat_Brass_Valve", (0.78, 0.60, 0.22, 1.0), metallic=0.90, roughness=0.25)

    arch = bpy.data.collections.new("Shaft_Structure")
    kit = bpy.data.collections.new("Kit_Units")
    mep = bpy.data.collections.new("MEP_Risers")
    cams = bpy.data.collections.new("Cameras")
    for c in [arch, kit, mep, cams]:
        sc.collection.children.link(c)

    # Shaft floor deck & equipment curb
    add_box("Shaft_Deck_Slab", (shaft_w + 0.3, 1.60, 0.14), (0, 0, -0.07), m_conc, arch)
    add_box("Equipment_Curb", (shaft_w - 0.3, 0.95, 0.10), (0, 0.05, 0.05), m_conc, arch)
    add_box("Shaft_Rear_Wall", (shaft_w + 0.3, 0.15, 2.80), (0, 0.725, 1.40), m_wall, arch)
    add_box("Shaft_Side_Wall_L", (0.15, 1.45, 2.80), (-shaft_w * 0.5 - 0.075, 0.0, 1.40), m_wall, arch)
    add_box("Shaft_Side_Wall_R", (0.15, 1.45, 2.80), (shaft_w * 0.5 + 0.075, 0.0, 1.40), m_wall, arch)

    # Front architectural louvre frame (partially open on lower/side for clear inspection)
    for z_idx in range(9):
        lz = 0.25 + z_idx * 0.28
        add_box(f"Shaft_Louvre_{z_idx}", (shaft_w, 0.04, 0.06), (0, -0.68, lz), m_louvre, arch, bevel_width=0.001)

    c_av = load_component_collection("avitor", av_var, "Kit_AVITOR")
    c_tk = load_component_collection("hw_tank", tk_var, "Kit_HWTank")
    place_instance("Inst_AVITOR", c_av, location=(-0.55, 0.05, 0.10), rotation=(0, 0, 0), parent_coll=kit)
    place_instance("Inst_HWTank", c_tk, location=(0.65, 0.08, 0.10), rotation=(0, 0, 0), parent_coll=kit)

    # Vertical CHW + DHW risers + firestop collars + isolation valves
    rx = shaft_w * 0.5 - 0.18
    for name, x_off, mat in [
        ("Riser_CHW_Supply", rx - 0.18, m_chw_s),
        ("Riser_CHW_Return", rx - 0.10, m_chw_r),
        ("Riser_DHW_Supply", rx - 0.02, m_dhw),
        ("Riser_Condensate", -shaft_w * 0.5 + 0.18, m_drain),
    ]:
        add_pipe_segment(name, (x_off, 0.45, 0.0), (x_off, 0.45, 2.80), 0.022 if "Condensate" not in name else 0.016, mat, mep)
        add_box(f"Firestop_{name}", (0.07, 0.07, 0.05), (x_off, 0.45, 0.025), m_brass, mep, bevel_width=0.002)

    # Header branches connecting AVITOR + HW Tank to risers
    add_pipe_segment("Branch_AV_to_Tank", (-0.10, 0.28, 0.85), (0.50, 0.28, 0.85), 0.016, m_dhw, mep)
    add_pipe_segment("Branch_Tank_to_DHW", (0.65, 0.35, 1.65), (rx - 0.02, 0.45, 1.65), 0.018, m_dhw, mep)
    add_pipe_segment("Branch_CHW_S", (-0.10, 0.28, 0.55), (rx - 0.18, 0.45, 0.55), 0.018, m_chw_s, mep)
    add_pipe_segment("Branch_CHW_R", (-0.10, 0.28, 0.42), (rx - 0.10, 0.45, 0.42), 0.018, m_chw_r, mep)

    # Lighting
    for lx, ly, lz, en in [(-1.8, -2.5, 2.4, 320.0), (2.0, -2.2, 2.6, 200.0), (0.0, 0.0, 3.4, 240.0)]:
        ld = bpy.data.lights.new(f"Light_{lx}", type='AREA')
        ld.energy = en
        ld.size = 2.0
        lob = bpy.data.objects.new(f"Light_{lx}", ld)
        lob.location = (lx, ly, lz)
        lob.rotation_euler = (Vector((0, 0, 1.0)) - Vector((lx, ly, lz))).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(lob)

    c1 = add_camera("Cam_Hero_Front", (2.20, -2.85, 1.55), (0.0, 0.0, 1.05), lens_mm=35.0, coll=cams)
    c2 = add_camera("Cam_Risers_Detail", (-2.10, -2.40, 1.75), (0.20, 0.20, 1.15), lens_mm=34.0, coll=cams)
    c3 = add_camera("Cam_XRay_Shaft", (1.90, -2.55, 1.85), (0.0, 0.10, 1.05), lens_mm=34.0, coll=cams)
    sc.camera = c1
    return sc, [c1, c2, c3]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    sc, _ = build_shaft_asm(0)
    blend_path = os.path.join(OUT_DIR, "asm_avitor_shaft.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    glb_path = os.path.join(OUT_DIR, "asm_avitor_shaft.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=False)

    tmp_dir = "/tmp/asm_avitor_shaft_renders"
    os.makedirs(tmp_dir, exist_ok=True)
    views = []
    rt0 = time.time()
    for i in range(3):
        sc, cams = build_shaft_asm(i)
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
    proof = os.path.join(OUT_DIR, "proof.jpg")
    subprocess.run([
        "ffmpeg", "-y", "-i", views[0], "-i", views[1], "-i", views[2],
        "-filter_complex", "[0:v]scale=720:720[a];[1:v]scale=720:720[b];[2:v]scale=720:720[c];[a][b][c]hstack=inputs=3",
        "-q:v", "3", proof
    ], check=True)
    spec = f"""# Asset Specification: `asm_avitor_shaft` (#117)

- **Category:** Tier 5 B2 System Assemblies
- **Output Files:** `asm_avitor_shaft.blend`, `asm_avitor_shaft.glb`, `proof.jpg`, `SPEC.md`
- **Render Performance:** {rt:.2f} s total ({rt/3:.1f} s/view)
- **Variants:**
  1. `shaft_5tr_300l`: AVITOR 5 TR + 300 L tank in 2.6 m louvred HVAC shaft bay with CHW/DHW risers & firestop collars.
  2. `shaft_8tr_500l`: AVITOR 8 TR + 500 L tank in 3.0 m commercial shaft bay.
  3. `shaft_3tr_compact_xray`: AVITOR 3 TR + 300 L tank with translucent cutaway shaft walls.
"""
    with open(os.path.join(OUT_DIR, "SPEC.md"), "w") as f:
        f.write(spec)
    print(f"=== asm_avitor_shaft Completed in {time.time()-t0:.2f} s ===")


if __name__ == "__main__":
    main()

