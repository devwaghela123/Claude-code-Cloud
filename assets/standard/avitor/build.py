"""AVITOR outdoor hydronic unit (Jivo Smart Climtech): Standard Kit hero asset. bpy 5.2.2.

Builds four roots in one file (spaced along X so they never overlap):
  STD_avitor__5tr_closed (x = 0)   the hero; proof.jpg
  STD_avitor__5tr_open   (x = 1.8) cutaway for explanation; proof_open.jpg
  STD_avitor__3tr_closed (x = -1.6)
  STD_avitor__8tr_closed (x = 3.8)
Front (circular fan grille) faces -Y. Origin = bottom centre of each unit. Metres, Z up.
Pipe connections are on the left (-X) side panel: chilled water at 0.37 H, hot water at 0.22 H.

Run:  cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/avitor/build.py [--no-proof]
Sources and gaps: SPEC.md next to this file.
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
import std

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
WORDMARK_SVG = os.path.join(REPO, "materials/08_brand/logos_black/AVITOR-wordmark-black.svg")
STK = os.path.join(REPO, "print/stickers_v2/glb/tex/porcelain")
PI = math.pi

# ----------------------------------------------------------------------------------------------------------- models
# Overall L x D x H (deck). Fan grille: Dev 12 Nov: circular grille in the LEFT half of the front face.
# Dev update turn 11: Increase height by 10-15% (3 TR: 1.100m, 5 TR: 1.450m, 8 TR: 1.820m).
# Shift fan position rightwards towards centre (FX shifted from extreme left to comfortable left-of-centre).
MODELS = {
    3: dict(W=0.990, D=0.460, H=1.100, RG=0.190, FX=-0.095),
    5: dict(W=0.990, D=0.460, H=1.450, RG=0.236, FX=-0.115),
    8: dict(W=1.250, D=0.460, H=1.820, RG=0.300, FX=-0.135),
}
OVH = 0.008          # lid overhang beyond the panels, each side
LID_T = 0.035        # lid thickness
SKID_H = 0.030       # galvanised skid rails
BASE_TOP = 0.070     # top of the base pan (= floor of the lower bay)
POST = 0.040         # corner post section
PT = 0.012           # panel depth (folded sheet-metal pan)
REC = 0.0015         # panels sit 1.5 mm behind the post faces (shadow line)
GAP = 0.0015         # half of the 3 mm gap between neighbouring panels
SEAM_K = 0.45        # horizontal seam at 0.45 H (0.44-0.46 H measured)
CHW_K, HW_K = 0.37, 0.22
NOZ_Y = dict(chw_return=-0.145, chw_supply=0.075, hw_return=-0.060, hw_supply=0.075)
NOZ_OUT = 0.085      # nozzle projection outside the side panel
R_STEEL = 0.0167     # 1" steel pipe (33.4 mm OD)
R_CHW_JKT = 0.026    # chilled pipe insulation + blue cladding
R_HW_JKT = 0.022     # hot pipe insulation + red cladding
BEND_R = 0.050       # centre-line bend radius = 1.5 x OD (long-radius elbow)

# ----------------------------------------------------------------------------------------------------------- materials
def mats():
    m = std.M
    P = std._principled; s = std._srgb
    return dict(
        coat=m("powder_coat"), dark=m("powder_coat_dark"), galv=m("galvanized"), steel=m("steel_brushed"),
        stain=m("stainless"), fin=m("aluminium_fin"), cu=m("copper"), brass=m("brass"), rubber=m("rubber"),
        blade=m("fan_blade"), black=m("black_plastic"), grey=m("grey_plastic"), white=m("white_abs"),
        jblue=m("jacket_blue"), jred=m("jacket_red"),
        grille=P("avitor_grille", s("#CFCCC4"), rough=0.38, noise=0.05, bump=0.06),
        guard=P("avitor_guard_black", s("#151617"), rough=0.3, metal=0.55, coat=0.25, noise=0.05),   # v4: black wire fan guard (deck render)
        bezel=P("avitor_guard_bezel", s("#2C2E31"), rough=0.36, metal=0.2, noise=0.05, bump=0.05),
        vent=P("avitor_vent_dark", s("#0C0D0E"), rough=0.6, noise=0.0),
        teal=P("avitor_hx_teal", s("#1E8C8F"), rough=0.32, coat=0.35, noise=0.05),
        red=P("avitor_hx_red", s("#B42F27"), rough=0.32, coat=0.35, noise=0.05),
        castiron=P("avitor_pump_casing", s("#3E4A57"), rough=0.42, noise=0.08, bump=0.15),
        motor=P("avitor_pump_motor", s("#8E959B"), rough=0.35, metal=0.4, noise=0.06),
        comp=P("avitor_compressor", s("#26282A"), rough=0.38, coat=0.2, noise=0.05),
        flange=P("avitor_flange_steel", s("#4A4D50"), rough=0.4, metal=0.7, noise=0.08),
        shroud=P("avitor_shroud", s("#1A1B1C"), rough=0.55, noise=0.05),
        slot=P("avitor_slot_dark", s("#101112"), rough=0.7, noise=0.0),
        wordmark=P("avitor_wordmark", s("#2B2D30"), rough=0.3, coat=0.4, noise=0.02),
        mcb_toggle=P("avitor_mcb_toggle", s("#2E3A44"), rough=0.4, noise=0.0),
        trunk=P("avitor_trunking", s("#9A9EA2"), rough=0.45, noise=0.03),
        term_blue=P("avitor_terminal_blue", s("#2F5EA8"), rough=0.4, noise=0.02),
        yellow=P("avitor_ebox_plate", s("#E3B63A"), rough=0.45, noise=0.04),
    )

# ----------------------------------------------------------------------------------------------------------- mesh helpers
def mesh_obj(name, bm, mat, parent, smooth=True, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    if mat is not None: me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    return ob

def lathe(name, loops, mat, parent, loc=(0, 0, 0), rot=(0, 0, 0), segs=96, smooth=True, bev=0.0, closed=True):
    """Revolve closed (r, z) profile loops around local Z."""
    bm = bmesh.new()
    for loop in loops:
        n = len(loop); rings = []
        for i in range(segs):
            a = 2 * PI * i / segs; c, s_ = math.cos(a), math.sin(a)
            rings.append([bm.verts.new((r * c, r * s_, z)) for r, z in loop])
        for i in range(segs):
            A, B = rings[i], rings[(i + 1) % segs]
            for j in range(n if closed else n - 1):
                k = (j + 1) % n
                try: bm.faces.new((A[j], B[j], B[k], A[k]))
                except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, mat, parent, smooth, loc, rot)
    if bev: std.bevel(ob, bev, 2, angle=40)
    elif smooth:
        w = ob.modifiers.new("wn", "WEIGHTED_NORMAL"); w.keep_sharp = True
    return ob

def rbox(name, size, loc, mat, parent, bev=0.0025, seg=3, rot=(0, 0, 0)):
    return std.rbox(name, size, loc, mat=mat, parent=parent, bev=bev, seg=seg, rot=rot)

def cyl(name, r, h, loc, mat, parent, axis="Z", verts=32, bev=0.0015, seg=2):
    rot = {"Z": (0, 0, 0), "X": (0, PI / 2, 0), "Y": (PI / 2, 0, 0)}[axis]
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg)

def plate_with_hole(name, w, h, t, cx, cz, rh, mat, parent, loc, n=128):
    """Sheet panel in the local XZ plane (front face y=0, back y=t) with a round hole at (cx, cz)."""
    angs = [2 * PI * i / n for i in range(n)]
    for (px, pz) in ((w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)):
        angs.append(math.atan2(pz - cz, px - cx) % (2 * PI))
    angs = sorted(set(round(a, 9) for a in angs))
    bm = bmesh.new(); F, B = [], []
    for a in angs:
        c, s_ = math.cos(a), math.sin(a); ts = []
        if abs(c) > 1e-9: ts += [((w / 2) - cx) / c, ((-w / 2) - cx) / c]
        if abs(s_) > 1e-9: ts += [((h / 2) - cz) / s_, ((-h / 2) - cz) / s_]
        tt = min(x for x in ts if x > 0)
        o = (cx + c * tt, cz + s_ * tt); i_ = (cx + c * rh, cz + s_ * rh)
        F.append((bm.verts.new((o[0], 0, o[1])), bm.verts.new((i_[0], 0, i_[1]))))
        B.append((bm.verts.new((o[0], t, o[1])), bm.verts.new((i_[0], t, i_[1]))))
    m = len(angs)
    for k in range(m):
        q = (k + 1) % m
        bm.faces.new((F[k][0], F[q][0], F[q][1], F[k][1]))
        bm.faces.new((B[k][1], B[q][1], B[q][0], B[k][0]))
        bm.faces.new((F[k][0], B[k][0], B[q][0], F[q][0]))
        bm.faces.new((F[k][1], F[q][1], B[q][1], B[k][1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, mat, parent, True, loc)
    std.bevel(ob, 0.0025, 3, angle=35)
    return ob

# ----------------------------------------------------------------------------------------------------------- pipes
def fillet_path(pts, R, name=""):
    """Polyline -> dense points with circular-arc bends of radius R at every corner."""
    P = [Vector(p) for p in pts]; out = [P[0].copy()]
    for i in range(1, len(P) - 1):
        d1 = (P[i] - P[i - 1]); L1 = d1.length; d1.normalize()
        d2 = (P[i + 1] - P[i]); L2 = d2.length; d2.normalize()
        th = d1.angle(d2)
        if th < 1e-4: out.append(P[i].copy()); continue
        tl = R * math.tan(th / 2)
        lim1 = L1 if i == 1 else L1 / 2
        lim2 = L2 if i == len(P) - 2 else L2 / 2
        if tl > min(lim1, lim2) + 1e-6:
            Rn = min(lim1, lim2) / math.tan(th / 2)
            print(f"  WARN bend {name}#{i}: radius clamped {R:.3f} -> {Rn:.3f}")
            tl = min(lim1, lim2); Rr = Rn
        else:
            Rr = R
        A = P[i] - d1 * tl; nrm = (d2 - d1 * d1.dot(d2)).normalized(); C = A + nrm * Rr
        ax = d1.cross(d2).normalized(); K = max(4, int(th / (PI / 2) * 10))
        for k in range(K + 1):
            q = Quaternion(ax, th * k / K); out.append(C + q @ (A - C))
    out.append(P[-1].copy())
    clean = [out[0]]
    for p in out[1:]:
        if (p - clean[-1]).length > 1e-6: clean.append(p)
    return clean

def trim_path(pts, t0, t1):
    """Cut t0 metres off the start and t1 off the end of a point path."""
    def cut(ps, t):
        if t <= 0: return ps
        acc = 0.0
        for i in range(1, len(ps)):
            seg = (ps[i] - ps[i - 1]).length
            if acc + seg >= t:
                f = (t - acc) / seg; return [ps[i - 1].lerp(ps[i], f)] + ps[i:]
            acc += seg
        return ps[-2:]
    ps = cut(pts, t0); ps = list(reversed(cut(list(reversed(ps)), t1)))
    return ps

def sweep(name, path, r, mat, parent, nseg=18, caps=True):
    """Tube mesh swept along a dense point path (parallel-transport frames)."""
    n = len(path); T = []
    for i in range(n):
        if i == 0: t = path[1] - path[0]
        elif i == n - 1: t = path[-1] - path[-2]
        else: t = (path[i + 1] - path[i]).normalized() + (path[i] - path[i - 1]).normalized()
        T.append(t.normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = T[0].cross(up).normalized(); bm = bmesh.new(); rings = []
    for i in range(n):
        if i > 0:
            ax = T[i - 1].cross(T[i])
            if ax.length > 1e-8:
                N = Quaternion(ax.normalized(), T[i - 1].angle(T[i])) @ N
        # keep N perpendicular
        N = (N - T[i] * N.dot(T[i])).normalized(); Bv = T[i].cross(N)
        # mitre scale at polyline joints keeps the bore round in bends
        sc = 1.0
        rings.append([bm.verts.new(path[i] + (N * math.cos(2 * PI * k / nseg) + Bv * math.sin(2 * PI * k / nseg)) * r * sc)
                      for k in range(nseg)])
    for i in range(n - 1):
        for k in range(nseg):
            q = (k + 1) % nseg
            bm.faces.new((rings[i][k], rings[i][q], rings[i + 1][q], rings[i + 1][k]))
    if caps:
        bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, mat, parent, True)
    for p in ob.data.polygons:
        if len(p.vertices) > 4: p.use_smooth = False
    return ob

PIPE_LOG = []   # (name, dense path, radius) for the clearance check
CONNECTED = {frozenset(p) for p in (   # parts that are meant to touch (pipe ends on their nozzles)
    ("pipe_hw_pump_to_condenser", "condenser~shell"), ("pipe_hw_supply", "condenser~shell"),
    ("pipe_chw_supply", "evaporator~shell"), ("pipe_chw_pump_to_evaporator", "evaporator~shell"),
    ("cu_evaporator_0", "evaporator~shell"), ("cu_evaporator_1", "evaporator~shell"),
    ("cu_condenser_0", "condenser~shell"), ("cu_condenser_1", "condenser~shell"),
    ("pipe_hw_return", "pump_hw~casing"), ("pipe_hw_pump_to_condenser", "pump_hw~casing"),
    ("pipe_chw_return", "pump_chw~casing"), ("pipe_chw_pump_to_evaporator", "pump_chw~casing"))}

def pipe(name, pts, steel_r, jacket_r, jmat, M, parent, R=BEND_R, bare=(0.04, 0.04)):
    """Insulated water pipe: steel core with filleted bends + cladding stopped `bare` short of each end."""
    path = fillet_path(pts, R, name)
    sweep(name + "_steel", path, steel_r, M["galv"], parent, nseg=16)
    if jacket_r:
        jp = trim_path(path, bare[0], bare[1])
        sweep(name + "_cladding", jp, jacket_r, jmat, parent, nseg=20)
    PIPE_LOG.append((name, path, jacket_r or steel_r))
    return path

def copper(name, pts, r, M, parent, R=0.03):
    path = fillet_path(pts, R, name); sweep(name, path, r, M["cu"], parent, nseg=12)
    PIPE_LOG.append((name, path, r)); return path

def clearance_report(extra_capsules=()):
    """Minimum distance between pipe surfaces (and listed component capsules). Negative = clash."""
    def seg_pts(path, step=0.01):
        out = []
        for i in range(1, len(path)):
            a, b = path[i - 1], path[i]; L = (b - a).length; k = max(1, int(L / step))
            out += [a.lerp(b, j / k) for j in range(k)]
        return out + [path[-1]]
    items = [(n, seg_pts(p), r) for n, p, r in PIPE_LOG] + [(n, seg_pts([Vector(a), Vector(b)]), r) for n, a, b, r in extra_capsules]
    worst = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            ni, pi_, ri = items[i]; nj, pj, rj = items[j]
            if ni.split("~")[0] == nj.split("~")[0]: continue
            if frozenset((ni, nj)) in CONNECTED: continue
            d = min((a - b).length for a in pi_[::2] for b in pj[::2]) - ri - rj
            worst.append((d, ni, nj))
    worst.sort()
    for d, a, b in worst[:12]:
        print(f"  clearance {d * 1000:7.1f} mm  {a} <-> {b}")
    return worst

# ----------------------------------------------------------------------------------------------------------- small parts
_SCREW = {}
def screw(name, loc, normal, M, parent):
    """Domed M5 panel screw with a nylon washer, head pointing along `normal`."""
    if "me" not in _SCREW:
        prof = [(0.0, 0.0028), (0.0022, 0.0025), (0.0038, 0.0016), (0.0046, 0.0007), (0.0050, 0.0), (0.0, 0.0)]
        o = lathe("_screw_tmp", [prof], None, None, segs=16, smooth=True)
        _SCREW["me"] = o.data; bpy.data.objects.remove(o, do_unlink=True)
        _SCREW["me"].materials.append(M["stain"])
    ob = bpy.data.objects.new(name, _SCREW["me"]); bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent; ob.location = loc
    ob.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    return ob

def decal(name, code, w, h, loc, rot, parent):
    p = os.path.join(STK, code + ".jpg")
    if not os.path.exists(p): return None
    return std.image_plane(name, p, w, h, loc, parent=parent, rot=rot)

_WM = {}
def wordmark(name, width, loc, rot, M, parent):
    """AVITOR wordmark from the brand SVG as real (0.4 mm proud) geometry. No delta symbol."""
    if "me" not in _WM:
        import addon_utils
        addon_utils.enable("io_curve_svg", default_set=False)
        before = set(bpy.data.objects)
        bpy.ops.import_curve.svg(filepath=WORDMARK_SVG)
        new = [o for o in bpy.data.objects if o not in before and o.type == "CURVE"]
        for o in new:
            o.data.dimensions = "2D"; o.data.fill_mode = "BOTH"; o.data.extrude = 0.0; o.data.resolution_u = 6
        bpy.ops.object.select_all(action="DESELECT")
        for o in new: o.select_set(True)
        bpy.context.view_layer.objects.active = new[0]
        bpy.ops.object.convert(target="MESH")
        bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        me = o.data; xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; s = 1.0 / (max(xs) - min(xs))
        for v in me.vertices: v.co = ((v.co.x - cx) * s, (v.co.y - cy) * s, 0)
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        r = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        for v in [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]: v.co.z += 0.4e-3   # unit-width space; rescaled below
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        me.materials.clear(); me.materials.append(M["wordmark"])
        _WM["me"] = me; _WM["aspect"] = (max(ys) - min(ys)) * s
        coll = [c for c in bpy.data.collections if c.name.lower().endswith(".svg")]
        bpy.data.objects.remove(o, do_unlink=True)
        for c in coll: bpy.data.collections.remove(c)
    ob = bpy.data.objects.new(name, _WM["me"]); bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    ob.scale = (width, width, 1.0)   # z (relief) stays 0.4 mm
    return ob

# ----------------------------------------------------------------------------------------------------------- fan + grille
def fan_assembly(root, M, yf, FX, FZ, RG):
    """Circular slotted grille flush with the front panel (Dev, 12 Nov) and the axial fan behind it."""
    g = bpy.data.objects.new("fan", None); bpy.context.scene.collection.objects.link(g)
    g.parent = root; g.location = (FX, yf, FZ); g.rotation_euler = (PI / 2, 0, 0)   # local +Z -> world -Y
    RH = RG - 0.006; ri = RG - 0.020
    # bezel ring: sits on the panel face, overlaps the hole edge
    bez = [(ri, -0.008), (RH - 0.001, -0.008), (RH - 0.001, 0.0), (RG, 0.0), (RG, 0.0018), (RG - 0.0025, 0.0045),
           (ri + 0.0025, 0.0045), (ri, 0.0018)]
    lathe("fan_grille_bezel", [bez], M["bezel"], g, segs=128, smooth=True)
    # v4 (Dev, 13 Nov: "the grille is just a flat thing"): a black wire guard domed 28 mm proud of the panel,
    # concentric round wire rings, an X of four spokes and a hub badge, the fan visible behind it, as in Jivo's deck renders.
    DOME = 0.028
    def zd(r): return 0.004 + DOME * max(0.0, 1 - (r / ri) ** 2)
    rings, r = [], 0.075
    while r < ri - 0.006:
        w = 0.0026; zc = zd(r); circ = [(r + w * math.cos(k * PI / 4), zc + w * math.sin(k * PI / 4)) for k in range(8)]
        rings.append(circ); r += 0.021
    lathe("fan_guard_rings", rings, M["guard"], g, segs=112, smooth=True)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        path = [Vector((rr * math.cos(a), rr * math.sin(a), zd(rr) + 0.004)) for rr in [0.05 + (ri - 0.05) * t / 10 for t in range(11)]]
        path.append(Vector((ri * math.cos(a), ri * math.sin(a), -0.004)))
        sweep(f"fan_guard_spoke_{k}", path, 0.0042, M["guard"], g, nseg=10)
    lathe("fan_guard_hub", [[(0.0, zd(0) + 0.012), (0.035, zd(0) + 0.011), (0.052, zd(0) + 0.006), (0.056, zd(0) - 0.004),
                             (0.056, zd(0) - 0.012), (0.0, zd(0) - 0.012)]], M["guard"], g, segs=64, smooth=True)
    lathe("fan_guard_rim", [[(ri - 0.003, -0.004), (ri + 0.004, -0.004), (ri + 0.004, zd(ri - 0.004) + 0.006),
                             (ri - 0.003, zd(ri - 0.004) + 0.006)]], M["guard"], g, segs=128, smooth=True, bev=0.001)
    # venturi shroud behind the panel + flange
    lathe("fan_shroud", [[(RH - 0.003, -PT - 0.135), (RH - 0.0015, -PT - 0.135), (RH - 0.0015, -PT - 0.004),
                          (RH + 0.016, -PT - 0.0005), (RH + 0.016, -PT - 0.002), (RH - 0.003, -PT - 0.006)]],
          M["shroud"], g, segs=96, smooth=True)
    # blades: 4 swept sickle blades, twisted, cambered
    rt = RH - 0.014; r0 = 0.052; NS, NT = 16, 9; sc = RG / 0.236
    for b in range(4):
        bm = bmesh.new(); grid = []
        for i in range(NS + 1):
            u = i / NS; s = r0 + (rt - r0) * u
            chord = (0.10 + 0.10 * u) * sc
            f = 1.0 if u < 0.78 else math.sqrt(max(0.0, 1 - ((u - 0.78) / 0.22) ** 2))
            chord *= max(f, 0.18)
            beta = math.radians(38 - 20 * u); phi = 0.55 * u * u
            row = []
            for j in range(NT + 1):
                t = j / NT - 0.5; c = t * chord
                ang = b * PI / 2 + phi + c * math.cos(beta) / s
                a = -PT - 0.047 + c * math.sin(beta) + 0.06 * chord * (1 - 4 * t * t)
                row.append(bm.verts.new((s * math.cos(ang), s * math.sin(ang), a)))
            grid.append(row)
        for i in range(NS):
            for j in range(NT):
                bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        ob = mesh_obj(f"fan_blade_{b}", bm, M["blade"], g, True)
        so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.003; so.offset = 0
        ob.modifiers.new("sub", "SUBSURF").levels = 1
    lathe("fan_hub", [[(0.0, -PT - 0.018), (0.03, -PT - 0.020), (0.05, -PT - 0.026), (0.06 * sc, -PT - 0.036),
                       (0.06 * sc, -PT - 0.085), (0.0, -PT - 0.085)]], M["blade"], g, segs=48, smooth=True)
    rm_ = 0.062 * sc
    lathe("fan_motor", [[(0.0, -PT - 0.086), (rm_, -PT - 0.086), (rm_, -PT - 0.148), (0.0, -PT - 0.148)]],
          M["dark"], g, segs=48, bev=0.003)
    for k in range(4):   # motor support arms bolted to the shroud
        a = PI / 4 + k * PI / 2; L = (RH - 0.003) - 0.04; rm = 0.04 + L / 2
        rbox(f"fan_arm_{k}", (L, 0.022, 0.005), (rm * math.cos(a), rm * math.sin(a), -PT - 0.142), M["galv"], g,
             bev=0.001, seg=1, rot=(0, 0, a))
    return g

# ----------------------------------------------------------------------------------------------------------- coil + back grille
def coil_and_grille(root, M, xo, yo, zs, zt):
    xin = xo - POST - 0.012; z0 = zs + 0.032; z1 = zt - 0.012; y0, y1 = yo - 0.072, yo - 0.022
    rbox("coil_drain_pan", (2 * xin + 0.02, y1 - y0 + 0.02, 0.026), (0, (y0 + y1) / 2, zs + 0.016), M["galv"], root, bev=0.002)
    # Solid aluminum fin pack block: eliminates 400-fin geometry moiré aliasing while maintaining authentic coil volume
    rbox("coil_fin_pack", (2 * xin, y1 - y0, z1 - z0), (0, (y0 + y1) / 2, (z0 + z1) / 2), M["fin"], root, bev=0.001)
    for sx in (-1, 1):
        rbox(f"coil_end_plate_{'L' if sx < 0 else 'R'}", (0.0015, y1 - y0 + 0.012, z1 - z0 + 0.01),
             (sx * (xin + 0.002), (y0 + y1) / 2, (z0 + z1) / 2), M["galv"], root, bev=0.0006, seg=1)
    # copper hairpin return bends (right) and header (left): 2 rows, 25 mm tube pitch
    n = int((z1 - z0 - 0.03) / 0.05); rows = (y0 + 0.014, y1 - 0.014)
    tor = None
    for yi, yr in enumerate(rows):
        for k in range(n):
            zc = z0 + 0.0275 + k * 0.05 + (0.0125 if yi else 0)
            if tor is None:
                tor = std.torus("coil_return_bend", 0.0125, 0.0048, (xin + 0.004, yr, zc), M["cu"], root,
                                rot=(PI / 2, 0, 0), major=20, minor=8)
                bm = bmesh.new(); bm.from_mesh(tor.data)       # keep only the outer half (a real U-bend)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < -1e-5], context="VERTS"); bm.to_mesh(tor.data); bm.free()
                tor.rotation_euler = (PI / 2, 0, 0)
            else:
                o = bpy.data.objects.new("coil_return_bend", tor.data); bpy.context.scene.collection.objects.link(o)
                o.parent = root; o.location = (xin + 0.004, yr, zc); o.rotation_euler = (PI / 2, 0, 0)
    for yi, yr in enumerate(rows):
        cyl(f"coil_header_{yi}", 0.011, z1 - z0 - 0.02, (-xin - 0.016, yr, (z0 + z1) / 2), M["cu"], root, verts=16, bev=0.002)
    # square wire grille on the back face (welded mesh, 4 mm wire, strict 50 mm unified square pitch) inside a flat-bar frame
    yb = yo - REC; gx0, gx1 = -xo + POST + 0.004, xo - POST - 0.004; gz0, gz1 = zs + GAP + 0.004, zt - 0.006
    fw = 0.022
    for nm, sz, lc in (("top", (gx1 - gx0, 0.006, fw), (0, yb - 0.003, gz1 - fw / 2)),
                       ("bottom", (gx1 - gx0, 0.006, fw), (0, yb - 0.003, gz0 + fw / 2)),
                       ("left", (fw, 0.006, gz1 - gz0), (gx0 + fw / 2, yb - 0.003, (gz0 + gz1) / 2)),
                       ("right", (fw, 0.006, gz1 - gz0), (gx1 - fw / 2, yb - 0.003, (gz0 + gz1) / 2))):
        rbox(f"coil_grille_frame_{nm}", sz, lc, M["coat"], root, bev=0.0015, seg=2)
    ix0, ix1, iz0, iz1 = gx0 + fw, gx1 - fw, gz0 + fw, gz1 - fw
    w_inner = ix1 - ix0; h_inner = iz1 - iz0
    P = 0.050   # unified 50 mm square pitch (dx == dz == 0.050 m)
    nx = max(2, int(w_inner / P))
    nz = max(2, int(h_inner / P))
    x_start = - ((nx - 1) * P) / 2
    z_start = (iz0 + iz1) / 2 - ((nz - 1) * P) / 2
    wv = cyl("coil_grille_wire_v", 0.002, gz1 - gz0 - 0.01, (x_start, yb - 0.0015, (gz0 + gz1) / 2),
             M["coat"], root, verts=8, bev=0)
    std.array_grid(wv, nx=nx, dx=P)
    wh = cyl("coil_grille_wire_h", 0.002, gx1 - gx0 - 0.01, (0, yb - 0.0055, z_start), M["coat"], root,
             verts=8, bev=0)
    wh.data.transform(Matrix.Rotation(PI / 2, 4, "Y"))
    std.array_grid(wh, nz=nz, dz=P)
    for (x, z) in ((gx0 + 0.011, gz0 + 0.011), (gx1 - 0.011, gz0 + 0.011), (gx0 + 0.011, gz1 - 0.011), (gx1 - 0.011, gz1 - 0.011),
                   (0, gz1 - 0.011), (0, gz0 + 0.011)):
        screw("screw_grille", (x, yb, z), (0, 1, 0), M, root)
    return (y0, y1)

# ----------------------------------------------------------------------------------------------------------- cabinet
def cabinet(root, M, W, D, H, variant, FX, RG):
    xo, yo = W / 2 - OVH, D / 2 - OVH; zt = H - LID_T; zs = SEAM_K * H
    openv = variant == "open"
    # base: galvanised skids + dark plinth pan (recessed)
    for sy in (-1, 1):
        rbox(f"base_skid_{'F' if sy < 0 else 'B'}", (2 * xo - 0.03, 0.06, SKID_H), (0, sy * (yo - 0.055), SKID_H / 2), M["galv"], root,
             bev=0.0015, seg=2)
        for sx in (-1, 1):
            cyl("base_skid_bolt", 0.009, 0.004, (sx * (xo - 0.06), sy * (yo - 0.055), SKID_H + 0.002), M["stain"], root, verts=6, bev=0.0008)
        # Neoprene vibration isolator footpads under skid channels
        for sx in (-1, 0, 1):
            cyl(f"skid_isolator_{sy}_{sx}", 0.028, 0.012, (sx * (xo - 0.08), sy * (yo - 0.055), 0.006), M["rubber"], root, verts=24, bev=0.002)
    rbox("base_pan", (2 * xo - 0.006, 2 * yo - 0.006, BASE_TOP - SKID_H), (0, 0, (BASE_TOP + SKID_H) / 2), M["dark"], root, bev=0.003)
    # corner posts
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox("corner_post", (POST, POST, zt - BASE_TOP), (sx * (xo - POST / 2), sy * (yo - POST / 2), (zt + BASE_TOP) / 2),
                 M["coat"], root, bev=0.006, seg=4)
    # lid: slight overhang, rounded edges, drip edge underside
    rbox("lid", (W, D, LID_T), (0, 0, H - LID_T / 2), M["coat"], root, bev=0.009, seg=5)
    # panels
    pz0, pz1 = BASE_TOP + 0.002, zs - GAP          # lower band
    uz0, uz1 = zs + GAP, zt - 0.002                # upper band
    fx0, fx1 = -xo + POST + GAP, xo - POST - GAP   # front/back panel span
    sy0, sy1 = -yo + POST + GAP, yo - POST - GAP   # side panel span
    yf = -yo + REC                                 # front panel outer face
    def front_back(nm, y_face, sgn, z0, z1):
        rbox(nm, (fx1 - fx0, PT, z1 - z0), (0, y_face + sgn * PT / 2, (z0 + z1) / 2), M["coat"], root)
        nrm = (0, -sgn, 0)
        for x in (fx0 + 0.016, fx1 - 0.016) + ((0.0,) if fx1 - fx0 > 0.6 else ()):
            for z in (z0 + 0.016, z1 - 0.016):
                screw("screw_panel", (x, y_face, z), nrm, M, root)
    def side(nm, sx, z0, z1):
        x_face = sx * (xo - REC)
        rbox(nm, (PT, sy1 - sy0, z1 - z0), (x_face - sx * PT / 2, 0, (z0 + z1) / 2), M["coat"], root)
        for y in (sy0 + 0.016, sy1 - 0.016):
            for z in (z0 + 0.016, z1 - 0.016) + (((z0 + z1) / 2,) if z1 - z0 > 0.55 else ()):
                screw("screw_panel", (x_face, y, z), (sx, 0, 0), M, root)
        return x_face
    # front upper with the round fan opening
    FZ = 0.72 * H; RH = RG - 0.006; ph = uz1 - uz0
    plate_with_hole("panel_front_upper", fx1 - fx0, ph, PT, FX, FZ - (uz0 + uz1) / 2, RH, M["coat"], root,
                    loc=(0, yf, (uz0 + uz1) / 2))
    for x in (fx0 + 0.016, fx1 - 0.016):
        for z in (uz0 + 0.016, uz1 - 0.016):
            screw("screw_panel", (x, yf, z), (0, -1, 0), M, root)
    fan_assembly(root, M, yf, FX, FZ, RG)
    # BRANDING (Dev, 13 Nov: "the machine doesn't have the AVITOR logo, no branding"): the full-colour wordmark
    # (black letters + red/blue bar + SMART HYDRONIC SYSTEM, from materials/08_brand) as a printed decal.
    # Small mark top right of the fan panel; the big one centred on the lower front door (closed unit).
    WM = os.path.join(os.path.dirname(__file__), "tex", "avitor_wordmark_color.png"); WM_AR = 501 / 2048
    DL = os.path.join(os.path.dirname(__file__), "tex", "avitor_delta_color.png"); DL_AR = 800 / 1024
    dlw = 0.13 * W   # v4 (Dev, 13 Nov): the delta logo at the top right of the fan panel, as on Jivo's deck renders
    std.image_plane("brand_delta", DL, dlw, dlw * DL_AR, (fx1 - 0.075 - dlw / 2, yf - 0.0006, uz1 - 0.06 - dlw * DL_AR / 2),
                    parent=root, rot=(PI / 2, 0, 0))
    # side intake vent beside the fan (two columns of pressed slots), as on the deck renders
    vx = min(fx1 - 0.09, FX + RG + 0.11)
    for cx in (vx - 0.016, vx + 0.016):
        for k in range(6):
            rbox("front_vent_slot", (0.018, 0.004, 0.0045), (cx, yf - 0.0004, FZ - 0.05 + k * 0.016), M["vent"], root, bev=0.0012, seg=2)
    if not openv:
        front_back("panel_front_lower", yf, 1, pz0, pz1)
        wmb = 0.44 * W
        std.image_plane("brand_wordmark_front", WM, wmb, wmb * WM_AR, (0.0, yf - 0.0006, pz0 + 0.52 * (pz1 - pz0)),
                        parent=root, rot=(PI / 2, 0, 0))
        # Quarter-turn coin latches on lower service door
        for lx in (-0.25, 0.25):
            lathe(f"front_latch_bezel_{lx}", [[(0.012, 0.0), (0.016, 0.0), (0.0165, 0.002), (0.012, 0.002)]],
                  M["stain"], root, loc=(lx, yf - 0.001, pz1 - 0.06), rot=(PI / 2, 0, 0), segs=24)
            cyl(f"front_latch_core_{lx}", 0.011, 0.003, (lx, yf - 0.0015, pz1 - 0.06), M["dark"], root, axis="Y", verts=24)
            rbox(f"front_latch_slot_{lx}", (0.014, 0.002, 0.003), (lx, yf - 0.0025, pz1 - 0.06), M["black"], root, bev=0.0004)
    front_back("panel_back_lower", yo - REC, -1, pz0, pz1)
    decal("label_rating_plate", "T01", 0.170, 0.125, (fx1 - 0.16, yo - REC + 0.0004, pz0 + 0.30), parent=root, rot=(PI / 2, 0, PI))
    # right (+X) side: lower panel with pressed louvres (kept in the cutaway too), upper panel (removed when open)
    xr = side("panel_right_lower", 1, pz0, pz1)
    for gy in (-0.095, 0.095):
        for cy in (-0.024, 0.024):
            for k in range(5):
                z = pz0 + 0.14 + k * 0.042
                rbox("louvre_hood", (0.006, 0.040, 0.012), (xr + 0.0025, gy + cy, z), M["coat"], root, bev=0.002, seg=2)
                rbox("louvre_slot", (0.0012, 0.036, 0.004), (xr + 0.0004, gy + cy, z - 0.0085), M["slot"], root, bev=0.0004, seg=1)
    if not openv:
        side("panel_right_upper", 1, uz0, uz1)
    # left (-X) side: pipe connections (lower), electrics behind the upper panel
    xl = -(xo - REC)
    if not openv:
        side("panel_left_lower", -1, pz0, pz1)
        side("panel_left_upper", -1, uz0, uz1)
        decal("label_danger_electric", "T02", 0.160, 0.110, (xl - 0.0004, 0, uz0 + 0.62 * (uz1 - uz0)), parent=root,
              rot=(PI / 2, 0, -PI / 2))
        # power entry: cable gland on the upper left panel
        cyl("power_gland_nut", 0.014, 0.012, (xl - 0.006, 0.12, uz0 + 0.07), M["black"], root, axis="X", verts=6, bev=0.001)
        cyl("power_gland_dome", 0.010, 0.016, (xl - 0.018, 0.12, uz0 + 0.07), M["black"], root, axis="X", verts=16, bev=0.003)
        port("PORT_power_1", (xl - 0.026, 0.12, uz0 + 0.07), root)
    # Recessed lifting pocket handles on side panels
    for sx, x_side in ((-1, xl), (1, xr)):
        rbox(f"lift_handle_pocket_{sx}", (0.014, 0.130, 0.060), (x_side + sx * 0.004, 0, (pz0 + pz1) / 2), M["dark"], root, bev=0.003)
        rbox(f"lift_handle_grip_{sx}", (0.008, 0.110, 0.016), (x_side - sx * 0.002, 0, (pz0 + pz1) / 2 + 0.012), M["stain"], root, bev=0.002)
    coil_and_grille(root, M, xo, yo, zs, zt)
    return dict(xo=xo, yo=yo, zs=zs, zt=zt, yf=yf, xl=xl, xr=xr, FZ=FZ)

def port(name, loc, root, direction=(-1, 0, 0)):
    e = bpy.data.objects.new(name, None); e.empty_display_type = "SINGLE_ARROW"; e.empty_display_size = 0.08
    bpy.context.scene.collection.objects.link(e); e.parent = root; e.location = loc
    e.rotation_euler = (-Vector(direction)).to_track_quat("Z", "Y").to_euler()   # local -Z along the pipe
    return e

def side_nozzles(root, M, C, H, openv):
    """Threaded connections through the left panel: grommet, steel stub, hex union, BSP thread, colour band, label."""
    xl = C["xl"]; out = {}
    labels = dict(chw_supply="C01", chw_return="C02", hw_supply="C03", hw_return="C04")
    for kind, zk in (("chw_supply", CHW_K), ("chw_return", CHW_K), ("hw_supply", HW_K), ("hw_return", HW_K)):
        y = NOZ_Y[kind]; z = zk * H; band = M["jblue"] if kind.startswith("chw") else M["jred"]
        x_end = xl - NOZ_OUT
        if not openv:
            lathe(f"nozzle_grommet_{kind}", [[(0.0175, 0.0), (0.030, 0.0), (0.031, 0.003), (0.029, 0.006), (0.0175, 0.006)]],
                  M["rubber"], root, loc=(xl, y, z), rot=(0, -PI / 2, 0), segs=32)
            cyl(f"nozzle_pipe_{kind}", R_STEEL, (xl + 0.03) - (x_end + 0.03), ((xl + 0.03 + x_end + 0.03) / 2, y, z), M["galv"],
                root, axis="X", verts=24, bev=0.001)   # in the cutaway the internal pipe itself runs out to the union
        cyl(f"nozzle_band_{kind}", R_STEEL + 0.0022, 0.022, (xl - 0.022, y, z), band, root, axis="X", verts=24, bev=0.0008)
        cyl(f"nozzle_union_{kind}", 0.0265, 0.022, (x_end + 0.045, y, z), M["brass"], root, axis="X", verts=6, bev=0.0015)
        cyl(f"nozzle_thread_{kind}", 0.0165, 0.034, (x_end + 0.017, y, z), M["brass"], root, axis="X", verts=24, bev=0.0012)
        for k in range(6):
            std.torus(f"nozzle_thread_ridge_{kind}", 0.0165, 0.0009, (x_end + 0.006 + k * 0.0045, y, z), M["brass"], root,
                      rot=(0, PI / 2, 0), major=24, minor=4)
        port(f"PORT_{kind}_1", (x_end, y, z), root)
        if not openv:
            decal(f"label_{kind}", labels[kind], 0.074, 0.030, (xl - 0.0004, y, z + 0.052), parent=root, rot=(PI / 2, 0, -PI / 2))
        out[kind] = (x_end, y, z)
    return out

# ----------------------------------------------------------------------------------------------------------- open-variant internals (5 TR)
def shell_hx(name, M, mat, parent, x0, x1, y, z, r):
    """Horizontal shell-and-tube heat exchanger: painted shell, bolted flanges, dished heads."""
    cyl(name + "_shell", r, x1 - x0, ((x0 + x1) / 2, y, z), mat, parent, axis="X", verts=48, bev=0.003)
    rf = r + 0.016
    for sx, xe in ((-1, x0), (1, x1)):
        cyl(f"{name}_flange_{'L' if sx < 0 else 'R'}", rf, 0.014, (xe + sx * 0.007, y, z), M["flange"], parent, axis="X", verts=48, bev=0.002)
        prof = [(0.0, 0.0), (r - 0.004, 0.0), (r - 0.004, 0.012), (r * 0.82, 0.030), (r * 0.5, 0.042), (0.0, 0.046)]
        lathe(f"{name}_head_{'L' if sx < 0 else 'R'}", [prof], mat, parent, loc=(xe + sx * 0.014, y, z),
              rot=(0, sx * PI / 2, 0), segs=48, smooth=True)
        for k in range(12):
            a = 2 * PI * k / 12
            cyl(f"{name}_bolt", 0.0055, 0.006, (xe + sx * 0.017, y + (rf - 0.008) * math.cos(a), z + (rf - 0.008) * math.sin(a)),
                M["stain"], parent, axis="X", verts=6, bev=0.0008)
    return (x0 - 0.06, x1 + 0.06)

def nozzle_flange(name, M, parent, p, d, r_pipe=R_STEEL):
    """Welded nozzle + flange pair at point p facing direction d (unit axis)."""
    d = Vector(d); rot = d.to_track_quat("Z", "Y").to_euler()
    o = std.cyl(name, 0.040, 0.012, Vector(p), mat=M["flange"], parent=parent, rot=rot, verts=32, bev=0.0015)
    for k in range(4):
        a = PI / 4 + k * PI / 2; q = rot.to_matrix()
        off = q @ Vector((0.030 * math.cos(a), 0.030 * math.sin(a), 0.0075))
        std.cyl(name + "_bolt", 0.005, 0.004, Vector(p) + off, mat=M["stain"], parent=parent, rot=rot, verts=6, bev=0.0006)

def pump(name, M, parent, x, y, zp, inlet_dir=1):
    """Vertical in-line circulator: ports on one horizontal axis (along X), motor vertical on top."""
    L2 = 0.09   # half port-to-port
    cyl(name + "_casing", 0.050, 0.10, (x, y, zp), M["castiron"], parent, verts=40, bev=0.006, seg=3)
    cyl(name + "_ports", 0.024, 2 * L2 - 0.02, (x, y, zp), M["castiron"], parent, axis="X", verts=24, bev=0.002)
    for sx in (-1, 1):
        cyl(f"{name}_port_flange", 0.042, 0.014, (x + sx * (L2 - 0.007), y, zp), M["castiron"], parent, axis="X", verts=32, bev=0.002)
        for k in range(4):
            a = PI / 4 + k * PI / 2
            cyl(f"{name}_flange_bolt", 0.0055, 0.024, (x + sx * (L2 - 0.007), y + 0.031 * math.cos(a), zp + 0.031 * math.sin(a)),
                M["stain"], parent, axis="X", verts=6, bev=0.0008)
    rbox(name + "_foot", (0.10, 0.07, zp - 0.05 - BASE_TOP), (x, y, (zp - 0.05 + BASE_TOP) / 2), M["castiron"], parent, bev=0.003)
    cyl(name + "_lantern", 0.034, 0.03, (x, y, zp + 0.065), M["castiron"], parent, verts=32, bev=0.003)
    zm0, zm1 = zp + 0.08, zp + 0.19
    cyl(name + "_motor", 0.050, zm1 - zm0, (x, y, (zm0 + zm1) / 2), M["motor"], parent, verts=40, bev=0.004)
    fin = rbox(name + "_motor_fin", (0.006, 0.0025, zm1 - zm0 - 0.012), (x + 0.052, y, (zm0 + zm1) / 2), M["motor"], parent,
               bev=0.0008, seg=1)
    for k in range(1, 16):
        a = 2 * PI * k / 16; o = bpy.data.objects.new(fin.name, fin.data); bpy.context.scene.collection.objects.link(o)
        o.parent = parent; o.location = (x + 0.052 * math.cos(a), y + 0.052 * math.sin(a), (zm0 + zm1) / 2); o.rotation_euler = (0, 0, a)
        for md in fin.modifiers:
            m2 = o.modifiers.new(md.name, md.type)
            for at in ("width", "segments", "limit_method", "angle_limit", "harden_normals", "keep_sharp"):
                if hasattr(md, at): setattr(m2, at, getattr(md, at))
    cyl(name + "_fan_cowl", 0.054, 0.028, (x, y, zm1 + 0.014), M["dark"], parent, verts=40, bev=0.004)
    rbox(name + "_terminal_box", (0.05, 0.04, 0.05), (x + 0.07, y, zm0 + 0.06), M["motor"], parent, bev=0.004)
    cyl(name + "_cable_gland", 0.008, 0.012, (x + 0.07, y, zm0 + 0.091), M["black"], parent, verts=12, bev=0.001)
    return (x - L2, x + L2)

def internals_5tr(root, M, C, N, H=1.450):
    xo, yo, zs = C["xo"], C["yo"], C["zs"]; xin = xo - REC - PT
    zc, ze = HW_K * H, CHW_K * H     # hot nozzle, chilled nozzle
    zC, zE = 0.19, ze                 # condenser axis (bottom), evaporator axis (top) = chilled nozzle height
    yHX, rE, rC = 0.075, 0.080, 0.080
    # partition shelf between the bays (galvanised), with drain pan for the coil above
    rbox("shelf", (2 * xin, 2 * (yo - REC - PT), 0.003), (0, 0, zs - 0.0015), M["galv"], root, bev=0.0008, seg=1)
    # heat exchangers: evaporator (teal, chilled side) above, condenser (red, hot side) below
    shell_hx("evaporator", M, M["teal"], root, -0.24, 0.30, yHX, zE, rE)
    shell_hx("condenser", M, M["red"], root, -0.24, 0.30, yHX, zC, rC)
    # supports: two galvanised uprights at the back + straps
    for xs in (-0.12, 0.20):
        rbox("hx_upright", (0.035, 0.035, zs - BASE_TOP - 0.003), (xs, 0.19, (zs + BASE_TOP) / 2 - 0.0015), M["galv"], root, bev=0.002)
        for zz, rr in ((zE, rE), (zC, rC)):
            std.cyl("hx_strap", rr + 0.003, 0.03, (xs, yHX, zz), mat=M["galv"], parent=root, rot=(0, PI / 2, 0), verts=48, bev=0.001)
            rbox("hx_strap_bracket", (0.03, 0.19 - (yHX + rr), 0.03), (xs, (0.19 + yHX + rr) / 2, zz), M["galv"], root, bev=0.0015)
        rbox("hx_saddle", (0.04, 0.11, zC - rC - BASE_TOP + 0.01), (xs, yHX, (zC - rC + BASE_TOP) / 2 + 0.005), M["galv"], root, bev=0.002)
    # pumps: P_HW (left, behind the chilled lane), P_CHW (front lane)
    yH, yCh = NOZ_Y["hw_return"], NOZ_Y["chw_return"]
    pump("pump_hw", M, root, -0.25, yH, zC)
    pump("pump_chw", M, root, 0.05, yCh, zC)
    X = {k: (v[0] + 0.03, v[1], v[2]) for k, v in N.items()}   # internal pipe runs out to the union
    OUTB = 0.115   # cladding stops 30 mm inside the panel line
    pipes = []
    # hot water: return -> pump -> condenser (right head) ; condenser (left head) -> supply
    nozzle_flange("condenser_noz_R", M, root, (0.36 + 0.02, yHX, zC), (1, 0, 0))
    nozzle_flange("condenser_noz_L", M, root, (-0.36 - 0.02, yHX, zC), (-1, 0, 0))
    std.cyl("condenser_noz_R_neck", R_STEEL, 0.03, (0.36 + 0.005, yHX, zC), mat=M["flange"], parent=root, rot=(0, PI / 2, 0), verts=24)
    std.cyl("condenser_noz_L_neck", R_STEEL, 0.03, (-0.36 - 0.005, yHX, zC), mat=M["flange"], parent=root, rot=(0, PI / 2, 0), verts=24)
    pipe("pipe_hw_return", [X["hw_return"], (-0.42, yH, zc), (-0.42, yH, zC), (-0.34, yH, zC)], R_STEEL, R_HW_JKT, M["jred"], M, root, bare=(OUTB, 0.04))
    pipe("pipe_hw_pump_to_condenser", [(-0.16, yH, zC), (0.44, yH, zC), (0.44, yHX, zC), (0.386, yHX, zC)], R_STEEL, R_HW_JKT, M["jred"], M, root)
    pipe("pipe_hw_supply", [(-0.386, yHX, zC), (-0.44, yHX, zC), (-0.44, yHX, zc), X["hw_supply"]], R_STEEL, R_HW_JKT, M["jred"], M, root, bare=(0.04, OUTB))
    # chilled water: return -> pump -> evaporator (front nozzle, right) ; evaporator (left head) -> supply
    nozzle_flange("evaporator_noz_front", M, root, (0.24, yHX - rE - 0.022, zE), (0, -1, 0))
    std.cyl("evaporator_noz_front_neck", R_STEEL, 0.03, (0.24, yHX - rE - 0.008, zE), mat=M["flange"], parent=root, rot=(PI / 2, 0, 0), verts=24)
    nozzle_flange("evaporator_noz_L", M, root, (-0.36 - 0.02, yHX, zE), (-1, 0, 0))
    std.cyl("evaporator_noz_L_neck", R_STEEL, 0.03, (-0.36 - 0.005, yHX, zE), mat=M["flange"], parent=root, rot=(0, PI / 2, 0), verts=24)
    pipe("pipe_chw_return", [X["chw_return"], (-0.40, yCh, ze), (-0.40, yCh, zC), (-0.04, yCh, zC)], R_STEEL, R_CHW_JKT, M["jblue"], M, root, bare=(OUTB, 0.04))
    pipe("pipe_chw_pump_to_evaporator", [(0.14, yCh, zC), (0.24, yCh, zC), (0.24, yCh, zE), (0.24, yHX - rE - 0.028, zE)],
         R_STEEL, R_CHW_JKT, M["jblue"], M, root)
    pipe("pipe_chw_supply", [(-0.386, yHX, zE), X["chw_supply"]], R_STEEL, R_CHW_JKT, M["jblue"], M, root, bare=(0.04, OUTB))
    # refrigerant copper stubs into the shelf (lines continue to the compressor above)
    for k, x in enumerate((0.05, 0.16)):
        copper(f"cu_evaporator_{k}", [(x, yHX, zE + rE - 0.004), (x, yHX, zs + 0.004)], 0.008 if k else 0.011, M, root)
        copper(f"cu_condenser_{k}", [(x - 0.04, yHX + 0.04, zC + 0.065), (x - 0.04, 0.172, zC + 0.13), (x - 0.04, 0.172, zs + 0.004)],
               0.008, M, root, R=0.03)
    # upper bay: scroll compressor (right), electrical box (left)
    cxp, cyp, cr = 0.31, -0.02, 0.095
    for k in range(3):
        a = PI / 2 + k * 2 * PI / 3
        cyl("compressor_grommet", 0.016, 0.022, (cxp + 0.115 * math.cos(a), cyp + 0.115 * math.sin(a) * 0.8, zs + 0.011), M["rubber"], root, verts=16, bev=0.003)
    rbox("compressor_base_plate", (0.25, 0.20, 0.006), (cxp, cyp, zs + 0.025), M["comp"], root, bev=0.002)
    zb0 = zs + 0.028
    lathe("compressor_shell", [[(0.0, zb0), (cr - 0.02, zb0), (cr, zb0 + 0.03), (cr, zb0 + 0.33), (cr + 0.004, zb0 + 0.335),
                                (cr + 0.004, zb0 + 0.345), (cr, zb0 + 0.35), (cr - 0.01, zb0 + 0.40), (cr * 0.6, zb0 + 0.43),
                                (0.0, zb0 + 0.44)]], M["comp"], root, loc=(cxp, cyp, 0), segs=48)
    rbox("compressor_terminal_cover", (0.03, 0.09, 0.10), (cxp + cr + 0.01, cyp, zb0 + 0.25), M["comp"], root, bev=0.008, seg=3)
    copper("cu_compressor_discharge", [(cxp, cyp, zb0 + 0.435), (cxp, cyp, zb0 + 0.48), (cxp, 0.10, zb0 + 0.48), (cxp, 0.10, zs + 0.004)],
           0.008, M, root, R=0.03)
    copper("cu_compressor_suction", [(cxp - cr - 0.002, cyp, zb0 + 0.20), (cxp - 0.15, cyp, zb0 + 0.20), (cxp - 0.15, cyp, zs + 0.004)],
           0.011, M, root, R=0.035)
    # electrical box (door off), mounted on two legs on the shelf, open towards -X
    ex0, ex1, ey0, ey1, ez0, ez1 = -xin + 0.004, -xin + 0.112, -0.085, 0.115, zs + 0.05, zs + 0.47
    rbox("ebox_back", (0.002, ey1 - ey0, ez1 - ez0), (ex1 - 0.001, (ey0 + ey1) / 2, (ez0 + ez1) / 2), M["coat"], root, bev=0.0008, seg=1)
    for nm, sz, lc in (("top", (ex1 - ex0, ey1 - ey0, 0.002), ((ex0 + ex1) / 2, (ey0 + ey1) / 2, ez1 - 0.001)),
                       ("bottom", (ex1 - ex0, ey1 - ey0, 0.002), ((ex0 + ex1) / 2, (ey0 + ey1) / 2, ez0 + 0.001)),
                       ("side_f", (ex1 - ex0, 0.002, ez1 - ez0), ((ex0 + ex1) / 2, ey0 + 0.001, (ez0 + ez1) / 2)),
                       ("side_b", (ex1 - ex0, 0.002, ez1 - ez0), ((ex0 + ex1) / 2, ey1 - 0.001, (ez0 + ez1) / 2))):
        rbox("ebox_" + nm, sz, lc, M["coat"], root, bev=0.0008, seg=1)
    for yy in (ey0 + 0.03, ey1 - 0.03):
        rbox("ebox_leg", (0.03, 0.03, ez0 - zs), (ex1 - 0.03, yy, (ez0 + zs) / 2), M["galv"], root, bev=0.0015)
    xp = ex1 - 0.004
    rbox("ebox_mounting_plate", (0.003, ey1 - ey0 - 0.02, ez1 - ez0 - 0.02), (xp, (ey0 + ey1) / 2, (ez0 + ez1) / 2), M["yellow"], root, bev=0.0008, seg=1)
    for zr in (ez1 - 0.10, ez1 - 0.23):
        rbox("ebox_din_rail", (0.008, ey1 - ey0 - 0.05, 0.035), (xp - 0.006, (ey0 + ey1) / 2, zr), M["galv"], root, bev=0.0006, seg=1)
    w = 0.018
    for k in range(6):   # MCBs on the upper rail
        y = ey0 + 0.035 + k * (w + 0.0005)
        rbox("ebox_mcb", (0.065, w, 0.085), (xp - 0.04, y + w / 2, ez1 - 0.10), M["white"], root, bev=0.0015, seg=2)
        rbox("ebox_mcb_toggle", (0.012, 0.009, 0.014), (xp - 0.078, y + w / 2, ez1 - 0.095), M["mcb_toggle"], root, bev=0.001, seg=1)
    for k in range(2):   # contactors on the lower rail
        y = ey0 + 0.045 + k * 0.06
        rbox("ebox_contactor", (0.075, 0.045, 0.08), (xp - 0.045, y, ez1 - 0.23), M["grey"], root, bev=0.003)
        rbox("ebox_contactor_face", (0.004, 0.03, 0.03), (xp - 0.084, y, ez1 - 0.225), M["black"], root, bev=0.001, seg=1)
    rbox("ebox_controller", (0.03, 0.07, 0.05), (xp - 0.02, ey1 - 0.05, ez1 - 0.23), M["black"], root, bev=0.003)
    for k in range(12):  # terminal strip
        y = ey0 + 0.03 + k * 0.0105
        rbox("ebox_terminal", (0.045, 0.0095, 0.045), (xp - 0.026, y, ez0 + 0.07), M["term_blue"] if k % 4 == 3 else M["grey"], root, bev=0.0008, seg=1)
    for zz in (ez0 + 0.025, ez0 + 0.13, ez1 - 0.03, ez1 - 0.165):
        rbox("ebox_trunking_h", (0.04, ey1 - ey0 - 0.03, 0.03), (xp - 0.022, (ey0 + ey1) / 2, zz), M["trunk"], root, bev=0.002)
    for k in range(3):
        cyl("ebox_cable_gland", 0.009, 0.016, (ex0 + 0.05, ey0 + 0.05 + k * 0.05, ez0 - 0.006), M["black"], root, verts=12, bev=0.002)
    port("PORT_power_1", (ex0 + 0.05, ey0 + 0.05, ez0 - 0.016), root, direction=(0, 0, -1))
    # capsules for the clearance check (component envelopes)
    caps = [("pump_hw~casing", (-0.25, yH, zC - 0.05), (-0.25, yH, zC + 0.215), 0.055),
            ("pump_chw~casing", (0.05, yCh, zC - 0.05), (0.05, yCh, zC + 0.215), 0.055),
            ("evaporator~shell", (-0.30, yHX, zE), (0.36, yHX, zE), rE),
            ("condenser~shell", (-0.30, yHX, zC), (0.36, yHX, zC), rC)]
    return caps

# ----------------------------------------------------------------------------------------------------------- unit
def build_unit(model, variant, x_at, M):
    p = MODELS[model]; W, D, H = p["W"], p["D"], p["H"]
    root = std.root(f"avitor__{model}tr_{variant}", loc=(x_at, 0, 0))
    root["model_TR"] = model; root["variant"] = variant; root["L_D_H_mm"] = f"{W*1000:.0f} x {D*1000:.0f} x {H*1000:.0f}"
    C = cabinet(root, M, W, D, H, variant, p["FX"], p["RG"])
    N = side_nozzles(root, M, C, H, variant == "open")
    # condensate drain under the base pan (back right)
    cyl("drain_nipple", 0.009, 0.03, (C["xo"] - 0.12, C["yo"] - 0.14, SKID_H + 0.0), M["black"], root, verts=16, bev=0.001)
    port("PORT_drain_1", (C["xo"] - 0.12, C["yo"] - 0.14, SKID_H - 0.015), root, direction=(0, 0, -1))
    # v4: weatherproof electrical junction box above the pipe nozzles, conduit into the side panel (deck renders)
    jx = C["xl"] - 0.045; jz = 0.80 * H
    rbox("ebox_body", (0.085, 0.16, 0.20), (jx, 0.02, jz), M["grey"], root, bev=0.006, seg=3)
    rbox("ebox_lid", (0.012, 0.165, 0.205), (jx - 0.047, 0.02, jz), M["grey"], root, bev=0.004, seg=3)
    for dy in (-0.07, 0.07):
        for dz in (-0.09, 0.09):
            cyl("ebox_screw", 0.005, 0.004, (jx - 0.054, 0.02 + dy, jz + dz), M["stain"], root, axis="X", verts=12, bev=0.0006)
    cpath = [Vector((jx, 0.05, jz - 0.10)), Vector((jx, 0.05, jz - 0.20)), Vector((C["xl"] + 0.002, 0.05, jz - 0.20))]
    sweep("ebox_conduit", fillet_path(cpath, 0.04), 0.011, M["dark"], root, nseg=12)
    cyl("ebox_gland", 0.016, 0.02, (jx, 0.05, jz - 0.105), M["black"], root, verts=16, bev=0.002)
    caps = []
    if variant == "open":
        caps = internals_5tr(root, M, C, N, H)
    return root, caps

def hide_others(keep, roots):
    hidden = []
    for r in roots:
        if r in keep: continue
        for o in std._descendants(r):
            if not o.hide_render: o.hide_render = True; hidden.append(o)
    return hidden

def main():
    std.reset(); M = mats()
    r5c, _ = build_unit(5, "closed", 0.0, M)
    r5o, caps = build_unit(5, "open", 1.8, M)
    r3c, _ = build_unit(3, "closed", -1.6, M)
    r8c, _ = build_unit(8, "closed", 3.8, M)
    roots = [r5c, r5o, r3c, r8c]
    print("Pipe clearance (5 TR open), closest pairs:")
    clearance_report(caps)
    for r in roots:
        lo, hi = std.bbox([r]); d = hi - lo
        body = (r["L_D_H_mm"])
        print(f"STATS {r.name}: bbox {d.x:.3f} x {d.y:.3f} x {d.z:.3f} m (deck {body}), tris {std.tri_count([r])}")
    do_proof = "--no-proof" not in sys.argv
    std.finish("avitor", roots, here=HERE, do_proof=False)
    if do_proof:
        res = 720; smp = 48
        for keep, fn, views in (([r5c], "proof.jpg", None), ([r5o], "proof_open.jpg", ((-38, 14), (-90, 6), (128, 16)))):
            hid = hide_others(keep, roots)
            kw = dict(res=res, samples=smp)
            if views: kw["views"] = views
            std.proof(os.path.join(HERE, fn), keep, **kw)
            for o in hid: o.hide_render = False

if __name__ == "__main__":
    main()
