"""AVITOR machine film: build the whole Blender scene (lab, cleaned machine, added internals, flows, camera) and save it.
    python build_scene.py <work_dir>        (work_dir holds chiller_aligned.blend, base_clean.png, rm_clean.png, panel_mask.png)
Writes <work_dir>/machine_scene.blend and <work_dir>/anchors.json (screen positions of the labelled parts, per frame).

The scanned machine is used as delivered: one rigid re-orientation + uniform scale only, so no part moves relative to
another. Its texture is cleaned (clean_tex.py) and only the fan is swapped for a modelled one so it can spin.
Timeline (30 fps, 900 frames) is in SECTIONS below."""
import bpy, bmesh, math, json, sys, os
import numpy as np
from mathutils import Vector, Matrix

W = sys.argv[-1]
FPS, NF = 30, 900
S = 1.30 / 0.8961                                   # real size: 1.30 m tall unit
def u(x, y, z): return Vector((x * S, y * S, z * S))   # model units (aligned scan) -> metres

# ---------------------------------------------------------------- timeline (frames)
SECTIONS = {"intro": (0, 120), "compressor": (120, 270), "condenser": (270, 420), "eev": (420, 540),
            "evaporator": (540, 660), "balance": (660, 780), "outro": (780, 900)}

bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "chiller_aligned.blend"))
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF
unit = bpy.data.objects["AVITOR_unit"]
unit.scale = (S, S, S)
bpy.context.view_layer.objects.active = unit; unit.select_set(True)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
for p in unit.data.polygons: p.use_smooth = True

def keyf(datapath_owner, path, pairs, index=-1, interp="BEZIER"):
    for f, v in pairs:
        if index >= 0:
            getattr(datapath_owner, path)[index] = v
            datapath_owner.keyframe_insert(path, index=index, frame=f)
        else:
            setattr(datapath_owner, path, v)
            datapath_owner.keyframe_insert(path, frame=f)
    ad = datapath_owner.animation_data if hasattr(datapath_owner, "animation_data") else None
    return ad

def node_value(nt, name, pairs):
    """an animated Value node inside a node tree"""
    n = nt.nodes.new("ShaderNodeValue"); n.name = name; n.label = name
    for f, v in pairs:
        n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=f)
    return n

def ease_all(id_data):
    ad = getattr(id_data, "animation_data", None)
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.easing = "AUTO"

XRAY = [(1, 0.0), (125, 0.0), (165, 1.0), (780, 1.0), (822, 0.0)]          # housing turns to glass, then back

# ---------------------------------------------------------------- cleaned scan material + x-ray
mat = unit.data.materials[0]; nt = mat.node_tree
bsdf = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
for n in list(nt.nodes):
    if n.type == "TEX_IMAGE":
        is_base = bsdf.inputs["Base Color"].is_linked and bsdf.inputs["Base Color"].links[0].from_node == n
        n.image = bpy.data.images.load(os.path.join(W, "base_clean.png" if is_base else "rm_clean.png"))
        if not is_base: n.image.colorspace_settings.name = "Non-Color"
        n.interpolation = "Cubic"
bsdf.inputs["Coat Weight"].default_value = 0.12; bsdf.inputs["Coat Roughness"].default_value = 0.18
uvn = nt.nodes.new("ShaderNodeTexCoord")
pm = nt.nodes.new("ShaderNodeTexImage"); pm.image = bpy.data.images.load(os.path.join(W, "panel_mask.png")); pm.image.colorspace_settings.name = "Non-Color"
nt.links.new(uvn.outputs["UV"], pm.inputs["Vector"])
xr = node_value(nt, "xray", XRAY)
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
nt.links.new(pm.outputs["Color"], mul.inputs[0]); nt.links.new(xr.outputs[0], mul.inputs[1])
fres = nt.nodes.new("ShaderNodeLayerWeight"); fres.inputs["Blend"].default_value = 0.35
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.35, 0.75, 1.0, 1);
emk = nt.nodes.new("ShaderNodeMath"); emk.operation = "MULTIPLY"; emk.inputs[1].default_value = 0.35
nt.links.new(fres.outputs["Facing"], emk.inputs[0]); nt.links.new(emk.outputs[0], em.inputs["Strength"])
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
glass = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(tr.outputs[0], glass.inputs[0]); nt.links.new(em.outputs[0], glass.inputs[1])
mix = nt.nodes.new("ShaderNodeMixShader")
outn = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
cap = nt.nodes.new("ShaderNodeMath"); cap.operation = "MULTIPLY"; cap.inputs[1].default_value = 0.93; nt.links.new(mul.outputs[0], cap.inputs[0])
nt.links.new(cap.outputs[0], mix.inputs[0]); nt.links.new(bsdf.outputs[0], mix.inputs[1]); nt.links.new(glass.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], outn.inputs["Surface"])

