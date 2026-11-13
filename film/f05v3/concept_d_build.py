"""Enrich v3 concept D (13 Nov): "Front of house, back of house". 7 moving shots + 4 stills at 30 fps, built on set_salon
v2 plus the new Tier 5 assets (fx_airflow, asm_regular_vrf, dress_outdoor, dress_plants, street_kit, window_unit).
Light: motivated (low golden sun, 2,700 K practicals) at a believable mid exposure; nothing lifted, nothing crushed.
   SET_RES=1280x720 SET_BLEND=/tmp/f05v3_d.blend python concept_d_build.py   (writes shots.json next to the blend)"""
import os, sys, json, math, importlib.util
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.path.abspath(os.path.join(HERE, "..", "..", "assets", "standard", "set_salon"))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
spec = importlib.util.spec_from_file_location("set_build", os.path.join(SET, "build.py")); B = importlib.util.module_from_spec(spec)
sys.modules["set_build"] = B; spec.loader.exec_module(B)
sc = B.build_salon_scene(variant_idx=0)
spec2 = importlib.util.spec_from_file_location("salon_v2", os.path.join(SET, "salon_v2.py")); V2 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(V2)
if V2.layout_check(sc): raise SystemExit("layout check failed")
FPS = 30; sc.render.fps = FPS

# clear proof animation + cameras
sc.timeline_markers.clear()
for o in list(sc.objects):
    if o.animation_data: o.animation_data_clear()
    if o.type == "LIGHT" and o.data.animation_data: o.data.animation_data_clear()
    if o.type == "CAMERA": bpy.data.objects.remove(o)
if sc.animation_data: sc.animation_data_clear()
for o in sc.objects:
    if o.name.startswith(("False_Ceiling", "Ceiling_Light_", "Inst_Pendant")): o.hide_render = False
bpy.data.objects["Film_Kicker_Pipes"].data.energy = 0.0
M = B.make_pbr_material
ext = bpy.data.collections.new("ConceptD"); sc.collection.children.link(ext)

# ---- golden hour: low warm sun raking the shopfront, softer sky
sun = bpy.data.objects["Sun"]; az, el = math.radians(250), math.radians(14)
d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
sun.rotation_quaternion = (-d).to_track_quat("-Z", "Y"); sun.data.energy = 2.6; sun.data.color = (1.0, 0.70, 0.44)
sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

# ---- street side: pavement, road, fascia with the Enrich logo, upper floor with windows, lamp, scooter, planters
B.create_box_mesh("Ext_Pavement", ext, (-12.0, -9.0, -0.02), (12.0, -5.7, 0.12), M("M_Pavement", (0.36, 0.34, 0.31, 1), roughness=0.85))
B.create_box_mesh("Ext_Road", ext, (-30.0, -22.0, -0.04), (30.0, -9.0, 0.0), M("M_Asphalt", (0.07, 0.07, 0.075, 1), roughness=0.75))
B.create_box_mesh("Ext_Kerb", ext, (-12.0, -9.1, 0.0), (12.0, -8.95, 0.14), M("M_Kerb", (0.5, 0.49, 0.46, 1), roughness=0.8))
fac = M("M_Facade", (0.62, 0.55, 0.46, 1), roughness=0.9)
B.create_box_mesh("Ext_Facade_Upper", ext, (-7.4, -5.85, 3.25), (7.4, -5.5, 8.0), fac)
B.create_box_mesh("Ext_Fascia", ext, (-4.1, -5.95, 3.25), (7.1, -5.85, 4.05), M("M_Fascia", (0.03, 0.03, 0.035, 1), roughness=0.4))
logo = bpy.data.images.load(os.path.join(ROOT, "film", "models05v2", "enrich_white.png")); logo.pack()
lm = bpy.data.materials.new("M_Enrich_Logo"); lm.use_nodes = True; nt = lm.node_tree; bs = nt.nodes["Principled BSDF"]
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = logo
nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); nt.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
bs.inputs["Emission Strength"].default_value = 3.0; bs.inputs["Base Color"].default_value = (1, 1, 1, 1)
lw = 3.2; lh = lw * logo.size[1] / max(1, logo.size[0])
bpy.ops.mesh.primitive_plane_add(size=1, location=(1.5, -5.97, 3.65), rotation=(math.pi / 2, 0, 0))
lp = bpy.context.active_object; lp.name = "Ext_Enrich_Logo"; lp.scale = (lw, lh, 1); lp.data.materials.append(lm)
for c in lp.users_collection: c.objects.unlink(lp)
ext.objects.link(lp)
win = B.load_component_collection("window_unit", "STD_window_unit__sliding_2track", "Lib_Window")
for i, x in enumerate((-4.5, -0.5, 3.5)):
    B.instance_collection(ext, win, f"Inst_Ext_Window_{i}", (x, -5.86, 5.0))
