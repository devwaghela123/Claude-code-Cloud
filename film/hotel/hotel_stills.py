"""AVITOR for Hotels: first screenshots (30 Nov 2026), through the one canonical stack (std + archkit + lookdev + mep +
preflight + light_check). Script: docs/films/08_hotel_spa/SCRIPT.md (v3).

  1 exterior_morning   the hotel (podium + 8 guest floors, sandstone piers, porte-cochere with a brass urli of marigolds)
                       seen from across the road in bright morning light
  2 roof_plant         the walled roof plant court: a row of nine 1:1 AVITORs, four headers on a steel rack
                       (chilled water high, hot water low), into the plant-room wall; every pipe on a real port
  3 guest_room         an Indian upper-upscale guest room at midday: ceiling cassette breathing cool air, sheer
                       curtain, sandstone + ivory + teak + brass palette, Delhi skyline through the glass

Needs the 2K maps + Poly Haven models:
  AVITOR_WORK_DIR=/tmp/avitor_new_method_cache python antigravity_method/lib/fetch_assets.py
Local check:  python film/hotel/hotel_stills.py --preview 1,2,3 <out_dir> [width] [spp]
Full stills:  python film/hotel/hotel_stills.py --preview 1,2,3 <out_dir> 1920 96     (Mac M1 Pro: Metal is picked up)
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

PH = os.path.join(REPO, "assets", "library", "polyhaven")
ART = os.path.join(REPO, "antigravity_method", "art")
HDRI = {"morning": "kloofendal_48d_partly_cloudy_puresky"}

sc = std.reset()
C = sc.collection
K.reset_materials()
M = K.mats()
SHOTS = []
BEAMS = {}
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


def bb_light(c, name, kind, loc, energy, temp, size=0.1, size_y=None, target=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    if kind == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size
        ld.size_y = size_y if size_y is not None else size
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


ACG = os.path.join(REPO, "assets", "library", "ambientcg", "tex")
# The film's palette (SCRIPT.md v3): ivory plaster, Jaisalmer sandstone, soft white marble, light teak, brushed antique
# brass, linen; small accents of marigold, terracotta and green. Blue / red are kept for the cool / hot pipes.
MAT = {
    # Modern palette (Dev, 30 Nov: "why is everything sand and clay coloured? nothing looks modern"): warm white,
    # white stone, light grey limestone, champagne bronze, charcoal, glass, light oak + walnut, green. Blue / red are kept
    # for the cool / hot pipes.
    "ivory":     std.pbr_mat("h_white_int", tex_id="Plaster001", folder=ACG, uv_scale=(0.55, 0.55), base_tint=(0.97, 0.985, 1.0),
                             target_albedo=0.76, sat_mult=0.03, rough_to=(0.70, 0.92), normal_strength=0.12, macro_var=0.03,
                             ao_dark=0.12),
    "ivory_ext": std.pbr_mat("h_white_ext", tex_id="beige_wall_001", uv_scale=(0.40, 0.40), base_tint=(0.97, 0.985, 1.0),
                             target_albedo=0.74, sat_mult=0.02, rough_to=(0.55, 0.85), normal_strength=0.18, ao_dark=0.14),
    "sandstone": std.pbr_mat("h_limestone", tex_id="Travertine009", folder=ACG, uv_scale=(0.50, 0.50),
                             base_tint=(0.95, 0.97, 0.99), target_albedo=0.60, sat_mult=0.03, rough_to=(0.40, 0.75),
                             normal_strength=0.26, macro_var=0.05, ao_dark=0.16),
    "marble":    std.pbr_mat("h_marble", tex_id="marble_01", uv_scale=(0.55, 0.55), base_tint=(0.97, 0.985, 1.0),
                             target_albedo=0.76, sat_mult=0.03, rough_to=(0.12, 0.26), normal_strength=0.10, coat=0.25,
                             ao_dark=0.12),
    "teak":      std.pbr_mat("h_oak", tex_id="oak_veneer_01", uv_scale=(0.6, 0.6), base_tint=(0.95, 0.96, 0.97),
                             target_albedo=0.46, sat_mult=0.18, rough_to=(0.30, 0.50), normal_strength=0.20, coat=0.12,
                             ao_dark=0.16),
    "walnut":    std.pbr_mat("h_walnut", tex_id="fine_grained_wood", uv_scale=(0.75, 0.55), base_tint=(0.80, 0.82, 0.85),
                             target_albedo=0.07, sat_mult=0.10, rough_to=(0.28, 0.46), normal_strength=0.24, coat=0.15,
                             ao_dark=0.2),
    "linen":     std.pbr_mat("h_linen", tex_id="rough_linen", uv_scale=(1.4, 1.4), base_tint=(0.98, 0.985, 0.99),
                             target_albedo=0.72, sat_mult=0.05, rough_to=(0.82, 0.96), normal_strength=0.3, sheen=0.6),
    "oatmeal":   std._principled("h_grey_fabric", (0.34, 0.36, 0.39), rough=0.9, sheen=0.8, noise=0.05),
    "terrazzo":  std.pbr_mat("h_terrazzo", tex_id="terrazzo_tiles", uv_scale=(0.65, 0.65), base_tint=(0.96, 0.975, 0.99),
                             target_albedo=0.62, sat_mult=0.05, rough_to=(0.22, 0.42), normal_strength=0.18, ao_dark=0.14),
    "pavers":    std.pbr_mat("h_pavers", tex_id="concrete_pavers_02", uv_scale=(0.55, 0.55), base_tint=(0.95, 0.96, 0.97),
                             target_albedo=0.46, sat_mult=0.05, rough_to=(0.55, 0.85), normal_strength=0.4, ao_dark=0.16),
    "road":      std.pbr_mat("h_road", tex_id="concrete_pavers_02", uv_scale=(0.25, 0.25), base_tint=(0.80, 0.80, 0.80),
                             target_albedo=0.16, sat_mult=0.1, rough_to=(0.70, 0.92), normal_strength=0.3, ao_dark=0.10),
    "lawn":      std.pbr_mat("h_lawn", tex_id="leafy_grass", folder=os.path.join(PH, "tex"), uv_scale=(0.25, 0.25),
                             base_tint=(0.70, 0.84, 0.56), target_albedo=0.16, rough_to=(0.75, 0.96), normal_strength=0.6),
    "brass":     std.metal_mat("h_nickel_brushed", "#B9BDC2", rough=0.28, metallic=0.95, bump_str=0.015),
    "bronze":    std.metal_mat("h_charcoal", "#2A2B2D", rough=0.32, metallic=0.85, bump_str=0.012),
    "rack":      std.metal_mat("h_rack_galv", "#A6AAAD", rough=0.40, metallic=0.9, bump_str=0.02),
    "marigold":  std._principled("h_bloom_white", (0.80, 0.81, 0.80), rough=0.6, sheen=0.4, noise=0.06),
    "accent":    std._principled("h_teal_velvet", (0.015, 0.16, 0.19), rough=0.75, sheen=0.9, noise=0.05),
    "slate":     std._principled("h_slate", (0.10, 0.11, 0.12), rough=0.55, noise=0.04),
    "panel":     std._principled("h_panel_grey", (0.46, 0.48, 0.50), rough=0.85, sheen=0.6, noise=0.04),
    "terracotta": std._principled("h_terracotta", (0.50, 0.22, 0.12), rough=0.75, noise=0.08),
    "sage":      std._principled("h_sage", (0.30, 0.38, 0.30), rough=0.85, sheen=0.5, noise=0.05),
    "water":     std._principled("h_water", (0.02, 0.03, 0.035), rough=0.02, trans=0.0, coat=1.0, noise=0.0),
    "plenum":    std._principled("h_plenum", (0.025, 0.025, 0.027), rough=0.9, noise=0.0),
    "lamp":      emit_mat("h_lamp_opal", (1.0, 0.94, 0.86), 3.0),
    "cove":      emit_mat("h_cove", (1.0, 0.95, 0.88), 2.0),
    "sheer":     std._principled("h_sheer", (0.96, 0.97, 0.98), rough=0.7, trans=0.82, noise=0.03),
}

M["stone"] = MAT["sandstone"]


def lounge_chair(c, name, x, y, rz=0.0):
    """A modern lounge chair: grey upholstered shell on slim charcoal legs (no stock wood)."""
    import mathutils
    parts = []
    parts.append(std.rbox(f"{name}_Seat", (0.70, 0.66, 0.16), (0, 0, 0.40), mat=MAT["oatmeal"], bev=0.05, coll=c))
    parts.append(std.rbox(f"{name}_Back", (0.70, 0.14, 0.50), (0, 0.30, 0.68), mat=MAT["oatmeal"], bev=0.06, coll=c))
    for k, dx in enumerate((-0.32, 0.32)):
        parts.append(std.rbox(f"{name}_Arm{k}", (0.08, 0.62, 0.22), (dx, 0.02, 0.56), mat=MAT["oatmeal"], bev=0.035, coll=c))
    for k, (dx, dy) in enumerate(((-0.30, -0.26), (0.30, -0.26), (-0.30, 0.26), (0.30, 0.26))):
        parts.append(K.cyl(c, f"{name}_Leg{k}", 0.014, (dx, dy, 0.0), (dx, dy, 0.33), MAT["bronze"], 12))
    bpy.context.view_layer.update()
    R = mathutils.Matrix.Rotation(math.radians(rz), 4, "Z")
    T = mathutils.Matrix.Translation((x, y, 0.0))
    for o in parts:
        o.matrix_world = T @ R @ o.matrix_world


def side_table(c, name, x, y, r=0.24, h=0.50):
    K.cyl(c, f"{name}_Top", r, (x, y, h - 0.03), (x, y, h), MAT["marble"], 48)
    K.cyl(c, f"{name}_Stem", 0.025, (x, y, 0.02), (x, y, h - 0.03), MAT["bronze"], 16)
    K.cyl(c, f"{name}_Foot", r * 0.7, (x, y, 0.0), (x, y, 0.02), MAT["bronze"], 48)


def cam(name, loc, target, lens=28.0, fstop=5.6, focus=None, shift_y=0.0):
    cd = bpy.data.cameras.new(name)
    o = bpy.data.objects.new(name, cd)
    C.objects.link(o)
    o.location = loc
    lookdev.aim_camera(o, target, lens_mm=lens, fstop=fstop,
                       focus_dist=(Vector(focus or target) - Vector(loc)).length, shift_y=shift_y, level=True)
    return o


def shot(name, camera, mode, exposure, world, ws, wr, sun=None, subjects=(), mep_check=False, crops=(), pre=None):
    SHOTS.append(dict(name=name, cam=camera, mode=mode, exposure=exposure, world=world, ws=ws, wr=wr, sun=sun,
                      subjects=subjects, mep=mep_check, crops=crops, pre=pre))


def sphere(c, name, r, loc, mat, seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=max(8, seg // 2))
    g = bpy.context.active_object
    g.name = name
    g.data.materials.append(mat)
    for p in g.data.polygons:
        p.use_smooth = True
    for cc in list(g.users_collection):
        cc.objects.unlink(g)
    c.objects.link(g)
    return g


def city(c, x0, x1, y0, y1, seed=3, hmin=10.0, hmax=34.0, z0=-0.3):
    """Distant Delhi-NCR blocks behind the subject: plaster / glass masses with window bands, out of focus."""
    import random
    rnd = random.Random(seed)
    x = x0
    while x < x1:
        w = rnd.uniform(14.0, 30.0)
        d = rnd.uniform(12.0, 22.0)
        h = rnd.uniform(hmin, hmax)
        y = rnd.uniform(y0, y1)
        m = MAT["ivory_ext"] if rnd.random() < 0.6 else MAT["sandstone"]
        K.box(c, f"City_{int(x)}", (x, y, z0), (x + w, y + d, z0 + h), m)
        for fz in range(1, int(h / 3.4)):
            K.box(c, f"City_{int(x)}_band{fz}", (x + 0.6, y - 0.05, z0 + fz * 3.4 + 0.9), (x + w - 0.6, y, z0 + fz * 3.4 + 2.5), M["glass"])
        x += w + rnd.uniform(4.0, 14.0)


# ====================================================================== 1  The Wrenfield, morning, from across the road
FONT_DIR = os.path.join(REPO, "film", "hotel", "fonts")


def text3d(c, name, s, loc, size, mat, font="CormorantGaramond.ttf", extrude=0.02, spacing=1.0, rot=(math.pi / 2, 0, 0),
           align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = s
    cu.font = bpy.data.fonts.load(os.path.join(FONT_DIR, font), check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.space_character = spacing
    cu.align_x = align
    cu.align_y = "BOTTOM"
    o = bpy.data.objects.new(name, cu)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    c.objects.link(o)
    return o


def rounded_slab(c, name, x0, x1, y0, y1, z0, z1, mat, bev=0.01):
    """A slab plate with half-round ends (no hard box corners on the facade)."""
    K.box(c, name, (x0, y0, z0), (x1, y1, z1), mat, min(0.14, (z1 - z0) * 0.45))


def s_exterior(ox=0.0):
    c = coll("H1_Exterior")
    BX0, BX1, BY0, BY1 = ox, ox + 40.0, 0.0, 20.0
    POD, FL, NF = 9.0, 3.4, 9
    TOP = POD + FL * NF
    glass = M["glass"]
    # ground: road, paths, the forecourt with a long reflecting pool and the sculpture, lawns, trees
    K.box(c, "Ext_Road", (ox - 80.0, -36.0, -0.20), (ox + 120.0, -22.0, -0.02), MAT["road"])
    K.box(c, "Ext_FarPath", (ox - 80.0, -42.0, -0.20), (ox + 120.0, -36.0, 0.10), MAT["pavers"])
    K.box(c, "Ext_NearPath", (ox - 80.0, -22.0, -0.20), (ox + 120.0, -18.0, 0.12), MAT["pavers"])
    K.box(c, "Ext_Forecourt", (ox - 80.0, -18.0, -0.20), (ox + 120.0, 0.0, 0.02), MAT["marble"])
    K.box(c, "Ext_PoolRim", (ox + 2.0, -15.5, 0.02), (ox + 13.0, -10.5, 0.30), MAT["sandstone"], 0.01)
    K.box(c, "Ext_PoolWater", (ox + 2.2, -15.3, 0.02), (ox + 12.8, -10.7, 0.26), MAT["water"])
    for k, x in enumerate((ox - 14.0, ox - 4.0, ox + 46.0, ox + 56.0)):
        K.box(c, f"Ext_Lawn{k}", (x - 4.5, -16.0, 0.0), (x + 4.5, -2.0, 0.06), MAT["lawn"])
        ph(c, "tree_small_02", f"Ext_Tree{k}", (x, -9.0, 0.06), 47.0 * k, 3.0)
    # the sculpture: two interlocking champagne-bronze rings rising from the pool (the forecourt's art)
    sx, sy = ox + 7.5, -13.0
    std.torus("Art_RingA", 2.1, 0.11, (sx, sy, 2.35), mat=MAT["brass"], rot=(math.pi / 2, 0.0, math.radians(20)))
    std.torus("Art_RingB", 1.6, 0.09, (sx + 0.6, sy, 1.85), mat=MAT["brass"], rot=(math.pi / 2, math.radians(70), math.radians(-25)))
    for nm in ("Art_RingA", "Art_RingB"):
        o = bpy.data.objects[nm]
        for cc in list(o.users_collection):
            cc.objects.unlink(o)
        c.objects.link(o)
    # podium: two storeys of glass between slim charcoal mullions, a walnut soffit, the lobby inside
    K.box(c, "Pod_Floor2", (BX0, BY0 + 1.5, 4.5), (BX1, BY1, 4.8), MAT["ivory_ext"])
    K.box(c, "Pod_Roof", (BX0 - 0.3, BY0 - 0.5, POD - 0.6), (BX1 + 0.3, BY1, POD), MAT["marble"], 0.01)
    K.box(c, "Pod_Soffit", (BX0 - 0.3, BY0 - 0.5, POD - 0.66), (BX1 + 0.3, BY0 + 1.6, POD - 0.6), MAT["walnut"])
    K.box(c, "Pod_Back", (BX0, BY0 + 14.0, 0.0), (BX1, BY0 + 14.3, POD - 0.6), MAT["ivory"])
    for k in range(17):
        x = BX0 + k * 2.5
        K.box(c, f"Pod_Mullion{k}", (x - 0.05, BY0 + 1.45, 0.0), (x + 0.05, BY0 + 1.62, POD - 0.66), MAT["bronze"], 0.003)
    K.box(c, "Pod_GlassLow", (BX0, BY0 + 1.52, 0.0), (BX1, BY0 + 1.54, 4.5), glass)
    K.box(c, "Pod_GlassHigh", (BX0, BY0 + 1.52, 4.8), (BX1, BY0 + 1.54, POD - 0.66), glass)
    K.box(c, "Lobby_Floor", (BX0, BY0 + 1.5, -0.01), (BX1, BY0 + 14.0, 0.0), MAT["marble"])
    std.image_plane("Lobby_Art1", os.path.join(ART, "gallery_art_01.png"), 4.2, 3.0, (BX0 + 26.0, BY0 + 13.9, 2.3),
                    rot=(math.pi / 2, 0, 0))
    std.image_plane("Lobby_Art2", os.path.join(ART, "gallery_art_02.png"), 4.2, 3.0, (BX0 + 32.0, BY0 + 13.9, 2.3),
                    rot=(math.pi / 2, 0, 0))
    for k in range(5):
        x = BX0 + 6.0 + k * 7.0
        K.cyl(c, f"Lobby_PendRod{k}", 0.006, (x, BY0 + 7.0, 4.5), (x, BY0 + 7.0, 3.1), MAT["brass"], 12)
        sphere(c, f"Lobby_Pend{k}", 0.38, (x, BY0 + 7.0, 2.8), MAT["lamp"], 24)
        bb_light(c, f"Lobby_PendL{k}", "POINT", (x, BY0 + 7.0, 2.8), 90.0, 3300.0, size=0.35)
    for k, x in enumerate((BX0 + 4.0, BX0 + 20.0, BX0 + 36.0)):
        ph(c, "potted_plant_02", f"Lobby_Plant{k}", (x, BY0 + 3.0, 0.0), 40.0 * k, 2.0)
    # porte-cochere: a thin white canopy with a rounded nose on two slim charcoal columns; the name on its fascia
    PX0, PX1 = ox + 13.0, ox + 27.0
    rounded_slab(c, "Porte_Canopy", PX0, PX1, -7.0, 1.5, 4.6, 4.95, MAT["marble"])
    K.box(c, "Porte_Soffit", (PX0 + 4.25, -7.0, 4.56), (PX1 - 4.25, 1.5, 4.6), MAT["walnut"])
    for k in range(5):
        lookdev.add_recessed_downlight(f"Porte_DL{k}", (PX0 + 3.0 + k * 2.0, -3.5, 4.56), "downlight_55deg.ies",
                                       power=70.0, temp_k=3500.0, coll=c)
    for k, x in enumerate((PX0 + 4.5, PX1 - 4.5)):
        K.cyl(c, f"Porte_Col{k}", 0.16, (x, -5.8, 0.0), (x, -5.8, 4.6), MAT["bronze"], 32)
    text3d(c, "Sign_Name", "THE WRENFIELD", ((PX0 + PX1) / 2, -7.06, 4.66), 0.30, MAT["brass"], spacing=1.35)
    text3d(c, "Sign_Big", "THE WRENFIELD", (ox + 20.0, BY0 - 0.56, POD - 0.58), 1.35, MAT["bronze"], spacing=1.45,
           extrude=0.06)
    text3d(c, "Sign_Sub", "HOTEL  &  SPA", ((PX0 + PX1) / 2 + 4.8, -7.06, 4.70), 0.13, MAT["brass"],
           font="InterDisplay-Medium.otf", spacing=1.5)
    ux, uy = ox + 20.0, -2.6                     # the brass urli of marigolds under the canopy
    K.cyl(c, "Urli_Plinth", 0.95, (ux, uy, 0.02), (ux, uy, 0.45), MAT["sandstone"], 64)
    std.torus("Urli_Rim", 0.82, 0.04, (ux, uy, 0.62), mat=MAT["brass"])
    K.cyl(c, "Urli_Water", 0.80, (ux, uy, 0.56), (ux, uy, 0.58), MAT["water"], 64)
    import random
    rnd = random.Random(11)
    for k in range(34):
        a, r = rnd.uniform(0, 2 * math.pi), 0.74 * math.sqrt(rnd.random())
        sphere(c, f"Urli_Marigold{k}", rnd.uniform(0.04, 0.055), (ux + r * math.cos(a), uy + r * math.sin(a), 0.59),
               MAT["marigold"], 10)
    # tower: rounded white floor plates with glass between; balconies stagger floor to floor, champagne fins
    TX0, TX1 = BX0 + 2.0, BX1 - 2.0
    for f in range(NF):
        z0 = POD + f * FL
        shift = 1.2 if f % 2 else 0.0
        rounded_slab(c, f"T{f}_Plate", TX0 - 0.6, TX1 + 0.6, BY0 - 1.3, BY0 + 1.1, z0, z0 + 0.32, MAT["marble"])
        K.box(c, f"T{f}_Room", (TX0, BY0 + 1.1, z0 + 0.32), (TX1, BY0 + 6.0, z0 + 0.33), MAT["teak"])
        K.box(c, f"T{f}_RoomBack", (TX0, BY0 + 6.0, z0 + 0.32), (TX1, BY0 + 6.2, z0 + FL), MAT["ivory"])
        K.box(c, f"T{f}_RoomCeil", (TX0, BY0 + 1.1, z0 + FL - 0.06), (TX1, BY0 + 6.2, z0 + FL), MAT["ivory"])
        K.box(c, f"T{f}_Glass", (TX0, BY0 + 1.08, z0 + 0.32), (TX1, BY0 + 1.10, z0 + FL), glass)
        for k in range(12):                               # glass balustrades with planters, in a staggered rhythm
            x = TX0 + 0.6 + k * 3.0 + shift
            if x + 2.2 > TX1 or (k + f) % 3 == 0:
                continue
            K.box(c, f"T{f}_Bal{k}", (x, BY0 - 1.25, z0 + 0.32), (x + 2.2, BY0 - 1.23, z0 + 1.35), glass)
            K.box(c, f"T{f}_Planter{k}", (x + 0.1, BY0 - 1.1, z0 + 0.32), (x + 0.9, BY0 - 0.75, z0 + 0.72), MAT["bronze"], 0.004)
            if (k + 2 * f) % 4 == 0:
                ph(c, "shrub_01", f"T{f}_Shrub{k}", (x + 0.5, BY0 - 0.92, z0 + 0.72), 30.0 * k, 0.55)
        for k in range(25):                                # slim champagne fins, two widths for rhythm
            x = TX0 + 0.5 + k * 1.5
            w = 0.06 if k % 3 else 0.12
            K.box(c, f"T{f}_Fin{k}", (x, BY0 + 0.85, z0 + 0.32), (x + w, BY0 + 1.06, z0 + FL), MAT["brass"], 0.002)
        op = [(TX0 + 0.5 + k * 3.0, 0.3 + 0.5 * ((f * 5 + k * 3) % 4) / 3) for k in range(12)]
        for k, (x, o_) in enumerate(op):                   # sheers drawn to different widths: lived-in
            K.box(c, f"T{f}_Sheer{k}", (x, BY0 + 1.3, z0 + 0.34), (x + 2.6 * o_, BY0 + 1.34, z0 + FL - 0.1), MAT["sheer"])
        for r in range(8):                                  # eight furnished rooms per floor, about half with lights on
            rx = TX0 + r * 4.5
            if r:
                K.box(c, f"T{f}_R{r}_Part", (rx - 0.06, BY0 + 1.12, z0 + 0.33), (rx + 0.06, BY0 + 6.0, z0 + FL - 0.06), MAT["ivory"])
            K.box(c, f"T{f}_R{r}_Head", (rx + 0.9, BY0 + 5.9, z0 + 0.33), (rx + 3.6, BY0 + 6.0, z0 + 1.6), MAT["walnut"], 0.004)
            K.box(c, f"T{f}_R{r}_Bed", (rx + 1.0, BY0 + 3.9, z0 + 0.33), (rx + 3.5, BY0 + 5.9, z0 + 0.85), MAT["linen"], 0.04)
            K.box(c, f"T{f}_R{r}_Throw", (rx + 1.0, BY0 + 3.9, z0 + 0.85), (rx + 3.5, BY0 + 4.4, z0 + 0.88), MAT["accent"], 0.01)
            K.box(c, f"T{f}_R{r}_Art", (rx + 1.4, BY0 + 5.98, z0 + 1.8), (rx + 3.1, BY0 + 6.0, z0 + 2.7), MAT["slate"], 0.003)
            K.box(c, f"T{f}_R{r}_Chair", (rx + 3.7, BY0 + 1.6, z0 + 0.33), (rx + 4.3, BY0 + 2.3, z0 + 1.0), MAT["oatmeal"], 0.06)
            if (r * 7 + f * 3) % 5 < 3:                       # lights on: a soft ceiling cove
                K.box(c, f"T{f}_R{r}_Cove", (rx + 0.4, BY0 + 2.5, z0 + FL - 0.09), (rx + 4.1, BY0 + 5.6, z0 + FL - 0.07), MAT["cove"])
    # crown: a set-back sky lounge with a walnut pergola, the plant court screen behind it
    rounded_slab(c, "Crown_Plate", TX0 - 0.6, TX1 + 0.6, BY0 - 1.3, BY0 + 1.1, TOP, TOP + 0.4, MAT["marble"])
    K.box(c, "Crown_Glass", (TX0 + 3.0, BY0 + 3.0, TOP + 0.4), (TX1 - 3.0, BY0 + 3.02, TOP + 3.6), glass)
    K.box(c, "Crown_Back", (TX0 + 3.0, BY0 + 8.0, TOP + 0.4), (TX1 - 3.0, BY0 + 8.2, TOP + 3.6), MAT["ivory"])
    K.box(c, "Crown_Roof", (TX0 + 1.5, BY0 + 0.4, TOP + 3.6), (TX1 - 1.5, BY0 + 8.6, TOP + 3.95), MAT["marble"], 0.12)
    K.box(c, "Crown_RoofSoffit", (TX0 + 1.5, BY0 + 0.4, TOP + 3.54), (TX1 - 1.5, BY0 + 3.0, TOP + 3.6), MAT["walnut"])
    K.fins(c, "Crown_PlantScreen", TX0 + 8.0, TX1 - 8.0, BY0 + 10.0, TOP + 0.4, TOP + 3.2, pitch=0.15, depth=0.12, thick=0.05)
    for k in range(4):
        sphere(c, f"Crown_Lamp{k}", 0.25, (TX0 + 8.0 + k * 7.0, BY0 + 5.0, TOP + 2.8), MAT["lamp"], 20)
    for side, x0_, x1_ in (("W", TX0 - 0.3, TX0), ("E", TX1, TX1 + 0.3)):
        K.box(c, f"Side{side}", (x0_, BY0 + 1.1, POD), (x1_, BY1, TOP), MAT["sandstone"], 0.006)
    K.box(c, "Back", (TX0, BY1 - 0.3, POD), (TX1, BY1, TOP), MAT["ivory_ext"])
    city(c, ox - 260.0, ox + 300.0, 170.0, 300.0, seed=5, hmin=14.0, hmax=46.0)
    for k, x in enumerate((ox - 26.0, ox - 18.0, ox + 62.0, ox + 70.0)):
        ph(c, "tree_small_02", f"Ext_SideTree{k}", (x, 4.0 + 3.0 * (k % 2), 0.0), 80.0 * k, 3.4)
    for k in range(14):                                      # a clipped hedge line and bollards along the forecourt
        x = ox - 8.0 + k * 4.0
        if PX0 - 1.0 < x < PX1 + 1.0:
            continue
        K.box(c, f"Ext_Planter{k}", (x - 1.4, -1.6, 0.0), (x + 1.4, -0.6, 0.55), MAT["sandstone"], 0.01)
        ph(c, "shrub_02" if k % 2 else "shrub_01", f"Ext_Hedge{k}", (x, -1.1, 0.55), 37.0 * k, 1.1)
        K.cyl(c, f"Ext_Bollard{k}", 0.08, (x + 2.0, -17.3, 0.02), (x + 2.0, -17.3, 0.95), MAT["bronze"], 16)
        sphere(c, f"Ext_BollardLamp{k}", 0.07, (x + 2.0, -17.3, 0.98), MAT["lamp"], 12)
    cam_o = cam("Cam_1_exterior", (ox + 20.0, -66.0, 1.65), (ox + 20.0, 0.0, 1.65), lens=24.0, fstop=8.0,
                focus=(ox + 20.0, 0.0, 12.0), shift_y=0.215)
    shot("exterior_morning", cam_o, "exterior", -0.95, "morning", 0.65, 205.0,
         sun=dict(elev=24.0, az=-115.0, energy=4.6, temp=5800.0), subjects=("Sign_Big",),
         crops=((0.50, 0.18), (0.50, 0.70)))


# ====================================================================== 2  the roof plant court, a row of AVITORs
def s_roof(ox=300.0):
    c = coll("H2_RoofPlant")
    N, PITCH = 9, 1.9
    X = [ox + 2.0 + i * PITCH for i in range(N)]
    XW = X[-1] + 2.2                                        # plant-room wall (tanks + pumps behind it)
    K.box(c, "RP_Slab", (ox - 8.0, -9.0, -0.35), (XW + 8.0, 6.0, 0.0), MAT["pavers"])
    K.box(c, "RP_CourtFloor", (ox - 0.6, -1.4, 0.0), (XW, 1.75, 0.03), M["stone"], 0.004)
    K.box(c, "RP_Drain", (ox - 0.4, -1.25, 0.028), (XW - 0.2, -1.15, 0.034), M["steel"])
    # court walls: back (behind the headers), west end, and louvred screens on the front at both ends
    CH = 2.9
    K.box(c, "RP_WallBack", (ox - 0.8, 1.75, 0.0), (XW + 0.3, 1.95, CH), MAT["ivory_ext"], 0.004)
    K.coping(c, "RP_CapBack", ox - 0.8, XW + 0.3, 1.75, 1.95, CH)
    K.box(c, "RP_WallWest", (ox - 0.8, -1.4, 0.0), (ox - 0.6, 1.75, CH), MAT["ivory_ext"], 0.004)
    K.fins(c, "RP_ScreenE", XW - 1.5, XW, -1.45, 0.0, CH, pitch=0.11)
    # plant room (tanks inside): sandstone box with a teak door, the header wall entry
    K.box(c, "RP_PlantRoom", (XW, -3.0, 0.0), (XW + 6.0, 1.95, 3.6), MAT["sandstone"], 0.006)
    K.box(c, "RP_PlantRoomCap", (XW - 0.05, -3.05, 3.6), (XW + 6.05, 2.0, 3.72), M["stone"], 0.003)
    K.pivot_door(c, "RP_PlantDoor", XW + 1.5, XW + 2.7, 0.0, 2.4, -3.0, setback=-0.09)
    # steel pipe rack: uprights between each unit's risers + a top beam that carries the hangers
    RZ = 2.55
    for i in range(N + 1):
        xp = (X[i] if i < N else X[-1] + PITCH) - 0.78
        K.box(c, f"RP_Upright{i}", (xp - 0.08, 0.505, 0.03), (xp + 0.08, 0.565, RZ), MAT["rack"], 0.002)
        mep.WALLS.append((Vector((xp - 0.08, 0.505, 0.03)), Vector((xp + 0.08, 0.565, RZ))))
    K.box(c, "RP_RackBeam", (ox + 0.4, 0.36, RZ), (XW, 0.72, RZ + 0.12), MAT["rack"], 0.002)
    # nine AVITORs, 1:1, on their pads
    units = []
    for i, x in enumerate(X):
        K.box(c, f"RP_Pad{i}", (x - 0.62, -0.32, 0.03), (x + 0.54, 0.28, 0.13), M["concrete"], 0.006)
        units.append(put(c, "avitor", "STD_avitor__5tr_closed", f"AVITOR_{i + 1}", (x, 0.0, 0.13), 0.0))
    bpy.context.view_layer.update()
    # pipework: chilled headers high on the rack (y 0.45 / 0.62, z 2.25), hot headers low on stands (z 0.20)
    mep.BEND.update(style.MEP_BEND)
    mep.FLOOR_Z = 0.03
    mep.SLAB_Z = RZ
    mep.WALLS.append((Vector((XW, -3.0, 0.0)), Vector((XW + 0.25, 1.95, 3.6))))
    cold = {f: lookdev.pipe_flow_material("cold", f) for f in "SR"}
    hot = {f: lookdev.pipe_flow_material("hot", f) for f in "SR"}
    Rc, Rh, Rhd = 0.026, 0.024, 0.036
    H = {"chw_supply": (0.45, 2.25, "cold", "S", -0.72), "chw_return": (0.62, 2.25, "cold", "R", -0.84),
         "hw_supply": (0.45, 0.22, "hot", "S", -0.96), "hw_return": (0.62, 0.22, "hot", "R", -1.08)}
    for q, (yh, zh, kind, fl, _) in H.items():
        a = mep.port(f"WALL_{q}", (XW + 0.12, yh, zh), (-1, 0, 0), kind="wall")
        b = mep.port(f"CAP_{q}", (X[0] - 1.35, yh, zh), (1, 0, 0), kind="cap")
        mep.run(c, f"HDR_{q}", kind, fl, [a, b], Rhd, f"WALL_{q}", f"CAP_{q}", (cold if kind == "cold" else hot)[fl])
        K.cyl(c, f"HDR_{q}_cap", Rhd + 0.008, (b.x - 0.02, yh, zh), (b.x + 0.01, yh, zh), M["steel"], 24)
    for i, u in enumerate(units):
        for q, (yh, zh, kind, fl, dx) in H.items():
            p = HV.port_world(u, f"PORT_{q}_1")
            mep.port(f"U{i}_{q}", p, (-1, 0, 0))
            xv = X[i] + dx
            top = Vector((xv, yh, zh))
            t = mep.tee(f"HDR_{q}", top)
            mep.run(c, f"U{i}_{q}", kind, fl, [p, (xv, p.y, p.z), (xv, yh, p.z), top],
                    Rc if kind == "cold" else Rh, f"U{i}_{q}", t, (cold if kind == "cold" else hot)[fl], size="branch")
    mep.wall_sleeves(c)
    mep.tee_fittings(c)
    style.match_mep_supports(mep)
    # the city beyond the parapet, a planter or two (life on the roof)
    for i, (x, y, mdl) in enumerate(((ox - 5.0, -6.0, "potted_plant_02"), (ox + 6.0, -6.4, "shrub_01"),
                                     (ox + 14.0, -6.4, "potted_plant_04"))):
        K.box(c, f"RP_Planter{i}", (x - 0.45, y - 0.32, 0.0), (x + 0.45, y + 0.32, 0.55), M["concrete"], 0.006)
        ph(c, mdl, f"RP_Plant{i}", (x, y, 0.55), 37.0 * i, 1.2 if "potted" in mdl else 0.9)
    for nm, lo, hi in (("S", (ox - 8.0, -9.25, 0.0), (XW + 8.0, -9.0, 1.1)),):
        K.box(c, f"RP_Parapet{nm}", lo, hi, MAT["sandstone"], 0.004)
    K.box(c, "RP_CityFloor", (ox - 400.0, -400.0, -30.4), (XW + 400.0, 600.0, -30.0), MAT["road"])
    city(c, ox - 300.0, XW + 300.0, 40.0, 320.0, seed=9, hmin=12.0, hmax=44.0, z0=-30.0)
    cam_o = cam("Cam_2_roof", (ox - 1.6, -7.8, 3.2), (ox + 8.8, 0.4, 3.2), lens=26.0, fstop=5.6,
                focus=(X[3], 0.0, 0.8), shift_y=-0.14)
    shot("roof_plant", cam_o, "exterior", -1.1, "morning", 0.75, 160.0,
         sun=dict(elev=30.0, az=55.0, energy=4.6, temp=5800.0), subjects=tuple(f"AVITOR_{i + 1}" for i in range(N)),
         mep_check=True, crops=((0.30, 0.45), (0.75, 0.55)))


# ====================================================================== 3  a guest room at midday, the cassette's cool air
def s_room(ox=600.0):
    c = coll("H3_GuestRoom")
    W, D, H = 4.4, 6.0, 3.0
    wx0, wx1, wz0, wz1 = 0.35, 4.05, 0.45, 2.75
    t = 0.2
    K.box(c, "GR_Floor", (ox - t, -t, -0.12), (ox + W + t, D + t, 0.0), MAT["teak"])
    g = 0.025
    K.box(c, "GR_Ceiling", (ox + g, g, H), (ox + W - g, D - g, H + 0.06), MAT["ivory"], 0.003)
    K.box(c, "GR_Plenum", (ox - t, -t, H + 0.12), (ox + W + t, D + t, H + 0.20), MAT["plenum"])
    K.wall(c, "GR_Back", ox - t, ox + W + t, 0.0, H + 0.12, D, t, MAT["ivory"], [(ox + wx0, ox + wx1, wz0, wz1)])
    K.slider(c, "GR_Win", ox + wx0, ox + wx1, wz0, wz1, D, panels=3, portal=True)
    K.box(c, "GR_Front", (ox - t, -t, 0.0), (ox + W + t, 0.0, H + 0.12), MAT["ivory"], 0.004)
    K.box(c, "GR_WallL", (ox - t, 0.0, 0.0), (ox, D, H + 0.12), MAT["ivory"], 0.003)
    K.box(c, "GR_WallR", (ox + W, 0.0, 0.0), (ox + W + t, D, H + 0.12), MAT["ivory"], 0.003)
    for nm, lo, hi in (("L", (ox, 0.0, 0.0), (ox + 0.012, D, 0.10)), ("R", (ox + W - 0.012, 0.0, 0.0), (ox + W, D, 0.10))):
        K.box(c, f"GR_Skirt{nm}", lo, hi, MAT["bronze"])
    # outside: a balcony ledge and the Delhi skyline in midday haze
    K.box(c, "GR_Balcony", (ox - 3.0, D + 0.2, -0.12), (ox + W + 3.0, D + 1.6, -0.02), M["stone"])
    K.balustrade(c, "GR_Rail", ox - 1.0, ox + W + 1.0, D + 1.5, -0.02)
    city(c, ox - 150.0, ox + 150.0, D + 40.0, D + 160.0, seed=13, hmin=-60.0, hmax=-10.0)
    # bed wall: a sandstone panel with a teak headboard, the bed facing the window side wall
    bx = ox + 0.0
    K.box(c, "GR_BedWall", (bx, 1.2, 0.0), (bx + 0.06, 4.6, H), MAT["panel"], 0.004)
    K.box(c, "GR_Headboard", (bx + 0.06, 1.95, 0.25), (bx + 0.12, 3.85, 1.35), MAT["oatmeal"], 0.02)
    K.box(c, "GR_BedBase", (bx + 0.12, 2.0, 0.0), (bx + 2.22, 3.8, 0.36), MAT["teak"], 0.01)
    std.rbox("GR_Mattress", (2.06, 1.76, 0.24), (bx + 1.17, 2.9, 0.48), mat=MAT["linen"], bev=0.05, coll=c)
    std.rbox("GR_Throw", (0.55, 1.80, 0.03), (bx + 1.75, 2.9, 0.615), mat=MAT["oatmeal"], bev=0.012, coll=c)
    for k, y in enumerate((2.38, 3.42)):
        std.rbox(f"GR_Pillow{k}", (0.32, 0.62, 0.16), (bx + 0.36, y, 0.70), mat=MAT["linen"], bev=0.06, coll=c)
    std.rbox("GR_Bolster", (0.26, 1.2, 0.20), (bx + 0.58, 2.9, 0.70), mat=MAT["accent"], bev=0.09, coll=c)
    for k, y in enumerate((1.45, 4.35)):                                       # teak nightstands + opal lamps
        K.box(c, f"GR_Night{k}", (bx + 0.06, y - 0.25, 0.0), (bx + 0.52, y + 0.25, 0.50), MAT["teak"], 0.006)
        K.cyl(c, f"GR_LampStem{k}", 0.010, (bx + 0.29, y, 0.50), (bx + 0.29, y, 0.78), MAT["brass"], 16)
        sphere(c, f"GR_LampGlobe{k}", 0.10, (bx + 0.29, y, 0.86), MAT["lamp"], 24)
        bb_light(c, f"GR_LampL{k}", "POINT", (bx + 0.29, y, 0.86), 10.0, 3300.0, size=0.09)
    # writing desk under the right wall, armchair at the window, a framed art piece
    K.box(c, "GR_Desk", (ox + W - 0.62, 1.2, 0.74), (ox + W - 0.02, 2.9, 0.78), MAT["teak"], 0.004)
    for k, y in enumerate((1.22, 2.84)):
        K.box(c, f"GR_DeskLeg{k}", (ox + W - 0.60, y, 0.0), (ox + W - 0.04, y + 0.04, 0.74), MAT["brass"], 0.002)
    lounge_chair(c, "GR_Armchair", ox + W - 1.0, D - 1.0, 215.0)
    ph(c, "brass_vase_03", "GR_Vase", (ox + W - 0.3, 1.5, 0.78), 10.0, 0.8)
    ph(c, "potted_plant_01", "GR_Plant", (ox + 0.45, D - 0.45, 0.0), 30.0, 1.15)
    K.box(c, "GR_ArtFrame", (ox + W - 0.035, 3.3, 1.2), (ox + W, 4.9, 2.2), MAT["bronze"], 0.003)
    std.image_plane("GR_Art", os.path.join(ART, "gallery_art_02.png"), 1.50, 0.90, (ox + W - 0.037, 4.1, 1.7),
                    rot=(math.pi / 2, 0, math.pi / 2))
    K.box(c, "GR_Rug", (ox + 1.4, 1.6, 0.0), (ox + 3.4, 4.2, 0.012), MAT["oatmeal"], 0.004)
    std.rbox("GR_Bench", (0.42, 1.30, 0.40), (bx + 2.48, 2.9, 0.20), mat=MAT["accent"], bev=0.04, coll=c)
    side_table(c, "GR_SideTable", ox + W - 1.75, D - 0.75)
    ph(c, "ceramic_vase_02", "GR_VaseSide", (ox + W - 1.75, D - 0.75, 0.50), 0.0, 1.0)
    ph(c, "potted_plant_04", "GR_PlantDesk", (ox + W - 0.35, 3.15, 0.0), 0.0, 1.0)
    ph(c, "ceramic_vase_02", "GR_VaseNight", (bx + 0.40, 4.25, 0.50), 30.0, 0.7)
    K.box(c, "GR_DeskChair", (ox + W - 1.25, 1.75, 0.0), (ox + W - 0.75, 2.30, 0.46), MAT["oatmeal"], 0.04)
    K.box(c, "GR_DeskChairBack", (ox + W - 1.27, 1.75, 0.46), (ox + W - 1.20, 2.30, 0.95), MAT["oatmeal"], 0.03)
    K.box(c, "GR_Mirror", (ox + W - 0.03, 1.35, 1.05), (ox + W - 0.01, 2.75, 1.95), M["glass"], 0.002)
    for k, (x0_, x1_) in enumerate(((ox + 0.05, ox + 0.45), (ox + W - 0.45, ox + W - 0.05))):
        K.box(c, f"GR_Drape{k}", (x0_, D - 0.13, 0.02), (x1_, D - 0.08, H - 0.06), MAT["oatmeal"], 0.02)
    K.box(c, "GR_Cove", (ox + 0.25, 0.25, H - 0.035), (ox + W - 0.25, 0.30, H - 0.01), MAT["cove"])
    # sheer curtains on a track in front of the slider, one panel lifting in the cassette's air
    for k in range(3):
        x0 = ox + 0.5 + k * 0.9
        lean = 0.06 * k
        for j in range(14):
            dy = 0.025 * math.sin(j * 1.9 + k)
            K.box(c, f"GR_Sheer{k}_{j}", (x0 + j * 0.061, D - 0.23 - lean + dy, 0.06 + 0.04 * k),
                  (x0 + j * 0.061 + 0.064, D - 0.222 - lean + dy, H - 0.08), MAT["sheer"])
    K.box(c, "GR_Track", (ox + 0.3, D - 0.24, H - 0.08), (ox + W - 0.3, D - 0.16, H - 0.02), MAT["bronze"])
    # the cassette, flush in the ceiling, breathing cool air toward the bed and the window
    put(c, "cassette_4way", "STD_cassette_4way", "GR_Cassette", (ox + 2.6, 3.4, H), 0.0)
    lookdev.add_coanda_airflow(c, "GR_CoolAir", (ox + 2.6, 3.4, H - 0.32), (2.4, 2.4, 0.56), density=0.40)
    ca = bpy.data.materials.get("GR_CoolAir_Mat")
    if ca:
        for n in ca.node_tree.nodes:
            if n.bl_idname == "ShaderNodeVolumePrincipled":
                n.inputs["Emission Strength"].default_value = 0.03
    for k, (x, y) in enumerate(((1.1, 1.3), (1.1, 4.5), (W - 0.6, 2.05))):
        lookdev.add_recessed_downlight(f"GR_DL{k}", (ox + x, y, H), "downlight_36deg.ies", power=70.0, temp_k=3500.0, coll=c)
    cam_o = cam("Cam_3_room", (ox + 4.05, 0.30, 1.40), (ox + 0.9, D - 0.8, 1.40), lens=24.0, fstop=5.0,
                focus=(ox + 1.4, 3.0, 1.0), shift_y=0.06)
    shot("guest_room", cam_o, "interior", 0.75, "morning", 0.95, 140.0,
         sun=dict(elev=48.0, az=20.0, energy=4.5, temp=5800.0), subjects=("GR_Headboard",),
         crops=((0.55, 0.85), (0.30, 0.45)))


# ====================================================================== 4  the hotel cut open: transparent walls, water to every room
def xray_mat(name, tint=(0.93, 0.95, 0.97), edge=0.55, amount=0.42, floor=0.05):
    """Architect's-section ghost: faces see-through, edges read as ivory (fresnel). No emission, no neon."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    Nn, Lk = nt.nodes, nt.links
    Nn.clear()
    out = Nn.new("ShaderNodeOutputMaterial")
    lw = Nn.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = edge
    tr = Nn.new("ShaderNodeBsdfTransparent")
    pr = Nn.new("ShaderNodeBsdfPrincipled")
    pr.inputs["Base Color"].default_value = (*tint, 1.0)
    pr.inputs["Roughness"].default_value = 0.35
    mx = Nn.new("ShaderNodeMixShader")
    pw = Nn.new("ShaderNodeMath")                  # mostly clear; only true edges read as ivory lines
    pw.operation = "POWER"
    pw.inputs[1].default_value = 4.0
    mth = Nn.new("ShaderNodeMath")
    mth.operation = "MULTIPLY_ADD"
    mth.inputs[1].default_value = amount
    mth.inputs[2].default_value = floor
    Lk.new(lw.outputs["Facing"], pw.inputs[0])
    Lk.new(pw.outputs[0], mth.inputs[0])
    Lk.new(mth.outputs[0], mx.inputs["Fac"])
    Lk.new(tr.outputs["BSDF"], mx.inputs[1])
    Lk.new(pr.outputs["BSDF"], mx.inputs[2])
    Lk.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def s_section(ox=900.0):
    c = coll("H4_Section")
    RW, NR, FL, NF = 4.2, 3, 3.6, 3
    CEIL, SLAB = 2.8, 0.25
    XS = ox + NR * RW + 0.4                      # riser shaft
    ghost = xray_mat("h_xray")
    ghost_glass = xray_mat("h_xray_glass", tint=(0.86, 0.92, 0.95), edge=0.75)
    ghost_ceil = xray_mat("h_xray_ceil", tint=(0.95, 0.96, 0.97), edge=0.9, amount=0.10, floor=0.02)
    # podium (solid, below frame) and the cut slabs (solid sandstone poche reads as a section)
    K.box(c, "SX_Podium", (ox - 0.4, 0.0, -4.5), (XS + 0.8, 8.4, -SLAB), MAT["sandstone"], 0.01)
    K.box(c, "SX_Ground", (ox - 60.0, -40.0, -4.6), (XS + 60.0, 60.0, -4.5), MAT["pavers"])
    for f in range(NF + 1):
        z = f * FL
        K.box(c, f"SX_Slab{f}", (ox - 0.4, 0.0, z - SLAB), (XS + 0.8, 8.4, z), MAT["marble"], 0.01)
        K.box(c, f"SX_SlabEdge{f}", (ox - 0.4, -0.05, z - SLAB), (XS + 0.8, 0.0, z), M["stone"], 0.004)
    ROOF = NF * FL
    K.box(c, "SX_PlantRoom", (ox + 6.0, 1.5, ROOF), (XS + 0.8, 8.0, ROOF + 2.8), MAT["sandstone"], 0.01)
    K.fins(c, "SX_PlantLouvre", ox + 6.4, XS + 0.4, 1.45, ROOF + 0.3, ROOF + 2.5, pitch=0.12)
    K.box(c, "SX_Parapet", (ox - 0.4, 0.0, ROOF), (ox + 6.0, 0.25, ROOF + 1.1), MAT["sandstone"], 0.006)
    mep.WALLS.append((Vector((ox + 6.0, 1.5, ROOF)), Vector((XS + 0.8, 8.0, ROOF + 2.8))))
    # shaft wall (risers clamp to it) and per-floor rooms
    K.box(c, "SX_ShaftWall", (XS + 0.25, 3.0, -SLAB), (XS + 0.40, 6.0, ROOF), ghost)
    mep.WALLS.append((Vector((XS + 0.25, 3.0, -SLAB)), Vector((XS + 0.40, 6.0, ROOF))))
    # in the section the water is the subject (rule 4): satin blue / red jackets, brighter than the room around them
    cj = std._principled("h_jacket_cold", std._srgb("#2F6FD0"), rough=0.32, coat=0.35, noise=0.02)
    hj = std._principled("h_jacket_hot", std._srgb("#D2392C"), rough=0.32, coat=0.35, noise=0.02)
    cold = {fl: cj for fl in "SR"}
    hot = {fl: hj for fl in "SR"}
    mep.BEND.update(style.MEP_BEND)
    # risers: chilled S/R at y 3.40 / 3.55, hot S/R at y 5.80 / 5.66; from the plant room down to a cap
    RIS = {"chw_s": (3.40, "cold", "S"), "chw_r": (3.55, "cold", "R"), "hw_s": (5.80, "hot", "S"), "hw_r": (5.66, "hot", "R")}
    mep.SLAB_Z = ROOF - SLAB
    for q, (y, kind, fl) in RIS.items():
        top = mep.port(f"SX_TOP_{q}", (XS, y, ROOF + 0.4), (0, 0, -1), kind="wall")
        bot = mep.port(f"SX_BOT_{q}", (XS, y, 0.35), (0, 0, 1), kind="cap")
        mep.run(c, f"SX_RIS_{q}", kind, fl, [top, bot], 0.045, f"SX_TOP_{q}", f"SX_BOT_{q}",
                (cold if kind == "cold" else hot)[fl])
        K.cyl(c, f"SX_RIS_{q}_cap", 0.044, (XS, y, 0.33), (XS, y, 0.36), M["steel"], 24)
    for f in range(NF):
        z0 = f * FL
        zc = z0 + CEIL
        mep.SLAB_Z = z0 + FL - SLAB
        K.box(c, f"SX_F{f}_Corridor", (ox, 6.0, z0), (XS + 0.25, 6.15, zc), ghost)
        mep.WALLS.append((Vector((ox, 6.0, z0)), Vector((XS + 0.25, 6.15, zc))))
        K.box(c, f"SX_F{f}_Ceil", (ox, 0.0, zc), (XS + 0.25, 8.4, zc + 0.03), ghost_ceil)
        K.box(c, f"SX_F{f}_CeilLine", (ox, 0.0, zc), (XS + 0.25, 0.04, zc + 0.03), MAT["ivory"])
        K.box(c, f"SX_F{f}_Back", (ox, 8.25, z0), (XS + 0.25, 8.4, z0 + FL - SLAB), ghost_glass)
        K.box(c, f"SX_F{f}_CorrFloor", (ox, 6.15, z0), (XS + 0.25, 8.25, z0 + 0.01), MAT["terrazzo"])
        zp = zc + 0.16                                       # cassette connection height (in the plenum)
        hdr = {}
        for q, (y, kind, fl) in RIS.items():
            zz = zp + (0.14 if q in ("chw_r", "hw_r") else 0.0)
            t_ = mep.tee(f"SX_RIS_{q}", Vector((XS, y, zz)))
            cap = mep.port(f"SX_F{f}_CAP_{q}", (ox + 0.35, y, zz), (1, 0, 0), kind="cap")
            mep.run(c, f"SX_F{f}_HDR_{q}", kind, fl, [Vector((XS, y, zz)), cap], 0.034, t_, f"SX_F{f}_CAP_{q}",
                    (cold if kind == "cold" else hot)[fl])
            K.cyl(c, f"SX_F{f}_HDR_{q}_cap", 0.034, (ox + 0.33, y, zz), (ox + 0.36, y, zz), M["steel"], 24)
            hdr[q] = zz
        for r in range(NR):
            x0 = ox + r * RW
            K.box(c, f"SX_F{f}_R{r}_Floor", (x0, 0.0, z0), (x0 + RW, 6.0, z0 + 0.012), MAT["teak"])
            K.box(c, f"SX_F{f}_R{r}_PartL", (x0, 0.0, z0), (x0 + 0.1, 6.0, zc), ghost)
            # bed against the left partition, a teak headboard, lamp, desk, armchair, rug
            K.box(c, f"SX_F{f}_R{r}_Head", (x0 + 0.1, 1.3, z0 + 0.25), (x0 + 0.16, 3.1, z0 + 1.3), MAT["teak"], 0.006)
            K.box(c, f"SX_F{f}_R{r}_BedBase", (x0 + 0.16, 1.35, z0), (x0 + 2.2, 3.05, z0 + 0.34), MAT["teak"], 0.01)
            std.rbox(f"SX_F{f}_R{r}_Mattress", (1.98, 1.66, 0.22), (x0 + 1.19, 2.2, z0 + 0.45), mat=MAT["linen"], bev=0.05, coll=c)
            std.rbox(f"SX_F{f}_R{r}_Throw", (0.5, 1.70, 0.03), (x0 + 1.75, 2.2, z0 + 0.575), mat=MAT["oatmeal"], bev=0.012, coll=c)
            std.rbox(f"SX_F{f}_R{r}_Bolster", (0.24, 1.1, 0.18), (x0 + 0.5, 2.2, z0 + 0.65), mat=MAT["accent"], bev=0.08, coll=c)
            K.box(c, f"SX_F{f}_R{r}_Night", (x0 + 0.16, 0.8, z0), (x0 + 0.6, 1.25, z0 + 0.5), MAT["teak"], 0.006)
            sphere(c, f"SX_F{f}_R{r}_Lamp", 0.09, (x0 + 0.38, 1.02, z0 + 0.72), MAT["lamp"], 20)
            bb_light(c, f"SX_F{f}_R{r}_LampL", "POINT", (x0 + 0.38, 1.02, z0 + 0.72), 12.0, 3300.0, size=0.08)
            K.box(c, f"SX_F{f}_R{r}_Rug", (x0 + 1.0, 0.6, z0 + 0.012), (x0 + 3.2, 3.6, z0 + 0.022), MAT["oatmeal"], 0.004)
            K.box(c, f"SX_F{f}_R{r}_Desk", (x0 + 3.2, 0.5, z0 + 0.74), (x0 + 4.1, 1.3, z0 + 0.78), MAT["teak"], 0.004)
            # bathroom pod at the back right: glass shower, marble vanity, basin
            K.box(c, f"SX_F{f}_R{r}_BathWall", (x0 + 2.3, 4.2, z0), (x0 + RW, 4.28, zc), ghost_glass)
            K.box(c, f"SX_F{f}_R{r}_Vanity", (x0 + 2.4, 5.35, z0), (x0 + 3.3, 5.95, z0 + 0.86), MAT["marble"], 0.006)
            K.cyl(c, f"SX_F{f}_R{r}_Basin", 0.2, (x0 + 2.85, 5.65, z0 + 0.86), (x0 + 2.85, 5.65, z0 + 1.0), MAT["marble"], 32)
            K.box(c, f"SX_F{f}_R{r}_ShowerTray", (x0 + 3.35, 4.3, z0), (x0 + RW - 0.05, 5.95, z0 + 0.04), M["stone"], 0.004)
            lookdev.add_recessed_downlight(f"SX_F{f}_R{r}_DL", (x0 + 2.0, 1.4, zc), "downlight_55deg.ies", power=60.0,
                                           temp_k=3500.0, coll=c)
            # the cassette and its two chilled branches; the bathroom's hot supply + return into the shower wall
            xc, yc = x0 + 2.0, 2.6
            cas = put(c, "cassette_4way", "STD_cassette_4way", f"SX_F{f}_R{r}_Cassette", (xc, yc, zc), 0.0)
            bpy.context.view_layer.update()
            ps = HV.port_world(cas, "PORT_chw_supply_1")
            pr_ = HV.port_world(cas, "PORT_chw_return_1")
            mep.port(f"SX_F{f}_R{r}_cs", ps, (1, 0, 0))
            mep.port(f"SX_F{f}_R{r}_cr", pr_, (1, 0, 0))
            ys, yr = RIS["chw_s"][0], RIS["chw_r"][0]
            ts = mep.tee(f"SX_F{f}_HDR_chw_s", Vector((ps.x + 0.30, ys, hdr["chw_s"])))
            mep.run(c, f"SX_F{f}_R{r}_CS", "cold", "S", [ps, (ps.x + 0.30, ps.y, ps.z), (ps.x + 0.30, ys, hdr["chw_s"])],
                    0.022, f"SX_F{f}_R{r}_cs", ts, cold["S"], size="branch")
            tr_ = mep.tee(f"SX_F{f}_HDR_chw_r", Vector((pr_.x + 0.16, yr, hdr["chw_r"])))
            mep.run(c, f"SX_F{f}_R{r}_CR", "cold", "R", [pr_, (pr_.x + 0.16, pr_.y, pr_.z),
                    (pr_.x + 0.16, pr_.y, hdr["chw_r"]), (pr_.x + 0.16, yr, hdr["chw_r"])],
                    0.022, f"SX_F{f}_R{r}_cr", tr_, cold["R"], size="branch")
            xb = x0 + 3.65
            for q, dx in (("hw_s", 0.0), ("hw_r", 0.16)):
                y = RIS[q][0]
                wp = mep.port(f"SX_F{f}_R{r}_{q}", (xb + dx, 5.97, z0 + 1.15), (0, -1, 0), kind="wall")
                tt = mep.tee(f"SX_F{f}_HDR_{q}", Vector((xb + dx, y, hdr[q])))
                mep.run(c, f"SX_F{f}_R{r}_{q.upper()}", "hot", RIS[q][2], [Vector((xb + dx, y, hdr[q])),
                        (xb + dx, y, z0 + 1.15), wp], 0.020, tt, f"SX_F{f}_R{r}_{q}", hot[RIS[q][2]], size="branch")
            K.box(c, f"SX_F{f}_R{r}_Mixer", (xb - 0.06, 5.93, z0 + 1.08), (xb + 0.22, 5.95, z0 + 1.22), MAT["brass"], 0.003)
    mep.wall_sleeves(c)
    mep.tee_fittings(c)
    style.match_mep_supports(mep)
    K.box(c, "SX_Lawn", (ox - 60.0, -40.0, -4.5), (XS + 60.0, -0.5, -4.44), MAT["lawn"])
    for k, (x, y) in enumerate(((ox - 6.0, -6.0), (XS + 5.0, -5.0), (ox - 14.0, 12.0), (XS + 12.0, 14.0))):
        ph(c, "tree_small_02", f"SX_Tree{k}", (x, y, -4.44), 70.0 * k, 3.0)
    cam_o = cam("Cam_4_section", ((ox + XS) / 2, -19.5, 5.2), ((ox + XS) / 2, 4.0, 5.2), lens=28.0, fstop=8.0,
                focus=((ox + XS) / 2, 3.0, 5.0), shift_y=0.02)
    shot("hotel_section", cam_o, "exterior", -1.25, "morning", 0.70, 200.0,
         sun=dict(elev=38.0, az=-140.0, energy=4.0, temp=5800.0), subjects=(),
         crops=((0.35, 0.5), (0.85, 0.5)))
    cam_c = cam("Cam_4b_section_close", (ox + 6.2, -4.2, 5.55), (ox + 6.2, 4.0, 5.55), lens=28.0, fstop=5.6,
                focus=(ox + 6.2, 3.4, 5.6), shift_y=0.06)
    shot("section_closeup", cam_c, "exterior", -1.05, "morning", 0.70, 200.0,
         sun=dict(elev=38.0, az=-140.0, energy=4.0, temp=5800.0), subjects=(), crops=((0.5, 0.75), (0.5, 0.4)))


