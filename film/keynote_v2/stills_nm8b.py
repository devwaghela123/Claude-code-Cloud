"""Three rebuilt stills (round 2), after Antigravity's 1:1 review of nm8_stills_v1
(docs/reviews/2026-11-27_nm8_stills_review.md). Built by Claude, 27 Nov 2026, through the one canonical stack.

  1 study_sunrise    neutral plaster, 25 mm ceiling shadow gap, bespoke walnut desk + Poly Haven armchair, framed art,
                     1-way cassette with its cool-air veil inside the upper frame, terrace + foliage + wall outside
  2 roof_court       rooftop AVITOR court at sunrise: luminous sky, timber pergola carries the pipe hangers (no rod
                     ends in open sky), planters with real plants, 1:1 AVITOR + tank + four-pipe bundle
  3 laundry_morning  washer fed by visible hot / cold wall valves (mep.py), marble counter with a real sink opening,
                     brass gooseneck tap pouring backlit IOR 1.333 hot water with steam, foliage outside

Needs the 2K maps and Poly Haven models: AVITOR_WORK_DIR=/tmp/avitor_new_method_cache python antigravity_method/lib/fetch_assets.py
Local check:  python film/keynote_v2/stills_nm8b.py --preview 1,2,3 <out_dir> [width] [spp]   (also writes 1:1 crops)
Build:        SET_BLEND=/tmp/stills_nm8b.blend SET_RES=1920x1080 python film/keynote_v2/stills_nm8b.py
"""
import math
import os
import sys

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for _p in ("assets/standard/_lib", "assets/standard/arch_kit", "assets/standard/pipe_kit", "film/lib", "film/tools",
           "film/keynote_v2"):
    fp = os.path.join(REPO, _p)
    if fp not in sys.path:
        sys.path.insert(0, fp)
os.environ.setdefault("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")

import archkit as K     # noqa: E402
import home_v2 as HV    # noqa: E402
import light_check      # noqa: E402
import lookdev          # noqa: E402
import mep              # noqa: E402
import preflight        # noqa: E402
import std              # noqa: E402
import style            # noqa: E402

REQUIRES = ["assets", "antigravity_method", "film/keynote_v2", "film/lib", "film/tools"]
PH = os.path.join(REPO, "assets", "library", "polyhaven")
ART = os.path.join(REPO, "antigravity_method", "art")
HDRI = {"morning": "kloofendal_48d_partly_cloudy_puresky", "dusk": "evening_road_01_puresky"}

sc = std.reset()
C = sc.collection
K.reset_materials()
M = K.mats()
SHOTS = []
MISSING = []


def coll(name):
    c = bpy.data.collections.new(name)
    C.children.link(c)
    return c


def put(c, asset, root, name, loc, rz_deg=0.0):
    return HV.place(HV.load(asset, root), name, loc, math.radians(rz_deg), c)


def ph(c, model, name, loc, rz=0.0, s=1.0):
    o = HV._try_place_polyhaven(c, model, name, loc, rz, s, ground_z=loc[2])
    if o is None:
        MISSING.append(f"{model} ({name})")
    return o


