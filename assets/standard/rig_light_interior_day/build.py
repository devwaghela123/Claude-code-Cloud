"""AVITOR Standard Kit: rig_light_interior_day (Tier 5 B3 Lighting Rig Preset, asset #126).
Reusable daylight interior lighting rig preset (sun + sky + window portals + bounce cards + calibration stage).

Variants:
  - morning_soft_east_daylight: 25° elevation warm morning sun (4800K), Nishita sky dome, matched rectangular Area Portal
                                lights in window apertures, and soft floor fill bounce card.
  - high_noon_crisp_zenith: 68° elevation crisp midday sun (5600K), high-albedo sky environment, dual window portals,
                            and ceiling skylight diffuser panel.
  - overcast_museum_diffused: Soft shadowless 6200K overcast sky dome with large-area window softboxes and balanced
                              ambient occlusion fill.

Real dimensions:
  - Architectural calibration test stage per variant: ~3000 x 2600 x 2600 mm.
  - Includes real Blender SUN & AREA light objects + architectural window portal frames, C-stand bounce reflectors,
    ceiling skylight diffuser bays, and dual chrome/matte-clay Macbeth shader calibration balls on pedestals.

Origin: (0, 0, 0) at floor centre. Front faces -Y.
"""
import math, os, sys, time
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

# ---------------------------------------------------------------- helpers
def cyl_axis(name, r, h, loc, mat=None, parent=None, axis="Z", rot=None, verts=18, bev=0.002, seg=1, cap=True):
    if rot is None:
        if axis == "X":
            rot = (0, math.pi / 2, 0)
        elif axis == "Y":
            rot = (math.pi / 2, 0, 0)
        else:
            rot = (0, 0, 0)
    return std.cyl(name, r, h, loc, mat=mat, parent=parent, rot=rot, verts=verts, bev=bev, seg=seg, cap=cap)

def rbox1(name, size, loc, mat=None, parent=None, bev=0.003, seg=1, rot=(0, 0, 0)):
    return std.rbox(name, size, loc, mat=mat, parent=parent, bev=bev, seg=seg, rot=rot)

