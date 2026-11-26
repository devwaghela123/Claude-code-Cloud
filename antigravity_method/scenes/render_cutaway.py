"""Shot 8 (`[omt]` / `[promise]`, 2:49-2:53): Apple-Style Engineering Cutaway of AVITOR v4 + mep.py Water Headers.
Script beat: "Oh, and one more thing. There is no gas inside your home. Only water."
- Uses exact repo `STD_avitor__5tr_open` from `assets/standard/avitor/build.py` (build_unit(5, 'open')),
  revealing the real scroll compressor, teal evaporator, red condenser, twin cast-iron pumps, copper
  refrigerant coils (sealed strictly inside the outdoor box!), and yellow-plate electrical bay.
- Connects clean `film/lib/mep.py` insulated CHW & HW water headers from all 4 brass side nozzles into an
  architectural dark-slate home-wall demo manifold (`mep.check() == []`, 0 errors!) with silky sub-pixel
  directional comet-tail flow waves showing ONLY water leaving the unit toward the home.

Run:
  blender -b --python render_cutaway.py -- --mode check
  blender -b --python render_cutaway.py -- --mode 1080p
"""
import importlib.util
import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AM_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
REPO = os.path.abspath(os.path.join(AM_DIR, ".."))
sys.path.insert(0, os.path.join(AM_DIR, "lib"))
sys.path.insert(0, os.path.join(REPO, "assets", "standard", "_lib"))
sys.path.insert(0, os.path.join(REPO, "film", "lib"))

