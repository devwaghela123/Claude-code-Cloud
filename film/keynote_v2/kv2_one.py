"""Keynote v2: turn one scene script into a packed .blend for Modal, as a plate (1 frame) or a 60 fps camera move.

  python film/keynote_v2/kv2_one.py <scene> <out.blend> <spec-json>
  scene: ag:<name>      Antigravity scene (antigravity_method/scenes/render_<name>.py, built with --dry-run)
         nm8b:<n>,..    frames of film/keynote_v2/stills_nm8b.py (study=1, roof=2, laundry=3)
         py:<path>      any builder that leaves the scene built and a camera set (it must honour KV2_NO_SAVE=1)
  spec:  {"res": [w, h], "frames": N, "push": metres along the view, "rise": metres up, "pan_deg": yaw over the shot,
          "lights_up": seconds, "camera": name}
Plates are rendered bigger (2560x1440) so the edit can move slowly inside them at 60 fps without upscaling.
"""
import json
import math
import os
import runpy
import sys

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
scene_id, out_blend, spec = argv[0], argv[1], json.loads(argv[2])
os.environ.setdefault("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")

kind, name = scene_id.split(":", 1)
if kind == "ag":
    sys.argv = ["blender", "--", "--mode", "1080p", "--dry-run"]
    runpy.run_path(os.path.join(REPO, "antigravity_method", "scenes", f"render_{name}.py"), run_name="__main__")
elif kind == "nm8b":
    os.environ["KV2_NO_SAVE"] = "1"
    sys.argv = ["x", "--kv2"]
    runpy.run_path(os.path.join(REPO, "film", "keynote_v2", "stills_nm8b.py"), run_name="__main__")
elif kind == "py":
    os.environ["KV2_NO_SAVE"] = "1"
    sys.argv = ["x"] + spec.get("args", [])
    runpy.run_path(os.path.join(REPO, name), run_name="__main__")

sc = bpy.context.scene
if spec.get("camera"):
    sc.camera = bpy.data.objects[spec["camera"]]
cam = sc.camera
sc.timeline_markers.clear()
for o in bpy.data.objects:                       # one scene, one camera: drop other cameras' animation bindings
    if o.type == "CAMERA" and o is not cam and o.animation_data:
        o.animation_data_clear()
w, h = spec.get("res", (1920, 1080))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
N = int(spec.get("frames", 1))
sc.render.fps = 60
f0 = 1
if kind == "nm8b":                               # a plate on that still's own keyed frame (world / sun / exposure)
    f0 = int(spec.get("nm8b_frame", 1)); N = 1
if kind == "py" and N == 1 and spec.get("frame"):  # a plate of one shot of a multi-shot builder
    f0 = int(spec["frame"])
if spec.get("freeze_at"):                        # a multi-shot builder: take one shot's keyed light, then drop all keys
    sc.frame_set(int(spec["freeze_at"]))         # (drivers, e.g. the heat-shimmer noise, keep running)
    ids = list(bpy.data.scenes) + list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.worlds) + list(bpy.data.materials)
    ids += [i.node_tree for i in list(bpy.data.lights) + list(bpy.data.worlds) + list(bpy.data.materials) if getattr(i, "node_tree", None)]
    for idb in ids:
        if idb.animation_data and idb.animation_data.action:
            idb.animation_data.action = None
sc.frame_start, sc.frame_end = f0, f0 + N - 1
if N > 1:
    sc.render.motion_blur_shutter = 0.5
    sc.render.use_motion_blur = True
    sc.render.use_persistent_data = True
    m = cam.matrix_world.copy()
    fwd = (m.to_3x3() @ Vector((0, 0, -1))).normalized()
    fwd_h = Vector((fwd.x, fwd.y, 0)).normalized() if abs(fwd.z) < 0.95 else fwd
    p0 = cam.location.copy()
    p1 = p0 + fwd_h * spec.get("push", 0.0) + Vector((0, 0, spec.get("rise", 0.0)))
    r0 = cam.rotation_euler.copy()
    for f, p, yaw in ((1, p0, 0.0), (N, p1, math.radians(spec.get("pan_deg", 0.0)))):
        cam.location = p
        cam.rotation_euler = (r0.x, r0.y, r0.z + yaw)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    lu = spec.get("lights_up")
    if lu:                                       # the reveal: every light rises from dark over `lights_up` seconds
        for L in bpy.data.lights:
            e = L.energy
            L.energy = 0.0
            L.keyframe_insert("energy", frame=1)
            L.energy = e
            L.keyframe_insert("energy", frame=int(lu * 60))
# Dev, 27 Nov: pipes are physical, never glowing. Antigravity's scene scripts carry their own emissive pipe shader
# (ARCH_PIPE_*): cut every pipe material's emission so no pipe throws neon light on walls or pads.
for mt in bpy.data.materials:
    if mt.use_nodes and any(k in mt.name.upper() for k in ("ARCH_PIPE", "FLOW_PIPE", "PIPE_FLOW", "MEP_PIPE")):
        for n in mt.node_tree.nodes:
            if n.bl_idname == "ShaderNodeBsdfPrincipled":
                es = n.inputs["Emission Strength"]
                for l in list(es.links):
                    mt.node_tree.links.remove(l)
                es.default_value = 0.0
                print("KV2 pipe emission off:", mt.name)
if sc.camera is None:
    raise SystemExit("no camera")
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
json.dump({"frames": f"{f0}-{f0 + N - 1}"}, open(out_blend + ".json", "w"))
print("KV2 BLEND", scene_id, out_blend, f"{w}x{h}", N, "frames")
