# canteen_fridge · v1 (12 Nov 2026)

Commercial display refrigerator & reach-in cooler. Asset #66 in the AVITOR Standard Kit (Film 04: Factory & Industrial Amenities pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/canteen_fridge/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| double glass door reach-in | 2-door commercial glass display refrigerator | 1370 x 838 x 2030 mm | True Manufacturing GDM-49 / Turbo Air TGM-47 |
| triple door cooler | 3-door architectural black merchandiser | 1980 x 837 x 2060 mm | True Manufacturing GDM-72 / Blue Star Merchandiser |
| undercounter pass-through | Dual front & rear stainless solid doors | 1514 x 805 x 852 mm | True TUC-60-PT / Turbo Air Commercial Pass-Through |
| double pane glass doors | Low-E insulated tempered glass with self-close | 610–640 x 40 x 1350–1410 mm | Commercial Refrigeration Glass Door Standards |
| wire shelving system | Heavy PVC-coated / epoxy adjustable wire shelves | 580 x 540 x 16 mm (250 lb capacity per shelf) | NSF-7 Commercial Food Service Shelving |
| 304 marine edge worktop | Heavy satin stainless worktop with anti-drip rim | 1500 x 750 x 40 mm with 10 mm edge rise | Commercial Food Service Sanitary Standards |
| condensing unit grille | Bottom-mount slide-out condensing unit | 1330–1940 x 360 mm louvered front intake | Commercial Refrigeration Service Standards |

## Bounds & Stats
- `STD_canteen_fridge__double_glass_door_reach_in`: 1370.0 x 837.5 x 2030.0 mm, **18,040 tris**
- `STD_canteen_fridge__triple_door_supermarket_cooler`: 1980.0 x 837.0 x 2059.5 mm, **26,132 tris**
- `STD_canteen_fridge__undercounter_pass_through`: 1514.0 x 805.0 x 851.5 mm, **6,948 tris**
- Total combined triangles across all 3 variants: **51,120 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **81.02 s**.

## Variants
1. `double_glass_door_reach_in`:
   - High-durability powder-coated white exterior cabinet (`fridge_white_powder`) with black contrast trim.
   - Dual double-pane tempered glass self-closing doors (`glass_fridge_double_pane`) with full-length recessed black door handles and heavy torsion hinges.
   - 8 adjustable white PVC-coated cantilever wire shelves (`wire_shelf_pvc_white`) stocked with color-coded beverage rows.
   - Vertical cold white interior LED strips (`led_interior_cold_white`) flanking the doors.
   - Top illuminated translucent sign canopy (`canopy_translucent_lit`).
   - Digital microcomputer thermostat controller with blue LED temperature display (`temp_readout_blue`, reading 3.2°C).
   - Bottom slide-out condensing refrigeration unit behind horizontal louvered grille.
2. `triple_door_supermarket_cooler`:
   - High-capacity 3-door glass merchandiser in architectural matte black powder-coat finish (`fridge_black_powder`).
   - 3 black anodized aluminum framed self-closing glass doors with full-height slim black handles.
   - 15 heavy-duty cantilever shelves loaded with organized beverage inventory.
   - Vertical LED light bars along every door mullion.
   - Bottom ECM fan refrigeration ventilation compartment with digital temperature controller.
3. `undercounter_pass_through`:
   - Low-profile satin 304 stainless steel undercounter pass-through refrigerator (`fridge_stainless_304`).
   - Dual solid stainless insulated doors on front AND rear (enabling seamless pass-through restocking from kitchen prep into cafeteria serving line).
   - Heavy-gauge stainless steel worktop with raised 10 mm anti-drip marine edge lip.
   - Commercial tubular stainless steel legs with adjustable chrome bullet leveling feet.
   - Side mechanical ventilation grille and digital Dixell/Carel temperature control display.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (doors and customer access face `-Y`).
- In pass-through variant, secondary doors face `+Y` into kitchen workspace.

## Materials
- Cabinet Finishes: `fridge_white_powder` (#EDEDEA, rough 0.30), `fridge_black_powder` (#1A1B1C, rough 0.40), `fridge_stainless_304` (#B8BBBE, metal 1.0, rough 0.22)
- Glazing & Illumination: `glass_fridge_double_pane` (trans 0.94, ior 1.52), `led_interior_cold_white` (emis 14.0), `canopy_translucent_lit` (emis 8.0)
- Trims & Shelves: `fridge_trim_dark` (#26282A), `wire_shelf_pvc_white` (#E2E2DF), `wire_shelf_epoxy_black` (#202122), `grille_condenser_black` (#141516)
- Controls & Merchandising: `temp_readout_blue` (emis 10.0), `can_beverage_red`, `can_beverage_blue`, `can_beverage_gold`, `can_beverage_silver`

## Sources
- True Manufacturing Commercial Refrigeration — https://www.truemfg.com
- Turbo Air Food Service Commercial Glass Door Merchandisers — https://www.turboairinc.com
- Blue Star Commercial Reach-in Coolers & Freezers
- NSF/ANSI Standard 7: Commercial Refrigerators and Freezers
