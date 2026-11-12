# shower_set · v1 (12 Nov 2026)

Commercial spa & locker shower assembly with thermostatic mixer, showerhead, and body jets. Asset #41 in the AVITOR Standard Kit (Tier 4: Salon / Spa / Gym pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/shower_set/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| luxury ceiling rain set | Flush ceiling rain shower with body jets | 400 x 500 x 2204 mm | Hansgrohe Raindance / Axor ShowerSolutions |
| modern gooseneck column | Matte black exposed shower column | 350 x 568 x 1393 mm (Z = 0.73 to 2.12 m) | Dornbracht MEM / Kohler Statement |
| communal locker panel | Vandal-resistant stainless steel panel | 220 x 145 x 1100 mm (Z = 0.95 to 2.05 m) | Franke Commercial / Delabie Security Showers |
| ceiling rain head | 400x400 mm flush ceiling shower plate | 400 x 400 x 8 mm plate, 25-nozzle silicone grid | Axor 400 Overhead Shower Specifications |
| round rain showerhead | Ultra-thin round rain disc | Ø300 x 8 mm disc, 42 silicone nozzles | Hansgrohe Raindance S 300 Air |
| thermostatic valve trim | Dual-knob thermostatic mixer plate | 140 x 10 x 280 mm escutcheon, Ø44 mm knobs | Commercial thermostatic mixing valve standards |
| shelf mixer body | Thermostatic console with glass shelf | 320 x 120 x 45 mm body with tempered glass inset | European luxury bathroom fittings standards |
| tamper-proof panel | 1.5 mm 316 stainless security panel | 220 x 75 x 1100 mm, Torx security fasteners | Public aquatic & institutional facility standards |
| push-button timed valve | Hydraulic self-closing metering cartridge | Ø44 mm push button, 30-second flow cycle | Delabie / PRESTO Commercial timed flow valves |

## Bounds & Stats
- `STD_shower_set__luxury_ceiling_rain`: 400.0 x 500.0 x 2204.0 mm, **8,360 tris**
- `STD_shower_set__modern_matte_black`: 350.0 x 567.5 x 1393.2 mm, **9,048 tris**
- `STD_shower_set__communal_locker`: 220.0 x 145.4 x 1100.0 mm, **2,916 tris**
- Total combined triangles across all 3 variants: **20,324 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~7.8 s / frame** (Total 3-view contact sheet 23.45 s).

## Variants
1. `luxury_ceiling_rain`:
   - 400 x 400 mm flush ceiling-mounted square rain shower plate in brushed champagne brass (`brass_champagne_brushed`) with 25 silicone anti-limescale spray nozzles.
   - Wall-mounted vertical rectangular thermostatic trim escutcheon (140 x 280 mm) with dual knurled rotary control knobs (top 2-way diverter, bottom 38°C safety thermostatic mixer).
   - Handheld rectangular brass spray wand on wall elbow bracket with silicone face nozzles and flexible metallic spiral hose in natural parabolic droop.
   - 3 flush rectangular hydrotherapy body spray jets (90 x 90 mm) vertically aligned along wall height (Z = 1.150, 1.380, 1.610 m).
   - Brushed brass square floor shower drain frame and slotted strainer grate at floor level.
2. `modern_matte_black`:
   - Thermostatic shelf mixer console in architectural matte black (`sanitary_matte_black`) with integrated tempered black glass top toiletries shelf (320 x 120 mm).
   - Dual push-button diverter toggles on front panel and right-hand knurled rotary temperature control dial.
   - Vertical riser column (Ø24 mm) rising to 2.12 m with forward gooseneck overhead arm (reach 380 mm).
   - Slim round rain showerhead (Ø300 mm x 8 mm ultra-thin disc) featuring 42 concentric silicone spray nozzles.
   - Cylindrical modern matte black hand shower wand mounted on vertical riser slider clamp with smooth matte black flexible hose.
3. `communal_locker`:
   - Heavy-duty tamper-proof 316 brushed stainless steel panel body (`stainless_commercial_316`, 220 x 75 x 1100 mm) with 6 perimeter security Torx fasteners.
   - Vandal-resistant solid conical fixed showerhead angled downward at 25° with heavy spray rose face plate.
   - Commercial hydraulic self-closing push-button timed flow valve (30-second metered water conservation cycle).
   - Integrated welded heavy stainless steel soap dish with 3 drainage slots.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against wall (wall is at `Y = 0`, fixture projects into `-Y`, user faces `+Y` towards controls, showerhead sprays face `-Y` and downward).
- **Ports:**
   - `PORT_water_hot_1`: Hot water supply inlet.
   - `PORT_water_cold_1`: Cold water supply inlet.
   - `PORT_water_premixed_1`: Pre-tempered water inlet (communal variant).
   - `PORT_drain_1`: Floor drain connection point at `(0, -0.300, 0.0)`.

## Materials
- Metals & Finishes: `brass_champagne_brushed` (#C5A265, metal 1.0, rough 0.22), `sanitary_matte_black` (#1E1F21, rough 0.40), `stainless_commercial_316` (#D2D6DA, metal 1.0, rough 0.18), `chrome` (metal 1.0, rough 0.05), `hose_metallic_spiral` (metal 0.85, rough 0.30)
- Functional Elements: `silicone_nozzles` (#888C90, rough 0.60), `glass_shelf_black` (#0C0D0E, rough 0.04, coat 1.0)

## Sources
- Hansgrohe Raindance Shower Systems & Overhead Showers — https://www.hansgrohe.com
- AXOR ShowerSolutions & Concealed Thermostatic Modules — https://www.axor-design.com
- Dornbracht MEM & Big Rain Spa Experience Modules — https://www.dornbracht.com
- Franke Commercial Stainless Steel Shower Panels — https://www.franke.com
- Delabie Commercial Water Controls & Tamper-Proof Vandal-Resistant Showers — https://www.delabie.com
