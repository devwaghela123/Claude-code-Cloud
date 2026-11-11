import bpy, sys, math
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="film/mg/public/models05/avitor.glb")
for o in bpy.context.selected_objects: o.location.x += 0.0
bpy.ops.import_scene.gltf(filepath="film/mg/public/models05/tank.glb")
for o in bpy.context.selected_objects:
    if o.parent is None: o.location = (-0.95, 0.0, 0.0)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.device = "CPU"
sc.render.resolution_x, sc.render.resolution_y = 900, 700
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
env = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load("film/mg/public/pbr/kloofendal_48d_partly_cloudy_puresky_1k.hdr")
w.node_tree.links.new(env.outputs["Color"], w.node_tree.nodes["Background"].inputs["Color"])
bpy.ops.mesh.primitive_plane_add(size=20); fl = bpy.context.object; m = bpy.data.materials.new("f"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.35, 0.36, 1); fl.data.materials.append(m)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (1.9, -3.1, 1.25); cam.data.lens = 50
d = cam.location.copy(); import mathutils
t = mathutils.Vector((-0.3, 0, 0.62)); r = (t - cam.location).to_track_quat("-Z", "Y"); cam.rotation_euler = r.to_euler()
sun = bpy.data.objects.new("sun", bpy.data.lights.new("s", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (0.9, 0.2, 0.6)
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
