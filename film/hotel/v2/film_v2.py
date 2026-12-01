"""AVITOR for Hotels v2 (Dev, 1 Dec: redo; show it working, slower, no stills-with-a-slide).
Built on the canonical scene library (hotel_stills / hotel_film), with everything that the voice claims animated:
cool air drifting down out of the cassettes, sheers moving in that air, rising steam, a filling bath, a heated pool
with real moving water (Ocean modifier) and mist, a bubbling hot tub. Same CLI as hotel_film.py.
  python film/hotel/v2/film_v2.py -- --shot N02 --frames 1-60 --out <dir> [--res 1920] [--spp 32] [--fps 60] [--pick]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(HERE, "..", "hotel_film.py")
_s = open(_p).read()
_s = _s[:_s.index('if __name__ == "__main__":')].replace('HERE = os.path.dirname(os.path.abspath(__file__))',
                                                           f'HERE = {os.path.dirname(os.path.abspath(_p))!r}')
_me = __file__
__file__ = os.path.abspath(_p)            # the library resolves REPO from its own location
exec(compile(_s, _p, "exec"))      # noqa: S102 (our own library: stills builders, flags, court, cameras, world)
__file__ = _me

import bpy                       # noqa: E402
from mathutils import Vector     # noqa: E402


# ============================================================================================ motion helpers
def drive(sock_or_obj, path, expr, index=-1):
    fc = sock_or_obj.driver_add(path, index) if index >= 0 else sock_or_obj.driver_add(path)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = expr
    return fc


def animate_volumes():
    """Coanda air drifts down and outward; steam rises. (Mapping offset over time = the pattern really moves.)"""
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        mp = next((n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeMapping"), None)
        if not mp:
            continue
        if m.name.endswith("_Mat") and any(n.bl_idname == "ShaderNodeVolumePrincipled" for n in m.node_tree.nodes):
            drive(mp.inputs["Location"], "default_value", "frame*0.020", 2)          # air falls
            drive(mp.inputs["Location"], "default_value", "frame*0.004", 0)
        elif m.name.endswith("_SteamMat"):
            drive(mp.inputs["Location"], "default_value", "-frame*0.016", 2)         # steam rises
            drive(mp.inputs["Location"], "default_value", "frame*0.003", 1)


def sway_sheers(prefix="GR_Sheer"):
    """Sheer panels lift and fall in the cassette's air (each strip slightly out of phase)."""
    for o in bpy.data.objects:
        if o.name.startswith(prefix):
            k, j = (int(x) for x in o.name[len(prefix):].split("_")[:2])
            drive(o, "location", f"0.035*sin(frame*0.045 + {j * 0.55 + k * 1.3:.2f})", 1)
            drive(o, "rotation_euler", f"0.03*sin(frame*0.04 + {j * 0.4:.2f})", 0)


def bolder_air(density=2.2):
    for m in bpy.data.materials:
        if "CoolAir" in m.name:
            for n in m.node_tree.nodes:
                if n.bl_idname == "ShaderNodeVolumePrincipled":
                    n.inputs["Color"].default_value = (0.62, 0.84, 1.0, 1.0)
                    n.inputs["Emission Strength"].default_value = 0.05
                if n.bl_idname == "ShaderNodeMath" and n.operation == "MULTIPLY" and not n.inputs[1].is_linked \
                        and 0.05 < n.inputs[1].default_value < 1.0:
                    n.inputs[1].default_value = density


