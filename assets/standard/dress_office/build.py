"""AVITOR Standard Kit: dress_office (Tier 5 B4 Interior Dressing Packs, asset #139).
Curated office, architectural studio & clinical desk dressing groups: dual-monitor developer setup, executive archival binder stack, conference table hospitality kit.

Variants:
  - dual_monitor_developer_setup:    Articulated dual-arm 27" ultrathin widescreen monitor array (1280 x 560 x 555 mm),
                                     anodized aluminum laptop riser with open 14" ultrabook, mechanical keyboard,
                                     ergonomic vertical mouse, and wool felt desk mat.
  - executive_archival_binder_stack: Architectural shelf/credenza cluster (940 x 360 x 460 mm) of A4 lever-arch ring
                                     binders, vertical magazine file boxes, walnut architectural material sample board
                                     tray (terrazzo/stone/brass/oak swatches), and mid-century brushed brass dome desk lamp.
  - conference_table_hospitality_kit: Boardroom center tray & blotter set (1060 x 440 x 265 mm) with borosilicate glass
                                     water carafes + tumblers, stacked porcelain espresso cups, wireless omnidirectional
                                     speakerphone puck, and stitched saddle-leather A4 notepad folios with brass pens.

Real dimensions:
  - dual_monitor_developer_setup:    1280 x 560 x 555 mm (Dual 27" 16:9 QHD panels 612 x 365 mm each, 900 x 400 mm felt mat).
  - executive_archival_binder_stack: 940 x 360 x 460 mm (ISO A4 lever-arch binders 80 x 285 x 318 mm, Ø280 x 450 mm brass lamp).
  - conference_table_hospitality_kit: 1060 x 440 x 265 mm (1.0L carafes Ø92 x 245 mm, Ø130 mm speakerphone puck, A4 leather folios).

Origin: (0, 0, 0) at bottom center of each group on desktop/tabletop surface. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402


def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=28, bev=0.0015, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)


def mats():
    S = std._srgb
    return dict(
        alu_space_grey=std._principled("office_alu_anodized_grey", S("#6E7278"), rough=0.26, metal=1.0, noise=0.04),
        alu_silver=std._principled("office_alu_anodized_silver", S("#C8CCD0"), rough=0.24, metal=1.0, noise=0.04),
        bezel_black=std._principled("office_bezel_matte_black", S("#141517"), rough=0.38, noise=0.04),
        screen_display=std._principled("office_ips_screen_active", S("#0E1724"), rough=0.08, coat=0.9, emis=S("#182A42"), emis_s=0.45, noise=0.0),
        felt_charcoal=std._principled("office_wool_felt_heather", S("#383B40"), rough=0.88, sheen=0.5, noise=0.12, bump=0.06),
        keycap_dark=std._principled("office_pbt_keycap_slate", S("#25282C"), rough=0.42, noise=0.04),
        keycap_accent=std._principled("office_pbt_keycap_terracotta", S("#C85A38"), rough=0.42, noise=0.04),
        binder_navy=std._principled("office_linen_binder_navy", S("#1F3044"), rough=0.65, sheen=0.25, noise=0.08, bump=0.04),
        binder_sage=std._principled("office_linen_binder_olive", S("#4E5B4C"), rough=0.65, sheen=0.25, noise=0.08, bump=0.04),
        binder_sand=std._principled("office_linen_binder_stone", S("#C9C2B4"), rough=0.62, sheen=0.25, noise=0.08, bump=0.04),
        paper_archival=std._principled("office_paper_ivory_stack", S("#F3EFE6"), rough=0.68, noise=0.05),
        walnut_wood=std._principled("office_walnut_american", S("#4A3020"), rough=0.36, coat=0.25, noise=0.07, bump=0.04),
        brass_lamp=std._principled("office_brass_spun_satin", S("#D0A64E"), rough=0.20, metal=1.0, noise=0.04),
        lamp_glow=std._principled("office_lamp_warm_emis", S("#FFE5B8"), rough=0.4, emis=S("#FFE2B0"), emis_s=6.0, noise=0.0),
        leather_cognac=std._principled("office_leather_saddle_cognac", S("#6E3B22"), rough=0.38, coat=0.2, sheen=0.2, noise=0.07, bump=0.04),
        leather_espresso=std._principled("office_leather_blotter_dark", S("#261B16"), rough=0.40, coat=0.2, noise=0.06, bump=0.04),
        glass_carafe=std._principled("office_borosilicate_glass", S("#F2F7FA"), rough=0.03, trans=0.88, coat=0.9, ior=1.48, noise=0.0),
        cork_stopper=std._principled("office_natural_cork", S("#B88E5A"), rough=0.78, noise=0.14, bump=0.08),
        porcelain_cup=std._principled("office_porcelain_warm_white", S("#F5F3EE"), rough=0.14, coat=0.8, noise=0.02),
        swatch_terrazzo=std._principled("office_swatch_terrazzo", S("#DCD4C6"), rough=0.30, coat=0.4, noise=0.12, bump=0.04),
        swatch_travertine=std._principled("office_swatch_travertine", S("#C8B89E"), rough=0.48, noise=0.10, bump=0.06),
        led_mute_green=std._principled("office_speaker_led_green", S("#28D860"), rough=0.3, emis=S("#28D860"), emis_s=5.0, noise=0.0),
        chrome=std.M("chrome"),
    )


# ---------------------------------------------------------------- Variant 1: Dual Monitor Developer Setup
def build_dual_monitor_developer_setup(x_off, M):
    """1280 x 560 x 555 mm articulated dual 27-inch QHD monitor rig, laptop stand + open 14" ultrabook, mech keyboard & vertical mouse."""
    root = std.root("dress_office__dual_monitor_developer_setup", loc=(x_off, 0, 0))

    # 1. Heather Charcoal Merino Wool Felt Desk Mat (900 x 400 x 4 mm) at Front-Center
    std.rbox("wool_felt_desk_mat", (0.900, 0.400, 0.004), (-0.080, -0.060, 0.002), mat=M["felt_charcoal"], parent=root, bev=0.0015)

    # 2. Heavy-Duty Dual Articulated Monitor Desk Clamp & Gas-Spring Arms at Rear (Y = +0.185 m)
    mx_post, my_post = -0.080, 0.185
    std.rbox("monitor_desk_clamp_base", (0.110, 0.095, 0.018), (mx_post, my_post, 0.009), mat=M["bezel_black"], parent=root, bev=0.003)
    cyl_axis("monitor_center_column", 0.020, 0.410, (mx_post, my_post, 0.215), mat=M["bezel_black"], parent=root, verts=24)
    cyl_axis("monitor_arm_collar", 0.025, 0.045, (mx_post, my_post, 0.355), mat=M["alu_space_grey"], parent=root, verts=24)

    # Articulated left and right gas-spring arms reaching out to the dual 27" monitors
    monitors = [
        (-0.375, 0.095, 0.375, math.radians(-11)),  # Left 27" monitor angled inward
        (0.215,  0.095, 0.375, math.radians(11)),   # Right 27" monitor angled inward
    ]
    for mi, (px, py, pz, yaw) in enumerate(monitors):
        # Articulated upper arm bar from central column to VESA plate
        arm_cx = (mx_post + px) / 2
        arm_cy = (my_post + py + 0.032) / 2
        arm_len = math.hypot(px - mx_post, (py + 0.032) - my_post)
        arm_ang = math.atan2((py + 0.032) - my_post, px - mx_post)
        std.rbox(f"monitor_gas_arm_{mi}", (arm_len, 0.028, 0.036), (arm_cx, arm_cy, 0.355),
                 mat=M["bezel_black"], parent=root, bev=0.004, rot=(0, 0, arm_ang))
        # VESA mount plate on back of monitor
        std.rbox(f"vesa_mount_plate_{mi}", (0.100, 0.014, 0.100), (px, py + 0.015, pz),
                 mat=M["bezel_black"], parent=root, bev=0.003, rot=(0, 0, yaw))
        # 27" Ultrathin QHD Monitor Chassis (612 x 18 x 362 mm)
        std.rbox(f"monitor_chassis_{mi}", (0.612, 0.018, 0.362), (px, py, pz),
                 mat=M["alu_space_grey"], parent=root, bev=0.004, rot=(0, 0, yaw))
        # Matte black slim front perimeter bezel
        std.rbox(f"monitor_bezel_{mi}", (0.608, 0.004, 0.358), (px, py - 0.008, pz),
                 mat=M["bezel_black"], parent=root, bev=0.001, rot=(0, 0, yaw))
        # Active anti-glare IPS panel face
        std.rbox(f"monitor_ips_panel_{mi}", (0.596, 0.002, 0.336), (px, py - 0.010, pz + 0.003),
                 mat=M["screen_display"], parent=root, rot=(0, 0, yaw))

    # Top-mounted 4K USB-C Webcam Bar on Left Primary Monitor
    std.rbox("webcam_body", (0.095, 0.032, 0.024), (-0.375, 0.088, 0.568),
             mat=M["bezel_black"], parent=root, bev=0.004, rot=(0, 0, math.radians(-11)))
    cyl_axis("webcam_lens_ring", 0.009, 0.006, (-0.375, 0.071, 0.568),
             mat=M["alu_silver"], parent=root, axis="Y", verts=20)

    # 3. Right Wing: Anodized Aluminum Cantilever Laptop Riser + Open 14" Pro Ultrabook (X = +0.460 m)
    lx, ly = 0.455, -0.025
    l_yaw = math.radians(22)
    # Z-shaped heavy aluminum stand base, angled pillar & cradle deck
    std.rbox("laptop_stand_base", (0.210, 0.210, 0.008), (lx, ly, 0.004), mat=M["alu_silver"], parent=root, bev=0.003, rot=(0, 0, l_yaw))
    std.rbox("laptop_stand_column", (0.140, 0.012, 0.135), (lx + 0.015, ly + 0.035, 0.068),
             mat=M["alu_silver"], parent=root, bev=0.003, rot=(math.radians(-20), 0, l_yaw))
    # Cradle deck & open 14" aluminum unibody laptop (312 x 221 mm) tilted at 18°
    deck_rot = Euler((math.radians(-18), 0, l_yaw), "XYZ")
    std.rbox("laptop_stand_cradle", (0.240, 0.200, 0.006), (lx, ly, 0.125), mat=M["alu_silver"], parent=root, bev=0.002, rot=deck_rot)
    std.rbox("ultrabook_lower_deck", (0.312, 0.221, 0.011), (lx, ly, 0.136), mat=M["alu_space_grey"], parent=root, bev=0.003, rot=deck_rot)
    std.rbox("ultrabook_key_well", (0.275, 0.105, 0.003), (lx - 0.005, ly + 0.018, 0.145), mat=M["keycap_dark"], parent=root, bev=0.001, rot=deck_rot)
    # Open 14" Retina display lid angled up at 75°
    lid_rot = Euler((math.radians(74), 0, l_yaw), "XYZ")
    std.rbox("ultrabook_screen_lid", (0.312, 0.215, 0.006), (lx + 0.038, ly + 0.092, 0.268), mat=M["alu_space_grey"], parent=root, bev=0.002, rot=lid_rot)
    std.rbox("ultrabook_display_glass", (0.300, 0.198, 0.002), (lx + 0.035, ly + 0.086, 0.268), mat=M["screen_display"], parent=root, rot=lid_rot)

    # 4. Front Keyboard Zone: Custom 75% Aluminum Mechanical Keyboard + Sculpted Ergonomic Vertical Mouse
    kx, ky = -0.145, -0.115
    # CNC machined aluminum keyboard case with 6° typing tilt
    kb_rot = (math.radians(-6), 0, 0)
    std.rbox("mech_keyboard_case", (0.325, 0.138, 0.026), (kx, ky, 0.017), mat=M["alu_space_grey"], parent=root, bev=0.004, rot=kb_rot)
    # Main PBT keycap cluster block + terracotta Esc & Enter accent keys + brass rotary knob
    std.rbox("mech_keycap_main_cluster", (0.298, 0.112, 0.012), (kx, ky, 0.032), mat=M["keycap_dark"], parent=root, bev=0.003, rot=kb_rot)
    std.rbox("mech_keycap_esc_accent", (0.018, 0.018, 0.014), (kx - 0.138, ky + 0.045, 0.038), mat=M["keycap_accent"], parent=root, bev=0.002, rot=kb_rot)
    std.rbox("mech_keycap_enter_accent", (0.036, 0.018, 0.014), (kx + 0.105, ky - 0.005, 0.033), mat=M["keycap_accent"], parent=root, bev=0.002, rot=kb_rot)
    cyl_axis("mech_keyboard_rotary_knob", 0.009, 0.014, (kx + 0.138, ky + 0.045, 0.038), mat=M["brass_lamp"], parent=root, verts=20)

    # Ergonomic 57°-Handshake Vertical Wireless Mouse at X = +0.115 m
    vx, vy = 0.115, -0.115
    std.rbox("vertical_mouse_base", (0.078, 0.120, 0.014), (vx, vy, 0.011), mat=M["alu_silver"], parent=root, bev=0.006, seg=3)
    std.rbox("vertical_mouse_fin", (0.046, 0.112, 0.068), (vx + 0.004, vy, 0.042),
             mat=M["bezel_black"], parent=root, bev=0.014, seg=4, rot=(0, math.radians(33), math.radians(-8)))
    cyl_axis("mouse_scroll_wheel", 0.011, 0.006, (vx + 0.018, vy - 0.038, 0.048),
             mat=M["alu_silver"], parent=root, rot=(0, math.radians(33), 0), verts=20)

    return root


