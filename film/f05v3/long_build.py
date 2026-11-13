"""Enrich v3, the long film (13 Nov): "A day at Enrich" rebuilt in the current world (set_salon v2 + concept D street, alley,
yard) with the new rules: no "close/shut" words or pictures, no sq-ft or rupee maths, configurations, after-sales, warm air,
an honest model line-up (the three modelled bodies, every one fully in frame). 60 fps. Script: docs/films/05_enrich_v3_long.md.
Shot lengths come from the recorded voice (render/results/f05v3/f05v3_long_vo/vo/vo.json), so picture and voice fit by design.
Camera rules (docs/research/2026-11-13_type_camera_slop.md): 28-35 mm spaces, 50 mm mediums, 60-85 mm details, eye height,
verticals kept vertical with lens shift (no tilt) on every space shot, walking-pace moves, no zooms.
   SET_RES=1280x720 SET_BLEND=/tmp/long.blend python long_build.py      (writes shots.json next to the blend; exit 1 on any issue)"""
import os, sys, json, math, importlib.util
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
REQUIRES = ["assets/standard", "assets/library/polyhaven", "film/brand", "film/models05v2/enrich_white.png",
            "print/stickers_v2/fonts", "film/f05v3"]
missing = [r for r in REQUIRES if not os.path.exists(os.path.join(ROOT, r))]
if missing: raise SystemExit(f"REQUIRES missing: {missing}")
os.environ["D_AS_LIBRARY"] = "1"
spec = importlib.util.spec_from_file_location("concept_d", os.path.join(HERE, "concept_d_build.py"))
CD = importlib.util.module_from_spec(spec); sys.modules["concept_d"] = CD; spec.loader.exec_module(CD)
B, V2, sc, M = CD.B, CD.V2, CD.sc, CD.M
FPS = 60; sc.render.fps = FPS
VO = json.load(open(os.environ.get("VO_JSON") or os.path.join(ROOT, "render/results/f05v3/f05v3_long_vo/vo/vo.json")))["durations"]

# ---------------------------------------------------------------- the terrace (x 600): a real Indian terrace install
TC = bpy.data.collections.new("Terrace"); sc.collection.children.link(TC)
mosaic = M("M_T_Mosaic", (0.52, 0.50, 0.47, 1), roughness=0.35); sand = M("M_T_Sandstone", (0.55, 0.47, 0.39, 1), roughness=0.85)
coping = M("M_T_Coping", (0.62, 0.60, 0.57, 1), roughness=0.7)
B.create_box_mesh("T_Deck", TC, (592.0, -8.0, -0.02), (608.0, 6.0, 0.0), mosaic)
B.create_box_mesh("T_Penthouse", TC, (595.0, 3.6, 0.0), (606.0, 6.0, 3.1), sand)          # stairhead wall the pipes enter
B.create_box_mesh("T_Penthouse_Coping", TC, (594.9, 3.55, 3.1), (606.1, 6.05, 3.22), coping)
for k, x in enumerate(range(593, 608, 2)):                                                  # parapet: front edge only
    B.create_box_mesh(f"T_Parapet_{k}", TC, (x - 1.0, -8.0, 0.0), (x + 1.0, -7.77, 1.05), sand)
    B.create_box_mesh(f"T_Parapet_Coping_{k}", TC, (x - 1.0, -8.06, 1.05), (x + 1.0, -7.71, 1.12), coping)
yd = B.load_component_collection("asm_avitor_yard", "STD_asm_avitor_yard__standard_5tr_300l_yard", "Lib_YardAsm5")
t_inst = B.instance_collection(TC, yd, "Inst_Terrace_AVITOR", (600.0, 0.0, 0.0))
bpy.context.view_layer.update(); a, b = V2.inst_aabb(t_inst); t_inst.location.y += 3.6 - b.y; t_inst.location.x += 600.0 - (a.x + b.x) / 2
ot = B.load_component_collection("overhead_tank", "STD_overhead_tank__tank_1000L_white", "Lib_OvhTank")
B.instance_collection(TC, ot, "Inst_Terrace_OverheadTank", (604.6, 1.6, 0.0))

