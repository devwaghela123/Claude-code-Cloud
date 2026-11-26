# conveyor · v1 (12 Nov 2026)

Industrial modular belt conveyors, gravity roller beds, and modular plastic link chain conveyors. Asset #61 in the AVITOR Standard Kit (Film 04: Factory Pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/conveyor/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| motorized belt conveyor | 4.0 m modular slider-bed belt conveyor | 4200.0 x 1220.0 x 1167.0 mm (belt W: 600 mm, top-of-belt: 850 mm) | Dorner 2200 Series / Hytrol TA Slider Bed |
| gravity roller bed | 3.0 m unpowered gravity roller conveyor | 3085.6 x 679.2 x 1112.7 mm (3° slope, roller W: 580 mm) | Interroll Heavy Duty Roller Conveyors / Ultimation |
| modular plastic chain | 3.5 m sanitary open-frame link chain conveyor | 3580.0 x 942.5 x 960.0 mm (belt W: 600 mm) | Intralox Series 800 Flush Grid / FlexLink X85 |
| precision steel rollers | Zinc-plated steel rollers with spring hex shafts | Ø50 mm at 75 mm pitch | DIN 15207 Continuous Handling Equipment |
| conveyor gearmotor | SEW-Eurodrive right-angle helical bevel gearmotor | 0.75–1.5 kW, shaft-mounted with torque arm | SEW-Eurodrive K-Series Specifications |

## Bounds & Stats
- `STD_conveyor__motorized_belt_conveyor`: 4200.0 x 1220.0 x 1167.0 mm, **7,824 tris**
- `STD_conveyor__gravity_roller_bed`: 3085.6 x 679.2 x 1112.7 mm, **22,580 tris**
- `STD_conveyor__modular_plastic_chain`: 3580.0 x 942.5 x 960.0 mm, **10,660 tris**
- Total combined triangles across all 3 variants: **41,064 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~10.9 s / frame** (Total 3-view contact sheet 32.79 s).

## Variants
1. `motorized_belt_conveyor`:
   - 4.0 m modular slider-bed belt conveyor with formed steel side channels in galvanized finish (`steel_galv_channel`).
   - Continuous black textured PVC grip belt (`conveyor_belt_pvc_black`) running over crowned head drive and tail take-up tension pulleys.
   - Shaft-mounted SEW Eurodrive right-angle gearmotor in machine blue enamel (`conveyor_gearmotor_blue`) with torque arm bracket and terminal box.
   - Emergency pull-cord safety cable with red pull wire (`estop_pullcord_red`) running the full 4.0 m length with tension switches.
   - 3 telescoping H-frame support leg sets with threaded leveling machine footpads.
   - Stamped kraft shipping cartons traveling along the conveyor.
2. `gravity_roller_bed`:
   - 3.0 m unpowered gravity roller conveyor sloped at a 3° gradient for parcel conveyance.
   - Structural channel side frames in industrial green enamel (`conveyor_frame_green`).
   - Array of precision zinc-plated steel rollers (`steel_roller_zinc_plated`, Ø50 mm at 75 mm centers) with spring-retained hex shafts.
   - Drop-in discharge end stop plate.
   - Tubular tripod support stands with adjustable height clamps and floor pads.
   - Blue industrial plastic Euro tote container.
3. `modular_plastic_chain`:
   - 3.5 m sanitary open-frame conveyor for food and pharmaceutical packaging.
   - Interlocking blue acetal modular plastic flush-grid chain belt (`modular_belt_acetal_blue`).
   - Open washdown 304 stainless steel frame (`stainless_sanitary_open_frame`) with tubular cross-members.
   - Adjustable low-friction white UHMWPE side guide rails with quick-clamp hand knobs.
   - Direct-drive washdown stainless steel inverter motor (`motor_washdown_stainless`).
   - Stainless tubular H-legs with hygienic sealed round leveling feet.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level. Conveyor axis along `X`, front faces `-Y`.

## Materials
- Belts & Rollers: `conveyor_belt_pvc_black` (#1A1C1E, rough 0.55), `modular_belt_acetal_blue` (#1565C0, rough 0.35), `steel_roller_zinc_plated` (#BFC4C8, metal 0.95, rough 0.22)
- Framework: `steel_galv_channel` (#A8ADB2, metal 0.9), `stainless_sanitary_open_frame` (#D4D8DC, metal 1.0, rough 0.20), `conveyor_frame_green` (#2E6A42, rough 0.38)
- Drive & Electrics: `conveyor_gearmotor_blue` (#194F86, rough 0.32), `motor_washdown_stainless` (#DCE0E4, metal 1.0), `estop_pullcord_red` (#D01818), `uhmwpe_guide_rail_white` (#ECEFF1)
- Goods: `conveyor_carton_kraft` (#A88358), `plastic_tote_container_blue` (#0D47A1)

## Sources
- CEMA (Conveyor Equipment Manufacturers Association) Standards
- Dorner 2200 Series Modular Belt Conveyor Specifications — https://www.dornerconveyors.com
- Hytrol TA Slider Bed Belt Conveyor Technical Manual — https://www.hytrol.com
- Interroll Industrial Roller Conveyor Engineering Guidelines — https://www.interroll.com
- Intralox Modular Plastic Belting Design Guide — https://www.intralox.com
