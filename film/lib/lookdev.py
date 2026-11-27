"""Canonical film lookdev, lighting, compositor, camera & physical flow library (`film/lib/lookdev.py`).

Replaces the old ad-hoc per-film render setups, giant ceiling area slabs, 2D post flow effects (`heat_haze`, `flow`,
`cool_air`), and the temporary `antigravity_method/lib/new_method.py` prototype.

Every constant below is documented with its physical / Blender rationale:
- IES_PEAK_CD = 1000.0, IES_STRENGTH = 2.5 / IES_PEAK_CD = 0.0025:
    Cycles ShaderNodeTexIES multiplies the raw LM-63 candela table into Emission.Strength. All profiles in
    `assets/standard/_lib/ies/` peak at 1000 cd, so 0.0025 normalizes peak emission to 2.5 and keeps `Point.energy`
    in intuitive architectural lamp wattage equivalents (30-140 W indoor, 100-280 W accent/shower).
- GLARE_MIX = -0.88:
    Blender's CompositorNodeGlare `mix` spans [-1.0 .. +1.0], where -1.0 = 0% glare, 0.0 = 50% glare, +1.0 = 100%.
    Therefore -0.88 blends exactly (1 + (-0.88)) / 2 = 6% optical FOG_GLOW bloom onto specular/practical highlights
    in linear HDR space BEFORE the AgX display transform.
- PIPE_FLOW_WAVELENGTH_M = 0.72, PIPE_FLOW_EMISSION_AMP = 2.6..2.8:
    Driven directly by `mep.py`'s `flow` UV (`U = pu` in metres along the network, `pd = +1/-1` for supply/return).
    0.72 m gives 2-3 clearly readable moving energy pulses per metre of pipe at 1080p; 2.6-2.8 linear emission sits
    cleanly above `GLARE_THRESHOLD = 1.15` so wave crests bloom gently without washing out the satin jacket.
"""
import math
import os
import platform
import sys

import bmesh
import bpy
from mathutils import Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
STD_LIB = os.path.join(REPO, "assets", "standard", "_lib")
if STD_LIB not in sys.path:
    sys.path.insert(0, STD_LIB)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import std  # noqa: E402
import mep  # noqa: E402

IES_DIR = std.IES_DIR
IES_PEAK_CD = 1000.0
IES_STRENGTH = 2.5 / IES_PEAK_CD  # 0.0025 — see module docstring
DEFAULT_GLARE_THRESH = 1.35
DEFAULT_GLARE_MIX = -0.88         # 6% optical FOG_GLOW blend in Blender's [-1, +1] mix range
PIPE_FLOW_WAVELENGTH_M = 0.72


# ---------------------------------------------------------------- Cycles engine & device
def enable_best_cycles_device(sc):
    """Auto-select fastest Cycles backend: Apple Silicon METAL on macOS, OPTIX/CUDA on NVIDIA, CPU fallback."""
    if os.environ.get("AVITOR_FORCE_CPU", "0") == "1":
        sc.cycles.device = "CPU"
        return "CPU"
    prefs = bpy.context.preferences.addons.get("cycles")
    if not prefs:
        sc.cycles.device = "CPU"
        return "CPU"
    cp = prefs.preferences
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
                    d.use = False  # never let slow CPU threads drag down GPU tiles
            if gpu_found:
                sc.cycles.device = "GPU"
                return backend
        except Exception:
            continue
    sc.cycles.device = "CPU"
    return "CPU"


def setup_cycles(sc, res=(1920, 1080), samples=64, adaptive=0.015, volume_bounces=0,
                 diffuse_bounces=6, glossy_bounces=4, trans_bounces=8,
                 use_guiding=True, exposure=0.0, motion_blur=False,
                 look="AgX - Medium High Contrast"):
    """Configure Cycles to the New-Method physical baseline (AgX, Light Tree, OIDN Accurate, bounce >= 6)."""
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
    sc.cycles.diffuse_bounces = max(4, diffuse_bounces)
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
    sc.render.use_motion_blur = bool(motion_blur)
    if motion_blur:
        sc.render.motion_blur_shutter = 0.5

    if hasattr(sc.cycles, "use_light_tree"):
        sc.cycles.use_light_tree = True
    if hasattr(sc.cycles, "use_guiding"):
        # OpenPGL path guiding is CPU-only in Blender 4.x/5.x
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
    return backend


