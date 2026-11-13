# luxury_cars — Technical Specification

**Asset ID:** `luxury_cars`
**Tier / Category:** Tier 6 · Part 4 — Premium (`#81`)
**Dimensions (combined 3-variant showcase):** `16.118 x 2.220 x 1.230 m`
**Triangle Count:** `51,336` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Sculpted Grand-Tourer Luxury Sedan:** Smoothly lofted and subdivided aerodynamic body shell (`bmesh` cross-section loft + Subsurf 2), fastback tinted glass greenhouse canopy, flush front grille and LED light bars, sculpted side mirrors, and 4 multi-spoke alloy wheels with tires, brake discs, and painted calipers.
- **Variant Coverage:**
  - `normal_light`: Metallic silver coachwork.
  - `warm_indian_lived_in`: Warm champagne metallic coachwork.
  - `premium_busy`: Deep obsidian black metallic coachwork.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

