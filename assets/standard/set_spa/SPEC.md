# Asset Specification: `set_spa` (Luxury Wellness & Hydrotherapy Spa Suite)

- **Asset ID:** `set_spa` (#96)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Film 02 Wellness & Hospitality)
- **Floor Area:** ~1,507 sq ft / 140 m² (14.0 m x 10.0 m clear interior, 3.4 m slab-to-soffit height)
- **Output Files:**
  - `set_spa.blend` (1673.4 KB, compressed, limit < 25 MB)
  - `set_spa.glb` (4689.8 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** 171.91 s total Cycles AgX render on Apple M-series CPU (~57.3 s/view)
- **Geometry Density:** ~83,495 polygons/tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural Floor Plan & Functional Zoning
Designed to 5-star resort wellness sanctuary standards (Aman / Six Senses spatial benchmarks):
1. **Reception & Apothecary Sanctuary (SW, ~26 m²):**
   - Glazed courtyard entrance with champagne bronze architectural mullions.
   - 1x `reception_desk` in fluted timber with concealed LED toe-kick.
   - 2x `retail_shelf` backlit essential oil and botanical display shelves.
2. **Relaxation & Herbal Tea Lounge (Center-South, ~34 m²):**
   - 1x `sofa_set` (`STD_sofa_set__curved_boucle_lounge`) sculptural curved bouclé lounge sofa with monolithic travertine tea table.
   - Direct sightlines into the hydrotherapy sanctuary through full-height low-iron glass screens.
3. **Single Aesthetic & Massage Suite (North-Central, ~16 m²):**
   - Enclosed behind an acoustic Hinoki cypress vertical slatted screen.
   - 1x `treatment_bed` (`STD_treatment_bed__luxury_spa`) motorized multi-section wellness couch with 2700K underglow plinth.
4. **VIP Couple Treatment Suite (NE, ~24 m²):**
   - Dual synchronized `treatment_bed` tables spaced on 1.50 m centers with dedicated overhead ceiling cassette and perimeter warm cove lighting.
5. **Hydrotherapy Whirlpool & Rain Shower Wet Zone (East, ~26 m²):**
   - Raised 180 mm teak & travertine wet deck bordered by a river-pebble perimeter trench drain.
   - 1x `jacuzzi` (`STD_jacuzzi__sunken_timber`) commercial hydrotherapy whirlpool spa tub.
   - 2x glass-enclosed rain shower stalls equipped with `shower_set` (`STD_shower_set__luxury_ceiling_rain`) 400x400 mm ceiling rain plates and thermostatic mixers.
   - 2x `vanity_basin` (`STD_vanity_basin__monolithic_travertine`) carved stone trough vanities.
6. **MEP Plant & Thermal Recovery Room (NW, ~14 m²):**
   - Dedicated acoustic-lined utility plant room housing 1x `avitor` (`STD_avitor__5tr_closed`) 5 TR hydronic heat pump and 1x `hw_tank` (`hw_tank__L300`) 300 L insulated hot-water cylinder on 100 mm concrete pads.

---

## MEP & Hydronic System Integration
- **7 °C Chilled-Water Space Cooling Loop (Blue Ø40 mm):**
  - Overhead insulated chilled-water supply and return loop connecting the AVITOR 5 TR unit to 4x `cassette_4way` ceiling cassettes across the lounge and treatment suites.
- **60 °C Free Domestic Hot-Water Loop (Red Ø32 mm):**
  - Heat rejected from spa cooling is recovered by the AVITOR unit to charge the 300 L storage tank at 60 °C, routed via insulated overhead red headers with vertical drops to the hydrotherapy jacuzzi heat exchanger, both rain shower stalls, and twin stone vanity basins.
- **Condensate & Cold Make-Up Piping:**
  - Sloped UPVC condensate drainage header (Ø25 mm) and municipal cold-water feed (Ø32 mm).

---

## 3 Production Variants
1. `zen_travertine_day` (Variant 0):
   - Honed Italian travertine slab flooring, warm limestone plaster walls, Hinoki cypress timber screens, 5200K courtyard daylight + 2700K warm coves.
2. `volcanic_basalt_evening` (Variant 1):
   - Honed charcoal volcanic basalt floor, dark tadelakt plaster, smoked American walnut, freestanding slate jacuzzi, Thai platform beds, evening candlelit 2700K illumination.
3. `hinoki_thermal_noon` (Variant 2):
   - Venetian micro-terrazzo floor, Western Red Cedar barrel plunge (`STD_jacuzzi__round_plunge`), dual terrazzo vanities, bright 5600K zenith sunlight.

---

## 5 Named Production Cameras
- `Cam_Hero_Lounge`: 30mm wide architectural view from entrance across reception and bouclé relaxation lounge.
- `Cam_Couple_Suite`: 38mm framing of the dual-bed VIP couple massage suite through the slatted timber screen.
- `Cam_Hydro_Jacuzzi`: 35mm perspective of the raised hydrotherapy whirlpool deck and rain shower enclosures.
- `Cam_Plant_MEP`: 36mm technical view of the AVITOR 5 TR unit, 300L tank, and color-coded 60 °C / 7 °C manifolds.
- `Cam_Cutaway_Xray`: 52mm elevated cutaway overview exposing the complete spa floor plan, cassettes, and MEP pipework.
