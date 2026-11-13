# Asset Specification: `set_hospital_ward` (Clinical Inpatient Hospital Ward Set)

- **Asset ID:** `set_hospital_ward` (#107)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Healthcare & Clinical Ward)
- **Floor Area:** ~1,720 sq ft / 160.0 m² (16.0 m x 10.0 m clinical floor plate, 3.6 m slab-to-soffit height, 2.90 m sealed cleanroom ceiling)
- **Output Files:**
  - `set_hospital_ward.blend` (1802.5 KB, compressed, limit < 25 MB)
  - `set_hospital_ward.glb` (5194.8 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 195.00 s total Cycles AgX render on Apple M-series CPU (~65.0 s/view)
- **Triangle Density:** ~118,464 tris (instanced via Blender Collection Instances)

---

## Clinical Layout & Healthcare Ergonomics
1. **4-Bed Inpatient / Step-Down ICU Ward (North-East Zone, ~70 m²):**
   - 4x multi-section electric hospital beds (`hospital_bed__electric_icu_multisection`) aligned against an integrated medical gas and power headwall trunking system (oxygen, medical air, vacuum, emergency power).
   - 3x ceiling-suspended antimicrobial privacy curtain partitions (`ward_curtain__ceiling_track_antimicrobial`) separating individual patient bays with 2.6 m clinical clearance per bed.
2. **Central Nurses' Station & Observation Corridor (South-East Zone, ~42 m²):**
   - Half-glazed observation partition allowing continuous direct line-of-sight from the central curved nurses' station (`nurse_station__curved_modular_reception`) to all 4 patient beds.
   - Daylight ribbon windows along the South corridor wall.
3. **Surgical Scrub & Patient Washroom Zone (SW Core, ~24 m²):**
   - Sensor-operated Corian clinical scrub trough (`washroom_row__sensor_faucet_corian_trough`) at the ward entry + accessible phenolic washroom stalls (`washroom_row__commercial_3cubicle_phenolic`).
4. **Duplex MEP & Hygienic Cleanroom Plant Room (NW Core, ~24 m²):**
   - Houses duplex AVITOR 5 TR units (2x `avitor__5tr_closed` for N+1 critical healthcare redundancy), a 500 L anti-Legionella hot-water storage cylinder (`hw_tank__L500`), and an indoor hygienic cleanroom AHU (`ahu__indoor_hygienic_cleanroom_ahu`).

---

## AVITOR Healthcare HVAC & Sanitary Hot-Water Advantage
- **Zero Toxic/Flammable Refrigerant in Patient Rooms:** Conventional VRF systems pipe high-pressure R410A or mildly flammable A2L R32 refrigerant directly into patient rooms where immobile patients cannot self-evacuate during a leak (strictly restricted under ASHRAE 15 / EN 378). AVITOR circulates **100% pure chilled water** (blue/cyan Ø50 mm loop) to the hygienic AHU cooling coil, 2x high-static ducted FCUs (`fcu_ducted__high_static`), and 4x 4-way ceiling cassettes (`cassette_4way`).
- **Continuous 60 °C Anti-Legionella Sanitary Hot Water:** Heat rejected from ward dehumidification and cooling is recovered into the 500 L storage tank (`hw_tank__L500`), maintaining a pasteurized ≥60 °C sanitary hot-water ring main (red Ø32 mm) feeding clinical scrub sinks and patient showers.

---

## 3 Production Variants
1. `clinical_biophilic_day` (Variant 0):
   - Pale sage antibacterial homogeneous vinyl flooring, teal headwall band, curved nurses' station, 5000K natural daylight.
2. `acute_icu_night_watch` (Variant 1):
   - Slate grey medical vinyl, deep blue headwall, U-shaped cubicle curtains, linear nurses' counter, dimmed night-watch illumination.
3. `pediatric_warm_recovery` (Variant 2):
   - Warm beige vinyl flooring, soft mint headwall band, general ward beds, mobile folding privacy screens, bright noon sunlight.

---

## 5 Named Production Cameras
- `Cam_Hero_Ward_Bays`: 32mm wide view across the 4 inpatient bed bays and antimicrobial privacy curtains.
- `Cam_Nurse_Station_Corridor`: 35mm perspective along the clinical corridor past the central nurses' station toward the ward observation glass.
- `Cam_Patient_Bay_Detail`: 45mm close framing of a single ICU bed bay, medical gas headwall, and overhead 4-way cassette.
- `Cam_Plant_Duplex_MEP`: 38mm technical view of the duplex AVITOR 5 TR units, hygienic cleanroom AHU, and 500L 60 °C sanitary hot water tank.
- `Cam_Cutaway_Xray`: 55mm elevated cutaway perspective showing the HEPA/FCU ceiling grid, chilled-water loop, and 60 °C sanitary hot water ring.
