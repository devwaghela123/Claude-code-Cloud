"""AVITOR Standard Kit: wash_bay (Tier 4 / Film 04: Factory Pack, asset #62).
Industrial plant washdown stations, trench grating modules, and effluent oil/water separator sumps.

Variants:
  - retractable_hose_reel_wall: Heavy spring-driven auto-retract 304 stainless hose reel (Ø480 mm) with 20 m of 3/4"
                                blue food-grade washdown hose, heavy brass trigger spray gun with rubber bumper grip,
                                wall mount bracket, and adjacent wall-mounted chemical foam inductor with dual 25L jugs.
  - stainless_trench_grating_bay: 3.0 x 2.2 m plant washdown floor module with heavy anti-slip serrated 304 stainless
                                  bar grating trench drain, removable sediment basket, safety yellow perimeter barrier
                                  bollards, and wall-mounted brass water/steam mixer valve station with dial thermometers.
  - oil_water_separator_sump: Industrial effluent pretreatment sump unit with heavy cast iron chequerplate access covers,
                              sediment chamber, coalescing plate pack, oil collection drum, submersible sump pump, and
                              control stanchion with high-level alarm strobe.

Real dimensions:
  - retractable_hose_reel_wall: ~1800 x 650 x 2100 mm (reel drum Ø480 mm).
  - stainless_trench_grating_bay: ~3000 x 2200 x 1800 mm (trench width 300 mm, bollard height 1000 mm).
  - oil_water_separator_sump: ~2800 x 1400 x 1650 mm.
  - OSHA 1910 / USDA Food Safety / EN 1717 Backflow Prevention / Highland Tank / Coxreels / Hannay standards.

Origin: (0, 0, 0) at floor level against back wall / pad center. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=28, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    # Washdown Equipment Finishes
    m_hose_blue = std._principled("hose_foodgrade_washdown_blue", S("#1565C0"), rough=0.35, noise=0.03)
    m_brass_nozzle = std._principled("brass_washdown_nozzle", S("#D0A84D"), rough=0.22, metal=1.0, noise=0.02)
    m_rubber_grip = std._principled("rubber_nozzle_bumper", S("#161718"), rough=0.60)
    m_ss_reel = std._principled("stainless_hose_reel_drum", S("#D2D6DA"), rough=0.20, metal=1.0, noise=0.03)

    # Chemicals & Plastics
    m_hdpe_blue = std._principled("plastic_hdpe_detergent_blue", S("#0288D1"), rough=0.30)
    m_hdpe_white = std._principled("plastic_hdpe_translucent_white", (0.90, 0.92, 0.92), rough=0.25, trans=0.65)
    m_tubing_clear = std._principled("tubing_pvc_clear", (0.92, 0.95, 0.95), rough=0.10, trans=0.85, ior=1.52)

    # Floor & Concrete
    m_concrete_pad = std._principled("concrete_washpad_epoxy", S("#6E7378"), rough=0.55, noise=0.08)
    m_wall_tile = std._principled("sanitary_wall_tile_white", S("#E8EBEF"), rough=0.20, coat=0.6, noise=0.02)
    m_grating_ss = std._principled("stainless_bar_grating", S("#BAC0C6"), rough=0.28, metal=0.98, noise=0.03)
    m_bollard_yellow = std._principled("safety_yellow_bollard", S("#F2B400"), rough=0.35, noise=0.03)

    # Sump & Industrial
    m_cast_iron = std._principled("cast_iron_chequerplate", S("#303337"), rough=0.60, metal=0.8, noise=0.08, bump=0.04)
    m_oil_drum_blue = std._principled("steel_drum_oil_blue", S("#154378"), rough=0.35, noise=0.04)
    m_strobe_red = std._principled("alarm_strobe_red", (1.0, 0.1, 0.1), rough=0.1, emis=(1.0, 0.1, 0.1), emis_s=18.0)
    m_dial_white = std._principled("dial_face_white", S("#F0F2F4"), rough=0.20)

    return dict(
        hose_blue=m_hose_blue,
        brass_nozzle=m_brass_nozzle,
        rubber_grip=m_rubber_grip,
        ss_reel=m_ss_reel,
        hdpe_blue=m_hdpe_blue,
        hdpe_white=m_hdpe_white,
        tubing_clear=m_tubing_clear,
        concrete_pad=m_concrete_pad,
        wall_tile=m_wall_tile,
        grating_ss=m_grating_ss,
        bollard_yellow=m_bollard_yellow,
        cast_iron=m_cast_iron,
        oil_drum_blue=m_oil_drum_blue,
        strobe_red=m_strobe_red,
        dial_white=m_dial_white,
    )

# ---------------------------------------------------------------- Variant 1: Retractable Hose Reel Wall Station
def build_retractable_hose_reel_wall(x_off, M):
    root = std.root("wash_bay__retractable_hose_reel_wall", loc=(x_off, 0, 0))

    # 1. Back Wall Substrate in Sanitary White Tile (1800 x 40 x 2150 mm at Y = 0)
    std.rbox("wash_back_wall", (1.800, 0.040, 2.150), (0, -0.020, 1.075), mat=M["wall_tile"], parent=root, bev=0.004)
    # Epoxy floor slab (1800 x 700 x 30 mm at Z = 0.015 m)
    std.rbox("wash_floor_slab", (1.800, 0.700, 0.030), (0, -0.350, 0.015), mat=M["concrete_pad"], parent=root, bev=0.003)

    # 2. Heavy 304 Stainless Spring-Driven Hose Reel (Ø480 x 220 mm at X = -0.350 m, Z = 1.350 m)
    # Heavy stainless wall mounting bracket plate (350 x 300 x 10 mm against wall at Y = -0.045 m)
    std.rbox("reel_wall_bracket", (0.350, 0.012, 0.300), (-0.350, -0.046, 1.350), mat=M["ss_reel"], parent=root, bev=0.002)
    # Dual support standoff arms (projecting forward to Y = -0.260 m)
    for sx, sdir in ((-0.480, "L"), (-0.220, "R")):
        std.rbox(f"reel_standoff_arm_{sdir}", (0.016, 0.220, 0.160), (sx, -0.150, 1.350), mat=M["ss_reel"], parent=root, bev=0.002)

    # Central axle shaft (Ø40 mm along X)
    cyl_axis("reel_center_axle", 0.020, 0.260, (-0.350, -0.260, 1.350), M["ss_reel"], root, axis="X", verts=20)
    # Outer reel circular side flanges (Ø480 x 4 mm at X = -0.460 and -0.240 m)
    for fx, fdir in ((-0.460, "L"), (-0.240, "R")):
        cyl_axis(f"reel_flange_{fdir}", 0.240, 0.005, (fx, -0.260, 1.350), M["ss_reel"], root, axis="X", verts=36, bev=0.001)

    # Spooled Blue Food-Grade Hose Pack on Drum (Ø420 x 200 mm)
    cyl_axis("spooled_hose_pack", 0.210, 0.200, (-0.350, -0.260, 1.350), M["hose_blue"], root, axis="X", verts=36, bev=0.015, seg=2)

    # Four-Roller Hose Guide Arm (at Y = -0.420 m, Z = 1.150 m)
    std.rbox("roller_guide_frame", (0.120, 0.080, 0.100), (-0.350, -0.420, 1.150), mat=M["ss_reel"], parent=root, bev=0.002)
    for ry, rz in ((-0.400, 1.190), (-0.400, 1.110)):
        cyl_axis(f"guide_roller_H_{rz}", 0.010, 0.090, (-0.350, ry, rz), M["rubber_grip"], root, axis="X", verts=14)

    # Draped Payout Washdown Hose Loop hanging down to Z = 0.500 m
    cyl_axis("draped_hose_run", 0.016, 0.650, (-0.350, -0.420, 0.820), M["hose_blue"], root, axis="Z", verts=16)

    # Heavy Brass Washdown Spray Gun with Rubber Bumper Grip (at X = -0.350 m, Z = 0.500 m)
    cyl_axis("nozzle_barrel", 0.018, 0.240, (-0.350, -0.420, 0.520), M["brass_nozzle"], root, axis="Y", verts=20, bev=0.002)
    # Thick blue/black rubber shock-absorbing bumper cone on tip
    cyl_axis("nozzle_bumper_tip", 0.028, 0.060, (-0.350, -0.520, 0.520), M["rubber_grip"], root, axis="Y", verts=24, bev=0.004)
    # Pistol handle grip and rear trigger lever
    std.rbox("nozzle_pistol_grip", (0.025, 0.040, 0.140), (-0.350, -0.380, 0.440), mat=M["rubber_grip"], parent=root, bev=0.004)
    std.rbox("nozzle_trigger_lever", (0.012, 0.060, 0.100), (-0.350, -0.410, 0.440), mat=M["brass_nozzle"], parent=root, bev=0.002)

    # 3. Wall-Mounted Chemical Foam Inductor Station (at X = 0.450 m, Z = 1.350 m)
    # Stainless enclosure backing panel (380 x 280 x 80 mm)
    std.rbox("foam_station_enclosure", (0.380, 0.080, 0.280), (0.450, -0.080, 1.350), mat=M["ss_reel"], parent=root, bev=0.003)
    # Dual chemical selector knobs and venturi eductor blocks
    for kx, kname in ((0.380, "detergent"), (0.520, "sanitizer")):
        cyl_axis(f"chemical_selector_{kname}", 0.025, 0.030, (kx, -0.125, 1.350), M["hdpe_blue"], root, axis="Y", verts=20)
        # Clear flexible chemical suction tubing dropping down to jugs
        cyl_axis(f"suction_tube_{kname}", 0.006, 0.850, (kx, -0.120, 0.880), M["tubing_clear"], root, axis="Z", verts=10)

    # Dual 25L Industrial HDPE Chemical Jugs resting on floor (at X = 0.350 and 0.600 m, Y = -0.220 m)
    # Blue detergent jug (Caustic foam wash)
    std.rbox("jug_caustic_body", (0.240, 0.220, 0.380), (0.350, -0.220, 0.220), mat=M["hdpe_blue"], parent=root, bev=0.020, seg=2)
    cyl_axis("jug_caustic_cap", 0.035, 0.025, (0.350, -0.220, 0.420), M["rubber_grip"], root, axis="Z", verts=18)
    # Translucent white sanitizer jug (Peracetic acid sanitizer)
    std.rbox("jug_sanitizer_body", (0.240, 0.220, 0.380), (0.600, -0.220, 0.220), mat=M["hdpe_white"], parent=root, bev=0.020, seg=2)
    cyl_axis("jug_sanitizer_cap", 0.035, 0.025, (0.600, -0.220, 0.420), M["rubber_grip"], root, axis="Z", verts=18)

    # 4. Water Supply Manifold: Brass Ball Valves, Pressure Regulator, and Dial Pressure Gauge
    cyl_axis("water_supply_pipe", 0.015, 0.500, (0.050, -0.060, 1.550), M["brass_nozzle"], root, axis="Z", verts=16)
    cyl_axis("water_pressure_gauge", 0.040, 0.020, (0.050, -0.090, 1.650), M["ss_reel"], root, axis="Y", verts=20, bev=0.002)
    cyl_axis("water_gauge_face", 0.036, 0.004, (0.050, -0.102, 1.650), M["dial_white"], root, axis="Y", verts=20)

    return root

# ---------------------------------------------------------------- Variant 2: Stainless Trench Grating Bay
def build_stainless_trench_grating_bay(x_off, M):
    root = std.root("wash_bay__stainless_trench_grating_bay", loc=(x_off, 0, 0))

    # 1. Concrete Washdown Floor Pad: 3000 x 2200 x 100 mm (X = -1.500 to +1.500 m, Y = 0 to -2.200 m)
    std.rbox("concrete_pad_base", (3.000, 2.200, 0.080), (0, -1.100, 0.040), mat=M["concrete_pad"], parent=root, bev=0.006, seg=2)
    # Raised perimeter containment curb (50 mm wide x 60 mm high around sides and back)
    for cx, cdir in ((-1.475, "L"), (1.475, "R")):
        std.rbox(f"curb_side_{cdir}", (0.050, 2.200, 0.060), (cx, -1.100, 0.110), mat=M["concrete_pad"], parent=root, bev=0.004)
    std.rbox("curb_rear", (3.000, 0.050, 0.060), (0, -0.025, 0.110), mat=M["concrete_pad"], parent=root, bev=0.004)

    # 2. Central Full-Length Stainless Trench Drain with Serrated Anti-Slip Bar Grating
    # Trench dimensions: 2400 mm length x 300 mm width x 80 mm depth along center (X = 0, Y = -1.100 m)
    std.rbox("trench_drain_frame", (0.340, 2.440, 0.060), (0, -1.100, 0.070), mat=M["grating_ss"], parent=root, bev=0.002)
    # 4 Modular Removable Grate Sections (each 600 x 280 x 38 mm)
    for gi, gy in enumerate((-1.900, -1.350, -0.850, -0.300)):
        std.rbox(f"trench_grate_panel_{gi}", (0.280, 0.520, 0.035), (0, gy, 0.085), mat=M["grating_ss"], parent=root, bev=0.002)
        # Transverse serrated bearing bars
        for bi in range(-4, 5):
            std.rbox(f"grate_bar_{gi}_{bi}", (0.270, 0.008, 0.030), (0, gy + bi * 0.050, 0.085), mat=M["grating_ss"], parent=root)

    # Removable Perforated Sediment Basket with Lifting Handle (at cleanout sump, Y = -0.300 m)
    std.rbox("sediment_basket_frame", (0.220, 0.220, 0.120), (0, -0.300, 0.010), mat=M["grating_ss"], parent=root, bev=0.002)
    cyl_axis("sediment_basket_handle", 0.006, 0.180, (0, -0.300, 0.090), M["grating_ss"], root, axis="X", verts=12)

    # 3. 4 Heavy Steel Safety Bollards at Pad Corners (Ø140 x 1000 mm, Safety Yellow with Hazard Stripes)
    for bx in (-1.400, 1.400):
        for by in (-2.100, -0.150):
            # Heavy base mounting collar
            cyl_axis(f"bollard_base_{bx}_{by}", 0.090, 0.020, (bx, by, 0.090), M["bollard_yellow"], root, axis="Z", verts=24)
            # Main bollard pipe
            cyl_axis(f"bollard_pipe_{bx}_{by}", 0.070, 1.000, (bx, by, 0.580), M["bollard_yellow"], root, axis="Z", verts=28, bev=0.006)
            # Black hazard stripe bands
            for sz in (0.750, 0.900):
                cyl_axis(f"bollard_stripe_{bx}_{by}_{sz}", 0.072, 0.040, (bx, by, sz), M["cast_iron"], root, axis="Z", verts=28)

    # 4. Wall-Mounted Water/Steam Mixing Valve Station (at X = 0, Y = 0, Z = 1.100 to 1.700 m)
    # Heavy cast bronze/brass mixing valve body (320 x 160 x 180 mm)
    std.rbox("mixer_valve_body", (0.320, 0.120, 0.180), (0, -0.060, 1.350), mat=M["brass_nozzle"], parent=root, bev=0.004)
    # Cold Water supply globe valve with blue handwheel (left)
    cyl_axis("valve_stem_water", 0.015, 0.100, (-0.120, -0.130, 1.350), M["brass_nozzle"], root, axis="Y", verts=16)
    cyl_axis("handwheel_water", 0.055, 0.020, (-0.120, -0.180, 1.350), M["hdpe_blue"], root, axis="Y", verts=24, bev=0.003)
    # Steam supply globe valve with red handwheel (right)
    cyl_axis("valve_stem_steam", 0.015, 0.100, (0.120, -0.130, 1.350), M["brass_nozzle"], root, axis="Y", verts=16)
    cyl_axis("handwheel_steam", 0.055, 0.020, (0.120, -0.180, 1.350), M["strobe_red"], root, axis="Y", verts=24, bev=0.003)

    # Dial Thermometer on mixed water discharge outlet
    cyl_axis("mixer_thermometer", 0.045, 0.020, (0, -0.130, 1.500), M["grating_ss"], root, axis="Y", verts=20, bev=0.002)
    cyl_axis("mixer_thermometer_dial", 0.040, 0.004, (0, -0.142, 1.500), M["dial_white"], root, axis="Y", verts=20)

    # Stainless curved hose saddle hanger bracket underneath mixer
    std.rbox("hose_saddle_bracket", (0.320, 0.160, 0.100), (0, -0.090, 1.050), mat=M["grating_ss"], parent=root, bev=0.008)

    return root

# ---------------------------------------------------------------- Variant 3: Industrial Oil/Water Separator Sump
def build_oil_water_separator_sump(x_off, M):
    root = std.root("wash_bay__oil_water_separator_sump", loc=(x_off, 0, 0))

    # 1. Structural Sump Body Chamber (2800 x 1400 x 1400 mm, Z = 0 to 0.400 m above floor, depth below)
    # Concrete / epoxy sump exterior basin walls
    std.rbox("sump_basin_casing", (2.800, 1.400, 0.450), (0, -0.700, 0.225), mat=M["concrete_pad"], parent=root, bev=0.015, seg=2)

    # 2. Heavy Cast Iron Chequerplate Access Covers (3 modular hinged access lids)
    # Cover frames (each 850 x 1200 x 30 mm at Z = 0.450 m)
    for li, lx in enumerate((-0.900, 0.0, 0.900)):
        std.rbox(f"sump_cover_{li}", (0.840, 1.200, 0.025), (lx, -0.700, 0.450), mat=M["cast_iron"], parent=root, bev=0.003)
        # Recessed flush lifting handles
        for hy in (-1.100, -0.300):
            std.rbox(f"sump_handle_{li}_{hy}", (0.120, 0.040, 0.010), (lx, hy, 0.465), mat=M["grating_ss"], parent=root, bev=0.002)

    # 3. Oil Collection Drum on Side Platform (Standard 200L / 55-Gallon Steel Drum in Industrial Blue)
    # Located at X = 1.050 m, Y = -0.700 m, Z = 0.460 to 1.340 m (Ø580 x 880 mm)
    cyl_axis("oil_collection_drum", 0.290, 0.880, (1.050, -0.700, 0.900), M["oil_drum_blue"], root, axis="Z", verts=36, bev=0.008, seg=3)
    # Reinforcing chime rolling rings on drum
    for rz in (0.650, 1.150):
        cyl_axis(f"drum_chime_ring_{rz}", 0.296, 0.020, (1.050, -0.700, rz), M["oil_drum_blue"], root, axis="Z", verts=36, bev=0.002)
    # 2" Bungs on top drum lid
    cyl_axis("drum_bung_2in", 0.030, 0.015, (0.950, -0.700, 1.345), M["grating_ss"], root, axis="Z", verts=18)
    # Oil Skim Discharge Pipe draining into drum bung
    cyl_axis("oil_skim_pipe", 0.022, 0.320, (0.850, -0.700, 1.450), M["grating_ss"], root, axis="X", verts=16)

    # 4. Submersible Sump Pump & Effluent Discharge Header (at X = -0.900 m)
    # Vertical discharge pipe rising up from sump to Z = 1.450 m
    cyl_axis("pump_discharge_riser", 0.030, 1.050, (-0.900, -0.350, 0.950), M["grating_ss"], root, axis="Z", verts=20)
    # Non-return swing check valve body
    cyl_axis("sump_check_valve", 0.055, 0.080, (-0.900, -0.350, 1.250), M["cast_iron"], root, axis="Z", verts=24, bev=0.003)
    # 90-degree discharge elbow running to plant sewer
    cyl_axis("discharge_elbow_pipe", 0.030, 0.350, (-0.900, -0.175, 1.450), M["grating_ss"], root, axis="Y", verts=20)

    # 5. Sump Control & High-Level Alarm Stanchion (at X = -1.150 m, Y = -1.250 m, Z = 0.450 to 1.650 m)
    # Stainless support pedestal post
    cyl_axis("sump_control_pole", 0.025, 0.850, (-1.150, -1.250, 0.850), M["grating_ss"], root, axis="Z", verts=16)
    # Stainless NEMA 4X pump controller box (300 x 200 x 400 mm)
    std.rbox("sump_control_box", (0.300, 0.200, 0.400), (-1.150, -1.250, 1.350), mat=M["grating_ss"], parent=root, bev=0.004)
    # High-level liquid alarm red strobe beacon on top of box
    cyl_axis("sump_alarm_strobe", 0.035, 0.070, (-1.150, -1.250, 1.590), M["strobe_red"], root, axis="Z", verts=20, bev=0.003)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building wash_bay (3 variants)...")
    r_reel = build_retractable_hose_reel_wall(0.0, M)
    r_trench = build_stainless_trench_grating_bay(3.8, M)
    r_sump = build_oil_water_separator_sump(7.6, M)
    roots = [r_reel, r_trench, r_sump]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total wash_bay tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("wash_bay", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.30)
    elapsed = time.time() - t0
    print(f"FINISHED wash_bay: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
