"""AVITOR for Hotels: the film (1 Dec 2026). Every shot is its own frame range, rendered on its own, so any shot can be
fixed and re-rendered without touching the rest. Picture only: titles, voice and music are added in the cut
(film/hotel/hotel_cut.py), so wording fixes never need a re-render.

  python film/hotel/hotel_film.py --shot S09 --frames 1-120 --out <dir> [--res 1920] [--spp 32] [--fps 60]
  python film/hotel/hotel_film.py --list            # shots, scenes and frame counts (at --fps)
  python film/hotel/hotel_film.py --set set_gym ... # the gym / kitchen sets are rendered from their own .blend

Reuses the canonical stills builder (film/hotel/hotel_stills.py: std + archkit + lookdev + mep + preflight) and adds:
the stage, the two-AVITOR + two-tank roof court, the boiler room, the engineer's desk, flags at the gate, camera moves,
fan spin (DONT #24: rotation_mode ZXY about the fan's own Z), the floor beam sweep and the safe-mode light.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "hotel_stills.py")).read()
_cut = _src.index("# ====================================================================== build")
exec(compile(_src[:_cut], os.path.join(HERE, "hotel_stills.py"), "exec"), globals())   # noqa: S102 (our own builder)

import bpy                       # noqa: E402
from mathutils import Vector     # noqa: E402

FPS = 60
PICK = None

# ====================================================================================================== new scenes
def flags(c, ox):
    """Five flags on tall poles in front of the canopy, waving (Wave modifier: real motion, no keyframes)."""
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(os.environ.get("AVITOR_WORK_DIR", "/tmp"), "wrenfield_flag.png")
    im = Image.new("RGB", (900, 600), (8, 52, 62))
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(os.path.join(FONT_DIR, "CormorantGaramond.ttf"), 250)
    f2 = ImageFont.truetype(os.path.join(FONT_DIR, "InterDisplay-Medium.otf"), 54)
    d.text((450, 250), "W", fill=(236, 238, 240), font=f1, anchor="mm")
    d.text((450, 470), "THE WRENFIELD", fill=(236, 238, 240), font=f2, anchor="mm")
    im.save(p)
    fm = bpy.data.materials.new("h_flag")
    fm.use_nodes = True
    nt = fm.node_tree
    bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(p)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.8
    if "Sheen Weight" in bs.inputs:
        bs.inputs["Sheen Weight"].default_value = 0.4
    for k in range(5):
        x = ox + 14.0 + k * 3.0
        K.cyl(c, f"Flag_Pole{k}", 0.055, (x, -10.2, 0.0), (x, -10.2, 7.3), MAT["brass"], 16)
        sphere(c, f"Flag_Finial{k}", 0.08, (x, -10.2, 7.36), MAT["brass"], 12)
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=36, y_subdivisions=24, size=1.0)
        g = bpy.context.active_object
        g.name = f"Flag_{k}"
        g.scale = (2.2, 1.45, 1.0)
        g.rotation_euler = (math.pi / 2, 0.0, 0.0)
        g.location = (x + 1.15, -10.2, 6.5)
        g.data.materials.append(fm)
        for cc in list(g.users_collection):
            cc.objects.unlink(g)
        c.objects.link(g)
        w = g.modifiers.new("wave", "WAVE")
        w.use_x, w.use_y = True, False
        w.height, w.width, w.narrowness, w.speed = 0.06, 0.55, 1.2, 0.012
        w.start_position_x = -0.5
        w.time_offset = -k * 7.0
        sd = g.modifiers.new("solid", "SOLIDIFY")
        sd.thickness = 0.004


def fan_objects():
    out = []
    for cname in ("L_STD_avitor__5tr_closed",):
        lc = bpy.data.collections.get(cname)
        if not lc:
            continue
        for o in lc.all_objects:
            if o.type == "EMPTY" and o.name.split(".")[0] in ("fan", "fan_spin"):
                out.append(o)
    return out


def spin_fans(expr):
    """Spin every AVITOR fan about its own axis. DONT #24: never rotation_euler.z in XYZ on the pre-rotated empty."""
    fans = fan_objects()
    for o in fans:
        if o.name.split(".")[0] == "fan":
            o.rotation_mode = "ZXY"
        o.driver_remove("rotation_euler", 2)
        d = o.driver_add("rotation_euler", 2).driver
        d.type = "SCRIPTED"
        d.expression = expr
    return len(fans)


def s_stage(ox=2400.0):
    c = coll("H12_Stage")
    floor = std._principled("h_stage_floor", (0.035, 0.036, 0.04), rough=0.28, coat=0.4, noise=0.01)
    K.box(c, "ST_Floor", (ox - 30.0, -30.0, -0.1), (ox + 30.0, 30.0, 0.0), floor)
    K.box(c, "ST_Back", (ox - 30.0, 9.0, 0.0), (ox + 30.0, 9.3, 12.0), std._principled("h_stage_back", (0.02, 0.02, 0.022), rough=0.9))
    put(c, "avitor", "STD_avitor__5tr_closed", "AVITOR_STAGE", (ox, 0.0, 0.0), -25.0)
    put(c, "avitor", "STD_avitor__5tr_open", "AVITOR_OPEN", (ox + 6.0, 0.0, 0.0), -30.0)
    for nm, loc, rot, e, size, t in (("Key", (ox - 2.5, -3.0, 4.0), (0.9, 0.0, -0.7), 900.0, 2.2, 5600.0),
                                    ("Rim", (ox + 2.5, 2.8, 3.5), (-0.9, 0.0, 2.4), 700.0, 1.2, 6500.0),
                                    ("KeyO", (ox + 3.5, -3.0, 4.0), (0.9, 0.0, -0.7), 900.0, 2.2, 5600.0),
                                    ("RimO", (ox + 8.5, 2.8, 3.5), (-0.9, 0.0, 2.4), 700.0, 1.2, 6500.0)):
        ld = bpy.data.lights.new(f"ST_{nm}", "AREA")
        ld.energy, ld.size = e, size
        ld.color = (1.0, 1.0, 1.0)
        o = bpy.data.objects.new(f"ST_{nm}", ld)
        o.location, o.rotation_euler = loc, rot
        c.objects.link(o)
        STAGE_LIGHTS.append(o)


