"""set_salon v2 (12 Nov): sizing, tank, rule-5b light, fill and the layout check. Imported by build.py.
Two 8 TR AVITORs (1,650 sq ft x 8.75 TR / 1,000 sq ft = 14.4 TR -> 16 TR), 9 x 2 TR 4-way cassettes, the plant-room
500 L tank in the yard, Poly Haven CC0 fill (assets/library/polyhaven), every prop dropped onto a real surface."""
import math, os
import bpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "..", "library", "polyhaven"))
WARM = (1.0, 0.74, 0.50)       # ~2,850 K downlights
DAY = (0.95, 0.98, 1.0)        # ~5,600 K film fill
CASSETTES = [(-0.8, 3.2), (3.3, 3.2), (5.8, 3.2), (4.5, -0.5), (0.0, -0.5), (-4.5, -0.5), (-4.5, -3.5), (0.0, -3.5), (4.5, -3.5)]

# ---------------------------------------------------------------- helpers
def chain(o):
    """World matrix from the parent chain. Library objects in an excluded collection are never evaluated, so their
    stored matrix_world is stale (identity); never trust it."""
    M = o.matrix_basis.copy()
    while o.parent is not None:
        M = o.parent.matrix_basis @ o.matrix_parent_inverse @ M; o = o.parent
    return M

def port_world(inst, lib, prefix):
    for o in lib.objects:
        if o.name.startswith(prefix):
            return (inst.matrix_world @ Matrix.Translation(-lib.instance_offset) @ chain(o)).translation.copy()
    raise KeyError(prefix)

def inst_aabb(inst):
    lib = inst.instance_collection; M = inst.matrix_world @ Matrix.Translation(-lib.instance_offset)
    pts = [M @ (chain(o) @ Vector(c)) for o in lib.all_objects if o.type == "MESH" for c in o.bound_box]
    if not pts: return None
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

def ob_aabb(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

def overlap(a, b):
    return min(a[1].x, b[1].x) - max(a[0].x, b[0].x), min(a[1].y, b[1].y) - max(a[0].y, b[0].y), min(a[1].z, b[1].z) - max(a[0].z, b[0].z)

def drop_z(sc, x, y, z_from=2.6):
    bpy.context.view_layer.update()
    hit, loc, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, z_from)), Vector((0, 0, -1)))
    return loc.z if hit else 0.0

def hide(o):
    for a in ("visible_camera", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        setattr(o, a, False)

def area(coll, name, loc, target, size, power, color, shape="RECTANGLE", size_y=None, spread=None):
    L = bpy.data.lights.new(name, "AREA"); L.energy = power; L.color = color; L.shape = shape
    L.size = size; L.size_y = size_y or size
    if spread: L.spread = math.radians(spread)
    o = bpy.data.objects.new(name, L); o.location = loc
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    coll.objects.link(o); hide(o); return o

SUPPORT_STEP = 1.4
def clamp_ring(coll, mat, p, d, r, name):
    """A pipe clamp ring around the pipe at p, its axis along the run d (no flat boxes under pipes)."""
    bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.008, minor_radius=0.007, major_segments=24, minor_segments=8, location=tuple(p))
    t = bpy.context.active_object; t.name = name
    t.rotation_mode = "QUATERNION"; t.rotation_quaternion = Vector(d).normalized().to_track_quat("Z", "Y")
    t.data.materials.append(mat)
    for c in t.users_collection: c.objects.unlink(t)
    coll.objects.link(t)
