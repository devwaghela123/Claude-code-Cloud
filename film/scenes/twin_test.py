"""Film 01 "The Twin Test": two identical mixed-use towers (shops + offices below, flats above).
Left tower: split ACs on every balcony and window ledge. Right tower: AVITORs in the service shaft.

python twin_test.py -- <out_dir> twin_plates.json <res_pct> <samples>      env: ASSETS (Poly Haven skies in $ASSETS/hdri)
Teaser settings: 75 % (1440x810), 32 samples: 8 plates + 2 x-ray layers in ~5.5 min on 4 CPU cores.
Builds the set once, then renders each plate listed in plates.json (sky, sun azimuth, which window groups are lit),
plus the two x-ray layers and a screen-space map (anchors.json) for the compositor.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
import bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import kit

OUT, PLATES = sys.argv[-4], sys.argv[-3]
RES, SAMPLES = int(sys.argv[-2]), int(sys.argv[-1])
A = os.environ["ASSETS"]
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.5, metal=0.0, emit=None, estr=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    return m


def plaster(name, color, streaks=True):
    """Painted plaster with soft colour variation and faint rain streaks under every ledge."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.5, 2.5, 0.12) if streaks else (1, 1, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (color[0] * 0.80, color[1] * 0.79, color[2] * 0.77, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*color, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    return m


