"""AVITOR Standard Kit: dress_spa (Tier 5 B4 Interior Dressing Packs, asset #137).
Curated luxury spa dressing groups: hot basalt stone aromatherapy tray, bamboo/brass linen & robe valet rack, zen candle & singing bowl cluster.

Variants:
  - hot_stone_aromatherapy_tray:    Teak tray arrangement (520 x 360 x 165 mm) with bamboo steamer box holding smooth black
                                    basalt massage stones, ceramic essential oil burner, amber dropper bottles, and frangipani bowl.
  - spa_linen_robe_valet_rack:      Freestanding bamboo/brass valet stand (660 x 440 x 1460 mm) with draped waffle-weave spa
                                    bathrobe, stacked plush bath sheets, and woven spa slippers on lower slat shelf.
  - zen_candle_singing_bowl_cluster: Meditative relaxation console grouping (540 x 360 x 310 mm) with multi-height pillar candles
                                    in hurricane glass cylinders, hammered brass Tibetan singing bowl on silk cushion, and rolled hand towels.

Real dimensions:
  - hot_stone_aromatherapy_tray:    520 x 360 x 165 mm (Teak serving tray, Ø180 mm bamboo steamer, 30 ml/50 ml essential oil droppers).
  - spa_linen_robe_valet_rack:      660 x 440 x 1460 mm (Hospitality freestanding towel & robe valet stand, 420 mm wooden hanger).
  - zen_candle_singing_bowl_cluster: 540 x 360 x 310 mm (Hurricane cylinders Ø100–120 x 180–280 mm, Ø160 mm Tibetan singing bowl).

Origin: (0, 0, 0) at bottom center of each group (countertop surface for trays/clusters, floor for valet rack). Front faces -Y.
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


def pebble(name, radii, loc, mat, parent, rot=(0, 0, 0)):
    """Smooth organic river/basalt pebble or cushion using a scaled UV sphere."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector(radii), verts=bm.verts)
    ob = std._mesh_obj(name, bm, mat, parent, smooth=True)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def mats():
    S = std._srgb
    return dict(
        teak_wood=std._principled("spa_teak_oiled", S("#6E472B"), rough=0.38, coat=0.25, noise=0.07, bump=0.04),
        bamboo_warm=std._principled("spa_bamboo_natural", S("#C8A26A"), rough=0.42, noise=0.08, bump=0.04),
        basalt_stone=std._principled("spa_basalt_volcanic_black", S("#1F2124"), rough=0.36, coat=0.2, noise=0.09, bump=0.06),
        brass_hammered=std._principled("spa_brass_hammered_antique", S("#C99E48"), rough=0.24, metal=1.0, noise=0.10, bump=0.08),
        brass_brushed=std.M("brass"),
        amber_glass=std._principled("spa_amber_dropper_glass", S("#78350D"), rough=0.10, coat=0.8, trans=0.35, ior=1.52, noise=0.02),
        hurricane_glass=std._principled("spa_hurricane_clear_glass", S("#F4F8FA"), rough=0.05, coat=0.9, trans=0.82, ior=1.50, noise=0.0),
        ceramic_celadon=std._principled("spa_ceramic_celadon_green", S("#9DB09E"), rough=0.20, coat=0.65, noise=0.03),
        ceramic_sand=std._principled("spa_ceramic_stoneware_sand", S("#DFD7C8"), rough=0.45, noise=0.08, bump=0.05),
        linen_ecru=std._principled("spa_waffle_linen_ecru", S("#EFECE4"), rough=0.82, sheen=0.45, noise=0.10, bump=0.08),
        towel_ivory=std._principled("spa_plush_cotton_ivory", S("#F7F5F0"), rough=0.78, sheen=0.40, noise=0.08, bump=0.05),
        towel_sage=std._principled("spa_plush_cotton_sage", S("#8A9A86"), rough=0.78, sheen=0.40, noise=0.08, bump=0.05),
        silk_burgundy=std._principled("spa_silk_brocade_crimson", S("#7A2326"), rough=0.35, sheen=0.65, coat=0.2, noise=0.05),
        candle_wax=std._principled("spa_beeswax_ivory", S("#F3EAD6"), rough=0.38, coat=0.2, noise=0.03),
        candle_flame=std._principled("spa_candle_flame_warm", S("#FFAE38"), rough=0.3, emis=S("#FFA828"), emis_s=14.0, noise=0.0),
        frangipani_petal=std._principled("spa_petal_creamy_white", S("#FAF8F2"), rough=0.45, sheen=0.3, noise=0.02),
        frangipani_center=std._principled("spa_petal_gold_heart", S("#E8A828"), rough=0.45, noise=0.03),
        rubber_bulb=std._principled("spa_pipette_rubber_black", S("#1A1B1C"), rough=0.68, noise=0.05),
        slate_stone=std._principled("spa_slate_plinth_dark", S("#2B2D30"), rough=0.52, noise=0.10, bump=0.08),
    )


