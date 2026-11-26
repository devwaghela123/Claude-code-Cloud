"""VRF outdoor unit, top discharge (regular way, unbranded). Variants: single fan (930 W) and twin fan (1,240 W).

Real size class (SPEC.md): 930 / 1,240 W x 765 D x 1,690 H mm (single-module VRF heat pumps of the main makers).
Generic design: U-shaped finned coil behind welded wire grilles on left, back and right; solid fan-chamber band on
top; front service panels with screws, rating plate, display window; pipe outlet with gas + liquid service valves
and copper stubs at the front bottom right; cable gland beside it; base frame on four feet; top fan guard(s) of
concentric rings over a 4-blade axial fan in a bellmouth.

Both variant roots sit at the origin (bottom centre), front -Y. proof.jpg = single (top row) and twin (bottom row).
Run: cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/vrf_outdoor/build.py
"""
import math, os, sys, subprocess
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

std.reset()
M = std.M
P = std._principled
S = std._srgb

# ---------------------------------------------------------------- local materials (regular-way palette)
CAB = P("reg_cabinet_cool", S("#DCDFE1"), rough=0.40, noise=0.06, bump=0.08)    # cool light grey, not AVITOR warm
BASE = P("reg_base_grey", S("#4E5357"), rough=0.48, noise=0.06, bump=0.06)
WIRE = P("reg_wire_dark", S("#34383C"), rough=0.38, metal=0.35, noise=0.05)
CORE = P("reg_coil_core", S("#1E2022"), rough=0.7, noise=0.04)
FIN = P("reg_fin_alu", S("#C4C9CD"), rough=0.42, metal=0.55, noise=0.12)
def _fin_corrugation(mat, period=0.0045, strength=0.2):
    """Herringbone-style corrugation on the fins: fine horizontal sheen bands, so the coil reads as coil at any angle."""
    nt = mat.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 1.0 / period; wv.inputs["Distortion"].default_value = 0.0
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = 0.0004
    L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Anisotropic"].default_value = 0.6
    return mat


_fin_corrugation(FIN)
COILBK = P("reg_coil_back", S("#6E7377"), rough=0.5, metal=0.3, noise=0.08)
TUBE = P("reg_coil_tube", S("#9A7B66"), rough=0.45, metal=1.0, noise=0.1)
LABEL = P("reg_label_silver", S("#C9CCCF"), rough=0.32, metal=0.7, noise=0.03)
INK = P("reg_label_ink", S("#2A2C2F"), rough=0.5, noise=0.0)
WARN = P("reg_warn_yellow", S("#F2C230"), rough=0.4, noise=0.02)
GLASS_D = P("reg_window_dark", S("#0B0D10"), rough=0.08, coat=1.0, noise=0.0)


# ---------------------------------------------------------------- local helpers
def mesh_from(name, verts, faces, mat, parent, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    ob = bpy.data.objects.new(name, me); me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    for p in me.polygons: p.use_smooth = smooth
    return ob


def cut(ob, cutters):
    """Boolean difference with each cutter, applied; cutters removed."""
    for c in cutters:
        m = ob.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.object = c
        c.hide_render = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); old = ob.data
    ob.modifiers.clear(); ob.data = me; bpy.data.meshes.remove(old)
    for c in cutters: bpy.data.objects.remove(c, do_unlink=True)
    return ob


def wire(name, a, b, r, mat, parent, verts=6):
    """Straight round wire from a to b."""
    a, b = Vector(a), Vector(b); d = b - a
    ob = std.cyl(name, r, d.length, (a + b) / 2, mat, parent, verts=verts, bev=0, cap=False)
    ob.data.transform(d.to_track_quat("Z", "Y").to_matrix().to_4x4())   # rotation baked: array offsets stay in world axes
    return ob


