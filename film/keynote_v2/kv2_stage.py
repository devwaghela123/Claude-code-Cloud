"""Keynote v2: the dark product stage (obsidian floor, plinths, studio key / rim light). One .blend, plates on frames 1..N:
  1-4  three things: cassette (cooling), brass tap with hot water + steam (water heater), energy meter (energy saver);
       lit one by one (frame 1 = only rims, 4 = all three)
  5    liters: the real 500 L tank alone, negative space on the right for the 0 -> 570 count
  6    liters: the same tank, its hot layer shown as a temperature map (hot at the top, cool at the bottom)
  7    power: split AC outdoor unit + wall geyser (left) vs the one AVITOR (right)
  8    compare: a standard VRF outdoor unit (left) vs AVITOR (right)
  9    every indoor unit AVITOR feeds: 1-way, 4-way and compact cassettes, ducted FCU, hi-wall, AHU, floor-heating mat
  10   who: one AVITOR, 1:1, centred, room below for the seven sizes in type
Run: python film/keynote_v2/kv2_stage.py --preview 1,4 <dir> [w] [spp]   |  build: SET_BLEND=... python ...
"""
import math
import os
import sys

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for _p in ("assets/standard/_lib", "assets/standard/arch_kit", "film/lib", "film/tools", "film/keynote_v2"):
    sys.path.insert(0, os.path.join(REPO, _p))
import archkit as K     # noqa: E402
import home_v2 as HV    # noqa: E402
import light_check      # noqa: E402
import lookdev          # noqa: E402
import preflight        # noqa: E402
import std              # noqa: E402

REQUIRES = ["assets", "film/keynote_v2", "film/lib", "film/tools"]
PH = os.path.join(REPO, "assets", "library", "polyhaven")
sc = std.reset()
C = sc.collection
K.reset_materials()
M = K.mats()
FRAMES = []      # (name, camera, {light: energy}, exposure, hidden objects)
LIGHTS = []

STAGE = std.pbr_mat("kv2_stage_floor", tex_id="marble_01", folder=os.path.join(PH, "tex"), uv_scale=(0.35, 0.35),
                    base_tint=(0.06, 0.065, 0.072), target_albedo=0.05, rough_to=(0.14, 0.30), coat=0.22, ao_dark=0.30)
PLINTH = std.pbr_mat("kv2_plinth", tex_id="concrete_wall_006", folder=os.path.join(PH, "tex"), uv_scale=(0.6, 0.6),
                     base_tint=(0.20, 0.20, 0.21), target_albedo=0.12, rough_to=(0.55, 0.80), ao_dark=0.2)
BRASS = std.metal_mat("kv2_brass", "#CBA972", rough=0.22, metallic=0.96, bump_str=0.015)
STONE = std.pbr_mat("kv2_vessel", tex_id="marble_01", folder=os.path.join(PH, "tex"), uv_scale=(0.5, 0.5),
                    base_tint=(0.18, 0.185, 0.195), val_mult=0.58, sat_mult=0.22, rough_to=(0.14, 0.30), coat=0.25)
STEEL = M["steel"]
K.box(C, "Stage_Floor", (-30, -20, -0.05), (120, 20, 0.0), STAGE)


def place(asset, root, name, loc, rz=0.0, rx=0.0):
    o = HV.place(HV.load(asset, root), name, loc, math.radians(rz), C)
    if rx:
        o.rotation_euler = (math.radians(rx), 0.0, math.radians(rz))
    return o


def plinth(name, x, y, w=0.9, d=0.9, h=0.5):
    K.box(C, name, (x - w / 2, y - d / 2, 0.0), (x + w / 2, y + d / 2, h), PLINTH, 0.006)
    return h


