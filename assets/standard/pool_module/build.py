"""AVITOR Standard Kit: pool_module (HVAC & Water Treatment pack, asset #54).
Commercial pool heating & filtration plant module.

AVITOR Heat Pump Core Application:
  The AVITOR commercial central heat pump provides simultaneous guestroom cooling while recovering
  condensation heat to generate 45-55°C hot water. This thermal energy is delivered directly to the
  skid-mounted titanium plate heat exchanger (PHE), heating pool/spa water at system COP > 7.0!

Variants:
  - resort_lap_pool: Dual Ø800 mm wound fiberglass sand filters, twin commercial circulation pumps (duty/standby),
                     SWEP titanium brazed PHE, digital flow meter, Schedule 80 PVC flanged butterfly valves.
  - spa_hydrotherapy_plant: Compact skid with 3-vessel cartridge micro-filter bank, high-head jet boost pumps,
                            plate-and-frame titanium PHE, automated peristaltic chemical dosing station & sensor cell.
  - commercial_hotel_indoor: Large multi-cell deep-bed fiberglass filter with top dome manhole, VFD pump bank
                             with smart motor drives, heavy-duty Alfa Laval style plate-and-frame titanium PHE,
                             motorized 3-way modulating bypass valve.

Real dimensions:
  - resort_lap_pool: 2700 x 1200 x 1750 mm.
  - spa_hydrotherapy_plant: 2500 x 1100 x 1650 mm.
  - commercial_hotel_indoor: 2800 x 1250 x 1820 mm.
  - Standards: Pentair Commercial, Hayward Commercial, AstralPool, SWEP Titanium Brazed PHE, DIN 19643.

Origin: (0, 0, 0) at skid floor centre. Front faces -Y (pumps, valves, gauges face -Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=32, bev=0.002, seg=2, cap=True):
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
    m_galv = std.M("galvanized")
    m_stainless = std.M("stainless")
    m_chrome = std.M("chrome")
    m_brass = std.M("brass")
    m_pvc_sch80 = std._principled("pvc_sch80_dark", S("#2C3035"), rough=0.35, noise=0.04)
    m_fg_teal = std._principled("fiberglass_wound_teal", S("#166870"), rough=0.25, coat=0.6, noise=0.06)
    m_fg_blue = std._principled("fiberglass_wound_blue", S("#1B4570"), rough=0.25, coat=0.6, noise=0.06)
    m_titanium = std._principled("titanium_phe_plates", S("#989DA2"), rough=0.28, metal=0.95, noise=0.04)
    m_phe_frame_blue = std._principled("phe_frame_epoxy_blue", S("#103868"), rough=0.35, noise=0.05)
    m_pump_blue = std._principled("pump_volute_blue", S("#1E5088"), rough=0.38, noise=0.05)
    m_motor_black = std._principled("pump_tefc_motor", S("#1D1F21"), rough=0.45, noise=0.06)
    m_strainer_lid = std._principled("strainer_acrylic_lid", (0.9, 0.95, 1.0), rough=0.05, trans=0.92, ior=1.49)
    m_valve_yellow = std._principled("valve_handle_yellow", S("#D4A010"), rough=0.35, noise=0.03)
    m_avitor_hot = std._principled("avitor_phe_supply_hot", S("#C0281E"), rough=0.40, noise=0.04)
    m_avitor_ret = std._principled("avitor_phe_return", S("#D05020"), rough=0.40, noise=0.04)
    m_pool_water = std._principled("pool_water_pipe_blue", S("#2060B0"), rough=0.40, noise=0.04)
    m_gauge_dial = std._principled("pressure_gauge_dial", S("#ECEEEF"), rough=0.20, coat=0.8)
    m_gauge_needle = std._principled("pressure_gauge_needle", S("#C01010"), rough=0.30)
    m_screen_vfd = std._principled("screen_vfd_active", S("#061520"), rough=0.1, emis=S("#20B0FF"), emis_s=6.0)
    m_chem_box = std._principled("dosing_pump_box", S("#2870A0"), rough=0.35)
    m_tube_trans = std._principled("norprene_tube_trans", S("#E8E0D0"), rough=0.3, trans=0.65, ior=1.45)
    m_rubber_pad = std._principled("neoprene_vib_pad", S("#121213"), rough=0.8)

    return dict(
        galv=m_galv,
        stainless=m_stainless,
        chrome=m_chrome,
        brass=m_brass,
        pvc_sch80=m_pvc_sch80,
        fg_teal=m_fg_teal,
        fg_blue=m_fg_blue,
        titanium=m_titanium,
        phe_frame_blue=m_phe_frame_blue,
        pump_blue=m_pump_blue,
        motor_black=m_motor_black,
        strainer_lid=m_strainer_lid,
        valve_yellow=m_valve_yellow,
        avitor_hot=m_avitor_hot,
        avitor_ret=m_avitor_ret,
        pool_water=m_pool_water,
        gauge_dial=m_gauge_dial,
        gauge_needle=m_gauge_needle,
        screen_vfd=m_screen_vfd,
        chem_box=m_chem_box,
        tube_trans=m_tube_trans,
        rubber_pad=m_rubber_pad,
    )

def add_flange_pair(name, loc, axis, M, parent, r_pipe=0.045, r_flange=0.080, thick=0.016):
    cyl_axis(f"{name}_flange1", r_flange, thick, loc, mat=M["pvc_sch80"], parent=parent, axis=axis, verts=24)
    # Hex bolt ring
    for bi in range(4):
        ang = bi * (math.pi / 2.0) + math.pi / 4.0
        bx = (r_flange - 0.018) * math.cos(ang)
        by = (r_flange - 0.018) * math.sin(ang)
        if axis == "Z":
            cyl_axis(f"{name}_bolt_{bi}", 0.006, thick + 0.010, (loc[0] + bx, loc[1] + by, loc[2]), mat=M["galv"], parent=parent, axis="Z", verts=8)
        elif axis == "Y":
            cyl_axis(f"{name}_bolt_{bi}", 0.006, thick + 0.010, (loc[0] + bx, loc[1], loc[2] + by), mat=M["galv"], parent=parent, axis="Y", verts=8)
        elif axis == "X":
            cyl_axis(f"{name}_bolt_{bi}", 0.006, thick + 0.010, (loc[0], loc[1] + bx, loc[2] + by), mat=M["galv"], parent=parent, axis="X", verts=8)

def add_gauge(name, loc, M, parent, face_axis="Y"):
    cyl_axis(f"{name}_stem", 0.008, 0.040, (loc[0], loc[1], loc[2] - 0.020), mat=M["brass"], parent=parent, axis="Z", verts=12)
    cyl_axis(f"{name}_body", 0.035, 0.022, loc, mat=M["stainless"], parent=parent, axis=face_axis, verts=24)
    # Dial face
    dloc = (loc[0], loc[1] - 0.012, loc[2]) if face_axis == "Y" else (loc[0] - 0.012, loc[1], loc[2])
    cyl_axis(f"{name}_dial", 0.030, 0.002, dloc, mat=M["gauge_dial"], parent=parent, axis=face_axis, verts=24)
    # Red needle
    std.rbox(f"{name}_needle", (0.003, 0.002, 0.022), (dloc[0], dloc[1] - 0.002, dloc[2] + 0.005), mat=M["gauge_needle"], parent=parent, rot=(0, 0, math.radians(30)))

def add_commercial_pump(name, loc, M, parent):
    """Heavy commercial centrifugal pump with TEFC finned motor & clear strainer pot."""
    # Rubber anti-vibration mounting pads
    std.rbox(f"{name}_vib_pad", (0.340, 0.620, 0.025), (loc[0], loc[1], loc[2] + 0.012), mat=M["rubber_pad"], parent=parent)
    # Cast iron / bronze baseplate
    std.rbox(f"{name}_baseplate", (0.300, 0.580, 0.040), (loc[0], loc[1], loc[2] + 0.045), mat=M["galv"], parent=parent, bev=0.004)

    # Pre-filter Strainer Pot (at front -Y)
    cyl_axis(f"{name}_strainer_body", 0.120, 0.320, (loc[0], loc[1] - 0.160, loc[2] + 0.220), mat=M["pump_blue"], parent=parent, axis="Z", verts=32, bev=0.006)
    # Clear inspection lid with handwheel clamp
    cyl_axis(f"{name}_strainer_lid", 0.130, 0.025, (loc[0], loc[1] - 0.160, loc[2] + 0.390), mat=M["strainer_lid"], parent=parent, axis="Z", verts=32)
    std.rbox(f"{name}_lid_clamp_cross", (0.160, 0.030, 0.025), (loc[0], loc[1] - 0.160, loc[2] + 0.410), mat=M["brass"], parent=parent, bev=0.003)
    std.rbox(f"{name}_lid_clamp_cross2", (0.030, 0.160, 0.025), (loc[0], loc[1] - 0.160, loc[2] + 0.410), mat=M["brass"], parent=parent, bev=0.003)

    # Pump Volute Casing (Central spiral chamber)
    cyl_axis(f"{name}_volute", 0.135, 0.120, (loc[0], loc[1], loc[2] + 0.220), mat=M["pump_blue"], parent=parent, axis="Y", verts=32, bev=0.008)
    # Top Discharge Port
    cyl_axis(f"{name}_discharge_spigot", 0.050, 0.080, (loc[0], loc[1], loc[2] + 0.320), mat=M["pump_blue"], parent=parent, axis="Z", verts=20)
    add_flange_pair(f"{name}_disch", (loc[0], loc[1], loc[2] + 0.360), "Z", M, parent, r_pipe=0.045, r_flange=0.080)

    # TEFC Electric Motor (at rear +Y)
    cyl_axis(f"{name}_motor_body", 0.110, 0.280, (loc[0], loc[1] + 0.200, loc[2] + 0.220), mat=M["motor_black"], parent=parent, axis="Y", verts=28, bev=0.005)
    # Cooling Fan Shroud at back of motor
    cyl_axis(f"{name}_fan_cowl", 0.115, 0.060, (loc[0], loc[1] + 0.360, loc[2] + 0.220), mat=M["motor_black"], parent=parent, axis="Y", verts=24)
    # Terminal Junction Box on top of motor
    std.rbox(f"{name}_junction_box", (0.090, 0.110, 0.070), (loc[0], loc[1] + 0.180, loc[2] + 0.365), mat=M["motor_black"], parent=parent, bev=0.003)

# ---------------------------------------------------------------- Variant 1: Resort Lap Pool
def build_resort_lap_pool(x_off, M):
    root = std.root("pool_module__resort_lap_pool", loc=(x_off, 0, 0))

    # 1. Structural Channel Steel Skid Base (2700 x 1200 x 100 mm, Z = 0.0 to 0.100 m)
    # Outer rectangular frame
    std.rbox("skid_long_beam_front", (2.700, 0.080, 0.100), (0, -0.560, 0.050), mat=M["galv"], parent=root, bev=0.004)
    std.rbox("skid_long_beam_rear",  (2.700, 0.080, 0.100), (0,  0.560, 0.050), mat=M["galv"], parent=root, bev=0.004)
    for bx in (-1.310, -0.450, 0.450, 1.310):
        std.rbox(f"skid_cross_beam_{bx}", (0.080, 1.040, 0.100), (bx, 0, 0.050), mat=M["galv"], parent=root, bev=0.004)
    # Chequered steel floor plates on skid walk areas
    std.rbox("skid_tread_plate", (2.660, 1.160, 0.008), (0, 0, 0.104), mat=M["galv"], parent=root)

    # 2. Dual Ø800 mm Commercial Wound Fiberglass Sand Filters (Left half: X = -0.850 m and X = 0.000 m)
    for fi, fx in enumerate((-0.850, -0.050)):
        # Cylindrical filter tank body (Ø800 mm x 850 mm tall, total height 1420 mm with dome & base)
        cyl_axis(f"sand_filter_tank_{fi}", 0.400, 0.850, (fx, 0.120, 0.750), mat=M["fg_teal"], parent=root, axis="Z", verts=44, bev=0.040)
        # Top dome cap
        cyl_axis(f"sand_filter_top_dome_{fi}", 0.360, 0.140, (fx, 0.120, 1.200), mat=M["fg_teal"], parent=root, axis="Z", verts=36, bev=0.030)
        # Top manual air bleed & pressure relief valve
        cyl_axis(f"sand_filter_air_bleed_{fi}", 0.016, 0.050, (fx, 0.120, 1.320), mat=M["brass"], parent=root, axis="Z", verts=12)
        # Pressure gauge on filter top
        add_gauge(f"filter_gauge_{fi}", (fx, 0.120 - 0.200, 1.280), M, root, face_axis="Y")
        # Bottom skirt base ring
        cyl_axis(f"sand_filter_base_{fi}", 0.380, 0.160, (fx, 0.120, 0.200), mat=M["pvc_sch80"], parent=root, axis="Z", verts=36, bev=0.008)

        # Side-Mounted Heavy Multiport Valve (Backwash, Rinse, Waste, Recirculate, Filter)
        std.rbox(f"multiport_valve_body_{fi}", (0.160, 0.140, 0.180), (fx, -0.320, 0.750), mat=M["pvc_sch80"], parent=root, bev=0.006)
        cyl_axis(f"multiport_dial_{fi}", 0.065, 0.040, (fx, -0.400, 0.750), mat=M["pvc_sch80"], parent=root, axis="Y", verts=24)
        # Selector handle lever
        std.rbox(f"multiport_handle_{fi}", (0.024, 0.140, 0.030), (fx, -0.440, 0.750), mat=M["valve_yellow"], parent=root, bev=0.003)
        # Clear sight glass tube for backwash water clarity monitoring
        cyl_axis(f"backwash_sight_glass_{fi}", 0.024, 0.080, (fx + 0.100, -0.360, 0.750), mat=M["strainer_lid"], parent=root, axis="Z", verts=16)

    # Interconnecting Header Pipe linking dual filters (Schedule 80 PVC, Ø90 mm)
    cyl_axis("filter_manifold_pipe", 0.045, 0.900, (-0.450, -0.220, 0.680), mat=M["pvc_sch80"], parent=root, axis="X", verts=20)
    add_flange_pair("flange_filter_link1", (-0.850, -0.220, 0.680), "X", M, parent=root)
    add_flange_pair("flange_filter_link2", (-0.050, -0.220, 0.680), "X", M, parent=root)

    # 3. Twin Commercial Circulation Pumps (Duty / Standby Configuration, front row X = -0.800 and X = -0.150)
    add_commercial_pump("pump_duty", (-0.780, -0.220, 0.104), M, root)
    add_commercial_pump("pump_standby", (-0.120, -0.220, 0.104), M, root)

    # 4. AVITOR Titanium Brazed Plate Heat Exchanger (SWEP / Alfa Laval Marine Grade Titanium)
    # Located on right side of skid (X = 0.850 m, Z = 0.550 m)
    # Heavy mounting pedestal
    std.rbox("phe_stand_pedestal", (0.280, 0.400, 0.400), (0.850, 0.000, 0.300), mat=M["galv"], parent=root, bev=0.004)
    # Titanium Plate Pack (SWEP Brazed titanium plates, 120-plate cluster)
    std.rbox("titanium_plate_pack", (0.220, 0.360, 0.540), (0.850, 0.000, 0.770), mat=M["titanium"], parent=root, bev=0.006)
    # Heavy Blue Epoxy End Cover Plates
    std.rbox("phe_front_cover", (0.240, 0.030, 0.560), (0.850, -0.190, 0.770), mat=M["phe_frame_blue"], parent=root, bev=0.004)
    std.rbox("phe_rear_cover",  (0.240, 0.030, 0.560), (0.850,  0.190, 0.770), mat=M["phe_frame_blue"], parent=root, bev=0.004)
    # Tie rods with hex tension nuts
    for rz in (0.550, 0.990):
        for rx in (0.750, 0.950):
            cyl_axis(f"phe_tie_rod_{rx}_{rz}", 0.010, 0.440, (rx, 0, rz), mat=M["stainless"], parent=root, axis="Y", verts=12)

    # 5. AVITOR Heat Pump Water Loop Connections (Red Insulated 55°C Supply & Orange Return)
    # Primary Hot Water Inlet from AVITOR Commercial Heat Pump (Top front port of PHE)
    cyl_axis("avitor_inlet_spigot", 0.032, 0.120, (0.780, -0.240, 0.940), mat=M["avitor_hot"], parent=root, axis="Y", verts=20)
    add_flange_pair("avitor_inlet_flange", (0.780, -0.280, 0.940), "Y", M, parent=root, r_pipe=0.032, r_flange=0.065)
    std.rbox("avitor_feed_label", (0.140, 0.005, 0.040), (0.780, -0.285, 0.990), mat=M["avitor_hot"], parent=root)
    # Hot Water Return to AVITOR Heat Pump (Bottom front port)
    cyl_axis("avitor_return_spigot", 0.032, 0.120, (0.780, -0.240, 0.600), mat=M["avitor_ret"], parent=root, axis="Y", verts=20)
    add_flange_pair("avitor_return_flange", (0.780, -0.280, 0.600), "Y", M, parent=root, r_pipe=0.032, r_flange=0.065)

    # 6. Secondary Heated Pool Water Loop (Blue Schedule 80 PVC, DN80 flanged)
    # Pool water into PHE (bottom rear port)
    cyl_axis("pool_pvc_into_phe", 0.045, 0.140, (0.920, 0.240, 0.600), mat=M["pvc_sch80"], parent=root, axis="Y", verts=20)
    # Heated pool water leaving PHE to pool returns (top rear port)
    cyl_axis("pool_pvc_out_phe", 0.045, 0.140, (0.920, 0.240, 0.940), mat=M["pool_water"], parent=root, axis="Y", verts=20)

    # 7. Digital Ultrasonic Flow Meter (Mounted in return line)
    std.rbox("flow_meter_pipe_spool", (0.240, 0.090, 0.090), (0.850, 0.360, 0.940), mat=M["pvc_sch80"], parent=root, bev=0.004)
    std.rbox("flow_meter_transmitter", (0.120, 0.100, 0.150), (0.850, 0.360, 1.080), mat=M["phe_frame_blue"], parent=root, bev=0.004)
    std.rbox("flow_meter_lcd_screen", (0.080, 0.005, 0.050), (0.850, 0.305, 1.100), mat=M["screen_vfd"], parent=root)

    # 8. Main Schedule 80 PVC Butterfly Isolation Valves with Gear Handwheels
    for vi, (vx, vy, vz) in enumerate([(0.600, -0.220, 0.680), (1.100, 0.240, 0.940)]):
        add_flange_pair(f"bfly_flange_{vi}", (vx, vy, vz), "X" if vi == 0 else "Y", M, parent=root)
        std.rbox(f"bfly_gearbox_{vi}", (0.080, 0.080, 0.090), (vx, vy, vz + 0.100), mat=M["pvc_sch80"], parent=root, bev=0.003)
        # Bright yellow handwheel
        cyl_axis(f"bfly_handwheel_{vi}", 0.065, 0.015, (vx, vy - 0.050, vz + 0.100), mat=M["valve_yellow"], parent=root, axis="Y", verts=24)

    # Electrical Control Panel for Skid
    std.rbox("skid_control_panel", (0.420, 0.180, 0.550), (1.200, -0.320, 0.900), mat=M["galv"], parent=root, bev=0.005)
    std.rbox("panel_door_bezel", (0.380, 0.010, 0.500), (1.200, -0.415, 0.900), mat=M["phe_frame_blue"], parent=root, bev=0.003)
    cyl_axis("panel_main_disconnect", 0.024, 0.025, (1.200, -0.425, 0.980), mat=M["valve_yellow"], parent=root, axis="Y", verts=16)
    cyl_axis("panel_pilot_run", 0.010, 0.012, (1.120, -0.425, 0.820), mat=M["screen_vfd"], parent=root, axis="Y", verts=12)
    cyl_axis("panel_pilot_avitor", 0.010, 0.012, (1.180, -0.425, 0.820), mat=M["avitor_hot"], parent=root, axis="Y", verts=12)

    # Connection Ports
    p_in = bpy.data.objects.new("PORT_avitor_hot_water_supply", None)
    p_in.empty_display_type = "PLAIN_AXES"; p_in.location = (0.780, -0.320, 0.940)
    std._link(p_in, root)

    p_out = bpy.data.objects.new("PORT_avitor_hot_water_return", None)
    p_out.empty_display_type = "PLAIN_AXES"; p_out.location = (0.780, -0.320, 0.600)
    std._link(p_out, root)

    p_pool_ret = bpy.data.objects.new("PORT_pool_water_return_to_pool", None)
    p_pool_ret.empty_display_type = "PLAIN_AXES"; p_pool_ret.location = (1.200, 0.240, 0.940)
    std._link(p_pool_ret, root)

    return root

# ---------------------------------------------------------------- Variant 2: Spa Hydrotherapy Plant
def build_spa_hydrotherapy(x_off, M):
    root = std.root("pool_module__spa_hydrotherapy_plant", loc=(x_off, 0, 0))

    # 1. Compact Heavy Steel Skid Frame (2500 x 1100 x 90 mm)
    std.rbox("spa_skid_front", (2.500, 0.080, 0.090), (0, -0.510, 0.045), mat=M["galv"], parent=root, bev=0.004)
    std.rbox("spa_skid_rear",  (2.500, 0.080, 0.090), (0,  0.510, 0.045), mat=M["galv"], parent=root, bev=0.004)
    for bx in (-1.210, -0.400, 0.400, 1.210):
        std.rbox(f"spa_cross_{bx}", (0.080, 0.940, 0.090), (bx, 0, 0.045), mat=M["galv"], parent=root, bev=0.004)
    std.rbox("spa_deck_plate", (2.460, 1.060, 0.008), (0, 0, 0.094), mat=M["galv"], parent=root)

    # 2. Multi-Cartridge High-Capacity Micro-Filter Canister Bank (Left cluster: 3 Stainless Filter Vessels)
    for ci, (cx, cy) in enumerate([(-0.880, 0.160), (-0.560, 0.160), (-0.720, -0.160)]):
        # Polished 316 Stainless Filter Housing (Ø280 mm x 900 mm tall)
        cyl_axis(f"cartridge_vessel_{ci}", 0.140, 0.850, (cx, cy, 0.650), mat=M["stainless"], parent=root, axis="Z", verts=32, bev=0.020)
        # Heavy V-Band Clamp Ring on Lid
        cyl_axis(f"v_band_clamp_{ci}", 0.148, 0.035, (cx, cy, 1.050), mat=M["galv"], parent=root, axis="Z", verts=32, bev=0.003)
        # Dome Top with Bleeder & Dial Gauge
        cyl_axis(f"cartridge_dome_{ci}", 0.135, 0.080, (cx, cy, 1.100), mat=M["stainless"], parent=root, axis="Z", verts=24, bev=0.015)
        add_gauge(f"cartridge_gauge_{ci}", (cx, cy - 0.100, 1.140), M, root, face_axis="Y")
        # Base support tripod legs
        for li in range(3):
            lang = li * (2.0 * math.pi / 3.0)
            lx = cx + 0.120 * math.cos(lang)
            ly = cy + 0.120 * math.sin(lang)
            cyl_axis(f"cartridge_leg_{ci}_{li}", 0.016, 0.220, (lx, ly, 0.200), mat=M["stainless"], parent=root, axis="Z", verts=12)

    # Interconnecting Stainless Manifold Header
    cyl_axis("cartridge_header_pipe", 0.038, 0.600, (-0.720, 0.000, 0.320), mat=M["stainless"], parent=root, axis="Y", verts=20)

    # 3. High-Head Hydrotherapy Jet Booster Pump Array (Centre: 2 High-Head Jet Pumps + 1 Filtration Pump)
    for pi, px in enumerate((0.000, 0.450)):
        # High-Head Jet Pump (3.0 HP High-Volume Cast Impeller)
        add_commercial_pump(f"jet_pump_{pi}", (px, -0.120, 0.094), M, root)

    # 4. Gasketed Plate-and-Frame Titanium Heat Exchanger (Right rear: X = 0.950 m, Y = 0.150 m)
    std.rbox("pf_frame_column", (0.050, 0.050, 0.900), (0.950, 0.420, 0.550), mat=M["phe_frame_blue"], parent=root, bev=0.004)
    std.rbox("pf_fixed_head",   (0.260, 0.040, 0.700), (0.950, -0.120, 0.600), mat=M["phe_frame_blue"], parent=root, bev=0.006)
    std.rbox("pf_moveable_head",(0.260, 0.040, 0.700), (0.950,  0.220, 0.600), mat=M["phe_frame_blue"], parent=root, bev=0.006)
    # Titanium Gasketed Plate Pack (Thin corrugations)
    std.rbox("pf_titanium_plates", (0.230, 0.300, 0.640), (0.950, 0.050, 0.600), mat=M["titanium"], parent=root, bev=0.004)
    # 4 Heavy Threaded Tie Bolts with Brass Compression Nuts
    for bz in (0.350, 0.850):
        for bx in (0.850, 1.050):
            cyl_axis(f"pf_tie_bolt_{bx}_{bz}", 0.012, 0.440, (bx, 0.050, bz), mat=M["galv"], parent=root, axis="Y", verts=12)
            cyl_axis(f"pf_tie_nut_{bx}_{bz}", 0.020, 0.024, (bx, -0.130, bz), mat=M["brass"], parent=root, axis="Y", verts=6)

    # AVITOR Red/Orange Connections to Fixed Head
    cyl_axis("pf_avitor_in",  0.028, 0.120, (0.880, -0.180, 0.780), mat=M["avitor_hot"], parent=root, axis="Y", verts=16)
    cyl_axis("pf_avitor_out", 0.028, 0.120, (0.880, -0.180, 0.420), mat=M["avitor_ret"], parent=root, axis="Y", verts=16)

    # 5. Automated Chemical Dosing Station Panel (Right front: X = 0.950 m, Y = -0.350 m)
    # Mounting Backboard
    std.rbox("chem_panel_backboard", (0.450, 0.020, 0.650), (0.950, -0.420, 0.850), mat=M["pvc_sch80"], parent=root, bev=0.005)
    # Twin Peristaltic Dosing Pumps (pH Decreaser & Sodium Hypochlorite)
    for di, dx in enumerate((0.850, 1.050)):
        std.rbox(f"peristaltic_pump_{di}", (0.120, 0.100, 0.160), (dx, -0.460, 0.980), mat=M["chem_box"], parent=root, bev=0.004)
        cyl_axis(f"peristaltic_rotor_{di}", 0.035, 0.020, (dx, -0.520, 0.980), mat=M["strainer_lid"], parent=root, axis="Y", verts=20)
        # Translucent dosing chemical tubing loop
        std.torus(f"tube_loop_{di}", 0.038, 0.005, (dx, -0.518, 0.980), mat=M["tube_trans"], parent=root, rot=(math.pi/2, 0, 0), major=20, minor=8)
    # Inline Flow-Cell Sensor Manifold with pH & ORP Glass Electrodes
    std.rbox("sensor_flow_cell", (0.180, 0.040, 0.100), (0.950, -0.440, 0.650), mat=M["strainer_lid"], parent=root, bev=0.004)
    cyl_axis("ph_electrode", 0.010, 0.080, (0.900, -0.440, 0.700), mat=M["brass"], parent=root, axis="Z", verts=12)
    cyl_axis("orp_electrode", 0.010, 0.080, (1.000, -0.440, 0.700), mat=M["chrome"], parent=root, axis="Z", verts=12)

    # Ports
    p_in = bpy.data.objects.new("PORT_avitor_hot_water_supply", None)
    p_in.empty_display_type = "PLAIN_AXES"; p_in.location = (0.880, -0.240, 0.780)
    std._link(p_in, root)

    p_out = bpy.data.objects.new("PORT_avitor_hot_water_return", None)
    p_out.empty_display_type = "PLAIN_AXES"; p_out.location = (0.880, -0.240, 0.420)
    std._link(p_out, root)

    return root

# ---------------------------------------------------------------- Variant 3: Commercial Hotel Indoor
def build_commercial_hotel_indoor(x_off, M):
    root = std.root("pool_module__commercial_hotel_indoor", loc=(x_off, 0, 0))

    # 1. Structural Steel Skid Frame (2800 x 1250 x 110 mm)
    std.rbox("indoor_skid_front", (2.800, 0.090, 0.110), (0, -0.580, 0.055), mat=M["galv"], parent=root, bev=0.005)
    std.rbox("indoor_skid_rear",  (2.800, 0.090, 0.110), (0,  0.580, 0.055), mat=M["galv"], parent=root, bev=0.005)
    for bx in (-1.350, -0.450, 0.450, 1.350):
        std.rbox(f"indoor_cross_{bx}", (0.090, 1.070, 0.110), (bx, 0, 0.055), mat=M["galv"], parent=root, bev=0.005)
    std.rbox("indoor_deck_tread", (2.760, 1.210, 0.008), (0, 0, 0.114), mat=M["galv"], parent=root)

    # 2. Large Deep-Bed Multi-Cell Fiberglass Filter (Left half: Ø1000 mm x 1500 mm tall)
    # Deep-bed blue wound vessel (X = -0.750 m, Y = 0.100 m)
    cyl_axis("deep_bed_tank", 0.500, 1.050, (-0.750, 0.100, 0.820), mat=M["fg_blue"], parent=root, axis="Z", verts=48, bev=0.060)
    # Heavy base plinth ring
    cyl_axis("deep_bed_base", 0.480, 0.180, (-0.750, 0.100, 0.200), mat=M["pvc_sch80"], parent=root, axis="Z", verts=36, bev=0.010)
    # Top Domed Inspection Manhole (Ø400 mm opening with bolted ring flange)
    cyl_axis("manhole_dome", 0.250, 0.120, (-0.750, 0.100, 1.400), mat=M["fg_blue"], parent=root, axis="Z", verts=32, bev=0.030)
    cyl_axis("manhole_clamp_flange", 0.270, 0.035, (-0.750, 0.100, 1.460), mat=M["galv"], parent=root, axis="Z", verts=32, bev=0.004)
    # High-pressure dial gauge on dome
    add_gauge("deep_bed_gauge", (-0.750, -0.120, 1.460), M, root, face_axis="Y")
    # Vertical Glass Sight Column for bed expansion / fluidization check
    cyl_axis("bed_sight_column", 0.022, 0.600, (-0.230, 0.100, 0.820), mat=M["strainer_lid"], parent=root, axis="Z", verts=16)

    # Automated Pneumatic Actuation Valve Battery (5 Butterfly valves on front face of filter)
    for ai, az in enumerate((0.500, 0.820, 1.140)):
        add_flange_pair(f"pneu_valve_flange_{ai}", (-0.750, -0.450, az), "Y", M, parent=root, r_pipe=0.045, r_flange=0.080)
        # Pneumatic quarter-turn actuator cylinder (aluminium housing)
        cyl_axis(f"pneumatic_actuator_{ai}", 0.045, 0.140, (-0.750, -0.450, az + 0.100), mat=M["chrome"], parent=root, axis="X", verts=20, bev=0.003)

    # 3. Variable Frequency Drive (VFD) Smart Pump Bank (Centre: 2 High-Flow Commercial Pumps with Inverters)
    for pi, px in enumerate((0.050, 0.650)):
        add_commercial_pump(f"vfd_pump_{pi}", (px, -0.220, 0.114), M, root)
        # Smart VFD Inverter Drive Pod mounted directly over motor
        std.rbox(f"vfd_inverter_drive_{pi}", (0.160, 0.220, 0.180), (px, 0.000, 0.520), mat=M["phe_frame_blue"], parent=root, bev=0.005)
        # VFD Display & Keypad
        std.rbox(f"vfd_screen_{pi}", (0.100, 0.005, 0.060), (px, -0.112, 0.530), mat=M["screen_vfd"], parent=root)
        cyl_axis(f"vfd_keypad_dial_{pi}", 0.016, 0.010, (px, -0.112, 0.470), mat=M["chrome"], parent=root, axis="Y", verts=16)

    # 4. Large Heavy-Duty Plate-and-Frame Titanium Heat Exchanger (Right side: X = 1.150 m)
    std.rbox("indoor_phe_head_fixed", (0.320, 0.050, 0.850), (1.150, -0.160, 0.660), mat=M["phe_frame_blue"], parent=root, bev=0.008)
    std.rbox("indoor_phe_head_move",  (0.320, 0.050, 0.850), (1.150,  0.220, 0.660), mat=M["phe_frame_blue"], parent=root, bev=0.008)
    std.rbox("indoor_phe_plates",     (0.280, 0.330, 0.780), (1.150,  0.030, 0.660), mat=M["titanium"], parent=root, bev=0.005)
    # Heavy top carry bar & bottom guide bar
    std.rbox("indoor_phe_top_bar", (0.040, 0.520, 0.040), (1.150, 0.030, 1.110), mat=M["galv"], parent=root, bev=0.002)
    std.rbox("indoor_phe_bot_bar", (0.040, 0.520, 0.040), (1.150, 0.030, 0.210), mat=M["galv"], parent=root, bev=0.002)
    # 4 Heavy Clamping Studs
    for rz in (0.380, 0.940):
        for rx in (1.020, 1.280):
            cyl_axis(f"indoor_stud_{rx}_{rz}", 0.014, 0.480, (rx, 0.030, rz), mat=M["galv"], parent=root, axis="Y", verts=12)

    # 5. AVITOR Heat Pump Integration: 3-Way Motorized Modulating Bypass Loop
    # AVITOR Primary Supply (Red DN65) & Return (Orange DN65)
    cyl_axis("indoor_avitor_sup", 0.038, 0.160, (1.060, -0.240, 0.920), mat=M["avitor_hot"], parent=root, axis="Y", verts=20)
    cyl_axis("indoor_avitor_ret", 0.038, 0.160, (1.060, -0.240, 0.400), mat=M["avitor_ret"], parent=root, axis="Y", verts=20)
    # 3-Way Motorized Modulating Control Valve (Belimo Actuator)
    std.rbox("modulating_valve_body", (0.120, 0.120, 0.140), (1.060, -0.360, 0.920), mat=M["brass"], parent=root, bev=0.004)
    std.rbox("belimo_actuator_box",   (0.110, 0.110, 0.140), (1.060, -0.360, 1.060), mat=M["valve_yellow"], parent=root, bev=0.004)
    # Temperature Sensor Well with Digital Gauge
    add_gauge("avitor_loop_gauge", (1.060, -0.440, 0.920), M, root, face_axis="Y")

    # Ports
    p_in = bpy.data.objects.new("PORT_avitor_hot_water_supply", None)
    p_in.empty_display_type = "PLAIN_AXES"; p_in.location = (1.060, -0.320, 0.920)
    std._link(p_in, root)

    p_out = bpy.data.objects.new("PORT_avitor_hot_water_return", None)
    p_out.empty_display_type = "PLAIN_AXES"; p_out.location = (1.060, -0.320, 0.400)
    std._link(p_out, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building pool_module (3 variants)...")
    r_lap    = build_resort_lap_pool(0.0, M)
    r_spa    = build_spa_hydrotherapy(3.2, M)
    r_indoor = build_commercial_hotel_indoor(6.4, M)
    roots = [r_lap, r_spa, r_indoor]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total pool_module tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("pool_module", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED pool_module: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