# ---------------------------------------------------------------- the line-up studio (x 700): 3, 5, 8 TR, the bodies we have measured
LU = bpy.data.collections.new("Lineup"); sc.collection.children.link(LU)
stud = M("M_L_Floor", (0.055, 0.055, 0.06, 1), roughness=0.45); wallm = M("M_L_Wall", (0.035, 0.035, 0.04, 1), roughness=0.8)
plin = M("M_L_Plinth", (0.16, 0.16, 0.17, 1), roughness=0.35)
B.create_box_mesh("L_Floor", LU, (685.0, -15.0, -0.02), (715.0, 12.0, 0.0), stud)
B.create_box_mesh("Wall_L_Back", LU, (685.0, 9.0, 0.0), (715.0, 9.3, 8.0), wallm)
AV = {}
# seven models on an arc around the camera (equal distance = fair sizes). 3/5/8 TR are the measured bodies; 10-20 TR use the
# 8 TR body scaled (real dimensions not on file): the edit marks them "shown for illustration".
CTR, R = Vector((700.0, -7.6, 0.0)), 13.0             # the camera stands at the arc centre
MODELS = [("3", "STD_avitor__3tr_closed", 1.0), ("5", "STD_avitor__5tr_closed", 1.0), ("8", "STD_avitor__8tr_closed", 1.0),
          ("10", "STD_avitor__8tr_closed", 1.07), ("12", "STD_avitor__8tr_closed", 1.14), ("16", "STD_avitor__8tr_closed", 1.25), ("20", "STD_avitor__8tr_closed", 1.36)]
WID = [0.99, 0.99, 1.25] + [1.25 * m[2] for m in MODELS[3:]]
arc = sum(WID) + 0.35 * 6; ang = -arc / 2 / R; CAMC = Vector((700.0, -7.6, 1.0))
for k, (tr, root, scl) in enumerate(MODELS):
    ang += WID[k] / 2 / R; a_ = ang; ang += (WID[k] / 2 + 0.35) / R
    lib = bpy.data.collections.get("Lib_L_" + root.split("__")[1]) or B.load_component_collection("avitor", root, "Lib_L_" + root.split("__")[1])
    p = CTR + Vector((R * math.sin(a_), R * math.cos(a_), 0.0))
    d = (CAMC - p); rz = math.atan2(-d.x, d.y) + math.pi
    hw = WID[k] / 2 + 0.25
    B.create_box_mesh(f"L_Plinth_{k}", LU, (p.x - hw, p.y - 0.5, 0.0), (p.x + hw, p.y + 0.5, 0.14), plin)
    o = B.instance_collection(LU, lib, f"Inst_Lineup_{tr}TR", (p.x, p.y, 0.14), rot_z=rz); o.scale = (scl, scl, scl); AV[k] = o
    V2.area(LU, f"L_Top_{k}", (p.x, p.y - 0.6, 4.4), (p.x, p.y, 0.8), 1.5, 150, (1.0, 0.95, 0.88), spread=60)
V2.area(LU, "L_Key", (694.0, -3.0, 4.5), (700.0, 5.0, 0.9), 5.0, 1100, (1.0, 0.93, 0.84), spread=80)
V2.area(LU, "L_Rim", (706.0, 8.6, 3.6), (700.0, 5.0, 1.0), 4.0, 700, (0.85, 0.92, 1.0), spread=70)

# ---------------------------------------------------------------- shots: (name, voice lines, min s, lens, path, ev, dof, subject, frac, level, xray, pins, show)
def L3(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def orbit(c, r, a0, a1, z, tgt):
    return lambda t: ((c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * t)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * t)), z), tgt)
