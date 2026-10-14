"""Shared scene helpers: asset import, world-space UVs, lights, camera, render settings."""
import math
import os
import bpy
import bmesh
from mathutils import Vector

ASSETS = os.environ.get("ASSETS", "")


def look_at(ob, target):
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (Vector(target) - ob.location).to_track_quat("-Z", "Y")


def append_asset(blend, coll, location=(0, 0, 0), rot_z=0.0, scale=1.0, name=None):
    """Append every object of an asset .blend under one empty, placed and scaled."""
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = src.objects
    holder = bpy.data.objects.new(name or os.path.basename(blend).split(".")[0], None)
    coll.objects.link(holder)
    for ob in dst.objects:
        if ob is None or ob.type in {"CAMERA", "LIGHT"}:
            continue
        coll.objects.link(ob)
        if ob.parent is None:
            ob.parent = holder
    holder.location = location
    holder.rotation_euler = (0, 0, rot_z)
    holder.scale = (scale,) * 3
    return holder


def material_from(blend):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.materials = [m for m in src.materials if not m.startswith("Dots")][:1]
    return dst.materials[0]


def world_uv(ob, tile):
    """Box-project UVs in world space so textures keep real-world size on any box."""
    bpy.context.view_layer.update()
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new()
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active
    mw = ob.matrix_world
    for f in bm.faces:
        n = (mw.to_3x3() @ f.normal)
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            p = mw @ lp.vert.co
            u, v = [(p.y, p.z), (p.x, p.z), (p.x, p.y)][ax]
            lp[uv].uv = (u / tile, v / tile)
    bm.to_mesh(me)
    bm.free()


def slab(name, coll, mn, mx, mat, tile=2.0, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(tuple(mn[i] + (v.co[i] + 0.5) * (mx[i] - mn[i]) for i in range(3)))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(mat)
    world_uv(ob, tile)
    if bevel:
        b = ob.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 3
        b.limit_method = "ANGLE"
    return ob


def hdri_world(path, rot_deg=0.0, strength=1.0):
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(path)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot_deg))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


def sun(azimuth_deg, elevation_deg, strength, color=(1.0, 0.72, 0.45), angle_deg=1.0):
    """Sun shining FROM the given azimuth (0 = +X, 90 = +Y) and elevation."""
    a, e = math.radians(azimuth_deg), math.radians(elevation_deg)
    d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    bpy.ops.object.light_add(type="SUN")
    s = bpy.context.object
    s.data.energy = strength
    s.data.color = color
    s.data.angle = math.radians(angle_deg)
    s.rotation_mode = "QUATERNION"
    s.rotation_quaternion = (-d).to_track_quat("-Z", "Y")
    return s


def render_settings(sc, width=1280, height=720, fps=24, samples=192, motion_blur=True):
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.adaptive_threshold = 0.015
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.render.use_motion_blur = motion_blur
    sc.render.motion_blur_shutter = 0.5
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.cycles.max_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False


def key(ob, path, frame, value, index=-1):
    setattr(ob, path, value) if index < 0 else getattr(ob, path).__setitem__(index, value)
    ob.keyframe_insert(path, frame=frame, index=index)


def glass_material(name="glass_railing"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.86, 0.95, 0.93, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.01
    b.inputs["IOR"].default_value = 1.5
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.92, 0.97, 0.95, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes["Material Output"]
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(b.outputs["BSDF"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def glass_railing(coll, start, end, upstand_mat, rail_mat, height=1.05, upstand=0.15):
    """Concrete upstand + frameless glass + steel cap rail, along a straight line."""
    start, end = Vector(start), Vector(end)
    d = end - start
    n = Vector((-d.y, d.x, 0)).normalized() * 0.1
    mn = Vector((min(start.x, end.x), min(start.y, end.y), 0)) - Vector((abs(n.x), abs(n.y), 0))
    mx = Vector((max(start.x, end.x), max(start.y, end.y), 0)) + Vector((abs(n.x), abs(n.y), 0))
    slab("upstand", coll, (mn.x, mn.y, 0), (mx.x, mx.y, upstand), upstand_mat, tile=2.0, bevel=0.004)
    g = Vector((abs(n.x), abs(n.y), 0)) * 0.94
    slab("glass", coll, (mn.x + g.x, mn.y + g.y, upstand), (mx.x - g.x, mx.y - g.y, height - 0.04), glass_material())
    slab("cap_rail", coll, (mn.x + g.x * 0.6, mn.y + g.y * 0.6, height - 0.04), (mx.x - g.x * 0.6, mx.y - g.y * 0.6, height),
         rail_mat, bevel=0.008)


def face(holder, facing_deg):
    """Rotate an appended asset so its front faces the given world azimuth (0 = +X, 90 = +Y).
    The back of a seat is where its tallest geometry is; the front is the opposite side."""
    holder.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in holder.children_recursive if ob.type == "MESH"
           for c in ob.bound_box]
    vs = [ob.matrix_world @ v.co for ob in holder.children_recursive if ob.type == "MESH" for v in ob.data.vertices]
    zmin, zmax = min(p.z for p in pts), max(p.z for p in pts)
    cx = sum(p.x for p in pts) / len(pts)
    cy = sum(p.y for p in pts) / len(pts)
    hi = [v for v in vs if v.z > zmin + 0.75 * (zmax - zmin)] or vs
    bx = sum(v.x for v in hi) / len(hi) - cx
    by = sum(v.y for v in hi) / len(hi) - cy
    front_now = math.atan2(-by, -bx)
    holder.rotation_euler = (0, 0, math.radians(facing_deg) - front_now)
