"""Night Mumbai for Film 01: a dusk-to-night gradient sky and distant towers with lit windows (no photos, no HDRI).

Shared by the v9 flat, the v10 tower exterior and the hotel plant deck, so every shot sits in the same city.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import avitor
import kit


def night_world(sc, name="v10_world"):
    world = bpy.data.worlds.new(name)
    sc.world = world
    world.use_nodes = True
    wn = world.node_tree
    bg = wn.nodes["Background"]
    tc = wn.nodes.new("ShaderNodeTexCoord")
    sep = wn.nodes.new("ShaderNodeSeparateXYZ")
    wn.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    ramp = wn.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.020, 0.018, 0.030, 1)      # haze over the city
    cr.elements[1].position, cr.elements[1].color = 0.52, (0.012, 0.022, 0.060, 1)     # deep navy overhead
    cr.elements.new(0.08).color = (0.115, 0.060, 0.070, 1)                              # last warm band on the horizon
    cr.elements.new(0.20).color = (0.040, 0.040, 0.090, 1)
    mr = wn.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.15, 1.0
    wn.links.new(sep.outputs["Z"], mr.inputs["Value"])
    wn.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    wn.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    return world


def window_material(name="tower_windows", centre=(3.5, 8.6, 0.0), lit=0.90, strength=3.5, cell=(4.0, 3.4)):
    """Facade windows from a brick texture on facade coordinates; a random quarter lit; distance haze dims the far ones."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.010, 0.011, 0.015, 1)
    pb.inputs["Roughness"].default_value = 0.4
    co = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 1.1
    br.inputs["Brick Width"].default_value = cell[0]
    br.inputs["Row Height"].default_value = cell[1]
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value = (1, 1, 1, 1), (1, 1, 1, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Object"], sx.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "ADD"
    nt.links.new(sx.outputs["X"], ad.inputs[0])
    nt.links.new(sx.outputs["Y"], ad.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(ad.outputs[0], cb.inputs["X"])
    nt.links.new(sx.outputs["Z"], cb.inputs["Y"])
    nt.links.new(cb.outputs["Vector"], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexWhiteNoise")
    nz.noise_dimensions = "3D"
    snap = nt.nodes.new("ShaderNodeVectorMath")
    snap.operation = "SNAP"
    snap.inputs[1].default_value = (cell[0], cell[0], cell[1])
    nt.links.new(co.outputs["Object"], snap.inputs[0])
    nt.links.new(snap.outputs[0], nz.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = lit
    nt.links.new(nz.outputs["Value"], gt.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(br.outputs["Color"], mul.inputs[0])
    nt.links.new(gt.outputs[0], mul.inputs[1])
    pb.inputs["Emission Color"].default_value = (1.0, 0.78, 0.50, 1)
    st = nt.nodes.new("ShaderNodeMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = strength
    nt.links.new(mul.outputs[0], st.inputs[0])
    dv = nt.nodes.new("ShaderNodeVectorMath")
    dv.operation = "DISTANCE"
    dv.inputs[1].default_value = centre
    nt.links.new(co.outputs["Object"], dv.inputs[0])
    hz = nt.nodes.new("ShaderNodeMapRange")
    hz.inputs["From Min"].default_value, hz.inputs["From Max"].default_value = 500.0, 1700.0
    hz.inputs["To Min"].default_value, hz.inputs["To Max"].default_value = 1.0, 0.25
    nt.links.new(dv.outputs["Value"], hz.inputs["Value"])
    fade = nt.nodes.new("ShaderNodeMath")
    fade.operation = "MULTIPLY"
    nt.links.new(st.outputs[0], fade.inputs[0])
    nt.links.new(hz.outputs["Result"], fade.inputs[1])
    nt.links.new(fade.outputs[0], pb.inputs["Emission Strength"])
    return m


def towers(coll, centre, ground=-95.0, arc=(-15, 165), n=520, dist=(550, 1600), seed=11, heading=0.0):
    """Distant towers on an arc around `centre` (degrees from +x, rotated by `heading`), as one mesh."""
    random.seed(seed)
    wm = window_material(centre=(centre[0], centre[1], 0.0))
    bm = bmesh.new()
    for _ in range(n):
        ang = math.radians(random.uniform(*arc) + heading)
        d = random.uniform(*dist)
        cx, cy = centre[0] + d * math.cos(ang), centre[1] + d * math.sin(ang)
        w, dd = random.uniform(18, 40), random.uniform(18, 40)
        h = random.uniform(35, 105) if random.random() < 0.85 else random.uniform(105, 150)
        for v in bmesh.ops.create_cube(bm, size=1.0)["verts"]:
            v.co = Vector((cx + v.co.x * w, cy + v.co.y * dd, ground + (v.co.z + 0.5) * h))
    mesh = bpy.data.meshes.new("city")
    bm.to_mesh(mesh)
    bm.free()
    city = bpy.data.objects.new("city", mesh)
    coll.objects.link(city)
    mesh.materials.append(wm)
    city.visible_shadow = False
    kit.slab("city_ground", coll, (centre[0] - 2000, centre[1] - 2000, ground - 1), (centre[0] + 2000, centre[1] + 2000, ground),
             avitor.mat_basic("ground_dark", (0.008, 0.008, 0.01), 0.9))
    return city
