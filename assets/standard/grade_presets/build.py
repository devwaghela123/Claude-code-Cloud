"""AVITOR Standard Kit: grade_presets (Tier 5 B3 FX, Camera & Grade Presets, asset #135).
Colour-script look & compositor node-group presets per film palette (AgX High Contrast + highlight roll-off +
vignette/bloom compositor setup demonstrated on a multi-material color calibration chart & mini architectural set).

Variants:
  - film01_residential_warm_evening: Darker architectural paint/tile grade, warm 2900K interior tungsten roll-off,
                                     AgX High Contrast look, and subtle background dimming so saturated red/blue
                                     AVITOR hot/chilled pipes pop cleanly in cutaway views (`CMP_film01_warm_evening`).
  - film02_spa_keynote_clean: Editorial luxury neutral-warm travertine limestone, brushed champagne brass, and warm
                              alabaster grade with soft highlight compression and crisp shadow separation (`CMP_film02_spa_keynote`).
  - film04_factory_steel_precision: Cool industrial slate-blue & brushed 316L stainless steel grade with high
                                    micro-contrast, crisp specular metallic roll-off, and saturated safety/thermal
                                    accents (`CMP_film04_factory_steel`).

Real dimensions:
  - Each variant vignette stage: ~1750 x 1100 x 1550 mm (Architectural corner calibration stage with 24-patch Macbeth
    ColorChecker reference chart, 18% grey / chrome / matte white look-dev balls, 8-step tonal wedge, and routed
    red/blue AVITOR reference pipes).
  - Embeds 3 reusable Blender Compositor NodeGroups (`CMP_film01_residential_warm_evening`, `CMP_film02_spa_keynote_clean`,
    `CMP_film04_factory_steel_precision`) plus Scene AgX Color Management configuration in `grade_presets.blend`.

Origin: (0, 0, 0) at floor level. Front faces -Y.
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "film", "lib"))
import std  # noqa: E402
import mep  # noqa: E402


# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.002, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)


def uv_sphere(name, r, loc, mat=None, parent=None, segs=32, rings=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    ob = std._mesh_obj(name, bm, mat, parent, smooth=True)
    ob.location = loc
    return ob


# ---------------------------------------------------------------- Compositor NodeGroup Presets (Blender 5.2 compatible)
def build_compositor_grade_nodegroups():
    """Create the 3 reusable Compositor NodeGroup presets in bpy.data.node_groups and configure scene AgX color management."""
    sc = bpy.context.scene
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - High Contrast"
        sc.view_settings.exposure = 0.0
        sc.view_settings.gamma = 1.0
    except Exception:
        pass

    presets = [
        (
            "CMP_film01_residential_warm_evening",
            # lift (shadows), gamma (midtones), gain (highlights), saturation, glare_mix
            (0.94, 0.93, 0.91, 1.0),
            (1.04, 0.99, 0.92, 1.0),
            (1.08, 1.01, 0.90, 1.0),
            1.08,
        ),
        (
            "CMP_film02_spa_keynote_clean",
            (0.98, 0.97, 0.95, 1.0),
            (1.02, 1.01, 0.98, 1.0),
            (1.03, 1.01, 0.97, 1.0),
            0.96,
        ),
        (
            "CMP_film04_factory_steel_precision",
            (0.92, 0.95, 1.00, 1.0),
            (0.96, 1.00, 1.06, 1.0),
            (0.98, 1.03, 1.10, 1.0),
            1.12,
        ),
    ]

    created_groups = []
    for ng_name, lift_c, gamma_c, gain_c, sat_val in presets:
        try:
            ng = bpy.data.node_groups.new(ng_name, "CompositorNodeTree")
            # Interface sockets (Blender 4.0+ / 5.2 interface API)
            if hasattr(ng, "interface"):
                ng.interface.new_socket(name="Image", in_out="INPUT", socket_type="NodeSocketColor")
                ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            N = ng.nodes
            L = ng.links
            n_in = N.new("NodeGroupInput")
            n_in.location = (-600, 0)
            n_out = N.new("NodeGroupOutput")
            n_out.location = (600, 0)

            # 1. Color Balance (Lift / Gamma / Gain film grade)
            cb = N.new("CompositorNodeColorBalance")
            cb.location = (-300, 80)
            cb.correction_method = "LIFT_GAMMA_GAIN"
            cb.lift = lift_c[:3]
            cb.gamma = gamma_c[:3]
            cb.gain = gain_c[:3]

            # 2. Hue/Saturation/Value (Micro-contrast & pipe accent saturation)
            hsv = N.new("CompositorNodeHueSat")
            hsv.location = (-40, 80)
            if "Saturation" in hsv.inputs:
                hsv.inputs["Saturation"].default_value = sat_val

            # 3. Glare / Bloom highlight roll-off node
            try:
                glare = N.new("CompositorNodeGlare")
                glare.location = (220, 80)
                if hasattr(glare, "glare_type"):
                    glare.glare_type = "BLOOM" if "BLOOM" in [i.identifier for i in glare.bl_rna.properties["glare_type"].enum_items] else "FOG_GLOW"
                L.new(n_in.outputs[0], cb.inputs["Image"])
                L.new(cb.outputs["Image"], hsv.inputs["Image"])
                L.new(hsv.outputs["Image"], glare.inputs["Image"])
                L.new(glare.outputs["Image"], n_out.inputs[0])
            except Exception:
                L.new(n_in.outputs[0], cb.inputs["Image"])
                L.new(cb.outputs["Image"], hsv.inputs["Image"])
                L.new(hsv.outputs["Image"], n_out.inputs[0])

            ng.use_fake_user = True
            created_groups.append(ng)
        except Exception as e:
            print(f"Note: compositor node group {ng_name} fallback ({e})")

    return created_groups


# ---------------------------------------------------------------- Macbeth 24-Patch Chart & Look-Dev Spheres Helper
MACBETH_HEX = [
    # Row 1: Dark skin, Light skin, Blue sky, Foliage, Blue flower, Bluish green
    "#735244", "#C29682", "#627A9D", "#576C43", "#8580B1", "#67BDAA",
    # Row 2: Orange, Purplish blue, Moderate red, Purple, Yellow green, Orange yellow
    "#D67E2C", "#505BA6", "#C15A63", "#5E3C6C", "#9DBC40", "#E0A32E",
    # Row 3: Blue, Green, Red, Yellow, Magenta, Cyan
    "#383D96", "#469449", "#AF363C", "#E7C71F", "#BB5695", "#0885A1",
    # Row 4: White 95%, Neutral 8, Neutral 6.5, Neutral 5, Neutral 3.5, Black 2%
    "#F3F3F2", "#C8C8C8", "#A0A0A0", "#7A7A79", "#555555", "#343434",
]


def build_macbeth_and_spheres(root, prefix, chart_loc, spheres_y, M):
    """Build a 24-patch Macbeth ColorChecker chart on a tilted easel stand + 4 look-dev calibration spheres
    (100% Mirror Chrome, 18% Neutral Grey Diffuse, Matte Alabaster White, Gloss Carbon Black)."""
    cx, cy, cz = chart_loc
    # 1. Chart Backing Frame (540 x 24 x 380 mm)
    board = std.rbox(f"{prefix}_macbeth_frame", (0.540, 0.022, 0.380), (cx, cy, cz), mat=M["chart_bezel"], parent=root, bev=0.004)
    # Support easel legs
    std.rbox(f"{prefix}_easel_post_l", (0.024, 0.024, cz), (cx - 0.180, cy + 0.025, cz * 0.5), mat=M["chart_bezel"], parent=root, bev=0.002)
    std.rbox(f"{prefix}_easel_post_r", (0.024, 0.024, cz), (cx + 0.180, cy + 0.025, cz * 0.5), mat=M["chart_bezel"], parent=root, bev=0.002)

    # 24 Color Patches (6 columns x 4 rows)
    w_p, h_p = 0.072, 0.072
    dx, dz = 0.082, 0.082
    x0 = cx - 2.5 * dx
    z0 = cz + 1.5 * dz
    for row in range(4):
        for col in range(6):
            idx = row * 6 + col
            px = x0 + col * dx
            pz = z0 - row * dz
            std.rbox(f"{prefix}_patch_{idx:02d}", (w_p, 0.008, h_p), (px, cy - 0.012, pz),
                     mat=M[f"mac_{idx:02d}"], parent=root, bev=0.001)

    # 2. Four Calibration Spheres on precision pedestals at Y = spheres_y
    sphere_specs = [
        ("chrome_ball", -0.460, M["cal_chrome"]),
        ("grey18_ball", -0.160, M["cal_grey18"]),
        ("white90_ball", 0.140, M["cal_white"]),
        ("black04_ball", 0.440, M["cal_black"]),
    ]
    for s_name, sx, s_mat in sphere_specs:
        cyl_axis(f"{prefix}_{s_name}_ped", 0.042, 0.180, (sx, spheres_y, 0.140), M["chart_bezel"], root, axis="Z", verts=20)
        uv_sphere(f"{prefix}_{s_name}", 0.095, (sx, spheres_y, 0.315), mat=s_mat, parent=root, segs=28, rings=16)

    # 3. 8-Step AgX Log/Tone-Mapping Step Wedge Bar along front plinth
    for si in range(8):
        tx = -0.490 + si * 0.140
        std.rbox(f"{prefix}_wedge_{si}", (0.128, 0.080, 0.036), (tx, spheres_y - 0.210, 0.068),
                 mat=M[f"wedge_{si}"], parent=root, bev=0.002)


def mats():
    S = std._srgb
    d = {}
    # Macbeth 24 patches
    for idx, hex_c in enumerate(MACBETH_HEX):
        d[f"mac_{idx:02d}"] = std._principled(f"macbeth_patch_{idx:02d}", S(hex_c), rough=0.55, noise=0.01)

    # 8-Step tonal wedge (from 2% shadow toe to 98% AgX highlight roll-off)
    wedge_hexes = ["#0A0A0B", "#1C1D20", "#34363B", "#52565C", "#767B82", "#A0A5AC", "#CFD4D9", "#F7F9FA"]
    for si, wh in enumerate(wedge_hexes):
        d[f"wedge_{si}"] = std._principled(f"agx_step_wedge_{si}", S(wh), rough=0.35, noise=0.0)

    # Look-dev calibration spheres
    d["cal_chrome"] = std._principled("cal_sphere_chrome", S("#F0F4F8"), rough=0.015, metal=1.0, noise=0.0)
    d["cal_grey18"] = std._principled("cal_sphere_grey18", (0.18, 0.18, 0.18), rough=0.48, metal=0.0, noise=0.0)
    d["cal_white"] = std._principled("cal_sphere_white90", (0.88, 0.88, 0.86), rough=0.45, metal=0.0, noise=0.0)
    d["cal_black"] = std._principled("cal_sphere_gloss_black", (0.02, 0.02, 0.022), rough=0.08, coat=0.9, noise=0.0)
    d["chart_bezel"] = std._principled("chart_frame_matte", S("#181A1D"), rough=0.50, metal=0.3)

    # Variant 1 Palette: Film 01 Residential Warm Evening (Darker architectural paint/tile + warm 2900K roll-off + popping pipes)
    d["f01_wall_slate"] = std._principled("f01_dimmed_warm_charcoal", S("#242220"), rough=0.68, noise=0.05)
    d["f01_floor_tile"] = std._principled("f01_dark_porcelain_tile", S("#1C1A18"), rough=0.32, coat=0.25, noise=0.04)
    d["f01_walnut_trim"] = std._principled("f01_evening_walnut", S("#4A3222"), rough=0.38, noise=0.05)
    d["f01_2900k_glow"] = std._principled("f01_warm_2900k_sconce", S("#FFE0B2"), rough=0.20, emis=S("#FFA726"), emis_s=4.5, noise=0.0)
    d["f01_pipe_hot_pop"] = std._principled("f01_pipe_crimson_pop", S("#E51C23"), rough=0.28, emis=S("#D50000"), emis_s=0.85, noise=0.02)
    d["f01_pipe_cold_pop"] = std._principled("f01_pipe_cobalt_pop", S("#0077FF"), rough=0.28, emis=S("#0066EE"), emis_s=0.85, noise=0.02)

    # Variant 2 Palette: Film 02 Spa Keynote Clean (Luxury neutral-warm travertine & champagne brass)
    d["f02_travertine"] = std._principled("f02_roman_travertine", S("#DFD5C6"), rough=0.36, coat=0.15, noise=0.06, bump=0.04)
    d["f02_alabaster"] = std._principled("f02_warm_alabaster_plaster", S("#EFEBE4"), rough=0.52, noise=0.04)
    d["f02_brass_champ"] = std._principled("f02_champagne_brushed_brass", S("#D4AF6A"), rough=0.24, metal=1.0, noise=0.04)
    d["f02_keynote_glow"] = std._principled("f02_soft_warm_cove", S("#FFF9E6"), rough=0.20, emis=S("#FFE8B3"), emis_s=3.2, noise=0.0)

    # Variant 3 Palette: Film 04 Factory Steel Precision (Cool industrial slate-blue & 316L stainless + safety accents)
    d["f04_slate_wall"] = std._principled("f04_industrial_slate_blue", S("#1E293B"), rough=0.46, metal=0.25, noise=0.05)
    d["f04_epoxy_floor"] = std._principled("f04_factory_epoxy_slate", S("#263445"), rough=0.26, coat=0.45, noise=0.03)
    d["f04_ss316"] = std._principled("f04_stainless_316L_precision", S("#CFD8DC"), rough=0.18, metal=1.0, noise=0.04)
    d["f04_safety_amber"] = std._principled("f04_safety_thermal_amber", S("#FFAB00"), rough=0.25, emis=S("#FF9100"), emis_s=2.8, noise=0.0)
    d["f04_cool_daylight"] = std._principled("f04_cool_5600k_strip", S("#E0F7FA"), rough=0.20, emis=S("#80DEEA"), emis_s=3.8, noise=0.0)

    return d


# ---------------------------------------------------------------- Variant 1: film01_residential_warm_evening
def build_film01_residential_warm_evening(x_offset, M):
    """Darker architectural paint/tile grade, warm 2900K interior roll-off, AgX High Contrast, popping red/blue pipes."""
    root = std.root("grade_presets__film01_residential_warm_evening", loc=(x_offset, 0, 0))

    # 1. Architectural Corner Vignette Stage (1720 x 1040 x 1500 mm)
    std.rbox("f01_floor_slab", (1.720, 1.040, 0.050), (0, 0, 0.025), mat=M["f01_floor_tile"], parent=root, bev=0.004)
    std.rbox("f01_back_wall", (1.720, 0.060, 1.450), (0, 0.490, 0.775), mat=M["f01_wall_slate"], parent=root, bev=0.004)
    # Architectural walnut acoustic slat feature on left of back wall
    for si in range(7):
        sx = -0.740 + si * 0.065
        std.rbox(f"f01_walnut_slat_{si}", (0.032, 0.028, 1.380), (sx, 0.450, 0.760), mat=M["f01_walnut_trim"], parent=root, bev=0.002)

    # 2. Warm 2900K Tungsten Architectural Cove & Wall Sconce Light Strip (demonstrating warm highlight roll-off)
    std.rbox("f01_cove_valance", (1.640, 0.120, 0.045), (0, 0.410, 1.440), mat=M["f01_walnut_trim"], parent=root, bev=0.003)
    std.rbox("f01_2900k_emitter", (1.580, 0.040, 0.022), (0, 0.410, 1.405), mat=M["f01_2900k_glow"], parent=root, bev=0.002)

    # 3. High-Saturation AVITOR Hot (Red) & Chilled (Blue) Pipes routing across the dimmed evening wall so they pop
    pts_hot = [Vector((-0.780, 0.390, 1.180)), Vector((0.720, 0.390, 1.180)), Vector((0.720, 0.390, 0.320))]
    ob_h, _ = mep.sweep("f01_pop_pipe_hot", bpy.context.scene.collection, mep.fillet(pts_hot, 0.14), 0.042, M["f01_pipe_hot_pop"], nseg=20, cap=True)
    ob_h.parent = root

    pts_cold = [Vector((-0.780, 0.390, 1.020)), Vector((0.560, 0.390, 1.020)), Vector((0.560, 0.390, 0.320))]
    ob_c, _ = mep.sweep("f01_pop_pipe_cold", bpy.context.scene.collection, mep.fillet(pts_cold, 0.14), 0.042, M["f01_pipe_cold_pop"], nseg=20, cap=True)
    ob_c.parent = root

    # 4. Macbeth 24-Patch ColorChecker, 4 Look-Dev Spheres & 8-Step AgX Tone Wedge
    build_macbeth_and_spheres(root, "f01", (0.0, 0.220, 0.620), -0.140, M)

    # 5. Front Spec Badge
    std.rbox("f01_badge_plate", (0.820, 0.020, 0.110), (0, -0.510, 0.110), mat=M["chart_bezel"], parent=root, bev=0.003)
    std.text_plate("f01_badge_txt", "FILM 01 WARM EVENING 2900K + AGX", 0.038, (0, -0.522, 0.110), M["f01_2900k_glow"], parent=root)

    return root


# ---------------------------------------------------------------- Variant 2: film02_spa_keynote_clean
def build_film02_spa_keynote_clean(x_offset, M):
    """Editorial luxury neutral-warm travertine & brass grade with soft highlight compression and crisp shadow separation."""
    root = std.root("grade_presets__film02_spa_keynote_clean", loc=(x_offset, 0, 0))

    # 1. Luxury Roman Travertine & Warm Alabaster Stage
    std.rbox("f02_floor_travertine", (1.720, 1.040, 0.050), (0, 0, 0.025), mat=M["f02_travertine"], parent=root, bev=0.004)
    std.rbox("f02_back_wall_alabaster", (1.720, 0.060, 1.450), (0, 0.490, 0.775), mat=M["f02_alabaster"], parent=root, bev=0.004)
    # Bookmatched travertine pilaster slab & brushed champagne brass architectural reveal trim
    std.rbox("f02_travertine_pilaster", (0.520, 0.045, 1.380), (-0.520, 0.445, 0.760), mat=M["f02_travertine"], parent=root, bev=0.004)
    for bx in (-0.780, -0.255, 0.780):
        std.rbox(f"f02_brass_inlay_{bx:+.2f}", (0.022, 0.055, 1.380), (bx, 0.445, 0.760), mat=M["f02_brass_champ"], parent=root, bev=0.002)

    # 2. Soft Editorial Cove Illumination & Brushed Champagne Brass Header Pipes
    std.rbox("f02_cove_baffle", (1.640, 0.120, 0.045), (0, 0.410, 1.440), mat=M["f02_brass_champ"], parent=root, bev=0.003)
    std.rbox("f02_soft_cove_led", (1.580, 0.040, 0.022), (0, 0.410, 1.405), mat=M["f02_keynote_glow"], parent=root, bev=0.002)

    pts_brass = [Vector((-0.760, 0.390, 1.150)), Vector((0.680, 0.390, 1.150)), Vector((0.680, 0.390, 0.320))]
    ob_b, _ = mep.sweep("f02_brass_header", bpy.context.scene.collection, mep.fillet(pts_brass, 0.14), 0.040, M["f02_brass_champ"], nseg=20, cap=True)
    ob_b.parent = root
    pts_hw = [Vector((-0.760, 0.390, 1.000)), Vector((0.540, 0.390, 1.000)), Vector((0.540, 0.390, 0.320))]
    ob_hw, _ = mep.sweep("f02_spa_hw_pipe", bpy.context.scene.collection, mep.fillet(pts_hw, 0.14), 0.038, M["f01_pipe_hot_pop"], nseg=20, cap=True)
    ob_hw.parent = root

    # 3. Macbeth 24-Patch Chart, 4 Look-Dev Spheres & 8-Step AgX Tone Wedge
    build_macbeth_and_spheres(root, "f02", (0.0, 0.220, 0.620), -0.140, M)

    # 4. Front Spec Badge
    std.rbox("f02_badge_plate", (0.820, 0.020, 0.110), (0, -0.510, 0.110), mat=M["chart_bezel"], parent=root, bev=0.003)
    std.text_plate("f02_badge_txt", "FILM 02 SPA KEYNOTE TRAVERTINE", 0.038, (0, -0.522, 0.110), M["f02_keynote_glow"], parent=root)

    return root


# ---------------------------------------------------------------- Variant 3: film04_factory_steel_precision
def build_film04_factory_steel_precision(x_offset, M):
    """Cool industrial slate-blue & stainless steel grade with high micro-contrast and saturated safety/thermal accents."""
    root = std.root("grade_presets__film04_factory_steel_precision", loc=(x_offset, 0, 0))

    # 1. Cool Industrial Slate-Blue & Epoxy Factory Floor Stage
    std.rbox("f04_floor_epoxy", (1.720, 1.040, 0.050), (0, 0, 0.025), mat=M["f04_epoxy_floor"], parent=root, bev=0.004)
    std.rbox("f04_back_wall_slate", (1.720, 0.060, 1.450), (0, 0.490, 0.775), mat=M["f04_slate_wall"], parent=root, bev=0.004)

    # Brushed 316L Stainless Steel Industrial Cladding Ribbed Panel & Safety Yellow Hazard Stripe
    for ri in range(6):
        rx = -0.740 + ri * 0.075
        std.rbox(f"f04_ss316_rib_{ri}", (0.042, 0.030, 1.380), (rx, 0.445, 0.760), mat=M["f04_ss316"], parent=root, bev=0.002)
    std.rbox("f04_safety_hazard_bar", (1.680, 0.018, 0.055), (0, 0.452, 0.140), mat=M["f04_safety_amber"], parent=root, bev=0.002)

    # 2. Cool 5600K Industrial High-Bay Linear Batten & 316L Stainless / Chilled Process Headers
    std.rbox("f04_batten_housing", (1.640, 0.120, 0.045), (0, 0.410, 1.440), mat=M["f04_ss316"], parent=root, bev=0.003)
    std.rbox("f04_5600k_emitter", (1.580, 0.040, 0.022), (0, 0.410, 1.405), mat=M["f04_cool_daylight"], parent=root, bev=0.002)

    pts_ss = [Vector((-0.760, 0.390, 1.180)), Vector((0.700, 0.390, 1.180)), Vector((0.700, 0.390, 0.320))]
    ob_ss, _ = mep.sweep("f04_ss316_process_pipe", bpy.context.scene.collection, mep.fillet(pts_ss, 0.14), 0.044, M["f04_ss316"], nseg=20, cap=True)
    ob_ss.parent = root
    pts_chw = [Vector((-0.760, 0.390, 1.020)), Vector((0.550, 0.390, 1.020)), Vector((0.550, 0.390, 0.320))]
    ob_chw, _ = mep.sweep("f04_chw_process_pipe", bpy.context.scene.collection, mep.fillet(pts_chw, 0.14), 0.042, M["f01_pipe_cold_pop"], nseg=20, cap=True)
    ob_chw.parent = root

    # 3. Macbeth 24-Patch Chart, 4 Look-Dev Spheres & 8-Step AgX Tone Wedge
    build_macbeth_and_spheres(root, "f04", (0.0, 0.220, 0.620), -0.140, M)

    # 4. Front Spec Badge
    std.rbox("f04_badge_plate", (0.820, 0.020, 0.110), (0, -0.510, 0.110), mat=M["chart_bezel"], parent=root, bev=0.003)
    std.text_plate("f04_badge_txt", "FILM 04 FACTORY STEEL PRECISION", 0.038, (0, -0.522, 0.110), M["f04_cool_daylight"], parent=root)

    return root


# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()
    build_compositor_grade_nodegroups()

    print("Building grade_presets (3 variants)...")
    r_f01 = build_film01_residential_warm_evening(0.0, M)
    r_f02 = build_film02_spa_keynote_clean(2.2, M)
    r_f04 = build_film04_factory_steel_precision(4.4, M)
    roots = [r_f01, r_f02, r_f04]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total grade_presets tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("grade_presets", roots, here=HERE,
                    proof_views=((-30, 14), (0, 8), (145, 16)),
                    res=720, samples=48, extra_dist=1.16)
    elapsed = time.time() - t0
    print(f"FINISHED grade_presets: {st} (rendered and finished in {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
