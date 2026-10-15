"""Interior set at 7:42 PM: open-plan living room + kitchen with ceiling cassette units.

python interior.py -- <out.blend>      env: ASSETS, PHONE_SCREEN (png)
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Vector
import avitor
import kit
import shots

OUT = sys.argv[-1]
A = os.environ["ASSETS"]
MD = f"{A}/models"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
X0, X1, Y0, Y1, ZT = -3.2, 3.6, -3.2, 3.0, 3.0

wood = kit.material_from(f"{A}/tex/laminate_floor_02/laminate_floor_02_2k.blend")
wall = kit.material_from(f"{A}/tex/painted_plaster_wall/painted_plaster_wall_2k.blend")
marble = kit.material_from(f"{A}/tex/marble_01/marble_01_2k.blend")
slats = avitor.mat_basic("oak_slat", (0.30, 0.17, 0.08), rough=0.5)
M = avitor.materials()
white = avitor.mat_basic("ceiling_white", (0.78, 0.77, 0.75), rough=0.7)
oak = avitor.mat_basic("oak_cabinet", (0.36, 0.22, 0.12), rough=0.45)
black = avitor.mat_basic("frame_black", (0.02, 0.02, 0.02), rough=0.35, metal=0.5)

# ---------------------------------------------------------------- shell
T = 0.2
kit.slab("floor", C, (X0 - T, Y0 - T, -T), (X1 + T, Y1 + T, 0), wood, tile=2.0)
kit.slab("ceiling", C, (X0 - T, Y0 - T, ZT), (X1 + T, Y1 + T, ZT + T), white)
kit.slab("wall_left", C, (X0 - T, Y0, 0), (X0, Y1, ZT), wall, tile=2.5)
kit.slab("wall_right", C, (X1, Y0, 0), (X1 + T, Y1, ZT), wall, tile=2.5)
kit.slab("wall_front", C, (X0, Y0 - T, 0), (X1, Y0, ZT), wall, tile=2.5)
# feature wall of vertical oak slats behind the sofa (left wall)
for i in range(30):
    y = -1.8 + i * 0.09
    kit.slab("slat", C, (X0, y, 0.0), (X0 + 0.04, y + 0.05, ZT), slats, tile=1.2, bevel=0.003)
# glass wall with slim black frames, balcony rail outside
kit.slab("sill", C, (X0, Y1, -0.05), (X1, Y1 + 0.25, 0.02), marble, tile=2.0)
kit.slab("head", C, (X0, Y1, ZT - 0.25), (X1, Y1 + 0.25, ZT), white)
kit.slab("glass", C, (X0, Y1 + 0.12, 0.02), (X1, Y1 + 0.13, ZT - 0.25), kit.glass_material())
for i in range(6):
    x = X0 + i * (X1 - X0) / 5
    kit.slab("mullion", C, (x - 0.025, Y1 + 0.10, 0.0), (x + 0.025, Y1 + 0.16, ZT - 0.25), black, bevel=0.003)
kit.slab("balcony", C, (X0 - 1, Y1 + 0.25, -0.1), (X1 + 1, Y1 + 1.8, 0.0), marble, tile=2.0)
kit.slab("rail", C, (X0 - 1, Y1 + 1.75, 0.95), (X1 + 1, Y1 + 1.8, 1.0), black)
kit.slab("rail_glass", C, (X0 - 1, Y1 + 1.76, 0.0), (X1 + 1, Y1 + 1.77, 0.95), kit.glass_material())

# ---------------------------------------------------------------- ceiling cassette units (4-way)
def cassette(cx, cy):
    z = ZT
    avitor.box("cas_panel", C, (cx - 0.31, cy - 0.31, z - 0.03), (cx + 0.31, cy + 0.31, z), white, bevel=0.006)
    avitor.box("cas_grille", C, (cx - 0.15, cy - 0.15, z - 0.034), (cx + 0.15, cy + 0.15, z - 0.03), avitor.mat_basic("cas_grille", (0.6, 0.6, 0.58), 0.6), bevel=0.002)
    for i in range(9):
        o = -0.13 + i * 0.0325
        avitor.box("cas_slot", C, (cx - 0.14, cy + o - 0.004, z - 0.036), (cx + 0.14, cy + o + 0.004, z - 0.033), M["dark"], bevel=0)
    for (dx, dy, w, h) in ((0, 0.23, 0.42, 0.055), (0, -0.23, 0.42, 0.055), (0.23, 0, 0.055, 0.42), (-0.23, 0, 0.055, 0.42)):
        avitor.box("cas_vent", C, (cx + dx - w / 2, cy + dy - h / 2, z - 0.033), (cx + dx + w / 2, cy + dy + h / 2, z - 0.031), M["dark"], bevel=0)
        avitor.box("cas_louvre", C, (cx + dx - w / 2 + 0.005, cy + dy - h / 2 + 0.005, z - 0.040), (cx + dx + w / 2 - 0.005, cy + dy + h / 2 - 0.005, z - 0.034), white, bevel=0.002)
    bpy.ops.object.light_add(type="POINT", location=(cx + 0.24, cy - 0.24, z - 0.04))
    led = bpy.context.object
    led.data.energy = 0.02
    led.data.color = (0.3, 0.6, 1.0)
    led.data.shadow_soft_size = 0.002

cassette(-0.9, -0.1)
cassette(2.2, 0.6)

# ---------------------------------------------------------------- living room
kit.append_asset(f"{A}/bk/Modern_Persian_Rug_37b8e902.blend", C, (-1.4, -0.3, 0.003), rot_z=math.pi / 2, scale=1.0)
kit.face(kit.append_asset(f"{A}/bk/Modern_Sofa___White_7659b663.blend", C, (-2.55, -0.3, 0)), 0)
kit.face(kit.append_asset(f"{MD}/mid_century_lounge_chair/mid_century_lounge_chair_1k.blend", C, (-0.35, -1.6, 0)), 150)
kit.face(kit.append_asset(f"{MD}/modern_arm_chair_01/modern_arm_chair_01_1k.blend", C, (-0.4, 1.3, 0)), 215)
kit.slab("table_top", C, (-1.75, -0.85, 0.36), (-1.15, 0.25, 0.40), marble, tile=1.0, bevel=0.006)
for lx, ly in ((-1.7, -0.8), (-1.2, -0.8), (-1.7, 0.2), (-1.2, 0.2)):
    kit.slab("table_leg", C, (lx - 0.02, ly - 0.02, 0), (lx + 0.02, ly + 0.02, 0.36), oak, bevel=0.003)
for i, c in enumerate(((0.55, 0.05, 0.04), (0.12, 0.2, 0.35), (0.85, 0.8, 0.75))):
    avitor.box("book", C, (-1.68, -0.78 + i * 0.002, 0.40 + i * 0.028), (-1.42, -0.58, 0.425 + i * 0.028), avitor.mat_basic(f"book_{i}", c, 0.6), bevel=0.002)
kit.append_asset(f"{MD}/wooden_bowl_01/wooden_bowl_01_1k.blend", C, (-1.4, 0.0, 0.40), rot_z=0.0)
for i, (dx, dy) in enumerate(((0, 0), (0.05, 0.04), (-0.04, 0.05))):
    kit.append_asset(f"{MD}/food_pomegranate_01/food_pomegranate_01_1k.blend", C, (-1.4 + dx, 0.0 + dy, 0.43 + 0.02 * (i == 2)), rot_z=i)
kit.append_asset(f"{MD}/side_table_01/side_table_01_1k.blend", C, (-2.75, -1.55, 0), rot_z=0.0)
kit.append_asset(f"{MD}/ceramic_vase_02/ceramic_vase_02_1k.blend", C, (-2.75, -1.55, 0.55), rot_z=0.0)
kit.append_asset(f"{MD}/potted_plant_02/potted_plant_02_1k.blend" if os.path.exists(f"{MD}/potted_plant_02/potted_plant_02_1k.blend") else f"{MD}/potted_plant_02/potted_plant_02_2k.blend", C, (-2.7, 2.35, 0), rot_z=1.0, scale=1.4)
kit.append_asset(f"{MD}/pachira_aquatica_01/pachira_aquatica_01_2k.blend", C, (0.2, 2.45, 0), rot_z=2.0, scale=1.1)
kit.append_asset(f"{MD}/potted_plant_01/potted_plant_01_1k.blend", C, (-0.15, -2.6, 0), rot_z=0.5, scale=1.2)
kit.append_asset(f"{MD}/standing_picture_frame_01/standing_picture_frame_01_1k.blend", C, (-2.8, -1.45, 0.55), rot_z=-1.2)

# ---------------------------------------------------------------- kitchen island
IX, IY = 2.2, 0.6
kit.slab("island_body", C, (IX - 1.1, IY - 0.45, 0), (IX + 1.1, IY + 0.45, 0.88), oak, tile=1.0, bevel=0.004)
for mn, mx in (((IX - 1.15, IY - 0.5, 0.88), (IX + 0.06, IY + 0.5, 0.92)), ((IX + 0.64, IY - 0.5, 0.88), (IX + 1.15, IY + 0.5, 0.92)),
               ((IX + 0.06, IY - 0.5, 0.88), (IX + 0.64, IY - 0.19, 0.92)), ((IX + 0.06, IY + 0.19, 0.88), (IX + 0.64, IY + 0.5, 0.92))):
    kit.slab("island_top", C, mn, mx, marble, tile=1.5, bevel=0.003)
kit.slab("counter", C, (X1 - 0.65, -2.6, 0), (X1, 2.4, 0.9), oak, tile=1.0, bevel=0.004)
kit.slab("counter_top", C, (X1 - 0.68, -2.6, 0.9), (X1, 2.4, 0.94), marble, tile=1.5, bevel=0.004)
kit.slab("backsplash", C, (X1 - 0.02, -2.6, 0.94), (X1, 2.4, 1.6), marble, tile=1.5)
faucet = kit.append_asset(f"{A}/bk/Weymouth_Kitchen_Faucet_65b2812a.blend", C, (IX + 0.35, IY + 0.25, 0.92), rot_z=0.0)
steel_dark = avitor.mat_basic("sink_steel", (0.45, 0.45, 0.47), 0.28, 1.0)
kit.slab("sink_floor", C, (IX + 0.08, IY - 0.17, 0.70), (IX + 0.62, IY + 0.17, 0.71), steel_dark)
for mn, mx in (((IX + 0.06, IY - 0.19, 0.70), (IX + 0.08, IY + 0.19, 0.925)), ((IX + 0.62, IY - 0.19, 0.70), (IX + 0.64, IY + 0.19, 0.925)),
               ((IX + 0.06, IY - 0.19, 0.70), (IX + 0.64, IY - 0.17, 0.925)), ((IX + 0.06, IY + 0.17, 0.70), (IX + 0.64, IY + 0.19, 0.925))):
    kit.slab("sink_wall", C, mn, mx, steel_dark, bevel=0.002)
kit.append_asset(f"{MD}/wooden_cutting_board/wooden_cutting_board_1k.blend", C, (IX - 0.6, IY - 0.1, 0.92), rot_z=0.3)
kit.append_asset(f"{MD}/modern_ceiling_lamp_01/modern_ceiling_lamp_01_1k.blend", C, (IX - 0.5, IY, ZT), rot_z=0.0)
kit.append_asset(f"{MD}/modern_ceiling_lamp_01/modern_ceiling_lamp_01_1k.blend", C, (IX + 0.5, IY, ZT), rot_z=0.0)

# running water + steam from the tap (spout position read from the asset's bounding box)
bpy.context.view_layer.update()
vs = [ob.matrix_world @ v.co for ob in faucet.children_recursive if ob.type == "MESH" for v in ob.data.vertices]
base = Vector((IX + 0.35, IY + 0.25, 0))
top = max(v.z for v in vs)
upper = [v for v in vs if v.z > 0.92 + 0.5 * (top - 0.92)]
tip = max(upper, key=lambda v: (Vector((v.x, v.y, 0)) - base).length)
low = [v for v in vs if (Vector((v.x, v.y, 0)) - Vector((tip.x, tip.y, 0))).length < 0.04]
spout = Vector((tip.x, tip.y, min(v.z for v in low) - 0.004))
water = bpy.data.materials.new("water")
water.use_nodes = True
wb = water.node_tree.nodes["Principled BSDF"]
wb.inputs["Transmission Weight"].default_value = 1.0
wb.inputs["Roughness"].default_value = 0.03
wb.inputs["IOR"].default_value = 1.33
_wd = water.node_tree.nodes.new("ShaderNodeBsdfDiffuse")
_wd.inputs["Color"].default_value = (0.95, 0.95, 0.95, 1)
_wm = water.node_tree.nodes.new("ShaderNodeMixShader")
_wm.inputs["Fac"].default_value = 0.55
water.node_tree.links.new(wb.outputs["BSDF"], _wm.inputs[1])
water.node_tree.links.new(_wd.outputs["BSDF"], _wm.inputs[2])
water.node_tree.links.new(_wm.outputs["Shader"], water.node_tree.nodes["Material Output"].inputs["Surface"])
print("SPOUT", tuple(round(c, 3) for c in spout))
stream = avitor.poly_tube("water_stream", C, [spout + Vector((0, 0, 0.035)), Vector((spout.x, spout.y, 0.71))], 0.005, water)
steam_dom = kit.slab("steam", C, (spout.x - 0.3, spout.y - 0.3, 0.80), (spout.x + 0.3, spout.y + 0.3, 1.6), white)

def steam_mat():
    m = bpy.data.materials.new("steam")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Anisotropy"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "steam_map"
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 9.0
    nz.inputs["Roughness"].default_value = 0.62
    nz.inputs["Distortion"].default_value = 0.35
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = 0.42
    rng.inputs["From Max"].default_value = 0.72
    nt.links.new(nz.outputs["Fac"], rng.inputs["Value"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    def ramp(sock, a, b):
        r = nt.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Min"].default_value = a
        r.inputs["From Max"].default_value = b
        nt.links.new(sock, r.inputs["Value"])
        return r.outputs["Result"]
    def mul(a, b):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = "MULTIPLY"
        nt.links.new(a, n.inputs[0])
        nt.links.new(b, n.inputs[1])
        return n.outputs[0]
    def edge(sock):
        d1 = nt.nodes.new("ShaderNodeMath"); d1.operation = "PINGPONG"; d1.inputs[1].default_value = 0.5
        nt.links.new(sock, d1.inputs[0])
        return ramp(d1.outputs[0], 0.0, 0.3)
    fade_top = nt.nodes.new("ShaderNodeMath"); fade_top.operation = "SUBTRACT"; fade_top.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["Z"], fade_top.inputs[1])
    env = mul(mul(ramp(fade_top.outputs[0], 0.0, 0.6), edge(sep.outputs["X"])), edge(sep.outputs["Y"]))
    sc_ = nt.nodes.new("ShaderNodeMath"); sc_.operation = "MULTIPLY"; sc_.inputs[1].default_value = 7.0
    nt.links.new(mul(rng.outputs["Result"], env), sc_.inputs[0])
    nt.links.new(sc_.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], nt.nodes["Material Output"].inputs["Volume"])
    return m

steam_dom.data.materials.clear()
steam_dom.data.materials.append(steam_mat())

# ---------------------------------------------------------------- phone on the coffee table
phone_body = avitor.box("phone", C, (-1.3, -0.62, 0.400), (-1.228, -0.47, 0.4085), black, bevel=0.004, segs=4)
phone_body.rotation_euler = (0, 0, 0.35)
scr = bpy.data.materials.new("phone_screen")
scr.use_nodes = True
nt = scr.node_tree
nt.nodes.remove(nt.nodes["Principled BSDF"])
img = nt.nodes.new("ShaderNodeTexImage")
img.image = bpy.data.images.load(os.environ["PHONE_SCREEN"])
em = nt.nodes.new("ShaderNodeEmission")
em.name = "screen_emit"
em.inputs["Strength"].default_value = 0.0
nt.links.new(img.outputs["Color"], em.inputs["Color"])
gl = nt.nodes.new("ShaderNodeBsdfGlossy")
gl.inputs["Roughness"].default_value = 0.05
gl.inputs["Color"].default_value = (0.02, 0.02, 0.02, 1)
add = nt.nodes.new("ShaderNodeAddShader")
nt.links.new(em.outputs[0], add.inputs[0])
nt.links.new(gl.outputs[0], add.inputs[1])
nt.links.new(add.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(-1.264, -0.545, 0.4088))
screen = bpy.context.object
screen.scale = (0.067, 0.145, 1)
screen.rotation_euler = (0, 0, 0.35)
screen.data.materials.append(scr)
# rotate the plane's UVs so the portrait image reads upright for a camera at the coffee-table's south side
screen.parent = None

# ---------------------------------------------------------------- warm motes: heat lifted out of the room
mote_mat = bpy.data.materials.new("mote")
mote_mat.use_nodes = True
mnt = mote_mat.node_tree
mnt.nodes.remove(mnt.nodes["Principled BSDF"])
me_ = mnt.nodes.new("ShaderNodeEmission")
me_.name = "mote_emit"
me_.inputs["Color"].default_value = (1.0, 0.35, 0.05, 1)
me_.inputs["Strength"].default_value = 0.0
mnt.links.new(me_.outputs[0], mnt.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.011, location=(0, 0, -3))
mote = bpy.context.object
mote.data.materials.append(mote_mat)
bpy.ops.mesh.primitive_plane_add(size=1, location=(-1.4, -0.4, 0.5))
em_plane = bpy.context.object
em_plane.scale = (2.6, 2.6, 1)
psm = em_plane.modifiers.new("motes", "PARTICLE_SYSTEM")
ps = psm.particle_system.settings
ps.count = 2200
ps.frame_start, ps.frame_end = -75, 190
ps.lifetime = 175
ps.normal_factor = 0.28
ps.factor_random = 0.2
ps.brownian_factor = 0.08
ps.effector_weights.gravity = 0.0
ps.render_type = "OBJECT"
ps.instance_object = mote
ps.size_random = 0.6
em_plane.show_instancer_for_render = False
psm.particle_system.point_cache.frame_start = -75
psm.particle_system.point_cache.frame_end = 190
# a gentle pull towards the cassette
bpy.ops.object.effector_add(type="FORCE", location=(-0.9, -0.1, ZT - 0.05))
fld = bpy.context.object
fld.field.strength = -0.6
fld.field.falloff_type = "SPHERE"

# ---------------------------------------------------------------- light: dusk through the glass, warm lamps inside
kit.hdri_world(f"{A}/hdri/sunset_jhbcentral_8k.hdr", rot_deg=60.0, strength=0.2)
for (x, y, e) in ((-1.9, -0.3, 160), (1.6, 1.2, 120), (-2.6, -2.5, 70)):
    bpy.ops.object.light_add(type="AREA", location=(x, y, ZT - 0.02))
    L = bpy.context.object
    L.data.shape = "DISK"
    L.data.size = 0.12
    L.data.energy = e
    L.data.color = (1.0, 0.76, 0.52)
bpy.ops.object.light_add(type="POINT", location=(-2.75, -1.55, 0.95))      # table lamp glow by the vase
lamp = bpy.context.object
lamp.data.energy = 25
lamp.data.color = (1.0, 0.62, 0.32)
lamp.data.shadow_soft_size = 0.15
for x in (IX - 0.5, IX + 0.5):
    bpy.ops.object.light_add(type="POINT", location=(x, IY, ZT - 0.75))
    p = bpy.context.object
    p.data.energy = 30
    p.data.color = (1.0, 0.7, 0.42)
    p.data.shadow_soft_size = 0.08
sc.view_settings.exposure = -0.25

# ---------------------------------------------------------------- shots
shots.render_defaults(sc, samples=200)
sc.render.fps = 30
cas = Vector((-0.9, -0.1, ZT - 0.04))
shot_list = [
    ("I1_lift", 180, (-2.2, -2.5, 1.1), (-2.0, -2.25, 1.45), (-1.3, -0.4, 0.9), cas, 24, 2.8),
    ("I2_cool", 360, (0.7, -2.9, 1.35), (0.55, -2.65, 1.4), (-0.95, -0.2, 1.75), (-0.95, -0.2, 1.85), 22, 4.0),
    ("I3_warm", 360, (0.9, 1.0, 1.35), (0.75, 0.7, 1.35), (-2.4, -1.5, 0.9), (-2.4, -1.4, 0.95), 30, 2.8),
    ("I4_tap", 360, (IX + 1.2, IY - 1.0, 1.3), (IX + 1.05, IY - 0.85, 1.28), spout + Vector((0, 0, -0.15)), spout + Vector((0, 0, -0.12)), 50, 2.2),
    ("I5_phone", 270, (-1.12, -1.02, 0.74), (-1.18, -0.88, 0.66), (-1.264, -0.545, 0.405), (-1.264, -0.545, 0.405), 50, 1.8),
]
frame = 1
ranges = {}
for name, n, p0, p1, t0, t1, lens, fs in shot_list:
    shots.camera_shot(sc, C, name, frame, n, lambda e, a=Vector(p0), b=Vector(p1): a.lerp(b, e),
                      lambda e, a=Vector(t0), b=Vector(t1): a.lerp(b, e), lens, fs, drift=0.003)
    ranges[name] = (frame, frame + n - 1)
    frame += n
sc.frame_start, sc.frame_end = 1, frame - 1

# motes only in I1, phone screen wakes in I5, steam drifts up everywhere
a, b = ranges["I1_lift"]
for f, v in ((a - 1, 0.0), (a, 10.0), (b, 10.0), (b + 1, 0.0)):
    me_.inputs["Strength"].default_value = v
    me_.inputs["Strength"].keyframe_insert("default_value", frame=f)
a, b = ranges["I5_phone"]
for f, v in ((1, 0.0), (a + 50, 0.0), (a + 58, 1.6), (b, 1.6)):
    em.inputs["Strength"].default_value = v
    em.inputs["Strength"].keyframe_insert("default_value", frame=f)
smap = bpy.data.materials["steam"].node_tree.nodes["steam_map"]
for f in range(1, frame + 1, 4):
    smap.inputs["Location"].default_value = (0, 0, -f * 0.016)
    smap.inputs["Location"].keyframe_insert("default_value", frame=f)

sc.frame_set(1)
with bpy.context.temp_override(scene=sc, active_object=em_plane, object=em_plane, point_cache=psm.particle_system.point_cache):
    bpy.ops.ptcache.bake(bake=True)
sc["shot_ranges"] = {k: list(v) for k, v in ranges.items()}
print("SHOTS", ranges)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
