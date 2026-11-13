# Asset Specification: `set_hotel_room` (Hotel Room + Rain-Shower Bathroom)

- **Asset ID:** `set_hotel_room` (#98)
- **Category:** Tier 5 Production Accelerators — B1 Hospitality Ready Sets
- **Floor Area:** ~35.9 m² / 386 sq ft (7.8 m × 4.6 m suite footprint, 3.0 m ceiling height)
- **Output Files:**
  - `set_hotel_room.blend` (546.4 KB, compressed, limit < 25 MB)
  - `set_hotel_room.glb` (858.9 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 103.47 s total Cycles AgX render on Apple M-series CPU (~34.5 s/view)
- **Triangle Density:** ~4,782 tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Kit Linking
- **Sleeping & Lounge Zone (5.4 m × 4.6 m):** `hotel_bed` (`STD_hotel_bed__luxury_hospitality`), `controller_panel`, `window_unit` (`STD_window_unit__fixed_picture`), walnut headboard panelling, credenza & flatscreen.
- **Rain-Shower Bathroom (2.4 m × 3.0 m):** `rain_shower_enclosure` (`STD_rain_shower_enclosure__luxury_frameless_gold`), `bath_vanity` (`STD_bath_vanity__monolithic_terrazzo_single`), `door_set` (`STD_door_set__frameless_glass`).
- **Entry Vestibule & MEP:** `door_set` (`STD_door_set__flush_wood_veneer`), concealed `fcu_ducted` (`STD_fcu_ducted__slim`) feeding a 2.6 m linear slot diffuser, blue/cyan CHW supply/return (`Ø32 mm`) and crimson `60 °C` DHW header (`Ø28 mm`) supplying the rain shower and vanity without any wall geyser.

## 3 Production Variants
1. `boutique_travertine_day`: Warm oak parquet, travertine bath, `luxury_hospitality` bed, 5200K daylight.
2. `urban_walnut_evening`: Smoked walnut, charcoal terrazzo, `urban_industrial` bed, 2700K warm evening lighting.
3. `xray_mep_cutaway`: Translucent vestibule soffit & plumbing wall revealing `fcu_ducted`, CHW coils, and `60 °C` DHW risers.

## 5 Named Production Cameras
- `Cam_Hero_Hotel_Suite` (28mm wide perspective across bed & glazed bathroom)
- `Cam_Bed_Credenza` (36mm symmetrical bed & headboard framing)
- `Cam_Rain_Shower_Bath` (28mm view into rain shower & vanity)
- `Cam_Vestibule_FCU_Plenum` (32mm upward view of concealed FCU)
- `Cam_XRay_MEP_Riser` (30mm cutaway of `60 °C` DHW & CHW risers)
