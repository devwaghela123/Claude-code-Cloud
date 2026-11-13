# calendar_page — Technical Specification

**Asset ID:** `calendar_page`
**Tier / Category:** Tier 6 · Part 5 — Information Design 3D (`#91`)
**Dimensions (combined 3-variant showcase):** `4.105 x 0.262 x 0.592 m`
**Triangle Count:** `28,284` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Spiral-Bound Easel Flip Calendar:** Angled easel backing, beveled page stack, colored header band, 5 chrome binding rings (`std.torus`), and extruded 3D month/day typography.
- **Variant Coverage:**
  - `normal_light`: Sky-blue header `"MAY 15"`.
  - `warm_indian_lived_in`: Terracotta-coral header `"JUN 04"`.
  - `premium_busy`: Matte charcoal header `"DAYS 365"`.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

