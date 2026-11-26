# washroom_row: Commercial Restroom Partitions, Wash Trough & Urinal Bank (Standard Kit asset #85) · v1

Commercial sanitary washroom partition stalls, monolithic solid-surface communal wash trough with sensor faucets, and wall-hung vitreous china urinal battery.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/washroom_row/build.py"
```

---

## 1. Variants (roots in `washroom_row.glb` / `washroom_row.blend`)

| Root | Variant | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `STD_washroom_row__commercial_3cubicle_phenolic` | 3-Cubicle Phenolic Stall Row | 3078.8 × 1530.0 × 2050.0 | 9,868 | 3-bay commercial WC stall row in 13 mm slate phenolic compact laminate with stainless hardware |
| `STD_washroom_row__sensor_faucet_corian_trough` | 3-Station Corian Wash Trough | 2420.0 × 554.5 × 1780.0 | 6,120 | Monolithic Glacier White Corian sloped trough basin, 3 matte black IR sensor faucets, and LED mirror |
| `STD_washroom_row__wall_hung_urinal_bank` | 3-Station Wall-Hung Urinal Bank | 1780.0 × 405.0 × 1110.0 | 5,424 | 3 vitreous china wall-hung urinals with brushed stainless IR flush plates and phenolic modesty dividers |

*All 3 variants are co-located in `washroom_row.blend` and `washroom_row.glb` at X offsets (0.0 m, 3.6 m, 6.8 m).*

---

## 2. Real Dimensions & Engineering Sources
- **Bobrick / Venesta / Bradley Commercial Toilet Partitions:**
  - 3 cubicles at 1000 mm centres (3000 mm nominal width × 1500 mm depth × 2050 mm headrail height).
  - 13 mm solid grade compact phenolic laminate panels with 150 mm floor clearance on adjustable stainless steel pedestal feet.
  - 50 × 50 mm anodized aluminium anti-grip box headrail channel.
- **Bradley Advocate / DuPont Corian Commercial Wash Troughs:**
  - 2400 × 550 mm monolithic solid-surface trough mounted at 850 mm rim height with 3° sloped drainage deck and continuous rear stainless slot drain.
  - Paired with a 2400 × 900 mm continuous frameless backlit LED mirror.
- **Kohler / Toto Commercial Sanitary Urinal Battery:**
  - 3 wall-hung vitreous china urinals at 700 mm centres with concealed P-trap shrouds, brushed stainless infrared auto-flush plates, and 400 × 850 mm 13 mm phenolic modesty screens.

---

## 3. What is Modelled
- **Variant 1 (`commercial_3cubicle_phenolic`):**
  - 4 front pilasters and 4 full-depth dividing partitions in 13 mm slate phenolic compact laminate with stainless wall U-channels and adjustable floor pedestal feet.
  - Continuous overhead anodized aluminium headrail bracing across the 3000 mm span.
  - 3 inward-swinging doors (760 × 13 × 1800 mm) fitted with dual gravity-rise stainless hinges, interior slide bolts, red/green occupancy indicator dials (vacant/engaged), and rubber-tipped stainless coat hooks.
- **Variant 2 (`sensor_faucet_corian_trough`):**
  - Heavy matte black steel cantilevered wall support console with 4 under-basin structural brackets.
  - Monolithic Glacier White Corian trough basin with 120 mm mitered front apron, sloped basin floor, and rear stainless slot drain gutter.
  - 3 matte black gooseneck infrared sensor faucets with optical sensor lenses and 3 deck-mounted automatic soap dispensers.
  - Continuous 2400 × 900 mm float mirror with warm perimeter backlit LED halo.
- **Variant 3 (`wall_hung_urinal_bank`):**
  - 3 sculpted vitreous china wall-hung urinal bowls with recessed inner cavities, stainless beehive drain strainers, chrome flush spreaders, and lower stainless bottle-trap shrouds.
  - 3 brushed stainless steel flushometer plates with infrared sensor windows and manual override buttons.
  - 2 suspended 13 mm slate phenolic privacy modesty screens anchored with stainless wall bracket clamps.

---

## 4. Materials
- **Partitions & Solid Surfaces:** `phenolic_compact_slate` (#42474D, rough 0.35), `corian_glacier_white` (#ECEFF2, rough 0.20, coat 0.60), `vitreous_china_white` (#F2F4F7, rough 0.08, coat 1.0).
- **Metals & Fixtures:** `stainless_sanitary_304` (#D0D4D8, metal 1.0), `aluminium_anodized_headrail` (#B5B9BD), `faucet_matte_black` (#18191B), `std_chrome`.
- **Optics & Indicators:** `mirror_reflection_glass` (rough 0.02, metal 1.0), `led_backlit_washroom` (warm emissive #FFEAA7), `indicator_occupied_red` (#D32F2F), `indicator_vacant_green` (#2E7D32), `ir_sensor_window`.

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` at floor centre per variant.
- Front faces `-Y`, rear mounting wall at `+Y`.
- Metres scale, Z-up.

---

## 6. Performance & Render Benchmarks
- Total triangle count (all 3 variants): **21,412 tris** (Budget: ≤ 80,000 tris).
  - `commercial_3cubicle_phenolic`: 9,868 tris
  - `sensor_faucet_corian_trough`: 6,120 tris
  - `wall_hung_urinal_bank`: 5,424 tris
- File sizes: `washroom_row.blend` 149 KB (< 25 MB limit), `washroom_row.glb` 472 KB (< 20 MB limit).
