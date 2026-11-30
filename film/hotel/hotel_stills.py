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
    "ivory":     std.pbr_mat("h_ivory", tex_id="Plaster001", folder=ACG, uv_scale=(0.55, 0.55), base_tint=(1.0, 0.97, 0.92),
                             target_albedo=0.70, sat_mult=0.45, rough_to=(0.70, 0.92), normal_strength=0.16, macro_var=0.04,
                             ao_dark=0.12),
    "ivory_ext": std.pbr_mat("h_ivory_ext", tex_id="beige_wall_001", uv_scale=(0.40, 0.40), base_tint=(1.0, 0.97, 0.92),
                             target_albedo=0.64, sat_mult=0.40, rough_to=(0.62, 0.88), normal_strength=0.26, ao_dark=0.14),
    "sandstone": std.pbr_mat("h_sandstone", tex_id="Travertine009", folder=ACG, uv_scale=(0.50, 0.50),
                             base_tint=(1.0, 0.86, 0.62), target_albedo=0.50, sat_mult=1.15, rough_to=(0.48, 0.80),
                             normal_strength=0.30, macro_var=0.07, ao_dark=0.16),
    "marble":    std.pbr_mat("h_marble", tex_id="marble_01", uv_scale=(0.55, 0.55), base_tint=(0.99, 0.97, 0.94),
                             target_albedo=0.70, sat_mult=0.45, rough_to=(0.14, 0.30), normal_strength=0.12, coat=0.20,
                             ao_dark=0.14),
    "teak":      std.pbr_mat("h_teak", tex_id="oak_veneer_01", uv_scale=(0.6, 0.6), base_tint=(1.0, 0.78, 0.55),
                             target_albedo=0.34, sat_mult=1.05, rough_to=(0.30, 0.50), normal_strength=0.22, coat=0.10,
                             ao_dark=0.18),
    "linen":     std.pbr_mat("h_linen", tex_id="rough_linen", uv_scale=(1.4, 1.4), base_tint=(0.97, 0.94, 0.88),
                             target_albedo=0.62, sat_mult=0.45, rough_to=(0.82, 0.96), normal_strength=0.3, sheen=0.6),
    "oatmeal":   std.pbr_mat("h_oatmeal", tex_id="wool_boucle", uv_scale=(1.2, 1.2), base_tint=(0.92, 0.86, 0.76),
                             target_albedo=0.52, sat_mult=0.6, rough_to=(0.85, 0.98), normal_strength=0.35, sheen=0.7),
    "terrazzo":  std.pbr_mat("h_terrazzo", tex_id="terrazzo_tiles", uv_scale=(0.65, 0.65), base_tint=(0.98, 0.95, 0.90),
                             target_albedo=0.58, sat_mult=0.40, rough_to=(0.24, 0.44), normal_strength=0.2, ao_dark=0.16),
    "pavers":    std.pbr_mat("h_pavers", tex_id="concrete_pavers_02", uv_scale=(0.55, 0.55), base_tint=(0.98, 0.94, 0.88),
                             target_albedo=0.44, sat_mult=0.6, rough_to=(0.55, 0.85), normal_strength=0.4, ao_dark=0.16),
    "road":      std.pbr_mat("h_road", tex_id="concrete_pavers_02", uv_scale=(0.25, 0.25), base_tint=(0.80, 0.80, 0.80),
                             target_albedo=0.20, sat_mult=0.2, rough_to=(0.70, 0.92), normal_strength=0.3, ao_dark=0.10),
    "lawn":      std.pbr_mat("h_lawn", tex_id="leafy_grass", folder=os.path.join(PH, "tex"), uv_scale=(0.25, 0.25),
                             base_tint=(0.72, 0.82, 0.58), target_albedo=0.16, rough_to=(0.75, 0.96), normal_strength=0.6),
    "brass":     std.metal_mat("h_brass", "#B08D57", rough=0.38, metallic=0.95, bump_str=0.02),
    "bronze":    std.metal_mat("h_bronze", "#3A3128", rough=0.34, metallic=0.85, bump_str=0.015),
    "rack":      std.metal_mat("h_rack_galv", "#9EA3A6", rough=0.42, metallic=0.9, bump_str=0.02),
    "marigold":  std._principled("h_marigold", (0.86, 0.42, 0.04), rough=0.55, noise=0.08),
    "terracotta": std._principled("h_terracotta", (0.50, 0.22, 0.12), rough=0.75, noise=0.08),
    "water":     std._principled("h_water", (0.02, 0.03, 0.03), rough=0.02, trans=0.0, coat=1.0, noise=0.0),
    "plenum":    std._principled("h_plenum", (0.025, 0.025, 0.027), rough=0.9, noise=0.0),
    "lamp":      emit_mat("h_lamp_opal", (1.0, 0.84, 0.62), 3.0),
    "sheer":     std._principled("h_sheer", (0.95, 0.92, 0.86), rough=0.7, trans=0.82, noise=0.03),
}


