"""AVITOR Standard Kit: access_panel (Tier 3 building fabric, asset #21).
Architectural wall and ceiling access panels.

Variants:
  1. beaded_frame: Flush plasterboard ceiling/wall access hatch (600x600 mm clear opening)
     with perforated galvanized beaded frame for plaster skim, concealed touch push-latches,
     taped feathered edge, and aircraft cable safety retaining stay.
  2. picture_frame: Visible white powder-coated 25mm steel picture frame (450x450 mm clear opening)
     with square budget key lock, flush steel door leaf, continuous pivot hinge, and acoustic foam gasket.
  3. fire_rated: 2-hour fire & acoustic rated ceiling hatch (600x600 mm clear opening) with deep
     mineral wool core, continuous intumescent graphite fire seals, safety retaining scissor arm,
     and Europrofile cylinder cam lock with 3-point latching tongues.

Sources:
  - Profab 1000 Series / 4000 Series Fire Rated Access Panels (BS 476: Part 22: 1987 / EN 1364-2).
  - Ceildoor Beaded Frame & Picture Frame Technical Datasheets.
  - Bilco UK Ceiling Access Doors Architectural Specifications.

Origin: (0, 0, 0) at bottom centre of frame. Front face at Y = 0, facing -Y.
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
    m_powder_white = std._principled("ap_powder_white", S("#F5F5F3"), rough=0.30, noise=0.03)
    m_powder_warm = std._principled("ap_powder_warm", S("#ECE9E2"), rough=0.34, noise=0.03)
    m_galv = std.M("galvanized")
    m_steel = std.M("steel_brushed")
    m_stainless = std.M("stainless")
    m_chrome = std.M("chrome")
    m_brass = std.M("brass")
    m_rubber = std.M("rubber")
    m_black = std.M("black_plastic")

    m_gypsum_face = std._principled("ap_gypsum_face", S("#F3F2ED"), rough=0.88, noise=0.04)
    m_gypsum_core = std._principled("ap_gypsum_core", S("#E2E0D8"), rough=0.92, noise=0.14, bump=0.05)
    m_mineral_wool = std._principled("ap_mineral_wool", S("#B6A275"), rough=0.85, noise=0.18, bump=0.12)
    m_graphite_seal = std._principled("ap_graphite_seal", S("#1C1C1F"), rough=0.65, noise=0.08, bump=0.06)
    m_cert_label = std._principled("ap_cert_label", S("#D0D3D6"), rough=0.22, metal=0.85, noise=0.02)
    m_cable = std._principled("ap_retaining_cable", S("#B5B9BD"), rough=0.35, metal=0.9, noise=0.08)

    return dict(
        powder_white=m_powder_white,
        powder_warm=m_powder_warm,
        galv=m_galv,
        steel=m_steel,
        stainless=m_stainless,
        chrome=m_chrome,
        brass=m_brass,
        rubber=m_rubber,
        black=m_black,
        gypsum_face=m_gypsum_face,
        gypsum_core=m_gypsum_core,
        mineral_wool=m_mineral_wool,
        graphite_seal=m_graphite_seal,
        cert_label=m_cert_label,
        cable=m_cable,
    )

# ---------------------------------------------------------------- Variant 1: beaded_frame
def build_beaded_frame(cx, M):
    """Variant 1: flush plasterboard ceiling/wall access hatch (600x600 mm clear opening).
    Perforated galvanized beaded frame, concealed touch push-latches, taped edge, safety retaining wire.
    """
    root = std.root("access_panel__beaded_frame", loc=(cx, 0, 0))

    # Clear opening: 600 x 600 mm
    W_clear = 0.600
    H_clear = 0.600
    depth_frame = 0.050
    flange_w = 0.030
    frame_th = 0.0015
    z_mid = H_clear / 2.0 + 0.025  # Grounded with frame bottom at z = 0.025

    # 1. Main outer frame channel (Z-profile / beaded frame profile)
    # Outer frame box with clear opening
    w_out = W_clear + 2 * 0.015
    h_out = H_clear + 2 * 0.015

    # Frame outer side jambs, header, sill
    # Top & bottom frame rails
    std.rbox("bead_frame_bot", (w_out, depth_frame, 0.015), (0, depth_frame / 2.0, z_mid - H_clear / 2.0 - 0.0075),
             mat=M["galv"], parent=root, bev=0.001)
    std.rbox("bead_frame_top", (w_out, depth_frame, 0.015), (0, depth_frame / 2.0, z_mid + H_clear / 2.0 + 0.0075),
             mat=M["galv"], parent=root, bev=0.001)
    # Left & right frame stiles
    std.rbox("bead_frame_left", (0.015, depth_frame, H_clear), (-W_clear / 2.0 - 0.0075, depth_frame / 2.0, z_mid),
             mat=M["galv"], parent=root, bev=0.001)
    std.rbox("bead_frame_right", (0.015, depth_frame, H_clear), (W_clear / 2.0 + 0.0075, depth_frame / 2.0, z_mid),
             mat=M["galv"], parent=root, bev=0.001)

    # 2. Perforated Beaded Flange (25 mm wide outward flange on face for plaster skim keying)
    # Flanges project outward at Y = 0
    flange_th = 0.0012
    # Bottom & top flange
    std.rbox("bead_flange_bot", (W_clear + 2 * flange_w + 0.030, flange_th, flange_w),
             (0, -flange_th / 2.0, z_mid - H_clear / 2.0 - flange_w / 2.0), mat=M["galv"], parent=root, bev=0.0005)
    std.rbox("bead_flange_top", (W_clear + 2 * flange_w + 0.030, flange_th, flange_w),
             (0, -flange_th / 2.0, z_mid + H_clear / 2.0 + flange_w / 2.0), mat=M["galv"], parent=root, bev=0.0005)
    # Left & right flange
    std.rbox("bead_flange_left", (flange_w, flange_th, H_clear),
             (-W_clear / 2.0 - flange_w / 2.0, -flange_th / 2.0, z_mid), mat=M["galv"], parent=root, bev=0.0005)
    std.rbox("bead_flange_right", (flange_w, flange_th, H_clear),
             (W_clear / 2.0 + flange_w / 2.0, -flange_th / 2.0, z_mid), mat=M["galv"], parent=root, bev=0.0005)

    # Skim bead keying perforations (rows of perforated holes along flange)
    # Simulated with raised perforated bead punching dots
    for step in range(-8, 9, 2):
        px = step * 0.032
        cyl_axis(f"bead_hole_bot_{step}", 0.004, 0.002, (px, -0.0005, z_mid - H_clear / 2.0 - flange_w / 2.0),
                 M["black"], root, axis="Y", verts=8)
        cyl_axis(f"bead_hole_top_{step}", 0.004, 0.002, (px, -0.0005, z_mid + H_clear / 2.0 + flange_w / 2.0),
                 M["black"], root, axis="Y", verts=8)
    for step in range(-8, 9, 2):
        pz = z_mid + step * 0.032
        cyl_axis(f"bead_hole_l_{step}", 0.004, 0.002, (-W_clear / 2.0 - flange_w / 2.0, -0.0005, pz),
                 M["black"], root, axis="Y", verts=8)
        cyl_axis(f"bead_hole_r_{step}", 0.004, 0.002, (W_clear / 2.0 + flange_w / 2.0, -0.0005, pz),
                 M["black"], root, axis="Y", verts=8)

    # 3. Door Leaf Assembly (flush plasterboard tray)
    # Clear gap: 2 mm perimeter reveal gap
    gap = 0.002
    w_door = W_clear - 2 * gap
    h_door = H_clear - 2 * gap
    door_depth = 0.025

    # Door metal perimeter tray (galvanized sheet tray holding plasterboard)
    std.rbox("door_tray_back", (w_door, 0.0015, h_door), (0, door_depth - 0.001, z_mid),
             mat=M["galv"], parent=root, bev=0.0005)
    # Perimeter lips of door tray
    std.rbox("door_lip_bot", (w_door, door_depth, 0.0015), (0, door_depth / 2.0, z_mid - h_door / 2.0 + 0.001),
             mat=M["galv"], parent=root, bev=0.0005)
    std.rbox("door_lip_top", (w_door, door_depth, 0.0015), (0, door_depth / 2.0, z_mid + h_door / 2.0 - 0.001),
             mat=M["galv"], parent=root, bev=0.0005)
    std.rbox("door_lip_l", (0.0015, door_depth, h_door), (-w_door / 2.0 + 0.001, door_depth / 2.0, z_mid),
             mat=M["galv"], parent=root, bev=0.0005)
    std.rbox("door_lip_r", (0.0015, door_depth, h_door), (w_door / 2.0 - 0.001, door_depth / 2.0, z_mid),
             mat=M["galv"], parent=root, bev=0.0005)

    # 12.5 mm Plasterboard Door Infill
    pb_thick = 0.0125
    std.rbox("door_plasterboard_face", (w_door - 0.004, pb_thick, h_door - 0.004),
             (0, pb_thick / 2.0, z_mid), mat=M["gypsum_face"], parent=root, bev=0.001)

    # Taped feathered edge joint rebate simulation around door perimeter
    std.rbox("taped_edge_feather", (w_door - 0.008, 0.0008, h_door - 0.008),
             (0, 0.0004, z_mid), mat=M["powder_warm"], parent=root, bev=0.0005)

    # 4. Concealed Touch Push-Latches (mini push-to-open latches mounted in frame cavity)
    # Dual touch catches on non-hinge side (e.g. top or right side)
    for lz in (z_mid - 0.180, z_mid + 0.180):
        # Latch body on frame inside
        std.rbox(f"touch_catch_body_{lz:.2f}", (0.018, 0.035, 0.014),
                 (W_clear / 2.0 - 0.012, 0.022, lz), mat=M["black"], parent=root, bev=0.001)
        # Spring striker pin on door leaf
        cyl_axis(f"touch_catch_pin_{lz:.2f}", 0.003, 0.014, (W_clear / 2.0 - 0.006, 0.012, lz),
                 M["stainless"], root, axis="Y", verts=12)

    # 5. Concealed Pivot Hinge Pins (bottom or left edge)
    for hz in (z_mid - H_clear / 2.0 + 0.040, z_mid + H_clear / 2.0 - 0.040):
        cyl_axis(f"pivot_pin_{hz:.2f}", 0.004, 0.022, (-W_clear / 2.0 + 0.004, 0.016, hz),
                 M["stainless"], root, axis="Z", verts=16)
        std.rbox(f"pivot_bracket_{hz:.2f}", (0.012, 0.016, 0.018), (-W_clear / 2.0 + 0.004, 0.016, hz),
                 mat=M["galv"], parent=root, bev=0.001)

    # 6. Safety Retaining Cable Stay (flexible galvanized aircraft cable with carabiner / eyelet)
    # Anchor bracket on frame
    std.rbox("retain_bracket_frame", (0.015, 0.020, 0.025), (0.150, depth_frame - 0.005, z_mid + 0.220),
             mat=M["galv"], parent=root, bev=0.001)
    cyl_axis("retain_eyelet_frame", 0.006, 0.004, (0.150, depth_frame - 0.005, z_mid + 0.220),
             M["stainless"], root, axis="X", verts=16)
    # Anchor bracket on door
    std.rbox("retain_bracket_door", (0.015, 0.015, 0.025), (0.150, door_depth + 0.004, z_mid + 0.120),
             mat=M["galv"], parent=root, bev=0.001)
    # Braided wire rope connecting the two
    pts_cable = [
        Vector((0.150, depth_frame - 0.005, z_mid + 0.220)),
        Vector((0.155, depth_frame + 0.015, z_mid + 0.170)),
        Vector((0.150, door_depth + 0.004, z_mid + 0.120)),
    ]
    std.tube("safety_retaining_wire", pts_cable, r=0.0015, mat=M["cable"], parent=root)
    # Quick-release carabiner clip
    std.rbox("safety_carabiner", (0.008, 0.022, 0.012), (0.150, depth_frame + 0.008, z_mid + 0.180),
             mat=M["chrome"], parent=root, bev=0.001)

    # 7. Rear Mounting Lugs (perforated fixing tabs on frame exterior for stud fixing)
    for lx, ly, lz, rot_y in (
        (-W_clear / 2.0 - 0.015, 0.035, z_mid - 0.150, 0),
        (-W_clear / 2.0 - 0.015, 0.035, z_mid + 0.150, 0),
        (W_clear / 2.0 + 0.015, 0.035, z_mid - 0.150, 0),
        (W_clear / 2.0 + 0.015, 0.035, z_mid + 0.150, 0),
    ):
        std.rbox(f"mount_lug_{lz:.2f}_{lx:.2f}", (0.025, 0.002, 0.040), (lx, ly, lz),
                 mat=M["galv"], parent=root, bev=0.001)
        cyl_axis(f"mount_hole_{lz:.2f}_{lx:.2f}", 0.003, 0.004, (lx, ly, lz), M["black"], root, axis="Y", verts=10)

    return root

# ---------------------------------------------------------------- Variant 2: picture_frame
def build_picture_frame(cx, M):
    """Variant 2: visible white powder-coated 25mm steel picture frame (450x450 mm clear opening).
    Square budget key lock, flush steel door leaf, continuous pivot hinge, and acoustic foam gasket.
    """
    root = std.root("access_panel__picture_frame", loc=(cx, 0, 0))

    # Clear opening: 450 x 450 mm
    W_clear = 0.450
    H_clear = 0.450
    depth_frame = 0.045
    flange_w = 0.025
    z_mid = H_clear / 2.0 + 0.025

    # 1. Outer Frame Body (fabricated 1.2 mm zintec steel box)
    w_out = W_clear + 2 * 0.012
    h_out = H_clear + 2 * 0.012

    # Frame rails & stiles
    std.rbox("pf_frame_bot", (w_out, depth_frame, 0.012), (0, depth_frame / 2.0, z_mid - H_clear / 2.0 - 0.006),
             mat=M["powder_white"], parent=root, bev=0.001)
    std.rbox("pf_frame_top", (w_out, depth_frame, 0.012), (0, depth_frame / 2.0, z_mid + H_clear / 2.0 + 0.006),
             mat=M["powder_white"], parent=root, bev=0.001)
    std.rbox("pf_frame_left", (0.012, depth_frame, H_clear), (-W_clear / 2.0 - 0.006, depth_frame / 2.0, z_mid),
             mat=M["powder_white"], parent=root, bev=0.001)
    std.rbox("pf_frame_right", (0.012, depth_frame, H_clear), (W_clear / 2.0 + 0.006, depth_frame / 2.0, z_mid),
             mat=M["powder_white"], parent=root, bev=0.001)

    # 2. Visible 25 mm Picture Frame Picture Flange (bevelled picture frame border on face)
    flange_th = 0.002
    w_flange = W_clear + 2 * flange_w
    h_flange = H_clear + 2 * flange_w

    std.rbox("pf_flange_bot", (w_flange, flange_th, flange_w),
             (0, -flange_th / 2.0, z_mid - H_clear / 2.0 - flange_w / 2.0), mat=M["powder_white"], parent=root, bev=0.001)
    std.rbox("pf_flange_top", (w_flange, flange_th, flange_w),
             (0, -flange_th / 2.0, z_mid + H_clear / 2.0 + flange_w / 2.0), mat=M["powder_white"], parent=root, bev=0.001)
    std.rbox("pf_flange_left", (flange_w, flange_th, H_clear),
             (-W_clear / 2.0 - flange_w / 2.0, -flange_th / 2.0, z_mid), mat=M["powder_white"], parent=root, bev=0.001)
    std.rbox("pf_flange_right", (flange_w, flange_th, H_clear),
             (W_clear / 2.0 + flange_w / 2.0, -flange_th / 2.0, z_mid), mat=M["powder_white"], parent=root, bev=0.001)

    # Mitred corner joint lines for picture frame realism
    for sx, sz in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        std.rbox(f"pf_mitre_{sx}_{sz}", (0.001, 0.0025, flange_w * 1.3),
                 (sx * (W_clear / 2.0 + flange_w / 2.0), -flange_th / 2.0, z_mid + sz * (H_clear / 2.0 + flange_w / 2.0)),
                 mat=M["steel"], parent=root, rot=(0, sx * sz * math.pi / 4.0, 0), bev=0.0003)

    # 3. Acoustic Foam Rebate Gasket (continuous black closed-cell foam strip in frame rebate)
    std.rbox("pf_gasket_bot", (W_clear, 0.003, 0.006), (0, 0.004, z_mid - H_clear / 2.0 + 0.003),
             mat=M["rubber"], parent=root, bev=0.0005)
    std.rbox("pf_gasket_top", (W_clear, 0.003, 0.006), (0, 0.004, z_mid + H_clear / 2.0 - 0.003),
             mat=M["rubber"], parent=root, bev=0.0005)
    std.rbox("pf_gasket_l", (0.006, 0.003, H_clear), (-W_clear / 2.0 + 0.003, 0.004, z_mid),
             mat=M["rubber"], parent=root, bev=0.0005)
    std.rbox("pf_gasket_r", (0.006, 0.003, H_clear), (W_clear / 2.0 - 0.003, 0.004, z_mid),
             mat=M["rubber"], parent=root, bev=0.0005)

    # 4. Flush Steel Door Leaf (442 x 442 mm, 15 mm tray with return folds)
    gap = 0.0015
    w_door = W_clear - 2 * gap
    h_door = H_clear - 2 * gap
    door_th = 0.015

    # Door face sheet
    std.rbox("pf_door_face", (w_door, 0.0015, h_door), (0, -0.0005, z_mid), mat=M["powder_white"], parent=root, bev=0.0008)
    # Door tray side return flanges
    std.rbox("pf_door_top_return", (w_door - 0.002, door_th, 0.0015), (0, door_th / 2.0, z_mid + h_door / 2.0 - 0.001),
             mat=M["powder_white"], parent=root, bev=0.0005)
    std.rbox("pf_door_bot_return", (w_door - 0.002, door_th, 0.0015), (0, door_th / 2.0, z_mid - h_door / 2.0 + 0.001),
             mat=M["powder_white"], parent=root, bev=0.0005)
    std.rbox("pf_door_l_return", (0.0015, door_th, h_door - 0.002), (-w_door / 2.0 + 0.001, door_th / 2.0, z_mid),
             mat=M["powder_white"], parent=root, bev=0.0005)
    std.rbox("pf_door_r_return", (0.0015, door_th, h_door - 0.002), (w_door / 2.0 - 0.001, door_th / 2.0, z_mid),
             mat=M["powder_white"], parent=root, bev=0.0005)

    # 5. Square Budget Key Lock
    # Centered vertically on right stile, 35 mm in from door edge
    lx = w_door / 2.0 - 0.035
    ly = -0.001
    lz = z_mid

    # Chrome outer escutcheon collar
    cyl_axis("budget_lock_escutcheon", 0.011, 0.002, (lx, ly, lz), M["chrome"], root, axis="Y", verts=24, bev=0.0004)
    # Inner black escutcheon disc
    cyl_axis("budget_lock_inner_disc", 0.008, 0.0025, (lx, ly + 0.0005, lz), M["black"], root, axis="Y", verts=24)
    # Standard 7 mm square budget key recess socket
    std.rbox("budget_lock_sq_socket", (0.007, 0.004, 0.007), (lx, ly + 0.002, lz), mat=M["steel"], parent=root, bev=0.0003)

    # Reverse cam mechanism: lock housing & rotating steel cam tongue
    std.rbox("budget_lock_body", (0.024, 0.022, 0.028), (lx, door_th + 0.010, lz), mat=M["galv"], parent=root, bev=0.001)
    # Steel cam latch tongue engaging behind frame rebate
    std.rbox("budget_lock_cam", (0.040, 0.003, 0.016), (lx + 0.015, door_th + 0.012, lz), mat=M["steel"], parent=root, bev=0.0005)

    # 6. Continuous Pivot Hinge (on left jamb)
    for pz in (z_mid - 0.160, z_mid, z_mid + 0.160):
        cyl_axis(f"pf_hinge_barrel_{pz:.2f}", 0.0035, 0.030, (-w_door / 2.0 + 0.002, door_th / 2.0, pz),
                 M["stainless"], root, axis="Z", verts=16, bev=0.0005)
        std.rbox(f"pf_hinge_leaf_{pz:.2f}", (0.008, 0.012, 0.028), (-w_door / 2.0 + 0.004, door_th / 2.0, pz),
                 mat=M["galv"], parent=root, bev=0.0005)

    # 7. Internal Door Stiffener Channel (hat channel across rear of door leaf)
    std.rbox("pf_door_stiffener", (0.040, 0.012, h_door - 0.060), (0, door_th / 2.0, z_mid),
             mat=M["galv"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 3: fire_rated
def build_fire_rated(cx, M):
    """Variant 3: 2-hour fire & acoustic rated ceiling hatch (600x600 mm clear opening).
    Deep mineral wool core, continuous intumescent graphite fire seals, safety retaining scissor arm,
    and Europrofile cylinder cam lock with 3-point latching tongues.
    """
    root = std.root("access_panel__fire_rated", loc=(cx, 0, 0))

    # Clear opening: 600 x 600 mm
    W_clear = 0.600
    H_clear = 0.600
    depth_frame = 0.075
    flange_w = 0.025
    z_mid = H_clear / 2.0 + 0.025

    # 1. Heavy-duty 1.5 mm zintec steel structural frame (depth 75 mm)
    w_out = W_clear + 2 * 0.018
    h_out = H_clear + 2 * 0.018

    std.rbox("fr_frame_bot", (w_out, depth_frame, 0.018), (0, depth_frame / 2.0, z_mid - H_clear / 2.0 - 0.009),
             mat=M["powder_warm"], parent=root, bev=0.001)
    std.rbox("fr_frame_top", (w_out, depth_frame, 0.018), (0, depth_frame / 2.0, z_mid + H_clear / 2.0 + 0.009),
             mat=M["powder_warm"], parent=root, bev=0.001)
    std.rbox("fr_frame_left", (0.018, depth_frame, H_clear), (-W_clear / 2.0 - 0.009, depth_frame / 2.0, z_mid),
             mat=M["powder_warm"], parent=root, bev=0.001)
    std.rbox("fr_frame_right", (0.018, depth_frame, H_clear), (W_clear / 2.0 + 0.009, depth_frame / 2.0, z_mid),
             mat=M["powder_warm"], parent=root, bev=0.001)

    # 2. Picture Flange on Face
    flange_th = 0.002
    w_flange = W_clear + 2 * flange_w
    h_flange = H_clear + 2 * flange_w

    std.rbox("fr_flange_bot", (w_flange, flange_th, flange_w),
             (0, -flange_th / 2.0, z_mid - H_clear / 2.0 - flange_w / 2.0), mat=M["powder_warm"], parent=root, bev=0.001)
    std.rbox("fr_flange_top", (w_flange, flange_th, flange_w),
             (0, -flange_th / 2.0, z_mid + H_clear / 2.0 + flange_w / 2.0), mat=M["powder_warm"], parent=root, bev=0.001)
    std.rbox("fr_flange_left", (flange_w, flange_th, H_clear),
             (-W_clear / 2.0 - flange_w / 2.0, -flange_th / 2.0, z_mid), mat=M["powder_warm"], parent=root, bev=0.001)
    std.rbox("fr_flange_right", (flange_w, flange_th, H_clear),
             (W_clear / 2.0 + flange_w / 2.0, -flange_th / 2.0, z_mid), mat=M["powder_warm"], parent=root, bev=0.001)

    # 3. Dual Fire & Acoustic Seals in Frame Rebate
    # Layer 1: Intumescent graphite seal strip (15 x 2 mm charcoal black strip)
    std.rbox("fr_graphite_bot", (W_clear, 0.002, 0.015), (0, 0.012, z_mid - H_clear / 2.0 + 0.0075),
             mat=M["graphite_seal"], parent=root, bev=0.0003)
    std.rbox("fr_graphite_top", (W_clear, 0.002, 0.015), (0, 0.012, z_mid + H_clear / 2.0 - 0.0075),
             mat=M["graphite_seal"], parent=root, bev=0.0003)
    std.rbox("fr_graphite_l", (0.015, 0.002, H_clear), (-W_clear / 2.0 + 0.0075, 0.012, z_mid),
             mat=M["graphite_seal"], parent=root, bev=0.0003)
    std.rbox("fr_graphite_r", (0.015, 0.002, H_clear), (W_clear / 2.0 - 0.0075, 0.012, z_mid),
             mat=M["graphite_seal"], parent=root, bev=0.0003)

    # Layer 2: Hollow bulb acoustic smoke rubber seal
    std.rbox("fr_acoustic_bulb_bot", (W_clear, 0.004, 0.006), (0, 0.006, z_mid - H_clear / 2.0 + 0.003),
             mat=M["rubber"], parent=root, bev=0.0005)
    std.rbox("fr_acoustic_bulb_top", (W_clear, 0.004, 0.006), (0, 0.006, z_mid + H_clear / 2.0 - 0.003),
             mat=M["rubber"], parent=root, bev=0.0005)
    std.rbox("fr_acoustic_bulb_l", (0.006, 0.004, H_clear), (-W_clear / 2.0 + 0.003, 0.006, z_mid),
             mat=M["rubber"], parent=root, bev=0.0005)
    std.rbox("fr_acoustic_bulb_r", (0.006, 0.004, H_clear), (W_clear / 2.0 - 0.003, 0.006, z_mid),
             mat=M["rubber"], parent=root, bev=0.0005)

    # 4. Deep Insulated Door Tray (590 x 590 x 50 mm)
    gap = 0.002
    w_door = W_clear - 2 * gap
    h_door = H_clear - 2 * gap
    door_depth = 0.050

    # Front outer steel skin
    std.rbox("fr_door_front_skin", (w_door, 0.0018, h_door), (0, -0.0005, z_mid),
             mat=M["powder_warm"], parent=root, bev=0.0008)
    # Rear inner steel backing pan
    std.rbox("fr_door_back_pan", (w_door - 0.004, 0.0015, h_door - 0.004), (0, door_depth - 0.001, z_mid),
             mat=M["galv"], parent=root, bev=0.0005)
    # Perimeter return walls of tray
    std.rbox("fr_door_top_wall", (w_door - 0.002, door_depth, 0.0015), (0, door_depth / 2.0, z_mid + h_door / 2.0 - 0.001),
             mat=M["galv"], parent=root, bev=0.0005)
    std.rbox("fr_door_bot_wall", (w_door - 0.002, door_depth, 0.0015), (0, door_depth / 2.0, z_mid - h_door / 2.0 + 0.001),
             mat=M["galv"], parent=root, bev=0.0005)
    std.rbox("fr_door_l_wall", (0.0015, door_depth, h_door - 0.002), (-w_door / 2.0 + 0.001, door_depth / 2.0, z_mid),
             mat=M["galv"], parent=root, bev=0.0005)
    std.rbox("fr_door_r_wall", (0.0015, door_depth, h_door - 0.002), (w_door / 2.0 - 0.001, door_depth / 2.0, z_mid),
             mat=M["galv"], parent=root, bev=0.0005)

    # Dense High-Temperature Mineral Wool Insulation Core (46 mm thick)
    std.rbox("fr_mineral_wool_core", (w_door - 0.008, 0.046, h_door - 0.008),
             (0, door_depth / 2.0, z_mid), mat=M["mineral_wool"], parent=root, bev=0.001)

    # 5. Europrofile Cam Lock & 3-Point Locking System
    lx = w_door / 2.0 - 0.045
    ly = -0.001
    lz = z_mid

    # Europrofile cylinder escutcheon on face
    cyl_axis("euro_esc_top", 0.008, 0.002, (lx, ly, lz + 0.005), M["chrome"], root, axis="Y", verts=20, bev=0.0004)
    std.rbox("euro_esc_body", (0.012, 0.002, 0.018), (lx, ly, lz - 0.004), mat=M["chrome"], parent=root, bev=0.0004)
    # Euro cylinder brass keyway core
    cyl_axis("euro_keyway_core", 0.006, 0.0025, (lx, ly + 0.0005, lz + 0.005), M["brass"], root, axis="Y", verts=16)
    std.rbox("euro_keyslot", (0.0015, 0.003, 0.012), (lx, ly + 0.001, lz + 0.002), mat=M["black"], parent=root, bev=0.0002)

    # Reverse 3-point drive mechanism box
    std.rbox("fr_lock_gearbox", (0.035, 0.024, 0.060), (lx, door_depth + 0.012, lz), mat=M["galv"], parent=root, bev=0.001)
    # Central rotating latch cam (side tongue)
    std.rbox("fr_latch_tongue_side", (0.038, 0.004, 0.018), (lx + 0.022, door_depth + 0.012, lz),
             mat=M["steel"], parent=root, bev=0.0008)
    # Top & bottom vertical locking shoot-bolts (steel rods connecting to top and bottom frame catches)
    cyl_axis("fr_bolt_rod_top", 0.004, h_door / 2.0 - 0.050, (lx, door_depth + 0.012, z_mid + h_door / 4.0),
             M["steel"], root, axis="Z", verts=12)
    cyl_axis("fr_bolt_rod_bot", 0.004, h_door / 2.0 - 0.050, (lx, door_depth + 0.012, z_mid - h_door / 4.0),
             M["steel"], root, axis="Z", verts=12)
    # Top & bottom bolt guide brackets
    std.rbox("fr_guide_bracket_top", (0.018, 0.015, 0.020), (lx, door_depth + 0.010, z_mid + h_door / 2.0 - 0.030),
             mat=M["galv"], parent=root, bev=0.0005)
    std.rbox("fr_guide_bracket_bot", (0.018, 0.015, 0.020), (lx, door_depth + 0.010, z_mid - h_door / 2.0 + 0.030),
             mat=M["galv"], parent=root, bev=0.0005)

    # 6. Safety Retaining Scissor Stay Arm (heavy articulated steel arm to prevent door dropping)
    ax_frame = -0.180
    ay_frame = depth_frame - 0.008
    az_frame = z_mid + 0.200

    std.rbox("scissor_bracket_frame", (0.020, 0.025, 0.035), (ax_frame, ay_frame, az_frame),
             mat=M["galv"], parent=root, bev=0.001)
    std.rbox("scissor_arm_1", (0.004, 0.080, 0.014), (ax_frame, ay_frame + 0.035, az_frame - 0.040),
             mat=M["steel"], parent=root, rot=(math.pi / 4.0, 0, 0), bev=0.0005)
    std.rbox("scissor_arm_2", (0.004, 0.080, 0.014), (ax_frame, ay_frame + 0.035, az_frame - 0.120),
             mat=M["steel"], parent=root, rot=(-math.pi / 4.0, 0, 0), bev=0.0005)
    cyl_axis("scissor_pivot_joint", 0.005, 0.010, (ax_frame, ay_frame + 0.065, az_frame - 0.080),
             M["stainless"], root, axis="X", verts=12)
    std.rbox("scissor_bracket_door", (0.020, 0.020, 0.030), (ax_frame, door_depth + 0.008, z_mid + 0.040),
             mat=M["galv"], parent=root, bev=0.001)

    # 7. Heavy Continuous Stainless Steel Piano Hinge (left stile)
    cyl_axis("fr_piano_hinge_rod", 0.004, H_clear - 0.040, (-w_door / 2.0 + 0.002, door_depth / 2.0, z_mid),
             M["stainless"], root, axis="Z", verts=20, bev=0.0005)
    for pz in range(-5, 6):
        z_knuckle = z_mid + pz * 0.050
        cyl_axis(f"fr_hinge_knuckle_{pz}", 0.006, 0.024, (-w_door / 2.0 + 0.002, door_depth / 2.0, z_knuckle),
                 M["stainless"], root, axis="Z", verts=16, bev=0.0005)

    # 8. Fire Rating Certification & Identification Data Plate (on rear door pan)
    std.rbox("fr_cert_plate", (0.090, 0.001, 0.050), (0.050, door_depth + 0.0005, z_mid + 0.180),
             mat=M["cert_label"], parent=root, bev=0.0005)
    # Text lines on plate simulated with fine contrasting embossing
    std.rbox("fr_cert_line1", (0.070, 0.0012, 0.004), (0.050, door_depth + 0.001, z_mid + 0.192),
             mat=M["black"], parent=root)
    std.rbox("fr_cert_line2", (0.060, 0.0012, 0.003), (0.050, door_depth + 0.001, z_mid + 0.182),
             mat=M["black"], parent=root)
    std.rbox("fr_cert_line3", (0.065, 0.0012, 0.003), (0.050, door_depth + 0.001, z_mid + 0.172),
             mat=M["black"], parent=root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building access_panel (3 variants)...")
    r_beaded  = build_beaded_frame(-0.85, M)
    r_picture = build_picture_frame(0.00, M)
    r_fire    = build_fire_rated(0.85, M)
    roots = [r_beaded, r_picture, r_fire]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total access_panel tris across all 3 variants: {total_tris}")

    # Studio proof camera: 3/4 front, front elevation, 3/4 back showing rear hardware/insulation
    t0 = time.time()
    st = std.finish("access_panel", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.05)
    elapsed = time.time() - t0
    print(f"FINISHED access_panel: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
