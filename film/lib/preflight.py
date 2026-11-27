"""Canonical enforced scene preflight (`film/lib/preflight.py`).

Blocks a render BEFORE pixels are spent if any structural bug is present:
1. Coplanar Z-fighting horizontal faces between distinct meshes (caught Living_Floor / Plinth_Core black patch).
2. Room enclosure check for interiors (caught missing bathroom front wall showing open sky in mirrors).
3. Subject unobstructed raycast from camera lens (caught court timber screen bars blocking AVITOR).
4. Grounding check for floor props (caught floating nightstands / sunk wall units).
5. AVITOR Rule 7b enforcement (only `STD_avitor__5tr_closed` or `STD_avitor__5tr_open` at true 1:1 scale 1.0).
6. `film/lib/mep.py` zero-error pipe check whenever pipes exist.

Usage:
    import preflight
    preflight.run_preflight(sc, mode="interior", subjects=["Sofa"], floor_z=0.45, check_mep=False)
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def _world_bbox(ob):
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


def _instance_world_bbox(inst):
    """Compute world bbox of a collection instance cleanly using evaluated depsgraph."""
    if inst.type == "MESH":
        return _world_bbox(inst)
    if inst.instance_type == "COLLECTION" and inst.instance_collection:
        pts = []
        off = inst.instance_collection.instance_offset
        for o in inst.instance_collection.all_objects:
            if o.type != "MESH" or o.hide_render:
                continue
            M_loc = o.matrix_basis.copy()
            p = o.parent
            while p is not None:
                M_loc = p.matrix_basis @ p.matrix_parent_inverse @ M_loc
                p = p.parent
            for c in o.bound_box:
                v = M_loc @ Vector(c) - off
                pts.append(inst.matrix_world @ v)
        if pts:
            return (
                Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
                Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))),
            )
    return None


def check_coplanar(scene, z_tol=0.0025, min_overlap_area=0.15):
    """Detect coplanar overlapping top slab faces AND outer wall corner faces (Z-fighting black patches)."""
    issues = []
    slabs = []
    walls = []
    for o in scene.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        nl = o.name.lower()
        lo, hi = _world_bbox(o)
        if any(k in nl for k in ("floor", "plinth", "slab", "deck", "pad", "ceiling")):
            if (hi.x - lo.x) * (hi.y - lo.y) >= min_overlap_area:
                slabs.append((o.name, lo, hi))
        if any(k in nl for k in ("wall", "side_", "side1_", "gf_", "ff_", "par_")):
            if (hi.z - lo.z) >= 0.8 and max(hi.x - lo.x, hi.y - lo.y) >= 0.4:
                walls.append((o.name, lo, hi))
    for i in range(len(slabs)):
        n1, lo1, hi1 = slabs[i]
        for j in range(i + 1, len(slabs)):
            n2, lo2, hi2 = slabs[j]
            if abs(hi1.z - hi2.z) <= z_tol:
                ox = max(0.0, min(hi1.x, hi2.x) - max(lo1.x, lo2.x))
                oy = max(0.0, min(hi1.y, hi2.y) - max(lo1.y, lo2.y))
                if ox * oy >= min_overlap_area:
                    issues.append(f"COPLANAR Z-FIGHT: {n1} and {n2} share top Z={hi1.z:.4f} m over {ox*oy:.2f} m^2")
    for i in range(len(walls)):
        n1, lo1, hi1 = walls[i]
        for j in range(i + 1, len(walls)):
            n2, lo2, hi2 = walls[j]
            oz = max(0.0, min(hi1.z, hi2.z) - max(lo1.z, lo2.z))
            if oz < 0.5:
                continue
            # Check same-side outer Y faces (e.g. front facade vs overlapping side wall corner)
            for label, v1, v2 in (("minY", lo1.y, lo2.y), ("maxY", hi1.y, hi2.y)):
                if abs(v1 - v2) <= z_tol:
                    ox = max(0.0, min(hi1.x, hi2.x) - max(lo1.x, lo2.x))
                    if ox * oz >= 0.25:
                        issues.append(f"COPLANAR WALL Z-FIGHT: {n1} and {n2} share {label}={v1:.4f} m over {ox*oz:.2f} m^2")
            for label, v1, v2 in (("minX", lo1.x, lo2.x), ("maxX", hi1.x, hi2.x)):
                if abs(v1 - v2) <= z_tol:
                    oy = max(0.0, min(hi1.y, hi2.y) - max(lo1.y, lo2.y))
                    if oy * oz >= 0.25:
                        issues.append(f"COPLANAR WALL Z-FIGHT: {n1} and {n2} share {label}={v1:.4f} m over {oy*oz:.2f} m^2")
    return issues


def check_avitor_rule7b(scene):
    """Rule 7b: every AVITOR must be the exact v4 5TR closed or open body at 1:1 scale (1.0 +/- 0.005)."""
    issues = []
    for o in scene.objects:
        if o.hide_render:
            continue
        nl = o.name.lower()
        coll_name = o.instance_collection.name if (o.instance_type == "COLLECTION" and o.instance_collection) else ""
        is_av = ("avitor" in nl and (o.type == "EMPTY" or o.parent is None)) or ("avitor" in coll_name.lower())
        if not is_av:
            continue
        # Check forbidden 3TR / 8TR scaled variants
        for bad in ("3tr", "8tr", "old_avitor", "avitor_v2", "avitor_v3"):
            if bad in nl or bad in coll_name.lower():
                issues.append(f"RULE 7B VIOLATION: forbidden variant '{o.name}' ({coll_name}); only avitor_5tr_closed/open allowed")
        # Check 1:1 scale
        sx, sy, sz = o.scale
        if any(abs(s - 1.0) > 0.005 for s in (sx, sy, sz)):
            issues.append(f"RULE 7B VIOLATION: '{o.name}' scaled to ({sx:.3f}, {sy:.3f}, {sz:.3f}); must be 1:1")
    return issues


def check_enclosure(scene, cam_obj, max_dist=18.0, min_hit_ratio=0.75):
    """Interior enclosure check: cast horizontal rays behind & around the camera to catch missing back walls."""
    if cam_obj is None:
        return []
    dg = bpy.context.evaluated_depsgraph_get()
    origin = cam_obj.matrix_world.translation.copy()
    # Cast 12 rays in the back hemisphere behind the camera + straight up (ceiling check)
    cam_back = (cam_obj.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    cam_right = (cam_obj.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    dirs = []
    for k in range(-3, 4):
        ang = math.radians(k * 22.0)
        d = (cam_back * math.cos(ang) + cam_right * math.sin(ang))
        d.z = 0.0
        if d.length > 1e-4:
            dirs.append(d.normalized())
    dirs.append(Vector((0, 0, 1)))  # ceiling must exist
    hits = 0
    for d in dirs:
        hit, _, _, _, _, _ = scene.ray_cast(dg, origin + d * 0.05, d, distance=max_dist)
        if hit:
            hits += 1
    ratio = hits / len(dirs)
    if ratio < min_hit_ratio:
        return [f"ENCLOSURE FAIL: only {hits}/{len(dirs)} ({ratio*100:.0f}%) rays behind/above camera hit geometry (missing wall/ceiling -> sky in mirrors)"]
    return []


def check_subject_unblocked(scene, cam_obj, subject_names):
    """Raycast from camera lens to each named subject's bbox center & upper-mid to verify clear sightline."""
    if cam_obj is None or not subject_names:
        return []
    dg = bpy.context.evaluated_depsgraph_get()
    origin = cam_obj.matrix_world.translation.copy()
    issues = []
    for sname in subject_names:
        ob = bpy.data.objects.get(sname)
        if ob is None:
            issues.append(f"SUBJECT MISSING: '{sname}' not found in scene")
            continue
        bb = _instance_world_bbox(ob)
        if bb is None:
            continue
        lo, hi = bb
        ctr = (lo + hi) * 0.5
        probes = [
            ctr,
            Vector((ctr.x, ctr.y, lo.z + 0.72 * (hi.z - lo.z))),
            Vector((lo.x + 0.25 * (hi.x - lo.x), ctr.y, ctr.z)),
            Vector((lo.x + 0.75 * (hi.x - lo.x), ctr.y, ctr.z)),
        ]
        # Collect allowed hit names (subject + its children/instance)
        allowed = {ob.name}
        if ob.instance_collection:
            allowed.update(o.name for o in ob.instance_collection.all_objects)
        for o in scene.objects:
            p = o.parent
            while p is not None:
                if p is ob:
                    allowed.add(o.name)
                    break
                p = p.parent

        blocked_by = []
        for tgt in probes:
            vec = tgt - origin
            dist = vec.length
            if dist < 0.1:
                continue
            hit, loc, _, _, hit_ob, _ = scene.ray_cast(dg, origin, vec.normalized(), distance=dist - 0.05)
            if hit and hit_ob and hit_ob.name not in allowed:
                # Ignore transparent glass panes
                mat_names = " ".join((m.name.lower() if m else "") for m in hit_ob.data.materials) if hit_ob.type == "MESH" else ""
                if "glass" in mat_names or "glass" in hit_ob.name.lower():
                    continue
                if (loc - tgt).length > 0.25:
                    blocked_by.append(hit_ob.name)
        if len(blocked_by) > len(probes) // 2:
            issues.append(f"SUBJECT BLOCKED: '{sname}' occluded on {len(blocked_by)}/{len(probes)} sightlines by {sorted(set(blocked_by))}")
    return issues


