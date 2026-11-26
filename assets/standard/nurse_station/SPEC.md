# nurse_station: Healthcare Reception Counters & Mobile WOW Cart (Standard Kit asset #81) · v1

Modular curved healthcare reception counters, multi-bay ADA-compliant linear nurse stations, and clinical Workstation-On-Wheels (WOW) mobile medication/charting carts.

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/nurse_station/build.py"
```

---

## 1. Variants (roots in `nurse_station.glb` / `nurse_station.blend`)

| Root | Variant | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `curved_modular_reception` | Curved Modular Nurse Reception | 3181.5 × 1310.9 × 1245.0 | 22,648 | Curved Corian transaction counter with ribbed walnut/felt facade, LED kick glow, and dual medical LCD arms |
| `linear_service_counter` | 3-Bay Linear Nurse Counter | 3210.0 × 890.0 × 1365.0 | 8,568 | Linear counter with central 850 mm ADA wheelchair bay, patient chart binder cubbies, and master call console |
| `compact_mobile_workstation` | Clinical Mobile WOW Cart | 630.0 × 690.5 × 1379.5 | 6,604 | Height-adjustable clinical cart on 4-star cast aluminum base with PIN med drawer, barcode scanner, and 24" AIO PC |

*All 3 variants are co-located in `nurse_station.blend` and `nurse_station.glb` at X offsets (0.0 m, 4.5 m, 8.2 m).*

---

## 2. Real Dimensions & Engineering Sources
- **FGI Guidelines for Design and Construction of Hospitals / Herman Miller Healthcare (Compass) / Steelcase Health:**
  - Standing transaction counter height: 1100 mm AFF with 320 mm deep seamless Glacier White Corian solid surface cap.
  - Staff seated work surface height: 750 mm AFF (680 mm deep) with Ø80 mm brushed aluminum cable pass-through grommets.
  - ADA Accessible transaction bay (`linear_service_counter`): 1000 mm wide section lowered to 850 mm AFF with recessed knee clearance and tactile Braille plate.
- **Ergotron StyleView / Capsa Healthcare Mobile Clinical WOW Cart:**
  - 580 × 580 mm 4-star cast aluminum base with Ø100 mm sealed twin-wheel antistatic medical castors and front directional brakes.
  - Telescopic pneumatic height-adjustment column with foot pedal, electronic PIN-locked medication drawer, negative-tilt pull-out keyboard tray with gel wrist rest, and VESA-mounted 24" medical touchscreen AIO PC.

---

## 3. What is Modelled
- **Variant 1 (`curved_modular_reception`):**
  - 80° arc segmented counter with recessed anthracite steel toe-kick plinth and continuous warm indirect LED strip.
  - Charcoal acoustic felt modesty facade accented by 16 vertical warm walnut architectural timber slats.
  - Seamless Corian upper transaction top (Z = 1100 mm) and hospital grey HPL lower staff desk (Z = 750 mm) with dual cable grommets.
  - 2 under-desk locking 3-drawer mobile pedestals with walnut drawer fronts and brushed aluminum pulls.
  - 2 articulated gas-spring monitor arms clamping 27" medical chart displays.
- **Variant 2 (`linear_service_counter`):**
  - 3-bay 3200 mm modular counter with walnut end gables, flanking 1100 mm high standing bays, and central 850 mm high ADA wheelchair transaction counter.
  - 4-bay angled aluminum patient chart divider rack loaded with 4 clinical ring binders.
  - Slanted master nurse-call annunciator console with 18 zone status LEDs (normal green / emergency red).
  - Dual 3-drawer locking under-desk staff pedestals.
- **Variant 3 (`compact_mobile_workstation`):**
  - 4-star cast aluminum base with 4 antistatic medical castors, front lock tabs, and pneumatic height-release foot pedal.
  - Two-stage telescopic lifting column supporting an electronic keypad medication drawer and contoured antimicrobial HDPE work surface with front push handle.
  - Pull-out keyboard tray with medical keyboard, gel wrist rest, side barcode scanner in holster, and 24" medical AIO touchscreen PC with integrated webcam.

---

## 4. Materials
- **Surfaces & Millwork:** `corian_glacier_white` (#F8F9FA, rough 0.18, coat 0.35), `laminate_hospital_grey` (#ECEFF1), `laminate_warm_walnut` (#5D4037), `acoustic_felt_charcoal` (#37474F), `hdpe_antimicrobial_white`.
- **Metals & Hardware:** `steel_powder_white` (#F0F2F4), `steel_powder_anthracite` (#263238), `aluminum_brushed` (#CFD8DC, metal 1.0), `chrome_hardware`, `rubber_castor_grey`.
- **Displays & Lighting:** `monitor_screen_emissive` (#1565C0, emis #1976D2), `led_kick_strip_warm` (emis #FFE082), `led_annunciator_emergency` (emis #F44336), `led_annunciator_normal` (emis #4CAF50).

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` at floor level.
- Front patient/public approach faces `-Y`; rear nurse staff work area at `+Y`.
- Metres scale, Z-up.

---

## 6. Performance & Render Benchmarks
- Total triangle count (all 3 variants): **37,820 tris** (Budget: ≤ 80,000 tris).
  - `curved_modular_reception`: 22,648 tris
  - `linear_service_counter`: 8,568 tris
  - `compact_mobile_workstation`: 6,604 tris
- Render time: 47.78 s for 3-view 2160×720 studio contact sheet on Apple Silicon CPU (Cycles, 48 spp, AgX).