# ---------------------------------------------------------------- Variant 1: Hot Stone Aromatherapy Tray
def build_hot_stone_aromatherapy_tray(x_off, M):
    """520 x 360 x 165 mm teak tray with bamboo basalt stone steamer, oil burner, dropper bottles & frangipani bowl."""
    root = std.root("dress_spa__hot_stone_aromatherapy_tray", loc=(x_off, 0, 0))

    # 1. Slatted Oiled Teak Serving Tray (500 x 340 x 36 mm)
    std.rbox("teak_tray_bed", (0.484, 0.324, 0.012), (0, 0, 0.010), mat=M["teak_wood"], parent=root, bev=0.002)
    for sx in (-0.242, 0.242):
        std.rbox(f"teak_rim_x_{sx:+.2f}", (0.016, 0.340, 0.034), (sx, 0, 0.017), mat=M["teak_wood"], parent=root, bev=0.003)
        # Brushed brass carrying bar handle on each end
        cyl_axis(f"tray_brass_handle_{sx:+.2f}", 0.005, 0.140, (sx, 0, 0.042), mat=M["brass_brushed"], parent=root, axis="Y", verts=16)
    for sy in (-0.162, 0.162):
        std.rbox(f"teak_rim_y_{sy:+.2f}", (0.500, 0.016, 0.030), (0, sy, 0.015), mat=M["teak_wood"], parent=root, bev=0.003)

    # 2. Left Side: Circular Bamboo Steamer Box (Ø180 mm) Open with Smooth Black Basalt Massage Stones
    bx, by = -0.115, 0.010
    cyl_axis("bamboo_steamer_drum", 0.090, 0.068, (bx, by, 0.050), mat=M["bamboo_warm"], parent=root, verts=32, bev=0.003)
    cyl_axis("bamboo_steamer_band", 0.092, 0.014, (bx, by, 0.072), mat=M["bamboo_warm"], parent=root, verts=32, bev=0.002)
    # Folded white linen liner cloth inside steamer
    cyl_axis("steamer_linen_bed", 0.082, 0.016, (bx, by, 0.074), mat=M["towel_ivory"], parent=root, verts=28, bev=0.006)
    # Bamboo lid leaning angled against rear of steamer
    cyl_axis("bamboo_steamer_lid", 0.092, 0.024, (bx - 0.025, by + 0.095, 0.098),
             mat=M["bamboo_warm"], parent=root, rot=(math.radians(-58), 0, math.radians(15)), verts=32, bev=0.003)

    # 7 Smooth Heated Black Volcanic Basalt Massage Stones arranged inside steamer
    stone_specs = [
        (bx - 0.032, by - 0.022, 0.090, (0.034, 0.026, 0.014), (0.1, 0.2, 0.4)),
        (bx + 0.030, by - 0.020, 0.090, (0.032, 0.025, 0.014), (-0.1, -0.15, -0.3)),
        (bx - 0.028, by + 0.028, 0.092, (0.030, 0.024, 0.015), (0.2, -0.1, 0.8)),
        (bx + 0.028, by + 0.026, 0.092, (0.031, 0.024, 0.014), (-0.15, 0.2, -0.6)),
        (bx, by, 0.104, (0.036, 0.028, 0.015), (0.05, -0.12, 0.2)),
        (bx - 0.018, by - 0.005, 0.114, (0.024, 0.019, 0.011), (0.25, 0.1, -0.4)),
        (bx + 0.020, by + 0.005, 0.114, (0.023, 0.018, 0.011), (-0.2, -0.18, 0.5)),
    ]
    for si, (sx, sy, sz, srad, srot) in enumerate(stone_specs):
        pebble(f"basalt_stone_{si}", srad, (sx, sy, sz), M["basalt_stone"], root, rot=srot)

    # 3. Rear-Right: Ceramic Essential Oil Diffuser / Burner with Warm Candlelight Glow
    ox, oy = 0.065, 0.060
    cyl_axis("oil_burner_body", 0.046, 0.088, (ox, oy, 0.060), mat=M["ceramic_sand"], parent=root, verts=28, bev=0.005)
    # Top concave oil warming dish
    cyl_axis("oil_burner_dish", 0.048, 0.016, (ox, oy, 0.108), mat=M["ceramic_celadon"], parent=root, verts=28, bev=0.004)
    # Glowing tea-light inside lower chamber
    cyl_axis("tealight_cup", 0.019, 0.014, (ox, oy - 0.012, 0.030), mat=M["brass_brushed"], parent=root, verts=20)
    pebble("tealight_flame", (0.006, 0.006, 0.014), (ox, oy - 0.012, 0.046), M["candle_flame"], root)

    # 4. Front-Center: Trio of Amber Glass Essential Oil Dropper Bottles (50 ml, 30 ml, 30 ml)
    dropper_specs = [
        (0.035, -0.075, 0.022, 0.078),
        (0.092, -0.082, 0.018, 0.066),
        (0.142, -0.068, 0.018, 0.066),
    ]
    for di, (dx, dy, dr, dh) in enumerate(dropper_specs):
        cyl_axis(f"dropper_bottle_{di}", dr, dh, (dx, dy, 0.016 + dh / 2), mat=M["amber_glass"], parent=root, verts=24, bev=0.003)
        cyl_axis(f"dropper_label_{di}", dr + 0.0005, dh * 0.52, (dx, dy, 0.016 + dh * 0.48), mat=M["towel_ivory"], parent=root, verts=24, cap=False, bev=0)
        cyl_axis(f"dropper_collar_{di}", dr * 0.52, 0.014, (dx, dy, 0.016 + dh + 0.007), mat=M["brass_brushed"], parent=root, verts=18)
        cyl_axis(f"dropper_pipette_bulb_{di}", dr * 0.36, 0.024, (dx, dy, 0.016 + dh + 0.024), mat=M["rubber_bulb"], parent=root, verts=16, bev=0.004)

    # 5. Right Side: Celadon Ceramic Offering Bowl with Floating Tropical Frangipani Blossoms
    fx, fy = 0.165, 0.045
    bm_bowl = bmesh.new()
    bmesh.ops.create_cone(bm_bowl, cap_ends=True, cap_tris=False, segments=28, radius1=0.036, radius2=0.062, depth=0.042)
    ob_bowl = std._mesh_obj("frangipani_bowl", bm_bowl, M["ceramic_celadon"], root, smooth=True)
    ob_bowl.location = (fx, fy, 0.037)
    std.bevel(ob_bowl, 0.003, 2)
    # Two 5-petal frangipani flowers inside bowl
    for fl_i, (flx, fly, flz) in enumerate(((fx - 0.018, fy - 0.010, 0.060), (fx + 0.020, fy + 0.012, 0.062))):
        pebble(f"flower_heart_{fl_i}", (0.007, 0.007, 0.004), (flx, fly, flz + 0.002), M["frangipani_center"], root)
        for pi in range(5):
            ang = 2 * math.pi * pi / 5 + fl_i * 0.5
            px = flx + 0.013 * math.cos(ang)
            py = fly + 0.013 * math.sin(ang)
            pebble(f"flower_petal_{fl_i}_{pi}", (0.012, 0.007, 0.003), (px, py, flz),
                   M["frangipani_petal"], root, rot=(math.radians(12), 0, ang))

    return root


