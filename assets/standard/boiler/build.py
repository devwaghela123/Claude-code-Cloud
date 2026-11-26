"""AVITOR Standard Kit: boiler (Tier 2 comparison kit, asset #17).
Commercial / hotel hot-water boiler with burner and flue (regular way centralized hot water).
Variants:
  - gas: Modulating gas burner with yellow gas train, regulator, and safety solenoid valves.
  - diesel: Light oil / diesel burner with fuel pump, twin braided hoses, and oil filter.

Real dimensions:
  - Thermax / Viessmann Vitoplex 100 / AO Smith commercial boiler: Ø720 x 1250 mm shell.
  - ASME Section IV (Heating Boilers) / EN 303.
  - Flue duct Ø250 mm stainless steel exhaust.

Origin: (0, 0, 0) at floor centre. Front burner faces -Y.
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
    m_boiler_blue = std._principled("boiler_jacket_blue", S("#0C4E9B"), rough=0.35, noise=0.06, bump=0.06)
    m_cast_dark = std._principled("boiler_cast_dark", S("#2B2D30"), rough=0.45, noise=0.08, bump=0.08)
    m_burner_alu = std._principled("burner_cast_alu", S("#9EA3A8"), rough=0.32, metal=0.85, noise=0.06)
    m_burner_red = std._principled("burner_cover_red", S("#C81820"), rough=0.32, noise=0.04)
    m_gas_yellow = std._principled("gas_pipe_yellow", S("#F2B800"), rough=0.35, noise=0.04)
    m_flue_ss = std._principled("flue_stainless", S("#D0D4D8"), rough=0.22, metal=1.0, noise=0.05)
    m_valve_red = std._principled("valve_handwheel_red", S("#C41E24"), rough=0.35)
    m_skid_steel = std._principled("skid_channel_steel", S("#36383B"), rough=0.42, metal=0.7)
    m_panel_grey = std._principled("control_panel_grey", S("#D6DAD8"), rough=0.36)
    m_alarm_red = std._principled("burner_alarm_red", S("#FF1A00"), rough=0.2, emis=S("#FF2A00"), emis_s=15.0)
    m_run_green = std._principled("burner_run_green", S("#00E676"), rough=0.2, emis=S("#00E676"), emis_s=15.0)
    m_filter_bowl = std._principled("oil_filter_bowl", S("#C0D0C8"), rough=0.1, trans=0.7, ior=1.49)
    m_braid = std._principled("oil_hose_braid", S("#B0B4B8"), rough=0.4, metal=0.9, noise=0.15)
    m_pipe_blue = std.M("label_blue")
    m_pipe_red = std.M("label_red")

    return dict(
        boiler_blue=m_boiler_blue, cast_dark=m_cast_dark,
        burner_alu=m_burner_alu, burner_red=m_burner_red, gas_yellow=m_gas_yellow,
        flue_ss=m_flue_ss, valve_red=m_valve_red, skid_steel=m_skid_steel,
        panel_grey=m_panel_grey, alarm_red=m_alarm_red, run_green=m_run_green,
        filter_bowl=m_filter_bowl, braid=m_braid,
        pipe_blue=m_pipe_blue, pipe_red=m_pipe_red,
        brass=std.M("brass"), chrome=std.M("chrome"), stainless=std.M("stainless"),
        galvanized=std.M("galvanized"), rubber=std.M("rubber"), black=std.M("black_plastic")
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

def build_boiler(variant, x_off, M):
    root = std.root(f"boiler__{variant}", (x_off, 0, 0))

    # Casing dimensions: Ø720 mm cylinder, 1.250 m length along Y
    R = 0.360
    L = 1.250
    Z_axis = 0.620  # Centre of cylinder above floor skid
    Y_c = 0.0

    # 1. Structural steel skid base (channel beams)
    skid_w, skid_l, skid_h = 0.760, 1.350, 0.090
    for sx in (-skid_w / 2 + 0.040, skid_w / 2 - 0.040):
        std.rbox(f"skid_beam_{sx}", (0.070, skid_l, skid_h), (sx, Y_c, skid_h / 2), mat=M["skid_steel"], parent=root, bev=0.002)
    # Cross tie beams & rubber vibration isolator footpads
    for sy in (-skid_l / 2 + 0.120, 0.0, skid_l / 2 - 0.120):
        std.rbox(f"skid_cross_{sy}", (skid_w - 0.080, 0.070, skid_h), (0, sy, skid_h / 2), mat=M["skid_steel"], parent=root, bev=0.002)
        for sx in (-skid_w / 2 + 0.040, skid_w / 2 - 0.040):
            cyl_axis(f"foot_pad_{sx}_{sy}", 0.045, 0.020, (sx, sy, 0.010), M["rubber"], root, axis="Z", verts=24)

    # 2. Boiler Vessel Shell (Horizontal cylinder)
    cyl_axis("boiler_shell", R, L - 0.080, (0, Y_c, Z_axis), M["boiler_blue"], root, axis="Y", verts=48, bev=0.006)
    # Front and rear heavy clamping end rings
    for ey in (-L / 2 + 0.040, L / 2 - 0.040):
        std.torus(f"shell_end_ring_{ey}", R, 0.018, (0, ey, Z_axis), mat=M["cast_dark"], parent=root, rot=(math.pi/2, 0, 0), major=48, minor=12)

    # Stainless steel insulation jacket tension banding straps with turnbuckles
    for by in (-L / 3, 0.0, L / 3):
        std.torus(f"jacket_band_{by}", R + 0.003, 0.004, (0, by, Z_axis), mat=M["stainless"], parent=root, rot=(math.pi/2, 0, 0), major=48, minor=8)
        std.rbox(f"band_turnbuckle_{by}", (0.024, 0.018, 0.032), (R + 0.004, by, Z_axis), mat=M["cast_dark"], parent=root, bev=0.002)

    # Industrial specification rating plate on side
    std.rbox("boiler_spec_plate", (0.002, 0.180, 0.120), (-R - 0.002, 0, Z_axis), mat=M["flue_ss"], parent=root, bev=0.001)
    text_curve("spec_txt_1", "HOT WATER BOILER 120 kW", 0.007, (-R - 0.004, 0, Z_axis + 0.035), M["cast_dark"], root, rot=(math.pi/2, 0, -math.pi/2))
    text_curve("spec_txt_2", "DESIGN PRESS: 6.0 BAR", 0.0055, (-R - 0.004, 0, Z_axis + 0.010), M["cast_dark"], root, rot=(math.pi/2, 0, -math.pi/2))
    text_curve("spec_txt_3", "MAX TEMP: 95°C • EN 303", 0.0055, (-R - 0.004, 0, Z_axis - 0.015), M["cast_dark"], root, rot=(math.pi/2, 0, -math.pi/2))

    # 3. Front Hinged Burner Door (Smokebox door)
    door_y = -L / 2 + 0.020
    cyl_axis("door_base", R - 0.010, 0.045, (0, door_y - 0.022, Z_axis), M["cast_dark"], root, axis="Y", verts=48, bev=0.008)
    # Heavy swing hinge on left (+X or -X)
    std.rbox("door_hinge", (0.050, 0.090, 0.260), (-R + 0.015, door_y - 0.025, Z_axis), mat=M["cast_dark"], parent=root, bev=0.003)
    # Door clamping dog-bolts around perimeter
    for k in range(6):
        ang = k * math.pi / 3 + math.pi / 6
        bx = (R - 0.035) * math.cos(ang)
        bz = Z_axis + (R - 0.035) * math.sin(ang)
        cyl_axis(f"door_bolt_{k}", 0.014, 0.035, (bx, door_y - 0.045, bz), M["stainless"], root, axis="Y", verts=6)

    # Burner Mounting Flange (Front centre)
    cyl_axis("burner_flange", 0.125, 0.025, (0, door_y - 0.055, Z_axis), M["cast_dark"], root, axis="Y", verts=32, bev=0.003)

    # ------------------------------------------------------------
    # 4. Burner Assembly (Variant Specific)
    # ------------------------------------------------------------
    burner_y = door_y - 0.070
    if variant == "gas":
        # Forced-draft Modulating Gas Burner (Riello RS class)
        # Main cast aluminium blower housing
        std.rbox("gas_burner_body", (0.240, 0.280, 0.260), (0, burner_y - 0.140, Z_axis - 0.040), mat=M["burner_alu"], parent=root, bev=0.008)
        # Combustion blast tube entering boiler
        cyl_axis("blast_tube", 0.085, 0.120, (0, burner_y - 0.010, Z_axis), M["stainless"], root, axis="Y", verts=32)
        # Top burner control box (red with reset lockout button)
        std.rbox("burner_ctrl_box", (0.160, 0.140, 0.090), (0, burner_y - 0.140, Z_axis + 0.120), mat=M["burner_red"], parent=root, bev=0.004)
        cyl_axis("reset_button", 0.012, 0.008, (0, burner_y - 0.215, Z_axis + 0.120), M["alarm_red"], root, axis="Y", verts=16)

        # Yellow Gas Train (entering from right +X)
        gt_x = 0.180
        gt_z = Z_axis - 0.040
        # Gas pipe from burner body towards right
        std.cyl("gt_pipe_horiz", 0.024, 0.180, (gt_x, burner_y - 0.140, gt_z), mat=M["gas_yellow"], parent=root, rot=(0, math.pi/2, 0))
        # Dual gas solenoid valve block
        std.rbox("gas_solenoid_valves", (0.110, 0.090, 0.150), (gt_x + 0.080, burner_y - 0.140, gt_z), mat=M["cast_dark"], parent=root, bev=0.003)
        # Gas pressure regulator
        cyl_axis("gas_regulator_dome", 0.065, 0.050, (gt_x + 0.170, burner_y - 0.140, gt_z + 0.040), M["burner_alu"], root, axis="Z", verts=32, bev=0.004)
        # Gas manual quarter-turn shut-off cock with yellow lever
        std.rbox("gas_shutoff_valve", (0.055, 0.055, 0.060), (gt_x + 0.240, burner_y - 0.140, gt_z), mat=M["gas_yellow"], parent=root, bev=0.002)
        std.rbox("gas_shutoff_handle", (0.012, 0.085, 0.005), (gt_x + 0.240, burner_y - 0.140 + 0.035, gt_z + 0.038), mat=M["gas_yellow"], parent=root, bev=0.001)
        # Gas pressure gauge
        cyl_axis("gas_gauge_case", 0.028, 0.018, (gt_x + 0.120, burner_y - 0.190, gt_z + 0.080), M["stainless"], root, axis="Y", verts=24)
        text_curve("txt_gas_label", "NATURAL GAS • 200 mbar", 0.0055, (gt_x + 0.100, burner_y - 0.210, gt_z - 0.060), M["gas_yellow"], root)

    else:
        # Light Oil / Diesel Burner
        std.rbox("oil_burner_body", (0.230, 0.260, 0.240), (0, burner_y - 0.130, Z_axis - 0.030), mat=M["burner_red"], parent=root, bev=0.008)
        cyl_axis("blast_tube_oil", 0.085, 0.120, (0, burner_y - 0.010, Z_axis), M["stainless"], root, axis="Y", verts=32)
        # High pressure oil pump
        cyl_axis("oil_pump", 0.038, 0.070, (0.135, burner_y - 0.130, Z_axis - 0.050), M["cast_dark"], root, axis="X", verts=24)
        # Twin flexible stainless fuel hoses to fuel line
        pts_oil1 = [(0.150, burner_y - 0.130, Z_axis - 0.040), (0.240, burner_y - 0.100, 0.150), (0.350, -0.200, 0.100)]
        pts_oil2 = [(0.150, burner_y - 0.130, Z_axis - 0.060), (0.240, burner_y - 0.080, 0.120), (0.350, -0.200, 0.080)]
        std.tube("oil_hose_supply", pts_oil1, 0.008, mat=M["braid"], parent=root, bend=0.04)
        std.tube("oil_hose_return", pts_oil2, 0.008, mat=M["braid"], parent=root, bend=0.04)
        # Inline transparent fuel filter
        cyl_axis("fuel_filter_head", 0.032, 0.024, (0.350, -0.200, 0.140), M["brass"], root, axis="Z", verts=24)
        cyl_axis("fuel_filter_bowl", 0.028, 0.065, (0.350, -0.200, 0.095), M["filter_bowl"], root, axis="Z", verts=24)
        text_curve("txt_oil_label", "DIESEL / LIGHT OIL", 0.0055, (0.250, burner_y - 0.210, Z_axis - 0.060), M["burner_red"], root)

    # 5. Top Hot Water Departure Header & Safety Valves
    top_y = -0.150
    top_z = Z_axis + R
    # 2-1/2" flanged hot water supply nozzle
    cyl_axis("hw_supply_nozzle", 0.038, 0.080, (0, top_y, top_z + 0.040), M["pipe_red"], root, axis="Z", verts=24)
    # Flange ring with 8 heavy hex bolts
    cyl_axis("hw_supply_flange", 0.075, 0.018, (0, top_y, top_z + 0.080), M["cast_dark"], root, axis="Z", verts=24, bev=0.002)
    for k in range(8):
        a = k * math.pi / 4; fx = 0.058 * math.cos(a); fy = top_y + 0.058 * math.sin(a)
        cyl_axis(f"hw_flange_bolt_{k}", 0.0055, 0.024, (fx, fy, top_z + 0.080), M["stainless"], root, axis="Z", verts=6)
    # Cast steel isolation gate valve with red handwheel
    std.rbox("hw_gate_valve_body", (0.095, 0.120, 0.140), (0, top_y, top_z + 0.160), mat=M["cast_dark"], parent=root, bev=0.004)
    cyl_axis("hw_valve_stem", 0.014, 0.090, (0, top_y, top_z + 0.250), M["stainless"], root, axis="Z", verts=16)
    # Red spoke handwheel with 4 spoke arms
    std.torus("hw_valve_handwheel", 0.085, 0.010, (0, top_y, top_z + 0.300), mat=M["valve_red"], parent=root, rot=(0, 0, 0), major=32, minor=8)
    for k in range(4):
        a = k * math.pi / 2
        std.rbox(f"handwheel_spoke_{k}", (0.080, 0.008, 0.008), (0, top_y, top_z + 0.300), mat=M["valve_red"], parent=root, rot=(0, 0, a), bev=0.001)
    # Port for hot water supply
    std.cyl("PORT_hw_supply_1", 0.035, 0.010, (0, top_y, top_z + 0.320), mat=M["brass"], parent=root, rot=(0, 0, 0))

    # ASME Safety Relief Valve on top (brass with downward blowdown pipe)
    srv_y = 0.150
    cyl_axis("srv_body", 0.030, 0.090, (-0.120, srv_y, top_z + 0.050), M["brass"], root, axis="Z", verts=24, bev=0.003)
    cyl_axis("srv_cap", 0.024, 0.045, (-0.120, srv_y, top_z + 0.115), M["brass"], root, axis="Z", verts=24)
    # Copper downward blowdown pipe
    pts_blowdown = [(-0.150, srv_y, top_z + 0.060), (-0.220, srv_y, top_z + 0.060), (-0.220, srv_y, 0.200)]
    std.tube("srv_blowdown_pipe", pts_blowdown, 0.014, mat=M["brass"], parent=root, bend=0.03)

    # Dial Temperature & Pressure Gauge
    cyl_axis("boiler_gauge_stem", 0.008, 0.040, (0.120, srv_y, top_z + 0.020), M["brass"], root, axis="Z", verts=16)
    cyl_axis("boiler_gauge_case", 0.045, 0.024, (0.120, srv_y - 0.012, top_z + 0.075), M["stainless"], root, axis="Y", verts=32, bev=0.003)
    cyl_axis("boiler_gauge_face", 0.040, 0.002, (0.120, srv_y - 0.025, top_z + 0.075), M["panel_grey"], root, axis="Y", verts=32)

    # 6. Rear Flue Gas Exhaust Duct (Ø250 mm stainless steel)
    flue_y = L / 2 - 0.180
    cyl_axis("flue_stub", 0.125, 0.140, (0, flue_y, top_z + 0.070), M["flue_ss"], root, axis="Z", verts=48, bev=0.004)
    # Flue connection flange
    cyl_axis("flue_flange", 0.155, 0.018, (0, flue_y, top_z + 0.140), M["flue_ss"], root, axis="Z", verts=48, bev=0.002)
    # Vertical stainless chimney riser
    cyl_axis("flue_chimney", 0.125, 0.450, (0, flue_y, top_z + 0.380), M["flue_ss"], root, axis="Z", verts=48, bev=0.004)
    # Emissions test port collar
    cyl_axis("flue_test_port", 0.018, 0.040, (0, flue_y - 0.130, top_z + 0.280), M["stainless"], root, axis="Y", verts=16)

    # 7. Rear Cold Water Return Header & Explosion Relief Door
    ret_y = L / 2 - 0.040
    ret_z = Z_axis - 0.120
    cyl_axis("ret_nozzle", 0.038, 0.090, (0, ret_y + 0.045, ret_z), M["pipe_blue"], root, axis="Y", verts=24)
    cyl_axis("ret_flange", 0.075, 0.018, (0, ret_y + 0.090, ret_z), M["cast_dark"], root, axis="Y", verts=24)
    for k in range(8):
        a = k * math.pi / 4; fx = 0.058 * math.cos(a); fz = ret_z + 0.058 * math.sin(a)
        cyl_axis(f"ret_flange_bolt_{k}", 0.0055, 0.024, (fx, ret_y + 0.090, fz), M["stainless"], root, axis="Y", verts=6)
    std.cyl("PORT_hw_return_1", 0.035, 0.010, (0, ret_y + 0.100, ret_z), mat=M["brass"], parent=root, rot=(math.pi/2, 0, 0))

    # Rear explosion relief door on back smokebox
    std.rbox("explosion_door", (0.160, 0.015, 0.160), (0, L / 2 - 0.010, Z_axis + 0.080), mat=M["cast_dark"], parent=root, bev=0.004)
    for k, bx in enumerate((-0.065, 0.065)):
        cyl_axis(f"explosion_bolt_{k}", 0.007, 0.018, (bx, L / 2 - 0.005, Z_axis + 0.080), M["stainless"], root, axis="Y", verts=6)

    # 8. Boiler Electrical Control Console (Mounted on side of boiler)
    panel_x = R + 0.010
    panel_y = -0.100
    std.rbox("boiler_ctrl_panel", (0.080, 0.320, 0.240), (panel_x + 0.040, panel_y, Z_axis + 0.060), mat=M["panel_grey"], parent=root, bev=0.003)
    # Digital temperature display
    std.rbox("ctrl_temp_disp", (0.002, 0.080, 0.036), (panel_x + 0.081, panel_y - 0.060, Z_axis + 0.110), mat=M["black"], parent=root)
    text_curve("ctrl_txt_temp", "82.5°C", 0.008, (panel_x + 0.082, panel_y - 0.060, Z_axis + 0.110), M["alarm_red"], root, rot=(0, -math.pi/2, 0))
    # Pilot run & alarm lamps
    cyl_axis("ctrl_run_lamp", 0.009, 0.006, (panel_x + 0.082, panel_y + 0.040, Z_axis + 0.120), M["run_green"], root, axis="X", verts=16)
    cyl_axis("ctrl_alarm_lamp", 0.009, 0.006, (panel_x + 0.082, panel_y + 0.080, Z_axis + 0.120), M["alarm_red"], root, axis="X", verts=16)
    # Master switch
    std.rbox("ctrl_pwr_switch", (0.008, 0.024, 0.036), (panel_x + 0.082, panel_y + 0.060, Z_axis + 0.040), mat=M["black"], parent=root, bev=0.001)

    # Nameplate decal
    text_curve("boiler_nameplate", "COMMERCIAL HOT WATER BOILER", 0.008, (0, -L / 2 + 0.005, Z_axis + R * 0.72), M["panel_grey"], root)
    text_curve("boiler_rating", f"CAPACITY 120 kW • {variant.upper()} FIRED", 0.005, (0, -L / 2 + 0.005, Z_axis + R * 0.60), M["gas_yellow" if variant == "gas" else "burner_red"], root)

    return root

def main():
    std.reset()
    M = mats()

    r_gas = build_boiler("gas", 0.0, M)
    r_diesel = build_boiler("diesel", 1.25, M)
    roots = [r_gas, r_diesel]

    print("Building boiler...")
    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    st = std.finish("boiler", roots, here=HERE,
                    proof_views=((-35, 16), (0, 6), (35, 24)),
                    res=720, samples=48, extra_dist=0.85)
    print("FINISHED boiler:", st)

if __name__ == "__main__":
    main()

