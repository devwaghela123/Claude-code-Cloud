"""Shot 3: Enclosed Luxury Master Bathroom + Running Hot Rain Shower & Backlit Steam (New Method).
Fixes every flaw of Keynote v2 `after_bathroom.jpg`:
- Fully enclosed 4-wall architectural room (mirrors reflect warm fluted teak & honed stone, ZERO open sky!)
- Clean matte plaster ceiling (not stretched travertine) + recessed 25mm perimeter shadow gap
- Real bevelled honed travertine wall tiles (metric UVs + stretched mineral roughness)
- Real brushed-brass wall-mounted faucets, backlit halo mirrors, floating fluted teak vanity with toe-kick glow
- Frameless shadow-transparent glass shower partition + illuminated apothecary niche
- Real refractive falling hot-water streams (IOR 1.333) + glistening wet floor + backlit rising steam volume!

Run:
  /tmp/blender42/blender -b --python render_bathroom.py -- --mode draft
  /tmp/blender42/blender -b --python render_bathroom.py -- --mode final
"""
import math
import os
import random
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
AM_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
REPO = os.path.abspath(os.path.join(AM_DIR, ".."))
sys.path.insert(0, os.path.join(AM_DIR, "lib"))

import bpy
import bmesh
from mathutils import Vector
import new_method as nm


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = "draft"
    if "--mode" in argv:
        mode = argv[argv.index("--mode") + 1]
    return mode


def build_vessel_basin(coll, name, loc, mat_ceramic, mat_brass):
    """Sculpted thin-rim architectural oval/round ceramic vessel basin with brass pop-up drain."""
    prof = [
        (0.0, 0.008), (0.04, 0.008), (0.11, 0.012), (0.165, 0.032), (0.205, 0.075),
        (0.222, 0.135), (0.214, 0.140), (0.205, 0.134), (0.188, 0.078),
        (0.145, 0.036), (0.09, 0.022), (0.032, 0.018), (0.0, 0.018),
    ]
    bm = bmesh.new()
    segs = 64
    rings = []
    for r, z in prof:
        if r < 1e-5:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * 1.18 * math.cos(2 * math.pi * i / segs),
                                        r * 0.88 * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1: bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat_ceramic)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    coll.objects.link(ob)

    # Brushed-brass pop-up waste cap
    bm2 = bmesh.new()
    bmesh.ops.create_cone(bm2, cap_ends=True, cap_tris=False, segments=32, radius1=0.030, radius2=0.030, depth=0.008)
    me2 = bpy.data.meshes.new(name + "_drain")
    bm2.to_mesh(me2); bm2.free()
    for p in me2.polygons: p.use_smooth = True
    me2.materials.append(mat_brass)
    od = bpy.data.objects.new(name + "_drain", me2)
    od.location = (loc[0], loc[1], loc[2] + 0.022)
    coll.objects.link(od)
    return ob


def build_wall_faucet(coll, name, loc, mat_brass):
    """Minimalist luxury wall-mounted brushed-brass spout + mixer handle."""
    root = bpy.data.objects.new(name, None)
    root.location = loc
    coll.objects.link(root)

    def cyl(nm, r, h, pos, rot=(0, 0, 0)):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=r, radius2=r, depth=h)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(mat_brass)
        o = bpy.data.objects.new(nm, me); o.parent = root; o.location = pos; o.rotation_euler = rot
        b = o.modifiers.new("bev", "BEVEL"); b.width = 0.0015; b.segments = 2
        coll.objects.link(o)
        return o

    # Wall escutcheon backplate
    nm.make_box(name + "_plate", (0.19, 0.010, 0.068), (0, -0.005, 0), mat=mat_brass, bevel_w=0.003, coll=coll).parent = root
    # Spout tube projecting forward (-Y) 0.19m with downturned aerator tip
    cyl(name + "_spout", 0.011, 0.195, (-0.035, -0.10, 0.0), rot=(math.pi / 2, 0, 0))
    cyl(name + "_tip", 0.0105, 0.028, (-0.035, -0.192, -0.014), rot=(0, 0, 0))
    # Mixer cylinder + slim lever on right
    cyl(name + "_mixer", 0.020, 0.055, (0.055, -0.032, 0.0), rot=(math.pi / 2, 0, 0))
    cyl(name + "_lever", 0.0045, 0.075, (0.055, -0.054, 0.038), rot=(0, 0, 0))
    return root


