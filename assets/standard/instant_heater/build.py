"""AVITOR Standard Kit: instant_heater (Tier 2 comparison kit, asset #19).
Compact point-of-use electric instant water heater (3 Litres, 3.0 kW).
Regular-way instant hot water for kitchens, hand basins, and salons.

Real dimensions:
  - Racold Pronto Neo / Havells Instanio 3L: 205 x 165 x 340 mm.
  - 1/2" BSP brass water connections with safety relief valve.
  - Braided flexible jumper hoses and 16A power cord.

Origin: (0, 0, 0) at wall mounting plane. Front faces -Y into the room.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FONT_CANDIDATES = [
    os.path.join(REPO, "print", "stickers_v2", "fonts", "Inter-700.ttf"),
    os.path.join(REPO, "film", "brand", "fonts", "Figtree-600.ttf"),
    "/System/Library/Fonts/SFNS.ttf",
]
FONT = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    m_body = std.M("white_gloss")
    m_accent = std._principled("heater_accent_grey", S("#282A2D"), rough=0.35, noise=0.03)
    m_halo_active = std._principled("led_halo_red", S("#FF1A00"), rough=0.2, emis=S("#FF2200"), emis_s=18.0)
    m_halo_standby = std._principled("led_halo_blue", S("#00B0FF"), rough=0.2, emis=S("#00B0FF"), emis_s=14.0)
    m_pipe_blue = std.M("label_blue")
    m_pipe_red = std.M("label_red")
    m_braid = std._principled("mini_hose_braid", S("#B5B9BD"), rough=0.45, metal=0.9, noise=0.15)
    m_cable = std._principled("power_flex_white", S("#E8E8E4"), rough=0.38)
    m_clear_tube = std._principled("silicone_clear", S("#E8F0F2"), rough=0.1, trans=0.8, ior=1.45)

    return dict(
        body=m_body, accent=m_accent,
        halo_active=m_halo_active, halo_standby=m_halo_standby,
        pipe_blue=m_pipe_blue, pipe_red=m_pipe_red,
        braid=m_braid, cable=m_cable, clear_tube=m_clear_tube,
        brass=std.M("brass"), chrome=std.M("chrome"), stainless=std.M("stainless"),
        black=std.M("black_plastic"), bracket=std.M("galvanized")
    )

def cyl_axis(name, r, h, loc, mat, parent, axis="Y", verts=32, bev=0.001):
    rot = (math.pi / 2, 0, 0) if axis == "Y" else ((0, math.pi / 2, 0) if axis == "X" else (0, 0, 0))
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev)

def text_curve(name, text, size, loc, mat, parent, rot=(math.pi/2, 0, 0), align_x="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    if FONT:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x = align_x
    cu.align_y = "CENTER"
    cu.extrude = 0.0001
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def build_instant_heater(variant, x_off, M):
    root = std.root(f"instant_heater__{variant}", (x_off, 0, 0))

    # Casing dimensions: 205 mm W x 165 mm D x 340 mm H
    W = 0.205
    D = 0.165
    H = 0.340
    Y_c = -D / 2
    Z_c = 0.0

    # 1. Main outer casing (Sleek modern curved pill profile)
    body = std.rbox("heater_body", (W, D, H), (0, Y_c, Z_c), mat=M["body"], parent=root, bev=0.018, seg=4)

    # Front decorative graphite accent fascia insert with chrome outer bezel
    front_y = -D + 0.002
    std.rbox("front_accent_chrome", (W - 0.040, 0.004, H * 0.72 + 0.006), (0, front_y + 0.001, Z_c - 0.010), mat=M["chrome"], parent=root, bev=0.006)
    std.rbox("front_accent_fascia", (W - 0.045, 0.003, H * 0.72), (0, front_y, Z_c - 0.010), mat=M["accent"], parent=root, bev=0.006)

    # Rotary temperature adjustment knob at bottom of fascia
    cyl_axis("temp_knob_bezel", 0.018, 0.006, (0, front_y - 0.003, Z_c - 0.080), M["chrome"], root, axis="Y", verts=24, bev=0.001)
    cyl_axis("temp_knob", 0.015, 0.010, (0, front_y - 0.006, Z_c - 0.080), M["accent"], root, axis="Y", verts=24, bev=0.001)
    std.rbox("temp_notch", (0.002, 0.004, 0.006), (0, front_y - 0.012, Z_c - 0.080 + 0.011), mat=M["chrome"], parent=root, bev=0.0004)

    # Smart LED Halo ring (Illuminated temperature/status indicator)
    halo_mat = M["halo_active"] if variant == "active" else M["halo_standby"]
    std.torus("status_led_halo", 0.038, 0.003, (0, front_y - 0.002, Z_c + 0.045), mat=halo_mat, parent=root, rot=(math.pi/2, 0, 0), major=36, minor=10)
    cyl_axis("halo_centre_disc", 0.034, 0.003, (0, front_y - 0.001, Z_c + 0.045), M["accent"], root, axis="Y", verts=32)

    # Text & rating badges
    text_curve("txt_instant_brand", "INSTANT 3L", 0.0065, (0, front_y - 0.0025, Z_c + 0.045), M["body"], root)
    text_curve("txt_instant_rating", "3000 W • 6.5 BAR", 0.0035, (0, front_y - 0.0025, Z_c + 0.030), M["body"], root)
    text_curve("txt_instant_model", "HIGH SPEED THERMOSTAT", 0.0028, (0, front_y - 0.0025, Z_c - 0.065), M["body"], root)

    # 2. Bottom Water Plumbing Connections
    bot_z = Z_c - H / 2
    in_x = -0.040   # Cold water inlet (Blue)
    out_x = 0.040   # Hot water outlet (Red)
    conn_y = Y_c

    # Cold Inlet (Blue collar + 1/2" brass male nipple)
    cyl_axis("cold_inlet_collar", 0.016, 0.006, (in_x, conn_y, bot_z - 0.003), M["pipe_blue"], root, axis="Z", verts=24)
    cyl_axis("cold_inlet_nipple", 0.0105, 0.022, (in_x, conn_y, bot_z - 0.016), M["brass"], root, axis="Z", verts=24, bev=0.001)

    # Pressure Release Safety Valve on Cold Inlet
    prv_z = bot_z - 0.032
    std.rbox("prv_valve_body", (0.022, 0.022, 0.026), (in_x, conn_y, prv_z), mat=M["brass"], parent=root, bev=0.002)
    cyl_axis("prv_drain_spout", 0.0035, 0.012, (in_x - 0.012, conn_y, prv_z - 0.004), M["brass"], root, axis="X", verts=16)
    # Clear silicone drain tube
    pts_drain = [(in_x - 0.012, conn_y, prv_z - 0.004), (in_x - 0.025, conn_y, prv_z - 0.004), (in_x - 0.025, conn_y, bot_z - 0.120)]
    std.tube("prv_silicone_tube", pts_drain, 0.003, mat=M["clear_tube"], parent=root, bend=0.01)

    # Hot Outlet (Red collar + 1/2" brass male nipple)
    cyl_axis("hot_outlet_collar", 0.016, 0.006, (out_x, conn_y, bot_z - 0.003), M["pipe_red"], root, axis="Z", verts=24)
    cyl_axis("hot_outlet_nipple", 0.0105, 0.022, (out_x, conn_y, bot_z - 0.016), M["brass"], root, axis="Z", verts=24, bev=0.001)

    # Flexible Braided Stainless Mini-Hoses (250 mm) connecting down to wall angle stopcocks
    std.cyl("cold_hose_nut", 0.011, 0.012, (in_x, conn_y, prv_z - 0.016), mat=M["chrome"], parent=root, verts=6)
    cyl_axis("cold_hose_ferrule_top", 0.0085, 0.014, (in_x, conn_y, prv_z - 0.024), M["stainless"], root, axis="Z", verts=20)
    pts_cold_mini = [
        (in_x, conn_y, prv_z - 0.020),
        (in_x - 0.010, conn_y + 0.030, bot_z - 0.070),
        (in_x, -0.040, bot_z - 0.130),
        (in_x, -0.015, bot_z - 0.150)
    ]
    std.tube("hose_cold_braid_mini", pts_cold_mini, 0.0065, mat=M["braid"], parent=root, bend=0.025)
    cyl_axis("cold_hose_ferrule_bot", 0.0085, 0.014, (in_x, -0.018, bot_z - 0.146), M["stainless"], root, axis="Y", verts=20)

    std.cyl("hot_hose_nut", 0.011, 0.012, (out_x, conn_y, bot_z - 0.028), mat=M["chrome"], parent=root, verts=6)
    cyl_axis("hot_hose_ferrule_top", 0.0085, 0.014, (out_x, conn_y, bot_z - 0.036), M["stainless"], root, axis="Z", verts=20)
    pts_hot_mini = [
        (out_x, conn_y, bot_z - 0.032),
        (out_x + 0.010, conn_y + 0.030, bot_z - 0.070),
        (out_x, -0.040, bot_z - 0.130),
        (out_x, -0.015, bot_z - 0.150)
    ]
    std.tube("hose_hot_braid_mini", pts_hot_mini, 0.0065, mat=M["braid"], parent=root, bend=0.025)
    cyl_axis("hot_hose_ferrule_bot", 0.0085, 0.014, (out_x, -0.018, bot_z - 0.146), M["stainless"], root, axis="Y", verts=20)

    # Chrome wall angle stopcocks on the wall (y = 0)
    for x_pos, name in ((in_x, "stopcock_cold_mini"), (out_x, "stopcock_hot_mini")):
        std.cyl(f"{name}_flange", 0.022, 0.003, (x_pos, -0.002, bot_z - 0.150), mat=M["chrome"], parent=root, rot=(math.pi/2, 0, 0), verts=20)
        std.cyl(f"{name}_body", 0.010, 0.022, (x_pos, -0.012, bot_z - 0.150), mat=M["chrome"], parent=root, rot=(math.pi/2, 0, 0), verts=20)
        std.cyl(f"{name}_lever", 0.014, 0.008, (x_pos, -0.025, bot_z - 0.150), mat=M["chrome"], parent=root, rot=(math.pi/2, 0, 0), verts=12)

    # Wall mounting bracket on rear (y = 0)
    std.rbox("wall_bracket_plate", (W * 0.70, 0.008, 0.040), (0, -0.004, Z_c + 0.080), mat=M["bracket"], parent=root, bev=0.0015)
    cyl_axis("wall_screw_L", 0.0045, 0.006, (-0.055, -0.001, Z_c + 0.080), M["stainless"], root, axis="Y", verts=12)
    cyl_axis("wall_screw_R", 0.0045, 0.006, (0.055, -0.001, Z_c + 0.080), M["stainless"], root, axis="Y", verts=12)

    # Ports
    std.cyl("PORT_cold_in", 0.007, 0.002, (in_x, -0.015, bot_z - 0.150), mat=M["brass"], parent=root, rot=(0, 0, 0))
    std.cyl("PORT_hw_supply", 0.007, 0.002, (out_x, -0.015, bot_z - 0.150), mat=M["brass"], parent=root, rot=(0, 0, 0))

    # 3. Electrical Power Cord & Molded Plug with authentic 3 pins
    cord_x = 0.065
    cyl_axis("cord_gland", 0.0065, 0.012, (cord_x, conn_y + 0.020, bot_z - 0.006), M["black"], root, axis="Z", verts=16)
    pts_flex = [
        (cord_x, conn_y + 0.020, bot_z - 0.012),
        (cord_x + 0.025, conn_y + 0.040, bot_z - 0.050),
        (0.120, -0.030, bot_z - 0.090),
        (0.150, -0.020, bot_z - 0.120)
    ]
    std.tube("power_flex_cable", pts_flex, 0.004, mat=M["cable"], parent=root, bend=0.03)
    # Molded 16A 3-pin plug
    std.rbox("molded_plug", (0.032, 0.026, 0.042), (0.150, -0.020, bot_z - 0.135), mat=M["body"], parent=root, bev=0.003)
    cyl_axis("plug_pin_earth", 0.0042, 0.010, (0.150, -0.020 - 0.016, bot_z - 0.135 + 0.012), M["brass"], root, axis="Y", verts=16)
    cyl_axis("plug_pin_live", 0.0035, 0.009, (0.150 - 0.009, -0.020 - 0.016, bot_z - 0.135 - 0.008), M["brass"], root, axis="Y", verts=16)
    cyl_axis("plug_pin_neutral", 0.0035, 0.009, (0.150 + 0.009, -0.020 - 0.016, bot_z - 0.135 - 0.008), M["brass"], root, axis="Y", verts=16)

    return root

def main():
    std.reset()
    M = mats()

    r_active = build_instant_heater("active", 0.0, M)
    r_standby = build_instant_heater("standby", 0.35, M)
    roots = [r_active, r_standby]

    print("Building instant_heater...")
    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    st = std.finish("instant_heater", roots, here=HERE, glb=True, blend=True, do_proof=False)

    # Temporary studio wall backing plane behind y = 0 so stopcocks and wall brackets are grounded
    lo, hi = std.bbox(roots)
    wall_w = (hi.x - lo.x) + 0.60
    wall_h = (hi.z - lo.z) + 0.50
    wall_cx = (lo.x + hi.x) / 2
    wall_cz = (lo.z + hi.z) / 2
    mat_wall = std._principled("studio_wall_plaster", std._srgb("#E2E5E8"), rough=0.45, noise=0.02)
    wall = std.rbox("_studio_wall", (wall_w, 0.020, wall_h), (wall_cx, 0.012, wall_cz), mat=mat_wall, parent=None, bev=0.002)

    std.proof(os.path.join(HERE, "proof.jpg"), roots, views=((-30, 14), (0, 2), (32, 24)),
              res=720, samples=48, extra_dist=0.90)

    # Clean up temporary wall object
    bpy.data.objects.remove(wall, do_unlink=True)

    print("FINISHED instant_heater:", st)

if __name__ == "__main__":
    main()

