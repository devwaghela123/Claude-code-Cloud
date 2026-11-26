"""Keynote v2 concept frames built strictly through the ONE canonical pipeline:
- `assets/standard/_lib/std.py` (calibrated PBR, daylight-passing glass, asset loader)
- `assets/standard/arch_kit/archkit.py` (real-geometry modular building kit with UVs, portals & IES)
- `film/lib/lookdev.py` (Cycles AgX, Light Tree, OIDN, linear HDR compositor, physical air/water flow)
- `film/lib/preflight.py` (enforced pre-render gate: coplanar, enclosure, unobstructed sightline, Rule 7b, mep.check)
- `film/tools/light_check.py` (enforced post-render frame audit with dark-stage exception)

Usage:
  blender -b --python film/keynote_v2/concepts.py -- <frame> <out.png> [spp] [width]
  or via bpy venv:
  python film/keynote_v2/concepts.py <frame> <out.png> [spp] [width]

Frames: home_dusk, home_night, court, living, bedroom, bathroom, hero, regular
(Note: `lineup` was retired per Rule 7b / Dev 25 Nov — AVITOR is shown only as the 1:1 `avitor_5tr_closed` body.)
"""
import math
import os
import sys

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for _p in (
    os.path.join(REPO, "assets", "standard", "_lib"),
    os.path.join(REPO, "assets", "standard", "arch_kit"),
    os.path.join(REPO, "film", "lib"),
    os.path.join(REPO, "film", "tools"),
    os.path.dirname(os.path.abspath(__file__)),
):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import archkit as K     # noqa: E402
import home_v2          # noqa: E402
import light_check      # noqa: E402
import lookdev          # noqa: E402
import preflight        # noqa: E402
import std              # noqa: E402

PH = os.path.join(REPO, "assets", "library", "polyhaven")
A = os.path.join(REPO, "assets", "standard")

# Parse CLI args cleanly whether invoked via `blender -b --python ... -- <args>` or `python ... <args>`
_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
FRAME = _argv[0]
OUT = _argv[1]
SPP = int(_argv[2]) if len(_argv) > 2 else 64
RES = int(_argv[3]) if len(_argv) > 3 else 1280

sc = std.reset()
C = sc.collection


def _hdri(name, strength, rot_deg=0.0, tint=(1.0, 1.0, 1.0)):
    lookdev.setup_hdri_world(sc, os.path.join(PH, "hdri", f"{name}_2k.hdr"),
                             strength=strength, rot_z_deg=rot_deg, tint=tint)


def _cam(loc, target, lens=35.0, fstop=4.5, focus=None, shift_y=0.0, level=True):
    cd = bpy.data.cameras.new("Cam")
    o = bpy.data.objects.new("Cam", cd)
    C.objects.link(o)
    o.location = loc
    sc.camera = o
    fdist = (Vector(focus or target) - Vector(loc)).length
    lookdev.aim_camera(o, target, lens_mm=lens, fstop=fstop, focus_dist=fdist, shift_y=shift_y, level=level)
    return o


def ground_v2(night):
    grass = std.pbr_mat("lawn", tex_id="leafy_grass", folder=os.path.join(PH, "tex"), uv_scale=(0.25, 0.25),
                        base_tint=(0.72, 0.82, 0.58), target_albedo=0.16, rough_to=(0.75, 0.96), normal_strength=0.65)
    K.box(C, "Lawn", (-45.0, -55.0, -0.10), (45.0, 35.0, 0.0), grass)
    M = K.mats()
    for i in range(9):
        K.box(C, f"Step_Slab{i}", (4.15, -3.2 - i * 1.0, 0.0), (5.45, -2.6 - i * 1.0, 0.04), M["stone"], 0.004)
    bm = K.brick_module(C)
    bm.hide_render = True
    bm.hide_viewport = True
    K.brick_wall(C, "Compound_L", -14.4, -1.0, 0.0, 0.68, -13.0, module=bm)
    K.brick_wall(C, "Compound_R", 7.0, 14.2, 0.0, 0.68, -13.0, module=bm)
    K.coping(C, "Compound_L_cap", -14.4, -1.0, -13.0, -12.89, 0.68)
    K.coping(C, "Compound_R_cap", 7.0, 14.2, -13.0, -12.89, 0.68)
    # Place real Poly Haven trees if cached, else standard library tree_pack
    if not home_v2._try_place_polyhaven(C, "tree_small_02", "GardenTree_L", (-9.5, -2.8, 0.0), 30.0, 2.2, ground_z=0.0):
        try:
            home_v2.place(home_v2.load("tree_pack", "STD_tree_pack__tropical_gulmohar_plumeria_cluster"), "Cluster", (-10.5, -3.0, 0), 0.4, C)
        except Exception:
            pass
    home_v2._try_place_polyhaven(C, "tree_small_02", "GardenTree_R", (11.2, 2.2, 0.0), 140.0, 1.9, ground_z=0.0)
    home_v2._try_place_polyhaven(C, "shrub_01", "GardenShrub_R", (10.5, -0.8, 0.0), 25.0, 1.6, ground_z=0.0)