# ---------------------------------------------------------------- Linear HDR Compositor
def setup_compositor(sc, bloom_thresh=DEFAULT_GLARE_THRESH, bloom_mix=DEFAULT_GLARE_MIX,
                     bloom_size=7, dispersion=0.0012, vignette=0.12):
    """Linear HDR optical finish running BEFORE AgX display transform (safe across Blender 4.2 & 5.2)."""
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
        print(f"[lookdev] Compositor skipped cleanly: {e}")
        return None


# ---------------------------------------------------------------- Motivated lighting & portals
def setup_hdri_world(sc, hdri_path, strength=1.0, rot_z_deg=0.0, tint=(1.0, 1.0, 1.0)):
    """Load CC0 equirectangular HDRI sky with optional rotation and colour-temperature tint."""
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
    cs_names = [i.name for i in bpy.types.ColorManagedInputColorspaceSettings.bl_rna.properties["name"].enum_items]
    env.image = std.load_img(hdri_path, "Linear Rec.709" if "Linear Rec.709" in cs_names else "Linear")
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


def add_window_portal(name, loc, size_xy, rot_euler, coll=None):
    """Cycles Light Portal on window opening: guides HDRI/sky daylight cleanly into interiors."""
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


def add_recessed_downlight(name, loc, ies_name="downlight_55deg.ies", power=45.0,
                           temp_k=2850.0, trim_r=0.048, coll=None):
    """Physical recessed dark-baffle architectural downlight with calibrated LM-63 IES photometric pool."""
    c = coll or bpy.context.scene.collection
    rt = bpy.data.objects.new(name, None)
    rt.location = loc
    c.objects.link(rt)

    trim_white = std.metal_mat("dl_trim_white", "#DCDAD3", rough=0.35, metallic=0.05, bump_str=0.01)
    lens_mat = bpy.data.materials.get("dl_lens_emissive")
    if lens_mat is None:
        lens_mat = bpy.data.materials.new("dl_lens_emissive")
        lens_mat.use_nodes = True
        b = lens_mat.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (1.0, 0.92, 0.78, 1.0)
        b.inputs["Emission Color"].default_value = (1.0, 0.82, 0.56, 1.0)
        b.inputs["Emission Strength"].default_value = 16.0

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
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(trim_white)
    o_trim = bpy.data.objects.new(name + "_trim", me)
    o_trim.parent = rt
    c.objects.link(o_trim)

    bm2 = bmesh.new()
    bmesh.ops.create_circle(bm2, cap_ends=True, segments=28, radius=r_in * 0.96)
    for v in bm2.verts:
        v.co.z = 0.004
    me2 = bpy.data.meshes.new(name + "_lens")
    bm2.to_mesh(me2)
    bm2.free()
    me2.materials.append(lens_mat)
    o_lens = bpy.data.objects.new(name + "_lens", me2)
    o_lens.parent = rt
    c.objects.link(o_lens)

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
        embed_ies_profile(ies, ies_path)
        ies.inputs["Strength"].default_value = IES_STRENGTH
        L.new(ies.outputs["Fac"], em.inputs["Strength"])

    lo = bpy.data.objects.new(name + "_light", ld)
    lo.parent = rt
    lo.location = (0, 0, -0.025)
    c.objects.link(lo)
    return rt


def embed_ies_profile(ies_node, ies_path):
    """Attach an LM-63 IES file as an INTERNAL text datablock so Modal / packed .blend renders never lose IES data."""
    fname = os.path.basename(ies_path)
    txt = bpy.data.texts.get(fname)
    if txt is None:
        txt = bpy.data.texts.new(fname)
    if not txt.as_string():
        with open(ies_path, "r", encoding="utf-8") as f:
            txt.write(f.read())
    ies_node.mode = "INTERNAL"
    ies_node.ies = txt
    return txt


def aim_camera(cam_obj, target, lens_mm=32.0, fstop=4.5, focus_dist=None,
               shift_y=0.0, level=True, sensor_width=36.0):
    """Aim camera following Rule 3b (level verticals when level=True, physical DoF f/4-5.6)."""
    d = Vector(target) - cam_obj.location
    if level:
        cam_obj.rotation_euler = (math.radians(90.0), 0.0, math.atan2(d.y, d.x) - math.radians(90.0))
    else:
        cam_obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens_mm
    cam_obj.data.sensor_width = sensor_width
    cam_obj.data.shift_y = shift_y
    cam_obj.data.dof.use_dof = True
    cam_obj.data.dof.aperture_fstop = fstop
    cam_obj.data.dof.focus_distance = focus_dist if focus_dist is not None else d.length
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 250.0


