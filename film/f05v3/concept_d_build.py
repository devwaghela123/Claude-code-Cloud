"""Enrich v3 concept D v2 (13 Nov): "Front of house, back of house". Fixes the v1 proof (docs/films/05_enrich_v3_concept_D.md
review): no line/tube air FX, double-sided island, real water + steam at the basin, dressed wash zone, centred staff
door, a real alley with wall-mounted units, open piping in the close. Rules: docs/TECHNICALS.md.
   SET_RES=1280x720 SET_BLEND=/tmp/f05v3_d.blend python concept_d_build.py      (writes shots.json next to the blend)
Fails (exit 1) on any layout / semantic / shot issue."""
import os, sys, json, math, importlib.util
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
REQUIRES = ["assets/standard", "assets/library/polyhaven", "film/brand", "film/models05v2/enrich_white.png",
            "print/stickers_v2/fonts", "film/f05v3"]
missing = [r for r in REQUIRES if not os.path.exists(os.path.join(ROOT, r))]
if missing: raise SystemExit(f"REQUIRES missing: {missing}")
SET = os.path.join(ROOT, "assets", "standard", "set_salon")
def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
B = mod("set_build", os.path.join(SET, "build.py")); V2 = mod("salon_v2", os.path.join(SET, "salon_v2.py"))
sc = B.build_salon_scene(variant_idx=0)
FPS = 30; sc.render.fps = FPS
M = B.make_pbr_material
ISSUES = []

# ---------------------------------------------------------------- reset the proof animation and cameras
sc.timeline_markers.clear()
for o in list(sc.objects):
    if o.animation_data: o.animation_data_clear()
    if o.type == "LIGHT" and o.data.animation_data: o.data.animation_data_clear()
    if o.type == "CAMERA": bpy.data.objects.remove(o)
if sc.animation_data: sc.animation_data_clear()
for o in sc.objects:
    if o.name.startswith(("False_Ceiling", "Ceiling_Light_", "Inst_Pendant")): o.hide_render = False
kicker = bpy.data.objects["Film_Kicker_Pipes"]; kicker.data.energy = 0.0
D = bpy.data.collections.new("ConceptD"); sc.collection.children.link(D)

# ---------------------------------------------------------------- scoped material overrides (asset/material, logged)
def override(lib_name, mat_prefix, fn):
    lib = bpy.data.collections[lib_name]
    for o in lib.all_objects:
        for slot in getattr(o, "material_slots", []):
            if slot.material and slot.material.name.startswith(mat_prefix): fn(slot.material.node_tree.nodes["Principled BSDF"])
def halo_soft(b): b.inputs["Emission Strength"].default_value = min(b.inputs["Emission Strength"].default_value, 2.5)
def panel_dark(b):
    b.inputs["Base Color"].default_value = (0.06, 0.05, 0.045, 1); b.inputs["Emission Color"].default_value = (1.0, 0.78, 0.55, 1)
    b.inputs["Emission Strength"].default_value = 0.6
for lib in ("Lib_StylingStation", "Lib_StylingIsland"):
    override(lib, "led_halo_warm", halo_soft); override(lib, "led_backlight_diffuse", panel_dark)

# ---------------------------------------------------------------- golden hour
sun = bpy.data.objects["Sun"]; az, el = math.radians(250), math.radians(14)
d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
sun.rotation_quaternion = (-d).to_track_quat("-Z", "Y"); sun.data.energy = 2.6; sun.data.color = (1.0, 0.70, 0.44)
sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

