# glass_ui_cards — Technical Specification

**Asset ID:** `glass_ui_cards`
**Tier / Category:** Tier 6 · Part 5 — Information Design 3D (`#97`)
**Dimensions (combined 3-variant showcase):** `5.100 x 0.480 x 0.580 m`
**Triangle Count:** `6,420` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Transmissive Beveled Glass UI Panels:** Layered floating glass panels (`craft.make_glass_mat`) with circular icon slots and rounded metric bars on chamfered presentation plinths.
- **Variant Coverage:**
  - `normal_light`: Single glass UI card with teal badge and slate metric bar.
  - `warm_indian_lived_in`: Staggered dual-card stack (amber + teal).
  - `premium_busy`: Triple-depth glass card cascade with brushed-gold bars on dark navy-slate plinth.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

