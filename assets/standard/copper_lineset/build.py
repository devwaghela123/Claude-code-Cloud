"""Refrigerant line set (regular way): gas + liquid copper pair, each in black closed-cell insulation, spiral-taped
together with white PVC tape. Modules (separate roots, each at the origin):

  STD_copper_lineset__straight      1.000 m run along +X (x = 0 .. 1)
  STD_copper_lineset__bend90        90-degree bend, centre-line radius 200 mm, +X turning up to +Z
  STD_copper_lineset__wall_sleeve   pair through a 63 mm uPVC sleeve in a 230 mm wall (wall plane = YZ at x = 0),
                                    putty seal and wall collars both faces
  STD_copper_lineset__end_flare     insulated run ending in bare copper with 1/2" and 1/4" flare nuts (staggered)
  STD_copper_lineset__brazed_joint  insulation cut back over a brazed coupling (gas) and a staggered joint (liquid)

Default size: 1.5 TR split (gas 1/2" = 12.7 mm, liquid 1/4" = 6.35 mm, 9 mm wall insulation); see SIZE to change.
Pair layout: gas at y = +, liquid at y = - (side by side, horizontal); pair axis at y = 0, z = 0.
Empties: JOINT_a / JOINT_b (chain points, local -Z = run direction out of the module); END_gas / END_liquid at
the flare-nut faces (local -Z = the way the line continues into the unit valve).
Run: cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/copper_lineset/build.py
"""
import math, os, sys, subprocess
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

std.reset()
M = std.M; P = std._principled; S = std._srgb

SIZE = dict(gas_od=0.0127, liq_od=0.00635, ins=0.009)      # metres
R_GAS, R_LIQ = SIZE["gas_od"] / 2, SIZE["liq_od"] / 2
RI_GAS, RI_LIQ = R_GAS + SIZE["ins"], R_LIQ + SIZE["ins"]
Y_GAS, Y_LIQ = RI_GAS - 0.0004, -(RI_LIQ - 0.0004)          # insulation pressed together slightly by the tape
TAPE_W, TAPE_PITCH, TAPE_T = 0.048, 0.085, 0.0004

COPPER = M("copper")
COPPER_HEAT = P("reg_copper_heat", S("#7A4632"), rough=0.45, metal=1.0, noise=0.15)
BRAZE = P("reg_braze_fillet", S("#D9C9A0"), rough=0.33, metal=1.0, noise=0.08)
FLUX = P("reg_flux_residue", S("#E8E2CF"), rough=0.7, noise=0.1)
INS = M("insulation_black")
TAPE = P("reg_pvc_tape", S("#1C1D1F"), rough=0.32, coat=0.25, noise=0.03)  # plain black vinyl tape (no white zebra stripes)
BRASS = M("brass")
SLEEVE = M("upvc_grey")
PUTTY = P("reg_sealing_putty", S("#8C8F8A"), rough=0.75, noise=0.1, bump=0.3)
COLLAR = M("white_abs")

IDENT = lambda v: Vector(v)


def bend_map(Rb):
    """Straight-along-X → 90° bend in the XZ plane turning up (+Z), centre-line radius Rb."""
    def f(v):
        x, y, z = v; th = x / Rb; r = Rb - z
        return Vector((math.sin(th) * r, y, Rb - math.cos(th) * r))
    return f