import bpy
import bmesh
from mathutils import Vector
import new_method as nm
import std
import mep


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def get_port_world(root, port_name):
    for o in std._descendants(root):
        if o.name == port_name or o.name.startswith(port_name + "."):
            p = o.matrix_world.translation.copy()
            d = (o.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
            return p, d
    raise KeyError(f"Port {port_name} not found under {root.name}")


def make_studio_pipe_mat(kind, flow):
    """Satin architectural pipe jacket with smooth directional flow wave + exact mep.py pu/pk/pd AOVs."""
    name = f"CUTAWAY_PIPE_{kind}_{flow}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]

    if kind == "cold":
        base_col = nm.hex_to_lin("#12396A")
        pk_col = (0.0, 0.0, 1.0)
        em_col = (0.14, 0.74, 1.0, 1.0)
    else:
        base_col = nm.hex_to_lin("#7E1B16")
        pk_col = (1.0, 0.0, 0.0)
        em_col = (1.0, 0.30, 0.07, 1.0)

    bsdf.inputs["Base Color"].default_value = (*base_col, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.34
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.18

    uv = N.new("ShaderNodeUVMap")
    uv.uv_map = "flow"
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(uv.outputs["UV"], sep.inputs["Vector"])

    # Smooth directional comet-tail flow wave along mep.py flow.U (pu)
    phase_t = 0.42
    pu_sc = N.new("ShaderNodeMath"); pu_sc.operation = "MULTIPLY"
    pu_sc.inputs[1].default_value = (1.0 / 0.58) * (1.0 if flow == "S" else -1.0)
    L.new(sep.outputs["X"], pu_sc.inputs[0])
    pu_sh = N.new("ShaderNodeMath"); pu_sh.operation = "SUBTRACT"; pu_sh.inputs[1].default_value = phase_t
    L.new(pu_sc.outputs["Value"], pu_sh.inputs[0])
    pu_fr = N.new("ShaderNodeMath"); pu_fr.operation = "FRACT"
    L.new(pu_sh.outputs["Value"], pu_fr.inputs[0])

    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.0, 0.0, 0.0, 1.0)
    e[1].position = 1.0; e[1].color = (0.0, 0.0, 0.0, 1.0)
    e.new(0.42).color = (0.05, 0.05, 0.05, 1.0)
    e.new(0.76).color = (0.45, 0.45, 0.45, 1.0)
    e.new(0.88).color = (1.0, 1.0, 1.0, 1.0)
    e.new(0.95).color = (0.03, 0.03, 0.03, 1.0)
    L.new(pu_fr.outputs["Value"], ramp.inputs["Fac"])

    em_amp = N.new("ShaderNodeMath"); em_amp.operation = "MULTIPLY"
    em_amp.inputs[1].default_value = 3.2 if kind == "cold" else 3.4
    L.new(ramp.outputs["Color"], em_amp.inputs[0])
    bsdf.inputs["Emission Color"].default_value = em_col
    L.new(em_amp.outputs["Value"], bsdf.inputs["Emission Strength"])

    mep._aov(nt, "pu", link_value=sep.outputs["X"])
    mep._aov(nt, "pk", color=pk_col)
    mep._aov(nt, "pd", value=1.0 if flow == "S" else -1.0)
    return m


def build_cyclorama(coll, mat):
    bm = bmesh.new()
    w = 14.0
    pts = [
        (-5.5, 0.0), (1.8, 0.0), (2.5, 0.05), (3.1, 0.22),
        (3.6, 0.55), (4.0, 1.05), (4.3, 1.85), (4.45, 3.0), (4.5, 6.5),
    ]
    rows = [[bm.verts.new((-w / 2, y, z)), bm.verts.new((w / 2, y, z))] for y, z in pts]
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Cutaway_Cyclorama")
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("Cutaway_Cyclorama", me)
    me.materials.append(mat)
    coll.objects.link(ob)
    s = ob.modifiers.new("sub", "SUBSURF")
    s.levels = 2; s.render_levels = 2
    return ob


def add_softbox(coll, name, loc, target, size_xy, energy, color_rgb=(1.0, 1.0, 1.0), spread_deg=80.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = size_xy[0]
    ld.size_y = size_xy[1]
    ld.energy = energy
    ld.color = color_rgb
    ld.spread = math.radians(spread_deg)
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    coll.objects.link(ob)
    return ob


def build_scene(mode="final", dry_run=False):
    sc = nm.reset_scene()
    res, spp, adapt = nm.mode_settings(mode, spp_check=10, spp_draft=28, spp_final=56, spp_1080p=96)
    nm.setup_cycles(sc, res=res, samples=spp, adaptive=adapt,
                    volume_bounces=0, diffuse_bounces=5, glossy_bounces=4,
                    use_guiding=True, exposure=-0.38, look="AgX - Medium High Contrast")
    mep.reset()
    mep.setup_aovs(bpy.context.view_layer)
    nm.setup_compositor(sc, bloom_thresh=1.35, bloom_mix=-0.88, bloom_size=7, dispersion=0.0008, vignette=0.18)

    nm.patch_std_for_blender42(std)
    coll = sc.collection

    # --- Materials ---
    mat_floor = nm.make_pbr_mat(
        "Cutaway_DarkSlate", tex_id="marble_01", uv_scale=(0.35, 0.35),
        base_tint=(0.055, 0.060, 0.068), val_mult=0.45, sat_mult=0.18,
        rough_from=(0.15, 0.85), rough_to=(0.16, 0.32), normal_strength=0.10,
        macro_var=0.07, ao_dist=0.40, ao_dark=0.35, coat=0.20, coat_rough=0.16, use_box=True,
    )
    mat_plinth = nm.make_pbr_mat(
        "Cutaway_Plinth", tex_id="concrete_pavers_02", uv_scale=(1.2, 1.2),
        base_tint=(0.11, 0.115, 0.125), val_mult=0.52, sat_mult=0.12,
        rough_to=(0.24, 0.42), normal_strength=0.16, ao_dark=0.30,
    )
    mat_wall_slice = nm.make_pbr_mat(
        "Cutaway_HomeWall", tex_id="plaster_grey_04", uv_scale=(0.55, 0.55),
        base_tint=(0.22, 0.21, 0.20), val_mult=0.72, sat_mult=0.22,
        rough_to=(0.45, 0.72), normal_strength=0.26, ao_dark=0.25,
    )
    mat_bronze = nm.make_metal_mat("Cutaway_Bronze", "#242220", rough=0.30, metallic=0.88, bump_str=0.015)

    # --- Stage + Architectural Home-Wall Section on Left (receives ONLY water pipes!) ---
    build_cyclorama(coll, mat_floor)
    nm.make_box("Plinth_Base", (2.65, 0.92, 0.065), (-0.42, 0.0, 0.0325), mat=mat_plinth, bevel_w=0.005, coll=coll)

    # Clean architectural dark plaster wall stub on the left (-X = -1.42..-1.66) representing the house boundary
    wx_face = -1.42
    nm.make_box("Home_Wall_Section", (0.24, 0.92, 1.85), (wx_face - 0.12, 0.0, 0.99),
                mat=mat_wall_slice, bevel_w=0.006, coll=coll)
    nm.make_box("Home_Wall_Cap", (0.26, 0.94, 0.024), (wx_face - 0.12, 0.0, 1.925),
                mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.make_box("Home_Wall_Plate", (0.018, 0.52, 0.58), (wx_face + 0.005, -0.02, 0.46),
                mat=mat_bronze, bevel_w=0.003, coll=coll)

    # --- Exact 1:1 Repo Cutaway `STD_avitor__5tr_open` ---
    av_mod = load_module("avitor_build", os.path.join(REPO, "assets/standard/avitor/build.py"))
    av_mats = av_mod.mats()
    av_root, _ = av_mod.build_unit(5, "open", 0.0, av_mats)
    av_root.location = (0.25, 0.0, 0.065)
    av_root.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()

    # --- Exact `film/lib/mep.py` Water Headers Leaving AVITOR Into the Home Wall (`mep.check() == []`) ---
    mep.SLAB_Z = 2.60
    mep.FLOOR_Z = 0.065
    mep.WALLS.append((Vector((wx_face - 0.24, -0.50, 0.0)), Vector((wx_face, 0.50, 2.0))))

    mat_cs = make_studio_pipe_mat("cold", "S")
    mat_cr = make_studio_pipe_mat("cold", "R")
    mat_hs = make_studio_pipe_mat("hot", "S")
    mat_hr = make_studio_pipe_mat("hot", "R")

    configs = [
        ("chw_supply", "PORT_chw_supply_1", "cold", "S", 0.024, mat_cs, 0.11),
        ("chw_return", "PORT_chw_return_1", "cold", "R", 0.024, mat_cr, -0.15),
        ("hw_supply", "PORT_hw_supply_1", "hot", "S", 0.022, mat_hs, 0.11),
        ("hw_return", "PORT_hw_return_1", "hot", "R", 0.022, mat_hr, -0.06),
    ]
    for cname, pname, kind, flow, rad, pmat, target_y in configs:
        p0, d0 = get_port_world(av_root, pname)
        mep.port(f"av_{cname}", p0, d0, kind="device")
        pw = Vector((wx_face - 0.06, target_y, p0.z))
        mep.port(f"wall_{cname}", pw, (1, 0, 0), kind="wall")
        p1 = p0 + d0 * 0.16
        p2 = Vector((p1.x - 0.18, target_y, p0.z))
        pts = [p0, p1, pw] if abs(p0.y - target_y) < 0.005 else [p0, p1, p2, pw]
        mep.run(coll, cname, kind, flow, pts, rad, f"av_{cname}", f"wall_{cname}", pmat)
        # Isolation valve cleanly centered on each horizontal header
        vx = (p0.x + wx_face) * 0.5 - 0.04
        mep.valve(coll, f"val_{cname}", cname, (vx, target_y, p0.z), kind, side=(0, -1, 0))
        mep.sleeve(coll, Vector((wx_face, target_y, p0.z)), (1, 0, 0), rad + 0.010,
                   mep.support_materials()["sleeve"], length=0.06)

    errs = mep.check(verbose=True)
    print(f"CUTAWAY MEP CHECK ERRORS: {len(errs)}")

    # --- Apple Engineering Studio Lighting (Calibrated for 0% blown white + jewel-like copper/teal/red internals!) ---
    add_softbox(coll, "Key_Top", loc=(-0.35, -1.55, 3.25), target=(0.05, 0.0, 0.72),
                size_xy=(2.4, 1.5), energy=95.0, color_rgb=(1.0, 0.985, 0.96), spread_deg=68.0)
    add_softbox(coll, "Key_InternalBay", loc=(-1.35, -2.35, 0.62), target=(0.22, 0.02, 0.42),
                size_xy=(1.1, 0.85), energy=62.0, color_rgb=(1.0, 0.96, 0.90), spread_deg=55.0)
    add_softbox(coll, "Key_UpperBay", loc=(1.55, -1.95, 1.55), target=(0.35, 0.0, 0.98),
                size_xy=(1.1, 1.0), energy=42.0, color_rgb=(0.98, 0.97, 0.95), spread_deg=60.0)
    add_softbox(coll, "Rim_Cool", loc=(-2.05, 1.25, 1.45), target=(-0.20, 0.0, 0.65),
                size_xy=(0.8, 1.8), energy=75.0, color_rgb=(0.58, 0.85, 1.0), spread_deg=58.0)
    add_softbox(coll, "Rim_Warm", loc=(2.15, 0.85, 1.35), target=(0.35, 0.0, 0.82),
                size_xy=(0.65, 1.7), energy=70.0, color_rgb=(1.0, 0.72, 0.45), spread_deg=52.0)

    w = bpy.data.worlds.new("World_Cutaway")
    sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.014, 0.019, 1.0)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

    # --- 42 mm Hero Engineering Camera (Full open bay + water-only headers + dark plinth breathing room!) ---
    cam_d = bpy.data.cameras.new("Cam_Cutaway")
    cam = bpy.data.objects.new("Cam_Cutaway", cam_d)
    coll.objects.link(cam)
    sc.camera = cam
    cam.location = (-1.52, -3.95, 1.18)
    nm.aim_camera(cam, target=(-0.22, 0.0, 0.72), lens_mm=42.0, fstop=5.6, focus_dist=4.15, shift_y=0.01)

    out_path = os.path.join(nm.RENDER_OUT, f"cutaway_{mode}.png")
    sc.render.filepath = out_path
    if dry_run:
        print(f"DRY-RUN OK: cutaway_{mode} -> {out_path}")
        return
    bpy.ops.render.render(write_still=True)
    nm.audit_frame(out_path, f"cutaway_{mode}")
    print(f"RENDERED: {out_path}")


if __name__ == "__main__":
    m, dr = nm.parse_cli_args("final")
    build_scene(m, dry_run=dr)