# ====================================================================== 6  the hotel laundry: AVITOR hot water into the washers
def s_laundry(ox=1200.0):
    c = coll("H6_Laundry")
    W, D, H = 9.0, 6.5, 3.6
    t = 0.2
    K.box(c, "LD_Floor", (ox - t, -t, -0.12), (ox + W + t, D + t, 0.0), MAT["terrazzo"])
    K.box(c, "LD_Ceiling", (ox, 0.0, H), (ox + W, D, H + 0.06), MAT["ivory"], 0.003)
    K.box(c, "LD_Plenum", (ox - t, -t, H + 0.12), (ox + W + t, D + t, H + 0.20), MAT["plenum"])
    wt = std._principled("h_ld_tile", (0.70, 0.71, 0.72), rough=0.35, coat=0.2, noise=0.02)
    K.wall(c, "LD_Back", ox - t, ox + W + t, 0.0, H + 0.12, D, t, wt,
           [(ox + 1.0 + k * 2.6, ox + 2.6 + k * 2.6, 2.45, 3.25) for k in range(3)])
    for k in range(3):
        K.window(c, f"LD_Win{k}", ox + 1.0 + k * 2.6, ox + 2.6 + k * 2.6, 2.45, 3.25, D, t=0.2, panes=2, sill=False)
    K.box(c, "LD_Front", (ox - t, -t, 0.0), (ox + W + t, 0.0, H + 0.12), wt, 0.004)
    K.box(c, "LD_WallL", (ox - t, 0.0, 0.0), (ox, D, H + 0.12), wt, 0.004)
    K.box(c, "LD_WallR", (ox + W, 0.0, 0.0), (ox + W + t, D, H + 0.12), wt, 0.004)
    K.box(c, "LD_Splash", (ox, D - 0.02, 0.0), (ox + W, D, 1.6), wt, 0.002)
    outside_y = D + 0.2
    K.box(c, "LD_OutWall", (ox - 20.0, outside_y + 6.0, -0.1), (ox + W + 20.0, outside_y + 6.3, 6.0), MAT["sandstone"], 0.004)
    ph(c, "tree_small_02", "LD_OutTree", (ox + 4.5, outside_y + 3.5, -0.1), 30.0, 2.0)
    mep.WALLS.append((Vector((ox - t, D, 0.0)), Vector((ox + W + t, D + t, H))))
    # three commercial washers on inertia plinths, hot (AVITOR) + cold headers on the back wall, valves on every drop
    hot = std._principled("h_ld_hot", std._srgb("#C23A2E"), rough=0.34, coat=0.3, noise=0.02)
    cpvc = std._principled("h_ld_cold", std._srgb("#D8DCE0"), rough=0.45, noise=0.02)
    mep.FLOOR_Z = 0.0
    mep.SLAB_Z = H
    YH, ZH = D - 0.12, 2.05
    hw_a = mep.port("LD_HW_in", (ox - 0.02, YH, ZH), (1, 0, 0), kind="wall")
    hw_b = mep.port("LD_HW_cap", (ox + 7.6, YH, ZH), (-1, 0, 0), kind="cap")
    mep.run(c, "LD_HW_HDR", "hot", "S", [hw_a, hw_b], 0.026, "LD_HW_in", "LD_HW_cap", hot)
    YC = D - 0.30                                     # cold header in front of the hot one, its drops clear of the hot main
    cw_a = mep.port("LD_CW_in", (ox - 0.02, YC, ZH + 0.16), (1, 0, 0), kind="wall")
    cw_b = mep.port("LD_CW_cap", (ox + 7.6, YC, ZH + 0.16), (-1, 0, 0), kind="cap")
    mep.run(c, "LD_CW_HDR", "feed", "S", [cw_a, cw_b], 0.020, "LD_CW_in", "LD_CW_cap", cpvc)
    for k in range(3):
        x = ox + 1.6 + k * 2.4
        K.box(c, f"LD_Plinth{k}", (x - 0.55, D - 1.55, 0.0), (x + 0.55, D - 0.35, 0.12), M["concrete"], 0.006)
        u = put(c, "laundry_washer", "STD_laundry_washer__freestanding_rigid_mount", f"LD_Washer{k}", (x, D - 0.95, 0.0), 0.0)
        bpy.context.view_layer.update()
        ph_ = HV.port_world(u, "PORT_avitor_hot_water_inlet")
        pc_ = HV.port_world(u, "PORT_cold_water_inlet")
        mep.port(f"LD_W{k}_hot", ph_, (0, 1, 0))
        mep.port(f"LD_W{k}_cold", pc_, (0, 1, 0))
        th = mep.tee("LD_HW_HDR", Vector((ph_.x, YH, ZH)))
        mep.run(c, f"LD_W{k}_HW", "hot", "S", [Vector((ph_.x, YH, ZH)), (ph_.x, YH, ph_.z), ph_], 0.016, th, f"LD_W{k}_hot", hot,
                size="branch")
        mep.valve(c, f"LD_W{k}_HWV", f"LD_W{k}_HW", (ph_.x, YH, ph_.z + 0.30), "hot")
        tc_ = mep.tee("LD_CW_HDR", Vector((pc_.x, YC, ZH + 0.16)))
        mep.run(c, f"LD_W{k}_CW", "feed", "S", [Vector((pc_.x, YC, ZH + 0.16)), (pc_.x, YC, pc_.z), pc_], 0.014, tc_,
                f"LD_W{k}_cold", cpvc, size="branch")
        mep.valve(c, f"LD_W{k}_CWV", f"LD_W{k}_CW", (pc_.x, YC, pc_.z + 0.30), "cold")
        # warm water + a little foam visible through the porthole
        K.cyl(c, f"LD_W{k}_Water", 0.20, (x, D - 0.95 - 0.52, 0.55), (x, D - 0.95 - 0.40, 0.55), MAT["water"], 32)
    mep.wall_sleeves(c)
    mep.tee_fittings(c)
    K.box(c, "LD_Tag", (ox + 0.4, YH - 0.03, ZH - 0.09), (ox + 0.75, YH - 0.02, ZH + 0.09), MAT["brass"], 0.002)
    # folding tables with stacks of white linen and towels, a linen trolley
    linen_w = std._principled("h_linen_white", (0.86, 0.87, 0.88), rough=0.85, sheen=0.5, noise=0.04)
    for k, x in enumerate((ox + 1.0, ox + 4.2)):
        K.box(c, f"LD_Table{k}", (x, 1.2, 0.88), (x + 2.6, 2.2, 0.92), M["steel"], 0.003)
        for j, xx in enumerate((x + 0.1, x + 2.46)):
            K.box(c, f"LD_TableLeg{k}{j}", (xx, 1.25, 0.0), (xx + 0.04, 2.15, 0.88), M["steel"], 0.002)
        for s_ in range(5):
            h = 0.10 + 0.06 * ((s_ * 3 + k) % 4)
            x0 = x + 0.15 + s_ * 0.48
            for q in range(int(h / 0.05)):
                K.box(c, f"LD_Linen{k}{s_}{q}", (x0, 1.35, 0.92 + q * 0.05), (x0 + 0.40, 2.0, 0.965 + q * 0.05),
                      linen_w, 0.012)
    K.box(c, "LD_Trolley", (ox + 7.4, 1.0, 0.25), (ox + 8.6, 1.8, 1.0), MAT["linen"], 0.03)
    for k, y in enumerate((0.9, 2.3)):                       # steel shelving with folded towels and bath robes
        K.box(c, f"LD_ShelfPostA{k}", (ox + 0.02, y, 0.0), (ox + 0.06, y + 0.04, 2.1), M["steel"], 0.002)
        K.box(c, f"LD_ShelfPostB{k}", (ox + 0.02, y + 1.36, 0.0), (ox + 0.06, y + 1.40, 2.1), M["steel"], 0.002)
        for j, z in enumerate((0.15, 0.65, 1.15, 1.65)):
            K.box(c, f"LD_Shelf{k}{j}", (ox + 0.02, y, z), (ox + 0.52, y + 1.4, z + 0.03), M["steel"], 0.002)
            for q in range(3):
                hh = 0.18 + 0.06 * ((k + j + q) % 3)
                mat = linen_w if (j + q) % 3 else MAT["oatmeal"]
                K.box(c, f"LD_Towels{k}{j}{q}", (ox + 0.07, y + 0.08 + q * 0.44, z + 0.03), (ox + 0.47, y + 0.46 + q * 0.44, z + 0.03 + hh), mat, 0.02)
    for k, x in enumerate((ox + 5.9, ox + 7.0)):             # canvas linen carts
        K.box(c, f"LD_Cart{k}", (x, 2.6 + 0.3 * k, 0.18), (x + 0.8, 3.3 + 0.3 * k, 0.85), MAT["slate"], 0.03)
        K.box(c, f"LD_CartLinen{k}", (x + 0.06, 2.66 + 0.3 * k, 0.78), (x + 0.74, 3.24 + 0.3 * k, 0.92), linen_w, 0.06)
        for j, (dx, dy) in enumerate(((0.08, 0.06), (0.72, 0.06), (0.08, 0.64), (0.72, 0.64))):
            K.cyl(c, f"LD_CartWheel{k}{j}", 0.06, (x + dx, 2.6 + 0.3 * k + dy, 0.0), (x + dx, 2.6 + 0.3 * k + dy, 0.12), MAT["bronze"], 12)
    for k in range(4):
        for j, y in enumerate((1.7, 4.4)):
            lookdev.add_recessed_downlight(f"LD_DL{k}{j}", (ox + 1.5 + k * 2.1, y, H), "downlight_55deg.ies", power=220.0,
                                           temp_k=5500.0, coll=c)
    cam_o = cam("Cam_6_laundry", (ox + W - 0.6, 0.45, 1.55), (ox + 2.2, D, 1.25), lens=24.0, fstop=5.6,
                focus=(ox + 4.0, D - 0.95, 1.0), shift_y=0.04)
    shot("hotel_laundry", cam_o, "interior", 1.35, "morning", 1.0, 120.0,
         sun=dict(elev=40.0, az=10.0, energy=4.0, temp=5800.0), subjects=("LD_Washer1",), mep_check=True,
         crops=((0.45, 0.62), (0.70, 0.40)))


