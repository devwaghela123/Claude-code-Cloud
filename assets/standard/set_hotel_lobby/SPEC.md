# Asset Specification: `set_hotel_lobby` (Grand Hotel Arrival Lobby + Concierge + Lounge)

- **Asset ID:** `set_hotel_lobby` (#99)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets
- **Floor Area:** ~220 m² / 2,400 sq ft (16.0 m x 13.75 m footprint, 5.6 m double-height glazed arrival atrium with 3.4 m mezzanine bulkheads)
- **Output Files:**
  - `set_hotel_lobby.blend` (1730.0 KB, compressed, limit < 25 MB)
  - `set_hotel_lobby.glb` (5422.3 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 181.86 s total Cycles AgX render on Apple M-series CPU (~60.6 s/view)
- **Triangle Density:** ~152,693 tris (instanced via Blender Collection Instances from `assets/standard/`)

---

## Architectural Floor Plan & Functional Zoning
1. **Double-Height Glazed Arrival Atrium (South & Center, ~110 m²):**
   - 15.6 m wide x 5.4 m high structural glass curtain wall with champagne bronze mullions, transoms, and entrance porte-cochère canopy.
   - Four monumental fluted timber-clad structural columns framing the central circulation axis and twin ring chandeliers.
2. **Concierge & Check-In Reception Zone (North Center, ~40 m²):**
   - 2x `reception_desk` (`STD_reception_desk__calacatta_monolith`) positioned before a full-height fluted walnut & brass inlay feature wall.
3. **Plush Lounge Seating Clusters (West & Central Atrium, ~55 m²):**
   - 4x `sofa_set` (`STD_sofa_set__contemporary_l_sectional` & `STD_sofa_set__curved_boucle_lounge`) arranged on recessed woven wool area rugs.
4. **Feature Lobby Bar & Espresso Lounge (East Wing, ~35 m²):**
   - 1x `bar_counter` (`STD_bar_counter__luxury_speakeasy`) tucked beneath the 3.4 m architectural mezzanine soffit.
5. **Central AVITOR MEP Plant Room (NW Back-of-House, ~20 m²):**
   - 1x `avitor` (`STD_avitor__8tr_closed`) 8 TR central heat pump unit on vibration-isolated concrete pad.
   - 1x `hw_tank` (`STD_hw_tank__L500`) 500 L thermal storage tank supplying domestic hot water to the lobby bar and public washrooms.

---

## MEP & HVAC System Integration
- **Concealed High-Static Ducted FCUs & 4-Way Cassettes:**
  - 3x `fcu_ducted` (`STD_fcu_ducted__high_static`) mounted in the high-level mezzanine plenum (Z = 3.85 m) conditioning the double-height atrium volume via linear slot diffusers.
  - 4x `cassette_4way` (`STD_cassette_4way`) flush-mounted in the 3.40 m dropped ceiling over the concierge desk and lobby bar.
- **Hydronic Chilled & Hot Water Loops:**
  - Insulated Ø50 mm chilled water supply (blue) and return (red) headers linking the AVITOR 8 TR hydro-module to all 3 ducted FCUs and 4 ceiling cassettes.
  - Ø32 mm insulated domestic hot water loop routed from the 500 L storage tank across the north ceiling plenum to the East lobby bar sink and espresso station.
  - Gravity-sloped Ø32 mm PVC condensate drain header collecting all indoor coil pans to the NW mechanical floor drain.

---

## 3 Production Variants
1. `grand_marble_day` (Variant 0):
   - Honed Calacatta marble slab floor, fluted walnut columns, champagne bronze curtain wall, 5200K morning sunlight.
2. `metropolitan_noir_evening` (Variant 1):
   - Polished Nero Marquina black stone, smoked ebony millwork, brushed brass accents, dramatic 2700K chandelier evening illumination.
3. `resort_travertine_sunset` (Variant 2):
   - Silver travertine stonework, bleached teakwood, architectural bronze, warm 3800K golden-hour sunset glow.

---

## 5 Named Production Cameras
- `Cam_Hero_Arrival`: 28mm wide-angle grand entrance perspective across the double-height atrium toward concierge reception.
- `Cam_Concierge_Reception`: 42mm eye-level framing of the twin concierge reception monoliths and fluted feature wall.
- `Cam_Lounge_Atrium`: 35mm view across the plush sofa seating clusters and double-height glazed curtain wall.
- `Cam_Lobby_Bar`: 42mm perspective of the feature cocktail & espresso lobby bar counter.
- `Cam_Plant_Cutaway`: 36mm technical view of the AVITOR 8 TR unit, 500L tank, and hydronic headers in the plant room.
