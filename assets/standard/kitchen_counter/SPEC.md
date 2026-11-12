# kitchen_counter · v1 (12 Nov 2026)

Architectural residential kitchen worktops, prep runs, and central breakfast islands. Asset #72 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/kitchen_counter/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| indian L-modular counter | 3200 x 2400 mm L-shaped run with 20 mm waterfall quartz top & double sink | 3210 x 2415 x 1250 mm (worktop H: 900 mm) | Sleek / Godrej Interio Modular Kitchen Standards |
| galley prep counter | 3000 x 650 mm straight prep run with warm grey Dekton & fluted oak cabinetry | 3000 x 656 x 1229 mm (worktop H: 900 mm) | Bulthaup b3 / Poliform Varenna Kitchen Guidelines |
| island breakfast counter | 2600 x 1100 mm island with Calacatta Gold marble & 2 counter stools | 2600 x 1450 x 927 mm (worktop H: 920 mm) | NKBA Kitchen Planning Guidelines / Boffi Island Systems |
| counter ergonomics | Standard residential counter worktop height and toe-kick clearance | Height: 900–920 mm, depth: 650 mm, toe kick: 100 x 60 mm | IS 5608 / EN 1116 Kitchen Furniture Dimensions |

## Bounds & Stats
- `STD_kitchen_counter__indian_l_modular_counter`: 3210.0 x 2415.0 x 1250.0 mm, **8,944 tris**
- `STD_kitchen_counter__galley_prep_counter`: 3000.0 x 656.0 x 1229.0 mm, **11,516 tris**
- `STD_kitchen_counter__island_breakfast_counter`: 2600.0 x 1450.0 x 927.0 mm, **7,340 tris**
- Total combined triangles across all 3 variants: **27,800 tris** (Well within standard asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **58.94 s**.

## Variants
1. `indian_l_modular_counter`:
   - 3200 x 2400 x 900 mm modular kitchen counter in high-gloss charcoal acrylic laminate (`laminate_acrylic_charcoal`).
   - 20 mm engineered Calacatta quartz worktop (`quartz_engineered_calacatta`) with vertical waterfall edge down to floor level on exposed left end.
   - Recessed J-pull aluminum finger rail profiles and 100 mm recessed black kickplate.
   - Undermount brushed stainless steel double sink bowls (`steel_stainless_brushed`) with dual basket strainers.
   - Professional pull-out spray gooseneck faucet in brushed nickel (`nickel_brushed_faucet`) with single lever control.
   - 800 mm 4-burner flush glass ceramic induction cooktop (`glass_ceran_induction`) with luminescent cooking zones.
2. `galley_prep_counter`:
   - 3000 x 650 x 900 mm straight galley preparation run.
   - 20 mm warm grey Dekton ultra-compact countertop (`dekton_ultracompact_grey`).
   - Natural European oak lower cabinetry with full-height vertical acoustic micro-flutes (`wood_fluted_european_oak`) and concealed finger pulls.
   - Integrated warm 2700K LED kickplate strip lighting grazing floor perimeter (`led_warm_kickplate`).
   - Undermount matte black granite composite sink (`composite_black_granite_sink`) with contemporary square matte black mixer (`steel_matte_black_faucet`).
3. `island_breakfast_counter`:
   - 2600 x 1100 x 920 mm central kitchen island in matte chalk white lacquer (`lacquer_matte_chalk_white`).
   - 40 mm thick Calacatta Gold polished marble slab (`marble_calacatta_gold`) with 300 mm cantilevered breakfast bar overhang and seating knee well.
   - Integrated under-counter dual-zone wine storage refrigerator with tinted double-glazed door (`glass_wine_fridge_door`), stainless steel tubular handle, and slatted interior beech wine racks.
   - Flush 3-burner induction ceramic cooktop on island prep zone.
   - Two contemporary counter stools (seat H 650 mm) in cognac saddle leather (`leather_stool_saddle`) on matte black steel sled frames with integrated footrests.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall / rear corner.
- Front facing `-Y` towards user and room interior.

## Materials
- Countertops: `quartz_engineered_calacatta` (#EFECE6, coat 0.85), `dekton_ultracompact_grey` (#76736F, rough 0.35), `marble_calacatta_gold` (#EFEBE2, coat 0.90).
- Cabinetry: `laminate_acrylic_charcoal` (#27292C, rough 0.25), `wood_fluted_european_oak` (#C4A982, rough 0.45), `lacquer_matte_chalk_white` (#E8E7E3, rough 0.30), `plinth_recessed_kickplate` (#161718).
- Metals & Fixtures: `steel_stainless_brushed` (#C9CCCF, metal 1.0), `nickel_brushed_faucet` (#B6B0A5, metal 1.0), `steel_matte_black_faucet` (#1C1E20, metal 0.85), `composite_black_granite_sink` (#232426).
- Appliances & Illumination: `glass_ceran_induction` (#121314, coat 1.0), `glass_wine_fridge_door` (trans 0.85, ior 1.52), `led_warm_kickplate` (emis 6.0), `leather_stool_saddle` (#844F2D).

## Sources
- Bulthaup b3 System Architecture — https://www.bulthaup.com
- Poliform Varenna Kitchen Collections — https://www.poliform.it
- Cosentino Dekton & Silestone Technical Specifications — https://www.cosentino.com
- IS 5608 Indian Standard Code for Modular Kitchens
- EN 1116 Kitchen Furniture — Coordinating Sizes for Kitchen Furniture and Appliances
