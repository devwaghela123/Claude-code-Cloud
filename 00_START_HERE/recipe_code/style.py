"""AVITOR Standard Kit: pipe style (one look for kit modules and for routed runs in film/lib/mep.py).

Chilled water (CHW, 7 C) = BLUE jacket, hot water (HW, 55 C) = RED jacket, printed white flow arrows + "CHW S" etc.
Dimensions and sources: SPEC.md. Metres, Z up.

Use in a film (mep.py is not modified; it takes r and mat per run):
    sys.path.insert(0, "<repo>/assets/standard/pipe_kit"); import style
    import mep; mep.BEND.update(style.MEP_BEND)                      # bends at the kit's real radii
    mat = style.jacket_material("cold", "S", glow=0.0)               # labelled CHW supply jacket
    mep.run(coll, "chw_s1", "cold", "S", pts, style.R["cold"], a, b, mat)
    style.match_mep_supports(mep)                                     # mep hangers in the kit's galvanised look
  or, for a hero run built outside mep (smooth bends, collars, layered cut ends):
    ob = style.bent_pipe("chw_s_hero", pts, "cold", "S", parent=root)
  or restyle an existing mep run object:  style.apply_style(mep.RUNS["chw_s1"]["ob"], "cold", "S")

UV map "flow" (same convention as mep.sweep): U = metres along the pipe, V = 0..1 around it. The label tile repeats every
LABEL_PERIOD metres of U, so labels stay the same size on every run. Supply arrows point to +U, return arrows to -U
(mep: U grows away from the machine, so the arrows show the real flow).
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

# ---------------------------------------------------------------- dimensions (SPEC.md has the sources)
CORE_OD = {"cold": 0.0334, "hot": 0.02858, "drain": 0.032}   # 1" UPVC SCH40 | 1" CPVC CTS SDR11 | 32 mm UPVC drain
CORE_WALL = {"cold": 0.00338, "hot": 0.0026, "drain": 0.0024}
INSULATION = 0.025                                            # nitrile rubber (elastomeric) foam wall, both services
JACKET_T = 0.0005                                             # PVC / aluminium cladding sheet
R_CORE = {k: v / 2 for k, v in CORE_OD.items()}
R_JACKET = {k: CORE_OD[k] / 2 + INSULATION + JACKET_T for k in ("cold", "hot")}   # 0.0422 / 0.0398
R = {"cold": R_JACKET["cold"], "hot": R_JACKET["hot"], "drain": R_CORE["drain"], "hose": 0.0125}
# bend radius on the centre line: 1.5-3 x OD for insulated / bent pipe (Dev, 12 Nov); long-radius fittings
BEND_R = {"cold": 0.15, "hot": 0.15, "drain": 0.06, "hose": 0.09}
MEP_BEND = {"main": 0.15, "branch": 0.15, "drain": 0.06}     # mep.BEND.update(MEP_BEND)
SUPPORT_SPACING = 1.4                                         # m, CLAUDE.md: at least every 1.5 m
PAIR_SPACING = 0.15                                           # m, centre to centre of a supply/return pair
LABEL_PERIOD = 1.0                                            # m of U per printed label tile
COLLAR_W, COLLAR_T = 0.025, 0.0015                            # cladding lap collar at bend ends
NSEG = 40                                                     # segments around a pipe
SEG_PER_90 = 16                                               # segments along a 90 degree bend
JACKET_KEY = {"cold": "jacket_blue", "hot": "jacket_red"}
CORE_KEY = {"cold": "upvc_grey", "hot": "cpvc_cream", "drain": "upvc_grey"}
TEX = os.path.join(HERE, "tex")


# ---------------------------------------------------------------- materials
def _aov(nt, name, color=None, value=None, link=None):
    n = nt.nodes.new("ShaderNodeOutputAOV")
    n.aov_name = name
    if color is not None:
        n.inputs["Color"].default_value = (*color, 1)
    if value is not None:
        n.inputs["Value"].default_value = value
    if link is not None:
        nt.links.new(link, n.inputs["Value"])


def jacket_material(kind, flow=None, glow=0.0):
    """Coloured cladding. flow 'S'/'R' adds the printed label tile (white arrows, 'CHW S' ...); None = plain.
    glow > 0 adds emission in the jacket colour (x-ray / 'make the pipes the brightest thing' shots).
    Writes the mep AOVs pu / pk / pd so compositor flow effects keep working."""
    key = JACKET_KEY[kind]
    name = f"PK_jacket_{kind}_{flow or 'plain'}" + (f"_glow{glow:g}" if glow else "")
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    d = dict(std.LIB[key])
    m = std._principled(name, **d)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "flow"
    col = None
    if flow:
        path = os.path.join(TEX, f"label_{kind}_{flow}.png")
        if not os.path.exists(path):
            raise FileNotFoundError(f"{path} missing: run assets/standard/pipe_kit/build.py once")
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(path, check_existing=True)
        tx.extension = "REPEAT"
        if abs(LABEL_PERIOD - 1.0) > 1e-9:
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (1 / LABEL_PERIOD, 1, 1)
            nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
        else:
            nt.links.new(uv.outputs["UV"], tx.inputs["Vector"])
        col = tx.outputs["Color"]
        nt.links.new(col, b.inputs["Base Color"])
    if glow:
        if col is not None:
            nt.links.new(col, b.inputs["Emission Color"])
        else:
            b.inputs["Emission Color"].default_value = (*d["base"], 1)
        b.inputs["Emission Strength"].default_value = glow
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
    _aov(nt, "pu", link=sep.outputs["X"])
    _aov(nt, "pk", color=(0, 0, 1) if kind == "cold" else (1, 0, 0))
    _aov(nt, "pd", value={"S": 1.0, "R": -1.0}.get(flow, 0.0))
    return m


def braid_material():
    """Stainless braid of a flexible hose: criss-cross strands from the 'flow' UV (U metres, V around)."""
    name = "PK_braid"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = std._principled(name, std._srgb("#C4C8CC"), rough=0.32, metal=1.0, noise=0.06)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    uv = N.new("ShaderNodeUVMap")
    uv.uv_map = "flow"
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(uv.outputs["UV"], sep.inputs["Vector"])

    def mathn(op, a, bb=None, v=None):
        n = N.new("ShaderNodeMath")
        n.operation = op
        L.new(a, n.inputs[0]) if not isinstance(a, float) else None
        if bb is not None:
            L.new(bb, n.inputs[1])
        if v is not None:
            n.inputs[1].default_value = v
        return n.outputs[0]
    u = mathn("MULTIPLY", sep.outputs["X"], v=2 * math.pi * 120)        # ~8 mm braid lay
    vv = mathn("MULTIPLY", sep.outputs["Y"], v=2 * math.pi * 12)        # 12 carriers each way
    s1 = mathn("SINE", mathn("ADD", u, vv))
    s2 = mathn("SINE", mathn("SUBTRACT", u, vv))
    h = mathn("ABSOLUTE", mathn("MULTIPLY", s1, s2))
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    bp.inputs["Distance"].default_value = 0.0006
    L.new(h, bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def core_material(kind):
    return std.M(CORE_KEY[kind])


# ---------------------------------------------------------------- geometry
def fillet(pts, r, seg_per_90=SEG_PER_90):
    """Smooth path: every corner of a polyline becomes a circular arc of centre-line radius r (clamped so it fits).
    Returns (path, bends) with bends = [(tangent point in, dir in, tangent point out, dir out), ...]."""
    pts = [Vector(p) for p in pts]
    out, bends = [pts[0]], []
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
        t = min(r * math.tan(ang / 2), 0.49 * l0 if i > 1 else l0, 0.49 * l1 if i < len(pts) - 2 else l1)
        rr = t / math.tan(ang / 2)
        a, b = p1 - d0 * t, p1 + d1 * t
        c = p1 + (d1 - d0).normalized() * (rr / math.cos(ang / 2))
        va, vb = a - c, b - c
        seg = max(3, math.ceil(seg_per_90 * ang / (math.pi / 2)))
        for k in range(seg + 1):
            out.append(c + va.slerp(vb, k / seg).normalized() * rr)
        bends.append((a, d0, b, d1))
    out.append(pts[-1])
    clean = [out[0]] + [q for i, q in enumerate(out[1:]) if (q - out[i]).length > 1e-7]
    return clean, bends


def _frames(path):
    """Parallel-transport frames (same convention as mep.sweep): returns [(tan, nrm, bin)], arc lengths."""
    n = len(path)
    tan = [(path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized() for i in range(n)]
    up = Vector((0, 0, 1)) if abs(tan[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tan[0].cross(up).normalized()
    fr, s, ss = [], 0.0, []
    for i, p in enumerate(path):
        if i:
            s += (p - path[i - 1]).length
            ax = tan[i - 1].cross(tan[i])
            if ax.length > 1e-9:
                nrm = Matrix.Rotation(tan[i - 1].angle(tan[i], 0.0), 3, ax.normalized()) @ nrm
        fr.append((tan[i], nrm.copy(), tan[i].cross(nrm)))
        ss.append(s)
    return fr, ss


def _ring(bm, c, nrm, bi, r, n):
    return [bm.verts.new(c + (nrm * math.cos(2 * math.pi * k / n) + bi * math.sin(2 * math.pi * k / n)) * r)
            for k in range(n)]


def _bridge(bm, ra, rb, uvl, ua, ub, mi, smooth, flip=False, va=None, vb=None):
    n = len(ra)
    for k in range(n):
        k2 = (k + 1) % n
        q = (ra[k], ra[k2], rb[k2], rb[k])
        uvs = ((ua, k / n), (ua, (k + 1) / n), (ub, (k + 1) / n), (ub, k / n))
        if flip:
            q, uvs = q[::-1], uvs[::-1]
        f = bm.faces.new(q)
        f.material_index = mi
        f.smooth = smooth
        for lp, uv in zip(f.loops, uvs):
            lp[uvl].uv = uv


def tube_bm(bm, uvl, path, r, mi=0, n=NSEG, u0=0.0, inward=False, frames=None):
    """Swept tube (outward normals, or inward for a bore). Returns (first ring, last ring, frames, lengths)."""
    fr, ss = frames or _frames(path)
    rings = [_ring(bm, p, f[1], f[2], r, n) for p, f in zip(path, fr)]
    for i in range(len(path) - 1):
        _bridge(bm, rings[i], rings[i + 1], uvl, u0 + ss[i], u0 + ss[i + 1], mi, True, flip=inward)
    return rings[0], rings[-1], fr, ss


def annulus_bm(bm, uvl, c, tan, nrm, bi, r0, r1, mi, u, facing, n=NSEG):
    """Flat ring face between radius r0 and r1, normal along `facing` (+1: along tan, -1: against)."""
    ra, rb = _ring(bm, c, nrm, bi, r0, n), _ring(bm, c, nrm, bi, r1, n)
    # ordering (inner k, inner k2, outer k2, outer k) faces -tan with this frame; flip for +tan
    _bridge(bm, ra, rb, uvl, u, u, mi, False, flip=(facing > 0))
    return ra, rb


def collar_bm(bm, uvl, c, d, nrm, r, mi, width=COLLAR_W, t=COLLAR_T, n=NSEG, u=0.0):
    """Lap collar / socket: a short band proud of the pipe with chamfered edges, from c along d."""
    d = Vector(d).normalized()
    bi = d.cross(nrm)
    prof = [(0.0, r + t * 0.35), (0.0015, r + t), (width - 0.0015, r + t), (width, r + t * 0.35)]
    rings = [_ring(bm, c + d * x, nrm, bi, rr, n) for x, rr in prof]
    for i in range(len(rings) - 1):
        _bridge(bm, rings[i], rings[i + 1], uvl, u + prof[i][0], u + prof[i + 1][0], mi, True)


def new_obj(name, bm, mats, parent=None, coll=None, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    for m in mats:
        me.materials.append(m)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if parent is not None:
        ob.parent = parent
    if bevel:
        std.bevel(ob, bevel, 2, angle=40)
    return ob


def bent_pipe(name, pts, kind, flow=None, bend_r=None, parent=None, coll=None, u0=0.0, ends=(True, True),
              collars=True, glow=0.0, n=NSEG, sockets=None):
    """A real installed pipe through corner points `pts`: every corner a smooth bend of radius bend_r
    (default BEND_R[kind]), insulation following the bend, lap collars where the cladding elbow meets the straight
    (or solvent sockets on a UPVC drain), and cut ends showing jacket / foam / pipe / bore.
    kind: 'cold' | 'hot' (insulated, coloured jacket) | 'drain' (UPVC grey). Returns the object (UV 'flow')."""
    path, bends = fillet(pts, bend_r or BEND_R[kind])
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("flow")
    if kind in ("cold", "hot"):
        mats = [jacket_material(kind, flow, glow), std.M("insulation_black"), core_material(kind),
                jacket_material(kind, None, glow)]
        r_out, r_mid, r_in = R_JACKET[kind], R_CORE[kind], R_CORE[kind] - CORE_WALL[kind]
    else:
        mats = [core_material(kind), core_material(kind), core_material(kind), core_material(kind)]
        r_out = r_mid = R_CORE[kind]
        r_in = r_out - CORE_WALL[kind]
    _, _, fr, ss = tube_bm(bm, uvl, path, r_out, 0, n, u0)
    L = ss[-1]
    for end, on in zip((0, -1), ends):
        if not on:
            continue
        t, nr, bi = fr[end]
        c, face, u = path[end], (-1 if end == 0 else 1), u0 + (0 if end == 0 else L)
        if r_mid < r_out - 1e-6:
            annulus_bm(bm, uvl, c, t, nr, bi, r_mid, r_out, 1, u, face, n)
        annulus_bm(bm, uvl, c, t, nr, bi, r_in, r_mid, 2, u, face, n)
    if any(ends):
        tube_bm(bm, uvl, path, r_in, 2, n, u0, inward=True, frames=(fr, ss))
    if collars:
        w = COLLAR_W if kind != "drain" else 0.038
        t_ = COLLAR_T if kind != "drain" else 0.0035
        for a, d0, b, d1 in bends:
            nr0 = d0.orthogonal().normalized()
            nr1 = d1.orthogonal().normalized()
            collar_bm(bm, uvl, a, -d0, nr0, r_out, 3, w, t_, n)
            collar_bm(bm, uvl, b, d1, nr1, r_out, 3, w, t_, n)
    ob = new_obj(name, bm, mats, parent, coll, bevel=0.0006 if any(ends) else 0.0)
    ob["pipe_kind"], ob["pipe_flow"], ob["pipe_len"] = kind, flow or "", L
    return ob


def apply_style(run_object, kind, flow=None, glow=0.0):
    """Restyle a mep run object in place: kit jacket (labels via its 'flow' UV) or UPVC drain."""
    me = run_object.data
    m = jacket_material(kind, flow, glow) if kind in ("cold", "hot") else core_material("drain")
    if me.materials:
        me.materials[0] = m
    else:
        me.materials.append(m)
    return m


def match_mep_supports(mep):
    """Recolour mep's support materials to the kit palette (galvanised steel, zinc rod)."""
    sup = mep.support_materials()
    for k, key in (("galv", "galvanized"), ("rod", "galvanized"), ("strut", "galvanized")):
        b = sup[k].node_tree.nodes["Principled BSDF"]
        d = std.LIB[key]
        b.inputs["Base Color"].default_value = (*d["base"], 1)
        b.inputs["Roughness"].default_value = d["rough"]
        b.inputs["Metallic"].default_value = d.get("metal", 0)
    return sup


def port(name, p, d, parent=None):
    """Port empty: local -Z points along d (the direction the connecting pipe leaves this end)."""
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "SINGLE_ARROW"
    e.empty_display_size = 0.05
    e.location = Vector(p)
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = Vector(d).normalized().to_track_quat("-Z", "Y")
    bpy.context.scene.collection.objects.link(e)
    if parent is not None:
        e.parent = parent
    return e