def light(name, loc, tgt, size, size_y, temp, energy, spread=55):
    L = bpy.data.lights.new(name, "AREA")
    L.shape, L.size, L.size_y, L.spread = "RECTANGLE", size, size_y, math.radians(spread)
    L.use_nodes = True
    b = L.node_tree.nodes.new("ShaderNodeBlackbody")
    b.inputs["Temperature"].default_value = temp
    L.node_tree.links.new(b.outputs["Color"], L.node_tree.nodes["Emission"].inputs["Color"])
    o = bpy.data.objects.new(name, L)
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    C.objects.link(o)
    LIGHTS.append((L, energy))
    return L


def cam(name, loc, tgt, lens=40.0, f=5.6):
    cd = bpy.data.cameras.new(name)
    o = bpy.data.objects.new(name, cd)
    C.objects.link(o)
    o.location = loc
    lookdev.aim_camera(o, tgt, lens_mm=lens, fstop=f, focus_dist=(Vector(tgt) - Vector(loc)).length, level=False)
    return o


def rig(x, tgt, w=2.2):
    """Key, cool rim and warm rim for one set at x."""
    k = light(f"Key_{x}", (x + 0.4, -2.6, 3.2), tgt, w, 1.4, 5600, 140)
    r1 = light(f"RimC_{x}", (x - 2.4, 1.2, 1.6), tgt, 0.7, 1.9, 9000, 90)
    r2 = light(f"RimW_{x}", (x + 2.4, 1.2, 1.5), tgt, 0.6, 1.8, 3000, 80)
    return k, r1, r2


# ---- 1-4 three things (x = 0)
xs = (-1.5, 0.0, 1.5)
h = [plinth(f"Three_Plinth{i}", x, 0.0) for i, x in enumerate(xs)]
cas = place("cassette_4way", "STD_cassette_4way", "Three_Cassette", (xs[0], 0.05, 1.05), 0.0, -70.0)
K.cyl(C, "Three_CasPost", 0.02, (xs[0], 0.12, 0.5), (xs[0], 0.12, 0.92), STEEL, 16)
# brass gooseneck over a dark stone vessel, pouring hot water with steam
vx = xs[1]
K.box(C, "Three_Vessel", (vx - 0.26, -0.18, 0.5), (vx + 0.26, 0.18, 0.66), STONE, 0.01)
pts = [Vector((vx, 0.24, 0.66 + k * 0.03)) for k in range(12)]
ar, acz = 0.11, 0.66 + 0.36
pts += [Vector((vx, 0.24 - ar + ar * math.cos(math.pi * k / 20), acz + ar * math.sin(math.pi * k / 20))) for k in range(1, 21)]
tipy = 0.24 - 2 * ar
pts.append(Vector((vx, tipy, acz - 0.035)))
import mep
mep.sweep("Three_Gooseneck", C, pts, 0.013, BRASS)
lookdev.add_water_stream_and_steam(C, "Three_Hot", (vx, tipy, acz - 0.037), 0.652, stream_r=0.008, steam_density=1.2)
K.box(C, "Three_VesselWater", (vx - 0.22, -0.14, 0.645), (vx + 0.22, 0.14, 0.652), bpy.data.materials.get("Lookdev_Water_IOR133") or STONE)
meter = place("energy_meter_display", "STD_energy_meter_display__premium_busy", "Three_Meter", (xs[2], 0.0, 0.5), 0.0)
keys = [light(f"ThreeKey{i}", (x + 0.2, -2.2, 2.8), (x, 0.0, 0.85), 1.1, 0.9, 5200, 52, 45) for i, x in enumerate(xs)]
steam_back = light("ThreeSteamBack", (vx + 0.1, 0.9, 1.4), (vx, tipy, 0.85), 0.3, 0.3, 2900, 30, 40)
rims = [light("ThreeRimC", (-3.4, 1.6, 1.8), (0, 0, 0.8), 0.8, 2.6, 9000, 70, 80), light("ThreeRimW", (3.4, 1.6, 1.7), (0, 0, 0.8), 0.8, 2.6, 3000, 60, 80)]
c3 = cam("Cam_Three", (0.0, -5.4, 1.55), (0.0, 0.0, 0.82), lens=40.0)
for n in range(4):
    on = {L: (e if i < n else 0.0) for i, (L, e) in enumerate([(keys[i], 52) for i in range(3)])}
    lv = {rims[0]: 70 if True else 0, rims[1]: 60}
    lv.update(on)
    lv[steam_back] = 30 if n >= 2 else 0
    FRAMES.append((f"three_{n}", c3, lv, 0.2, []))

