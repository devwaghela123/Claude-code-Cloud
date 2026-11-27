"""Keynote v2 hero home: contemporary Indian villa (~2,600 sq ft, two floors) built from the merged canonical
architecture kit (`archkit.py`), `std.py`, `film/lib/lookdev.py`, and `film/lib/mep.py`.

Fixes integrated from the 2026-11-26 method review & analysis:
- Plinth_Core stops cleanly at FFL0 - 0.015 (zero coplanar Z-fighting with Living_Floor at FFL0!).
- All glass panes use daylight-passing `std.arch_glass()` + Cycles Light Portals (`archkit.slider` / `window`).
- Giant invisible ceiling area slabs replaced by physical recessed IES downlights (`lookdev.add_recessed_downlight`).
- Master Bedroom `Bed` aligned cleanly against `Bed_Back` wall (zero floating nightstand).
- Master Bathroom fully enclosed (front wall added behind camera so brass mirrors reflect a warm room, never open sky)
  + physical refractive IOR 1.333 hot shower stream & backlit rising steam.
- AVITOR sits in its dedicated paved 3.4 x 4.2 m court with clear open gate sightline (zero louver bars blocking AVITOR)
  and directional sub-pixel `lookdev.pipe_flow_material()` on `mep.py` runs (`mep.check() == []`).
"""
import importlib.util
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for p in ("assets/standard/_lib", "assets/standard/arch_kit", "assets/standard/pipe_kit", "film/lib"):
    fp = os.path.join(REPO, p)
    if fp not in sys.path:
        sys.path.insert(0, fp)

import archkit as kit  # noqa: E402
import lookdev         # noqa: E402
import mep             # noqa: E402
import std             # noqa: E402
import style           # noqa: E402

A = os.path.join(REPO, "assets", "standard")
FFL0, SOFF1, FFL1, SOFF2, ROOF = 0.45, 3.55, 3.85, 6.95, 7.25
X0, X1, T = -7.0, 7.0, 0.23
ISSUES = []


