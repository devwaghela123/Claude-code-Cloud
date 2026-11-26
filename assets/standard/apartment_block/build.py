"""AVITOR Standard Kit: apartment_block (Exterior Architecture pack, asset #87).
Residential apartment block modules & urban housing towers.

Variants:
  - indian_midrise_4floor_balconies: 4-storey Indian residential apartment block (~12 m wide x 9 m deep x 14.5 m tall)
                                     with cantilevered balconies, metal railings, external AC outdoor unit ledges with
                                     louvred screens, terracotta/warm white textured plaster, exposed PVC downpipes,
                                     parapet roof terrace with water tank plinth.
  - gated_community_tower_podium: Contemporary urban podium apartment section (~12 m wide x 9.5 m deep x 15.5 m tall)
                                  with double-glazed bronze-tinted glass curtain wall, aluminium composite panel (ACP)
                                  champagne bronze fins, cantilevered corner balconies with structural glass balustrades,
                                  ground floor double-height entrance canopy with LED slot lighting.
  - suburban_stilt_plus_4: Typical Indian suburban stilt-plus-4 residential building (~11 m wide x 9 m deep x 15 m tall)
                           with ground floor open stilt parking bays (columns with yellow reflective safety stripes,
                           paver block floor), 4 upper residential floors with bay windows, security grilles, utility
                           balcony with washing machine niche, overhead water tank tower.

Real dimensions:
  - indian_midrise_4floor_balconies: 12000 x 9200 x 14500 mm.
  - gated_community_tower_podium: 12000 x 9600 x 15500 mm.
  - suburban_stilt_plus_4: 11000 x 9200 x 15200 mm.
  - Standards: National Building Code of India (NBC 2016), IS 456 Plain and Reinforced Concrete.

Origin: (0, 0, 0) at ground floor centre. Front faces -Y.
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
    m_plaster_white   = std._principled("plaster_textured_warm_white", S("#EDEAE2"), rough=0.75, noise=0.12, bump=0.10)
    m_plaster_terra   = std._principled("plaster_accent_terracotta",   S("#B85A3C"), rough=0.70, noise=0.10, bump=0.08)
    m_acp_bronze      = std._principled("acp_champagne_bronze",       S("#9A7D60"), rough=0.28, metal=0.85, noise=0.04)
    m_glass_bronze    = std._principled("glass_curtain_bronze_tint",   (0.95, 0.85, 0.75), rough=0.04, trans=0.88, ior=1.54)
    m_glass_balustrade= std._principled("glass_structural_balustrade", (0.95, 0.98, 1.0), rough=0.02, trans=0.95, ior=1.52)
    m_concrete        = std._principled("concrete_stilt_columns",      S("#76797E"), rough=0.82, noise=0.15, bump=0.12)
    m_pavers          = std._principled("concrete_paver_blocks",       S("#84878C"), rough=0.85, noise=0.12)
    m_metal_railing   = std._principled("steel_powder_dark_railing",   S("#222426"), rough=0.40)
    m_ac_louver       = std._principled("aluminum_ac_louver_grille",   S("#44484C"), rough=0.45)
    m_hdpe_tank       = std._principled("hdpe_water_tank_black",       S("#161718"), rough=0.50)
    m_pvc_pipe        = std._principled("pvc_downpipe_grey",           S("#82868A"), rough=0.35)
    m_led_strip       = std._principled("led_architectural_slot",      (1.0, 0.95, 0.85), rough=0.2, emis=(1.0, 0.95, 0.85), emis_s=12.0)
    m_hazard_yellow   = std._principled("safety_hazard_yellow",        S("#D4A210"), rough=0.40, emis=S("#D4A210"), emis_s=2.0)
    m_frame_dark      = std._principled("window_frame_charcoal",       S("#1A1C1E"), rough=0.40)

    return dict(
        plaster_white=m_plaster_white,
        plaster_terra=m_plaster_terra,
        acp_bronze=m_acp_bronze,
        glass_bronze=m_glass_bronze,
        glass_balustrade=m_glass_balustrade,
        concrete=m_concrete,
        pavers=m_pavers,
        metal_railing=m_metal_railing,
        ac_louver=m_ac_louver,
        hdpe_tank=m_hdpe_tank,
        pvc_pipe=m_pvc_pipe,
        led_strip=m_led_strip,
        hazard_yellow=m_hazard_yellow,
        frame_dark=m_frame_dark,
    )

# ---------------------------------------------------------------- Variant 1: Indian Midrise 4-Floor Balconies
def build_indian_midrise(x_off, M):
    root = std.root("apartment_block__indian_midrise_4floor_balconies", loc=(x_off, 0, 0))

    # Envelope: 12.0 x 9.0 x 14.5 m (4 floors, floor-to-floor H = 3.2 m, roof parapet H = 1.0 m, total H = 14.5 m)
    # 1. Main Structural Concrete / Plaster Building Mass
    std.rbox("bldg_main_mass", (12.000, 8.800, 13.500), (0, 0.200, 6.750), mat=M["plaster_white"], parent=root, bev=0.040, seg=3)
    # Ground Floor Plinth Base Course (Z = 0.0 to 0.600 m)
    std.rbox("bldg_ground_plinth", (12.200, 9.000, 0.600), (0, 0.200, 0.300), mat=M["concrete"], parent=root, bev=0.020)

    # Architectural Terracotta Feature Vertical Panels (Flanking the central facade)
    for tx in (-4.200, 4.200):
        std.rbox(f"terracotta_vertical_stripe_{tx}", (1.400, 0.060, 13.200), (tx, -4.230, 7.200), mat=M["plaster_terra"], parent=root, bev=0.015)

    # 2. 4 Levels of Cantilevered Front Balconies (Floors 1, 2, 3, 4 at Z = 3.2, 6.4, 9.6, 12.8 m)
    for fl in range(1, 5):
        fz = fl * 3.200
        # Left Balcony Slab (3.6 m wide x 1.4 m projection, thickness 160 mm)
        std.rbox(f"balcony_slab_left_{fl}", (3.600, 1.400, 0.160), (-2.000, -4.900, fz), mat=M["plaster_white"], parent=root, bev=0.015)
        # Right Balcony Slab
        std.rbox(f"balcony_slab_right_{fl}", (3.600, 1.400, 0.160), ( 2.000, -4.900, fz), mat=M["plaster_white"], parent=root, bev=0.015)

        # Balcony Metal Railings (Height 1000 mm, top rail + vertical pickets)
        for side, bx in (("left", -2.000), ("right", 2.000)):
            # Front Top Rail (3.6 m)
            std.rbox(f"railing_top_f_{side}_{fl}", (3.600, 0.040, 0.040), (bx, -5.580, fz + 1.000), mat=M["metal_railing"], parent=root)
            # Front Bottom Rail
            std.rbox(f"railing_bot_f_{side}_{fl}", (3.600, 0.040, 0.040), (bx, -5.580, fz + 0.120), mat=M["metal_railing"], parent=root)
            # Side Railings
            for sx in (bx - 1.780, bx + 1.780):
                std.rbox(f"railing_side_{side}_{fl}_{sx}", (0.040, 1.360, 0.040), (sx, -4.900, fz + 1.000), mat=M["metal_railing"], parent=root)
            # Vertical Balcony Balusters / Pickets
            for pi in range(9):
                px = bx - 1.600 + pi * 0.400
                cyl_axis(f"balcony_baluster_{side}_{fl}_{pi}", 0.010, 0.860, (px, -5.580, fz + 0.550), mat=M["metal_railing"], parent=root, axis="Z", verts=12)

        # Balcony Sliding Glass Doors (Behind balcony: Y = -4.200 m, 2.2 m high)
        for side, bx in (("left", -2.000), ("right", 2.000)):
            std.rbox(f"sliding_door_frame_{side}_{fl}", (2.400, 0.080, 2.200), (bx, -4.200, fz + 1.100), mat=M["frame_dark"], parent=root, bev=0.008)
            std.rbox(f"sliding_door_glass_{side}_{fl}", (2.240, 0.015, 2.040), (bx, -4.200, fz + 1.100), mat=M["glass_bronze"], parent=root)

        # 3. External AC Outdoor Unit Ledges with Louvered Screens (Flanking outer edges)
        for side, ax in (("left", -4.800), ("right", 4.800)):
            # Concrete cantilever ledge (1.2 x 0.6 x 0.12 m)
            std.rbox(f"ac_ledge_{side}_{fl}", (1.200, 0.600, 0.120), (ax, -4.500, fz + 0.300), mat=M["concrete"], parent=root, bev=0.010)
            # AC Condenser Louver Screen Box
            std.rbox(f"ac_louver_box_{side}_{fl}", (1.160, 0.560, 0.850), (ax, -4.500, fz + 0.800), mat=M["ac_louver"], parent=root, bev=0.008)

    # 4. Vertical Exposed PVC Rainwater Downpipes (Running full height on facade)
    for px in (-5.600, -0.100, 0.100, 5.600):
        cyl_axis(f"rainwater_downpipe_{px}", 0.050, 13.500, (px, -4.260, 6.750), mat=M["pvc_pipe"], parent=root, axis="Z", verts=16, bev=0.002)

    # 5. Roof Terrace Parapet & Water Tank Tower (Z = 13.500 to 14.500 m)
    # Perimeter Parapet Wall (12.0 x 8.8 x 1.0 m)
    std.rbox("roof_parapet_front", (12.000, 0.200, 1.000), (0, -4.100, 14.000), mat=M["plaster_white"], parent=root, bev=0.010)
    std.rbox("roof_parapet_rear",  (12.000, 0.200, 1.000), (0,  4.500, 14.000), mat=M["plaster_white"], parent=root, bev=0.010)
    std.rbox("roof_parapet_left",  (0.200, 8.800, 1.000), (-5.900, 0.200, 14.000), mat=M["plaster_white"], parent=root, bev=0.010)
    std.rbox("roof_parapet_right", (0.200, 8.800, 1.000), ( 5.900, 0.200, 14.000), mat=M["plaster_white"], parent=root, bev=0.010)

    # Overhead Water Tank Concrete Stilt Plinth & Dual Black Rotomolded HDPE Water Tanks
    std.rbox("water_tank_plinth", (3.200, 2.200, 0.600), (0, 1.500, 13.800), mat=M["concrete"], parent=root, bev=0.015)
    for ti, tx in enumerate((-0.800, 0.800)):
        # Heavy rotomolded corrugated cylinder water tank (Ø1200 x 1400 mm)
        cyl_axis(f"overhead_water_tank_{ti}", 0.600, 1.400, (tx, 1.500, 14.800), mat=M["hdpe_tank"], parent=root, axis="Z", verts=32, bev=0.020)
        # Tank Lid
        cyl_axis(f"water_tank_lid_{ti}", 0.350, 0.100, (tx, 1.500, 15.550), mat=M["hdpe_tank"], parent=root, axis="Z", verts=24)

    return root

# ---------------------------------------------------------------- Variant 2: Gated Community Tower Podium
def build_gated_community(x_off, M):
    root = std.root("apartment_block__gated_community_tower_podium", loc=(x_off, 0, 0))

    # Envelope: 12.0 x 9.6 x 15.5 m (Contemporary luxury urban podium block)
    # 1. Main Architectural Core & Glass Curtain Wall Facade
    std.rbox("gated_core_structure", (12.000, 9.200, 15.000), (0, 0.200, 7.500), mat=M["concrete"], parent=root, bev=0.040, seg=3)

    # Double-Glazed Bronze-Tinted Glass Curtain Wall (Full front face Y = -4.400 m, Z = 4.0 to 14.8 m)
    std.rbox("curtain_wall_glass", (11.600, 0.030, 10.600), (0, -4.410, 9.500), mat=M["glass_bronze"], parent=root)

    # Vertical Champagne Bronze Aluminum Composite Panel (ACP) Sunshade Fins
    for fi in range(7):
        fx = -5.000 + fi * 1.666
        std.rbox(f"acp_bronze_fin_{fi}", (0.080, 0.500, 10.800), (fx, -4.650, 9.500), mat=M["acp_bronze"], parent=root, bev=0.008)

    # Horizontal Floor Spandrel Bands (ACP Champagne Bronze, at each floor level)
    for sp_i, sz in enumerate((4.000, 7.200, 10.400, 13.600)):
        std.rbox(f"acp_spandrel_band_{sp_i}", (11.800, 0.150, 0.600), (0, -4.480, sz), mat=M["acp_bronze"], parent=root, bev=0.010)

    # 2. Cantilevered Corner Balconies with Structural Laminated Glass Balustrades
    for fl in range(1, 4):
        fz = 4.000 + fl * 3.200
        # Right Corner Cantilevered Balcony Slab (4.0 x 2.0 m, wrap-around corner)
        std.rbox(f"corner_balcony_slab_{fl}", (4.000, 2.000, 0.200), (3.800, -5.200, fz), mat=M["acp_bronze"], parent=root, bev=0.015)
        # Structural Glass Balustrade Panels (Height 1100 mm, frameless glass)
        std.rbox(f"corner_glass_front_{fl}", (3.960, 0.020, 1.100), (3.800, -6.180, fz + 0.650), mat=M["glass_balustrade"], parent=root)
        std.rbox(f"corner_glass_side_{fl}",  (0.020, 1.960, 1.100), (5.780, -5.200, fz + 0.650), mat=M["glass_balustrade"], parent=root)
        # Stainless steel glass mounting spigots
        for sp_x in (2.200, 3.200, 4.200, 5.200):
            cyl_axis(f"glass_spigot_{fl}_{sp_x}", 0.018, 0.180, (sp_x, -6.180, fz + 0.180), mat=M["metal_railing"], parent=root, axis="Z", verts=12)

    # 3. Double-Height Ground Floor Grand Entrance Lobby & Cantilever Canopy (Z = 0.0 to 4.0 m)
    # Glass Entrance Curtain Wall
    std.rbox("lobby_entrance_glass", (7.000, 0.040, 3.600), (0, -4.420, 1.800), mat=M["glass_balustrade"], parent=root)
    # Dual Commercial Glass Entrance Doors
    std.rbox("lobby_door_left",  (1.100, 0.050, 2.600), (-0.700, -4.440, 1.300), mat=M["frame_dark"], parent=root, bev=0.005)
    std.rbox("lobby_door_right", (1.100, 0.050, 2.600), ( 0.700, -4.440, 1.300), mat=M["frame_dark"], parent=root, bev=0.005)

    # Grand Cantilevered Entrance Canopy (8.0 m wide x 3.5 m deep x 0.35 m thick at Z = 3.800 m)
    std.rbox("entrance_canopy_slab", (8.000, 3.500, 0.350), (0, -5.900, 3.800), mat=M["acp_bronze"], parent=root, bev=0.015, seg=3)
    # LED Recessed Linear Slot Lighting Channels in Canopy Underside
    for li in (-2.500, 0.000, 2.500):
        std.rbox(f"canopy_led_slot_{li}", (0.080, 2.800, 0.020), (li, -5.900, 3.620), mat=M["led_strip"], parent=root)

    # Polished Concrete Entry Plaza Apron
    std.rbox("plaza_paving_apron", (12.200, 5.000, 0.150), (0, -6.500, 0.075), mat=M["pavers"], parent=root)

    return root

# ---------------------------------------------------------------- Variant 3: Suburban Stilt-Plus-4
def build_suburban_stilt_plus_4(x_off, M):
    root = std.root("apartment_block__suburban_stilt_plus_4", loc=(x_off, 0, 0))

    # Envelope: 11.0 x 9.0 x 15.2 m (Indian Stilt-Plus-4 Building)
    # 1. Ground Floor Open Stilt Parking Bays (Z = 0.0 to 3.0 m)
    # Concrete Interlocking Paver Block Floor
    std.rbox("stilt_parking_paver_floor", (11.000, 9.000, 0.150), (0, 0, 0.075), mat=M["pavers"], parent=root)

    # 6 Heavy Reinforced Concrete Stilt Columns (350 x 600 mm columns)
    for col_x in (-4.800, 0.000, 4.800):
        for col_y in (-3.800, 3.800):
            std.rbox(f"stilt_column_{col_x}_{col_y}", (0.400, 0.600, 2.850), (col_x, col_y, 1.575), mat=M["concrete"], parent=root, bev=0.010)
            # Yellow & Black High-Visibility Reflective Safety Hazard Stripes (Z = 0.300 to 1.100 m)
            for si in range(3):
                sz = 0.450 + si * 0.220
                std.rbox(f"hazard_stripe_{col_x}_{col_y}_{si}", (0.410, 0.610, 0.100), (col_x, col_y, sz), mat=M["hazard_yellow"], parent=root)

    # Central Stilt Lift & Stair Core Lobby
    std.rbox("stilt_lift_core", (2.600, 2.400, 2.850), (0, 0, 1.575), mat=M["concrete"], parent=root, bev=0.015)

    # 2. 4 Upper Residential Floors (Z = 3.0 to 14.5 m, 4 storeys of apartments)
    # Main Upper Body Block
    std.rbox("upper_residential_body", (11.000, 9.000, 11.500), (0, 0, 8.750), mat=M["plaster_white"], parent=root, bev=0.030, seg=3)

    # Bay Windows with Metal Security Grilles on each floor
    for fl in range(1, 5):
        fz = 3.000 + (fl - 1) * 2.850 + 1.400
        # Left & Right Bay Window Projections (1.8 m wide x 0.4 m projection x 1.6 m high)
        for side, bx in (("left", -3.200), ("right", 3.200)):
            std.rbox(f"bay_window_pod_{side}_{fl}", (2.000, 0.450, 1.600), (bx, -4.700, fz), mat=M["plaster_terra"], parent=root, bev=0.015)
            # Glass Window Pane
            std.rbox(f"bay_glass_{side}_{fl}", (1.800, 0.020, 1.400), (bx, -4.920, fz), mat=M["glass_bronze"], parent=root)
            # Metal Security Grille Bars (Horizontal & vertical security bars)
            std.rbox(f"security_grille_frame_{side}_{fl}", (1.840, 0.040, 1.440), (bx, -4.950, fz), mat=M["metal_railing"], parent=root, bev=0.004)

        # Center Utility Balcony with Washing Machine Niche (Z = floor level)
        balc_z = 3.000 + (fl - 1) * 2.850
        std.rbox(f"suburban_balc_slab_{fl}", (2.200, 1.200, 0.150), (0, -4.800, balc_z), mat=M["concrete"], parent=root, bev=0.010)
        std.rbox(f"suburban_balc_rail_{fl}", (2.200, 0.040, 1.000), (0, -5.380, balc_z + 0.550), mat=M["metal_railing"], parent=root, bev=0.004)

    # 3. Roof Terrace & Overhead Water Tank Plinth Tower (Z = 14.5 to 16.5 m)
    std.rbox("suburban_parapet", (11.000, 9.000, 0.900), (0, 0, 14.950), mat=M["plaster_white"], parent=root, bev=0.010)
    # Elevated Water Tank Tower Column Structure
    std.rbox("tank_tower_platform", (2.800, 2.800, 0.300), (0, 0, 16.000), mat=M["concrete"], parent=root, bev=0.015)
    for cx, cy in ((-1.200, -1.200), (1.200, -1.200), (-1.200, 1.200), (1.200, 1.200)):
        cyl_axis(f"tank_tower_col_{cx}_{cy}", 0.120, 1.500, (cx, cy, 15.250), mat=M["concrete"], parent=root, axis="Z", verts=16)
    # Black Overhead Storage Tank
    cyl_axis("suburban_water_tank", 0.900, 1.600, (0, 0, 16.950), mat=M["hdpe_tank"], parent=root, axis="Z", verts=32, bev=0.020)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building apartment_block (3 variants)...")
    r_midrise = build_indian_midrise(0.0, M)
    r_gated   = build_gated_community(16.0, M)
    r_stilt   = build_suburban_stilt_plus_4(32.0, M)
    roots = [r_midrise, r_gated, r_stilt]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total apartment_block tris across all 3 variants: {total_tris}")
    assert total_tris <= 80000, f"Triangle budget exceeded: {total_tris} > 80000"

    # Export .blend and .glb, then render studio proof
    t0 = time.time()
    st = std.finish("apartment_block", roots, here=HERE,
                    proof_views=((-35, 12), (0, 6), (145, 14)),
                    res=720, samples=48, extra_dist=1.70)
    elapsed = time.time() - t0
    print(f"FINISHED apartment_block: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
