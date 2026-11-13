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
RD = lib("reception_desk", "STD_reception_desk__fluted_timber", "Lib_Reception")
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
for i, x in enumerate((2.4, 4.0, 5.6)):
    place(BW, f"Inst_Backwash_{i}", (x, D - 0.6, 0), 0, ("y+", D))
place(RD, "Inst_ReceptionDesk", (6.2, 1.9, 0), 0)
place(RS, "Inst_RetailShelf_0", (W - 0.3, 1.1, 0), -90, ("x+", W))
place(MT, "Inst_Manicure", (1.7, 1.55, 0), 0)
place(PC, "Inst_Pedicure_0", (0.75, 2.45, 0), 0)
CASSETTES = [(2.4, 4.2), (5.6, 4.2), (2.4, 7.4), (5.6, 7.4), (4.0, 10.6)]
for i, (x, y) in enumerate(CASSETTES):
    B.instance_collection(MEPC, CAS, f"Inst_Cassette_{i + 1}", (x, y, H_CEIL), rot_z=0.0)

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
B.instance_collection(FURN, backbar, "Inst_Backbar", (1.05, D - 0.35, V2.drop_z(sc, 1.05, D - 0.35, 1.2)), rot_z=0.0)
FILL = [("potted_plant_01", 0.45, 0.45, 20), ("potted_plant_02", W - 0.5, 9.2, 0), ("potted_plant_01", 0.5, 9.2, 140),
        ("potted_plant_04", 7.0, 1.75, 0), ("potted_plant_02", 7.45, D - 0.5, 0), ("wicker_basket_01", 1.6, D - 0.4, 0)]
for k, (ident, x, y, rz) in enumerate(FILL):
    z = V2.drop_z(sc, x, y, 2.5 if ident != "potted_plant_04" else 1.3)
    B.instance_collection(FURN, V2.load_lib(B, ident), f"Inst_{ident}_{k}", (x, y, z), rot_z=math.radians(rz))