def cam(name, loc, target, lens=28.0, fstop=5.6, focus=None, shift_y=0.0):
    cd = bpy.data.cameras.new(name)
    o = bpy.data.objects.new(name, cd)
    C.objects.link(o)
    o.location = loc
    lookdev.aim_camera(o, target, lens_mm=lens, fstop=fstop,
                       focus_dist=(Vector(focus or target) - Vector(loc)).length, shift_y=shift_y, level=True)
    return o


def shot(name, camera, mode, exposure, world, ws, wr, sun=None, subjects=(), mep_check=False, crops=()):
    SHOTS.append(dict(name=name, cam=camera, mode=mode, exposure=exposure, world=world, ws=ws, wr=wr, sun=sun,
                      subjects=subjects, mep=mep_check, crops=crops))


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


# ====================================================================== 1  the hotel, morning, from across the road
def s_exterior(ox=0.0):
    c = coll("H1_Exterior")
    BX0, BX1, BY0, BY1 = ox, ox + 42.0, 0.0, 18.0
    POD, FL, NF = 6.0, 3.3, 8
    TOP = POD + FL * NF
    bays = [BX0 + 1.5 + k * 3.25 for k in range(12)]                  # 12 guest bays, 3.25 m
    # ground: road, kerbs, footpaths, the porte-cochere forecourt, a strip of lawn
    K.box(c, "Ext_Road", (ox - 60.0, -32.0, -0.20), (ox + 100.0, -18.0, -0.02), MAT["road"])
    K.box(c, "Ext_FarPath", (ox - 60.0, -38.0, -0.20), (ox + 100.0, -32.0, 0.10), MAT["pavers"])
    K.box(c, "Ext_NearPath", (ox - 60.0, -18.0, -0.20), (ox + 100.0, -14.0, 0.12), MAT["pavers"])
    K.box(c, "Ext_Forecourt", (ox - 60.0, -14.0, -0.20), (ox + 100.0, 0.0, 0.02), MAT["terrazzo"])
    for k, x in enumerate((ox - 8.0, ox + 50.0)):
        K.box(c, f"Ext_Lawn{k}", (x - 6.0, -12.5, 0.0), (x + 6.0, -1.0, 0.06), MAT["lawn"])
    for k, x in enumerate((ox - 12.0, ox - 2.0, ox + 46.0, ox + 55.0)):
        ph(c, "tree_small_02", f"Ext_Tree{k}", (x, -16.0, 0.12), 47.0 * k, 2.3)
    # podium: sandstone piers + full-height lobby glass (sliders) behind a 1.2 m recess
    K.box(c, "Pod_Slab", (BX0, BY0, POD - 0.35), (BX1, BY1, POD), MAT["sandstone"], 0.01)
    K.box(c, "Pod_Back", (BX0, BY0 + 2.0, 0.0), (BX1, BY1, POD - 0.35), MAT["ivory"])
    for k in range(7):
        x = BX0 + k * 7.0
        K.box(c, f"Pod_Pier{k}", (x, BY0, 0.0), (x + 0.6, BY0 + 1.2, POD - 0.35), MAT["sandstone"], 0.01)
        if k < 6:
            K.slider(c, f"Pod_Glass{k}", x + 0.6, x + 7.0, 0.0, POD - 0.6, BY0 + 1.1, panels=4, portal=False)
    # lobby interior seen through the glass: warm ivory, brass pendants, a stone jaali screen
    K.box(c, "Lobby_Floor", (BX0, BY0 + 1.1, -0.02), (BX1, BY0 + 12.0, 0.0), MAT["marble"])
    K.box(c, "Lobby_BackWall", (BX0, BY0 + 11.8, 0.0), (BX1, BY0 + 12.0, POD - 0.35), MAT["sandstone"])
    for k in range(14):                                       # the jaali: a lattice of stone fins in the back wall
        x = BX0 + 12.0 + k * 1.3
        K.box(c, f"Lobby_Jaali{k}", (x, BY0 + 11.6, 0.4), (x + 0.12, BY0 + 11.8, 4.8), MAT["sandstone"], 0.005)
    for k in range(6):
        x = BX0 + 5.0 + k * 6.5
        K.cyl(c, f"Lobby_PendRod{k}", 0.006, (x, BY0 + 6.0, POD - 0.35), (x, BY0 + 6.0, 4.2), MAT["brass"], 12)
        sphere(c, f"Lobby_Pend{k}", 0.32, (x, BY0 + 6.0, 3.9), MAT["lamp"], 24)
        bb_light(c, f"Lobby_PendL{k}", "POINT", (x, BY0 + 6.0, 3.9), 120.0, 2700.0, size=0.3)
    # porte-cochere: cantilevered sandstone canopy on two piers, downlights, the brass urli of marigolds
    PX0, PX1 = ox + 14.0, ox + 28.0
    K.slab_edge(c, "Porte_Canopy", PX0, PX1, -9.0, 0.0, 4.9, t=0.45, mat=MAT["sandstone"],
                lights=[PX0 + 2.0 + k * 2.5 for k in range(5)])
    for k, x in enumerate((PX0 + 0.6, PX1 - 1.2)):
        K.box(c, f"Porte_Pier{k}", (x, -8.4, 0.0), (x + 0.6, -7.8, 4.45), MAT["sandstone"], 0.01)
    ux, uy = ox + 21.0, -4.2
    K.cyl(c, "Urli_Plinth", 1.05, (ux, uy, 0.02), (ux, uy, 0.45), MAT["sandstone"], 64)
    std.torus("Urli_Rim", 0.92, 0.045, (ux, uy, 0.70), mat=MAT["brass"])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.95, location=(ux, uy, 0.72), segments=48, ring_count=24)
    bowl = bpy.context.active_object
    bowl.name = "Urli_Bowl"
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in bowl.data.vertices:
        if v.co.z > 0.0:
            v.select = True
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    bowl.scale = (1.0, 1.0, 0.32)
    bowl.data.materials.append(MAT["brass"])
    for p in bowl.data.polygons:
        p.use_smooth = True
    for cc in list(bowl.users_collection):
        cc.objects.unlink(bowl)
    c.objects.link(bowl)
    K.cyl(c, "Urli_Water", 0.90, (ux, uy, 0.66), (ux, uy, 0.68), MAT["water"], 64)
    import random
    rnd = random.Random(11)
    for k in range(38):
        a, r = rnd.uniform(0, 2 * math.pi), 0.82 * math.sqrt(rnd.random())
        sphere(c, f"Urli_Marigold{k}", rnd.uniform(0.045, 0.06), (ux + r * math.cos(a), uy + r * math.sin(a), 0.69),
               MAT["marigold"], 10)
    for k, x in enumerate((PX0 - 1.4, PX1 + 0.6)):              # terracotta planters at the entrance
        K.cyl(c, f"Porte_Planter{k}", 0.42, (x, -1.2, 0.02), (x, -1.2, 0.80), MAT["terracotta"], 32)
        ph(c, "potted_plant_02", f"Porte_Plant{k}", (x, -1.2, 0.80), 30.0 * k, 1.5)
    # guest floors: ivory wall with a window per bay, sandstone piers between bays, slab bands, sheer curtains
    for f in range(NF):
        z0 = POD + f * FL
        K.box(c, f"Fl{f}_Band", (BX0 - 0.15, BY0 - 0.25, z0), (BX1 + 0.15, BY0 + 0.3, z0 + 0.35), MAT["sandstone"], 0.006)
        ops = [(x + 0.35, x + 2.90, z0 + 0.65, z0 + 3.0) for x in bays]
        K.wall(c, f"Fl{f}_Wall", BX0, BX1, z0 + 0.35, z0 + FL, BY0 + 0.3, 0.25, MAT["ivory_ext"], ops)
        K.box(c, f"Fl{f}_Room", (BX0, BY0 + 0.55, z0 + 0.35), (BX1, BY0 + 5.0, z0 + 0.36), MAT["teak"])
        K.box(c, f"Fl{f}_RoomBack", (BX0, BY0 + 5.0, z0 + 0.35), (BX1, BY0 + 5.2, z0 + FL), MAT["ivory"])
        K.box(c, f"Fl{f}_RoomCeil", (BX0, BY0 + 0.55, z0 + FL - 0.05), (BX1, BY0 + 5.2, z0 + FL), MAT["ivory"])
        for k, x in enumerate(bays):
            K.window(c, f"Fl{f}_Win{k}", x + 0.35, x + 2.90, z0 + 0.65, z0 + 3.0, BY0 + 0.3, t=0.25, panes=2,
                     sill=False, portal=False)
            op = (0.25 + 0.35 * ((f * 7 + k * 3) % 5) / 4)                # sheer curtains, each room drawn differently
            K.box(c, f"Fl{f}_Sheer{k}", (x + 0.40, BY0 + 0.75, z0 + 0.66), (x + 0.40 + 2.45 * op, BY0 + 0.79, z0 + 3.0),
                  MAT["sheer"])
        for k in range(13):
            x = BX0 + 1.18 + k * 3.25
            K.box(c, f"Fl{f}_Pier{k}", (x, BY0 - 0.45, z0 + 0.35), (x + 0.5, BY0 + 0.3, z0 + FL), MAT["sandstone"], 0.006)
    # roof: parapet, and the plant court's louvred screen set back (AVITORs live behind it)
    K.box(c, "Roof_Parapet", (BX0 - 0.15, BY0 - 0.25, TOP), (BX1 + 0.15, BY0 + 0.3, TOP + 1.2), MAT["sandstone"], 0.006)
    K.box(c, "Roof_Slab", (BX0, BY0, TOP - 0.3), (BX1, BY1, TOP), MAT["ivory_ext"])
    K.fins(c, "Roof_Screen", BX0 + 8.0, BX1 - 8.0, BY0 + 4.0, TOP, TOP + 3.0, pitch=0.16, depth=0.12, thick=0.05)
    K.box(c, "Roof_ScreenCap", (BX0 + 8.0, BY0 + 3.9, TOP + 3.0), (BX1 - 8.0, BY0 + 4.3, TOP + 3.15), MAT["sandstone"], 0.004)
    for side, x0_, x1_ in (("W", BX0, BX0 + 0.25), ("E", BX1 - 0.25, BX1)):
        K.box(c, f"Side{side}", (x0_, BY0 + 0.3, 0.0), (x1_, BY1, TOP), MAT["sandstone"], 0.006)
    K.box(c, "Back", (BX0, BY1 - 0.25, 0.0), (BX1, BY1, TOP), MAT["ivory_ext"])
    city(c, ox - 220.0, ox + 260.0, 150.0, 260.0, seed=5, hmin=12.0, hmax=40.0)
    for k, x in enumerate((ox - 22.0, ox - 16.0, ox + 60.0, ox + 66.0)):
        ph(c, "tree_small_02", f"Ext_SideTree{k}", (x, 4.0 + 3.0 * (k % 2), 0.0), 80.0 * k, 3.2)
    K.box(c, "Ext_CompoundL", (ox - 30.0, -1.0, 0.0), (ox - 0.4, -0.7, 2.2), MAT["sandstone"], 0.004)
    K.box(c, "Ext_CompoundR", (BX1 + 0.4, -1.0, 0.0), (ox + 72.0, -0.7, 2.2), MAT["sandstone"], 0.004)
    cam_o = cam("Cam_1_exterior", (ox + 21.0, -46.0, 1.65), (ox + 21.0, 0.0, 1.65), lens=24.0, fstop=8.0,
                focus=(ox + 21.0, 0.0, 10.0), shift_y=0.215)
    shot("exterior_morning", cam_o, "exterior", -0.65, "morning", 0.70, 205.0,
         sun=dict(elev=20.0, az=-100.0, energy=5.0, temp=4500.0), subjects=("Urli_Plinth",),
         crops=((0.50, 0.18), (0.50, 0.60)))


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
    shot("roof_plant", cam_o, "exterior", -0.75, "morning", 0.75, 160.0,
         sun=dict(elev=30.0, az=55.0, energy=4.6, temp=5000.0), subjects=tuple(f"AVITOR_{i + 1}" for i in range(N)),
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
    K.box(c, "GR_BedWall", (bx, 1.2, 0.0), (bx + 0.06, 4.6, H), MAT["sandstone"], 0.004)
    K.box(c, "GR_Headboard", (bx + 0.06, 1.95, 0.25), (bx + 0.12, 3.85, 1.35), MAT["teak"], 0.006)
    K.box(c, "GR_BedBase", (bx + 0.12, 2.0, 0.0), (bx + 2.22, 3.8, 0.36), MAT["teak"], 0.01)
    std.rbox("GR_Mattress", (2.06, 1.76, 0.24), (bx + 1.17, 2.9, 0.48), mat=MAT["linen"], bev=0.05, coll=c)
    std.rbox("GR_Throw", (0.55, 1.80, 0.03), (bx + 1.75, 2.9, 0.615), mat=MAT["oatmeal"], bev=0.012, coll=c)
    for k, y in enumerate((2.38, 3.42)):
        std.rbox(f"GR_Pillow{k}", (0.32, 0.62, 0.16), (bx + 0.36, y, 0.70), mat=MAT["linen"], bev=0.06, coll=c)
    std.rbox("GR_Bolster", (0.26, 1.2, 0.20), (bx + 0.58, 2.9, 0.70), mat=MAT["marigold"], bev=0.09, coll=c)
    for k, y in enumerate((1.45, 4.35)):                                       # teak nightstands + opal lamps
        K.box(c, f"GR_Night{k}", (bx + 0.06, y - 0.25, 0.0), (bx + 0.52, y + 0.25, 0.50), MAT["teak"], 0.006)
        K.cyl(c, f"GR_LampStem{k}", 0.010, (bx + 0.29, y, 0.50), (bx + 0.29, y, 0.78), MAT["brass"], 16)
        sphere(c, f"GR_LampGlobe{k}", 0.10, (bx + 0.29, y, 0.86), MAT["lamp"], 24)
        bb_light(c, f"GR_LampL{k}", "POINT", (bx + 0.29, y, 0.86), 10.0, 2700.0, size=0.09)
    # writing desk under the right wall, armchair at the window, a framed art piece
    K.box(c, "GR_Desk", (ox + W - 0.62, 1.2, 0.74), (ox + W - 0.02, 2.9, 0.78), MAT["teak"], 0.004)
    for k, y in enumerate((1.22, 2.84)):
        K.box(c, f"GR_DeskLeg{k}", (ox + W - 0.60, y, 0.0), (ox + W - 0.04, y + 0.04, 0.74), MAT["brass"], 0.002)
    ph(c, "modern_arm_chair_01", "GR_Armchair", (ox + W - 1.0, D - 1.0, 0.0), 215.0, 1.0)
    ph(c, "brass_vase_03", "GR_Vase", (ox + W - 0.3, 1.5, 0.78), 10.0, 0.8)
    ph(c, "potted_plant_01", "GR_Plant", (ox + 0.45, D - 0.45, 0.0), 30.0, 1.15)
    K.box(c, "GR_ArtFrame", (ox + W - 0.035, 3.3, 1.2), (ox + W, 4.9, 2.2), MAT["bronze"], 0.003)
    std.image_plane("GR_Art", os.path.join(ART, "gallery_art_02.png"), 1.50, 0.90, (ox + W - 0.037, 4.1, 1.7),
                    rot=(math.pi / 2, 0, math.pi / 2))
    K.box(c, "GR_Rug", (ox + 1.4, 1.6, 0.0), (ox + 3.4, 4.2, 0.012), MAT["oatmeal"], 0.004)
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
        lookdev.add_recessed_downlight(f"GR_DL{k}", (ox + x, y, H), "downlight_36deg.ies", power=70.0, temp_k=2850.0, coll=c)
    cam_o = cam("Cam_3_room", (ox + 4.05, 0.30, 1.40), (ox + 0.9, D - 0.8, 1.40), lens=24.0, fstop=5.0,
                focus=(ox + 1.4, 3.0, 1.0), shift_y=0.06)
    shot("guest_room", cam_o, "interior", 0.55, "morning", 0.95, 140.0,
         sun=dict(elev=48.0, az=20.0, energy=4.5, temp=5200.0), subjects=("GR_Headboard",),
         crops=((0.55, 0.85), (0.30, 0.45)))


# ====================================================================== 4  the hotel cut open: transparent walls, water to every room
def xray_mat(name, tint=(0.96, 0.93, 0.86), edge=0.55, amount=0.42, floor=0.05):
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
    ghost_ceil = xray_mat("h_xray_ceil", tint=(0.96, 0.94, 0.90), edge=0.9, amount=0.10, floor=0.02)
    # podium (solid, below frame) and the cut slabs (solid sandstone poche reads as a section)
    K.box(c, "SX_Podium", (ox - 0.4, 0.0, -4.5), (XS + 0.8, 8.4, -SLAB), MAT["sandstone"], 0.01)
    K.box(c, "SX_Ground", (ox - 60.0, -40.0, -4.6), (XS + 60.0, 60.0, -4.5), MAT["pavers"])
    for f in range(NF + 1):
        z = f * FL
        K.box(c, f"SX_Slab{f}", (ox - 0.4, 0.0, z - SLAB), (XS + 0.8, 8.4, z), MAT["sandstone"], 0.01)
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
            std.rbox(f"SX_F{f}_R{r}_Bolster", (0.24, 1.1, 0.18), (x0 + 0.5, 2.2, z0 + 0.65), mat=MAT["marigold"], bev=0.08, coll=c)
            K.box(c, f"SX_F{f}_R{r}_Night", (x0 + 0.16, 0.8, z0), (x0 + 0.6, 1.25, z0 + 0.5), MAT["teak"], 0.006)
            sphere(c, f"SX_F{f}_R{r}_Lamp", 0.09, (x0 + 0.38, 1.02, z0 + 0.72), MAT["lamp"], 20)
            bb_light(c, f"SX_F{f}_R{r}_LampL", "POINT", (x0 + 0.38, 1.02, z0 + 0.72), 12.0, 2700.0, size=0.08)
            K.box(c, f"SX_F{f}_R{r}_Rug", (x0 + 1.0, 0.6, z0 + 0.012), (x0 + 3.2, 3.6, z0 + 0.022), MAT["oatmeal"], 0.004)
            K.box(c, f"SX_F{f}_R{r}_Desk", (x0 + 3.2, 0.5, z0 + 0.74), (x0 + 4.1, 1.3, z0 + 0.78), MAT["teak"], 0.004)
            # bathroom pod at the back right: glass shower, marble vanity, basin
            K.box(c, f"SX_F{f}_R{r}_BathWall", (x0 + 2.3, 4.2, z0), (x0 + RW, 4.28, zc), ghost_glass)
            K.box(c, f"SX_F{f}_R{r}_Vanity", (x0 + 2.4, 5.35, z0), (x0 + 3.3, 5.95, z0 + 0.86), MAT["marble"], 0.006)
            K.cyl(c, f"SX_F{f}_R{r}_Basin", 0.2, (x0 + 2.85, 5.65, z0 + 0.86), (x0 + 2.85, 5.65, z0 + 1.0), MAT["marble"], 32)
            K.box(c, f"SX_F{f}_R{r}_ShowerTray", (x0 + 3.35, 4.3, z0), (x0 + RW - 0.05, 5.95, z0 + 0.04), M["stone"], 0.004)
            lookdev.add_recessed_downlight(f"SX_F{f}_R{r}_DL", (x0 + 2.0, 1.4, zc), "downlight_55deg.ies", power=60.0,
                                           temp_k=2850.0, coll=c)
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
    shot("hotel_section", cam_o, "exterior", -0.95, "morning", 0.70, 200.0,
         sun=dict(elev=38.0, az=-140.0, energy=4.0, temp=5000.0), subjects=(),
         crops=((0.35, 0.5), (0.85, 0.5)))
    cam_c = cam("Cam_4b_section_close", (ox + 6.2, -4.2, 5.55), (ox + 6.2, 4.0, 5.55), lens=28.0, fstop=5.6,
                focus=(ox + 6.2, 3.4, 5.6), shift_y=0.06)
    shot("section_closeup", cam_c, "exterior", -0.75, "morning", 0.70, 200.0,
         sun=dict(elev=38.0, az=-140.0, energy=4.0, temp=5000.0), subjects=(), crops=((0.5, 0.75), (0.5, 0.4)))


# ====================================================================== build
mep.reset()
mep.setup_aovs(bpy.context.view_layer)
_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in _argv
WANT = [int(x) for x in _argv[_argv.index("--preview") + 1].split(",")] if PREVIEW else [1, 2, 3]
BUILDERS = {1: s_exterior, 2: s_roof, 3: s_room, 4: s_section}
# shot numbers: 1 exterior, 2 roof, 3 room, 4 section (wide), 5 section close-up (built together with 4)
for k in sorted(BUILDERS):
    want = k in WANT or (k == 4 and 5 in WANT)
    if want:
        print(f"BUILD {BUILDERS[k].__name__}", flush=True)
        BUILDERS[k]()
    else:
        SHOTS.append(None)
        if k == 4:
            SHOTS.append(None)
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
    su = s["sun"] or dict(elev=30.0, az=0.0, energy=0.0, temp=5000.0)
    sun_d.energy = su["energy"]
    sbb.inputs["Temperature"].default_value = su["temp"]
    el, az = math.radians(su["elev"]), math.radians(su["az"])
    src = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun_o.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    sc.view_settings.exposure = s["exposure"]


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
    for fr in WANT:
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
print("MEP problems:", len(errs), "| preflight:", pf_fail, "| issues:", issues)
