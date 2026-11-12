# pantry_counter · v1 (12 Nov 2026)

Commercial office breakroom kitchenette, barista coffee bar, and beverage credenza. Asset #84 in the AVITOR Standard Kit (Office & Facility Pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/pantry_counter/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| modular kitchenette breakroom | Charcoal shaker cabinetry with quartz top & undermount sink | 2400 x 640 x 2150 mm | Herman Miller Living Office / BIFMA Hospitality |
| high bar coffee counter | Terrazzo bar with dark fluted oak tambour & 3 oak stools | 2208 x 1196 x 1743 mm (counter 1050 mm) | Commercial Barista & Espresso Bar Standards |
| compact vending credenza | Birch plywood beverage counter with sparkling water font | 1600 x 613 x 1220 mm (counter 900 mm) | Modern Workplace Pantry Architecture |
| engineered quartz top | 20 mm white quartz slab with 40 mm mitered apron | 2400 x 640 x 40 mm slab, 100 mm riser | Caesarstone / Silestone Commercial Quartz |
| undermount stainless sink | 16-gauge 304 satin stainless steel single bowl | 500 x 420 x 220 mm deep | Franke Commercial Undermount Sinks |
| gooseneck sensor faucet | Commercial hands-free infrared optical sensor faucet | 180 x 240 x 360 mm (spout reach 220 mm) | Sloan Optima / Kohler Commercial Sensor |
| commercial espresso machine | Dual bean-to-cup automated espresso machine with steam wand | 440 x 480 x 520 mm each (two machines) | Eversys Cameo / La Marzocco Commercial |
| fluted tambour cladding | Half-round solid oak vertical slats (spaced @ 36 mm) | 2120 x 640 x 980 mm perimeter cladding | Surfacing Solution Architectural Tambour |
| solid oak bar stool | Splayed oak legs with brass circular footrest ring | Ø360 mm seat, 730 mm seat height | Muuto Nerd Bar Stool / Hay Revolver |
| boiling/sparkling tap font | Dual-lever HydroTap font with recessed drip tray | Ø52 x 340 mm font column, 220 mm reach | Zip Water HydroTap G5 / Billi Quadra |

## Bounds & Stats
- `STD_pantry_counter__modular_kitchenette_breakroom`: 2400.0 x 640.0 x 2150.0 mm, **7,372 tris**
- `STD_pantry_counter__high_bar_coffee_counter`: 2208.0 x 1195.8 x 1743.0 mm, **27,084 tris**
- `STD_pantry_counter__compact_vending_counter`: 1600.0 x 612.5 x 1220.0 mm, **4,160 tris**
- Total combined triangles across all 3 variants: **38,616 tris** (Strictly within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~28 s / frame** (Total 3-view contact sheet 86.70 s).
- Blend file size: **201 KB** (Compressed, well below 25 MB limit).
- GLB file size: **864 KB** (Well below 20 MB limit).

## Variants
1. `modular_kitchenette_breakroom`:
   - 2.40 m full-height office kitchenette finished in architectural charcoal shaker cabinetry (`shaker_cabinet_charcoal`, #282B2F) with recessed plinth base and modern matte black bar pulls.
   - White engineered quartz countertop (20 mm with 40 mm mitered drop edge and 100 mm backsplash riser).
   - Undermount 304 satin stainless sink with matte black hands-free optical sensor gooseneck faucet.
   - Lower cabinetry featuring dedicated dual waste/recycling pull-out bins, sink cabinet, and 3-drawer cutlery/supplies stack.
   - Upper storage cabinets with recessed built-in microwave niche housing a stainless commercial microwave with digital touch display.
   - Continuous concealed under-cabinet warm LED task lighting strip (3000K).

2. `high_bar_coffee_counter`:
   - 2.20 m standing barista coffee bar with polished terrazzo composite worktop (`terrazzo_composite_grey`, #D0D3D6) encased in a solid polished brass perimeter nose trim.
   - Counter base wrapped in half-round dark stained vertical fluted oak tambour cladding (`oak_tambour_dark`, #2A2420) over a recessed brass shadow-gap plinth.
   - Dual commercial bean-to-cup automated espresso machines (Eversys / La Marzocco style) featuring twin bean hoppers with visible coffee beans, digital touchscreen order screens, dual dispense spouts, articulated steam wands, and recessed stainless drip trays.
   - Center stainless cup-warming tray holding 9 ceramic espresso cups.
   - 3 solid natural oak bar stools with sculpted saddle seats on splayed dowel legs and circular solid brass footrings.

3. `compact_vending_counter`:
   - 1.60 m low-profile beverage credenza crafted from natural Baltic birch plywood (`birch_plywood_natural`, #DED3BD) showcasing exposed multi-ply edges and sliding front doors with CNC circular finger-pull holes.
   - Hard-wearing matte grey high-pressure laminate prep surface.
   - Zip HydroTap dual-lever boiling and chilled sparkling water swan-neck font dispenser in polished chrome with colored LED touch controls and recessed drip tray, connected to an under-counter chiller/boiler tank.
   - Rotating lazy-susan condiment organizer carousel holding stainless canisters for sugar, sweeteners, stirrers, and tea pods, alongside a commercial stainless napkin dispenser.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre.
- **Orientation:** Front faces `-Y`.

## Materials
- Countertops & Stones: `quartz_engineered_white` (#E8EBEF, rough 0.15, coat 1.0), `terrazzo_composite_grey` (#D0D3D6, rough 0.20, coat 0.8), `laminate_worktop_grey` (#787E84, rough 0.35).
- Woods & Veneers: `shaker_cabinet_charcoal` (#282B2F, rough 0.45), `oak_tambour_dark` (#2A2420, rough 0.42), `oak_solid_natural` (#C8AE8D, rough 0.38), `birch_plywood_natural` (#DED3BD, rough 0.40).
- Metals & Hardwares: `stainless_brushed_pantry` (#D0D4D8, metal 1.0, rough 0.18), `brass_polished_trim` (#D5B152, metal 1.0, rough 0.20), `chrome`, `hardware_matte_black` (#18191B).
- Illuminations & Visual Accents: `led_undercabinet_warm` (emissive warm 3000K), `espresso_display_screen` (emissive cyan), `microwave_door_glass`, `coffee_bean_brown`.

## Sources
- Herman Miller Living Office Workspaces & Pantry Specifications — https://www.hermanmiller.com
- Eversys Commercial Automated Espresso Systems — https://www.eversys.com
- Zip Water Commercial HydroTap Boiling, Chilled & Sparkling Systems — https://www.zipwater.com
- Franke Commercial Stainless Kitchenette Systems — https://www.franke.com
- BIFMA X5.5 Desk and Table Products Standard.