# ---------------------------------------------------------------- swap the scanned fan for a modelled one (it must spin)
FAN_C = u(-0.053, -0.1843, 0.640); FAN_R = 0.172 * S
bm = bmesh.new(); bm.from_mesh(unit.data)
kill = []
for f in bm.faces:
    c = f.calc_center_median()
    r = math.hypot(c.x - FAN_C.x, c.z - FAN_C.z)
    if r < FAN_R * 1.035 and c.y > FAN_C.y - 0.01 and c.y < FAN_C.y + 0.16 * S:
        kill.append(f)
bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(unit.data); bm.free()

def M(name, color, rough=0.4, metal=0.0, emit=None, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    return m

def obj(name, mesh, mat=None, parent=None):
    o = bpy.data.objects.new(name, mesh); sc.collection.objects.link(o)
    if mat: o.data.materials.append(mat)
    if parent: o.parent = parent
    for p in o.data.polygons: p.use_smooth = True
    return o

def prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), **kw):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object; o.name = name
    if mat: o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

charcoal = M("charcoal", (0.03, 0.032, 0.036), 0.45, 0.1)
chrome = M("chrome", (0.8, 0.82, 0.85), 0.18, 1.0)
blade_m = M("blade", (0.02, 0.022, 0.025), 0.32, 0.0, coat=0.4)
fan_root = bpy.data.objects.new("fan_root", None); sc.collection.objects.link(fan_root); fan_root.location = FAN_C
shroud = prim("torus", "fan_shroud", charcoal, loc=FAN_C, rot=(math.pi / 2, 0, 0), major_radius=FAN_R, minor_radius=0.012, major_segments=128, minor_segments=16)
backplate = prim("cylinder", "fan_cavity", M("cavity", (0.012, 0.013, 0.015), 0.7), loc=FAN_C + Vector((0, 0.11, 0)), rot=(math.pi / 2, 0, 0), radius=FAN_R * 1.02, depth=0.01, vertices=96)
rotor = bpy.data.objects.new("fan_rotor", None); sc.collection.objects.link(rotor); rotor.location = FAN_C + Vector((0, 0.05, 0))
hub = prim("cylinder", "fan_hub", M("hub", (0.08, 0.085, 0.09), 0.3, 0.6), loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), radius=0.045, depth=0.05, vertices=64); hub.parent = rotor
for k in range(5):                                                   # sickle blades, pitched
    bm = bmesh.new()
    pts = []
    for i in range(13):
        t = i / 12; r = 0.04 + t * (FAN_R * 0.93 - 0.04); a = 0.55 * t * t
        w = 0.055 + 0.07 * math.sin(math.pi * min(1, t * 1.1))
        for side in (-1, 1):
            ang = a + side * w / max(r, 0.05)
            pts.append((r * math.cos(ang), side * 0.012 * (1 - t * 0.5), r * math.sin(ang)))
    vs = [bm.verts.new(p) for p in pts]
    for i in range(12):
        bm.faces.new((vs[2 * i], vs[2 * i + 2], vs[2 * i + 3], vs[2 * i + 1]))
    me = bpy.data.meshes.new(f"blade{k}"); bm.to_mesh(me); bm.free()
    b = obj(f"fan_blade{k}", me, blade_m, rotor)
    b.rotation_euler = (0, k * 2 * math.pi / 5, 0)
    mod = b.modifiers.new("solid", "SOLIDIFY"); mod.thickness = 0.006
guard = bpy.data.objects.new("fan_guard", None); sc.collection.objects.link(guard); guard.location = FAN_C + Vector((0, -0.012, 0))
for i in range(9):                                                   # wire guard: concentric rings + 4 spokes, like the scan's
    r = FAN_R * (0.18 + 0.82 * i / 8)
    g = prim("torus", f"guard_ring{i}", chrome, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), major_radius=r, minor_radius=0.0025, major_segments=96, minor_segments=6); g.parent = guard
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    sp = prim("cylinder", f"guard_spoke{k}", chrome, loc=(math.cos(a) * FAN_R * 0.6, 0, math.sin(a) * FAN_R * 0.6), rot=(0, -a + math.pi / 2, 0), radius=0.004, depth=FAN_R * 1.2, vertices=8)
    sp.parent = guard
# fan speed: off -> spin up (intro) -> cruise -> fast (air-side balancing) -> cruise
def fan_speed(f):  # rev/s
    if f < 30: return 0
    if f < 90: return 1.2 * (f - 30) / 60
    if f < 690: return 1.2
    if f < 720: return 1.2 + 0.9 * (f - 690) / 30
    if f < 790: return 2.1
    return 2.1 - 0.9 * min(1, (f - 790) / 40)
ang = 0
for f in range(1, NF + 1):
    ang += fan_speed(f) * 2 * math.pi / FPS
    rotor.rotation_euler = (0, -ang, 0); rotor.keyframe_insert("rotation_euler", index=1, frame=f)
for fc in rotor.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = "LINEAR"

# ---------------------------------------------------------------- added internals (hidden by the housing until the x-ray)
xray_mats = []
def internal_mat(name, color, rough=0.4, metal=0.0, coat=0.2):
    m = M(name, color, rough, metal, coat=coat); xray_mats.append(m); return m
