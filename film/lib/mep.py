"""Pipework that connects: named ports, routed runs with real bends, supports, sleeves, and a check that blocks a
render when anything is floating, crossing or unsupported.

Every run starts on a port and ends on a port (a machine stub, a tank nozzle, a tee on another run, a unit connection,
a wall entry). Runs are swept as real meshes with a UV map "flow": U = distance from the machine along the network
(metres), so the compositor can draw pipes in and move flow pulses without re-rendering. AOVs written by pipe shaders:
  pu (value)  network distance from the machine, m
  pk (colour) coverage of hot (R), gas (G), cold (B)
  pd (value)  +1 supply (flow away from the machine), -1 return
Metres, Z up.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

PORTS = {}          # name -> {"p": Vector, "d": Vector (direction a pipe arrives/leaves along), "kind": str}
RUNS = {}           # name -> dict
SUPPORTS = []       # {"p": Vector, "runs": [names], "kind": "hanger"|"clamp"|"trapeze"}
RODS = []           # (a, b, r) vertical rods / brackets, for clash checks
SOLIDS = []         # (name, mn, mx) boxes pipes must not pass through (walls are excluded on purpose)
WALLS = []          # (mn, mx) wall boxes: pipes may cross them, through a sleeve
SLAB_Z = 3.20       # underside of the slab above (hanger anchors)
FLOOR_Z = 0.12      # floor under low runs (pipe stands)
BEND = {"main": 0.10, "branch": 0.07, "drain": 0.06}


def reset():
    for d in (PORTS, RUNS):
        d.clear()
    for l in (SUPPORTS, RODS, SOLIDS, WALLS):
        l.clear()
    VALVES.clear()


def port(name, p, d=(0, 0, 0), kind="device"):
    PORTS[name] = {"p": Vector(p), "d": Vector(d).normalized() if Vector(d).length else Vector(), "kind": kind}
    return Vector(p)


def solid(name, mn, mx):
    SOLIDS.append((name, Vector(mn), Vector(mx)))


# ---------------------------------------------------------------- geometry
def _seg_len(pts):
    return sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))


def fillet(pts, r, seg=7):
    """Round every corner of an orthogonal polyline with a bend of centre-line radius r."""
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        d0, d1 = (p1 - p0), (p2 - p1)
        l0, l1 = d0.length, d1.length
        d0.normalize()
        d1.normalize()
        ang = d0.angle(d1, 0.0)
        if ang < 1e-3:
            out.append(p1)
            continue
        t = min(r * math.tan(ang / 2), 0.45 * l0, 0.45 * l1)
        rr = t / math.tan(ang / 2)
        a, b = p1 - d0 * t, p1 + d1 * t
        c = p1 + (d1 - d0).normalized() * (rr / math.cos(ang / 2))
        va, vb = a - c, b - c
        for k in range(seg + 1):
            out.append(c + va.slerp(vb, k / seg).normalized() * rr)
    out.append(pts[-1])
    return out


def sweep(name, coll, path, r, mat, u0=0.0, nseg=18, cap=False):
    """Tube mesh along path (parallel-transport frames). UV 'flow': U = u0 + distance along, V = around."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("flow")
    n = len(path)
    tan = []
    for i in range(n):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)])
        tan.append(t.normalized())
    up = Vector((0, 0, 1)) if abs(tan[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tan[0].cross(up).normalized()
    rings, us, s = [], [], 0.0
    for i, p in enumerate(path):
        if i:
            s += (p - path[i - 1]).length
            ax = tan[i - 1].cross(tan[i])
            if ax.length > 1e-9:
                nrm = Matrix.Rotation(tan[i - 1].angle(tan[i], 0.0), 3, ax.normalized()) @ nrm
        b = tan[i].cross(nrm)
        rings.append([bm.verts.new(p + (nrm * math.cos(2 * math.pi * k / nseg) + b * math.sin(2 * math.pi * k / nseg)) * r)
                      for k in range(nseg)])
        us.append(u0 + s)
    for i in range(n - 1):
        for k in range(nseg):
            k2 = (k + 1) % nseg
            f = bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            f.smooth = True
            for lp, (uu, vv) in zip(f.loops, ((us[i], k / nseg), (us[i], (k + 1) / nseg),
                                              (us[i + 1], (k + 1) / nseg), (us[i + 1], k / nseg))):
                lp[uvl].uv = (uu, vv)
    if cap:
        for ring, uu in ((rings[0], us[0]), (rings[-1], us[-1])):
            f = bm.faces.new(ring)
            for lp in f.loops:
                lp[uvl].uv = (uu, 0.0)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(mat)
    return ob, s


def _closest_on_poly(pts, q):
    """(distance, arc length at the closest point, segment index) of point q to polyline pts."""
    best, acc = (1e9, 0.0, 0), 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        ab = b - a
        L = ab.length
        t = max(0.0, min(1.0, (q - a).dot(ab) / (L * L))) if L > 0 else 0.0
        d = (a + ab * t - q).length
        if d < best[0]:
            best = (d, acc + t * L, i)
        acc += L
    return best


def tee(parent, p, name=None):
    """A tee on run `parent` at point p (must lie on its centre line). Returns the port name."""
    run = RUNS[parent]
    d, s, _ = _closest_on_poly(run["raw"], Vector(p))
    if d > 0.002:
        raise ValueError(f"tee on {parent} at {tuple(round(c, 3) for c in p)} is {d * 1000:.0f} mm off the pipe")
    nm = name or f"tee:{parent}:{len([k for k in PORTS if k.startswith('tee:' + parent)])}"
    PORTS[nm] = {"p": Vector(p), "d": Vector(), "kind": "tee", "parent": parent, "u": run["u0"] + s}
    return nm


def run(coll, name, kind, flow, pts, r, a, b, mat, size="main", u0=None, supports="auto", tapes=True):
    """A pipe from port a to port b through the corner points pts (pts[0] = port a, pts[-1] = port b).
    kind: cold | hot | gas | drain | feed.  flow: 'S' (away from the machine) or 'R' (towards it)."""
    raw = [Vector(p) for p in pts]
    pts = [raw[0]] + [q for i, q in enumerate(raw[1:]) if (q - raw[i]).length > 1e-6]
    if u0 is None:
        u0 = PORTS[a].get("u", 0.0) if a in PORTS else 0.0
    path = fillet(pts, BEND[size] if kind != "drain" else BEND["drain"])
    ob, L = sweep(name, coll, path, r, mat, u0=u0)
    RUNS[name] = {"kind": kind, "flow": flow, "raw": pts, "path": path, "r": r, "a": a, "b": b, "u0": u0, "L": L,
                  "ob": ob, "supports": []}
    if supports == "auto":
        auto_supports(coll, name)
    return ob


# ---------------------------------------------------------------- supports, sleeves, fittings
def _near_wall(p, r):
    """Nearest wall face to p (for vertical runs): returns (normal, distance) or None."""
    best = None
    for mn, mx in WALLS:
        if mn.z - 0.01 <= p.z <= mx.z + 0.01:
            for ax in (0, 1):
                o = 1 - ax
                if mn[o] - 0.05 <= p[o] <= mx[o] + 0.05:
                    for face, sgn in ((mn[ax], -1), (mx[ax], 1)):
                        dist = (p[ax] - face) * sgn
                        if 0 < dist < 0.35 and (best is None or dist < best[1]):
                            nv = Vector((0, 0, 0))
                            nv[ax] = sgn
                            best = (nv, dist)
    return best


def _at(pts, s):
    """Point, direction and segment bounds at arc length s along polyline pts."""
    acc = 0.0
    for i in range(len(pts) - 1):
        L = (pts[i + 1] - pts[i]).length
        if acc + L >= s or i == len(pts) - 2:
            d = (pts[i + 1] - pts[i]).normalized()
            return pts[i] + d * (s - acc), d, acc, acc + L
        acc += L


def _in_wall(p):
    return any(all(mn[i] - 0.01 <= p[i] <= mx[i] + 0.01 for i in range(3)) for mn, mx in WALLS)


def _rod_clear(p, end, owner, rr=0.012):
    for nm, rn in RUNS.items():
        if nm == owner:
            continue
        for i in range(len(rn["raw"]) - 1):
            if _seg_seg(rn["raw"][i], rn["raw"][i + 1], p, end) < rn["r"] + rr + 0.006:
                return False
    return True


def auto_supports(coll, name, spacing=1.4, corner=0.12):
    """Fill every stretch longer than `spacing` between existing supports (port ends, trapezes, wall crossings) with
    hangers (rod to the slab), stands (low runs, post to the floor) or clamps (vertical runs, bracket to the wall)."""
    rn = RUNS[name]
    pts, r = rn["raw"], rn["r"]
    M = support_materials()
    L = _seg_len(pts)
    stops = [0.0, L] + [_closest_on_poly(pts, q)[1] for q in rn["supports"]]
    acc = 0.0
    for i in range(len(pts) - 1):
        if _in_wall(pts[i]):
            stops.append(acc)
        acc += (pts[i + 1] - pts[i]).length
    stops = sorted(stops)
    for a_s, b_s in zip(stops[:-1], stops[1:]):
        gap = b_s - a_s
        if gap <= spacing:
            continue
        n = math.ceil(gap / spacing) - 1
        for k in range(1, n + 1):
            s = a_s + gap * k / (n + 1)
            p, d, s0, s1 = _at(pts, s)
            if s - s0 < corner:
                p = p + d * (corner - (s - s0))
            elif s1 - s < corner:
                p = p - d * (corner - (s1 - s))
            if abs(d.z) <= 0.9:            # slide a hanger/stand along its segment until its rod clears other pipes
                for shift in (0, 0.08, -0.08, 0.16, -0.16, 0.25, -0.25, 0.35, -0.35):
                    q = p + d * shift
                    if not (s0 + corner * 0.5 <= (s + shift) <= s1 - corner * 0.5):
                        continue
                    end = Vector((q.x, q.y, FLOOR_Z if q.z < 1.6 else SLAB_Z))
                    if _rod_clear(q, end, name):
                        p = q
                        break
            if abs(d.z) > 0.9:
                w = _near_wall(p, r)
                if not w:
                    continue
                nv, dist = w
                ring(coll, p, d, r, M["galv"])
                arm_end = p - nv * dist
                _bar(coll, p - nv * r, arm_end, 0.008, M["galv"])
                RODS.append((p - nv * (r + 0.004), arm_end, 0.008, name))
                kind = "clamp"
            elif p.z < 1.6:
                ring(coll, p, d, r, M["galv"])
                foot = Vector((p.x, p.y, FLOOR_Z))
                _bar(coll, p - Vector((0, 0, r)), foot, 0.012, M["galv"])
                _plate(coll, foot + Vector((0, 0, 0.006)), M["galv"])
                RODS.append((p - Vector((0, 0, r + 0.004)), foot, 0.012, name))
                kind = "stand"
            else:
                ring(coll, p, d, r, M["galv"])
                top = Vector((p.x, p.y, SLAB_Z))
                _bar(coll, p + Vector((0, 0, r)), top, 0.005, M["rod"])
                _plate(coll, top, M["galv"])
                RODS.append((p + Vector((0, 0, r + 0.004)), top, 0.005, name))
                kind = "hanger"
            SUPPORTS.append({"p": p, "runs": [name], "kind": kind})
            rn["supports"].append(p)


def trapeze(coll, x, y0, y1, z_top, runs, axis="x"):
    """Strut channel across a bundle, two rods to the slab, a clamp per pipe. axis = direction of the bundle."""
    M = support_materials()
    w = 0.041
    if axis == "x":
        mn, mx = (x - w / 2, y0, z_top - w), (x + w / 2, y1, z_top)
        rods = [Vector((x, y0 + 0.03, z_top)), Vector((x, y1 - 0.03, z_top))]
    else:
        mn, mx = (y0, x - w / 2, z_top - w), (y1, x + w / 2, z_top)
        rods = [Vector((y0 + 0.03, x, z_top)), Vector((y1 - 0.03, x, z_top))]
    _box(coll, mn, mx, M["strut"])
    solid("trapeze", mn, mx)
    for rp in rods:
        _bar(coll, rp, Vector((rp.x, rp.y, SLAB_Z)), 0.005, M["rod"])
        _plate(coll, Vector((rp.x, rp.y, SLAB_Z)), M["galv"])
        RODS.append((rp, Vector((rp.x, rp.y, SLAB_Z)), 0.005, "trapeze"))
    for nm in runs:
        rn = RUNS[nm]
        p = _point_at_x(rn["raw"], x, axis)
        _, _, i = _closest_on_poly(rn["raw"], p)
        seg = (rn["raw"][i + 1] - rn["raw"][i]).normalized()
        ring(coll, p, seg, rn["r"], M["galv"])
        rn["supports"].append(p)
    mid = Vector((x, (y0 + y1) / 2, z_top)) if axis == "x" else Vector(((y0 + y1) / 2, x, z_top))
    SUPPORTS.append({"p": mid, "runs": list(runs), "kind": "trapeze"})


def _point_at_x(pts, x, axis):
    k = 0 if axis == "x" else 1
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        if (a[k] - x) * (b[k] - x) <= 0 and abs(b[k] - a[k]) > 1e-9:
            t = (x - a[k]) / (b[k] - a[k])
            return a + (b - a) * t
    raise ValueError("trapeze position not on run")


def cyl_between(coll, a, b, r, m, verts=20, name="cyl"):
    """Closed cylinder from point a to point b (no bpy.ops: fast in big scenes)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=d.length)
    rot = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ rot, verts=bm.verts)
    for f in bm.faces:
        f.smooth = len(f.verts) == 4
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def ring(coll, p, d, r, m):
    d = Vector(d).normalized()
    return cyl_between(coll, p - d * 0.015, p + d * 0.015, r + 0.004, m, 24, "clamp")


def sleeve(coll, p, d, r, m, length):
    d = Vector(d).normalized()
    return cyl_between(coll, p - d * length / 2, p + d * length / 2, r + 0.012, m, 24, "sleeve")


def wall_sleeves(coll):
    """A sleeve wherever a run passes through a wall (the hole you'd see on site)."""
    M = support_materials()
    for nm, rn in RUNS.items():
        pts = rn["raw"]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            d = b - a
            L = d.length
            if L < 1e-6:
                continue
            for mn, mx in WALLS:
                for ax in (0, 1):
                    if abs(d[ax]) / L < 0.99:
                        continue
                    o = 1 - ax
                    c = (mn[ax] + mx[ax]) / 2
                    t = (c - a[ax]) / d[ax]
                    if not 0.0 < t < 1.0:
                        continue
                    p = a + d * t
                    if mn[o] <= p[o] <= mx[o] and mn.z <= p.z <= mx.z and (mx[ax] - mn[ax]) < 0.4:
                        sleeve(coll, p, d.normalized(), rn["r"], M["sleeve"], (mx[ax] - mn[ax]) + 0.02)


def tee_fittings(coll):
    """A lump of insulation where a branch leaves a main."""
    for nm, pt in PORTS.items():
        if pt["kind"] != "tee":
            continue
        parent = RUNS[pt["parent"]]
        _, _, i = _closest_on_poly(parent["raw"], pt["p"])
        d = (parent["raw"][i + 1] - parent["raw"][i]).normalized()
        sleeve(coll, pt["p"], d, parent["r"] - 0.006, parent["ob"].data.materials[0], 0.14)


def _bar(coll, a, b, r, m):
    return cyl_between(coll, a, b, r, m, 10, "rod")


def _plate(coll, p, m):
    _box(coll, (p.x - 0.03, p.y - 0.03, p.z - 0.006), (p.x + 0.03, p.y + 0.03, p.z), m)


def _box(coll, mn, mx, m):
    me = bpy.data.meshes.new("sup")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(tuple(mn[i] + (v.co[i] + 0.5) * (mx[i] - mn[i]) for i in range(3)))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("sup", me)
    coll.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def _relink(ob, coll):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    coll.objects.link(ob)


_SUP = {}


def support_materials():
    if _SUP:
        return _SUP
    def m(name, color, rough, metal):
        mt = bpy.data.materials.new(name)
        mt.use_nodes = True
        b = mt.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*color, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        return mt
    _SUP.update(galv=m("MEP_galv", (0.62, 0.63, 0.63), 0.42, 0.85), rod=m("MEP_rod", (0.55, 0.56, 0.56), 0.35, 0.9),
                strut=m("MEP_strut", (0.66, 0.67, 0.67), 0.4, 0.8), sleeve=m("MEP_sleeve", (0.32, 0.33, 0.34), 0.7, 0.0))
    return _SUP


# ---------------------------------------------------------------- pipe shaders (look + AOVs for the compositor)
def setup_aovs(view_layer):
    names = {a.name for a in view_layer.aovs}
    for nm, tp in (("pu", "VALUE"), ("pk", "COLOR"), ("pd", "VALUE"), ("fx", "COLOR"), ("id", "VALUE"), ("dr", "VALUE")):
        if nm not in names:
            a = view_layer.aovs.add()
            a.name, a.type = nm, tp


def _aov(nt, name, color=None, value=None, link_value=None):
    n = nt.nodes.new("ShaderNodeOutputAOV")
    n.aov_name = name
    if color is not None:
        n.inputs["Color"].default_value = (*color, 1)
    if value is not None:
        n.inputs["Value"].default_value = value
    if link_value is not None:
        nt.links.new(link_value, n.inputs["Value"])
    return n


def pipe_material(kind, flow, finish="foam"):
    """Insulated pipe (black foam, coloured ID tape every 2 m) or drain/feed pipe, writing the pipe AOVs."""
    name = f"PIPE_{kind}_{flow}_{finish}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    base = {"foam": (0.018, 0.018, 0.02), "pvc": (0.80, 0.80, 0.78), "feed": (0.70, 0.71, 0.70)}[finish]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = 0.72 if finish == "foam" else 0.38
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "flow"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
    if finish == "foam":
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 900.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.08
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        if kind in ("cold", "hot"):
            # ID tape: a 6 cm band every 2 m along the pipe
            mod = nt.nodes.new("ShaderNodeMath")
            mod.operation = "PINGPONG"
            mod.inputs[1].default_value = 1.0
            div = nt.nodes.new("ShaderNodeMath")
            div.operation = "MULTIPLY"
            div.inputs[1].default_value = 0.5
            nt.links.new(sep.outputs["X"], div.inputs[0])
            fr = nt.nodes.new("ShaderNodeMath")
            fr.operation = "FRACT"
            nt.links.new(div.outputs[0], fr.inputs[0])
            band = nt.nodes.new("ShaderNodeMath")
            band.operation = "LESS_THAN"
            band.inputs[1].default_value = 0.03
            nt.links.new(fr.outputs[0], band.inputs[0])
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["A"].default_value = (*base, 1)
            mix.inputs["B"].default_value = (0.70, 0.02, 0.015, 1) if kind == "hot" else (0.01, 0.10, 0.75, 1)
            nt.links.new(band.outputs[0], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
            rmix = nt.nodes.new("ShaderNodeMath")
            rmix.operation = "MULTIPLY_ADD"
            rmix.inputs[1].default_value = -0.4
            rmix.inputs[2].default_value = 0.72
            nt.links.new(band.outputs[0], rmix.inputs[0])
            nt.links.new(rmix.outputs[0], b.inputs["Roughness"])
    if kind == "drain":
        _aov(nt, "dr", value=1.0)
    if kind in ("cold", "hot", "gas"):
        _aov(nt, "pu", link_value=sep.outputs["X"])
        _aov(nt, "pk", color={"hot": (1, 0, 0), "gas": (0, 1, 0), "cold": (0, 0, 1)}[kind])
        _aov(nt, "pd", value=1.0 if flow == "S" else -1.0)
    return m


def fx_material(base, channel):
    """Copy of `base` that also writes the fx AOV (R heater, G tank, B air) for compositor effects."""
    name = f"{base.name}_fx{channel}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = base.copy()
    m.name = name
    _aov(m.node_tree, "fx", color={"R": (1, 0, 0), "G": (0, 1, 0), "B": (0, 0, 1)}[channel])
    return m


def id_material(base, idx):
    name = f"{base.name}_id{idx}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = base.copy()
    m.name = name
    _aov(m.node_tree, "id", value=float(idx))
    return m


# ---------------------------------------------------------------- the check
def _seg_seg(p1, q1, p2, q2):
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1.dot(d1), d2.dot(d2), d2.dot(r)
    if a < 1e-12 and e < 1e-12:
        return r.length
    if a < 1e-12:
        s, t = 0.0, max(0.0, min(1.0, f / e))
    else:
        c = d1.dot(r)
        if e < 1e-12:
            t, s = 0.0, max(0.0, min(1.0, -c / a))
        else:
            b = d1.dot(d2)
            den = a * e - b * b
            s = max(0.0, min(1.0, (b * f - c * e) / den)) if den > 1e-12 else 0.0
            t = (b * s + f) / e
            if t < 0:
                t, s = 0.0, max(0.0, min(1.0, -c / a))
            elif t > 1:
                t, s = 1.0, max(0.0, min(1.0, (b - c) / a))
    return ((p1 + d1 * s) - (p2 + d2 * t)).length


def _pt_box(p, mn, mx):
    q = Vector(tuple(max(mn[i], min(p[i], mx[i])) for i in range(3)))
    return (p - q).length


def _related(a, b):
    """Runs that legitimately touch: one tees off the other, or both leave the same tee/port."""
    ra, rb = RUNS[a], RUNS[b]
    for x, y in ((ra, b), (rb, a)):
        for end in (x["a"], x["b"]):
            pt = PORTS.get(end)
            if pt and pt.get("parent") == y:
                return True
    ends_a, ends_b = {ra["a"], ra["b"]}, {rb["a"], rb["b"]}
    return bool(ends_a & ends_b)


def check(max_span=1.6, verbose=True):
    """Returns a list of problems. Empty list = the pipework is buildable."""
    errs = []
    used = {}
    for nm, rn in RUNS.items():
        for end, p in (("a", rn["raw"][0]), ("b", rn["raw"][-1])):
            pname = rn[end]
            if pname not in PORTS:
                errs.append(f"{nm}: end {end} has no port ({pname})")
                continue
            pt = PORTS[pname]
            if (pt["p"] - p).length > 0.005:
                errs.append(f"{nm}: end {end} is {(pt['p'] - p).length * 1000:.0f} mm from port {pname}")
            if pt["d"].length:
                seg = (rn["raw"][1] - rn["raw"][0]) if end == "a" else (rn["raw"][-2] - rn["raw"][-1])
                if seg.length and seg.normalized().angle(pt["d"], 0) > math.radians(12):
                    errs.append(f"{nm}: end {end} meets port {pname} at an angle (pipe must leave the fitting straight)")
            if pt["kind"] not in ("tee", "open"):
                used.setdefault(pname, []).append(nm)
        if rn["kind"] == "drain":
            pts = rn["raw"]
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                h = math.hypot(b.x - a.x, b.y - a.y)
                if h > 0.05 and (a.z - b.z) < h / 100 - 1e-4:
                    errs.append(f"{nm}: drain segment {i} does not fall 1:100 towards the outlet")
    for pname, runs_ in used.items():
        if len(runs_) > 1:
            errs.append(f"port {pname} is used by {runs_}")
    for pname, pt in PORTS.items():
        if pt["kind"] == "device" and pname not in used:
            errs.append(f"port {pname} is not connected (a stub left open)")
    names = list(RUNS)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ra, rb = RUNS[a], RUNS[b]
            need = ra["r"] + rb["r"] + 0.004
            rel = _related(a, b)
            for s1 in range(len(ra["raw"]) - 1):
                for s2 in range(len(rb["raw"]) - 1):
                    p1, q1, p2, q2 = ra["raw"][s1], ra["raw"][s1 + 1], rb["raw"][s2], rb["raw"][s2 + 1]
                    d = _seg_seg(p1, q1, p2, q2)
                    if d < need:
                        if rel:
                            j = [PORTS[e]["p"] for e in (ra["a"], ra["b"], rb["a"], rb["b"]) if e in PORTS]
                            near = min(min(_seg_seg(p1, q1, x, x), _seg_seg(p2, q2, x, x)) for x in j)
                            if near < need + 0.12:
                                continue
                        errs.append(f"clash: {a} seg {s1} and {b} seg {s2} are {d * 1000:.0f} mm apart (need {need * 1000:.0f})")
    for nm, rn in RUNS.items():
        for (ra_, rb_, rr, owner) in RODS:
            if owner == nm:
                continue
            for s1 in range(len(rn["raw"]) - 1):
                d = _seg_seg(rn["raw"][s1], rn["raw"][s1 + 1], ra_, rb_)
                if d < rn["r"] + rr + 0.003:
                    errs.append(f"clash: {nm} hits a support rod ({owner}) at {tuple(round(c, 2) for c in ra_)}")
        for (sn, mn, mx) in SOLIDS:
            pts = rn["raw"]
            for s1 in range(len(pts) - 1):
                a, b = pts[s1], pts[s1 + 1]
                L = (b - a).length
                steps = max(2, int(L / 0.02))
                ends = [PORTS[rn["a"]]["p"], PORTS[rn["b"]]["p"]] if rn["a"] in PORTS and rn["b"] in PORTS else []
                for k in range(steps + 1):
                    p = a + (b - a) * (k / steps)
                    if any((p - e).length < 0.10 for e in ends):
                        continue
                    if _pt_box(p, mn, mx) < rn["r"] - 0.002:
                        errs.append(f"clash: {nm} passes through {sn}")
                        break
                else:
                    continue
                break
        inwall = [p for p in rn["raw"] if any(all(mn[i] - 0.01 <= p[i] <= mx[i] + 0.01 for i in range(3)) for mn, mx in WALLS)]
        sup = sorted(_closest_on_poly(rn["raw"], p)[1] for p in rn["supports"] + inwall)
        stops = [0.0] + sup + [_seg_len(rn["raw"])]
        gaps = [stops[i + 1] - stops[i] for i in range(len(stops) - 1)]
        if rn["kind"] != "feed" and gaps and max(gaps) > max_span and _seg_len(rn["raw"]) > max_span:
            errs.append(f"{nm}: {max(gaps):.2f} m without a support (max {max_span})")
    if verbose:
        print(f"MEP CHECK: {len(RUNS)} runs, {len(PORTS)} ports, {len(SUPPORTS)} supports, {len(errs)} problems")
        for e in errs:
            print("  -", e)
    return errs


VALVES = []      # (name, centre, pipe direction, handle object)


def valve(coll, name, run_name, p, kind, side=None):
    """Ball valve on a run at point p: brass body, union nuts, lever handle (red hot / blue cold).
    The handle is its own object so a shot can turn it."""
    rn = RUNS[run_name]
    _, _, i = _closest_on_poly(rn["raw"], Vector(p))
    d = (rn["raw"][i + 1] - rn["raw"][i]).normalized()
    p = Vector(p)
    r = rn["r"]
    M = support_materials()
    if "brass" not in _SUP:
        mt = bpy.data.materials.new("MEP_brass")
        mt.use_nodes = True
        b = mt.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.78, 0.60, 0.30, 1)
        b.inputs["Roughness"].default_value = 0.28
        b.inputs["Metallic"].default_value = 1.0
        _SUP["brass"] = mt
        for k, col in (("lever_hot", (0.70, 0.03, 0.02)), ("lever_cold", (0.02, 0.12, 0.70))):
            ml = bpy.data.materials.new(f"MEP_{k}")
            ml.use_nodes = True
            bb = ml.node_tree.nodes["Principled BSDF"]
            bb.inputs["Base Color"].default_value = (*col, 1)
            bb.inputs["Roughness"].default_value = 0.35
            _SUP[k] = ml
    cyl_between(coll, p - d * 0.05, p + d * 0.05, r + 0.012, _SUP["brass"], 28, f"{name}_body")
    for sgn in (-1, 1):
        cyl_between(coll, p + d * (sgn * 0.05), p + d * (sgn * 0.075), r + 0.016, _SUP["brass"], 6, f"{name}_nut")
    side = Vector(side) if side is not None else d.cross(Vector((0, 0, 1)))
    if side.length < 0.1:
        side = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    side.normalize()
    stem_top = p + side * (r + 0.05)
    cyl_between(coll, p + side * (r + 0.01), stem_top, 0.008, _SUP["brass"], 12, f"{name}_stem")
    # lever: a separate object pivoting on the stem (open = along the pipe)
    me = bpy.data.meshes.new(f"{name}_lever")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.026, v.co.y * 0.010, (v.co.z + 0.5) * 0.17))
    bm.to_mesh(me)
    bm.free()
    lever = bpy.data.objects.new(f"{name}_lever", me)
    coll.objects.link(lever)
    lever.data.materials.append(_SUP["lever_hot" if kind == "hot" else "lever_cold"])
    lever.rotation_mode = "QUATERNION"
    # local z of the lever points along the pipe when open; rotation about the stem axis closes it
    q = d.to_track_quat("Z", "Y")
    lever.rotation_quaternion = q
    lever.location = stem_top
    lever["stem_axis"] = list(side)
    VALVES.append((name, p, d, lever))
    return lever
