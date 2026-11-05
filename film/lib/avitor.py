"""AVITOR unit, hot-water tank, galvanised stand and insulated pipework.

Metres. Unit origin = centre of its footprint at the base of the cabinet.
Front (fan) face looks down -Y, coil face +Y, water connections on -X.
Proportions follow the reference installation photo: a deep cabinet with a
large fan behind a ring-and-X guard.
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

W, D, H = 0.99, 0.46, 1.27     # 5 TR, deck spec sheet: 990 x 460 x 1270 mm
POST = 0.05
RED = (0.62, 0.004, 0.012)
BLUE = (0.002, 0.045, 0.70)


# ---------------------------------------------------------------- materials
def _new(name):
    m = bpy.data.materials.get(name)
    if m:
        return m, None
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes["Principled BSDF"]


def _grime(nt, b, base, dark, ao_dist=0.06, bottom=None):
    """Darken crevices (AO) and, optionally, the lower part of the object: dust and rain marks."""
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = ao_dist
    ao.samples = 8
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*dark, 1)
    mix.inputs["B"].default_value = (*base, 1)
    fac = ao.outputs["AO"]
    if bottom is not None:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])
        rng = nt.nodes.new("ShaderNodeMapRange")
        rng.inputs["From Min"].default_value = bottom[0]
        rng.inputs["From Max"].default_value = bottom[1]
        rng.inputs["To Min"].default_value = 0.55
        rng.inputs["To Max"].default_value = 1.0
        nt.links.new(sep.outputs["Z"], rng.inputs["Value"])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 3.0
        nz.inputs["Detail"].default_value = 6.0
        streak = nt.nodes.new("ShaderNodeMath")
        streak.operation = "MULTIPLY_ADD"
        nt.links.new(nz.outputs["Fac"], streak.inputs[0])
        streak.inputs[1].default_value = 0.25
        nt.links.new(rng.outputs["Result"], streak.inputs[2])
        both = nt.nodes.new("ShaderNodeMath")
        both.operation = "MULTIPLY"
        both.use_clamp = True
        nt.links.new(ao.outputs["AO"], both.inputs[0])
        nt.links.new(streak.outputs[0], both.inputs[1])
        fac = both.outputs[0]
    nt.links.new(fac, mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])


def mat_powder(name, color, rough=0.45, bottom=None):
    m, b = _new(name)
    if not b:
        return m
    nt = m.node_tree
    b.inputs["Coat Weight"].default_value = 0.08
    _grime(nt, b, color, tuple(c * 0.55 for c in color), bottom=bottom)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    peel = nt.nodes.new("ShaderNodeTexNoise")
    peel.inputs["Scale"].default_value = 700.0
    nt.links.new(tc.outputs["Object"], peel.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    nt.links.new(peel.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    sm = nt.nodes.new("ShaderNodeTexNoise")
    sm.inputs["Scale"].default_value = 5.0
    sm.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], sm.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value = rough - 0.08
    r.inputs["To Max"].default_value = rough + 0.1
    nt.links.new(sm.outputs["Fac"], r.inputs["Value"])
    nt.links.new(r.outputs["Result"], b.inputs["Roughness"])
    return m


def mat_basic(name, color, rough=0.4, metal=0.0, coat=0.0):
    m, b = _new(name)
    if b:
        b.inputs["Base Color"].default_value = (*color, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        b.inputs["Coat Weight"].default_value = coat
    return m


def mat_galvanised(name="AV_galv"):
    """Hot-dip galvanised steel: spangle crystals, uneven sheen, dull grey."""
    m, b = _new(name)
    if not b:
        return m
    nt = m.node_tree
    b.inputs["Metallic"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 60.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    col = nt.nodes.new("ShaderNodeMapRange")
    col.inputs["To Min"].default_value = 0.42
    col.inputs["To Max"].default_value = 0.66
    nt.links.new(vor.outputs["Color"], col.inputs["Value"])
    nt.links.new(col.outputs["Result"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.22
    rr.inputs["To Max"].default_value = 0.48
    nt.links.new(vor.outputs["Distance"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def mat_foam(name="AV_insulation"):
    """Black closed-cell pipe insulation: matte, fine pores, slight sheen."""
    m, b = _new(name)
    if not b:
        return m
    nt = m.node_tree
    b.inputs["Base Color"].default_value = (0.018, 0.018, 0.02, 1)
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Sheen Weight"].default_value = 0.25
    b.inputs["Sheen Roughness"].default_value = 0.4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 450.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_brushed_steel(name="AV_brushed_steel"):
    m, b = _new(name)
    if not b:
        return m
    nt = m.node_tree
    b.inputs["Base Color"].default_value = (0.74, 0.74, 0.76, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Anisotropic"].default_value = 0.7
    tan = nt.nodes.new("ShaderNodeTangent")
    tan.direction_type = "RADIAL"
    tan.axis = "Z"
    nt.links.new(tan.outputs["Tangent"], b.inputs["Tangent"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 380.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    smudge = nt.nodes.new("ShaderNodeTexNoise")
    smudge.inputs["Scale"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], smudge.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    nt.links.new(nz.outputs["Fac"], add.inputs[0])
    add.inputs[1].default_value = 0.14
    nt.links.new(smudge.outputs["Fac"], add.inputs[2])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.3
    rr.inputs["From Max"].default_value = 0.9
    rr.inputs["To Min"].default_value = 0.26
    rr.inputs["To Max"].default_value = 0.42
    nt.links.new(add.outputs[0], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def mat_fins(name="AV_coil_fins"):
    m, b = _new(name)
    if not b:
        return m
    nt = m.node_tree
    b.inputs["Base Color"].default_value = (0.40, 0.45, 0.50, 1)
    b.inputs["Metallic"].default_value = 0.9
    b.inputs["Roughness"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 140.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_flow(name, color):
    """Energy pulses travelling along a pipe: transparent sleeve with glowing bands.
    Animate node 'flow_mapping' Location X (travel) and node 'flow_emit' Strength (on/off)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "flow_mapping"
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    nt.links.new(sep.outputs["X"], fr.inputs[0])
    shape = nt.nodes.new("ShaderNodeMapRange")
    shape.interpolation_type = "SMOOTHSTEP"
    shape.inputs["From Min"].default_value = 0.86
    shape.inputs["From Max"].default_value = 0.985
    nt.links.new(fr.outputs[0], shape.inputs["Value"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "flow_emit"
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = 0.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    gate = nt.nodes.new("ShaderNodeMath")
    gate.name = "flow_gate"            # 0 = invisible sleeve, 1 = pulses visible
    gate.operation = "MULTIPLY"
    gate.inputs[1].default_value = 0.0
    nt.links.new(shape.outputs["Result"], gate.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(gate.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def materials():
    return {
        "panel": mat_powder("AV_panel", (0.60, 0.59, 0.56), bottom=(0.35, 0.9)),
        "trim": mat_powder("AV_trim", (0.70, 0.69, 0.66), rough=0.4, bottom=(0.35, 0.9)),
        "dark": mat_basic("AV_dark", (0.025, 0.027, 0.03), rough=0.6),
        "grille": mat_basic("AV_grille", (0.62, 0.62, 0.61), rough=0.38, metal=0.75),
        "blade": mat_basic("AV_blade", (0.16, 0.17, 0.18), rough=0.42, metal=0.4),
        "hub": mat_basic("AV_hub", (0.7, 0.7, 0.7), rough=0.25, metal=1.0),
        "rubber": mat_basic("AV_rubber", (0.02, 0.02, 0.02), rough=0.8),
        "pvc": mat_basic("AV_pvc", (0.62, 0.63, 0.63), rough=0.4),
        "screw": mat_basic("AV_screw", (0.55, 0.55, 0.56), rough=0.3, metal=1.0),
        "fins": mat_fins(),
        "steel": mat_brushed_steel(),
        "galv": mat_galvanised(),
        "foam": mat_foam(),
        "band": mat_basic("AV_band_red", RED, rough=0.35, coat=0.3),
        "tape_red": mat_basic("AV_tape_red", RED, rough=0.3),
        "tape_blue": mat_basic("AV_tape_blue", BLUE, rough=0.3),
        "logo_black": mat_basic("AV_logo_black", (0.01, 0.01, 0.01), rough=0.25),
        "logo_red": mat_basic("AV_logo_red", RED, rough=0.3),
        "logo_blue": mat_basic("AV_logo_blue", BLUE, rough=0.3),
    }


# ---------------------------------------------------------------- geometry helpers
def _link(obj, coll):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def box(name, coll, mn, mx, mat, bevel=0.002, segs=3):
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
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = segs
        bv.limit_method = "ANGLE"
        bv.harden_normals = True
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def cyl(name, coll, r, depth, loc, rot, mat, verts=48, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    ob = _link(bpy.context.object, coll)
    ob.name = name
    ob.data.materials.append(mat)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
        bv.limit_method = "ANGLE"
        bv.harden_normals = True
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def torus(name, coll, R, r, loc, rot, mat, seg=128):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=8,
                                     location=loc, rotation=rot)
    ob = _link(bpy.context.object, coll)
    ob.name = name
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def rounded_path(pts, radius=0.08, arc=10):
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        d1, d2 = b - a, c - b
        r = min(radius, d1.length / 2.01, d2.length / 2.01)
        p1, p2 = b - d1.normalized() * r, b + d2.normalized() * r
        for k in range(arc + 1):
            t = k / arc
            out.append((1 - t) ** 2 * p1 + 2 * (1 - t) * t * b + t * t * p2)
    out.append(pts[-1])
    return out


def poly_tube(name, coll, pts, radius, mat, uv=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for sp_pt, p in zip(sp.points, pts):
        sp_pt.co = (*p, 1.0)
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    ob.data.materials.append(mat)
    if not uv:
        return ob
    # bake to a mesh whose U coordinate is the distance travelled along the pipe (metres)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    mob = bpy.data.objects.new(name, me)
    coll.objects.link(mob)
    bpy.data.objects.remove(ob)
    _uv_along(mob, pts)
    if not mob.data.materials:
        mob.data.materials.append(mat)
    return mob


def _uv_along(ob, pts):
    pts = [Vector(p) for p in pts]
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + (pts[i] - pts[i - 1]).length)
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new()
    uvl = me.uv_layers.active.data
    dist = {}
    for v in me.vertices:
        best, bu = 1e9, 0.0
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            ab = b - a
            L2 = ab.length_squared or 1e-9
            t = max(0.0, min(1.0, (v.co - a).dot(ab) / L2))
            d = (a + ab * t - v.co).length
            if d < best:
                best, bu = d, cum[i] + t * math.sqrt(L2)
        dist[v.index] = bu
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl[li].uv = (dist[me.loops[li].vertex_index], 0.5)


# ---------------------------------------------------------------- fan and guard
def _blade(name, r0, r1, rows=10, cols=6):
    bm = bmesh.new()
    grid = []
    for i in range(rows + 1):
        t = i / rows
        r = r0 + (r1 - r0) * t
        width = math.radians(46 + 26 * t)
        sweep = math.radians(24 * t * t)
        pitch = math.radians(30 - 12 * t)
        row = []
        for j in range(cols + 1):
            s = j / cols - 0.5
            a = s * width + sweep
            y = math.sin(pitch) * s * r * width
            row.append(bm.verts.new((r * math.cos(a), y, r * math.sin(a))))
        grid.append(row)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_fan(coll, M, c, R):
    cx, cy, cz = c
    cyl("AV_shroud", coll, R + 0.006, 0.16, (cx, cy + 0.08, cz), (math.pi / 2, 0, 0), M["dark"], verts=128)
    torus("AV_shroud_lip", coll, R + 0.004, 0.008, (cx, cy + 0.004, cz), (math.pi / 2, 0, 0), M["dark"])
    rot = bpy.data.objects.new("AV_fan_rot", None)
    coll.objects.link(rot)
    rot.location = (cx, cy + 0.06, cz)
    for k in range(3):
        ob = bpy.data.objects.new(f"AV_blade_{k}", _blade(f"AV_blade_{k}", 0.07, R - 0.02))
        coll.objects.link(ob)
        ob.data.materials.append(M["blade"])
        ob.parent = rot
        ob.rotation_euler = (0, math.radians(120 * k), 0)
        ob.modifiers.new("solid", "SOLIDIFY").thickness = 0.004
        ob.modifiers.new("sub", "SUBSURF").levels = 1
        for p in ob.data.polygons:
            p.use_smooth = True
    hub = cyl("AV_hub", coll, 0.07, 0.06, (0, 0, 0), (math.pi / 2, 0, 0), M["blade"], bevel=0.01)
    hub.parent = rot
    cap = cyl("AV_hubcap", coll, 0.045, 0.03, (0, -0.04, 0), (math.pi / 2, 0, 0), M["hub"], bevel=0.012)
    cap.parent = rot
    gy = cy - 0.012
    n = 12
    for i in range(n):
        r = 0.05 + (R - 0.05) * i / (n - 1)
        dome = 0.014 * (1 - (r / R) ** 2)
        torus(f"AV_ring_{i}", coll, r, 0.0024, (cx, gy - dome, cz), (math.pi / 2, 0, 0), M["grille"])
    torus("AV_ring_rim", coll, R + 0.004, 0.0045, (cx, gy, cz), (math.pi / 2, 0, 0), M["grille"])
    arm = R + 0.075
    for k in range(2):
        a = math.radians(45 + 90 * k)
        d = Vector((math.cos(a), 0, math.sin(a)))
        ctr = Vector((cx, gy - 0.02, cz))
        poly_tube(f"AV_brace_{k}", coll, [ctr - d * arm, ctr + d * arm], 0.0045, M["grille"])
        for s in (-1, 1):
            p = Vector((cx, gy, cz)) + d * arm * s
            box("AV_brace_tab", coll, (p.x - 0.012, cy - 0.006, p.z - 0.012), (p.x + 0.012, cy, p.z + 0.012), M["grille"], bevel=0.003)
            cyl("AV_bolt", coll, 0.005, 0.006, (p.x, cy - 0.008, p.z), (math.pi / 2, 0, 0), M["screw"], verts=12)
    cyl("AV_guard_hub", coll, 0.03, 0.012, (cx, gy - 0.024, cz), (math.pi / 2, 0, 0), M["grille"], bevel=0.004)
    return rot


# ---------------------------------------------------------------- unit
def build_unit(coll, logo_svg=None, location=(0, 0, 0), rot_z=0.0):
    M = materials()
    before = set(bpy.data.objects)
    root = bpy.data.objects.new("AVITOR_unit", None)
    coll.objects.link(root)
    parts = []
    hw, hd = W / 2, D / 2
    z0, z1 = 0.0, H - 0.04
    parts.append(box("AV_core", coll, (-hw + 0.01, -hd + 0.012, z0 + 0.01), (hw - 0.01, hd - 0.012, z1), M["dark"], bevel=0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (hw - POST / 2), sy * (hd - POST / 2)
            parts.append(box("AV_post", coll, (x - POST / 2, y - POST / 2, z0), (x + POST / 2, y + POST / 2, z1), M["trim"], bevel=0.016, segs=5))
    cap = box("AV_cap", coll, (-hw - 0.006, -hd - 0.006, z1), (hw + 0.006, hd + 0.006, H), M["trim"], bevel=0.004)
    bm = bmesh.new()
    bm.from_mesh(cap.data)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.01],
                    offset=0.03, segments=8, affect="EDGES", profile=0.5)
    bm.to_mesh(cap.data)
    bm.free()
    parts.append(cap)
    t, ix, iy, seam = 0.012, hw - POST, hd - POST, 0.006
    zs = 0.55
    fy = -hd + 0.004
    upper = box("AV_front_upper", coll, (-ix, fy, zs + seam / 2), (ix, fy + t, z1 - 0.002), M["panel"])
    R = 0.31
    fan_c = (0.0, fy, (zs + z1) / 2 + 0.005)
    hole = cyl("AV_cut", coll, R + 0.006, 0.3, fan_c, (math.pi / 2, 0, 0), M["dark"], verts=160)
    bo = upper.modifiers.new("fanhole", "BOOLEAN")
    bo.object = hole
    upper.modifiers.move(len(upper.modifiers) - 1, 0)
    hole.hide_render = hole.hide_viewport = True
    parts += [upper, box("AV_front_lower", coll, (-ix, fy, z0 + 0.004), (ix, fy + t, zs - seam / 2), M["panel"])]
    fan_rot = build_fan(coll, M, fan_c, R)
    by = hd - 0.004 - t
    zc = 0.5
    parts.append(box("AV_back_lower", coll, (-ix, by, z0 + 0.004), (ix, by + t, zc - seam / 2), M["panel"]))
    parts.append(box("AV_fins", coll, (-ix, by - 0.03, zc), (ix, by - 0.005, z1 - 0.01), M["fins"], bevel=0))
    gx0, gx1, gz0, gz1 = -ix + 0.012, ix - 0.012, zc + 0.012, z1 - 0.016
    for i in range(15):
        x = gx0 + (gx1 - gx0) * i / 14
        parts.append(box("AV_gbar", coll, (x - 0.003, by + 0.004, gz0), (x + 0.003, by + 0.010, gz1), M["trim"], bevel=0.001, segs=1))
    for j in range(11):
        z = gz0 + (gz1 - gz0) * j / 10
        parts.append(box("AV_gbar", coll, (gx0, by + 0.010, z - 0.003), (gx1, by + 0.016, z + 0.003), M["trim"], bevel=0.001, segs=1))
    zsd = 0.55
    for sx in (-1, 1):
        x0 = sx * (hw - 0.004) - (t if sx > 0 else 0)
        parts.append(box("AV_side_u", coll, (x0, -iy, zsd + seam / 2), (x0 + t, iy, z1 - 0.002), M["panel"]))
        parts.append(box("AV_side_l", coll, (x0, -iy, z0 + 0.004), (x0 + t, iy, zsd - seam / 2), M["panel"]))
    stubs = [(-0.13, 0.43), (0.02, 0.43), (-0.13, 0.22), (0.02, 0.22)]   # hot pair upper, chilled pair lower
    stub_world = []
    for (y, z) in stubs:
        x = -hw - 0.03
        parts.append(cyl("AV_stub", coll, 0.024, 0.06, (x, y, z), (0, math.pi / 2, 0), M["pvc"], bevel=0.003))
        parts.append(cyl("AV_stub_flange", coll, 0.042, 0.01, (-hw - 0.004, y, z), (0, math.pi / 2, 0), M["pvc"], bevel=0.003))
        for k in range(4):
            a = math.radians(45 + 90 * k)
            parts.append(cyl("AV_flange_bolt", coll, 0.004, 0.012, (-hw - 0.008, y + 0.033 * math.cos(a), z + 0.033 * math.sin(a)),
                             (0, math.pi / 2, 0), M["screw"], verts=10))
        stub_world.append(Vector((x - 0.03, y, z)))
    for (x, z) in [(-ix + 0.02, z1 - 0.02), (ix - 0.02, z1 - 0.02), (-ix + 0.02, zs + 0.02), (ix - 0.02, zs + 0.02),
                   (-ix + 0.02, zs - 0.02), (ix - 0.02, zs - 0.02), (-ix + 0.02, z0 + 0.025), (ix - 0.02, z0 + 0.025)]:
        parts.append(cyl("AV_screw", coll, 0.0038, 0.003, (x, fy - 0.001, z), (math.pi / 2, 0, 0), M["screw"], verts=12))
    logo = place_logo(coll, M, logo_svg, center=(0.0, fy - 0.0006, zs - 0.12), width=0.30) if logo_svg else []
    for ob in set(bpy.data.objects) - before:      # everything built here moves with the unit
        if ob.parent is None and ob is not root:
            ob.parent = root
    root.location = location
    root.rotation_euler = (0, 0, rot_z)
    xf = Matrix.Translation(location) @ Matrix.Rotation(rot_z, 4, "Z")
    root["fan"] = fan_rot.name
    root["stubs"] = [list(xf @ v) for v in stub_world]
    return root


def place_logo(coll, M, svg, center, width):
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=svg)
    new = [o for o in bpy.data.objects if o not in before and o.type == "CURVE"]
    for o in new:
        o.data.extrude = 0.00025
        col = o.active_material.diffuse_color if o.active_material else (0, 0, 0, 1)
        key = "logo_red" if col[0] > 0.5 and col[2] < 0.3 else "logo_blue" if col[2] > 0.5 and col[0] < 0.3 else "logo_black"
        o.data.materials.clear()
        o.data.materials.append(M[key])
        _link(o, coll)
    xs, ys = [], []
    for o in new:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            xs.append(w.x)
            ys.append(w.y)
    s = width / (max(xs) - min(xs))
    mid = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, 0))
    holder = bpy.data.objects.new("AV_logo", None)
    coll.objects.link(holder)
    for o in new:
        o.location -= mid
        o.parent = holder
    holder.scale = (s, s, s)
    holder.rotation_euler = (math.pi / 2, 0, 0)
    holder.location = center
    return [holder]


# ---------------------------------------------------------------- stand, tank, pipework
def build_stand(coll, cx, cy, length, depth, height=0.32, block_mat=None):
    """Galvanised frame on four concrete blocks with rubber pads, as in the reference photo."""
    M = materials()
    hl, hd = length / 2, depth / 2
    bh = 0.12
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * (hl - 0.08), cy + sy * (hd - 0.06)
            box("ST_block", coll, (x - 0.14, y - 0.12, 0), (x + 0.14, y + 0.12, bh), block_mat or M["pvc"], bevel=0.01)
            box("ST_pad", coll, (x - 0.06, y - 0.05, bh), (x + 0.06, y + 0.05, bh + 0.012), M["rubber"], bevel=0.003)
            box("ST_leg", coll, (x - 0.025, y - 0.025, bh + 0.012), (x + 0.025, y + 0.025, height - 0.05), M["galv"], bevel=0.003)
    for sy in (-1, 1):
        y = cy + sy * (hd - 0.06)
        box("ST_rail", coll, (cx - hl, y - 0.03, height - 0.05), (cx + hl, y + 0.03, height), M["galv"], bevel=0.003)
    for sx in (-1, 0, 1):
        x = cx + sx * (hl - 0.08)
        box("ST_cross", coll, (x - 0.025, cy - hd + 0.03, height - 0.045), (x + 0.025, cy + hd - 0.03, height - 0.01), M["galv"], bevel=0.003)


def build_tank(coll, location, radius=0.22, height=1.05):
    M = materials()
    root = bpy.data.objects.new("AVITOR_tank", None)
    coll.objects.link(root)
    legs_h = 0.12
    body_h = height - legs_h - radius * 0.7
    zc = legs_h + body_h / 2
    parts = [cyl("TK_body", coll, radius, body_h, (0, 0, zc), (0, 0, 0), M["steel"], verts=128)]
    for sgn in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=32, radius=radius, location=(0, 0, zc + sgn * body_h / 2))
        dome = _link(bpy.context.object, coll)
        dome.name = "TK_dome"
        dome.scale = (1, 1, 0.35)
        bm = bmesh.new()
        bm.from_mesh(dome.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * sgn < -1e-4], context="VERTS")
        bm.to_mesh(dome.data)
        bm.free()
        dome.data.materials.append(M["steel"])
        for p in dome.data.polygons:
            p.use_smooth = True
        parts.append(dome)
    parts.append(cyl("TK_band", coll, radius + 0.003, 0.08, (0, 0, legs_h + body_h * 0.7), (0, 0, 0), M["band"], verts=128))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        parts.append(cyl("TK_leg", coll, 0.02, legs_h + 0.05, (radius * 0.7 * math.cos(a), radius * 0.7 * math.sin(a), (legs_h + 0.05) / 2),
                         (0, 0, 0), M["galv"], verts=24))
    fit = []
    for y, z in ((-0.06, 0.43), (0.06, 0.65)):
        parts.append(cyl("TK_fit", coll, 0.024, 0.07, (radius + 0.025, y, z), (0, math.pi / 2, 0), M["steel"], bevel=0.003))
        fit.append(Vector((radius + 0.06, y, z)))
    parts.append(cyl("TK_valve", coll, 0.016, 0.07, (0, 0, height - 0.01), (0, 0, 0), M["steel"], bevel=0.003))
    for ob in parts:
        ob.parent = root
    root.location = location
    root["fittings"] = [list(Vector(location) + v) for v in fit]
    return root


