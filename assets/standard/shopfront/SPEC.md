# shopfront · v1 (12 Nov 2026)

Commercial retail shopfront facades & market street entrances. Asset #88 in the AVITOR Standard Kit (Film 04: Exterior Architecture & Street pack).

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/shopfront/build.py"`

## Real Dimensions & Sources
| component | specification | dimensions (W x D x H) | source |
|---|---|---|---|
| glass retail awning | Modern retail boutique facade with green awning | 6000 x 2040 x 4000 mm (awning projection 1.4 m) | High Street Retail Architectural Guidelines |
| shutter front bazaar row | Traditional Indian commercial rolling shutter shop | 4520 x 710 x 3600 mm (shutter opening H: 2.1 m) | IS 6248 Metal Rolling Shutters and Rolling Grilles |
| contemporary boutique | Luxury flagship store in fluted travertine stone | 6000 x 1090 x 4201 mm (pivot door H: 3.4 m) | Luxury Retail Brand Architecture Standards |
| frameless glass display | 12 mm low-iron toughened architectural glass | 2560 x 2650 mm frameless glazing | BS 6262 Glazing for Buildings Code |
| rolling shutter curtain | Interlocking cold-rolled galvanized steel slats | 3700 x 1000 mm visible rolled curtain | Commercial Industrial Security Shutter Specs |
| travertine cladding | 30 mm Roman travertine fluted stone panels | 1800 x 4200 mm fluted stone pier | Natural Stone Cladding Architectural Standards |
| retractable canvas awning | Woven acrylic canvas on folding scissor arms | 5000 x 1300 mm awning with 220 mm scalloped valance | Commercial Storefront Awning Specifications |

## Bounds & Stats
- `STD_shopfront__ground_floor_glass_retail_awning`: 6000.0 x 2040.0 x 4000.0 mm, **3,852 tris**
- `STD_shopfront__shutter_front_commercial_row`: 4520.0 x 710.0 x 3600.0 mm, **7,616 tris**
- `STD_shopfront__contemporary_boutique_facade`: 6000.0 x 1090.0 x 4200.5 mm, **3,712 tris**
- Total combined triangles across all 3 variants: **15,180 tris** (Well within standard secondary asset budget ≤ 80,000 tris).
- Cycles 720p 3-view contact sheet render time (Apple Silicon CPU, 48 samples): **81.91 s**.

## Variants
1. `ground_floor_glass_retail_awning`:
   - Modern commercial retail facade with flamed grey granite sidewalk step threshold (`granite_flamed_pavement`).
   - Matte black steel transom beam (`steel_transom_matte_black`) framing a large frameless tempered glass display window (`glass_retail_clear`, 2.56 x 2.65 m).
   - Commercial push-pull tempered glass entrance door with stainless top/bottom rail shoes and full-height tubular D-pull handles.
   - Retractable forest green woven canvas awning (`canvas_awning_forest_green`) on folding black anodized scissor arms with scalloped valance drop.
   - Dedicated illuminated brand fascia lightbox canopy (`signage_fascia_lightbox`).
   - Interior minimalist satin white display podium (`display_podium_satin_white`).
2. `shutter_front_commercial_row`:
   - Traditional Indian street market / bazaar shopfront with poured concrete step threshold (`concrete_shop_threshold`).
   - Side masonry pillars clad in polished Udaipur green marble tile dado (`marble_udaipur_green_tile`, height 1.2 m) with upper textured plaster finish.
   - Heavy-duty galvanized steel rolling shutter (`steel_galvanized_shutter`) partially rolled up to 2.1 m clearance showing overhead spiral coil box and hood.
   - Heavy bottom steel angle bar with triple padlock hasps and shackle loops.
   - Built-in folding small pedestrian wicket door inside the shutter for night-time access.
3. `contemporary_boutique_facade`:
   - Minimalist luxury flagship retail boutique facade clad in Roman fluted travertine stone (`travertine_roman_fluted`).
   - 3.4 m floor-to-ceiling acoustic retail glass display window showcasing a recessed display cube podium.
   - Architectural bronze-anodized aluminum pivot entrance door (`alum_anodized_bronze`) equipped with a full-height solid natural oiled teak wood vertical pull handle (`wood_teak_oiled_pull`) and concealed floor pivot hinge.
   - Concealed warm LED back-lit brand channel letter slot reveal (`led_channel_letter_warm`).

## Origin & Orientation
- **Origin:** (0, 0, 0) at ground entrance centre. Front faces `-Y` (sidewalk, shop entry, and display windows face `-Y`).

## Materials
- Stones & Tiles: `travertine_roman_fluted` (#D6D0C2, rough 0.55), `marble_udaipur_green_tile` (#163826, coat 0.80), `granite_flamed_pavement` (#54565A), `concrete_shop_threshold` (#787B80)
- Metals & Woods: `steel_galvanized_shutter` (metal 1.0, rough 0.35), `alum_anodized_bronze` (metal 0.85, rough 0.30), `wood_teak_oiled_pull` (#804E2C), `steel_transom_matte_black` (#1A1B1C), `chrome`
- Fabrics & Glazing: `canvas_awning_forest_green` (#1C4226, rough 0.85), `glass_retail_clear` (trans 0.96, ior 1.52)
- Signage & Lighting: `signage_fascia_lightbox` (emis 10.0), `led_channel_letter_warm` (emis 14.0), `display_podium_satin_white` (#F6F6F4)

## Sources
- IS 6248:1979 Specification for Metal Rolling Shutters and Rolling Grilles
- BS 6262 Glazing for Buildings — Code of Practice for Safety
- Architectural Graphic Standards: Retail Shopfront Design & Proportions
- High Street Retail Commercial Facade Design Guidelines
