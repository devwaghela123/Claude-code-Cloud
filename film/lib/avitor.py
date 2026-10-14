"""AVITOR unit + hot-water tank, built from the product renders.

Units are metres. Unit origin = floor centre. Front (fan) face looks down -Y,
coil face is +Y, water connections are on the -X side (as in the renders).
5 TR size: 990 x 460 x 1270 mm.
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

W, D, H = 0.99, 0.46, 1.27
POST = 0.045
SEAM = 0.005

BRAND_RED = (0.62, 0.004, 0.012)
BRAND_BLUE = (0.002, 0.045, 0.70)


# ---------------------------------------------------------------- materials
def _bsdf(mat):
    mat.use_nodes = True
    return mat.node_tree.nodes["Principled BSDF"]


def mat_basic(name, color, rough=0.4, metal=0.0, coat=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    return m


def mat_powder(name, color, rough=0.42):
    """Powder-coated sheet metal: faint orange-peel bump and roughness breakup."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    b = _bsdf(m)
    nt = m.node_tree
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Coat Weight"].default_value = 0.12
    b.inputs["Coat Roughness"].default_value = 0.25
    tc = nt.nodes.new("ShaderNodeTexCoord")
    peel = nt.nodes.new("ShaderNodeTexNoise")
    peel.inputs["Scale"].default_value = 900.0
    peel.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], peel.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(peel.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    smudge = nt.nodes.new("ShaderNodeTexNoise")
    smudge.inputs["Scale"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], smudge.inputs["Vector"])
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = rough - 0.06
    rmap.inputs["To Max"].default_value = rough + 0.06
    nt.links.new(smudge.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], b.inputs["Roughness"])
    return m


def mat_brushed_steel(name="AV_brushed_steel"):
    """Stainless tank: anisotropic highlights running around the cylinder."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    b = _bsdf(m)
    nt = m.node_tree
    b.inputs["Base Color"].default_value = (0.78, 0.78, 0.80, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Anisotropic"].default_value = 0.75
    tan = nt.nodes.new("ShaderNodeTangent")
    tan.direction_type = "RADIAL"
    tan.axis = "Z"
    nt.links.new(tan.outputs["Tangent"], b.inputs["Tangent"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 400.0)   # streaks run horizontally
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = 0.16
    rmap.inputs["To Max"].default_value = 0.30
    nt.links.new(nz.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], b.inputs["Roughness"])
    return m


def mat_fins(name="AV_coil_fins"):
    """Aluminium fins of the coil: fine vertical ridges."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    b = _bsdf(m)
    nt = m.node_tree
    b.inputs["Base Color"].default_value = (0.42, 0.47, 0.52, 1)
    b.inputs["Metallic"].default_value = 0.9
    b.inputs["Roughness"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 140.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def materials():
    return {
        "panel": mat_powder("AV_panel", (0.56, 0.545, 0.51)),
        "trim": mat_powder("AV_trim", (0.74, 0.73, 0.69), rough=0.36),
        "dark": mat_basic("AV_dark", (0.03, 0.032, 0.035), rough=0.6),
        "grille": mat_basic("AV_grille", (0.70, 0.70, 0.69), rough=0.32, metal=0.6),
        "blade": mat_basic("AV_blade", (0.25, 0.26, 0.27), rough=0.45, metal=0.3),
        "pvc": mat_basic("AV_pvc", (0.80, 0.80, 0.78), rough=0.35),
        "screw": mat_basic("AV_screw", (0.55, 0.55, 0.56), rough=0.3, metal=1.0),
        "fins": mat_fins(),
        "steel": mat_brushed_steel(),
        "band": mat_basic("AV_band_red", BRAND_RED, rough=0.35, coat=0.3),
        "pipe_red": mat_basic("AV_pipe_red", (0.42, 0.012, 0.016), rough=0.55),
        "pipe_blue": mat_basic("AV_pipe_blue", (0.012, 0.06, 0.38), rough=0.55),
        "logo_black": mat_basic("AV_logo_black", (0.01, 0.01, 0.01), rough=0.25),
        "logo_red": mat_basic("AV_logo_red", BRAND_RED, rough=0.3),
        "logo_blue": mat_basic("AV_logo_blue", BRAND_BLUE, rough=0.3),
    }


# ---------------------------------------------------------------- helpers
def _link(obj, coll):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def box(name, coll, mn, mx, mat, bevel=0.002, segs=3):
    mn, mx = Vector(mn), Vector(mx)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((
            mn.x + (v.co.x + 0.5) * (mx.x - mn.x),
            mn.y + (v.co.y + 0.5) * (mx.y - mn.y),
            mn.z + (v.co.z + 0.5) * (mx.z - mn.z),
        ))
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
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth,
                                        location=loc, rotation=rot)
    ob = _link(bpy.context.object, coll)
    ob.name = name
    ob.data.materials.append(mat)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
        bv.limit_method = "ANGLE"
    bpy.ops.object.shade_auto_smooth() if hasattr(bpy.ops.object, "shade_auto_smooth") else None
    return ob


