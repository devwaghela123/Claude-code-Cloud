"""AVITOR Standard Kit: worker_showers (Factory & Industrial Amenities pack, asset #67).
Industrial worker shower blocks & factory decontamination stations.

Variants:
  - quad_cubicle_phenolic_row: 3600 x 1200 x 2100 mm row of 4 factory worker shower cubicles with moisture-resistant
                               solid phenolic compact laminate partitions in slate grey with black anodized aluminium
                               edging, individual privacy doors with turn-latches, 4 tamper-proof institutional shower
                               heads with push-button timed valves, and continuous stainless trench drain.
  - communal_stainless_shower_column: 1800 x 1800 x 2200 mm central free-standing 304 stainless steel communal shower
                                      column with 4 radial shower heads, metering push valves, soap dispenser bowl,
                                      and perimeter stainless drainage tray.
  - individual_privacy_pod: 1000 x 1200 x 2200 mm standalone modular pre-plumbed worker shower pod with seamless GRP
                            fiberglass enclosure, frosted glass pivot door, thermostatic mixing valve, and exhaust grille.

Real dimensions:
  - quad_cubicle_phenolic_row: 3600 x 1200 x 2100 mm.
  - communal_stainless_shower_column: 1800 x 1800 x 2200 mm.
  - individual_privacy_pod: 1000 x 1200 x 2200 mm.
  - Standards: Bradley Commercial Column Showers, Bobrick Phenolic Partitions, ASI Industrial Locker Amenities.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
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
    m_phenolic   = std._principled("phenolic_compact_slate", S("#363A3E"), rough=0.45, noise=0.04)
    m_alum_black = std._principled("alum_anodized_black", S("#1E1F21"), rough=0.32, metal=0.85, noise=0.03)
    m_stainless  = std._principled("shower_stainless_304", S("#B4B7BA"), rough=0.22, metal=1.0, noise=0.04)
    m_chrome     = std.M("chrome")
    m_brass      = std.M("brass")
    m_trench_grate = std._principled("trench_drain_grate", S("#A4A8AB"), rough=0.28, metal=1.0, noise=0.06)
    m_grp_white  = std._principled("grp_fiberglass_white", S("#EDEDEA"), rough=0.18, coat=0.60, noise=0.03)
    m_glass_frost = std._principled("glass_frosted_privacy", (0.95, 0.98, 1.0), rough=0.35, trans=0.82, ior=1.52)
    m_led_light  = std._principled("shower_led_sealed", (0.95, 0.98, 1.0), rough=0.2, emis=(0.95, 0.98, 1.0), emis_s=12.0)
    m_ind_green  = std._principled("latch_indicator_vacant", S("#107820"), rough=0.3, emis=S("#109028"), emis_s=4.0)
    m_ind_red    = std._principled("latch_indicator_occupied", S("#981818"), rough=0.3, emis=S("#C02020"), emis_s=4.0)

    return dict(
        phenolic=m_phenolic,
        alum_black=m_alum_black,
        stainless=m_stainless,
        chrome=m_chrome,
        brass=m_brass,
        trench_grate=m_trench_grate,
        grp_white=m_grp_white,
        glass_frost=m_glass_frost,
        led_light=m_led_light,
        ind_green=m_ind_green,
        ind_red=m_ind_red,
    )

def add_institutional_shower_fitting(name, loc, M, parent):
    """Heavy tamper-proof institutional cast showerhead & push-button metering valve."""
    # Shower Head (Vandal-resistant angled cone at Z = 1.950 m)
    std.rbox(f"{name}_head_flange", (0.090, 0.020, 0.090), (loc[0], loc[1] - 0.010, loc[2] + 0.950), mat=M["chrome"], parent=parent, bev=0.003)
    cyl_axis(f"{name}_head_nozzle", 0.035, 0.070, (loc[0], loc[1] - 0.045, loc[2] + 0.940), mat=M["chrome"], parent=parent, axis="Y", verts=20, bev=0.004)

    # Metering Push-Button Valve (Timed 30-sec shutoff at Z = 1.100 m)
    cyl_axis(f"{name}_valve_escutcheon", 0.055, 0.015, (loc[0], loc[1] - 0.008, loc[2] + 0.100), mat=M["chrome"], parent=parent, axis="Y", verts=24)
    cyl_axis(f"{name}_push_button", 0.028, 0.030, (loc[0], loc[1] - 0.025, loc[2] + 0.100), mat=M["chrome"], parent=parent, axis="Y", verts=20)

    # Wall-Mounted Chrome Wire Soap Basket (Z = 1.300 m)
    std.rbox(f"{name}_soap_basket", (0.160, 0.100, 0.040), (loc[0] + 0.180, loc[1] - 0.050, loc[2] + 0.300), mat=M["chrome"], parent=parent, bev=0.003)

# ---------------------------------------------------------------- Variant 1: Quad Cubicle Phenolic Row
def build_quad_cubicle_row(x_off, M):
    root = std.root("worker_showers__quad_cubicle_phenolic_row", loc=(x_off, 0, 0))

    # Envelope: 3600 x 1200 x 2100 mm (4 cubicles, 900 mm wide each, depth 1200 mm)
    # Cubicle centers: X = -1.350, -0.450, 0.450, 1.350 m.
    # Back wall at Y = +0.600 m, Front doors at Y = -0.600 m.

    # 1. Continuous Rear Structural Wet Wall & Floor Trench Drain (Z = 0.0 to 2.100 m)
    std.rbox("rear_wet_wall", (3.600, 0.080, 2.100), (0, 0.560, 1.050), mat=M["phenolic"], parent=root, bev=0.006)
    # Continuous Full-Width Stainless Steel Floor Trench Drain (3600 x 150 x 60 mm at Y = 0.400 m)
    std.rbox("trench_drain_trough", (3.580, 0.160, 0.060), (0, 0.400, 0.030), mat=M["stainless"], parent=root, bev=0.003)
    std.rbox("trench_drain_grating", (3.560, 0.140, 0.015), (0, 0.400, 0.055), mat=M["trench_grate"], parent=root)

    # 2. 5 Dividing Partition Panels (Solid Phenolic Compact Laminate, 13 mm thick x 1100 mm deep x 1950 mm high)
    # Mounted 150 mm above floor on stainless pedestal feet
    for pi, px in enumerate((-1.800, -0.900, 0.000, 0.900, 1.800)):
        # Partition slab
        std.rbox(f"divider_panel_{pi}", (0.016, 1.100, 1.950), (px, 0.000, 1.125), mat=M["phenolic"], parent=root, bev=0.003)
        # Black anodized aluminum edge channel capping
        std.rbox(f"divider_cap_top_{pi}",   (0.024, 1.104, 0.018), (px, 0.000, 2.105), mat=M["alum_black"], parent=root)
        std.rbox(f"divider_cap_front_{pi}", (0.024, 0.018, 1.950), (px, -0.550, 1.125), mat=M["alum_black"], parent=root)
        # Stainless Pedestal Floor Mount Feet
        for fz in (-0.350, 0.350):
            cyl_axis(f"pedestal_foot_{pi}_{fz}", 0.018, 0.150, (px, fz, 0.075), mat=M["stainless"], parent=root, axis="Z", verts=16, bev=0.002)

    # 3. Overhead Full-Length Black Anodized Aluminum Headrail Brace (3600 x 45 x 65 mm at Z = 2.070 m)
    std.rbox("overhead_headrail", (3.600, 0.045, 0.065), (0, -0.560, 2.070), mat=M["alum_black"], parent=root, bev=0.004)

    # 4. 4 Individual Privacy Doors (Z = 0.180 to 2.030 m, width 760 mm each)
    for di, dx in enumerate((-1.350, -0.450, 0.450, 1.350)):
        # Phenolic Door Leaf (760 x 14 x 1850 mm)
        std.rbox(f"cubicle_door_{di}", (0.760, 0.016, 1.850), (dx, -0.560, 1.105), mat=M["phenolic"], parent=root, bev=0.003)
        # Heavy-Duty Stainless Gravity Cam Hinges
        for hz in (0.350, 1.850):
            std.rbox(f"door_hinge_{di}_{hz}", (0.035, 0.040, 0.070), (dx - 0.370, -0.560, hz), mat=M["stainless"], parent=root, bev=0.002)
        # Turn-Latch Lock with Emergency Release & Occupancy Indicator
        cyl_axis(f"door_turn_latch_{di}", 0.030, 0.020, (dx + 0.320, -0.575, 1.050), mat=M["chrome"], parent=root, axis="Y", verts=20)
        # Vacant (green) / Occupied (red) indicator dial
        latch_mat = M["ind_red"] if di == 1 else M["ind_green"]
        cyl_axis(f"door_indicator_{di}", 0.016, 0.005, (dx + 0.320, -0.585, 1.050), mat=latch_mat, parent=root, axis="Y", verts=16)

        # 5. Shower Hardware inside each cubicle (mounted on rear wet wall)
        add_institutional_shower_fitting(f"shower_fitting_{di}", (dx, 0.520, 1.000), M, root)

    return root

# ---------------------------------------------------------------- Variant 2: Communal Stainless Shower Column
def build_communal_shower_column(x_off, M):
    root = std.root("worker_showers__communal_stainless_shower_column", loc=(x_off, 0, 0))

    # Envelope: 1800 x 1800 x 2200 mm
    # 1. Circular / Octagonal Stainless Steel Floor Drainage Base Tray (Ø1800 x 80 mm, Z = 0.0 to 0.080 m)
    cyl_axis("floor_drain_pan", 0.900, 0.060, (0, 0, 0.030), mat=M["stainless"], parent=root, axis="Z", verts=48, bev=0.008)
    # Radial Stainless Anti-Slip Grate Rings
    std.torus("radial_grate_outer", 0.720, 0.016, (0, 0, 0.065), mat=M["trench_grate"], parent=root, major=48, minor=8)
    std.torus("radial_grate_inner", 0.450, 0.016, (0, 0, 0.065), mat=M["trench_grate"], parent=root, major=36, minor=8)

    # 2. Central Octagonal / Cylindrical 304 Stainless Steel Shower Column (Ø320 mm x 2050 mm tall, Z = 0.060 to 2.110 m)
    cyl_axis("main_shower_column", 0.160, 2.050, (0, 0, 1.085), mat=M["stainless"], parent=root, axis="Z", verts=32, bev=0.006)
    # Bottom Column Base Flange
    cyl_axis("column_base_flange", 0.220, 0.035, (0, 0, 0.080), mat=M["stainless"], parent=root, axis="Z", verts=32, bev=0.004)

    # 3. Central Spun Stainless Soap Reservoir Bowl (Z = 1.250 m)
    cyl_axis("soap_dispenser_bowl", 0.260, 0.120, (0, 0, 1.250), mat=M["stainless"], parent=root, axis="Z", verts=32, bev=0.015)

    # 4. 4 Radial Stations at 90-Degree Angles
    for si in range(4):
        sang = si * (math.pi / 2.0)
        sx = math.cos(sang)
        sy = math.sin(sang)

        # Chrome Institutional Shower Head (projecting outwards at Z = 1.950 m)
        head_x = 0.240 * sx
        head_y = 0.240 * sy
        cyl_axis(f"radial_head_pipe_{si}", 0.014, 0.140, (head_x, head_y, 1.950), mat=M["chrome"], parent=root, axis="Z",
                 rot=(math.pi/2 * sy, -math.pi/2 * sx, 0), verts=16)
        cyl_axis(f"radial_head_cone_{si}", 0.035, 0.060, (0.320 * sx, 0.320 * sy, 1.930), mat=M["chrome"], parent=root, axis="Z",
                 rot=(math.radians(30) * sy, -math.radians(30) * sx, 0), verts=20, bev=0.003)

        # Push-Button Metering Water Valve (Z = 1.050 m)
        btn_x = 0.170 * sx
        btn_y = 0.170 * sy
        cyl_axis(f"radial_push_btn_{si}", 0.024, 0.035, (btn_x, btn_y, 1.050), mat=M["chrome"], parent=root, axis="Z",
                 rot=(math.pi/2 * sy, -math.pi/2 * sx, 0), verts=16)

        # Soap Dispenser Plunger Valve under bowl (Z = 1.200 m)
        cyl_axis(f"soap_plunger_{si}", 0.012, 0.035, (0.240 * sx, 0.240 * sy, 1.200), mat=M["chrome"], parent=root, axis="Z", verts=12)

    # 5. Overhead Central Supply Manifold Cap & Flange (Z = 2.110 to 2.200 m)
    cyl_axis("overhead_manifold_cap", 0.180, 0.060, (0, 0, 2.140), mat=M["stainless"], parent=root, axis="Z", verts=32, bev=0.005)
    cyl_axis("overhead_water_inlet_pipe", 0.040, 0.120, (0, 0, 2.200), mat=M["brass"], parent=root, axis="Z", verts=20)

    # Ports
    p_in = bpy.data.objects.new("PORT_water_supply", None)
    p_in.empty_display_type = "PLAIN_AXES"; p_in.location = (0, 0, 2.250)
    std._link(p_in, root)

    p_drn = bpy.data.objects.new("PORT_floor_drain", None)
    p_drn.empty_display_type = "PLAIN_AXES"; p_drn.location = (0, 0, 0.000)
    std._link(p_drn, root)

    return root

# ---------------------------------------------------------------- Variant 3: Individual Privacy Pod
def build_individual_privacy_pod(x_off, M):
    root = std.root("worker_showers__individual_privacy_pod", loc=(x_off, 0, 0))

    # Envelope: 1000 x 1200 x 2200 mm (Z = 0.0 to 2.200 m)
    # 1. Modular Molded GRP Fiberglass Base Pan (1000 x 1200 x 140 mm, with integrated threshold curb)
    std.rbox("pod_base_pan", (1.000, 1.200, 0.140), (0, 0, 0.070), mat=M["grp_white"], parent=root, bev=0.015, seg=3)
    # Chrome Floor Waste Drain (Center-back)
    cyl_axis("pod_floor_drain", 0.055, 0.015, (0, 0.200, 0.142), mat=M["chrome"], parent=root, axis="Z", verts=24)

    # 2. Seamless Molded GRP Enclosure Walls & Ceiling Dome (Z = 0.140 to 2.200 m)
    # Rear Wall
    std.rbox("pod_rear_wall", (1.000, 0.050, 2.060), (0, 0.575, 1.170), mat=M["grp_white"], parent=root, bev=0.008)
    # Side Walls (Left & Right)
    std.rbox("pod_left_wall",  (0.050, 1.150, 2.060), (-0.475, 0.025, 1.170), mat=M["grp_white"], parent=root, bev=0.008)
    std.rbox("pod_right_wall", (0.050, 1.150, 2.060), ( 0.475, 0.025, 1.170), mat=M["grp_white"], parent=root, bev=0.008)
    # Ceiling Cap
    std.rbox("pod_ceiling_cap", (1.000, 1.200, 0.050), (0, 0, 2.175), mat=M["grp_white"], parent=root, bev=0.008)

    # Integrated Molded Corner Footrest & Shampoo Niche (on right wall)
    std.rbox("pod_molded_footrest", (0.160, 0.220, 0.120), (0.380, 0.350, 0.380), mat=M["grp_white"], parent=root, bev=0.015)
    std.rbox("pod_shampoo_niche",   (0.080, 0.300, 0.450), (0.420, 0.150, 1.350), mat=M["grp_white"], parent=root, bev=0.012)

    # 3. Frosted Tempered Glass Pivot Door (Front face Y = -0.570 m)
    # Aluminum Perimeter Door Frame
    std.rbox("pod_door_outer_frame", (0.860, 0.035, 1.950), (0, -0.575, 1.140), mat=M["alum_black"], parent=root, bev=0.005)
    # Frosted Safety Glass Leaf
    std.rbox("pod_door_glass_leaf", (0.780, 0.012, 1.870), (0, -0.575, 1.140), mat=M["glass_frost"], parent=root)
    # Stainless Steel Tubular D-Handle
    cyl_axis("pod_door_handle_v", 0.012, 0.350, (0.320, -0.605, 1.050), mat=M["stainless"], parent=root, axis="Z", verts=16)
    cyl_axis("pod_door_handle_t", 0.010, 0.040, (0.320, -0.590, 1.210), mat=M["stainless"], parent=root, axis="Y", verts=12)
    cyl_axis("pod_door_handle_b", 0.010, 0.040, (0.320, -0.590, 0.890), mat=M["stainless"], parent=root, axis="Y", verts=12)

    # 4. Thermostatic Mixing Shower Valve & Adjustable Slide-Bar System (Left Wall)
    # Stainless Vertical Slide Bar (Ø22 mm x 800 mm tall)
    cyl_axis("slide_bar_tube", 0.011, 0.800, (-0.420, 0.100, 1.450), mat=M["chrome"], parent=root, axis="Z", verts=16)
    # Chrome Shower Wand on Slider Bracket
    cyl_axis("shower_wand_handle", 0.012, 0.200, (-0.400, 0.100, 1.700), mat=M["chrome"], parent=root, axis="Z", verts=16)
    cyl_axis("shower_wand_face", 0.045, 0.020, (-0.380, 0.100, 1.800), mat=M["chrome"], parent=root, axis="X", verts=24)
    # Flexible Stainless Shower Hose
    std.torus("shower_hose_loop", 0.080, 0.008, (-0.420, 0.100, 1.250), mat=M["chrome"], parent=root, major=24, minor=8)

    # Thermostatic Mixer Body with Dual Lever Knobs (Z = 1.050 m)
    std.rbox("thermo_mixer_bar", (0.050, 0.260, 0.040), (-0.425, 0.100, 1.050), mat=M["chrome"], parent=root, bev=0.005)
    cyl_axis("thermo_knob_temp", 0.020, 0.035, (-0.425, 0.210, 1.050), mat=M["chrome"], parent=root, axis="Y", verts=16)
    cyl_axis("thermo_knob_flow", 0.020, 0.035, (-0.425, -0.010, 1.050), mat=M["chrome"], parent=root, axis="Y", verts=16)

    # 5. Overhead Sealed Waterproof LED Downlight & Ventilation Grille
    cyl_axis("ceiling_led_downlight", 0.075, 0.015, (0, 0, 2.155), mat=M["led_light"], parent=root, axis="Z", verts=24)
    std.rbox("ceiling_exhaust_grille", (0.220, 0.220, 0.020), (0, 0.350, 2.160), mat=M["alum_black"], parent=root, bev=0.004)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building worker_showers (3 variants)...")
    r_quad    = build_quad_cubicle_row(0.0, M)
    r_column  = build_communal_shower_column(3.2, M)
    r_pod     = build_individual_privacy_pod(5.2, M)
    roots = [r_quad, r_column, r_pod]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total worker_showers tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("worker_showers", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.60)
    elapsed = time.time() - t0
    print(f"FINISHED worker_showers: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