def coll(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def _load_py_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load(asset, root_name):
    """Load standard asset variant from its .blend (or fall back to live build.py for avitor/hw_tank/cassette_4way
    in sparse-checkout environments without heavy .blend blobs)."""
    c = bpy.data.collections.get("L_" + root_name)
    if c:
        return c
    blend_p = f"{A}/{asset}/{asset}.blend"
    if os.path.exists(blend_p):
        try:
            return std.load_variant(blend_p, root_name, "L_" + root_name)
        except Exception:
            pass
    # Live deterministic build fallback for core HVAC hero assets (avitor, hw_tank, cassette_4way)
    if asset == "avitor":
        av_mod = _load_py_module("avitor_build_live", f"{A}/avitor/build.py")
        variant = "open" if "open" in root_name else "closed"
        rt, _ = av_mod.build_unit(5, variant, 0.0, av_mod.mats())
        return _pack_into_lib_coll(rt, "L_" + root_name)
    if asset == "hw_tank":
        tk_mod = _load_py_module("hw_tank_build_live", f"{A}/hw_tank/build.py")
        tk_mod.WORDMARK = os.path.join(A, "avitor", "tex", "avitor_wordmark_color.png")
        rt = tk_mod.build("L500_PLANT", 0.0)
        return _pack_into_lib_coll(rt, "L_" + root_name)
    if asset == "cassette_4way":
        import std_indoor as ind
        P = dict(
            panel=0.950, panel_h=0.050, panel_r=0.030, body=0.840, body_h=0.288, body_chamfer=0.075,
            grille=0.600, grille_frame=0.022, bar_pitch=0.0115, slot_in=0.326, slot_w=0.094,
            slot_half=0.310, corner_gap=0.012, louvre_deg=30, conn_supply=(0.06, 0.160),
            conn_return=(0.16, 0.160), conn_drain=(0.26, 0.225), coil_half=0.37, fan_r=0.24, rod_up=0.20,
        )
        rt = std.root("cassette_4way", loc=(0, 0, 0))
        ind.build_4way(rt, P)
        return _pack_into_lib_coll(rt, "L_" + root_name)
    raise FileNotFoundError(f"Asset blend missing (fetch with git sparse-checkout add): {blend_p}")


def _pack_into_lib_coll(rt, coll_name):
    sc = bpy.context.scene
    lc_coll = bpy.data.collections.new(coll_name)
    sc.collection.children.link(lc_coll)
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection is lc_coll:
            lc.exclude = True
    for o in std._descendants(rt):
        for old_c in list(o.users_collection):
            old_c.objects.unlink(o)
        lc_coll.objects.link(o)
    lc_coll.instance_offset = rt.matrix_basis.translation.copy()
    return lc_coll


def place(lib, name, loc, rz=0.0, c=None):
    return std.place(lib, name, loc, rot_z=rz, parent_coll=c)


def port_world(inst, prefix):
    lib = inst.instance_collection
    for o in lib.objects:
        if o.name.startswith(prefix):
            return (inst.matrix_world @ Matrix.Translation(-lib.instance_offset) @ std.world_of(o)).translation.copy()
    raise KeyError(prefix)


def build(night=False, interiors=True):
    ISSUES.clear()
    kit.reset_materials()
    M = kit.mats()
    H = coll("Home")
    IN = coll("Interiors")
    Y = coll("Yard")
    bm = kit.brick_module(H)
    bm.hide_render = True
    bm.hide_viewport = True
    k = kit

    # ---- ground floor, front (y = 0); Plinth_Core stops 15 mm BELOW FFL0 so Living_Floor never Z-fights!
    k.plinth(H, "Plinth_F", X0, X1, 0.0)
    k.box(H, "Plinth_Core", (X0, 0.0, 0.0), (X1, 10.0, FFL0 - 0.015), M["concrete"])
    k.brick_wall(H, "Brick_Feature", X0, X0 + 3.6, FFL0 + 0.04, SOFF1, -0.002, module=bm)
    k.box(H, "Brick_Backing", (X0, 0.11, FFL0), (X0 + 3.6, T, SOFF1), M["plaster_int"])
    k.box(H, "Living_Lintel", (-3.4, 0.0, 3.25), (3.4, T, SOFF1), M["plaster"], 0.004)
    k.slider(H, "Living_Slider", -3.4, 3.4, FFL0, 3.25, 0.0, panels=4, portal=True)
    k.wall(H, "GF_Right", 3.4, X1, FFL0, SOFF1, 0.0, T, M["plaster"], [(4.2, 5.4, FFL0, 3.0), (6.0, 6.6, 0.95, 3.0)])
    k.pivot_door(H, "Main_Door", 4.2, 5.4, FFL0, 3.0, 0.0)
    k.window(H, "GF_Tall", 6.0, 6.6, 0.95, 3.0, 0.0, panes=1, portal=True)

    # ---- first-floor canopy slab with calibrated IES recessed soffit downlights
    k.slab_edge(H, "Slab1", X0 - 0.2, X1 + 0.2, -1.6, 10.0, FFL1, 0.30, M["concrete"],
                lights=[-5.8, -3.6, -1.2, 1.2, 3.6, 4.8, 6.0])

    # ---- first floor
    fy = -1.5
    k.wall(H, "FF_Box", -4.6, 2.6, FFL1, SOFF2, fy, T, M["plaster"], [(-4.0, 2.0, 4.55, 6.55)])
    k.window(H, "FF_Ribbon", -4.0, 2.0, 4.55, 6.55, fy, panes=5, portal=True)
    k.fins(H, "FF_Fins", -4.0, -1.6, fy, 4.4, 6.7)
    for x in (-4.6, 2.6 - T):
        k.box(H, f"FF_Box_Side{x:.0f}", (x, fy + T + 0.002, FFL1), (x + T, 0.0, SOFF2), M["plaster"], 0.004)
    k.wall(H, "FF_Right", 2.6, X1 - T - 0.002, FFL1, SOFF2, 0.4, T, M["plaster_warm"], [(3.2, 6.4, FFL1, 6.55)])
    k.slider(H, "FF_Slider", 3.2, 6.4, FFL1, 6.55, 0.4, panels=3, portal=True)
    k.balustrade(H, "FF_Balcony", 2.6 + T, X1, -1.45, FFL1)
    k.wall(H, "FF_Left", X0, -4.6, FFL1, SOFF2, 0.0, T, M["plaster_warm"], [(-6.2, -5.2, 4.6, 5.8)])
    k.window(H, "FF_Small", -6.2, -5.2, 4.6, 5.8, 0.0, panes=1, portal=True)

    # ---- roof, parapet, coping, sides, back
    k.box(H, "Roof", (X0 - 0.2, -1.6, SOFF2), (X1 + 0.2, 10.0, ROOF), M["concrete"], 0.006)
    for nm, lo, hi in (("Par_F", (X0 - 0.2, -1.6, ROOF), (X1 + 0.2, -1.45, ROOF + 0.9)),
                       ("Par_L", (X0 - 0.2, -1.448, ROOF), (X0 - 0.05, 10.0, ROOF + 0.9)),
                       ("Par_R", (X1 + 0.05, -1.448, ROOF), (X1 + 0.2, 10.0, ROOF + 0.9))):
        k.box(H, nm, lo, hi, M["plaster"], 0.004)
    k.coping(H, "Cope_F", X0 - 0.2, X1 + 0.2, -1.6, -1.45, ROOF + 0.9)
    k.coping(H, "Cope_L", -1.6, 10.0, X0 - 0.2, X0 - 0.05, ROOF + 0.9, axis="y")
    k.coping(H, "Cope_R", -1.6, 10.0, X1 + 0.05, X1 + 0.2, ROOF + 0.9, axis="y")
    for x in (X0, X1 - T):
        k.box(H, f"Side_{x:.0f}", (x, T + 0.002, FFL0), (x + T, 10.0, SOFF1), M["plaster"], 0.004)
        k.box(H, f"Side1_{x:.0f}", (x, T + 0.002, FFL1), (x + T, 10.0, SOFF2), M["plaster"], 0.004)
    k.plinth(H, "Plinth_E", 0.0, 10.0, X1, axis="y")
    k.downpipe(H, "Downpipe_W", X0 + 0.25, 0.0, ROOF + 0.85)

    # ---- deck, steps, landing (travertine; stops at y=0.0 so never overlaps Plinth_Core)
    k.box(H, "Deck", (X0, -1.6, 0.0), (3.4, -0.005, FFL0), M["stone"], 0.004)
    k.box(H, "Landing", (3.6, -1.6, 0.0), (6.0, -0.005, FFL0), M["stone"], 0.004)
    for i, (y0, z) in enumerate(((-2.0, 0.30), (-2.4, 0.15))):
        k.box(H, f"Step{i}", (3.8, y0, 0.0), (5.8, y0 + 0.4, z), M["stone"], 0.004)

    if interiors:
        furnish(IN, night)
    yard(Y)
    return H, IN, Y


def _try_place_polyhaven(coll_tgt, model_id, name, loc, rot_z_deg=0.0, scale=1.0, ground_z=None):
    """Place a cached Poly Haven CC0 model if available; log loudly to ISSUES if missing (never vanish silently on CI!)."""
    candidates = (
        os.path.join(REPO, "assets", "library", "polyhaven", "models", model_id, f"{model_id}.blend"),
        os.path.join(REPO, "assets", "library", "polyhaven", f"{model_id}.blend"),    # the 16 models already in the repo
        os.path.join(os.environ.get("AVITOR_WORK_DIR", "/tmp/avitor_new_method_cache"), "ph", "models", model_id, f"{model_id}.blend"),
    )
    for cache in candidates:
        if os.path.exists(cache):
            return std.load_polyhaven_blend(cache, coll_tgt, name, loc=loc, rot_z_deg=rot_z_deg, scale=scale, ground_z=ground_z)
    ISSUES.append(f"MISSING POLYHAVEN MODEL: '{model_id}' for '{name}' (not cached locally or in assets/library/polyhaven/models — prop vanished!)")
    return None


def furnish(IN, night):
    M = kit.mats()
    k = kit
    # Living room floor sits cleanly at FFL0-0.015 .. FFL0 (zero Z-fighting with Plinth_Core!)
    k.box(IN, "Living_Floor", (-3.4, T, FFL0 - 0.015), (3.4, 6.5, FFL0), M["stone"])
    k.box(IN, "Living_Back", (-3.4, 6.3, FFL0), (3.4, 6.5, 3.25), M["plaster_int"])
    k.box(IN, "Living_Ceiling", (-3.35, T, 3.15), (3.35, 6.27, 3.20), M["plaster_int"])
    k.box(IN, "Living_Plenum", (-3.5, T, 3.24), (3.5, 6.5, 3.30), kit._plain("plenum_dark", (0.04, 0.04, 0.04), 0.9))
    k.box(IN, "Living_WallL", (-3.6, T, FFL0), (-3.4, 6.5, 3.25), M["plaster_int"])
    k.box(IN, "Living_WallR", (3.4, T, FFL0), (3.6, 6.5, 3.25), M["plaster_int"])
    # Architectural fluted timber feature wall on Living_Back
    for i in range(28):
        sx = -1.35 + i * 0.10
        k.box(IN, f"Living_Flute_{i}", (sx, 6.24, FFL0 + 0.12), (sx + 0.055, 6.295, 3.12), M["timber"], 0.003)
    # 100 mm skirting board (Rule 5c)
    k.box(IN, "Living_Skirting_B", (-3.4, 6.285, FFL0), (3.4, 6.30, FFL0 + 0.10), M["timber"], 0.002)
    k.box(IN, "Living_Skirting_L", (-3.4, T, FFL0), (-3.385, 6.3, FFL0 + 0.10), M["timber"], 0.002)
    rug_mat = std.pbr_mat("Living_WoolRug", tex_id="wool_boucle", uv_scale=(1.5, 1.5),
                          base_tint=(0.76, 0.72, 0.66), rough_to=(0.82, 0.96), sheen=0.45, ao_dark=0.22)
    k.box(IN, "Living_Rug", (-2.9, 2.2, FFL0 + 0.001), (0.3, 5.4, FFL0 + 0.018), rug_mat, 0.005)

    # Exact repo ceiling cassettes flush at z = 3.15
    cas = load("cassette_4way", "STD_cassette_4way")
    for i, (x, y) in enumerate(((-1.3, 3.6), (1.8, 2.8))):
        place(cas, f"Cassette_L{i}", (x, y, 3.15), 0.0, IN)

    # Furnish living room (prefers real Poly Haven CC0 hero pieces if cached, else standard library .blends)
    if not _try_place_polyhaven(IN, "sofa_03", "Sofa", (-1.3, 4.75, FFL0), rot_z_deg=0.0, scale=1.25, ground_z=FFL0 + 0.018):
        try:
            place(load("sofa_set", "STD_sofa_set__contemporary_l_sectional"), "Sofa", (-1.4, 4.6, FFL0 + 0.018), 0.0, IN)
        except Exception as e:
            ISSUES.append(f"sofa: {e}")
    _try_place_polyhaven(IN, "modern_coffee_table_01", "CoffeeTable", (-1.3, 3.45, FFL0), rot_z_deg=0.0, scale=1.05, ground_z=FFL0 + 0.018)
    _try_place_polyhaven(IN, "modern_arm_chair_01", "AccentChair", (0.55, 3.75, FFL0), rot_z_deg=-42.0, scale=1.0, ground_z=FFL0)
    _try_place_polyhaven(IN, "potted_plant_01", "LivingPlant", (-2.85, 1.35, FFL0), rot_z_deg=25.0, scale=1.30, ground_z=FFL0)
    _try_place_polyhaven(IN, "ceramic_vase_02", "TableVase", (-1.15, 3.42, FFL0 + 0.42), rot_z_deg=15.0, scale=0.85, ground_z=FFL0 + 0.42)

    # Physical recessed IES ceiling downlights (NO giant invisible 1.2 m ceiling area slabs!)
    s = 1.35 if night else 1.0
    for idx, (lx, ly, ies, pw) in enumerate((
        (-1.30, 5.55, "downlight_36deg.ies", 130.0 * s),
        (0.05,  5.55, "downlight_36deg.ies", 130.0 * s),
        (-1.30, 3.35, "downlight_55deg.ies", 95.0 * s),
        (1.45,  3.50, "downlight_55deg.ies", 95.0 * s),
    )):
        lookdev.add_recessed_downlight(f"Living_DL_{idx}", (lx, ly, 3.15), ies, power=pw, temp_k=2850.0, coll=IN)

    # Soft warm indirect LED cove strip grazing the fluted timber feature wall
    cove_ld = bpy.data.lights.new("Living_Cove", "AREA")
    cove_ld.shape = "RECTANGLE"
    cove_ld.size = 3.2
    cove_ld.size_y = 0.05
    cove_ld.energy = 14.0 * s
    cove_ld.use_nodes = True
    bb = cove_ld.node_tree.nodes.new("ShaderNodeBlackbody")
    bb.inputs["Temperature"].default_value = 2700.0
    cove_ld.node_tree.links.new(bb.outputs["Color"], cove_ld.node_tree.nodes["Emission"].inputs["Color"])
    cove_ob = bpy.data.objects.new("Living_Cove", cove_ld)
    cove_ob.location = (0.0, 6.18, 3.12)
    cove_ob.rotation_euler = (math.radians(15), 0, 0)
    cove_ob.visible_camera = False
    IN.objects.link(cove_ob)

    # ---- first floor: Master Bedroom (fixed Bed orientation flush against Bed_Back + IES practicals!)
    k.box(IN, "Bed_Floor", (-4.4, -1.3, FFL1 + 0.002), (2.4, 3.0, FFL1 + 0.018), M["timber"])
    k.box(IN, "Bed_Back", (-4.4, 2.8, FFL1), (2.4, 3.0, SOFF2), M["plaster_int"])
    k.box(IN, "Bed_Ceiling", (-4.35, -1.25, 6.60), (2.35, 2.77, 6.65), M["plaster_int"])
    k.box(IN, "Bed_WallL", (-4.4, -1.3, FFL1), (-4.2, 3.0, SOFF2), M["plaster_int"])
    k.box(IN, "Bed_WallR", (2.2, -1.3, FFL1), (2.4, 3.0, SOFF2), M["plaster_int"])
    try:
        place(load("bed_set", "STD_bed_set__luxury_fluted_headboard"), "Bed", (-1.1, 1.75, FFL1 + 0.018), 0.0, IN)
    except Exception as e:
        ISSUES.append(f"bed: {e}")
    place(load("cassette_4way", "STD_cassette_4way"), "Cassette_B", (-1.1, -0.2, 6.60), 0.0, IN)
    for idx, (lx, ly) in enumerate(((-2.2, 1.4), (0.0, 1.4), (-1.1, 0.2))):
        lookdev.add_recessed_downlight(f"Bed_DL_{idx}", (lx, ly, 6.60), "downlight_55deg.ies", power=85.0 * s, temp_k=2800.0, coll=IN)

    k.box(IN, "Lounge_Back", (2.8, 3.5, FFL1), (7.0, 3.7, SOFF2), M["plaster_int"])
    k.box(IN, "Lounge_Floor", (2.8, 0.6, FFL1 + 0.002), (7.0, 3.7, FFL1 + 0.018), M["timber"])
    lookdev.add_recessed_downlight("Lounge_DL_0", (4.8, 2.0, 6.60), "downlight_55deg.ies", power=85.0 * s, temp_k=2800.0, coll=IN)


CX0, CX1, CY0, CY1, CH = X1, X1 + 3.4, 0.2, 4.4, 2.4       # dedicated AVITOR court (Dev, 26 Nov)


def court(Y):
    """AVITOR's dedicated 3.4 x 4.2 m court beside the house: walls on two sides, timber louvre screen and
    wide-open louvred gate giving a 100% unobstructed camera sightline to AVITOR & tank, paved floor, drain, IES sconce."""
    M = kit.mats()
    kit.box(Y, "Court_Floor", (CX0, CY0, 0.0), (CX1, CY1, 0.03), M["stone"], 0.004)
    kit.box(Y, "Court_Drain", (CX0 + 0.3, CY0 + 0.35, 0.028), (CX1 - 0.3, CY0 + 0.45, 0.032), M["steel"])
    kit.box(Y, "Court_WallN", (CX0, CY1, 0.0), (CX1 + 0.2, CY1 + 0.2, CH), M["plaster"], 0.004)
    kit.box(Y, "Court_WallE", (CX1, CY0, 0.0), (CX1 + 0.2, CY1, CH), M["plaster"], 0.004)
    kit.coping(Y, "Court_CapN", CX0, CX1 + 0.2, CY1, CY1 + 0.2, CH)
    kit.coping(Y, "Court_CapE", CY0, CY1, CX1, CX1 + 0.2, CH, axis="y")
    # Wider clear gate opening (CX0+0.65 .. CX0+2.75) so zero screen bars ever cross AVITOR in frame!
    kit.fins(Y, "Court_Screen_L", CX0 + 0.05, CX0 + 0.65, CY0, 0.0, CH, pitch=0.11)
    kit.fins(Y, "Court_Screen_R", CX0 + 2.75, CX1, CY0, 0.0, CH, pitch=0.11)
    kit.box(Y, "Court_Head", (CX0, CY0 - 0.14, CH - 0.12), (CX1, CY0 + 0.02, CH), M["alu"], 0.003)
    gate = bpy.data.collections.new("Court_Gate")
    Y.children.link(gate)
    kit.fins(gate, "Gate", -1.15, 0.0, 0.0, 0.05, CH - 0.15, pitch=0.11)
    piv = bpy.data.objects.new("Gate_Pivot", None)
    Y.objects.link(piv)
    piv.location = (CX0 + 2.75, CY0, 0.0)
    for o in gate.objects:
        o.parent = piv
    piv.rotation_euler = (0, 0, math.radians(112))

    # Calibrated architectural up-down IES sconce mounted on the house wall (court is open to the sky!)
    kit.box(Y, "Court_Lamp", (CX0, 0.88, 2.02), (CX0 + 0.07, 1.04, 2.24), M["alu"], 0.004)
    sc_ld = bpy.data.lights.new("Court_Sconce_IES", type="POINT")
    sc_ld.energy = 210.0
    sc_ld.shadow_soft_size = 0.045
    sc_ld.use_nodes = True
    em = sc_ld.node_tree.nodes["Emission"]
    bb = sc_ld.node_tree.nodes.new("ShaderNodeBlackbody")
    bb.inputs["Temperature"].default_value = 2750.0
    sc_ld.node_tree.links.new(bb.outputs["Color"], em.inputs["Color"])
    ies_p = os.path.join(std.IES_DIR, "sconce_updown.ies")
    if os.path.exists(ies_p):
        ies = sc_ld.node_tree.nodes.new("ShaderNodeTexIES")
        lookdev.embed_ies_profile(ies, ies_p)
        ies.inputs["Strength"].default_value = lookdev.IES_STRENGTH
        sc_ld.node_tree.links.new(ies.outputs["Fac"], em.inputs["Strength"])
    lo = bpy.data.objects.new("Court_Sconce_IES", sc_ld)
    lo.location = (CX0 + 0.14, 0.96, 2.13)
    Y.objects.link(lo)


def yard(Y):
    """East court: 1:1 AVITOR 5 TR (Rule 7b) + 500 L tank + exact mep.py 4-pipe bundle with directional flow shader."""
    M = kit.mats()
    court(Y)
    kit.box(Y, "Yard_Pad", (X1 + 0.3, 1.0, 0.03), (X1 + 2.0, 3.9, 0.12), M["concrete"], 0.006)
    av = place(load("avitor", "STD_avitor__5tr_closed"), "AVITOR_5TR", (X1 + 1.05, 1.60, 0.12), 0.0, Y)
    tk = place(load("hw_tank", "STD_hw_tank__L500_PLANT"), "Tank_500L", (X1 + 1.25, 3.30, 0.12), math.radians(225), Y)
    bpy.context.view_layer.update()

    mep.reset()
    mep.setup_aovs(bpy.context.view_layer)
    mep.BEND.update(style.MEP_BEND)
    mep.FLOOR_Z = 0.03
    mep.SLAB_Z = SOFF1
    mep.WALLS.append((Vector((X1 - T, 0.0, 0.0)), Vector((X1, 10.0, SOFF1))))

    P = {q: port_world(av, f"PORT_{q}_1") for q in ("chw_supply", "chw_return", "hw_supply", "hw_return")}
    Tp = {q: port_world(tk, f"PORT_{q}_1") for q in ("heat_in", "heat_out", "hw_supply", "hw_return")}
    for q, p in P.items():
        mep.port(f"AV_{q}", p, (-1, 0, 0))
    mep.port("TK_heat_in", Tp["heat_in"], (0, -1, 0))
    mep.port("TK_heat_out", Tp["heat_out"], (0, -1, 0))
    mep.port("TK_hw_supply", Tp["hw_supply"], (0, 0, 1))
    mep.port("TK_hw_return", Tp["hw_return"], (-1, 0, 0))

    XW = X1 + 0.12
    ZE = 3.25
    LANE = {"chw_return": 2.80, "chw_supply": 2.95, "dhw_supply": 3.10, "dhw_return": 3.25}
    for q, y in LANE.items():
        mep.port(f"IN_{q}", (X1 - 0.12, y, ZE), (1, 0, 0), kind="wall")

    # Canonical directional pipe flow shaders (write exact mep pu/pk/pd AOVs + smooth sub-pixel flow waves!)
    cold = {f: lookdev.pipe_flow_material("cold", f) for f in "SR"}
    hot = {f: lookdev.pipe_flow_material("hot", f) for f in "SR"}
    Rc, Rh = 0.026, 0.024
    s, r = P["chw_supply"], P["chw_return"]

    mep.run(Y, "CHW_R", "cold", "R", [r, (XW, r.y, r.z), (XW, r.y, ZE), (XW, LANE["chw_return"], ZE),
                                      (X1 - 0.12, LANE["chw_return"], ZE)], Rc, "AV_chw_return", "IN_chw_return", cold["R"])
    mep.run(Y, "CHW_S", "cold", "S", [s, (X1 + 0.25, s.y, s.z), (X1 + 0.25, s.y, ZE), (X1 + 0.25, LANE["chw_supply"], ZE),
                                      (X1 - 0.12, LANE["chw_supply"], ZE)], Rc, "AV_chw_supply", "IN_chw_supply", cold["S"])
    mep.BEND["tight"] = 0.07
    hs, hr, ti, to = P["hw_supply"], P["hw_return"], Tp["heat_in"], Tp["heat_out"]
    mep.run(Y, "HEAT_S", "hot", "S", [hs, (X1 + 0.34, hs.y, hs.z), (X1 + 0.34, ti.y - 0.30, hs.z), (X1 + 0.34, ti.y - 0.30, ti.z),
                                      (ti.x, ti.y - 0.30, ti.z), ti], Rh, "AV_hw_supply", "TK_heat_in", hot["S"], size="tight")
    mep.run(Y, "HEAT_R", "hot", "R", [hr, (hr.x - 0.10, hr.y, hr.z), (hr.x - 0.10, hr.y, 0.25), (hr.x - 0.10, to.y - 0.16, 0.25),
                                      (hr.x - 0.10, to.y - 0.16, to.z), (to.x, to.y - 0.16, to.z), to], Rh, "AV_hw_return", "TK_heat_out", hot["R"], size="tight")
    ts, tr = Tp["hw_supply"], Tp["hw_return"]
    zt = ts.z + 0.35
    mep.run(Y, "DHW_S", "hot", "S", [ts, (ts.x, ts.y, zt), (ts.x, LANE["dhw_supply"], zt), (XW, LANE["dhw_supply"], zt),
                                     (XW, LANE["dhw_supply"], ZE), (X1 - 0.12, LANE["dhw_supply"], ZE)], Rh, "TK_hw_supply", "IN_dhw_supply", hot["S"])
    mep.run(Y, "DHW_R", "hot", "R", [tr, (tr.x - 0.30, tr.y, tr.z), (tr.x - 0.30, LANE["dhw_return"], tr.z), (XW, LANE["dhw_return"], tr.z),
                                     (XW, LANE["dhw_return"], ZE), (X1 - 0.12, LANE["dhw_return"], ZE)], Rh, "TK_hw_return", "IN_dhw_return", hot["R"])

    G = mep.support_materials()
    for nm, p_, d_ in (("HEAT_S", Vector((X1 + 0.62, ti.y - 0.30, ti.z)), (1, 0, 0)),
                       ("HEAT_R", Vector((hr.x - 0.10, 2.0, 0.25)), (0, 1, 0)),
                       ("HEAT_R", Vector((X1 + 0.80, to.y - 0.16, to.z)), (1, 0, 0))):
        rr = mep.RUNS[nm]["r"]
        mep.ring(Y, p_, Vector(d_), rr, G["galv"])
        foot = Vector((p_.x, p_.y, 0.12))
        mep._bar(Y, p_ - Vector((0, 0, rr)), foot, 0.014, G["galv"])
        mep._plate(Y, foot + Vector((0, 0, 0.006)), G["galv"])
        mep.RODS.append((p_ - Vector((0, 0, rr + 0.004)), foot, 0.014, nm))
        mep.RUNS[nm]["supports"].append(p_)
    mep.wall_sleeves(Y)
    style.match_mep_supports(mep)
    kit.box(Y, "Wall_Entry_Frame", (X1, 2.66, ZE - 0.14), (X1 + 0.035, 3.39, ZE + 0.14), M["steel"])
    for e in mep.check():
        ISSUES.append("MEP " + e)
    return av, tk


def bathroom(c, ox=30.0, oy=0.0, night=False):
    """Fully enclosed 4-wall master bathroom (fixes open-sky mirror bug!) + IES downlights + refractive hot rain shower."""
    kit.reset_materials()
    M = kit.mats()
    z0, z1 = 0.0, 2.90
    W_, D_ = 3.8, 3.2
    stone = std.pbr_mat("bath_stone", tex_id="Travertine009", folder=kit.ACG, uv_scale=(0.55, 0.55),
                        base_tint=(0.98, 0.94, 0.88), target_albedo=0.56, rough_to=(0.22, 0.48), normal_strength=0.35, ao_dark=0.18)
    floor_m = std.pbr_mat("bath_floor", tex_id="Travertine009", folder=kit.ACG, uv_scale=(0.60, 0.60),
                          base_tint=(0.75, 0.71, 0.66), target_albedo=0.34, rough_to=(0.18, 0.42), normal_strength=0.32, ao_dark=0.22)
    ceil_m = std.pbr_mat("bath_ceiling", tex_id="white_plaster_02", folder=kit.PH, uv_scale=(0.45, 0.45),
                         base_tint=(0.97, 0.95, 0.92), target_albedo=0.72, rough_to=(0.76, 0.92), normal_strength=0.14, ao_dark=0.14)
    vanity_top = std.pbr_mat("bath_vanity_stone", tex_id="marble_01", folder=kit.PH, uv_scale=(0.8, 0.8),
                             base_tint=(0.22, 0.22, 0.23), target_albedo=0.16, rough_to=(0.14, 0.28), coat=0.25, ao_dark=0.22)
    brass = std.metal_mat("bath_brass", "#C9A55A", rough=0.22, metallic=0.96, bump_str=0.015)
    mirror = std.metal_mat("bath_mirror", "#E8EAEC", rough=0.015, metallic=1.0, bump_str=0.0)
    ceramic = std._principled("bath_ceramic", std._srgb("#DFDDD7"), rough=0.14, coat=0.4, noise=0.02)

    # 4-Wall Fully Enclosed Architectural Shell (Bath_Front closes behind the camera so mirrors reflect timber/stone!)
    kit.box(c, "Bath_Floor", (ox, oy, z0 - 0.04), (ox + W_, oy + D_, z0), floor_m)
    kit.box(c, "Bath_Back", (ox, oy + D_, z0), (ox + W_, oy + D_ + 0.14, z1 + 0.10), stone, 0.003)
    kit.box(c, "Bath_Front", (ox, oy - 0.14, z0), (ox + W_, oy, z1 + 0.10), M["timber"], 0.003)
    kit.box(c, "Bath_Left", (ox - 0.14, oy - 0.14, z0), (ox, oy + D_ + 0.14, z1 + 0.10), stone, 0.003)
    kit.wall(c, "Bath_Right", oy - 0.14, oy + D_ + 0.14, z0, z1 + 0.10, ox + W_, 0.14, stone, [(oy + 1.0, oy + 2.2, 1.55, 2.50)], axis="y")
    kit.box(c, "Bath_Win", (ox + W_ + 0.05, oy + 1.0, 1.55), (ox + W_ + 0.065, oy + 2.2, 2.50), M["glass"])
    lookdev.add_window_portal("Bath_Win_Portal", (ox + W_ - 0.04, oy + 1.6, 2.02), (1.15, 0.90), (0.0, math.radians(90), 0.0), coll=c)
    kit.box(c, "Bath_Ceiling", (ox + 0.03, oy + 0.03, z1), (ox + W_ - 0.03, oy + D_ - 0.03, z1 + 0.06), ceil_m)
    kit.box(c, "Bath_Plenum", (ox - 0.1, oy - 0.1, z1 + 0.08), (ox + W_ + 0.1, oy + D_ + 0.1, z1 + 0.16), kit._plain("bath_plenum", (0.03, 0.03, 0.03), 0.9))

    # Floating fluted Burma-teak double vanity + dark marble slab + ceramic basins + backlit round brass mirrors
    vx0, vx1, vy0, vy1 = ox + 0.35, ox + 2.25, oy + D_ - 0.56, oy + D_ - 0.02
    kit.box(c, "Vanity_Body", (vx0, vy0 + 0.03, 0.30), (vx1, vy1, 0.80), M["timber"], 0.004)
    for k in range(28):
        fx = vx0 + 0.04 + k * 0.066
        kit.box(c, f"Vanity_Flute_{k}", (fx, vy0, 0.30), (fx + 0.040, vy0 + 0.032, 0.80), M["timber"], 0.003)
    kit.box(c, "Vanity_Slab", (vx0 - 0.02, vy0 - 0.02, 0.80), (vx1 + 0.02, vy1 + 0.01, 0.85), vanity_top, 0.004)
    for i, bx in enumerate((ox + 0.85, ox + 1.75)):
        # Sculpted vessel basin + wall-mounted brass spout + optically flat round mirror with warm halo
        kit.cyl(c, f"Basin_{i}", 0.21, (bx, vy0 + 0.26, 0.85), (bx, vy0 + 0.26, 0.97), ceramic, 48)
        kit.cyl(c, f"Faucet_{i}", 0.012, (bx, oy + D_ - 0.22, 1.08), (bx, oy + D_, 1.08), brass, 20)
        kit.cyl(c, f"MirrorRim_{i}", 0.35, (bx, oy + D_ - 0.022, 1.68), (bx, oy + D_ - 0.004, 1.68), brass, 48)
        mg = kit.cyl(c, f"MirrorGlass_{i}", 0.33, (bx, oy + D_ - 0.026, 1.68), (bx, oy + D_ - 0.020, 1.68), mirror, 48)
        for p in mg.data.polygons:
            p.use_smooth = False  # optically flat glass reflection (no convex cylinder-cap smoothing!)
        hl = bpy.data.lights.new(f"MirrorHalo_{i}", "AREA")
        hl.shape = "DISK"
        hl.size = 0.62
        hl.energy = 18.0
        hl.color = (1.0, 0.78, 0.48)
        ho = bpy.data.objects.new(f"MirrorHalo_{i}", hl)
        ho.location = (bx, oy + D_ - 0.020, 1.68)
        ho.rotation_euler = (math.radians(90), 0.0, 0.0)
        ho.visible_camera = False
        ho.visible_glossy = False
        ho.visible_transmission = False
        c.objects.link(ho)

    # Frameless glass rain shower partition + rain head + physical refractive IOR 1.333 hot water + steam!
    gx = ox + 2.52
    kit.box(c, "Shower_Glass", (gx - 0.006, oy + D_ - 1.25, 0.01), (gx + 0.006, oy + D_ - 0.01, 2.38), M["glass"])
    kit.box(c, "Shower_Chan_Back", (gx - 0.014, oy + D_ - 0.024, 0.0), (gx + 0.014, oy + D_, 2.38), brass, 0.002)
    kit.box(c, "Shower_TopBar", (gx, oy + D_ - 1.25, 2.36), (ox + W_, oy + D_ - 1.23, 2.38), brass, 0.002)
    sx, sy = ox + 3.12, oy + D_ - 0.62
    kit.cyl(c, "Rain_Pipe", 0.014, (sx, sy, 2.48), (sx, sy, z1), brass, 24)
    kit.cyl(c, "Rain_Head", 0.16, (sx, sy, 2.45), (sx, sy, 2.48), brass, 48)
    lookdev.add_water_stream_and_steam(c, "Bath_Shower", (sx, sy, 2.44), bot_z=0.01, stream_r=0.020, steam_density=1.10)

    # Recessed backlit apothecary niche on right shower wall
    niche_glow = kit._plain("niche_led", (1.0, 0.85, 0.62), 0.3, emit=(1.0, 0.78, 0.48), es=5.0)
    kit.box(c, "Shower_Niche_LED", (ox + W_ - 0.03, oy + D_ - 0.92, 1.50), (ox + W_ - 0.01, oy + D_ - 0.32, 1.52), niche_glow)

    # Physical recessed IES downlights (sculpted pools + rich shadow depth!)
    s_ = 1.25 if night else 1.0
    lookdev.add_recessed_downlight("Bath_DL_Shower", (sx + 0.10, sy + 0.15, z1), "downlight_36deg.ies", power=340.0 * s_, temp_k=2950.0, coll=c)
    lookdev.add_recessed_downlight("Bath_DL_VanL", (ox + 0.85, oy + D_ - 0.55, z1), "downlight_55deg.ies", power=120.0 * s_, temp_k=2850.0, coll=c)
    lookdev.add_recessed_downlight("Bath_DL_VanR", (ox + 1.75, oy + D_ - 0.55, z1), "downlight_55deg.ies", power=120.0 * s_, temp_k=2850.0, coll=c)
    lookdev.add_recessed_downlight("Bath_DL_Mid", (ox + 1.80, oy + 1.05, z1), "downlight_55deg.ies", power=32.0 * s_, temp_k=2900.0, coll=c)
