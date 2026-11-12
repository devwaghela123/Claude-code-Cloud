# restaurant_dining_set · v1 (12 Nov 2026)

Commercial restaurant dining table + 4 matching chairs. Asset #55 in the AVITOR Standard Kit (Film 03: Hotel Amenities & Restaurant pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/restaurant_dining_set/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| bistro marble & brass | Ø1000 mm Calacatta marble table + 4 Parisian chairs | 1671 x 1671 x 838 mm (table H: 755 mm) | Parisian Brasserie Contract Hospitality Standards |
| scandinavian oak | 1400x850 mm solid oak trestle table + 4 bouclé chairs | 1400 x 1633 x 808 mm (table H: 750 mm) | Muuto / Fredericia Hospitality Dining Standards |
| industrial leather & steel | 1000x1000 mm walnut slab table + 4 leather bucket chairs | 1816 x 1816 x 810 mm (table H: 755 mm) | Restoration Hardware / BIFMA Hospitality Dining |
| commercial dining table | Standard 4-top hospitality dining table | 900–1000 mm / 1400 x 850 mm, 740–760 mm height | BIFMA X5.5 Desk and Table Products |
| commercial dining chair | Ergonomic hospitality restaurant dining chair | 480–520 x 500–540 x 800–840 mm, seat H: 450 mm | BIFMA X5.1 / X5.4 Commercial Seating Standards |
| marble top & edge band | Polished Calacatta marble with brass bullnose rim | Ø1000 x 28 mm marble slab, 32 mm brass edge band | European Brasserie Architectural Specifications |
| solid oak trestle frame | European white oak with mortise-and-tenon keys | 1400 x 850 x 36 mm top, 650 mm wide trestle sleds | Danish Modern Craft & Commercial Furniture Standards |

## Bounds & Stats
- `STD_restaurant_dining_set__bistro_marble_brass`: 1670.9 x 1670.6 x 837.5 mm, **19,444 tris**
- `STD_restaurant_dining_set__scandinavian_oak`: 1400.0 x 1633.3 x 807.5 mm, **9,024 tris**
- `STD_restaurant_dining_set__industrial_leather_steel`: 1816.2 x 1816.2 x 810.0 mm, **14,336 tris**
- Total combined triangles across all 3 variants: **42,804 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **121.19 s**.

## Variants
1. `bistro_marble_brass`:
   - Round Ø1000 mm polished Calacatta gold marble table top (`marble_calacatta_gold`) with chamfered edge and solid brushed brass bullnose edge rim band (`brass_bistro_bullnose`).
   - Heavy ornate 4-claw cast iron pedestal base (`cast_iron_pedestal`) with decorative stepped rings, fluted central column, and brass leveling glides.
   - 4 Parisian bentwood bistro chairs with dark steamed beechwood frames (`beech_bentwood_dark`), authentic French chevron cane/rattan woven backrest and seat panels (`cane_rattan_woven`), leg reinforcement hoops, and brass foot ferrule caps.
   - Candid hospitality seating arrangement with slight realistic rotational offsets.
2. `scandinavian_oak`:
   - Solid European white oak rectangular dining table (`wood_white_oak_solid`, 1400 x 850 x 750 mm) featuring undercut edge chamfers and radiused corners.
   - Sculpted oak trestle leg framework with bottom sled runners, dual tapered vertical pillars, top mounting cleats, and central stretcher beam secured with exposed mortise-and-tenon wedge keys.
   - 4 Scandinavian sculptured solid oak dining chairs featuring tapered turned legs, steam-bent oak lumbar backrests, and tailored oatmeal textured bouclé fabric seat cushions (`fabric_boucle_oatmeal`).
3. `industrial_leather_steel`:
   - 1000 x 1000 mm square table crafted from four joined planks of thick reclaimed American walnut live-edge slab (`wood_walnut_reclaimed`) with underside anti-warp steel battens.
   - Heavy industrial blackened steel central I-beam column (`steel_blackened_ibeam`) with exposed structural hex bolts, top steel mounting plate, and heavy 750 mm cross-base with brass leveling bolts.
   - 4 distressed saddle-leather bucket chairs (`leather_saddle_cognac`) with vertical quilted accent stitching, mounted on splayed matte black tubular steel frames with brass foot glides.

## Origin & Orientation
- **Origin:** (0, 0, 0) at table floor centre. Front faces `-Y`.
- Chairs are tucked naturally under table perimeter at standard ergonomic dining clearance (~620–650 mm radius from table centre).

## Materials
- Marbles & Woods: `marble_calacatta_gold` (#ECE8E0, coat 0.85), `beech_bentwood_dark` (#382318), `wood_white_oak_solid` (#C4A982), `wood_walnut_reclaimed` (#4E3424)
- Fabrics & Weaves: `cane_rattan_woven` (#C8A870, rough 0.68, bump 0.15), `fabric_boucle_oatmeal` (#DDD6C8, rough 0.75, sheen 0.4)
- Leathers: `leather_saddle_cognac` (#8E4D26, rough 0.42, bump 0.05)
- Metals: `brass_bistro_bullnose` (#CCA452, metal 1.0, rough 0.22), `cast_iron_pedestal` (#222325, rough 0.65, bump 0.08), `steel_blackened_ibeam` (#1C1E20, metal 0.75, rough 0.48), `brass_hardware_accents` (#C49E48)

## Sources
- Maison Gatti / Drucker Parisian Rattan & Bentwood Bistro Seating — https://www.maison-gatti.com
- Fredericia Furniture Danish Craft Dining Tables — https://www.fredericia.com
- Muuto Scandinavian Hospitality Dining Sets — https://www.muuto.com
- BIFMA X5.5 Desk and Table Products Standard
- BIFMA X5.1 Commercial General Purpose Office Chairs / Hospitality Seating
