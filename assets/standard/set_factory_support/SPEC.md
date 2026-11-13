# Asset Specification: `set_factory_support` (Industrial Worker Welfare, Canteen & Washdown Facility)

- **Asset ID:** `#109` (`set_factory_support`)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Factory & Industrial Segment)
- **Floor Area:** ~150 m² (15.0 m x 10.0 m clear interior, 3.6 m slab-to-soffit height)
- **Output Files:**
  - `set_factory_support.blend` (1.73 MB, compressed, limit < 25 MB)
  - `set_factory_support.glb` (4.79 MB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio Cycles 48spp contact sheet)
  - `SPEC.md`
- **Render Performance:** 115.43 s total Cycles AgX 48spp render on Apple M-series CPU (~38.5 s/view)
- **Polygon Count:** ~84,777 faces (instanced via Blender Collection Instances)

---

## Architectural Zoning & Equipment Schedule
1. **High-Pressure Washdown Bay (SW Quadrant, ~28 m²):**
   - 2x `wash_bay` (`STD_wash_bay__retractable_hose_reel_wall`) high-pressure hot-water washdown hose reel assemblies.
   - 2x `wash_bay` (`STD_wash_bay__stainless_trench_grating_bay`) floor-recessed stainless trench drainage grates.
   - Splash-proof phenolic partition wall separating washdown operations from the clean locker room.
2. **Worker Change & Phenolic Shower Block (NW Quadrant, ~47 m²):**
   - 2x `worker_showers` (`STD_worker_showers__quad_cubicle_phenolic_row`) providing 8 shift-change shower cubicles.
   - 3x `locker_bench` (`STD_locker_bench__modern_industrial`) double-sided worker locker and bench rows.
3. **Staff Canteen & Commercial Prep Line (SE & Center-East, ~55 m²):**
   - 2x `canteen_fridge` (`STD_canteen_fridge__double_glass_door_reach_in`) commercial reach-in beverage and meal coolers.
   - 1x `sink_station` (`STD_sink_station__triple_pot_wash`) stainless triple-bowl pot-wash sink station.
   - 4x `dining_set` 4-seat canteen tables with daylight glazing along the East facade.
4. **AVITOR 5 TR + 500L Hot-Water Recovery Plant (NE Utility Room, ~20 m²):**
   - 1x `avitor` (`STD_avitor__5tr_closed`) 5 TR heat pump unit on a concrete equipment pad.
   - 1x `hw_tank` (`STD_hw_tank__L500`) 500 L insulated hot-water recovery tank supplying continuous 60 °C hot water to the 8 worker showers, triple pot-wash sink, and high-pressure washdown hose reels.
   - 3x `cassette_4way` ceiling cassettes delivering recovered chilled water air-conditioning across the canteen and locker room.

---

## 3 Production Variants
1. `0: hygienic_welfare_day` — Non-slip aqua-grey epoxy wet floor, warm grey canteen tile, teal phenolic cubicles, 5000K shift-change daylight.
2. `1: heavy_industrial_washdown` — Dark basalt anti-slip floor, charcoal phenolic partitions, communal stainless shower columns, supermarket cooler.
3. `2: modern_biotech_campus` — Terrazzo resin flooring, individual privacy shower pods, birch spa lockers, 4500K architectural lighting.

---

## 5 Named Production Cameras
- `Cam_Hero_Welfare_Overview`: 28mm wide perspective across the staff canteen, locker room, and washdown bay.
- `Cam_Shower_Locker_Block`: 35mm view of the quad phenolic shower rows and industrial locker benches.
- `Cam_Washdown_Bay`: 36mm framing of the high-pressure retractable hose reel wall and stainless trench grating.
- `Cam_Canteen_AVITOR_Loop`: 34mm technical view of the AVITOR 5 TR + 500L hot water recovery loop and canteen prep line.
- `Cam_Cutaway_Xray`: 45mm elevated cutaway perspective showing the continuous hot-water header and chilled-water cassette loop.