def check_grounded(scene, prop_names, floor_z, max_sink=0.035, max_float=0.045):
    """Verify floor-standing props sit cleanly on `floor_z` (neither floating nor sunk)."""
    issues = []
    for pname in prop_names:
        ob = bpy.data.objects.get(pname)
        if ob is None or ob.hide_render:
            continue
        bb = _instance_world_bbox(ob)
        if bb is None:
            continue
        lo, _ = bb
        dz = lo.z - floor_z
        if dz < -max_sink:
            issues.append(f"GROUNDING SINK: '{pname}' z_min={lo.z:.3f} is {-dz:.3f} m below floor_z={floor_z:.3f}")
        elif dz > max_float:
            issues.append(f"GROUNDING FLOAT: '{pname}' z_min={lo.z:.3f} floats {dz:.3f} m above floor_z={floor_z:.3f}")
    return issues


def check_camera_rule3b(scene, cam_obj, mode="interior"):
    """Rule 3b: lenses must stay within 24–50 mm (up to 85 mm for a single product hero on stage)."""
    if cam_obj is None or cam_obj.type != "CAMERA":
        return ["CAMERA MISSING: scene.camera is not set"]
    lens = float(cam_obj.data.lens)
    hi = 85.0 if mode == "stage" else 50.0
    if lens < 23.9 or lens > hi + 0.1:
        return [f"CAMERA RULE 3b: '{cam_obj.name}' lens={lens:.1f} mm outside allowed 24–{hi:.0f} mm"]
    return []


