# flow_ribbons — Technical Specification

**Asset ID:** `flow_ribbons`
**Tier / Category:** Tier 6 · Part 5 — Information Design 3D (`#98`)
**Dimensions (combined 3-variant showcase):** `5.200 x 0.500 x 0.482 m`
**Triangle Count:** `7,094` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Swept 3D NURBS Air & Coolant Ribbons:** Extruded smooth 3D NURBS curve ribbons (`extrude` + bevel depth) terminating in conical directional arrowheads over chamfered plinths.
- **Variant Coverage:**
  - `normal_light`: Single cool-blue supply airflow wave.
  - `warm_indian_lived_in`: Intertwined coral heat-rejection & teal cool-return ribbons.
  - `premium_busy`: Dual teal & brushed-gold circulation ribbons over dark obsidian plinth.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