def tube(name, x0, x1, y, z, r, mat, parent, f=IDENT, r_in=None, nseg=24, step=0.04, caps=True):
    """Round tube along X from x0 to x1 at (y, z), mapped through f. With r_in: thick-walled (annular caps)."""
    n = max(1, int(math.ceil((x1 - x0) / step))); bm = bmesh.new()
    def ring(rr, x):
        return [bm.verts.new(f((x, y + rr * math.cos(2 * math.pi * k / nseg), z + rr * math.sin(2 * math.pi * k / nseg))))
                for k in range(nseg)]
    outer = [ring(r, x0 + (x1 - x0) * i / n) for i in range(n + 1)]
    for i in range(n):
        for k in range(nseg):
            k2 = (k + 1) % nseg; bm.faces.new((outer[i][k], outer[i][k2], outer[i + 1][k2], outer[i + 1][k]))
    if caps:
        if r_in is None:
            bm.faces.new(list(reversed(outer[0]))); bm.faces.new(outer[-1])
        else:
            for ring_o, x, rev in ((outer[0], x0, True), (outer[-1], x1, False)):
                ri = ring(r_in, x)
                for k in range(nseg):
                    k2 = (k + 1) % nseg
                    q = (ring_o[k], ring_o[k2], ri[k2], ri[k])
                    bm.faces.new(q if not rev else tuple(reversed(q)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    return ob


def _hull_profile(n=56, grow=0.0):
    """Outline (y, z) around both insulated lines (convex hull of the two circles), resampled to n points."""
    pts = []
    for (cy, rr) in ((Y_GAS, RI_GAS + grow), (Y_LIQ, RI_LIQ + grow)):
        for k in range(180):
            a = 2 * math.pi * k / 180; pts.append((cy + rr * math.cos(a), rr * math.sin(a)))
    pts.sort()
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    hull = lo[:-1] + up[:-1]
    seg = [math.dist(hull[i], hull[(i + 1) % len(hull)]) for i in range(len(hull))]; per = sum(seg)
    out, acc, i = [], 0.0, 0
    for k in range(n):
        t = per * k / n
        while acc + seg[i] < t: acc += seg[i]; i += 1
        u = (t - acc) / seg[i]; a, b = hull[i], hull[(i + 1) % len(hull)]
        out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    return out, per


def tape_spiral(name, x0, x1, parent, f=IDENT, pitch=TAPE_PITCH, width=TAPE_W, phase=0.0):
    """Helical PVC tape band around the pair, clipped to [x0, x1]."""
    prof, per = _hull_profile(56, grow=0.0006); n = len(prof); bm = bmesh.new()
    total = int(((x1 - x0) + width + pitch) / pitch * n) + 1
    prev = None
    for k in range(total):
        y, z = prof[k % n]; x = x0 - width - pitch + phase + pitch * k / n
        a, b = max(x0, min(x1, x)), max(x0, min(x1, x + width))
        cur = (bm.verts.new(f((a, y, z))), bm.verts.new(f((b, y, z))))
        if prev and (b - a > 1e-5 or prev[1].co != prev[0].co):
            bm.faces.new((prev[0], cur[0], cur[1], prev[1]))
        prev = cur
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); me.materials.append(TAPE)
    bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = TAPE_T; so.offset = 1
    return ob


def tape_band(name, x, parent, width=0.03, f=IDENT):
    """A few tight turns of tape: a closed band sealing an insulation end."""
    prof, _ = _hull_profile(56, grow=0.0007); bm = bmesh.new()
    a = [bm.verts.new(f((x - width / 2, y, z))) for y, z in prof]; b = [bm.verts.new(f((x + width / 2, y, z))) for y, z in prof]
    for k in range(len(prof)):
        k2 = (k + 1) % len(prof); bm.faces.new((a[k], a[k2], b[k2], b[k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); me.materials.append(TAPE)
    bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    so = ob.modifiers.new("t", "SOLIDIFY"); so.thickness = 0.0008; so.offset = 1
    return ob


def empty(name, loc, out_dir, parent):
    e = bpy.data.objects.new(name, None); e.empty_display_type = "SINGLE_ARROW"; e.empty_display_size = 0.06
    bpy.context.scene.collection.objects.link(e); e.parent = parent; e.location = loc
    e.rotation_euler = (-Vector(out_dir)).to_track_quat("Z", "Y").to_euler()
    return e


def insulated_pair(tag, x0, x1, parent, f=IDENT, step=0.04, tape=False, phase=0.0, copper_ext=(0.0, 0.0)):
    """Both lines: copper inside black insulation (annular end faces). Pure plain black nitrile foam."""
    for kind, y, r, ri in (("gas", Y_GAS, R_GAS, RI_GAS), ("liquid", Y_LIQ, R_LIQ, RI_LIQ)):
        tube(f"{tag}_insulation_{kind}", x0, x1, y, 0, ri, INS, parent, f, r_in=r, nseg=28, step=step)
        tube(f"{tag}_copper_{kind}", x0 - copper_ext[0], x1 + copper_ext[1], y, 0, r, COPPER, parent, f, nseg=16, step=step,
             r_in=r - 0.0008)
    if tape:
        tape_spiral(f"{tag}_tape", x0, x1, parent, f, phase=phase)


def hexnut(name, r_corner, length, x, y, mat, parent, bore):
    """Hex flare nut along X with a chamfered front and a bore showing the flared copper."""
    ob = std.cyl(name, r_corner, length, (x, y, 0), mat, parent, rot=(0, math.pi / 2, 0), verts=6, bev=0.0012, seg=2)
    return ob


# ---------------------------------------------------------------- modules
roots = []

# 1) straight 1 m
r = std.root("copper_lineset__straight"); roots.append(r)
insulated_pair("straight", 0.0, 1.0, r, step=0.05)
empty("JOINT_a", (0, 0, 0), (-1, 0, 0), r); empty("JOINT_b", (1.0, 0, 0), (1, 0, 0), r)

# 2) 90-degree bend (pair axis radius 200 mm)
Rb = 0.20
r = std.root("copper_lineset__bend90"); roots.append(r)
insulated_pair("bend90", 0.0, Rb * math.pi / 2, r, f=bend_map(Rb), step=0.012, phase=0.03)
empty("JOINT_a", (0, 0, 0), (-1, 0, 0), r); empty("JOINT_b", (Rb, 0, Rb), (0, 0, 1), r)

# 3) wall sleeve (wall plane YZ at x = 0, 230 mm brick wall + plaster; the pair runs along X)
r = std.root("copper_lineset__wall_sleeve"); roots.append(r)
WALL = 0.23; SR = 0.0315; ST = 0.0024
insulated_pair("sleeve", -0.35, 0.35, r, step=0.05, phase=0.01)
zc = 0.0  # pair rests on the bottom of the sleeve: sleeve centre above the pair axis
sl_z = -(RI_GAS - (SR - ST)) + 0.0005
tube("sleeve_pipe", -WALL / 2 - 0.006, WALL / 2 + 0.006, 0.0, sl_z, SR, SLEEVE, r, r_in=SR - ST, nseg=40, step=0.3)
for sx in (-1, 1):
    # wall collar (escutcheon) flush on each wall face
    tube(f"collar_{'in' if sx > 0 else 'out'}", sx * WALL / 2 - (0.004 if sx > 0 else 0), sx * WALL / 2 + (0 if sx > 0 else 0.004),
         0.0, sl_z, 0.052, COLLAR, r, r_in=SR + 0.001, nseg=48, step=0.1)
    # putty seal filling the sleeve mouth around the pair (bulging slightly out)
    tube(f"putty_{'in' if sx > 0 else 'out'}", sx * (WALL / 2 + 0.006) - (0.018 if sx > 0 else 0), sx * (WALL / 2 + 0.006) + (0 if sx > 0 else 0.018),
         0.0, sl_z, SR - ST - 0.0003, PUTTY, r, nseg=40, step=0.1)
    tube(f"putty_bead_{'in' if sx > 0 else 'out'}", sx * (WALL / 2 + 0.006), sx * (WALL / 2 + 0.006) + sx * 0.006, 0.0, sl_z,
         SR - 0.004, PUTTY, r, nseg=40, step=0.1)
empty("JOINT_a", (-0.35, 0, 0), (-1, 0, 0), r); empty("JOINT_b", (0.35, 0, 0), (1, 0, 0), r)
empty("WALL_centre", (0, 0, 0), (1, 0, 0), r)

# 4) end with flare nuts: insulation stops, sealed with tape; bare copper, staggered flare nuts
r = std.root("copper_lineset__end_flare"); roots.append(r)
XE = 0.30
insulated_pair("end", 0.0, XE, r, step=0.05, phase=0.02)
tape_band("end_tape_seal", XE - 0.016, r, width=0.03)
for kind, y, rc, xn, nut_r, nut_l in (("gas", Y_GAS, R_GAS, XE + 0.065, 0.0139, 0.021), ("liquid", Y_LIQ, R_LIQ, XE + 0.085, 0.0098, 0.017)):
    tube(f"end_copper_bare_{kind}", XE, xn, y, 0, rc, COPPER, r, nseg=20, step=0.2, r_in=rc - 0.0008)
    hexnut(f"flare_nut_{kind}", nut_r, nut_l, xn + nut_l / 2 - 0.004, y, BRASS, r, rc)
    # flared copper lip showing in the nut mouth + the nut's thread bore
    tube(f"flare_lip_{kind}", xn + nut_l - 0.0045, xn + nut_l - 0.0035, y, 0, rc + 0.0032, COPPER, r, nseg=24, step=0.1, r_in=rc - 0.0008)
    tube(f"flare_bore_{kind}", xn + nut_l - 0.0035, xn + nut_l - 0.0033, y, 0, nut_r * 0.8, M("black_plastic"), r, nseg=24, step=0.1,
         r_in=rc + 0.0032)
    empty(f"END_{kind}", (xn + nut_l - 0.004, y, 0), (1, 0, 0), r)
empty("JOINT_a", (0, 0, 0), (-1, 0, 0), r)

# 5) brazed joint: insulation cut back; gas coupling + liquid joint staggered; braze fillets, heat tint, flux
r = std.root("copper_lineset__brazed_joint"); roots.append(r)
LJ = 0.60
for kind, y, rc, xj, cut in (("gas", Y_GAS, R_GAS, 0.30, 0.10), ("liquid", Y_LIQ, R_LIQ, 0.27, 0.085)):
    ri = RI_GAS if kind == "gas" else RI_LIQ
    for a, b in ((0.0, xj - cut), (xj + cut, LJ)):
        tube(f"joint_insulation_{kind}", a, b, y, 0, ri, INS, r, r_in=rc, nseg=28, step=0.05)
        # tape band sealing each cut-back end
    tube(f"joint_copper_{kind}", 0.0, LJ, y, 0, rc, COPPER, r, nseg=20, step=0.05, r_in=rc - 0.0008)
    # heat tint either side of the joint
    tube(f"joint_heat_{kind}", xj - 0.045, xj + 0.045, y, 0, rc + 0.00008, COPPER_HEAT, r, nseg=20, step=0.02, caps=False)
    if kind == "gas":  # socket coupling (two brazed ends)
        tube("joint_coupling_gas", xj - 0.022, xj + 0.022, y, 0, rc + 0.0012, COPPER_HEAT, r, nseg=24, step=0.011, r_in=rc)
        for xe in (xj - 0.022, xj + 0.022):
            std.torus("braze_fillet_gas", rc + 0.0012, 0.0011, (xe, y, 0), BRAZE, r, rot=(0, math.pi / 2, 0), major=24, minor=6)
    else:              # swaged joint: expanded socket on one tube, one fillet
        tube("joint_swage_liquid", xj - 0.012, xj + 0.006, y, 0, rc + 0.0008, COPPER_HEAT, r, nseg=20, step=0.006, r_in=rc)
        std.torus("braze_fillet_liquid", rc + 0.0008, 0.0009, (xj - 0.012, y, 0), BRAZE, r, rot=(0, math.pi / 2, 0), major=20, minor=6)
    std.torus(f"flux_residue_{kind}", rc + 0.0006, 0.0006, (xj + 0.03, y, 0), FLUX, r, rot=(0, math.pi / 2, 0), major=20, minor=4)
# tape on the insulated parts (stops where the insulation was cut back)
tape_spiral("joint_tape_a", 0.0, 0.30 - 0.10 - 0.035, r, phase=0.0)
tape_spiral("joint_tape_b", 0.30 + 0.10 + 0.035, LJ, r, phase=0.04)
tape_band("joint_tape_seal_a", 0.30 - 0.10 - 0.022, r, width=0.026)
tape_band("joint_tape_seal_b", 0.30 + 0.10 + 0.022, r, width=0.026)
empty("JOINT_a", (0, 0, 0), (-1, 0, 0), r); empty("JOINT_b", (LJ, 0, 0), (1, 0, 0), r)

# ---------------------------------------------------------------- stats, export, proofs
stats = {}
for rt in roots:
    lo, hi = std.bbox([rt]); d = hi - lo; stats[rt.name] = (round(d.x, 4), round(d.y, 4), round(d.z, 4), std.tri_count([rt]))
    print("MODULE", rt.name, stats[rt.name])
res = std.finish("copper_lineset", roots, HERE, do_proof=False)
def render_3module_proof(out_jpg, modules_with_angles, res=720, samples=48):
    """Render a clean 3:1 aspect ratio proof (2160x720) with one tile per module."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.render.resolution_x = res; sc.render.resolution_y = res
    try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass

    tiles = []
    base = os.path.splitext(out_jpg)[0]
    for i, (rt, (az, el), extra_dist) in enumerate(modules_with_angles):
        hide = [o for o in sc.objects if o not in std._descendants(rt)]
        for o in hide: o.hide_render = True
        lo, hi = std.bbox([rt])
        temp = std._studio(lo, hi)
        cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
        sc.collection.objects.link(cam); sc.camera = cam
        cam.data.lens = 70
        temp += [cam] + [o for o in sc.objects if o.name.startswith(("_key", "_fill", "_rim"))]

        ctr = (lo + hi) / 2; rad = (hi - lo).length / 2
        dist = rad / math.tan(math.atan(18 / 70)) * 1.15 * extra_dist
        a, e = math.radians(az), math.radians(el)
        cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()

        tile_p = f"{base}_t{i}.png"
        sc.render.filepath = tile_p
        bpy.ops.render.render(write_still=True)
        tiles.append(tile_p)

        for o in temp:
            if o and o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
        for o in hide: o.hide_render = False

    import shutil, subprocess
    ffmpeg_bin = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    ins = sum([["-i", t] for t in tiles], [])
    subprocess.run([ffmpeg_bin, "-v", "error", "-y", *ins, "-filter_complex", f"hstack=inputs={len(tiles)}", "-q:v", "3", out_jpg])
    for t in tiles:
        if os.path.exists(t): os.remove(t)

if "--noproof" not in sys.argv:
    key_modules = [
        (roots[0], (-35, 18), 0.95),  # straight 1m
        (roots[1], (-35, 26), 0.95),  # bend90
        (roots[4], (-20, 14), 0.95),  # brazed_joint
    ]
    render_3module_proof(os.path.join(HERE, "proof.jpg"), key_modules, res=720, samples=48)
print("DONE", res, stats)
