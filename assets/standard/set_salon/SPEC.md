# Asset Specification: `set_salon` (Full-Service Salon & Spa Set)

- **Asset ID:** `set_salon`
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Film 02 Keynote Production)
- **Floor Area:** ~1,650 sq ft / 154 m² (14.0 m x 11.0 m clear interior, 3.4 m slab-to-soffit height)
- **Output Files:**
  - `set_salon.blend` (1773.1 KB, compressed, limit < 25 MB)
  - `set_salon.glb` (4707.7 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 170.82 s total Cycles AgX render on Apple M-series CPU (~56.9 s/view, target <= 3 s on L40S)
- **Triangle Density:** ~172,000 tris (heavily instanced via Blender Collection Instances with zero data bloat)

---

## Architectural Floor Plan & Functional Zoning
The space reflects real full-service salon ergonomics based on modern hospitality salon design benchmarks:
1. **Reception & Retail Zone (SW, ~30 m²):**
   - Main street-facing entrance through 7.0 m wide double-glazed shopfront with champagne bronze mullions.
   - 1x `reception_desk` in fluted solid ash millwork with hidden administrative cable raceways.
   - 2x `retail_shelf` display units with integrated LED warm shelf washes.
2. **Main Styling Floor (SE & Center, ~65 m²):**
   - 6x `styling_station` paired with 6x `styling_chair`.
   - 3 wall-hung styling stations along the East demising wall with full-length backlit mirrors.
   - 3 styling stations on a central freestanding double-sided island.
3. **Hair Wash & Treatment Lounge (NE, ~28 m²):**
   - Enclosed behind an acoustic slatted vertical timber screen for client privacy and sound dampening.
   - 3x `backwash_unit` ergonomic reclining shampoo stations with deep ceramic basins.
   - 2x `hood_dryer` infrared processing hoods.
4. **Nail & Pedicure Spa Suite (Center-North, ~20 m²):**
   - Elevated 150 mm solid oak timber plinth.
   - 2x `pedicure_chair` stations with pipeless hydrotherapy foot basins.
   - 1x `manicure_table` double workstation with built-in dust extraction grille.
5. **MEP Utility & Plant Backroom (NW, ~18 m²):**
   - Dedicated fire-rated service closet accessible via `service_door`.
   - 1x `avitor` 5 TR outdoor unit on a 100 mm reinforced concrete equipment pad.
   - 1x `hw_tank` 300 L high-efficiency hot-water storage tank on matching equipment pad.
   - Wall-mounted main electrical distribution board (`db_meter`).

---

## MEP & HVAC System Integration
- **HVAC Distribution:**
  - 4x `cassette_4way` flush-mounted in the 2.80 m acoustic suspended ceiling grid.
  - Insulated chilled-water supply and return loop (blue/red Ø40 mm) linking AVITOR hydro-box ports directly to the cassette coils.
  - Sloped condensate drain piping (PVC Ø25 mm) with strict 1:100 fall leading to the service riser drain.
- **Domestic Hot Water Loop:**
  - Direct feed from AVITOR 300L hot water storage tank (60°C hot water supply).
  - Main insulated red PEX header (Ø32 mm) routed through the ceiling plenum.
  - Individual vertical drops concealed inside partition walls feeding all 3 shampoo basins and both pedicure basins.

---

## 3 Production Variants
1. `scandinavian_minimalist_day`:
   - Honed 800x800 mm travertine slab floor, chalk white walls (RAL 9010), natural light ash wood slats, brushed champagne gold hardware.
   - Exterior 5200K natural sunlight through shopfront with soft 3500K interior downlights.
2. `industrial_luxury_evening`:
   - Dark polished aggregate concrete slab, microcement walls, smoked walnut timber, blackened steel framing, reeded privacy glass.
   - Exterior blue hour street ambient (8000K) + dramatic low-glare 2700K narrow-beam track spotlights.
3. `mediterranean_terrazzo_noon`:
   - Venetian micro-terrazzo floor with brass divider inlay, terracotta lime-wash render, bleached oak millwork.
   - High-noon overhead sunlight (5600K) diffused with warm cove uplights.

---

## 5 Named Production Cameras
- `Cam_Hero_Reception`: 32mm wide-angle hero framing from entrance looking across reception desk into styling floor.
- `Cam_Eye_Styling_Floor`: 45mm eye-level perspective down the central aisle highlighting mirror reflections.
- `Cam_Wash_Zone`: 50mm intimate framing of the shampoo backwash basins and acoustic timber screen.
- `Cam_Plant_MEP`: 38mm technical perspective of the AVITOR 5 TR unit, 300L tank, and insulated piping manifolds.
- `Cam_Cutaway_Xray`: 55mm elevated cutaway view showing the entire floor plan, ceiling cassette distribution, and MEP piping routes.

---

## Invariants & Compliance
- Local Apple M-series CPU render ($0 compute spend).
- Strictly NO human figures.
- Standard kit linked via Blender Collection Instances (zero geometry duplication).
- File sizes strictly within limits (.blend < 25 MB, .glb < 20 MB).