# ---- 5-6 liters: the 500 L tank (x = 12)
X = 12.0
plinth("Tank_Plinth", X - 0.8, 0.0, 1.3, 1.3, 0.12)
tank = place("hw_tank", "STD_hw_tank__L500_PLANT", "Tank_500L", (X - 0.8, 0.0, 0.12), 200.0)
# thermal twin: same size, temperature map (stratified: 55 C at the top, 20 C at the bottom); shown on frame 6 only
th = bpy.data.materials.new("kv2_thermal")
th.use_nodes = True
nt = th.node_tree
N_, L_ = nt.nodes, nt.links
N_.clear()
out = N_.new("ShaderNodeOutputMaterial")
em = N_.new("ShaderNodeEmission")
tc = N_.new("ShaderNodeTexCoord")
sx = N_.new("ShaderNodeSeparateXYZ")
ramp = N_.new("ShaderNodeValToRGB")
el = ramp.color_ramp.elements
el[0].position, el[0].color = 0.05, (0.05, 0.15, 0.85, 1)
el[1].position, el[1].color = 0.95, (1.0, 0.18, 0.04, 1)
e2 = el.new(0.55)
e2.color = (1.0, 0.75, 0.10, 1)
L_.new(tc.outputs["Generated"], sx.inputs["Vector"])
L_.new(sx.outputs["Z"], ramp.inputs["Fac"])
L_.new(ramp.outputs["Color"], em.inputs["Color"])
em.inputs["Strength"].default_value = 1.4
L_.new(em.outputs["Emission"], out.inputs["Surface"])
tw = std.cyl("Tank_Thermal", 0.50, 1.86, (X - 0.8, 0.0, 0.12 + 0.93), mat=th, verts=64)
kT, r1T, r2T = rig(X - 0.8, (X - 0.8, 0, 1.0))
cT = cam("Cam_Liters", (X + 0.6, -5.2, 1.35), (X + 0.6, 0.0, 1.05), lens=35.0)
FRAMES.append(("liters_tank", cT, {kT: 95, r1T: 80, r2T: 70}, 0.0, ["Tank_Thermal"]))
FRAMES.append(("liters_thermal", cT, {kT: 25, r1T: 40, r2T: 30}, 0.0, []))

# ---- 7 power: split AC + wall geyser (left) vs AVITOR (right)   (x = 24)
X = 24.0
plinth("Pow_PlinthL", X - 1.3, 0.0, 1.5, 1.0, 0.45)
place("split_outdoor", "STD_split_outdoor__1p5tr", "Pow_Split", (X - 1.65, 0.0, 0.45 + 0.43), 0.0)
K.box(C, "Pow_Board", (X - 1.0, 0.30, 0.45), (X - 0.62, 0.36, 1.85), PLINTH, 0.004)
place("geyser", "STD_geyser__vertical_25L", "Pow_Geyser", (X - 0.81, 0.30, 1.30), 0.0)
plinth("Pow_PlinthR", X + 1.3, 0.0, 1.4, 0.8, 0.12)
place("avitor", "STD_avitor__5tr_closed", "AVITOR_Pow", (X + 1.3, 0.0, 0.12), 0.0)
kP, r1P, r2P = rig(X, (X, 0, 0.8), 3.2)
cP = cam("Cam_Power", (X, -6.4, 1.45), (X, 0.0, 0.85), lens=35.0)
FRAMES.append(("power", cP, {kP: 160, r1P: 90, r2P: 80}, 0.1, []))

