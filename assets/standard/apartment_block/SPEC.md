# apartment_block · v1 (12 Nov 2026)

Residential apartment block modules & urban housing towers. Asset #87 in the AVITOR Standard Kit (Film 04: Exterior Architecture & Street pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/apartment_block/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| Indian midrise 4-floor | 4-storey residential block with balconies | 12200 x 10300 x 15600 mm | NBC 2016 Group Housing Standards |
| gated community podium | Contemporary glass curtain wall & ACP fins podium | 12200 x 13800 x 15000 mm | High-Rise Residential Architectural Design Standards |
| suburban stilt plus 4 | Stilt parking + 4 storeys residential block | 11000 x 9900 x 17750 mm | Municipal Corporation Stilt-Plus-4 Building Bye-laws |
| floor-to-floor height | Residential floor clear height | 2850–3200 mm | IS 456 Plain and Reinforced Concrete Code |
| balcony cantilever | Residential balcony slab with railing | 3600 x 1400 x 160 mm, railing H: 1000 mm | NBC Part 3 Development Control Rules |
| stilt column grid | Reinforced concrete parking columns | 400 x 600 mm on 4.8 m grid, H: 2850 mm | IS 13920 Ductile Detailing of RC Structures |
| water storage tank | Rotomolded HDPE overhead storage tank | Ø1200 x 1400 mm (1000 L capacity per tank) | IS 12701 Rotational Moulded Polyethylene Water Tanks |

## Bounds & Stats
- `STD_apartment_block__indian_midrise_4floor_balconies`: 12200.0 x 10300.0 x 15600.0 mm, **27,388 tris**
- `STD_apartment_block__gated_community_tower_podium`: 12200.0 x 13800.0 x 15000.0 mm, **7,320 tris**
- `STD_apartment_block__suburban_stilt_plus_4`: 11000.0 x 9900.0 x 17750.0 mm, **12,600 tris**
- Total combined triangles across all 3 variants: **47,308 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **68.12 s**.

## Variants
1. `indian_midrise_4floor_balconies`:
   - 4-storey Indian residential apartment module in warm off-white textured plaster (`plaster_textured_warm_white`) with terracotta accent vertical stripes (`plaster_accent_terracotta`).
   - Ground floor elevated concrete plinth course.
   - 4 tiers of twin cantilevered front balconies with dark metal top and bottom rails and vertical balusters.
   - Tinted sliding glass balcony doors with dark charcoal aluminum frames.
   - Outer concrete cantilever ledges housing AC outdoor condenser units concealed behind architectural aluminum louver screens (`aluminum_ac_louver_grille`).
   - 4 vertical exposed PVC rainwater downpipes running full height on facade.
   - Roof terrace with solid perimeter parapet walls and concrete stilt plinth supporting dual black rotomolded HDPE water tanks (`hdpe_water_tank_black`).
2. `gated_community_tower_podium`:
   - High-end contemporary urban residential podium section.
   - Double-glazed bronze-tinted glass curtain wall (`glass_curtain_bronze_tint`) with horizontal champagne bronze ACP spandrel bands.
   - 7 full-height vertical champagne bronze aluminum composite panel (ACP) sunshade fins (`acp_champagne_bronze`).
   - Cantilevered corner wrap-around balconies with frameless structural laminated safety glass balustrades (`glass_structural_balustrade`) and stainless mounting spigots.
   - Grand double-height ground entrance lobby with frameless glass doors and an 8.0 m cantilevered entrance canopy equipped with recessed linear LED slot lighting (`led_architectural_slot`).
   - Paved entrance plaza apron (`concrete_paver_blocks`).
3. `suburban_stilt_plus_4`:
   - Standard Indian suburban stilt-plus-4 residential building.
   - Ground floor open stilt parking bay with interlocking concrete paver flooring, reinforced concrete columns (`concrete_stilt_columns`) with yellow/black reflective safety hazard stripes (`safety_hazard_yellow`), and central lift/stair core.
   - 4 upper residential apartment storeys featuring terracotta projected bay window pods with dark steel security grilles and central utility balconies with washing machine niches.
   - Roof terrace parapet with an elevated 4-column concrete water tank tower supporting an overhead municipal storage tank.

## Origin & Orientation
- **Origin:** (0, 0, 0) at ground floor centre. Front faces `-Y` (balconies, entrance canopy, and stilt parking driveways face `-Y`).

## Materials
- Plasters & Coatings: `plaster_textured_warm_white` (#EDEAE2, rough 0.75), `plaster_accent_terracotta` (#B85A3C, rough 0.70)
- Claddings & Panels: `acp_champagne_bronze` (#9A7D60, metal 0.85, rough 0.28), `aluminum_ac_louver_grille` (#44484C)
- Glazing: `glass_curtain_bronze_tint` (trans 0.88, ior 1.54), `glass_structural_balustrade` (trans 0.95, ior 1.52)
- Structural & Concrete: `concrete_stilt_columns` (#76797E, rough 0.82), `concrete_paver_blocks` (#84878C)
- Metals & Plastics: `steel_powder_dark_railing` (#222426), `pvc_downpipe_grey` (#82868A), `hdpe_water_tank_black` (#161718)
- Lighting & Safety: `led_architectural_slot` (emis 12.0), `safety_hazard_yellow` (emis 2.0)

## Sources
- National Building Code of India (NBC 2016) — Group Housing and High-Rise Guidelines
- IS 456:2000 Plain and Reinforced Concrete — Code of Practice
- IS 12701:1996 Specification for Rotational Moulded Polyethylene Water Storage Tanks
- Architectural Graphic Standards: Multi-Family Residential Buildings
