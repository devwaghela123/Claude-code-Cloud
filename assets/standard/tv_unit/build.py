"""AVITOR Standard Kit: tv_unit (Film 01 Residential Support pack, asset #76).
Architectural Living Room Media Walls, Credenzas & Modular Entertainment Units.

Variants:
  - floating_slatted_media_wall: Architectural wall-mounted media console (~2600 x 450 x 1800 mm) with acoustic walnut
                                 slat back panel, travertine stone floating low credenza, recessed 65" OLED TV with
                                 matte anti-glare bezel, soundbar, and warm perimeter LED backlight.
  - midcentury_credenza_tv_stand: Freestanding low-profile teak credenza (~2000 x 450 x 1410 mm total / 650 mm credenza)
                                  on tapered solid wood legs with brass ferrules, cane webbing sliding doors, and
                                  tabletop 55" 4K smart TV on central swivel pedestal.
  - modern_modular_bookcase_media: Full-wall modular living room entertainment unit (~2800 x 420 x 2100 mm) combining
                                   closed matte white base storage cabinets, open oak display shelving with decorative
                                   books/ceramics, and wall-mounted 75" frameless television.

Real dimensions:
  - floating_slatted_media_wall: 2600 x 450 x 1800 mm (65" OLED TV: 1444 x 830 mm, credenza H 320 mm floating at Z 220–540 mm).
  - midcentury_credenza_tv_stand: 2000 x 450 x 1410 mm (credenza 2000 x 450 x 650 mm + 55" TV 1228 x 710 mm on pedestal).
  - modern_modular_bookcase_media: 2800 x 420 x 2100 mm (75" frameless TV: 1668 x 958 mm, base cabinet H 520 mm).
  - Standards: SMPTE / THX viewing ergonomics (seated eye-level TV centre 1050–1150 mm), VESA FDMI, EN 14749.

Origin: (0, 0, 0) at floor level against back wall (wall at Y = 0, unit extends forward into -Y, front faces -Y).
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
    # Woods & Acoustic Panels
    m_walnut_slat = std._principled("wood_walnut_acoustic", S("#4A3223"), rough=0.42, noise=0.07, bump=0.04)
    m_felt_backing = std._principled("felt_acoustic_black", S("#161719"), rough=0.88, sheen=0.6, noise=0.06)
    m_teak_midcentury = std._principled("wood_teak_warm", S("#8A5432"), rough=0.38, coat=0.2, noise=0.06, bump=0.03)
    m_cane_webbing = std._principled("cane_rattan_webbing", S("#C9AD82"), rough=0.58, noise=0.12, bump=0.08)
    m_oak_shelving = std._principled("wood_oak_modular", S("#C4A882"), rough=0.45, noise=0.06, bump=0.03)

    # Stones & Lacquers
    m_travertine = std._principled("stone_travertine_honed", S("#D8CFC0"), rough=0.40, noise=0.09, bump=0.05)
    m_lacquer_white = std._principled("lacquer_matte_chalk", S("#ECEAE4"), rough=0.30, coat=0.15, noise=0.03)

    # Electronics, Screens & Metals
    m_oled_panel = std._principled("screen_oled_antiglare", S("#060709"), rough=0.12, coat=0.85, spec=0.6, noise=0.01)
    m_bezel_black = std._principled("metal_bezel_anodized", S("#18191B"), rough=0.28, metal=0.90, noise=0.02)
    m_soundbar_mesh = std._principled("fabric_soundbar_acoustic", S("#222428"), rough=0.72, sheen=0.4, noise=0.08, bump=0.05)
    m_brass_ferrule = std._principled("brass_brushed_midcentury", S("#CCA656"), rough=0.22, metal=1.0, noise=0.03)
    m_led_backlight = std._principled("led_ambient_warm_2700k", (1.0, 0.90, 0.72), rough=0.2,
                                      emis=(1.0, 0.86, 0.64), emis_s=9.0, noise=0.0)

    # Decorative Books & Ceramics
    m_ceramic_terracotta = std._principled("ceramic_vase_terracotta", S("#B86B4B"), rough=0.48, noise=0.06)
    m_ceramic_sage = std._principled("ceramic_vessel_sage", S("#8B9889"), rough=0.35, coat=0.4, noise=0.04)
    m_book_navy = std._principled("book_linen_navy", S("#26354A"), rough=0.65, noise=0.05)
    m_book_ochre = std._principled("book_linen_ochre", S("#C4914B"), rough=0.65, noise=0.05)
    m_book_cream = std._principled("book_pages_cream", S("#E8E2D5"), rough=0.55, noise=0.04)

    return dict(
        walnut_slat=m_walnut_slat,
        felt_backing=m_felt_backing,
        teak_midcentury=m_teak_midcentury,
        cane_webbing=m_cane_webbing,
        oak_shelving=m_oak_shelving,
        travertine=m_travertine,
        lacquer_white=m_lacquer_white,
        oled_panel=m_oled_panel,
        bezel_black=m_bezel_black,
        soundbar_mesh=m_soundbar_mesh,
        brass_ferrule=m_brass_ferrule,
        led_backlight=m_led_backlight,
        ceramic_terracotta=m_ceramic_terracotta,
        ceramic_sage=m_ceramic_sage,
        book_navy=m_book_navy,
        book_ochre=m_book_ochre,
        book_cream=m_book_cream,
    )

def build_tv_assembly(prefix, diag_inch, center_loc, M, parent, with_pedestal=False):
    """Builds a slim 16:9 4K/8K OLED television with ultra-slim matte anti-glare bezel."""
    # 16:9 screen dimensions from diagonal in inches
    diag_m = diag_inch * 0.0254
    w = diag_m * 0.8716
    h = diag_m * 0.4903
    cx, cy, cz = center_loc

    # Outer slim anodized metal chassis (depth 28 mm, bezel border 6 mm)
    std.rbox(f"{prefix}_chassis", (w + 0.012, 0.024, h + 0.012), (cx, cy, cz), mat=M["bezel_black"], parent=parent, bev=0.002)
    # Matte anti-glare OLED active display glass (recessed 1.5 mm from front bezel lip)
    std.rbox(f"{prefix}_oled_screen", (w, 0.006, h), (cx, cy - 0.011, cz), mat=M["oled_panel"], parent=parent, bev=0.001)
    # Rear wall-mount bracket / electronics bump-out
    std.rbox(f"{prefix}_electronics_box", (w * 0.55, 0.018, h * 0.45), (cx, cy + 0.018, cz - h * 0.12), mat=M["bezel_black"], parent=parent, bev=0.003)

    if with_pedestal:
        # Central swivel pedestal column & weighted base plate sitting at Z = cz - h/2 - 0.065
        base_z = cz - h / 2 - 0.060
        cyl_axis(f"{prefix}_pedestal_neck", 0.028, 0.110, (cx, cy + 0.010, base_z + 0.045), mat=M["bezel_black"], parent=parent, axis="Z", verts=20)
        std.rbox(f"{prefix}_pedestal_base", (0.520, 0.240, 0.010), (cx, cy, base_z + 0.005), mat=M["bezel_black"], parent=parent, bev=0.003)
    return w, h

# ---------------------------------------------------------------- Variant 1: Floating Slatted Media Wall
def build_floating_slatted_media_wall(x_off, M):
    """2600 x 450 x 1800 mm wall-mounted console with acoustic walnut slats, travertine credenza, 65" OLED & soundbar."""
    root = std.root("tv_unit__floating_slatted_media_wall", loc=(x_off, 0, 0))
    W, D = 2.600, 0.450
    panel_h = 1.600
    panel_z = 0.200 + panel_h / 2  # Z from 0.200 m to 1.800 m (total Z span 0 to 1.800 m with floor shadow plinth)

    # Subtle floor alignment strip at Z = 0..0.012 m so bbox starts cleanly at Z = 0.000 m
    std.rbox("floor_shadow_plinth", (2.200, 0.280, 0.012), (0, -0.140, 0.006), mat=M["felt_backing"], parent=root, bev=0.002)

    # 1. Acoustic Black PET Felt Backing Board & Warm Perimeter LED Grazing Backlight
    std.rbox("acoustic_felt_backer", (W - 0.020, 0.022, panel_h - 0.020), (0, -0.020, panel_z), mat=M["felt_backing"], parent=root, bev=0.002)
    # Warm 2700K perimeter LED halo strips around back of panel
    std.rbox("led_halo_top", (W - 0.040, 0.010, 0.012), (0, -0.008, 0.200 + panel_h - 0.012), mat=M["led_backlight"], parent=root, bev=0.001)
    std.rbox("led_halo_bot", (W - 0.040, 0.010, 0.012), (0, -0.008, 0.212), mat=M["led_backlight"], parent=root, bev=0.001)
    for sx in (-W / 2 + 0.016, W / 2 - 0.016):
        std.rbox(f"led_halo_side_{sx}", (0.012, 0.010, panel_h - 0.040), (sx, -0.008, panel_z), mat=M["led_backlight"], parent=root, bev=0.001)

    # 2. Acoustic Vertical American Walnut Slat Array (65 slats across 2600 mm width, pitch 40 mm, slat 26 x 22 mm)
    n_slats = 65
    pitch = W / n_slats
    slat_w = 0.026
    first_x = -W / 2 + pitch / 2
    slat_ob = std.rbox("walnut_acoustic_slats", (slat_w, 0.022, panel_h), (first_x, -0.042, panel_z),
                       mat=M["walnut_slat"], parent=root, bev=0.002, seg=2)
    std.array_grid(slat_ob, nx=n_slats, dx=pitch)

    # 3. Recessed Travertine Stone Floating Low Credenza (2600 x 450 x 300 mm, floating at Z = 0.240 to 0.540 m)
    cred_h = 0.300
    cred_z = 0.240 + cred_h / 2
    # Main travertine monolithic carcass (top, bottom, sides)
    std.rbox("travertine_top_slab", (W, D, 0.025), (0, -D / 2, 0.540 - 0.0125), mat=M["travertine"], parent=root, bev=0.003)
    std.rbox("travertine_bot_slab", (W, D, 0.025), (0, -D / 2, 0.240 + 0.0125), mat=M["travertine"], parent=root, bev=0.003)
    std.rbox("travertine_body", (W - 0.010, D - 0.028, cred_h - 0.050), (0, -(D - 0.028) / 2, cred_z), mat=M["travertine"], parent=root, bev=0.002)
    # 4 Mitered Travertine Flip-Down Drawer Fronts (each 644 mm wide)
    for di in range(4):
        dx = -0.975 + di * 0.650
        std.rbox(f"travertine_drawer_{di}", (0.644, 0.022, cred_h - 0.056), (dx, -D + 0.011, cred_z), mat=M["travertine"], parent=root, bev=0.003)
    # Under-credenza warm LED strip
    std.rbox("credenza_under_led", (W - 0.120, 0.012, 0.008), (0, -D + 0.080, 0.236), mat=M["led_backlight"], parent=root, bev=0.001)

    # 4. Recessed 65" OLED TV (1444 x 830 mm) centred at Z = 1.180 m + Dolby Atmos Soundbar
    build_tv_assembly("tv65", 65.0, (0, -0.090, 1.180), M, root, with_pedestal=False)
    # Sleek Dolby Atmos Soundbar mounted on credenza / floating at Z = 0.600 m (1120 x 105 x 62 mm)
    std.rbox("dolby_soundbar", (1.120, 0.105, 0.062), (0, -0.220, 0.575), mat=M["soundbar_mesh"], parent=root, bev=0.008, seg=3)
    std.rbox("soundbar_trim", (1.124, 0.020, 0.012), (0, -0.220, 0.606), mat=M["bezel_black"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: Mid-Century Credenza TV Stand
def build_midcentury_credenza_tv_stand(x_off, M):
    """2000 x 450 x 650 mm freestanding teak credenza on tapered legs with brass ferrules, cane doors & 55" TV."""
    root = std.root("tv_unit__midcentury_credenza_tv_stand", loc=(x_off, 0, 0))
    W, D, H_cred = 2.000, 0.450, 0.650
    leg_h = 0.220
    body_h = H_cred - leg_h  # 0.430 m
    body_z = leg_h + body_h / 2  # 0.435 m

    # 1. 4 Tapered Solid Teak Legs with Brushed Brass Ferrules + Center Support Leg
    leg_positions = [
        (-0.880, -0.080, -8,  6),
        ( 0.880, -0.080,  8,  6),
        (-0.880, -0.370, -8, -6),
        ( 0.880, -0.370,  8, -6),
        ( 0.000, -0.225,  0,  0),
    ]
    # Apron Stretcher rails under credenza
    std.rbox("teak_apron_f", (1.800, 0.032, 0.036), (0, -0.365, leg_h - 0.018), mat=M["teak_midcentury"], parent=root, bev=0.003)
    std.rbox("teak_apron_b", (1.800, 0.032, 0.036), (0, -0.085, leg_h - 0.018), mat=M["teak_midcentury"], parent=root, bev=0.003)

    for idx, (lx, ly, rx_deg, ry_deg) in enumerate(leg_positions):
        rot = (math.radians(ry_deg), math.radians(rx_deg), 0)
        # Upper wooden leg shaft (Z = 0.075 to 0.220 m)
        bm_leg = bmesh.new()
        bmesh.ops.create_cone(bm_leg, cap_ends=True, cap_tris=False, segments=20, radius1=0.016, radius2=0.024, depth=0.150)
        ob_leg = std._mesh_obj(f"teak_leg_{idx}", bm_leg, M["teak_midcentury"], root, smooth=True)
        ob_leg.location = (lx, ly, 0.145)
        ob_leg.rotation_euler = rot
        std.bevel(ob_leg, 0.002, 2)
        # Lower Brushed Brass Ferrule Foot (Z = 0.000 to 0.075 m)
        bm_fer = bmesh.new()
        bmesh.ops.create_cone(bm_fer, cap_ends=True, cap_tris=False, segments=20, radius1=0.012, radius2=0.016, depth=0.075)
        ob_fer = std._mesh_obj(f"brass_ferrule_{idx}", bm_fer, M["brass_ferrule"], root, smooth=True)
        ob_fer.location = (lx, ly, 0.0375)
        ob_fer.rotation_euler = rot
        std.bevel(ob_fer, 0.002, 2)

    # 2. Teak Credenza Casework with Mitered Perimeter Frame (2000 x 450 x 430 mm)
    t_wall = 0.024
    std.rbox("credenza_top", (W, D, t_wall), (0, -D / 2, H_cred - t_wall / 2), mat=M["teak_midcentury"], parent=root, bev=0.003)
    std.rbox("credenza_bot", (W, D, t_wall), (0, -D / 2, leg_h + t_wall / 2), mat=M["teak_midcentury"], parent=root, bev=0.003)
    std.rbox("credenza_side_l", (t_wall, D, body_h - 2 * t_wall), (-W / 2 + t_wall / 2, -D / 2, body_z), mat=M["teak_midcentury"], parent=root, bev=0.003)
    std.rbox("credenza_side_r", (t_wall, D, body_h - 2 * t_wall), ( W / 2 - t_wall / 2, -D / 2, body_z), mat=M["teak_midcentury"], parent=root, bev=0.003)
    std.rbox("credenza_back", (W - 2 * t_wall, 0.018, body_h - 2 * t_wall), (0, -0.015, body_z), mat=M["teak_midcentury"], parent=root, bev=0.002)

    # Internal dividers & center open shelf bay
    for dx in (-0.320, 0.320):
        std.rbox(f"credenza_div_{dx}", (0.020, D - 0.050, body_h - 2 * t_wall), (dx, -D / 2 + 0.015, body_z), mat=M["teak_midcentury"], parent=root, bev=0.002)
    std.rbox("credenza_mid_shelf", (0.620, D - 0.060, 0.018), (0, -D / 2 + 0.020, body_z), mat=M["teak_midcentury"], parent=root, bev=0.002)

    # 3. Cane Webbing Sliding Doors (Left & Right bays, each 650 mm wide x 380 mm high)
    door_w = 0.650
    door_h = body_h - 2 * t_wall - 0.004
    frame_b = 0.045
    for side, dx, dy in (("left", -0.640, -D + 0.028), ("right", 0.640, -D + 0.046)):
        # Teak perimeter frame stiles & rails
        std.rbox(f"cane_stile_l_{side}", (frame_b, 0.018, door_h), (dx - door_w / 2 + frame_b / 2, dy, body_z), mat=M["teak_midcentury"], parent=root, bev=0.002)
        std.rbox(f"cane_stile_r_{side}", (frame_b, 0.018, door_h), (dx + door_w / 2 - frame_b / 2, dy, body_z), mat=M["teak_midcentury"], parent=root, bev=0.002)
        std.rbox(f"cane_rail_t_{side}", (door_w - 2 * frame_b, 0.018, frame_b), (dx, dy, body_z + door_h / 2 - frame_b / 2), mat=M["teak_midcentury"], parent=root, bev=0.002)
        std.rbox(f"cane_rail_b_{side}", (door_w - 2 * frame_b, 0.018, frame_b), (dx, dy, body_z - door_h / 2 + frame_b / 2), mat=M["teak_midcentury"], parent=root, bev=0.002)
        # Woven natural cane webbing infill panel
        std.rbox(f"cane_panel_{side}", (door_w - 2 * frame_b + 0.008, 0.008, door_h - 2 * frame_b + 0.008), (dx, dy + 0.002, body_z), mat=M["cane_webbing"], parent=root, bev=0.001)
        # Recessed brass oval finger cup pull
        std.rbox(f"brass_cup_pull_{side}", (0.022, 0.012, 0.095),
                 (dx + (0.260 if side == "left" else -0.260), dy - 0.006, body_z), mat=M["brass_ferrule"], parent=root, bev=0.003)

    # 4. Tabletop 55" 4K Smart TV (1228 x 710 mm) on Central Swivel Pedestal resting on credenza top (Z = 0.650 m)
    # Pedestal base rests at Z = 0.650 m, TV center at Z = 0.650 + 0.060 + 0.710/2 = 1.065 m
    build_tv_assembly("tv55", 55.0, (0, -0.225, 1.065), M, root, with_pedestal=True)

    return root

# ---------------------------------------------------------------- Variant 3: Modern Modular Bookcase Media Unit
def build_modern_modular_bookcase_media(x_off, M):
    """2800 x 420 x 2100 mm full-wall modular entertainment unit with matte white base, oak shelving & 75" TV."""
    root = std.root("tv_unit__modern_modular_bookcase_media", loc=(x_off, 0, 0))
    W, D, H = 2.800, 0.420, 2.100
    base_h = 0.480
    plinth_h = 0.050

    # 1. Closed Matte White Base Storage Cabinets across Full 2800 mm Width (Z = 0 to 0.480 m)
    std.rbox("mod_plinth", (W - 0.030, D - 0.045, plinth_h), (0, -D / 2 + 0.015, plinth_h / 2), mat=M["bezel_black"], parent=root, bev=0.002)
    cab_h = base_h - plinth_h
    cab_z = plinth_h + cab_h / 2
    std.rbox("mod_base_carcass", (W, D - 0.022, cab_h), (0, -(D - 0.022) / 2, cab_z), mat=M["lacquer_white"], parent=root, bev=0.003)
    # Oak countertop slab over base cabinets (2800 x 420 x 24 mm at Z = 0.480 to 0.504 m)
    std.rbox("mod_oak_counter", (W, D, 0.024), (0, -D / 2, base_h + 0.012), mat=M["oak_shelving"], parent=root, bev=0.003)
    # 4 Matte White Push-to-Open Base Cabinet Doors (each 695 mm wide)
    for bi in range(4):
        bx = -1.050 + bi * 0.700
        std.rbox(f"mod_base_door_{bi}", (0.694, 0.020, cab_h - 0.006), (bx, -D + 0.010, cab_z), mat=M["lacquer_white"], parent=root, bev=0.003)

    # 2. Architectural Back Panel & Upper Open Oak Shelving Grid (Z = 0.504 to 2.100 m)
    upper_h = H - (base_h + 0.024)
    upper_z = (base_h + 0.024) + upper_h / 2
    # Warm matte white back wall panel
    std.rbox("mod_back_panel", (W, 0.020, upper_h), (0, -0.010, upper_z), mat=M["lacquer_white"], parent=root, bev=0.002)

    # Left & Right Open Oak Bookcase Towers (each 520 mm wide, Depth 340 mm) + Top Bridge Shelf
    shelf_d = 0.340
    t_oak = 0.024
    # Vertical oak uprights at X = -1.388, -0.880, +0.880, +1.388 m
    for ux in (-1.388, -0.880, 0.880, 1.388):
        std.rbox(f"oak_upright_{ux}", (t_oak, shelf_d, upper_h), (ux, -shelf_d / 2, upper_z), mat=M["oak_shelving"], parent=root, bev=0.003)

    # Full-width top crown shelf & upper bridge shelf above TV (at Z = 2.088 m and Z = 1.720 m)
    std.rbox("oak_top_crown", (W, shelf_d, t_oak), (0, -shelf_d / 2, H - t_oak / 2), mat=M["oak_shelving"], parent=root, bev=0.003)
    std.rbox("oak_bridge_shelf", (1.736, shelf_d, t_oak), (0, -shelf_d / 2, 1.720), mat=M["oak_shelving"], parent=root, bev=0.003)
    # 3 vertical cubby dividers in top bridge shelf
    for bdx in (-0.440, 0.0, 0.440):
        std.rbox(f"bridge_div_{bdx}", (0.020, shelf_d - 0.010, 0.344), (bdx, -shelf_d / 2, 1.904), mat=M["oak_shelving"], parent=root, bev=0.002)

    # Horizontal shelves in Left & Right Bookcase Towers (Z = 0.900, 1.310, 1.720 m)
    for tx in (-1.134, 1.134):
        for sz in (0.900, 1.310, 1.720):
            std.rbox(f"tower_shelf_{tx}_{sz}", (0.484, shelf_d - 0.006, t_oak), (tx, -shelf_d / 2, sz), mat=M["oak_shelving"], parent=root, bev=0.002)

        # Decorative Architecture Books & Ceramic Vessels on the shelves
        # Shelf 1 (Z = 0.504 m): Vertical stack of hardcover books
        for bi in range(5):
            bx = tx - 0.140 + bi * 0.036
            bh = 0.240 + (bi % 3) * 0.025
            bmat = M["book_navy"] if bi % 2 == 0 else M["book_ochre"]
            std.rbox(f"book_v_{tx}_{bi}", (0.032, 0.210, bh), (bx, -0.180, 0.504 + bh / 2), mat=bmat, parent=root, bev=0.003)
        # Shelf 2 (Z = 0.912 m): Artisanal Ceramic Vase + Horizontal Book Stack
        cyl_axis(f"ceramic_vase_{tx}", 0.068, 0.230, (tx - 0.090, -0.180, 0.912 + 0.115),
                 mat=M["ceramic_terracotta"] if tx < 0 else M["ceramic_sage"], parent=root, axis="Z", verts=24, bev=0.012, seg=3)
        std.rbox(f"book_h1_{tx}", (0.210, 0.170, 0.034), (tx + 0.095, -0.180, 0.912 + 0.017), mat=M["book_cream"], parent=root, bev=0.003)
        std.rbox(f"book_h2_{tx}", (0.190, 0.155, 0.030), (tx + 0.095, -0.180, 0.912 + 0.049), mat=M["book_navy"], parent=root, bev=0.003)
        # Shelf 3 (Z = 1.322 m): Sculptural bowl / vessel
        cyl_axis(f"ceramic_bowl_{tx}", 0.085, 0.090, (tx, -0.180, 1.322 + 0.045),
                 mat=M["ceramic_sage"] if tx < 0 else M["ceramic_terracotta"], parent=root, axis="Z", verts=24, bev=0.015, seg=3)

    # 3. Wall-Mounted 75" Frameless Television (1660 x 934 mm) centred in the central niche (X = 0, Z = 1.110 m)
    build_tv_assembly("tv75", 74.5, (0, -0.055, 1.110), M, root, with_pedestal=False)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building tv_unit (3 variants)...")
    r_slatted  = build_floating_slatted_media_wall(0.0, M)
    r_credenza = build_midcentury_credenza_tv_stand(3.1, M)
    r_modular  = build_modern_modular_bookcase_media(5.9, M)
    roots = [r_slatted, r_credenza, r_modular]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total tv_unit tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    t0 = time.time()
    st = std.finish("tv_unit", roots, here=HERE,
                    proof_views=((-32, 12), (0, 6), (148, 14)),
                    res=720, samples=48, extra_dist=1.45)
    elapsed = time.time() - t0
    print(f"FINISHED tv_unit: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
