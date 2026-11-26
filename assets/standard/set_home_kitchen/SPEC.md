# Asset Specification: `set_home_kitchen` (Modular Indian Kitchen + Utility Service Balcony)

- **Asset ID:** `set_home_kitchen` (#104)
- **Category:** Tier 5 Production Accelerators — B1 Residential Ready Sets (Film 01)
- **Floor Area:** ~28 m² / 300 sq ft (4.6 m x 4.4 m modular kitchen + 1.8 m x 4.4 m utility service balcony, 3.1 m slab-to-soffit height)
- **Output Files:**
  - `set_home_kitchen.blend` (1545.5 KB, compressed, limit < 25 MB)
  - `set_home_kitchen.glb` (4522.1 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 203.92 s total Cycles AgX render on Apple M-series CPU (~68.0 s/view)
- **Triangle Density:** ~60,220 tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Functional Zoning
Demonstrates a core residential breakthrough of the AVITOR platform: **air-conditioning the Indian kitchen** via a 1-way ceiling cassette while recovering rejected heat on the utility balcony to deliver `60 °C` grease-cutting hot water to the kitchen sink and entire apartment:
1. **Main Modular Kitchen & Breakfast Island (West/Center, ~20.2 m²):**
   - `kitchen_counter` (`STD_kitchen_counter__indian_l_modular_counter`) along the North and West walls with full-height Calacatta quartz backsplash, overhead walnut wall cabinets, and under-cabinet LED task lighting.
   - `kitchen_counter` (`STD_kitchen_counter__island_breakfast_counter`) in the center under a brushed-brass linear suspension pendant.
   - Full-height **Tall Appliance & Pantry Bank** along the South wall comprising a pull-out larder unit, built-in oven & microwave tower, flush stainless French-door refrigerator enclosure, and utility pantry.
2. **Utility Service Balcony (East Wing, ~7.9 m²):**
   - Separated from the kitchen by a `window_unit` (`STD_window_unit__sliding_2track`) glass service door for acoustic isolation and effortless visual inspection.
   - Ventilated exterior parapet with architectural weather louvers (`Utility_Louver_*`).
   - Houses the single outdoor `avitor` 5 TR unit (`STD_avitor__5tr_closed` / `5tr_open`) and the `hw_tank` 300L pressurized hot-water storage cylinder (`STD_hw_tank__L300`) on raised granite equipment pads.

---

## MEP & HVAC System Integration
- **Active Kitchen Cooling (1-Way Cassette):**
  - 1x `cassette_1way` (`STD_cassette_1way`) flush-mounted in the kitchen false ceiling (`Z = 2.72 m`), directing a cool laminar air curtain across the cooking and prep zone without disturbing hob flames.
  - Connected directly to the insulated blue/cyan chilled-water supply and return headers (`Ø32 mm`) from the AVITOR 5 TR unit.
- **60 °C Heat-Recovery Hot Water to Kitchen Sink & House Loop:**
  - Insulated crimson charging loop (`MEP_HR_Charge_Avitor_To_Tank`) transfers recovered heat from the AVITOR 5 TR unit into the `300L` storage tank.
  - Insulated crimson `60 °C` supply line (`MEP_HW_60C_Tank_To_KitchenSink`, `Ø25 mm`) runs through the ceiling plenum, dropping directly to the kitchen sink mixer tap for instant grease removal while continuing westward (`MEP_HW_60C_House_Trunk`) to feed all residential bathrooms.

---

## 3 Production Variants
1. `contemporary_quartz_sage_day`:
   - Porcelain terrazzo floor, Calacatta quartz backsplash, matte sage tall pantry & natural walnut overhead cabinets, bright 5400K morning sunlight through utility louvers.
2. `luxury_smoked_oak_evening`:
   - Smoked slate floor, Nero Marquina dark marble backsplash, charcoal & smoked oak cabinetry, warm 2700K evening island pendant and under-cabinet glow.
3. `engineering_xray_utility_loop`:
   - Translucent x-ray ceiling plenum & backsplash paired with open-chassis `STD_avitor__5tr_open` to showcase the internal compressor, heat-recovery hydro-loop, 300L tank, and sink/cassette pipe routing.

---

## 5 Named Production Cameras
- `Cam_Hero_Kitchen_Island`: 32mm wide angle across breakfast island & L-shaped modular counter toward utility balcony.
- `Cam_Utility_Balcony_Plant`: 36mm technical view of AVITOR 5 TR unit + 300L hot-water tank on utility balcony.
- `Cam_Cooking_Sink_Cassette`: 40mm eye-level framing of L-counter, sink mixer, overhead cabinets & 1-way ceiling cassette.
- `Cam_Tall_Pantry_Appliances`: 42mm perspective of tall built-in oven/pantry bank & island counter.
- `Cam_Cutaway_MEP_HeatRecovery`: 38mm elevated cutaway showing AVITOR + 300L tank feeding 60 °C hot water to sink & chilled water to 1-way cassette.
