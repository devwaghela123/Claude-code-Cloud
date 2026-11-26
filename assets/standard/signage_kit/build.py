"""AVITOR Standard Kit: signage_kit (Tier 4 Exterior & Landscape, asset #94).
Commercial shopfront fascia signage, freestanding corporate wayfinding totem pylons, and architectural projecting blade signs.

Variants:
  1. back_lit_shop_fascia_brand_slot: Commercial shopfront LED fascia sign cabinet (~3000 x 800 x 150 mm)
     in dark architectural powder-coated extruded aluminium with hinged perimeter retainer bezel frame,
     internal high-density Samsung/Osram LED backlight strip module array on white reflector pan,
     swappable translucent opal acrylic diffuser face panel with standardized UV [0,1] brand map slot,
     raised 3D brushed-stainless/acrylic channel typography & geometric emblem, rear structural wall-mounting
     Z-cleat channels, and weatherproof IP67 MeanWell LED driver junction box with armoured power conduit.
  2. totem_pylon_wayfinding_blade: Freestanding corporate / commercial roadside wayfinding totem pylon sign
     (~1500 x 400 x 4200 mm) in brushed anodised aluminium and dark architectural bronze panels with recessed
     vertical edge-lit LED illumination slots, modular multi-tenant directory blades with directional arrows,
     laser-cut street/building number header, and heavy chamfered reinforced concrete base footing with
     exposed galvanized M20 anchor bolt baseplates and grounding lug.
  3. projecting_blade_sign_bracket: Double-sided architectural projecting blade sign (~800 x 100 x 800 mm)
     suspended from a heavy welded tubular steel cantilever wall bracket with laser-cut decorative gusset
     webbing, heavy 6-bolt masonry wall flange plate, dual forged steel eye-bolt suspension hangers,
     circular matte-black spun aluminium drum housing with perimeter halo-lit warm LED rim, and double-sided
     translucent opal acrylic circular brand face medallions with raised geometric monogram.

Sources:
  - SEGD (Society for Experiential Graphic Design) Architectural Wayfinding & Pylon Sign Standards.
  - Modulex / Spandex Commercial Extruded Aluminium Sign Box & Flex/Acrylic Fascia Systems (150 mm depth).
  - BS EN 12899 / IS 17000 Structural Wind-Load & Anchor Bolt Footing Standards for Freestanding Signs.
  - UL 48 / IEC 60598-1 Electric Signs & Outdoor IP67 LED Driver Enclosure Specifications.

Origin:
  - back_lit_shop_fascia_brand_slot: bottom-centre of rear wall mounting plane (body projects towards -Y).
  - totem_pylon_wayfinding_blade: bottom-centre of concrete footing on ground (z = 0).
  - projecting_blade_sign_bracket: bottom-centre of bracket assembly at wall plane.
  Front faces -Y (or readable from -Y). Metres, Z up.

Run: cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/signage_kit/build.py"
"""
import math, os, sys, time
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

PI = math.pi
FONT = os.path.join(REPO, "film", "brand", "fonts", "Figtree-600.ttf")

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=24, bev=0.0015, seg=2, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, PI / 2, 0)
        elif axis == "Y":
            rot = (PI / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def hex_bolt(name, r_stud, h_stud, af, h_head, loc, mat, parent, axis="Z"):
    r_head = (af / 2.0) / math.cos(PI / 6.0)
    if axis == "Z":
        cyl_axis(f"{name}_stud", r_stud, h_stud, loc, mat, parent, axis="Z", verts=12, bev=0.0005)
        return cyl_axis(f"{name}_head", r_head, h_head, (loc[0], loc[1], loc[2] + h_stud / 2 + h_head / 2),
                        mat, parent, axis="Z", verts=6, bev=0.0008)
    elif axis == "Y":
        cyl_axis(f"{name}_stud", r_stud, h_stud, loc, mat, parent, axis="Y", verts=12, bev=0.0005)
        return cyl_axis(f"{name}_head", r_head, h_head, (loc[0], loc[1] - h_stud / 2 - h_head / 2, loc[2]),
                        mat, parent, axis="Y", verts=6, bev=0.0008)
    else:
        cyl_axis(f"{name}_stud", r_stud, h_stud, loc, mat, parent, axis="X", verts=12, bev=0.0005)
        return cyl_axis(f"{name}_head", r_head, h_head, (loc[0] + h_stud / 2 + h_head / 2, loc[1], loc[2]),
                        mat, parent, axis="X", verts=6, bev=0.0008)

def uv_brand_panel(name, size, loc, mat, parent, bev=0.002):
    """Creates a rectangular acrylic face panel with a clean normalized [0,1] UV map on the front (-Y) face
    so any film/scene can drop in a brand texture slot without remapping."""
    w, d, h = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((w, d, h)), verts=bm.verts)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for loop in f.loops:
            vx, vy, vz = loop.vert.co
            if abs(f.normal.y) > 0.8:
                u = (vx / w) + 0.5
                v = (vz / h) + 0.5
            elif abs(f.normal.x) > 0.8:
                u = (vy / d) + 0.5
                v = (vz / h) + 0.5
            else:
                u = (vx / w) + 0.5
                v = (vy / d) + 0.5
            loop[uv_layer].uv = (u, v)
    ob = std._mesh_obj(name, bm, mat, parent, smooth=True)
    ob.location = loc
    if bev:
        std.bevel(ob, bev, 2)
    return ob

