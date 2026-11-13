# app_screens_pack — Technical Specification

**Asset ID:** `app_screens_pack`
**Tier / Category:** Tier 6 · Part 5 — Information Design 3D (`#96`)
**Dimensions (combined 3-variant showcase):** `4.900 x 0.420 x 0.763 m`
**Triangle Count:** `11,476` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Chamfered Mobile & Tablet HVAC Control Frames:** Tilted metallic device frames (`-0.12` to `-0.18 rad`) with recessed dark-navy displays, circular thermostat dial rings (`std.torus`), and 3-zone status pills on brushed display stands.
- **Variant Coverage:**
  - `normal_light`: Brushed-silver smartphone with cobalt dial UI.
  - `warm_indian_lived_in`: Matte-black tablet with warm amber dial UI.
  - `premium_busy`: Paired dark tablet (teal UI) + brushed-gold smartphone (amber UI) on black anodized stand.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