def bb_light(c, name, kind, loc, energy, temp, size=0.1, size_y=None, target=None, spread=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    if kind == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size
        ld.size_y = size_y if size_y is not None else size
        if spread:
            ld.spread = math.radians(spread)
    else:
        ld.shadow_soft_size = size
    ld.use_nodes = True
    nt = ld.node_tree
    b = nt.nodes.new("ShaderNodeBlackbody")
    b.inputs["Temperature"].default_value = temp
    nt.links.new(b.outputs["Color"], nt.nodes["Emission"].inputs["Color"])
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    c.objects.link(o)
    return o


def emit_mat(name, rgb, strength):
    return std._principled(name, rgb, rough=0.5, emis=rgb, emis_s=strength, noise=0.0, unclamped=True)


# 2K Poly Haven maps (fetched), neutral walls, sat_mult kept low so bounces never turn the room brown
MAT = {
    "wall":    M["plaster_int"],          # neutral Plaster001, sat 0.35, albedo 0.72 (archkit, fixed 27 Nov)
    "ceiling": M["plaster_int"],
    "oak":     std.pbr_mat("b_oak", tex_id="oak_veneer_01", uv_scale=(0.6, 0.6), base_tint=(0.96, 0.90, 0.82),
                           target_albedo=0.34, sat_mult=0.85, rough_to=(0.30, 0.50), normal_strength=0.22, coat=0.10, ao_dark=0.18),
    "walnut":  std.pbr_mat("b_walnut", tex_id="fine_grained_wood", uv_scale=(0.75, 0.55), base_tint=(0.52, 0.31, 0.18),
                           val_mult=0.76, sat_mult=1.0, rough_to=(0.28, 0.46), normal_strength=0.26, ao_dark=0.22),
    "marble":  std.pbr_mat("b_marble", tex_id="marble_01", uv_scale=(0.55, 0.55), base_tint=(0.97, 0.96, 0.94),
                           target_albedo=0.62, sat_mult=0.5, rough_to=(0.12, 0.28), normal_strength=0.14, coat=0.22, ao_dark=0.16),
    "pietra":  std.pbr_mat("b_pietra", tex_id="marble_01", uv_scale=(0.55, 0.55), base_tint=(0.18, 0.185, 0.195),
                           val_mult=0.58, sat_mult=0.22, rough_to=(0.14, 0.30), normal_strength=0.16, coat=0.25, ao_dark=0.22),
    "terrazzo": std.pbr_mat("b_terrazzo", tex_id="terrazzo_tiles", uv_scale=(0.65, 0.65), base_tint=(0.86, 0.84, 0.80),
                            val_mult=0.92, sat_mult=0.40, rough_to=(0.24, 0.44), normal_strength=0.2, ao_dark=0.18),
    "pavers":  std.pbr_mat("b_pavers", tex_id="concrete_pavers_02", uv_scale=(0.55, 0.55), base_tint=(0.96, 0.93, 0.88),
                           target_albedo=0.40, sat_mult=0.6, rough_to=(0.55, 0.85), normal_strength=0.4, ao_dark=0.18),
    "beige":   std.pbr_mat("b_beige_ext", tex_id="beige_wall_001", uv_scale=(0.45, 0.45), base_tint=(0.95, 0.92, 0.87),
                           target_albedo=0.58, sat_mult=0.45, rough_to=(0.62, 0.88), normal_strength=0.28, ao_dark=0.16),
    "linen":   std.pbr_mat("b_linen", tex_id="rough_linen", uv_scale=(1.4, 1.4), base_tint=(0.93, 0.91, 0.87),
                           target_albedo=0.62, sat_mult=0.4, rough_to=(0.82, 0.96), normal_strength=0.3, sheen=0.6),
    "linen_b": std.pbr_mat("b_linen_blue", tex_id="rough_linen", uv_scale=(1.4, 1.4), base_tint=(0.52, 0.62, 0.70),
                           target_albedo=0.34, sat_mult=0.9, rough_to=(0.82, 0.96), normal_strength=0.3, sheen=0.6),
    "lawn":    std.pbr_mat("b_lawn", tex_id="leafy_grass", folder=os.path.join(PH, "tex"), uv_scale=(0.25, 0.25),
                           base_tint=(0.72, 0.82, 0.58), target_albedo=0.16, rough_to=(0.75, 0.96), normal_strength=0.6),
    "plenum":  std._principled("b_plenum", (0.025, 0.025, 0.027), rough=0.9, noise=0.0),
    "brass":   std.metal_mat("b_brass", "#CBA972", rough=0.22, metallic=0.96, bump_str=0.015),
    "bronze":  std.metal_mat("b_bronze", "#1A1918", rough=0.30, metallic=0.88, bump_str=0.015),
    "sink":    std.metal_mat("b_sink", "#1E2022", rough=0.42, metallic=0.65, bump_str=0.02),
    "ceramic": std._principled("b_ceramic", (0.82, 0.82, 0.80), rough=0.12, coat=0.4, noise=0.0),
    "lamp":    emit_mat("b_lamp_opal", (1.0, 0.84, 0.62), 4.0),
}


def room(c, name, x0, y0, W, D, H, floor_mat, back_open=(), t=0.2):
    """Four plastered walls, a ceiling with a 25 mm shadow gap to the walls and a dark plenum above it."""
    K.box(c, f"{name}_Floor", (x0 - t, y0 - t, -0.12), (x0 + W + t, y0 + D + t, 0.0), floor_mat)
    g = 0.025
    K.box(c, f"{name}_Ceiling", (x0 + g, y0 + g, H), (x0 + W - g, y0 + D - g, H + 0.06), MAT["ceiling"], 0.003)
    K.box(c, f"{name}_Plenum", (x0 - t, y0 - t, H + 0.12), (x0 + W + t, y0 + D + t, H + 0.20), MAT["plenum"])
    if back_open:
        K.wall(c, f"{name}_Back", x0 - t, x0 + W + t, 0.0, H + 0.12, y0 + D, t, MAT["wall"], back_open)
    else:
        K.box(c, f"{name}_Back", (x0 - t, y0 + D, 0.0), (x0 + W + t, y0 + D + t, H + 0.12), MAT["wall"], 0.004)
    K.box(c, f"{name}_Front", (x0 - t, y0 - t, 0.0), (x0 + W + t, y0, H + 0.12), MAT["wall"], 0.004)
    K.box(c, f"{name}_WallL", (x0 - t, y0, 0.0), (x0, y0 + D, H + 0.12), MAT["wall"], 0.003)
    K.box(c, f"{name}_WallR", (x0 + W, y0, 0.0), (x0 + W + t, y0 + D, H + 0.12), MAT["wall"], 0.003)
    for nm, lo, hi in (("L", (x0, y0, 0.0), (x0 + 0.012, y0 + D, 0.09)), ("R", (x0 + W - 0.012, y0, 0.0), (x0 + W, y0 + D, 0.09)),
                       ("B", (x0, y0 + D - 0.012, 0.0), (x0 + W, y0 + D, 0.09))):
        K.box(c, f"{name}_Skirt{nm}", lo, hi, MAT["bronze"])


def outside(c, name, x0, x1, yw, z0=0.0):
    """Three depth layers outside a window: terrace deck + low coping, foliage, a lit textured compound wall + tree."""
    K.box(c, f"{name}_Deck", (x0 - 3.0, yw + 0.2, z0 - 0.12), (x1 + 3.0, yw + 3.2, z0 - 0.03), M["stone"])
    K.box(c, f"{name}_Coping", (x0 - 3.0, yw + 3.2, z0 - 0.12), (x1 + 3.0, yw + 3.5, z0 + 0.45), M["stone"], 0.004)
    K.box(c, f"{name}_Lawn", (x0 - 9.0, yw + 3.5, z0 - 0.15), (x1 + 9.0, yw + 12.0, z0 - 0.05), MAT["lawn"])
    K.box(c, f"{name}_CompoundWall", (x0 - 9.0, yw + 10.5, z0 - 0.05), (x1 + 9.0, yw + 10.8, z0 + 2.6), MAT["beige"], 0.004)
    xm = (x0 + x1) / 2
    ph(c, "tree_small_02", f"{name}_Tree", (x1 + 1.2, yw + 6.0, z0 - 0.05), 65.0, 1.6)
    for k, x in enumerate((x0 + 0.1, x1 - 0.2)):          # planters standing on the deck (nothing floats over the coping)
        K.box(c, f"{name}_Planter{k}", (x - 0.35, yw + 1.0, z0 - 0.03), (x + 0.35, yw + 1.6, z0 + 0.42), M["concrete"], 0.006)
        ph(c, "potted_plant_02", f"{name}_DeckPlant{k}", (x, yw + 1.3, z0 + 0.42), 40.0 * k, 1.1)


def cam(name, loc, target, lens=28.0, fstop=4.5, focus=None, shift_y=0.0, level=True):
    cd = bpy.data.cameras.new(name)
    o = bpy.data.objects.new(name, cd)
    C.objects.link(o)
    o.location = loc
    lookdev.aim_camera(o, target, lens_mm=lens, fstop=fstop,
                       focus_dist=(Vector(focus or target) - Vector(loc)).length, shift_y=shift_y, level=level)
    return o


def shot(name, camera, mode, exposure, world, ws, wr, sun=None, subjects=(), mep_check=False, crops=()):
    SHOTS.append(dict(name=name, cam=camera, mode=mode, exposure=exposure, world=world, ws=ws, wr=wr, sun=sun,
                      subjects=subjects, mep=mep_check, crops=crops))


# ====================================================================== 1  study at sunrise
def s_study(ox=0.0):
    c = coll("S1_Study")
    W, D, H = 4.6, 4.2, 3.0
    wx0, wx1, wz0, wz1 = 0.55, 3.45, 0.50, 2.70
    room(c, "Study", ox, 0.0, W, D, H, MAT["oak"], back_open=[(ox + wx0, ox + wx1, wz0, wz1)])
    K.window(c, "Study_Win", ox + wx0, ox + wx1, wz0, wz1, D, t=0.2, panes=2, sill=True)
    outside(c, "StudyOut", ox + wx0, ox + wx1, D)
    # bespoke walnut desk (waterfall slab legs) in front of the window, armchair on the room side facing it
    dx, dy = ox + 2.0, D - 0.85
    K.box(c, "Study_DeskTop", (dx - 0.80, dy - 0.36, 0.72), (dx + 0.80, dy + 0.36, 0.76), MAT["walnut"], 0.004)
    for k, x in enumerate((dx - 0.80, dx + 0.76)):
        K.box(c, f"Study_DeskLeg{k}", (x, dy - 0.36, 0.0), (x + 0.04, dy + 0.36, 0.72), MAT["walnut"], 0.004)
    K.box(c, "Study_DeskModesty", (dx - 0.76, dy + 0.30, 0.32), (dx + 0.76, dy + 0.33, 0.72), MAT["walnut"], 0.003)
    ph(c, "modern_arm_chair_01", "Study_Chair", (dx - 0.15, dy - 0.85, 0.0), 180.0 + 12.0, 1.0)
    # desk lamp (opal shade, a real practical) and objects
    K.cyl(c, "Study_LampStem", 0.008, (dx - 0.62, dy + 0.12, 0.76), (dx - 0.62, dy + 0.12, 1.02), MAT["brass"], 16)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=(dx - 0.62, dy + 0.12, 1.09), segments=32, ring_count=16)
    g = bpy.context.active_object
    g.name = "Study_LampGlobe"
    g.data.materials.append(emit_mat("b_lamp_opal_dim", (1.0, 0.84, 0.62), 1.6))
    for p in g.data.polygons:
        p.use_smooth = True
    for cc in list(g.users_collection):
        cc.objects.unlink(g)
    c.objects.link(g)
    bb_light(c, "Study_LampLight", "POINT", (dx - 0.62, dy + 0.12, 1.09), 12.0, 2700.0, size=0.07)
    ph(c, "brass_vase_03", "Study_Vase", (dx + 0.45, dy + 0.10, 0.76), 10.0, 0.8)
    # right wall: built-in walnut library in a recess, books, ceramics; left wall: framed art
    K.box(c, "Study_LibBack", (ox + W - 0.02, 0.6, 0.0), (ox + W, 3.6, 2.4), MAT["linen"])
    for k, z in enumerate((0.0, 0.45, 0.90, 1.35, 1.80, 2.25)):
        K.box(c, f"Study_LibShelf{k}", (ox + W - 0.36, 0.6, z), (ox + W - 0.02, 3.6, z + 0.03 if k else 0.45), MAT["oak"], 0.003)
    for k, y in enumerate((0.6, 1.6, 2.6, 3.57)):
        K.box(c, f"Study_LibFin{k}", (ox + W - 0.38, y, 0.0), (ox + W - 0.02, y + 0.03, 2.4), MAT["oak"], 0.003)
    K.box(c, "Study_LibHead", (ox + W - 0.38, 0.6, 2.25), (ox + W, 3.63, 2.4), MAT["oak"], 0.003)
    props = (("book_encyclopedia_set_01", 0.75, 0.48, 0.8), ("ceramic_vase_01", 1.9, 0.48, 0.9), ("wicker_basket_01", 2.9, 0.03, 0.9),
             ("standing_picture_frame_01", 0.9, 0.93, 0.9), ("ceramic_vase_03", 2.2, 0.93, 0.8), ("book_encyclopedia_set_01", 2.8, 1.38, 0.6),
             ("brass_vase_03", 1.0, 1.38, 0.7), ("wall_clock", 2.0, 1.83, 0.6), ("potted_plant_04", 3.0, 1.83, 0.6))
    for k, (mdl, y, z, sc_) in enumerate(props):
        ph(c, mdl, f"Study_Prop{k}", (ox + W - 0.20, y + 0.15, z), 90.0 if "book" in mdl else 25.0 * k, sc_)
    
    ph(c, "potted_plant_01", "Study_Plant", (ox + 0.45, D - 0.45, 0.0), 30.0, 1.25)
    K.box(c, "Study_ArtFrame", (ox + 0.0, 1.05, 1.05), (ox + 0.035, 2.45, 2.05), MAT["bronze"], 0.003)
    std.image_plane("Study_Art", os.path.join(ART, "gallery_art_01.png"), 1.30, 0.90, (ox + 0.037, 1.75, 1.55),
                    rot=(math.pi / 2, 0, -math.pi / 2))
    K.box(c, "Study_Rug", (ox + 0.9, 0.7, 0.0), (ox + 3.3, 2.9, 0.012), MAT["linen"], 0.004)
    # 1-way slot cassette between camera and window: its cool-air veil reads against the bright glass
    put(c, "cassette_1way", "STD_cassette_1way", "Study_Cassette", (ox + 2.0, 3.45, H), 0.0)
    lookdev.add_coanda_airflow(c, "Study_CoolAir", (ox + 2.0, 3.05, H - 0.28), (1.7, 1.3, 0.52), density=0.45)
    ca = bpy.data.materials.get("Study_CoolAir_Mat")
    if ca:                                   # gently readable against the window: a touch more self-light than the default
        for n in ca.node_tree.nodes:
            if n.bl_idname == "ShaderNodeVolumePrincipled":
                n.inputs["Emission Strength"].default_value = 0.035
    for k, (x, y) in enumerate(((W - 0.7, 1.2), (W - 0.7, 3.0))):
        lookdev.add_recessed_downlight(f"Study_DL{k}", (ox + x, y, H), "downlight_36deg.ies", power=85.0, temp_k=2850.0, coll=c)
    lookdev.add_recessed_downlight("Study_DLart", (ox + 0.6, 1.75, H), "downlight_36deg.ies", power=75.0, temp_k=2850.0, coll=c)
    cam_o = cam("Cam_1_study", (ox + 0.50, 0.35, 1.30), (ox + 2.55, D, 1.30), lens=24.0, fstop=4.5,
                focus=(dx, dy - 0.4, 0.9), shift_y=0.13)
    shot("study_sunrise", cam_o, "interior", 0.65, "morning", 0.80, 160.0,
         sun=dict(elev=22.0, az=28.0, energy=6.0, temp=4300.0), subjects=("Study_DeskTop",),
         crops=((0.45, 0.10), (0.55, 0.85)))