lamp = B.load_component_collection("street_kit", "STD_street_kit__modern_led_streetlamp_bench_bollards", "Lib_StreetLamp")
B.instance_collection(ext, lamp, "Inst_Ext_StreetLamp", (5.5, -8.2, 0.12), rot_z=0.0)
scoot = B.load_component_collection("dress_outdoor", "STD_dress_outdoor__indian_electric_scooter_and_bicycle", "Lib_Scooter")
B.instance_collection(ext, scoot, "Inst_Ext_Scooter", (-2.6, -7.8, 0.12), rot_z=math.radians(15))
plnt = B.load_component_collection("dress_plants", "STD_dress_plants__areca_palm_brass_planter", "Lib_Areca")
for i, x in enumerate((-4.6, 7.0)):
    B.instance_collection(ext, plnt, f"Inst_Ext_Areca_{i}", (x, -6.3, 0.12))
for i, x in enumerate((-2.0, 1.5, 5.0)):                      # warm downlights under the fascia soffit
    L = bpy.data.lights.new(f"Ext_Soffit_{i}", "SPOT"); L.energy = 120; L.color = V2.WARM; L.spot_size = math.radians(70); L.spot_blend = 0.6
    o = bpy.data.objects.new(f"Ext_Soffit_{i}", L); o.location = (x, -6.2, 3.2); ext.objects.link(o)

# ---- cool air you can see: the fx_airflow curtain on the styling-floor cassette at (4.5, -0.5)
air = B.load_component_collection("fx_airflow", "STD_fx_airflow__cassette_4way_cool_air_curtains", "Lib_Air")
for o in sc.objects:
    if o.name == "Inst_Cassette_4": o.hide_render = True        # the fx variant brings its own cassette
B.instance_collection(ext, air, "Inst_FX_CoolAir", (4.5, -0.5, 2.80 - 2.30))
ma = bpy.data.materials.new("M_CoolAir_Soft"); ma.use_nodes = True; b = ma.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.55, 0.78, 1.0, 1); b.inputs["Alpha"].default_value = 0.07
b.inputs["Emission Color"].default_value = (0.55, 0.78, 1.0, 1); b.inputs["Emission Strength"].default_value = 0.12; b.inputs["Roughness"].default_value = 1.0
for o in air.all_objects:                                   # air you can see, not a solid bell
    if o.type == "MESH" and "cassette" not in o.name.lower():
        o.data.materials.clear(); o.data.materials.append(ma)
for m in bpy.data.materials:                                 # mirror halos: practicals, not white panels
    bb = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
    if bb and "led" in m.name.lower() and "Emission Strength" in bb.inputs: bb.inputs["Emission Strength"].default_value *= 0.3
    if bb and m.name.startswith("calacatta_marble"): bb.inputs["Base Color"].default_value = (0.58, 0.56, 0.53, 1)   # island backs: no flat white slabs
    if bb and m.name.startswith("led_backlight_diffuse"):    # a big panel: dark face with a warm glow, not a white slab
        bb.inputs["Base Color"].default_value = (0.06, 0.05, 0.045, 1); bb.inputs["Emission Color"].default_value = (1.0, 0.78, 0.55, 1)
        bb.inputs["Emission Strength"].default_value = 0.6

fid = B.load_component_collection("dress_plants", "STD_dress_plants__fiddle_leaf_terracotta_pot", "Lib_Fiddle")
B.instance_collection(ext, fid, "Inst_RackFocus_Fiddle", (-3.25, -2.95, 0.0))

# ---- the staff door (hinged, opens away from camera), replacing the plain block
for o in sc.objects:
    if o.name == "Door_MEP_Service": o.hide_render = True
bpy.ops.mesh.primitive_cube_add(size=1)
door = bpy.context.active_object; door.name = "Door_Staff"
for v in door.data.vertices: v.co.x = (v.co.x + 0.5) * 0.9; v.co.y *= 0.05; v.co.z = (v.co.z + 0.5) * 2.1
door.location = (-3.45, 1.56, 0.0); door.data.materials.append(M("M_Door_Walnut", (0.20, 0.12, 0.07, 1), roughness=0.45))
for c in door.users_collection: c.objects.unlink(door)
ext.objects.link(door)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.14, location=(0.78, -0.05, 1.02), rotation=(0, math.pi / 2, 0))
h = bpy.context.active_object; h.name = "Door_Handle"; h.data.materials.append(M("M_Handle", (0.8, 0.8, 0.8, 1), metallic=1.0, roughness=0.25))
for c in h.users_collection: c.objects.unlink(h)
ext.objects.link(h); h.parent = door
L = bpy.data.lights.new("Door_Back_Glow", "AREA"); L.energy = 60; L.color = (0.75, 0.85, 1.0); L.size = 0.8
o = bpy.data.objects.new("Door_Back_Glow", L); o.location = (-3.0, 2.6, 1.6); o.rotation_euler = (math.radians(90), 0, math.pi); ext.objects.link(o)

