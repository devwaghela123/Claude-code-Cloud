# packing_bench · v1 (12 Nov 2026)

Ergonomic industrial packaging workstation & shipping packing table. Asset #68 in the AVITOR Standard Kit (Film 04: Factory & Industrial Amenities pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/packing_bench/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| anti-static ESD bench | Electronics packaging station on steel C-legs | 1800 x 987 x 1990 mm (worktop H: 869 mm) | Sovella / Treston ESD Workstations |
| heavy-duty kraft shipping table | Hard maple butcher-block table + dual roll mandrels | 2000 x 985 x 2000 mm (worktop H: 850 mm) | Global Industrial Packaging Workstations |
| dual conveyor packing station | Dual-sided station integrated over center conveyor | 2400 x 1060 x 1925 mm (bed H: 820 mm) | Lista / Dehnco Conveyor Packaging Systems |
| static-dissipative top | Grey ESD laminate with grounded wrist-strap jacks | 1800 x 900 x 38 mm (10^6 - 10^9 ohms/sq) | ANSI/ESD S20.20 Workstation Standards |
| butcher-block maple top | Solid edge-grain laminated hard maple slab | 2000 x 950 x 40 mm with mineral oil finish | Heavy-Duty Industrial Workbench Standards |
| gravity roller conveyor | Ø50 mm galvanized steel rollers on 100 mm pitch | 2400 x 500 mm frame, 24 individual rollers | CEMA Standard Commercial Roller Conveyors |
| overhead task luminaire | 4000K high-CRI LED overhead diffuser luminaire | 1500 x 180 x 45 mm, 1200 lux work surface | ISO 8995-1 Industrial Task Lighting |

## Bounds & Stats
- `STD_packing_bench__anti_static_esd_electronics_bench`: 1800.0 x 987.0 x 1990.0 mm, **8,552 tris**
- `STD_packing_bench__heavy_duty_kraft_shipping_table`: 2000.0 x 985.0 x 2000.0 mm, **5,512 tris**
- `STD_packing_bench__dual_operator_conveyor_packing_station`: 2400.0 x 1060.0 x 1925.0 mm, **8,740 tris**
- Total combined triangles across all 3 variants: **22,804 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **29.89 s**.

## Variants
1. `anti_static_esd_electronics_bench`:
   - Welded heavy steel C-leg frame in industrial machine blue powder-coat (`steel_powder_blue`) with floor leveler glides.
   - Grey static-dissipative laminate tabletop (`laminate_esd_grey`) with dual front banana-jack ESD grounding wrist-strap blocks.
   - Cantilevered steel uprights supporting:
     - 8-outlet grounded electrical power channel with master switch.
     - Louvered steel panel with 6 polypropylene parts storage bins (2 blue, 2 red, 2 yellow).
     - Dual upper steel utility shelves with 4 chrome wire vertical carton dividers each.
     - Overhead cantilever task luminaire (`led_task_luminaire`, 1500 mm).
2. `heavy_duty_kraft_shipping_table`:
   - Solid 40 mm hard maple butcher-block worktop (`maple_butcher_block`, 2000 x 950 x 40 mm).
   - Heavy 60x60 mm steel tube H-leg frame with full-width lower steel shelf holding flat corrugated shipping carton stacks (`cardboard_corrugated_box`).
   - Dual roll dispenser mandrels:
     - Upper roll mandrel holding a large roll of bubble wrap (`bubble_wrap_trans`, Ø320 mm).
     - Under-table mandrel holding a 750 mm wide kraft packing paper roll (`kraft_paper_roll`) with rotary slide cutter bar.
   - Angled upper document and thermal shipping label printer shelf with a Zebra label printer.
3. `dual_operator_conveyor_packing_station`:
   - Central gravity roller conveyor bed with 24 galvanized steel rollers (`roller_galvanized_steel`) flanked by dual front and rear operator task wings.
   - Front operator wing features a flush-mounted digital shipping scale with flexible gooseneck LCD weight terminal (`scale_lcd_screen`, 14.25 kg) and barcode scanner gun holster.
   - Overhead portal bridge frame with pneumatic tool balancer canister drop and retractable taping gun.
   - Corrugated carton staged actively on the conveyor rollers.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (primary operator position faces `-Y`).

## Materials
- Worksurfaces & Structural: `steel_powder_blue` (#1E4B7A, rough 0.40), `steel_powder_grey` (#3C4044, rough 0.42), `laminate_esd_grey` (#9CA0A4, rough 0.48), `maple_butcher_block` (#C89E68, rough 0.42)
- Packaging Materials: `kraft_paper_roll` (#9E7648, rough 0.75), `bubble_wrap_trans` (trans 0.70, ior 1.49), `cardboard_corrugated_box` (#A47E50, rough 0.70)
- Machinery & Hardware: `roller_galvanized_steel` (metal 1.0, rough 0.30), `chrome`, `label_printer_dark` (#202224), `scanner_gun_rubber` (#161718)
- Bins & Indicators: `parts_bin_poly_blue` (#1658A4), `parts_bin_poly_red` (#BA2020), `parts_bin_poly_yellow` (#D8A212), `led_task_luminaire` (emis 14.0), `scale_lcd_screen` (emis 10.0)

## Sources
- Lista Industrial Workbenches & Packing Stations — https://www.listaintl.com
- Treston / Sovella Ergonomic Packaging Workstations — https://www.treston.com
- Global Industrial Heavy-Duty Packaging Workbenches — https://www.globalindustrial.com
- ANSI/ESD S20.20 Standard for the Development of an Electrostatic Discharge Control Program
- CEMA (Conveyor Equipment Manufacturers Association) Roller Standards