# ---------------------------------------------------------------- Variant 2: Executive Archival Binder Stack
def build_executive_archival_binder_stack(x_off, M):
    """940 x 360 x 460 mm architectural studio shelf/credenza cluster: A4 lever-arch binders, magazine boxes, sample tray & brass lamp."""
    root = std.root("dress_office__executive_archival_binder_stack", loc=(x_off, 0, 0))

    # 1. Left Side: Row of 5 Upright ISO A4 Lever-Arch Ring Binders (80 x 285 x 318 mm) + 2 Magazine File Boxes
    binder_mats = [M["binder_navy"], M["binder_navy"], M["binder_sage"], M["binder_sage"], M["binder_sand"]]
    for bi in range(5):
        bx = -0.395 + bi * 0.082
        by = 0.015
        bmat = binder_mats[bi]
        # Front & Back rigid linen-bound covers + spine facing -Y
        std.rbox(f"binder_spine_{bi}", (0.078, 0.012, 0.318), (bx, by - 0.138, 0.159), mat=bmat, parent=root, bev=0.003)
        for sx in (-0.035, 0.035):
            std.rbox(f"binder_cover_{bi}_{sx:+.3f}", (0.006, 0.285, 0.318), (bx + sx, by, 0.159), mat=bmat, parent=root, bev=0.002)
        # Archival paper block inside binder
        std.rbox(f"binder_paper_block_{bi}", (0.062, 0.268, 0.302), (bx, by + 0.005, 0.155), mat=M["paper_archival"], parent=root, bev=0.002)
        # Spine label card + chrome finger pull ring (rado eye)
        std.rbox(f"binder_spine_label_{bi}", (0.054, 0.004, 0.115), (bx, by - 0.144, 0.215), mat=M["paper_archival"], parent=root, bev=0.001)
        std.torus(f"binder_finger_ring_{bi}", 0.013, 0.0025, (bx, by - 0.144, 0.075),
                  mat=M["chrome"], parent=root, rot=(math.pi / 2, 0, 0), major=24, minor=10)

    # 2 Matching Vertical Architectural Magazine / Catalogue File Boxes next to binders
    for fi in range(2):
        fx = 0.025 + fi * 0.094
        fy = 0.015
        std.rbox(f"mag_file_box_{fi}", (0.088, 0.265, 0.310), (fx, fy, 0.155), mat=M["binder_sand"], parent=root, bev=0.003)
        std.rbox(f"mag_file_pull_{fi}", (0.038, 0.006, 0.014), (fx, fy - 0.133, 0.110), mat=M["brass_lamp"], parent=root, bev=0.002)

    # 2. Front-Center: American Walnut Architectural Material Sample Tray with Curated Stone, Wood & Metal Swatches
    tx, ty = 0.185, -0.065
    std.rbox("sample_tray_walnut", (0.280, 0.210, 0.026), (tx, ty, 0.013), mat=M["walnut_wood"], parent=root, bev=0.003)
    # 4 Layered Material Sample Swatches (Terrazzo, Travertine Stone, Brushed Brass Plate, Fluted Oak)
    swatches = [
        (tx - 0.068, ty + 0.020, 0.034, (0.105, 0.125, 0.016), M["swatch_terrazzo"], (0, 0, math.radians(6))),
        (tx + 0.048, ty + 0.025, 0.034, (0.105, 0.125, 0.016), M["swatch_travertine"], (0, 0, math.radians(-8))),
        (tx - 0.025, ty - 0.035, 0.048, (0.095, 0.095, 0.008), M["brass_lamp"], (math.radians(5), 0, math.radians(-14))),
        (tx + 0.065, ty - 0.038, 0.048, (0.085, 0.110, 0.014), M["binder_navy"], (math.radians(4), 0, math.radians(12))),
    ]
    for si, (sx, sy, sz, sdim, smat, srot) in enumerate(swatches):
        std.rbox(f"arch_material_swatch_{si}", sdim, (sx, sy, sz), mat=smat, parent=root, bev=0.002, rot=srot)

    # 3. Right Side: Iconic Brushed Brass Dome Architectural Table Lamp (Ø280 mm Dome, H 455 mm)
    lx, ly = 0.345, 0.045
    # Weighted cylindrical brass base + twin tubular stem columns
    cyl_axis("brass_lamp_base", 0.092, 0.028, (lx, ly, 0.014), mat=M["brass_lamp"], parent=root, verts=32, bev=0.004)
    for sx in (-0.018, 0.018):
        cyl_axis(f"brass_lamp_stem_{sx:+.3f}", 0.009, 0.380, (lx + sx, ly, 0.215), mat=M["brass_lamp"], parent=root, verts=20)
    # Hemispherical spun brass dome shade (Ø280 mm) at Z = 0.340 to 0.450 m
    bm_dome = bmesh.new()
    bmesh.ops.create_uvsphere(bm_dome, u_segments=36, v_segments=18, radius=0.140)
    for v in list(bm_dome.verts):
        if v.co.z < -0.010:
            bm_dome.verts.remove(v)
        else:
            v.co.z *= 0.78
    ob_dome = std._mesh_obj("brass_lamp_dome_shade", bm_dome, M["brass_lamp"], root, smooth=True)
    ob_dome.location = (lx, ly, 0.335)
    std.torus("brass_lamp_shade_rim", 0.139, 0.003, (lx, ly, 0.328), mat=M["brass_lamp"], parent=root, major=36, minor=10)
    cyl_axis("brass_lamp_finial", 0.014, 0.018, (lx, ly, 0.448), mat=M["brass_lamp"], parent=root, verts=20, bev=0.003)
    # Warm indirect inner diffuser glow disc under shade
    cyl_axis("brass_lamp_diffuser_glow", 0.118, 0.008, (lx, ly, 0.332), mat=M["lamp_glow"], parent=root, verts=28)

    return root