def supports(B, coll, mat, pts, r):
    """Rule 8: a support at least every 1.5 m. Plenum runs hang on threaded rods from the slab (z 3.40); runs within
    0.35 m of a wall face get a wall bracket; low runs in the yard stand on a steel post with a saddle."""
    n = 0
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        if L < 0.6 or abs(d.z) > 0.5 * L: continue                  # short or vertical: held by its ends / wall clamps
        k = max(1, int(L // SUPPORT_STEP))
        for i in range(1, k + 1):
            p = a + d * (i / (k + 1)); n += 1
            if p.z > 2.84:                                          # hanger rod to the slab + clamp ring
                B.create_box_mesh(f"Hanger_{n}_{coll.name}", coll, (p.x - 0.006, p.y - 0.006, p.z + r), (p.x + 0.006, p.y + 0.006, 3.40), mat)
                clamp_ring(coll, mat, p, d, r, f"Clamp_{n}_{coll.name}")
            elif p.y < 6.10 and p.y > 5.70:                         # bracket off the building's north wall (face y 5.70)
                B.create_box_mesh(f"Bracket_{n}_{coll.name}", coll, (p.x - 0.02, 5.70, p.z - r - 0.03), (p.x + 0.02, p.y + r, p.z - r), mat)
            else:                                                   # ground stand: slim post + clamp ring, base plate
                B.create_box_mesh(f"Stand_{n}_{coll.name}", coll, (p.x - 0.018, p.y - 0.018, 0.0), (p.x + 0.018, p.y + 0.018, p.z - r), mat)
                B.create_box_mesh(f"StandBase_{n}_{coll.name}", coll, (p.x - 0.06, p.y - 0.06, 0.0), (p.x + 0.06, p.y + 0.06, 0.008), mat)
                clamp_ring(coll, mat, p, d, r, f"Clamp_{n}_{coll.name}")
    return n

# ---------------------------------------------------------------- MEP: two AVITORs, tank, cassettes, pipes
def build_mep(B, mep, arch, mats):
    lib_av = B.load_component_collection("avitor", "STD_avitor__8tr_closed", "Lib_Avitor8")
    lib_tank = B.load_component_collection("hw_tank", "STD_hw_tank__L500_PLANT", "Lib_TankPlant")
    lib_cas = B.load_component_collection("cassette_4way", "STD_cassette_4way", "Lib_Cassette4Way")
    yard = mats["yard"]
    yard.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.23, 0.22, 1.0)
    B.create_box_mesh("Wall_Feature_WashGreen", arch, (2.0, 5.46, 0.0), (7.0, 5.50, 2.80), mats["green"])
    B.create_box_mesh("Wall_Feature_Terracotta", arch, (-7.0, -5.3, 0.0), (-6.96, 1.5, 2.80), mats["terracotta"])
    B.create_box_mesh("Yard_Ground", arch, (-9.0, 5.7, -0.02), (1.6, 11.0, 0.0), yard)
    B.create_box_mesh("Yard_BoundaryWall", arch, (-9.0, 10.8, 0.0), (1.6, 11.0, 2.1), mats["wall"])
    avs = []
    for i, x in enumerate((-6.0, -4.0)):                       # fans face the yard (+Y), away from the building
        B.create_box_mesh(f"Equipment_Pad_AVITOR_{i+1}", mep, (x - 0.80, 6.80, 0.0), (x + 0.80, 7.60, 0.12), yard)
        avs.append(B.instance_collection(mep, lib_av, f"Inst_AVITOR_8TR_{i+1}", (x, 7.2, 0.12), rot_z=math.pi))
    tank = B.instance_collection(mep, lib_tank, "Inst_HWTank_500L", (-0.9, 7.6, 0.0), rot_z=math.radians(135))
    for i, (cx, cy) in enumerate(CASSETTES):
        B.instance_collection(mep, lib_cas, f"Inst_Cassette_{i+1}", (cx, cy, 2.80), rot_z=0.0)
    bpy.context.view_layer.update()
    blue, red, grey = mats["blue"], mats["red"], mats["drain"]
    steel = mats["steel"]
    def P(name, pts, r, m, hold=True):
        B.create_pipe(name, mep, [Vector(p) for p in pts], radius=r, mat=m)
        if hold: supports(B, mep, steel, pts, r)
    # chilled water: each AVITOR's two ports -> east into its side gap -> south to a header behind the units -> sleeve
    for tag, pref, yh, dz in (("Supply", "PORT_chw_supply", 5.98, 0.0), ("Return", "PORT_chw_return", 5.84, 0.18)):
        for i, a in enumerate(avs):
            p = port_world(a, lib_av, pref)
            P(f"MEP_CHW_{tag}_Unit{i+1}", [p, (p.x + 0.18, p.y, p.z), (p.x + 0.18, yh, p.z), (p.x + 0.18, yh, 1.05 + dz)], 0.040, blue)
        x0 = port_world(avs[0], lib_av, pref).x + 0.18; x1 = port_world(avs[1], lib_av, pref).x + 0.18
        P(f"MEP_CHW_{tag}_Header", [(x0, yh, 1.05 + dz), (x1, yh, 1.05 + dz)], 0.040, blue)
        xs = -4.75 + (0.16 if tag == "Return" else 0.0)
        z = 3.14 + dz * 0.9; o = 0.16 if tag == "Return" else 0.0
        run = [(xs, yh, 1.05 + dz), (xs, 5.30, 1.05 + dz), (xs, 5.30, z), (xs, 4.00 + o, z), (6.30 + o, 4.00 + o, z),
               (6.30 + o, 0.30 + o, z), (-5.30 + o, 0.30 + o, z), (-5.30 + o, -2.70 + o, z), (5.30 + o, -2.70 + o, z)]
        P(f"MEP_CHW_{tag}_Main", run, 0.040, blue)
        for i, (cx, cy) in enumerate(CASSETTES):               # flexible stub from the main down onto each cassette
            ym = {3.2: 4.00, -0.5: 0.30, -3.5: -2.70}[cy] + o
            P(f"MEP_CHW_{tag}_Stub{i+1}", [(cx + o, ym, z), (cx + o, cy + 0.30, z), (cx + o, cy + 0.30, 3.04)], 0.022, blue, hold=False)
    # hot water: both AVITORs -> header behind the units -> the tank's FROM/TO AVITOR manifold
    for tag, pref, tport, yh in (("Flow", "PORT_hw_supply", "PORT_heat_in", 6.30), ("Return", "PORT_hw_return", "PORT_heat_out", 6.45)):
        for i, a in enumerate(avs):
            p = port_world(a, lib_av, pref)
            P(f"MEP_HW_{tag}_Unit{i+1}", [p, (p.x + 0.34, p.y, p.z), (p.x + 0.34, yh, p.z)], 0.034, red)
        p0 = port_world(avs[0], lib_av, pref); t = port_world(tank, lib_tank, tport)
        P(f"MEP_HW_{tag}_Header", [(p0.x + 0.34, yh, p0.z), (-2.75, yh, p0.z), (-2.75, t.y, p0.z), (-2.75, t.y, t.z), t], 0.034, red)
    # hot water to the salon: tank top -> sleeve east of the back room -> plenum -> wash zone + pedicure (drops in walls)
    ts = port_world(tank, lib_tank, "PORT_hw_supply"); tr = port_world(tank, lib_tank, "PORT_hw_return")
    tx, ty = tank.location.x, tank.location.y
    # outer pair (supply) and inner pair (return) run along the wall low and turn in at different x: no crossing in plan
    P("MEP_HW_Building_Supply", [ts, (ts.x, ts.y, ts.z + 0.12), (tx - 0.55, ts.y, ts.z + 0.12), (tx - 0.55, ty, 0.42),
                                 (tx - 0.55, 6.02, 0.42), (-2.05, 6.02, 0.42), (-2.05, 5.30, 0.42),
                                 (-2.05, 5.30, 3.00), (-2.05, 4.90, 3.00), (6.60, 4.90, 3.00)], 0.020, red)
    P("MEP_HW_Building_Return", [tr, (tr.x + 0.25 * (tr.x - tx), tr.y + 0.25 * (tr.y - ty), tr.z), (tx - 0.40, tr.y + 0.25 * (tr.y - ty), tr.z),
                                 (tx - 0.40, 5.88, 0.26), (-1.70, 5.88, 0.26), (-1.70, 5.30, 0.26),
                                 (-1.70, 5.30, 2.92), (-1.70, 5.08, 2.92), (6.60, 5.08, 2.92)], 0.016, red)
    # condensate: one sloped drain per cassette row (1:100) to the west wall, down to the floor trap
    for k, (cy, xs) in enumerate(((3.2 + 0.45, 5.8), (-0.5 + 0.45, 4.5), (-3.5 + 0.45, 4.5))):
        z0 = 2.98; L = xs + 6.85
        P(f"MEP_Condensate_{k+1}", [(xs, cy, z0), (-6.85, cy, z0 - L / 100), (-6.85, cy, 0.10)], 0.014, grey)
    return avs, tank

# ---------------------------------------------------------------- light (rule 5b): motivated base + shaped film lights
DOWNLIGHTS = [(5.4, -3.8), (5.4, -1.4), (5.4, 1.0), (3.3, -3.8), (3.3, -1.4), (3.3, 1.0), (-4.6, -3.4), (-3.2, -3.6),
              (-6.2, -2.5), (-6.2, -1.0), (3.0, 4.4), (4.8, 4.4), (6.6, 4.4), (-1.2, 4.0), (0.5, 4.0), (-0.3, 2.2),
              (0.8, -4.3), (-1.8, -1.6), (0.9, -3.8), (0.9, -1.4), (0.9, 1.0)]   # + the island's west chairs (v2.1)
def rig_light_interior_day(sc, lights, arch, mats, sky_path):
    w = sc.world; nt = w.node_tree; bg = nt.nodes["Background"]
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(sky_path); env.image.pack()
    nt.links.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.45
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 1.6; sun.color = (1.0, 0.86, 0.68); sun.angle = math.radians(1.2)
    so = bpy.data.objects.new("Sun", sun); az, el = math.radians(235), math.radians(36)
    d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    so.rotation_mode = "QUATERNION"; so.rotation_quaternion = (-d).to_track_quat("-Z", "Y"); lights.objects.link(so)
    portal = area(lights, "Portal_Shopfront", (1.5, -5.45, 1.6), (1.5, 0.0, 1.6), 11.0, 0.0, (1, 1, 1), size_y=3.2)
    portal.data.cycles.is_portal = True
    trim = mats["trim"]; glow = mats["glow"]
    for i, (x, y) in enumerate(DOWNLIGHTS):                    # recessed 2,850 K downlights: pools, falloff, shadow
        L = bpy.data.lights.new(f"Downlight_{i}", "SPOT"); L.energy = 260 if i in (6, 7) else 150; L.color = WARM   # reception counter: the hero pool
        L.spot_size = math.radians(62); L.spot_blend = 0.55; L.shadow_soft_size = 0.04
        o = bpy.data.objects.new(f"Downlight_{i}", L); o.location = (x, y, 2.77); lights.objects.link(o)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.055, depth=0.012, location=(x, y, 2.796))
        t = bpy.context.active_object; t.name = f"Ceiling_Light_Trim_{i}"; t.data.materials.append(trim)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.036, depth=0.004, location=(x, y, 2.789))
        g = bpy.context.active_object; g.name = f"Ceiling_Light_Lens_{i}"; g.data.materials.append(glow)
        for ob in (t, g):
            for c in ob.users_collection: c.objects.unlink(ob)
            arch.objects.link(ob)
    # hidden film lights (could come from the shopfront / sky / a bounce; each shaped, with falloff)
    area(lights, "Film_Fill_Shopfront", (1.0, -4.9, 2.3), (1.0, 2.0, 1.0), 4.0, 140, DAY, size_y=1.4, spread=70)
    area(lights, "Film_Rim_AVITORs", (-3.2, 5.95, 2.9), (-5.0, 7.3, 1.2), 1.6, 220, (1.0, 0.93, 0.84), size_y=0.8, spread=60)
    area(lights, "Film_Kicker_Tank", (1.4, 8.6, 1.5), (-0.9, 7.6, 1.0), 0.6, 60, DAY, spread=50)
    area(lights, "Film_Kicker_Basins", (4.8, 3.5, 2.55), (4.8, 4.95, 0.85), 1.8, 45, WARM, size_y=0.6, spread=60)
    for m in bpy.data.materials:                 # mirror backlights: warm practicals, not cold white panels
        if m.name.startswith(("M_Light_LED", "Cove")) or not m.node_tree: continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if b and "Emission Strength" in b.inputs and b.inputs["Emission Strength"].default_value > 0.5 and "mirror" in m.name.lower() or (b and "led" in m.name.lower() and b.inputs["Emission Strength"].default_value > 0.5):
            b.inputs["Emission Color"].default_value = (1.0, 0.80, 0.58, 1.0); b.inputs["Emission Strength"].default_value *= 0.6
    k = area(lights, "Film_Kicker_Pipes", (0.5, 0.5, 3.36), (0.5, 0.5, 2.0), 9.0, 0.0, (0.92, 0.96, 1.0), size_y=8.0)
    return k

