"""AVITOR Standard Kit: ward_curtain (Tier 4 / Healthcare Pack, asset #80).
Hospital cubicle privacy curtains, ceiling track systems, and mobile partition folding screens.

Variants:
  - ceiling_track_antimicrobial: L-shaped suspended extruded aluminium cubicle track with 90-degree smooth radius bend,
                                 rigid tubular ceiling suspension drop rods with escutcheon mounting flanges, nylon wheeled
                                 gliders with stainless eyelets, flame-retardant antimicrobial pleated hospital curtain fabric
                                 (pastel mint) with 450 mm top sprinkler-compliant ventilation mesh panel.
  - mobile_folding_screen: 4-panel mobile hospital privacy partition screen in stable accordion zigzag configuration,
                           epoxy-coated tubular steel frames with 360-degree chrome pivot hinges, dual 50 mm antistatic
                           swivel castors per leaf, and heavy washable flame-retardant vinyl privacy infill panels.
  - u_shaped_privacy_cubicle: 3-sided U-shaped bed privacy cubicle track enclosure suspended from ceiling and anchored
                              to back wall, dual overlapping curtain runs with realistic wavy sinusoidal pleats, top sprinkler
                              mesh band, and magnetic tie-back strap holding the gathered open curtain neatly against the wall.

Real dimensions:
  - ceiling_track_antimicrobial: ~2400 x 2200 x 2600 mm (track hung at 2.6 m, ceiling at 2.9 m).
  - mobile_folding_screen: ~2350 x 380 x 1750 mm (4 panels 580 mm wide x 1650 mm high).
  - u_shaped_privacy_cubicle: ~2800 x 2200 x 2600 mm.
  - HTM 66 (Cubicle Track Systems) / BS 5867 Part 2 Type C / CDC Infection Control / Silent Gliss / Marlux standards.

Origin: (0, 0, 0) at floor level. Front faces -Y, back wall at +Y (or Y = 0 for wall-anchored variants).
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

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Medical Textile & Mesh
    m_curtain_mint = std._principled("curtain_antimicrobial_mint", S("#A3E4D7"), rough=0.65, sheen=0.35, noise=0.04)
    m_curtain_blue = std._principled("curtain_antimicrobial_blue", S("#90CAF9"), rough=0.65, sheen=0.35, noise=0.04)
    m_sprinkler_mesh = std._principled("sprinkler_vent_mesh_white", (0.92, 0.94, 0.94), rough=0.30, trans=0.72, ior=1.35, noise=0.02)
    m_vinyl_screen = std._principled("screen_vinyl_opaque_white", S("#F0F4F4"), rough=0.50, noise=0.03)

    # Hardware & Tracks
    m_track_white = std._principled("track_extrusion_white", S("#F5F7F8"), rough=0.22, noise=0.01)
    m_track_silver = std._principled("track_anodized_silver", S("#CFD4D8"), rough=0.25, metal=0.85, noise=0.02)
    m_drop_rod_ss = std._principled("drop_rod_stainless", S("#D4D8DC"), rough=0.18, metal=1.0)
    m_nylon_glider = std._principled("nylon_glider_white", S("#E8EBED"), rough=0.20)
    m_hinge_brass = std._principled("hinge_pivot_brass", S("#D4AF37"), rough=0.25, metal=1.0)
    m_chrome = std._principled("chrome_hardware", S("#E6EAED"), rough=0.08, metal=1.0)
    m_rubber_castor = std._principled("rubber_castor_grey", S("#37474F"), rough=0.55)
    m_tie_strap = std._principled("curtain_tieback_strap", S("#5C6BC0"), rough=0.50)

    return {
        "curtain_mint": m_curtain_mint,
        "curtain_blue": m_curtain_blue,
        "sprinkler_mesh": m_sprinkler_mesh,
        "vinyl_screen": m_vinyl_screen,
        "track_white": m_track_white,
        "track_silver": m_track_silver,
        "drop_rod_ss": m_drop_rod_ss,
        "nylon_glider": m_nylon_glider,
        "hinge_brass": m_hinge_brass,
        "chrome": m_chrome,
        "rubber_castor": m_rubber_castor,
        "tie_strap": m_tie_strap,
    }

# ---------------------------------------------------------------- Procedural Pleated Curtain BMesh Builder
def build_pleated_curtain_mesh(name, path_points, z_bot, z_split, z_top, mat_body, mat_mesh, parent=None,
                               amp=0.035, freq=18.0, thick=0.003, step_len=0.025):
    """Builds a realistic 3D volumetric pleated curtain with dual materials: opaque body and top sprinkler mesh."""
    # 1. Sample continuous polyline along path_points
    dense_pts = []
    dist_accum = 0.0

    for i in range(len(path_points) - 1):
        p0 = Vector(path_points[i])
        p1 = Vector(path_points[i+1])
        seg_vec = p1 - p0
        seg_len = seg_vec.length
        if seg_len < 1e-5:
            continue
        n_steps = max(1, int(math.ceil(seg_len / step_len)))
        for s in range(n_steps):
            u = s / n_steps
            p = p0 + seg_vec * u
            d = dist_accum + seg_len * u
            # Tangent
            tangent = seg_vec.normalized()
            normal = Vector((-tangent.y, tangent.x))
            dense_pts.append((p, tangent, normal, d))
        dist_accum += seg_len

    # Add final point
    p_last = Vector(path_points[-1])
    tangent = (p_last - Vector(path_points[-2])).normalized()
    normal = Vector((-tangent.y, tangent.x))
    dense_pts.append((p_last, tangent, normal, dist_accum))

    # 2. Build BMesh with inner and outer vertices for volumetric thickness
    bm = bmesh.new()

    # Materials: slot 0 = body, slot 1 = mesh
    verts_bot_in = []
    verts_bot_out = []
    verts_mid_in = []
    verts_mid_out = []
    verts_top_in = []
    verts_top_out = []

    half_th = thick / 2.0

    for p, tangent, normal, d in dense_pts:
        wave = amp * math.sin(freq * d)
        center_2d = Vector((p.x, p.y)) + normal * wave
        pt_in = center_2d + normal * half_th
        pt_out = center_2d - normal * half_th

        # Bottom level
        v_b_in = bm.verts.new((pt_in.x, pt_in.y, z_bot))
        v_b_out = bm.verts.new((pt_out.x, pt_out.y, z_bot))
        # Mid / mesh split level
        v_m_in = bm.verts.new((pt_in.x, pt_in.y, z_split))
        v_m_out = bm.verts.new((pt_out.x, pt_out.y, z_split))
        # Top level
        v_t_in = bm.verts.new((pt_in.x, pt_in.y, z_top))
        v_t_out = bm.verts.new((pt_out.x, pt_out.y, z_top))

        verts_bot_in.append(v_b_in)
        verts_bot_out.append(v_b_out)
        verts_mid_in.append(v_m_in)
        verts_mid_out.append(v_m_out)
        verts_top_in.append(v_t_in)
        verts_top_out.append(v_t_out)

    bm.verts.ensure_lookup_table()

    # Create quads along the ribbon
    for i in range(len(dense_pts) - 1):
        # Body section (bottom to mid) - Slot 0
        # Inward face
        f1 = bm.faces.new((verts_bot_in[i], verts_mid_in[i], verts_mid_in[i+1], verts_bot_in[i+1]))
        f1.material_index = 0
        f1.smooth = True
        # Outward face
        f2 = bm.faces.new((verts_bot_out[i+1], verts_mid_out[i+1], verts_mid_out[i], verts_bot_out[i]))
        f2.material_index = 0
        f2.smooth = True
        # Bottom hem cap
        f_bot = bm.faces.new((verts_bot_out[i], verts_bot_out[i+1], verts_bot_in[i+1], verts_bot_in[i]))
        f_bot.material_index = 0

        # Sprinkler Mesh section (mid to top) - Slot 1
        # Inward face
        f3 = bm.faces.new((verts_mid_in[i], verts_top_in[i], verts_top_in[i+1], verts_mid_in[i+1]))
        f3.material_index = 1
        f3.smooth = True
        # Outward face
        f4 = bm.faces.new((verts_mid_out[i+1], verts_top_out[i+1], verts_top_out[i], verts_mid_out[i]))
        f4.material_index = 1
        f4.smooth = True
        # Top hem cap
        f_top = bm.faces.new((verts_top_in[i], verts_top_in[i+1], verts_top_out[i+1], verts_top_out[i]))
        f_top.material_index = 1

    # End caps at start and end
    # Start cap
    f_s_bot = bm.faces.new((verts_bot_out[0], verts_mid_out[0], verts_mid_in[0], verts_bot_in[0]))
    f_s_bot.material_index = 0
    f_s_top = bm.faces.new((verts_mid_out[0], verts_top_out[0], verts_top_in[0], verts_mid_in[0]))
    f_s_top.material_index = 1
    # End cap
    f_e_bot = bm.faces.new((verts_bot_in[-1], verts_mid_in[-1], verts_mid_out[-1], verts_bot_out[-1]))
    f_e_bot.material_index = 0
    f_e_top = bm.faces.new((verts_mid_in[-1], verts_top_in[-1], verts_top_out[-1], verts_mid_out[-1]))
    f_e_top.material_index = 1

    mesh = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if parent:
        obj.parent = parent
    obj.data.materials.append(mat_body)
    obj.data.materials.append(mat_mesh)

    # Weighted normal modifier for pristine render highlights
    mod = obj.modifiers.new("WN", "WEIGHTED_NORMAL")
    mod.keep_sharp = True
    return obj

# ---------------------------------------------------------------- Variant 1: ceiling_track_antimicrobial
def build_ceiling_track_antimicrobial(x_offset, M):
    """L-shaped suspended ceiling cubicle track with gliders and antimicrobial pleated curtain."""
    root = bpy.data.objects.new("ceiling_track_antimicrobial", None)
    bpy.context.scene.collection.objects.link(root)
    root.location.x = x_offset

    # Track Path: L-shape
    # Starts at wall: (0, 0) -> extends along +X to (2.050, 0)
    # Smooth radius bend (R = 300 mm) to (2.350, -0.300)
    # Extends along -Y to (2.350, -2.150)
    # Height of track: Z = 2.600 m. Ceiling level: Z = 2.900 m.

    # 1. Extruded Aluminium Cubicle Track Channel
    # Segment 1: Wall to bend (X = 0 to 2.050 m, Y = 0)
    std.rbox("track_seg_wall_x", (2.050, 0.024, 0.032), (1.025, 0, 2.600), mat=M["track_white"], parent=root, bev=0.002)
    # Wall anchor bracket at X = 0
    std.rbox("track_wall_bracket", (0.015, 0.060, 0.080), (0.007, 0, 2.600), mat=M["drop_rod_ss"], parent=root, bev=0.002)

    # Bend arc (R = 300 mm, center at (2.050, -0.300))
    arc_pts = []
    n_arc = 12
    for ai in range(n_arc + 1):
        ang = math.pi / 2 - (math.pi / 2) * (ai / n_arc)
        ax = 2.050 + 0.300 * math.cos(ang)
        ay = -0.300 + 0.300 * math.sin(ang)
        arc_pts.append((ax, ay))
        if ai < n_arc:
            mid_x = 2.050 + 0.300 * math.cos(ang - (math.pi / 4) / n_arc)
            mid_y = -0.300 + 0.300 * math.sin(ang - (math.pi / 4) / n_arc)
            # Small box segment approximation for track extrusion
            d_x = 0.300 * (math.cos(ang - (math.pi / 2) / n_arc) - math.cos(ang))
            d_y = 0.300 * (math.sin(ang - (math.pi / 2) / n_arc) - math.sin(ang))
            seg_len = math.hypot(d_x, d_y)
            ang_seg = math.atan2(d_y, d_x)
            bm_arc_seg = std.rbox(f"track_arc_seg_{ai}", (seg_len * 1.05, 0.024, 0.032), (mid_x, mid_y, 2.600), mat=M["track_white"], parent=root, bev=0.002)
            bm_arc_seg.rotation_euler.z = ang_seg

    # Segment 2: Bend to front end (X = 2.350 m, Y = -0.300 to -2.150 m)
    std.rbox("track_seg_side_y", (0.024, 1.850, 0.032), (2.350, -1.225, 2.600), mat=M["track_white"], parent=root, bev=0.002)
    # Track end stop at Y = -2.150 m
    std.rbox("track_end_stop", (0.032, 0.015, 0.038), (2.350, -2.155, 2.600), mat=M["chrome"], parent=root, bev=0.002)

    # 2. Rigid Suspension Drop Rods and Ceiling Flanges (Track hung from Z = 2.900 m ceiling)
    drop_pts = [(0.700, 0), (1.800, 0), (2.350, -0.600), (2.350, -1.800)]
    for di, (dx, dy) in enumerate(drop_pts):
        # Drop rod (Ø20 mm tube from Z = 2.616 to 2.900 m, length 284 mm)
        cyl_axis(f"drop_rod_{di}", 0.010, 0.284, (dx, dy, 2.758), M["drop_rod_ss"], root, axis="Z", verts=16)
        # Ceiling circular flange plate (Ø75 mm x 6 mm at Z = 2.900 m)
        cyl_axis(f"drop_flange_{di}", 0.038, 0.006, (dx, dy, 2.897), M["drop_rod_ss"], root, axis="Z", verts=18, bev=0.001)
        # Track clamp collar at bottom
        cyl_axis(f"drop_collar_{di}", 0.016, 0.025, (dx, dy, 2.628), M["chrome"], root, axis="Z", verts=14)

    # 3. Nylon Wheeled Gliders and Eyelets Spaced Along Track
    # Full path points for curtain
    curtain_path = [(0.050, 0), (2.050, 0)] + arc_pts + [(2.350, -2.120)]
    # Gliders
    n_gliders = 36
    for gi in range(n_gliders):
        u = gi / (n_gliders - 1)
        # Sample position along path
        if u < 0.50:
            gx = 0.050 + u * 2.0 * 2.000
            gy = 0.0
        elif u < 0.65:
            # Arc bend
            ang = math.pi / 2 - (math.pi / 2) * ((u - 0.50) / 0.15)
            gx = 2.050 + 0.300 * math.cos(ang)
            gy = -0.300 + 0.300 * math.sin(ang)
        else:
            gx = 2.350
            gy = -0.300 - ((u - 0.65) / 0.35) * 1.820
        # Glider body and hook
        cyl_axis(f"glider_{gi}", 0.005, 0.015, (gx, gy, 2.580), M["nylon_glider"], root, axis="Z", verts=8)
        cyl_axis(f"glider_hook_{gi}", 0.002, 0.018, (gx, gy, 2.568), M["chrome"], root, axis="Z", verts=8)

    # 4. Pleated Antimicrobial Hospital Curtain with Top Sprinkler Mesh Band
    # Height parameters: Z_bot = 0.200 m, Z_split = 2.150 m, Z_top = 2.560 m (mesh height 410 mm)
    build_pleated_curtain_mesh("curtain_l_shape", curtain_path,
                               z_bot=0.200, z_split=2.150, z_top=2.560,
                               mat_body=M["curtain_mint"], mat_mesh=M["sprinkler_mesh"],
                               parent=root, amp=0.038, freq=18.5, thick=0.003, step_len=0.025)

    return root

# ---------------------------------------------------------------- Variant 2: mobile_folding_screen
def build_mobile_folding_screen(x_offset, M):
    """4-panel folding mobile privacy screen on castors with washable vinyl panels."""
    root = bpy.data.objects.new("mobile_folding_screen", None)
    bpy.context.scene.collection.objects.link(root)
    root.location.x = x_offset

    # 4 Leaves arranged in a realistic accordion zigzag formation:
    # Each panel width: 580 mm, height: 1650 mm (Z = 0.100 to 1.750 m)
    # Zigzag angle: alternating +/- 18 degrees
    ang_z = math.radians(18)
    dx_leaf = 0.580 * math.cos(ang_z)   # ~0.551 m
    dy_leaf = 0.580 * math.sin(ang_z)   # ~0.179 m

    current_pos = Vector((0.0, 0.0, 0.0))

    for pi in range(4):
        sign = 1 if (pi % 2 == 0) else -1
        theta = sign * ang_z
        p_start = current_pos.copy()
        p_end = current_pos + Vector((dx_leaf, sign * dy_leaf, 0))
        p_mid = (p_start + p_end) * 0.5

        # Frame center location
        # 1. Outer Tubular Perimeter Frame (580 x 25 x 1650 mm)
        # Left and right vertical posts (Ø25 mm)
        cyl_axis(f"screen_post_l_{pi}", 0.0125, 1.620, (p_start.x, p_start.y, 0.920), M["track_white"], root, axis="Z", verts=16, bev=0.002)
        cyl_axis(f"screen_post_r_{pi}", 0.0125, 1.620, (p_end.x, p_end.y, 0.920), M["track_white"], root, axis="Z", verts=16, bev=0.002)

        # Top and bottom horizontal cross rails
        top_bar = std.rbox(f"screen_rail_top_{pi}", (0.570, 0.025, 0.025), (p_mid.x, p_mid.y, 1.730), mat=M["track_white"], parent=root, bev=0.003)
        top_bar.rotation_euler.z = theta
        bot_bar = std.rbox(f"screen_rail_bot_{pi}", (0.570, 0.025, 0.025), (p_mid.x, p_mid.y, 0.115), mat=M["track_white"], parent=root, bev=0.003)
        bot_bar.rotation_euler.z = theta

        # 2. Washable Flame-Retardant Privacy Vinyl Infill Panel (540 x 6 x 1580 mm)
        panel_infill = std.rbox(f"screen_vinyl_panel_{pi}", (0.540, 0.006, 1.580), (p_mid.x, p_mid.y, 0.920), mat=M["vinyl_screen"], parent=root, bev=0.002)
        panel_infill.rotation_euler.z = theta

        # 3. Transverse Stabilizing Base Feet with Dual Castors (at p_start and p_end)
        # Outrigger feet at base of each vertical post
        if pi == 0 or pi == 3 or (pi % 2 == 1):
            for foot_pt, foot_name in [(p_start, f"foot_s_{pi}"), (p_end, f"foot_e_{pi}")]:
                # Transverse cross foot tube (length 320 mm along normal)
                perp_vec = Vector((-math.sin(theta), math.cos(theta), 0)) * 0.160
                cyl_axis(f"{foot_name}_bar", 0.0125, 0.320, (foot_pt.x, foot_pt.y, 0.080), M["track_white"], root, rot=(math.pi/2, 0, theta + math.pi/2), verts=14)
                # Twin 50mm antistatic castors at ends of outrigger
                for c_dir in [-1, 1]:
                    cx = foot_pt.x + perp_vec.x * c_dir
                    cy = foot_pt.y + perp_vec.y * c_dir
                    cyl_axis(f"{foot_name}_wheel_{c_dir}", 0.025, 0.018, (cx, cy, 0.025), M["rubber_castor"], root, axis="X", verts=16, bev=0.002)
                    std.rbox(f"{foot_name}_brake_{c_dir}", (0.010, 0.024, 0.008), (cx, cy - 0.015, 0.030), mat=M["chrome"], parent=root, bev=0.001)

        # 4. Heavy-Duty 360-Degree Pivot Hinges Between Adjacent Leaves
        if pi < 3:
            for hi, hz in enumerate([0.350, 0.850, 1.450]):
                cyl_axis(f"screen_hinge_{pi}_{hi}", 0.010, 0.045, (p_end.x, p_end.y, hz), M["hinge_brass"], root, axis="Z", verts=14, bev=0.002)

        current_pos = p_end

    return root

# ---------------------------------------------------------------- Variant 3: u_shaped_privacy_cubicle
def build_u_shaped_privacy_cubicle(x_offset, M):
    """3-sided U-shaped bed privacy cubicle track with overlapping closed drapes and stacked gathered curtain."""
    root = bpy.data.objects.new("u_shaped_privacy_cubicle", None)
    bpy.context.scene.collection.objects.link(root)
    root.location.x = x_offset

    # U-shaped track geometry:
    # Wall anchor Left at (-1.350, 0, 2.600)
    # Extends along -Y to (-1.350, -1.900)
    # Radius bend (R = 300 mm) to (-1.050, -2.200)
    # Extends along +X to (+1.050, -2.200)
    # Radius bend (R = 300 mm) to (+1.350, -1.900)
    # Extends along +Y to (+1.350, 0) right wall anchor

    # 1. Extruded Aluminium U-Track Profile
    # Left straight run (length 1.900 m)
    std.rbox("u_track_left", (0.024, 1.900, 0.032), (-1.350, -0.950, 2.600), mat=M["track_white"], parent=root, bev=0.002)
    # Right straight run (length 1.900 m)
    std.rbox("u_track_right", (0.024, 1.900, 0.032), (1.350, -0.950, 2.600), mat=M["track_white"], parent=root, bev=0.002)
    # Front straight run (length 2.100 m)
    std.rbox("u_track_front", (2.100, 0.024, 0.032), (0, -2.200, 2.600), mat=M["track_white"], parent=root, bev=0.002)

    # Wall brackets at back wall
    std.rbox("u_wall_bracket_l", (0.060, 0.015, 0.080), (-1.350, 0.007, 2.600), mat=M["drop_rod_ss"], parent=root, bev=0.002)
    std.rbox("u_wall_bracket_r", (0.060, 0.015, 0.080), (1.350, 0.007, 2.600), mat=M["drop_rod_ss"], parent=root, bev=0.002)

    # Curved corner segments (R = 300 mm)
    # Left corner
    arc_l_pts = []
    n_arc = 10
    for ai in range(n_arc + 1):
        ang = math.pi - (math.pi / 2) * (ai / n_arc)
        ax = -1.050 + 0.300 * math.cos(ang)
        ay = -1.900 + 0.300 * math.sin(ang)
        arc_l_pts.append((ax, ay))
        if ai < n_arc:
            mid_x = -1.050 + 0.300 * math.cos(ang - (math.pi / 4) / n_arc)
            mid_y = -1.900 + 0.300 * math.sin(ang - (math.pi / 4) / n_arc)
            bm_c = std.rbox(f"u_arc_l_{ai}", (0.055, 0.024, 0.032), (mid_x, mid_y, 2.600), mat=M["track_white"], parent=root, bev=0.002)
            bm_c.rotation_euler.z = -(math.pi / 2) * (ai / n_arc)

    # Right corner
    arc_r_pts = []
    for ai in range(n_arc + 1):
        ang = 3 * math.pi / 2 + (math.pi / 2) * (ai / n_arc)
        ax = 1.050 + 0.300 * math.cos(ang)
        ay = -1.900 + 0.300 * math.sin(ang)
        arc_r_pts.append((ax, ay))
        if ai < n_arc:
            mid_x = 1.050 + 0.300 * math.cos(ang + (math.pi / 4) / n_arc)
            mid_y = -1.900 + 0.300 * math.sin(ang + (math.pi / 4) / n_arc)
            bm_c = std.rbox(f"u_arc_r_{ai}", (0.055, 0.024, 0.032), (mid_x, mid_y, 2.600), mat=M["track_white"], parent=root, bev=0.002)
            bm_c.rotation_euler.z = -(math.pi / 2) * (ai / n_arc)

    # 2. Ceiling Suspension Drop Rods (at 4 strategic points)
    u_drop_pts = [(-1.350, -1.000), (1.350, -1.000), (-0.750, -2.200), (0.750, -2.200)]
    for di, (dx, dy) in enumerate(u_drop_pts):
        cyl_axis(f"u_drop_rod_{di}", 0.010, 0.284, (dx, dy, 2.758), M["drop_rod_ss"], root, axis="Z", verts=16)
        cyl_axis(f"u_drop_flange_{di}", 0.038, 0.006, (dx, dy, 2.897), M["drop_rod_ss"], root, axis="Z", verts=18, bev=0.001)
        cyl_axis(f"u_drop_collar_{di}", 0.016, 0.025, (dx, dy, 2.628), M["chrome"], root, axis="Z", verts=14)

    # 3. Curtain Run 1: Closed Draped Privacy Curtain (covering Right side and Front)
    # Path: from (1.350, -0.050) down right side, around right corner, across front to (-0.600, -2.200)
    # Reverse right arc so it proceeds from +Y to -Y then inwards
    arc_r_rev = list(reversed(arc_r_pts))
    closed_path = [(1.350, -0.050), (1.350, -1.900)] + arc_r_rev + [(0.0, -2.200), (-0.600, -2.200)]
    build_pleated_curtain_mesh("curtain_u_closed", closed_path,
                               z_bot=0.200, z_split=2.150, z_top=2.560,
                               mat_body=M["curtain_blue"], mat_mesh=M["sprinkler_mesh"],
                               parent=root, amp=0.038, freq=19.0, thick=0.003, step_len=0.025)

    # 4. Curtain Run 2: Drawn-Back / Stacked Curtain against Left Wall
    # Realistic compact gathered bundle along left track from Y = -0.050 to Y = -0.450 m
    # Compressed tight high-amplitude pleats (gathered stack)
    stack_path = [(-1.350, -0.050), (-1.350, -0.450)]
    build_pleated_curtain_mesh("curtain_u_stacked", stack_path,
                               z_bot=0.200, z_split=2.150, z_top=2.560,
                               mat_body=M["curtain_blue"], mat_mesh=M["sprinkler_mesh"],
                               parent=root, amp=0.075, freq=55.0, thick=0.004, step_len=0.010)

    # 5. Wall Tie-Back Restraint Strap and Magnetic Anchor Disk (at Z = 1.250 m)
    # Horizontal strap wrapped around stacked curtain bundle
    std.rbox("tieback_strap", (0.160, 0.025, 0.050), (-1.350, -0.250, 1.250), mat=M["tie_strap"], parent=root, bev=0.004)
    # Stainless anchor disk on wall
    cyl_axis("tieback_wall_anchor", 0.025, 0.015, (-1.350, -0.010, 1.250), M["drop_rod_ss"], root, axis="Y", verts=16, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building ward_curtain (3 variants)...")
    r_track = build_ceiling_track_antimicrobial(0.0, M)
    r_screen = build_mobile_folding_screen(3.5, M)
    r_cubicle = build_u_shaped_privacy_cubicle(7.5, M)
    roots = [r_track, r_screen, r_cubicle]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total ward_curtain tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("ward_curtain", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED ward_curtain: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