STAGE_LIGHTS = []


def court_module(c, X1, tag, tank_scale=1.35):
    """One AVITOR (1:1, rule 7b) + its big hot-water tank, piped exactly like the keynote yard (home_v2.yard), into a
    stone riser on its west side. All pipes via mep.py."""
    av = put(c, "avitor", "STD_avitor__5tr_closed", f"AVITOR_{tag}", (X1 + 1.05, 1.60, 0.12), 0.0)
    K.box(c, f"{tag}_Pad", (X1 + 0.3, 1.0, 0.03), (X1 + 2.25, 4.6, 0.12), M["concrete"], 0.006)
    tk = put(c, "hw_tank", "STD_hw_tank__L500_PLANT", f"Tank_{tag}", (X1 + 1.35, 3.55, 0.12), 225.0)
    tk.scale = (tank_scale,) * 3
    bpy.context.view_layer.update()
    pw = HV.port_world
    P = {q: pw(av, f"PORT_{q}_1") for q in ("chw_supply", "chw_return", "hw_supply", "hw_return")}
    Tp = {q: pw(tk, f"PORT_{q}_1") for q in ("heat_in", "heat_out", "hw_supply", "hw_return")}
    for q, p in P.items():
        mep.port(f"{tag}_AV_{q}", p, (-1, 0, 0))
    mep.port(f"{tag}_TK_heat_in", Tp["heat_in"], (0, -1, 0))
    mep.port(f"{tag}_TK_heat_out", Tp["heat_out"], (0, -1, 0))
    mep.port(f"{tag}_TK_hw_supply", Tp["hw_supply"], (0, 0, 1))
    mep.port(f"{tag}_TK_hw_return", Tp["hw_return"], (-1, 0, 0))
    XW, ZE = X1 + 0.12, 3.05
    LANE = {"chw_return": 2.80, "chw_supply": 2.95, "dhw_supply": 3.10, "dhw_return": 3.25}
    for q, y in LANE.items():
        mep.port(f"{tag}_IN_{q}", (X1 - 0.12, y, ZE), (1, 0, 0), kind="wall")
    cold = {f: lookdev.pipe_flow_material("cold", f) for f in "SR"}
    hot = {f: lookdev.pipe_flow_material("hot", f) for f in "SR"}
    Rc, Rh = 0.026, 0.024
    s, r = P["chw_supply"], P["chw_return"]
    mep.run(c, f"{tag}_CHW_R", "cold", "R", [r, (XW, r.y, r.z), (XW, r.y, ZE), (XW, LANE["chw_return"], ZE),
                                              (X1 - 0.12, LANE["chw_return"], ZE)], Rc, f"{tag}_AV_chw_return", f"{tag}_IN_chw_return", cold["R"])
    mep.run(c, f"{tag}_CHW_S", "cold", "S", [s, (X1 + 0.25, s.y, s.z), (X1 + 0.25, s.y, ZE), (X1 + 0.25, LANE["chw_supply"], ZE),
                                              (X1 - 0.12, LANE["chw_supply"], ZE)], Rc, f"{tag}_AV_chw_supply", f"{tag}_IN_chw_supply", cold["S"])
    mep.BEND["tight"] = 0.07
    hs, hr, ti, to = P["hw_supply"], P["hw_return"], Tp["heat_in"], Tp["heat_out"]
    mep.run(c, f"{tag}_HEAT_S", "hot", "S", [hs, (X1 + 0.34, hs.y, hs.z), (X1 + 0.34, ti.y - 0.30, hs.z), (X1 + 0.34, ti.y - 0.30, ti.z),
                                              (ti.x, ti.y - 0.30, ti.z), ti], Rh, f"{tag}_AV_hw_supply", f"{tag}_TK_heat_in", hot["S"], size="tight")
    mep.run(c, f"{tag}_HEAT_R", "hot", "R", [hr, (hr.x - 0.10, hr.y, hr.z), (hr.x - 0.10, hr.y, 0.25), (hr.x - 0.10, to.y - 0.16, 0.25),
                                              (hr.x - 0.10, to.y - 0.16, to.z), (to.x, to.y - 0.16, to.z), to], Rh, f"{tag}_AV_hw_return", f"{tag}_TK_heat_out", hot["R"], size="tight")
    ts, tr = Tp["hw_supply"], Tp["hw_return"]
    zt = max(ts.z + 0.35, ZE - 0.6)
    mep.run(c, f"{tag}_DHW_S", "hot", "S", [ts, (ts.x, ts.y, zt), (ts.x, LANE["dhw_supply"], zt), (XW, LANE["dhw_supply"], zt),
                                             (XW, LANE["dhw_supply"], ZE), (X1 - 0.12, LANE["dhw_supply"], ZE)], Rh, f"{tag}_TK_hw_supply", f"{tag}_IN_dhw_supply", hot["S"])
    mep.run(c, f"{tag}_DHW_R", "hot", "R", [tr, (tr.x - 0.30, tr.y, tr.z), (tr.x - 0.30, LANE["dhw_return"], tr.z), (XW, LANE["dhw_return"], tr.z),
                                             (XW, LANE["dhw_return"], ZE), (X1 - 0.12, LANE["dhw_return"], ZE)], Rh, f"{tag}_TK_hw_return", f"{tag}_IN_dhw_return", hot["R"])
    G = mep.support_materials()
    for nm, p_, d_ in ((f"{tag}_HEAT_S", Vector((X1 + 0.62, ti.y - 0.30, ti.z)), (1, 0, 0)),
                       (f"{tag}_HEAT_R", Vector((hr.x - 0.10, 2.0, 0.25)), (0, 1, 0)),
                       (f"{tag}_HEAT_R", Vector((X1 + 0.80, to.y - 0.16, to.z)), (1, 0, 0))):
        rr = mep.RUNS[nm]["r"]
        mep.ring(c, p_, Vector(d_), rr, G["galv"])
        foot = Vector((p_.x, p_.y, 0.12))
        mep._bar(c, p_ - Vector((0, 0, rr)), foot, 0.014, G["galv"])
        mep._plate(c, foot + Vector((0, 0, 0.006)), G["galv"])
        mep.RODS.append((p_ - Vector((0, 0, rr + 0.004)), foot, 0.014, nm))
        mep.RUNS[nm]["supports"].append(p_)
    K.box(c, f"{tag}_EntryFrame", (X1, 2.66, ZE - 0.14), (X1 + 0.035, 3.39, ZE + 0.14), M["steel"])
    return av, tk


