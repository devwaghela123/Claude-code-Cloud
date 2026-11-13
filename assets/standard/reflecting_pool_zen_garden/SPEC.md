# reflecting_pool_zen_garden — Technical Specification

**Asset ID:** `reflecting_pool_zen_garden`
**Tier / Category:** Tier 6 · Part 4 — Premium (`#82`)
**Dimensions (combined 3-variant showcase):** `13.200 x 2.400 x 0.732 m`
**Triangle Count:** `27,852` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Architectural Reflecting Pool & Zen Garden:** Chamfered stone coping basin with glossy recessed water plane, raised zen gravel island with concentric raked ripple rings (`std.torus`), organically displaced subsurfed river boulders (`bmesh` icosphere), 4 floating travertine stepping pads, and a lathe-turned bronze zen lantern (`craft.make_lathe`).
- **Variant Coverage:**
  - `normal_light`: Travertine coping rim with teal-tinted reflecting water.
  - `warm_indian_lived_in` / `premium_busy`: Dark basalt coping rim with deep reflecting water.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