# ====================================================================== 7  a winter morning: warm floor, hot bath, warm air
def s_winter(ox=1500.0):
    c = coll("H7_Winter")
    W, D, H = 4.2, 4.6, 3.0
    t = 0.2
    # floor: whole and solid; a scan beam turns a band of it see-through to show the warm-water loop (Dev, 30 Nov)
    FX0, FY0 = ox + 1.0, 1.3
    bath_setup = radiant_floor(c, "WB", ox, W, D, MAT["marble"], band_w=1.4)
    g = 0.025
    K.box(c, "WB_Ceiling", (ox + g, g, H), (ox + W - g, D - g, H + 0.06), MAT["ivory"], 0.003)
    K.box(c, "WB_Plenum", (ox - t, -t, H + 0.12), (ox + W + t, D + t, H + 0.20), MAT["plenum"])
    K.wall(c, "WB_Back", ox - t, ox + W + t, 0.0, H + 0.12, D, t, MAT["marble"], [(ox + 1.2, ox + 3.6, 0.9, 2.6)])
    K.window(c, "WB_Win", ox + 1.2, ox + 3.6, 0.9, 2.6, D, t=0.2, panes=2, sill=True)
    K.box(c, "WB_Front", (ox - t, -t, 0.0), (ox + W + t, 0.0, H + 0.12), MAT["ivory"], 0.004)
    K.box(c, "WB_WallL", (ox - t, 0.0, 0.0), (ox, D, H + 0.12), MAT["ivory"], 0.003)
    K.box(c, "WB_WallR", (ox + W, 0.0, 0.0), (ox + W + t, D, H + 0.12), MAT["marble"], 0.003)
    # outside: a foggy Delhi winter morning (a low-density mist volume between the glass and the trees)
    K.box(c, "WB_Terrace", (ox - 6.0, D + 0.2, -0.3), (ox + W + 6.0, D + 12.0, -0.2), M["stone"])
    for k, x in enumerate((ox - 1.5, ox + 2.0, ox + 5.5)):
        ph(c, "tree_small_02", f"WB_Tree{k}", (x, D + 5.0 + 2.0 * k, -0.2), 50.0 * k, 2.2)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(ox + W / 2, D + 6.0, 3.0))
    fog = bpy.context.active_object
    fog.name = "WB_Fog"
    fog.scale = (W + 14.0, 11.0, 6.5)
    fm = bpy.data.materials.new("h_fog")
    fm.use_nodes = True
    fn = fm.node_tree.nodes
    fn.clear()
    fo = fn.new("ShaderNodeOutputMaterial")
    fv = fn.new("ShaderNodeVolumePrincipled")
    fv.inputs["Density"].default_value = 0.09
    fv.inputs["Color"].default_value = (0.92, 0.93, 0.95, 1.0)
    fm.node_tree.links.new(fv.outputs["Volume"], fo.inputs["Volume"])
    fog.data.materials.append(fm)
    for cc in list(fog.users_collection):
        cc.objects.unlink(fog)
    c.objects.link(fog)
    # the bath filling from a wall spout, steam rising; a slipper on the warm floor
    put(c, "freestanding_bathtub", "STD_freestanding_bathtub_normal_light", "WB_Tub", (ox + 3.05, 3.65, 0.0), 0.0)
    K.box(c, "WB_Spout", (ox + 3.0, D - 0.18, 0.95), (ox + 3.1, D, 0.99), MAT["brass"], 0.004)
    lookdev.add_water_stream_and_steam(c, "WB_BathFill", (ox + 3.05, D - 0.17, 0.95), 0.40, stream_r=0.010, steam_density=2.2)
    for k, x in enumerate((FX0 + 0.7, FX0 + 0.95)):
        std.rbox(f"WB_Slipper{k}", (0.11, 0.28, 0.035), (x + 1.3, FY0 + 0.15 + 0.05 * k, 0.0175), mat=MAT["linen"], bev=0.016, coll=c)
    K.box(c, "WB_Vanity", (ox + 0.02, 0.6, 0.0), (ox + 0.62, 1.9, 0.85), MAT["teak"], 0.006)
    K.box(c, "WB_VanityTop", (ox + 0.02, 0.6, 0.85), (ox + 0.66, 1.9, 0.89), MAT["marble"], 0.004)
    K.cyl(c, "WB_Basin", 0.2, (ox + 0.34, 1.25, 0.89), (ox + 0.34, 1.25, 1.03), MAT["marble"], 32)
    K.box(c, "WB_TowelRail", (ox + 0.02, 2.4, 1.0), (ox + 0.08, 3.4, 1.04), MAT["brass"], 0.003)
    K.box(c, "WB_Towel", (ox + 0.06, 2.5, 0.55), (ox + 0.10, 3.3, 1.02), MAT["linen"], 0.01)
    K.box(c, "WB_Mirror", (ox + 0.01, 0.75, 1.15), (ox + 0.03, 1.75, 2.15), M["glass"], 0.002)
    K.box(c, "WB_MirrorFrame", (ox + 0.0, 0.72, 1.12), (ox + 0.012, 1.78, 2.18), MAT["bronze"], 0.002)
    ph(c, "potted_plant_04", "WB_Plant", (ox + W - 0.35, D - 0.40, 0.0), 20.0, 1.0)
    side_table(c, "WB_Stool", ox + 2.05, 3.75, r=0.20, h=0.45)
    ph(c, "ceramic_vase_02", "WB_Vase", (ox + 2.05, 3.75, 0.45), 0.0, 0.8)
    for k in range(3):
        K.box(c, f"WB_TowelStack{k}", (ox + 0.12, 0.70, 0.30 + k * 0.08), (ox + 0.52, 1.05, 0.37 + k * 0.08), MAT["linen"], 0.02)
    put(c, "cassette_4way", "STD_cassette_4way", "WB_Cassette", (ox + 2.1, 1.4, H), 0.0)
    for k, (x, y) in enumerate(((0.9, 1.0), (3.3, 1.0))):
        lookdev.add_recessed_downlight(f"WB_DL{k}", (ox + x, y, H), "downlight_36deg.ies", power=70.0, temp_k=4500.0, coll=c)
    lookdev.add_recessed_downlight("WB_DL_Steam", (ox + 3.05, D - 0.40, H), "downlight_36deg.ies", power=260.0,
                                   temp_k=4000.0, coll=c)
    cam_o = cam("Cam_7_winter", (ox + W - 0.30, 0.20, 1.80), (ox + 1.5, D, 1.80), lens=24.0, fstop=5.6,
                focus=(FX0 + 0.8, FY0 + 0.8, 0.0), shift_y=-0.24)
    shot("winter_bath", cam_o, "interior", 0.95, "morning", 0.75, 150.0,
         sun=dict(elev=12.0, az=0.0, energy=1.2, temp=6500.0), subjects=("WB_Tub",), mep_check=True,
         crops=((0.25, 0.25), (0.60, 0.50)), pre=bath_setup(ox + 0.85, "hot"))


