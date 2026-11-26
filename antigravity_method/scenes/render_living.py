"""Shot 1: Luxury Mumbai Bungalow Living Room + Subtle Physical Cool Airflow (New Method).
Uses repo asset `cassette_4way` (built live) + repo Poly Haven props + downloaded 2K PNG PBR maps & CC0 models.
Run:
  blender -b --python render_living.py -- --mode draft   (960x540 @ 40 spp, fast lookdev check)
  blender -b --python render_living.py -- --mode final   (1280x720 @ 112 spp, final showcase)
"""
import math
import os
import random
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AM_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
REPO = os.path.abspath(os.path.join(AM_DIR, ".."))
sys.path.insert(0, os.path.join(AM_DIR, "lib"))
sys.path.insert(0, os.path.join(REPO, "assets", "standard", "_lib"))

import bpy
import bmesh
from mathutils import Vector, Euler
import new_method as nm
import std
import std_indoor as ind


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = "draft"
    if "--mode" in argv:
        mode = argv[argv.index("--mode") + 1]
    return mode


def build_cassette_4way(coll, loc):
    """Build exact repo asset `cassette_4way` via std_indoor.build_4way()."""
    nm.patch_std_for_blender42(std)
    P = dict(
        panel=0.950, panel_h=0.050, panel_r=0.030,
        body=0.840, body_h=0.288, body_chamfer=0.075,
        grille=0.600, grille_frame=0.022, bar_pitch=0.0115,
        slot_in=0.326, slot_w=0.094, slot_half=0.310,
        corner_gap=0.012, louvre_deg=30,
        conn_supply=(0.06, 0.160), conn_return=(0.16, 0.160), conn_drain=(0.26, 0.225),
        coil_half=0.37, fan_r=0.24, rod_up=0.20,
    )
    root = std.root("cassette_4way", loc=loc)
    ind.build_4way(root, P)
    # Move into collection cleanly
    for o in std._descendants(root):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
    return root


