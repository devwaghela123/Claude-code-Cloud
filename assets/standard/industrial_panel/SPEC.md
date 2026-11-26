# industrial_panel · v1 (12 Nov 2026)

Industrial Motor Control Center (MCC), SCADA/PLC automation rack, and NEMA 4X distribution board. Asset #65 in the AVITOR Standard Kit (Factory Pack / Film 04).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/industrial_panel/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| Form 4b floor MCC | 3-tier compartmentalized Motor Control Center | 2400 x 677 x 2070 mm | IEC 61439-2 Form 4b / Siemens Sivacon S8 |
| SCADA/PLC automation rack | Dual-door automation cabinet with 15" HMI & beacon | 1800 x 655 x 2303 mm (with tower) | Rittal VX25 / Schneider Spacial SF |
| wall distribution board | NEMA 4X / IP66 stainless 3-point latch distribution panel | 1100 x 330 x 1243 mm | Eldon / nVent HOFFMAN Stainless Wall-Mount |
| MCC cubicle tier | Withdrawable/segregated motor starter compartment | 560 x 600 x 460 mm each (9 cubicles) | IEC 61439-2 Internal Separation Standards |
| main ACB incomer | 1600A 4-pole drawout air circuit breaker with racking handle | 560 x 600 x 950 mm cubicle | Schneider MasterPact MTZ / ABB Emax 2 |
| rotary isolator handle | Door-interlocked padlocked rotary disconnect handle | Ø80 mm yellow escutcheon, red lever | Kraus & Naimer / ABB OT Disconnectors |
| 15" industrial HMI | 16:9 widescreen capacitive touchscreen operator interface | 420 x 270 x 25 mm bezel, 15.6" display | Siemens SIMATIC HMI Comfort TP1500 |
| LED signal tower | 3-tier stacked LED beacon (Red, Amber, Green) | Ø64 x 250 mm tower on 120 mm stem | Werma KombiSIGN 71 / Schneider Harmony |
| S7-1500 PLC rack | Modular programmable logic controller on DIN rail | CPU 1516 + 6 I/O modules, 24V PSU | Siemens SIMATIC S7-1500 System Manual |
| main MCCB breaker | 250A 4-pole moulded case circuit breaker with toggle | 180 x 90 x 220 mm | Schneider Compact NSX / ABB Tmax XT |
| miniature circuit breaker | Single-pole & three-pole DIN-rail MCB modules | 55 x 70 x 110 mm, 24 circuits total | ABB System pro M compact / Schneider Acti9 |

