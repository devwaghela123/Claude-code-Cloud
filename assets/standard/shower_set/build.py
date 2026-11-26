"""AVITOR Standard Kit: shower_set (Tier 4 Salon / Spa / Gym pack, asset #41).
Commercial spa & locker shower assembly with thermostatic mixer, showerhead, and body jets.

Variants:
  - luxury_ceiling_rain: 400x400 mm flush ceiling-mounted rain head, brushed brass thermostatic dual-handle valve plate,
                         handheld spray wand on flexible spiral hose, and 3 flush square body jets.
  - modern_matte_black: Wall-mounted gooseneck shower column with Ø300 mm round slim rain showerhead, thermostatic
                        shelf mixer with push-button diverters, and matte black handheld wand on slider rail.
  - communal_locker: Heavy-duty tamper-proof stainless steel shower panel with self-closing push-button timed flow valve,
                     vandal-resistant conical fixed spray head, and integrated heavy soap dish.

Real dimensions:
  - luxury_ceiling_rain: ~400 x 420 x 2200 mm.
  - modern_matte_black: ~320 x 520 x 2120 mm.
  - communal_locker: ~220 x 140 x 2050 mm.
  - Hansgrohe Raindance / Axor Showersolutions / Dornbracht MEM / Franke Commercial standards.

Origin: (0, 0, 0) at floor level against wall (wall is at Y = 0, fixture projects into -Y, user faces +Y / sprays face -Y).
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=32, bev=0.002, seg=2, cap=True):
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
    m_brass = std._principled("brass_champagne_brushed", S("#C5A265"), rough=0.22, metal=1.0, noise=0.04)
    m_matte_black = std._principled("sanitary_matte_black", S("#1E1F21"), rough=0.40, noise=0.03)
    m_stainless = std._principled("stainless_commercial_316", S("#D2D6DA"), rough=0.18, metal=1.0, noise=0.03)
    m_chrome = std.M("chrome")
    m_silicone = std._principled("silicone_nozzles", S("#888C90"), rough=0.60)
    m_glass_black = std._principled("glass_shelf_black", S("#0C0D0E"), rough=0.04, coat=1.0)
    m_hose_rib = std._principled("hose_metallic_spiral", S("#A8AAAD"), rough=0.30, metal=0.85)

    return dict(
        brass=m_brass,
        matte_black=m_matte_black,
        stainless=m_stainless,
        chrome=m_chrome,
        silicone=m_silicone,
        glass_black=m_glass_black,
        hose_rib=m_hose_rib,
    )

# ---------------------------------------------------------------- Variant 1: Luxury Ceiling Rain
def build_luxury_ceiling_rain(x_off, M):
    root = std.root("shower_set__luxury_ceiling_rain", loc=(x_off, 0, 0))

    # 1. Flush Ceiling Rain Showerhead (400 x 400 mm square plate at Z = 2.200 m, projecting to Y = -0.350 m)
    # Beveled perimeter frame plate (thickness 8 mm)
    std.rbox("ceiling_rain_plate", (0.400, 0.400, 0.008), (0, -0.300, 2.200), mat=M["brass"], parent=root, bev=0.002)
    # Spray nozzle array (silicone nubs)
    for nx in (-0.140, -0.070, 0.0, 0.070, 0.140):
        for ny in (-0.140, -0.070, 0.0, 0.070, 0.140):
            cyl_axis(f"nozzle_{nx}_{ny}", 0.0025, 0.003, (nx, -0.300 + ny, 2.195), M["silicone"], root, axis="Z", verts=8)

    # 2. Wall-Mounted Thermostatic Dual-Handle Valve Trim Plate (Z = 1.050 m)
    # Vertical rectangular trim escutcheon: 140 x 280 x 10 mm against wall at Y = -0.005 m
    std.rbox("thermo_valve_plate", (0.140, 0.010, 0.280), (0, -0.005, 1.050), mat=M["brass"], parent=root, bev=0.002)
    # Top knob: 2-way diverter / volume control (Ø44 x 36 mm)
    cyl_axis("valve_knob_top", 0.022, 0.036, (0, -0.028, 1.120), M["brass"], root, axis="Y", verts=24, bev=0.002)
    # Bottom knob: thermostatic 38°C safety stop temperature control (Ø44 x 36 mm)
    cyl_axis("valve_knob_bottom", 0.022, 0.036, (0, -0.028, 0.980), M["brass"], root, axis="Y", verts=24, bev=0.002)

    # 3. Handheld Spray Wand & Flexible Metal Hose
    # Wall elbow supply outlet & wand docking cradle at X = 0.160 m, Z = 1.050 m
    cyl_axis("wand_wall_elbow", 0.016, 0.040, (0.160, -0.020, 1.050), M["brass"], root, axis="Y", verts=20, bev=0.002)
    std.rbox("wand_cradle_bracket", (0.035, 0.045, 0.030), (0.160, -0.045, 1.050), mat=M["brass"], parent=root, bev=0.002)

    # Rectangular luxury brass handheld spray wand (28 x 16 x 220 mm)
    std.rbox("handheld_spray_wand", (0.028, 0.018, 0.220), (0.160, -0.048, 1.150), mat=M["brass"], parent=root, bev=0.002)
    # Silicone spray face nozzles on wand
    for wy in range(6):
        w_z = 1.180 + wy * 0.014
        cyl_axis(f"wand_nub_{wy}", 0.002, 0.002, (0.160, -0.058, w_z), M["silicone"], root, axis="Y", verts=8)

    # Flexible metal spiral hose loop hanging down from elbow to wand (hanging droop to Z = 0.650 m)
    # Modelled as graceful hanging chain of hose rings
    for hi in range(16):
        t = hi / 15.0
        # Parabolic droop:
        hy = -0.040 - 0.080 * math.sin(t * math.pi)
        hz = 1.050 - (0.450 * math.sin(t * math.pi))
        hx = 0.160 - 0.040 * math.sin(t * math.pi)
        std.torus(f"hose_segment_{hi}", 0.008, 0.0025, (hx, hy, hz), mat=M["hose_rib"], parent=root, major=12, minor=6)

    # 4. 3 Flush Rectangular Hydrotherapy Body Jets
    # Arranged vertically at X = -0.150 m at heights Z = 1.150, 1.380, 1.610 m
    for ji, jz in enumerate((1.150, 1.380, 1.610)):
        # Flush escutcheon plate (90 x 90 x 6 mm)
        std.rbox(f"body_jet_plate_{ji}", (0.090, 0.006, 0.090), (-0.150, -0.003, jz), mat=M["brass"], parent=root, bev=0.002)
        # Swivel nozzle cluster
        cyl_axis(f"body_jet_nozzle_{ji}", 0.025, 0.008, (-0.150, -0.008, jz), M["silicone"], root, axis="Y", verts=20, bev=0.001)

    # 5. Floor Shower Drain Grid at floor level (X = 0, Y = -0.300 m)
    std.rbox("floor_drain_frame", (0.120, 0.120, 0.006), (0, -0.300, 0.003), mat=M["brass"], parent=root, bev=0.001)
    std.rbox("floor_drain_grate", (0.100, 0.100, 0.004), (0, -0.300, 0.005), mat=M["brass"], parent=root, bev=0.001)

    # Plumbing Supply Ports
    p_hot = bpy.data.objects.new("PORT_water_hot_1", None)
    p_hot.empty_display_type = "PLAIN_AXES"
    p_hot.location = (-0.060, 0.000, 1.050)
    std._link(p_hot, root)

    p_cold = bpy.data.objects.new("PORT_water_cold_1", None)
    p_cold.empty_display_type = "PLAIN_AXES"
    p_cold.location = (0.060, 0.000, 1.050)
    std._link(p_cold, root)

    p_drain = bpy.data.objects.new("PORT_drain_1", None)
    p_drain.empty_display_type = "PLAIN_AXES"
    p_drain.location = (0.000, -0.300, 0.000)
    std._link(p_drain, root)

    return root

# ---------------------------------------------------------------- Variant 2: Modern Matte Black
def build_modern_matte_black(x_off, M):
    root = std.root("shower_set__modern_matte_black", loc=(x_off, 0, 0))

    # 1. Thermostatic Shelf Mixer Console at Z = 1.020 m
    # Body with integrated tempered black glass top shelf: 320 x 120 x 45 mm
    std.rbox("mixer_shelf_body", (0.320, 0.120, 0.045), (0, -0.065, 1.020), mat=M["matte_black"], parent=root, bev=0.004)
    # Tempered black glass top inset
    std.rbox("mixer_shelf_glass_top", (0.312, 0.112, 0.006), (0, -0.065, 1.045), mat=M["glass_black"], parent=root, bev=0.001)

    # Push-button function diverters on shelf front (Overhead, Wand)
    for bi, bx in enumerate((-0.070, 0.070)):
        cyl_axis(f"push_diverter_{bi}", 0.012, 0.008, (bx, -0.128, 1.020), M["matte_black"], root, axis="Y", verts=16, bev=0.001)

    # Right side thermostatic temperature control rotary dial (Ø40 x 30 mm)
    cyl_axis("temp_dial_right", 0.020, 0.030, (0.175, -0.065, 1.020), M["matte_black"], root, axis="X", verts=24, bev=0.002)

    # 2. Vertical Shower Riser Column (Ø24 mm tube rising from Z = 1.045 to 2.120 m)
    cyl_axis("vertical_riser_tube", 0.012, 1.060, (0, -0.040, 1.575), M["matte_black"], root, axis="Z", verts=24, bev=0.001)

    # Upper wall mounting bracket at Z = 1.950 m
    std.rbox("riser_wall_bracket", (0.035, 0.035, 0.025), (0, -0.020, 1.950), mat=M["matte_black"], parent=root, bev=0.002)

    # Forward Gooseneck Overhead Arm (reaching out to Y = -0.420 m at Z = 2.120 m)
    # Horizontal arm tube (length 380 mm)
    cyl_axis("overhead_horizontal_arm", 0.012, 0.380, (0, -0.230, 2.120), M["matte_black"], root, axis="Y", verts=24, bev=0.001)
    # 90-degree elbow drop (length 60 mm)
    cyl_axis("overhead_drop_tube", 0.012, 0.060, (0, -0.420, 2.080), M["matte_black"], root, axis="Z", verts=20, bev=0.001)

    # Slim Round Rain Showerhead (Ø300 mm x 8 mm ultra-thin disc at Z = 2.040 m)
    cyl_axis("round_rain_showerhead", 0.150, 0.008, (0, -0.420, 2.040), M["matte_black"], root, axis="Z", verts=36, bev=0.002)
    # Concentric silicone spray nozzles
    for ring_r, count in ((0.050, 8), (0.090, 14), (0.130, 20)):
        for ni in range(count):
            ang = ni * (2.0 * math.pi / count)
            nx = ring_r * math.cos(ang)
            ny = ring_r * math.sin(ang)
            cyl_axis(f"rain_nub_{ring_r}_{ni}", 0.0025, 0.003, (nx, -0.420 + ny, 2.034), M["silicone"], root, axis="Z", verts=8)

    # 3. Handheld Spray Wand on Slider Rail
    # Slider bracket on vertical riser tube at Z = 1.350 m
    std.rbox("wand_slider_clamp", (0.035, 0.040, 0.050), (-0.035, -0.040, 1.350), mat=M["matte_black"], parent=root, bev=0.002)
    # Cylindrical modern wand (Ø22 x 200 mm)
    cyl_axis("matte_black_wand", 0.011, 0.200, (-0.055, -0.040, 1.400), M["matte_black"], root, axis="Z", verts=20, bev=0.002)

    # Smooth matte black silicone/PVC shower hose loop (from shelf bottom Z = 0.995 m down to Z = 0.600 m then up to wand)
    for hi in range(16):
        t = hi / 15.0
        hy = -0.065 - 0.090 * math.sin(t * math.pi)
        hz = 1.000 - 0.420 * math.sin(t * math.pi) + (0.350 * t)
        hx = -0.020 - 0.035 * t
        std.torus(f"black_hose_{hi}", 0.007, 0.002, (hx, hy, hz), mat=M["matte_black"], parent=root, major=12, minor=6)

    # Power & Plumbing Ports
    p_hot = bpy.data.objects.new("PORT_water_hot_1", None)
    p_hot.empty_display_type = "PLAIN_AXES"
    p_hot.location = (-0.075, 0.000, 1.020)
    std._link(p_hot, root)

    p_cold = bpy.data.objects.new("PORT_water_cold_1", None)
    p_cold.empty_display_type = "PLAIN_AXES"
    p_cold.location = (0.075, 0.000, 1.020)
    std._link(p_cold, root)

    return root

# ---------------------------------------------------------------- Variant 3: Communal Locker
def build_communal_locker(x_off, M):
    root = std.root("shower_set__communal_locker", loc=(x_off, 0, 0))

    # 1. Heavy-Duty Stainless Steel Vandal-Proof Panel Body (220 x 75 x 1100 mm, Z = 0.950 to 2.050 m)
    std.rbox("tamper_proof_panel_body", (0.220, 0.075, 1.100), (0, -0.040, 1.500), mat=M["stainless"], parent=root, bev=0.006)

    # Tamper-proof security Torx mounting fasteners on panel perimeter
    for fx in (-0.095, 0.095):
        for fz in (1.000, 1.500, 2.000):
            cyl_axis(f"security_fastener_{fx}_{fz}", 0.005, 0.003, (fx, -0.078, fz), M["chrome"], root, axis="Y", verts=12)

    # 2. Vandal-Resistant Conical Fixed Spray Head (mounted at Z = 1.960 m, angled downward 25°)
    # Solid conical shower head housing
    rot_head = (math.radians(25), 0, 0)
    cyl_axis("conical_spray_head", 0.036, 0.070, (0, -0.090, 1.960), M["chrome"], root, rot=rot_head, verts=24, bev=0.003)
    # Heavy spray rose face plate
    cyl_axis("spray_rose_face", 0.030, 0.005, (0, -0.120, 1.945), M["stainless"], root, rot=rot_head, verts=24, bev=0.001)

    # 3. Self-Closing Push-Button Timed Metering Valve (Z = 1.150 m)
    # Chrome collar escutcheon (Ø65 x 12 mm)
    cyl_axis("metering_valve_escutcheon", 0.032, 0.012, (0, -0.082, 1.150), M["chrome"], root, axis="Y", verts=24, bev=0.002)
    # Heavy vandal-proof brass/chrome push button (Ø44 x 24 mm)
    cyl_axis("metering_push_button", 0.022, 0.024, (0, -0.092, 1.150), M["chrome"], root, axis="Y", verts=24, bev=0.002)

    # 4. Integrated Deep Stainless Soap Dish with Slotted Drainage (Z = 1.350 m)
    # Welded stainless soap shelf (160 x 85 x 28 mm)
    std.rbox("integrated_soap_dish", (0.160, 0.085, 0.028), (0, -0.100, 1.350), mat=M["stainless"], parent=root, bev=0.004)
    # Drainage drainage slots in soap dish base
    for sx in (-0.040, 0.0, 0.040):
        std.rbox(f"soap_drain_slot_{sx}", (0.012, 0.050, 0.004), (sx, -0.105, 1.358), mat=M["chrome"], parent=root, bev=0.001)

    # Plumbing Ports
    p_in = bpy.data.objects.new("PORT_water_premixed_1", None)
    p_in.empty_display_type = "PLAIN_AXES"
    p_in.location = (0.000, 0.000, 1.500)
    std._link(p_in, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building shower_set (3 variants)...")
    r_rain   = build_luxury_ceiling_rain(0.0, M)
    r_black  = build_modern_matte_black(0.9, M)
    r_locker = build_communal_locker(1.8, M)
    roots = [r_rain, r_black, r_locker]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total shower_set tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("shower_set", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.75)
    elapsed = time.time() - t0
    print(f"FINISHED shower_set: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