# ---------------------------------------------------------------- Variant 3: Conference Table Hospitality Kit
def build_conference_table_hospitality_kit(x_off, M):
    """1060 x 440 x 265 mm boardroom center hospitality tray: glass water carafes, espresso cups, speakerphone puck & leather folios."""
    root = std.root("dress_office__conference_table_hospitality_kit", loc=(x_off, 0, 0))

    # 1. Center Zone: Stitched Espresso Leather Hospitality Tray (520 x 320 x 28 mm)
    std.rbox("boardroom_center_tray", (0.520, 0.320, 0.014), (0, 0.020, 0.007), mat=M["leather_espresso"], parent=root, bev=0.003)
    for sx in (-0.252, 0.252):
        std.rbox(f"tray_side_wall_{sx:+.3f}", (0.014, 0.320, 0.028), (sx, 0.020, 0.014), mat=M["leather_espresso"], parent=root, bev=0.003)
        cyl_axis(f"tray_brass_bar_{sx:+.3f}", 0.005, 0.140, (sx, 0.020, 0.034), mat=M["brass_lamp"], parent=root, axis="Y", verts=16)
    for sy in (-0.133, 0.173):
        std.rbox(f"tray_end_wall_{sy:+.3f}", (0.520, 0.014, 0.028), (0, sy, 0.014), mat=M["leather_espresso"], parent=root, bev=0.003)

    # 2. Pair of 1.0L Borosilicate Glass Water Carafes with Cork Stoppers + 4 Water Tumblers on Tray
    for ci, cx in enumerate((-0.155, -0.045)):
        cy = 0.065
        # Flared glass carafe body + narrow waist + flared pouring neck (H = 240 mm)
        bm_c = bmesh.new()
        bmesh.ops.create_cone(bm_c, cap_ends=True, cap_tris=False, segments=32, radius1=0.046, radius2=0.028, depth=0.165)
        ob_c = std._mesh_obj(f"glass_carafe_lower_{ci}", bm_c, M["glass_carafe"], root, smooth=True)
        ob_c.location = (cx, cy, 0.096)
        bm_n = bmesh.new()
        bmesh.ops.create_cone(bm_n, cap_ends=False, cap_tris=False, segments=32, radius1=0.028, radius2=0.036, depth=0.065)
        ob_n = std._mesh_obj(f"glass_carafe_neck_{ci}", bm_n, M["glass_carafe"], root, smooth=True)
        ob_n.location = (cx, cy, 0.210)
        # Spherical natural cork stopper ball in carafe mouth
        bm_ck = bmesh.new()
        bmesh.ops.create_uvsphere(bm_ck, u_segments=24, v_segments=16, radius=0.030)
        ob_ck = std._mesh_obj(f"cork_stopper_ball_{ci}", bm_ck, M["cork_stopper"], root, smooth=True)
        ob_ck.location = (cx, cy, 0.244)

    # 4 Low-Profile Borosilicate Water Tumblers arranged at front of tray
    for gi in range(4):
        gx = -0.185 + gi * 0.078
        gy = -0.055
        cyl_axis(f"water_tumbler_base_{gi}", 0.034, 0.014, (gx, gy, 0.021), mat=M["glass_carafe"], parent=root, verts=28, bev=0.002)
        cyl_axis(f"water_tumbler_wall_{gi}", 0.034, 0.076, (gx, gy, 0.066), mat=M["glass_carafe"], parent=root, verts=28, cap=False, bev=0.001)

    # 3. Right Side of Tray: 2 Stacks of Porcelain Espresso Cups & Saucers + Stainless Sugar Pot
    for si, (sx, sy) in enumerate(((0.145, 0.075), (0.145, -0.035))):
        # Saucer Stack (2 saucers)
        for k in range(2):
            cyl_axis(f"espresso_saucer_{si}_{k}", 0.056, 0.010, (sx, sy, 0.019 + k * 0.009), mat=M["porcelain_cup"], parent=root, verts=28, bev=0.003)
        # Stacked Espresso Cups (2 cups)
        for k in range(2):
            cz = 0.054 + k * 0.048
            cyl_axis(f"espresso_cup_{si}_{k}", 0.031, 0.054, (sx, sy, cz), mat=M["porcelain_cup"], parent=root, verts=28, bev=0.004)
            std.torus(f"espresso_handle_{si}_{k}", 0.014, 0.0035, (sx + 0.034, sy, cz),
                      mat=M["porcelain_cup"], parent=root, rot=(math.pi / 2, 0, 0), major=20, minor=8)

    # 4. Front-Center of Table (In Front of Tray): Omnidirectional Enterprise Conference Speakerphone Puck (Ø136 mm)
    px, py = 0.0, -0.195
    cyl_axis("speakerphone_body", 0.068, 0.032, (px, py, 0.016), mat=M["alu_space_grey"], parent=root, verts=36, bev=0.006, seg=3)
    cyl_axis("speakerphone_fabric_grille", 0.058, 0.006, (px, py, 0.031), mat=M["felt_charcoal"], parent=root, verts=32, bev=0.002)
    std.torus("speakerphone_status_ring", 0.024, 0.002, (px, py, 0.034), mat=M["led_mute_green"], parent=root, major=28, minor=8)

    # 5. Flanking Left & Right Place Settings: Stitched Cognac Leather A4 Executive Folios with Archival Pads & Brass Pens
    for fi, (fx, fy, fyaw) in enumerate(((-0.395, -0.035, math.radians(5)), (0.395, -0.035, math.radians(-5)))):
        frot = (0, 0, fyaw)
        # Saddle-stitched cognac leather folio pad (245 x 325 x 10 mm)
        std.rbox(f"leather_folio_base_{fi}", (0.245, 0.325, 0.010), (fx, fy, 0.005), mat=M["leather_cognac"], parent=root, bev=0.003, rot=frot)
        # Crisp A4 cream notepad inside folio
        std.rbox(f"folio_notepad_paper_{fi}", (0.210, 0.285, 0.007), (fx - 0.006, fy, 0.012), mat=M["paper_archival"], parent=root, bev=0.001, rot=frot)
        std.rbox(f"folio_header_bar_{fi}", (0.210, 0.024, 0.009), (fx - 0.006, fy + 0.130, 0.013), mat=M["leather_espresso"], parent=root, bev=0.002, rot=frot)
        # Machined solid brass rollerball pen resting in right pen groove
        cyl_axis(f"executive_brass_pen_{fi}", 0.0055, 0.142, (fx + 0.095, fy - 0.015, 0.015),
                 mat=M["brass_lamp"], parent=root, rot=(math.radians(90), 0, fyaw + math.radians(8)), verts=16, bev=0.0015)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building dress_office (3 variants)...")
    r_dev = build_dual_monitor_developer_setup(0.0, M)
    r_arch = build_executive_archival_binder_stack(1.45, M)
    r_conf = build_conference_table_hospitality_kit(2.75, M)
    roots = [r_dev, r_arch, r_conf]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total dress_office tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("dress_office", roots, here=HERE,
                    proof_views=((-35, 18), (0, 12), (145, 20)),
                    res=720, samples=48, extra_dist=1.15)
    elapsed = time.time() - t0
    print(f"FINISHED dress_office: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