def add_light_obj(name, ltype, energy, color, loc, rot, parent, size_x=1.0, size_y=1.0, angle_deg=0.53):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size_x
        ld.size_y = size_y
    elif ltype == "SUN":
        ld.angle = math.radians(angle_deg)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def text_curve(name, text, size, loc, mat, parent, rot=(math.pi / 2, 0, 0), align_x="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    if FONT:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.align_x = align_x
    cu.align_y = "CENTER"
    cu.extrude = 0.0002
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

# ---------------------------------------------------------------- materials
def mats():
    S = std._srgb
    return dict(
        # Architectural Stage Surfaces
        wall_plaster=std._principled("stage_wall_plaster", S("#ECEAE4"), rough=0.52, noise=0.03),
        floor_oak=std._principled("stage_floor_white_oak", S("#B89872"), rough=0.32, coat=0.3, noise=0.05),
        floor_terrazzo=std._principled("stage_floor_terrazzo", S("#D4D6D8"), rough=0.22, coat=0.6, noise=0.06),
        frame_black=std._principled("window_mullion_charcoal", S("#222528"), rough=0.38, metal=0.6),
        pedestal_white=std._principled("calibration_pedestal", S("#F4F5F6"), rough=0.28),

        # Shader Calibration Balls & Color Checker
        ball_clay=std._principled("shader_ball_18grey_clay", S("#777777"), rough=0.45, noise=0.0),
        ball_chrome=std._principled("shader_ball_mirror_chrome", S("#F5F7FA"), rough=0.01, metal=1.0, noise=0.0),
        ball_gloss=std._principled("shader_ball_dielectric_white", S("#F2F4F6"), rough=0.05, coat=1.0, noise=0.0),
        cstand_chrome=std.M("stainless"),
        bounce_white=std._principled("bounce_muslin_white", S("#FAFAFA"), rough=0.75, sheen=0.4),

        # Daylight Portal & Sun Emissive Indicators
        sun_morning=std._principled("daylight_4800k_morning", S("#FFE0B2"), rough=0.2, emis=S("#FFCC80"), emis_s=9.5),
        portal_morning=std._principled("portal_4800k_fill", S("#FFF3E0"), rough=0.2, emis=S("#FFE0B2"), emis_s=4.5, trans=0.4),
        sun_noon=std._principled("daylight_5600k_noon", S("#FFFDF7"), rough=0.2, emis=S("#FFFDF7"), emis_s=11.0),
        portal_noon=std._principled("portal_5600k_zenith", S("#E8F4FF"), rough=0.2, emis=S("#D8EEFF"), emis_s=5.5, trans=0.4),
        sky_overcast=std._principled("daylight_6200k_overcast", S("#E3F2FD"), rough=0.2, emis=S("#CFE8FC"), emis_s=6.0),

        # AVITOR Reference Pipe Loops on Test Stage
        pipe_red=std.M("jacket_red"),
        pipe_blue=std.M("jacket_blue"),
        brass=std.M("brass"),
    )

# ---------------------------------------------------------------- Reusable Stage & Calibration Sub-Assembly
def build_calibration_room_stage(parent, prefix, M, floor_mat, ceiling_skylight=False):
    """Builds an L-cut architectural daylight test room (2.8 x 2.4 x 2.5 m) with window apertures & shader balls."""
    W, D, H = 2.800, 2.400, 2.500
    # Floor slab
    rbox1(f"{prefix}_floor", (W, D, 0.080), (0, 0, 0.040), mat=floor_mat, parent=parent, bev=0.003)
    # Rear architectural wall (Y = +1.16 m)
    rbox1(f"{prefix}_rear_wall", (W, 0.080, H), (0, D / 2 - 0.040, H / 2), mat=M["wall_plaster"], parent=parent, bev=0.003)

    # Right Wall (X = +1.36 m) with two tall architectural window apertures (Z = 0.55 to 2.15 m)
    wx = W / 2 - 0.040
    rbox1(f"{prefix}_wall_R_sill", (0.080, D, 0.550), (wx, 0, 0.275), mat=M["wall_plaster"], parent=parent, bev=0.003)
    rbox1(f"{prefix}_wall_R_header", (0.080, D, 0.350), (wx, 0, 2.325), mat=M["wall_plaster"], parent=parent, bev=0.003)
    for py in (-1.050, 0.0, 1.050):
        rbox1(f"{prefix}_wall_R_pier_{py:.2f}", (0.080, 0.300, 1.600), (wx, py, 1.350), mat=M["wall_plaster"], parent=parent, bev=0.003)
    # Window mullion frames in the two window bays (Y = -0.525 and Y = +0.525)
    for wy in (-0.525, 0.525):
        rbox1(f"{prefix}_win_frame_top_{wy:.2f}", (0.095, 0.760, 0.035), (wx, wy, 2.130), mat=M["frame_black"], parent=parent, bev=0.002)
        rbox1(f"{prefix}_win_frame_bot_{wy:.2f}", (0.095, 0.760, 0.035), (wx, wy, 0.570), mat=M["frame_black"], parent=parent, bev=0.002)

    # Partial Ceiling Canopy with optional Skylight Well
    if ceiling_skylight:
        rbox1(f"{prefix}_ceil_rear", (W, 0.650, 0.080), (0, 0.875, H - 0.040), mat=M["wall_plaster"], parent=parent, bev=0.003)
        rbox1(f"{prefix}_ceil_front", (W, 0.450, 0.080), (0, -0.450, H - 0.040), mat=M["wall_plaster"], parent=parent, bev=0.003)
        rbox1(f"{prefix}_skylight_coffer", (1.650, 0.920, 0.140), (0, 0.160, H + 0.020), mat=M["frame_black"], parent=parent, bev=0.003)
    else:
        rbox1(f"{prefix}_ceil_canopy", (W, 1.150, 0.080), (0, 0.625, H - 0.040), mat=M["wall_plaster"], parent=parent, bev=0.003)

    # Shader Calibration Pedestal & 3 Reference Spheres (18% Matte Grey Clay, Mirror Chrome, Glossy White Dielectric)
    rbox1(f"{prefix}_cal_plinth", (1.150, 0.480, 0.560), (-0.150, 0.150, 0.360), mat=M["pedestal_white"], parent=parent, bev=0.004)
    for i, (bx, bmat, tag) in enumerate(((-0.500, M["ball_clay"], "clay"), (-0.150, M["ball_chrome"], "chrome"), (0.200, M["ball_gloss"], "gloss"))):
        cyl_axis(f"{prefix}_ball_base_{tag}", 0.075, 0.030, (bx, 0.150, 0.655), M["frame_black"], parent, axis="Z", verts=20)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=0.125, location=(bx, 0.150, 0.790))
        sp = bpy.context.active_object
        sp.name = f"{prefix}_shader_ball_{tag}"
        sp.data.materials.append(bmat)
        for p in sp.data.polygons:
            p.use_smooth = True
        sp.parent = parent

    # Sample AVITOR Red/Blue Hydronic Reference Pipes on Rear Wall (to verify material response under each lighting rig)
    cyl_axis(f"{prefix}_ref_hw_pipe", 0.028, 1.850, (-0.150, 1.060, 1.550), M["pipe_red"], parent, axis="X", verts=18)
    cyl_axis(f"{prefix}_ref_chw_pipe", 0.028, 1.850, (-0.150, 1.060, 1.380), M["pipe_blue"], parent, axis="X", verts=18)

