"""Shared New-Method Blender Cycles library for AVITOR architectural & product showcase renders.
Implements every core technical fix from docs/reviews/2026-11-26_method_review.md:
- AgX Medium High Contrast + Linear HDR Compositor (Glare FOG_GLOW + subtle chromatic dispersion + vignette)
- Cycles OpenPGL Path Guiding + Light Tree + OIDN Accurate (RGB_ALBEDO_NORMAL)
- Real metric UVs + 2K PNG PBR shaders + dual-scale anti-tiling macro variation + AO crevice grounding
- Shadow/Diffuse-transparent architectural glass + window Light Portals
- Physical recessed dark-baffle IES downlights (never invisible giant 1.2m ceiling area lights)
- Auto-grounding asset loader for Poly Haven CC0 .blend models
- Quantitative frame audit helper
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

AM_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REPO = os.path.abspath(os.path.join(AM_DIR, ".."))
SCRATCH = os.environ.get("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")
PH_TEX = os.path.join(SCRATCH, "ph", "tex")
PH_MOD = os.path.join(SCRATCH, "ph", "models")
REPO_PH = os.path.join(REPO, "assets", "library", "polyhaven")
IES_DIR = os.path.join(AM_DIR, "ies")
ART_DIR = os.path.join(AM_DIR, "art")
AV_TEX = os.path.join(SCRATCH, "avitor_tex")
RENDER_OUT = os.environ.get("AVITOR_RENDER_OUT", os.path.join(SCRATCH, "renders"))
os.makedirs(RENDER_OUT, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    return sc


def srgb_to_lin(rgb):
    out = []
    for c in rgb:
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def hex_to_lin(h):
    h = h.lstrip("#")
    return srgb_to_lin([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def enable_best_cycles_device(sc):
    """Auto-select fastest Cycles backend: Apple Silicon METAL on macOS, OPTIX/CUDA on NVIDIA, CPU fallback."""
    force_cpu = os.environ.get("AVITOR_FORCE_CPU", "0") == "1"
    if force_cpu:
        sc.cycles.device = "CPU"
        return "CPU"
    prefs = bpy.context.preferences.addons.get("cycles")
    if not prefs:
        sc.cycles.device = "CPU"
        return "CPU"
    cp = prefs.preferences
    import platform
    order = ("METAL",) if platform.system() == "Darwin" else ("OPTIX", "CUDA", "HIP", "ONEAPI")
    for backend in order:
        try:
            cp.compute_device_type = backend
            cp.get_devices()
            gpu_found = False
            for d in cp.devices:
                if d.type == backend:
                    d.use = True
                    gpu_found = True
                else:
                    # On Apple Silicon Metal, keeping CPU unchecked avoids CPU dragging down GPU tiles
                    d.use = False
            if gpu_found:
                sc.cycles.device = "GPU"
                print(f"[new_method] Cycles GPU enabled: {backend}")
                return backend
        except Exception:
            continue
    sc.cycles.device = "CPU"
    print("[new_method] Cycles using CPU fallback")
    return "CPU"


def setup_cycles(sc, res=(1280, 720), samples=96, adaptive=0.015, volume_bounces=0,
                 diffuse_bounces=6, glossy_bounces=4, trans_bounces=8,
                 use_guiding=True, exposure=0.0, look="AgX - Medium High Contrast"):
    sc.render.engine = "CYCLES"
    backend = enable_best_cycles_device(sc)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = adaptive
    sc.cycles.adaptive_min_samples = min(24, max(8, samples // 4))

    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    if hasattr(sc.cycles, "denoising_prefilter"):
        sc.cycles.denoising_prefilter = "ACCURATE"
    if hasattr(sc.cycles, "denoising_use_gpu") and backend in ("METAL", "OPTIX", "CUDA"):
        sc.cycles.denoising_use_gpu = True

    sc.cycles.max_bounces = 10
    sc.cycles.diffuse_bounces = diffuse_bounces
    sc.cycles.glossy_bounces = glossy_bounces
    sc.cycles.transmission_bounces = trans_bounces
    sc.cycles.transparent_max_bounces = 10
    sc.cycles.volume_bounces = volume_bounces
    sc.cycles.volume_step_rate = 2.0
    sc.cycles.volume_max_steps = 64
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_direct = 0.0
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.use_persistent_data = True

    if hasattr(sc.cycles, "use_light_tree"):
        sc.cycles.use_light_tree = True
    # OpenPGL path guiding is CPU-only in Blender 4.x/5.x; enable cleanly when on CPU
    if hasattr(sc.cycles, "use_guiding"):
        sc.cycles.use_guiding = bool(use_guiding and backend == "CPU")
        if sc.cycles.use_guiding and hasattr(sc.cycles, "guiding_distribution_type"):
            sc.cycles.guiding_distribution_type = "PARALLAX_AWARE_VMM"
        if sc.cycles.use_guiding and hasattr(sc.cycles, "use_surface_guiding"):
            sc.cycles.use_surface_guiding = True

    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = look
    except Exception:
        sc.view_settings.look = "None"
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    return sc


def parse_cli_args(default_mode="final"):
    """Parse --mode (check|draft|final|1080p) and --dry-run flags passed after Blender's `--`."""
    import sys
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = default_mode
    if "--mode" in argv:
        mode = argv[argv.index("--mode") + 1]
    dry_run = "--dry-run" in argv
    return mode, dry_run