def glass(name, tint=(0.55, 0.62, 0.66), refl=0.9):
    """Window glass: fresnel reflection over a see-through layer, so the room behind shows."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.02
    gl.inputs["Color"].default_value = (refl, refl, refl, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1)
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = 0.25
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fresnel"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def hazed(name, color, emit_cells=False):
    """Distant city: plaster that fades into the haze colour with distance; lit window grid at night."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (*color, 1)
    if emit_cells:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Brick Width"].default_value = 3.0
        br.inputs["Row Height"].default_value = 3.2
        br.inputs["Mortar Size"].default_value = 0.9
        br.offset = 0.0
        br.inputs["Color1"].default_value = (0.07, 0.07, 0.08, 1)
        br.inputs["Color2"].default_value = (0.12, 0.12, 0.13, 1)
        br.inputs["Mortar"].default_value = (*color, 1)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        cmb = nt.nodes.new("ShaderNodeCombineXYZ")
        add = nt.nodes.new("ShaderNodeMath")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], add.inputs[0])
        nt.links.new(sep.outputs["Y"], add.inputs[1])
        nt.links.new(add.outputs["Value"], cmb.inputs["X"])
        nt.links.new(sep.outputs["Z"], cmb.inputs["Y"])
        nt.links.new(cmb.outputs["Vector"], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], df.inputs["Color"])
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (1.0, 0.72, 0.42, 1)
        em.name = "city_lights"
        em.inputs["Strength"].default_value = 0.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
        ramp.color_ramp.elements[1].position = 0.5
        ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        rnd = nt.nodes.new("ShaderNodeTexWhiteNoise")
        rnd.noise_dimensions = "2D"
        nt.links.new(cmb.outputs["Vector"], rnd.inputs["Vector"])
        msk = nt.nodes.new("ShaderNodeMath")
        msk.operation = "MULTIPLY"
        nt.links.new(br.outputs["Fac"], msk.inputs[0])  # Fac = 0 on bricks (windows), 1 on mortar
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(br.outputs["Fac"], inv.inputs[1])
        nt.links.new(rnd.outputs["Value"], ramp.inputs["Fac"])
        on = nt.nodes.new("ShaderNodeMath")
        on.operation = "MULTIPLY"
        nt.links.new(inv.outputs["Value"], on.inputs[0])
        nt.links.new(ramp.outputs["Color"], on.inputs[1])
        mixw = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(on.outputs["Value"], mixw.inputs["Fac"])
        nt.links.new(df.outputs["BSDF"], mixw.inputs[1])
        nt.links.new(em.outputs["Emission"], mixw.inputs[2])
        surf = mixw.outputs["Shader"]
    else:
        surf = df.outputs["BSDF"]
    cam = nt.nodes.new("ShaderNodeCameraData")
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = 40.0
    rng.inputs["From Max"].default_value = 700.0
    rng.inputs["To Min"].default_value = 0.15
    rng.inputs["To Max"].default_value = 0.97
    nt.links.new(cam.outputs["View Distance"], rng.inputs["Value"])
    hz = nt.nodes.new("ShaderNodeEmission")
    hz.name = "haze"
    hz.inputs["Color"].default_value = (0.6, 0.65, 0.72, 1)
    hz.inputs["Strength"].default_value = 1.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.name = "haze_mix"
    nt.links.new(rng.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(surf, mix.inputs[1])
    nt.links.new(hz.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


WALL = plaster("wall", (0.82, 0.80, 0.76))
TRIM = plaster("trim", (0.62, 0.62, 0.60), streaks=False)
DARK = mat("frame_dark", (0.025, 0.027, 0.03), 0.35, 0.6)
ALU = mat("louver_alu", (0.42, 0.43, 0.44), 0.35, 0.8)
GLASS = glass("window_glass")
RAIL = glass("rail_glass", tint=(0.80, 0.88, 0.88), refl=0.55)
AC_MAT = mat("ac_plastic", (0.78, 0.78, 0.75), 0.4)
AC_FAN = mat("ac_grille", (0.03, 0.03, 0.035), 0.6, 0.3)
COPPER = mat("ac_pipe", (0.55, 0.33, 0.2), 0.4, 0.6)
GREEN = plaster("planting", (0.06, 0.13, 0.04), streaks=False)
CITY = hazed("city", (0.55, 0.53, 0.50), emit_cells=True)
CITY_FAR = hazed("city_far", (0.50, 0.50, 0.50))
LAMP = mat("lamp", (0.9, 0.9, 0.9), 0.3, emit=(1.0, 0.74, 0.45), estr=0.0)
TRAIL_W = mat("trail_white", (0, 0, 0), 1.0, emit=(1.0, 0.92, 0.80), estr=0.0)
TRAIL_R = mat("trail_red", (0, 0, 0), 1.0, emit=(1.0, 0.07, 0.02), estr=0.0)
pavers = kit.material_from(f"{A}/tex/concrete_pavers/concrete_pavers_2k.blend")
asphalt = kit.material_from(f"{A}/tex/asphalt_02/asphalt_02_2k.blend")
podium = kit.material_from(f"{A}/tex/concrete_tile_facade/concrete_tile_facade_2k.blend")

# Room interiors: 6 groups switched per plate. Each is warm (flats) and dimly diffuse by day.
ROOM_COLORS = [(1.0, 0.70, 0.42), (1.0, 0.78, 0.55), (0.98, 0.64, 0.36), (1.0, 0.82, 0.62), (0.95, 0.72, 0.50),
               (1.0, 0.68, 0.40)]
ROOMS = [mat(f"room{i}", (0.30, 0.27, 0.24), 0.9, emit=c, estr=0.0) for i, c in enumerate(ROOM_COLORS)]
SHOP = mat("shop", (0.4, 0.4, 0.4), 0.8, emit=(1.0, 0.93, 0.82), estr=2.0)
OFFICE = mat("office", (0.35, 0.37, 0.38), 0.8, emit=(0.85, 0.92, 1.0), estr=1.5)
CURTAIN = mat("curtain", (0.80, 0.74, 0.64), 0.95)

# x-ray materials (used only for the x-ray layers)
def xr_ghost(name, color, strength, edge=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = edge
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def xr_solid(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
    return m


XR = {
    "shell": xr_ghost("xr_shell", (0.30, 0.62, 1.0), 0.55, 0.30),
    "slab": xr_ghost("xr_slab", (0.35, 0.70, 1.0), 0.9, 0.15),
    "room": xr_ghost("xr_room", (0.08, 0.36, 1.0), 0.5, 0.55),
    "unit": xr_solid("xr_unit", (0.80, 0.93, 1.0), 1.2),
    "tank": xr_solid("xr_tank", (1.0, 0.42, 0.08), 0.9),
    "hot": xr_solid("xr_hot", (1.0, 0.40, 0.06), 1.0),
    "none": None,
}


GEO = {}                      # (material name, role, tower) -> [verts, faces, uvs]


def box(name, mn, mx, m, role="shell", tower=None, bevel=0.0):
    """Queue an axis-aligned box; boxes are merged into one object per material, role and tower."""
    t = tower if tower is not None else -1
    g = GEO.setdefault((m.name, role, t), [[], [], []])
    v0 = len(g[0])
    (x0, y0, z0), (x1, y1, z1) = mn, mx
    g[0] += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    for f, ax in (((0, 3, 2, 1), 2), ((4, 5, 6, 7), 2), ((0, 1, 5, 4), 1), ((1, 2, 6, 5), 0), ((2, 3, 7, 6), 1), ((3, 0, 4, 7), 0)):
        g[1].append(tuple(v0 + i for i in f))
        g[2].append([(lambda p: [(p[1], p[2]), (p[0], p[2]), (p[0], p[1])][ax])(g[0][v0 + i]) for i in f])
    return g


def cyl(r, depth, loc, axis, m, role, t, seg=20):
    g = GEO.setdefault((m.name, role, t), [[], [], []])
    v0 = len(g[0])
    cx, cy, cz = loc
    for k in (-0.5, 0.5):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            u, w = r * math.cos(a), r * math.sin(a)
            g[0].append((cx + u, cy + k * depth, cz + w) if axis == "y" else (cx + u, cy + w, cz + k * depth))
    for i in range(seg):
        j = (i + 1) % seg
        g[1].append((v0 + i, v0 + j, v0 + seg + j, v0 + seg + i))
        g[2].append([(i / seg * 2, 0), ((i + 1) / seg * 2, 0), ((i + 1) / seg * 2, 1), (i / seg * 2, 1)])
    for ring in (0, seg):
        g[1].append(tuple(v0 + ring + i for i in range(seg)))
        g[2].append([(0, 0)] * seg)


MATS = {}


def build_objects():
    for (mname, role, t), (vs, fs, uvs) in GEO.items():
        me = bpy.data.meshes.new(f"{mname}_{role}_{t}")
        me.from_pydata(vs, [], fs)
        uvl = me.uv_layers.new()
        k = 0
        for poly, fuv in zip(me.polygons, uvs):
            for li, uv in zip(poly.loop_indices, fuv):
                uvl.data[li].uv = (uv[0] / 2.5, uv[1] / 2.5)
        me.materials.append(bpy.data.materials[mname])
        ob = bpy.data.objects.new(me.name, me)
        C.objects.link(ob)
        ob["role"], ob["tower"] = role, t
        if mname in ("window_glass", "rail_glass"):
            ob.visible_shadow = False


# ---------------------------------------------------------------- the towers
W, D = 22.0, 18.0             # footprint
GX = 17.0                     # tower centres at x = -GX, +GX
H_SHOP, H_OFF, H_FLAT, N_FLAT = 5.0, 4.0, 3.2, 14
Z_FLATS = H_SHOP + H_OFF
TOP = Z_FLATS + N_FLAT * H_FLAT
anchors = {"floors": [], "ac": [], "shaft": [], "towers": []}
room_slots = []               # (obj, tower) for interiors

# per-floor facade layout across the 22 m front (x relative to centre):
# [edge 1][balcony A 5.0][bed A 3.5][shaft 3.0][bed B 3.5][balcony B 5.0][edge 1]
BAL_A, BED_A, SHAFT, BED_B, BAL_B = (-10.0, -5.0), (-5.0, -1.5), (-1.5, 1.5), (1.5, 5.0), (5.0, 10.0)


def window(t, cx, x0, x1, z0, z1, depth=0.25, glass_mat=GLASS, room=None, curtains=True):
    """Glazed opening: dark frame, glass, a lit room box behind it, maybe a curtain."""
    y = 0.0
    box("frame", (cx + x0, y - 0.02, z0), (cx + x1, y + 0.10, z0 + 0.06), DARK, "shell", t)
    box("frame", (cx + x0, y - 0.02, z1 - 0.06), (cx + x1, y + 0.10, z1), DARK, "shell", t)
    for xm in (x0, (x0 + x1) / 2, x1):
        box("mullion", (cx + xm - 0.04, y - 0.02, z0), (cx + xm + 0.04, y + 0.10, z1), DARK, "shell", t)
    box("glass", (cx + x0, y + 0.03, z0), (cx + x1, y + 0.05, z1), glass_mat, "none", t)
    rm = room if room is not None else random.choice(ROOMS)
    box("room_back", (cx + x0 - 0.3, y + 4.2, z0 - 0.4), (cx + x1 + 0.3, y + 4.3, z1 + 0.3), rm, "none", t)
    box("room_ceiling", (cx + x0 - 0.3, y + 0.2, z1 + 0.25), (cx + x1 + 0.3, y + 4.3, z1 + 0.3), rm, "none", t)
    box("room_floor", (cx + x0 - 0.3, y + 0.2, z0 - 0.45), (cx + x1 + 0.3, y + 4.3, z0 - 0.4), TRIM, "none", t)
    if curtains and random.random() < 0.55:
        w = (x1 - x0) * random.uniform(0.25, 0.6)
        side = random.choice((0, 1))
        a = x0 if side == 0 else x1 - w
        box("curtain", (cx + a, y + 0.35, z0), (cx + a + w, y + 0.4, z1 - 0.05), CURTAIN, "none", t)


def split_ac(t, x, y, z, rot=0.0):
    """Outdoor split unit: 0.80 x 0.30 x 0.56 m, dark round fan grille facing the street (-Y)."""
    box("ac", (x - 0.40, y - 0.15, z), (x + 0.40, y + 0.15, z + 0.56), AC_MAT, "none", t)
    cyl(0.20, 0.02, (x - 0.08, y - 0.155, z + 0.28), "y", AC_FAN, "none", t)
    box("ac_pipe", (x + 0.30, y - 0.04, z - 0.9), (x + 0.33, y - 0.01, z + 0.2), COPPER, "none", t)
    anchors["ac"].append({"tower": t, "p": [x, y - 0.15, z + 0.56], "w": 0.8})


def tower(t):
    cx = -GX if t == 0 else GX
    x0, x1, y0, y1 = cx - W / 2, cx + W / 2, 0.0, D
    # podium: shops (glazed, lit), offices (ribbon window), canopy
    box("podium_back", (x0 + 0.3, y0 + 6, 0), (x1 - 0.3, y1, H_SHOP), podium, "shell", t)
    for i in range(7):
        sx0 = x0 + 0.5 + i * (W - 1.0) / 7
        sx1 = sx0 + (W - 1.0) / 7 - 0.25
        window(t, 0, sx0, sx1, 0.2, 4.0, room=SHOP, curtains=False)
    box("shop_fascia", (x0, y0 - 0.2, 4.0), (x1, y0 + 0.6, H_SHOP), TRIM, "slab", t)
    box("canopy", (x0 - 0.2, y0 - 2.2, 3.7), (x1 + 0.2, y0, 3.9), DARK, "slab", t)
    box("office_wall", (x0, y0, H_SHOP), (x1, y1, H_SHOP + H_OFF), WALL, "shell", t)
    window(t, 0, x0 + 0.6, x1 - 0.6, H_SHOP + 0.8, H_SHOP + 3.4, room=OFFICE, curtains=False)
    for i in range(12):
        fx = x0 + 0.6 + i * (W - 1.2) / 11
        box("fin", (fx - 0.08, y0 - 0.6, H_SHOP + 0.3), (fx + 0.08, y0, H_SHOP + 3.9), TRIM, "shell", t)
    anchors["floors"].append({"tower": t, "kind": "shop", "z0": 0.0, "z1": H_SHOP})
    anchors["floors"].append({"tower": t, "kind": "office", "z0": H_SHOP, "z1": H_SHOP + H_OFF})
    # residential floors
    for f in range(N_FLAT):
        z = Z_FLATS + f * H_FLAT
        zt = z + H_FLAT
        anchors["floors"].append({"tower": t, "kind": "flat", "z0": z, "z1": zt})
        box("slab_edge", (x0, y0 - 0.05, z), (x1, y0 + 0.4, z + 0.22), TRIM, "slab", t)
        # solid wall pieces between openings
        for a, b in ((-11.0, BAL_A[0]), (BAL_A[1] - 0.25, BAL_A[1] + 0.25), (BED_A[1], SHAFT[0]),
                     (SHAFT[1], BED_B[0]), (BAL_B[0] - 0.25, BAL_B[0] + 0.25), (BAL_B[1], 11.0)):
            box("pier", (cx + a, y0, z + 0.22), (cx + b, y0 + 0.4, zt), WALL, "shell", t)
        for (a, b) in (BED_A, BED_B):
            box("sill_wall", (cx + a, y0, z + 0.22), (cx + b, y0 + 0.4, z + 1.0), WALL, "shell", t)
            box("lintel", (cx + a, y0, z + 2.5), (cx + b, y0 + 0.4, zt), WALL, "shell", t)
            window(t, cx, a + 0.3, b - 0.3, z + 1.0, z + 2.5)
            box("chajja", (cx + a - 0.15, y0 - 0.55, z + 2.55), (cx + b + 0.15, y0, z + 2.67), TRIM, "slab", t)
        # balconies: projecting slab, glass railing, sliding doors to the living room
        for (a, b) in (BAL_A, BAL_B):
            box("bal_slab", (cx + a, y0 - 1.6, z), (cx + b, y0, z + 0.2), TRIM, "slab", t)
            box("bal_lintel", (cx + a, y0, z + 2.75), (cx + b, y0 + 0.4, zt), WALL, "shell", t)
            window(t, cx, a + 0.2, b - 0.2, z + 0.22, z + 2.7, depth=0.4)
            box("rail_glass", (cx + a + 0.05, y0 - 1.58, z + 0.2), (cx + b - 0.05, y0 - 1.55, z + 1.15), RAIL, "none", t)
            box("rail_cap", (cx + a, y0 - 1.6, z + 1.15), (cx + b, y0 - 1.52, z + 1.19), DARK, "shell", t)
            px = cx + (b - 1.4 if a < 0 else a + 0.4)
            box("planter", (px, y0 - 1.45, z + 0.2), (px + 1.0, y0 - 1.0, z + 0.65), DARK, "none", t)
            box("plant", (px + 0.05, y0 - 1.42, z + 0.65), (px + 0.95, y0 - 1.03, z + 1.05), GREEN, "none", t)
        # service shaft: recess with aluminium louvres
        box("shaft_back", (cx + SHAFT[0], y0 + 1.5, z), (cx + SHAFT[1], y0 + 1.6, zt), TRIM, "shell", t)
        for k in range(11):
            box("louver", (cx + SHAFT[0] + 0.05, y0 + 0.1, z + 0.3 + k * 0.26), (cx + SHAFT[1] - 0.05, y0 + 0.2, z + 0.38 + k * 0.26),
                ALU, "shell", t)
        if t == 0:
            # left: split units on each balcony and on a bracket under each bedroom window
            for (a, b) in (BAL_A, BAL_B):
                ax = cx + (a + 0.7 if a < 0 else b - 0.7)
                split_ac(t, ax, y0 - 1.15, z + 0.2)
            for (a, b) in (BED_A, BED_B):
                ax = cx + (a + b) / 2
                box("bracket", (ax - 0.45, y0 - 0.45, z + 0.62), (ax + 0.45, y0, z + 0.66), DARK, "none", t)
                split_ac(t, ax, y0 - 0.28, z + 0.66)
        else:
            # right: two AVITORs per floor in the shaft (one per flat), each with its hot-water tank behind
            for k, ux in enumerate((-0.75, 0.75)):
                box("avitor", (cx + ux - 0.48, y0 + 0.35, z + 0.25), (cx + ux + 0.48, y0 + 0.95, z + 1.52), AC_MAT, "unit", t)
                cyl(0.24, 1.1, (cx + ux, y0 + 1.25, z + 0.8), "z", TRIM, "tank", t)
                # hot-water line from the shaft to that flat's bathroom (runs behind the facade)
                side = -1 if k == 0 else 1
                hx0, hx1 = cx + ux + side * 0.3, cx + side * 8.5
                box("hot_line", (min(hx0, hx1), y0 + 2.2, z + 2.6), (max(hx0, hx1), y0 + 2.3, z + 2.7), TRIM, "hot", t)
            anchors["shaft"].append({"tower": t, "x": cx, "z0": z, "z1": zt})
        # rooms (x-ray volumes): living + bedroom per flat
        for (a, b) in ((BAL_A[0], BED_A[1]), (BED_B[0], BAL_B[1])):
            box("room_vol", (cx + a + 0.2, y0 + 0.5, z + 0.3), (cx + b - 0.2, y0 + 8.5, zt - 0.2), TRIM, "room", t)
    # commercial hot water (washrooms, pantry) for the climb
    if t == 1:
        for fi, zz in ((0, 3.2), (1, H_SHOP + 3.6)):
            for side in (-1, 1):
                box("hot_line", (min(cx, cx + side * 9.5), 2.2, zz), (max(cx, cx + side * 9.5), 2.3, zz + 0.1), TRIM, "hot", t)
        box("riser", (cx - 0.06, 1.2, 0.5), (cx + 0.06, 1.32, TOP - 0.5), TRIM, "hot", t)
    # sides, back and roof
    box("side_l", (x0, y0 + 0.4, H_SHOP), (x0 + 0.3, y1, TOP), WALL, "shell", t)
    box("side_r", (x1 - 0.3, y0 + 0.4, H_SHOP), (x1, y1, TOP), WALL, "shell", t)
    for f in range(N_FLAT):
        z = Z_FLATS + f * H_FLAT
        for yy in (3.0, 9.0, 14.0):
            for xx, sgn in ((x0, -1), (x1, 1)):
                gx = xx + sgn * 0.02
                box("side_win", (gx - 0.03, y0 + yy, z + 1.0), (gx + 0.03, y0 + yy + 1.6, z + 2.4), GLASS, "none", t)
                box("side_win_back", (xx - sgn * 0.35 - 0.02, y0 + yy, z + 1.0), (xx - sgn * 0.35 + 0.02, y0 + yy + 1.6, z + 2.4),
                    random.choice(ROOMS), "none", t)
    box("back", (x0, y1 - 0.3, H_SHOP), (x1, y1, TOP), WALL, "shell", t)
    box("roof", (x0, y0, TOP), (x1, y1, TOP + 0.3), TRIM, "slab", t)
    box("parapet", (x0, y0 - 0.05, TOP + 0.3), (x1, y0 + 0.25, TOP + 1.3), WALL, "slab", t)
    box("lift_room", (cx - 4.0, 6.0, TOP + 0.3), (cx + 1.5, 11.0, TOP + 3.6), WALL, "shell", t)
    box("water_tank", (cx + 2.5, 7.0, TOP + 0.3), (cx + 7.5, 12.0, TOP + 2.6), TRIM, "shell", t)
    anchors["towers"].append({"tower": t, "x0": x0, "x1": x1, "top": TOP + 3.6})


tower(0)
tower(1)

# ---------------------------------------------------------------- ground, street, city
box("plinth", (-60, -8, -0.3), (60, 30, 0.12), pavers, "ground")
box("road", (-200, -22, -0.35), (200, -8, 0.0), asphalt, "ground")
box("far_pave", (-200, -40, -0.3), (200, -22, 0.1), pavers, "ground")
box("kerb", (-200, -8.3, -0.3), (200, -8.0, 0.18), TRIM, "ground")
for i in range(-26, 27):
    box("lane", (i * 7.5, -15.1, 0.0), (i * 7.5 + 3.5, -14.9, 0.01), TRIM, "ground")
for t in (0, 1):
    cx = -GX if t == 0 else GX
    box("hedge", (cx - 10.5, -6.8, 0.12), (cx - 3.0, -5.6, 1.0), GREEN, "ground")
    box("hedge", (cx + 3.0, -6.8, 0.12), (cx + 10.5, -5.6, 1.0), GREEN, "ground")
for x in range(-56, 57, 14):
    box("pole", (x - 0.08, -7.6, 0.1), (x + 0.08, -7.44, 8.0), DARK, "ground")
    box("arm", (x - 0.08, -9.6, 7.85), (x + 0.08, -7.44, 8.0), DARK, "ground")
    box("lamp", (x - 0.25, -9.9, 7.75), (x + 0.25, -9.3, 7.85), LAMP, "ground")
# time-lapse light trails (only lit in the dawn/dusk/night plates)
random.seed(5)
for lane, (yy, m_) in enumerate(((-11.0, TRAIL_W), (-12.6, TRAIL_W), (-17.4, TRAIL_R), (-19.0, TRAIL_R))):
    for k in range(3):
        zz = random.uniform(0.55, 0.85)
        dy = random.uniform(-0.25, 0.25)
        box("trail", (-200, yy + dy, zz), (200, yy + dy + 0.03, zz + 0.025), m_, "ground")
tree_src = bpy.data.collections.new("tree_src")
with bpy.data.libraries.load(f"{A}/models/island_tree_02/island_tree_02_1k.blend", link=False) as (src, dst):
    dst.objects = src.objects
for ob in dst.objects:
    if ob is not None and ob.type == "MESH":
        tree_src.objects.link(ob)
        ob["role"], ob["tower"] = "ground", -1
zs = [ (ob.matrix_world @ Vector(c)).z for ob in tree_src.objects for c in ob.bound_box]
TREE_H = max(zs) - min(zs)
for x, y, h, r in ((0.0, -4.0, 11.0, 0.3), (-31.5, -5.0, 10.0, 1.2), (31.5, -5.0, 10.5, 2.0), (-46, -6.0, 9.0, 0.7),
                   (46, -6.0, 9.5, 2.6), (-5.2, -6.8, 7.0, 1.9), (5.2, -6.8, 7.2, 0.9), (-28.5, -6.9, 6.5, 3.1),
                   (28.5, -6.9, 6.8, 0.2)):
    e = bpy.data.objects.new("tree", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = tree_src
    e.location = (x, y, 0.1)
    e.rotation_euler = (0, 0, r)
    e.scale = (h / TREE_H,) * 3
    e["role"], e["tower"] = "ground", -1
    C.objects.link(e)
# context: neighbours beside and behind, then the far city
random.seed(21)
for (xa, xb) in ((-110, -34), (34, 110)):
    x = xa
    while x < xb:
        w = random.uniform(10, 16)
        h = random.uniform(16, 34)
        yy = random.uniform(40, 110)
        box("neighbour", (x, yy, 0), (x + w, yy + 14, h), CITY, "ground")
        x += w + random.uniform(2, 6)
for i in range(70):
    x = random.uniform(-400, 400)
    yy = random.uniform(80, 700)
    w = random.uniform(15, 40)
    h = random.uniform(12, 70) * (1.0 if abs(x) > 60 or yy > 200 else 0.6)
    box("city", (x, yy, 0), (x + w, yy + w, h), CITY_FAR if yy > 250 else CITY, "ground")

build_objects()
for ob in sc.objects:                       # x-ray-only geometry stays out of the photoreal plates
    if ob.type == "MESH" and ob.get("role") in ("room", "hot"):
        ob.hide_render = True

# ---------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 23.6
cam_data.sensor_width = 36.0
cam_data.shift_y = 0.205
cam = bpy.data.objects.new("cam", cam_data)
C.objects.link(cam)
cam.location = (0.0, -78.0, 3.5)
cam.rotation_euler = (math.radians(90.0), 0, 0)
sc.camera = cam
kit.render_settings(sc, 1920, 1080, fps=60, samples=SAMPLES, motion_blur=False)
sc.render.resolution_percentage = RES
sc.cycles.max_bounces = 6
sc.cycles.transparent_max_bounces = 12
sc.cycles.device = "CPU"
sc.render.threads_mode = "AUTO"
sc.render.film_transparent = False

# ---------------------------------------------------------------- screen-space map for the compositor
bpy.context.view_layer.update()


def scr(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [round(v.x, 5), round(1.0 - v.y, 5)]          # 0..1, origin top-left


amap = {"ac": [], "floors": [], "shaft": [], "towers": []}
for a in anchors["ac"]:
    x, y, z = a["p"]
    amap["ac"].append({"tower": a["tower"], "top": scr((x, y, z)), "l": scr((x - 0.4, y, z))[0], "r": scr((x + 0.4, y, z))[0]})
for f in anchors["floors"]:
    cx = -GX if f["tower"] == 0 else GX
    amap["floors"].append({"tower": f["tower"], "kind": f["kind"], "y0": scr((cx, 0, f["z1"]))[1], "y1": scr((cx, 0, f["z0"]))[1]})
for s in anchors["shaft"]:
    amap["shaft"].append({"x": scr((s["x"], 0, s["z0"]))[0], "y0": scr((s["x"], 0, s["z1"]))[1], "y1": scr((s["x"], 0, s["z0"]))[1]})
for t in anchors["towers"]:
    cx = (t["x0"] + t["x1"]) / 2
    amap["towers"].append({"tower": t["tower"], "l": scr((t["x0"], 0, 0))[0], "r": scr((t["x1"], 0, 0))[0],
                           "top": scr((cx, 0, t["top"]))[1], "base": scr((cx, -8.0, 0))[1]})
os.makedirs(OUT, exist_ok=True)
json.dump(amap, open(f"{OUT}/anchors.json", "w"), indent=1)

# ---------------------------------------------------------------- render plates
plates = json.load(open(PLATES))
world = kit.hdri_world(hdri_path(plates[0]), 0.0, 1.0)
env = [n for n in world.node_tree.nodes if n.type == "TEX_ENVIRONMENT"][0]
mapping = [n for n in world.node_tree.nodes if n.type == "MAPPING"][0]
bg = world.node_tree.nodes["Background"]
SUN_LOOKUP = -36.0            # Poly Haven puts every sun at u = 0.6 → lookup azimuth −36°


def hdri_path(p):
    return p["hdri"] if os.path.isabs(p["hdri"]) else f"{A}/hdri/{p['hdri']}"


def set_plate(p):
    env.image = bpy.data.images.load(hdri_path(p), check_existing=True)
    mapping.inputs["Rotation"].default_value = (0, 0, math.radians(SUN_LOOKUP - p["sun_az"]))
    bg.inputs["Strength"].default_value = p.get("sky", 1.0)
    for i, m in enumerate(ROOMS):
        on = i in p["rooms_on"]
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = p["room_str"] * (0.6 + 0.08 * i) if on else 0.0
    SHOP.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = p["shop"]
    OFFICE.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = p["office"]
    LAMP.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = p["lamps"]
    for m_ in (TRAIL_W, TRAIL_R):
        m_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = p["trails"]
    for m_ in (CITY, CITY_FAR):
        m_.node_tree.nodes["haze"].inputs["Color"].default_value = (*p["haze"], 1)
        if "city_lights" in m_.node_tree.nodes:
            m_.node_tree.nodes["city_lights"].inputs["Strength"].default_value = p["city"]


only = os.environ.get("ONLY", "")
for p in plates:
    if only and p["name"] not in only.split(","):
        continue
    set_plate(p)
    sc.render.film_transparent = False
    sc.view_settings.exposure = p.get("exp", 0.0)
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "16"
    sc.render.filepath = f"{OUT}/plate_{p['name']}.png"
    bpy.ops.render.render(write_still=True)
    print("PLATE", p["name"], flush=True)

if os.environ.get("XRAY", "1") == "1":
    # x-ray: emission-only ghost of the right tower on black; hot water rendered on its own layer
    saved = {}
    for ob in sc.objects:
        if ob.type != "MESH":
            ob.hide_render = ob.type == "EMPTY"
            continue
        saved[ob.name] = (list(ob.data.materials), ob.hide_render)
        role, t = ob.get("role", "none"), ob.get("tower", -1)
        if t != 1 or role in ("none", "ground"):
            ob.hide_render = True
            continue
        ob.hide_render = False
        m_ = XR.get(role)
        ob.data.materials.clear()
        ob.data.materials.append(m_)
    w2 = bpy.data.worlds.new("black")
    w2.use_nodes = True
    w2.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    sc.world = w2
    sc.render.film_transparent = False
    sc.cycles.samples = max(16, SAMPLES // 3)
    sc.view_settings.exposure = 0.0
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    for ob in sc.objects:
        if ob.type == "MESH" and ob.get("role") == "hot":
            ob.hide_render = True
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "16"
    sc.render.filepath = f"{OUT}/xray_base.png"
    bpy.ops.render.render(write_still=True)
    for ob in sc.objects:
        if ob.type == "MESH" and ob.get("tower", -1) == 1:
            ob.hide_render = ob.get("role") != "hot"
    sc.render.filepath = f"{OUT}/xray_hot.png"
    bpy.ops.render.render(write_still=True)
    print("XRAY done", flush=True)
