"""Tier 6 #47: pack_pantry_cafe — Office pantry / café counter prop pack (3 variants)."""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "standard", "_lib"))

import std  # noqa: E402
import craft  # noqa: E402


def build_espresso_machine(name, loc, body_mat, chrome_mat, dark_mat, cup_mat, parent):
    g = bpy.data.objects.new(name, None); g.location = loc; craft.link_obj(g, parent)
    std.rbox("espresso_body", (0.28, 0.32, 0.30), (0, 0, 0.17), bev=0.025, mat=body_mat, parent=g)
    std.rbox("drip_tray", (0.27, 0.14, 0.03), (0, -0.15, 0.015), bev=0.008, mat=chrome_mat, parent=g)
    std.cyl("group_head", 0.038, 0.06, (0, -0.14, 0.21), mat=chrome_mat, parent=g)
    std.cyl("portafilter_cup", 0.034, 0.035, (0, -0.14, 0.17), mat=chrome_mat, parent=g)
    std.cyl("portafilter_handle", 0.012, 0.11, (0, -0.22, 0.17), rot=(math.pi / 2, 0, 0), mat=dark_mat, parent=g)
    std.cyl("steam_wand", 0.005, 0.11, (0.09, -0.14, 0.17), rot=(0.25, -0.15, 0), mat=chrome_mat, parent=g)
    craft.make_lathe("bean_hopper", [
        (0.0, 0.0), (0.045, 0.0), (0.065, 0.09), (0.068, 0.12), (0.0, 0.12)
    ], segments=28, mat=dark_mat, parent=g, loc=(0, 0.04, 0.32), subsurf=1)
    craft.make_ceramic_bowl("espresso_cup", 0.032, 0.055, (0, -0.14, 0.03), cup_mat, g)
    return g


def build_kettle_or_dispenser(name, loc, mat_body, mat_accent, is_kettle, parent):
    g = bpy.data.objects.new(name, None); g.location = loc; craft.link_obj(g, parent)
    if is_kettle:
        craft.make_lathe("kettle_body", [
            (0.0, 0.0), (0.085, 0.0), (0.092, 0.02), (0.082, 0.14),
            (0.068, 0.21), (0.065, 0.22), (0.0, 0.22)
        ], segments=32, mat=mat_body, parent=g, loc=(0, 0, 0), subsurf=1)
        std.torus("kettle_handle", 0.045, 0.009, (0.085, 0, 0.12), rot=(0, math.pi / 2, 0), mat=mat_accent, parent=g)
    else:
        std.rbox("dispenser_base", (0.28, 0.30, 0.38), (0, 0, 0.19), bev=0.02, mat=mat_body, parent=g)
        craft.make_lathe("water_jug", [
            (0.0, 0.0), (0.11, 0.0), (0.115, 0.16), (0.045, 0.24), (0.038, 0.27), (0.0, 0.27)
        ], segments=28, mat=mat_accent, parent=g, loc=(0, 0, 0.38), subsurf=1)
    return g


def build_variant(name, origin_x, mode):
    r = std.root(f"pack_pantry_cafe__{name}", loc=(origin_x, 0, 0))

    chrome = std._principled("pc_chrome", std._srgb("#D8DCE0"), metal=0.92, rough=0.14)
    dark_m = std._principled("pc_dark", std._srgb("#25282C"), metal=0.25, rough=0.38)
    wood = craft.make_wood_mat("pc_wood", "#8E6542", "#6A472B", rough=0.35)
    ceramic_w = std._principled("pc_cer_w", std._srgb("#F2EFE8"), rough=0.22)
    ceramic_t = std._principled("pc_cer_t", std._srgb("#C26D4A"), rough=0.42)
    brass = std._principled("pc_brass", std._srgb("#C9A154"), metal=0.88, rough=0.22)
    glass = craft.make_glass_mat("pc_glass", "#E5F2F5")
    pastry = std._principled("pc_pastry", std._srgb("#C78A47"), rough=0.58)
    green_tea = std._principled("pc_tea", std._srgb("#5A7D56"), rough=0.45)

    body_m = chrome if mode == "normal" else (dark_m if mode == "indian" else brass)
    build_espresso_machine(f"{name}_espresso", (-0.52, 0.0, 0.0), body_m, chrome, dark_m, ceramic_w, r)

    if mode == "normal":
        build_kettle_or_dispenser(f"{name}_kettle", (-0.12, 0.04, 0.0), chrome, dark_m, True, r)
    elif mode == "indian":
        build_kettle_or_dispenser(f"{name}_kettle", (-0.12, 0.04, 0.0), brass, wood, True, r)
    else:
        build_kettle_or_dispenser(f"{name}_dispenser", (-0.10, 0.02, 0.0), dark_m, glass, False, r)

    for i, (mx, my, mat) in enumerate([
        (0.18, -0.05, ceramic_w if mode != "indian" else ceramic_t),
        (0.28, -0.04, ceramic_w if mode == "normal" else green_tea),
        (0.23, 0.07, ceramic_t if mode != "premium" else dark_m),
    ]):
        craft.make_ceramic_bowl(f"{name}_mug_{i}", 0.042, 0.095, (mx, my, 0), mat, r)

    craft.make_lathe(f"{name}_cake_stand", [
        (0.0, 0.0), (0.075, 0.0), (0.025, 0.03), (0.022, 0.08),
        (0.145, 0.095), (0.145, 0.11), (0.0, 0.11)
    ], segments=32, mat=wood if mode != "premium" else ceramic_w, parent=r, loc=(0.52, 0.0, 0.0), subsurf=1)
    for j, (px, py) in enumerate([(-0.04, -0.02), (0.04, 0.02), (0.0, -0.05)]):
        craft.make_organic_slab(f"{name}_pastry_{j}", 0.04, 0.028, 0.028, (0.52 + px, py, 0.11), pastry, r, kidney=0.35, edge_bevel=0.01)

    if mode in ("indian", "premium"):
        craft.make_lathe(f"{name}_cloche", [
            (0.135, 0.0), (0.135, 0.08), (0.09, 0.15), (0.02, 0.175), (0.024, 0.195), (0.0, 0.198)
        ], segments=32, mat=glass, parent=r, loc=(0.52, 0.0, 0.11), subsurf=1)

    if mode == "premium":
        std.rbox(f"{name}_menu_frame", (0.28, 0.025, 0.38), (0.86, 0.06, 0.19), bev=0.008, mat=wood, parent=r)
        std.rbox(f"{name}_menu_board", (0.24, 0.01, 0.34), (0.86, 0.048, 0.19), bev=0.002, mat=dark_m, parent=r)

    return r


def main():
    std.reset()
    roots = [
        build_variant("normal_light", -2.1, "normal"),
        build_variant("warm_indian_lived_in", 0.0, "indian"),
        build_variant("premium_busy", 2.2, "premium"),
    ]
    stats = std.finish("pack_pantry_cafe", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, res=720, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