## Bounds & Stats
- `STD_industrial_panel__form_4b_floor_mcc`: 2400.0 x 677.0 x 2070.0 mm, **17,112 tris**
- `STD_industrial_panel__scada_plc_automation_rack`: 1800.0 x 655.0 x 2302.5 mm, **8,088 tris**
- `STD_industrial_panel__wall_mount_distribution_board`: 1100.0 x 330.0 x 1242.5 mm, **13,580 tris**
- Total combined triangles across all 3 variants: **38,780 tris** (Strictly within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~12 s / frame** (Total 3-view contact sheet 36.63 s).
- Blend file size: **204 KB** (Compressed, well below 25 MB limit).
- GLB file size: **801 KB** (Well below 20 MB limit).

## Variants
1. `form_4b_floor_mcc`:
   - Industrial floor-standing low-voltage Motor Control Center compliant with IEC 61439-2 Form 4b internal segregation standards.
   - Finished in textured RAL 7032 flint grey/beige powder coat (`mcc_powder_ral7032`, #B4B8B0) on 100 mm black welded steel plinth.
   - Top busbar chamber with bolted inspection cover and yellow 415V Danger triangular warning hazard plaques.
   - Left Incomer Column (X = -0.90 m): 1600A Air Circuit Breaker (ACB) racking mechanism, operating handle, multifunction digital power meter with green LED telemetry, and R-Y-B phase pilot lights.
   - 3 Feeder Columns (9 segregated starter cubicles): Each motor compartment features a padlocked door-interlocked rotary isolator handle (red lever on yellow escutcheon), digital motor protection relay display, start (green) and stop (red) pushbuttons, and run (green), trip (red), fault (amber) pilot indicator lights.
   - Bottom cable marshalling and gland plate chamber.

2. `scada_plc_automation_rack`:
   - Dual-door industrial automation and process control cabinet (Rittal VX25 style) in RAL 7035 light grey (`automation_ral7035`, #C8CCCE) on 100 mm black steel plinth.
   - Left Door: Flush-mounted 15.6" industrial widescreen capacitive color touchscreen HMI with SCADA graphical user interface, mushroom-head emergency stop button with yellow safety guard collar, and keyed selector switches.
   - Right Door: Large smoked transparent polycarbonate inspection window (`polycarbonate_smoked`) providing full visibility into the interior PLC equipment.
   - Top 3-Color Stacked LED Beacon Signal Tower: Red (alarm/stop), Amber (warning/standby), and Green (normal running) signal tiers mounted on a black riser stem.
   - Ventilation louvers with intake filter fan at bottom and exhaust at top.
   - Visible Internal Automation Hardware: Heavy zinc-plated DIN rails supporting a Siemens SIMATIC S7-1500 PLC rack (CPU 1516 with display and 6 digital/analog I/O slices), Siemens SITOP 24V DC 20A power supply, slotted grey PVC wiring ducts, and bottom terminal block strip.

3. `wall_mount_distribution_board`:
   - Heavy-duty wall-mounted NEMA 4X / IP66 watertight and dust-tight distribution board in 316 brushed stainless steel (`stainless_nema4x_316`, #D5D8DC).
   - 4 heavy external stainless wall-mounting brackets with M12 masonry anchor bolts.
   - Gasketed stainless door with continuous left-side piano hinge and 3-point keylockable comfort turn-handle.
   - Internal Dead-Front Layout: 250A 4-pole main Moulded Case Circuit Breaker (MCCB) with red operating toggle, two DIN-rail rows of 12 miniature circuit breakers (MCBs) protected behind hinged smoked transparent polycarbonate escutcheon flaps, laser-engraved phenolic circuit directory card, and bottom brass cable glands for armored SWA cables.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre.
- **Orientation:** Front (operator door side) faces `-Y`.
- **Standards Compliance:**
  - IEC 61439-1 / IEC 61439-2: Low-voltage switchgear and controlgear assemblies.
  - NEMA 4X / IP66: Enclosures for electrical equipment.
  - NFPA 79: Electrical Standard for Industrial Machinery.

## Materials
- Enclosures & Metals: `mcc_powder_ral7032` (#B4B8B0, rough 0.38), `automation_ral7035` (#C8CCCE, rough 0.35), `stainless_nema4x_316` (#D5D8DC, metal 1.0, rough 0.15), `plinth_matte_black` (#1E2022), `galvanized`, `chrome`, `copper`.
- Switchgear Controls: `isolator_handle_red` (#D32F2F), `isolator_escutcheon_yellow` (#FBC02D), `pushbutton_start_green` (#2E7D32), `pushbutton_stop_red` (#C62828).
- Displays & Indicators: `digital_meter_led` (emissive green), `pilot_lamp_run_green`, `pilot_lamp_trip_red`, `pilot_lamp_fault_amber`, `beacon_signal_red`, `beacon_signal_amber`, `beacon_signal_green`, `hmi_touchscreen_glass`, `hmi_ui_scada` (emissive cyan/blue).
- Automation & Windows: `plc_s7_dark_grey` (#25282D), `plc_siemens_petrol` (#00646E), `slotted_cable_duct_grey` (#4A525A), `polycarbonate_smoked` (translucent dark), `hazard_warning_yellow` (#FBC02D).

## Sources
- IEC 61439-2: Power switchgear and controlgear assemblies (Form 4b Design) — https://www.iec.ch
- Rittal VX25 Large Enclosure System Technical Specifications — https://www.rittal.com
- Siemens SIVACON S8 Low-Voltage Power Distribution Boards — https://www.siemens.com
- Siemens SIMATIC S7-1500 / ET 200MP Automation System — https://www.siemens.com
- nVent HOFFMAN / Eldon Stainless Steel Wall-Mount Enclosures (NEMA 4X / IP66) — https://hoffman.nvent.com
- Schneider Electric MasterPact MTZ & Compact NSX Circuit Breakers — https://www.se.com
