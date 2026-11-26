"""Split AC outdoor unit, 1.5 TR inverter, side discharge (regular way, unbranded). Indian market size class.

Size (SPEC.md): 800 W x 300 D x 555 H mm body on its feet (1.5 TR listings: 770-860 W, 270-345 D, 540-555 H).
Generic design: front panel with a deep-drawn bellmouth and a round grille of concentric rings and spokes over a
3-blade axial fan; L-shaped finned coil on the back and left side behind a wire guard; top cover; right side panel
with a carry recess, a cover plate over the terminal block, and the gas (3-way, with service port) and liquid (2-way)
service valves with flare nuts below it; base pan with drain nipple; two pressed-steel feet.
Child `wall_bracket`: a pair of L-brackets (wall plane at y = +0.25) with rubber pads and anchor bolts.
Origin: bottom centre of the feet (z = 0 = top of the bracket pads), front -Y.
Run: cd /tmp && /home/user/bpyenv/bin/python /home/user/Claude-code-Cloud/assets/standard/split_outdoor/build.py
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
    """One contact-sheet row per variant (others hidden), stacked into proof.jpg."""
    rows = []
    for r in roots:
        hide = [o for o in bpy.context.scene.objects if o not in std._descendants(r)]
        for o in hide: o.hide_render = True
        p = os.path.join(HERE, f"_proof_{r.name}.jpg"); std.proof(p, [r], views=views); rows.append(p)
        for o in hide: o.hide_render = False
    ins = sum([["-i", t] for t in rows], [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", f"vstack=inputs={len(rows)}", "-q:v", "3", out])
    for t in rows: os.remove(t)


def port(name, loc, out_dir, parent):
    """Port empty; its local -Z points along out_dir (the way the pipe leaves)."""
    e = bpy.data.objects.new(name, None); e.empty_display_type = "SINGLE_ARROW"; e.empty_display_size = 0.08
    bpy.context.scene.collection.objects.link(e); e.parent = parent; e.location = loc
    e.rotation_euler = (-Vector(out_dir)).to_track_quat("Z", "Y").to_euler()
    return e


CABS = P("reg_cabinet_split", S("#E4E6E6"), rough=0.36, noise=0.05, bump=0.06)   # split units: whiter than the VRF
GRILLE = P("reg_grille_plastic", S("#2E3134"), rough=0.42, noise=0.04)
PAD = M("rubber")
BRK = P("reg_bracket_paint", S("#D9DBDA"), rough=0.5, noise=0.08, bump=0.15)


def build():
    W, D, H = 0.800, 0.300, 0.555
    hw, hd = W / 2, D / 2
    root = std.root("split_outdoor__1p5tr")
    FT = 0.030                        # feet height; body bottom
    TOPZ = H - 0.016                  # top cover underside
    fx, fz, fR = -0.085, 0.290, 0.198 # fan centre (x, z) and blade radius
    hole = fR + 0.018

    # feet: two pressed-steel channels along the depth, bolt slots
    for sx in (-1, 1):
        x = sx * 0.255
        std.rbox("foot", (0.045, D + 0.03, 0.004), (x, 0, FT - 0.002), BASE, root, bev=0.0012)
        for k in (-1, 1):
            std.rbox("foot_web", (0.004, D + 0.03, FT - 0.004), (x + k * 0.0205, 0, (FT - 0.004) / 2), BASE, root, bev=0.001)
            std.rbox("foot_slot", (0.012, 0.022, 0.0012), (x, k * (hd + 0.006), FT + 0.0002), CORE, root, bev=0.0004, seg=1)
    # base pan, dark core, corner/edge members
    std.rbox("base_pan", (W, D, 0.016), (0, 0, FT + 0.008), CABS, root, bev=0.003)
    std.rbox("core", (W - 0.06, D - 0.06, TOPZ - FT - 0.03), (0, 0, (TOPZ + FT) / 2), CORE, root, bev=0)
    # drain nipple under the base pan
    dx, dy = -0.20, 0.03
    std.cyl("drain_boss", 0.013, 0.006, (dx, dy, FT - 0.003), M("white_abs"), root, verts=24, bev=0.001)
    std.cyl("drain_nipple", 0.008, 0.016, (dx, dy, FT - 0.014), M("white_abs"), root, verts=20, bev=0.0008)
    std.torus("drain_barb", 0.0085, 0.0012, (dx, dy, FT - 0.017), M("white_abs"), root, major=20, minor=6)
    port("PORT_drain_1", (dx, dy, FT - 0.022), (0, 0, -1), root)

    # ---- front panel with the fan opening, deep-drawn bellmouth
    front = std.rbox("front_panel", (W, 0.012, TOPZ - FT - 0.016), (0, -hd + 0.006, (TOPZ + FT + 0.016) / 2), CABS, root, bev=0)
    cut(front, [std.cyl("_c", hole, 0.1, (fx, -hd, fz), None, root, rot=(math.pi / 2, 0, 0), verts=96, bev=0)])
    std.bevel(front, 0.004, 3)
    std.torus("bellmouth_roll", hole + 0.004, 0.006, (fx, -hd - 0.001, fz), CABS, root, rot=(math.pi / 2, 0, 0), major=96, minor=10)
    sh = std.cyl("bellmouth", hole + 0.001, 0.09, (fx, -hd + 0.05, fz), CORE, root, rot=(math.pi / 2, 0, 0), verts=96, bev=0, cap=False)
    sh.modifiers.new("t", "SOLIDIFY").thickness = 0.003
    # fan (blows towards -Y), hub, motor + bracket
    yfan = -hd + 0.055
    fan_blades("fan", fR, 0.05, 3, M("fan_blade"), root, (fx, yfan, fz), pitch_deg=(40, 22), chord=(0.09, 0.19), sweep=0.5)
    bpy.data.objects["fan"].rotation_euler = (math.pi / 2, 0, 0)
    std.cyl("fan_hub", 0.052, 0.05, (fx, yfan, fz), M("fan_blade"), root, rot=(math.pi / 2, 0, 0), verts=40, bev=0.01, seg=3)
    std.cyl("fan_nut", 0.011, 0.008, (fx, yfan - 0.028, fz), M("stainless"), root, rot=(math.pi / 2, 0, 0), verts=6, bev=0.001)
    std.cyl("fan_motor", 0.065, 0.07, (fx, yfan + 0.075, fz), M("powder_coat_dark"), root, rot=(math.pi / 2, 0, 0), verts=40, bev=0.005)
    std.rbox("motor_bracket", (0.05, 0.006, TOPZ - FT - 0.03), (fx, yfan + 0.115, (TOPZ + FT) / 2), M("galvanized"), root, bev=0.0015)
    # grille: concentric rings + radial spokes + hub disc, clipped on with 4 tabs
    yg = -hd - 0.012
    rr = 0.04
    while rr < hole - 0.004:
        std.torus("grille_ring", rr, 0.0021, (fx, yg, fz), GRILLE, root, rot=(math.pi / 2, 0, 0), major=max(32, int(rr * 300)), minor=6)
        rr += 0.0165
    std.torus("grille_rim", hole + 0.004, 0.005, (fx, yg + 0.003, fz), GRILLE, root, rot=(math.pi / 2, 0, 0), major=112, minor=8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        r0, r1 = 0.03, hole + 0.002
        std.rbox("grille_spoke", (r1 - r0, 0.008, 0.003), (fx + (r0 + r1) / 2 * math.cos(a), yg + 0.004, fz + (r0 + r1) / 2 * math.sin(a)),
                 GRILLE, root, bev=0.0008, rot=(0, -a, 0))
    std.cyl("grille_hub", 0.036, 0.008, (fx, yg - 0.001, fz), GRILLE, root, rot=(math.pi / 2, 0, 0), verts=40, bev=0.002)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        std.rbox("grille_tab", (0.022, 0.006, 0.012), (fx + (hole + 0.011) * math.cos(a), yg + 0.006, fz + (hole + 0.011) * math.sin(a)),
                 GRILLE, root, bev=0.0015, rot=(0, -a, 0))
        sc = std.cyl("grille_screw", 0.004, 0.003, (fx + (hole + 0.016) * math.cos(a), yg + 0.002, fz + (hole + 0.016) * math.sin(a)),
                     M("stainless"), root, rot=(math.pi / 2, 0, 0), verts=12, bev=0.0008)
    # front: a quiet pressed recess panel on the compressor side and a small rating plate
    std.rbox("front_recess", (0.17, 0.002, 0.30), (hw - 0.115, -hd - 0.0006, fz), CABS, root, bev=0.0015)
    rp = (hw - 0.115, -hd - 0.002, fz - 0.10)
    std.rbox("rating_plate", (0.085, 0.0012, 0.055), rp, LABEL, root, bev=0.0004, seg=1)
    std.rbox("rating_plate_head", (0.078, 0.0006, 0.008), (rp[0], rp[1] - 0.0008, rp[2] + 0.020), INK, root, bev=0)
    for k, wl in enumerate((0.06, 0.05, 0.065, 0.04, 0.055)):
        std.rbox("rating_plate_line", (wl, 0.0006, 0.0022), (rp[0] - (0.074 - wl) / 2, rp[1] - 0.0008, rp[2] + 0.009 - k * 0.0068),
                 INK, root, bev=0)
    for sx in (-1, 1):
        for z in (FT + 0.03, TOPZ - 0.03):
            std.cyl("front_screw", 0.0042, 0.003, (sx * (hw - 0.012), -hd - 0.0005, z), M("stainless"), root, rot=(math.pi / 2, 0, 0),
                    verts=12, bev=0.0008)

    # ---- top cover (overhangs the body by 4 mm, turned-down flange)
    std.rbox("top_cover", (W + 0.008, D + 0.008, 0.016), (0, 0, TOPZ + 0.008), CABS, root, bev=0.005, seg=4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            std.cyl("top_screw", 0.0042, 0.002, (sx * (hw - 0.02), sy * (hd - 0.02), H + 0.0005), M("stainless"), root, verts=12, bev=0.0006)

    # ---- right side panel (solid): carry recess, terminal cover plate, service valves with flare nuts
    std.rbox("right_panel", (0.012, D - 0.012, TOPZ - FT - 0.016), (hw - 0.006, 0.006, (TOPZ + FT + 0.016) / 2), CABS, root, bev=0.003)
    std.rbox("carry_recess", (0.004, 0.10, 0.022), (hw + 0.0005, 0.08, TOPZ - 0.06), CORE, root, bev=0.003)
    std.rbox("carry_lip", (0.006, 0.11, 0.004), (hw + 0.002, 0.08, TOPZ - 0.047), CABS, root, bev=0.0015)
    cov_y0, cov_y1, cov_z0, cov_z1 = -hd + 0.012, -hd + 0.165, 0.215, 0.445
    std.rbox("valve_cover", (0.008, cov_y1 - cov_y0, cov_z1 - cov_z0), (hw + 0.004, (cov_y0 + cov_y1) / 2, (cov_z0 + cov_z1) / 2), CABS,
             root, bev=0.003, seg=3)
    std.rbox("valve_cover_wrap", (0.035, 0.008, cov_z1 - cov_z0), (hw - 0.0095, -hd - 0.003, (cov_z0 + cov_z1) / 2), CABS, root,
             bev=0.003, seg=3)
    for z in (cov_z0 + 0.03, cov_z1 - 0.03):
        std.cyl("valve_cover_screw", 0.0045, 0.003, (hw + 0.009, (cov_y0 + cov_y1) / 2 + 0.04, z), M("stainless"), root,
                rot=(0, math.pi / 2, 0), verts=12, bev=0.0008)
    std.rbox("valve_cover_label", (0.001, 0.07, 0.035), (hw + 0.0085, (cov_y0 + cov_y1) / 2 - 0.02, cov_z1 - 0.05), LABEL, root, bev=0)
    for k in range(3):
        std.rbox("valve_cover_label_line", (0.0006, 0.06, 0.003), (hw + 0.0092, (cov_y0 + cov_y1) / 2 - 0.02, cov_z1 - 0.04 - k * 0.009),
                 INK, root, bev=0)
    # power: cable clamp + entry under the cover
    std.rbox("cable_clamp", (0.012, 0.03, 0.012), (hw + 0.006, cov_y0 + 0.05, cov_z0 - 0.006), M("black_plastic"), root, bev=0.002)
    port("PORT_power_1", (hw + 0.006, cov_y0 + 0.05, cov_z0 - 0.014), (0, 0, -1), root)
    # valves on a galvanized mounting plate below the cover; flare ends point +X
    std.rbox("valve_plate", (0.004, 0.11, 0.13), (hw + 0.002, -hd + 0.085, 0.135), M("galvanized"), root, bev=0.001)
    for kind, z, body, pipe_r, nut_r in (("liquid", 0.175, 0.024, 0.0032, 0.0095), ("gas", 0.105, 0.034, 0.0064, 0.0145)):
        y = -hd + 0.085
        std.rbox(f"valve_{kind}_body", (0.03, body, body), (hw + 0.019, y, z), M("brass"), root, bev=0.003)
        std.cyl(f"valve_{kind}_stem_cap", body * 0.38, 0.018, (hw + 0.019, y - body / 2 - 0.009, z), M("brass"), root,
                rot=(math.pi / 2, 0, 0), verts=6, bev=0.0012)
        # flare thread spigot + factory flare nut
        std.cyl(f"valve_{kind}_spigot", pipe_r + 0.004, 0.016, (hw + 0.042, y, z), M("brass"), root, rot=(0, math.pi / 2, 0), verts=24, bev=0.0008)
        std.cyl(f"valve_{kind}_flare_nut", nut_r, 0.020, (hw + 0.058, y, z), M("brass"), root, rot=(0, math.pi / 2, 0), verts=6, bev=0.0015)
        if kind == "gas":  # 3-way valve: service (Schrader) port with cap
            std.cyl("valve_gas_service", 0.0055, 0.016, (hw + 0.022, y, z + body / 2 + 0.008), M("brass"), root, verts=6, bev=0.0008)
            std.cyl("valve_gas_service_cap", 0.0068, 0.010, (hw + 0.022, y, z + body / 2 + 0.020), M("black_plastic"), root, verts=16, bev=0.0015)
        port(f"PORT_{kind}_1", (hw + 0.068, y, z), (1, 0, 0), root)

    # ---- left side + back: L-shaped coil behind a wire guard
    POSTW = 0.025
    faces = [
        ("back", Vector((-0.10, hd, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), 0.285),     # coil spans x -0.385..0.185
        ("left", Vector((-hw, 0.0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)), hd - POSTW),
    ]
    C0, C1 = FT + 0.020, TOPZ - 0.008
    pitch = 0.0026
    for nm, o, u, n, L in faces:
        def at(a, z, d):
            return o + u * a + Vector((0, 0, z)) + n * d
        size = lambda la, lz, ln: tuple(abs(u[i]) * la + abs(n[i]) * ln + (lz if i == 2 else 0) for i in range(3))
        vs = [at(-L, C0 + 0.003, -0.010), at(-L, C1 - 0.003, -0.010), at(-L, C1 - 0.003, -0.032), at(-L, C0 + 0.003, -0.032)]
        fin = mesh_from(f"{nm}_coil_fins", vs, [(0, 1, 2, 3)], FIN, root)
        ar = fin.modifiers.new("fins", "ARRAY"); ar.count = int(2 * L / pitch); ar.use_relative_offset = False
        ar.use_constant_offset = True; ar.constant_offset_displace = tuple(u * pitch)
        ntub = int((C1 - C0 - 0.02) / 0.021)
        for dd, off in ((-0.016, 0.0), (-0.027, 0.0105)):
            tb = wire(f"{nm}_coil_tubes", at(-L + 0.002, C0 + 0.012 + off, dd), at(L - 0.002, C0 + 0.012 + off, dd), 0.0042, TUBE, root)
            std.array_grid(tb, nz=ntub, dz=0.021)
        std.rbox(f"{nm}_coil_back", size(2 * L, C1 - C0, 0.002), at(0, (C1 + C0) / 2, -0.034), COILBK, root, bev=0)
        for end in (-1, 1):
            std.rbox(f"{nm}_coil_endplate", size(0.005, C1 - C0, 0.026), at(end * (L - 0.0025), (C1 + C0) / 2, -0.021), M("galvanized"),
                     root, bev=0.0008)
        # guard: horizontal wires on vertical wires, wire frame
        zs, ze = C0 + 0.012, C1 - 0.012; nh = int((ze - zs) / 0.024) + 1; dz = (ze - zs) / (nh - 1)
        hwi = wire(f"{nm}_guard_h", at(-L + 0.004, zs, -0.002), at(L - 0.004, zs, -0.002), 0.0013, WIRE, root)
        std.array_grid(hwi, nz=nh, dz=dz)
        nv = max(2, int(2 * L / 0.09) + 1); da = (2 * L - 0.02) / (nv - 1)
        vw = wire(f"{nm}_guard_v", at(-L + 0.01, zs - 0.006, -0.0048), at(-L + 0.01, ze + 0.006, -0.0048), 0.0016, WIRE, root)
        a2 = vw.modifiers.new("arr", "ARRAY"); a2.count = nv; a2.use_relative_offset = False
        a2.use_constant_offset = True; a2.constant_offset_displace = tuple(u * da)
        for z in (zs - 0.007, ze + 0.007):
            wire(f"{nm}_guard_frame", at(-L + 0.002, z, -0.0035), at(L - 0.002, z, -0.0035), 0.0022, WIRE, root)
    # back: solid panel behind the compressor compartment; left front corner post
    std.rbox("back_panel", (W / 2 - 0.185 - 0.012, 0.012, TOPZ - FT - 0.016), ((0.185 + hw - 0.012) / 2 + 0.006, hd - 0.006,
             (TOPZ + FT + 0.016) / 2), CABS, root, bev=0.003)
    std.rbox("back_post", (0.016, 0.014, TOPZ - FT - 0.016), (-hw + 0.008, hd - 0.007, (TOPZ + FT + 0.016) / 2), CABS, root, bev=0.003)
    std.rbox("left_post", (0.014, POSTW, TOPZ - FT - 0.016), (-hw + 0.007, -hd + POSTW / 2, (TOPZ + FT + 0.016) / 2), CABS, root, bev=0.003)
    for z in (FT + 0.04, TOPZ - 0.04):
        std.cyl("back_screw", 0.0042, 0.003, (0.30, hd + 0.0005, z), M("stainless"), root, rot=(-math.pi / 2, 0, 0), verts=12, bev=0.0008)

    # ---- wall bracket (separate child): two L-brackets, rubber pads, unit bolts, wall anchors
    br = bpy.data.objects.new("wall_bracket", None); bpy.context.scene.collection.objects.link(br); br.parent = root
    YW = hd + 0.10                                   # wall plane: 100 mm behind the unit for the coil air intake
    PADT, A, T = 0.008, 0.040, 0.003                 # pad thickness; 40 x 40 x 3 angle
    y_front = -hd - 0.07
    for sx in (-1, 1):
        x = sx * 0.255; ztop = -PADT
        # horizontal arm (angle: flat on top, flange down on the outside)
        std.rbox("bracket_arm", (A, YW - y_front, T), (x, (YW + y_front) / 2, ztop - T / 2), BRK, br, bev=0.001)
        std.rbox("bracket_arm_flange", (T, YW - y_front, A), (x + sx * (A / 2 - T / 2), (YW + y_front) / 2, ztop - A / 2), BRK, br, bev=0.001)
        # vertical leg on the wall
        LEG = 0.42
        std.rbox("bracket_leg", (A, T, LEG), (x, YW - T / 2, ztop - LEG / 2), BRK, br, bev=0.001)
        std.rbox("bracket_leg_flange", (T, A, LEG), (x + sx * (A / 2 - T / 2), YW - A / 2, ztop - LEG / 2), BRK, br, bev=0.001)
        # diagonal brace from the leg foot to the arm
        p0 = Vector((x + sx * (A / 2 - 1.5 * T - 0.0005), YW - 0.012, ztop - LEG + 0.03))
        p1 = Vector((x + sx * (A / 2 - 1.5 * T - 0.0005), y_front + 0.12, ztop - 0.03))
        d = p1 - p0
        bra = std.rbox("bracket_brace", (T, d.length, 0.03), (p0 + p1) / 2, BRK, br, bev=0.001)
        bra.rotation_euler = (math.atan2(d.z, d.y), 0, 0)
        # wall anchors (hex bolt + washer) in the leg, two per bracket
        for z in (ztop - 0.06, ztop - LEG + 0.06):
            std.cyl("anchor_washer", 0.012, 0.002, (x, YW - T - 0.001, z), M("galvanized"), br, rot=(math.pi / 2, 0, 0), verts=20, bev=0.0005)
            std.cyl("anchor_bolt", 0.0085, 0.007, (x, YW - T - 0.0055, z), M("galvanized"), br, rot=(math.pi / 2, 0, 0), verts=6, bev=0.0008)
        # rubber anti-vibration pads + unit bolts through the feet
        for y in (-hd - 0.006, hd + 0.006):
            std.rbox("bracket_pad", (0.045, 0.045, PADT), (x, y, -PADT / 2), PAD, br, bev=0.0015)
            std.cyl("unit_bolt_washer", 0.011, 0.0018, (x, y, FT + 0.0009), M("galvanized"), br, verts=20, bev=0.0004)
            std.cyl("unit_bolt", 0.0085, 0.006, (x, y, FT + 0.0048), M("galvanized"), br, verts=6, bev=0.0008)
            std.cyl("unit_bolt_nut", 0.0085, 0.007, (x, y, -PADT - T - 0.0035), M("galvanized"), br, verts=6, bev=0.0008)
    wa = bpy.data.objects.new("WALL_anchor", None); bpy.context.scene.collection.objects.link(wa); wa.parent = root
    wa.location = (0, YW, 0); wa.empty_display_type = "ARROWS"
    return root


R = build()
lo, hi = std.bbox([R]); print("BBOX", tuple(lo), tuple(hi))
res = std.finish("split_outdoor", [R], HERE, do_proof=False)
if "--noproof" not in sys.argv:
    std.proof(os.path.join(HERE, "proof.jpg"), [R], views=((-38, 16), (0, 5), (140, 18)))
print("DONE", res)
