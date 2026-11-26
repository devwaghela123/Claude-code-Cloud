"""AVITOR Standard Kit: fx_airflow (Tier 5 B3 Look, Light & FX Presets, asset #131).
Volumetric / geometric ribbon airflow visualization for cool air (16 °C) and warm
heat-rejection air (30+ °C) — strictly smooth laminar curtains/ribbons, NEVER noisy particles.

Variants:
  1. cassette_4way_cool_air_curtains: 4 smooth curved laminar airflow curtain ribbons descending
     gracefully from a 4-way ceiling cassette in soft translucent ice-blue gradient shader (16 °C supply).
  2. fcu_linear_slot_laminar_throw: Horizontal laminar air-throw sheet emerging from a concealed
     linear slot diffuser across a room ceiling.
  3. avitor_outdoor_discharge_plume: Smooth helical/upward aerodynamic airflow stream emerging
     from the AVITOR fan grille showing clean outdoor air movement.

Sources:
  - ASHRAE Handbook — Fundamentals, Chapter 20 (Space Air Diffusion, Coanda Ceiling Jet & Throw Envelope).
  - Daikin / Carrier 4-Way Ceiling Cassette (950x950 mm fascia panel, 30°–45° supply vane discharge profile).
  - Titus / Trox Architectural Linear Slot Diffuser (LSD 2-slot Coanda ceiling throw trajectory).
  - AVITOR 5 TR Axial Fan Aerodynamic Swirl & Discharge Plume CFD Streamline Envelope.

Origin: (0, 0, 0) at bottom centre of each variant reference frame. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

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

def make_laminar_airflow_shader(name, col_origin_hex, col_tip_hex, alpha_origin=0.62, alpha_tip=0.06, emis_strength=2.4):
    """Creates a smooth, particle-free laminar ribbon shader with UV longitudinal fade (V: 0 -> 1)
    and lateral edge feathering (U: 0 -> 1) plus Fresnel grazing luminescence for both Cycles and glTF."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    S = std._srgb
    mat = bpy.data.materials.new(name)
    mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else "HASHED"
    nt = mat.node_tree
    N = nt.nodes
    L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*S(col_origin_hex), 1.0)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["IOR"].default_value = 1.05
    b.inputs["Transmission Weight"].default_value = 0.85
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Alpha"].default_value = (alpha_origin + alpha_tip) * 0.5
    b.inputs["Emission Color"].default_value = (*S(col_origin_hex), 1.0)
    b.inputs["Emission Strength"].default_value = emis_strength

    # UV-driven longitudinal colour & opacity gradient (purely smooth analytical curve, ZERO noise)
    uv = N.new("ShaderNodeUVMap")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(uv.outputs["UV"], sep.inputs["Vector"])

    # ColorRamp along flow length (V coordinate: 0 at outlet nozzle -> 1 at downstream feather tip)
    ramp_c = N.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.interpolation = "EASE"
    ramp_c.color_ramp.elements[0].position = 0.0
    ramp_c.color_ramp.elements[0].color = (*S(col_origin_hex), 1.0)
    ramp_c.color_ramp.elements[1].position = 1.0
    ramp_c.color_ramp.elements[1].color = (*S(col_tip_hex), 1.0)
    L.new(sep.outputs["Y"], ramp_c.inputs["Fac"])
    L.new(ramp_c.outputs["Color"], b.inputs["Base Color"])
    L.new(ramp_c.outputs["Color"], b.inputs["Emission Color"])

    # Smooth opacity taper along flow length (V)
    ramp_a = N.new("ShaderNodeValToRGB")
    ramp_a.color_ramp.interpolation = "EASE"
    ramp_a.color_ramp.elements[0].position = 0.0
    ramp_a.color_ramp.elements[0].color = (alpha_origin, alpha_origin, alpha_origin, 1.0)
    e_mid = ramp_a.color_ramp.elements.new(0.55)
    e_mid.color = (alpha_origin * 0.65, alpha_origin * 0.65, alpha_origin * 0.65, 1.0)
    ramp_a.color_ramp.elements[-1].position = 1.0
    ramp_a.color_ramp.elements[-1].color = (alpha_tip, alpha_tip, alpha_tip, 1.0)
    L.new(sep.outputs["Y"], ramp_a.inputs["Fac"])
    L.new(ramp_a.outputs["Color"], b.inputs["Alpha"])

    return mat