def s_court2(ox=2700.0):
    """The hotel's roof court: two AVITORs (named 20 TR in type only), each with a big insulated hot-water tank,
    under a slatted shade roof, between two stone risers that take the pipes down into the hotel."""
    c = coll("H13_Court")
    K.box(c, "CT_Slab", (ox - 14.0, -12.0, -0.35), (ox + 22.0, 10.0, 0.0), MAT["pavers"])
    K.box(c, "CT_Floor", (ox - 0.2, 0.6, 0.0), (ox + 7.6, 5.2, 0.03), M["stone"], 0.004)
    RH = 3.9
    mep.BEND.update(style.MEP_BEND)
    mep.FLOOR_Z = 0.03
    mep.SLAB_Z = RH - 0.12
    units = []
    for tag, X1 in (("A", ox + 1.0), ("B", ox + 4.6)):
        K.box(c, f"CT_Riser{tag}", (X1 - 1.0, 0.9, 0.0), (X1, 4.9, RH), MAT["sandstone"], 0.008)
        mep.WALLS.append((Vector((X1 - 0.25, 0.9, 0.0)), Vector((X1, 4.9, RH))))
        units.append(court_module(c, X1, tag))
    K.box(c, "CT_BackWall", (ox - 0.2, 4.9, 0.0), (ox + 7.6, 5.15, RH), MAT["ivory_ext"], 0.004)
    K.box(c, "CT_EastWall", (ox + 7.4, 0.6, 0.0), (ox + 7.6, 5.15, RH), MAT["ivory_ext"], 0.004)
    for k in range(22):                                  # slatted shade roof: hangers anchor to it (no rods into sky)
        y = 0.75 + k * 0.205
        K.box(c, f"CT_Slat{k}", (ox - 0.2, y, RH - 0.12), (ox + 7.6, y + 0.06, RH), MAT["bronze"], 0.002)
    for x in (ox - 0.2, ox + 7.45):
        K.box(c, f"CT_Beam{x:.0f}", (x, 0.6, RH - 0.25), (x + 0.15, 5.15, RH - 0.12), MAT["bronze"], 0.002)
    K.box(c, "CT_FrontBeam", (ox - 0.2, 0.6, RH - 0.25), (ox + 7.6, 0.75, RH - 0.12), MAT["bronze"], 0.002)
    mep.wall_sleeves(c)
    mep.tee_fittings(c)
    style.match_mep_supports(mep)
    for i, (x, y, mdl) in enumerate(((ox - 3.0, -2.0, "potted_plant_02"), (ox + 9.5, -1.5, "shrub_01"),
                                     (ox - 6.0, -6.0, "potted_plant_04"), (ox + 13.0, -5.5, "shrub_02"))):
        K.box(c, f"CT_Planter{i}", (x - 0.5, y - 0.35, 0.0), (x + 0.5, y + 0.35, 0.55), M["concrete"], 0.006)
        ph(c, mdl, f"CT_Plant{i}", (x, y, 0.55), 37.0 * i, 1.2 if "potted" in mdl else 0.9)
    K.box(c, "CT_Parapet", (ox - 14.0, -12.25, 0.0), (ox + 22.0, -12.0, 1.1), MAT["sandstone"], 0.004)
    K.box(c, "CT_CityFloor", (ox - 400.0, -400.0, -30.4), (ox + 400.0, 600.0, -30.0), MAT["road"])
    city(c, ox - 300.0, ox + 300.0, 40.0, 320.0, seed=21, hmin=12.0, hmax=44.0, z0=-30.0)
    # safe-mode lamp on unit B (amber, off until the safe-mode shot)
    amber = std._principled("h_amber", (0.04, 0.04, 0.045), rough=0.3, emis=(1.0, 0.45, 0.04), emis_s=0.0, noise=0.0,
                            unclamped=True)
    sphere(c, "CT_SafeLamp", 0.022, (ox + 4.6 + 1.05 + 0.33, 1.60 - 0.37, 1.02), amber, 12)
    lc = bpy.data.collections.get("L_STD_hw_tank__L500_PLANT")      # the tank's printed capacity is not our number
    if lc:
        for o in lc.all_objects:
            if o.name.startswith("band_capacity"):
                o.hide_render = True
    return units


