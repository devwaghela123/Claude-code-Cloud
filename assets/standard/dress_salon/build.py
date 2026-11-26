"""AVITOR Standard Kit: dress_salon (Tier 5 B4 Interior Dressing Packs, asset #136).
Curated scatter-ready salon dressing groups: colourist trolley, backbar shampoo & towel cluster, station appliance tray set.

Variants:
  - rolling_colourist_trolley_kit: 4-tier rolling salon service trolley on castors (520 x 420 x 880 mm) stocked with
                                   tint bowls, colour brushes, aluminum foil dispenser, spray bottles, and side dryer holster.
  - backbar_shampoo_towel_cluster: Organized shelf/counter cluster (640 x 340 x 320 mm) of amber apothecary pump liter
                                   bottles, stacked rolled white cotton salon towels in a wicker caddy, and ceramic treatment jars.
  - station_appliance_tray_set:    Countertop silicone heat-mat organizer (480 x 300 x 260 mm) holding professional hair dryer
                                   with concentrator nozzle, titanium flat iron, curling wand on stand, and radial brush cylinder.

Real dimensions:
  - rolling_colourist_trolley_kit: 540 x 420 x 890 mm (Takara Belmont / REM Salon Service Trolley standard).
  - backbar_shampoo_towel_cluster: 640 x 340 x 315 mm (1000 ml apothecary backbar bottles Ø92 x 265 mm, wicker caddy 320 x 260 mm).
  - station_appliance_tray_set:    480 x 300 x 255 mm (Pro AC hair dryer 215 x 90 x 210 mm, 1-inch titanium flat iron 275 mm).

Origin: (0, 0, 0) at bottom center of each group (floor for trolley, countertop surface for clusters). Front faces -Y.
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
        frame_black=std._principled("salon_frame_powder_black", S("#1B1C1E"), rough=0.38, metal=0.85, noise=0.04),
        abs_tray=std._principled("salon_abs_matte_charcoal", S("#232528"), rough=0.42, noise=0.05),
        chrome=std.M("chrome"),
        stainless=std.M("stainless"),
        titanium_rose=std._principled("salon_titanium_gold_rose", S("#D4A383"), rough=0.18, metal=1.0, noise=0.02),
        amber_glass=std._principled("salon_amber_apothecary", S("#7A380E"), rough=0.10, coat=0.8, trans=0.35, ior=1.52, noise=0.02),
        frosted_bottle=std._principled("salon_frosted_spray", S("#DDE3E6"), rough=0.28, trans=0.25, coat=0.4, noise=0.03),
        label_cream=std._principled("salon_label_minimal_cream", S("#F3EFE6"), rough=0.55, noise=0.03),
        wicker_rattan=std._principled("salon_wicker_basket", S("#AD8352"), rough=0.62, noise=0.12, bump=0.08),
        towel_white=std._principled("salon_cotton_towel_white", S("#F5F4F0"), rough=0.78, sheen=0.35, noise=0.09, bump=0.04),
        towel_charcoal=std._principled("salon_cotton_towel_slate", S("#3B3E42"), rough=0.78, sheen=0.35, noise=0.09, bump=0.04),
        ceramic_sage=std._principled("salon_ceramic_jar_sage", S("#8FA08E"), rough=0.22, coat=0.6, noise=0.03),
        ceramic_cream=std._principled("salon_ceramic_jar_cream", S("#EAE5DC"), rough=0.20, coat=0.6, noise=0.03),
        wood_lid=std._principled("salon_bamboo_lid", S("#C49E6C"), rough=0.42, noise=0.06),
        silicone_mat=std._principled("salon_silicone_heat_mat", S("#2A2B2E"), rough=0.72, noise=0.06),
        color_paste_lilac=std._principled("salon_tint_cream_lilac", S("#B79AC8"), rough=0.30, coat=0.4, noise=0.02),
        color_paste_amber=std._principled("salon_tint_cream_honey", S("#D89E52"), rough=0.30, coat=0.4, noise=0.02),
        foil_silver=std._principled("salon_aluminum_foil", S("#DCE0E3"), rough=0.14, metal=1.0, noise=0.04),
        bristle_boar=std._principled("salon_brush_bristle", S("#302822"), rough=0.75, noise=0.10),
        dryer_body=std._principled("salon_dryer_satin_anthracite", S("#282A2E"), rough=0.26, metal=0.4, coat=0.3, noise=0.03),
    )


# ---------------------------------------------------------------- Variant 1: Rolling Colourist Trolley Kit
def build_rolling_colourist_trolley_kit(x_off, M):
    """540 x 420 x 890 mm 4-tier rolling salon service trolley stocked with colour bowls, brushes, foil, sprays & holster."""
    root = std.root("dress_salon__rolling_colourist_trolley_kit", loc=(x_off, 0, 0))

    # 1. Tubular Steel Frame (4 vertical corner columns X = ±0.195, Y = ±0.175, Z = 0.075 to 0.855 m)
    for sx in (-0.195, 0.195):
        for sy in (-0.175, 0.175):
            cyl_axis(f"trolley_leg_{sx:+.2f}_{sy:+.2f}", 0.011, 0.780, (sx, sy, 0.465), mat=M["frame_black"], parent=root, axis="Z", verts=16)
            # Twin-wheel hair-free salon castor at base (Z = 0 to 0.075 m)
            cyl_axis(f"castor_stem_{sx:+.2f}_{sy:+.2f}", 0.008, 0.030, (sx, sy, 0.060), mat=M["chrome"], parent=root, axis="Z", verts=12)
            cyl_axis(f"castor_wheel_{sx:+.2f}_{sy:+.2f}", 0.026, 0.022, (sx, sy - 0.008, 0.026), mat=M["abs_tray"], parent=root, axis="X", verts=20)
            cyl_axis(f"castor_hub_{sx:+.2f}_{sy:+.2f}", 0.012, 0.026, (sx, sy - 0.008, 0.026), mat=M["chrome"], parent=root, axis="X", verts=14)

    # Top push handles on left & right (Z = 0.855 m)
    for sx in (-0.195, 0.195):
        cyl_axis(f"push_handle_{sx:+.2f}", 0.010, 0.360, (sx, 0, 0.855), mat=M["frame_black"], parent=root, axis="Y", verts=16)

    # 2. Four Molded ABS Trays (3 pull-out storage drawers + 1 top colourist work deck)
    tray_z = (0.170, 0.380, 0.590, 0.810)
    for ti, tz in enumerate(tray_z):
        # Cross support rails
        for sy in (-0.175, 0.175):
            std.rbox(f"rail_x_{ti}_{sy:+.2f}", (0.390, 0.018, 0.018), (0, sy, tz - 0.015), mat=M["frame_black"], parent=root, bev=0.002)
        # Molded tray base & perimeter rim
        std.rbox(f"tray_bed_{ti}", (0.370, 0.340, 0.012), (0, 0, tz), mat=M["abs_tray"], parent=root, bev=0.003)
        for rx in (-0.180, 0.180):
            std.rbox(f"tray_rim_x_{ti}_{rx:+.2f}", (0.012, 0.340, 0.048), (rx, 0, tz + 0.020), mat=M["abs_tray"], parent=root, bev=0.002)
        for ry in (-0.165, 0.165):
            std.rbox(f"tray_rim_y_{ti}_{ry:+.2f}", (0.370, 0.012, 0.048), (0, ry, tz + 0.020), mat=M["abs_tray"], parent=root, bev=0.002)

    # 3. Side Tool Holster & dryer ring on right side (X = +0.235, Z = 0.805 m)
    std.rbox("side_caddy_wing", (0.085, 0.300, 0.025), (0.230, 0, 0.815), mat=M["abs_tray"], parent=root, bev=0.004)
    std.torus("dryer_holster_ring", 0.042, 0.005, (0.245, -0.085, 0.815), mat=M["chrome"], parent=root, major=28, minor=10)
    # Two brush/iron holder cups in side caddy
    for cy in (0.015, 0.095):
        cyl_axis(f"tool_cup_{cy:+.2f}", 0.026, 0.090, (0.235, cy, 0.785), mat=M["stainless"], parent=root, axis="Z", verts=20)

    # 4. Top Work Deck Stocking: 2 Colour Mixing Bowls + Tint Brushes + Foil Dispenser
    for bi, (bx, by, paste_mat) in enumerate(((-0.085, -0.055, M["color_paste_lilac"]), (0.065, -0.055, M["color_paste_amber"]))):
        # Rubberized base ring
        cyl_axis(f"tint_bowl_base_{bi}", 0.055, 0.008, (bx, by, 0.820), mat=M["silicone_mat"], parent=root, verts=24)
        # Flared bowl body
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=0.052, radius2=0.072, depth=0.058)
        ob = std._mesh_obj(f"tint_bowl_{bi}", bm, M["abs_tray"], root, smooth=True)
        ob.location = (bx, by, 0.850)
        std.bevel(ob, 0.002, 2)
        # Bowl grip tab
        std.rbox(f"tint_bowl_tab_{bi}", (0.032, 0.020, 0.006), (bx - 0.075, by, 0.875), mat=M["abs_tray"], parent=root, bev=0.002)
        # Hair colour cream inside bowl
        cyl_axis(f"tint_paste_{bi}", 0.060, 0.012, (bx, by, 0.864), mat=paste_mat, parent=root, verts=24, bev=0.003)
        # Colourist tint brush resting across bowl rim
        std.rbox(f"tint_brush_handle_{bi}", (0.190, 0.014, 0.005), (bx + 0.015, by, 0.884),
                 mat=M["frame_black"], parent=root, bev=0.0015, rot=(0, math.radians(-8), math.radians(22 if bi == 0 else -18)))
        std.rbox(f"tint_brush_bristles_{bi}", (0.028, 0.048, 0.004), (bx - 0.055, by + (0.022 if bi == 0 else -0.018), 0.892),
                 mat=M["bristle_boar"], parent=root, bev=0.001)

    # Aluminum Foil Roll Dispenser at rear of top tray (Y = +0.085 m)
    std.rbox("foil_dispenser_housing", (0.280, 0.085, 0.072), (0.0, 0.085, 0.852), mat=M["abs_tray"], parent=root, bev=0.004)
    cyl_axis("foil_roll_core", 0.028, 0.250, (0.0, 0.085, 0.860), mat=M["foil_silver"], parent=root, axis="X", verts=24)
    std.rbox("foil_sheet_out", (0.240, 0.065, 0.002), (0.0, 0.032, 0.872), mat=M["foil_silver"], parent=root, rot=(math.radians(18), 0, 0))

    # 5. Middle Tray 3 (Z = 0.590 m): Developer Liter Bottles & Mist Spray Bottles
    for di, dx in enumerate((-0.105, -0.015)):
        cyl_axis(f"developer_bottle_{di}", 0.042, 0.165, (dx, -0.020, 0.678), mat=M["frosted_bottle"], parent=root, verts=24, bev=0.004)
        cyl_axis(f"developer_cap_{di}", 0.016, 0.024, (dx, -0.020, 0.772), mat=M["frame_black"], parent=root, verts=16)
        cyl_axis(f"developer_label_{di}", 0.0428, 0.085, (dx, -0.020, 0.675), mat=M["label_cream"], parent=root, verts=24, cap=False, bev=0)
    # Continuous mist spray bottle
    cyl_axis("mist_sprayer_body", 0.030, 0.155, (0.095, -0.035, 0.672), mat=M["amber_glass"], parent=root, verts=24, bev=0.003)
    std.rbox("mist_sprayer_head", (0.038, 0.068, 0.042), (0.095, -0.048, 0.768), mat=M["frame_black"], parent=root, bev=0.004)

    # 6. Lower Tray 2 (Z = 0.380 m): Stacked Folded Salon Towels
    for ti in range(3):
        t_mat = M["towel_charcoal"] if ti < 2 else M["towel_white"]
        std.rbox(f"trolley_towel_{ti}", (0.280, 0.240, 0.038), (0.0, 0.0, 0.405 + ti * 0.038), mat=t_mat, parent=root, bev=0.012, seg=3)

    return root


# ---------------------------------------------------------------- Variant 2: Backbar Shampoo & Towel Cluster
def build_backbar_shampoo_towel_cluster(x_off, M):
    """640 x 340 x 315 mm organized shelf/counter cluster: amber pump bottles, wicker towel caddy, ceramic treatment jars."""
    root = std.root("dress_salon__backbar_shampoo_towel_cluster", loc=(x_off, 0, 0))

    # 1. Left Side: Trio of 1000 ml Amber Apothecary Backbar Pump Bottles on Brushed Steel Drip Tray
    std.rbox("backbar_drip_tray", (0.310, 0.130, 0.014), (-0.155, -0.040, 0.007), mat=M["stainless"], parent=root, bev=0.003)
    for bi, bx in enumerate((-0.255, -0.155, -0.055)):
        # Bottle body (Ø86 mm, H 205 mm)
        cyl_axis(f"apothecary_body_{bi}", 0.043, 0.205, (bx, -0.040, 0.116), mat=M["amber_glass"], parent=root, verts=28, bev=0.006, seg=3)
        # Tapered shoulder cone
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=0.042, radius2=0.016, depth=0.036)
        sh = std._mesh_obj(f"apothecary_shoulder_{bi}", bm, M["amber_glass"], root, smooth=True)
        sh.location = (bx, -0.040, 0.234)
        # Wrap-around minimalist cream label
        cyl_axis(f"apothecary_label_{bi}", 0.0436, 0.115, (bx, -0.040, 0.112), mat=M["label_cream"], parent=root, verts=28, cap=False, bev=0)
        # Matte black pump collar, stem, and dispenser spout
        cyl_axis(f"pump_collar_{bi}", 0.017, 0.022, (bx, -0.040, 0.260), mat=M["frame_black"], parent=root, verts=20)
        cyl_axis(f"pump_stem_{bi}", 0.006, 0.032, (bx, -0.040, 0.285), mat=M["chrome"], parent=root, verts=14)
        std.rbox(f"pump_head_{bi}", (0.022, 0.058, 0.014), (bx, -0.058, 0.302), mat=M["frame_black"], parent=root, bev=0.003)

    # 2. Front-Left: Pair of Ceramic Hair Mask / Treatment Jars with Bamboo Lids
    for ji, (jx, jy, jh, jmat) in enumerate(((-0.215, -0.145, 0.092, M["ceramic_sage"]), (-0.085, -0.145, 0.076, M["ceramic_cream"]))):
        cyl_axis(f"treatment_jar_{ji}", 0.052, jh, (jx, jy, jh / 2), mat=jmat, parent=root, verts=28, bev=0.005, seg=3)
        cyl_axis(f"treatment_lid_{ji}", 0.053, 0.016, (jx, jy, jh + 0.008), mat=M["wood_lid"], parent=root, verts=28, bev=0.003)
        cyl_axis(f"jar_label_band_{ji}", 0.0526, jh * 0.48, (jx, jy, jh * 0.48), mat=M["label_cream"], parent=root, verts=28, cap=False, bev=0)

    # 3. Right Side: Woven Rattan Wicker Caddy (300 x 260 x 145 mm) Filled with 6 Pyramid-Stacked Rolled White Salon Towels
    cx, cy = 0.155, 0.0
    # Caddy base & 4 walls
    std.rbox("wicker_caddy_base", (0.300, 0.260, 0.016), (cx, cy, 0.008), mat=M["wicker_rattan"], parent=root, bev=0.004)
    for wx in (-0.142, 0.142):
        std.rbox(f"wicker_wall_x_{wx:+.2f}", (0.016, 0.260, 0.135), (cx + wx, cy, 0.078), mat=M["wicker_rattan"], parent=root, bev=0.004)
    for wy in (-0.122, 0.122):
        std.rbox(f"wicker_wall_y_{wy:+.2f}", (0.300, 0.016, 0.135), (cx, cy + wy, 0.078), mat=M["wicker_rattan"], parent=root, bev=0.004)
    # Top braided rim
    std.rbox("wicker_top_rim_f", (0.306, 0.022, 0.018), (cx, cy - 0.122, 0.148), mat=M["wicker_rattan"], parent=root, bev=0.005)
    std.rbox("wicker_top_rim_b", (0.306, 0.022, 0.018), (cx, cy + 0.122, 0.148), mat=M["wicker_rattan"], parent=root, bev=0.005)

    # 6 Rolled White Cotton Salon Towels (3 bottom row, 2 middle row, 1 top peak) oriented along Y
    towel_positions = [
        (cx - 0.082, cy, 0.065), (cx, cy, 0.065), (cx + 0.082, cy, 0.065),
        (cx - 0.042, cy, 0.138), (cx + 0.042, cy, 0.138),
        (cx, cy, 0.210),
    ]
    for ti, (tx, ty, tz) in enumerate(towel_positions):
        cyl_axis(f"rolled_salon_towel_{ti}", 0.041, 0.235, (tx, ty, tz), mat=M["towel_white"], parent=root, axis="Y", verts=24, bev=0.008, seg=3)
        # Inner spiral core accent at front face
        cyl_axis(f"towel_spiral_core_{ti}", 0.018, 0.238, (tx, ty, tz), mat=M["label_cream"], parent=root, axis="Y", verts=16, bev=0.003)

    return root


# ---------------------------------------------------------------- Variant 3: Station Appliance Tray Set
def build_station_appliance_tray_set(x_off, M):
    """480 x 300 x 255 mm countertop heat-mat organizer with pro hair dryer, titanium flat iron, curling wand & radial brushes."""
    root = std.root("dress_salon__station_appliance_tray_set", loc=(x_off, 0, 0))

    # 1. Countertop Silicone Heat-Resistant Ribbed Mat (460 x 280 x 10 mm)
    std.rbox("silicone_heat_mat", (0.460, 0.280, 0.010), (0, 0, 0.005), mat=M["silicone_mat"], parent=root, bev=0.003)
    std.rbox("mat_perimeter_lip", (0.448, 0.268, 0.006), (0, 0, 0.011), mat=M["abs_tray"], parent=root, bev=0.002)
    # Ribbed heat-dissipation ridges across left two-thirds of mat
    for ri in range(10):
        rx = -0.195 + ri * 0.026
        std.rbox(f"heat_rib_{ri}", (0.008, 0.230, 0.004), (rx, 0, 0.013), mat=M["silicone_mat"], parent=root, bev=0.001)

    # 2. Professional Salon AC Hair Dryer with Concentrator Nozzle (Left Side, X = -0.145 m)
    # Resting angled on silicone mat
    dryer_grp = std.root("dryer_sub", loc=(-0.145, -0.010, 0.058))
    dryer_grp.parent = root
    dryer_grp.rotation_euler = (math.radians(8), math.radians(-12), math.radians(24))
    # Main barrel along Y
    cyl_axis("dryer_barrel", 0.044, 0.175, (0, 0, 0), mat=M["dryer_body"], parent=dryer_grp, axis="Y", verts=28, bev=0.006)
    # Rear rose-gold intake filter ring
    cyl_axis("dryer_intake_ring", 0.042, 0.022, (0, 0.092, 0), mat=M["titanium_rose"], parent=dryer_grp, axis="Y", verts=28, bev=0.003)
    # Front tapered nose cone
    bm_nose = bmesh.new()
    bmesh.ops.create_cone(bm_nose, cap_ends=True, cap_tris=False, segments=24, radius1=0.042, radius2=0.026, depth=0.045)
    ob_nose = std._mesh_obj("dryer_nose", bm_nose, M["dryer_body"], dryer_grp, smooth=True)
    ob_nose.location = (0, -0.105, 0)
    ob_nose.rotation_euler = (math.radians(90), 0, 0)
    # Flat wide concentrator styling nozzle
    std.rbox("concentrator_nozzle", (0.076, 0.038, 0.016), (0, -0.140, 0), mat=M["frame_black"], parent=dryer_grp, bev=0.003)
    # Ergonomic pistol grip handle
    std.rbox("dryer_handle", (0.032, 0.038, 0.135), (0.035, 0.025, -0.018), mat=M["dryer_body"], parent=dryer_grp, bev=0.008, rot=(0, math.radians(78), 0))
    # Cold-shot & rocker switches on handle
    std.rbox("dryer_cold_button", (0.012, 0.014, 0.022), (0.018, -0.002, -0.012), mat=M["titanium_rose"], parent=dryer_grp, bev=0.002)

    # 3. Titanium Plate Flat Iron / Hair Straightener (Center, X = -0.010 m)
    # Slightly open V-hinge jaws along Y
    hinge_y = 0.105
    cyl_axis("flatiron_hinge_pin", 0.014, 0.034, (-0.010, hinge_y, 0.028), mat=M["titanium_rose"], parent=root, axis="X", verts=18)
    for arm_i, pitch in enumerate((math.radians(-3.5), math.radians(5.5))):
        z_arm = 0.024 if arm_i == 0 else 0.042
        std.rbox(f"flatiron_arm_{arm_i}", (0.032, 0.255, 0.014), (-0.010, -0.015, z_arm),
                 mat=M["dryer_body"], parent=root, bev=0.004, rot=(pitch, 0, math.radians(-5)))
        # Mirror-finished rose-gold titanium floating plate
        std.rbox(f"titanium_plate_{arm_i}", (0.028, 0.105, 0.004), (-0.014, -0.065, z_arm + (0.007 if arm_i == 0 else -0.007)),
                 mat=M["titanium_rose"], parent=root, bev=0.001, rot=(pitch, 0, math.radians(-5)))

    # 4. Ceramic/Titanium Curling Wand on Kickstand (Center-Right, X = +0.075 m)
    cyl_axis("curling_wand_handle", 0.016, 0.125, (0.075, 0.055, 0.032), mat=M["dryer_body"], parent=root,
             rot=(math.radians(82), 0, math.radians(4)), verts=20, bev=0.003)
    cyl_axis("curling_wand_barrel", 0.014, 0.155, (0.070, -0.075, 0.045), mat=M["titanium_rose"], parent=root,
             rot=(math.radians(82), 0, math.radians(4)), verts=24, bev=0.002)
    cyl_axis("curling_wand_cool_tip", 0.013, 0.024, (0.065, -0.158, 0.055), mat=M["frame_black"], parent=root,
             rot=(math.radians(82), 0, math.radians(4)), verts=18, bev=0.003)
    # Wire safety kickstand prop
    std.rbox("curling_wand_stand", (0.036, 0.006, 0.028), (0.072, -0.010, 0.022), mat=M["chrome"], parent=root, bev=0.002, rot=(math.radians(-15), 0, 0))

    # 5. Brushed Stainless Countertop Organizer Cylinder with 3 Radial Blowout Brushes (Right Side, X = +0.165 m)
    cyl_axis("brush_cup_holder", 0.052, 0.135, (0.165, 0.025, 0.078), mat=M["stainless"], parent=root, verts=28, bev=0.003)
    cyl_axis("brush_cup_collar", 0.054, 0.016, (0.165, 0.025, 0.138), mat=M["titanium_rose"], parent=root, verts=28, bev=0.002)

    # 3 Ceramic Thermal Round Styling Brushes splayed in cup
    brush_specs = [
        (0.148, 0.015, 0.024, (math.radians(-10), math.radians(-12), 0)),
        (0.182, 0.018, 0.019, (math.radians(6), math.radians(14), 0)),
        (0.162, 0.045, 0.015, (math.radians(14), math.radians(-4), 0)),
    ]
    for bi, (bx, by, br, brot) in enumerate(brush_specs):
        # Handle inside cup
        cyl_axis(f"round_brush_handle_{bi}", 0.009, 0.140, (bx, by, 0.115), mat=M["frame_black"], parent=root, rot=brot, verts=16)
        # Vented ceramic thermal barrel above cup
        cyl_axis(f"round_brush_barrel_{bi}", br * 0.68, 0.105, (bx, by, 0.205), mat=M["titanium_rose"], parent=root, rot=brot, verts=20)
        # Outer bristle cylinder aura
        cyl_axis(f"round_brush_bristles_{bi}", br, 0.098, (bx, by, 0.205), mat=M["bristle_boar"], parent=root, rot=brot, verts=20, bev=0.003)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building dress_salon (3 variants)...")
    r_trolley = build_rolling_colourist_trolley_kit(0.0, M)
    r_backbar = build_backbar_shampoo_towel_cluster(0.85, M)
    r_station = build_station_appliance_tray_set(1.65, M)
    roots = [r_trolley, r_backbar, r_station]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total dress_salon tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("dress_salon", roots, here=HERE,
                    proof_views=((-35, 18), (0, 12), (145, 20)),
                    res=720, samples=48, extra_dist=1.15)
    elapsed = time.time() - t0
    print(f"FINISHED dress_salon: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
