"""Keynote v2 redesign: concept frames ("after" stills for the plan), built from the standard asset library and lit to
the regulations (5b motivated light + film lights, 5c PBR / no flat colour, 3b level camera, 24-50 mm, f/4-5.6).
Local CPU, $0.  cd /tmp && /home/user/bpyenv/bin/python <repo>/film/keynote_v2/concepts.py <frame> <out.png> [spp] [w]
frames: home_dusk, home_night, yard, hero, lineup, regular"""
import math
import os
import sys

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
A = os.path.join(REPO, "assets", "standard")
PH = os.path.join(REPO, "assets", "library", "polyhaven")
sys.path.insert(0, os.path.join(A, "_lib"))
import std  # noqa: E402

FRAME, OUT = sys.argv[1], sys.argv[2]
SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 64
RES = int(sys.argv[4]) if len(sys.argv) > 4 else 1280

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = sc.collection


# ---------------------------------------------------------------- materials (CC0 maps, albedo kept 0.03-0.80)
def pbr(name, tex, scale, tint=(1, 1, 1), rough=(0.3, 0.9), metal=0.0, coat=0.0, nstr=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3; nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(kind, colour):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(f"{PH}/tex/{tex}_{kind}_1k.jpg", check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.3; nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = img("diff", True)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0; mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(d.outputs["Color"], mix.inputs[6]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    r = img("rough", False); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough
    nt.links.new(r.outputs["Color"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    n = img("nor", False); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nstr
    nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Metallic"].default_value = metal
    if coat: p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = 0.25
    return m


def plain(name, rgb, rough=0.5, metal=0.0, emit=None, es=0.0, trans=0.0, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal; p.inputs["Transmission Weight"].default_value = trans; p.inputs["IOR"].default_value = ior
    if emit: p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = es
    return m


def box(name, lo, hi, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=[(a + b) / 2 for a, b in zip(lo, hi)])
    o = bpy.context.object; o.name = name; o.scale = [b - a for a, b in zip(lo, hi)]
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat); return o


def plane(name, size, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (*size, 1); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat); return o


def area(name, loc, rot, size, power, kelvin=3000, shape="RECTANGLE", sy=None, spread=180, camera=False):
    L = bpy.data.lights.new(name, "AREA"); L.shape = shape; L.size = size; L.size_y = sy or size
    L.energy = power; L.color = kelvin_rgb(kelvin); L.spread = math.radians(spread)
    o = bpy.data.objects.new(name, L); o.location = loc; o.rotation_euler = rot; C.objects.link(o)
    o.visible_camera = camera; return o


def kelvin_rgb(k):
    t = k / 100.0
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332
    g = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.12 * (t - 60) ** -0.0755
    b = 255 if t >= 66 else (0 if t <= 19 else 138.52 * math.log(t - 10) - 305.04)
    return tuple(max(0, min(255, v)) / 255 for v in (r, g, b))


def world(hdri, strength, rot=0.0):
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes["Background"]; env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(f"{PH}/hdri/{hdri}_2k.hdr"); mp = nt.nodes.new("ShaderNodeMapping")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value[2] = math.radians(rot)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength


def camera(loc, target, lens=35, fstop=5.6, focus=None, shift_y=0.0):
    cd = bpy.data.cameras.new("Cam"); cd.lens = lens; cd.sensor_width = 36; cd.shift_y = shift_y
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    o = bpy.data.objects.new("Cam", cd); C.objects.link(o); o.location = loc
    # level camera (rule 3b): yaw only, pitch 0; framing by lens shift
    d = Vector(target) - Vector(loc); o.rotation_euler = (math.radians(90), 0, math.atan2(d.y, d.x) - math.radians(90))
    cd.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    sc.camera = o; return o


def load(asset, root, coll=None):
    c = bpy.data.collections.get(coll or ("L_" + root))
    if c: return c                                   # a variant loads once; instance it as often as needed
    return std.load_variant(f"{A}/{asset}/{asset}.blend", root, coll or ("L_" + root))


def put(coll, name, loc, rz=0.0):
    return std.place(coll, name, loc, rot_z=rz)


def tube(name, pts, r, mat):
    o = std.tube(name, pts, r, mat=mat, bend=0.12)
    if o.name not in C.objects: C.objects.link(o)
    return o


def render_setup():
    sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"
    cy.samples = SPP; cy.adaptive_threshold = 0.02; cy.use_denoising = True; cy.use_light_tree = True
    cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.max_bounces = 4, 4, 8, 10
    cy.caustics_reflective = cy.caustics_refractive = False
    sc.render.resolution_x = RES; sc.render.resolution_y = RES * 9 // 16
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError: pass
    sc.render.filepath = OUT; sc.render.image_settings.file_format = "PNG"


# ---------------------------------------------------------------- the home (villa asset, re-materialled and dressed)
def home(night=False):
    coll = load("villa", "STD_villa__contemporary_concrete_villa")
    for o in list(coll.objects):                       # rule 7b: the villa's built-in machine is not the v4 AVITOR
        if o.name.startswith("avitor"): bpy.data.objects.remove(o, do_unlink=True)
    conc = pbr("concrete", "concrete_wall_006", 0.35, (0.80, 0.77, 0.72), (0.55, 0.9))
    teak = pbr("teak", "wood_planks", 0.6, (0.75, 0.52, 0.36), (0.35, 0.7))
    deck = pbr("deck", "wood_planks", 0.5, (0.62, 0.45, 0.33), (0.4, 0.8))
    glass = plain("glass", (0.9, 0.93, 0.95), 0.02, trans=1.0, ior=1.5)
    frame = plain("frame", (0.04, 0.04, 0.045), 0.35, 0.6)
    cove = plain("cove", (1, 0.8, 0.6), 0.5, emit=kelvin_rgb(2800), es=6 if night else 3)
    swap = {"concrete_board_formed": conc, "wood_teak_slat_cladding": teak, "wood_decking_nautical_plank": deck,
            "glass_architectural_clear": glass, "ribbon": None, "window_frame_charcoal": frame, "led_soffit_cove_warm": cove}
    curtain = plain("curtain_glow", (0.30, 0.24, 0.19), 0.9, emit=kelvin_rgb(2700), es=0.6 if night else 0.35)
    for o in coll.all_objects:
        if o.type == "MESH":
            for i, m in enumerate(o.data.materials):
                if o.name == "ff_ribbon_window": o.data.materials[i] = curtain
                elif m and m.name in swap: o.data.materials[i] = swap[m.name]
    put(coll, "Home", (0, 0, 0))
    # interior (the ground floor is a glass box: furnish it so the glow shows a lived-in room, not emptiness)
    stone = pbr("floor_stone", "marble_01", 0.5, (0.78, 0.75, 0.70), (0.1, 0.35))
    rug = pbr("rug", "leafy_grass", 2.0, (0.30, 0.24, 0.20), (0.9, 1.0), nstr=0.2)
    box("In_Rug", (-3.8, -1.6, 0.2), (-0.8, 0.9, 0.215), rug)
    dine = load("dining_set", "STD_dining_set__calacatta_marble_oval"); put(dine, "Dining", (2.9, 0.2, 0.2), 0.0)
    lamp = load("designer_lighting", "STD_designer_lighting_warm_indian_lived_in"); put(lamp, "Lamps", (-2.0, 0.3, 0.2), 0.0)
    plaster = pbr("plaster_in", "white_plaster_02", 0.6, (0.80, 0.76, 0.70), (0.6, 0.9))
    box("In_Floor", (-4.7, -2.45, 0.16), (4.7, 2.2, 0.2), stone)
    box("In_BackWall", (-4.7, 2.0, 0.2), (4.7, 2.2, 3.4), plaster)
    box("In_Ceiling", (-4.7, -2.45, 3.38), (4.7, 2.2, 3.42), plaster)
    box("In_Partition", (0.9, 0.2, 0.2), (1.1, 2.0, 3.4), teak)
    box("GF_Right_Wall", (4.65, -2.45, 0.16), (4.95, 2.35, 3.55), conc)        # close the open side (the yard wall)
    sofa = load("sofa_set", "STD_sofa_set__contemporary_l_sectional"); put(sofa, "Sofa", (-2.3, 0.6, 0.2), math.pi)
    tv = load("tv_unit", "STD_tv_unit__floating_walnut_console") if False else None
    for k, x in enumerate((-2.6, 2.6)):                    # warm pendants / downlights (practicals)
        area(f"In_Down_{k}", (x, 0.2, 3.3), (0, 0, 0), 1.6, 420 if night else 260, 2800, sy=1.0)
    area("In_Upper", (0, 0.5, 6.6), (0, 0, 0), 4.0, 600 if night else 380, 2900, sy=2.0)   # first floor behind the ribbon window
    box("Up_Floor", (-4.6, -3.4, 3.86), (4.6, 2.2, 3.9), stone)
    box("Up_BackWall", (-4.6, 2.0, 3.9), (4.6, 2.2, 7.0), plaster)
    # ground: lawn, paving path, a gravel strip at the plinth (rule 5c)
    grass = pbr("lawn", "leafy_grass", 0.25, (0.55, 0.62, 0.45), (0.7, 1.0), nstr=1.0)
    pave = pbr("paving", "rectangular_paving", 0.35, (0.72, 0.68, 0.62), (0.4, 0.8) if not night else (0.15, 0.45))
    grav = pbr("gravel", "gravel_concrete", 0.6, (0.6, 0.58, 0.55), (0.6, 0.9))
    plane("Lawn", (80, 80), (0, -10, 0.0), grass)
    box("Path", (-1.2, -26, 0.0), (1.2, -5.5, 0.03), pave)
    box("Plinth_Gravel", (-5.6, -5.6, 0.0), (5.6, -5.45, 0.02), grav)
    # trees from the asset library
    clus = load("tree_pack", "STD_tree_pack__tropical_gulmohar_plumeria_cluster"); put(clus, "Cluster", (-9.0, -2.5, 0), 0.4)
    pots = load("tree_pack", "STD_tree_pack__potted_ficus_monstera_set"); put(pots, "Pots", (3.6, -4.4, 0.16), 0.0)
    return coll


def machine_yard(x0=6.2, y0=1.2):
    """one v4 AVITOR (5 TR) + 300 L tank on a pad beside the home; four pipes in one bundle into one wall sleeve"""
    av = load("avitor", "STD_avitor__5tr_closed"); tk = load("hw_tank", "STD_hw_tank__L300")
    pad = pbr("pad", "concrete_pavers_02", 0.5, (0.7, 0.68, 0.64), (0.5, 0.85))
    box("Yard_Pad", (x0 - 2.6, y0 - 0.9, 0.0), (x0 + 1.0, y0 + 0.9, 0.12), pad)
    put(av, "AVITOR", (x0, y0, 0.12), 0.0)              # front (-Y) to the open yard, ports on its -X side
    put(tk, "Tank", (x0 - 1.7, y0 + 0.1, 0.12), 0.0)   # ports on the tank's +X side, facing the machine
    blue = plain("pipe_cold", (0.10, 0.30, 0.75), 0.45); red = plain("pipe_hot", (0.70, 0.08, 0.06), 0.45)
    px = x0 - 0.571
    # hot water: machine -> tank (short, level runs)
    tube("HW_Sup", [(px, y0 + 0.075, 0.12 + 0.319), (x0 - 1.0, y0 + 0.075, 0.43), (x0 - 1.0, y0 + 0.0, 1.15), (x0 - 1.297, y0 + 0.0, 1.15)], 0.022, red)
    tube("HW_Ret", [(px, y0 - 0.06, 0.12 + 0.319), (x0 - 1.15, y0 - 0.06, 0.43), (x0 - 1.297, y0 - 0.0, 0.43)], 0.022, red)
    # chilled water: machine -> up -> along the wall to one sleeve (the bundle)
    for k, (yy, mat) in enumerate(((y0 - 0.145, blue), (y0 + 0.075, blue))):
        tube(f"CHW_{k}", [(px, yy, 0.12 + 0.536), (px - 0.25, yy, 0.656), (px - 0.25, yy, 2.4 + k * 0.09),
                          (4.85, yy, 2.4 + k * 0.09)], 0.026, mat)
    sleeve = plain("sleeve", (0.6, 0.6, 0.62), 0.3, 0.8)
    box("Sleeve", (4.82, y0 - 0.3, 2.25), (4.95, y0 + 0.25, 2.65), sleeve)
    # warm yard light on the wall (a practical) + a cool rim on the machine (film light)
    area("Yard_Wall", (4.9, y0, 2.9), (0, math.radians(90), 0), 0.25, 90, 3000, shape="DISK", spread=120)
    return av


# ---------------------------------------------------------------- frames
def f_home(night):
    home(night); machine_yard()
    if night:
        world("dikhololo_night", 0.35, 120)
    else:
        world("evening_road_01_puresky", 0.22, 200)            # blue hour: the sky is darker than the warm rooms
        area("Sky_Bounce", (0, -18, 9), (math.radians(60), 0, 0), 14, 260, 9000, sy=6, spread=90)
    camera((-3.0, -21.0, 1.6), (0.6, 0.0, 1.6), lens=32, fstop=5.6, focus=(0, -3.5, 2.5), shift_y=0.12)


def f_yard():
    home(False); machine_yard()
    world("evening_road_01_puresky", 0.6, 200)
    area("Key_Yard", (9.5, -3.0, 3.2), (math.radians(65), 0, math.radians(55)), 2.5, 380, 4200, spread=60)
    area("Rim_Yard", (4.4, 3.2, 2.6), (math.radians(-70), 0, math.radians(200)), 1.0, 160, 6500, spread=60)
    camera((9.6, -4.4, 1.5), (5.4, 1.1, 1.0), lens=35, fstop=4.0, focus=(6.0, 0.9, 0.8), shift_y=0.08)


def stage(dark=(0.035, 0.036, 0.04)):
    floor = pbr("stage_floor", "concrete_wall_006", 0.4, (0.22, 0.22, 0.23), (0.25, 0.55), nstr=0.3)
    plane("Stage", (60, 60), (0, 0, 0), floor)
    plane("Backdrop", (60, 12), (0, 6, 6), plain("cyc", dark, 0.8), rot=(math.radians(90), 0, 0))
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.005, 0.007, 1)


def f_hero():
    stage(); av = load("avitor", "STD_avitor__5tr_closed"); put(av, "AVITOR", (0, 0, 0), math.radians(-28))
    area("Key", (-2.6, -2.4, 2.6), (math.radians(55), 0, math.radians(-48)), 1.6, 520, 5200, sy=2.2, spread=55)
    area("Fill", (2.8, -2.2, 1.2), (math.radians(80), 0, math.radians(52)), 2.4, 70, 5600, spread=90)
    area("Rim_Red", (-1.8, 1.6, 1.8), (math.radians(-70), 0, math.radians(-140)), 0.6, 70, 2400, spread=30)
    area("Rim_Blue", (1.9, 1.5, 1.8), (math.radians(-70), 0, math.radians(140)), 0.6, 170, 12000, spread=40)
    area("Top", (0, 0, 3.6), (0, 0, 0), 1.2, 120, 5000, shape="DISK", spread=50)
    camera((1.0, -5.6, 0.8), (0.1, 0, 0.8), lens=50, fstop=4.0, focus=(0.15, -0.3, 0.9), shift_y=0.04)


def f_lineup():
    stage()
    for k, (r, x) in enumerate((("STD_avitor__3tr_closed", -1.75), ("STD_avitor__5tr_closed", 0.0), ("STD_avitor__8tr_closed", 1.95))):
        put(load("avitor", r, f"L_{k}"), f"AV_{k}", (x, 0, 0), 0.0)
    area("Key", (-3.0, -4.0, 3.2), (math.radians(55), 0, math.radians(-38)), 3.0, 900, 5200, sy=1.5, spread=60)
    area("Fill", (3.4, -3.6, 1.4), (math.radians(80), 0, math.radians(45)), 3.0, 140, 5600, spread=90)
    area("Back", (0, 2.4, 3.0), (math.radians(-60), 0, math.radians(180)), 6.0, 260, 9000, sy=0.6, spread=60)
    camera((0.15, -6.4, 1.1), (0.15, 0, 1.1), lens=35, fstop=5.6, focus=(0, -0.35, 1.0))


def f_regular():
    """the regular way, on a premium apartment tower: a split AC's outdoor unit on its bracket under a bedroom window,
    the bathroom window beside it showing the geyser. Walls, windows, sills and bands from the architecture kit."""
    sys.path.insert(0, os.path.join(REPO, "assets", "standard", "arch_kit")); import archkit as K
    M = K.mats(); c = C
    for fl in range(3):                                            # three floors of the tower face, 3.2 m apart
        z0 = fl * 3.2
        opens = [(-3.3, -1.5, z0 + 0.9, z0 + 2.5), (1.0, 1.7, z0 + 1.5, z0 + 2.4), (3.0, 4.8, z0 + 0.9, z0 + 2.5)]
        K.wall(c, f"Tower_{fl}", -6.0, 6.0, z0, z0 + 3.2, 0.0, 0.23, M["plaster_warm"], opens)
        K.box(c, f"Band_{fl}", (-6.0, -0.06, z0 + 3.05), (6.0, 0.0, z0 + 3.2), M["stone"], 0.003)
        for k, (a0, a1, zb, zt) in enumerate(opens):
            K.window(c, f"W{fl}_{k}", a0, a1, zb, zt, 0.0, panes=1 if a1 - a0 < 1 else 2)
            col = (1.0, 0.76, 0.52) if k != 1 else (0.95, 0.9, 0.8)
            L = bpy.data.lights.new(f"Room{fl}{k}", "AREA"); L.size = 1.4; L.energy = 7 if k != 1 else 4; L.color = col
            o = bpy.data.objects.new(f"Room{fl}{k}", L); o.location = ((a0 + a1) / 2, 1.4, zt - 0.2); o.rotation_euler = (math.radians(40), 0, math.radians(180)); c.objects.link(o); o.visible_camera = False
            K.box(c, f"RoomBack{fl}{k}", (a0 - 0.6, 2.6, z0), (a1 + 0.6, 2.7, z0 + 3.1), plain("room_back", (0.42, 0.36, 0.30), 0.8))
        K.box(c, f"Curtain{fl}", (-3.25, 0.5, z0 + 0.95), (-2.6, 0.55, z0 + 2.45), plain("curtain", (0.62, 0.55, 0.46), 0.9))
    gy = load("geyser", "STD_geyser__vertical_25L"); put(gy, "Geyser", (1.35, 2.58, 3.2 + 1.65), math.pi)       # middle floor bathroom
    sp = load("split_outdoor", "STD_split_outdoor__1p5tr")
    for fl in range(3):
        put(sp, f"Split{fl}", (-2.4, -0.42, fl * 3.2 + 0.22), 0.0)
        for dx in (-0.32, 0.32):
            K.box(c, f"Brk{fl}{dx}", (-2.4 + dx - 0.02, -0.52, fl * 3.2 + 0.17), (-2.4 + dx + 0.02, 0.0, fl * 3.2 + 0.22), M["steel"])
    ground = pbr("ground", "concrete_pavers_02", 0.5, (0.6, 0.58, 0.55), (0.3, 0.7)); plane("Ground", (40, 40), (0, -8, -0.01), ground)
    world("evening_road_01_puresky", 0.30, 190)
    area("Street", (-5.0, -7.0, 5.5), (math.radians(62), 0, math.radians(-35)), 2.0, 260, 3400, spread=70)
    camera((2.6, -7.2, 1.7), (-0.4, 0.0, 4.6), lens=32, fstop=5.6, focus=(-2.4, -0.4, 3.6), shift_y=0.30)


# ---------------------------------------------------------------- v2: the kit-built home (Dev, 25 Nov)
def ground_v2(night):
    grass = pbr("lawn", "leafy_grass", 0.25, (0.50, 0.58, 0.42), (0.7, 1.0), nstr=1.0)
    plane("Lawn", (90, 90), (0, -10, 0.0), grass)
    sys.path.insert(0, os.path.join(REPO, "assets", "standard", "arch_kit")); import archkit as K
    M = K.mats(); c = C
    for i in range(9):                                          # travertine stepping slabs to the entrance
        K.box(c, f"Step_Slab{i}", (4.15, -3.2 - i * 1.0, 0.0), (5.45, -2.6 - i * 1.0, 0.04), M["stone"], 0.004)
    bm = K.brick_module(c); bm.hide_render = True
    K.brick_wall(c, "Compound_L", -14.4, -1.0, 0.0, 0.68, -13.0, module=bm)     # low brick compound wall, a gate gap
    K.brick_wall(c, "Compound_R", 7.0, 14.2, 0.0, 0.68, -13.0, module=bm)
    K.coping(c, "Compound_L_cap", -14.4, -1.0, -13.0, -12.89, 0.68); K.coping(c, "Compound_R_cap", 7.0, 14.2, -13.0, -12.89, 0.68)
    clus = load("tree_pack", "STD_tree_pack__tropical_gulmohar_plumeria_cluster"); put(clus, "Cluster", (-10.5, -3.0, 0), 0.4)
    pots = load("tree_pack", "STD_tree_pack__potted_ficus_monstera_set"); put(pots, "Pots", (3.7, -1.2, 0.45), 0.0)


def f_home2(night):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import home_v2
    home_v2.build(night=night); ground_v2(night)
    for e in home_v2.ISSUES: print("ISSUE", e)
    if night:
        world("dikhololo_night", 0.30, 120); sc.view_settings.exposure = 1.0      # night, exposed for the house
    else:
        world("evening_road_01_puresky", 0.11, 200)            # blue hour: rooms brighter than the sky
        area("Sky_Bounce", (0, -22, 10), (math.radians(62), 0, 0), 16, 160, 9000, sy=6, spread=90)
    camera((0.8, -25.0, 1.65), (1.6, 0.0, 1.65), lens=35, fstop=5.6, focus=(0, -1.6, 3.0), shift_y=0.16)


def f_yard2():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import home_v2
    home_v2.build(night=False); ground_v2(False)
    for e in home_v2.ISSUES: print("ISSUE", e)
    world("evening_road_01_puresky", 0.28, 200)
    area("Key_Yard", (12.5, -2.5, 4.0), (math.radians(62), 0, math.radians(50)), 2.5, 300, 4300, spread=60)
    area("Fill_Yard", (9.0, -4.5, 1.2), (math.radians(85), 0, math.radians(15)), 3.0, 60, 6500, spread=90)
    camera((11.6, -4.8, 1.55), (8.0, 2.3, 1.35), lens=35, fstop=5.6, focus=(8.05, 1.5, 1.0), shift_y=0.10)


def _home(night=False):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import home_v2
    home_v2.build(night=night); ground_v2(night)
    for e in home_v2.ISSUES: print("ISSUE", e)
    return home_v2


def f_court():
    """the AVITOR court, seen from the garden through its open louvred gate"""
    _home(False)
    world("evening_road_01_puresky", 0.22, 200)
    area("Garden_Fill", (8.8, -6.0, 2.0), (math.radians(80), 0, 0), 3.0, 120, 6000, spread=80)
    camera((8.7, -5.8, 1.55), (8.3, 2.0, 1.2), lens=35, fstop=5.6, focus=(8.05, 1.4, 1.0), shift_y=0.08)


def f_living():
    _home(False)
    world("evening_road_01_puresky", 0.25, 200)
    camera((2.75, 0.75, 1.25), (-1.4, 4.6, 1.45), lens=24, fstop=5.6, focus=(-1.2, 4.4, 1.0), shift_y=0.14)


def f_bedroom():
    _home(True)
    world("dikhololo_night", 0.25, 120)
    camera((2.0, -1.15, 5.05), (-2.2, 2.0, 5.05), lens=24, fstop=5.6, focus=(-1.1, 1.6, 4.4), shift_y=0.0)


def f_bathroom():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import home_v2
    home_v2.bathroom(C)
    for e in home_v2.ISSUES: print("ISSUE", e)
    world("evening_road_01_puresky", 0.2, 200)
    camera((32.0, 0.25, 1.5), (31.9, 3.0, 1.5), lens=24, fstop=5.6, focus=(31.3, 2.8, 1.2), shift_y=0.04)


{"home_dusk": lambda: f_home2(False), "home_night": lambda: f_home2(True), "yard": f_yard2, "hero": f_hero,
 "regular": f_regular, "court": f_court, "living": f_living, "bedroom": f_bedroom, "bathroom": f_bathroom}[FRAME]()
render_setup()
bpy.ops.render.render(write_still=True)
print("WROTE", OUT)
