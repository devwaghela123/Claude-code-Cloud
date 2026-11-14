"""Enrich v4 salon (built fresh to docs/films/img/05_enrich_v4_plan.png) + the 30 s sample's five shots.

  SET_BLEND=/tmp/set_salon.blend SET_RES=1280x720 python salon_build.py      (writes shots.json next to the blend)
  PREVIS=<dir> NO_SAVE=1 python salon_build.py                                 (local stills: first / mid / last of each shot)

Plan: 8.0 x 12.8 m (1,102 sq ft) -> 9.6 TR indoor -> 5 x 2 TR cassettes -> ONE 8 TR AVITOR (assets/standard/avitor,
rule 7b) + 500 L plant tank in the yard behind; four pipes (2 CHW, 2 DHW) in one parallel bundle through one wall entry,
routed with film/lib/mep.py (its check must pass). Rules: QUALITY_STANDARD 3b (level camera + lens shift, gentle
physical DoF), 4b (graphics added in the edit), 5b (sun + sky + IES downlights + shaped film lights, >= 4 diffuse
bounces, light tree), 5c (CC0 PBR, albedo 0.03-0.80, wall saturation <= 0.35, skirting + shadow gap).
x = west -> east, y = shopfront (south, y 0) -> back (north). Metres, Z up. Assets face -Y.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

REQUIRES = ["assets/standard", "assets/library/polyhaven", "film/lib", "film/f05v4"]
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in ("assets/standard/set_salon", "assets/standard/_lib", "assets/standard/pipe_kit", "film/lib"):
    sys.path.insert(0, os.path.join(REPO, p))
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("salon_set_build", os.path.join(REPO, "assets/standard/set_salon/build.py"))
B = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(B)   # set_salon helpers: load / instance / boxes
sys.modules["build"] = B                                                    # salon_v2 imports it by this name
import salon_v2 as V2      # noqa: E402  aabb, ports, drop_z, CC0 library, layout + semantic checks
import mep                 # noqa: E402
import style               # noqa: E402  pipe jackets (blue CHW / red HW)

TEX = os.path.join(REPO, "assets", "library", "polyhaven", "tex")
SKY = os.path.join(REPO, "assets", "library", "polyhaven", "hdri", "kloofendal_48d_partly_cloudy_puresky_2k.hdr")
W, D, H_CEIL, T_WALL = 8.0, 12.8, 2.80, 0.20
YARD = 6.6
FPS = 30
WARM = (1.0, 0.86, 0.72)          # ~3,500 K
ISSUES = []

B.clear_scene()
sc = bpy.context.scene
sc.render.engine = "CYCLES"


def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c


ARCH, FURN, MEPC, LIGHTS, CAMS = coll("Arch"), coll("Furniture"), coll("MEP"), coll("Lights"), coll("Cameras")


# ---------------------------------------------------------------- materials (rule 5c)
def pbr(name, tex, scale, tint, rough=(0.0, 1.0), coat=0.0, nstr=0.5):
    """CC0 map set, box-projected in object space (no UVs needed); tint keeps the designed colour, the map brings the
    variation. Base colour stays inside albedo 0.03-0.80."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3; nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(kind, colour):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{TEX}/{tex}_{kind}_1k.jpg", check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"; t.projection = "BOX"; t.projection_blend = 0.3
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = img("diff", True)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
    mix.inputs[6].default_value = (*tint, 1); nt.links.new(d.outputs["Color"], mix.inputs[7])
    cl = nt.nodes.new("ShaderNodeMath"); cl.operation = "MINIMUM"      # albedo ceiling 0.80 (luminance proxy per channel)
    sepc = nt.nodes.new("ShaderNodeSeparateColor"); comb = nt.nodes.new("ShaderNodeCombineColor")
    nt.links.new(mix.outputs[2], sepc.inputs[0])
    for i in range(3):
        mn = nt.nodes.new("ShaderNodeMath"); mn.operation = "MINIMUM"; mn.inputs[1].default_value = 0.80
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0.03
        nt.links.new(sepc.outputs[i], mn.inputs[0]); nt.links.new(mn.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[0], comb.inputs[i])
    nt.links.new(comb.outputs[0], p.inputs["Base Color"])
    r = img("rough", False); mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough
    nt.links.new(r.outputs["Color"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    n = img("nor", False); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nstr
    nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    if coat:
        p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = 0.25
    return m


def plain(name, rgb, rough=0.5, metal=0.0, coat=0.0, trans=0.0, ior=1.45, emis=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*[min(0.80, max(0.03, c)) for c in rgb], 1) if not metal else (*rgb, 1)
    p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if coat: p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = 0.2
    if trans: p.inputs["Transmission Weight"].default_value = trans; p.inputs["IOR"].default_value = ior
    if emis: p.inputs["Emission Color"].default_value = (*emis, 1); p.inputs["Emission Strength"].default_value = es
    return m


MAT = {
    "floor": pbr("v4_floor_travertine", "marble_01", 0.55, (0.86, 0.80, 0.70), rough=(0.18, 0.42), nstr=0.3),
    "wall": pbr("v4_wall_plaster", "painted_plaster_wall", 0.9, (0.70, 0.72, 0.76), rough=(0.70, 0.92), nstr=0.35),
    "green": pbr("v4_wall_enrich_green", "painted_plaster_wall", 0.9, (0.22, 0.33, 0.27), rough=(0.55, 0.80), coat=0.2, nstr=0.3),
    "ceiling": pbr("v4_ceiling", "painted_plaster_wall", 1.6, (0.80, 0.83, 0.90), rough=(0.80, 0.95), nstr=0.15),
    "facade": pbr("v4_rear_facade", "concrete_wall_006", 0.6, (0.80, 0.76, 0.70), rough=(0.75, 0.95), nstr=0.6),
    "yard": pbr("v4_yard_pavers", "concrete_pavers_02", 0.45, (0.80, 0.78, 0.74), rough=(0.70, 0.95), nstr=0.7),
    "gap": plain("v4_shadow_gap", (0.03, 0.03, 0.03), 0.9),
    "skirt": plain("v4_skirting", (0.62, 0.58, 0.52), 0.35, coat=0.1),
    "bronze": plain("v4_bronze", (0.30, 0.22, 0.15), 0.32, metal=1.0),
    "glass": plain("v4_glass", (0.78, 0.80, 0.80), 0.02, trans=1.0, ior=1.5),
    "door": plain("v4_door_oak", (0.42, 0.30, 0.20), 0.45, coat=0.15),
    "steel": plain("v4_galv", (0.55, 0.56, 0.56), 0.45, metal=1.0),
    "pad": pbr("v4_pad_concrete", "concrete_wall_006", 0.8, (0.70, 0.69, 0.66), rough=(0.8, 0.95), nstr=0.5),
    "trim": plain("v4_light_trim", (0.70, 0.70, 0.68), 0.3),
    "lens": plain("v4_light_lens", (0.8, 0.8, 0.8), 0.2, emis=WARM, es=6.0),
    "street": pbr("v4_pavement", "concrete_pavers_02", 0.35, (0.62, 0.60, 0.57), rough=(0.7, 0.95), nstr=0.7),
}


def box(name, mn, mx, m, c=ARCH):
    return B.create_box_mesh(name, c, mn, mx, m)


# ---------------------------------------------------------------- shell: floor, walls, ceiling with shadow gap, skirting
box("Floor_Slab", (0, 0, -0.10), (W, D, 0.0), MAT["floor"])
box("Wall_West", (-T_WALL, 0, 0), (0, D + T_WALL, 3.40), MAT["wall"])
box("Wall_East", (W, 0, 0), (W + T_WALL, D + T_WALL, 3.40), MAT["wall"])
box("Wall_North_Inner", (0, D, 0), (W, D + 0.10, 3.40), MAT["green"])            # the wash zone's Enrich green wall
box("Wall_North_Outer", (-T_WALL, D + 0.10, 0), (W + T_WALL, D + T_WALL, 3.40), MAT["facade"])
box("Ceiling_False", (0.025, 0.025, H_CEIL), (W - 0.025, D - 0.025, H_CEIL + 0.03), MAT["ceiling"])   # 25 mm shadow gap
box("Ceiling_Gap_Back", (0, 0, H_CEIL + 0.03), (W, D, H_CEIL + 0.06), MAT["gap"])
box("Slab_Over", (-T_WALL, -0.1, 3.40), (W + T_WALL, D + T_WALL, 3.60), MAT["facade"])
for nm, mn, mx in (("W", (0, 0.0, 0), (0.012, D, 0.10)), ("E", (W - 0.012, 0.0, 0), (W, D, 0.10)),
                   ("N", (0, D - 0.012, 0), (W, D, 0.10))):
    box(f"Skirting_{nm}", mn, mx, MAT["skirt"])
# shopfront: bronze frame, five panes, glass door; bulkhead above (the sign sits outside)
box("Shopfront_Bulkhead", (-T_WALL, -T_WALL, 2.60), (W + T_WALL, 0, 3.40), MAT["facade"])
box("Shopfront_Sill", (0, -0.12, 0), (W, 0, 0.05), MAT["bronze"])
xs = [0.0, 1.25, 2.5, 3.75, 5.0, 6.2, 7.4, W]
for i, x in enumerate(xs):
    box(f"Mullion_{i}", (x - 0.03, -0.10, 0.0), (x + 0.03, 0.0, 2.60), MAT["bronze"])
box("Transom", (0, -0.10, 2.20), (W, 0.0, 2.26), MAT["bronze"])
for i in range(len(xs) - 1):
    if i == 5:   # the door leaf (x 6.2-7.4), glass in a slim frame, closed
        box("Door_Glass", (xs[i] + 0.05, -0.06, 0.05), (xs[i + 1] - 0.05, -0.05, 2.15), MAT["glass"])
        box("Door_Handle", (xs[i] + 0.12, -0.12, 0.85), (xs[i] + 0.15, -0.02, 1.35), MAT["bronze"])
    else:
        box(f"Pane_{i}", (xs[i] + 0.03, -0.06, 0.05), (xs[i + 1] - 0.03, -0.05, 2.20), MAT["glass"])
    box(f"Pane_Top_{i}", (xs[i] + 0.03, -0.06, 2.26), (xs[i + 1] - 0.03, -0.05, 2.60), MAT["glass"])
box("Street_Pavement", (-12, -9, -0.12), (W + 12, -0.12, -0.02), MAT["street"])
box("Street_Facade_Opposite", (-12, -16, 0), (W + 12, -15.6, 7.0), MAT["facade"])
# staff door to the yard (north wall, x 6.6-7.4), closed
box("Staff_Door_In", (6.60, D - 0.02, 0.0), (7.45, D + 0.005, 2.10), MAT["door"])
box("Staff_Door_Out", (6.60, D + T_WALL - 0.005, 0.0), (7.45, D + T_WALL + 0.02, 2.10), MAT["door"])
# yard: pavers, side walls with coping, a gravel-free paving joint at the wall (no naked junction)
Y0 = D + T_WALL
box("Yard_Ground", (-T_WALL, Y0, -0.02), (W + T_WALL, Y0 + YARD, 0.0), MAT["yard"])
for nm, x0, x1 in (("W", -T_WALL - 0.2, -T_WALL), ("E", W + T_WALL, W + T_WALL + 0.2)):
    box(f"Yard_Wall_{nm}", (x0, Y0, 0), (x1, Y0 + YARD, 2.10), MAT["facade"])
    box(f"Yard_Coping_{nm}", (x0 - 0.03, Y0, 2.10), (x1 + 0.03, Y0 + YARD, 2.16), MAT["pad"])
box("Yard_Wall_Back", (-T_WALL - 0.2, Y0 + YARD, 0), (W + T_WALL + 0.2, Y0 + YARD + 0.2, 2.10), MAT["facade"])
box("Yard_Coping_Back", (-T_WALL - 0.23, Y0 + YARD - 0.03, 2.10), (W + T_WALL + 0.23, Y0 + YARD + 0.23, 2.16), MAT["pad"])
box("Yard_Plinth_Strip", (-T_WALL, Y0, 0.0), (W + T_WALL, Y0 + 0.05, 0.06), MAT["pad"])


# ---------------------------------------------------------------- furniture: stations on the walls, basins at the back
def lib(asset, root, tag):
    return bpy.data.collections.get(tag) or B.load_component_collection(asset, root, tag)


def place(lc, name, loc, rz_deg, snap=None):
    """Instance, then (optionally) slide it so its back touches a wall face: snap = ('x-', 0.0) etc."""
    o = B.instance_collection(FURN, lc, name, loc, rot_z=math.radians(rz_deg))
    if snap:
        bpy.context.view_layer.update(); a, b = V2.inst_aabb(o); side, face = snap
        if side == "x-": o.location.x += face + 0.005 - a.x
        if side == "x+": o.location.x += face - 0.005 - b.x
        if side == "y+": o.location.y += face - 0.005 - b.y
    return o


ST = lib("styling_station", "STD_styling_station__modern_luxury", "Lib_Station")
CH = lib("styling_chair", "STD_styling_chair__premium", "Lib_Chair")
BW = lib("backwash_unit", "STD_backwash_unit__professional", "Lib_Backwash")
RD = lib("reception_desk", "STD_reception_desk__calacatta_monolith", "Lib_Reception")
RS = lib("retail_shelf", "STD_retail_shelf__minimalist_brass", "Lib_Retail")
MT = lib("manicure_table", "STD_manicure_table__nordic_wood", "Lib_Manicure")
PC = lib("pedicure_chair", "STD_pedicure_chair__minimalist_plinth", "Lib_Pedicure")
CAS = lib("cassette_4way", "STD_cassette_4way", "Lib_Cassette")
STATION_Y = (3.4, 4.9, 6.4, 7.9)
for i, y in enumerate(STATION_Y):
    place(ST, f"Inst_Station_West_{i}", (0.4, y, 0), 90, ("x-", 0.0))
    place(CH, f"Inst_Chair_West_{i}", (1.05, y, 0), -90)
    place(ST, f"Inst_Station_East_{i}", (W - 0.4, y, 0), -90, ("x+", W))
    place(CH, f"Inst_Chair_East_{i}", (W - 1.05, y, 0), 90)
BASINS = []
for i, x in enumerate((1.7, 2.9, 4.1)):
    BASINS.append(place(BW, f"Inst_Backwash_{i}", (x, D - 0.6, 0), 0, ("y+", D)))
place(RS, "Inst_TowelShelf_1", (5.9, D - 0.3, 0), 0, ("y+", D))
place(RD, "Inst_ReceptionDesk", (6.2, 1.9, 0), 0)
place(RS, "Inst_RetailShelf_0", (W - 0.3, 1.1, 0), -90, ("x+", W))
place(MT, "Inst_Manicure", (1.7, 1.55, 0), 0)
place(PC, "Inst_Pedicure_0", (0.75, 2.45, 0), 0)
CASSETTES = [(2.4, 4.2), (5.6, 4.2), (2.4, 7.4), (5.6, 7.4), (2.4, 10.4)]
for i, (x, y) in enumerate(CASSETTES):
    B.instance_collection(MEPC, CAS, f"Inst_Cassette_{i + 1}", (x, y, H_CEIL), rot_z=math.pi if x > 4 else 0.0)   # fittings face the aisle mains

for m in bpy.data.materials:                     # mirror LED borders and panels: warm practicals at a real level
    b_ = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes and m.node_tree else None
    if b_ and m.name not in ("v4_light_lens",) and b_.inputs["Emission Strength"].default_value > 0.5:
        b_.inputs["Emission Strength"].default_value *= 0.35; b_.inputs["Emission Color"].default_value = (1.0, 0.88, 0.74, 1)
bpy.context.view_layer.update()
# dressing (CC0 Poly Haven + dress_salon): every prop dropped onto the surface under it
tray = lib("dress_salon", "STD_dress_salon__station_appliance_tray_set", "Lib_Tray")
troll = lib("dress_salon", "STD_dress_salon__rolling_colourist_trolley_kit", "Lib_Trolley")
backbar = lib("dress_salon", "STD_dress_salon__backbar_shampoo_towel_cluster", "Lib_Backbar")
for i, y in enumerate(STATION_Y):
    for side, x, rz in (("W", 0.28, 90), ("E", W - 0.28, -90)):
        z = V2.drop_z(sc, x, y + 0.05, 1.3)
        if 0.6 < z < 1.2: B.instance_collection(FURN, tray, f"Inst_Tray_{side}{i}", (x, y + 0.05, z), rot_z=math.radians(rz))
for i, (x, y, rz) in enumerate(((1.75, 5.65, 70), (W - 1.75, 7.15, -110))):
    B.instance_collection(FURN, troll, f"Inst_Trolley_{i}", (x, y, 0.0), rot_z=math.radians(rz))
B.instance_collection(FURN, backbar, "Inst_Backbar", (5.0, D - 0.35, V2.drop_z(sc, 5.0, D - 0.35, 1.2)), rot_z=0.0)
FILL = [("potted_plant_01", 0.45, 0.45, 20), ("potted_plant_02", W - 0.5, 9.2, 0), ("potted_plant_01", 0.5, 9.2, 140),
        ("potted_plant_04", 7.0, 1.75, 0), ("potted_plant_02", 7.45, D - 0.5, 0), ("wicker_basket_01", 0.5, 10.0, 0)]
for k, (ident, x, y, rz) in enumerate(FILL):
    z = V2.drop_z(sc, x, y, 2.5 if ident != "potted_plant_04" else 1.3)
    B.instance_collection(FURN, V2.load_lib(B, ident), f"Inst_{ident}_{k}", (x, y, z), rot_z=math.radians(rz))
for k, (ident, loc, rot) in enumerate((("hanging_picture_frame_02", (2.3, D - 0.015, 1.95), (0, 0, 0)),
                                       ("wall_clock", (W - 0.02, 1.2, 2.25), (0, 0, 90)))):
    o = B.instance_collection(FURN, V2.load_lib(B, ident), f"Inst_{ident}_{k}", loc)
    o.rotation_euler = tuple(math.radians(a) for a in rot)


# ---------------------------------------------------------------- yard: one AVITOR + 500 L tank + 4-pipe bundle (mep)
AV = lib("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8")
TK = lib("hw_tank", "STD_hw_tank__L500_PLANT", "Lib_TankPlant")
PAD = (2.40, Y0 + 0.55, 4.05, Y0 + 1.45)
box("Equipment_Pad_AVITOR", (PAD[0], PAD[1], 0.0), (PAD[2], PAD[3], 0.12), MAT["pad"], MEPC)
avitor = B.instance_collection(MEPC, AV, "Inst_AVITOR_8TR", (3.20, Y0 + 1.0, 0.12), rot_z=math.pi)     # front faces the yard
tank = B.instance_collection(MEPC, TK, "Inst_HWTank_500L", (5.65, Y0 + 1.20, 0.0), rot_z=math.radians(225))  # manifold faces the wall
box("Yard_Canopy", (3.85, Y0 - 0.02, 3.42), (6.45, Y0 + 0.75, 3.54), MAT["pad"], ARCH)                  # rain canopy over the riser
bpy.context.view_layer.update()
mep.reset(); mep.BEND.update(style.MEP_BEND); mep.FLOOR_Z = 0.0; mep.SLAB_Z = 3.40
mep.WALLS.append((Vector((-T_WALL, D, 0)), Vector((W + T_WALL, D + T_WALL, 3.4))))


def pw(inst, prefix):
    return V2.port_world(inst, inst.instance_collection, prefix)


def dirv(inst, prefix):          # a port's outward direction: from the unit's centre, flattened, snapped to an axis
    p = pw(inst, prefix); c = inst.location; d = Vector((p.x - c.x, p.y - c.y, 0))
    return Vector((1 if d.x > 0 else -1, 0, 0)) if abs(d.x) >= abs(d.y) else Vector((0, 1 if d.y > 0 else -1, 0))


P = {k: pw(avitor, f"PORT_{k}_1") for k in ("chw_supply", "chw_return", "hw_supply", "hw_return")}
T = {k: pw(tank, f"PORT_{k}_1") for k in ("heat_in", "heat_out", "hw_supply", "hw_return")}
for k, p in P.items(): mep.port(f"AV_{k}", p, dirv(avitor, f"PORT_{k}_1"))
for k, p in T.items(): mep.port(f"TK_{k}", p, (0, 0, 1) if k == "hw_supply" else dirv(tank, f"PORT_{k}_1"))
if os.environ.get("PROBE"):
    for i in range(len(CASSETTES)):
        c_ = bpy.data.objects[f"Inst_Cassette_{i + 1}"]
        for k in ("chw_supply", "chw_return", "drain"):
            try: print("CASPORT", i, k, tuple(round(v, 3) for v in pw(c_, f"PORT_{k}_1")))
            except Exception as e: print("CASPORT", i, k, "ERR", e)
    for b_ in BASINS: print("BASIN", b_.name, tuple(round(c, 3) for c in pw(b_, "PORT_hw_supply_1")), tuple(dirv(b_, "PORT_hw_supply_1")))
    raise SystemExit(0)
if os.environ.get("PORTS_ONLY"):
    for k in mep.PORTS: print("PORT", k, tuple(round(c, 3) for c in mep.PORTS[k]["p"]), tuple(mep.PORTS[k]["d"]))
    raise SystemExit(0)
WALL_Y = Y0 + 0.13             # pipes run 0.13 m off the rear facade
Z_IN = 3.05                    # into the plenum: above the false ceiling (2.83), under the slab (3.40)
X = {"chw_supply": 4.25, "chw_return": 4.40, "hw_supply": 4.55, "hw_return": 4.70}   # 150 mm pitch, nearest-first turns
cold = {f: style.jacket_material("cold", f) for f in ("S", "R")}
hot = {f: style.jacket_material("hot", f) for f in ("S", "R")}
ENTRY = {"chw_supply": 4.25, "chw_return": 4.40, "dhw_return": round(T["hw_return"].x - 0.25, 3), "dhw_supply": 5.15}
ZE = {"chw_supply": 3.05, "chw_return": 3.25, "dhw_return": 2.95, "dhw_supply": 2.95}      # CHW over DHW, return over supply
for k, x in ENTRY.items():
    mep.port(f"IN_{k}", (x, D - 0.25, ZE[k]), (0, 1, 0), kind="wall")


def leave(k):                    # AVITOR port -> east to its own x -> back to the wall line
    p = P[k]; return [p, (X[k], p.y, p.z), (X[k], WALL_Y, p.z)]


for k, fl in (("chw_supply", "S"), ("chw_return", "R")):          # CHW: up the wall, through the one entry
    mep.run(MEPC, f"CHW_{fl}", "cold", fl, leave(k) + [(X[k], WALL_Y, ZE[k]), (X[k], D - 0.25, ZE[k])],
            style.R["cold"], f"AV_{k}", f"IN_{k}", cold[fl])
ti, to = T["heat_in"], T["heat_out"]; Y2 = WALL_Y + 0.15                 # heat loop: a low pair along the wall
mep.run(MEPC, "HEAT_S", "hot", "S", leave("hw_supply") + [(ti.x, WALL_Y, P["hw_supply"].z), (ti.x, WALL_Y, ti.z), ti],
        style.R["hot"], "AV_hw_supply", "TK_heat_in", hot["S"])
pr = P["hw_return"]
mep.run(MEPC, "HEAT_R", "hot", "R", [pr, (X["hw_return"], pr.y, pr.z), (X["hw_return"], Y2, pr.z), (to.x, Y2, to.z), to],
        style.R["hot"], "AV_hw_return", "TK_heat_out", hot["R"])
ts, tr = T["hw_supply"], T["hw_return"]; dr = mep.PORTS["TK_hw_return"]["d"]; q = tr + dr * 0.25
mep.run(MEPC, "DHW_S", "hot", "S", [ts, (ts.x, ts.y, 2.45), (ts.x, WALL_Y, 2.45), (ENTRY["dhw_supply"], WALL_Y, 2.45),
                                     (ENTRY["dhw_supply"], WALL_Y, ZE["dhw_supply"]), (ENTRY["dhw_supply"], D - 0.25, ZE["dhw_supply"])],
        style.R["hot"], "TK_hw_supply", "IN_dhw_supply", hot["S"])
mep.run(MEPC, "DHW_R", "hot", "R", [tr, (q.x, q.y, tr.z), (q.x, WALL_Y, tr.z),
                                     (q.x, WALL_Y, ZE["dhw_return"]), (q.x, D - 0.25, ZE["dhw_return"])],
        style.R["hot"], "TK_hw_return", "IN_dhw_return", hot["R"])
# ---- inside (x-ray layer): CHW mains in the plenum to every cassette, DHW main + drops to every basin
XRAY_C = coll("XRay"); before = set(MEPC.objects)
mep.BEND["branch"] = 0.06
XS, XR, YE = ENTRY["chw_supply"], ENTRY["chw_return"], D - 0.25
zs, zr, zh = ZE["chw_supply"], ZE["chw_return"], ZE["dhw_supply"]
CI = [bpy.data.objects[f"Inst_Cassette_{i + 1}"] for i in range(len(CASSETTES))]
for i, c_ in enumerate(CI):      # the cassette's own fittings (assets/standard/cassette_4way): supply + return, leaving sideways
    for k, t_ in (("chw_supply", "s"), ("chw_return", "r")): mep.port(f"CAS{i}_{t_}", pw(c_, f"PORT_{k}_1"), dirv(c_, f"PORT_{k}_1"))
ZB = 2.96                         # the fittings' height: branches drop from the mains, then run level into the unit
first = 1                         # the mains end in cassette 2 (5.6, 4.2), the furthest pair; the rest tee off
ps, pr_ = mep.PORTS[f"CAS{first}_s"]["p"], mep.PORTS[f"CAS{first}_r"]["p"]
mep.run(MEPC, "IN_CHW_S_main", "cold", "S", [(XS, YE, zs), (XS, ps.y, zs), (XS, ps.y, ZB), ps], style.R["cold"], mep.tee("CHW_S", (XS, YE, zs)), f"CAS{first}_s", cold["S"], supports=None)
mep.run(MEPC, "IN_CHW_R_main", "cold", "R", [(XR, YE, zr), (XR, pr_.y, zr), (XR, pr_.y, ZB), pr_], style.R["cold"], mep.tee("CHW_R", (XR, YE, zr)), f"CAS{first}_r", cold["R"], supports=None)
for i in range(len(CASSETTES)):
    if i == first: continue
    for t_, xm, zm, main, fl in (("s", XS, zs, "IN_CHW_S_main", "S"), ("r", XR, zr, "IN_CHW_R_main", "R")):
        q = mep.PORTS[f"CAS{i}_{t_}"]["p"]; t = mep.tee(main, (xm, q.y, zm))
        mep.run(MEPC, f"IN_CHW_{fl}_{i}", "cold", fl, [(xm, q.y, zm), (xm, q.y, ZB), q], style.R["cold"], t, f"CAS{i}_{t_}", cold[fl], size="branch", supports=None)
BP = [pw(b_, "PORT_hw_supply_1") for b_ in BASINS]; YW = D - 0.035; YM = D - 0.50
for i, p in enumerate(BP): mep.port(f"BAS{i}", p, (0, 1, 0))
xe = ENTRY["dhw_supply"]
mep.run(MEPC, "IN_DHW_main", "hot", "S", [(xe, YE, zh), (xe, YM, zh), (BP[0].x, YM, zh), (BP[0].x, YW, zh), (BP[0].x, YW, BP[0].z), BP[0]],
        0.028, mep.tee("DHW_S", (xe, YE, zh)), "BAS0", hot["S"], size="branch", supports=None)
for i in (1, 2):
    p = BP[i]; t = mep.tee("IN_DHW_main", (p.x, YM, zh))
    mep.run(MEPC, f"IN_DHW_{i}", "hot", "S", [(p.x, YM, zh), (p.x, YW, zh), (p.x, YW, p.z), p], 0.028, t, f"BAS{i}", hot["S"], size="branch", supports=None)
for nm in [n for n in mep.RUNS if n.startswith("IN_")]: mep.auto_supports(MEPC, nm)
for o in set(MEPC.objects) - before:
    MEPC.objects.unlink(o); XRAY_C.objects.link(o)
bpy.context.view_layer.update()
ROD_TOPS = []
for c_ in CI:                    # the cassette's M10 hanger rods stop 200 mm above the body: carry each on to the slab
    for o in c_.instance_collection.all_objects:
        if o.type == "MESH" and "rod" in o.name.lower():
            ws = [c_.matrix_world @ o.matrix_world @ Vector(v) for v in o.bound_box]
            top = max(ws, key=lambda v: v.z); cx_ = sum(v.x for v in ws) / 8; cy_ = sum(v.y for v in ws) / 8
            ROD_TOPS.append((cx_, cy_, top.z))
for k, (x_, y_, z_) in enumerate(ROD_TOPS):
    mep.cyl_between(XRAY_C, Vector((x_, y_, z_ - 0.02)), Vector((x_, y_, mep.SLAB_Z)), 0.005, MAT["steel"], name=f"CasRod_{k}")
    box(f"CasRod_Anchor_{k}", (x_ - 0.03, y_ - 0.03, mep.SLAB_Z - 0.008), (x_ + 0.03, y_ + 0.03, mep.SLAB_Z), MAT["steel"], XRAY_C)
print("CASSETTE RODS", len(ROD_TOPS))
for k, y_ in enumerate((5.8, 9.4)):     # x-ray only: a soft work light in the plenum so the pipework reads
    V2.area(XRAY_C, f"XRay_Plenum_Light_{k}", (4.0, y_, 2.70), (4.0, y_, 3.40), 3.0, 120, (1.0, 0.95, 0.88), size_y=2.0, spread=80)
mep.wall_sleeves(MEPC)
style.match_mep_supports(mep)
# the ONE wall entry: a galvanised frame around the four pipes, fire-stopped
x0, x1 = min(ENTRY.values()) - 0.11, max(ENTRY.values()) + 0.11
box("Wall_Entry_Frame", (x0, Y0 - 0.01, 2.84), (x1, Y0 + 0.035, 3.36), MAT["steel"], MEPC)
for e in mep.check(): ISSUES.append("MEP " + e)


# ---------------------------------------------------------------- full film: fill, ceiling feature, street front, regular way, line-up
sys.path.insert(0, os.path.join(REPO, "assets/standard/_lib")); import std  # noqa: E402
bpy.context.view_layer.update()
sofa = lib("sofa_set", "STD_sofa_set__curved_boucle_lounge", "Lib_Sofa")
dryer = lib("hood_dryer", "STD_hood_dryer__modern_infrared", "Lib_Dryer")
B.instance_collection(FURN, sofa, "Inst_Waiting_Sofa", (3.45, 1.15, 0.0), rot_z=0.0)
for i, (x, y, rz) in enumerate(((W - 0.95, 4.15, 90),)):
    B.instance_collection(FURN, dryer, f"Inst_Dryer_{i}", (x, y, 0.0), rot_z=math.radians(rz))
for i, (x, y, rz) in enumerate(((W - 1.75, 5.65, -110), (1.75, 8.65, 70))):
    B.instance_collection(FURN, troll, f"Inst_Trolley_x{i}", (x, y, 0.0), rot_z=math.radians(rz))
for k, (x, y) in enumerate(((0.28, 4.6), (W - 0.28, 6.1), (0.28, 7.6))):
    z = V2.drop_z(sc, x, y, 1.3)
    if 0.6 < z < 1.2: B.instance_collection(FURN, V2.load_lib(B, "potted_plant_04"), f"Inst_potted_plant_04_counter_{k}", (x, y, z))
for k, (loc, rz) in enumerate(()):
    o = B.instance_collection(FURN, V2.load_lib(B, "hanging_picture_frame_02"), f"Inst_wallart_{k}", loc); o.rotation_euler = (0, 0, math.radians(rz))
for k, (x, y) in enumerate(((6.2, 1.9), (3.45, 1.35))):
    pd = B.instance_collection(FURN, V2.load_lib(B, "modern_ceiling_lamp_01"), f"Inst_Pendant_{k}", (x, y, H_CEIL)); pd.rotation_euler = (math.pi, 0, 0)
    L = bpy.data.lights.new(f"Pendant_Light_{k}", "POINT"); L.energy = 70; L.color = WARM; L.shadow_soft_size = 0.08
    lo = bpy.data.objects.new(f"Pendant_Light_{k}", L); lo.location = (x, y, 2.30); LIGHTS.objects.link(lo)
# timber baffle raft over the aisle (the ceiling reads as a designed salon, not a bare grid) + two linear lights
RAFT = []
for k in range(13):
    x = 3.35 + k * 0.108
    RAFT.append(box(f"Raft_Slat_{k}", (x, 2.7, 2.58), (x + 0.04, 9.3, 2.72), MAT["door"]))
for k, y in enumerate((2.9, 6.0, 9.1)):
    RAFT.append(box(f"Raft_Rod_{k}", (3.99, y, 2.72), (4.01, y + 0.02, H_CEIL), MAT["steel"]))
for k, x in enumerate((3.62, 4.38)):
    V2.area(LIGHTS, f"Raft_Line_{k}", (x, 6.0, 2.56), (x, 6.0, 0.0), 0.05, 140, WARM, size_y=6.4)
# street front: fascia + Enrich sign, upper floor with windows, planters
box("Fascia", (-T_WALL, -T_WALL - 0.04, 2.62), (W + T_WALL, -T_WALL, 3.38), plain("v4_fascia", (0.06, 0.06, 0.07), 0.4, coat=0.2))
sign = std.image_plane("Sign_Enrich", os.path.join(REPO, "film/models05v2/enrich_white.png"), 1.55, 1.55 * 1040 / 2350, (W / 2, -T_WALL - 0.05, 3.0), emission=2.5)
box("Facade_Upper", (-T_WALL, -T_WALL, 3.38), (W + T_WALL, 0.0, 7.4), MAT["facade"])
for k, x in enumerate((1.0, 3.3, 5.6)):
    box(f"Win_Frame_{k}", (x - 0.05, -T_WALL - 0.03, 4.35), (x + 1.45, -T_WALL, 6.25), MAT["bronze"])
    box(f"Win_Glass_{k}", (x, -T_WALL - 0.035, 4.40), (x + 1.40, -T_WALL - 0.03, 6.20), plain("v4_win_dark", (0.05, 0.06, 0.07), 0.05, coat=0.5))
for k, x in enumerate((0.5, W - 0.5)):
    B.instance_collection(FURN, V2.load_lib(B, "potted_plant_01"), f"Inst_street_plant_{k}", (x, -0.75, 0.0))
# floor heating in the salon's own floor (its shot only): the finish lifts off the waiting + nails zone and shows the
# screed with one serpentine PEX loop (150 mm pitch) to a wall manifold; the furniture stays where it stands
FH_C = coll("FloorHeat"); FX0, FX1, FY0, FY1 = 0.0, 3.3, 0.0, 3.0
for nm, mn, mx in (("N", (0, FY1, -0.10), (W, D, 0)), ("E", (FX1, 0, -0.10), (W, FY1, 0))):
    box(f"Floor_Cut_{nm}", mn, mx, MAT["floor"], FH_C)
box("Floor_Screed", (FX0, FY0, -0.10), (FX1, FY1, -0.014), pbr("v4_screed", "concrete_wall_006", 1.2, (0.62, 0.60, 0.57), rough=(0.8, 0.95), nstr=0.4), FH_C)
box("Floor_Edge_Strip", (FX1 - 0.01, FY0, -0.10), (FX1, FY1, -0.004), plain("v4_edge_foam", (0.20, 0.45, 0.75), 0.8), FH_C)
MAN = (0.06, 2.55)                                   # manifold on the west wall, behind the pedicure corner, low
box("FH_Manifold", (0.0, MAN[1] - 0.30, 0.10), (0.11, MAN[1] + 0.30, 0.62), plain("v4_manifold", (0.78, 0.78, 0.76), 0.35, coat=0.2), FH_C)
zp, rp = -0.014, 0.009
pts = [(0.14, MAN[1] + 0.05, 0.25), (0.14, MAN[1] + 0.05, zp)]
y = MAN[1] + 0.05; xa, xb = 0.30, FX1 - 0.15; k = 0
while y > 0.25:
    pts += [(xa if k % 2 == 0 else xb, y, zp), (xb if k % 2 == 0 else xa, y, zp)]; y -= 0.15; k += 1
end = pts[-1]
ret = [(end[0], end[1], zp), (end[0], 0.12, zp), (0.18, 0.12, zp), (0.18, MAN[1] - 0.05, zp), (0.14, MAN[1] - 0.05, zp), (0.14, MAN[1] - 0.05, 0.25)]
if end[0] > 1: ret = [(end[0], 0.12, zp), (0.18, 0.12, zp), (0.18, MAN[1] - 0.05, zp), (0.14, MAN[1] - 0.05, zp), (0.14, MAN[1] - 0.05, 0.25)]
path = mep.fillet([Vector(q) for q in pts + ret[1 if ret[0][:2] == end[:2] else 0:]], 0.06)
mep.sweep("FH_Loop", FH_C, path, rp, hot["S"])
PIN_FH0 = ((FX0 + FX1) / 2, (FY0 + FY1) / 2)
# the regular way (shown only in its own shots): two split outdoor units on the yard wall, a water heater at every basin
REG = coll("Regular")
spl = lib("split_outdoor", "STD_split_outdoor__1p5tr", "Lib_Split")
gey = lib("geyser", "STD_geyser__vertical_25L", "Lib_Geyser")
REG_PINS = []
for k, x in enumerate((4.6, 5.9)):
    B.instance_collection(REG, spl, f"Inst_Reg_Split_{k}", (x, Y0 + 0.40, 0.95), rot_z=math.pi)
    e = bpy.data.objects.new(f"Pin_Split_{k}", None); e.location = (x - 0.15, Y0 + 0.72, 1.25); REG.objects.link(e); REG_PINS.append(e.name)
for k, b_ in enumerate(BASINS):
    g = B.instance_collection(REG, gey, f"Inst_Reg_Geyser_{k}", (b_.location.x + 0.05, D - 0.20, 1.55), rot_z=0.0)
# line-up stage (x 40): the three measured bodies, branded, fully in frame; the other sizes are named in the edit
STAGE = (40.0, 0.0)
box("Stage_Floor", (30, -16, -0.02), (50, 4, 0.0), pbr("v4_stage_floor", "concrete_wall_006", 0.5, (0.22, 0.22, 0.23), rough=(0.35, 0.6), nstr=0.3))
box("Stage_Wall", (30, 2.5, 0), (50, 2.7, 7), pbr("v4_stage_wall", "concrete_wall_006", 0.5, (0.16, 0.16, 0.17), rough=(0.7, 0.9), nstr=0.4))
LINE = []
# 3 / 5 / 8 TR are the measured bodies; 10-20 TR have no drawings yet: the 8 TR body at indicative scale (said in the edit)
SIZES = [("3", "STD_avitor__3tr_closed", 1.0, 0.99), ("5", "STD_avitor__5tr_closed", 1.0, 0.99), ("8", "STD_avitor__8tr_closed", 1.0, 1.25),
         ("10", "STD_avitor__8tr_closed", 1.06, 1.25), ("12", "STD_avitor__8tr_closed", 1.12, 1.25),
         ("16", "STD_avitor__8tr_closed", 1.22, 1.25), ("20", "STD_avitor__8tr_closed", 1.32, 1.25)]
GAPL = 0.35; tot = sum(w * sc_ for _, _, sc_, w in SIZES) + GAPL * (len(SIZES) - 1); xx = 40.0 - tot / 2
for k, (tr_, root, sc_, w) in enumerate(SIZES):
    x = xx + w * sc_ / 2; xx += w * sc_ + GAPL
    lc = lib("avitor", root, "Lib_L_" + root.split("__")[1])
    box(f"Stage_Plinth_{k}", (x - w * sc_ / 2 - 0.22, -0.45 * sc_, 0), (x + w * sc_ / 2 + 0.22, 0.45 * sc_, 0.10), MAT["pad"])
    u = B.instance_collection(FURN, lc, f"Inst_Line_{k}", (x, 0.0, 0.10), rot_z=0.0); u.scale = (sc_,) * 3; LINE.append(u.name)
    V2.area(LIGHTS, f"Stage_Top_{k}", (x, -0.9, 3.9), (x, 0.0, 0.9), 1.2, 200, (1.0, 0.96, 0.9), size_y=1.0, spread=50)
V2.area(LIGHTS, "Stage_Key", (36.0, -7.0, 3.0), (40.0, 0.0, 1.0), 3.5, 700, (1.0, 0.95, 0.88), size_y=1.6, spread=60)
V2.area(LIGHTS, "Stage_Rim", (44.5, 2.2, 2.8), (40.0, 0.0, 1.0), 1.5, 260, (0.85, 0.92, 1.0), size_y=0.8, spread=50)
# pin empties for the edit (heat path, the blue pipe, stations)
def pin_empty(name, loc, c=CAMS):
    e = bpy.data.objects.new(name, None); e.location = loc; c.objects.link(e); return name
CAP = [pin_empty(f"Pin_Cap_{k}", p) for k, p in enumerate(((3.92, Y0 + 0.93, 0.52), (4.55, Y0 + 0.13, 0.52), (5.65, Y0 + 0.13, 1.05), (5.65, Y0 + 1.20, 1.35)))]
PIN_BLUE = pin_empty("Pin_Blue", (4.32, Y0 + 0.13, 2.1))
PIN_CAS = [f"Inst_Cassette_{i + 1}" for i in range(len(CASSETTES))]
PIN_TANK = pin_empty("Pin_Tank", (5.65, Y0 + 1.20, 1.55))
PIN_FH = pin_empty("Pin_FloorHeat", (1.7, 1.9, 0.0))
PIN_ST = [pin_empty(f"Pin_StE_{i}", (W - 0.30, y, 1.55)) for i, y in enumerate(STATION_Y)]


# ---------------------------------------------------------------- light (rule 5b)
def ies_downlight(path, beam=34.0, field=62.0):
    """A synthetic LM-63 photometric file for a recessed downlight: hot centre, soft edge, a faint scallop."""
    ang = list(range(0, 91, 5)); cd = []
    for a in ang:
        v = 1.0 if a <= beam / 2 else max(0.0, math.cos(math.radians((a - beam / 2) / (field / 2 - beam / 2 + 1e-6) * 90))) if a <= field / 2 else 0.0
        cd.append(round(1000 * (0.92 + 0.08 * math.cos(math.radians(a * 6))) * v + (12 if a < 85 else 0), 1))
    with open(path, "w") as f:
        f.write("IESNA:LM-63-2002\n[TEST] v4 downlight\nTILT=NONE\n1 -1 1 %d 1 1 2 0.1 0.1 0.0\n1.0 1.0 10\n" % len(ang))
        f.write(" ".join(map(str, ang)) + "\n0\n" + " ".join(map(str, cd)) + "\n")


IES = os.path.join(os.environ.get("TMPDIR", "/tmp"), "v4_downlight.ies"); ies_downlight(IES)
IES_TXT = bpy.data.texts.new("v4_downlight.ies"); IES_TXT.from_string(open(IES).read())
w = sc.world; nt = w.node_tree; bg = nt.nodes["Background"]
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(SKY); env.image.pack()
mpw = nt.nodes.new("ShaderNodeMapping"); tcw = nt.nodes.new("ShaderNodeTexCoord")
mpw.inputs["Rotation"].default_value = (0, 0, math.radians(110))
nt.links.new(tcw.outputs["Generated"], mpw.inputs["Vector"]); nt.links.new(mpw.outputs["Vector"], env.inputs["Vector"])
nt.links.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.9
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.2; sun.color = (1.0, 0.84, 0.66); sun.angle = math.radians(1.0)
so = bpy.data.objects.new("Sun", sun); az, el = math.radians(-115), math.radians(27)       # low afternoon sun from the SSW
dv = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
so.rotation_mode = "QUATERNION"; so.rotation_quaternion = (-dv).to_track_quat("-Z", "Y"); LIGHTS.objects.link(so)
portal = V2.area(LIGHTS, "Portal_Shopfront", (W / 2, 0.05, 1.3), (W / 2, 5.0, 1.3), W, 0.0, (1, 1, 1), size_y=2.6)
portal.data.cycles.is_portal = True
DOWN = [(x, y) for y in (2.6, 5.6, 8.6, 11.4) for x in (1.3, 6.7)] + [(4.0, 11.4), (4.0, 1.4)]
for i, (x, y) in enumerate(DOWN):
    L = bpy.data.lights.new(f"Downlight_{i}", "SPOT"); L.energy = 62; L.color = WARM
    L.spot_size = math.radians(70); L.spot_blend = 0.15; L.shadow_soft_size = 0.035
    L.use_nodes = True; lt = L.node_tree; em = lt.nodes.get("Emission")
    ies = lt.nodes.new("ShaderNodeTexIES"); ies.mode = "INTERNAL"; ies.ies = IES_TXT   # embedded: travels with the .blend to Modal
    if em: lt.links.new(ies.outputs["Fac"], em.inputs["Strength"])
    o = bpy.data.objects.new(f"Downlight_{i}", L); o.location = (x, y, H_CEIL - 0.02); LIGHTS.objects.link(o)
    box(f"Downlight_Trim_{i}", (x - 0.055, y - 0.055, H_CEIL - 0.004), (x + 0.055, y + 0.055, H_CEIL), MAT["trim"])
    box(f"Downlight_Lens_{i}", (x - 0.035, y - 0.035, H_CEIL - 0.006), (x + 0.035, y + 0.035, H_CEIL - 0.004), MAT["lens"])
# hidden film lights, each plausible: window-side soft fill, a warm kicker on the basins, the AVITOR key + rim + bounce
V2.area(LIGHTS, "Film_Fill_Window", (4.0, 0.6, 2.4), (4.0, 6.0, 1.0), 5.0, 55, (0.96, 0.98, 1.0), size_y=1.0, spread=60)
V2.area(LIGHTS, "Film_Kicker_Basins", (4.0, 9.6, 2.6), (4.0, D - 0.4, 0.9), 2.4, 70, WARM, size_y=0.6, spread=55)
V2.area(LIGHTS, "Film_Key_AVITOR", (6.6, Y0 + 4.2, 2.6), (3.2, Y0 + 1.0, 1.0), 1.8, 320, (1.0, 0.95, 0.88), size_y=1.2, spread=65)
V2.area(LIGHTS, "Film_Rim_AVITOR", (1.2, Y0 + 0.35, 2.4), (3.2, Y0 + 1.0, 1.2), 0.8, 160, (0.86, 0.92, 1.0), size_y=0.5, spread=50)
V2.area(LIGHTS, "Film_Bounce_Yard", (3.6, Y0 + 3.0, 0.05), (3.4, Y0 + 1.0, 1.2), 2.0, 60, (0.95, 0.90, 0.84), size_y=1.2, spread=80)
cy = sc.cycles
cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.max_bounces = 4, 4, 8, 12
cy.use_light_tree = True; cy.samples = 32; cy.adaptive_threshold = 0.02; cy.use_denoising = True
cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"; cy.denoising_prefilter = "ACCURATE"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.use_motion_blur = False                                               # slow moves; interpolation needs crisp frames
sc.render.fps = FPS


# ---------------------------------------------------------------- the full film: shots timed to Lily's lines
def ease(t): return t * t * (3 - 2 * t)
def L3(a, b, t): return Vector(a).lerp(Vector(b), t)


VOJ = os.environ.get("VO_JSON", os.path.join(REPO, "render/results/f05v3/f05v4_vo/vo/vo.json"))
VO = json.load(open(VOJ))["durations"]
VOB = os.environ.get("VO_JSON_B", os.path.join(REPO, "render/results/f05v3/f05v4b_vo/vo/vo.json"))
if os.path.exists(VOB): VO.update(json.load(open(VOB))["durations"])
LEAD, GAP, TAIL = 0.7, 0.45, 0.9
Q = Y0  # yard origin
SHOTS = [  # name, lines, lens, f-stop, (from, to), look (from, to), mode, pins, extra seconds
    ("street", ["v01", "v02"], 28, 5.6, ((4.0, -7.6, 1.6), (4.0, -6.3, 1.6)), ((4.0, 0.0, 2.3), (4.0, 0.0, 2.3)), "day", [], 0),
    ("aisle", ["v03"], 24, 5.6, ((4.25, 0.45, 1.55), (4.05, 2.6, 1.55)), ((3.8, 11.5, 1.4), (3.85, 11.5, 1.4)), "day", [], 0),
    ("yard_reg", ["v04", "v05"], 35, 5.6, ((4.6, Q + 5.6, 1.4), (5.5, Q + 5.5, 1.4)), ((5.7, Q + 0.6, 1.3), (5.8, Q + 0.6, 1.3)), "reg", REG_PINS, 0),
    ("wash_reg", ["v06", "v07"], 35, 5.6, ((5.2, 7.7, 1.5), (4.8, 8.6, 1.5)), ((2.8, D, 1.25), (2.8, D, 1.25)), "reg", [], 0),
    ("avitor", ["v08", "v09"], 35, 4.0, ((1.9, Q + 5.7, 1.3), (3.0, Q + 5.6, 1.3)), ((3.7, Q + 0.9, 1.1), (3.9, Q + 0.9, 1.1)), "day", ["Inst_AVITOR_8TR"], 0.4),
    ("capture", ["v10"], 35, 4.0, ((6.0, Q + 4.6, 1.55), (5.4, Q + 4.7, 1.55)), ((4.6, Q + 0.8, 1.05), (4.6, Q + 0.8, 1.05)), "day", CAP, 0),
    ("pipes_out", ["v11"], 28, 5.6, ((6.3, Q + 4.7, 1.5), (6.0, Q + 4.5, 1.5)), ((4.5, Q + 0.1, 1.9), (4.5, Q + 0.1, 1.9)), "day", [PIN_BLUE], 0),
    ("cassette", ["v12"], 35, 5.6, ((2.55, 4.95, 1.50), (2.80, 5.10, 1.50)), ((5.6, 7.4, 2.38), (5.6, 7.4, 2.38)), "day", ["Inst_Cassette_4"], 0),
    ("wash", ["v13"], 35, 5.6, ((5.3, 7.7, 1.45), (4.9, 8.6, 1.45)), ((2.8, D, 1.05), (2.8, D, 1.05)), "day", [], 0),
    ("xray_blue", ["v14"], 24, 8.0, ((4.0, 1.0, 2.25), (4.0, 2.2, 2.25)), ((4.0, 9.0, 2.95), (4.0, 9.0, 2.95)), "xray", [], 0),
    ("xray_red", ["v15", "v16"], 28, 8.0, ((5.7, 8.1, 1.95), (5.3, 8.8, 1.95)), ((2.8, D, 1.9), (2.8, D, 1.9)), "xray", [], 0),
    ("stations", ["v17"], 35, 5.6, ((3.75, 3.10, 1.40), (3.75, 6.70, 1.40)), ((0.2, 4.90, 1.30), (0.2, 8.50, 1.30)), "day", [], 0),
    ("busy", ["v18"], 28, 5.6, ((4.0, 9.7, 1.5), (4.0, 8.9, 1.5)), ((4.0, 0.0, 1.3), (4.0, 0.0, 1.3)), "day", [], 0),
    ("winter", ["v19"], 28, 5.6, ((1.5, 2.9, 1.5), (2.1, 3.3, 1.5)), ((5.6, 7.4, 1.9), (5.6, 7.4, 1.9)), "day", ["Inst_Cassette_4"], 0),
    ("split_reg", ["v20"], 28, 5.6, ((4.7, Q + 6.1, 1.45), (4.45, Q + 6.1, 1.45)), ((4.4, Q + 0.6, 1.3), (4.4, Q + 0.6, 1.3)), "reg", [], 0),
    ("split_av", [], 28, 5.6, ((4.7, Q + 6.1, 1.45), (4.45, Q + 6.1, 1.45)), ((4.4, Q + 0.6, 1.3), (4.4, Q + 0.6, 1.3)), "day", [], "same"),
    ("safe", ["v21"], 35, 5.6, ((4.25, 3.1, 1.4), (4.25, 6.7, 1.4)), ((W - 0.2, 4.9, 1.3), (W - 0.2, 8.5, 1.3)), "day", PIN_ST, 0),
    ("app", ["v22"], 35, 5.6, ((3.4, 4.3, 1.5), (3.7, 3.7, 1.5)), ((6.2, 1.6, 1.1), (6.2, 1.6, 1.1)), "day", [], 0),
    ("service", ["v23", "v24"], 28, 4.0, ((5.9, Q + 4.1, 1.3), (5.5, Q + 4.3, 1.3)), ((3.3, Q + 1.0, 1.0), (3.3, Q + 1.0, 1.0)), "day", ["Inst_AVITOR_8TR"], 0),
    ("lineup", ["v25"], 35, 5.6, ((39.8, -6.4, 1.15), (40.2, -6.4, 1.15)), ((40.0, 0.0, 0.95), (40.0, 0.0, 0.95)), "day", LINE, 0),
    ("close", ["v26"], 28, 5.6, ((4.0, -6.2, 1.6), (4.0, -7.7, 1.6)), ((4.0, 0.0, 2.4), (4.0, 0.0, 2.4)), "day", [], 4.5),
]
SHOTS_B = [   # the inserts (rendered alone; the edit splices them between the first render's shots)
    ("tank", ["w01", "w02"], 35, 4.0, ((7.3, Q + 4.3, 1.5), (6.9, Q + 3.9, 1.5)), ((5.6, Q + 1.2, 1.15), (5.6, Q + 1.2, 1.15)), "day", [PIN_TANK], 0),
    ("cas_air", ["w03"], 24, 4.0, ((4.45, 4.85, 1.5), (4.2, 5.15, 1.5)), ((2.4, 7.4, 2.6), (2.4, 7.4, 2.6)), "day", ["Inst_Cassette_3"], 0.6),
    ("chat_wash", ["c03", "c04"], 28, 4.0, ((4.7, 9.35, 1.35), (4.35, 9.8, 1.35)), ((2.9, D, 0.9), (2.9, D, 0.9)), "day", [], 0.8),
    ("xray_cas", ["w04", "w05"], 28, 5.6, ((4.3, 5.2, 2.62), (3.95, 5.5, 2.62)), ((2.5, 7.45, 3.0), (2.5, 7.45, 3.0)), "xray", ["Inst_Cassette_3"], 0),
    ("floor", ["w06", "w07"], 24, 5.6, ((4.7, 4.4, 2.25), (4.45, 4.0, 2.15)), ((1.6, 1.4, 0.0), (1.6, 1.4, 0.0)), "floor", [PIN_FH], 0),
    ("chat_desk", ["c01", "c02"], 28, 4.0, ((6.95, 0.6, 1.5), (6.75, 0.95, 1.5)), ((4.8, 6.5, 1.2), (4.8, 6.5, 1.2)), "day", [], 0.8),
    ("modes", ["w08"], 24, 5.6, ((5.3, 9.7, 1.1), (4.9, 8.8, 1.1)), ((3.4, 2.0, 2.4), (3.4, 2.0, 2.4)), "day", [], 0),
    ("safe2", ["w10"], 24, 5.6, ((4.0, 1.3, 1.45), (4.0, 2.2, 1.45)), ((4.0, 9.0, 2.7), (4.0, 9.0, 2.7)), "day", PIN_CAS, 0),
    ("lineup7", ["v25"], 35, 5.6, ((39.7, -14.2, 1.15), (40.3, -14.2, 1.15)), ((40.0, 0.0, 1.25), (40.0, 0.0, 1.25)), "day", LINE, 2.5),
    ("recap", ["w09"], 28, 4.0, ((6.9, Q + 5.2, 1.6), (6.3, Q + 5.4, 1.6)), ((4.4, Q + 1.0, 1.1), (4.4, Q + 1.0, 1.1)), "day", ["Inst_AVITOR_8TR"], 0.6),
]
PART = os.environ.get("PART") or ("b" if os.environ.get("NAME", "").startswith("f05v4b") else "")   # CI passes the job name
if PART == "b": SHOTS = SHOTS_B
shots, f0, prev_n = [], 1, 0
for name, lines, lens, fstop, path, look, mode, pins, extra in SHOTS:
    secs = prev_secs if extra == "same" else LEAD + sum(VO[k] for k in lines) + GAP * max(0, len(lines) - 1) + TAIL + extra
    prev_secs = secs
    n = int(round(secs * FPS)); cd = bpy.data.cameras.new(f"Cam_{name}"); cd.lens = lens; cd.sensor_width = 36
    cd.clip_start = 0.05; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(f"Cam_{name}", cd); CAMS.objects.link(cam); cam.rotation_mode = "XYZ"
    starts, t = [], LEAD
    for k in lines: starts.append(round(t, 3)); t += VO[k] + GAP
    for k in range(n):
        tt = ease(k / (n - 1)); p = L3(*path, tt); tg = L3(*look, tt); d = tg - p
        yaw = math.atan2(d.y, d.x) - math.pi / 2; pitch = math.atan2(d.z, math.hypot(d.x, d.y))
        cam.location = p; cam.rotation_euler = (math.pi / 2, 0, yaw)                     # level: verticals vertical
        cd.shift_y = max(-0.35, min(0.35, lens * math.tan(pitch) / 36))              # frame up/down with lens shift
        cd.dof.focus_distance = max(1.0, d.length * 0.92)
        cam.keyframe_insert("location", frame=f0 + k); cam.keyframe_insert("rotation_euler", frame=f0 + k)
        cd.keyframe_insert("shift_y", frame=f0 + k); cd.dof.keyframe_insert("focus_distance", frame=f0 + k)
    m = sc.timeline_markers.new(name, frame=f0); m.camera = cam
    shots.append({"name": name, "kind": "move", "start": f0, "end": f0 + n - 1, "fps": FPS, "cam": cam, "pins_of": list(pins),
                  "lines": lines, "starts": starts, "mode": mode})
    f0 += n
sc.frame_start, sc.frame_end = 1, f0 - 1
for c in bpy.data.actions:
    for fc in getattr(c, "fcurves", []):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# per-shot visibility: the regular way, the x-ray (ceiling, raft and trims off; pipes inside on), the normal salon
YARD_MEP = [o for o in MEPC.objects if not o.name.startswith("Inst_Cassette")]
CEIL = [o for o in ARCH.objects if o.name.startswith(("Ceiling_False", "Ceiling_Gap", "Downlight_Trim", "Downlight_Lens"))] + RAFT
GROUPS = {"reg_on": list(REG.objects), "reg_off": YARD_MEP, "xray_on": list(XRAY_C.objects), "xray_off": CEIL,
          "floor_on": list(FH_C.objects), "floor_off": [bpy.data.objects["Floor_Slab"]]}


def vis(o, frame, hidden):
    o.hide_render = hidden; o.keyframe_insert("hide_render", frame=frame)


for s in shots:
    m = s["mode"]
    for o in GROUPS["reg_on"]: vis(o, s["start"], m != "reg")
    for o in GROUPS["reg_off"]: vis(o, s["start"], m == "reg")
    for o in GROUPS["xray_on"]: vis(o, s["start"], m != "xray")
    for o in GROUPS["xray_off"]: vis(o, s["start"], m == "xray")
    for o in GROUPS["floor_on"]: vis(o, s["start"], m != "floor")
    for o in GROUPS["floor_off"]: vis(o, s["start"], m == "floor")
for o in set(sum(GROUPS.values(), [])):
    ad = o.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

RES = os.environ.get("SET_RES", "1280x720")
sc.render.resolution_x, sc.render.resolution_y = map(int, RES.split("x")); sc.render.resolution_percentage = 100
from bpy_extras.object_utils import world_to_camera_view   # noqa: E402

for s in shots:      # 2D pins EVERY frame, sub-pixel (rule: tracked graphics move with the picture)
    s["pins"] = {}
    for nm in s["pins_of"]:
        o = bpy.data.objects[nm]; tr = []
        for f in range(s["start"], s["end"] + 1):
            sc.frame_set(f); sc.camera = s["cam"]
            if o.type == "EMPTY" and not o.instance_collection: c = o.matrix_world.translation.copy()
            else:
                a, b = V2.inst_aabb(o); c = Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z if "Cassette" in nm else b.z))
            v = world_to_camera_view(sc, s["cam"], c); tr.append([round(v.x * sc.render.resolution_x, 2), round((1 - v.y) * sc.render.resolution_y, 2), round(v.z, 2)])
        s["pins"][nm] = tr