# ---- 8 compare: VRF (left) vs AVITOR (right)   (x = 36)
X = 36.0
plinth("Cmp_PlinthL", X - 1.2, 0.0, 1.3, 1.1, 0.12)
place("vrf_outdoor", "STD_vrf_outdoor__single", "Cmp_VRF", (X - 1.2, 0.0, 0.12), 0.0)
plinth("Cmp_PlinthR", X + 1.2, 0.0, 1.4, 0.8, 0.12)
place("avitor", "STD_avitor__5tr_closed", "AVITOR_Cmp", (X + 1.2, 0.0, 0.12), 0.0)
kC, r1C, r2C = rig(X, (X, 0, 0.9), 3.2)
cC = cam("Cam_Compare", (X, -6.6, 1.5), (X, 0.0, 0.95), lens=35.0)
FRAMES.append(("compare", cC, {kC: 160, r1C: 90, r2C: 80}, 0.1, []))

# ---- 9 every indoor unit (x = 52), an arc of low plinths
X = 52.0
units = (("cassette_1way", "STD_cassette_1way", -70), ("cassette_4way", "STD_cassette_4way", -70),
         ("cassette_compact", "STD_cassette_compact", -70), ("fcu_ducted", "STD_fcu_ducted__slim", 0),
         ("wall_split_indoor", "STD_wall_split_indoor", 0), ("ahu", "STD_ahu__compact_ceiling_suspended_ahu", 0),
         ("floor_heating", "STD_floor_heating__serpentine_pex_screed_cutaway", 0))
xs9 = [X - 4.2 + i * 1.4 for i in range(len(units))]
for i, ((a, r, rx), x) in enumerate(zip(units, xs9)):
    hh = 0.55 if a not in ("ahu", "floor_heating") else 0.12
    y = 0.5 if a == "ahu" else 0.0
    plinth(f"Fam_Plinth{i}", x, y, 1.25 if a == "ahu" else 1.0, 1.4 if a == "ahu" else 0.9, hh)
    if rx:
        K.cyl(C, f"Fam_Post{i}", 0.02, (x, 0.1, hh), (x, 0.1, hh + 0.42), STEEL, 16)
        place(a, r, f"Fam_{a}", (x, 0.05, hh + 0.5), 0.0, rx)
    elif a == "wall_split_indoor":
        K.box(C, "Fam_Wall", (x - 0.55, 0.30, hh), (x + 0.65, 0.36, hh + 1.6), PLINTH, 0.004)
        place(a, r, f"Fam_{a}", (x, 0.30, hh + 1.25), 0.0)
    elif a == "ahu":
        place(a, r, f"Fam_{a}", (x + 0.1, 0.55, hh), 0.0, 0.0).scale = (0.55, 0.55, 0.55)
    else:
        place(a, r, f"Fam_{a}", (x, 0.0, hh), 0.0 if a != "fcu_ducted" else 180.0)
kF = light("FamKey", (X, -4.0, 4.0), (X, 0, 0.7), 6.0, 1.6, 5600, 260, 120)
r1F = light("FamRimC", (X - 6.0, 1.5, 1.8), (X, 0, 0.7), 0.8, 3.0, 9000, 120, 80)
r2F = light("FamRimW", (X + 6.0, 1.5, 1.8), (X, 0, 0.7), 0.8, 3.0, 3000, 110, 80)
cF = cam("Cam_Family", (X, -8.2, 1.8), (X, 0.2, 0.80), lens=42.0)
FRAMES.append(("family", cF, {kF: 260, r1F: 120, r2F: 110}, 0.1, []))

# ---- 10 who: one AVITOR, centred   (x = 70)
X = 70.0
plinth("Who_Plinth", X, 0.0, 1.5, 0.9, 0.10)
place("avitor", "STD_avitor__5tr_closed", "AVITOR_Who", (X, 0.0, 0.10), -18.0)
kW, r1W, r2W = rig(X, (X, 0, 0.8), 2.4)
cW = cam("Cam_Who", (X - 0.9, -4.9, 1.25), (X, 0.0, 0.95), lens=40.0)
FRAMES.append(("who", cW, {kW: 140, r1W: 95, r2W: 85}, 0.0, []))