# ====================================================================== 2  rooftop court at sunrise
def s_roof(ox=60.0):
    c = coll("S2_Roof")
    X1 = ox
    CX0, CX1, CY0, CY1, CH = X1, X1 + 3.4, 0.2, 4.4, 2.4
    K.box(c, "Roof_Slab", (ox - 7.0, -7.0, -0.35), (ox + 9.0, 8.0, 0.0), MAT["pavers"])
    for nm, lo, hi in (("S", (ox - 7.0, -7.25, 0.0), (ox + 9.0, -7.0, 1.1)), ("N", (ox - 7.0, 8.0, 0.0), (ox + 9.0, 8.25, 1.1)),
                       ("E", (ox + 9.0, -7.25, 0.0), (ox + 9.25, 8.25, 1.1)), ("W", (ox - 7.25, -7.25, 0.0), (ox - 7.0, 8.25, 1.1))):
        K.box(c, f"Roof_Parapet{nm}", lo, hi, MAT["beige"], 0.004)
        K.box(c, f"Roof_Coping{nm}", (lo[0] - 0.04, lo[1] - 0.04, 1.1), (hi[0] + 0.04, hi[1] + 0.04, 1.16), M["stone"], 0.003)
    K.box(c, "Roof_Core", (ox - 4.2, -1.2, 0.0), (ox, 5.6, 3.1), MAT["beige"], 0.004)
    K.box(c, "Roof_CoreCap", (ox - 4.3, -1.3, 3.1), (ox + 0.1, 5.7, 3.22), M["stone"], 0.003)
    K.fins(c, "Roof_CoreCladding", ox - 1.7, ox - 0.15, -1.36, 0.0, 3.05, pitch=0.09, depth=0.05, thick=0.03)
    K.pivot_door(c, "Roof_CoreDoor", ox - 3.2, ox - 1.9, 0.0, 2.4, -1.2, setback=-0.09)
    # planters with real plants, a deck with lounge seating, a tree at the corner
    for i, (x, y, mdl) in enumerate(((5.0, -6.4, "potted_plant_02"), (7.6, -6.4, "shrub_01"), (8.4, -3.5, "potted_plant_04"),
                                     (8.4, 1.5, "shrub_02"), (8.4, 6.0, "potted_plant_02"))):
        K.box(c, f"Roof_Planter{i}", (ox + x - 0.45, y - 0.32, 0.0), (ox + x + 0.45, y + 0.32, 0.55), M["concrete"], 0.006)
        ph(c, mdl, f"Roof_Plant{i}", (ox + x, y, 0.55), 37.0 * i, 1.2 if "potted" in mdl else 0.9)
    ph(c, "tree_small_02", "Roof_Tree", (ox + 7.8, -1.0, 0.0), 20.0, 1.3)
    for k, x in enumerate((0.2, 3.3)):                   # two planters in front of the court, inside the frame
        K.box(c, f"Roof_FrontPlanter{k}", (ox + x - 0.4, -1.0, 0.0), (ox + x + 0.4, -0.4, 0.5), M["concrete"], 0.006)
        ph(c, "potted_plant_04" if k else "potted_plant_02", f"Roof_FrontPlant{k}", (ox + x, -0.7, 0.5), 30.0 * k, 1.0)
    K.box(c, "Roof_Deck", (ox + 4.4, -5.4, 0.0), (ox + 8.4, -1.8, 0.04), MAT["oak"], 0.003)
    ph(c, "sofa_02", "Roof_Sofa", (ox + 6.4, -4.6, 0.04), 0.0, 1.0)
    ph(c, "side_table_01", "Roof_SideTable", (ox + 7.6, -4.4, 0.04), 0.0, 1.0)
    # AVITOR's own court
    K.box(c, "Court_Floor", (CX0, CY0, 0.0), (CX1, CY1, 0.03), M["stone"], 0.004)
    K.box(c, "Court_Drain", (CX0 + 0.3, CY0 + 0.35, 0.028), (CX1 - 0.3, CY0 + 0.45, 0.034), M["steel"])
    K.box(c, "Court_WallN", (CX0, CY1, 0.0), (CX1 + 0.2, CY1 + 0.2, CH), MAT["beige"], 0.004)
    K.box(c, "Court_WallE", (CX1, CY0, 0.0), (CX1 + 0.2, CY1, CH), MAT["beige"], 0.004)
    K.coping(c, "Court_CapN", CX0, CX1 + 0.2, CY1, CY1 + 0.2, CH)
    K.coping(c, "Court_CapE", CY0, CY1, CX1, CX1 + 0.2, CH, axis="y")
    K.fins(c, "Court_Screen_L", CX0 + 0.05, CX0 + 0.65, CY0, 0.0, CH, pitch=0.11)
    K.fins(c, "Court_Screen_R", CX0 + 2.75, CX1, CY0, 0.0, CH, pitch=0.11)
    K.box(c, "Court_Head", (CX0, CY0 - 0.14, CH - 0.12), (CX1, CY0 + 0.02, CH), M["alu"], 0.003)
    gate = bpy.data.collections.new("Roof_Gate")
    c.children.link(gate)
    K.fins(gate, "RGate", -1.15, 0.0, 0.0, 0.05, CH - 0.15, pitch=0.11)
    piv = bpy.data.objects.new("Roof_GatePivot", None)
    c.objects.link(piv)
    piv.location = (CX0 + 2.75, CY0, 0.0)
    for o in gate.objects:
        o.parent = piv
    piv.location = (CX0 + 2.75, CY0 - 0.07, 0.0)
    piv.rotation_euler = (0, 0, math.radians(180))      # gate folded flat against the right screen
    K.box(c, "Court_Lamp", (CX1 - 0.07, 2.2, 1.92), (CX1, 2.36, 2.14), M["alu"], 0.004)
    bb_light(c, "Court_LampLight", "POINT", (CX1 - 0.12, 2.28, 2.03), 25.0, 2750.0, size=0.04)
    # timber pergola over the court's north half (it shades the tank and carries the pipe hangers)
    PZ = CH + 0.04                         # beams sit on the wall coping (and pocket into the core wall)
    for k in range(9):
        y = 2.30 + k * 0.25
        K.box(c, f"Court_Pergola{k}", (CX0 - 0.05, y, PZ), (CX1 + 0.2, y + 0.06, PZ + 0.16), MAT["oak"], 0.003)

    K.box(c, "Yard_Pad", (X1 + 0.3, 1.0, 0.03), (X1 + 2.0, 3.9, 0.12), M["concrete"], 0.006)
    av = put(c, "avitor", "STD_avitor__5tr_closed", "AVITOR_5TR", (X1 + 1.05, 1.60, 0.12), 0.0)
    tk = put(c, "hw_tank", "STD_hw_tank__L500_PLANT", "Tank_500L", (X1 + 1.25, 3.30, 0.12), 225.0)
    bpy.context.view_layer.update()

    mep.BEND.update(style.MEP_BEND)
    mep.FLOOR_Z = 0.03
    mep.SLAB_Z = PZ                      # hangers end on the pergola beams above, never in open sky
    mep.WALLS.append((Vector((X1 - 0.23, -1.2, 0.0)), Vector((X1, 5.6, 3.1))))
    P = {q: HV.port_world(av, f"PORT_{q}_1") for q in ("chw_supply", "chw_return", "hw_supply", "hw_return")}
    Tp = {q: HV.port_world(tk, f"PORT_{q}_1") for q in ("heat_in", "heat_out", "hw_supply", "hw_return")}
    for q, p in P.items():
        mep.port(f"AV_{q}", p, (-1, 0, 0))
    mep.port("TK_heat_in", Tp["heat_in"], (0, -1, 0))
    mep.port("TK_heat_out", Tp["heat_out"], (0, -1, 0))
    mep.port("TK_hw_supply", Tp["hw_supply"], (0, 0, 1))
    mep.port("TK_hw_return", Tp["hw_return"], (-1, 0, 0))
    XW, ZE = X1 + 0.12, 1.0
    LANE = {"chw_return": 2.80, "chw_supply": 2.95, "dhw_supply": 3.10, "dhw_return": 3.25}
    for q, y in LANE.items():
        mep.port(f"IN_{q}", (X1 - 0.12, y, ZE), (1, 0, 0), kind="wall")
    cold = {f: lookdev.pipe_flow_material("cold", f) for f in "SR"}
    hot = {f: lookdev.pipe_flow_material("hot", f) for f in "SR"}
    Rc, Rh = 0.026, 0.024
    s, r = P["chw_supply"], P["chw_return"]
    mep.run(c, "R_CHW_R", "cold", "R", [r, (XW, r.y, r.z), (XW, r.y, ZE), (XW, LANE["chw_return"], ZE),
                                         (X1 - 0.12, LANE["chw_return"], ZE)], Rc, "AV_chw_return", "IN_chw_return", cold["R"])
    mep.run(c, "R_CHW_S", "cold", "S", [s, (X1 + 0.25, s.y, s.z), (X1 + 0.25, s.y, ZE), (X1 + 0.25, LANE["chw_supply"], ZE),
                                         (X1 - 0.12, LANE["chw_supply"], ZE)], Rc, "AV_chw_supply", "IN_chw_supply", cold["S"])
    mep.BEND["tight"] = 0.07
    hs, hr, ti, to = P["hw_supply"], P["hw_return"], Tp["heat_in"], Tp["heat_out"]
    mep.run(c, "R_HEAT_S", "hot", "S", [hs, (X1 + 0.34, hs.y, hs.z), (X1 + 0.34, ti.y - 0.30, hs.z), (X1 + 0.34, ti.y - 0.30, ti.z),
                                         (ti.x, ti.y - 0.30, ti.z), ti], Rh, "AV_hw_supply", "TK_heat_in", hot["S"], size="tight")
    mep.run(c, "R_HEAT_R", "hot", "R", [hr, (hr.x - 0.10, hr.y, hr.z), (hr.x - 0.10, hr.y, 0.25), (hr.x - 0.10, to.y - 0.16, 0.25),
                                         (hr.x - 0.10, to.y - 0.16, to.z), (to.x, to.y - 0.16, to.z), to], Rh, "AV_hw_return", "TK_heat_out", hot["R"], size="tight")
    ts, tr = Tp["hw_supply"], Tp["hw_return"]
    zt = ts.z + 0.18
    mep.run(c, "R_DHW_S", "hot", "S", [ts, (ts.x, ts.y, zt), (ts.x, LANE["dhw_supply"], zt), (XW, LANE["dhw_supply"], zt),
                                        (XW, LANE["dhw_supply"], ZE), (X1 - 0.12, LANE["dhw_supply"], ZE)], Rh, "TK_hw_supply", "IN_dhw_supply", hot["S"])
    mep.run(c, "R_DHW_R", "hot", "R", [tr, (tr.x - 0.30, tr.y, tr.z), (tr.x - 0.30, LANE["dhw_return"], tr.z), (XW, LANE["dhw_return"], tr.z),
                                        (XW, LANE["dhw_return"], ZE), (X1 - 0.12, LANE["dhw_return"], ZE)], Rh, "TK_hw_return", "IN_dhw_return", hot["R"])
    G = mep.support_materials()
    for nm, p_, d_ in (("R_HEAT_S", Vector((X1 + 0.62, ti.y - 0.30, ti.z)), (1, 0, 0)),
                       ("R_HEAT_R", Vector((hr.x - 0.10, 2.0, 0.25)), (0, 1, 0)),
                       ("R_HEAT_R", Vector((X1 + 0.80, to.y - 0.16, to.z)), (1, 0, 0))):
        rr = mep.RUNS[nm]["r"]
        mep.ring(c, p_, Vector(d_), rr, G["galv"])
        foot = Vector((p_.x, p_.y, 0.12))
        mep._bar(c, p_ - Vector((0, 0, rr)), foot, 0.014, G["galv"])
        mep._plate(c, foot + Vector((0, 0, 0.006)), G["galv"])
        mep.RODS.append((p_ - Vector((0, 0, rr + 0.004)), foot, 0.014, nm))
        mep.RUNS[nm]["supports"].append(p_)
    mep.wall_sleeves(c)
    style.match_mep_supports(mep)
    K.box(c, "Roof_WallEntry", (X1, 2.66, ZE - 0.14), (X1 + 0.035, 3.39, ZE + 0.14), M["steel"])
    cam_o = cam("Cam_2_roof", (ox + 4.6, -4.8, 1.55), (ox + 1.5, 2.0, 1.10), lens=26.0, fstop=5.6,
                focus=(ox + 1.05, 1.6, 0.8), shift_y=0.06)
    shot("roof_court", cam_o, "exterior", -0.10, "morning", 0.85, 30.0,
         sun=dict(elev=10.0, az=40.0, energy=5.5, temp=3500.0), subjects=("AVITOR_5TR",), mep_check=True,
         crops=((0.45, 0.60), (0.40, 0.25)))


