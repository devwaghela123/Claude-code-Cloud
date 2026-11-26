# balcony_set · v1 (12 Nov 2026)

Architectural residential balcony furniture, covered terrace lounge sets, and outdoor relaxation nooks. Asset #77 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/balcony_set/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| compact bistro acacia set | Folding slatted solid acacia Ø700 mm round table, 2 folding chairs + railing terracotta planter | 1482 x 829 x 850 mm (table: Ø700 x 740 mm, chairs: 420 x 440 x 820 mm) | Fermob Bistro / IKEA ÄPPLARÖ & NÄMMARÖ Acacia Systems |
| outdoor rattan lounge pair | 2 woven synthetic PE rattan tub armchairs on aluminium frames, olefin cushions + Ø610 mm glass coffee table | 2184 x 904 x 781 mm (tub chairs: 730 x 720 x 780 mm, coffee table: Ø610 x 437 mm) | Dedon / Cane-line Outdoor All-Weather Wicker Collections |
| hanging swing egg chair nook | Curved steel C-frame hammock stand with suspended woven rattan egg chair, Ø1200 mm jute rug & ceramic stool | 1455 x 1200 x 1949 mm (egg basket: 880 x 720 x 1140 mm, stool: Ø350 x 450 mm) | Kettal Bitta / Sika-Design Hanging Egg Chair Systems |
| outdoor seating ergonomics | Standard bistro table height, lounge tub seat height, and outdoor structural load requirements | Bistro H: 740 mm, lounge seat H: 420–445 mm | EN 581-1 / EN 581-2 / EN 581-3 Outdoor Furniture Standards |

## Bounds & Stats
- `STD_balcony_set__compact_bistro_acacia_set`: 1482.1 x 829.0 x 849.6 mm, **12,732 tris**
- `STD_balcony_set__outdoor_rattan_lounge_pair`: 2183.7 x 903.9 x 780.7 mm, **7,872 tris**
- `STD_balcony_set__hanging_swing_egg_chair_nook`: 1455.0 x 1200.0 x 1948.9 mm, **7,908 tris**
- Total combined triangles across all 3 variants: **28,512 tris** (Well within standard asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **66.27 s**.

## Variants
1. `compact_bistro_acacia_set`:
   - Indian apartment balcony folding bistro set crafted in oiled solid acacia wood (`wood_acacia_oiled`).
   - Ø700 mm round slatted tabletop (9 chord-trimmed acacia slats over a circular perimeter frame) on folding X-frame legs (H 740 mm).
   - Two matching folding slatted acacia bistro chairs angled inward, fitted with weather-resistant cream olefin seat cushions (`fabric_olefin_cream`).
   - Anthracite balcony balustrade rail section (`metal_powder_anthracite`) supporting a saddle-bracketed terracotta planter trough (`clay_terracotta_planter`) with organic soil and botanical foliage (`plant_balcony_foliage`).
2. `outdoor_rattan_lounge_pair`:
   - Luxury covered terrace lounge pair featuring two sculpted U-shell tub armchairs in weathered taupe synthetic PE rattan weave (`rattan_pe_weathered_taupe`) supported on powder-coated anthracite aluminium sled bases.
   - Deep-filled Sunbrella sand seat and back cushions (`fabric_sunbrella_sand`) accented with sage outdoor lumbar pillows (`fabric_outdoor_sage_pillow`).
   - Central Ø610 mm round woven rattan drum coffee table topped with a recessed 10 mm tempered glass surface (`glass_outdoor_tempered`).
3. `hanging_swing_egg_chair_nook`:
   - Contemporary balcony relaxation nook anchored on a Ø1200 mm braided natural jute outdoor rug (`fiber_jute_braided_rug`).
   - Heavy-gauge powder-coated steel circular base ring and cantilevered C-frame stand suspending an ovoid open-front natural rattan egg chair (`rattan_pe_natural_weave`) via galvanized steel chain links (`steel_galvanized_chain`).
   - Plush tufted cream nest cushions and sage headrest pillow inside the basket, paired with a glazed celadon ceramic drum side stool (`ceramic_stool_celadon`).

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level at the bottom center of each balcony grouping.
- Front facing `-Y` towards viewer.

## Materials
- Woods, Rattan & Jute: `wood_acacia_oiled` (#8E5633, rough 0.40, coat 0.15), `rattan_pe_natural_weave` (#B69468, rough 0.58), `rattan_pe_weathered_taupe` (#7E7367, rough 0.60), `fiber_jute_braided_rug` (#BC9F74, rough 0.82, sheen 0.5).
- Outdoor Textiles: `fabric_olefin_cream` (#EBE6DC, rough 0.72, sheen 0.6), `fabric_sunbrella_sand` (#D4CBB8, rough 0.74, sheen 0.6), `fabric_outdoor_sage_pillow` (#7B8B77).
- Metals, Glass & Planters: `metal_powder_anthracite` (#26282B, metal 0.85, rough 0.38), `steel_galvanized_chain` (#C2C6CA, metal 1.0), `glass_outdoor_tempered` (#D8E4E2, trans 0.88, ior 1.52), `clay_terracotta_planter` (#BA6442), `ceramic_stool_celadon` (#8CA39B, coat 0.80), `plant_balcony_foliage` (#3B5E38).

## Sources
- Dedon & Cane-line All-Weather Outdoor Lounge Collections — https://www.dedon.de
- Fermob Bistro & Acacia Balcony Furniture — https://www.fermob.com
- EN 581-1..3 Outdoor Furniture — Seating and Tables for Camping, Domestic and Contract Use
