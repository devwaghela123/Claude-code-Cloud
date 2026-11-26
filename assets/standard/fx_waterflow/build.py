"""AVITOR Standard Kit: fx_waterflow (Tier 5 B3 FX, Camera & Grade Presets, asset #132).
UV-driven directional water flow pulse shaders & routed pipe segments compatible with film/lib/mep.py AOVs (pu, pk, pd).

Variants:
  - chilled_water_7c_supply_pulse: Cobalt-blue insulated pipe cutaway loop with animated/traveling luminous cyan-blue
                                   directional chevrons/pulses indicating 7 °C supply flow away from AVITOR (pd = +1, pk = B).
  - hot_water_60c_recovery_pulse: Crimson-red insulated pipe loop with warm glowing amber-red traveling thermal pulses
                                  showing 60 °C heat-recovery delivery to storage tanks and showers (pd = +1, pk = R).
  - dual_header_counterflow_manifold: Paired supply & return manifold skid demonstrating simultaneous bidirectional flow
                                      pulses, flange unions, isolation ball valves, trapeze hangers, and AOV output nodes
                                      (pu network distance, pk kind R/G/B, pd direction +1/-1).

Real dimensions:
  - chilled_water_7c_supply_pulse: ~1650 x 850 x 1450 mm (DN50 pipe OD 60.3 mm + 32 mm nitrile insulation = Ø124 mm).
  - hot_water_60c_recovery_pulse: ~1650 x 850 x 1450 mm (DN50 pipe OD 60.3 mm + 32 mm nitrile insulation = Ø124 mm).
  - dual_header_counterflow_manifold: ~2100 x 950 x 1650 mm (DN80 headers Ø152 mm + 4 branch risers + Unistrut frame).
  - Compatible with film/lib/mep.py sweep UV map "flow" (U = distance in metres, V = circumferential 0..1) and AOVs.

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


def sweep_flow_pipe(name, pts, r, mat, parent=None, u0=0.0, bend_r=0.14, nseg=24, cap=True):
    """Sweep a smooth pipe along orthogonal corner points `pts` with fillet radius `bend_r` and UV map 'flow'."""
    path = mep.fillet([Vector(p) for p in pts], bend_r, seg=7)
    ob, length = mep.sweep(name, bpy.context.scene.collection, path, r, mat, u0=u0, nseg=nseg, cap=cap)
    if parent is not None:
        ob.parent = parent
    return ob, path, length


def sweep_cutaway_jacket(name, pts, r_inner, r_outer, mat_outer, mat_cut, parent=None, u0=0.0, bend_r=0.14,
                         nseg=24, cut_u_min=0.5, cut_u_max=2.8):
    """Sweep an outer insulation jacket that opens in a 180-degree front cutaway window between cut_u_min and cut_u_max
    so the inner UV-pulsing flow core and copper/steel carrier pipe are clearly visible from -Y."""
    path = mep.fillet([Vector(p) for p in pts], bend_r, seg=7)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("flow")
    n = len(path)
    tan = [(path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized() for i in range(n)]
    up = Vector((0, 0, 1)) if abs(tan[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tan[0].cross(up).normalized()
    rings_out, rings_in, us, s = [], [], [], 0.0
    for i, p in enumerate(path):
        if i:
            s += (p - path[i - 1]).length
            ax = tan[i - 1].cross(tan[i])
            if ax.length > 1e-9:
                nrm = Matrix.Rotation(tan[i - 1].angle(tan[i], 0.0), 3, ax.normalized()) @ nrm
        b = tan[i].cross(nrm)
        ro, ri = [], []
        for k in range(nseg):
            ang = 2 * math.pi * k / nseg
            dir_v = nrm * math.cos(ang) + b * math.sin(ang)
            ro.append(bm.verts.new(p + dir_v * r_outer))
            ri.append(bm.verts.new(p + dir_v * r_inner))
        rings_out.append(ro)
        rings_in.append(ri)
        us.append(u0 + s)

    for i in range(n - 1):
        u_mid = 0.5 * (us[i] + us[i + 1])
        in_cut = (cut_u_min <= u_mid <= cut_u_max)
        for k in range(nseg):
            k2 = (k + 1) % nseg
            # Skip front half of circumference when in cutaway window
            if in_cut and (k < nseg // 2):
                continue
            f = bm.faces.new((rings_out[i][k], rings_out[i][k2], rings_out[i + 1][k2], rings_out[i + 1][k]))
            f.smooth = True
            f.material_index = 0
            for lp, (uu, vv) in zip(f.loops, ((us[i], k / nseg), (us[i], (k + 1) / nseg),
                                              (us[i + 1], (k + 1) / nseg), (us[i + 1], k / nseg))):
                lp[uvl].uv = (uu, vv)
            if in_cut:
                fi = bm.faces.new((rings_in[i][k2], rings_in[i][k], rings_in[i + 1][k], rings_in[i + 1][k2]))
                fi.smooth = True
                fi.material_index = 1
                for lp, (uu, vv) in zip(fi.loops, ((us[i], (k + 1) / nseg), (us[i], k / nseg),
                                                   (us[i + 1], k / nseg), (us[i + 1], (k + 1) / nseg))):
                    lp[uvl].uv = (uu, vv)
        if in_cut:
            # Longitudinal cut edge faces at k = nseg//2 and k = 0
            for k_edge in (0, nseg // 2):
                fe = bm.faces.new((rings_in[i][k_edge], rings_out[i][k_edge],
                                   rings_out[i + 1][k_edge], rings_in[i + 1][k_edge]))
                fe.material_index = 1
                for lp in fe.loops:
                    lp[uvl].uv = (u_mid, 0.5)

    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat_outer)
    ob.data.materials.append(mat_cut)
    if parent is not None:
        ob.parent = parent
    return ob


def build_chevron_sleeve_mesh(name, path, r, mat, parent=None, direction=1, spacing=0.26):
    """Build explicit 3D luminous directional chevron rings along `path` so that both GLB (three.js) and Cycles
    renders unmistakably display crisp directional flow arrows in addition to the UV shader pulse."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(path)
    acc = [0.0]
    for i in range(1, n):
        acc.append(acc[-1] + (path[i] - path[i - 1]).length)
    total_len = acc[-1]

    def sample_path(s):
        s = max(0.0, min(total_len, s))
        for i in range(n - 1):
            if acc[i + 1] >= s or i == n - 2:
                seg_l = max(1e-6, acc[i + 1] - acc[i])
                t = (s - acc[i]) / seg_l
                p = path[i].lerp(path[i + 1], t)
                d = (path[i + 1] - path[i]).normalized()
                return p, d
        return path[-1], (path[-1] - path[-2]).normalized()

    s_val = 0.06
    n_circ = 16
    band_w = 0.036
    chevron_shift = 0.032 * direction
    while s_val < total_len - 0.05:
        p_c, d_vec = sample_path(s_val)
        up = Vector((0, 0, 1)) if abs(d_vec.z) < 0.9 else Vector((1, 0, 0))
        nrm = d_vec.cross(up).normalized()
        binrm = d_vec.cross(nrm).normalized()

        ring_back, ring_front = [], []
        for k in range(n_circ):
            ang = 2 * math.pi * k / n_circ
            # Two chevron peaks around circumference (front and back)
            v_wave = abs((k / n_circ) * 2.0 - 1.0)
            axial_off = chevron_shift * (1.0 - 2.0 * abs(v_wave - 0.5))
            radial = (nrm * math.cos(ang) + binrm * math.sin(ang)) * r
            p0 = p_c + d_vec * (axial_off - band_w * 0.5) + radial
            p1 = p_c + d_vec * (axial_off + band_w * 0.5) + radial
            ring_back.append(bm.verts.new(p0))
            ring_front.append(bm.verts.new(p1))

        for k in range(n_circ):
            k2 = (k + 1) % n_circ
            f = bm.faces.new((ring_back[k], ring_back[k2], ring_front[k2], ring_front[k]))
            f.smooth = True
        s_val += spacing

    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if parent is not None:
        ob.parent = parent
    return ob