# ---------------------------------------------------------------- fill (Poly Haven CC0 + dress_salon), dropped on surfaces
FILL = [  # (library id, x, y, rot_z deg, z_from)  z_from: raycast start height (drop onto the first surface below it)
    ("potted_plant_01", -6.45, -5.0, 20, 2.6), ("potted_plant_02", 6.45, -5.0, 0, 2.6), 
    ("potted_plant_01", -6.55, 1.10, 0, 2.6), ("potted_plant_04", -4.15, -3.85, 0, 1.4), ("potted_plant_02", -1.90, 0.95, 60, 2.6),
    ("standing_picture_frame_01", -5.05, -3.85, 15, 1.4), ("ceramic_vase_01", -6.75, -2.85, 0, 1.75), ("ceramic_vase_02", -6.75, -2.25, 0, 1.25),
    ("brass_vase_03", -6.75, -1.25, 0, 1.75), ("ceramic_vase_03", -6.75, -0.75, 0, 0.9), ("book_encyclopedia_set_01", -6.75, -2.5, 90, 0.9),
    ("book_encyclopedia_set_01", -6.75, -1.0, 90, 1.25), ("modern_coffee_table_01", -5.0, -0.50, 0, 1.0), ("wicker_basket_01", 2.45, 4.3, 0, 1.0),
    ("ceramic_vase_02", -5.0, -0.45, 0, 0.9),
]
WALL = [  # (library id, location, rot (deg x,y,z)) hung on a wall surface
    ("hanging_picture_frame_01", (-7.0 + 0.02, -1.75, 1.95), (0, 0, -90)), ("hanging_picture_frame_02", (-1.2, 5.5 - 0.02, 1.7), (0, 0, 0)),
    ("wall_clock", (-5.5, -5.5 + 0.02, 2.35), (0, 0, 180)),
]
def load_lib(B, ident):
    name = "PH_" + ident
    if name in bpy.data.collections: return bpy.data.collections[name]
    return B.load_component_collection(None, "ASSET_" + ident, name, blend_path=os.path.join(LIB, ident + ".blend"))

