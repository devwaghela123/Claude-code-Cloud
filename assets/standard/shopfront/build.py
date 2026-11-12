"""AVITOR Standard Kit: shopfront (Exterior Architecture pack, asset #88).
Commercial retail shopfront facades & market street entrances.

Variants:
  - ground_floor_glass_retail_awning: Modern retail boutique facade (6.0 x 1.6 x 4.0 m) with frameless tempered glass
                                      display windows, commercial push-pull entrance door, matte black steel transom,
                                      retractable forest green canvas awning, illuminated brand fascia lightbox, granite step.
  - shutter_front_commercial_row: Traditional Indian street market shopfront (4.5 x 1.4 x 3.6 m) with heavy galvanized
                                  rolling shutter partially rolled up to 2.1 m, overhead coil hood box, padlock hasps,
                                  green marble tile dado pillars, folding wicket door, concrete step.
  - contemporary_boutique_facade: Minimalist luxury retail shopfront (6.0 x 1.5 x 4.2 m) in fluted Roman travertine stone
                                  cladding, bronze-anodized aluminium pivot door with full-height timber pull, acoustic
                                  display window with spotlight podium, concealed LED channel letter slot header.

Real dimensions:
  - ground_floor_glass_retail_awning: 6000 x 1600 x 4000 mm.
  - shutter_front_commercial_row: 4500 x 1400 x 3600 mm.
  - contemporary_boutique_facade: 6000 x 1500 x 4200 mm.
  - Standards: Commercial Retail Shopfront Architecture, Indian Bazaar Market Shutter Standards.

Origin: (0, 0, 0) at ground entrance centre. Front faces -Y.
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
    m_travertine    = std._principled("travertine_roman_fluted",    S("#D6D0C2"), rough=0.55, noise=0.08, bump=0.08)
    m_awning_green  = std._principled("canvas_awning_forest_green", S("#1C4226"), rough=0.85, noise=0.06)
    m_galv_shutter  = std._principled("steel_galvanized_shutter",   S("#9EA2A6"), rough=0.35, metal=1.0, noise=0.06)
    m_marble_green  = std._principled("marble_udaipur_green_tile",  S("#163826"), rough=0.12, coat=0.80, noise=0.06)
    m_bronze_alum   = std._principled("alum_anodized_bronze",       S("#584432"), rough=0.30, metal=0.85, noise=0.03)
    m_teak_handle   = std._principled("wood_teak_oiled_pull",       S("#804E2C"), rough=0.40, noise=0.06)
    m_glass_display = std._principled("glass_retail_clear",         (1, 1, 1), rough=0.02, trans=0.96, ior=1.52)
    m_granite_step  = std._principled("granite_flamed_pavement",    S("#54565A"), rough=0.80, noise=0.10)
    m_concrete_base = std._principled("concrete_shop_threshold",    S("#787B80"), rough=0.82, noise=0.10)
    m_fascia_lit    = std._principled("signage_fascia_lightbox",    (1.0, 0.98, 0.92), rough=0.3, emis=(1.0, 0.98, 0.92), emis_s=10.0)
    m_led_letter    = std._principled("led_channel_letter_warm",    (1.0, 0.90, 0.70), rough=0.2, emis=(1.0, 0.90, 0.70), emis_s=14.0)
    m_transom_black = std._principled("steel_transom_matte_black",  S("#1A1B1C"), rough=0.42)
    m_podium_white  = std._principled("display_podium_satin_white", S("#F6F6F4"), rough=0.25)
    m_chrome        = std.M("chrome")

    return dict(
        travertine=m_travertine,
        awning_green=m_awning_green,
        galv_shutter=m_galv_shutter,
        marble_green=m_marble_green,
        bronze_alum=m_bronze_alum,
        teak_handle=m_teak_handle,
        glass_display=m_glass_display,
        granite_step=m_granite_step,
        concrete_base=m_concrete_base,
        fascia_lit=m_fascia_lit,
        led_letter=m_led_letter,
        transom_black=m_transom_black,
        podium_white=m_podium_white,
        chrome=m_chrome,
    )

# ---------------------------------------------------------------- Variant 1: Ground Floor Glass Retail Awning
def build_glass_retail_awning(x_off, M):
    root = std.root("shopfront__ground_floor_glass_retail_awning", loc=(x_off, 0, 0))

    # Envelope: 6.0 x 1.6 x 4.0 m
    # 1. Flamed Granite Sidewalk Threshold Step (6.0 x 0.6 x 0.15 m at Z = 0.0 to 0.150 m)
    std.rbox("sidewalk_granite_step", (6.000, 0.600, 0.150), (0, -0.300, 0.075), mat=M["granite_step"], parent=root, bev=0.010)

    # 2. Structural Wall Pier Enclosure (Rear wall plane at Y = 0.000 m)
    # Side Masonry Piers (Left & Right columns)
    std.rbox("retail_pier_left",  (0.400, 0.400, 3.850), (-2.800, 0.000, 2.075), mat=M["transom_black"], parent=root, bev=0.015)
    std.rbox("retail_pier_right", (0.400, 0.400, 3.850), ( 2.800, 0.000, 2.075), mat=M["transom_black"], parent=root, bev=0.015)

    # 3. Transom Beam & Frameless Glass Display Windows (Z = 0.150 to 3.000 m)
    # Heavy Matte Black Steel Transom Header Beam (5.2 x 0.16 x 0.20 m at Z = 3.000 m)
    std.rbox("transom_header_beam", (5.200, 0.160, 0.200), (0, -0.050, 2.900), mat=M["transom_black"], parent=root, bev=0.008)

    # Left Large Display Window (2.6 m wide x 2.65 m high frameless tempered glass)
    std.rbox("display_window_glass_l", (2.560, 0.020, 2.650), (-1.300, -0.050, 1.475), mat=M["glass_display"], parent=root)
    # Bottom glass clamp channel
    std.rbox("glass_base_shoe_l", (2.560, 0.060, 0.080), (-1.300, -0.050, 0.190), mat=M["transom_black"], parent=root, bev=0.003)

    # Commercial Push-Pull Glass Entrance Door on Right (1.1 m wide x 2.65 m high at X = 0.950 m)
    std.rbox("entrance_door_glass", (1.060, 0.016, 2.600), (0.950, -0.050, 1.450), mat=M["glass_display"], parent=root)
    # Door top/bottom stainless rails
    std.rbox("door_top_rail", (1.060, 0.045, 0.080), (0.950, -0.050, 2.710), mat=M["chrome"], parent=root, bev=0.003)
    std.rbox("door_bot_rail", (1.060, 0.045, 0.120), (0.950, -0.050, 0.210), mat=M["chrome"], parent=root, bev=0.003)
    # Tubular Stainless Steel D-Pull Handle (Pair on glass door)
    cyl_axis("door_pull_handle_v", 0.014, 0.800, (1.400, -0.085, 1.300), mat=M["chrome"], parent=root, axis="Z", verts=16)
    cyl_axis("door_pull_stalk_t",  0.010, 0.050, (1.400, -0.060, 1.650), mat=M["chrome"], parent=root, axis="Y", verts=12)
    cyl_axis("door_pull_stalk_b",  0.010, 0.050, (1.400, -0.060, 0.950), mat=M["chrome"], parent=root, axis="Y", verts=12)

    # Fixed Right Sidelight Glass (0.8 m wide)
    std.rbox("sidelight_glass_r", (0.800, 0.020, 2.650), (2.100, -0.050, 1.475), mat=M["glass_display"], parent=root)
    std.rbox("sidelight_base_shoe", (0.800, 0.060, 0.080), (2.100, -0.050, 0.190), mat=M["transom_black"], parent=root, bev=0.003)

    # 4. Interior Display Podium & Feature Mannequin Stand (visible through left window)
    std.rbox("interior_display_podium", (1.200, 0.600, 0.400), (-1.300, 0.350, 0.350), mat=M["podium_white"], parent=root, bev=0.008)

    # 5. Dedicated Illuminated Brand Signage Fascia Lightbox (5.2 x 0.2 x 0.7 m at Z = 3.000 to 3.700 m)
    std.rbox("fascia_lightbox_frame", (5.200, 0.180, 0.700), (0, -0.050, 3.350), mat=M["transom_black"], parent=root, bev=0.008)
    std.rbox("fascia_lightbox_face",  (5.080, 0.010, 0.620), (0, -0.145, 3.350), mat=M["fascia_lit"], parent=root)

    # 6. Retractable Forest Green Canvas Awning (Mounted at Z = 3.000 m, projecting 1.4 m to Y = -1.450 m)
    # Awning Fabric Wedge Slope
    std.rbox("canvas_awning_sloped", (5.000, 1.300, 0.040), (0, -0.750, 2.750), mat=M["awning_green"], parent=root,
             rot=(math.radians(18), 0, 0), bev=0.010)
    # Front Scalloped Awning Valance Drop
    std.rbox("awning_valance_drop", (5.000, 0.020, 0.220), (0, -1.380, 2.450), mat=M["awning_green"], parent=root, bev=0.005)
    # Black Anodized Folding Scissor Support Arms
    for ax in (-2.300, 2.300):
        std.rbox(f"awning_scissor_arm_{ax}", (0.035, 1.250, 0.035), (ax, -0.700, 2.650), mat=M["transom_black"], parent=root,
                 rot=(math.radians(18), 0, 0), bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 2: Shutter-Front Commercial Row
def build_shutter_front_row(x_off, M):
    root = std.root("shopfront__shutter_front_commercial_row", loc=(x_off, 0, 0))

    # Envelope: 4.5 x 1.4 x 3.6 m (Traditional Indian street bazaar shopfront)
    # 1. Poured Concrete Threshold Step (4.5 x 0.5 x 0.20 m at Z = 0.0 to 0.200 m)
    std.rbox("bazaar_concrete_step", (4.500, 0.500, 0.200), (0, -0.250, 0.100), mat=M["concrete_base"], parent=root, bev=0.012)

    # 2. Side Masonry Pillars Clad in Polished Udaipur Green Marble Tile Dado (Z = 0.200 to 3.600 m)
    for px in (-2.050, 2.050):
        # Upper Plaster Pillar (Z = 1.400 to 3.600 m)
        std.rbox(f"pillar_upper_plaster_{px}", (0.400, 0.400, 2.200), (px, 0.000, 2.500), mat=M["concrete_base"], parent=root, bev=0.015)
        # Lower Green Marble Tile Dado (Z = 0.200 to 1.400 m, height 1.2 m)
        std.rbox(f"pillar_marble_dado_{px}", (0.420, 0.420, 1.200), (px, 0.000, 0.800), mat=M["marble_green"], parent=root, bev=0.008)
        # Vertical Shutter Guide Channel (Heavy steel U-channel on inner pillar face)
        ch_x = px + (0.210 if px < 0 else -0.210)
        std.rbox(f"shutter_guide_channel_{px}", (0.040, 0.080, 2.800), (ch_x, -0.050, 1.600), mat=M["galv_shutter"], parent=root, bev=0.002)

    # 3. Overhead Rolling Shutter Hood / Coil Box (4.1 x 0.45 x 0.45 m at Z = 3.100 to 3.550 m)
    std.rbox("shutter_hood_box", (4.100, 0.450, 0.450), (0, -0.050, 3.325), mat=M["galv_shutter"], parent=root, bev=0.015, seg=3)
    # Painted Shop Signboard on Hood Fascia
    std.rbox("shutter_hood_signboard", (3.900, 0.015, 0.380), (0, -0.280, 3.325), mat=M["marble_green"], parent=root, bev=0.005)

    # 4. Galvanized Steel Rolling Shutter (Partially rolled up to 2.1 m clear opening, Z = 2.100 to 3.100 m)
    # Corrugated Slats (1.0 m visible rolled curtain)
    std.rbox("shutter_curtain_slats", (3.700, 0.025, 1.000), (0, -0.050, 2.600), mat=M["galv_shutter"], parent=root, bev=0.004)
    # Heavy Bottom Steel Angle Stiffener Bar (75 x 75 x 6 mm angle bar at Z = 2.100 m)
    std.rbox("shutter_bottom_angle_bar", (3.720, 0.075, 0.075), (0, -0.050, 2.135), mat=M["galv_shutter"], parent=root, bev=0.003)

    # Heavy Central & Side Padlock Hasps & Locking Lugs
    for hx in (-1.400, 0.000, 1.400):
        std.rbox(f"padlock_hasp_lug_{hx}", (0.040, 0.060, 0.080), (hx, -0.090, 2.135), mat=M["chrome"], parent=root, bev=0.003)
        # Padlock shackle loop
        std.torus(f"padlock_loop_{hx}", 0.020, 0.005, (hx, -0.110, 2.100), mat=M["chrome"], parent=root)

    # 5. Built-In Folding Small Pedestrian Wicket Door inside Shutter (for night access)
    std.rbox("wicket_door_outline", (0.750, 0.035, 1.600), (-1.100, -0.050, 1.300), mat=M["galv_shutter"], parent=root, bev=0.004)
    # Wicket door handle & keyhole
    std.rbox("wicket_handle", (0.025, 0.040, 0.120), (-0.780, -0.075, 1.150), mat=M["chrome"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 3: Contemporary Boutique Facade
def build_contemporary_boutique(x_off, M):
    root = std.root("shopfront__contemporary_boutique_facade", loc=(x_off, 0, 0))

    # Envelope: 6.0 x 1.5 x 4.2 m (Minimalist luxury flagship retail facade)
    # 1. Honed Fluted Roman Travertine Stone Wall Cladding (Z = 0.0 to 4.200 m)
    # Left Massive Travertine Pier (1.8 m wide x 0.4 m deep x 4.2 m high)
    std.rbox("travertine_pier_left", (1.800, 0.350, 4.200), (-2.100, 0.000, 2.100), mat=M["travertine"], parent=root, bev=0.020, seg=3)
    # Fluted relief grooves on travertine pier
    for gi in range(8):
        gx = -2.800 + gi * 0.200
        std.rbox(f"travertine_flute_{gi}", (0.040, 0.020, 4.100), (gx, -0.180, 2.100), mat=M["travertine"], parent=root, bev=0.004)

    # Right Travertine Pier (0.8 m wide)
    std.rbox("travertine_pier_right", (0.800, 0.350, 4.200), (2.600, 0.000, 2.100), mat=M["travertine"], parent=root, bev=0.020, seg=3)

    # Top Travertine Architectural Header Beam (Z = 3.600 to 4.200 m)
    std.rbox("travertine_header_beam", (3.400, 0.350, 0.600), (0.500, 0.000, 3.900), mat=M["travertine"], parent=root, bev=0.015)
    # Concealed Brand LED Back-Lit Channel Letter Slot Reveal
    std.rbox("led_channel_letter_slot", (2.800, 0.030, 0.120), (0.500, -0.170, 3.880), mat=M["led_letter"], parent=root)

    # 2. Large Acoustic Structural Glass Display Window (2.2 m wide x 3.4 m high at X = -0.100 m)
    std.rbox("boutique_glass_pane", (2.160, 0.024, 3.400), (-0.100, -0.050, 1.800), mat=M["glass_display"], parent=root)
    # Recessed Interior Spotlight Display Box / Minimalist Cube Podium
    std.rbox("boutique_display_podium", (0.800, 0.800, 0.500), (-0.100, 0.500, 0.250), mat=M["podium_white"], parent=root, bev=0.005)

    # 3. Bronze-Anodized Aluminum Pivot Entrance Door (1.2 m wide x 3.4 m high at X = 1.600 m)
    # Outer Bronze Pivot Frame
    std.rbox("bronze_pivot_door_leaf", (1.160, 0.065, 3.360), (1.600, -0.050, 1.780), mat=M["bronze_alum"], parent=root, bev=0.006)
    # Full-Height Natural Oiled Teak Wood Vertical Pull Handle (Ø35 mm x 2.4 m tall)
    cyl_axis("teak_vertical_pull_handle", 0.018, 2.400, (1.100, -0.110, 1.700), mat=M["teak_handle"], parent=root, axis="Z", verts=20, bev=0.003)
    # Bronze mounting standoffs
    for sz in (0.600, 1.700, 2.800):
        cyl_axis(f"handle_standoff_{sz}", 0.012, 0.050, (1.100, -0.080, sz), mat=M["bronze_alum"], parent=root, axis="Y", verts=12)

    # Concealed Floor Pivot Hinge Unit (Floor level)
    cyl_axis("floor_pivot_hinge", 0.040, 0.025, (2.100, -0.050, 0.012), mat=M["chrome"], parent=root, axis="Z", verts=20)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building shopfront (3 variants)...")
    r_awning   = build_glass_retail_awning(0.0, M)
    r_shutter  = build_shutter_front_row(7.5, M)
    r_boutique = build_contemporary_boutique(15.0, M)
    roots = [r_awning, r_shutter, r_boutique]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total shopfront tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("shopfront", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED shopfront: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
