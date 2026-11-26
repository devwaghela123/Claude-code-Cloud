# thermometer_gauge — Technical Specification

**Asset ID:** `thermometer_gauge`
**Tier / Category:** Tier 6 · Part 5 — Information Design 3D (`#86`)
**Dimensions (combined 3-variant showcase):** `3.960 x 0.240 x 0.980 m`
**Triangle Count:** `12,156` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Glass Tube & Spherical Bulb:** Transmissive outer glass tube (`craft.make_glass_mat`), spherical liquid reservoir bulb, internal mercury/coolant column scaled per variant, and 9 graduated tick bars on a chamfered standing backplate.
- **Variant Coverage:**
  - `normal_light`: Cool-blue indicator at ~40% height on matte white plate.
  - `warm_indian_lived_in`: Warm coral-red indicator at ~75% height on cream plate.
  - `premium_busy`: Champagne-gold indicator at ~60% height on matte obsidian backplate.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