def fill(B, sc, furn, lights):
    lib_sofa = B.load_component_collection("sofa_set", "STD_sofa_set__curved_boucle_lounge", "Lib_Sofa")
    B.instance_collection(furn, lib_sofa, "Inst_Waiting_Sofa", (-5.0, 0.95, 0.0), rot_z=0.0)   # against the back-room wall, facing the room
    tray = B.load_component_collection("dress_salon", "STD_dress_salon__station_appliance_tray_set", "Lib_Tray")
    troll = B.load_component_collection("dress_salon", "STD_dress_salon__rolling_colourist_trolley_kit", "Lib_Trolley")
    backbar = B.load_component_collection("dress_salon", "STD_dress_salon__backbar_shampoo_towel_cluster", "Lib_Backbar")
    out = []
    for ident, x, y, rz, zf in FILL:
        z = drop_z(sc, x, y, zf)
        out.append(B.instance_collection(furn, load_lib(B, ident), f"Inst_{ident}_{len(out)}", (x, y, z), rot_z=math.radians(rz)))
    for ident, loc, rot in WALL:
        o = B.instance_collection(furn, load_lib(B, ident), f"Inst_{ident}_{len(out)}", loc)
        o.rotation_euler = tuple(math.radians(a) for a in rot); out.append(o)
    for i, (x, y) in enumerate(((6.45, -3.8), (6.45, -1.4), (6.45, 1.0))):        # tray set on each wall station counter
        z = drop_z(sc, x, y, 1.3); out.append(B.instance_collection(furn, tray, f"Inst_Tray_{i}", (x, y, z), rot_z=-math.pi / 2))
    for i, (x, y) in enumerate(((5.3, -2.6), (3.4, 0.0))):                         # colourist trolleys beside two chairs
        out.append(B.instance_collection(furn, troll, f"Inst_Trolley_{i}", (x, y, 0.0), rot_z=math.radians(90 + 25 * i)))
    out.append(B.instance_collection(furn, backbar, "Inst_Backbar", (2.40, 5.15, drop_z(sc, 2.40, 5.15, 1.0)), rot_z=0.0))
    pend = B.instance_collection(furn, load_lib(B, "modern_ceiling_lamp_01"), "Inst_Pendant_Reception", (-4.6, -3.8, 2.80))
    pend.rotation_euler = (math.pi, 0, 0)          # hung from the ceiling: flip if the source stands on its base
    L = bpy.data.lights.new("Pendant_Reception_Light", "POINT"); L.energy = 120; L.color = WARM; L.shadow_soft_size = 0.08
    lo = bpy.data.objects.new("Pendant_Reception_Light", L); lo.location = (-4.6, -3.8, 2.35); lights.objects.link(lo)
    return out

