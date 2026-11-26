"""AVITOR Standard Kit: rig_light_exterior (Tier 5 B3 Lighting Rig Preset, asset #128).
Reusable exterior sun + sky + bounce lighting rig preset with calibration stage.

Variants:
  - midday_indian_sun:  62° elevation crisp midday sun (5600K), sky dome fill, and ground/C-stand bounce card.
  - golden_hour_warm:   16° elevation warm golden-hour sun (3800K), cool sky fill, and warm gold bounce reflector.
  - overcast_soft_sky:  Diffused 6200K overcast sky dome with large-area overhead sky softbox and soft ground bounce.

Origin: (0, 0, 0) at floor centre per variant. Front faces -Y.
"""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402


def add_light_obj(name, ltype, energy, color, loc, rot, parent, size_x=1.0, size_y=1.0, angle_deg=0.53):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "SUN":
        ld.angle = math.radians(angle_deg)
    elif ltype == "AREA":
        ld.shape = "RECTANGLE"
        ld.size = size_x
        ld.size_y = size_y
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob


def add_cstand_bounce(name, loc, rot_z, card_mat, frame_mat, parent):
    std.cyl(f"{name}_base", 0.24, 0.018, (loc[0], loc[1], 0.009), mat=frame_mat, parent=parent, bev=0.002)
    std.cyl(f"{name}_mast", 0.014, 1.85, (loc[0], loc[1], 0.925), mat=frame_mat, parent=parent, bev=0.001)
    std.rbox(f"{name}_card", (0.95, 0.02, 1.25), (loc[0], loc[1], 1.35), mat=card_mat, parent=parent, rot=(0.12, 0, rot_z), bev=0.004)


def add_calib_stage(name, M, root):
    std.rbox(f"{name}_plinth", (1.60, 1.20, 0.04), (0, 0, 0.02), mat=M["concrete"], parent=root, bev=0.005)
    std.rbox(f"{name}_wall", (1.40, 0.14, 1.30), (0, 0.45, 0.69), mat=M["plaster"], parent=root, bev=0.006)
    # Chrome & matte clay calibration spheres
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.12, location=(-0.22, -0.08, 0.16))
    s1 = bpy.context.active_object
    s1.name = f"{name}_chrome_ball"
    s1.data.materials.append(M["chrome"])
    for p in s1.data.polygons:
        p.use_smooth = True
    s1.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.12, location=(0.22, -0.08, 0.16))
    s2 = bpy.context.active_object
    s2.name = f"{name}_matte_ball"
    s2.data.materials.append(M["matte_grey"])
    for p in s2.data.polygons:
        p.use_smooth = True
    s2.parent = root


def main():
    std.reset()
    S = std._srgb
    M = dict(
        concrete=std._principled("ext_concrete", S("#B4B2AC"), rough=0.72, noise=0.12, bump=0.06),
        plaster=std._principled("ext_plaster", S("#E6E1D8"), rough=0.68, noise=0.08, bump=0.04),
        chrome=std.M("chrome"),
        matte_grey=std._principled("ext_matte_18", S("#787878"), rough=0.55),
        bounce_white=std._principled("ext_bounce_white", S("#F4F4F2"), rough=0.45),
        bounce_gold=std._principled("ext_bounce_gold", S("#E6B86A"), rough=0.35, metal=0.65),
        steel_dark=std._principled("ext_stand_steel", S("#26282C"), rough=0.38, metal=0.85),
    )

    # 1. midday_indian_sun
    r0 = std.root("rig_light_exterior__midday_indian_sun", (-3.0, 0, 0))
    add_calib_stage("midday", M, r0)
    add_cstand_bounce("midday_bounce", (-1.05, -0.35, 0), math.radians(-35), M["bounce_white"], M["steel_dark"], r0)
    add_light_obj("Sun_Midday", "SUN", 4.5, (1.0, 0.98, 0.94), (0, 0, 3.0), (math.radians(28), math.radians(-18), math.radians(25)), r0, angle_deg=0.55)
    add_light_obj("Sky_Fill_Midday", "AREA", 180.0, (0.72, 0.85, 1.0), (0, -0.5, 2.8), (0, 0, 0), r0, size_x=2.4, size_y=2.4)

    # 2. golden_hour_warm
    r1 = std.root("rig_light_exterior__golden_hour_warm", (0.0, 0, 0))
    add_calib_stage("golden", M, r1)
    add_cstand_bounce("golden_bounce", (1.05, -0.35, 0), math.radians(35), M["bounce_gold"], M["steel_dark"], r1)
    add_light_obj("Sun_Golden", "SUN", 3.8, (1.0, 0.74, 0.46), (0, 0, 2.5), (math.radians(72), math.radians(15), math.radians(-35)), r1, angle_deg=1.2)
    add_light_obj("Sky_Fill_Golden", "AREA", 140.0, (0.58, 0.72, 0.96), (0, -0.5, 2.8), (0, 0, 0), r1, size_x=2.4, size_y=2.4)

    # 3. overcast_soft_sky
    r2 = std.root("rig_light_exterior__overcast_soft_sky", (3.0, 0, 0))
    add_calib_stage("overcast", M, r2)
    add_cstand_bounce("overcast_bounce", (-1.05, -0.35, 0), math.radians(-35), M["bounce_white"], M["steel_dark"], r2)
    add_light_obj("Sky_Overhead_Overcast", "AREA", 320.0, (0.86, 0.91, 0.98), (0, -0.2, 2.8), (0, 0, 0), r2, size_x=3.2, size_y=3.2)
    add_light_obj("Sky_Horizon_Bounce", "AREA", 120.0, (0.90, 0.92, 0.95), (0, -2.0, 1.2), (math.radians(-75), 0, 0), r2, size_x=2.8, size_y=1.4)

    roots = [r0, r1, r2]
    stats = std.finish("rig_light_exterior", roots, HERE)
    spec = f"""# Asset Specification: `rig_light_exterior` (#128)

- **Category:** Tier 5 B3 Lighting Rig Presets
- **Dimensions (combined bounding):** {stats['dims'][0]} x {stats['dims'][1]} x {stats['dims'][2]} m
- **Triangle Count:** {stats['tris']:,} tris (limit <= 80,000 tris)
- **Variants:**
  1. `STD_rig_light_exterior__midday_indian_sun`: 62° crisp 5600K sun + sky fill + white bounce flag.
  2. `STD_rig_light_exterior__golden_hour_warm`: 16° warm 3800K sun + cool sky fill + gold bounce reflector.
  3. `STD_rig_light_exterior__overcast_soft_sky`: Diffused 6200K overhead sky softbox + horizon bounce.
"""
    with open(os.path.join(HERE, "SPEC.md"), "w") as f:
        f.write(spec)


if __name__ == "__main__":
    main()

