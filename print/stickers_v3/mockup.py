"""Sticker mock-ups on the real AVITOR (5tr_closed, 1:1), local CPU render, $0.

  /home/user/bpyenv/bin/python print/stickers_v3/mockup.py            all shots
  SHOTS=01,10 RES=0.5 python ... mockup.py                             a few shots, half size (tests)

Sticker sizes are real: 6x6 in = 152.4 x 152.4 mm, 4x6 in = 101.6 mm tall x 152.4 mm long; the AVITOR wordmark is
10 x 4 in (254 x 101.6 mm) and the lockup 8 x 8 in (203.2 mm): at 6 in they read too small (Dev, 1 Dec).
Die-cut vinyl (transparent background), 0.6 mm proud of the panel. The machine's own wordmark and delta decals
are hidden in every shot; its functional labels (CHW / HW supply + return, danger, rating plate) stay on.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "assets", "standard", "_lib"))
import bpy               # noqa: E402
from mathutils import Vector   # noqa: E402

bpy.ops.wm.open_mainfile(filepath=os.path.join(REPO, "assets", "standard", "avitor", "avitor.blend"))
import std               # noqa: E402

ART = os.path.join(HERE, "art")
OUT = os.path.join(HERE, "mockups")
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene


def kids(o):
    for c in o.children:
        yield c
        yield from kids(c)


# --- keep only the 5tr_closed body at the origin
root = bpy.data.objects["STD_avitor__5tr_closed"]
for n in ("STD_avitor__8tr_closed", "STD_avitor__5tr_open", "STD_avitor__3tr_closed"):
    r = bpy.data.objects.get(n)
    if r:
        for o in list(kids(r)) + [r]:
            bpy.data.objects.remove(o, do_unlink=True)
for o in list(sc.objects):
    if o.type in ("CAMERA", "LIGHT") or (o.type == "MESH" and o.name.lower().startswith(("floor", "ground", "_studio"))):
        bpy.data.objects.remove(o, do_unlink=True)
root.location = (0, 0, 0)
for o in kids(root):
    if o.name.startswith(("brand_wordmark_front", "brand_delta")):
        o.hide_render = True

# --- studio: light grey sweep, soft sky, key / fill / rim
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
floor = bpy.context.active_object
floor.name = "floor"
floor.data.materials.append(std._principled("floor_mat", std._srgb("#6E747B"), rough=0.5, noise=0.02))


def area(name, loc, size, energy, color=(1, 1, 1), aim=(0, 0, 0.7)):
    l = bpy.data.lights.new(name, "AREA")
    l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", size, size * 0.7, energy, color
    o = bpy.data.objects.new(name, l)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


area("key", (-2.2, -2.6, 2.8), 2.2, 420, (1.0, 0.97, 0.93))
area("fill", (2.8, -1.8, 1.4), 2.6, 90, (0.93, 0.96, 1.0))
area("rim", (1.2, 2.8, 2.6), 1.6, 260, (0.9, 0.95, 1.0))
area("rim2", (-2.4, 2.2, 2.2), 1.6, 120, (1.0, 0.98, 0.95))
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
env = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
env.image = std.load_img(os.path.join(REPO, "assets", "library", "polyhaven", "hdri",
                                      "kloofendal_48d_partly_cloudy_puresky_2k.hdr"), "Linear Rec.709")
w.node_tree.links.new(env.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.22                        # the sky lights the machine ...
bg_cam = w.node_tree.nodes.new("ShaderNodeBackground")            # ... the camera sees plain light grey behind it
bg_cam.inputs["Color"].default_value = (*std._srgb("#7D838A"), 1)
bg_cam.inputs["Strength"].default_value = 1.0
lp = w.node_tree.nodes.new("ShaderNodeLightPath")
mix = w.node_tree.nodes.new("ShaderNodeMixShader")
w.node_tree.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
w.node_tree.links.new(bg.outputs[0], mix.inputs[1])
w.node_tree.links.new(bg_cam.outputs[0], mix.inputs[2])
w.node_tree.links.new(mix.outputs[0], w.node_tree.nodes["World Output"].inputs["Surface"])

# --- stickers: (art, w, h), placed on a face at (u, z) in panel coordinates
SIZE = {"6x6": (0.1524, 0.1524), "4x6": (0.1524, 0.1016), "4x10": (0.254, 0.1016), "8x8": (0.2032, 0.2032)}
FACE = {   # face -> (fixed coordinate, rotation, maps u -> (x, y))
    "front_up": (math.pi / 2, 0, 0),
    "front_lo": (math.pi / 2, 0, 0),
    "back": (math.pi / 2, 0, math.pi),
    "right": (math.pi / 2, 0, math.pi / 2),
    "left": (math.pi / 2, 0, -math.pi / 2),
}


def loc(face, u, z):
    if face == "front_up":
        return (u, -0.2216, z)
    if face == "front_lo":
        return (u, -0.2206, z)
    if face == "back":
        return (-u, 0.2206, z)      # u measured left -> right as seen from behind
    if face == "right":
        return (0.4866, u, z)
    return (-0.4866, -u, z)          # left face, u left -> right as seen from the left


def mat_tweak(ob):
    b = ob.active_material.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.32          # laminated vinyl, a soft sheen
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.25
        b.inputs["Coat Roughness"].default_value = 0.12


STICKERS = {}


def sticker(key, art, size, face, u, z):
    w_, h_ = SIZE[size]
    ob = std.image_plane(f"stk_{key}", os.path.join(ART, f"{art}_{size}.png"), w_, h_, loc(face, u, z), rot=FACE[face])
    mat_tweak(ob)
    ob.hide_render = True
    STICKERS[key] = ob


# Every placement used across the shots (face, u, z = sticker centre, metres).
# Dev, 1 Dec: brand marks on the front go top right only, never on the lower panel ("belly").
sticker("wm_up", "wordmark", "4x10", "front_up", 0.283, 1.33)     # AVITOR 10 x 4 in, front top right (Dev: bigger than 6 in)
sticker("lockup_up", "lockup", "8x8", "front_up", 0.29, 1.27)     # AVITOR lockup 8x8 in, front top right
sticker("sym6_up", "symbol", "6x6", "front_up", 0.30, 1.27)       # A 6x6, front top right
sticker("sym4_up", "symbol", "4x6", "front_up", 0.30, 1.29)       # A 4x6, front top right
sticker("sym6_back", "symbol", "6x6", "back", 0.29, 0.54)         # A 6x6, back lower panel top right (seen from behind)
sticker("sym4_back", "symbol", "4x6", "back", 0.29, 0.57)         # A 4x6, same spot
sticker("seal6_right", "seal", "6x6", "right", 0.0, 1.05)         # energy-saving seal 6 in, right side
sticker("seal4_right", "seal", "4x6", "right", 0.0, 1.08)         # energy-saving seal 4 in, right side

# --- shots: id, title, visible stickers, camera (target, azimuth deg, elevation deg, distance, lens)
FULL = (0, 0, 0.70)
UR = (0.22, -0.22, 1.18)          # close-up aim: front top right, with the fan and the cabinet edge in frame
SHOTS = [
    ("01", "Option A - AVITOR 10x4 in, front top right", ["wm_up"], (FULL, 28, 10, 3.3, 40)),
    ("02", "Option A - AVITOR lockup 8x8 in, front top right", ["lockup_up"], (FULL, -26, 12, 3.3, 40)),
    ("03", "Option B - AVITOR front + A 6x6 back (rear view)", ["wm_up", "sym6_back"], (FULL, 148, 10, 3.3, 40)),
    ("04", "Option B - AVITOR front + A 4x6 back (rear-left view)", ["wm_up", "sym4_back"], (FULL, -146, 12, 3.4, 40)),
    ("05", "Option C - A symbol 6x6, front top right", ["sym6_up"], (FULL, 32, 6, 3.3, 40)),
    ("06", "Option C - A symbol 4x6, front top right", ["sym4_up"], (FULL, -20, 14, 3.3, 40)),
    ("07", "AVITOR front + energy-saving seal 6 in, right side", ["wm_up", "seal6_right"], (FULL, 58, 10, 3.3, 40)),
    ("08", "A 6x6 front + energy-saving seal 4 in, right side", ["sym6_up", "seal4_right"], (FULL, 50, 16, 3.3, 40)),
    ("09", "Left side - CHW / HW inlet + outlet labels, AVITOR front", ["wm_up"], (FULL, -62, 8, 3.3, 40)),
    # close-ups: the sticker reads clearly, with enough machine round it to judge size and place
    ("10", "Close-up - AVITOR 10x4 in, front top right", ["wm_up"], (UR, 20, 6, 1.0, 50)),
    ("11", "Close-up - AVITOR lockup 8x8 in, front top right", ["lockup_up"], (UR, -20, 6, 1.0, 50)),
    ("12", "Close-up - A 6x6 on the back + rating plate", ["sym6_back"], ((0.0, 0.22, 0.45), 160, 8, 1.15, 50)),
    ("13", "Close-up - energy-saving seal 6 in, right side", ["seal6_right"], ((0.48, -0.05, 1.0), 62, 6, 1.0, 50)),
    ("14", "Close-up - left side CHW / HW inlet + outlet labels", [], ((-0.49, -0.02, 0.50), -72, 4, 1.05, 50)),
    ("15", "Close-up - A symbol 6x6, front top right", ["sym6_up"], (UR, 24, 4, 1.0, 50)),
    ("16", "Close-up - A symbol 4x6, front top right", ["sym4_up"], (UR, -14, 10, 1.0, 50)),
    ("17", "Close-up - corner: AVITOR front + seal 6 in right side", ["wm_up", "seal6_right"], ((0.46, -0.20, 1.12), 45, 8, 1.25, 50)),
]

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.sensor_width = 36
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SPP", 28))
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = -0.35
scale = float(os.environ.get("RES", 1.0))
sc.render.resolution_x, sc.render.resolution_y = int(1500 * scale), int(1000 * scale)
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 92

want = set(os.environ["SHOTS"].split(",")) if os.environ.get("SHOTS") else None
for sid, title, vis, (tgt, az, el, dist, lens) in SHOTS:
    if want and sid not in want:
        continue
    for k, ob in STICKERS.items():
        ob.hide_render = k not in vis
    a, e = math.radians(az), math.radians(el)
    t = Vector(tgt)
    cam.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, f"{sid}.jpg")
    bpy.ops.render.render(write_still=True)
    print("SHOT", sid, title, flush=True)