# ====================================================================== 9  the same roof space: standard HVAC | AVITOR
def s_compare(ox=1800.0):
    c = coll("H9_Compare")
    N, PITCH, L = 4, 1.9, 9.6
    XL0 = ox                      # left court (standard VRF)
    XD = ox + L                   # divider wall
    XR0 = XD + 0.3                # right court (AVITOR)
    XW = XR0 + L                  # plant-room wall on the right
    K.box(c, "CP_Slab", (ox - 10.0, -12.0, -0.35), (XW + 10.0, 6.0, 0.0), MAT["pavers"])
    K.box(c, "CP_CityFloor", (ox - 400.0, -400.0, -30.4), (XW + 400.0, 600.0, -30.0), MAT["road"])
    city(c, ox - 300.0, XW + 300.0, 60.0, 320.0, seed=17, hmin=10.0, hmax=27.0, z0=-30.0)
    CH = 2.9
    for nm, x0_, x1_ in (("L", XL0, XD), ("R", XR0, XW)):
        K.box(c, f"CP_Floor{nm}", (x0_, -1.6, 0.0), (x1_, 1.75, 0.03), M["stone"], 0.004)
        K.box(c, f"CP_Back{nm}", (x0_, 1.75, 0.0), (x1_, 1.95, CH), MAT["ivory_ext"], 0.004)
        K.coping(c, f"CP_CapBack{nm}", x0_, x1_, 1.75, 1.95, CH)
    K.box(c, "CP_Divider", (XD, -1.6, 0.0), (XR0, 1.95, CH), MAT["sandstone"], 0.004)
    K.box(c, "CP_WallW", (XL0 - 0.3, -1.6, 0.0), (XL0, 1.95, CH), MAT["ivory_ext"], 0.004)
    K.box(c, "CP_PlantRoom", (XW, -3.0, 0.0), (XW + 4.0, 1.95, 3.6), MAT["sandstone"], 0.006)
    mep.WALLS.append((Vector((XL0 - 0.3, -1.6, 0.0)), Vector((XL0, 1.95, CH))))
    mep.WALLS.append((Vector((XW, -3.0, 0.0)), Vector((XW + 0.25, 1.95, 3.6))))
    mep.FLOOR_Z = 0.03
    # LEFT: four standard VRF outdoor units on the same pads, refrigerant mains (gas + liquid) along the front
    copper = std.metal_mat("h_copper_ins", "#2B2B2B", rough=0.6, metallic=0.0, bump_str=0.02)   # black-insulated copper
    XV = [XL0 + 1.6 + i * PITCH for i in range(N)]
    for nm_, y_, z_ in (("gas", -0.80, 0.55), ("liq", -0.95, 0.345)):
        a = mep.port(f"CP_V_{nm_}_wall", (XL0 - 0.12, y_, z_), (1, 0, 0), kind="wall")
        b = mep.port(f"CP_V_{nm_}_cap", (XV[-1] + 0.9, y_, z_), (-1, 0, 0), kind="cap")
        mep.run(c, f"CP_V_{nm_}_MAIN", "gas", "S", [a, b], 0.022 if nm_ == "gas" else 0.014, f"CP_V_{nm_}_wall",
                f"CP_V_{nm_}_cap", copper)
    for i, x in enumerate(XV):
        K.box(c, f"CP_VPad{i}", (x - 0.55, -0.55, 0.03), (x + 0.55, 0.45, 0.13), M["concrete"], 0.006)
        u = put(c, "vrf_outdoor", "STD_vrf_outdoor__single", f"CP_VRF_{i + 1}", (x, 0.0, 0.13), 0.0)
        bpy.context.view_layer.update()
        pg = HV.port_world(u, "PORT_gas_1")
        pl = HV.port_world(u, "PORT_liquid_1")
        mep.port(f"CP_V{i}_g", pg, (0, -1, 0))
        mep.port(f"CP_V{i}_l", pl, (0, -1, 0))
        tg = mep.tee("CP_V_gas_MAIN", Vector((pg.x, -0.80, 0.55)))
        mep.run(c, f"CP_V{i}_G", "gas", "S", [pg, (pg.x, -0.62, pg.z), (pg.x, -0.62, 0.55), (pg.x, -0.80, 0.55)], 0.016,
                f"CP_V{i}_g", tg, copper, size="branch")
        tl = mep.tee("CP_V_liq_MAIN", Vector((pl.x, -0.95, 0.345)))
        mep.run(c, f"CP_V{i}_L", "gas", "S", [pl, (pl.x, -0.95, pl.z)], 0.010, f"CP_V{i}_l", tl, copper, size="branch")
    # RIGHT: four AVITORs in the same footprint, chilled headers high on the rack, hot headers low
    X = [XR0 + 1.6 + i * PITCH for i in range(N)]
    RZ = 2.55
    for i in range(N + 1):
        xp = (X[i] if i < N else X[-1] + PITCH) - 0.78
        K.box(c, f"CP_Upright{i}", (xp - 0.08, 0.505, 0.03), (xp + 0.08, 0.565, RZ), MAT["rack"], 0.002)
        mep.WALLS.append((Vector((xp - 0.08, 0.505, 0.03)), Vector((xp + 0.08, 0.565, RZ))))
    K.box(c, "CP_RackBeam", (XR0 + 0.4, 0.36, RZ), (XW, 0.72, RZ + 0.12), MAT["rack"], 0.002)
    mep.SLAB_Z = RZ
    cold = {f: lookdev.pipe_flow_material("cold", f) for f in "SR"}
    hot = {f: lookdev.pipe_flow_material("hot", f) for f in "SR"}
    H = {"chw_supply": (0.45, 2.25, "cold", "S", -0.72), "chw_return": (0.62, 2.25, "cold", "R", -0.84),
         "hw_supply": (0.45, 0.22, "hot", "S", -0.96), "hw_return": (0.62, 0.22, "hot", "R", -1.08)}
    for q, (yh, zh, kind, fl, _) in H.items():
        a = mep.port(f"CP_WALL_{q}", (XW + 0.12, yh, zh), (-1, 0, 0), kind="wall")
        b = mep.port(f"CP_CAP_{q}", (X[0] - 1.35, yh, zh), (1, 0, 0), kind="cap")
        mep.run(c, f"CP_HDR_{q}", kind, fl, [a, b], 0.036, f"CP_WALL_{q}", f"CP_CAP_{q}", (cold if kind == "cold" else hot)[fl])
    for i, x in enumerate(X):
        K.box(c, f"CP_APad{i}", (x - 0.62, -0.32, 0.03), (x + 0.54, 0.28, 0.13), M["concrete"], 0.006)
        u = put(c, "avitor", "STD_avitor__5tr_closed", f"CP_AVITOR_{i + 1}", (x, 0.0, 0.13), 0.0)
        bpy.context.view_layer.update()
        for q, (yh, zh, kind, fl, dx) in H.items():
            p = HV.port_world(u, f"PORT_{q}_1")
            mep.port(f"CP_U{i}_{q}", p, (-1, 0, 0))
            xv = x + dx
            top = Vector((xv, yh, zh))
            t_ = mep.tee(f"CP_HDR_{q}", top)
            mep.run(c, f"CP_U{i}_{q}", kind, fl, [p, (xv, p.y, p.z), (xv, yh, p.z), top],
                    0.026 if kind == "cold" else 0.024, f"CP_U{i}_{q}", t_, (cold if kind == "cold" else hot)[fl], size="branch")
    mep.wall_sleeves(c)
    mep.tee_fittings(c)
    style.match_mep_supports(mep)
    cx = (XL0 + XW) / 2
    cam_o = cam("Cam_9_compare", (cx, -13.0, 2.5), (cx, 0.5, 2.5), lens=24.0, fstop=8.0, focus=(cx, 0.0, 0.8), shift_y=0.02)
    shot("same_space", cam_o, "exterior", -1.45, "morning", 0.60, 160.0,
         sun=dict(elev=36.0, az=-150.0, energy=4.4, temp=5800.0),
         subjects=tuple(f"CP_AVITOR_{i + 1}" for i in range(N)) + tuple(f"CP_VRF_{i + 1}" for i in range(N)),
         mep_check=True, crops=((0.25, 0.5), (0.75, 0.5)))


