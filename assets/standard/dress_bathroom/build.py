"""AVITOR Standard Kit: dress_bathroom (Tier 5 B4 Interior Dressing Packs, asset #140).
Curated residential & hospitality bathroom dressing groups: towels, pump soap/shampoo bottles,
textured bath mat, tissue box, toilet brush holder, and ceramic tumbler set.

Variants:
  - luxury_spa_vanity_set:    Marble vanity tray with amber-glass pump dispensers, rolled spa towels,
                              rectangular tissue box, and brushed-brass toothbrush tumbler (720 x 380 x 260 mm).
  - family_shower_caddy_set:  Woven cotton bath mat, folded towel stack, shampoo/conditioner/bodywash
                              pump bottles, and stainless toilet brush canister (820 x 540 x 440 mm).
  - guest_powder_room_set:    Compact travertine tray, ceramic hand-wash pump, folded hand towels,
                              matte-black tissue cube, and reed diffuser (520 x 320 x 240 mm).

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
        towel_white=std._principled("bath_towel_ivory", S("#F3F0E8"), rough=0.88, noise=0.14, bump=0.12),
        towel_sage=std._principled("bath_towel_sage", S("#7C8F82"), rough=0.88, noise=0.14, bump=0.12),
        towel_charcoal=std._principled("bath_towel_charcoal", S("#34383C"), rough=0.88, noise=0.14, bump=0.12),
        mat_boucle=std._principled("bath_mat_boucle", S("#DDD6CA"), rough=0.92, noise=0.18, bump=0.16),
        amber_glass=std._principled("bath_amber_glass", S("#5A2C0E"), rough=0.08, trans=0.72, coat=0.8, ior=1.51),
        frosted_glass=std._principled("bath_frosted_glass", S("#DCE4E6"), rough=0.28, trans=0.65, ior=1.48),
        ceramic_cream=std._principled("bath_ceramic_cream", S("#EDE8DE"), rough=0.18, coat=0.7, noise=0.03),
        ceramic_dark=std._principled("bath_ceramic_slate", S("#2A2D32"), rough=0.22, coat=0.6, noise=0.03),
        travertine=std._principled("bath_travertine", S("#D8CCB8"), rough=0.45, noise=0.10, bump=0.05),
        brass=std.M("brass"),
        stainless=std.M("stainless"),
        matte_black=std._principled("bath_matte_black", S("#161719"), rough=0.45),
        wood_teak=std._principled("bath_teak", S("#6E472B"), rough=0.42, noise=0.08, bump=0.04),
        label_paper=std._principled("bath_label_cream", S("#F2EDE2"), rough=0.55),
    )


def add_pump_bottle(name, r, h, loc, body_mat, pump_mat, label_mat, parent):
    std.cyl(f"{name}_body", r, h * 0.72, (loc[0], loc[1], loc[2] + h * 0.36), mat=body_mat, parent=parent, bev=0.004)
    std.cyl(f"{name}_shoulder", r * 0.65, h * 0.10, (loc[0], loc[1], loc[2] + h * 0.74), mat=body_mat, parent=parent, bev=0.002)
    std.cyl(f"{name}_neck", r * 0.32, h * 0.08, (loc[0], loc[1], loc[2] + h * 0.82), mat=pump_mat, parent=parent, bev=0.001)
    std.rbox(f"{name}_spout", (r * 0.30, r * 0.95, 0.012), (loc[0], loc[1] - r * 0.35, loc[2] + h * 0.88), mat=pump_mat, parent=parent, bev=0.002)
    std.cyl(f"{name}_label", r + 0.0008, h * 0.34, (loc[0], loc[1], loc[2] + h * 0.36), mat=label_mat, parent=parent, bev=0.0)


def add_folded_towel(name, size, loc, mat, parent):
    std.rbox(name, size, (loc[0], loc[1], loc[2] + size[2] * 0.5), mat=mat, parent=parent, bev=0.012, seg=3)


def add_rolled_towel(name, r, length, loc, mat, parent, rot=(math.pi / 2, 0, 0)):
    std.cyl(name, r, length, loc, mat=mat, parent=parent, rot=rot, verts=28, bev=0.008)


def build_variant(name, variant_fn, M, offset_x):
    root = std.root(name, (offset_x, 0, 0))
    variant_fn(root, M)
    return root


def v_luxury_spa_vanity(root, M):
    # Marble/travertine vanity tray
    std.rbox("spa_tray", (0.42, 0.24, 0.018), (-0.12, 0.0, 0.009), mat=M["travertine"], parent=root, bev=0.003)
    # 2 Amber glass pump bottles (soap & lotion)
    add_pump_bottle("soap", 0.036, 0.185, (-0.23, 0.02, 0.018), M["amber_glass"], M["brass"], M["label_paper"], root)
    add_pump_bottle("lotion", 0.034, 0.165, (-0.13, 0.03, 0.018), M["amber_glass"], M["brass"], M["label_paper"], root)
    # Ceramic/brass toothbrush tumbler + brushes
    std.cyl("tumbler", 0.040, 0.105, (-0.02, 0.02, 0.070), mat=M["ceramic_cream"], parent=root, bev=0.003)
    std.cyl("brush_1", 0.005, 0.175, (-0.03, 0.02, 0.105), mat=M["wood_teak"], parent=root, rot=(0.08, 0.05, 0), bev=0.001)
    std.cyl("brush_2", 0.005, 0.170, (-0.01, 0.01, 0.102), mat=M["towel_sage"], parent=root, rot=(-0.06, -0.05, 0), bev=0.001)
    # Tissue box
    std.rbox("tissue_box", (0.23, 0.125, 0.088), (0.22, 0.02, 0.044), mat=M["ceramic_cream"], parent=root, bev=0.004)
    std.rbox("tissue_slot", (0.09, 0.024, 0.004), (0.22, 0.02, 0.089), mat=M["brass"], parent=root, bev=0.001)
    std.rbox("tissue_puff", (0.065, 0.020, 0.042), (0.22, 0.02, 0.108), mat=M["towel_white"], parent=root, bev=0.004, rot=(0.15, 0, 0.2))
    # Rolled spa towels beside tray
    add_rolled_towel("roll_1", 0.042, 0.26, (-0.18, -0.14, 0.042), M["towel_white"], root, rot=(0, math.pi / 2, 0))
    add_rolled_towel("roll_2", 0.042, 0.26, (-0.18, -0.14, 0.115), M["towel_sage"], root, rot=(0, math.pi / 2, 0.04))


def v_family_shower_caddy(root, M):
    # Cotton boucle bath mat
    std.rbox("bath_mat", (0.76, 0.48, 0.014), (0.0, -0.02, 0.007), mat=M["mat_boucle"], parent=root, bev=0.006, seg=3)
    # Folded bath towel stack on teak stool/slat pad
    std.rbox("teak_pad", (0.34, 0.26, 0.022), (-0.18, 0.05, 0.025), mat=M["wood_teak"], parent=root, bev=0.003)
    add_folded_towel("towel_bot", (0.30, 0.22, 0.055), (-0.18, 0.05, 0.036), M["towel_charcoal"], root)
    add_folded_towel("towel_mid", (0.29, 0.21, 0.052), (-0.18, 0.05, 0.091), M["towel_white"], root)
    add_folded_towel("towel_top", (0.24, 0.18, 0.042), (-0.18, 0.05, 0.143), M["towel_sage"], root)
    # Shampoo, conditioner, body wash bottles
    add_pump_bottle("shampoo", 0.038, 0.215, (0.08, 0.12, 0.014), M["ceramic_dark"], M["matte_black"], M["label_paper"], root)
    add_pump_bottle("conditioner", 0.038, 0.215, (0.17, 0.12, 0.014), M["ceramic_cream"], M["matte_black"], M["label_paper"], root)
    add_pump_bottle("bodywash", 0.036, 0.195, (0.26, 0.12, 0.014), M["amber_glass"], M["matte_black"], M["label_paper"], root)
    # Stainless toilet brush canister
    std.cyl("brush_canister", 0.052, 0.240, (0.28, -0.10, 0.134), mat=M["stainless"], parent=root, bev=0.003)
    std.cyl("brush_lid", 0.054, 0.010, (0.28, -0.10, 0.256), mat=M["matte_black"], parent=root, bev=0.002)
    std.cyl("brush_handle", 0.010, 0.160, (0.28, -0.10, 0.340), mat=M["stainless"], parent=root, bev=0.002)


def v_guest_powder_room(root, M):
    std.rbox("powder_tray", (0.32, 0.20, 0.016), (-0.08, 0.0, 0.008), mat=M["ceramic_dark"], parent=root, bev=0.003)
    add_pump_bottle("handwash", 0.035, 0.175, (-0.16, 0.01, 0.016), M["frosted_glass"], M["matte_black"], M["label_paper"], root)
    # Reed diffuser
    std.cyl("diffuser_jar", 0.034, 0.095, (-0.02, 0.02, 0.064), mat=M["amber_glass"], parent=root, bev=0.003)
    std.cyl("diffuser_cap", 0.016, 0.020, (-0.02, 0.02, 0.118), mat=M["brass"], parent=root, bev=0.001)
    for i, ang in enumerate([(-0.14, 0.08), (0.12, -0.10), (0.04, 0.16), (-0.08, -0.14)]):
        std.cyl(f"reed_{i}", 0.002, 0.190, (-0.02, 0.02, 0.175), mat=M["wood_teak"], parent=root, rot=(ang[0], ang[1], 0), bev=0.0)
    # Folded guest hand towels + matte black tissue cube
    add_folded_towel("guest_towel_1", (0.20, 0.14, 0.032), (0.17, -0.06, 0.0), M["towel_white"], root)
    add_folded_towel("guest_towel_2", (0.19, 0.13, 0.028), (0.17, -0.06, 0.032), M["towel_sage"], root)
    std.rbox("tissue_cube", (0.135, 0.135, 0.135), (0.16, 0.09, 0.0675), mat=M["matte_black"], parent=root, bev=0.003)


def main():
    std.reset()
    M = mats()
    roots = [
        build_variant("dress_bathroom__luxury_spa_vanity_set", v_luxury_spa_vanity, M, -1.0),
        build_variant("dress_bathroom__family_shower_caddy_set", v_family_shower_caddy, M, 0.0),
        build_variant("dress_bathroom__guest_powder_room_set", v_guest_powder_room, M, 1.0),
    ]
    stats = std.finish("dress_bathroom", roots, HERE)
    spec = f"""# Asset Specification: `dress_bathroom` (#140)

- **Category:** Tier 5 B4 Interior Dressing Packs
- **Dimensions (combined bounding):** {stats['dims'][0]} x {stats['dims'][1]} x {stats['dims'][2]} m
- **Triangle Count:** {stats['tris']:,} tris (limit <= 80,000 tris)
- **Variants:**
  1. `STD_dress_bathroom__luxury_spa_vanity_set`: Travertine tray, amber-glass soap/lotion pumps, ceramic tumbler + brushes, tissue box, rolled spa towels.
  2. `STD_dress_bathroom__family_shower_caddy_set`: Cotton boucle bath mat, teak pad, 3-towel stack, shampoo/conditioner/bodywash bottles, stainless toilet brush canister.
  3. `STD_dress_bathroom__guest_powder_room_set`: Matte-slate tray, frosted-glass handwash pump, reed diffuser, guest hand towels, matte-black tissue cube.
"""
    with open(os.path.join(HERE, "SPEC.md"), "w") as f:
        f.write(spec)


if __name__ == "__main__":
    main()