def fan_blades(name, R, r_hub, n, mat, parent, loc, pitch_deg=(38, 20), chord=(0.10, 0.20), sweep=0.35):
    """Axial propeller: n twisted, forward-swept blades (sheet + solidify). Axis +Z, air blown towards +Z."""
    bm = bmesh.new(); NR, NC = 14, 9
    for k in range(n):
        th0 = 2 * math.pi * k / n; grid = []
        for i in range(NR + 1):
            t = i / NR; r = r_hub + (R - r_hub) * t
            c = chord[0] + (chord[1] - chord[0]) * math.sin(t * math.pi * 0.62)       # widest near 3/4 radius
            pit = math.radians(pitch_deg[0] + (pitch_deg[1] - pitch_deg[0]) * t)
            skew = sweep * t * t                                                       # forward sweep of the tip
            row = []
            for j in range(NC + 1):
                v = j / NC - 0.5
                if i == NR: v *= 0.92                                                  # rounded tip
                s = v * c; cam = 0.012 * c / 0.2 * (1 - (2 * v) ** 2)                 # cambered section
                th = th0 + skew + s * math.cos(pit) / r
                z = -s * math.sin(pit) + cam
                row.append(bm.verts.new((r * math.cos(th), r * math.sin(th), z)))
            grid.append(row)
        for i in range(NR):
            for j in range(NC):
                bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob); ob.parent = parent; ob.location = loc
    for p in me.polygons: p.use_smooth = True
    so = ob.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.004; so.offset = 0
    ob.modifiers.new("sub", "SUBSURF").levels = 1
    return ob