def build_halo_mirror(coll, name, loc, r, mat_brass, mat_mirror):
    """Round brushed-brass framed mirror with real warm 2700K backlit LED wall halo."""
    root = bpy.data.objects.new(name, None)
    root.location = loc
    coll.objects.link(root)

    # Outer brushed-brass bezel ring (stands 26mm proud of wall so backlit halo spills cleanly!)
    bm = bmesh.new()
    segs = 72
    r_o, r_i = r + 0.012, r
    d = 0.032
    f1 = [bm.verts.new((r_o * math.cos(2 * math.pi * i / segs), -d, r_o * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
    f2 = [bm.verts.new((r_i * math.cos(2 * math.pi * i / segs), -d, r_i * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
    b1 = [bm.verts.new((r_o * math.cos(2 * math.pi * i / segs), -0.008, r_o * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
    b2 = [bm.verts.new((r_i * math.cos(2 * math.pi * i / segs), -0.008, r_i * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((f1[i], f1[j], f2[j], f2[i]))
        bm.faces.new((f1[i], b1[i], b1[j], f1[j]))
        bm.faces.new((f2[i], f2[j], b2[j], b2[i]))
        bm.faces.new((b1[i], b2[i], b2[j], b1[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_frame"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat_brass)
    o_fr = bpy.data.objects.new(name + "_frame", me); o_fr.parent = root; coll.objects.link(o_fr)

    # Mirror glass disc facing -Y
    bm2 = bmesh.new()
    bmesh.ops.create_circle(bm2, cap_ends=True, segments=72, radius=r)
    for v in bm2.verts:
        v.co = Vector((v.co.x, -d + 0.003, v.co.y))
    me2 = bpy.data.meshes.new(name + "_glass"); bm2.to_mesh(me2); bm2.free()
    me2.materials.append(mat_mirror)
    o_gl = bpy.data.objects.new(name + "_glass", me2); o_gl.parent = root; coll.objects.link(o_gl)

    # Warm backlit LED halo ring behind mirror throwing grazing glow onto travertine!
    halo_mat = bpy.data.materials.get("Mirror_Halo_LED")
    if halo_mat is None:
        halo_mat = bpy.data.materials.new("Mirror_Halo_LED")
        halo_mat.use_nodes = True
        b = halo_mat.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (1.0, 0.85, 0.62, 1.0)
        b.inputs["Emission Color"].default_value = (1.0, 0.74, 0.42, 1.0)
        b.inputs["Emission Strength"].default_value = 24.0
    bm3 = bmesh.new()
    r_h1, r_h2 = r - 0.015, r - 0.032
    h1 = [bm3.verts.new((r_h1 * math.cos(2 * math.pi * i / 48), -0.012, r_h1 * math.sin(2 * math.pi * i / 48))) for i in range(48)]
    h2 = [bm3.verts.new((r_h2 * math.cos(2 * math.pi * i / 48), -0.012, r_h2 * math.sin(2 * math.pi * i / 48))) for i in range(48)]
    for i in range(48):
        j = (i + 1) % 48
        bm3.faces.new((h1[i], h2[i], h2[j], h1[j]))
    me3 = bpy.data.meshes.new(name + "_halo"); bm3.to_mesh(me3); bm3.free()
    me3.materials.append(halo_mat)
    o_hl = bpy.data.objects.new(name + "_halo", me3); o_hl.parent = root; coll.objects.link(o_hl)
    return root


def build_rain_shower_and_steam(coll, head_loc, mat_brass, floor_z=0.0):
    """Hero ceiling rain shower head + REAL refractive falling hot water streams (IOR 1.333)
    + glistening droplets + warm backlit rising steam wisps (Principled Volume, Volume Bounces=0)!
    """
    hx, hy, hz = head_loc
    root = bpy.data.objects.new("Hero_RainShower", None)
    root.location = (hx, hy, 0.0)
    coll.objects.link(root)

    # Ceiling drop rod + ultra-slim 320mm brushed-brass rain head
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=0.013, radius2=0.013, depth=0.30)
    for v in bm.verts: v.co.z += hz + 0.15
    me = bpy.data.meshes.new("Shower_DropRod"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat_brass)
    o_rod = bpy.data.objects.new("Shower_DropRod", me); o_rod.parent = root; coll.objects.link(o_rod)

    bm2 = bmesh.new()
    bmesh.ops.create_cone(bm2, cap_ends=True, cap_tris=False, segments=64, radius1=0.165, radius2=0.165, depth=0.012)
    for v in bm2.verts: v.co.z += hz
    me2 = bpy.data.meshes.new("Shower_HeadDisc"); bm2.to_mesh(me2); bm2.free()
    for p in me2.polygons: p.use_smooth = True
    me2.materials.append(mat_brass)
    o_hd = bpy.data.objects.new("Shower_HeadDisc", me2); o_hd.parent = root
    bv = o_hd.modifiers.new("bev", "BEVEL"); bv.width = 0.002; bv.segments = 2
    coll.objects.link(o_hd)

    # --- Real Refractive Water Shader (IOR 1.333, glistening specular + shadow-transparent!) ---
    wmat = bpy.data.materials.new("HotWater_Streams")
    wmat.use_nodes = True
    nt = wmat.node_tree
    N, L = nt.nodes, nt.links
    bs = N["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.98, 0.99, 1.0, 1.0)
    bs.inputs["Roughness"].default_value = 0.018
    bs.inputs["IOR"].default_value = 1.333
    bs.inputs["Transmission Weight"].default_value = 1.0
    bs.inputs["Coat Weight"].default_value = 0.65
    bs.inputs["Coat Roughness"].default_value = 0.01

    lp = N.new("ShaderNodeLightPath")
    tr = N.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.97, 0.98, 0.99, 1.0)
    mix = N.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    L.new(bs.outputs["BSDF"], mix.inputs[1])
    L.new(tr.outputs["BSDF"], mix.inputs[2])
    L.new(mix.outputs["Shader"], N["Material Output"].inputs["Surface"])

    # --- 72 Organic Falling Water Streams + Elongated Glistening Droplets ---
    rng = random.Random(77)
    bm_w = bmesh.new()
    rings_def = [(0.025, 6), (0.062, 12), (0.100, 18), (0.138, 24)]
    for rad, cnt in rings_def:
        for k in range(cnt):
            ang = 2 * math.pi * k / cnt + rng.uniform(-0.08, 0.08)
            x0 = rad * math.cos(ang)
            y0 = rad * math.sin(ang)
            # Slight outward fan as water falls from head (hz) to floor_z
            fan = 1.0 + 0.58 * (rad / 0.14)
            # Break each stream into realistic shimmering unbroken upper jet + lower elongated droplet streaks
            z_break = rng.uniform(hz - 1.15, hz - 0.65)
            segs_s = 12
            r_jet = rng.uniform(0.0014, 0.0021)
            prev_ring = None
            for i in range(segs_s + 1):
                t = i / segs_s
                z = (hz - 0.008) * (1 - t) + z_break * t
                s = 1.0 + (fan - 1.0) * ((hz - z) / hz)
                # Subtle organic ripple along jet
                rr = r_jet * (0.85 + 0.35 * math.sin(t * 22.0 + k))
                cx = x0 * s + 0.003 * math.sin(t * 9.0 + k)
                cy = y0 * s + 0.003 * math.cos(t * 9.0 + k)
                ring = [bm_w.verts.new((cx + rr * math.cos(2 * math.pi * j / 6),
                                        cy + rr * math.sin(2 * math.pi * j / 6), z)) for j in range(6)]
                if prev_ring is not None:
                    for j in range(6):
                        j2 = (j + 1) % 6
                        f = bm_w.faces.new((prev_ring[j], prev_ring[j2], ring[j2], ring[j]))
                        f.smooth = True
                prev_ring = ring

            # Lower elongated glistening droplets falling from z_break down to floor_z
            for d_i in range(6):
                zd = rng.uniform(floor_z + 0.04, z_break)
                s = 1.0 + (fan - 1.0) * ((hz - zd) / hz)
                cx = x0 * s + rng.uniform(-0.012, 0.012)
                cy = y0 * s + rng.uniform(-0.012, 0.012)
                rd = rng.uniform(0.0018, 0.0032)
                ret = bmesh.ops.create_icosphere(bm_w, subdivisions=1, radius=rd)
                for v in ret["verts"]:
                    # Stretch vertically into realistic fast-falling droplet streak!
                    v.co.z *= rng.uniform(3.2, 5.8)
                    v.co += Vector((cx, cy, zd))

    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    me_w = bpy.data.meshes.new("Shower_WaterStreams")
    bm_w.to_mesh(me_w); bm_w.free()
    for p in me_w.polygons: p.use_smooth = True
    me_w.materials.append(wmat)
    o_w = bpy.data.objects.new("Shower_WaterStreams", me_w)
    o_w.parent = root
    coll.objects.link(o_w)

    # --- Warm Backlit Rising Steam Wisps (Principled Volume, Volume Bounces=0!) ---
    smat = bpy.data.materials.new("HotShower_Steam_Vol")
    smat.use_nodes = True
    snt = smat.node_tree
    SN, SL = snt.nodes, snt.links
    SN.clear()
    sout = SN.new("ShaderNodeOutputMaterial")
    vol = SN.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (1.0, 0.96, 0.91, 1.0)
    vol.inputs["Anisotropy"].default_value = 0.66   # crisp warm forward-scattered backlight glow!
    vol.inputs["Emission Color"].default_value = (1.0, 0.92, 0.82, 1.0)
    vol.inputs["Emission Strength"].default_value = 0.012

    tc = SN.new("ShaderNodeTexCoord")
    sep = SN.new("ShaderNodeSeparateXYZ")
    SL.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # Soft horizontal radial falloff from box center (0.5, 0.5)
    def bell_1d(sock):
        m = SN.new("ShaderNodeMath"); m.operation = "MULTIPLY_ADD"; m.inputs[1].default_value = 2.0; m.inputs[2].default_value = -1.0
        SL.new(sock, m.inputs[0])
        sq = SN.new("ShaderNodeMath"); sq.operation = "POWER"; sq.inputs[1].default_value = 2.0
        SL.new(m.outputs["Value"], sq.inputs[0])
        sub = SN.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[0].default_value = 1.0; sub.use_clamp = True
        SL.new(sq.outputs["Value"], sub.inputs[1])
        pw = SN.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6
        SL.new(sub.outputs["Value"], pw.inputs[0])
        return pw.outputs["Value"]

    bx = bell_1d(sep.outputs["X"])
    by = bell_1d(sep.outputs["Y"])

    # Vertical steam gradient: denser near warm splash zone & mid-height, dissipates gently near ceiling
    rz = SN.new("ShaderNodeValToRGB")
    rz.color_ramp.interpolation = "EASE"
    ez = rz.color_ramp.elements
    ez[0].position = 0.0; ez[0].color = (0.0, 0.0, 0.0, 1.0)
    ez[1].position = 1.0; ez[1].color = (0.0, 0.0, 0.0, 1.0)
    e1 = rz.color_ramp.elements.new(0.18); e1.color = (0.95, 0.95, 0.95, 1.0)
    e2 = rz.color_ramp.elements.new(0.55); e2.color = (0.68, 0.68, 0.68, 1.0)
    e3 = rz.color_ramp.elements.new(0.84); e3.color = (0.22, 0.22, 0.22, 1.0)
    SL.new(sep.outputs["Z"], rz.inputs["Fac"])

    # Billowing rising curled wisps (stretched vertically in Z)
    mp = SN.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (3.6, 3.6, 1.6)
    SL.new(tc.outputs["Generated"], mp.inputs["Vector"])

    nz = SN.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.8
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.58
    nz.inputs["Distortion"].default_value = 0.85
    SL.new(mp.outputs["Vector"], nz.inputs["Vector"])

    nr = SN.new("ShaderNodeMapRange"); nr.clamp = True
    nr.inputs["From Min"].default_value = 0.42
    nr.inputs["From Max"].default_value = 0.78
    nr.inputs["To Min"].default_value = 0.0
    nr.inputs["To Max"].default_value = 1.0
    SL.new(nz.outputs["Fac"], nr.inputs["Value"])

    m1 = SN.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; SL.new(bx, m1.inputs[0]); SL.new(by, m1.inputs[1])
    m2 = SN.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; SL.new(m1.outputs["Value"], m2.inputs[0]); SL.new(rz.outputs["Color"], m2.inputs[1])
    m3 = SN.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; SL.new(m2.outputs["Value"], m3.inputs[0]); SL.new(nr.outputs["Result"], m3.inputs[1])
    dens = SN.new("ShaderNodeMath"); dens.operation = "MULTIPLY"; dens.inputs[1].default_value = 2.4
    SL.new(m3.outputs["Value"], dens.inputs[0])
    em_st = SN.new("ShaderNodeMath"); em_st.operation = "MULTIPLY"; em_st.inputs[1].default_value = 0.16
    SL.new(m3.outputs["Value"], em_st.inputs[0])
    SL.new(dens.outputs["Value"], vol.inputs["Density"])
    SL.new(em_st.outputs["Value"], vol.inputs["Emission Strength"])
    SL.new(vol.outputs["Volume"], sout.inputs["Volume"])

    # Volume domain enclosing the shower zone (floor to just above head)
    st_ob = nm.make_box("Shower_Steam_Domain", (1.12, 1.15, 2.38), (hx, hy, 1.22), mat=smat, bevel_w=0.0, coll=coll)
    st_ob.visible_diffuse = False
    st_ob.visible_shadow = False
    return root


def build_apothecary_bottle(coll, name, loc, h, r, mat_amber, mat_brass, mat_label):
    """Minimalist spa amber-glass pump bottle inside illuminated shower niche."""
    root = bpy.data.objects.new(name, None)
    root.location = loc
    coll.objects.link(root)

    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=r, radius2=r, depth=h)
    for v in bm.verts: v.co.z += h / 2
    me = bpy.data.meshes.new(name + "_body"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat_amber)
    ob = bpy.data.objects.new(name + "_body", me); ob.parent = root
    bv = ob.modifiers.new("b", "BEVEL"); bv.width = 0.004; bv.segments = 2
    coll.objects.link(ob)

    bm_l = bmesh.new()
    bmesh.ops.create_cone(bm_l, cap_ends=False, segments=28, radius1=r + 0.0005, radius2=r + 0.0005, depth=h * 0.44)
    for v in bm_l.verts: v.co.z += h * 0.52
    me_l = bpy.data.meshes.new(name + "_lbl"); bm_l.to_mesh(me_l); bm_l.free()
    for p in me_l.polygons: p.use_smooth = True
    me_l.materials.append(mat_label)
    ol = bpy.data.objects.new(name + "_lbl", me_l); ol.parent = root; coll.objects.link(ol)

    nm.make_box(name + "_pump", (0.016, 0.016, 0.036), (0, 0, h + 0.018), mat=mat_brass, bevel_w=0.004, coll=coll).parent = root
    nm.make_box(name + "_noz", (0.008, 0.038, 0.007), (0, -0.016, h + 0.034), mat=mat_brass, bevel_w=0.002, coll=coll).parent = root
    return root


def build_scene(mode="draft", dry_run=False):
    sc = nm.reset_scene()
    res, spp, adapt = nm.mode_settings(mode, spp_check=10, spp_draft=24, spp_final=32, spp_1080p=80)
    nm.setup_cycles(sc, res=res, samples=spp, adaptive=adapt,
                    volume_bounces=0, diffuse_bounces=5, glossy_bounces=4, trans_bounces=6,
                    use_guiding=True, exposure=0.85)
    nm.setup_compositor(sc, bloom_thresh=1.25, bloom_mix=-0.85, dispersion=0.0010, vignette=0.14)

    coll = sc.collection

    # --- Materials ---
    mat_travertine = nm.make_pbr_mat(
        "Spa_Honed_Travertine", tex_id="marble_01", uv_scale=(0.55, 0.55),
        base_tint=(0.96, 0.90, 0.82), val_mult=0.92, sat_mult=0.88,
        rough_from=(0.12, 0.85), rough_to=(0.20, 0.44), normal_strength=0.24,
        macro_var=0.055, macro_scale=0.38, ao_dist=0.32, ao_dark=0.22,
    )
    # Wet dark glistening basalt-travertine inside the running hot shower (makes water & backlit steam POP!)
    mat_travertine_wet = nm.make_pbr_mat(
        "Spa_Wet_Travertine", tex_id="marble_01", uv_scale=(0.55, 0.55),
        base_tint=(0.48, 0.44, 0.39), val_mult=0.68, sat_mult=0.82,
        rough_from=(0.10, 0.85), rough_to=(0.04, 0.14), normal_strength=0.30,
        macro_var=0.07, ao_dist=0.30, ao_dark=0.26, coat=0.88, coat_rough=0.04,
    )
    mat_ceiling = nm.make_pbr_mat(
        "Bath_Ceiling_Plaster", tex_id="plaster_grey_04", uv_scale=(0.5, 0.5),
        base_tint=(1.0, 0.975, 0.935), val_mult=1.62, sat_mult=0.55,
        rough_to=(0.68, 0.88), normal_strength=0.12, macro_var=0.035, ao_dark=0.14,
    )
    mat_pietra = nm.make_pbr_mat(
        "Pietra_Grey_Counter", tex_id="marble_01", uv_scale=(0.75, 0.75),
        base_tint=(0.24, 0.23, 0.22), val_mult=0.60, sat_mult=0.35,
        rough_from=(0.10, 0.85), rough_to=(0.14, 0.30), normal_strength=0.18,
        coat=0.25, coat_rough=0.12, ao_dark=0.20,
    )
    mat_teak = nm.make_pbr_mat(
        "Spa_Fluted_Teak", tex_id="oak_veneer_01", uv_scale=(0.8, 0.5),
        base_tint=(0.72, 0.42, 0.24), val_mult=0.90, sat_mult=1.15,
        rough_to=(0.26, 0.46), normal_strength=0.32, macro_var=0.06, ao_dark=0.22,
    )
    mat_brass = nm.make_metal_mat("Spa_Brushed_Brass", "#C8A35C", rough=0.22, metallic=1.0, bump_str=0.025)
    mat_ceramic = nm.make_metal_mat("Basin_Porcelain", "#F2EFE9", rough=0.10, metallic=0.0, bump_str=0.005)
    mat_ceramic.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.55
    mat_glass = nm.make_arch_glass("Shower_Frameless_Glass", tint=(0.95, 0.99, 0.98), rough=0.01)
    mat_mirror = nm.make_metal_mat("Spa_Mirror", "#F4F6F8", rough=0.004, metallic=1.0, bump_str=0.0)
    mat_grout = nm.make_metal_mat("Spa_Grout", "#6F675C", rough=0.88, metallic=0.0, bump_str=0.04)
    mat_towel = nm.make_pbr_mat("Spa_Towel", tex_id="wool_boucle", uv_scale=(4.0, 4.0),
                                base_tint=(0.98, 0.95, 0.90), val_mult=1.35, rough_to=(0.85, 0.96),
                                normal_strength=0.65, sheen=0.72, ao_dark=0.18)
    mat_amber = bpy.data.materials.new("Apothecary_Amber")
    mat_amber.use_nodes = True
    ab = mat_amber.node_tree.nodes["Principled BSDF"]
    ab.inputs["Base Color"].default_value = (0.36, 0.12, 0.03, 1.0)
    ab.inputs["Roughness"].default_value = 0.08
    ab.inputs["Transmission Weight"].default_value = 0.65
    ab.inputs["IOR"].default_value = 1.52
    mat_lbl = nm.make_metal_mat("Apothecary_Label", "#EBE5D8", rough=0.75, metallic=0.0, bump_str=0.02)

    # --- Fully Enclosed 4-Wall Bathroom Shell (X: -2.05..1.85, Y: -2.0..1.72, Z: 0.0..2.85) ---
    # Main dry floor + wet recessed shower floor (X: 0.55..1.85, Y: 0.45..1.72)
    nm.make_box("Floor_Dry", (2.65, 3.85, 0.08), (-0.75, -0.14, -0.04), mat=mat_travertine, bevel_w=0.004, coll=coll)
    nm.make_box("Floor_Dry_FrontRight", (1.35, 2.50, 0.08), (1.22, -0.82, -0.04), mat=mat_travertine, bevel_w=0.004, coll=coll)
    nm.make_box("Floor_Wet_Shower", (1.32, 1.32, 0.08), (1.20, 1.08, -0.045), mat=mat_travertine_wet, bevel_w=0.004, coll=coll)
    # Recessed brass linear shower drain
    nm.make_box("Shower_Drain", (1.10, 0.065, 0.010), (1.20, 1.62, -0.002), mat=mat_brass, bevel_w=0.002, coll=coll)

    # Back Wall (Y = +1.72) tiled in bevelled travertine slabs (real stone architecture, zero Z-fighting!)
    nm.make_box("Wall_Back_Grout", (4.1, 0.14, 3.05), (-0.1, 1.79, 1.48), mat=mat_grout, bevel_w=0.0, coll=coll)
    for ix in range(5):
        for iz in range(5):
            tw, th = 0.78, 0.57
            cx = -1.66 + ix * (tw + 0.003)
            cz = 0.285 + iz * (th + 0.003)
            # Wet glossy travertine inside shower zone (x > 0.52)
            m_use = mat_travertine_wet if cx > 0.52 else mat_travertine
            ob = nm.make_box(f"BackTile_{ix}_{iz}", (tw, 0.022, th), (cx, 1.712, cz),
                             mat=m_use, bevel_w=0.002, bevel_seg=2, uv_scale=0.55, coll=coll)
            for lp in ob.data.uv_layers.active.data:
                lp.uv.x += (ix * 0.41) % 1.0; lp.uv.y += (iz * 0.29) % 1.0

    # Left Wall (X = -2.05) + Right Shower Wall (X = +1.85) with recessed illuminated niche!
    nm.make_box("Wall_Left", (0.16, 3.9, 3.05), (-2.12, -0.14, 1.48), mat=mat_travertine, bevel_w=0.004, coll=coll)
    # Right Wall built around recessed shower niche (Y: 0.72..1.44, Z: 1.05..1.45, depth 0.12m)
    nm.make_box("Wall_Right_Below", (0.24, 3.9, 1.05), (1.96, -0.14, 0.525), mat=mat_travertine_wet, bevel_w=0.003, coll=coll)
    nm.make_box("Wall_Right_Above", (0.24, 3.9, 1.55), (1.96, -0.14, 2.225), mat=mat_travertine_wet, bevel_w=0.003, coll=coll)
    nm.make_box("Wall_Right_Front", (0.24, 2.82, 0.40), (1.96, -0.69, 1.25), mat=mat_travertine_wet, bevel_w=0.003, coll=coll)
    nm.make_box("Wall_Right_Back", (0.24, 0.36, 0.40), (1.96, 1.62, 1.25), mat=mat_travertine_wet, bevel_w=0.003, coll=coll)
    nm.make_box("Niche_Back", (0.06, 0.74, 0.42), (2.01, 1.08, 1.25), mat=mat_pietra, bevel_w=0.002, coll=coll)
    nm.make_box("Niche_Trim_Bot", (0.14, 0.73, 0.014), (1.91, 1.08, 1.054), mat=mat_pietra, bevel_w=0.002, coll=coll)
    # Warm 2700K LED strip recessed at top of shower niche!
    n_ld = bpy.data.lights.new("Niche_LED", type="AREA")
    n_ld.shape = "RECTANGLE"; n_ld.size = 0.04; n_ld.size_y = 0.66; n_ld.energy = 14.0
    n_ld.color = (1.0, 0.76, 0.45)
    n_ob = bpy.data.objects.new("Niche_LED", n_ld)
    n_ob.location = (1.92, 1.08, 1.435); coll.objects.link(n_ob)
    # 3 Spa amber-glass apothecary pump bottles inside the niche!
    for bi, by in enumerate((0.88, 1.08, 1.28)):
        build_apothecary_bottle(coll, f"Bottle_{bi}", (1.92, by, 1.062), 0.155 + 0.012 * (bi == 1), 0.032,
                                mat_amber, mat_brass, mat_lbl)

    # Opposite Wall behind camera (Y = -2.02) — ENCLOSES THE ROOM so mirrors reflect real architecture, NEVER open sky!
    nm.make_box("Wall_BehindCam", (4.1, 0.16, 3.05), (-0.1, -2.06, 1.48), mat=mat_travertine, bevel_w=0.004, coll=coll)
    # Warm fluted teak accent panel on opposite wall (looks gorgeous reflected softly in the round brass mirrors!)
    for i in range(28):
        sx = -1.75 + i * 0.065
        nm.make_box(f"BackRefl_Slat_{i}", (0.032, 0.025, 2.72), (sx, -1.96, 1.38), mat=mat_teak, bevel_w=0.002, coll=coll)
    # Frosted clerestory dusk window high on left wall (cool 6000K blue-hour ambient fill contrasting warm interior!)
    frost_mat = bpy.data.materials.new("Frosted_Dusk_Clerestory")
    frost_mat.use_nodes = True
    fb = frost_mat.node_tree.nodes["Principled BSDF"]
    fb.inputs["Base Color"].default_value = (0.68, 0.80, 0.96, 1.0)
    fb.inputs["Emission Color"].default_value = (0.58, 0.76, 1.0, 1.0)
    fb.inputs["Emission Strength"].default_value = 3.2
    nm.make_box("Clerestory_Frame", (0.06, 1.55, 0.56), (-2.02, -0.35, 2.38), mat=mat_brass, bevel_w=0.003, coll=coll)
    nm.make_box("Clerestory_Glass", (0.02, 1.48, 0.48), (-2.01, -0.35, 2.38), mat=frost_mat, bevel_w=0.0, coll=coll)
    cl_ld = bpy.data.lights.new("Clerestory_CoolFill", type="AREA")
    cl_ld.shape = "RECTANGLE"; cl_ld.size = 0.46; cl_ld.size_y = 1.42; cl_ld.energy = 42.0
    cl_ld.use_nodes = True
    cl_bb = cl_ld.node_tree.nodes.new("ShaderNodeBlackbody"); cl_bb.inputs["Temperature"].default_value = 6200.0
    cl_ld.node_tree.links.new(cl_bb.outputs["Color"], cl_ld.node_tree.nodes["Emission"].inputs["Color"])
    cl_ob = bpy.data.objects.new("Clerestory_CoolFill", cl_ld)
    cl_ob.location = (-1.96, -0.35, 2.38); cl_ob.rotation_euler = (0, math.radians(-90), 0)
    coll.objects.link(cl_ob)

    # Clean matte warm plaster ceiling with 25mm architectural shadow cove around edges!
    nm.make_box("Ceil_Backing", (4.2, 4.0, 0.08), (-0.1, -0.14, 2.94), mat=mat_pietra, bevel_w=0.0, coll=coll)
    nm.make_box("Bath_Ceiling", (3.82, 3.68, 0.06), (-0.1, -0.14, 2.88), mat=mat_ceiling, bevel_w=0.003, coll=coll)

    # --- Hero Floating Double Vanity (X = -0.82, Y = 1.38) ---
    vx = -0.82
    nm.make_box("Vanity_Body", (1.84, 0.54, 0.48), (vx, 1.41, 0.54), mat=mat_teak, bevel_w=0.004, coll=coll)
    # Fluted drawer front slats on vanity
    for i in range(38):
        fx = (vx - 0.89) + i * (1.78 / 37)
        nm.make_box(f"Vanity_Flute_{i}", (0.024, 0.016, 0.45), (fx, 1.132, 0.54), mat=mat_teak, bevel_w=0.002, coll=coll)
    # Bevelled Pietra Grey marble countertop
    nm.make_box("Vanity_Top", (1.88, 0.58, 0.036), (vx, 1.40, 0.798), mat=mat_pietra, bevel_w=0.004, coll=coll)
    # Warm 2700K under-vanity floating toe-kick LED!
    tk_ld = bpy.data.lights.new("Vanity_ToeKick_LED", type="AREA")
    tk_ld.shape = "RECTANGLE"; tk_ld.size = 1.65; tk_ld.size_y = 0.08; tk_ld.energy = 24.0
    tk_ld.color = (1.0, 0.74, 0.42)
    tk_ob = bpy.data.objects.new("Vanity_ToeKick_LED", tk_ld)
    tk_ob.location = (vx, 1.24, 0.285); coll.objects.link(tk_ob)

    # 2 Ceramic Vessel Basins + 2 Wall-Mounted Brushed-Brass Faucets + 2 Round Halo Mirrors!
    for idx, bx in enumerate((-1.30, -0.34)):
        build_vessel_basin(coll, f"Basin_{idx}", (bx, 1.38, 0.816), mat_ceramic, mat_brass)
        build_wall_faucet(coll, f"Faucet_{idx}", (bx, 1.70, 1.07), mat_brass)
        build_halo_mirror(coll, f"Mirror_{idx}", (bx, 1.70, 1.62), 0.36, mat_brass, mat_mirror)

    # Styling on vanity: rolled white spa towels + soap dispenser + ceramic vase!
    for ti, (tx, tz) in enumerate(((-0.82, 0.856), (-0.74, 0.856), (-0.78, 0.916))):
        bm_t = bmesh.new()
        bmesh.ops.create_cone(bm_t, cap_ends=True, cap_tris=False, segments=28, radius1=0.038, radius2=0.038, depth=0.22)
        me_t = bpy.data.meshes.new(f"Towel_{ti}"); bm_t.to_mesh(me_t); bm_t.free()
        for p in me_t.polygons: p.use_smooth = True
        me_t.materials.append(mat_towel)
        ot = bpy.data.objects.new(f"Towel_{ti}", me_t)
        ot.location = (tx, 1.42, tz); ot.rotation_euler = (math.pi / 2, 0, math.radians(6))
        coll.objects.link(ot)
    build_apothecary_bottle(coll, "Vanity_Soap", (-1.62, 1.46, 0.816), 0.135, 0.030, mat_amber, mat_brass, mat_lbl)
    nm.append_blend_asset(os.path.join(nm.PH_MOD, "ceramic_vase_02", "ceramic_vase_02.blend"),
                          coll, "Bath_Vase", loc=(0.02, 1.48, 0.816), rot_z_deg=25.0, scale=0.72, ground_z=0.816)

    # --- Hero Frameless Architectural Glass Shower Partition (Crystal clear + Brass hardware!) ---
    gx = 0.56
    nm.make_box("Shower_Glass_Panel", (0.012, 1.24, 2.38), (gx, 1.08, 1.19), mat=mat_glass, bevel_w=0.001, coll=coll)
    # Slim brushed-brass wall & floor U-channels + top stabilizer rod
    nm.make_box("Shower_Chan_Back", (0.022, 0.022, 2.38), (gx, 1.69, 1.19), mat=mat_brass, bevel_w=0.002, coll=coll)
    nm.make_box("Shower_Chan_Floor", (0.022, 1.24, 0.016), (gx, 1.08, 0.008), mat=mat_brass, bevel_w=0.002, coll=coll)
    nm.make_box("Shower_TopBar", (1.28, 0.018, 0.018), (1.20, 0.46, 2.37), mat=mat_brass, bevel_w=0.002, coll=coll)

    # Thermostatic brushed-brass shower mixer on back shower wall
    nm.make_box("Shower_MixerPlate", (0.14, 0.012, 0.24), (1.20, 1.695, 1.16), mat=mat_brass, bevel_w=0.003, coll=coll)
    for kz in (1.10, 1.22):
        nm.make_box(f"Shower_Knob_{kz}", (0.038, 0.048, 0.038), (1.20, 1.668, kz), mat=mat_brass, bevel_w=0.008, coll=coll)

    # --- Hero Rain Shower + Real Refractive Hot Water Streams + Warm Backlit Rising Steam! ---
    build_rain_shower_and_steam(coll, head_loc=(1.20, 1.12, 2.48), mat_brass=mat_brass, floor_z=-0.005)

    # --- Physical Recessed IES Ceiling Downlights (normalized 0.0025 IES scale!) ---
    nm.add_recessed_downlight("DL_Shower_Backlight", (1.28, 1.32, 2.85), "downlight_36deg.ies", power=340.0, temp_k=2950, coll=coll)
    nm.add_recessed_downlight("DL_Vanity_L", (-1.30, 1.12, 2.85), "downlight_55deg.ies", power=140.0, temp_k=2850, coll=coll)
    nm.add_recessed_downlight("DL_Vanity_R", (-0.34, 1.12, 2.85), "downlight_55deg.ies", power=140.0, temp_k=2850, coll=coll)
    nm.add_recessed_downlight("DL_Center", (-0.15, -0.35, 2.85), "downlight_55deg.ies", power=85.0, temp_k=2900, coll=coll)

    # Subtle neutral warm world fallback (room is 100% enclosed so world only affects refractions if any)
    w = bpy.data.worlds.new("Bath_World")
    sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.04, 0.05, 0.06, 1.0)

    # --- Architectural Camera (28mm, level eye-height 1.38m showing BOTH double vanity + steaming glass rain shower!) ---
    cam_d = bpy.data.cameras.new("Cam_Bathroom")
    cam = bpy.data.objects.new("Cam_Bathroom", cam_d)
    coll.objects.link(cam)
    sc.camera = cam
    cam.location = (-0.52, -1.68, 1.38)
    nm.aim_camera(cam, target=(0.12, 1.32, 1.34), lens_mm=27.0, fstop=4.0, focus_dist=3.05, shift_y=0.02)

    out_path = os.path.join(nm.RENDER_OUT, f"bathroom_{mode}.png")
    sc.render.filepath = out_path
    if dry_run:
        print(f"DRY-RUN OK: bathroom_{mode} -> {out_path}")
        return
    bpy.ops.render.render(write_still=True)
    nm.audit_frame(out_path, f"bathroom_{mode}")
    print(f"RENDERED: {out_path}")


if __name__ == "__main__":
    m, dr = nm.parse_cli_args("draft")
    build_scene(m, dry_run=dr)