def torus(name, coll, R, r, loc, rot, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96,
                                     minor_segments=8, location=loc, rotation=rot)
    ob = _link(bpy.context.object, coll)
    ob.name = name
    ob.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return ob


def bezier_pipe(name, coll, pts, radius, mat):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.resolution_u = 24
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


# ---------------------------------------------------------------- the fan
def _blade_mesh(name, r0=0.055, r1=0.245, rows=8, cols=5):
    """One swept, twisted axial-fan blade lying in the XZ plane (axis = Y)."""
    bm = bmesh.new()
    grid = []
    for i in range(rows + 1):
        t = i / rows
        r = r0 + (r1 - r0) * t
        width = math.radians(38 + 30 * t)          # wider towards the tip
        sweep = math.radians(18 * t * t)           # swept back
        pitch = math.radians(34 - 16 * t)          # twist
        row = []
        for j in range(cols + 1):
            s = j / cols - 0.5
            a = s * width + sweep
            # chord offset along the axis gives the pitch
            y = math.sin(pitch) * s * r * width * 0.9
            row.append(bm.verts.new((r * math.cos(a), y, r * math.sin(a))))
        grid.append(row)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_fan(coll, M, center):
    """Returns the rotating empty; spin it about its local Y axis."""
    cx, cy, cz = center
    # recessed shroud + dark interior behind the opening
    cyl("AV_shroud", coll, 0.272, 0.14, (cx, cy + 0.07, cz), (math.pi / 2, 0, 0), M["dark"], verts=96)
    rot = bpy.data.objects.new("AV_fan_rot", None)
    coll.objects.link(rot)
    rot.location = (cx, cy + 0.045, cz)
    for k in range(3):
        me = _blade_mesh(f"AV_blade_{k}")
        ob = bpy.data.objects.new(f"AV_blade_{k}", me)
        coll.objects.link(ob)
        ob.data.materials.append(M["blade"])
        ob.parent = rot
        ob.rotation_euler = (0, math.radians(120 * k), 0)
        so = ob.modifiers.new("solid", "SOLIDIFY")
        so.thickness = 0.003
        ob.modifiers.new("sub", "SUBSURF").levels = 1
        for p in ob.data.polygons:
            p.use_smooth = True
    hub = cyl("AV_hub", coll, 0.055, 0.05, (0, 0, 0), (math.pi / 2, 0, 0), M["blade"], bevel=0.008)
    hub.parent = rot
    # domed wire guard: rings move forward towards the centre
    gy = cy - 0.004
    for i, r in enumerate([0.045, 0.075, 0.105, 0.135, 0.165, 0.195, 0.225, 0.252]):
        dome = 0.022 * (1 - (r / 0.27) ** 2)
        torus(f"AV_ring_{i}", coll, r, 0.0026, (cx, gy - dome, cz), (math.pi / 2, 0, 0), M["grille"])
    torus("AV_ring_outer", coll, 0.272, 0.006, (cx, gy, cz), (math.pi / 2, 0, 0), M["grille"])
    for k in range(4):
        a = math.radians(45 + 90 * k)
        # spoke from centre to rim, following the dome
        pts = []
        for t in (0.0, 0.5, 1.0):
            r = 0.272 * t
            dome = 0.022 * (1 - (r / 0.27) ** 2)
            pts.append(Vector((cx + r * math.cos(a), gy - dome - 0.004, cz + r * math.sin(a))))
        bezier_pipe(f"AV_spoke_{k}", coll, pts, 0.0035, M["grille"])
    torus("AV_grille_hub", coll, 0.02, 0.006, (cx, gy - 0.026, cz), (math.pi / 2, 0, 0), M["grille"])
    return rot


