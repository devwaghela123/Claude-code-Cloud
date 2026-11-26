# Asset Specification: `set_office_floor` (Contemporary Corporate Office Floor Set)

- **Asset ID:** `set_office_floor` (#106)
- **Category:** Tier 5 Production Accelerators — B1 Ready Sets (Corporate Commercial Office)
- **Floor Area:** ~2,150 sq ft / 201.3 m² (16.5 m x 12.2 m floor plate, 3.5 m slab-to-soffit height, 2.85 m acoustic false ceiling)
- **Output Files:**
  - `set_office_floor.blend` (2030.3 KB, compressed, limit < 25 MB)
  - `set_office_floor.glb` (6198.6 KB, limit < 20 MB)
  - `proof.jpg` (2160x720 3:1 aspect ratio contact sheet)
  - `SPEC.md`
- **Render Performance:** 165.63 s total Cycles AgX render on Apple M-series CPU (~55.2 s/view)
- **Triangle Density:** ~107,731 tris (instanced via Blender Collection Instances)

---

## Architectural Floor Plan & Functional Zoning
1. **Open-Plan Workstation Floor (Center & West, ~92 m²):**
   - 4x 4-person acoustic benching clusters (`office_workstation__benching_4person_acoustic`, 16 seats total) + 2x height-adjustable focus desks (`office_workstation__height_adjustable_sit_stand`).
   - Full-height double-glazed South curtain wall providing natural daylight penetration.
2. **Glass-Partitioned Executive Boardroom (SE Corner, ~30 m²):**
   - Acoustic double-glazed floor-to-ceiling partition walls with anodized black aluminum mullions.
   - 1x 12-person boat-shaped conference table (`meeting_table__boardroom_boat_table_12p`) with integrated AV connectivity box.
3. **Breakroom Pantry & Collaborative Huddle Hub (NE Corner, ~34 m²):**
   - Warm oak timber flooring inlay demarcating the social breakout zone.
   - 1x modular breakroom kitchenette (`pantry_counter__modular_kitchenette_breakroom`) supplied with 60 °C domestic hot water.
   - 2x 4-person collaborative round huddle tables (`meeting_table__round_huddle_table_4p`).
4. **Reception & Arrival Spine (SW Entrance, ~18 m²):**
   - 1x fluted timber reception desk (`reception_desk__fluted_timber`) greeting visitors along the timber-inlaid circulation spine.
5. **Restroom Core & MEP Utility Plant Room (NW Core, ~27 m²):**
   - Commercial 3-cubicle phenolic washroom bank (`washroom_row__commercial_3cubicle_phenolic`) + Corian sensor-faucet trough (`washroom_row__sensor_faucet_corian_trough`).
   - Dedicated acoustic-lined MEP plant room housing the `avitor` 8 TR chilled-water heat pump and `hw_tank` 300 L domestic hot water cylinder.

---

## AVITOR Water-Based Chilled-Water HVAC Advantage (Zero VRF Refrigerant in Occupied Zones)
- **100% Hydronic Safety Compliance:** Replaces high-volume R410A/R32 VRF refrigerant piping above occupied desks and enclosed meeting rooms with an insulated low-pressure chilled-water supply/return loop (Ø50 mm blue/cyan headers at Z = 3.10–3.18 m).
- **6x 4-Way Ceiling Cassettes (`cassette_4way`):** Flush-mounted in the 2.85 m Armstrong acoustic tile ceiling grid (`false_ceiling__grid`), delivering draft-free 4-way conditioned air across workstations, boardroom, and pantry.
- **Heat Recovery Domestic Hot Water:** Waste heat rejected from office cooling heats the 300 L storage tank (`hw_tank__L300`) to 60 °C for pantry dishwashing and restroom handwashing at zero auxiliary electric energy cost.

---

## 3 Production Variants
1. `contemporary_biophilic_day` (Variant 0):
   - Acoustic grey carpet tiles, warm oak timber breakout flooring, anodized black mullions, Armstrong 600x600 ceiling grid, 5200K natural daylight.
2. `tech_monolith_evening` (Variant 1):
   - Dark slate carpet, polished concrete spine, smoked glass partitions, exposed dark ceiling plenum (`false_ceiling__open`), evening blue-hour ambient with warm 3000K linear LEDs.
3. `nordic_executive_noon` (Variant 2):
   - Oatmeal carpet, bleached ash timber, champagne bronze mullions, monolithic gypsum ceiling (`false_ceiling__gypsum`), crisp 5600K high-noon sunlight.

---

## 5 Named Production Cameras
- `Cam_Hero_OpenPlan`: 32mm wide perspective across workstation bays toward the glass-partitioned boardroom.
- `Cam_Boardroom_Interior`: 35mm framing inside the glazed boardroom looking across the 12-person boat table.
- `Cam_Pantry_Breakout`: 40mm view of the breakroom kitchenette and collaborative huddle tables.
- `Cam_Plant_MEP`: 38mm technical view of the AVITOR 8 TR unit, 300L tank, and insulated chilled-water headers.
- `Cam_Cutaway_Xray`: 55mm elevated cutaway showing the Armstrong ceiling grid, 6x 4-way cassettes, and hydronic pipe routing.
