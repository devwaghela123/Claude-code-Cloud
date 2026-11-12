# Asset #79: hospital_bed Specification

## Real-World Engineering Context
- **Standards**: IEC 60601-2-52 (Particular requirements for the basic safety and essential performance of medical beds), EN 60601-1, FDA 21 CFR 890.5100, Hill-Rom Centrella / Progressa, Stryker ProCuity / S3, Paramount Bed Qualitas series, LINET Eleganza healthcare beds.
- **Anthropometrics & Clinical Ergonometrics**:
  - Bed length standard ~2100–2200 mm to accommodate 99th percentile adult patient heights.
  - 4-section profiling mattress deck (Backrest 0°–70°, Thigh section 0°–30°, Calf section horizontal or vascular foot elevation, Trendelenburg & Reverse Trendelenburg ±16°).
  - Antimicrobial split side rails designed with gap clearances <= 60 mm (per IEC 60601-2-52 to eliminate head and neck entrapment hazards).
  - CPR emergency release mechanisms operable from either bed side to immediately flatten backrest within 3 seconds for cardiac resuscitation.
  - Central braking system with 150 mm antistatic dual-wheel castors and directional steering lock.
  - Telescopic corner IV infusion pole with 4 ram's horn bag hooks rated for 5 kg per hook.

## Variants Summary
| Variant | Name | Dimensions (W x D x H mm) | Tris | Real-World Application |
|---|---|---|---|---|
| 0 | `electric_icu_multisection` | 1091.8 x 2129.5 x 1871.7 | 14,756 | Critical care / intensive care unit with profiling deck, integrated side rail nurse/patient membrane controls, central brake pedal bar, corner bumper rollers, dual CPR levers, and corner telescopic IV pole. |
| 1 | `manual_general_ward` | 1005.0 x 2255.0 x 1059.1 | 12,764 | General hospital recovery ward with dual fold-away screw hand cranks, 304 stainless steel arch ends with warm oak laminate inserts, full-length folding collapsible chrome side rails, and drainage hooks. |
| 2 | `pediatric_crib_bed` | 871.0 x 1567.5 x 1367.5 | 13,424 | Pediatric hospital ward crib / recovery cot with full-height vertical safety bar drop-sides (55 mm on-center bar spacing), dual spring-loaded childproof release latches, transparent acrylic viewing end windows, and bottom utility tray shelf. |

- **Total Triangle Count**: 40,944 tris (well below 80,000 budget).
- **Blender File Size**: 196 KB (< 25 MB budget).
- **glTF Binary File Size**: 911 KB (< 20 MB budget).
- **Cycles Render Time**: ~41.20 s total (48 spp, AgX color management).
