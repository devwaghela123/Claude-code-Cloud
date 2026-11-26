# Asset Specification: `set_home_living` (Indian Premium 4BHK Open-Plan Living + Dining Hall)

- **Asset ID:** `set_home_living` (#102)
- **Category:** Tier 5 Production Accelerators — B1 Residential Ready Sets (Film 01)
- **Floor Area:** ~65 m² / 700 sq ft (10.0 m x 6.5 m clear interior + 1.5 m wide sit-out balcony, 3.2 m slab-to-soffit height)
- **Output Files:**
  - `set_home_living.blend` (575.3 KB, compressed, limit < 25 MB)
  - `set_home_living.glb` (1368.3 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 236.04 s total Cycles AgX render on Apple M-series CPU (~78.7 s/view)
- **Triangle Density:** ~20,596 tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Functional Zoning
Designed for Film 01's Residential Hero narrative showcasing how an Indian luxury 4BHK apartment achieves whisper-quiet central cooling with zero refrigerant inside the living space:
1. **Formal Living & Media Lounge (West Wing, ~36 m²):**
   - `sofa_set` (`STD_sofa_set__contemporary_l_sectional`) anchored on a handloom wool area rug.
   - Full-height fluted walnut acoustic feature wall with floating marble-top credenza and 77" OLED display.
   - Direct southern daylight through floor-to-ceiling `window_unit` (`STD_window_unit__sliding_2track`) opening onto a timber-decked balcony with frameless glass railing.
2. **8-Seater Dining Hall (East Wing, ~29 m²):**
   - `dining_set` (`STD_dining_set__calacatta_marble_oval`) positioned beneath a brushed-brass linear LED suspension chandelier.
   - Built-in walnut sideboard buffet with vertical brushed-brass wall inlays.
   - Portal pass-through to the modular kitchen (`set_home_kitchen`) where the AVITOR smart `controller_panel` is mounted at 1.45 m eye level.
3. **Cutaway False Ceiling Plenum (Z = 2.75 m to 3.20 m):**
   - Incorporates `false_ceiling` modules (`STD_false_ceiling__gypsum` / `STD_false_ceiling__open`) framed with a brass inspection cutaway trim along the North-Center ceiling bay.
   - Exposes the insulated blue/cyan chilled-water supply and return headers (`Ø32 mm`) and crimson `60 °C` domestic hot-water trunk line (`Ø25 mm`) feeding the apartment.

---

## MEP & HVAC System Integration
- **Zero Refrigerant in Living Space:**
  - 2x `cassette_4way` units (Living center & Dining center) + 2x `cassette_1way` perimeter curtain units (South balcony glazing & North dining wall).
  - Fed exclusively by insulated chilled-water supply (`M_Pipe_CHW_Supply_Blue`) and return (`M_Pipe_CHW_Return_Cyan`) loops from the outdoor AVITOR 5 TR unit on the utility balcony.
  - Gravity-sloped PVC condensate drain header (`Ø25 mm`) routed to the East service shaft.
- **Smart Zone Control:**
  - Wall-mounted `controller_panel` (`STD_controller_panel__white` / `black`) on the East corridor pier regulating water-loop zone valves and domestic hot-water temperature.

---

## 3 Production Variants
1. `contemporary_italian_marble_day`:
   - Polished Statuario 1200x1200 mm marble floor, warm chalk walls, fluted American walnut media wall, 5400K natural balcony sunlight.
2. `warm_indian_teak_evening`:
   - Brushed Burma teak floor, sandstone limewash walls, curved bouclé lounge, live-edge walnut dining table, 2700K warm evening cove & chandelier ambiance.
3. `minimalist_travertine_xray`:
   - Honed beige travertine floor, architectural concrete walls, translucent cutaway ceiling (`STD_false_ceiling__open`) highlighting the full chilled-water and hot-water MEP pipe network.

---

## 5 Named Production Cameras
- `Cam_Hero_Living_Dining`: 32mm wide panoramic view across L-sectional lounge toward dining hall & balcony.
- `Cam_Lounge_Perspective`: 42mm eye-level view of sectional sofa, media wall & 4-way ceiling cassette.
- `Cam_Dining_Balcony`: 45mm framing of 8-seater dining table, sliding glass balcony doors & 1-way cassette.
- `Cam_Thermostat_Control`: 55mm focus on wall-mounted AVITOR smart controller panel with living backdrop.
- `Cam_Cutaway_MEP_Ceiling`: 38mm elevated cutaway perspective revealing false ceiling plenum and zero-refrigerant chilled-water piping.
