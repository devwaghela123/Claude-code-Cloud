# Asset Specification: `set_restaurant` (Fine-Dining Restaurant Hall + Bar + Open Kitchen Pass)

- **Asset ID:** `set_restaurant` (#100)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Floor Area:** ~160 m² / 1,750 sq ft (14.5 m x 11.0 m clear interior, 3.6 m slab-to-soffit height)
- **Output Files:**
  - `set_restaurant.blend` (1705.8 KB, compressed, limit < 25 MB)
  - `set_restaurant.glb` (5631.3 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 132.41 s total Cycles AgX render on Apple M-series CPU (~44.1 s/view)
- **Triangle Density:** ~177,092 tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural Floor Plan & Functional Zoning
1. **Main Fine-Dining Hall (South & Center, ~95 m²):**
   - 7x `restaurant_dining_set` (`STD_restaurant_dining_set__bistro_marble_brass` & `STD_restaurant_dining_set__scandinavian_oak`) arranged in two spacious dining aisles plus a featured Chef's Table (28 total covers).
   - Full-width streetfront glazed curtain wall with architectural brass mullions and emerald wainscoting.
2. **Cocktail & Sommelier Bar Zone (East Wing, ~25 m²):**
   - 1x `bar_counter` (`STD_bar_counter__luxury_speakeasy`) positioned along the East dining perimeter.
3. **Open Culinary Pass Window & Show Kitchen (North Center, ~25 m²):**
   - 6.0 m wide architectural pass aperture with heated Calacatta marble pass counter and overhead brass heat-lamp gantry.
   - 2x `kitchen_line` (`STD_kitchen_line__french_suite_luxury`) visible directly through the pass window.
4. **AVITOR MEP Plant & Heat Recovery Room (NW Corner, ~15 m²):**
   - 1x `avitor` (`STD_avitor__8tr_closed`) 8 TR heat pump unit providing simultaneous dining hall space cooling and culinary hot water generation.
   - 1x `hw_tank` (`STD_hw_tank__L500`) 500 L thermal storage tank.

---

## MEP & HVAC System Integration
- **Ceiling 4-Way Cassettes:**
  - 5x `cassette_4way` (`STD_cassette_4way`) flush-mounted in the 3.00 m acoustic suspended ceiling grid over the dining hall and cocktail bar.
- **MEP Hot & Chilled Water Headers:**
  - Ø45 mm insulated chilled water supply and return headers (blue) routed in the ceiling plenum above the dining floor connecting the AVITOR 8 TR unit to all 5 ceiling cassettes.
  - Ø35 mm insulated hot water header (red) routed from the 500 L thermal tank to the open kitchen pass prep sinks and the East cocktail bar glasswasher station.
  - Ø28 mm PVC sloped condensate drain header collecting all 5 cassettes to the back-of-house floor gully.

---

## 3 Production Variants
1. `parisian_bistro_evening` (Variant 0):
   - Walnut parquet flooring, deep emerald wainscoting, Calacatta marble bistro tables, French luxury cooking suite, warm 2700K evening ambience.
2. `nordic_gastronomy_day` (Variant 1):
   - Bleached oak floor, limewashed linen walls, Scandinavian oak dining sets, monolithic bar counter, 5000K daylight.
3. `industrial_steakhouse_night` (Variant 2):
   - Smoked concrete slab, aged brick walls, blackened steel trim, saddle leather seating, zinc bar counter, moody night spotlights.

---

## 5 Named Production Cameras
- `Cam_Hero_Dining_Hall`: 32mm wide perspective across the main fine-dining hall toward the open kitchen pass and cocktail bar.
- `Cam_Cocktail_Bar`: 42mm framing of the feature cocktail & sommelier bar counter.
- `Cam_Open_Kitchen_Pass`: 40mm view into the illuminated open culinary pass window and French cooking suite.
- `Cam_Banquette_Aisle`: 48mm intimate table-level perspective down the dining table clusters.
- `Cam_MEP_Headers_Cutaway`: 36mm technical view of the ceiling 4-way cassettes, MEP hot/chilled water headers, and AVITOR plant.
