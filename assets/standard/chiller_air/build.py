"""AVITOR Standard Kit: chiller_air (Tier 2 comparison kit, asset #18).
Commercial air-cooled liquid chiller with V-bank coils and top axial fans.
Regular-way large building / industrial chilled water plant.

Real dimensions:
  - Carrier 30XA AquaForce / Trane Sintesis 100 kW: 2.20 x 1.15 x 1.85 m.
  - Twin V-bank microchannel condenser coils, two top Ø800 mm axial fans.
  - Shell-and-tube insulated evaporator, 3" flanged hydronic connections.

Origin: (0, 0, 0) at floor centre. Front control cabinet faces -Y.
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
    m_chiller_grey = std._principled("chiller_panel_grey", S("#D2D5D4"), rough=0.38, noise=0.06, bump=0.06)
    m_frame_dark = std._principled("chiller_frame_dark", S("#2E3134"), rough=0.42, metal=0.7, noise=0.08)
    m_coil_fin = std.M("aluminium_fin")
    m_fan_cowl = std._principled("fan_cowl_dark", S("#35383B"), rough=0.35, noise=0.04)
    m_fan_blade = std.M("fan_blade")
    m_mesh_guard = std._principled("guard_wire", S("#8E9296"), rough=0.25, metal=1.0)
    m_evap_ins = std.M("insulation_black")
    m_pipe_blue = std.M("label_blue")
    m_pipe_dark = std._principled("pipe_cast_iron", S("#2C2E30"), rough=0.45, metal=0.5)
    m_lcd_screen = std._principled("chiller_touch_lcd", S("#081A2A"), rough=0.08, coat=0.8)
    m_lcd_ui = std._principled("chiller_ui_cyan", S("#00E5FF"), rough=0.2, emis=S("#00E5FF"), emis_s=18.0)
    m_rotary_red = std._principled("iso_handle_red", S("#D01C20"), rough=0.3)
    m_rotary_yellow = std._principled("iso_bezel_yellow", S("#F5C200"), rough=0.35)
    m_run_green = std._principled("run_lamp_green", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=15.0)
    m_alarm_amber = std._principled("alarm_lamp_amber", S("#FF9100"), rough=0.2, emis=S("#FF9100"), emis_s=15.0)

    return dict(
        chiller_grey=m_chiller_grey, frame_dark=m_frame_dark, coil_fin=m_coil_fin,
        fan_cowl=m_fan_cowl, fan_blade=m_fan_blade, mesh_guard=m_mesh_guard,
        evap_ins=m_evap_ins, pipe_blue=m_pipe_blue, pipe_dark=m_pipe_dark,
        lcd_screen=m_lcd_screen, lcd_ui=m_lcd_ui,
        rotary_red=m_rotary_red, rotary_yellow=m_rotary_yellow,
        run_green=m_run_green, alarm_amber=m_alarm_amber,
        brass=std.M("brass"), chrome=std.M("chrome"), stainless=std.M("stainless"),
        galvanized=std.M("galvanized"), rubber=std.M("rubber"), copper=std.M("copper")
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

def build_chiller():
    M = mats()
    root = std.root("chiller_air")

    # Dimensions
    L = 2.200  # Length along Y (-1.100 to +1.100)
    W = 1.150  # Width along X (-0.575 to +0.575)
    H = 1.850  # Total height to top fan guard

    # 1. Structural C-Channel Skid Frame & Isolators
    skid_h = 0.120
    for sx in (-W / 2 + 0.050, W / 2 - 0.050):
        std.rbox(f"skid_rail_{sx}", (0.080, L, skid_h), (sx, 0, skid_h / 2), mat=M["frame_dark"], parent=root, bev=0.003)
    for sy in (-L / 2 + 0.150, -L / 4, 0.0, L / 4, L / 2 - 0.150):
        std.rbox(f"skid_cross_{sy}", (W - 0.100, 0.080, skid_h), (0, sy, skid_h / 2), mat=M["frame_dark"], parent=root, bev=0.003)
        for sx in (-W / 2 + 0.050, W / 2 - 0.050):
            cyl_axis(f"foot_pad_{sx}_{sy}", 0.055, 0.024, (sx, sy, 0.012), M["rubber"], root, axis="Z", verts=24)
            # Rigging lifting eye bracket
            std.torus(f"lift_lug_{sx}_{sy}", 0.028, 0.008, (sx + (0.020 if sx > 0 else -0.020), sy, skid_h * 0.7), mat=M["stainless"], parent=root, rot=(0, math.pi/2, 0), major=24, minor=8)

    # 2. Lower Acoustic Compressor Enclosure Compartment (from Z = 0.120 to Z = 0.820)
    comp_h = 0.700
    comp_z = skid_h + comp_h / 2
    # Acoustic enclosure side louvre / mesh panels
    std.rbox("comp_enclosure_body", (W - 0.040, L - 0.350, comp_h), (0, 0.100, comp_z), mat=M["chiller_grey"], parent=root, bev=0.004)
    # Perforated acoustic louvre slots on side panels
    for sx in (-W / 2 + 0.018, W / 2 - 0.018):
        for i in range(12):
            lz = comp_z - comp_h / 2 + 0.060 + i * 0.048
            std.rbox(f"louvre_slot_{sx}_{i}", (0.004, L - 0.500, 0.018), (sx, 0.100, lz), mat=M["frame_dark"], parent=root, bev=0.001)

    # Twin Semi-Hermetic Screw Compressors (visible through acoustic louvres / end service doors)
    for cy in (-0.250, 0.450):
        cyl_axis(f"compressor_barrel_{cy}", 0.160, 0.550, (0, cy, comp_z - 0.080), M["frame_dark"], root, axis="Y", verts=32, bev=0.008)
        cyl_axis(f"motor_head_{cy}", 0.180, 0.120, (0, cy - 0.280, comp_z - 0.080), M["frame_dark"], root, axis="Y", verts=32, bev=0.004)
        cyl_axis(f"suction_bell_{cy}", 0.090, 0.140, (0, cy + 0.280, comp_z - 0.020), M["cast_iron" if "cast_iron" in M else "pipe_dark"], root, axis="Z", verts=24)

    # 3. Evaporator (Insulated Shell-and-Tube Heat Exchanger)
    evap_z = comp_z - 0.180
    cyl_axis("evap_vessel", 0.140, L - 0.500, (-0.160, 0.100, evap_z), M["evap_ins"], root, axis="Y", verts=32, bev=0.010)

    # 4. Hydronic Chilled Water Connections (Mounted on right side +X)
    pipe_x = W / 2 + 0.020
    # 3" (DN80) Chilled Water Supply (Cold, 7°C)
    cyl_axis("chw_supply_pipe", 0.045, 0.180, (pipe_x - 0.060, 0.350, evap_z + 0.080), M["pipe_blue"], root, axis="X", verts=24)
    cyl_axis("chw_supply_flange", 0.095, 0.022, (pipe_x + 0.020, 0.350, evap_z + 0.080), M["pipe_dark"], root, axis="X", verts=24, bev=0.002)
    # 3" (DN80) Chilled Water Return (Warm, 12°C)
    cyl_axis("chw_return_pipe", 0.045, 0.180, (pipe_x - 0.060, -0.150, evap_z + 0.080), M["pipe_blue"], root, axis="X", verts=24)
    cyl_axis("chw_return_flange", 0.095, 0.022, (pipe_x + 0.020, -0.150, evap_z + 0.080), M["pipe_dark"], root, axis="X", verts=24, bev=0.002)

    # 8 Hex bolts on each hydronic pipe flange
    for p_name, py in (("chw_supply", 0.350), ("chw_return", -0.150)):
        for k in range(8):
            a = k * math.pi / 4; fy = py + 0.072 * math.cos(a); fz = evap_z + 0.080 + 0.072 * math.sin(a)
            cyl_axis(f"{p_name}_bolt_{k}", 0.006, 0.026, (pipe_x + 0.020, fy, fz), M["stainless"], root, axis="X", verts=6)

    # Ports
    std.cyl("PORT_chw_supply_1", 0.045, 0.010, (pipe_x + 0.030, 0.350, evap_z + 0.080), mat=M["brass"], parent=root, rot=(0, math.pi/2, 0))
    std.cyl("PORT_chw_return_1", 0.045, 0.010, (pipe_x + 0.030, -0.150, evap_z + 0.080), mat=M["brass"], parent=root, rot=(0, math.pi/2, 0))

    # Pressure & Temperature Gauges on pipes
    cyl_axis("gauge_stem_s", 0.008, 0.040, (pipe_x - 0.020, 0.350, evap_z + 0.150), M["brass"], root, axis="Z", verts=16)
    cyl_axis("gauge_face_s", 0.038, 0.016, (pipe_x - 0.020, 0.350, evap_z + 0.200), M["stainless"], root, axis="Y", verts=24)
    cyl_axis("gauge_stem_r", 0.008, 0.040, (pipe_x - 0.020, -0.150, evap_z + 0.150), M["brass"], root, axis="Z", verts=16)
    cyl_axis("gauge_face_r", 0.038, 0.016, (pipe_x - 0.020, -0.150, evap_z + 0.200), M["stainless"], root, axis="Y", verts=24)

    text_curve("txt_chw_out", "CHW SUPPLY • 7°C", 0.0055, (pipe_x - 0.020, 0.350, evap_z + 0.020), M["pipe_blue"], root, rot=(0, -math.pi/2, 0))
    text_curve("txt_chw_in", "CHW RETURN • 12°C", 0.0055, (pipe_x - 0.020, -0.150, evap_z + 0.020), M["pipe_blue"], root, rot=(0, -math.pi/2, 0))

    # 5. Twin V-Bank Microchannel Condenser Coils on Top (Z = 0.820 to Z = 1.480)
    coil_z0 = skid_h + comp_h
    coil_h = 0.660
    coil_len = L - 0.350
    bank_len = 0.720
    # V-bank inclination angle (~28° / 0.489 rad per dispatch guidance; or math.radians(22))
    ang_v = math.radians(28)
    c_th = 0.045
    c_w = 0.460
    apex_gap = 0.016  # clean 16 mm apex clearance across X=0 (spec: 10-20 mm)

    # Exact formula for zero overlap across X=0 and clean apex gap:
    # Under Euler rotation (0, ang_v, 0), the furthest inner corner has local offset (+c_w/2, +c_th/2).
    # Its projected world X half-extent from object center is:
    dx_half = (c_w / 2.0) * math.cos(ang_v) + (c_th / 2.0) * math.sin(ang_v)
    # Placing inner edges at X = ±apex_gap / 2 yields exact coil slab centers:
    coil_x_L = -(dx_half + apex_gap / 2.0)
    coil_x_R = +(dx_half + apex_gap / 2.0)

    # Middle and end structural division bulkheads
    std.rbox("coil_bulkhead_mid", (W - 0.040, 0.035, coil_h), (0, 0.100, coil_z0 + coil_h / 2), mat=M["chiller_grey"], parent=root, bev=0.002)
    std.rbox("coil_bulkhead_front", (W - 0.040, 0.025, coil_h), (0, -0.655, coil_z0 + coil_h / 2), mat=M["chiller_grey"], parent=root, bev=0.002)
    std.rbox("coil_bulkhead_rear", (W - 0.040, 0.025, coil_h), (0, 0.855, coil_z0 + coil_h / 2), mat=M["chiller_grey"], parent=root, bev=0.002)

    # Copper headers:
    # Bottom liquid headers at X = ±0.103 m (guarantees 17 mm clearance to vertical discharge riser at X=0.160)
    # Top gas headers at X = ±0.270 m (perfectly aligned with horizontal discharge pipe at X=0.270)
    hdr_bot_x = 0.103
    hdr_top_x = 0.270

    # Distinct twin V-banks along Y centered under each fan (-0.280 and 0.480)
    for b_idx, bank_y in enumerate((-0.280, 0.480)):
        # Left slab of V
        c1 = std.rbox(f"coil_slab_{b_idx}_L", (c_w, bank_len, c_th), (coil_x_L, bank_y, coil_z0 + coil_h / 2), mat=M["coil_fin"], parent=root, bev=0.002)
        c1.rotation_euler = (0, ang_v, 0)
        # Right slab of V
        c2 = std.rbox(f"coil_slab_{b_idx}_R", (c_w, bank_len, c_th), (coil_x_R, bank_y, coil_z0 + coil_h / 2), mat=M["coil_fin"], parent=root, bev=0.002)
        c2.rotation_euler = (0, -ang_v, 0)

        # Condenser copper liquid headers (bottom)
        cyl_axis(f"cond_hdr_{b_idx}_L", 0.018, bank_len, (-hdr_bot_x, bank_y, coil_z0 + 0.035), M["copper"], root, axis="Y", verts=16)
        cyl_axis(f"cond_hdr_{b_idx}_R", 0.018, bank_len, (hdr_bot_x, bank_y, coil_z0 + 0.035), M["copper"], root, axis="Y", verts=16)
        # Condenser copper gas headers (top)
        cyl_axis(f"cond_top_hdr_{b_idx}_L", 0.022, bank_len, (-hdr_top_x, bank_y, coil_z0 + coil_h - 0.035), M["copper"], root, axis="Y", verts=16)
        cyl_axis(f"cond_top_hdr_{b_idx}_R", 0.022, bank_len, (hdr_top_x, bank_y, coil_z0 + coil_h - 0.035), M["copper"], root, axis="Y", verts=16)

    # Copper refrigerant distributor piping loops, filter driers, and expansion valves
    for i, cy in enumerate((-0.250, 0.450)):
        # Hot gas discharge line from compressor rising to condenser
        cyl_axis(f"refrig_disch_{i}_v", 0.022, 0.480, (0.160, cy, comp_z + 0.240), M["copper"], root, axis="Z", verts=16)
        cyl_axis(f"refrig_disch_{i}_h", 0.022, 0.220, (0.270, cy, comp_z + 0.480), M["copper"], root, axis="X", verts=16)
        # Liquid line filter drier
        cyl_axis(f"filter_drier_{i}", 0.032, 0.170, (0.340, cy - 0.060, comp_z - 0.040), M["frame_dark"], root, axis="Y", verts=24, bev=0.003)
        cyl_axis(f"sight_glass_{i}", 0.016, 0.014, (0.370, cy - 0.060, comp_z - 0.040), M["brass"], root, axis="X", verts=16)
        cyl_axis(f"liq_line_{i}_in", 0.014, 0.140, (0.340, cy - 0.180, comp_z - 0.040), M["copper"], root, axis="Y", verts=16)
        cyl_axis(f"liq_line_{i}_out", 0.014, 0.100, (0.340, cy + 0.050, comp_z - 0.040), M["copper"], root, axis="Y", verts=16)
        # Electronic expansion valve (EEV) block
        std.rbox(f"eev_body_{i}", (0.048, 0.048, 0.065), (0.340, cy + 0.140, comp_z - 0.040), mat=M["brass"], parent=root, bev=0.002)
        cyl_axis(f"eev_actuator_{i}", 0.022, 0.045, (0.340, cy + 0.140, comp_z + 0.015), M["frame_dark"], root, axis="Z", verts=20, bev=0.002)
        # Distributor cone and capillary loops
        cyl_axis(f"distributor_{i}", 0.018, 0.040, (0.340, cy + 0.190, comp_z - 0.040), M["brass"], root, axis="Y", verts=16)
        for k in range(4):
            a_loop = k * math.pi / 2
            lx = 0.340 + 0.026 * math.cos(a_loop)
            lz = comp_z - 0.040 + 0.026 * math.sin(a_loop)
            cyl_axis(f"dist_tube_{i}_{k}", 0.004, 0.090, (lx, cy + 0.240, lz), M["copper"], root, axis="Y", verts=12)
            std.torus(f"dist_loop_{i}_{k}", 0.020, 0.0035, (lx, cy + 0.285, lz), M["copper"], root, rot=(0, math.pi/2, 0), major=16, minor=6)

    # Protective louvered hail guards along the outer sides of the V-bank coils
    for sx in (-W / 2 + 0.008, W / 2 - 0.008):
        std.rbox(f"hail_guard_{sx}", (0.012, coil_len, coil_h), (sx, 0.100, coil_z0 + coil_h / 2), mat=M["chiller_grey"], parent=root, bev=0.002)
        for li in range(12):
            lz = coil_z0 + 0.050 + li * 0.048
            std.rbox(f"hail_slot_{sx}_{li}", (0.004, coil_len - 0.060, 0.014), (sx, 0.100, lz), mat=M["frame_dark"], parent=root, bev=0.001)

    # Top plenum deck plate over V-coils
    deck_z = coil_z0 + coil_h
    std.rbox("top_fan_deck", (W - 0.020, coil_len + 0.040, 0.035), (0, 0.100, deck_z - 0.015), mat=M["chiller_grey"], parent=root, bev=0.003)

    # 6. Top Axial Discharge Condenser Fans (Twin Ø800 mm fans)
    fan_r = 0.400
    fan_cowl_h = 0.180
    fan_cowl_z = deck_z + fan_cowl_h / 2
    for i, fy in enumerate((-0.280, 0.480)):
        # Aerodynamic discharge cowl
        cyl_axis(f"fan_cowl_{i}", fan_r + 0.025, fan_cowl_h, (0, fy, fan_cowl_z), M["fan_cowl"], root, axis="Z", verts=48, bev=0.008)
        # Fan motor & hub
        cyl_axis(f"fan_motor_{i}", 0.090, 0.140, (0, fy, fan_cowl_z - 0.020), M["frame_dark"], root, axis="Z", verts=24, bev=0.004)
        # 5-blade sickle impeller
        for b in range(5):
            bang = b * 2 * math.pi / 5
            bx = (fan_r * 0.52) * math.cos(bang)
            by = fy + (fan_r * 0.52) * math.sin(bang)
            b_ob = std.rbox(f"blade_{i}_{b}", (fan_r * 0.75, 0.085, 0.008), (bx, by, fan_cowl_z - 0.010), mat=M["fan_blade"], parent=root, bev=0.001)
            b_ob.rotation_euler = (0, 0, bang + 0.4)
        # Wire mesh dome finger guard on top with concentric rings and radial spokes
        std.torus(f"guard_rim_{i}", fan_r + 0.020, 0.006, (0, fy, deck_z + fan_cowl_h), mat=M["mesh_guard"], parent=root, rot=(0, 0, 0), major=48, minor=8)
        std.torus(f"guard_inner_{i}", fan_r * 0.55, 0.004, (0, fy, deck_z + fan_cowl_h + 0.015), mat=M["mesh_guard"], parent=root, rot=(0, 0, 0), major=36, minor=6)
        for ri in range(8):
            ra = ri * math.pi / 4
            std.rbox(f"guard_radial_{i}_{ri}", (fan_r * 0.95, 0.004, 0.004), (0, fy, deck_z + fan_cowl_h + 0.008), mat=M["mesh_guard"], parent=root, rot=(0, 0, ra), bev=0.0008)

    # 7. Main Electrical Control Cabinet (Front face, Y = -L/2)
    cab_y = -L / 2 + 0.150
    cab_w, cab_d, cab_h = W - 0.080, 0.280, 0.850
    cab_z = skid_h + cab_h / 2
    std.rbox("ctrl_cabinet_body", (cab_w, cab_d, cab_h), (0, cab_y, cab_z), mat=M["chiller_grey"], parent=root, bev=0.004)
    # Double door seam
    std.rbox("ctrl_door_left", (cab_w / 2 - 0.012, 0.008, cab_h - 0.024), (-cab_w / 4, cab_y - cab_d / 2 - 0.004, cab_z), mat=M["chiller_grey"], parent=root, bev=0.002)
    std.rbox("ctrl_door_right", (cab_w / 2 - 0.012, 0.008, cab_h - 0.024), (cab_w / 4, cab_y - cab_d / 2 - 0.004, cab_z), mat=M["chiller_grey"], parent=root, bev=0.002)

    # Rotary master disconnect isolator handle (Padlockable red on yellow)
    front_y = cab_y - cab_d / 2 - 0.010
    cyl_axis("chiller_iso_yellow", 0.045, 0.003, (0.320, front_y, cab_z + 0.220), M["rotary_yellow"], root, axis="Y", verts=32)
    std.rbox("chiller_iso_lever", (0.016, 0.035, 0.075), (0.320, front_y - 0.018, cab_z + 0.235), mat=M["rotary_red"], parent=root, bev=0.002)

    # Emergency stop mushroom pushbutton
    cyl_axis("estop_base", 0.016, 0.006, (0.320, front_y, cab_z + 0.120), M["rotary_yellow"], root, axis="Y", verts=24)
    cyl_axis("estop_mushroom", 0.022, 0.014, (0.320, front_y - 0.008, cab_z + 0.120), M["rotary_red"], root, axis="Y", verts=24, bev=0.003)

    # Microprocessor Touchscreen Display Panel (Carrier Touch Pilot class)
    std.rbox("touch_bezel", (0.190, 0.008, 0.130), (0, front_y - 0.004, cab_z + 0.160), mat=M["frame_dark"], parent=root, bev=0.002)
    std.rbox("touch_screen", (0.160, 0.002, 0.100), (0, front_y - 0.008, cab_z + 0.160), mat=M["lcd_screen"], parent=root)
    # On-screen graphics
    text_curve("ui_txt_title", "AIR-COOLED CHILLER", 0.0055, (0, front_y - 0.010, cab_z + 0.195), M["lcd_ui"], root)
    text_curve("ui_txt_status", "RUNNING • 85 kW • 2 SCREW", 0.0045, (0, front_y - 0.010, cab_z + 0.180), M["run_green"], root)
    text_curve("ui_txt_temps", "CHW OUT: 7.0°C   IN: 12.0°C", 0.0050, (0, front_y - 0.010, cab_z + 0.160), M["lcd_ui"], root)
    text_curve("ui_txt_cop", "FULL LOAD COP: 3.12", 0.0042, (0, front_y - 0.010, cab_z + 0.140), M["lcd_ui"], root)

    # Pilot status lights
    cyl_axis("chiller_run_lamp", 0.009, 0.006, (-0.320, front_y, cab_z + 0.240), M["run_green"], root, axis="Y", verts=16)
    cyl_axis("chiller_alarm_lamp", 0.009, 0.006, (-0.320, front_y, cab_z + 0.200), M["alarm_amber"], root, axis="Y", verts=16)

    # Nameplate decal
    text_curve("chiller_brand", "COMMERCIAL AIR-COOLED CHILLER", 0.009, (0, front_y - 0.002, cab_z + 0.340), M["frame_dark"], root)
    text_curve("chiller_capacity", "100 kW COOLING • R-134a / R-513A", 0.0055, (0, front_y - 0.002, cab_z + 0.315), M["pipe_blue"], root)

    return root

def main():
    std.reset()
    r = build_chiller()
    roots = [r]

    print("Building chiller_air...")
    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    st = std.finish("chiller_air", roots, here=HERE,
                    proof_views=((-35, 18), (0, 6), (145, 18)),
                    res=720, samples=48, extra_dist=0.85)
    print("FINISHED chiller_air:", st)

if __name__ == "__main__":
    main()