# ---------------------------------------------------------------- Variant 1: morning_soft_east_daylight
def build_morning_soft_east_daylight(x_offset, M):
    root = std.root("rig_light_interior_day__morning_soft_east_daylight", loc=(x_offset, 0, 0))

    build_calibration_room_stage(root, "v1", M, M["floor_oak"], ceiling_skylight=False)

    # 1. 25° Elevation Warm East Morning Sun Rig (4800K, entering through east window apertures at low angle)
    sun_loc = (1.850, -0.150, 1.650)
    sun_rot = (math.radians(15), math.radians(-65), math.radians(-10))
    add_light_obj("v1_SUN_4800k_morning", "SUN", 4.5, (1.0, 0.86, 0.70), sun_loc, sun_rot, root, angle_deg=1.2)
    # Visual sun direction indicator disc & ray arrow outside window
    cyl_axis("v1_sun_disc_gizmo", 0.180, 0.025, sun_loc, M["sun_morning"], root, rot=(0, math.radians(65), 0), verts=24)
    cyl_axis("v1_sun_ray_shaft", 0.016, 0.650, (1.520, -0.150, 1.480), M["sun_morning"], root, rot=(0, math.radians(65), 0), verts=14)

    # 2. Matched Rectangular Area Portal Lights in East Window Apertures (X = +1.30 m)
    for wi, wy in enumerate((-0.525, 0.525)):
        add_light_obj(f"v1_PORTAL_window_{wi}", "AREA", 180.0, (1.0, 0.91, 0.78), (1.280, wy, 1.350), (0, -math.pi / 2, 0), root, size_x=1.500, size_y=0.720)
        rbox1(f"v1_portal_pane_{wi}", (0.015, 0.720, 1.520), (1.340, wy, 1.350), mat=M["portal_morning"], parent=root, bev=0.002)

    # 3. Soft Floor Fill Bounce Card on Studio C-Stand (X = -1.02, Y = -0.25)
    cx, cy = -1.020, -0.250
    for leg_a in (0, 2.09, 4.18):
        cyl_axis(f"v1_cstand_leg_{leg_a:.1f}", 0.012, 0.360, (cx + 0.180 * math.cos(leg_a), cy + 0.180 * math.sin(leg_a), 0.120), M["cstand_chrome"], root, rot=(0, math.radians(70), leg_a), verts=12)
    cyl_axis("v1_cstand_riser", 0.016, 1.250, (cx, cy, 0.700), M["cstand_chrome"], root, axis="Z", verts=16)
    # Angled white muslin bounce reflector board + soft bounce AREA light
    rbox1("v1_bounce_card_panel", (0.020, 0.920, 1.100), (cx + 0.050, cy, 1.150), mat=M["bounce_white"], parent=root, bev=0.003, rot=(0, math.radians(-18), math.radians(15)))
    add_light_obj("v1_AREA_bounce_fill", "AREA", 55.0, (1.0, 0.95, 0.88), (cx + 0.120, cy, 1.150), (0, math.radians(72), math.radians(15)), root, size_x=1.0, size_y=0.85)

    text_curve("v1_txt_rig", "25° EAST MORNING • 4800K + BOUNCE", 0.036, (-0.150, 1.115, 2.180), M["frame_black"], root)
    return root

# ---------------------------------------------------------------- Variant 2: high_noon_crisp_zenith
def build_high_noon_crisp_zenith(x_offset, M):
    root = std.root("rig_light_interior_day__high_noon_crisp_zenith", loc=(x_offset, 0, 0))

    build_calibration_room_stage(root, "v2", M, M["floor_terrazzo"], ceiling_skylight=True)

    # 1. 68° Elevation Crisp Zenith Midday Sun (5600K) Entering Overhead Skylight Well
    sun_loc = (0.350, 0.160, 2.850)
    sun_rot = (0, math.radians(-22), 0)
    add_light_obj("v2_SUN_5600k_zenith", "SUN", 6.0, (1.0, 0.99, 0.96), sun_loc, sun_rot, root, angle_deg=0.53)
    cyl_axis("v2_sun_zenith_gizmo", 0.180, 0.025, sun_loc, M["sun_noon"], root, rot=sun_rot, verts=24)

    # 2. Ceiling Skylight Diffuser Panel & Zenith Area Portal (Z = 2.48 m)
    rbox1("v2_skylight_diffuser_panel", (1.580, 0.860, 0.020), (0, 0.160, 2.480), mat=M["sun_noon"], parent=root, bev=0.002)
    add_light_obj("v2_PORTAL_skylight_zenith", "AREA", 260.0, (0.98, 0.99, 1.0), (0, 0.160, 2.420), (0, 0, 0), root, size_x=1.550, size_y=0.840)

    # 3. Dual High-Albedo Sky Window Portals on East Wall (5600K crisp sky fill)
    for wi, wy in enumerate((-0.525, 0.525)):
        add_light_obj(f"v2_PORTAL_window_{wi}", "AREA", 150.0, (0.90, 0.96, 1.0), (1.280, wy, 1.350), (0, -math.pi / 2, 0), root, size_x=1.500, size_y=0.720)
        rbox1(f"v2_portal_pane_{wi}", (0.015, 0.720, 1.520), (1.340, wy, 1.350), mat=M["portal_noon"], parent=root, bev=0.002)

    text_curve("v2_txt_rig", "68° HIGH NOON • 5600K SKYLIGHT", 0.036, (-0.150, 1.115, 2.180), M["frame_black"], root)
    return root