# ---------------------------------------------------------------- Shader / AOV Preset Builder
def make_waterflow_pulse_shader(name, kind="cold", flow="S", base_hex="#08244A", pulse_hex="#00F0FF",
                                core_hex="#0D47A1", pulse_freq=3.2):
    """Build a UV-driven waterflow pulse shader using the 'flow' UV map (U = metres from AVITOR, V = around pipe)
    and writing mep.py AOVs: pu (distance), pk (hot R / gas G / cold B), pd (+1 supply / -1 return)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    N = nt.nodes
    L = nt.links
    b = N["Principled BSDF"]

    S = std._srgb
    c_base = S(base_hex)
    c_pulse = S(pulse_hex)
    c_core = S(core_hex)

    b.inputs["Base Color"].default_value = (*c_core, 1.0)
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Metallic"].default_value = 0.15
    b.inputs["Coat Weight"].default_value = 0.65
    b.inputs["Emission Color"].default_value = (*c_pulse, 1.0)
    b.inputs["Emission Strength"].default_value = 2.8

    # UV 'flow' coordinate node
    uv = N.new("ShaderNodeUVMap")
    uv.uv_map = "flow"
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(uv.outputs["UV"], sep.inputs["Vector"])

    # V chevron distortion: V in [0..1] -> pingpong around 0.5 to create directional arrow tips along U
    v_ping = N.new("ShaderNodeMath")
    v_ping.operation = "PINGPONG"
    v_ping.inputs[1].default_value = 0.5
    L.new(sep.outputs["Y"], v_ping.inputs[0])

    v_scale = N.new("ShaderNodeMath")
    v_scale.operation = "MULTIPLY"
    v_scale.inputs[1].default_value = 0.35 if flow == "S" else -0.35
    L.new(v_ping.outputs[0], v_scale.inputs[0])

    u_chev = N.new("ShaderNodeMath")
    u_chev.operation = "SUBTRACT"
    L.new(sep.outputs["X"], u_chev.inputs[0])
    L.new(v_scale.outputs[0], u_chev.inputs[1])

    # Traveling pulse phase node (animatable phase offset Value node)
    phase = N.new("ShaderNodeValue")
    phase.name = "flow_phase_offset"
    phase.label = "Flow Phase Offset (m)"
    phase.outputs[0].default_value = 0.15

    u_shifted = N.new("ShaderNodeMath")
    u_shifted.operation = "SUBTRACT" if flow == "S" else "ADD"
    L.new(u_chev.outputs[0], u_shifted.inputs[0])
    L.new(phase.outputs[0], u_shifted.inputs[1])

    u_freq = N.new("ShaderNodeMath")
    u_freq.operation = "MULTIPLY"
    u_freq.inputs[1].default_value = pulse_freq
    L.new(u_shifted.outputs[0], u_freq.inputs[0])

    u_fract = N.new("ShaderNodeMath")
    u_fract.operation = "FRACT"
    L.new(u_freq.outputs[0], u_fract.inputs[0])

    # Sharp pulse ramp (sawtooth tail + bright leading edge)
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*c_base, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.55)
    e_mid.color = (*c_core, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (*c_pulse, 1.0)
    e_end = ramp.color_ramp.elements.new(0.95)
    e_end.color = (*c_base, 1.0)
    L.new(u_fract.outputs[0], ramp.inputs["Fac"])

    L.new(ramp.outputs["Color"], b.inputs["Base Color"])
    L.new(ramp.outputs["Color"], b.inputs["Emission Color"])

    # Modulate emission strength between 0.45 (trough) and 4.2 (chevron peak)
    emis_map = N.new("ShaderNodeMapRange")
    emis_map.inputs["From Min"].default_value = 0.45
    emis_map.inputs["From Max"].default_value = 0.90
    emis_map.inputs["To Min"].default_value = 0.45
    emis_map.inputs["To Max"].default_value = 4.20
    L.new(u_fract.outputs[0], emis_map.inputs["Value"])
    L.new(emis_map.outputs["Result"], b.inputs["Emission Strength"])

    # Write mep.py AOVs: pu, pk, pd
    mep._aov(nt, "pu", link_value=sep.outputs["X"])
    mep._aov(nt, "pk", color={"hot": (1, 0, 0), "gas": (0, 1, 0), "cold": (0, 0, 1)}[kind])
    mep._aov(nt, "pd", value=1.0 if flow == "S" else -1.0)

    return mat


def mats():
    S = std._srgb
    # Ensure view layer AOVs exist
    mep.setup_aovs(bpy.context.view_layer)

    # 3 Core UV Waterflow Pulse Shaders
    m_chw_supply = make_waterflow_pulse_shader(
        "FX_waterflow_chw_7c_supply", kind="cold", flow="S",
        base_hex="#061A38", pulse_hex="#00F5FF", core_hex="#0277BD", pulse_freq=3.0
    )
    m_chw_return = make_waterflow_pulse_shader(
        "FX_waterflow_chw_12c_return", kind="cold", flow="R",
        base_hex="#0A284E", pulse_hex="#40C4FF", core_hex="#1565C0", pulse_freq=3.0
    )
    m_hw_supply = make_waterflow_pulse_shader(
        "FX_waterflow_hw_60c_supply", kind="hot", flow="S",
        base_hex="#3E0808", pulse_hex="#FFAB00", core_hex="#D50000", pulse_freq=3.0
    )
    m_hw_return = make_waterflow_pulse_shader(
        "FX_waterflow_hw_45c_return", kind="hot", flow="R",
        base_hex="#330A12", pulse_hex="#FF5252", core_hex="#AD1457", pulse_freq=3.0
    )

    # Luminous 3D chevron sleeve materials (for GLB + Cycles bright crisp highlights)
    m_chev_cyan = std._principled("fx_chevron_cyan_7c", S("#00FFFF"), rough=0.15, emis=S("#00E5FF"), emis_s=5.5, noise=0.0)
    m_chev_ice = std._principled("fx_chevron_ice_12c", S("#80D8FF"), rough=0.15, emis=S("#40C4FF"), emis_s=4.2, noise=0.0)
    m_chev_amber = std._principled("fx_chevron_amber_60c", S("#FFD740"), rough=0.15, emis=S("#FF9100"), emis_s=5.5, noise=0.0)
    m_chev_red = std._principled("fx_chevron_red_45c", S("#FF5252"), rough=0.15, emis=S("#FF1744"), emis_s=4.2, noise=0.0)

    # Outer Pipe Cladding & Nitrile Insulation Cutaway Materials
    m_foam_black = std.M("insulation_black")
    m_jacket_blue = std._principled("cladding_cobalt_blue", S("#0D47A1"), rough=0.34, metal=0.15, coat=0.25)
    m_jacket_red = std._principled("cladding_crimson_red", S("#B71C1C"), rough=0.34, metal=0.15, coat=0.25)
    m_cut_cyan = std._principled("cutaway_edge_cyan", S("#00B0FF"), rough=0.4, emis=S("#00B0FF"), emis_s=1.2, noise=0.0)
    m_cut_amber = std._principled("cutaway_edge_amber", S("#FF6D00"), rough=0.4, emis=S("#FF6D00"), emis_s=1.2, noise=0.0)

    # Structural & Mechanical Hardware
    m_steel_skid = std._principled("skid_frame_anthracite", S("#263238"), rough=0.38, metal=0.85)
    m_galv = std.M("galvanized")
    m_stainless = std.M("stainless")
    m_brass = std.M("brass")
    m_copper = std.M("copper")
    m_glass = std.M("glass")

    # AOV indicator badge materials (R, G, B, pu)
    m_aov_r = std._principled("aov_badge_hot_r", S("#FF1744"), rough=0.25, emis=S("#FF1744"), emis_s=2.5, noise=0.0)
    m_aov_g = std._principled("aov_badge_gas_g", S("#00E676"), rough=0.25, emis=S("#00E676"), emis_s=2.5, noise=0.0)
    m_aov_b = std._principled("aov_badge_cold_b", S("#2979FF"), rough=0.25, emis=S("#2979FF"), emis_s=2.5, noise=0.0)

    return {
        "chw_supply": m_chw_supply,
        "chw_return": m_chw_return,
        "hw_supply": m_hw_supply,
        "hw_return": m_hw_return,
        "chev_cyan": m_chev_cyan,
        "chev_ice": m_chev_ice,
        "chev_amber": m_chev_amber,
        "chev_red": m_chev_red,
        "foam_black": m_foam_black,
        "jacket_blue": m_jacket_blue,
        "jacket_red": m_jacket_red,
        "cut_cyan": m_cut_cyan,
        "cut_amber": m_cut_amber,
        "steel_skid": m_steel_skid,
        "galv": m_galv,
        "stainless": m_stainless,
        "brass": m_brass,
        "copper": m_copper,
        "glass": m_glass,
        "aov_r": m_aov_r,
        "aov_g": m_aov_g,
        "aov_b": m_aov_b,
    }


def add_inline_flow_hardware(root, prefix, p_valve, p_meter, kind, M):
    """Add brass union ball valve, inline turbine sight-glass flowmeter, and dial gauge on a horizontal pipe segment."""
    # Brass valve body & lever
    cyl_axis(f"{prefix}_valve_body", 0.056, 0.130, p_valve, M["brass"], root, axis="X", verts=20)
    cyl_axis(f"{prefix}_valve_nut_l", 0.064, 0.032, (p_valve[0] - 0.075, p_valve[1], p_valve[2]), M["brass"], root, axis="X", verts=6)
    cyl_axis(f"{prefix}_valve_nut_r", 0.064, 0.032, (p_valve[0] + 0.075, p_valve[1], p_valve[2]), M["brass"], root, axis="X", verts=6)
    cyl_axis(f"{prefix}_valve_stem", 0.014, 0.065, (p_valve[0], p_valve[1], p_valve[2] + 0.065), M["brass"], root, axis="Z", verts=12)
    lev_mat = M["chev_cyan"] if kind == "cold" else M["chev_amber"]
    std.rbox(f"{prefix}_valve_lever", (0.180, 0.028, 0.014), (p_valve[0] + 0.070, p_valve[1], p_valve[2] + 0.100),
             mat=lev_mat, parent=root, bev=0.002)

    # Ultrasonic / sight-glass flow sensor transmitter at p_meter
    cyl_axis(f"{prefix}_meter_flange_l", 0.078, 0.022, (p_meter[0] - 0.110, p_meter[1], p_meter[2]), M["stainless"], root, axis="X", verts=20)
    cyl_axis(f"{prefix}_meter_flange_r", 0.078, 0.022, (p_meter[0] + 0.110, p_meter[1], p_meter[2]), M["stainless"], root, axis="X", verts=20)
    cyl_axis(f"{prefix}_meter_sight", 0.055, 0.190, p_meter, M["glass"], root, axis="X", verts=20)
    cyl_axis(f"{prefix}_meter_stem", 0.016, 0.090, (p_meter[0], p_meter[1], p_meter[2] + 0.085), M["stainless"], root, axis="Z", verts=14)
    # Digital flow transmitter head facing -Y
    cyl_axis(f"{prefix}_meter_head", 0.068, 0.065, (p_meter[0], p_meter[1] - 0.015, p_meter[2] + 0.155), M["steel_skid"], root, axis="Y", verts=20)
    cyl_axis(f"{prefix}_meter_face", 0.054, 0.008, (p_meter[0], p_meter[1] - 0.048, p_meter[2] + 0.155), lev_mat, root, axis="Y", verts=20)


# ---------------------------------------------------------------- Variant 1: chilled_water_7c_supply_pulse
def build_chilled_water_7c_supply_pulse(x_offset, M):
    """Cobalt-blue insulated pipe cutaway loop with luminous cyan-blue 7 °C directional pulses."""
    root = std.root("fx_waterflow__chilled_water_7c_supply_pulse", loc=(x_offset, 0, 0))

    # 1. Unistrut floor display stand & pipe supports (1600 x 650 mm base)
    std.rbox("chw_base_plinth", (1.620, 0.640, 0.050), (0, 0, 0.025), mat=M["steel_skid"], parent=root, bev=0.004)
    for sx in (-0.580, 0.580):
        std.rbox(f"chw_post_{sx:+.2f}", (0.042, 0.042, 1.250), (sx, 0.140, 0.650), mat=M["galv"], parent=root, bev=0.002)
        std.rbox(f"chw_arm_lo_{sx:+.2f}", (0.042, 0.240, 0.042), (sx, 0.020, 0.340), mat=M["galv"], parent=root, bev=0.002)
        std.rbox(f"chw_arm_hi_{sx:+.2f}", (0.042, 0.240, 0.042), (sx, 0.020, 1.120), mat=M["galv"], parent=root, bev=0.002)

    # 2. Routed serpentine supply loop (DN50 core r=0.038m, insulation r=0.060m)
    pts = [
        (-0.720, -0.050, 0.400),
        (0.680, -0.050, 0.400),
        (0.680, -0.050, 1.180),
        (-0.680, -0.050, 1.180),
        (-0.680, 0.180, 1.180),
        (0.720, 0.180, 1.180),
    ]
    # Inner UV-pulsing flow core
    core_ob, path, total_l = sweep_flow_pipe("chw_7c_flow_core", pts, 0.040, M["chw_supply"], parent=root, u0=0.0, bend_r=0.15)
    # 3D luminous cyan directional chevrons along the entire flow path
    build_chevron_sleeve_mesh("chw_7c_chevrons", path, 0.044, M["chev_cyan"], parent=root, direction=1, spacing=0.22)
    # Outer cobalt-blue insulated jacket with large front cutaway window on both lower and upper front runs
    sweep_cutaway_jacket("chw_7c_jacket_cutaway", pts, 0.046, 0.062, M["jacket_blue"], M["cut_cyan"],
                         parent=root, u0=0.0, bend_r=0.15, cut_u_min=0.25, cut_u_max=3.45)

    # 3. Inline flowmeter & ball valve on upper rear return-to-manifold stretch
    add_inline_flow_hardware(root, "chw_7c", (-0.220, 0.180, 1.180), (0.250, 0.180, 1.180), "cold", M)

    # 4. Port connection flanges & MEP Port Empties
    cyl_axis("chw_inlet_flange", 0.082, 0.026, (-0.720, -0.050, 0.400), M["stainless"], root, axis="X", verts=24)
    cyl_axis("chw_outlet_flange", 0.082, 0.026, (0.720, 0.180, 1.180), M["stainless"], root, axis="X", verts=24)

    p_in = bpy.data.objects.new("PORT_chw_supply_1", None)
    p_in.empty_display_type = "SINGLE_ARROW"
    p_in.empty_display_size = 0.18
    p_in.location = (-0.720, -0.050, 0.400)
    p_in.rotation_euler = (0, math.pi / 2, 0)
    bpy.context.scene.collection.objects.link(p_in)
    p_in.parent = root

    p_out = bpy.data.objects.new("PORT_chw_supply_2", None)
    p_out.empty_display_type = "SINGLE_ARROW"
    p_out.empty_display_size = 0.18
    p_out.location = (0.720, 0.180, 1.180)
    p_out.rotation_euler = (0, -math.pi / 2, 0)
    bpy.context.scene.collection.objects.link(p_out)
    p_out.parent = root

    # 5. Legend / Temperature Badge on front plinth ("7C CHW SUPPLY")
    std.rbox("chw_badge_plate", (0.520, 0.020, 0.110), (0, -0.310, 0.110), mat=M["steel_skid"], parent=root, bev=0.003)
    std.text_plate("chw_badge_txt", "7C CHW SUPPLY  pd:+1", 0.042, (0, -0.322, 0.110), M["chev_cyan"], parent=root)

    return root


# ---------------------------------------------------------------- Variant 2: hot_water_60c_recovery_pulse
def build_hot_water_60c_recovery_pulse(x_offset, M):
    """Crimson-red insulated pipe loop with warm glowing amber-red 60 °C heat-recovery pulses."""
    root = std.root("fx_waterflow__hot_water_60c_recovery_pulse", loc=(x_offset, 0, 0))

    # 1. Unistrut floor display stand & pipe supports
    std.rbox("hw_base_plinth", (1.620, 0.640, 0.050), (0, 0, 0.025), mat=M["steel_skid"], parent=root, bev=0.004)
    for sx in (-0.580, 0.580):
        std.rbox(f"hw_post_{sx:+.2f}", (0.042, 0.042, 1.250), (sx, 0.140, 0.650), mat=M["galv"], parent=root, bev=0.002)
        std.rbox(f"hw_arm_lo_{sx:+.2f}", (0.042, 0.240, 0.042), (sx, 0.020, 0.340), mat=M["galv"], parent=root, bev=0.002)
        std.rbox(f"hw_arm_hi_{sx:+.2f}", (0.042, 0.240, 0.042), (sx, 0.020, 1.120), mat=M["galv"], parent=root, bev=0.002)

    # 2. Routed serpentine hot-water recovery loop
    pts = [
        (-0.720, -0.050, 0.400),
        (0.680, -0.050, 0.400),
        (0.680, -0.050, 1.180),
        (-0.680, -0.050, 1.180),
        (-0.680, 0.180, 1.180),
        (0.720, 0.180, 1.180),
    ]
    core_ob, path, total_l = sweep_flow_pipe("hw_60c_flow_core", pts, 0.040, M["hw_supply"], parent=root, u0=0.0, bend_r=0.15)
    build_chevron_sleeve_mesh("hw_60c_chevrons", path, 0.044, M["chev_amber"], parent=root, direction=1, spacing=0.22)
    sweep_cutaway_jacket("hw_60c_jacket_cutaway", pts, 0.046, 0.062, M["jacket_red"], M["cut_amber"],
                         parent=root, u0=0.0, bend_r=0.15, cut_u_min=0.25, cut_u_max=3.45)

    # 3. Inline flowmeter & ball valve on upper rear stretch
    add_inline_flow_hardware(root, "hw_60c", (-0.220, 0.180, 1.180), (0.250, 0.180, 1.180), "hot", M)

    # 4. Flanges & MEP Port Empties
    cyl_axis("hw_inlet_flange", 0.082, 0.026, (-0.720, -0.050, 0.400), M["brass"], root, axis="X", verts=24)
    cyl_axis("hw_outlet_flange", 0.082, 0.026, (0.720, 0.180, 1.180), M["brass"], root, axis="X", verts=24)

    p_in = bpy.data.objects.new("PORT_hw_supply_1", None)
    p_in.empty_display_type = "SINGLE_ARROW"
    p_in.empty_display_size = 0.18
    p_in.location = (-0.720, -0.050, 0.400)
    p_in.rotation_euler = (0, math.pi / 2, 0)
    bpy.context.scene.collection.objects.link(p_in)
    p_in.parent = root

    p_out = bpy.data.objects.new("PORT_hw_supply_2", None)
    p_out.empty_display_type = "SINGLE_ARROW"
    p_out.empty_display_size = 0.18
    p_out.location = (0.720, 0.180, 1.180)
    p_out.rotation_euler = (0, -math.pi / 2, 0)
    bpy.context.scene.collection.objects.link(p_out)
    p_out.parent = root

    # 5. Legend / Temperature Badge on front plinth ("60C HW RECOVERY")
    std.rbox("hw_badge_plate", (0.560, 0.020, 0.110), (0, -0.310, 0.110), mat=M["steel_skid"], parent=root, bev=0.003)
    std.text_plate("hw_badge_txt", "60C HW RECOVERY  pk:R", 0.042, (0, -0.322, 0.110), M["chev_amber"], parent=root)

    return root


# ---------------------------------------------------------------- Variant 3: dual_header_counterflow_manifold
def build_dual_header_counterflow_manifold(x_offset, M):
    """Paired supply & return manifold demonstrating simultaneous bidirectional flow pulses and AOV outputs."""
    root = std.root("fx_waterflow__dual_header_counterflow_manifold", loc=(x_offset, 0, 0))

    # 1. Heavy-duty skid frame & Unistrut trapeze gantry (2050 x 800 x 1600 mm)
    std.rbox("mani_skid_base", (2.040, 0.780, 0.060), (0, 0, 0.030), mat=M["steel_skid"], parent=root, bev=0.004)
    for sx in (-0.880, 0.0, 0.880):
        std.rbox(f"mani_col_{sx:+.2f}", (0.048, 0.048, 1.500), (sx, 0.240, 0.790), mat=M["galv"], parent=root, bev=0.002)
    for hz in (0.350, 0.680, 1.050, 1.380):
        std.rbox(f"mani_strut_{hz:.2f}", (1.840, 0.042, 0.042), (0, 0.200, hz), mat=M["galv"], parent=root, bev=0.002)

    # 2. Four Horizontal Headers demonstrating all 4 flow states:
    #    - Z=0.35m: CHW Supply 7 °C (pd = +1, -> +X)
    #    - Z=0.68m: CHW Return 12 °C (pd = -1, <- -X)
    #    - Z=1.05m: HW Supply 60 °C (pd = +1, -> +X)
    #    - Z=1.38m: HW Return 45 °C (pd = -1, <- -X)
    headers = [
        ("chw_sup_hdr", 0.350, -0.060, M["chw_supply"], M["chev_cyan"], M["jacket_blue"], M["cut_cyan"], 1),
        ("chw_ret_hdr", 0.680,  0.040, M["chw_return"], M["chev_ice"],  M["jacket_blue"], M["cut_cyan"], -1),
        ("hw_sup_hdr",  1.050, -0.060, M["hw_supply"],  M["chev_amber"], M["jacket_red"], M["cut_amber"], 1),
        ("hw_ret_hdr",  1.380,  0.040, M["hw_return"],  M["chev_red"],   M["jacket_red"], M["cut_amber"], -1),
    ]
    for h_name, hz, hy, m_flow, m_chev, m_jkt, m_cut, dir_sign in headers:
        pts_h = [(-0.920, hy, hz), (0.920, hy, hz)]
        _, path_h, _ = sweep_flow_pipe(f"{h_name}_core", pts_h, 0.044, m_flow, parent=root, u0=0.0, bend_r=0.05)
        build_chevron_sleeve_mesh(f"{h_name}_chev", path_h, 0.048, m_chev, parent=root, direction=dir_sign, spacing=0.20)
        sweep_cutaway_jacket(f"{h_name}_jacket", pts_h, 0.050, 0.066, m_jkt, m_cut,
                             parent=root, u0=0.0, bend_r=0.05, cut_u_min=0.25, cut_u_max=1.55)
        # End flanges
        for fx in (-0.920, 0.920):
            cyl_axis(f"{h_name}_flg_{fx:+.2f}", 0.088, 0.026, (fx, hy, hz), M["stainless"], root, axis="X", verts=24)

    # 3. Vertical Counterflow Riser Branches connecting headers to top/bottom zone drop ports
    riser_specs = [
        ("riser_chw_s", -0.520, -0.060, 0.350, 1.540, M["chw_supply"], M["chev_cyan"], 1),
        ("riser_chw_r", -0.180,  0.040, 0.680, 1.540, M["chw_return"], M["chev_ice"], -1),
        ("riser_hw_s",   0.180, -0.060, 1.050, 1.540, M["hw_supply"],  M["chev_amber"], 1),
        ("riser_hw_r",   0.520,  0.040, 1.380, 1.540, M["hw_return"],  M["chev_red"], -1),
    ]
    for r_name, rx, ry, rz0, rz1, m_flow, m_chev, dir_sign in riser_specs:
        pts_r = [(rx, ry, rz0), (rx, ry, rz1)]
        _, path_r, _ = sweep_flow_pipe(f"{r_name}_core", pts_r, 0.028, m_flow, parent=root, u0=1.2, bend_r=0.04)
        build_chevron_sleeve_mesh(f"{r_name}_chev", path_r, 0.031, m_chev, parent=root, direction=dir_sign, spacing=0.16)
        cyl_axis(f"{r_name}_tee_collar", 0.056, 0.090, (rx, ry, rz0 + 0.045), M["brass"], root, axis="Z", verts=18)
        cyl_axis(f"{r_name}_top_flange", 0.060, 0.022, (rx, ry, rz1), M["stainless"], root, axis="Z", verts=20)

    # 4. AOV Calibration Diagnostic Panel mounted on front-bottom of manifold skid (pu / pk / pd / fx visual legend)
    std.rbox("aov_panel_board", (1.280, 0.024, 0.140), (0, -0.360, 0.120), mat=M["steel_skid"], parent=root, bev=0.003)
    # Three luminous AOV channel spheres/pills (pk: R=hot, G=gas, B=cold)
    cyl_axis("aov_pk_hot_r", 0.028, 0.024, (-0.480, -0.375, 0.120), M["aov_r"], root, axis="Y", verts=18)
    cyl_axis("aov_pk_gas_g", 0.028, 0.024, (-0.380, -0.375, 0.120), M["aov_g"], root, axis="Y", verts=18)
    cyl_axis("aov_pk_cold_b", 0.028, 0.024, (-0.280, -0.375, 0.120), M["aov_b"], root, axis="Y", verts=18)
    std.text_plate("aov_panel_txt", "AOVs: pu(m) pk(RGB) pd(+1/-1)", 0.040, (0.180, -0.375, 0.120), M["chev_cyan"], parent=root)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building fx_waterflow (3 variants)...")
    r_chw = build_chilled_water_7c_supply_pulse(0.0, M)
    r_hw = build_hot_water_60c_recovery_pulse(2.2, M)
    r_mani = build_dual_header_counterflow_manifold(4.6, M)
    roots = [r_chw, r_hw, r_mani]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total fx_waterflow tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("fx_waterflow", roots, here=HERE,
                    proof_views=((-32, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.18)
    elapsed = time.time() - t0
    print(f"FINISHED fx_waterflow: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