def mode_settings(mode, spp_check=10, spp_draft=24, spp_final=48, spp_1080p=80):
    """Standard resolution, sample count, and adaptive threshold for each render mode."""
    table = {
        "check": ((480, 270), spp_check, 0.035),
        "draft": ((960, 540), spp_draft, 0.025),
        "final": ((1280, 720), spp_final, 0.018),
        "1080p": ((1920, 1080), spp_1080p, 0.015),
    }
    if mode not in table:
        raise ValueError(f"Unknown --mode '{mode}' (expected one of {list(table)})")
    return table[mode]


def setup_compositor(sc, bloom_thresh=1.35, bloom_mix=-0.88, bloom_size=7,
                     dispersion=0.0012, vignette=0.12):
    """Linear HDR compositor running BEFORE AgX display transform (safe on Blender 4.2 through 5.x)."""
    try:
        if hasattr(sc, "use_nodes"):
            sc.use_nodes = True
        nt = getattr(sc, "node_tree", None)
        if nt is None:
            return None
        nt.nodes.clear()

        rl = nt.nodes.new("CompositorNodeRLayers")
        rl.location = (-600, 0)

        glare = nt.nodes.new("CompositorNodeGlare")
        glare.location = (-320, 0)
        glare.glare_type = "FOG_GLOW"
        glare.quality = "HIGH"
        if hasattr(glare, "threshold"):
            glare.threshold = bloom_thresh
        elif "Threshold" in glare.inputs:
            glare.inputs["Threshold"].default_value = bloom_thresh
        if hasattr(glare, "mix"):
            glare.mix = bloom_mix
        elif "Mix" in glare.inputs:
            glare.inputs["Mix"].default_value = bloom_mix
        if hasattr(glare, "size"):
            glare.size = bloom_size
        elif "Size" in glare.inputs:
            glare.inputs["Size"].default_value = bloom_size

        ld = nt.nodes.new("CompositorNodeLensdist")
        ld.location = (-60, 0)
        if hasattr(ld, "use_fit"):
            ld.use_fit = True
        for k in ("Distortion", "Distort"):
            if k in ld.inputs:
                ld.inputs[k].default_value = -0.002
        if "Dispersion" in ld.inputs:
            ld.inputs["Dispersion"].default_value = dispersion

        comp = nt.nodes.new("CompositorNodeComposite")
        comp.location = (520, 0)

        nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
        nt.links.new(glare.outputs["Image"], ld.inputs["Image"])

        if vignette > 0.001:
            ell = nt.nodes.new("CompositorNodeEllipseMask")
            ell.location = (-60, -260)
            ell.width = 0.88
            ell.height = 0.88
            blur = nt.nodes.new("CompositorNodeBlur")
            blur.location = (120, -260)
            blur.filter_type = "FAST_GAUSS"
            blur.use_relative = True
            blur.factor_x = 28.0
            blur.factor_y = 28.0
            nt.links.new(ell.outputs["Mask"], blur.inputs["Image"])

            inv = nt.nodes.new("CompositorNodeInvert")
            inv.location = (280, -260)
            nt.links.new(blur.outputs["Image"], inv.inputs["Color"])

            mul_vig = nt.nodes.new("CompositorNodeMath")
            mul_vig.operation = "MULTIPLY"
            mul_vig.location = (280, -120)
            mul_vig.inputs[1].default_value = vignette
            nt.links.new(inv.outputs["Color"], mul_vig.inputs[0])

            mix = nt.nodes.new("CompositorNodeMixRGB")
            mix.blend_type = "MULTIPLY"
            mix.location = (340, 0)
            mix.inputs[2].default_value = (0.28, 0.26, 0.25, 1.0)
            nt.links.new(mul_vig.outputs["Value"], mix.inputs["Fac"])
            nt.links.new(ld.outputs["Image"], mix.inputs[1])
            nt.links.new(mix.outputs["Image"], comp.inputs["Image"])
        else:
            nt.links.new(ld.outputs["Image"], comp.inputs["Image"])
        return nt
    except Exception as e:
        print(f"[new_method] Compositor skipped cleanly on this Blender build: {e}")
        return None