def build_modern_sofa(coll, loc, rot_z_deg, boucle_mat, pillow_cream, pillow_terra, wood_mat):
    """Sculpted modern Italian low-profile modular bouclé sofa with Subsurf L2 cushions & organic pillows."""
    root = bpy.data.objects.new("Hero_Modular_Sofa", None)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_z_deg))
    coll.objects.link(root)

    def soft_cushion(name, sx, sy, sz, pos, mat, puff=0.035, crease=0.012, rot=(0, 0, 0)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
        for v in bm.verts:
            x, y, z = v.co.x, v.co.y, v.co.z
            # Soft organic crown on top/sides + subtle piped pinch along horizontal midline
            r2 = (x * 2) ** 2 + (y * 2) ** 2
            crown = max(0.0, 1.0 - 0.65 * r2) * puff
            side_puff = max(0.0, 1.0 - (z * 2) ** 2) * (puff * 0.45)
            # Subtle organic asymmetry (not mathematically sterile)
            wob = crease * math.sin(x * 7.5 + y * 5.2) * (1.0 - abs(z))
            v.co.x = x * sx * (1.0 + side_puff)
            v.co.y = y * sy * (1.0 + side_puff)
            v.co.z = z * sz + (crown if z > 0 else -crown * 0.35) + wob
        uv = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            n = f.normal
            for lp in f.loops:
                co = lp.vert.co
                if abs(n.z) >= abs(n.x) and abs(n.z) >= abs(n.y):
                    lp[uv].uv = (co.x * 1.6, co.y * 1.6)
                elif abs(n.x) >= abs(n.y):
                    lp[uv].uv = (co.y * 1.6, co.z * 1.6)
                else:
                    lp[uv].uv = (co.x * 1.6, co.z * 1.6)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        ob.parent = root
        ob.location = pos
        ob.rotation_euler = rot
        s = ob.modifiers.new("sub", "SUBSURF")
        s.levels = 2; s.render_levels = 2
        coll.objects.link(ob)
        return ob

    # Recessed walnut timber plinth + low feet
    plinth = nm.make_box("Sofa_Plinth", (2.68, 0.94, 0.08), (0, 0, 0.08), mat=wood_mat, bevel_w=0.006, coll=coll)
    plinth.parent = root
    for fx in (-1.22, 0.0, 1.22):
        for fy in (-0.38, 0.38):
            ft = nm.make_box(f"Sofa_Foot_{fx}_{fy}", (0.06, 0.06, 0.045), (fx, fy, 0.0225), mat=wood_mat, bevel_w=0.004, coll=coll)
            ft.parent = root

    # Upholstered base deck
    soft_cushion("Sofa_BaseDeck", 2.74, 1.00, 0.14, (0, 0.0, 0.19), boucle_mat, puff=0.015, crease=0.003)
    # Wide architectural armrests (left and right)
    soft_cushion("Sofa_Arm_L", 0.24, 0.98, 0.44, (-1.25, 0.0, 0.44), boucle_mat, puff=0.022, crease=0.005)
    soft_cushion("Sofa_Arm_R", 0.24, 0.98, 0.44, (1.25, 0.0, 0.44), boucle_mat, puff=0.022, crease=0.005)
    # Back structural frame
    soft_cushion("Sofa_BackFrame", 2.74, 0.22, 0.56, (0, 0.39, 0.50), boucle_mat, puff=0.02, crease=0.005)

    # 3 deep plush seat cushions
    for i, cx in enumerate((-0.75, 0.0, 0.75)):
        soft_cushion(f"Sofa_Seat_{i}", 0.74, 0.82, 0.18, (cx, -0.08, 0.34), boucle_mat, puff=0.032, crease=0.009)
    # 3 plush angled backrest cushions
    for i, cx in enumerate((-0.74, 0.0, 0.74)):
        soft_cushion(f"Sofa_Back_{i}", 0.73, 0.22, 0.42, (cx, 0.20, 0.59), boucle_mat, puff=0.038, crease=0.011,
                     rot=(math.radians(-12), 0, 0))

    # 4 casually nestled accent throw pillows (organic pinched edges)
    pillows = [
        ("Pillow_L1", (-1.00, 0.05, 0.54), (math.radians(-18), math.radians(10), math.radians(28)), pillow_terra, 0.46),
        ("Pillow_L2", (-0.64, 0.06, 0.51), (math.radians(-14), math.radians(-5), math.radians(12)), pillow_cream, 0.40),
        ("Pillow_R1", (0.98, 0.04, 0.54), (math.radians(-20), math.radians(-12), math.radians(-26)), pillow_terra, 0.46),
        ("Pillow_R2", (0.60, 0.07, 0.51), (math.radians(-13), math.radians(6), math.radians(-10)), pillow_cream, 0.40),
    ]
    for pname, ppos, prot, pmat, sz in pillows:
        soft_cushion(pname, sz, 0.14, sz * 0.92, ppos, pmat, puff=0.05, crease=0.016, rot=prot)
    return root


def build_sheer_curtain(coll, name, x_pos, y0, y1, z0, z1, mat, waves=14, amp=0.055):
    """Wave-pleated sheer linen drapery hanging cleanly from ceiling pelmet to floor."""
    bm = bmesh.new()
    ny = waves * 8
    nz = 24
    grid = []
    for iz in range(nz + 1):
        vz = z0 + (z1 - z0) * (iz / nz)
        # Subtle organic drape relaxation toward the bottom hem
        t = 1.0 - (iz / nz)
        row = []
        for iy in range(ny + 1):
            u = iy / ny
            vy = y0 + (y1 - y0) * u
            phase = u * waves * 2.0 * math.pi
            vx = x_pos + math.sin(phase) * amp * (0.88 + 0.22 * t) + 0.012 * math.sin(u * 5.0 + t * 3.0) * t
            row.append(bm.verts.new((vx, vy, vz)))
        grid.append(row)
    uv = bm.loops.layers.uv.new("UVMap")
    for iz in range(nz):
        for iy in range(ny):
            f = bm.faces.new((grid[iz][iy], grid[iz][iy + 1], grid[iz + 1][iy + 1], grid[iz + 1][iy]))
            f.smooth = True
            for lp, (uu, vv) in zip(f.loops, ((iy / ny * 4.0, iz / nz * 3.0),
                                              ((iy + 1) / ny * 4.0, iz / nz * 3.0),
                                              ((iy + 1) / ny * 4.0, (iz + 1) / nz * 3.0),
                                              (iy / ny * 4.0, (iz + 1) / nz * 3.0))):
                lp[uv].uv = (uu, vv)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def build_table_lamp(coll, loc, ceramic_mat, brass_mat):
    """Architectural ceramic-base warm linen table lamp (real motivated practical at 2650K)."""
    root = bpy.data.objects.new("Practical_TableLamp", None)
    root.location = loc
    coll.objects.link(root)

    # Turned organic ceramic base (lathe)
    prof = [(0.0, 0.0), (0.085, 0.0), (0.105, 0.04), (0.122, 0.11), (0.118, 0.19),
            (0.088, 0.25), (0.048, 0.29), (0.038, 0.32), (0.0, 0.32)]
    bm = bmesh.new()
    segs = 48
    rings = []
    for r, z in prof:
        if r < 1e-5:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs),
                                        r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1: bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    me = bpy.data.meshes.new("Lamp_Base")
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(ceramic_mat)
    o_base = bpy.data.objects.new("Lamp_Base", me)
    o_base.parent = root
    coll.objects.link(o_base)

    # Brass neck
    neck = nm.make_box("Lamp_Neck", (0.022, 0.022, 0.08), (0, 0, 0.35), mat=brass_mat, bevel_w=0.008, coll=coll)
    neck.parent = root

    # Translucent linen drum shade
    shade_mat = bpy.data.materials.new("Lamp_Linen_Shade")
    shade_mat.use_nodes = True
    nt = shade_mat.node_tree
    N, L = nt.nodes, nt.links
    bs = N["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.94, 0.87, 0.76, 1.0)
    bs.inputs["Roughness"].default_value = 0.78
    bs.inputs["Sheen Weight"].default_value = 0.5
    # Subtle warm translucent glow on the shade itself
    bs.inputs["Emission Color"].default_value = (1.0, 0.74, 0.42, 1.0)
    bs.inputs["Emission Strength"].default_value = 2.4
    out = N["Material Output"]
    tr = N.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = (1.0, 0.80, 0.52, 1.0)
    mix = N.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.35
    L.new(bs.outputs["BSDF"], mix.inputs[1])
    L.new(tr.outputs["BSDF"], mix.inputs[2])
    L.new(mix.outputs["Shader"], out.inputs["Surface"])

    bm2 = bmesh.new()
    r_bot, r_top, z_bot, z_top = 0.19, 0.165, 0.31, 0.56
    rb = [bm2.verts.new((r_bot * math.cos(2 * math.pi * i / 48), r_bot * math.sin(2 * math.pi * i / 48), z_bot)) for i in range(48)]
    rt = [bm2.verts.new((r_top * math.cos(2 * math.pi * i / 48), r_top * math.sin(2 * math.pi * i / 48), z_top)) for i in range(48)]
    for i in range(48):
        j = (i + 1) % 48
        f = bm2.faces.new((rb[i], rb[j], rt[j], rt[i]))
        f.smooth = True
    me2 = bpy.data.meshes.new("Lamp_Shade")
    bm2.to_mesh(me2); bm2.free()
    me2.materials.append(shade_mat)
    o_sh = bpy.data.objects.new("Lamp_Shade", me2)
    o_sh.parent = root
    so = o_sh.modifiers.new("sol", "SOLIDIFY")
    so.thickness = 0.003
    coll.objects.link(o_sh)

    # Real warm 2650K bulb inside the shade
    ld = bpy.data.lights.new("Lamp_Bulb", type="POINT")
    ld.energy = 38.0
    ld.shadow_soft_size = 0.08
    ld.use_nodes = True
    em = ld.node_tree.nodes["Emission"]
    bb = ld.node_tree.nodes.new("ShaderNodeBlackbody")
    bb.inputs["Temperature"].default_value = 2650.0
    ld.node_tree.links.new(bb.outputs["Color"], em.inputs["Color"])
    lo = bpy.data.objects.new("Lamp_Bulb", ld)
    lo.parent = root
    lo.location = (0, 0, 0.42)
    coll.objects.link(lo)
    return root


def build_framed_art(coll, name, loc, w, h, img_path, wood_mat):
    """Gallery-quality walnut-framed canvas with white museum mat and real painted texture."""
    root = bpy.data.objects.new(name, None)
    root.location = loc
    coll.objects.link(root)

    ft = 0.024  # frame thickness
    fd = 0.036  # frame depth
    # 4 bevelled walnut frame bars
    nm.make_box(name + "_top", (w + 2 * ft, fd, ft), (0, -fd / 2, h / 2 + ft / 2), mat=wood_mat, bevel_w=0.002, coll=coll).parent = root
    nm.make_box(name + "_bot", (w + 2 * ft, fd, ft), (0, -fd / 2, -h / 2 - ft / 2), mat=wood_mat, bevel_w=0.002, coll=coll).parent = root
    nm.make_box(name + "_L", (ft, fd, h), (-w / 2 - ft / 2, -fd / 2, 0), mat=wood_mat, bevel_w=0.002, coll=coll).parent = root
    nm.make_box(name + "_R", (ft, fd, h), (w / 2 + ft / 2, -fd / 2, 0), mat=wood_mat, bevel_w=0.002, coll=coll).parent = root

    # Museum matte board
    mat_board = bpy.data.materials.get("Art_MatBoard")
    if mat_board is None:
        mat_board = bpy.data.materials.new("Art_MatBoard")
        mat_board.use_nodes = True
        b = mat_board.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*nm.hex_to_lin("#F2EFE8"), 1.0)
        b.inputs["Roughness"].default_value = 0.85
    nm.make_box(name + "_mat", (w, 0.008, h), (0, -0.012, 0), mat=mat_board, bevel_w=0.001, coll=coll).parent = root

    # Artwork plane facing -Y
    aw, ah = w * 0.82, h * 0.84
    bm = bmesh.new()
    v0 = bm.verts.new((-aw / 2, -0.018, -ah / 2))
    v1 = bm.verts.new((aw / 2, -0.018, -ah / 2))
    v2 = bm.verts.new((aw / 2, -0.018, ah / 2))
    v3 = bm.verts.new((-aw / 2, -0.018, ah / 2))
    f = bm.faces.new((v0, v1, v2, v3))
    uv = bm.loops.layers.uv.new("UVMap")
    for lp, uv_c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = uv_c
    me = bpy.data.meshes.new(name + "_canvas")
    bm.to_mesh(me); bm.free()

    amat = bpy.data.materials.new(name + "_artmat")
    amat.use_nodes = True
    nt = amat.node_tree
    bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = nm.load_img(img_path, "sRGB")
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.62
    me.materials.append(amat)
    ob = bpy.data.objects.new(name + "_canvas", me)
    ob.parent = root
    coll.objects.link(ob)
    return root