CAS = sorted([o.name for o in sc.objects if o.name.startswith("Inst_Cassette_")])
SPL = sorted([o.name for o in sc.objects if o.name.startswith("Inst_Alley_Split_")])
SHOTS = [
    ("o1_water", ["a01"], 4.2, 60, lambda t: (L3((4.25, 3.9, 1.22), (4.33, 4.0, 1.20), t), (4.82, 4.98, 0.92)), -0.45, (2.8, 1.25), "FX_Water", (0.05, 0.70), False, False, [], {"FX_Water", "FX_Steam"}),
    ("o2_cassette", ["a02"], 4.6, 50, lambda t: (L3((3.2, -2.0, 1.45), (3.45, -1.75, 1.45), t), (4.5, -0.5, 2.35)), 0.7, None, "Inst_Cassette_4", (0.05, 0.60), False, False, ["Inst_Cassette_4"], set()),
    ("o3_street", ["a03"], 7.0, 35, lambda t: (L3((1.3, -17.5, 1.6), (1.0, -15.7, 1.6), t), (0.8, -5.6, 2.7)), -0.6, None, "Ext_Enrich_Logo", (0.04, 0.25), True, False, [], set()),
    ("day_glide", ["a04"], 7.5, 32, lambda t: (L3((-1.0, -3.7, 1.5), (-0.1, -2.4, 1.5), t), L3((4.0, 2.0, 1.4), (4.0, 3.0, 1.4), t)), 0.85, None, None, None, True, False, [], set()),
    ("ow_alley", ["a05", "a06"], 7.0, 35, lambda t: (L3((55.2, -3.4, 1.4), (56.3, -3.25, 1.4), t), (61.5, -0.6, 2.7)), -0.3, None, "Inst_Alley_Split_11", (0.03, 0.35), True, False, SPL, set()),
    ("meet_orbit", ["a09", "a10"], 9.0, 40, orbit((-3.0, 7.3), 7.1, 62, 98, 1.45, (-3.4, 7.3, 1.0)), -0.55, None, "Inst_AVITOR_8TR_1", (0.20, 0.60), True, False, ["Inst_AVITOR_8TR_1", "Inst_HWTank_500L"], set()),
    ("g_pipes", ["a13"], 5.5, 35, lambda t: (L3((-0.6, 10.2, 1.35), (-1.3, 9.6, 1.35), t), (-2.6, 6.0, 0.9)), -0.5, None, None, None, True, False, [], set()),
    ("fit_yard", ["a14"], 4.2, 50, lambda t: (L3((-3.5, 15.9, 1.4), (-3.5, 15.4, 1.4), t), (-3.5, 7.3, 1.0)), -0.55, None, "Inst_AVITOR_8TR_1", (0.25, 0.60), True, False, ["Inst_AVITOR_8TR_1"], set()),
    ("fit_xray_blue", ["a15"], 6.5, 35, lambda t: (L3((-6.5, -5.2, 1.65), (-4.9, -3.8, 1.72), t), (2.0, 1.5, 2.95)), 0.6, None, None, None, True, True, [], set()),
    ("fit_xray_red", ["a16"], 5.0, 35, lambda t: (L3((0.4, 0.4, 1.75), (1.0, 1.3, 1.75), t), (4.5, 5.0, 2.1)), 0.6, None, None, None, True, True, [], set()),
    ("c_terrace", ["a17", "a18"], 7.5, 32, lambda t: (L3((597.4, -3.9, 1.6), (598.3, -4.1, 1.6), t), L3((600.0, 2.6, 1.2), (600.4, 2.6, 1.2), t)), -1.3, None, "Inst_Terrace_AVITOR", (0.15, 0.65), True, False, ["Inst_Terrace_AVITOR"], set()),
    ("c_pair", ["a19"], 4.5, 35, lambda t: (L3((-6.2, 16.6, 1.6), (-5.6, 16.7, 1.6), t), (-5.0, 7.2, 1.0)), -0.55, None, "Inst_AVITOR_8TR_2", (0.12, 0.45), True, False, ["Inst_AVITOR_8TR_1", "Inst_AVITOR_8TR_2"], set()),
    ("r_glide", ["a21", "a22"], 6.5, 50, lambda t: (L3((-4.15, -3.35, 1.25), (-4.15, -2.8, 1.25), t), L3((1.6, -2.0, 1.2), (1.6, -1.45, 1.2), t)), 1.2, (2.8, 5.8), "Inst_Station_Island_2", (0.25, 0.90), True, False, [], set()),
    ("r_water", ["a23", "a24"], 8.5, 60, lambda t: (L3((4.0, 3.5, 1.25), (4.18, 3.72, 1.22), t), (4.82, 4.98, 0.92)), -0.45, (2.8, 1.45), "FX_Water", (0.05, 0.70), False, False, [], {"FX_Water", "FX_Steam"}),
    ("w_salon", ["a25"], 7.5, 32, lambda t: (L3((2.6, -3.8, 1.5), (1.7, -3.1, 1.5), t), L3((-2.0, 2.0, 1.4), (-2.4, 2.4, 1.4), t)), 0.6, None, None, None, True, False, CAS, set()),
    ("safe", ["a30", "a31"], 8.5, 35, lambda t: (L3((-1.2, -2.6, 1.6), (-0.85, -2.1, 1.6), t), (4.5, 1.5, 2.0)), 0.85, None, None, None, True, False, CAS, set()),
    ("svc_ports", ["a32", "a33"], 8.0, 50, lambda t: (L3((-2.3, 8.8, 1.05), (-2.6, 8.55, 1.05), t), (-3.3, 7.2, 0.6)), -0.55, None, None, None, False, False, [], set()),
    ("sizes", ["a34"], 7.5, 28, lambda t: (L3((699.8, -8.0, 1.0), (700.2, -7.7, 1.0), t), L3((699.85, 5.4, 1.0), (700.15, 5.4, 1.0), t)), -0.5, None, None, None, True, False, ["Inst_Lineup_3TR", "Inst_Lineup_5TR", "Inst_Lineup_8TR", "Inst_Lineup_10TR", "Inst_Lineup_12TR", "Inst_Lineup_16TR", "Inst_Lineup_20TR"], set()),
    ("end_pull", ["a35"], 9.0, 35, lambda t: (L3((1.0, -15.7, 1.6), (1.4, -18.6, 1.7), t), (0.8, -5.6, 2.6)), -0.6, None, "Ext_Enrich_Logo", (0.03, 0.25), True, False, [], set()),
]
LEAD, GAP, TAIL = 0.55, 0.45, 0.75
def secs(lines, mn): return max(mn, LEAD + sum(VO[k] for k in lines) + GAP * (len(lines) - 1) + TAIL)
def ease(t): return t * t * (3 - 2 * t)
cams = bpy.data.collections.new("LCams"); sc.collection.children.link(cams)
shots, f0, ISSUES = [], 1, []
for name, lines, mn, lens, path, ev, dof, subj, frac, level, xray, pins, show in SHOTS:
    n = int(round(secs(lines, mn) * FPS))
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36.0
    if dof: cd.dof.use_dof = True; cd.dof.aperture_fstop = dof[0]; cd.dof.focus_distance = dof[1]
    co = bpy.data.objects.new(name, cd); cams.objects.link(co); co.rotation_mode = "QUATERNION"
    for k in sorted(set(list(range(0, n, 4)) + [n - 1])):
        u = k / max(1, n - 1); loc, tgt = path(u if name in ("meet_orbit", "sizes") else ease(u)); loc, tgt = Vector(loc), Vector(tgt)
        dv = tgt - loc
        if level:                                     # keep verticals vertical: look level, frame up/down with lens shift
            h = Vector((dv.x, dv.y, 0.0)); pitch = math.atan2(dv.z, h.length)
            co.rotation_quaternion = h.to_track_quat("-Z", "Y"); cd.shift_y = max(-0.35, min(0.35, lens * math.tan(pitch) / 36.0))
        else:
            co.rotation_quaternion = dv.to_track_quat("-Z", "Y"); cd.shift_y = 0.0
        co.location = loc
        co.keyframe_insert("location", frame=f0 + k); co.keyframe_insert("rotation_quaternion", frame=f0 + k); cd.keyframe_insert("shift_y", frame=f0 + k)
    shots.append(dict(name=name, kind="motion", start=f0, end=f0 + n - 1, ev=ev, xray=xray, subject=subj, frac=frac, fps=FPS, lines=lines,
                      pins_of=pins, show=sorted(show), cam=co)); f0 += n
