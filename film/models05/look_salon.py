import bpy, sys, mathutils
out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="film/mg/public/models05/salon.glb")
for o in bpy.data.objects:
    if o.name.split(".")[0] in ("ceiling", "slab_top", "upper", "shutter") or (o.parent and o.parent.name.split(".")[0] in ("upper", "shutter")): o.hide_render = True
for n, f in (("A_avitor", "avitor"), ("A_tank", "tank")):
    a = bpy.data.objects.get(n); bpy.ops.import_scene.gltf(filepath=f"film/mg/public/models05/{f}.glb")
    for o in bpy.context.selected_objects:
        if o.parent is None: o.location = a.matrix_world.translation
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 1100, 700
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.2
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (9.0, -9.0, 15.0); cam.data.lens = 26
t = mathutils.Vector((0, 8.5, 0)); cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
sun = bpy.data.objects.new("sun", bpy.data.lights.new("s", "SUN")); sc.collection.objects.link(sun); sun.data.energy = 3; sun.rotation_euler = (0.6, 0.3, 0.8)
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