compressor_m = internal_mat("compressor", (0.04, 0.09, 0.07), 0.28, 0.25, 0.6)
copper_m = internal_mat("copper", (0.80, 0.42, 0.24), 0.25, 1.0)
alu_m = internal_mat("fins", (0.75, 0.77, 0.8), 0.35, 1.0)
brass_m = internal_mat("brass", (0.78, 0.6, 0.3), 0.3, 1.0)
plc_m = internal_mat("plc", (0.82, 0.83, 0.85), 0.5, 0.0)
cavity_m = M("cavity_walls", (0.02, 0.022, 0.026), 0.8)
# compressor (3): scroll compressor in the upper enclosure, behind the fan, on a base plate
CMP = u(0.17, 0.06, 0.50)
prim("cube", "comp_plate", charcoal, loc=CMP + Vector((0, 0, 0.006)), scale=(0.15, 0.12, 0.006))
comp = prim("cylinder", "compressor", compressor_m, loc=CMP + Vector((0, 0, 0.012 + 0.16)), radius=0.095, depth=0.32, vertices=64)
prim("uv_sphere", "compressor_dome", compressor_m, loc=CMP + Vector((0, 0, 0.012 + 0.32)), radius=0.095, segments=48, ring_count=24).scale = (1, 1, 0.45)
prim("cube", "compressor_tbox", charcoal, loc=CMP + Vector((0.0, -0.10, 0.22)), scale=(0.035, 0.012, 0.03))
# finned air coil (4) along the left side of the upper enclosure, copper hairpins through aluminium fins
coil = bpy.data.objects.new("air_coil", None); sc.collection.objects.link(coil)
cx, cy0, cy1, cz0, cz1 = -0.28 * S, -0.12 * S, 0.15 * S, 0.50 * S, 0.86 * S
fin = prim("cube", "coil_fin", alu_m, loc=(cx, cy0, (cz0 + cz1) / 2), scale=(0.035, 0.0006, (cz1 - cz0) / 2))
arr = fin.modifiers.new("fins", "ARRAY"); arr.count = 110; arr.use_relative_offset = False; arr.use_constant_offset = True
arr.constant_offset_displace = (0, (cy1 - cy0) / 110, 0)
for i in range(8):
    z = cz0 + (i + 0.5) * (cz1 - cz0) / 8
    for dx in (-0.016, 0.016):
        prim("cylinder", f"coil_tube{i}{dx}", copper_m, loc=(cx + dx, (cy0 + cy1) / 2, z), rot=(math.pi / 2, 0, 0), radius=0.0055, depth=cy1 - cy0 + 0.03, vertices=12)
# liquid receiver (8), electronic expansion valve, 4-way reversing valve, PLC
REC = u(0.27, 0.10, 0.06)
prim("cylinder", "receiver", internal_mat("receiver", (0.06, 0.07, 0.08), 0.35, 0.4, 0.5), loc=REC + Vector((0, 0, 0.17)), radius=0.05, depth=0.34, vertices=48)
EEV = u(-0.10, 0.11, 0.36)
prim("cylinder", "eev_body", brass_m, loc=EEV, rot=(0, math.pi / 2, 0), radius=0.018, depth=0.07, vertices=24)
prim("cylinder", "eev_coil", charcoal, loc=EEV + Vector((0, 0, 0.05)), radius=0.03, depth=0.07, vertices=32)
FWV = u(0.02, 0.10, 0.80)
prim("cylinder", "fourway", brass_m, loc=FWV, rot=(0, math.pi / 2, 0), radius=0.022, depth=0.12, vertices=24)
plc = prim("cube", "plc", plc_m, loc=u(0.30, 0.08, 0.70), scale=(0.012, 0.09, 0.07))
led = prim("cube", "plc_led", M("led", (0, 0, 0), emit=((0.2, 1.0, 0.5), 6)), loc=u(0.30, 0.08, 0.70) + Vector((-0.013, -0.05, 0.03)), scale=(0.002, 0.006, 0.004))
# dark compartment walls so the fan opening reads as a real cavity
prim("cube", "upper_cavity", cavity_m, loc=u(0, 0.02, 0.675), scale=(0.31 * S, 0.15 * S, 0.19 * S)).hide_render = True