def proof_variants(roots, views, out):
    """Clean 3:1 hero layout (2160x720): single fan 3/4 front, twin front, twin 3/4 rear."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 48
    sc.cycles.use_denoising = True; sc.render.resolution_x = 720; sc.render.resolution_y = 720
    try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass

    r_single, r_twin = roots[0], roots[1]
    shots = [
        (r_single, (-35, 18), "single_34front"),
        (r_twin, (0, 6), "twin_front"),
        (r_twin, (145, 22), "twin_34rear"),
    ]
    tiles = []
    base = os.path.splitext(out)[0]
    for i, (r, (az, el), label) in enumerate(shots):
        hide = [o for o in sc.objects if o not in std._descendants(r)]
        for o in hide: o.hide_render = True
        lo, hi = std.bbox([r])
        temp = std._studio(lo, hi)
        cam = bpy.data.objects.new("_cam", bpy.data.cameras.new("_cam"))
        sc.collection.objects.link(cam); sc.camera = cam
        cam.data.lens = 70
        temp += [cam] + [o for o in sc.objects if o.name.startswith(("_key", "_fill", "_rim"))]

        ctr = (lo + hi) / 2; rad = (hi - lo).length / 2
        dist = rad / math.tan(math.atan(18 / 70)) * 1.15 * 0.92
        a, e = math.radians(az), math.radians(el)
        cam.location = ctr + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()

        tile_p = f"{base}_t{i}_{label}.png"
        sc.render.filepath = tile_p
        bpy.ops.render.render(write_still=True)
        tiles.append(tile_p)

        for o in temp:
            if o and o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
        for o in hide: o.hide_render = False

    ins = sum([["-i", t] for t in tiles], [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f"hstack=inputs={len(tiles)}", "-q:v", "3", out])
    for t in tiles:
        if os.path.exists(t): os.remove(t)


def port(name, loc, out_dir, parent):
    """Port empty; its local -Z points along out_dir (the way the pipe leaves)."""
    e = bpy.data.objects.new(name, None); e.empty_display_type = "SINGLE_ARROW"; e.empty_display_size = 0.08
    bpy.context.scene.collection.objects.link(e); e.parent = parent; e.location = loc
    e.rotation_euler = (-Vector(out_dir)).to_track_quat("Z", "Y").to_euler()
    return e


# ---------------------------------------------------------------- the unit
def build(variant, W, fans, fan_R):
    D, H = 0.765, 1.690
    hw, hd = W / 2, D / 2
    root = std.root(f"vrf_outdoor__{variant}")
    FOOT, BASE_T = 0.014, 0.090            # foot height, top of base frame
    TOP = H - 0.022                        # top plate surface (guard dome rises to H)
    BAND = 1.400                           # coil zone top / fan-chamber band bottom
    C0 = 0.122                             # coil zone bottom
    POST = 0.048

    # base frame on four feet, forklift slots on front and sides
    for sx in (-1, 1):
        for sy in (-1, 1):
            std.rbox("foot", (0.11, 0.09, FOOT), (sx * (hw - 0.07), sy * (hd - 0.06), FOOT / 2), BASE, root, bev=0.002)
            std.cyl("foot_bolt", 0.009, 0.006, (sx * (hw - 0.04), sy * (hd - 0.04), FOOT + 0.002), M("galvanized"), root,
                    verts=6, bev=0.001)
    base = std.rbox("base_frame", (W, D, BASE_T - FOOT), (0, 0, (BASE_T + FOOT) / 2), BASE, root, bev=0.004)
    slot_w = 0.20 if W < 1.0 else 0.26
    for sx in (-1, 1):
        std.rbox("fork_slot", (slot_w, 0.012, 0.038), (sx * hw * 0.52, -hd + 0.004, 0.050), CORE, root, bev=0.002)
        std.rbox("fork_slot", (0.012, 0.16, 0.038), (sx * (hw - 0.004), 0, 0.050), CORE, root, bev=0.002)
    std.rbox("base_lip", (W, D, 0.010), (0, 0, BASE_T - 0.004), CAB, root, bev=0.002)

    # dark core so nothing is see-through (coil backing, chamber walls)
    std.rbox("core", (W - 0.095, D - 0.095, TOP - BASE_T - 0.06), (0, 0, (TOP + BASE_T - 0.06) / 2), CORE, root, bev=0)

    # corner posts
    for sx in (-1, 1):
        for sy in (-1, 1):
            std.rbox("corner_post", (POST, POST, TOP - BASE_T), (sx * (hw - POST / 2), sy * (hd - POST / 2),
                     (TOP + BASE_T) / 2), CAB, root, bev=0.007, seg=4)

    # side + back faces: frames (bottom rail, fan-chamber band), coil fins, wire grille
    faces = [  # (origin centre on face plane, u = horizontal dir, n = outward normal, half length)
        ("back", Vector((0, hd, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), hw - POST),
        ("left", Vector((-hw, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)), hd - POST),
        ("right", Vector((hw, 0, 0)), Vector((0, 1, 0)), Vector((1, 0, 0)), hd - POST),
    ]
    pitch = 0.003                          # fin pitch in geometry (real ~1.6-2 mm; doubled to keep budget and moire down)
    for nm, o, u, n, L in faces:
        def at(a, z, d):  # point on this face: a along u, height z, d outward
            return o + u * a + Vector((0, 0, z)) + n * d
        size = lambda la, lz, ln: tuple(abs(u[i]) * la + abs(n[i]) * ln + (lz if i == 2 else 0) for i in range(3))
        std.rbox(f"{nm}_rail", size(2 * L, C0 - BASE_T, 0.016), at(0, (C0 + BASE_T) / 2, -0.008), CAB, root, bev=0.003)
        band = std.rbox(f"{nm}_band", size(2 * L, TOP - BAND, 0.016), at(0, (TOP + BAND) / 2, -0.008), CAB, root, bev=0.003)
        # pressed stiffening groove along the band
        std.rbox(f"{nm}_band_groove", size(2 * L - 0.06, 0.006, 0.004), at(0, BAND + 0.07, 0.0005), CAB, root, bev=0.0015)
        # coil: fins (plates normal to u), arrayed along u, set back 12 mm behind the grille
        nf = int(2 * L / pitch); fd0, fd1 = -0.012, -0.040
        a0 = -L + 0.002
        vs = [at(a0, C0 + 0.004, fd0), at(a0, BAND - 0.004, fd0), at(a0, BAND - 0.004, fd1), at(a0, C0 + 0.004, fd1)]
        fin = mesh_from(f"{nm}_coil_fins", vs, [(0, 1, 2, 3)], FIN, root)
        ar = fin.modifiers.new("fins", "ARRAY"); ar.count = nf; ar.use_relative_offset = False
        ar.use_constant_offset = True; ar.constant_offset_displace = tuple(u * pitch)
        # coil depth: copper tube rows running through the fins, a mid-grey second fin row behind
        tz0 = C0 + 0.014; ntub = int((BAND - C0 - 0.02) / 0.021)
        for dd in (-0.019, -0.031):
            tb = wire(f"{nm}_coil_tubes", at(-L + 0.003, tz0 + (0.0105 if dd < -0.025 else 0), dd),
                      at(L - 0.003, tz0 + (0.0105 if dd < -0.025 else 0), dd), 0.0048, TUBE, root)
            std.array_grid(tb, nz=ntub, dz=0.021)
        std.rbox(f"{nm}_coil_back", size(2 * L, BAND - C0, 0.002), at(0, (BAND + C0) / 2, -0.043), COILBK, root, bev=0)
        for end in (-1, 1):
            ep = std.rbox(f"{nm}_coil_endplate", size(0.006, BAND - C0, 0.03), at(end * (L - 0.003), (BAND + C0) / 2, -0.026),
                          M("galvanized"), root, bev=0.001)
        # welded wire grille: horizontal wires (front) on vertical wires (back), with a perimeter frame wire
        zs = C0 + 0.012; ze = BAND - 0.012; nh = int((ze - zs) / 0.042) + 1; dz = (ze - zs) / (nh - 1)
        hwire = wire(f"{nm}_grille_h", at(-L + 0.004, zs, -0.004), at(L - 0.004, zs, -0.004), 0.0019, WIRE, root)
        std.array_grid(hwire, nz=nh, dz=dz)
        nv = max(2, int(2 * L / 0.11) + 1); da = (2 * L - 0.03) / (nv - 1)
        vwire = wire(f"{nm}_grille_v", at(-L + 0.015, zs - 0.006, -0.0078), at(-L + 0.015, ze + 0.006, -0.0078), 0.0021,
                     WIRE, root)
        ar = vwire.modifiers.new("arr", "ARRAY"); ar.count = nv; ar.use_relative_offset = False
        ar.use_constant_offset = True; ar.constant_offset_displace = tuple(u * da)
        for z in (zs - 0.008, ze + 0.008):
            wire(f"{nm}_grille_frame", at(-L + 0.002, z, -0.006), at(L - 0.002, z, -0.006), 0.0028, WIRE, root)
        # grille fixing tabs with screws on the rail and band
        for a in (-L * 0.66, 0, L * 0.66):
            for z in (zs - 0.013, ze + 0.013):
                std.rbox(f"{nm}_grille_tab", size(0.03, 0.016, 0.003), at(a, z, -0.003), WIRE, root, bev=0.001)
                sc = std.cyl(f"{nm}_screw", 0.0042, 0.003, at(a, z, 0.0), M("stainless"), root, verts=12, bev=0.0008)
                sc.rotation_euler = (n.to_track_quat("Z", "Y")).to_euler()
        # band screws
        for a in (-L + 0.03, L - 0.03):
            for z in (BAND + 0.03, TOP - 0.03):
                sc = std.cyl(f"{nm}_screw", 0.0045, 0.003, at(a, z, 0.0005), M("stainless"), root, verts=12, bev=0.0008)
                sc.rotation_euler = (n.to_track_quat("Z", "Y")).to_euler()

    # ---- front: lower service panel (with pipe outlet cut-out) + upper panel
    FX = hw - POST; y_f = -hd + 0.008
    SPLIT = 0.98
    lower = std.rbox("front_service_panel", (2 * FX - 0.004, 0.016, SPLIT - BASE_T - 0.004), (0, y_f, (SPLIT + BASE_T) / 2),
                     CAB, root, bev=0)
    ox0, ox1, oz0, oz1 = hw - 0.34, hw - 0.075, BASE_T + 0.030, BASE_T + 0.200    # pipe outlet opening
    cutter = std.rbox("_c", (ox1 - ox0, 0.1, oz1 - oz0), ((ox0 + ox1) / 2, y_f, (oz0 + oz1) / 2), None, root, bev=0)
    cut(lower, [cutter]); std.bevel(lower, 0.003, 3)
    ndoor = 1 if W < 1.0 else 2; dw = 2 * FX / ndoor
    for k in range(ndoor):
        xc = -FX + dw * (k + 0.5)
        std.rbox("front_upper_panel", (dw - 0.004, 0.016, TOP - SPLIT - 0.004), (xc, y_f, (TOP + SPLIT) / 2), CAB, root, bev=0.003)
        for zz in (TOP - 0.11, TOP - 0.125):   # pressed swage lines (stiffening), a quiet design accent
            std.rbox("front_swage", (dw - 0.09, 0.003, 0.004), (xc, -hd - 0.001, zz), CAB, root, bev=0.0014)
    # pressed lip and finger pulls at the top of the service panel
    for sx in (-1, 1):
        std.rbox("finger_pull", (0.11, 0.006, 0.018), (sx * FX * 0.55, -hd - 0.0005, SPLIT - 0.045), CORE, root, bev=0.002)
        std.rbox("finger_pull_lip", (0.12, 0.012, 0.004), (sx * FX * 0.55, -hd - 0.003, SPLIT - 0.034), CAB, root, bev=0.0015)
    # screws on the service panel and the upper panel
    def fscrew(x, z):
        sc = std.cyl("front_screw", 0.0045, 0.003, (x, -hd - 0.0005, z), M("stainless"), root, rot=(math.pi / 2, 0, 0),
                     verts=12, bev=0.0008)
        std.cyl("front_screw_slot", 0.0042, 0.0006, (x, -hd - 0.0021, z), CORE, root, rot=(math.pi / 2, 0, 0), verts=8, bev=0)
        return sc
    for x in (-FX + 0.025, FX - 0.025):
        for z in (BASE_T + 0.03, (SPLIT + BASE_T) / 2, SPLIT - 0.025, SPLIT + 0.03, TOP - 0.03):
            fscrew(x, z)
    for x in (-FX * 0.33, FX * 0.33):
        fscrew(x, TOP - 0.03); fscrew(x, BASE_T + 0.03)
    if W >= 1.0:
        for x in (-0.025, 0.025):
            fscrew(x, TOP - 0.03); fscrew(x, SPLIT + 0.03)
    # rating plate (generic, unreadable fine print as ink bars), hazard sticker, display window
    rp_x, rp_z = -FX + 0.12, SPLIT - 0.16
    std.rbox("rating_plate", (0.12, 0.0012, 0.078), (rp_x, -hd - 0.0006, rp_z), LABEL, root, bev=0.0004, seg=1)
    std.rbox("rating_plate_head", (0.112, 0.0006, 0.010), (rp_x, -hd - 0.0013, rp_z + 0.030), INK, root, bev=0)
    for k, wl in enumerate((0.09, 0.07, 0.085, 0.06, 0.08, 0.05)):
        std.rbox("rating_plate_line", (wl, 0.0006, 0.0028), (rp_x - (0.106 - wl) / 2, -hd - 0.0013, rp_z + 0.016 - k * 0.0085),
                 INK, root, bev=0)
    std.rbox("rating_plate_qr", (0.018, 0.0006, 0.018), (rp_x + 0.042, -hd - 0.0013, rp_z - 0.020), INK, root, bev=0)
    tz, tx, ts = SPLIT - 0.30, -FX + 0.10, 0.05
    tri = [(tx + ts * math.cos(math.radians(90 + 120 * i)), -hd - 0.0008, tz + ts * math.sin(math.radians(90 + 120 * i)) * 1.0)
           for i in range(3)]
    mesh_from("hazard_sticker", tri, [(0, 1, 2)], WARN, root)
    tri2 = [(tx + ts * 0.80 * math.cos(math.radians(90 + 120 * i)), -hd - 0.0010, tz + ts * 0.80 * math.sin(math.radians(90 + 120 * i)))
            for i in range(3)]
    tri3 = [(tx + ts * 0.62 * math.cos(math.radians(90 + 120 * i)), -hd - 0.0012, tz + ts * 0.62 * math.sin(math.radians(90 + 120 * i)))
            for i in range(3)]
    mesh_from("hazard_sticker_border", tri2, [(0, 1, 2)], INK, root)
    mesh_from("hazard_sticker_field", tri3, [(0, 1, 2)], WARN, root)
    std.rbox("hazard_bolt", (0.004, 0.0006, 0.018), (tx, -hd - 0.0014, tz - 0.002), INK, root, bev=0, rot=(0, 0.35, 0))
    std.rbox("display_window_bezel", (0.07, 0.004, 0.045), (FX - 0.16, -hd - 0.001, SPLIT - 0.13), M("black_plastic"), root, bev=0.0015)
    std.rbox("display_window", (0.056, 0.002, 0.031), (FX - 0.16, -hd - 0.0035, SPLIT - 0.13), GLASS_D, root, bev=0.0006, seg=1)

    # ---- pipe outlet: recessed back plate, gas + liquid service valves, copper stubs
    yb = -hd + 0.07
    std.rbox("outlet_backplate", (ox1 - ox0 + 0.02, 0.004, oz1 - oz0 + 0.02), ((ox0 + ox1) / 2, yb, (oz0 + oz1) / 2), M("galvanized"),
             root, bev=0.001)
    for xs in (ox0, ox1):
        std.rbox("outlet_return", (0.004, yb + hd, oz1 - oz0), (xs + (0.002 if xs == ox0 else -0.002), (yb - hd) / 2 + 0.004,
                 (oz0 + oz1) / 2), M("galvanized"), root, bev=0.0008)
    std.rbox("outlet_floor", (ox1 - ox0, yb + hd, 0.004), ((ox0 + ox1) / 2, (yb - hd) / 2 + 0.004, oz0 + 0.002), M("galvanized"),
             root, bev=0.0008)
    stub_end = -hd - 0.085
    for kind, x, r_pipe, body in (("liquid", ox0 + 0.075, 0.00476, 0.030), ("gas", ox0 + 0.175, 0.0111, 0.044)):
        z = oz0 + 0.095
        # valve body (brass block) bolted to the back plate, stem cap on top, service port with cap on the side
        std.rbox(f"valve_{kind}_body", (body, 0.040, body), (x, yb - 0.022, z), M("brass"), root, bev=0.003)
        std.cyl(f"valve_{kind}_stem_cap", body * 0.36, 0.022, (x, yb - 0.022, z + body / 2 + 0.011), M("brass"), root, verts=6, bev=0.001)
        std.cyl(f"valve_{kind}_port", 0.006, 0.018, (x + body / 2 + 0.008, yb - 0.022, z + body * 0.18), M("brass"), root,
                rot=(0, math.pi / 2, 0), verts=6, bev=0.0008)
        std.cyl(f"valve_{kind}_port_cap", 0.0075, 0.011, (x + body / 2 + 0.019, yb - 0.022, z + body * 0.18), M("black_plastic"),
                root, rot=(0, math.pi / 2, 0), verts=16, bev=0.001)
        std.rbox(f"valve_{kind}_tag", (0.026, 0.001, 0.010), (x, yb - 0.0425, z - body / 2 + 0.008), M("label_blue" if kind == "liquid"
                 else "label_red"), root, bev=0)
        # copper stub forward out of the cabinet, with a brazed socket end
        y0 = yb - 0.042
        std.cyl(f"stub_{kind}", r_pipe, y0 - stub_end, (x, (y0 + stub_end) / 2, z), M("copper"), root, rot=(math.pi / 2, 0, 0),
                verts=20, bev=0.0006)
        std.cyl(f"stub_{kind}_socket", r_pipe + 0.0012, 0.022, (x, stub_end + 0.011, z), M("copper"), root, rot=(math.pi / 2, 0, 0),
                verts=20, bev=0.0006)
        port(f"PORT_{kind}_1", (x, stub_end, z), (0, -1, 0), root)
    # power: cable gland in a knock-out left of the outlet
    gx, gz = ox0 - 0.06, oz0 + 0.06
    std.cyl("power_gland_nut", 0.016, 0.012, (gx, -hd - 0.006, gz), M("black_plastic"), root, rot=(math.pi / 2, 0, 0), verts=6, bev=0.0015)
    std.cyl("power_gland_cap", 0.012, 0.014, (gx, -hd - 0.019, gz), M("black_plastic"), root, rot=(math.pi / 2, 0, 0), verts=24, bev=0.002)
    std.cyl("power_gland_knockout", 0.021, 0.0012, (gx, -hd - 0.0002, gz), CAB, root, rot=(math.pi / 2, 0, 0), verts=32, bev=0.0004)
    port("PORT_power_1", (gx, -hd - 0.026, gz), (0, -1, 0), root)

    # ---- top: plate with fan openings, bellmouth, fan, motor bracket, domed concentric-ring guard
    cx_list = [0.0] if fans == 1 else [-W / 4 + 0.003, W / 4 - 0.003]
    hole = fan_R + 0.022
    top = std.rbox("top_plate", (W, D, 0.018), (0, 0, TOP - 0.009), CAB, root, bev=0)
    cut(top, [std.cyl("_c", hole, 0.1, (cx, 0, TOP), None, root, verts=96, bev=0) for cx in cx_list])
    std.bevel(top, 0.004, 3)
    for cx in cx_list:
        bell = std.cyl("bellmouth", hole + 0.002, 0.14, (cx, 0, TOP - 0.08), M("black_plastic"), root, verts=96, bev=0, cap=False)
        sol = bell.modifiers.new("t", "SOLIDIFY"); sol.thickness = 0.004
        std.torus("bellmouth_lip", hole, 0.006, (cx, 0, TOP - 0.004), M("black_plastic"), root, major=96, minor=8)
        zf = TOP - 0.085
        fan_blades("fan", fan_R, 0.07, 4, M("fan_blade"), root, (cx, 0, zf), sweep=0.42)
        std.cyl("fan_hub", 0.075, 0.07, (cx, 0, zf - 0.005), M("fan_blade"), root, verts=48, bev=0.012, seg=3)
        std.cyl("fan_hub_cap", 0.03, 0.006, (cx, 0, zf + 0.032), M("grey_plastic"), root, verts=32, bev=0.002)
        std.cyl("fan_motor", 0.085, 0.13, (cx, 0, zf - 0.11), M("powder_coat_dark"), root, verts=48, bev=0.006)
        for sy in (-1, 1):  # motor bracket bars spanning the chamber
            std.rbox("motor_bracket", (0.04, D - 0.10, 0.006), (cx + sy * 0.06, 0, zf - 0.18), M("galvanized"), root, bev=0.0015)
        # guard: concentric rings on a shallow dome, radial spokes beneath, outer flange ring
        zg = TOP + 0.003; dome = H - zg - 0.0022
        rr = 0.055
        while rr < hole + 0.006:
            zr = zg + dome * (1 - (rr / (hole + 0.01)) ** 2)
            std.torus("guard_ring", rr, 0.0022, (cx, 0, zr), WIRE, root, major=max(32, int(rr * 260)), minor=6)
            rr += 0.024
        std.torus("guard_flange", hole + 0.012, 0.0045, (cx, 0, zg + 0.002), WIRE, root, major=112, minor=8)
        nsp = 12
        for k in range(nsp):
            a = 2 * math.pi * (k + 0.5) / nsp; pts = []
            for i in range(9):
                rr2 = 0.04 + (hole + 0.012 - 0.04) * i / 8
                pts.append((cx + rr2 * math.cos(a), rr2 * math.sin(a), zg + dome * (1 - (rr2 / (hole + 0.01)) ** 2) - 0.0045))
            sp = std.tube("guard_spoke", pts, 0.0026, WIRE, root, res=8)
            sp.data.bevel_resolution = 1
        std.cyl("guard_centre", 0.05, 0.006, (cx, 0, zg + dome - 0.002), WIRE, root, verts=40, bev=0.002)
        for k in range(4):  # guard clamps screwed to the top plate
            a = math.pi / 4 + k * math.pi / 2
            std.rbox("guard_clamp", (0.035, 0.018, 0.005), (cx + (hole + 0.02) * math.cos(a), (hole + 0.02) * math.sin(a), zg + 0.002),
                     WIRE, root, bev=0.0012, rot=(0, 0, a))
    return root


R1 = build("single", 0.930, 1, 0.315)
R2 = build("twin", 1.240, 2, 0.262)
stats = {}
for r in (R1, R2):
    lo, hi = std.bbox([r]); d = hi - lo
    stats[r.name] = (round(d.x, 4), round(d.y, 4), round(d.z, 4), std.tri_count([r]))
    print("VARIANT", r.name, stats[r.name])
res = std.finish("vrf_outdoor", [R1, R2], HERE, do_proof=False)
if "--noproof" not in sys.argv:
    proof_variants([R1, R2], ((-35, 20), (0, 6), (145, 32)), os.path.join(HERE, "proof.jpg"))
print("DONE", res, stats)