def f_home2(night):
    home_v2.build(night=night)
    ground_v2(night)
    if night:
        _hdri("dikhololo_night", 0.35, 120.0)
        exp = 0.65
    else:
        _hdri("evening_road_01_puresky", 0.42, 200.0, tint=(0.74, 0.86, 1.15))
        exp = 0.15
    _cam((0.8, -24.5, 1.65), (1.4, 0.0, 2.2), lens=32.0, fstop=5.6, focus=(0, -1.6, 3.0), shift_y=0.14)
    return dict(mode="exterior", exposure=exp, subjects=(), check_mep=True)


def f_court():
    """Dedicated AVITOR court seen through the wide-open louvred gate (zero bars blocking AVITOR)."""
    home_v2.build(night=False)
    ground_v2(False)
    _hdri("evening_road_01_puresky", 0.62, 210.0, tint=(0.74, 0.86, 1.14))
    _cam((8.45, -3.45, 1.38), (8.20, 2.15, 1.28), lens=28.0, fstop=4.5, focus=(8.15, 1.65, 0.95), shift_y=0.02)
    return dict(mode="exterior", exposure=0.25, subjects=("AVITOR_5TR",), check_mep=True)


def f_living():
    home_v2.build(night=False)
    ground_v2(False)
    # Subtle physical Coanda cool-air mist emerging from Cassette_L0
    lookdev.add_coanda_airflow(C, "Living_CoolAir", (-1.30, 3.60, 2.76), (2.4, 2.4, 0.72), density=0.10)
    _hdri("evening_road_01_puresky", 0.90, 180.0, tint=(0.76, 0.88, 1.12))
    _cam((2.35, 1.10, 1.32), (-1.20, 4.80, 1.48), lens=24.0, fstop=4.5, focus=(-1.30, 4.60, 1.05), shift_y=0.06)
    return dict(mode="interior", exposure=0.45, subjects=("Sofa",), check_mep=False)


def f_bedroom():
    home_v2.build(night=True)
    ground_v2(True)
    _hdri("dikhololo_night", 0.45, 120.0)
    _cam((1.75, -0.95, 5.10), (-1.25, 2.05, 5.10), lens=24.0, fstop=4.5, focus=(-1.10, 1.75, 4.45), shift_y=0.02)
    return dict(mode="interior", exposure=0.50, subjects=(), check_mep=False)


def f_bathroom():
    home_v2.bathroom(C)
    _hdri("evening_road_01_puresky", 0.75, 118.0, tint=(0.74, 0.88, 1.14))
    _cam((31.45, 0.25, 1.38), (31.95, 2.95, 1.38), lens=24.0, fstop=4.0, focus=(31.75, 2.75, 1.30), shift_y=0.05)
    return dict(mode="interior", exposure=0.25, subjects=("Bath_Shower_Stream",), check_mep=False)


def f_hero():
    """Obsidian studio reveal of exact 1:1 STD_avitor__5tr_closed (Rule 7b) — dark-stage audit mode."""
    floor = std.pbr_mat("stage_floor", tex_id="marble_01", folder=os.path.join(PH, "tex"), uv_scale=(0.35, 0.35),
                        base_tint=(0.06, 0.065, 0.072), target_albedo=0.05, rough_to=(0.14, 0.30), coat=0.22, ao_dark=0.30)
    K.box(C, "Stage_Floor", (-10, -10, -0.05), (10, 10, 0.0), floor)
    K.box(C, "Stage_Plinth", (-0.72, -0.44, 0.0), (0.72, 0.44, 0.065), K.mats()["concrete"], 0.005)
    av = home_v2.load("avitor", "STD_avitor__5tr_closed")
    home_v2.place(av, "AVITOR_Hero", (0.0, 0.0, 0.065), math.radians(-22.0), C)

    def softbox(name, loc, tgt, sx, sy, energy, col):
        L = bpy.data.lights.new(name, "AREA")
        L.shape = "RECTANGLE"
        L.size = sx
        L.size_y = sy
        L.energy = energy
        L.color = col
        L.spread = math.radians(65)
        o = bpy.data.objects.new(name, L)
        o.location = loc
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False
        C.objects.link(o)

    softbox("Key", (0.35, -1.25, 3.25), (0, 0, 0.78), 2.2, 1.4, 135.0, (1.0, 0.985, 0.965))
    softbox("Fill", (2.45, -2.55, 1.45), (0, 0, 0.78), 1.5, 1.8, 52.0, (0.98, 0.96, 0.93))
    softbox("Rim_Cool", (-2.35, 0.55, 1.35), (-0.2, 0, 0.72), 0.65, 1.85, 110.0, (0.56, 0.84, 1.0))
    softbox("Rim_Warm", (2.20, 0.85, 1.28), (0.2, 0, 0.76), 0.55, 1.75, 105.0, (1.0, 0.70, 0.42))
    w = bpy.data.worlds.new("Stage_World")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.014, 0.018, 1.0)
    _cam((-1.38, -4.35, 1.08), (-0.02, 0.0, 0.76), lens=46.0, fstop=5.6, focus=(0, 0, 0.76), shift_y=0.01, level=False)
    return dict(mode="stage", exposure=-0.08, subjects=("AVITOR_Hero",), check_mep=False)


