"""AVITOR Standard Kit: wardrobe (Film 01 Residential Support pack, asset #75).
Architectural Residential Wardrobes, Walk-In Closets & Bedroom Storage Systems.

Variants:
  - walk_in_glass_illuminated: Luxury 4-door floor-to-ceiling wardrobe (~2400 x 620 x 2400 mm) with bronze-tinted
                               tempered glass doors in slim anodized black aluminium frames, integrated vertical warm
                               LED wardrobe strip lighting, internal hanging garment rods, shoe shelves, and velvet
                               jewelry drawer stack.
  - sliding_fluted_oak_doors: Modern bedroom wardrobe (~2200 x 650 x 2200 mm) with dual soft-close sliding doors in
                              vertical fluted natural white oak veneer and matte champagne recessed finger pulls.
  - hinged_minimalist_matte_lacquer: Contemporary 3-bay hinged wardrobe (~1800 x 600 x 2300 mm) in matte warm grey
                                     lacquer with full-height integrated J-pull handle channels and top luggage loft
                                     cabinets.

Real dimensions:
  - walk_in_glass_illuminated: 2400 x 620 x 2400 mm (4 bays of 600 mm width).
  - sliding_fluted_oak_doors: 2200 x 650 x 2200 mm (2 overlapping sliding doors of 1110 mm width).
  - hinged_minimalist_matte_lacquer: 1800 x 600 x 2300 mm (3 bays of 600 mm, lower doors H 1800 mm + top loft H 420 mm).
  - Standards: EN 14749 (Domestic and kitchen storage units), ISO 7170 (Furniture storage units), Poliform Senzafine / Molteni&C Gliss Master.

Origin: (0, 0, 0) at floor level against back wall (wall at Y = 0, wardrobe extends forward into -Y, front faces -Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.002, seg=2, cap=True):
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
    # Carcass & Wood Veneers
    m_walnut_dark = std._principled("wood_walnut_carcass", S("#3B281E"), rough=0.40, noise=0.06, bump=0.03)
    m_oak_natural = std._principled("wood_oak_white_fluted", S("#C7AC87"), rough=0.44, noise=0.07, bump=0.04)
    m_lacquer_grey = std._principled("lacquer_matte_warm_grey", S("#B9B4AC"), rough=0.32, coat=0.15, noise=0.03)
    m_lacquer_dark = std._principled("lacquer_recess_charcoal", S("#262729"), rough=0.45, noise=0.03)

    # Metals & Frames
    m_alu_black = std._principled("alu_anodized_black", S("#18191B"), rough=0.28, metal=0.90, noise=0.03)
    m_brass_champagne = std._principled("metal_champagne_matte", S("#C5A871"), rough=0.25, metal=1.0, noise=0.03)
    m_gunmetal_rod = std._principled("metal_gunmetal_brushed", S("#383B3E"), rough=0.24, metal=1.0, noise=0.03)

    # Glass & Lighting
    m_glass_bronze = std._principled("glass_tempered_bronze", S("#6E5846"), rough=0.03, trans=0.78, ior=1.52, noise=0.0)
    m_led_warm = std._principled("led_wardrobe_warm_2700k", (1.0, 0.92, 0.78), rough=0.2,
                                 emis=(1.0, 0.88, 0.68), emis_s=8.0, noise=0.0)

    # Interior Soft Goods & Garments
    m_velvet_taupe = std._principled("velvet_jewelry_taupe", S("#8E8276"), rough=0.78, sheen=0.8, noise=0.06)
    m_garment_linen = std._principled("garment_linen_cream", S("#E2DDD3"), rough=0.72, sheen=0.5, noise=0.05)
    m_garment_navy = std._principled("garment_wool_navy", S("#253042"), rough=0.70, sheen=0.5, noise=0.05)
    m_garment_camel = std._principled("garment_cashmere_camel", S("#AD835A"), rough=0.68, sheen=0.6, noise=0.05)
    m_leather_cognac = std._principled("leather_shoe_cognac", S("#7A4424"), rough=0.35, coat=0.3, noise=0.04)

    return dict(
        walnut_dark=m_walnut_dark,
        oak_natural=m_oak_natural,
        lacquer_grey=m_lacquer_grey,
        lacquer_dark=m_lacquer_dark,
        alu_black=m_alu_black,
        brass_champagne=m_brass_champagne,
        gunmetal_rod=m_gunmetal_rod,
        glass_bronze=m_glass_bronze,
        led_warm=m_led_warm,
        velvet_taupe=m_velvet_taupe,
        garment_linen=m_garment_linen,
        garment_navy=m_garment_navy,
        garment_camel=m_garment_camel,
        leather_cognac=m_leather_cognac,
    )

# ---------------------------------------------------------------- Variant 1: Walk-In Glass Illuminated Wardrobe
def build_walk_in_glass_illuminated(x_off, M):
    """2400 x 620 x 2400 mm luxury 4-door bronze glass wardrobe with LED strips, hanging rods, shoes & velvet drawers."""
    root = std.root("wardrobe__walk_in_glass_illuminated", loc=(x_off, 0, 0))
    W, D, H = 2.400, 0.620, 2.400
    t_panel = 0.022
    plinth_h = 0.060

    # 1. Outer Dark Smoked Walnut Carcass & Plinth
    # Recessed black plinth base (2380 x 580 x 60 mm)
    std.rbox("plinth_base", (W - 0.020, D - 0.040, plinth_h), (0, -D / 2 + 0.010, plinth_h / 2), mat=M["alu_black"], parent=root, bev=0.002)
    # Bottom floor deck, top crown deck, back panel
    std.rbox("carcass_bottom", (W, D - 0.020, t_panel), (0, -(D - 0.020) / 2, plinth_h + t_panel / 2), mat=M["walnut_dark"], parent=root, bev=0.002)
    std.rbox("carcass_top",    (W, D - 0.020, t_panel), (0, -(D - 0.020) / 2, H - t_panel / 2), mat=M["walnut_dark"], parent=root, bev=0.002)
    std.rbox("carcass_back",   (W - 0.010, 0.016, H - plinth_h), (0, -0.008, plinth_h + (H - plinth_h) / 2), mat=M["walnut_dark"], parent=root, bev=0.002)

    # 5 Vertical dividers creating 4 bays (each bay ~578 mm inner width)
    div_xs = [-1.200 + t_panel / 2, -0.600, 0.0, 0.600, 1.200 - t_panel / 2]
    inner_h = H - plinth_h - 2 * t_panel
    inner_z_mid = plinth_h + t_panel + inner_h / 2
    for i, dx in enumerate(div_xs):
        std.rbox(f"carcass_div_{i}", (t_panel, D - 0.024, inner_h), (dx, -(D - 0.024) / 2, inner_z_mid), mat=M["walnut_dark"], parent=root, bev=0.002)

    # 2. Integrated Vertical Warm 2700K LED Strip Lighting along all 4 bays (left & right front interior stiles)
    for bi in range(4):
        bx_center = -0.900 + bi * 0.600
        for side in (-1, 1):
            lx = bx_center + side * 0.276
            std.rbox(f"led_strip_b{bi}_{side}", (0.006, 0.010, inner_h - 0.040), (lx, -0.520, inner_z_mid), mat=M["led_warm"], parent=root, bev=0.001)

    # 3. Internal Organization across the 4 Bays
    # Top shelf across all 4 bays at Z = 2.020 m
    for bi in range(4):
        bx = -0.900 + bi * 0.600
        std.rbox(f"top_shelf_b{bi}", (0.576, 0.540, 0.020), (bx, -0.290, 2.020), mat=M["walnut_dark"], parent=root, bev=0.002)

    # Bay 0 (Leftmost, X = -0.900) & Bay 3 (Rightmost, X = +0.900): Full-height hanging garment rods + tailored garments
    for bi, bx in ((0, -0.900), (3, 0.900)):
        cyl_axis(f"hang_rod_b{bi}", 0.012, 0.576, (bx, -0.310, 1.940), mat=M["gunmetal_rod"], parent=root, axis="X", verts=16)
        # Hang 5 tailored garments per rod
        g_mats = [M["garment_navy"], M["garment_linen"], M["garment_camel"], M["garment_navy"], M["garment_linen"]]
        for gi in range(5):
            gx = bx - 0.180 + gi * 0.090
            gh = 0.950 if gi % 2 == 0 else 1.120
            # Hanger hook & shoulder bar
            std.rbox(f"hanger_bar_{bi}_{gi}", (0.014, 0.400, 0.024), (gx, -0.310, 1.880), mat=M["walnut_dark"], parent=root, bev=0.003)
            cyl_axis(f"hanger_hook_{bi}_{gi}", 0.003, 0.060, (gx, -0.310, 1.915), mat=M["brass_champagne"], parent=root, axis="Z", verts=8, bev=0)
            # Garment drape body
            std.rbox(f"garment_{bi}_{gi}", (0.048, 0.440, gh), (gx, -0.310, 1.870 - gh / 2), mat=g_mats[gi], parent=root, bev=0.012, seg=3)

    # Lower shoe shelf in Bay 0 and Bay 3 at Z = 0.360 m + angled shoe display
    for bi, bx in ((0, -0.900), (3, 0.900)):
        std.rbox(f"shoe_shelf_b{bi}", (0.576, 0.500, 0.018), (bx, -0.280, 0.360), mat=M["walnut_dark"], parent=root, bev=0.002, rot=(math.radians(8), 0, 0))
        for si in (-0.140, 0.140):
            std.rbox(f"shoe_pair_{bi}_{si}", (0.190, 0.270, 0.095), (bx + si, -0.280, 0.420), mat=M["leather_cognac"], parent=root, bev=0.015, seg=3)

    # Bay 1 (Center-Left, X = -0.300) & Bay 2 (Center-Right, X = +0.300): Velvet Jewelry Drawer Stack + Open Shelving
    for bi, bx in ((1, -0.300), (2, 0.300)):
        # Velvet-lined 3-drawer jewelry & accessory chest (Z = 0.520 to 1.060 m)
        std.rbox(f"drawer_chest_top_{bi}", (0.576, 0.540, 0.020), (bx, -0.290, 1.060), mat=M["walnut_dark"], parent=root, bev=0.002)
        for di in range(3):
            dz = 0.600 + di * 0.175
            std.rbox(f"velvet_drawer_{bi}_{di}", (0.570, 0.520, 0.160), (bx, -0.290, dz), mat=M["velvet_taupe"], parent=root, bev=0.004)
            # Champagne slim drawer handle bar
            std.rbox(f"drawer_pull_{bi}_{di}", (0.180, 0.016, 0.012), (bx, -0.556, dz + 0.030), mat=M["brass_champagne"], parent=root, bev=0.002)
        # 2 lower shoe shelves below drawer stack (Z = 0.260 m, 0.430 m)
        for sz in (0.260, 0.430):
            std.rbox(f"mid_shoe_shelf_{bi}_{sz}", (0.576, 0.520, 0.018), (bx, -0.290, sz), mat=M["walnut_dark"], parent=root, bev=0.002)
        # Upper display shelf at Z = 1.520 m with folded cashmere stacks
        std.rbox(f"display_shelf_{bi}", (0.576, 0.520, 0.020), (bx, -0.290, 1.520), mat=M["walnut_dark"], parent=root, bev=0.002)
        for fi in range(3):
            std.rbox(f"folded_knit_{bi}_{fi}", (0.260, 0.340, 0.045), (bx - 0.110, -0.290, 1.555 + fi * 0.048),
                     mat=M["garment_linen"] if fi % 2 == 0 else M["garment_camel"], parent=root, bev=0.008)

    # 4. 4 Full-Height Anodized Black Aluminium Frame Doors with Bronze-Tinted Tempered Glass
    door_h = H - plinth_h - 0.008
    door_z = plinth_h + door_h / 2
    door_w = 0.594
    frame_w = 0.024
    frame_d = 0.022
    y_door = -D + frame_d / 2
    for di in range(4):
        dx = -0.900 + di * 0.600
        # Left & right vertical aluminium stiles
        std.rbox(f"door_stile_l_{di}", (frame_w, frame_d, door_h), (dx - door_w / 2 + frame_w / 2, y_door, door_z), mat=M["alu_black"], parent=root, bev=0.002)
        std.rbox(f"door_stile_r_{di}", (frame_w, frame_d, door_h), (dx + door_w / 2 - frame_w / 2, y_door, door_z), mat=M["alu_black"], parent=root, bev=0.002)
        # Top & bottom horizontal aluminium rails
        rail_w = door_w - 2 * frame_w
        std.rbox(f"door_rail_t_{di}", (rail_w, frame_d, frame_w), (dx, y_door, plinth_h + door_h - frame_w / 2), mat=M["alu_black"], parent=root, bev=0.002)
        std.rbox(f"door_rail_b_{di}", (rail_w, frame_d, frame_w), (dx, y_door, plinth_h + frame_w / 2), mat=M["alu_black"], parent=root, bev=0.002)
        # Bronze-tinted tempered glass pane (6 mm thick)
        std.rbox(f"door_glass_{di}", (rail_w + 0.006, 0.006, door_h - 2 * frame_w + 0.006), (dx, y_door, door_z), mat=M["glass_bronze"], parent=root, bev=0.0)
        # Integrated vertical anodized black / champagne edge pull handle (H = 1100 mm)
        hx = dx + (0.265 if di in (0, 2) else -0.265)
        std.rbox(f"door_handle_{di}", (0.012, 0.028, 0.900), (hx, y_door - 0.018, 1.150), mat=M["alu_black"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: Sliding Fluted Oak Doors Wardrobe
def build_sliding_fluted_oak_doors(x_off, M):
    """2200 x 650 x 2200 mm modern bedroom wardrobe with dual sliding vertical fluted white oak doors & champagne pulls."""
    root = std.root("wardrobe__sliding_fluted_oak_doors", loc=(x_off, 0, 0))
    W, D, H = 2.200, 0.650, 2.200
    plinth_h = 0.060
    t_panel = 0.025

    # 1. Outer Natural White Oak Carcass Frame & Plinth
    std.rbox("oak_plinth", (W - 0.030, D - 0.050, plinth_h), (0, -D / 2 + 0.015, plinth_h / 2), mat=M["lacquer_dark"], parent=root, bev=0.002)
    # Outer left/right side panels, top panel, bottom panel, back panel
    carc_h = H - plinth_h
    carc_z = plinth_h + carc_h / 2
    std.rbox("oak_side_l", (t_panel, D, carc_h), (-W / 2 + t_panel / 2, -D / 2, carc_z), mat=M["oak_natural"], parent=root, bev=0.003)
    std.rbox("oak_side_r", (t_panel, D, carc_h), ( W / 2 - t_panel / 2, -D / 2, carc_z), mat=M["oak_natural"], parent=root, bev=0.003)
    std.rbox("oak_top",    (W - 2 * t_panel, D, t_panel), (0, -D / 2, H - t_panel / 2), mat=M["oak_natural"], parent=root, bev=0.003)
    std.rbox("oak_bottom", (W - 2 * t_panel, D, t_panel), (0, -D / 2, plinth_h + t_panel / 2), mat=M["oak_natural"], parent=root, bev=0.003)
    std.rbox("oak_back",   (W - 2 * t_panel, 0.018, carc_h - 2 * t_panel), (0, -0.009, carc_z), mat=M["oak_natural"], parent=root, bev=0.002)

    # Top and bottom anodized champagne sliding track channels
    std.rbox("sliding_track_top", (W - 2 * t_panel, 0.075, 0.018), (0, -D + 0.042, H - t_panel - 0.009), mat=M["brass_champagne"], parent=root, bev=0.002)
    std.rbox("sliding_track_bot", (W - 2 * t_panel, 0.075, 0.014), (0, -D + 0.042, plinth_h + t_panel + 0.007), mat=M["brass_champagne"], parent=root, bev=0.002)

    # 2. Dual Overlapping Soft-Close Sliding Doors with Vertical Fluted White Oak Veneer
    door_w = 1.095
    door_h = carc_h - 2 * t_panel - 0.016
    door_z = carc_z
    # Left door sits on rear track (Y = -D + 0.060), Right door sits on front track (Y = -D + 0.024)
    door_specs = [
        ("left",  -0.525, -D + 0.060, -0.960),
        ("right",  0.525, -D + 0.024,  0.960),
    ]
    for side_name, dx, dy, pull_x in door_specs:
        # Solid oak door leaf backing (22 mm thick)
        std.rbox(f"sliding_door_base_{side_name}", (door_w, 0.022, door_h), (dx, dy, door_z), mat=M["oak_natural"], parent=root, bev=0.003)
        # Vertical acoustic/architectural oak flutes across the door face (36 flutes per door using array modifier for low & clean mesh)
        n_flutes = 38
        flute_pitch = (door_w - 0.080) / n_flutes
        flute_w = flute_pitch * 0.68
        first_fx = dx - (door_w - 0.080) / 2 + flute_pitch / 2
        flute_ob = std.rbox(f"door_flutes_{side_name}", (flute_w, 0.010, door_h - 0.010),
                            (first_fx, dy - 0.014, door_z), mat=M["oak_natural"], parent=root, bev=0.002, seg=2)
        std.array_grid(flute_ob, nx=n_flutes, dx=flute_pitch)

        # Solid oak perimeter border stiles around the fluted field
        std.rbox(f"door_border_l_{side_name}", (0.040, 0.028, door_h), (dx - door_w / 2 + 0.020, dy - 0.003, door_z), mat=M["oak_natural"], parent=root, bev=0.002)
        std.rbox(f"door_border_r_{side_name}", (0.040, 0.028, door_h), (dx + door_w / 2 - 0.020, dy - 0.003, door_z), mat=M["oak_natural"], parent=root, bev=0.002)

        # Matte Champagne Recessed Vertical Finger Pull Handle (H = 420 mm at Z = 1.100 m)
        std.rbox(f"champagne_pull_back_{side_name}", (0.032, 0.016, 0.420), (pull_x, dy - 0.014, 1.100), mat=M["brass_champagne"], parent=root, bev=0.002)
        std.rbox(f"champagne_pull_recess_{side_name}", (0.016, 0.012, 0.390), (pull_x, dy - 0.018, 1.100), mat=M["lacquer_dark"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 3: Hinged Minimalist Matte Lacquer Wardrobe
def build_hinged_minimalist_matte_lacquer(x_off, M):
    """1800 x 600 x 2300 mm 3-bay hinged wardrobe in matte warm grey lacquer with J-pull channels & top luggage loft."""
    root = std.root("wardrobe__hinged_minimalist_matte_lacquer", loc=(x_off, 0, 0))
    W, D, H = 1.800, 0.600, 2.300
    plinth_h = 0.060
    loft_h = 0.420
    lower_h = H - plinth_h - loft_h  # 1.820 m

    # 1. Recessed Plinth & Main Carcass
    std.rbox("min_plinth", (W - 0.024, D - 0.045, plinth_h), (0, -D / 2 + 0.015, plinth_h / 2), mat=M["lacquer_dark"], parent=root, bev=0.002)
    # Main carcass box (1800 x 578 x 2240 mm)
    carc_d = D - 0.022
    std.rbox("min_carcass", (W, carc_d, H - plinth_h), (0, -carc_d / 2, plinth_h + (H - plinth_h) / 2), mat=M["lacquer_grey"], parent=root, bev=0.003)

    # Shadow reveal line between lower wardrobe doors and upper luggage loft cabinets (at Z = 1.880 m)
    std.rbox("loft_shadow_reveal", (W - 0.006, 0.026, 0.010), (0, -D + 0.018, plinth_h + lower_h), mat=M["lacquer_dark"], parent=root, bev=0.001)

    # 2. 3-Bay Lower Hinged Doors (each 596 mm wide x 1814 mm high) with Full-Height Integrated J-Pull Handle Channels
    bay_xs = [-0.600, 0.0, 0.600]
    door_w = 0.594
    door_t = 0.022
    y_front = -D + door_t / 2
    lower_z = plinth_h + lower_h / 2 - 0.002

    for bi, bx in enumerate(bay_xs):
        # J-pull handle side: Bay 0 has J-pull on right edge, Bay 1 on left edge (forming a paired double-J channel at X = -0.300 m),
        # Bay 2 has J-pull on left edge (at X = +0.300 m)
        jpull_side = 1 if bi == 0 else -1
        panel_w = door_w - 0.028
        panel_x = bx - jpull_side * 0.014
        std.rbox(f"lower_door_{bi}", (panel_w, door_t, lower_h - 0.006), (panel_x, y_front, lower_z), mat=M["lacquer_grey"], parent=root, bev=0.003)

        # Full-height integrated J-pull recessed channel backing & lip in matte warm grey / dark shadow
        jx = bx + jpull_side * (door_w / 2 - 0.014)
        std.rbox(f"jpull_recess_{bi}", (0.028, 0.018, lower_h - 0.006), (jx, y_front + 0.006, lower_z), mat=M["lacquer_dark"], parent=root, bev=0.002)
        std.rbox(f"jpull_finger_lip_{bi}", (0.008, 0.022, lower_h - 0.006),
                 (jx - jpull_side * 0.010, y_front, lower_z), mat=M["lacquer_grey"], parent=root, bev=0.002)

    # 3. 3-Bay Top Luggage Loft Cabinets (each 594 mm wide x 414 mm high, Z = 1.883 to 2.297 m)
    loft_z = plinth_h + lower_h + loft_h / 2 + 0.002
    for bi, bx in enumerate(bay_xs):
        jpull_side = 1 if bi == 0 else -1
        panel_w = door_w - 0.028
        panel_x = bx - jpull_side * 0.014
        std.rbox(f"loft_door_{bi}", (panel_w, door_t, loft_h - 0.006), (panel_x, y_front, loft_z), mat=M["lacquer_grey"], parent=root, bev=0.003)
        # Top loft aligned J-pull vertical recess channel
        jx = bx + jpull_side * (door_w / 2 - 0.014)
        std.rbox(f"loft_jpull_recess_{bi}", (0.028, 0.018, loft_h - 0.006), (jx, y_front + 0.006, loft_z), mat=M["lacquer_dark"], parent=root, bev=0.002)
        # Bottom horizontal finger pull undercut on loft doors
        std.rbox(f"loft_bottom_lip_{bi}", (panel_w, 0.014, 0.016), (panel_x, y_front + 0.005, plinth_h + lower_h + 0.012), mat=M["lacquer_dark"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building wardrobe (3 variants)...")
    r_glass   = build_walk_in_glass_illuminated(0.0, M)
    r_sliding = build_sliding_fluted_oak_doors(2.8, M)
    r_hinged  = build_hinged_minimalist_matte_lacquer(5.3, M)
    roots = [r_glass, r_sliding, r_hinged]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total wardrobe tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("wardrobe", roots, here=HERE,
                    proof_views=((-32, 12), (0, 6), (148, 14)),
                    res=720, samples=48, extra_dist=1.45)
    elapsed = time.time() - t0
    print(f"FINISHED wardrobe: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