def s_boiler(ox=3100.0):
    c = coll("H14_Boiler")
    W, D, H = 9.0, 7.0, 4.2
    t = 0.2
    conc = M["concrete"]
    K.box(c, "BR_Floor", (ox - t, -t, -0.12), (ox + W + t, D + t, 0.0), conc)
    K.box(c, "BR_Ceil", (ox - t, -t, H), (ox + W + t, D + t, H + 0.2), conc)
    for nm, lo, hi in (("Back", (ox - t, D, 0), (ox + W + t, D + t, H)), ("Front", (ox - t, -t, 0), (ox + W + t, 0, H)),
                       ("L", (ox - t, 0, 0), (ox, D, H)), ("R", (ox + W, 0, 0), (ox + W + t, D, H))):
        K.box(c, f"BR_{nm}", lo, hi, conc)
    put(c, "asm_boiler_room", "STD_asm_boiler_room__diesel_fired_boiler_skid", "BR_Boiler", (ox + 4.5, 4.2, 0.0), 0.0)
    for k in range(3):
        lookdev.add_recessed_downlight(f"BR_DL{k}", (ox + 2.0 + k * 2.5, 3.0, H), "downlight_55deg.ies", power=420.0,
                                       temp_k=4300.0, coll=c)
    glow = emit_mat("h_burner", (1.0, 0.35, 0.06), 6.0)
    K.box(c, "BR_Flame", (ox + 2.6, 3.3, 0.9), (ox + 2.75, 3.32, 1.2), glow)


def s_desk(ox=3400.0):
    c = coll("H15_Desk")
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(os.environ.get("AVITOR_WORK_DIR", "/tmp"), "avitor_alert.png")
    im = Image.new("RGB", (590, 1280), (14, 16, 20))
    d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(os.path.join(FONT_DIR, "InterDisplay-Medium.otf"), 40)
    fs = ImageFont.truetype(os.path.join(FONT_DIR, "InterDisplay-Medium.otf"), 30)
    d.text((295, 150), "09:41", fill=(235, 236, 238), font=ImageFont.truetype(os.path.join(FONT_DIR, "InterDisplay-Medium.otf"), 120), anchor="mm")
    d.rounded_rectangle((30, 330, 560, 600), 34, fill=(44, 47, 54))
    d.text((60, 370), "AVITOR", fill=(245, 245, 246), font=fb)
    d.text((60, 430), "Roof unit B is in safe mode.", fill=(220, 222, 226), font=fs)
    d.text((60, 475), "Units A and the rest are running.", fill=(220, 222, 226), font=fs)
    d.text((60, 530), "Our team has been notified.", fill=(150, 205, 255), font=fs)
    im.save(p)
    desk = MAT["marble"]
    K.box(c, "DK_Top", (ox, 0.0, 0.72), (ox + 1.8, 0.9, 0.76), MAT["teak"], 0.004)
    K.box(c, "DK_Floor", (ox - 6.0, -6.0, -0.02), (ox + 8.0, 6.0, 0.0), MAT["teak"])
    K.box(c, "DK_Wall", (ox - 6.0, 1.6, 0.0), (ox + 8.0, 1.8, 3.2), MAT["ivory"])
    body = std._principled("h_phone_body", (0.03, 0.03, 0.035), rough=0.25, coat=0.6, noise=0.0)
    std.rbox("DK_PhoneBody", (0.074, 0.154, 0.008), (ox + 0.9, 0.42, 0.764), mat=body, bev=0.006, rot=(0, 0, math.radians(12)), coll=c)
    std.image_plane("DK_Screen", p, 0.068, 0.147, (ox + 0.9, 0.42, 0.7685), rot=(0.0, 0.0, math.radians(12)))
    scr = bpy.data.objects["DK_Screen"]
    for cc in list(scr.users_collection):
        cc.objects.unlink(scr)
    c.objects.link(scr)
    for m in scr.data.materials:
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
        img = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeTexImage"), None)
        if bsdf and img:
            nt.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 3.0
    K.box(c, "DK_Log", (ox + 0.25, 0.25, 0.76), (ox + 0.6, 0.7, 0.79), MAT["accent"], 0.004)
    K.box(c, "DK_Mug", (ox + 1.4, 0.55, 0.76), (ox + 1.48, 0.63, 0.86), MAT["linen"], 0.01)
    ph(c, "potted_plant_04", "DK_Plant", (ox + 1.65, 0.75, 0.76), 0.0, 0.7)
    lookdev.add_recessed_downlight("DK_DL", (ox + 0.9, 0.5, 3.0), "downlight_36deg.ies", power=60.0, temp_k=3800.0, coll=c)


# ====================================================================================================== camera moves
def cam_path(name, keys, lens=28.0, fstop=5.6, shift_y=0.0, frames=120, level=True):
    """keys: [(t 0..1, loc, target)]. Level camera with lens shift (rule 3b); Bezier-eased keyframes."""
    cd = bpy.data.cameras.new(name)
    o = bpy.data.objects.new(name, cd)
    C.objects.link(o)
    for t, loc, tgt in keys:
        f = 1 + round(t * (frames - 1))
        o.location = loc
        lookdev.aim_camera(o, tgt, lens_mm=lens, fstop=fstop, focus_dist=(Vector(tgt) - Vector(loc)).length,
                           shift_y=shift_y, level=level)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f)
    return o


