# bed_set · v1 (12 Nov 2026)

Architectural residential master and guest suite beds. Asset #70 in the AVITOR Standard Kit (Film 01 Residential Support pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/bed_set/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| luxury fluted headboard | Indian king bed with fluted velvet headboard + walnut floating nightstands | 3050 x 2190 x 1350 mm (bed body 2100 mm) | Poliform / B&B Italia Master Suite Specifications |
| minimalist platform bed | Japanese white oak low platform bed with tatami perimeter ledge | 2680 x 2225 x 950 mm (bed body 1950 mm) | Conde House / Muji Architectural Timber Bedroom Standards |
| canopy four poster | Slender matte black steel four-poster canopy bed + hanging leather headrest | 2980 x 2200 x 2150 mm (bed body 2050 mm) | Restoration Hardware / B&B Italia Contemporary Canopy |
| king mattress standard | Indian King / European Super King mattress sizing | 1820 x 2000 x 260 mm | IS 6185 / ISO 19833 Furniture Beds Standards |
| bedside nightstand clearances | Ergonomic floating shelf and bedside table heights | Width: 350–450 mm, height: 380–500 mm | Architectural Graphic Standards Bedroom Layouts |

## Bounds & Stats
- `STD_bed_set__luxury_fluted_headboard`: 3050.0 x 2190.0 x 1350.0 mm, **10,960 tris**
- `STD_bed_set__minimalist_platform_bed`: 2680.0 x 2224.7 x 950.1 mm, **3,292 tris**
- `STD_bed_set__canopy_four_poster`: 2980.0 x 2200.0 x 2150.0 mm, **5,952 tris**
- Total combined triangles across all 3 variants: **20,204 tris** (Well within standard asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **24.93 s**.

## Variants
1. `luxury_fluted_headboard`:
   - 2100 x 2250 x 1350 mm Indian king bed with full architectural fluted headboard.
   - Headboard features 28 vertical semi-cylindrical flutes upholstered in champagne velvet (`velvet_champagne_fluted`) bordered by solid brushed brass vertical reveals (`brass_sconce_brushed`).
   - Upholstered velvet bed rail frame with recessed dark plinth base.
   - Plush 260 mm king mattress with tailored champagne duvet, folded white percale cuff, and dark walnut accent runner.
   - 4 layered pillows: two king sleeping pillows propped at 20° and two accent square velvet cushions.
   - Dual floating architectural walnut nightstands (`wood_walnut_architectural`) with soft-close drawer faces and brass finger pulls.
   - Integrated brushed brass designer wall sconces with warm 2700K LED diffusers (`led_sconce_warm`).
2. `minimalist_platform_bed`:
   - 1950 x 2200 x 950 mm solid Japanese white oak (`wood_japanese_white_oak`) low platform bedstead.
   - Extended tatami-style 140 mm perimeter ledge with recessed shadow-gap plinth.
   - Clean solid oak headboard panel with horizontal shadow reveal line.
   - Dual floating cantilevered bedside shelves with minimalist ceramic bedside carafe decors.
   - Low-profile 200 mm mattress with crisp folded Japanese pure white linen bedding (`linen_bedding_pure_white`) and warm grey linen coverlet (`linen_bedding_warm_grey`).
   - Pair of low-profile Zen sleeping pillows.
3. `canopy_four_poster`:
   - 2050 x 2250 x 2150 mm contemporary slender matte black metal canopy frame (`steel_canopy_matte_black`).
   - 35 x 35 mm hollow square profile vertical corner posts and full upper perimeter tie beam canopy.
   - Padded cognac leather headboard cushion (`leather_headboard_cognac`) suspended from rear cross-rail by three stitched saddle-leather straps with solid brass buckles.
   - Tailored slate grey duvet (`fabric_duvet_slate`) with folded crisp white linen cuff.
   - Dual minimalist cylindrical steel pedestal nightstands with Ø340 mm smoked tempered glass tops (`glass_smoked_grey`).

## Origin & Orientation
- **Origin:** (0, 0, 0) at floor level against back wall (wall at `Y = 0`, bed extends forward into `-Y`).
- Front facing `-Y` towards the room / camera.

## Materials
- Woods: `wood_walnut_architectural` (#3C2619, rough 0.40), `wood_japanese_white_oak` (#C8B18C, rough 0.44).
- Fabrics & Linens: `velvet_champagne_fluted` (#D4C7AB, sheen 0.85, coat 0.20), `linen_bedding_pure_white` (#F5F5F3, rough 0.72), `linen_bedding_warm_grey` (#ABA59A, rough 0.74), `fabric_duvet_slate` (#545B66, rough 0.70), `fabric_mattress_quilted` (#EDEDEB).
- Leather & Glass: `leather_headboard_cognac` (#94522B, rough 0.42, coat 0.25), `glass_smoked_grey` (#3A3C3E, trans 0.88, ior 1.52).
- Metals & Lighting: `steel_canopy_matte_black` (#1E1F21, metal 0.85, rough 0.45), `brass_sconce_brushed` (#CCA452, metal 1.0, rough 0.24), `led_sconce_warm` (emis 8.0).

## Sources
- Poliform Master Bed Systems & Nightstands — https://www.poliform.it
- B&B Italia Contemporary Bedroom Collections — https://www.bebitalia.com
- Conde House Japanese Wood Craft Platform Beds — https://www.condehouse.co.jp
- ISO 19833 Furniture — Beds — Test methods for the determination of strength and durability
- IS 6185 Specification for Bedsteads and Mattresses
