"""AVITOR Standard Kit: geyser (Tier 2 comparison kit, asset #14).
Electric storage water heater (regular way hot water).
Variants:
  - vertical_25L: Standard 25 L domestic vertical wall-mounted storage geyser.
  - horizontal_25L: 25 L horizontal cylinder for low false-ceiling bathrooms.

Real dimensions:
  - Racold Eterno Pro / AO Smith HSE-VAS 25L: Ø380 x 520 mm casing.
  - IS 2082 (Stationary storage electric water heaters).
  - BEE 5-Star energy rating label.

Origin: (0, 0, 0) at wall mounting plane. Front faces -Y into the room.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONT_CANDIDATES = [
    os.path.join(REPO, "print", "stickers_v2", "fonts", "Inter-700.ttf"),
    os.path.join(REPO, "film", "brand", "fonts", "Figtree-600.ttf"),
    "/System/Library/Fonts/SFNS.ttf",
]
FONT = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    m_body = std.M("white_abs")
    m_body_gloss = std.M("white_gloss")
    m_accent_dark = std._principled("geyser_accent", S("#2C2D30"), rough=0.35, noise=0.04)
    m_band_grey = std._principled("geyser_band", S("#D0D2D5"), rough=0.4)
    m_dial = std._principled("geyser_dial", S("#1E1F21"), rough=0.25, coat=0.3)
    m_led_red = std._principled("led_power", S("#FF1E00"), rough=0.2, emis=S("#FF2E00"), emis_s=12.0)
    m_led_green = std._principled("led_heating", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=14.0)
    m_bee_yellow = std._principled("bee_star_yellow", S("#F5B800"), rough=0.4, noise=0.02)
    m_bee_blue = std._principled("bee_star_blue", S("#0B4F9C"), rough=0.4)
    m_bee_red = std._principled("bee_star_red", S("#D62226"), rough=0.4)
    m_pipe_blue = std.M("label_blue")
    m_pipe_red = std.M("label_red")
    m_brass = std.M("brass")
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_braid = std._principled("braided_hose", S("#C5C8CC"), rough=0.45, metal=0.9, noise=0.15, bump=0.2)
    m_cable = std._principled("power_cord", S("#E6E6E2"), rough=0.4, noise=0.02)
    m_black = std.M("black_plastic")
    m_bracket = std.M("galvanized")
    m_rubber = std.M("rubber")

    return dict(
        body=m_body, body_gloss=m_body_gloss, accent=m_accent_dark, band=m_band_grey,
        dial=m_dial, led_red=m_led_red, led_green=m_led_green,
        bee_yellow=m_bee_yellow, bee_blue=m_bee_blue, bee_red=m_bee_red,
        pipe_blue=m_pipe_blue, pipe_red=m_pipe_red,
        brass=m_brass, chrome=m_chrome, stainless=m_stainless,
        braid=m_braid, cable=m_cable, black=m_black, bracket=m_bracket, rubber=m_rubber
    )

def cyl_axis(name, r, h, loc, mat, parent, axis="Y", verts=32, bev=0.001):
    rot = (math.pi / 2, 0, 0) if axis == "Y" else ((0, math.pi / 2, 0) if axis == "X" else (0, 0, 0))
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev)

def text_curve(name, text, size, loc, mat, parent, rot=(math.pi/2, 0, 0), align_x="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    if FONT:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x = align_x
    cu.align_y = "CENTER"
    cu.extrude = 0.0001
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

# ---------------------------------------------------------------- vertical 25L
def build_vertical(x_off, M):
    root = std.root("geyser__vertical_25L", (x_off, 0, 0))
    
    # Casing dimensions: Ø380 x 520 mm.
    # Body centre is at Y = -0.210 (so rear is at Y = -0.020, clearing wall bracket of 20 mm).
    R = 0.190
    H = 0.520
    Y_c = -0.210
    Z_c = 0.0  # Centred around Z = 0 (-0.260 to +0.260)

    # 1. Main outer casing (cylinder with rounded caps)
    cyl_axis("casing_main", R, H - 0.060, (0, Y_c, Z_c), M["body_gloss"], root, axis="Z", verts=48, bev=0.004)
    # Top and bottom domed caps
    std.torus("cap_top_bead", R - 0.015, 0.015, (0, Y_c, Z_c + H / 2 - 0.015), mat=M["body"], parent=root, major=48, minor=12)
    cyl_axis("cap_top_dome", R - 0.015, 0.030, (0, Y_c, Z_c + H / 2 - 0.015), M["accent"], root, axis="Z", verts=48, bev=0.010)
    std.torus("cap_bot_bead", R - 0.015, 0.015, (0, Y_c, Z_c - H / 2 + 0.015), mat=M["body"], parent=root, major=48, minor=12)
    cyl_axis("cap_bot_dome", R - 0.015, 0.030, (0, Y_c, Z_c - H / 2 + 0.015), M["accent"], root, axis="Z", verts=48, bev=0.010)

    # Decorative central vertical fascia band (dark graphite grey with chrome surround)
    band_y = Y_c - R + 0.002
    std.rbox("fascia_chrome_trim", (0.116, 0.005, 0.386), (0, band_y + 0.001, Z_c - 0.040), mat=M["chrome"], parent=root, bev=0.002)
    std.rbox("fascia_panel", (0.110, 0.004, 0.380), (0, band_y, Z_c - 0.040), mat=M["accent"], parent=root, bev=0.003)

    # 2. Control panel & thermostat dial knob with tactile gripping ridges
    dial_z = Z_c - 0.140
    cyl_axis("dial_bezel", 0.030, 0.006, (0, band_y - 0.004, dial_z), M["chrome"], root, axis="Y", verts=32, bev=0.001)
    cyl_axis("dial_collar", 0.027, 0.008, (0, band_y - 0.006, dial_z), M["band"], root, axis="Y", verts=32, bev=0.001)
    cyl_axis("dial_knob", 0.024, 0.014, (0, band_y - 0.010, dial_z), M["dial"], root, axis="Y", verts=32, bev=0.002)
    # Dial grip fluting (16 tactile ridges around knob edge)
    for k in range(16):
        a = k * math.pi / 8
        rx = 0.0235 * math.cos(a); rz = 0.0235 * math.sin(a)
        std.rbox(f"dial_flute_{k}", (0.002, 0.010, 0.002), (rx, band_y - 0.011, dial_z + rz), mat=M["band"], parent=root, bev=0.0004)
    # Pointer notch and metallic indicator pip on dial
    std.rbox("dial_notch", (0.002, 0.005, 0.008), (0, band_y - 0.018, dial_z + 0.018), mat=M["chrome"], parent=root, bev=0.0005)
    cyl_axis("dial_pip", 0.003, 0.004, (0, band_y - 0.016, dial_z), M["chrome"], root, axis="Y", verts=16, bev=0.0005)
    # Temperature scale markers (MIN, ECO, MAX)
    text_curve("txt_scale_min", "MIN", 0.0024, (-0.020, band_y - 0.004, dial_z - 0.022), M["band"], root)
    text_curve("txt_scale_eco", "ECO", 0.0026, (0.0, band_y - 0.004, dial_z + 0.024), M["bee_yellow"], root)
    text_curve("txt_scale_max", "MAX", 0.0024, (0.020, band_y - 0.004, dial_z - 0.022), M["band"], root)

    # Status LED indicator lights with chrome surround bezels
    led_z = Z_c - 0.070
    cyl_axis("led_power_bezel", 0.0075, 0.003, (-0.025, band_y - 0.002, led_z), M["chrome"], root, axis="Y", verts=24, bev=0.0005)
    cyl_axis("led_power_ring", 0.0055, 0.0035, (-0.025, band_y - 0.0022, led_z), M["black"], root, axis="Y", verts=16)
    cyl_axis("led_power", 0.0040, 0.0045, (-0.025, band_y - 0.0028, led_z), M["led_red"], root, axis="Y", verts=16, bev=0.001)
    text_curve("txt_power", "POWER", 0.0032, (-0.025, band_y - 0.003, led_z - 0.010), M["band"], root)

    cyl_axis("led_heat_bezel", 0.0075, 0.003, (0.025, band_y - 0.002, led_z), M["chrome"], root, axis="Y", verts=24, bev=0.0005)
    cyl_axis("led_heat_ring", 0.0055, 0.0035, (0.025, band_y - 0.0022, led_z), M["black"], root, axis="Y", verts=16)
    cyl_axis("led_heat", 0.0040, 0.0045, (0.025, band_y - 0.0028, led_z), M["led_green"], root, axis="Y", verts=16, bev=0.001)
    text_curve("txt_heat", "HEATING", 0.0032, (0.025, band_y - 0.003, led_z - 0.010), M["band"], root)

    # Geyser capacity label
    text_curve("txt_geyser_title", "25 LITRES", 0.0065, (0, band_y - 0.003, Z_c + 0.060), M["body_gloss"], root)
    text_curve("txt_geyser_sub", "GLASS LINED • 8 BAR", 0.0032, (0, band_y - 0.003, Z_c + 0.045), M["band"], root)

    # 3. BEE 5-Star Energy Label Decal (front-right)
    bee_x, bee_z = 0.070, Z_c + 0.040
    bee_y = Y_c - math.sqrt(max(0, R**2 - bee_x**2)) - 0.001
    std.rbox("bee_label_bg", (0.055, 0.001, 0.075), (bee_x, bee_y, bee_z), mat=M["bee_blue"], parent=root, bev=0.0008)
    std.rbox("bee_label_yellow", (0.051, 0.0012, 0.038), (bee_x, bee_y - 0.0004, bee_z + 0.014), mat=M["bee_yellow"], parent=root, bev=0.0006)
    text_curve("bee_txt_stars", "★ ★ ★ ★ ★", 0.0055, (bee_x, bee_y - 0.0008, bee_z + 0.014), M["bee_red"], root)
    text_curve("bee_txt_title", "POWER SAVINGS", 0.0028, (bee_x, bee_y - 0.0008, bee_z - 0.010), M["body_gloss"], root)
    text_curve("bee_txt_guide", "GUIDE", 0.0028, (bee_x, bee_y - 0.0008, bee_z - 0.016), M["body_gloss"], root)

    # 4. Water connections at bottom
    bot_z = Z_c - H / 2
    inlet_x = -0.050   # Cold inlet (Blue)
    outlet_x = 0.050   # Hot outlet (Red)
    conn_y = Y_c

    for x_pos, name, collar_mat, label in ((inlet_x, "inlet_cold", M["pipe_blue"], "COLD"),
                                          (outlet_x, "outlet_hot", M["pipe_red"], "HOT")):
        # Collar flange
        cyl_axis(f"{name}_collar", 0.018, 0.008, (x_pos, conn_y, bot_z - 0.004), collar_mat, root, axis="Z", verts=24)
        # 1/2" brass threaded male nipple
        cyl_axis(f"{name}_nipple", 0.0105, 0.024, (x_pos, conn_y, bot_z - 0.020), M["brass"], root, axis="Z", verts=24, bev=0.001)

    # Multi-Function Safety Valve (MFV) on Cold Inlet
    mfv_z = bot_z - 0.040
    std.rbox("mfv_body", (0.024, 0.024, 0.032), (inlet_x, conn_y, mfv_z), mat=M["brass"], parent=root, bev=0.002)
    # Drain spout / release test lever
    cyl_axis("mfv_spout", 0.0045, 0.014, (inlet_x - 0.014, conn_y, mfv_z - 0.006), M["brass"], root, axis="X", verts=16)
    std.rbox("mfv_lever", (0.018, 0.004, 0.008), (inlet_x, conn_y - 0.014, mfv_z + 0.004), mat=M["black"], parent=root, bev=0.001)

    # Flexible Braided Stainless Connector Hoses (looping down towards wall stopcocks)
    # Cold hose: from MFV down to wall angle valve at (inlet_x, -0.040, bot_z - 0.180)
    std.cyl("hose_cold_nut_top", 0.012, 0.014, (inlet_x, conn_y, mfv_z - 0.020), mat=M["chrome"], parent=root, verts=6)
    cyl_axis("hose_cold_ferrule_top", 0.0095, 0.016, (inlet_x, conn_y, mfv_z - 0.028), M["stainless"], root, axis="Z", verts=24)
    pts_cold = [
        (inlet_x, conn_y, mfv_z - 0.025),
        (inlet_x - 0.015, conn_y + 0.040, bot_z - 0.090),
        (inlet_x, -0.060, bot_z - 0.160),
        (inlet_x, -0.030, bot_z - 0.180)
    ]
    std.tube("hose_cold_braid", pts_cold, 0.0075, mat=M["braid"], parent=root, bend=0.03)
    cyl_axis("hose_cold_ferrule_bot", 0.0095, 0.016, (inlet_x, -0.035, bot_z - 0.176), M["stainless"], root, axis="Y", verts=24)

    # Hot hose: from hot nipple down to wall connection
    std.cyl("hose_hot_nut_top", 0.012, 0.014, (outlet_x, conn_y, bot_z - 0.034), mat=M["chrome"], parent=root, verts=6)
    cyl_axis("hose_hot_ferrule_top", 0.0095, 0.016, (outlet_x, conn_y, bot_z - 0.042), M["stainless"], root, axis="Z", verts=24)
    pts_hot = [
        (outlet_x, conn_y, bot_z - 0.040),
        (outlet_x + 0.015, conn_y + 0.040, bot_z - 0.100),
        (outlet_x, -0.060, bot_z - 0.160),
        (outlet_x, -0.030, bot_z - 0.180)
    ]
    std.tube("hose_hot_braid", pts_hot, 0.0075, mat=M["braid"], parent=root, bend=0.03)
    cyl_axis("hose_hot_ferrule_bot", 0.0095, 0.016, (outlet_x, -0.035, bot_z - 0.176), M["stainless"], root, axis="Y", verts=24)

    # Chrome wall angle stopcocks on the wall (y = 0)
    for x_pos, name in ((inlet_x, "stopcock_cold"), (outlet_x, "stopcock_hot")):
        std.cyl(f"{name}_flange", 0.026, 0.004, (x_pos, -0.002, bot_z - 0.180), mat=M["chrome"], parent=root, rot=(math.pi/2, 0, 0), verts=24)
        std.cyl(f"{name}_body", 0.012, 0.028, (x_pos, -0.016, bot_z - 0.180), mat=M["chrome"], parent=root, rot=(math.pi/2, 0, 0), verts=24)
        std.cyl(f"{name}_knob", 0.016, 0.012, (x_pos, -0.032, bot_z - 0.180), mat=M["chrome"], parent=root, rot=(math.pi/2, 0, 0), verts=16, bev=0.001)

    # 5. Wall mounting bracket & rear hardware
    std.rbox("wall_bracket_top", (0.240, 0.018, 0.045), (0, -0.010, Z_c + 0.120), mat=M["bracket"], parent=root, bev=0.002)
    # Heavy expansion anchor bolts with washers and hex nuts
    for bx in (-0.090, 0.090):
        cyl_axis(f"bolt_{bx}", 0.008, 0.014, (bx, -0.007, Z_c + 0.120), M["stainless"], root, axis="Y", verts=6)
        cyl_axis(f"bolt_washer_{bx}", 0.012, 0.002, (bx, -0.011, Z_c + 0.120), M["stainless"], root, axis="Y", verts=24)
        cyl_axis(f"bolt_nut_{bx}", 0.009, 0.006, (bx, -0.014, Z_c + 0.120), M["stainless"], root, axis="Y", verts=6)
    std.rbox("wall_spacer_bot", (0.160, 0.018, 0.030), (0, -0.010, Z_c - 0.160), mat=M["black"], parent=root, bev=0.002)

    # 6. Electrical Power Cord & Wall Socket (16A Indian Modular Socket)
    socket_x, socket_z = 0.220, Z_c - 0.100
    # Import plate from power_socket style: 155 x 92 mm 4-module plate on wall
    std.rbox("power_plate", (0.155, 0.0095, 0.092), (socket_x, -0.0048, socket_z), mat=M["body_gloss"], parent=root, bev=0.0015)
    # 16A switch + neon + socket slots
    std.rbox("power_switch", (0.0225, 0.003, 0.045), (socket_x - 0.040, -0.010, socket_z), mat=M["body"], parent=root, bev=0.001)
    cyl_axis("power_neon", 0.0035, 0.003, (socket_x - 0.015, -0.010, socket_z), M["led_red"], root, axis="Y", verts=12)
    # 16A 3-pin plug plugged into socket with authentic brass pins
    plug_y = -0.010
    std.rbox("plug_body", (0.038, 0.032, 0.046), (socket_x + 0.025, plug_y - 0.016, socket_z), mat=M["body_gloss"], parent=root, bev=0.003)
    cyl_axis("plug_gland", 0.007, 0.014, (socket_x + 0.025, plug_y - 0.036, socket_z - 0.015), M["black"], root, axis="Z", verts=16)
    cyl_axis("plug_pin_earth", 0.0042, 0.010, (socket_x + 0.025, plug_y - 0.005, socket_z + 0.013), M["brass"], root, axis="Y", verts=16)
    cyl_axis("plug_pin_live", 0.0035, 0.009, (socket_x + 0.025 - 0.011, plug_y - 0.005, socket_z - 0.010), M["brass"], root, axis="Y", verts=16)
    cyl_axis("plug_pin_neutral", 0.0035, 0.009, (socket_x + 0.025 + 0.011, plug_y - 0.005, socket_z - 0.010), M["brass"], root, axis="Y", verts=16)

    # Flexible white power cable cord from bottom of geyser to plug
    cable_start = (0.020, conn_y, bot_z - 0.010)
    pts_cord = [
        cable_start,
        (0.040, conn_y + 0.080, bot_z - 0.060),
        (0.120, -0.060, bot_z - 0.100),
        (0.190, -0.040, socket_z - 0.060),
        (socket_x + 0.025, plug_y - 0.040, socket_z - 0.025)
    ]
    std.tube("power_cord_flex", pts_cord, 0.0045, mat=M["cable"], parent=root, bend=0.04)

    # Ports
    std.cyl("PORT_cold_in", 0.008, 0.002, (inlet_x, -0.030, bot_z - 0.180), mat=M["brass"], parent=root, rot=(0, 0, 0))
    std.cyl("PORT_hw_supply", 0.008, 0.002, (outlet_x, -0.030, bot_z - 0.180), mat=M["brass"], parent=root, rot=(0, 0, 0))

    return root

# ---------------------------------------------------------------- horizontal 25L
def build_horizontal(x_off, M):
    root = std.root("geyser__horizontal_25L", (x_off, 0, 0))
    
    R = 0.190
    L = 0.520
    Y_c = -0.210
    Z_c = 0.0

    # 1. Main outer casing (horizontal cylinder along X)
    cyl_axis("casing_main_h", R, L - 0.060, (0, Y_c, Z_c), M["body_gloss"], root, axis="X", verts=48, bev=0.004)
    # Left and right domed end caps
    std.torus("cap_left_bead", R - 0.015, 0.015, (-L / 2 + 0.015, Y_c, Z_c), mat=M["body"], parent=root, rot=(0, math.pi/2, 0), major=48, minor=12)
    cyl_axis("cap_left_dome", R - 0.015, 0.030, (-L / 2 + 0.015, Y_c, Z_c), M["accent"], root, axis="X", verts=48, bev=0.010)
    std.torus("cap_right_bead", R - 0.015, 0.015, (L / 2 - 0.015, Y_c, Z_c), mat=M["body"], parent=root, rot=(0, math.pi/2, 0), major=48, minor=12)
    cyl_axis("cap_right_dome", R - 0.015, 0.030, (L / 2 - 0.015, Y_c, Z_c), M["accent"], root, axis="X", verts=48, bev=0.010)

    # Front fascia disc and dial on the left cap with fluted grip dial
    fascia_x = -L / 2 + 0.008
    cyl_axis("fascia_h_chrome", 0.084, 0.007, (fascia_x, Y_c, Z_c), M["chrome"], root, axis="X", verts=32, bev=0.001)
    cyl_axis("fascia_h", 0.080, 0.006, (fascia_x - 0.002, Y_c, Z_c), M["accent"], root, axis="X", verts=32, bev=0.002)
    cyl_axis("dial_h_bezel", 0.028, 0.016, (fascia_x - 0.004, Y_c, Z_c), M["chrome"], root, axis="X", verts=32, bev=0.001)
    cyl_axis("dial_h", 0.024, 0.016, (fascia_x - 0.008, Y_c, Z_c), M["dial"], root, axis="X", verts=32, bev=0.002)
    for k in range(16):
        a = k * math.pi / 8; ry = 0.0235 * math.cos(a); rz = 0.0235 * math.sin(a)
        std.rbox(f"dial_h_flute_{k}", (0.012, 0.002, 0.002), (fascia_x - 0.010, Y_c + ry, Z_c + rz), mat=M["band"], parent=root, bev=0.0004)

    # LEDs on front with chrome bezels
    led_y = Y_c - R - 0.001
    cyl_axis("led_power_h_bezel", 0.007, 0.003, (-0.060, led_y + 0.001, Z_c + 0.030), M["chrome"], root, axis="Y", verts=24, bev=0.0005)
    cyl_axis("led_power_h", 0.0040, 0.004, (-0.060, led_y, Z_c + 0.030), M["led_red"], root, axis="Y", verts=16, bev=0.001)
    cyl_axis("led_heat_h_bezel", 0.007, 0.003, (-0.060, led_y + 0.001, Z_c - 0.030), M["chrome"], root, axis="Y", verts=24, bev=0.0005)
    cyl_axis("led_heat_h", 0.0040, 0.004, (-0.060, led_y, Z_c - 0.030), M["led_green"], root, axis="Y", verts=16, bev=0.001)

    # Title & BEE label
    text_curve("txt_h_title", "25 L HORIZONTAL", 0.0060, (0.040, led_y, Z_c + 0.040), M["accent"], root)
    std.rbox("bee_h_label", (0.050, 0.001, 0.065), (0.120, led_y, Z_c - 0.020), mat=M["bee_blue"], parent=root, bev=0.0008)

    # 2. Saddle mounting wall brackets (twin heavy-gauge steel saddles with isolator pads and wall bolts)
    for sx in (-0.160, 0.160):
        std.rbox(f"saddle_{sx}", (0.035, 0.180, 0.018), (sx, -0.090, Z_c - R - 0.008), mat=M["bracket"], parent=root, bev=0.002)
        std.rbox(f"saddle_pad_{sx}", (0.036, 0.120, 0.004), (sx, Y_c, Z_c - R + 0.001), mat=M["rubber"], parent=root, bev=0.001)
        std.rbox(f"wall_mount_{sx}", (0.045, 0.018, 0.220), (sx, -0.010, Z_c), mat=M["bracket"], parent=root, bev=0.002)
        cyl_axis(f"bolt_h_{sx}", 0.008, 0.014, (sx, -0.007, Z_c + 0.080), M["stainless"], root, axis="Y", verts=6)
        cyl_axis(f"bolt_h_bot_{sx}", 0.008, 0.014, (sx, -0.007, Z_c - 0.080), M["stainless"], root, axis="Y", verts=6)

    # 3. Water pipes exiting from bottom with MFV valve on cold
    pipe_z = Z_c - R
    for px, name, collar_mat in ((-0.040, "cold_h", M["pipe_blue"]), (0.040, "hot_h", M["pipe_red"])):
        cyl_axis(f"{name}_collar", 0.018, 0.008, (px, Y_c, pipe_z - 0.004), collar_mat, root, axis="Z", verts=24)
        cyl_axis(f"{name}_nipple", 0.0105, 0.024, (px, Y_c, pipe_z - 0.020), M["brass"], root, axis="Z", verts=24, bev=0.001)
    std.rbox("mfv_body_h", (0.024, 0.024, 0.032), (-0.040, Y_c, pipe_z - 0.040), mat=M["brass"], parent=root, bev=0.002)
    cyl_axis("mfv_spout_h", 0.0045, 0.014, (-0.054, Y_c, pipe_z - 0.046), M["brass"], root, axis="X", verts=16)
    std.rbox("mfv_lever_h", (0.018, 0.004, 0.008), (-0.040, Y_c - 0.014, pipe_z - 0.036), mat=M["black"], parent=root, bev=0.001)

    return root

def main():
    std.reset()
    M = mats()

    r_vert = build_vertical(0.0, M)
    r_horiz = build_horizontal(0.65, M)
    roots = [r_vert, r_horiz]

    print("Building geyser...")
    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    st = std.finish("geyser", roots, here=HERE, glb=True, blend=True, do_proof=False)

    # Temporary studio wall backing plane behind y = 0 so wall brackets are grounded
    lo, hi = std.bbox(roots)
    wall_w = (hi.x - lo.x) + 0.80
    wall_h = (hi.z - lo.z) + 0.60
    wall_cx = (lo.x + hi.x) / 2
    wall_cz = (lo.z + hi.z) / 2
    mat_wall = std._principled("studio_wall_tile", std._srgb("#E4E7E9"), rough=0.35, noise=0.02)
    wall = std.rbox("_studio_wall", (wall_w, 0.020, wall_h), (wall_cx, 0.012, wall_cz), mat=mat_wall, parent=None, bev=0.002)

    std.proof(os.path.join(HERE, "proof.jpg"), roots, views=((-32, 14), (0, 4), (32, 22)),
              res=720, samples=48, extra_dist=0.90)

    # Clean up temporary wall object
    bpy.data.objects.remove(wall, do_unlink=True)

    print("FINISHED geyser:", st)

if __name__ == "__main__":
    main()