# ---- the regular way, back of an ordinary building (x ~ 60): twin VRF modules + split units + copper up the wall + clutter
alley = bpy.data.collections.new("Alley"); sc.collection.children.link(alley)
plaster = M("M_Alley_Plaster", (0.46, 0.43, 0.39, 1), roughness=0.92)
B.create_box_mesh("Alley_Wall", alley, (54.0, 0.0, 0.0), (68.0, 0.3, 9.0), plaster)
B.create_box_mesh("Alley_Ground", alley, (54.0, -8.0, -0.02), (68.0, 0.0, 0.0), M("M_Alley_Concrete", (0.27, 0.26, 0.24, 1), roughness=0.95))
B.create_box_mesh("Alley_Stain", alley, (57.9, -0.01, 0.0), (58.4, 0.0, 2.6), M("M_Stain", (0.30, 0.27, 0.22, 1), roughness=0.95))
vrf = B.load_component_collection("asm_regular_vrf", "STD_asm_regular_vrf__multi_module_vrf_manifold", "Lib_VRF")
B.instance_collection(alley, vrf, "Inst_Alley_VRF", (63.5, -1.2, 0.0))
spl = B.load_component_collection("split_outdoor", "STD_split_outdoor__1p5tr", "Lib_Split2")
for i, x in enumerate((56.2, 57.4, 58.6, 59.8)):
    B.instance_collection(alley, spl, f"Inst_Alley_Split_{i}", (x, -0.05, 0.0))
blk = M("M_Copper_Insul", (0.05, 0.05, 0.05, 1), roughness=0.8)
for i, x in enumerate((56.2, 57.4, 58.6, 59.8)):
    B.create_pipe(f"Alley_Copper_{i}", alley, [Vector((x + 0.45, -0.25, 0.45)), Vector((x + 0.45, -0.08, 0.45)), Vector((x + 0.45, -0.08, 8.5))], 0.022, blk)
steel = M("M_Rack_Steel", (0.18, 0.18, 0.19, 1), metallic=0.7, roughness=0.5)
for x in (55.6, 60.4):
    B.create_box_mesh(f"Alley_RackPost_{x}", alley, (x, -0.75, 0.0), (x + 0.06, -0.69, 1.30), steel)
    B.create_box_mesh(f"Alley_RackPostB_{x}", alley, (x, -0.10, 0.0), (x + 0.06, -0.04, 1.30), steel)
B.create_box_mesh("Alley_RackDeck", alley, (55.6, -0.75, 1.24), (60.46, -0.04, 1.30), steel)
for i, x in enumerate((56.2, 57.4, 58.6, 59.8)):
    B.instance_collection(alley, spl, f"Inst_Alley_SplitUp_{i}", (x, -0.05, 1.30))
    B.create_pipe(f"Alley_CopperUp_{i}", alley, [Vector((x + 0.30, -0.25, 1.75)), Vector((x + 0.30, -0.08, 1.75)), Vector((x + 0.30, -0.08, 8.5))], 0.022, blk)
util = B.load_component_collection("dress_outdoor", "STD_dress_outdoor__service_yard_utility_cluster", "Lib_Utility")
B.instance_collection(alley, util, "Inst_Alley_Utility", (61.2, -0.9, 0.0))
L = bpy.data.lights.new("Alley_Bulkhead", "POINT"); L.energy = 80; L.color = (1.0, 0.78, 0.5); L.shadow_soft_size = 0.05
o = bpy.data.objects.new("Alley_Bulkhead", L); o.location = (60.5, -0.25, 3.2); alley.objects.link(o)

# ---- the yard, extended for a long-lens push; dressed so it never reads empty
for o in list(sc.objects):
    if o.name in ("Yard_BoundaryWall", "Yard_Ground"): bpy.data.objects.remove(o)
B.create_box_mesh("Yard_Ground", ext, (-12.0, 5.7, -0.02), (4.0, 18.0, 0.0), M("M_Yard_Concrete2", (0.24, 0.23, 0.22, 1), roughness=0.9))
B.create_box_mesh("Yard_BoundaryWall", ext, (-12.0, 17.8, 0.0), (4.0, 18.0, 2.2), plaster)
pl2 = B.load_component_collection("dress_outdoor", "STD_dress_outdoor__architectural_concrete_planter_row", "Lib_Planters")
B.instance_collection(ext, pl2, "Inst_Yard_Planters", (-7.5, 15.5, 0.0), rot_z=math.pi)
B.instance_collection(ext, util, "Inst_Yard_Utility", (1.8, 9.0, 0.0), rot_z=-math.pi / 2)

