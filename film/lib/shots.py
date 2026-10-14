"""Shot cameras: eased moves, a breath of handheld drift, markers that switch cameras per shot."""
import math
import random

import bpy
from mathutils import Vector


def ease(t):
    """Apple-like move: soft start, long glide, soft landing (quintic smootherstep)."""
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (t * 6 - 15) + 10)


def _drift(seed, f, amp):
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in range(6)]
    return Vector((
        amp * (math.sin(f * 0.031 + ph[0]) + 0.5 * math.sin(f * 0.077 + ph[1])),
        amp * (math.sin(f * 0.027 + ph[2]) + 0.5 * math.sin(f * 0.069 + ph[3])),
        amp * (math.sin(f * 0.035 + ph[4]) + 0.5 * math.sin(f * 0.083 + ph[5])),
    ))


def camera_shot(sc, coll, name, start, length, pos_fn, tgt_fn, lens, fstop, drift=0.004):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.sensor_width = 36
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = fstop
    cam_data.dof.aperture_blades = 7
    cam_data.clip_start = 0.02
    cam = bpy.data.objects.new(name, cam_data)
    coll.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_target", None)
    coll.objects.link(tgt)
    cam_data.dof.focus_object = tgt
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    seed = hash(name) & 0xFFFF
    for i in range(length):
        f = start + i
        e = ease(i / max(1, length - 1))
        cam.location = pos_fn(e) + _drift(seed, f, drift)
        tgt.location = tgt_fn(e) + _drift(seed + 1, f, drift * 0.6)
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
    m = sc.timeline_markers.new(name, frame=start)
    m.camera = cam
    if sc.camera is None:
        sc.camera = cam
    return cam


def render_defaults(sc, samples=160):
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.render.use_persistent_data = True
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.cycles.max_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
