# designer_lighting — Technical Specification

**Asset ID:** `designer_lighting`
**Tier / Category:** Tier 6 · Part 4 — Premium (`#80`)
**Dimensions (combined 3-variant showcase):** `10.437 x 1.069 x 2.540 m`
**Triangle Count:** `85,620` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Sculptural Lighting Trio (Chandelier, Arched Floor Lamp & Table Lamp):**
  - 3-tier tilted halo ring pendant chandelier (`std.torus`) with inner emissive light rings and 9 swept suspension cables (`NURBS` curve).
  - Arched floor lamp with lathe-turned stone base, swept `NURBS` arc stem, and lathe-turned spun metal dome shade with warm diffuser.
  - Lathe-turned stone plinth supporting a sculpted metal-base & glowing opal-glass mushroom table lamp.
- **Variant Coverage:**
  - `normal_light`: Brushed brass metalwork, travertine stone, cool-white glow.
  - `warm_indian_lived_in`: Aged bronze metalwork, travertine stone, warm amber glow.
  - `premium_busy`: Matte black anodized metalwork, Nero dark marble, warm gallery glow.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

