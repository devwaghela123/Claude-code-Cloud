"""Enrich v3 style test (13 Nov): 5 moving shots + 11 stills from set_salon v2, for a ~28 s edit cut in post
(snap zooms, speed ramp, whips, split screen, type). Frames 1..N; one camera per shot via markers.
   SET_RES=1280x720 SET_BLEND=/tmp/f05v3.blend python teaser_build.py      (writes shots.json next to the blend)"""
import os, sys, json, math, importlib.util
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.path.abspath(os.path.join(HERE, "..", "..", "assets", "standard", "set_salon"))
spec = importlib.util.spec_from_file_location("set_build", os.path.join(SET, "build.py")); B = importlib.util.module_from_spec(spec)
sys.modules["set_build"] = B; spec.loader.exec_module(B)
sc = B.build_salon_scene(variant_idx=0)
spec2 = importlib.util.spec_from_file_location("salon_v2", os.path.join(SET, "salon_v2.py")); V2 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(V2)
if V2.layout_check(sc): raise SystemExit("layout check failed")

# ---- clear the proof animation (camera markers, x-ray keys, exposure keys) and the 5 proof cameras
sc.timeline_markers.clear()
for o in list(sc.objects):
    if o.animation_data: o.animation_data_clear()
    if o.type == "LIGHT" and o.data.animation_data: o.data.animation_data_clear()
    if o.type == "CAMERA": bpy.data.objects.remove(o)
if sc.animation_data: sc.animation_data_clear()
for o in sc.objects:
    if o.name.startswith(("False_Ceiling", "Ceiling_Light_", "Inst_Pendant")): o.hide_render = False
kicker = bpy.data.objects["Film_Kicker_Pipes"]; kicker.data.energy = 0.0

# ---- the old way: a wall with two water heaters + sockets, and a regular AC outdoor unit on a bracket (x ~ 40)
wall = B.make_pbr_material("M_OldWall", (0.36, 0.32, 0.28, 1.0), roughness=0.85)
old = bpy.data.collections.new("OldWay"); sc.collection.children.link(old)
B.create_box_mesh("Old_Wall_Bath", old, (38.0, 0.0, 0.0), (42.0, 0.2, 3.0), wall)
B.create_box_mesh("Old_Floor_Bath", old, (38.0, -3.5, -0.02), (42.0, 0.0, 0.0), B.make_pbr_material("M_OldTile", (0.55, 0.52, 0.48, 1.0), roughness=0.3))
B.create_box_mesh("Old_Wall_Yard", old, (44.0, 0.0, 0.0), (49.0, 0.2, 3.2), wall)
B.create_box_mesh("Old_Ground_Yard", old, (44.0, -4.0, -0.02), (49.0, 0.0, 0.0), B.make_pbr_material("M_OldYard", (0.26, 0.25, 0.23, 1.0), roughness=0.9))
gey = B.load_component_collection("geyser", "STD_geyser__vertical_25L", "Lib_Geyser")
sock = B.load_component_collection("power_socket", "STD_power_socket__16A", "Lib_Socket")
split = B.load_component_collection("split_outdoor", "STD_split_outdoor__1p5tr", "Lib_Split")
for i, x in enumerate((39.3, 40.7)):
    B.instance_collection(old, gey, f"Inst_Old_Geyser_{i}", (x, 0.0, 1.55))
    B.instance_collection(old, sock, f"Inst_Old_Socket_{i}", (x + 0.45, 0.0, 1.25))
B.instance_collection(old, split, "Inst_Old_SplitAC", (46.5, 0.0, 0.0))
V2.area(old, "Old_Key", (40.0, -2.2, 2.6), (40.0, 0.0, 1.6), 1.5, 120, V2.WARM, spread=70)
V2.area(old, "Old_Rim", (47.8, -1.5, 2.2), (46.5, 0.0, 0.6), 1.0, 90, (1.0, 0.6, 0.4), spread=60)   # the heat it throws out