# ---------------------------------------------------------------- pipes with flowing, temperature-coloured glow
def tube(name, pts, radius, base_mat, flow=None, sides=16, res=0.01):
    """a pipe along a smoothed polyline; flow = dict(colors=[(pos,(r,g,b))...], speed, reveal=[(frame,val)], dash, strength)"""
    P = [Vector(p) for p in pts]
    sm = [P[0]]                                                       # rounded corners
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        r = min(0.06, (b - a).length / 2, (c - b).length / 2)
        p0 = b + (a - b).normalized() * r; p1 = b + (c - b).normalized() * r
        for k in range(7):
            t = k / 6; sm.append(p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p1 * t * t)
    sm.append(P[-1])
    dense = [sm[0]]
    for i in range(1, len(sm)):
        seg = sm[i] - sm[i - 1]; n = max(1, int(seg.length / res))
        for k in range(1, n + 1): dense.append(sm[i - 1] + seg * (k / n))
    L = [0.0]
    for i in range(1, len(dense)): L.append(L[-1] + (dense[i] - dense[i - 1]).length)
    total = L[-1]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); rings = []
    prev_n = Vector((0, 0, 1))
    for i, p in enumerate(dense):
        t = (dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)]).normalized()
        n = (prev_n - t * prev_n.dot(t)); n = n.normalized() if n.length > 1e-6 else t.orthogonal().normalized(); prev_n = n
        b = t.cross(n)
        rings.append([bm.verts.new(p + (n * math.cos(a) + b * math.sin(a)) * radius) for a in [2 * math.pi * k / sides for k in range(sides)]])
    for i in range(len(rings) - 1):
        for k in range(sides):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[i + 1][(k + 1) % sides], rings[i + 1][k]))
            for lp, (ii, kk) in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
                lp[uvl].uv = (L[ii] / total, kk / sides)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = obj(name, me)
    if not flow:
        o.data.materials.append(base_mat); return o, total
    m = base_mat.copy(); m.name = name + "_m"; t_ = m.node_tree
    b = t_.nodes["Principled BSDF"]
    tc = t_.nodes.new("ShaderNodeUVMap")
    sep = t_.nodes.new("ShaderNodeSeparateXYZ"); t_.links.new(tc.outputs[0], sep.inputs[0])
    ramp = t_.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    for j, (pos, col) in enumerate(flow["colors"]):
        e = els[j] if j < 2 else els.new(pos); e.position = pos; e.color = (*col, 1)
    t_.links.new(sep.outputs[0], ramp.inputs[0])
    clock = node_value(t_, "clock", [(1, 0.0), (NF, NF / FPS)])
    for fc in m.node_tree.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    # dashes: fract(u*total/dash - t*speed/dash)
    a1 = t_.nodes.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; a1.inputs[1].default_value = total / flow["dash"]
    t_.links.new(sep.outputs[0], a1.inputs[0])
    a2 = t_.nodes.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; a2.inputs[1].default_value = flow["speed"] / flow["dash"]
    t_.links.new(clock.outputs[0], a2.inputs[0])
    a3 = t_.nodes.new("ShaderNodeMath"); a3.operation = "SUBTRACT"; t_.links.new(a1.outputs[0], a3.inputs[0]); t_.links.new(a2.outputs[0], a3.inputs[1])
    fr = t_.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; t_.links.new(a3.outputs[0], fr.inputs[0])
    pk = t_.nodes.new("ShaderNodeMapRange"); pk.inputs[1].default_value = 0.72; pk.inputs[2].default_value = 1.0; pk.inputs[3].default_value = 0.0; pk.inputs[4].default_value = 1.0
    pk.interpolation_type = "SMOOTHERSTEP"; t_.links.new(fr.outputs[0], pk.inputs[0])
    # reveal front: only u < reveal glows (the flow travels in the first time it starts)
    rv = node_value(t_, "reveal", flow["reveal"])
    lt = t_.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; t_.links.new(sep.outputs[0], lt.inputs[0]); t_.links.new(rv.outputs[0], lt.inputs[1])
    on = node_value(t_, "on", flow.get("on", [(1, 1.0)]))
    k1 = t_.nodes.new("ShaderNodeMath"); k1.operation = "MULTIPLY"; t_.links.new(pk.outputs[0], k1.inputs[0]); t_.links.new(lt.outputs[0], k1.inputs[1])
    k2 = t_.nodes.new("ShaderNodeMath"); k2.operation = "MULTIPLY"; t_.links.new(k1.outputs[0], k2.inputs[0]); t_.links.new(on.outputs[0], k2.inputs[1])
    k3 = t_.nodes.new("ShaderNodeMath"); k3.operation = "MULTIPLY"; k3.inputs[1].default_value = flow["strength"]; t_.links.new(k2.outputs[0], k3.inputs[0])
    t_.links.new(ramp.outputs[0], b.inputs["Emission Color"]); t_.links.new(k3.outputs[0], b.inputs["Emission Strength"])
    o.data.materials.append(m)
    return o, total