# ====================================================================== 3  laundry, morning
def s_laundry(ox=120.0):
    c = coll("S3_Laundry")
    W, D, H = 3.6, 3.0, 2.9
    wx0, wx1, wz0, wz1 = 2.15, 3.35, 1.20, 2.50
    room(c, "Laun", ox, 0.0, W, D, H, MAT["terrazzo"], back_open=[(ox + wx0, ox + wx1, wz0, wz1)])
    K.window(c, "Laun_Win", ox + wx0, ox + wx1, wz0, wz1, D, t=0.2, panes=1)
    outside(c, "LaunOut", ox + wx0, ox + wx1, D)
    # bespoke front-loader (white enamel body, chrome-ringed glass door), 200 mm off a finished pietra backsplash;
    # the AVITOR hot line (copper) and the cold line (CPVC) leave angle valves at counter height into its back inlets
    K.box(c, "Laun_Splash2", (ox + 0.02, D - 0.02, 0.0), (ox + 1.50, D, 1.12), MAT["pietra"], 0.002)
    enamel = std._principled("b_enamel", (0.86, 0.86, 0.85), rough=0.22, coat=0.5, noise=0.0)
    wx0, wx1, wyb, wh = ox + 0.40, ox + 1.00, D - 0.20, 0.85
    std.rbox("Laun_Washer", (wx1 - wx0, 0.58, wh), ((wx0 + wx1) / 2, wyb - 0.29, wh / 2), mat=enamel, bev=0.02, coll=c)
    K.box(c, "Laun_WasherPanel", (wx0 + 0.02, wyb - 0.585, wh - 0.13), (wx1 - 0.02, wyb - 0.575, wh - 0.02), MAT["bronze"], 0.002)
    K.cyl(c, "Laun_WasherKnob", 0.025, ((wx0 + wx1) / 2 + 0.15, wyb - 0.585, wh - 0.075), ((wx0 + wx1) / 2 + 0.15, wyb - 0.60, wh - 0.075), M["steel"], 24)
    dcx, dcz = (wx0 + wx1) / 2, 0.42
    std.torus("Laun_WasherRing", 0.205, 0.022, (dcx, wyb - 0.59, dcz), mat=M["steel"], rot=(math.pi / 2, 0, 0))
    K.cyl(c, "Laun_WasherGlass", 0.19, (dcx, wyb - 0.585, dcz), (dcx, wyb - 0.60, dcz), std.arch_glass("b_washer_glass", tint=(0.80, 0.86, 0.90), rough=0.03), 48)
    K.cyl(c, "Laun_WasherDrum", 0.18, (dcx, wyb - 0.40, dcz), (dcx, wyb - 0.42, dcz), M["steel"], 48)
    copper = std.metal_mat("b_copper", "#B06A3A", rough=0.30)
    cpvc = std._principled("b_cpvc", (0.78, 0.74, 0.62), rough=0.45, noise=0.0)
    mep.WALLS.append((Vector((ox - 0.2, D, 0.0)), Vector((ox + W + 0.2, D + 0.2, H))))
    for nm, px, kind, mat in (("Laun_HW", wx0 + 0.15, "hot", copper), ("Laun_CW", wx0 + 0.30, "cold", cpvc)):
        wp = Vector((px, D + 0.10, 0.95))
        ip = Vector((px, wyb, 0.70))
        mep.port(f"{nm}_wall", wp, (0, -1, 0), kind="wall")
        mep.port(f"{nm}_washer", ip, (0, 1, 0))
        mep.run(c, nm, kind, "S", [wp, (px, D - 0.06, 0.95), (px, D - 0.06, 0.70), ip], 0.009, f"{nm}_wall", f"{nm}_washer",
                mat, size="branch", supports=None)
        mep.valve(c, f"{nm}_Valve", nm, (px, D - 0.012, 0.95), kind)
    mep.wall_sleeves(c)
    # counter: walnut base, pietra marble top built around a real sink opening, undermount basin, brass gooseneck
    cx0, cx1, cy0, cy1, tz = ox + 1.55, ox + W, D - 0.64, D, 0.90
    K.box(c, "Laun_Base", (cx0 + 0.02, cy0 + 0.04, 0.08), (cx1, cy1, tz - 0.045), MAT["walnut"], 0.004)
    K.box(c, "Laun_Toe", (cx0 + 0.08, cy0 + 0.10, 0.0), (cx1, cy1, 0.08), MAT["bronze"])
    sx0, sx1, sy0, sy1 = ox + 2.35, ox + 3.00, cy0 + 0.12, cy1 - 0.14
    for nm, lo, hi in (("L", (cx0, cy0, tz - 0.045), (sx0, cy1, tz)), ("R", (sx1, cy0, tz - 0.045), (cx1, cy1, tz)),
                       ("F", (sx0, cy0, tz - 0.045), (sx1, sy0, tz)), ("B", (sx0, sy1, tz - 0.045), (sx1, cy1, tz))):
        K.box(c, f"Laun_Top{nm}", lo, hi, MAT["pietra"], 0.003)
    K.box(c, "Laun_Splash", (cx0, cy1 - 0.025, tz), (cx1, cy1, wz0 - 0.03), MAT["pietra"], 0.002)
    sb = tz - 0.20
    K.box(c, "Laun_SinkBot", (sx0, sy0, sb - 0.02), (sx1, sy1, sb), MAT["sink"], 0.003)
    for nm, lo, hi in (("N", (sx0, sy1, sb), (sx1, sy1 + 0.015, tz - 0.045)), ("S", (sx0, sy0 - 0.015, sb), (sx1, sy0, tz - 0.045)),
                       ("W", (sx0 - 0.015, sy0, sb), (sx0, sy1, tz - 0.045)), ("E", (sx1, sy0, sb), (sx1 + 0.015, sy1, tz - 0.045))):
        K.box(c, f"Laun_SinkWall{nm}", lo, hi, MAT["sink"], 0.002)
    K.cyl(c, "Laun_Drain", 0.036, ((sx0 + sx1) / 2, (sy0 + sy1) / 2 + 0.05, sb), ((sx0 + sx1) / 2, (sy0 + sy1) / 2 + 0.05, sb + 0.006), MAT["brass"], 24)
    bx, by = (sx0 + sx1) / 2, sy1 + 0.06
    K.cyl(c, "Laun_TapBase", 0.028, (bx, by, tz), (bx, by, tz + 0.02), MAT["brass"], 24)
    K.box(c, "Laun_TapLever", (bx + 0.03, by - 0.008, tz + 0.06), (bx + 0.11, by + 0.008, tz + 0.076), MAT["brass"], 0.004)
    pts = [Vector((bx, by, tz + 0.01 + k * 0.026)) for k in range(10)]
    ar, acz = 0.095, tz + 0.255
    acy = by - ar
    pts += [Vector((bx, acy + ar * math.cos(math.pi * k / 20), acz + ar * math.sin(math.pi * k / 20))) for k in range(1, 21)]
    tip_y = acy - ar
    pts.append(Vector((bx, tip_y, acz - 0.032)))
    mep.sweep("Laun_Gooseneck", c, pts, 0.0125, MAT["brass"])
    lookdev.add_water_stream_and_steam(c, "Laun_HotTap", (bx, tip_y, acz - 0.034), sb + 0.004, stream_r=0.0078, steam_density=1.4)
    # the backlight that makes water and steam visible: 300 W, 20 cm behind the stream, against dark pietra
    lookdev.add_recessed_downlight("Laun_DL_SteamBack", (bx + 0.05, tip_y + 0.20, H), "downlight_36deg.ies", power=300.0, temp_k=2900.0, coll=c)
    lookdev.add_recessed_downlight("Laun_DL_Washer", (ox + 0.80, 1.2, H), "downlight_55deg.ies", power=95.0, temp_k=2850.0, coll=c)
    lookdev.add_recessed_downlight("Laun_DL_Room", (ox + 1.8, 0.9, H), "downlight_55deg.ies", power=75.0, temp_k=2850.0, coll=c)
    ph(c, "ceramic_vase_02", "Laun_Vessel", (cx0 + 0.25, cy1 - 0.20, tz), 15.0, 0.8)
    ph(c, "potted_plant_04", "Laun_Herb", (cx1 - 0.25, cy1 - 0.22, tz), 40.0, 0.7)
    # left wall: two walnut shelves with folded linen (stacked flush, resting on the shelf), basket below
    for k, z in enumerate((1.35, 1.70)):
        K.box(c, f"Laun_Shelf{k}", (ox + 0.0, 0.30, z), (ox + 0.30, 1.70, z + 0.03), MAT["walnut"], 0.002)
        for j in range(3):
            y = 0.40 + j * 0.42
            for q in range(3 - (j + k) % 2):
                K.box(c, f"Laun_Towel{k}{j}{q}", (ox + 0.03, y, z + 0.03 + q * 0.05), (ox + 0.29, y + 0.34, z + 0.08 + q * 0.05),
                      MAT["linen"] if (j + q) % 2 else MAT["linen_b"], 0.012)
    ph(c, "potted_plant_02", "Laun_FloorPlant", (ox + 0.40, 0.55, 0.0), 0.0, 1.0)
    cam_o = cam("Cam_3_laundry", (ox + W - 0.45, 0.75, 1.35), (ox + 1.55, D, 0.95), lens=26.0, fstop=4.5,
                focus=(bx, tip_y, tz + 0.1), shift_y=0.02)
    shot("laundry_morning", cam_o, "interior", 0.80, "morning", 0.90, 200.0,
         sun=dict(elev=24.0, az=-20.0, energy=4.5, temp=4600.0), subjects=("Laun_Washer",), mep_check=True,
         crops=((0.75, 0.82), (0.30, 0.55)))


