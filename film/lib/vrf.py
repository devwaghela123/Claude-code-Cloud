"""A generic, unbadged VRF outdoor unit for the like-for-like comparison: a top-discharge box of realistic size
(about 0.93 x 0.77 x 1.66 m, the size class of a 10 HP single-fan residential VRF), coil grilles on three sides,
one fan under a top guard, a plain service panel. No logo, no brand shapes.
"""
import math

import bpy
from mathutils import Vector

import avitor


def build_vrf_unit(coll, location, rot_z=0.0, W=0.93, D=0.77, H=1.66):
    M = avitor.materials()
    shell = avitor.mat_powder("VRF_shell", (0.80, 0.80, 0.78), rough=0.42)
    fins = avitor.mat_fins("VRF_fins")
    before = set(bpy.data.objects)
    hw, hd = W / 2, D / 2
    base = 0.10
    avitor.box("VRF_base", coll, (-hw, -hd, 0.0), (hw, hd, base), M["dark"], bevel=0.004)
    # corner posts and the top deck
    for sx in (-1, 1):
        for sy in (-1, 1):
            avitor.box("VRF_post", coll, (sx * hw - (0.05 if sx > 0 else 0), sy * hd - (0.05 if sy > 0 else 0), base),
                       (sx * hw + (0.0 if sx > 0 else 0.05), sy * hd + (0.0 if sy > 0 else 0.05), H - 0.22), shell, bevel=0.006)
    avitor.box("VRF_top", coll, (-hw - 0.005, -hd - 0.005, H - 0.22), (hw + 0.005, hd + 0.005, H - 0.02), shell, bevel=0.008)
    # coil faces (back and both sides) seen through a wire grille; the front is a plain panel with the service door
    avitor.box("VRF_coil_back", coll, (-hw + 0.05, hd - 0.04, base + 0.02), (hw - 0.05, hd - 0.01, H - 0.24), fins, bevel=0)
    for sx in (-1, 1):
        x0 = sx * hw - (0.04 if sx > 0 else -0.01)
        avitor.box("VRF_coil_side", coll, (min(x0, x0 + 0.03), -hd + 0.05, base + 0.02), (max(x0, x0 + 0.03), hd - 0.05, H - 0.24), fins, bevel=0)
    n = 22
    for i in range(n):                                            # horizontal guard wires over the coil faces
        z = base + 0.04 + (H - 0.30 - base) * i / (n - 1)
        avitor.box("VRF_wire", coll, (-hw + 0.05, hd - 0.003, z), (hw - 0.05, hd + 0.002, z + 0.004), M["grille"], bevel=0)
        for sx in (-1, 1):
            avitor.box("VRF_wire", coll, (sx * hw - 0.002, -hd + 0.05, z), (sx * hw + 0.003, hd - 0.05, z + 0.004), M["grille"], bevel=0)
    avitor.box("VRF_front", coll, (-hw + 0.05, -hd, base), (hw - 0.05, -hd + 0.02, H - 0.22), shell, bevel=0.004)
    avitor.box("VRF_service", coll, (hw - 0.36, -hd - 0.004, 0.55), (hw - 0.07, -hd + 0.002, 1.05), shell, bevel=0.003)
    avitor.box("VRF_label", coll, (-hw + 0.12, -hd - 0.004, 1.18), (-hw + 0.30, -hd + 0.002, 1.24), avitor.mat_basic("VRF_label", (0.9, 0.9, 0.88), 0.5), bevel=0.001)
    # top discharge: fan under a round guard, axis up
    fan_parts = set(bpy.data.objects)
    rot = avitor.build_fan(coll, M, (0.0, 0.0, 0.0), 0.31)
    fan_objs = [o for o in set(bpy.data.objects) - fan_parts]
    holder = bpy.data.objects.new("VRF_fan_holder", None)
    coll.objects.link(holder)
    for o in fan_objs:
        if o.parent is None:
            o.parent = holder
    holder.rotation_euler = (-math.pi / 2, 0, 0)                 # the fan faced -y; now its guard faces up
    holder.location = (0, 0, H + 0.004)
    avitor.cyl("VRF_bell", coll, 0.33, 0.04, (0, 0, H - 0.01), (0, 0, 0), M["dark"], verts=96)
    # refrigerant service valves on the right side, low (liquid and gas)
    stubs = []
    for k, (z, r) in enumerate(((0.32, 0.012), (0.42, 0.020))):
        p = Vector((hw + 0.03, -hd + 0.12, z))
        avitor.cyl("VRF_valve", coll, r + 0.006, 0.06, (p.x - 0.02, p.y, p.z), (0, math.pi / 2, 0), M["steel"], bevel=0.002)
        stubs.append(p)
    rig = bpy.data.objects.new("vrf_rig", None)
    coll.objects.link(rig)
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not rig:
            o.parent = rig
    rig.location = location
    rig.rotation_euler = (0, 0, rot_z)
    bpy.context.view_layer.update()
    return rig, [rig.matrix_world @ s for s in stubs]