def load_img(path, colorspace="sRGB"):
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception:
        pass
    return img


def find_ph_tex(tex_id, channel):
    """Locate downloaded 2K Poly Haven texture map (png/exr/jpg)."""
    base = os.path.join(PH_TEX, tex_id)
    for ext in ("png", "exr", "jpg"):
        p = os.path.join(base, f"{tex_id}_{channel.lower()}_2k.{ext}")
        if os.path.exists(p):
            return p
    return None


def make_pbr_mat(name, tex_id=None, diff_path=None, rough_path=None, norm_path=None,
                 uv_scale=(1.0, 1.0), base_tint=(1.0, 1.0, 1.0), val_mult=1.0, sat_mult=1.0,
                 hue=0.5, rough_from=(0.15, 0.85), rough_to=(0.30, 0.65),
                 normal_strength=0.40, macro_var=0.06, macro_scale=0.35,
                 ao_dist=0.35, ao_dark=0.14, coat=0.0, coat_rough=0.15,
                 sheen=0.0, sheen_rough=0.5, metallic=0.0, use_box=False):
    """Physically calibrated architectural PBR material with metric UVs, anti-tiling macro variation,
    stretched roughness response, and crevice AO grounding."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    if tex_id:
        diff_path = diff_path or find_ph_tex(tex_id, "diffuse")
        rough_path = rough_path or find_ph_tex(tex_id, "rough")
        norm_path = norm_path or find_ph_tex(tex_id, "nor_gl")

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = coat_rough
    bsdf.inputs["Sheen Weight"].default_value = sheen
    bsdf.inputs["Sheen Roughness"].default_value = sheen_rough

    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    if isinstance(uv_scale, (int, float)):
        uv_scale = (uv_scale, uv_scale)
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], uv_scale[0])
    L.new(tc.outputs["Object" if use_box else "UV"], mp.inputs["Vector"])

    # Macro low-frequency organic variation (breaks tiling on architectural planes)
    macro_nz = N.new("ShaderNodeTexNoise")
    macro_nz.inputs["Scale"].default_value = macro_scale
    macro_nz.inputs["Detail"].default_value = 3.5
    macro_nz.inputs["Roughness"].default_value = 0.55
    L.new(tc.outputs["Object"], macro_nz.inputs["Vector"])

    # --- Base Color ---
    if diff_path and os.path.exists(diff_path):
        td = N.new("ShaderNodeTexImage")
        td.image = load_img(diff_path, "sRGB")
        if use_box:
            td.projection = "BOX"
            td.projection_blend = 0.25
        L.new(mp.outputs["Vector"], td.inputs["Vector"])

        hsv = N.new("ShaderNodeHueSaturation")
        hsv.inputs["Hue"].default_value = hue
        hsv.inputs["Saturation"].default_value = sat_mult
        hsv.inputs["Value"].default_value = val_mult
        L.new(td.outputs["Color"], hsv.inputs["Color"])
        col_out = hsv.outputs["Color"]

        if base_tint != (1.0, 1.0, 1.0):
            mt = N.new("ShaderNodeMix")
            mt.data_type = "RGBA"
            mt.blend_type = "MULTIPLY"
            mt.inputs["Factor"].default_value = 1.0
            mt.inputs["B"].default_value = (*base_tint, 1.0)
            L.new(col_out, mt.inputs["A"])
            col_out = mt.outputs["Result"]
    else:
        rgb = N.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (*(c * val_mult for c in base_tint), 1.0)
        col_out = rgb.outputs[0]

    # Apply subtle macro luminance variation (1.0 +/- macro_var)
    if macro_var > 0.001:
        mr_m = N.new("ShaderNodeMapRange")
        mr_m.inputs["From Min"].default_value = 0.25
        mr_m.inputs["From Max"].default_value = 0.75
        mr_m.inputs["To Min"].default_value = 1.0 - macro_var
        mr_m.inputs["To Max"].default_value = 1.0 + macro_var
        L.new(macro_nz.outputs["Fac"], mr_m.inputs["Value"])

        mix_m = N.new("ShaderNodeMix")
        mix_m.data_type = "RGBA"
        mix_m.blend_type = "MULTIPLY"
        mix_m.inputs["Factor"].default_value = 1.0
        L.new(col_out, mix_m.inputs["A"])
        L.new(mr_m.outputs["Result"], mix_m.inputs["B"])
        col_out = mix_m.outputs["Result"]

    # Crevice AO contact grounding (2 samples, local crevice polish on top of real 6-bounce GI)
    if ao_dark > 0.001:
        ao = N.new("ShaderNodeAmbientOcclusion")
        ao.samples = 2
        ao.only_local = True
        ao.inputs["Distance"].default_value = ao_dist
        L.new(col_out, ao.inputs["Color"])

        ao_map = N.new("ShaderNodeMapRange")
        ao_map.inputs["From Min"].default_value = 0.0
        ao_map.inputs["From Max"].default_value = 1.0
        ao_map.inputs["To Min"].default_value = 1.0 - ao_dark
        ao_map.inputs["To Max"].default_value = 1.0
        L.new(ao.outputs["AO"], ao_map.inputs["Value"])

        mix_ao = N.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 1.0
        L.new(col_out, mix_ao.inputs["A"])
        L.new(ao_map.outputs["Result"], mix_ao.inputs["B"])
        col_out = mix_ao.outputs["Result"]

    L.new(col_out, bsdf.inputs["Base Color"])

    # --- Roughness ---
    if rough_path and os.path.exists(rough_path):
        tr = N.new("ShaderNodeTexImage")
        tr.image = load_img(rough_path, "Non-Color")
        if use_box:
            tr.projection = "BOX"
            tr.projection_blend = 0.25
        L.new(mp.outputs["Vector"], tr.inputs["Vector"])

        mr = N.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = rough_from[0]
        mr.inputs["From Max"].default_value = rough_from[1]
        mr.inputs["To Min"].default_value = rough_to[0]
        mr.inputs["To Max"].default_value = rough_to[1]
        L.new(tr.outputs["Color"], mr.inputs["Value"])

        # Add subtle macro roughness modulation
        mr_add = N.new("ShaderNodeMapRange")
        mr_add.inputs["From Min"].default_value = 0.25
        mr_add.inputs["From Max"].default_value = 0.75
        mr_add.inputs["To Min"].default_value = -0.05
        mr_add.inputs["To Max"].default_value = 0.05
        L.new(macro_nz.outputs["Fac"], mr_add.inputs["Value"])

        add_r = N.new("ShaderNodeMath")
        add_r.operation = "ADD"
        add_r.use_clamp = True
        L.new(mr.outputs["Result"], add_r.inputs[0])
        L.new(mr_add.outputs["Result"], add_r.inputs[1])
        L.new(add_r.outputs["Value"], bsdf.inputs["Roughness"])
    else:
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.25
        mr.inputs["From Max"].default_value = 0.75
        mr.inputs["To Min"].default_value = rough_to[0]
        mr.inputs["To Max"].default_value = rough_to[1]
        L.new(macro_nz.outputs["Fac"], mr.inputs["Value"])
        L.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # --- Normal ---
    if norm_path and os.path.exists(norm_path) and normal_strength > 0.001:
        tn = N.new("ShaderNodeTexImage")
        tn.image = load_img(norm_path, "Non-Color")
        if use_box:
            tn.projection = "BOX"
            tn.projection_blend = 0.25
        L.new(mp.outputs["Vector"], tn.inputs["Vector"])
        nm = N.new("ShaderNodeNormalMap")
        nm.space = "TANGENT"
        nm.inputs["Strength"].default_value = normal_strength
        L.new(tn.outputs["Color"], nm.inputs["Color"])
        L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_arch_glass(name="arch_glass", tint=(0.96, 0.985, 0.975), rough=0.015, ior=1.52):
    """Architectural glass that reflects the room cleanly while passing 100% of window daylight & shadow rays."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    out = N["Material Output"]
    bsdf = N["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Transmission Weight"].default_value = 1.0

    lp = N.new("ShaderNodeLightPath")
    mx_ray = N.new("ShaderNodeMath")
    mx_ray.operation = "MAXIMUM"
    L.new(lp.outputs["Is Shadow Ray"], mx_ray.inputs[0])
    L.new(lp.outputs["Is Diffuse Ray"], mx_ray.inputs[1])

    tr = N.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (tint[0], tint[1], tint[2], 1.0)

    mix = N.new("ShaderNodeMixShader")
    L.new(mx_ray.outputs["Value"], mix.inputs["Fac"])
    L.new(bsdf.outputs["BSDF"], mix.inputs[1])
    L.new(tr.outputs["BSDF"], mix.inputs[2])
    L.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_metal_mat(name, color_hex, rough=0.25, noise_scale=120.0, bump_str=0.04, metallic=1.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*hex_to_lin(color_hex), 1.0)
    b.inputs["Metallic"].default_value = metallic
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = noise_scale
    nz.inputs["Detail"].default_value = 6.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.02, rough - 0.06)
    mr.inputs["To Max"].default_value = min(0.95, rough + 0.06)
    L.new(nz.outputs["Fac"], mr.inputs["Value"])
    L.new(mr.outputs["Result"], b.inputs["Roughness"])
    if bump_str > 0:
        bp = N.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = 0.001
        L.new(nz.outputs["Fac"], bp.inputs["Height"])
        L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return mat