# ====================================================================== build
mep.reset()
mep.setup_aovs(bpy.context.view_layer)
print("BUILD study", flush=True)
s_study(0.0)
print("BUILD roof", flush=True)
s_roof(60.0)
print("BUILD laundry", flush=True)
s_laundry(120.0)
issues = [e for e in HV.ISSUES] + [f"MISSING POLYHAVEN MODEL: {m}" for m in MISSING]
for e in issues:
    print("ISSUE:", e)

w = bpy.data.worlds.new("NM8B_World")
sc.world = w
w.use_nodes = True
nt = w.node_tree
N, Lk = nt.nodes, nt.links
N.clear()
out = N.new("ShaderNodeOutputWorld")
tc = N.new("ShaderNodeTexCoord")
acc = None
BG = {}
for key, hd in HDRI.items():
    mp = N.new("ShaderNodeMapping")
    env = N.new("ShaderNodeTexEnvironment")
    env.image = std.load_img(os.path.join(PH, "hdri", f"{hd}_2k.hdr"), "Linear Rec.709")
    bg = N.new("ShaderNodeBackground")
    Lk.new(tc.outputs["Generated"], mp.inputs["Vector"])
    Lk.new(mp.outputs["Vector"], env.inputs["Vector"])
    mix = N.new("ShaderNodeMix")                 # cool sky through the glass, warm practicals inside
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["B"].default_value = (0.80, 0.90, 1.10, 1.0) if key == "morning" else (0.72, 0.86, 1.15, 1.0)
    Lk.new(env.outputs["Color"], mix.inputs["A"])
    Lk.new(mix.outputs["Result"], bg.inputs["Color"])
    BG[key] = (bg, mp)
    if acc is None:
        acc = bg.outputs["Background"]
    else:
        add = N.new("ShaderNodeAddShader")
        Lk.new(acc, add.inputs[0])
        Lk.new(bg.outputs["Background"], add.inputs[1])
        acc = add.outputs["Shader"]
