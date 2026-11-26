# Asset Specification: `set_plant_room` (Commercial Basement / Ground-Floor MEP Central Plant Room)

- **Asset ID:** `#110` (`set_plant_room`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (MEP Central Plant Segment)
- **Floor Area:** ~120 m² (15.0 m length x 8.0 m width x 4.2 m clear structural height)
- **Output Files:**
  - `set_plant_room.blend` (1.86 MB, compressed, limit < 25 MB)
  - `set_plant_room.glb` (9.07 MB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** 61.42 s total Cycles AgX 48spp render on Apple M-series CPU (~20.5 s/view)
- **Polygon Count:** ~288,940 faces (instanced via Blender Collection Instances)

---

## MEP Central Plant Architecture & Equipment Schedule
1. **Multi-Unit AVITOR Heat-Pump Array (North Plinth, 34 TR Total):**
   - 3x `avitor` (`STD_avitor__8tr_closed`) 8 TR commercial heat pump units.
   - 2x `avitor` (`STD_avitor__5tr_closed`) 5 TR lead/lag modulation units.
   - Mounted on a 150 mm reinforced concrete inertia plinth with yellow OSHA maintenance aisle borders.
2. **Insulated Thermal Storage Buffer Array (SW Plinth, 2,000 L Total):**
   - 4x `hw_tank` (`STD_hw_tank__L500`) 500 L insulated hot-water buffer vessels connected in parallel reverse-return to the primary 60 °C recovery header.
3. **Pool Titanium Heat-Exchanger Skid (SC Plinth):**
   - 1x `pool_module` (`STD_pool_module__commercial_hotel_indoor`) titanium plate/shell heat-exchanger skid transferring surplus AVITOR thermal energy into the resort/hotel pool loop.
4. **Main Electrical Switchboard, Smart Metering & Cable Ladders (East Zone):**
   - 2x `industrial_panel` (`STD_industrial_panel__form_4b_floor_mcc`) floor-standing Form-4B MCC switchboards.
   - 2x `db_meter` (`STD_db_meter__ht_industrial`) wall-mounted smart HT sub-metering panels.
   - 9x `cable_tray` (`STD_cable_tray__cable_ladder`) heavy overhead galvanized cable ladder sections feeding the AVITOR array and pool module.
   - 2x `service_door` (`STD_service_door__double_acoustic`) fire-rated double acoustic plant room doors.
5. **Color-Coded Insulated Headers & Flanged Isolation Valves:**
   - Primary Hot Water Supply (Crimson Red Ø90 mm) & Return (Orange Ø90 mm) headers at Z = 2.75 m – 2.95 m.
   - Primary Chilled Water Supply (Royal Blue Ø100 mm) & Return (Teal Ø100 mm) headers.
   - Dedicated Pool Titanium Heat-Exchanger loop (Gold/Bronze Ø65 mm).
   - 19x flanged cast-iron isolation valves with color-indexed handwheels on every branch and main header.

---

## 3 Production Variants
1. `0: iso_standard_plant_room` — Epoxy light-grey plant floor, BS 1710 / ISO color-coded insulated headers, 4500K technical vapor-tight lighting.
2. `1: hospital_redundant_n_plus_1` — Safety green/yellow plant floor, SCADA PLC automation racks, resort lap pool skid, 5000K high-CRI inspection lighting.
3. `2: resort_basement_thermal_hub` — Sealed dark concrete floor, spa hydrotherapy pool heat-exchanger module, wire-basket cable trays, 3500K basement service lighting.

---

## 5 Named Production Cameras
- `Cam_Hero_Central_Plant`: 28mm wide perspective down the central maintenance walkway between the 5-unit AVITOR array and 4x 500L buffer tanks.
- `Cam_AVITOR_Array_Manifold`: 35mm technical framing of the multi-unit AVITOR array and overhead color-coded headers with isolation valves.
- `Cam_Buffer_Tanks_Pool_HX`: 35mm view of the 4x 500L insulated buffer tanks and titanium pool heat-exchanger module.
- `Cam_Switchboard_Metering`: 34mm view of the Form-4B electrical switchboards, smart HT metering, and overhead cable ladders.
- `Cam_Cutaway_Xray`: 45mm elevated cutaway perspective showing the complete 120 m² plant room hydraulic and electrical layout.
