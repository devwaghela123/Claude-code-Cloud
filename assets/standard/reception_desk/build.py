"""AVITOR Standard Kit: reception_desk (Tier 4 Salon / Spa / Gym pack, asset #37).
Professional salon and spa reception counter and cashier check-in desk.

Variants:
  - fluted_timber: Semicircular curved desk with vertical natural oak half-round fluting, white quartz transaction counter,
                   recessed LED base kickplate with indirect halo floor glow, and full internal cashier workstation.
  - calacatta_monolith: Angular faceted Calacatta marble monolithic counter with brushed bronze shadow reveal accent,
                        flush POS terminal bay, and matte black interior storage.
  - minimal_concrete: Monolithic architectural micro-cement cast shell with floating cantilevered black steel
                      transaction riser shelf, and rich warm walnut interior cabinetry.

Real dimensions:
  - Overall envelope: ~1800 x 750 x 1050 mm (W x D x H).
  - Takara Belmont / Gamma & Bross / REM UK reception furniture standards.

Origin: (0, 0, 0) at floor centre. Front faces -Y (client stands at -Y facing transaction counter).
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
    m_fluted_oak = std._principled("natural_fluted_oak", S("#8C6B46"), rough=0.42, noise=0.08, bump=0.04)
    m_white_quartz = std._principled("white_quartz_counter", S("#F6F6F3"), rough=0.10, coat=0.8, noise=0.02)
    m_calacatta = std._principled("calacatta_monolith_marble", S("#F2F1ED"), rough=0.10, coat=0.8, noise=0.03)
    m_concrete = std._principled("concrete_micro_cement", S("#9E9FA1"), rough=0.55, noise=0.12, bump=0.05)
    m_warm_walnut = std._principled("warm_walnut_cabinetry", S("#463324"), rough=0.45, noise=0.08, bump=0.04)
    m_steel_black = std._principled("steel_black_matte", S("#1B1C1E"), rough=0.45, noise=0.05)
    m_bronze = std._principled("bronze_reveal_accent", S("#A68050"), rough=0.25, metal=1.0, noise=0.06)
    m_brass = std._principled("brass_hardware", S("#C8A563"), rough=0.22, metal=1.0, noise=0.06)
    m_led_warm = std._principled("led_kickplate_warm", (1.0, 0.94, 0.85), rough=0.3, emis=(1.0, 0.94, 0.84), emis_s=10.0)
    m_pos_screen = std._principled("pos_terminal_screen", S("#08090A"), rough=0.08, coat=1.0)
    m_chrome = std.M("chrome")
    m_stainless = std.M("stainless")
    m_plastic_dark = std.M("black_plastic")

    return dict(
        fluted_oak=m_fluted_oak,
        white_quartz=m_white_quartz,
        calacatta=m_calacatta,
        concrete=m_concrete,
        warm_walnut=m_warm_walnut,
        steel_black=m_steel_black,
        bronze=m_bronze,
        brass=m_brass,
        led_warm=m_led_warm,
        pos_screen=m_pos_screen,
        chrome=m_chrome,
        stainless=m_stainless,
        plastic_dark=m_plastic_dark,
    )

# ---------------------------------------------------------------- Variant 1: Fluted Timber
def build_fluted_timber(x_off, M):
    root = std.root("reception_desk__fluted_timber", loc=(x_off, 0, 0))

    # 1. Main Desk Core Structure
    # 1800 mm wide x 750 mm deep x 1050 mm high (Z = 0.050 to 1.050 m)
    # Recessed plinth kickplate at floor (Z = 0.000 to 0.050 m)
    std.rbox("plinth_recess", (1.720, 0.680, 0.050), (0, 0.000, 0.025), mat=M["steel_black"], parent=root, bev=0.002)

    # LED indirect floor halo strip running along front toe-kick
    std.rbox("kickplate_led_strip", (1.700, 0.010, 0.010), (0, -0.345, 0.045), mat=M["led_warm"], parent=root)

    # Main Carcase Core Box
    std.rbox("desk_core_carcase", (1.760, 0.700, 0.970), (0, 0.000, 0.535), mat=M["fluted_oak"], parent=root, bev=0.010)

    # 2. Architectural Fluted Half-Round Oak Slats (Front curved facade, Y = -0.355 m)
    # 36 vertical half-round slats (radius 12 mm x 970 mm high)
    n_flutes = 36
    w_slat_span = 1.740
    dx_flute = w_slat_span / (n_flutes - 1)
    for fi in range(n_flutes):
        fx = -w_slat_span / 2.0 + fi * dx_flute
        # Subtle gentle curve bow towards front (-Y) in the center
        curve_bow = math.cos(fx / (w_slat_span / 2.0) * math.pi / 2.0) * 0.035
        cyl_axis(f"oak_flute_{fi}", 0.012, 0.970, (fx, -0.350 - curve_bow, 0.535), M["fluted_oak"], root, axis="Z", verts=14, bev=0.001)

    # 3. Client Transaction Counter Shelf (Top parapet at Z = 1.050 m)
    # White quartz transaction shelf: 1800 mm wide x 280 mm deep x 25 mm thick
    std.rbox("quartz_transaction_shelf", (1.800, 0.280, 0.025), (0, -0.220, 1.037), mat=M["white_quartz"], parent=root, bev=0.004)

    # 4. Receptionist Internal Workstation Desk (Z = 0.750 m)
    # 1700 mm wide x 480 mm deep x 25 mm thick
    std.rbox("receptionist_desktop", (1.700, 0.480, 0.025), (0, 0.120, 0.737), mat=M["fluted_oak"], parent=root, bev=0.003)

    # Cable pass-through grommet with brushed nickel cap
    cyl_axis("desk_cable_grommet", 0.035, 0.005, (0.450, 0.180, 0.752), M["stainless"], root, axis="Z", verts=24)

    # Cashier register drawer on right under-desk (Z = 0.620 m)
    std.rbox("cash_drawer_face", (0.380, 0.018, 0.140), (0.450, 0.355, 0.630), mat=M["fluted_oak"], parent=root, bev=0.002)
    std.rbox("cash_drawer_pull", (0.140, 0.010, 0.010), (0.450, 0.366, 0.660), mat=M["brass"], parent=root, bev=0.001)

    # Under-desk computer CPU storage shelf (Left side)
    std.rbox("cpu_shelf_board", (0.280, 0.440, 0.020), (-0.550, 0.120, 0.180), mat=M["fluted_oak"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: Calacatta Monolith
def build_calacatta_monolith(x_off, M):
    root = std.root("reception_desk__calacatta_monolith", loc=(x_off, 0, 0))

    # 1. Monolithic Faceted Calacatta Marble Body
    # 1820 mm wide x 740 mm deep x 1050 mm high
    # Base plinth block (Z = 0.000 to 0.700 m)
    std.rbox("marble_lower_monolith", (1.800, 0.720, 0.700), (0, 0.000, 0.350), mat=M["calacatta"], parent=root, bev=0.008)

    # 2. Brushed Champagne Bronze Shadow Reveal Accent Groove
    # 25 mm high recessed bronze metallic reveal band at Z = 0.700 to 0.725 m
    std.rbox("bronze_shadow_reveal", (1.780, 0.700, 0.025), (0, 0.000, 0.712), mat=M["bronze"], parent=root, bev=0.002)

    # Upper cantilevered transaction block (Z = 0.725 to 1.050 m)
    std.rbox("marble_upper_block", (1.820, 0.740, 0.325), (0, 0.000, 0.887), mat=M["calacatta"], parent=root, bev=0.008)

    # 3. Recessed POS Terminal Bay (Client transaction shelf at X = 0.350 m, Y = -0.220 m)
    # Flush recessed tray for card terminal / payment dock
    std.rbox("pos_bay_recess", (0.240, 0.180, 0.015), (0.350, -0.220, 1.045), mat=M["steel_black"], parent=root, bev=0.002)
    # Contemporary angled POS terminal screen & card slot
    std.rbox("pos_terminal_chassis", (0.160, 0.120, 0.035), (0.350, -0.220, 1.065), mat=M["plastic_dark"], parent=root, bev=0.003, rot=(math.radians(22), 0, 0))
    std.rbox("pos_screen_glass", (0.130, 0.080, 0.002), (0.350, -0.220, 1.082), mat=M["pos_screen"], parent=root, rot=(math.radians(22), 0, 0))

    # 4. Interior Receptionist Desk & Matte Black Cabinetry
    # Desktop surface at Z = 0.750 m
    std.rbox("interior_desk_black", (1.720, 0.480, 0.025), (0, 0.120, 0.737), mat=M["steel_black"], parent=root, bev=0.003)

    # Dual locking cash drawers
    for di, dx in enumerate((-0.350, 0.350)):
        std.rbox(f"drawer_front_blk_{di}", (0.360, 0.018, 0.140), (dx, 0.365, 0.630), mat=M["steel_black"], parent=root, bev=0.002)
        std.rbox(f"drawer_pull_bronze_{di}", (0.140, 0.010, 0.010), (dx, 0.376, 0.660), mat=M["bronze"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 3: Minimal Concrete
def build_minimal_concrete(x_off, M):
    root = std.root("reception_desk__minimal_concrete", loc=(x_off, 0, 0))

    # 1. Cast Architectural Micro-Cement Body Shell
    # 1800 mm wide x 720 mm deep x 960 mm high (concrete parapet top at Z = 0.960 m)
    std.rbox("concrete_body_shell", (1.800, 0.720, 0.940), (0, 0.000, 0.480), mat=M["concrete"], parent=root, bev=0.012)

    # 2. Floating Black Steel Cantilevered Transaction Riser Shelf
    # 1740 mm wide x 260 mm deep x 8 mm thick matte black steel plate at Z = 1.050 m
    # Supported by 4 heavy cylindrical steel standoffs (Ø28 mm x 85 mm high)
    z_steel_top = 1.050
    std.rbox("steel_transaction_plate", (1.740, 0.260, 0.008), (0, -0.220, z_steel_top), mat=M["steel_black"], parent=root, bev=0.001)

    # 4 standoff supports anchored into the concrete top (Z = 0.950 to 1.045 m)
    for so_x in (-0.700, -0.240, 0.240, 0.700):
        cyl_axis(f"standoff_post_{so_x}", 0.014, 0.095, (so_x, -0.220, 0.998), M["steel_black"], root, axis="Z", verts=20, bev=0.001)

    # 3. Warm Walnut Interior Cabinetry
    # Walnut interior desk at Z = 0.750 m (1720 x 480 x 25 mm)
    std.rbox("walnut_working_desk", (1.720, 0.480, 0.025), (0, 0.120, 0.737), mat=M["warm_walnut"], parent=root, bev=0.003)

    # Push-to-open flush walnut cabinet doors beneath desk (Z = 0.150 to 0.700 m)
    for ci, cx in enumerate((-0.550, 0.000, 0.550)):
        std.rbox(f"walnut_door_{ci}", (0.520, 0.018, 0.520), (cx, 0.355, 0.430), mat=M["warm_walnut"], parent=root, bev=0.002)

    # Under-desk dual AC electrical socket module for computers and register
    std.rbox("cashier_socket_plate", (0.004, 0.080, 0.045), (0.852, 0.120, 0.650), mat=M["steel_black"], parent=root, bev=0.001)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building reception_desk (3 variants)...")
    r_fluted   = build_fluted_timber(0.0, M)
    r_monolith = build_calacatta_monolith(2.2, M)
    r_concrete = build_minimal_concrete(4.4, M)
    roots = [r_fluted, r_monolith, r_concrete]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total reception_desk tris across all 3 variants: {total_tris}")

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("reception_desk", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=0.88)
    elapsed = time.time() - t0
    print(f"FINISHED reception_desk: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