# ---- cameras
cams = bpy.data.collections.new("TeaserCams"); sc.collection.children.link(cams)
def cam(name, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36.0
    co = bpy.data.objects.new(name, cd); cams.objects.link(co); co.rotation_mode = "QUATERNION"; return co
def aim(co, loc, tgt, f):
    co.location = loc; co.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
    co.keyframe_insert("location", frame=f); co.keyframe_insert("rotation_quaternion", frame=f)
def ease(t): return t * t * (3 - 2 * t)

shots, f0 = [], 1
def motion(name, n, lens, path, ev, xray=False):
    """path(t) -> (loc, target) for t in 0..1, keyed every 6 frames (smooth, no cuts inside)."""
    global f0
    co = cam(name, lens)
    for k in list(range(0, n, 6)) + [n - 1]:
        loc, tgt = path(ease(k / (n - 1))); aim(co, loc, tgt, f0 + k)
    shots.append(dict(name=name, kind="motion", start=f0, end=f0 + n - 1, ev=ev, xray=xray, cam=co)); f0 += n
def still(name, lens, loc, tgt, ev, xray=False):
    global f0
    co = cam(name, lens); aim(co, loc, tgt, f0)
    shots.append(dict(name=name, kind="still", start=f0, end=f0, ev=ev, xray=xray, cam=co)); f0 += 1
L = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

motion("m1_reception", 78, 35, lambda t: (L((0.4, -4.9, 1.5), (-0.7, -4.4, 1.5), t), (-5.2, -1.9, 1.05)), 0.25)
motion("m2_styling_slide", 78, 35, lambda t: (L((3.2, -4.6, 1.45), (3.2, -1.2, 1.45), t), L((6.6, -2.6, 1.1), (6.6, 0.8, 1.1), t)), -0.15)
motion("m3_yard_reveal", 120, 35, lambda t: (L((-5.0, 10.45, 3.5), (-2.6, 10.2, 1.3), t), L((-5.0, 7.2, 3.4), (-5.0, 7.2, 0.9), t)), -1.45)
c = Vector((-5.0, 7.2, 0.95)); R = 3.25
motion("m4_orbit", 180, 35, lambda t: ((c.x + R * math.cos(math.radians(55 + 70 * t)), c.y + R * math.sin(math.radians(55 + 70 * t)), 1.35), tuple(c)), -1.45)
motion("m5_xray_push", 200, 35, lambda t: (L((-6.5, -5.2, 1.65), (-3.6, -2.7, 1.8), t), (2.0, 1.5, 2.95)), -0.45, xray=True)
still("s01_basin", 50, (4.0, 3.55, 1.15), (4.8, 4.95, 0.85), -0.5)
still("s02_mirror", 50, (5.3, -2.4, 1.45), (6.85, -1.4, 1.35), -0.15)
still("s03_cassette", 50, (0.6, -1.7, 1.55), (0.0, -0.5, 2.78), -0.15)
still("s05_old_geysers", 45, (40.0, -3.3, 1.6), (40.0, 0.0, 1.75), -0.6)
still("s06_old_splitac", 45, (47.6, -3.2, 1.4), (46.5, 0.0, 0.55), -1.2)
still("s07_tank_band", 70, (1.3, 9.2, 1.55), (-0.9, 7.6, 1.4), -1.45)
still("s08_avitor_ports", 50, (-2.4, 8.7, 1.05), (-3.3, 7.2, 0.6), -1.45)
still("s09_wash_wide", 35, (2.25, 1.75, 1.45), (5.0, 5.0, 0.80), -0.5)
still("s10_avitor_pair", 50, (-2.0, 10.45, 1.3), (-5.0, 7.2, 1.0), -1.45)
still("s11_xray_ceiling", 35, (-6.5, -5.2, 1.65), (2.0, 1.5, 2.95), -0.45, xray=False)
shots[-1]["no_pendant"] = True
sc.frame_start, sc.frame_end = 1, f0 - 1

# ---- per-shot camera, exposure, x-ray (ceiling, pendant), pipe kicker, room light level: keys at both ends of each shot
ceil = [o for o in sc.objects if o.name.startswith(("False_Ceiling", "Ceiling_Light_", "Inst_Pendant", "Pendant_"))]
dim = [o for o in sc.objects if o.type == "LIGHT" and o.name.startswith(("Downlight_", "Film_Fill"))]
base = {o.name: o.data.energy for o in dim}
for s in shots:
    sc.timeline_markers.new(s["name"], frame=s["start"]).camera = s["cam"]
    for f in (s["start"], s["end"]):
        sc.view_settings.exposure = s["ev"]; sc.view_settings.keyframe_insert("exposure", frame=f)
        kicker.data.energy = 420.0 if s["xray"] else 0.0; kicker.data.keyframe_insert("energy", frame=f)
        for o in ceil:
            o.hide_render = s["xray"] or (s.get("no_pendant", False) and "Pendant" in o.name); o.keyframe_insert("hide_render", frame=f)
        for o in dim: o.data.energy = base[o.name] * (0.5 if s["xray"] else 1.0); o.data.keyframe_insert("energy", frame=f)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.cycles.adaptive_threshold = 0.05; sc.cycles.samples = 16
if os.environ.get("SET_RES"):
    sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ["SET_RES"].split("x")); sc.render.resolution_percentage = 100
sc.render.fps = 60
bpy.ops.file.pack_all()
out = os.environ.get("SET_BLEND", "/tmp/f05v3.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
json.dump([{k: v for k, v in s.items() if k != "cam"} for s in shots], open(os.path.join(os.path.dirname(out), "shots.json"), "w"), indent=1)
print(f"TEASER BUILT {out} frames 1-{f0 - 1} ({sum(s['end'] - s['start'] + 1 for s in shots)} frames, {len(shots)} shots)")
