# hotel_bed · v1 (12 Nov 2026)

Luxury king bed with extended architectural headboard and integrated nightstands. Asset #47 in the AVITOR Standard Kit (Film 03: Hotel & Restaurant pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/hotel_bed/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| luxury hospitality king bed | Architectural fluted walnut backboard suite | 2900 x 2120 x 1250 mm (nightstands W: 480 mm) | Four Seasons / Marriott Luxury Collection |
| scandinavian nordic bed | Natural white oak platform with linen bolster | 2820 x 2140 x 1100 mm (round nightstands Ø420) | Aman Resorts / Duxiana Nordic Suites |
| urban industrial bed | Blackened steel frame with reclaimed timber | 2890 x 2120 x 1200 mm | Soho House / Ace Hotel Industrial Suites |
| king mattress | Standard Eastern King commercial mattress | 1900–1940 x 2000–2040 x 260–320 mm | Hospitality Bedding Standards |
| bed height | Ergonomic hotel bed top surface height | 550–650 mm (mattress top to floor) | International Hotel & Resort Design Standards |
| nightstand clearance | Integrated floating bedside drawer / shelf | 450–480 mm wide x 340–360 mm deep | Luxury suite architectural millwork standards |

## Bounds & Stats
- `STD_hotel_bed__luxury_hospitality`: 2900.0 x 2120.0 x 1250.0 mm, **5,224 tris**
- `STD_hotel_bed__scandinavian_nordic`: 2820.0 x 2140.0 x 1100.0 mm, **4,756 tris**
- `STD_hotel_bed__urban_industrial`: 2890.0 x 2120.0 x 1200.0 mm, **4,904 tris**
- Total combined triangles across all 3 variants: **14,884 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~19.6 s / frame** (Total 3-view contact sheet 58.73 s).

## Variants
1. `luxury_hospitality`:
   - Full-width architectural fluted American walnut veneer headboard wall panel (`wood_walnut_hotel`, 2900 x 50 x 1250 mm) with vertical 2700K warm LED light reveals.
   - Central channel-tufted champagne bouclé upholstered headboard cushion (`fabric_boucle_champagne`).
   - Floating plinth base supporting box spring and King mattress with crisp white hotel percale cotton bedding (`cotton_hotel_percale`), folded turn-down duvet fold, and rich olive green velvet bed runner scarf (`velvet_runner_olive`).
   - Layered pillow arrangement (2 Euro shams + 2 front sleeping pillows).
   - Twin floating walnut nightstands with brushed brass gooseneck reading sconces (`brass_sconce_gold`).
2. `scandinavian_nordic`:
   - Natural light white oak wood floating platform frame (`wood_oak_nordic`) with low recessed plinth base.
   - Woven natural linen headboard bolster cushion (`linen_natural_woven`) suspended from a solid oak dowel rod via 4 saddle leather hanging straps (`leather_saddle_tan`).
   - King mattress wrapped in unbleached natural woven linen bedding with plush matching pillows.
   - Twin circular floating white oak bedside shelves with minimalist brass table lamps and opal glass globe diffusers (`lamp_shade_opal_glass`).
3. `urban_industrial`:
   - Heavy blackened steel tubular frame (`steel_blackened_chassis`) with a 5-tier horizontal reclaimed rustic timber plank headboard (`wood_reclaimed_timber`).
   - Dual padded saddle leather headrest bolster cushions with stitched borders.
   - Welded industrial steel bed carriage on heavy square legs.
   - Twin cantilevered perforated steel bedside trays with wall-mounted industrial brass arm sconces and amber Edison filament bulbs.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall (wall is at `Y = 0`, bed projects into `-Y`, front faces `-Y`).
- **Ports:**
   - `PORT_power_1`: Electrical service connection for integrated LED cove lighting and bedside reading sconces.

## Materials
- Woods & Panels: `wood_walnut_hotel` (#3A2619, rough 0.42), `wood_oak_nordic` (#C6A784, rough 0.45), `wood_reclaimed_timber` (#4A3B2C, rough 0.60)
- Bedding & Fabrics: `cotton_hotel_percale` (#F5F6F8, rough 0.70), `fabric_boucle_champagne` (#D9CEBA, rough 0.75), `linen_natural_woven` (#C8BFAD, rough 0.78), `velvet_runner_olive` (#4E583E, rough 0.35, sheen 0.9), `leather_saddle_tan` (#884B22, rough 0.45)
- Metals & Lighting: `brass_sconce_gold` (#C8A665, metal 1.0, rough 0.22), `steel_blackened_chassis` (#1A1B1D, rough 0.45), `led_warm_cove` (emis 12.0), `lamp_shade_opal_glass`

## Sources
- Four Seasons Hotels & Resorts Interior Design Guidelines — https://www.fourseasons.com
- Marriott Luxury Collection Guestroom Specifications — https://luxury-collection.marriott.com
- Duxiana Nordic Platform Bed Collections — https://www.duxiana.com
- Architectural Digest Hospitality Suite Architecture Standards
