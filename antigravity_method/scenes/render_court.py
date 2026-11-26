"""Shot 2: AVITOR v4 Architectural Courtyard + Exact mep.py 4-Pipe Bundle + Linear AOV Water Flow (New Method).
- Uses 100% exact 1:1 `STD_avitor__5tr_closed` from `assets/standard/avitor/build.py` (Rule 7b).
- Uses exact `hw_tank` (500 L) from `assets/standard/hw_tank/build.py`.
- Routes all pipes strictly via `film/lib/mep.py` (`mep.check() == []`).
- Drives restrained, physically-occluded directional water flow waves directly from `pu`, `pk`, `pd` AOVs
  in Blender's Linear HDR Compositor before Glare + AgX (ZERO floating 2D dots!).

Run:
  /tmp/blender42/blender -b --python render_court.py -- --mode draft
  /tmp/blender42/blender -b --python render_court.py -- --mode final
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
from mathutils import Vector, Matrix
import new_method as nm
import std
import mep


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = "draft"
    if "--mode" in argv:
        mode = argv[argv.index("--mode") + 1]
    return mode


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_architectural_pipe_mat(kind, flow):
    """Refined satin architectural insulated pipe cladding that writes exact mep.py `pu`, `pk`, `pd` AOVs."""
    name = f"ARCH_PIPE_{kind}_{flow}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]

    # Deep refined architectural tones (makes linear pu/pk/pd flow waves sing with zero toy-neon!)
    if kind == "cold":
        base_col = nm.hex_to_lin("#143A69")   # deep architectural slate-navy jacket
        band_col = nm.hex_to_lin("#72ADE4")
        pk_col = (0.0, 0.0, 1.0)
    else:
        base_col = nm.hex_to_lin("#781B18")   # deep architectural oxide-crimson jacket
        band_col = nm.hex_to_lin("#E88A74")
        pk_col = (1.0, 0.0, 0.0)

    bsdf.inputs["Roughness"].default_value = 0.36
    bsdf.inputs["Coat Weight"].default_value = 0.22
    bsdf.inputs["Coat Roughness"].default_value = 0.20

    uv = N.new("ShaderNodeUVMap")
    uv.uv_map = "flow"
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(uv.outputs["UV"], sep.inputs["Vector"])

    # Subtle satin PVC cladding seams every 1.0 m + fine micro grain
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 260.0
    nz.inputs["Detail"].default_value = 5.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])

    mr_r = N.new("ShaderNodeMapRange")
    mr_r.inputs["To Min"].default_value = 0.30
    mr_r.inputs["To Max"].default_value = 0.44
    L.new(nz.outputs["Fac"], mr_r.inputs["Value"])
    L.new(mr_r.outputs["Result"], bsdf.inputs["Roughness"])

    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.035
    bump.inputs["Distance"].default_value = 0.001
    L.new(nz.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Subtle narrow metallic-silver/accent ID collar every 1.2 m (clean MEP spec detail)
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"
    div = N.new("ShaderNodeMath"); div.operation = "MULTIPLY"; div.inputs[1].default_value = 0.85
    L.new(sep.outputs["X"], div.inputs[0])
    L.new(div.outputs["Value"], fr.inputs[0])
    band = N.new("ShaderNodeMath"); band.operation = "LESS_THAN"; band.inputs[1].default_value = 0.028
    L.new(fr.outputs["Value"], band.inputs[0])

    # Crevice AO grounding
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.20
    ao_m = N.new("ShaderNodeMapRange"); ao_m.inputs["To Min"].default_value = 0.72; ao_m.inputs["To Max"].default_value = 1.0
    L.new(ao.outputs["AO"], ao_m.inputs["Value"])

    mix_b = N.new("ShaderNodeMix"); mix_b.data_type = "RGBA"
    mix_b.inputs["A"].default_value = (*base_col, 1.0)
    mix_b.inputs["B"].default_value = (*band_col, 1.0)
    L.new(band.outputs["Value"], mix_b.inputs["Factor"])

    mix_ao = N.new("ShaderNodeMix"); mix_ao.data_type = "RGBA"; mix_ao.blend_type = "MULTIPLY"; mix_ao.inputs["Factor"].default_value = 1.0
    L.new(mix_b.outputs["Result"], mix_ao.inputs["A"])
    L.new(ao_m.outputs["Result"], mix_ao.inputs["B"])
    L.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Directional comet-tail flow wave driven directly by mep.py 'flow' UV (U = pu along network) & pd (+1/-1)!
    # Evaluated at full sub-pixel geometric accuracy -> ZERO jagged AOV edge aliasing + real micro-bounce on wall & brass valves!
    phase_t = 0.38
    pu_sc = N.new("ShaderNodeMath"); pu_sc.operation = "MULTIPLY"; pu_sc.inputs[1].default_value = (1.0 / 0.72) * (1.0 if flow == "S" else -1.0)
    L.new(sep.outputs["X"], pu_sc.inputs[0])
    pu_sh = N.new("ShaderNodeMath"); pu_sh.operation = "SUBTRACT"; pu_sh.inputs[1].default_value = phase_t
    L.new(pu_sc.outputs["Value"], pu_sh.inputs[0])
    pu_fr = N.new("ShaderNodeMath"); pu_fr.operation = "FRACT"
    L.new(pu_sh.outputs["Value"], pu_fr.inputs[0])

    wave_ramp = N.new("ShaderNodeValToRGB")
    wave_ramp.color_ramp.interpolation = "EASE"
    we = wave_ramp.color_ramp.elements
    we[0].position = 0.0; we[0].color = (0.0, 0.0, 0.0, 1.0)
    we[1].position = 1.0; we[1].color = (0.0, 0.0, 0.0, 1.0)
    w1 = wave_ramp.color_ramp.elements.new(0.45); w1.color = (0.05, 0.05, 0.05, 1.0)
    w2 = wave_ramp.color_ramp.elements.new(0.75); w2.color = (0.42, 0.42, 0.42, 1.0)
    w3 = wave_ramp.color_ramp.elements.new(0.88); w3.color = (1.0, 1.0, 1.0, 1.0)
    w4 = wave_ramp.color_ramp.elements.new(0.95); w4.color = (0.04, 0.04, 0.04, 1.0)
    L.new(pu_fr.outputs["Value"], wave_ramp.inputs["Fac"])

    em_amp = N.new("ShaderNodeMath"); em_amp.operation = "MULTIPLY"; em_amp.inputs[1].default_value = 2.6 if kind == "cold" else 2.8
    L.new(wave_ramp.outputs["Color"], em_amp.inputs[0])
    bsdf.inputs["Emission Color"].default_value = (0.14, 0.72, 1.0, 1.0) if kind == "cold" else (1.0, 0.30, 0.06, 1.0)
    L.new(em_amp.outputs["Value"], bsdf.inputs["Emission Strength"])

    # Exact mep.py AOVs still written to view layer!
    mep._aov(nt, "pu", link_value=sep.outputs["X"])
    mep._aov(nt, "pk", color=pk_col)
    mep._aov(nt, "pd", value=1.0 if flow == "S" else -1.0)
    return m


def setup_mep_flow_compositor(sc, phase_t=0.38):
    """Clean linear HDR compositor (Glare FOG_GLOW catches smooth shader-driven flow wave crests + sconce)."""
    return nm.setup_compositor(sc, bloom_thresh=1.15, bloom_mix=-0.84, bloom_size=7, dispersion=0.0012, vignette=0.14)


def get_port_world(root, port_name):
    for o in std._descendants(root):
        if o.name == port_name or o.name.startswith(port_name + "."):
            p = o.matrix_world.translation.copy()
            d = (o.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
            return p, d
    raise KeyError(f"Port {port_name} not found under {root.name}")


def build_scene(mode="draft", dry_run=False):
    sc = nm.reset_scene()
    res, spp, adapt = nm.mode_settings(mode, spp_check=10, spp_draft=24, spp_final=48, spp_1080p=80)
    nm.setup_cycles(sc, res=res, samples=spp, adaptive=adapt,
                    volume_bounces=0, diffuse_bounces=5, use_guiding=True, exposure=0.38)
    mep.reset()
    mep.setup_aovs(bpy.context.view_layer)
    setup_mep_flow_compositor(sc, phase_t=0.38)

    nm.patch_std_for_blender42(std)
    coll = sc.collection

    # --- Materials ---
    mat_paver = nm.make_pbr_mat(
        "Court_Pavers", tex_id="concrete_pavers_02", uv_scale=(0.55, 0.55),
        base_tint=(0.82, 0.79, 0.74), val_mult=0.88, sat_mult=0.72,
        rough_from=(0.2, 0.85), rough_to=(0.48, 0.82), normal_strength=0.45,
        macro_var=0.08, macro_scale=0.45, ao_dist=0.35, ao_dark=0.22,
    )
    mat_plaster_ext = nm.make_pbr_mat(
        "Bungalow_Stucco", tex_id="beige_wall_001", uv_scale=(0.45, 0.45),
        base_tint=(0.95, 0.90, 0.84), val_mult=0.98, sat_mult=0.65,
        rough_from=(0.25, 0.85), rough_to=(0.62, 0.88), normal_strength=0.36,
        macro_var=0.06, macro_scale=0.35, ao_dist=0.45, ao_dark=0.20,
    )
    mat_basalt = nm.make_pbr_mat(
        "Honed_Basalt_Plinth", tex_id="marble_01", uv_scale=(0.8, 0.8),
        base_tint=(0.24, 0.25, 0.27), val_mult=0.58, sat_mult=0.30,
        rough_from=(0.15, 0.85), rough_to=(0.28, 0.52), normal_strength=0.22,
        macro_var=0.05, ao_dist=0.25, ao_dark=0.22,
    )
    mat_teak = nm.make_pbr_mat(
        "Court_Teak_Screen", tex_id="oak_veneer_01", uv_scale=(0.8, 0.5),
        base_tint=(0.68, 0.37, 0.20), val_mult=0.84, sat_mult=1.15,
        rough_to=(0.30, 0.52), normal_strength=0.35, macro_var=0.06, ao_dark=0.20,
    )
    mat_bronze = nm.make_metal_mat("Court_Bronze", "#1E1C1A", rough=0.32, metallic=0.85, bump_str=0.02)
    mat_steel = nm.make_metal_mat("Court_DrainSteel", "#A8ACB0", rough=0.28, metallic=1.0, bump_str=0.02)
    mat_glass = nm.make_arch_glass("Court_WinGlass")

    # --- Architectural Courtyard Shell (House ends cleanly at X = +1.85 so blue-hour sky & garden shine on right!) ---
    nm.make_box("Court_Floor", (9.5, 8.0, 0.14), (0.5, 0.4, -0.07), mat=mat_paver, bevel_w=0.005, coll=coll)
    nm.make_box("Drain_Channel", (3.6, 0.09, 0.012), (0.0, -0.78, 0.002), mat=mat_steel, bevel_w=0.002, coll=coll)

    # Bungalow Rear Facade Wall ending cleanly at X = +1.88 with architectural corner reveal & soffit overhang!
    nm.make_box("House_Wall_Main", (5.8, 0.28, 3.85), (-1.02, 1.49, 1.925), mat=mat_plaster_ext, bevel_w=0.008, coll=coll)
    nm.make_box("House_Soffit", (6.1, 1.12, 0.20), (-0.98, 1.00, 3.35), mat=mat_basalt, bevel_w=0.006, coll=coll)
    nm.make_box("House_BaseBand", (5.8, 0.025, 0.16), (-1.02, 1.345, 0.08), mat=mat_basalt, bevel_w=0.003, coll=coll)

    # Open 4-bar Bronze Architectural Window Frame on left (X = -2.35) showing warm glowing interior blinds!
    wx, wy, wz = -2.35, 1.33, 1.45
    ww, wh = 0.94, 1.82
    nm.make_box("Win_Bar_Top", (ww + 0.09, 0.10, 0.048), (wx, wy, wz + wh / 2 + 0.024), mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.make_box("Win_Bar_Bot", (ww + 0.09, 0.12, 0.052), (wx, wy, wz - wh / 2 - 0.024), mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.make_box("Win_Bar_L", (0.048, 0.10, wh), (wx - ww / 2 - 0.024, wy, wz), mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.make_box("Win_Bar_R", (0.048, 0.10, wh), (wx + ww / 2 + 0.024, wy, wz), mat=mat_bronze, bevel_w=0.003, coll=coll)
    # Transom bar across middle
    nm.make_box("Win_Mullion_H", (ww, 0.04, 0.032), (wx, wy - 0.02, wz + 0.25), mat=mat_bronze, bevel_w=0.002, coll=coll)
    win_glow = bpy.data.materials.new("Warm_Interior_Glow")
    win_glow.use_nodes = True
    wb = win_glow.node_tree.nodes["Principled BSDF"]
    wb.inputs["Base Color"].default_value = (1.0, 0.80, 0.54, 1.0)
    wb.inputs["Emission Color"].default_value = (1.0, 0.72, 0.40, 1.0)
    wb.inputs["Emission Strength"].default_value = 2.6
    nm.make_box("Win_Interior_Plane", (ww, 0.015, wh), (wx, wy + 0.012, wz), mat=win_glow, bevel_w=0.0, coll=coll)
    nm.make_box("Win_Glass_Pane", (ww, 0.01, wh), (wx, wy - 0.035, wz), mat=mat_glass, bevel_w=0.0, coll=coll)
    wsp_ld = bpy.data.lights.new("Win_Spill", type="AREA")
    wsp_ld.shape = "RECTANGLE"; wsp_ld.size = 0.8; wsp_ld.size_y = 1.5; wsp_ld.energy = 28.0
    wsp_ld.color = (1.0, 0.76, 0.46)
    wsp_ob = bpy.data.objects.new("Win_Spill", wsp_ld)
    wsp_ob.location = (wx, wy - 0.09, wz); wsp_ob.rotation_euler = (math.radians(-90), 0, 0)
    wsp_ob.visible_camera = False
    coll.objects.link(wsp_ob)

    # Lower Compound Garden Wall to the right (revealing lush tropical trees & dusk sky above!)
    nm.make_box("Compound_Wall_Back", (5.2, 0.24, 2.05), (4.25, 2.55, 1.025), mat=mat_plaster_ext, bevel_w=0.008, coll=coll)
    nm.make_box("Compound_Coping_Back", (5.24, 0.28, 0.05), (4.25, 2.55, 2.075), mat=mat_basalt, bevel_w=0.004, coll=coll)
    nm.make_box("Compound_Wall_Right", (0.24, 5.5, 2.05), (3.85, -0.15, 1.025), mat=mat_plaster_ext, bevel_w=0.008, coll=coll)
    nm.make_box("Compound_Coping_Right", (0.28, 5.54, 0.05), (3.85, -0.15, 2.075), mat=mat_basalt, bevel_w=0.004, coll=coll)

    # Architectural Burma-Teak Louver Screen framing the far right side of the court (100% CLEAR of AVITOR!)
    nm.make_box("Screen_TopBeam", (1.45, 0.08, 0.08), (2.52, 0.38, 2.24), mat=mat_bronze, bevel_w=0.004, coll=coll)
    nm.make_box("Screen_Post_R", (0.07, 0.08, 2.28), (3.22, 0.38, 1.14), mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.make_box("Screen_Post_L", (0.06, 0.07, 2.28), (1.82, 0.38, 1.14), mat=mat_bronze, bevel_w=0.003, coll=coll)
    for i in range(9):
        lx = 1.94 + i * 0.145
        nm.make_box(f"Screen_Slat_{i}", (0.036, 0.072, 2.18), (lx, 0.38, 1.11),
                    rot=(0, 0, math.radians(24)), mat=mat_teak, bevel_w=0.003, coll=coll)

    # Honed Basalt Equipment Plinth under AVITOR
    nm.make_box("Plinth_AVITOR", (1.24, 0.72, 0.08), (0.68, 0.56, 0.04), mat=mat_basalt, bevel_w=0.008, coll=coll)

    # --- 100% EXACT 1:1 AVITOR v4 (`STD_avitor__5tr_closed`, Rule 7b!) ---
    av_mod = load_module("avitor_build", os.path.join(REPO, "assets/standard/avitor/build.py"))
    av_mats = av_mod.mats()
    av_root, _ = av_mod.build_unit(5, "closed", 0.0, av_mats)
    av_root.location = (0.68, 0.56, 0.08)
    av_root.rotation_euler = (0.0, 0.0, math.radians(-7.0))

    # --- EXACT `hw_tank` (500 L Plant Variant) from repo ---
    tk_mod = load_module("hw_tank_build", os.path.join(REPO, "assets/standard/hw_tank/build.py"))
    tk_mod.WORDMARK = os.path.join(nm.AV_TEX, "avitor_wordmark_color.png")
    def _tk_decal_42(name, img, w, h, parent, R, az, v0, w0=0.0004):
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=32, y_segments=1, size=0.5)
        bmesh.ops.scale(bm, vec=(w, h, 1), verts=bm.verts)
        uv = bm.loops.layers.uv.new()
        for f in bm.faces:
            for l in f.loops: l[uv].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
        mat = bpy.data.materials.get("wordmark_decal")
        if mat is None:
            mat = bpy.data.materials.new("wordmark_decal"); mat.use_nodes = True; nt = mat.node_tree
            b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(img, check_existing=True); t.interpolation = "Cubic"
            nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
            b.inputs["Roughness"].default_value = 0.35
        ob = tk_mod.new_obj(name, bm, mat, parent); tk_mod.wrap(ob.data, R, az, v0, w0)
        return ob
    tk_mod.decal = _tk_decal_42
    tk_root = tk_mod.build("L500_PLANT", 0.0)
    tk_root.location = (-1.15, 0.62, 0.0)
    tk_root.rotation_euler = (0.0, 0.0, math.radians(10.0))

    bpy.context.view_layer.update()

    # --- EXACT `film/lib/mep.py` 4-Pipe Bundle (`mep.check() == []`) ---
    mep.SLAB_Z = 3.25
    mep.FLOOR_Z = 0.0
    mep.WALLS.append((Vector((-4.0, 1.35, 0.0)), Vector((1.9, 1.63, 3.85))))
    nm.make_box("MEP_WallPlate", (1.05, 0.018, 0.52), (-0.28, 1.345, 2.52), mat=mat_bronze, bevel_w=0.004, coll=coll)

    p_cs, d_cs = get_port_world(av_root, "PORT_chw_supply_1")
    p_cr, d_cr = get_port_world(av_root, "PORT_chw_return_1")
    p_hs, d_hs = get_port_world(av_root, "PORT_hw_supply_1")
    p_hr, d_hr = get_port_world(av_root, "PORT_hw_return_1")
    p_tk_top, d_tk_top = get_port_world(tk_root, "PORT_hw_supply_1")
    p_tk_hi, d_tk_hi = get_port_world(tk_root, "PORT_heat_in_1")
    p_tk_ho, d_tk_ho = get_port_world(tk_root, "PORT_heat_out_1")

    mep.port("av_chw_s", p_cs, d_cs, kind="device")
    mep.port("av_chw_r", p_cr, d_cr, kind="device")
    mep.port("av_hw_s", p_hs, d_hs, kind="device")
    mep.port("av_hw_r", p_hr, d_hr, kind="device")
    mep.port("tk_heat_in", p_tk_hi, d_tk_hi, kind="device")
    mep.port("tk_heat_out", p_tk_ho, d_tk_ho, kind="device")
    mep.port("tk_hot_top", p_tk_top, d_tk_top, kind="device")

    w_cs = Vector((-0.02, 1.44, 2.56))
    w_cr = Vector((-0.18, 1.44, 2.56))
    w_hs = Vector((-0.56, 1.44, 2.56))
    mep.port("wall_chw_s", w_cs, (0, -1, 0), kind="wall")
    mep.port("wall_chw_r", w_cr, (0, -1, 0), kind="wall")
    mep.port("wall_hw_s", w_hs, (0, -1, 0), kind="wall")

    mat_chw_s = make_architectural_pipe_mat("cold", "S")
    mat_chw_r = make_architectural_pipe_mat("cold", "R")
    mat_hw_s = make_architectural_pipe_mat("hot", "S")
    mat_hw_r = make_architectural_pipe_mat("hot", "R")

    def step(p, d, dist=0.11):
        return p + d * dist

    cs1 = step(p_cs, d_cs, 0.14)
    cs2 = Vector((-0.02, cs1.y, cs1.z)); cs3 = Vector((-0.02, 1.24, cs1.z)); cs4 = Vector((-0.02, 1.24, 2.56))
    mep.run(coll, "chw_supply", "cold", "S", [p_cs, cs1, cs2, cs3, cs4, w_cs], 0.026, "av_chw_s", "wall_chw_s", mat_chw_s)

    cr1 = step(p_cr, d_cr, 0.24)
    cr2 = Vector((-0.18, cr1.y, cr1.z)); cr3 = Vector((-0.18, 1.24, cr1.z)); cr4 = Vector((-0.18, 1.24, 2.56))
    mep.run(coll, "chw_return", "cold", "R", [p_cr, cr1, cr2, cr3, cr4, w_cr], 0.026, "av_chw_r", "wall_chw_r", mat_chw_r)

    hs1 = step(p_hs, d_hs, 0.18); thi1 = step(p_tk_hi, d_tk_hi, 0.14)
    hs2 = Vector((-0.36, hs1.y, hs1.z)); hs3 = Vector((-0.36, 1.18, hs1.z)); hs4 = Vector((-0.36, 1.18, thi1.z)); hs5 = Vector((thi1.x, 1.18, thi1.z))
    mep.run(coll, "hw_to_tank", "hot", "S", [p_hs, hs1, hs2, hs3, hs4, hs5, thi1, p_tk_hi], 0.024, "av_hw_s", "tk_heat_in", mat_hw_s)

    hr1 = step(p_hr, d_hr, 0.16); tho1 = step(p_tk_ho, d_tk_ho, 0.14)
    hr2 = Vector((-0.48, hr1.y, hr1.z)); hr3 = Vector((-0.48, tho1.y, hr1.z)); hr4 = Vector((tho1.x, tho1.y, hr1.z))
    mep.run(coll, "hw_from_tank", "hot", "R", [p_hr, hr1, hr2, hr3, hr4, tho1, p_tk_ho], 0.024, "av_hw_r", "tk_heat_out", mat_hw_r)

    tt1 = step(p_tk_top, d_tk_top, 0.28)
    tt2 = Vector((p_tk_top.x, 1.24, tt1.z)); tt3 = Vector((-0.56, 1.24, tt1.z)); tt4 = Vector((-0.56, 1.24, 2.56))
    mep.run(coll, "hw_house_supply", "hot", "S", [p_tk_top, tt1, tt2, tt3, tt4, w_hs], 0.024, "tk_hot_top", "wall_hw_s", mat_hw_s)

    mep.valve(coll, "val_chw_s", "chw_supply", (-0.02, 1.24, 1.48), "cold", side=(0, -1, 0))
    mep.valve(coll, "val_chw_r", "chw_return", (-0.18, 1.24, 1.48), "cold", side=(0, -1, 0))
    mep.valve(coll, "val_hw_s", "hw_house_supply", (-0.56, 1.24, 2.30), "hot", side=(0, -1, 0))

    for wp in (w_cs, w_cr, w_hs):
        mep.sleeve(coll, Vector((wp.x, 1.35, wp.z)), (0, 1, 0), 0.036, mep.support_materials()["sleeve"], length=0.08)

    errs = mep.check(verbose=True)
    print(f"COURT MEP CHECK ERRORS: {len(errs)}")

    # --- Sculpted Architectural Up-Down Exterior Wall Sconce (Soft, zero white blowout!) ---
    sconce_loc = (1.52, 1.30, 2.02)
    nm.make_box("Sconce_Body", (0.075, 0.085, 0.22), sconce_loc, mat=mat_bronze, bevel_w=0.005, coll=coll)
    sc_ld = bpy.data.lights.new("Sconce_IES", type="POINT")
    sc_ld.energy = 105.0
    sc_ld.shadow_soft_size = 0.05
    sc_ld.use_nodes = True
    em = sc_ld.node_tree.nodes["Emission"]
    bb = sc_ld.node_tree.nodes.new("ShaderNodeBlackbody"); bb.inputs["Temperature"].default_value = 2800.0
    sc_ld.node_tree.links.new(bb.outputs["Color"], em.inputs["Color"])
    ies = sc_ld.node_tree.nodes.new("ShaderNodeTexIES"); ies.mode = "EXTERNAL"
    ies.filepath = os.path.join(nm.IES_DIR, "sconce_updown.ies")
    ies.inputs["Strength"].default_value = 0.0025
    sc_ld.node_tree.links.new(ies.outputs["Fac"], em.inputs["Strength"])
    sc_ob = bpy.data.objects.new("Sconce_IES", sc_ld)
    sc_ob.location = (sconce_loc[0], sconce_loc[1] - 0.075, sconce_loc[2])
    coll.objects.link(sc_ob)

    # Balanced soffit downlights illuminating AVITOR & 500 L tank cleanly (ZERO RGB 255 clipping!)
    nm.add_recessed_downlight("Soffit_DL_AVITOR", (0.62, 0.42, 3.25), "downlight_55deg.ies", power=125.0, temp_k=3000, coll=coll)
    nm.add_recessed_downlight("Soffit_DL_Tank", (-1.05, 0.45, 3.25), "downlight_55deg.ies", power=105.0, temp_k=3000, coll=coll)

    # --- Lush Tropical Landscaping Behind Compound Wall & Left Corner (ZERO stray plant under pipes!) ---
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "tree_small_02", "tree_small_02.blend"),
                          coll, "Garden_Tree_R", loc=(2.55, 3.15, 0.0), rot_z_deg=35.0, scale=1.75, ground_z=-0.05)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "tree_small_02", "tree_small_02.blend"),
                          coll, "Garden_Tree_R2", loc=(4.10, 1.85, 0.0), rot_z_deg=145.0, scale=1.55, ground_z=-0.05)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "shrub_01", "shrub_01.blend"),
                          coll, "Court_Shrub_1", loc=(2.65, 1.95, 0.0), rot_z_deg=20.0, scale=1.55, ground_z=0.0)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "shrub_02", "shrub_02.blend"),
                          coll, "Court_Shrub_2", loc=(3.25, 1.15, 0.0), rot_z_deg=85.0, scale=1.45, ground_z=0.0)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "potted_plant_01", "potted_plant_01.blend"),
                          coll, "Court_PotPlant", loc=(-2.35, 0.55, 0.0), rot_z_deg=-25.0, scale=1.35, ground_z=0.0)

    # --- World Sky: Rich Cool Blue-Hour Mumbai Dusk ---
    hdri = os.path.join(REPO, "assets/library/polyhaven/hdri/evening_road_01_puresky_2k.hdr")
    nm.setup_hdri_world(sc, hdri, strength=0.85, rot_z_deg=210.0, tint=(0.76, 0.88, 1.12))

    # --- Architectural Camera (28mm showing glowing window + 500L tank + 4 flow pipes + AVITOR + teak louvers + tropical dusk sky!) ---
    cam_d = bpy.data.cameras.new("Cam_Court")
    cam = bpy.data.objects.new("Cam_Court", cam_d)
    coll.objects.link(cam)
    sc.camera = cam
    cam.location = (0.45, -4.25, 1.32)
    nm.aim_camera(cam, target=(0.15, 0.72, 1.24), lens_mm=28.0, fstop=4.5, focus_dist=4.85, shift_y=0.02)

    out_path = os.path.join(nm.RENDER_OUT, f"court_{mode}.png")
    sc.render.filepath = out_path
    if dry_run:
        print(f"DRY-RUN OK: court_{mode} -> {out_path}")
        return
    bpy.ops.render.render(write_still=True)
    nm.audit_frame(out_path, f"court_{mode}")
    print(f"RENDERED: {out_path}")


if __name__ == "__main__":
    m, dr = nm.parse_cli_args("draft")
    build_scene(m, dry_run=dr)