for k, (ident, loc, rot) in enumerate((("hanging_picture_frame_02", (4.0, D - 0.015, 1.85), (0, 0, 0)),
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
box("Yard_Canopy", (3.85, Y0 - 0.02, 3.20), (6.45, Y0 + 0.75, 3.32), MAT["pad"], ARCH)                  # rain canopy over the riser
bpy.context.view_layer.update()
mep.reset(); mep.BEND.update(style.MEP_BEND); mep.FLOOR_Z = 0.0; mep.SLAB_Z = 3.20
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
if os.environ.get("PORTS_ONLY"):
    for k in mep.PORTS: print("PORT", k, tuple(round(c, 3) for c in mep.PORTS[k]["p"]), tuple(mep.PORTS[k]["d"]))
    raise SystemExit(0)
WALL_Y = Y0 + 0.13             # pipes run 0.13 m off the rear facade
Z_IN = 3.05                    # into the plenum: above the false ceiling (2.83), under the slab (3.40)
X = {"chw_supply": 4.25, "chw_return": 4.40, "hw_supply": 4.55, "hw_return": 4.70}   # 150 mm pitch, nearest-first turns
cold = {f: style.jacket_material("cold", f) for f in ("S", "R")}
hot = {f: style.jacket_material("hot", f) for f in ("S", "R")}
ENTRY = {"chw_supply": 4.25, "chw_return": 4.40, "dhw_return": 4.55, "dhw_supply": 4.70}
for k, x in ENTRY.items(): mep.port(f"IN_{k}", (x, D - 0.25, Z_IN), (0, 1, 0), kind="wall")


def leave(k):                    # AVITOR port -> east to its own x -> back to the wall line
    p = P[k]; return [p, (X[k], p.y, p.z), (X[k], WALL_Y, p.z)]


for k, fl in (("chw_supply", "S"), ("chw_return", "R")):          # CHW: up the wall, through the one entry
    mep.run(MEPC, f"CHW_{fl}", "cold", fl, leave(k) + [(X[k], WALL_Y, Z_IN), (X[k], D - 0.25, Z_IN)],
            style.R["cold"], f"AV_{k}", f"IN_{k}", cold[fl])
ti, to = T["heat_in"], T["heat_out"]; Y2 = WALL_Y + 0.15                 # heat loop: a low pair along the wall
mep.run(MEPC, "HEAT_S", "hot", "S", leave("hw_supply") + [(ti.x, WALL_Y, P["hw_supply"].z), (ti.x, WALL_Y, ti.z), ti],
        style.R["hot"], "AV_hw_supply", "TK_heat_in", hot["S"])
pr = P["hw_return"]
mep.run(MEPC, "HEAT_R", "hot", "R", [pr, (X["hw_return"], pr.y, pr.z), (X["hw_return"], Y2, pr.z), (to.x, Y2, to.z), to],
        style.R["hot"], "AV_hw_return", "TK_heat_out", hot["R"])
ts, tr = T["hw_supply"], T["hw_return"]; dr = mep.PORTS["TK_hw_return"]["d"]; q = tr + dr * 0.25
mep.run(MEPC, "DHW_S", "hot", "S", [ts, (ts.x, ts.y, 2.45), (ts.x, WALL_Y, 2.45), (ENTRY["dhw_supply"], WALL_Y, 2.45),
                                     (ENTRY["dhw_supply"], WALL_Y, Z_IN), (ENTRY["dhw_supply"], D - 0.25, Z_IN)],
        style.R["hot"], "TK_hw_supply", "IN_dhw_supply", hot["S"])
mep.run(MEPC, "DHW_R", "hot", "R", [tr, (q.x, q.y, tr.z), (q.x, WALL_Y, tr.z), (q.x, WALL_Y, 2.30), (ENTRY["dhw_return"], WALL_Y, 2.30),
                                     (ENTRY["dhw_return"], WALL_Y, Z_IN), (ENTRY["dhw_return"], D - 0.25, Z_IN)],
        style.R["hot"], "TK_hw_return", "IN_dhw_return", hot["R"])
mep.wall_sleeves(MEPC)
style.match_mep_supports(mep)
# the ONE wall entry: a galvanised frame around the four pipes, fire-stopped
x0, x1 = min(ENTRY.values()) - 0.11, max(ENTRY.values()) + 0.11
box("Wall_Entry_Frame", (x0, Y0 - 0.01, Z_IN - 0.11), (x1, Y0 + 0.035, Z_IN + 0.11), MAT["steel"], MEPC)
for e in mep.check(): ISSUES.append("MEP " + e)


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
DOWN = [(x, y) for y in (2.6, 5.6, 8.6, 11.4) for x in (1.3, 4.0, 6.7)] + [(4.0, 4.1), (4.0, 7.1)]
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
cy.use_light_tree = True; cy.samples = 48; cy.adaptive_threshold = 0.02; cy.use_denoising = True
cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"; cy.denoising_prefilter = "ACCURATE"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5          # 180 degrees at 30 fps = 1/60 s
sc.render.fps = FPS


# ---------------------------------------------------------------- the five shots (30 s at 30 fps; the edit makes 60)
def ease(t): return t * t * (3 - 2 * t)
def L3(a, b, t): return Vector(a).lerp(Vector(b), t)


SHOTS = [  # name, seconds, lens, f-stop, (from, to), look (from, to), focus point, subject for pins
    ("aisle", 6.5, 24, 5.6, ((4.25, 0.50, 1.55), (4.00, 2.80, 1.55)), ((3.80, 11.5, 1.40), (3.85, 11.5, 1.40)), (4.0, 7.5, 1.2), None),
    ("stations", 6.0, 35, 5.6, ((3.75, 3.10, 1.40), (3.75, 6.70, 1.40)), ((0.2, 4.90, 1.30), (0.2, 8.50, 1.30)), None, None),
    ("cassette", 5.0, 35, 5.6, ((2.55, 4.95, 1.50), (2.80, 5.10, 1.50)), ((5.6, 7.4, 2.38), (5.6, 7.4, 2.38)), (5.6, 7.4, 2.7), "Inst_Cassette_4"),
    ("wash", 5.5, 35, 5.6, ((5.55, 7.30, 1.45), (5.05, 8.35, 1.45)), ((3.7, D, 1.05), (3.6, D, 1.05)), (4.0, D - 0.6, 1.0), None),
    ("avitor", 7.0, 35, 4.0, ((6.40, Y0 + 5.95, 1.40), (5.20, Y0 + 6.05, 1.40)), ((4.30, Y0 + 0.9, 1.20), (4.30, Y0 + 0.9, 1.20)), (3.2, Y0 + 0.77, 1.0), "Inst_AVITOR_8TR"),
]
shots, f0 = [], 1
for name, secs, lens, fstop, path, look, focus, pin in SHOTS:
    n = int(round(secs * FPS)); cd = bpy.data.cameras.new(f"Cam_{name}"); cd.lens = lens; cd.sensor_width = 36
    cd.clip_start = 0.05; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(f"Cam_{name}", cd); CAMS.objects.link(cam); cam.rotation_mode = "XYZ"
    if focus:
        fe = bpy.data.objects.new(f"Focus_{name}", None); fe.location = focus; CAMS.objects.link(fe); cd.dof.focus_object = fe
    for k in range(n):
        t = ease(k / (n - 1)); p = L3(*path, t); tg = L3(*look, t); d = tg - p
        yaw = math.atan2(d.y, d.x) - math.pi / 2; pitch = math.atan2(d.z, math.hypot(d.x, d.y))
        cam.location = p; cam.rotation_euler = (math.pi / 2, 0, yaw)                     # level: verticals vertical
        cd.shift_y = max(-0.35, min(0.35, lens * math.tan(pitch) / 36))              # frame up/down with lens shift
        if not focus: cd.dof.focus_distance = max(1.0, d.length * 0.85)
        cam.keyframe_insert("location", frame=f0 + k); cam.keyframe_insert("rotation_euler", frame=f0 + k)
        cd.keyframe_insert("shift_y", frame=f0 + k)
        if not focus: cd.dof.keyframe_insert("focus_distance", frame=f0 + k)
    m = sc.timeline_markers.new(name, frame=f0); m.camera = cam
    shots.append({"name": name, "kind": "move", "start": f0, "end": f0 + n - 1, "fps": FPS, "cam": cam, "pins_of": [pin] if pin else []})
    f0 += n
sc.frame_start, sc.frame_end = 1, f0 - 1
for c in bpy.data.actions:
    for fc in getattr(c, "fcurves", []):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

RES = os.environ.get("SET_RES", "1280x720")
sc.render.resolution_x, sc.render.resolution_y = map(int, RES.split("x")); sc.render.resolution_percentage = 100
from bpy_extras.object_utils import world_to_camera_view   # noqa: E402

for s in shots:      # 2D pins EVERY frame, sub-pixel (rule: tracked graphics move with the picture)
    s["pins"] = {}
    for nm in s["pins_of"]:
        o = bpy.data.objects[nm]; tr = []
        for f in range(s["start"], s["end"] + 1):
            sc.frame_set(f); sc.camera = s["cam"]; a, b = V2.inst_aabb(o)
            c = Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z if "Cassette" in nm else b.z))
            v = world_to_camera_view(sc, s["cam"], c); tr.append([round(v.x * sc.render.resolution_x, 2), round((1 - v.y) * sc.render.resolution_y, 2), round(v.z, 2)])
        s["pins"][nm] = tr