# ---------------------------------------------------------------- street side
B.create_box_mesh("Ext_Pavement", D, (-12.0, -9.0, -0.02), (12.0, -5.7, 0.12), M("M_Pavement", (0.36, 0.34, 0.31, 1), roughness=0.85))
B.create_box_mesh("Ext_Road", D, (-30.0, -22.0, -0.04), (30.0, -9.0, 0.0), M("M_Asphalt", (0.07, 0.07, 0.075, 1), roughness=0.75))
B.create_box_mesh("Ext_Kerb", D, (-12.0, -9.1, 0.0), (12.0, -8.95, 0.14), M("M_Kerb", (0.5, 0.49, 0.46, 1), roughness=0.8))
B.create_box_mesh("Ext_Facade_Upper", D, (-7.4, -5.85, 3.25), (7.4, -5.5, 8.0), M("M_Facade", (0.62, 0.55, 0.46, 1), roughness=0.9))
B.create_box_mesh("Ext_Fascia", D, (-4.1, -5.95, 3.25), (7.1, -5.85, 4.05), M("M_Fascia", (0.03, 0.03, 0.035, 1), roughness=0.4))
logo = bpy.data.images.load(os.path.join(ROOT, "film", "models05v2", "enrich_white.png")); logo.pack()
lm = bpy.data.materials.new("M_Enrich_Logo"); lm.use_nodes = True; nt = lm.node_tree; bs = nt.nodes["Principled BSDF"]
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = logo
nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); nt.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
bs.inputs["Emission Strength"].default_value = 3.0
lw = 3.2; lh = lw * logo.size[1] / max(1, logo.size[0])
bpy.ops.mesh.primitive_plane_add(size=1, location=(1.5, -5.97, 3.65), rotation=(math.pi / 2, 0, 0))
lp = bpy.context.active_object; lp.name = "Ext_Enrich_Logo"; lp.scale = (lw, lh, 1); lp.data.materials.append(lm)
for c in lp.users_collection: c.objects.unlink(lp)
D.objects.link(lp)
win = B.load_component_collection("window_unit", "STD_window_unit__fixed_picture", "Lib_Window")
for i, x in enumerate((-4.5, -0.5, 3.5)): B.instance_collection(D, win, f"Inst_Ext_Window_{i}", (x, -5.86, 5.0))
lamp = B.load_component_collection("street_kit", "STD_street_kit__modern_led_streetlamp_bench_bollards", "Lib_StreetLamp")
B.instance_collection(D, lamp, "Inst_Ext_StreetLamp", (6.9, -8.2, 0.12))
scoot = B.load_component_collection("dress_outdoor", "STD_dress_outdoor__indian_electric_scooter_and_bicycle", "Lib_Scooter")
B.instance_collection(D, scoot, "Inst_Ext_Scooter", (-1.6, -7.6, 0.12), rot_z=math.radians(15))
areca = B.load_component_collection("dress_plants", "STD_dress_plants__areca_palm_brass_planter", "Lib_Areca")
for i, x in enumerate((-4.6, 7.0)): B.instance_collection(D, areca, f"Inst_Ext_Areca_{i}", (x, -6.3, 0.12))
for i, x in enumerate((-2.0, 1.5, 5.0)):
    L = bpy.data.lights.new(f"Ext_Soffit_{i}", "SPOT"); L.energy = 120; L.color = V2.WARM; L.spot_size = math.radians(70); L.spot_blend = 0.6
    o = bpy.data.objects.new(f"Ext_Soffit_{i}", L); o.location = (x, -6.2, 3.2); D.objects.link(o)

# ---------------------------------------------------------------- wash zone: dressed, real water and steam at basin 2
backbar = bpy.data.collections["Lib_Backbar"]
B.instance_collection(D, backbar, "Inst_Backbar_2", (3.9, 5.15, 0.0))
bw2 = bpy.data.objects["Inst_Backwash_2"]
spout = V2.part_world(bw2, "faucet_nickel_spout"); bowl = V2.part_world(bw2, "basin_white_gloss_drain_flange") + Vector((0, 0, 0.03))
water = V2.water_stream(B, D, spout + Vector((0, -0.02, -0.01)), bowl)
steam = V2.volume_box(D, "FX_Steam", bowl + Vector((0, -0.05, 0.16)), (0.26, 0.22, 0.24), 2.0, (1.0, 1.0, 1.0), fade_up=True)

# cool air is NOT drawn: two volumetric attempts at proof samples failed (invisible, then blotchy). TECHNICALS section 6.

