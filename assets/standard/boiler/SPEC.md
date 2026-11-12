# boiler · v1 (12 Nov 2026)

Commercial fuel-fired hot water boiler (comparison "regular way" centralized heating and domestic hot water generation for hotels, hospitals, and commercial spas).
Represents the legacy alternative to AVITOR: large centralized combustion boiler with fuel piping, flue gas chimney exhaust, heavy flanged hydronic headers, ASME safety relief valves, and electrical control console.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/boiler/build.py`

## Dimensions (metres in the file)
| component | specification | dimensions | source |
|---|---|---|---|
| boiler vessel | Insulated cylindrical shell with end rings | Ø720 mm diameter x 1,250 mm length (R = 0.360 m) | Viessmann Vitoplex 100 / Thermax 120 kW commercial hot water boilers |
| skid frame | Structural steel channel base with cross-members | 760 x 1,350 x 90 mm (W x L x H) + rubber footpads | Heavy machinery mounting skid profile |
| overall envelope | Complete boiler with burner and flue | 0.820 x 1.450 x 1.420 m (W x D x H) | Factory package boiler footprint |
| flue chimney | Insulated stainless steel exhaust duct | Ø250 mm diameter, 450 mm vertical rise | EN 13384 / BS 5410 commercial flue sizing |
| HW supply header | 2-1/2" flanged departure + cast gate valve | Ø75 mm pipe, 150 mm flange, red spoke wheel | ASME B16.5 Class 150 flanged connections |
| safety relief valve | 1" ASME brass safety valve + drain pipe | Set to 4 bar, Ø28 mm downward copper discharge | ASME Section IV safety relief requirements |
| return header | 2" flanged return water inlet header | Ø60 mm pipe, 140 mm flange at rear | Low-temperature return connection |
| gas burner | Modulating forced-draft gas burner (Riello class) | 240 x 280 x 260 mm body + yellow gas train | Riello RS 28–38 gas burner specifications |
| diesel burner | Light oil burner with fuel pump & filter | 230 x 260 x 240 mm body + twin braided hoses | Riello Gulliver / Baltur light oil burners |

Bounds:
- `STD_boiler__gas`: 0.820 x 1.450 x 1.420 m
- `STD_boiler__diesel`: 0.820 x 1.450 x 1.420 m

## Variants
- `STD_boiler__gas`: Natural gas-fired boiler package with aluminium blower housing, top burner control box, yellow gas pipe train, dual safety shut-off solenoid valves, gas pressure regulator, gas gauge, and manual cock.
- `STD_boiler__diesel`: Light oil / diesel-fired package with red burner housing, fuel pump, twin braided stainless supply/return jumper hoses, and transparent inline fuel filter.

## Origin, orientation, ports
- **Origin:** Floor centre `(0, 0, 0)` per variant.
- **Front:** Faces `-Y` into the plant room (burner front facing camera).
- **Ports (departure local -Z):**
  - `PORT_hw_supply_1`: Top flanged departure `(0, -0.150, 1.300)`, local -Z pointing `+Z` (up).
  - `PORT_hw_return_1`: Rear flanged return `(0, 0.650, 0.500)`, local -Z pointing `+Y` (out the back).
  - `PORT_drain_1`: Safety valve blowdown discharge, local -Z pointing `-Z` (down).

## Materials
- Outer jacket: `boiler_jacket_blue` (`#0C4E9B`, rough 0.35, noise 0.06)
- End castings: `boiler_cast_dark` (`#2B2D30`, rough 0.45)
- Burners: `burner_cast_alu` (gas), `burner_cover_red` (diesel)
- Gas train: `gas_pipe_yellow` (`#F2B800`, rough 0.35)
- Flue chimney: `flue_stainless` (metallic 1.0, rough 0.22)
- Valves: `valve_handwheel_red` (`#C41E24`), `brass`, `cast_dark`
- Skid: `skid_channel_steel` (metallic 0.7, rough 0.42), `rubber`

## Stats
- Triangles: ~48k (gas) and ~44k (diesel). Budget: 80k.

## Sources
- ASME Boiler and Pressure Vessel Code, Section IV: Rules for Construction of Heating Boilers.
- EN 303-1: Heating boilers - Part 1: Heating boilers with forced draught burners - Terminology, general requirements, testing and marking.
- Viessmann Vitoplex 100 commercial heating boiler technical data sheet (100–150 kW capacity, shell dimensions Ø700–750 mm) — https://www.viessmann.co.uk
- Thermax Commercial Heating Boilers (hot water generator models and skid dimensions) — https://www.thermaxglobal.com
- Riello Burners Technical Guide: RS / RL series modulating gas and light oil burners — https://www.rielloburners.co.uk

