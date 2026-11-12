"""AVITOR Standard Kit: db_meter (Tier 2 comparison kit, asset #16).
Distribution board + energy meter for power & bill comparison scenes.
Variants:
  - home: Residential double-door MCB distribution board + digital electronic energy meter.
  - ht_industrial: 3-phase industrial power metering panel with multifunction digital meter, phase lamps, and isolator.

Dimensions:
  - home: 540 x 105 x 420 mm (Schneider Acti9 / Legrand Enis DB + Genus single-phase smart meter).
  - ht_industrial: 600 x 250 x 800 mm (Industrial RAL 7035 panel + Schneider PM5350 96x96 mm meter).

Origin: (0, 0, 0) at wall mounting plane. Front faces -Y into room.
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
    m_db_enclosure = std._principled("db_enclosure_grey", S("#D8DAD8"), rough=0.38, noise=0.06, bump=0.06)
    m_industrial_grey = std._principled("panel_ral7035", S("#C5C8C6"), rough=0.36, noise=0.08, bump=0.08)
    m_smoked_door = std._principled("db_smoked_acrylic", S("#282B30"), rough=0.10, coat=0.8, trans=0.65, ior=1.49)
    m_meter_body = std._principled("meter_casing", S("#E8EBE9"), rough=0.32, noise=0.04)
    m_meter_clear = std._principled("meter_clear_pc", S("#F2F5F3"), rough=0.06, coat=1.0, trans=0.85, ior=1.52)
    m_lcd_bg = std._principled("lcd_screen_bg", S("#8AA888"), rough=0.15, coat=0.6)
    m_lcd_digits = std._principled("lcd_digits", S("#141E14"), rough=0.4, emis=S("#141E14"), emis_s=1.0)
    m_lcd_backlight = std._principled("lcd_backlight", S("#88FF99"), rough=0.2, emis=S("#88FF99"), emis_s=8.0)
    
    # Pilot LEDs & phase lamps
    m_led_red = std._principled("lamp_phase_r", S("#FF1A00"), rough=0.2, emis=S("#FF2A00"), emis_s=15.0)
    m_led_yellow = std._principled("lamp_phase_y", S("#FFD600"), rough=0.2, emis=S("#FFE600"), emis_s=15.0)
    m_led_blue = std._principled("lamp_phase_b", S("#0066FF"), rough=0.2, emis=S("#0077FF"), emis_s=15.0)
    m_led_pulse = std._principled("meter_pulse_led", S("#FF0033"), rough=0.2, emis=S("#FF0033"), emis_s=18.0)
    
    # Internal DIN rail MCB switches
    m_mcb_body = std._principled("mcb_housing", S("#EAEAE6"), rough=0.35, noise=0.02)
    m_mcb_red = std._principled("mcb_toggle_red", S("#C41E24"), rough=0.3)
    m_mcb_green = std._principled("mcb_toggle_green", S("#1E9E40"), rough=0.3)
    m_mcb_black = std._principled("mcb_toggle_black", S("#18191A"), rough=0.3)
    m_din_rail = std.M("galvanized")
    m_busbar_copper = std.M("copper")
    
    # Industrial hardware
    m_rotary_red = std._principled("rotary_handle_red", S("#D01C20"), rough=0.3)
    m_rotary_yellow = std._principled("rotary_bezel_yellow", S("#F5C200"), rough=0.35)
    m_danger_yellow = std._principled("danger_plate_yellow", S("#FFCC00"), rough=0.4)
    m_danger_black = std.M("black_plastic")
    m_gland_brass = std.M("brass")
    m_conduit_white = std.M("upvc_white")

    return dict(
        db_enclosure=m_db_enclosure, industrial_grey=m_industrial_grey,
        smoked_door=m_smoked_door, meter_body=m_meter_body, meter_clear=m_meter_clear,
        lcd_bg=m_lcd_bg, lcd_digits=m_lcd_digits, lcd_backlight=m_lcd_backlight,
        led_red=m_led_red, led_yellow=m_led_yellow, led_blue=m_led_blue, led_pulse=m_led_pulse,
        mcb_body=m_mcb_body, mcb_red=m_mcb_red, mcb_green=m_mcb_green, mcb_black=m_mcb_black,
        din_rail=m_din_rail, busbar_copper=m_busbar_copper,
        rotary_red=m_rotary_red, rotary_yellow=m_rotary_yellow,
        danger_yellow=m_danger_yellow, danger_black=m_danger_black,
        gland_brass=m_gland_brass, conduit_white=m_conduit_white,
        chrome=std.M("chrome"), stainless=std.M("stainless")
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

# ---------------------------------------------------------------- variant home
def build_home(x_off, M):
    root = std.root("db_meter__home", (x_off, 0, 0))

    # Overall envelope: 540 mm wide x 105 mm deep x 420 mm tall
    # Layout: Digital Meter on Left (X = -0.150), MCB Distribution Board on Right (X = 0.120)

    # 1. Residential Digital Energy Meter (Left, X = -0.150)
    m_w, m_h, m_d = 0.145, 0.210, 0.082
    mx, my, mz = -0.150, -m_d / 2, 0.0
    # Main meter base enclosure
    std.rbox("meter_box", (m_w, m_d - 0.015, m_h), (mx, - (m_d - 0.015) / 2, mz), mat=M["meter_body"], parent=root, bev=0.003)
    # Upper clear cover over display
    std.rbox("meter_window", (m_w - 0.012, 0.016, m_h * 0.58), (mx, -m_d + 0.008, mz + m_h * 0.18), mat=M["meter_clear"], parent=root, bev=0.002)
    # Lower terminal cover (with lead seal hole)
    std.rbox("meter_term_cover", (m_w - 0.008, 0.018, m_h * 0.36), (mx, -m_d + 0.009, mz - m_h * 0.28), mat=M["meter_body"], parent=root, bev=0.002)
    # Anti-tamper lead seal wire & disc
    cyl_axis("seal_disc", 0.0055, 0.0025, (mx, -m_d - 0.002, mz - m_h * 0.28), M["stainless"], root, axis="Y", verts=16)

    # LCD Energy Display Screen
    lcd_y = -m_d + 0.006
    std.rbox("meter_lcd_panel", (0.075, 0.002, 0.038), (mx, lcd_y, mz + 0.045), mat=M["lcd_backlight"], parent=root, bev=0.001)
    # Active energy reading: "04821.6 kWh"
    text_curve("txt_kwh_val", "04821.6", 0.0125, (mx - 0.008, lcd_y - 0.0008, mz + 0.045), M["lcd_digits"], root)
    text_curve("txt_kwh_unit", "kWh", 0.0055, (mx + 0.026, lcd_y - 0.0008, mz + 0.045), M["lcd_digits"], root)
    text_curve("txt_meter_brand", "ELECTRONIC ENERGY METER", 0.0030, (mx, lcd_y - 0.0008, mz + 0.072), M["mcb_black"], root)
    text_curve("txt_meter_spec", "1-PHASE 2-WIRE • 240V 10-60A", 0.0024, (mx, lcd_y - 0.0008, mz + 0.018), M["mcb_black"], root)

    # Optical communication port & Calibration pulse LED
    cyl_axis("meter_optical_port", 0.007, 0.003, (mx - 0.035, -m_d - 0.001, mz - 0.005), M["mcb_black"], root, axis="Y", verts=24)
    cyl_axis("meter_cal_led", 0.0025, 0.002, (mx + 0.035, -m_d - 0.001, mz - 0.005), M["led_pulse"], root, axis="Y", verts=16)
    text_curve("txt_cal_label", "CAL • 3200 imp/kWh", 0.0022, (mx + 0.035, -m_d - 0.002, mz - 0.012), M["mcb_black"], root)

    # 2. Residential MCB Distribution Board (Right, X = 0.130)
    db_w, db_h, db_d = 0.310, 0.415, 0.095
    db_x, db_y, db_z = 0.130, -db_d / 2, 0.0
    # Outer sheet steel enclosure
    std.rbox("db_casing", (db_w, db_d, db_h), (db_x, db_y, db_z), mat=M["db_enclosure"], parent=root, bev=0.003)
    # Recessed inner door frame
    std.rbox("db_door_frame", (db_w - 0.024, 0.004, db_h - 0.024), (db_x, -db_d - 0.001, db_z), mat=M["db_enclosure"], parent=root, bev=0.002)
    # Smoked transparent acrylic viewing door
    std.rbox("db_smoked_door", (db_w - 0.038, 0.005, db_h - 0.038), (db_x, -db_d - 0.003, db_z), mat=M["smoked_door"], parent=root, bev=0.002)
    # Door latch push button
    cyl_axis("db_door_latch", 0.006, 0.004, (db_x + db_w / 2 - 0.028, -db_d - 0.006, db_z), M["chrome"], root, axis="Y", verts=16)

    # Cover fixing screws on DB deadfront
    for sx in (-db_w / 2 + 0.016, db_w / 2 - 0.016):
        for sz in (-db_h / 2 + 0.016, db_h / 2 - 0.016):
            cyl_axis(f"db_cover_screw_{sx}_{sz}", 0.0035, 0.003, (db_x + sx, -db_d - 0.002, db_z + sz), M["stainless"], root, axis="Y", verts=16)

    # Lead seal wire on energy meter
    cyl_axis("meter_seal_wire", 0.0008, 0.024, (mx, -m_d - 0.004, mz - m_h * 0.28), M["busbar_copper"], root, axis="Z", verts=8)

    # Internal DIN rail & MCBs (visible through smoked acrylic door)
    din_y = -0.055
    # DIN rail steel strip
    std.rbox("din_rail_top", (db_w - 0.060, 0.004, 0.035), (db_x, din_y, db_z + 0.080), mat=M["din_rail"], parent=root, bev=0.0008)
    std.rbox("din_rail_bot", (db_w - 0.060, 0.004, 0.035), (db_x, din_y, db_z - 0.080), mat=M["din_rail"], parent=root, bev=0.0008)

    # MCB terminal screws and label directories
    for row_i, rz in enumerate((db_z + 0.080, db_z - 0.080)):
        std.rbox(f"db_label_strip_{row_i}", (0.170, 0.001, 0.012), (db_x - 0.010, din_y - 0.046, rz - 0.046), mat=M["lcd_bg"], parent=root, bev=0.0005)
        for k in range(8):
            px = db_x - 0.075 + k * 0.018
            cyl_axis(f"mcb_screw_t_{row_i}_{k}", 0.0022, 0.002, (px, din_y - 0.022, rz + 0.038), M["stainless"], root, axis="Z", verts=12)
            cyl_axis(f"mcb_screw_b_{row_i}_{k}", 0.0022, 0.002, (px, din_y - 0.022, rz - 0.038), M["stainless"], root, axis="Z", verts=12)

    # Main Isolator MCB (Double Pole, 36 mm wide)
    std.rbox("mcb_main_iso", (0.036, 0.045, 0.082), (db_x - 0.085, din_y - 0.022, db_z + 0.080), mat=M["mcb_body"], parent=root, bev=0.0015)
    std.rbox("mcb_iso_toggle", (0.016, 0.014, 0.016), (db_x - 0.085, din_y - 0.048, db_z + 0.080), mat=M["mcb_red"], parent=root, bev=0.001)

    # Row of Single Pole Circuit MCBs (Lighting, Power, AC, Geyser)
    mcb_colors = [M["mcb_green"], M["mcb_green"], M["mcb_black"], M["mcb_black"], M["mcb_red"], M["mcb_red"]]
    for i, c_mat in enumerate(mcb_colors):
        px = db_x - 0.045 + i * 0.018
        std.rbox(f"mcb_sp_{i}", (0.0175, 0.045, 0.082), (px, din_y - 0.022, db_z + 0.080), mat=M["mcb_body"], parent=root, bev=0.001)
        # Toggle handle (switched ON: pointing UP)
        std.rbox(f"mcb_toggle_{i}", (0.008, 0.014, 0.014), (px, din_y - 0.048, db_z + 0.085), mat=c_mat, parent=root, bev=0.001)

    # Lower Row MCBs (Spares and sub-circuits)
    for i in range(8):
        px = db_x - 0.075 + i * 0.018
        std.rbox(f"mcb_bot_{i}", (0.0175, 0.045, 0.082), (px, din_y - 0.022, db_z - 0.080), mat=M["mcb_body"], parent=root, bev=0.001)
        std.rbox(f"mcb_b_toggle_{i}", (0.008, 0.014, 0.014), (px, din_y - 0.048, db_z - 0.075), mat=M["mcb_black"], parent=root, bev=0.001)

    # 3. Rigid PVC Electrical Conduits linking Meter and DB
    # Interconnecting horizontal conduit
    std.cyl("conduit_inter", 0.0125, 0.080, ((mx + db_x) / 2, -0.040, mz - 0.120), mat=M["conduit_white"], parent=root, rot=(0, math.pi/2, 0))
    # Vertical incoming mains conduit to meter (bottom)
    std.cyl("conduit_mains_in", 0.016, 0.120, (mx, -0.040, mz - m_h / 2 - 0.060), mat=M["conduit_white"], parent=root, rot=(0, 0, 0))
    # Vertical outgoing conduits from DB (top)
    for ox in (-0.060, 0.0, 0.060):
        std.cyl(f"conduit_out_{ox}", 0.0125, 0.100, (db_x + ox, -0.040, db_z + db_h / 2 + 0.050), mat=M["conduit_white"], parent=root, rot=(0, 0, 0))

    return root

# ---------------------------------------------------------------- variant ht_industrial
def build_industrial(x_off, M):
    root = std.root("db_meter__ht_industrial", (x_off, 0, 0))

    # Casing: 600 mm W x 250 mm D x 800 mm H (RAL 7035 Pebble Grey)
    W, D, H = 0.600, 0.250, 0.800
    cy = -D / 2

    # 1. Main steel enclosure body
    std.rbox("ind_cubicle", (W, D, H), (0, cy, 0), mat=M["industrial_grey"], parent=root, bev=0.004)
    # Hinged front door panel with edge chamfer
    std.rbox("ind_door", (W - 0.016, 0.012, H - 0.016), (0, -D - 0.006, 0), mat=M["industrial_grey"], parent=root, bev=0.003)
    # Continuous stainless piano hinge along left door edge
    std.cyl("ind_piano_hinge", 0.005, H - 0.040, (-W / 2 + 0.005, -D - 0.008, 0), mat=M["stainless"], parent=root, verts=20)

    # Lifting eyebolts on top of industrial cubicle
    for ex in (-W / 2 + 0.060, W / 2 - 0.060):
        std.torus(f"ind_eyebolt_{ex}", 0.016, 0.004, (ex, cy, H / 2 + 0.022), mat=M["stainless"], parent=root, rot=(0, math.pi / 2, 0), major=24, minor=8)
        cyl_axis(f"ind_eyebolt_collar_{ex}", 0.012, 0.008, (ex, cy, H / 2 + 0.004), M["stainless"], root, axis="Z", verts=20)

    # Heavy industrial quarter-turn door latches & chrome T-handle
    for ly in (-H / 2 + 0.140, H / 2 - 0.140):
        cyl_axis(f"ind_latch_{ly}", 0.014, 0.008, (W / 2 - 0.035, -D - 0.014, ly), M["chrome"], root, axis="Y", verts=24)
        std.rbox(f"ind_key_slot_{ly}", (0.003, 0.002, 0.010), (W / 2 - 0.035, -D - 0.018, ly), mat=M["mcb_black"], parent=root, bev=0.0005)
    std.rbox("ind_t_handle_base", (0.024, 0.006, 0.060), (W / 2 - 0.035, -D - 0.014, 0.0), mat=M["chrome"], parent=root, bev=0.002)
    std.rbox("ind_t_handle_bar", (0.014, 0.020, 0.110), (W / 2 - 0.035, -D - 0.024, 0.0), mat=M["chrome"], parent=root, bev=0.002)

    # Bottom earthing stud with brass nut
    cyl_axis("ind_earth_stud", 0.006, 0.016, (W / 2 - 0.040, -D - 0.008, -H / 2 + 0.035), M["gland_brass"], root, axis="Y", verts=16)
    cyl_axis("ind_earth_nut", 0.008, 0.006, (W / 2 - 0.040, -D - 0.014, -H / 2 + 0.035), M["gland_brass"], root, axis="Y", verts=6)

    # 2. Main 3-Phase Rotary Isolator Switch (Centre-Right)
    iso_x, iso_z = 0.140, 0.080
    iso_y = -D - 0.012
    # Yellow circular warning escutcheon plate
    cyl_axis("iso_yellow_plate", 0.046, 0.003, (iso_x, iso_y - 0.002, iso_z), M["rotary_yellow"], root, axis="Y", verts=48)
    text_curve("txt_iso_on", "ON", 0.007, (iso_x, iso_y - 0.004, iso_z + 0.034), M["danger_black"], root)
    text_curve("txt_iso_off", "OFF", 0.007, (iso_x - 0.034, iso_y - 0.004, iso_z), M["danger_black"], root)
    # Red heavy-duty padlockable rotary handle
    cyl_axis("iso_hub", 0.022, 0.016, (iso_x, iso_y - 0.010, iso_z), M["rotary_red"], root, axis="Y", verts=32, bev=0.002)
    std.rbox("iso_handle_lever", (0.018, 0.036, 0.088), (iso_x, iso_y - 0.026, iso_z + 0.015), mat=M["rotary_red"], parent=root, bev=0.002)

    # 3. 3-Phase Digital Multifunction Power Meter (Schneider PM5350 class, 96 x 96 mm)
    pm_x, pm_z = -0.120, 0.120
    pm_y = -D - 0.012
    # 96 x 96 mm square bezel
    std.rbox("pm_bezel", (0.096, 0.008, 0.096), (pm_x, pm_y - 0.004, pm_z), mat=M["danger_black"], parent=root, bev=0.002)
    # Graphic backlit LCD display screen (72 x 54 mm)
    std.rbox("pm_screen", (0.072, 0.002, 0.054), (pm_x, pm_y - 0.008, pm_z + 0.008), mat=M["lcd_backlight"], parent=root, bev=0.001)
    # Live industrial power readouts
    text_curve("pm_txt_kw", "78.6 kW", 0.010, (pm_x, pm_y - 0.010, pm_z + 0.018), M["lcd_digits"], root)
    text_curve("pm_txt_volts", "V: 415.2 V   PF: 0.98", 0.0045, (pm_x, pm_y - 0.010, pm_z + 0.004), M["lcd_digits"], root)
    text_curve("pm_txt_kwh", "TOT: 184,290 kWh", 0.0048, (pm_x, pm_y - 0.010, pm_z - 0.008), M["lcd_digits"], root)
    # Membrane navigation buttons below screen
    for i in range(4):
        bx = pm_x - 0.027 + i * 0.018
        std.rbox(f"pm_btn_{i}", (0.012, 0.002, 0.007), (bx, pm_y - 0.008, pm_z - 0.032), mat=M["mcb_body"], parent=root, bev=0.0005)

    # 4. 3-Phase Pilot Indicator Lamps (R, Y, B, Ø22 mm industrial indicators)
    lamp_z = 0.280
    lamp_y = -D - 0.012
    lamps = [("lamp_R", -0.060, M["led_red"], "R"),
             ("lamp_Y", 0.0, M["led_yellow"], "Y"),
             ("lamp_B", 0.060, M["led_blue"], "B")]
    for name, lx, lmat, phase_code in lamps:
        cyl_axis(f"{name}_bezel", 0.015, 0.006, (lx, lamp_y - 0.003, lamp_z), M["chrome"], root, axis="Y", verts=24)
        cyl_axis(f"{name}_lens", 0.011, 0.008, (lx, lamp_y - 0.007, lamp_z), lmat, root, axis="Y", verts=24, bev=0.002)
        text_curve(f"txt_{phase_code}", phase_code, 0.0055, (lx, lamp_y - 0.004, lamp_z + 0.022), M["mcb_black"], root)

    # 5. Stamped Warning Plate: "DANGER 415 VOLTS"
    dang_z = -0.160
    dang_y = -D - 0.012
    std.rbox("danger_plate", (0.240, 0.0015, 0.120), (0, dang_y - 0.001, dang_z), mat=M["danger_yellow"], parent=root, bev=0.002)
    # Red danger border
    std.rbox("danger_border", (0.230, 0.0018, 0.110), (0, dang_y - 0.0012, dang_z), mat=M["rotary_red"], parent=root, bev=0.001)
    std.rbox("danger_inner", (0.222, 0.0020, 0.102), (0, dang_y - 0.0014, dang_z), mat=M["danger_yellow"], parent=root, bev=0.001)
    # Text
    text_curve("dang_txt_top", "D A N G E R", 0.0140, (0, dang_y - 0.0022, dang_z + 0.028), M["rotary_red"], root)
    text_curve("dang_txt_volt", "415 VOLTS", 0.0130, (0, dang_y - 0.0022, dang_z + 0.002), M["danger_black"], root)
    text_curve("dang_txt_sub", "AUTHORIZED PERSONNEL ONLY", 0.0042, (0, dang_y - 0.0022, dang_z - 0.026), M["danger_black"], root)

    # 6. Heavy Brass Cable Glands at Bottom Plate
    bot_y = cy
    for gx in (-0.160, 0.0, 0.160):
        cyl_axis(f"gland_flange_{gx}", 0.024, 0.008, (gx, bot_y, -H / 2 - 0.004), M["gland_brass"], root, axis="Z", verts=24)
        cyl_axis(f"gland_hex_{gx}", 0.021, 0.018, (gx, bot_y, -H / 2 - 0.016), M["gland_brass"], root, axis="Z", verts=6, bev=0.001)
        # Armored cable stub (SWA black cable)
        cyl_axis(f"swa_cable_{gx}", 0.014, 0.080, (gx, bot_y, -H / 2 - 0.055), M["mcb_black"], root, axis="Z", verts=24)

    return root

def main():
    std.reset()
    M = mats()

    r_home = build_home(0.0, M)
    r_ind = build_industrial(0.75, M)
    roots = [r_home, r_ind]

    print("Building db_meter...")
    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    st = std.finish("db_meter", roots, here=HERE,
                    proof_views=((-32, 14), (0, 4), (32, 26)),
                    res=720, samples=48, extra_dist=0.85)
    print("FINISHED db_meter:", st)

if __name__ == "__main__":
    main()