# ---- 11 inside a ducted fan-coil unit: casing off, water coil + blowers + drip tray, hung on its rods   (x = 86)
X = 86.0
fl = HV.load("fcu_ducted", "STD_fcu_ducted__slim")
for ob in [x for x in fl.objects if x is not None]:   # the cutaway: casing, plenum boxes and stiffeners lifted off
    if any(k in ob.name for k in ("fcu_casing", "casing_stiffener", "return_plenum_box", "electrical_warn")):
        ob.hide_render = True
fcu = HV.place(fl, "FCU_Open", (X, 0.0, 1.35), math.radians(-28), C)
kU = light("FcuKey", (X - 0.4, -1.8, 3.0), (X, 0.4, 1.45), 1.6, 1.0, 5200, 110, 60)
r1U = light("FcuRimC", (X - 2.4, 1.6, 2.4), (X, 0.4, 1.55), 0.8, 1.6, 9000, 70, 70)
r2U = light("FcuRimW", (X + 2.4, 1.4, 2.2), (X, 0.4, 1.55), 0.7, 1.6, 3000, 70, 70)
cU = cam("Cam_FcuOpen", (X + 0.75, -1.75, 2.45), (X - 0.02, 0.38, 1.42), lens=40.0, f=5.6)
FRAMES.append(("fcu_open", cU, {kU: 120, r1U: 70, r2U: 70}, 0.15, []))

# ---------------------------------------------------------------- world, keys per frame, gates
w = bpy.data.worlds.new("KV2_Stage_World")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.010, 0.012, 0.016, 1.0)
sc.frame_start, sc.frame_end = 1, len(FRAMES)
for f, (nm, camo, lv, ex, hide) in enumerate(FRAMES, start=1):
    m = sc.timeline_markers.new(nm, frame=f)
    m.camera = camo
    for L, e in LIGHTS:
        L.energy = lv.get(L, 0.0) if any(L is k for k in lv) else 0.0
        L.keyframe_insert("energy", frame=f)
    for o in bpy.data.objects:
        if o.name.startswith("Tank_Thermal"):
            o.hide_render = o.name in hide or "Tank_Thermal" in hide
            o.keyframe_insert("hide_render", frame=f)
    sc.view_settings.exposure = ex
    sc.view_settings.keyframe_insert("exposure", frame=f)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
lookdev.setup_cycles(sc, res=(2560, 1440), samples=48, adaptive=0.02, volume_bounces=1, diffuse_bounces=4, exposure=0.0)
lookdev.setup_compositor(sc)
for f, fr in enumerate(FRAMES, start=1):
    sc.frame_set(f)
    sc.camera = fr[1]
    preflight.run_preflight(sc, mode="stage", subjects=(), check_mep=False, strict="--preview" not in argv)
if "--preview" in argv:
    i = argv.index("--preview")
    frs, outd = [int(x) for x in argv[i + 1].split(",")], argv[i + 2]
    res = int(argv[i + 3]) if len(argv) > i + 3 else 640
    sc.render.resolution_x, sc.render.resolution_y = res, res * 9 // 16
    sc.cycles.samples = int(argv[i + 4]) if len(argv) > i + 4 else 12
    os.makedirs(outd, exist_ok=True)
    for fr in frs:
        sc.frame_set(fr)
        sc.camera = FRAMES[fr - 1][1]
        sc.render.filepath = os.path.join(outd, f"s{fr:02d}_{FRAMES[fr - 1][0]}.png")
        bpy.ops.render.render(write_still=True)
        light_check.audit_frame(sc.render.filepath, mode="stage", label=FRAMES[fr - 1][0])
elif not os.environ.get("KV2_NO_SAVE"):
    sc.frame_set(1)
    sc.camera = FRAMES[0][1]
    bpy.ops.file.pack_all()
    outb = os.environ.get("SET_BLEND", "/tmp/kv2_stage.blend")
    bpy.ops.wm.save_as_mainfile(filepath=outb, compress=True)
    print("BUILT", outb, [f[0] for f in FRAMES])
