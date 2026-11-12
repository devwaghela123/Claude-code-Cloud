# worker_showers · v1 (12 Nov 2026)

Industrial worker shower block & factory decontamination station. Asset #67 in the AVITOR Standard Kit (Film 04: Factory & Industrial Amenities pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/worker_showers/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| quad cubicle phenolic row | 4-unit industrial compact laminate shower row | 3636 x 1188 x 2114 mm | Bobrick Sierra Series / ASI Solid Phenolic Partitions |
| communal shower column | 4-station 304 stainless steel central column | 1800 x 1800 x 2260 mm | Bradley Commercial Multi-Station Column Showers |
| individual privacy pod | Modular pre-plumbed GRP fiberglass shower pod | 1008 x 1217 x 2200 mm | Portakabin / Modular Industrial Amenities Pods |
| compact phenolic partition | 13 mm moisture-resistant solid phenolic panel | 1100 x 1950 mm on 150 mm pedestal legs | EN 438 High-Pressure Laminate Shower Specifications |
| institutional shower head | Vandal-resistant cast chrome head with 30s metering | Ø70 mm cone nozzle, 30-sec metered push-button | Acorn Engineering / Bradley Institutional Fixtures |
| trench floor drain | Heel-proof non-slip stainless steel channel drain | 3580 x 160 x 60 mm with removable grate | Blücher / ACO Stainless Industrial Drainage |

## Bounds & Stats
- `STD_worker_showers__quad_cubicle_phenolic_row`: 3636.0 x 1187.5 x 2114.0 mm, **13,932 tris**
- `STD_worker_showers__communal_stainless_shower_column`: 1800.0 x 1800.0 x 2260.0 mm, **6,680 tris**
- `STD_worker_showers__individual_privacy_pod`: 1008.0 x 1217.0 x 2200.0 mm, **4,524 tris**
- Total combined triangles across all 3 variants: **25,136 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **32.87 s**.

## Variants
1. `quad_cubicle_phenolic_row`:
   - Moisture-resistant solid phenolic compact laminate dividing partitions (`phenolic_compact_slate`, 13 mm) capped with black anodized aluminum channel trims (`alum_anodized_black`).
   - Continuous overhead aluminum headrail stabilizer bar (3600 x 45 x 65 mm).
   - 4 inward-opening privacy doors on heavy stainless gravity-cam hinges with red/green occupancy indicator turn-latches (`latch_indicator_occupied`, `latch_indicator_vacant`).
   - 4 vandal-resistant institutional cast chrome showerheads with timed 30-second mechanical metering push-button valves and wire soap baskets.
   - Continuous 3.6 m heavy-duty 304 stainless steel floor trench drain with heel-proof non-slip grate.
2. `communal_stainless_shower_column`:
   - Free-standing circular/octagonal 304 stainless steel central column (`shower_stainless_304`, Ø320 x 2050 mm).
   - 4 radial institutional shower heads projecting outwards at 90-degree spacing with push-button metering valves.
   - Central spun stainless liquid soap reservoir bowl with 4 chrome push plunger dispensers.
   - Circular Ø1800 mm stainless floor drainage tray with dual anti-slip concentric grating rings.
   - Overhead central water supply manifold cap with flanged inlet pipe (`PORT_water_supply`).
3. `individual_privacy_pod`:
   - Modular self-contained seamless GRP fiberglass enclosure in hygienic warm white (`grp_fiberglass_white`).
   - Frosted tempered safety glass pivot door (`glass_frosted_privacy`) with black aluminum frame and stainless tubular D-handle.
   - Thermostatic mixing shower valve with dual chrome lever knobs, stainless vertical slide bar, and adjustable handheld shower wand.
   - Integrated molded ergonomic footrest and recessed shampoo/soap niche.
   - Ceiling sealed waterproof LED downlight fixture and exhaust ventilation grille.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor centre. Front faces `-Y` (cubicle doors and shower entries face `-Y`).
- **Ports:**
   - `PORT_water_supply`: Domestic cold / tempered water supply inlet.
   - `PORT_floor_drain`: Gravity floor waste drainage.

## Materials
- Partitions & Shells: `phenolic_compact_slate` (#363A3E, rough 0.45), `alum_anodized_black` (#1E1F21, metal 0.85, rough 0.32), `grp_fiberglass_white` (#EDEDEA, coat 0.60)
- Metals & Grates: `shower_stainless_304` (#B4B7BA, metal 1.0, rough 0.22), `chrome`, `brass`, `trench_drain_grate` (#A4A8AB, metal 1.0, rough 0.28)
- Glazing & Seals: `glass_frosted_privacy` (trans 0.82, rough 0.35, ior 1.52)
- Controls & Lighting: `latch_indicator_vacant` (green, emis 4.0), `latch_indicator_occupied` (red, emis 4.0), `shower_led_sealed` (emis 12.0)

## Sources
- Bradley Multi-Station Column Showers Technical Specifications — https://www.bradleycorp.com
- Bobrick Solid Phenolic Restroom and Shower Partitions — https://www.bobrick.com
- ASI Group Commercial Lockers and Shower Systems — https://americanspeccall.com
- EN 438 High-Pressure Decorative Laminates (HPL) for Wet Areas