def f_regular():
    """Regular-way apartment facade built from canonical archkit."""
    M = K.mats()
    for fl in range(3):
        z0 = fl * 3.2
        opens = [(-3.3, -1.5, z0 + 0.9, z0 + 2.5), (1.0, 1.7, z0 + 1.5, z0 + 2.4), (3.0, 4.8, z0 + 0.9, z0 + 2.5)]
        K.wall(C, f"Tower_{fl}", -6.0, 6.0, z0, z0 + 3.2, 0.0, 0.23, M["plaster_warm"], opens)
        K.box(C, f"Band_{fl}", (-6.0, -0.06, z0 + 3.05), (6.0, 0.0, z0 + 3.2), M["stone"], 0.003)
        for k, (a0, a1, zb, zt) in enumerate(opens):
            K.window(C, f"W{fl}_{k}", a0, a1, zb, zt, 0.0, panes=1 if a1 - a0 < 1 else 2, portal=False)
            lookdev.add_recessed_downlight(f"Room{fl}_{k}", ((a0 + a1) / 2, 1.4, zt - 0.1), "downlight_55deg.ies", power=45.0, temp_k=2850.0, coll=C)
            K.box(C, f"RoomBack{fl}{k}", (a0 - 0.6, 2.6, z0), (a1 + 0.6, 2.7, z0 + 3.1), M["plaster_int"])
    try:
        gy = home_v2.load("geyser", "STD_geyser__vertical_25L")
        home_v2.place(gy, "Geyser", (1.35, 2.58, 3.2 + 1.65), math.pi, C)
        sp = home_v2.load("split_outdoor", "STD_split_outdoor__1p5tr")
        for fl in range(3):
            home_v2.place(sp, f"Split{fl}", (-2.4, -0.42, fl * 3.2 + 0.22), 0.0, C)
    except Exception:
        pass
    pave = std.pbr_mat("ground", tex_id="concrete_pavers_02", folder=os.path.join(PH, "tex"), uv_scale=(0.5, 0.5),
                       target_albedo=0.32, rough_to=(0.35, 0.72))
    K.box(C, "Ground", (-20, -28, -0.05), (20, 12, 0.0), pave)
    _hdri("evening_road_01_puresky", 0.45, 190.0, tint=(0.76, 0.88, 1.12))
    _cam((2.6, -7.2, 1.7), (-0.4, 0.0, 4.6), lens=32.0, fstop=5.6, focus=(-2.4, -0.4, 3.6), shift_y=0.30)
    return dict(mode="exterior", exposure=0.15, subjects=(), check_mep=False)


BUILDERS = {
    "home_dusk": lambda: f_home2(False),
    "home_night": lambda: f_home2(True),
    "court": f_court,
    "living": f_living,
    "bedroom": f_bedroom,
    "bathroom": f_bathroom,
    "hero": f_hero,
    "regular": f_regular,
}

if FRAME not in BUILDERS:
    raise SystemExit(f"Unknown frame '{FRAME}'. Valid: {list(BUILDERS)}")

cfg = BUILDERS[FRAME]()
for e in home_v2.ISSUES:
    print("HOME_V2 ISSUE:", e)

lookdev.setup_cycles(sc, res=(RES, RES * 9 // 16), samples=SPP, adaptive=0.02,
                     volume_bounces=0, diffuse_bounces=6, exposure=cfg["exposure"])
lookdev.setup_compositor(sc)
preflight.run_preflight(sc, mode=cfg["mode"], subjects=cfg["subjects"], check_mep=cfg["check_mep"], strict=True)

os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
light_check.audit_frame(OUT, mode=cfg["mode"], label=f"concepts_{FRAME}")
print("WROTE", OUT)