# ---------------------------------------------------------------- layout check: facing + clipping (fails the build)
FACING = {  # instance name prefix -> target the front (-Y) must point at
    "Inst_Chair_East_": lambda o: (o.location.x + 1.0, o.location.y), "Inst_Station_East_": lambda o: (o.location.x - 1.0, o.location.y),
    "Inst_Chair_Island_": lambda o: (o.location.x - 1.0, o.location.y), "Inst_Station_Island_": lambda o: (o.location.x + 1.0, o.location.y),
    "Inst_Chair_IslandW_": lambda o: (o.location.x + 1.0, o.location.y),
    "Inst_Backwash_": lambda o: (o.location.x, 0.0), "Inst_Pedicure_": lambda o: (o.location.x, 0.0),
    "Inst_RetailShelf_": lambda o: (0.0, o.location.y), "Inst_ReceptionDesk": lambda o: (o.location.x, -9.0),
    "Inst_AVITOR_": lambda o: (o.location.x, 20.0), "Inst_Waiting_Sofa": lambda o: (o.location.x, -9.0),
}
def layout_check(sc):
    bpy.context.view_layer.update()
    issues = []
    insts = [o for o in sc.objects if o.instance_type == "COLLECTION" and o.instance_collection and o.name.startswith("Inst_")]
    for o in insts:
        for pref, tgt in FACING.items():
            if o.name.startswith(pref):
                f = (o.matrix_world.to_3x3() @ Vector((0, -1, 0))); f.z = 0; f.normalize()
                t = Vector((*tgt(o), 0)) - Vector((o.location.x, o.location.y, 0)); t.normalize()
                if f.dot(t) < 0.7: issues.append(f"FACING {o.name}: front {tuple(round(v, 2) for v in f[:2])} vs target {tuple(round(v, 2) for v in t[:2])}")
    walls = [ob for ob in sc.objects if ob.type == "MESH" and ob.name.startswith(("Wall_", "Yard_BoundaryWall"))]
    boxes = {o.name: inst_aabb(o) for o in insts if not o.name.startswith(("Inst_Cassette", "Inst_Pendant"))}
    for n, b in boxes.items():
        if b is None: continue
        for w in walls:
            ox, oy, oz = overlap(b, ob_aabb(w))
            if min(ox, oy, oz) > 0.03: issues.append(f"CLIP {n} into {w.name}: {min(ox, oy):.2f} m")
    names = [n for n in boxes if boxes[n]]
    big = [n for n in names if not any(k in n for k in ("vase", "book", "frame", "plant_04", "Tray", "clock"))]
    for i, a in enumerate(big):
        for b in big[i + 1:]:
            ox, oy, oz = overlap(boxes[a], boxes[b])
            A_, B_ = boxes[a], boxes[b]
            inside = lambda p, q: p[0].x >= q[0].x - 0.01 and p[1].x <= q[1].x + 0.01 and p[0].y >= q[0].y - 0.01 and p[1].y <= q[1].y + 0.01
            if inside(A_, B_) or inside(B_, A_): continue          # contents inside a building (vessel in a shed) is not a clash
            if min(ox, oy, oz) > 0.08: issues.append(f"CLIP {a} x {b}: {min(ox, oy):.2f} m")
    print(f"LAYOUT CHECK: {len(insts)} instances, {len(issues)} issue(s)")
    for s in issues: print("  " + s)
    return issues


