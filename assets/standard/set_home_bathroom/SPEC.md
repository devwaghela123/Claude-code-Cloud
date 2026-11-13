# Asset Specification: `set_home_bathroom` (Indian Home Bathroom with Wall Geyser)

- **Asset ID:** `set_home_bathroom` (#105)
- **Category:** Tier 5 Production Accelerators — B1 Residential Ready Sets
- **Floor Area:** ~9.5 m² / 102 sq ft (3.4 m × 2.8 m bathroom footprint, 2.85 m ceiling height)
- **Output Files:**
  - `set_home_bathroom.blend` (475.8 KB, compressed, limit < 25 MB)
  - `set_home_bathroom.glb` (1884.5 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 91.17 s total Cycles AgX render on Apple M-series CPU (~30.4 s/view)
- **Triangle Density:** ~4,798 tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Kit Linking
Illustrates the legacy Indian residential hot-water setup ("old way: geyser on the wall"):
- **Wall-Mounted Geyser:** `geyser` (`STD_geyser__vertical_25L` / `__horizontal_25L`) mounted at `Z = 2.10 m` with chrome braided flex lines, 16A power spur, cold-water inlet riser (`Ø24 mm`), and crimson hot-water drop (`Ø24 mm`) feeding the shower mixer and vanity.
- **Fixtures & Envelope:** `rain_shower_enclosure`, `bath_vanity`, `bathroom_set`, `door_set` (`STD_door_set__flush_wood_veneer`), `window_unit` (`STD_window_unit__casement_transom`).

## 3 Production Variants
1. `modern_terrazzo_day`: Light terrazzo floor/walls, black-grid rain shower, vertical 25L geyser, 5200K ventilator daylight.
2. `warm_slate_evening`: Charcoal slate tiles, frameless gold shower, 3000K backlit mirror & downlights.
3. `xray_geyser_plumbing`: Translucent plumbing wall revealing concealed cold-water riser and single-point crimson hot-water drop from the wall geyser.

## 5 Named Production Cameras
- `Cam_Hero_Bathroom` (24mm wide perspective of vanity, shower & wall geyser)
- `Cam_Geyser_Wall_Detail` (34mm close-up of the wall-mounted 25L geyser & braided lines)
- `Cam_Shower_Zone` (28mm view into rain shower enclosure)
- `Cam_Vanity_Mirror` (32mm framing of vanity & backlit mirror)
- `Cam_XRay_Plumbing_Wall` (26mm cutaway of concealed cold/hot wall plumbing)