# ---------------------------------------------------------------- checks: layout, semantic, subject in frame + unblocked
lay = V2.layout_check(sc); sem = V2.semantic_check(sc)
ISSUES += [i for i in lay if "Inst_AVITOR" not in i] + sem
for s in shots:
    if not s["pins_of"]: continue
    o = bpy.data.objects[s["pins_of"][0]]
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
        for tag, f in (("a", s["start"]), ("b", (s["start"] + s["end"]) // 2), ("c", s["end"]))[: int(os.environ.get("PREVIS_N", "3"))]:
            sc.frame_set(f); sc.camera = s["cam"]; sc.render.filepath = f"{pv}/{s['name']}_{tag}.jpg"
            bpy.ops.render.render(write_still=True)
    print("PREVIS DONE", pv)
json.dump([{k: v for k, v in s.items() if k != "cam"} for s in shots], open(os.path.join(os.path.dirname(out) or ".", "shots.json"), "w"))
if ISSUES and os.environ.get("ALLOW_ISSUES") != "1": raise SystemExit(f"PREFLIGHT FAILED: {len(ISSUES)} issue(s)")
if os.environ.get("NO_SAVE") != "1":
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print(f"V4 BUILT {out} frames 1-{f0 - 1} ({len(shots)} shots, {(f0 - 1) / FPS:.1f} s)")
