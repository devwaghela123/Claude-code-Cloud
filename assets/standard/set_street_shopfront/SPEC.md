# Asset Specification: `set_street_shopfront` (Indian Urban High-Street Exterior Set)

- **Asset ID:** `set_street_shopfront` (#113)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Mixed-Use Urban High-Street Exterior)
- **Street Frontage & Footprint:** ~28.0 m x 19.5 m urban plot (~25 m active retail frontage)
- **Output Files:**
  - `set_street_shopfront.blend` (2021.9 KB, compressed, limit < 25 MB)
  - `set_street_shopfront.glb` (5882.1 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 70.75 s total Cycles AgX render on Apple M-series CPU (~23.6 s/view)
- **Triangle Density:** ~111,960 tris (instanced via Blender Collection Instances)

---

## Urban Streetscape & Mixed-Use Architecture
1. **Ground-Floor Retail Shopfront Row (`shopfront`):**
   - 3 contiguous retail modules (`STD_shopfront__contemporary_boutique_facade` & `STD_shopfront__ground_floor_glass_retail_awning`) spanning the ground-level commercial podium.
   - Continuous illuminated brand-slot fascia signage band (`Brand_Fascia_SignBox` + 3 backlit LED brand slots) at Z = 3.45–4.15 m for customizable client/retail branding.
2. **Mid-Rise Apartment Building Above (`apartment_block`):**
   - 4-storey Indian urban residential/mixed-use upper structure (`STD_apartment_block__indian_midrise_4floor_balconies`) rising above the retail podium with recessed balconies.
3. **Pedestrian Promenade, Street Furniture & Parked Cars (`street_kit`, `car_hatch`, `tree_pack`):**
   - Raised granite-curbed pedestrian sidewalk with 4x street furniture modules (`STD_street_kit__modern_led_streetlamp_bench_bollards`).
   - 2x parked urban hatchbacks (`STD_car_hatch__modern_compact_electric_hatch` & `STD_car_hatch__subcompact_crossover`) along the asphalt roadway.
   - Flanking tropical Gulmohar/Plumeria street tree clusters (`STD_tree_pack__tropical_gulmohar_plumeria_cluster`).
4. **Side/Rear MEP Service Alley (Single Clean AVITOR vs Split AC Clutter):**
   - East service alley features a single consolidated `avitor` 8 TR unit + `hw_tank` 500 L cylinder on concrete `equipment_pad__yard_pad` with neat insulated chilled-water and hot-water risers serving both retail and upper apartments.
   - West side wall includes 4x wall-hung legacy `split_outdoor__1p5tr` condenser units for direct visual comparison of facade de-cluttering.

---

## 3 Production Variants
1. `sunlit_highstreet_morning` (Variant 0):
   - 5200K morning sunlight, terracotta sidewalk pavers, contemporary boutique glass shopfronts, modern LED streetlamps.
2. `golden_hour_evening_shopping` (Variant 1):
   - Warm 2800K golden-hour sun + glowing illuminated brand-slot fascia signage, basalt pavers, urban smart poles.
3. `monsoon_overcast_noon` (Variant 2):
   - Wet-look low-roughness asphalt and granite curbs, shutter/awning retail frontage mix, cast-iron ornamental streetlamps.

---

## 5 Named Production Cameras
- `Cam_Hero_HighStreet`: 32mm wide perspective along the 25m retail street frontage, parked hatchbacks, and apartment building above.
- `Cam_Shopfront_Fascia`: 40mm pedestrian eye-level framing of the boutique shopfront, illuminated brand-slot fascia, and street furniture.
- `Cam_Service_Alley_AVITOR`: 38mm side service alley view highlighting the single clean AVITOR 8 TR unit and insulated vertical risers.
- `Cam_Street_Level_Car`: 45mm low street-level framing past the parked hatchback and bollards toward the retail entrance.
- `Cam_Aerial_Overview`: 50mm elevated urban overview of the mixed-use block, streetscape, and MEP service alley.
