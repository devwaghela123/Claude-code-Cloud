"""AVITOR Standard Kit: villa (Exterior Architecture pack, asset #89).
Luxury residential villas & contemporary tropical modern dwellings.

Variants:
  - contemporary_concrete_villa: 2-storey cantilevered villa facade (10.0 x 8.0 x 7.2 m) in board-formed architectural
                                 concrete, teak wood slat cladding accents, sliding glass doors to ground deck,
                                 cantilevered master suite, rear service yard with AVITOR heat pump pad.
  - traditional_sloped_roof_kerala: Tropical modern Kerala coastal villa module (9.5 x 8.0 x 6.8 m) with 35° pitched
                                    terracotta Mangalore clay tile roof, decorative carved timber eaves, wooden
                                    colonnade verandah (thinnai) with polished granite slab, louvered teak windows.
  - minimalist_glass_pavilion: Modernist single-storey flat-roof glass villa pavilion (10.0 x 7.5 x 4.2 m) with ultra-thin
                               steel fascia overhang, floor-to-ceiling slim-profile glass curtain walls, polished
                               terrazzo floor extending to terrace, integrated roof rainwater scuppers.

Real dimensions:
  - contemporary_concrete_villa: 10000 x 8000 x 7200 mm.
  - traditional_sloped_roof_kerala: 9500 x 8000 x 6800 mm.
  - minimalist_glass_pavilion: 10000 x 7500 x 4200 mm.
  - Standards: Contemporary Luxury Residential Architecture, Traditional Kerala Vastu & Tropical Modernism.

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
    m_concrete_board  = std._principled("concrete_board_formed",      S("#7E8286"), rough=0.78, noise=0.15, bump=0.15)
    m_teak_slats      = std._principled("wood_teak_slat_cladding",    S("#7A4B2A"), rough=0.45, noise=0.08)
    m_clay_tiles      = std._principled("clay_tile_terracotta_roof",  S("#B04B2F"), rough=0.65, noise=0.12, bump=0.15)
    m_carved_teak     = std._principled("wood_carved_kerala_timber",  S("#563018"), rough=0.50, noise=0.08)
    m_black_granite   = std._principled("granite_polished_black",     S("#121314"), rough=0.08, coat=0.90)
    m_glass_clear     = std._principled("glass_architectural_clear",  (1, 1, 1), rough=0.02, trans=0.96, ior=1.52)
    m_steel_fascia    = std._principled("steel_fascia_blackened",     S("#18191B"), rough=0.38, metal=0.85)
    m_terrazzo        = std._principled("terrazzo_terrace_polished",  S("#DEDAD0"), rough=0.14, coat=0.85)
    m_avitor_hp       = std._principled("avitor_outdoor_heat_pump",   S("#D6D3CB"), rough=0.42, noise=0.06)
    m_led_soffit      = std._principled("led_soffit_cove_warm",       (1.0, 0.90, 0.70), rough=0.2, emis=(1.0, 0.90, 0.70), emis_s=12.0)
    m_deck_timber     = std._principled("wood_decking_nautical_plank",S("#825434"), rough=0.52, noise=0.08)
    m_frame_dark      = std._principled("window_frame_charcoal",      S("#1A1C1E"), rough=0.40)

    return dict(
        concrete_board=m_concrete_board,
        teak_slats=m_teak_slats,
        clay_tiles=m_clay_tiles,
        carved_teak=m_carved_teak,
        black_granite=m_black_granite,
        glass_clear=m_glass_clear,
        steel_fascia=m_steel_fascia,
        terrazzo=m_terrazzo,
        avitor_hp=m_avitor_hp,
        led_soffit=m_led_soffit,
        deck_timber=m_deck_timber,
        frame_dark=m_frame_dark,
    )

# ---------------------------------------------------------------- Variant 1: Contemporary Concrete Villa
def build_contemporary_concrete(x_off, M):
    root = std.root("villa__contemporary_concrete_villa", loc=(x_off, 0, 0))

    # Envelope: 10.0 x 8.0 x 7.2 m (2 storeys, cantilevered massing)
    # 1. Ground Level Timber Deck Terrace (10.0 x 3.0 x 0.15 m at Y = -2.5 to -5.5 m)
    std.rbox("ground_deck_terrace", (10.000, 3.000, 0.150), (0, -4.000, 0.075), mat=M["deck_timber"], parent=root, bev=0.010)

    # 2. Ground Floor Living Pavilion (10.0 x 6.5 x 3.4 m, Z = 0.150 to 3.550 m)
    # Board-formed concrete rear and side structural shear walls
    std.rbox("gf_rear_concrete_wall", (10.000, 0.300, 3.400), (0, 2.350, 1.850), mat=M["concrete_board"], parent=root, bev=0.020)
    std.rbox("gf_left_concrete_wall", (0.300, 5.000, 3.400), (-4.850, 0.000, 1.850), mat=M["concrete_board"], parent=root, bev=0.020)
    # Floor-to-Ceiling Massive Sliding Glass Doors (Full front facade Y = -2.500 m)
    std.rbox("gf_sliding_glass_doors", (9.400, 0.040, 3.200), (0, -2.500, 1.750), mat=M["glass_clear"], parent=root)
    # Slim Dark Framing Mullions
    for mx in (-3.100, 0.000, 3.100):
        std.rbox(f"gf_glass_mullion_{mx}", (0.060, 0.080, 3.200), (mx, -2.500, 1.750), mat=M["frame_dark"], parent=root)

    # 3. Cantilevered Second-Floor Master Suite (Projecting 1.8 m forward, Z = 3.550 to 7.000 m)
    # Massive Cantilever Floor Slab (10.0 x 7.0 x 0.30 m, reaching Y = -4.300 m)
    std.rbox("ff_cantilever_slab", (10.000, 7.000, 0.300), (0, -0.800, 3.700), mat=M["concrete_board"], parent=root, bev=0.025, seg=3)
    # Recessed LED Soffit Downlight Cove under cantilever overhang
    std.rbox("cantilever_led_strip", (9.400, 0.040, 0.020), (0, -4.100, 3.540), mat=M["led_soffit"], parent=root)

    # Upper Master Suite Volume (Left side board-formed concrete, right side teak slat cladding)
    std.rbox("ff_concrete_wing_left", (4.800, 6.000, 3.200), (-2.400, -0.500, 5.450), mat=M["concrete_board"], parent=root, bev=0.025)
    std.rbox("ff_teak_wing_right",    (4.800, 6.000, 3.200), ( 2.400, -0.500, 5.450), mat=M["teak_slats"], parent=root, bev=0.020)
    # Individual vertical teak architectural louvres
    for ti in range(12):
        tx = 0.200 + ti * 0.380
        std.rbox(f"teak_slat_fin_{ti}", (0.040, 0.120, 3.160), (tx, -3.520, 5.450), mat=M["teak_slats"], parent=root, bev=0.005)

    # Upper Master Bedroom Ribbon Window & Glass Balcony
    std.rbox("ff_ribbon_window", (4.400, 0.030, 1.800), (-2.400, -3.510, 5.600), mat=M["glass_clear"], parent=root)
    # Cantilevered Upper Glass Balustrade (Frameless glass)
    std.rbox("ff_glass_balustrade", (4.400, 0.016, 1.050), (-2.400, -4.200, 4.375), mat=M["glass_clear"], parent=root)

    # Upper Roof Flat Slab with Parapet (Z = 7.050 to 7.350 m)
    std.rbox("roof_concrete_slab", (10.200, 7.200, 0.300), (0, -0.800, 7.200), mat=M["concrete_board"], parent=root, bev=0.020)

    # 4. Rear Service Yard with AVITOR Commercial Domestic Heat Pump Outdoor Unit
    # Concrete equipment pad in rear yard (X = 3.500 m, Y = 3.200 m)
    std.rbox("avitor_equipment_pad", (1.600, 1.000, 0.150), (3.500, 3.200, 0.075), mat=M["concrete_board"], parent=root, bev=0.010)
    # AVITOR Heat Pump Cabinet (1.2 x 0.5 x 1.4 m)
    std.rbox("avitor_hp_cabinet", (1.200, 0.500, 1.350), (3.500, 3.200, 0.825), mat=M["avitor_hp"], parent=root, bev=0.015)
    # Twin Fan Cowls on AVITOR Outdoor Unit
    for fi, fz in enumerate((0.550, 1.150)):
        cyl_axis(f"avitor_fan_ring_{fi}", 0.240, 0.040, (3.500, 3.460, fz), mat=M["frame_dark"], parent=root, axis="Y", verts=24)

    # Port
    p_hp = bpy.data.objects.new("PORT_avitor_heat_pump_pad", None)
    p_hp.empty_display_type = "PLAIN_AXES"; p_hp.location = (3.500, 3.200, 0.825)
    std._link(p_hp, root)

    return root

# ---------------------------------------------------------------- Variant 2: Traditional Sloped Roof Kerala
def build_traditional_kerala(x_off, M):
    root = std.root("villa__traditional_sloped_roof_kerala", loc=(x_off, 0, 0))

    # Envelope: 9.5 x 8.0 x 6.8 m (Tropical coastal modern vernacular dwelling)
    # 1. Raised Granite Plinth & Verandah Thinnai (Z = 0.0 to 0.450 m)
    # Poured Laterite / Plaster Plinth Base
    std.rbox("kerala_plinth_base", (9.500, 8.000, 0.450), (0, 0.000, 0.225), mat=M["concrete_board"], parent=root, bev=0.015)
    # Polished Black Granite Verandah Seating Slab (Thinnai ledge along front: 9.0 x 1.6 x 0.05 m)
    std.rbox("thinnai_granite_slab", (9.200, 1.800, 0.050), (0, -3.000, 0.475), mat=M["black_granite"], parent=root, bev=0.008)

    # 2. Traditional Wooden Colonnade (6 Sculpted Carved Teak Pillars along front verandah)
    for pi in range(6):
        px = -4.000 + pi * 1.600
        # Pillar base block
        std.rbox(f"kerala_col_base_{pi}", (0.280, 0.280, 0.120), (px, -3.600, 0.560), mat=M["carved_teak"], parent=root, bev=0.008)
        # Tapered fluted wood shaft (Ø160 mm to Ø120 mm)
        cyl_axis(f"kerala_col_shaft_{pi}", 0.075, 2.300, (px, -3.600, 1.770), mat=M["carved_teak"], parent=root, axis="Z", verts=20, bev=0.004)
        # Carved Corinthian/Temple timber capital bracket
        std.rbox(f"kerala_col_capital_{pi}", (0.340, 0.340, 0.160), (px, -3.600, 3.000), mat=M["carved_teak"], parent=root, bev=0.010)

    # Overhead Heavy Carved Timber Verandah Beam
    std.rbox("verandah_header_beam", (9.200, 0.240, 0.280), (0, -3.600, 3.220), mat=M["carved_teak"], parent=root, bev=0.010)

    # 3. Main Enclosed Living Walls (Y = -2.000 to +3.600 m, Z = 0.450 to 3.400 m)
    std.rbox("kerala_wall_body", (8.800, 5.400, 2.950), (0, 0.800, 1.925), mat=M["concrete_board"], parent=root, bev=0.020)
    # Louvered Teak Wood Windows & Traditional Brass-Studded Central Double Door
    std.rbox("kerala_central_door", (1.400, 0.080, 2.200), (0, -1.910, 1.550), mat=M["carved_teak"], parent=root, bev=0.008)
    for wx in (-2.600, 2.600):
        # Louvered window shutter frame
        std.rbox(f"louvered_window_{wx}", (1.200, 0.060, 1.400), (wx, -1.910, 1.800), mat=M["carved_teak"], parent=root, bev=0.006)

    # 4. 35° Pitched Sloped Roof Clad in Terracotta Mangalore Clay Tiles (Z = 3.360 to 6.800 m)
    # Roof timber truss gable volume
    std.rbox("roof_timber_truss_mass", (9.800, 8.400, 0.400), (0, -0.400, 3.560), mat=M["carved_teak"], parent=root, bev=0.020)
    # Sloped Terracotta Mangalore Clay Tile Roof Pyramidal/Hip Canopy
    # Front Pitch Slope (35 degrees)
    std.rbox("roof_clay_pitch_front", (10.000, 4.400, 0.120), (0, -2.000, 4.900), mat=M["clay_tiles"], parent=root,
             rot=(math.radians(35), 0, 0), bev=0.015)
    # Rear Pitch Slope
    std.rbox("roof_clay_pitch_rear",  (10.000, 4.400, 0.120), (0,  1.200, 4.900), mat=M["clay_tiles"], parent=root,
             rot=(math.radians(-35), 0, 0), bev=0.015)
    # Clay Ridge Tile Cap along Apex (Z = 6.200 m)
    cyl_axis("roof_ridge_cap", 0.090, 9.800, (0, -0.400, 6.200), mat=M["clay_tiles"], parent=root, axis="X", verts=24)

    # Decorative Carved Wooden Eaves / Bargeboards along Front Roof Line
    std.rbox("carved_timber_fascia_eaves", (10.200, 0.040, 0.220), (0, -3.950, 3.650), mat=M["carved_teak"], parent=root, bev=0.006)

    return root

# ---------------------------------------------------------------- Variant 3: Minimalist Glass Pavilion
def build_minimalist_pavilion(x_off, M):
    root = std.root("villa__minimalist_glass_pavilion", loc=(x_off, 0, 0))

    # Envelope: 10.0 x 7.5 x 4.2 m (Miesian modernist glass pavilion)
    # 1. Seamless Polished Terrazzo Podium Platform (10.0 x 7.5 x 0.20 m at Z = 0.0 to 0.200 m)
    std.rbox("pavilion_terrazzo_podium", (10.000, 7.500, 0.200), (0, 0, 0.100), mat=M["terrazzo"], parent=root, bev=0.012, seg=3)

    # 2. Ultra-Thin Steel Fascia Overhang Roof (10.4 x 7.9 x 0.24 m at Z = 3.900 to 4.140 m)
    std.rbox("pavilion_roof_slab", (10.400, 7.900, 0.240), (0, 0, 4.020), mat=M["steel_fascia"], parent=root, bev=0.010, seg=3)
    # Perimeter Recessed Shadow Gap & Integrated Rainwater Scuppers
    std.rbox("roof_shadow_gap", (10.360, 7.860, 0.030), (0, 0, 3.890), mat=M["steel_fascia"], parent=root)

    # 3. 8 Slender Blackened Structural Steel Cruciform Columns (Mies van der Rohe style columns)
    for cx in (-4.200, -1.400, 1.400, 4.200):
        for cy in (-3.000, 3.000):
            # Cruciform cross steel profile
            std.rbox(f"cruciform_col_x_{cx}_{cy}", (0.120, 0.024, 3.700), (cx, cy, 2.050), mat=M["steel_fascia"], parent=root)
            std.rbox(f"cruciform_col_y_{cx}_{cy}", (0.024, 0.120, 3.700), (cx, cy, 2.050), mat=M["steel_fascia"], parent=root)

    # 4. Floor-to-Ceiling Ultra-Clear Glass Curtain Walls (Set back 0.8 m inside columns)
    # Front Glass Wall (8.4 x 0.024 x 3.7 m)
    std.rbox("pavilion_glass_front", (8.400, 0.024, 3.700), (0, -2.200, 2.050), mat=M["glass_clear"], parent=root)
    # Rear Glass Wall
    std.rbox("pavilion_glass_rear",  (8.400, 0.024, 3.700), (0,  2.200, 2.050), mat=M["glass_clear"], parent=root)
    # Side Glass Walls
    std.rbox("pavilion_glass_left",  (0.024, 4.400, 3.700), (-4.200, 0, 2.050), mat=M["glass_clear"], parent=root)
    std.rbox("pavilion_glass_right", (0.024, 4.400, 3.700), ( 4.200, 0, 2.050), mat=M["glass_clear"], parent=root)

    # 5. Interior Freestanding Core Partition in Teak Slats (Private bath/utility core)
    std.rbox("interior_teak_core", (3.200, 2.200, 3.200), (0, 0, 1.800), mat=M["teak_slats"], parent=root, bev=0.015)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building villa (3 variants)...")
    r_concrete = build_contemporary_concrete(0.0, M)
    r_kerala   = build_traditional_kerala(14.0, M)
    r_pavilion = build_minimalist_pavilion(28.0, M)
    roots = [r_concrete, r_kerala, r_pavilion]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total villa tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("villa", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.65)
    elapsed = time.time() - t0
    print(f"FINISHED villa: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