HOT, LIQ, COLD, SUCT = (1.0, 0.18, 0.08), (1.0, 0.55, 0.12), (0.25, 0.75, 1.0), (0.3, 0.55, 1.0)
cp = M("copper_pipe", (0.80, 0.42, 0.24), 0.28, 1.0)
foam = M("insulation", (0.03, 0.03, 0.035), 0.75, 0.0)
cmp_top = CMP + Vector((0, 0, 0.012 + 0.32 + 0.04))
# discharge: compressor -> over the bay -> condenser top inlet         (hot gas)
discharge = [cmp_top, cmp_top + Vector((0, 0, 0.06)), u(0.22, 0.13, 0.86 + 0.04), u(0.22, 0.13, 0.42), u(0.22, 0.02, 0.42), u(0.22, 0.02, 0.37)]
tube("ref_discharge", discharge, 0.011, cp, dict(colors=[(0, HOT), (1, HOT)], speed=0.35, dash=0.09, strength=4.5, reveal=[(1, 0), (150, 0), (205, 1.02)]))
# condenser outlet -> receiver -> EEV -> evaporator inlet              (warm liquid, then ice-cold after the EEV)
liquid = [u(0.27, 0.03, 0.24), u(0.28, 0.06, 0.24), u(0.28, 0.10, 0.24), REC + Vector((0.0, 0, 0.36)), REC + Vector((-0.06, 0, 0.40)),
          EEV + Vector((0.07, 0, 0)), EEV + Vector((-0.07, 0, 0)), u(-0.30, 0.11, 0.36), u(-0.30, -0.12, 0.36), u(-0.30, -0.12, 0.18), u(-0.27, -0.12, 0.18)]
tube("ref_liquid", liquid, 0.008, cp, dict(colors=[(0, LIQ), (0.55, LIQ), (0.62, COLD), (1, COLD)], speed=0.28, dash=0.07, strength=4.5,
     reveal=[(1, 0), (300, 0), (480, 1.02)]))
# evaporator outlet -> suction line up the left wall -> compressor     (cool vapour, insulated)
suction = [u(-0.27, -0.12, 0.13), u(-0.31, -0.12, 0.13), u(-0.31, 0.12, 0.13), u(-0.31, 0.12, 0.47), u(0.05, 0.12, 0.47),
           CMP + Vector((-0.11, 0.0, 0.16)), CMP + Vector((-0.095, 0.0, 0.16))]
tube("ref_suction", suction, 0.014, foam, dict(colors=[(0, SUCT), (1, SUCT)], speed=0.3, dash=0.09, strength=3.5, reveal=[(1, 0), (560, 0), (640, 1.02)]))
# air-side branch, live only while the hot tank is satisfied: 4-way valve -> finned coil -> receiver
airside = [cmp_top + Vector((0, 0, 0.06)), FWV + Vector((0.07, 0, 0)), FWV + Vector((-0.07, 0, 0)), u(-0.23, 0.10, 0.80),
           u(-0.23, -0.10, 0.80), u(-0.23, -0.10, 0.55), u(-0.23, 0.12, 0.52), REC + Vector((0, 0.0, 0.42))]
tube("ref_airside", airside, 0.010, cp, dict(colors=[(0, HOT), (0.45, (1.0, 0.4, 0.1)), (1, LIQ)], speed=0.4, dash=0.08, strength=5,
     reveal=[(1, 0), (690, 0), (735, 1.02)], on=[(1, 0.0), (689, 0.0), (692, 1.0), (775, 1.0), (790, 0.0)]))

# ---------------------------------------------------------------- the lab: floor, test pad, light rigs, two tanks
floor_m = bpy.data.materials.new("floor"); floor_m.use_nodes = True
fn = floor_m.node_tree; fb = fn.nodes["Principled BSDF"]
fb.inputs["Base Color"].default_value = (0.032, 0.036, 0.042, 1); fb.inputs["Roughness"].default_value = 0.22
nz = fn.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nz.inputs["Detail"].default_value = 6
rr = fn.nodes.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.25; rr.inputs[4].default_value = 0.5
fn.links.new(nz.outputs[0], rr.inputs[0]); fn.links.new(rr.outputs[0], fb.inputs["Roughness"])
prim("plane", "floor", floor_m, loc=(0, 0, 0), size=40)
pad = prim("cylinder", "test_pad", M("pad", (0.10, 0.11, 0.125), 0.35, 0.3), loc=(0, 0, 0.02), radius=1.05, depth=0.04, vertices=128)
ring = prim("torus", "pad_ring", M("pad_led", (0, 0, 0), emit=((0.35, 0.75, 1.0), 0)), loc=(0, 0, 0.041), major_radius=1.04, minor_radius=0.006, major_segments=192, minor_segments=8)
for o_ in [unit, fan_root, shroud, backplate, rotor, guard]:
    if o_.parent is None: o_.location.z += 0.04
for o_ in sc.objects:
    if o_.name.startswith(("comp", "coil", "receiver", "eev", "fourway", "plc", "upper_cavity", "ref_")) and o_.parent is None:
        o_.location.z += 0.04
# back wall with vertical light slots, overhead soft boxes (they switch on one by one in the intro)
wall_m = M("wall", (0.035, 0.04, 0.05), 0.6)
prim("cube", "back_wall", wall_m, loc=(0, 4.2, 2.5), scale=(9, 0.1, 2.5))
prim("cube", "side_wall", wall_m, loc=(-5.5, 0, 2.5), scale=(0.1, 9, 2.5))
lamp_mats = []
for i, x in enumerate([-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6]):
    lm = M(f"slot{i}", (0, 0, 0), emit=((0.75, 0.88, 1.0), 0)); lamp_mats.append(lm)
    prim("cube", f"slot{i}", lm, loc=(x, 4.08, 2.0), scale=(0.025, 0.01, 1.4))
    b = lm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in [(1, 0), (8 + i * 4, 0), (14 + i * 4, 9), (16 + i * 4, 6)]:
        b.default_value = v; b.keyframe_insert("default_value", frame=f)