sc.frame_start, sc.frame_end = 1, f0 - 1

# ---------------------------------------------------------------- per-shot state, keyed at both ends of every shot
kicker = bpy.data.objects["Film_Kicker_Pipes"]
ceil = [o for o in sc.objects if o.name.startswith(("False_Ceiling", "Ceiling_Light_", "Inst_Pendant", "Pendant_"))]
dim = [o for o in sc.objects if o.type == "LIGHT" and o.name.startswith(("Downlight_", "Film_Fill"))]
base = {o.name: o.data.energy for o in dim}
FX = [o for o in ("FX_Water", "FX_Steam") if o in bpy.data.objects]
for s in shots:
    sc.timeline_markers.new(s["name"], frame=s["start"]).camera = s["cam"]
    for f in (s["start"], s["end"]):
        sc.view_settings.exposure = s["ev"]; sc.view_settings.keyframe_insert("exposure", frame=f)
        kicker.data.energy = 420.0 if s["xray"] else 0.0; kicker.data.keyframe_insert("energy", frame=f)
        for o in ceil: o.hide_render = s["xray"]; o.keyframe_insert("hide_render", frame=f)
        for o in dim: o.data.energy = base[o.name] * (0.5 if s["xray"] else 1.0); o.data.keyframe_insert("energy", frame=f)
        for fx in FX: ob = bpy.data.objects[fx]; ob.hide_render = fx not in s["show"]; ob.keyframe_insert("hide_render", frame=f)

