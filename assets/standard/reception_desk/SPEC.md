# reception_desk · v1 (12 Nov 2026)

Professional salon and spa reception counter and cashier check-in desk. Asset #37 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/reception_desk/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| overall desk envelope | Commercial salon/spa front check-in desk | 1800–1820 x 724–768 x 1044–1103 mm | Gamma & Bross / Takara Belmont Reception Furniture Catalog |
| transaction counter shelf | Client standing transaction height | 1740–1800 x 260–280 x 25 mm at Z = 1040–1050 mm | Architectural graphic standards (ADA / Commercial reception desk ergonomics) |
| receptionist working desk | Ergonomic seated/standing desk surface | 1680–1720 x 480–500 x 25 mm at Z = 740–750 mm | BIFMA G1 / EN 527 Office & Reception Worksurfaces |
| transaction privacy riser | Visual shield between client and register | 300 mm riser height (Z = 750 to 1050 mm) | Commercial point-of-sale privacy standards |
| POS terminal recess bay | Flush credit card payment terminal tray | 240 x 180 x 15 mm tray with angled terminal mount | Retail POS hardware mounting standards |
| LED kickplate plinth | Recessed floor base with indirect lighting | 1720 x 680 x 50 mm plinth set back 40 mm | Commercial hospitality interior architectural lighting standards |

## Bounds & Stats
- `STD_reception_desk__fluted_timber`: 1800.0 x 768.0 x 1049.5 mm, **7,692 tris**
- `STD_reception_desk__calacatta_monolith`: 1820.0 x 751.0 x 1102.8 mm, **2,068 tris**
- `STD_reception_desk__minimal_concrete`: 1800.0 x 724.0 x 1044.0 mm, **2,260 tris**
- Total combined triangles across all 3 variants: **12,020 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~10.3 s / frame** (Total 3-view contact sheet 30.29 s).

## Variants
1. `fluted_timber`:
   - Curved semicircular front facade wrapped in 36 vertical natural oak half-round fluted slats (`natural_fluted_oak`).
   - Pure white engineered quartz transaction shelf (`white_quartz_counter`, 1800 x 280 x 25 mm) with pencil edge.
   - Recessed base plinth with warm 2700K indirect LED halo kickplate glow (`led_kickplate_warm`).
   - Internal natural oak receptionist desk with cable pass-through grommet, lockable cashier register drawer with brass pull, and CPU storage shelf.
2. `calacatta_monolith`:
   - Monolithic faceted Calacatta marble counter body (`calacatta_monolith_marble`) with dramatic angled corner planes.
   - Continuous horizontal brushed champagne bronze shadow reveal accent groove (`bronze_reveal_accent`) separating upper transaction block from lower pedestal.
   - Ergonomic flush-recessed POS payment terminal bay with angled credit card terminal display (`pos_terminal_screen`).
   - Matte black interior receptionist storage with dual lockable cash drawers and bronze pulls.
3. `minimal_concrete`:
   - Cast architectural micro-cement / polished concrete monolithic shell (`concrete_micro_cement`).
   - Floating matte black cantilevered steel transaction riser shelf (`steel_black_matte`) supported on 4 cylindrical steel standoffs.
   - Rich warm American walnut interior cabinetry (`warm_walnut_cabinetry`) with push-to-open flush doors, wire management raceway, and cashier power socket plate.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (client stands at `-Y` facing transaction counter, receptionist stands/sits at `+Y`).

## Materials
- Surfaces & Countertops: `white_quartz_counter` (#F6F6F3, rough 0.10, coat 0.8), `calacatta_monolith_marble` (#F2F1ED, rough 0.10, coat 0.8), `concrete_micro_cement` (#9E9FA1, rough 0.55), `steel_black_matte` (#1B1C1E)
- Cabinetry & Woods: `natural_fluted_oak` (#8C6B46, rough 0.42), `warm_walnut_cabinetry` (#463324, rough 0.45)
- Metals: `bronze_reveal_accent` (#A68050, metal 1.0, rough 0.25), `brass_hardware` (#C8A563, metal 1.0), `stainless`, `chrome`
- Lighting & Displays: `led_kickplate_warm` (2700K, emis 10.0), `pos_terminal_screen` (#08090A, coat 1.0)

## Sources
- Gamma & Bross Spa & Salon Reception Counters (Elegance / Shell / Desk collections) — https://www.gammabross.com
- Takara Belmont Front Desk & Cashier Furniture Guidelines — https://www.takarabelmont.com
- REM UK Salon Reception Desks Technical Data — https://www.rem.co.uk
- ADA Standards for Accessible Design / ANSI A117.1 Section 904 (Check-out aisles & transaction counters).