# ====================================================================================================== the shot list
# seconds; light = the stills shot whose world / sun / exposure the film shot uses (or a dict)
ROOM, LOUNGE, BATH = 600.0, 2100.0, 1500.0
SHOTS_FILM = [
    # key, secs, scenes, light, camera keys, extras
    ("S01", 8.0, [1], "exterior_morning", [(0, (20.0, -82.0, 1.7), (20.0, 0.0, 9.0)), (1, (20.0, -55.0, 3.2), (20.0, 0.0, 9.5))], dict(lens=24.0, shift_y=0.13)),
    ("S02a", 2.4, [10], "floor_cooling_beam", [(0, (LOUNGE + 5.6, 0.4, 1.5), (LOUNGE + 1.2, 4.2, 1.1)), (1, (LOUNGE + 5.2, 0.5, 1.5), (LOUNGE + 0.6, 4.0, 1.1))], dict(lens=26.0, nobeam=True)),
    ("S02b", 2.4, [3], "guest_room", [(0, (ROOM + 4.05, 0.40, 1.45), (ROOM + 1.2, 5.0, 1.5)), (1, (ROOM + 3.7, 0.45, 1.45), (ROOM + 0.7, 5.2, 1.5))], dict(lens=24.0, shift_y=0.06)),
    ("S03a", 2.2, [7], "winter_bath", [(0, (BATH + 1.5, 1.9, 1.35), (BATH + 3.05, 4.4, 0.85)), (1, (BATH + 1.8, 2.3, 1.28), (BATH + 3.05, 4.4, 0.85))], dict(lens=30.0, shift_y=-0.30, nobeam=True)),
    ("S03c", 2.4, [6], "hotel_laundry", [(0, (1200.0 + 8.4, 0.5, 1.55), (1200.0 + 2.6, 6.5, 1.2)), (1, (1200.0 + 7.6, 0.6, 1.5), (1200.0 + 2.0, 6.5, 1.2))], dict(lens=24.0, shift_y=0.04)),
    ("S04", 4.8, [10], "floor_heating_beam", [(0, (LOUNGE + 5.7, 0.25, 2.2), (LOUNGE + 1.0, 4.7, 2.2)), (1, (LOUNGE + 5.5, 0.4, 2.0), (LOUNGE + 1.4, 4.7, 2.0))], dict(lens=24.0, shift_y=-0.26, beam=("FH", 0.3, 4.4, "hot"))),
    ("S05", 7.6, [9], "same_space", [(0, (1800.0 + 2.0, -9.0, 0.9), (1800.0 + 4.0, 1.0, 1.2)), (1, (1800.0 + 2.0, -8.0, 3.4), (1800.0 + 4.0, 1.0, 1.0))], dict(lens=26.0)),
    ("S06", 5.0, [14], dict(ws=0.0, wr=0.0, exposure=1.8, sun=None), [(0, (3100.0 + 8.2, 0.6, 1.7), (3100.0 + 4.5, 4.2, 1.2)), (1, (3100.0 + 7.4, 1.0, 1.5), (3100.0 + 4.0, 4.2, 1.1))], dict(lens=24.0, mode="interior")),
    ("S07", 7.8, [4], "hotel_section", [(0, (900.0 + 6.5, -16.0, 5.5), (900.0 + 6.5, 3.0, 5.0)), (1, (900.0 + 6.5, -11.0, 4.6), (900.0 + 6.5, 3.0, 4.4))], dict(lens=32.0, copper=True)),
    ("S08", 11.0, [12], dict(ws=0.0, wr=0.0, exposure=0.2, sun=None, mode="stage"), [(0, (2400.0 - 1.2, -6.2, 1.1), (2400.0, 0.0, 0.75)), (1, (2400.0 - 0.6, -4.0, 0.95), (2400.0, 0.0, 0.75))], dict(lens=40.0, stage_rise=True, fan="0.3*((min(max(frame-150,0),180)**2)/360 + max(frame-330,0))")),
    ("S09", 17.4, [13], "court_day", [(0, (2700.0 + 3.6, -13.0, 2.6), (2700.0 + 3.6, 2.8, 1.6)), (1, (2700.0 + 3.0, -4.4, 1.55), (2700.0 + 3.4, 2.8, 1.35))], dict(lens=26.0, fan="0.3*frame")),
    ("S10", 13.4, [4], "hotel_section", [(0, (900.0 + 6.5, -18.0, 5.2), (900.0 + 6.5, 3.0, 5.0)), (1, (900.0 + 4.0, -9.0, 4.4), (900.0 + 4.0, 3.0, 4.2))], dict(lens=30.0)),
    ("S11", 4.2, [3], "guest_room", [(0, (ROOM + 3.7, 0.6, 1.45), (ROOM + 2.6, 3.4, 1.45)), (1, (ROOM + 3.5, 0.9, 1.4), (ROOM + 2.4, 3.4, 1.4))], dict(lens=28.0, shift_y=0.30)),
    ("S12", 5.0, [6], "hotel_laundry", [(0, (1200.0 + 1.0, 2.6, 1.5), (1200.0 + 4.0, 6.5, 1.0)), (1, (1200.0 + 2.2, 2.9, 1.45), (1200.0 + 5.2, 6.5, 1.0))], dict(lens=26.0)),
    ("S13a", 9.6, [13], "court_day", [(0, (2700.0 + 1.9, -2.9, 1.65), (2700.0 + 2.2, 2.8, 1.25)), (1, (2700.0 + 2.5, -2.2, 1.5), (2700.0 + 2.3, 2.8, 1.2))], dict(lens=26.0, fan="0.3*frame")),
    ("S13b", 9.8, [13], "court_day", [(0, (2700.0 + 6.8, -1.2, 1.5), (2700.0 + 5.4, 3.6, 1.1)), (1, (2700.0 + 6.4, -0.6, 1.3), (2700.0 + 5.0, 3.8, 1.0))], dict(lens=26.0, fan="0.3*frame")),
    ("S14a", 5.4, [7], "winter_bath", [(0, (BATH + 4.0, 0.2, 1.9), (BATH + 1.4, 4.6, 1.6)), (1, (BATH + 3.8, 0.35, 1.8), (BATH + 1.6, 4.6, 1.5))], dict(lens=24.0, shift_y=-0.24, beam=("WB", 0.2, 3.0, "hot"))),
    ("S14b", 4.8, [10], "floor_cooling_beam", [(0, (LOUNGE + 5.7, 0.25, 2.2), (LOUNGE + 1.0, 4.7, 2.2)), (1, (LOUNGE + 5.6, 0.45, 2.1), (LOUNGE + 1.6, 4.7, 2.1))], dict(lens=24.0, shift_y=-0.26, beam=("FH", 4.4, 0.3, "cold"))),
    ("S15", 7.8, [13], "court_dusk", [(0, (2700.0 + 5.8, -4.0, 2.8), (2700.0 + 3.6, 3.0, 1.0)), (1, (2700.0 + 4.4, -4.6, 2.2), (2700.0 + 3.0, 3.0, 1.0))], dict(lens=26.0, fan="0.3*frame")),
    ("S16", 15.0, [9], "same_space", [(0, (1800.0 + 10.5, -9.5, 1.6), (1800.0 + 10.5, 1.0, 1.4)), (1, (1800.0 + 10.5, -11.5, 2.0), (1800.0 + 10.5, 1.0, 1.4))], dict(lens=24.0, fan="0.3*frame")),
    ("S17", 5.4, [1], "exterior_morning", [(0, (4.0, -48.0, 1.6), (20.0, 0.0, 14.0)), (1, (9.0, -46.0, 1.6), (20.0, 0.0, 14.0))], dict(lens=24.0, shift_y=0.18)),
    ("S18", 12.0, [4], "hotel_section", [(0, (900.0 + 6.5, -17.5, 5.2), (900.0 + 6.5, 3.0, 5.0)), (1, (900.0 + 6.5, -16.5, 5.2), (900.0 + 6.5, 3.0, 5.0))], dict(lens=30.0, grey=True)),
    ("S19a", 5.0, [13], "court_day", [(0, (2700.0 + 6.6, -1.8, 1.4), (2700.0 + 5.6, 2.0, 1.0)), (1, (2700.0 + 6.2, -1.4, 1.35), (2700.0 + 5.6, 2.0, 1.0))], dict(lens=32.0, fan="0.3*frame", safe=True)),
    ("S19b", 4.6, [15], dict(ws=0.25, wr=0.0, exposure=0.6, sun=None, mode="interior"), [(0, (3400.0 + 0.9, 0.05, 1.12), (3400.0 + 0.9, 0.42, 0.765)), (1, (3400.0 + 0.9, 0.17, 1.0), (3400.0 + 0.9, 0.42, 0.765))], dict(lens=40.0, level=False)),
    ("S20", 5.2, [12], dict(ws=0.0, wr=0.0, exposure=0.2, sun=None, mode="stage"), [(0, (2406.0 - 1.8, -5.2, 0.85), (2406.0, 0.0, 0.62)), (1, (2406.0 - 1.3, -4.4, 0.8), (2406.0, 0.0, 0.62))], dict(lens=35.0)),
    ("S21", 14.0, [13], "court_day", [(0, (2700.0 + 3.6, -4.0, 1.6), (2700.0 + 3.6, 3.0, 1.4)), (1, (2700.0 + 3.6, -17.0, 8.0), (2700.0 + 3.6, 3.0, 0.8))], dict(lens=26.0, fan="0.3*frame", level=False)),
    ("S22", 6.0, [1], "exterior_dusk", [(0, (20.0, -60.0, 1.7), (20.0, 0.0, 9.0)), (1, (20.0, -64.0, 1.7), (20.0, 0.0, 9.0))], dict(lens=24.0, shift_y=0.13)),
]
EXTRA_LIGHT = {
    "court_day": dict(ws=0.75, wr=160.0, exposure=-1.0, sun=dict(elev=34.0, az=50.0, energy=4.4, temp=5800.0), mode="exterior"),
    "court_dusk": dict(ws=0.32, wr=160.0, exposure=0.2, sun=dict(elev=4.0, az=250.0, energy=1.6, temp=3600.0), mode="exterior"),
    "exterior_dusk": dict(ws=0.30, wr=205.0, exposure=0.5, sun=dict(elev=3.0, az=-100.0, energy=1.0, temp=3400.0), mode="exterior"),
}
SET_SHOTS = [   # rendered straight from the standard set .blend (furnished rooms), camera nudged forward over the shot
    ("S02c", 2.2, "set_gym", "Cam_Hero_Gym_Floor", 0.9, -0.3),
    ("S03b", 2.2, "set_commercial_kitchen", "Cam_PotWash_ColdStorage", 0.7, -2.2),
]


