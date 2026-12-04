"""AVITOR studio reference renders (canonical asset only), light-brown paint for the Kunwar card. Usage:
  python render_ref.py -- <view> <res> <spp> <out.png>     view: hero | front | side | rear | detail | bbox
"""
import math
import os
import sys

REPO = "/home/user/stk"
for _p in ("assets/standard/_lib", "film/lib"):
    sys.path.insert(0, os.path.join(REPO, _p))
os.environ.setdefault("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import lookdev  # noqa: E402
import std  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
view = args[0]
alpha = view.endswith("_alpha")  # transparent RGBA cut-out, backdrop becomes a shadow catcher
base = view[:-6] if alpha else view
res = int(args[1]) if len(args) > 1 else 400
spp = int(args[2]) if len(args) > 2 else 16
out = args[3] if len(args) > 3 else f"/tmp/avitor_{view}.png"

sc = std.reset()
C = sc.collection
lib = std.load_variant(os.path.join(REPO, "assets/standard/avitor/avitor.blend"), "STD_avitor__5tr_closed", "L_av")
inst = std.place(lib, "AVITOR", (0.0, 0.0, 0.0), 0.0, parent_coll=C)

# Kunwar card (Dev, 4 Dec): light-brown paint like the unit in Smeet's video; decals printed matte (vinyl), so the
# black letters and red/blue bars read true instead of picking up a grey sheen from the studio lights.
PAINT = tuple(float(x) for x in os.environ.get("PAINT", "0.468,0.386,0.244").split(","))
for m in bpy.data.materials:
    bs = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
    if not bs:
        continue
    if m.name.startswith("std_powder_coat") and not m.name.startswith("std_powder_coat_dark"):
        bs.inputs["Base Color"].default_value = (*PAINT, 1.0)
    if m.name in ("brand_wordmark_front_mat", "brand_delta_mat"):
        bs.inputs["Roughness"].default_value = 0.85
        bs.inputs["Specular IOR Level"].default_value = 0.15
        tex = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE")
        print("DECAL", m.name, tex.image.colorspace_settings.name, tex.image.alpha_mode)

# Dev, 4 Dec: the grey electrical box on the left side comes off (box, lid, screws, gland, conduit); nothing else changes.
for o in [o for o in lib.objects if o.name.startswith("ebox_")]:
    print("REMOVED", o.name)
    bpy.data.objects.remove(o, do_unlink=True)

# measured bounding box of the body (all mesh objects in the variant, world space at the origin)
lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
for o in lib.objects:
    if o.type != "MESH":
        continue
    M = std.world_of(o)
    for v in o.data.vertices:
        p = M @ v.co
        lo = Vector(map(min, lo, p))
        hi = Vector(map(max, hi, p))
off = lib.instance_offset
lo, hi = lo - off, hi - off
size = hi - lo
print(f"BBOX W(x)={size.x*1000:.0f} D(y)={size.y*1000:.0f} H(z)={size.z*1000:.0f} mm  lo={tuple(round(c,3) for c in lo)} hi={tuple(round(c,3) for c in hi)}")
if view == "bbox":
    sys.exit(0)
cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
H = hi.z

# seamless cyclorama: floor + curved cove + back wall, one mesh, light grey satin
bpy.ops.object.select_all(action="DESELECT")
verts, faces = [], []
R, W2, back, depth = 1.2, 8.0, 5.0, 6.0
prof = [(-depth, 0.0)]
for k in range(13):
    a = math.radians(90.0 * k / 12)
    prof.append((back - R + R * math.sin(a), R - R * math.cos(a)))
prof.append((back, 6.0))
for i, (y, z) in enumerate(prof):
    verts += [(-W2, y, z), (W2, y, z)]
    if i:
        b = 2 * (i - 1)
        faces.append((b, b + 1, b + 3, b + 2))
me = bpy.data.meshes.new("Cyc")
me.from_pydata(verts, [], faces)
me.update()
for p in me.polygons:
    p.use_smooth = True
cyc = bpy.data.objects.new("Cyc", me)
C.objects.link(cyc)
m = std._principled("cyc_grey", (0.80, 0.805, 0.815), rough=0.55, noise=0.0, unclamped=True)
cyc.data.materials.append(m)
if alpha:
    cyc.is_shadow_catcher = True
# turn the backdrop so the cove sits behind the camera's view
yaw = {"hero": 35.0, "front": 0.0, "side": 90.0, "rear": 145.0, "detail": 18.0}[base]
cyc.rotation_euler = (0, 0, math.radians(-yaw))

# world: dim neutral
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.5, 0.5, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25


def area(name, loc, tgt, energy, size, temp=5600.0):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size, size * 0.7
    ld.use_nodes = True
    bb = ld.node_tree.nodes.new("ShaderNodeBlackbody")
    bb.inputs["Temperature"].default_value = temp
    ld.node_tree.links.new(bb.outputs["Color"], ld.node_tree.nodes["Emission"].inputs["Color"])
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    C.objects.link(o)


def rot(x, y, deg):
    a = math.radians(deg)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


tgt = (cx, cy, H * 0.5)
# key from camera-left-front, fill from camera-right, rim from behind-above; all turned with the view
for nm, (x, y, z), e, s in (("Key", (-2.6, -2.4, 2.9), 900.0, 2.2), ("Fill", (2.9, -1.6, 1.6), 260.0, 2.6),
                            ("Rim", (1.2, 2.8, 2.8), 520.0, 1.6), ("Top", (0.0, 0.0, 3.6), 180.0, 2.0)):
    rx, ry = rot(x, y, -yaw)
    area(nm, (cx + rx, cy + ry, z), tgt, e, s)

# camera
dist = {"hero": 4.6, "front": 4.4, "side": 4.4, "rear": 4.6, "detail": 1.55}[base]
camz = {"hero": 1.15, "front": H * 0.55, "side": H * 0.55, "rear": 1.2, "detail": H * 0.72}[base]
lens = {"hero": 70.0, "front": 70.0, "side": 70.0, "rear": 70.0, "detail": 70.0}[base]
dx, dy = rot(0.0, -dist, -yaw)
cd = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cd)
C.objects.link(cam)
cam.location = (cx + dx, cy + dy, camz)
if base == "detail":
    aim = (cx - 0.05, cy, H * 0.70)
else:
    aim = (cx, cy, camz)
lookdev.aim_camera(cam, aim, lens_mm=lens, fstop=11.0, focus_dist=(Vector(tgt) - cam.location).length, shift_y=0.0, level=True)
cd.dof.use_dof = False
if base != "detail":
    # level camera at camz; shift so the body (0..H) is centred vertically
    cd.shift_y = ((H * 0.5) - camz) / (dist * 36.0 / lens)
sc.camera = cam

lookdev.setup_cycles(sc, res=(res, res), samples=spp, adaptive=0.02, exposure=0.0)
sc.view_settings.look = "AgX - Base Contrast" if "AgX - Base Contrast" in [x for x in ("AgX - Base Contrast",)] else sc.view_settings.look
try:
    sc.view_settings.look = "AgX - Medium Contrast"
except Exception:
    pass
sc.view_settings.exposure = float(os.environ.get("EV", "0.0"))
sc.render.film_transparent = alpha
if alpha:
    sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("WROTE", out)
