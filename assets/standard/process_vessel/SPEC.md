# process_vessel · v1 (12 Nov 2026)

Commercial industrial stainless steel process vessels, mixing tanks, fermentation unitanks, and storage tanks. Asset #57 in the AVITOR Standard Kit (Film 04: Factory Pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/process_vessel/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| jacketed mix tank | 1800 mm dia vessel + motor drive & jacket | 1991.0 x 1937.0 x 3359.5 mm | Paul Mueller Company / Feldmeier Sanitary Tanks |
| fermentation cone | 1600 mm dia unitank with 60° conical bottom | 1770.0 x 1790.0 x 3327.5 mm | Specific Mechanical / SS Brewtech Commercial |
| horizontal holding tank | 1600 mm dia x 2400 mm storage tank on saddles | 2385.0 x 1745.0 x 2366.0 mm | DCI Inc / Walker Engineered Products |
| dished ASME heads | ASME Section VIII Div 1 Torispherical F&D | 1600–1800 mm dia, crown R ≈ dia, knuckle r ≈ 0.1 dia | ASME Boiler & Pressure Vessel Code (BPVC) |
| sanitary manway | Shadowless oval / circular manway with sight glass | Ø450 mm round / 450 x 350 mm oval | 3-A Sanitary Standards (Section 63-04) |

## Bounds & Stats
- `STD_process_vessel__jacketed_mix_tank`: 1991.0 x 1937.0 x 3359.5 mm, **17,008 tris**
- `STD_process_vessel__fermentation_cone`: 1770.0 x 1790.0 x 3327.5 mm, **12,048 tris**
- `STD_process_vessel__horizontal_holding_tank`: 2385.0 x 1745.0 x 2366.0 mm, **11,120 tris**
- Total combined triangles across all 3 variants: **40,176 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~26.7 s / frame** (Total 3-view contact sheet 79.99 s).

## Variants
1. `jacketed_mix_tank`:
   - 1800 mm diameter vertical vessel with top and bottom ASME torispherical heads.
   - Heavy-duty top-mounted helical bevel gear motor in industrial machine blue enamel (`motor_enamel_industrial_blue`) with terminal box and lifting eyebolt.
   - Outer dimple cooling/heating jacket (`stainless_dimple_jacket`) with sanitary glycol supply and return flanges.
   - Top Ø450 mm circular manway with tempered sight glass and 4 swing bolts.
   - Top CIP spray ball pipe drop, pressure relief nozzle, thermowell dial thermometer, and side tubular sight glass level column with stainless protective rods.
   - 4 tubular stainless support legs with spherical load-cell footpads.
2. `fermentation_cone`:
   - 1600 mm diameter commercial craft brewery / bio-fermentation unitank.
   - 60° steep conical bottom for yeast harvesting and trub collection, tapering down to bottom sanitary dump butterfly valve.
   - Dual-zone dimple cooling jackets covering cone and cylinder zones.
   - Side shadowless oval sanitary manway (450 x 350 mm) at eye level with heavy brass tightening handwheel.
   - Rotating racking arm with butterfly valve and sample cock.
   - Top dry-hop port (Ø200 mm tri-clamp), vacuum/pressure relief valve (PRV), and rigid external CIP blow-off pipe dropping down to eye-level pressure gauge.
   - 4 heavy tubular legs with circular tubular cross-bracing ring.
3. `horizontal_holding_tank`:
   - 1600 mm diameter horizontal cylindrical beverage, dairy, and bright beer storage tank.
   - Two heavy formed 304 stainless saddle support cradles with web stiffeners and floor base plates.
   - Left dished head with front oval inswing sanitary manway and heavy dog tightening cross-arm.
   - Front bottom sump with sanitary butterfly drain valve.
   - Top full-length CIP header pipe with dual drop nozzles.
   - Top sterile air breather filter canister and rear stainless inspection ladder with top safety railing.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level. Front faces `-Y`.
- **Ports:**
   - `PORT_inlet_cip`: CIP supply connection.
   - `PORT_outlet_product`: Main product discharge valve.

## Materials
- Sanitary Stainless: `stainless_304_satin` (#D2D6DA, metal 1.0, rough 0.22), `stainless_316L_mirror` (#E6EAEF, metal 1.0, rough 0.08), `stainless_dimple_jacket` (#C8CCD0, bump 0.03)
- Machine Finishes: `motor_enamel_industrial_blue` (#1C4D78, rough 0.35), `cast_iron_machine_dark` (#242629, rough 0.55), `brass_sanitary_fittings` (#D0AA55, metal 1.0)
- Gauges & Sight Glazing: `glass_sight_trans` (trans 0.92, rough 0.02), `gauge_face_dial_white` (#F2F4F6)

## Sources
- Paul Mueller Company Sanitary Process Equipment Specifications — https://www.paulmueller.com
- Feldmeier Equipment Sanitary Vessels & Tanks — https://www.feldmeier.com
- ASME Boiler and Pressure Vessel Code (BPVC), Section VIII, Division 1
- 3-A Sanitary Standards for Storage and Processing Tanks
- EHEDG (European Hygienic Engineering & Design Group) Guidelines
