# wardrobe · v1 (12 Nov 2026)

Architectural residential wardrobes, walk-in closets, and bedroom storage systems. Asset #75 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/wardrobe/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| walk-in glass illuminated | 4-door floor-to-ceiling bronze glass wardrobe in black aluminium frames with LED & velvet drawers | 2400 x 641 x 2400 mm (4 bays of 600 mm width, plinth H: 60 mm) | Poliform Senzafine / Molteni&C Gliss Master Glass |
| sliding fluted oak doors | Modern 2-door soft-close sliding wardrobe in vertical fluted natural white oak with champagne pulls | 2200 x 650 x 2200 mm (2 sliding doors of 1095 mm width) | Rimadesio Cover / Porro Storage Coplanar & Sliding |
| hinged minimalist matte lacquer | Contemporary 3-bay hinged wardrobe in matte warm grey lacquer with J-pull channels & top loft | 1800 x 600 x 2300 mm (lower doors H: 1820 mm, top loft H: 420 mm) | Lema Armadi al Centimetro / B&B Italia Backstage |
| wardrobe ergonomics | Standard hanging garment depth, rod height, and drawer stack heights | Internal depth: 580–600 mm, hanging rod H: 1940 mm | EN 14749 / ISO 7170 Domestic Storage Furniture |

## Bounds & Stats
- `STD_wardrobe__walk_in_glass_illuminated`: 2400.0 x 641.0 x 2400.0 mm, **18,188 tris**
- `STD_wardrobe__sliding_fluted_oak_doors`: 2200.0 x 650.0 x 2200.0 mm, **11,592 tris**
- `STD_wardrobe__hinged_minimalist_matte_lacquer`: 1800.0 x 600.0 x 2300.0 mm, **3,948 tris**
- Total combined triangles across all 3 variants: **33,728 tris** (Well within standard asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **33.49 s**.

## Variants
1. `walk_in_glass_illuminated`:
   - 2400 x 620 x 2400 mm 4-bay floor-to-ceiling wardrobe in dark smoked American walnut (`wood_walnut_carcass`) on a 60 mm recessed black plinth.
   - Four full-height hinged doors with slim 24 mm anodized black aluminium stiles and rails (`alu_anodized_black`), bronze-tinted tempered glass panes (`glass_tempered_bronze`), and 900 mm vertical edge pulls.
   - Integrated vertical warm 2700K LED strip lighting (`led_wardrobe_warm_2700k`) recessed into left and right interior stiles of every bay.
   - Outer bays feature brushed gunmetal hanging rods (`metal_gunmetal_brushed`) with tailored linen, navy wool, and camel cashmere garments on wooden hangers, plus angled lower cognac leather shoe shelves.
   - Central bays feature 3-tier taupe velvet jewelry and watch drawer stacks (`velvet_jewelry_taupe`) with matte champagne pulls, lower shoe shelves, and upper knitwear display shelves.
2. `sliding_fluted_oak_doors`:
   - 2200 x 650 x 2200 mm modern bedroom wardrobe framed in natural European white oak (`wood_oak_white_fluted`).
   - Dual overlapping soft-close sliding doors running in top and bottom anodized matte champagne tracks (`metal_champagne_matte`).
   - Full-height vertical architectural oak flutes (38 flutes per door leaf) framed by solid oak perimeter stiles and recessed 420 mm matte champagne finger pull channels.
3. `hinged_minimalist_matte_lacquer`:
   - 1800 x 600 x 2300 mm 3-bay contemporary bedroom wardrobe finished in matte warm grey lacquer (`lacquer_matte_warm_grey`).
   - Full-height integrated J-pull finger channels with charcoal shadow reveals (`lacquer_recess_charcoal`).
   - Dedicated upper 3-bay luggage loft cabinets (H 420 mm) separated by a continuous horizontal shadow line.

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall (wall at `Y = 0`, wardrobe extends forward into `-Y`).
- Front facing `-Y` towards viewer.

## Materials
- Woods & Lacquers: `wood_walnut_carcass` (#3B281E, rough 0.40), `wood_oak_white_fluted` (#C7AC87, rough 0.44), `lacquer_matte_warm_grey` (#B9B4AC, rough 0.32, coat 0.15), `lacquer_recess_charcoal` (#262729).
- Metals & Glass: `alu_anodized_black` (#18191B, metal 0.90, rough 0.28), `metal_champagne_matte` (#C5A871, metal 1.0, rough 0.25), `metal_gunmetal_brushed` (#383B3E, metal 1.0), `glass_tempered_bronze` (#6E5846, trans 0.78, rough 0.03, ior 1.52).
- Interiors & Lighting: `led_wardrobe_warm_2700k` (emis 8.0), `velvet_jewelry_taupe` (#8E8276, sheen 0.8), `garment_linen_cream` (#E2DDD3), `garment_wool_navy` (#253042), `garment_cashmere_camel` (#AD835A), `leather_shoe_cognac` (#7A4424).

## Sources
- Poliform Senzafine Wardrobe System — https://www.poliform.it
- Molteni&C Gliss Master & Glass Door Systems — https://www.molteni.it
- Rimadesio Cover & Dress Bold Walk-In Systems — https://www.rimadesio.it
- EN 14749 Domestic and Kitchen Storage Units and Kitchen Worktops