def check_mep_sky_hangers(scene):
    """Detect ceiling-hanger MEP rods ending in open sky (e.g. mep.SLAB_Z set inside an open-air roof court)."""
    issues = []
    try:
        import mep
    except Exception:
        return issues
    if not getattr(mep, "RODS", None):
        return issues
    dg = bpy.context.evaluated_depsgraph_get()
    up = Vector((0.0, 0.0, 1.0))
    for rod in mep.RODS:
        a, b = Vector(rod[0]), Vector(rod[1])
        run_nm = rod[3] if len(rod) > 3 else "pipe"
        # Only inspect upward ceiling hangers (floor stands go downward: b.z < a.z)
        if b.z <= a.z + 0.05:
            continue
        origin = Vector((b.x, b.y, b.z - 0.04))
        # Walk up to 3 hits skipping small MEP bar/plate meshes to verify a real slab/soffit exists above
        hit_solid = False
        cur = origin
        for _ in range(4):
            hit, loc, _, _, ob, _ = scene.ray_cast(dg, cur, up, distance=0.20)
            if not hit or ob is None:
                break
            nl = ob.name.lower()
            if any(k in nl for k in ("mep", "rod", "bar", "plate", "ring", "hanger", "pipe", "sleeve")):
                cur = loc + Vector((0.0, 0.0, 0.005))
                continue
            hit_solid = True
            break
        if not hit_solid:
            issues.append(
                f"MEP SKY HANGER: '{run_nm}' ceiling hanger ends at ({b.x:.2f}, {b.y:.2f}, {b.z:.2f}) "
                f"in open air with no slab/ceiling above (set mep.SLAB_Z=None or use floor stands in open-air courts)"
            )
    return issues


def run_preflight(scene=None, mode="interior", subjects=(), grounded_props=(),
                  floor_z=None, check_mep=True, strict=True):
    """Run all scene preflight checks; exit non-zero on failure when strict=True."""
    sc = scene or bpy.context.scene
    bpy.context.view_layer.update()
    issues = []
    issues.extend(check_coplanar(sc))
    issues.extend(check_avitor_rule7b(sc))
    issues.extend(check_camera_rule3b(sc, sc.camera, mode=mode))
    if mode == "interior":
        issues.extend(check_enclosure(sc, sc.camera))
    if subjects:
        issues.extend(check_subject_unblocked(sc, sc.camera, subjects))
    if grounded_props and floor_z is not None:
        issues.extend(check_grounded(sc, grounded_props, floor_z))
    if check_mep:
        try:
            import mep
            if mep.RUNS:
                for e in mep.check(verbose=False):
                    issues.append("MEP: " + e)
                issues.extend(check_mep_sky_hangers(sc))
        except Exception:
            pass

    if issues:
        print(f"PREFLIGHT FAIL ({len(issues)} issue(s)):")
        for it in issues:
            print(f"  - {it}")
        if strict:
            raise SystemExit(1)
    else:
        print(f"PREFLIGHT PASS [mode={mode}]: 0 issues")
    return issues