# ============================================================================================ the pool hall
def s_pool(ox=3800.0):
    """A hotel's heated indoor pool: glazed wall to a garden, stone deck, a 10 x 4 m pool whose water really moves,
    mist over the warm water, a round hot tub bubbling and steaming, loungers, towels, plants."""
    c = coll("H16_Pool")
    W, D, H = 18.0, 11.0, 5.0
    t = 0.25
    deck = MAT["marble"]
    tile = std._principled("h_pool_tile", (0.70, 0.86, 0.88), rough=0.18, coat=0.3, noise=0.03)
    PX0, PX1, PY0, PY1, PD = ox + 3.0, ox + 13.0, 3.0, 7.0, 1.4
    for nm, lo, hi in (("S", (ox, 0.0, -0.3), (ox + W, PY0, 0.0)), ("N", (ox, PY1, -0.3), (ox + W, D, 0.0)),
                       ("W", (ox, PY0, -0.3), (PX0, PY1, 0.0)), ("E", (PX1, PY0, -0.3), (ox + W, PY1, 0.0))):
        K.box(c, f"PL_Deck{nm}", lo, hi, deck)
    K.box(c, "PL_BasinFloor", (PX0, PY0, -PD - 0.1), (PX1, PY1, -PD), tile)
    for nm, lo, hi in (("S", (PX0, PY0 - 0.05, -PD), (PX1, PY0, 0.0)), ("N", (PX0, PY1, -PD), (PX1, PY1 + 0.05, 0.0)),
                       ("W", (PX0 - 0.05, PY0, -PD), (PX0, PY1, 0.0)), ("E", (PX1, PY0, -PD), (PX1 + 0.05, PY1, 0.0))):
        K.box(c, f"PL_Basin{nm}", lo, hi, tile)
    K.box(c, "PL_Coping", (PX0 - 0.35, PY0 - 0.35, 0.0), (PX1 + 0.35, PY0, 0.03), MAT["sandstone"])
    K.box(c, "PL_CopingN", (PX0 - 0.35, PY1, 0.0), (PX1 + 0.35, PY1 + 0.35, 0.03), MAT["sandstone"])
    # the water: a fine grid with an Ocean modifier (displace), time = frame, gentle swell + ripples
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=220, y_subdivisions=90, size=1.0)
    wv = bpy.context.active_object
    wv.name = "PL_Water"
    wv.scale = (PX1 - PX0, PY1 - PY0, 1.0)
    wv.location = ((PX0 + PX1) / 2, (PY0 + PY1) / 2, -0.14)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for cc in list(wv.users_collection):
        cc.objects.unlink(wv)
    c.objects.link(wv)
    oc = wv.modifiers.new("ocean", "OCEAN")
    oc.geometry_mode = "DISPLACE"
    oc.resolution = 9
    oc.spatial_size = 8
    oc.wave_scale = 0.035
    oc.choppiness = 0.6
    oc.wind_velocity = 2.2
    oc.wave_scale_min = 0.0
    drive(oc, "time", "frame/60.0")
    water = std._principled("h_pool_water", (0.16, 0.55, 0.62), rough=0.04, trans=0.0, coat=0.8, noise=0.0)   # lit aqua, glossy (no caustics needed)
    bw = next(n for n in water.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    bw.inputs["IOR"].default_value = 1.333
    bw.inputs["Specular IOR Level"].default_value = 0.6
    wv.data.materials.append(water)
    for p in wv.data.polygons:
        p.use_smooth = True
    # mist over the warm water (two long low steam veils, rising)
    for k, x in enumerate((PX0 + 2.5, PX0 + 7.5)):
        s_, v_ = lookdev.add_water_stream_and_steam(c, f"PL_Mist{k}", (x, (PY0 + PY1) / 2, 0.2), -0.1, steam_density=3.0)
        s_.hide_render = True
        v_.scale = (8.0, 6.5, 1.3)
        v_.location.z = 0.5
    # the hot tub: round plunge, steam, bubbling surface
    K.cyl(c, "PL_HotTubShell", 1.05, (ox + 15.3, 8.6, 0.0), (ox + 15.3, 8.6, 0.92), MAT["sandstone"], 64)
    K.cyl(c, "PL_HotTubRim", 1.12, (ox + 15.3, 8.6, 0.92), (ox + 15.3, 8.6, 0.98), MAT["marble"], 64)
    K.cyl(c, "PL_HotTubInner", 0.86, (ox + 15.3, 8.6, 0.30), (ox + 15.3, 8.6, 0.985), tile, 64)
    s_, v_ = lookdev.add_water_stream_and_steam(c, "PL_TubSteam", (ox + 15.3, 8.6, 1.3), 0.95, steam_density=5.0)
    s_.hide_render = True
    v_.scale = (2.6, 3.4, 1.8)
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=0.85, fill_type="NGON", location=(ox + 15.3, 8.6, 0.90))
    bub = bpy.context.active_object
    bub.name = "PL_TubWater"
    for cc in list(bub.users_collection):
        cc.objects.unlink(bub)
    c.objects.link(bub)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=24)
    bpy.ops.object.mode_set(mode="OBJECT")
    ob2 = bub.modifiers.new("boil", "OCEAN")
    ob2.geometry_mode = "DISPLACE"
    ob2.resolution = 7
    ob2.spatial_size = 2
    ob2.wave_scale = 0.05
    ob2.choppiness = 1.2
    ob2.wind_velocity = 6.0
    drive(ob2, "time", "frame/30.0")
    bub.data.materials.append(water)
    # room: back wall glazed to a garden, side walls stone, ceiling with a long cove
    K.box(c, "PL_Ceil", (ox - t, -t, H), (ox + W + t, D + t, H + 0.2), MAT["ivory"])
    K.wall(c, "PL_Back", ox - t, ox + W + t, 0.0, H, D, t, MAT["ivory"], [(ox + 1.0, ox + W - 1.0, 0.3, H - 0.6)])
    K.slider(c, "PL_Glass", ox + 1.0, ox + W - 1.0, 0.3, H - 0.6, D, panels=6, portal=True)
    K.box(c, "PL_Front", (ox - t, -t, 0.0), (ox + W + t, 0.0, H), MAT["ivory"])
    K.box(c, "PL_WallL", (ox - t, 0.0, 0.0), (ox, D, H), MAT["sandstone"], 0.004)
    K.box(c, "PL_WallR", (ox + W, 0.0, 0.0), (ox + W + t, D, H), MAT["sandstone"], 0.004)
    K.box(c, "PL_Cove", (ox + 0.5, 0.5, H - 0.04), (ox + W - 0.5, 0.56, H - 0.01), MAT["cove"])
    K.box(c, "PL_Garden", (ox - 20.0, D + 0.3, -0.3), (ox + W + 20.0, D + 25.0, -0.2), MAT["lawn"])
    for k, x in enumerate((ox - 2.0, ox + 4.0, ox + 10.0, ox + 16.0, ox + 22.0)):
        ph(c, "tree_small_02", f"PL_Tree{k}", (x, D + 6.0 + 2.0 * (k % 2), -0.2), 40.0 * k, 2.6)
    # loungers with folded towels along the north deck, plants, a towel stack
    for k, x in enumerate((ox + 3.5, ox + 6.0, ox + 8.5, ox + 11.0)):
        std.rbox(f"PL_Lounger{k}", (0.68, 1.9, 0.30), (x, 9.05, 0.30), mat=MAT["linen"], bev=0.05, coll=c)
        std.rbox(f"PL_LoungerBack{k}", (0.68, 0.10, 0.55), (x, 9.95, 0.62), mat=MAT["linen"], bev=0.04, rot=(0.5, 0, 0), coll=c)
        for j, dx in enumerate((-0.28, 0.28)):
            K.box(c, f"PL_LoungerLeg{k}{j}", (x + dx - 0.02, 8.2, 0.0), (x + dx + 0.02, 9.9, 0.15), MAT["bronze"], 0.002)
        std.rbox(f"PL_Towel{k}", (0.45, 0.30, 0.08), (x, 8.55, 0.49), mat=MAT["accent"], bev=0.03, coll=c)
    for k, (x, y) in enumerate(((ox + 1.0, 9.6), (ox + 13.8, 9.8), (ox + 1.0, 1.2), (ox + 17.2, 1.4))):
        ph(c, "potted_plant_02", f"PL_Plant{k}", (x, y, 0.0), 30.0 * k, 1.5)
    for k, (x, y) in enumerate(((3.0, 1.5), (9.0, 1.5), (15.0, 1.5), (3.0, 9.0), (9.0, 9.0), (15.0, 5.0))):
        lookdev.add_recessed_downlight(f"PL_DL{k}", (ox + x, y, H), "downlight_55deg.ies", power=320.0, temp_k=4000.0,
                                       coll=c)


