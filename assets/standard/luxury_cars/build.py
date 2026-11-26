"""Tier 6 Part 4 #81: luxury_cars — Sculpted Grand-Tourer Sedan with Alloy Wheels & Glass Canopy."""
import os, sys, math
import bpy, bmesh

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.abspath(os.path.join(HERE, "..", "_lib"))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import std, craft

std.reset()

PAINT_SILVER = std._principled("LCSilver", std._srgb("#C4C9D0"), metal=0.85, rough=0.16)
PAINT_CHAMPAGNE = std._principled("LCChamp", std._srgb("#B8A58B"), metal=0.82, rough=0.18)
PAINT_OBSIDIAN = std._principled("LCObs", std._srgb("#14171D"), metal=0.88, rough=0.14)
CHROME = std._principled("LCChrome", std._srgb("#DCE1E8"), metal=0.96, rough=0.12)
TIRE = std._principled("LCTire", std._srgb("#181A1E"), metal=0.0, rough=0.78)
BRAKE = std._principled("LCBrake", std._srgb("#B82626"), metal=0.35, rough=0.35)
GLASS = craft.make_glass_mat("LCGlass", "#1C242C")
HEADLIGHT = std._principled("LCHead", std._srgb("#F5FAFF"), metal=0.1, rough=0.1)
HEADLIGHT.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.95, 0.98, 1.0, 1.0)
HEADLIGHT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.5
TAILLIGHT = std._principled("LCTail", std._srgb("#D81E1E"), metal=0.1, rough=0.15)
TAILLIGHT.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.95, 0.08, 0.08, 1.0)
TAILLIGHT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.2


def loft_profile(name, sections, mat, parent, subsurf=2):
    """Loft closed cross-section rings along X into a smooth aerodynamic body."""
    bm = bmesh.new()
    rings = []
    for x, pts in sections:
        ring = [bm.verts.new((x, y, z)) for y, z in pts]
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        n = len(r0)
        for j in range(n):
            bm.faces.new((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_m")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(mat)
    if subsurf > 0:
        mod = obj.modifiers.new("Subsurf", "SUBSURF")
        mod.levels = subsurf
        mod.render_levels = subsurf
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def make_wheel(name, loc, parent):
    wroot = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(wroot)
    wroot.parent = parent
    wroot.location = loc
    # Tire torus + inner rim barrel
    std.torus("tire", 0.28, 0.095, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), mat=TIRE, parent=wroot)
    std.cyl("rim", 0.24, 0.19, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), mat=CHROME, parent=wroot)
    std.cyl("caliper", 0.14, 0.05, loc=(0, 0.02, 0), rot=(math.pi / 2, 0, 0), mat=BRAKE, parent=wroot)
    for i in range(5):
        ang = i * (2 * math.pi / 5.0)
        std.rbox(f"sp_{i}", (0.026, 0.02, 0.42), loc=(0, -0.085, 0), rot=(0, ang, 0), bev=0.005, mat=CHROME, parent=wroot)
    return wroot


def build_variant(name, x_off, mode):
    root = std.root(name, loc=(x_off, 0.0, 0.0))
    paint_m = PAINT_CHAMPAGNE if mode == "warm" else (PAINT_OBSIDIAN if mode == "premium" else PAINT_SILVER)

    # Lower aerodynamic body shell (X = length -2.35..+2.35)
    body_sections = [
        (-2.35, [(-0.72, 0.24), (0.72, 0.24), (0.76, 0.46), (0.62, 0.54), (-0.62, 0.54), (-0.76, 0.46)]),
        (-1.80, [(-0.88, 0.20), (0.88, 0.20), (0.94, 0.54), (0.78, 0.72), (-0.78, 0.72), (-0.94, 0.54)]),
        (-0.85, [(-0.92, 0.18), (0.92, 0.18), (0.96, 0.56), (0.82, 0.80), (-0.82, 0.80), (-0.96, 0.56)]),
        (0.35,  [(-0.92, 0.18), (0.92, 0.18), (0.96, 0.58), (0.82, 0.84), (-0.82, 0.84), (-0.96, 0.58)]),
        (1.55,  [(-0.90, 0.20), (0.90, 0.20), (0.95, 0.62), (0.80, 0.90), (-0.80, 0.90), (-0.95, 0.62)]),
        (2.25,  [(-0.76, 0.24), (0.76, 0.24), (0.82, 0.64), (0.68, 0.82), (-0.68, 0.82), (-0.82, 0.64)]),
    ]
    loft_profile("body", body_sections, paint_m, root, subsurf=2)

    # Fastback glass greenhouse canopy
    cabin_sections = [
        (-1.15, [(-0.74, 0.72), (0.74, 0.72), (0.64, 0.92), (-0.64, 0.92)]),
        (-0.35, [(-0.76, 0.78), (0.76, 0.78), (0.60, 1.24), (-0.60, 1.24)]),
        (0.65,  [(-0.75, 0.82), (0.75, 0.82), (0.58, 1.25), (-0.58, 1.25)]),
        (1.65,  [(-0.72, 0.84), (0.72, 0.84), (0.60, 0.98), (-0.60, 0.98)]),
    ]
    loft_profile("cabin", cabin_sections, GLASS, root, subsurf=2)

    # Front grille, LED light bars, side mirrors (tucked flush into subsurfed nose/tail)
    std.rbox("grille", (0.06, 0.92, 0.18), loc=(-2.18, 0.0, 0.36), bev=0.02, mat=CHROME, parent=root)
    std.rbox("head_l", (0.08, 0.30, 0.05), loc=(-2.14, -0.52, 0.46), bev=0.015, mat=HEADLIGHT, parent=root)
    std.rbox("head_r", (0.08, 0.30, 0.05), loc=(-2.14, 0.52, 0.46), bev=0.015, mat=HEADLIGHT, parent=root)
    std.rbox("tail_bar", (0.06, 1.24, 0.05), loc=(2.12, 0.0, 0.66), bev=0.015, mat=TAILLIGHT, parent=root)
    for side in (-1, 1):
        std.rbox(f"mirror_{side}", (0.14, 0.18, 0.09), loc=(-0.72, side * 1.02, 0.86), bev=0.025, mat=paint_m, parent=root)

    # 4 Wheels
    for wx in (-1.42, 1.42):
        for wy in (-0.88, 0.88):
            make_wheel(f"w_{wx:.1f}_{wy:.1f}", (wx, wy, 0.36), root)
    return root


roots = [
    build_variant("luxury_cars_normal_light", -5.8, "normal"),
    build_variant("luxury_cars_warm_indian_lived_in", 0.0, "warm"),
    build_variant("luxury_cars_premium_busy", 5.8, "premium"),
]
info = std.finish("luxury_cars", roots, here=HERE, do_proof=False)
craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.90)
print("DONE:", info)