# ---------------------------------------------------------------- the unit
def build_unit(coll, logo_svg=None, location=(0, 0, 0), rot_z=0.0):
    M = materials()
    root = bpy.data.objects.new("AVITOR_unit", None)
    coll.objects.link(root)
    parts = []
    hw, hd = W / 2, D / 2
    z0, z1 = 0.05, H - 0.042          # body between base rails and cap

    # base rails (three legs in the patent; two rails read the same from outside)
    for y in (-0.15, 0.0, 0.15):
        parts.append(box("AV_rail", coll, (-hw + 0.03, y - 0.02, 0), (hw - 0.03, y + 0.02, z0), M["dark"]))
    # dark core so seams never show daylight
    parts.append(box("AV_core", coll, (-hw + 0.01, -hd + 0.012, z0), (hw - 0.01, hd - 0.012, z1), M["dark"], bevel=0))
    # rounded corner posts
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (hw - POST / 2), sy * (hd - POST / 2)
            parts.append(box("AV_post", coll, (x - POST / 2, y - POST / 2, z0), (x + POST / 2, y + POST / 2, z1),
                             M["trim"], bevel=0.014, segs=5))
    # top cap with rounded vertical corners
    cap = box("AV_cap", coll, (-hw - 0.008, -hd - 0.008, z1), (hw + 0.008, hd + 0.008, H), M["trim"], bevel=0.004)
    bm = bmesh.new()
    bm.from_mesh(cap.data)
    vert_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.01]
    bmesh.ops.bevel(bm, geom=vert_edges, offset=0.03, segments=8, affect="EDGES", profile=0.5)
    bm.to_mesh(cap.data)
    bm.free()
    parts.append(cap)

    t = 0.012
    inner_x = hw - POST
    inner_y = hd - POST
    zs = 0.665                       # front seam height
    # front panels (fan above, plain below)
    fy = -hd + 0.004
    upper = box("AV_front_upper", coll, (-inner_x, fy, zs + SEAM / 2), (inner_x, fy + t, z1 - 0.002), M["panel"])
    fan_c = (0.0, fy, (zs + z1) / 2)
    hole = cyl("AV_cut", coll, 0.272, 0.2, fan_c, (math.pi / 2, 0, 0), M["dark"], verts=128)
    bo = upper.modifiers.new("fanhole", "BOOLEAN")
    bo.object = hole
    bo.operation = "DIFFERENCE"
    upper.modifiers.move(len(upper.modifiers) - 1, 0)
    hole.hide_render = hole.hide_viewport = True
    parts += [upper, box("AV_front_lower", coll, (-inner_x, fy, z0 + 0.002), (inner_x, fy + t, zs - SEAM / 2), M["panel"])]
    fan_rot = build_fan(coll, M, fan_c)

    # back: coil behind a square guard, plain panel below
    by = hd - 0.004 - t
    zc = 0.56
    parts.append(box("AV_back_lower", coll, (-inner_x, by, z0 + 0.002), (inner_x, by + t, zc - SEAM / 2), M["panel"]))
    parts.append(box("AV_fins", coll, (-inner_x, by - 0.03, zc), (inner_x, by - 0.005, z1 - 0.01), M["fins"], bevel=0))
    nx, nz = 14, 10
    gx0, gx1, gz0, gz1 = -inner_x + 0.01, inner_x - 0.01, zc + 0.01, z1 - 0.015
    for i in range(nx + 1):
        x = gx0 + (gx1 - gx0) * i / nx
        parts.append(box("AV_gbar", coll, (x - 0.003, by + 0.004, gz0), (x + 0.003, by + 0.010, gz1), M["trim"], bevel=0.001, segs=1))
    for j in range(nz + 1):
        z = gz0 + (gz1 - gz0) * j / nz
        parts.append(box("AV_gbar", coll, (gx0, by + 0.010, z - 0.003), (gx1, by + 0.016, z + 0.003), M["trim"], bevel=0.001, segs=1))
    fb = 0.014   # guard frame: a border, not a plate
    for mn, mx in (((gx0 - fb, by, gz0 - fb), (gx1 + fb, by + 0.008, gz0)), ((gx0 - fb, by, gz1), (gx1 + fb, by + 0.008, gz1 + fb)),
                   ((gx0 - fb, by, gz0), (gx0, by + 0.008, gz1)), ((gx1, by, gz0), (gx1 + fb, by + 0.008, gz1))):
        parts.append(box("AV_gframe", coll, mn, mx, M["trim"], bevel=0.002))

    # side panels; water connections on -X
    zsd = 0.615
    for sx in (-1, 1):
        x0 = sx * (hw - 0.004) - (t if sx > 0 else 0)
        parts.append(box("AV_side_u", coll, (x0, -inner_y, zsd + SEAM / 2), (x0 + t, inner_y, z1 - 0.002), M["panel"]))
        parts.append(box("AV_side_l", coll, (x0, -inner_y, z0 + 0.002), (x0 + t, inner_y, zsd - SEAM / 2), M["panel"]))
    stubs = [(-0.10, 0.50), (-0.11, 0.27), (-0.03, 0.28)]
    stub_world = []
    for (y, z) in stubs:
        x = -hw - 0.02
        parts.append(cyl("AV_stub", coll, 0.019, 0.05, (x, y, z), (0, math.pi / 2, 0), M["pvc"], bevel=0.003))
        parts.append(cyl("AV_stub_flange", coll, 0.028, 0.008, (-hw + 0.0, y, z), (0, math.pi / 2, 0), M["pvc"], bevel=0.002))
        stub_world.append(Vector((x - 0.025, y, z)))

    # screws at panel corners on the visible faces
    for (x, z) in [(-inner_x + 0.02, z1 - 0.02), (inner_x - 0.02, z1 - 0.02), (-inner_x + 0.02, zs + 0.02),
                   (inner_x - 0.02, zs + 0.02), (-inner_x + 0.02, zs - 0.02), (inner_x - 0.02, zs - 0.02),
                   (-inner_x + 0.02, z0 + 0.02), (inner_x - 0.02, z0 + 0.02)]:
        parts.append(cyl("AV_screw", coll, 0.0035, 0.003, (x, fy - 0.001, z), (math.pi / 2, 0, 0), M["screw"], verts=12))

    logo = place_logo(coll, M, logo_svg, center=(0.0, fy - 0.0006, zs - 0.13), width=0.30) if logo_svg else []

    for ob in parts + [fan_rot] + logo:
        if ob.parent is None:
            ob.parent = root
    root.location = location
    root.rotation_euler = (0, 0, rot_z)
    root["fan"] = fan_rot.name
    xf = Matrix.Translation(location) @ Matrix.Rotation(rot_z, 4, "Z")
    root["stubs"] = [list(xf @ v) for v in stub_world]
    return root