# ---------------------------------------------------------------- preflight: layout + semantic + per-shot subject + line-up fully in frame
ISSUES += V2.layout_check(sc) + V2.semantic_check(sc)
def box_of(o): return V2.inst_aabb(o) if (o.instance_type == "COLLECTION" and o.instance_collection) else V2.ob_aabb(o)
def members(name):
    o = bpy.data.objects[name]
    if o.instance_type == "COLLECTION" and o.instance_collection: return {x.name for x in o.instance_collection.all_objects}, o
    return {name}, o
def proj(cam, p): v = world_to_camera_view(sc, cam, p); return v.x, v.y, v.z
for s in shots:
    cam = s["cam"]; checks = sorted({s["start"], (s["start"] + s["end"]) // 2, s["end"]})
    if s["name"] == "sizes": checks = list(range(s["start"], s["end"] + 1, 20)) + [s["end"]]
    if os.environ.get("ONLY") and s["name"] not in os.environ["ONLY"].split(","): continue
    for f in checks:
        sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        if s["name"] == "sizes":                      # every unit fully inside the frame, with a 5 % side margin, at every checked frame
            for nm in s["pins_of"]:
                a, b = box_of(bpy.data.objects[nm])
                for c in (Vector((x, y, z)) for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)):
                    x, y, z = proj(cam, c)
                    if not (0.05 <= x <= 0.95 and 0.08 <= y <= 0.92): ISSUES.append(f"SHOT sizes f{f}: {nm} leaves the frame ({x:.2f}, {y:.2f})"); break
        if not s["subject"]: continue
        names, so = members(s["subject"]); a, b = box_of(so)
        ys = [proj(cam, Vector((x, y, z)))[1] for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)]
        frac = max(0.0, min(1.0, max(ys)) - max(0.0, min(ys))); lo, hi = s["frac"]
        if not lo <= frac <= hi: ISSUES.append(f"SHOT {s['name']} f{f}: subject {s['subject']} height {frac:.2f} outside {lo}-{hi}")
        tgt = (a + b) / 2; org = cam.matrix_world.translation.copy(); dv = tgt - org; o2, left = org.copy(), dv.length + 0.5
        for _ in range(8):
            hit, loc, nrm, idx, hob, mtx = sc.ray_cast(dg, o2, dv.normalized(), distance=left)
            if not hit or hob is None: break
            nm = hob.original.name
            if nm.startswith("FX_") or hob.original.hide_render: left -= (loc - o2).length + 0.01; o2 = loc + dv.normalized() * 0.01; continue
            if nm not in names and (loc - org).length < dv.length - 0.3: ISSUES.append(f"SHOT {s['name']} f{f}: subject blocked by {nm} at {(loc - org).length:.1f} m")
            break