def build_cool_airflow_fx(coll, cassette_loc):
    """NEW METHOD Cool Airflow (A1+A2):
    4 whisper-thin forward-scattered Principled Volume Coandă mist wisps emerging from the exact
    4 louver discharge slots of cassette_4way + subtle backlit dust motes catching window light.
    Zero neon blue blobs, zero 2D paint-ons, Volume Bounces = 0!
    """
    root = bpy.data.objects.new("FX_CoolAirflow_NewMethod", None)
    root.location = cassette_loc
    coll.objects.link(root)

    # Volume shader: UV-guided wispy streamlines with smooth edge & tip fade + Anisotropy 0.72
    vmat = bpy.data.materials.new("Airflow_CoolMist_Vol")
    vmat.use_nodes = True
    nt = vmat.node_tree
    N, L = nt.nodes, nt.links
    N.clear()

    out = N.new("ShaderNodeOutputMaterial")
    vol = N.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.78, 0.93, 1.0, 1.0)     # clean crisp cool white-ice
    vol.inputs["Anisotropy"].default_value = 0.72                  # strong forward scatter
    vol.inputs["Emission Color"].default_value = (0.68, 0.89, 1.0, 1.0)
    vol.inputs["Emission Strength"].default_value = 0.0            # driven strictly by wispy streamline density below

    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs["Vector"])

    ramp_x = N.new("ShaderNodeValToRGB")
    ramp_x.color_ramp.interpolation = "EASE"
    elts = ramp_x.color_ramp.elements
    elts[0].position = 0.0; elts[0].color = (0.0, 0.0, 0.0, 1.0)
    elts[1].position = 1.0; elts[1].color = (0.0, 0.0, 0.0, 1.0)
    e1 = ramp_x.color_ramp.elements.new(0.08); e1.color = (1.0, 1.0, 1.0, 1.0)
    e2 = ramp_x.color_ramp.elements.new(0.48); e2.color = (0.65, 0.65, 0.65, 1.0)
    e3 = ramp_x.color_ramp.elements.new(0.80); e3.color = (0.20, 0.20, 0.20, 1.0)
    L.new(sep.outputs["X"], ramp_x.inputs["Fac"])

    def bell(sock):
        m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY_ADD"; m1.inputs[1].default_value = 2.0; m1.inputs[2].default_value = -1.0
        L.new(sock, m1.inputs[0])
        sq = N.new("ShaderNodeMath"); sq.operation = "POWER"; sq.inputs[1].default_value = 2.0
        L.new(m1.outputs["Value"], sq.inputs[0])
        sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[0].default_value = 1.0; sub.use_clamp = True
        L.new(sq.outputs["Value"], sub.inputs[1])
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6
        L.new(sub.outputs["Value"], pw.inputs[0])
        return pw.outputs["Value"]

    by = bell(sep.outputs["Y"])
    bz = bell(sep.outputs["Z"])

    # Stretched silky laminar airflow wisps along flow axis X
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 8.5, 6.0)
    L.new(tc.outputs["Generated"], mp.inputs["Vector"])

    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.7
    nz.inputs["Detail"].default_value = 4.5
    nz.inputs["Roughness"].default_value = 0.55
    nz.inputs["Distortion"].default_value = 0.40
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])

    nz_ramp = N.new("ShaderNodeMapRange")
    nz_ramp.clamp = True
    nz_ramp.inputs["From Min"].default_value = 0.36
    nz_ramp.inputs["From Max"].default_value = 0.70
    nz_ramp.inputs["To Min"].default_value = 0.0
    nz_ramp.inputs["To Max"].default_value = 1.0
    L.new(nz.outputs["Fac"], nz_ramp.inputs["Value"])

    mul1 = N.new("ShaderNodeMath"); mul1.operation = "MULTIPLY"
    L.new(ramp_x.outputs["Color"], mul1.inputs[0]); L.new(by, mul1.inputs[1])
    mul2 = N.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"
    L.new(mul1.outputs["Value"], mul2.inputs[0]); L.new(bz, mul2.inputs[1])
    mul3 = N.new("ShaderNodeMath"); mul3.operation = "MULTIPLY"
    L.new(mul2.outputs["Value"], mul3.inputs[0]); L.new(nz_ramp.outputs["Result"], mul3.inputs[1])

    dens = N.new("ShaderNodeMath"); dens.operation = "MULTIPLY"; dens.inputs[1].default_value = 2.4
    L.new(mul3.outputs["Value"], dens.inputs[0])

    # Wispy density-locked soft luminance so silky streamlines read cleanly against bright warm plaster (zero solid block!)
    em_s = N.new("ShaderNodeMath"); em_s.operation = "MULTIPLY"; em_s.inputs[1].default_value = 0.24
    L.new(mul3.outputs["Value"], em_s.inputs[0])

    L.new(dens.outputs["Value"], vol.inputs["Density"])
    L.new(em_s.outputs["Value"], vol.inputs["Emission Strength"])
    L.new(vol.outputs["Volume"], out.inputs["Volume"])

    # Build 4 curved Coandă discharge volume sleeves (one per louver slot of cassette_4way!)
    for k, ang_deg in enumerate((0, 90, 180, 270)):
        bm = bmesh.new()
        nu = 18
        verts = []
        for iu in range(nu + 1):
            u = iu / nu
            x = 0.355 + u * 1.18
            zc = -0.055 - 0.38 * (u ** 1.15) - 0.16 * (u ** 2.1)
            hy = 0.28 + 0.22 * (u ** 0.9)
            hz = 0.036 + 0.115 * (u ** 0.85)
            ring = [
                bm.verts.new((x, -hy, zc - hz)),
                bm.verts.new((x,  hy, zc - hz)),
                bm.verts.new((x,  hy, zc + hz)),
                bm.verts.new((x, -hy, zc + hz)),
            ]
            verts.append(ring)
        for iu in range(nu):
            a, b = verts[iu], verts[iu + 1]
            for s in range(4):
                s2 = (s + 1) % 4
                bm.faces.new((a[s], a[s2], b[s2], b[s]))
        bm.faces.new(list(reversed(verts[0])))
        bm.faces.new(verts[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"Airflow_Plume_{k}")
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(vmat)
        ob = bpy.data.objects.new(f"Airflow_Plume_{k}", me)
        ob.parent = root
        ob.rotation_euler = (0, 0, math.radians(ang_deg))
        ob.visible_diffuse = False
        ob.visible_shadow = False
        coll.objects.link(ob)

    # Subtle backlit micro dust/condensation motes catching the window light along the slipstream
    rng = random.Random(108)
    mote_mat = bpy.data.materials.new("Airflow_Motes")
    mote_mat.use_nodes = True
    mb = mote_mat.node_tree.nodes["Principled BSDF"]
    mb.inputs["Base Color"].default_value = (0.88, 0.96, 1.0, 1.0)
    mb.inputs["Roughness"].default_value = 0.22
    mb.inputs["Alpha"].default_value = 0.55
    mb.inputs["Emission Color"].default_value = (0.78, 0.92, 1.0, 1.0)
    mb.inputs["Emission Strength"].default_value = 0.85

    bm_m = bmesh.new()
    for ang_deg in (0, 90, 180, 270):
        ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
        for _ in range(34):
            u = rng.uniform(0.06, 0.94)
            lx = 0.37 + u * 1.22
            ly = rng.uniform(-0.34, 0.34) * (0.8 + 0.5 * u)
            lz = -0.06 - 0.38 * (u ** 1.15) - 0.16 * (u ** 2.1) + rng.uniform(-0.08, 0.08)
            wx, wy = lx * ca - ly * sa, lx * sa + ly * ca
            r = rng.uniform(0.0016, 0.0028)
            ret = bmesh.ops.create_icosphere(bm_m, subdivisions=1, radius=r)
            for v in ret["verts"]:
                v.co += Vector((wx, wy, lz))
    me_m = bpy.data.meshes.new("Airflow_Motes_Mesh")
    bm_m.to_mesh(me_m); bm_m.free()
    me_m.materials.append(mote_mat)
    ob_m = bpy.data.objects.new("Airflow_Motes", me_m)
    ob_m.parent = root
    coll.objects.link(ob_m)
    return root


def build_scene(mode="draft", dry_run=False):
    sc = nm.reset_scene()
    res, spp, adapt = nm.mode_settings(mode, spp_check=10, spp_draft=24, spp_final=32, spp_1080p=80)
    # Calibrated architectural exposure: rich shadow depth, zero 255 washout, glowing warm practicals vs cool dusk!
    nm.setup_cycles(sc, res=res, samples=spp, adaptive=adapt,
                    volume_bounces=0, diffuse_bounces=5, use_guiding=True, exposure=0.55)
    nm.setup_compositor(sc, bloom_thresh=1.35, bloom_mix=-0.88, dispersion=0.0012, vignette=0.14)

    coll = sc.collection

    # --- Materials (Calibrated 2K PBR, Real Metric UVs, True 0.70-0.74 Linear Albedo!) ---
    mat_plaster = nm.make_pbr_mat(
        "Limewash_Plaster", tex_id="plaster_grey_04", uv_scale=(0.45, 0.45),
        base_tint=(1.0, 0.96, 0.90), val_mult=1.35, sat_mult=0.68,
        rough_from=(0.30, 0.85), rough_to=(0.58, 0.86),
        normal_strength=0.20, macro_var=0.05, macro_scale=0.35, ao_dist=0.45, ao_dark=0.16,
    )
    mat_ceiling = nm.make_pbr_mat(
        "Ceiling_Plaster", tex_id="plaster_grey_04", uv_scale=(0.42, 0.42),
        base_tint=(1.0, 0.97, 0.93), val_mult=1.42, sat_mult=0.48,
        rough_from=(0.30, 0.85), rough_to=(0.68, 0.90),
        normal_strength=0.12, macro_var=0.035, macro_scale=0.30, ao_dist=0.40, ao_dark=0.14,
    )
    # Honed ivory travertine/marble floor (catches cool grazing blue-hour window reflections!)
    mat_floor = nm.make_pbr_mat(
        "Honed_Travertine_Floor", tex_id="marble_01", uv_scale=(0.55, 0.55),
        base_tint=(0.96, 0.91, 0.84), val_mult=0.95, sat_mult=0.82,
        rough_from=(0.10, 0.85), rough_to=(0.14, 0.34),
        normal_strength=0.18, macro_var=0.05, macro_scale=0.30, ao_dist=0.35, ao_dark=0.20,
        coat=0.18, coat_rough=0.16,
    )
    mat_grout = nm.make_metal_mat("Floor_Grout", "#6A6258", rough=0.88, metallic=0.0, bump_str=0.05)
    # Burma teak fluted wall & walnut accents
    mat_teak = nm.make_pbr_mat(
        "Burma_Teak_Flutes", tex_id="oak_veneer_01", uv_scale=(0.8, 0.5),
        base_tint=(0.68, 0.38, 0.21), val_mult=0.82, sat_mult=1.12,
        rough_from=(0.20, 0.85), rough_to=(0.26, 0.48),
        normal_strength=0.35, macro_var=0.07, macro_scale=0.6, ao_dist=0.20, ao_dark=0.24,
        coat=0.12, coat_rough=0.22,
    )
    mat_walnut = nm.make_pbr_mat(
        "Warm_Walnut", tex_id="fine_grained_wood", uv_scale=(1.2, 1.2),
        base_tint=(0.54, 0.32, 0.18), val_mult=0.80, sat_mult=1.05,
        rough_from=(0.20, 0.85), rough_to=(0.24, 0.44),
        normal_strength=0.28, macro_var=0.05, ao_dist=0.2, ao_dark=0.18,
    )
    mat_felt = nm.make_metal_mat("Acoustic_Felt", "#181716", rough=0.94, metallic=0.0, bump_str=0.08)
    mat_bronze = nm.make_metal_mat("Anodized_Bronze", "#1D1B1A", rough=0.30, metallic=0.85, bump_str=0.02)
    mat_brass = nm.make_metal_mat("Brushed_Brass", "#C49E5A", rough=0.24, metallic=1.0, bump_str=0.03)
    mat_ceramic = nm.make_metal_mat("Matte_Stone_Ceramic", "#CFC2AE", rough=0.65, metallic=0.0, bump_str=0.06)
    mat_glass = nm.make_arch_glass("Window_Slider_Glass")

    # Clean Italian oatmeal linen upholstery (NO plaid grid!) + woven rug + terracotta accent cushions!
    mat_boucle = nm.make_pbr_mat(
        "Oatmeal_Linen_Sofa", tex_id="rough_linen", uv_scale=(3.6, 3.6),
        base_tint=(0.94, 0.89, 0.81), val_mult=1.06, sat_mult=0.68,
        rough_from=(0.3, 0.9), rough_to=(0.80, 0.95),
        normal_strength=0.52, macro_var=0.04, ao_dist=0.25, ao_dark=0.22,
        sheen=0.58, sheen_rough=0.55,
    )
    mat_rug = nm.make_pbr_mat(
        "Woven_Wool_Rug", tex_id="rough_linen", uv_scale=(4.2, 4.2),
        base_tint=(0.82, 0.76, 0.68), val_mult=0.92, sat_mult=0.72,
        rough_from=(0.3, 0.9), rough_to=(0.84, 0.96),
        normal_strength=0.65, macro_var=0.06, ao_dist=0.30, ao_dark=0.24,
        sheen=0.68, sheen_rough=0.58,
    )
    mat_pillow_cream = nm.make_pbr_mat(
        "Linen_Cream", tex_id="rough_linen", uv_scale=(3.5, 3.5),
        base_tint=(0.95, 0.90, 0.82), val_mult=1.08, sat_mult=0.70,
        rough_to=(0.80, 0.94), normal_strength=0.45, sheen=0.62, ao_dark=0.20,
    )
    mat_pillow_terra = nm.make_pbr_mat(
        "Linen_Terracotta", tex_id="rough_linen", uv_scale=(3.5, 3.5),
        base_tint=(0.56, 0.24, 0.14), val_mult=0.95, sat_mult=1.08,
        rough_to=(0.78, 0.94), normal_strength=0.45, sheen=0.62, ao_dark=0.22,
    )
    # Translucent sheer ivory linen curtain
    mat_sheer = bpy.data.materials.new("Sheer_Linen_Curtain")
    mat_sheer.use_nodes = True
    snt = mat_sheer.node_tree
    sbs = snt.nodes["Principled BSDF"]
    sbs.inputs["Base Color"].default_value = (*nm.hex_to_lin("#E8E1D4"), 1.0)
    sbs.inputs["Roughness"].default_value = 0.82
    sbs.inputs["Sheen Weight"].default_value = 0.65
    sbs.inputs["Alpha"].default_value = 0.72
    stran = snt.nodes.new("ShaderNodeBsdfTranslucent")
    stran.inputs["Color"].default_value = (*nm.hex_to_lin("#EDE7DC"), 1.0)
    smix = snt.nodes.new("ShaderNodeMixShader")
    smix.inputs["Fac"].default_value = 0.42
    snt.links.new(sbs.outputs["BSDF"], smix.inputs[1])
    snt.links.new(stran.outputs["BSDF"], smix.inputs[2])
    slp = snt.nodes.new("ShaderNodeLightPath")
    stsp = snt.nodes.new("ShaderNodeBsdfTransparent")
    stsp.inputs["Color"].default_value = (0.78, 0.78, 0.78, 1.0)
    smix2 = snt.nodes.new("ShaderNodeMixShader")
    snt.links.new(slp.outputs["Is Shadow Ray"], smix2.inputs["Fac"])
    snt.links.new(smix.outputs["Shader"], smix2.inputs[1])
    snt.links.new(stsp.outputs["BSDF"], smix2.inputs[2])
    snt.links.new(smix2.outputs["Shader"], snt.nodes["Material Output"].inputs["Surface"])

    # --- Architectural Shell (Room: X [-3.1..3.1], Y [-2.8..2.7], Z [0..3.15]) ---
    nm.make_box("Floor_Grout_Sub", (6.5, 5.8, 0.02), (0.0, -0.05, -0.014), mat=mat_grout, bevel_w=0.0, coll=coll)
    tile_sz = 1.18
    gap = 0.003
    for ix in range(-3, 4):
        for iy in range(-3, 3):
            cx = ix * (tile_sz + gap)
            cy = iy * (tile_sz + gap)
            if abs(cx) < 3.5 and -3.2 < cy < 3.2:
                ob = nm.make_box(f"FloorTile_{ix}_{iy}", (tile_sz, tile_sz, 0.018), (cx, cy, -0.009),
                                 mat=mat_floor, bevel_w=0.0022, bevel_seg=2, uv_scale=0.55, coll=coll)
                ox, oy = (ix * 0.37) % 1.0, (iy * 0.53) % 1.0
                for lp in ob.data.uv_layers.active.data:
                    lp.uv.x += ox; lp.uv.y += oy

    # Ceiling with 25mm architectural perimeter shadow gap + real recessed opening for cassette_4way
    cx_cas, cy_cas = -0.35, 0.72
    h_open = 0.435
    x_min, x_max = -3.05, 3.05
    y_min, y_max = -2.75, 2.65
    z_ceil = 3.15
    nm.make_box("Plenum_Slab", (6.4, 5.7, 0.08), (0, -0.05, z_ceil + 0.34), mat=mat_felt, bevel_w=0.0, coll=coll)
    nm.make_box("Ceil_Left", (cx_cas - h_open - x_min, y_max - y_min, 0.06),
                ((x_min + cx_cas - h_open) / 2, (y_min + y_max) / 2, z_ceil + 0.03), mat=mat_ceiling, bevel_w=0.003, coll=coll)
    nm.make_box("Ceil_Right", (x_max - (cx_cas + h_open), y_max - y_min, 0.06),
                ((cx_cas + h_open + x_max) / 2, (y_min + y_max) / 2, z_ceil + 0.03), mat=mat_ceiling, bevel_w=0.003, coll=coll)
    nm.make_box("Ceil_Front", (2 * h_open, cy_cas - h_open - y_min, 0.06),
                (cx_cas, (y_min + cy_cas - h_open) / 2, z_ceil + 0.03), mat=mat_ceiling, bevel_w=0.003, coll=coll)
    nm.make_box("Ceil_Back", (2 * h_open, y_max - (cy_cas + h_open), 0.06),
                (cx_cas, (cy_cas + h_open + y_max) / 2, z_ceil + 0.03), mat=mat_ceiling, bevel_w=0.003, coll=coll)

    # Back Wall (Y = +2.70), Right Wall (X = +3.10), Front Wall behind camera (Y = -2.95)
    nm.make_box("Wall_Back", (6.4, 0.16, 3.45), (0, 2.78, 1.65), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Wall_Right", (0.16, 5.9, 3.45), (3.18, -0.10, 1.65), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Wall_BehindCam", (6.4, 0.16, 3.45), (0, -3.05, 1.65), mat=mat_plaster, bevel_w=0.004, coll=coll)

    # Left Window Wall (X = -3.10) with giant floor-to-ceiling slider opening
    nm.make_box("Wall_Left_North", (0.22, 0.78, 3.45), (-3.18, 2.44, 1.65), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Wall_Left_South", (0.22, 1.45, 3.45), (-3.18, -2.38, 1.65), mat=mat_plaster, bevel_w=0.004, coll=coll)
    nm.make_box("Wall_Left_Header", (0.22, 3.74, 0.45), (-3.18, 0.20, 3.165), mat=mat_plaster, bevel_w=0.004, coll=coll)

    # Recessed architectural skirting (100mm x 14mm)
    nm.make_box("Skirt_Back", (6.2, 0.014, 0.095), (0, 2.693, 0.0475), mat=mat_plaster, bevel_w=0.002, coll=coll)
    nm.make_box("Skirt_Right", (0.014, 5.5, 0.095), (3.093, -0.05, 0.0475), mat=mat_plaster, bevel_w=0.002, coll=coll)

    # Architectural Window Frame (Anodized Bronze 3-panel slider + shadow-transparent glass + Light Portal!)
    nm.make_box("Win_TopRail", (0.12, 3.72, 0.05), (-3.12, 0.20, 2.92), mat=mat_bronze, bevel_w=0.003, coll=coll)
    nm.make_box("Win_BotRail", (0.12, 3.72, 0.03), (-3.12, 0.20, 0.015), mat=mat_bronze, bevel_w=0.002, coll=coll)
    for my in (-1.63, -0.40, 0.82, 2.03):
        nm.make_box(f"Win_Mullion_{my:.2f}", (0.065, 0.042, 2.90), (-3.12, my, 1.46), mat=mat_bronze, bevel_w=0.002, coll=coll)
    nm.make_box("Win_Glass", (0.012, 3.66, 2.86), (-3.14, 0.20, 1.46), mat=mat_glass, bevel_w=0.0, coll=coll)
    nm.add_window_portal("Window_Daylight_Portal", (-3.05, 0.20, 1.46), (2.86, 3.66), (0.0, math.radians(-90), 0.0), coll=coll)

    # Wave-pleated sheer linen curtains framing the window edges
    build_sheer_curtain(coll, "Curtain_North", -2.96, 1.44, 2.48, 0.01, 3.12, mat_sheer, waves=9, amp=0.048)
    build_sheer_curtain(coll, "Curtain_South", -2.96, -2.05, -1.25, 0.01, 3.12, mat_sheer, waves=7, amp=0.048)

    # --- Hero 3D Fluted Burma Teak Feature Wall (Back right, X: 0.65..2.98, Z: 0.095..3.04) ---
    nm.make_box("Flute_Backing", (2.36, 0.015, 2.94), (1.82, 2.692, 1.565), mat=mat_felt, bevel_w=0.0, coll=coll)
    n_slats = 46
    for i in range(n_slats):
        sx = 0.67 + i * (2.30 / (n_slats - 1))
        sl = nm.make_box(f"Teak_Slat_{i}", (0.028, 0.032, 2.93), (sx, 2.670, 1.565),
                         mat=mat_teak, bevel_w=0.003, bevel_seg=2, uv_scale=0.65, coll=coll)
        off = (i * 0.29) % 1.0
        for lp in sl.data.uv_layers.active.data:
            lp.uv.x += off
            lp.uv.y += (i * 0.17) % 1.0

    # Recessed 2700K architectural cove light strip washing down the teak flutes!
    cove_ld = bpy.data.lights.new("Teak_Cove_Wash", type="AREA")
    cove_ld.shape = "RECTANGLE"; cove_ld.size = 2.25; cove_ld.size_y = 0.045; cove_ld.energy = 38.0
    cove_ld.spread = math.radians(65)
    cove_ld.use_nodes = True
    cem = cove_ld.node_tree.nodes["Emission"]
    cbb = cove_ld.node_tree.nodes.new("ShaderNodeBlackbody"); cbb.inputs["Temperature"].default_value = 2700.0
    cove_ld.node_tree.links.new(cbb.outputs["Color"], cem.inputs["Color"])
    cove_ob = bpy.data.objects.new("Teak_Cove_Wash", cove_ld)
    cove_ob.location = (1.82, 2.60, 3.11); cove_ob.rotation_euler = (math.radians(-12), 0, 0)
    cove_ob.visible_camera = False
    coll.objects.link(cove_ob)

    # --- Real AVITOR `cassette_4way` + New-Method Cool Airflow FX ---
    build_cassette_4way(coll, loc=(cx_cas, cy_cas, z_ceil))
    build_cool_airflow_fx(coll, cassette_loc=(cx_cas, cy_cas, z_ceil))

    # --- Gallery Framed Art Diptych on Plaster Wall above Sofa ---
    build_framed_art(coll, "Gallery_Art_1", (-1.18, 2.695, 1.72), 0.72, 0.90,
                     os.path.join(nm.ART_DIR, "gallery_art_01.png"), mat_walnut)
    build_framed_art(coll, "Gallery_Art_2", (-0.30, 2.695, 1.72), 0.72, 0.90,
                     os.path.join(nm.ART_DIR, "gallery_art_02.png"), mat_walnut)

    # --- Furniture & Curated Styling ---
    nm.make_box("Area_Rug", (3.65, 2.65, 0.014), (-0.15, 0.55, 0.007), mat=mat_rug, bevel_w=0.006, bevel_seg=3, uv_scale=1.0, coll=coll)
    build_modern_sofa(coll, loc=(-0.55, 1.62, 0.014), rot_z_deg=0.0,
                      boucle_mat=mat_boucle, pillow_cream=mat_pillow_cream,
                      pillow_terra=mat_pillow_terra, wood_mat=mat_walnut)

    # Poly Haven CC0 Teak & Creased Leather Armchair
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "modern_arm_chair_01", "modern_arm_chair_01.blend"),
                          coll, "Armchair", loc=(1.35, 0.42, 0.0), rot_z_deg=-132.0, scale=1.08, ground_z=0.014)

    # Poly Haven Coffee Table + Stacked Hardcover Art Books + Ceramic & Brass Vases
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "modern_coffee_table_01", "modern_coffee_table_01.blend"),
                          coll, "CoffeeTable", loc=(-0.38, 0.35, 0.0), rot_z_deg=6.0, scale=1.18, ground_z=0.014)
    ct_top = 0.0
    for o in coll.objects:
        if o.name.startswith("CoffeeTable_") and o.type == "MESH":
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                if wc.z > ct_top: ct_top = wc.z
    # Two tasteful stacked minimalist hardcover architectural monographs on coffee table
    mat_bk1 = nm.make_metal_mat("ArtBook_Charcoal", "#2A2B2E", rough=0.78, metallic=0.0, bump_str=0.03)
    mat_bk2 = nm.make_metal_mat("ArtBook_Sand", "#C9B99F", rough=0.80, metallic=0.0, bump_str=0.03)
    nm.make_box("ArtBook_Bot", (0.30, 0.24, 0.026), (-0.64, 0.38, ct_top + 0.013), rot=(0, 0, math.radians(14)), mat=mat_bk1, bevel_w=0.002, coll=coll)
    nm.make_box("ArtBook_Top", (0.26, 0.21, 0.022), (-0.63, 0.38, ct_top + 0.037), rot=(0, 0, math.radians(22)), mat=mat_bk2, bevel_w=0.002, coll=coll)

    nm.append_blend_asset(os.path.join(nm.PH_MOD, "ceramic_vase_02", "ceramic_vase_02.blend"),
                          coll, "TableVase1", loc=(-0.12, 0.28, ct_top), rot_z_deg=0.0, scale=0.95, ground_z=ct_top)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "brass_vase_03", "brass_vase_03.blend"),
                          coll, "TableVase2", loc=(0.06, 0.42, ct_top), rot_z_deg=35.0, scale=0.85, ground_z=ct_top)

    # Side table + Ceramic Linen Practical Table Lamp (left of sofa)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "side_table_01", "side_table_01.blend"),
                          coll, "SideTable", loc=(-2.26, 1.58, 0.0), rot_z_deg=12.0, scale=1.05, ground_z=0.0)
    st_top = 0.56
    for o in coll.objects:
        if o.name.startswith("SideTable_") and o.type == "MESH":
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                if wc.z > st_top: st_top = wc.z
    build_table_lamp(coll, loc=(-2.26, 1.58, st_top), ceramic_mat=mat_ceramic, brass_mat=mat_brass)

    # Lush indoor plants
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "potted_plant_01", "potted_plant_01.blend"),
                          coll, "Plant_Corner", loc=(2.48, 2.08, 0.0), rot_z_deg=-35.0, scale=1.45, ground_z=0.0)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "potted_plant_02", "potted_plant_02.blend"),
                          coll, "Plant_Window", loc=(-2.42, -0.78, 0.0), rot_z_deg=42.0, scale=1.35, ground_z=0.0)

    # --- Exterior Veranda & Tropical Courtyard outside the Floor-to-Ceiling Window ---
    mat_paver = nm.make_pbr_mat("Veranda_Paver", tex_id="concrete_pavers_02", uv_scale=(0.5, 0.5),
                                base_tint=(0.76, 0.73, 0.69), val_mult=0.85, rough_to=(0.55, 0.85), normal_strength=0.4)
    mat_ext_wall = nm.make_pbr_mat("Garden_Wall", tex_id="beige_wall_001", uv_scale=(0.45, 0.45),
                                   base_tint=(0.86, 0.82, 0.76), val_mult=0.92, rough_to=(0.65, 0.90), normal_strength=0.35)
    nm.make_box("Veranda_Floor", (5.5, 10.0, 0.10), (-5.95, 0.5, -0.07), mat=mat_paver, bevel_w=0.005, coll=coll)
    nm.make_box("Veranda_Overhang", (2.4, 8.0, 0.16), (-4.4, 0.5, 3.22), mat=mat_plaster, bevel_w=0.005, coll=coll)
    nm.make_box("Garden_CompoundWall", (0.25, 14.0, 2.55), (-7.8, 0.5, 1.25), mat=mat_ext_wall, bevel_w=0.01, coll=coll)

    # Lush tropical trees & shrubs outside the slider (visible cleanly now that Sky_Window_Key is invisible to camera!)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "tree_small_02", "tree_small_02.blend"),
                          coll, "Ext_Tree1", loc=(-5.2, 1.45, 0.0), rot_z_deg=25.0, scale=1.35, ground_z=-0.02)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "shrub_01", "shrub_01.blend"),
                          coll, "Ext_Shrub1", loc=(-4.9, -0.25, 0.0), rot_z_deg=15.0, scale=1.45, ground_z=-0.02)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "shrub_02", "shrub_02.blend"),
                          coll, "Ext_Shrub2", loc=(-5.8, 0.65, 0.0), rot_z_deg=95.0, scale=1.50, ground_z=-0.02)
    gd_ld = bpy.data.lights.new("Garden_Uplight", type="SPOT")
    gd_ld.energy = 110.0; gd_ld.spot_size = math.radians(52); gd_ld.spot_blend = 0.65; gd_ld.shadow_soft_size = 0.15
    gd_ld.color = (1.0, 0.78, 0.48)
    gd_ob = bpy.data.objects.new("Garden_Uplight", gd_ld)
    gd_ob.location = (-4.8, 0.95, 0.08); gd_ob.rotation_euler = (math.radians(-148), math.radians(-18), 0)
    coll.objects.link(gd_ob)

    # --- Physical Recessed IES Ceiling Downlights (normalized 0.0025 IES scale) ---
    nm.add_recessed_downlight("DL_Art_1", (-1.18, 2.02, z_ceil), "downlight_36deg.ies", power=135.0, temp_k=2850, coll=coll)
    nm.add_recessed_downlight("DL_Art_2", (-0.30, 2.02, z_ceil), "downlight_36deg.ies", power=135.0, temp_k=2850, coll=coll)
    nm.add_recessed_downlight("DL_Table", (-0.30, 0.10, z_ceil), "downlight_55deg.ies", power=85.0, temp_k=2900, coll=coll)
    nm.add_recessed_downlight("DL_Chair", (1.42, 0.52, z_ceil), "downlight_55deg.ies", power=95.0, temp_k=2850, coll=coll)

    # --- World Sky: Cool Blue-Hour Mumbai Dusk pouring through the -X Slider ---
    hdri = os.path.join(REPO, "assets/library/polyhaven/hdri/evening_road_01_puresky_2k.hdr")
    nm.setup_hdri_world(sc, hdri, strength=0.95, rot_z_deg=118.0, tint=(0.76, 0.88, 1.12))

    # Subtle invisible sky-fill boost right outside glass (invisible to camera/glossy so real trees & sky show!)
    sky_ld = bpy.data.lights.new("Sky_Window_Key", type="AREA")
    sky_ld.shape = "RECTANGLE"; sky_ld.size = 2.6; sky_ld.size_y = 3.2; sky_ld.energy = 55.0
    sky_ld.spread = math.radians(105)
    sky_ld.use_nodes = True
    sbb = sky_ld.node_tree.nodes.new("ShaderNodeBlackbody"); sbb.inputs["Temperature"].default_value = 6800.0
    sky_ld.node_tree.links.new(sbb.outputs["Color"], sky_ld.node_tree.nodes["Emission"].inputs["Color"])
    sky_ob = bpy.data.objects.new("Sky_Window_Key", sky_ld)
    sky_ob.location = (-3.45, 0.20, 1.65); sky_ob.rotation_euler = (0.0, math.radians(-82), 0.0)
    sky_ob.visible_camera = False
    sky_ob.visible_glossy = False
    sky_ob.visible_transmission = False
    coll.objects.link(sky_ob)

    # --- Architectural Camera (23.5mm, clean full framing of cassette_4way + airflow + sofa + floor + window!) ---
    cam_d = bpy.data.cameras.new("Cam_Living")
    cam = bpy.data.objects.new("Cam_Living", cam_d)
    coll.objects.link(cam)
    sc.camera = cam
    cam.location = (1.92, -2.55, 1.32)
    nm.aim_camera(cam, target=(-0.42, 1.25, 1.54), lens_mm=23.5, fstop=4.5, focus_dist=3.8, shift_y=0.05)

    out_path = os.path.join(nm.RENDER_OUT, f"living_{mode}.png")
    sc.render.filepath = out_path
    if dry_run:
        print(f"DRY-RUN OK: living_{mode} -> {out_path}")
        return
    bpy.ops.render.render(write_still=True)
    nm.audit_frame(out_path, f"living_{mode}")
    print(f"RENDERED: {out_path}")


if __name__ == "__main__":
    m, dr = nm.parse_cli_args("draft")
    build_scene(m, dry_run=dr)