Lk.new(acc, out.inputs["Surface"])

sun_d = bpy.data.lights.new("NM8B_Sun", "SUN")
sun_d.angle = math.radians(0.53)
sun_d.use_nodes = True
sbb = sun_d.node_tree.nodes.new("ShaderNodeBlackbody")
sun_d.node_tree.links.new(sbb.outputs["Color"], sun_d.node_tree.nodes["Emission"].inputs["Color"])
sun_o = bpy.data.objects.new("NM8B_Sun", sun_d)
C.objects.link(sun_o)

sc.frame_start, sc.frame_end = 1, len(SHOTS)
for f, s in enumerate(SHOTS, start=1):
    m = sc.timeline_markers.new(s["name"], frame=f)
    m.camera = s["cam"]
    for key, (bg, mp) in BG.items():
        bg.inputs["Strength"].default_value = s["ws"] if key == s["world"] else 0.0
        bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(s["wr"]))
        mp.inputs["Rotation"].keyframe_insert("default_value", frame=f)
    su = s["sun"] or dict(elev=30.0, az=0.0, energy=0.0, temp=5000.0)
    sun_d.energy = su["energy"]
    sun_d.keyframe_insert("energy", frame=f)
    sbb.inputs["Temperature"].default_value = su["temp"]
    sbb.inputs["Temperature"].keyframe_insert("default_value", frame=f)
    el, az = math.radians(su["elev"]), math.radians(su["az"])       # az: compass angle the light comes FROM (0 = +y)
    src = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun_o.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    sun_o.keyframe_insert("rotation_euler", frame=f)
    sc.view_settings.exposure = s["exposure"]
    sc.view_settings.keyframe_insert("exposure", frame=f)

