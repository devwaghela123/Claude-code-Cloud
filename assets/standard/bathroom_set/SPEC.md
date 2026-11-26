# bathroom_set · v1 (12 Nov 2026)

Architectural residential bathroom suites, wet rooms, and sanitary ware configurations. Asset #74 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/bathroom_set/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| luxury walk-in wetroom | 3000 x 1800 mm honed limestone wet room with fluted glass screen, rain shower & wall-hung WC | 3000 x 1800 x 2400 mm (glass screen: 1200 x 2100 mm, rain plate: 400 x 400 mm) | Dornbracht / Geberit Sigma Architectural Wet Room Systems |
| scandinavian spa bath | 2800 x 1600 mm spa bathroom with freestanding stone soaking tub & black Crittall grid shower | 2800 x 1600 x 2400 mm (soaking tub: 1700 x 800 x 580 mm, grid screen: 950 x 2050 mm) | Agape / Duravit Cape Cod & Crittall Shower Enclosures |
| compact apartment suite | 2400 x 1500 mm high-rise ensuite with corner sliding shower, back-to-wall WC & towel ladder | 2400 x 1500 x 2400 mm (shower tray: 1000 x 1000 mm, towel ladder: 450 x 1200 mm) | Kohler / Grohe Tempesta Residential Ensuite Standards |
| sanitary ergonomics | Standard WC rim height, flush plate mounting height, and thermostatic mixer height | WC rim H: 420 mm, flush plate H: 950 mm, mixer H: 1050 mm | EN 997 / ASME A112.19.2 / EN 14428 / BS 6465 |

## Bounds & Stats
- `STD_bathroom_set__luxury_walkin_wetroom`: 3000.0 x 1800.0 x 2400.0 mm, **5,036 tris**
- `STD_bathroom_set__scandinavian_spa_bath`: 2800.0 x 1600.0 x 2400.0 mm, **3,296 tris**
- `STD_bathroom_set__compact_apartment_suite`: 2400.0 x 1500.0 x 2400.0 mm, **4,088 tris**
- Total combined triangles across all 3 variants: **12,420 tris** (Well within standard asset budget ≤ 80,000 tris).
- File sizes: `bathroom_set.blend` (136 KB), `bathroom_set.glb` (285 KB) — strictly within < 25 MB / < 20 MB limits.

## Variants
1. `luxury_walkin_wetroom`:
   - 3000 x 1800 x 2400 mm honed limestone architectural wet room (`tile_limestone_honed`) with integrated 1000 mm stainless steel tile-insert linear floor drain (`steel_stainless_drain`).
   - 10 mm frameless reeded/fluted glass walk-in partition (`glass_reeded_fluted`, 1200 x 2100 mm) set in a brushed champagne gold floor channel with overhead stabilizing brace rod (`brass_champagne_brushed`).
   - Ceiling-flush 400 x 400 mm rain shower plate with micro-nozzle grid, concealed thermostatic dual-knob mixer trim plate, and cylindrical hand shower wand.
   - Concealed in-wall cistern ledge with brushed brass shelf cap, Geberit Sigma-style dual-flush actuator plate, and cantilevered wall-hung rimless ceramic WC bowl (`ceramic_sanitary_gloss_white`).
2. `scandinavian_spa_bath`:
   - 2800 x 1600 x 2400 mm terrazzo spa bathroom (`tile_terrazzo_spa`).
   - 1700 x 800 x 580 mm freestanding organic oval soaking tub in matte white stone composite (`composite_stone_matte_white`) with polished chrome pop-up waste.
   - Floor-mounted freestanding matte black tub filler column (`steel_black_sanitary`) with arched gooseneck spout and hand wand.
   - Walk-in shower partition featuring 8 mm clear tempered glass (`glass_clear_frameless`) inside a matte black Crittall-style steel grid frame with horizontal and vertical mullions, paired with a wall-arm Ø240 mm matte black rain head.
3. `compact_apartment_suite`:
   - 2400 x 1500 x 2400 mm Carrara marble tiled apartment ensuite (`marble_carrara_tile`).
   - 1000 x 1000 mm low-profile white acrylic corner shower tray with frameless clear glass sliding enclosure and polished chrome corner profile (`chrome_polished_sanitary`).
   - Exposed chrome thermostatic mixer column with overhead rain head and horizontal control bar.
   - Back-to-wall close-coupled ceramic WC suite with dual top-flush chrome buttons, paired with a wall-mounted 8-rung heated chrome towel ladder (450 x 1200 mm).

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall (wall at `Y = 0`, bathroom extends forward into `-Y`).
- Front facing `-Y` towards viewer.

## Materials
- Tiles & Stone: `tile_limestone_honed` (#DDD7CB, rough 0.45), `tile_terrazzo_spa` (#BEB9AF, rough 0.38, coat 0.3), `marble_carrara_tile` (#ECECE8, rough 0.15, coat 0.8), `composite_stone_matte_white` (#EEEEEC, rough 0.25).
- Sanitary Ceramics & Glass: `ceramic_sanitary_gloss_white` (#F4F4F1, rough 0.12, coat 0.8), `glass_reeded_fluted` (trans 0.92, rough 0.08, ior 1.52), `glass_clear_frameless` (trans 0.96, rough 0.015, ior 1.52).
- Metals: `brass_champagne_brushed` (#C9A658, metal 1.0, rough 0.22), `steel_black_sanitary` (#1C1E20, metal 0.85, rough 0.42), `chrome_polished_sanitary` (#E6E8EA, metal 1.0, rough 0.05), `steel_stainless_drain` (#C9CCCF, metal 1.0, rough 0.24).

## Sources
- Geberit Sigma Concealed Cistern & Sanitary Systems — https://www.geberit.com
- Dornbracht Luxury Rain Sky & Wet Room Architecture — https://www.dornbracht.com
- Duravit & Agape Freestanding Immersion Tubs — https://www.duravit.com
- EN 997 WC Pans and WC Suites with Integral Trap
- EN 14428 Shower Enclosures — Functional Requirements and Test Methods