def make_box(name, size, loc, rot=(0, 0, 0), mat=None, bevel_w=0.004, bevel_seg=3,
             uv_scale=1.0, coll=None, smooth=False):
    """Architectural box with real metric cube-projected UVs + optional bevel & weighted normals."""
    sx, sy, sz = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((sx, sy, sz)), verts=bm.verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            v = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv_layer].uv = (v.x * uv_scale, v.y * uv_scale)
            elif ax >= ay:
                lp[uv_layer].uv = (v.y * uv_scale, v.z * uv_scale)
            else:
                lp[uv_layer].uv = (v.x * uv_scale, v.z * uv_scale)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth or bevel_w > 0:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    if mat is not None:
        me.materials.append(mat)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if bevel_w > 0:
        m = ob.modifiers.new("bevel", "BEVEL")
        m.width = bevel_w
        m.segments = bevel_seg
        m.limit_method = "ANGLE"
        m.angle_limit = math.radians(35)
        m.harden_normals = True
        w = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        w.keep_sharp = True
    return ob


def add_recessed_downlight(name, loc, ies_name="downlight_55deg.ies", power=30.0,
                           temp_k=2850.0, trim_r=0.048, coll=None):
    """Physical recessed dark-baffle architectural downlight with real IES photometric pool."""
    c = coll or bpy.context.scene.collection
    root = bpy.data.objects.new(name, None)
    root.location = loc
    c.objects.link(root)

    dark_baffle = make_metal_mat("dl_dark_baffle", "#1B1B1D", rough=0.55, metallic=0.3, bump_str=0.01)
    trim_white = make_metal_mat("dl_trim_white", "#ECEAE3", rough=0.35, metallic=0.05, bump_str=0.01)
    lens_mat = bpy.data.materials.get("dl_lens_emissive")
    if lens_mat is None:
        lens_mat = bpy.data.materials.new("dl_lens_emissive")
        lens_mat.use_nodes = True
        b = lens_mat.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (1.0, 0.92, 0.78, 1.0)
        b.inputs["Emission Color"].default_value = (1.0, 0.82, 0.56, 1.0)
        b.inputs["Emission Strength"].default_value = 18.0

    # Trim bezel ring
    bm = bmesh.new()
    segs = 32
    r_out, r_in = trim_r, trim_r * 0.72
    r1 = [bm.verts.new((r_out * math.cos(2 * math.pi * i / segs), r_out * math.sin(2 * math.pi * i / segs), -0.002)) for i in range(segs)]
    r2 = [bm.verts.new((r_in * math.cos(2 * math.pi * i / segs), r_in * math.sin(2 * math.pi * i / segs), -0.002)) for i in range(segs)]
    r3 = [bm.verts.new((r_in * math.cos(2 * math.pi * i / segs), r_in * math.sin(2 * math.pi * i / segs), 0.025)) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((r1[i], r1[j], r2[j], r2[i]))
        bm.faces.new((r2[i], r2[j], r3[j], r3[i]))
    me = bpy.data.meshes.new(name + "_trim")
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(trim_white)
    o_trim = bpy.data.objects.new(name + "_trim", me)
    o_trim.parent = root
    c.objects.link(o_trim)

    # Recessed glowing optical lens disc
    bm2 = bmesh.new()
    bmesh.ops.create_circle(bm2, cap_ends=True, segments=28, radius=r_in * 0.96)
    for v in bm2.verts: v.co.z = 0.004
    me2 = bpy.data.meshes.new(name + "_lens")
    bm2.to_mesh(me2); bm2.free()
    me2.materials.append(lens_mat)
    o_lens = bpy.data.objects.new(name + "_lens", me2)
    o_lens.parent = root
    c.objects.link(o_lens)

    # Photometric IES Point Light positioned 15mm below lens
    ld = bpy.data.lights.new(name + "_ies", type="POINT")
    ld.energy = power
    ld.shadow_soft_size = 0.035
    ld.use_nodes = True
    nt = ld.node_tree
    N, L = nt.nodes, nt.links
    em = N["Emission"]
    bb = N.new("ShaderNodeBlackbody")
    bb.inputs["Temperature"].default_value = temp_k
    L.new(bb.outputs["Color"], em.inputs["Color"])

    ies_path = os.path.join(IES_DIR, ies_name)
    if os.path.exists(ies_path):
        ies = N.new("ShaderNodeTexIES")
        ies.mode = "EXTERNAL"
        ies.filepath = ies_path
        ies.inputs["Strength"].default_value = 0.0025
        L.new(ies.outputs["Fac"], em.inputs["Strength"])

    lo = bpy.data.objects.new(name + "_light", ld)
    lo.parent = root
    lo.location = (0, 0, -0.025)
    c.objects.link(lo)
    return root


def add_window_portal(name, loc, size_xy, rot_euler, coll=None):
    """Cycles Light Portal placed on architectural window opening to guide HDRI/sky daylight cleanly."""
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = size_xy[0]
    ld.size_y = size_xy[1]
    ld.cycles.is_portal = True
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot_euler
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def setup_hdri_world(sc, hdri_path, strength=1.0, rot_z_deg=0.0, tint=(1.0, 1.0, 1.0)):
    w = bpy.data.worlds.new("World_HDRI")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    N.clear()

    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_z_deg))
    env = N.new("ShaderNodeTexEnvironment")
    env.image = load_img(hdri_path, "Linear Rec.709" if "Linear Rec.709" in [i.name for i in bpy.types.ColorManagedInputColorspaceSettings.bl_rna.properties['name'].enum_items] else "Linear")
    bg = N.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    out = N.new("ShaderNodeOutputWorld")

    L.new(tc.outputs["Generated"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], env.inputs["Vector"])
    if tint != (1.0, 1.0, 1.0):
        mix = N.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = (*tint, 1.0)
        L.new(env.outputs["Color"], mix.inputs["A"])
        L.new(mix.outputs["Result"], bg.inputs["Color"])
    else:
        L.new(env.outputs["Color"], bg.inputs["Color"])
    L.new(bg.outputs["Background"], out.inputs["Surface"])
    return w


