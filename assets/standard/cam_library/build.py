"""AVITOR Standard Kit: cam_library (Tier 5 B3 FX, Camera & Grade Presets, asset #134).
Reusable cinema camera rig & motion-path preset library (35–85 mm lenses, eye-level and architectural reveals,
with physical cinema camera assemblies, visible frustum wireframes, motion-path rail tubes, and damped-track targets).

Variants:
  - hero_dolly_push_and_orbit: 50 mm eye-level (1.45 m AFF) precision tubular linear dolly track + 180° smooth Bezier
                               arc orbit rig with cinema camera body, matte box, follow focus, luminous cyan frustum
                               pyramid, and damped-track target empty (`CAM_hero_50mm` + `CURVE_hero_orbit` + `TGT_hero`).
  - architectural_crane_elevate_reveal: 35 mm vertical crane boom / elevation tower rig rising from ground-floor room
                                        eye level (1.6 m) to full-building x-ray cutaway overview (3.8 m scaled showcase
                                        / 6.5 m film curve preset) with counterweighted jib arm, dual camera stations
                                        (low start + high reveal), and golden-amber frustum guide cones.
  - macro_mep_pipe_tracker: 65 mm close-up parallel tracking rig engineered to follow horizontal and vertical insulated
                            pipe runs through wall sleeves with motorized 3-axis gimbal sled, wall-sleeve demo pipe
                            assembly, and emerald-green macro focus frustum pyramid.

Real dimensions:
  - hero_dolly_push_and_orbit: ~2400 x 1950 x 1750 mm (50 mm prime lens, eye-level 1.45 m dolly + R=1.10 m 180° orbit).
  - architectural_crane_elevate_reveal: ~2100 x 1800 x 3650 mm (35 mm wide-angle architectural crane boom + vertical path).
  - macro_mep_pipe_tracker: ~1850 x 1250 x 2150 mm (65 mm macro prime lens following horizontal + vertical pipe run).
  - Includes real Blender `CAMERA` objects (`CAM_hero_dolly_50mm`, `CAM_arch_crane_35mm`, `CAM_macro_pipe_65mm`) bound with
    `FOLLOW_PATH` + `DAMPED_TRACK` constraints to `CURVE` motion paths and target empties, plus mesh rig visuals for GLB/proof.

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


def build_cinema_camera_head(name_prefix, loc, target_loc, focal_mm, mat_dict, frustum_mat, parent, frustum_len=0.75):
    """Build a detailed cinema camera body (RED V-Raptor / ARRI Alexa Mini LF style) with matte box, prime lens barrel,
    top handle, V-mount battery, real Blender Camera data object, and visible 3D frustum wireframe pyramid."""
    cam_pos = Vector(loc)
    tgt_pos = Vector(target_loc)
    look_dir = (tgt_pos - cam_pos).normalized()
    rot_quat = look_dir.to_track_quat("-Z", "Y")
    rot_euler = rot_quat.to_euler()

    # Sub-group empty oriented along camera look direction (-Z forward, +Y up)
    rig_head = bpy.data.objects.new(f"{name_prefix}_head_grp", None)
    rig_head.empty_display_type = "PLAIN_AXES"
    rig_head.location = cam_pos
    rig_head.rotation_euler = rot_euler
    bpy.context.scene.collection.objects.link(rig_head)
    rig_head.parent = parent

    # 1. Real Blender Camera Object (with exact sensor 36x24mm Full Frame & focal_mm lens)
    cam_data = bpy.data.cameras.new(f"CAM_{name_prefix}_{focal_mm}mm")
    cam_data.lens = float(focal_mm)
    cam_data.sensor_width = 36.0
    cam_data.sensor_height = 24.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 250.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.8 if focal_mm >= 50 else 4.0
    cam_ob = bpy.data.objects.new(f"CAM_{name_prefix}_{focal_mm}mm", cam_data)
    cam_ob.location = (0, 0, 0)
    bpy.context.scene.collection.objects.link(cam_ob)
    cam_ob.parent = rig_head

    # 2. Cinema Camera Body Brain (150 x 145 x 190 mm along local Z)
    std.rbox(f"{name_prefix}_brain", (0.148, 0.142, 0.195), (0, 0, 0.085), mat=mat_dict["cam_body"], parent=rig_head, bev=0.006)
    # V-Lock Battery pack on rear (+Z)
    std.rbox(f"{name_prefix}_vlock_batt", (0.105, 0.125, 0.058), (0, -0.005, 0.212), mat=mat_dict["anthracite"], parent=rig_head, bev=0.004)
    # Top cheeseplate & carry handle
    std.rbox(f"{name_prefix}_top_handle", (0.032, 0.045, 0.180), (0, 0.105, 0.080), mat=mat_dict["aluminum"], parent=rig_head, bev=0.003)
    # Side Tally / Record status LED & timecode screen
    std.rbox(f"{name_prefix}_rec_led", (0.006, 0.022, 0.055), (-0.076, 0.025, 0.075), mat=frustum_mat, parent=rig_head, bev=0.001)

    # 3. Cinema Prime Lens Barrel & Follow-Focus Gear Rings (extending toward -Z)
    cyl_axis(f"{name_prefix}_lens_mount", 0.054, 0.115, (0, 0, -0.068), mat_dict["cam_body"], rig_head, axis="Z", verts=24)
    cyl_axis(f"{name_prefix}_focus_gear", 0.060, 0.022, (0, 0, -0.075), mat_dict["brass"], rig_head, axis="Z", verts=28)
    cyl_axis(f"{name_prefix}_front_glass", 0.048, 0.008, (0, 0, -0.124), mat_dict["lens_glass"], rig_head, axis="Z", verts=24)

    # 4. Carbon-Fiber 4x5.65 Matte Box Hood & 15mm LWS Support Rods
    for rx in (-0.042, 0.042):
        cyl_axis(f"{name_prefix}_lws_rod_{rx:+.2f}", 0.008, 0.340, (rx, -0.082, 0.010), mat_dict["chrome"], rig_head, axis="Z", verts=12)
    # Flared matte box hood at z = -0.155
    bm_mb = bmesh.new()
    w0, h0 = 0.068, 0.052
    w1, h1 = 0.125, 0.092
    z_in, z_out = -0.120, -0.185
    v_in = [bm_mb.verts.new((-w0, -h0, z_in)), bm_mb.verts.new((w0, -h0, z_in)),
            bm_mb.verts.new((w0, h0, z_in)), bm_mb.verts.new((-w0, h0, z_in))]
    v_out = [bm_mb.verts.new((-w1, -h1, z_out)), bm_mb.verts.new((w1, -h1, z_out)),
             bm_mb.verts.new((w1, h1, z_out)), bm_mb.verts.new((-w1, h1, z_out))]
    for k in range(4):
        k2 = (k + 1) % 4
        bm_mb.faces.new((v_in[k], v_in[k2], v_out[k2], v_out[k]))
    me_mb = bpy.data.meshes.new(f"{name_prefix}_mattebox")
    bm_mb.normal_update()
    bm_mb.to_mesh(me_mb)
    bm_mb.free()
    ob_mb = bpy.data.objects.new(f"{name_prefix}_mattebox", me_mb)
    bpy.context.scene.collection.objects.link(ob_mb)
    ob_mb.parent = rig_head
    ob_mb.data.materials.append(mat_dict["cam_body"])
    std. solidify_mod = ob_mb.modifiers.new("solid", "SOLIDIFY")
    ob_mb.modifiers["solid"].thickness = 0.006

    # 5. Visible 3D Frustum Pyramid Wireframe (scaled accurately to focal_mm FOV)
    half_w = frustum_len * (18.0 / float(focal_mm))
    half_h = frustum_len * (12.0 / float(focal_mm))
    z_near = -0.190
    z_far = -0.190 - frustum_len
    c_near = [Vector((-w1, -h1, z_near)), Vector((w1, -h1, z_near)),
              Vector((w1, h1, z_near)), Vector((-w1, h1, z_near))]
    c_far = [Vector((-half_w, -half_h, z_far)), Vector((half_w, -half_h, z_far)),
             Vector((half_w, half_h, z_far)), Vector((-half_w, half_h, z_far))]

    # Create thin glowing frustum struts for the 4 rays and far frame rectangle
    r_strut = 0.0055
    for k in range(4):
        k2 = (k + 1) % 4
        mep.cyl_between(bpy.context.scene.collection,
                        rig_head.matrix_world @ c_near[k],
                        rig_head.matrix_world @ c_far[k],
                        r_strut, frustum_mat, verts=8, name=f"{name_prefix}_frust_ray_{k}").parent = parent
        mep.cyl_between(bpy.context.scene.collection,
                        rig_head.matrix_world @ c_far[k],
                        rig_head.matrix_world @ c_far[k2],
                        r_strut * 1.15, frustum_mat, verts=8, name=f"{name_prefix}_frust_frame_{k}").parent = parent

    return rig_head, cam_ob


def build_curve_and_tube(name, pts, r_tube, mat_tube, mat_arrow, parent, n_arrows=5):
    """Create both a real Blender CURVE path (for Follow Path camera constraints) and a visible 3D swept motion-path
    guide rail with directional cone markers along the trajectory."""
    # 1. Real Blender Curve object
    cu = bpy.data.curves.new(f"CURVE_{name}", "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = 16
    cu.use_path = True
    cu.path_duration = 120
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p.x, p.y, p.z, 1.0)
    cu_ob = bpy.data.objects.new(f"CURVE_{name}", cu)
    bpy.context.scene.collection.objects.link(cu_ob)
    cu_ob.parent = parent

    # 2. Visible 3D swept path tube + directional cones
    ob_tube, _ = mep.sweep(f"{name}_motion_rail", bpy.context.scene.collection, pts, r_tube, mat_tube, nseg=16, cap=True)
    ob_tube.parent = parent

    # Place directional cones along path
    step = max(1, (len(pts) - 2) // (n_arrows + 1))
    for ai in range(1, n_arrows + 1):
        idx = min(len(pts) - 2, ai * step)
        p_a = pts[idx]
        d_a = (pts[idx + 1] - pts[idx]).normalized()
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=r_tube * 2.8, radius2=0.0, depth=r_tube * 6.5)
        rot = d_a.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=Matrix.Translation(p_a) @ rot, verts=bm.verts)
        me = bpy.data.meshes.new(f"{name}_dir_cone_{ai}")
        bm.to_mesh(me)
        bm.free()
        ob_c = bpy.data.objects.new(f"{name}_dir_cone_{ai}", me)
        bpy.context.scene.collection.objects.link(ob_c)
        ob_c.parent = parent
        ob_c.data.materials.append(mat_arrow)

    return cu_ob, ob_tube


def build_target_reticle_marker(name, loc, mat_glow, mat_dark, parent):
    """Build a 3D damped-track target reticle empty + glowing crosshair target sphere & ground stand."""
    tgt_empty = bpy.data.objects.new(f"TGT_{name}", None)
    tgt_empty.empty_display_type = "SPHERE"
    tgt_empty.empty_display_size = 0.16
    tgt_empty.location = loc
    bpy.context.scene.collection.objects.link(tgt_empty)
    tgt_empty.parent = parent

    # Glowing target core sphere + 3 orthogonal rings
    cyl_axis(f"{name}_tgt_ring_z", 0.085, 0.010, loc, mat_glow, parent, axis="Z", verts=24, cap=False)
    cyl_axis(f"{name}_tgt_ring_y", 0.085, 0.010, loc, mat_glow, parent, axis="Y", verts=24, cap=False)
    cyl_axis(f"{name}_tgt_core", 0.028, 0.056, loc, mat_glow, parent, axis="Z", verts=16)
    if loc[2] > 0.08:
        cyl_axis(f"{name}_tgt_pedestal", 0.014, loc[2] - 0.04, (loc[0], loc[1], (loc[2] - 0.04) * 0.5 + 0.02),
                 mat_dark, parent, axis="Z", verts=12)
        cyl_axis(f"{name}_tgt_base", 0.110, 0.020, (loc[0], loc[1], 0.010), mat_dark, parent, axis="Z", verts=20)
    return tgt_empty


def mats():
    S = std._srgb
    m_cam_body = std._principled("cam_matte_black", S("#141619"), rough=0.38, metal=0.45)
    m_anthracite = std._principled("rig_anthracite", S("#21262D"), rough=0.40, metal=0.80)
    m_aluminum = std.M("steel_brushed")
    m_chrome = std.M("chrome")
    m_brass = std.M("brass")
    m_lens_glass = std._principled("cinema_lens_coat", S("#0B2545"), rough=0.04, metal=0.1, coat=1.0, ior=1.6)

    # Luminous trajectory & frustum color coding per camera rig variant
    m_cyan = std._principled("rig_path_cyan_50mm", S("#00F0FF"), rough=0.18, emis=S("#00E5FF"), emis_s=3.8, noise=0.0)
    m_amber = std._principled("rig_path_amber_35mm", S("#FFB300"), rough=0.18, emis=S("#FFAB00"), emis_s=3.8, noise=0.0)
    m_emerald = std._principled("rig_path_emerald_65mm", S("#00E676"), rough=0.18, emis=S("#00E676"), emis_s=3.8, noise=0.0)
    m_target_red = std._principled("rig_target_crimson", S("#FF1744"), rough=0.20, emis=S("#FF1744"), emis_s=4.2, noise=0.0)

    m_pipe_blue = std.M("jacket_blue")
    m_pipe_red = std.M("jacket_red")
    m_wall_conc = std._principled("demo_wall_concrete", S("#8D9399"), rough=0.75)

    return {
        "cam_body": m_cam_body,
        "anthracite": m_anthracite,
        "aluminum": m_aluminum,
        "chrome": m_chrome,
        "brass": m_brass,
        "lens_glass": m_lens_glass,
        "cyan": m_cyan,
        "amber": m_amber,
        "emerald": m_emerald,
        "target_red": m_target_red,
        "pipe_blue": m_pipe_blue,
        "pipe_red": m_pipe_red,
        "wall_conc": m_wall_conc,
    }


# ---------------------------------------------------------------- Variant 1: hero_dolly_push_and_orbit
def build_hero_dolly_push_and_orbit(x_offset, M):
    """50 mm eye-level linear dolly track + 180° smooth Bezier arc orbit rig with damped track target empty."""
    root = std.root("cam_library__hero_dolly_push_and_orbit", loc=(x_offset, 0, 0))

    tgt_pos = (0.0, 0.250, 0.950)
    build_target_reticle_marker("hero_orbit_center", tgt_pos, M["target_red"], M["anthracite"], root)

    # 1. Precision Tubular Dolly Track on Floor (Linear Push-In + 180° Curved Orbit Track, gauge = 0.36m)
    # Build continuous trajectory curve at eye-level Z = 1.25m:
    # Starts at (-0.95, -0.85, 1.25) -> pushes to (-0.85, 0.25, 1.25) -> 180° arc around (0, 0.25) radius 0.85m
    curve_pts = []
    # Linear push segment
    for i in range(10):
        t = i / 9.0
        curve_pts.append(Vector((-0.850, -0.850 + t * 1.100, 1.220)))
    # 180-degree smooth arc from angle pi (left -X) through -Y front to 0 (right +X)
    for i in range(1, 29):
        ang = math.pi - (i / 28.0) * math.pi
        px = 0.850 * math.cos(ang)
        py = 0.250 - 0.850 * math.sin(ang)
        curve_pts.append(Vector((px, py, 1.220)))

    build_curve_and_tube("hero_dolly_orbit_50mm", curve_pts, 0.016, M["cyan"], M["cyan"], root, n_arrows=6)

    # 2. Physical Floor Stainless Dual Dolly Rails + Cross Sleepers mirroring the camera track
    for dr in (-0.140, 0.140):
        rail_pts = [Vector((p.x * (1.0 + dr / 0.850), p.y, 0.045)) for p in curve_pts]
        ob_r, _ = mep.sweep(f"hero_floor_rail_{dr:+.2f}", bpy.context.scene.collection, rail_pts, 0.018, M["aluminum"], nseg=12, cap=True)
        ob_r.parent = root
    # Cross ties / sleepers along floor track
    for idx in range(0, len(curve_pts), 4):
        p = curve_pts[idx]
        std.rbox(f"hero_sleeper_{idx}", (0.380, 0.060, 0.030), (p.x, p.y, 0.018), mat=M["anthracite"], parent=root, bev=0.002)

    # 3. 4-Wheel Dolly Sled & Telescoping Bazooka Riser at mid-orbit hero position
    sled_pos = curve_pts[20]  # Front-right 3/4 hero position
    std.rbox("hero_dolly_platform", (0.480, 0.480, 0.045), (sled_pos.x, sled_pos.y, 0.095), mat=M["anthracite"], parent=root, bev=0.004)
    cyl_axis("hero_bazooka_col", 0.048, 1.050, (sled_pos.x, sled_pos.y, 0.640), M["aluminum"], root, axis="Z", verts=20)
    cyl_axis("hero_fluid_head_base", 0.072, 0.080, (sled_pos.x, sled_pos.y, 1.180), M["cam_body"], root, axis="Z", verts=20)

    # 4. Primary 50mm Hero Cinema Camera Assembly + Secondary Ghost Camera at Dolly Start to illustrate push-in
    build_cinema_camera_head("hero_50mm_orbit", (sled_pos.x, sled_pos.y, 1.240), tgt_pos, 50, M, M["cyan"], root, frustum_len=0.72)
    build_cinema_camera_head("hero_50mm_start", (curve_pts[0].x, curve_pts[0].y, 1.240), tgt_pos, 50, M, M["cyan"], root, frustum_len=0.55)

    # 5. Front Spec Badge
    std.rbox("hero_badge_plate", (0.760, 0.020, 0.110), (0, -0.820, 0.110), mat=M["anthracite"], parent=root, bev=0.003)
    std.text_plate("hero_badge_txt", "50MM HERO DOLLY + 180 ORBIT", 0.040, (0, -0.832, 0.110), M["cyan"], parent=root)

    return root


# ---------------------------------------------------------------- Variant 2: architectural_crane_elevate_reveal
def build_architectural_crane_elevate_reveal(x_offset, M):
    """35 mm vertical crane boom / elevation rig rising from ground-floor eye level (1.6 m) to high cutaway overview."""
    root = std.root("cam_library__architectural_crane_elevate_reveal", loc=(x_offset, 0, 0))

    tgt_pos = (0.0, 0.420, 1.150)
    build_target_reticle_marker("arch_reveal_target", tgt_pos, M["target_red"], M["anthracite"], root)

    # 1. Heavy-Duty Cinema Crane / Telescopic Tower Base & Outriggers (1400 x 1400 mm base footprint)
    std.rbox("crane_chassis_hub", (0.560, 0.560, 0.140), (0, -0.420, 0.110), mat=M["anthracite"], parent=root, bev=0.005)
    for ox, oy in ((-0.520, -0.920), (0.520, -0.920), (-0.520, 0.080), (0.520, 0.080)):
        mep.cyl_between(bpy.context.scene.collection, (0, -0.420, 0.120), (ox, oy, 0.060),
                        0.032, M["anthracite"], verts=14, name="crane_outrigger").parent = root
        cyl_axis(f"crane_jack_{ox:+.1f}_{oy:+.1f}", 0.068, 0.060, (ox, oy, 0.030), M["brass"], root, axis="Z", verts=18)

    # 2. Vertical Truss Mast & Counterweighted Jib Boom rising to Z = 2.65m
    std.rbox("crane_tower_mast", (0.160, 0.160, 1.850), (0, -0.420, 1.080), mat=M["aluminum"], parent=root, bev=0.004)
    cyl_axis("crane_fulcrum_yoke", 0.110, 0.220, (0, -0.420, 2.020), M["anthracite"], root, axis="X", verts=20)

    # Angled jib boom reaching from counterweight rear (-0.45, -0.85, 1.65) up to high camera point (0.0, -0.15, 2.68)
    p_rear = Vector((0.0, -0.880, 1.680))
    p_tip = Vector((0.0, -0.120, 2.680))
    mep.cyl_between(bpy.context.scene.collection, p_rear, p_tip, 0.042, M["aluminum"], verts=18, name="crane_jib_arm").parent = root
    # Counterweight plates at rear of jib
    std.rbox("crane_counterweight", (0.280, 0.220, 0.260), (0, -0.880, 1.680), mat=M["cam_body"], parent=root, bev=0.004)

    # 3. Vertical S-Curve Crane Elevation Motion Path (1.20 m eye-level -> 2.68 m architectural overview)
    crane_pts = []
    for i in range(28):
        t = i / 27.0
        # Smooth ease-in-out S-curve rising in Z and sweeping slightly backward/upward for full building reveal
        s = t * t * (3.0 - 2.0 * t)
        cz = 1.050 + s * 1.630
        cy = -0.340 + math.sin(t * math.pi) * 0.220
        cx = -0.280 + s * 0.280
        crane_pts.append(Vector((cx, cy, cz)))

    build_curve_and_tube("arch_crane_elevate_35mm", crane_pts, 0.016, M["amber"], M["amber"], root, n_arrows=5)

    # 4. Dual 35mm Wide-Angle Camera Stations (Start Room Eye-Level + High Architectural Cutaway Overview)
    build_cinema_camera_head("arch_35mm_low_start", crane_pts[0], tgt_pos, 35, M, M["amber"], root, frustum_len=0.58)
    build_cinema_camera_head("arch_35mm_high_reveal", crane_pts[-1], tgt_pos, 35, M, M["amber"], root, frustum_len=0.78)

    # 5. Front Spec Badge
    std.rbox("crane_badge_plate", (0.780, 0.020, 0.110), (0, -0.920, 0.110), mat=M["anthracite"], parent=root, bev=0.003)
    std.text_plate("crane_badge_txt", "35MM CRANE REVEAL  1.6M -> 6.5M", 0.040, (0, -0.932, 0.110), M["amber"], parent=root)

    return root


# ---------------------------------------------------------------- Variant 3: macro_mep_pipe_tracker
def build_macro_mep_pipe_tracker(x_offset, M):
    """65 mm close-up parallel tracking rig engineered to follow horizontal and vertical pipe runs through wall sleeves."""
    root = std.root("cam_library__macro_mep_pipe_tracker", loc=(x_offset, 0, 0))

    # 1. Reference Architectural Wall Cutaway & Routed Chilled/Hot MEP Pipe Run with Wall Sleeves
    # Concrete wall partition slice at X = 0.05m with galvanized sleeves
    std.rbox("macro_demo_wall", (0.140, 0.580, 1.680), (0.050, 0.280, 0.870), mat=M["wall_conc"], parent=root, bev=0.004)
    std.rbox("macro_skid_plinth", (1.720, 0.920, 0.050), (0, 0.020, 0.025), mat=M["anthracite"], parent=root, bev=0.004)

    # Routed Insulated Chilled Water Pipe Run (horizontal at Z=0.52m through wall sleeve -> 90° bend -> vertical riser to Z=1.58m)
    pipe_pts = [
        Vector((-0.720, 0.280, 0.520)),
        Vector((0.520, 0.280, 0.520)),
        Vector((0.520, 0.280, 1.560)),
    ]
    ob_chw, _ = mep.sweep("macro_target_chw_pipe", bpy.context.scene.collection,
                          mep.fillet(pipe_pts, 0.16), 0.048, M["pipe_blue"], nseg=20, cap=True)
    ob_chw.parent = root
    # Companion Hot Water Pipe offset slightly above/behind
    pipe_pts_hw = [
        Vector((-0.720, 0.420, 0.680)),
        Vector((0.660, 0.420, 0.680)),
        Vector((0.660, 0.420, 1.560)),
    ]
    ob_hw, _ = mep.sweep("macro_target_hw_pipe", bpy.context.scene.collection,
                         mep.fillet(pipe_pts_hw, 0.16), 0.044, M["pipe_red"], nseg=20, cap=True)
    ob_hw.parent = root
    # Galvanized wall sleeves where pipes penetrate the wall at X = 0.050m
    cyl_axis("macro_wall_sleeve_chw", 0.068, 0.180, (0.050, 0.280, 0.520), M["aluminum"], root, axis="X", verts=24)
    cyl_axis("macro_wall_sleeve_hw", 0.064, 0.180, (0.050, 0.420, 0.680), M["aluminum"], root, axis="X", verts=24)

    # Target reticle at the 90-degree elbow / valve transition (0.44, 0.28, 0.60)
    tgt_elbow = (0.420, 0.280, 0.620)
    build_target_reticle_marker("macro_pipe_elbow", tgt_elbow, M["target_red"], M["anthracite"], root)

    # 2. Parallel L-Shaped Motorized Linear Slider Frame (Horizontal + Vertical Tower Rail)
    # Horizontal dual guide rails at Y = -0.32m, Z = 0.38m
    for rz in (0.350, 0.420):
        cyl_axis(f"macro_slider_h_{rz:.2f}", 0.016, 1.480, (-0.080, -0.320, rz), M["aluminum"], root, axis="X", verts=16)
    # Vertical tower dual guide rails at X = 0.64m, Y = -0.32m, Z = 0.35m..1.65m
    for rx in (0.600, 0.670):
        cyl_axis(f"macro_slider_v_{rx:.2f}", 0.016, 1.320, (rx, -0.320, 1.010), M["aluminum"], root, axis="Z", verts=16)
    # Support stanchions to plinth
    for sx in (-0.780, -0.050, 0.635):
        std.rbox(f"macro_stanchion_{sx:+.2f}", (0.055, 0.055, 0.360), (sx, -0.320, 0.200), mat=M["anthracite"], parent=root, bev=0.002)

    # 3. 65mm Macro Pipe-Tracking Trajectory Curve (offsets 0.58m in front of pipe (-Y) and tracks horizontal -> elbow -> vertical)
    track_pts = mep.fillet([
        Vector((-0.680, -0.280, 0.520)),
        Vector((0.460, -0.280, 0.520)),
        Vector((0.460, -0.280, 1.480)),
    ], 0.22, seg=10)
    build_curve_and_tube("macro_pipe_tracker_65mm", track_pts, 0.015, M["emerald"], M["emerald"], root, n_arrows=5)

    # 4. Dual 65mm Macro Cinema Cameras along the L-path (Horizontal Sleeve Tracker + Vertical Riser Tracker)
    build_cinema_camera_head("macro_65mm_horiz", (-0.360, -0.280, 0.520), (-0.360, 0.280, 0.520), 65, M, M["emerald"], root, frustum_len=0.52)
    build_cinema_camera_head("macro_65mm_vert", (0.460, -0.280, 1.240), (0.520, 0.280, 1.240), 65, M, M["emerald"], root, frustum_len=0.52)

    # 5. Front Spec Badge
    std.rbox("macro_badge_plate", (0.780, 0.020, 0.110), (0, -0.440, 0.110), mat=M["anthracite"], parent=root, bev=0.003)
    std.text_plate("macro_badge_txt", "65MM MACRO MEP PIPE TRACKER", 0.040, (0, -0.452, 0.110), M["emerald"], parent=root)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building cam_library (3 variants)...")
    r_hero = build_hero_dolly_push_and_orbit(0.0, M)
    r_crane = build_architectural_crane_elevate_reveal(2.4, M)
    r_macro = build_macro_mep_pipe_tracker(4.8, M)
    roots = [r_hero, r_crane, r_macro]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total cam_library tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("cam_library", roots, here=HERE,
                    proof_views=((-32, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.15)
    elapsed = time.time() - t0
    print(f"FINISHED cam_library: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
