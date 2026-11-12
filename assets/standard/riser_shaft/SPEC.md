# riser_shaft · v1 (12 Nov 2026)

Multi-story MEP service riser with cutaway architectural visualization. Asset #25 in the AVITOR Standard Kit (Tier 3: Installation & Building Fabric).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/riser_shaft/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| commercial riser module | 2-story commercial MEP shaft with cutaway | 1330 x 830 x 2800 mm (opening 920x500 mm) | ASHRAE Handbook HVAC Systems / NBC 2016 Part 8 |
| residential compact module | 2-story residential acoustic shaft module | 1230 x 780 x 2800 mm (opening 820x460 mm) | NBC 2016 Part 8 / CIBSE Guide B Water Services |
| industrial heavy module | Large-bore flanged industrial service riser | 1430 x 880 x 2800 mm (opening 1000x550 mm) | Industrial Piping Standards / ASME B31.3 / B16.5 |
| concrete floor slabs | Structural intermediate & floor slabs | 150 mm slab thickness, cast opening upstand | IS 456 Plain and Reinforced Concrete Code |
| chilled water headers | DN80 (3") seamless steel with 25 mm foam | OD 139 mm insulated jacket (blue cladding) | BS EN 10255 / Armacell Armaflex Insulation |
| hot water headers | DN50 (2") seamless steel with 20 mm foam | OD 100 mm insulated jacket (red cladding) | BS EN 10255 / Armacell Class O Nitrile Foam |
| UPVC drainage stack | SWR soil and waste vertical stack | Ø110 mm x 3.2 mm wall / Ø160 mm heavy | IS 13592 / EN 1329 UPVC Drainage Systems |
| firestop collars | Intumescent steel firestop penetration collars | Ø100-160 mm x 65 mm (red housing, intumescent) | Hilti CFS-C P / CP 643N Firestop Collar Specs |
| electrical busway | 800A sandwich copper busbar trunking | 140 x 180 mm aluminum casing with joint pack | Schneider Electric Canalis KT / Eaton Pow-R-Way |
| cable ladder & cleats | Heavy vertical ladder & aluminum trefoil cleats | 300 mm wide ladder, 110x35 mm trefoil cleats | Cooper B-Line / Ellis Patents Emperor Cleats |

## Bounds & Stats
- `STD_riser_shaft__commercial_chilled_hot`: 1330.0 x 830.0 x 2800.0 mm, **25,392 tris**
- `STD_riser_shaft__residential_compact`: 1230.0 x 780.0 x 2800.0 mm, **13,512 tris**
- `STD_riser_shaft__industrial_heavy`: 1430.0 x 880.0 x 2800.0 mm, **19,768 tris**
- Total combined triangles across all 3 variants: **58,672 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple CPU, 48 samples): **~31.3 s / frame** (Total 3-view contact sheet 93.81 s).

## Critical Engineering Constraints
- **Hydronic Systems Carried:**
  1. Chilled Water: 2 blue insulated pipes (Supply + Return, 25 mm nitrile foam jacket).
  2. Hot Water: 2 red insulated pipes (Supply + Return, 20 mm nitrile foam jacket).
  3. UPVC Drainage: Vertical stack with branch sanitary tee and cleanout access door.
  4. Electrical Power: Busway trunking, conduit bundles, or vertical cable ladder.
  5. Firestop Collars: Hilti-class red intumescent firestop collars wrapping every penetration through the concrete slab.
- **Strictly NO Condenser Water:** As AVITOR is 100% air-cooled, condenser water pipes (`cw_supply`, `cw_return`) are strictly prohibited in the shaft to preserve authentic thermodynamic accuracy.
- **MEP Port Compatibility:** All pipe departures feature `PORT_<kind>_<n>` empties with local -Z pointing along departure direction, passing `film/lib/mep.py` checks.

## Variants
1. `commercial_chilled_hot`:
   - Two-story commercial riser module showing concrete intermediate floor slab (150 mm thick) with penetration opening (920 x 500 mm) and structural Unistrut channel bearers.
   - 2x DN80 (3") Chilled Water headers (`std_jacket_blue`) with 25 mm nitrile rubber insulation and 1" branch tap-offs fitted with brass ball valves (blue lever handles) for floor fan coil supply.
   - 2x DN50 (2") Hot Water headers (`std_jacket_red`) with 20 mm insulation and 3/4" branch tap-offs fitted with brass ball valves (red lever handles).
   - Ø110 mm UPVC drainage stack (`std_upvc_grey`) with 88.5° sanitary sweep tee takeoff and threaded rodding eye / access door.
   - 800A copper electrical sandwich busway (`riser_busway_housing`, 140 x 180 mm aluminum casing) with bolted joint pack at slab level, intumescent fire barrier, and 63A plug-in tap-off box with rotary isolator switch.
   - Galvanized steel penetration sleeves (rising 50 mm above slab), two-piece heavy galvanized riser clamps, and Hilti CFS-C P red intumescent firestop collars at slab penetrations.
2. `residential_compact`:
   - Residential high-rise apartment shaft with acoustic sound-deadening lining: 50 mm acoustic mineral wool insulation (`riser_acoustic_rockwool`) with perforated galvanized facing (`riser_acoustic_facing`) on rear and side walls to eliminate drainage noise.
   - 2x hydronic insulated lines (DN40 CHW blue / DN32 HW red) with slab penetration firestop collars and clamps.
   - Ø110 mm soil & waste stack with 45° wye branch takeoff and sanitary deep-seal P-trap assembly for apartment bathroom connection.
   - Multi-conduit electrical power bundle: 4x Ø32 mm PVC electrical conduits clamped in galvanized Unistrut channel saddles with red intumescent firestop barrier.
3. `industrial_heavy`:
   - Industrial heavy-duty riser with large bore DN100 (4") chilled water and DN80 (3") hot water flanged steel pipe spools connected by Class 150 weld neck flanges and heavy hex bolts at Z = 0.800 m.
   - Twin drainage stacks: Ø160 mm heavy industrial soil stack and Ø75 mm secondary vent stack connected with cross-vent relief pipes to equalize pneumatic pressures.
   - Galvanized vertical cable ladder (300 mm width) with tubular rungs carrying 3x single-core armored multicore power feeder cables (Ø36 mm) secured by heavy cast aluminum trefoil cleats.
   - Heavy structural steel floor sleeves with poured firestop mortar seals and red intumescent collars.

## Origin & Orientation
- **Origin:** (0, 0, 0) at the lower floor level shaft floor centre.
- **Front:** Faces `-Y`, providing an unobstructed cutaway view into the riser interior, floor penetration firestop collars, valves, and vertical services.
- **Height:** Extends from `Z = -0.100 m` (lower floor penetration) to `Z = +2.650 m` (upper floor continuation).
- **MEP Ports:**
  - `PORT_chw_supply_1` / `PORT_chw_supply_0`: CHW supply top (+Z) and bottom (-Z) departure.
  - `PORT_chw_return_1` / `PORT_chw_return_0`: CHW return top (+Z) and bottom (-Z) departure.
  - `PORT_hw_supply_1` / `PORT_hw_supply_0`: HW supply top (+Z) and bottom (-Z) departure.
  - `PORT_hw_return_1` / `PORT_hw_return_0`: HW return top (+Z) and bottom (-Z) departure.
  - `PORT_drain_1` / `PORT_drain_0`: UPVC drainage top (+Z) and bottom (-Z) discharge.
  - `PORT_power_1`: Electrical busway / power conduit top departure (+Z).
  - `PORT_chw_supply_branch_1`: CHW branch takeoff facing `-Y`.
  - `PORT_hw_supply_branch_1`: HW branch takeoff facing `-Y`.
  - `PORT_drain_branch_1`: Drain branch takeoff facing `-Y` with 1:100 fall.

## Materials
- Concrete Structure: `riser_concrete` (#828385, rough 0.85, bump 0.08), `riser_concrete_cut` (#6D6E70, rough 0.90, bump 0.12)
- Pipe Cladding: `std_jacket_blue` (#1F5FAF, rough 0.40), `std_jacket_red` (#C0322B, rough 0.40), `std_upvc_grey` (#9DA2A6, rough 0.35)
- Firestop Systems: `riser_firestop_red` (#BA1A1A, rough 0.38, noise 0.04), `riser_intumescent_wrap` (#2B2927, rough 0.80, bump 0.15)
- Hardware & Electrical: `std_galvanized` (#A9ADB0, rough 0.38, metal 1.0), `std_steel_brushed` (#B8BBBE, rough 0.30, metal 1.0), `std_brass` (#C9A55A, metal 1.0), `riser_busway_housing` (#A3A8AD, rough 0.35, metal 0.85)
- Acoustic Lining: `riser_acoustic_rockwool` (#B5A67A, rough 0.92, bump 0.20), `riser_acoustic_facing` (#9CA3AF, rough 0.45, metal 0.70)

## Sources
- ASHRAE Handbook — HVAC Systems and Equipment (Chapter 46: Pipes, Tubes, and Fittings; Chapter 47: Valves)
- National Building Code of India (NBC 2016 Part 8: Building Services; Part 4: Fire and Life Safety) — https://www.bis.gov.in
- Hilti Firestop Systems (CFS-C P Intumescent Firestop Collar Technical Data Sheet) — https://www.hilti.com
- Schneider Electric Canalis KT Busbar Trunking Systems (800-5000A) — https://www.se.com
- Supreme Industries SWR Drainage Systems Catalog (IS 13592 / EN 1329) — https://www.supreme.co.in
- Armacell Armaflex Class O Closed-Cell Elastomeric Pipe Insulation — https://www.armacell.com
