# charts_3d — Technical Specification

**Asset ID:** `charts_3d`
**Tier / Category:** Tier 6 · Part 5 — Information Design 3D (`#93`)
**Dimensions (combined 3-variant showcase):** `5.250 x 0.650 x 0.786 m`
**Triangle Count:** `13,996` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Volumetric Data Visualization:** Rounded beveled bar columns, swept NURBS trend curve with spherical data nodes, and exploded multi-wedge 3D donut chart on chamfered plinths.
- **Variant Coverage:**
  - `normal_light`: 5 ascending slate/blue/teal bars with amber NURBS trend line.
  - `warm_indian_lived_in`: 3-slice exploded 3D donut chart in teal, amber, and cobalt.
  - `premium_busy`: Dual-series comparison bars with brushed-gold trend line on dark obsidian plinth.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

