# pressure_gauge — Technical Specification

**Asset ID:** `pressure_gauge`
**Tier / Category:** Tier 6 · Part 5 — Information Design 3D (`#87`)
**Dimensions (combined 3-variant showcase):** `4.104 x 0.132 x 0.692 m`
**Triangle Count:** `20,160` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Turned Bezel & Industrial Fitting:** Smooth toroidal bezel rim, cylindrical pressure casing, hexagonal brass/steel coupling nut and bottom stem, 11 radial dial ticks, tapered indicator needle at distinct pressure readings, and clear glass lens (`craft.make_glass_mat`).
- **Variant Coverage:**
  - `normal_light`: Brushed stainless steel casing with low-mid reading.
  - `warm_indian_lived_in`: Satin brass casing with high-pressure reading.
  - `premium_busy`: Anodized obsidian casing with mid-high reading.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