# ---------------------------------------------------------------- Physical Air & Water Flow (THE ONLY FLOW METHODS)
def pipe_flow_material(kind, flow="S", phase_t=0.38, wavelength=PIPE_FLOW_WAVELENGTH_M, glow_amp=None):
    """Canonical directional pipe flow shader driven by `mep.py`'s `flow` UV (`pu`) & direction (`pd`),
    writing `pu`, `pk`, `pd` AOVs while keeping full sub-pixel anti-aliasing (ZERO floating 2D dots)."""
    name = f"ARCH_FLOW_PIPE_{kind}_{flow}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]

    if kind == "cold":
        base_col = std._srgb("#143A69")
        band_col = std._srgb("#72ADE4")
        pk_col = (0.0, 0.0, 1.0)
        em_col = (0.14, 0.72, 1.0, 1.0)
        amp = glow_amp if glow_amp is not None else 2.6
    else:
        base_col = std._srgb("#781B18")
        band_col = std._srgb("#E88A74")
        pk_col = (1.0, 0.0, 0.0)
        em_col = (1.0, 0.30, 0.06, 1.0)
        amp = glow_amp if glow_amp is not None else 2.8

    bsdf.inputs["Roughness"].default_value = 0.36
    bsdf.inputs["Coat Weight"].default_value = 0.22
    bsdf.inputs["Coat Roughness"].default_value = 0.20

    uv = N.new("ShaderNodeUVMap")
    uv.uv_map = "flow"
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(uv.outputs["UV"], sep.inputs["Vector"])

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

    # Narrow architectural ID collar every ~1.2 m
    div = N.new("ShaderNodeMath")
    div.operation = "MULTIPLY"
    div.inputs[1].default_value = 0.85
    L.new(sep.outputs["X"], div.inputs[0])
    fr = N.new("ShaderNodeMath")
    fr.operation = "FRACT"
    L.new(div.outputs["Value"], fr.inputs[0])
    band = N.new("ShaderNodeMath")
    band.operation = "LESS_THAN"
    band.inputs[1].default_value = 0.028
    L.new(fr.outputs["Value"], band.inputs[0])

    ao = N.new("ShaderNodeAmbientOcclusion")
    ao.samples = 2
    ao.only_local = True
    ao.inputs["Distance"].default_value = 0.20
    ao_m = N.new("ShaderNodeMapRange")
    ao_m.inputs["To Min"].default_value = 0.72
    ao_m.inputs["To Max"].default_value = 1.0
    L.new(ao.outputs["AO"], ao_m.inputs["Value"])

    mix_b = N.new("ShaderNodeMix")
    mix_b.data_type = "RGBA"
    mix_b.inputs["A"].default_value = (*base_col, 1.0)
    mix_b.inputs["B"].default_value = (*band_col, 1.0)
    L.new(band.outputs["Value"], mix_b.inputs["Factor"])

    mix_ao = N.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 1.0
    L.new(mix_b.outputs["Result"], mix_ao.inputs["A"])
    L.new(ao_m.outputs["Result"], mix_ao.inputs["B"])
    L.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Directional comet-tail wave along flow.U (pu)
    pu_sc = N.new("ShaderNodeMath")
    pu_sc.operation = "MULTIPLY"
    pu_sc.inputs[1].default_value = (1.0 / wavelength) * (1.0 if flow == "S" else -1.0)
    L.new(sep.outputs["X"], pu_sc.inputs[0])
    pu_sh = N.new("ShaderNodeMath")
    pu_sh.operation = "SUBTRACT"
    pu_sh.inputs[1].default_value = phase_t
    L.new(pu_sc.outputs["Value"], pu_sh.inputs[0])
    pu_fr = N.new("ShaderNodeMath")
    pu_fr.operation = "FRACT"
    L.new(pu_sh.outputs["Value"], pu_fr.inputs[0])

    wave_ramp = N.new("ShaderNodeValToRGB")
    wave_ramp.color_ramp.interpolation = "EASE"
    we = wave_ramp.color_ramp.elements
    we[0].position = 0.0
    we[0].color = (0.0, 0.0, 0.0, 1.0)
    we[1].position = 1.0
    we[1].color = (0.0, 0.0, 0.0, 1.0)
    we.new(0.45).color = (0.05, 0.05, 0.05, 1.0)
    we.new(0.75).color = (0.42, 0.42, 0.42, 1.0)
    we.new(0.88).color = (1.0, 1.0, 1.0, 1.0)
    we.new(0.95).color = (0.04, 0.04, 0.04, 1.0)
    L.new(pu_fr.outputs["Value"], wave_ramp.inputs["Fac"])

    em_amp = N.new("ShaderNodeMath")
    em_amp.operation = "MULTIPLY"
    em_amp.inputs[1].default_value = amp
    L.new(wave_ramp.outputs["Color"], em_amp.inputs[0])
    bsdf.inputs["Emission Color"].default_value = em_col
    L.new(em_amp.outputs["Value"], bsdf.inputs["Emission Strength"])

    # Emit exact mep.py AOVs (`pu`, `pk`, `pd`)
    mep._aov(nt, "pu", link_value=sep.outputs["X"])
    mep._aov(nt, "pk", color=pk_col)
    mep._aov(nt, "pd", value=1.0 if flow == "S" else -1.0)
    return m