def frames_of(secs):
    return int(round(secs * FPS))


def build(scenes):
    B = {1: s_exterior, 3: s_room, 4: s_section, 6: s_laundry, 7: s_winter, 9: s_compare, 10: s_floor,
         12: s_stage, 13: s_court2, 14: s_boiler, 15: s_desk}
    for k in scenes:
        B[k]()
        if k == 1:
            c1 = bpy.data.collections["H1_Exterior"]
            flags(c1, 0.0)
            K.box(c1, "Ext_Plaza", (-160.0, -160.0, -0.20), (200.0, -42.0, 0.08), MAT["pavers"])
        if k == 10:     # a floor-standing tower in the lounge (one more indoor-unit type, never named)
            c = bpy.data.collections["H10_Floor"]
            put(c, "floor_standing_indoor", "STD_floor_standing_indoor", "FH_Tower", (LOUNGE + 0.3, 4.05, 0.0), 90.0)
            put(c, "cassette_1way", "STD_cassette_1way", "FH_OneWay", (LOUNGE + 3.9, 5.0 - 0.75, 3.2), 0.0)
        if k == 6:      # a hi-wall unit above the laundry door
            c = bpy.data.collections["H6_Laundry"]
            put(c, "wall_split_indoor", "STD_wall_split_indoor", "LD_HiWall", (1200.0 + 0.12, 3.6, 2.55), -90.0)