# ---------------------------------------------------------------- staff door: hinged, plaque, lit corridor behind
old = bpy.data.objects.get("Door_MEP_Service")
if old: bpy.data.objects.remove(old)        # replaced, so removed (a hidden object still blocks rays and confuses checks)
bpy.ops.mesh.primitive_cube_add(size=1); door = bpy.context.active_object; door.name = "Door_Staff"
for v in door.data.vertices: v.co.x = (v.co.x + 0.5) * 0.9; v.co.y *= 0.05; v.co.z = (v.co.z + 0.5) * 2.1
door.location = (-3.45, 1.56, 0.0); door.data.materials.append(M("M_Door_Walnut", (0.20, 0.12, 0.07, 1), roughness=0.45))
for c in door.users_collection: c.objects.unlink(door)
D.objects.link(door)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.14, location=(0.78, -0.05, 1.02), rotation=(0, math.pi / 2, 0))
h = bpy.context.active_object; h.name = "Door_Handle"; h.data.materials.append(M("M_Handle", (0.8, 0.8, 0.8, 1), metallic=1.0, roughness=0.25))
for c in h.users_collection: c.objects.unlink(h)
D.objects.link(h); h.parent = door
B.create_box_mesh("Door_Plaque", D, (-4.05, 1.495, 1.42), (-3.65, 1.50, 1.58), M("M_Plaque", (0.06, 0.06, 0.065, 1), roughness=0.4))
bpy.ops.object.text_add(location=(-3.85, 1.493, 1.50), rotation=(math.pi / 2, 0, 0)); tt = bpy.context.active_object
tt.name = "Door_Plaque_Text"; tt.data.body = "STAFF ONLY"; tt.data.align_x = "CENTER"; tt.data.align_y = "CENTER"; tt.data.size = 0.045
tt.data.materials.append(M("M_PlaqueText", (0.9, 0.9, 0.88, 1), roughness=0.4))
for c in tt.users_collection: c.objects.unlink(tt)
D.objects.link(tt)
L = bpy.data.lights.new("Door_Back_Glow", "AREA"); L.energy = 160; L.color = (0.75, 0.85, 1.0); L.size = 0.8
o = bpy.data.objects.new("Door_Back_Glow", L); o.location = (-3.0, 2.6, 1.6); o.rotation_euler = (math.radians(90), 0, math.pi); D.objects.link(o)

# ---------------------------------------------------------------- the regular way: a real back alley (x 54..68)
A = bpy.data.collections.new("Alley"); sc.collection.children.link(A)
plaster = M("M_Alley_Plaster", (0.46, 0.43, 0.39, 1), roughness=0.92)
B.create_box_mesh("Alley_Wall", A, (50.0, 0.0, 0.0), (82.0, 0.3, 9.5), plaster)
B.create_box_mesh("Alley_Wall_Opposite", A, (50.0, -4.1, 0.0), (82.0, -3.8, 9.5), M("M_Alley_Plaster2", (0.40, 0.38, 0.35, 1), roughness=0.92))
B.create_box_mesh("Alley_Ground", A, (50.0, -3.8, -0.02), (82.0, 0.0, 0.0), M("M_Alley_Concrete", (0.25, 0.24, 0.22, 1), roughness=0.95))
B.create_box_mesh("Alley_Puddle", A, (59.4, -2.6, 0.0), (61.0, -1.9, 0.003), M("M_Puddle", (0.02, 0.02, 0.025, 1), roughness=0.03))
awin = B.load_component_collection("window_unit", "STD_window_unit__sliding_2track", "Lib_AlleyWindow")
spl = B.load_component_collection("split_outdoor", "STD_split_outdoor__1p5tr", "Lib_Split")
blk = M("M_Copper_Insul", (0.05, 0.05, 0.05, 1), roughness=0.8); drn = M("M_Drain_Grey", (0.55, 0.55, 0.56, 1), roughness=0.5)
stain = M("M_Stain", (0.30, 0.27, 0.22, 1), roughness=0.95)
for col, x in enumerate((56.0, 59.0, 62.0)):
    for row, zc in enumerate((1.25, 4.15, 7.05)):               # a unit on its bracket under every window (origin = bracket centre)
        B.instance_collection(A, spl, f"Inst_Alley_Split_{col}{row}", (x, -0.25, zc))
        if row: B.instance_collection(A, awin, f"Inst_Alley_Window_{col}{row}", (x, -0.01, zc - 1.45))
        B.create_pipe(f"Alley_Copper_{col}{row}", A, [Vector((x + 0.47, -0.12, zc)), Vector((x + 0.62, -0.12, zc)), Vector((x + 0.62, -0.06, zc + 0.9)), Vector((x + 0.62, 0.0, zc + 0.9))], 0.02, blk)
        B.create_pipe(f"Alley_Drain_{col}{row}", A, [Vector((x - 0.30, -0.10, zc - 0.43)), Vector((x - 0.30, -0.04, zc - 0.55)), Vector((x - 0.30, -0.04, 0.02))], 0.008, drn)
        B.create_box_mesh(f"Alley_Stain_{col}{row}", A, (x - 0.38, -0.002, max(0.0, zc - 1.6)), (x - 0.22, 0.0, zc - 0.45), stain)