# ============================================================================================ the shot list (v2)
POOL = 3800.0
SHOTS_FILM = [
    ("N01", 6.2, [1], "exterior_morning", [(0, (20.0, -84.0, 1.7), (20.0, 0.0, 9.0)), (1, (20.0, -60.0, 4.6), (20.0, 0.0, 10.0))], dict(lens=24.0, shift_y=0.12)),
    ("N02", 6.4, [3], "guest_room", [(0, (ROOM + 4.15, 0.3, 1.55), (ROOM + 1.4, 4.4, 1.55)), (1, (ROOM + 3.8, 0.6, 1.5), (ROOM + 1.0, 4.6, 1.5))], dict(lens=24.0, shift_y=0.10, air=True)),
    ("N04", 7.0, [7], "winter_bath", [(0, (BATH + 1.7, 2.6, 1.75), (BATH + 3.05, 4.35, 0.55)), (1, (BATH + 2.05, 3.05, 1.6), (BATH + 3.05, 4.35, 0.55))], dict(lens=30.0, level=False, nobeam=True, air=True, steam=7.0)),
    ("N05", 7.6, [16], "pool_day", [(0, (POOL + 3.0, 1.0, 1.5), (POOL + 11.0, 6.0, 0.4)), (1, (POOL + 10.6, 2.4, 1.5), (POOL + 15.3, 8.6, 0.7))], dict(lens=26.0, shift_y=-0.10, air=True)),
]
SHOTS_FILM += [   # v2 opening, take 2 (Dev: build up, four needs, then "that's it")
    ("M01", 5.0, [1], "exterior_morning", [(0, (20.0, -72.0, 1.7), (20.0, 0.0, 11.0)), (1, (20.0, -58.0, 6.0), (20.0, 0.0, 12.0))], dict(lens=24.0, shift_y=0.10)),
    ("M02", 3.0, [3], "guest_room", [(0, (ROOM + 3.4, 1.2, 1.5), (ROOM + 2.3, 4.6, 2.0)), (1, (ROOM + 3.15, 1.6, 1.45), (ROOM + 2.1, 4.7, 2.0))], dict(lens=24.0, level=False, air=True)),
    ("M03", 3.0, [7], "winter_bath", [(0, (BATH + 1.85, 2.85, 1.7), (BATH + 3.05, 4.35, 0.6)), (1, (BATH + 2.1, 3.15, 1.6), (BATH + 3.05, 4.35, 0.6))], dict(lens=32.0, level=False, nobeam=True, air=True, steam=7.0)),
    ("M04", 3.0, [10], "floor_heating_beam", [(0, (LOUNGE + 5.5, 0.5, 1.5), (LOUNGE + 2.6, 4.4, 2.0)), (1, (LOUNGE + 5.1, 0.75, 1.5), (LOUNGE + 2.4, 4.4, 2.0))], dict(lens=24.0, level=False, nobeam=True, warm_air=True)),
    ("M05", 3.6, [4], "hotel_section", [(0, (900.0 + 6.5, -9.8, 4.6), (900.0 + 6.0, 3.0, 4.5)), (1, (900.0 + 5.4, -8.6, 4.5), (900.0 + 5.2, 3.0, 4.4))], dict(lens=30.0)),
    ("M06", 5.0, [9], "same_space", [(0, (1800.0 + 1.6, -12.0, 1.6), (1800.0 + 2.6, 1.0, 1.2)), (1, (1800.0 + 1.6, -9.0, 3.8), (1800.0 + 2.8, 1.0, 1.0))], dict(lens=30.0)),
    ("M07", 8.0, [9], "same_space", [(0, (1800.0 + 2.4, -4.8, 1.4), (1800.0 + 3.2, 1.0, 1.0)), (1, (1800.0 + 2.9, -3.5, 1.3), (1800.0 + 3.4, 1.0, 1.0))], dict(lens=32.0)),
]
SHOTS_FILM += [   # take 3, planned: docs/films/08_hotel_spa/V2_OPENING_PLAN.md (level cameras, one intent per shot)
    ("K01", 5.5, [1], "exterior_morning", [(0, (20.0, -76.0, 1.7), (20.0, 0.0, 10.0)), (1, (20.0, -60.0, 2.2), (20.0, 0.0, 10.0))], dict(lens=26.0, shift_y=0.14)),
    ("K02", 3.7, [3], "guest_room", [(0, (ROOM + 3.6, 0.35, 1.45), (ROOM + 1.0, 5.0, 1.45)), (1, (ROOM + 4.1, 0.55, 1.45), (ROOM + 1.3, 5.2, 1.45))], dict(lens=24.0, shift_y=0.10, air=True)),
    ("K03", 3.2, [7], "winter_bath", [(0, (BATH + 1.5, 1.9, 1.35), (BATH + 3.05, 4.4, 0.85)), (1, (BATH + 1.8, 2.3, 1.28), (BATH + 3.05, 4.4, 0.85))], dict(lens=30.0, shift_y=-0.30, nobeam=True, air=True, steam=7.0, tubwater=True)),
    ("K04", 3.1, [10], "floor_heating_beam", [(0, (LOUNGE + 5.0, 0.45, 1.5), (LOUNGE + 2.0, 4.6, 1.5)), (1, (LOUNGE + 5.6, 0.6, 1.5), (LOUNGE + 2.4, 4.6, 1.5))], dict(lens=24.0, shift_y=0.03, nobeam=True, warm_air=True)),
    ("K05", 4.2, [4], "hotel_section", [(0, (900.0 + 6.5, -17.0, 5.0), (900.0 + 6.0, 3.0, 4.6)), (1, (900.0 + 6.0, -12.0, 4.7), (900.0 + 6.0, 3.0, 4.6))], dict(lens=30.0)),
    ("K06", 4.0, [9], "same_space", [(0, (1800.0 + 1.6, -12.0, 1.6), (1800.0 + 2.6, 1.0, 1.2)), (1, (1800.0 + 1.6, -9.0, 3.8), (1800.0 + 2.8, 1.0, 1.0))], dict(lens=30.0)),
    ("K07", 7.3, [9], "same_space", [(0, (1800.0 + 2.4, -4.8, 1.4), (1800.0 + 3.2, 1.0, 1.0)), (0.7, (1800.0 + 2.9, -3.5, 1.3), (1800.0 + 3.4, 1.0, 1.0)), (1, (1800.0 + 2.9, -3.5, 1.3), (1800.0 + 3.4, 1.0, 1.0))], dict(lens=32.0)),
]
SET_SHOTS = [
    ("N03", 5.0, "set_gym", "Cam_Hero_Gym_Floor", 1.4, -0.3),
]