# ---------------------------------------------------------------- Variant 2: Spa Linen & Robe Valet Rack
def build_spa_linen_robe_valet_rack(x_off, M):
    """660 x 440 x 1460 mm freestanding bamboo & brushed brass valet rack with draped waffle robe, bath towels & slippers."""
    root = std.root("dress_spa__spa_linen_robe_valet_rack", loc=(x_off, 0, 0))

    # 1. Heavy Base Plinth & Slatted Lower Shoe/Towel Deck (640 x 420 mm)
    for sy in (-0.180, 0.180):
        std.rbox(f"base_runner_y_{sy:+.2f}", (0.640, 0.036, 0.032), (0, sy, 0.016), mat=M["bamboo_warm"], parent=root, bev=0.004)
    for sx in (-0.295, 0.295):
        std.rbox(f"base_cross_x_{sx:+.2f}", (0.036, 0.396, 0.032), (sx, 0, 0.016), mat=M["bamboo_warm"], parent=root, bev=0.004)

    # 7 Bamboo Deck Slats running along Y at Z = 0.085 m
    for si in range(7):
        sx = -0.252 + si * 0.084
        std.rbox(f"lower_deck_slat_{si}", (0.052, 0.380, 0.016), (sx, 0, 0.085), mat=M["bamboo_warm"], parent=root, bev=0.003)

    # Mid-level towel shelf at Z = 0.440 m (right side bay X = -0.020 to +0.295 m)
    for sy in (-0.165, 0.165):
        std.rbox(f"mid_shelf_rail_{sy:+.2f}", (0.330, 0.024, 0.022), (0.135, sy, 0.440), mat=M["bamboo_warm"], parent=root, bev=0.003)
    for si in range(5):
        sx = -0.005 + si * 0.070
        std.rbox(f"mid_shelf_slat_{si}", (0.045, 0.340, 0.014), (sx, 0, 0.452), mat=M["bamboo_warm"], parent=root, bev=0.002)

    # 2. Upright Bamboo Columns & Brushed Brass Top Valet Rail (H = 1.440 m)
    for sx in (-0.285, 0.285):
        cyl_axis(f"valet_upright_{sx:+.2f}", 0.018, 1.400, (sx, 0, 0.715), mat=M["bamboo_warm"], parent=root, axis="Z", verts=24)
        # Brass ferrules at bottom and top
        cyl_axis(f"brass_ferrule_bot_{sx:+.2f}", 0.020, 0.055, (sx, 0, 0.045), mat=M["brass_brushed"], parent=root, axis="Z", verts=24)
        cyl_axis(f"brass_ferrule_top_{sx:+.2f}", 0.020, 0.065, (sx, 0, 1.395), mat=M["brass_brushed"], parent=root, axis="Z", verts=24)
        # Side towel stabilizing struts
        for sy in (-0.165, 0.165):
            cyl_axis(f"side_strut_{sx:+.2f}_{sy:+.2f}", 0.012, 0.440, (sx, sy, 0.235), mat=M["bamboo_warm"], parent=root, axis="Z", verts=16)

    # Top Horizontal Brushed Brass Hanging Bar (Z = 1.420 m)
    cyl_axis("top_brass_garment_rail", 0.014, 0.610, (0, 0, 1.420), mat=M["brass_brushed"], parent=root, axis="X", verts=24)
    # Secondary brass hand-towel bar on right side at Z = 0.880 m
    cyl_axis("mid_brass_towel_bar", 0.010, 0.330, (0.135, -0.165, 0.880), mat=M["brass_brushed"], parent=root, axis="X", verts=20)

    # 3. Draped Luxury Waffle-Weave Spa Bathrobe on Contoured Wooden Hanger (Left Side, X = -0.125 m)
    hx = -0.125
    # Brass hanger hook around top bar
    std.torus("hanger_hook", 0.022, 0.0035, (hx, 0, 1.425), mat=M["brass_brushed"], parent=root, rot=(0, math.pi / 2, 0), major=24, minor=10)
    # Contoured wooden hanger shoulders
    for side_s in (-1, 1):
        std.rbox(f"hanger_wing_{side_s}", (0.210, 0.022, 0.026), (hx + side_s * 0.095, 0, 1.365),
                 mat=M["teak_wood"], parent=root, bev=0.005, rot=(0, side_s * math.radians(16), 0))

    # Sculpted draped robe torso, shawl collar, sleeves, and tied waist sash (Z = 0.340 to 1.375 m)
    std.rbox("robe_shoulder_yoke", (0.390, 0.135, 0.120), (hx, 0, 1.315), mat=M["linen_ecru"], parent=root, bev=0.035, seg=4)
    # Main vertically pleated robe body
    for pi, px_off in enumerate((-0.095, -0.032, 0.032, 0.095)):
        std.rbox(f"robe_drape_fold_{pi}", (0.072, 0.125 - (pi % 2) * 0.018, 0.960),
                 (hx + px_off, 0, 0.820), mat=M["linen_ecru"], parent=root, bev=0.024, seg=3)
    # Plush rolled shawl collar V-lapels
    for side_s in (-1, 1):
        std.rbox(f"robe_shawl_lapel_{side_s}", (0.052, 0.148, 0.340), (hx + side_s * 0.042, -0.012, 1.195),
                 mat=M["towel_ivory"], parent=root, bev=0.018, seg=3, rot=(0, side_s * math.radians(-10), 0))
    # Left & Right hanging sleeves
    for side_s in (-1, 1):
        cyl_axis(f"robe_sleeve_{side_s}", 0.048, 0.560, (hx + side_s * 0.175, 0, 1.035),
                 mat=M["linen_ecru"], parent=root, rot=(0, side_s * math.radians(-6), 0), verts=24, bev=0.012)
        cyl_axis(f"robe_cuff_{side_s}", 0.052, 0.055, (hx + side_s * 0.202, 0, 0.775),
                 mat=M["towel_ivory"], parent=root, rot=(0, side_s * math.radians(-6), 0), verts=24, bev=0.008)
    # Waist belt & tied sash tails
    std.rbox("robe_waist_belt", (0.295, 0.142, 0.048), (hx, 0, 0.865), mat=M["linen_ecru"], parent=root, bev=0.014, seg=3)
    std.rbox("robe_belt_knot", (0.062, 0.055, 0.058), (hx - 0.015, -0.068, 0.860), mat=M["linen_ecru"], parent=root, bev=0.015)
    for ti, tx_off in enumerate((-0.032, 0.012)):
        std.rbox(f"robe_sash_tail_{ti}", (0.042, 0.018, 0.310), (hx + tx_off, -0.072, 0.695),
                 mat=M["linen_ecru"], parent=root, bev=0.006, rot=(0, math.radians(-5 + ti * 10), 0))

    # 4. Mid-Shelf Stack of Plush Folded Bath Sheets & Draped Sage Hand Towel (Right Side, X = +0.135 m)
    for ti in range(3):
        t_mat = M["towel_ivory"] if ti != 1 else M["towel_sage"]
        std.rbox(f"folded_bath_sheet_{ti}", (0.270, 0.310, 0.054), (0.135, 0, 0.486 + ti * 0.052), mat=t_mat, parent=root, bev=0.018, seg=3)

    # Sage hand towel draped over mid brass bar at Z = 0.880 m
    std.rbox("draped_hand_towel_front", (0.180, 0.018, 0.240), (0.135, -0.175, 0.765), mat=M["towel_sage"], parent=root, bev=0.006)
    std.rbox("draped_hand_towel_back", (0.180, 0.018, 0.210), (0.135, -0.153, 0.780), mat=M["towel_sage"], parent=root, bev=0.006)
    cyl_axis("draped_hand_towel_fold", 0.018, 0.180, (0.135, -0.164, 0.884), mat=M["towel_sage"], parent=root, axis="X", verts=20, bev=0.004)

    # 5. Lower Deck Slat Shelf: Pair of Woven Raffia Spa Slippers (X = +0.135 m, Z = 0.095 m)
    for si, sx_off in enumerate((0.075, 0.195)):
        std.rbox(f"slipper_sole_{si}", (0.096, 0.255, 0.016), (sx_off, -0.010, 0.101), mat=M["bamboo_warm"], parent=root, bev=0.007, seg=3)
        std.rbox(f"slipper_strap_{si}", (0.098, 0.095, 0.038), (sx_off, -0.035, 0.122), mat=M["linen_ecru"], parent=root, bev=0.012, seg=3)

    return root


