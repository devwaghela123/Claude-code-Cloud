# forklift · v1 (12 Nov 2026)

Industrial material handling electric and counterbalanced warehouse forklifts and reach trucks. Asset #60 in the AVITOR Standard Kit (Film 04: Factory Pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/forklift/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| standard 3t electric forklift | 4-wheel counterbalanced warehouse forklift | 1340.0 x 3445.0 x 2380.0 mm (fork length 1150 mm) | Toyota Traigo 80 / Linde E30 |
| compact 3-wheel truck | 1.5-ton narrow-aisle electric truck | 1122.0 x 2975.0 x 2200.0 mm | Jungheinrich EFG 216 / Crown SC Series |
| stand-up reach truck | Pantograph reach truck with forward outriggers | 1150.0 x 2880.0 x 2322.5 mm | Crown RR 5700 / Raymond 7000 Series |
| standard forged forks | ISO 2328 Class II / III solid steel forks | 100 x 45 x 1150 mm blade | ISO 2330 Fork-Lift Trucks — Fork Arms |
| ROPS overhead guard | Roll-Over / Falling Object Protective Structure | Standard clearance 2200–2350 mm | ANSI/ITSDF B56.1 / ISO 6055 Standards |

## Bounds & Stats
- `STD_forklift__standard_warehouse_3t`: 1340.0 x 3445.0 x 2380.0 mm, **18,208 tris**
- `STD_forklift__compact_3wheel_electric`: 1122.0 x 2975.0 x 2200.0 mm, **7,872 tris**
- `STD_forklift__reach_truck_pantograph`: 1150.0 x 2880.0 x 2322.5 mm, **6,720 tris**
- Total combined triangles across all 3 variants: **32,800 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~32.7 s / frame** (Total 3-view contact sheet 98.15 s).

## Variants
1. `standard_warehouse_3t`:
   - 3-ton electric 4-wheel counterbalanced forklift in high-visibility safety orange (`forklift_paint_orange`) and dark chassis steel.
   - Heavy rounded cast iron rear counterweight with integrated tow hitch pin and recessed LED taillight/reverselight clusters.
   - Front drive axle with solid rubber cushion tires (Ø530 x 180 mm) and rear steer axle (Ø410 x 150 mm).
   - Duplex mast (2200 mm lowered height) with dual hydraulic lift cylinders, lift chains, and 1000 mm wide fork carriage with load backrest safety grid.
   - Pair of heavy forged steel forks (1150 mm blade).
   - ROPS 4-post tubular safety canopy with clear tinted Lexan rain roof sheet, flashing amber safety strobe beacon, and front twin LED worklights.
   - Full suspension operator seat with armrests, steering console with digital LCD dash, spinner knob steering wheel, and hydraulic control levers.
2. `compact_3wheel_electric`:
   - 1.5-ton compact 3-wheel electric warehouse truck in safety yellow (`forklift_paint_yellow`).
   - Dual front-wheel electric drive with single rear dual-wheel steer caster pod in rotating turntable.
   - Triplex free-lift mast with center full-free-lift hydraulic piston and integrated hydraulic side-shift fork carriage.
   - Rear blue safety floor spotlight projecting an optical safety spot onto the warehouse floor.
   - Operator seat with right-hand fingertip mini-lever hydraulic armrest.
3. `reach_truck_pantograph`:
   - Industrial stand-up pantograph reach truck in safety red (`forklift_paint_red`) and dark steel.
   - Forward outrigger base legs with tandem heavy polyurethane load wheels.
   - Articulating scissor pantograph reach mechanism extending the fork carriage forward into racking.
   - Stand-on operator compartment with cushioned backrest, dead-man rubber floor pedal, and multi-function control joystick.
   - High-visibility angled safety roof grid providing unobstructed upward visibility for high-bay racking operations.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level. Front faces `-Y` (forks project into `-Y`).

## Materials
- Paint & Metals: `forklift_paint_orange` (#E65300, rough 0.28), `forklift_paint_yellow` (#F2B400, rough 0.28), `forklift_paint_red` (#CC1818, rough 0.28), `forklift_chassis_dark` (#25272A), `counterweight_cast_iron` (#1E2023), `mast_channel_steel` (#2C2E33, metal 0.92), `fork_steel_forged` (#383B3F, metal 0.88), `chrome`
- Running Gear: `rubber_tire_solid` (#161718, rough 0.65), `polyurethane_wheel_amber` (#C87D25, rough 0.35)
- Operator & Lighting: `seat_vinyl_black` (#1E1F21), `lexan_safety_roof` (trans 0.88, rough 0.04), `strobe_amber_active` (emis 18.0), `blue_safety_spotlight` (emis 20.0), `worklight_led_bright` (emis 16.0), `dash_display_active` (emis 8.0)

## Sources
- Toyota Material Handling Traigo 80 Series Specifications — https://www.toyota-forklifts.eu
- Linde Material Handling E20–E35 Series Counterbalanced Trucks — https://www.linde-mh.com
- Crown Equipment RR 5700 Series Reach Truck Specifications — https://www.crown.com
- ISO 5053-1: Industrial Trucks — Terminology and Classification
- ANSI/ITSDF B56.1: Safety Standard for Low Lift and High Lift Trucks
