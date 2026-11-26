"""Shot 4 (`[one]`, 0:38-0:47): Apple-Keynote Obsidian Studio Reveal of Exact 1:1 AVITOR v4.
Script beat: "This is one machine, and we call it AVITOR."
- Exact 1:1 `STD_avitor__5tr_closed` from `assets/standard/avitor/build.py` (Rule 7b).
- Brushed dark slate architectural plinth & seamless obsidian studio cyclorama.
- Sculpted Apple-style 3-point studio lighting: large overhead softbox + subtle cool-ice left rim
  (symbolising chilled water) + subtle warm-amber right rim (symbolising hot water), calibrated so
  the matte powder-coat cabinet reads clean ~sRGB 205-225 with 0.0% blown highlights.
- Subtle brushed-slate floor specular reflection + crisp 50 mm telephoto product perspective.

Run:
  blender -b --python render_studio_reveal.py -- --mode check
  blender -b --python render_studio_reveal.py -- --mode 1080p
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

import bpy
import bmesh
from mathutils import Vector
import new_method as nm
import std


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_cyclorama(coll, mat):
    """Smooth architectural studio infinity sweep behind AVITOR."""
    bm = bmesh.new()
    w = 14.0
    pts = [
        (-5.5, 0.0), (1.8, 0.0), (2.4, 0.04), (3.0, 0.18),
        (3.5, 0.48), (3.9, 0.95), (4.2, 1.65), (4.35, 2.60), (4.4, 6.5),
    ]
    rows = []
    for y, z in pts:
        rows.append([bm.verts.new((-w / 2, y, z)), bm.verts.new((w / 2, y, z))])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Studio_Cyclorama")
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("Studio_Cyclorama", me)
    me.materials.append(mat)
    coll.objects.link(ob)
    s = ob.modifiers.new("sub", "SUBSURF")
    s.levels = 2; s.render_levels = 2
    return ob


def add_softbox(coll, name, loc, target, size_xy, energy, color_rgb=(1.0, 1.0, 1.0), spread_deg=85.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = size_xy[0]
    ld.size_y = size_xy[1]
    ld.energy = energy
    ld.color = color_rgb
    ld.spread = math.radians(spread_deg)
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    coll.objects.link(ob)
    return ob


def build_scene(mode="final", dry_run=False):
    sc = nm.reset_scene()
    res, spp, adapt = nm.mode_settings(mode, spp_check=10, spp_draft=28, spp_final=56, spp_1080p=96)
    nm.setup_cycles(sc, res=res, samples=spp, adaptive=adapt,
                    volume_bounces=0, diffuse_bounces=4, glossy_bounces=4,
                    use_guiding=True, exposure=-0.08, look="AgX - Medium High Contrast")
    nm.setup_compositor(sc, bloom_thresh=1.45, bloom_mix=-0.88, bloom_size=7, dispersion=0.0008, vignette=0.20)

    nm.patch_std_for_blender42(std)
    coll = sc.collection

    # --- Materials ---
    mat_floor = nm.make_pbr_mat(
        "Studio_DarkSlate", tex_id="marble_01", uv_scale=(0.35, 0.35),
        base_tint=(0.055, 0.058, 0.065), val_mult=0.45, sat_mult=0.18,
        rough_from=(0.15, 0.85), rough_to=(0.14, 0.30), normal_strength=0.10,
        macro_var=0.08, macro_scale=0.35, ao_dist=0.45, ao_dark=0.35,
        coat=0.24, coat_rough=0.14, use_box=True,
    )
    mat_plinth = nm.make_pbr_mat(
        "Studio_BasaltPlinth", tex_id="concrete_pavers_02", uv_scale=(1.2, 1.2),
        base_tint=(0.10, 0.105, 0.115), val_mult=0.52, sat_mult=0.12,
        rough_from=(0.2, 0.85), rough_to=(0.24, 0.42), normal_strength=0.18,
        macro_var=0.04, ao_dist=0.25, ao_dark=0.30,
    )
    mat_trim = nm.make_metal_mat("Studio_ChampagneTrim", "#8E8068", rough=0.26, metallic=0.92, bump_str=0.01)

    # --- Stage & Low Architectural Pedestal ---
    build_cyclorama(coll, mat_floor)
    # Recessed brushed slate plinth with razor-thin anodized brass shadow trim
    nm.make_box("Plinth_Base", (1.48, 0.90, 0.065), (0.0, 0.0, 0.0325), mat=mat_plinth, bevel_w=0.005, coll=coll)
    nm.make_box("Plinth_Trim", (1.49, 0.91, 0.006), (0.0, 0.0, 0.062), mat=mat_trim, bevel_w=0.001, coll=coll)

    # --- Exact 1:1 AVITOR v4 (`STD_avitor__5tr_closed`, Rule 7b) ---
    av_mod = load_module("avitor_build", os.path.join(REPO, "assets/standard/avitor/build.py"))
    av_mats = av_mod.mats()
    av_root, _ = av_mod.build_unit(5, "closed", 0.0, av_mats)
    av_root.location = (0.0, 0.0, 0.065)
    # Classic 3/4 keynote hero angle showing front fan grille, AVITOR branding, AND left brass water nozzles!
    av_root.rotation_euler = (0.0, 0.0, math.radians(-22.0))

    # --- Sculpted Apple-Keynote Lighting Rig ---
    # 1. Overhead softbox key (clean soft gradient down the powder-coat cabinet & subtle dark floor pool)
    add_softbox(coll, "Key_Overhead", loc=(0.35, -1.25, 3.25), target=(0.0, 0.0, 0.78),
                size_xy=(2.2, 1.4), energy=135.0, color_rgb=(1.0, 0.985, 0.965), spread_deg=65.0)
    # 2. Front-right soft sculpted fill (reveals brushed fan guard & embossed panel seams without flattening)
    add_softbox(coll, "Fill_FrontRight", loc=(2.45, -2.55, 1.45), target=(0.0, 0.0, 0.78),
                size_xy=(1.5, 1.8), energy=55.0, color_rgb=(0.98, 0.96, 0.93), spread_deg=78.0)
    # 3. Cool-ice left rim (kisses the brass side nozzles & left chamfer — visual nod to chilled water!)
    add_softbox(coll, "Rim_CoolLeft", loc=(-2.35, 0.55, 1.35), target=(-0.20, 0.0, 0.72),
                size_xy=(0.65, 1.85), energy=115.0, color_rgb=(0.56, 0.84, 1.0), spread_deg=55.0)
    # 4. Warm-amber right rim (kisses the right louver side & lid edge — visual nod to hot water!)
    add_softbox(coll, "Rim_WarmRight", loc=(2.20, 0.85, 1.28), target=(0.20, 0.0, 0.76),
                size_xy=(0.55, 1.75), energy=110.0, color_rgb=(1.0, 0.70, 0.42), spread_deg=55.0)
    # 5. Subtle floor graze behind unit so silhouette separates cleanly from the obsidian sweep
    add_softbox(coll, "Back_SweepGlow", loc=(0.0, 2.35, 1.15), target=(0.0, 3.65, 0.95),
                size_xy=(2.4, 1.0), energy=65.0, color_rgb=(0.74, 0.84, 1.0), spread_deg=95.0)

    # Dark studio world (zero ambient wash)
    w = bpy.data.worlds.new("World_Studio")
    sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.014, 0.018, 1.0)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

    # --- 48 mm Hero Product Camera (Full cabinet + plinth + dark slate floor reflection!) ---
    cam_d = bpy.data.cameras.new("Cam_StudioReveal")
    cam = bpy.data.objects.new("Cam_StudioReveal", cam_d)
    coll.objects.link(cam)
    sc.camera = cam
    cam.location = (-1.38, -4.35, 1.08)
    nm.aim_camera(cam, target=(-0.02, 0.0, 0.76), lens_mm=46.0, fstop=5.6, focus_dist=4.55, shift_y=0.01)

    out_path = os.path.join(nm.RENDER_OUT, f"studio_reveal_{mode}.png")
    sc.render.filepath = out_path
    if dry_run:
        print(f"DRY-RUN OK: studio_reveal_{mode} -> {out_path}")
        return
    bpy.ops.render.render(write_still=True)
    nm.audit_frame(out_path, f"studio_reveal_{mode}")
    print(f"RENDERED: {out_path}")


if __name__ == "__main__":
    m, dr = nm.parse_cli_args("final")
    build_scene(m, dry_run=dr)
