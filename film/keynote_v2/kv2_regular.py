"""Keynote v2: "the regular way" and the home types, built from arch_kit. Plates on frames 1..N:
  1 waste      a Mumbai apartment wall at golden hour: split AC outdoor units on brackets, one per flat
  2 waste_hot  close on one split unit throwing hot air: a real refractive heat-shimmer sheet in front of its fan
  3 twice      a bathroom wall: the wall geyser with its power socket, a bucket steaming below
  4 flats      a mid-rise apartment block at dusk, lit windows, balconies
  5 rows       a terrace of four row houses at dusk, gates, trees
The heat shimmer moves (its noise is driven by the frame), so frame 2 can also be rendered as a 60 fps move.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for _p in ("assets/standard/_lib", "assets/standard/arch_kit", "film/lib", "film/tools", "film/keynote_v2"):
    sys.path.insert(0, os.path.join(REPO, _p))
os.environ.setdefault("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache")
import archkit as K     # noqa: E402
import home_v2 as HV    # noqa: E402
import light_check      # noqa: E402
import lookdev          # noqa: E402
import preflight        # noqa: E402
import std              # noqa: E402

REQUIRES = ["assets", "antigravity_method", "film/keynote_v2", "film/lib", "film/tools"]
PH = os.path.join(REPO, "assets", "library", "polyhaven")
sc = std.reset()
C = sc.collection
K.reset_materials()
M = K.mats()
SHOTS = []
PAVE = std.pbr_mat("kr_pavers", tex_id="concrete_pavers_02", uv_scale=(0.5, 0.5), base_tint=(0.95, 0.92, 0.87),
                   target_albedo=0.36, sat_mult=0.6, rough_to=(0.55, 0.85))
LAWN = std.pbr_mat("kr_lawn", tex_id="leafy_grass", folder=os.path.join(PH, "tex"), uv_scale=(0.25, 0.25),
                   base_tint=(0.72, 0.82, 0.58), target_albedo=0.16, rough_to=(0.75, 0.96), normal_strength=0.6)
TILE = std.pbr_mat("kr_tile", tex_id="terrazzo_tiles", uv_scale=(0.6, 0.6), base_tint=(0.88, 0.86, 0.82),
                   val_mult=0.92, sat_mult=0.4, rough_to=(0.2, 0.4))
WARMWIN = std._principled("kr_room_glow", (1.0, 0.78, 0.52), rough=0.6, emis=(1.0, 0.72, 0.45), emis_s=3.0, noise=0.0, unclamped=True)


def ph(c, model, name, loc, rz=0.0, s=1.0):
    return HV._try_place_polyhaven(c, model, name, loc, rz, s, ground_z=loc[2])


def cam(name, loc, tgt, lens=32.0, f=5.6, shift_y=0.0):
    cd = bpy.data.cameras.new(name)
    o = bpy.data.objects.new(name, cd)
    C.objects.link(o)
    o.location = loc
    lookdev.aim_camera(o, tgt, lens_mm=lens, fstop=f, focus_dist=(Vector(tgt) - Vector(loc)).length, shift_y=shift_y)
    return o


def facade(c, name, x0, n_floors, bays, z_floor=3.1, plaster=None, split=True, lit=(), balcony=False):
    """An apartment facade (y = 0 plane), rooms behind the windows (lit back walls), split units on brackets."""
    pl = plaster or M["plaster_warm"]
    W = bays * 3.2
    for fl in range(n_floors):
        z0 = fl * z_floor
        opens = [(x0 + b * 3.2 + 0.6, x0 + b * 3.2 + 2.4, z0 + 0.9, z0 + 2.4) for b in range(bays)]
        K.wall(c, f"{name}_W{fl}", x0, x0 + W, z0, z0 + z_floor, 0.0, 0.23, pl, opens)
        K.box(c, f"{name}_Band{fl}", (x0, -0.06, z0 + z_floor - 0.16), (x0 + W, 0.0, z0 + z_floor), M["stone"], 0.003)
        for b, (a0, a1, zb, zt) in enumerate(opens):
            K.window(c, f"{name}_Win{fl}{b}", a0, a1, zb, zt, 0.0, panes=2, portal=False)
            back = WARMWIN if (fl, b) in lit else M["plaster_int"]
            K.box(c, f"{name}_Room{fl}{b}", (a0 - 0.5, 2.6, z0), (a1 + 0.5, 2.7, z0 + z_floor - 0.1), back)
            K.box(c, f"{name}_RoomF{fl}{b}", (a0 - 0.5, 0.23, z0), (a1 + 0.5, 2.6, z0 + 0.02), M["timber"])
            if split and fl > 0:
                sx = a1 + 0.45
                K.box(c, f"{name}_Brk{fl}{b}", (sx - 0.42, -0.50, z0 + 0.15), (sx + 0.42, -0.02, z0 + 0.19), M["steel"], 0.002)
                HV.place(HV.load("split_outdoor", "STD_split_outdoor__1p5tr"), f"{name}_Split{fl}{b}", (sx, -0.28, z0 + 0.19 + 0.43), 0.0, c)
            if balcony and fl > 0:
                K.box(c, f"{name}_Bal{fl}{b}", (a0 - 0.3, -1.2, z0 - 0.05), (a1 + 0.3, 0.0, z0 + 0.12), M["concrete"], 0.004)
                K.balustrade(c, f"{name}_BalR{fl}{b}", a0 - 0.3, a1 + 0.3, -1.2, z0 + 0.12)
    K.box(c, f"{name}_Roof", (x0 - 0.1, -0.1, n_floors * z_floor), (x0 + W + 0.1, 2.8, n_floors * z_floor + 0.25), M["concrete"], 0.004)
    return W


def shot(name, camera, exposure, world, ws, wr, sun):
    SHOTS.append(dict(name=name, cam=camera, exposure=exposure, world=world, ws=ws, wr=wr, sun=sun))


# ---- 1-2 the neighbour's wall (x = 0)
c = bpy.data.collections.new("R_Wall")
C.children.link(c)
W = facade(c, "Nb", -4.8, 4, 3, lit={(1, 0), (2, 2), (3, 1)})
K.box(c, "Nb_Ground", (-20, -14, -0.12), (20, 3, 0.0), PAVE)
ph(c, "tree_small_02", "Nb_Tree", (6.5, -4.0, 0.0), 40.0, 1.6)
# heat shimmer: a thin refractive sheet in front of each split fan, its surface rippled by moving noise (frame driven)
shim = bpy.data.materials.new("kr_heat_shimmer")
shim.use_nodes = True
nt = shim.node_tree
N_, L_ = nt.nodes, nt.links
N_.clear()
out = N_.new("ShaderNodeOutputMaterial")
gl = N_.new("ShaderNodeBsdfRefraction")
gl.inputs["IOR"].default_value = 1.004
gl.inputs["Roughness"].default_value = 0.0
tr = N_.new("ShaderNodeBsdfTransparent")
mix = N_.new("ShaderNodeMixShader")
mix.inputs["Fac"].default_value = 0.85
tc = N_.new("ShaderNodeTexCoord")
nz = N_.new("ShaderNodeTexNoise")
nz.noise_dimensions = "4D"
nz.inputs["Scale"].default_value = 9.0
nz.inputs["Detail"].default_value = 3.0
drv = nz.inputs["W"].driver_add("default_value").driver
drv.expression = "frame / 18.0"
bump = N_.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.9
bump.inputs["Distance"].default_value = 0.05
L_.new(tc.outputs["Object"], nz.inputs["Vector"])
L_.new(nz.outputs["Fac"], bump.inputs["Height"])
L_.new(bump.outputs["Normal"], gl.inputs["Normal"])
L_.new(gl.outputs["BSDF"], mix.inputs[1])
L_.new(tr.outputs["BSDF"], mix.inputs[2])
L_.new(mix.outputs["Shader"], out.inputs["Surface"])
for fl in range(1, 4):
    for b in range(3):
        sx = -4.8 + b * 3.2 + 2.4 + 0.45
        o = std.rbox(f"Nb_Shimmer{fl}{b}", (0.9, 0.01, 0.9), (sx - 0.05, -0.78, fl * 3.1 + 0.62), mat=shim, bev=0.0)
        o.visible_shadow = False
c1 = cam("Cam_Waste", (3.6, -11.5, 1.6), (-0.6, 0.0, 5.4), lens=32.0, shift_y=0.22)
shot("waste", c1, -0.1, "morning", 0.6, 300.0, dict(elev=12.0, az=-70.0, energy=5.0, temp=3300.0))
c2 = cam("Cam_WasteHot", (-0.55, -2.9, 3.95), (-1.95, -0.35, 3.70), lens=40.0, f=4.0)
shot("waste_hot", c2, -0.2, "morning", 0.6, 300.0, dict(elev=12.0, az=-70.0, energy=5.0, temp=3300.0))

# ---- 3 twice: bathroom wall with the geyser (x = 30)
c = bpy.data.collections.new("R_Bath")
C.children.link(c)
X = 30.0
K.box(c, "Bth_Floor", (X - 2, -2.2, -0.1), (X + 2, 1.0, 0.0), TILE)
K.box(c, "Bth_Wall", (X - 2, 0.0, 0.0), (X + 2, 0.2, 2.9), TILE, 0.003)
K.box(c, "Bth_WallL", (X - 2.2, -2.2, 0.0), (X - 2.0, 0.2, 2.9), TILE, 0.003)
K.box(c, "Bth_WallR", (X + 2.0, -2.2, 0.0), (X + 2.2, 0.2, 2.9), TILE, 0.003)
K.box(c, "Bth_Front", (X - 2.2, -2.4, 0.0), (X + 2.2, -2.2, 2.9), M["plaster_int"], 0.003)
K.box(c, "Bth_Ceil", (X - 2.2, -2.4, 2.9), (X + 2.2, 0.2, 3.0), M["plaster_int"])
HV.place(HV.load("geyser", "STD_geyser__vertical_25L"), "Bth_Geyser", (X - 0.2, 0.0, 2.0), 0.0, c)
K.box(c, "Bth_Socket", (X + 0.35, -0.02, 1.62), (X + 0.47, 0.0, 1.74), M["plaster_int"], 0.002)
K.box(c, "Bth_SocketLamp", (X + 0.39, -0.025, 1.70), (X + 0.43, -0.02, 1.72),
      std._principled("kr_lamp_red", (1.0, 0.1, 0.05), emis=(1.0, 0.08, 0.03), emis_s=8.0, noise=0.0, unclamped=True))
K.cyl(c, "Bth_Bucket", 0.17, (X - 0.1, -0.5, 0.0), (X - 0.1, -0.5, 0.36), std._principled("kr_bucket", (0.75, 0.35, 0.12), rough=0.35), 40)
lookdev.add_water_stream_and_steam(c, "Bth_Tap", (X - 0.1, -0.35, 0.95), 0.30, stream_r=0.008, steam_density=0.9)
K.cyl(c, "Bth_Tap", 0.012, (X - 0.1, 0.0, 0.98), (X - 0.1, -0.35, 0.98), M["steel"], 16)
lookdev.add_recessed_downlight("Bth_DL", (X - 0.1, -0.35, 2.9), "downlight_36deg.ies", power=260.0, temp_k=2900.0, coll=c)
lookdev.add_recessed_downlight("Bth_DL2", (X - 1.2, -1.2, 2.9), "downlight_55deg.ies", power=190.0, temp_k=2850.0, coll=c)
lookdev.add_recessed_downlight("Bth_DL3", (X + 1.0, -1.0, 2.9), "downlight_55deg.ies", power=170.0, temp_k=2850.0, coll=c)
lookdev.add_recessed_downlight("Bth_DL4", (X - 0.2, -0.4, 2.9), "downlight_36deg.ies", power=140.0, temp_k=2850.0, coll=c)
c3 = cam("Cam_Twice", (X + 0.9, -2.05, 1.45), (X - 0.25, 0.0, 1.45), lens=28.0, f=4.5, shift_y=0.06)
shot("twice", c3, 1.1, None, 0.0, 0.0, None)

# ---- 4 flats (x = 60)
c = bpy.data.collections.new("R_Flats")
C.children.link(c)
W = facade(c, "Fl", 55.2, 7, 3, plaster=M["plaster"], split=False, balcony=True,
           lit={(1, 1), (2, 0), (3, 2), (4, 1), (5, 0), (6, 2), (2, 2), (5, 1)})
K.box(c, "Fl_Ground", (40, -16, -0.12), (80, 3, 0.0), LAWN)
ph(c, "tree_small_02", "Fl_Tree", (54.0, -5.0, 0.0), 10.0, 1.8)
ph(c, "shrub_01", "Fl_Shrub", (65.5, -3.0, 0.0), 0.0, 1.6)
c4 = cam("Cam_Flats", (66.5, -19.0, 1.7), (60.0, 0.0, 9.0), lens=28.0, shift_y=0.34)
shot("flats", c4, -0.1, "dusk", 0.24, 200.0, None)

# ---- 5 row houses (x = 100): four narrow two-storey houses, each its own colour, gate and tree
c = bpy.data.collections.new("R_Rows")
C.children.link(c)
cols = [M["plaster"], M["plaster_warm"], std.pbr_mat("kr_sage", tex_id="Plaster001", folder=K.ACG, uv_scale=(0.5, 0.5),
        base_tint=(0.80, 0.86, 0.78), target_albedo=0.55, sat_mult=0.6), M["plaster"]]
for i in range(4):
    x0 = 92.0 + i * 5.2
    pl = cols[i]
    K.wall(c, f"Rw_G{i}", x0, x0 + 5.0, 0.0, 3.2, 0.0, 0.23, pl, [(x0 + 0.6, x0 + 2.8, 0.0, 2.6), (x0 + 3.4, x0 + 4.4, 0.9, 2.4)])
    K.slider(c, f"Rw_S{i}", x0 + 0.6, x0 + 2.8, 0.0, 2.6, 0.0, panels=2, portal=False)
    K.window(c, f"Rw_Wg{i}", x0 + 3.4, x0 + 4.4, 0.9, 2.4, 0.0, panes=1, portal=False)
    K.wall(c, f"Rw_F{i}", x0, x0 + 5.0, 3.2, 6.4, 0.0, 0.23, pl, [(x0 + 0.8, x0 + 4.2, 4.1, 5.9)])
    K.window(c, f"Rw_W1{i}", x0 + 0.8, x0 + 4.2, 4.1, 5.9, 0.0, panes=3, portal=False)
    K.box(c, f"Rw_Back{i}", (x0 + 0.2, 3.0, 0.0), (x0 + 4.8, 3.1, 6.3), WARMWIN if i % 2 == 0 else M["plaster_int"])
    K.box(c, f"Rw_Div{i}", (x0 + 5.0, -0.2, 0.0), (x0 + 5.2, 3.2, 6.6), M["stone"], 0.003)
    K.box(c, f"Rw_Roof{i}", (x0 - 0.1, -0.6, 6.4), (x0 + 5.1, 3.2, 6.6), M["concrete"], 0.004)
    K.box(c, f"Rw_Canopy{i}", (x0 + 0.4, -1.2, 2.75), (x0 + 3.0, 0.0, 2.9), M["timber"], 0.003)
    K.box(c, f"Rw_Wall{i}", (x0, -4.0, 0.0), (x0 + 1.6, -3.8, 1.2), M["stone"], 0.003)
    K.box(c, f"Rw_Wall2{i}", (x0 + 3.4, -4.0, 0.0), (x0 + 5.0, -3.8, 1.2), M["stone"], 0.003)
    ph(c, "potted_plant_02" if i % 2 else "potted_plant_04", f"Rw_Plant{i}", (x0 + 4.4, -1.0, 0.0), 30.0 * i, 1.3)
K.box(c, "Rw_Ground", (80, -20, -0.12), (125, 4, 0.0), PAVE)
ph(c, "tree_small_02", "Rw_Tree", (90.5, -5.5, 0.0), 50.0, 1.6)
c5 = cam("Cam_Rows", (111.0, -15.5, 1.6), (101.5, 0.0, 3.4), lens=28.0, shift_y=0.18)
shot("rows", c5, -0.1, "dusk", 0.24, 200.0, None)

# ---------------------------------------------------------------- world + sun keyed per frame (as stills_nm8b)
HDRI = {"morning": "kloofendal_48d_partly_cloudy_puresky", "dusk": "evening_road_01_puresky"}
w = bpy.data.worlds.new("KR_World")
sc.world = w
w.use_nodes = True
nt = w.node_tree
N_, L_ = nt.nodes, nt.links
N_.clear()
outw = N_.new("ShaderNodeOutputWorld")
tc = N_.new("ShaderNodeTexCoord")
acc, BG = None, {}
for key, hd in HDRI.items():
    mp = N_.new("ShaderNodeMapping")
    env = N_.new("ShaderNodeTexEnvironment")
    env.image = std.load_img(os.path.join(PH, "hdri", f"{hd}_2k.hdr"), "Linear Rec.709")
    bg = N_.new("ShaderNodeBackground")
    L_.new(tc.outputs["Generated"], mp.inputs["Vector"])
    L_.new(mp.outputs["Vector"], env.inputs["Vector"])
    L_.new(env.outputs["Color"], bg.inputs["Color"])
    BG[key] = (bg, mp)
    if acc is None:
        acc = bg.outputs["Background"]
    else:
        add = N_.new("ShaderNodeAddShader")
        L_.new(acc, add.inputs[0])
        L_.new(bg.outputs["Background"], add.inputs[1])
        acc = add.outputs["Shader"]
L_.new(acc, outw.inputs["Surface"])
sun_d = bpy.data.lights.new("KR_Sun", "SUN")
sun_d.angle = math.radians(0.53)
sun_d.use_nodes = True
sbb = sun_d.node_tree.nodes.new("ShaderNodeBlackbody")
sun_d.node_tree.links.new(sbb.outputs["Color"], sun_d.node_tree.nodes["Emission"].inputs["Color"])
sun_o = bpy.data.objects.new("KR_Sun", sun_d)
C.objects.link(sun_o)
sc.frame_start, sc.frame_end = 1, len(SHOTS)
for f, s in enumerate(SHOTS, start=1):
    sc.timeline_markers.new(s["name"], frame=f).camera = s["cam"]
    for key, (bg, mp) in BG.items():
        bg.inputs["Strength"].default_value = s["ws"] if key == s["world"] else 0.0
        bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(s["wr"]))
        mp.inputs["Rotation"].keyframe_insert("default_value", frame=f)
    su = s["sun"] or dict(elev=30.0, az=0.0, energy=0.0, temp=5000.0)
    sun_d.energy = su["energy"]
    sun_d.keyframe_insert("energy", frame=f)
    sbb.inputs["Temperature"].default_value = su["temp"]
    sbb.inputs["Temperature"].keyframe_insert("default_value", frame=f)
    el, az = math.radians(su["elev"]), math.radians(su["az"])
    src = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun_o.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    sun_o.keyframe_insert("rotation_euler", frame=f)
    sc.view_settings.exposure = s["exposure"]
    sc.view_settings.keyframe_insert("exposure", frame=f)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
lookdev.setup_cycles(sc, res=(2560, 1440), samples=48, adaptive=0.02, volume_bounces=1, diffuse_bounces=5, exposure=0.0)
lookdev.setup_compositor(sc)
for f, s in enumerate(SHOTS, start=1):
    sc.frame_set(f)
    sc.camera = s["cam"]
    preflight.run_preflight(sc, mode="exterior" if s["world"] else "interior", subjects=(), check_mep=False, strict="--preview" not in argv)
for e in HV.ISSUES:
    print("ISSUE:", e)
if "--preview" in argv:
    i = argv.index("--preview")
    frs, outd = [int(x) for x in argv[i + 1].split(",")], argv[i + 2]
    res = int(argv[i + 3]) if len(argv) > i + 3 else 640
    sc.render.resolution_x, sc.render.resolution_y = res, res * 9 // 16
    sc.cycles.samples = int(argv[i + 4]) if len(argv) > i + 4 else 12
    os.makedirs(outd, exist_ok=True)
    for fr in frs:
        sc.frame_set(fr)
        sc.camera = SHOTS[fr - 1]["cam"]
        sc.render.filepath = os.path.join(outd, f"r{fr:02d}_{SHOTS[fr - 1]['name']}.png")
        bpy.ops.render.render(write_still=True)
        light_check.audit_frame(sc.render.filepath, mode="exterior" if SHOTS[fr - 1]["world"] else "interior", label=SHOTS[fr - 1]["name"])
elif not os.environ.get("KV2_NO_SAVE"):
    sc.frame_set(1)
    sc.camera = SHOTS[0]["cam"]
    bpy.ops.file.pack_all()
    outb = os.environ.get("SET_BLEND", "/tmp/kv2_regular.blend")
    bpy.ops.wm.save_as_mainfile(filepath=outb, compress=True)
    print("BUILT", outb, [s["name"] for s in SHOTS])
