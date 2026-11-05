"""Film 01 v11: the product hero and the "where it fits" architectural models, on the same graphite stage as the flat.

  python film01_v11_models.py -- <out.blend> <shot: hero | highrise | penthouse | rowhouse | bungalow | hotel>   env: AVITOR_LOGO_SVG

Models are white-card architectural models with warm lit windows on a walnut base (no cartoon trees, no toy colours);
each shows its AVITOR where it really goes: shaft/utility for flats, terrace for a penthouse, roof or yard for houses,
a row on the roof for a hotel. The hero is AVITOR + its tank (just smaller than the unit) at rest.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Vector
import avitor
import kit
import shots

OUT, SHOT = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
M = avitor.materials()
screed = avitor.mat_basic("screed", (0.40, 0.39, 0.37), rough=0.9)
card = avitor.mat_basic("model_card", (0.78, 0.77, 0.74), rough=0.8)
base_m = avitor.mat_basic("walnut_base", (0.13, 0.08, 0.05), rough=0.4)
tank_m = avitor.mat_powder("tank_shell", (0.80, 0.80, 0.79), rough=0.35)


def emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def window_mat():
    """Warm windows broken into panes by slim mullions (brick texture along the facade), kept dim."""
    m = bpy.data.materials.new("window_warm")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (1.0, 0.72, 0.44, 1)
    co = nt.nodes.new("ShaderNodeTexCoord")
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Object"], sx.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "ADD"
    nt.links.new(sx.outputs["X"], ad.inputs[0])
    nt.links.new(sx.outputs["Y"], ad.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(ad.outputs[0], cb.inputs["X"])
    nt.links.new(sx.outputs["Z"], cb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 1.2, 10.0
    br.inputs["Mortar Size"].default_value = 0.08
    br.inputs["Color1"].default_value = br.inputs["Color2"].default_value = (1, 1, 1, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    nt.links.new(cb.outputs["Vector"], br.inputs["Vector"])
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    rg = nt.nodes.new("ShaderNodeMapRange")
    rg.inputs["To Min"].default_value, rg.inputs["To Max"].default_value = 0.25, 0.75
    nt.links.new(oi.outputs["Random"], rg.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(br.outputs["Color"], mul.inputs[0])
    nt.links.new(rg.outputs["Result"], mul.inputs[1])
    nt.links.new(mul.outputs[0], e.inputs["Strength"])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


win = window_mat()
marker = emit("avitor_marker", (1.0, 0.62, 0.30), 0.9)
glassdark = avitor.mat_basic("glass_dark", (0.03, 0.035, 0.04), rough=0.08, metal=0.2)


def avitor_rig(loc, rot=0.0, scale=1.0):
    before = set(bpy.data.objects)
    avitor.build_stand(C, 0.0, 0.0, 1.25, 0.72, height=0.32, block_mat=screed)
    unit = avitor.build_unit(C, logo_svg=os.environ["AVITOR_LOGO_SVG"], location=(0, 0, 0.32))
    stubs = [Vector(v) for v in unit["stubs"]]
    TR, TH = 0.30, 1.30
    kit.slab("tank_pad", C, (-1.45, -0.38, 0), (-0.75, 0.32, 0.06), screed, bevel=0.008)
    tank = avitor.build_tank(C, location=(-1.10, -0.03, 0.06), radius=TR, height=TH)
    for ob in tank.children:
        if ob.name.startswith(("TK_body", "TK_dome")):
            ob.data.materials.clear()
            ob.data.materials.append(tank_m)
    tk = Vector((-1.10 + TR + 0.06, 0, 0))
    for k, st in enumerate(stubs[:2]):
        end = Vector((tk.x, st.y, st.z))
        avitor.pipe_run(C, f"tank_hot_{k}", [st, end], "hot", clamp_every=10, flow=False)
    rig = bpy.data.objects.new("avitor_rig", None)
    C.objects.link(rig)
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not rig:
            ob.parent = rig
    rig.location, rig.rotation_euler, rig.scale = loc, (0, 0, rot), (scale,) * 3
    if SHOT != "hero":                                          # a soft warm glow under the machine, so the eye finds it
        avitor.cyl("marker", C, 1.6, 0.01, (loc.x, loc.y, loc.z + 0.012), (0, 0, 0), marker, verts=48)
        bpy.ops.object.light_add(type="POINT", location=(loc.x, loc.y, loc.z + 2.2))
        bpy.context.object.data.energy, bpy.context.object.data.color = 120, (1.0, 0.75, 0.5)
    return rig


def block(mn, mx, floors=None, fh=3.2, glass_band=0.42):
    """A white-card volume with a lit window band on every floor (windows on all four faces)."""
    kit.slab("mass", C, mn, mx, card)
    if not floors:
        return
    for i in range(floors):
        z0 = mn[2] + i * fh + 0.9
        z1 = z0 + fh * glass_band
        for mn2, mx2 in (((mn[0] + 0.4, mn[1] - 0.02, z0), (mx[0] - 0.4, mn[1], z1)), ((mn[0] + 0.4, mx[1], z0), (mx[0] - 0.4, mx[1] + 0.02, z1)),
                         ((mn[0] - 0.02, mn[1] + 0.4, z0), (mn[0], mx[1] - 0.4, z1)), ((mx[0], mn[1] + 0.4, z0), (mx[0] + 0.02, mx[1] - 0.4, z1))):
            kit.slab("windows", C, mn2, mx2, win if (i * 7 + int(mn2[0] * 3)) % 5 else glassdark)


root = bpy.data.objects.new("model_root", None)
C.objects.link(root)
if SHOT == "hero":
    avitor_rig(Vector((0.55, 0, 0)), rot=0.0)
    kit.slab("hero_plinth", C, (-1.4, -0.9, -0.08), (1.7, 0.9, 0.0), base_m, bevel=0.01)
    span = 4.0
elif SHOT == "highrise":
    kit.slab("base", C, (-14, -14, -0.6), (14, 14, 0.0), base_m)
    block((-6, -6, 0), (6, 6, 62), floors=19)
    for z in range(0, 60, 3):                                   # the louvred HVAC shaft on one face, every floor
        kit.slab("shaft_louvre", C, (1.0, -6.12, z + 0.9), (3.0, -6.0, z + 2.8), avitor.mat_basic("louvre", (0.10, 0.10, 0.11), 0.4, 0.8))
    span = 70.0
elif SHOT == "penthouse":
    kit.slab("base", C, (-12, -12, -0.6), (12, 12, 0.0), base_m)
    block((-6, -6, 0), (6, 6, 12.8), floors=4)
    block((-6, -1.0, 12.8), (2.5, 6, 16.0), floors=1)           # the penthouse box, a terrace in front
    kit.slab("terrace", C, (-6, -6, 12.8), (6, -1.0, 12.9), avitor.mat_basic("deck", (0.40, 0.30, 0.22), 0.6))
    kit.slab("terrace_glass", C, (-6, -6.02, 12.9), (6, -5.98, 14.0), kit.glass_material())
    avitor_rig(Vector((3.6, -3.6, 12.9)), rot=0.0)            # on the terrace, in view
    span = 22.0
elif SHOT == "rowhouse":
    kit.slab("base", C, (-16, -9, -0.6), (16, 9, 0.0), base_m)
    for i in range(4):
        x0 = -12 + i * 6.0
        block((x0, -4, 0), (x0 + 5.9, 4, 9.6), floors=3)
        kit.slab("parapet", C, (x0, -4, 9.6), (x0 + 5.9, 4, 10.4), card)
        avitor_rig(Vector((x0 + 3.0, 1.0, 9.6)), rot=0.0)
    span = 32.0
elif SHOT == "bungalow":
    kit.slab("base", C, (-14, -11, -0.6), (14, 11, 0.0), base_m)
    kit.slab("lawn", C, (-13, -10, 0.0), (13, 10, 0.05), avitor.mat_basic("lawn", (0.10, 0.14, 0.07), 0.9))
    block((-8, -4, 0.05), (6, 5, 3.6), floors=1, fh=3.6)
    block((-8, -4, 3.6), (0, 5, 7.0), floors=1, fh=3.4)
    kit.slab("pool", C, (-6.5, -9.0, 0.02), (0.5, -5.6, 0.06), emit("pool", (0.20, 0.55, 0.75), 0.6))
    avitor_rig(Vector((8.8, -6.5, 0.05)), rot=0.0)            # in the side yard, in view
    span = 28.0
elif SHOT == "hotel":
    kit.slab("base", C, (-22, -14, -0.6), (22, 14, 0.0), base_m)
    block((-18, -6, 0), (18, 6, 28.8), floors=9)
    kit.slab("roof_parapet", C, (-18, -6, 28.8), (18, 6, 29.9), card)
    for i in range(4):
        avitor_rig(Vector((-6.0 + i * 3.4, 1.5, 28.8)), rot=0.0)
    span = 45.0
for ob in list(C.objects):
    if ob.parent is None and ob not in (root,) and ob.type != "LIGHT":
        ob.parent = root

# stage: same graphite-umber cyclorama as the flat
stage_m = bpy.data.materials.new("stage")
stage_m.use_nodes = True
snt = stage_m.node_tree
sb = snt.nodes["Principled BSDF"]
sb.inputs["Roughness"].default_value = 0.6
gco = snt.nodes.new("ShaderNodeTexCoord")
gsep = snt.nodes.new("ShaderNodeSeparateXYZ")
snt.links.new(gco.outputs["Object"], gsep.inputs["Vector"])
gmr = snt.nodes.new("ShaderNodeMapRange")
gmr.inputs["From Min"].default_value, gmr.inputs["From Max"].default_value = -0.1 * span, 1.0 * span
snt.links.new(gsep.outputs["Z"], gmr.inputs["Value"])
grp = snt.nodes.new("ShaderNodeValToRGB")
grp.color_ramp.elements[0].color = (0.050, 0.043, 0.038, 1)
grp.color_ramp.elements[1].color = (0.016, 0.017, 0.020, 1)
snt.links.new(gmr.outputs["Result"], grp.inputs["Fac"])
snt.links.new(grp.outputs["Color"], sb.inputs["Base Color"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.62))
fl = bpy.context.object
fl.scale = (span * 12, span * 12, 1)
fl.data.materials.append(stage_m)
bpy.ops.mesh.primitive_cylinder_add(radius=span * 3, depth=span * 6, location=(0, 0, span * 2.4), vertices=96)
cw = bpy.context.object
cw.data.materials.append(stage_m)
for p in cw.data.polygons:
    p.use_smooth = True
for loc, rot, size, energy, col in (((-0.6 * span, -1.0 * span, 0.9 * span), (55, 0, -30), 0.5 * span, 9 * span * span, (1.0, 0.86, 0.70)),
                                    ((1.0 * span, 0.9 * span, 0.6 * span), (-60, 0, 140), 0.4 * span, 4 * span * span, (0.55, 0.68, 1.0))):
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.rotation_euler = tuple(math.radians(a) for a in rot)
    L.data.size, L.data.energy, L.data.color = size, energy, col
    L.visible_camera = L.visible_glossy = False
world = bpy.data.worlds.new("v11_world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.012, 0.014, 1)
sc.world = world

N = {"hero": 180}.get(SHOT, 90)
for f, a in ((1, 0.0), (N, 1.0)):                               # a slow turntable
    root.rotation_euler = (0, 0, math.radians(-14 + 28 * a if SHOT != "hero" else -20 + 34 * a))
    root.keyframe_insert("rotation_euler", frame=f)
shots.render_defaults(sc, samples=64)
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.exposure = -0.35
tz = {"hero": 0.75, "highrise": 30.0, "penthouse": 11.0, "rowhouse": 4.5, "bungalow": 2.2, "hotel": 15.0}[SHOT]
d = {"hero": 4.6, "highrise": 150.0, "penthouse": 30.0, "rowhouse": 40.0, "bungalow": 32.0, "hotel": 62.0}[SHOT]
el = {"hero": 0.12, "highrise": 0.10, "penthouse": 0.55, "rowhouse": 0.45, "bungalow": 0.50, "hotel": 0.45}[SHOT]
shots.camera_shot(sc, C, f"v11_{SHOT}", 1, N,
                  lambda e: Vector((-0.55 * d * (1 - 0.05 * e), -0.84 * d * (1 - 0.05 * e), tz + el * d)),
                  lambda e: Vector((0.0, 0.0, tz)), 40 if SHOT != "hero" else 42, 8.0 if SHOT != "hero" else 4.0, drift=0.003)
sc.frame_start, sc.frame_end = 1, N
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
