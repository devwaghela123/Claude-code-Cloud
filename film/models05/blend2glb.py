import bpy, sys
src, dst = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src, link=False) as (a, b): b.objects = [n for n in a.objects]
for o in b.objects:
    if o is not None and o.type in ("MESH", "EMPTY"): bpy.context.collection.objects.link(o)
for o in bpy.context.scene.objects: o.select_set(o.type == "MESH" or o.type == "EMPTY")
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", use_selection=True, export_apply=True)
print("ok", dst)
