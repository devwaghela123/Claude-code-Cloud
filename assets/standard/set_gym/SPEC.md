# Asset Specification: `set_gym` (Boutique Fitness & Health Club Set)

- **Asset ID:** `set_gym` (#97)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Film 02 Wellness & Hospitality)
- **Floor Area:** ~1,938 sq ft / 180 m² (15.0 m x 12.0 m clear interior, 3.6 m slab-to-soffit height)
- **Output Files:**
  - `set_gym.blend` (2119.3 KB, compressed, limit < 25 MB)
  - `set_gym.glb` (6019.1 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** 132.66 s total Cycles AgX render on Apple M-series CPU (~44.2 s/view)
- **Geometry Density:** ~103,885 polygons/tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural Floor Plan & Functional Zoning
Engineered to luxury athletic club benchmarks (Equinox / Third Space spatial standards):
1. **Check-In Reception & Fuel Bar (SW, ~22 m²):**
   - 1x `reception_desk` concrete check-in counter + 2x `retail_shelf` supplement and towel shelving units.
2. **Cardio Curtain-Wall Row (South, ~45 m²):**
   - 5x `treadmill` (`STD_treadmill__luxury_club`) commercial running machines arrayed along the 12.0 m south glazed curtain wall.
   - Central 10.3 m synthetic sprint and sled turf lane.
3. **Strength & Olympic Free-Weight Zone (SE & East, ~55 m²):**
   - 3x `gym_rack` (`STD_gym_rack__power_half_rack`) Olympic power half-racks with competition bumper plates along a full-height mirror wall.
   - 2x `gym_rack` (`STD_gym_rack__dumbbell_tier`) 3-tier hex dumbbell saddle racks + 1x `STD_gym_rack__modular_storage` kettlebell & medicine ball rig.
4. **Locker Changing Room (North-Central, ~24 m²):**
   - Screened behind a 3.0 m high vertical birch acoustic slat partition.
   - 3x `locker_bench` (`STD_locker_bench__luxury_spa_wood`) 4-column cedar locker banks with integrated teak dressing benches.
5. **Multi-Stall Hot Shower Block & Grooming Zone (NE, ~20 m²):**
   - 4x glass-partitioned hot shower stalls equipped with `shower_set` (`STD_shower_set__modern_matte_black`) thermostatic rain columns.
   - 2x `vanity_basin` (`STD_vanity_basin__dual_wash_terrazzo`) twin grooming vanities.
6. **High-Capacity MEP Plant Room (NW, ~14 m²):**
   - 1x `avitor` (`STD_avitor__8tr_closed`) 8 TR commercial heat pump unit + 1x `hw_tank` (`hw_tank__L500`) 500 L commercial hot-water storage cylinder on vibration-isolated concrete pads.

---

## Simultaneous Space Cooling & Free Shower Hot Water Integration
- **High-Sensible Gym Space Cooling (7 °C Chilled Water Loop, Blue Ø44 mm):**
  - High metabolic heat loads on the cardio and strength floor are handled by 4x `cassette_4way` ceiling units and 2x `fcu_ducted` (`STD_fcu_ducted__high_static`) concealed ducted fan-coil units serving the locker and changing block.
- **Free 60 °C Shower Hot Water Recovery (Red Ø36 mm):**
  - Instead of rejecting gym cooling heat outdoors while burning gas or electric resistance for peak post-workout showers, the AVITOR 8 TR unit transfers rejected heat directly into the 500 L storage tank, feeding all 4 shower stalls and twin grooming vanities via an overhead insulated red header.

---

## 3 Production Variants
1. `athletic_performance_day` (Variant 0):
   - Charcoal EPDM impact rubber floor, green sprint turf, birch acoustic slats, `luxury_club` treadmills, 5400K daylight.
2. `boutique_club_evening` (Variant 1):
   - Vulcan black flooring, bronze tinted mirrors, `performance_curve` slat-belt treadmills, industrial steel lockers, dramatic evening 2700K illumination.
3. `nordic_wellness_noon` (Variant 2):
   - Nordic oak athletic floor, sage turf, limestone wet zone, communal locker islands, bright 5600K noon daylight.

---

## 5 Named Production Cameras
- `Cam_Hero_Gym_Floor`: 30mm wide entrance view across cardio treadmill row, sprint turf, and strength racks.
- `Cam_Strength_Racks`: 38mm dynamic framing of the Olympic half-racks and free-weight dumbbell island.
- `Cam_Locker_Showers`: 35mm perspective through the locker changing aisle into the 4-stall hot shower block.
- `Cam_Plant_MEP`: 36mm technical view of the AVITOR 8 TR unit, 500L tank, and simultaneous 7 °C / 60 °C headers.
- `Cam_Cutaway_Xray`: 52mm elevated cutaway overview of the entire 180 m² health club and overhead MEP distribution.
