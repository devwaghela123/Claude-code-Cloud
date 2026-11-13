# energy_meter_display — Technical Specification

**Asset ID:** `energy_meter_display`
**Tier / Category:** Tier 6 · Part 5 — Information Design 3D (`#88`)
**Dimensions (combined 3-variant showcase):** `3.660 x 0.164 x 0.620 m`
**Triangle Count:** `16,484` tris
**Variants:** `normal_light` · `warm_indian_lived_in` · `premium_busy`

## Geometry & Craftsmanship
- **Chamfered Wall Meter & Segmented LED Display:** Beveled enclosure housing, raised display bezel, dark recessed LCD/OLED face, extruded 3D readout text, 6 segmented status bar blocks, and bottom terminal lugs.
- **Variant Coverage:**
  - `normal_light`: White housing displaying `"14.8 kWh"` with 3/6 active LED segments.
  - `warm_indian_lived_in`: Warm ivory housing displaying `"3.2 kW"` with 4/6 active LED segments.
  - `premium_busy`: Dark slate housing displaying `"42% SAVED"` with 6/6 active LED segments.

## Validation
- `std.check_pivots` passed (`0` errors).
- `proof.jpg` visually inspected across all 3 variants.

