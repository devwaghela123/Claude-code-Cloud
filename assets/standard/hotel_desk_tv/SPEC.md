# hotel_desk_tv · v1 (12 Nov 2026)

Executive hospitality work desk, chair, and wall-mounted smart TV entertainment unit. Asset #48 in the AVITOR Standard Kit (Film 03: Hotel & Restaurant pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/hotel_desk_tv/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| executive walnut suite | 55" 4K TV + floating walnut desk & chair | 1800 x 1141 x 1850 mm (desk H: 750 mm) | Poltrona Frau / B&B Italia Hospitality |
| nordic minimal desk | 50" OLED TV + ash wood trestle desk & chair | 1500 x 1031 x 1810 mm | Muuto / Fredericia Hospitality Suites |
| modern monolith desk | 65" TV on steel + cement waterfall desk | 1600 x 1095 x 1975 mm | B&B Italia / Minotti Executive Hotel Suites |
| desk surface | Standard commercial executive writing desk | 1500–1800 x 520–550 x 750 mm | Commercial Ergonomic Office Furniture Standards |
| hospitality smart TV | Commercial hotel guestroom displays | 50" to 65" diagonal (1110 to 1420 mm screen width) | Samsung HAU8000 / LG US662H Commercial TVs |
| executive desk chair | Ergonomic commercial office/suite seating | 520 x 480 mm seat, 450 mm seat height | BIFMA X5.11 Commercial Seating Standards |

## Bounds & Stats
- `STD_hotel_desk_tv__executive_walnut`: 1800.0 x 1141.3 x 1850.0 mm, **5,648 tris**
- `STD_hotel_desk_tv__nordic_minimal`: 1500.0 x 1031.0 x 1810.0 mm, **2,552 tris**
- `STD_hotel_desk_tv__modern_monolith`: 1600.0 x 1095.0 x 1975.0 mm, **2,256 tris**
- Total combined triangles across all 3 variants: **10,456 tris** (Well within secondary asset budget ≤ 80,000 tris).
- Cycles 720p frame render time (Apple M-series CPU, 48 samples): **~20.9 s / frame** (Total 3-view contact sheet 62.65 s).

## Variants
1. `executive_walnut`:
   - Full-wall dark American walnut veneer media panel (`wood_walnut_exec`, 1800 x 40 x 1850 mm) with vertical 2700K warm LED accent reveals.
   - 55" ultra-thin frameless commercial hotel Smart TV (`tv_active_hotel_ui`) mounted at eye height.
   - Floating executive desk console (1800 x 520 x 130 mm) with an inset black leather writing blotter pad (`leather_desk_blotter`) and flush brass cable grommet.
   - Minimalist brushed brass desk task lamp with cylindrical downlight shade.
   - Mid-century executive swivel chair in rich cognac leather (`leather_cognac_chair`) with 5-star brushed brass castor base.
2. `nordic_minimal`:
   - Natural light ash wood work desk (`wood_ash_natural`) on angled trestle legs.
   - Wall-mounted 50" OLED smart hotel TV with slim black bezel.
   - Curved ash plywood and cream bouclé desk armchair (`fabric_boucle_cream`) on tapered ash legs.
3. `modern_monolith`:
   - Monolithic charcoal micro-cement writing desk (`cement_charcoal_desk`, 1600 x 550 x 760 mm) with full-height waterfall side legs.
   - 65" large format commercial hotel TV mounted on a blackened steel backer board.
   - Modern cantilevered black leather armchair with chrome tubular sled base (`chrome`).

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall (wall is at `Y = 0`, desk/chair project into `-Y`, front faces `-Y`).
- **Ports:**
   - `PORT_power_1`: Electrical wall outlet for TV and desk task lighting.

## Materials
- Woods & Panels: `wood_walnut_exec` (#3B261A, rough 0.40), `wood_ash_natural` (#D0B795, rough 0.45), `cement_charcoal_desk` (#323438, rough 0.55)
- Leathers & Fabrics: `leather_cognac_chair` (#85431E, rough 0.42), `leather_black_chair` (#18191B, rough 0.40), `fabric_boucle_cream` (#DED7C8, rough 0.75), `leather_desk_blotter` (#1D1E20, rough 0.48)
- Metals: `brass_satin_hardware` (#C8A665, metal 1.0, rough 0.25), `steel_black_chassis` (#1A1B1D, rough 0.42), `chrome`
- Electronics: `tv_glass_screen` (#070809), `tv_active_hotel_ui` (emis 12.0), `led_warm_halo` (emis 12.0)

## Sources
- Poltrona Frau / B&B Italia Executive Hospitality Writing Desks — https://www.poltronafrau.com
- Samsung HAU8000 Series Crystal UHD Commercial Hospitality TV Specifications
- LG Pro:Centric Commercial Smart Hotel TV Systems
- BIFMA G1-2017 Ergonomics Guideline for Furniture