def text_3d(name, body, size, extrude, loc, rot, mat, parent, align_x="CENTER"):
    """Converts a 3D typography string into a clean low-poly mesh object (no live font curve dependencies)."""
    cu = bpy.data.curves.new(name + "_cu", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = 0.0
    cu.bevel_resolution = 0
    cu.resolution_u = 1 if size < 0.12 else 2
    cu.align_x = align_x
    cu.align_y = "CENTER"
    if os.path.exists(FONT):
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    tob = bpy.data.objects.new(name + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tob)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tob.evaluated_get(dg))
    bpy.data.objects.remove(tob, do_unlink=True)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    if mat is not None:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    return dict(
        # Architectural Metals
        frame_charcoal=std._principled("sk_frame_charcoal", S("#242629"), rough=0.36, metal=0.45, coat=0.15, noise=0.05),
        frame_bronze=std._principled("sk_dark_bronze", S("#382E28"), rough=0.34, metal=0.72, coat=0.20, noise=0.06),
        alu_brushed=std._principled("sk_alu_anodised", S("#C4C7CA"), rough=0.26, metal=0.92, noise=0.07),
        stainless=std.M("stainless"),
        galv=std.M("galvanized"),
        brass=std.M("brass"),
        steel_bracket=std._principled("sk_steel_bracket", S("#1E2022"), rough=0.42, metal=0.65, noise=0.06, bump=0.05),

        # Illuminated Brand Faces & LEDs
        brand_slot_opal=std._principled("sk_brand_face_slot", S("#F6F5F0"), rough=0.22, coat=0.40,
                                        emis=S("#FFFDF7"), emis_s=1.35, noise=0.02),
        medallion_opal=std._principled("sk_medallion_face_slot", S("#F4F2EB"), rough=0.20, coat=0.45,
                                       emis=S("#FFF9EC"), emis_s=1.45, noise=0.02),
        led_strip_cool=std._principled("sk_led_strip_cool", (1, 1, 1), rough=0.2, emis=(0.94, 0.97, 1.0), emis_s=5.5, noise=0.0),
        led_halo_warm=std._principled("sk_led_halo_warm", (1, 0.96, 0.88), rough=0.2, emis=(1.0, 0.91, 0.74), emis_s=6.0, noise=0.0),
        reflector_white=std._principled("sk_reflector_white", S("#F2F2EE"), rough=0.25, noise=0.03),
        channel_gold=std._principled("sk_channel_brass", S("#C89D54"), rough=0.24, metal=0.90, coat=0.25, noise=0.04),
        channel_dark=std._principled("sk_channel_dark", S("#1A1B1D"), rough=0.30, metal=0.30, coat=0.30, noise=0.03),
        accent_teal=std._principled("sk_accent_teal", S("#1B7A7E"), rough=0.28, coat=0.35, emis=S("#1B7A7E"), emis_s=0.8, noise=0.03),

        # Concrete & Hardware
        concrete_footing=std._principled("sk_concrete_footing", S("#86847E"), rough=0.82, noise=0.16, bump=0.08),
        rubber_gasket=std.M("rubber"),
    )

