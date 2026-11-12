# bar_counter · v1 (12 Nov 2026)

Commercial bar front counter + corner return piece + commercial stainless steel underbar workstation. Asset #56 in the AVITOR Standard Kit (Film 03: Hotel Amenities & Bar pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/bar_counter/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| luxury speakeasy | Fluted mahogany + Verde Alpi marble + brass rail & station | 3275 x 1494 x 1122 mm (guest H: 1120 mm) | Perlick Commercial Hospitality Bar Systems |
| modern monolithic | Seamless white terrazzo monolith + waterfall end | 3040 x 1460 x 1120 mm | Glastender Commercial Underbar & Bar Systems |
| industrial zinc & pine | French rolled zinc top + barnwood & steel + station | 3305 x 1538 x 1115 mm | Krowne Metal Commercial Bar Equipment |
| guest bar top | Standard commercial guest service counter | 3000–3300 x 560–580 x 50–60 mm, H: 1120 mm | Architectural Graphic Standards (Bar Design) |
| bartender underbar | 304 stainless steel cocktail workstation | 2300–2400 x 540 x 860 mm, worktop H: 900 mm | Perlick / Glastender NSF Bar Standards |
| guest footrail | Heavy tubular brass / blackened steel pipe footrail | Ø50 mm tube at 180 mm height, 180 mm projection | Commercial Bar Ergonomic & ADA Guidelines |
| cocktail ice well | Insulated central ice bin with sliding lids | 750–800 x 440 x 320 mm with cold plate / drain | NSF/ANSI Standard 7 (Commercial Refrigerators/Bins) |
| bottle speed rail | Double-tier stainless steel bottle well | 1200–1400 x 140 x 180 mm with bottle dividers | Professional Bartender Station Standards |

## Bounds & Stats
- `STD_bar_counter__luxury_speakeasy`: 3275.0 x 1494.0 x 1122.0 mm, **19,232 tris**
- `STD_bar_counter__modern_monolithic`: 3040.0 x 1460.0 x 1120.0 mm, **9,928 tris**
- `STD_bar_counter__industrial_zinc`: 3305.0 x 1538.0 x 1115.0 mm, **21,268 tris**
- Total combined triangles across all 3 variants: **50,428 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **105.49 s**.

## Variants
1. `luxury_speakeasy`:
   - Dark American mahogany front die wall core (`wood_mahogany_fluted`) featuring 32 vertical fluted / tambour relief slats and corner return wing.
   - Deep polished Verde Alpi green Italian marble bar top (`marble_verde_alpi`, 50 mm thick) framed by a high-polish mirror brass bullnose edge trim band (`brass_polished_mirror`).
   - Concealed warm 2700K linear LED cove light strip (`led_cove_warm_2700k`) casting dramatic grazing illumination down the fluted mahogany panels.
   - Heavy polished mirror-brass tubular footrail (Ø50 mm at 180 mm height) supported on cast brass floor brackets and wall ties.
   - Commercial 304 stainless steel underbar workstation: insulated cocktail ice well with dual sliding stainless lids, sunken perforated cocktail prep drip tray (`stainless_perforated_grid`), star glass rinser, double-tier bottle speed rail stocked with bottles, and bar prep sink with chrome gooseneck faucet.
2. `modern_monolithic`:
   - Monolithic Venetian white terrazzo front die wall (`terrazzo_venetian_white`) and seamless waterfall right end return leg.
   - Heavy 60 mm chamfered terrazzo guest bar top with matching left corner return.
   - Concealed neutral 3500K linear LED halo cove grazing beneath guest overhang.
   - Inset brushed stainless steel shadow foot channel recess.
   - Brushed stainless underbar cocktail workstation featuring dual integrated star glass rinsers, full-length sunken perforated drain well, 5-cup chilled condiment/garnish rail, sliding ice bin, speed rail with liquor bottles, and dual sink basins.
3. `industrial_zinc`:
   - Front die wall crafted from 7 horizontal reclaimed rustic pine barnwood planks (`wood_reclaimed_barnwood`) banded with 5 heavy blackened structural steel tie straps (`steel_blackened_strap`) with exposed dome rivets.
   - Hand-hammered weathered French zinc bar top (`zinc_weathered_rolled`) with authentic rolled bullnose lip and perimeter decorative dome rivets.
   - Matte black heavy-gauge industrial pipe footrail with 4-hole floor flanges.
   - Modular commercial stainless steel cocktail prep station with integrated cold plate ice chest, double speed rail, and cocktail prep sink.

## Origin & Orientation
- **Origin:** (0, 0, 0) at front counter floor centre. Front faces `-Y` (guests, bar overhang, and footrails face `-Y`, bartender work zone is at `+Y`).
- **Ports:**
   - `PORT_ice_bin_drain` / `PORT_bar_waste_drain`: Gravity drain for melting ice and drink prep runoff.
   - `PORT_water_supply` / `PORT_water_feed`: Potable cold water feed for glass rinsers and prep sink faucets.

## Materials
- Marbles & Stones: `marble_verde_alpi` (#113224, coat 0.90), `terrazzo_venetian_white` (#ECEAE4, coat 0.80)
- Woods: `wood_mahogany_fluted` (#321810), `wood_reclaimed_barnwood` (#5C4B3A, bump 0.12)
- Metals & Tops: `brass_polished_mirror` (#D4B056, metal 1.0, rough 0.12), `zinc_weathered_rolled` (#767B80, metal 0.88, rough 0.32), `steel_blackened_strap` (#1B1C1E)
- Underbar & Bar Tools: `stainless` (metal 1.0, rough 0.22), `steel_brushed`, `chrome`, `stainless_perforated_grid`, `glass_liquor_amber` (trans 0.85), `glass_liquor_clear` (trans 0.92)
- Lighting: `led_cove_warm_2700k` (emis 12.0), `led_cove_neutral_3500k` (emis 10.0)

## Sources
- Perlick Commercial Bar Equipment & Architectural Counters — https://www.perlick.com
- Glastender Inc. Commercial Underbar Cocktail Stations — https://www.glastender.com
- Krowne Metal Commercial Modular Bar Systems — https://www.krowne.com
- BIFMA / Hospitality ADA Commercial Bar Ergonomics
- Architectural Graphic Standards: Hospitality Bar & Beverage Planning