def world_setup():
    global bg, mp, sun_d, sbb, sun_o
    w = bpy.data.worlds.new("H_World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    Nn, Lk = nt.nodes, nt.links
    Nn.clear()
    out = Nn.new("ShaderNodeOutputWorld")
    tc = Nn.new("ShaderNodeTexCoord")
    mp = Nn.new("ShaderNodeMapping")
    env = Nn.new("ShaderNodeTexEnvironment")
    env.image = std.load_img(os.path.join(PH, "hdri", f"{HDRI['morning']}_2k.hdr"), "Linear Rec.709")
    bg = Nn.new("ShaderNodeBackground")
    Lk.new(tc.outputs["Generated"], mp.inputs["Vector"])
    Lk.new(mp.outputs["Vector"], env.inputs["Vector"])
    Lk.new(env.outputs["Color"], bg.inputs["Color"])
    Lk.new(bg.outputs["Background"], out.inputs["Surface"])
    sun_d = bpy.data.lights.new("H_Sun", "SUN")
    sun_d.angle = math.radians(0.53)
    sun_d.use_nodes = True
    sbb = sun_d.node_tree.nodes.new("ShaderNodeBlackbody")
    sun_d.node_tree.links.new(sbb.outputs["Color"], sun_d.node_tree.nodes["Emission"].inputs["Color"])
    sun_o = bpy.data.objects.new("H_Sun", sun_d)
    C.objects.link(sun_o)


def apply_light(light):
    if isinstance(light, str):
        s = EXTRA_LIGHT.get(light) or next(x for x in SHOTS if x and x["name"] == light)
    else:
        s = light
    bg.inputs["Strength"].default_value = s["ws"]
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(s["wr"]))
    su = s.get("sun") or dict(elev=30.0, az=0.0, energy=0.0, temp=5000.0)
    sun_d.energy = su["energy"]
    sbb.inputs["Temperature"].default_value = su["temp"]
    el, az = math.radians(su["elev"]), math.radians(su["az"])
    src = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun_o.rotation_euler = (-src).to_track_quat("-Z", "Y").to_euler()
    sc.view_settings.exposure = s["exposure"]
    if s.get("pre"):
        s["pre"]()
    return s.get("mode", "interior")


def setup_shot(key):
    row = next(r for r in SHOTS_FILM if r[0] == key)
    _, secs, scenes, light, keys, ex = row
    n = frames_of(secs)
    build(scenes)
    world_setup()
    mode = apply_light(light)
    o = cam_path(f"Cam_{key}", keys, lens=ex.get("lens", 28.0), shift_y=ex.get("shift_y", 0.0), frames=n, level=ex.get("level", True))
    sc.camera = o
    sc.frame_start, sc.frame_end = 1, n
    if "fan" in ex:
        print("fans:", spin_fans(ex["fan"]))
    if "beam" in ex:
        P, x0, x1, kind = ex["beam"]
        B = BEAMS[P]
        ox = LOUNGE if P == "FH" else BATH
        (band_f, band_s), beam, loop, mats, bw = B["band"], B["beam"], B["loop"], B["mats"], B["band_w"]
        loop.data.materials[0] = mats[kind]
        for f, xs in ((1, ox + x0), (n, ox + x1)):
            for (gt, lt) in (band_f, band_s):
                gt.inputs[1].default_value = xs
                lt.inputs[1].default_value = xs + bw
                gt.inputs[1].keyframe_insert("default_value", frame=f)
                lt.inputs[1].keyframe_insert("default_value", frame=f)
            for nm, dx in (("A", -0.006), ("B", bw - 0.006), ("S", bw - 0.002)):
                beam[nm].location.x = xs + dx
                beam[nm].keyframe_insert("location", index=0, frame=f)
    if ex.get("nobeam"):
        for P, B in BEAMS.items():
            for nm in ("A", "B", "S"):
                B["beam"][nm].hide_render = True
            for (gt, lt) in B["band"]:
                gt.inputs[1].default_value = 1e6
                lt.inputs[1].default_value = 1e6 + 1
    if ex.get("copper"):
        cu = std.metal_mat("h_copper", "#B87333", rough=0.32, metallic=1.0, bump_str=0.01)
        for ob in bpy.data.objects:
            if ob.name.startswith("SX_") and ob.type == "MESH":
                for sl in ob.material_slots:
                    if sl.material and sl.material.name.startswith(("h_jacket_cold", "h_jacket_hot")):
                        sl.material = cu
    if ex.get("stage_rise"):                         # one light rises on the machine
        for L in STAGE_LIGHTS:
            e = L.data.energy
            L.data.energy = 0.0
            L.data.keyframe_insert("energy", frame=1)
            L.data.energy = e
            L.data.keyframe_insert("energy", frame=150)
    if ex.get("safe"):
        m = bpy.data.materials["h_amber"]
        bs = next(nn for nn in m.node_tree.nodes if nn.bl_idname == "ShaderNodeBsdfPrincipled")
        inp = bs.inputs["Emission Strength"]
        inp.default_value = 0.0
        inp.keyframe_insert("default_value", frame=40)
        inp.default_value = 25.0
        inp.keyframe_insert("default_value", frame=70)
    return n, mode, ex


