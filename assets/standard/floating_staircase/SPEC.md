# floating_staircase — Technical Specification

**Asset ID:** `floating_staircase`
**Tier / Category:** Tier 6 · Part 4 — Premium (`#65`)
**Dimensions (combined 3-variant showcase):** `10.342 x 3.300 x 2.798 m`
**Triangle Count:** `10,188` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Cantilevered Treads & Frameless Glass Balustrade:** 10 cantilevered timber treads anchored to a structural stringer wall with concealed metal collars, paired with a ramped frameless glass balustrade (`craft.make_glass_mat`) and exact-span cylindrical handrail (`craft.make_tapered_leg`).
- **Variant Coverage:**
  - `normal_light`: Light oak treads, matte white wall, black steel handrail.
  - `warm_indian_lived_in`: Walnut treads, warm plaster wall, brushed-brass handrail.
  - `premium_busy`: Walnut treads, dark slate architectural wall, brushed-brass handrail.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

