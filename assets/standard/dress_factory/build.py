"""AVITOR Standard Kit: dress_factory (Tier 5 B4 Interior Dressing Packs, asset #141).
Industrial plant & warehouse floor dressing groups: Euro pallets, 200L steel/HDPE drums,
heavy timber shipping crates, reflective safety cones, and clipboard inspection stand.

Variants:
  - pallet_drum_zone:           1200 x 800 mm Euro pallet loaded with 2x 200L ribbed steel drums
                                (safety blue & industrial yellow) + safety cone (1200 x 900 x 1060 mm).
  - shipping_crate_stack:       Stenciled pine-and-plywood export shipping crates stacked with
                                corner strapping & HDPE chemical jerrycans (1150 x 820 x 980 mm).
  - safety_inspection_station:  3x reflective safety cones, floor hazard stand, and steel-framed
                                clipboard / QC checklist podium (950 x 720 x 1180 mm).

Origin: (0, 0, 0) at bottom center of each group. Front faces -Y.
"""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std  # noqa: E402


def mats():
    S = std._srgb
    return dict(
        pine_pallet=std._principled("factory_pine_pallet", S("#B88C54"), rough=0.72, noise=0.14, bump=0.10),
        plywood=std._principled("factory_plywood", S("#C9A56B"), rough=0.65, noise=0.10, bump=0.06),
        drum_blue=std._principled("factory_drum_blue", S("#1B589E"), rough=0.35, metal=0.65, noise=0.06),
        drum_yellow=std._principled("factory_drum_yellow", S("#D89B18"), rough=0.36, metal=0.65, noise=0.06),
        hdpe_blue=std._principled("factory_hdpe_blue", S("#1A4E8C"), rough=0.45, noise=0.05),
        cone_orange=std._principled("factory_cone_orange", S("#E84A14"), rough=0.38, noise=0.03),
        reflective_white=std._principled("factory_reflective_white", S("#F2F4F6"), rough=0.18, coat=0.6),
        rubber_black=std._principled("factory_rubber_black", S("#161719"), rough=0.78, noise=0.08),
        steel_dark=std._principled("factory_steel_dark", S("#26292E"), rough=0.42, metal=0.85),
        stainless=std.M("stainless"),
        clipboard_brown=std._principled("factory_masonite", S("#7A5230"), rough=0.60),
        paper_white=std._principled("factory_checklist_paper", S("#F4F2EC"), rough=0.75),
    )


def add_euro_pallet(name, loc, mat, parent):
    # 1.20 x 0.80 x 0.144 m
    px, py, pz = loc
    for dx in (-0.54, 0.0, 0.54):
        std.rbox(f"{name}_runner_{dx:.2f}", (0.10, 0.80, 0.022), (px + dx, py, pz + 0.011), mat=mat, parent=parent, bev=0.002)
        for dy in (-0.34, 0.0, 0.34):
            std.rbox(f"{name}_blk_{dx:.2f}_{dy:.2f}", (0.10, 0.12, 0.078), (px + dx, py + dy, pz + 0.061), mat=mat, parent=parent, bev=0.002)
    for dy in (-0.33, -0.165, 0.0, 0.165, 0.33):
        std.rbox(f"{name}_deck_{dy:.2f}", (1.20, 0.12, 0.022), (px, py + dy, pz + 0.133), mat=mat, parent=parent, bev=0.002)


def add_drum_200l(name, loc, mat, cap_mat, parent):
    # Standard 200L steel drum: Ø585 mm x 880 mm
    x, y, z = loc
    r, h = 0.292, 0.880
    std.cyl(f"{name}_body", r, h, (x, y, z + h * 0.5), mat=mat, parent=parent, verts=32, bev=0.003)
    for rz in (0.02, 0.29, 0.59, 0.86):
        std.torus(f"{name}_rib_{rz:.2f}", r, 0.009, (x, y, z + rz), mat=mat, parent=parent, major=32, minor=8)
    std.cyl(f"{name}_bung1", 0.028, 0.018, (x - 0.12, y, z + h + 0.006), mat=cap_mat, parent=parent, bev=0.001)
    std.cyl(f"{name}_bung2", 0.018, 0.018, (x + 0.12, y, z + h + 0.006), mat=cap_mat, parent=parent, bev=0.001)


def add_safety_cone(name, loc, M, parent, scale=1.0):
    x, y, z = loc
    std.rbox(f"{name}_base", (0.36 * scale, 0.36 * scale, 0.032 * scale), (x, y, z + 0.016 * scale), mat=M["rubber_black"], parent=parent, bev=0.004)
    # 700mm cone in stacked segments for clean collar band
    for i, (r1, r2, h, cz, mat) in enumerate([
        (0.135, 0.095, 0.22, 0.142, M["cone_orange"]),
        (0.095, 0.068, 0.16, 0.332, M["reflective_white"]),
        (0.068, 0.024, 0.28, 0.552, M["cone_orange"]),
    ]):
        bm = bpy.data.meshes.new(f"{name}_seg{i}")
        import bmesh
        bm_tmp = bmesh.new()
        bmesh.ops.create_cone(bm_tmp, cap_ends=True, cap_tris=False, segments=24,
                              radius1=r1 * scale, radius2=r2 * scale, depth=h * scale)
        bm_tmp.to_mesh(bm)
        bm_tmp.free()
        for p in bm.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(f"{name}_seg{i}", bm)
        ob.location = (x, y, z + cz * scale)
        bm.materials.append(mat)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = parent


