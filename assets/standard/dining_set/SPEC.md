# dining_set · v1 (12 Nov 2026)

Architectural residential 6-person dining tables and matching chairs. Asset #71 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/dining_set/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| calacatta marble oval | 2400 x 1100 mm oval Calacatta marble table on fluted pedestals + 6 camel leather chairs | 3089 x 1829 x 810 mm (table: 2400 x 1100 x 750 mm) | Knoll Saarinen / Poliform Concorde Dining Standards |
| solid walnut live edge | 2600 x 1000 mm live edge American walnut slab on trapezoid legs + 6 wishbone chairs | 3290 x 1810 x 763 mm (table: 2600 x 1000 x 760 mm) | Carl Hansen & Søn / Riva 1920 Live Edge Table Standards |
| minimalist glass & terrazzo | 2200 x 1000 mm 15 mm tempered glass table on dual terrazzo monoliths + 6 bouclé chairs | 2922 x 1775 x 772 mm (table: 2200 x 1000 x 750 mm) | B&B Italia / Cassina Minimalist Glass Dining Standards |
| dining ergonomics & clearances | Standard 6-person dining table clearance and perimeter chair spacing | Table H: 740–760 mm, seat H: 440–460 mm, clearance 900 mm | BIFMA X5.5 Desk and Table Products / ISO 7170 |

## Bounds & Stats
- `STD_dining_set__calacatta_marble_oval`: 3089.1 x 1829.4 x 809.5 mm, **15,116 tris**
- `STD_dining_set__solid_walnut_live_edge`: 3290.0 x 1810.3 x 763.0 mm, **23,780 tris**
- `STD_dining_set__minimalist_glass_terrazzo`: 2921.7 x 1774.9 x 772.4 mm, **11,932 tris**
- Total combined triangles across all 3 variants: **50,828 tris** (Well within standard asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **22.72 s**.

## Variants
1. `calacatta_marble_oval`:
   - 2400 x 1100 x 750 mm polished Calacatta marble oval dining table (`marble_calacatta_honed`) with refined chamfered edge profile.
   - Dual fluted bronze conical pedestal bases (`bronze_pedestal_fluted`) with 16 vertical decorative flutes and top steel mounting sub-plates.
   - 6 camel aniline leather dining chairs (`leather_camel_aniline`) on slim blackened steel tubular splayed legs (`steel_slim_black`) arranged around perimeter.
2. `solid_walnut_live_edge`:
   - 2600 x 1000 x 760 mm thick solid American walnut live edge slab (`wood_american_walnut_live`) with bookmatched center, organic undulating edge profiles, and inset butterfly key joints.
   - Dual heavy industrial blackened steel trapezoid sled frames (`steel_blackened_trapezoid`) with 8.2° inward splay angle.
   - 6 Hans Wegner inspired Wishbone dining chairs in natural white oak (`wood_wishbone_natural_oak`) with hand-woven paper cord seat pads (`cord_woven_paper_kraft`), steam-bent continuous horseshoe crest rails, and Y-spine splats.
3. `minimalist_glass_terrazzo`:
   - 2200 x 1000 x 750 mm 15 mm tempered ultra-clear float glass tabletop (`glass_tempered_ultra_clear`) with polished flat edges.
   - Dual custom cream terrazzo monolithic blocks (`terrazzo_aggregate_cream`) with recessed bronze base plinths and solid brushed brass glass support pucks (`brass_hardware_puck`).
   - 6 sculptural dining chairs upholstered in oatmeal bouclé (`fabric_sculptural_oatmeal`) with continuous curved wrap-around backrests and rounded cylindrical legs.

## Origin & Orientation
- **Origin:** (0, 0, 0) at table floor centre.
- Front facing `-Y` towards the room / camera. Chairs arranged at natural dining tuck positions (~660–680 mm from table center) with candid micro-rotations.

## Materials
- Marbles, Terrazzo & Glass: `marble_calacatta_honed` (#EBE7DF, coat 0.85), `terrazzo_aggregate_cream` (#D8D3C8, rough 0.35), `glass_tempered_ultra_clear` (trans 0.96, ior 1.52).
- Woods & Cords: `wood_american_walnut_live` (#422A1D, rough 0.38), `wood_wishbone_natural_oak` (#BD9E77, rough 0.44), `cord_woven_paper_kraft` (#D6C09C, rough 0.75, bump 0.12).
- Leathers & Fabrics: `leather_camel_aniline` (#A86E3C, rough 0.42, coat 0.20), `fabric_sculptural_oatmeal` (#DED7CA, rough 0.76).
- Metals: `bronze_pedestal_fluted` (#382E25, metal 0.75, rough 0.45), `steel_blackened_trapezoid` (#18191B, metal 0.80, rough 0.52), `steel_slim_black` (#1C1E20, metal 0.85), `brass_hardware_puck` (#CCA452, metal 1.0).

## Sources
- Knoll Florence Knoll & Saarinen Dining Tables — https://www.knoll.com
- Carl Hansen & Søn CH24 Wishbone Chair Standards — https://www.carlhansen.com
- Poliform Dining Table Collections — https://www.poliform.it
- BIFMA X5.5 Desk and Table Products Standard
- ISO 7170 Furniture — Storage and Table Units