# ---------------------------------------------------------------- Variant 1: back_lit_shop_fascia_brand_slot
def build_shop_fascia(cx, M):
    """Variant 1: Commercial shopfront LED fascia sign cabinet (3000 x 800 x 150 mm)
    in powder-coated aluminium with extruded retainer frame, internal LED backlight strip array,
    and swappable translucent acrylic face panel with standardized UV brand map slot.
    Elevated smoothly on subtle display stanchions so its bottom sits at z = 0.0 (or wall-mounted).
    """
    root = std.root("signage_kit__back_lit_shop_fascia_brand_slot", loc=(cx, 0, 0))

    W, D, H = 3.000, 0.150, 0.800
    frame_w = 0.045    # perimeter retainer bezel width (45 mm)
    frame_d = 0.150
    z0 = 0.0           # bottom of cabinet at z = 0, top at z = 0.800 m
    zc = z0 + H / 2.0  # 0.400 m
    yc = -D / 2.0      # back face at y = 0, front face at y = -0.150 m

    # 1. Rear Structural Sheet-Metal Cabinet Pan & Wall Mounting Z-Cleat Channels
    std.rbox("fascia_rear_pan", (W - 0.012, 0.018, H - 0.012), (0, -0.014, zc),
             mat=M["frame_charcoal"], parent=root, bev=0.002)
    # Two full-width rear galvanized French-cleat / Z-bracket mounting rails at y = -0.003
    for zy in (z0 + 0.160, z0 + H - 0.160):
        std.rbox(f"fascia_wall_cleat_{zy:.2f}", (W - 0.120, 0.010, 0.050), (0, -0.005, zy),
                 mat=M["galv"], parent=root, bev=0.0015)
        for bx in (-1.25, -0.45, 0.45, 1.25):
            hex_bolt(f"fascia_cleat_bolt_{zy:.2f}_{bx:.2f}", 0.005, 0.014, 0.016, 0.006,
                     (bx, -0.002, zy), M["stainless"], root, axis="Y")

    # 2. Internal White Reflector Tray & High-Density LED Backlight Strip Array (inside cabinet behind acrylic face)
    std.rbox("fascia_reflector_pan", (W - 2 * frame_w, 0.004, H - 2 * frame_w), (0, -0.028, zc),
             mat=M["reflector_white"], parent=root, bev=0.001)
    # 5 horizontal LED rigid lightbars with optical lens domes (visible as subtle backlight array & edge detail)
    for row_i in range(5):
        zl = z0 + 0.130 + row_i * 0.135
        std.rbox(f"fascia_led_bar_pcb_{row_i}", (W - 0.180, 0.004, 0.018), (0, -0.033, zl),
                 mat=M["alu_brushed"], parent=root, bev=0.0008)
        std.rbox(f"fascia_led_emitter_strip_{row_i}", (W - 0.200, 0.005, 0.010), (0, -0.037, zl),
                 mat=M["led_strip_cool"], parent=root, bev=0.0008)

    # 3. Extruded Powder-Coated Aluminium Perimeter Cabinet Box & Hinged Front Retainer Bezel
    # Top, Bottom, Left, Right main cabinet extrusions (130 mm deep)
    cab_d = 0.126
    yc_cab = -0.008 - cab_d / 2.0
    std.rbox("fascia_cabinet_top", (W, cab_d, frame_w), (0, yc_cab, z0 + H - frame_w / 2),
             mat=M["frame_charcoal"], parent=root, bev=0.003)
    std.rbox("fascia_cabinet_bot", (W, cab_d, frame_w), (0, yc_cab, z0 + frame_w / 2),
             mat=M["frame_charcoal"], parent=root, bev=0.003)
    std.rbox("fascia_cabinet_left", (frame_w, cab_d, H - 2 * frame_w), (-W / 2 + frame_w / 2, yc_cab, zc),
             mat=M["frame_charcoal"], parent=root, bev=0.003)
    std.rbox("fascia_cabinet_right", (frame_w, cab_d, H - 2 * frame_w), (W / 2 - frame_w / 2, yc_cab, zc),
             mat=M["frame_charcoal"], parent=root, bev=0.003)

    # Front Hinged Retainer Bezel Frame (22 mm deep, with shadow-gap reveal at y = -0.136)
    bez_d = 0.020
    yc_bez = -D + bez_d / 2.0
    std.rbox("fascia_retainer_top", (W, bez_d, frame_w), (0, yc_bez, z0 + H - frame_w / 2),
             mat=M["frame_charcoal"], parent=root, bev=0.0025)
    std.rbox("fascia_retainer_bot", (W, bez_d, frame_w), (0, yc_bez, z0 + frame_w / 2),
             mat=M["frame_charcoal"], parent=root, bev=0.0025)
    std.rbox("fascia_retainer_left", (frame_w, bez_d, H - 2 * frame_w), (-W / 2 + frame_w / 2, yc_bez, zc),
             mat=M["frame_charcoal"], parent=root, bev=0.0025)
    std.rbox("fascia_retainer_right", (frame_w, bez_d, H - 2 * frame_w), (W / 2 - frame_w / 2, yc_bez, zc),
             mat=M["frame_charcoal"], parent=root, bev=0.0025)

    # EPDM weatherproof perimeter glazing gasket around inner bezel aperture
    g_w = W - 2 * frame_w
    g_h = H - 2 * frame_w
    std.rbox("fascia_gasket_top", (g_w, 0.006, 0.006), (0, -D + 0.016, z0 + H - frame_w - 0.003),
             mat=M["rubber_gasket"], parent=root, bev=0.001)
    std.rbox("fascia_gasket_bot", (g_w, 0.006, 0.006), (0, -D + 0.016, z0 + frame_w + 0.003),
             mat=M["rubber_gasket"], parent=root, bev=0.001)

    # Top piano-hinge knuckles & side security Allen retainer screws
    for hx in (-1.10, -0.35, 0.35, 1.10):
        cyl_axis(f"fascia_hinge_knuckle_{hx:.2f}", 0.007, 0.065, (hx, -D + 0.022, z0 + H + 0.002),
                 M["stainless"], root, axis="X", verts=14, bev=0.001)
    for sx in (-1, 1):
        for sz in (z0 + 0.18, z0 + H - 0.18):
            cyl_axis(f"fascia_retainer_screw_{sx}_{sz:.2f}", 0.005, 0.006,
                     (sx * (W / 2 + 0.001), yc_bez, sz), M["stainless"], root, axis="X", verts=12, bev=0.0008)

    # 4. Swappable Translucent Opal Acrylic Brand Slot Face Panel (Normalized [0,1] UV Map Slot)
    uv_brand_panel("BRAND_SLOT_fascia_face", (g_w + 0.004, 0.010, g_h + 0.004),
                   (0, -D + 0.020, zc), M["brand_slot_opal"], root, bev=0.0015)

    # 5. Dimensional Architectural Channel Letters & Brand Emblem (Unbranded generic architectural flagship look)
    # Left architectural geometric diamond-ring emblem
    ex = -1.02
    std.torus("fascia_emblem_outer_ring", 0.175, 0.016, (ex, -D + 0.008, zc),
              mat=M["channel_gold"], parent=root, rot=(PI / 2, 0, 0), major=40, minor=10)
    std.rbox("fascia_emblem_diamond", (0.175, 0.018, 0.175), (ex, -D + 0.007, zc),
             mat=M["accent_teal"], parent=root, rot=(0, PI / 4, 0), bev=0.003)
    std.rbox("fascia_emblem_core", (0.085, 0.022, 0.085), (ex, -D + 0.004, zc),
             mat=M["channel_dark"], parent=root, rot=(0, PI / 4, 0), bev=0.002)

    # Vertical divider bar
    std.rbox("fascia_brand_divider", (0.008, 0.016, 0.420), (-0.70, -D + 0.008, zc),
             mat=M["channel_gold"], parent=root, bev=0.0015)

    # Raised 3D Brushed Brass / Dark Channel Typography ("ATELIER MERIDIAN" / "ARCHITECTURE · DESIGN · LIVING")
    text_3d("fascia_title_text", "MERIDIAN PLAZA", 0.215, 0.016, (0.28, -D + 0.014, zc + 0.065),
            (PI / 2, 0, 0), M["channel_dark"], root, align_x="CENTER")
    text_3d("fascia_subtitle_text", "COMMERCIAL  ·  RETAIL  ·  GALLERY", 0.072, 0.010, (0.28, -D + 0.014, zc - 0.145),
            (PI / 2, 0, 0), M["channel_gold"], root, align_x="CENTER")

    # 6. Rear IP67 Weatherproof LED Driver Enclosure & Flexible Conduit (on back left corner)
    std.rbox("fascia_driver_box", (0.240, 0.045, 0.130), (-1.18, -0.022, z0 + 0.18),
             mat=M["alu_brushed"], parent=root, bev=0.003)
    cyl_axis("fascia_power_gland", 0.012, 0.024, (-1.31, -0.022, z0 + 0.18),
             M["rubber_gasket"], root, axis="X", verts=12, bev=0.001)

    return root

