"""fcu_ducted: Concealed ducted fan-coil unit with linear supply diffuser (Standard Kit, Tier 1).
Designed for luxury residences, hotel suites, and executive offices. Chilled-water hydronic unit (AVITOR loop).

Variants (roots spaced along X):
  STD_fcu_ducted__slim        (x = 0.0) : Ultra-slim 200 mm chassis (hotel guestroom / low bulkhead class)
                                          900 W x 620 D x 200 H body + 1000 mm 2-slot linear diffuser
  STD_fcu_ducted__high_static (x = 2.2) : High-static 260 mm chassis (high-CFM / multi-room class)
                                          1150 W x 750 D x 260 H body + 1200 mm 2-slot linear diffuser

Conventions (README.md):
- Metres, Z up, real-world scale.
- Front faces -Y (supply air throw direction towards the room).
- Origin: ceiling plane centre under the linear supply diffuser (z = 0 = underside of false ceiling).
  The linear slot diffuser sits flush at z = 0, throwing air into the room (-Y / -Z).
  The FCU chassis, insulated duct transition, water connections, and suspension rods sit above (+Z).
- Ports:
  PORT_chw_supply_1 (+X, 3/4" BSP brass female union)
  PORT_chw_return_1 (+X, 3/4" BSP brass female union)
  PORT_drain_1      (+X, UPVC socket Ø26 mm VP20)
  PORT_power_1      (-X, electrical box cable gland)

Build command:
cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/fcu_ducted/build.py
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, std_indoor as ind  # noqa: E402

PI = math.pi

# ---------------------------------------------------------------- materials
def get_materials():
    m = std.M
    P = std._principled
    S = std._srgb
    return dict(
        galv=m("galvanized"),
        steel=m("steel_brushed"),
        insul=m("insulation_black"),
        duct_wrap=P("duct_acoustic_wrap", S("#2D3136"), rough=0.75, noise=0.15, bump=0.12),
        fin=m("aluminium_fin"),
        cu=m("copper"),
        brass=m("brass"),
        diffuser_white=m("white_abs", rough=0.25, coat=0.2),
        slot_black=m("black_plastic", rough=0.5),
        drain_pvc=m("upvc_white"),
        drain_pan=P("drain_pan_poly", S("#6B7075"), rough=0.45, noise=0.08),
        fan_wheel=m("fan_blade"),
        fan_scroll=P("fan_scroll_galv", S("#989D9F"), rough=0.35, metal=0.85, noise=0.08),
        motor=P("fan_motor_case", S("#3B4045"), rough=0.4, metal=0.5, noise=0.05),
        filter_mesh=P("synthetic_filter_media", S("#D2D6DA"), rough=0.85, noise=0.2, bump=0.4),
        tag_bg=P("tag_plate", S("#F0F0EC"), rough=0.4, noise=0.01),
        tag_text=P("tag_ink", S("#18191A"), rough=0.5, noise=0.0),
        warn_yellow=P("electric_warn", S("#E5A920"), rough=0.35, noise=0.02),
        rubber_mount=m("rubber"),
    )

# ---------------------------------------------------------------- helpers
def _mesh_obj(name, bm, mat, parent, smooth=False, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def rbox(name, size, loc, mat, parent, bev=0.002, seg=2, rot=(0, 0, 0)):
    return std.rbox(name, size, loc, mat=mat, parent=parent, bev=bev, seg=seg, rot=rot)

def cyl(name, r, h, loc, mat, parent, axis="Z", verts=24, bev=0.001, seg=2):
    rot = {"Z": (0, 0, 0), "X": (0, PI / 2, 0), "Y": (PI / 2, 0, 0)}[axis]
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg)

def port_empty(name, loc, direction, parent):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "SINGLE_ARROW"
    e.empty_display_size = 0.04
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent
    e.location = loc
    v = Vector(direction).normalized()
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = v.to_track_quat("-Z", "Y")
    return e

def text_label(name, body, size, loc, parent, mat_text, mat_plate=None, plate_size=None, rot=(0, 0, 0)):
    if mat_plate and plate_size:
        rbox(name + "_bg", plate_size, loc, mat_plate, parent, bev=0.0004, seg=1, rot=rot)
    cu = bpy.data.curves.new(name + "_cu", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = 0.0004
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.materials.append(mat_text)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

# ---------------------------------------------------------------- linear slot diffuser
def build_linear_diffuser(parent, M, L, W, H_plenum, y_pos, z_ceiling):
    """Architectural 2-slot extruded linear ceiling diffuser + acoustic plenum boot."""
    # Outer white flange sitting flush at the false ceiling (z = z_ceiling)
    flange_t = 0.004
    flange_w = 0.024
    rbox("diffuser_flange_front", (L, flange_w, flange_t), (0, y_pos - W / 2 + flange_w / 2, z_ceiling - flange_t / 2), M["diffuser_white"], parent, bev=0.0008)
    rbox("diffuser_flange_back", (L, flange_w, flange_t), (0, y_pos + W / 2 - flange_w / 2, z_ceiling - flange_t / 2), M["diffuser_white"], parent, bev=0.0008)
    rbox("diffuser_endcap_L", (flange_w, W, flange_t), (-L / 2 + flange_w / 2, y_pos, z_ceiling - flange_t / 2), M["diffuser_white"], parent, bev=0.0008)
    rbox("diffuser_endcap_R", (flange_w, W, flange_t), (L / 2 - flange_w / 2, y_pos, z_ceiling - flange_t / 2), M["diffuser_white"], parent, bev=0.0008)

    # Centre T-bar between the two slots
    slot_gap = (W - 2 * flange_w - 0.012) / 2
    rbox("diffuser_center_tbar", (L - 2 * flange_w, 0.012, 0.018), (0, y_pos, z_ceiling + 0.007), M["diffuser_white"], parent, bev=0.0008)

    # Black aerodynamic directional deflector vanes inside each slot
    for s_idx, sy in enumerate((-1, 1)):
        slot_y = y_pos + sy * (slot_gap / 2 + 0.006)
        rbox(f"diffuser_vane_{s_idx}_A", (L - 2 * flange_w - 0.02, 0.003, 0.012),
             (0, slot_y - 0.004, z_ceiling + 0.009), M["slot_black"], parent, rot=(math.radians(18 * sy), 0, 0), bev=0.0004)
        rbox(f"diffuser_vane_{s_idx}_B", (L - 2 * flange_w - 0.02, 0.003, 0.012),
             (0, slot_y + 0.004, z_ceiling + 0.009), M["slot_black"], parent, rot=(-math.radians(18 * sy), 0, 0), bev=0.0004)

    # Supply plenum boot (insulated galvanised cushion head box above the diffuser)
    plenum_h = H_plenum
    plenum_w = W + 0.03
    plenum_l = L - 0.04
    plenum_z = z_ceiling + plenum_h / 2
    rbox("diffuser_plenum_box", (plenum_l, plenum_w, plenum_h), (0, y_pos, plenum_z), M["galv"], parent, bev=0.002)
    # Acoustic lining edge visible at bottom throat
    rbox("diffuser_acoustic_lining", (plenum_l - 0.02, plenum_w - 0.02, 0.006), (0, y_pos, z_ceiling + 0.006), M["insul"], parent, bev=0.001)

    # Circular/oval duct spigot on the back (+Y face) of the plenum box
    spigot_r = min(plenum_h * 0.42, 0.10)
    cyl("diffuser_plenum_spigot", spigot_r, 0.06, (0, y_pos + plenum_w / 2 + 0.03, plenum_z), M["galv"], parent, axis="Y", bev=0.001)

    # Diffuser hanger tabs
    for hx in (-1, 1):
        tab_x = hx * (plenum_l / 2 - 0.05)
        rbox(f"diffuser_hanger_tab_{hx}", (0.03, 0.03, 0.003), (tab_x, y_pos, z_ceiling + plenum_h + 0.0015), M["steel"], parent, bev=0.0005)
        cyl(f"diffuser_hanger_rod_{hx}", 0.004, 0.22, (tab_x, y_pos, z_ceiling + plenum_h + 0.11), M["steel"], parent, axis="Z", bev=0)

    return (0, y_pos + plenum_w / 2 + 0.06, plenum_z), spigot_r

# ---------------------------------------------------------------- fcu chassis
def build_fcu_body(parent, M, BW, BD, BH, z_bottom, y_chassis_front, is_high_static):
    """Concealed ducted fan coil unit chassis, coil, blowers, drain pan, and connections."""
    zc = z_bottom + BH / 2
    yc = y_chassis_front + BD / 2

    # Main galvanised sheet metal casing with stiffening cross-breaks
    rbox("fcu_casing", (BW, BD, BH), (0, yc, zc), M["galv"], parent, bev=0.003, seg=2)

    # Stiffening cross ribs on top panel
    rbox("casing_stiffener_diag1", (BW * 0.85, 0.015, 0.003), (0, yc, z_bottom + BH + 0.0015), M["galv"], parent, rot=(0, 0, math.radians(24)), bev=0.0006)
    rbox("casing_stiffener_diag2", (BW * 0.85, 0.015, 0.003), (0, yc, z_bottom + BH + 0.0015), M["galv"], parent, rot=(0, 0, -math.radians(24)), bev=0.0006)

    # Front supply air flange collar (-Y)
    collar_w = BW - 0.10
    collar_h = BH - 0.05
    rbox("supply_duct_collar", (collar_w, 0.04, collar_h), (0, y_chassis_front - 0.02, zc), M["galv"], parent, bev=0.002)
    # Sheet metal drive cleat flanges
    rbox("supply_collar_cleat_top", (collar_w + 0.02, 0.012, 0.008), (0, y_chassis_front - 0.02, zc + collar_h / 2 + 0.004), M["galv"], parent, bev=0.0008)
    rbox("supply_collar_cleat_bot", (collar_w + 0.02, 0.012, 0.008), (0, y_chassis_front - 0.02, zc - collar_h / 2 - 0.004), M["galv"], parent, bev=0.0008)

    # Rear return air plenum with filter slide rack (+Y)
    y_rear = y_chassis_front + BD
    rbox("return_plenum_box", (BW - 0.06, 0.08, BH - 0.04), (0, y_rear + 0.04, zc), M["galv"], parent, bev=0.002)
    # Synthetic pleated filter media inside filter frame
    rbox("return_filter_media", (BW - 0.08, 0.015, BH - 0.06), (0, y_rear + 0.07, zc), M["filter_mesh"], parent, bev=0.001)
    rbox("filter_slide_rail_top", (BW - 0.06, 0.02, 0.006), (0, y_rear + 0.07, zc + (BH - 0.06) / 2 + 0.003), M["galv"], parent, bev=0.0005)
    rbox("filter_slide_rail_bot", (BW - 0.06, 0.02, 0.006), (0, y_rear + 0.07, zc - (BH - 0.06) / 2 - 0.003), M["galv"], parent, bev=0.0005)

    # Insulated drain pan under coil (extends forward and to the piping side)
    pan_w = BW + 0.08
    pan_d = 0.22
    pan_h = 0.035
    pan_z = z_bottom - pan_h / 2
    rbox("condensate_drain_pan", (pan_w, pan_d, pan_h), (0.02, y_chassis_front + pan_d / 2 - 0.04, pan_z), M["drain_pan"], parent, bev=0.002)

    # 4 Corner suspension brackets (M10 rods to slab)
    rod_top = z_bottom + BH + 0.25
    bracket_offsets = [
        (-BW / 2 - 0.015, y_chassis_front + 0.06),
        (BW / 2 + 0.015, y_chassis_front + 0.06),
        (-BW / 2 - 0.015, y_rear - 0.06),
        (BW / 2 + 0.015, y_rear - 0.06),
    ]
    for b_idx, (bx, by) in enumerate(bracket_offsets):
        # Slotted steel bracket plate
        rbox(f"hanger_bracket_{b_idx}", (0.045, 0.05, 0.004), (bx, by, zc - 0.02), M["steel"], parent, bev=0.0008)
        # Threaded M10 rod
        cyl(f"suspension_rod_{b_idx}", 0.005, rod_top - z_bottom + 0.05, (bx, by, (rod_top + z_bottom - 0.05) / 2), M["steel"], parent, axis="Z", bev=0)
        # Neoprene anti-vibration washer
        cyl(f"vibration_isolator_{b_idx}", 0.012, 0.008, (bx, by, zc - 0.016), M["rubber_mount"], parent, axis="Z", bev=0.001)
        # Steel hex nut
        cyl(f"hanger_nut_{b_idx}", 0.009, 0.008, (bx, by, zc - 0.008), M["steel"], parent, axis="Z", verts=6, bev=0.0008)

    # Chilled water piping connections on +X side panel
    pipe_x = BW / 2
    y_coil = y_chassis_front + 0.12
    # Supply connection (lower)
    z_supp = z_bottom + 0.06
    cyl("chw_supply_stub", 0.014, 0.07, (pipe_x + 0.035, y_coil, z_supp), M["cu"], parent, axis="X", verts=18)
    cyl("chw_supply_hex_union", 0.019, 0.024, (pipe_x + 0.07, y_coil, z_supp), M["brass"], parent, axis="X", verts=6, bev=0.001)
    port_empty("PORT_chw_supply_1", (pipe_x + 0.085, y_coil, z_supp), (1, 0, 0), parent)
    text_label("tag_chw_in", "CHW IN", 0.009, (pipe_x + 0.045, y_coil, z_supp + 0.028), parent, M["tag_text"], M["tag_bg"], (0.001, 0.05, 0.018), rot=(0, 0, PI / 2))

    # Return connection (upper)
    z_ret = z_bottom + 0.13
    cyl("chw_return_stub", 0.014, 0.07, (pipe_x + 0.035, y_coil + 0.05, z_ret), M["cu"], parent, axis="X", verts=18)
    cyl("chw_return_hex_union", 0.019, 0.024, (pipe_x + 0.07, y_coil + 0.05, z_ret), M["brass"], parent, axis="X", verts=6, bev=0.001)
    port_empty("PORT_chw_return_1", (pipe_x + 0.085, y_coil + 0.05, z_ret), (1, 0, 0), parent)
    text_label("tag_chw_out", "CHW OUT", 0.009, (pipe_x + 0.045, y_coil + 0.05, z_ret + 0.028), parent, M["tag_text"], M["tag_bg"], (0.001, 0.055, 0.018), rot=(0, 0, PI / 2))

    # Manual / automatic air vent on top header
    cyl("header_air_vent", 0.007, 0.022, (pipe_x + 0.035, y_coil + 0.05, z_ret + 0.026), M["brass"], parent, axis="Z", verts=6, bev=0.001)

    # Condensate drain connection on +X side of drain pan
    z_drain = pan_z - 0.005
    cyl("condensate_drain_nipple", 0.013, 0.06, (pipe_x + 0.04, y_coil - 0.05, z_drain), M["drain_pvc"], parent, axis="X", verts=20, bev=0.001)
    cyl("drain_collar", 0.016, 0.012, (pipe_x + 0.015, y_coil - 0.05, z_drain), M["drain_pvc"], parent, axis="X", verts=20, bev=0.001)
    port_empty("PORT_drain_1", (pipe_x + 0.075, y_coil - 0.05, z_drain), (1, 0, 0), parent)
    text_label("tag_drain", "DRAIN", 0.008, (pipe_x + 0.035, y_coil - 0.05, z_drain + 0.022), parent, M["tag_text"], M["tag_bg"], (0.001, 0.045, 0.016), rot=(0, 0, PI / 2))

    # Electrical control terminal box on -X side
    ebox_w, ebox_d, ebox_h = 0.05, 0.16, 0.11
    rbox("electrical_enclosure", (ebox_w, ebox_d, ebox_h), (-BW / 2 - ebox_w / 2, yc, zc), M["galv"], parent, bev=0.0015)
    rbox("electrical_warn_sticker", (0.0008, 0.04, 0.04), (-BW / 2 - ebox_w - 0.0005, yc, zc), M["warn_yellow"], parent, bev=0, rot=(0, 0, PI / 2))
    # Cable gland
    cyl("power_gland_dome", 0.008, 0.015, (-BW / 2 - ebox_w / 2, yc - 0.05, zc - ebox_h / 2 - 0.008), M["slot_black"], parent, axis="Z", verts=16)
    port_empty("PORT_power_1", (-BW / 2 - ebox_w / 2, yc - 0.05, zc - ebox_h / 2 - 0.016), (0, 0, -1), parent)

    # Internal components: centrifugal blowers + cooling coil
    num_fans = 3 if is_high_static else 2
    fan_spacing = (BW - 0.20) / num_fans
    for f_idx in range(num_fans):
        fx = -((num_fans - 1) * fan_spacing) / 2 + f_idx * fan_spacing
        # Curved scroll housing
        rbox(f"centrifugal_scroll_{f_idx}", (fan_spacing * 0.72, 0.16, BH * 0.75), (fx, yc + 0.08, zc), M["fan_scroll"], parent, bev=0.012, seg=4)
        # Sirocco cylindrical fan wheel
        cyl(f"sirocco_wheel_{f_idx}", BH * 0.28, fan_spacing * 0.65, (fx, yc + 0.08, zc), M["fan_wheel"], parent, axis="X", verts=32, bev=0)

    # Cooling coil section with fin block and copper return hairpins
    rbox("fcu_cooling_coil_block", (BW - 0.14, 0.065, BH - 0.06), (0, y_coil, zc), M["fin"], parent, bev=0.001)
    # Hairpin return bends on +X side of coil
    for h_row in range(4 if is_high_static else 3):
        hz = z_bottom + 0.04 + h_row * 0.045
        std.torus(f"coil_return_bend_{h_row}", 0.012, 0.0045, (BW / 2 - 0.05, y_coil, hz), M["cu"], parent, rot=(PI / 2, 0, 0), major=16, minor=8)

    return (0, y_chassis_front, zc), collar_w, collar_h

# ---------------------------------------------------------------- duct transition
def build_connecting_duct(parent, M, p_diffuser, p_chassis, collar_w, collar_h, spigot_r):
    """Insulated acoustic supply duct boot connecting the FCU supply collar to the diffuser plenum."""
    # Front of chassis collar -> back of diffuser plenum spigot
    x0, y0, z0 = p_chassis
    x1, y1, z1 = p_diffuser
    dy = y0 - y1  # distance along Y

    # Insulated flexible / sheet metal transition boot
    trans_len = max(0.12, dy)
    yc = (y0 + y1) / 2
    zc = (z0 + z1) / 2
    rbox("supply_acoustic_duct_boot", (collar_w * 0.88, trans_len - 0.04, collar_h * 0.88), (0, yc, zc), M["duct_wrap"], parent, bev=0.015, seg=4)
    # Duct reinforcement tension straps / band clamps
    for s_step in (-0.28, 0.0, 0.28):
        sy = yc + s_step * (trans_len / 2)
        rbox(f"duct_reinforce_strap_{s_step}", (collar_w * 0.90, 0.016, collar_h * 0.90), (0, sy, zc), M["steel"], parent, bev=0.001)

# ---------------------------------------------------------------- full asset builder
def build_variant(variant_name, x_offset):
    M = get_materials()
    root = std.root(f"fcu_ducted__{variant_name}", loc=(x_offset, 0, 0))
    root["std_version"] = "v1"
    root["variant"] = variant_name

    is_high_static = (variant_name == "high_static")

    if not is_high_static:
        # SLIM: 200 mm chassis height, 1000 mm linear diffuser
        BW, BD, BH = 0.900, 0.620, 0.200
        diffuser_L, diffuser_W = 1.000, 0.115
        plenum_h = 0.160
        y_diffuser = 0.0
        y_chassis_front = 0.450
        z_bottom = 0.050   # chassis base is 50 mm above false ceiling
    else:
        # HIGH-STATIC: 260 mm chassis height, 1200 mm linear diffuser
        BW, BD, BH = 1.150, 0.750, 0.260
        diffuser_L, diffuser_W = 1.200, 0.140
        plenum_h = 0.210
        y_diffuser = 0.0
        y_chassis_front = 0.520
        z_bottom = 0.060

    # 1. Linear ceiling slot diffuser + plenum boot
    p_diffuser, spigot_r = build_linear_diffuser(root, M, diffuser_L, diffuser_W, plenum_h, y_diffuser, z_ceiling=0.0)

    # 2. Main FCU body, coil, blowers, drain pan, piping
    p_chassis, collar_w, collar_h = build_fcu_body(root, M, BW, BD, BH, z_bottom, y_chassis_front, is_high_static)

    # 3. Flexible acoustic transition duct
    build_connecting_duct(root, M, p_diffuser, p_chassis, collar_w, collar_h, spigot_r)

    return root

def main():
    std.reset()
    root_slim = build_variant("slim", x_offset=0.0)
    root_high = build_variant("high_static", x_offset=2.4)
    roots = [root_slim, root_high]

    print("STD fcu_ducted building and finishing...")
    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        tris = std.tri_count([r])
        print(f"  {r.name}: {d.x * 1000:.1f} x {d.y * 1000:.1f} x {d.z * 1000:.1f} mm, tris {tris}")

    res = int(os.environ.get("PROOF_RES", 720))
    samples = 48 if res >= 720 else 24

    # Export glb and blend without rendering standard proof
    st = std.finish("fcu_ducted", roots, here=HERE, glb=True, blend=True, do_proof=False)

    # Render proof using ceiling_proof (hides floor sweep and adds under-lights for negative elevation angles)
    ind.ceiling_proof(
        os.path.join(HERE, "proof.jpg"),
        roots,
        views=((-35, -8), (0, -4), (145, 10)),
        res=res,
        samples=samples,
    )
    print("FINISHED:", st)

if __name__ == "__main__":
    main()