# ---------------------------------------------------------------- Variant 3: Zen Candle & Singing Bowl Cluster
def build_zen_candle_singing_bowl_cluster(x_off, M):
    """540 x 360 x 310 mm meditative console cluster: 3 hurricane pillar candles, hammered brass singing bowl & rolled towels."""
    root = std.root("dress_spa__zen_candle_singing_bowl_cluster", loc=(x_off, 0, 0))

    # 1. Grounded Dark Slate Plinth Board (520 x 340 x 18 mm)
    std.rbox("slate_console_plinth", (0.520, 0.340, 0.018), (0, 0, 0.009), mat=M["slate_stone"], parent=root, bev=0.004, seg=2)

    # 2. Left/Rear Trio of Multi-Height Hurricane Glass Cylinders with Glowing Beeswax Pillar Candles
    candle_specs = [
        (-0.165, 0.055, 0.056, 0.285, 0.038, 0.210),  # Tall rear-left
        (-0.055, 0.075, 0.050, 0.225, 0.034, 0.155),  # Medium rear-center
        (-0.135, -0.065, 0.046, 0.170, 0.032, 0.110), # Low front-left
    ]
    for ci, (cx, cy, gr, gh, cr, ch) in enumerate(candle_specs):
        # Brushed brass hurricane coaster base
        cyl_axis(f"hurricane_brass_base_{ci}", gr + 0.003, 0.016, (cx, cy, 0.026), mat=M["brass_brushed"], parent=root, verts=28, bev=0.002)
        # Clear glass cylinder chimney
        cyl_axis(f"hurricane_glass_{ci}", gr, gh, (cx, cy, 0.034 + gh / 2), mat=M["hurricane_glass"], parent=root, verts=32, cap=False, bev=0.001)
        # Ivory beeswax pillar candle inside
        cyl_axis(f"pillar_candle_wax_{ci}", cr, ch, (cx, cy, 0.034 + ch / 2), mat=M["candle_wax"], parent=root, verts=28, bev=0.004)
        # Warm glowing teardrop candle flame
        pebble(f"pillar_candle_flame_{ci}", (0.007, 0.007, 0.018), (cx, cy, 0.034 + ch + 0.014), M["candle_flame"], root)

    # 3. Front-Center: Hammered Brass Tibetan Singing Bowl on Tufted Crimson Silk Brocade Cushion + Mallet
    bx, by = 0.045, -0.045
    # Plush ring cushion (torus + inner pillow)
    std.torus("singing_bowl_cushion_ring", 0.062, 0.022, (bx, by, 0.038), mat=M["silk_burgundy"], parent=root, major=28, minor=14)
    cyl_axis("singing_bowl_cushion_core", 0.055, 0.026, (bx, by, 0.034), mat=M["silk_burgundy"], parent=root, verts=24, bev=0.008)
    # Corner gold tassels
    for ti in range(4):
        ang = math.pi / 4 + ti * math.pi / 2
        pebble(f"cushion_tassel_{ti}", (0.010, 0.010, 0.007), (bx + 0.080 * math.cos(ang), by + 0.080 * math.sin(ang), 0.026),
               M["brass_brushed"], root)

    # Hand-hammered Tibetan singing bowl (Ø156 mm, H 82 mm)
    bm_sb = bmesh.new()
    bmesh.ops.create_uvsphere(bm_sb, u_segments=32, v_segments=16, radius=0.078)
    # Flatten bottom and slice top hemisphere to form deep resonant bowl
    for v in list(bm_sb.verts):
        if v.co.z > 0.028:
            bm_sb.verts.remove(v)
        elif v.co.z < -0.052:
            v.co.z = -0.052
    bmesh.ops.ContextualCreate(bm_sb, geom=bm_sb.edges) if hasattr(bmesh.ops, "ContextualCreate") else None
    ob_sb = std._mesh_obj("tibetan_singing_bowl", bm_sb, M["brass_hammered"], root, smooth=True)
    ob_sb.location = (bx, by, 0.098)
    # Solidify rim torus on singing bowl mouth
    std.torus("singing_bowl_lip", 0.073, 0.0045, (bx, by, 0.124), mat=M["brass_hammered"], parent=root, major=32, minor=12)

    # Wooden Striker Mallet (Puja stick) with suede leather wrap resting across bowl rim
    cyl_axis("striker_mallet_wood", 0.013, 0.165, (bx + 0.022, by - 0.010, 0.136),
             mat=M["teak_wood"], parent=root, rot=(math.radians(78), 0, math.radians(-32)), verts=20, bev=0.003)
    cyl_axis("striker_mallet_suede", 0.0145, 0.075, (bx - 0.005, by - 0.028, 0.142),
             mat=M["silk_burgundy"], parent=root, rot=(math.radians(78), 0, math.radians(-32)), verts=20, bev=0.002)

    # 4. Right Side: Trio of Spa Rolled Hand Towels Tied with Bamboo Cords on Teak Platter
    tx, ty = 0.175, 0.035
    std.rbox("towel_sub_coaster", (0.140, 0.210, 0.012), (tx, ty, 0.024), mat=M["teak_wood"], parent=root, bev=0.003)
    towel_rolls = [
        (tx - 0.034, ty, 0.062, M["towel_ivory"]),
        (tx + 0.034, ty, 0.062, M["towel_ivory"]),
        (tx, ty, 0.118, M["towel_sage"]),
    ]
    for ri, (rx, ry, rz, rmat) in enumerate(towel_rolls):
        cyl_axis(f"zen_rolled_towel_{ri}", 0.032, 0.175, (rx, ry, rz), mat=rmat, parent=root, axis="Y", verts=24, bev=0.007, seg=3)
        cyl_axis(f"zen_towel_tie_{ri}", 0.033, 0.012, (rx, ry, rz), mat=M["bamboo_warm"], parent=root, axis="Y", verts=24)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building dress_spa (3 variants)...")
    r_tray = build_hot_stone_aromatherapy_tray(0.0, M)
    r_valet = build_spa_linen_robe_valet_rack(0.95, M)
    r_zen = build_zen_candle_singing_bowl_cluster(1.90, M)
    roots = [r_tray, r_valet, r_zen]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total dress_spa tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("dress_spa", roots, here=HERE,
                    proof_views=((-35, 16), (0, 10), (145, 18)),
                    res=720, samples=48, extra_dist=1.15)
    elapsed = time.time() - t0
    print(f"FINISHED dress_spa: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