# ---------------------------------------------------------------- Variant 3: overcast_museum_diffused
def build_overcast_museum_diffused(x_offset, M):
    root = std.root("rig_light_interior_day__overcast_museum_diffused", loc=(x_offset, 0, 0))

    build_calibration_room_stage(root, "v3", M, M["floor_terrazzo"], ceiling_skylight=True)

    # 1. Shadowless 6200K Overcast Sky Dome Canopy Above Stage
    rbox1("v3_overcast_sky_canopy", (1.600, 0.880, 0.025), (0, 0.160, 2.500), mat=M["sky_overcast"], parent=root, bev=0.003)
    add_light_obj("v3_AREA_overcast_dome", "AREA", 210.0, (0.88, 0.95, 1.0), (0, 0.160, 2.400), (0, 0, 0), root, size_x=1.600, size_y=0.880)

    # 2. Large-Area Window Softbox Diffusers in Window Bays
    for wi, wy in enumerate((-0.525, 0.525)):
        rbox1(f"v3_softbox_housing_{wi}", (0.180, 0.760, 1.560), (1.420, wy, 1.350), mat=M["frame_black"], parent=root, bev=0.004)
        rbox1(f"v3_softbox_silk_{wi}", (0.018, 0.720, 1.520), (1.330, wy, 1.350), mat=M["sky_overcast"], parent=root, bev=0.002)
        add_light_obj(f"v3_AREA_window_softbox_{wi}", "AREA", 170.0, (0.89, 0.95, 1.0), (1.260, wy, 1.350), (0, -math.pi / 2, 0), root, size_x=1.500, size_y=0.720)

    # 3. Opposite-Side Museum Ambient Occlusion Silk Fill Frame on Twin C-Stands (X = -1.08)
    for sy in (-0.420, 0.520):
        cyl_axis(f"v3_silk_stand_{sy:.2f}", 0.015, 1.850, (-1.080, sy, 1.000), M["cstand_chrome"], root, axis="Z", verts=14)
    rbox1("v3_museum_silk_frame", (0.025, 1.050, 1.450), (-1.060, 0.050, 1.350), mat=M["bounce_white"], parent=root, bev=0.003)
    add_light_obj("v3_AREA_ao_fill", "AREA", 85.0, (0.92, 0.96, 1.0), (-0.980, 0.050, 1.350), (0, math.pi / 2, 0), root, size_x=1.400, size_y=1.000)

    text_curve("v3_txt_rig", "OVERCAST MUSEUM • 6200K SOFTBOX", 0.036, (-0.150, 1.115, 2.180), M["frame_black"], root)
    return root

# ---------------------------------------------------------------- Main Build & Validation
def main():
    std.reset()
    M = mats()

    print("Building rig_light_interior_day (3 variants)...")
    r_v1 = build_morning_soft_east_daylight(0.0, M)
    r_v2 = build_high_noon_crisp_zenith(3.6, M)
    r_v3 = build_overcast_museum_diffused(7.2, M)
    roots = [r_v1, r_v2, r_v3]

    for r in roots:
        lo, hi = std.bbox([r])
        d = hi - lo
        print(f"  {r.name}: {d.x*1000:.1f} x {d.y*1000:.1f} x {d.z*1000:.1f} mm, tris {std.tri_count([r])}")

    total_tris = sum(std.tri_count([r]) for r in roots)
    print(f"Total rig_light_interior_day tris across all 3 variants: {total_tris}")

    t0 = time.time()
    st = std.finish("rig_light_interior_day", roots, here=HERE,
                    proof_views=((-32, 16), (0, 8), (32, 18)),
                    res=720, samples=48, extra_dist=1.35)
    elapsed = time.time() - t0
    print(f"FINISHED rig_light_interior_day: {st} (rendered and finished in {elapsed:.2f} s)")

if __name__ == "__main__":
    main()