def frames_of(secs):
    return int(round(secs * FPS))


EXTRA_LIGHT["pool_day"] = dict(ws=1.0, wr=150.0, exposure=1.1, sun=dict(elev=38.0, az=200.0, energy=3.6, temp=5800.0),
                               mode="interior")
_build_v1 = build


def build(scenes):                      # noqa: F811 (extends the library's build with the pool)
    rest = [k for k in scenes if k != 16]
    if rest:
        _build_v1(rest)
    for o in list(bpy.data.objects):     # Dev: no tower ACs
        if o.name.startswith("FH_Tower"):
            bpy.data.objects.remove(o, do_unlink=True)
    if 16 in scenes:
        s_pool()


_setup_v1 = setup_shot


def setup_shot(key):                    # noqa: F811
    n, mode, ex = _setup_v1(key)
    if ex.get("air"):
        bolder_air(2.2)
        animate_volumes()
        sway_sheers()
    if ex.get("warm_air"):               # winter: the same ceiling unit breathes warm air (a warm, rising-then-spreading veil)
        c = bpy.data.collections["H10_Floor"]
        lookdev.add_coanda_airflow(c, "FH_WarmAir", (LOUNGE + 3.9, 4.25, 3.2 - 0.5), (3.2, 2.6, 0.9), density=0.5)
        for m in bpy.data.materials:
            if m.name.startswith("FH_WarmAir"):
                for nn in m.node_tree.nodes:
                    if nn.bl_idname == "ShaderNodeVolumePrincipled":
                        nn.inputs["Color"].default_value = (1.0, 0.80, 0.60, 1.0)
                        nn.inputs["Emission Color"].default_value = (1.0, 0.62, 0.35, 1.0)
                        nn.inputs["Emission Strength"].default_value = 0.05
                    if nn.bl_idname == "ShaderNodeMath" and nn.operation == "MULTIPLY" and not nn.inputs[1].is_linked \
                            and 0.05 < nn.inputs[1].default_value < 1.0:
                        nn.inputs[1].default_value = 2.0
        animate_volumes()
    if key == "N04" or ex.get("tubwater"):   # the bath is filling: water in the tub, rippling under the stream
        c = bpy.data.collections["H7_Winter"]
        bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1.0, fill_type="NGON", location=(BATH + 3.05, 3.65, 0.42))
        w = bpy.context.active_object
        w.name = "WB_TubWater"
        w.scale = (0.74, 0.31, 1.0)
        for cc in list(w.users_collection):
            cc.objects.unlink(w)
        c.objects.link(w)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.subdivide(number_cuts=20)
        bpy.ops.object.mode_set(mode="OBJECT")
        oc = w.modifiers.new("rip", "OCEAN")
        oc.geometry_mode = "DISPLACE"
        oc.resolution, oc.spatial_size, oc.wave_scale, oc.choppiness, oc.wind_velocity = 7, 1, 0.012, 0.8, 4.0
        drive(oc, "time", "frame/30.0")
        wm = std._principled("h_bath_water", (0.55, 0.70, 0.72), rough=0.03, trans=0.0, coat=0.8, noise=0.0)
        w.data.materials.append(wm)
        w.location.z = 0.32 + 0.14 * 0.0
        w.keyframe_insert("location", index=2, frame=1)
        w.location.z = 0.46
        w.keyframe_insert("location", index=2, frame=n)
    if ex.get("steam"):
        for m in bpy.data.materials:
            if m.name.endswith("_SteamMat"):
                for nn in m.node_tree.nodes:
                    if nn.bl_idname == "ShaderNodeVolumePrincipled":
                        nn.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
                        nn.inputs["Emission Color"].default_value = (1.0, 0.97, 0.94, 1.0)
                        nn.inputs["Emission Strength"].default_value = 0.04
                    if nn.bl_idname == "ShaderNodeMath" and nn.operation == "MULTIPLY" and not nn.inputs[1].is_linked:
                        nn.inputs[1].default_value = ex["steam"]
    return n, mode, ex


