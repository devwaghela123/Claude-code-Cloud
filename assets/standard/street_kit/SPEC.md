# street_kit · v1 (12 Nov 2026)

Urban streetscape furniture, street lighting columns, bollards, park benches, and smart city infrastructure modules. Asset #90 in the AVITOR Standard Kit (Film 04: Exterior Architecture & Street pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/street_kit/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| modern LED streetlamp set | 6.0 m tapered hexagonal LED lamp pole, 1800 mm teak bench, 3x Ø150 x 900 mm stainless bollards | 4400.0 x 2591.0 x 6030.6 mm | EN 40 Street Lighting Columns / IS 1944 |
| classic ornamental cast-iron kit | 4.5 m fluted Victorian twin-lantern lamp post, scrollwork bench, 3x fluted bell-top bollards | 4200.0 x 2000.0 x 4500.5 mm | Victorian Heritage Municipal Street Furniture Specs |
| urban smart pole & planter | 8.0 m 5G/IoT smart pole (radome, PTZ, Wi-Fi, EV port, SOS box) + 2x 1200x1200x600 mm precast planters | 4600.0 x 2570.0 x 8000.0 mm | URBAN-I Smart City Infrastructure Guidelines |
| illuminated stainless bollard | 316 brushed stainless steel LED pathway bollard | Ø150 x 900 mm above pavement | Architectural Pedestrian Bollard Standard |
| precast tree planter box | Precast architectural concrete box with cantilevered teak bench | 1200 x 1200 x 600 mm (Seat H: 460 mm) | Urban Streetscape Landscape Furniture Standard |

## Bounds & Stats
- `STD_street_kit__modern_led_streetlamp_bench_bollards`: 4400.0 x 2591.0 x 6030.6 mm, **16,440 tris**
- `STD_street_kit__classic_ornamental_lamp_castiron`: 4200.0 x 2000.0 x 4500.5 mm, **17,476 tris**
- `STD_street_kit__urban_smart_pole_planter`: 4600.0 x 2570.0 x 8000.0 mm, **14,116 tris**
- Total combined triangles across all 3 variants: **48,032 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **33.87 s**.

## Variants
1. `modern_led_streetlamp_bench_bollards`:
   - Contemporary urban sidewalk module on a granite paver plinth (`granite_street_paver`) with precast concrete roadside curb.
   - 6.0 m tapered hexagonal anthracite steel lighting column (`steel_powder_anthracite`) with bolted flange gussets, flush service door, outreach cantilever bracket, directional die-cast aluminum cobra-head LED roadway luminaire (`led_luminaire_cool`) with top heat-sink fins and NEMA photocell sensor, plus secondary lower pedestrian pathway luminaire.
   - Ergonomic 1800 mm street bench with 3 cast-ductile iron standards, curved armrests, and 11 contoured FSC teak wood slats (`wood_fsc_teak_slat`).
   - 3 cast-in brushed 316 stainless steel illuminated bollards (`stainless_brushed_316`, Ø150 x 900 mm) with 360° optical LED diffuser rings (`glass_lantern_clear`).

2. `classic_ornamental_lamp_castiron`:
   - Heritage street furniture set in textured matte black cast iron (`cast_iron_heritage_black`) with polished brass (`brass_ornamental_trim`) and aged copper (`copper_finial_aged`) accents.
   - 4.5 m fluted Victorian cast-iron lamp post featuring a stepped octagonal pedestal with brass crest plates, fluted shaft, ladder-rest crossbar with brass finials, Corinthian capital, twin scrollwork sconce arms, and dual 4-sided heritage glass lantern heads housing warm glowing mantle emitters (`led_heritage_amber`) capped by copper hoods and acorn finials.
   - Matching 1800 mm decorative cast-iron park bench with cabriole legs, scrollwork rosette armrests, heritage mahogany timber slats (`wood_heritage_mahogany`), and brass dedicatory plaque.
   - 3 fluted cast-iron bell-top mooring bollards (950 mm height) with brass neck mouldings and finial knobs.

3. `urban_smart_pole_planter`:
   - 8.0 m multi-functional Smart City pole integrating:
     - Top cylindrical RF fiberglass cellular 5G small-cell radome shroud (`radome_rf_fiberglass`) with sector bands and GPS timing puck (`led_smart_status_cyan`).
     - Dual architectural LED roadway and sidewalk wing luminaires.
     - 360° PTZ optical security dome camera on outreach bracket, Wi-Fi 6E access point enclosure with 3 omni dipole antennas, and louvered Stevenson-screen environmental air-quality/wind sensor pod.
     - Mid-height digital wayfinding/air-quality cyan LED totem screen, emergency blue SOS intercom call box (`sos_emergency_blue`), and lower Level-2 Type-2 EV charging socket with RFID pad and cyan LED status ring.
   - Flanked by two precast architectural concrete street tree planter boxes (1200 x 1200 x 600 mm, `concrete_precast_architect`) containing organic mulch, manicured boxwood hedges, and ornamental street trees (`foliage_boxwood_green`), with cantilevered wrap-around and central-bridge FSC teak bench seating and warm under-bench LED strip lighting.

## Origin & Orientation
- **Origin:** (0, 0, 0) at street pavement level centre. Front faces `-Y` (roadway curb edge and main streetlamp outreach face `-Y`).
- Variants spaced at 6.2 m intervals along `+X` (`0.0 m`, `6.2 m`, `12.4 m`).

## Materials
- Metals: `steel_powder_anthracite` (#26292E, metal 0.85, rough 0.35), `stainless_brushed_316` (#C4C9CE, metal 0.92, rough 0.24), `cast_iron_heritage_black` (#181A1C, metal 0.80, rough 0.48), `copper_finial_aged` (#9A5B3E, metal 0.88), `brass_ornamental_trim` (#C89D46, metal 0.92)
- Timber, Stone & Landscape: `wood_fsc_teak_slat` (#8A542E, rough 0.45), `wood_heritage_mahogany` (#5C2C18, rough 0.42), `concrete_precast_architect` (#909498, rough 0.72), `granite_street_paver` (#5E6266, rough 0.68), `foliage_boxwood_green` (#2E5A28), `soil_organic_mulch` (#36261B)
- Smart Modules & Illumination: `radome_rf_fiberglass` (#EAECEF, rough 0.22), `sos_emergency_blue` (#1452B8), `glass_lantern_clear` (trans 0.92, ior 1.52), `led_luminaire_cool` (emis 18.0), `led_heritage_amber` (emis 15.0), `led_smart_status_cyan` (emis 12.0)

## Sources
- EN 40-1 / EN 40-5: Lighting columns — Definitions, dimensions and steel street lighting pole requirements
- IS 1944: Code of practice for lighting of public thoroughfares
- Ministry of Housing and Urban Affairs (MoHUA) — Smart Cities Mission Complete Streets & Smart Pole Guidelines
