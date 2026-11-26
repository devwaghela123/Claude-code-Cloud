# Asset Specification: `set_villa` (Luxury Modern Indian Villa & Rear MEP Yard Set)

- **Asset ID:** `set_villa` (#114)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Luxury Residential Villa & MEP Compound)
- **Plot Area:** ~3,290 sq ft / 306.0 m² walled compound (18.0 m x 17.0 m plot)
- **Output Files:**
  - `set_villa.blend` (1826.9 KB, compressed, limit < 25 MB)
  - `set_villa.glb` (4831.9 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 169.19 s total Cycles AgX render on Apple M-series CPU (~56.4 s/view)
- **Triangle Density:** ~97,593 tris (instanced via Blender Collection Instances)

---

## Architectural Compound & Landscaping Layout
1. **2-Storey Luxury Modern Indian Villa (`villa`):**
   - Centered architectural residence (`STD_villa__contemporary_concrete_villa`) featuring cantilevered upper balconies, floor-to-ceiling glazing, and clean unblemished exterior elevations free of split AC condensers.
2. **Driveway & Arrival Forecourt (`car_hatch`, `street_kit`):**
   - Travertine-paved driveway apron on the East side accessed through an open architectural bronze-slat sliding gate, with a parked electric hatchback (`STD_car_hatch__modern_compact_electric_hatch`) and pathway lighting (`STD_street_kit__modern_led_streetlamp_bench_bollards`).
3. **Tropical Compound Landscaping (`tree_pack`):**
   - Front West lawn anchored by a pair of Royal Palms (`STD_tree_pack__royal_palm_avenue_pair`), rear East garden shaded by a Gulmohar/Plumeria cluster (`STD_tree_pack__tropical_gulmohar_plumeria_cluster`), and verandah terraces dressed with potted Ficus/Monstera sets (`STD_tree_pack__potted_ficus_monstera_set`).
4. **Dedicated Rear MEP Service Yard (`avitor`, `hw_tank`, `equipment_pad`):**
   - Screened service apron along the North rear setback housing 1x `avitor` 5 TR heat pump (`STD_avitor__5tr_closed`) and 1x 300 L pressurized hot-water storage cylinder (`STD_hw_tank__L300`) mounted on vibration-isolated concrete equipment pads (`STD_equipment_pad__yard_pad`).
   - Insulated chilled-water supply/return lines (Ø40 mm blue/cyan) and 60 °C domestic hot-water line (Ø32 mm red) pass cleanly through stainless-steel weatherproof wall sleeves (`Sleeve_CHW_Supply`, `Sleeve_CHW_Return`, `Sleeve_DHW_60C`) into the villa's internal MEP riser shaft.

---

## 3 Production Variants
1. `contemporary_concrete_day` (Variant 0):
   - Board-formed architectural concrete villa, travertine driveway pavers, warm plaster compound walls, 5200K morning sun.
2. `minimalist_glass_twilight` (Variant 1):
   - Minimalist glass pavilion villa (`STD_villa__minimalist_glass_pavilion`), dark basalt driveway, warm 2700K interior and garden twilight illumination.
3. `tropical_kerala_heritage_noon` (Variant 2):
   - Traditional sloped-roof Kerala villa (`STD_villa__traditional_sloped_roof_kerala`), laterite cobblestone driveway, lush noon sunlight.

---

## 5 Named Production Cameras
- `Cam_Hero_Villa_Driveway`: 32mm wide architectural hero shot from the compound gate across the driveway, parked car, and tropical palms.
- `Cam_Garden_Terrace`: 40mm view across the landscaped lawn and verandah planters toward the double-height living facade.
- `Cam_Rear_MEP_Yard`: 38mm close technical framing of the rear service yard showing the AVITOR 5 TR unit, 300L hot-water tank, and insulated pipes entering the villa wall sleeves.
- `Cam_Side_Alley_PipeRun`: 45mm perspective along the rear service setback highlighting the equipment pads and wall penetrations.
- `Cam_Aerial_Compound`: 50mm elevated bird's-eye overview of the 300 m² walled compound, landscaping, and rear MEP yard.
