"""AVITOR Standard Kit: phone (Tier 1 prop, asset #9).
Generic high-end smartphone with active AVITOR app interface on OLED screen.
Form factor: 147.6 x 71.6 x 7.80 mm (modern 6.1" titanium rail chassis).
Variants: titanium_dark (Space Black) and titanium_light (Natural Silver).

Origin: (0, 0, 0) at bottom-centre of the phone. Front face (screen) faces -Y.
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
    # Dark variant materials
    m_dark_frame = std._principled("phone_dark_frame", S("#232426"), rough=0.28, metal=0.95, noise=0.03)
    m_dark_back = std._principled("phone_dark_back", S("#18191B"), rough=0.38, coat=0.3, noise=0.02)
    m_dark_island = std._principled("phone_dark_island", S("#1A1B1D"), rough=0.15, coat=0.6, noise=0.01)

    # Light variant materials
    m_light_frame = std._principled("phone_light_frame", S("#C8CACD"), rough=0.30, metal=0.92, noise=0.03)
    m_light_back = std._principled("phone_light_back", S("#ECECE8"), rough=0.35, coat=0.35, noise=0.02)
    m_light_island = std._principled("phone_light_island", S("#E2E3DF"), rough=0.15, coat=0.6, noise=0.01)

    # Common glass & hardware
    m_front_glass = std._principled("phone_front_glass", S("#080809"), rough=0.03, coat=1.0, spec=0.9)
    m_bezel_black = std._principled("phone_bezel_black", S("#0A0A0B"), rough=0.5)
    m_lens_glass = std._principled("phone_lens_glass", S("#050608"), rough=0.02, coat=1.0, metal=0.1)
    m_flash_emitter = std._principled("phone_flash", S("#FFF4DE"), rough=0.2, emis=S("#FFF4DE"), emis_s=5.0)
    m_sensor_dark = std._principled("phone_sensor", S("#0B0C0E"), rough=0.25)
    m_usb_interior = std._principled("phone_usb_in", S("#111112"), rough=0.6)

    # App UI screen materials (emissive)
    m_screen_bg = std._principled("phone_screen_bg", S("#0A0B0E"), rough=0.05, coat=0.8)
    m_ui_white = std._principled("phone_ui_white", S("#F5F6F8"), rough=0.2, emis=S("#FFFFFF"), emis_s=18.0)
    m_ui_cyan = std._principled("phone_ui_cyan", S("#00E5FF"), rough=0.2, emis=S("#00E5FF"), emis_s=24.0)
    m_ui_orange = std._principled("phone_ui_orange", S("#FF9100"), rough=0.2, emis=S("#FF9100"), emis_s=22.0)
    m_ui_green = std._principled("phone_ui_green", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=20.0)
    m_ui_dim = std._principled("phone_ui_dim", S("#7C8089"), rough=0.3, emis=S("#7C8089"), emis_s=8.0)
    m_ui_card = std._principled("phone_ui_card", S("#16181F"), rough=0.2, emis=S("#16181F"), emis_s=2.0)
    m_ui_pill = std._principled("phone_ui_pill", S("#20232D"), rough=0.2, emis=S("#20232D"), emis_s=3.0)

    return dict(
        dark_frame=m_dark_frame, dark_back=m_dark_back, dark_island=m_dark_island,
        light_frame=m_light_frame, light_back=m_light_back, light_island=m_light_island,
        front_glass=m_front_glass, bezel_black=m_bezel_black, lens_glass=m_lens_glass,
        flash_emitter=m_flash_emitter, sensor_dark=m_sensor_dark, usb_interior=m_usb_interior,
        screen_bg=m_screen_bg, ui_white=m_ui_white, ui_cyan=m_ui_cyan, ui_orange=m_ui_orange,
        ui_green=m_ui_green, ui_dim=m_ui_dim, ui_card=m_ui_card, ui_pill=m_ui_pill,
        chrome=std.M("chrome"), stainless=std.M("stainless")
    )

def cyl_axis(name, r, h, loc, mat, parent, axis="Y", verts=32, bev=0.001):
    rot = (math.pi / 2, 0, 0) if axis == "Y" else ((0, math.pi / 2, 0) if axis == "X" else (0, 0, 0))
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev)

def text_screen(name, text, size, loc, mat, parent, align_x="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    if FONT:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x = align_x
    cu.align_y = "CENTER"
    cu.extrude = 0.00008
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = (math.pi / 2, 0, 0)
    return ob

def build_phone(variant, x_off, M):
    root = std.root(f"phone__{variant}", (x_off, 0, 0))

    # Dimensions
    W = 0.0716   # Width (X)
    T = 0.00780  # Thickness (Y): Front at 0.0, Back at +0.00780
    H = 0.1476   # Height (Z): Bottom at 0.0, Top at +0.1476
    R_corner = 0.0090  # Corner radius

    is_dark = (variant == "titanium_dark")
    frame_mat = M["dark_frame"] if is_dark else M["light_frame"]
    back_mat = M["dark_back"] if is_dark else M["light_back"]
    island_mat = M["dark_island"] if is_dark else M["light_island"]

    # 1. Main outer chassis frame (perimeter rail)
    # Bevelled box encompassing phone boundaries
    body = std.rbox("chassis_frame", (W, T, H), (0, T / 2, H / 2), mat=frame_mat, parent=root, bev=0.0015, seg=3)

    # 2. Front screen glass (at y = 0.0)
    # Flush slightly proud glass front
    glass_w, glass_h = W - 0.0010, H - 0.0010
    front = std.rbox("front_glass", (glass_w, 0.0008, glass_h), (0, 0.0004, H / 2), mat=M["front_glass"], parent=root, bev=0.0004, seg=2)

    # 3. Rear back glass panel (at y = T - 0.0004)
    back = std.rbox("rear_glass", (glass_w, 0.0008, glass_h), (0, T - 0.0004, H / 2), mat=back_mat, parent=root, bev=0.0005, seg=2)

    # 4. Rear Camera Island (at top -X corner, looking from back = top left)
    # Island base plateau: 33 x 33 x 2.0 mm
    isl_w, isl_h, isl_d = 0.033, 0.033, 0.0020
    isl_x = -W / 2 + isl_w / 2 + 0.0035
    isl_z = H - isl_h / 2 - 0.0040
    isl_y = T + isl_d / 2
    island = std.rbox("camera_island", (isl_w, isl_d, isl_h), (isl_x, isl_y, isl_z), mat=island_mat, parent=root, bev=0.0012, seg=2)

    # Triple camera lenses
    lens_r = 0.0062
    lens_h = 0.0018
    lens_y = T + isl_d + lens_h / 2
    # Lens layout: Top, Bottom, Right
    lens_pos = [
        ("lens_top", isl_x - 0.0075, isl_z + 0.0075),
        ("lens_bot", isl_x - 0.0075, isl_z - 0.0075),
        ("lens_mid", isl_x + 0.0075, isl_z),
    ]
    for name, lx, lz in lens_pos:
        # Metal bezel ring
        std.torus(f"{name}_bezel", lens_r, 0.0007, (lx, T + isl_d + lens_h, lz), mat=M["stainless"], parent=root, rot=(math.pi / 2, 0, 0), major=32, minor=8)
        # Outer barrel
        cyl_axis(f"{name}_barrel", lens_r, lens_h, (lx, lens_y, lz), M["dark_frame"], root, axis="Y", verts=32, bev=0.0003)
        # Inner dark sapphire lens
        cyl_axis(f"{name}_glass", lens_r - 0.0008, 0.0004, (lx, T + isl_d + lens_h, lz), M["lens_glass"], root, axis="Y", verts=32, bev=0)

    # Flash LED and sensor
    cyl_axis("flash_led", 0.0025, 0.0006, (isl_x + 0.0080, T + isl_d + 0.0003, isl_z + 0.0080), M["flash_emitter"], root, axis="Y", verts=24, bev=0.0003)
    cyl_axis("mic_pinhole", 0.0012, 0.0006, (isl_x + 0.0080, T + isl_d + 0.0003, isl_z - 0.0080), M["sensor_dark"], root, axis="Y", verts=16, bev=0)

    # 5. Side buttons
    # Power button (+X edge)
    std.rbox("btn_power", (0.0006, 0.0018, 0.0160), (W / 2 + 0.0002, T / 2, H * 0.68), mat=frame_mat, parent=root, bev=0.0003)
    # Action button (-X edge, upper)
    std.rbox("btn_action", (0.0006, 0.0018, 0.0080), (-W / 2 - 0.0002, T / 2, H * 0.74), mat=frame_mat, parent=root, bev=0.0003)
    # Volume buttons (-X edge, middle)
    std.rbox("btn_vol_up", (0.0006, 0.0018, 0.0120), (-W / 2 - 0.0002, T / 2, H * 0.65), mat=frame_mat, parent=root, bev=0.0003)
    std.rbox("btn_vol_dn", (0.0006, 0.0018, 0.0120), (-W / 2 - 0.0002, T / 2, H * 0.54), mat=frame_mat, parent=root, bev=0.0003)

    # Bottom USB-C port & speakers
    std.rbox("port_usbc", (0.0082, 0.0026, 0.0010), (0, T / 2, 0.0002), mat=M["usb_interior"], parent=root, bev=0.0004)
    for sx in (-1, 1):
        for i in range(4):
            dx = sx * (0.0085 + i * 0.0025)
            cyl_axis(f"speaker_hole_{sx}_{i}", 0.0006, 0.0010, (dx, T / 2, 0.0002), M["usb_interior"], root, axis="Z", verts=12, bev=0)

    # Top earpiece slit
    std.rbox("speaker_earpiece", (0.010, 0.0008, 0.0004), (0, 0.0004, H - 0.0018), mat=M["sensor_dark"], parent=root, bev=0.0001)

    # ------------------------------------------------------------
    # 6. Screen UI (AVITOR Mobile Control App)
    # ------------------------------------------------------------
    disp_y = -0.00015  # Just in front of front glass
    disp_w, disp_h = 0.0670, 0.1420
    # Black bezel / screen active backing
    std.rbox("screen_active_plane", (disp_w, 0.0002, disp_h), (0, disp_y + 0.0001, H / 2), mat=M["screen_bg"], parent=root, bev=0.0008)

    # Dynamic island pill at top
    std.rbox("dynamic_island", (0.0180, 0.0003, 0.0055), (0, disp_y, H - 0.0065), mat=M["sensor_dark"], parent=root, bev=0.0012)
    cyl_axis("selfie_camera", 0.0014, 0.0004, (-0.0050, disp_y, H - 0.0065), M["lens_glass"], root, axis="Y", verts=16, bev=0)

    # Top Status Bar
    text_screen("ui_time", "09:41", 0.0038, (-0.0210, disp_y, H - 0.0065), M["ui_white"], root, align_x="CENTER")
    text_screen("ui_battery", "98%", 0.0034, (0.0210, disp_y, H - 0.0065), M["ui_white"], root, align_x="CENTER")

    # App Header: "AVITOR HOME"
    text_screen("ui_app_title", "AVITOR HOME", 0.0036, (0, disp_y, H - 0.0160), M["ui_dim"], root, align_x="CENTER")
    text_screen("ui_zone", "Living Room", 0.0050, (0, disp_y, H - 0.0225), M["ui_white"], root, align_x="CENTER")

    # Main Card 1: Climate Control
    card1_z = H - 0.0570
    card1_h = 0.0540
    std.rbox("ui_card_ac", (0.0610, 0.0002, card1_h), (0, disp_y, card1_z), mat=M["ui_card"], parent=root, bev=0.0020)

    # Temperature readouts
    text_screen("ui_temp_main", "22.0°", 0.0160, (0, disp_y - 0.0001, card1_z + 0.0070), M["ui_cyan"], root, align_x="CENTER")
    text_screen("ui_status_ac", "COOLING ACTIVE • 24° OUTSIDE", 0.0028, (0, disp_y - 0.0001, card1_z - 0.0070), M["ui_dim"], root, align_x="CENTER")
    text_screen("ui_eco_metric", "COP 4.8 • 0.72 kW DRAW", 0.0030, (0, disp_y - 0.0001, card1_z - 0.0140), M["ui_green"], root, align_x="CENTER")

    # Main Card 2: Hot Water Storage Status
    card2_z = H - 0.0980
    card2_h = 0.0320
    std.rbox("ui_card_tank", (0.0610, 0.0002, card2_h), (0, disp_y, card2_z), mat=M["ui_card"], parent=root, bev=0.0020)

    text_screen("ui_tank_title", "DOMESTIC HOT WATER", 0.0028, (0, disp_y - 0.0001, card2_z + 0.0080), M["ui_dim"], root, align_x="CENTER")
    text_screen("ui_tank_temp", "55°C", 0.0075, (-0.0120, disp_y - 0.0001, card2_z - 0.0020), M["ui_orange"], root, align_x="CENTER")
    text_screen("ui_tank_status", "300 L READY", 0.0034, (0.0120, disp_y - 0.0001, card2_z - 0.0020), M["ui_white"], root, align_x="CENTER")

    # Quick Mode Pills at bottom
    pills = [("MODE", -0.020), ("BOOST", 0.0), ("ECO", 0.020)]
    pill_z = H - 0.1240
    for p_name, px in pills:
        std.rbox(f"ui_pill_{p_name.lower()}", (0.0180, 0.0002, 0.0080), (px, disp_y, pill_z), mat=M["ui_pill"], parent=root, bev=0.0010)
        text_screen(f"ui_pill_txt_{p_name.lower()}", p_name, 0.0026, (px, disp_y - 0.0001, pill_z), M["ui_white"], root, align_x="CENTER")

    # Bottom Home Bar indicator
    std.rbox("ui_home_bar", (0.0320, 0.0002, 0.0012), (0, disp_y, 0.0050), mat=M["ui_white"], parent=root, bev=0.0003)

    return root

def main():
    std.reset()
    M = mats()

    r_dark = build_phone("titanium_dark", 0.0, M)
    r_light = build_phone("titanium_light", 0.10, M)
    roots = [r_dark, r_light]

    print("Building phone...")
    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    st = std.finish("phone", roots, here=HERE,
                    proof_views=((-30, 14), (0, 2), (32, 28)),
                    res=720, samples=48, extra_dist=0.85)
    print("FINISHED phone:", st)

if __name__ == "__main__":
    main()

