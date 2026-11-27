"""Eight new stills through the one canonical stack (std + archkit + lookdev + mep + preflight + light_check).
Built by Claude, 27 Nov 2026. None of them repeats the earlier eight (living, court, bathroom, studio reveal,
bungalow pool, bedroom, kitchen, cutaway): new rooms, new times of day, new viewpoints.

  1 study_sunrise    home study, low morning sun through timber fins, 1-way cassette, cool-air veil
  2 dining_night     dinner table under a linear pendant, garden wall uplit outside, 4-way cassette
  3 floor_section    stage: layered floor section (slab, insulation, PEX loop in screed, stone finish), hot pulse
  4 roof_court       rooftop terrace at sunrise: AVITOR in its own court, tank, four-pipe bundle into the core
  5 laundry_morning  utility room: washer fed from the AVITOR hot line, sink running hot water with steam
  6 media_night      media room, film on screen, cassette with cool-air veil, sconces
  7 foyer_dusk       double-height foyer, floating stair, tall window at dusk, globe pendants
  8 roof_plan        the same roof court straight from above (plan view): unit, tank, pipes, fan

One .blend, one camera per frame (markers), world / sun / exposure keyed per frame, so Modal renders all eight in
one run.  Local check:  python film/keynote_v2/stills_nm8.py --preview 3 out.png 480 12
Build for Modal:        SET_BLEND=/tmp/stills_nm8.blend SET_RES=1920x1080 python film/keynote_v2/stills_nm8.py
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

import archkit as K     # noqa: E402
import home_v2 as HV    # noqa: E402
import light_check      # noqa: E402
import lookdev          # noqa: E402
import mep              # noqa: E402
import preflight        # noqa: E402
import std              # noqa: E402
import style            # noqa: E402

REQUIRES = ["assets", "film/keynote_v2", "film/lib", "film/tools"]
PH = os.path.join(REPO, "assets", "library", "polyhaven")
HDRI = {"morning": "kloofendal_48d_partly_cloudy_puresky", "dusk": "evening_road_01_puresky", "night": "dikhololo_night"}

sc = std.reset()
C = sc.collection
K.reset_materials()
M = K.mats()
SHOTS = []          # dict per frame


def coll(name):
    c = bpy.data.collections.new(name)
    C.children.link(c)
    return c


def lib(asset, root):
    return HV.load(asset, root)


def put(c, asset, root, name, loc, rz_deg=0.0):
    return HV.place(lib(asset, root), name, loc, math.radians(rz_deg), c)


def ph(c, model, name, loc, rz=0.0, s=1.0):
    return HV._try_place_polyhaven(c, model, name, loc, rz, s, ground_z=loc[2])


def bb_light(c, name, kind, loc, energy, temp, size=0.1, size_y=None, target=None, spread=None, cam=False):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    if kind == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size
        ld.size_y = size_y if size_y is not None else size
        if spread:
            ld.spread = math.radians(spread)
    elif kind in ("POINT", "SPOT"):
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
    o.visible_camera = cam
    c.objects.link(o)
    return o


def emit_mat(name, rgb, strength):
    return std._principled(name, rgb, rough=0.5, emis=rgb, emis_s=strength, noise=0.0, unclamped=True)


def pbr(name, tex, scale, tint, albedo, rough, nstr=0.35, coat=0.0, sheen=0.0, folder=None):
    kw = dict(tex_id=tex, uv_scale=(scale, scale), base_tint=tint, target_albedo=albedo,
              rough_to=rough, normal_strength=nstr, coat=coat)
    if folder:
        kw["folder"] = folder
    if sheen:
        kw["sheen"] = sheen
    return std.pbr_mat(name, **kw)


MAT = {
    "oak":     pbr("nm8_oak_floor", "wood_planks", 0.8, (0.93, 0.85, 0.76), 0.28, (0.34, 0.55), 0.3, coat=0.12, folder=os.path.join(PH, "tex")),
    "marble":  pbr("nm8_marble", "marble_01", 0.45, (0.98, 0.96, 0.93), 0.62, (0.12, 0.30), 0.2, coat=0.20, folder=os.path.join(PH, "tex")),
    "paving":  pbr("nm8_roof_paving", "rectangular_paving", 0.6, (0.96, 0.92, 0.86), 0.42, (0.55, 0.85), 0.45, folder=os.path.join(PH, "tex")),
    "lawn":    pbr("nm8_lawn", "leafy_grass", 0.25, (0.72, 0.82, 0.58), 0.16, (0.75, 0.96), 0.6, folder=os.path.join(PH, "tex")),
    "screed":  pbr("nm8_screed", "concrete_wall_006", 1.2, (0.80, 0.78, 0.74), 0.46, (0.78, 0.95), 0.45, folder=os.path.join(PH, "tex")),
    "fabric":  std._principled("nm8_acoustic_fabric", (0.075, 0.08, 0.09), rough=0.92, noise=0.05),
    "linen":   std._principled("nm8_linen", (0.78, 0.74, 0.68), rough=0.9, noise=0.06),
    "towel_a": std._principled("nm8_towel_a", (0.72, 0.70, 0.66), rough=0.95, noise=0.08),
    "towel_b": std._principled("nm8_towel_b", (0.34, 0.45, 0.52), rough=0.95, noise=0.08),
    "ceramic": std._principled("nm8_ceramic", (0.80, 0.80, 0.78), rough=0.12, coat=0.4, noise=0.0),
    "brass":   std.metal_mat("nm8_brass", "#B08D57", rough=0.28),
    "black":   std.metal_mat("nm8_black_steel", "#1A1B1D", rough=0.38, metallic=0.85),
    "insul":   std._principled("nm8_insulation_board", (0.62, 0.68, 0.74), rough=0.85, noise=0.05),
    "slab":    pbr("nm8_rcc", "concrete_wall_006", 0.8, (0.70, 0.70, 0.70), 0.30, (0.7, 0.92), 0.5, folder=os.path.join(PH, "tex")),
    "walnut":  pbr("nm8_walnut", "wood_planks", 1.1, (0.62, 0.42, 0.30), 0.14, (0.28, 0.46), 0.3, coat=0.2, folder=os.path.join(PH, "tex")),
    "stage":   pbr("nm8_stage", "marble_01", 0.35, (0.06, 0.065, 0.072), 0.05, (0.14, 0.30), 0.2, coat=0.22, folder=os.path.join(PH, "tex")),
}


def room(c, name, x0, y0, W, D, H, floor_mat, wall_mat=None, back_open=(), front_open=(), t=0.2):
    """Enclosed four-wall room [x0, x0+W] x [y0, y0+D], floor top at 0, ceiling underside at H.
    back_open / front_open: openings (a0, a1, zb, zt) in the back (y0+D) / front (y0) walls."""
    wm = wall_mat or M["plaster_int"]
    K.box(c, f"{name}_Floor", (x0 - t, y0 - t, -0.12), (x0 + W + t, y0 + D + t, 0.0), floor_mat)
    K.box(c, f"{name}_Ceiling", (x0 - t, y0 - t, H), (x0 + W + t, y0 + D + t, H + 0.12), M["plaster_int"])
    # archkit.wall() never returns when a wall has no openings (it rotates its own bevel modifiers forever),
    # so a plain wall is a kit box
    for nm, yf, op in (("Back", y0 + D, back_open), ("Front", y0 - t, front_open)):
        if op:
            K.wall(c, f"{name}_{nm}", x0 - t, x0 + W + t, 0.0, H, yf, t, wm, op)
        else:
            K.box(c, f"{name}_{nm}", (x0 - t, yf, 0.0), (x0 + W + t, yf + t, H), wm, 0.004)
    K.box(c, f"{name}_WallL", (x0 - t, y0, 0.0), (x0, y0 + D, H), wm, 0.003)
    K.box(c, f"{name}_WallR", (x0 + W, y0, 0.0), (x0 + W + t, y0 + D, H), wm, 0.003)
    sk = M["timber"]
    K.box(c, f"{name}_SkirtL", (x0, y0, 0.0), (x0 + 0.012, y0 + D, 0.09), sk)
    K.box(c, f"{name}_SkirtR", (x0 + W - 0.012, y0, 0.0), (x0 + W, y0 + D, 0.09), sk)


def cam(name, loc, target, lens=28.0, fstop=4.5, focus=None, shift_y=0.0, shift_x=0.0, level=True):
    cd = bpy.data.cameras.new(name)
    o = bpy.data.objects.new(name, cd)
    C.objects.link(o)
    o.location = loc
    lookdev.aim_camera(o, target, lens_mm=lens, fstop=fstop,
                       focus_dist=(Vector(focus or target) - Vector(loc)).length, shift_y=shift_y, level=level)
    cd.shift_x = shift_x
    return o


def shot(name, camera, mode, exposure, world, world_strength=0.0, world_rot=0.0, sun=None, subjects=(), mep_check=False):
    SHOTS.append(dict(name=name, cam=camera, mode=mode, exposure=exposure, world=world, ws=world_strength,
                      wr=world_rot, sun=sun, subjects=subjects, mep=mep_check))


# ====================================================================== 1  study at sunrise
def s_study(ox=0.0):
    c = coll("S1_Study")
    W, D, H = 4.4, 4.0, 3.0
    win = (0.55, 3.05, 0.70, 2.65)
    room(c, "Study", ox, 0.0, W, D, H, MAT["oak"], back_open=[(ox + win[0], ox + win[1], win[2], win[3])])
    K.window(c, "Study_Win", ox + win[0], ox + win[1], win[2], win[3], D, t=0.2, panes=2, sill=True)
    # vertical teak fins outside the glass: the low sun draws stripes across the floor and the desk
    K.fins(c, "Study_Fins", ox + win[0] - 0.1, ox + win[1] + 0.1, D + 0.32, 0.0, H + 0.2, pitch=0.30, depth=0.10, thick=0.035)
    K.box(c, "Study_FinHead", (ox + win[0] - 0.2, D + 0.2, H + 0.2), (ox + win[1] + 0.2, D + 0.5, H + 0.3), M["alu"])
    K.box(c, "Study_Terrace", (ox - 2.0, D + 0.2, -0.15), (ox + W + 2.0, D + 8.0, -0.05), M["stone"])
    K.box(c, "Study_GardenWall", (ox - 2.0, D + 7.6, -0.05), (ox + W + 2.0, D + 7.9, 1.8), M["plaster_warm"], 0.004)
    ph(c, "potted_plant_04", "Study_OutPlant", (ox + 3.6, D + 1.4, -0.05), 20.0, 1.4)
    # timber library wall on the right, desk under the window, lamp, plant, art
    for i in range(3):
        put(c, "vignette_bookshelf", "STD_vignette_bookshelf__warm_indian_lived_in", f"Study_Shelf{i}",
            (ox + W - 0.50, 0.75 + i * 1.08, 0.0), 90.0)
    K.box(c, "Study_ShelfBack", (ox + W - 0.035, 0.18, 0.09), (ox + W - 0.012, 3.55, 2.2), M["timber"])
    put(c, "study_desk", "STD_study_desk__premium_busy", "Study_Desk", (ox + 1.80, D - 0.45, 0.0), 180.0)
    ph(c, "potted_plant_01", "Study_Plant", (ox + 0.40, D - 0.45, 0.0), 30.0, 1.25)
    ph(c, "hanging_picture_frame_02", "Study_Art", (ox + 0.012, 1.9, 1.15), -90.0, 1.4)
    ph(c, "book_encyclopedia_set_01", "Study_Books", (ox + 2.35, D - 0.40, 0.76), 180.0, 0.9)
    # 1-way slot cassette in the ceiling, its veil of cool air hugging the ceiling towards the desk
    put(c, "cassette_1way", "STD_cassette_1way", "Study_Cassette", (ox + 1.9, 1.75, H), 0.0)
    lookdev.add_coanda_airflow(c, "Study_CoolAir", (ox + 1.9, 2.35, H - 0.32), (1.5, 1.1, 0.55), density=0.09)
    lookdev.add_recessed_downlight("Study_DL0", (ox + 3.4, 1.2, H), "downlight_36deg.ies", power=18.0, temp_k=3000.0, coll=c)
    cam_o = cam("Cam_1_study", (ox + 0.55, 0.42, 1.38), (ox + 2.65, D, 1.25), lens=24.0, fstop=4.5,
                focus=(ox + 1.8, D - 0.5, 0.9), shift_y=0.06)
    shot("study_sunrise", cam_o, "interior", 0.70, "morning", 1.30, 160.0,
         sun=dict(elev=13.0, az=18.0, energy=6.5, temp=5000.0), subjects=("Study_Desk",))


# ====================================================================== 2  dining at night
def s_dining(ox=40.0):
    c = coll("S2_Dining")
    W, D, H = 6.2, 5.0, 3.1
    room(c, "Dine", ox, 0.0, W, D, H, MAT["marble"], back_open=[(ox + 0.9, ox + 5.3, 0.0, 2.8)])
    K.slider(c, "Dine_Slider", ox + 0.9, ox + 5.3, 0.0, 2.8, D, panels=4)
    # garden outside: deck, lawn, plastered boundary wall washed by three warm uplights
    K.box(c, "Dine_Deck", (ox - 1.0, D + 0.2, -0.12), (ox + W + 1.0, D + 2.2, 0.0), M["timber"])
    K.box(c, "Dine_Lawn", (ox - 6.0, D + 2.2, -0.12), (ox + W + 6.0, D + 9.0, -0.02), MAT["lawn"])
    K.box(c, "Dine_BoundaryWall", (ox - 6.0, D + 6.0, -0.02), (ox + W + 6.0, D + 6.3, 2.6), M["plaster_warm"], 0.004)
    for i, x in enumerate((0.6, 3.1, 5.6)):
        bb_light(c, f"Dine_Uplight{i}", "SPOT", (ox + x, D + 5.75, 0.05), 160.0, 2700.0, size=0.03,
                 target=(ox + x, D + 6.0, 2.6))
        ph(c, "fern_02", f"Dine_Fern{i}", (ox + x + 0.6, D + 5.6, -0.02), 40.0 * i, 1.5)
    ph(c, "potted_plant_02", "Dine_DeckPlant", (ox + 5.6, D + 0.9, 0.0), 10.0, 1.3)
    # walnut live-edge table under a slim linear pendant (a real practical, warm)
    put(c, "dining_set", "STD_dining_set__solid_walnut_live_edge", "Dine_Table", (ox + 3.1, 2.25, 0.0), 0.0)
    pz = 1.72
    K.box(c, "Dine_Pendant", (ox + 2.3, 2.20, pz), (ox + 3.9, 2.30, pz + 0.035), MAT["brass"], 0.003)
    K.box(c, "Dine_PendantDiffuser", (ox + 2.32, 2.215, pz - 0.006), (ox + 3.88, 2.285, pz), emit_mat("nm8_pendant_led", (1.0, 0.80, 0.55), 9.0))
    for x in (2.45, 3.75):
        K.cyl(c, f"Dine_PendantCable{x}", 0.0016, (ox + x, 2.25, pz + 0.035), (ox + x, 2.25, H), MAT["black"], 8)
    bb_light(c, "Dine_PendantLight", "AREA", (ox + 3.1, 2.25, pz - 0.01), 70.0, 2700.0, size=1.5, size_y=0.06,
             target=(ox + 3.1, 2.25, 0.0), spread=110)
    # left wall: fluted walnut; right wall: credenza and art
    for i in range(30):
        y = 0.35 + i * 0.145
        K.box(c, f"Dine_Flute{i}", (ox + 0.0, y, 0.10), (ox + 0.05, y + 0.09, H - 0.05), MAT["walnut"], 0.003)
    bb_light(c, "Dine_Cove", "AREA", (ox + 0.25, D / 2, H - 0.06), 26.0, 2700.0, size=0.06, size_y=4.4,
             target=(ox + 0.0, D / 2, 0.0), spread=80)
    put(c, "vignette_console_entry", "STD_vignette_console_entry__warm_indian_lived_in", "Dine_Credenza",
        (ox + W - 0.22, 1.6, 0.0), 90.0)
    put(c, "cassette_4way", "STD_cassette_4way", "Dine_Cassette", (ox + 3.1, 3.85, H), 0.0)
    lookdev.add_coanda_airflow(c, "Dine_CoolAir", (ox + 3.1, 3.85, H - 0.30), (2.4, 2.0, 0.55), density=0.08)
    for i, (x, y) in enumerate(((1.0, 0.9), (5.2, 0.9), (1.0, 3.7), (5.2, 3.7))):
        lookdev.add_recessed_downlight(f"Dine_DL{i}", (ox + x, y, H), "downlight_36deg.ies", power=55.0, temp_k=2800.0, coll=c)
    cam_o = cam("Cam_2_dining", (ox + 0.85, 0.40, 1.30), (ox + 3.7, D, 1.15), lens=26.0, fstop=4.0,
                focus=(ox + 3.1, 2.25, 0.9), shift_y=0.04)
    shot("dining_night", cam_o, "interior", 0.55, "night", 0.30, 120.0, subjects=("Dine_Table",))


# ====================================================================== 3  floor-heating section on a stage
def s_floor(ox=80.0):
    c = coll("S3_FloorSection")
    K.box(c, "FS_Stage", (ox - 12, -12, -0.05), (ox + 12, 12, 0.0), MAT["stage"])
    X0, X1, Y0, Y1 = ox, ox + 2.4, 0.0, 1.6
    zs, zi, zp, zsc, zf = 0.15, 0.19, 0.2015, 0.255, 0.275
    K.box(c, "FS_Slab", (X0, Y0, 0.0), (X1, Y1, zs), MAT["slab"], 0.004)
    K.box(c, "FS_Insulation", (X0 + 0.25, Y0, zs), (X1, Y1, zi), MAT["insul"], 0.002)
    # studded board: a grid of low bosses holds the pipe
    for i in range(int((X1 - X0 - 0.30) / 0.075)):
        for j in range(int((Y1 - Y0 - 0.05) / 0.075)):
            x, y = X0 + 0.30 + i * 0.075, Y0 + 0.04 + j * 0.075
            if x < X0 + 1.25:
                K.cyl(c, f"FS_Stud{i}_{j}", 0.011, (x, y, zi), (x, y, zi + 0.009), MAT["insul"], 10)
    K.box(c, "FS_Screed", (X0 + 1.25, Y0, zi), (X1, Y1, zsc), MAT["screed"], 0.003)
    K.box(c, "FS_Finish", (X0 + 1.85, Y0, zsc), (X1, Y1, zf), MAT["marble"], 0.002)
    K.box(c, "FS_EdgeStrip", (X1 - 0.012, Y0, zi), (X1, Y1, zf), std._principled("nm8_edge_foam", (0.18, 0.40, 0.70), rough=0.8), 0.001)
    # manifold: brass header at the left end, pipe leaves its flow port and comes back into its return port
    K.box(c, "FS_Manifold", (X0 + 0.05, Y0 + 0.12, zs), (X0 + 0.20, Y0 + 1.48, zs + 0.10), MAT["brass"], 0.004)
    for k, y in enumerate((0.30, 1.35)):
        K.cyl(c, f"FS_ManCap{k}", 0.022, (X0 + 0.20, Y0 + y, zp), (X0 + 0.235, Y0 + y, zp), MAT["brass"], 20)
    pf, pr = Vector((X0 + 0.235, Y0 + 1.35, zp)), Vector((X0 + 0.235, Y0 + 0.30, zp))
    mep.port("FS_flow", pf, (1, 0, 0))
    mep.port("FS_return", pr, (1, 0, 0))
    pts = [pf]
    rows = [1.35 - 0.15 * k for k in range(8)]          # 8 rows, 150 mm pitch, ends back at the return port
    xa, xb = X0 + 0.40, X1 - 0.12
    for k, y in enumerate(rows):
        if k == 0:
            pts.append(Vector((xb, Y0 + y, zp)))
        else:
            pts.append(Vector((xa if k % 2 else xb, Y0 + y, zp)))
        if k < len(rows) - 1:
            pts.append(Vector((pts[-1].x, Y0 + rows[k + 1], zp)))
    pts[-1] = pr
    hot = lookdev.pipe_flow_material("hot", "S", phase_t=0.30)
    mep.run(c, "FS_Loop", "hot", "S", pts, 0.008, "FS_flow", "FS_return", hot, size="branch", supports=None)
    # clips into the studs every ~0.4 m (the check counts them as supports)
    G = mep.support_materials()
    raw = mep.RUNS["FS_Loop"]["raw"]
    for i in range(len(raw) - 1):
        a, b = raw[i], raw[i + 1]
        n = max(1, int((b - a).length / 0.40))
        for k in range(1, n + 1):
            p = a + (b - a) * (k / (n + 1))
            if p.x < X0 + 1.25:
                d = (b - a).normalized()
                mep.ring(c, p, d, 0.008, G["galv"])
            mep.RUNS["FS_Loop"]["supports"].append(p)
    mep.valve(c, "FS_Valve", "FS_Loop", (X0 + 0.32, Y0 + 1.35, zp), "hot")

    def soft(name, loc, tgt, sx, sy, e, temp):
        bb_light(c, name, "AREA", loc, e, temp, size=sx, size_y=sy, target=tgt, spread=70)

    soft("FS_Key", (ox + 0.6, -1.6, 2.6), (ox + 1.2, 0.8, 0.2), 2.0, 1.2, 55.0, 5200.0)
    soft("FS_Warm", (ox + 3.6, 0.6, 1.0), (ox + 1.4, 0.8, 0.2), 0.8, 1.4, 30.0, 2600.0)
    soft("FS_Rim", (ox + 1.2, 3.0, 1.2), (ox + 1.2, 0.8, 0.2), 2.6, 0.6, 45.0, 6500.0)
    cam_o = cam("Cam_3_floor", (ox - 0.95, -1.85, 1.30), (ox + 1.15, 0.80, 0.18), lens=40.0, fstop=5.6,
                focus=(ox + 0.9, 0.9, 0.2), level=False)
    shot("floor_section", cam_o, "stage", -0.35, "stage", subjects=("FS_Finish",), mep_check=True)


# ====================================================================== 4/8  rooftop court at sunrise
def s_roof(ox=160.0):
    c = coll("S4_Roof")
    X1 = ox                       # the core wall face; the court is east of it
    CX0, CX1, CY0, CY1, CH = X1, X1 + 3.4, 0.2, 4.4, 2.4
    # roof terrace, parapet with coping, the stair / lift core (pipes enter its east wall)
    K.box(c, "Roof_Slab", (ox - 7.0, -7.0, -0.35), (ox + 9.0, 8.0, 0.0), MAT["paving"])
    for nm, lo, hi in (("S", (ox - 7.0, -7.25, 0.0), (ox + 9.0, -7.0, 1.1)), ("N", (ox - 7.0, 8.0, 0.0), (ox + 9.0, 8.25, 1.1)),
                       ("E", (ox + 9.0, -7.25, 0.0), (ox + 9.25, 8.25, 1.1)), ("W", (ox - 7.25, -7.25, 0.0), (ox - 7.0, 8.25, 1.1))):
        K.box(c, f"Roof_Parapet{nm}", lo, hi, M["plaster"], 0.004)
        K.box(c, f"Roof_Coping{nm}", (lo[0] - 0.04, lo[1] - 0.04, 1.1), (hi[0] + 0.04, hi[1] + 0.04, 1.16), M["stone"], 0.003)
    K.box(c, "Roof_Core", (ox - 4.2, -1.2, 0.0), (ox, 5.6, 3.1), M["plaster"], 0.004)
    K.box(c, "Roof_CoreCap", (ox - 4.3, -1.3, 3.1), (ox + 0.1, 5.7, 3.22), M["stone"], 0.003)
    K.pivot_door(c, "Roof_CoreDoor", ox - 3.2, ox - 1.9, 0.0, 2.4, -1.2 - 0.0, setback=-0.09)
    K.fins(c, "Roof_CoreCladding", ox - 1.7, ox - 0.15, -1.36, 0.0, 3.05, pitch=0.09, depth=0.05, thick=0.03)
    lookdev.add_recessed_downlight("Roof_DoorDL", (ox - 2.55, -1.5, 2.6), "downlight_55deg.ies", power=30.0, temp_k=2800.0, coll=c)
    # dressing: planters, plants, a pair of lounge chairs, deck under them
    for i, (x, y) in enumerate(((5.0, -6.4), (7.6, -6.4), (8.4, -3.5), (8.4, 1.5), (8.4, 6.0))):
        K.box(c, f"Roof_Planter{i}", (ox + x - 0.4, y - 0.3, 0.0), (ox + x + 0.4, y + 0.3, 0.55), M["concrete"], 0.006)
        ph(c, "potted_plant_04" if i % 2 else "potted_plant_02", f"Roof_Plant{i}", (ox + x, y, 0.55), 37.0 * i, 1.2)
    K.box(c, "Roof_Deck", (ox + 4.6, -5.2, 0.0), (ox + 8.4, -1.6, 0.04), M["timber"], 0.003)
    put(c, "lounge_chairs_pair", "STD_lounge_chairs_pair_warm_indian_lived_in", "Roof_Lounge", (ox + 6.4, -3.4, 0.04), 200.0)
    # AVITOR's own court (3.4 x 4.2 m, 2.4 m walls, timber louvres, open gate, paving, drain, wall light)
    K.box(c, "Court_Floor", (CX0, CY0, 0.0), (CX1, CY1, 0.03), M["stone"], 0.004)
    K.box(c, "Court_Drain", (CX0 + 0.3, CY0 + 0.35, 0.028), (CX1 - 0.3, CY0 + 0.45, 0.034), M["steel"])
    K.box(c, "Court_WallN", (CX0, CY1, 0.0), (CX1 + 0.2, CY1 + 0.2, CH), M["plaster"], 0.004)
    K.box(c, "Court_WallE", (CX1, CY0, 0.0), (CX1 + 0.2, CY1, CH), M["plaster"], 0.004)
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
    piv.rotation_euler = (0, 0, math.radians(112))
    K.box(c, "Court_Lamp", (CX1 - 0.07, 2.2, 1.92), (CX1, 2.36, 2.14), M["alu"], 0.004)
    bb_light(c, "Court_LampLight", "POINT", (CX1 - 0.12, 2.28, 2.03), 25.0, 2750.0, size=0.04)

    K.box(c, "Yard_Pad", (X1 + 0.3, 1.0, 0.03), (X1 + 2.0, 3.9, 0.12), M["concrete"], 0.006)
    av = put(c, "avitor", "STD_avitor__5tr_closed", "AVITOR_5TR", (X1 + 1.05, 1.60, 0.12), 0.0)
    tk = put(c, "hw_tank", "STD_hw_tank__L500_PLANT", "Tank_500L", (X1 + 1.25, 3.30, 0.12), 225.0)
    bpy.context.view_layer.update()

    # the four-pipe bundle, routed exactly as the ground court's (home_v2.yard), entering the core at 1.0 m
    mep.BEND.update(style.MEP_BEND)
    mep.FLOOR_Z = 0.03
    mep.SLAB_Z = 3.1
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
    zt = ts.z + 0.35
    mep.run(c, "R_DHW_S", "hot", "S", [ts, (ts.x, ts.y, zt), (ts.x, LANE["dhw_supply"], zt), (XW, LANE["dhw_supply"], zt),
                                        (XW, LANE["dhw_supply"], ZE), (X1 - 0.12, LANE["dhw_supply"], ZE)], Rh, "TK_hw_supply", "IN_dhw_supply", hot["S"])
    mep.run(c, "R_DHW_R", "hot", "R", [tr, (tr.x - 0.30, tr.y, tr.z), (tr.x - 0.30, LANE["dhw_return"], tr.z), (XW, LANE["dhw_return"], tr.z),
                                        (XW, LANE["dhw_return"], ZE), (X1 - 0.12, LANE["dhw_return"], ZE)], Rh, "TK_hw_return", "IN_dhw_return", hot["R"])
    G = mep.support_materials()          # stands for the low heat loop (as in the ground court)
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

    sun = dict(elev=8.0, az=38.0, energy=6.5, temp=3400.0)
    cam4 = cam("Cam_4_roof", (ox + 4.9, -5.5, 1.60), (ox + 1.4, 2.2, 1.20), lens=26.0, fstop=5.6,
               focus=(ox + 1.05, 1.6, 0.8), shift_y=0.10)
    shot("roof_court", cam4, "exterior", -0.45, "morning", 0.13, 30.0, sun=sun, subjects=("AVITOR_5TR",), mep_check=True)
    cam8 = cam("Cam_8_plan", (ox + 1.75, 2.25, 7.0), (ox + 1.75, 2.2501, 0.0), lens=32.0, fstop=8.0, level=False)
    cam8.rotation_euler = (0.0, 0.0, math.radians(90.0))      # straight down, the court's long side across the frame
    shot("roof_plan", cam8, "exterior", -0.55, "morning", 0.05, 30.0, sun=dict(elev=19.0, az=132.0, energy=7.0, temp=3900.0), subjects=("AVITOR_5TR",), mep_check=True)


# ====================================================================== 5  laundry, morning
def s_laundry(ox=120.0):
    c = coll("S5_Laundry")
    W, D, H = 3.4, 2.9, 2.9
    win = (2.1, 3.1, 1.25, 2.45)
    room(c, "Laun", ox, 0.0, W, D, H, MAT["marble"], back_open=[(ox + win[0], ox + win[1], win[2], win[3])])
    K.window(c, "Laun_Win", ox + win[0], ox + win[1], win[2], win[3], D, t=0.2, panes=1)
    K.box(c, "Laun_Outside", (ox - 3.0, D + 6.0, -1.0), (ox + W + 3.0, D + 6.3, 2.2), M["plaster_warm"], 0.004)
    ph(c, "potted_plant_02", "Laun_OutPlant", (ox + 2.4, D + 1.6, -0.05), 0.0, 1.8)
    K.box(c, "Laun_Yard", (ox - 3.0, D + 0.2, -0.12), (ox + W + 3.0, D + 3.0, -0.05), M["stone"])
    # washer 300 mm off the back wall; hot (from the AVITOR tank) and cold lines leave the wall straight into it
    wy = D - 0.30 - 0.595
    wa = put(c, "laundry_washer", "STD_laundry_washer__freestanding_rigid_mount", "Laun_Washer", (ox + 0.75, wy, 0.0), 0.0)
    bpy.context.view_layer.update()
    ph_hot = HV.port_world(wa, "PORT_avitor_hot_water_inlet")
    ph_cold = HV.port_world(wa, "PORT_cold_water_inlet")
    hot = lookdev.pipe_flow_material("hot", "S", phase_t=0.55)
    cold = lookdev.pipe_flow_material("cold", "S", phase_t=0.55)
    mep.WALLS.append((Vector((ox - 0.2, D, 0.0)), Vector((ox + W + 0.2, D + 0.2, H))))
    for nm, p, kind, mat in (("Laun_HW", ph_hot, "hot", hot), ("Laun_CW", ph_cold, "cold", cold)):
        wp = Vector((p.x, D + 0.10, p.z))
        mep.port(f"{nm}_wall", wp, (0, -1, 0), kind="wall")
        mep.port(f"{nm}_washer", p, (0, 1, 0))
        mep.run(c, nm, kind, "S", [wp, p], 0.011, f"{nm}_wall", f"{nm}_washer", mat, size="branch", supports=None)
        mep.valve(c, f"{nm}_Valve", nm, (p.x, D - 0.10, p.z), kind)
    mep.wall_sleeves(c)
    # counter with a deep sink: brass tap running hot water, steam rising into the window light
    K.box(c, "Laun_Counter", (ox + 1.45, D - 0.62, 0.0), (ox + W, D, 0.86), M["timber"], 0.003)
    K.box(c, "Laun_Top", (ox + 1.43, D - 0.64, 0.86), (ox + W, D, 0.90), MAT["marble"], 0.003)
    K.box(c, "Laun_SinkRim", (ox + 2.20, D - 0.52, 0.90), (ox + 2.90, D - 0.10, 0.905), MAT["ceramic"], 0.002)
    K.box(c, "Laun_SinkBowl", (ox + 2.24, D - 0.48, 0.70), (ox + 2.86, D - 0.14, 0.70 + 0.012), MAT["ceramic"])
    K.cyl(c, "Laun_TapStem", 0.014, (ox + 2.55, D - 0.06, 0.905), (ox + 2.55, D - 0.06, 1.20), MAT["brass"], 20)
    K.cyl(c, "Laun_TapSpout", 0.012, (ox + 2.55, D - 0.06, 1.20), (ox + 2.55, D - 0.27, 1.20), MAT["brass"], 20)
    lookdev.add_water_stream_and_steam(c, "Laun_HotTap", (ox + 2.55, D - 0.27, 1.19), 0.712, stream_r=0.0075, steam_density=0.9)
    put(c, "pack_utility_laundry", "STD_pack_utility_laundry__warm_indian_lived_in", "Laun_Pack", (ox + 1.85, D - 0.32, 0.905), 0.0)
    # open shelves with folded towels
    for k, z in enumerate((1.55, 1.95)):
        K.box(c, f"Laun_Shelf{k}", (ox + 0.02, 0.35, z), (ox + 0.34, 1.75, z + 0.03), M["timber"], 0.002)
        for j in range(3):
            y = 0.45 + j * 0.42
            for q in range(3):
                K.box(c, f"Laun_Towel{k}{j}{q}", (ox + 0.04, y, z + 0.03 + q * 0.055), (ox + 0.32, y + 0.34, z + 0.08 + q * 0.055),
                      MAT["towel_a"] if (j + q) % 2 else MAT["towel_b"], 0.012)
    K.box(c, "Laun_Basket", (ox + 0.08, 1.95, 0.0), (ox + 0.55, 2.40, 0.42), MAT["linen"], 0.02)
    lookdev.add_recessed_downlight("Laun_DL0", (ox + 1.7, 1.2, H), "downlight_55deg.ies", power=35.0, temp_k=3000.0, coll=c)
    cam_o = cam("Cam_5_laundry", (ox + W - 0.40, 0.35, 1.45), (ox + 1.05, D, 1.0), lens=24.0, fstop=4.5,
                focus=(ox + 1.2, wy, 0.8), shift_y=0.02)
    shot("laundry_morning", cam_o, "interior", 0.95, "morning", 0.85, 200.0,
         sun=dict(elev=26.0, az=-22.0, energy=5.0, temp=4600.0), subjects=("Laun_Washer",), mep_check=True)


# ====================================================================== 6  media room, night
def s_media(ox=200.0):
    c = coll("S6_Media")
    W, D, H = 5.4, 7.2, 2.9
    room(c, "Media", ox, 0.0, W, D, H, MAT["oak"], wall_mat=MAT["fabric"])
    K.box(c, "Media_Carpet", (ox + 0.5, 0.6, 0.0), (ox + W - 0.5, D - 0.4, 0.012), std._principled("nm8_carpet", (0.16, 0.10, 0.08), rough=0.95, noise=0.06), 0.004)
    # the standard home-cinema set (screen wall, two rows of recliners on a riser) against the back wall;
    # its screen shows a film frame: a sea horizon at sunset, drawn here as an image (no outside media)
    seats = put(c, "home_cinema", "STD_home_cinema_premium_busy", "Media_Seats", (ox + W / 2, D - 1.80, 0.012), 0.0)
    import numpy as np
    iw, ih = 640, 320
    yy, xx = np.mgrid[0:ih, 0:iw].astype(np.float32)
    v = yy / ih                                               # 0 bottom .. 1 top (Blender image rows go bottom-up)
    hz = 0.42
    sky = np.stack([0.95 - 0.75 * (v - hz) / (1 - hz), 0.45 - 0.25 * (v - hz) / (1 - hz), 0.22 + 0.30 * (v - hz) / (1 - hz)], -1)
    sea = np.stack([0.10 + 0.5 * v / hz, 0.08 + 0.2 * v / hz, 0.10 + 0.08 * v / hz], -1) * 0.55
    img = np.where((v > hz)[..., None], sky, sea)
    d = np.hypot(xx - iw * 0.58, (yy - ih * (hz + 0.07)) * 1.0)
    img += (np.exp(-(d / 22.0) ** 2) * 2.2)[..., None] * np.array([1.0, 0.75, 0.45])
    glint = (v < hz) & (np.abs(xx - iw * 0.58) < 6 + (hz - v) * 70)
    img[glint] += np.array([0.55, 0.35, 0.18]) * (0.5 + 0.5 * np.sin(yy[glint] * 1.7))[:, None]
    img = np.clip(img, 0, 4)
    im = bpy.data.images.new("nm8_screen_frame", iw, ih, float_buffer=True)
    im.pixels.foreach_set(np.concatenate([img, np.ones((ih, iw, 1), np.float32)], -1).ravel().astype(np.float32))
    im.pack()
    scr = bpy.data.materials.get("HCScreen")
    nt = scr.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission")
    tx = N.new("ShaderNodeTexImage")
    tx.image = im
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")            # the screen is a thin box: project its x-z face
    mp.inputs["Rotation"].default_value = (math.radians(-90), 0, 0)
    L.new(tc.outputs["Generated"], mp.inputs["Vector"])
    sx = N.new("ShaderNodeSeparateXYZ")
    cb = N.new("ShaderNodeCombineXYZ")
    L.new(tc.outputs["Generated"], sx.inputs["Vector"])
    L.new(sx.outputs["X"], cb.inputs["X"])
    L.new(sx.outputs["Z"], cb.inputs["Y"])
    L.new(cb.outputs["Vector"], tx.inputs["Vector"])
    L.new(tx.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.6
    L.new(em.outputs["Emission"], out.inputs["Surface"])
    bb_light(c, "Media_ScreenSpill", "AREA", (ox + W / 2, D - 0.30, 1.32), 30.0, 3800.0, size=2.7, size_y=1.35,
             target=(ox + W / 2, 0.0, 1.0), spread=120)
    for i, y in enumerate((1.0, 3.0, 5.0)):
        for side, x in (("L", 0.0), ("R", W)):
            K.box(c, f"Media_Sconce{side}{i}", (ox + x - 0.04, y - 0.08, 1.70), (ox + x + 0.04, y + 0.08, 1.95), MAT["brass"], 0.004)
            bb_light(c, f"Media_SconceL{side}{i}", "POINT", (ox + (x + 0.10 if side == "L" else x - 0.10), y, 1.82), 6.0, 2600.0, size=0.03)
    put(c, "cassette_4way", "STD_cassette_4way", "Media_Cassette", (ox + W / 2, 4.4, H), 0.0)
    lookdev.add_coanda_airflow(c, "Media_CoolAir", (ox + W / 2, 4.4, H - 0.30), (2.6, 2.6, 0.55), density=0.12)
    lookdev.add_recessed_downlight("Media_DL0", (ox + 1.0, 0.8, H), "downlight_36deg.ies", power=12.0, temp_k=2700.0, coll=c)
    lookdev.add_recessed_downlight("Media_DL1", (ox + W - 1.0, 0.8, H), "downlight_36deg.ies", power=12.0, temp_k=2700.0, coll=c)
    cam_o = cam("Cam_6_media", (ox + 0.85, 1.6, 1.60), (ox + W / 2 + 0.2, D, 1.35), lens=26.0, fstop=4.0,
                focus=(ox + W / 2, D - 2.8, 0.9), shift_y=0.05)
    shot("media_night", cam_o, "interior", 0.85, "night", 0.0, 0.0, subjects=("Media_Seats",))


# ====================================================================== 7  double-height foyer at dusk
def s_foyer(ox=240.0):
    c = coll("S7_Foyer")
    W, D, H = 6.4, 5.6, 6.2
    win = (3.4, 6.0, 0.0, 5.7)
    room(c, "Foyer", ox, 0.0, W, D, H, MAT["marble"], back_open=[(ox + win[0], ox + win[1], win[2], win[3])])
    K.window(c, "Foyer_Win", ox + win[0], ox + win[1], win[2] + 0.02, win[3], D, t=0.2, panes=3, sill=False, transom=2.8)
    K.box(c, "Foyer_Court", (ox - 6.0, D + 0.2, -0.12), (ox + W + 6.0, D + 9.0, -0.04), MAT["lawn"])
    K.box(c, "Foyer_Wall", (ox - 6.0, D + 7.0, -0.04), (ox + W + 6.0, D + 7.3, 3.2), M["plaster_warm"], 0.004)
    ph(c, "potted_plant_02", "Foyer_OutPlant", (ox + 4.6, D + 2.0, -0.04), 0.0, 2.0)
    # floating stair along the left wall, rising to a gallery at 2.8 m on the back-left; travertine wall behind it
    K.box(c, "Foyer_Feature", (ox + 0.0, 0.3, 0.0), (ox + 0.04, D, H), M["stone"], 0.003)
    put(c, "floating_staircase", "STD_floating_staircase_warm_indian_lived_in", "Foyer_Stair", (ox + 0.80, 0.9, 0.0), 0.0)
    K.box(c, "Foyer_Gallery", (ox + 0.04, 3.8, 2.80), (ox + 2.6, D, 3.05), M["plaster_int"], 0.004)
    K.box(c, "Foyer_GalleryEdge", (ox + 2.6, 3.8, 2.70), (ox + 2.65, D, 3.05), MAT["walnut"], 0.003)
    K.box(c, "Foyer_GalleryGlass", (ox + 2.62, 3.8, 3.05), (ox + 2.64, D, 4.10), M["glass"])
    put(c, "vignette_console_entry", "STD_vignette_console_entry__warm_indian_lived_in", "Foyer_Console",
        (ox + 2.75, D - 0.24, 0.0), 0.0)
    globe = emit_mat("nm8_globe", (1.0, 0.86, 0.68), 0.30)
    for i, (x, y, z) in enumerate(((3.0, 2.4, 3.5), (3.4, 2.8, 3.0), (2.7, 3.0, 3.9))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(ox + x, y, z), segments=32, ring_count=16)
        g = bpy.context.active_object
        g.name = f"Foyer_Globe{i}"
        g.data.materials.append(globe)
        for p in g.data.polygons:
            p.use_smooth = True
        for cc in list(g.users_collection):
            cc.objects.unlink(g)
        c.objects.link(g)
        K.cyl(c, f"Foyer_GlobeCord{i}", 0.002, (ox + x, y, z + 0.16), (ox + x, y, H), MAT["black"], 8)
        bb_light(c, f"Foyer_GlobeLight{i}", "POINT", (ox + x, y, z), 30.0, 2700.0, size=0.15)
    put(c, "cassette_1way", "STD_cassette_1way", "Foyer_Cassette", (ox + 4.6, 1.6, H), 0.0)
    for i, (x, y) in enumerate(((1.2, 0.8), (5.2, 0.8), (5.2, 4.8))):
        lookdev.add_recessed_downlight(f"Foyer_DL{i}", (ox + x, y, H), "downlight_36deg.ies", power=95.0, temp_k=2850.0, coll=c)
    ph(c, "potted_plant_01", "Foyer_Plant", (ox + 6.0, 1.0, 0.0), 0.0, 1.6)
    bb_light(c, "Foyer_WallWash", "AREA", (ox + 0.25, D / 2 + 0.15, H - 0.08), 120.0, 2700.0, size=0.06, size_y=D - 0.6,
             target=(ox + 0.0, D / 2 + 0.15, 0.0), spread=40)
    bb_light(c, "Foyer_StairGlow", "AREA", (ox + 0.25, 2.3, 0.08), 18.0, 2700.0, size=0.05, size_y=2.6,
             target=(ox + 0.05, 2.3, 2.5), spread=40)
    cam_o = cam("Cam_7_foyer", (ox + W - 0.45, 0.40, 1.30), (ox + 1.4, D - 0.4, 1.35), lens=22.0, fstop=4.5,
                focus=(ox + 1.0, 2.6, 1.2), shift_y=0.16)
    shot("foyer_dusk", cam_o, "interior", -0.15, "dusk", 0.55, 200.0, subjects=("Foyer_Stair",))


# ====================================================================== build all
mep.reset()
mep.setup_aovs(bpy.context.view_layer)
print("BUILD study", flush=True); s_study(0.0)
print("BUILD dining", flush=True); s_dining(40.0)
print("BUILD floor", flush=True); s_floor(80.0)
print("BUILD laundry", flush=True); s_laundry(120.0)
print("BUILD roof", flush=True); s_roof(160.0)
print("BUILD media", flush=True); s_media(200.0)
print("BUILD foyer", flush=True); s_foyer(240.0)
ORDER = ["study_sunrise", "dining_night", "floor_section", "roof_court", "laundry_morning", "media_night", "foyer_dusk", "roof_plan"]
SHOTS.sort(key=lambda s: ORDER.index(s["name"]))
for e in HV.ISSUES:
    print("HOME_V2 ISSUE:", e)

# ---------------------------------------------------------------- one world, keyed per frame
w = bpy.data.worlds.new("NM8_World")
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
    if key in ("dusk", "night"):     # cool blue-hour / night sky (6000-6800 K outside, warm practicals inside)
        mix = N.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = (0.76, 0.88, 1.12, 1.0)
        Lk.new(env.outputs["Color"], mix.inputs["A"])
        Lk.new(mix.outputs["Result"], bg.inputs["Color"])
    else:
        Lk.new(env.outputs["Color"], bg.inputs["Color"])
    BG[key] = (bg, mp)
    if acc is None:
        acc = bg.outputs["Background"]
    else:
        add = N.new("ShaderNodeAddShader")
        Lk.new(acc, add.inputs[0])
        Lk.new(bg.outputs["Background"], add.inputs[1])
        acc = add.outputs["Shader"]
stage_bg = N.new("ShaderNodeBackground")
stage_bg.inputs["Color"].default_value = (0.012, 0.014, 0.018, 1.0)
add = N.new("ShaderNodeAddShader")
Lk.new(acc, add.inputs[0])
Lk.new(stage_bg.outputs["Background"], add.inputs[1])
Lk.new(add.outputs["Shader"], out.inputs["Surface"])

sun_d = bpy.data.lights.new("NM8_Sun", "SUN")
sun_d.angle = math.radians(0.53)
sun_d.use_nodes = True
sbb = sun_d.node_tree.nodes.new("ShaderNodeBlackbody")
sun_d.node_tree.links.new(sbb.outputs["Color"], sun_d.node_tree.nodes["Emission"].inputs["Color"])
sun_o = bpy.data.objects.new("NM8_Sun", sun_d)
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
    stage_bg.inputs["Strength"].default_value = 1.0 if s["world"] == "stage" else 0.0
    stage_bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
    su = s["sun"] or dict(elev=30.0, az=0.0, energy=0.0, temp=5000.0)
    sun_d.energy = su["energy"]
    sun_d.keyframe_insert("energy", frame=f)
    sbb.inputs["Temperature"].default_value = su["temp"]
    sbb.inputs["Temperature"].keyframe_insert("default_value", frame=f)
    # sun direction: az = compass angle (deg, 0 = +y) the light comes FROM; elev above the horizon
    el, az = math.radians(su["elev"]), math.radians(su["az"])
    src = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun_o.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    sun_o.keyframe_insert("rotation_euler", frame=f)
    sc.view_settings.exposure = s["exposure"]
    sc.view_settings.keyframe_insert("exposure", frame=f)

# ---------------------------------------------------------------- render settings, compositor, gates
_argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in _argv
lookdev.setup_cycles(sc, res=(1920, 1080), samples=64, adaptive=0.015, volume_bounces=0, diffuse_bounces=6, exposure=0.0)
lookdev.setup_compositor(sc)
for f, s in enumerate(SHOTS, start=1):
    sc.frame_set(f)
    sc.camera = s["cam"]
    print(f"--- frame {f} {s['name']}")
    preflight.run_preflight(sc, mode=s["mode"], subjects=s["subjects"], check_mep=s["mep"], strict=not PREVIEW and not os.environ.get("KV2_NO_SAVE"))
errs = mep.check()
if errs and not PREVIEW and not os.environ.get("KV2_NO_SAVE"):
    raise SystemExit("MEP check failed")

# IES profiles travel inside the .blend (Modal has no repo checkout)
for ld in bpy.data.lights:
    if not ld.node_tree:
        continue
    for n in ld.node_tree.nodes:
        if n.bl_idname == "ShaderNodeTexIES" and n.mode == "EXTERNAL" and os.path.exists(bpy.path.abspath(n.filepath)):
            t = bpy.data.texts.get(os.path.basename(n.filepath)) or bpy.data.texts.new(os.path.basename(n.filepath))
            if not t.as_string():
                t.write(open(bpy.path.abspath(n.filepath)).read())
            n.mode = "INTERNAL"
            n.ies = t

if PREVIEW:
    i = _argv.index("--preview")          # --preview 1,3,5 <out_dir> [width] [spp]
    frs, outd = [int(x) for x in _argv[i + 1].split(",")], _argv[i + 2]
    res = int(_argv[i + 3]) if len(_argv) > i + 3 else 480
    spp = int(_argv[i + 4]) if len(_argv) > i + 4 else 12
    sc.render.resolution_x, sc.render.resolution_y = res, res * 9 // 16
    sc.cycles.samples = spp
    os.makedirs(outd, exist_ok=True)
    for fr in frs:
        sc.frame_set(fr)
        sc.camera = SHOTS[fr - 1]["cam"]
        outp = os.path.join(outd, f"f{fr}_{SHOTS[fr - 1]['name']}.png")
        sc.render.filepath = outp
        bpy.ops.render.render(write_still=True)
        light_check.audit_frame(outp, mode=SHOTS[fr - 1]["mode"], label=SHOTS[fr - 1]["name"])
elif not os.environ.get("KV2_NO_SAVE"):
    if os.environ.get("SET_RES"):
        sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ["SET_RES"].split("x"))
    sc.frame_set(1)
    sc.camera = SHOTS[0]["cam"]
    bpy.ops.file.pack_all()
    outb = os.environ.get("SET_BLEND", "/tmp/stills_nm8.blend")
    bpy.ops.wm.save_as_mainfile(filepath=outb, compress=True)
    print("BUILT", outb, len(SHOTS), "cameras:", [s["name"] for s in SHOTS])