def area(name, loc, target, energy_keys, size=(1.2, 0.5), color=(1, 0.97, 0.94)):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = size; l.data.color = color; l.location = loc
    l.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    for f, v in energy_keys:
        l.data.energy = v; l.data.keyframe_insert("energy", frame=f)
    return l
area("key", (-2.2, -2.6, 3.4), (0, 0, 0.7), [(1, 0), (20, 0), (34, 600)], (2.2, 1.0))
area("rim", (2.4, 2.4, 2.6), (0, 0, 0.8), [(1, 0), (28, 0), (40, 450)], (1.6, 0.6), (0.75, 0.86, 1.0))
area("fill", (2.8, -2.0, 1.2), (0, 0, 0.6), [(1, 0), (34, 0), (46, 140)], (1.2, 1.2))
area("top", (0, 0, 3.4), (0, 0, 0), [(1, 0), (14, 0), (26, 220)], (1.6, 1.6))
pr = ring.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, v in [(1, 0), (40, 0), (60, 4), (870, 4), (900, 6)]:
    pr.default_value = v; pr.keyframe_insert("default_value", frame=f)

def tank(name, loc, band, label_col, h=1.5, r=0.28):
    t = prim("cylinder", name, M(name + "_m", (0.86, 0.87, 0.88), 0.32, 0.15, coat=0.4), loc=(loc[0], loc[1], h / 2 + 0.04), radius=r, depth=h, vertices=96)
    prim("uv_sphere", name + "_cap", t.data.materials[0], loc=(loc[0], loc[1], h + 0.04), radius=r, segments=64, ring_count=32).scale = (1, 1, 0.25)
    prim("cylinder", name + "_band", M(name + "_band", band, 0.4), loc=(loc[0], loc[1], h * 0.82), radius=r + 0.003, depth=0.06, vertices=96)
    gm = M(name + "_glow", (0, 0, 0), emit=(label_col, 0))
    g = prim("cylinder", name + "_gauge", gm, loc=(loc[0], loc[1] - r - 0.002, h * 0.45), rot=(math.pi / 2, 0, 0), radius=0.05, depth=0.01, vertices=48)
    return t, gm
HOT_T = (-1.75, 0.55); COLD_T = (-1.75, -0.55)
_, hot_glow = tank("hot_tank", HOT_T, (0.75, 0.08, 0.06), (1.0, 0.45, 0.15))
_, cold_glow = tank("cold_tank", COLD_T, (0.06, 0.32, 0.75), (0.3, 0.75, 1.0))
for gm, keys in [(hot_glow, [(1, 0), (320, 0), (360, 6)]), (cold_glow, [(1, 0), (590, 0), (630, 6)])]:
    s_ = gm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in keys: s_.default_value = v; s_.keyframe_insert("default_value", frame=f)
# water loops: out of the unit's open left side, along the floor to the tanks (insulated, glowing when running)
side_x = -0.335 * S
hot_loop = [u(-0.03, 0.0, 0.33) + Vector((0, 0, 0.04)), Vector((side_x - 0.05, 0.0, 0.33 * S + 0.04)), Vector((side_x - 0.25, 0.0, 0.33 * S + 0.04)),
            Vector((side_x - 0.25, 0.0, 0.12)), Vector((HOT_T[0] + 0.45, HOT_T[1], 0.12)), Vector((HOT_T[0] + 0.28, HOT_T[1], 0.12)), Vector((HOT_T[0] + 0.28, HOT_T[1], 0.5))]
tube("water_hot", hot_loop, 0.022, foam, dict(colors=[(0, (1.0, 0.30, 0.04)), (1, (1.0, 0.36, 0.05))], speed=0.5, dash=0.12, strength=3.0, reveal=[(1, 0), (305, 0), (355, 1.02)]))
cold_loop = [u(-0.27, 0.05, 0.10) + Vector((0, 0, 0.04)), Vector((side_x - 0.05, 0.05, 0.10 * S + 0.04)), Vector((side_x - 0.2, 0.05, 0.10 * S + 0.04)),
             Vector((side_x - 0.2, 0.05, 0.08)), Vector((COLD_T[0] + 0.45, COLD_T[1], 0.08)), Vector((COLD_T[0] + 0.28, COLD_T[1], 0.08)), Vector((COLD_T[0] + 0.28, COLD_T[1], 0.45))]
tube("water_cold", cold_loop, 0.022, foam, dict(colors=[(0, (0.08, 0.5, 1.0)), (1, (0.1, 0.55, 1.0))], speed=0.5, dash=0.12, strength=3.0, reveal=[(1, 0), (575, 0), (625, 1.02)]))