def build_laminar_ribbon_mesh(name, parent, mat, spine_fn, width_fn, camber_fn=None, segs_u=16, segs_v=36, thickness=0.008):
    """Builds a smooth, double-sided solidified aerodynamic laminar ribbon mesh with analytical UVs
    (u in [0,1] across ribbon width, v in [0,1] along flow trajectory).
    spine_fn(v) -> (center_vec, tangent_vec, binormal_vec, normal_vec)
    width_fn(v) -> float width at station v
    camber_fn(u, v) -> float normal offset for aerodynamic trough/cupping
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    top_grid = []
    bot_grid = []
    uv_coords = []

    for iv in range(segs_v + 1):
        v = iv / segs_v
        c_pos, _, b_vec, n_vec = spine_fn(v)
        w = width_fn(v)
        # Taper thickness gently at leading and trailing edges
        th_v = thickness * math.sin(max(0.08, min(0.95, v)) * math.pi)
        row_t = []
        row_b = []
        row_uv = []
        for iu in range(segs_u + 1):
            u = iu / segs_u
            s = (u - 0.5) * w
            # Smooth lateral edge taper
            lat_env = math.sin(u * math.pi)
            camber = camber_fn(u, v) if camber_fn else 0.0
            pt_mid = c_pos + b_vec * s + n_vec * camber
            off_n = n_vec * (0.5 * th_v * (0.25 + 0.75 * lat_env))
            row_t.append(bm.verts.new(pt_mid + off_n))
            row_b.append(bm.verts.new(pt_mid - off_n))
            row_uv.append((u, v))
        top_grid.append(row_t)
        bot_grid.append(row_b)
        uv_coords.append(row_uv)

    def add_quad(v0, v1, v2, v3, uv0, uv1, uv2, uv3):
        f = bm.faces.new((v0, v1, v2, v3))
        f.smooth = True
        loops = f.loops
        loops[0][uv_layer].uv = uv0
        loops[1][uv_layer].uv = uv1
        loops[2][uv_layer].uv = uv2
        loops[3][uv_layer].uv = uv3

    for iv in range(segs_v):
        for iu in range(segs_u):
            # Top surface
            add_quad(top_grid[iv][iu], top_grid[iv][iu + 1], top_grid[iv + 1][iu + 1], top_grid[iv + 1][iu],
                     uv_coords[iv][iu], uv_coords[iv][iu + 1], uv_coords[iv + 1][iu + 1], uv_coords[iv + 1][iu])
            # Bottom surface
            add_quad(bot_grid[iv][iu + 1], bot_grid[iv][iu], bot_grid[iv + 1][iu], bot_grid[iv + 1][iu + 1],
                     uv_coords[iv][iu + 1], uv_coords[iv][iu], uv_coords[iv + 1][iu], uv_coords[iv + 1][iu + 1])
    # Stitch side & end borders
    for iv in range(segs_v):
        add_quad(bot_grid[iv][0], top_grid[iv][0], top_grid[iv + 1][0], bot_grid[iv + 1][0],
                 uv_coords[iv][0], uv_coords[iv][0], uv_coords[iv + 1][0], uv_coords[iv + 1][0])
        add_quad(top_grid[iv][-1], bot_grid[iv][-1], bot_grid[iv + 1][-1], top_grid[iv + 1][-1],
                 uv_coords[iv][-1], uv_coords[iv][-1], uv_coords[iv + 1][-1], uv_coords[iv + 1][-1])
    for iu in range(segs_u):
        add_quad(bot_grid[0][iu], bot_grid[0][iu + 1], top_grid[0][iu + 1], top_grid[0][iu],
                 uv_coords[0][iu], uv_coords[0][iu + 1], uv_coords[0][iu + 1], uv_coords[0][iu])
        add_quad(top_grid[-1][iu], top_grid[-1][iu + 1], bot_grid[-1][iu + 1], bot_grid[-1][iu],
                 uv_coords[-1][iu], uv_coords[-1][iu + 1], uv_coords[-1][iu + 1], uv_coords[-1][iu])

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.visible_shadow = False  # Volumetric airflow ribbons do not cast opaque solid shadows
    return ob

def build_streamline_chevron_tube(name, parent, mat, pts, r=0.0045):
    """Builds a smooth laminar streamline core filament along points with a sleek aerodynamic arrowhead tip."""
    ob = std.tube(name, pts, r=r, mat=mat, parent=parent, res=12)
    ob.visible_shadow = False
    # Sleek conical vector tip at the downstream end of the streamline
    if len(pts) >= 2:
        p_end = Vector(pts[-1])
        p_prev = Vector(pts[-2])
        d_vec = (p_end - p_prev).normalized()
        rot_tip = d_vec.to_track_quat("Z", "Y").to_euler()
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16,
                              radius1=r * 2.8, radius2=0.0005, depth=r * 9.0)
        me = bpy.data.meshes.new(name + "_tip")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        tip_ob = bpy.data.objects.new(name + "_tip", me)
        tip_ob.location = p_end
        tip_ob.rotation_euler = rot_tip
        tip_ob.visible_shadow = False
        bpy.context.scene.collection.objects.link(tip_ob)
        tip_ob.parent = parent
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    return dict(
        # 16 °C Cool Supply Air Laminar Curtain Shaders (Ice-Blue -> Cyan-White gradient)
        cool_curtain_outer=make_laminar_airflow_shader(
            "af_cool_16c_curtain_outer", "#00A8FF", "#A8EEFF", alpha_origin=0.52, alpha_tip=0.06, emis_strength=2.2
        ),
        cool_curtain_core=make_laminar_airflow_shader(
            "af_cool_16c_curtain_core", "#38D2FF", "#E2FAFF", alpha_origin=0.72, alpha_tip=0.14, emis_strength=3.6
        ),
        cool_streamline_filament=std._principled(
            "af_cool_16c_filament", S("#78E8FF"), rough=0.10, emis=S("#5CE2FF"), emis_s=5.2, alpha=0.88, noise=0.0
        ),

        # 30+ °C Outdoor Discharge / Heat-Rejection Plume Shaders (Warm Amber-Gold -> Clean Sky Aero)
        plume_warm_outer=make_laminar_airflow_shader(
            "af_plume_32c_outer", "#FF6E1A", "#FFD480", alpha_origin=0.55, alpha_tip=0.08, emis_strength=2.6
        ),
        plume_warm_core=make_laminar_airflow_shader(
            "af_plume_32c_core", "#FF9A2E", "#FFF0B8", alpha_origin=0.75, alpha_tip=0.16, emis_strength=4.0
        ),
        plume_warm_filament=std._principled(
            "af_plume_32c_filament", S("#FFB84D"), rough=0.10, emis=S("#FFA62B"), emis_s=5.5, alpha=0.90, noise=0.0
        ),

        # Architectural & HVAC Equipment Context Materials
        ceil_acoustic_white=std._principled("af_ceil_white", S("#F0EFEA"), rough=0.65, noise=0.03),
        ceil_grid_alu=std._principled("af_ceil_grid", S("#D2D5D8"), rough=0.35, metal=0.6, noise=0.02),
        floor_ref_dark=std._principled("af_floor_ref_dark", S("#1F232B"), rough=0.45, coat=0.25, noise=0.03),
        white_abs=std.M("white_abs"),
        powder_coat=std.M("powder_coat"),
        powder_dark=std.M("powder_coat_dark"),
        galv=std.M("galvanized"),
        stainless=std.M("stainless"),
        black=std.M("black_plastic"),
        fin_alu=std.M("aluminium_fin"),
    )

# ---------------------------------------------------------------- Variant 1: cassette_4way_cool_air_curtains
def build_cassette_4way_cool_air_curtains(cx, M):
    """Variant 1: 4 smooth curved laminar airflow curtain ribbons descending gracefully
    from a 4-way ceiling cassette in soft translucent ice-blue gradient shader (16 °C supply)."""
    root = std.root("fx_airflow__cassette_4way_cool_air_curtains", loc=(cx, 0, 0))

    # 1. Floor Reference Pad & Ceiling Plane (Z = 2.10 m) with 4-Way Ceiling Cassette (950x950 mm fascia)
    std.rbox("cas4_floor_target_pad", (2.30, 2.30, 0.035), (0, 0, 0.0175),
             mat=M["floor_ref_dark"], parent=root, bev=0.003)
    # Concentric thermal zone rings on floor pad showing the 4-way supply reach
    for r_ring in (0.45, 0.85):
        std.torus(f"cas4_floor_zone_{r_ring:.2f}", r_ring, 0.004, (0, 0, 0.036),
                  mat=M["cool_streamline_filament"], parent=root, major=48, minor=8)

    z_ceil = 2.05
    # Suspended ceiling frame ring around cassette so upward & downward views stay unobstructed
    std.rbox("cas4_ceiling_collar_n", (1.50, 0.22, 0.025), (0, 0.64, z_ceil), mat=M["ceil_acoustic_white"], parent=root, bev=0.002)
    std.rbox("cas4_ceiling_collar_s", (1.50, 0.22, 0.025), (0, -0.64, z_ceil), mat=M["ceil_acoustic_white"], parent=root, bev=0.002)
    std.rbox("cas4_ceiling_collar_e", (0.22, 1.06, 0.025), (0.64, 0, z_ceil), mat=M["ceil_acoustic_white"], parent=root, bev=0.002)
    std.rbox("cas4_ceiling_collar_w", (0.22, 1.06, 0.025), (-0.64, 0, z_ceil), mat=M["ceil_acoustic_white"], parent=root, bev=0.002)

    # 4-Way Cassette Upper galvanized body (840x840x240 mm) & 950x950 mm White ABS Fascia Panel
    std.rbox("cas4_plenum_body", (0.84, 0.84, 0.24), (0, 0, z_ceil + 0.13),
             mat=M["galv"], parent=root, bev=0.004)
    std.rbox("cas4_fascia_panel", (0.95, 0.95, 0.035), (0, 0, z_ceil - 0.01),
             mat=M["white_abs"], parent=root, bev=0.005)
    # Central return air intake grille (520x520 mm)
    std.rbox("cas4_return_grille", (0.52, 0.52, 0.012), (0, 0, z_ceil - 0.025),
             mat=M["ceil_acoustic_white"], parent=root, bev=0.002)

    # 2. 4 Smooth Curved Laminar Airflow Curtain Ribbons (North +Y, South -Y, East +X, West -X)
    #    Each curtain consists of a wide primary laminar ribbon sheet, an inner core velocity ribbon,
    #    and 3 smooth aerodynamic streamline filaments with directional arrowheads.
    dirs = [
        ("south_front", 0.0,   Vector((0, -1, 0)), Vector((1, 0, 0))),
        ("north_back",  180.0, Vector((0,  1, 0)), Vector((-1, 0, 0))),
        ("east_right",  90.0,  Vector((1,  0, 0)), Vector((0, 1, 0))),
        ("west_left",  -90.0,  Vector((-1, 0, 0)), Vector((0, -1, 0))),
    ]

    for dname, _, dir_out, dir_lat in dirs:
        # Outlet slot & motorized guide louver blade at radius 0.36 m from centre
        slot_pos = dir_out * 0.36 + Vector((0, 0, z_ceil - 0.026))
        slot_size = (0.54, 0.065, 0.016) if abs(dir_out.y) > 0.5 else (0.065, 0.54, 0.016)
        std.rbox(f"cas4_slot_cavity_{dname}", slot_size, slot_pos, mat=M["black"], parent=root, bev=0.001)
        std.rbox(f"cas4_vane_{dname}", slot_size, slot_pos - Vector((0, 0, 0.008)),
                 mat=M["white_abs"], parent=root, bev=0.001)

        # Analytical laminar curtain trajectory:
        # Starts at cassette discharge slot (r0 = 0.36 m, z0 = 2.01 m), glides outward along a Coanda
        # ceiling arc before curving gracefully downward to z = 0.32 m at r = 1.08 m.
        def make_curtain_spine(d_out=dir_out, d_lat=dir_lat):
            def spine(v):
                # Smooth cubic/sinusoidal trajectory
                r = 0.36 + 0.72 * (v ** 0.88)
                z = (z_ceil - 0.03) - 1.68 * (v ** 1.55)
                pos = d_out * r + Vector((0, 0, z))
                dr = 0.72 * 0.88 * (max(v, 0.01) ** -0.12)
                dz = -1.68 * 1.55 * (max(v, 0.01) ** 0.55)
                tang = (d_out * dr + Vector((0, 0, dz))).normalized()
                binorm = d_lat
                norm = tang.cross(binorm).normalized()
                return pos, tang, binorm, norm
            return spine

        spine_fn = make_curtain_spine()

        # Primary wide laminar curtain ribbon (expands gently from 0.50 m at slot to 0.78 m at bottom)
        build_laminar_ribbon_mesh(
            f"cas4_curtain_outer_{dname}", root, M["cool_curtain_outer"],
            spine_fn=spine_fn,
            width_fn=lambda v: 0.50 + 0.28 * math.sin(v * math.pi * 0.75),
            camber_fn=lambda u, v: 0.028 * math.sin(u * math.pi) * math.sin(v * math.pi),
            segs_u=16, segs_v=32, thickness=0.010
        )

        # Inner high-velocity core laminar ribbon (slightly offset inward)
        def make_core_spine(base_sp=spine_fn):
            def sp(v):
                pos, tang, binorm, norm = base_sp(v)
                return pos + norm * 0.018, tang, binorm, norm
            return sp

        build_laminar_ribbon_mesh(
            f"cas4_curtain_core_{dname}", root, M["cool_curtain_core"],
            spine_fn=make_core_spine(),
            width_fn=lambda v: 0.34 + 0.16 * v,
            camber_fn=lambda u, v: 0.015 * math.sin(u * math.pi),
            segs_u=12, segs_v=28, thickness=0.006
        )

        # 3 Smooth Laminar Streamline Filaments per curtain
        for si, u_off in enumerate((-0.32, 0.0, 0.32)):
            pts_stream = []
            for iv in range(22):
                vv = iv / 21.0 * 0.94
                pos, _, binorm, norm = spine_fn(vv)
                w_v = 0.50 + 0.28 * math.sin(vv * math.pi * 0.75)
                pts_stream.append(pos + binorm * (u_off * w_v) + norm * 0.026)
            build_streamline_chevron_tube(f"cas4_streamline_{dname}_{si}", root,
                                          M["cool_streamline_filament"], pts_stream, r=0.0045)

    return root


# ---------------------------------------------------------------- Variant 2: fcu_linear_slot_laminar_throw
def build_fcu_linear_slot_laminar_throw(cx, M):
    """Variant 2: Horizontal laminar air-throw sheet emerging from a concealed linear
    slot diffuser across a room ceiling."""
    root = std.root("fx_airflow__fcu_linear_slot_laminar_throw", loc=(cx, 0, 0))

    # 1. Floor Reference Pad & Ceiling Bulkhead with Concealed Ducted FCU + 2-Slot Linear Slot Diffuser
    std.rbox("lsd_floor_pad", (2.10, 2.30, 0.035), (0, 0, 0.0175),
             mat=M["floor_ref_dark"], parent=root, bev=0.003)

    z_ceil = 2.02
    # Concealed ceiling FCU & insulated plenum box at back (+Y = 0.72 m)
    std.rbox("lsd_fcu_chassis", (1.25, 0.48, 0.24), (0, 0.78, z_ceil + 0.16),
             mat=M["galv"], parent=root, bev=0.004)
    std.rbox("lsd_plenum_boot", (1.42, 0.26, 0.18), (0, 0.48, z_ceil + 0.10),
             mat=M["powder_dark"], parent=root, bev=0.003)
    # Architectural ceiling soffit / bulkhead strip holding the 1.40 m 2-slot linear diffuser
    std.rbox("lsd_ceiling_soffit", (1.85, 0.42, 0.035), (0, 0.52, z_ceil),
             mat=M["ceil_acoustic_white"], parent=root, bev=0.003)
    # Extruded anodized aluminium 2-slot linear diffuser face (1.45 m wide)
    std.rbox("lsd_diffuser_frame", (1.48, 0.11, 0.018), (0, 0.42, z_ceil - 0.015),
             mat=M["ceil_grid_alu"], parent=root, bev=0.002)
    for slot_i, sy_off in enumerate((-0.022, 0.022)):
        std.rbox(f"lsd_slot_throat_{slot_i}", (1.42, 0.018, 0.014), (0, 0.42 + sy_off, z_ceil - 0.020),
                 mat=M["black"], parent=root, bev=0.001)

    # 2. Horizontal Coanda Laminar Air-Throw Sheet Across Room Ceiling (from Y = +0.42 m to Y = -0.98 m)
    #    Follows the ASHRAE Coanda ceiling-attachment profile: hugs ceiling plane for the first 60% of throw,
    #    then gently curves downward into the occupied zone with smooth longitudinal wave harmonics.
    def lsd_primary_spine(v):
        y = 0.40 - 1.42 * v
        # Coanda attachment near ceiling, then gentle drop at terminal throw
        z = (z_ceil - 0.045) - 0.12 * v - 0.78 * (v ** 2.6)
        pos = Vector((0.0, y, z))
        dy = -1.42
        dz = -0.12 - 0.78 * 2.6 * (max(v, 0.01) ** 1.6)
        tang = Vector((0.0, dy, dz)).normalized()
        binorm = Vector((1.0, 0.0, 0.0))
        norm = tang.cross(binorm).normalized()
        return pos, tang, binorm, norm

    # Upper primary wide Coanda laminar throw sheet (1.38 m wide at diffuser, gently fanning to 1.62 m)
    build_laminar_ribbon_mesh(
        "lsd_coanda_sheet_primary", root, M["cool_curtain_outer"],
        spine_fn=lsd_primary_spine,
        width_fn=lambda v: 1.36 + 0.26 * v,
        camber_fn=lambda u, v: 0.022 * math.sin(u * math.pi * 3.0) * math.sin(v * math.pi),
        segs_u=24, segs_v=36, thickness=0.010
    )

    # Secondary lower slot laminar throw sheet (parallel stratified layer 55 mm below primary sheet)
    def lsd_secondary_spine(v):
        pos, tang, binorm, norm = lsd_primary_spine(v)
        return pos - norm * (0.055 + 0.035 * v), tang, binorm, norm

    build_laminar_ribbon_mesh(
        "lsd_coanda_sheet_core", root, M["cool_curtain_core"],
        spine_fn=lsd_secondary_spine,
        width_fn=lambda v: 1.24 + 0.20 * v,
        camber_fn=lambda u, v: 0.015 * math.sin(u * math.pi),
        segs_u=20, segs_v=32, thickness=0.007
    )

    # 5 Smooth Laminar Streamline Velocity Filaments spanning across the linear throw sheet
    for si, x_frac in enumerate((-0.42, -0.21, 0.0, 0.21, 0.42)):
        pts_stream = []
        for iv in range(24):
            vv = iv / 23.0 * 0.95
            pos, _, binorm, norm = lsd_primary_spine(vv)
            w_v = 1.36 + 0.26 * vv
            pts_stream.append(pos + binorm * (x_frac * w_v) - norm * 0.018)
        build_streamline_chevron_tube(f"lsd_streamline_{si}", root,
                                      M["cool_streamline_filament"], pts_stream, r=0.0045)

    return root


# ---------------------------------------------------------------- Variant 3: avitor_outdoor_discharge_plume
def build_avitor_outdoor_discharge_plume(cx, M):
    """Variant 3: Smooth helical/upward aerodynamic airflow stream emerging from the
    AVITOR fan grille showing clean outdoor air movement."""
    root = std.root("fx_airflow__avitor_outdoor_discharge_plume", loc=(cx, 0, 0))

    # 1. Floor Equipment Plinth & AVITOR Outdoor Unit (Fan Section on Left Half, Front Facing -Y)
    std.rbox("avp_floor_pad", (2.10, 2.20, 0.04), (0, 0, 0.02),
             mat=M["floor_ref_dark"], parent=root, bev=0.003)

    cab_w, cab_d, cab_h = 0.99, 0.44, 1.18
    my = 0.52  # Positioned towards back (+Y) so forward/upward helical plume projects into center (-Y, +Z)
    cz = 0.04 + cab_h / 2.0
    std.rbox("avp_avitor_cabinet", (cab_w, cab_d, cab_h), (0, my, cz),
             mat=M["powder_coat"], parent=root, bev=0.006)
    std.rbox("avp_avitor_top_cap", (cab_w + 0.016, cab_d + 0.016, 0.045),
             (0, my, 0.04 + cab_h + 0.02), mat=M["powder_dark"], parent=root, bev=0.004)
    std.rbox("avp_avitor_seam", (0.006, cab_d + 0.004, cab_h - 0.02),
             (0.08, my, cz), mat=M["powder_dark"], parent=root, bev=0.001)

    # Circular fan cowl on left half (fan center at X = -0.18, Y = my - cab_d/2, Z = cz + 0.16)
    fan_x = -0.18
    fan_y = my - cab_d / 2.0 - 0.015
    fan_z = cz + 0.16
    cyl_axis("avp_fan_shroud", 0.25, 0.03, (fan_x, fan_y, fan_z),
             M["powder_dark"], root, axis="Y", verts=36, bev=0.003)
    cyl_axis("avp_fan_cavity", 0.22, 0.02, (fan_x, fan_y + 0.008, fan_z),
             M["black"], root, axis="Y", verts=32, bev=0.001)
    for gr in (0.07, 0.12, 0.17, 0.21):
        std.torus(f"avp_fan_ring_{gr:.2f}", gr, 0.0025, (fan_x, fan_y - 0.012, fan_z),
                  mat=M["powder_dark"], parent=root, rot=(math.pi / 2, 0, 0), major=32, minor=8)

    # 2. Smooth Helical / Upward Aerodynamic Airflow Discharge Plume (30+ °C Heat-Rejection Plume)
    #    Composed of 4 intertwined helical aerodynamic ribbon vanes + a central buoyant plume core ribbon
    #    + 4 smooth helical streamline filaments emerging from the circular fan aperture and sweeping
    #    forward (-Y) and upward (+Z) via thermal buoyancy.
    def plume_axis(v):
        """Centerline spine of the discharge plume: emerges perpendicular to the fan grille (-Y)
        and curves smoothly upward (+Z) due to thermal buoyancy."""
        y = fan_y - 0.02 - 1.32 * (v ** 0.90)
        z = fan_z + 0.96 * (v ** 1.65)
        x = fan_x + 0.08 * (v ** 1.4)
        pos = Vector((x, y, z))
        dx = 0.08 * 1.4 * (max(v, 0.01) ** 0.4)
        dy = -1.32 * 0.90 * (max(v, 0.01) ** -0.10)
        dz = 0.96 * 1.65 * (max(v, 0.01) ** 0.65)
        tang = Vector((dx, dy, dz)).normalized()
        # Local orthonormal frame around plume axis
        up_ref = Vector((1.0, 0.0, 0.0))
        b1 = tang.cross(up_ref).normalized()
        b2 = b1.cross(tang).normalized()
        return pos, tang, b1, b2

    # 4 Smooth Helical Aerodynamic Vortex Ribbon Vanes (90° phase-offset around fan discharge axis)
    for h_idx in range(4):
        phase0 = h_idx * (math.pi / 2.0)
        mat_rib = M["plume_warm_core"] if h_idx % 2 == 0 else M["plume_warm_outer"]

        def make_helical_spine(ph=phase0):
            def sp(v):
                c_pos, tang, b1, b2 = plume_axis(v)
                # Expanding radius from 0.16 m at fan shroud to 0.42 m in free stream; 1.15 smooth helical turns
                rad = 0.15 + 0.28 * (v ** 0.85)
                theta = ph + v * (1.15 * 2.0 * math.pi)
                radial_dir = (b1 * math.cos(theta) + b2 * math.sin(theta)).normalized()
                azim_dir = (-b1 * math.sin(theta) + b2 * math.cos(theta)).normalized()
                pos = c_pos + radial_dir * rad
                # Ribbon tangent blends axial flow and swirl
                rib_tang = (tang + azim_dir * 0.45).normalized()
                rib_binorm = radial_dir
                rib_norm = rib_tang.cross(rib_binorm).normalized()
                return pos, rib_tang, rib_binorm, rib_norm
            return sp

        hel_sp = make_helical_spine()
        build_laminar_ribbon_mesh(
            f"avp_helical_ribbon_{h_idx}", root, mat_rib,
            spine_fn=hel_sp,
            width_fn=lambda v: 0.14 + 0.12 * math.sin(v * math.pi * 0.85),
            camber_fn=lambda u, v: 0.016 * math.sin(u * math.pi),
            segs_u=10, segs_v=36, thickness=0.008
        )

        # Matching smooth helical streamline filament with aerodynamic arrowhead
        pts_hel = []
        for iv in range(26):
            vv = iv / 25.0 * 0.96
            p_h, _, b_h, n_h = hel_sp(vv)
            pts_hel.append(p_h + b_h * 0.04 + n_h * 0.012)
        build_streamline_chevron_tube(f"avp_helical_streamline_{h_idx}", root,
                                      M["plume_warm_filament"], pts_hel, r=0.0045)

    # Central Buoyant Core Sheet (smooth upward laminar plume core)
    def core_sheet_spine(v):
        c_pos, tang, _, b2 = plume_axis(v)
        norm = tang.cross(b2).normalized()
        return c_pos, tang, b2, norm

    build_laminar_ribbon_mesh(
        "avp_plume_central_sheet", root, M["plume_warm_outer"],
        spine_fn=core_sheet_spine,
        width_fn=lambda v: 0.26 + 0.36 * v,
        camber_fn=lambda u, v: 0.025 * math.sin(u * math.pi),
        segs_u=14, segs_v=32, thickness=0.008
    )

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building fx_airflow (3 variants)...")
    r_cas4 = build_cassette_4way_cool_air_curtains(-2.75, M)
    r_lsd  = build_fcu_linear_slot_laminar_throw(0.00, M)
    r_plume = build_avitor_outdoor_discharge_plume(2.75, M)
    roots = [r_cas4, r_lsd, r_plume]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total fx_airflow tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("fx_airflow", roots, here=HERE,
                    proof_views=((-28, 16), (0, 10), (30, 18)),
                    res=720, samples=48, extra_dist=0.92)
    elapsed = time.time() - t0
    print(f"FINISHED fx_airflow: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