def add_coanda_airflow(coll, name, center, size_xyz, density=0.14):
    """Restrained physical Coanda cool-air volumetric veil (anisotropic scattering, zero arrows/ribbons)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_xyz), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = center
    coll.objects.link(ob)

    m = bpy.data.materials.new(name + "_Mat")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    vol = N.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.78, 0.91, 1.0, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.62
    vol.inputs["Emission Color"].default_value = (0.38, 0.72, 1.0, 1.0)
    vol.inputs["Emission Strength"].default_value = 0.006

    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs["Vector"])

    def bell(coord_out, p_lo=0.15, p_hi=0.85):
        r = N.new("ShaderNodeValToRGB")
        r.color_ramp.interpolation = "EASE"
        el = r.color_ramp.elements
        el[0].position = 0.0
        el[0].color = (0, 0, 0, 1)
        el[1].position = 1.0
        el[1].color = (0, 0, 0, 1)
        el.new(p_lo).color = (1, 1, 1, 1)
        el.new(p_hi).color = (1, 1, 1, 1)
        L.new(coord_out, r.inputs["Fac"])
        return r.outputs["Color"]

    fx = bell(sep.outputs["X"], 0.16, 0.84)
    fy = bell(sep.outputs["Y"], 0.22, 0.88)
    fz = bell(sep.outputs["Z"], 0.45, 0.90)

    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 0.65, 3.6)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Distortion"].default_value = 0.75
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nr = N.new("ShaderNodeValToRGB")
    ne = nr.color_ramp.elements
    ne[0].position = 0.44
    ne[0].color = (0, 0, 0, 1)
    ne[1].position = 0.78
    ne[1].color = (1, 1, 1, 1)
    L.new(nz.outputs["Fac"], nr.inputs["Fac"])

    def mul(a, b_):
        n = N.new("ShaderNodeMath")
        n.operation = "MULTIPLY"
        L.new(a, n.inputs[0])
        if isinstance(b_, float):
            n.inputs[1].default_value = b_
        else:
            L.new(b_, n.inputs[1])
        return n.outputs["Value"]

    d = mul(mul(mul(mul(fx, fy), fz), nr.outputs["Color"]), float(density))
    L.new(d, vol.inputs["Density"])
    L.new(vol.outputs["Volume"], out.inputs["Volume"])
    me.materials.append(m)
    return ob


def add_water_stream_and_steam(coll, name, top_loc, bot_z, stream_r=0.008, steam_density=1.2):
    """Physical refractive IOR 1.333 hot-water stream + backlit low-density rising steam volume."""
    tx, ty, tz = top_loc
    mat_w = bpy.data.materials.get("Lookdev_Water_IOR133")
    if mat_w is None:
        mat_w = bpy.data.materials.new("Lookdev_Water_IOR133")
        mat_w.use_nodes = True
        bw = mat_w.node_tree.nodes["Principled BSDF"]
        bw.inputs["Base Color"].default_value = (0.96, 0.99, 1.0, 1.0)
        bw.inputs["Roughness"].default_value = 0.015
        bw.inputs["IOR"].default_value = 1.333
        bw.inputs["Transmission Weight"].default_value = 0.98
        bw.inputs["Coat Weight"].default_value = 0.35

    bm = bmesh.new()
    segs, nz_steps = 24, 32
    rings = []
    for j in range(nz_steps + 1):
        t = j / nz_steps
        z = tz + t * (bot_z - tz)
        r = stream_r * (1.0 - 0.28 * (t ** 0.7)) * (1.0 + 0.08 * math.sin(t * 26.0))
        rings.append([bm.verts.new((tx + r * math.cos(2 * math.pi * i / segs),
                                    ty + r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for j in range(nz_steps):
        for i in range(segs):
            q = (i + 1) % segs
            bm.faces.new((rings[j][i], rings[j][q], rings[j + 1][q], rings[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Stream")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat_w)
    ob_s = bpy.data.objects.new(name + "_Stream", me)
    coll.objects.link(ob_s)

    # Soft rising steam plume
    bm_v = bmesh.new()
    bmesh.ops.create_cube(bm_v, size=1.0)
    bmesh.ops.scale(bm_v, vec=Vector((0.55, 0.45, 0.65)), verts=bm_v.verts)
    me_v = bpy.data.meshes.new(name + "_Steam")
    bm_v.to_mesh(me_v)
    bm_v.free()
    ob_v = bpy.data.objects.new(name + "_Steam", me_v)
    ob_v.location = (tx, ty, bot_z + 0.34)
    coll.objects.link(ob_v)

    mv = bpy.data.materials.new(name + "_SteamMat")
    mv.use_nodes = True
    nt = mv.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    vol = N.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (1.0, 0.96, 0.92, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.52

    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs["Vector"])
    sx = N.new("ShaderNodeMath"); sx.operation = "SUBTRACT"; sx.inputs[1].default_value = 0.5
    L.new(sep.outputs["X"], sx.inputs[0])
    sy = N.new("ShaderNodeMath"); sy.operation = "SUBTRACT"; sy.inputs[1].default_value = 0.5
    L.new(sep.outputs["Y"], sy.inputs[0])
    sx2 = N.new("ShaderNodeMath"); sx2.operation = "MULTIPLY"; L.new(sx.outputs["Value"], sx2.inputs[0]); L.new(sx.outputs["Value"], sx2.inputs[1])
    sy2 = N.new("ShaderNodeMath"); sy2.operation = "MULTIPLY"; L.new(sy.outputs["Value"], sy2.inputs[0]); L.new(sy.outputs["Value"], sy2.inputs[1])
    r2 = N.new("ShaderNodeMath"); r2.operation = "ADD"; L.new(sx2.outputs["Value"], r2.inputs[0]); L.new(sy2.outputs["Value"], r2.inputs[1])

    rf = N.new("ShaderNodeValToRGB"); rf.color_ramp.interpolation = "EASE"
    rf.color_ramp.elements[0].position = 0.0; rf.color_ramp.elements[0].color = (1, 1, 1, 1)
    rf.color_ramp.elements[1].position = 0.20; rf.color_ramp.elements[1].color = (0, 0, 0, 1)
    L.new(r2.outputs["Value"], rf.inputs["Fac"])

    zf = N.new("ShaderNodeValToRGB"); zf.color_ramp.interpolation = "EASE"
    ze = zf.color_ramp.elements
    ze[0].position = 0.0; ze[0].color = (0, 0, 0, 1)
    ze[1].position = 1.0; ze[1].color = (0, 0, 0, 1)
    ze.new(0.22).color = (1, 1, 1, 1)
    ze.new(0.68).color = (0.35, 0.35, 0.35, 1)
    L.new(sep.outputs["Z"], zf.inputs["Fac"])

    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3.4, 3.4, 1.8)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 5.0; nz.inputs["Distortion"].default_value = 1.2
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nr = N.new("ShaderNodeValToRGB")
    nr.color_ramp.elements[0].position = 0.42; nr.color_ramp.elements[0].color = (0, 0, 0, 1)
    nr.color_ramp.elements[1].position = 0.74; nr.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(nz.outputs["Fac"], nr.inputs["Fac"])

    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(rf.outputs["Color"], m1.inputs[0]); L.new(zf.outputs["Color"], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; L.new(m1.outputs["Value"], m2.inputs[0]); L.new(nr.outputs["Color"], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = float(steam_density); L.new(m2.outputs["Value"], m3.inputs[0])
    L.new(m3.outputs["Value"], vol.inputs["Density"])
    L.new(vol.outputs["Volume"], out.inputs["Volume"])
    me_v.materials.append(mv)
    return ob_s, ob_v


def verify_ies_calibration():
    """Verify every canonical IES file peaks at IES_PEAK_CD so IES_STRENGTH calibration holds."""
    for fn in ("downlight_36deg.ies", "downlight_55deg.ies", "sconce_updown.ies"):
        p = os.path.join(IES_DIR, fn)
        assert os.path.exists(p), f"Missing canonical IES file: {p}"
        lines = [ln.strip() for ln in open(p) if ln.strip()]
        vals = [float(x) for x in lines[-1].split()]
        pk = max(vals)
        assert abs(pk - IES_PEAK_CD) < 1.0, f"{fn} peak {pk} != {IES_PEAK_CD}"
    return True