vrf = B.load_component_collection("asm_regular_vrf", "STD_asm_regular_vrf__multi_module_vrf_manifold", "Lib_VRF")
B.instance_collection(A, vrf, "Inst_Alley_VRF", (65.0, -1.3, 0.05))   # asset feet sit 5 cm below its origin (asset note)
util = B.load_component_collection("dress_outdoor", "STD_dress_outdoor__service_yard_utility_cluster", "Lib_Utility")
B.instance_collection(A, util, "Inst_Alley_Utility", (57.6, -3.25, 0.0), rot_z=math.pi)
for i, x in enumerate((57.5, 60.5)):
    L = bpy.data.lights.new(f"Alley_Bulkhead_{i}", "POINT"); L.energy = 70; L.color = (1.0, 0.78, 0.5); L.shadow_soft_size = 0.05
    o = bpy.data.objects.new(f"Alley_Bulkhead_{i}", L); o.location = (x, -0.18, 2.4); A.objects.link(o)

# ---------------------------------------------------------------- the yard, extended and dressed
for o in list(sc.objects):
    if o.name in ("Yard_BoundaryWall", "Yard_Ground"): bpy.data.objects.remove(o)
B.create_box_mesh("Yard_Ground", D, (-12.0, 5.7, -0.02), (4.0, 18.0, 0.0), M("M_Yard_Concrete2", (0.24, 0.23, 0.22, 1), roughness=0.9))
B.create_box_mesh("Yard_BoundaryWall", D, (-12.0, 17.8, 0.0), (4.0, 18.0, 2.2), plaster)
pl2 = B.load_component_collection("dress_outdoor", "STD_dress_outdoor__architectural_concrete_planter_row", "Lib_Planters")
B.instance_collection(D, pl2, "Inst_Yard_Planters", (-7.5, 15.5, 0.0), rot_z=math.pi)
B.instance_collection(D, util, "Inst_Yard_Utility", (2.2, 9.0, 0.0), rot_z=-math.pi / 2)
fg = V2.load_lib(B, "potted_plant_01")
B.instance_collection(D, fg, "Inst_RackFocus_Plant", (-3.30, -3.80, 0.0))   # frames the right edge, never covers the subject

