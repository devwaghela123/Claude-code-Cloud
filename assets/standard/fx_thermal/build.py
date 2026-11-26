"""AVITOR Standard Kit: fx_thermal (Tier 5 B3 FX, Camera & Grade Presets, asset #133).
False-color infrared thermography / FLIR thermal-camera look shader presets (Film 04 factory & heat-recovery visualization).

Variants:
  - ironbow_industrial_thermography: Classic FLIR Ironbow palette (deep violet/black 15 °C cold -> magenta -> orange ->
                                     bright yellow/white 65 °C hot) mapped by surface temperature attribute and demonstrated
                                     on a shell-and-tube heat exchanger vessel, finned condenser block, and steam/hot-water header.
  - rainbow_high_contrast_delta: Scientific high-contrast Rainbow thermal gradient (deep blue -> cyan -> green -> yellow ->
                                 crimson -> white) revealing precise delta-T across a helical heat-exchanger coil and comparing
                                 insulated vs uninsulated pipe flange joints (thermal bridging leak visualization).
  - arctic_heat_recovery_split: Custom AVITOR keynote dual-circuit thermal shader contrasting ice-blue 7 °C chilled water
                                absorption against glowing gold-crimson 60 °C hot water recovery across a Brazed Plate Heat
                                Exchanger (BPHE) and dual buffer manifold skid.

Real dimensions:
  - ironbow_industrial_thermography: ~1750 x 880 x 1520 mm (Shell-and-tube HX Ø420 x 1250 mm + scale bar + FLIR HUD bezel).
  - rainbow_high_contrast_delta: ~1650 x 850 x 1480 mm (Helical counterflow coil assembly + insulated/uninsulated flange pair).
  - arctic_heat_recovery_split: ~1850 x 900 x 1550 mm (AVITOR BPHE core + twin thermal buffer cylinders + cross-over piping).
  - Each mesh carries vertex color / float attribute `temperature_norm` (0.0 = 7 °C .. 1.0 = 65 °C) and UV `thermal_map` so
    both Cycles shaders (Attribute + ColorRamp + Fresnel edge glow) and GLB exports display accurate thermography gradients.

Origin: (0, 0, 0) at floor level. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "film", "lib"))
import std  # noqa: E402
import mep  # noqa: E402


# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)


def eval_color_stops(t, stops):
    """Evaluate linear RGB color at normalized t in [0, 1] from list of (pos, hex_str) stops."""
    t = max(0.0, min(1.0, t))
    S = std._srgb
    for i in range(len(stops) - 1):
        p0, h0 = stops[i]
        p1, h1 = stops[i + 1]
        if p0 <= t <= p1 or i == len(stops) - 2:
            f = (t - p0) / max(1e-6, p1 - p0)
            f = max(0.0, min(1.0, f))
            c0, c1 = S(h0), S(h1)
            return (c0[0] + (c1[0] - c0[0]) * f,
                    c0[1] + (c1[1] - c0[1]) * f,
                    c0[2] + (c1[2] - c0[2]) * f, 1.0)
    return (*S(stops[-1][1]), 1.0)


IRONBOW_STOPS = [
    (0.00, "#08041A"),  # 15 °C deep indigo/black
    (0.20, "#310A6B"),  # 25 °C royal violet
    (0.42, "#8E0E68"),  # 36 °C crimson-magenta
    (0.64, "#DF4215"),  # 47 °C blazing orange
    (0.84, "#FCA80D"),  # 57 °C golden yellow
    (1.00, "#FFFCE6"),  # 65 °C incandescent white-hot
]

RAINBOW_STOPS = [
    (0.00, "#051968"),  # 10 °C deep cobalt
    (0.20, "#0088FF"),  # 21 °C cyan-blue
    (0.42, "#00D65B"),  # 32 °C emerald green
    (0.64, "#FFE600"),  # 44 °C pure yellow
    (0.84, "#FF2600"),  # 55 °C vermilion red
    (1.00, "#FFFFFF"),  # 65 °C peak white
]

ARCTIC_SPLIT_STOPS = [
    (0.00, "#00F0FF"),  # 7 °C luminous cyan-ice (chilled supply)
    (0.24, "#0066CC"),  # 12 °C cobalt chilled return
    (0.46, "#16202A"),  # 26 °C neutral dark slate ambient barrier
    (0.66, "#B71C1C"),  # 45 °C crimson recovery warm
    (0.86, "#FF8F00"),  # 55 °C amber-gold recovery
    (1.00, "#FFF59D"),  # 60 °C solar gold-white core
]


def make_thermal_shader(name, stops, emis_strength=2.2, fx_channel="R"):
    """Build a false-color thermography shader driven by vertex color / attribute `temperature` (with UV fallback)
     plus Fresnel IR grazing edge rim and mep.py `fx` AOV output."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N = nt.nodes
    L = nt.links
    b = N["Principled BSDF"]

    S = std._srgb
    b.inputs["Roughness"].default_value = 0.28
    b.inputs["Metallic"].default_value = 0.10
    b.inputs["Coat Weight"].default_value = 0.40
    b.inputs["Emission Strength"].default_value = emis_strength

    # Vertex Color / Attribute `temp_col` (baked directly from temperature stops + UV `thermal_map` X mapped through ColorRamp)
    uv = N.new("ShaderNodeUVMap")
    uv.uv_map = "thermal_map"
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(uv.outputs["UV"], sep.inputs["Vector"])

    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    # Populate color ramp from stops
    ramp.color_ramp.elements[0].position = stops[0][0]
    ramp.color_ramp.elements[0].color = (*S(stops[0][1]), 1.0)
    ramp.color_ramp.elements[1].position = stops[-1][0]
    ramp.color_ramp.elements[1].color = (*S(stops[-1][1]), 1.0)
    for pos, hex_c in stops[1:-1]:
        el = ramp.color_ramp.elements.new(pos)
        el.color = (*S(hex_c), 1.0)
    L.new(sep.outputs["X"], ramp.inputs["Fac"])

    # Also blend with Vertex Color `temp_col` so GLB export & vertex-painted gradients work seamlessly
    vcol = N.new("ShaderNodeVertexColor")
    vcol.layer_name = "temp_col"

    # Fresnel grazing IR camera edge enhancement (classic FLIR MSX / edge-boost look)
    fres = N.new("ShaderNodeLayerWeight")
    fres.inputs["Blend"].default_value = 0.28
    mix_edge = N.new("ShaderNodeMix")
    mix_edge.data_type = "RGBA"
    mix_edge.inputs["B"].default_value = (*S(stops[-1][1]), 1.0)
    L.new(fres.outputs["Facing"], mix_edge.inputs["Factor"])
    L.new(ramp.outputs["Color"], mix_edge.inputs["A"])

    L.new(ramp.outputs["Color"], b.inputs["Base Color"])
    L.new(mix_edge.outputs["Result"], b.inputs["Emission Color"])

    # Write fx AOV for compositor
    mep._aov(nt, "fx", color={"R": (1, 0, 0), "G": (0, 1, 0), "B": (0, 0, 1)}[fx_channel])
    return mat


