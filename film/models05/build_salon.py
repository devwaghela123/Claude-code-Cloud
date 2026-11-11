"""The Enrich salon for Film 05, modelled in Blender (bpy 5.2): a ~1,500 sq ft shop (9.4 x 15 m) on the ground floor of a
Mumbai housing society, the service yard behind it, the street in front, the residential floors above.
Blender: X across, Y = depth (street at Y < 0, shopfront at Y = 0, back wall at Y = 15), Z up. Exported Y-up (glTF).
Named empties ("A_<what>_<i>") mark where the film places the bought models, the machines and the pipe ends.
Usage: bpyenv/bin/python build_salon.py <tex_dir> <enrich_logo.png> <out.glb>"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
TEX, LOGO, OUT = sys.argv[-3], sys.argv[-2], sys.argv[-1]
XW, YD, ZH, ZC = 9.4, 15.0, 3.4, 3.0          # width, depth, slab height, false-ceiling height
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.context.collection
MATS = {}
def mat(name, col=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, tex=None, emit=None, emit_k=3.0, alpha=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if tex:
        for kind, sock in (("Diffuse", "Base Color"), ("Rough", "Roughness"), ("nor_gl", "Normal")):
            p = os.path.join(TEX, tex, kind + ".jpg")
            if not os.path.exists(p): continue
            t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p)
            if kind != "Diffuse": t.image.colorspace_settings.name = "Non-Color"
            if kind == "nor_gl":
                n = m.node_tree.nodes.new("ShaderNodeNormalMap"); m.node_tree.links.new(t.outputs["Color"], n.inputs["Color"]); m.node_tree.links.new(n.outputs["Normal"], b.inputs["Normal"])
            elif kind == "Rough": m.node_tree.links.new(t.outputs["Color"], b.inputs["Roughness"])
            else:
                mix = m.node_tree.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
                mix.inputs[6].default_value = (*col, 1); m.node_tree.links.new(t.outputs["Color"], mix.inputs[7]); m.node_tree.links.new(mix.outputs[2], b.inputs["Base Color"])
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = emit_k
    MATS[name] = m; return m
def uvbox(bm, tile):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co; u, v = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][ax]
            l[uv].uv = (u / tile, v / tile)
def box(name, x0, y0, z0, x1, y1, z1, m, bevel=0.0, tile=1.0, parent=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    for v in bm.verts: v.co = Vector((cx + v.co.x * (x1 - x0), cy + v.co.y * (y1 - y0), cz + v.co.z * (z1 - z0)))
    bm.normal_update(); uvbox(bm, tile)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); COL.objects.link(o); o.data.materials.append(m)
    if parent: o.parent = parent
    if bevel > 0:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"
    return o
def cyl(name, r, h, x, y, z, m, segs=32, axis="Z", parent=None, r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); COL.objects.link(o); o.data.materials.append(m); o.location = (x, y, z)
    if axis == "X": o.rotation_euler = (0, math.pi / 2, 0)
    if axis == "Y": o.rotation_euler = (math.pi / 2, 0, 0)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o
def group(name, parent=None):
    g = bpy.data.objects.new(name, None); COL.objects.link(g)
    if parent: g.parent = parent
    return g
def anchor(name, x, y, z, rz=0.0, parent=None):
    e = bpy.data.objects.new("A_" + name, None); COL.objects.link(e); e.location = (x, y, z); e.rotation_euler = (0, 0, rz)
    if parent: e.parent = parent
    return e

# ---- materials
terr = mat("terrazzo", (0.93, 0.9, 0.86), 0.35, tex="terrazzo_tiles")
walnut = mat("walnut", (0.62, 0.45, 0.33), 0.45, tex="wood_table_001")
oak = mat("oak", (0.95, 0.88, 0.8), 0.5, tex="oak_veneer_01")
plaster = mat("plaster", (0.93, 0.9, 0.86), 0.9, tex="painted_plaster_wall")
beige = mat("beige", (0.86, 0.8, 0.74), 0.9, tex="beige_wall_001")
quartz = mat("quartz", (0.96, 0.95, 0.93), 0.25, tex="marble_01")
concrete = mat("concrete", (0.6, 0.6, 0.6), 0.9, tex="concrete_floor_02")
brass = mat("brass", (0.78, 0.6, 0.32), 0.3, 1.0)
blackal = mat("black_alu", (0.03, 0.03, 0.035), 0.4, 0.6)
glass = mat("glass", (0.75, 0.85, 0.9), 0.05, 0.0, alpha=0.18)
mirror = mat("mirror", (0.9, 0.92, 0.95), 0.03, 1.0)
ledw = mat("led_warm", (1, 0.9, 0.75), 0.3, emit=(1.0, 0.86, 0.66), emit_k=2.5)
white = mat("white", (0.93, 0.93, 0.92), 0.35)
grey = mat("grey_paint", (0.55, 0.56, 0.57), 0.6)
pink = mat("enrich_pink", (0.97, 0.13, 0.28), 0.4)
dark = mat("dark", (0.05, 0.05, 0.055), 0.5)
asphalt = mat("asphalt", (0.25, 0.25, 0.26), 0.9, tex="concrete_floor_02")
steel = mat("steel", (0.62, 0.63, 0.64), 0.3, 1.0)
lm = bpy.data.materials.new("enrich_sign"); lm.use_nodes = True
b = lm.node_tree.nodes["Principled BSDF"]; t = lm.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(LOGO)
lm.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"]); lm.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
b.inputs["Roughness"].default_value = 0.5

root = group("SALON")
# ---- shell: floor, walls with skirting, the false ceiling (its own object: hidden for the cut-away)
shell = group("shell", root)
box("floor", -XW / 2, 0, -0.05, XW / 2, YD, 0.0, mat("floor_marble", (0.97, 0.95, 0.92), 0.3, tex="marble_01"), tile=1.6, parent=shell)
for sx in (-1, 1):
    box(f"wall_side{sx}", sx * XW / 2 - (0.2 if sx < 0 else 0), 0, 0, sx * XW / 2 + (0 if sx < 0 else 0.2), YD, ZH, plaster, tile=2.0, parent=shell)
    box(f"skirt{sx}", sx * (XW / 2 - 0.012), 0, 0, sx * (XW / 2 - 0.0), YD, 0.1, walnut, tile=1.0, parent=shell) if sx > 0 else box(f"skirt{sx}", -XW / 2, 0, 0, -XW / 2 + 0.012, YD, 0.1, walnut, tile=1.0, parent=shell)
box("wall_back_l", -XW / 2, YD, 0, 2.9, YD + 0.2, ZH, beige, tile=2.0, parent=shell)
box("wall_back_r", 3.9, YD, 0, XW / 2, YD + 0.2, ZH, beige, tile=2.0, parent=shell)
box("wall_back_top", 2.9, YD, 2.2, 3.9, YD + 0.2, ZH, beige, tile=2.0, parent=shell)
box("door_back", 2.95, YD + 0.06, 0, 3.85, YD + 0.12, 2.18, grey, 0.01, parent=shell)
ceil = box("ceiling", -XW / 2, 0, ZC, XW / 2, YD, ZC + 0.04, white, tile=0.6, parent=root); ceil.name = "ceiling"
box("slab_top", -XW / 2 - 0.2, -0.3, ZH, XW / 2 + 0.2, YD + 0.2, ZH + 0.25, concrete, tile=3, parent=root).name = "slab_top"
# the walnut slat wall behind the left stations
slats = group("slats", shell)
y = 3.0
while y < 9.0:
    box(f"slat{y:.2f}", -XW / 2 + 0.0, y, 0.1, -XW / 2 + 0.035, y + 0.03, ZC, walnut, tile=0.6, parent=slats); y += 0.048
# internal partitions: wash wall (with the basins against it), staff room / washroom, two skin rooms with glass doors
box("wash_wall", -2.4, 11.0, 0, 2.4, 11.12, ZC, beige, tile=2, parent=shell)
box("staff_wall", -1.4, 11.12, 0, -1.28, YD, ZC, plaster, tile=2, parent=shell)
box("wc_wall", -4.7, 13.2, 0, -1.4, 13.32, ZC, plaster, tile=2, parent=shell)
box("skin_wall_x", 2.4, 11.0, 0, XW / 2, 11.12, ZC, plaster, tile=2, parent=shell)
box("skin_mid", 2.48 + 0.0, 11.12, 0, 2.6, YD, ZC, plaster, tile=2, parent=shell)
box("skin_div", 2.6, 13.0, 0, XW / 2, 13.12, ZC, plaster, tile=2, parent=shell)
for i, y0 in enumerate((11.3, 13.3)):
    box(f"skin_glassdoor{i}", 2.5, y0, 0.02, 2.58, y0 + 0.9, 2.15, glass, parent=shell)
# ---- shopfront: glass in black frames, a door, the sign band with the Enrich wordmark, the rolling shutter (own object)
front = group("front", root)
for x0, x1 in ((-4.7, -0.7), (0.7, 4.7)):
    box(f"glass{x0}", x0, -0.02, 0.15, x1, 0.0, 2.9, glass, parent=front)
for x in (-4.7, -2.7, -0.7, 0.7, 2.7, 4.7):
    box(f"mullion{x}", x - 0.03, -0.06, 0.0, x + 0.03, 0.02, 2.95, blackal, parent=front)
box("transom", -4.7, -0.06, 2.9, 4.7, 0.02, 2.98, blackal, parent=front)
box("sill", -4.7, -0.06, 0.0, 4.7, 0.02, 0.15, blackal, parent=front)
for sx in (-1, 1): box(f"door_leaf{sx}", sx * 0.02, -0.03, 0.0, sx * 0.68, -0.01, 2.9, glass, parent=front)
for sx in (-1, 1): box(f"handle{sx}", sx * 0.06, -0.09, 0.9, sx * 0.09, -0.05, 1.7, brass, 0.008, parent=front)
box("fascia", -4.9, -0.35, 2.98, 4.9, 0.0, ZH + 0.25, dark, 0.01, parent=front)
bm = bmesh.new(); s = 1.1
vs = [bm.verts.new(v) for v in ((-2.31 * s, -0.36, 2.98 + 0.12), (2.31 * s, -0.36, 2.98 + 0.12), (2.31 * s, -0.36, 2.98 + 0.12 + s), (-2.31 * s, -0.36, 2.98 + 0.12 + s))]
f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
me = bpy.data.meshes.new("sign"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("enrich_sign", me); COL.objects.link(o); o.data.materials.append(lm); o.parent = front
box("sign_glow", -4.8, -0.37, 2.99, 4.8, -0.355, 3.02, ledw, parent=front)
shutter = group("shutter", root)
z = 0.0
while z < 2.95:
    box(f"slat_sh{z:.2f}", -4.75, -0.42, z, 4.75, -0.39, z + 0.075, steel, 0.004, parent=shutter); z += 0.08
box("shutter_box", -4.9, -0.48, 2.95, 4.9, -0.36, 3.0, dark, parent=front)
# ---- reception + product wall (front left), waiting bench
box("product_wall", -4.7, 0.4, 0.1, -4.38, 2.9, 2.6, oak, 0.01, tile=0.8, parent=shell)
for zz in (0.55, 1.0, 1.45, 1.9, 2.35):
    box(f"shelf{zz}", -4.38, 0.45, zz, -4.12, 2.85, zz + 0.03, oak, 0.005, parent=shell)
    box(f"shelf_led{zz}", -4.38, 0.45, zz + 0.3, -4.36, 2.85, zz + 0.31, ledw, parent=shell)
    for k in range(9):                                                               # bottles and jars (lathe-like stacks)
        yy = 0.6 + k * 0.25
        col = [mat("bottle_w", (0.95, 0.95, 0.93), 0.3), pink, mat("bottle_k", (0.08, 0.08, 0.08), 0.35), mat("bottle_g", (0.78, 0.66, 0.5), 0.3)][(k + int(zz * 10)) % 4]
        h = 0.14 + 0.08 * ((k * 7 + int(zz * 13)) % 3) / 2
        cyl(f"bottle{zz}{k}", 0.032, h, -4.25, yy, zz + 0.03 + h / 2, col, 20, parent=shell)
        cyl(f"cap{zz}{k}", 0.018, 0.03, -4.25, yy, zz + 0.03 + h + 0.015, dark if col is not dark else white, 16, parent=shell)
anchor("reception", -2.6, 1.7, 0.0, 0.0, root)
box("bench", 0.9, 0.35, 0.0, 2.4, 0.8, 0.45, walnut, 0.02, parent=shell); box("bench_cush", 0.95, 0.38, 0.45, 2.35, 0.78, 0.52, mat("fabric_sand", (0.75, 0.68, 0.6), 0.95), 0.03, parent=shell)
# ---- styling stations: 4 on the slat wall (left), 4 on the right wall; mirror with an LED halo, walnut console, quartz top
for i in range(8):
    side = -1 if i < 4 else 1; yy = 3.6 + (i % 4) * 1.45
    st = group(f"station{i}", shell)
    w0 = -XW / 2 + 0.035 if side < 0 else XW / 2           # the wall face (left wall's slats end at -XW/2 + 0.035)
    d = lambda a, b: (min(w0 - side * a, w0 - side * b), max(w0 - side * a, w0 - side * b))   # a..b metres into the room
    hx0, hx1 = d(0.005, 0.02); box(f"st_halo{i}", hx0, yy - 0.47, 0.96, hx1, yy + 0.47, 2.4, ledw, parent=st)
    mx0, mx1 = d(0.02, 0.035); box(f"st_mirror{i}", mx0, yy - 0.42, 1.0, mx1, yy + 0.42, 2.35, mirror, parent=st)
    fx0, fx1 = d(0.02, 0.04); box(f"st_frame{i}", fx0, yy - 0.44, 0.98, fx1, yy - 0.42, 2.37, blackal, parent=st); box(f"st_frame2{i}", fx0, yy + 0.42, 0.98, fx1, yy + 0.44, 2.37, blackal, parent=st)
    cx0, cx1 = d(0.0, 0.48); box(f"st_console{i}", cx0, yy - 0.5, 0.35, cx1, yy + 0.5, 0.82, walnut, 0.01, tile=0.6, parent=st)
    tx0, tx1 = d(0.0, 0.5); box(f"st_top{i}", tx0, yy - 0.52, 0.82, tx1, yy + 0.52, 0.85, quartz, 0.004, tile=0.8, parent=st)
    for dz in (0.45, 0.62):
        px0, px1 = d(0.48, 0.495); box(f"st_pull{i}{dz}", px0, yy - 0.15, dz, px1, yy + 0.15, dz + 0.012, brass, 0.003, parent=st)
    anchor(f"chair_{i}", side * (XW / 2 - 1.25), yy, 0.0, (math.pi / 2 if side < 0 else -math.pi / 2), root)
    anchor(f"dryer_{i}", w0 - side * 0.3, yy + 0.3, 0.86, 0.0, root)
# ---- wash: 4 basins backed to the wash wall, facing the front
for i in range(4):
    anchor(f"basin_{i}", -1.5 + i * 1.0, 10.45, 0.0, 0.0, root)
box("towel_shelf", 1.9, 10.75, 0.9, 2.35, 10.98, 1.4, walnut, 0.01, parent=shell)
anchor("towels", 2.12, 10.86, 1.4, 0.0, root)
# ---- nail + pedicure bar (front right, by the window)
for i in range(2):
    anchor(f"pedicure_{i}", 3.7, 1.0 + i * 1.15, 0.0, math.pi, root)
    anchor(f"manicure_{i}", 1.6, 1.2 + i * 1.2, 0.0, -math.pi / 2, root)
box("pedi_step", 3.1, 0.6, 0.0, 4.6, 3.0, 0.12, quartz, 0.01, parent=shell)
# ---- skin rooms (back right) and staff room + washroom (back left)
for i, y0 in enumerate((11.3, 13.3)):
    anchor(f"facial_{i}", 3.6, y0 + 0.8, 0.0, 0.0, root)
box("staff_table", -3.6, 11.6, 0.0, -2.2, 12.4, 0.76, oak, 0.02, parent=shell)
box("wc_basin_counter", -4.6, 14.2, 0.0, -3.6, 14.75, 0.85, quartz, 0.01, parent=shell)
cyl("wc_basin", 0.2, 0.12, -4.1, 14.48, 0.92, white, 32, parent=shell)
anchor("washroom_tap", -4.1, 14.62, 1.05, 0.0, root)
box("shower_tray", -2.6, 13.45, 0.0, -1.5, 14.85, 0.05, white, 0.01, parent=shell)
anchor("shower", -2.05, 14.2, 2.1, 0.0, root)
# ---- the ceiling units (one-way slim cassettes) and where pipes land
units = [(-2.6, 4.3), (-2.6, 7.2), (2.6, 4.3), (2.6, 7.2), (0.0, 10.0), (-2.6, 1.7), (2.6, 1.8), (3.6, 12.15), (3.6, 14.15)]
for i, (x, y) in enumerate(units):
    u = group(f"cassette{i}", root)
    box(f"cas_body{i}", x - 0.45, y - 0.3, ZC - 0.24, x + 0.45, y + 0.3, ZC, mat("cas_white", (0.95, 0.95, 0.94), 0.35), 0.01, parent=u)
    box(f"cas_panel{i}", x - 0.52, y - 0.36, ZC - 0.26, x + 0.52, y + 0.36, ZC - 0.235, mat("cas_white", (0.95, 0.95, 0.94), 0.35), 0.012, parent=u)
    for k in range(5): box(f"cas_slot{i}{k}", x - 0.42, y - 0.22 + k * 0.03, ZC - 0.262, x + 0.42, y - 0.205 + k * 0.03, ZC - 0.258, dark, parent=u)
    box(f"cas_vane{i}", x - 0.42, y + 0.12, ZC - 0.27, x + 0.42, y + 0.25, ZC - 0.262, mat("cas_white", (0.95, 0.95, 0.94), 0.35), 0.004, parent=u)
    anchor(f"cassette_{i}", x, y, ZC, 0.0, root)
# ---- the old way: two storage water heaters on the wash wall (shown only in that scene)
for i, x in enumerate((-1.0, 1.0)):
    hg = group(f"heater{i}", root)
    cyl(f"heater_body{i}", 0.2, 0.62, x, 11.33, 2.2, white, 40, "X", hg)
    for sx in (-1, 1): cyl(f"heater_cap{i}{sx}", 0.205, 0.03, x + sx * 0.31, 11.33, 2.2, mat("heater_grey", (0.7, 0.7, 0.7), 0.4), 40, "X", hg)
    cyl(f"heater_dial{i}", 0.04, 0.02, x + 0.15, 11.12, 2.2, dark, 24, "Y", hg)
    box(f"heater_led{i}", x - 0.2, 11.125, 2.08, x - 0.16, 11.13, 2.1, mat("heater_led", (1, 0.3, 0.1), emit=(1, 0.25, 0.05), emit_k=5), parent=hg)
    anchor(f"heater_{i}", x, 11.33, 2.2, 0.0, root)
# ---- the yard behind: concrete pad, a compound wall, the machine plinth
yard = group("yard", root)
box("yard_floor", -XW / 2 - 0.2, YD + 0.2, -0.05, XW / 2 + 0.2, YD + 3.8, 0.0, concrete, tile=2, parent=yard)
box("yard_wall_back", -XW / 2 - 0.2, YD + 3.8, 0, XW / 2 + 0.2, YD + 4.0, 1.8, plaster, tile=2, parent=yard)
for sx in (-1, 1): box(f"yard_wall{sx}", sx * (XW / 2) - (0.2 if sx < 0 else 0), YD + 0.2, 0, sx * (XW / 2) + (0 if sx < 0 else 0.2), YD + 4.0, 1.8, plaster, tile=2, parent=yard)
box("plinth", -3.4, YD + 1.2, 0.0, -0.4, YD + 2.6, 0.15, concrete, 0.01, tile=1, parent=yard)
anchor("avitor", -1.6, YD + 1.9, 0.15, 0.0, root)
anchor("tank", -3.0, YD + 1.9, 0.15, 0.0, root)
anchor("odu", 1.8, YD + 1.9, 0.0, 0.0, root)
anchor("wall_entry", -1.6, YD + 0.1, 3.2, 0.0, root)
# ---- the building above (residential society) and the street
upper = group("upper", root)
box("upper_body", -XW / 2 - 0.2, -0.2, ZH + 0.25, XW / 2 + 0.2, YD + 0.2, ZH + 12.25, beige, tile=3, parent=upper)
for fl in range(4):
    z0 = ZH + 0.6 + fl * 3.0
    for x0 in (-4.0, -1.2, 1.6):
        box(f"win{fl}{x0}", x0, -0.25, z0 + 0.6, x0 + 2.2, -0.19, z0 + 2.2, mat("win_glass", (0.25, 0.3, 0.34), 0.08, 0.3), parent=upper)
        box(f"winf{fl}{x0}", x0 - 0.05, -0.27, z0 + 0.55, x0 + 2.25, -0.23, z0 + 0.6, white, parent=upper)
        box(f"rail{fl}{x0}", x0 - 0.1, -0.75, z0 + 0.0, x0 + 2.3, -0.2, z0 + 0.12, plaster, parent=upper)
street = group("street", root)
box("sidewalk", -12, -3.0, -0.05, 12, 0.0, 0.12, concrete, tile=1.5, parent=street)
box("road", -30, -12, -0.08, 30, -3.0, -0.02, asphalt, tile=4, parent=street)
for x in range(-28, 30, 4): box(f"lane{x}", x, -7.6, -0.02, x + 2, -7.45, -0.015, white, parent=street)
anchor("street_cam", 0, -9, 1.6, 0, root)
for o in bpy.data.objects:
    if o.type == "MESH":
        md = o.modifiers.new("wn", "WEIGHTED_NORMAL"); md.keep_sharp = True
for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_extras=True)
print("done", OUT)
