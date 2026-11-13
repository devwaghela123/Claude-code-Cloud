"""AVITOR social style test "Heat, twice" (13 Nov): text-as-narrator edit built from our own 3D library (no stock, no
people). The world comes from concept_d_build (salon, alley, yard, real water); this adds 11 metaphor vignettes and the
hero shots. 45 fps. Rules: docs/TECHNICALS.md. Preflight fails the build on any issue.
   SET_RES=1280x720 SET_BLEND=/tmp/social.blend python social_build.py      (writes shots.json next to the blend)"""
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
FPS = 45; sc.render.fps = FPS
for o in list(sc.objects):                                   # this film is AVITOR's, not Enrich's: no fascia logo
    if o.name in ("Ext_Enrich_Logo",): bpy.data.objects.remove(o)

# ---------------------------------------------------------------- vignettes (metaphors), framed from their measured size
VG = bpy.data.collections.new("Vignettes"); sc.collection.children.link(VG)
def floor(x0, w=40.0, mat=None): return B.create_box_mesh(f"VG_Floor_{x0}", VG, (x0 - w / 2, -w / 2, -0.02), (x0 + w / 2, w / 2, 0.0), mat)
def wall(x0, w=14.0, h=4.0, mat=None): return B.create_box_mesh(f"Wall_VG_{x0}", VG, (x0 - w / 2, 0.0, 0.0), (x0 + w / 2, 0.25, h), mat)
def soft(name, loc, tgt, size, power, color=(1.0, 0.86, 0.72)): return V2.area(VG, name, loc, tgt, size, power, color, spread=80)
def place(asset, root, name, loc, rot=0.0):
    lib = bpy.data.collections.get("VGL_" + root) or B.load_component_collection(asset, root, "VGL_" + root)
    return B.instance_collection(VG, lib, name, loc, rot_z=rot)
concrete = M("M_VG_Concrete", (0.30, 0.29, 0.27, 1), roughness=0.9); tile = M("M_VG_Tile", (0.55, 0.53, 0.50, 1), roughness=0.25)
plaster = M("M_VG_Plaster", (0.44, 0.40, 0.36, 1), roughness=0.9); dark = M("M_VG_Studio", (0.04, 0.04, 0.045, 1), roughness=0.6)
V = {}
x = 100; floor(x, mat=concrete); V["roof_vrf"] = place("asm_regular_vrf", "STD_asm_regular_vrf__rooftop_vrf_refnet_tree", "Inst_VG_RoofVRF", (x, 0, 0.05))
x = 130; floor(x, mat=dark); V["thermal"] = place("fx_thermal", "STD_fx_thermal__ironbow_industrial_thermography", "Inst_VG_Thermal", (x, 0, 0))
soft("VG_Thermal_Key", (x - 2, -4, 3), (x, 0, 0.8), 2.0, 300)
x = 160; floor(x, mat=tile); wall(x, mat=tile)
V["geyser"] = place("geyser", "STD_geyser__vertical_25L", "Inst_Old_Geyser_VG", (x, 0.0, 1.75))
place("power_socket", "STD_power_socket__16A", "Inst_VG_Socket", (x + 0.5, 0.0, 1.35))
soft("VG_Geyser_Key", (x - 1.5, -2.5, 2.6), (x, 0, 1.6), 1.2, 160)
x = 190; floor(x, mat=plaster); wall(x, mat=plaster)
V["meter"] = place("db_meter", "STD_db_meter__home", "Inst_VG_Meter", (x, 0.0, 1.2))
soft("VG_Meter_Key", (x - 1.2, -2.0, 2.4), (x, 0, 1.4), 1.0, 120)
x = 220; floor(x, mat=concrete); V["boiler"] = place("asm_boiler_room", "STD_asm_boiler_room__gas_fired_duplex_boiler_plant", "Inst_VG_Boiler", (x, 0, 0))
soft("VG_Boiler_Key", (x - 3, -5, 4), (x, 0, 1.2), 3.0, 500)
x = 260; floor(x, w=80, mat=concrete); V["villa"] = place("villa", "STD_villa__contemporary_concrete_villa", "Inst_VG_Villa", (x, 0, 0))
x = 340; floor(x, w=90, mat=concrete); V["apartment"] = place("apartment_block", "STD_apartment_block__indian_midrise_4floor_balconies", "Inst_VG_Apartment", (x, 0, 0))
x = 420; floor(x, mat=tile); wall(x, mat=plaster)
V["hotel"] = place("hotel_bed", "STD_hotel_bed__luxury_hospitality", "Inst_VG_Hotel", (x, -1.2, 0))
soft("VG_Hotel_Key", (x - 2.5, -4, 2.6), (x, -1, 0.8), 2.0, 260)
x = 460; floor(x, w=60, mat=concrete); V["factory"] = place("shed_bay", "STD_shed_bay__standard_peb_tapered_portal", "Inst_VG_Shed", (x, 0, 0))
place("process_vessel", "STD_process_vessel__jacketed_mix_tank", "Inst_VG_Vessel", (x, 0, 0))
x = 520; floor(x, mat=tile); wall(x, mat=tile); V["kitchen"] = place("kitchen_line", "STD_kitchen_line__commercial_stainless_line", "Inst_VG_Kitchen", (x, -0.65, 0))
soft("VG_Kitchen_Key", (x - 2, -4, 2.8), (x, 0, 1.0), 2.5, 300)

