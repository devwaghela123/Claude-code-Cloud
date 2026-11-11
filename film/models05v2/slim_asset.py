"""Turn one downloaded asset (.blend or .glb) into a slim library file for Film 05 v2: only its meshes (+ their
materials), textures capped at MAX px, everything packed, saved compressed, with one root empty named after the asset.
Usage: blender/bpy python slim_asset.py <src> <name> <out.blend> [MAX]"""
import bpy, sys, os
src, name, out = sys.argv[-4], sys.argv[-3], sys.argv[-2]
MAX = int(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.endswith(".blend"):
    with bpy.data.libraries.load(src, link=False) as (a, b): b.objects = list(a.objects)
    for o in b.objects:
        if o is not None and o.type in ("MESH", "EMPTY", "CURVE"): bpy.context.collection.objects.link(o)
else:
    bpy.ops.import_scene.gltf(filepath=src)
# drop cameras/lights/backdrops: anything far larger than the asset's median object is a studio plane
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
import mathutils
def size(o): return max(o.dimensions)
if len(objs) > 1:
    s = sorted(size(o) for o in objs); med = s[len(s) // 2]
    for o in objs:
        if size(o) > 6 * med and size(o) > 3.0 and o.name.lower().find("sofa") < 0: bpy.data.objects.remove(o)
TRI = 150000
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
tot = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in meshes)
if tot > TRI:
    r = TRI / tot
    for o in meshes:
        md = o.modifiers.new("dec", "DECIMATE"); md.ratio = r
        bpy.context.view_layer.objects.active = o
        try:
            with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier="dec")
        except Exception as e: print("dec fail", o.name, e)
    print("decimated", tot, "->", sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in meshes))
import tempfile
tmp = tempfile.mkdtemp()
for img in list(bpy.data.images):
    if img.source != "FILE": continue
    try: img.reload(); w, h = img.size
    except Exception: continue
    if w == 0: continue
    k = min(1.0, MAX / max(w, h))
    if k < 1.0: img.scale(max(1, int(w * k)), max(1, int(h * k)))
    alpha = img.name.lower().find("alpha") >= 0 or img.name.lower().find("opacity") >= 0
    fmt, ext = ("PNG", ".png") if alpha else ("JPEG", ".jpg")
    path = os.path.join(tmp, f"{len(os.listdir(tmp))}{ext}")
    img.filepath_raw = path; img.file_format = fmt
    try:
        img.save()
        if img.packed_file: img.unpack(method="REMOVE")
        img.filepath = path; img.reload()
    except Exception as e: print("img save fail", img.name, e)
root = bpy.data.objects.new("ASSET_" + name, None); bpy.context.collection.objects.link(root)
for o in list(bpy.context.scene.objects):
    if o is not root and o.parent is None: o.parent = root
for o in bpy.context.scene.objects:
    if o.type == "MESH": o.data.update()
bpy.ops.outliner.orphans_purge(do_recursive=True) if hasattr(bpy.ops.outliner, "orphans_purge") else None
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
if os.path.exists(out + "1"): os.remove(out + "1")
print("SLIM", name, os.path.getsize(out) // 1024, "KB", len([o for o in bpy.context.scene.objects if o.type == "MESH"]), "meshes")