# ---------------------------------------------------------------- checks: layout, semantic, subject in frame + unblocked
lay = V2.layout_check(sc); sem = V2.semantic_check(sc)
ISSUES += [i for i in lay if "Inst_AVITOR" not in i and "Inst_Reg_" not in i] + sem   # the regular way is never on screen with AVITOR
for s in shots:
    if not s["pins_of"] or s["name"] in ("yard_reg", "capture", "pipes_out", "safe", "safe2", "floor", "tank", "cas_air"): continue
    for nm_ in s["pins_of"]:
      o = bpy.data.objects[nm_]
      for f in range(s["start"], s["end"] + 1, 15):
        sc.frame_set(f); a, b = V2.inst_aabb(o)
        for c in ((a.x, a.y, a.z), (b.x, b.y, b.z), (a.x, b.y, a.z), (b.x, a.y, b.z)):
            v = world_to_camera_view(sc, s["cam"], Vector(c))
            if not (0.03 < v.x < 0.97 and 0.03 < v.y < 0.97): ISSUES.append(f"FRAME {s['name']} f{f}: {o.name} leaves the frame"); break
print(f"V4 CHECKS: {len(ISSUES)} issue(s)"); [print("  " + i) for i in ISSUES]

sc.frame_set(1)
out = os.environ.get("SET_BLEND", "/tmp/set_salon.blend"); os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
if os.environ.get("PREVIS"):
    pv = os.environ["PREVIS"]; os.makedirs(pv, exist_ok=True)
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in os.environ.get("PREVIS_RES", "640x360").split("x"))
    cy.samples = int(os.environ.get("PREVIS_SPP", "12")); sc.render.use_motion_blur = False
    sc.render.image_settings.file_format = "JPEG"
    only = os.environ.get("ONLY")
    for s in shots:
        if only and s["name"] not in only.split(","): continue
        for tag, f in [x for x in (("a", s["start"]), ("b", (s["start"] + s["end"]) // 2), ("c", s["end"])) if x[0] in os.environ.get("PREVIS_TAGS", "abc")]:
            sc.frame_set(f); sc.camera = s["cam"]; sc.render.filepath = f"{pv}/{s['name']}_{tag}.jpg"
            bpy.ops.render.render(write_still=True)
    print("PREVIS DONE", pv)
json.dump([{k: v for k, v in s.items() if k != "cam"} for s in shots], open(os.path.join(os.path.dirname(out) or ".", "shots.json"), "w"))
if ISSUES and os.environ.get("ALLOW_ISSUES") != "1": raise SystemExit(f"PREFLIGHT FAILED: {len(ISSUES)} issue(s)")
if os.environ.get("NO_SAVE") != "1":
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print(f"V4 BUILT {out} frames 1-{f0 - 1} ({len(shots)} shots, {(f0 - 1) / FPS:.1f} s)")
for s_ in shots: print("SHOT", s_["name"], s_["start"], s_["end"], round((s_["end"] - s_["start"] + 1) / FPS, 1))
