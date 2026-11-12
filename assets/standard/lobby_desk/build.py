"""AVITOR Standard Kit: lobby_desk (Office & Commercial Pack, asset #86).
Architectural corporate lobby reception desks, fluted terrazzo concierge counters, and monolithic marble/metal portals.

Variants:
  - fluted_terrazzo_concierge: Sculptural curved reception desk (~3200 x 1400 x 1100 mm) with honed white Carrara
                               terrazzo work surface and upper transaction deck, half-round fluted solid white oak
                               cladding on curved plinth, warm LED toe-kick wash lighting, and dual staff workstations.
  - monolithic_marble_curved: Luxury corporate lobby desk (~3600 x 1200 x 1080 mm) in Nero Marquina black marble
                              with dramatic white veining, mitered waterfall edges, recessed brushed brass shadow-gap
                              reveal, cantilevered glass/marble transaction counter, and internal walnut staff desk.
  - corporate_angular_metal: Faceted reception monolith (~3000 x 1300 x 1150 mm) in folded blackened hot-rolled steel
                             and bead-blasted stainless steel origami panels, integrated backlit architectural signage
                             reveal band, and dual operator control platform.

Real dimensions:
  - fluted_terrazzo_concierge: ~3200 x 1400 x 1150 mm.
  - monolithic_marble_curved: ~3600 x 1200 x 1150 mm.
  - corporate_angular_metal: ~3000 x 1300 x 1180 mm.
  - Architectural Millwork Institute (AWI) / Gensler / Foster + Partners Corporate Lobby standards.

Origin: (0, 0, 0) at floor centre per variant. Visitor approach faces -Y, staff work zone at +Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=16, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def make_procedural_terrazzo():
    """Creates a realistic white terrazzo material with multi-scale mineral aggregate chips."""
    mat = std._principled("terrazzo_alabaster_chip", std._srgb("#F2EFE9"), rough=0.22, coat=0.45, noise=0.04)
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    vor = N.new("ShaderNodeTexVoronoi")
    vor.voronoi_dimensions = "3D"
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = 42.0
    L.new(tc.outputs["Object"], vor.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    # Chip colors: warm grey, terracotta, sage, and alabaster matrix
    e0 = cr.color_ramp.elements[0]; e0.position = 0.0; e0.color = (*std._srgb("#5E646A"), 1.0)
    e1 = cr.color_ramp.elements[1]; e1.position = 0.16; e1.color = (*std._srgb("#B37A64"), 1.0)
    e2 = cr.color_ramp.elements.new(0.30); e2.color = (*std._srgb("#8D9992"), 1.0)
    e3 = cr.color_ramp.elements.new(0.42); e3.color = (*std._srgb("#F2EFE9"), 1.0)
    L.new(vor.outputs["Distance"], cr.inputs["Fac"])
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    return mat

def make_nero_marquina_marble():
    """Creates a polished Nero Marquina black marble shader with sharp white calcite veining."""
    mat = std._principled("marble_nero_marquina", std._srgb("#111215"), rough=0.08, coat=0.90, noise=0.02)
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    wv = N.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "DIAGONAL"
    wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = 1.6
    wv.inputs["Distortion"].default_value = 9.5
    wv.inputs["Detail"].default_value = 6.0
    wv.inputs["Detail Scale"].default_value = 2.5
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    e0 = cr.color_ramp.elements[0]; e0.position = 0.0; e0.color = (*std._srgb("#0E0F12"), 1.0)
    e1 = cr.color_ramp.elements[1]; e1.position = 0.88; e1.color = (*std._srgb("#16181C"), 1.0)
    e2 = cr.color_ramp.elements.new(0.95); e2.color = (*std._srgb("#ECEAE4"), 1.0)
    L.new(wv.outputs["Fac"], cr.inputs["Fac"])
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    return mat

def mats():
    S = std._srgb
    m_terrazzo = make_procedural_terrazzo()
    m_marble_black = make_nero_marquina_marble()

    m_oak_fluted = std._principled("white_oak_solid_fluted", S("#C9A87C"), rough=0.38, noise=0.05)
    m_walnut_dark = std._principled("staff_walnut_millwork", S("#3B281B"), rough=0.34, noise=0.04)

    m_brass_reveal = std._principled("brushed_brass_architectural", S("#C8A253"), rough=0.22, metal=1.0, noise=0.03)
    m_steel_blackened = std._principled("blackened_folded_steel", S("#1C1E22"), rough=0.34, metal=0.88, noise=0.05)
    m_ss_bead_blast = std._principled("stainless_bead_blasted", S("#C4C9CE"), rough=0.26, metal=1.0, noise=0.04)
    m_alu_silver = std._principled("aluminium_anodized", S("#D0D5D9"), rough=0.20, metal=1.0)

    m_led_warm = std._principled("led_cove_warm_3000k", S("#FFF4D6"), rough=0.20, emis=S("#FFD984"), emis_s=3.8)
    m_led_cool = std._principled("led_signage_backlit", S("#E8F4FF"), rough=0.20, emis=S("#B3DCFF"), emis_s=4.2)
    m_bezel = std._principled("monitor_bezel_dark", S("#121316"), rough=0.38)
    m_screen = std._principled("concierge_display_screen", S("#102840"), rough=0.12, coat=0.8, emis=S("#1B4F72"), emis_s=0.9)
    m_leather_pad = std._principled("desk_blotter_leather", S("#1A1B1E"), rough=0.35, coat=0.15)

    return dict(
        terrazzo=m_terrazzo,
        marble_black=m_marble_black,
        oak_fluted=m_oak_fluted,
        walnut_dark=m_walnut_dark,
        brass=m_brass_reveal,
        steel_blackened=m_steel_blackened,
        ss_bead=m_ss_bead_blast,
        alu_silver=m_alu_silver,
        led_warm=m_led_warm,
        led_cool=m_led_cool,
        bezel=m_bezel,
        screen=m_screen,
        leather_pad=m_leather_pad,
    )

def build_staff_imac_station(prefix, loc, yaw, M, parent):
    """Builds a sleek all-in-one receptionist computer, keyboard, mouse, and visitor badge terminal."""
    st = bpy.data.objects.new(prefix, None)
    bpy.context.scene.collection.objects.link(st)
    st.parent = parent
    st.location = loc
    st.rotation_euler = (0, 0, yaw)

    # Leather desk pad (650 x 400 x 5 mm)
    std.rbox(f"{prefix}_pad", (0.650, 0.400, 0.005), (0, 0.080, 0.0025), mat=M["leather_pad"], parent=st, bev=0.002, seg=2)
    # L-shaped anodized aluminium monitor stand
    std.rbox(f"{prefix}_stand_base", (0.150, 0.160, 0.006), (0, -0.140, 0.003), mat=M["alu_silver"], parent=st, bev=0.002, seg=2)
    std.rbox(f"{prefix}_stand_neck", (0.110, 0.010, 0.180), (0, -0.200, 0.090), mat=M["alu_silver"], parent=st, bev=0.002, seg=2, rot=(math.radians(-12), 0, 0))
    # 27-inch Ultra-thin All-in-One Display facing +Y (staff side)
    std.rbox(f"{prefix}_aio_body", (0.610, 0.016, 0.365), (0, -0.175, 0.255), mat=M["alu_silver"], parent=st, bev=0.003, seg=2, rot=(math.radians(-6), 0, 0))
    std.rbox(f"{prefix}_aio_scr", (0.585, 0.004, 0.335), (0, -0.165, 0.260), mat=M["screen"], parent=st, bev=0.001, seg=1, rot=(math.radians(-6), 0, 0))
    # Keyboard & mouse
    std.rbox(f"{prefix}_kbd", (0.295, 0.110, 0.008), (-0.040, 0.060, 0.009), mat=M["alu_silver"], parent=st, bev=0.002, seg=2)
    std.rbox(f"{prefix}_mouse", (0.058, 0.102, 0.022), (0.180, 0.060, 0.014), mat=M["alu_silver"], parent=st, bev=0.005, seg=2)
    return st

# ---------------------------------------------------------------- Variant 1: fluted_terrazzo_concierge
def build_fluted_terrazzo_concierge(x_offset, M):
    root = std.root("lobby_desk__fluted_terrazzo_concierge", loc=(x_offset, 0, 0))

    # Real dimensions: ~3200 mm W x 1400 mm D x 1100 mm H.
    # Sculptural race-track / pill-curved front body with two semicircular end drums (R = 650 mm at X = -0.95 and +0.95 m)
    # and a 1900 mm straight central run.
    cx_l, cx_r = -0.950, 0.950
    R_body = 0.650
    R_plinth = 0.590

    # 1. Recessed Brushed Brass Toe-Kick Plinth (Z = 0.000 to 0.090 m) & Warm LED Wash Strip (Z = 0.088 m)
    std.rbox("concierge_plinth_mid", (1.900, R_plinth * 2, 0.090), (0, 0, 0.045), mat=M["brass"], parent=root, bev=0.003, seg=2)
    cyl_axis("concierge_plinth_l", R_plinth, 0.090, (cx_l, 0, 0.045), M["brass"], root, verts=24, bev=0.003)
    cyl_axis("concierge_plinth_r", R_plinth, 0.090, (cx_r, 0, 0.045), M["brass"], root, verts=24, bev=0.003)

    # Warm LED Toe-Kick Glow Band along front & curved ends
    std.rbox("concierge_led_mid", (1.900, 0.016, 0.014), (0, -R_plinth - 0.008, 0.083), mat=M["led_warm"], parent=root, bev=0.001, seg=1)
    cyl_axis("concierge_led_l", R_plinth + 0.008, 0.014, (cx_l, 0, 0.083), M["led_warm"], root, verts=24, bev=0.001)
    cyl_axis("concierge_led_r", R_plinth + 0.008, 0.014, (cx_r, 0, 0.083), M["led_warm"], root, verts=24, bev=0.001)

    # 2. Curved Core Drum Structure & Half-Round Fluted Solid White Oak Vertical Cladding (Z = 0.090 to 0.725 m, plus front apron up to 1.060 m)
    # Main lower tambour body core (Z = 0.090 to 0.725 m)
    std.rbox("concierge_core_mid", (1.900, (R_body - 0.012) * 2, 0.635), (0, 0, 0.4075), mat=M["oak_fluted"], parent=root, bev=0.004, seg=2)
    cyl_axis("concierge_core_l", R_body - 0.012, 0.635, (cx_l, 0, 0.4075), M["oak_fluted"], root, verts=28, bev=0.004)
    cyl_axis("concierge_core_r", R_body - 0.012, 0.635, (cx_r, 0, 0.4075), M["oak_fluted"], root, verts=28, bev=0.004)

    # Front raised modesty riser wall (Z = 0.750 to 1.065 m along front and curved ends)
    std.rbox("concierge_riser_mid", (1.900, 0.340, 0.315), (0, -R_body + 0.175, 0.9075), mat=M["oak_fluted"], parent=root, bev=0.004, seg=2)
    cyl_axis("concierge_riser_l", 0.340, 0.315, (cx_l, -R_body + 0.340, 0.9075), M["oak_fluted"], root, verts=20, bev=0.004)
    cyl_axis("concierge_riser_r", 0.340, 0.315, (cx_r, -R_body + 0.340, 0.9075), M["oak_fluted"], root, verts=20, bev=0.004)

    # Half-Round Solid White Oak Vertical Flutes (Ø32 mm dowels spaced around front & curved drums)
    # Front straight flutes (Z = 0.090 to 1.065 m)
    n_front_flutes = 44
    for fi in range(n_front_flutes):
        fx = -0.930 + fi * (1.860 / (n_front_flutes - 1))
        cyl_axis(f"flute_front_{fi}", 0.016, 0.975, (fx, -R_body, 0.5775), M["oak_fluted"], root, verts=10, bev=0.001, seg=1)

    # Curved left & right drum flutes (Z = 0.090 to 0.725 m around 180-deg end caps)
    n_arc_flutes = 20
    for side_sign, cx_end in ((-1, cx_l), (1, cx_r)):
        for ai in range(n_arc_flutes):
            # Angle from -pi/2 (front) to +pi/2 (rear) on outer semicircle
            ang = -math.pi / 2 + ai * (math.pi / (n_arc_flutes - 1))
            fx = cx_end + side_sign * R_body * math.cos(ang)
            fy = R_body * math.sin(ang)
            cyl_axis(f"flute_arc_{side_sign}_{ai}", 0.016, 0.635, (fx, fy, 0.4075), M["oak_fluted"], root, verts=10, bev=0.001, seg=1)

    # 3. Honed White Carrara Terrazzo Work Surface (Z = 0.725 to 0.760 m) & Multi-Tier Transaction Top (Z = 1.065 to 1.105 m)
    # Main Terrazzo Work Surface (pill shape, 35 mm thick slab)
    std.rbox("terrazzo_work_mid", (1.900, (R_body + 0.025) * 2, 0.035), (0, 0, 0.7425), mat=M["terrazzo"], parent=root, bev=0.005, seg=2)
    cyl_axis("terrazzo_work_l", R_body + 0.025, 0.035, (cx_l, 0, 0.7425), M["terrazzo"], root, verts=28, bev=0.005)
    cyl_axis("terrazzo_work_r", R_body + 0.025, 0.035, (cx_r, 0, 0.7425), M["terrazzo"], root, verts=28, bev=0.005)

    # Upper Pill-Shaped Terrazzo Transaction Counter (2650 x 420 x 40 mm at Z = 1.085 m) with under-lip LED wash
    std.rbox("terrazzo_trans_mid", (1.900, 0.420, 0.040), (0, -R_body + 0.160, 1.085), mat=M["terrazzo"], parent=root, bev=0.006, seg=2)
    cyl_axis("terrazzo_trans_l", 0.210, 0.040, (cx_l, -R_body + 0.160, 1.085), M["terrazzo"], root, verts=22, bev=0.006)
    cyl_axis("terrazzo_trans_r", 0.210, 0.040, (cx_r, -R_body + 0.160, 1.085), M["terrazzo"], root, verts=22, bev=0.006)
    std.rbox("terrazzo_trans_led", (2.200, 0.015, 0.010), (0, -R_body - 0.020, 1.062), mat=M["led_warm"], parent=root, bev=0.001, seg=1)

    # 4. Recessed Staff Knee-Space Cavity (on +Y rear side) & Dual Receptionist AIO Computers
    for sx_i, sx in enumerate((-0.550, 0.550)):
        build_staff_imac_station(f"concierge_pc_{sx_i}", (sx, 0.120, 0.760), 0.0, M, root)

    return root

# ---------------------------------------------------------------- Variant 2: monolithic_marble_curved
def build_monolithic_marble_curved(x_offset, M):
    root = std.root("lobby_desk__monolithic_marble_curved", loc=(x_offset, 0, 0))

    # Real dimensions: ~3600 mm W x 1200 mm D x 1080 mm H.
    # Luxury Nero Marquina black marble monolith with mitered waterfall ends, gentle bowed front facade,
    # horizontal brushed brass shadow-gap reveal, and internal American walnut staff desk.

    # 1. Recessed Brushed Brass Plinth & Shadow-Gap Reveal (Z = 0.000 to 0.080 m)
    std.rbox("marble_plinth_base", (3.440, 1.020, 0.080), (0, 0.020, 0.040), mat=M["brass"], parent=root, bev=0.003, seg=2)
    std.rbox("marble_plinth_led", (3.460, 0.016, 0.012), (0, -0.495, 0.074), mat=M["led_warm"], parent=root, bev=0.001, seg=1)

    # 2. Mitered Nero Marquina Marble Waterfall Side Gable Walls (120 mm thick monolithic slabs at X = -1.740, +1.740 m)
    for si, sx in enumerate((-1.740, 1.740)):
        std.rbox(f"marble_waterfall_side_{si}", (0.120, 1.160, 1.000), (sx, 0.0, 0.580), mat=M["marble_black"], parent=root, bev=0.004, seg=2)

    # 3. Sculpted Bowed Nero Marquina Front Facade (12 segmented arc blocks creating a smooth curved front bow)
    # Plus horizontal recessed brushed brass shadow-gap reveal band at Z = 0.720 m
    n_segs = 12
    span_x = 3.360
    for i in range(n_segs):
        u0 = -0.5 + i / n_segs
        u1 = -0.5 + (i + 1) / n_segs
        umid = (u0 + u1) * 0.5
        mx = umid * span_x
        # Parabolic bow forward toward -Y (max bow 140 mm at center)
        bow = -0.140 * (1.0 - 4.0 * umid * umid)
        slope = -0.140 * (-8.0 * umid / span_x)
        ang_z = math.atan(slope)
        seg_w = (span_x / n_segs) * 1.03

        # Lower marble facade block (Z = 0.080 to 0.705 m)
        std.rbox(f"marble_front_lo_{i}", (seg_w, 0.140, 0.625), (mx, -0.510 + bow, 0.3925), mat=M["marble_black"], parent=root, bev=0.003, seg=2, rot=(0, 0, ang_z))
        # Recessed brushed brass horizontal reveal channel (Z = 0.705 to 0.735 m) & warm LED accent
        std.rbox(f"marble_brass_band_{i}", (seg_w, 0.125, 0.030), (mx, -0.500 + bow, 0.720), mat=M["brass"], parent=root, bev=0.002, seg=2, rot=(0, 0, ang_z))
        std.rbox(f"marble_band_led_{i}", (seg_w * 0.98, 0.012, 0.008), (mx, -0.562 + bow, 0.732), mat=M["led_warm"], parent=root, bev=0.001, seg=1, rot=(0, 0, ang_z))
        # Upper marble transaction monolith block (Z = 0.735 to 1.080 m)
        std.rbox(f"marble_front_hi_{i}", (seg_w, 0.360, 0.345), (mx, -0.400 + bow, 0.9075), mat=M["marble_black"], parent=root, bev=0.004, seg=2, rot=(0, 0, ang_z))

    # Continuous Mitered Nero Marquina Top Cap Slab across full 3600 mm width (Z = 1.040 to 1.080 m)
    std.rbox("marble_top_cap", (3.600, 0.380, 0.040), (0, -0.390, 1.060), mat=M["marble_black"], parent=root, bev=0.004, seg=2)
    # Cantilevered Brushed Brass Visitor Bag Shelf on lower front right
    std.rbox("visitor_brass_ledge", (1.200, 0.180, 0.022), (0.850, -0.660, 0.720), mat=M["brass"], parent=root, bev=0.003, seg=2)

    # 4. Internal Staff Work Desk in American Walnut with Pedestal Drawers (Z = 0.750 m)
    std.rbox("marble_staff_desk", (3.360, 0.720, 0.032), (0, 0.180, 0.734), mat=M["walnut_dark"], parent=root, bev=0.003, seg=2)
    for pi, px in enumerate((-1.380, 0.0, 1.380)):
        std.rbox(f"staff_pedestal_{pi}", (0.420, 0.620, 0.630), (px, 0.210, 0.395), mat=M["walnut_dark"], parent=root, bev=0.004, seg=2)
        for di, dz in enumerate((0.210, 0.400, 0.590)):
            std.rbox(f"staff_drw_{pi}_{di}", (0.390, 0.016, 0.170), (px, 0.525, dz), mat=M["walnut_dark"], parent=root, bev=0.002, seg=2)
            std.rbox(f"staff_pull_{pi}_{di}", (0.160, 0.014, 0.010), (px, 0.538, dz + 0.050), mat=M["brass"], parent=root, bev=0.001, seg=2)

    # Dual Staff AIO Workstations
    for sx_i, sx in enumerate((-0.700, 0.700)):
        build_staff_imac_station(f"marble_pc_{sx_i}", (sx, 0.180, 0.750), 0.0, M, root)

    return root

# ---------------------------------------------------------------- Variant 3: corporate_angular_metal
def build_corporate_angular_metal(x_offset, M):
    root = std.root("lobby_desk__corporate_angular_metal", loc=(x_offset, 0, 0))

    # Real dimensions: ~3000 mm W x 1300 mm D x 1150 mm H.
    # Architectural faceted origami monolith in folded blackened steel and bead-blasted stainless steel panels,
    # with integrated backlit corporate brand signage band and dual operator platform.

    # 1. Recessed Blackened Steel Base Plinth (2880 x 1100 x 80 mm)
    std.rbox("metal_plinth", (2.880, 1.100, 0.080), (0, 0.050, 0.040), mat=M["steel_blackened"], parent=root, bev=0.003, seg=2)

    # 2. Folded Blackened Steel Outer Origami Carcass & Angled End Wings
    # Left & right canted origami end wings (pitched 8 deg outward)
    for si, sx in enumerate((-1.440, 1.440)):
        sign = -1 if si == 0 else 1
        std.rbox(f"origami_wing_{si}", (0.090, 1.220, 1.070), (sx, 0.020, 0.575), mat=M["steel_blackened"], parent=root, bev=0.004, seg=2, rot=(0, sign * math.radians(5), sign * math.radians(-4)))

    # Main Lower Blackened Steel Faceted Apron (pitched forward 6 deg, Z = 0.080 to 0.780 m)
    std.rbox("origami_front_lower", (2.880, 0.120, 0.710), (0, -0.520, 0.430), mat=M["steel_blackened"], parent=root, bev=0.004, seg=2, rot=(math.radians(6), 0, 0))

    # 3. Bead-Blasted Stainless Steel Angular Faceted Front Cladding & Backlit Brand Signage Band
    # 3 faceted geometric stainless front plates (left angled, center forward, right angled)
    std.rbox("ss_facet_center", (1.360, 0.045, 0.620), (0, -0.585, 0.460), mat=M["ss_bead"], parent=root, bev=0.003, seg=2, rot=(math.radians(6), 0, 0))
    std.rbox("ss_facet_left", (0.780, 0.045, 0.620), (-1.050, -0.545, 0.460), mat=M["ss_bead"], parent=root, bev=0.003, seg=2, rot=(math.radians(6), 0, math.radians(6)))
    std.rbox("ss_facet_right", (0.780, 0.045, 0.620), (1.050, -0.545, 0.460), mat=M["ss_bead"], parent=root, bev=0.003, seg=2, rot=(math.radians(6), 0, math.radians(-6)))

    # Integrated Back-Lit Architectural Signage Reveal Band (Z = 0.800 to 0.890 m)
    std.rbox("signage_recess_channel", (2.860, 0.080, 0.090), (0, -0.540, 0.845), mat=M["steel_blackened"], parent=root, bev=0.002, seg=2)
    std.rbox("signage_led_diffuser", (2.780, 0.015, 0.055), (0, -0.578, 0.845), mat=M["led_cool"], parent=root, bev=0.001, seg=1)
    # Architectural dimensional metal bars across backlit signage slot
    for bi in range(7):
        bx = -0.360 + bi * 0.120
        std.rbox(f"signage_logo_bar_{bi}", (0.045, 0.018, 0.042), (bx, -0.588, 0.845), mat=M["steel_blackened"], parent=root, bev=0.002, seg=2)

    # 4. Folded Bead-Blasted Stainless Steel Upper Transaction Hood (Z = 0.890 to 1.150 m)
    std.rbox("origami_trans_riser", (2.960, 0.360, 0.260), (0, -0.430, 1.020), mat=M["ss_bead"], parent=root, bev=0.004, seg=2, rot=(math.radians(-5), 0, 0))
    std.rbox("origami_trans_top", (3.000, 0.420, 0.035), (0, -0.420, 1.1325), mat=M["steel_blackened"], parent=root, bev=0.004, seg=2)

    # 5. Operator Control Platform Desk & Under-Counter Server/Security Equipment Rack
    std.rbox("operator_work_surface", (2.840, 0.740, 0.030), (0, 0.200, 0.735), mat=M["steel_blackened"], parent=root, bev=0.003, seg=2)
    for pi, px in enumerate((-1.150, 1.150)):
        std.rbox(f"metal_pedestal_{pi}", (0.440, 0.640, 0.640), (px, 0.220, 0.400), mat=M["ss_bead"], parent=root, bev=0.004, seg=2)
        for di, dz in enumerate((0.220, 0.420, 0.600)):
            std.rbox(f"metal_drw_{pi}_{di}", (0.400, 0.015, 0.160), (px, 0.545, dz), mat=M["steel_blackened"], parent=root, bev=0.002, seg=2)
            std.rbox(f"metal_pull_{pi}_{di}", (0.180, 0.014, 0.010), (px, 0.558, dz + 0.045), mat=M["ss_bead"], parent=root, bev=0.001, seg=2)

    # Dual Operator Workstations
    for sx_i, sx in enumerate((-0.550, 0.550)):
        build_staff_imac_station(f"metal_pc_{sx_i}", (sx, 0.200, 0.750), 0.0, M, root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building lobby_desk (3 variants)...")
    r_terrazzo = build_fluted_terrazzo_concierge(0.0, M)
    r_marble   = build_monolithic_marble_curved(4.2, M)
    r_metal    = build_corporate_angular_metal(8.2, M)
    roots = [r_terrazzo, r_marble, r_metal]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total lobby_desk tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("lobby_desk", roots, here=HERE,
                    proof_views=((-35, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED lobby_desk: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