def place_logo(coll, M, svg, center, width):
    """Import the official wordmark SVG as thin geometry printed on the panel."""
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=svg)
    new = [o for o in bpy.data.objects if o not in before and o.type == "CURVE"]
    if not new:
        return []
    for o in new:
        o.data.extrude = 0.00025
        col = o.active_material.diffuse_color if o.active_material else (0, 0, 0, 1)
        r, g, b = col[0], col[1], col[2]
        key = "logo_red" if r > 0.5 and b < 0.3 else "logo_blue" if b > 0.5 and r < 0.3 else "logo_black"
        o.data.materials.clear()
        o.data.materials.append(M[key])
        _link(o, coll)
    # bounding box of the imported group (SVG lands in the XY plane)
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
    holder.rotation_euler = (math.pi / 2, 0, 0)   # stand it up, facing -Y
    holder.location = center
    return [holder]


# ---------------------------------------------------------------- the tank
def build_tank(coll, location, radius=0.21, height=1.02):
    M = materials()
    root = bpy.data.objects.new("AVITOR_tank", None)
    coll.objects.link(root)
    legs_h = 0.10
    body_h = height - legs_h - radius * 0.7
    zc = legs_h + body_h / 2
    parts = [cyl("TK_body", coll, radius, body_h, (0, 0, zc), (0, 0, 0), M["steel"], verts=128)]
    for sgn in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=32, radius=radius,
                                             location=(0, 0, zc + sgn * body_h / 2))
        dome = _link(bpy.context.object, coll)
        dome.name = "TK_dome"
        dome.scale = (1, 1, 0.35)
        bm = bmesh.new()
        bm.from_mesh(dome.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * sgn < -1e-4], context="VERTS")
        bm.to_mesh(dome.data)
        bm.free()
        dome.data.materials.append(M["steel"])
        bpy.ops.object.shade_smooth()
        parts.append(dome)
    parts.append(cyl("TK_band", coll, radius + 0.0025, 0.07, (0, 0, legs_h + body_h * 0.72), (0, 0, 0), M["band"], verts=128))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        parts.append(cyl("TK_leg", coll, 0.018, legs_h + 0.04, (radius * 0.7 * math.cos(a), radius * 0.7 * math.sin(a), (legs_h + 0.04) / 2),
                         (0, 0, 0), M["steel"], verts=24))
    # fittings on the side facing +X (towards the unit) and a valve on top
    fit = []
    for z in (0.30, 0.62):
        parts.append(cyl("TK_fit", coll, 0.02, 0.06, (radius + 0.02, 0, z), (0, math.pi / 2, 0), M["steel"], bevel=0.003))
        fit.append(Vector((radius + 0.05, 0, z)))
    parts.append(cyl("TK_valve", coll, 0.015, 0.06, (0, 0, height - 0.02), (0, 0, 0), M["steel"], bevel=0.003))
    for ob in parts:
        ob.parent = root
    root.location = location
    root["fittings"] = [list(Vector(location) + v) for v in fit]
    return root


