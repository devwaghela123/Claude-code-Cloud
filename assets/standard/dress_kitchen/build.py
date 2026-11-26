"""AVITOR Standard Kit: dress_kitchen (Tier 5 B4 Interior Dressing Packs, asset #138).
Curated commercial & residential kitchen counter dressing groups: commercial Gastronorm prep pass, Indian residential appliance nook, cookware & khalbatta stack.

Variants:
  - commercial_prep_gastronorm_set:   Stainless steel kitchen pass cluster (780 x 540 x 380 mm) with stacked Gastronorm
                                      (GN 1/1 & GN 1/2) pans, colour-coded HACCP HDPE chopping boards in rack, magnetic
                                      chef knife rack, and stainless ladle/tongs bain-marie pot.
  - residential_counter_appliance_nook: Indian modular kitchen counter grouping (760 x 440 x 410 mm) with stainless
                                      mixer-grinder (mixie) with 3 domed jars, brushed steel electric kettle, open
                                      7-cup stainless masala dabba spice tin, and ceramic oil dispensers on an acacia tray.
  - cookware_pot_rack_stack:          Heavy tri-ply stainless steel stockpot, copper-bottom French saucepan, seasoned
                                      cast-iron skillet, and traditional hammered brass mortar-and-pestle (khalbatta) cluster (640 x 460 x 310 mm).

Real dimensions:
  - commercial_prep_gastronorm_set:   780 x 540 x 380 mm (EN 631 GN 1/1: 530 x 325 mm, GN 1/2: 325 x 265 mm; HACCP boards 450 x 300 x 12 mm).
  - residential_counter_appliance_nook: 760 x 440 x 410 mm (750W Indian mixer-grinder Ø210 x 235 mm base + 1.5L/1.0L/0.4L jars; Ø200 mm masala dabba).
  - cookware_pot_rack_stack:          640 x 460 x 310 mm (8-quart Ø260 mm stockpot, Ø280 mm cast-iron skillet, Ø180 mm copper-clad saucepan, Ø130 mm brass khalbatta).

Origin: (0, 0, 0) at bottom center of each group on countertop surface. Front faces -Y.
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
        stainless=std.M("stainless"),
        steel_brushed=std.M("steel_brushed"),
        chrome=std.M("chrome"),
        copper=std._principled("kitchen_copper_polished", S("#D47442"), rough=0.18, metal=1.0, noise=0.05),
        brass_khalbatta=std._principled("kitchen_brass_heavy", S("#CFA348"), rough=0.22, metal=1.0, noise=0.06, bump=0.04),
        cast_iron=std._principled("kitchen_cast_iron_seasoned", S("#1A1B1D"), rough=0.58, metal=0.65, noise=0.12, bump=0.09),
        abs_black=std._principled("kitchen_appliance_abs_black", S("#18191B"), rough=0.36, noise=0.04),
        mixie_white=std._principled("kitchen_mixie_body_ivory", S("#ECEAE4"), rough=0.24, coat=0.4, noise=0.03),
        poly_dome=std._principled("kitchen_polycarbonate_smoke", S("#D4DCE0"), rough=0.12, trans=0.65, coat=0.6, ior=1.49, noise=0.02),
        wood_acacia=std._principled("kitchen_wood_acacia_warm", S("#7B4F2E"), rough=0.40, coat=0.2, noise=0.08, bump=0.04),
        ceramic_olive=std._principled("kitchen_ceramic_cruet_olive", S("#556648"), rough=0.20, coat=0.7, noise=0.03),
        ceramic_cream=std._principled("kitchen_ceramic_cruet_cream", S("#EFECE4"), rough=0.20, coat=0.7, noise=0.03),
        # HACCP Cutting Board Colours
        hdpe_red=std._principled("kitchen_hdpe_raw_meat_red", S("#C42B25"), rough=0.48, noise=0.07, bump=0.04),
        hdpe_green=std._principled("kitchen_hdpe_veg_green", S("#2E8540"), rough=0.48, noise=0.07, bump=0.04),
        hdpe_blue=std._principled("kitchen_hdpe_seafood_blue", S("#1E64B4"), rough=0.48, noise=0.07, bump=0.04),
        hdpe_yellow=std._principled("kitchen_hdpe_poultry_yellow", S("#DFAA20"), rough=0.48, noise=0.07, bump=0.04),
        # Indian Spices inside Masala Dabba
        spice_turmeric=std._principled("spice_haldi_turmeric", S("#E59B14"), rough=0.82, noise=0.14, bump=0.10),
        spice_chili=std._principled("spice_mirch_kashmiri", S("#B82318"), rough=0.82, noise=0.14, bump=0.10),
        spice_coriander=std._principled("spice_dhania_earthy", S("#8E723C"), rough=0.82, noise=0.14, bump=0.10),
        spice_cumin=std._principled("spice_jeera_brown", S("#5E482A"), rough=0.82, noise=0.14, bump=0.10),
        spice_mustard=std._principled("spice_rai_dark", S("#2C221E"), rough=0.75, noise=0.14, bump=0.10),
        spice_garam=std._principled("spice_garam_masala", S("#4A301D"), rough=0.82, noise=0.14, bump=0.10),
        spice_fenugreek=std._principled("spice_methi_ochre", S("#C98524"), rough=0.82, noise=0.14, bump=0.10),
    )


# ---------------------------------------------------------------- Variant 1: Commercial Prep Gastronorm Set
def build_commercial_prep_gastronorm_set(x_off, M):
    """780 x 540 x 380 mm commercial stainless prep pass: EN 631 GN 1/1 & 1/2 pans, HACCP board rack, knife bar & bain-marie."""
    root = std.root("dress_kitchen__commercial_prep_gastronorm_set", loc=(x_off, 0, 0))

    # 1. Left Side: Nested Stack of EN 631 Gastronorm Pans (GN 1/1: 325 x 530 mm, plus two GN 1/2 pans on top)
    gx, gy = -0.195, 0.0
    # 3 Nested GN 1/1 Deep Pans (325 x 530 x 100 mm)
    for gi in range(3):
        gz = 0.050 + gi * 0.028
        # Tapered pan tub
        std.rbox(f"gn11_pan_body_{gi}", (0.295, 0.495, 0.095), (gx, gy, gz), mat=M["stainless"], parent=root, bev=0.014, seg=3)
        # Wide rolled Gastronorm flange lip (325 x 530 mm)
        std.rbox(f"gn11_pan_flange_{gi}", (0.325, 0.530, 0.005), (gx, gy, gz + 0.046), mat=M["stainless"], parent=root, bev=0.004)

    # Two Side-by-Side GN 1/2 Pans (325 x 265 x 65 mm) sitting in top GN 1/1 frame
    for hi, hy in enumerate((-0.132, 0.132)):
        hz = 0.142
        std.rbox(f"gn12_pan_body_{hi}", (0.295, 0.235, 0.062), (gx, hy, hz), mat=M["stainless"], parent=root, bev=0.012, seg=3)
        std.rbox(f"gn12_pan_flange_{hi}", (0.325, 0.264, 0.005), (gx, hy, hz + 0.030), mat=M["stainless"], parent=root, bev=0.003)
        # Notched stainless GN lid on rear GN 1/2 pan
        if hi == 1:
            std.rbox("gn12_lid_plate", (0.325, 0.264, 0.006), (gx, hy, hz + 0.035), mat=M["steel_brushed"], parent=root, bev=0.003)
            std.rbox("gn12_lid_handle", (0.085, 0.018, 0.016), (gx, hy, hz + 0.044), mat=M["chrome"], parent=root, bev=0.003)

    # 2. Center-Right: Stainless Wire Rack Holding 4 Colour-Coded HACCP HDPE Chopping Boards (450 x 300 x 14 mm)
    bx, by = 0.125, -0.025
    std.rbox("board_rack_base", (0.220, 0.340, 0.010), (bx, by, 0.005), mat=M["chrome"], parent=root, bev=0.003)
    boards = [
        (-0.072, M["hdpe_red"]),
        (-0.024, M["hdpe_yellow"]),
        (0.024, M["hdpe_green"]),
        (0.072, M["hdpe_blue"]),
    ]
    for bi, (bx_off, bmat) in enumerate(boards):
        # Wire divider hoops before and after each board
        for wy in (-0.140, 0.140):
            std.rbox(f"rack_divider_{bi}_{wy:+.2f}", (0.006, 0.032, 0.130), (bx + bx_off - 0.014, by + wy, 0.070), mat=M["chrome"], parent=root, bev=0.002)
        # Upright HDPE chopping board
        std.rbox(f"haccp_board_{bi}", (0.014, 0.420, 0.285), (bx + bx_off, by, 0.152), mat=bmat, parent=root, bev=0.004)
        # Corner grip cutout tab detail
        std.rbox(f"board_grip_slot_{bi}", (0.016, 0.075, 0.018), (bx + bx_off, by - 0.165, 0.268), mat=M["abs_black"], parent=root, bev=0.002)

    # 3. Front-Right: Cylindrical Stainless Bain-Marie Utensil Pot with Soup Ladle, Tongs & Whisk
    ux, uy = 0.305, -0.115
    cyl_axis("bain_marie_pot", 0.068, 0.175, (ux, uy, 0.088), mat=M["stainless"], parent=root, verts=28, bev=0.003)
    cyl_axis("bain_marie_rim", 0.073, 0.008, (ux, uy, 0.174), mat=M["chrome"], parent=root, verts=28, bev=0.002)
    # Long-handled stainless ladle
    cyl_axis("utensil_ladle_shaft", 0.005, 0.290, (ux - 0.018, uy - 0.010, 0.195),
             mat=M["chrome"], parent=root, rot=(math.radians(-12), math.radians(-14), 0), verts=14)
    cyl_axis("utensil_ladle_hook", 0.014, 0.008, (ux - 0.052, uy - 0.038, 0.328), mat=M["chrome"], parent=root, axis="X", verts=14)
    # Scalloped chef tongs (2 splayed arms)
    for ti, tang in enumerate((-8, 12)):
        std.rbox(f"tongs_arm_{ti}", (0.018, 0.005, 0.270), (ux + 0.022, uy + 0.012, 0.185),
                 mat=M["stainless"], parent=root, bev=0.0015, rot=(math.radians(tang), math.radians(12), 0))

    # 4. Rear Upright Magnetic Chef Knife Rack with 3 Professional Chef Knives (Y = +0.235 m)
    kx, ky = 0.185, 0.235
    # Brushed steel L-stand & magnetic bar at Z = 0.285 m
    for sx in (-0.165, 0.165):
        std.rbox(f"knife_stand_post_{sx:+.2f}", (0.018, 0.018, 0.340), (kx + sx, ky, 0.170), mat=M["abs_black"], parent=root, bev=0.002)
        std.rbox(f"knife_stand_foot_{sx:+.2f}", (0.028, 0.110, 0.010), (kx + sx, ky - 0.035, 0.005), mat=M["abs_black"], parent=root, bev=0.002)
    std.rbox("magnetic_knife_bar", (0.380, 0.022, 0.044), (kx, ky - 0.012, 0.275), mat=M["wood_acacia"], parent=root, bev=0.003)
    std.rbox("magnetic_strip_inlay", (0.370, 0.004, 0.016), (kx, ky - 0.023, 0.275), mat=M["chrome"], parent=root)

    # 3 Chef Knives (200 mm Chef's Knife, 180 mm Santoku, 150 mm Utility Knife) clinging vertically to magnet
    knife_specs = [
        (kx - 0.105, 0.042, 0.195, 0.115),
        (kx,         0.040, 0.175, 0.110),
        (kx + 0.105, 0.028, 0.145, 0.100),
    ]
    for ki, (knx, bw, bl, hl) in enumerate(knife_specs):
        # Black POM riveted handle at top
        std.rbox(f"knife_handle_{ki}", (0.022, 0.016, hl), (knx, ky - 0.032, 0.275 + bl * 0.35), mat=M["abs_black"], parent=root, bev=0.004)
        # Stainless bolster
        std.rbox(f"knife_bolster_{ki}", (0.026, 0.014, 0.014), (knx, ky - 0.032, 0.275 + bl * 0.35 - hl / 2), mat=M["chrome"], parent=root, bev=0.002)
        # Honed steel blade pointing down
        std.rbox(f"knife_blade_{ki}", (bw, 0.003, bl), (knx, ky - 0.028, 0.275 + bl * 0.35 - hl / 2 - bl / 2), mat=M["chrome"], parent=root, bev=0.001)

    return root


# ---------------------------------------------------------------- Variant 2: Residential Counter Appliance Nook
def build_residential_counter_appliance_nook(x_off, M):
    """760 x 440 x 410 mm Indian modular kitchen nook: 750W mixie + 3 jars, electric kettle, open masala dabba & oil tray."""
    root = std.root("dress_kitchen__residential_counter_appliance_nook", loc=(x_off, 0, 0))

    # 1. Left Side: Heavy-Duty 750W Indian Mixer-Grinder (Mixie) with Mounted 1.5L Liquidizing Jar + 2 Companion Jars
    mx, my = -0.225, 0.020
    # Rubber suction feet
    for fx in (-0.065, 0.065):
        for fy in (-0.065, 0.065):
            cyl_axis(f"mixie_foot_{fx:+.2f}_{fy:+.2f}", 0.014, 0.012, (mx + fx, my + fy, 0.006), mat=M["abs_black"], parent=root, verts=14)
    # Tapered conical motor base housing (H = 210 mm)
    bm_m = bmesh.new()
    bmesh.ops.create_cone(bm_m, cap_ends=True, cap_tris=False, segments=32, radius1=0.098, radius2=0.076, depth=0.195)
    ob_m = std._mesh_obj("mixie_motor_housing", bm_m, M["mixie_white"], root, smooth=True)
    ob_m.location = (mx, my, 0.110)
    std.bevel(ob_m, 0.006, 3)
    # Black coupler collar & front rotary 3-speed + pulse dial
    cyl_axis("mixie_top_collar", 0.074, 0.026, (mx, my, 0.215), mat=M["abs_black"], parent=root, verts=28, bev=0.003)
    std.rbox("mixie_front_panel", (0.088, 0.024, 0.095), (mx, my - 0.084, 0.095), mat=M["abs_black"], parent=root, bev=0.004, rot=(math.radians(-10), 0, 0))
    cyl_axis("mixie_speed_knob", 0.022, 0.022, (mx, my - 0.096, 0.095), mat=M["chrome"], parent=root, axis="Y", verts=24, bev=0.002)

    # Mounted 1.5L Stainless Liquidizing Jar on motor top (Z = 0.225 to 0.405 m)
    cyl_axis("mixie_tall_jar", 0.070, 0.150, (mx, my, 0.300), mat=M["stainless"], parent=root, verts=28, bev=0.003)
    cyl_axis("mixie_tall_dome_lid", 0.071, 0.032, (mx, my, 0.388), mat=M["poly_dome"], parent=root, verts=28, bev=0.008)
    cyl_axis("mixie_lid_cap", 0.024, 0.014, (mx, my, 0.406), mat=M["abs_black"], parent=root, verts=20, bev=0.003)
    std.rbox("mixie_jar_handle", (0.018, 0.042, 0.115), (mx + 0.084, my, 0.300), mat=M["abs_black"], parent=root, bev=0.004)

    # Companion 1.0L Dry Grinding Jar & 0.4L Chutney Jar sitting in front-left
    companion_jars = [
        (-0.085, -0.095, 0.062, 0.115),  # 1.0L Medium Dry Jar
        (-0.215, -0.145, 0.052, 0.082),  # 0.4L Compact Chutney Jar
    ]
    for ji, (jx, jy, jr, jh) in enumerate(companion_jars):
        cyl_axis(f"companion_jar_base_{ji}", jr * 0.88, 0.024, (jx, jy, 0.012), mat=M["abs_black"], parent=root, verts=24)
        cyl_axis(f"companion_jar_body_{ji}", jr, jh, (jx, jy, 0.024 + jh / 2), mat=M["stainless"], parent=root, verts=28, bev=0.003)
        cyl_axis(f"companion_jar_lid_{ji}", jr + 0.001, 0.020, (jx, jy, 0.024 + jh + 0.010), mat=M["poly_dome"], parent=root, verts=28, bev=0.005)
        if ji == 0:
            std.rbox("companion_jar_handle", (0.016, 0.036, 0.085), (jx + jr + 0.014, jy, 0.024 + jh / 2), mat=M["abs_black"], parent=root, bev=0.003)

    # 2. Rear-Center: Brushed Stainless Cordless Electric Kettle (1.7L) on 360° Swivel Power Base
    kx, ky = 0.035, 0.085
    cyl_axis("kettle_power_base", 0.082, 0.022, (kx, ky, 0.011), mat=M["abs_black"], parent=root, verts=28, bev=0.003)
    bm_k = bmesh.new()
    bmesh.ops.create_cone(bm_k, cap_ends=True, cap_tris=False, segments=32, radius1=0.080, radius2=0.064, depth=0.195)
    ob_k = std._mesh_obj("kettle_body", bm_k, M["steel_brushed"], root, smooth=True)
    ob_k.location = (kx, ky, 0.118)
    std.bevel(ob_k, 0.005, 3)
    cyl_axis("kettle_top_lid", 0.064, 0.018, (kx, ky, 0.222), mat=M["abs_black"], parent=root, verts=28, bev=0.004)
    # Spout & Handle
    std.rbox("kettle_spout", (0.032, 0.028, 0.048), (kx - 0.068, ky, 0.192), mat=M["steel_brushed"], parent=root, bev=0.003, rot=(0, math.radians(-28), 0))
    std.rbox("kettle_handle", (0.020, 0.048, 0.145), (kx + 0.086, ky, 0.135), mat=M["abs_black"], parent=root, bev=0.005)

    # 3. Front-Center/Right: Traditional Indian Stainless Steel Masala Dabba (Ø200 mm Spice Box with 7 Inner Katoris)
    dx, dy = 0.065, -0.095
    cyl_axis("masala_dabba_outer", 0.100, 0.068, (dx, dy, 0.034), mat=M["stainless"], parent=root, verts=32, bev=0.003)
    cyl_axis("masala_dabba_rim", 0.102, 0.008, (dx, dy, 0.066), mat=M["chrome"], parent=root, verts=32, bev=0.002)
    # 7 Inner Spice Cups (1 center + 6 surrounding ring) filled with vibrant Indian spices
    spice_list = [
        (0, 0, M["spice_garam"]),
        (0.062, 0, M["spice_turmeric"]),
        (0.031, 0.054, M["spice_chili"]),
        (-0.031, 0.054, M["spice_coriander"]),
        (-0.062, 0, M["spice_cumin"]),
        (-0.031, -0.054, M["spice_mustard"]),
        (0.031, -0.054, M["spice_fenugreek"]),
    ]
    for si, (sx_off, sy_off, smat) in enumerate(spice_list):
        cyl_axis(f"spice_katori_{si}", 0.028, 0.052, (dx + sx_off, dy + sy_off, 0.036), mat=M["chrome"], parent=root, verts=22, bev=0.0015)
        cyl_axis(f"spice_mound_{si}", 0.025, 0.014, (dx + sx_off, dy + sy_off, 0.058), mat=smat, parent=root, verts=20, bev=0.005)
    # Small brass masala spoon resting across top of spice cups
    std.rbox("masala_spoon_shaft", (0.095, 0.008, 0.003), (dx + 0.010, dy - 0.010, 0.068), mat=M["brass_khalbatta"], parent=root, rot=(0, 0, math.radians(25)))
    # Stainless lid resting propped beside dabba
    cyl_axis("masala_dabba_lid", 0.102, 0.012, (dx + 0.095, dy + 0.075, 0.068),
             mat=M["chrome"], parent=root, rot=(math.radians(-62), 0, math.radians(-30)), verts=32, bev=0.003)

    # 4. Right Side: Oiled Acacia Wooden Tray with Ceramic Oil & Ghee Cruet Dispensers
    tx, ty = 0.255, 0.015
    std.rbox("acacia_oil_tray", (0.180, 0.290, 0.020), (tx, ty, 0.010), mat=M["wood_acacia"], parent=root, bev=0.004)
    for ci, (cy_off, ch, cmat) in enumerate(((-0.068, 0.185, M["ceramic_olive"]), (0.058, 0.155, M["ceramic_cream"]))):
        cyl_axis(f"oil_cruet_body_{ci}", 0.038, ch, (tx, ty + cy_off, 0.020 + ch / 2), mat=cmat, parent=root, verts=26, bev=0.006, seg=3)
        cyl_axis(f"oil_cruet_neck_{ci}", 0.015, 0.028, (tx, ty + cy_off, 0.020 + ch + 0.014), mat=cmat, parent=root, verts=20, bev=0.002)
        # Stainless weighted pourer spout
        cyl_axis(f"oil_pour_spout_{ci}", 0.006, 0.042, (tx, ty + cy_off - 0.008, 0.020 + ch + 0.044),
                 mat=M["chrome"], parent=root, rot=(math.radians(24), 0, 0), verts=14)

    return root


# ---------------------------------------------------------------- Variant 3: Cookware Pot Rack Stack
def build_cookware_pot_rack_stack(x_off, M):
    """640 x 460 x 310 mm heavy culinary cookware group: tri-ply stockpot, copper-bottom saucepan, cast-iron skillet & brass khalbatta."""
    root = std.root("dress_kitchen__cookware_pot_rack_stack", loc=(x_off, 0, 0))

    # 1. Left-Rear: Heavy 8-Quart Tri-Ply Stainless Steel Stockpot (Ø260 x 195 mm) with Domed Glass/Steel Lid
    px, py = -0.145, 0.045
    # Encapsulated impact-bonded base disc
    cyl_axis("stockpot_clad_base", 0.124, 0.012, (px, py, 0.006), mat=M["steel_brushed"], parent=root, verts=32, bev=0.002)
    # Mirror-polished stainless body
    cyl_axis("stockpot_body", 0.130, 0.185, (px, py, 0.104), mat=M["stainless"], parent=root, verts=36, bev=0.005, seg=3)
    cyl_axis("stockpot_flared_rim", 0.134, 0.008, (px, py, 0.196), mat=M["chrome"], parent=root, verts=36, bev=0.003)
    # Riveted side loop handles
    for sx in (-1, 1):
        std.rbox(f"stockpot_handle_{sx}", (0.042, 0.095, 0.012), (px + sx * 0.148, py, 0.162),
                 mat=M["chrome"], parent=root, bev=0.003, rot=(0, sx * math.radians(-15), 0))
    # Domed Tempered Glass & Stainless Rim Lid with Bridge Handle (Z = 0.200 to 0.255 m)
    cyl_axis("stockpot_lid_rim", 0.133, 0.012, (px, py, 0.206), mat=M["chrome"], parent=root, verts=36, bev=0.003)
    cyl_axis("stockpot_lid_dome", 0.122, 0.018, (px, py, 0.218), mat=M["poly_dome"], parent=root, verts=32, bev=0.006)
    std.rbox("stockpot_lid_bridge", (0.110, 0.020, 0.028), (px, py, 0.238), mat=M["chrome"], parent=root, bev=0.004)

    # 2. Front-Left: Copper-Clad French Windsor Saucepan (Ø180 x 105 mm) with Long Cast Riveted Handle
    sx, sy = -0.115, -0.145
    # Lower polished copper cladding band (bottom 45% of height)
    cyl_axis("saucepan_copper_base", 0.088, 0.048, (sx, sy, 0.024), mat=M["copper"], parent=root, verts=32, bev=0.004)
    # Upper brushed stainless steel body
    cyl_axis("saucepan_steel_upper", 0.090, 0.062, (sx, sy, 0.078), mat=M["stainless"], parent=root, verts=32, bev=0.003)
    cyl_axis("saucepan_rim", 0.093, 0.006, (sx, sy, 0.109), mat=M["chrome"], parent=root, verts=32, bev=0.002)
    # Long cast stainless French handle angled out to front-left
    std.rbox("saucepan_long_handle", (0.195, 0.022, 0.012), (sx - 0.165, sy - 0.045, 0.118),
             mat=M["chrome"], parent=root, bev=0.003, rot=(0, math.radians(-14), math.radians(18)))

    # 3. Right Side: Seasoned 11-Inch Cast-Iron Skillet (Ø280 x 56 mm) Resting on Acacia Wood Trivet
    cx, cy = 0.135, 0.040
    cyl_axis("acacia_trivet_disc", 0.125, 0.018, (cx, cy, 0.009), mat=M["wood_acacia"], parent=root, verts=32, bev=0.004)
    # Flared cast-iron skillet walls
    bm_sk = bmesh.new()
    bmesh.ops.create_cone(bm_sk, cap_ends=True, cap_tris=False, segments=36, radius1=0.118, radius2=0.140, depth=0.054)
    ob_sk = std._mesh_obj("cast_iron_skillet", bm_sk, M["cast_iron"], root, smooth=True)
    ob_sk.location = (cx, cy, 0.045)
    std.bevel(ob_sk, 0.004, 2)
    # Twin side pour spouts
    for side_x in (-0.136, 0.136):
        cyl_axis(f"skillet_pour_lip_{side_x:+.2f}", 0.022, 0.018, (cx + side_x, cy, 0.064), mat=M["cast_iron"], parent=root, verts=16, bev=0.003)
    # Teardrop cast-iron skillet primary handle (pointing towards -Y front) & rear helper loop
    std.rbox("skillet_main_handle", (0.034, 0.145, 0.014), (cx, cy - 0.195, 0.068),
             mat=M["cast_iron"], parent=root, bev=0.004, rot=(math.radians(-6), 0, 0))
    std.rbox("skillet_helper_handle", (0.072, 0.032, 0.014), (cx, cy + 0.148, 0.066), mat=M["cast_iron"], parent=root, bev=0.004)

    # 4. Front-Right: Traditional Heavy Brass Indian Mortar & Pestle (Khalbatta / Imam Dasta, Ø125 x 135 mm)
    kx, ky = 0.165, -0.145
    # Pedestal foot
    cyl_axis("khalbatta_foot", 0.052, 0.022, (kx, ky, 0.011), mat=M["brass_khalbatta"], parent=root, verts=28, bev=0.003)
    # Flared heavy brass mortar body with turned decorative rings
    bm_kh = bmesh.new()
    bmesh.ops.create_cone(bm_kh, cap_ends=True, cap_tris=False, segments=32, radius1=0.044, radius2=0.064, depth=0.110)
    ob_kh = std._mesh_obj("khalbatta_mortar", bm_kh, M["brass_khalbatta"], root, smooth=True)
    ob_kh.location = (kx, ky, 0.076)
    std.bevel(ob_kh, 0.004, 3)
    for rz in (0.055, 0.095, 0.126):
        r_ring = 0.048 + (rz - 0.022) * 0.18
        std.torus(f"khalbatta_ring_{rz:.3f}", r_ring, 0.003, (kx, ky, rz), mat=M["brass_khalbatta"], parent=root, major=32, minor=10)
    # Heavy solid brass pestle rod (batta) resting angled inside mortar
    cyl_axis("khalbatta_pestle", 0.018, 0.195, (kx + 0.018, ky - 0.010, 0.135),
             mat=M["brass_khalbatta"], parent=root, rot=(math.radians(16), math.radians(22), 0), verts=24, bev=0.006)
    cyl_axis("khalbatta_pestle_knob", 0.023, 0.028, (kx + 0.048, ky - 0.032, 0.212),
             mat=M["brass_khalbatta"], parent=root, rot=(math.radians(16), math.radians(22), 0), verts=24, bev=0.006)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building dress_kitchen (3 variants)...")
    r_gn = build_commercial_prep_gastronorm_set(0.0, M)
    r_nook = build_residential_counter_appliance_nook(1.05, M)
    r_pots = build_cookware_pot_rack_stack(2.00, M)
    roots = [r_gn, r_nook, r_pots]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total dress_kitchen tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("dress_kitchen", roots, here=HERE,
                    proof_views=((-35, 18), (0, 12), (145, 20)),
                    res=720, samples=48, extra_dist=1.15)
    elapsed = time.time() - t0
    print(f"FINISHED dress_kitchen: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