# internal parts fade in with the x-ray (they are inside a closed box; alpha keeps them out of the hero shots)
for m in xray_mats + [cp, foam] + [m for m in bpy.data.materials if m.name.startswith("ref_")]:
    b = m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
    for f, v in [(1, 0.0), (130, 0.0), (165, 1.0), (790, 1.0), (822, 0.0)]:
        b.default_value = v; b.keyframe_insert("default_value", frame=f)
# the external water loops stay visible (they're outside the box); give them their own opaque copies
for n in ("water_hot", "water_cold"):
    o_ = bpy.data.objects[n]; m = o_.data.materials[0]
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0
    if m.node_tree.animation_data and m.node_tree.animation_data.action:
        for fc in list(m.node_tree.animation_data.action.fcurves):
            if "Alpha" in fc.data_path or 'inputs[4]' in fc.data_path: m.node_tree.animation_data.action.fcurves.remove(fc)

# ---------------------------------------------------------------- warm-air streaks leaving the fan (air-side balancing)
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); rng = np.random.default_rng(3)
for i in range(55):
    a = rng.uniform(0, 2 * math.pi); r = FAN_R * math.sqrt(rng.uniform(0.05, 1))
    base = FAN_C + Vector((r * math.cos(a), -0.02, r * math.sin(a))); d = Vector((r * math.cos(a) * 0.18, -1, r * math.sin(a) * 0.18 + 0.08)).normalized()
    L_ = rng.uniform(0.3, 0.55); w_ = 0.012
    side = d.cross(Vector((0, 0, 1))).normalized() * w_
    vs = [bm.verts.new(base - side), bm.verts.new(base + side), bm.verts.new(base + side + d * L_), bm.verts.new(base - side + d * L_)]
    f = bm.faces.new(vs); off = rng.uniform(0, 1)
    for lp, uvv in zip(f.loops, ((off, 0), (off, 0), (off, 1), (off, 1))): lp[uvl].uv = uvv
me = bpy.data.meshes.new("air"); bm.to_mesh(me); bm.free()
air = obj("warm_air", me); air.location.z += 0.04
am = bpy.data.materials.new("air_m"); am.use_nodes = True; an = am.node_tree
for n in list(an.nodes):
    if n.type != "OUTPUT_MATERIAL": an.nodes.remove(n)
uvm = an.nodes.new("ShaderNodeUVMap"); sp_ = an.nodes.new("ShaderNodeSeparateXYZ"); an.links.new(uvm.outputs[0], sp_.inputs[0])
ck = node_value(an, "clock", [(1, 0.0), (NF, NF / FPS)])
for fc in am.node_tree.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = "LINEAR"
m1 = an.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = 1.4; an.links.new(ck.outputs[0], m1.inputs[0])
m2 = an.nodes.new("ShaderNodeMath"); m2.operation = "SUBTRACT"; an.links.new(sp_.outputs[1], m2.inputs[0]); an.links.new(m1.outputs[0], m2.inputs[1])
m3 = an.nodes.new("ShaderNodeMath"); m3.operation = "ADD"; an.links.new(m2.outputs[0], m3.inputs[0]); an.links.new(sp_.outputs[0], m3.inputs[1])
fr_ = an.nodes.new("ShaderNodeMath"); fr_.operation = "FRACT"; an.links.new(m3.outputs[0], fr_.inputs[0])
pk_ = an.nodes.new("ShaderNodeMapRange"); pk_.inputs[1].default_value = 0.0; pk_.inputs[2].default_value = 0.6; pk_.interpolation_type = "SMOOTHERSTEP"; an.links.new(fr_.outputs[0], pk_.inputs[0])
inv = an.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; an.links.new(sp_.outputs[1], inv.inputs[1])
mm = an.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; an.links.new(pk_.outputs[0], mm.inputs[0]); an.links.new(inv.outputs[0], mm.inputs[1])
onv = node_value(an, "on", [(1, 0.0), (700, 0.0), (725, 1.0), (775, 1.0), (795, 0.0)])
mm2 = an.nodes.new("ShaderNodeMath"); mm2.operation = "MULTIPLY"; an.links.new(mm.outputs[0], mm2.inputs[0]); an.links.new(onv.outputs[0], mm2.inputs[1])
emi = an.nodes.new("ShaderNodeEmission"); emi.inputs["Color"].default_value = (1.0, 0.5, 0.2, 1)
ek = an.nodes.new("ShaderNodeMath"); ek.operation = "MULTIPLY"; ek.inputs[1].default_value = 0.6; an.links.new(mm2.outputs[0], ek.inputs[0]); an.links.new(ek.outputs[0], emi.inputs["Strength"])
trn = an.nodes.new("ShaderNodeBsdfTransparent"); mx_ = an.nodes.new("ShaderNodeMixShader")
fadeA = an.nodes.new("ShaderNodeMath"); fadeA.operation = "MULTIPLY"; fadeA.inputs[1].default_value = 0.45; an.links.new(mm2.outputs[0], fadeA.inputs[0])
an.links.new(fadeA.outputs[0], mx_.inputs[0]); an.links.new(trn.outputs[0], mx_.inputs[1]); an.links.new(emi.outputs[0], mx_.inputs[2])
an.links.new(mx_.outputs[0], an.nodes["Material Output"].inputs["Surface"])
air.data.materials.append(am)

