"""controller_panel: AVITOR smart wall controller / thermostat (Standard Kit, Tier 1, #8).
Controls room climate (air cooling/heating) and hot water temperature simultaneously.

Variants:
  STD_controller_panel__white (x = 0.0)   : Premium matte white bezel with glossy black glass face
  STD_controller_panel__black (x = 0.25)  : Architectural obsidian/anodised bezel with smoked glass face

Dimensions (SPEC.md):
  85 mm W x 85 mm H x 22 mm D (Daikin Madoka BRC1H class; standard 86 mm architectural box).
  Circular display Ø48 mm with high-contrast OLED typography (21°C room, 52°C water, mode icons).
  Capacitive touch controls (+, -, Mode, Power).
Origin: wall plane centre (y = 0), unit stands proud towards -Y.
Build: cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/controller_panel/build.py
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402

PI = math.pi
W, H, D = 0.085, 0.085, 0.022
CORNER_R = 0.012

def mats():
    m = std.M
    P = std._principled
    S = std._srgb
    return dict(
        bezel_white=m("white_abs", rough=0.25, coat=0.3),
        bezel_black=P("bezel_anodized_black", S("#1E2022"), rough=0.3, metal=0.8, noise=0.05),
        glass_face=P("controller_glass", S("#060708"), rough=0.04, coat=1.0, noise=0.0),
        display_bg=P("oled_display_bg", S("#040506"), rough=0.1, noise=0.0),
        screen_lit_white=P("oled_lit_white", S("#FFFFFF"), rough=0.4, emis=S("#FFFFFF"), emis_s=5.0, noise=0.0),
        screen_lit_blue=P("oled_lit_blue", S("#4AA3DF"), rough=0.4, emis=S("#4AA3DF"), emis_s=4.0, noise=0.0),
        screen_lit_orange=P("oled_lit_orange", S("#E67E22"), rough=0.4, emis=S("#E67E22"), emis_s=4.0, noise=0.0),
        icon_dim=P("oled_dim_icons", S("#555A60"), rough=0.5, emis=S("#555A60"), emis_s=1.0, noise=0.0),
        sub_base=P("wall_subplate", S("#323538"), rough=0.5, noise=0.05),
        terminal_brass=m("brass"),
    )

def rrect_prism(name, w, h, depth, r, mat, parent, y0, seg=8):
    """Rounded rectangle prism from y0 towards -Y by depth."""
    bm = bmesh.new()
    hw, hh = w / 2, h / 2
    r = min(r, hw - 1e-4, hh - 1e-4)
    pts = []
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        cx, cz = sx * (hw - r), sz * (hh - r)
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    verts = [bm.verts.new((x, y0, z)) for x, z in pts]
    f = bm.faces.new(verts)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y -= depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    std.bevel(ob, 0.0012, 2, angle=40)
    return ob

def text_screen(name, body, size, loc, mat, parent, rot=(PI / 2, 0, 0)):
    cu = bpy.data.curves.new(name + "_cu", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = 0.0002
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new(name, cu)
    cu.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def cyl_axis(name, r, h, loc, mat, parent, axis="Z", verts=24, bev=0.001):
    rot = {"Z": (0, 0, 0), "X": (0, PI / 2, 0), "Y": (PI / 2, 0, 0)}[axis]
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev)

def build_controller(variant, x_off, M):
    root = std.root(f"controller_panel__{variant}", loc=(x_off, 0, 0))
    root["variant"] = variant
    root["dimensions_mm"] = "85 x 85 x 22"
    is_white = (variant == "white")

    # 1. Wall sub-base mount plate (sits flush against wall at y = 0 to y = -0.003)
    rrect_prism("sub_base_plate", W - 0.006, H - 0.006, 0.003, CORNER_R - 0.002, M["sub_base"], root, y0=0.0)

    # 2. Main casing bezel (y = -0.003 to -0.020)
    bezel_mat = M["bezel_white"] if is_white else M["bezel_black"]
    rrect_prism("controller_bezel", W, H, D - 0.004, CORNER_R, bezel_mat, root, y0=-0.003)

    # 3. Seamless dark glass front face (y = -0.020 to -0.022)
    face_y = -D + 0.001
    rrect_prism("glass_front_face", W - 0.002, H - 0.002, 0.002, CORNER_R - 0.001, M["glass_face"], root, y0=-D + 0.003)

    # 4. Circular OLED display window recessed slightly under glass
    disp_y = face_y - 0.0003
    cyl_axis("oled_display_recess", 0.024, 0.0008, (0, disp_y, 0.004), M["display_bg"], root, axis="Y", verts=48, bev=0.0005)

    # Circular subtle status accent ring
    std.torus("accent_ring", 0.0242, 0.0006, (0, disp_y, 0.004), M["screen_lit_blue"], root, rot=(PI / 2, 0, 0), major=48, minor=8)

    # 5. High-contrast typography on OLED screen
    # Primary room temp
    text_screen("txt_temp_main", "21.5°", 0.013, (0, disp_y - 0.0002, 0.008), M["screen_lit_white"], root)
    # Mode label & setpoint
    text_screen("txt_mode_cool", "COOLING • 21°C", 0.0032, (0, disp_y - 0.0002, 0.017), M["screen_lit_blue"], root)
    # Hot water secondary readout (AVITOR unique feature!)
    text_screen("txt_tank_water", "HOT WATER 52°C", 0.0032, (0, disp_y - 0.0002, -0.002), M["screen_lit_orange"], root)
    # Wordmark
    text_screen("txt_brand", "AVITOR", 0.0030, (0, disp_y - 0.0002, -0.009), M["icon_dim"], root)

    # 6. Capacitive touch icons below screen
    touch_z = -0.026
    text_screen("btn_minus", "−", 0.006, (-0.024, disp_y - 0.0001, touch_z), M["icon_dim"], root)
    text_screen("btn_mode", "MODE", 0.0030, (-0.008, disp_y - 0.0001, touch_z), M["icon_dim"], root)
    text_screen("btn_fan", "FAN", 0.0030, (0.008, disp_y - 0.0001, touch_z), M["icon_dim"], root)
    text_screen("btn_plus", "+", 0.006, (0.024, disp_y - 0.0001, touch_z), M["icon_dim"], root)

    # Power button indicator top right
    cyl_axis("btn_power_dot", 0.0016, 0.0004, (0.030, disp_y - 0.0001, 0.030), M["screen_lit_blue"], root, axis="Y", verts=16, bev=0)

    # 7. Wiring connection port at back (facing wall +Y)
    cyl_axis("terminal_block", 0.008, 0.006, (0, 0.003, 0), M["terminal_brass"], root, axis="Y", verts=8)
    e = bpy.data.objects.new("PORT_power_1", None)
    e.empty_display_type = "SINGLE_ARROW"
    e.empty_display_size = 0.025
    bpy.context.scene.collection.objects.link(e)
    e.parent = root
    e.location = (0, 0.006, 0)
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = Vector((0, 1, 0)).to_track_quat("-Z", "Y")

    return root

def main():
    std.reset()
    M = mats()
    r_white = build_controller("white", 0.0, M)
    r_black = build_controller("black", 0.15, M)
    roots = [r_white, r_black]

    print("Building controller_panel...")
    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    st = std.finish("controller_panel", roots, here=HERE,
                    proof_views=((-30, 14), (0, 2), (32, 28)),
                    res=720, samples=48, extra_dist=0.85)
    print("FINISHED:", st)

if __name__ == "__main__":
    main()