_render_set_v1 = render_set


def render_set(key, f0, f1, out, res, spp):     # noqa: F811 (the gym at peak hour: cool air pours from every cassette)
    import lookdev as LD
    row = next(r for r in SET_SHOTS if r[0] == key)
    _, secs, blend, camname, push, expo = row
    n = frames_of(secs)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(REPO, "assets", "standard", blend, blend + ".blend"))
    s = bpy.context.scene
    for o in list(bpy.data.objects):
        if "avitor" in o.name.lower() and "cam" not in o.name.lower():
            bpy.data.objects.remove(o, do_unlink=True)
    cas = [o for o in bpy.data.objects if "cassette" in o.name.lower() and o.type in ("EMPTY", "MESH")
           and (o.instance_type == "COLLECTION" or o.parent is None)]
    seen = []
    for o in cas:
        p = o.matrix_world.translation
        if any((p - q).length < 1.0 for q in seen) or p.z < 2.0:
            continue
        seen.append(p.copy())
        LD.add_coanda_airflow(s.collection, f"GYM_CoolAir{len(seen)}", (p.x, p.y, p.z - 0.5), (2.8, 2.8, 0.95), density=0.5)
    print("gym cassettes with air:", len(seen))
    bolder_air(2.4)
    animate_volumes()
    cam_o = bpy.data.objects[camname]
    s.camera = cam_o
    fwd = cam_o.matrix_world.to_3x3() @ Vector((0, 0, -1))
    fwd.z = 0.0
    fwd.normalize()
    p0 = cam_o.location.copy()
    cam_o.keyframe_insert("location", frame=1)
    cam_o.location = p0 + fwd * push
    cam_o.keyframe_insert("location", frame=n)
    s.frame_start, s.frame_end = 1, n
    s.render.engine = "CYCLES"
    LD.setup_cycles(s, res=(res, res * 9 // 16), samples=spp, adaptive=0.02, volume_bounces=1, diffuse_bounces=4,
                    exposure=expo)
    s.view_settings.exposure = expo
    s.render.use_persistent_data = True
    lean(s)
    os.makedirs(out, exist_ok=True)
    frames = PICK(n) if PICK else range(max(1, f0), min(n, f1) + 1)
    for f in frames:
        s.frame_set(f)
        s.render.filepath = os.path.join(out, f"{key}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]

    def arg(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    FPS = int(arg("--fps", 60))
    if "--pick" in a:
        PICK = lambda n: [1, n // 2, n]    # noqa: E731
    key = arg("--shot")
    fr = arg("--frames", "1-99999").split("-")
    out, res, spp = arg("--out"), int(arg("--res", 1920)), int(arg("--spp", 32))
    if any(r[0] == key for r in SET_SHOTS):
        render_set(key, int(fr[0]), int(fr[1]), out, res, spp)
    else:
        render(key, int(fr[0]), int(fr[1]), out, res, spp)
