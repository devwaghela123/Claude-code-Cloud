# Asset Specification: `set_home_bedroom` (Master Bedroom + Walk-In Wardrobe + Ensuite Bathroom)

- **Asset ID:** `set_home_bedroom` (#103)
- **Category:** Tier 5 Production Accelerators — B1 Residential Ready Sets (Film 01)
- **Floor Area:** ~42 m² / 450 sq ft (7.5 m x 5.6 m total suite footprint, 3.1 m slab-to-soffit height)
- **Output Files:**
  - `set_home_bedroom.blend` (355.0 KB, compressed, limit < 25 MB)
  - `set_home_bedroom.glb` (752.9 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 240.16 s total Cycles AgX render on Apple M-series CPU (~80.1 s/view)
- **Triangle Density:** ~3,312 tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Functional Zoning
Demonstrates simultaneous whisper-quiet bedroom air conditioning and instant `60 °C` hotel-grade domestic hot water in the master ensuite:
1. **Master Sleeping Quarters (West Wing, ~27 m²):**
   - `bed_set` (`STD_bed_set__luxury_fluted_headboard`) backed by full-height American walnut panelling with brushed-brass vertical inlays and warm perimeter cove lighting.
   - Southern daylight through `window_unit` (`STD_window_unit__fixed_picture`).
   - Bedside `controller_panel` (`STD_controller_panel__white`) for independent night-time temperature setback.
2. **Walk-In Dressing Wardrobe (North-East Zone, ~7 m²):**
   - Separated by a smoked-bronze architectural glass screen with brushed-brass mullions.
   - L-shaped illuminated walnut cabinetry with LED shelf strips and glass doors.
3. **Luxury Glass-Enclosed Ensuite Bathroom (South-East Zone, ~8 m²):**
   - `bath_vanity` (`STD_bath_vanity__floating_double_basin`) mounted on the East plumbing wall.
   - `bathroom_set` (`STD_bathroom_set__luxury_walkin_wetroom`) featuring frameless glass rain-shower enclosure and wall-hung WC.

---

## MEP & HVAC System Integration
- **Concealed Ducted FCU & Linear Slot Diffuser:**
  - 1x `fcu_ducted` (`STD_fcu_ducted__slim`) concealed inside the entry/wardrobe ceiling bulkhead (`Z = 2.62 m`), exposed via an inspection cutaway for technical visualization.
  - Coupled via an insulated galvanized supply plenum duct to a 3.0 m continuous anodized-black **2-slot linear diffuser** (`Linear_Slot_Diffuser_Frame`) throwing draft-free laminar cooling across the bedroom.
  - Fed by blue/cyan insulated chilled-water supply and return pipes (`Ø28 mm`).
- **60 °C Central Domestic Hot-Water Loop:**
  - Crimson insulated hot-water supply header (`Ø25 mm`) routed through the ceiling plenum from the utility balcony's 300L AVITOR tank directly down the East plumbing wall to the thermostatic rain shower and double vanity mixers — eliminating bulky wall geysers in the master bathroom.

---

## 3 Production Variants
1. `luxury_walnut_linen_day`:
   - Oak chevron parquet, warm linen plaster walls, fluted headboard king bed, travertine ensuite, 5200K morning daylight.
2. `serene_boucle_warm_evening`:
   - Smoked walnut flooring, taupe microcement walls, minimalist platform bed, 2700K cozy evening practical lighting.
3. `architectural_xray_plenum`:
   - Translucent x-ray ceiling bulkhead and plumbing wall highlighting the slim ducted FCU, supply duct plenum, chilled-water coils, and crimson `60 °C` hot-water risers.

---

## 5 Named Production Cameras
- `Cam_Hero_Master_Suite`: 32mm wide angle across king bed toward walk-in wardrobe & glass-enclosed ensuite.
- `Cam_Bed_Headboard_Front`: 42mm symmetrical framing of king bed suite, linear slot diffuser bulkhead & bedside pendants.
- `Cam_WalkIn_Ensuite_View`: 38mm view through smoked-glass walk-in wardrobe into double-basin vanity & rain shower.
- `Cam_Ducted_FCU_Plenum`: 40mm upward cutaway perspective of concealed slim ducted FCU, linear slot plenum & chilled-water pipes.
- `Cam_Ensuite_HotWater_Loop`: 40mm cutaway perspective of ensuite shower & vanity fed by 60 °C AVITOR hot-water risers.