_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in _argv
lookdev.setup_cycles(sc, res=(1920, 1080), samples=64, adaptive=0.015, volume_bounces=0, diffuse_bounces=6, exposure=0.0)
lookdev.setup_compositor(sc)
for f, s in enumerate(SHOTS, start=1):
    sc.frame_set(f)
    sc.camera = s["cam"]
    print(f"--- frame {f} {s['name']}")
    preflight.run_preflight(sc, mode=s["mode"], subjects=s["subjects"], check_mep=s["mep"], strict=not PREVIEW)
errs = mep.check()
if not PREVIEW and (errs or issues):
    raise SystemExit(f"BLOCKED: {len(errs)} pipe problems, {len(issues)} missing assets / issues")

if PREVIEW:
    import numpy as np
    i = _argv.index("--preview")          # --preview 1,2,3 <out_dir> [width] [spp]
    frs, outd = [int(x) for x in _argv[i + 1].split(",")], _argv[i + 2]
    res = int(_argv[i + 3]) if len(_argv) > i + 3 else 960
    spp = int(_argv[i + 4]) if len(_argv) > i + 4 else 24
    sc.render.resolution_x, sc.render.resolution_y = res, res * 9 // 16
    sc.cycles.samples = spp
    os.makedirs(outd, exist_ok=True)
    for fr in frs:
        s = SHOTS[fr - 1]
        sc.frame_set(fr)
        sc.camera = s["cam"]
        outp = os.path.join(outd, f"f{fr}_{s['name']}.png")
        sc.render.filepath = outp
        bpy.ops.render.render(write_still=True)
        light_check.audit_frame(outp, mode=s["mode"], label=s["name"])
        im = bpy.data.images.load(outp)            # 1:1 crops (hero + junctions) for the visual gate
        wv, hv = im.size
        px = np.array(im.pixels[:], dtype=np.float32).reshape(hv, wv, 4)
        for k, (cx, cy) in enumerate(s["crops"]):
            cw, ch = wv // 3, hv // 3
            x0 = int(min(max(cx * wv - cw / 2, 0), wv - cw))
            y0 = int(min(max((1 - cy) * hv - ch / 2, 0), hv - ch))
            crop = bpy.data.images.new(f"crop{fr}{k}", cw, ch)
            crop.pixels.foreach_set(px[y0:y0 + ch, x0:x0 + cw].ravel())
            crop.filepath_raw = os.path.join(outd, f"f{fr}_{s['name']}_crop{k}.png")
            crop.file_format = "PNG"
            crop.save()
elif not os.environ.get("KV2_NO_SAVE"):
    if os.environ.get("SET_RES"):
        sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ["SET_RES"].split("x"))
    sc.frame_set(1)
    sc.camera = SHOTS[0]["cam"]
    bpy.ops.file.pack_all()
    outb = os.environ.get("SET_BLEND", "/tmp/stills_nm8b.blend")
    bpy.ops.wm.save_as_mainfile(filepath=outb, compress=True)
    print("BUILT", outb, len(SHOTS), "cameras:", [s["name"] for s in SHOTS])