def v_pallet_drum_zone(root, M):
    add_euro_pallet("pallet_1", (0.0, 0.0, 0.0), M["pine_pallet"], root)
    add_drum_200l("drum_blue", (-0.31, 0.0, 0.144), M["drum_blue"], M["stainless"], root)
    add_drum_200l("drum_yellow", (0.31, 0.0, 0.144), M["drum_yellow"], M["stainless"], root)
    add_safety_cone("cone_guard", (0.48, -0.52, 0.0), M, root, scale=0.95)


def v_shipping_crate_stack(root, M):
    # Large bottom crate (0.78 x 0.62 x 0.48 m)
    std.rbox("crate_bot_body", (0.76, 0.60, 0.46), (-0.12, 0.0, 0.24), mat=M["plywood"], parent=root, bev=0.003)
    for dy in (-0.28, 0.28):
        std.rbox(f"crate_bot_batten_{dy:.2f}", (0.79, 0.03, 0.48), (-0.12, dy, 0.24), mat=M["pine_pallet"], parent=root, bev=0.002)
    # Upper smaller crate
    std.rbox("crate_top_body", (0.52, 0.44, 0.34), (-0.14, 0.0, 0.64), mat=M["plywood"], parent=root, bev=0.003)
    std.rbox("crate_strap_1", (0.53, 0.025, 0.35), (-0.26, 0.0, 0.64), mat=M["steel_dark"], parent=root, bev=0.001)
    std.rbox("crate_strap_2", (0.53, 0.025, 0.35), (-0.02, 0.0, 0.64), mat=M["steel_dark"], parent=root, bev=0.001)
    # 2x 25L HDPE chemical jerrycans beside crate
    for i, dy in enumerate((-0.16, 0.14)):
        std.rbox(f"jerrycan_{i}", (0.24, 0.22, 0.38), (0.42, dy, 0.19), mat=M["hdpe_blue"], parent=root, bev=0.015)
        std.cyl(f"jerrycan_cap_{i}", 0.028, 0.025, (0.42, dy - 0.05, 0.39), mat=M["cone_orange"], parent=root, bev=0.002)


def v_safety_inspection_station(root, M):
    # Steel inspection podium + angled clipboard
    std.rbox("podium_base", (0.42, 0.36, 0.024), (0.0, 0.05, 0.012), mat=M["steel_dark"], parent=root, bev=0.003)
    std.cyl("podium_post", 0.024, 1.02, (0.0, 0.05, 0.53), mat=M["steel_dark"], parent=root, bev=0.002)
    std.rbox("podium_tray", (0.40, 0.30, 0.016), (0.0, 0.05, 1.05), mat=M["steel_dark"], parent=root, rot=(0.28, 0, 0), bev=0.003)
    # Clipboard + checklist sheet
    std.rbox("clipboard", (0.24, 0.32, 0.006), (0.0, 0.04, 1.066), mat=M["clipboard_brown"], parent=root, rot=(0.28, 0, 0.06), bev=0.002)
    std.rbox("checklist_sheet", (0.21, 0.28, 0.002), (0.0, 0.04, 1.071), mat=M["paper_white"], parent=root, rot=(0.28, 0, 0.06), bev=0.0)
    std.rbox("clip_metal", (0.10, 0.032, 0.016), (-0.01, 0.18, 1.115), mat=M["stainless"], parent=root, rot=(0.28, 0, 0.06), bev=0.002)
    # 2 Safety cones flanking podium
    add_safety_cone("cone_left", (-0.42, -0.18, 0.0), M, root, scale=0.90)
    add_safety_cone("cone_right", (0.42, -0.18, 0.0), M, root, scale=0.90)


def main():
    std.reset()
    M = mats()
    roots = [
        std.root("dress_factory__pallet_drum_zone", (-1.5, 0, 0)),
        std.root("dress_factory__shipping_crate_stack", (0.0, 0, 0)),
        std.root("dress_factory__safety_inspection_station", (1.5, 0, 0)),
    ]
    v_pallet_drum_zone(roots[0], M)
    v_shipping_crate_stack(roots[1], M)
    v_safety_inspection_station(roots[2], M)
    stats = std.finish("dress_factory", roots, HERE)
    spec = f"""# Asset Specification: `dress_factory` (#141)

- **Category:** Tier 5 B4 Interior Dressing Packs
- **Dimensions (combined bounding):** {stats['dims'][0]} x {stats['dims'][1]} x {stats['dims'][2]} m
- **Triangle Count:** {stats['tris']:,} tris (limit <= 80,000 tris)
- **Variants:**
  1. `STD_dress_factory__pallet_drum_zone`: 1200 x 800 mm Euro pallet, 2x 200L ribbed steel drums, safety cone.
  2. `STD_dress_factory__shipping_crate_stack`: Stenciled plywood export crates with steel strapping + 2x 25L HDPE chemical jerrycans.
  3. `STD_dress_factory__safety_inspection_station`: Steel QC podium with angled clipboard & checklist + 2x reflective safety cones.
"""
    with open(os.path.join(HERE, "SPEC.md"), "w") as f:
        f.write(spec)


if __name__ == "__main__":
    main()