# ---------------------------------------------------------------- Variant 2: totem_pylon_wayfinding_blade
def build_totem_pylon(cx, M):
    """Variant 2: Freestanding corporate / commercial roadside totem pylon sign (1500 x 400 x 4200 mm)
    in brushed aluminium and dark bronze panels with internal illumination slots,
    multi-tenant directory louvres, and concrete base footing.
    """
    root = std.root("signage_kit__totem_pylon_wayfinding_blade", loc=(cx, 0, 0))

    # Total height = 4.200 m (0.300 m concrete footing + 3.900 m pylon superstructure)
    W_foot, D_foot, H_foot = 1.500, 0.400, 0.280
    W_pylon, D_pylon = 1.320, 0.300
    H_total = 4.200

    # 1. Chamfered Reinforced Concrete Base Footing (1500 x 400 x 280 mm H)
    std.rbox("totem_concrete_footing", (W_foot, D_foot, H_foot), (0, 0, H_foot / 2.0),
             mat=M["concrete_footing"], parent=root, bev=0.010)
    # Chamfered concrete plinth transition collar
    std.rbox("totem_concrete_collar", (W_foot - 0.080, D_foot - 0.040, 0.040), (0, 0, H_foot + 0.015),
             mat=M["concrete_footing"], parent=root, bev=0.008)

    # Heavy Galvanized Structural Steel Baseplates & 8x M20 Anchor Studs with Leveling Nuts
    z_bp = H_foot + 0.035
    for sx in (-0.48, 0.48):
        std.rbox(f"totem_anchor_plate_{sx:.2f}", (0.280, 0.340, 0.018), (sx, 0, z_bp),
                 mat=M["galv"], parent=root, bev=0.002)
        for bx in (-0.105, 0.105):
            for by in (-0.130, 0.130):
                hex_bolt(f"totem_anchor_bolt_{sx:.2f}_{bx:.2f}_{by:.2f}", 0.010, 0.045, 0.030, 0.014,
                         (sx + bx, by, z_bp + 0.015), M["stainless"], root, axis="Z")

    # 2. Twin Vertical Brushed Anodised Aluminium Structural Side Columns & Top Crown Cap
    z_col_bot = z_bp + 0.009
    h_col = H_total - z_col_bot - 0.060
    z_col_mid = z_col_bot + h_col / 2.0
    col_w = 0.150
    for sx in (-1, 1):
        x_col = sx * (W_pylon / 2.0 - col_w / 2.0)
        std.rbox(f"totem_side_column_{sx}", (col_w, D_pylon, h_col), (x_col, 0, z_col_mid),
                 mat=M["alu_brushed"], parent=root, bev=0.005)
        # Recessed vertical LED edge-illumination slot running full height of each column
        x_slot = sx * (W_pylon / 2.0 - col_w + 0.012)
        for sy in (-1, 1):
            std.rbox(f"totem_vert_led_slot_{sx}_{sy}", (0.016, 0.012, h_col - 0.120),
                     (x_slot, sy * (D_pylon / 2.0 - 0.018), z_col_mid),
                     mat=M["led_halo_warm"], parent=root, bev=0.001)

    # Top Architectural Brushed Aluminium & Dark Bronze Crown Cap (z = 4.140 to 4.200 m)
    std.rbox("totem_crown_architrave", (W_pylon + 0.040, D_pylon + 0.030, 0.060),
             (0, 0, H_total - 0.030), mat=M["frame_bronze"], parent=root, bev=0.004)
    std.rbox("totem_crown_led_band", (W_pylon - 0.020, D_pylon + 0.016, 0.018),
             (0, 0, H_total - 0.072), mat=M["led_halo_warm"], parent=root, bev=0.001)

    # 3. Core Dark Architectural Bronze Cladding Spine (between columns)
    core_w = W_pylon - 2 * col_w + 0.020
    std.rbox("totem_bronze_core", (core_w, D_pylon - 0.040, h_col), (0, 0, z_col_mid),
             mat=M["frame_bronze"], parent=root, bev=0.004)

    # 4. Upper Illuminated Header Module (Street Number & Primary Complex Identity, z = 3.35 to 4.02 m)
    z_hdr = 3.68
    std.rbox("totem_header_cassette", (core_w + 0.020, D_pylon + 0.012, 0.620), (0, 0, z_hdr),
             mat=M["frame_charcoal"], parent=root, bev=0.004)
    for sy in (-1, 1):
        rot_f = (PI / 2, 0, 0) if sy == -1 else (PI / 2, 0, PI)
        y_face = sy * (D_pylon / 2.0 + 0.008)
        # Illuminated opal acrylic address badge & brand header
        uv_brand_panel(f"BRAND_SLOT_totem_header_{sy}", (core_w - 0.060, 0.010, 0.520),
                       (0, y_face, z_hdr), M["brand_slot_opal"], root, bev=0.002)
        text_3d(f"totem_header_num_{sy}", "108", 0.210, 0.012,
                (-0.26 * (-sy), y_face + sy * 0.008, z_hdr + 0.070), rot_f, M["channel_dark"], root)
        text_3d(f"totem_header_title_{sy}", "ONE HORIZON", 0.105, 0.010,
                (0.14 * (-sy), y_face + sy * 0.008, z_hdr + 0.110), rot_f, M["channel_dark"], root)
        text_3d(f"totem_header_sub_{sy}", "TECH PARK  ·  TOWER A–C", 0.052, 0.008,
                (0.0, y_face + sy * 0.008, z_hdr - 0.130), rot_f, M["channel_gold"], root)

    # 5. Multi-Tenant Modular Wayfinding Directory Blades (6 Extruded Louvred Blades with Illuminated Slots)
    # Spanning z = 1.05 m to z = 3.10 m
    tenant_labels = [
        ("TOWER A   EXECUTIVE OFFICES", "↑"),
        ("TOWER B   INNOVATION LABS", "←"),
        ("TOWER C   CONFERENCE SUITES", "→"),
        ("ATRIUM    RETAIL & DINING", "↑"),
        ("LEVEL B1  VISITOR PARKING", "←"),
        ("GATE 02   SERVICE & LOGISTICS", "→"),
    ]
    for idx, (label_txt, arrow_txt) in enumerate(tenant_labels):
        zb = 3.02 - idx * 0.360
        # Extruded brushed aluminium tenant blade cassette wrapping across pylon core
        std.rbox(f"totem_tenant_blade_{idx}", (core_w + 0.030, D_pylon + 0.020, 0.250), (0, 0, zb),
                 mat=M["alu_brushed"], parent=root, bev=0.003)
        # Dark bronze shadow-reveal divider strip below each blade
        std.rbox(f"totem_blade_reveal_led_{idx}", (core_w - 0.020, D_pylon + 0.008, 0.018), (0, 0, zb - 0.142),
                 mat=M["led_strip_cool"], parent=root, bev=0.001)
        # Directional accent pill + engraved typography on both front (-Y) and back (+Y)
        for sy in (-1, 1):
            rot_f = (PI / 2, 0, 0) if sy == -1 else (PI / 2, 0, PI)
            yf = sy * (D_pylon / 2.0 + 0.012)
            # Dark bronze directional arrow badge on right side of blade
            ax_pos = 0.38 * (-sy)
            std.rbox(f"totem_arrow_badge_{idx}_{sy}", (0.160, 0.008, 0.180), (ax_pos, yf, zb),
                     mat=M["frame_charcoal"], parent=root, bev=0.002)
            text_3d(f"totem_arrow_glyph_{idx}_{sy}", arrow_txt, 0.115, 0.008,
                    (ax_pos, yf + sy * 0.006, zb), rot_f, M["brand_slot_opal"], root)
            text_3d(f"totem_tenant_txt_{idx}_{sy}", label_txt, 0.054, 0.006,
                    (-0.08 * (-sy), yf + sy * 0.004, zb), rot_f, M["channel_dark"], root)

    # 6. Lower Architectural Louvred Base Grille (z = 0.42 to 0.82 m, ventilation for internal LED transformers)
    for lk in range(5):
        zl = 0.46 + lk * 0.075
        std.rbox(f"totem_base_louvre_{lk}", (core_w - 0.040, D_pylon - 0.010, 0.032), (0, 0, zl),
                 mat=M["alu_brushed"], parent=root, bev=0.002)

    return root

