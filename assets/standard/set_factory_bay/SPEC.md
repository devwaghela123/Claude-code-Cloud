# Asset Specification: `set_factory_bay` (Industrial Manufacturing & Process Bay)

- **Asset ID:** `#108` (`set_factory_bay`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Factory & Industrial Segment)
- **Floor Area:** ~360 m² (24.0 m span x 15.0 m width x 7.0 m eave height)
- **Output Files:**
  - `set_factory_bay.blend` (2.01 MB, compressed, limit < 25 MB)
  - `set_factory_bay.glb` (6.11 MB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** 167.44 s total Cycles AgX 48spp render on Apple M-series CPU (~55.8 s/view)
- **Polygon Count:** ~226,744 faces (instanced via Blender Collection Instances)

---

## Architectural Layout & Industrial Process Zoning
1. **Structural PEB Portal Envelope (~360 m²):**
   - 4x `shed_bay` tapered steel portal frames spanning 24.0 m x 15.0 m with 7.0 m clear height, roof purlins, northlight clerestory glazing, hygienic floor screed, and OSHA yellow forklift aisle markings.
   - 1x `service_door` double acoustic fire-rated service door on the West logistics entry.
2. **Wet Process & Automated CIP Zone (NW Quadrant, ~110 m²):**
   - 4x `process_vessel` stainless steel jacketed mixing and holding vessels mounted on reinforced concrete equipment pads.
   - 1x `cip_skid` automated 3-tank Clean-In-Place recovery skid coupled via sanitary SS316 overhead pipework (`Process_Pipe_SS316_Transfer`).
3. **Banked AVITOR 8 TR Thermal Plant & Hygienic AHU (NE Quadrant, ~85 m²):**
   - 3x `avitor` (`STD_avitor__8tr_closed`) banked 8 TR heat pump units (24 TR total capacity).
   - 3x `hw_tank` (`STD_hw_tank__L500`) 500 L insulated thermal storage tanks (1,500 L buffer) supplying continuous 60 °C CIP pre-heat hot water while simultaneously delivering 7 °C chilled water to the hygienic AHU and process vessel cooling jackets.
   - 1x `ahu` (`STD_ahu__indoor_hygienic_cleanroom_ahu`) feeding overhead galvanized supply ductwork across the process and packaging bays.
   - 2x `industrial_panel` Form-4B floor-standing MCC switchboards with overhead `cable_tray` distribution ladders.
4. **Conveyor Packaging & Warehouse Racking Line (South Half, ~165 m²):**
   - 3x `conveyor` motorized belt conveyor modules forming a 12.6 m continuous packaging line.
   - 3x `packing_bench` dual-operator fulfillment and QA stations.
   - 4x `pallet_rack` heavy-duty selective pallet rack bays with an active `forklift` (`STD_forklift__standard_warehouse_3t`) in the loading aisle.

---

## 3 Production Variants
1. `0: food_beverage_hygienic_day` — Polyurethane hygienic screed floor, white insulated food-grade panels, 5000K daylight + high-bay LEDs.
2. `1: heavy_assembly_shift` — Epoxy concrete floor, anthracite heavy lattice trusses, horizontal holding vessels, 4000K shift illumination.
3. `2: cleanroom_pharma_production` — Seamless antimicrobial pharma resin floor, GMP cleanroom panels, conical fermentation vessels, central pharma CIP skid.

---

## 5 Named Production Cameras
- `Cam_Hero_Process_Bay`: 30mm wide establishing view across the 360 m² process bay, vessels, forklift aisle, and conveyor line.
- `Cam_Process_CIP_Zone`: 40mm medium framing of the 4 stainless jacketed process vessels and automated CIP skid.
- `Cam_Logistics_Conveyor`: 38mm view down the motorized conveyor line, packing benches, and selective pallet racking.
- `Cam_AVITOR_Thermal_Plant`: 36mm technical framing of the banked AVITOR 8 TR heat pumps, 500L thermal buffer tanks, and hygienic AHU.
- `Cam_Cutaway_Xray`: 45mm elevated cutaway perspective showcasing the overhead pipe bridge and simultaneous hot/chilled water loops.
