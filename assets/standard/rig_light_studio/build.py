"""AVITOR Standard Kit: rig_light_studio (Tier 5 B3 Look, Light & FX Presets, asset #129).
Product hero studio stage & 3-point lighting rig for AVITOR keynote machine shots.

Variants:
  1. keynote_dark_cyclorama_sweep: Infinite curved dark matte charcoal cyclorama sweep stage (#1A1B1E),
     overhead 3.0 x 1.5 m diffused softbox key light, dual vertical strip rim lights for sharp
     sheet-metal bevel highlights, and floor reflection control.
  2. high_key_white_engineering_stage: Clean clinical studio white infinity curve with wraparound
     overhead scrim diffuser and crisp technical edge definition.
  3. dramatic_split_warm_cool_stage: Bi-chromatic thermodynamic hero stage pairing a cool 6500K
     cyan-white rim light on the cooling side with a warm 2800K amber rim light on the hot-water
     recovery side.

Sources:
  - ARRI SkyPanel S360-C / S60-C & Broncolor Para / Stripbox Industrial Product Cinematography Standards.
  - Apple / Industrial Hardware Keynote Stage & Infinity Cyclorama Cove Geometry (R = 0.85 m cove transition).
  - SMPTE / ASC Commercial Sheet-Metal Specular Bevel Highlighting & Polarized Floor Reflection Control.

Origin: (0, 0, 0) at bottom centre of each variant cyclorama floor. Front faces -Y.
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

def add_light(name, kind, loc, rot_euler, energy, color, size=0.5, size_y=None, angle_deg=45.0, parent=None):
    lt = bpy.data.lights.new(name, kind)
    lt.energy = energy
    lt.color = color
    if kind == "AREA":
        lt.shape = "RECTANGLE" if size_y else "SQUARE"
        lt.size = size
        if size_y:
            lt.size_y = size_y
    elif kind == "SPOT":
        lt.spot_size = math.radians(angle_deg)
        lt.spot_blend = 0.40
        lt.shadow_soft_size = size
    ob = bpy.data.objects.new(name, lt)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot_euler
    if parent is not None:
        ob.parent = parent
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    return dict(
        # Variant 1: Keynote Dark Cyclorama (#1A1B1E matte charcoal + controlled specular reflection pad)
        cyc_dark_matte=std._principled("stu_cyc_dark_1A1B1E", S("#1A1B1E"), rough=0.52, coat=0.12, noise=0.03),
        cyc_dark_refl_pad=std._principled("stu_cyc_dark_refl", S("#151619"), rough=0.16, coat=0.65, noise=0.01),
        softbox_5600k=std._principled("stu_softbox_5600k", S("#FFFDF9"), rough=0.25,
                                      emis=(1.0, 0.98, 0.95), emis_s=11.0, noise=0.0),
        strip_rim_neutral=std._principled("stu_strip_rim", S("#F4F8FF"), rough=0.20,
                                          emis=(0.95, 0.98, 1.0), emis_s=18.0, noise=0.0),

        # Variant 2: High-Key White Engineering Stage
        cyc_white_highkey=std._principled("stu_cyc_white", S("#F5F6F8"), rough=0.32, coat=0.15,
                                          emis=(0.96, 0.97, 0.99), emis_s=0.35, noise=0.02),
        scrim_white_silk=std._principled("stu_scrim_silk", S("#FFFFFF"), rough=0.35,
                                         emis=(0.98, 0.99, 1.0), emis_s=9.5, noise=0.0),
        edge_flag_black=std._principled("stu_negative_fill", S("#0E0F11"), rough=0.92, noise=0.02),

        # Variant 3: Dramatic Split Warm / Cool Thermodynamic Stage (6500K cyan-white vs 2800K amber)
        cyc_split_slate=std._principled("stu_cyc_split_slate", S("#1F2229"), rough=0.38, coat=0.25, noise=0.03),
        rim_cool_6500k=std._principled("stu_rim_cool_6500k", S("#5CE6FF"), rough=0.20,
                                       emis=S("#44DCFF"), emis_s=22.0, noise=0.0),
        rim_warm_2800k=std._principled("stu_rim_warm_2800k", S("#FF8C24"), rough=0.20,
                                       emis=S("#FF7A14"), emis_s=22.0, noise=0.0),

        # Shared Rig & AVITOR Hero Machine Materials
        truss_black=std._principled("stu_truss_black", S("#1C1D21"), rough=0.38, metal=0.85, noise=0.04),
        truss_alu=std.M("steel_brushed"),
        stainless=std.M("stainless"),
        chrome=std.M("chrome"),
        brass=std.M("brass"),
        powder_coat=std.M("powder_coat"),
        powder_dark=std.M("powder_coat_dark"),
        black=std.M("black_plastic"),
        fin_alu=std.M("aluminium_fin"),
        chw_blue=std.M("jacket_blue"),
        hw_red=std.M("jacket_red"),
        calib_grey18=std._principled("stu_calib_grey18", (0.18, 0.18, 0.18), rough=0.50, noise=0.0),
    )

# ---------------------------------------------------------------- Cyclorama Infinity Cove Builder
def build_cyclorama_cove(name, root, width, depth_flat, cove_r, wall_h, thickness, mat):
    """Builds a smooth L-profile infinity cyclorama sweep stage with curved floor-to-wall cove radius."""
    bm = bmesh.new()
    segs_cove = 16
    profile_pts = []
    # Front floor edge (-Y) to start of cove
    y_front = -depth_flat * 0.55
    y_cove_start = depth_flat * 0.45
    profile_pts.append((y_front, 0.0))
    profile_pts.append((y_cove_start, 0.0))
    # 90-degree cove arc from floor (z=0) to vertical back wall (y = y_cove_start + cove_r)
    for i in range(1, segs_cove + 1):
        ang = (math.pi / 2.0) * (i / segs_cove)
        py = y_cove_start + math.sin(ang) * cove_r
        pz = cove_r * (1.0 - math.cos(ang))
        profile_pts.append((py, pz))
    # Vertical back wall top
    profile_pts.append((y_cove_start + cove_r, wall_h))

    # Build extruded ribbon with solid thickness
    segs_x = 8
    top_rows = []
    bot_rows = []
    for py, pz in profile_pts:
        row_t = []
        row_b = []
        for ix in range(segs_x + 1):
            x = -width / 2.0 + ix * (width / segs_x)
            row_t.append(bm.verts.new((x, py, pz + thickness)))
            row_b.append(bm.verts.new((x, py + thickness * 0.4, pz)))
        top_rows.append(row_t)
        bot_rows.append(row_b)

    n_p = len(profile_pts)
    for ip in range(n_p - 1):
        for ix in range(segs_x):
            f1 = bm.faces.new((top_rows[ip][ix], top_rows[ip][ix + 1],
                               top_rows[ip + 1][ix + 1], top_rows[ip + 1][ix]))
            f1.smooth = True
            f2 = bm.faces.new((bot_rows[ip][ix + 1], bot_rows[ip][ix],
                               bot_rows[ip + 1][ix], bot_rows[ip + 1][ix + 1]))
            f2.smooth = True
    # Cap front, back, left, right edges
    for ix in range(segs_x):
        bm.faces.new((bot_rows[0][ix], bot_rows[0][ix + 1], top_rows[0][ix + 1], top_rows[0][ix]))
        bm.faces.new((top_rows[-1][ix], top_rows[-1][ix + 1], bot_rows[-1][ix + 1], bot_rows[-1][ix]))
    for ip in range(n_p - 1):
        bm.faces.new((bot_rows[ip][0], top_rows[ip][0], top_rows[ip + 1][0], bot_rows[ip + 1][0]))
        bm.faces.new((top_rows[ip][-1], bot_rows[ip][-1], bot_rows[ip + 1][-1], top_rows[ip + 1][-1]))

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = root
    return ob

# ---------------------------------------------------------------- Shared AVITOR Hero Subject & Truss Gantry
def build_hero_subject_and_gantry(root, prefix, M):
    """Builds the central AVITOR hero machine on its turntable plinth, calibration balls,
    and overhead studio truss gantry frame."""
    # 1. Studio Turntable Plinth & AVITOR Hero Machine
    cyl_axis(f"{prefix}_turntable_base", 0.68, 0.045, (0, -0.08, 0.042),
             M["truss_black"], root, axis="Z", verts=48, bev=0.003)
    cyl_axis(f"{prefix}_turntable_trim", 0.69, 0.012, (0, -0.08, 0.025),
             M["chrome"], root, axis="Z", verts=48, bev=0.001)

    # AVITOR Hero Unit (990 x 440 x 1180 mm) centered on turntable
    cab_w, cab_d, cab_h = 0.99, 0.44, 1.18
    my = -0.08
    cz = 0.065 + cab_h / 2.0
    std.rbox(f"{prefix}_avitor_body", (cab_w, cab_d, cab_h), (0, my, cz),
             mat=M["powder_coat"], parent=root, bev=0.008)
    std.rbox(f"{prefix}_avitor_top_cap", (cab_w + 0.016, cab_d + 0.016, 0.045),
             (0, my, 0.065 + cab_h + 0.02), mat=M["powder_dark"], parent=root, bev=0.005)
    # Bevel-catching vertical seam and service door chamfer grooves
    std.rbox(f"{prefix}_avitor_seam", (0.006, cab_d + 0.004, cab_h - 0.02),
             (0.08, my, cz), mat=M["powder_dark"], parent=root, bev=0.001)
    # Circular fan shroud & concentric wire guard on left half
    fan_x, fan_z = -0.18, cz + 0.16
    cyl_axis(f"{prefix}_fan_shroud", 0.25, 0.03, (fan_x, my - cab_d / 2.0 - 0.01, fan_z),
             M["powder_dark"], root, axis="Y", verts=36, bev=0.003)
    cyl_axis(f"{prefix}_fan_cavity", 0.22, 0.02, (fan_x, my - cab_d / 2.0 - 0.005, fan_z),
             M["black"], root, axis="Y", verts=32, bev=0.001)
    for gr in (0.07, 0.12, 0.17, 0.21):
        std.torus(f"{prefix}_fan_ring_{gr:.2f}", gr, 0.0025, (fan_x, my - cab_d / 2.0 - 0.022, fan_z),
                  mat=M["powder_dark"], parent=root, rot=(math.pi / 2, 0, 0), major=32, minor=8)

    # Cooling CHW ports (left/cool side) and Hot-Water Recovery ports (right/warm side) for thermodynamic story
    for side_x, pmat, pname in ((-0.36, M["chw_blue"], "chw_cool"), (0.36, M["hw_red"], "hw_warm")):
        pts = [(side_x, my + cab_d / 2.0, cz - 0.25), (side_x, my + cab_d / 2.0 + 0.28, cz - 0.25),
               (side_x, my + cab_d / 2.0 + 0.28, 0.065)]
        std.tube(f"{prefix}_pipe_{pname}", pts, r=0.024, mat=pmat, parent=root, res=12)
        cyl_axis(f"{prefix}_collar_{pname}", 0.035, 0.015, (side_x, my + cab_d / 2.0 + 0.01, cz - 0.25),
                 M["brass"], root, axis="Y", verts=16, bev=0.001)

    # Calibration Chrome & 18% Matte Grey Spheres on front-right mini stand
    for bx, bname, bmat in ((0.76, "chrome_probe", M["chrome"]), (0.94, "grey18_probe", M["calib_grey18"])):
        cyl_axis(f"{prefix}_{bname}_stand", 0.016, 0.28, (bx, -0.52, 0.16), M["stainless"], root, axis="Z", verts=16)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=0.065, location=(bx, -0.52, 0.34))
        sp = bpy.context.active_object
        sp.name = f"{prefix}_{bname}"
        sp.data.materials.append(bmat)
        for p in sp.data.polygons:
            p.use_smooth = True
        sp.parent = root

    # 2. Studio Overhead Truss Goalpost Gantry (supports overhead softbox / scrim & C-stands)
    gantry_w = 3.20
    gantry_h = 2.65
    for sx in (-gantry_w / 2.0, gantry_w / 2.0):
        cyl_axis(f"{prefix}_truss_col_front_{sx:.1f}", 0.028, gantry_h, (sx, -0.85, gantry_h / 2.0),
                 M["truss_black"], root, axis="Z", verts=16, bev=0.002)
        cyl_axis(f"{prefix}_truss_col_back_{sx:.1f}", 0.028, gantry_h, (sx, 0.75, gantry_h / 2.0),
                 M["truss_black"], root, axis="Z", verts=16, bev=0.002)
        std.rbox(f"{prefix}_truss_foot_{sx:.1f}", (0.18, 1.75, 0.025), (sx, -0.05, 0.0125),
                 mat=M["truss_black"], parent=root, bev=0.002)
    # Overhead span beams
    cyl_axis(f"{prefix}_truss_beam_front", 0.028, gantry_w + 0.08, (0, -0.85, gantry_h),
             M["truss_black"], root, axis="X", verts=16, bev=0.002)
    cyl_axis(f"{prefix}_truss_beam_back", 0.028, gantry_w + 0.08, (0, 0.75, gantry_h),
             M["truss_black"], root, axis="X", verts=16, bev=0.002)


# ---------------------------------------------------------------- Variant 1: keynote_dark_cyclorama_sweep
def build_keynote_dark_cyclorama_sweep(cx, M):
    """Variant 1: Infinite curved dark matte charcoal cyclorama sweep stage (#1A1B1E),
    overhead 3.0 x 1.5 m diffused softbox key light, dual vertical strip rim lights for
    sharp sheet-metal bevel highlights, and floor reflection control."""
    root = std.root("rig_light_studio__keynote_dark_cyclorama_sweep", loc=(cx, 0, 0))

    # 1. Dark Matte Charcoal Cyclorama Sweep (#1A1B1E)
    build_cyclorama_cove("keynote_dark_cyc_sweep", root, width=3.40, depth_flat=2.30,
                         cove_r=0.75, wall_h=2.45, thickness=0.025, mat=M["cyc_dark_matte"])

    # Floor Reflection Control Pad (inset specular/polarized acrylic control deck beneath hero turntable)
    std.rbox("keynote_floor_reflection_pad", (2.10, 1.55, 0.008), (0, -0.12, 0.026),
             mat=M["cyc_dark_refl_pad"], parent=root, bev=0.002)
    # Anti-spill velvet floor baffle strips flanking the reflection zone
    for sx in (-1.15, 1.15):
        std.rbox(f"keynote_floor_baffle_{sx:.2f}", (0.16, 1.55, 0.012), (sx, -0.12, 0.028),
                 mat=M["edge_flag_black"], parent=root, bev=0.002)

    build_hero_subject_and_gantry(root, "keynote", M)

    # 2. Overhead 3.0 x 1.5 m Diffused Softbox Key Light (suspended from gantry at Z = 2.42 m)
    sb_z = 2.42
    sb_y = -0.10
    # Softbox outer housing & honeycomb eggcrate skirt
    std.rbox("keynote_softbox_housing", (3.04, 1.54, 0.18), (0, sb_y, sb_z + 0.09),
             mat=M["truss_black"], parent=root, bev=0.004)
    # 3.0 x 1.5 m glowing silk diffuser face
    std.rbox("keynote_softbox_diffuser_3x1_5m", (3.00, 1.50, 0.015), (0, sb_y, sb_z),
             mat=M["softbox_5600k"], parent=root, bev=0.002)
    # Real Blender Area Light matching 3.0 x 1.5 m overhead softbox
    add_light("keynote_key_softbox_light", "AREA", (0, sb_y, sb_z - 0.04), (0, 0, 0),
              energy=340.0, color=(1.0, 0.98, 0.95), size=3.00, size_y=1.50, parent=root)

    # 3. Dual Vertical Strip Rim Lights (1.60 m tall x 0.24 m narrow stripboxes on C-stands for sheet-metal bevel highlights)
    for side, sx, yaw_deg in (("left", -1.25, -42.0), ("right", 1.25, 42.0)):
        sy = -0.58
        sz = 1.12
        rot_strip = (math.radians(88), 0, math.radians(yaw_deg))
        # Stripbox housing & glowing diffuser face
        std.rbox(f"keynote_strip_housing_{side}", (0.26, 0.14, 1.62), (sx, sy, sz),
                 mat=M["truss_black"], parent=root, rot=(0, 0, math.radians(yaw_deg)), bev=0.003)
        std.rbox(f"keynote_strip_diffuser_{side}", (0.22, 0.02, 1.56),
                 (sx - math.sin(math.radians(yaw_deg)) * 0.07, sy + math.cos(math.radians(yaw_deg)) * 0.07, sz),
                 mat=M["strip_rim_neutral"], parent=root, rot=(0, 0, math.radians(yaw_deg)), bev=0.002)
        # C-stand vertical column & base
        cyl_axis(f"keynote_cstand_{side}", 0.016, sz, (sx, sy, sz / 2.0), M["chrome"], root, axis="Z", verts=16)
        # Real Blender Area Light oriented toward AVITOR sheet-metal bevels
        target = Vector((0, -0.08, 0.75))
        l_pos = Vector((sx, sy, sz))
        l_rot = (target - l_pos).to_track_quat("-Z", "Y").to_euler()
        add_light(f"keynote_rim_strip_{side}_light", "AREA", l_pos, l_rot,
                  energy=165.0, color=(0.94, 0.97, 1.0), size=0.24, size_y=1.56, parent=root)

    return root


# ---------------------------------------------------------------- Variant 2: high_key_white_engineering_stage
def build_high_key_white_engineering_stage(cx, M):
    """Variant 2: Clean clinical studio white infinity curve with wraparound overhead
    scrim diffuser and crisp technical edge definition."""
    root = std.root("rig_light_studio__high_key_white_engineering_stage", loc=(cx, 0, 0))

    # 1. Clinical Studio White Infinity Curve Cyclorama
    build_cyclorama_cove("highkey_white_infinity_cyc", root, width=3.40, depth_flat=2.30,
                         cove_r=0.75, wall_h=2.45, thickness=0.025, mat=M["cyc_white_highkey"])

    build_hero_subject_and_gantry(root, "highkey", M)

    # 2. Wraparound Overhead Scrim Diffuser (curved butterfly silk scrim + side wing diffusers)
    scrim_z = 2.38
    std.rbox("highkey_overhead_scrim_main", (2.85, 1.55, 0.022), (0, -0.08, scrim_z),
             mat=M["scrim_white_silk"], parent=root, bev=0.002)
    std.rbox("highkey_overhead_scrim_frame", (2.92, 1.62, 0.045), (0, -0.08, scrim_z + 0.02),
             mat=M["truss_alu"], parent=root, bev=0.003)

    # Angled wraparound wing scrims on left and right (creates continuous wraparound technical specular gradient)
    for side, sx, tilt_y in (("left", -1.35, 32.0), ("right", 1.35, -32.0)):
        std.rbox(f"highkey_wing_scrim_{side}", (0.65, 1.45, 0.018), (sx, -0.08, scrim_z - 0.22),
                 mat=M["scrim_white_silk"], parent=root, rot=(0, math.radians(tilt_y), 0), bev=0.002)

    # High-key wraparound area lights + cyclorama wash light
    add_light("highkey_scrim_key_light", "AREA", (0, -0.08, scrim_z - 0.05), (0, 0, 0),
              energy=380.0, color=(0.98, 0.99, 1.0), size=2.80, size_y=1.50, parent=root)
    add_light("highkey_cyc_wash_light", "AREA", (0, 0.35, 1.85), (math.radians(-55), 0, 0),
              energy=220.0, color=(1.0, 1.0, 1.0), size=2.80, size_y=0.90, parent=root)

    # 3. Negative-Fill Technical Edge Flags (matte black absorber panels flanking the machine to carve crisp technical edge contrast)
    for side, sx, yaw_deg in (("left", -1.22, 18.0), ("right", 1.22, -18.0)):
        std.rbox(f"highkey_edge_flag_{side}", (0.025, 0.72, 1.55), (sx, -0.22, 0.92),
                 mat=M["edge_flag_black"], parent=root, rot=(0, 0, math.radians(yaw_deg)), bev=0.002)
        std.rbox(f"highkey_edge_frame_{side}", (0.040, 0.76, 1.59), (sx + (0.01 if sx > 0 else -0.01), -0.22, 0.92),
                 mat=M["truss_alu"], parent=root, rot=(0, 0, math.radians(yaw_deg)), bev=0.002)
        cyl_axis(f"highkey_flag_stand_{side}", 0.015, 0.92, (sx, -0.22, 0.46), M["chrome"], root, axis="Z", verts=16)

    return root


# ---------------------------------------------------------------- Variant 3: dramatic_split_warm_cool_stage
def build_dramatic_split_warm_cool_stage(cx, M):
    """Variant 3: Bi-chromatic thermodynamic hero stage pairing a cool 6500K cyan-white
    rim light on the cooling side with a warm 2800K amber rim light on the hot-water recovery side."""
    root = std.root("rig_light_studio__dramatic_split_warm_cool_stage", loc=(cx, 0, 0))

    # 1. Deep Slate Bi-Chromatic Hero Cyclorama Stage
    build_cyclorama_cove("split_thermodynamic_cyc", root, width=3.40, depth_flat=2.30,
                         cove_r=0.75, wall_h=2.45, thickness=0.025, mat=M["cyc_split_slate"])
    std.rbox("split_floor_refl_deck", (2.10, 1.55, 0.008), (0, -0.12, 0.026),
             mat=M["cyc_dark_refl_pad"], parent=root, bev=0.002)

    build_hero_subject_and_gantry(root, "split", M)

    # 2. Overhead Louvred Top-Key Softbox (focused neutral top-down key keeping background open for split colour wash)
    sb_z = 2.40
    std.rbox("split_top_key_housing", (1.90, 1.10, 0.16), (0, -0.08, sb_z + 0.08),
             mat=M["truss_black"], parent=root, bev=0.003)
    std.rbox("split_top_key_diffuser", (1.84, 1.04, 0.015), (0, -0.08, sb_z),
             mat=M["softbox_5600k"], parent=root, bev=0.002)
    add_light("split_top_key_light", "AREA", (0, -0.08, sb_z - 0.04), (0, 0, 0),
              energy=210.0, color=(0.98, 0.98, 1.0), size=1.80, size_y=1.00, parent=root)

    # 3. Cool 6500K Cyan-White Rim Light Bank on Left (Cooling Side: -X)
    #    & Warm 2800K Amber Rim Light Bank on Right (Hot-Water Recovery Side: +X)
    for side, sx, yaw_deg, mat_em, col_rgb, label in (
        ("cool_6500k", -1.28, -38.0, M["rim_cool_6500k"], (0.28, 0.86, 1.0), "cooling"),
        ("warm_2800k",  1.28,  38.0, M["rim_warm_2800k"], (1.0, 0.48, 0.10), "hotwater"),
    ):
        sy = -0.45
        sz = 1.15
        # Vertical SkyPanel / Strip array housing
        std.rbox(f"split_bank_housing_{side}", (0.38, 0.16, 1.68), (sx, sy, sz),
                 mat=M["truss_black"], parent=root, rot=(0, 0, math.radians(yaw_deg)), bev=0.003)
        # Glowing bi-chromatic LED emitter panel
        std.rbox(f"split_bank_emitter_{side}", (0.34, 0.025, 1.60),
                 (sx - math.sin(math.radians(yaw_deg)) * 0.08, sy + math.cos(math.radians(yaw_deg)) * 0.08, sz),
                 mat=mat_em, parent=root, rot=(0, 0, math.radians(yaw_deg)), bev=0.002)
        # Floor up-light bar grazing the cyclorama cove in matching cool/warm tone
        std.rbox(f"split_cove_bar_{side}", (1.20, 0.08, 0.06), (sx * 0.55, 0.65, 0.06),
                 mat=mat_em, parent=root, bev=0.002)
        cyl_axis(f"split_stand_{side}", 0.018, sz, (sx, sy, sz / 2.0), M["chrome"], root, axis="Z", verts=16)

        # Real Blender Area Light aimed at hero machine flank + cove
        target = Vector((0, -0.05, 0.80))
        l_pos = Vector((sx, sy, sz))
        l_rot = (target - l_pos).to_track_quat("-Z", "Y").to_euler()
        add_light(f"split_rim_{side}_light", "AREA", l_pos, l_rot,
                  energy=280.0, color=col_rgb, size=0.36, size_y=1.60, parent=root)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building rig_light_studio (3 variants)...")
    r_dark  = build_keynote_dark_cyclorama_sweep(-3.80, M)
    r_white = build_high_key_white_engineering_stage(0.00, M)
    r_split = build_dramatic_split_warm_cool_stage(3.80, M)
    roots = [r_dark, r_white, r_split]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total rig_light_studio tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("rig_light_studio", roots, here=HERE,
                    proof_views=((-26, 15), (0, 9), (26, 16)),
                    res=720, samples=48, extra_dist=0.92)
    elapsed = time.time() - t0
    print(f"FINISHED rig_light_studio: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
