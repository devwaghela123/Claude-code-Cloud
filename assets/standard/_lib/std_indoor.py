"""Indoor-unit helpers for the AVITOR Standard Kit (ceiling cassettes, wall split). Built on std.py, does not change it.

- mesh builders: rounded-rect prisms, lofted slabs, ring frames, aerofoil louvre blades, filleted pipe runs
- boolean cut (exact, applied), modifier bake, text/curve -> mesh (so the GLB keeps them)
- port empties (local -Z along the pipe direction, README convention)
- ceiling_proof: std.proof with the studio floor moved out of the way and an under-light, so a downward-facing
  panel can be shot from below (std's floor sits at the asset's lowest point and would block views from below)
- build_4way: parametric 4-way cassette (used by cassette_4way and cassette_compact)
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
import std

# ---------------------------------------------------------------- local materials (not in std LIB)
def mats():
    return dict(
        gloss=std.M("white_abs", rough=0.2, coat=0.25),                     # panel frame: a touch glossier
        filter=std._principled("ind_filter_mesh", std._srgb("#3B3F43"), rough=0.75, noise=0.12, bump=0.35),
        led_green=std._principled("ind_led_green", std._srgb("#46E08A"), rough=0.4, emis=std._srgb("#46E08A"),
                                  emis_s=4.0, noise=0.0),
        led_amber_off=std._principled("ind_led_amber_off", std._srgb("#3A2A12"), rough=0.25, coat=0.6, noise=0.0),
        smoked=std._principled("ind_smoked_window", std._srgb("#0B0C0E"), rough=0.06, coat=1.0, noise=0.0),
        sticker=std._principled("ind_sticker", std._srgb("#F4F4F0"), rough=0.55, noise=0.02),
    )

# ---------------------------------------------------------------- 2D outlines
def rrect_pts(w, d, r, seg=4, cx=0.0, cy=0.0):
    """Rounded rectangle, CCW, 4*(seg+1) points (constant count for lofting)."""
    hw, hd = w / 2, d / 2; r = max(1e-5, min(r, hw - 1e-5, hd - 1e-5)); pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ccx, ccy = sx * (hw - r), sy * (hd - r)
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + ccx + r * math.cos(a), cy + ccy + r * math.sin(a)))
    return pts

def octagon_pts(w, d, k, cx=0.0, cy=0.0):
    """Rectangle with 45-degree corner chamfers of leg k (cassette body plan), CCW."""
    hw, hd = w / 2, d / 2
    p = [(hw, -hd + k), (hw, hd - k), (hw - k, hd), (-hw + k, hd), (-hw, hd - k), (-hw, -hd + k), (-hw + k, -hd), (hw - k, -hd)]
    return [(cx + x, cy + y) for x, y in p]

# ---------------------------------------------------------------- bmesh builders
def bm_prism(bm, pts, z0, z1, cap_top=True, cap_bot=True):
    b = [bm.verts.new((x, y, z0)) for x, y in pts]; t = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((b[i], b[j], t[j], t[i]))
    if cap_bot: bm.faces.new(list(reversed(b)))
    if cap_top: bm.faces.new(t)
    return b + t

def bm_loft(bm, rings):
    """rings: [(pts2d, z), ...] same point count; closed with caps on first and last ring."""
    vs = [[bm.verts.new((x, y, z)) for x, y in pts] for pts, z in rings]; n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(vs[0]); bm.faces.new(list(reversed(vs[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

def bm_ring(bm, outer, inner, z0, z1):
    """Flat frame between two outlines with equal point counts (both CCW)."""
    n = len(outer)
    ob_ = [bm.verts.new((x, y, z0)) for x, y in outer]; ot = [bm.verts.new((x, y, z1)) for x, y in outer]
    ib = [bm.verts.new((x, y, z0)) for x, y in inner]; it = [bm.verts.new((x, y, z1)) for x, y in inner]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob_[i], ob_[j], ot[j], ot[i]))      # outer wall
        bm.faces.new((it[i], it[j], ib[j], ib[i]))        # inner wall
        bm.faces.new((ot[i], ot[j], it[j], it[i]))        # top
        bm.faces.new((ib[i], ib[j], ob_[j], ob_[i]))      # bottom
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

def bm_extrude_x(bm, sec_yz, x0, x1):
    """Closed (y, z) section swept along X from x0 to x1, capped."""
    a = [bm.verts.new((x0, y, z)) for y, z in sec_yz]; b = [bm.verts.new((x1, y, z)) for y, z in sec_yz]; n = len(sec_yz)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

def blade_section(chord, thick, camber, n=10):
    """Aerofoil-like louvre section in (y, z), convex downward, thinner at the edges."""
    top, bot = [], []
    for i in range(n + 1):
        t = i / n; y = (t - 0.5) * chord; zc = -camber * (1 - (2 * y / chord) ** 2)
        th = thick * (0.3 + 0.7 * math.sin(math.pi * t)) / 2
        top.append((y, zc + th)); bot.append((y, zc - th))
    return top + list(reversed(bot))[1:-1]

def mesh(name, build, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=None, seg=2, angle=35):
    bm = bmesh.new(); build(bm)
    ob = std._mesh_obj(name, bm, mat, parent); ob.location = loc; ob.rotation_euler = rot
    if bev: std.bevel(ob, bev, seg, angle)
    else:
        for p in ob.data.polygons: p.use_smooth = False
    return ob

# ---------------------------------------------------------------- modifiers / conversion
def bake(ob):
    """Apply all modifiers of ob in place (mesh objects)."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); old = ob.data
    ob.modifiers.clear(); ob.data = me; bpy.data.meshes.remove(old); me.name = ob.name
    return ob