# ---- cameras (30 fps)
cams = bpy.data.collections.new("DCams"); sc.collection.children.link(cams)
def cam(name, lens, fstop=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36.0
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new(name, cd); cams.objects.link(co); co.rotation_mode = "QUATERNION"; return co
def ease(t): return t * t * (3 - 2 * t)
L3 = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
shots, f0 = [], 1
def shot(name, n, lens, path, ev, fstop=None, focus=None, kind="motion"):
    global f0
    co = cam(name, lens, fstop)
    for k in sorted(set(list(range(0, n, 3)) + [n - 1])):
        t = ease(k / max(1, n - 1)); loc, tgt = path(t)
        co.location = loc; co.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        co.keyframe_insert("location", frame=f0 + k); co.keyframe_insert("rotation_quaternion", frame=f0 + k)
        if focus:
            co.data.dof.focus_distance = focus(k / max(1, n - 1)); co.data.dof.keyframe_insert("focus_distance", frame=f0 + k)
    shots.append(dict(name=name, kind=kind, start=f0, end=f0 + n - 1, ev=ev, cam=co)); f0 += n
def still(name, lens, loc, tgt, ev, fstop=None, fd=None):
    shot(name, 1, lens, lambda t: (loc, tgt), ev, fstop, (lambda t: fd) if fd else None, kind="still")

shot("d1_street", 96, 35, lambda t: (L3((1.2, -17.5, 1.6), (1.0, -15.3, 1.6), t), (0.8, -5.6, 2.7)), -0.6)
shot("d2_rackfocus", 150, 85, lambda t: (L3((-4.15, -3.35, 1.25), (-4.15, -2.55, 1.25), t), L3((5.5, -2.0, 1.25), (5.5, -1.0, 1.25), t)), -0.05,
     fstop=2.0, focus=lambda t: 0.95 + 8.8 * ease(min(1.0, max(0.0, (t - 0.25) / 0.35))))
shot("d3_wash", 120, 50, lambda t: (L3((3.35, 2.15, 1.10), (3.95, 3.05, 1.05), t), (4.8, 5.3, 0.95)), -0.2, fstop=2.8, focus=lambda t: 3.0 - 1.0 * t)
shot("d4_door", 120, 35, lambda t: (L3((-3.0, -1.2, 1.5), (-3.0, 0.55, 1.5), t), (-3.0, 1.56, 1.25)), 0.0)
shot("d5_alley", 90, 35, lambda t: (L3((57.4, -5.6, 1.0), (57.9, -5.2, 1.0), t), (59.6, 0.0, 2.4)), -1.0)
shot("d6_yard_push", 165, 50, lambda t: (L3((-3.6, 15.6, 1.35), (-3.9, 14.1, 1.3), t), (-4.6, 7.2, 0.95)), -0.55)
shot("d7_pullback", 120, 35, lambda t: (L3((-1.2, -2.6, 1.6), (-1.6, -4.6, 1.6), t), (4.5, 1.5, 1.2)), 0.0)
still("x1_mirror", 50, (5.3, -2.4, 1.45), (6.85, -1.4, 1.35), -0.1)
still("x2_coolair", 50, (2.6, -3.0, 1.5), (4.5, -0.5, 1.9), -0.1)
still("x3_towels", 60, (1.75, 4.2, 1.05), (2.4, 5.15, 0.85), -0.2, fstop=2.8, fd=1.2)
still("x4_avitor_hero", 50, (-3.75, 14.1, 1.3), (-4.6, 7.2, 0.95), -0.55)
sc.frame_start, sc.frame_end = 1, f0 - 1

# door opens during d4 (frames 40..100 of the shot), hinge rotation +95 deg (away from camera)
d4 = next(s for s in shots if s["name"] == "d4_door")
for f, a in ((d4["start"], 0.0), (d4["start"] + 40, 0.0), (d4["start"] + 100, 95.0), (d4["end"], 95.0)):
    door.rotation_euler = (0, 0, math.radians(a)); door.keyframe_insert("rotation_euler", frame=f)
for s in shots:
    sc.timeline_markers.new(s["name"], frame=s["start"]).camera = s["cam"]
    for f in (s["start"], s["end"]):
        sc.view_settings.exposure = s["ev"]; sc.view_settings.keyframe_insert("exposure", frame=f)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.cycles.adaptive_threshold = 0.05; sc.cycles.samples = 16
if os.environ.get("SET_RES"):
    sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ["SET_RES"].split("x")); sc.render.resolution_percentage = 100
bpy.ops.file.pack_all()
out = os.environ.get("SET_BLEND", "/tmp/f05v3_d.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
json.dump([{k: v for k, v in s.items() if k != "cam"} for s in shots], open(os.path.join(os.path.dirname(out), "shots.json"), "w"), indent=1)
print(f"TEASER BUILT {out} frames 1-{f0 - 1} ({len(shots)} shots)")