def pipe_run(coll, name, pts, kind, radius=0.034, clamp_every=0.8, flow=True):
    """Insulated pipe with galvanised clamps, a coloured ID tape band and an optional glowing flow sleeve."""
    M = materials()
    path = rounded_path(pts, 0.10)
    obs = [poly_tube(name, coll, path, radius, M["foam"])]
    acc, tape_done = 0.3, False
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        L = (b - a).length
        d = (b - a).normalized()
        rot = d.to_track_quat("Z", "Y").to_euler()
        s = acc
        while s < L - 0.15:
            obs.append(cyl(f"{name}_clamp", coll, radius + 0.006, 0.025, a + d * s, rot, M["galv"], verts=32, bevel=0.002))
            if not tape_done and L > 0.5 and kind != "gas":
                obs.append(cyl(f"{name}_tape", coll, radius + 0.0015, 0.05, a + d * (s + 0.12), rot,
                               M["tape_red" if kind == "hot" else "tape_blue"], verts=32))
                tape_done = True
            s += clamp_every
        acc = max(0.2, s - L)
    if flow:
        col = {"hot": (1.0, 0.28, 0.02), "gas": (0.85, 0.42, 0.18)}.get(kind, (0.05, 0.35, 1.0))   # gas: copper
        obs.append(poly_tube(f"{name}_flow", coll, path, radius + 0.005, mat_flow(f"FLOW_{kind}", col), uv=True))
    return obs