def cut(ob, cutter, keep=False):
    """Exact boolean difference, applied immediately; cutter removed."""
    m = ob.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = cutter; m.solver = "EXACT"
    m.use_self = True
    cutter.hide_render = True; cutter.hide_viewport = True
    bake(ob)
    if not keep: bpy.data.objects.remove(cutter, do_unlink=True)
    return ob

def to_mesh_obj(ob, smooth_quads=False):
    """Text or curve object -> mesh object with the same name, parent, transform and materials (GLB-safe)."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    mats_ = list(ob.data.materials); name, parent, mw = ob.name, ob.parent, ob.matrix_world.copy()
    if not me.materials:
        for m_ in mats_: me.materials.append(m_)
    bpy.data.objects.remove(ob, do_unlink=True)
    new = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(new)
    new.parent = parent; new.matrix_world = mw
    for p in me.polygons: p.use_smooth = smooth_quads and len(p.vertices) == 4
    return new

def fillet(pts, rad, n=6):
    """Round the corners of a polyline (quadratic arcs), for pipe bends."""
    P = [Vector(p) for p in pts]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; d1 = (a - b).normalized(); d2 = (c - b).normalized(); ang = d1.angle(d2)
        if ang > math.pi - 1e-3: out.append(b); continue
        t = min(rad / math.tan(ang / 2), (a - b).length * 0.49, (c - b).length * 0.49); p1 = b + d1 * t; p2 = b + d2 * t
        for k in range(n + 1):
            u = k / n; out.append((1 - u) ** 2 * p1 + 2 * (1 - u) * u * b + u * u * p2)
    out.append(P[-1]); return [tuple(p) for p in out]

def pipe(name, pts, r, mat, parent, bend=0.0, res=16):
    """Round pipe along a polyline with optional bend radius; returned as a mesh."""
    if bend > 0: pts = fillet(pts, bend)
    ob = std.tube(name, pts, r, mat, parent, res=res)
    ob.data.bevel_resolution = max(2, res // 4)
    return to_mesh_obj(ob, smooth_quads=True)

def _text_parented(name, body, size, loc, mat, parent, rot):
    ob = std.text_plate(name, body, size, loc, mat, parent=None, rot=rot, extrude=0.0003)
    ob = to_mesh_obj(ob); ob.parent = parent
    return ob

# ---------------------------------------------------------------- ports
def port(name, loc, direction, parent):
    """Empty whose local -Z points along the pipe leaving the unit (README convention)."""
    e = bpy.data.objects.new(name, None); e.empty_display_type = "ARROWS"; e.empty_display_size = 0.04
    e.location = loc; e.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()
    return std._link(e, parent)

def group(name, parent):
    e = bpy.data.objects.new(name, None); e.empty_display_type = "PLAIN_AXES"; e.empty_display_size = 0.05
    return std._link(e, parent)

# ---------------------------------------------------------------- proof for downward-facing units
def ceiling_proof(out_jpg, roots, views, **kw):
    orig = std._studio

    def studio(lo, hi):
        objs = orig(lo, hi); sc = bpy.context.scene
        s = max((hi - lo).length, 0.3); cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2; cz = (lo.z + hi.z) / 2
        objs[0].hide_render = True             # no floor: it would block the cameras below the panel

        def area(name, loc, size_, energy, color):
            l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size = size_; l.size_y = size_ * 0.6
            l.energy = energy; l.color = color; o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
            o.location = loc; d = Vector((cx, cy, cz)) - Vector(loc)
            o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
        area("_key_under", (cx - 1.5 * s, cy - 1.9 * s, lo.z - 1.7 * s), 1.6 * s, 240 * s * s, (1, 0.97, 0.93))
        area("_fill_under", (cx + 2.0 * s, cy - 0.6 * s, lo.z - 0.8 * s), 2.0 * s, 70 * s * s, (0.93, 0.96, 1))
        area("_rim_under", (cx + 0.6 * s, cy + 2.2 * s, lo.z - 1.2 * s), 1.0 * s, 120 * s * s, (1, 1, 1))
        return objs
    std._studio = studio
    try:
        std.proof(out_jpg, roots, views=views, **kw)
    finally:
        std._studio = orig

# ---------------------------------------------------------------- parametric 4-way cassette
SIDES = ((1, 0), (0, 1), (-1, 0), (0, -1))   # outward normal of each outlet

def _yaw(n):
    """Rotation about Z taking local +Y to the outward normal n."""
    return {(0, 1): 0.0, (1, 0): -math.pi / 2, (0, -1): math.pi, (-1, 0): math.pi / 2}[n]

def panel_slab(name, w, d, h, r0, mat, parent, cutters):
    """Decoration panel: top flange flush at z=0, softly rounded taper down to the face at z=-h, holes cut."""
    k = h / 0.05
    prof = [(0, 0.0), (0, -0.010), (0.0015, -0.019), (0.0050, -0.029), (0.0100, -0.038), (0.0160, -0.045),
            (0.0220, -0.0490), (0.0260, -0.0500)]
    rings = [(rrect_pts(w - 2 * i * k, d - 2 * i * k, max(0.003, r0 - i * k), seg=6), z * k) for i, z in prof]
    ob = mesh(name, lambda bm: bm_loft(bm, rings), mat, parent)
    cm = mesh(name + "_cutter", cutters, mat, None)
    cut(ob, cm)
    std.bevel(ob, 0.0012, 2, 30)
    return ob

def slot_liner(name, w, d, h, mat, parent, cx, cy, r=0.005):
    """Dark open-bottomed well lining an outlet slot: walls + roof, from just inside the face up to z=0."""
    pts = rrect_pts(w, d, r, 3, cx, cy)
    def b(bm):
        bm_prism(bm, pts, -h + 0.0015, 0.0015, cap_top=True, cap_bot=False)
        bmesh.ops.reverse_faces(bm, faces=bm.faces)   # normals point into the well
    return mesh(name, b, mat, parent)

def display_corner(parent, cx, cy, z_face, yaw, M):
    """Corner display: smoked window with run / timer / filter lamps and an IR receiver lens."""
    g = group("display", parent); g.location = (cx, cy, z_face); g.rotation_euler = (0, 0, yaw)
    mesh("display_window", lambda bm: bm_prism(bm, rrect_pts(0.050, 0.016, 0.004, 4), -0.0008, 0.0003),
         M["smoked"], g, bev=0.0004, seg=2)
    for i, (mat, xx) in enumerate(((M["led_green"], -0.014), (M["led_amber_off"], -0.004), (M["led_amber_off"], 0.006))):
        std.cyl(f"lamp_{i}", 0.0018, 0.0006, (xx, 0, -0.0009), mat, g, verts=16, bev=0)
    std.cyl("ir_receiver", 0.0042, 0.0008, (0.018, 0, -0.0010), std.M("screen_off"), g, verts=20, bev=0)
    return g

def build_4way(root, P):
    """P: dict of dimensions (metres). Panel top at z=0, face at z=-panel_h; body above z=0."""
    m = std.M; M = mats(); W, G = m("white_abs"), M["gloss"]; BLK = m("black_plastic")
    pw, ph = P["panel"], P["panel_h"]; half = pw / 2
    g, si, sw, sh = P["grille"] / 2, P["slot_in"], P["slot_w"], P["slot_half"]
    c = sh + P["corner_gap"]
    face = -ph

    # --- decoration panel with outlet slots, grille opening and corner-cover seams
    def cutters(bm):
        for nx, ny in SIDES:
            mid = si + sw / 2
            if nx: pts = rrect_pts(sw, 2 * sh, 0.006, 3, nx * mid, 0)
            else: pts = rrect_pts(2 * sh, sw, 0.006, 3, 0, ny * mid)
            bm_prism(bm, pts, face - 0.02, 0.01)
        bm_prism(bm, rrect_pts(2 * g + 0.004, 2 * g + 0.004, 0.008, 4), face - 0.02, 0.01)
        e = half + 0.02; t = 0.0016
        for sx in (1, -1):
            for sy in (1, -1):
                bm_prism(bm, rrect_pts(t, e - c, 0.0, 1, sx * c, sy * (c + e) / 2), face - 0.02, -0.004)
                bm_prism(bm, rrect_pts(e - c, t, 0.0, 1, sx * (c + e) / 2, sy * c), face - 0.02, -0.004)
    panel_slab("panel", pw, pw, ph, P.get("panel_r", 0.03), G, root, cutters)

    # --- outlet wells and motorised louvres (open ~30 deg, outer edge down: air thrown out along the ceiling)
    ang = math.radians(P.get("louvre_deg", 30))
    for nx, ny in SIDES:
        mid = si + sw / 2; tag = {(1, 0): "px", (0, 1): "py", (-1, 0): "nx", (0, -1): "ny"}[(nx, ny)]
        if nx: slot_liner(f"outlet_well_{tag}", sw - 0.0012, 2 * sh - 0.0012, ph, BLK, root, nx * mid, 0)
        else: slot_liner(f"outlet_well_{tag}", 2 * sh - 0.0012, sw - 0.0012, ph, BLK, root, 0, ny * mid)
        sec = blade_section(sw - 0.014, 0.0045, 0.003)
        mesh(f"louvre_{tag}", lambda bm: bm_extrude_x(bm, sec, -sh + 0.004, sh - 0.004), W, root,
             loc=(nx * mid, ny * mid, face + 0.007), rot=(-ang, 0, _yaw((nx, ny))), bev=0.0006, seg=2)
        # louvre pivot pins at both ends (dark), read in close-ups
        for e in (-1, 1):
            t = Vector((-ny, nx, 0)) * e * (sh - 0.002); p = Vector((nx * mid, ny * mid, face + 0.007)) + t
            std.cyl(f"louvre_pin_{tag}_{'a' if e < 0 else 'b'}", 0.003, 0.004, tuple(p), m("grey_plastic"), root,
                    rot=(math.pi / 2, 0, _yaw((nx, ny)) + math.pi / 2), verts=12, bev=0)

    # --- return grille: frame + fine bars, filter behind, set 1.5 mm into the panel (shadow gap all round)
    gz0 = face + 0.0015; fr = P.get("grille_frame", 0.022)
    outer = rrect_pts(2 * g, 2 * g, 0.007, 4); inner = rrect_pts(2 * g - 2 * fr, 2 * g - 2 * fr, 0.003, 4)
    mesh("grille_frame", lambda bm: bm_ring(bm, outer, inner, gz0, gz0 + 0.012), W, root, bev=0.0008, seg=2)
    L = 2 * g - 2 * fr; pitch = P.get("bar_pitch", 0.0115); n = int(L / pitch); y0 = -(n - 1) * pitch / 2
    if (L - (n - 1) * pitch) / 2 < 0.004: n -= 1; y0 = -(n - 1) * pitch / 2
    bar = std.rbox("grille_bars", (L + 0.004, 0.0048, 0.009), (0, y0, gz0 + 0.0045 + 0.0004), W, root, bev=0.0012, seg=2)
    std.array_grid(bar, ny=n, dy=pitch)
    std.rbox("filter", (L + 0.006, L + 0.006, 0.002), (0, 0, gz0 + 0.022), M["filter"], root, bev=0)
    std.rbox("grille_plenum", (2 * g + 0.004, 2 * g + 0.004, 0.002), (0, 0, -0.001), BLK, root, bev=0)
    # grille latches (two push-latches on the outlet side of the frame)
    for sx in (-1, 1):
        std.rbox(f"grille_latch_{'a' if sx < 0 else 'b'}", (0.030, 0.007, 0.0012), (sx * g * 0.45, -g + fr / 2, gz0 - 0.0004),
                 m("grey_plastic"), root, bev=0.0004, seg=2)

    # --- corner display (front-left corner, faces the room)
    dc = -(c + half - 0.026 * ph / 0.05) / 2
    display_corner(root, dc, dc, face, math.radians(-45), M)

    # --- body above the ceiling (galvanised casing, chamfered corners for the hangers)
    hb = P["body"] / 2; bh = P["body_h"]; k = P["body_chamfer"]; GALV = m("galvanized")
    mesh("body", lambda bm: bm_prism(bm, octagon_pts(2 * hb, 2 * hb, k), 0.002, bh), GALV, root, bev=0.004, seg=2)
    mesh("body_top_panel", lambda bm: bm_prism(bm, octagon_pts(2 * hb - 0.12, 2 * hb - 0.12, k * 0.6), bh, bh + 0.004),
         GALV, root, bev=0.002, seg=2)
    # electrical box on the -Y side, cable gland
    eb = std.rbox("electrical_box", (0.20, 0.055, 0.13), (-hb * 0.35, -hb - 0.0275, bh * 0.55), GALV, root, bev=0.003)
    std.cyl("cable_gland", 0.009, 0.02, (-hb * 0.35 - 0.11, -hb - 0.03, bh * 0.5), BLK, root, rot=(0, math.pi / 2, 0), verts=16)
    std.rbox("rating_label", (0.09, 0.0008, 0.06), (hb * 0.3, -hb - 0.0004, bh * 0.6), M["sticker"], root, bev=0)

    # --- chilled-water connections and condensate drain (pump-lifted) on the +X side
    BR = m("brass"); xs = hb
    for kind, (yy, zz), lab in (("chw_supply", P["conn_supply"], "CHW IN"), ("chw_return", P["conn_return"], "CHW OUT")):
        std.cyl(f"{kind}_grommet", 0.024, 0.006, (xs + 0.003, yy, zz), m("rubber"), root, rot=(0, math.pi / 2, 0), verts=24)
        std.cyl(f"{kind}_hex", 0.0185, 0.02, (xs + 0.016, yy, zz), BR, root, rot=(0, math.pi / 2, 0), verts=6, bev=0.0015)
        std.cyl(f"{kind}_thread", 0.0132, 0.028, (xs + 0.040, yy, zz), BR, root, rot=(0, math.pi / 2, 0), verts=24)
        port(f"PORT_{kind}_1", (xs + 0.054, yy, zz), (1, 0, 0), root)
        std.rbox(f"{kind}_tag", (0.0008, 0.058, 0.016), (xs + 0.0004, yy, zz + 0.04), M["sticker"], root, bev=0)
        _text_parented(f"{kind}_tag_text", lab, 0.0095, (xs + 0.0010, yy, zz + 0.04), BLK, root, (math.pi / 2, 0, math.pi / 2))
    yy, zz = P["conn_drain"]
    std.cyl("drain_socket", 0.013, 0.05, (xs + 0.025, yy, zz), m("upvc_white"), root, rot=(0, math.pi / 2, 0), verts=24)
    std.cyl("drain_socket_collar", 0.016, 0.008, (xs + 0.004, yy, zz), m("upvc_white"), root, rot=(0, math.pi / 2, 0), verts=24)
    port("PORT_drain_1", (xs + 0.05, yy, zz), (1, 0, 0), root)
    std.rbox("drain_tag", (0.0008, 0.050, 0.016), (xs + 0.0004, yy, zz + 0.036), M["sticker"], root, bev=0)
    _text_parented("drain_tag_text", "DRAIN", 0.0095, (xs + 0.0010, yy, zz + 0.036), BLK, root, (math.pi / 2, 0, math.pi / 2))
    std.cyl("air_vent", 0.006, 0.016, (xs - 0.03, P["conn_return"][0], bh + 0.008), BR, root, verts=6)

    # --- hanger brackets at the four chamfered corners, M10 rods (cut at rod_up above the body)
    rz = bh * 0.72; rod_top = bh + P.get("rod_up", 0.20); STEEL = m("steel_brushed")
    d0 = hb - k / 2  # chamfer face centre on the diagonal
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        yaw = math.atan2(sy, sx) - math.pi / 2; u = Vector((sx, sy, 0)).normalized()
        base = Vector((sx * d0, sy * d0, 0)) * 1.0
        ctr_plate = base + u * 0.002
        pw_ = min(0.075, k * 1.3)
        std.rbox(f"hanger_{i}_plate", (pw_, 0.003, 0.06), (ctr_plate.x, ctr_plate.y, rz - 0.01), STEEL, root,
                 rot=(0, 0, yaw), bev=0.0008, seg=2)
        tab = base + u * 0.032
        std.rbox(f"hanger_{i}_tab", (pw_, 0.058, 0.003), (tab.x, tab.y, rz + 0.0185), STEEL, root, rot=(0, 0, yaw), bev=0.0008, seg=2)
        rod = base + u * 0.040
        std.cyl(f"hanger_{i}_rod", 0.005, rod_top - (rz - 0.03), (rod.x, rod.y, (rod_top + rz - 0.03) / 2), STEEL, root, verts=12, bev=0)
        for j, zn in enumerate((rz + 0.0185 + 0.0085, rz + 0.0185 - 0.0085)):
            std.cyl(f"hanger_{i}_nut_{j}", 0.0085, 0.008, (rod.x, rod.y, zn), STEEL, root, verts=6, bev=0.0008)
        for j, zn in enumerate((rz + 0.0185 + 0.0025, rz + 0.0185 - 0.0025)):
            std.cyl(f"hanger_{i}_washer_{j}", 0.011, 0.0015, (rod.x, rod.y, zn), STEEL, root, verts=20, bev=0)

    # --- internals for x-ray / cutaway shots (inside the opaque casing; toggle the "internals" empty)
    it = group("internals", root); ci = P["coil_half"]; ct = 0.035; chh = bh * 0.62; cz = 0.05 + chh / 2
    for nx, ny in SIDES:
        sz = (ct, 2 * ci, chh) if nx else (2 * ci, ct, chh)
        std.rbox(f"coil_{nx}_{ny}", sz, (nx * (ci - ct / 2), ny * (ci - ct / 2), cz), m("aluminium_fin"), it, bev=0.002)
    for j, (cy_, cz_) in enumerate((P["conn_supply"], P["conn_return"])):
        std.cyl(f"coil_header_{j}", 0.011, chh * 0.9, (ci - 0.06 + j * 0.03, ci - 0.03, cz), m("copper"), it, verts=16)
        pipe(f"coil_header_link_{j}", [(ci - 0.06 + j * 0.03, ci - 0.03, cz_), (ci - 0.06 + j * 0.03, cy_, cz_), (hb, cy_, cz_)],
             0.0095, m("copper"), it, bend=0.03)
    octo = octagon_pts(2 * hb - 0.02, 2 * hb - 0.02, k); octo = octo[1:] + octo[:1]   # align with rrect point order
    mesh("drain_pan", lambda bm: bm_ring(bm, octo, rrect_pts(2 * g, 2 * g, 0.03, 1),
                                          0.006, 0.05), m("upvc_grey"), it, bev=0.002)
    std.rbox("drain_pump", (0.07, 0.05, 0.08), (hb - 0.07, yy - 0.06, 0.09), m("grey_plastic"), it, bev=0.003)
    fr_ = P["fan_r"]; fz = 0.06 + bh * 0.22
    std.cyl("fan_hub_plate", fr_, 0.006, (0, 0, fz + bh * 0.24), m("fan_blade"), it, verts=48)
    mesh("fan_shroud", lambda bm: bm_ring(bm, rrect_pts(2 * fr_, 2 * fr_, fr_, 8), rrect_pts(1.3 * fr_, 1.3 * fr_, 0.65 * fr_, 8),
                                          fz, fz + 0.008), m("fan_blade"), it, bev=0.001)
    nb = 9
    for b in range(nb):
        a = 2 * math.pi * b / nb; rr = fr_ * 0.82
        std.rbox(f"fan_blade_{b}", (0.004, fr_ * 0.36, bh * 0.24), (rr * math.cos(a), rr * math.sin(a), fz + bh * 0.12),
                 m("fan_blade"), it, rot=(0, 0, a - math.pi / 2 + 0.6), bev=0.001)
    std.cyl("fan_motor", fr_ * 0.38, bh * 0.2, (0, 0, fz + bh * 0.36), m("grey_plastic"), it, verts=32)
    mesh("bellmouth", lambda bm: bm_ring(bm, rrect_pts(2 * fr_ * 1.05, 2 * fr_ * 1.05, fr_ * 1.05, 8),
                                         rrect_pts(1.5 * fr_, 1.5 * fr_, 0.75 * fr_, 8), 0.004, 0.03), BLK, it, bev=0.002)
    return root