def rounded_path(pts, radius=0.06, arc=8):
    """Polyline with every corner replaced by a circular-ish fillet."""
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        d1, d2 = (b - a), (c - b)
        r = min(radius, d1.length / 2, d2.length / 2)
        p1, p2 = b - d1.normalized() * r, b + d2.normalized() * r
        for k in range(arc + 1):
            t = k / arc
            out.append((1 - t) ** 2 * p1 + 2 * (1 - t) * t * b + t * t * p2)   # quadratic fillet
    out.append(pts[-1])
    return out


def poly_pipe(name, coll, pts, radius, mat):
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
    return ob


def build_pipes(coll, unit_root, tank_root, floor_z=0.0):
    """Red: unit -> tank (hot water). Blue: unit -> down into the building (chilled water)."""
    M = materials()
    s = [Vector(v) for v in unit_root["stubs"]]
    f = [Vector(v) for v in tank_root["fittings"]]
    r = 0.024
    out = []
    for k, (a, b) in enumerate(((s[1], f[0]), (s[0], f[1]))):
        mx = (a.x + b.x) / 2 + (0.03 if k else -0.03)
        pts = [a, Vector((mx, a.y, a.z)), Vector((mx, b.y, b.z)), b]
        out.append(poly_pipe(f"PIPE_red_{k}", coll, rounded_path(pts, 0.05), r, M["pipe_red"]))
    a = s[2]
    pts = [a, Vector((a.x - 0.05, a.y, a.z)), Vector((a.x - 0.05, a.y, floor_z - 0.05))]   # straight down, behind the red run
    out.append(poly_pipe("PIPE_blue", coll, rounded_path(pts, 0.05), r, M["pipe_blue"]))
    return out