def auto_frame(inst, lens=35.0, az=-25.0, el=8.0, margin=1.25, aim_z=0.45):
    """Camera that frames an instance from its measured AABB (front -Y side): (loc, target)."""
    bpy.context.view_layer.update(); a, b = V2.inst_aabb(inst); c = (a + b) / 2; size = b - a
    hf = 2 * math.atan(18.0 / lens); vf = 2 * math.atan(18.0 * 9 / 16 / lens)
    w = max(size.x, size.y); hgt = size.z
    dist = margin * max((w / 2) / math.tan(hf / 2), (hgt / 2) / math.tan(vf / 2)) + max(size.x, size.y) / 2
    t = Vector((c.x, c.y, a.z + hgt * aim_z)); azr, elr = math.radians(az), math.radians(el)
    d = Vector((math.sin(azr) * math.cos(elr), -math.cos(azr) * math.cos(elr), math.sin(elr)))
    loc = t + d * dist; loc.z = max(loc.z, 1.2)
    return tuple(loc), tuple(t)

# ---------------------------------------------------------------- shots (data). 45 fps; stills get their motion in the edit
def L3(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def still_of(key, lens=35.0, az=-25.0, el=8.0, margin=1.25):
    loc, tgt = auto_frame(V[key], lens, az, el, margin); return lambda t: (loc, tgt)
SHOTS = [  # name, frames, lens, path, exposure, dof, subject, frac, kind, xray
    ("m_xray_push", 144, 35, lambda t: (L3((-6.5, -5.2, 1.65), (-3.6, -2.7, 1.8), t), (2.0, 1.5, 2.95)), 0.6, None, None, None, "motion", True),
    ("m_orbit", 144, 40, lambda t: ((-3.0 + 7.1 * math.cos(math.radians(65 + 40 * t)), 7.3 + 7.1 * math.sin(math.radians(65 + 40 * t)), 1.45), (-3.4, 7.3, 1.0)), -0.55, None, "Inst_AVITOR_8TR_1", (0.25, 0.60), "motion", False),
    ("m_water", 54, 60, lambda t: (L3((4.25, 3.9, 1.22), (4.4, 4.1, 1.18), t), (4.82, 4.98, 0.92)), -0.45, (2.8, lambda t: 1.25), "FX_Water", (0.05, 0.70), "motion", False),
    ("m_wall_units", 54, 35, lambda t: (L3((55.3, -3.35, 1.35), (55.9, -3.25, 1.6), t), (61.5, -0.6, 2.9)), -0.3, None, "Inst_Alley_Split_11", (0.03, 0.35), "motion", False),
    ("s_roof_vrf", 1, 50, still_of("roof_vrf", 50, -35, 5, 0.75), -0.6, None, "Inst_VG_RoofVRF", (0.15, 1.0), "still", False),
    ("s_thermal", 1, 85, still_of("thermal", 85, -15, 6, 0.7), 0.0, None, "Inst_VG_Thermal", (0.20, 1.0), "still", False),
    ("s_geyser", 1, 85, lambda t: ((159.55, -1.35, 1.62), (160.0, 0.0, 1.62)), -1.1, (2.8, lambda t: 1.4), "Inst_Old_Geyser_VG", (0.15, 1.0), "still", False),
    ("s_meter", 1, 85, lambda t: ((189.6, -1.1, 1.45), (190.0, 0.0, 1.45)), -1.1, (2.8, lambda t: 1.15), "Inst_VG_Meter", (0.15, 1.0), "still", False),
    ("s_boiler", 1, 50, still_of("boiler", 50, -35, 4, 0.7), -0.4, None, "Inst_VG_Boiler", (0.20, 1.0), "still", False),
    ("t_villa", 1, 35, still_of("villa", 35, -40, 3, 0.75), -0.7, None, "Inst_VG_Villa", (0.20, 1.0), "still", False),
    ("t_apartment", 1, 35, still_of("apartment", 35, -35, 2, 0.7), -0.7, None, "Inst_VG_Apartment", (0.20, 1.0), "still", False),
    ("t_hotel", 1, 50, still_of("hotel", 50, -30, 10, 0.85), -1.0, None, "Inst_VG_Hotel", (0.10, 1.0), "still", False),
    ("t_factory", 1, 35, still_of("factory", 35, -35, 4, 0.75), -0.5, None, "Inst_VG_Shed", (0.20, 1.0), "still", False),
    ("t_kitchen", 1, 50, still_of("kitchen", 50, -25, 8, 0.85), -1.0, None, "Inst_VG_Kitchen", (0.15, 1.0), "still", False),
    ("t_salon", 1, 35, lambda t: ((-1.2, -2.6, 1.6), (4.5, 1.5, 1.4)), 0.85, None, None, None, "still", False),
    ("s_cassette", 1, 50, lambda t: ((3.3, -1.9, 1.45), (4.5, -0.5, 2.35)), 0.7, None, "Inst_Cassette_4", (0.05, 0.60), "still", False),
    ("s_tank_band", 1, 70, lambda t: ((1.6, 10.6, 1.55), (-0.9, 7.6, 1.4)), -0.55, None, "Inst_HWTank_500L", (0.30, 1.10), "still", False),
    ("s_ports", 1, 50, lambda t: ((-2.4, 8.7, 1.05), (-3.3, 7.2, 0.6)), -0.55, None, None, None, "still", False),
    ("s_hero", 1, 50, lambda t: ((-3.5, 15.6, 1.4), (-3.5, 7.3, 1.0)), -0.55, None, "Inst_AVITOR_8TR_1", (0.25, 0.60), "still", False),
]
def ease(t): return t * t * (3 - 2 * t)
cams = bpy.data.collections.new("SCams"); sc.collection.children.link(cams)
shots, f0 = [], 1
for name, n, lens, path, ev, dof, subj, frac, kind, xray in SHOTS:
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36.0
    if dof: cd.dof.use_dof = True; cd.dof.aperture_fstop = dof[0]
    co = bpy.data.objects.new(name, cd); cams.objects.link(co); co.rotation_mode = "QUATERNION"
    for k in sorted(set(list(range(0, n, 3)) + [n - 1])):
        u = k / max(1, n - 1); loc, tgt = path(u if name == "m_orbit" else ease(u))
        co.location = loc; co.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        co.keyframe_insert("location", frame=f0 + k); co.keyframe_insert("rotation_quaternion", frame=f0 + k)
        if dof: cd.dof.focus_distance = dof[1](u); cd.dof.keyframe_insert("focus_distance", frame=f0 + k)
    shots.append(dict(name=name, kind=kind, start=f0, end=f0 + n - 1, ev=ev, xray=xray, subject=subj, frac=frac, fps=FPS, cam=co)); f0 += n
sc.frame_start, sc.frame_end = 1, f0 - 1
kicker = bpy.data.objects["Film_Kicker_Pipes"]
ceil = [o for o in sc.objects if o.name.startswith(("False_Ceiling", "Ceiling_Light_", "Inst_Pendant", "Pendant_"))]
dim = [o for o in sc.objects if o.type == "LIGHT" and o.name.startswith(("Downlight_", "Film_Fill"))]
base = {o.name: o.data.energy for o in dim}
SHOW_ONLY = {"FX_Steam": {"m_water"}, "FX_Water": {"m_water"}}
for s in shots:
    sc.timeline_markers.new(s["name"], frame=s["start"]).camera = s["cam"]
    for f in (s["start"], s["end"]):
        sc.view_settings.exposure = s["ev"]; sc.view_settings.keyframe_insert("exposure", frame=f)
        kicker.data.energy = 420.0 if s["xray"] else 0.0; kicker.data.keyframe_insert("energy", frame=f)
        for o in ceil: o.hide_render = s["xray"]; o.keyframe_insert("hide_render", frame=f)
        for o in dim: o.data.energy = base[o.name] * (0.5 if s["xray"] else 1.0); o.data.keyframe_insert("energy", frame=f)
        for fx, allowed in SHOW_ONLY.items():
            ob = bpy.data.objects[fx]; ob.hide_render = s["name"] not in allowed; ob.keyframe_insert("hide_render", frame=f)

# ---------------------------------------------------------------- preflight (TECHNICALS 0, 3, 4)
ISSUES = V2.layout_check(sc) + V2.semantic_check(sc)
def members(name):
    o = bpy.data.objects[name]
    if o.instance_type == "COLLECTION" and o.instance_collection: return {x.name for x in o.instance_collection.all_objects}, o
    return {name}, o
for s in shots:
    if not s["subject"]: continue
    names, so = members(s["subject"])
    for f in sorted({s["start"], (s["start"] + s["end"]) // 2, s["end"]}):
        sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); cam = s["cam"]
        a, b = V2.inst_aabb(so) if so.instance_type == "COLLECTION" else V2.ob_aabb(so)
        ys = [world_to_camera_view(sc, cam, Vector((x, y, z))).y for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)]
        frac = max(0.0, min(1.0, max(ys)) - max(0.0, min(ys))); lo, hi = s["frac"]
        if not lo <= frac <= hi: ISSUES.append(f"SHOT {s['name']} f{f}: subject height {frac:.2f} outside {lo}-{hi}")
        tgt = (a + b) / 2; org = cam.matrix_world.translation.copy(); dv = tgt - org; o2, left = org.copy(), dv.length + 0.5
        for _ in range(8):
            hit, loc, nrm, idx, hob, mtx = sc.ray_cast(dg, o2, dv.normalized(), distance=left)
            if not hit or hob is None: break
            nm = hob.original.name
            if nm.startswith("FX_") or hob.original.hide_render: left -= (loc - o2).length + 0.01; o2 = loc + dv.normalized() * 0.01; continue
            if nm not in names and (loc - org).length < dv.length - 0.3: ISSUES.append(f"SHOT {s['name']} f{f}: blocked by {nm} at {(loc - org).length:.1f} m")
            break
print(f"SHOT CHECK: {len(shots)} shots, {sum(1 for i in ISSUES if i.startswith('SHOT'))} issue(s)")
for i in ISSUES:
    if i.startswith("SHOT"): print("  " + i)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.cycles.adaptive_threshold = 0.04; sc.cycles.samples = 32
if os.environ.get("SET_RES"):
    sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ["SET_RES"].split("x")); sc.render.resolution_percentage = 100
sc.frame_set(1)
if ISSUES and os.environ.get("ALLOW_ISSUES") != "1": raise SystemExit(f"PREFLIGHT FAILED: {len(ISSUES)} issue(s)")
bpy.ops.file.pack_all()
out = os.environ.get("SET_BLEND", "/tmp/social.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
json.dump([{k: v for k, v in s.items() if k != "cam"} for s in shots], open(os.path.join(os.path.dirname(out), "shots.json"), "w"), indent=1)
print(f"TEASER BUILT {out} frames 1-{f0 - 1} ({len(shots)} shots)")
