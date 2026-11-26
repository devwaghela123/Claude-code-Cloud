"""Enrich v4 look test (rule 5b/5c): the same salon camera rendered as-is ("before") and with the v4 look ("after"):
CC0 PBR on walls/floor/ceiling, render-time bevel on every hard edge, roughness variation, an HDRI sky + low sun,
downlights as shaped spots (pools + scallops on the walls), a soft key and a rim. Nothing else in the set changes.

  TEX=<dir with Poly Haven maps + HDRI> OUT=<dir> CAM=Cam_Eye_Styling_Floor RES=960x540 SPP=64 MODE=before|after \
    python lookdev.py
"""
import math
import os

import bpy

TEX, OUT = os.environ["TEX"], os.environ["OUT"]
MODE, CAM = os.environ.get("MODE", "after"), os.environ.get("CAM", "Cam_Eye_Styling_Floor")
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "../../assets/standard/set_salon/set_salon.blend"))
sc = bpy.context.scene
sc.camera = bpy.data.objects[CAM]
for o in bpy.data.objects:                          # the shipped file hides cutaway helpers per camera; keep it as is
    pass
sc.render.resolution_x, sc.render.resolution_y = map(int, os.environ.get("RES", "960x540").split("x"))
sc.render.resolution_percentage = 100
sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SPP", "64")); sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"


def pbr(mat, name, scale, tint=None, rough_add=0.0, rough_mul=1.0):
    """Swap a flat Principled material for a Poly Haven map set (box-projected in object space, so no UVs needed)."""
    nt = mat.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(kind, colour):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{TEX}/{name}_{kind}.jpg")
        t.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.25; nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = img("Diffuse", True)
    if tint:                                         # keep the designed colour; the map brings the variation
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0; mix.inputs[6].default_value = (*tint, 1)
        nt.links.new(d.outputs["Color"], mix.inputs[7]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    else:
        nt.links.new(d.outputs["Color"], p.inputs["Base Color"])
    r = img("Rough", False); m = nt.nodes.new("ShaderNodeMath"); m.operation = "MULTIPLY_ADD"
    m.inputs[1].default_value = rough_mul; m.inputs[2].default_value = rough_add
    nt.links.new(r.outputs["Color"], m.inputs[0]); nt.links.new(m.outputs[0], p.inputs["Roughness"])
    n = img("nor_gl", False); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.6
    nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])


def micro(mat, amount=0.08, bevel=0.004):
    """Every other material: roughness breakup + a rounded-edge highlight (Bevel node) instead of razor box edges."""
    if not mat.use_nodes or "Principled BSDF" not in mat.node_tree.nodes: return
    nt = mat.node_tree; p = nt.nodes["Principled BSDF"]
    if not p.inputs["Normal"].is_linked:
        b = nt.nodes.new("ShaderNodeBevel"); b.samples = 4; b.inputs["Radius"].default_value = bevel
        nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    if not p.inputs["Roughness"].is_linked:
        base = p.inputs["Roughness"].default_value
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nz.inputs["Detail"].default_value = 6
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = max(0.03, base - amount)
        mr.inputs["To Max"].default_value = min(1, base + amount); nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])


if MODE == "after":
    M = bpy.data.materials
    pbr(M["M_Wall_ChalkWhite"], "painted_plaster_wall", 0.5, tint=(1.0, 0.95, 0.88))
    pbr(M["M_Floor_Travertine"], "marble_01", 0.45, tint=(1.0, 0.93, 0.82), rough_mul=0.5, rough_add=0.08)
    for m in M:
        if m.name not in ("M_Wall_ChalkWhite", "M_Floor_Travertine") and m.users:
            micro(m)
        p = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if p and p.inputs["Emission Strength"].default_value > 1:   # mirror lights / panels were blowing out to white
            p.inputs["Emission Strength"].default_value *= 0.12
    sc.view_settings.exposure = 0.6
    # sky and sun: a real HDRI (Poly Haven, CC0), a low warm sun raking through the shopfront
    w = sc.world; nt = w.node_tree; bg = nt.nodes["Background"]
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f"{TEX}/urban_street_01_1k.exr")
    nt.links.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.8
    sun = bpy.data.objects["Exterior_Sun"]; sun.data.energy = 4.5; sun.data.angle = math.radians(1.2)
    sun.data.color = (1.0, 0.86, 0.70); sun.rotation_euler = (math.radians(62), 0, math.radians(-35))
    # downlights -> shaped spots: 36 deg beams with a soft edge, 3000 K, so the floor gets pools and the walls scallops
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "POINT"]:
        loc, nm = o.location.copy(), o.name; d = bpy.data.lights.new(nm + "_spot", "SPOT")
        d.energy = 55; d.spot_size = math.radians(36); d.spot_blend = 0.6; d.shadow_soft_size = 0.04
        d.color = (1.0, 0.80, 0.60); bpy.data.objects.remove(o)
        s = bpy.data.objects.new(nm, d); s.location = loc; s.rotation_euler = (0, 0, 0); sc.collection.objects.link(s)
    # film lights a crew would add: a big soft key from the shopfront side, a cool rim from the back (no shadows of
    # their own on the walls, no uniform fill)
    cam = sc.camera

    def area(name, loc, rot, size, energy, color):
        d = bpy.data.lights.new(name, "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = energy
        d.color = color; d.spread = math.radians(70); o = bpy.data.objects.new(name, d); o.location = loc
        o.rotation_euler = rot; sc.collection.objects.link(o)
    area("Film_Key", (cam.location.x - 2.5, cam.location.y + 1.0, 2.6), (math.radians(60), 0, math.radians(-110)),
         (2.0, 1.2), 260, (1.0, 0.93, 0.85))
    area("Film_Rim", (cam.location.x + 1.0, cam.location.y + 8.5, 2.7), (math.radians(-70), 0, math.radians(10)),
         (1.5, 0.6), 160, (0.80, 0.88, 1.0))

sc.render.filepath = f"{OUT}/{MODE}_{CAM}.jpg"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
bpy.ops.render.render(write_still=True)
print("LOOKDEV", sc.render.filepath)