def lean(s):
    """Film light paths: fewer bounces and a looser adaptive threshold than the stills (60 fps hides grain that a still
    shows); OIDN with albedo + normal keeps edges. Measured on the 720p test before the full run."""
    c = s.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 6, 3, 3
    c.transmission_bounces, c.transparent_max_bounces = 6, 8
    c.adaptive_threshold, c.adaptive_min_samples = 0.03, 8
    if hasattr(c, "caustics_reflective"):
        c.caustics_reflective = False


def render(key, f0, f1, out, res, spp):
    n, mode, ex = setup_shot(key)
    backend = lookdev.setup_cycles(sc, res=(res, res * 9 // 16), samples=spp, adaptive=0.02, volume_bounces=0,
                                   diffuse_bounces=4, exposure=sc.view_settings.exposure)
    sc.render.use_persistent_data = True
    sc.render.fps = FPS
    lean(sc)
    lookdev.setup_compositor(sc)
    os.makedirs(out, exist_ok=True)
    errs = mep.check(verbose=False)
    print(f"{key}: frames {n}, device {backend}, mep problems {len(errs)}", errs[:4], flush=True)
    frames = PICK(n) if PICK else range(max(1, f0), min(n, f1) + 1)
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f"{key}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    if ex.get("grey"):           # the grey room's screen box, for the cut (static camera)
        from bpy_extras.object_utils import world_to_camera_view
        sc.frame_set(1)
        room = [o for o in bpy.data.objects if o.name.startswith("SX_F1_R1_")]
        pts = [o.matrix_world @ Vector(v) for o in room if o.type == "MESH" for v in o.bound_box]
        pts += [Vector((900.0 + 4.2, 0.0, 3.6)), Vector((900.0 + 8.4, 0.0, 6.4))]
        uv = [world_to_camera_view(sc, sc.camera, p) for p in pts]
        box = [max(0.0, min(p.x for p in uv)), max(0.0, min(p.y for p in uv)), min(1.0, max(p.x for p in uv)),
               min(1.0, max(p.y for p in uv))]
        json.dump({"box_uv": box}, open(os.path.join(out, f"{key}_greybox.json"), "w"))


def render_set(key, f0, f1, out, res, spp):
    row = next(r for r in SET_SHOTS if r[0] == key)
    _, secs, blend, camname, push, expo = row
    n = frames_of(secs)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(REPO, "assets", "standard", blend, blend + ".blend"))
    s = bpy.context.scene
    for o in list(bpy.data.objects):            # old AVITOR builds never appear (rule 7b)
        if "avitor" in o.name.lower() and "cam" not in o.name.lower():
            bpy.data.objects.remove(o, do_unlink=True)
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
    import lookdev as LD
    LD.setup_cycles(s, res=(res, res * 9 // 16), samples=spp, adaptive=0.02, volume_bounces=0, diffuse_bounces=4,
                    exposure=expo)
    s.view_settings.exposure = expo
    s.render.use_persistent_data = True
    lean(s)
    os.makedirs(out, exist_ok=True)
    for f in range(max(1, f0), min(n, f1) + 1):
        s.frame_set(f)
        s.render.filepath = os.path.join(out, f"{key}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)


def plan():
    rows = [(r[0], frames_of(r[1]), "scene", r[2]) for r in SHOTS_FILM] + [(r[0], frames_of(r[1]), "set", r[2]) for r in SET_SHOTS]
    return rows


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]

    def arg(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    FPS = int(arg("--fps", 60))
    if "--list" in a:
        rows = plan()
        for r in rows:
            print(r)
        print("TOTAL frames", sum(r[1] for r in rows), "secs", round(sum(r[1] for r in rows) / FPS, 1))
        sys.exit(0)
    if "--pick" in a:                      # quick checks: first, middle and last frame only
        PICK = lambda n: [1, n // 2, n]
    key = arg("--shot")
    fr = arg("--frames", "1-99999").split("-")
    out, res, spp = arg("--out"), int(arg("--res", 1920)), int(arg("--spp", 32))
    if any(r[0] == key for r in SET_SHOTS):
        render_set(key, int(fr[0]), int(fr[1]), out, res, spp)
    else:
        render(key, int(fr[0]), int(fr[1]), out, res, spp)
