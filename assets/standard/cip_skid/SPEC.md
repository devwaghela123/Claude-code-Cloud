# cip_skid · v1 (12 Nov 2026)

Industrial Clean-In-Place (CIP) automated skid systems for food, beverage, dairy, and pharmaceutical manufacturing facilities. Asset #58 in the AVITOR Standard Kit (Film 04: Factory Pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/cip_skid/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| automated 3-tank skid | Caustic + Acid + Rinse 3-tank skid with PHE & HMI | 3200.0 x 1320.0 x 1950.0 mm | Alfa Laval CIP Systems / SPX Flow |
| compact dual-tank skid | Mobile 2-tank wash & rinse with shrouded pump | 2300.0 x 1245.0 x 1855.0 mm | Tetra Pak CIP Unit / Central Ohio Fabrication |
| central pharma skid | ASME BPE electropolished WFI & final clean skid | 3100.0 x 1330.0 x 2060.0 mm | Suncombe / Steridose Biopharma Skids |
| insulated CIP tanks | Vertical insulated stainless vessels with dished heads | Ø720–750 mm x 1800 mm H | 3-A Sanitary Standards for CIP Systems |
| sanitary centrifugal pumps | Food/pharma centrifugal transfer & return pumps | Flow 15–30 m³/h, head 35–50 m | Fristam FPX / Alfa Laval LKH Series |
| plate heat exchanger | Industrial multi-plate sanitary heating exchanger | 350 x 500 x 850 mm | Alfa Laval FrontLine / BaseLine Series |

## Bounds & Stats
- `STD_cip_skid__automated_3tank`: 3200.0 x 1320.0 x 1950.0 mm, **22,636 tris**
- `STD_cip_skid__compact_dual_tank`: 2300.0 x 1245.0 x 1855.0 mm, **9,500 tris**
- `STD_cip_skid__central_pharma_skid`: 3100.0 x 1330.0 x 2060.0 mm, **16,536 tris**
- Total combined triangles across all 3 variants: **48,672 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~30.6 s / frame** (Total 3-view contact sheet 91.81 s).

## Variants
1. `automated_3tank`:
   - 3200 x 1320 x 1950 mm heavy-duty 304 stainless box-tube base frame on 6 vibration-damping leveling machine feet.
   - Three vertical insulated stainless tanks (Caustic Wash, Acid Wash, Fresh Rinse) with top inspection manways, air breather vents, and bottom drains.
   - Dual sanitary centrifugal pumps (Supply Pump & Return Scavenge Pump) with industrial blue enamel drive motors.
   - Front multi-plate stainless heat exchanger (PHE) with corrugated plate pack, heavy end pressure plates, and clamping tie-bolts.
   - Sanitary stainless piping manifold with 6 pneumatic butterfly valve actuators and yellow indicator domes.
   - Electromagnetic flowmeter with digital LCD transmitter display.
   - NEMA 4X / IP66 stainless control cabinet with 12" active touchscreen HMI, red emergency stop mushroom button, and 3-color industrial beacon light tower (green/amber/red).
2. `compact_dual_tank`:
   - Compact 2300 x 1245 x 1855 mm mobile skid on 4 heavy polyurethane swivel caster wheels with foot brakes.
   - Two vertical insulated tanks (Alkaline wash + Final rinse) with immersion heating element flange and terminal box.
   - Single high-pressure sanitary wash pump enclosed in a polished stainless washdown protective shroud.
   - Pedestal-mounted compact stainless touchscreen HMI console with status signal light.
   - Compact crossover piping and pneumatic actuator matrix.
3. `central_pharma_skid`:
   - 3100 x 1330 x 2060 mm high-purity ASME BPE compliant pharmaceutical CIP skid in mirror electropolished 316L stainless steel (Ra < 0.4 µm).
   - Dual insulated tanks (Water For Injection / WFI tank + Final Clean tank) with 0.22 µm hydrophobic sterile vent filters.
   - ASME BPE orbital-welded header lines with 6 sanitary zero-deadleg diaphragm valves featuring cleanroom white/stainless actuator domes.
   - Sanitary double-tube-sheet (DTS) shell-and-tube heat exchanger.
   - Dual cleanroom shrouded centrifugal pumps with seal-quench fluid barrier pots for double mechanical seals.
   - Flush cleanroom stainless control enclosure with 21 CFR Part 11 compliant audit trail touchscreen and circular paperless chart recorder display.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level. Front faces `-Y`.
- **Ports:**
   - `PORT_cip_supply_header`: Main CIP supply header connection to plant distribution loop.
   - `PORT_cip_return_header`: Main CIP return header connection.

## Materials
- Sanitary Stainless: `stainless_304_skid` (#D2D6DA, metal 1.0, rough 0.22), `stainless_316L_pharma` (#E8ECF0, metal 1.0, rough 0.06), `stainless_tank_insulation` (#DCE0E4)
- Drive Motors & Valves: `pump_motor_blue` (#16528E, rough 0.32), `valve_actuator_silver` (#BFC4C8, metal 0.9), `valve_actuator_pharma_white` (#E8EBEF), `cast_machine_frame` (#282A2E)
- Controls & Automation: `hmi_touchscreen_active` (emis 10.0), `flowmeter_display` (emis 8.0), `beacon_green` (emis 18.0), `beacon_amber` (emis 18.0), `beacon_red` (emis 18.0), `estop_mushroom_red` (#CC1414)

## Sources
- Alfa Laval Automated CIP Systems — https://www.alfalaval.com
- SPX Flow / APV Clean-In-Place Engineering Guidelines — https://www.spxflow.com
- ASME BPE (Bioprocessing Equipment) Standard
- 3-A Sanitary Standards for CIP Systems (Standard 605-05)
- ISPE Baseline Guide: Water and Steam Systems / Commissioning and Qualification