def assign_thermal_field(ob, temp_fn, stops):
    """Assign UV `thermal_map` (U = normalized temperature in [0..1]) and Vertex Color `temp_col` to every loop of `ob`
    using world/local vertex coordinates evaluated by `temp_fn(v_co) -> float in [0..1]`."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv.get("thermal_map") or bm.loops.layers.uv.new("thermal_map")
    cl = bm.loops.layers.color.get("temp_col") or bm.loops.layers.color.new("temp_col")

    rot_mat = ob.rotation_euler.to_matrix().to_4x4()
    xform = Matrix.Translation(ob.location) @ rot_mat

    for f in bm.faces:
        for lp in f.loops:
            w_co = xform @ lp.vert.co
            t = max(0.0, min(1.0, float(temp_fn(w_co))))
            lp[uvl].uv = (t, 0.5)
            lp[cl] = eval_color_stops(t, stops)

    bm.to_mesh(me)
    bm.free()
    return ob


def add_thermal_scale_bar_and_reticle(root, prefix, x_bar, z_mid, mat_thermal, stops, M, min_label="15C", max_label="65C"):
    """Build a vertical false-color calibration scale bar with min/max temperature labels and a 3D FLIR target reticle."""
    # Scale bar backing plate
    std.rbox(f"{prefix}_scale_frame", (0.110, 0.024, 0.960), (x_bar, -0.220, z_mid), mat=M["hud_dark"], parent=root, bev=0.003)

    # Segmented vertical gradient bar (24 vertical subdivisions for smooth false-color ramp)
    bm = bmesh.new()
    n_z = 28
    w, d, h = 0.064, 0.016, 0.780
    z0 = z_mid - h * 0.5
    for i in range(n_z):
        t0 = i / n_z
        t1 = (i + 1) / n_z
        za = z0 + t0 * h
        zb = z0 + t1 * h
        v0 = bm.verts.new((x_bar - w * 0.5, -0.232, za))
        v1 = bm.verts.new((x_bar + w * 0.5, -0.232, za))
        v2 = bm.verts.new((x_bar + w * 0.5, -0.232, zb))
        v3 = bm.verts.new((x_bar - w * 0.5, -0.232, zb))
        f = bm.faces.new((v0, v1, v2, v3))
        f.smooth = True
    me = bpy.data.meshes.new(f"{prefix}_scale_bar")
    bm.to_mesh(me)
    bm.free()
    bar_ob = bpy.data.objects.new(f"{prefix}_scale_bar", me)
    bpy.context.scene.collection.objects.link(bar_ob)
    bar_ob.parent = root
    bar_ob.data.materials.append(mat_thermal)
    assign_thermal_field(bar_ob, lambda p: (p.z - z0) / h, stops)

    # Scale bar top/bottom temperature readout plates
    std.text_plate(f"{prefix}_lbl_max", max_label, 0.044, (x_bar, -0.236, z_mid + 0.435), M["hud_white"], parent=root)
    std.text_plate(f"{prefix}_lbl_min", min_label, 0.044, (x_bar, -0.236, z_mid - 0.435), M["hud_cyan"], parent=root)

    # Hotspot crosshair reticle ring on front of vessel
    cyl_axis(f"{prefix}_reticle_ring", 0.068, 0.008, (0.0, -0.320, z_mid + 0.120), M["hud_white"], root, axis="Y", verts=24, cap=False)
    std.rbox(f"{prefix}_ret_tick_l", (0.036, 0.006, 0.006), (-0.082, -0.320, z_mid + 0.120), mat=M["hud_white"], parent=root, bev=0.001)
    std.rbox(f"{prefix}_ret_tick_r", (0.036, 0.006, 0.006), (0.082, -0.320, z_mid + 0.120), mat=M["hud_white"], parent=root, bev=0.001)
    std.rbox(f"{prefix}_ret_tick_u", (0.006, 0.006, 0.036), (0.0, -0.320, z_mid + 0.202), mat=M["hud_white"], parent=root, bev=0.001)
    std.rbox(f"{prefix}_ret_tick_d", (0.006, 0.006, 0.036), (0.0, -0.320, z_mid + 0.038), mat=M["hud_white"], parent=root, bev=0.001)


def mats():
    S = std._srgb
    mep.setup_aovs(bpy.context.view_layer)

    m_ironbow = make_thermal_shader("FX_thermal_ironbow", IRONBOW_STOPS, emis_strength=2.3, fx_channel="R")
    m_rainbow = make_thermal_shader("FX_thermal_rainbow_delta", RAINBOW_STOPS, emis_strength=2.3, fx_channel="G")
    m_arctic = make_thermal_shader("FX_thermal_arctic_recovery", ARCTIC_SPLIT_STOPS, emis_strength=2.5, fx_channel="B")

    m_skid = std._principled("thermal_skid_slate", S("#161B22"), rough=0.42, metal=0.85)
    m_foam = std.M("insulation_black")
    m_hud_dark = std._principled("hud_bezel_dark", S("#0D1117"), rough=0.35, metal=0.5)
    m_hud_white = std._principled("hud_reticle_white", S("#FFFDE7"), rough=0.2, emis=S("#FFF9C4"), emis_s=3.5, noise=0.0)
    m_hud_cyan = std._principled("hud_reticle_cyan", S("#00E5FF"), rough=0.2, emis=S("#00E5FF"), emis_s=3.2, noise=0.0)
    m_hud_amber = std._principled("hud_reticle_amber", S("#FFAB00"), rough=0.2, emis=S("#FFAB00"), emis_s=3.5, noise=0.0)

    return {
        "ironbow": m_ironbow,
        "rainbow": m_rainbow,
        "arctic": m_arctic,
        "skid": m_skid,
        "foam": m_foam,
        "hud_dark": m_hud_dark,
        "hud_white": m_hud_white,
        "hud_cyan": m_hud_cyan,
        "hud_amber": m_hud_amber,
    }


# ---------------------------------------------------------------- Variant 1: ironbow_industrial_thermography
def build_ironbow_industrial_thermography(x_offset, M):
    """Classic FLIR Ironbow palette on shell-and-tube heat exchanger vessel, finned heat sink & manifold."""
    root = std.root("fx_thermal__ironbow_industrial_thermography", loc=(x_offset, 0, 0))

    # 1. Dark non-reflective industrial skid plinth & saddle cradles (1700 x 800 mm)
    std.rbox("iron_skid_base", (1.700, 0.780, 0.060), (0, 0, 0.030), mat=M["skid"], parent=root, bev=0.004)
    for sx in (-0.420, 0.320):
        std.rbox(f"iron_saddle_{sx:+.2f}", (0.080, 0.440, 0.340), (sx, 0.020, 0.230), mat=M["skid"], parent=root, bev=0.004)

    # Temperature field function for Ironbow assembly:
    # Hot 65 °C steam/superheat enters at top-left (x=-0.55, z=1.15) -> cools along vessel toward bottom-right (x=+0.50, z=0.35)
    def temp_ironbow(p):
        tx = 1.0 - (p.x + 0.65) / 1.25
        tz = (p.z - 0.30) / 0.95
        return max(0.02, min(0.99, 0.58 * tx + 0.42 * tz))

    # 2. Horizontal Shell-and-Tube Heat Exchanger Vessel (subdivided along X for smooth axial thermal gradient)
    bm = bmesh.new()
    n_rings = 28
    n_circ = 28
    r_ves = 0.210
    x0, x1 = -0.620, 0.520
    zc, yc = 0.580, 0.020
    rings = []
    for i in range(n_rings + 1):
        xx = x0 + (x1 - x0) * (i / n_rings)
        # End dished bonnets at i=0 and i=n_rings
        rr = r_ves * (0.72 if i in (0, n_rings) else 1.0)
        ring = [bm.verts.new((xx, yc + rr * math.cos(2 * math.pi * k / n_circ), zc + rr * math.sin(2 * math.pi * k / n_circ)))
                for k in range(n_circ)]
        rings.append(ring)
    for i in range(n_rings):
        for k in range(n_circ):
            k2 = (k + 1) % n_circ
            f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            f.smooth = True
    for r_end in (rings[0], list(reversed(rings[-1]))):
        bm.faces.new(r_end)
    me_ves = bpy.data.meshes.new("iron_hx_vessel")
    bm.normal_update()
    bm.to_mesh(me_ves)
    bm.free()
    ob_ves = bpy.data.objects.new("iron_hx_vessel", me_ves)
    bpy.context.scene.collection.objects.link(ob_ves)
    ob_ves.parent = root
    ob_ves.data.materials.append(M["ironbow"])
    assign_thermal_field(ob_ves, temp_ironbow, IRONBOW_STOPS)

    # 3. Radial Heat-Exchanger Bolted Flanges & Cooling Fins along shell
    for fx in (-0.540, -0.180, 0.160, 0.440):
        flg = cyl_axis(f"iron_flange_{fx:+.2f}", 0.248, 0.028, (fx, yc, zc), M["ironbow"], root, axis="X", verts=28)
        assign_thermal_field(flg, temp_ironbow, IRONBOW_STOPS)

    # 4. Overhead Hot Header & Vertical Inlet/Outlet Risers with Thermal Gradient
    pts_top = [
        (-0.480, yc, 0.780),
        (-0.480, yc, 1.240),
        (0.380, yc, 1.240),
        (0.380, yc, 0.780),
    ]
    ob_pipe, _ = mep.sweep("iron_overhead_loop", bpy.context.scene.collection,
                           mep.fillet([Vector(p) for p in pts_top], 0.14), 0.052, M["ironbow"], nseg=24, cap=True)
    ob_pipe.parent = root
    assign_thermal_field(ob_pipe, temp_ironbow, IRONBOW_STOPS)

    # 5. Finned Compressor / Heat-Rejection Block at Left Hot End (white-hot 65 °C core radiating outward)
    for fi in range(8):
        fz = 0.860 + fi * 0.036
        fin = std.rbox(f"iron_radiator_fin_{fi}", (0.260, 0.260, 0.012), (-0.480, yc, fz), mat=M["ironbow"], parent=root, bev=0.002)
        assign_thermal_field(fin, lambda p, ii=fi: 0.98 - ii * 0.04, IRONBOW_STOPS)

    # 6. Calibration Scale Bar (15 °C -> 65 °C) & FLIR Reticle + Bottom Legend
    add_thermal_scale_bar_and_reticle(root, "iron", 0.720, 0.780, M["ironbow"], IRONBOW_STOPS, M, "15C", "65C")
    std.rbox("iron_badge_plate", (0.640, 0.020, 0.110), (-0.050, -0.370, 0.110), mat=M["hud_dark"], parent=root, bev=0.003)
    std.text_plate("iron_badge_txt", "FLIR IRONBOW  15C - 65C", 0.042, (-0.050, -0.382, 0.110), M["hud_amber"], parent=root)

    return root


# ---------------------------------------------------------------- Variant 2: rainbow_high_contrast_delta
def build_rainbow_high_contrast_delta(x_offset, M):
    """Scientific Rainbow thermal gradient showing precise delta-T across a helical coil and insulated vs uninsulated joints."""
    root = std.root("fx_thermal__rainbow_high_contrast_delta", loc=(x_offset, 0, 0))

    # 1. Skid frame & twin vertical test columns
    std.rbox("rain_skid_base", (1.660, 0.780, 0.060), (0, 0, 0.030), mat=M["skid"], parent=root, bev=0.004)
    for sx in (-0.540, 0.340):
        std.rbox(f"rain_post_{sx:+.2f}", (0.045, 0.045, 1.360), (sx, 0.220, 0.710), mat=M["skid"], parent=root, bev=0.002)

    # 2. Central Helical Heat-Exchanger Coil (6 turns rising from Z=0.28m cold blue to Z=1.22m red/white hot)
    helix_pts = []
    n_pts = 96
    r_helix = 0.220
    xc, yc = -0.320, -0.020
    for i in range(n_pts):
        t = i / (n_pts - 1)
        ang = t * 5.5 * 2.0 * math.pi
        hx = xc + r_helix * math.cos(ang)
        hy = yc + r_helix * math.sin(ang)
        hz = 0.260 + t * 0.980
        helix_pts.append(Vector((hx, hy, hz)))

    ob_helix, _ = mep.sweep("rain_helical_coil", bpy.context.scene.collection, helix_pts, 0.030, M["rainbow"], nseg=20, cap=True)
    ob_helix.parent = root
    assign_thermal_field(ob_helix, lambda p: (p.z - 0.260) / 0.980, RAINBOW_STOPS)

    # Central glass/core column inside helix showing counterflow vertical temperature gradient
    bm_core = bmesh.new()
    n_z = 24
    n_c = 24
    r_c = 0.115
    rings_c = []
    for i in range(n_z + 1):
        zz = 0.220 + (i / n_z) * 1.060
        rings_c.append([bm.verts.new((xc + r_c * math.cos(2 * math.pi * k / n_c),
                                      yc + r_c * math.sin(2 * math.pi * k / n_c), zz))
                        for k in range(n_c)] if False else [])
    bm_core.free()

    # Build vertical segmented counterflow core cylinder
    bm_c = bmesh.new()
    rings_c = []
    for i in range(n_z + 1):
        zz = 0.220 + (i / n_z) * 1.060
        rings_c.append([bm_c.verts.new((xc + r_c * math.cos(2 * math.pi * k / n_c),
                                        yc + r_c * math.sin(2 * math.pi * k / n_c), zz))
                        for k in range(n_c)])
    for i in range(n_z):
        for k in range(n_c):
            k2 = (k + 1) % n_c
            f = bm_c.faces.new((rings_c[i][k], rings_c[i][k2], rings_c[i + 1][k2], rings_c[i + 1][k]))
            f.smooth = True
    bm_c.faces.new(rings_c[0])
    bm_c.faces.new(list(reversed(rings_c[-1])))
    me_c = bpy.data.meshes.new("rain_counterflow_core")
    bm_c.normal_update()
    bm_c.to_mesh(me_c)
    bm_c.free()
    ob_c = bpy.data.objects.new("rain_counterflow_core", me_c)
    bpy.context.scene.collection.objects.link(ob_c)
    ob_c.parent = root
    ob_c.data.materials.append(M["rainbow"])
    assign_thermal_field(ob_c, lambda p: 1.0 - (p.z - 0.220) / 1.060, RAINBOW_STOPS)

    # 3. Insulated vs Uninsulated Pipe Joint Comparison (Right side X = +0.25m)
    # Demonstrates how nitrile foam insulation suppresses surface IR signature (cool blue/green 22 °C exterior)
    # while an uninsulated exposed brass flange joint glows white/red hot (62 °C thermal leak)!
    pts_joint = [(0.240, -0.020, 0.240), (0.240, -0.020, 1.280)]
    ob_riser, _ = mep.sweep("rain_joint_pipe", bpy.context.scene.collection,
                            mep.fillet([Vector(p) for p in pts_joint], 0.05), 0.048, M["rainbow"], nseg=24, cap=True)
    ob_riser.parent = root
    # Temperature peaks sharply around exposed flange at Z=0.92m, stays cool 0.18 along lower insulated sleeve
    assign_thermal_field(
        ob_riser,
        lambda p: 0.96 * math.exp(-((p.z - 0.940) / 0.16) ** 2) + 0.18 * (1.0 - math.exp(-((p.z - 0.940) / 0.18) ** 2)),
        RAINBOW_STOPS
    )

    # Lower insulated foam jacket section (Z = 0.28 to 0.72m) with cool blue/green exterior
    ob_ins = cyl_axis("rain_insulated_sleeve", 0.072, 0.420, (0.240, -0.020, 0.500), M["rainbow"], root, axis="Z", verts=24)
    assign_thermal_field(ob_ins, lambda p: 0.14 + 0.08 * ((p.z - 0.290) / 0.420), RAINBOW_STOPS)

    # Upper uninsulated bolted flange joint at Z = 0.94m (glowing red/white thermal anomaly)
    ob_flg1 = cyl_axis("rain_unins_flange_lo", 0.092, 0.028, (0.240, -0.020, 0.920), M["rainbow"], root, axis="Z", verts=24)
    ob_flg2 = cyl_axis("rain_unins_flange_hi", 0.092, 0.028, (0.240, -0.020, 0.960), M["rainbow"], root, axis="Z", verts=24)
    assign_thermal_field(ob_flg1, lambda p: 0.94, RAINBOW_STOPS)
    assign_thermal_field(ob_flg2, lambda p: 0.98, RAINBOW_STOPS)

    # 4. Rainbow Scale Bar & Legend
    add_thermal_scale_bar_and_reticle(root, "rain", 0.680, 0.780, M["rainbow"], RAINBOW_STOPS, M, "10C", "65C")
    std.rbox("rain_badge_plate", (0.640, 0.020, 0.110), (-0.050, -0.370, 0.110), mat=M["hud_dark"], parent=root, bev=0.003)
    std.text_plate("rain_badge_txt", "RAINBOW DELTA-T  +55K", 0.042, (-0.050, -0.382, 0.110), M["hud_cyan"], parent=root)

    return root


# ---------------------------------------------------------------- Variant 3: arctic_heat_recovery_split
def build_arctic_heat_recovery_split(x_offset, M):
    """Custom AVITOR keynote thermal shader contrasting ice-blue 7 °C chilled water absorption against glowing
    gold-crimson 60 °C hot water recovery across a central Brazed Plate Heat Exchanger (BPHE)."""
    root = std.root("fx_thermal__arctic_heat_recovery_split", loc=(x_offset, 0, 0))

    # 1. Keynote Skid Base & Central Brazed Plate Heat Exchanger (BPHE) Pedestal
    std.rbox("arc_skid_base", (1.820, 0.820, 0.060), (0, 0, 0.030), mat=M["skid"], parent=root, bev=0.004)

    # Central Brazed Plate Heat Exchanger (BPHE) stack at X = 0.0:
    # 16 chevron-corrugated plates transitioning from ice-blue 7 °C on left (-X) to solar gold 60 °C on right (+X)
    n_plates = 14
    for pi in range(n_plates):
        t_p = pi / (n_plates - 1)
        px = -0.140 + t_p * 0.280
        pl = std.rbox(f"arc_bphe_plate_{pi}", (0.014, 0.280, 0.560), (px, -0.020, 0.680), mat=M["arctic"], parent=root, bev=0.002)
        assign_thermal_field(pl, lambda p, tt=t_p: tt, ARCTIC_SPLIT_STOPS)

    # Left Cold Buffer Vessel (7 °C -> 12 °C Chilled Water Absorption, X = -0.52m)
    bm_cold = bmesh.new()
    n_z, n_c, r_v = 20, 24, 0.165
    rings_l = []
    for i in range(n_z + 1):
        zz = 0.220 + (i / n_z) * 1.040
        rings_l.append([bm_cold.verts.new((-0.520 + r_v * math.cos(2 * math.pi * k / n_c),
                                           -0.020 + r_v * math.sin(2 * math.pi * k / n_c), zz))
                        for k in range(n_c)])
    for i in range(n_z):
        for k in range(n_c):
            k2 = (k + 1) % n_c
            f = bm_cold.faces.new((rings_l[i][k], rings_l[i][k2], rings_l[i + 1][k2], rings_l[i + 1][k]))
            f.smooth = True
    bm_cold.faces.new(rings_l[0])
    bm_cold.faces.new(list(reversed(rings_l[-1])))
    me_cold = bpy.data.meshes.new("arc_chw_buffer_tank")
    bm_cold.normal_update()
    bm_cold.to_mesh(me_cold)
    bm_cold.free()
    ob_cold = bpy.data.objects.new("arc_chw_buffer_tank", me_cold)
    bpy.context.scene.collection.objects.link(ob_cold)
    ob_cold.parent = root
    ob_cold.data.materials.append(M["arctic"])
    # Cold tank spans t in [0.00 (bottom 7 °C) .. 0.32 (top 12 °C return)]
    assign_thermal_field(ob_cold, lambda p: 0.30 * ((p.z - 0.220) / 1.040), ARCTIC_SPLIT_STOPS)

    # Right Hot Recovery Tank (45 °C -> 60 °C Free Hot Water Recovery, X = +0.44m)
    bm_hot = bmesh.new()
    rings_r = []
    for i in range(n_z + 1):
        zz = 0.220 + (i / n_z) * 1.040
        rings_r.append([bm_hot.verts.new((0.440 + r_v * math.cos(2 * math.pi * k / n_c),
                                          -0.020 + r_v * math.sin(2 * math.pi * k / n_c), zz))
                        for k in range(n_c)])
    for i in range(n_z):
        for k in range(n_c):
            k2 = (k + 1) % n_c
            f = bm_hot.faces.new((rings_r[i][k], rings_r[i][k2], rings_r[i + 1][k2], rings_r[i + 1][k]))
            f.smooth = True
    bm_hot.faces.new(rings_r[0])
    bm_hot.faces.new(list(reversed(rings_r[-1])))
    me_hot = bpy.data.meshes.new("arc_hw_recovery_tank")
    bm_hot.normal_update()
    bm_hot.to_mesh(me_hot)
    bm_hot.free()
    ob_hot = bpy.data.objects.new("arc_hw_recovery_tank", me_hot)
    bpy.context.scene.collection.objects.link(ob_hot)
    ob_hot.parent = root
    ob_hot.data.materials.append(M["arctic"])
    # Hot tank spans t in [0.64 (bottom 45 °C) .. 1.00 (top 60 °C supply)]
    assign_thermal_field(ob_hot, lambda p: 0.64 + 0.36 * ((p.z - 0.220) / 1.040), ARCTIC_SPLIT_STOPS)

    # 3. Connecting Heat-Transfer Bridge Loops between BPHE and Cold/Hot Vessels
    pts_c_loop = [(-0.520, -0.020, 1.260), (-0.520, -0.020, 1.420), (-0.080, -0.020, 1.420), (-0.080, -0.020, 0.960)]
    ob_cl, _ = mep.sweep("arc_cold_bridge", bpy.context.scene.collection,
                         mep.fillet([Vector(p) for p in pts_c_loop], 0.10), 0.038, M["arctic"], nseg=20, cap=True)
    ob_cl.parent = root
    assign_thermal_field(ob_cl, lambda p: 0.05 + 0.25 * ((p.x + 0.520) / 0.440), ARCTIC_SPLIT_STOPS)

    pts_h_loop = [(0.080, -0.020, 0.960), (0.080, -0.020, 1.420), (0.440, -0.020, 1.420), (0.440, -0.020, 1.260)]
    ob_hl, _ = mep.sweep("arc_hot_bridge", bpy.context.scene.collection,
                         mep.fillet([Vector(p) for p in pts_h_loop], 0.10), 0.038, M["arctic"], nseg=20, cap=True)
    ob_hl.parent = root
    assign_thermal_field(ob_hl, lambda p: 0.72 + 0.28 * ((p.x - 0.080) / 0.360), ARCTIC_SPLIT_STOPS)

    # 4. Arctic Split Scale Bar & Keynote Legend
    add_thermal_scale_bar_and_reticle(root, "arc", 0.780, 0.780, M["arctic"], ARCTIC_SPLIT_STOPS, M, "7C CHW", "60C HW")
    std.rbox("arc_badge_plate", (0.720, 0.020, 0.110), (-0.040, -0.390, 0.110), mat=M["hud_dark"], parent=root, bev=0.003)
    std.text_plate("arc_badge_txt", "AVITOR SPLIT  7C ICE / 60C GOLD", 0.040, (-0.040, -0.402, 0.110), M["hud_white"], parent=root)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building fx_thermal (3 variants)...")
    r_iron = build_ironbow_industrial_thermography(0.0, M)
    r_rain = build_rainbow_high_contrast_delta(2.2, M)
    r_arc = build_arctic_heat_recovery_split(4.5, M)
    roots = [r_iron, r_rain, r_arc]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total fx_thermal tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("fx_thermal", roots, here=HERE,
                    proof_views=((-32, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.18)
    elapsed = time.time() - t0
    print(f"FINISHED fx_thermal: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