# ---------------------------------------------------------------- Variant 3: projecting_blade_sign_bracket
def build_projecting_blade(cx, M):
    """Variant 3: Double-sided architectural projecting blade sign (~800 x 100 x 800 mm)
    suspended from a welded tubular steel cantilever wall bracket with decorative gussets,
    perimeter halo-lit LED rim, and circular brand face medallion.
    """
    root = std.root("signage_kit__projecting_blade_sign_bracket", loc=(cx, 0, 0))

    # Overall envelope: ~800 mm W (along X/cantilever) x 100 mm D (drum thickness) x 800 mm H
    # Oriented so the wall mounting bracket sits on the right (+X = +0.40 m) and cantilevers left (-X)
    # so the double-sided circular medallion faces -Y (front camera) and +Y (rear camera) for maximum legibility!
    x_wall = 0.390
    x_drum = -0.035    # Drum center (drum diameter = 640 mm -> R = 0.320 m, left edge at -0.355 m)
    z_drum = 0.355     # Drum bottom at 0.035 m, top at 0.675 m, cantilever arm at z = 0.755 m (total H = 0.800 m)
    r_drum = 0.320
    th_drum = 0.100    # 100 mm drum thickness along Y

    # 1. Heavy Welded Steel Wall-Mounting Flange Plate (at x = x_wall = +0.390 m)
    w_plate_d = 0.140  # along Y
    w_plate_h = 0.800  # z = 0.000 to 0.800 m
    std.rbox("blade_wall_flange_plate", (0.016, w_plate_d, w_plate_h), (x_wall - 0.008, 0, w_plate_h / 2.0),
             mat=M["steel_bracket"], parent=root, bev=0.002)
    # 8 Stainless M12 masonry anchor bolts along wall flange plate
    for bz in (0.065, 0.280, 0.520, 0.735):
        for by in (-0.045, 0.045):
            hex_bolt(f"blade_wall_bolt_{bz:.2f}_{by:.2f}", 0.006, 0.018, 0.018, 0.008,
                     (x_wall - 0.016, by, bz), M["stainless"], root, axis="X")

    # 2. Welded Tubular Steel Cantilever Arm & Decorative Laser-Cut Gusset Webbing
    # Top horizontal box-section cantilever arm (50 x 50 mm RHS tube from x_wall to x = -0.395 m at z = 0.755 m)
    arm_len = 0.785
    x_arm_mid = x_wall - arm_len / 2.0
    z_arm = 0.755
    std.rbox("blade_cantilever_arm", (arm_len, 0.050, 0.050), (x_arm_mid, 0, z_arm),
             mat=M["steel_bracket"], parent=root, bev=0.003)
    # Decorative pyramid end-cap finial on cantilever tip (x = -0.395 m)
    std.rbox("blade_arm_endcap", (0.018, 0.062, 0.062), (x_wall - arm_len - 0.006, 0, z_arm),
             mat=M["brass"], parent=root, bev=0.003)

    # Diagonal tubular compression strut + decorative perforated gusset web between wall plate and arm
    strut_pts = [
        Vector((x_wall - 0.012, 0, 0.420)),
        Vector((x_wall - 0.340, 0, z_arm - 0.020)),
    ]
    std.tube("blade_diagonal_strut", strut_pts, r=0.016, mat=M["steel_bracket"], parent=root, res=12)

    # Decorative steel gusset plate with 3 circular lightening holes in upper corner
    std.rbox("blade_gusset_web", (0.240, 0.010, 0.220), (x_wall - 0.130, 0, 0.620),
             mat=M["steel_bracket"], parent=root, bev=0.002)
    for gx, gz, gr in ((x_wall - 0.075, 0.660, 0.032), (x_wall - 0.155, 0.675, 0.024), (x_wall - 0.070, 0.575, 0.022)):
        cyl_axis(f"blade_gusset_boss_{gx:.2f}_{gz:.2f}", gr, 0.014, (gx, 0, gz),
                 M["brass"], root, axis="Y", verts=20, bev=0.0015)

    # Lower horizontal stabilizer tie-bar from wall plate to drum rim (at z = z_drum = 0.355 m)
    tie_len = (x_wall - 0.012) - (x_drum + r_drum)
    std.rbox("blade_lower_stabilizer", (tie_len + 0.020, 0.032, 0.032),
             (x_drum + r_drum + tie_len / 2.0, 0, z_drum), mat=M["steel_bracket"], parent=root, bev=0.002)

    # 3. Dual Forged Eye-Bolt & Clevis Suspension Hangers (suspending drum from top cantilever arm)
    for hx in (x_drum - 0.155, x_drum + 0.155):
        z_rim_top = z_drum + math.sqrt(max(0.01, r_drum ** 2 - (hx - x_drum) ** 2))
        h_hang = (z_arm - 0.025) - z_rim_top
        z_hang_mid = (z_arm - 0.025 + z_rim_top) / 2.0
        # Upper clevis bracket on arm
        std.rbox(f"blade_hanger_clevis_top_{hx:.2f}", (0.036, 0.058, 0.024), (hx, 0, z_arm - 0.028),
                 mat=M["brass"], parent=root, bev=0.002)
        # Stainless drop rod
        cyl_axis(f"blade_hanger_rod_{hx:.2f}", 0.009, h_hang, (hx, 0, z_hang_mid),
                 M["stainless"], root, axis="Z", verts=16, bev=0.001)
        # Lower saddle lug on drum rim
        std.rbox(f"blade_hanger_lug_bot_{hx:.2f}", (0.036, 0.058, 0.024), (hx, 0, z_rim_top + 0.006),
                 mat=M["brass"], parent=root, bev=0.002)

    # 4. Double-Sided Circular Spun-Aluminium Drum Cabinet & Perimeter Halo-Lit LED Rim
    # Outer dark architectural drum shell (R = 0.320 m, depth = 0.100 m along Y)
    cyl_axis("blade_drum_housing", r_drum, th_drum - 0.016, (x_drum, 0, z_drum),
             M["frame_charcoal"], root, axis="Y", verts=64, bev=0.003)

    # Recessed Perimeter Halo-Lit Warm LED Rim Channel around drum circumference
    cyl_axis("blade_halo_led_band", r_drum + 0.002, 0.022, (x_drum, 0, z_drum),
             M["led_halo_warm"], root, axis="Y", verts=64, bev=0.001)

    # Front & Back Brushed Brass Retainer Bezel Rings (at y = ±0.044 m)
    for sy in (-1, 1):
        std.torus(f"blade_bezel_ring_{sy}", r_drum - 0.008, 0.012,
                  (x_drum, sy * (th_drum / 2.0 - 0.006), z_drum),
                  mat=M["channel_gold"], parent=root, rot=(PI / 2, 0, 0), major=64, minor=12)

    # 5. Double-Sided Translucent Opal Acrylic Circular Brand Medallion Faces + Raised Emblem
    for sy in (-1, 1):
        yf = sy * (th_drum / 2.0 - 0.004)
        rot_f = (PI / 2, 0, 0) if sy == -1 else (PI / 2, 0, PI)
        # Opal acrylic circular face disc
        cyl_axis(f"BRAND_SLOT_blade_medallion_{sy}", r_drum - 0.016, 0.008, (x_drum, yf, z_drum),
                 M["medallion_opal"], root, axis="Y", verts=64, bev=0.0015)
        # Inner decorative concentric brass pinstripe ring
        std.torus(f"blade_inner_pinstripe_{sy}", r_drum - 0.055, 0.004,
                  (x_drum, yf + sy * 0.005, z_drum),
                  mat=M["channel_gold"], parent=root, rot=(PI / 2, 0, 0), major=56, minor=8)
        # Raised geometric compass/starburst emblem + typography on medallion
        std.rbox(f"blade_medallion_diamond_{sy}", (0.140, 0.010, 0.140),
                 (x_drum, yf + sy * 0.006, z_drum + 0.055),
                 mat=M["accent_teal"], parent=root, rot=(0, PI / 4, 0), bev=0.002)
        text_3d(f"blade_medallion_monogram_{sy}", "M", 0.110, 0.010,
                (x_drum, yf + sy * 0.010, z_drum + 0.055), rot_f, M["channel_dark"], root)
        text_3d(f"blade_medallion_title_{sy}", "MERIDIAN", 0.068, 0.008,
                (x_drum, yf + sy * 0.008, z_drum - 0.085), rot_f, M["channel_dark"], root)
        text_3d(f"blade_medallion_sub_{sy}", "EST · 2026", 0.036, 0.006,
                (x_drum, yf + sy * 0.008, z_drum - 0.155), rot_f, M["channel_gold"], root)

    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building signage_kit (3 variants)...")
    r_fascia  = build_shop_fascia(-2.80, M)
    r_totem   = build_totem_pylon(0.00, M)
    r_blade   = build_projecting_blade(1.90, M)
    roots = [r_fascia, r_totem, r_blade]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total signage_kit tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("signage_kit", roots, here=HERE,
                    proof_views=((-32, 12), (0, 6), (148, 14)),
                    res=720, samples=48, extra_dist=1.08)
    elapsed = time.time() - t0
    print(f"FINISHED signage_kit: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
