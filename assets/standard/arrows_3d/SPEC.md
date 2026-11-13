# arrows_3d — Technical Specification

**Asset ID:** `arrows_3d`
**Tier / Category:** Tier 6 · Part 5 — Information Design 3D (`#84`)
**Dimensions (combined 3-variant showcase):** `5.600 x 0.450 x 0.462 m`
**Triangle Count:** `6,048` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Swept NURBS / Bezier 3D Curves + Turned Cones:** Smoothly curved volumetric flow tubes (`std.curve_tube` / swept bevel profiles) paired with lathe-turned conical arrowheads and circular collar rings on dark slate presentation plinths.
- **Variant Coverage:**
  - `normal_light`: Clean matte terracotta/teal flow arc showing upward supply airflow.
  - `warm_indian_lived_in`: Warm amber/brass curved return-loop arrow with dual directional heads.
  - `premium_busy`: Multi-stream S-curve paired brushed-brass and deep-teal flow ribbons indicating heat-exchange circulation.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

