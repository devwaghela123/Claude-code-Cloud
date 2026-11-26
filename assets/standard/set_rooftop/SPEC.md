# Asset Specification: `set_rooftop` (Commercial / Residential Rooftop Plant Deck Set)

- **Asset ID:** `#111` (`set_rooftop`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Deck Area:** ~200 m² (16.0 m x 12.5 m structural slab with perimeter parapet wall and stairhead penthouse)
- **Output Files:**
  - `set_rooftop.blend` (2317.7 KB, compressed, limit < 25 MB)
  - `set_rooftop.glb` (8559.6 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp AgX contact sheet)
  - `SPEC.md`
- **Render Performance:** 88.73 s total Cycles AgX render on Apple M-series CPU (~29.6 s/view)
- **Triangle Density:** ~299,582 tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural & MEP Plant Deck Zoning
Designed to authentic Indian commercial/residential terrace MEP standards:
1. **Perimeter Parapet Envelope (`roof_parapet`):**
   - 28x modular 2.0 m `roof_parapet` segments enclosing the 16.0 m x 12.5 m deck with sloped concrete coping, drip grooves, waterproofing upstands, and rainwater scupper drains.
2. **Banked AVITOR Heat Pump Array (`avitor`, `equipment_pad`):**
   - 4x banked `avitor` outdoor heat pump units (3x 5 TR closed + 1x 8 TR closed/service unit) mounted on raised `equipment_pad` vibration-isolated concrete plinths along the South-West plant aisle.
3. **Hot-Water Thermal Storage Bank (`hw_tank`, `equipment_pad`):**
   - 3x insulated `hw_tank` (500 L / 300 L) pressurized hot-water storage cylinders mounted on galvanized steel dunnage / concrete pads along the central spine.
4. **Elevated Overhead Water Storage Gantry (`overhead_tank`, `ladder_railing`):**
   - Reinforced concrete elevated tank gantry slab (Z = 1.25 m) in the North-West quadrant supporting 2x 2000 L + 1x 1000 L unbranded roto-moulded `overhead_tank` units with gravity cold-water make-up headers.
   - Guarded by `ladder_railing` perimeter tubular handrailing and `plant_deck_combo` step-over access platform.
5. **Penthouse Stairhead, Riser Shaft & Cable Trays (`riser_shaft`, `service_door`, `cable_tray`):**
   - North-East stairhead bulkhead fitted with acoustic/weatherproof `service_door` and full-height `caged_ladder` to the upper machine roof.
   - 2x vertical `riser_shaft` assemblies penetrating the roof slab with insulated chilled-water and domestic hot-water headers.
   - 7x galvanized `cable_tray` sections supported on steel stanchions routing power & Modbus telemetry from the penthouse to the AVITOR bank.

---

## 3 Production Variants
1. `commercial_membrane_day`:
   - Torch-applied SBS modified bitumen membrane deck, concrete parapet with metal coping, galvanized steel dunnage, 5500K crisp midday sunlight.
2. `residential_mosaic_golden_hour`:
   - Traditional Indian heat-reflective white glazed China-mosaic terrace finish, brick coping parapet, concrete plinths, warm 3800K golden-hour sunlight.
3. `industrial_epoxy_twilight`:
   - High-albedo elastomeric grey-blue epoxy plant deck with yellow safety walkways, railed commercial parapet, heavy-duty cable ladders, twilight sky + stanchion LED floodlights.

---

## 5 Named Production Cameras
- `Cam_Hero_Plant_Array`: 35mm hero perspective across the banked AVITOR heat pumps and insulated hot-water storage tanks.
- `Cam_Overhead_Tanks_Riser`: 38mm framing of the elevated overhead water storage tank gantry, caged cat-ladder, and riser shaft entry.
- `Cam_MEP_Manifold_Aisle`: 48mm down-aisle engineering view of the insulated pipe headers, branches, and galvanized cable tray spine.
- `Cam_Parapet_Access`: 38mm architectural view of the perimeter parapet scuppers, safety railings, and penthouse service door.
- `Cam_Aerial_Masterplan`: 45mm elevated bird's-eye overview of the complete 200 m² rooftop plant deck layout.

---

## Invariants & Compliance
- Local Apple M-series CPU render ($0 compute spend).
- Strictly NO human figures.
- All standard components linked via Blender Collection Instances.
- File sizes strictly within limits (.blend < 25 MB, .glb < 20 MB).
