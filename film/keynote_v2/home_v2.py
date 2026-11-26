"""Keynote v2 hero home: a contemporary Indian villa (about 2,600 sq ft, two floors) assembled only from the
architecture kit (assets/standard/arch_kit/archkit.py) and library assets. The AVITOR yard on its east side: one v4
AVITOR 5 TR + one 500 L tank, pipework routed through film/lib/mep.py (its check must pass).

Front faces -Y. Ground floor: plinth top +0.45, slab +3.55..3.85. First floor to +6.95, roof slab to +7.25.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for p in ("assets/standard/_lib", "assets/standard/arch_kit", "assets/standard/pipe_kit", "film/lib"):
    sys.path.insert(0, os.path.join(REPO, p))
import archkit as kit  # noqa: E402  (not "kit": film/lib has one)
import mep    # noqa: E402
import std    # noqa: E402
import style  # noqa: E402

A = os.path.join(REPO, "assets", "standard")
FFL0, SOFF1, FFL1, SOFF2, ROOF = 0.45, 3.55, 3.85, 6.95, 7.25
X0, X1, T = -7.0, 7.0, 0.23
ISSUES = []


def coll(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c


def load(asset, root):
    c = bpy.data.collections.get("L_" + root)
    if c: return c
    return std.load_variant(f"{A}/{asset}/{asset}.blend", root, "L_" + root)


def place(lib, name, loc, rz=0.0, c=None):
    return std.place(lib, name, loc, rot_z=rz, parent_coll=c)


def chain(o):
    M = o.matrix_basis.copy()
    while o.parent is not None:
        M = o.parent.matrix_basis @ o.matrix_parent_inverse @ M; o = o.parent
    return M


def port_world(inst, prefix):
    lib = inst.instance_collection
    for o in lib.objects:
        if o.name.startswith(prefix):
            return (inst.matrix_world @ Matrix.Translation(-lib.instance_offset) @ chain(o)).translation.copy()
    raise KeyError(prefix)


def area(c, name, loc, rot, size, power, rgb, sy=None, spread=120):
    L = bpy.data.lights.new(name, "AREA"); L.shape = "RECTANGLE"; L.size = size; L.size_y = sy or size
    L.energy = power; L.color = rgb; L.spread = math.radians(spread)
    o = bpy.data.objects.new(name, L); o.location = loc; o.rotation_euler = rot; c.objects.link(o); o.visible_camera = False
    return o


WARM = (1.0, 0.74, 0.50)


def build(night=False, interiors=True):
    M = kit.mats(); H = coll("Home"); IN = coll("Interiors"); Y = coll("Yard"); bm = kit.brick_module(H)
    bm.hide_render = True; bm.hide_viewport = True
    k = kit
    # ---- ground floor, front (y = 0)
    k.plinth(H, "Plinth_F", X0, X1, 0.0)
    k.box(H, "Plinth_Core", (X0, 0.0, 0.0), (X1, 10.0, FFL0), M["concrete"])
    k.brick_wall(H, "Brick_Feature", X0, X0 + 3.6, FFL0 + 0.04, SOFF1, -0.002, module=bm)      # 5 x 9 modules
    k.box(H, "Brick_Backing", (X0, 0.11, FFL0), (X0 + 3.6, T, SOFF1), M["plaster_int"])
    k.box(H, "Living_Lintel", (-3.4, 0.0, 3.25), (3.4, T, SOFF1), M["plaster"], 0.004)
    k.slider(H, "Living_Slider", -3.4, 3.4, FFL0, 3.25, 0.0, panels=4)
    k.wall(H, "GF_Right", 3.4, X1, FFL0, SOFF1, 0.0, T, M["plaster"], [(4.2, 5.4, FFL0, 3.0), (6.0, 6.6, 0.95, 3.0)])
    k.pivot_door(H, "Main_Door", 4.2, 5.4, FFL0, 3.0, 0.0)
    k.window(H, "GF_Tall", 6.0, 6.6, 0.95, 3.0, 0.0, panes=1)
    # ---- the first-floor slab: a deep canopy over the deck and the entrance, warm downlights in its soffit
    k.slab_edge(H, "Slab1", X0 - 0.2, X1 + 0.2, -1.6, 10.0, FFL1, 0.30, M["concrete"],
                lights=[-5.8, -3.6, -1.2, 1.2, 3.6, 4.8, 6.0])
    # ---- first floor
    fy = -1.5                                                              # the cantilevered bedroom box
    k.wall(H, "FF_Box", -4.6, 2.6, FFL1, SOFF2, fy, T, M["plaster"], [(-4.0, 2.0, 4.55, 6.55)])
    k.window(H, "FF_Ribbon", -4.0, 2.0, 4.55, 6.55, fy, panes=5)
    k.fins(H, "FF_Fins", -4.0, -1.6, fy, 4.4, 6.7)
    for x in (-4.6, 2.6 - T): k.box(H, f"FF_Box_Side{x:.0f}", (x, fy, FFL1), (x + T, 0.0, SOFF2), M["plaster"], 0.004)
    k.wall(H, "FF_Right", 2.6, X1, FFL1, SOFF2, 0.4, T, M["plaster_warm"], [(3.2, 6.4, FFL1, 6.55)])
    k.slider(H, "FF_Slider", 3.2, 6.4, FFL1, 6.55, 0.4, panels=3)
    k.balustrade(H, "FF_Balcony", 2.6 + T, X1, -1.45, FFL1)
    k.wall(H, "FF_Left", X0, -4.6, FFL1, SOFF2, 0.0, T, M["plaster_warm"], [(-6.2, -5.2, 4.6, 5.8)])
    k.window(H, "FF_Small", -6.2, -5.2, 4.6, 5.8, 0.0, panes=1)
    # ---- roof, parapet, coping, sides, back
    k.box(H, "Roof", (X0 - 0.2, -1.6, SOFF2), (X1 + 0.2, 10.0, ROOF), M["concrete"], 0.006)
    for nm, lo, hi in (("Par_F", (X0 - 0.2, -1.6, ROOF), (X1 + 0.2, -1.45, ROOF + 0.9)),
                       ("Par_L", (X0 - 0.2, -1.6, ROOF), (X0 - 0.05, 10.0, ROOF + 0.9)),
                       ("Par_R", (X1 + 0.05, -1.6, ROOF), (X1 + 0.2, 10.0, ROOF + 0.9))):
        k.box(H, nm, lo, hi, M["plaster"], 0.004)
    k.coping(H, "Cope_F", X0 - 0.2, X1 + 0.2, -1.6, -1.45, ROOF + 0.9)
    k.coping(H, "Cope_L", -1.6, 10.0, X0 - 0.2, X0 - 0.05, ROOF + 0.9, axis="y")
    k.coping(H, "Cope_R", -1.6, 10.0, X1 + 0.05, X1 + 0.2, ROOF + 0.9, axis="y")
    for x in (X0, X1 - T):
        k.box(H, f"Side_{x:.0f}", (x, 0.0, FFL0), (x + T, 10.0, SOFF1), M["plaster"], 0.004)
        k.box(H, f"Side1_{x:.0f}", (x, 0.0, FFL1), (x + T, 10.0, SOFF2), M["plaster"], 0.004)
    k.plinth(H, "Plinth_E", 0.0, 10.0, X1, axis="y")
    k.downpipe(H, "Downpipe_W", X0 + 0.25, 0.0, ROOF + 0.85)
    # ---- the deck, steps and the entrance landing (travertine)
    k.box(H, "Deck", (X0, -1.6, 0.0), (3.4, 0.0, FFL0), M["stone"], 0.004)
    k.box(H, "Landing", (3.6, -1.6, 0.0), (6.0, 0.0, FFL0), M["stone"], 0.004)
    for i, (y0, z) in enumerate(((-2.0, 0.30), (-2.4, 0.15))):
        k.box(H, f"Step{i}", (3.8, y0, 0.0), (5.8, y0 + 0.4, z), M["stone"], 0.004)
    if interiors: furnish(IN, night)
    yard(Y)
    return H, IN, Y


def furnish(IN, night):
    M = kit.mats()
    k = kit; k.box(IN, "Living_Floor", (-3.4, T, FFL0 - 0.01), (3.4, 6.5, FFL0), M["stone"])
    k.box(IN, "Living_Back", (-3.4, 6.3, FFL0), (3.4, 6.5, 3.25), M["plaster_int"])
    k.box(IN, "Living_Ceiling", (-3.4, T, 3.15), (3.4, 6.5, 3.2), M["plaster_int"])
    k.box(IN, "Living_WallL", (-3.6, T, FFL0), (-3.4, 6.5, 3.25), M["plaster_int"])
    k.box(IN, "Living_Panel", (-1.4, 6.25, FFL0 + 0.3), (1.4, 6.3, 3.0), M["timber"], 0.003)
    k.box(IN, "Living_WallR", (3.4, T, FFL0), (3.6, 6.5, 3.25), M["plaster_int"])
    for nm, lo, hi in (("Gap_L", (-3.4, T, 3.13), (-3.37, 6.5, 3.15)), ("Gap_B", (-3.4, 6.27, 3.13), (3.4, 6.3, 3.15))):
        k.box(IN, nm, lo, hi, kit._plain("shadow_gap", (0.02, 0.02, 0.02), 0.9))          # 25 mm ceiling shadow gap (5c)
    k.box(IN, "Living_Skirting", (-3.4, 6.2, FFL0), (3.4, 6.3, FFL0 + 0.1), M["plaster_int"], 0.002)
    k.box(IN, "Living_Rug", (-3.0, 2.2, FFL0), (0.2, 5.4, FFL0 + 0.012), kit._plain("rug", (0.36, 0.30, 0.25), 0.95, noise=0.1))
    cas = load("cassette_4way", "STD_cassette_4way")
    for i, (x, y) in enumerate(((-1.4, 3.6), (1.9, 2.6))): place(cas, f"Cassette_L{i}", (x, y, 3.15), 0.0, IN)
    try:
        place(load("sofa_set", "STD_sofa_set__contemporary_l_sectional"), "Sofa", (-1.4, 4.6, FFL0), 0.0, IN)
        place(load("pack_wall_decor", "STD_pack_wall_decor__premium_busy"), "Decor", (-3.38, 3.8, FFL0), -math.pi / 2, IN)
        place(load("dining_set", "STD_dining_set__calacatta_marble_oval"), "Dining", (2.0, 3.6, FFL0), 0.0, IN)
        place(load("designer_lighting", "STD_designer_lighting_warm_indian_lived_in"), "Lamps", (-2.6, 4.4, FFL0), 0.0, IN)
        place(load("tree_pack", "STD_tree_pack__potted_ficus_monstera_set"), "Pots_In", (-3.0, 1.0, FFL0), 0.0, IN)
    except Exception as e: ISSUES.append(f"furniture: {e}")
    s = 1.0 if not night else 1.6
    for i, x in enumerate((-2.0, 1.8)):
        area(IN, f"Living_Down{i}", (x, 3.2, 3.1), (0, 0, 0), 1.2, 260 * s, WARM)
    area(IN, "Living_Cove", (0, 6.0, 3.05), (math.radians(30), 0, 0), 6.0, 90 * s, WARM, sy=0.2)
    # first floor: the bedroom behind the ribbon window, the lounge behind the balcony doors
    k.box(IN, "Bed_Floor", (-4.4, -1.3, FFL1), (2.4, 3.0, FFL1 + 0.012), M["timber"])
    k.box(IN, "Bed_Back", (-4.4, 2.8, FFL1), (2.4, 3.0, SOFF2), M["plaster_int"])
    k.box(IN, "Bed_Ceiling", (-4.4, -1.3, 6.6), (2.4, 3.0, 6.65), M["plaster_int"])
    k.box(IN, "Bed_WallL", (-4.4, -1.3, FFL1), (-4.2, 3.0, SOFF2), M["plaster_int"])
    k.box(IN, "Bed_WallR", (2.2, -1.3, FFL1), (2.4, 3.0, SOFF2), M["plaster_int"])
    try:
        place(load("luxury_bed_wall", "STD_luxury_bed_wall_premium_busy"), "BedWall", (-1.1, 2.78, FFL1), 0.0, IN)
        place(load("bed_set", "STD_bed_set__luxury_fluted_headboard"), "Bed", (-1.1, 1.6, FFL1), math.pi / 2, IN)   # head to the back wall
        place(load("curtains_and_blinds", "STD_curtains_and_blinds__premium_busy"), "Curtains", (-3.4, -1.15, FFL1), 0.0, IN)
    except Exception as e: ISSUES.append(f"bed: {e}")
    place(load("cassette_4way", "STD_cassette_4way"), "Cassette_B", (-1.1, -0.2, 6.6), 0.0, IN)
    area(IN, "Bed_Light", (-1.0, 0.8, 6.5), (0, 0, 0), 2.5, 380 * s, WARM, sy=1.6)
    area(IN, "Bed_Wash", (-1.1, 2.5, 6.5), (math.radians(20), 0, 0), 3.0, 160 * s, WARM, sy=0.3)
    k.box(IN, "Lounge_Back", (2.8, 3.5, FFL1), (7.0, 3.7, SOFF2), M["plaster_int"])
    k.box(IN, "Lounge_Floor", (2.8, 0.6, FFL1 - 0.01), (7.0, 3.7, FFL1), M["timber"])
    area(IN, "Lounge_Light", (4.8, 2.0, 6.5), (0, 0, 0), 2.0, 120 * s, WARM)


def bed_variant():
    lib = f"{A}/bed_set/bed_set.blend"
    with bpy.data.libraries.load(lib, link=False) as (src, dst):
        names = [n for n in src.objects if n.startswith("STD_bed_set__")]
    return names[0].split("__", 1)[1] if names else "x"


CX0, CX1, CY0, CY1, CH = X1, X1 + 3.4, 0.2, 4.4, 2.4       # the AVITOR court: 3.4 x 4.2 m, 2.4 m walls, open to the sky


def court(Y):
    """the AVITOR's own court beside the house (Dev, 26 Nov): walls on two sides, a timber louvre screen and a louvred
    gate on the garden side (the fan blows through it, 1.2 m clear), paved floor with a drain channel, a wall light"""
    M = kit.mats()
    kit.box(Y, "Court_Floor", (CX0, CY0, 0.0), (CX1, CY1, 0.03), M["stone"], 0.004)
    kit.box(Y, "Court_Drain", (CX0 + 0.3, CY0 + 0.35, 0.028), (CX1 - 0.3, CY0 + 0.45, 0.032), M["steel"])
    kit.box(Y, "Court_WallN", (CX0, CY1, 0.0), (CX1 + 0.2, CY1 + 0.2, CH), M["plaster"], 0.004)
    kit.box(Y, "Court_WallE", (CX1, CY0, 0.0), (CX1 + 0.2, CY1, CH), M["plaster"], 0.004)
    kit.coping(Y, "Court_CapN", CX0, CX1 + 0.2, CY1, CY1 + 0.2, CH)
    kit.coping(Y, "Court_CapE", CY0, CY1, CX1, CX1 + 0.2, CH, axis="y")
    kit.fins(Y, "Court_Screen", CX0 + 0.05, CX0 + 1.35, CY0, 0.0, CH, pitch=0.11)
    kit.fins(Y, "Court_Screen2", CX0 + 2.55, CX1, CY0, 0.0, CH, pitch=0.11)
    kit.box(Y, "Court_Head", (CX0, CY0 - 0.14, CH - 0.12), (CX1, CY0 + 0.02, CH), M["alu"], 0.003)
    gate = bpy.data.collections.new("Court_Gate"); Y.children.link(gate)                     # louvred gate, open 70 degrees
    kit.fins(gate, "Gate", -1.15, 0.0, 0.0, 0.05, CH - 0.15, pitch=0.11)        # hinged on the right, swung open outwards
    piv = bpy.data.objects.new("Gate_Pivot", None); Y.objects.link(piv); piv.location = (CX0 + 2.52, CY0, 0.0)
    for o in gate.objects: o.parent = piv
    piv.rotation_euler = (0, 0, math.radians(105))
    L = bpy.data.lights.new("Court_Light", "AREA"); L.shape = "DISK"; L.size = 0.18; L.energy = 70; L.color = WARM
    L.spread = math.radians(110); lo = bpy.data.objects.new("Court_Light", L); Y.objects.link(lo)
    lo.location = (CX0 + 0.08, 1.0, 2.2); lo.rotation_euler = (0, math.radians(90), 0)
    kit.box(Y, "Court_Lamp", (CX0, 0.88, 2.12), (CX0 + 0.06, 1.12, 2.3), M["alu"], 0.004)


def yard(Y):
    """east yard: one AVITOR 5 TR and one 500 L tank on a pad; four pipes in one bundle into one wall entry"""
    M = kit.mats(); pipe_tex = None
    court(Y)
    kit.box(Y, "Yard_Pad", (X1 + 0.3, 1.0, 0.0), (X1 + 2.0, 3.9, 0.12), M["stone"], 0.006)
    av = place(load("avitor", "STD_avitor__5tr_closed"), "AVITOR_5TR", (X1 + 1.05, 1.6, 0.12), 0.0, Y)
    tk = place(load("hw_tank", "STD_hw_tank__L500_PLANT"), "Tank_500L", (X1 + 1.25, 3.3, 0.12), math.radians(225), Y)
    bpy.context.view_layer.update()
    mep.reset(); mep.BEND.update(style.MEP_BEND); mep.FLOOR_Z = 0.02; mep.SLAB_Z = SOFF1
    mep.WALLS.append((Vector((X1 - T, 0.0, 0.0)), Vector((X1, 10.0, SOFF1))))
    P = {q: port_world(av, f"PORT_{q}_1") for q in ("chw_supply", "chw_return", "hw_supply", "hw_return")}
    Tp = {q: port_world(tk, f"PORT_{q}_1") for q in ("heat_in", "heat_out", "hw_supply", "hw_return")}
    for q, p in P.items(): mep.port(f"AV_{q}", p, (-1, 0, 0))
    mep.port("TK_heat_in", Tp["heat_in"], (0, -1, 0)); mep.port("TK_heat_out", Tp["heat_out"], (0, -1, 0))
    mep.port("TK_hw_supply", Tp["hw_supply"], (0, 0, 1)); mep.port("TK_hw_return", Tp["hw_return"], (-1, 0, 0))
    XW = X1 + 0.12; ZE = 3.25                                   # risers 120 mm off the wall; entry above the ceiling
    LANE = {"chw_return": 2.80, "chw_supply": 2.95, "dhw_supply": 3.10, "dhw_return": 3.25}
    for q, y in LANE.items(): mep.port(f"IN_{q}", (X1 - 0.12, y, ZE), (1, 0, 0), kind="wall")
    cold = {f: style.jacket_material("cold", f) for f in "SR"}; hot = {f: style.jacket_material("hot", f) for f in "SR"}
    Rc, Rh = style.R["cold"], style.R["hot"]
    s, r = P["chw_supply"], P["chw_return"]
    # CHW: both rise straight up beside the machine, then run level under the canopy into the one entry (never crossing)
    mep.run(Y, "CHW_R", "cold", "R", [r, (XW, r.y, r.z), (XW, r.y, ZE), (XW, LANE["chw_return"], ZE),
                                      (X1 - 0.12, LANE["chw_return"], ZE)], Rc, "AV_chw_return", "IN_chw_return", cold["R"])
    mep.run(Y, "CHW_S", "cold", "S", [s, (X1 + 0.25, s.y, s.z), (X1 + 0.25, s.y, ZE), (X1 + 0.25, LANE["chw_supply"], ZE),
                                      (X1 - 0.12, LANE["chw_supply"], ZE)], Rc, "AV_chw_supply", "IN_chw_supply", cold["S"])
    mep.BEND["tight"] = 0.07                                   # 1" CPVC long-radius elbows on the short machine-tank loop
    hs, hr, ti, to = P["hw_supply"], P["hw_return"], Tp["heat_in"], Tp["heat_out"]
    mep.run(Y, "HEAT_S", "hot", "S", [hs, (X1 + 0.34, hs.y, hs.z), (X1 + 0.34, ti.y - 0.30, hs.z), (X1 + 0.34, ti.y - 0.30, ti.z),
                                      (ti.x, ti.y - 0.30, ti.z), ti], Rh, "AV_hw_supply", "TK_heat_in", hot["S"], size="tight")
    # return: drops low, runs under the supply, rises into the coil's lower nozzle (no crossings, 70 mm bends)
    mep.run(Y, "HEAT_R", "hot", "R", [hr, (hr.x - 0.10, hr.y, hr.z), (hr.x - 0.10, hr.y, 0.25), (hr.x - 0.10, to.y - 0.16, 0.25),
                                      (hr.x - 0.10, to.y - 0.16, to.z), (to.x, to.y - 0.16, to.z), to], Rh, "AV_hw_return", "TK_heat_out", hot["R"], size="tight")
    ts, tr = Tp["hw_supply"], Tp["hw_return"]; zt = ts.z + 0.35
    mep.run(Y, "DHW_S", "hot", "S", [ts, (ts.x, ts.y, zt), (ts.x, LANE["dhw_supply"], zt), (XW, LANE["dhw_supply"], zt),
                                     (XW, LANE["dhw_supply"], ZE), (X1 - 0.12, LANE["dhw_supply"], ZE)], Rh, "TK_hw_supply", "IN_dhw_supply", hot["S"])
    mep.run(Y, "DHW_R", "hot", "R", [tr, (tr.x - 0.30, tr.y, tr.z), (tr.x - 0.30, LANE["dhw_return"], tr.z), (XW, LANE["dhw_return"], tr.z),
                                     (XW, LANE["dhw_return"], ZE), (X1 - 0.12, LANE["dhw_return"], ZE)], Rh, "TK_hw_return", "IN_dhw_return", hot["R"])
    # the machine-tank loop stands free of the wall: a galvanised post from the pad under each run (as installed)
    G = mep.support_materials()
    for nm, p_, d_ in (("HEAT_S", Vector((X1 + 0.62, ti.y - 0.30, ti.z)), (1, 0, 0)),
                       ("HEAT_R", Vector((hr.x - 0.10, 2.0, 0.25)), (0, 1, 0)), ("HEAT_R", Vector((X1 + 0.80, to.y - 0.16, to.z)), (1, 0, 0))):
        rr = mep.RUNS[nm]["r"]; mep.ring(Y, p_, Vector(d_), rr, G["galv"])
        foot = Vector((p_.x, p_.y, 0.12))                       # on the pad
        mep._bar(Y, p_ - Vector((0, 0, rr)), foot, 0.014, G["galv"]); mep._plate(Y, foot + Vector((0, 0, 0.006)), G["galv"])
        mep.RODS.append((p_ - Vector((0, 0, rr + 0.004)), foot, 0.014, nm)); mep.RUNS[nm]["supports"].append(p_)
    mep.wall_sleeves(Y); style.match_mep_supports(mep)
    kit.box(Y, "Wall_Entry_Frame", (X1, 2.66, ZE - 0.14), (X1 + 0.035, 3.39, ZE + 0.14), M["steel"])
    for e in mep.check(): ISSUES.append("MEP " + e)
    return av, tk


def bathroom(c, ox=30.0, oy=0.0, night=False):
    """the master bathroom (an interior set off-site): travertine walls, a stone vanity with brass taps, a frameless
    rain shower, a frosted window, a ceiling with a shadow gap and warm downlights"""
    M = kit.mats(); z0, z1 = 0.0, 2.9; W_, D_ = 3.8, 3.0
    stone = kit._tex_mat("bath_stone", kit.ACG, "Travertine009", 0.45, (0.90, 0.85, 0.78), (0.15, 0.45), 0.5)
    kit.box(c, "Bath_Floor", (ox, oy, z0 - 0.02), (ox + W_, oy + D_, z0), kit._tex_mat("bath_floor", kit.ACG, "Travertine009", 0.6, (0.62, 0.58, 0.53), (0.2, 0.5), 0.5))
    kit.box(c, "Bath_Back", (ox, oy + D_, z0), (ox + W_, oy + D_ + 0.1, z1), stone, 0.003)
    kit.box(c, "Bath_Left", (ox - 0.1, oy, z0), (ox, oy + D_, z1), stone, 0.003)
    kit.wall(c, "Bath_Right", oy, oy + D_, z0, z1, ox + W_, 0.12, stone, [(oy + 0.9, oy + 2.1, 1.6, 2.5)], axis="y")
    kit.box(c, "Bath_Win", (ox + W_ + 0.05, oy + 0.9, 1.6), (ox + W_ + 0.06, oy + 2.1, 2.5), kit._plain("frosted", (0.9, 0.92, 0.94), 0.35, trans=1.0))
    kit.box(c, "Bath_Ceiling", (ox, oy, z1), (ox + W_, oy + D_, z1 + 0.05), M["plaster_int"])
    kit.box(c, "Bath_Gap", (ox, oy + D_ - 0.03, z1 - 0.025), (ox + W_, oy + D_, z1), kit._plain("shadow_gap", (0.02, 0.02, 0.02), 0.9))
    place(load("stone_vanity_brass", "STD_stone_vanity_brass_premium_busy"), "Vanity", (ox + 1.3, oy + D_, z0), 0.0, c)
    mirror = kit._plain("mirror", (0.9, 0.9, 0.9), 0.02, 1.0); brass = kit._plain("brass", (0.80, 0.58, 0.28), 0.25, 1.0)
    for i, x in enumerate((ox + 0.85, ox + 1.75)):        # round mirrors with brass rims over the basins
        kit.cyl(c, f"Mirror{i}", 0.34, (x, oy + D_ - 0.012, 1.75), (x, oy + D_ - 0.002, 1.75), brass, 48)
        kit.cyl(c, f"MirrorG{i}", 0.32, (x, oy + D_ - 0.016, 1.75), (x, oy + D_ - 0.012, 1.75), mirror, 48)
    place(load("rain_shower_enclosure", "STD_rain_shower_enclosure__luxury_frameless_gold"), "Shower", (ox + 3.1, oy + D_ - 0.6, z0), 0.0, c)
    s_ = 1.4 if night else 1.0
    for i, x in enumerate((ox + 1.0, ox + 2.6)):
        area(c, f"Bath_Down{i}", (x, oy + 1.6, z1 - 0.02), (0, 0, 0), 0.5, 70 * s_, WARM)
    area(c, "Bath_Mirror", (ox + 1.3, oy + D_ - 0.6, 2.4), (math.radians(30), 0, 0), 1.6, 18 * s_, (1.0, 0.86, 0.72), sy=0.2)
    area(c, "Bath_Window", (ox + W_ + 0.6, oy + 1.5, 2.1), (0, math.radians(-90), 0), 1.2, 220, (0.75, 0.82, 1.0))