def append_blend_asset(blend_path, coll, prefix, loc=(0, 0, 0), rot_z_deg=0.0,
                       scale=1.0, ground_z=None, override_mat=None):
    """Append clean hero mesh objects from a CC0 .blend file (excluding stash spheres & redundant LOD1-3)."""
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        keep = []
        for n in data_from.objects:
            nl = n.lower()
            if "stash" in nl or "_lod1" in nl or "_lod2" in nl or "_lod3" in nl or "geometry_nodes" in nl:
                continue
            keep.append(n)
        data_to.objects = keep

    root = bpy.data.objects.new(prefix, None)
    coll.objects.link(root)

    meshes = []
    # Link top-level appended objects (preserve internal hierarchies)
    appended = [o for o in data_to.objects if o is not None and o.type in ("MESH", "EMPTY")]
    appended_set = set(appended)
    for o in appended:
        if o.name in bpy.data.objects:
            o.name = f"{prefix}_{o.name}"
        coll.objects.link(o)
        if o.parent is None or o.parent not in appended_set:
            o.parent = root
        if o.type == "MESH":
            meshes.append(o)
            if override_mat is not None:
                o.data.materials.clear()
                o.data.materials.append(override_mat)

    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    if isinstance(scale, (int, float)):
        root.scale = (scale, scale, scale)
    else:
        root.scale = scale
    root.location = loc
    bpy.context.view_layer.update()

    if ground_z is not None and meshes:
        min_z = 1e9
        for o in meshes:
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                if wc.z < min_z:
                    min_z = wc.z
        root.location.z += (ground_z - min_z)
        bpy.context.view_layer.update()
    return root, meshes


