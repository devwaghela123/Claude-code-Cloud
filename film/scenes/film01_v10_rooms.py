"""Film 01 v10: the 4BHK's other rooms, each built on its own so its blend stays small.

  python film01_v10_rooms.py -- <out.blend> <shot>      env: ASSETS (fresh Poly Haven set)
  shots: bath_vrf (the master bathroom with its geyser) · bath_avitor (same frame, no geyser, the rain shower running)
         shower (closer, steam) · bedroom (cassette, sheer curtain moving in the cool air) · kitchen (hot tap, steam)

Built and rendered with bpy 5.2. Same night city as the living room (lib/city.py).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
import bpy
from mathutils import Vector
import avitor
import city
import kit
import shots

OUT, SHOT = sys.argv[-2], sys.argv[-1]
A = os.environ["ASSETS"]
MD = f"{A}/models"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection
M = avitor.materials()


def tex(name):
    return kit.material_from(f"{A}/tex/{name}/{name}_2k.blend")


def emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def marble(name, base=(0.87, 0.86, 0.84), vein=(0.62, 0.61, 0.60), rough=0.10, scale=1.4, tiles=(1.2, 2.4)):
    """Book-matched white marble slabs (Statuario-like): soft grey veins, a hairline joint."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    pb = nt.nodes["Principled BSDF"]
    pb.inputs["Roughness"].default_value = rough
    co = nt.nodes.new("ShaderNodeTexCoord")
    warp = nt.nodes.new("ShaderNodeTexNoise")                      # distort the cells so the veins wander
    warp.inputs["Scale"].default_value, warp.inputs["Detail"].default_value = 1.2 * scale, 6.0
    nt.links.new(co.outputs["Object"], warp.inputs["Vector"])
    mixv = nt.nodes.new("ShaderNodeMix")
    mixv.data_type = "VECTOR"
    mixv.inputs["Factor"].default_value = 0.45
    nt.links.new(co.outputs["Object"], mixv.inputs[4])
    nt.links.new(warp.outputs["Color"], mixv.inputs[5])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.6 * scale
    nt.links.new(mixv.outputs[1], vo.inputs["Vector"])
    vr = nt.nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].position, vr.color_ramp.elements[0].color = 0.0, (*vein, 1)
    vr.color_ramp.elements[1].position, vr.color_ramp.elements[1].color = 0.035, (*base, 1)
    nt.links.new(vo.outputs["Distance"], vr.inputs["Fac"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = tiles
    br.inputs["Mortar Size"].default_value = 0.0018
    br.inputs["Mortar"].default_value = (0.45, 0.44, 0.42, 1)
    br.offset = 0.0
    nt.links.new(co.outputs["Object"], br.inputs["Vector"])
    nt.links.new(vr.outputs["Color"], br.inputs["Color1"])
    nt.links.new(vr.outputs["Color"], br.inputs["Color2"])
    nt.links.new(br.outputs["Color"], pb.inputs["Base Color"])
    return m


def wood(name, color=(0.36, 0.22, 0.13), rough=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    pb = nt.nodes["Principled BSDF"]
    pb.inputs["Roughness"].default_value = rough
    co = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 22.0)
    nt.links.new(co.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value = 3.0, 6.0
    wv.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    vr = nt.nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].color = (color[0] * 0.65, color[1] * 0.65, color[2] * 0.65, 1)
    vr.color_ramp.elements[1].color = (*color, 1)
    nt.links.new(wv.outputs["Fac"], vr.inputs["Fac"])
    nt.links.new(vr.outputs["Color"], pb.inputs["Base Color"])
    return m


def water_mat(name="water"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.96, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.33
    b.inputs["Transmission Weight"].default_value = 1.0
    return m


def steam(name, mn, mx, density=0.06):
    """A soft, slowly drifting cloud of steam (low-density volume with moving noise)."""
    ob = avitor.box(name, C, mn, mx, M["dark"], bevel=0)
    m = bpy.data.materials.new(name + "_vol")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.95, 0.95, 0.95, 1)
    co = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(co.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 3.0, 4.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rg = nt.nodes.new("ShaderNodeValToRGB")
    rg.color_ramp.elements[0].position, rg.color_ramp.elements[1].position = 0.45, 0.75
    nt.links.new(nz.outputs["Fac"], rg.inputs["Fac"])
    gz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Generated"], gz.inputs["Vector"])
    fall = nt.nodes.new("ShaderNodeMath")
    fall.operation = "SUBTRACT"
    fall.inputs[0].default_value = 1.0
    nt.links.new(gz.outputs["Z"], fall.inputs[1])                # thicker low, thinning as it rises
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(rg.outputs["Color"], mul.inputs[0])
    nt.links.new(fall.outputs[0], mul.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.inputs[1].default_value = density
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(mul2.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    for f, z in ((1, 0.0), (301, 1.6)):                          # the steam rises
        mp.inputs["Location"].default_value[2] = -z
        mp.inputs["Location"].keyframe_insert("default_value", index=2, frame=f)
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob


def water_stream(name, origin, size, n=40, length=1.0, r=0.0012, speed=3.0):
    """Falling water as thin glass rods whose surface is broken into streaks that slide down: no particles, so any
    frame renders the same on any machine (a particle cache would restart on every GPU)."""
    import random
    random.seed(len(name))
    m = bpy.data.materials.new(name + "_water")
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    wb = nt.nodes["Principled BSDF"]
    wb.inputs["Base Color"].default_value = (0.93, 0.97, 1.0, 1)
    wb.inputs["Roughness"].default_value = 0.03
    wb.inputs["IOR"].default_value = 1.33
    wb.inputs["Transmission Weight"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    co = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (40.0, 40.0, 2.5)          # long streaks along the fall
    nt.links.new(co.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 3.0, 2.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rg = nt.nodes.new("ShaderNodeValToRGB")
    rg.color_ramp.elements[0].position, rg.color_ramp.elements[1].position = 0.48, 0.58
    nt.links.new(nz.outputs["Fac"], rg.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(rg.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(wb.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    for f, z in ((1, 0.0), (301, speed * 10.0)):
        mp.inputs["Location"].default_value[2] = z
        mp.inputs["Location"].keyframe_insert("default_value", index=2, frame=f)
    linear_keys(nt)
    x0, y0, z0 = origin
    for i in range(n):
        dx, dy = (random.uniform(-1, 1) * size[0], random.uniform(-1, 1) * size[1])
        ln = length * random.uniform(0.92, 1.0)
        rod = avitor.cyl(f"{name}_{i}", C, r * random.uniform(0.7, 1.3), ln, (x0 + dx, y0 + dy, z0 - ln / 2), (0, 0, 0), m, verts=8)
        rod.visible_shadow = False
    return m


def linear_keys(idblock):
    ad = getattr(idblock, "animation_data", None)
    act = ad.action if ad else None
    if not act:
        return
    curves = list(getattr(act, "fcurves", []) or [])
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                curves += list(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def downlight(x, y, z, energy=60, color=(1.0, 0.80, 0.58), size=0.10):
    bpy.ops.object.light_add(type="AREA", location=(x, y, z - 0.01))
    L = bpy.context.object
    L.data.shape, L.data.size, L.data.energy, L.data.color = "DISK", size, energy, color
    avitor.cyl("downlight", C, 0.045, 0.006, (x, y, z - 0.002), (0, 0, 0), emit(f"dl_{x}_{y}", (1.0, 0.86, 0.66), 4.0), verts=32)
    return L


def cassette(cx, cy, z, w=1.18, d=0.465):
    """1-way linear cassette in the false ceiling (same as the living room's)."""
    ceil = avitor.mat_basic("cas_white", (0.80, 0.79, 0.77), rough=0.75)
    avitor.box("cas_panel", C, (cx - w / 2, cy - d / 2, z - 0.025), (cx + w / 2, cy + d / 2, z), ceil, bevel=0.005)
    avitor.box("cas_slot", C, (cx - w / 2 + 0.08, cy - d / 2 + 0.07, z - 0.029), (cx + w / 2 - 0.08, cy - d / 2 + 0.16, z - 0.025), M["dark"], bevel=0.001)
    avitor.box("cas_louvre", C, (cx - w / 2 + 0.09, cy - d / 2 + 0.075, z - 0.036), (cx + w / 2 - 0.09, cy - d / 2 + 0.155, z - 0.029), ceil, bevel=0.002)
    avitor.box("cas_grille", C, (cx - w / 2 + 0.08, cy - d / 2 + 0.22, z - 0.028), (cx + w / 2 - 0.08, cy + d / 2 - 0.03, z - 0.025),
               avitor.mat_basic("cas_grille", (0.62, 0.62, 0.60), 0.6), bevel=0.001)


def room_box(x0, y0, x1, y1, h, floor_m, wall_m, ceil_m, skip=()):
    T = 0.15
    kit.slab("floor", C, (x0, y0, -0.02), (x1, y1, 0.0), floor_m, tile=1.6)
    kit.slab("ceiling", C, (x0, y0, h), (x1, y1, h + 0.02), ceil_m)
    walls = {"S": ((x0, y0 - T, 0), (x1, y0, h)), "N": ((x0, y1, 0), (x1, y1 + T, h)),
             "W": ((x0 - T, y0, 0), (x0, y1, h)), "E": ((x1, y0, 0), (x1 + T, y1, h))}
    for k, (mn, mx) in walls.items():
        if k not in skip:
            kit.slab(f"wall_{k}", C, mn, mx, wall_m, tile=2.4)


SHOTS = {
    # name: frames, cam from, cam to, target from, target to, lens, f-stop
    "bath_vrf": (285, (2.40, 0.22, 1.62), (2.25, 0.55, 1.60), (0.55, 2.55, 1.62), (0.60, 2.55, 1.62), 20, 4.0),
    "bath_avitor": (150, (2.25, 0.55, 1.60), (2.23, 0.60, 1.60), (0.60, 2.55, 1.62), (0.60, 2.55, 1.62), 20, 4.0),
    "shower": (102, (0.70, 1.70, 1.45), (0.82, 1.85, 1.50), (1.80, 2.95, 1.35), (1.80, 2.95, 1.40), 30, 2.8),
    "bedroom": (102, (3.85, 4.30, 1.45), (3.70, 4.10, 1.42), (1.60, 1.00, 1.70), (1.65, 1.05, 1.70), 18, 4.0),
    "kitchen": (102, (0.45, 0.55, 1.45), (0.52, 0.68, 1.40), (1.20, 1.90, 1.12), (1.20, 1.90, 1.10), 40, 2.8),
}
STATE = "vrf" if SHOT == "bath_vrf" else "avitor"
plaster = avitor.mat_basic("wall_paint", (0.80, 0.78, 0.74), rough=0.85)   # smooth putty-and-paint finish
gyp = avitor.mat_basic("gypsum", (0.82, 0.81, 0.79), rough=0.8)

if SHOT.startswith(("bath", "shower")):
    # ------------------------------------------------------------ master bathroom, 2.6 x 3.4 m, marble slabs
    X1, Y1, H = 2.6, 3.4, 2.7
    wall_marble = marble("bath_marble")
    floor_stone = marble("bath_floor", base=(0.42, 0.41, 0.40), vein=(0.26, 0.25, 0.25), rough=0.18, scale=0.5, tiles=(0.8, 0.8))
    room_box(0, 0, X1, Y1, H, floor_stone, wall_marble, gyp)
    # walk-in shower at the back (y 2.3-3.4): a clear glass screen in a slim black frame, rain head and mixer
    blackm = avitor.mat_basic("frame_black", (0.02, 0.02, 0.022), rough=0.3, metal=0.6)
    brass = avitor.mat_basic("brushed_brass", (0.70, 0.52, 0.30), rough=0.30, metal=1.0)
    glass = kit.glass_material("shower_glass")
    kit.slab("shower_glass", C, (0.95, 2.28, 0.0), (X1, 2.29, 2.10), glass)
    kit.slab("shower_frame_top", C, (0.95, 2.27, 2.10), (X1, 2.30, 2.13), blackm)
    kit.slab("shower_frame_v", C, (0.94, 2.27, 0.0), (0.97, 2.30, 2.13), blackm)
    kit.slab("shower_floor", C, (0.0, 2.30, 0.0), (X1, Y1, 0.004), floor_stone, tile=1.6)
    kit.slab("shower_drain", C, (0.3, 3.30, 0.004), (2.3, 3.34, 0.006), M["steel"])
    head_c = (1.75, 2.90, H - 0.02)
    avitor.box("rain_head", C, (head_c[0] - 0.15, head_c[1] - 0.15, H - 0.035), (head_c[0] + 0.15, head_c[1] + 0.15, H - 0.02), brass, bevel=0.004)
    avitor.box("mixer_plate", C, (1.70, Y1 - 0.012, 1.00), (1.80, Y1, 1.22), brass, bevel=0.004)
    avitor.cyl("mixer_knob", C, 0.022, 0.05, (1.75, Y1 - 0.035, 1.12), (math.pi / 2, 0, 0), brass, verts=32, bevel=0.004)
    avitor.box("niche", C, (0.35, Y1 - 0.004, 1.05), (1.15, Y1, 1.38), avitor.mat_basic("niche_back", (0.30, 0.29, 0.28), 0.3), bevel=0)
    # floating vanity on the left wall: walnut, stone top, a vessel basin, a tall spout, a backlit mirror
    walnut = wood("walnut")
    avitor.box("vanity", C, (0.0, 0.40, 0.42), (0.55, 1.85, 0.86), walnut, bevel=0.006)
    avitor.box("vanity_top", C, (0.0, 0.38, 0.86), (0.58, 1.87, 0.89), marble("vanity_stone", base=(0.20, 0.19, 0.19), vein=(0.35, 0.34, 0.33), rough=0.15), bevel=0.004)
    bowl = avitor.cyl("basin", C, 0.21, 0.13, (0.30, 1.12, 0.955), (0, 0, 0), avitor.mat_basic("ceramic", (0.92, 0.92, 0.91), 0.15), verts=64, bevel=0.03)
    avitor.cyl("basin_in", C, 0.19, 0.11, (0.30, 1.12, 0.975), (0, 0, 0), avitor.mat_basic("ceramic_in", (0.88, 0.88, 0.87), 0.12), verts=64, bevel=0.02)
    avitor.cyl("spout_v", C, 0.012, 0.32, (0.07, 1.12, 1.05), (0, 0, 0), brass, verts=24)
    avitor.cyl("spout_h", C, 0.011, 0.20, (0.17, 1.12, 1.20), (0, math.pi / 2, 0), brass, verts=24)
    avitor.box("mirror", C, (0.0, 0.62, 1.10), (0.02, 1.62, 2.05), avitor.mat_basic("mirror", (0.95, 0.95, 0.95), 0.02, 1.0), bevel=0.01)
    kit.slab("mirror_glow", C, (0.0, 0.60, 1.08), (0.006, 1.64, 2.07), emit("mirror_led", (1.0, 0.86, 0.68), 3.0))
    for (x, y) in ((1.3, 0.8), (1.3, 1.8), (1.75, 2.9)):
        downlight(x, y, H, energy=55)
    bpy.ops.object.light_add(type="AREA", location=(1.6, 1.4, H - 0.05))
    f = bpy.context.object
    f.data.size, f.data.energy, f.data.color = 1.6, 40, (1.0, 0.86, 0.70)
    f.visible_camera = f.visible_glossy = False
    kit.append_asset(f"{MD}/potted_plant_04/potted_plant_04_1k.blend", C, (0.28, 2.05, 0.0)) if os.path.isdir(f"{MD}/potted_plant_04") else None
    if STATE == "vrf":
        # the geyser: a white storage heater high on the right wall, its lamp on, pipes down into the wall
        gm = avitor.mat_powder("geyser_shell", (0.92, 0.92, 0.90), rough=0.25)
        gx, gy, gz = 0.20, 2.05, 2.22
        avitor.cyl("geyser", C, 0.19, 0.62, (gx, gy, gz), (math.pi / 2, 0, 0), gm, verts=64, bevel=0.06)
        avitor.box("geyser_band", C, (gx + 0.15, gy - 0.30, gz - 0.06), (gx + 0.195, gy - 0.18, gz + 0.06), avitor.mat_basic("geyser_panel", (0.15, 0.15, 0.16), 0.3), bevel=0.01)
        lamp = emit("geyser_lamp", (1.0, 0.25, 0.05), 6.0)
        avitor.cyl("geyser_lamp", C, 0.010, 0.006, (gx + 0.198, gy - 0.24, gz), (0, math.pi / 2, 0), lamp, verts=24)
        for dy in (-0.15, 0.15):
            avitor.cyl("geyser_pipe", C, 0.011, 0.45, (gx - 0.05, gy + dy, gz - 0.40), (0, 0, 0), M["steel"], verts=24)
        for side in (-1, 1):
            avitor.box("geyser_bracket", C, (0.0, gy + side * 0.22 - 0.02, gz - 0.12), (0.03, gy + side * 0.22 + 0.02, gz + 0.12), M["steel"], bevel=0.003)
    else:
        if SHOT in ("bath_avitor", "shower"):
            water_stream("rain", (head_c[0], head_c[1], H - 0.04), (0.13, 0.13), n=110, length=H - 0.05, r=0.0017)
            steam("shower_steam", (1.0, 2.32, 0.0), (X1 - 0.02, Y1 - 0.02, 2.5), density=0.16 if SHOT == "shower" else 0.10)

elif SHOT == "bedroom":
    # ------------------------------------------------------------ master bedroom, 4.2 x 4.6 m, night window, cassette
    X1, Y1, H = 4.2, 4.6, 2.75
    parquet = tex("rectangular_parquet")
    room_box(0, 0, X1, Y1, H, parquet, plaster, gyp, skip=("N",))
    blackm = avitor.mat_basic("frame_black", (0.02, 0.02, 0.022), rough=0.3, metal=0.6)
    glass = kit.glass_material()
    kit.slab("win_glass", C, (0.0, Y1 + 0.05, 0.0), (X1, Y1 + 0.07, H), glass)
    for x in (0.0, X1 / 2, X1):
        kit.slab("mullion", C, (x - 0.025, Y1 + 0.03, 0.0), (x + 0.025, Y1 + 0.09, H), blackm)
    # sheer curtain on the left half, waving gently in the cassette's cool air
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.45, Y1 - 0.12, H / 2 - 0.02))
    cur = bpy.context.object
    cur.rotation_euler = (math.pi / 2, 0, 0)
    cur.scale = (0.8, H - 0.06, 1)
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    sub = cur.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 4
    sub.subdivision_type = "SIMPLE"
    wavem = cur.modifiers.new("folds", "WAVE")
    wavem.use_x, wavem.use_y, wavem.use_normal = True, False, True
    wavem.height, wavem.width, wavem.narrowness, wavem.speed = 0.05, 0.16, 1.0, 0.010
    sheer = bpy.data.materials.new("sheer")
    sheer.use_nodes = True
    sb = sheer.node_tree.nodes["Principled BSDF"]
    sb.inputs["Base Color"].default_value = (0.92, 0.90, 0.86, 1)
    sb.inputs["Alpha"].default_value = 0.55
    sb.inputs["Roughness"].default_value = 0.8
    sb.inputs["Transmission Weight"].default_value = 0.3
    cur.data.materials.append(sheer)
    # bed: upholstered headboard, a white duvet, pillows; walnut side tables, brass lamps
    linen = avitor.mat_basic("linen", (0.90, 0.89, 0.86), rough=0.85)
    fabric = avitor.mat_basic("headboard_fabric", (0.55, 0.47, 0.38), rough=0.9)
    walnut = wood("walnut")
    bx0, bx1, by0, by1 = 1.10, 3.10, 0.0, 2.15
    avitor.box("headboard", C, (bx0 - 0.25, 0.0, 0.0), (bx1 + 0.25, 0.10, 1.25), fabric, bevel=0.03)
    avitor.box("bed_base", C, (bx0, 0.10, 0.12), (bx1, by1, 0.42), walnut, bevel=0.02)
    avitor.box("mattress", C, (bx0 + 0.02, 0.12, 0.42), (bx1 - 0.02, by1 - 0.02, 0.62), linen, bevel=0.05, segs=4)
    avitor.box("duvet", C, (bx0 - 0.03, 0.75, 0.58), (bx1 + 0.03, by1 + 0.04, 0.68), linen, bevel=0.05, segs=4)
    avitor.box("throw", C, (bx0 - 0.04, 1.65, 0.66), (bx1 + 0.04, 1.95, 0.70), avitor.mat_basic("throw", (0.30, 0.33, 0.36), 0.9), bevel=0.02)
    for x in (bx0 + 0.50, bx1 - 0.50):
        avitor.box("pillow", C, (x - 0.36, 0.14, 0.60), (x + 0.36, 0.44, 0.80), linen, bevel=0.07, segs=4)
    for x in (bx0 - 0.55, bx1 + 0.05):
        avitor.box("side_table", C, (x, 0.05, 0.0), (x + 0.5, 0.50, 0.52), walnut, bevel=0.01)
        avitor.cyl("lamp_base", C, 0.07, 0.30, (x + 0.25, 0.25, 0.67), (0, 0, 0), avitor.mat_basic("brass", (0.70, 0.52, 0.30), 0.3, 1.0), verts=32)
        avitor.cyl("lamp_shade", C, 0.16, 0.24, (x + 0.25, 0.25, 0.94), (0, 0, 0), emit(f"shade_{x}", (1.0, 0.76, 0.50), 2.5), verts=48)
        bpy.ops.object.light_add(type="POINT", location=(x + 0.25, 0.25, 0.94))
        bpy.context.object.data.energy, bpy.context.object.data.color = 40, (1.0, 0.72, 0.45)
        bpy.context.object.data.shadow_soft_size = 0.15
    kit.append_asset(f"{MD}/GreenChair_01/GreenChair_01_1k.blend", C, (3.55, 3.55, 0.0), rot_z=math.radians(200))
    for i in range(int((X1 - 0.2) / 0.09)):                     # walnut slat wall behind the bed
        x = 0.10 + i * 0.09
        avitor.box("slat", C, (x, 0.0, 0.0), (x + 0.05, 0.035, H - 0.05), walnut, bevel=0.003)
    avitor.box("rug", C, (0.75, 0.9, 0.0), (3.45, 3.4, 0.012), avitor.mat_basic("rug", (0.55, 0.52, 0.47), 0.95), bevel=0.004)
    avitor.box("bench", C, (1.35, 2.25, 0.0), (2.85, 2.65, 0.45), fabric, bevel=0.02)
    # false ceiling with a cove, the linear cassette over the foot of the bed
    kit.slab("cove", C, (0.10, 0.06, H - 0.012), (X1 - 0.10, 0.10, H - 0.002), emit("cove_led", (1.0, 0.78, 0.55), 6.0))
    cassette(2.10, 2.70, H)
    for (x, y) in ((0.8, 3.4), (3.4, 3.4)):
        downlight(x, y, H, energy=35)
    city.night_world(sc)
    city.towers(C, (2.1, Y1), arc=(10, 170))
    bpy.ops.object.light_add(type="AREA", location=(2.1, Y1 + 1.2, 2.0))
    sky = bpy.context.object
    sky.rotation_euler = (math.radians(-80), 0, 0)
    sky.data.size, sky.data.energy, sky.data.color = 3.0, 60, (0.55, 0.65, 1.0)
    sky.visible_camera = sky.visible_glossy = sky.visible_transmission = False

elif SHOT == "kitchen":
    # ------------------------------------------------------------ kitchen sink corner: quartz top, pull-down tap, steam
    X1, Y1, H = 2.6, 2.2, 2.7
    room_box(0, 0, X1, Y1, H, marble("kitchen_floor", rough=0.10, scale=0.9, tiles=(1.2, 0.6)), plaster, gyp)
    quartz = avitor.mat_basic("quartz", (0.88, 0.87, 0.85), rough=0.18)
    lacquer = avitor.mat_basic("lacquer_sage", (0.36, 0.42, 0.38), rough=0.35)
    splash = tex("long_white_tiles")
    steel = M["steel"]
    kit.slab("splash", C, (0.0, Y1 - 0.02, 0.92), (X1, Y1, 1.55), splash, tile=0.6)
    avitor.box("base_units", C, (0.0, Y1 - 0.62, 0.10), (X1, Y1 - 0.02, 0.88), lacquer, bevel=0.004)
    for x in (0.65, 1.30, 1.95):
        avitor.box("door_gap", C, (x - 0.002, Y1 - 0.625, 0.12), (x + 0.002, Y1 - 0.62, 0.86), M["dark"], bevel=0)
    top = avitor.box("worktop", C, (0.0, Y1 - 0.64, 0.88), (X1, Y1 - 0.02, 0.92), quartz, bevel=0.003)
    sink_x, sink_y = 1.20, Y1 - 0.34
    avitor.box("sink", C, (sink_x - 0.38, sink_y - 0.21, 0.70), (sink_x + 0.38, sink_y + 0.21, 0.921), steel, bevel=0.01)
    avitor.box("sink_in", C, (sink_x - 0.36, sink_y - 0.19, 0.72), (sink_x + 0.36, sink_y + 0.19, 0.925), avitor.mat_basic("sink_dark", (0.30, 0.30, 0.30), 0.25, 1.0), bevel=0.02)
    tap_x, tap_y = sink_x, Y1 - 0.08
    black_tap = avitor.mat_basic("tap_black", (0.03, 0.03, 0.035), 0.35, 0.6)
    avitor.cyl("tap_body", C, 0.022, 0.30, (tap_x, tap_y, 1.07), (0, 0, 0), black_tap, verts=32)
    avitor.poly_tube("tap_arc", C, avitor.rounded_path([(tap_x, tap_y, 1.20), (tap_x, tap_y, 1.38), (tap_x, tap_y - 0.24, 1.38), (tap_x, tap_y - 0.24, 1.26)], 0.08), 0.014, black_tap)
    avitor.box("tap_lever", C, (tap_x + 0.02, tap_y - 0.01, 1.12), (tap_x + 0.10, tap_y + 0.01, 1.135), black_tap, bevel=0.003)
    water_stream("tap_water", (tap_x, tap_y - 0.24, 1.25), (0.006, 0.006), n=10, length=0.52, r=0.0022)
    steam("tap_steam", (sink_x - 0.30, sink_y - 0.20, 0.78), (sink_x + 0.30, sink_y + 0.20, 1.45), density=0.14)
    avitor.box("upper_units", C, (0.0, Y1 - 0.36, 1.62), (X1, Y1 - 0.02, 2.40), lacquer, bevel=0.004)
    kit.slab("under_led", C, (0.05, Y1 - 0.30, 1.605), (X1 - 0.05, Y1 - 0.26, 1.62), emit("under_led", (1.0, 0.82, 0.60), 8.0))
    bpy.ops.object.light_add(type="AREA", location=(X1 / 2, Y1 - 0.25, 1.60))
    ul = bpy.context.object
    ul.data.shape, ul.data.size, ul.data.size_y, ul.data.energy, ul.data.color = "RECTANGLE", X1 - 0.2, 0.06, 45, (1.0, 0.80, 0.58)
    ul.rotation_euler = (0, 0, 0)
    ul.visible_camera = False
    kit.append_asset(f"{MD}/brass_vase_02/brass_vase_02_1k.blend", C, (2.10, Y1 - 0.30, 0.92))
    kit.append_asset(f"{MD}/ceramic_vase_04/ceramic_vase_04_1k.blend", C, (0.35, Y1 - 0.25, 0.92))
    for (x, y) in ((0.7, 1.0), (1.9, 1.0)):
        downlight(x, y, H, energy=50)

# ---------------------------------------------------------------- render and camera
shots.render_defaults(sc, samples=64)
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.cycles.volume_step_rate = 4.0
if sc.world is None:
    w = bpy.data.worlds.new("room_world")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.01, 0.012, 1)
    sc.world = w
n, p0, p1, t0, t1, lens, fs = SHOTS[SHOT]
shots.camera_shot(sc, C, f"v10_{SHOT}", 1, n, lambda e, a=Vector(p0), b=Vector(p1): a.lerp(b, e),
                  lambda e, a=Vector(t0), b=Vector(t1): a.lerp(b, e), lens, fs, drift=0.002)
sc.frame_start, sc.frame_end = 1, n
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