print(f"SHOT CHECK: {len(shots)} shots, {sum(1 for i in ISSUES if i.startswith('SHOT'))} issue(s)")
for i in ISSUES: print("  " + i)

# ---------------------------------------------------------------- pins for the type layer: 2D centre-top of named objects, every 2nd frame
for s in shots:
    s["pins"] = {}
    for nm in s["pins_of"]:
        o = bpy.data.objects[nm]; tr = []
        for f in range(s["start"], s["end"] + 1, 2):
            sc.frame_set(f); a, b = box_of(o); c = Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, b.z))
            x, y, z = proj(s["cam"], c); tr.append([round(x * 1280, 1), round((1 - y) * 720, 1), round(z, 2)])
        s["pins"][nm] = tr
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.cycles.adaptive_threshold = 0.05; sc.cycles.samples = 16
if os.environ.get("QUALITY") == "final":               # v4 final settings (rule 3b): 64 spp adaptive, albedo+normal denoise, 1/4 shutter
    sc.render.motion_blur_shutter = 0.25; sc.cycles.adaptive_threshold = 0.02; sc.cycles.samples = 64
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"; sc.cycles.denoising_prefilter = "ACCURATE"; sc.cycles.denoising_quality = "HIGH"
if os.environ.get("SET_RES"):
    sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ["SET_RES"].split("x")); sc.render.resolution_percentage = 100
sc.frame_set(1)
out = os.environ.get("SET_BLEND", "/tmp/long.blend")
os.makedirs(os.path.dirname(out), exist_ok=True)
if os.environ.get("PREVIS"):                          # local previs: first / middle / last frame of every shot, small and fast
    pv = os.environ["PREVIS"]; os.makedirs(pv, exist_ok=True)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 384, 216, 100
    sc.cycles.samples = 6; sc.cycles.use_denoising = True; sc.render.use_motion_blur = False
    for s in shots:
        for tag, f in (("a", s["start"]), ("b", (s["start"] + s["end"]) // 2), ("c", s["end"])):
            sc.frame_set(f); sc.camera = s["cam"]; sc.render.filepath = f"{pv}/{s['name']}_{tag}.jpg"; sc.render.image_settings.file_format = "JPEG"
            bpy.ops.render.render(write_still=True)
    print("PREVIS DONE", pv)
json.dump([{k: v for k, v in s.items() if k != "cam"} for s in shots], open(os.path.join(os.path.dirname(out), "shots.json"), "w"), indent=1)
if ISSUES and os.environ.get("ALLOW_ISSUES") != "1": raise SystemExit(f"PREFLIGHT FAILED: {len(ISSUES)} issue(s)")
if os.environ.get("NO_SAVE") != "1":
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print(f"LONG BUILT {out} frames 1-{f0 - 1} ({len(shots)} shots, {(f0 - 1) / FPS:.1f} s)")
