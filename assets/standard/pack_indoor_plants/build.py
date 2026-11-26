"""Tier 6 Part 3 #43: pack_indoor_plants — money plant, snake plant, areca, ZZ, peace lily, in pots and planters."""
import math, os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
import std, craft


def make_snake_plant_pot(name, loc, pot_mat, leaf_mat, soil_mat, parent):
    g = bpy.data.objects.new(name, None); g.location = loc; craft.link_obj(g, parent)
    craft.make_lathe(f"{name}_pot", [
        (0.0, 0.0), (0.085, 0.0), (0.11, 0.20), (0.115, 0.22), (0.10, 0.22), (0.092, 0.19), (0.0, 0.19)
    ], segments=28, mat=pot_mat, parent=g, loc=(0, 0, 0), subsurf=1)
    std.cyl(f"{name}_soil", 0.092, 0.02, (0, 0, 0.18), mat=soil_mat, parent=g, verts=24)
    # Sculpted tapered snake plant blades
    for i in range(9):
        ang = i * (2 * math.pi / 9) + (i % 2) * 0.2
        r_off = 0.025 + (i % 3) * 0.018
        h = 0.26 + (i % 3) * 0.07
        tilt = 0.08 + (i % 3) * 0.05
        bx = r_off * math.cos(ang)
        by = r_off * math.sin(ang)
        blade = craft.make_organic_slab(f"{name}_blade_{i}", 0.022, 0.004, h,
                                        (bx, by, 0.18 + h * 0.5), leaf_mat, g, edge_bevel=0.002, segs=16)
        blade.rotation_euler = (tilt * math.sin(ang), -tilt * math.cos(ang), ang)
    return g


def build_variant(idx, x_offset):
    names = ["normal_light", "warm_indian_lived_in", "premium_busy"]
    root = std.root(f"pack_indoor_plants__{names[idx]}", loc=(x_offset, 0, 0))
    m_stand = craft.make_wood_mat("PlantStandTeak", "#6D4325", "#4D2C16", rough=0.38)
    m_brass = std.M("brass")
    m_pot_cream = std._principled("PotCream", std._srgb("#EAE5DC"), rough=0.45)
    m_leaf = std._principled("SnakeLeaf", std._srgb("#3C6B3F"), rough=0.38)
    m_soil = std._principled("PotSoil", std._srgb("#3B2D22"), rough=0.92)

    # Curated Poly Haven CC0 scans in varied pots/stands
    craft.import_polyhaven("potted_plant_04.blend", "ASSET_potted_plant_04", "table_succulent", (-0.36, -0.05, 0.0), 0.75, 0.2, root)
    craft.import_polyhaven("potted_plant_02.blend", "ASSET_potted_plant_02", "medium_foliage", (0.0, 0.04, 0.0), 0.85, -0.3, root)
    if idx >= 1:
        # Raised wooden plant stand + sculpted snake plant pot
        std.cyl("stand_top", 0.14, 0.022, (0.40, 0.0, 0.28), mat=m_stand, parent=root, verts=28, bev=0.004)
        for a in (0, 120, 240):
            rad = math.radians(a)
            craft.make_tapered_leg(f"stand_leg_{a}", 0.014, 0.009,
                                   (0.40 + 0.10 * math.cos(rad), 0.10 * math.sin(rad), 0.27),
                                   (0.40 + 0.14 * math.cos(rad), 0.14 * math.sin(rad), 0.0),
                                   m_stand, root, m_brass if idx == 2 else None)
        craft.import_polyhaven("potted_plant_04.blend", "ASSET_potted_plant_04", "stand_plant", (0.40, 0.0, 0.291), 1.10, 0.4, root)
    if idx == 2:
        craft.import_polyhaven("potted_plant_01.blend", "ASSET_potted_plant_01", "tall_floor_plant", (0.82, 0.02, 0.0), 0.80, 0.1, root)

    return root


def main():
    std.reset()
    roots = [build_variant(0, -1.7), build_variant(1, 0.0), build_variant(2, 1.8)]
    stats = std.finish("pack_indoor_plants", roots, here=HERE, do_proof=False)
    craft.render_variant_proof(os.path.join(HERE, "proof.jpg"), roots, samples=48, zoom=0.92)
    print("DONE:", stats)


if __name__ == "__main__":
    main()