def aim_camera(cam_obj, target, lens_mm=32.0, fstop=4.0, focus_dist=None,
               shift_y=0.0, sensor_width=36.0):
    d = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens_mm
    cam_obj.data.sensor_width = sensor_width
    cam_obj.data.shift_y = shift_y
    cam_obj.data.dof.use_dof = True
    cam_obj.data.dof.aperture_fstop = fstop
    cam_obj.data.dof.focus_distance = focus_dist if focus_dist is not None else d.length
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 250.0


def audit_frame(img_path, label=""):
    """Measure key perceptual & technical metrics (matching our Phase 1 audit)."""
    import numpy as np
    im = bpy.data.images.load(img_path, check_existing=False)
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    bpy.data.images.remove(im)
    # bpy stores bottom-to-top; flip vertically and convert 0..1 -> 0..255
    a = px.reshape(h, w, 4)[::-1, :, :3] * 255.0
    luma = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    p2, p50, p98 = np.percentile(luma, [2, 50, 98])
    clipped = float(np.mean(np.max(a, axis=2) >= 254.0) * 100.0)
    crushed = float(np.mean(luma <= 2.0) * 100.0)
    rg = a[..., 0] - a[..., 1]
    yb = 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
    colourfulness = float(math.hypot(np.std(rg), np.std(yb)) + 0.3 * math.hypot(np.mean(rg), np.mean(yb)))
    # Top 20% band luma (ceiling check)
    top_luma = float(np.mean(luma[: a.shape[0] // 5, :]) / 255.0)
    # Bottom 20% band luma (floor check)
    bot_luma = float(np.mean(luma[4 * a.shape[0] // 5 :, :]) / 255.0)
    # Contrast ratio
    metrics = dict(
        label=label, p2=round(float(p2), 1), p50=round(float(p50), 1), p98=round(float(p98), 1),
        clipped_pct=round(clipped, 2), crushed_pct=round(crushed, 2),
        colourfulness=round(colourfulness, 1), top_luma=round(top_luma, 3), bot_luma=round(bot_luma, 3)
    )
    print(f"AUDIT [{label}]: p2={metrics['p2']} p50={metrics['p50']} p98={metrics['p98']} | "
          f"clip={metrics['clipped_pct']}% crush={metrics['crushed_pct']}% | "
          f"C={metrics['colourfulness']} | top={metrics['top_luma']} bot={metrics['bot_luma']}")
    return metrics


def patch_std_for_blender42(std_mod):
    """Runtime compatibility shim for repo assets written for bpy 5.2 (auto use_nodes) running on Blender 4.2.4 LTS."""
    import bmesh as _bm

    def _p42(name, base, rough=0.5, metal=0.0, spec=0.5, coat=0.0, trans=0.0, ior=1.45, emis=None, emis_s=0.0,
             noise=0.08, bump=0.0, sheen=0.0, alpha=1.0):
        mat = bpy.data.materials.get(name)
        if mat:
            return mat
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree; N = nt.nodes; L = nt.links
        b = N["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough; b.inputs["IOR"].default_value = ior
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
        b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Alpha"].default_value = alpha
        if emis is not None:
            b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = emis_s
        if noise > 0:
            tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180
            nz.inputs["Detail"].default_value = 6
            L.new(tc.outputs["Object"], nz.inputs["Vector"])
            mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = max(0, rough - noise)
            mr.inputs["To Max"].default_value = min(1, rough + noise)
            L.new(nz.outputs["Fac"], mr.inputs["Value"]); L.new(mr.outputs["Result"], b.inputs["Roughness"])
            if bump > 0:
                bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.001
                L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
        return mat

    def _ip42(name, img_path, w, h, loc, parent=None, rot=(math.pi / 2, 0, 0), emission=0.0):
        # Redirect missing brand decals on slim snapshot branch to extracted transparent PNGs
        if not os.path.exists(img_path):
            bn = os.path.basename(img_path)
            for cand in (os.path.join(AV_TEX, bn), os.path.join(ART_DIR, bn)):
                if os.path.exists(cand):
                    img_path = cand
                    break
        bm = _bm.new(); _bm.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
        _bm.ops.scale(bm, vec=(w, h, 1), verts=bm.verts)
        uv = bm.loops.layers.uv.new()
        for f in bm.faces:
            for l in f.loops:
                l[uv].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
        mat = bpy.data.materials.new(name + "_mat"); mat.use_nodes = True; nt = mat.node_tree
        b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(img_path, check_existing=True)
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        if emission:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emission
        b.inputs["Roughness"].default_value = 0.40
        ob = std_mod._mesh_obj(name, bm, mat, parent); ob.location = loc; ob.rotation_euler = rot
        return ob

    std_mod._principled = _p42
    std_mod.image_plane = _ip42