def label_same_space(path):
    """4b comparison labels (one image split down the middle, short labels, no boxes)."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(path).convert("RGB")
    w, h = im.size
    k = w / 1920.0
    fd = os.path.join(FONT_DIR, "InterDisplay-Medium.otf")
    big, mid, sm = (ImageFont.truetype(fd, int(s * k)) for s in (46, 30, 24))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, w, int(250 * k)), fill=(0, 0, 0, 0))
    grad = Image.new("L", (1, int(300 * k)))
    for y in range(int(300 * k)):
        grad.putpixel((0, y), int(150 * (1 - y / (300 * k))))
    shade = Image.new("RGBA", (w, int(300 * k)), (10, 12, 16, 255))
    shade.putalpha(grad.resize((w, int(300 * k))))
    im.paste(shade, (0, 0), shade)
    d = ImageDraw.Draw(im)
    d.text((w / 2, int(40 * k)), "Same space.", font=big, fill=(255, 255, 255), anchor="mt")
    lx, rx = int(110 * k), int(w / 2 + 70 * k)
    d.text((lx, int(115 * k)), "Standard HVAC", font=mid, fill=(255, 255, 255))
    d.text((lx, int(158 * k)), "Cools your air. That's it.", font=sm, fill=(225, 228, 232))
    d.text((rx, int(115 * k)), "AVITOR", font=mid, fill=(255, 255, 255))
    lines = ["Cools your air, and heats your water up to 55 °C", "Chilled water at 7 °C · warm air up to 30 °C in winter",
             "Warms floors and the pool · up to 40% less power*", "Safe mode, and alerts on your phone"]
    for i, s_ in enumerate(lines):
        d.text((rx, int((158 + 34 * i) * k)), s_, font=sm, fill=(225, 228, 232))
    d.text((w / 2, h - int(36 * k)), "*Compared with a separate air conditioner and water heater doing the same work; "
           "savings depend on use. Terms and conditions apply.", font=ImageFont.truetype(fd, int(24 * k)),
           fill=(235, 235, 235), anchor="mb")
    d.line((w / 2, int(110 * k), w / 2, int(300 * k)), fill=(255, 255, 255), width=max(1, int(2 * k)))
    im.save(path.replace(".png", "_labelled.png"))


# ====================================================================== 10 / 11  the floor itself: a scan beam reveals the loop
def beam_floor_mat(base, name, ghost_tint=(0.92, 0.96, 1.0)):
    """`base` with a see-through band: inside world-X [x0, x1] the surface turns into a faint x-ray ghost."""
    m = base.copy()
    m.name = name
    nt = m.node_tree
    Nn, Lk = nt.nodes, nt.links
    out = next(n for n in Nn if n.bl_idname == "ShaderNodeOutputMaterial")
    src = out.inputs["Surface"].links[0].from_socket
    geo = Nn.new("ShaderNodeNewGeometry")
    sep = Nn.new("ShaderNodeSeparateXYZ")
    Lk.new(geo.outputs["Position"], sep.inputs["Vector"])
    gt = Nn.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    lt = Nn.new("ShaderNodeMath"); lt.operation = "LESS_THAN"
    mu = Nn.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
    Lk.new(sep.outputs["X"], gt.inputs[0]); Lk.new(sep.outputs["X"], lt.inputs[0])
    Lk.new(gt.outputs[0], mu.inputs[0]); Lk.new(lt.outputs[0], mu.inputs[1])
    lw = Nn.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    tr = Nn.new("ShaderNodeBsdfTransparent")
    gl = Nn.new("ShaderNodeBsdfDiffuse"); gl.inputs["Color"].default_value = (*ghost_tint, 1.0)
    gm = Nn.new("ShaderNodeMixShader")
    fm = Nn.new("ShaderNodeMath"); fm.operation = "MULTIPLY"; fm.inputs[1].default_value = 0.30
    Lk.new(lw.outputs["Facing"], fm.inputs[0])
    Lk.new(fm.outputs[0], gm.inputs["Fac"]); Lk.new(tr.outputs[0], gm.inputs[1]); Lk.new(gl.outputs[0], gm.inputs[2])
    mx = Nn.new("ShaderNodeMixShader")
    Lk.new(mu.outputs[0], mx.inputs["Fac"]); Lk.new(src, mx.inputs[1]); Lk.new(gm.outputs[0], mx.inputs[2])
    Lk.new(mx.outputs[0], out.inputs["Surface"])
    return m, (gt, lt)


def radiant_floor(c, P, ox, W, D, finish_base, band_w=1.5):
    """A whole solid floor (stone / screed with the loop / foil board / slab) plus the scan beam.
    Returns setup(x0, kind) -> a callable that moves the beam to [x0, x0 + band_w] and colours the loop."""
    finish, band_f = beam_floor_mat(finish_base, f"h_{P}_floor_beam")
    screed_base = std._principled(f"h_{P}_screed", (0.42, 0.43, 0.44), rough=0.9, noise=0.05)
    screed, band_s = beam_floor_mat(screed_base, f"h_{P}_screed_beam", ghost_tint=(0.80, 0.84, 0.88))
    foil = std.metal_mat(f"h_{P}_foil", "#C9CDD1", rough=0.35, metallic=0.9, bump_str=0.02)
    t = 0.2
    K.box(c, f"{P}_Finish", (ox, 0.0, -0.03), (ox + W, D, 0.0), finish)
    K.box(c, f"{P}_Screed", (ox, 0.0, -0.09), (ox + W, D, -0.03), screed)
    K.box(c, f"{P}_Insul", (ox, 0.0, -0.11), (ox + W, D, -0.09), foil)
    K.box(c, f"{P}_Slab", (ox - t, -t, -0.31), (ox + W + t, D + t, -0.11), M["concrete"])
    # the manifold cabinet low in the back-left corner; the loop drops from it into the screed
    K.box(c, f"{P}_Manifold", (ox + 0.15, D - 0.16, 0.0), (ox + 0.85, D, 0.62), MAT["ivory"], 0.006)
    K.box(c, f"{P}_ManifoldGrille", (ox + 0.22, D - 0.165, 0.42), (ox + 0.78, D - 0.16, 0.56), MAT["bronze"], 0.002)
    mep.BEND["floor"] = 0.085
    mep.FLOOR_Z = -0.11
    ZP, PITCH = -0.06, 0.20
    X0, YT, YB = ox + 0.45, D - 0.30, 0.35
    NLEG = int((ox + W - 0.30 - X0) / PITCH) + 1
    NLEG -= 1 - NLEG % 2                                   # odd: the last leg ends at the front, next to the return
    xa, xr = X0, ox + 0.25
    a = mep.port(f"{P}_SUP", (xa, D - 0.08, 0.12), (0, 0, -1))
    b = mep.port(f"{P}_RET", (xr, D - 0.08, 0.12), (0, 0, -1))
    pts = [a, (xa, D - 0.08, ZP)]
    for k in range(NLEG):
        x = X0 + k * PITCH
        if k % 2 == 0:
            pts += [(x, YT, ZP), (x, YB, ZP)] if k else [(x, YB, ZP)]
        else:
            pts += [(x, YB, ZP), (x, YT, ZP)]
    xl = X0 + (NLEG - 1) * PITCH
    pts += [(xl, 0.18, ZP), (xr, 0.18, ZP), (xr, D - 0.08, ZP), b]
    mats = {"hot": std._principled(f"h_{P}_loop_hot", (0.80, 0.07, 0.04), rough=0.35, emis=(1.0, 0.12, 0.05), emis_s=2.2,
                                   noise=0.0, unclamped=True),
            "cold": std._principled(f"h_{P}_loop_cold", (0.04, 0.25, 0.85), rough=0.35, emis=(0.10, 0.42, 1.0), emis_s=2.6,
                                    noise=0.0, unclamped=True)}
    loop = mep.run(c, f"{P}_Loop", "hot", "S", pts, 0.010, f"{P}_SUP", f"{P}_RET", mats["hot"], size="floor", supports="none")
    rn = mep.RUNS[f"{P}_Loop"]                             # clipped to the castellated board every 0.5 m
    L = mep._seg_len(rn["raw"])
    rn["supports"] = [mep._at(rn["raw"], d * 0.5)[0] for d in range(1, int(L / 0.5))]
    # the scan beam: two thin light lines on the floor and a light sheet fading upward at the leading edge
    edge = emit_mat(f"h_{P}_beam_edge", (0.80, 0.92, 1.0), 5.0)
    sheet = bpy.data.materials.new(f"h_{P}_beam_sheet")
    sheet.use_nodes = True
    sn, sl = sheet.node_tree.nodes, sheet.node_tree.links
    sn.clear()
    so = sn.new("ShaderNodeOutputMaterial")
    tco = sn.new("ShaderNodeTexCoord")
    sxyz = sn.new("ShaderNodeSeparateXYZ")
    sl.new(tco.outputs["Generated"], sxyz.inputs["Vector"])
    inv = sn.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    sl.new(sxyz.outputs["Z"], inv.inputs[1])
    pw = sn.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0
    sl.new(inv.outputs[0], pw.inputs[0])
    sc_ = sn.new("ShaderNodeMath"); sc_.operation = "MULTIPLY"; sc_.inputs[1].default_value = 0.35
    sl.new(pw.outputs[0], sc_.inputs[0])
    em = sn.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.75, 0.90, 1.0, 1.0)
    em.inputs["Strength"].default_value = 1.6
    trs = sn.new("ShaderNodeBsdfTransparent")
    mixs = sn.new("ShaderNodeMixShader")
    sl.new(sc_.outputs[0], mixs.inputs["Fac"]); sl.new(trs.outputs[0], mixs.inputs[1]); sl.new(em.outputs[0], mixs.inputs[2])
    sl.new(mixs.outputs[0], so.inputs["Surface"])
    beam = {nm: K.box(c, f"{P}_Beam{nm}", (0.0, 0.0, 0.0005), (0.012, D, 0.004), edge) for nm in ("A", "B")}
    beam["S"] = K.box(c, f"{P}_BeamSheet", (0.0, 0.0, 0.004), (0.004, D, 0.55), sheet)

    BEAMS[P] = dict(band=(band_f, band_s), beam=beam, loop=loop, mats=mats, band_w=band_w)

    def setup(x0, kind):
        def _pre():
            for (gt, lt) in (band_f, band_s):
                gt.inputs[1].default_value = x0
                lt.inputs[1].default_value = x0 + band_w
            beam["A"].location.x = x0 - 0.006
            beam["B"].location.x = x0 + band_w - 0.006
            beam["S"].location.x = x0 + band_w - 0.002
            loop.data.materials[0] = mats[kind]
        return _pre
    return setup


def s_floor(ox=2100.0):
    c = coll("H10_Floor")
    W, D, H = 6.0, 5.0, 3.2
    t = 0.2
    setup = radiant_floor(c, "FH", ox, W, D, MAT["marble"])
    g = 0.025
    K.box(c, "FH_Ceiling", (ox + g, g, H), (ox + W - g, D - g, H + 0.06), MAT["ivory"], 0.003)
    K.box(c, "FH_Plenum", (ox - t, -t, H + 0.12), (ox + W + t, D + t, H + 0.20), MAT["plenum"])
    K.wall(c, "FH_Back", ox - t, ox + W + t, 0.0, H + 0.12, D, t, MAT["ivory"], [(ox + 2.2, ox + 5.6, 0.45, 2.8)])
    K.slider(c, "FH_Win", ox + 2.2, ox + 5.6, 0.45, 2.8, D, panels=3, portal=True)
    K.box(c, "FH_Front", (ox - t, -t, 0.0), (ox + W + t, 0.0, H + 0.12), MAT["ivory"], 0.004)
    K.box(c, "FH_WallL", (ox - t, 0.0, 0.0), (ox, D, H + 0.12), MAT["ivory"], 0.003)
    K.box(c, "FH_WallR", (ox + W, 0.0, 0.0), (ox + W + t, D, H + 0.12), MAT["ivory"], 0.003)
    K.box(c, "FH_Balcony", (ox - 3.0, D + 0.2, -0.12), (ox + W + 3.0, D + 1.6, -0.02), M["stone"])
    K.balustrade(c, "FH_Rail", ox - 1.0, ox + W + 1.0, D + 1.5, -0.02)
    city(c, ox - 150.0, ox + 150.0, D + 40.0, D + 160.0, seed=17, hmin=-60.0, hmax=-10.0)
    sx0, sy0, sy1 = ox + 0.08, 0.9, 3.3                     # a low modern sofa along the left wall, grey upholstery
    std.rbox("FH_SofaBase", (0.95, sy1 - sy0, 0.40), (sx0 + 0.475, (sy0 + sy1) / 2, 0.20), mat=MAT["oatmeal"], bev=0.05, coll=c)
    std.rbox("FH_SofaBack", (0.22, sy1 - sy0, 0.42), (sx0 + 0.11, (sy0 + sy1) / 2, 0.61), mat=MAT["oatmeal"], bev=0.07, coll=c)
    for k, y in enumerate((sy0 + 0.11, sy1 - 0.11)):
        std.rbox(f"FH_SofaArm{k}", (0.95, 0.22, 0.58), (sx0 + 0.475, y, 0.29), mat=MAT["oatmeal"], bev=0.07, coll=c)
    for k in range(2):
        std.rbox(f"FH_SofaSeat{k}", (0.70, 0.98, 0.14), (sx0 + 0.58, sy0 + 0.71 + k * 0.99, 0.47), mat=MAT["linen"], bev=0.05, coll=c)
    for k, y in enumerate((sy0 + 0.55, sy1 - 0.55)):
        std.rbox(f"FH_Cushion{k}", (0.14, 0.46, 0.42), (sx0 + 0.30, y, 0.72), mat=MAT["accent"], bev=0.09, coll=c)
    side_table(c, "FH_Table", ox + 1.55, 2.1, r=0.45, h=0.40)
    ph(c, "ceramic_vase_02", "FH_Vase", (ox + 1.55, 2.1, 0.40), 0.0, 0.8)
    lounge_chair(c, "FH_Arm", ox + W - 0.75, D - 1.1, 200.0)
    ph(c, "potted_plant_02", "FH_Plant", (ox + 1.75, D - 0.40, 0.0), 10.0, 1.3)
    ph(c, "potted_plant_04", "FH_Plant2", (ox + 0.35, 0.45, 0.0), 0.0, 1.0)
    K.box(c, "FH_ArtFrame", (ox + 0.0, 1.0, 1.1), (ox + 0.035, 2.6, 2.1), MAT["bronze"], 0.003)
    std.image_plane("FH_Art", os.path.join(ART, "gallery_art_01.png"), 1.50, 0.90, (ox + 0.037, 1.8, 1.6),
                    rot=(math.pi / 2, 0, -math.pi / 2))
    K.box(c, "FH_Cove", (ox + 0.25, 0.25, H - 0.035), (ox + W - 0.25, 0.30, H - 0.01), MAT["cove"])
    for k, (x, y) in enumerate(((1.2, 1.2), (4.8, 1.2), (3.0, 2.8))):
        lookdev.add_recessed_downlight(f"FH_DL{k}", (ox + x, y, H), "downlight_36deg.ies", power=55.0, temp_k=3500.0, coll=c)
    cam_o = cam("Cam_10_floor", (ox + W - 0.30, 0.22, 2.20), (ox + 1.0, D - 0.3, 2.20), lens=24.0, fstop=5.6,
                focus=(ox + 3.0, 2.2, 0.0), shift_y=-0.26)
    shot("floor_heating_beam", cam_o, "interior", 0.6, "morning", 0.7, 150.0,
         sun=dict(elev=14.0, az=10.0, energy=1.6, temp=6500.0), subjects=("FH_Manifold",), mep_check=True,
         crops=((0.45, 0.25), (0.55, 0.45)), pre=setup(ox + 2.1, "hot"))
    shot("floor_cooling_beam", cam_o, "interior", 0.4, "morning", 0.9, 150.0,
         sun=dict(elev=55.0, az=20.0, energy=4.2, temp=5800.0), subjects=("FH_Manifold",), mep_check=True,
         crops=((0.45, 0.25), (0.55, 0.45)), pre=setup(ox + 3.0, "cold"))

# ====================================================================== build
mep.reset()
mep.setup_aovs(bpy.context.view_layer)
_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in _argv
WANT = [int(x) for x in _argv[_argv.index("--preview") + 1].split(",")] if PREVIEW else [1, 2, 3]
BUILDERS = {1: s_exterior, 2: s_roof, 3: s_room, 4: s_section, 6: s_laundry, 7: s_winter, 9: s_compare, 10: s_floor}
# shot numbers: 1 exterior, 2 roof, 3 room, 4 section (wide), 5 section close-up (built together with 4)
for k in sorted(BUILDERS):
    if k == 9:
        SHOTS.append(None)                 # slot 8 is the grey-room variant of shot 4 (made in post)
    want = k in WANT or (k == 4 and (5 in WANT or 8 in WANT)) or (k == 10 and 11 in WANT)
    if want:
        print(f"BUILD {BUILDERS[k].__name__}", flush=True)
        BUILDERS[k]()
    else:
        SHOTS.append(None)
        if k in (4, 10):
            SHOTS.append(None)
for _o in bpy.data.objects:
    for _sl in getattr(_o, "material_slots", []):
        if _sl.material and "timber" in _sl.material.name:
            _sl.material = MAT["bronze"]
issues = [e for e in HV.ISSUES] + [f"MISSING POLYHAVEN MODEL: {m}" for m in MISSING]
for e in issues:
    print("ISSUE:", e)

w = bpy.data.worlds.new("H_World")
sc.world = w
w.use_nodes = True
nt = w.node_tree
Nn, Lk = nt.nodes, nt.links
Nn.clear()
out = Nn.new("ShaderNodeOutputWorld")
tc = Nn.new("ShaderNodeTexCoord")
mp = Nn.new("ShaderNodeMapping")
env = Nn.new("ShaderNodeTexEnvironment")
env.image = std.load_img(os.path.join(PH, "hdri", f"{HDRI['morning']}_2k.hdr"), "Linear Rec.709")
bg = Nn.new("ShaderNodeBackground")
Lk.new(tc.outputs["Generated"], mp.inputs["Vector"])
Lk.new(mp.outputs["Vector"], env.inputs["Vector"])
Lk.new(env.outputs["Color"], bg.inputs["Color"])
Lk.new(bg.outputs["Background"], out.inputs["Surface"])

sun_d = bpy.data.lights.new("H_Sun", "SUN")
sun_d.angle = math.radians(0.53)
sun_d.use_nodes = True
sbb = sun_d.node_tree.nodes.new("ShaderNodeBlackbody")
sun_d.node_tree.links.new(sbb.outputs["Color"], sun_d.node_tree.nodes["Emission"].inputs["Color"])
sun_o = bpy.data.objects.new("H_Sun", sun_d)
C.objects.link(sun_o)


def apply_shot(s):
    sc.camera = s["cam"]
    bg.inputs["Strength"].default_value = s["ws"]
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(s["wr"]))
    su = s["sun"] or dict(elev=30.0, az=0.0, energy=0.0, temp=5800.0)
    sun_d.energy = su["energy"]
    sbb.inputs["Temperature"].default_value = su["temp"]
    el, az = math.radians(su["elev"]), math.radians(su["az"])
    src = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun_o.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    sc.view_settings.exposure = s["exposure"]
    if s.get("pre"):
        s["pre"]()


BACKEND = lookdev.setup_cycles(sc, res=(1920, 1080), samples=96, adaptive=0.015, volume_bounces=0, diffuse_bounces=6, exposure=0.0)
print("Device:", BACKEND, flush=True)
lookdev.setup_compositor(sc)
pf_fail = []
for i, s in enumerate(SHOTS, start=1):
    if s is None:
        continue
    apply_shot(s)
    print(f"--- shot {i} {s['name']}")
    r = preflight.run_preflight(sc, mode=s["mode"], subjects=s["subjects"], check_mep=s["mep"], strict=False)
    if r:
        pf_fail.append((s["name"], r))
errs = mep.check()

if PREVIEW:
    import numpy as np
    i = _argv.index("--preview")
    outd = _argv[i + 2]
    res = int(_argv[i + 3]) if len(_argv) > i + 3 else 960
    spp = int(_argv[i + 4]) if len(_argv) > i + 4 else 24
    sc.render.resolution_x, sc.render.resolution_y = res, res * 9 // 16
    sc.cycles.samples = spp
    os.makedirs(outd, exist_ok=True)
    for fr in [f for f in WANT if f != 8] + ([4] if 8 in WANT and 4 not in WANT else []):
        s = SHOTS[fr - 1]
        apply_shot(s)
        outp = os.path.join(outd, f"h{fr}_{s['name']}.png")
        sc.render.filepath = outp
        bpy.ops.render.render(write_still=True)
        light_check.audit_frame(outp, mode=s["mode"], label=s["name"])
        im = bpy.data.images.load(outp)
        wv, hv = im.size
        px = np.array(im.pixels[:], dtype=np.float32).reshape(hv, wv, 4)
        for k, (cx, cy) in enumerate(s["crops"]):
            cw, ch = wv // 3, hv // 3
            x0 = int(min(max(cx * wv - cw / 2, 0), wv - cw))
            y0 = int(min(max((1 - cy) * hv - ch / 2, 0), hv - ch))
            crop = bpy.data.images.new(f"crop{fr}{k}", cw, ch)
            crop.pixels.foreach_set(px[y0:y0 + ch, x0:x0 + cw].ravel())
            crop.filepath_raw = os.path.join(outd, f"h{fr}_{s['name']}_crop{k}.png")
            crop.file_format = "PNG"
            crop.save()
        if s["name"] == "same_space":
            label_same_space(outp)
        if fr == 4 and 8 in WANT:                       # one room's unit stops: only that room turns grey
            from bpy_extras.object_utils import world_to_camera_view
            room = [o for o in bpy.data.objects if o.name.startswith("SX_F1_R1_")]
            pts = [o.matrix_world @ Vector(v) for o in room if o.type == "MESH" for v in o.bound_box]
            pts.append(Vector((900.0 + 4.2, 0.0, 3.6)))
            pts.append(Vector((900.0 + 8.4, 0.0, 3.6 + 2.8)))
            uv = [world_to_camera_view(sc, s["cam"], p) for p in pts]
            u0, u1 = max(0.0, min(p.x for p in uv)), min(1.0, max(p.x for p in uv))
            v0, v1 = max(0.0, min(p.y for p in uv)), min(1.0, max(p.y for p in uv))
            g = px.copy()
            ys, ye, xs_, xe = int(v0 * hv), int(v1 * hv), int(u0 * wv), int(u1 * wv)
            reg = g[ys:ye, xs_:xe, :3]
            lum = (0.2126 * reg[..., 0] + 0.7152 * reg[..., 1] + 0.0722 * reg[..., 2])[..., None]
            g[ys:ye, xs_:xe, :3] = lum * 0.82
            gi = bpy.data.images.new("grey_room", wv, hv)
            gi.pixels.foreach_set(g.ravel())
            gi.filepath_raw = os.path.join(outd, "h8_one_room_grey.png")
            gi.file_format = "PNG"
            gi.save()
print("MEP problems:", len(errs), "| preflight:", pf_fail, "| issues:", issues)
