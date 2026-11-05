"""Film 02 set: a premium wellness club (spa, salon, studio; 1,500 sq ft and up) at blue hour, and its roof terrace.

One palette for the whole film: blue-hour sky, warm interiors, travertine-like stone, teak, brass, linen, green plants.
Variants: club (interior + street facade), roof_today (AC outdoor units + water heaters), roof_avitor (one AVITOR + tank),
roof_big (three AVITORs side by side). Uses film01_prod as the primitive library and its pipe-checked AVITOR plant.
Metres. Club floor z = 0, ceiling 2.90 (cassettes), x 0..30 (corridor along y 6..8), street facade at y = 0.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import bpy
from mathutils import Vector

import film01_prod as F
import kit
import mep
import avitor

A = os.environ.get("ASSETS", "")
CEIL = 2.90
G = F.G


def tex(name, fallback, tile=None):
    blend = os.path.join(A, "tex", name, f"{name}_1k.blend")
    return kit.material_from(blend) if A and os.path.exists(blend) else fallback


def slab(name, mn, mx, m, tile=1.0, bevel=0.012, c=None):
    ob = kit.slab(name, c or F.coll("set"), mn, mx, m, tile=tile, bevel=bevel)
    return ob


def emit(name, color, strength):
    return F.mat(name, color, 0.5, emit=color, estr=strength)


def materials():
    M = {}
    M["stone"] = tex("terrazzo_tiles", F.mat("stone", (0.78, 0.74, 0.68), 0.35))
    M["plaster"] = tex("clay_plaster", F.mat("plaster", (0.74, 0.66, 0.56), 0.9))
    M["teak"] = tex("teak_veneer", F.mat("teak", (0.38, 0.22, 0.12), 0.4))
    M["oak"] = tex("oak_veneer_01", F.mat("oak", (0.55, 0.40, 0.26), 0.45))
    M["linen"] = tex("rough_linen", F.mat("linen", (0.86, 0.83, 0.78), 0.95))
    M["tile"] = tex("stone_tiles_02", F.mat("tile", (0.45, 0.43, 0.40), 0.3))
    M["deck"] = tex("wood_floor_deck", F.mat("deck", (0.40, 0.30, 0.22), 0.6))
    M["leather"] = tex("fabric_leather_01", F.mat("leather", (0.05, 0.05, 0.05), 0.5))
    M["concrete"] = tex("brushed_concrete", F.mat("concrete", (0.5, 0.5, 0.48), 0.8))
    M["brass"] = F.mat("brass", (0.80, 0.58, 0.30), 0.25, 1.0)
    M["chrome"] = F.mat("chrome2", (0.85, 0.85, 0.85), 0.08, 1.0)
    M["porcelain"] = F.mat("porcelain2", (0.93, 0.93, 0.92), 0.10)
    M["black"] = F.mat("black_matte", (0.02, 0.02, 0.022), 0.5)
    M["glass"] = kit.glass_material("spa_glass")
    M["water"] = water_mat()
    M["mirror"] = F.mat("mirror", (0.9, 0.9, 0.9), 0.02, 1.0)
    M["cove"] = emit("cove", (1.0, 0.72, 0.42), 6.0)
    M["halo"] = emit("halo", (1.0, 0.82, 0.60), 5.0)
    M["towel"] = F.mat("towel", (0.92, 0.90, 0.86), 0.95)
    M["cushion"] = F.mat("cushion", (0.80, 0.74, 0.64), 0.9)
    M["sage"] = F.mat("sage", (0.36, 0.42, 0.33), 0.85)
    M["mat_blue"] = F.mat("yoga_mat", (0.08, 0.14, 0.26), 0.7)
    M["unit_white"] = F.mat("cassette_white", (0.93, 0.93, 0.91), 0.35)
    M["slot"] = F.mat("slot_dark2", (0.02, 0.02, 0.022), 0.6)
    M["tint"] = F.mat("tinted_glass2", (0.04, 0.08, 0.10), 0.05, 0.3)
    M["lit"] = emit("window_lit2", (1.0, 0.72, 0.42), 3.0)
    M["odu"] = F.mat("ac_cabinet", (0.86, 0.86, 0.84), 0.4)
    M["heater_glow"] = mep.fx_material(emit("heater_on", (1.0, 0.25, 0.05), 0.0), "R")
    return M


def water_mat():
    m = bpy.data.materials.new("pool_water")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.55, 0.85, 0.85, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.33
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 4.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.name = "ripple"
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    return m


def asset(aid, loc, rot=0.0, scale=1.0):
    blend = os.path.join(A, "models", aid, f"{aid}_1k.blend")
    if not (A and os.path.exists(blend)):
        return None
    return kit.append_asset(blend, F.coll("set"), location=loc, rot_z=math.radians(rot), scale=scale, name=aid)


def light(name, loc, size, energy, color=(1.0, 0.78, 0.55), rot=(0, 0, 0), shape="SQUARE", spot=False):
    return F.area(name, loc, size, energy, color, rot=rot, shape=shape)


# ---------------------------------------------------------------- the club
def wall_x(x0, x1, y, h=CEIL + 0.3, t=0.16, m=None):
    slab("wall", (x0, y - t / 2, 0), (x1, y + t / 2, h), m or G["M2"]["plaster"], tile=1.6, bevel=0)


def wall_y(y0, y1, x, h=CEIL + 0.3, t=0.16, m=None):
    slab("wall", (x - t / 2, y0, 0), (x + t / 2, y1, h), m or G["M2"]["plaster"], tile=1.6, bevel=0)


def glass_x(x0, x1, y, h=CEIL):
    M = G["M2"]
    slab("glass", (x0, y - 0.012, 0.0), (x1, y + 0.012, h), M["glass"], bevel=0)
    for x in [x0 + i * (x1 - x0) / max(1, round((x1 - x0) / 1.4)) for i in range(round((x1 - x0) / 1.4) + 1)]:
        slab("fin", (x - 0.02, y - 0.03, 0), (x + 0.02, y + 0.03, h), M["brass"], bevel=0.004)


def cassette(cx, cy):
    M = G["M2"]
    slab("cass_panel", (cx - 0.59, cy - 0.23, CEIL - 0.025), (cx + 0.59, cy + 0.23, CEIL), M["unit_white"], bevel=0.006)
    slab("cass_slot", (cx - 0.52, cy - 0.20, CEIL - 0.028), (cx + 0.52, cy - 0.15, CEIL - 0.024),
         mep.fx_material(M["slot"], "B"), bevel=0)


def towel_roll(x, y, z, axis="x"):
    F.cyl("towel", 0.07, 0.34, (x, y, z), G["M2"]["towel"], axis=axis, verts=24)


def build_club():
    M = G["M2"]
    slab("floor", (-0.5, -0.5, -0.2), (30.5, 14.5, 0.0), M["stone"], tile=1.2, bevel=0)
    slab("ceiling", (-0.5, -0.5, CEIL + 0.3), (30.5, 14.5, CEIL + 0.5), M["plaster"], tile=2.0, bevel=0)
    for x0, x1 in ((0, 30),):
        slab("ceil_board", (x0, 0, CEIL), (x1, 14, CEIL + 0.02), F.mat("ceil_white", (0.80, 0.77, 0.72), 0.9), bevel=0)
    # facade: glass to the street with teak fins, plaster ends
    glass_x(0.3, 29.7, 0.0)
    wall_y(0, 14, 0)
    wall_y(0, 14, 30)
    wall_x(0, 30, 14)
    # corridor (y 6..8) glazed on both sides; solid room dividers
    for x0, x1 in ((0.2, 7.8), (8.2, 18.8), (19.2, 29.8)):
        glass_x(x0, x1, 6.0)
    for x0, x1 in ((0.2, 7.8), (8.2, 16.8), (17.2, 29.8)):
        glass_x(x0, x1, 8.0)
    for x in (8.0, 19.0):
        wall_y(0, 6.0, x)
    for x in (8.0, 17.0):
        wall_y(8.0, 14.0, x)
    # cove lights along the corridor ceiling, warm
    for y in (6.25, 7.75):
        slab("cove", (0.5, y - 0.02, CEIL - 0.04), (29.5, y + 0.02, CEIL - 0.02), M["cove"], bevel=0)
    # --- treatment room (x 0..8, y 0..6): massage bed, towels, candles, stone bowl, plant
    slab("bed_base", (2.4, 2.2, 0), (4.8, 3.0, 0.62), M["teak"], tile=0.8, bevel=0.02)
    slab("bed_pad", (2.35, 2.15, 0.62), (4.85, 3.05, 0.72), M["linen"], tile=0.6, bevel=0.04)
    for k in range(3):
        towel_roll(4.6 - 0.16 * k, 2.6, 0.80, "y")
    slab("shelf", (0.3, 4.6, 0.9), (1.7, 5.6, 0.95), M["teak"], bevel=0.01)
    asset("brass_candleholders", (0.8, 5.1, 0.95), 20)
    asset("calathea_orbifolia_01", (6.9, 5.2, 0.0), 10, 1.2)
    asset("ceramic_vase_01", (1.3, 5.1, 0.95), 0)
    cassette(4.0, 5.3)
    light("treat_dim", (3.6, 2.6, CEIL - 0.05), 0.6, 35, (1.0, 0.72, 0.45), shape="DISK")
    # --- lounge + plunge pool (x 8..19, y 0..6)
    slab("pool_rim", (10.2, 1.2, 0), (15.8, 4.4, 0.06), M["stone"], tile=1.0, bevel=0.01)
    slab("pool_water", (10.4, 1.4, -0.9), (15.6, 4.2, 0.02), M["water"], bevel=0)
    slab("pool_tiles", (10.38, 1.38, -1.0), (15.62, 4.22, -0.92), M["tile"], tile=0.6, bevel=0)
    light("pool_glow", (13.0, 2.8, -0.6), 3.5, 140, (1.0, 0.82, 0.55), rot=(math.pi, 0, 0))
    for k, x in enumerate((9.0, 16.6, 17.8)):
        slab("lounger", (x, 4.6, 0), (x + 0.75, 5.9, 0.38), M["teak"], tile=0.6, bevel=0.02)
        slab("lounger_pad", (x + 0.03, 4.62, 0.38), (x + 0.72, 5.88, 0.48), M["cushion"], tile=0.5, bevel=0.04)
    asset("anthurium_botany_01", (18.4, 0.7, 0.0), 0, 1.3)
    asset("calathea_orbifolia_01", (8.7, 0.8, 0.0), 40, 1.3)
    asset("Lantern_01", (16.2, 1.0, 0.0), 0, 1.4)
    asset("boulder_01", (9.6, 2.6, 0.0), 0, 0.35)
    cassette(13.0, 5.4)
    # --- salon (x 19..30, y 0..6): four backwash stations, mirrors with halo light
    for k in range(4):
        x = 20.4 + k * 2.3
        slab("wash_cab", (x - 0.5, 0.25, 0), (x + 0.5, 0.75, 0.80), M["teak"], tile=0.7, bevel=0.015)
        F.cyl("basin", 0.26, 0.16, (x, 0.55, 0.88), M["porcelain"], verts=40)
        slab("chair_seat", (x - 0.32, 0.85, 0.42), (x + 0.32, 1.65, 0.56), M["leather"], tile=0.5, bevel=0.06)
        slab("chair_back", (x - 0.32, 0.80, 0.56), (x + 0.32, 1.0, 1.05), M["leather"], tile=0.5, bevel=0.06)
        slab("chair_base", (x - 0.12, 1.1, 0), (x + 0.12, 1.4, 0.42), M["chrome"], bevel=0.01)
        slab("mirror", (x - 0.45, 0.10, 1.15), (x + 0.45, 0.14, 2.15), M["mirror"], bevel=0.01)
        slab("halo", (x - 0.47, 0.145, 1.13), (x + 0.47, 0.16, 2.17), M["halo"], bevel=0)
    cassette(24.5, 4.0)
    asset("potted_plant_01", (29.3, 5.3, 0), 0, 1.2)
    # --- shower suite (x 8..17, y 8..14): ten rain showers behind glass, teak bench
    G["showers"] = []
    for k in range(10):
        x = 8.6 + k * 0.82
        slab("shower_wall", (x - 0.02, 12.6, 0), (x + 0.02, 13.92, 2.3), M["glass"], bevel=0)
        head = F.cyl(f"shower_head_{k}", 0.13, 0.02, (x + 0.41, 13.2, 2.25), M["chrome"], verts=32)
        ring = F.cyl(f"shower_ring_{k}", 0.135, 0.008, (x + 0.41, 13.2, 2.236),
                     mep.id_material(emit(f"shower_on_{k}", (1.0, 0.66, 0.36), 0.0), k + 1), verts=32)
        G["showers"].append((x + 0.41, 13.2, ring))
    slab("shower_tile", (8.2, 13.92, 0), (16.8, 13.94, CEIL), M["tile"], tile=0.6, bevel=0)
    slab("shower_bench", (9.0, 9.0, 0), (16.0, 9.45, 0.45), M["teak"], tile=0.8, bevel=0.02)
    for k in range(6):
        towel_roll(9.6 + k * 1.1, 9.22, 0.52, "y")
    cassette(12.5, 10.6)
    # --- studio (x 17..30, y 8..14): oak floor, mirror wall, mats, plants
    slab("studio_floor", (17.1, 8.1, 0.0), (29.9, 13.9, 0.02), M["oak"], tile=1.2, bevel=0)
    slab("studio_mirror", (17.3, 13.86, 0.2), (29.7, 13.90, 2.6), M["mirror"], bevel=0.005)
    for i in range(3):
        for j in range(4):
            slab("mat", (18.6 + j * 2.6, 9.2 + i * 1.4, 0.02), (19.4 + j * 2.6, 10.9 + i * 1.4 - 0.4, 0.028), M["mat_blue"], bevel=0.004)
    asset("calathea_orbifolia_01", (29.3, 8.7, 0), 0, 1.3)
    cassette(21.0, 11.0)
    cassette(26.0, 11.0)
    # --- reception (x 0..8, y 8..14): teak desk, phone, plant
    slab("desk", (2.0, 9.6, 0), (6.0, 10.4, 1.05), M["teak"], tile=0.8, bevel=0.02)
    slab("desk_top", (1.95, 9.55, 1.05), (6.05, 10.45, 1.09), M["stone"], tile=0.8, bevel=0.01)
    slab("phone", (3.9, 9.9, 1.09), (4.05, 10.2, 1.098), M["black"], bevel=0.008)
    G["phone"] = Vector((3.975, 10.05, 1.10))
    asset("anthurium_botany_01", (7.3, 13.2, 0), 0, 1.3)
    asset("wicker_basket_01", (1.0, 13.3, 0), 0, 1.0)
    # interior practical lights
    for (x, y, e) in ((13.0, 3.0, 90), (24.5, 2.5, 90), (12.5, 11.0, 80), (23.5, 11.0, 110), (4.0, 11.5, 70), (15.0, 7.0, 50),
                      (5.0, 7.0, 50), (25.0, 7.0, 50)):
        light("down", (x, y, CEIL - 0.05), 0.9, e, (1.0, 0.76, 0.50), shape="DISK")
    # exterior street, trees, neighbours
    slab("pavement", (-20, -9, -0.25), (50, -0.4, -0.02), M["concrete"], tile=2.0, bevel=0)
    slab("road", (-20, -30, -0.30), (50, -9, -0.24), F.mat("asphalt", (0.05, 0.05, 0.055), 0.8), bevel=0)
    slab("upper_floors", (-0.5, -0.5, CEIL + 0.5), (30.5, 14.5, CEIL + 9.0), F.noisy("facade_stone", (0.30, 0.28, 0.26),
                                                                                    (0.36, 0.34, 0.31), 2.0, 0.7), bevel=0)
    for f in range(2):
        z = CEIL + 1.2 + f * 3.4
        for i in range(8):
            x0 = 1.0 + i * 3.6
            slab("win", (x0, -0.52, z), (x0 + 2.8, -0.50, z + 2.0), M["lit"] if (i + f) % 3 else M["tint"], bevel=0)
    for x in (-4.0, 6.0, 15.0, 24.0, 34.0):
        F.cyl("trunk", 0.12, 3.2, (x, -2.2, 1.6), F.mat("bark", (0.12, 0.09, 0.07), 0.9), verts=12)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.8, location=(x, -2.2, 4.0))
        crown = bpy.context.object
        crown.data.materials.append(F.noisy("leaves", (0.05, 0.14, 0.05), (0.12, 0.24, 0.08), 6.0, 0.8))
    F.build_city(F.coll("set"), center=(15.0, 7.0), seed=21, r0=70, r1=200, n=24)


# ---------------------------------------------------------------- the roof
def ac_unit(x, y, rot=0.0):
    """Generic split-AC outdoor unit: a wide low cabinet with a round fan grille on the front (no brand)."""
    M = G["M2"]
    w, d, h = 0.95, 0.38, 0.70
    c = Vector((x, y, 0.12 + 0.12))
    slab("ac_stand", (x - 0.45, y - 0.18, 0.12), (x + 0.45, y + 0.18, 0.24), M["concrete"], bevel=0.005)
    slab("ac_cab", (c.x - w / 2, c.y - d / 2, c.z), (c.x + w / 2, c.y + d / 2, c.z + h), M["odu"], bevel=0.02)
    F.cyl("ac_fan", 0.24, 0.02, (c.x - 0.12, c.y - d / 2 - 0.005, c.z + h / 2), M["black"], axis="y", verts=48)
    for k in range(6):
        F.cyl("ac_ring", 0.06 + k * 0.035, 0.004, (c.x - 0.12, c.y - d / 2 - 0.012, c.z + h / 2), M["chrome"], axis="y", verts=48)
    G.setdefault("ac_fans", []).append(Vector((c.x - 0.12, c.y - d / 2 - 0.2, c.z + h / 2)))


def heater(x, y):
    M = G["M2"]
    F.cyl("heater_body", 0.30, 1.4, (x, y, 0.12 + 0.7), M["odu"], verts=48)
    F.cyl("heater_band", 0.305, 0.08, (x, y, 0.12 + 1.15), M["heater_glow"], verts=48)
    G.setdefault("heaters", []).append(Vector((x, y, 1.3)))


def build_roof(kind):
    M = G["M2"]
    slab("roof_deck", (-3.0, -3.0, -0.3), (16.0, 10.0, 0.12), M["deck"], tile=1.0, bevel=0)
    for (mn, mx) in (((-3.0, -3.0, 0.12), (16.0, -2.8, 1.15)), ((15.8, -3.0, 0.12), (16.0, 10.0, 1.15))):
        slab("parapet", mn, mx, M["plaster"], tile=1.5, bevel=0.01)
    slab("glass_rail", (-3.0, -2.86, 1.15), (16.0, -2.84, 1.25), M["brass"], bevel=0.003)
    for (x, y) in ((0.0, -2.2), (5.0, -2.2), (12.0, -2.2), (15.2, 3.0)):
        slab("planter", (x - 0.6, y - 0.35, 0.12), (x + 0.6, y + 0.35, 0.60), M["teak"], tile=0.8, bevel=0.02)
        asset("calathea_orbifolia_01", (x, y, 0.60), x * 13, 1.0)
    F.build_city(F.coll("tower"), center=(6.0, 3.0), seed=11, r0=45, r1=160, n=30)
    c = F.coll("mep")
    if kind == "today":
        for k in range(4):
            ac_unit(2.0 + k * 1.25, 1.2)
        for k in range(2):
            heater(8.6 + k * 0.9, 1.3)
    else:
        n = 3 if kind == "big" else 1
        for i in range(n):
            F.deck_plant(c, 3.0 + i * 0.0, -1.2 + i * 3.1 if n > 1 else -0.2, i)
        G["plant_origin"] = (3.0, -0.2)


def build(variant):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    G.clear()
    mep.reset()
    mep._SUP.clear()
    sc = bpy.context.scene
    sc.render.fps = 30
    G["variant"] = variant
    G["M"] = F.materials()
    G["M2"] = materials()
    mep.setup_aovs(bpy.context.view_layer)
    if variant == "club":
        build_club()
    else:
        build_roof({"roof_today": "today", "roof_avitor": "avitor", "roof_big": "big"}[variant])
    mep.wall_sleeves(F.coll("mep"))
    mep.tee_fittings(F.coll("mep"))
    errs = mep.check()
    if errs and not os.environ.get("ALLOW_MEP_ERRORS"):
        raise SystemExit(f"MEP check failed with {len(errs)} problems")
    return errs


# ---------------------------------------------------------------- shots (30 fps)
def keys(a, b, n, lens, t1=None, t2=None):
    return [(1, a, t1, lens), (n, b, t2 or t1, lens)]


SHOTS = {
    "s1_exterior": dict(v="club", n=480, look="exterior",
                        cam=[(1, (16.0, -26.0, 1.6), (15.0, 5.0, 1.6), 40), (480, (15.6, -17.5, 1.5), (15.0, 5.0, 1.5), 40)]),
    "s2_roof": dict(v="roof_today", n=300, look="roof",
                    cam=[(1, (11.5, -5.5, 1.9), (4.5, 1.6, 0.8), 32), (300, (10.6, -4.4, 1.7), (4.5, 1.6, 0.8), 32)]),
    "s3_roof": dict(v="roof_avitor", n=300, look="roof", dof=4.0,
                    cam=[(1, (11.5, -5.5, 1.9), (4.0, 1.4, 0.9), 32), (300, (7.6, -2.2, 1.35), (4.0, 1.4, 0.9), 38)]),
    "s4_machine": dict(v="roof_avitor", n=270, look="roof", dof=2.8,
                       cam=[(1, (6.2, 0.8, 0.95), (3.9, 2.2, 0.85), 45), (270, (6.4, 2.6, 0.95), (3.9, 2.2, 0.85), 45)]),
    "s5_south": dict(v="club", n=600, look="club",
                     cam=[(1, (1.2, 7.0, 1.45), (1.2, 2.0, 1.1), 26), (600, (28.0, 7.0, 1.45), (28.0, 2.0, 1.1), 26)]),
    "s5_north": dict(v="club", n=480, look="club",
                     cam=[(1, (8.6, 7.0, 1.45), (8.6, 12.0, 1.2), 26), (480, (28.0, 7.0, 1.45), (28.0, 12.0, 1.2), 26)]),
    "s6_showers": dict(v="club", n=480, look="club", dof=4.0,
                       cam=[(1, (8.6, 10.6, 1.6), (9.0, 13.2, 2.0), 30), (480, (16.4, 10.6, 1.6), (16.8, 13.2, 2.0), 30)]),
    "s7_roof": dict(v="roof_avitor", n=300, look="roof",
                    cam=[(1, (-1.5, 4.5, 2.6), (3.9, 1.0, 0.9), 30), (300, (-0.6, 5.4, 2.4), (3.9, 1.0, 0.9), 30)]),
    "s8_treatment": dict(v="club", n=360, look="club", dof=3.5,
                         cam=[(1, (6.6, 0.9, 1.25), (3.6, 2.6, 0.75), 35), (360, (6.1, 1.3, 1.1), (3.6, 2.6, 0.75), 35)]),
    "s9_reception": dict(v="club", n=300, look="club", dof=2.0,
                         cam=[(1, (4.7, 8.9, 1.55), (3.975, 10.05, 1.10), 50), (300, (4.5, 9.15, 1.45), (3.975, 10.05, 1.10), 50)]),
    "s10_big": dict(v="roof_big", n=240, look="roof",
                    cam=[(1, (10.0, -4.5, 3.0), (3.5, 3.0, 0.7), 32), (240, (13.0, -7.5, 5.5), (3.5, 3.0, 0.7), 32)]),
}


def setup_shot(name, res=(1920, 1080), samples=64):
    sh = SHOTS[name]
    sc = bpy.context.scene
    for ob in [o for o in bpy.data.objects if o.type == "CAMERA" or o.name.startswith("target")]:
        bpy.data.objects.remove(ob)
    for ob in [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith(("sun", "Sun", "key"))]:
        bpy.data.objects.remove(ob)
    look = sh["look"]
    F.world("dusk", strength={"exterior": 1.0, "club": 0.35, "roof": 0.9}[look], rot=200)
    if look in ("roof",):
        kit.sun(250, 6, 1.2, color=(1.0, 0.62, 0.38), angle_deg=2.0)
    if look == "roof" and sh["v"] != "roof_today":
        c = Vector(G.get("plant_origin", (3.0, -0.2)))
        F.area("key", (c.x + 3.0, c.y - 1.0, 3.0), 2.0, 220, (1.0, 0.92, 0.84), rot=(math.radians(50), 0, math.radians(70)))
    cam = F.camera(sh["cam"])
    if sh.get("dof"):
        cam.data.dof.use_dof = True
        cam.data.dof.focus_object = bpy.data.objects["target"]
        cam.data.dof.aperture_fstop = sh["dof"]
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.frame_start, sc.frame_end = 1, sh["n"]
    F.render_settings(samples, motion=True)
    sc.view_settings.exposure = {"exterior": 0.2, "club": 0.0, "roof": -0.1}[look]
    if name == "s6_showers":                           # the showers come on one by one
        for k, (x, y, ring) in enumerate(G["showers"]):
            nd = ring.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
            f0 = 60 + k * 36
            nd.default_value = 0.0
            nd.keyframe_insert("default_value", frame=f0)
            nd.default_value = 8.0
            nd.keyframe_insert("default_value", frame=f0 + 8)
    wm = bpy.data.materials.get("pool_water")
    if wm:
        mp = wm.node_tree.nodes["ripple"].inputs["Location"]
        mp.default_value = (0, 0, 0)
        mp.keyframe_insert("default_value", frame=1)
        mp.default_value = (0.6, 0.3, 0.4)
        mp.keyframe_insert("default_value", frame=sh["n"])


def anchors(name):
    out = {}
    P = mep.PORTS
    if name in ("s3_roof", "s4_machine", "s7_roof"):
        for k in ("av_0.chw_out", "tk_0.hw_S"):
            if k in P:
                out[k] = list(P[k]["p"])
        out["tank"] = [3.88, -0.2 + 0.7, 1.0]
    if name == "s2_roof":
        for i, p in enumerate(G.get("ac_fans", [])):
            out[f"fan{i}"] = list(p)
        for i, p in enumerate(G.get("heaters", [])):
            out[f"heater{i}"] = list(p)
    if name == "s9_reception":
        out["phone"] = list(G["phone"])
    return out