# ---------------------------------------------------------------- semantic check (docs/TECHNICALS.md section 3)
WALL_BACKED = ("Inst_Station_East_", "Inst_RetailShelf_", "Inst_Old_Geyser_", "Inst_Alley_Split_", "Inst_Backwash_")
def semantic_check(sc):
    """Pairs (chair <-> station), finished backs (wall-backed assets have a wall behind), floor (nothing sunk)."""
    bpy.context.view_layer.update(); issues = []
    insts = [o for o in sc.objects if o.instance_type == "COLLECTION" and o.instance_collection and o.name.startswith("Inst_")]
    box = {o.name: inst_aabb(o) for o in insts}
    walls = [ob_aabb(w) for w in sc.objects if w.type == "MESH" and w.name.startswith(("Wall_", "Alley_Wall", "Old_Wall", "Yard_BoundaryWall"))]
    def front(o):
        f = o.matrix_world.to_3x3() @ Vector((0, -1, 0)); f.z = 0; return f.normalized()
    def centre(n): a, b = box[n]; return (a + b) / 2
    chairs = [o for o in insts if o.name.startswith("Inst_Chair_")]; stations = [o for o in insts if o.name.startswith("Inst_Station_")]
    for c in chairs:                                         # a station within 1.4 m in front of every chair
        ok = any((centre(s.name) - c.location).dot(front(c)) > 0.2 and (centre(s.name) - c.location).length < 1.4 for s in stations)
        if not ok: issues.append(f"PAIR {c.name}: no station in front within 1.4 m")
    for st in stations:                                      # and a chair in front of every station face
        faces = [front(st)] + ([-front(st)] if "Island" in st.name else [])
        for f in faces:
            if not any((c.location - st.location).dot(f) > 0.2 and (c.location - st.location).length < 1.4 for c in chairs):
                issues.append(f"PAIR {st.name}: a station face with no chair in front")
    for o in insts:                                          # finished backs: wall within 0.15 m behind
        if o.name.startswith(WALL_BACKED) and box[o.name]:
            a, b = box[o.name]; back = -front(o)
            ext = abs(back.x) * (b - a).x / 2 + abs(back.y) * (b - a).y / 2          # half depth along the back direction
            probe = centre(o.name) + back * (ext + 0.05)
            hit = any(w[0].x - 0.15 <= probe.x <= w[1].x + 0.15 and w[0].y - 0.15 <= probe.y <= w[1].y + 0.15 for w in walls)
            if not hit: issues.append(f"BACK {o.name}: unfinished back with no wall behind")
    for o in insts:                                          # floor: nothing sunk (ceiling units excepted)
        if box[o.name] and not o.name.startswith(("Inst_Cassette", "Inst_Pendant", "Inst_FX")) and box[o.name][0].z < -0.03:
            issues.append(f"FLOOR {o.name}: {box[o.name][0].z:.2f} m below the floor")
    print(f"SEMANTIC CHECK: {len(insts)} instances, {len(issues)} issue(s)")
    for i in issues: print("  " + i)
    return issues