LIBRARY = os.environ.get("D_AS_LIBRARY") == "1"     # imported by other builders: build the world, skip shots and save
if not LIBRARY:
    # ---------------------------------------------------------------- shot table (data). path(t) -> (camera, target); subject: framed + unobstructed
    def L3(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    SHOTS = [  # name, frames, lens, path, exposure, dof (fstop, focus(t)) or None, subject, (min, max) frame-height fraction, kind, xray
        ("d1_street", 96, 35, lambda t: (L3((1.2, -17.5, 1.6), (1.0, -15.3, 1.6), t), (0.8, -5.6, 2.7)), -0.6, None, "Ext_Enrich_Logo", (0.04, 0.25), "motion", False),
        ("d2_dolly", 150, 85, lambda t: (L3((-4.15, -3.35, 1.25), (-4.15, -2.65, 1.25), t), L3((1.6, -2.0, 1.2), (1.6, -1.3, 1.2), t)), 1.2,
         (2.0, lambda t: 5.8), "Inst_Station_Island_2", (0.25, 0.90), "motion", False),
        ("d3_wash", 120, 50, lambda t: (L3((3.55, 2.35, 1.15), (4.0, 3.25, 1.10), t), (4.8, 5.0, 0.95)), -0.2, (2.8, lambda t: 2.6 - 0.9 * t), "Inst_Backwash_2", (0.25, 0.80), "motion", False),
        ("d4_door", 120, 35, lambda t: (L3((-3.0, -0.6, 1.5), (-3.0, 0.45, 1.5), t), (-3.0, 1.56, 1.2)), 0.4, None, "Door_Staff", (0.40, 1.10), "motion", False),
        ("d5_alley", 90, 35, lambda t: (L3((55.3, -3.35, 1.35), (55.9, -3.25, 1.35), t), (61.5, -0.6, 2.7)), -0.3, None, "Inst_Alley_Split_11", (0.03, 0.35), "motion", False),
        ("d6_yard_push", 165, 50, lambda t: (L3((-3.4, 17.0, 1.45), (-3.5, 15.6, 1.4), t), (-3.5, 7.3, 1.0)), -0.55, None, "Inst_AVITOR_8TR_1", (0.25, 0.60), "motion", False),   # push: establishing -> hero
        ("d7_pullback_open", 120, 35, lambda t: (L3((-1.2, -2.6, 1.6), (-1.6, -4.6, 1.6), t), (4.5, 1.5, 1.9)), 0.85, None, None, None, "motion", True),
        ("x1_mirror", 1, 50, lambda t: ((5.3, -2.4, 1.45), (6.85, -1.4, 1.35)), 0.7, None, "Inst_Station_East_2", (0.30, 1.10), "still", False),
        ("x2_cassette", 1, 50, lambda t: ((3.3, -1.9, 1.45), (4.5, -0.5, 2.35)), 0.7, None, "Inst_Cassette_4", (0.05, 0.60), "still", False),
        ("x3_water", 1, 60, lambda t: ((4.15, 3.75, 1.20), (4.82, 4.98, 0.92)), -0.45, (2.8, lambda t: 1.35), "FX_Water", (0.05, 0.60), "still", False),
        ("x4_avitor_hero", 1, 50, lambda t: ((-3.5, 15.6, 1.4), (-3.5, 7.3, 1.0)), -0.55, None, "Inst_AVITOR_8TR_1", (0.30, 0.60), "still", False),
    ]
    SHOW_ONLY = {"FX_Steam": {"d3_wash", "x3_water"}, "FX_Water": {"d3_wash", "x3_water"}}
    def ease(t): return t * t * (3 - 2 * t)
    cams = bpy.data.collections.new("DCams"); sc.collection.children.link(cams)
    shots, f0 = [], 1
    for name, n, lens, path, ev, dof, subj, frac, kind, xray in SHOTS:
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36.0
        if dof: cd.dof.use_dof = True; cd.dof.aperture_fstop = dof[0]
        co = bpy.data.objects.new(name, cd); cams.objects.link(co); co.rotation_mode = "QUATERNION"
        for k in sorted(set(list(range(0, n, 3)) + [n - 1])):
            u = k / max(1, n - 1); loc, tgt = path(ease(u))
            co.location = loc; co.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
            co.keyframe_insert("location", frame=f0 + k); co.keyframe_insert("rotation_quaternion", frame=f0 + k)
            if dof: cd.dof.focus_distance = dof[1](u); cd.dof.keyframe_insert("focus_distance", frame=f0 + k)
        shots.append(dict(name=name, kind=kind, start=f0, end=f0 + n - 1, ev=ev, xray=xray, subject=subj, frac=frac, fps=FPS, cam=co)); f0 += n
    sc.frame_start, sc.frame_end = 1, f0 - 1

    # per-shot state, keyed at both ends of every shot: camera, exposure, x-ray (open piping), FX visibility, door
    ceil = [o for o in sc.objects if o.name.startswith(("False_Ceiling", "Ceiling_Light_", "Inst_Pendant", "Pendant_"))]
    dim = [o for o in sc.objects if o.type == "LIGHT" and o.name.startswith(("Downlight_", "Film_Fill"))]
    base = {o.name: o.data.energy for o in dim}
    for s in shots:
        sc.timeline_markers.new(s["name"], frame=s["start"]).camera = s["cam"]
        for f in (s["start"], s["end"]):
            sc.view_settings.exposure = s["ev"]; sc.view_settings.keyframe_insert("exposure", frame=f)
            kicker.data.energy = 420.0 if s["xray"] else 0.0; kicker.data.keyframe_insert("energy", frame=f)
            for o in ceil: o.hide_render = s["xray"]; o.keyframe_insert("hide_render", frame=f)
            for o in dim: o.data.energy = base[o.name] * (0.5 if s["xray"] else 1.0); o.data.keyframe_insert("energy", frame=f)
            for fx, allowed in SHOW_ONLY.items():
                ob = bpy.data.objects[fx]; ob.hide_render = s["name"] not in allowed; ob.keyframe_insert("hide_render", frame=f)
    d4 = next(s for s in shots if s["name"] == "d4_door")
    for f, a in ((1, 0.0), (d4["start"] + 40, 0.0), (d4["start"] + 100, 95.0), (d4["end"], 95.0), (d4["end"] + 1, 0.0)):
        door.rotation_euler = (0, 0, math.radians(a)); door.keyframe_insert("rotation_euler", frame=f)

    # ---------------------------------------------------------------- checks: layout + semantic + per-shot camera (TECHNICALS 0, 3, 4)
    ISSUES += V2.layout_check(sc) + V2.semantic_check(sc)
    dg = None
    def members(name):
        o = bpy.data.objects[name]
        if o.instance_type == "COLLECTION" and o.instance_collection: return {x.name for x in o.instance_collection.all_objects}, o
        return {name}, o
    def aabb_of(o):
        return V2.inst_aabb(o) if (o.instance_type == "COLLECTION" and o.instance_collection) else V2.ob_aabb(o)
    for s in shots:
        if not s["subject"]: continue
        names, so = members(s["subject"])
        for f in sorted({s["start"], (s["start"] + s["end"]) // 2, s["end"]}):
            sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); cam = s["cam"]
            a, b = aabb_of(so); corners = [Vector((x, y, z)) for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)]
            ys = [world_to_camera_view(sc, cam, c).y for c in corners]; frac = max(0.0, min(1.0, max(ys)) - max(0.0, min(ys)))
            lo, hi = s["frac"]
            if not lo <= frac <= hi: ISSUES.append(f"SHOT {s['name']} f{f}: subject {s['subject']} height {frac:.2f} outside {lo}-{hi}")
            tgt = (a + b) / 2; org = cam.matrix_world.translation; dvec = tgt - org
            o2, left = org.copy(), dvec.length + 0.5
            for _ in range(8):                                  # see through transparent FX volumes and render-hidden objects
                hit, loc, nrm, idx, hob, mtx = sc.ray_cast(dg, o2, dvec.normalized(), distance=left)
                if not hit or hob is None: break
                nm = hob.original.name
                if nm.startswith("FX_") or hob.original.hide_render:
                    step = (loc - o2).length + 0.01; o2 = loc + dvec.normalized() * 0.01; left -= step; continue
                if nm not in names and hob.name not in names and (loc - org).length < dvec.length - 0.3:
                    ISSUES.append(f"SHOT {s['name']} f{f}: subject {s['subject']} blocked by {nm} at {(loc - org).length:.1f} m")
                break
    print(f"SHOT CHECK: {len(shots)} shots, {sum(1 for i in ISSUES if i.startswith('SHOT'))} issue(s)")
    for i in ISSUES:
        if i.startswith("SHOT"): print("  " + i)

    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    sc.cycles.adaptive_threshold = 0.05; sc.cycles.samples = 16
    if os.environ.get("SET_RES"):
        sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ["SET_RES"].split("x")); sc.render.resolution_percentage = 100
    sc.frame_set(1)
    if ISSUES and os.environ.get("ALLOW_ISSUES") != "1":
        raise SystemExit(f"PREFLIGHT FAILED: {len(ISSUES)} issue(s)")
    bpy.ops.file.pack_all()
    out = os.environ.get("SET_BLEND", "/tmp/f05v3_d.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    json.dump([{k: v for k, v in s.items() if k != "cam"} for s in shots], open(os.path.join(os.path.dirname(out), "shots.json"), "w"), indent=1)
    print(f"TEASER BUILT {out} frames 1-{f0 - 1} ({len(shots)} shots)")
