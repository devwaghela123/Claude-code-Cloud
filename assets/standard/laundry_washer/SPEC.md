# laundry_washer · v1 (12 Nov 2026)

Commercial front-load laundry washer-extractor. Asset #53 in the AVITOR Standard Kit (Film 03: Hotel Amenities & Commercial Laundry pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/laundry_washer/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| freestanding rigid mount | Heavy commercial washer-extractor on inertia base | 940 x 1165 x 1621 mm (base: 940 x 1060 x 120 mm) | UniMac UW-Series / Milnor 30022 Commercial Extractors |
| high spin soft mount | High-G free-standing soft-mount washer | 908 x 1129 x 1458 mm | Electrolux Professional Line 6000 / Primus FX-Series |
| stacked commercial pair | Stacked commercial washer over tumble dryer | 820 x 1095 x 2140 mm | Speed Queen / Alliance Commercial Stacked Pair |
| washer outer cabinet | Heavy 304 AISI stainless steel chassis | 820–900 x 980–1020 x 1440 mm | Commercial On-Premise Laundry (OPL) Engineering |
| door & viewing porthole | Cast stainless rim + borosilicate tempered bowl | Ø520–620 mm door rim, Ø400–480 mm clear glass | Commercial Laundry Machine Safety Standards (EN ISO 10472) |
| concrete inertia plinth | Anti-vibration cast concrete foundation | 940 x 1060 x 120 mm with steel hold-down studs | Rigid-Mount Commercial Laundry Foundation Guidelines |
| AVITOR hot water feed | 55–60°C direct hot water supply line | DN25 (1" BSP) brass/insulated feed valve | AVITOR Commercial Heat Pump Hotel Energy Integration |

## Bounds & Stats
- `STD_laundry_washer__freestanding_rigid_mount`: 940.0 x 1165.0 x 1621.0 mm, **13,492 tris**
- `STD_laundry_washer__high_spin_soft_mount`: 908.0 x 1129.0 x 1457.5 mm, **25,104 tris**
- `STD_laundry_washer__stacked_commercial_pair`: 820.0 x 1095.0 x 2140.0 mm, **8,300 tris**
- Total combined triangles across all 3 variants: **46,896 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **35.24 s**.

## Variants
1. `freestanding_rigid_mount`:
   - Heavy-duty commercial washer-extractor anchored onto a poured concrete inertia block (`concrete_base_plinth`) via 4 galvanized corner clamp plates and hex studs.
   - Brushed 304 stainless steel cabinet with structural side stiffener beads.
   - Heavy cast 316 stainless door frame (Ø580 mm) with dual heavy hinge knuckles, mechanical cam-action clamp locking handle, and deep borosilicate glass bowl.
   - Perforated stainless steel inner wash cylinder with 3 triangular wash lifter ribs.
   - Top detergent hopper tray with 4 flip-up chemical lids.
   - Industrial stainless fascia with rotary cycle knob, digital timer display, emergency stop mushroom button, and pilot indicator lamps (Wash, Rinse, Spin, AVITOR Hot Water Active).
   - Rear utilities: Red insulated AVITOR hot water valve (`PORT_avitor_hot_water_inlet`, 55-60°C direct supply), cold water valve, chemical dosing ports, and bottom gravity dump drain valve.
2. `high_spin_soft_mount`:
   - High-extraction (350–400G) soft-mount architecture mounted on heavy neoprene isolation feet.
   - Integrated internal suspension framework with heavy helical steel springs and hydraulic shock dampers.
   - Modern clean electro-polished stainless cabinet with recessed plinth kick-plate.
   - 7-inch color PLC touchscreen display console (`touchscreen_ui_wash`) with AVITOR 60°C Eco-Sanitize cycle programming and capacitive touch buttons.
   - Oversized door (Ø620 mm) with concealed pneumatic perimeter seal and integrated flush chrome pull lever.
   - Removable front lower maintenance access panel with quarter-turn fasteners.
3. `stacked_commercial_pair`:
   - Vertical commercial space-saving configuration: bottom commercial washer-extractor, top high-capacity tumble dryer.
   - Central digital control & payment console: dual illuminated cycle status screens and integrated contactless RFID card / mobile payment reader with EMV chip slot.
   - Twin doors: watertight gasketed washer door below, lint-screen framed dryer door above with visible galvanized tumbler interior.
   - Pull-out front lint filter drawer at dryer base.
   - Top Ø150 mm dryer exhaust vent collar (`PORT_dryer_exhaust`).

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (doors and control consoles face `-Y`).
- **Ports:**
   - `PORT_avitor_hot_water_inlet`: 55–60°C pre-heated domestic hot water supplied directly from AVITOR commercial heat pump, cutting electric booster heater consumption.
   - `PORT_cold_water_inlet`: Domestic cold water connection.
   - `PORT_waste_drain`: High-flow gravity dump drain pipe.
   - `PORT_dryer_exhaust`: Dryer exhaust air vent collar (stacked variant).

## Materials
- Metals: `stainless` (metal 1.0, rough 0.22), `steel_brushed` (metal 1.0, rough 0.30), `chrome` (metal 1.0, rough 0.06), `galvanized` (metal 1.0, rough 0.38), `spring_steel_black` (metal 0.85, rough 0.30), `brass`
- Cabinet & Structural: `washer_dark_chassis` (#1E2022, rough 0.45), `concrete_base_plinth` (#7A7E82, rough 0.85, bump 0.18)
- Seals & Glazing: `rubber_door_gasket` (#111213, rough 0.75), `glass` (trans 1.0, ior 1.5)
- Electronics & Displays: `screen_off` (#050607, coat 1.0), `touchscreen_ui_wash` (emis 5.0), `led_indicator_green`, `led_indicator_red`, `led_blue`
- Plumbing & Valves: `valve_avitor_hot` (#C0281E), `valve_cold_water` (#1A58A0)

## Sources
- Alliance Laundry Systems / Speed Queen Commercial Laundry Specs — https://alliancelaundry.com
- Milnor Commercial Washer-Extractors Technical Catalog — https://www.milnor.com
- Electrolux Professional Line 6000 Commercial Laundry — https://www.electroluxprofessional.com
- Primus Heavy Commercial Laundry Systems — https://www.primuslaundry.com
- ISO 10472 Safety Requirements for Industrial Laundry Machinery