# ---------------------------------------------------------------- physics you can see (TECHNICALS section 6)
def part_world(inst, keyword):
    """World position of a named part inside an instanced variant (e.g. the backwash faucet spout)."""
    lib = inst.instance_collection
    for o in lib.all_objects:
        if keyword in o.name:
            return (inst.matrix_world @ Matrix.Translation(-lib.instance_offset) @ chain(o)).translation.copy()
    raise KeyError(keyword)

def water_stream(B, coll, spout, bowl, name="FX_Water"):
    """A real stream: a thin tube from the spout, arcing into the bowl; clear water (IOR 1.33)."""
    m = bpy.data.materials.get("M_Water") or bpy.data.materials.new("M_Water")
    m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1); b.inputs["Roughness"].default_value = 0.12
    b.inputs["IOR"].default_value = 1.33; b.inputs["Transmission Weight"].default_value = 0.55   # aerated tap water reads white-ish
    mid = spout + Vector((0, 0, -0.02)) + (bowl - spout) * 0.35
    pts = [spout, mid, bowl]
    return B.create_pipe(name, coll, pts, radius=0.0065, mat=m)

def volume_box(coll, name, centre, size, density, color, fade_up=True):
    """Low-density volume (steam / cool air): a box with a gradient so it fades out, never a solid shape."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=tuple(centre)); o = bpy.context.active_object; o.name = name
    o.scale = tuple(size)
    m = bpy.data.materials.new("M_" + name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled"); vol.inputs["Color"].default_value = (*color, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0; mr = nt.nodes.new("ShaderNodeMapRange"); mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    mul2 = nt.nodes.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; mul2.inputs[1].default_value = density
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = (1.0, 0.0) if fade_up else (0.0, 1.0)
    nt.links.new(mr.outputs["Result"], mul.inputs[0]); nt.links.new(nz.outputs["Fac"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], mul2.inputs[0]); nt.links.new(mul2.outputs["Value"], vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    o.data.materials.append(m)
    for c in o.users_collection: c.objects.unlink(o)
    coll.objects.link(o); return o
