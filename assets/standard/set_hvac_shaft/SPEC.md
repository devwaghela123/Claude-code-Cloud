# Asset Specification: `set_hvac_shaft` (Multi-Storey Apartment Louvred HVAC Utility Shaft Set)

- **Asset ID:** `#112` (`set_hvac_shaft`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Envelope:** Multi-storey vertical utility shaft stack (3.6 m wide x 1.8 m deep x 6.0 m two-storey vertical cut) + adjacent 5.6 m x 3.6 m apartment corridor and suspended false-ceiling plenum
- **Output Files:**
  - `set_hvac_shaft.blend` (1591.3 KB, compressed, limit < 25 MB)
  - `set_hvac_shaft.glb` (4523.7 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp AgX contact sheet)
  - `SPEC.md`
- **Render Performance:** 109.80 s total Cycles AgX render on Apple M-series CPU (~36.6 s/view)
- **Triangle Density:** ~124,584 tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural & MEP Utility Shaft Design
Designed specifically around AVITOR's home position inside a high-rise Indian residential utility shaft:
1. **Architectural Louvred Shaft Enclosure (`hvac_shaft`):**
   - Stacked multi-storey `hvac_shaft` modules providing high free-area outdoor air intake and condenser discharge across the exterior elevation while screening the equipment aesthetically.
2. **AVITOR 5 TR Home Position & 300L Hot-Water Tank (`avitor`, `hw_tank`):**
   - 1x `avitor` 5 TR unit (`STD_avitor__5tr_closed` / `5tr_open`) + 1x `hw_tank` 300 L pressurized thermal storage cylinder (`STD_hw_tank__L300`) per floor, mounted on 150 mm reinforced concrete structural upstand curbs.
3. **Vertical Chilled / Hot Water Risers (`riser_shaft` — Strictly NO Condenser Water):**
   - Continuous multi-storey `riser_shaft` assemblies running through the slab cut-out on the East side of the shaft.
   - Because AVITOR rejects condenser heat directly to ambient air through the exterior shaft louvres, there are **strictly NO condenser water lines**—only insulated chilled-water supply/return, domestic hot-water supply/recirculation, cold-water make-up, and UPVC condensate drain stacks.
4. **Fire-Rated Inspection Doors & Access Panels (`access_panel`, `service_door`):**
   - Fire-rated `service_door` providing technician access from the apartment utility corridor into the shaft.
   - 2x flush fire-rated `access_panel` hatches mounted in the shaft separation wall for valve and electrical inspection from the corridor without entering the shaft.
5. **Apartment False Ceiling & Fire-Stopped Branch Penetrations (`false_ceiling`):**
   - 2x `false_ceiling` modules (2.4 m x 2.4 m) suspended at Z = 2.65 m in the adjacent apartment corridor.
   - Insulated Chilled Water Supply/Return (Ø40 mm blue) and Domestic Hot Water Supply/Return (Ø32 mm red) branch pipes with brass isolation valves penetrate the shaft wall at Z = 2.88 m through red intumescent fire-stop collars directly into the apartment false ceiling plenum.

---

## 3 Production Variants
1. `aluminium_louvre_daylight`:
   - Anodized architectural aluminium louvre facade (`STD_hvac_shaft__aluminium_louvre`), gypsum suspended ceiling (`STD_false_ceiling__gypsum`), fire-rated access panels, 5500K exterior daylight streaming through the louvre blades.
2. `precast_concrete_golden_hour`:
   - Architectural precast concrete shaft screen (`STD_hvac_shaft__precast_concrete`), acoustic grid ceiling (`STD_false_ceiling__grid`), double acoustic service door, warm 3800K golden-hour sunlight.
3. `industrial_grating_night_service`:
   - Galvanized steel grating maintenance shaft (`STD_hvac_shaft__steel_grating`), open technical ceiling plenum (`STD_false_ceiling__open`), AVITOR open service panels (`STD_avitor__5tr_open`), illuminated by the internal LED bulkhead service light against a blue-hour exterior.

---

## 5 Named Production Cameras
- `Cam_Hero_Shaft_Cutaway`: 35mm hero cutaway view showing the AVITOR 5 TR unit and 300L hot-water tank in their home position inside the louvred utility shaft.
- `Cam_Riser_Header_Detail`: 45mm close engineering perspective of the vertical chilled/hot water risers, brass isolation valves, and fire-stopped wall penetrations.
- `Cam_Corridor_Access_Door`: 38mm view from the apartment corridor highlighting the fire-rated service door, flush inspection access panels, and suspended false ceiling.
- `Cam_Ceiling_Branch_Entry`: 45mm upward cutaway framing of the insulated CHW and HW branch lines crossing through the shaft wall into the apartment false ceiling plenum.
- `Cam_Exterior_Louvre_Elevation`: 42mm exterior architectural elevation looking through the weatherproof louvres toward the AVITOR unit.

---

## Invariants & Compliance
- Local Apple M-series CPU render ($0 compute spend).
- Strictly NO human figures.
- Strictly NO condenser water piping (air-cooled AVITOR heat pump architecture).
- All standard components linked via Blender Collection Instances.
- File sizes strictly within limits (.blend < 25 MB, .glb < 20 MB).
