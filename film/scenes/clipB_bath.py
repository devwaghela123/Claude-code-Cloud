"""Proof clip B, "Free hot water": a lived-in bathroom at golden hour, shower running, steam in the sun.

Run:  python clipB_bath.py -- <out.blend>     (env ASSETS)
Room: x -1.4..1.4, y -1.6..1.3, z 0..2.8. Shower corner in the back-left corner.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Vector
import kit

OUT = sys.argv[-1]
A = os.environ["ASSETS"]
FRAMES = 72
X0, X1, Y0, Y1, ZT = -1.4, 1.4, -1.6, 1.3, 2.8

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
sc.frame_start, sc.frame_end = 1, FRAMES

# ---------------------------------------------------------------- room
marble = kit.material_from(f"{A}/tex/marble_01/marble_01_2k.blend")
plaster = kit.material_from(f"{A}/tex/painted_plaster_wall/painted_plaster_wall_2k.blend")
terrazzo = kit.material_from(f"{A}/tex/terrazzo_tiles/terrazzo_tiles_2k.blend")
T = 0.15
kit.slab("floor", C, (X0 - T, Y0 - T, -T), (X1 + T, Y1 + T, 0), terrazzo, tile=1.6)
kit.slab("ceiling", C, (X0 - T, Y0 - T, ZT), (X1 + T, Y1 + T, ZT + T), plaster, tile=2.0)
kit.slab("wall_left", C, (X0 - T, Y0, 0), (X0, Y1, ZT), marble, tile=2.6)
kit.slab("wall_right", C, (X1, Y0, 0), (X1 + T, Y1, ZT), plaster, tile=2.0)
kit.slab("wall_front", C, (X0, Y0 - T, 0), (X1, Y0, ZT), plaster, tile=2.0)
# back wall with a tall window to the right of the shower
WX0, WX1, WZ0, WZ1 = -0.15, 0.85, 0.95, 2.45
kit.slab("wall_back_l", C, (X0, Y1, 0), (WX0, Y1 + T, ZT), marble, tile=2.6)
kit.slab("wall_back_r", C, (WX1, Y1, 0), (X1, Y1 + T, ZT), marble, tile=2.6)
kit.slab("wall_back_b", C, (WX0, Y1, 0), (WX1, Y1 + T, WZ0), marble, tile=2.6)
kit.slab("wall_back_t", C, (WX0, Y1, WZ1), (WX1, Y1 + T, ZT), marble, tile=2.6)
frame_mat = bpy.data.materials.new("window_frame")
frame_mat.use_nodes = True
fb = frame_mat.node_tree.nodes["Principled BSDF"]
fb.inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1)
fb.inputs["Roughness"].default_value = 0.4
fb.inputs["Metallic"].default_value = 0.6
f = 0.035
for mn, mx in (((WX0, Y1, WZ0), (WX1, Y1 + 0.05, WZ0 + f)), ((WX0, Y1, WZ1 - f), (WX1, Y1 + 0.05, WZ1)),
               ((WX0, Y1, WZ0), (WX0 + f, Y1 + 0.05, WZ1)), ((WX1 - f, Y1, WZ0), (WX1, Y1 + 0.05, WZ1)),
               (((WX0 + WX1) / 2 - 0.015, Y1, WZ0), ((WX0 + WX1) / 2 + 0.015, Y1 + 0.05, WZ1))):
    kit.slab("window_frame", C, mn, mx, frame_mat, bevel=0.003)
kit.slab("window_glass", C, (WX0, Y1 + 0.02, WZ0), (WX1, Y1 + 0.03, WZ1), kit.glass_material())

# ---------------------------------------------------------------- shower corner (BlenderKit)
shower = kit.append_asset(f"{A}/bk/Shower_Corner__Shower_Cabinet__b8cf80bf.blend", C, (X0, Y1, 0), rot_z=0.0)
bpy.context.view_layer.update()
head = None
for ob in shower.children_recursive:
    if ob.name.startswith("Cylinder.001"):
        head = ob
    if ob.type == "MESH" and ob.active_material and ob.active_material.name.startswith("Glass.0"):
        ob.data.materials.clear()
        ob.data.materials.append(kit.glass_material("shower_glass"))   # clear glass, not smoked
    if ob.name.startswith("Shower Tray"):
        ob.modifiers.new("collide", "COLLISION")
        ob.collision.use_particle_kill = True
head_c = sum((head.matrix_world @ Vector(c) for c in head.bound_box), Vector()) / 8

# ---------------------------------------------------------------- props
M = f"{A}/models"
kit.append_asset(f"{M}/wooden_stool_01/wooden_stool_01_2k.blend", C, (0.05, 0.55, 0), rot_z=0.3)
kit.append_asset(f"{A}/bk/Pack_of_03_Folded_Towels_c9362ddd.blend", C, (0.05, 0.55, 0.445), rot_z=1.9, scale=1.5)
kit.append_asset(f"{M}/calathea_orbifolia_01/calathea_orbifolia_01_2k.blend", C, (-0.38, 1.02, 0.0), rot_z=2.4, scale=1.1)
kit.append_asset(f"{M}/potted_plant_04/potted_plant_04_2k.blend", C, (0.60, 1.18, WZ0), rot_z=0.4, scale=1.2)
kit.append_asset(f"{M}/potted_plant_02/potted_plant_02_2k.blend", C, (0.78, 0.98, 0.0), rot_z=3.6, scale=1.1)

# ---------------------------------------------------------------- running water
water = bpy.data.materials.new("water")
water.use_nodes = True
wb = water.node_tree.nodes["Principled BSDF"]
wb.inputs["Base Color"].default_value = (0.9, 0.95, 1.0, 1)
wb.inputs["Transmission Weight"].default_value = 1.0
wb.inputs["Roughness"].default_value = 0.04
wb.inputs["IOR"].default_value = 1.33
_wd = water.node_tree.nodes.new("ShaderNodeBsdfDiffuse")          # aerated streaks read white
_wd.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
_wm = water.node_tree.nodes.new("ShaderNodeMixShader")
_wm.inputs["Fac"].default_value = 0.18
water.node_tree.links.new(wb.outputs["BSDF"], _wm.inputs[1])
water.node_tree.links.new(_wd.outputs["BSDF"], _wm.inputs[2])
water.node_tree.links.new(_wm.outputs["Shader"], water.node_tree.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=1.0, location=(0, 0, 0))
drop = bpy.context.object
drop.name = "drop"
drop.scale = (0.024, 0.0022, 0.0022)          # long axis = X, aligned to velocity
drop.data.materials.append(water)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
drop.location = (0, 0, -5)                     # park the original under the floor; mesh stays centred
bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.07, fill_type="NGON",
                                  location=(head_c.x, head_c.y, head_c.z - 0.012), rotation=(math.pi, 0, 0))
em = bpy.context.object
em.name = "shower_emitter"
psm = em.modifiers.new("water", "PARTICLE_SYSTEM")
ps = psm.particle_system.settings
ps.count = 26000
ps.frame_start, ps.frame_end = -40, FRAMES + 2
ps.lifetime = 30
ps.emit_from = "FACE"
ps.normal_factor = 1.8
ps.factor_random = 0.08
ps.render_type = "OBJECT"
ps.instance_object = drop
ps.particle_size = 1.0
ps.size_random = 0.4
ps.use_rotations = True
ps.rotation_mode = "VEL"
em.show_instancer_for_render = False
psm.particle_system.point_cache.frame_start = -40
psm.particle_system.point_cache.frame_end = FRAMES + 2

# ---------------------------------------------------------------- steam + air
def steam_material():
    m = bpy.data.materials.new("steam")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1)
    vol.inputs["Anisotropy"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d = mp.inputs["Location"].driver_add("default_value", 2).driver
    d.expression = "-frame * 0.011"                      # the steam rises
    d2 = mp.inputs["Location"].driver_add("default_value", 0).driver
    d2.expression = "frame * 0.0025"                     # and drifts out of the shower
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 9.0
    nz.inputs["Roughness"].default_value = 0.62
    nz.inputs["Distortion"].default_value = 0.35
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = 0.47
    rng.inputs["From Max"].default_value = 0.78
    nt.links.new(nz.outputs["Fac"], rng.inputs["Value"])
    # soft envelope: thin near the floor, fading at the domain's sides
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
        return ramp(d1.outputs[0], 0.0, 0.22)
    env = mul(mul(ramp(sep.outputs["Z"], 0.05, 0.6), edge(sep.outputs["X"])), edge(sep.outputs["Y"]))
    dens = mul(rng.outputs["Result"], env)
    scale = nt.nodes.new("ShaderNodeMath"); scale.operation = "MULTIPLY"; scale.inputs[1].default_value = 1.3
    nt.links.new(dens, scale.inputs[0])
    nt.links.new(scale.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], nt.nodes["Material Output"].inputs["Volume"])
    return m

steam = steam_material()
kit.slab("steam_domain", C, (X0 + 0.05, 0.05, 0.6), (-0.15, Y1 - 0.05, ZT - 0.02), steam)
air = bpy.data.materials.new("air")
air.use_nodes = True
air.node_tree.nodes.remove(air.node_tree.nodes["Principled BSDF"])
av = air.node_tree.nodes.new("ShaderNodeVolumePrincipled")
av.inputs["Density"].default_value = 0.022
av.inputs["Anisotropy"].default_value = 0.55
air.node_tree.links.new(av.outputs["Volume"], air.node_tree.nodes["Material Output"].inputs["Volume"])
kit.slab("room_air", C, (X0 + 0.01, Y0 + 0.01, 0.01), (X1 - 0.01, Y1 - 0.01, ZT - 0.01), air)

# ---------------------------------------------------------------- light
kit.hdri_world(f"{A}/hdri/sunset_jhbcentral_8k.hdr", rot_deg=110, strength=0.35)
kit.sun(azimuth_deg=53, elevation_deg=32, strength=11.0, color=(1.0, 0.64, 0.36), angle_deg=0.8)
# recessed downlight over the shower: rims the falling water and lights the steam from inside
bpy.ops.object.light_add(type="SPOT", location=(head_c.x + 0.12, head_c.y - 0.12, ZT - 0.03))
dl = bpy.context.object
dl.data.energy = 140
dl.data.spot_size = math.radians(55)
dl.data.spot_blend = 0.6
dl.data.shadow_soft_size = 0.04
dl.data.color = (1.0, 0.80, 0.58)
bpy.ops.object.light_add(type="AREA", location=(0.3, -0.6, ZT - 0.05))
fill = bpy.context.object
fill.data.size = 1.2
fill.data.energy = 25
fill.data.color = (1.0, 0.82, 0.62)
fill.rotation_euler = (0, 0, 0)

# ---------------------------------------------------------------- camera: slow push-in
bpy.ops.object.camera_add()
cam = bpy.context.object
sc.camera = cam
cam.data.lens = 22
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.8
target = bpy.data.objects.new("cam_target", None)
C.objects.link(target)
target.location = (-0.75, 0.75, 1.10)
cam.data.dof.focus_object = target
tc = cam.constraints.new("TRACK_TO")
tc.target = target
tc.track_axis = "TRACK_NEGATIVE_Z"
tc.up_axis = "UP_Y"
for fr in range(1, FRAMES + 1, 4):
    t = (fr - 1) / (FRAMES - 1)
    e = t * t * (3 - 2 * t)
    kit.key(cam, "location", fr, Vector((1.25, -1.52, 1.28)).lerp(Vector((1.02, -1.18, 1.26)), e))

kit.render_settings(sc, samples=192)
sc.view_settings.exposure = 0.45
sc.cycles.volume_step_rate = 2.0
sc.cycles.volume_bounces = 1

# bake the shower so every machine renders the same drops, then pack everything
sc.frame_set(1)
with bpy.context.temp_override(scene=sc, active_object=em, object=em, point_cache=psm.particle_system.point_cache):
    bpy.ops.ptcache.bake(bake=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT, "head", tuple(round(v, 2) for v in head_c))