# ---------------------------------------------------------------- camera: one continuous move through the sections
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("cam_target", None); sc.collection.objects.link(tgt)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cam.data.lens = 35; cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = 4.0
SHOTS = [  # frame, camera position, look-at, lens
    (1, (3.6, -4.4, 0.55), (0, 0, 0.75), 35), (110, (2.0, -2.9, 1.15), (0, 0, 0.72), 35),
    (180, (1.25, -1.75, 1.55), (0.22, 0.05, 1.05), 40), (262, (0.95, -1.35, 1.45), (0.22, 0.08, 1.0), 45),
    (330, (0.75, -1.25, 0.62), (0.12, 0.0, 0.47), 40), (410, (0.55, -1.15, 0.55), (0.05, 0.0, 0.42), 42),
    (470, (1.15, -0.9, 0.62), (0.38, 0.14, 0.42), 40), (530, (1.05, -0.95, 0.55), (0.32, 0.14, 0.38), 42),
    (590, (-0.85, -1.35, 0.42), (-0.2, 0.0, 0.26), 38), (650, (-1.25, -1.45, 0.5), (-0.6, 0.0, 0.3), 32),
    (700, (0.35, -2.25, 1.55), (-0.08, -0.3, 1.0), 38), (770, (0.15, -2.55, 1.35), (-0.05, -0.6, 0.95), 35),
    (820, (2.3, -3.1, 1.05), (-0.4, 0, 0.7), 32), (900, (3.0, -2.6, 0.95), (-0.45, 0, 0.7), 32)]
for f, p, t, lens in SHOTS:
    cam.location = p; cam.keyframe_insert("location", frame=f)
    tgt.location = t; tgt.keyframe_insert("location", frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
for o_ in (cam, tgt, cam.data):
    for fc in o_.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"

# ---------------------------------------------------------------- render settings
w = bpy.data.worlds.new("lab"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.015, 0.02, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
sc.render.engine = "CYCLES"
sc.cycles.samples = 96; sc.cycles.adaptive_threshold = 0.025; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 24; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.45
sc.render.resolution_x = 1920; sc.render.resolution_y = 1080; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "8"
sc.use_nodes = True                                              # soft bloom on the glowing flows and light slots
ct = sc.node_tree
for n in list(ct.nodes): ct.nodes.remove(n)
rl = ct.nodes.new("CompositorNodeRLayers"); gl = ct.nodes.new("CompositorNodeGlare"); co_ = ct.nodes.new("CompositorNodeComposite")
gl.glare_type = "FOG_GLOW"; gl.quality = "HIGH"; gl.threshold = 1.0; gl.size = 8; gl.mix = -0.72
ct.links.new(rl.outputs["Image"], gl.inputs["Image"]); ct.links.new(gl.outputs["Image"], co_.inputs["Image"])
bpy.ops.file.pack_all()                                          # textures travel inside the .blend (cloud render)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "machine_scene.blend"))

# ---------------------------------------------------------------- label anchors in screen space, per frame (for the 2D overlay)
from bpy_extras.object_utils import world_to_camera_view
ANCHORS = {"compressor": CMP + Vector((0, 0, 0.30)), "condenser": u(0.15, -0.06, 0.37), "receiver": REC + Vector((0, -0.05, 0.30)),
           "eev": EEV + Vector((0, -0.03, 0.04)), "evaporator": u(-0.05, -0.06, 0.20), "coil": u(-0.28, -0.10, 0.70),
           "fan": FAN_C + Vector((FAN_R * 0.75, -0.02, FAN_R * 0.6)), "hot_tank": Vector((HOT_T[0], HOT_T[1] - 0.28, 1.0)),
           "cold_tank": Vector((COLD_T[0], COLD_T[1] - 0.28, 1.0)), "fourway": FWV, "plc": u(0.30, 0.08, 0.72)}
for k in ANCHORS: ANCHORS[k] = ANCHORS[k] + Vector((0, 0, 0.04)) if k not in ("hot_tank", "cold_tank") else ANCHORS[k]
res = {}
for f in range(1, NF + 1):
    sc.frame_set(f)
    row = {}
    for k, p in ANCHORS.items():
        v = world_to_camera_view(sc, cam, p)
        row[k] = [round(v.x * 1920, 1), round((1 - v.y) * 1080, 1), round(v.z, 3)]
    res[f] = row
json.dump({"fps": FPS, "frames": NF, "sections": SECTIONS, "anchors": res}, open(os.path.join(W, "anchors.json"), "w"))
print("scene saved", NF, "frames")
